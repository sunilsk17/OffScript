"""Runs the agent inside a web page. The page passes in plain values and gets messages back."""

import contextlib
import json
import math
import random
import re
import shutil
import time
import tomllib
from dataclasses import replace
from pathlib import Path

from offscript import areas, compare, details, digits, facts, feelings, focus, hearing, mirror, pack, pairs, prove, repair, report, rules, strain, tone
from offscript.agent import Agent
from offscript.budget import Budget, OutOfBudget
from offscript.config import public_voice, read_voices
from offscript.deepseek import BASE as DEEPSEEK, TOKEN_FACTORY, TOKEN_FACTORY_MODEL, DeepSeek
from offscript.explore import REPLAYS, SAYS, Explorer, Refused, Watched, again, recheck, refusal
from offscript.fake import API_PLANTED, SWEEP_PLANTED, FLAT, HARDER, LOOP_PLANTED, PLANTED, FakeSarvam, voices
from offscript.lab import Lab, offered_speakers
from offscript.trail import Recorded, plain
from offscript.languages import LANGUAGES
from offscript.limits import KINDS, Limits, summary as limit_summary
from offscript.lines import NUMERAL, Fact, Line, load, parse
from offscript.messages import SITUATIONS
from offscript.notebook import BadNotebook, Notebook
from offscript.sarvam import BASE, ApiError, NoAccess, Sarvam
from offscript.selftest import DEMO_LANGUAGES, SIGNS
from offscript.shield import clean
from offscript.seeds import CATEGORIES, FIXES, SEEDS
from offscript.surface import CHECKS, Surface
from offscript.grid import RELATED
from offscript.sweep import EVERY, Sweep, amount_ideas, strain_ideas
from offscript.threats import THREATS, CustomerText, summary as threat_summary
from offscript.variants import SETTINGS

RUN = Path("/run")
PRACTICE_LINES = ["/app/lines/english.jsonl", "/app/lines/short.jsonl"]


_note = None


def listen_in(note):
    """Where the debug log goes. `note` takes one line of JSON per event."""
    global _note
    _note = note


def note(text, level="info", **data):
    if _note:
        _note(dumps({"area": "http", "level": level, "text": text, "data": data}))


class Reply:
    def __init__(self, request, binary=False):
        self.status_code = request.status
        self.text = "" if binary else request.responseText
        self.content = request.response.to_bytes() if binary and request.response else b""
        self.headers = {}  # browsers hide the retry-after header, so the client uses its own pauses

    def json(self):
        return json.loads(self.text or self.content)     # a refused stream explains itself in words


class Browser:
    """Sends requests from the visitor's own browser straight to Sarvam.

    A key like "house|address|code" is not a key. It means our own server, which adds the real one."""

    def __init__(self, key, base=BASE, bearer=False):
        self.house = key.startswith("house|")
        if self.house:
            _, server, key = key.split("|")
            base = f"{server}/sarvam{base.removeprefix(BASE)}"
        self.key, self.base, self.bearer = key, base, bearer

    def post(self, path, timeout=60, json=None, data=None, files=None):
        return self.request("POST", path, timeout, json=json, data=data, files=files)

    def request(self, method, path, timeout=60, json=None, data=None, files=None, params=None):
        from js import Blob, FormData, Object, XMLHttpRequest
        from pyodide.ffi import JsException, to_js
        from urllib.parse import urlencode
        binary = path.endswith("/stream")  # the streaming route answers with sound, which text would damage
        request = XMLHttpRequest.new()
        request.open(method, self.base + path + (f"?{urlencode(params)}" if params else ""), False)
        if binary:
            request.responseType = "arraybuffer"
        if not self.house:
            request.setRequestHeader(*(("Authorization", f"Bearer {self.key}") if self.bearer else ("api-subscription-key", self.key)))
        elif self.key:
            request.setRequestHeader("x-offscript-code", self.key)
        body, url, started = None, self.base + path, time.time()
        shown = plain(json) if json is not None else {"fields": plain(data or {}), "files": {name: plain(list(file)) for name, file in (files or {}).items()}} if files is not None else {}
        note(f"{method} {url}: sent", sent=shown, params=plain(params or {}))      # headers hold the key, so they are never logged
        if json is not None:
            request.setRequestHeader("Content-Type", "application/json")
            body = dumps(json)
        elif files is not None:
            body = FormData.new()
            for name, value in (data or {}).items():
                body.append(name, value)
            for name, (title, content, kind) in files.items():
                # The MIME type has to ride on the Blob, or the browser sends the part as octet-stream and Sarvam refuses it (400).
                blob = Blob.new(to_js([to_js(content)]), to_js({"type": kind}, dict_converter=Object.fromEntries) if kind else None)
                body.append(name, blob, title)
        try:
            request.send(body)
        except JsException as error:
            note(f"{method} {url}: no answer", "error", took=round(time.time() - started, 2), why=f"{error}. The network failed, or the browser blocked the answer (CORS).")
            raise OSError("no connection") from error
        reply = Reply(request, binary)
        good = 200 <= reply.status_code < 300
        note(f"{method} {url}: {reply.status_code}", "info" if good else "warn", status=reply.status_code, took=round(time.time() - started, 2),
             answer=f"<{len(reply.content)} bytes>" if binary and good else reply.text[:300 if good else 2000] or reply.content[:2000].decode("utf8", "replace"))
        if self.house and not good and not binary:
            why = ours(reply.text)
            if why:
                raise NoAccess(why)      # our server said no, and would say it again
        return reply


def ours(text):
    """The reason, if it was our own server that refused and not Sarvam."""
    try:
        error = json.loads(text)["error"]
        return error["message"] if error.get("by") == "offscript" else None
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def dumps(value):
    return json.dumps(value, ensure_ascii=False)


def own_lines(text, language):
    """The visitor's own lines. Amounts are checked one by one, everything else against the plain take."""
    lines = []
    for number, row in enumerate(filter(None, map(str.strip, text.splitlines())), 1):
        amounts = [m.group() for m in NUMERAL.finditer(row) if "," in m.group() or "." in m.group().rstrip(".") or row[m.start() - 1 : m.start()] == "₹"]
        facts = [{"key": f"amount {i}", "kind": "number", "value": a.replace(",", "").rstrip(".")} for i, a in enumerate(amounts, 1)]
        lines.append(parse({"id": f"yours-{number}", "language": language, "text": row, "expected_facts": facts}))
    return lines


def ways(agent):
    """How the lines were really spoken, in plain words."""
    heard = [c.variant for c in agent.cells if c.heard and c.variant.family != "nothing"]
    ours = [v for v in heard if v.voice == agent.main]
    families, rules = {v.family for v in ours}, {v.rule for v in ours if v.family == "setting"}
    feelings = list(dict.fromkeys(v.feeling for v in ours if v.feeling and v.family in ("feeling", "midline", "closing", "mixed")))
    sounds = list(dict.fromkeys(v.sound for v in ours if v.sound))
    said = [
        (feelings, f"with feelings ({', '.join(feelings)})"), (sounds, f"with sounds ({', '.join(sounds)})"),
        ("plain" in families, "plain"), *((rule in rules, rule) for rule in SETTINGS),
        ("phone" in families, "over a phone line"), ("speaker" in families, "in a second voice"),
        ("question" in families, "as a question"), ("long" in families, "joined into one long request"),
        ("markup" in families, "with broken stage directions"), ("untrusted" in families, "with odd text a customer might paste"),
        ("attack" in families, "with text that tries to take over the voice"), (len(ours) < len(heard), "on a second model, to compare"),
    ]
    return [words for happened, words in said if happened]


def summary(agent, told):
    """What the page needs to say what happened, what did not, and why."""
    voice, budget = agent.lab.voices[agent.main], agent.lab.budget
    heard = [c for c in agent.cells if c.heard]
    solid = {id(f) for f in agent.findings if f.holds is not False and not f.known}
    return {
        "results": ["app" if f.about_apps else "problem" if id(f) in solid else "weak" for f in told],
        "ways": ways(agent), "wordless": any(c.variant.family == "nothing" for c in heard),
        "lines": len({c.line.id for c in heard} & {line.id for line in agent.lines}), "all_lines": len(agent.lines),
        "cells": len(agent.cells), "left": sum(not c.takes for c in agent.cells),
        "model": voice.model, "feelings": list(voice.feelings), "felt": any(c.variant.feeling for c in heard),
        "dropped": [[check, label, failed, takes] for check, _, label, failed, takes in agent.cleared],
        "open": [[check, label] for check, _, label, *_ in agent.unfinished],
        "refused": [sum(good for *_, good in agent.contract), len(agent.contract)],
        "limit": budget.limit, "spent": budget.spent, "price_known": bool(voice.price_per_1000),
        "errors": len(agent.errors), "error": agent.errors[0][2] if agent.errors else "",
    }


def _start(lab, lines, takes, tell, seed, keep=False, **more):
    """`keep` hands every clip to the page as it is made, so a visitor can listen even if the run is stopped."""
    take, told, shown, handed = lab.take, [0], [], set()

    def counted(*args):
        clip = take(*args)
        if keep and clip.id not in handed:
            handed.add(clip.id)
            tell(dumps({"type": "take", "name": clip.path.name, "line": clip.line.text, "asked": clip.variant.label(),
                        "heard": clip.transcript or "", "request_id": clip.request_id or ""}))
        if lab.made >= told[0] + (1 if keep else 5):
            told[0] = lab.made
            tell(dumps({"type": "progress", "made": lab.made, "spent": lab.budget.spent}))
        return clip

    def found(finding):
        shown.append(finding)
        clips = [c.path.name for c in finding.clips[:2]]
        tell(dumps({
            "type": "finding", "check": finding.check, "severity": finding.severity, "asked": finding.variant.label(),
            "failed": finding.failed, "takes": finding.takes, "plain_failed": finding.control_failed, "plain_takes": finding.control_takes,
            "line": finding.line.text, "smallest": finding.smallest, "detail": finding.detail, "about_apps": finding.about_apps,
            "heard": next((c.transcript for c in finding.clips if c.transcript), ""), "workaround": finding.workaround,
            "clips": clips, "bad": [c.path.name for c in finding.clips], "plain_clips": [c.path.name for c in finding.control_clips[:1]],
            "bugs": [name for name, sign in SIGNS.items() if sign(finding)],
        }))

    lab.take = counted
    agent = Agent(lab, lines, max_takes=takes, workers=1, seed=seed, on_finding=found,
                  log=lambda text: tell(dumps({"type": "log", "text": text.strip()})), **more)
    try:
        agent.run()
    except Exception as error:  # a mistake of ours must not cost the visitor the clips already paid for
        agent.stopped = f"something went wrong in OffScript itself ({type(error).__name__})"
        agent.errors.append(("the run", "", agent.stopped))
    page = report.save(agent, RUN, "live").read_text(encoding="utf8")
    page = re.sub(r"\n- (By ear|Try it again): .*", "", page)
    accepted = [name for name, _, good in agent.contract if not good]
    tell(dumps({"type": "done", "made": lab.made, "stopped": agent.stopped, "accepted": accepted, "report": page, **summary(agent, shown)}))


def practise(bugs, takes, seed, tell):
    shutil.rmtree(RUN, ignore_errors=True)
    lab = Lab(FakeSarvam(tuple(bugs), seed), voices(), Budget(1e9), RUN / "clips")
    _start(lab, load(PRACTICE_LINES, DEMO_LANGUAGES), takes, tell, seed)


def good_key(key):
    """Keys are plain letters, digits and signs. Anything else came along by accident when copying."""
    if not key or not key.isascii() or not key.isprintable() or " " in key:
        raise ValueError("That key has a character no key can have. Copy it again from the Sarvam dashboard.")
    return key


def good_settings(text):
    path = VOICES
    path.write_text(text, encoding="utf8")
    try:
        if "new" not in tomllib.loads(text).get("voices", {}):
            raise ValueError("The voice settings need a section called [voices.new].")
        chosen = read_voices({}, path)
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f"The voice settings have a typing mistake: {error}") from None
    except (KeyError, TypeError, SystemExit):
        raise ValueError("The voice settings need a model, and only the names shown in the example.") from None
    for voice in chosen.values():
        price = voice.price_per_1000
        # A price below zero, or one that is not a number, would switch the spending limit off.
        if isinstance(price, bool) or not isinstance(price, (int, float)) or not math.isfinite(price) or price < 0:
            raise ValueError("price_per_1000 must be a number, zero or more.")
    return chosen


def check_before(settings, text, language):
    """Everything that can be wrong before a run, so nobody pays to find out."""
    chosen, name = good_settings(settings), LANGUAGES[language].name
    for voice in chosen.values():
        if not voice.speakers.get(language):
            raise ValueError(f"The voice settings have no speaker for {name}. Add one under [voices.{voice.name}.speakers], "
                             f'like this: "{language}" = ["speaker_name"]')
    letters = [c for c in text if c.isalpha()]
    for other in list(LANGUAGES.values())[1:]:  # English words are common in every language
        if other.letters != LANGUAGES[language].letters and len(re.findall(f"[{other.letters}]", "".join(letters))) > len(letters) / 2:
            raise ValueError(f"Your text is written in {other.name} letters, but the language is set to {name}. Change one of them.")
    return chosen


def ask_before(settings, text, language):
    """For the note above the start button: what would stop this run, and whether feelings can be tested."""
    try:
        voice = check_before(settings, text, language)["new"]
        return dumps({"type": "checked", "problem": "", "feelings": list(voice.feelings), "model": voice.model})
    except ValueError as error:
        return dumps({"type": "checked", "problem": str(error)})


def test_real(key, settings, text, language, limit, tell):
    shutil.rmtree(RUN, ignore_errors=True)
    key, chosen = good_key(key), check_before(settings, text, language)
    if not 0 < limit <= 50:
        raise ValueError("The spending limit must be between ₹1 and ₹50.")
    lines = own_lines(text, language) or load(sorted(Path("/app/lines").glob("*.jsonl")), [language])
    lab = Lab(Sarvam(key, http=Browser(key)), chosen, Budget(limit), RUN / "clips")
    _start(lab, lines, 2000, tell, 0, keep=True)


def tidy(text):
    return clean(text, voices()["new"])


def clip(name):
    return (RUN / "clips" / Path(name).name).read_bytes()


def planted():
    return dumps(PLANTED)


# Predicting: a visitor locks a rule, then the voice is recorded and the rule is scored.

PROOF = Path("/proof")
PRACTICE_FEELING = "shout"  # moves the practice voice's pitch far enough to measure
HABITS = {
    "exact": "obeys a direction only when it is written exactly right",
    "loose": "also obeys misspelt directions and capitals",
    "early": "obeys a direction only near the start of the message",
}
now = {}  # the locked rule, its lab and its result


def proof_setup(settings, language, practice):
    """What the visitor can predict about, and the lines we suggest."""
    voice = voices()["new"] if practice else good_settings(settings)["new"]
    feelings = [PRACTICE_FEELING] if practice else [f for f in ("angry", "shout", *voice.feelings) if f in voice.feelings]
    ours = json.loads(Path("/app/lines/proof.json").read_text(encoding="utf8")).get(language, {"approved_by": "", "lines": []})
    kinds = {}
    for feeling in dict.fromkeys(feelings):
        mark = voice.feelings[feeling][0]
        kinds[feeling] = [{"id": k, "says": rules.KINDS[k], "example": rules.field_text(k, (ours["lines"] or [{"name": "Asha"}])[0]["name"], mark, feeling, language)}
                          for k in rules.kinds_for(language, feeling)]
    return dumps({"type": "proof_setup", "practice": practice, "language": language, "kinds": kinds, "approved_by": ours["approved_by"],
                  "lines": "\n".join(line["text"].replace("{field}", "{" + line["name"] + "}") for line in ours["lines"])})


def field_lines(text):
    """Lines as a visitor writes them: Hello {Asha Verma}, your parcel is here."""
    out = []
    for row in filter(None, map(str.strip, text.splitlines())):
        names = re.findall(r"\{([^{}]+)\}", row)
        if len(names) != 1:
            raise ValueError(f"Put one name in curly brackets in each line. This one needs a change: {row[:60]}")
        out.append({"text": row.replace("{" + names[0] + "}", "{field}"), "name": names[0]})
    return out


def lock_rule(practice, key, settings, language, feeling, changes, stays, lines, approved_by, limit):
    now.clear()
    shutil.rmtree(PROOF, ignore_errors=True)
    if practice:
        now["habit"] = random.choice(list(HABITS))
        lab = Lab(FakeSarvam((), random.randrange(10**6), obeys=now["habit"]), voices(), Budget(1e9), PROOF)
    else:
        key, chosen = good_key(key), check_before(settings, "", language)
        if not 0 < limit <= 50:
            raise ValueError("The spending limit must be between \u20b91 and \u20b950.")
        lab = Lab(Sarvam(key, http=Browser(key)), chosen, Budget(limit), PROOF)
    rule = rules.lock({"language": language, "feeling": feeling, "changes": changes, "stays": stays,
                       "lines": field_lines(lines), "approved_by": approved_by})
    price = 0 if practice else prove.cost(lab, rule)
    if not practice and price > limit:
        raise ValueError(f"This proof needs about \u20b9{price:.2f}, which is more than your limit of \u20b9{limit:.2f}. Raise the limit or shorten the lines.")
    now.update(rule=rule, lab=lab, practice=practice)
    return dumps({"type": "locked", "fingerprint": rule["fingerprint"], "locked_at": rule["locked_at"], "clips": prove.size(rule),
                  "cost": price, "practice": practice, "rule": rule})


def run_proof(tell):
    if "rule" not in now:
        raise ValueError("Lock your predictions first.")
    result = prove.prove(now["lab"], now["rule"], lambda done, total, stage: tell(dumps(
        {"type": "proof_progress", "done": done, "total": total, "stage": stage})))
    now["result"] = result
    tell(dumps({"type": "proof_done", "result": result, "practice": now["practice"], "spent": now["lab"].budget.spent,
                "habit": HABITS.get(now.get("habit"), "")}))


def proof_clip(name):
    return (PROOF / Path(name).name).read_bytes()


# The agent loop: write, speak, hear, judge, learn, and dig into what goes wrong.

LOOP = Path("/loop")
VOICES = Path("/voices.toml")     # where the settings from the page are written, to be read back
HIDEABLE = ("digits", "ending", "loop")  # planted faults with a cause that can be worked out
WILD = ("zero", "tail", "code", "english", "echo", "filler")
POOLS = {"feelings": tuple(FLAT), "details": tuple(details.FAULTS), "mirror": tuple(mirror.FAULTS), "pairs": tuple(pairs.FAULTS), "strain": tuple(strain.FAULTS), "sweep": tuple(SWEEP_PLANTED)}
# Faults that a plain voice shows, so a run in every language can meet them. Each lives in one language, or in one family.
SHOWS = {"mistakes": tuple(SWEEP_PLANTED), "limits": ("code", "english", "echo", "filler", "tail", "inflate"), "details": tuple(details.FAULTS), "feelings": ("flatsad",),
         "mirror": tuple(mirror.FAULTS), "pairs": tuple(pairs.FAULTS), "strain": tuple(strain.FAULTS)}
EXAMINED = ("mistakes", "sweep", "limits", "details", "mirror", "pairs")      # tests whose faults rest on what a listener wrote down
LOOP_HABITS = {**HABITS, "emoji": "obeys directions, and an angry emoji too", "tolerant": "also obeys a direction with spaces inside it or the wrong closing bracket"}
MOST_EVERY = 900       # most clips of a run in every language. With a key, the spending limit comes long before
trip = {}


def about():
    """What the setup screen offers."""
    return dumps({"languages": {code: row.name for code, row in LANGUAGES.items()}, "scenes": {k: v[0] for k, v in SITUATIONS.items()},
                  "threats": {k: {"typed": v[0], "title": v[1], "harm": v[2]} for k, v in THREATS.items()},
                  "kinds": {k: {"title": v[0], "asks": v[1], "goal": goal} for goal, rows in (("limits", KINDS), ("details", details.KINDS), ("mirror", mirror.KINDS)) for k, v in rows.items()}, "styles": list(focus.STYLES), "planted": hearing.PLANTED, "cards": {row["id"]: {"title": row["title"], "asks": row["asks"]} for row in amount_ideas()},
                  "strains": strain_ideas(), "starters": pairs.STARTERS, "areas": list(areas.AREAS.values()),
                  "amounts": {"ending": SAYS["ending"], "size": SAYS["size"]},
                  "hypotheses": [c._asdict() for c in CHECKS], "seeds": SEEDS, "categories": CATEGORIES, "fixes": FIXES, "suspects": digits.SUSPECTS})


def read_focus(text, live, key, settings):
    """A request in plain words becomes a plan the visitor can change. Only Sarvam 105B costs anything here, and only with a key."""
    think = Sarvam(good_key(key), http=Browser(key)).think if live and key else None
    card = focus.read(text, think and (lambda *asked: think(*asked)[0]))
    return dumps({"type": "focus", "card": {**card, "checks": focus.matching(text, [(c.id, f"{c.title}. {c.asks}") for c in CHECKS])}})


def read_notebook(text):
    """A notebook from a file. Anything with the wrong shape is turned down."""
    return dumps({"type": "notebook", "notes": Notebook("", text).all_but_empty()})


def merge_notebooks(text, voice, others):
    """Adds what the team's stored runs learned to the notebook in this browser. One bad file does not stop the rest."""
    book, new = Notebook(voice, json.loads(text or "{}")), 0
    for other in json.loads(others):
        try:
            new += book.merge(other)
        except BadNotebook:
            continue
    return dumps({"type": "merged", "notes": book.all_but_empty(), "new": new})


def judge_lessons(text, said):
    """What people decided about lessons: {voice: {"3": "heard"}}. Only code writes the notebook, so the page asks for the change here."""
    book, done = Notebook("", json.loads(text or "{}")), 0
    for voice, answers in json.loads(said).items():
        book = Notebook(voice, book.dump())
        done += sum(book.judge(int(number), what) for number, what in answers.items())
    return dumps({"type": "judged", "notes": book.all_but_empty(), "done": done})


def compare_once(seed, tell):
    """One pretend voice, tested with and without the notebook, while the visitor watches."""
    job = compare.jobs(1, compare.HELD_OUT, seed=int(seed))[0]
    for learns in (False, True):
        compare.arm(job[0], job[1], learns, step=lambda **more: tell(dumps({"type": "compare", **more})))
    tell(dumps({"type": "compared", "hidden": [HARDER[name] for name in job[0]]}))


def writer(ideas_key, sarvam_key):
    """Who writes new check ideas: DeepSeek with its own key, else DeepSeek on Sarvam's Token Factory with the Sarvam key, else nobody (code writes them)."""
    ideas_key, sarvam_key = ideas_key.strip(), sarvam_key.strip()
    if ideas_key:
        return DeepSeek(ideas_key, Browser(ideas_key, DEEPSEEK, bearer=True)).think
    if sarvam_key:
        return DeepSeek(sarvam_key, Browser(sarvam_key, TOKEN_FACTORY), model=TOKEN_FACTORY_MODEL).think
    return None


def run_loop(live, key, settings, language, scene, goal, hidden, limit, tests, seed, tell, notes="", wanted="", voice=0, second_key="", owner=False, ideas_key="", queue="", share=False, shuffle=False, suspects=True, every=False, ideas=""):
    """`every` runs each idea in all of the languages, one clip each, instead of one language for the whole run.
    `ideas` are the voice ideas for a "pairs" run, as the page keeps them. They are checked again here, whoever wrote them."""
    trip.clear()
    random.seed(int(seed))      # the same seed makes the same simulation, clip for clip
    shutil.rmtree(LOOP, ignore_errors=True)

    sent = set()

    def say(kind, **more):
        agent = trip.get("agent")
        for clip in more.get("clips", []) + more.get("evidence", []):
            # The sound goes to the page as it is made, so it can be stored with the run.
            for name in filter(None, (clip.get("clip"), (clip.get("tone") or {}).get("plain_clip"), (clip.get("feeling") or {}).get("plain_clip"), (clip.get("mirror") or {}).get("clip"))):
                if name not in sent:
                    sent.add(name)
                    tell(dumps({"type": "sound", "name": name}))
        extra = {"made": agent.made, "spent": agent.lab.budget.spent} if agent else {}
        if kind in ("case", "done"):
            extra["map"] = agent.coverage()
            if every:
                pass        # the grid says it all
            elif goal == "customer":
                extra["threats"] = threat_summary(agent)
            elif goal == "strain":
                extra["strain"] = strain.summary(agent)
            elif goal == "feelings":
                extra["feelings"] = feelings.summary(agent)
            elif goal in ("limits", "details", "mirror"):
                extra["kinds"] = limit_summary(agent)
        if kind == "done":
            extra["costs"] = {k: round(v, 4) for k, v in agent.lab.budget.by_kind.items()}
            extra["took"] = agent.lab.api.took
            extra["calls"] = dict(agent.lab.api.calls)
        tell(dumps({"type": "loop", "kind": kind, **extra, **more}))

    def sending(op, account, request):
        """One request of a service check, as it goes out."""
        say("sending", op=op, account=account, text=str((request or {}).get("text") or "")[:200])

    # "random" gives every test a language of its own, out of all of them. A repeated run names the ones it had.
    luck, asked = random.Random(f"cast {seed}"), list(LANGUAGES) if language == "random" else language.split(",")
    language, languages = asked[0], asked
    wanted = focus.check(json.loads(wanted)) if wanted else None
    planted, only, habit, Loop = [], {}, "", {"customer": CustomerText, "limits": Limits, "feelings": feelings.Feelings, "details": details.Details, "mirror": mirror.Mirror, "strain": strain.Strain, "api": Surface}.get(goal, Explorer)
    every = bool(every) or goal in ("sweep", "pairs")
    extra_ideas = {"pairs": pairs.vet(json.loads(ideas) if ideas else pairs.STARTERS)[0]} if goal == "pairs" else {}
    if goal == "pairs" and not extra_ideas["pairs"]:
        raise ValueError("None of these ideas can be tested. Write some new ones first.")
    if every:
        Loop = EVERY.get(goal, Loop)
    def book(lab):
        """An empty text means no notebook, and {} means a new one."""
        name = lab.voices["new"].model if live else f"pretend voice {voice}, {hidden} hidden"
        return Notebook(name, json.loads(notes)) if notes and (live or voice) else None
    if live:
        key, chosen = good_key(key), good_settings(settings) if len(asked) > 1 or shuffle else check_before(settings, "", language)
        if not 0 < limit <= 50:
            raise ValueError("The spending limit must be between \u20b91 and \u20b950.")
        more = {}
        other, ideas = None, None
        if goal == "api" or queue:
            second_key = second_key.strip()
            if second_key and good_key(second_key) == key:
                raise ValueError("The second key is the same as the first. Use a key from a different account, or leave it empty.")
            other, ideas_key = Sarvam(second_key, http=Browser(second_key)) if second_key else None, ideas_key.strip()
            ideas = writer(ideas_key, key)     # only writes checks of the service
        api = Watched(Sarvam(key, http=Browser(key)), say)
        if goal == "api" or queue:     # every request a check makes is kept as its evidence
            api = Recorded(api, before=sending)
            other = Recorded(other, "second", api.trail, sending) if other else None
        lab = Lab(api, chosen, Budget(limit), LOOP)
        try:
            found = None
            if len(asked) > 1 or shuffle:
                languages = lab.cast(asked, luck if shuffle else None)
                if not languages:
                    raise ValueError("This model has no speaker for the chosen language, so nothing was tested. Choose another one, or Random.")
                language = languages[0]
            found = lab.ready(language)
        except ApiError as problem:
            raise ValueError(_why_not(problem, lab.voices["new"].model, language)) from None
        if found:
            tell(dumps({"type": "speakers", "language": language, "speakers": found, "all": lab.voices["new"].speakers}))
        think = lab.think
        if goal in EXAMINED:
            more.update(exam=True, ears=True)
            with contextlib.suppress(OSError, KeyError):      # an older voice, to tell a fault of this one from a mistake of the listener. Without it, no fault gets the best grade
                chosen.setdefault("control", replace(public_voice(), name="control"))
        if goal == "api":   # new check ideas are written by DeepSeek. Without its key, code writes them
            think, more = ideas, {"queue": json.loads(queue) if queue else None, "other": other, "owner_ok": bool(owner), "share": bool(share)}
        agent = Loop(lab, language, scene, random.randrange(10**6), think, say, looks=max(4, min(120, int(tests))), notes=book(lab), wanted=wanted, **extra_ideas, **more)
    else:
        if goal == "customer":
            habit = (random.Random(f"habit {voice}") if voice else random).choice(list(LOOP_HABITS))
        elif goal == "api":
            planted = random.sample(tuple(API_PLANTED), max(0, min(6, 2 * int(hidden), len(API_PLANTED))))
        elif every:
            pool = SHOWS["mistakes" if goal == "sweep" else goal]
            planted = (random.Random(f"faults {voice}") if voice else random).sample(pool, max(0, min(3, int(hidden), len(pool))))
            where = random.Random(f"where {voice}") if voice else random
            for bug in planted if goal != "sweep" and goal != "mistakes" else []:       # those two say where they are themselves
                home = where.choice([code for code in asked if code != "en-IN"] or asked)
                family = next((group for group in RELATED if home in group), (home,))
                only[bug] = list(family) if where.random() < 0.5 else [home]
        else:
            # A numbered voice keeps its faults from run to run, so there is something to learn about it.
            pool = POOLS.get(goal) or (HIDEABLE + WILD if voice and goal == "limits" else HIDEABLE)
            pool = pool + (tuple(LOOP_PLANTED) if goal == "limits" and not voice else ())
            planted = (random.Random(f"faults {voice}") if voice else random).sample(pool, max(0, min(3, int(hidden))))
        fake = FakeSarvam(tuple(planted), random.randrange(10**6), often=0.85, obeys=habit or "exact", only=only, **({"acts": True, "says": pairs.aloud if goal == "pairs" else details.aloud} if goal in ("feelings", "details", "pairs") else {}))
        api, other, ideas = Watched(fake, say), fake.other(), None
        if goal == "api" or queue:
            api = Recorded(api, before=sending)
            other = Recorded(other, "second", api.trail, sending)
        lab = Lab(api, voices(), Budget(1e9), LOOP)
        more = {"other": other, "owner_ok": bool(owner), "queue": json.loads(queue) if queue else None} if goal == "api" else {"exam": True, "ears": True} if goal in EXAMINED else {}
        agent = Loop(lab, language, scene, random.randrange(10**6), None, say, looks=max(4, min(120, int(tests))), notes=book(lab), wanted=wanted, **extra_ideas, **more)
    mixed = len(languages) > 1 or every
    if goal == "api":
        agent.languages, agent.every = languages, every
    elif every:
        agent.mix(languages)
        agent.max_clips = MOST_EVERY
    elif mixed and hasattr(agent, "voice") and goal == "customer":
        language = luck.choice(languages)      # learning what this voice sounds like is paid for again in every language, so one has to do
        agent.language = language
    elif mixed:
        agent.mix(languages)
        agent.looks = min(max(4, min(120, int(tests))), len(agent.points))
    one = "Every language" if every and len(languages) == len(LANGUAGES) else f"{len(languages)} languages" if every and len(languages) > 1 else "Mixed languages" if mixed and goal != "customer" else LANGUAGES[language].name
    trip.update(agent=agent, live=live, planted=planted, goal=goal)
    say("start", live=live, goal=goal, every=every, language=one, scene=SITUATIONS[scene][0], model=lab.voices["new"].model,
        styles=agent.styles, feels=agent.feels, looks=agent.looks, focus=wanted, book=agent.notes and agent.notes.voice, lessons=len(agent.notes.trusted(agent.GOAL)) if agent.notes else 0, **extra_ideas)
    if mixed or shuffle:
        speakers = lab.voices["new"].speakers
        say("cast", languages=languages, speakers={code: list(speakers.get(code, []))[:2] for code in languages} if live else {},
            left_out=[LANGUAGES[code].name for code in asked if code not in languages])
    works = True
    if goal != "api" and queue and not live:      # a real voice was tried before the start. One that refuses everything would look as if it kept the rules
        try:
            lab.ready(language)
        except ApiError:
            works = False
    if goal != "api" and queue and works:
        # The ideas about the service that were ticked beside the voice test. They share its limit, and nothing new is written.
        # They go first: a person chose each of them, and the voice test uses up whatever money there is.
        if not live:
            extra = random.Random(f"service {voice}").sample(tuple(API_PLANTED), 1) if int(hidden) else []
            planted += extra
            fake.bugs |= set(extra)
        service = Surface(lab, language, scene, int(seed), ideas, say, other=other, owner_ok=bool(owner), share=bool(share), queue={**json.loads(queue), "rounds": 1, "auto": False})
        say("stage", stage="service")
        service.languages, service.every = languages, every
        service.run()
        if not live:
            fake.bugs -= set(extra)      # what is wrong with the service must not colour the voice test
    agent.try_listed = bool(suspects)
    why = agent.run()
    if why not in ("spending limit", "refused"):
        agent.finish()
    say("done", why=why, refusal=getattr(agent, "refusal", None), live=live, memory=agent.memory, unexplained=agent.unexplained, hidden=[{**PLANTED, **HARDER, **LOOP_PLANTED, **API_PLANTED, **SWEEP_PLANTED, **FLAT, **details.FAULTS, **mirror.FAULTS, **pairs.FAULTS, **strain.FAULTS}[name] + (f" (only in {', '.join(LANGUAGES[code].name for code in only[name])})" if name in only else "") for name in planted] + ([f"This voice {LOOP_HABITS[habit]}"] if habit else []))


def _why_not(problem, model, language):
    """What to tell somebody whose voice cannot start. Nothing has been tested at this point."""
    name, known = LANGUAGES[language].name, offered_speakers(problem.message)
    if known:
        codes = {part for speaker in known for part in speaker.split("_")[1:]}
        others = [row.name for code, row in LANGUAGES.items() if {code[:2], "or" if code == "od-IN" else ""} & codes]
        return f"This model has no {name} speaker, so nothing was tested. " + (f"It speaks {', '.join(others)}. Choose one of those under Voice and language." if others else "Check the speakers in Settings.")
    no = refusal(problem, model)
    if not no["status"]:
        return "Sarvam did not answer, so nothing was tested. Check your connection and try again."
    return f"The voice refused a one-word test, so nothing was tested. It answered {no['status']}" + (f": {no['says']}" if no["says"] else ".") + " Check the model and the speakers in Settings."


def scout(live, ideas_key, settings, count, second, past, sarvam_key="", share=False, have="", wish=""):
    """Burst mode: write new checks and hand them back to be queued. Nothing is tested here. With a key DeepSeek writes them, also
    for a simulation. `have` lists the titles already written. `wish` is what the person asked for, in plain words."""
    from offscript import spec
    from offscript.surface import CHECKS
    cap = good_settings(settings)["new"].max_chars if live else voices()["new"].max_chars
    if ideas_key.strip():
        good_key(ideas_key.strip())
    think = writer(ideas_key, good_key(sarvam_key.strip()) if sarvam_key.strip() else "")
    if wish.strip() and not think:
        raise ValueError("Built-in code cannot follow a request in words. Add a Sarvam or DeepSeek key in Settings, or empty the box.")
    history = [(item.get("spec"), item.get("status", ""), item["title"], str(item.get("detail", ""))) for item in json.loads(past or "[]") if item.get("title")]
    if think and not share:
        history = []        # what we found on a real voice does not go to another company's model
    known = [c.title for c in CHECKS] + [h[2] for h in history] + [str(title) for title in json.loads(have or "[]")]
    count = max(1, min(10, int(count)))
    try:
        ideas = (spec.from_model(think, known, cap, n=count, history=history, checks=[f"{c.id}: {c.title}. {c.asks}" for c in CHECKS], wish=wish) if think
                 else spec.more_from_code(history, known, count))
    except (ApiError, NoAccess, spec.NoIdeas, OSError) as problem:
        raise ValueError(f"DeepSeek wrote no ideas. {problem}") from None
    before = ideas
    if think:
        ideas = spec.rewrite(think, ideas, known, cap, second=bool(second))
    ready, dropped, mended = [], [], sum(new is not old for new, old in zip(ideas, before))
    for idea in ideas:
        problems = spec.problems(idea, cap, second=bool(second), defined=bool(think))
        idea["seed"] = spec.seed_of(idea)
        (dropped if problems else ready).append(idea if not problems else {"title": str(idea.get("title", "")), "why": problems[0]})
    return dumps({"type": "scouted", "ideas": ready, "dropped": dropped, "mended": mended, "by": "DeepSeek" if think else "code"})


def voice_ideas(ideas_key, sarvam_key, count, have, wish="", results="", share=False, covered="", area="", papers=""):
    """New voice tests from DeepSeek: one thing written two ways. Code checks each idea, and nothing is said aloud here."""
    if ideas_key.strip():
        good_key(ideas_key.strip())
    think = writer(ideas_key, good_key(sarvam_key.strip()) if sarvam_key.strip() else "")
    if not think:
        raise ValueError("DeepSeek needs a key to write ideas. Add your Sarvam key in Settings, or use the ideas below.")
    try:
        found, dropped = pairs.write(think, count, json.loads(have or "[]"), wish, json.loads(results or "[]") if share else (), json.loads(covered or "{}"), area, json.loads(papers or "[]"))      # results leave only with the person's OK
    except (ApiError, NoAccess, pairs.NoIdeas, OSError) as problem:
        raise ValueError(f"DeepSeek wrote no ideas. {problem}") from None
    return dumps({"type": "paired", "ideas": found, "dropped": dropped})


def fix_check(item, wish, ideas_key, sarvam_key, settings, live, second):
    """Proposes a repair for a check whose request was wrong: by a model if there is a key, else by rule. Nothing is sent to the voice."""
    item = json.loads(item)
    voice = good_settings(settings)["new"] if live else voices()["new"]
    think = writer(ideas_key, good_key(sarvam_key.strip()) if sarvam_key.strip() else "")
    if think:
        try:
            fix = repair.ask(think, item, voice.model, wish, [name for names in voice.speakers.values() for name in names])
        except (ApiError, NoAccess, OSError) as problem:
            raise ValueError(f"DeepSeek could not be asked. {problem}") from None
    else:
        fix = (item.get("fault") or {}).get("fix")
        if not fix:
            raise ValueError("The built-in rules know no fix for this. Add a key in Settings so DeepSeek can look at it, or edit the request by hand.")
    wrong = repair.problems(fix["patch"], fix["spec"], voice.max_chars, bool(second))
    return dumps({"type": "fixed", "id": item["id"], "by": "DeepSeek" if think else "built-in rules", "problem": f"This fix cannot be used as it is: {wrong[0]}." if wrong else "", **fix})


def vet_fix(check_id, patch, idea, settings, live, second):
    """Every fix passes here before it is saved, also one written by hand."""
    cap = (good_settings(settings) if live else voices())["new"].max_chars
    wrong = repair.problems(json.loads(patch or "{}"), json.loads(idea) if idea else None, cap, bool(second))
    return dumps({"type": "vetted", "id": check_id, "problem": f"Not saved: {wrong[0]}." if wrong else ""})


def calibrate(check_id, idea, language):
    """Is the judge itself right? Runs one check on a healthy pretend voice, where it must hold, and on a voice with each
    planted fault, where the right one must make it break. Free: no Sarvam request is made."""
    idea = json.loads(idea) if idea else None
    if not idea and check_id not in {c.id for c in CHECKS}:
        raise ValueError("This hypothesis has no runnable check, so there is nothing to test the judge on.")

    def verdict(*bugs):
        told, fake = [], FakeSarvam(bugs, 7, often=1.0)
        lab = Lab(fake, voices(), Budget(1e9), RUN / "calibrate")
        Surface(lab, language, "payment", 1, None, lambda kind, **more: told.append(more) if kind == "check" else None, other=fake.other(), owner_ok=True,
                queue={"specs": [idea], "listen": True} if idea else {"ids": [check_id]}).run()
        return told[-1] if told else {"status": "skipped", "detail": "The scope check dropped it."}

    healthy, faults = verdict(), {**LOOP_PLANTED, **API_PLANTED}
    return dumps({"type": "calibrated", "id": check_id, "healthy": healthy["status"], "detail": healthy["detail"], "tried": len(faults),
                  "caught": [says for bug, says in faults.items() if verdict(bug)["status"] == "broke"]})


def _entry(index):
    agent = trip.get("agent")
    if not agent or not 0 <= index < len(agent.memory):
        raise ValueError("That finding belongs to an earlier run. Start a new one.")
    return agent, agent.memory[index]


def loop_again(index, repaired, tell):
    """Runs one remembered fault again. `repaired` uses a simulated voice without the hidden faults, or cleans the customer's text first."""
    agent, entry = _entry(index)
    if trip["goal"] == "customer":
        agent.cleaning = repaired
    elif not trip["live"]:
        agent.lab.api._api.bugs = set() if repaired else set(trip["planted"])
    agent.max_clips = agent.made + 100
    try:
        tell(dumps({"type": "loop", "kind": "rechecked", "index": index, "repaired": repaired, **again(agent, entry)}))
    finally:
        agent.cleaning = False
    if not trip["live"] and trip["goal"] != "customer":
        agent.lab.api._api.bugs = set(trip["planted"])


def recheck_all(items, key, settings, limit, tell):
    """Says every saved fault again, for example after the model was updated."""
    items = json.loads(items)
    key = good_key(key)
    if not 0 < limit <= 50:
        raise ValueError("The spending limit must be between \u20b91 and \u20b950.")
    lab = Lab(Sarvam(key, http=Browser(key)), good_settings(settings), Budget(limit), LOOP)
    recheck_each(lab, items, lambda **more: tell(dumps({"type": "rechecked_all", **more})))


def recheck_each(lab, items, say):
    loops = {"limits": Limits, "details": details.Details}
    for number, item in enumerate(items, 1):
        where = {"run": item["run"], "index": item["index"], "number": number, "of": len(items)}
        if item["goal"] not in REPLAYS and not item["entry"].get("digits"):
            say(**where, verdict="cannot rerun here", failed=0, takes=0)
            continue
        amounts = any("ending" in test["point"] for test in (item["entry"].get("rule") or {}).get("tests", []))      # found by a run in every language
        agent = (Sweep if amounts else loops.get(item["goal"], Explorer))(lab, item["language"], item["scene"], 0, None, lambda kind, **more: None, max_clips=1000)
        try:
            result = recheck(agent, item["entry"])
        except OutOfBudget:
            return say(**where, verdict="stopped at your limit", failed=0, takes=0, last=True)
        except (ApiError, NoAccess, Refused) as problem:
            say(**where, verdict="cannot tell", failed=0, takes=0, why=str(getattr(problem, "status", "")))
            continue
        say(**where, verdict=result["verdict"], failed=result["failed"], takes=result["takes"], spent=lab.budget.spent)
    say(done=True, spent=lab.budget.spent)


def loop_pack(index):
    """A listening test for one finding, or with index -1 for the clips the machine could not decide about."""
    if index == -1:
        if not trip.get("agent"):
            raise ValueError("Those clips belong to an earlier run. Start a new one.")
        made, answers = pack.from_unsure(trip["agent"], loop_clip)
    else:
        agent, entry = _entry(index)
        agent.max_clips = agent.made + 60
        made, answers = pack.from_loop(agent, entry, loop_clip)
    return dumps({"type": "loop", "kind": "packed", "index": index, "pack": pack.dumps(made), "key": pack.dumps(answers), "id": made["id"], "pairs": len(made["trials"])})


def loop_clip(name):
    return (LOOP / Path(name).name).read_bytes()


# Any step can be done again from what was stored, so nobody has to take our word for it.

def _hands(live, key, settings):
    """The models to ask again: the ones of this session, or fresh ones for a stored run."""
    agent = trip.get("agent")
    if agent and trip["live"] == live:
        return agent.lab.api._api
    if not live:
        raise ValueError("The pretend voice only remembers clips from its own session. Start a new simulation to run this step again.")
    return Sarvam(good_key(key), http=Browser(key))


def picture(sound, plain):
    """The sound as something to look at, and the ordinary take beside it if there is one."""
    return dumps({"type": "picture", "clip": tone.picture(sound.to_bytes()), "plain": tone.picture(plain.to_bytes()) if plain else None})


def redo(step, given, sound, live, key, settings):
    """Runs one step again with exactly the same input. Returns what came out this time."""
    given = json.loads(given)
    sound = sound.to_bytes() if sound else None
    if step == "speak":
        wav, meta = _hands(live, key, settings).speak(given["request"], timeout=90)
        name = f"again-{random.randrange(10**9)}.wav"
        LOOP.mkdir(exist_ok=True)
        (LOOP / name).write_bytes(wav)
        out = {"clip": name, "request_id": meta.get("request_id"), "warnings": meta.get("warnings") or [], "measures": tone.measure(wav), "before": tone.measure(sound) if sound else None}
    elif step == "hear":
        out = {"text": _hands(live, key, settings).listen(sound, given["language"])["text"]}
    elif step == "judge":
        out = {"answers": _hands(live, key, settings).judge(given["state"], given["questions"])[0]}
    elif step == "write":
        out = {"reply": _hands(live, key, settings).think(given["prompt"], given.get("most", 500))[0]}
    elif step == "facts":
        line = Line("again", given["language"], given["text"], tuple(Fact(f["key"], f["kind"], f["value"], (), f["written"]) for f in given["facts"]))
        out = {"facts": [{"key": r.key, "status": r.status, "heard": r.heard} for r in facts.check(line, given["heard"])]}
    elif step == "plain":
        # The same words by the same speaker, without the feeling, so there is something to compare with.
        wav, meta = _hands(live, key, settings).speak({**given["request"], "text": given["text"]}, timeout=90)
        name = f"plain-{random.randrange(10**9)}.wav"
        LOOP.mkdir(exist_ok=True)
        (LOOP / name).write_bytes(wav)
        take, plain = feelings.measure(sound), feelings.measure(wav)
        result = feelings.compare(given["asked"], take, plain) if take and plain and not plain["breath"] else None
        out = {"clip": name, "request_id": meta.get("request_id"), "feeling": {**result, "plain_clip": name, "noticed": feelings.in_words(result)} if result else None}
    elif step == "tone":
        ruler = given["ruler"]
        verdict, share, likeness = tone.sounds_like(tone.Direction(ruler["name"], tuple(ruler["way"]), ruler["length"]), tone.measure(sound), ruler["plain"])
        out = {"verdict": verdict, "share": round(share, 2), "likeness": round(likeness, 2)}
    else:
        raise ValueError("That step cannot be run again.")
    return dumps({"type": "redone", "step": step, **out})


# Listening: the page writes the files, and people send them to each other. Nothing passes through a server.

def make_pack(calm, upset):
    if "result" not in now:
        raise ValueError("Finish a proof first. Its clips go into the listening test.")
    if len(calm) != len(upset):
        raise ValueError("Add the same number of calm and upset recordings, in the same order.")
    made, answers = pack.from_proof(now["result"], proof_clip, list(zip([x.to_bytes() for x in calm], [x.to_bytes() for x in upset])))
    return dumps({"type": "pack_made", "pack": pack.dumps(made), "key": pack.dumps(answers), "id": made["id"], "pairs": len(made["trials"])})


def pack_results(key, sheets):
    try:
        found = pack.results(json.loads(key), [json.loads(sheet) for sheet in sheets])
        return dumps({"type": "pack_results", **found, "written_says": pack.written_says(found["written"])})
    except json.JSONDecodeError:
        raise ValueError("One of these files is damaged, or is not one of ours.") from None
