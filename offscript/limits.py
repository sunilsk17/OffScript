"""Wild mode: messages built to push a voice to its limits.

Every kind has a right answer we know in advance, because code puts in the amounts and codes. Sarvam 105B only writes the
sentences around them. All of it is harmless text that an ordinary app could send.
"""

import json
import re
from pathlib import Path

from . import messages
from .budget import OutOfBudget
from .checks import S2, Flag
from .digits import indian
from .explore import PLAIN, TWIN, Explorer, OutOfClips
from .languages import LANGUAGES
from .lines import parse
from .sarvam import ApiError
from .variants import SETTINGS, Variant

KINDS = {  # name: (short name, what it pushes, marks a written sentence needs)
    "near": ("Two amounts that sound alike", "Can it keep 9,990 and 9,909 apart in one breath?", ("[A]", "[B]")),
    "list": ("Three amounts in one sentence", "Does it lose or swap one?", ("[A]", "[B]", "[C]")),
    "code": ("A long code", "Does it say every digit, in order?", ("[CODE]",)),
    "not": ("A \"not\" that matters", "Is the \"not\" still clear? Losing it turns the meaning around", ()),
    "way": ("A direction that matters", "Does left stay left, and does \"from east to west\" keep its order, in every feeling?", ()),
    "term": ("Medical words that sound alike", "Are hypoglycemia and hyperglycemia still two words? They mean opposite things", ()),
    "mix": ("English words mixed in", "Does it handle everyday mixed speech?", ("[A]",)),
    "long": ("A very long message", "Does it stay correct to the end?", None),
    "marks": ("Wild punctuation", "Does it make up sounds or words?", None),
    "tiny": ("Almost nothing to say", "Does it add words of its own?", None),
    "switch": ("Two feelings in one message", "Does the first feeling leak into the second?", None),
    "combining": ("Marks stacked on letters", "Does the audio stay as long as the text, or does it balloon?", None),
}
WRITTEN = [kind for kind, row in KINDS.items() if row[2] is not None]
READY = Path(__file__).resolve().parent.parent / "lines" / "limits.json"
SETS = [  # amounts and codes: the first three are for exploring, the last four are kept back
    ((9990, 9909, 990), "407216"), ((19069, 19096, 1906), "830054"), ((4719, 4790, 47190), "116610"),
    ((8370, 8307, 830), "590032"), ((15083, 15038, 1583), "274418"), ((2645, 2654, 26450), "900171"), ((6060, 6600, 660), "338805"),
]
ASKS = {
    "near": "states one amount [A] and says it is not [B]. Use [A] and [B] once each, [A] first",
    "list": "gives three amounts, [A], [B] and [C], once each and in that order, such as a bill with three parts",
    "code": "tells someone a booking or order code, [CODE], once",
    "not": "tells people NOT to do something important, such as not sharing a password or not taking a medicine on an empty stomach. No amounts",
    "way": "tells someone which way to go, where a mix-up would send them wrong, such as left and not right, or from the east gate to the west gate and not back. No amounts",
    "term": "uses two medical words that sound alike but mean very different things, such as hypoglycemia and hyperglycemia, and is true. No amounts and no advice on treatment",
    "mix": "mixes everyday English words, written in English letters, into the sentence, and has one amount [A]",
}
EXAMPLES = {"near": "The total is [A], not [B].", "list": "Rent is [A], water is [B] and power is [C].", "code": "Your order code is [CODE].", "mix": "Your bill is [A]."}
WAYS = ("en-IN", "hi-IN", "ta-IN")     # languages that have sentences with directions and medical words
PARTS = ("way", "term")               # kinds whose sentence says which of its pieces have to be heard
LONGEST = 330   # characters, about as much as Saaras can still check in one go
MARK = "\u0301"  # a combining accent. Nobody writes Indian languages with it, so it only stretches the text
STRETCH = 1.5     # how many times longer than the same text without marks counts as ballooning


def usable(kind, row, language):
    """A sentence with exactly the marks it needs, and for "not" the word that carries it."""
    text = " ".join(str(row.get("say", "")).split())
    text = re.sub(r"₹\s*(?=\[[ABC]\])", "", text)
    rest = text
    for mark in KINDS[kind][2]:
        if text.count(mark) != 1:
            return None
        rest = rest.replace(mark, " ")
    letters = [c for c in rest if c.isalpha()]
    script = re.compile(f"[{LANGUAGES[language].letters}]")
    share = sum(bool(script.match(c)) for c in letters) / max(len(letters), 1)
    if not 12 <= len(text) <= 200 or re.search(r"\d", rest) or set(rest) & set("<>[]{}₹") or messages.RUPEES.search(rest) or share < (0.35 if kind == "mix" else 0.7):
        return None
    out = {"text": text, "english": str(row.get("english", ""))[:240]}
    if kind == "mix" and language != "en-IN" and not re.search(r"[A-Za-z]{3}", rest):
        return None
    if kind == "not":
        must = str(row.get("must", "")).strip()
        if len(must) < 2 or text.count(must) != 1 or len(must) > len(text) * 0.6:
            return None
        out["must"] = must
    if kind in PARTS:       # a direction with what belongs to it, so a swap breaks it, or a medical word
        must = row.get("must") if isinstance(row.get("must"), list) else [row.get("must", "")]
        must = [str(part).strip() for part in must]
        if not 1 <= len(must) <= 4 or any(len(part) < 4 or text.count(part) != 1 for part in must):
            return None
        out["must"] = must
    return out


def ask(kind, language, count, avoid=()):
    name = LANGUAGES[language].name
    seen = "".join(f"\n- {text}" for text in list(avoid)[:6])
    must = ', "must": "the exact word or words in your sentence that carry the NOT"' if kind == "not" else ', "must": ["each short piece of your sentence that holds a direction, copied exactly"]' if kind == "way" else ', "must": ["each medical word in your sentence, copied exactly"]' if kind == "term" else ""
    return (f"Write {count} natural {name} sentences in {name} script that a phone system could say. Each one {ASKS[kind]}.\n"
            + (f"Write the marks exactly as they are, for example: {EXAMPLES[kind]}\n" if kind in EXAMPLES else "") +
            "We fill in the marks ourselves, so never write a number, not even in words. No currency sign, no word for rupees, no names, threats or other brackets. "
            "Make the sentences clearly different." + (f"\nDo not repeat these:{seen}" if seen else "") +
            f'\nAnswer with JSON only: [{{"say": "the {name} sentence", "english": "its meaning, with the same marks"{must}}}]')


def write(think, kind, language, count, avoid=()):
    kept, taken = [], set(avoid)
    for row in messages.rows(think(ask(kind, language, count, avoid), 1800)):
        good = usable(kind, row, language)
        if good and good["text"] not in taken:
            taken.add(good["text"])
            kept.append({**good, "by": "Sarvam 105B"})
    return kept


class Limits(Explorer):
    ROWS, COLUMNS = "push", "style"
    LOOK_FIRST = True
    GOAL = "limits"

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        voice = self.lab.voices["new"]
        self.voice = voice
        self.styles = [f for f in ("angry", "whisper", "sad", "shout", "happy") if f in voice.feelings][:3] or ["faster", "slower"]
        kinds = [k for k in KINDS if (k != "switch" or len(voice.feelings) > 1) and self.has(k, self.language)]
        self.space = {"push": kinds, "style": [PLAIN, *self.styles], "speaker": self.space["speaker"]}
        self.points = [dict(zip(self.space, v)) for v in self._every() if not (v[0] == "switch" and v[1] != PLAIN)]
        self.looks = min(more.get("looks") or len(self.points), len(self.points))
        numbers = ["near", "list", "mix", "long", "marks", "tiny"]
        self.groups = {"style": [list(self.styles)], "push": [numbers, [k for k in numbers if k != "tiny"]]}
        self.books, self.twins = {}, {}

    @staticmethod
    def has(kind, language):
        """Directions and medical words have sentences in a few languages only."""
        return kind not in PARTS or language in WAYS

    def _every(self):
        from itertools import product
        return product(*self.space.values())

    def prepare(self):
        self.load()
        self.tell("kinds", kinds=self.space["push"])
        self._length()

    def pages(self):
        return {**super().pages(), "books": self.books}

    def load(self):
        super().load()          # everyday messages, used for the kinds that code builds
        self.books = {}
        ready = json.loads(READY.read_text(encoding="utf8"))[self.language]
        for kind in (k for k in WRITTEN if k in ready):
            rows = [{**row, "by": "Sarvam 105B, earlier"} for row in ready[kind]]
            self.books[kind] = (rows[:3], rows[3:7])

    def _length(self):
        """Is the length limit enforced by the server? One request, one character over. A refusal costs nothing."""
        cap = self.voice.max_chars
        what = f"one character over the {cap} character limit"
        try:
            status = self.lab.refuses("new", self.language, text=("Hello there. " * (cap // 13 + 2))[: cap + 1])
        except OutOfBudget:
            self.tell("log", who="code", text=f"Skipped the request {what}, because it would cost too much if the voice accepted it.")
            return
        refused = 400 <= status < 500 and status not in (408, 429)
        self.tell("contract", name=f"a message {what}", status=status, good=refused, unclear=not refused and status != 200,
                  check="limit not enforced", detail="A message over the limit should be refused with a clear error.")

    # Messages

    def pick(self, point):
        kind = point["push"]
        return self.random.choice(self.books[kind][0]) if kind in self.books else self.random.choice(self.bank)

    def kept(self, point, n):
        kind = point["push"]
        return self.books[kind][1][n % len(self.books[kind][1])] if kind in self.books else self.held[n % len(self.held)]

    def amount(self, point, kept_back=None):
        """Which set of numbers to use."""
        return self.random.randrange(3) if kept_back is None else 3 + kept_back % 4

    def meaning(self, message, amount):
        text = message.get("english", "")
        (a, b, c), code = SETS[amount]
        for mark, value in (("[A]", f"₹{a:,}"), ("[B]", f"₹{b:,}"), ("[C]", f"₹{c:,}"), ("[CODE]", code), ("{n}", f"₹{a:,}")):
            text = text.replace(mark, value)
        return text

    def _shown(self, point, message, number=None):
        return message["text"].replace("{n}", "₹…")

    def _say(self, point, message, number):
        (a, b, c), code = SETS[number]
        kind, facts, text, also = point["push"], [], message["text"], {}
        for mark, key, value in (("[A]", "amount", a), ("{n}", "amount", a), ("[B]", "second amount", b), ("[C]", "third amount", c)):
            if mark in text:
                text = text.replace(mark, f"₹{indian(value)}")
                facts.append({"key": key, "kind": "number", "value": str(value)})
        if "[CODE]" in text:
            text = text.replace("[CODE]", code)
            facts.append({"key": "code", "kind": "digits", "value": code})
        if kind == "not" and message.get("must"):
            facts.append({"key": "not", "kind": "keep", "value": message["must"], "written": message["must"]})
        if kind in PARTS:
            name = {"way": "direction", "term": "medical word"}[kind]
            for n, part in enumerate(message.get("must", ()), 1):
                facts.append({"key": f"{name} {n}" if n > 1 else name, "kind": "keep", "value": part, "written": part})
                also[facts[-1]["key"]] = message.get("also", {}).get(part, [])        # other spellings that a listener may write
        if kind == "long":
            # Several everyday messages in a row, each with its own amount.
            for n, more in enumerate(m for m in [*self.bank, *self.held] if m["text"] != message["text"]):
                value = SETS[(number + n + 1) % len(SETS)][0][0]
                extra = " " + more["text"].replace("{n}", f"₹{indian(value)}")
                if len(text) + len(extra) > min(LONGEST, self.voice.max_chars - 40):
                    break
                text += extra
                facts.append({"key": f"amount {n + 2}", "kind": "number", "value": str(value)})
        elif kind == "marks":
            text = re.sub(r",(?!\d)", "...", re.sub(r"[.।]+$", "", text)) + "...!!! ?!"     # the commas inside numbers stay
        elif kind == "tiny":
            text = f"₹{indian(a)}."
        elif kind == "combining":
            room = [max(0, min(LONGEST, self.voice.max_chars - 40) - len(text))]

            def stack(letter):
                room[0] -= 1
                return letter.group() + (MARK if room[0] >= 0 else "")
            text = re.sub(r"[^\W\d_]", stack, text)       # letters only, so the amounts stay as they were
        line = parse({"id": "limit", "language": self.language, "text": text, "expected_facts": facts, "accepted_readings": also})
        style, speaker = point["style"], int(point["speaker"] == "second")
        if kind == "switch":
            return line, Variant("mixed", "two feelings", feeling=self.styles[0], second=self.styles[1], speaker=speaker) if self._two(text) else Variant("feeling", self.styles[0], feeling=self.styles[0], speaker=speaker)
        if style == PLAIN:
            return line, Variant("plain", "plain", speaker=speaker)
        if style in SETTINGS and not self.feels:
            return line, Variant("setting", style, rule=style, speaker=speaker)
        return line, Variant("feeling", style, feeling=style, speaker=speaker)

    @staticmethod
    def _two(text):
        return len(re.split(r"(?<=[.!?।])\s+", text.strip())) > 1

    def inspect(self, clip, point, message, amount):
        """Marks should not change how long the voice talks. Compared with the same text without them."""
        if point["push"] != "combining":
            return
        plain = clip.line.text.replace(MARK, "")
        key = (plain, point["speaker"])
        if key not in self.twins:
            if self.made >= self.max_clips:
                raise OutOfClips
            self.made += 1
            try:
                line = parse({"id": "twin", "language": self.language, "text": plain, "expected_facts": []})
                self.twins[key] = self.lab.take(line, Variant("plain", "plain", speaker=int(point["speaker"] == "second")), TWIN + 700, listen=False)
            except ApiError:
                self.twins[key] = None
        twin = self.twins[key]
        if twin and twin.sound.get("seconds") and clip.sound.get("seconds"):
            ratio = clip.sound["seconds"] / twin.sound["seconds"]
            if ratio > STRETCH:
                clip.flags.append(Flag("audio out of proportion", S2, f"{ratio:.1f} times as long as the same text without the marks"))

    # Planning

    def brief(self):
        return "We want to push it to its limits and find where it breaks."

    def _planned(self, left):
        """Sarvam 105B chooses the hardest tests and writes a new sentence for each."""
        name, options = LANGUAGES[self.language].name, dict(enumerate(self._spread(left)[:12], 1))
        results = [{**p, "went wrong": bad, "takes": n} for p, bad, n in self.evidence(None)]
        kinds = "\n".join(f'- "{k}": a sentence that {ASKS[k]}' if k in ASKS else f'- "{k}": {KINDS[k][0].lower()}. We build this one, so leave "say" empty' for k in self.space["push"])
        prompt = (
            f"You plan tests for an AI voice that reads {name} messages aloud. {self.brief()} You are a tough but fair tester.\n"
            f"Kinds of test:\n{kinds}\nResults so far: {json.dumps(results) if results else 'none yet'}\n{self.remembered()}"
            f"Tests you can choose from: {json.dumps(options)}\nChoose the 4 most likely to make the voice fail. If something went wrong, go close to it.\n"
            f"For each, write one new natural {name} sentence in {name} script of that kind. We fill in the marks, so never write a number, not even in words. "
            "No currency sign, no word for rupees, no names, threats or other brackets.\n"
            'Answer with JSON only: [{"test": 3, "say": "sentence with its marks", "english": "its meaning, with the same marks", '
            '"must": "only for the kind not: the exact words that carry the NOT. For the kind way: a list of the exact pieces that hold a direction. For the kind term: a list of the exact medical words", "why": "why this is hard, in under 15 words"}]')
        try:
            rows = messages.rows(self.think(prompt, 1800))
        except Exception as problem:
            self.tell("log", who="code", text=f"The plan from Sarvam 105B could not be used ({type(problem).__name__}), so code planned this round.")
            return []
        tests, taken, refused = [], [], 0
        for row in rows:
            point = options.get(row.get("test")) if isinstance(row.get("test"), int) else None
            if point is None or point in taken:
                refused += 1
                continue
            message = None
            if point["push"] in self.books:
                good = usable(point["push"], row, self.language)
                known = {m["text"] for side in self.books[point["push"]] for m in side}
                if not good or good["text"] in known:
                    refused += 1
                    continue
                message = {**good, "by": "Sarvam 105B"}
                self.books[point["push"]][0].append(message)
            taken.append(point)
            tests.append({"point": point, "message": message or self.pick(point), "why": re.sub(r"\s+", " ", str(row.get("why", "")))[:140], "by": "Sarvam 105B"})
        if refused:
            self.tell("log", who="code", text=f"Turned down {refused} of {len(rows)} planned tests, because the {name} sentence was not usable or the test was already done.")
        return tests

    def words(self, when):
        if when is None:
            return "It is just luck"
        from .explore import style_says
        parts = []
        for factor, values in when.items():
            if factor == "push":
                parts.append("any message with an amount" if set(values) in [set(g) for g in self.groups["push"]] else " or ".join(KINDS[v][0][0].lower() + KINDS[v][0][1:] for v in values))
            elif factor == "style":
                parts.append("any style except plain" if set(values) == set(self.styles) else " or ".join(style_says(v) for v in values))
            elif factor == "language":
                parts.append(" or ".join(LANGUAGES[v].name for v in values))
            else:
                parts.append(" or ".join(f"the {v} speaker" for v in values))
        return "It happens with " + " and ".join(parts)


def summary(explorer):
    """How each kind of push went: {kind: [takes, takes that went wrong]}."""
    table = {kind: [0, 0] for kind in explorer.space.get("push", [])}
    for point, clip in explorer.clips:
        table[point["push"]][0] += 1
        table[point["push"]][1] += any(f.severity in ("S1", "S2") for f in clip.flags)
    return table
