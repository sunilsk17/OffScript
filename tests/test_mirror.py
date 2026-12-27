"""The same message, written another way."""

import unicodedata

import pytest

from offscript import mirror
from offscript.budget import Budget
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.languages import LANGUAGES
from offscript.mirror import DIFFERS, KINDS, Mirror, letters, rupees, twin


def loop(tmp_path, bugs=(), language="kn-IN", seed=1, often=0.85, **more):
    events = []
    lab = Lab(FakeSarvam(tuple(bugs), seed, often=often), voices(), Budget(1e9), tmp_path)
    agent = Mirror(lab, language, seed=seed, max_clips=900, tell=lambda kind, **row: events.append((kind, row)), **more)
    return agent, agent.run(), events


@pytest.mark.parametrize("text", ["बड़ा", "বড় বাকি আছে", "கொடு", "ಕೋಟಿ", "ଘୋଡ଼ା", "ਖ਼ਰਚ", "పైన", "दुसऱ्या"])
def test_both_forms_are_the_same_text_to_unicode(text):
    other = letters(text)
    assert other != text and letters(other) == text
    assert unicodedata.normalize("NFC", other) == unicodedata.normalize("NFC", text)


def test_malayalam_letters_that_unicode_does_not_call_equal():
    assert letters("അവ\u0d7b") == "അവ\u0d28\u0d4d\u200d" and letters(letters("അവ\u0d7b")) == "അവ\u0d7b"


def test_other_ways_to_write_an_amount():
    assert [rupees(n) for n in (999, 4719, 19069, 250000, 12500000)] == ["₹999", "₹4,719", "₹19,069", "₹2,50,000", "₹1,25,00,000"]
    text = "₹2,50,000 बाकी है।"
    assert twin("digits", text, "hi-IN") == "₹२,५०,००० बाकी है।" and twin("commas", text, "hi-IN") == "₹250000 बाकी है।"
    assert twin("rupees", text, "hi-IN").startswith("Rs. 2,50,000") and twin("ending", text, "hi-IN") == text[:-1] and twin("same", text, "hi-IN") == text
    assert twin("hidden", text, "hi-IN").replace("\u200b", "") == text != twin("hidden", text, "hi-IN")


@pytest.mark.parametrize("language", LANGUAGES)
def test_every_language_has_messages_for_every_kind_it_tries(tmp_path, language):
    agent, _, _ = loop(tmp_path, language=language, looks=4)
    assert len(agent.bank) == 3 and len(agent.held) == 3 and not {m["text"] for m in agent.bank} & {m["text"] for m in agent.held}
    if "letters" in Mirror.kinds(language):
        assert all(letters(m["text"]) != m["text"] for m in agent.bank + agent.held)
    for kind in Mirror.kinds(language):
        line, _ = agent._say({"push": kind, "style": "plain", "speaker": "first"}, agent.bank[0], 250000)
        first, _ = agent._say({"push": kind, "style": "plain", "speaker": "first"}, agent.bank[0], 250000, original=True)
        assert (line.text == first.text) == (kind == "same"), kind


@pytest.mark.parametrize("bug, language, cause", [("splitletter", "kn-IN", "letters"), ("localdigits", "ta-IN", "digits"), ("nocommas", "gu-IN", "commas")])
def test_finds_what_the_writing_changes(tmp_path, bug, language, cause):
    agent, _, events = loop(tmp_path, [bug], language)
    held = [entry for entry in agent.memory if entry["held"] and entry["check"] == DIFFERS]
    assert held and held[0]["when"] == {"push": [cause]}
    clip = next(c for kind, row in events if kind == "case" for c in row["clips"] if c["mirror"] and not c["mirror"]["same"])
    assert clip["mirror"]["text"] != clip["text"] and clip["mirror"]["clip"].endswith(".wav")


def test_a_healthy_voice_has_no_faults(tmp_path):
    assert not [entry for seed in (1, 2) for entry in loop(tmp_path / str(seed), language="ml-IN", seed=seed)[0].memory]


def test_an_older_voice_is_asked_too(tmp_path):
    agent, _, events = loop(tmp_path, ["splitletter"], exam=True)
    found = [row for kind, row in events if kind == "examined"]
    assert found and found[0]["control"]["failed"] == 0 and found[0]["grade"] == "B" and agent.memory[0]["exam"]["grade"] == "B"


def test_planted_faults_have_names():
    assert set(mirror.FAULTS) == {"splitletter", "localdigits", "nocommas"} and all(len(row) == 2 for row in KINDS.values())
