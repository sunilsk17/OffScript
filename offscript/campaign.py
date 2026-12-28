"""Many runs by themselves, for example overnight on GitHub. Each is the same run the page makes, and lands in the same Evidence Library.

Every run starts from what the ones before it learned, together with everything the team's stored runs learned. A lesson from another
run is only an idea at first, so the next run on that voice puts it to the proof. That is how a night of runs gets better as it goes.

The log of a public repository is public. So this prints how many runs and clips there were and what they cost, and never what was
tested, what was found, or which voice it was.
"""

import base64
import hashlib
import html
import json
import random
import re
import sys
import tempfile
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from functools import partial
from pathlib import Path

import httpx

from .config import ROOT
from .lab import offered_speakers, speaking
from .languages import LANGUAGES
from .notebook import BadNotebook, Notebook
from .sarvam import BASE, SHARE, ApiError, Sarvam

GOALS = ("mirror", "strain", "limits", "details", "customer", "feelings", "mistakes")
TITLES = {"mirror": "Mirror tests", "strain": "Breaking point", "limits": "Wild limits", "details": "Dates and details", "customer": "Security",
          "feelings": "Feelings", "mistakes": "Everyday messages", "api": "The service only", "pairs": "New ideas"}      # as the page names them
DATASET, HUB = "Offscript-team/voice-runs", "https://huggingface.co"
PART = 3_000_000                 # bytes of sound, or a third of that in letters, for each stored file. As live/vault.js does
LEFT_OUT = {"busy", "doing", "sending", "packed", "rechecked", "notes"}     # what the page does not keep either
SECRET = re.compile(r"\bhf_[A-Za-z0-9]{20,}|\bsk_[A-Za-z0-9_-]{16,}")


class Stopped(RuntimeError):
    """A reason to end the campaign that is safe to print."""


def page_settings():
    """The voice settings the page starts with, so both test the same voice."""
    box = re.search(r'<textarea[^>]*name="voice"[^>]*>(.*?)</textarea>', (ROOT / "index.html").read_text(encoding="utf8"), re.S)[1]
    return html.unescape(box)


def model_of(settings):
    return re.search(r'^\s*model\s*=\s*"([^"]+)"', settings, re.M)[1]


def jobs(goals, languages, seed):
    """An endless list of (goal, language), in an order that visits every one of each early."""
    luck = random.Random(seed)
    while True:
        pairs = [(goal, language) for goal in goals for language in languages]
        luck.shuffle(pairs)
        seen = {}
        while pairs:
            best = min(pairs, key=lambda pair: sum(seen.get(value, 0) for value in pair))
            pairs.remove(best)
            for value in best:
                seen[value] = seen.get(value, 0) + 1
            yield best


def _direct(key, base=BASE, bearer=False):
    """Stands in for the browser: requests go straight to Sarvam."""
    return httpx.Client(base_url=base, headers={"Authorization": f"Bearer {key}"} if bearer else {"api-subscription-key": key})


def one(job, key, settings, notes, share=SHARE, api=None):
    """One run, exactly as the page does it. Returns the run and its sounds. `api` is a pretend service for tests."""
    sys.path[:0] = [str(ROOT / "live")] if str(ROOT / "live") not in sys.path else []
    import bridge
    place = Path(tempfile.mkdtemp(prefix="offscript-"))
    bridge.LOOP, bridge.VOICES, bridge.Browser = place / "loop", place / "voices.toml", _direct
    bridge.Sarvam = (lambda *a, **b: api) if api else partial(Sarvam, share=share)
    goal, language, limit, tests, seed = job
    events, names, learned, created = [], [], {}, int(time.time() * 1000)

    def tell(text):
        message = json.loads(text)
        if message["type"] == "sound":
            names.append(message["name"])
        elif message["type"] == "loop" and message["kind"] == "notes":
            learned.update(message["notes"])
        elif message["type"] == "loop" and message["kind"] not in LEFT_OUT:
            events.append(message)
    bridge.run_loop(True, key, settings, language, "payment", goal, 0, limit, tests, seed, tell, notes=json.dumps(notes), voice=0)
    run = {"id": f"night-{created}-{seed}", "created": created, "ended": int(time.time() * 1000), "events": events, "debug": [],
           "settings": {"live": True, "house": False, "language": language, "scene": "payment", "goal": goal, "limit": limit, "tests": tests, "seed": seed, "queue": "", "night": True}}
    return run, {name: (place / "loop" / name).read_bytes() for name in dict.fromkeys(names) if (place / "loop" / name).exists()}, learned


def _findings(events):
    """The short list the library shows for a run."""
    out = []
    for entry in (e["entry"] for e in events if e["kind"] == "remember"):
        rows = [row for row in entry["rows"] if row["fails"]]
        out.append({"title": entry["check"], "status": "Cause confirmed" if entry["held"] else "Cause not confirmed", "failed": sum(r["failed"] for r in rows), "of": sum(r["made"] for r in rows), "unit": "takes",
                    "cause": f"{entry['says']}." if entry["held"] else f"We thought: {entry['says'].lower()}. It did not hold on new messages.", "grade": (entry.get("exam") or {}).get("grade", "")})
    for event in (e for e in events if e["kind"] == "check" and e.get("status") == "broke"):
        out.append({"title": f"{event['id']}: {event['title']}", "status": f"Broke, {event.get('severity') or 'low'}", "failed": 1, "of": 1, "unit": "checks", "cause": event.get("detail", ""), "grade": ""})
    for event in (e for e in events if e["kind"] == "unexplained"):
        out.append({"title": event["check"], "status": "Cause unknown", "failed": 0, "of": 0, "unit": "takes", "cause": "It kept coming back, but we could not work out the cause.", "grade": (event.get("exam") or {}).get("grade", "")})
    return out


def files(run, sounds, learned):
    """The run as the files of the library: sounds in parts, the log, the run, and last a summary. See live/vault.js."""
    folder = f"runs/{time.strftime('%Y-%m-%d-%H-%M', time.gmtime(run['created'] / 1000))}-{run['id'][-40:]}"
    parts, size, out = [[]], 0, {}
    for name, sound in sorted(sounds.items()):
        pieces = [sound[n:n + PART] for n in range(0, len(sound), PART)] or [b""]
        for n, piece in enumerate(pieces):
            if size + len(piece) > PART and parts[-1]:
                parts.append([])
                size = 0
            parts[-1].append([name, n, len(pieces), base64.b64encode(piece).decode()])
            size += len(piece)
    text = lambda value: json.dumps(value, ensure_ascii=False)
    count = {"sounds": 0}
    if parts[0]:
        count["sounds"] = len(parts)
        out.update({f"{folder}/sounds-{n:03}.json": text(rows) for n, rows in enumerate(parts, 1)})
    for kind, whole in (("run", text({k: v for k, v in run.items() if k != "debug"})), ("debug", text(run["debug"]))):
        chunk = PART // 3
        pieces = [whole[n:n + chunk] for n in range(0, len(whole), chunk)]
        count[kind] = len(pieces)
        out.update({f"{folder}/{kind}-{n:03}.json": text(piece) for n, piece in enumerate(pieces, 1)})
    events = run["events"]
    start = next((e for e in events if e["kind"] == "start"), {})
    voice = start.get("model", "")
    book = learned.get("voices", {}).get(voice, {})
    lessons, ears = book.get("lessons", []), {key: value for key, value in book.get("cells", {}).items() if key.startswith("ears|")}
    summary = {"offscript": "stored run", "version": 1, "id": run["id"], "name": run.get("name", ""),
               "codes": run["settings"]["language"] if "," in str(run["settings"].get("language", "")) or "-" in str(run["settings"].get("language", "")) else "", "title": f"{TITLES[run['settings']['goal']]}, {start.get('language', '')}", "created": run["created"], "ended": run["ended"],
               "goal": run["settings"]["goal"], "language": start.get("language", ""), "clips": max((e.get("made", 0) for e in events), default=0), "spent": max((e.get("spent", 0) for e in events), default=0),
               "sounds": len(sounds), "findings": _findings(events), "parts": count, "stamp": hashlib.sha256(run["id"].encode()).hexdigest()[:24]}
    suspects = book.get("suspects", [])
    if lessons or ears or suspects:
        summary["book"] = {"version": 1, "voices": {voice: {"runs": 1, "lessons": lessons, "open": [], "cells": ears, "suspects": suspects}}}
    out[f"{folder}/summary.json"] = text(summary)
    return out


class Library:
    """The team's private dataset."""

    def __init__(self, token, dataset=DATASET, hub=HUB, http=None, sleep=time.sleep):
        self.dataset, self.sleep, self.token = dataset, sleep, token
        self.http = http or httpx.Client(base_url=hub, headers={"Authorization": f"Bearer {token}"}, timeout=120, follow_redirects=True)

    def _ask(self, method, path, **more):
        for pause in (5, 20, 60, None):
            try:
                reply = self.http.request(method, path, **more)
            except httpx.HTTPError:
                reply = None
            if reply is not None and reply.status_code not in (409, 412, 429) and reply.status_code < 500:
                return reply
            if pause is None:
                raise Stopped("Hugging Face did not answer.")
            self.sleep(pause)

    def check(self):
        """Stops before anything is spent if a run could not be stored, or if anyone could read it."""
        reply = self._ask("GET", f"/api/datasets/{self.dataset}")
        if reply.status_code != 200:
            raise Stopped("Hugging Face does not let us into the dataset. Check HF_TOKEN.")
        if reply.json().get("private") is not True:
            raise Stopped("The dataset is public, so nothing was sent.")

    def store(self, parts, secrets):
        for path, text in parts.items():
            if SECRET.search(text) or any(secret and secret in text for secret in secrets):
                raise Stopped("A key turned up in a run, so it was not sent.")
            rows = [{"key": "header", "value": {"summary": f"Store {path.split('/', 1)[1]}"}},
                    {"key": "file", "value": {"path": path, "content": base64.b64encode(text.encode()).decode(), "encoding": "base64"}}]
            reply = self._ask("POST", f"/api/datasets/{self.dataset}/commit/main", content="\n".join(map(json.dumps, rows)), headers={"Content-Type": "application/x-ndjson"})
            if reply.status_code != 200:
                raise Stopped("Hugging Face would not store a run. HF_TOKEN needs write access to the dataset.")

    def books(self):
        """The lessons every stored run carries."""
        reply, found = self._ask("GET", f"/api/datasets/{self.dataset}/tree/main/runs", params={"limit": 1000}), []
        for row in reply.json() if reply.status_code == 200 else []:
            summary = self._ask("GET", f"/datasets/{self.dataset}/resolve/main/{row['path']}/summary.json") if row.get("type") == "directory" else None
            try:
                found.append(summary.json()["book"])
            except (AttributeError, KeyError, ValueError):
                continue
        return found


def _work(job, key, settings, notes, share):
    """In a process of its own. Only a safe reason comes back when it fails, because the log is public."""
    try:
        return one(job, key, settings, notes, share), None
    except Exception as problem:        # whatever went wrong, the other runs go on
        return None, type(problem).__name__


def able(key, settings, languages, api=None):
    """The languages this voice has a speaker for. Asked with a speaker nobody has: the refusal is free and lists them all."""
    try:
        (api or Sarvam(key)).speak({"model": model_of(settings), "text": "Hello.", "language_code": languages[0], "speaker": "nobody_xx_nothing"})
        offered = []
    except ApiError as problem:
        offered = offered_speakers(problem.message)
    return [code for code in languages if speaking(code, offered)] if offered else list(languages)


def run(key, library, rupees, each=25, goals=GOALS, languages=tuple(LANGUAGES), workers=3, tests=24, seed=None, say=print, work=_work, pool=ProcessPoolExecutor, able=able):
    """Runs until the money is planned out. A run's own limit is set aside before it starts, so the total cannot be passed."""
    library.check()
    settings, seed = page_settings(), seed if seed is not None else random.randrange(10**6)
    book, spent, clips, stored, failed, started = Notebook(model_of(settings)), 0.0, 0, 0, 0, 0
    chosen, languages = languages, able(key, settings, languages)      # a language without a speaker would fail every time, and each failure counts as spent
    if not languages:
        raise Stopped("This voice has no speaker for the chosen languages.")
    for other in library.books():
        _merge(book, other)
    if len(languages) < len(chosen):
        say(f"Left out {len(chosen) - len(languages)} of {len(chosen)} languages, because this voice has no speaker for them.")
    say(f"Up to Rs {rupees:.0f}, in runs of up to Rs {each:.0f}. Lessons from earlier runs: {len(book.lessons)}.")
    order, going = jobs(goals, languages, seed), set()
    with pool(workers) as crew:
        while True:
            while len(going) < workers and spent + each * (len(going) + 1) <= rupees and failed < 3:
                started += 1
                goal, language = next(order)
                going.add(crew.submit(work, (goal, language, each, tests, seed + started), key, settings, book.dump(), SHARE / workers))
            if not going:
                break
            done, going = wait(going, return_when=FIRST_COMPLETED)
            for finished in done:
                result, problem = finished.result()
                if problem:
                    failed += 1
                    spent += each       # it may have cost this much before it failed
                    say(f"A run failed: {problem}.")
                    continue
                failed = 0
                made, sounds, learned = result
                parts = files(made, sounds, learned)
                library.store(parts, (key, library.token))
                _merge(book, learned)
                cost = max((e.get("spent", 0) for e in made["events"]), default=0)
                spent, clips, stored = spent + cost, clips + max((e.get("made", 0) for e in made["events"]), default=0), stored + 1
                say(f"Run {stored} stored. So far {clips} clips, about Rs {spent:.0f}.")
    if failed >= 3:
        raise Stopped("Three runs in a row failed, so it stopped. Check the credits and the key.")
    say(f"Done: {stored} runs, {clips} clips, about Rs {spent:.0f}. Open the Evidence Library to see them.")
    return stored


def _merge(book, other):
    try:
        book.merge(other)
    except BadNotebook:
        pass
