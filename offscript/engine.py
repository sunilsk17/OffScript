"""The test loop.

    screen -> flag suspects -> choose the next test -> run it -> judge -> repeat
                                                          |
                                         people listen <--+--> confirmed or rejected

Rules the loop cannot break: it never records more clips than the budget, it never
changes wording beyond parts a person marked optional, and it can never confirm a
bug. Only two or more listeners can. Every step is saved, so a stopped run resumes.
"""
import json
import random
import re
import shutil
import sqlite3
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import yaml

from . import checks, review
from .planner import by_rules
from .sarvam import ApiError

SCREEN_TAKES, REPLICATE_TAKES, SPEAKER_TAKES, SHRINK_TAKES = 3, 8, 4, 4
SUSPECT_CLIP_CAP, SUSPECT_STEP_CAP = 60, 8
MAX_CHARS = 500
OPEN, WAITING = "suspect", "needs people"


class CampaignError(Exception):
    pass


class Campaign:
    """A test file, checked before anything is recorded."""
    def __init__(self, path):
        d = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        try:
            self.name, self.language, self.speakers = d["name"], d["language"], d["speakers"]
            self.styles, self.cases = d.get("styles", {}), {c["id"]: c for c in d["cases"]}
            self.reviewed_by, self.fake = d.get("reviewed_by"), d.get("fake")
            if not re.fullmatch(r"[\w-]+", self.name) or len(self.cases) != len(d["cases"]):
                raise CampaignError("the campaign name must be simple and case ids must differ")
            for c in d["cases"]:
                self.check(c)
        except (KeyError, TypeError) as e:
            raise CampaignError(f"the test file is missing something: {e}") from None

    def check(self, c):
        c.setdefault("facts", {})
        for f in c["facts"].values():
            ask = f["ask"]
            if ask["correct"] not in ask["options"]:
                raise CampaignError(f"{c['id']}: the correct answer must be one of the options")
            re.compile(f["spoken"]), re.compile(f.get("digits", ""))
        if c["kind"] != "style":
            raise CampaignError(f"{c['id']}: kind must be style")
        c.setdefault("use", list(self.styles))
        for s in c["use"]:
            if "{text}" not in self.styles[s]:
                raise CampaignError(f"style {s} needs {{text}}")
        for v in [None, *self.variants(c["id"])]:
            if len(self.text(c["id"], v)) > MAX_CHARS:
                raise CampaignError(f"{c['id']}: over {MAX_CHARS} characters")

    def variants(self, case):
        return list(self.cases[case]["use"])

    def optional(self, case):
        return [i for i, p in enumerate(self.cases[case]["parts"]) if isinstance(p, dict)]

    def text(self, case, variant, dropped=()):
        body = " ".join(p["optional"] if isinstance(p, dict) else p
                        for i, p in enumerate(self.cases[case]["parts"]) if i not in dropped)
        return self.styles[variant].replace("{text}", body) if variant else body


class Store:
    def __init__(self, folder):
        self.folder = Path(folder)
        (self.folder / "audio").mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.folder / "state.db")
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL")       # still safe if the program crashes
        self.db.execute("PRAGMA synchronous=NORMAL")
        with self.db:
            self.db.executescript("""
              CREATE TABLE IF NOT EXISTS takes (id INTEGER PRIMARY KEY, case_id, variant, speaker, dropped,
                purpose, suspect, text, status, audio, detail, created_at);
              CREATE TABLE IF NOT EXISTS suspects (id TEXT PRIMARY KEY, status, data);
              CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, suspect, what, detail, created_at);
              CREATE TABLE IF NOT EXISTS facts (name TEXT PRIMARY KEY, value);""")

    def now(self):
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def pin(self, name, value):
        """Settings that must stay the same for the whole campaign."""
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO facts VALUES (?, ?)", (name, value))
        if self.db.execute("SELECT value FROM facts WHERE name=?", (name,)).fetchone()[0] != value:
            raise CampaignError(f"the {name} changed since this campaign began; give the campaign a new name")

    def start_take(self, arm, purpose, suspect, text):
        with self.db:
            return self.db.execute(
                "INSERT INTO takes (case_id, variant, speaker, dropped, purpose, suspect, text, status, created_at) "
                "VALUES (?,?,?,?,?,?,?,'started',?)", (*arm, purpose, suspect, text, self.now())).lastrowid

    def end_take(self, take, status, detail, audio=None):
        with self.db:
            self.db.execute("UPDATE takes SET status=?, detail=?, audio=? WHERE id=?",
                            (status, json.dumps(detail, ensure_ascii=False), audio, take))

    def takes(self, arm=None, purpose=None, suspect=None):
        sql, args = "SELECT * FROM takes WHERE 1=1", []
        for col, val in [*(zip(("case_id", "variant", "speaker", "dropped"), arm) if arm else ()),
                         ("purpose", purpose), ("suspect", suspect)]:
            if val is not None:
                sql, args = sql + f" AND {col}=?", [*args, val]
        return [{**dict(r), **json.loads(r["detail"] or "{}")} for r in self.db.execute(sql + " ORDER BY id", args)]

    def save(self, s):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO suspects VALUES (?,?,?)",
                            (s["id"], s["status"], json.dumps(s, ensure_ascii=False)))

    def suspects(self, status=None):
        rows = self.db.execute("SELECT data FROM suspects ORDER BY rowid").fetchall()
        return [s for s in (json.loads(r[0]) for r in rows) if status in (None, s["status"])]

    def log(self, suspect, what, detail=""):
        with self.db:
            self.db.execute("INSERT INTO events (suspect, what, detail, created_at) VALUES (?,?,?,?)",
                            (suspect, what, detail, self.now()))

    def events(self, suspect):
        return [dict(r) for r in self.db.execute("SELECT * FROM events WHERE suspect=? ORDER BY id", (suspect,))]


class BudgetSpent(Exception):
    pass


class Engine:
    def __init__(self, campaign, voice, folder, model="fake", max_clips=60, planner=by_rules,
                 say=print, votes=review.DB, workers=2):
        self.c, self.voice, self.planner = campaign, voice, planner
        self.store, self.max_clips = Store(folder), max_clips
        self.say, self.votes, self.workers = say, votes, workers
        self.store.pin("voice model", model)
        self.store.pin("test lines", json.dumps([campaign.cases, campaign.styles, campaign.speakers],
                                                ensure_ascii=False, sort_keys=True))

    # ---------------------------------------------------------------- recording

    def arm(self, case, variant=None, speaker=None, dropped=()):
        return case, variant or "", speaker or self.c.speakers[0], json.dumps(sorted(dropped))

    def spent(self):
        return len(self.store.takes())

    def record(self, wanted, purpose, suspect=""):
        """Bring each arm up to its number of takes, in a random order, within the budget."""
        jobs = []
        for arm, n in wanted:
            jobs += [arm] * (n - len(self.store.takes(arm, purpose, suspect)))
        if len(jobs) > self.max_clips - self.spent():
            raise BudgetSpent
        random.shuffle(jobs)
        failed_in_a_row = 0
        for at in range(0, len(jobs), self.workers):
            batch = []
            for arm in jobs[at:at + self.workers]:
                text = self.c.text(arm[0], arm[1] or None, json.loads(arm[3]))
                # Saved before the call, so a crash can never hide a clip we paid for.
                batch.append((self.store.start_take(arm, purpose, suspect, text), arm, text))
            with ThreadPoolExecutor(self.workers) as pool:
                running = {pool.submit(self.one_take, arm, text): take for take, arm, text in batch}
                fatal = None
                for done in as_completed(running):
                    take = running[done]
                    try:
                        audio, status, detail = done.result()
                        name = f"audio/{take:05d}.wav"
                        (self.store.folder / name).write_bytes(audio)
                        self.store.end_take(take, status, detail, name)
                        failed_in_a_row = 0
                    except ApiError as e:
                        self.store.end_take(take, "failed", {"error": str(e)})
                        failed_in_a_row += 1
                        fatal = e if e.fatal or failed_in_a_row >= 4 else fatal
            if fatal:
                raise fatal

    def one_take(self, arm, text):
        case = self.c.cases[arm[0]]
        audio, warnings = self.voice.speak(text, self.c.language, arm[2])
        with ThreadPoolExecutor(2) as pool:
            (verbatim, _), (digits, _) = pool.map(
                lambda mode: self.voice.listen(audio, self.c.language, mode), ("verbatim", "transcribe"))
        d = {"verbatim": verbatim, "digits": digits, "warnings": warnings,
             "facts": checks.check_facts(case["facts"], verbatim, digits), "measure": checks.measure(audio)}
        # Clips the service itself doubts are kept but never counted.
        return audio, "warned" if warnings else "ok", d

    # ------------------------------------------------------------------ judging

    def good(self, arm, purpose, suspect=""):
        return [t for t in self.store.takes(arm, purpose, suspect) if t["status"] == "ok"]

    def failed(self, takes, fact):
        return sum(t["facts"][fact] != "ok" for t in takes)

    def looks_wrong(self, s, var, base):
        """Is the change between two small groups big enough to look into?"""
        if len(var) < 3 or len(base) < 3:
            return False
        return self.failed(var, s["fact"]) >= 2 and self.failed(base, s["fact"]) <= len(base) / 4

    def flag(self, case, variant, fact):
        sid = "-".join((case, variant or "plain", "fact", fact))
        if sid not in {s["id"] for s in self.store.suspects()}:
            self.store.save({"id": sid, "case": case, "variant": variant, "kind": "fact", "fact": fact,
                             "status": OPEN, "dropped": [], "tried": [], "steps": 0, "notes": {}})
            self.store.log(sid, "flagged", "screening")
            self.say(f"  suspect: {sid}")

    def screen(self):
        self.record([(self.arm(c, v), SCREEN_TAKES) for c in self.c.cases
                     for v in [None, *self.c.variants(c)]], "screen")
        for case, c in self.c.cases.items():
            base = self.good(self.arm(case), "screen")
            for fact in c["facts"]:
                if self.failed(base, fact) >= 2:
                    self.flag(case, None, fact)
            for v in self.c.variants(case):
                var = self.good(self.arm(case, v), "screen")
                for fact in c["facts"]:
                    if len(var) >= 2 and self.failed(var, fact) and self.failed(base, fact) < 2:
                        self.flag(case, v, fact)

    def judge_repeat(self, s):
        """Fresh takes only: screening takes were chosen because they looked odd."""
        var, base = (self.good(self.arm(s["case"], v), "repeat", s["id"]) for v in (s["variant"], None))
        note = {"variant takes": len(var), "plain takes": len(base)}
        if min(len(var), len(base)) < 5:
            return "not enough clean takes", note
        a, b = self.failed(var, s["fact"]), self.failed(base, s["fact"])
        p = checks.fisher(a, len(var), b, len(base))
        note |= {"variant failures": a, "plain failures": b, "p": round(p, 4)}
        if a < 2:
            return "did not repeat", note
        return ("linked" if p < .025 else "link unclear"), note

    # -------------------------------------------------------------- investigating

    def cost(self, s, action):
        return {"replicate": REPLICATE_TAKES * (2 if s["variant"] else 1), "shrink": 2 * SHRINK_TAKES,
                "other_speaker": 2 * SPEAKER_TAKES}.get(action, 0)

    def affordable(self, s):
        """Allowed actions the clip budget can pay for. Finished steps of a resumed action are free."""
        purpose = {"replicate": "repeat", "other_speaker": "speaker"}
        left = self.max_clips - self.spent()
        return [a for a in self.allowed(s) if self.cost(s, a) - (
            len(self.store.takes(purpose=purpose[a], suspect=s["id"])) if a in purpose else 0) <= left]

    def allowed(self, s):
        if s["variant"] is None:            # the plain line itself fails
            return ["ask_people", "stop"] if "repeat" in s["tried"] else ["replicate"]
        if "repeat" not in s["tried"]:
            return ["replicate"]
        used = len(self.store.takes(suspect=s["id"]))
        out = []
        if s["steps"] < SUSPECT_STEP_CAP:
            if len(self.c.speakers) > 1 and "speaker" not in s["tried"] and used + 2 * SPEAKER_TAKES <= SUSPECT_CLIP_CAP:
                out.append("other_speaker")
            if self.next_drop(s) is not None and used + 2 * SHRINK_TAKES <= SUSPECT_CLIP_CAP:
                out.append("shrink")
        return out + ["ask_people", "stop"]

    def next_drop(self, s):
        return next((i for i in self.c.optional(s["case"])
                     if i not in s["dropped"] and f"drop {i}" not in s["tried"]), None)

    def act(self, s, action):
        case, v, sid = s["case"], s["variant"], s["id"]
        if action == "replicate":
            arms = [(self.arm(case, v), REPLICATE_TAKES)] + ([(self.arm(case), REPLICATE_TAKES)] if v else [])
            self.record(arms, "repeat", sid)
            s["tried"].append("repeat")
            if v is None:
                takes = self.good(self.arm(case), "repeat", sid)
                bad = self.failed(takes, s["fact"])
                verdict, note = "plain voice also fails" if bad >= 2 else "did not repeat", \
                    {"plain takes": len(takes), "plain failures": bad}
            else:
                verdict, note = self.judge_repeat(s)
            s["notes"]["repeat"] = {"verdict": verdict, **note}
            if verdict in ("did not repeat", "not enough clean takes"):
                s["status"] = verdict
        elif action == "other_speaker":
            who = self.c.speakers[1]
            self.record([(self.arm(case, x, who), SPEAKER_TAKES) for x in (v, None)], "speaker", sid)
            s["tried"].append("speaker")
            var, base = (self.good(self.arm(case, x, who), "speaker", sid) for x in (v, None))
            s["notes"]["other speaker"] = ("not enough clean takes" if min(len(var), len(base)) < 3 else
                                           "same fault" if self.looks_wrong(s, var, base) else "not seen")
        elif action == "shrink":
            i = self.next_drop(s)
            drop = [*s["dropped"], i]
            self.record([(self.arm(case, x, None, drop), SHRINK_TAKES) for x in (v, None)], "shrink", sid)
            s["tried"].append(f"drop {i}")
            var, base = (self.good(self.arm(case, x, None, drop), "shrink", sid) for x in (v, None))
            if self.looks_wrong(s, var, base):
                s["dropped"] = drop
        elif action == "ask_people":
            self.ask_people(s)
            s["status"] = WAITING
        else:
            s["status"] = "stopped"

    def investigate(self):
        while opened := self.store.suspects(OPEN):
            opened = [x for x in opened if self.affordable(x)]
            if not opened:
                raise BudgetSpent
            s = min(opened, key=lambda x: x["steps"])        # least attention first
            allowed = self.affordable(s)
            if len(allowed) == 1:
                action, why = allowed[0], "only option"
            else:
                action, why = self.planner({"suspect": s["id"], "kind": s["kind"], "evidence": s["notes"],
                                            "already_tried": s["tried"],
                                            "clips_left": self.max_clips - self.spent()}, allowed)
            self.act(s, action)            # may raise; the suspect is then unchanged and resumes here
            s["steps"] += 1
            self.store.log(s["id"], action, why)
            self.store.save(s)
            self.say(f"  {s['id']}: {action} -> {s['status']}")

    # --------------------------------------------------------------------- people

    def batch(self, s):
        safe = re.sub(r"[^\w-]", "_", s["id"])
        return self.store.folder / "review" / f"{self.c.name}-{safe}"

    def ask_people(self, s):
        """Write a blind batch: odd and plain clips in equal numbers, plus two practice clips."""
        var = self.good(self.arm(s["case"], s["variant"]), "repeat", s["id"])
        base = self.good(self.arm(s["case"]), "repeat", s["id"]) if s["variant"] else []
        bad = [t for t in var if t["facts"][s["fact"]] != "ok"][:5]
        fine = [t for t in base + ([] if s["variant"] else var) if t["facts"][s["fact"]] == "ok"]
        var, base = bad, fine[:len(bad)]
        ask = self.c.cases[s["case"]]["facts"][s["fact"]]["ask"]
        questions = [{"id": "fact", "type": "choice", "label": ask["question"],
                      "options": [*ask["options"], "Something else", "Not sure"]}]
        rows = [("changed", t) for t in var] + [("plain", t) for t in base]
        random.shuffle(rows)
        practice = [t for v in (None, s["variant"]) for t in self.good(self.arm(s["case"], v), "screen")[:1]]
        folder = self.batch(s)
        shutil.rmtree(folder, ignore_errors=True)
        (folder / "blind").mkdir(parents=True)
        out = []
        for i, (arm, t) in enumerate([("practice", t) for t in practice] + rows, 1):
            shutil.copyfile(self.store.folder / t["audio"], folder / "blind" / f"{i:02d}.wav")
            out.append({"clip": f"{i:02d}.wav", "arm": arm, "take": t["id"]})
        (folder / "results.json").write_text(json.dumps(
            {"stage": s["kind"], "questions": questions, "rows": out}, ensure_ascii=False, indent=1),
            encoding="utf-8")

    def hear_people(self):
        for s in self.store.suspects(WAITING):
            try:
                table = review.results(self.batch(s), self.votes)
            except review.NotFinished:
                continue
            s["status"], s["notes"]["listeners"] = self.judge_people(s, table)
            self.store.log(s["id"], "people voted", s["status"])
            self.store.save(s)
            self.say(f"  {s['id']}: people voted -> {s['status']}")

    def judge_people(self, s, table):
        changed, plain = table["changed"], table.get("plain", {})
        q = "fact"
        right = self.c.cases[s["case"]]["facts"][s["fact"]]["ask"]["correct"]
        odd = lambda a: a not in (right, "Not sure")
        share = lambda votes: sum(odd(v[q]) for v in votes) / len(votes) if votes else 0
        people = {who: {"changed": [sum(odd(v[q]) for v in votes), len(votes)],
                        "plain": [sum(odd(v[q]) for v in plain.get(who, [])), len(plain.get(who, []))]}
                  for who, votes in changed.items()}
        both = sum(all(odd(v[i][q]) for v in changed.values())
                   for i in range(len(next(iter(changed.values())))))
        hit, miss = both >= 2, all(share(v) == 0 for v in changed.values())
        return "confirmed" if hit else "rejected" if miss else "listeners disagree", people

    # ------------------------------------------------------------------ the loop

    def run(self):
        """Go as far as possible without a person. Returns why it stopped."""
        self.hear_people()
        try:
            self.say("Screening")
            self.screen()
            self.say("Investigating")
            self.investigate()
        except BudgetSpent:
            return "budget"
        except ApiError as e:
            self.say(f"  stopped: {e}")
            return "error"
        return "people" if self.store.suspects(WAITING) else "done"
