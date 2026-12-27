"""Did each fact survive? Works on the verbatim transcript, one fact at a time."""

import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import product

from . import languages

ONES = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
    "sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * i for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
SCALES = {"hundred": 100, "thousand": 1000, "lakh": 10**5, "lakhs": 10**5, "lac": 10**5, "lacs": 10**5,
          "million": 10**6, "crore": 10**7, "crores": 10**7}
ORDINALS = {w: i for i, w in enumerate(
    "first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth "
    "fifteenth sixteenth seventeenth eighteenth nineteenth twentieth".split(), 1)} | {"thirtieth": 30}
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


def bare(word):
    """A word without the dots under its letters, which people and recognisers often leave out."""
    return re.sub("[\u093c\u09bc\u0a3c\u0abc\u0b3c]", "", word)


def _words(text):
    return [plain(word) for word in text.split()]


def _spellings(forms, swaps):
    """Every form of one number word, with each of the usual spelling changes made or not."""
    for form in forms.split("/"):
        for chosen in product((False, True), repeat=len(swaps)):
            word = form
            for (old, new), change in zip(swaps, chosen):
                word = word.replace(old, new) if change else word
            if word not in languages.NOT_NUMBERS:
                yield plain(word)


def _counted_table():
    """Hindi and its relatives: each word with what it does and its value, and a pattern for what may follow it."""
    words, ends = {}, {}
    for code, listed in languages.COUNTED.items():
        small_end, big_end = languages.COUNTED_ENDS[code]
        rows = [(forms, "whole", value, small_end) for value, forms in enumerate(listed.split())]
        for value, forms in languages.SCALES[code].items():
            kind = "shift" if isinstance(value, str) else "times" if value >= 100 else "whole"
            rows.append((forms.replace(" ", "/"), kind, float(value) if kind == "shift" else value, big_end if kind == "times" else ""))
        for forms, kind, value, end in rows:
            for word in map(bare, _spellings(forms, languages.SPELLINGS.get(code, []))):
                words.setdefault(word, (kind, value))
                ends.setdefault(word, set()).add(end)
    for word, (value, code) in languages.SHORT_FORMS.items():  # an ending is a must here
        words[word], ends[word] = ("whole", value), {languages.COUNTED_ENDS[code][0], "(?!)"}
    pattern = lambda word: "|".join(sorted(ends[word] - {""})) + ("" if "(?!)" in ends[word] else "|")
    return {word: (*what, re.compile(bare(unicodedata.normalize("NFKC", pattern(word))))) for word, what in words.items()}


DIGIT_WORDS = {w: str(i) for w, i in ONES.items() if i < 10} | {"oh": "0", "o": "0"}
for _at, _forms in enumerate(languages.DIGITS_SAID.split()):
    DIGIT_WORDS |= {spelling: str(_at % 10) for word in _forms.split("/") for spelling in (plain(word), bare(plain(word)))}
for _code, _listed in languages.COUNTED.items():
    for _value, _forms in enumerate(_listed.split()[:10]):
        for _word in _spellings(_forms, languages.SPELLINGS.get(_code, [])):
            DIGIT_WORDS |= {_word: str(_value), bare(_word): str(_value)}
DIGIT_WORDS |= dict.fromkeys(_words(languages.MORE_ZEROS), "0")
REPEAT = {"double": 2, "triple": 3} | dict.fromkeys(_words(languages.TWICE), 2) | dict.fromkeys(_words(languages.THRICE), 3)
POINT = {"point", *_words(languages.POINT)}
BORROWED = set(map(bare, _words(languages.BORROWED)))
COUNTED = _counted_table()
LONGEST_COUNTED = max(map(len, COUNTED))
NINE_OR_NOT, RUPEES = bare(plain(languages.NINE_OR_NOT)), plain(languages.RUPEES)
MONEY = tuple(_words(languages.MONEY))
ADDS = ("add", "whole")  # parts that add to a number. A whole one, such as उन्नीस, does not take a smaller one after it
NUMERIC = ("digits", *ADDS, "times")


def _inside(stem):
    """How a word that starts with a vowel looks when it is glued onto another: ஆயிர becomes ாயிர."""
    name = unicodedata.name(stem[0])
    try:
        return unicodedata.lookup(name.replace("LETTER", "VOWEL SIGN")) + stem[1:]
    except KeyError:
        return stem[1:] if name.endswith(" LETTER A") else stem


def _glued_table():
    """Every stem of the languages that glue words together: as it starts a word, and as it looks further inside one."""
    whole, inside = {}, {}
    for code, table in languages.GLUED.items():
        for value, stems in table.items():
            atoms = (("times", value),) if value in (100, 1000, 10**5, 10**7) else (
                (("add", value // 1000), ("times", 1000)) if value > 1000 else (("add", value),))
            for stem in unicodedata.normalize("NFKC", stems).split():
                for form in [stem[:-1] + end for end in ("ற்ற", "த்த", "ற")] if stem.endswith("*") else [stem]:
                    whole[form] = inside[form] = inside[_inside(form)] = code, atoms
    return whole, inside


WHOLE, INSIDE = _glued_table()
LONGEST = max(map(len, INSIDE))
HALF = re.compile(languages.HALF)
ENDS = {code: [re.compile(f"(?:{end})?") for end in ends] for code, ends in languages.GLUED_ENDS.items()}


def _counted(word):
    """The parts of one word of Hindi or a relative, such as দুশো: 2, times 100."""
    for size in range(min(len(word), LONGEST_COUNTED), 0, -1):
        kind, value, ends = COUNTED.get(word[:size], ("", 0, None))
        if kind and ends.fullmatch(word, size):
            return ((kind, value),)
        after = _counted(word[size:]) if kind in ("whole", "shift") else ()
        if after and (kind == "shift" or after[0][0] == "times"):
            return ((kind, value), *after)
    return ()


@lru_cache(4096)
def _atoms(word):
    """The number parts of one word, such as ஒன்பதாயிரத்து: 9, times 1000. Empty when it is not a number."""
    simple = bare(word).replace("'", "")
    if found := _counted(simple) or _counted(re.sub("बे$", "वे", simple)):
        return found
    if DIGIT_WORDS.get(word) == "0":
        return (("add", 0),)
    at, atoms, code = 0, [], None
    while at < len(word):
        starts = {at + len(glue) for glue in languages.GLUE if word.startswith(glue, at)} if atoms else {0}
        found = [(start + size, (INSIDE if atoms else WHOLE).get(word[start:start + size]))
                 for start in starts for size in range(1, LONGEST + 1) if start + size <= len(word)]
        found = [f for f in found if f[1]]
        if not found:
            break
        at, (code, parts) = max(found)
        atoms += parts
    if not atoms:
        return ()
    if HALF.match(word, at):
        return (*atoms, ("half", 0.5))
    big = atoms[-1][0] == "times" or atoms[-1][1] > 10
    return tuple(atoms) if ENDS[code][big].fullmatch(word, at) else ()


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
        elif bare(word) in BORROWED:
            parts.append(("unread", 0, "", at, False))
        elif bare(word) == NINE_OR_NOT and parts and parts[-1][0] in NUMERIC and not _goes_on(words[at + 1:at + 2]):
            parts.append(("word", 0, "", at, False))
        else:
            parts += [(kind, value, "", at, False) for kind, value in _atoms(word)] or [("word", 0, "", at, False)]
    return parts


def _goes_on(following):
    """Does the next word show that the one before it was a number? 'nine hundred' and 'nine taka' do."""
    return any(word == RUPEES or _atoms(word)[:1] and _atoms(word)[0][0] == "times" for word in following)


def _joins(value, group, sure, biggest, whole=False):
    """Can this value carry on the number so far? Twenty then five can, five then twenty cannot."""
    if group is None:
        return value < biggest
    if value <= 0 or value % 1 or group % 1:
        return False
    if whole:
        return value < 100 <= group and group % 100 == 0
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
        if kind == "shift" and look(i + 1)[0] in ADDS:
            shift, i = value, i + 1
            kind, value = parts[i][:2]
        if kind in ("digits", *ADDS):
            group, i = value + shift, i + 1
        elif kind in ("a", "an", "shift") and look(i + 1)[0] == "times":
            group, i = 1 + value, i + 1  # सवा लाख is one and a quarter lakh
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
            elif kind in ("digits", *ADDS) and (group is None or not typed and kind in ADDS) and _joins(value, group, sure_here, biggest, kind == "whole"):
                if group is not None and group < 10 <= value:
                    group *= 100
                group, typed = (group or 0) + value, kind == "digits"
            elif kind == "and" and look(i + 1)[0] in ("a", "half") and "half" in (look(i + 1)[0], look(i + 2)[0]) and group is not None:
                group, i = group + 0.5, i + (look(i + 1)[0] == "a") + 1
            elif kind == "and" and look(i + 1)[0] in ("digits", *ADDS) and parts[i - 1][0] == "times" and look(i + 1)[1] < 100:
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
        elif kind == "whole" and value % 1 == 0:
            said += str(value)
        elif kind == "add" and value % 1 == 0:
            said = said[:-1] + str(value) if said.endswith("0") and len(said) > 1 and value < 10 and parts[i - 1][1] >= 20 else said + str(value)
        else:
            break
        i += 1
    return said, i


def is_number_word(word):
    return any(part[0] in (*NUMERIC, "shift", "point", "unread") for part in _parts(word))


def numbers(text):
    """Values spoken in the text, from digits or number words, in order."""
    return [n.value for n in heard_numbers(text) if n.value is not None]


def digit_run(text):
    """Every digit read one at a time, joined up. '700840' and 'seven double zero...' both work."""
    runs, current, repeat = [], "", 1
    for word in plain(text).split():
        if word in REPEAT:
            repeat = REPEAT[word]
        elif bare(word) in DIGIT_WORDS or word.isdigit():
            current, repeat = current + DIGIT_WORDS.get(bare(word), word) * repeat, 1
        else:
            runs, current, repeat = runs + [current], "", 1
    return [r for r in runs + [current] if r]


def _may_be(code, hay, script):
    """Would the code fit if we could read every word? Then one of its digits is only spelt in a way we do not know.

    A word of the message itself is no such digit, unless it is heard more often than it is written: "for" may be a 4."""
    heard, written = Counter(hay.split()), Counter(plain(script).split())
    said = "".join(DIGIT_WORDS.get(bare(word), word if word.isdigit() else "-" if heard[word] <= written[word] else "?") for word in hay.split())
    gap = "|".join(f"{code[:i]}[?]{code[i + 1:]}" for i in range(len(code)))
    return bool(re.search(rf"(?<!\d)(?:{gap})(?!\d)", said))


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
    for number in hearings[0]:
        if number.value is None or number.sure or any(_same(number.value, v) for v in script + allowed):
            continue
        if _read_whole(number, want, hay.split(), set(plain(line.text).split()), hearings[0]):
            return Result(fact.key, "changed", _show(number.value))
    return Result(fact.key, "unclear")


def _read_whole(number, want, words, script, heard):
    """Is this Indian number all there is? If a word beside it is not one we know, it may be more of the number."""
    if any(n is not number and n.at <= number.last and n.last >= number.at for n in heard):
        return False  # two numbers in one word is a spelling we do not know
    if want % 1 and number.value == want // 1 or number.value > 10 * want:
        return False  # a misspelt "half", or a letter too many that reads as "hundred"
    known = lambda word: word.startswith(MONEY) or word in script and not is_number_word(word)
    before, after = words[:number.at][-1:], words[number.last + 1:][:1]
    lost_its_end = any(number.value == want // unit * unit for unit in (100, 1000, 10**5, 10**7))   # 8,700 for 8,750
    return all(map(known, after)) and (lost_its_end or all(map(known, before)))


def _digits(fact, line, hay, hearings):
    code, runs = re.sub(r"\D", "", plain(fact.value)), digit_run(hay)
    script = digit_run(line.text)
    own = next((r for r in script if code in r), code)  # the script may have another digit right after it
    if any(r == own or re.fullmatch(f"(?:{code})+", r) for r in runs):
        return Result(fact.key, "kept", fact.value)
    # A listener often drops or adds one of a long row of the same digit, so how long the row was is for a person to say.
    short = lambda digits: re.sub(r"(\d)\1{2,}", r"\1\1\1", digits)
    if said := next((r for r in runs if len(r) != len(code) and short(r) == short(code)), ""):
        return Result(fact.key, "unclear", said)
    if any(_find(r, hay) >= 0 and digit_run(r) != [code] for r in fact.readings):
        return Result(fact.key, "kept")
    longest = max((r for r in runs if r not in script), key=len, default="")
    if len(longest) >= 3 and not _may_be(code, hay, line.text):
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


def _part(fact, line, hay, hearings):
    """One part of a date or a time. Says "changed" only when it hears another value, never when it hears nothing it knows."""
    heard = [n for h in hearings for n in h if n.value is not None]
    values = [n.value for n in heard]
    has = lambda v: any(_same(v, x) for x in values)
    said_so = any(_find(r, hay) >= 0 for r in fact.readings)
    if fact.kind == "word":
        return Result(fact.key, "kept" if said_so else "unclear", fact.value if said_so else "")
    if fact.kind == "date":
        day, year = int(fact.value.split()[0]), int(fact.value.split()[-1])
        wrong = next((w for w in fact.wrong if _find(w, hay) >= 0), None)
        if wrong and not said_so:
            return Result(fact.key, "changed", wrong)
        said = {ORDINALS.get(w) or int(m[1]) if (m := re.match(r"(\d+)(?:st|nd|rd|th)$", w)) else ORDINALS.get(w) for w in hay.split()}
        right_year = has(year) or has(year // 100) and has(year % 100)
        other = next((v for v in values if 1900 <= v <= 2199), None)
        if other and not right_year:
            return Result(fact.key, "changed", _show(other))
        return Result(fact.key, "kept" if said_so and right_year and (has(day) or day in said) else "unclear", fact.value)
    hour, minute, half = re.match(r"(\d+):(\d+)\s*(AM|PM)?", fact.value).groups()
    hour, minute = int(hour), int(minute)
    hours = {hour, (hour - 1) % 12 + 1}
    whole = {h + minute / 60 for h in hours} if minute in (15, 30, 45) else set()      # half past eight can be one word
    if any(map(has, whole)) or any(map(has, hours)) and has(minute):
        return Result(fact.key, "kept", fact.value)
    other = next((n for n in heard if n.sure and not any(_same(n.value, v) for v in (*hours, minute, *whole))), None)
    return Result(fact.key, "changed", _show(other.value)) if other and len({n.value for n in heard}) >= 2 else Result(fact.key, "unclear")


def _day_part_words(row):
    make = lambda word: re.escape(bare(plain(word.rstrip("*")))) + (r"\S*" if word.endswith("*") else "")
    return re.compile("|".join(map(make, row.split())))


# AM and PM are said as two letters. The Indian scripts keep their letters in the same order, so all are read as if in Devanagari.
_EM = "(?:म्?|[ंँ])"
LETTERS = {"AM": re.compile(rf"(?<!\S)[ऍऎएऐ] ?(?:[ऍऎएऐ]|य[ेॆै]?){_EM}|(?<![a-z])(?<!\bi )a ?m(?![a-z])"),
           "PM": re.compile(rf"(?<!\S)प[िीेॆै] ?(?:[अआऍऎएऐ]|य[ेॆै]?){_EM}|(?<![a-z])p ?m(?![a-z])")}
DAY_PARTS = {code: dict(zip(("before noon", "after noon", "night"), map(_day_part_words, row))) for code, row in languages.DAY_PARTS.items()}


def day_parts(text, language):
    """Every way the text says which half of the day it is: AM, PM, or a word such as evening."""
    hay = bare(plain(text))
    one_script = "".join(chr(0x900 + (ord(c) - 0x900) % 0x80) if 0x900 <= ord(c) < 0xD80 else c for c in hay)
    said = {name for name, letters in LETTERS.items() if letters.search(one_script)}
    return said | {name for code in {language, "en-IN"} for name, words in DAY_PARTS[code].items() if any(map(words.fullmatch, hay.split()))}


def _time_of_day(fact, line, hay, hearings):
    """Morning or evening? "Eight thirty" alone can be either, so a time that loses its PM is a different message."""
    hour, half = re.match(r"(\d+):\d+\s*(AM|PM)?", fact.value).groups()
    hour = int(hour) % 12 + 12 * (half == "PM") if half else int(hour)
    fits = {"AM": hour < 12, "PM": hour >= 12, "before noon": hour < 12, "after noon": hour >= 12, "night": hour >= 18 or hour < 6}
    said = day_parts(hay, line.language)
    if any(fits[part] for part in said) or hour > 12 and any(n.value == hour for h in hearings for n in h):    # "twenty forty five" is clear
        return Result(fact.key, "kept", fact.value)
    wrong = said - day_parts(line.text.replace(fact.value, " "), line.language)
    if wrong:
        return Result(fact.key, "changed", min(wrong))
    whole = _part(replace(fact, kind="time"), line, hay, hearings).status == "kept"
    return Result(fact.key, "changed", "the time, but not if it is morning or evening") if whole else Result(fact.key, "unclear")


def _spelt_range(line, hearings):
    """The ends of a range that were said one digit at a time: "two five three zero" for 25-30."""
    ends = [f for f in line.facts if f.kind == "number" and re.fullmatch(r"\d+-\d+", f.written)]
    code, heard = "".join(f.value for f in ends), hearings[0]
    digits = lambda run: all(n.value is not None and n.value in range(10) for n in run) and "".join(_show(n.value) for n in run) == code
    spelt = len(ends) == 2 and any(digits(heard[i:i + len(code)]) for i in range(len(heard) - len(code) + 1))
    return {f.key: " ".join(f.value) + ", digit by digit" for f in ends if len(f.value) > 1} if spelt else {}


def check(line, transcript):
    hay, hearings, results = plain(transcript), _hears(line, transcript), []
    for fact in line.facts:
        if fact.kind == "ear":
            results.append(Result(fact.key, "ear"))
        elif fact.kind == "number" and _value(fact) is not None:
            results.append(_number(fact, line, hay, hearings))
        elif fact.kind == "digits" and re.search(r"\d", plain(fact.value)):
            results.append(_digits(fact, line, hay, hearings))
        elif fact.kind in ("date", "word", "time"):
            results.append(_part(fact, line, hay, hearings))
        elif fact.kind == "time of day":
            results.append(_time_of_day(fact, line, hay, hearings))
        else:
            read = any(_find(r, hay) >= 0 for r in (*fact.readings, fact.value))
            results.append(Result(fact.key, "kept" if read else "unclear"))
    spelt = _spelt_range(line, hearings)
    if spelt:
        return [Result(r.key, "changed", spelt[r.key]) if r.key in spelt else r for r in results]
    swapped = _out_of_order(line, hay, hearings, results)
    value = {f.key: f.value for f in line.facts}
    return [Result(r.key, "changed", value[swapped[r.key]]) if r.key in swapped else r for r in results]
