"""What a run heard and had no clips left to explain, and what the next run does with it."""

import json

import pytest

from offscript.budget import Budget
from offscript.details import Details
from offscript.explore import Explorer
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.limits import Limits
from offscript.mirror import Mirror
from offscript.notebook import MOST_SUSPECTS, BadNotebook, Notebook

ROW = {"goal": "limits", "language": "ta-IN", "check": "fact:code", "value": "407216", "point": {"push": "code", "style": "plain", "speaker": "first"}, "text": "உங்கள் குறியீடு [CODE] ஆகும்.", "english": "Your code is [CODE].", "must": "", "number": 0}


def go(folder, bugs, notes, clips, Loop=Limits, seed=3, think=None, often=1.0, **more):
    told = []
    lab = Lab(FakeSarvam(tuple(bugs), seed, often=often, **more), voices(), Budget(1e9), folder)
    agent = Loop(lab, "ta-IN", seed=seed, max_clips=clips, notes=notes, exam=True, think=think, tell=lambda kind, **row: told.append((kind, row)))
    agent.run()
    return agent, told


def cut_short(folder, bugs=("code",), **more):
    """A run that hears a fault twice and ends before it could say the message again."""
    for clips in range(8, 120, 4):
        notes = Notebook("v")
        agent, told = go(folder / str(clips), bugs, notes, clips, **more)
        if notes.mine["suspects"]:
            assert not agent.memory
            return notes, told
    raise AssertionError("no run was cut short")


@pytest.mark.parametrize("Loop, bugs", [(Limits, ["code"]), (Mirror, ["localdigits"]), (Details, ["shortphone"])])
def test_the_next_run_says_exactly_that_message_first(tmp_path, Loop, bugs):
    more = {"says": __import__("offscript.details", fromlist=["aloud"]).aloud} if Loop is Details else {}
    notes, _ = cut_short(tmp_path / "a", bugs, Loop=Loop, **more)
    row = dict(notes.mine["suspects"][0])
    assert row["state"] == "waiting" and row["failed"] >= 2
    agent, told = go(tmp_path / "b", bugs, Notebook("v", json.dumps(notes.dump())), 700, Loop=Loop, seed=9, **more)
    first = next(row for kind, row in told if kind == "case")
    assert first["stage"] == "again" and first["check"] == row["check"] and first["back"] and "went" not in first
    assert row["value"] in {f["value"] for clip in first["clips"] for f in clip["steps"]["facts"]} or row["value"] == row["point"]["push"]
    assert any(entry["held"] for entry in agent.memory) and agent.notes.mine["suspects"][0]["state"] == "solved"


def test_it_waits_as_long_as_it_takes_and_counts_only_new_clips(tmp_path):
    notes, _ = cut_short(tmp_path / "a")
    before = dict(notes.mine["suspects"][0])
    agent, _ = go(tmp_path / "b", ["code"], notes, 4, seed=4)
    now = notes.mine["suspects"][0]
    assert now["state"] == "waiting" and now["failed"] == before["failed"] + 4 and now["takes"] == before["takes"] + 4
    assert notes.first_up("limits", ["ta-IN"]) == [now]


def test_a_mistake_that_does_not_come_back_is_cleared_and_stays_on_the_list(tmp_path):
    notes, _ = cut_short(tmp_path / "a")
    agent, told = go(tmp_path / "b", [], notes, 200, seed=5)
    row = notes.mine["suspects"][0]
    assert row["state"] == "cleared" and not agent.memory and not notes.first_up("limits", ["ta-IN"])
    assert sum(kind == "case" and case["stage"] == "again" for kind, case in told) == 1


def test_one_mistake_is_not_a_suspicion_and_a_healthy_voice_has_none(tmp_path):
    for seed in range(1, 5):
        for Loop in (Limits, Explorer, Mirror):
            notes = Notebook("v")
            go(tmp_path / f"{seed}{Loop.GOAL}", [], notes, 60, Loop=Loop, seed=seed)
            assert not notes.mine["suspects"]


def test_one_fault_that_spoils_many_amounts_is_a_short_list(tmp_path):
    notes = Notebook("v")
    go(tmp_path, ["digits"], notes, 60, Loop=Explorer, seed=2)
    heard = [row for row in notes.mine["suspects"] if row["check"] == "fact:amount"]
    places = [json.dumps(row["point"]) for row in heard]
    assert len(heard) <= 3 and len(set(places)) == len(places)


def test_a_lesson_that_explains_it_ends_the_suspicion(tmp_path):
    notes = Notebook("v")
    notes.keep_suspect(dict(ROW), 3, 4)
    notes.learn("limits", "hi-IN", "fact:code", [], {"push": ["code"]}, "It happens with a long code")
    agent, told = go(tmp_path, [], notes, 20)
    assert notes.mine["suspects"][0]["state"] == "solved" and not any(kind == "case" and case["stage"] == "again" and case["check"] == "fact:code" for kind, case in told[:4])


def test_a_side_effect_of_a_known_fault_is_no_suspicion(tmp_path):
    """A voice that repeats itself also talks too long. The second is not another mystery."""
    notes = Notebook("v")
    notes.learn("limits", "ta-IN", "loop", [], {"speaker": ["second"]}, "It happens with the second speaker")
    agent, _ = go(tmp_path, ["loop"], notes, 150, often=0.5)
    assert any(clip.has("audio out of proportion") for _, clip in agent.clips)
    assert not [row for row in notes.mine["suspects"] if row["state"] in ("waiting", "stuck")]


def test_the_listeners_mistakes_are_kept_apart_and_never_tested_first(tmp_path):
    notes = Notebook("v")
    go(tmp_path, ["deaf"], notes, 200)
    row = notes.mine["suspects"][0]
    assert (row["state"], row["check"]) == ("listener", "fact:code") and not notes.first_up("limits", ["ta-IN"])


def test_a_setting_that_is_gone_is_skipped(tmp_path):
    notes = Notebook("v")
    notes.keep_suspect({**ROW, "point": {**ROW["point"], "style": "a style we dropped"}}, 3, 3)
    agent, told = go(tmp_path, [], notes, 30)
    assert next(row for kind, row in told if kind == "case")["stage"] != "again"


def test_one_without_a_cause_rests_for_a_run():
    notes = Notebook("v")
    notes.open_run()
    notes.keep_suspect(dict(ROW), 3, 4, "stuck")
    notes.open_run()
    assert not notes.first_up("limits", ["ta-IN"])
    notes.open_run()
    assert notes.first_up("limits", ["ta-IN"]) and not notes.first_up("limits", ["hi-IN"]) and not notes.first_up("details", ["ta-IN"])


def test_the_team_shares_suspicions_and_who_heard_more_knows_more():
    mine, theirs = Notebook("v"), Notebook("v")
    theirs.keep_suspect(dict(ROW), 3, 3)
    mine.merge(theirs.dump())
    assert mine.first_up("limits", ["ta-IN"])
    mine.keep_suspect(dict(ROW), 0, 4, "cleared")
    mine.merge(theirs.dump())      # their older copy does not bring it back
    assert mine.mine["suspects"][0]["state"] == "cleared"
    theirs.merge(mine.dump())
    assert theirs.mine["suspects"][0]["state"] == "cleared"


def test_the_list_stays_short_and_forgets_settled_ones_first():
    notes = Notebook("v")
    for n in range(MOST_SUSPECTS + 5):
        notes.keep_suspect({**ROW, "value": str(n)}, 2, 2, "waiting" if n < 5 else "cleared")
    kept = notes.mine["suspects"]
    assert len(kept) == MOST_SUSPECTS and sum(row["state"] == "waiting" for row in kept) == 5


@pytest.mark.parametrize("change", [{"state": "sure"}, {"failed": 0}, {"failed": 9}, {"number": "x"}, {"point": []}, {"text": "<shout>hello"}])
def test_a_damaged_suspicion_is_turned_down(change):
    notes = Notebook("v")
    notes.keep_suspect(dict(ROW), 2, 2)
    notes.mine["suspects"][0].update(change)
    with pytest.raises(BadNotebook):
        Notebook("v", json.dumps(notes.dump()))


def test_an_older_notebook_still_opens():
    old = {"version": 1, "voices": {"v": {"runs": 2, "lessons": [], "open": [], "cells": {}}}}
    assert Notebook("v", json.dumps(old)).mine["suspects"] == []


@pytest.mark.parametrize("Loop", [Explorer, Limits, Details])
def test_the_planner_knows_counts_and_never_what_the_voice_said(tmp_path, Loop):
    asked, notes = [], Notebook("v")
    row = "number" if Loop is Explorer else "push"
    value = {"mistakes": "small", "limits": "code", "details": "phone"}[Loop.GOAL]
    notes.learn(Loop.GOAL, "ta-IN", "fact:amount", [], {row: [value]}, "It happens there", "SECRET SHORTEST TEXT")
    notes.keep_suspect({**ROW, "goal": Loop.GOAL, "check": "loop", "text": "SECRET TEXT {n}", "english": "SECRET ENGLISH", "value": "SECRET VALUE", "point": {"push": "code", "style": "one we dropped"}}, 3, 5)      # no such setting, so it is not tested first

    def think(prompt, *more):
        asked.append(prompt)
        raise ValueError("no plan")
    go(tmp_path, [], notes, 60, Loop=Loop, think=think)
    plans = [prompt for prompt in asked if "You plan tests" in prompt]
    assert plans and all('"went wrong": 3, "takes": 5' in p and f'"{value}"' in p and "Already proven" in p for p in plans)
    assert not any("SECRET" in p for p in asked)
