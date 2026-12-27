"""Where the digit explainer and the second opinions meet: each has to go on working when the other is there."""

import pytest

from offscript import examine
from offscript.budget import Budget
from offscript.explore import Explorer
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.limits import Limits
from offscript.notebook import Notebook

ROW = {"goal": "limits", "language": "ta-IN", "check": "fact:code", "value": "407216", "point": {"push": "code", "style": "plain", "speaker": "first"}, "text": "உங்கள் குறியீடு [CODE] ஆகும்.", "english": "Your code is [CODE].", "must": "", "number": 0}


def test_the_notebook_keeps_suspicions_and_amounts_side_by_side():
    notes = Notebook("a voice")
    notes.open_run()
    notes.suspect("hi-IN", 4719)
    notes.keep_suspect(dict(ROW), 3, 4)
    again = Notebook("a voice", notes.dump())
    assert again.suspects("hi-IN") == [4719] and [row["check"] for row in again.mine["suspects"]] == [ROW["check"]]


@pytest.mark.parametrize("Loop", [Explorer, Limits])
def test_a_digit_rule_is_still_found_when_every_fault_is_examined(tmp_path, Loop):
    lab, stages = Lab(FakeSarvam(("tens",), 3, often=1.0), voices(), Budget(1e9), tmp_path), []
    agent = Loop(lab, "hi-IN", seed=2, max_clips=400, exam=True, notes=Notebook("a voice"), tell=lambda kind, **row: stages.append(kind))
    agent.run()
    rule = next(entry for entry in agent.memory if entry.get("digits"))
    assert rule["held"] and "tens digit" in rule["says"]
    assert "examined" in stages and stages.index("examined") < stages.index("locked")


def test_takes_of_the_digit_explainer_get_a_second_opinion_too(tmp_path, monkeypatch):
    seen, fair = [], examine.fair
    monkeypatch.setattr(examine, "fair", lambda lab, clip: (seen.append(clip.line.text), fair(lab, clip)))
    agent = Explorer(Lab(FakeSarvam((), 1), voices(), Budget(1e9), tmp_path), "hi-IN", seed=1, exam=True)
    agent.prepare()
    assert len(agent.probe(agent.points[0], agent.bank[0], 150000, 2)) == 2
    assert len(seen) == 2 and "₹1,50,000" in seen[0]
