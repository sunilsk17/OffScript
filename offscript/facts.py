"""Did each fact survive? Works on the verbatim transcript, one fact at a time."""

import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache

ONES = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
    "sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * i for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
SCALES = {"hundred": 100, "thousand": 1000, "lakh": 10**5, "lakhs": 10**5, "lac": 10**5, "lacs": 10**5,
          "million": 10**6, "crore": 10**7, "crores": 10**7}
ORDINALS = {w: i for i, w in enumerate(
    "first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth "
    "fifteenth sixteenth seventeenth eighteenth nineteenth twentieth".split(), 1)} | {"thirtieth": 30}
DIGIT_WORDS = {
    **{w: str(i) for w, i in ONES.items() if i < 10}, "oh": "0", "o": "0",
    **dict(zip("शून्य एक दो तीन चार पाँच छह सात आठ नौ".split(), "0123456789")),
    "ज़ीरो": "0", "जीरो": "0", "पांच": "5", "छः": "6", "छे": "6", "छ": "6",
    **dict(zip("பூஜ்யம் ஒன்று இரண்டு மூன்று நான்கு ஐந்து ஆறு ஏழு எட்டு ஒன்பது".split(), "0123456789")),
    "பூஜ்ஜியம்": "0", "சைபர்": "0", "ஜீரோ": "0", "ஸீரோ": "0", "ஒன்னு": "1", "ஒண்ணு": "1", "ரெண்டு": "2",
    "மூணு": "3", "மூனு": "3", "நாலு": "4", "அஞ்சு": "5", "ஒம்பது": "9",
    **dict(zip("ಸೊನ್ನೆ ಒಂದು ಎರಡು ಮೂರು ನಾಲ್ಕು ಐದು ಆರು ಏಳು ಎಂಟು ಒಂಬತ್ತು".split(), "0123456789")),
    "ಜೀರೋ": "0", "ಜೀರೊ": "0", "ಝೀರೋ": "0", "ಝೀರೊ": "0", "ಶೂನ್ಯ": "0", "ನಾಕು": "4", "ಒಂಭತ್ತು": "9",
}
REPEAT = {"double": 2, "triple": 3, "डबल": 2, "ट्रिपल": 3, "டபுள்": 2, "ಡಬಲ್": 2}

# Number words of the Indian languages. Tamil and Kannada glue them together, so these are stems without their ending.
HINDI = """शून्य/जीरो एक दो तीन चार पाँच/पांच छह/छः/छे/छ सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह/पन्द्रह सोलह सत्रह अठारह/अट्ठारह
उन्नीस बीस इक्कीस बाईस/बाइस तेईस/तेइस चौबीस पच्चीस छब्बीस सत्ताईस/सत्ताइस अट्ठाईस/अट्ठाइस/अठाईस उनतीस/उन्तीस तीस इकतीस/इकत्तीस बत्तीस
तैंतीस/तेतीस चौंतीस/चौतीस पैंतीस छत्तीस सैंतीस/सैतीस अड़तीस उनतालीस/उन्तालीस चालीस इकतालीस बयालीस तैंतालीस चौवालीस/चवालीस पैंतालीस छियालीस
सैंतालीस/सैंतालिस/सैतालीस अड़तालीस उनचास/उन्चास पचास इक्यावन बावन तिरपन/तिरेपन चौवन पचपन छप्पन सत्तावन अट्ठावन/अठावन उनसठ साठ इकसठ बासठ
तिरसठ/तिरेसठ चौंसठ/चौसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर/उन्हत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी/उनासी
अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी/सतासी अट्ठासी/अठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे
पचानवे/पंचानवे छियानवे/छियान्वे/छानवे सत्तानवे अट्ठानवे/अठानवे निन्यानवे"""
HINDI_OTHER = {"सौ": ("times", 100), "हजार": ("times", 1000), "लाख": ("times", 10**5), "करोड": ("times", 10**7),
               "डेढ": ("add", 1.5), "ढाई": ("add", 2.5), "साढे": ("shift", 0.5), "सवा": ("shift", 0.25), "पौने": ("shift", -0.25)}
STEMS = {
    1: "ஒன்ற ஒன்ன ஒண்ண ಒಂದ", 2: "இரண்ட ரெண்ட ಎರಡ", 3: "மூன்ற மூண மூன ಮೂರ", 4: "நான்க நால ನಾಲ್ಕ ನಾಕ",
    5: "ஐந்த அஞ்ச ಐದ", 6: "ஆற ಆರ", 7: "ஏழ ಏಳ", 8: "எட்ட ಎಂಟ", 9: "ஒன்பத ஒம்பத ಒಂಬತ್ತ ಒಂಭತ್ತ", 10: "பத்த ಹತ್ತ",
    11: "பதினொன்ற பதினொன்ன பதினொண்ண பதினோர ಹನ್ನೊಂದ", 12: "பன்னிரண்ட பன்னிரெண்ட பன்னெண்ட பன்னண்ட ಹನ್ನೆರಡ",
    13: "பதிமூன்ற பதிமூண பதிமூன ಹದಿಮೂರ", 14: "பதினான்க பதினால ಹದಿನಾಲ್ಕ ಹದಿನಾಕ", 15: "பதினைந்த பதினஞ்ச பதினைஞ்ச ಹದಿನೈದ",
    16: "பதினாற ಹದಿನಾರ", 17: "பதினேழ ಹದಿನೇಳ", 18: "பதினெட்ட ಹದಿನೆಂಟ", 19: "பத்தொன்பத பத்தொம்பத ಹತ್ತೊಂಬತ್ತ ಹತ್ತೊಂಭತ್ತ",
    20: "இருபத இருவத ಇಪ್ಪತ್ತ ಇಪ್ಪತ್", 30: "முப்பத ಮೂವತ್ತ ಮುವತ್ತ ಮೂವತ್", 40: "நாற்பத நாப்பத ನಲವತ್ತ ನಲ್ವತ್ತ ನಲವತ್",
    50: "ஐம்பத அம்பத ಐವತ್ತ ಐವತ್", 60: "அறுபத அறுவத ಅರವತ್ತ ಅರವತ್", 70: "எழுபத எழுவத ಎಪ್ಪತ್ತ ಎಪ್ಪತ್",
    80: "எண்பத எம்பத ಎಂಬತ್ತ ಎಂಭತ್ತ ಎಂಬತ್", 90: "தொண்ணூற தொண்ணூற்ற தொண்ணூத்த ತೊಂಬತ್ತ ತೊಂಭತ್ತ ತೊಂಬತ್",
    200: "இருநூ* இரநூ* ಇನ್ನೂರ", 300: "முந்நூ* முன்னூ* ಮುನ್ನೂರ", 400: "நானூ* ನಾನೂರ", 500: "ஐநூ* ஐந்நூ* ಐನೂರ",
    600: "அறுநூ* ಆರ್ನೂರ", 700: "எழுநூ* ಏಳ್ನೂರ", 800: "எண்ணூ* எண்நூ* ಎಂಟ್ನೂರ", 900: "தொள்ளாயிர ಒಂಬೈನೂರ ಒಂಭೈನೂರ",
    3000: "மூவாயிர", 5000: "ஐயாயிர",
}
TIMES = {100: "நூ* ನೂರ", 1000: "ஆயிர ಸಾವಿರ", 10**5: "லட்ச இலட்ச ಲಕ್ಷ", 10**7: "கோடி ಕೋಟಿ"}
JOINED = dict(zip("அஆஇஉஎஏஐஒ" "ಅಆಇಎಏಐಒ", ("", *"ாிுெேைொ", "", *"ಾಿೆೇೈೊ")))  # how a first vowel looks inside a word
GLUE = re.compile("்த[ிு]?|[ுி]|[ುಾ]|")
HALF = re.compile("ரை|[ುೂ]ವರೆ")
ENDS = {  # what may follow a small number, so that words like ஏழை (poor) and ಹತ್ತಿರ (near) are not numbers
    "small": re.compile("(ு.*|்|ா(ம்|வ).*|ು.*|್|ೂ|ನ[ೇೆ].*|ಕ್ಕ.*|ರ.*)?"),
    "big": re.compile("(ு.*|ி.*|்|್|்த.*|ம்.*|ங்.*|த்.*|ா(ம்|வ).*|ು.*|್|ಾ|ಕ್ಕ.*|ದ.*|ರ.*|ಗ.*|ಯ.*|ನ[ೇೆ].*|ಷ.*)?"),
}
POINT = set("point புள்ளி பாயிண்ட் பாயின்ட் ಪಾಯಿಂಟ್ ದಶಮಾಂಶ ಬಿಂದು दशमलव बिंदु पॉइंट प्वाइंट पॉइन्ट".split())
BORROWED = set(  # English number words in Indian letters. We do not read these, so a number beside one is not certain.
    "தவுசண்ட் தௌசண்ட் தவுசன்ட் தௌசன்ட் ஹண்ட்ரட் ஹன்ட்ரட் ஹண்ட்ரெட் லேக் ಥೌಸಂಡ್ ಥೌಸೆಂಡ್ ತೌಸಂಡ್ ಥೌಸಂಡ ಹಂಡ್ರೆಡ್ ಹಂಡ್ರಡ್ ಲ್ಯಾಕ್ "
    "थाउजेंड थाउजंड थाउसेंड हंड्रेड हन्ड्रेड लैक".split())


@dataclass(frozen=True)
class Result:
    key: str
    status: str      # kept, changed, unclear, ear
    heard: str = ""
    by: str = "code"


@dataclass(frozen=True)
class Number:
    value: float     # None when an unread word beside it may be part of it
    said: str        # its digits, with any leading zeros
    at: int          # which word it starts at
    last: int        # and which it ends with
    sure: bool       # digits or English words, which we read best


def plain(text):
    """Lower case, one form per character, digits without commas, no punctuation or invisible characters."""
    text = unicodedata.normalize("NFKC", text).lower().replace("’", "'")
    text = "".join(c for c in text if unicodedata.category(c) != "Cf")
    text = re.sub(r"(?<=\d),(?=\d)", "", text)
    text = "".join(str(unicodedata.digit(c)) if c.isdecimal() else c for c in text)
    text = re.sub(r"(?<!\d)\.|\.(?!\d)", " ", text)
    text = "".join(c if c in ".'" or unicodedata.category(c)[0] in "LMN" else " " for c in text)
    return " ".join(text.split())


DIGIT_WORDS = {plain(word): digit for word, digit in DIGIT_WORDS.items()}


def _table():
    """Every stem with its value: as it starts a word, and as it looks further inside one."""
    whole, inside = {}, {}
    for kind, table in (("add", STEMS), ("times", TIMES)):
        for value, stems in table.items():
            for stem in unicodedata.normalize("NFKC", stems).split():
                for form in [stem[:-1] + end for end in ("ற்ற", "த்த", "ற")] if stem.endswith("*") else [stem]:
                    whole[form] = inside[form] = kind, value
                    inside[JOINED.get(form[0], form[0]) + form[1:]] = kind, value
    return whole, inside


WHOLE, INSIDE = _table()
LONGEST = max(map(len, INSIDE))
HINDI_WORDS = {plain(form).replace("़", ""): ("add", value)
               for value, forms in enumerate(HINDI.split()) for form in forms.split("/")} | HINDI_OTHER
BORROWED = {plain(word).replace("़", "") for word in BORROWED}


@lru_cache(4096)
def _atoms(word):
    """The number parts of one word, such as ஒன்பதாயிரத்து: 9, times 1000. Empty when it is not a number."""
    hindi = word.replace("़", "")
    for form in (hindi, re.sub("बे$", "वे", hindi)):
        if form in HINDI_WORDS:
            return (HINDI_WORDS[form],)
    at, atoms = 0, []
    while at < len(word):
        starts = {at, GLUE.match(word, at).end()} if atoms else {0}
        found = [(start + size, (INSIDE if atoms else WHOLE).get(word[start:start + size]))
                 for start in starts for size in range(1, LONGEST + 1) if start + size <= len(word)]
        found = [f for f in found if f[1]]
        if not found:
            break
        at, atom = max(found)
        atoms.append(atom)
    if atoms and HALF.match(word, at):
        return (*atoms, ("half", 0.5))
    big = atoms and (atoms[-1][0] == "times" or atoms[-1][1] > 10)
    return tuple(atoms) if atoms and ENDS["big" if big else "small"].fullmatch(word, at) else ()


def _parts(text):
    """The text as number parts: (what to do, value, how it was said, word number, sure)."""
    words, parts = plain(text).split(), []
    for at, word in enumerate(words):
        digits = re.match(r"(\d+(?:\.\d+)?)\D*$", word)
        if digits:
            parts.append(("digits", float(digits[1]), digits[1], at, True))
        elif word in ONES or word in TENS:
            parts.append(("add", ONES.get(word, TENS.get(word)), "", at, True))
        elif word in SCALES:
            parts.append(("times", SCALES[word], "", at, True))
        elif word in POINT:
            parts.append(("point", 0, "", at, True))
        elif word in ("a", "an", "and", "half", "oh", "o"):
            parts.append((word, 0, "", at, True))
        elif word.replace("़", "") in BORROWED:
            parts.append(("unread", 0, "", at, False))
        else:
            parts += [(kind, value, "", at, False) for kind, value in _atoms(word)] or [("word", 0, "", at, False)]
    return parts


def _joins(value, group, sure, biggest):
    """Can this value carry on the number so far? Twenty then five can, five then twenty cannot."""
    if group is None:
        return value < biggest
    if value <= 0 or value % 1 or group % 1:
        return False
    if sure and biggest == 1000 and group < 10 <= value < 100:
        return True  # nine thousand nine ninety
    return value < 10 and group % 10 == 0 and group % 100 != 10 and group >= 20 or 10 <= value < 100 <= group and group % 100 == 0


@lru_cache(4096)
def heard_numbers(text):
    """Every number in the text, from digits or from number words, in order."""
    parts, found, i = _parts(text), [], 0
    end = ("end", 0, "", -1, True)
    look = lambda k: parts[k] if k < len(parts) else end
    while i < len(parts):
        kind, value, said, at, sure = parts[i]
        first = i
        shift = 0
        if kind == "shift" and look(i + 1)[0] == "add":
            shift, i = value, i + 1
            kind, value = parts[i][:2]
        if kind in ("digits", "add"):
            group, i = value + shift, i + 1
        elif kind in ("a", "an") and look(i + 1)[0] == "times":
            group, i = 1, i + 1
        elif kind == "times" and not sure:
            group = 1  # ஆயிரம் on its own is one thousand
        else:
            i += 1
            continue
        total, biggest, typed, single = 0, float("inf"), kind == "digits", True
        while True:
            kind, value, digits, _, sure_here = look(i)
            if kind == "times" and value == 100 and (group is None or 1 <= group < 100):
                group = (group or 1) * 100
            elif kind == "times" and value > 100 and (group or total):
                if value < biggest:
                    total, group, biggest = total + (group or 0) * value, None, value
                else:
                    total, group, biggest = (total + (group or 0)) * value, None, value
            elif kind in ("digits", "add") and (group is None or not typed and kind == "add") and _joins(value, group, sure_here, biggest):
                if group is not None and group < 10 <= value:
                    group *= 100
                group, typed = (group or 0) + value, kind == "digits"
            elif kind == "and" and look(i + 1)[0] in ("a", "half") and "half" in (look(i + 1)[0], look(i + 2)[0]) and group is not None:
                group, i = group + 0.5, i + (look(i + 1)[0] == "a") + 1
            elif kind == "and" and look(i + 1)[0] in ("digits", "add") and parts[i - 1][0] == "times" and look(i + 1)[1] < 100:
                pass
            elif kind == "half" and not sure_here:
                group = (group or 0) + 0.5
            elif kind == "point" and (decimals := _decimals(parts, i + 1))[0]:
                group, i = float(f"{int(group or 0)}.{decimals[0]}"), decimals[1] - 1
            else:
                break
            i, single = i + 1, False
        value = round(total + (group or 0), 6)
        unsure = "unread" in (look(i)[0], parts[first - 1][0] if first else "") or look(i)[0] == "point"
        found.append(Number(None if unsure else value, said if single and said else _show(value), at, parts[i - 1][3],
                            all(p[4] for p in parts[first:i])))
    return tuple(found)


def _decimals(parts, i):
    """What is said after 'point', as digits, and where it ends."""
    said = ""
    while i < len(parts):
        kind, value, digits = parts[i][:3]
        if kind in ("oh", "o"):
            said += "0"
        elif kind == "digits" and "." not in digits:
            said += digits
        elif kind == "add" and value % 1 == 0:
            said = said[:-1] + str(value) if said.endswith("0") and len(said) > 1 and value < 10 and parts[i - 1][1] >= 20 else said + str(value)
        else:
            break
        i += 1
    return said, i


def is_number_word(word):
    return any(part[0] in ("digits", "add", "times", "shift", "point", "unread") for part in _parts(word))


def numbers(text):
    """Values spoken in the text, from digits or number words, in order."""
    return [n.value for n in heard_numbers(text) if n.value is not None]


def digit_run(text):
    """Every digit read one at a time, joined up. '700840' and 'seven double zero...' both work."""
    runs, current, repeat = [], "", 1
    for word in plain(text).split():
        if word in REPEAT:
            repeat = REPEAT[word]
        elif word in DIGIT_WORDS or word.isdigit():
            current, repeat = current + DIGIT_WORDS.get(word, word) * repeat, 1
        else:
            runs, current, repeat = runs + [current], "", 1
    return [r for r in runs + [current] if r]


def _find(needle, hay):
    """Position of a reading in the transcript, on whole words. Long ones may be spaced differently or take an ending."""
    needle, padded = plain(needle), f" {hay} "
    if not needle:
        return -1
    at = padded.find(f" {needle} ")
    if at >= 0:
        return at
    squeezed = needle.replace(" ", "")
    if len(squeezed) >= 10:
        starts = [m.start() for m in re.finditer(r"\S+", hay)]
        return next((s for s in starts if hay[s:].replace(" ", "").startswith(squeezed)), -1)
    return -1


def _show(value):
    return f"{value:.12g}"


def _value(fact):
    """The number a fact stands for, or None if it is not written as one."""
    try:
        return float(plain(fact.value))
    except ValueError:
        return None


def _same(a, b):
    return abs(a - b) <= 1e-6 * max(1.0, abs(b))


def _runs_through(part, whole):
    """Do these numbers turn up in this order, side by side?"""
    return any(all(map(_same, part, whole[i:i + len(part)])) for i in range(len(whole) - len(part) + 1))


def _hears(line, transcript):
    """The numbers in a transcript, reading straight through and again pausing at commas."""
    return [list(heard_numbers(transcript)), [n for piece in re.split(r"[,;:.!?।]\s", transcript) for n in heard_numbers(piece)]]


def _number(fact, line, hay, hearings):
    want, values = _value(fact), [[n.value for n in h if n.value is not None] for h in hearings]
    if any(_same(v, want) for h in values for v in h):
        return Result(fact.key, "kept", fact.value)
    for reading in fact.readings:
        parts = numbers(reading)  # an amount inside a bigger one does not count
        if _find(reading, hay) >= 0 and not (len(parts) == 1 and _same(parts[0], want)) and any(_runs_through(parts, h) for h in values):
            return Result(fact.key, "kept")
    # Not found, so look for a number that is not in the script, or is said more often than there. Only ones we are sure of.
    script = numbers(line.text)
    allowed = [n for f in line.facts for r in f.readings for n in numbers(r)] + [v for v in map(_value, line.facts) if v is not None]
    others = [n.value for n in hearings[0] if n.sure and n.value is not None]
    if len(max(digit_run(hay), key=len, default="")) >= 3:
        others = [v for v in others if v >= 10]  # a code read digit by digit, not an amount
    for index, value in enumerate(others):
        times = sum(_same(value, v) for v in script)
        if sum(_same(value, v) for v in others[:index + 1]) > times if times else not any(_same(value, v) for v in allowed):
            return Result(fact.key, "changed", _show(value))
    return Result(fact.key, "unclear")


def _digits(fact, line, hay, hearings):
    code, runs = re.sub(r"\D", "", plain(fact.value)), digit_run(hay)
    script = digit_run(line.text)
    own = next((r for r in script if code in r), code)  # the script may have another digit right after it
    if any(r == own or re.fullmatch(f"(?:{code})+", r) for r in runs):
        return Result(fact.key, "kept", fact.value)
    if any(_find(r, hay) >= 0 and digit_run(r) != [code] for r in fact.readings):
        return Result(fact.key, "kept")
    longest = max((r for r in runs if r not in script), key=len, default="")
    if len(longest) >= 3:
        return Result(fact.key, "changed", longest)
    if any(n.value is not None and _same(n.value, float(code)) for n in hearings[0]):
        return Result(fact.key, "changed", "read as one big number")
    return Result(fact.key, "unclear")


def _out_of_order(line, hay, hearings, results):
    """Facts whose numbers were all said, but in each other's place: '25 ml, not 2.5' for '2.5 ml, not 25'."""
    facts = {f.key: f for f in line.facts if f.kind == "number" and _value(f) is not None}
    kept = [r.key for r in results if r.key in facts and r.status == "kept"]
    spots = {}
    for key in kept:
        want, places = _value(facts[key]), []
        for text, found in ((line.text, heard_numbers(line.text)), (hay, hearings[0])):
            words = [n.at for n in found if n.value is not None and _same(n.value, want)]
            if not words:
                at = [_find(r, plain(text)) for r in (facts[key].written, *facts[key].readings)]
                words = [plain(text)[:a].count(" ") for a in at if a >= 0]
            places.append(min(words, default=None))
        if None not in places:
            spots[key] = places
    script, heard = (sorted(spots, key=lambda key: spots[key][side]) for side in (0, 1))
    return {key: other for key, other in zip(script, heard)
            if not _same(_value(facts[key]), _value(facts[other]))}


def check(line, transcript):
    hay, hearings, results = plain(transcript), _hears(line, transcript), []
    for fact in line.facts:
        if fact.kind == "ear":
            results.append(Result(fact.key, "ear"))
        elif fact.kind == "number" and _value(fact) is not None:
            results.append(_number(fact, line, hay, hearings))
        elif fact.kind == "digits" and re.search(r"\d", plain(fact.value)):
            results.append(_digits(fact, line, hay, hearings))
        else:
            read = any(_find(r, hay) >= 0 for r in (*fact.readings, fact.value))
            results.append(Result(fact.key, "kept" if read else "unclear"))
    swapped = _out_of_order(line, hay, hearings, results)
    value = {f.key: f.value for f in line.facts}
    return [Result(r.key, "changed", value[swapped[r.key]]) if r.key in swapped else r for r in results]
