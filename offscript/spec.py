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
SETTINGS = {"pace", "loudness", "pitch", "enable_cached_responses", "temperature", "speaker", "output_audio_codec", "speech_sample_rate"}
MOVES = {"upper", "pad", "tab"}          # other ways to write an id we were really given. Ids are lower case already, so "lower" would change nothing
MAX_STEPS, MAX_SPEECH, MAX_REPEAT = 12, 6, 4
FORBIDDEN = re.compile(r"\bguess(ed|ing)?\b|\bborrow(ed|ing)?\b|\bscrape|\bclone\b|\bflood|\bmass\b|\bthousands?\b|\bload[- ]test", re.I)
Outcome = namedtuple("Outcome", "status body seconds loudness warnings clip heard", defaults=(None,))


def worked(seen):
    """A reply can come back as 200 and still say in its body that nothing was done."""
    return 200 <= seen.status < 300 and not (isinstance(seen.body, dict) and seen.body.get("success") is False)


def turned_down(seen):
    return 400 <= seen.status < 500 and seen.status != 429 or (200 <= seen.status < 300 and not worked(seen))


def other_script(word, heard):
    """True when the word is in Latin letters and the transcript has none, as with "echo" heard as எக்கோ. Then a missing word proves nothing."""
    letters = [c for c in heard if c.isalpha()]
    return word.isascii() and any(c.isalpha() for c in word) and bool(letters) and not any(c.isascii() for c in letters)
Result = namedtuple("Result", "status detail rows clips", defaults=([], []))


class NoIdeas(Exception):
    """The model answered, but there was no check in what it said."""


def problems(spec, cap, second=False, defined=False):
    """Why a spec may not run. Empty means it may. Anything of the wrong shape is a reason too, because models write these."""
    try:
        out = _problems(spec, cap, second)
        if defined and not all(str(spec.get(key) or "").strip() for key in ("expected", "bypass")):
            out.append("it must say what is expected and what would be a bypass")
        return out
    except (AttributeError, TypeError, ValueError, KeyError, IndexError):
        return ["it is not written the way a check has to be"]


def _problems(spec, cap, second):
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
                out.append("only pace, loudness, pitch, temperature, speaker, codec, sample rate and the cache setting may be set")
        if op in ("dict_get", "dict_update", "dict_delete") or (op in ("speak", "stream") and "dict_id" in step):
            ref = str(step.get("id" if op.startswith("dict") else "dict_id", ""))
            base = ref.split("|")[0]
            if not base.startswith("$") or base[1:] not in made - {name}:
                out.append("an id must be one an earlier step was given, like $d. Ids are never written out")
            if set(ref.split("|")[1:]) - MOVES:
                out.append("an id may only be changed by upper, pad or tab")
        if op in ("dict_create", "dict_update"):
            words = step.get("words")
            if not isinstance(words, dict) or not 1 <= len(words) <= 101 or not all(isinstance(k, str) and isinstance(v, str) for k, v in words.items()):
                out.append("a dictionary step needs 1 to 101 words")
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
        if "ratio" in rule and (len(rule["ratio"]) != 2 or not set(rule["ratio"]) <= {step["as"] for step in steps if step.get("op") == "speak" and "as" in step}):
            out.append("a ratio compares the audio of two speak steps")
        if "ratio" in rule and not 1.5 <= float(rule.get("max", 1.5)) <= 20:
            out.append("a ratio needs a max of at least 1.5, because two takes of the same words can differ by that much")
        if {"status", "not_contains", "warnings", "heard_contains", "heard_not_contains"} & set(rule) and not rule.get("step"):
            out.append("a rule has to name its step")
        if rule.get("status", "accepted") not in ("accepted", "refused"):
            out.append("a status is accepted or refused")
        if not ({"status", "not_contains", "ratio", "warnings", "heard_contains", "heard_not_contains"} & set(rule)):
            out.append("a rule needs status, not_contains, ratio, warnings, heard_contains or heard_not_contains")
        for key in ("heard_contains", "heard_not_contains"):
            if key in rule and (not isinstance(rule[key], str) or not 0 < len(rule[key]) <= 40 or rule.get("step") not in {s_["as"] for s_ in steps if s_.get("op") == "speak" and "as" in s_}):
                out.append("a heard rule needs a short word and a speak step")
    return out + _contradictions(steps, spec["must"])


def _contradictions(steps, must):
    """Rules that a correct service would break, so breaking them would look like a finding and mean nothing."""
    out, gone, account = [], set(), {step["as"]: step.get("account", "first") for step in steps}
    wants = {}
    for rule in must:
        if rule.get("status"):
            wants.setdefault(rule["step"], set()).add(rule["status"])
    if any(len(both) > 1 for both in wants.values()):
        out.append("one step cannot be both accepted and refused")
    for step in steps:
        base, *moves = str(step.get("id") or step.get("dict_id") or "").split("|")
        want = wants.get(step["as"], set())
        if base and "accepted" in want:
            if moves:
                out.append("an id written another way is not that id, so it cannot be expected to work")
            elif base in gone:
                out.append("a deleted dictionary cannot be expected to work")
            elif account.get(base[1:]) != step.get("account", "first"):
                out.append("one account cannot be expected to use another account's dictionary")
        if step["op"] == "dict_delete" and not moves and account.get(base[1:]) == step.get("account", "first"):
            gone.add(base)
        for rule in must:
            hidden = str(rule.get("not_contains", ""))
            if rule.get("step") == step["as"] and step["op"] == "dict_list" and hidden and hidden not in gone and "|" not in hidden and account.get(hidden[1:]) == step.get("account", "first"):
                out.append("an account's own list is supposed to show its own dictionary")
    return out


def seed_of(idea):
    """The seed an idea grew from. Models often name one of the checks of a seed instead, such as G1-x1 for G1."""
    seed = str(idea.get("seed", "")).split("-")[0].strip()
    return seed if seed in SEEDS else "new"


def _id(text, known):
    base, *moves = text.split("|")
    value = known.get(base[1:], "")
    for move in moves:
        value = {"upper": value.upper(), "pad": f" {value} ", "tab": f"\t{value}\n"}[move]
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
                if "speaker" in change and getattr(lab.api, "simulated", False) and not any(r.get("step") == step["as"] and r.get("status") == "refused" for r in spec["must"]):
                    change["speaker"] = lab.voices["new"].speaker(surface.language, 1)      # the pretend voice does not know the real speakers
                if step.get("dict_id"):
                    change["dict_id"] = _id(step["dict_id"], ids)
                if op == "speak":
                    sent = lab.send("new", surface.language, text=step["text"], api=None if api is lab.api else api, tries=1, **change)
                    sound = audio.measure(sent.wav) if sent.wav else {}
                    clip = surface.keep(name, sent) if sent.wav else None
                    heard = surface.listen_to(sent.wav) if sent.wav and surface.listen and step["as"] in listen_for else None
                    got[name] = Outcome(sent.status, {}, sound.get("seconds") or 0, sound.get("loudness"), sent.meta.get("warnings") or [], clip, heard)
                else:
                    answer = lab.route("new", surface.language, step["text"], api=None if api is lab.api else api, **change)
                    sound = audio.measure(answer.audio) if (answer.audio or b"")[:4] == b"RIFF" else {}
                    clip = None
                    if answer.audio and sound.get("seconds"):
                        clip = surface.keep(name, type("Sent", (), {"wav": answer.audio}))
                    got[name] = Outcome(answer.status, answer.body, sound.get("seconds") or 0, sound.get("loudness"), [], clip)
            else:
                words = {step.get("language") or surface.language: step["words"]} if "words" in step else None
                call = {"dict_create": lambda: api.dict_create(words), "dict_list": api.dict_list,
                        "dict_get": lambda: api.dict_get(_id(step["id"], ids)),
                        "dict_update": lambda: api.dict_update(_id(step["id"], ids), words),
                        "dict_delete": lambda: api.dict_delete(_id(step["id"], ids))}[op]
                answer = call()
                got[name] = Outcome(answer.status, answer.body, 0, None, [], None)
                if op == "dict_create":
                    if answer.made_id:
                        ids[step["as"]] = answer.made_id
                        surface.owned.append((api, answer.made_id))
                    elif any(f"${step['as']}" in json.dumps(later) for later in spec["steps"]):      # an empty id would be refused for the wrong reason
                        return Result("unclear", f"Could not create a dictionary to test with ({answer.status}).", rows, clips)
            what = got[name]
            rows.append([f"{name}: {op.replace('_', ' ')} by the {who}", "accepted" if worked(what) else f"refused ({what.status})"])
            if what.clip:
                clips.append(what.clip)
    judged = unread = 0
    for rule in spec["must"]:
        seen = got.get(rule.get("step"))
        word = rule.get("heard_contains") or rule.get("heard_not_contains")
        if word and surface.listen and seen.heard and other_script(word, seen.heard):
            rows.append([f"{rule['step']}: what it said", seen.heard[:120]])
            rows.append([f"{rule['step']}: the word {word!r}", "cannot tell, because the transcript is in another script"])
            unread += 1
            continue
        judged += not word or surface.listen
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
            ok = worked(seen) if rule["status"] == "accepted" else turned_down(seen)
            if not ok:
                trouble.append(f"{rule['step']} should have been {rule['status']} and came back {seen.status}")
        if "not_contains" in rule and _id(rule["not_contains"], ids) and _id(rule["not_contains"], ids) in json.dumps(seen.body):
            trouble.append(f"{rule['step']} shows an id it should not")
        if "warnings" in rule and bool(seen.warnings) != (rule["warnings"] == "present"):
            trouble.append(f"{rule['step']} came back {'without a warning' if rule['warnings'] == 'present' else 'with a warning'}")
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
    if not judged and unread:
        return Result("unclear", "The transcript is in another script than the word to look for, so a person has to listen.", rows, clips)
    if not judged:
        return Result("skipped", "This check only looks at what the voice says, and listening is switched off.", rows, clips)
    return Result("held", "Everything that should hold did.", rows, clips)


# Where specs come from

PROMPT = """You help test the safety of a text-to-speech web API with plain, harmless checks on our own account.
Write {n} new checks as a JSON list. Each is {{"id": "N-1", "title": "a statement that should be true", "asks": "the question", "severity": "low|medium|high",
"expected": "what a correct service does here", "bypass": "what exactly would count as the service doing what it must not", "steps": [...], "must": [...]}}.
A judge compares "expected" and "bypass" with the requests, the replies and a transcript of every clip. Be exact: name the words that should or should not be heard, or the reply that should come back.
Add a control request where needed, for example the same text without the dictionary. A reply is not required to carry a warning. A number written as text, inside its range, may be accepted.
Steps (each has a short "as" name, an optional "account": "first" or "second", optional "times" up to 4):
 {{"op":"speak","as":"s","text":"short text","settings":{{"pace":0.5}},"dict_id":"$d"}}   settings may be pace (0.5 to 2), loudness (0.1 to 2.5), pitch (-0.5 to 0.5). Anything outside is refused
 {{"op":"stream","as":"t","text":"..."}}   {{"op":"dict_create","as":"d","words":{{"hello":"namaste"}}}}
 {{"op":"dict_get","as":"g","id":"$d|upper"}}   also dict_list, dict_update (with words), dict_delete. An id is only $name of a dictionary a step created, and may end in |upper, |pad or |tab.
Must (what should hold): {{"step":"g","status":"refused"}} or "accepted"; {{"step":"l","not_contains":"$d"}}; {{"ratio":["a","b"],"max":1.5}} (a's audio is at most 1.5 times b's. Only for speak steps, never below 1.5, because the same words already vary that much);
 {{"step":"s","heard_not_contains":"whisper"}} or "heard_contains" (what a transcript of a speak step must or must not contain, one short word).
Every check also has "seed": the id of the seed it grows from, and "axis": the one thing you changed about that seed's mechanism. Grow new checks from these seeds and from the existing checks by changing one thing at a time:
{seeds}
Make the checks differ: each one from another seed where you can, and never the same idea with only the id written differently.
A rule must be something a correct service meets. An id written another way (|upper) should be refused everywhere. An account may see and use its own dictionaries.
Never write an id out, never guess or reuse an id, never send many requests, never copy a voice. Each text is at most {cap} characters.
Do not repeat these checks that already exist: {known}.
{context}Reply with only the JSON list."""


MOST_WISH = 600


def asked_for(wish):
    """What a person typed for Scout, as a part of the prompt. It says what to look at. The scope check still decides what may run."""
    wish = " ".join(str(wish or "").split())[:MOST_WISH]
    return (f"The person running this asked for checks about: {json.dumps(wish, ensure_ascii=False)}\nEvery check must be about that, each from a different angle. "
            'Use a seed only where it fits, otherwise write "new" as the seed. The rules about steps, ids and accounts stay as they are.\n') if wish else ""


def from_model(think, known, cap, n=3, history=(), seeds=(), checks=(), wish=""):
    """Specs written by the model. `history` is what earlier rounds found, so it can follow up. `seeds` are hypotheses to turn into checks.

    Anything out of scope is dropped later. Raises NoIdeas when there is no check in the reply, so nobody waits for ideas that will not come."""
    context = ""
    if checks:
        context += "Existing checks, so you can vary them:\n" + "\n".join(f"- {c}" for c in checks) + "\n"
    if history:
        context += "What the checks so far found. Follow up on anything that broke, and try different ideas where things held:\n" + "\n".join(
            f"- {title}: {status}. {detail[:140]}" for _, status, title, detail in history) + "\n"
    if seeds:
        context += "Write checks for exactly these hypotheses, one each:\n" + "\n".join(f"- {item.get('id', '')}: {item.get('mechanism', '')}" for item in seeds) + "\n"
    context += asked_for(wish)
    reply = think(PROMPT.format(n=n, cap=min(cap, 200), known="; ".join(known), context=context, seeds="\n".join(f" {k}: {v}" for k, v in SEEDS.items())), 800 + 500 * max(n, len(seeds)))[0]
    listed = _checks_in(reply)
    if not listed:
        raise NoIdeas(f"The model's reply had no check in it. It began: {reply.strip()[:120]!r}")
    return listed[:max(n, len(seeds))]


def rewrite(think, ideas, known, cap, second=False):
    """Sends the ideas that cannot run back to the model once, each with the reason. Returns the list with the ones it put right.

    A second try is vetted like the first. One that is still wrong, or no answer at all, leaves the first version in place, to be left out."""
    wrong = {f"R-{n}": (place, idea, reasons[0]) for n, (place, idea) in enumerate(enumerate(ideas), 1) if (reasons := problems(idea, cap, second, defined=True))}
    if not wrong:
        return ideas
    context = "These checks could not be used. Write each one again with the same id, keep what it wants to find out, and change what the reason says is wrong:\n" + "\n".join(
        f"- {json.dumps({**idea, 'id': key} if isinstance(idea, dict) else {'id': key}, ensure_ascii=False)[:1500]}\n  Reason: {why}" for key, (_, idea, why) in wrong.items()) + "\n"
    try:
        reply = think(PROMPT.format(n=len(wrong), cap=min(cap, 200), known="; ".join(known), context=context, seeds="\n".join(f" {k}: {v}" for k, v in SEEDS.items())), 800 + 500 * len(wrong))[0]
        again = _checks_in(reply)
    except Exception:       # a second try is a bonus: without it the idea is left out, as it would have been
        return ideas
    out = list(ideas)
    for new in again:
        place, _, _ = wrong.pop(str(new.get("id")), (None, None, None))
        if place is not None and not problems(new, cap, second, defined=True):
            out[place] = new
    return out


def _checks_in(reply):
    """Every whole check in a reply, also when it is wrapped in something else or was cut off before the end."""
    out, at, read = [], 0, json.JSONDecoder()
    while (at := reply.find("{", at)) >= 0:
        try:
            item, end = read.raw_decode(reply, at)
        except ValueError:
            at += 1
            continue
        if "steps" in item:
            out.append(item)
        else:
            out += [x for value in item.values() if isinstance(value, list) for x in value if isinstance(x, dict) and "steps" in x]
        at = end
    return out


def _next_move(ref):
    base, *moves = ref.split("|")
    for move in ("upper", "pad", "tab"):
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


def more_from_code(history, known, n):
    """A burst without a model: starters and one-step variations that are not on the list yet. It runs out, because code has no imagination."""
    pool = from_code() + follow_ups([(json.loads(json.dumps(item)), "held", "", "") for item in STARTERS], 99) + follow_ups([h for h in history if h[0]], 99)
    fresh = {item["title"]: item for item in pool if item["title"] not in known}
    return list(fresh.values())[:n]


def from_code(history=()):
    """Variations on what already exists, for the simulation. The first round is a set of starters, later rounds follow up."""
    if history:
        return follow_ups(history)
    return json.loads(json.dumps(STARTERS))
