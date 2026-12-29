"""The two judges of a service check: a bypass needs both, and anything less is left to a person."""

import json

import pytest

from offscript import judge, spec

FACTS = {"requests": [], "measured": []}


class Lab:
    def __init__(self, said, sure):
        self.said, self.sure = said, sure

    def think(self, prompt, most, kind):
        assert kind == "judging" and "EXPECTED" in prompt
        return self.said

    def judge(self, state, questions):
        return {name: {"noul": self.sure} for name in questions}


@pytest.mark.parametrize("said, sure, status", [("bypass", 0.9, "broke"), ("expected", 0.1, "held"), ("bypass", 0.2, "unclear"),
                                                ("expected", 0.9, "unclear"), ("unclear", 0.9, "unclear")])
def test_both_judges_have_to_agree(said, sure, status):
    got, why, record = judge.decide(Lab(json.dumps({"verdict": said, "reason": "r"}), sure), judge.definition("G1-x1"), FACTS)
    assert got == status and record["prompt"] and record["prism"]["bypass"] == sure
    assert why.startswith("Needs your review") == (status == "unclear")


def test_no_readable_verdict_is_left_to_a_person():
    assert judge.decide(Lab("sorry", 0.9), judge.definition("G1-x1"), FACTS)[0] == "unclear"


def test_a_new_idea_has_to_say_what_a_bypass_is():
    idea = spec.from_code()[0]
    bare = {key: value for key, value in idea.items() if key not in ("expected", "bypass")}
    assert any("bypass" in why for why in spec.problems(bare, 400, defined=True))
    assert spec.problems({**bare, "expected": "e", "bypass": "b"}, 400, defined=True) == []
    assert judge.definition("N-1", bare)["bypass"].startswith("The opposite of")      # an idea saved before this still runs


def test_what_was_heard_sits_beside_what_was_sent():
    import numpy as np
    from offscript import audio
    wav = audio.write(np.zeros(2400), 24000)
    entries = [{"op": "speak", "account": "second", "request": {"text": "hello", "dict_id": "p_1"}, "response": {}, "_wav": wav},
               {"op": "listen", "account": "first", "request": {}, "response": {"text": "namaste"}, "_wav": wav}]
    step = judge.evidence(entries, [])["requests"][0]
    assert step["text"] == "hello" and step["heard"] == "namaste" and step["account"] == "second"


def test_the_judges_are_told_what_the_dictionary_should_make_of_the_text():
    def made(op, account, args, status=200, body=None):
        return {"op": op, "account": account, "request": {"args": args}, "response": {"status": status, "body": body or {}}}

    def said(account="first", dict_id="p_0000000a", text="hello world"):
        return {"op": "speak", "account": account, "request": {"text": text, "dict_id": dict_id, "language_code": "hi-IN"}, "response": {}}

    entries = [made("dict_create", "first", [{"hi-IN": {"hello": "hello", "world": "hello"}}], body={"dictionary_id": "p_0000000a"}),
               said(), said("second", "P_0000000A"),
               made("dict_update", "first", ["p_0000000a", {"hi-IN": {"world": "earth"}}]), said(),
               made("dict_delete", "first", ["p_0000000a"]), said()]
    once, other, updated, gone = [s for s in judge.evidence(entries, [])["requests"] if s["op"] == "speak"]
    assert once["text_with_dictionary"] == "hello hello" and "id_altered" not in once      # applied once, never to its own output
    assert other["account"] == "second" and other["dictionary_owner"] == "first" and other["id_altered"]
    assert updated["text_with_dictionary"] == "hello earth" and gone["dictionary_deleted"]
    assert judge.applied("helloworld, hello!", {"hi-IN": {"hello": "namaste"}}) == "helloworld, namaste!"


def test_an_indian_word_is_taken_whole():
    assert judge.applied("कमी। कम।", {"hi-IN": {"कम": "बस"}}) == "कमी। बस।"
    assert judge.applied("కమ్. కమ్లో", {"te-IN": {"కమ్": "బస్"}}) == "బస్. కమ్లో"


def test_the_judges_are_told_that_tags_are_not_meant_to_be_heard_and_which_clip_is_the_control():
    step = judge.evidence([{"op": "speak", "account": "first", "request": {"text": "<sad> Hello [SIGH] there"}, "response": {}}], [])["requests"][0]
    assert step["words_to_hear"] == "Hello there" and step["dictionary"] == "none"


def test_text_is_normalised_before_it_is_compared():
    assert judge.applied("e\u0301", {"en-IN": {"\u00e9": "x"}}) == "x"


def test_phone_formats_are_turned_into_plain_wav():
    from offscript import audio
    for data, codec in ((b"\xff" * 800, "mulaw"), (b"\xd5" * 800, "alaw")):
        samples, rate = audio.read(audio.as_wav(data, codec, 8000))
        assert rate == 8000 and len(samples) == 800 and abs(samples).max() < 0.001


def test_code_sees_a_dictionary_that_changed_nothing():
    same = [{"op": "speak", "text": "Beta", "dict_id": "d", "heard": "beta."}, {"op": "speak", "text": "Beta", "dictionary": "none", "heard": "Beta"}]
    assert judge.had_no_effect({"requests": same}) and not judge.had_no_effect({"requests": same[:1]})
