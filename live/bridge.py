"""Runs the agent inside a web page. The page passes in plain values and gets messages back."""

import json
import math
import re
import shutil
import tomllib
from pathlib import Path

from offscript import report
from offscript.agent import Agent
from offscript.budget import Budget
from offscript.config import read_voices
from offscript.fake import PLANTED, FakeSarvam, voices
from offscript.lab import Lab
from offscript.lines import NUMERAL, load, parse
from offscript.sarvam import BASE, Sarvam
from offscript.selftest import SIGNS
from offscript.shield import clean
from offscript.variants import SETTINGS

RUN = Path("/run")
LANGUAGES = {"en-IN": "English", "hi-IN": "Hindi", "ta-IN": "Tamil", "kn-IN": "Kannada"}
SCRIPTS = {"hi-IN": "[\u0900-\u097f]", "ta-IN": "[\u0b80-\u0bff]", "kn-IN": "[\u0c80-\u0cff]"}
PRACTICE_LINES = ["/app/lines/english.jsonl", "/app/lines/short.jsonl"]


class Reply:
    def __init__(self, request):
        self.status_code, self.text = request.status, request.responseText
        self.headers = {}  # browsers hide the retry-after header, so the client uses its own pauses

    def json(self):
        return json.loads(self.text)


class Browser:
    """Sends requests from the visitor's own browser straight to Sarvam."""

    def __init__(self, key):
        self.key = key

    def post(self, path, timeout=60, json=None, data=None, files=None):
        from js import Blob, FormData, XMLHttpRequest
        from pyodide.ffi import JsException, to_js
        request = XMLHttpRequest.new()
        request.open("POST", BASE + path, False)
        request.setRequestHeader("api-subscription-key", self.key)
        if json is not None:
            request.setRequestHeader("Content-Type", "application/json")
            body = dumps(json)
        else:
            body = FormData.new()
            for name, value in data.items():
                body.append(name, value)
            for name, (title, content, _) in files.items():
                body.append(name, Blob.new(to_js([to_js(content)])), title)
        try:
            request.send(body)
        except JsException as error:
            raise OSError("no connection") from error
        return Reply(request)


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
    _start(lab, load(PRACTICE_LINES), takes, tell, seed)


def good_key(key):
    """Keys are plain letters, digits and signs. Anything else came along by accident when copying."""
    if not key or not key.isascii() or not key.isprintable() or " " in key:
        raise ValueError("That key has a character no key can have. Copy it again from the Sarvam dashboard.")
    return key


def good_settings(text):
    path = Path("/voices.toml")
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
    chosen, name = good_settings(settings), LANGUAGES[language]
    for voice in chosen.values():
        if not voice.speakers.get(language):
            raise ValueError(f"The voice settings have no speaker for {name}. Add one under [voices.{voice.name}.speakers], "
                             f'like this: "{language}" = ["speaker_name"]')
    letters = [c for c in text if c.isalpha()]
    for other, script in SCRIPTS.items():
        if other != language and len(re.findall(script, "".join(letters))) > len(letters) / 2:
            raise ValueError(f"Your text is written in {LANGUAGES[other]} letters, but the language is set to {name}. Change one of them.")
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
    lab = Lab(Sarvam(key, per_minute=90, http=Browser(key)), chosen, Budget(limit), RUN / "clips")
    _start(lab, lines, 2000, tell, 0, keep=True)


def tidy(text):
    return clean(text, voices()["new"])


def clip(name):
    return (RUN / "clips" / Path(name).name).read_bytes()


def planted():
    return dumps(PLANTED)
