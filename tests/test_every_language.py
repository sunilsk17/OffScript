"""Each kind of test can run its ideas in every language. The faults here are planted in a pretend voice."""

import json
import sys
import time
from pathlib import Path

import pytest

from offscript import details, digits, grid, odds, spec, sweep
from offscript.budget import Budget
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.languages import LANGUAGES
from offscript.limits import PARTS, WAYS
from offscript.notebook import BadNotebook, Notebook
from offscript.sweep import EVERY

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "live"))
FEW = ["hi-IN", "ta-IN", "te-IN", "kn-IN"]


def run(folder, goal, bugs=(), only=None, languages=FEW, seed=1, **more):
    seen = []
    acts = {"acts": True, "says": details.aloud} if goal in ("feelings", "details") else {}
    lab = Lab(FakeSarvam(bugs, seed, often=0.85, only=only, **acts), voices(), Budget(1e9), folder)
    agent = EVERY[goal](lab, languages[0], "payment", seed, tell=lambda kind, **data: seen.append((kind, data)), **{"max_clips": 900, **more})
    agent.mix(languages)
    agent.why = agent.run()
    return agent, seen


def states(agent):
    return {(idea, code): state for idea, code, _, _, state in agent.grid()["cells"]}


def bridge_run(folder, monkeypatch, goal, language="random", hidden=0, **more):
    import bridge
    monkeypatch.setattr(bridge, "LOOP", folder / "loop")
    told = []
    bridge.run_loop(False, "", "", language, "payment", goal, hidden, 5, 12, 3, lambda text: told.append(json.loads(text)), every=True, **more)
    return told


def test_every_square_comes_once_and_every_language_early():
    order = grid.order(list("abcd"), FEW)
    assert len(order) == len(set(order)) == 16
    assert {language for _, language in order[:4]} == set(FEW) and {idea for idea, _ in order[:4]} == set("abcd")
    assert [language for _, language in grid.order(list("ab"), FEW, together=True)][:2] == ["hi-IN", "hi-IN"]


@pytest.mark.parametrize("goal", ["mistakes", "limits", "details", "feelings", "mirror", "strain"])
def test_a_healthy_voice_fills_the_whole_grid(tmp_path, goal):
    agent, _ = run(tmp_path, goal)
    assert agent.why == "looked everywhere" and not agent.memory and not agent.unexplained
    away = {square for square, state in states(agent).items() if state == "not here"}
    assert away == ({(kind, code) for kind in PARTS for code in FEW if code not in WAYS} if goal == "limits" else set())      # directions and medical words have sentences in a few languages only
    assert {state for square, state in states(agent).items() if square not in away} == {"passed once"} and len(states(agent)) == (len(agent.ideas) + 1) * len(FEW)


@pytest.mark.parametrize("goal, bug, idea, says", [
    ("limits", "code", "code", "It happens with a long code, in Telugu and Kannada"),
    ("details", "nominus", "minus", "It happens with a number below zero, in Telugu and Kannada"),
    ("feelings", "flatsad", "sad", "It happens with the sad feeling, in Telugu and Kannada"),
    ("mirror", "localdigits", "digits", "It happens with the amount in local digits, in Telugu and Kannada")])
def test_a_fault_two_languages_share_is_proven_for_both(tmp_path, goal, bug, idea, says):
    agent, _ = run(tmp_path, goal, (bug,), {bug: ["te-IN", "kn-IN"]}, seed=3 if goal == "mirror" else 1)      # a fault strikes 85% of the time, so some seeds miss it
    assert {square for square, state in states(agent).items() if state == "failed"} == {(idea, "te-IN"), (idea, "kn-IN")}
    assert (agent.memory[0]["says"], agent.memory[0]["held"]) == (says, True)


def test_a_weak_spot_in_noise_is_found_in_the_languages_that_have_it(tmp_path):
    agent, _ = run(tmp_path, "strain", ("mumblesad",), {"mumblesad": ["te-IN", "kn-IN"]})
    assert {square for square, state in states(agent).items() if state == "failed"} == {("sad", "te-IN"), ("sad", "kn-IN")}
    assert agent.memory and agent.memory[0]["held"]


def test_a_fault_the_listener_made_up_gets_no_cause(tmp_path, monkeypatch):
    monkeypatch.setattr(EVERY["limits"], "examined", lambda self, check, point: {"grade": "listener"})
    agent, seen = run(tmp_path, "limits", ("code",), {"code": ["te-IN", "kn-IN"]})
    assert not agent.memory and not [data for kind, data in seen if kind == "unexplained"]
    assert states(agent)["code", "te-IN"] == "not sure"


def test_customer_text_is_tried_in_every_language(tmp_path):
    agent, _ = run(tmp_path, "customer", languages=["en-IN", "ta-IN"])
    seen = states(agent)
    assert seen["after", "en-IN"] == seen["after", "ta-IN"] == "failed" and seen["word", "ta-IN"] == "passed once"
    assert seen["translated", "en-IN"] == "not here" and seen["translated", "ta-IN"] != "not here"


def test_only_ticked_ideas_run(tmp_path):
    agent, _ = run(tmp_path, "limits", wanted={"kinds": ["code"], "styles": []})
    assert set(states(agent)) == {(idea, code) for idea in ("easy", "code") for code in FEW}


def test_a_language_where_the_easy_amount_fails_is_left_out(tmp_path):
    agent, _ = run(tmp_path, "limits", ("deaf",), {})
    listen = agent.lab.api.listen
    agent.lab.api.listen = lambda wav, language: {"text": "something else"} if language == "ta-IN" else listen(wav, language)
    agent.checked, agent.left_out, agent.states, agent.tongues, agent.used = {}, {}, {}, {}, type(agent.used)({k: 900 for k in agent.used})
    agent.clips, agent.faults = [], []
    agent.mix(FEW)
    agent.run()
    assert list(agent.left_out) == ["ta-IN"]
    assert {state for (_, code), state in states(agent).items() if code == "ta-IN"} == {"left out"}


def test_a_small_limit_goes_to_looking_and_says_what_stays_open(tmp_path):
    agent, seen = run(tmp_path, "limits", ("code",), {"code": ["te-IN", "kn-IN"]}, max_clips=52)
    assert agent.made <= 52 and not agent.memory
    left = [data for kind, data in seen if kind == "unexplained"]
    assert left and left[0]["why"] == "money" and {row[0] for row in left[0]["squares"]} <= {"te-IN", "kn-IN"}


def test_a_proven_cause_is_the_first_thing_the_next_run_tries(tmp_path):
    book = Notebook("pretend")
    run(tmp_path / "a", "limits", ("code",), {"code": ["te-IN"]}, notes=book)
    agent, seen = run(tmp_path / "b", "limits", ("code",), {"code": ["te-IN"]}, notes=Notebook("pretend", book.dump()), seed=4)
    first = next(data["point"] for kind, data in seen if kind == "case" and "push" in data["point"])
    assert (first["push"], first["language"]) == ("code", "te-IN")
    assert [data["held"] for kind, data in seen if kind == "recall"] == [True] and not agent.memory


def test_a_digit_rule_is_offered_to_relatives_and_not_believed(tmp_path):
    book = Notebook("pretend")
    agent, _ = run(tmp_path, "mistakes", ("ninety",), notes=book)
    assert [entry["when"] for entry in agent.memory if entry.get("digits")] == [{"language": ["te-IN"]}]      # true in Telugu only
    kept = Notebook("pretend", json.loads(json.dumps(book.dump())))
    assert kept.mine["rules"][0]["fits"] == {"1": [0], "10": [9]} and not kept.rules_for("kn-IN") and kept.rules_for("ml-IN")
    broken = book.dump()
    broken["voices"]["pretend"]["rules"][0]["fits"] = {"7": [1]}
    with pytest.raises(BadNotebook):
        Notebook("pretend", broken)


def test_an_offered_rule_needs_all_eight_amounts():
    rule = {1: [0], 10: [9]}
    assert digits.offer(rule, 9990, lambda n: n % 100 == 90)["held"]
    miss = digits.offer(rule, 9990, lambda n: False)
    assert not miss["held"] and len(miss["rows"]) == 1


def test_two_fresh_takes_are_enough_when_both_fail():
    assert odds.settled(2, 2, 2) is True and odds.settled(2, 2) is None and odds.settled(0, 2, 2) is None and odds.settled(0, 4, 2) is False


@pytest.mark.parametrize("goal", ["mistakes", "limits", "details", "feelings", "customer", "mirror", "strain"])
def test_the_page_can_run_each_kind_in_every_language(tmp_path, monkeypatch, goal):
    told = bridge_run(tmp_path, monkeypatch, goal, "hi-IN,te-IN", hidden=1)
    start = next(m for m in told if m.get("kind") == "start")
    assert start["every"] and start["language"] == "2 languages"
    last = [m for m in told if m.get("kind") == "grid"][-1]
    assert last["part"] == "voice" and {cell[1] for cell in last["cells"]} == {"hi-IN", "te-IN"}
    assert told[-1]["kind"] == "done"


def test_each_service_idea_runs_in_every_language(tmp_path, monkeypatch):
    queue = json.dumps({"ids": ["G1-x1", "G3-x1"], "specs": [], "seeds": [], "rounds": 1, "auto": False})
    told = bridge_run(tmp_path, monkeypatch, "api", queue=queue)
    checks = [(m["id"], m["language"]) for m in told if m.get("kind") == "check"]
    assert sorted(checks) == sorted((name, code) for name in ("G1-x1", "G3-x1") for code in LANGUAGES)
    last = [m for m in told if m.get("kind") == "grid"][-1]
    assert last["part"] == "service" and {cell[4] for cell in last["cells"]} == {"passed once"}


def test_service_ideas_beside_a_voice_test_run_in_every_language_too(tmp_path, monkeypatch):
    queue = json.dumps({"ids": ["G2-x1"], "specs": [], "seeds": [], "rounds": 1, "auto": False})
    told = bridge_run(tmp_path, monkeypatch, "limits", "hi-IN,te-IN", queue=queue)
    assert {m["language"] for m in told if m.get("kind") == "check"} == {"hi-IN", "te-IN"}
    assert {m["part"] for m in told if m.get("kind") == "grid"} == {"voice", "service"}


def test_first_looks_made_side_by_side_give_the_same_run_in_the_same_order(tmp_path, monkeypatch):
    import threading
    def go(workers, where):
        monkeypatch.setattr(sweep.Explorer, "WORKERS", workers)
        fake, busy, most, lock = FakeSarvam((), 3), [0], [0], threading.Lock()
        speak = fake.speak
        def slow(*args, **more):
            with lock:
                busy[0] += 1
                most[0] = max(most[0], busy[0])
            time.sleep(0.002)
            try:
                return speak(*args, **more)
            finally:
                with lock:
                    busy[0] -= 1
        fake.speak = slow
        told = []
        agent = sweep.Sweep(Lab(fake, voices(), Budget(1e9), tmp_path / where), "hi-IN", tell=lambda kind, **more: told.append(kind))
        agent.mix(["hi-IN", "ta-IN", "te-IN"])
        agent.run()
        return most[0], agent.states, agent.made, agent.waiting, [kind for kind in told if kind == "case"]
    alone, together = go(1, "one"), go(4, "four")
    assert alone[0] == 1 and together[0] > 1
    assert together[1:3] == alone[1:3] and together[4] == alone[4]
    assert not together[3]


def test_a_mistake_that_does_not_come_back_still_has_a_name(tmp_path):
    """The page needs the name to show the run. Without it, a saved run could not be opened again."""
    from types import SimpleNamespace

    from offscript.checks import S2, Flag
    seen = []
    agent = EVERY["mirror"](Lab(FakeSarvam((), 1), voices(), Budget(1e9), tmp_path), "hi-IN", "payment", 1, tell=lambda kind, **data: seen.append((kind, data)))
    clip = lambda *flags: SimpleNamespace(flags=list(flags), has=lambda check: any(f.check == check for f in flags))
    told = []
    agent.case = lambda stage, point, clips, check=None, **more: told.append((stage, check, more["back"]))
    fresh, check = agent.come_back({"language": "hi-IN"}, [clip(Flag("lost words", S2, "missing 'x'"))], lambda n: [clip() for _ in range(n)])
    assert fresh and check is None and told == [("again", "lost words", False)]


NEWEST = json.loads((Path(__file__).resolve().parent.parent / "test-sets" / "fresh_21.json").read_text(encoding="utf-8"))


def test_our_newest_checks_may_run_on_the_page():
    """The page has a button that loads them, so each one has to pass the rules for ideas."""
    assert not [(c["id"], why) for c in NEWEST if (why := spec.problems(json.loads(json.dumps(c)), 2000, defined=True))]
    assert len({c["title"] for c in NEWEST}) == len({c["id"] for c in NEWEST}) == len(NEWEST), "the page tells ideas apart by title"


def test_an_idea_written_for_one_language_runs_only_there(tmp_path, monkeypatch):
    mine = [next(c for c in NEWEST if c["language"] == code) for code in ("hi-IN", "ta-IN", "gu-IN")]
    told = bridge_run(tmp_path, monkeypatch, "api", "hi-IN,ta-IN", queue=json.dumps({"ids": [], "specs": mine, "seeds": [], "rounds": 1}))
    done = {(e["title"], e["language"]) for e in told if e.get("kind") == "check" and e["status"] != "skipped"}
    assert done == {(c["title"], c["language"]) for c in mine[:2]}
    left = [e for e in told if e.get("kind") == "check" and e["status"] == "skipped"]
    states = [cell[4] for cell in [e for e in told if e.get("kind") == "grid"][-1]["cells"]]
    assert states.count("not here") == 4, "the other squares are no work to do, and nothing was left out"
    assert [e["title"] for e in left] == [mine[2]["title"]] and "not in this run" in left[0]["detail"]


def test_a_check_that_names_a_real_speaker_is_no_false_alarm_in_the_simulation(tmp_path, monkeypatch):
    mine = [c for c in NEWEST if c["language"] == "hi-IN"][:4]
    assert all(any("speaker" in step.get("settings", {}) for step in c["steps"]) for c in mine)
    told = bridge_run(tmp_path, monkeypatch, "api", "hi-IN", queue=json.dumps({"ids": [], "specs": mine, "seeds": [], "rounds": 1}))
    assert [e["status"] for e in told if e.get("kind") == "check"] == ["held"] * 4
