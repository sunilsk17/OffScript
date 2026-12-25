"""Blind listening. A person hears clips in random order and is never told what was asked of the voice."""

import json
import random
import re
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import checks
from .config import ROOT
from .languages import LANGUAGES

PAGE = Path(__file__).with_name("review.html")
QUESTIONS = {
    "words": ("Does the voice say exactly this?", [
        ["exact", "Yes, every word"], ["different", "A word or number is different"], ["extra", "Extra words"],
        ["broken", "Cut off or broken sound"], ["unsure", "Not sure"]]),
    "asks": ("Is this person asking or telling?", [["asking", "Asking"], ["telling", "Telling"], ["unsure", "Not sure"]]),
    "tone": ("How does this person sound?", [["calm", "Calm"], ["sad", "Sad"], ["angry", "Angry or upset"], ["unsure", "Not sure"]]),
    "mood": ("Does the mood change after the first sentence?", [["changes", "Yes, it changes"], ["same", "No, same mood"], ["unsure", "Not sure"]]),
}
WRONG = {"different", "extra", "broken"}
UNSURE, SURE = 20, 10    # most clips of each sort in one sitting
HINT = "statements that go up"   # stands where a finding's number would, so the votes are counted the same way


def question_for(check):
    return {"question sounds like a statement": "asks", "feeling does not stop": "mood"}.get(check, "words")


def wrong_answers(kind, clip):
    """The answers that mean a fault. They depend on what this clip should sound like, so a plain twin can differ from its suspect."""
    if kind == "asks":
        return ["telling" if clip.text.rstrip().endswith("?") else "asking"]
    if kind == "mood":
        return ["same" if clip.variant.family == "closing" else "changes"]
    return sorted(WRONG)


def queue(agent, passes=12, seed=0):
    """Clips worth hearing: failing takes, their plain twins, and some clips the machine was happy with."""
    items, taken = [], {}

    def add(clip, role, number, kind):
        known = taken.get((clip.id, kind))
        if not known:
            known = taken[clip.id, kind] = {"clip": clip.path.name, "line": clip.line.text, "language": clip.line.language,
                                            "question": kind, "role": role, "finding": number, "also": [],
                                            "wrong": wrong_answers(kind, clip)}
            items.append(known)
        elif number and [role, number] != [known["role"], known["finding"]]:
            known["also"].append([role, number])    # heard once, counted for each finding that uses it

    for number, found in enumerate(agent.findings, 1):
        if found.check.startswith(("setting ignored", "customer text")):
            continue  # measured, not heard
        kind = question_for(found.check)
        for clip in found.clips[:4]:
            add(clip, "suspect", number, kind)
        for clip in found.control_clips[:2]:
            add(clip, "twin", number, kind)
    asked, told = ([c for c in agent.clips.values() if checks.sounds_asked(c) is up] for up in (True, False))
    if asked:
        for role, clips in (("suspect", asked), ("twin", told)):
            for clip in random.Random(seed).sample(clips, min(4, len(clips))):
                add(clip, role, HINT, "asks")
    happy = [c for c in agent.clips.values() if not c.flags and c.transcript]
    for clip in random.Random(seed).sample(happy, min(passes, len(happy))):
        add(clip, "passed", None, "words")
    unsure = [c for c in agent.clips.values() if checks.doubt(c)]
    for clip in random.Random(seed).sample(unsure, min(UNSURE, len(unsure))):
        add(clip, "unsure", None, "words")
    random.Random(seed).shuffle(items)
    return items


def loop_queue(explorer, seed=0):
    """Clips from the agent loop: those it could not decide about, hidden among clips it was sure of.

    The sure ones are not padding. They show how often the machine is right when it does decide.
    """
    sorts, items, luck = {"unsure": [], "suspect": [], "passed": []}, [], random.Random(seed)
    for point, clip in explorer.heard:
        serious = any(f.severity in (checks.S1, checks.S2) for f in clip.flags)
        sorts["unsure" if checks.doubt(clip) else "suspect" if serious else "passed"].append((point, clip))
    for role, most in (("unsure", UNSURE), ("suspect", SURE), ("passed", SURE)):
        found = [pair for pair in sorts[role] if pair[1].transcript or role != "passed"]
        for point, clip in luck.sample(found, min(most, len(found))):
            kind, wrong = explorer.question(point, clip)
            items.append({"clip": clip.path.name, "line": clip.line.text, "language": clip.line.language, "question": kind,
                          "role": role, "finding": None, "also": [], "wrong": wrong, "why": checks.doubt(clip)})
    luck.shuffle(items)
    return items


def votes_path(run):
    return ROOT / "votes" / f"{run}.jsonl"


def read_votes(run):
    path = votes_path(run)
    if not path.exists():
        return {}
    latest = {}
    for row in path.read_text(encoding="utf8").splitlines():
        vote = json.loads(row)
        latest[vote["clip"], vote["question"], vote["by"]] = vote  # changing your mind replaces your old vote
    return latest


def tally(items, votes):
    """For each finding, in clips: (suspects heard as wrong, suspects judged, twins heard as wrong, twins judged).

    A clip was heard as wrong when more than half of the people who were sure say so.
    """
    counts, passed, answers = {}, [0, 0], {}
    for (clip, kind, _), vote in votes.items():
        if vote["answer"] != "unsure":
            answers.setdefault((clip, kind), []).append(vote["answer"])
    for item in items:
        said = answers.get((item["clip"], item["question"]))
        if not said:
            continue
        wrong = sum(answer in item.get("wrong", WRONG) for answer in said) > len(said) / 2
        if item["role"] == "unsure":
            continue        # the machine said nothing here, so there is nothing to confirm
        if item["role"] == "passed":
            passed = [passed[0] + wrong, passed[1] + 1]
            continue
        for role, finding in [[item["role"], item["finding"]], *item.get("also", [])]:
            row = counts.setdefault(finding, [0, 0, 0, 0])
            start = 0 if role == "suspect" else 2
            row[start] += wrong
            row[start + 1] += 1
    return counts, passed


def agreement(items, votes):
    """How often people agree with the machine when it was sure, and what they say when it was not.

    A clip is settled when at least two people were sure and most of them agree.
    """
    answers, people = {}, set()
    for (clip, kind, by), vote in votes.items():
        answers.setdefault((clip, kind), []).append(vote["answer"])
        people.add(" ".join(by.split()).casefold())
    out = {"people": len(people), "agreed": 0, "judged": 0, "sure": 0, "unsure": 0, "wrong": [], "fine": [], "open": []}
    for item in items:
        if item["role"] == "twin" or item["finding"] == HINT:
            continue        # the machine was not asked about these on their own
        said = [a in item.get("wrong", WRONG) for a in answers.get((item["clip"], item["question"]), []) if a != "unsure"]
        heard = None if len(said) < 2 or sum(said) * 2 == len(said) else sum(said) * 2 > len(said)
        if item["role"] == "unsure":
            out["unsure"] += 1
            out["open" if heard is None else "wrong" if heard else "fine"].append(item["clip"])
        else:
            out["sure"] += 1
            if heard is not None:
                out["judged"] += 1
                out["agreed"] += heard is (item["role"] == "suspect")
    return out


def agreement_says(found):
    """The same, in sentences."""
    out = []
    if found["judged"]:
        out.append(f"When the machine was sure, people agreed with it on {found['agreed']} of {found['judged']} clips.")
    elif found["sure"]:
        out.append(f"Nobody can say yet how often the machine is right: none of the {found['sure']} clips it was sure of has two clear answers.")
    if found["unsure"]:
        out.append(f"The machine could not decide on {found['unsure']} clips. People heard {len(found['wrong'])} as wrong and "
                   f"{len(found['fine'])} as fine. {len(found['open'])} still need two people who agree.")
    return out


def verdict(row):
    if not row or not row[1]:
        return "waiting for a listener"
    bad, judged, twin_bad, twin_judged = row
    said = f"{bad} of {judged} suspect clips heard as wrong" + (f", {twin_bad} of {twin_judged} plain ones" if twin_judged else "")
    if bad >= 2 and bad / judged >= 0.5 and bad / judged > (twin_bad / twin_judged if twin_judged else 0):
        return f"CONFIRMED BY EAR ({said})"
    return f"not confirmed ({said})"


def handler(run, folder):
    items = json.loads((folder / "review.json").read_text(encoding="utf8"))
    clips = {item["clip"] for item in items}
    # Never the role. The written line is shown only where it is needed, because its full stop or ? gives the answer away.
    shown = [{k: item[k] for k in ("clip", "line", "language", "question")} | ({} if item["question"] == "words" else {"line": ""}) for item in items]

    class Page(BaseHTTPRequestHandler):
        def _ours(self):
            """Only this machine's own page may talk to us."""
            port = self.server.server_address[1]
            hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
            origin = self.headers.get("Origin")
            return self.headers.get("Host") in hosts and (not origin or origin.split("://")[-1] in hosts)

        def _send(self, status, body=b"", kind="application/json"):
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if not self._ours():
                return self._send(403)
            if self.path == "/":
                return self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
            if self.path == "/items":
                done = [[by, clip, kind] for clip, kind, by in read_votes(run)]
                asks = {name: {"ask": ask, "answers": answers} for name, (ask, answers) in QUESTIONS.items()}
                names = {code: row.name for code, row in LANGUAGES.items()}
                return self._send(200, json.dumps({"items": shown, "questions": asks, "done": done, "languages": names}, ensure_ascii=False).encode())
            match = re.fullmatch(r"/clip/([\w-]+\.wav)", self.path)
            if match and match.group(1) in clips:
                return self._send(200, (folder / "clips" / match.group(1)).read_bytes(), "audio/wav")
            self._send(404)

        def do_POST(self):
            size = self.headers.get("Content-Length", "")
            size = int(size) if re.fullmatch(r"[0-9]{1,4}", size) else 0
            if not self._ours() or self.path != "/vote" or not 0 < size <= 5000 or self.headers.get("Content-Type") != "application/json":
                return self._send(403)
            try:
                vote = json.loads(self.rfile.read(size))
                allowed = {a for a, _ in QUESTIONS[vote["question"]][1]}
                if vote["clip"] not in clips or vote["answer"] not in allowed or not str(vote["by"]).strip():
                    raise ValueError
            except (ValueError, KeyError, TypeError):
                return self._send(400)
            row = {k: str(vote.get(k, ""))[:500] for k in ("clip", "question", "answer", "by", "note")}
            path = votes_path(run)
            path.parent.mkdir(exist_ok=True)
            with path.open("a", encoding="utf8") as file:
                file.write(json.dumps({**row, "at": round(time.time())}, ensure_ascii=False) + "\n")
            self._send(200, b"{}")

        def log_message(self, *args):
            pass

    return Page


def serve(run, folder, port=8377, show=True):
    server = ThreadingHTTPServer(("127.0.0.1", port), handler(run, Path(folder)))
    address = f"http://127.0.0.1:{server.server_address[1]}/"
    print(f"Listening page: {address}  (Ctrl+C to stop)")
    if show:
        webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
