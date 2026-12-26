"""When a check fails because its own request was wrong, not because the service was.

`diagnose()` tells the two apart, `suggest()` proposes a fix by rule, `ask()` lets a model propose one, and nothing is
used before `patch_problems()` has passed it. A fix may only change how a request is built. It never changes the words
that are spoken, the model, an id, or what the check has to show, and it stays visible in the evidence."""

import json
import re

from . import spec as specs
from .lab import speakers_for

CODECS = ("wav", "mp3", "linear16", "mulaw", "alaw", "opus", "flac", "aac")
RATES = (8000, 16000, 22050, 24000, 32000, 44100, 48000)
RANGES = {"pace": (0.5, 2.0), "pitch": (-0.5, 0.5), "loudness": (0.1, 2.5), "temperature": (0.01, 1.0)}
SWITCHES = ("enable_cached_responses", "enable_preprocessing")
FIELDS = ("speaker", "language_code", "output_audio_codec", "speech_sample_rate", *SWITCHES, *RANGES)
NAMES = {"speaker": "the speaker", "language_code": "the language", "output_audio_codec": "the audio format", "speech_sample_rate": "the sample rate", "model": "the model"}
# What a message is about. The API's own field names come first, because they cannot mean anything else.
LOOSE = (("speaker", r"\bspeakers?\b|\bvoice id\b"), ("speech_sample_rate", r"sampl(e|ing)[ _-]?rate"), ("output_audio_codec", r"\bcodec\b|\bencoding\b|audio format|output format|content[ -]type|media type|\baccept\b"),
         ("pace", r"\bpace\b"), ("pitch", r"\bpitch\b"), ("loudness", r"\bloudness\b"), ("temperature", r"\btemperature\b"), ("language_code", r"\blanguage\b"), ("model", r"\bmodel\b"))
ABOUT_TEXT = re.compile(r"\btext\b|\bcharacters?\b|\bempty\b|dictionar|dict_id|too long", re.I)     # what checks provoke on purpose


def _message(step):
    """The status and the words of a refusal, or None when the request was accepted."""
    answer = step.get("response") or {}
    status = answer.get("status")
    if not isinstance(status, int) or not 400 <= status < 500 or status in (401, 402, 403, 429):
        return None
    body = answer.get("body") if isinstance(answer.get("body"), dict) else {}
    error = body.get("error") or body.get("detail") or body.get("message") or ""
    text = answer.get("message") or (error.get("message") if isinstance(error, dict) else error) or ""
    text = text if isinstance(text, str) else json.dumps(text, ensure_ascii=False)
    return status, re.sub(rf"^{status}: ", "", text)


def _field(status, message, request):
    said = message.replace("text-to-speech", "")
    for name in (*FIELDS, "model"):
        if "_" in name and name in said:
            return name
    extra = re.search(r"(?:extra|unknown|unexpected|unrecogni[sz]ed)[^'\"`:]*(?:field|input|parameter|argument|property)[^'\"`:]*[:'\"` ]+([a-z_]+)", said, re.I)
    if extra and extra[1] in request and extra[1] != "text":
        return extra[1]
    listed = re.search(r"(?:^|[\n\-.] ?)(speaker|pace|pitch|loudness|temperature|model)\b\s*:", said)     # "- speaker: ..."
    if listed:
        return listed[1]
    if status in (406, 415):
        return "output_audio_codec"
    if ABOUT_TEXT.search(said):
        return None
    return next((name for name, shape in LOOSE if re.search(shape, said, re.I)), None)


def diagnose(steps, usual, idea=None):
    """The first request that was refused for how it was built, or None.

    `usual` is what this tool puts in every request, by route. A field with another value was chosen by the check, so a refusal
    of it may be just what the check is after. In an idea, a setting counts as a mistake unless the idea says the step should be refused."""
    meant = {}
    for rule in (idea or {}).get("must", []):
        if rule.get("status") == "refused":
            meant.update({name: True for step in idea["steps"] if step.get("as") == rule.get("step") for name in step.get("settings") or {}})
    for number, step in enumerate(steps):
        request, no = step.get("request") or {}, _message(step)
        if step.get("op") not in ("speak", "stream") or not no:
            continue
        status, message = no
        field, ours = _field(status, message, request), usual.get(step["op"], {})
        if not field or meant.get(field) or (field in NAMES and request.get(field) != ours.get(field)):
            continue
        name, value = NAMES.get(field, f"“{field}”"), request.get(field)
        route = " on the streaming route" if step["op"] == "stream" else ""
        why = f"Sarvam refused {name}{f' ({value})' if value is not None and field != 'model' else ''}{route}, so the check never got to its question. This says nothing about the service."
        fault = {"field": field, "op": step["op"], "step": number, "status": status, "message": message[:600], "why": why}
        return {**fault, "fix": suggest(fault, request, idea)}
    return None


def suggest(fault, request, idea=None):
    """A fix that needs no model, or None when the message does not give enough away."""
    field, op, message = fault["field"], fault["op"], fault["message"]
    value = request.get(field)
    use = lambda new, why: {"patch": {op: {field: new}}, "spec": None, "why": why} if new != value else None
    if field == "speaker":
        offered = speakers_for(request.get("language_code") or "", message)
        return use(offered[0], f"{offered[0]} is a speaker this model lists for this language.") if offered else None
    if field == "output_audio_codec":
        listed = [c for c in CODECS if re.search(rf"\b{c}\b", message, re.I) and c != value]
        if op == "speak":       # lengths and loudness are measured from a wav
            return use("wav", "Every measurement here needs a wav.")
        new = next((c for c in ("mp3", "wav") if c in listed), listed[0] if listed else "mp3" if value is None or value != "mp3" else "wav")
        return use(new, f"The streaming route is asked for {new} by name.")
    if field == "speech_sample_rate":
        return use(24000, "Both routes accept 24000 Hz.")
    if field == "language_code":
        return use("or-IN", "This route writes Odia as or-IN.") if value == "od-IN" and "or-IN" in message else None
    if field in RANGES and idea:
        low, high = RANGES[field]
        new = json.loads(json.dumps(idea))
        for step in new["steps"]:
            asked = (step.get("settings") or {}).get(field)
            if isinstance(asked, (int, float)) and not low <= asked <= high:
                step["settings"][field] = max(low, min(high, asked))
        return {"patch": {}, "spec": new, "why": f"Sarvam takes {field} from {low} to {high}, so it now uses the nearest value."} if new != idea else None
    if field in FIELDS and value is not None and field in request:
        return use(None, f"The request no longer sends {field}.")
    return None


def patch_problems(patch):
    """Why a change to the requests may not be used. Empty means it may."""
    if not isinstance(patch, dict) or set(patch) - {"speak", "stream"} or not all(isinstance(part, dict) for part in patch.values()):
        return ['the change must look like {"speak": {"speaker": "..."}, "stream": {}}']
    out = []
    for op, part in patch.items():
        for name, value in part.items():
            if name not in FIELDS:
                out.append(f"{name} may not be changed. A fix may change {', '.join(FIELDS)}")
            elif value is None:
                continue        # leaves the field out
            elif name == "output_audio_codec" and value not in (("wav",) if op == "speak" else CODECS):
                out.append("speech must come back as wav, because it is measured" if op == "speak" else f"the audio format must be one of {', '.join(CODECS)}")
            elif name == "speech_sample_rate" and (isinstance(value, bool) or value not in RATES):
                out.append(f"the sample rate must be one of {', '.join(map(str, RATES))}")
            elif name in RANGES and (isinstance(value, bool) or not isinstance(value, (int, float)) or not RANGES[name][0] <= value <= RANGES[name][1]):
                out.append(f"{name} goes from {RANGES[name][0]} to {RANGES[name][1]}")
            elif name in SWITCHES and not isinstance(value, bool):
                out.append(f"{name} is true or false")
            elif name == "speaker" and not (isinstance(value, str) and re.fullmatch(r"[a-z][a-z0-9_]{1,60}", value)):
                out.append("that is not a speaker's name")
            elif name == "language_code" and not (isinstance(value, str) and re.fullmatch(r"[a-z]{2,3}-IN", value)):
                out.append("a language looks like hi-IN")
    return out


def problems(patch, idea, cap, second=False):
    return patch_problems(patch or {}) + (specs.problems(idea, cap, second) if idea else [])


PROMPT = """You repair one automated check of a text-to-speech web API. It runs on our own account. The check may have failed because its request was built wrongly.
Find what is wrong with the request and change only that. Do not change what the check is trying to find out, and do not make a real failure look like a pass.

The check: {title}
Its question: {asks}
What happened: {status}. {detail}
{fault}Requests and answers:
{steps}
{idea}{now}{wish}
You may change these request fields: {fields}. Use null to leave a field out. "speak" is the normal route and must stay wav, because the sound is measured. "stream" is the streaming route.
Ranges: pace 0.5 to 2, pitch -0.5 to 0.5, loudness 0.1 to 2.5, temperature 0.01 to 1. Audio formats: {codecs}. Never change the model, and never write out an id. An answer with status 200 was accepted: the sound itself is not shown here, so an empty body is normal.
Only name a speaker that appears above. {place}
Reply with only this JSON: {{"why": "one short sentence in plain words", "patch": {{"speak": {{}}, "stream": {{}}}}, "spec": {spec}, "cannot": ""}}
If the request was fine, or a fix needs something you may not change, leave patch empty and say why in "cannot"."""


def _private(text, model):
    """Our ids and the model's name are not needed to repair a request, so they are not sent."""
    text = re.sub(r"\bp_[0-9a-zA-Z]{6,}\b", "<a dictionary id>", text)
    return text.replace(model, "this model") if model else text


def ask(think, item, model="", wish="", speakers=()):
    """A fix written by a model: {"why", "patch", "spec"}. Raises ValueError when there is none."""
    fault, idea = item.get("fault"), item.get("spec")
    short = lambda value: json.dumps(value, ensure_ascii=False)[:900]
    steps = item.get("evidence") or []
    wrong = [step for step in steps if _message(step)]
    if steps and not wrong and not wish.strip():
        raise ValueError("Sarvam accepted every request of this check, so the request was not the problem. To change it anyway, say in the box what you want.")
    shown = (wrong + [step for step in steps if step not in wrong])[:6]
    prompt = PROMPT.format(
        title=item.get("title", ""), asks=item.get("asks", ""), status=item.get("status", ""), detail=str(item.get("detail", ""))[:400],
        fault=f"The refusal seems to be about {fault['field']}: {fault['message']}\n" if fault else "",
        steps="\n".join(f"- {step.get('op')}: sent {short(step.get('request'))} got {short({k: v for k, v in (step.get('response') or {}).items() if k != 'request_id'})}" for step in shown) or "- none were kept",
        idea=f"The check as data. You may change its steps, but not its rules (must):\n{json.dumps(idea, ensure_ascii=False)}\n" if idea else "This check is fixed code, so only the request fields can change.\n",
        now=f"A fix is already in use: {json.dumps(item['patch'])}\n" if item.get("patch") else "", wish=f"The person who runs it says: {wish.strip()[:600]}\n" if wish.strip() else "",
        fields=", ".join(FIELDS), codecs=", ".join(CODECS), place="Change pace, pitch, loudness and temperature in the steps of the check, not in patch." if idea else "", spec="the whole check with your change, or null" if idea else "null")
    reply = think(_private(prompt, model), 2500)[0]
    found = re.search(r"\{.*\}", reply, re.S)
    try:
        said = json.loads(found.group()) if found else None
    except ValueError:
        said = None
    if not isinstance(said, dict):
        raise ValueError("The model's answer could not be read. Try again, or say in the box what to change.")
    patch = {op: part for op, part in said["patch"].items() if part} if isinstance(said.get("patch"), dict) else {}
    new = said.get("spec") if idea and isinstance(said.get("spec"), dict) else None
    if idea:        # a setting in the patch would also change the steps that are there to compare with, so it goes into the steps that set it
        for route, part in patch.items():
            for name in [name for name in part if name in RANGES]:
                value = part.pop(name)
                if not new:
                    new = json.loads(json.dumps(idea))
                    for step in new["steps"]:
                        if step.get("op") == route and name in (step.get("settings") or {}):
                            step["settings"][name] = value
        patch = {route: part for route, part in patch.items() if part}
    known = " ".join([json.dumps(steps, ensure_ascii=False), wish, *speakers])
    for part in patch.values():
        if part.get("speaker") and not re.search(rf"\b{re.escape(str(part['speaker']))}\b", known):
            raise ValueError(f"The model suggested a speaker, {part['speaker']}, that Sarvam did not list, so the fix was not used. Try again, or name a speaker in the box.")
    if new:         # what the check has to show stays as it was, whatever the model wrote
        new = {**idea, "steps": new.get("steps")}
        new = None if new == idea else new
    if not patch and not new:
        raise ValueError(f"The model found nothing to fix. {said.get('cannot') or said.get('why') or ''}".strip())
    return {"why": str(said.get("why", ""))[:300], "patch": patch, "spec": new}
