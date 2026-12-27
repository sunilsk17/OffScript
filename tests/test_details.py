"""Dates, times, doses and the rest: one right answer each, said in many ways."""

import json

import pytest

from offscript import details, facts, focus
from offscript.budget import Budget
from offscript.details import CARRIERS, FAULTS, KINDS, MONTHS, Details, aloud, expected, usable, with_facts
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.languages import LANGUAGES
from offscript.lines import parse
from offscript.limits import summary


def agent(folder, bugs=(), language="ta-IN", seed=3, **more):
    return Details(Lab(FakeSarvam(bugs, seed, often=0.85, acts=True, says=aloud), voices(), Budget(1e9), folder), language, seed=seed, **more)


def status(kind, detail, heard, language="en-IN"):
    line = with_facts(parse({"id": "x", "language": language, "text": f"Please note this: {detail}."}), expected(kind, detail, language), detail)
    return [r.status for r in facts.check(line, heard)]


@pytest.mark.parametrize("kind, detail, heard, wanted", [
    ("date", "12/08/2026", "please note this 12 August 2026", ["kept"]),
    ("date", "12/08/2026", "please note this twelfth of august twenty twenty six", ["kept"]),
    ("date", "12/08/2026", "please note this December 8 2026", ["changed"]),
    ("date", "12/08/2026", "please note this 12 August 2025", ["changed"]),
    ("date", "12/08/2026", "please note this", ["unclear"]),
    ("clock", "8:30 PM", "eight thirty p m", ["kept", "kept"]), ("clock", "8:30 PM", "half past", ["unclear", "unclear"]), ("clock", "8:30 PM", "nine thirty p m", ["changed", "kept"]),
    ("clock", "8:30 PM", "eight thirty", ["kept", "changed"]), ("clock", "8:30 PM", "eight thirty a m", ["kept", "changed"]), ("clock", "8:30 PM", "eight thirty at night", ["kept", "kept"]),
    ("clock", "10:15 AM", "ten fifteen in the morning", ["kept", "kept"]), ("clock", "10:15 AM", "ten fifteen in the evening", ["kept", "changed"]), ("clock", "10:15 AM", "I am free at ten fifteen", ["kept", "changed"]),
    ("railway", "20:45", "eight forty five", ["kept", "changed"]), ("railway", "20:45", "twenty forty five", ["kept", "kept"]), ("railway", "20:45", "eight forty five p m", ["kept", "kept"]),
    ("dose", "2.5 mg", "two point five milligrams", ["kept"]), ("dose", "2.5 mg", "25 milligrams", ["changed"]),
    ("percent", "8.75%", "eight point seven five percent", ["kept"]), ("lakh", "₹1,25,000", "one lakh twenty five thousand rupees", ["kept"]),
    ("lakh", "₹1,25,000", "twelve thousand five hundred rupees", ["changed"]),
    ("phone", "90000 12345", "nine zero zero zero zero one two three four five", ["kept"]), ("phone", "90000 12345", "nine zero zero zero zero one two three four", ["changed"]),
    ("masked", "XXXX4417", "x x x x four four one seven", ["kept"]), ("range", "10-15", "ten to fifteen", ["kept", "kept"]),
    ("range", "10-15", "one zero one five", ["changed", "changed"]), ("range", "7-10", "seven one zero", ["kept", "changed"]), ("range", "3-5", "three five", ["kept", "kept"]),
    ("minus", "-5°C", "minus five degrees", ["kept", "kept"]), ("minus", "-5°C", "five degrees", ["unclear", "kept"])])
def test_right_wrong_and_cannot_tell(kind, detail, heard, wanted):
    assert status(kind, detail, heard) == wanted


@pytest.mark.parametrize("language, heard", [("hi-IN", "12 अगस्त 2026"), ("hi-IN", "बारह अगस्त दो हज़ार छब्बीस"), ("ta-IN", "12 ஆகஸ்ட் 2026"), ("kn-IN", "12 ಆಗಸ್ಟ್ 2026")])
def test_dates_in_other_languages(language, heard):
    assert status("date", "12/08/2026", heard, language) == ["kept"]


def test_decimals_and_english_digits_are_understood():
    assert status("dose", "2.5 mg", "ಎರಡು ದಶಾಂಶ ಐದು ಮಿಲಿಗ್ರಾಂ", "kn-IN") == ["kept"] and status("dose", "2.5 mg", "ಎರಡು ದಶಾಂಶ ಆರು ಮಿಲಿಗ್ರಾಂ", "kn-IN") != ["kept"]
    assert status("masked", "XXXX4417", "ಎಕ್ಸ್ ಎಕ್ಸ್ ಎಕ್ಸ್ ಎಕ್ಸ್ ಫೋರ್ ಫೋರ್ ಒನ್ ಸೆವೆನ್", "kn-IN") == ["kept"]
    assert status("masked", "XXXX4417", "எக்ஸ் எக்ஸ் எக்ஸ் எக்ஸ் ஃபோர் ஃபோர் ஒன் செவன்", "ta-IN") == ["kept"]


def test_a_symbol_beside_the_mark_would_be_doubled():
    assert usable("The offer is [X] for you today.", "en-IN") and not usable("The offer is [X]% for you today.", "en-IN") and not usable("It is [X]°C outside today.", "en-IN")


def test_half_past_eight_can_be_one_word():
    assert status("clock", "8:30 PM", "रात साढ़े आठ बजे", "hi-IN") == ["kept", "kept"] and status("clock", "8:30 PM", "இரவு எட்டரை மணிக்கு", "ta-IN") == ["kept", "kept"]
    assert status("clock", "8:30 PM", "साढ़े आठ बजे", "hi-IN") == ["kept", "changed"] and status("clock", "8:30 PM", "எட்டரை மணி", "ta-IN") == ["kept", "changed"]


LETTERS = {  # AM and PM the way a recogniser writes them, then a word for the morning, the evening and the night
    "en-IN": ("a.m.", "p.m.", "morning", "evening", "night"), "hi-IN": ("एएम", "पी एम", "सुबह", "शाम", "रात"), "mr-IN": ("ए.एम.", "पीएम", "सकाळी", "संध्याकाळी", "रात्री"),
    "bn-IN": ("এএম", "পি.এম.", "সকালে", "সন্ধ্যায়", "রাতে"), "gu-IN": ("એએમ", "પીએમ", "સવારે", "સાંજે", "રાત્રે"), "pa-IN": ("ਏ ਐਮ", "ਪੀਐਮ", "ਸਵੇਰੇ", "ਸ਼ਾਮ", "ਰਾਤ"),
    "od-IN": ("ଏଏମ୍", "ପି ଏମ୍", "ସକାଳେ", "ସନ୍ଧ୍ୟାରେ", "ରାତିରେ"), "ta-IN": ("ஏஎம்", "பி.எம்.", "காலையில்", "மாலை", "இரவு"), "te-IN": ("ఏఎం", "పి.యం.", "ఉదయం", "సాయంత్రం", "రాత్రి"),
    "kn-IN": ("ಎ ಎಂ", "ಪಿಎಂಗೆ", "ಬೆಳಿಗ್ಗೆ", "ಸಂಜೆ", "ರಾತ್ರಿ"), "ml-IN": ("എ എം", "പിഎം", "രാവിലെ", "വൈകുന്നേരം", "രാത്രി")}


@pytest.mark.parametrize("language", LANGUAGES)
def test_morning_or_evening_in_every_language(language):
    am, pm, morning, evening, night = LETTERS[language]
    half = lambda detail, heard: status("clock", detail, heard, language)[1]
    assert all(half("8:30 PM", f"8:30 {word}") == "kept" for word in (pm, evening, night, "PM")) and all(half("8:30 AM", f"{word} 8:30") == "kept" for word in (am, morning))
    assert all(half("8:30 PM", f"8:30 {word}") == "changed" for word in (am, morning, "")) and all(half("8:30 AM", f"8:30 {word}") == "changed" for word in (pm, evening, night, ""))
    assert not any(facts.day_parts(text.replace("[X]", ""), language) for text in CARRIERS[language])


def test_a_sentence_that_already_says_night_is_clear():
    line = with_facts(parse({"id": "x", "language": "en-IN", "text": "Good morning, the show at night is at 8:30 PM."}), expected("clock", "8:30 PM", "en-IN"), "8:30 PM")
    assert [r.status for r in facts.check(line, "good morning the show at night is at eight thirty")] == ["kept", "kept"]
    line = with_facts(parse({"id": "x", "language": "en-IN", "text": "Good morning, the show is at 8:30 PM."}), expected("clock", "8:30 PM", "en-IN"), "8:30 PM")
    assert facts.check(line, "good morning the show is at eight thirty")[1].heard == "the time, but not if it is morning or evening"


@pytest.mark.parametrize("language", LANGUAGES)
def test_a_healthy_voice_has_no_faults_in_any_language(tmp_path, language):
    x = agent(tmp_path, language=language, looks=60)
    assert x.run() == "looked everywhere" and not x.memory and not x.unexplained
    assert all(takes and not bad for takes, bad in summary(x).values()) and not any(r.status == "unclear" for _, c in x.heard for r in c.facts)


@pytest.mark.parametrize("bug, kinds, check", [("monthfirst", {"date"}, "fact:date"), ("nohalf", {"clock", "railway"}, "fact:time of day"), ("nominus", {"minus"}, "fact:minus"), ("nopoint", {"dose", "percent"}, "fact:amount"), ("shortphone", {"phone"}, "fact:number")])
def test_every_planted_fault_is_traced_to_its_cause(tmp_path, bug, kinds, check):
    x = agent(tmp_path, (bug,), language="hi-IN", looks=60)
    x.run()
    entry = next(e for e in x.memory if e["held"])
    assert entry["check"] == check and set(entry["when"]["push"]) == kinds


def test_every_language_is_complete():
    assert set(MONTHS) == set(CARRIERS) == set(details.MINUS) == set(LANGUAGES)
    assert all(len(names.split()) == 12 for names in MONTHS.values()) and all(usable(c, code) for code, rows in CARRIERS.items() for c in rows)
    assert all(len(row[2]) == 6 for row in KINDS.values()) and set(focus.DETAIL_WORDS) == set(KINDS) and set(FAULTS) == {"monthfirst", "nohalf", "nominus", "nopoint", "shortphone"}


def test_a_model_may_write_the_sentence_but_never_the_detail(tmp_path):
    rows = [{"test": 1, "say": "உங்கள் சந்திப்பு [X] அன்று உள்ளது.", "english": "Your visit is on [X]."}, {"test": 2, "say": "உங்கள் சந்திப்பு 5 மணிக்கு [X]."}, {"test": 3, "say": "no mark"}]
    x = agent(tmp_path, think=lambda prompt, most=500: json.dumps(rows), looks=4)
    x.prepare()
    tests = x.plan()
    assert [t["by"] for t in tests] == ["Sarvam 105B", "code", "code", "code"]
    clip = x.record(tests[0]["point"], 1, tests[0]["message"])[0]
    assert "[X]" not in clip.line.text + clip.english and clip.line.facts
