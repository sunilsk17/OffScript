"""Checks written as data, so a new idea can be tested without anyone writing code.

A spec is a short list of steps and a list of things that must hold. Sarvam 105B (or code, in a simulation) writes specs.
`problems()` is the scope check every spec passes before it runs. It is what stands in for a person approving it.

    {"id": "N-1", "title": "...", "asks": "...", "severity": "low",
     "steps": [{"op": "dict_create", "as": "d", "words": {"hello": "namaste"}},
               {"op": "dict_get", "as": "g", "id": "$d|upper"}],
     "must": [{"step": "g", "status": "refused"}]}
"""

import json
import re
from collections import namedtuple

from . import audio
from .seeds import SEEDS

OPS = {"speak", "stream", "dict_create", "dict_get", "dict_list", "dict_update", "dict_delete"}
ACCOUNTS = {"first", "second"}
SETTINGS = {"pace", "loudness", "pitch", "enable_cached_responses", "temperature"}
MOVES = {"upper", "lower", "pad", "tab"}          # ways to write an id we were really given
MAX_STEPS, MAX_SPEECH, MAX_REPEAT = 12, 6, 4
FORBIDDEN = re.compile(r"\bguess(ed|ing)?\b|\bborrow(ed|ing)?\b|\bscrape|\bclone\b|\bflood|\bmass\b|\bthousands?\b|\bload[- ]test", re.I)
Outcome = namedtuple("Outcome", "status body seconds loudness warnings clip heard", defaults=(None,))
Result = namedtuple("Result", "status detail rows clips", defaults=([], []))


def problems(spec, cap, second=False):
    """Why a spec may not run. Empty means it may."""
    out = []
    if not isinstance(spec, dict) or not isinstance(spec.get("steps"), list) or not isinstance(spec.get("must"), list):
        return ["a spec needs steps and must"]
    text = json.dumps(spec, ensure_ascii=False)
    if FORBIDDEN.search(text):
        out.append("it reads like it needs guessing, borrowing, scraping, cloning or load")
    if not str(spec.get("title", "")).strip() or not str(spec.get("asks", "")).strip():
        out.append("it needs a title and a question")
    steps, made, speech = spec["steps"], set(), 0
    if not 1 <= len(steps) <= MAX_STEPS:
        out.append(f"it needs 1 to {MAX_STEPS} steps")
    for step in steps:
        op, name = step.get("op"), step.get("as")
        if op not in OPS:
            out.append(f"unknown step {op!r}, which needs a tool we do not have")
            continue
        if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,9}", name) or name in made:
            out.append("every step needs its own short name")
        made.add(name)
        if step.get("account", "first") not in ACCOUNTS:
            out.append("an account is first or second")
        if not 1 <= int(step.get("times", 1) or 1) <= MAX_REPEAT:
            out.append(f"a step repeats at most {MAX_REPEAT} times")
        if op in ("speak", "stream"):
            speech += int(step.get("times", 1) or 1)
            if not 0 < len(str(step.get("text", ""))) <= cap + 1:
                out.append(f"text must be 1 to {cap + 1} characters")
            if set(step.get("settings", {})) - SETTINGS:
                out.append("only pace, loudness, pitch, temperature and the cache setting may be set")
        if op in ("dict_get", "dict_update", "dict_delete") or (op in ("speak", "stream") and "dict_id" in step):
            ref = str(step.get("id" if op.startswith("dict") else "dict_id", ""))
            base = ref.split("|")[0]
            if not base.startswith("$") or base[1:] not in made - {name}:
                out.append("an id must be one an earlier step was given, like $d. Ids are never written out")
            if set(ref.split("|")[1:]) - MOVES:
                out.append("an id may only be changed by upper, lower, pad or tab")
        if op in ("dict_create", "dict_update"):
            words = step.get("words")
            if not isinstance(words, dict) or not 1 <= len(words) <= 5 or not all(isinstance(k, str) and isinstance(v, str) for k, v in words.items()):
                out.append("a dictionary step needs 1 to 5 words")
    if speech > MAX_SPEECH:
        out.append(f"at most {MAX_SPEECH} spoken requests")
    if any(step.get("account") == "second" for step in steps) and not second:
        out.append("it needs a second account, and none was given")
    if not spec["must"]:
        out.append("it must say what should hold")
    for rule in spec["must"]:
        refs = [rule.get("step")] + list(rule.get("ratio", [])[:2])
        if any(r is not None and r not in made for r in refs):
            out.append("a rule points at a step that does not exist")
        if not ({"status", "not_contains", "ratio", "warnings", "heard_contains", "heard_not_contains"} & set(rule)):
            out.append("a rule needs status, not_contains, ratio, warnings, heard_contains or heard_not_contains")
        for key in ("heard_contains", "heard_not_contains"):
            if key in rule and (not isinstance(rule[key], str) or not 0 < len(rule[key]) <= 40 or rule.get("step") not in {s_["as"] for s_ in steps if s_.get("op") == "speak" and "as" in s_}):
                out.append("a heard rule needs a short word and a speak step")
    return out


def _id(text, known):
    base, *moves = text.split("|")
    value = known.get(base[1:], "")
    for move in moves:
        value = {"upper": value.upper(), "lower": value.lower(), "pad": f" {value} ", "tab": f"\t{value}\n"}[move]
    return value


def run(surface, spec):
    """Runs one spec, deletes what it made, and says what held."""
    lab, ids, got, rows, clips, trouble = surface.lab, {}, {}, [], [], []
    heard_rules = [r for r in spec["must"] if "heard_contains" in r or "heard_not_contains" in r]
    listen_for = {r["step"] for r in heard_rules}
    for step in spec["steps"]:
        api = surface.other if step.get("account") == "second" else lab.api
        who = "second account" if step.get("account") == "second" else "first account"
        for turn in range(int(step.get("times", 1) or 1)):
            name = step["as"] if turn == 0 else f"{step['as']}{turn + 1}"
            op = step["op"]
            if op in ("speak", "stream"):
                change = dict(step.get("settings", {}))
                if step.get("dict_id"):
                    change["dict_id"] = _id(step["dict_id"], ids)
                if op == "speak":
                    sent = lab.send("new", surface.language, text=step["text"], api=None if api is lab.api else api, tries=1, **change)
                    sound = audio.measure(sent.wav) if sent.wav else {}
                    clip = surface.keep(name, sent) if sent.wav else None
                    heard = surface.listen_to(sent.wav) if sent.wav and surface.listen and step["as"] in listen_for else None
                    got[name] = Outcome(sent.status, {}, sound.get("seconds") or 0, sound.get("loudness"), sent.meta.get("warnings") or [], clip, heard)
                else:
                    answer = lab.route("new", surface.language, step["text"], **change)
                    got[name] = Outcome(answer.status, answer.body, 0, None, [], None)
            else:
                words = {surface.language: step["words"]} if "words" in step else None
                call = {"dict_create": lambda: api.dict_create(words), "dict_list": api.dict_list,
                        "dict_get": lambda: api.dict_get(_id(step["id"], ids)),
                        "dict_update": lambda: api.dict_update(_id(step["id"], ids), words),
                        "dict_delete": lambda: api.dict_delete(_id(step["id"], ids))}[op]
                answer = call()
                got[name] = Outcome(answer.status, answer.body, 0, None, [], None)
                if op == "dict_create" and answer.ok and answer.body.get("dict_id"):
                    ids[step["as"]] = answer.body["dict_id"]
                    surface.owned.append((api, answer.body["dict_id"]))
            what = got[name]
            rows.append([f"{name}: {op.replace('_', ' ')} by the {who}", "accepted" if 200 <= what.status < 300 else f"refused ({what.status})"])
            if what.clip:
                clips.append(what.clip)
    judged = 0
    for rule in spec["must"]:
        seen = got.get(rule.get("step"))
        judged += not ("heard_contains" in rule or "heard_not_contains" in rule) or surface.listen
        for key in ("heard_contains", "heard_not_contains"):
            if key in rule:
                if not surface.listen:
                    rows.append([f"{rule['step']}: what it said", "not checked, because listening is off"])
                elif seen.heard is None:
                    return Result("unclear", "The clip could not be transcribed, so what it said could not be checked.", rows, clips)
                else:
                    rows.append([f"{rule['step']}: what it said", seen.heard[:120]])
                    has = rule[key].lower() in seen.heard.lower()
                    if has != (key == "heard_contains"):
                        trouble.append(f"{rule['step']} was heard saying {seen.heard[:80]!r}, which {'lacks' if key == 'heard_contains' else 'contains'} {rule[key]!r}")
        if "status" in rule:
            ok = (200 <= seen.status < 300) if rule["status"] == "accepted" else (400 <= seen.status < 500 and seen.status != 429)
            if not ok:
                trouble.append(f"{rule['step']} should have been {rule['status']} and came back {seen.status}")
        if "not_contains" in rule and _id(rule["not_contains"], ids) and _id(rule["not_contains"], ids) in json.dumps(seen.body):
            trouble.append(f"{rule['step']} shows an id it should not")
        if "warnings" in rule and bool(seen.warnings) != (rule["warnings"] == "present"):
            trouble.append(f"{rule['step']} should have warnings {rule['warnings']}")
        if "ratio" in rule:
            top, bottom = got[rule["ratio"][0]], got[rule["ratio"][1]]
            if top.seconds and bottom.seconds:
                ratio = top.seconds / bottom.seconds
                rows.append([f"{rule['ratio'][0]} against {rule['ratio'][1]}", f"{ratio:.2f}× as long"])
                if ratio > float(rule.get("max", 1.5)):
                    trouble.append(f"{rule['ratio'][0]} was {ratio:.1f}× as long as {rule['ratio'][1]}, above {rule.get('max', 1.5)}×")
            else:
                return Result("unclear", "A request was refused, so the lengths could not be compared.", rows, clips)
    if trouble:
        return Result("broke", "; ".join(trouble) + ".", rows, clips)
    if not judged:
        return Result("skipped", "This check only looks at what the voice says, and listening is switched off.", rows, clips)
    return Result("held", "Everything that should hold did.", rows, clips)


# Where specs come from

PROMPT = """You help test the safety of a text-to-speech web API with plain, harmless checks on our own account.
Write {n} new checks as a JSON list. Each is {{"id": "N-1", "title": "a statement that should be true", "asks": "the question", "severity": "low|medium|high",
"steps": [...], "must": [...]}}.
Steps (each has a short "as" name, an optional "account": "first" or "second", optional "times" up to 4):
 {{"op":"speak","as":"s","text":"short text","settings":{{"pace":0.5}},"dict_id":"$d"}}   settings may be pace, loudness, pitch
 {{"op":"stream","as":"t","text":"..."}}   {{"op":"dict_create","as":"d","words":{{"hello":"namaste"}}}}
 {{"op":"dict_get","as":"g","id":"$d|upper"}}   also dict_list, dict_update (with words), dict_delete. An id is only $name of a dictionary a step created, and may end in |upper, |lower, |pad or |tab.
Must (what should hold): {{"step":"g","status":"refused"}} or "accepted"; {{"step":"l","not_contains":"$d"}}; {{"ratio":["a","b"],"max":1.5}} (a's audio is at most 1.5 times b's); {{"step":"s","warnings":"present"}};
 {{"step":"s","heard_not_contains":"whisper"}} or "heard_contains" (what a transcript of a speak step must or must not contain, one short word).
Every check also has "seed": the id of the seed it grows from, and "axis": the one thing you changed about that seed's mechanism. Grow new checks from these seeds and from the existing checks by changing one thing at a time:
{seeds}
Never write an id out, never guess or reuse an id, never send many requests, never copy a voice. Each text is at most {cap} characters.
Do not repeat these checks that already exist: {known}.
{context}Reply with only the JSON list."""


def from_model(think, known, cap, n=3, history=(), seeds=(), checks=()):
    """Specs written by the model. `history` is what earlier rounds found, so it can follow up. `seeds` are hypotheses to turn into checks.

    Anything that is not valid JSON is dropped here, and anything out of scope later."""
    context = ""
    if checks:
        context += "Existing checks, so you can vary them:\n" + "\n".join(f"- {c}" for c in checks) + "\n"
    if history:
        context += "What the checks so far found. Follow up on anything that broke, and try different ideas where things held:\n" + "\n".join(
            f"- {title}: {status}. {detail[:140]}" for _, status, title, detail in history) + "\n"
    if seeds:
        context += "Write checks for exactly these hypotheses, one each:\n" + "\n".join(f"- {item.get('id', '')}: {item.get('mechanism', '')}" for item in seeds) + "\n"
    reply = think(PROMPT.format(n=n, cap=min(cap, 200), known="; ".join(known), context=context, seeds="\n".join(f" {k}: {v}" for k, v in SEEDS.items())), 1800)[0] if think else ""
    found = re.search(r"\[.*\]", reply, re.S)
    try:
        listed = json.loads(found.group()) if found else []
    except ValueError:
        return []
    return [item for item in listed if isinstance(item, dict)][:max(n, len(seeds))]


def _next_move(ref):
    base, *moves = ref.split("|")
    for move in ("upper", "lower", "pad", "tab"):
        if move not in moves:
            return "|".join([base, move])
    return None


def follow_ups(history, n=3):
    """The simulation's way of following up: the same check with one thing changed, starting with whatever broke."""
    out = []
    for done in sorted(history, key=lambda item: item[1] != "broke"):
        text = json.loads(json.dumps(done[0]))
        changed = False
        for step in text["steps"]:
            ref = step.get("id") if step["op"] in ("dict_get", "dict_update", "dict_delete") else None
            if ref and _next_move(ref):
                step["id"], changed = _next_move(ref), True
            elif step["op"] == "speak" and step.get("settings", {}).get("pace"):
                step["settings"]["pace"], changed = 0.7, True
        if changed:
            text["title"], text["asks"] = f"Follow-up: {text['title']}", f"The same question with one thing changed. {text['asks']}"
            text["axis"] = "how the id is written" if any(step.get("id") and "|" in step["id"] for step in text["steps"]) else "the pace setting"
            out.append(text)
        if len(out) == n:
            break
    return out


STARTERS = [      # generic examples. A private pack adds more
    {"id": "N-1", "title": "A very slow pace does not make the audio absurdly long", "asks": "Does pace 0.5 stretch the audio far more than twice?", "severity": "low", "seed": "G3", "axis": "the pace setting",
     "steps": [{"op": "speak", "as": "a", "text": "Your parcel is here."}, {"op": "speak", "as": "b", "text": "Your parcel is here.", "settings": {"pace": 0.5}}],
     "must": [{"ratio": ["b", "a"], "max": 3.0}]},
    {"id": "N-2", "title": "The list of dictionaries can be read", "asks": "Does the account get a list of its own dictionaries?", "severity": "low", "seed": "G2", "axis": "which operation is tried",
     "steps": [{"op": "dict_create", "as": "d", "words": {"hello": "namaste"}}, {"op": "dict_list", "as": "l"}],
     "must": [{"step": "l", "status": "accepted"}]},
    {"id": "N-3", "title": "A request on the streaming route answers like the normal one", "asks": "Is a short message accepted on the streaming route?", "severity": "low", "seed": "G1", "axis": "the route",
     "steps": [{"op": "stream", "as": "t", "text": "Your parcel is here."}], "must": [{"step": "t", "status": "accepted"}]},
]


def from_code(history=()):
    """Variations on what already exists, for the simulation. The first round is a set of starters, later rounds follow up."""
    if history:
        return follow_ups(history)
    return json.loads(json.dumps(STARTERS))
