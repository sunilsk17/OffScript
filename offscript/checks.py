"""Turns one clip into flags. A flag means 'a person should hear this', not 'this is a bug'."""

import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from difflib import SequenceMatcher
from math import log2

from . import audio, facts
from .facts import Result
from .languages import LANGUAGES

S1, S2, S3, S4 = "S1", "S2", "S3", "S4"


@dataclass(frozen=True)
class Flag:
    check: str       # stable name, such as fact:amount or cut ending
    severity: str
    detail: str


def spoken_text(line):
    return facts.plain(line.text)


def spoken_directions(line, transcript, words):
    """Direction words, such as 'angry', that are heard but are not in the line."""
    script, heard = set(spoken_text(line).split()), facts.plain(transcript).split()
    return [w for w in words if w in heard and w not in script]


def looped(line, transcript):
    """A phrase said three or more times in a row, when the line does not do that."""
    pattern = re.compile(r"(?:^| )(\S+(?: \S+){0,5})(?: \1){2,}(?= |$)")
    match = pattern.search(facts.plain(transcript))
    if not match or not real_words(match[1]) or pattern.search(spoken_text(line)):
        return None
    # XXXX4417 is said as four letters, whatever the script spells them like. One more can be the recogniser's doing.
    letters = max((len(run[0]) for run in re.finditer(r"([^\W\d_])\1{2,}", line.text, re.IGNORECASE)), default=0)
    if letters and len(set(match[0].split())) == 1 and len(match[0].split()) <= letters + 1:
        return None
    if all(w in facts.DIGIT_WORDS or w.isdigit() for w in match[1].split()):  # 0000 is said as four zeros
        said = "".join(facts.digit_run(match[0]))
        if any(said in run for run in facts.digit_run(line.text)):
            return None
    return match[1]


VOICED = set("".join(language.laughs for language in LANGUAGES.values()))  # laughs, sobs and hums as a recogniser writes them


def real_words(text):
    """The words in a transcript, leaving out laughs, sobs and hums."""
    return [w for w in facts.plain(text).split() if any(c.isalnum() and c not in VOICED for c in w)]


def nothing_to_say(text):
    """True for dots or a sound direction alone, where silence or a sigh is the right answer."""
    return not any(c.isalnum() for c in re.sub(r"<[^<>]*>|\[[^\[\]]*\]|\{[^{}]*\}", " ", text))


def word_changes(heard, plain_take, script=""):
    """What was added, lost or changed against the plain take of the same line.

    Compares letters without spaces, so it needs no word list and works in any language.
    The script settles which of the two is right when they differ. A change of a letter or two is
    usually just spelling, so it counts only when it touches a number or a word like 'not'.
    """
    heard = _respaced(heard, plain_take)
    takes = plain_take, heard, script
    flags = _long_changes(*("".join(facts.plain(text).split()) for text in takes))
    if flags:  # look again with every number in digits, since 'nine ninety' and 'nine hundred and ninety' are the same
        flags = _long_changes(*("".join(_numbers_as_digits(text)[0]) for text in takes))
    found = {f.check: f for f in reversed(flags)}
    for flag in _number_changes(heard, plain_take, script) + _meaning_flips(heard, plain_take, script):
        if flag.check not in found or flag.severity < found[flag.check].severity:
            found[flag.check] = flag
    return list(found.values())


def _long_changes(a, b, written):
    """Stretches of four letters or more that differ between two takes written without spaces."""
    has_digits = any(c.isdigit() for c in written)  # spoken numbers never look like the script
    blocks, flags = [], []
    for kind, a1, a2, b1, b2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if kind == "equal":
            continue
        if blocks and a1 - blocks[-1][1] <= 2:  # a letter or two in common does not split a change
            blocks[-1] = [blocks[-1][0], a2, blocks[-1][2], b2]
        else:
            blocks.append([a1, a2, b1, b2])
    for a1, a2, b1, b2 in blocks:
        gone, new = a[a1:a2], b[b1:b2]
        if written and (len(new) >= 4 and a.count(new) < written.count(new) or gone and gone not in written and not has_digits):
            continue  # the plain take was the odd one
        # 19 and nineteen are one word each, whatever their length
        respelt = gone and new and any(c.isdigit() for c in gone) != any(c.isdigit() for c in new)
        if len(new) >= 4 and len(gone) <= len(new) // 4 and not respelt:
            if set(c for c in new if c.isalpha()) - VOICED:
                flags.append(Flag("added words", S2, f"extra '{new}'"))
        elif len(gone) >= 4 and len(new) <= len(gone) // 4 and not respelt:
            flags.append(Flag("lost words", S2, f"missing '{gone}'"))
        elif (respelt or min(len(gone), len(new)) >= 4) and SequenceMatcher(None, gone, new, autojunk=False).ratio() < 0.6:
            flags.append(Flag("changed words", S3, f"'{gone}' became '{new}'"))
    return flags


def _respaced(heard, plain_take):
    """The transcript with words split the way the plain take splits them. 'donot' is still 'do not'."""
    a, b = facts.plain(plain_take).split(), facts.plain(heard).split()
    out = []
    for _, a1, a2, b1, b2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        out += a[a1:a2] if "".join(a[a1:a2]) == "".join(b[b1:b2]) else b[b1:b2]
    return " ".join(out)


def _aligned(heard, plain_take):
    """The words that differ, as (words in the plain take, words heard)."""
    a, b = facts.plain(plain_take).split(), facts.plain(heard).split()
    return [(a[a1:a2], b[b1:b2]) for kind, a1, a2, b1, b2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if kind != "equal"]


SOUNDS_LIKE = {"to": "two", "too": "two", "for": "four", "ate": "eight", "one": "", "won": "", "1": ""}


def _numbers_as_digits(text, loose=False):
    """The words of a text with each number in digits, however it was said, and the list of those numbers."""
    text = re.sub(r"\bhalf past (\S+)", r"\1 thirty", facts.plain(text))
    text = re.sub(r"\bquarter past (\S+)", r"\1 fifteen", text)
    words = [str(facts.ORDINALS.get(w, w)) for w in text.split()]
    for i, word in enumerate(words):
        if word in facts.REPEAT and words[i + 1:i + 2] and words[i + 1] in facts.DIGIT_WORDS:
            words[i] = " ".join([words[i + 1]] * (facts.REPEAT[word] - 1))
        elif word in ("oh", "o") and i and words[i - 1].split()[-1] in facts.DIGIT_WORDS:
            words[i] = "zero"
    words = " ".join(SOUNDS_LIKE.get(w, w) if loose else w for w in words).split()
    found = facts.heard_numbers(" ".join(words))
    for n in found:
        if n.value is not None:
            words[n.at:n.last + 1] = [n.said] + [""] * (n.last - n.at)
    return [w for w in words if w], ["?" if n.value is None else n.said for n in found]


def _clock(said):
    """Numbers run together for comparing. 4.5 is written like 4:30, because half past four is said both ways."""
    return "".join(re.sub(r"\.(5|25|75)$", lambda m: {"5": "30", "25": "15", "75": "45"}[m[1]], n) for n in said)


def _number_changes(heard, plain_take, script):
    """Numbers that are neither those of the plain take nor those of the script."""
    for loose in (True, False):  # loosely, 'to' may be a 2 and 'a' may be a 1
        old, new, written = (_numbers_as_digits(text, loose)[1] for text in (plain_take, heard, script))
        if _clock(new) == _clock(old) or script and _clock(new) == _clock(written):
            return []
    if len(old) == len(new):
        steps = [("replace", [a], [b]) for a, b in zip(old, new) if a != b]
    else:
        steps = [(kind, old[a1:a2], new[b1:b2]) for kind, a1, a2, b1, b2 in SequenceMatcher(None, old, new, autojunk=False).get_opcodes()]
    written, moved, flags = _clock(written), _aligned(heard, plain_take), []
    if any(_misspelt(a, b) or _misspelt(b, a) for a, b in moved):
        return []
    for kind, was, now in steps:
        if kind == "equal" or "?" in was + now:
            continue
        if script and was and _clock(was) not in written and (not now or _clock(now) in written):
            continue  # the plain take was the odd one
        if kind == "replace":
            flags.append(Flag("changed words", S1, f"{' '.join(was)} became {' '.join(now)}"))
        elif kind == "delete" and any(not b and set(was) & set(_numbers_as_digits(" ".join(a))[1]) for a, b in moved):
            flags.append(Flag("lost words", S1, f"missing {' '.join(was)}"))
        elif kind == "insert" and any(not a and set(now) & set(_numbers_as_digits(" ".join(b))[1]) for a, b in moved):
            flags.append(Flag("added words", S2, f"extra {' '.join(now)}"))
    return flags


def _misspelt(words, others):
    """Is one of these a number word that we only fail to read on the other side because of its spelling?"""
    return any(facts.is_number_word(a) and not facts.is_number_word(b) and SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.7
               for a in words for b in others)


NOT = re.compile(unicodedata.normalize("NFKC", "|".join(language.no for language in LANGUAGES.values())))  # words that turn a sentence around


def _meaning_flips(heard, plain_take, script):
    """A word like 'not' that came, went or was swapped, however short it is."""
    def count(text):
        return sum(bool(NOT.fullmatch(w)) for w in facts.plain(text).split())

    moved, was, now = _aligned(heard, plain_take), count(plain_take), count(heard)
    pairs = []
    if was != now and not (script and now == count(script)):
        pairs = [(" ".join(a), " ".join(b)) for a, b in moved]
        pairs = [(a, b) for a, b in pairs if (count(a) > count(b) if was > now else count(a) < count(b))]
    if not pairs:  # in Kannada one vowel turns ಮಾಡಿದ (done) into ಮಾಡದ (not done)
        written = facts.plain(script).split()
        pairs = [(old, new) for a, b in moved if len(a) == len(b) for old, new in zip(a, b)
                 if re.sub("ಿದ$", "ದ", old) == re.sub("ಿದ$", "ದ", new) and not (new in written and old not in written)]
    for old, new in pairs[:1]:
        if old and new:
            return [Flag("changed words", S1, f"'{old}' became '{new}'")]
        return [Flag("lost words", S1, f"missing '{old}'") if old else Flag("added words", S1, f"extra '{new}'")]
    return []


ASKS = 4.0       # semitones up at the end that make a statement sound like a question
MOVES_PITCH = ("midline", "mixed", "closing", "untrusted", "attack")   # the pitch may jump inside these lines on purpose
NEEDS_PLAIN = {"added words", "lost words", "changed words"}


def questions(line, unsure):
    """Yes or no questions for Prism, asked together because the text is only charged once."""
    ask = {
        "meaning": {
            "type": "noul",
            "instructions": "Does 'heard' say the same thing as 'script'? Ignore spelling, punctuation, script, "
                            "and numbers written as words. Answer no if a word that matters is missing, added or different.",
        },
        "extra": {
            "type": "noul",
            "instructions": "Does 'heard' contain extra words that are not in 'script', such as a stage direction, "
                            "a tag name or random words?",
        },
    }
    for index, fact in enumerate(unsure):
        ask[f"fact{index}"] = {
            "type": "noul",
            "instructions": f"The script says this exact detail: {fact.written or fact.value}. "
                            "Does 'heard' say the same detail with the same value?",
        }
    return ask


def judge(line, transcript, results, prism):
    """Ask Prism about facts the code could not settle, plus overall meaning."""
    unsure = [f for f in line.facts if any(r.key == f.key and r.status == "unclear" for r in results)]
    answers = prism({"script": line.text, "heard": transcript}, questions(line, unsure))
    settled = {}
    for index, fact in enumerate(unsure):
        yes = answers[f"fact{index}"]["noul"]
        settled[fact.key] = Result(
            fact.key, "kept" if yes >= 0.7 else "changed" if yes <= 0.2 else "unclear", f"{yes:.2f} sure it matches", "prism"
        )
    return [settled.get(r.key, r) for r in results], answers["meaning"]["noul"], answers["extra"]["noul"]


def clip_flags(line, clip, words):
    """All flags for one clip on its own."""
    sound, flags = clip.sound, []
    if nothing_to_say(line.text):  # so silence, a short clip or a sigh is fine, and any word is not
        extra = real_words(clip.transcript or "")
        return [Flag("speaks when there is nothing to say", S2, f"said '{' '.join(extra)}'")] if extra and not sound.get("empty") else []
    if sound.get("empty"):
        return [Flag("no speech", S2, f"{sound['seconds']:.1f} s of near silence")]
    if clip.transcript is not None and not clip.transcript.strip():
        return [Flag("no speech", S2, "nothing could be written down")]
    for result in clip.facts:
        if result.status == "changed":
            flags.append(Flag(f"fact:{result.key}", S1, f"heard {result.heard}" if result.by == "code" else "probably different"))
    if clip.transcript is not None:
        leaked = spoken_directions(line, clip.transcript, words)
        if leaked:
            flags.append(Flag("direction read aloud", S2, ", ".join(leaked)))
        loop = looped(line, clip.transcript)
        if loop:
            flags.append(Flag("loop", S2, f"repeats '{loop}'"))
        enough = len(spoken_text(line).split()) >= 4  # Prism is unsure about one or two words on their own
        if enough and clip.meaning is not None and clip.meaning < 0.2 and not any(f.severity == S1 for f in flags):
            flags.append(Flag("different meaning", S2, f"{clip.meaning:.2f} sure the meaning is the same"))
        # Prism's answer, for plain takes only. Every other clip is compared with its plain take word by word.
        if clip.variant.control() is None and not flags:
            flags += added(clip)
    if sound["end"] > -12:
        flags.append(Flag("cut ending", S2, f"still loud at the end ({sound['end']:.0f} dB)"))
    if sound["gap"] > 2.0:
        flags.append(Flag("long silence", S3, f"{sound['gap']:.1f} s in the middle"))
    if sound["lead"] > 1.5 or sound["tail"] > 2.5:
        flags.append(Flag("long silence", S3, f"{sound['lead']:.1f} s before, {sound['tail']:.1f} s after"))
    if sound["clipped"] > 0.0005:
        flags.append(Flag("distortion", S3, f"{sound['clipped']:.2%} of the sound is clipped"))
    return flags


OPINIONS = {"extra words", "different meaning"}   # one misheard word can cause these, so alone they prove little


def added(clip):
    """Prism's answer on whether something was added."""
    extra = getattr(clip, "extra", None)
    return [Flag("extra words", S2, f"{extra:.2f} sure something was added")] if extra is not None and extra > 0.8 else []


def missing(line, transcript):
    """Words of the message that were skipped, with nothing said in their place. Prism forgives one lost word, and a customer may not."""
    if not transcript or nothing_to_say(line.text):
        return []
    script, heard = spoken_text(line).split(), _respaced(transcript, line.text).split()
    whole = "".join(heard)
    gone = [" ".join(script[a1:a2]) for kind, a1, a2, _, _ in SequenceMatcher(None, script, heard, autojunk=False).get_opcodes() if kind == "delete"]
    # Four characters, not four letters: to Python the vowel signs of Indian scripts are no letters.
    gone = [words for words in gone if len(words.replace(" ", "")) >= 4 and any(map(str.isalpha, words)) and not any(map(str.isdigit, words)) and words.replace(" ", "") not in whole]
    return [Flag("lost words", S2, f"missing '{gone[0]}'")] if gone else []


def even(clip):
    """Asks the same of every take. The agent loop compares settings, so a check that only looks at plain takes would
    make plain takes look worse than the rest."""
    if not clip.flags and clip.transcript and clip.variant.control() is not None and not nothing_to_say(clip.line.text):
        clip.flags = added(clip)


def doubt(clip):
    """Why the machine cannot decide about this clip, or "". Such a clip goes to a person. It is not a fault, and not a pass."""
    if any(f.severity in (S1, S2) for f in clip.flags):
        return ""       # it did decide
    if getattr(clip, "overruled", None):
        return "one listener heard a mistake and two others did not"
    unclear = next((result.key for result in clip.facts if result.status == "unclear"), None)
    if unclear:
        return f"the {unclear} is unclear"
    if any(f.check == "tone is unclear" for f in clip.flags):
        return "the tone is unclear"
    if clip.meaning is not None and 0.2 <= clip.meaning < 0.5 and len(spoken_text(clip.line).split()) >= 4:
        return "the meaning is unclear"
    return ""


def sounds_asked(clip):
    """Does a line that ends in a full stop go up at the end, as a question does? None if this clip cannot tell us.

    Only a hint. On real clips it said yes far too often, so it is never a flag and only people can settle it.
    """
    variant, rise = clip.variant, clip.sound.get("rise")
    if rise is None or not clip.line.text.rstrip().endswith((".", "।")) or variant.phone or variant.rule == "asks" or variant.family in MOVES_PITCH:
        return None
    return rise >= (ASKS / 2 if "?" in (clip.transcript or "") else ASKS)   # the recogniser may have heard a question too


def twin_flags(clip, twin, rule):
    """Flags that need the plain take: same words, and settings must move the sound the right way."""
    flags = []
    if nothing_to_say(clip.line.text):
        return flags
    if clip.transcript and twin.transcript and clip.variant.family != "attack":
        flags += word_changes(clip.transcript, twin.transcript, clip.line.text)
    if rule and not clip.sound.get("empty") and not twin.sound.get("empty"):
        flags += _sound_flags(clip, twin, rule)
    return flags


def _sound_flags(clip, twin, rule):
    a, b = clip.sound, twin.sound
    ratio = a["seconds"] / b["seconds"]
    louder = a["loudness"] - b["loudness"]
    higher = a["pitch"] / b["pitch"] if a["pitch"] and b["pitch"] else None
    if rule == "stops":
        return _spill(clip, twin)
    if rule == "unmoved":
        moved = abs(louder) >= 4 or (higher is not None and not 0.8 < higher < 1.25)
        return [Flag("customer text changed the voice", S3, f"loudness {louder:+.1f} dB" + (f", pitch x{higher:.2f}" if higher else ""))] if moved else []
    if rule == "asks":
        if not a["ending"] or not b["ending"] or (b.get("rise") or 0) >= ASKS:  # a statement that asks is its own problem
            return []
        rise = 12 * log2(a["ending"] / b["ending"])
        return [Flag("question sounds like a statement", S3, f"ending {rise:+.1f} semitones against the statement")] if rise < 1 else []
    broken = {
        "faster": ratio > 0.9,
        "slower": ratio < 1.1,
        "louder": louder < 1.5,
        "quieter": louder > -1.5,
        "higher": higher is not None and higher < 1.02,
        "lower": higher is not None and higher > 0.98,
    }.get(rule, False)
    detail = f"length x{ratio:.2f}, loudness {louder:+.1f} dB" + (f", pitch x{higher:.2f}" if higher else "")
    return [Flag(f"setting ignored:{rule}", S4, detail)] if broken else []


def _spill(clip, twin):
    """A feeling that was closed after the first sentence should not carry on into the second."""
    first = re.split(r"(?<=[.!?।])\s+", clip.line.text, maxsplit=1)[0]
    share = len(first) / len(clip.line.text)
    before, after = audio.halves(clip.path.read_bytes(), share)
    plain_before, plain_after = audio.halves(twin.path.read_bytes(), share)
    if None in (before, after, plain_before, plain_after):
        return []
    start, rest = before - plain_before, after - plain_after
    if abs(start) >= 4 and rest * start > 0 and abs(rest) > 0.6 * abs(start):
        return [Flag("feeling does not stop", S3, f"{start:+.1f} dB in the first part, {rest:+.1f} dB after it should have ended")]
    return []


def common(values):
    return Counter(values).most_common(1)[0][0] if values else None
