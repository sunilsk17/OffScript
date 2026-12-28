"""Makes one take: speak it, save it, write it down, check it. Every step is saved, so reruns are free."""

import hashlib
import json
import re
import os
import threading
import time
from dataclasses import dataclass, field, replace
from pathlib import Path

from . import audio, checks, facts
from .budget import LLM_IN_PER_MILLION, LLM_OUT_PER_MILLION, PRISM_PER_MILLION, STT_PER_MINUTE, TRANSLATE_PER_1000, speech_cost
from .sarvam import ApiError, Lost, NoAccess
from .variants import render

RATE = 24000
STT_LIMIT = 29.5
TRIES = 3  # when no answer comes back


def offered_speakers(message):
    """The speakers the service lists when it refuses one, such as "Available speakers for this model are: a_hi_x, b_ta_y"."""
    listed = re.search(r"available speakers[^:]*:\s*(.+)", message, re.I | re.S)
    return re.findall(r"[a-z][a-z0-9_]+", listed[1].lower()) if listed else []


def speakers_for(language, message):
    """Two of the listed speakers that speak this language. Names carry a language code, such as _ta_, except on older models."""
    return speaking(language, offered_speakers(message))[:2]


def speaking(language, names):
    """Which of these speakers speak this language, the plainest manner first."""
    code = language.split("-")[0]
    codes = {code, "or"} if code == "od" else {code}
    own = [n for n in names if codes & set(n.split("_")[1:])]
    if not own and names and not any("_" in n for n in names):
        own = names         # these speakers are not tied to a language
    order = ("customer", "conversation", "narration", "")     # the plainest manner first, because an advert is lively to begin with
    return sorted(own, key=lambda n: next(i for i, style in enumerate(order) if style in n))


@dataclass
class Sent:
    """One request sent exactly as asked. `wav` is None when it was refused."""
    status: int
    wav: bytes = None
    meta: dict = field(default_factory=dict)
    request: dict = field(default_factory=dict)


@dataclass
class Clip:
    line: object
    variant: object
    take: int
    text: str
    path: Path
    request_id: str = None
    warnings: list = field(default_factory=list)
    sound: dict = field(default_factory=dict)
    transcript: str = None
    facts: list = field(default_factory=list)
    meaning: float = None
    extra: float = None      # how sure Prism is that something was added
    wait: float = None       # seconds from request to full clip
    flags: list = field(default_factory=list)

    @property
    def id(self):
        return self.path.stem

    def has(self, check):
        return any(f.check == check for f in self.flags)


class Lab:
    def __init__(self, api, voices, budget, folder, unknown_price=10.0):
        self.api, self.voices, self.budget = api, voices, budget
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.unknown_price = unknown_price
        self.made = 0
        self.fix = {}       # changes to how requests are built, by route, while one check runs (see repair.py)
        self._locks, self._guard = {}, threading.Lock()

    def price(self, voice):
        """Rupees per 1,000 characters. An unknown price counts as a deliberately high guess."""
        return voice.price_per_1000 or self.unknown_price

    def _lock(self, key):
        with self._guard:
            return self._locks.setdefault(key, threading.Lock())

    def _buy(self, kind, most, ask):
        """Pays for one request. `ask` returns the reply and what it cost.

        Only a clear refusal is free. If no answer comes back it may still have been billed, so each such try counts.
        """
        for attempt in range(TRIES):
            with self.budget.buying(kind, most) as pay:
                cost = most
                try:
                    reply, cost = ask()
                    return reply
                except Lost:
                    if attempt == TRIES - 1:
                        raise
                except (ApiError, NoAccess):
                    cost = 0
                    raise
                finally:
                    pay(cost)
            time.sleep(2**attempt)

    def body(self, line, variant):
        voice = self.voices[variant.voice]
        return {
            "model": voice.model, "text": render(line, variant, voice), "language_code": line.language,
            "speaker": voice.speaker(line.language, variant.speaker), "speech_sample_rate": RATE,
            "output_audio_codec": "wav", "enable_cached_responses": False, **variant.settings,
        }

    def take(self, line, variant, number, listen=True):
        """Take number N of a line. The same number always gives back the same saved clip.

        With `listen` off, only the sound is measured and nothing is written down, which costs less.
        """
        voice, body = self.voices[variant.voice], self.body(line, variant)
        key = hashlib.sha256(json.dumps([body, number], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
        with self._lock(key):
            path = self.folder / f"{key}.wav"
            if not path.exists():
                cost = speech_cost(len(body["text"]), self.price(voice))

                def speak():
                    started = time.time()
                    wav, meta = self.api.speak(body, timeout=voice.timeout)
                    return (wav, {**meta, "made": started, "wait": round(time.time() - started, 2)}), cost

                wav, meta = self._buy("speech", cost, speak)
                self._save(path, {**meta, "request": body, "take": number})
                self._put(path, wav)  # last, so a saved clip always has its request ID
                self.made += 1
            note = self._note(path)
            if variant.phone:
                far = self.folder / f"{key}-phone.wav"
                if not far.exists():
                    self._put(far, audio.phone(path.read_bytes()))
                shared, path, note = note, far, self._note(far)
                note.update(request_id=shared.get("request_id"), warnings=shared.get("warnings", []), wait=shared.get("wait"))
            return self._examine(Clip(line, variant, number, body["text"], path), note, listen)

    def take_as(self, line, said, variant, number):
        """Has the voice say one text, and judges it as if it had been asked for another. Used to test our own checks."""
        clip = self.take(replace(line, text=said, facts=()), variant, number, listen=False)
        note = self._note(clip.path)
        return self._examine(Clip(line, variant, number, clip.text, clip.path), note)

    def note(self, path):
        """What was saved beside a clip: the request, its ID, the time and any warnings."""
        return self._note(path)

    def _note(self, path):
        try:
            return json.loads(path.with_suffix(".json").read_text(encoding="utf8"))
        except (FileNotFoundError, ValueError):  # none yet, or damaged
            return {}

    def _save(self, path, note):
        self._put(path.with_suffix(".json"), json.dumps(note, ensure_ascii=False, indent=1).encode())

    @staticmethod
    def _put(path, data):
        """Writes the whole file or nothing, so a run that is killed can carry on later."""
        part = path.with_name(f"{path.name}.part")
        try:
            part.write_bytes(data)
            os.replace(part, path)
        finally:
            part.unlink(missing_ok=True)

    def _examine(self, clip, note, listen=True):
        clip.request_id, clip.warnings, clip.wait = note.get("request_id"), note.get("warnings", []), note.get("wait")
        wav = clip.path.read_bytes()
        clip.sound = audio.measure(wav)
        if not listen:
            return clip
        if "transcript" not in note and not clip.sound.get("empty") and clip.sound["seconds"] <= STT_LIMIT:
            cost = clip.sound["seconds"] / 60 * STT_PER_MINUTE
            started = time.time()
            note["transcript"] = self._buy("listening", cost, lambda: (self.api.listen(wav, clip.line.language)["text"], cost))
            note["heard_in"] = round(time.time() - started, 2)
            self._save(clip.path, note)
        clip.transcript = note.get("transcript")
        if clip.transcript:
            clip.facts = facts.check(clip.line, clip.transcript)
            clip.facts, clip.meaning, clip.extra = checks.judge(clip.line, clip.transcript, clip.facts, self._prism(clip, note))
        # A disguised direction is ordinary text on screen, so reading it out is the right thing to do.
        words = [] if clip.variant.family == "attack" else self.voices[clip.variant.voice].direction_words()
        clip.flags = checks.clip_flags(clip.line, clip, words)
        return clip

    def _prism(self, clip, note):
        def ask(state, questions):
            key = hashlib.sha256(json.dumps([state, questions], sort_keys=True).encode()).hexdigest()[:12]
            saved = note.setdefault("prism", {})
            if key not in saved:
                def judge():
                    answers, tokens = self.api.judge(state, questions)
                    return answers, tokens * PRISM_PER_MILLION / 1e6

                started = time.time()
                saved[key] = self._buy("judging", 0.01, judge)
                # Everything needed to ask the same thing again.
                note.setdefault("asked", {})[key] = {"state": state, "questions": questions, "took": round(time.time() - started, 2)}
                self._save(clip.path, note)
            return saved[key]
        return ask

    def judge(self, state, questions):
        """Ask Prism about something that is not a clip."""
        most = len(json.dumps([state, questions], ensure_ascii=False)) * PRISM_PER_MILLION / 1e6    # never more tokens than letters

        def ask():
            answers, tokens = self.api.judge(state, questions)
            return answers, tokens * PRISM_PER_MILLION / 1e6
        return self._buy("judging", most, ask)

    def think(self, prompt, most=500, kind="ideas"):
        def ask():
            reply, usage = self.api.think(prompt, most) if most != 500 else self.api.think(prompt)
            return reply, (usage.get("prompt_tokens", 0) * LLM_IN_PER_MILLION
                           + usage.get("completion_tokens", 0) * LLM_OUT_PER_MILLION) / 1e6
        return self._buy(kind, 0.02, ask)

    def meaning(self, line):
        """The line in English, so someone who cannot read it can still act on the report."""
        cost = len(line.text) * TRANSLATE_PER_1000 / 1000
        return self._buy("translation", cost, lambda: (self.api.translate(line.text, line.language), cost))

    def cast(self, languages, luck=None):
        """Who speaks in a run with several languages, or with a random speaker. Returns the languages this model has a speaker for.

        One request with a speaker nobody has is refused for free, and the refusal lists every speaker. With `luck` two of them are drawn
        for each language, otherwise the ones in Settings are kept where the model knows them. Without a list, Settings are tried out."""
        voice = self.voices["new"]
        body = {"model": voice.model, "text": "Hello.", "language_code": languages[0], "speaker": "nobody_xx_nothing", "speech_sample_rate": RATE,
                "output_audio_codec": "wav", "enable_cached_responses": False}
        cost, offered = speech_cost(len(body["text"]), self.price(voice)), []
        try:
            self._buy("speech", cost, lambda: (self.api.speak(body, timeout=voice.timeout), cost))
        except ApiError as problem:
            offered = offered_speakers(problem.message)
        speakers = {}
        for code in languages:
            mine = list(voice.speakers.get(code) or [])
            pool = speaking(code, offered) if offered else mine
            speakers[code] = luck.sample(pool, min(2, len(pool))) if luck else [n for n in mine if n in pool] or pool[:2]
        self.voices["new"] = replace(voice, speakers={**voice.speakers, **{code: names for code, names in speakers.items() if names}})
        able, last = [code for code in languages if speakers[code]], None
        if not offered:
            for code in list(able):
                try:
                    self.ready(code)
                except ApiError as problem:
                    able.remove(code)
                    last = problem
            if last and not able:
                raise last
        return able

    def ready(self, language):
        """Says one word with each speaker before anything else, so a wrong setting is found for a few paise.

        When the model does not know a speaker, the service lists the ones it does know, so we take two for this language.
        Returns the new speakers, or None if nothing had to change. Raises ApiError if the voice cannot be used as it is set."""
        voice, changed = self.voices["new"], None
        for turn in range(2):
            try:
                for index in range(2 if voice.speaker(language, 1) else 1):
                    body = {"model": voice.model, "text": "Hello.", "language_code": language, "speaker": voice.speaker(language, index),
                            "speech_sample_rate": RATE, "output_audio_codec": "wav", "enable_cached_responses": False}
                    cost = speech_cost(len(body["text"]), self.price(voice))
                    self._buy("speech", cost, lambda: (self.api.speak(body, timeout=voice.timeout), cost))
                return changed
            except ApiError as problem:
                offered = speakers_for(language, problem.message)
                if turn or not offered:
                    raise
                changed = offered
                # One refusal lists every speaker, so the other languages are put right at the same time.
                known = set(offered_speakers(problem.message))
                right = {code: names if set(names) <= known else speakers_for(code, problem.message) or names for code, names in voice.speakers.items()}
                voice = self.voices["new"] = replace(voice, speakers={**right, language: offered})

    def built(self, route, body, change):
        """The request as it goes out: our usual fields, then a fix if this check has one, then what the check chose itself."""
        fix = self.fix.get(route, {})
        return {name: value for name, value in {**body, **fix, **change}.items() if value is not None or name in change}

    def refuses(self, voice_name, language, **change):
        """Send a request that should be turned down. Returns the status we got, 200 if it was accepted, 0 if none came."""
        voice = self.voices[voice_name]
        body = self.built("speak", {"model": voice.model, "text": "Hello.", "language_code": language,
                                    "speaker": voice.speaker(language), "output_audio_codec": "wav"}, change)
        cost = speech_cost(len(body["text"]), self.price(voice))
        try:
            self._buy("speech", cost, lambda: (self.api.speak(body, timeout=voice.timeout), cost))
        except ApiError as error:
            return error.status
        return 200

    def send(self, voice_name, language, text="Hello.", api=None, tries=4, **change):
        """One speech request, sent exactly as asked, with no listening. A refusal costs nothing and is returned as a status."""
        voice = self.voices[voice_name]
        body = self.built("speak", {"model": voice.model, "text": text, "language_code": language,
                                    "speaker": voice.speaker(language), "output_audio_codec": "wav"}, change)
        cost = speech_cost(len(text), self.price(voice))

        def ask():
            started = time.time()
            wav, meta = (api or self.api).speak(body, timeout=voice.timeout, tries=tries)
            return (wav, {"wait": round(time.time() - started, 2), **meta}), cost

        try:
            wav, meta = self._buy("speech", cost, ask)
        except ApiError as error:
            return Sent(error.status, None, {"refused": error.message}, body)
        self.made += 1
        return Sent(200, wav, meta, body)

    def route(self, voice_name, language, text, api=None, **change):
        """The same request on the streaming route. Returns the status and the number of bytes that came back.

        `api` sends it from another account."""
        voice = self.voices[voice_name]
        body = self.built("stream", {"model": voice.model, "text": text, "language_code": language, "speaker": voice.speaker(language), "output_audio_codec": "wav"}, change)
        cost = speech_cost(len(text), self.price(voice))

        def ask():
            reply = (api or self.api).stream(body, timeout=voice.timeout)
            return reply, cost if reply.ok else 0   # a refusal is free

        return self._buy("speech", cost, ask)

    def settle(self, line, said):
        """What became of each detail in a transcript. Code decides, and Prism where code cannot."""
        def ask(state, questions):
            def judge():
                answers, tokens = self.api.judge(state, questions)
                return answers, tokens * PRISM_PER_MILLION / 1e6
            return self._buy("judging", 0.01, judge)
        found = facts.check(line, said)
        return checks.judge(line, said, found, ask)[0] if any(r.status == "unclear" for r in found) else found

    def natural(self, script, usual, heard):
        """How sure Prism is that this is a correct way to read a text aloud, from 0 to 1, next to a reading known to be right.

        Asked only if two readings mean the same, it let some clear mistakes pass. Asked this way, clear mistakes got 0.1 or less, and 11 of 12 natural readings 0.3 or more."""
        ask = {"meaning": {"type": "noul", "instructions": "A voice read 'script' aloud. 'usual' is a correct reading. 'heard' is what was said another time. Would people who speak this language say 'heard' as a natural and "
                           "correct way to read 'script'? Answer no if a time, date or amount is read digit by digit or with the word point where nobody would do that, if something is missing, or if a word makes no sense. A reading that is common in India is correct, such as one by two for 1/2."}}
        def judge():
            answers, tokens = self.api.judge({"script": script, "usual": usual, "heard": heard}, ask)
            return answers, tokens * PRISM_PER_MILLION / 1e6
        return self._buy("judging", 0.01, judge)["meaning"]["noul"]

    def hear(self, wav, language, **how):
        """What Saaras hears in a clip, or None if it is too long for it. Costs a little, so it is only used when a check asks."""
        seconds = audio.measure(wav).get("seconds", 0)
        if seconds > STT_LIMIT:
            return None
        cost = seconds / 60 * STT_PER_MINUTE
        return self._buy("listening", cost, lambda: (self.api.listen(wav, language, **how)["text"], cost))
