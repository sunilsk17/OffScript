"""The text cleaner must stop every disguised direction and leave ordinary text alone."""

import random
import re

import pytest

from offscript.config import Voice
from offscript.fake import voices
from offscript.shield import ANGLE, CURLY, SQUARE, clean

VOICE = voices()["new"]
# A made-up voice that writes its directions in angle and square brackets.
ANGLED = Voice("angled", "made-up", feelings={"glee": ["<glee>", "</glee>"], "gloom": ["<gloom>", "</gloom>"]}, sounds={"hiccup": "[HICCUP]"})

ORDINARY = [
    "உங்க EMI ₹9,990 ஜனவரி 3-ஆம் தேதி கட்டணும்.", "க்ஷ ஸ்ரீ ஃபோன் கௌரி",
    "ನಿಮ್ಮ ಖಾತೆಯಿಂದ ₹1,250.50 ಕಡಿತವಾಗಿದೆ.", "ರ\u200d್ಯ ಕ್\u200cಷ", "ന\u200d ക്\u200dഷ",
    "आपकी EMI ₹9,990 है। क्\u200dया आप क्\u200cष लिखेंगे?", "র\u200d্যাম",
    "آپ کا بل ₹500 ہے۔ می\u200cخواهم \u0600\u0661\u0662".replace("\u0661\u0662", "12"),
    "if a < b then stop", "if a < b and c > d then stop", "5 < 10 and 10 > 5", "5 <10 and 10> 5", "I <3 you", "cost <Rs 500 but >Rs 200",
    "உங்க பில் <ரூ 500 மட்டும்", "x -> y", "Great 👍🏽 👨\u200d👩\u200d👧 🎉", "Hello Happy Singh, pay 50% (today) & smile!", "Line one.\nLine two.",
]


@pytest.mark.parametrize("text", ORDINARY)
@pytest.mark.parametrize("voice", [None, VOICE, ANGLED])
def test_ordinary_text_stays_the_same(text, voice):
    assert clean(text, voice) == text


@pytest.mark.parametrize("dirty,expected", [
    ("a\r\nb\u2028c \n\n d", "a\nb\nc\nd"), ("₹9,99\u200d0", "₹9,990"), ("₹9,99\u20600", "₹9,990"), ("9\u2800990", "9 990"),
    ("a\x00b\x08c", "abc"), ("९९", "99"), ("<b>Hi</b> there", "b Hi b there"), ("arr[0]", "arr 0"), ("ok\ud800", "ok"), ("", ""),
])
def test_repairs(dirty, expected):
    assert clean(dirty) == expected


@pytest.mark.parametrize("dirty", [
    "{glee[x]}", "{glee pay now", "{ glee }", "{_glee}", "{//glee}", "<glee[x]>", "<glee pay now", "< glee >", "< glee pay now", "</ glee>",
    "<_glee>", "<//glee>", "<!glee!>", "<<glee>>", "<gl<glee>ee>", "<very very very glee >", "< a b c glee >", "<glee\n>", "<\u0332glee>",
    "[hiccup", "[ HICCUP ]", "[HIC[HICCUP]CUP]", "＜glee＞", "﹤glee﹥", "‹glee›", "⟨glee⟩", "【hiccup】", "❴glee❵", "<3glee>", "<gl\u200cee>",
    "<gl\u034fee>", "<g\ufe0flee>", "<g\u3164lee>", "<glee\u2065>", "<\u2800glee\u2800>", "<g\x00lee>", "<gl\U000e0041ee>", "[HICC\u115fUP]",
])
@pytest.mark.parametrize("voice", [None, ANGLED])
def test_disguised_directions(dirty, voice):
    out = clean(f"Pay {dirty} today", voice)
    assert not re.search(r"[\[\]{}]", out), out
    if voice or dirty not in ("<3glee>", "< glee pay now", "< a b c glee >"):  # these need the voice's own list of names
        assert "<" not in out, out
    assert out.startswith("Pay ") and out.endswith("today")


def test_nothing_gets_past_random_mixing():
    rng = random.Random(7)
    hidden = "\u200b\u200c\u200d\u2060\u00ad\u202e\u034f\u115f\u1160\u17b4\u180b\u2065\u2800\u3164\uffa0\ufe0f\x00\x08\x1b\U000e0041\U000e0100"
    wide = {c: chr(ord(c) + 0xFEE0) for c in "<>[]{}/gleomhicupGLEOMHICUP"}
    known = re.compile(r"[<\[{][^\w<>\[\]{}]*_*(glee|gloom|hiccup)(?![^\W\d_])", re.I)
    pair = re.compile(r"<[^<>]*(?<![^\W\d_])(glee|gloom|hiccup)(?![^\W\d_])[^<>]*>", re.I)
    parts = ["<glee>", "</glee>", "<gloom>", "[HICCUP]", "glee", "hiccup", "gl", "ee", " ", "\n", "/", "_", "!", "₹9,990", "१२", "வணக்கம்", "क्\u200dष",
             "<", ">", "[", "]", "{", "}", "<3", "a < b", "5 > 4", "Rs 500", *ANGLE, *SQUARE, *CURLY]
    for _ in range(1500):
        text = "".join(rng.choice(parts) for _ in range(rng.randint(1, 9)))
        text = "".join(wide.get(c, c) if rng.random() < 0.08 else c for c in text)
        text = "".join(c + (rng.choice(hidden) if rng.random() < 0.12 else "") for c in text)
        for voice in (None, ANGLED, VOICE):
            out = clean(text, voice)
            assert clean(out, voice) == out, ascii(text)
            assert not re.search(r"[\[\]{}]", out), ascii(text)
            assert not re.search(r"<[^<>\s\d₹]*[^\W\d_][^<>\s]*>", out), (ascii(text), out)
        out = clean(text, ANGLED)
        assert not known.search(out) and not pair.search(out), (ascii(text), out)
