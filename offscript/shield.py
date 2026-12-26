"""Makes untrusted text safe to speak. Use it on anything a customer typed before it reaches the voice.

What the voice says should match what a person sees on the screen. So hidden characters go, a direction
this voice knows goes completely, and anything else in < >, [ ] or { } keeps its words but loses its brackets.
"""

import re
import unicodedata

# Brackets that look like < > [ ] { } to a person, and sometimes to a model.
ANGLE = "‹›〈〉\u2329\u232a⟨⟩❬❭❮❯❰❱﹤﹥˂˃ᐸᐳ《》⟪⟫"
SQUARE = "❲❳⟦⟧⁅⁆【】〔〕﹝﹞〖〗〘〙〚〛﹇﹈"
CURLY = "❴❵⦃⦄﹛﹜︷︸"
LOOK_ALIKES = {ord(c): pair[i % 2] for odd, pair in ((ANGLE, "<>"), (SQUARE, "[]"), (CURLY, "{}")) for i, c in enumerate(odd)}
# Characters with no shape of their own that Unicode does not list as invisible.
HIDDEN = re.compile("[\u034f\u115f\u1160\u17b4\u17b5\u180b-\u180f\u2065\ufe00-\ufe0f\U000e0000-\U000e0fff]")
BLANK = re.compile("[\u2800\u3164\uffa0]")  # these look like a space
VISIBLE_SIGNS = "\u0600\u0601\u0602\u0603\u0604\u0605\u06dd\u070f\u0890\u0891\u08e2"  # Arabic signs filed under invisible
JOINERS = "\u200c\u200d"
# Joiners shape letters in Arabic and Indian scripts and build some emoji. Anywhere else they only hide.
STRAY_JOINER = re.compile(
    "(?<![\u0620-\u06ff\u0750-\u077f\u08a0-\u08ff\u0900-\u0dff\u2600-\u27bf\U0001f000-\U0001faff])[\u200c\u200d]")
LINE_BREAK = re.compile("\r\n?|[\v\f\x85\u2028\u2029]")
LETTER = re.compile(r"[^\W\d_]")
AMOUNT = r"(?:Rs\.?|INR|ரூ\.?|ರೂ\.?|रु\.?|रू\.?|[₹$€£])?\s*\d"


def clean(text, voice=None):
    marks, names = [], None
    if voice:
        marks = [m for pair in voice.feelings.values() for m in pair if m] + list(voice.sounds.values())
        words = {w for m in marks for w in re.findall(r"[^\W\d_]+", m)} | set(voice.direction_words())
        if words:
            names = re.compile(rf"(?<![^\W\d_])(?:{'|'.join(map(re.escape, words))})(?![^\W\d_])", re.I)
    marks = [re.compile(re.escape(m), re.I) for m in sorted(filter(None, marks), key=len, reverse=True)]
    # Taking one thing out can bring another together, so repeat until nothing changes.
    while (cleaner := _once(text, marks, names)) != text:
        text = cleaner
    return text


def _once(text, marks, names):
    text = LINE_BREAK.sub("\n", text)
    text = "".join(c for c in text if c in "\n\t" or c in JOINERS or c in VISIBLE_SIGNS
                   or unicodedata.category(c) not in ("Cc", "Cf", "Cs"))
    text = BLANK.sub(" ", HIDDEN.sub("", text))
    # Wide forms of ordinary letters and signs, then the other look-alike brackets.
    text = "".join(chr(ord(c) - 0xFEE0) if "\uff01" <= c <= "\uff5e" else c for c in text).translate(LOOK_ALIKES)
    # Digits from another script, such as a Hindi 9 inside English text.
    text = "".join(str(unicodedata.digit(c)) if c.isdecimal() else c for c in text)
    text = STRAY_JOINER.sub("", text)
    for mark in marks:
        text = mark.sub(" ", text)
    text = re.sub(r"[\[{]\s*/*|[\]}]", " ", text)
    before = None
    while text != before:  # brackets inside brackets, from the inside out
        before = text
        text = re.sub(r"<([^<>]*)>", lambda m: m[0] if _is_maths(m[1], names) else f" {m[1].lstrip('/ ')} ", text)
    # An opening bracket that never closes. "a < b" and "<500" stay.
    text = re.sub(rf"<(?!{AMOUNT})(?=[^\w\s<>]*[^\W\d_])", " ", text, flags=re.I)
    if names:
        text = re.sub(rf"<(?=[^\w<>]*_*{names.pattern})", " ", text, flags=re.I)
    text = re.sub(r"[^\S\n]+", " ", text)
    return re.sub(r" ?\n\s*", "\n", text).strip()


def _is_maths(inside, names):
    """True for the middle of '5 < 10 and 10 > 5', false for anything that could be a direction."""
    plain = unicodedata.normalize("NFKC", inside)
    if not LETTER.search(plain):
        return bool(plain.strip())
    if names and names.search(plain):
        return False
    if re.match(rf"\s*{AMOUNT}", plain, re.I) and " " in plain.strip():
        return True
    return plain[0].isspace() and plain[-1].isspace() and len(plain.split()) > 2
