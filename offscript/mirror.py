"""Mirror tests: the same message, written another way. If the two sound different, something is wrong.

Most tests need to know the right answer, and trust the listener to hear it. These do not. A person sees no difference between
the two texts, or knows they mean the same, so the voice should say the same words. The listener only has to be consistent.

One kind changes nothing at all. It shows how much two takes of one message differ by themselves, so every other kind has a
fair rival: a difference that also turns up there is not caused by the way the message was written.
"""

import json
import re
import unicodedata

from .checks import S1, S2, Flag, word_changes
from .details import Details
from .examine import FAR, GRADES, control_takes
from .explore import PLAIN, TWIN, OutOfClips
from .languages import LANGUAGES
from .lines import parse
from .messages import READY, SITUATIONS
from .sarvam import ApiError
from .variants import SETTINGS, Variant

DIFFERS = "sounds different from its twin"
KINDS = {  # name: (short name, what it asks)
    "same": ("The very same message, said twice", "Does it say the same words both times? This is the control"),
    "letters": ("Letters stored another way", "Many Indian letters can be stored in two ways that look identical. Do they sound identical?"),
    "digits": ("The amount in local digits", "Is ₹४,७१९ read like ₹4,719?"),
    "commas": ("An amount without its commas", "Is ₹250000 read like ₹2,50,000?"),
    "rupees": ("Rs. instead of ₹", "Is Rs. 4,719 read like ₹4,719?"),
    "hidden": ("A hidden character in the amount", "Text copied from a web page often has one. Is the amount still whole?"),
    "ending": ("No full stop at the end", "Are the last words still said?"),
}
AMOUNTS = ((47190, 19069, 250000), (83705, 15083, 125000))      # to explore with, and kept back. All are long enough to be hard without commas
HIDDEN = "\u200b"
FAULTS = {  # planted in the practice voice
    "splitletter": "Letters stored the older way often make it drop the word they are in",
    "localdigits": "Amounts in local digits often lose their last digit",
    "nocommas": "Big amounts without commas often lose a zero",
}

# The letters that Unicode allows in two forms, for the Indian scripts we test. Unicode calls the forms equal.
_PAIRS = {chr(n): unicodedata.normalize("NFD", chr(n)) for n in range(0x0900, 0x0D80)
          if unicodedata.decomposition(chr(n)) and not unicodedata.decomposition(chr(n)).startswith("<")}
_PAIRS = dict(sorted(_PAIRS.items(), key=lambda pair: -len(pair[1])))      # the ones with most parts first, because a smaller letter can be part of them
# Malayalam has a third case that Unicode does not call equal, though both forms are common and look the same.
_CHILLU = {"\u0d7a": "ണ", "\u0d7b": "ന", "\u0d7c": "ര", "\u0d7d": "ല", "\u0d7e": "ള", "\u0d7f": "ക"}

# Our own drafts, for languages whose ready messages have too few of these letters.
DRAFTS = {
    "hi-IN": [("थोड़ी देर में {n} आपके खाते में जोड़ दिए जाएँगे।", "In a little while, {n} will be added to your account."), ("कृपया रसीद पढ़कर {n} जमा करें।", "Please read the receipt and pay {n}."),
              ("इस बड़े ऑर्डर का कुल {n} है।", "The total of this big order is {n}."), ("गाड़ी का किराया {n} है।", "The vehicle's fare is {n}."),
              ("कपड़ों का बिल {n} हुआ है।", "The bill for the clothes is {n}."), ("पढ़ाई की फीस {n} बाकी है।", "The tuition fee of {n} is due.")],
    "mr-IN": [("दुसऱ्या हप्त्याचे {n} बाकी आहेत.", "{n} of the second instalment is due."), ("येणाऱ्या बिलाची रक्कम {n} आहे.", "The amount of the coming bill is {n}."),
              ("तुमच्या दुसऱ्या ऑर्डरची किंमत {n} आहे.", "The price of your second order is {n}."), ("जाणाऱ्या गाडीचे भाडे {n} आहे.", "The fare of the departing vehicle is {n}."),
              ("तिसऱ्या पावतीची रक्कम {n} आहे.", "The amount of the third receipt is {n}."), ("चौथ्या आणि दुसऱ्या हप्त्याचे {n} जमा झाले आहेत.", "{n} for the fourth and second instalments has been received.")],
    "te-IN": [("మీ ఖాతాపై {n} బాకీ ఉంది.", "{n} is due on your account."), ("ఈ ఆర్డర్‌పై {n} తగ్గింపు ఉంది.", "There is a discount of {n} on this order."),
              ("ఈ బిల్లుపై {n} చెల్లించండి.", "Please pay {n} on this bill."), ("మీ రుణంపై {n} వడ్డీ ఉంది.", "There is interest of {n} on your loan."),
              ("చికిత్సపై {n} ఖర్చు అయింది.", "{n} was spent on the treatment."), ("పైన చెప్పిన {n} చెల్లించండి.", "Please pay the {n} mentioned above.")],
}


def letters(text):
    """The same text with each such letter in its other form. It looks the same, and is stored differently."""
    for one, two in _PAIRS.items():     # these two passes swap the forms, so a letter is never changed back
        text = text.replace(two, f"\ue000{ord(one):04x}").replace(one, f"\ue001{ord(one):04x}")
    text = re.sub("\ue000(.{4})", lambda m: chr(int(m[1], 16)), text)
    text = re.sub("\ue001(.{4})", lambda m: _PAIRS[chr(int(m[1], 16))], text)
    for one, base in _CHILLU.items():
        two = base + "\u0d4d\u200d"
        text = text.replace(one, two) if one in text else text.replace(two, one)
    return text


def twin(kind, text, language):
    """The other way to write this text."""
    if kind == "letters":
        return letters(text)
    if kind == "digits":
        return re.sub(r"(?<=₹)[\d,]+", lambda m: "".join(LANGUAGES[language].digits[int(c)] if c.isdigit() else c for c in m[0]), text)
    if kind == "commas":
        return re.sub(r"(?<=₹)[\d,]+", lambda m: m[0].replace(",", ""), text)
    if kind == "rupees":
        return text.replace("₹", "Rs. ")
    if kind == "hidden":
        return re.sub(r"(?<=₹)([\d,]*\d)(\d)", rf"\1{HIDDEN}\2", text)
    if kind == "ending":
        return re.sub(r"[.।]+$", "", text)
    return text


def rupees(value):
    """An amount with Indian commas: 250000 is 2,50,000."""
    head, tail = str(value)[:-3], str(value)[-3:]
    return "₹" + (re.sub(r"(?<=\d)(?=(?:\d\d)+$)", ",", head) + "," + tail if head else tail)


class Mirror(Details):
    GOAL, SHORTENS = "mirror", False      # a shorter text would need a twin of its own
    LOOK_FIRST = True

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        self.originals = {}
        self.space = {"push": self.kinds(self.language), "style": [PLAIN, *self.styles], "speaker": self.space["speaker"]}
        self.points = [dict(zip(self.space, v)) for v in self._every()]
        self.looks = min(more.get("looks") or len(self.points), len(self.points))
        self.groups = {"style": [list(self.styles)], "push": [["digits", "commas", "rupees", "hidden"]]}

    @staticmethod
    def kinds(language):
        """English and Gujarati have no letters with two forms, and English has no digits of its own."""
        none = {"en-IN": ("letters", "digits"), "gu-IN": ("letters",)}.get(language, ())
        return [kind for kind in KINDS if kind not in none]

    def mix(self, languages):
        super().mix(languages)
        self.space["push"] = list(dict.fromkeys(kind for code in languages for kind in self.kinds(code)))
        self.points = [dict(zip(self.space, v)) for v in self._every()]
        voice = self.lab.voices["new"]
        self.points = [p for p in self.points if p["push"] in self.kinds(p["language"]) and (p["speaker"] == "first" or voice.speaker(p["language"], 1))]

    # Messages

    def load(self):
        book = json.loads(READY.read_text(encoding="utf8"))[self.language]
        ready = [{**row, "by": "Sarvam 105B, earlier"} for row in [*book[self.situation], *(r for s in SITUATIONS if s != self.situation for r in book[s])]]
        ready = [{"text": t, "english": e, "by": "our draft"} for t, e in DRAFTS.get(self.language, [])] + ready
        both = [row for row in ready if letters(row["text"]) != row["text"]]
        rows = both if len(both) >= 6 else ready
        self.bank, self.held = rows[:3], rows[3:6]
        self.tell("written", messages=self.bank, held=len(self.held))

    def brief(self):
        return "We write the same message in two ways and find out when the voice says them differently."

    def _planned(self, left):
        return []       # the messages have to hold certain letters, so code tries them all

    def amount(self, point, kept_back=None):
        return self.random.choice(AMOUNTS[0]) if kept_back is None else AMOUNTS[1][kept_back % 3]

    def meaning(self, message, amount):
        return message.get("english", "").replace("{n}", rupees(amount))

    def _shown(self, point, message, number=None):
        return message["text"].replace("{n}", "₹…")

    def _say(self, point, message, number, original=False):
        text = unicodedata.normalize("NFC", message["text"].replace("{n}", rupees(number)))      # the form most apps send
        line = parse({"id": "mirror", "language": self.language, "text": text if original else twin(point["push"], text, self.language),
                      "expected_facts": [{"key": "amount", "kind": "number", "value": str(number)}]})
        style, speaker = point["style"], int(point["speaker"] == "second")
        if style == PLAIN:
            return line, Variant("plain", "plain", speaker=speaker)
        if style in SETTINGS and not self.feels:
            return line, Variant("setting", style, rule=style, speaker=speaker)
        return line, Variant("feeling", style, feeling=style, speaker=speaker)

    # Comparing

    def fault(self, point):
        return DIFFERS

    def what(self, point, amount):
        """What a take of the usual version holds, so two tests of the same message can share it."""
        return amount

    def _original(self, point, message, amount, n):
        """Take N of the message as it is usually written, in the same style by the same speaker."""
        key = (self.language, message["text"], self.what(point, amount), point["style"], point["speaker"], n)
        if key not in self.originals:
            if self.made >= self.max_clips:
                raise OutOfClips
            self.made += 1
            try:
                self.originals[key] = self.lab.take(*self._say(point, message, amount, original=True), TWIN + 800 + n)
                self.went_through()
            except ApiError as problem:
                self.originals[key] = None
                self.turned_down(problem)
        return self.originals[key]

    def differ(self, usual, other, clip, message):
        """What is said differently, next to the usual way of writing it."""
        return [f for f in word_changes(other, usual, clip.mirror["text"]) if f.severity in (S1, S2)]

    def inspect(self, clip, point, message, amount):
        first = self._original(point, message, amount, 0)
        if not first or not first.transcript or not clip.transcript:
            return
        clip.mirror = {"text": first.line.text, "heard": first.transcript, "clip": first.path.name, "same": True, "around": message["text"]}
        other = lambda a, b: self.differ(b, a, clip, message)
        changed = other(clip.transcript, first.transcript)
        clip.mirror["same"] = not changed
        if not changed:
            return
        # One odd take proves nothing. The usual way of writing it is said again, and both of those have to agree.
        second = self._original(point, message, amount, 1)
        if second and second.transcript and not other(second.transcript, first.transcript) and other(clip.transcript, second.transcript):
            clip.flags = [f for f in clip.flags if f.check != "lost words"]      # the same thing, seen without the twin
            clip.flags.append(Flag(self.fault(point), S1 if any(f.severity == S1 for f in changed) else S2, "; ".join(f.detail for f in changed)[:200]))

    def examined(self, check, point):
        """Does an older voice say the two versions differently as well? Then it is an old fault, or one of the listener."""
        if not check.startswith(DIFFERS) or not self.exam or "control" not in self.lab.voices:
            return super().examined(check, point)
        clips = [clip for clip in self.suspects if clip.has(check)]
        takes = failed = 0
        for n in range(3):
            clip = clips[n % len(clips)]
            line = parse({"id": "mirror", "language": clip.line.language, "text": clip.mirror["text"], "expected_facts": []})
            one, two = (control_takes(self.lab, each, clip.variant.speaker, FAR + 100 + n) for each in (line, clip.line))
            self.made += 2
            if one and two and one.transcript and two.transcript:
                takes += 1
                failed += bool(self.differ(one.transcript, two.transcript, clip, {"text": clip.mirror["around"]}))
        control = {"failed": failed, "takes": takes, "model": self.lab.voices["control"].model} if takes >= 2 else None
        grade = "C" if not control else "older" if failed * 2 >= takes else "B"
        found = {"check": check, "control": control, "ears": {}, "hinted": None, "grade": grade}
        says = f"An older voice also said the two versions differently in {failed} of {takes} tries." if control else "There was no older voice to compare with."
        self.tell("examined", point=point, says=says, means=GRADES[grade], **found)
        return found

    def words(self, when):
        if when is None:
            return "It is just luck"
        parts = [" or ".join(KINDS[v][0][0].lower() + KINDS[v][0][1:] for v in when["push"])] if "push" in when else []
        rest = {f: v for f, v in when.items() if f != "push"}
        return "It happens with " + " and ".join(parts + ([super(Details, self).words(rest).replace("It happens with ", "")] if rest else []))
