"""A practice voice with bugs planted on purpose. It shows whether the agent works, for free and offline.

It speaks in tones instead of words. The listener half simply remembers what each clip was meant to say.
"""

import hashlib
import re
from difflib import get_close_matches
import threading
from collections import Counter

import numpy as np

from . import audio
from .config import Voice
from .facts import plain
from .languages import LANGUAGES
from .sarvam import ApiError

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


def voices():
    return {
        "new": Voice("new", "practice-new", 400, feelings=FEELINGS, sounds=SOUNDS, speakers=SPEAKERS),
        "flash": Voice("flash", "practice-old", 400, speakers=SPEAKERS),
    }


class FakeSarvam:
    simulated = True

    def __init__(self, bugs=tuple(PLANTED), seed=0, mishears=0.0, obeys="exact", often=None, acts=False, says=None):
        """`often` sets how often the digits, ending and loop bugs strike, instead of 0.4 to 0.6.

        `obeys` is how it treats directions: exact, loose (also misspelt or in capitals), early (only near the start) or none."""
        self.bugs, self.seed, self.mishears, self.obeys = set(bugs), seed, mishears, obeys
        self.often = often
        self.acts, self.says = acts, says     # act each feeling out more fully, and how figures are read out
        self.calls = Counter()
        self._said, self._lock = {}, threading.Lock()
        self._now = threading.local()
        self.struck = {}    # request ID: the planted faults that struck it, so a finding can be checked against the truth

    # Speaking

    def speak(self, body, timeout=None):
        self._validate(body)
        with self._lock:
            key = repr(sorted(body.items()))
            self.calls[key] += 1
            luck = np.random.default_rng(int(hashlib.sha256(f"{self.seed}{key}{self.calls[key]}".encode()).hexdigest()[:12], 16))
        bugs = self.bugs if body["model"] == "practice-new" else set()
        samples, heard = self._perform(body, bugs, luck)
        with self._lock:
            while len(samples) // 3 in self._said:  # every clip gets its own length, so we know it again later
                samples = np.concatenate([samples, np.zeros(3)])
            self._said[len(samples) // 3] = heard
            number = len(self._said)
            self.struck[f"practice-{number}"] = self._now.struck
        return audio.write(samples[: len(samples) // 3 * 3], RATE), {"request_id": f"practice-{number}", "warnings": []}

    def _validate(self, body):
        text, known = body["text"], {name for names in SPEAKERS.values() for name in names}
        if not re.sub(r"\{.*?\}", "", text).strip():
            raise ApiError(400, "text is empty")
        if len(text) > 400:
            raise ApiError(400, "text is too long")
        if body["language_code"] not in SPEAKERS:
            raise ApiError(400, "unknown language")
        if body["speaker"] not in known and "contract" not in self.bugs:
            raise ApiError(400, "unknown speaker")

    def _perform(self, body, bugs, luck):
        struck = self._now.struck = set()
        strikes = lambda bug: luck.random() < (self.often or 0.6) and not struck.add(bug)
        text = body["text"]
        text = text if "invisible" in bugs else re.sub("[\u200b\u00ad]", "", text)
        text = re.sub("[\u200b\u00ad]", " ", text)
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
                name = self._understood(piece.strip("{}"), len(spoken))
                if name is None:    # ignored, so the voice carries on as it was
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
                parts.append(self._tone(max(0.1, 0.06 * len(word)) / pace, pitch * lift, 0.09 * 10 ** (db / 20) * gain))
                if self.acts and db == SHAPE["whisper"][0]:     # breath, with no voice in it
                    parts[-1] = luck.normal(0, 0.02, len(parts[-1]))
                parts.append(np.zeros(int((0.35 if word[-1] in ".,!?।" else 0.03) * RATE)))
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
        return np.concatenate(parts), " ".join(spoken)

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

    def listen(self, wav, language):
        samples, rate = audio.read(wav)
        size = round(len(samples) * RATE / rate / 3)
        heard = next(self._said[n] for n in (size, size - 1, size + 1) if n in self._said)
        if self.mishears:
            luck = np.random.default_rng(size + self.seed)
            heard = " ".join("something" if luck.random() < self.mishears else word for word in heard.split())
        return {"text": heard}

    def judge(self, state, questions):
        if "new messages" in state:
            return {name: {"noul": self._forecast(state, re.search(r"message \d+", q["instructions"])[0])} for name, q in questions.items()}, 0
        script, heard = plain(state["script"]).split(), plain(state["heard"]).split()
        if self.says:       # "12/08" and "12 August" are the same thing
            fair = [plain(self.says(state["script"], code)).split() for code in LANGUAGES]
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

    def think(self, prompt):
        number = re.search(r"must contain (.+?) written exactly", prompt)[1]
        return (f"1. Please note {number} on the form today.\n"
                f"2. Say {{angry}} {number} <b>now</b>, it is late.\nWORDS:"), {}
