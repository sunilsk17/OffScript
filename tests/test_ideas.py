import re
from types import SimpleNamespace

from offscript import ideas
from offscript.lines import parse


def seed_line(language):
    return parse({"id": "x", "language": language, "text": "seed", "expected_facts": [], "accepted_readings": {}})


def lab(*answers):
    asked, left = [], list(answers)

    def think(prompt):
        asked.append(prompt)
        written = re.search(r"must contain (.+?) written exactly", prompt)[1]
        return (left.pop(0) if left else "").replace("@", written)

    return SimpleNamespace(think=think, asked=asked)


def test_keeps_good_sentences_with_the_number_we_chose():
    fake = lab("1. Please pay @ at the desk.\n2. The total is @ today.\nWORDS: some words")
    lines = ideas.new_lines(fake, [seed_line("en-IN")], [], 2, log=lambda *_: None)
    assert [len(line.facts) for line in lines] == [1, 1]
    for line in lines:
        fact = line.facts[0]
        assert fact.written in line.text and fact.written.replace(",", "") == fact.value
        assert "some words" in fact.readings
    assert len(fake.asked) == 1


def test_throws_away_anything_unsafe_or_wrong():
    rows = ["1. No number here at all.", "2. Pay @ and also 77 more.", "3. Say {angry} @ right now.", "4. Pay <b>@</b> now please.",
            "5. ஐயா @ கொடுங்க இப்போ.", "6. @", ""]
    good, spoken, thrown = ideas.read("\n".join(rows).replace("@", "₹350"), "en-IN", "₹350")
    assert good == [] and spoken == [] and thrown == 6


def test_spoken_words_must_be_words_in_the_right_language():
    for bad in ("WORDS: 350", "WORDS: ...", "WORDS:", "WORDS: three hundred and fifty"):
        assert ideas.read(bad, "ta-IN", "₹350")[1] == []
    assert ideas.read("WORDS: முன்னூற்று ஐம்பது.", "ta-IN", "₹350")[1] == ["முன்னூற்று ஐம்பது"]


def test_an_empty_answer_is_asked_again_once_and_then_given_up():
    fake = lab("", "")
    assert ideas.new_lines(fake, [seed_line("kn-IN")], [], 3, log=lambda *_: None) == []
    assert len(fake.asked) == 2


def test_lines_are_shared_between_languages_and_unknown_ones_are_skipped():
    fake = lab(*["1. இன்னைக்கு @ கொடுங்க.\n1. Please pay @ at the desk.\nWORDS: x"] * 6)
    lines = ideas.new_lines(fake, [seed_line(x) for x in ("ta-IN", "en-IN", "xx-XX")], [], 2, log=lambda *_: None)
    assert sorted(line.language for line in lines) == ["en-IN", "ta-IN"]
    assert len({line.id for line in lines}) == 2
