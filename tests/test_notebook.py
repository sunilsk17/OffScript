"""What the loop learns between runs, and whether that helps."""

import json
import sys
from pathlib import Path

import pytest

from offscript import cli, compare
from offscript.budget import Budget
from offscript.explore import SHORTEN, TAKES, Explorer
from offscript.fake import HARDER, FakeSarvam, voices
from offscript.lab import Lab
from offscript.limits import Limits
from offscript.notebook import MOST_LESSONS, BadNotebook, Notebook

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "live"))

WHISPER = {"style": ["whisper"]}


def agent(folder, bugs=(), notes=None, seed=6, language="ta-IN", tell=lambda kind, **more: None, **more):
    return Limits(Lab(FakeSarvam(bugs, seed, often=0.85), voices(), Budget(1e9), folder), language, seed=seed, tell=tell, notes=notes, **more)


def book(*whens, check="cut ending", state="active"):
    notes = Notebook("v")
    notes.open_run()
    for when in whens:
        notes.learn("limits", "hi-IN", check, [], when, "It happens with something")["state"] = state
    return notes


# The notes themselves

def test_notes_survive_a_file():
    notes = book(WHISPER, {"push": ["code"]})
    notes.count("limits", "ta-IN", "code", "plain", 4, 1)
    notes.leave_open("limits", "ta-IN", "loop", {"push": ["near"]})
    assert Notebook("v", json.dumps(notes.dump())).dump() == notes.dump()


@pytest.mark.parametrize("bad", [
    "nonsense", [], {"version": 2, "voices": {}}, {"version": 1}, {"version": 1, "voices": {"v": {}}},
    {"version": 1, "voices": {"v": {"runs": -1, "lessons": [], "open": [], "cells": {}}}},
    {"version": 1, "voices": {"v": {"runs": 1, "lessons": [{"state": "active"}], "open": [], "cells": {}}}},
    {"version": 1, "voices": {"v": {"runs": 1, "lessons": [], "open": [], "cells": {"a|b|c|d": ["1", 0]}}}}])
def test_a_broken_file_is_turned_down(bad):
    with pytest.raises(BadNotebook):
        Notebook("v", bad)


def test_a_lesson_is_retired_after_two_misses_in_a_row():
    notes = book(WHISPER)
    note = notes.lessons[0]
    assert notes.score(note, False, "ta-IN") == "active" and notes.score(note, True, "ta-IN") == "active"
    assert notes.score(note, False, "ta-IN") == "active" and notes.score(note, False, "ta-IN") == "retired"
    assert not notes.trusted("limits") and (note["right"], note["wrong"]) == (1, 3)


def test_the_notebook_never_grows_past_its_limit_and_keeps_live_lessons():
    notes = book(WHISPER)
    for n in range(MOST_LESSONS + 20):
        notes.learn("limits", "hi-IN", "loop", [], {"push": [str(n)], "x": [str(n)]}, "")["state"] = "retired"
    assert len(notes.lessons) == MOST_LESSONS and notes.trusted("limits")[0]["when"] == WHISPER


def test_two_lessons_with_one_shared_cause_become_a_guess_and_not_a_fact():
    notes = book({"push": ["code"], "style": ["angry"]}, {"push": ["near"], "style": ["angry"]}, check="fact:code")
    guess, = notes.guesses("limits")
    assert guess["when"] == {"style": ["angry"]} and guess not in notes.trusted("limits")
    notes.learn("limits", "hi-IN", "fact:amount", [], {"style": ["angry"]}, "It happens with the angry feeling")
    assert [n["state"] for n in notes.lessons] == ["merged", "merged", "active"]


def test_a_failed_guess_does_not_come_back():
    notes = book()
    notes.suppose("limits", "hi-IN", "loop", WHISPER, "", "unfinished")
    notes.score(notes.guesses("limits")[0], False, "hi-IN")
    notes.suppose("limits", "hi-IN", "loop", WHISPER, "", "unfinished")
    assert not notes.guesses("limits")


def test_notes_about_another_voice_only_suggest():
    data = book(WHISPER).dump()
    other = Notebook("another", data)
    assert not other.trusted("limits") and other.hints("limits", "cut ending") == [WHISPER] and not other.hints("limits", "loop")


# The loop with a notebook

def test_the_second_run_tests_what_it_knows_and_does_not_prove_it_again(tmp_path):
    notes = Notebook("p")
    first = agent(tmp_path / "1", ("ending",), notes, looks=54, finds=1)
    first.run()
    assert notes.trusted("limits")[0]["when"] == WHISPER
    told = []
    second = agent(tmp_path / "2", ("ending",), Notebook("p", notes.dump()), seed=9, language="hi-IN", looks=54, tell=lambda kind, **more: told.append((kind, more)))
    second.run()
    recalled = [more for kind, more in told if kind == "recall"]
    assert recalled[0]["held"] and recalled[0]["lesson"]["right"] == 1
    assert not [e for e in second.memory if e["when"] == WHISPER]


def test_a_repaired_voice_makes_the_notebook_forget(tmp_path):
    notes = book(WHISPER)
    for n in range(2):
        agent(tmp_path / str(n), (), notes, looks=4).run()
    assert notes.lessons[0]["state"] == "retired"


def test_an_unfinished_proof_goes_first_next_time(tmp_path):
    notes = Notebook("p")
    first = agent(tmp_path / "1", ("ending",), notes, looks=54)
    first.lab.made = 0
    real = first.prove
    def cut_off(rule):
        first.max_clips = first.made + 10
        return real(rule)
    first.prove = cut_off
    assert first.run() == "clip limit" and not first.memory
    assert notes.guesses("limits")[0]["why"] == "unfinished"
    second = agent(tmp_path / "2", ("ending",), notes, seed=9, looks=54, finds=1)
    second.run()
    assert second.memory[0]["by"] == "an earlier run" and second.memory[0]["held"] and notes.trusted("limits")


def test_a_cause_that_was_too_wide_becomes_a_smaller_guess(tmp_path):
    notes = Notebook("p")
    x = agent(tmp_path, notes=notes, looks=54)
    rows = [{"fails": True, "yes": style == "sad", "point": {"push": "near", "style": style, "speaker": "first"}} for style in ("sad", "angry")]
    x._narrow({"check": "fact:amount", "when": {"style": ["angry", "sad"]}, "rows": rows})
    assert notes.guesses("limits")[0]["when"] == {"style": ["sad"]} and notes.guesses("limits")[0]["why"] == "narrower"


def test_a_healthy_voice_teaches_nothing(tmp_path):
    notes = Notebook("p")
    x = agent(tmp_path, notes=notes, looks=54)
    assert x.run() == "looked everywhere" and not notes.lessons and notes.run == 1


@pytest.mark.parametrize("most", [3, 21, 60, 130])
def test_the_clip_limit_holds_with_a_notebook(tmp_path, most):
    notes = book(WHISPER)
    notes.suppose("limits", "hi-IN", "loop", {"speaker": ["second"]}, "", "unfinished")
    x = agent(tmp_path, ("ending", "loop"), notes, max_clips=most, looks=54)
    x.run(), x.finish()
    assert x.made <= most


def test_without_a_notebook_nothing_changes(tmp_path):
    """The frozen loop we compare with has to stay the loop we had."""
    told = []
    x = agent(tmp_path, ("digits",), looks=12, tell=lambda kind, **more: told.append(kind))
    x.run()
    assert not {"recall", "lesson", "notes"} & set(told)


@pytest.mark.parametrize("Loop", [Explorer, Limits])
def test_the_shortest_text_still_fails_and_is_never_longer(tmp_path, Loop):
    x = Loop(Lab(FakeSarvam(("loop",), 6, often=1), voices(), Budget(1e9), tmp_path), "ta-IN", seed=6, finds=1)
    x.run()
    before = x.made
    x.finish()
    short = x.memory[0]["shortest"]
    assert short["failed"] * 2 >= short["takes"] and x.made - before <= (SHORTEN + 1) * TAKES
    assert len(short["text"]) <= min(len(r["text"]) for r in x.memory[0]["rows"] if r["bad"])


# The harder pretend faults

@pytest.mark.parametrize("bug", HARDER)
def test_every_harder_fault_strikes_and_a_healthy_voice_stays_healthy(tmp_path, bug):
    x = agent(tmp_path, (bug,), looks=72, max_clips=140)
    x.prepare()
    for point in x.points:
        x.record(point, 1)
    struck = {r for r, names in x.lab.api.struck.items() if bug in names}
    assert struck and any(c.request_id in struck and c.flags for _, c in x.heard)
    assert not [c for _, c in x.heard if c.request_id not in struck and any(f.severity in ("S1", "S2") for f in c.flags)]


# The comparison

def test_both_sides_get_the_same_clips_and_the_truth_decides():
    row = compare.pair((("loop",), 5, {"runs": 2, "clips": 90, "looks": 6}))
    assert all(row[side]["clips"] <= 180 and set(row[side]["faults"]) <= {"loop"} for side in ("fresh", "learns"))


def test_a_healthy_voice_gives_neither_side_a_find():
    row = compare.pair(((), 5, {"runs": 2, "clips": 60, "looks": 8}))
    assert not any(row[side]["proofs"] for side in ("fresh", "learns"))


def test_the_summary_counts_wins_and_luck():
    side = lambda n: {"clips": 100, "firsts": [1] * n, "faults": ["f"] * n, "proofs": n, "false": 0}
    total = compare.summary([{"faults": ["a"], "fresh": side(0), "learns": side(1)}] * 5 + [{"faults": ["a"], "fresh": side(1), "learns": side(1)}])
    assert (total["wins"], total["losses"], total["ties"]) == (5, 0, 1) and total["luck"] == 1 / 32


# The command and the page

def test_the_command_keeps_a_notebook_unless_told_not_to(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "RUNS", tmp_path)
    run = lambda *more: cli.main(["explore", "--practice", "--goal", "limits", "--tests", "6", "--takes", "70", *more])
    run("--fresh")
    assert not (tmp_path / "notebook-practice.json").exists()
    run("--focus", "whispered booking codes")
    assert "code, whisper" in capsys.readouterr().out
    assert Notebook("practice-new", (tmp_path / "notebook-practice.json").read_text(encoding="utf8")).run == 1


def test_a_numbered_voice_keeps_its_faults_and_its_notes(tmp_path, monkeypatch):
    import bridge
    monkeypatch.setattr(bridge, "LOOP", tmp_path / "loop")
    seen = []
    def go(seed, notes):
        told = []
        bridge.run_loop(False, "", "", "ta-IN", "payment", "limits", 1, 5, 12, seed, lambda text: told.append(json.loads(text)), notes, "", 3)
        seen.append(next(m["hidden"] for m in told if m.get("kind") == "done"))
        return [m["notes"] for m in told if m.get("kind") == "notes"][-1]
    notes = go(1, "{}")
    again = go(2, json.dumps(notes))
    assert seen[0] == seen[1] and [v["runs"] for v in again["voices"].values()] == [2]


def test_the_page_loads_every_module_the_bridge_needs():
    root = Path(__file__).resolve().parent.parent
    worker = (root / "live" / "worker.js").read_text(encoding="utf8")
    listed = set(json.loads("[" + worker.split("const files = [")[1].split("]")[0] + "]"))
    here = {p.stem for p in (root / "offscript").glob("*.py")}
    assert here - listed == {"campaign", "cli", "evals", "guard", "teamsync"}


def test_a_fault_nobody_explained_stays_on_the_map(tmp_path):
    notes = Notebook("p")
    x = agent(tmp_path, ("ending",), notes, looks=54)
    x.prepare(), notes.open_run()
    x.record({"push": "near", "style": "whisper", "speaker": "first"}, 6)
    x.unexplained.append({"check": "cut ending", "when": WHISPER})      # we gave up on it, which is not the same as explaining it
    x._close()
    assert notes.mine["cells"]["limits|ta-IN|near|whisper"][1] > 0
    x.known.append(notes.learn("limits", "ta-IN", "cut ending", [], WHISPER, ""))
    notes.mine["cells"].clear()
    x._close()
    assert notes.mine["cells"]["limits|ta-IN|near|whisper"] == [6, 0]


def test_the_example_for_visitors_has_something_of_everything():
    text = (Path(__file__).parents[1] / "live/example-notebook.json").read_text(encoding="utf8")
    [(name, book)] = Notebook("", text).all_but_empty()["voices"].items()
    assert name.startswith("pretend voice") and "simulation" in json.loads(text)["about"]
    assert {"active", "retired"} <= {n["state"] for n in book["lessons"]} and all(n["says"] for n in book["lessons"])
    assert "stuck" in {r["state"] for r in book["suspects"]} and any(key.startswith("ears|") for key in book["cells"])


def test_people_have_the_last_word():
    notes = book({"push": ["near"]}, {"push": ["list"]})
    near, other = (n["id"] for n in notes.lessons)
    assert notes.judge(near, "heard") and notes.lessons[0]["people"] == "heard" and notes.lessons[0]["state"] == "active"
    assert notes.judge(other, "mistake") and (notes.lessons[1]["state"], notes.lessons[1]["ended"]) == ("retired", "mistake")
    assert notes.judge(other, "real") and notes.lessons[1]["state"] == "active"      # they changed their minds
    assert notes.judge(near, "not heard") and notes.lessons[0]["ended"] == "people"
    assert not notes.judge(99, "heard") and not notes.judge(near, "maybe")
    again = Notebook(notes.voice, json.dumps(notes.dump()))
    assert [n["people"] for n in again.lessons] == ["not heard", "heard"]


def test_what_people_said_reaches_the_team():
    mine, theirs = book({"push": ["near"]}, {"push": ["list"]}), book({"push": ["near"]}, {"push": ["list"]})
    theirs.judge(theirs.lessons[0]["id"], "heard")
    theirs.judge(theirs.lessons[1]["id"], "not heard")
    mine.merge(theirs.dump())
    assert [(n["state"], n["people"], n["ended"]) for n in mine.lessons] == [("active", "heard", ""), ("retired", "not heard", "people")]


def test_a_lesson_proven_again_after_it_was_given_up_counts_again():
    notes = book({"push": ["near"]})
    notes.judge(notes.lessons[0]["id"], "mistake")
    notes.learn(notes.lessons[0]["goal"], "hi-IN", notes.lessons[0]["check"], [], {"push": ["near"]}, "x")
    assert (notes.lessons[0]["state"], notes.lessons[0]["ended"]) == ("active", "")


@pytest.mark.parametrize("change", [{"people": "perhaps"}, {"ended": "bored"}])
def test_made_up_answers_in_a_file_are_turned_down(change):
    notes = book({"push": ["near"]})
    notes.lessons[0].update(change)
    with pytest.raises(BadNotebook):
        Notebook("v", json.dumps(notes.dump()))


def test_the_page_can_judge_lessons_about_several_voices(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).parents[1] / "live"))
    import bridge
    one, two = book({"push": ["near"]}), Notebook("another voice")
    two.learn("limits", "hi-IN", "loop", [], {"push": ["long"]}, "It happens with long messages")
    both = {"version": 1, "voices": {**one.dump()["voices"], **two.dump()["voices"]}}
    out = json.loads(bridge.judge_lessons(json.dumps(both), json.dumps({one.voice: {"1": "heard"}, "another voice": {"1": "mistake"}})))
    assert out["done"] == 2 and [out["notes"]["voices"][v]["lessons"][0]["people"] for v in (one.voice, "another voice")] == ["heard", "not heard"]
    assert "" not in out["notes"]["voices"]


@pytest.mark.parametrize("faults, lessons, tried, stays", [
    (("code", "echo", "filler", "tail"), [("fact:code", {"push": ["code"]})], 0, True),
    (("code", "echo", "filler", "tail"), [("fact:amount", {"style": ["angry"]})], 0, False),
    ((), [("fact:amount", {"push": ["near"]})], 0, False)])
def test_a_lesson_stays_only_if_runs_with_it_do_better(faults, lessons, tried, stays):
    notes = Notebook("v")
    notes.open_run()
    for check, when in lessons:
        notes.learn("limits", "hi-IN", check, [], when, "It happens there")
    found = compare.trial(faults, notes.dump(), "v", notes.lessons[tried]["id"], trials=4)
    assert found["keep"] is stays and found["trials"] == 4


def test_the_trial_command_gives_up_a_made_up_lesson(tmp_path, capsys):
    notes, path, out = Notebook("v"), tmp_path / "notes.json", tmp_path / "after.json"
    notes.open_run()
    notes.learn("limits", "hi-IN", "fact:code", [], {"push": ["code"]}, "It happens with a long code")
    notes.learn("limits", "hi-IN", "loop", [], {"style": ["whisper"]}, "It happens with the whisper feeling")
    path.write_text(json.dumps(notes.dump()), encoding="utf8")
    cli.main(["trial", str(path), "--faults", "code", "--trials", "4", "--save", str(out)])
    said = capsys.readouterr().out
    assert "Keep    It happens with a long code" in said and "Give up It happens with the whisper" in said and "nothing about a real voice" in said
    assert [n["state"] for n in Notebook("v", out.read_text(encoding="utf8")).lessons] == ["active", "retired"]
    for words, why in (([str(tmp_path / "gone.json")], "no file"), ([str(path), "--faults", "nonsense"], "nonsense")):
        with pytest.raises(SystemExit, match=why):
            cli.main(["trial", *words])


def test_a_lesson_that_did_not_help_is_given_up():
    notes = book({"push": ["near"]})
    notes.give_up(notes.lessons[0]["id"])
    assert (notes.lessons[0]["state"], notes.lessons[0]["ended"]) == ("retired", "trial")


def test_lessons_from_the_team_have_to_be_proven_again():
    theirs, mine = Notebook("v"), Notebook("v")
    theirs.open_run()
    theirs.learn("mirror", "kn-IN", "sounds different", [], {"push": ["letters"]}, "It happens with letters")
    theirs.learn("limits", "hi-IN", "fact:code", [], {"push": ["code"]}, "It happens with codes")
    mine.learn("limits", "ta-IN", "fact:code", [], {"push": ["code"]}, "It happens with codes")
    assert mine.merge(theirs.dump()) == 1 and mine.merge(theirs.dump()) == 0      # and nothing twice
    new = next(n for n in mine.lessons if n["goal"] == "mirror")
    assert (new["state"], new["why"]) == ("guess", "team") and mine.guesses("mirror") == [new] and not mine.trusted("mirror")
    assert mine.trusted("limits")[0]["languages"] == ["hi-IN", "ta-IN"]      # we both know this one
    assert Notebook("v", mine.dump()).guesses("mirror")      # and it survives being saved


def test_a_lesson_we_gave_up_does_not_come_back_from_the_team():
    theirs, mine = Notebook("v"), Notebook("v")
    for book in (theirs, mine):
        book.learn("limits", "hi-IN", "loop", [], {"push": ["long"]}, "It happens with long messages")
    mine.lessons[0]["state"] = "retired"
    assert mine.merge(theirs.dump()) == 0 and mine.lessons[0]["state"] == "retired"


def test_only_real_notebooks_about_the_same_voice_are_merged():
    other = Notebook("another voice")
    other.learn("limits", "hi-IN", "loop", [], {"push": ["long"]}, "It happens with long messages")
    assert Notebook("v").merge(other.dump()) == 0
    with pytest.raises(BadNotebook):
        Notebook("v").merge({"version": 1, "voices": {"v": {"lessons": [{"state": "active"}]}}})
