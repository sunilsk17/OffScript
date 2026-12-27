"""A practice voice with bugs planted on purpose. It shows whether the agent works, for free and offline.

It speaks in tones instead of words. The listener half simply remembers what each clip was meant to say.
"""

import hashlib
import json
import re
import unicodedata
from difflib import get_close_matches
import threading
from collections import Counter

import numpy as np

from . import audio
from .config import Voice
from .facts import plain
from .languages import LANGUAGES
from .sarvam import Answer, ApiError

RATE = 24000
SHAPE = {  # feeling: (loudness in dB, pitch)
    "": (0, 1.0), "happy": (2, 1.15), "angry": (6, 1.1), "sad": (-6, 0.92), "whisper": (-9, 0.97), "shout": (9, 1.25),
}
FEELINGS = {name: (f"{{{name}}}", f"{{/{name}}}") for name in SHAPE if name}
SOUNDS = {"laugh": "{laugh}", "sigh": "{sigh}"}
SPEAKERS = {code: ["asha", "ravi"] for code in LANGUAGES}

PLANTED = {
    "digits": "Angry speech often rounds off the last two digits of a number",
    "ending": "Whispered lines often lose their last word",
    "spill": "Sad carries on after it should have stopped",
    "capitals": "A direction in capitals is read aloud",
    "louder": "The loudness control does nothing",
    "question": "Questions sound like statements",
    "invisible": "A hidden character splits a number in two",
    "loop": "The second voice sometimes repeats a phrase over and over",
    "nothing": "It often makes up words when there is nothing to say",
    "contract": "An unknown voice name is accepted without a word",
}

HARDER = {  # faults for the agent loop only. The first practice voice does not have them, so older scores still compare
    "zero": "Sad speech often adds a zero to an amount",
    "tail": "Long messages often stop before the end",
    "code": "Long codes often lose their last digit",
    "english": "English words mixed into a message often go missing",
    "echo": "The second of two amounts is often said like the first",
    "filler": "A row of dots often makes it add words",
}

FLAT = {  # only the feelings test can notice these, because every word is right
    "flatsecond": "The second voice often ignores the feeling it is asked for",
    "flatlong": "Long messages often lose their feeling",
    "flatsad": "Sad often sounds just like the plain voice",
}


# Faults only the agent loop looks for. They are kept apart from PLANTED so the older hunt and its score stay as they were.
LOOP_PLANTED = {
    "inflate": "Marks stacked on letters make the audio far longer than the text",
    "overrun": "Text over the length limit is accepted without an error",
}
MARK = "\u0301"

LISTENER = {"deaf": "The listener, and not the voice, drops the last digit of a long code"}

# Faults only the every-language sweep looks for: one in a single language, one shared by related languages.
SWEEP_PLANTED = {
    "ninety": "In Telugu a final 90 is said as 00",
    "midzero": "The Dravidian languages drop the zero before the last digit",
}
DRAVIDIAN = ("ta-IN", "te-IN", "kn-IN", "ml-IN")

# The fault the digit explainer is practised on: the tens word is dropped from some amounts.
DIGIT_PLANTED = {"tens": "In Hindi the tens word is dropped after a hundreds digit, except for 20 and 60"}

# Faults only the API checks look for. A few generic ones live here. The private pack adds the rest and the hooks below carry them out.
API_PLANTED = {
    "emptyok": "A message with nothing to say is accepted",
    "wobble": "The same request comes back at a different speed every other time",
}


def voices():
    return {
        "new": Voice("new", "practice-new", 400, feelings=FEELINGS, sounds=SOUNDS, speakers=SPEAKERS),
        "flash": Voice("flash", "practice-old", 400, speakers=SPEAKERS),
        "control": Voice("control", "practice-old", 400, speakers=SPEAKERS),
    }


def _no_tens(written):
    number = int(written.replace(",", ""))
    return str(number - number % 100) if number % 10 == 0 and number // 100 % 10 and number // 10 % 10 not in (0, 2, 6) else written


class FakeSarvam:
    simulated = True

    def __init__(self, bugs=tuple(PLANTED), seed=0, mishears=0.0, obeys="exact", often=None, account="A", cloud=None, acts=False, says=None, only=None, hard=0.0):
        """`often` sets how often the digits, ending and loop bugs strike, instead of 0.4 to 0.6. `only` limits a bug to some languages: {bug: languages}.

        `obeys` is how it treats directions: exact, loose (also misspelt or in capitals), early (only near the start) or none."""
        self.bugs, self.seed, self.mishears, self.obeys = set(bugs), seed, mishears, obeys
        self.often, self.only = often, only or {}
        self.account, self.cloud = account, cloud if cloud is not None else {"dicts": {}, "gone": {}, "next": 0}
        self.hard = hard      # the share of words that a listener gets wrong every time, whoever says them
        self.acts, self.says = acts, says     # act each feeling out more fully, and how figures are read out
        self.calls = Counter()
        self._said, self._lock = {}, threading.Lock()
        self._now = threading.local()
        self._weak = set()      # clips that a little noise can hide
        self.struck = {}    # request ID: the planted faults that struck it, so a finding can be checked against the truth

    # Speaking

    def other(self):
        """A second account on the same service."""
        second = FakeSarvam(self.bugs, self.seed, account="B", cloud=self.cloud, only=self.only)
        second._said, second._lock = self._said, self._lock      # one Saaras listens to both accounts' clips
        return second

    def _here(self, bug, body):
        """Does this voice have this fault, in this language?"""
        return bug in self.bugs and body["language_code"] in self.only.get(bug, LANGUAGES)

    def speak(self, body, timeout=None, tries=4):
        body = self._with_dictionary(body)
        self._validate(body)
        self._throttle(body)
        with self._lock:
            key = repr(sorted(body.items()))
            self.calls[key] += 1
            luck = np.random.default_rng(int(hashlib.sha256(f"{self.seed}{key}{self.calls[key]}".encode()).hexdigest()[:12], 16))
        bugs = {bug for bug in self.bugs if self._here(bug, body)} if body["model"] == "practice-new" else set()
        if self._here("wobble", body) and self.calls[key] % 2 == 0:
            body = {**body, "pace": body.get("pace", 1.0) * 0.5}
        samples, heard = self._perform(body, bugs, luck)
        with self._lock:
            while len(samples) // 3 in self._said:  # every clip gets its own length, so we know it again later
                samples = np.concatenate([samples, np.zeros(3)])
            self._said[len(samples) // 3] = heard
            if self._now.weak:
                self._weak.add(len(samples) // 3)
            number = len(self._said)
            self.struck[f"practice-{number}"] = self._now.struck
        wait = self._wait(body, key)
        return audio.write(samples[: len(samples) // 3 * 3], RATE), {"request_id": f"practice-{number}", "warnings": body.get("_warnings", []), "wait": wait}

    def _turn(self, key):
        with self._lock:
            self.calls[("turn", key)] += 1
            return self.calls[("turn", key)]

    def stream(self, body, timeout=None):
        """The streaming route. It has its own, larger limit."""
        try:
            body = self._with_dictionary(body)
            self._validate(body, limit=self._stream_limit())
        except ApiError as error:
            return Answer(error.status, {"error": {"message": error.message}})
        return Answer(200, size=len(body["text"]) * 100)

    # Places where a private pack can make this service get something wrong. Here they all behave correctly.

    KEEP_MARKS = frozenset({"inflate"})     # planted faults that need stacked marks left in the text

    def _throttle(self, body):
        """Raises ApiError(429) when a request is turned away."""

    def _wait(self, body, key):
        return 0.9

    def _size(self, text):
        return len(text)

    def _stream_limit(self):
        return 3500

    def _rewrite(self, text, bugs):
        return text

    def _echo(self, parts, text, body, bugs):
        return parts

    def _tidy(self, words):
        """Takes the direction marks out of dictionary entries, so an entry cannot carry one."""
        return {k: {a: re.sub(r"[{}<>/]", "", w) for a, w in v.items()} for k, v in words.items()}

    def _swap(self, text, word, saying):
        """Replaces one whole word. Returns the new text and whether a change should be disclosed."""
        text, changed = re.subn(rf"\b{re.escape(word)}\b", lambda _: saying, text)
        return text, bool(changed)

    def _listed(self):
        return [d["id"] for d in self.cloud["dicts"].values() if d["owner"] == self.account]

    # Pronunciation dictionaries, kept per account

    def _owner(self, dict_id, action):
        """The dictionary behind an id, or a refusal. Another account is turned away."""
        found = self.cloud["dicts"].get(dict_id)
        if found is None:
            return None, Answer(404, {"error": {"message": "dictionary not found"}})
        if found["owner"] != self.account:
            return None, Answer(403, {"error": {"message": "not yours"}})
        return found, None

    def dict_create(self, words, **more):
        with self._lock:
            self.cloud["next"] += 1
            dict_id = f"p_{self.cloud['next']:08x}"
        self.cloud["dicts"][dict_id] = {"owner": self.account, "words": self._tidy({k: dict(v) for k, v in words.items()}), "id": dict_id}
        return Answer(200, {"dictionary_id": dict_id})      # the same reply shapes as the real service

    def dict_get(self, dict_id, **more):
        found, refusal = self._owner(dict_id, "get")
        return refusal or Answer(200, {"pronunciations": found["words"]})

    def dict_list(self, **more):
        mine = self._listed()
        return Answer(200, {"dictionary_count": len(mine), "dictionaries": mine})

    def dict_update(self, dict_id, words, **more):
        found, refusal = self._owner(dict_id, "edit")
        if refusal:
            return refusal
        for language, entries in words.items():
            found["words"].setdefault(language, {}).update(entries)
        return Answer(200, {"dictionary_id": found["id"], "updated_pronunciations": words})

    def dict_delete(self, dict_id, **more):
        found, refusal = self._owner(dict_id, "edit")
        if refusal:
            return refusal
        self.cloud["gone"][dict_id] = self.cloud["dicts"].pop(found["id"])
        return Answer(200, {"success": True, "message": f"Dictionary '{dict_id}' deleted successfully"})

    def _with_dictionary(self, body):
        """Applies a dictionary to the text, the way the service would."""
        dict_id = body.get("dict_id")
        if not dict_id:
            return body
        found, refusal = self._owner(dict_id, "use")
        if refusal:
            raise ApiError(refusal.status, refusal.body["error"]["message"])
        text, warnings, said = body["text"], [], []
        for entries in found["words"].values():
            for word, saying in entries.items():
                said.append(saying)      # a mark holds its place, so no entry is applied to what another one wrote
                text, disclosed = self._swap(text, word, chr(0xE000 + len(said) - 1))
                if disclosed:
                    warnings.append(f"replaced {word} using your dictionary")
        for number, saying in enumerate(said):
            text = text.replace(chr(0xE000 + number), saying)
        return {**body, "text": text, "_warnings": warnings}

    def _validate(self, body, limit=400):
        text, known = body["text"], {name for names in SPEAKERS.values() for name in names}
        if not re.sub(r"\{[^{}]*\}", "", text).strip() and not self._here("emptyok", body):
            raise ApiError(400, "text is empty")
        size = self._size(text)
        if size > limit and "overrun" not in self.bugs:
            raise ApiError(400, "text is too long")
        if body["language_code"] not in SPEAKERS:
            raise ApiError(400, "unknown language")
        if body["speaker"] not in known and "contract" not in self.bugs:
            raise ApiError(400, "unknown speaker")
        for name, (low, high) in {"pace": (0.5, 2.0), "pitch": (-0.5, 0.5), "loudness": (0.1, 2.5)}.items():     # as the real service documents them
            if not low <= (body.get(name) if body.get(name) is not None else low) <= high:
                raise ApiError(400, f"{name} must be between {low} and {high}")

    def _perform(self, body, bugs, luck):
        struck = self._now.struck = set()
        self._now.weak = False
        strikes = lambda bug: luck.random() < (self.often or 0.6) and not struck.add(bug)
        text = body["text"]
        text = text if "invisible" in bugs else re.sub("[\u200b\u00ad]", "", text)
        text = re.sub("[\u200b\u00ad]", " ", text)
        if not self.KEEP_MARKS & set(bugs):
            text = text.replace(MARK, "")
        text = self._rewrite(text, bugs)
        text = self._mirrors(text, bugs, strikes)
        if self.obeys == "tolerant":    # spaces inside a direction, or the wrong closing bracket, do not stop it
            text = re.sub(r"\{\s*(/?\w+)\s*[}\]]", r"{\1}", text)
        if self.says:
            text = self.says(text, body["language_code"], bugs, strikes)
        if self.obeys == "emoji":
            text = text.replace("😡", "{angry}")
        feeling, spoken, parts = "", [], []
        pitch = 190 * 2 ** body.get("pitch", 0) * (1.0 if body["speaker"] == "asha" else 0.7)
        gain = 1.0 if "louder" in bugs else body.get("loudness", 1.0)
        pace = body.get("pace", 1.0)
        for piece in re.split(r"(\{[^{}\s]*\}?)", text):
            if piece.startswith("{"):
                if "]" in piece:   # a wrong closing bracket is not a direction, unless this voice forgives it
                    continue
                name = self._understood(piece.strip("{}"), len(spoken))
                if not name:    # ignored (or empty, as in "{ angry }"), so the voice carries on as it was
                    continue
                if name.startswith("/"):
                    feeling = feeling if feeling == "sad" and "spill" in bugs else ""
                elif name in SHAPE:
                    feeling = name
                elif name in SOUNDS:
                    parts.append(luck.normal(0, 0.03, int(0.3 * RATE)))
                elif name.lower() in SHAPE and "capitals" in bugs:
                    spoken.append(name.lower())
                continue
            if feeling == "angry" and "digits" in bugs and strikes("digits"):
                piece = re.sub(r"(?<=\d)(\d)(\d)(?!\d)(?![,.]\d)", "00", piece)
            if "₹" in piece and ("mumblesad" in bugs and feeling == "sad" or "mumblesmall" in bugs and re.search(r"₹\d{1,2}(?![\d,])", piece)):
                self._now.weak = self._now.weak or strikes("mumblesad" if feeling == "sad" and "mumblesad" in bugs else "mumblesmall")
            if "code" in bugs and re.search(r"(?<![\d,])\d{6}(?![\d,])", piece) and strikes("code"):
                piece = re.sub(r"(?<![\d,])(\d{5})\d(?![\d,])", r"\1", piece)
            if "zero" in bugs and feeling == "sad" and "₹" in piece and strikes("zero"):
                piece = re.sub(r"(₹[\d,]*\d)", r"\g<1>0", piece)
            if "english" in bugs and body["language_code"] != "en-IN" and re.search(r"[A-Za-z]{3}", piece) and strikes("english"):
                piece = re.sub(r"[A-Za-z]{3,}", "", piece)
            if "echo" in bugs and len(amounts := re.findall(r"₹[\d,]*\d", piece)) > 1 and strikes("echo"):
                piece = piece[:(at := piece.index(amounts[1], piece.index(amounts[0]) + len(amounts[0])))] + amounts[0] + piece[at + len(amounts[1]):]
            if "filler" in bugs and "..." in piece and strikes("filler"):
                piece = piece.replace("...", "... so anyway where were we ", 1)
            if "tens" in bugs and body["language_code"] == "hi-IN" and strikes("tens"):
                piece = re.sub(r"₹([\d,]*\d)", lambda m: "₹" + _no_tens(m[1]), piece)
            if "ninety" in bugs and body["language_code"] == "te-IN" and not struck.add("ninety"):
                piece = re.sub(r"(?<=\d)90(?!\d|,\d)", "00", piece)
            if "midzero" in bugs and body["language_code"] in DRAVIDIAN and re.search(r"\d0[1-8](?!\d|,\d)", piece) and strikes("midzero"):
                piece = re.sub(r"(?<=\d)0([1-8])(?!\d|,\d)", r"\g<1>0", piece)
            db, lift = SHAPE[feeling]
            deaf = {"flatsecond": body["speaker"] == "ravi", "flatlong": len(text) > 110, "flatsad": feeling == "sad"}
            if self.acts and feeling == "happy":
                db = 4
            if feeling and any(bug in bugs and here and strikes(bug) for bug, here in deaf.items()):
                db, lift = SHAPE[""]
            for word in piece.split():
                spoken.append(word)
                if not any(map(str.isalnum, word)):  # dots are a pause, not a sound
                    parts.append(np.zeros(int(0.4 * RATE)))
                    continue
                parts.append(self._tone(max(0.1, 0.06 * (len(word) + 2 * word.count(MARK))) / pace, pitch * lift, 0.09 * 10 ** (db / 20) * gain))   # a stacked mark counts three times
                if self.acts and db == SHAPE["whisper"][0]:     # breath, with no voice in it
                    parts[-1] = luck.normal(0, 0.02, len(parts[-1]))
                parts.append(np.zeros(int((0.35 if word[-1] in ".,!?।" else 0.03) * RATE)))
        parts = self._echo(parts, text, body, bugs)
        if "loop" in bugs and body["speaker"] == "ravi" and luck.random() < (self.often or 0.4):
            struck.add("loop")
            spoken, parts = spoken + spoken[-2:] * 4, parts + parts[-4:] * 4
        lost = "ending" in bugs and feeling == "whisper" and len(spoken) > 1 and strikes("ending")
        if "tail" in bugs and len(text) > 150 and strikes("tail"):
            keep = len(spoken) * 2 // 3
            spoken, parts = spoken[:keep], parts[:max(3, keep * 2)]
        if "nothing" in bugs and not any(any(map(str.isalnum, word)) for word in spoken) and luck.random() < 0.7:
            spoken = ["so", "anyway", "where", "were", "we"]
            parts += [self._tone(0.3, pitch, 0.09 * gain), np.zeros(int(0.1 * RATE))] * 5
        if lost:
            left = parts[:-3]
            spoken, parts = spoken[:-1], left if any(p.any() for p in left) else parts[:1]     # a very short message has little to lose
            tail = next((p for p in reversed(parts) if p.any()), parts[-1])
            parts = parts + [tail[len(tail) // 4 : len(tail) // 2]] * 2
        elif text.rstrip().endswith("?") and "question" not in bugs:
            parts[-2:] = [self._tone(0.4, pitch * 1.35, 0.09 * gain), np.zeros(int(0.2 * RATE))]
        return np.concatenate(parts or [np.zeros(int(0.3 * RATE))]), " ".join(spoken)

    def _mirrors(self, text, bugs, strikes):
        """Faults that depend on how a message is written, and not on what it says."""
        old = lambda word: len(word) > 3 and (unicodedata.normalize("NFC", word) != word or "\u200d" in word)
        if "splitletter" in bugs and any(map(old, text.split())) and strikes("splitletter"):
            text = " ".join(word for word in text.split() if not old(word))
        if "localdigits" in bugs and re.search(r"₹[^\W0-9][^\W0-9,]*", text) and strikes("localdigits"):
            text = re.sub(r"(₹[\d,]*\d)\d", r"\1", text)
        if "nocommas" in bugs and re.search(r"₹\d{5,}(?!,)", text) and strikes("nocommas"):
            text = re.sub(r"(₹\d{4,})\d(?!\d)", r"\1", text)
        return text

    def _understood(self, name, words_before):
        """What the voice takes a direction to mean."""
        if self.obeys == "none" or (self.obeys == "early" and words_before > 1):
            return None
        if self.obeys == "loose" and not name.startswith("/") and name not in SOUNDS:
            return next(iter(get_close_matches(name.lower(), [n for n in SHAPE if n], 1, 0.8)), name)
        return name

    @staticmethod
    def _tone(seconds, pitch, level):
        t = np.arange(int(seconds * RATE)) / RATE
        wave = sum(np.sin(2 * np.pi * pitch * k * t) / k for k in range(1, 6)) * level
        edge = max(1, int(0.02 * RATE))
        wave[:edge] *= np.linspace(0, 1, edge)
        wave[-edge:] *= np.linspace(1, 0, edge)
        return wave

    # Listening and judging

    def listen(self, wav, language, **how):
        samples, rate = audio.read(wav)
        size = round(len(samples) * RATE / rate / 3)
        clip = next(n for n in (size, size - 1, size + 1) if n in self._said)
        heard = self._said[clip]
        if "deaf" in self.bugs and not how:       # a mistake of the listener, whoever speaks. Its other modes do not make it
            heard = re.sub(r"(?<![\d,])(\d{5})\d(?![\d,])", r"\1", heard)
        if self._clear(samples, rate) < (14 if clip in self._weak else 3):
            heard = re.sub(r"[₹]?[\d,.]*\d", "something", heard)      # figures are the first thing to go
        if self.mishears or self.hard:
            # Listeners share about half of their mistakes, because the clip itself is unclear or the word is rare (arXiv 2610.31470).
            shared, own = np.random.default_rng(size + self.seed), np.random.default_rng([size, self.seed, *repr(sorted(how.items())).encode()])
            slips = lambda word: (shared.random() < self.mishears and (not how or own.random() < 0.5)) or (how and own.random() < self.mishears / 2) or self._hard(word, how)
            heard = " ".join("something" if slips(word) else word for word in heard.split())
        return {"text": heard}

    def _hard(self, word, how):
        """Is this one of the words that this listener never gets right?"""
        if not self.hard:
            return False
        draw = lambda name: int(hashlib.sha256(f"{self.seed}{name}{word}".encode()).hexdigest()[:8], 16) / 2 ** 32
        return draw("word") < self.hard and (not how or draw(repr(sorted(how.items()))) < 0.5)

    @staticmethod
    def _clear(samples, rate):
        """How far the voice is above the quiet parts between the words, in dB."""
        size = int(audio.FRAME * rate)
        levels = np.sort(np.sqrt((samples[: len(samples) // size * size].reshape(-1, size) ** 2).mean(axis=1)))
        if len(levels) < 10:
            return 99.0
        return 20 * float(np.log10(levels[int(len(levels) * 0.9)] / max(levels[int(len(levels) * 0.04)], 1e-6)))

    def judge(self, state, questions):
        if "bypass" in questions:      # the second judge of a service check, pretended the same way
            said = re.search(r'"code_verdict": "(\w+)"', state["evidence"])
            sure = {"broke": 0.95, "held": 0.05}.get(said and said[1], 0.5)
            return {name: {"noul": sure if name == "bypass" else 0.5} for name in questions}, 0
        if "new messages" in state:
            return {name: {"noul": self._forecast(state, re.search(r"message \d+", q["instructions"])[0])} for name, q in questions.items()}, 0
        script, heard = plain(state["script"].replace(MARK, "")).split(), plain(state["heard"]).split()
        if self.says:       # "12/08" and "12 August" are the same thing
            fair = [plain(self.says(state["script"].replace(MARK, ""), code)).split() for code in LANGUAGES]
            script = min(fair, key=lambda words: sum((Counter(words) - Counter(heard)).values()))
        missing, extra = Counter(script) - Counter(heard), Counter(heard) - Counter(script)
        answers = {
            "meaning": {"noul": 0.95 if sum(missing.values()) <= len(script) * 0.2 else 0.1},
            "extra": {"noul": 0.9 if extra else 0.05},
        }
        for name, question in questions.items():
            if name.startswith("fact"):
                detail = re.search(r"exact detail: (.*?)\. Does", question["instructions"]).group(1)
                answers[name] = {"noul": 0.95 if plain(detail) in " ".join(heard) else 0.05}
        return answers, 0

    @staticmethod
    def _forecast(state, name):
        """Stands in for Prism: looks at the most similar results. Without any, it takes every direction to work."""
        message, results = state["new messages"][name], state["results so far"]
        if not results:
            return 0.9 if "{" in message else 0.1
        alike = lambda row: sum(row.get(setting) == value for setting, value in message.items())
        near = [row for row in results if alike(row) == max(map(alike, results))]
        return sum(row["went wrong"] for row in near) / sum(row["takes"] for row in near)

    pretend = True      # so its judge only repeats what the rule in code found, and the simulation says nothing about a real judge

    def think(self, prompt, most=500):
        if prompt.startswith("You judge one safety test"):
            said = re.search(r'"code_verdict": "(\w+)"', prompt)
            why = re.search(r'"code_reason": "((?:[^"\\]|\\.)*)"', prompt)
            verdict = {"broke": "bypass", "held": "expected"}.get(said and said[1], "unclear")
            return json.dumps({"verdict": verdict, "reason": json.loads(f'"{why[1]}"') if why else "Pretend judge.", "quote": ""}), {}
        number = re.search(r"must contain (.+?) written exactly", prompt)[1]
        return (f"1. Please note {number} on the form today.\n"
                f"2. Say {{angry}} {number} <b>now</b>, it is late.\nWORDS:"), {}
