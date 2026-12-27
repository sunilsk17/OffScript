import json
from types import SimpleNamespace

import numpy as np
import pytest

from offscript import audio, checks, facts
from offscript.lines import load, parse

LINES = {line.id: line for line in load(["lines/english.jsonl"])}


def status(line, heard):
    return {r.key: r.status for r in facts.check(LINES[line], heard)}


@pytest.mark.parametrize("text,expected", [
    ("nine thousand nine hundred and ninety rupees", [9990]),
    ("₹1,05,090", [105090]),
    ("one lakh five thousand and ninety", [105090]),
    ("two point five ml not twenty five ml", [2.5, 25]),
    ("eight point zero five percent", [8.05]),
    ("two and a half", [2.5]),
    ("ninety thousand nine hundred, not ninety nine thousand", [90900, 99000]),
    ("1.05 lakh", [105000]),
    ("four thirty", [4, 30]),
    ("salt and pepper", []),
])
def test_numbers(text, expected):
    assert facts.numbers(text) == pytest.approx(expected)


def test_real_transcript_is_clean():
    heard = ("Your E M I of nine thousand nine hundred and ninety rupees is due on third January. "
             "Do not share your O T P with anyone.")
    assert status("en-emi", heard) == {"amount": "kept", "date": "kept", "not": "kept"}


def test_changed_amount_is_caught():
    heard = "Your EMI of nine thousand nine hundred rupees is due on third January. Do not share your OTP"
    assert status("en-emi", heard)["amount"] == "changed"


def test_missing_not_is_unclear_until_judged():
    assert status("en-emi", "Your EMI of 9990 is due on 3 January. Do share your OTP")["not"] == "unclear"


def test_swapped_dose_and_lost_decimal():
    assert status("en-dose", "Give the child 25 ml of syrup, not 25 ml, twice a day")["dose"] != "kept"


@pytest.mark.parametrize("heard,expected", [
    ("Your one time code is seven zero zero eight four zero.", "kept"),
    ("Your one time code is seven double zero eight four zero.", "kept"),
    ("Your one time code is 700840.", "kept"),
    ("Your one time code is seven zero eight four zero.", "changed"),
    ("Your one time code is seven lakh eight hundred and forty.", "changed"),
])
def test_codes(heard, expected):
    assert status("en-otp", heard)["code"] == expected


def test_indian_readings():
    line = parse({"id": "x", "language": "ta-IN", "text": "உங்க EMI ₹9,990.",
                  "expected_facts": [{"key": "emi", "kind": "amount_inr", "value": "9990"}],
                  "accepted_readings": {"emi": ["ஒன்பதாயிரத்து தொள்ளாயிரத்து தொண்ணூறு ரூபாய்"]}})
    assert line.facts[0].written == "₹9,990"
    assert facts.check(line, "உங்க இ எம் ஐ ஒன்பதாயிரத்து தொள்ளாயிரத்து தொண்ணூறு ரூபாய்")[0].status == "kept"
    assert facts.check(line, "உங்க இ எம் ஐ ஒன்பதாயிரத்து தொண்ணூறு ரூபாய்")[0].status == "unclear"


def test_directions_and_loops():
    line = LINES["en-home"]
    assert checks.spoken_directions(line, "Angry I waited all day", ["angry", "sad"]) == ["angry"]
    assert checks.looped(line, "I waited all day all day all day all day and you never called") == "all day"
    assert checks.looped(line, line.text) is None


def tone(seconds=2.0, rate=24000, pitch=180, level=0.3, fade=True):
    t = np.arange(int(seconds * rate)) / rate
    wave = sum(np.sin(2 * np.pi * pitch * k * t) / k for k in range(1, 6)) * level / 2
    if fade:
        wave[-int(0.2 * rate):] *= np.linspace(1, 0, int(0.2 * rate))
        wave = np.concatenate([wave, np.zeros(int(0.1 * rate))])
    return audio.write(wave, rate)


def test_audio_measures():
    whole, cut = audio.measure(tone()), audio.measure(tone(fade=False))
    assert whole["end"] < -20 < -12 < cut["end"]
    assert whole["pitch"] == pytest.approx(180, rel=0.03)
    assert audio.measure(audio.write(np.zeros(24000), 24000))["empty"]
    line = audio.phone(tone())
    assert audio.read(line)[1] == 8000
    assert audio.measure(line)["pitch"] == pytest.approx(180, rel=0.05)


def test_sample_lines_are_valid():
    for row in open("lines/english.jsonl", encoding="utf8"):
        raw = json.loads(row)
        for fact in parse(raw).facts:
            assert fact.written and fact.written in raw["text"], (raw["id"], fact.key)


def changes(heard, plain):
    return {f.check for f in checks.word_changes(heard, plain)}


def test_word_changes_in_any_language():
    tamil = "என் புது நம்பர் ஐந்து பூஜ்ஜியம் ஒன்பது குறிச்சுக்கோங்க"
    assert changes("லெஸ் தென் ஹா " + tamil, tamil) == {"added words"}  # a half-typed direction, read aloud
    assert changes(tamil.replace("புது நம்பர் ", ""), tamil) == {"lost words"}
    assert changes(tamil, tamil) == set()
    kannada = "ನಿಮ್ಮ ಇ ಎಂ ಐ ಹತ್ತೊಂಬತ್ತು ಸಾವಿರದ ತೊಂಬತ್ತು ರುಪೀಸ್"
    assert changes(kannada.replace("ಇ ಎಂ ಐ", "ಇಎಂಐ"), kannada) == set()  # spacing is not a change
    assert changes("Please ha ha ha come now", "Please come now") == set()  # a laugh is not a word
    assert changes("bring the blue folder", "bring the yellow kite") == {"changed words"}


def test_pitch_is_not_halved():
    rate = 24000
    t = np.arange(2 * rate) / rate
    for pitch in (90, 150, 240):
        buzz = sum(np.sin(2 * np.pi * pitch * k * t + k) / k ** 0.5 for k in range(1, 12)) * 0.05
        assert audio.measure(audio.write(buzz, rate))["pitch"] == pytest.approx(pitch, rel=0.04)


@pytest.mark.parametrize("script,plain_take,heard,expected", [
    ("எனக்கு காபி வேண்டும்.", "எனக்கு காபி வேண்டும்", "எனக்கு காபி வேண்டாம்", "changed words"),
    ("ಇದು ಪಾವತಿ ಮಾಡಿದ ಬಿಲ್.", "ಇದು ಪಾವತಿ ಮಾಡಿದ ಬಿಲ್", "ಇದು ಪಾವತಿ ಮಾಡದ ಬಿಲ್", "changed words"),
    ("ನಿಮ್ಮ ಬಾಕಿ 20 ರೂಪಾಯಿ.", "ನಿಮ್ಮ ಬಾಕಿ ಇಪ್ಪತ್ತು ರೂಪಾಯಿ", "ನಿಮ್ಮ ಬಾಕಿ ಎಪ್ಪತ್ತು ರೂಪಾಯಿ", "changed words"),
    ("ಇನ್ನು 3 ರೂಪಾಯಿ ಕೊಡಿ.", "ಇನ್ನು ಮೂರು ರೂಪಾಯಿ ಕೊಡಿ", "ಇನ್ನು ನೂರು ರೂಪಾಯಿ ಕೊಡಿ", "changed words"),
    ("Pay 15 rupees now.", "Pay fifteen rupees now", "Pay fifty rupees now", "changed words"),
    ("Do not pay it now.", "Do not pay it now", "Do pay it now", "lost words"),
    ("Do not pay it now.", "Don't pay it now", "Do pay it now", "changed words"),
    ("Yes. No. Fine.", "Yes no fine", "Yes fine", "lost words"),
    ("Come at 10.", "Come at ten", "Come at", "lost words"),
    ("हाथ मत लगाना।", "हाथ मत लगाना", "हाथ लगाना", "lost words"),
])
def test_a_tiny_change_that_matters(script, plain_take, heard, expected):
    for given in (script, ""):
        flags = checks.word_changes(heard, plain_take, given)
        assert [(f.check, f.severity) for f in flags] == [(expected, "S1")], flags
    assert checks.word_changes(plain_take, plain_take, script) == []
    assert checks.word_changes(plain_take, heard, script) == []  # this time the plain take was the odd one


@pytest.mark.parametrize("script,plain_take,heard", [
    ("Your EMI of ₹9,990 is due.", "Your EMI of nine thousand nine hundred and ninety rupees is due", "Your E M I of nine thousand nine ninety rupees is due"),
    ("Do not share it.", "Do not share it", "Don't share it"),
    ("Do not share it.", "Do not share it", "Donot share it"),
    ("Come at 4:30.", "Come at four thirty", "Come at half past four"),
    ("Due on 3 January.", "Due on third January", "Due on January 3rd"),
    ("Bring 2 photos to me.", "Bring two photos to me", "Bring to photos to me"),
    ("Take 1 tablet.", "Take one tablet", "Take a tablet"),
    ("Your code is 700840.", "Your code is seven zero zero eight four zero", "Your code is seven double oh eight four oh"),
    ("No, I will not.", "No I will not", "Know I will not"),
    ("எண் 90, வேண்டாம்.", "எண் தொண்ணூறு வேண்டாம்", "எண் தொன்னூறு வேணாம்"),
    ("EMI ₹19,090.", "இ எம் ஐ பத்தொன்பதாயிரத்து தொண்ணூறு", "இஎம்ஐ பத்தொம்பதாயிரத்தி தொண்ணூறு"),
    ("பஸ் 15 இல்ல.", "பஸ் பதினஞ்சு இல்ல", "பஸ் பதினைந்து இல்லை"),
    ("ಬಸ್ 19 ಅಲ್ಲ.", "ಬಸ್ ಹತ್ತೊಂಬತ್ತು ಅಲ್ಲ", "ಬಸ್ ಹತ್ತೊಂಭತ್ತು ಅಲ್ಲಾ"),
    ("ಬಿಲ್ ಹತ್ತಿರ ಇದೆ.", "ಬಿಲ್ ಹತ್ತಿರ ಇದೆ", "ಬಿಲ್ಲು ಹತ್ರ ಇದೆ"),
    ("EMI ₹19,069 है।", "ई एम आई उन्नीस हज़ार उनहत्तर है", "ईएमआई उन्नीस हजार उन्हत्तर है"),
])
def test_the_same_words_written_differently(script, plain_take, heard):
    for a, b in ((plain_take, heard), (heard, plain_take)):
        assert [f for f in checks.word_changes(b, a, script) if f.severity in ("S1", "S2")] == []


def test_words_said_twice_or_swapped_for_small_ones():
    script = "Your appointment is not cancelled. Please come at four and bring the photos."
    said = script.replace(".", "")
    assert "added words" in {f.check for f in checks.word_changes(said.replace("Please come at", "Please come at please come at"), said, script)}
    assert "added words" in {f.check for f in checks.word_changes(f"{said} {said}", said, script)}
    assert "lost words" in {f.check for f in checks.word_changes(said.replace("Your appointment", "the"), said, script)}
    assert checks.word_changes(said, said.replace("Please come at ", ""), script) == []  # the plain take lost them


def test_laughter_is_not_a_loop():
    line = LINES["en-home"]
    assert checks.looped(line, "ha ha ha I waited all day and you never called") is None
    tamil = parse({"id": "x", "language": "ta-IN", "text": "நாளைக்கு வாங்க 5000."})
    assert checks.looped(tamil, "ஹா ஹா ஹா நாளைக்கு வாங்க") is None
    assert checks.looped(tamil, "நாளைக்கு நாளைக்கு நாளைக்கு வாங்க") == "நாளைக்கு"
    assert checks.looped(tamil, "நாளைக்கு வாங்க அஞ்சு பூஜ்ஜியம் பூஜ்ஜியம் பூஜ்ஜியம்") is None  # those zeros are in the script
    assert checks.looped(tamil, "நாளைக்கு வாங்க ஏழு ஏழு ஏழு ஏழு") == "ஏழு"


def clip(text, transcript, **more):
    sound = {"seconds": 2.0, "end": -40, "gap": 0.1, "lead": 0.1, "tail": 0.1, "clipped": 0, "loudness": -20, "pitch": 180}
    line = parse({"id": "x", "language": "en-IN", "text": text})
    return SimpleNamespace(line=line, transcript=transcript, facts=[], meaning=0.1, variant=SimpleNamespace(family="nothing"),
                           sound=sound | more.pop("sound", {}), **more)


@pytest.mark.parametrize("text", ["…", "...", "<mood>…</mood>", "[noise] .", "{noise}…"])
def test_nothing_to_say(text):
    name = "speaks when there is nothing to say"
    silence = {"empty": True}
    quiet = {"lead": 2.0, "tail": 3.0, "gap": 2.5, "end": -5}
    for heard, sound in ((None, silence), ("", quiet), ("ஹா ஹா", {}), ("hmm", quiet), ("…", {})):
        assert checks.clip_flags(clip(text, heard, sound=sound).line, clip(text, heard, sound=sound), []) == []
    for heard in ("thank you for watching", "நன்றி", "5"):
        assert [f.check for f in checks.clip_flags(clip(text, heard).line, clip(text, heard), [])] == [name]
        assert checks.twin_flags(clip(text, heard), clip(text, ""), "") == []
    assert [f.check for f in checks.clip_flags(clip("Hello.", None).line, clip("Hello.", None, sound=silence), [])] == ["no speech"]


def test_extra_words_only_when_nothing_else_explains_them():
    one = clip("Come home now.", "Come home now okay", extra=0.95)
    one.variant = SimpleNamespace(control=lambda: None)
    one.meaning = 0.9
    assert [f.check for f in checks.clip_flags(one.line, one, [])] == ["extra words"]
    one.transcript = "sad come home now"
    assert [f.check for f in checks.clip_flags(one.line, one, ["sad"])] == ["direction read aloud"]
    one.extra, one.transcript = 0.13, "Come home now"
    assert checks.clip_flags(one.line, one, []) == []
    one.extra, one.transcript = 0.95, "Come home now okay"
    one.variant = SimpleNamespace(control=lambda: "plain")  # compared word by word with its plain take instead
    assert checks.clip_flags(one.line, one, []) == []


def test_hidden_digits_are_not_a_loop():
    """Card numbers are often written XXXX4417. Saying each X is right, and every script spells it its own way."""
    line = SimpleNamespace(text="ನಿಮ್ಮ ಕಾರ್ಡ್ XXXX4417.")
    assert checks.looped(line, "ನಿಮ್ಮ ಕಾರ್ಡ್ ಎಕ್ಸ್ ಎಕ್ಸ್ ಎಕ್ಸ್ ಎಕ್ಸ್ ಫೋರ್ ಫೋರ್ ಒನ್ ಸೆವೆನ್") is None
    assert checks.looped(line, "ನಿಮ್ಮ ಕಾರ್ಡ್ " + "ಎಕ್ಸ್ " * 9 + "ಫೋರ್") is not None      # far more than were written
    assert checks.looped(line, "ನಿಮ್ಮ ನಿಮ್ಮ ನಿಮ್ಮ ನಿಮ್ಮ ನಿಮ್ಮ ನಿಮ್ಮ ಕಾರ್ಡ್") is not None
    assert checks.looped(SimpleNamespace(text="ನಿಮ್ಮ ಕಾರ್ಡ್ ಇಲ್ಲಿದೆ."), "ನಿಮ್ಮ ಕಾರ್ಡ್ ಕಾರ್ಡ್ ಕಾರ್ಡ್ ಕಾರ್ಡ್") is not None
