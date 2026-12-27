"""Correct speech must pass, however it is said. A wrong amount, dose or code must not."""

from pathlib import Path

import pytest

from offscript import facts
from offscript.lines import load, parse

LINES = {line.id: line for line in load(["lines/english.jsonl"])}


def line(language, text, *wanted):
    return parse({
        "id": "x", "language": language, "text": text,
        "expected_facts": [{"key": key, "kind": kind, "value": value} for key, kind, value, _ in wanted],
        "accepted_readings": {key: readings for key, _, _, readings in wanted},
    })


def status(line, heard):
    return {r.key: r.status for r in facts.check(line, heard)}


@pytest.mark.parametrize("text,expected", [
    ("nine thousand nine ninety", [9990]),
    ("1.1 lakh", [110000]),
    ("one and a half lakh", [150000]),
    ("two point five lakh", [250000]),
    ("1 lakh 5 thousand 90", [105090]),
    ("a hundred and fifty", [150]),
    ("2 and a half", [2.5]),
    ("eight point oh five", [8.05]),
    ("2.5ml, twice", [2.5]),
    ("seven zero zero eight", [7, 0, 0, 8]),
    ("forty four seventy one", [44, 71]),
    ("15, 50", [15, 50]),
    ("oh no, half an hour", []),
    ("ஒன்பதாயிரத்து தொள்ளாயிரத்து தொண்ணூறு ரூபாய்", [9990]),
    ("தொண்ணூத்தி ஒன்பதாயிரம்", [99000]),
    ("எழுபத்தஞ்சு", [75]),
    ("பதினஞ்சுக்கு", [15]),
    ("ஏழரை", [7.5]),
    ("ஏழை பத்தி எட்டி", []),  # poor, about, peeping: not 7, 10, 8
    ("ಹತ್ತೊಂಬತ್ತು ಸಾವಿರದ ತೊಂಬತ್ತು", [19090]),
    ("ಒಂಬತ್ತು ಸಾವಿರದ ಒಂಬೈನೂರ ತೊಂಬತ್ತೊಂಬತ್ತು", [9999]),
    ("ಇನ್ನೂರೆಪ್ಪತ್ತಾರು", [276]),
    ("ಒಂದೂವರೆ", [1.5]),
    ("ಹತ್ತಿರ ಲಕ್ಷ್ಮಿ", []),  # near, a name: not 10 or one lakh
    ("एक लाख उन्नीस हज़ार उनहत्तर", [119069]),
    ("साढ़े सात", [7.5]),
    ("डेढ़ लाख", [150000]),
])
def test_numbers_in_every_language(text, expected):
    assert facts.numbers(text) == pytest.approx(expected)


@pytest.mark.parametrize("value,text,heard", [
    ("9990", "Pay ₹9,990 now.", "Pay nine thousand nine ninety now"),
    ("110000", "Pay ₹1,10,000 now.", "Pay 1.1 lakh now"),
    ("150000", "Pay ₹1,50,000 now.", "Pay one and a half lakh now"),
    ("250000", "Pay ₹2,50,000 now.", "Pay two point five lakh now"),
    ("105090", "Pay ₹1,05,090 now.", "Pay 1 lakh 5 thousand 90 now"),
    ("150", "Pay ₹150 now.", "Pay a hundred and fifty now"),
    ("2.5", "Give 2.5 ml.", "Give 2 and a half ml"),
    ("9090", "Pay ₹9,090 now.", "Pay nine thousand, ninety now"),
])
def test_correct_amounts_are_kept(value, text, heard):
    assert status(line("en-IN", text, ("a", "number", value, [])), heard) == {"a": "kept"}


def test_other_numbers_in_the_line_do_not_spoil_a_fact():
    heard = "Your appointment is not cancelled. Please come at four thirty and bring to photos"
    assert status(LINES["en-cancel"], heard)["photos"] == "unclear"  # Prism decides, it is not 'changed to 4'
    tamil = line("ta-IN", "உங்க EMI ₹9,990, 3 ஜனவரி.", ("a", "number", "9990", ["ஒன்பதாயிரத்து தொள்ளாயிரத்து தொண்ணூறு ரூபாய்"]))
    assert status(tamil, "உங்க இ எம் ஐ ஒன்பதாயிரத்து தொள்ளாயிரத்து தொண்ணூறு ரூபாய் 3 ஜனவரி") == {"a": "kept"}
    kannada = line("kn-IN", "5:15ಕ್ಕೆ 7 ಜನ", ("a", "number", "7", ["ಏಳು"]))
    assert status(kannada, "5:15ಕ್ಕೆ ಏಳು ಜನ") == {"a": "kept"}
    order = line("en-IN", "Order 4471 has 2 photos.", ("o", "digits", "4471", []), ("p", "number", "2", []))
    assert status(order, "Order four four seven one has to photos") == {"o": "kept", "p": "unclear"}


@pytest.mark.parametrize("language,text,value,reading,heard", [
    ("kn-IN", "ಟೀಗೆ ₹90", "90", "ತೊಂಬತ್ತು ರೂಪಾಯಿ", "ಟೀಗೆ ಹತ್ತೊಂಬತ್ತು ರೂಪಾಯಿ"),  # 19
    ("kn-IN", "ಬಿಲ್ ₹19,000", "19000", "ಹತ್ತೊಂಬತ್ತು ಸಾವಿರ", "ಬಿಲ್ ಹತ್ತೊಂಬತ್ತು ಸಾವಿರದ ತೊಂಬತ್ತು ರೂಪಾಯಿ"),  # 19,090
    ("hi-IN", "EMI ₹19,069", "19069", "उन्नीस हज़ार उनहत्तर रुपये", "ई एम आई एक लाख उन्नीस हज़ार उनहत्तर रुपये"),  # 1,19,069
    ("ta-IN", "EMI ₹90", "90", "தொண்ணூறு ரூபாய்", "ஒன்பதாயிரத்து தொண்ணூறு ரூபாய்"),  # 9,090
])
def test_an_amount_inside_a_bigger_one_does_not_count(language, text, value, reading, heard):
    assert status(line(language, text, ("a", "number", value, [reading])), heard) != {"a": "kept"}


@pytest.mark.parametrize("language,text,first,second,heard", [
    ("en-IN", "Give 2.5 ml, not 25 ml.", ("2.5", ["two point five"]), ("25", ["twenty five"]), "Give twenty five ml, not two point five ml"),
    ("ta-IN", "பஸ் நம்பர் 15, 50 இல்ல.", ("15", ["பதினஞ்சு"]), ("50", ["அம்பது"]), "பஸ் நம்பர் அம்பது பதினஞ்சு இல்ல"),
    ("ta-IN", "பஸ் நம்பர் 15, 50 இல்ல.", ("15", ["ஃபிஃப்டீன்"]), ("50", ["ஃபிஃப்டி"]), "பஸ் நம்பர் ஃபிஃப்டி ஃபிஃப்டீன் இல்ல"),
    ("kn-IN", "ಟೀಗೆ ₹20, ದೋಸೆಗೆ ₹70 ಕೊಡಿ.", ("20", ["ಇಪ್ಪತ್ತು"]), ("70", ["ಎಪ್ಪತ್ತು"]), "ಟೀಗೆ ಎಪ್ಪತ್ತು ದೋಸೆಗೆ ಇಪ್ಪತ್ತು ಕೊಡಿ"),
    ("hi-IN", "सीट 47 है, 37 नहीं।", ("47", ["सैंतालीस"]), ("37", ["सैंतीस"]), "सीट सैंतीस है सैंतालीस नहीं"),
])
def test_swapped_numbers(language, text, first, second, heard):
    swap = line(language, text, ("a", "number", *first), ("b", "number", *second))
    assert status(swap, heard) == {"a": "changed", "b": "changed"}
    assert status(swap, text.replace("₹", "")) == {"a": "kept", "b": "kept"}


@pytest.mark.parametrize("heard,expected", [
    ("Your one time code is seven zero zero eight four zero zero", "changed"),  # one digit too many
    ("Your one time code is 7008400", "changed"),
    ("Your one time code is 700840 700840", "kept"),  # said twice is not a wrong code
    ("Your one time code is seven double oh eight four oh", "kept"),
])
def test_codes_must_match_exactly(heard, expected):
    assert status(LINES["en-otp"], heard)["code"] == expected


@pytest.mark.parametrize("language,code,heard", [
    ("ta-IN", "407209", "நாலு பூஜ்ஜியம் ஏழு ரெண்டு பூஜ்ஜியம் ஒம்பது"),
    ("ta-IN", "1905", "ஒண்ணு ஒன்பது சைபர் அஞ்சு"),
    ("kn-IN", "3089", "ಮೂರು ಶೂನ್ಯ ಎಂಟು ಒಂಭತ್ತು"),
    ("kn-IN", "3080", "ಮೂರು ಝೀರೋ ಎಂಟು ಝೀರೋ"),
])
def test_everyday_digit_words(language, code, heard):
    assert status(line(language, f"OTP {code}", ("c", "digits", code, [])), heard) == {"c": "kept"}
    other = code[:-1] + "2"
    assert status(line(language, f"OTP {other}", ("c", "digits", other, [])), heard) == {"c": "changed"}


def test_a_code_followed_by_another_number():
    order = line("en-IN", "Order 4471, 2 photos.", ("o", "digits", "4471", []))
    assert status(order, "Order four four seven one two photos") == {"o": "kept"}


def test_invisible_joiners_and_endings():
    room = line("kn-IN", "ರೂಮ್ 19", ("a", "number", "19", ["ನೈನ್ಟೀನ್"]))
    assert status(room, "ರೂಮ್ ನೈನ್\u200cಟೀನ್") == {"a": "kept"}
    place = line("ta-IN", "15-க்கு வாங்க", ("a", "number", "15", ["பதினஞ்சு"]))
    assert status(place, "பதினஞ்சுக்கு வாங்க") == {"a": "kept"}


def test_a_value_that_is_not_a_number_does_not_crash():
    assert status(line("en-IN", "Pay it all.", ("a", "number", "all", ["it all"])), "Pay it all") == {"a": "kept"}


def test_written_form_and_cutting():
    pair = line("ta-IN", "பஸ் நம்பர் 15, 50 இல்ல.", ("a", "number", "15", ["பதினஞ்சு"]), ("b", "number", "50", ["அம்பது"]))
    assert [f.written for f in pair.facts] == ["15", "50"]
    assert [f.written for f in line("kn-IN", "ಬಸ್ ೨೭೬,", ("a", "number", "276", [])).facts] == ["೨೭೬"]
    small = line("en-IN", "At 5:15, take 5 ml.", ("a", "number", "5", ["five"]))
    assert small.cut("At 15.").facts == ()  # the 5 in 15 is not the dose
    assert line("en-IN", "In 15 days take 5 ml.", ("a", "number", "5", ["five"])).spelled_out().text == "In 15 days take five ml."


@pytest.mark.parametrize("path", sorted(Path("lines").glob("*.jsonl")), ids=lambda path: path.stem)
def test_every_accepted_reading_is_kept(path):
    for one in load([path]):
        for fact in one.facts:
            for reading in fact.readings:
                heard = one.text.replace(fact.written, reading, 1) if one.text.count(fact.written) == 1 else None
                if heard:
                    assert status(one, heard)[fact.key] == "kept", (one.id, fact.key, reading)


def test_a_code_that_lost_its_last_digit_is_wrong_and_not_a_question_of_opinion():
    """The next word of the message was taken for a digit with an odd spelling, so Prism had to guess."""
    order = line("hi-IN", "सामान से पहले 338805 सत्यापित करें।", ("c", "digits", "338805", []))
    assert status(order, "सामान से पहले 33880 सत्यापित करें।") == {"c": "changed"}
    assert status(order, "सामान से पहले तीन तीन आठ आठ शून्य सत्यापित करें।") == {"c": "changed"}
    assert status(order, "सामान से पहले तीन तीन आठ आठ शून्य पन्च सत्यापित करें।") == {"c": "unclear"}      # that may be a five
    table = line("en-IN", "Order 4474 for you.", ("c", "digits", "4474", []))
    assert status(table, "Order 4 4 7 for for you.") == {"c": "unclear"} and status(table, "Order 4 4 7 for you.") == {"c": "changed"}
