"""One run for ideas about the voice and ideas about the service, and an honest answer when nothing could be tested."""

import json
import sys
from pathlib import Path

import pytest

from offscript import focus, surface
from offscript.budget import Budget
from offscript.explore import GIVE_UP, GIVE_UP_LATER, Explorer, Watched
from offscript.fake import FakeSarvam, voices
from offscript.feelings import Feelings
from offscript.lab import Lab
from offscript.limits import Limits
from offscript.sarvam import ApiError
from offscript.threats import CustomerText

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "live"))


class No(FakeSarvam):
    """Works for a while, then turns everything down."""
    fine, asked = 0, 0

    def speak(self, body, timeout=None, **more):
        self.asked += 1
        if self.asked > self.fine:
            raise ApiError(400, "practice-new does not know this speaker")
        return super().speak(body, timeout)


@pytest.mark.parametrize("Loop", [Explorer, Limits, Feelings, CustomerText])
def test_a_voice_that_refuses_everything_is_not_called_fine(tmp_path, Loop):
    api = No((), 1)
    x = Loop(Lab(Watched(api, lambda *a, **k: None), voices(), Budget(1e9), tmp_path), "hi-IN", seed=1)
    assert x.run() == "refused"
    assert x.refusal == {"status": 400, "says": "this model does not know this speaker", "service": "speak"}
    assert api.asked <= GIVE_UP + 1 and not x.memory


def test_a_voice_that_stops_working_half_way_ends_the_run(tmp_path):
    api = No((), 1)
    api.fine = 12
    x = Explorer(Lab(api, voices(), Budget(1e9), tmp_path), "hi-IN", seed=1)
    assert x.run() == "refused" and api.asked == 12 + GIVE_UP_LATER


def go(folder, monkeypatch, goal="limits", queue=None, hidden=1, **more):
    import bridge
    monkeypatch.setattr(bridge, "LOOP", folder / "loop")
    told = []
    bridge.run_loop(False, "", "", "hi-IN", "payment", goal, hidden, 5, 6, 3, lambda text: told.append(json.loads(text)), "{}", "", 1, queue=json.dumps(queue) if queue else "", **more)
    return told


def test_ticked_service_ideas_run_before_the_voice_test(tmp_path, monkeypatch):
    told = go(tmp_path, monkeypatch, queue={"ids": ["G1-x1", "G2-x1"], "specs": [], "seeds": [], "rounds": 5, "auto": True})
    kinds = [m.get("kind") for m in told]
    assert [m["id"] for m in told if m.get("kind") == "check"] == ["G1-x1", "G2-x1"]
    assert kinds.index("checks") < min(i for i, k in enumerate(kinds) if k == "case") < kinds.index("done") and kinds.count("done") == 1


def test_without_ticks_a_voice_test_leaves_the_service_alone(tmp_path, monkeypatch):
    assert not [m for m in go(tmp_path, monkeypatch) if m.get("kind") in ("checks", "check")]


def test_a_refused_voice_test_does_not_go_on_to_the_service(tmp_path, monkeypatch):
    import bridge
    monkeypatch.setattr(bridge, "FakeSarvam", No)
    told = go(tmp_path, monkeypatch, queue={"ids": ["G1-x1"]}, hidden=0)
    done = told[-1]
    assert done["why"] == "refused" and done["refusal"]["status"] == 400 and not [m for m in told if m.get("kind") == "check"]


@pytest.mark.parametrize("share", [False, True])
def test_real_results_reach_the_idea_writer_only_when_someone_shares_them(tmp_path, share):
    asked = []
    x = surface.Surface(Lab(FakeSarvam(("emptyok",), 1), voices(), Budget(1e9), tmp_path), "hi-IN", "payment", 1, lambda prompt, most=500: asked.append(prompt) or ("[]", {}), lambda *a, **k: None,
                        share=share, queue={"rounds": 1, "past": [{"title": "SECRET FINDING", "status": "broke", "detail": "SECRET DETAIL"}]})
    x.lab.folder.mkdir(exist_ok=True)
    x.run()
    assert asked and all(("SECRET" in prompt) == share for prompt in asked)


@pytest.mark.parametrize("text, wanted", [("messages can go over the character limit", ["G1"]), ("what if the text is empty", ["G2"]), ("is it consistent", ["G3"]), ("our bank reads long account codes in Hindi", [])])
def test_a_request_finds_the_service_checks_it_is_about(text, wanted):
    assert focus.matching(text, [("G1", "Text one character over the limit is refused"), ("G2", "Text with nothing to say is refused. Only spaces"), ("G3", "Two identical requests, the same request twice")]) == wanted
