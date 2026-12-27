"""The digit explainer: planted rules on a pretend ear, then the whole loop on the pretend voice."""

import json
import random

import pytest

from offscript import digits
from offscript.budget import Budget
from offscript.explore import Explorer
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.notebook import Notebook

PLANTED = {
    "tens word": lambda n: n % 10 == 0 and n // 100 % 10 != 0 and n // 10 % 10 not in (0, 2, 6),
    "ends in 7 or 9": lambda n: n % 10 in (7, 9),
    "ends in 90": lambda n: n % 100 == 90,
    "thousands 9": lambda n: n // 1000 % 10 == 9,
    "teens of hundreds": lambda n: n // 10 % 10 == 1,
}


@pytest.mark.parametrize("name", PLANTED)
def test_a_steady_rule_is_found_and_holds_on_amounts_nobody_tried(name):
    wrong = PLANTED[name]
    failing = next(n for n in (4790, 9919, 9997, 4713) if wrong(n))
    result = digits.explain(failing, lambda n: wrong(n))
    assert result["held"], result
    luck = random.Random(1)
    unseen = [luck.randint(1000, 99999) for _ in range(2000)]
    assert sum(digits.fits(result["rule"], n) == wrong(n) for n in unseen) >= 1900


def test_a_rule_that_is_not_about_single_digits_is_not_claimed():
    wrong = lambda n: sum(map(int, str(n))) % 3 == 0
    result = digits.explain(4790, wrong)
    assert not result.get("held")


@pytest.mark.parametrize("seed", range(20))
def test_a_fault_that_comes_and_goes_is_rarely_claimed(seed):
    luck = random.Random(seed)
    result = digits.explain(4790, lambda n: PLANTED["tens word"](n) and luck.random() < 0.5, random.Random(seed))
    assert not result.get("held")


def test_a_listener_that_hears_everything_wrong_gets_no_rule():
    assert digits.explain(4790, lambda n: True)["claim"] is None


def test_fixes_are_counted_and_the_sealed_amounts_are_new():
    wrong, seen = PLANTED["tens word"], []
    result = digits.explain(4790, lambda n: seen.append(n) or wrong(n), words_twin=lambda n: False, clean_twin=wrong)
    assert result["fixes"] == {"words": {"right": 4, "of": 4}, "number cleaning": {"right": 0, "of": 4}}
    swapped = set(result["tried"])
    assert not swapped & {str(row["number"]) for row in result["rows"]}


def test_amounts_are_written_the_indian_way():
    assert [digits.indian(n) for n in (47, 4790, 19069, 150000, 12345678)] == ["47", "4,790", "19,069", "1,50,000", "1,23,45,678"]
    assert all(digits.labels(n)["length"] == len(str(n)) for n in range(1, 200000, 997))


def test_the_loop_proves_the_digit_rule_on_the_pretend_voice(tmp_path, monkeypatch):
    monkeypatch.setitem(digits.SUSPECTS, "hi-IN", [4790])
    events = []
    api = FakeSarvam(("tens",), often=1.0)
    lab = Lab(api, voices(), Budget(100), tmp_path)
    notes = Notebook("pretend")
    agent = Explorer(lab, "hi-IN", "payment", tell=lambda kind, **more: events.append((kind, more)), notes=notes, finds=1)
    agent.run()
    entry = next(e for e in agent.memory if e.get("digits"))
    assert entry["held"] and entry["right"] == 8, entry
    assert "tens digit" in entry["says"] and "last digit is 0" in entry["says"]
    json.dumps([more for _, more in events], default=str)
    from offscript.explore import again
    assert again(agent, entry, 1)["verdict"] == "still there"
    assert Notebook("pretend", json.loads(json.dumps(notes.dump()))).suspects("hi-IN") == notes.suspects("hi-IN")


def test_words_and_number_cleaning_are_tried_as_fixes(tmp_path, monkeypatch):
    monkeypatch.setitem(digits.SUSPECTS, "hi-IN", [4790])
    spelt = {}
    lab = Lab(FakeSarvam(("tens",), often=1.0), voices(), Budget(100), tmp_path)
    agent = Explorer(lab, "hi-IN", "payment", finds=1)
    monkeypatch.setattr(agent, "in_words_of", lambda n: spelt.setdefault(n, None))
    agent.run()
    assert spelt, "every failing sealed amount is offered to the writer"
    facts = dict(agent.memory[0]["facts"])
    assert facts["With number cleaning"] == "0 of 4 came out right"


def test_every_saved_fault_is_said_again_after_a_model_update(tmp_path, monkeypatch):
    """The saved form has been through JSON, as it has in the browser, where 1.0 comes back as 1."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent / "live"))
    import bridge
    from offscript.explore import Refused  # noqa: F401
    monkeypatch.setitem(digits.SUSPECTS, "hi-IN", [4790])
    agent = Explorer(Lab(FakeSarvam(("tens",), often=1.0), voices(), Budget(100), tmp_path / "1"), "hi-IN", "payment", finds=1)
    agent.run()
    entry = json.loads(json.dumps(agent.memory[0]).replace("1.0", "1"))
    item = {"run": "a", "index": 0, "goal": "mistakes", "language": "hi-IN", "scene": "payment", "entry": entry}
    for bugs, verdict in ((("tens",), "still there"), ((), "looks fixed")):
        told = []
        bridge.recheck_each(Lab(FakeSarvam(bugs, often=1.0), voices(), Budget(100), tmp_path / verdict), [item], lambda **more: told.append(more))
        assert told[0]["verdict"] == verdict and told[-1]["done"], told
    told = []
    bridge.recheck_each(Lab(FakeSarvam(()), voices(), Budget(100), tmp_path / "3"), [{**item, "goal": "feelings", "entry": {**entry, "digits": False}}], lambda **more: told.append(more))
    assert told[0]["verdict"] == "cannot rerun here"
