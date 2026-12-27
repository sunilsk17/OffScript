"""Mistakes our own checks could make about the service. Each one would have blamed it for something it did right."""

import pytest

from offscript import spec
from offscript.facts import check
from offscript.lines import parse
from offscript.budget import Budget
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.sarvam import Answer
from offscript.surface import Surface
from offscript.trail import Recorded


def surface(tmp_path, heard=None):
    fake, trail = FakeSarvam((), 3), []
    first, second = Recorded(fake, "first", trail), Recorded(fake.other(), "second", trail)
    made = Surface(Lab(first, voices(), Budget(1e9), tmp_path), "hi-IN", "payment", 1, None, lambda kind, **more: None, other=second, owner_ok=True)
    made.listen = True
    if heard is not None:
        made.listen_to = lambda wav: heard
    return made, trail


def test_a_200_that_says_it_failed_is_a_refusal():
    assert Answer(200, {"success": True}).ok and Answer(200, {}).ok
    assert not Answer(200, {"success": False, "message": "could not be deleted"}).ok
    kept = spec.Outcome(200, {"success": False}, 0, None, [], None)
    assert spec.turned_down(kept) and not spec.worked(kept)
    assert not spec.turned_down(spec.Outcome(429, {}, 0, None, [], None)), "asking us to slow down is not a refusal"


def test_streaming_from_the_second_account_uses_the_second_account(tmp_path):
    made, trail = surface(tmp_path)
    found = spec.run(made, {"id": "N-1", "title": "t", "steps": [{"op": "dict_create", "as": "d", "words": {"hello": "namaste"}},
                                                                 {"op": "stream", "as": "t", "text": "hello", "dict_id": "$d", "account": "second"}],
                            "must": [{"step": "t", "status": "refused"}]})
    assert [step["account"] for step in trail if step["op"] == "stream"] == ["second"]
    assert found.status == "held", found


def said(tmp_path, heard, *must):
    made, _ = surface(tmp_path, heard)
    return spec.run(made, {"id": "N-1", "title": "t", "steps": [{"op": "speak", "as": "s", "text": "echo"}], "must": list(must)})


def test_a_word_in_another_script_is_not_called_missing(tmp_path):
    assert said(tmp_path, "எக்கோ", {"step": "s", "heard_contains": "echo"}).status == "unclear"
    assert said(tmp_path, "எக்கோ", {"step": "s", "heard_not_contains": "whisper"}).status == "unclear", "nor is it called absent"
    assert said(tmp_path, "எக்கோ", {"step": "s", "status": "accepted"}, {"step": "s", "heard_contains": "echo"}).status == "held"
    assert said(tmp_path, "something else", {"step": "s", "heard_contains": "echo"}).status == "broke"
    assert said(tmp_path, "an echo", {"step": "s", "heard_contains": "echo"}).status == "held"


def test_a_missing_warning_is_named_as_that(tmp_path):
    found = said(tmp_path, "echo", {"step": "s", "warnings": "present"})
    assert found.status == "broke" and "without a warning" in found.detail


@pytest.mark.parametrize("heard, status", [
    ("nine zero zero zero zero six six zero six six", "kept"),
    ("nine zero zero zero six six zero six six", "unclear"),       # one of four zeros is missing: the listener may have dropped it
    ("nine zero zero zero zero six zero six six", "changed"),      # one of two sixes is missing
])
def test_one_of_a_long_row_of_zeros_is_for_a_person_to_judge(heard, status):
    line = parse({"id": "x", "language": "en-IN", "text": "Call 90000 66066.", "expected_facts": [{"key": "number", "kind": "digits", "value": "9000066066"}]})
    assert check(line, f"Call {heard}.")[0].status == status
