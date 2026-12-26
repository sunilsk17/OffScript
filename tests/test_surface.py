import json

import pytest

from offscript import spec
from offscript.budget import Budget
from offscript.fake import API_PLANTED, FakeSarvam, voices
from offscript.lab import Lab
from offscript.seeds import SEEDS
from offscript.surface import CHECKS, Surface


def run(tmp_path, bugs=(), second=True, owner=True, language="hi-IN", only_fixed=True, queue=None):
    told, fake = [], FakeSarvam(bugs, 3, often=0.85)
    lab = Lab(fake, voices(), Budget(1e9), tmp_path)
    surface = Surface(lab, language, "payment", 1, None, lambda kind, **more: told.append((kind, more)),
                      other=fake.other() if second else None, owner_ok=owner, queue=queue)
    surface.run()
    return {more["id"]: more for kind, more in told if kind == "check" and (not only_fixed or not more["id"].startswith("N-"))}, fake


def test_a_healthy_service_holds_every_example_check(tmp_path):
    results, fake = run(tmp_path)
    assert {r["status"] for r in results.values()} == {"held"}
    assert len(results) == len(CHECKS) == 3
    assert not fake.cloud["dicts"], "test dictionaries are deleted at the end"


@pytest.mark.parametrize("bug, check", [("overrun", "G1-x1"), ("emptyok", "G2-x1"), ("wobble", "G3-x1")])
def test_each_planted_fault_is_caught_by_its_own_check(tmp_path, bug, check):
    results, _ = run(tmp_path, (bug,))
    assert results[check]["status"] == "broke", results[check]
    assert {i for i, r in results.items() if r["status"] == "broke"} == {check}, "only the planted fault is reported"


def test_the_simulation_lists_every_planted_api_fault_in_words():
    assert API_PLANTED and all(API_PLANTED.values())
    assert all(check.seed in SEEDS for check in CHECKS)


# New ideas written as data

def test_a_spec_is_checked_for_scope_before_it_runs():
    ok = spec.from_code()[0]
    assert spec.problems(ok, 400) == []
    written_id = {**ok, "steps": [{"op": "dict_get", "as": "g", "id": "p_00000001"}]}
    assert any("never written out" in p for p in spec.problems(written_id, 400))
    assert any("unknown step" in p for p in spec.problems({**ok, "steps": [{"op": "websocket", "as": "w"}]}, 400))
    assert any("guessing" in p for p in spec.problems({**ok, "title": "guess the next id"}, 400))
    second = {**ok, "steps": [{**ok["steps"][0], "account": "second"}]}
    assert any("second account" in p for p in spec.problems(second, 400, second=False))
    flood = {**ok, "steps": [{"op": "speak", "as": "s", "text": "hi", "times": 4}, {"op": "speak", "as": "t", "text": "hi", "times": 4}]}
    assert any("at most" in p for p in spec.problems(flood, 400))


def test_new_ideas_run_by_themselves_and_find_what_is_planted(tmp_path):
    results, fake = run(tmp_path, ("wobble",), only_fixed=False)
    new = {i: r for i, r in results.items() if i.startswith("N-")}
    assert len(new) == 4 and {r["status"] for r in new.values()} <= {"held", "broke"}   # three starters, then one follow-up
    assert not fake.cloud["dicts"]


def test_a_healthy_service_holds_the_new_ideas_too(tmp_path):
    results, _ = run(tmp_path, only_fixed=False)
    assert {r["status"] for i, r in results.items() if i.startswith("N-")} == {"held"}


GOOD = json.dumps([{"title": "A list of dictionaries is returned", "asks": "?", "severity": "low", "steps": [{"op": "dict_create", "as": "d", "words": {"a": "b"}}, {"op": "dict_list", "as": "l"}],
                    "must": [{"step": "l", "status": "accepted"}]},
                   {"title": "Read dict p_00000009", "asks": "?", "severity": "high", "steps": [{"op": "dict_get", "as": "g", "id": "p_00000009"}], "must": [{"step": "g", "status": "refused"}]}])


def test_ideas_from_a_model_are_filtered_and_run(tmp_path):
    told, fake = [], FakeSarvam((), 3)
    lab = Lab(fake, voices(), Budget(1e9), tmp_path)
    surface = Surface(lab, "hi-IN", "payment", 1, lambda prompt, most=500: (GOOD, {}), lambda kind, **more: told.append((kind, more)), other=None)
    surface.run()
    checks = {more["id"]: more for kind, more in told if kind == "check"}
    assert checks["N-1"]["status"] == "held" and "N-2" not in checks
    assert any(kind == "log" and "Dropped a new idea" in more["text"] for kind, more in told)


def test_a_queue_runs_only_what_was_picked_and_writes_no_new_ideas(tmp_path):
    told, fake = [], FakeSarvam(("overrun",), 3)
    lab = Lab(fake, voices(), Budget(1e9), tmp_path)
    queue = {"ids": ["G1-x1", "G2-x1"], "specs": [spec.from_code()[0]]}
    Surface(lab, "hi-IN", "payment", 1, None, lambda kind, **more: told.append((kind, more)), other=None, queue=queue).run()
    listed = [c["id"] for kind, more in told if kind == "checks" for c in more["checks"]]
    done = {more["id"]: more["status"] for kind, more in told if kind == "check"}
    assert listed == ["G1-x1", "G2-x1", "N-1"] and set(done) == set(listed)
    assert done["G1-x1"] == "broke" and done["G2-x1"] == "held"


def test_the_loop_writes_follow_ups_from_what_it_found(tmp_path):
    told, prompts, fake = [], [], FakeSarvam(("wobble",), 3)
    lab = Lab(fake, voices(), Budget(1e9), tmp_path)
    slow = lambda title, pace: json.dumps([{"title": title, "asks": "?", "severity": "low", "steps": [{"op": "speak", "as": "a", "text": "Your parcel is here."},
                                     {"op": "speak", "as": "b", "text": "Your parcel is here.", "settings": {"pace": pace}}], "must": [{"ratio": ["b", "a"], "max": 1.0}]}])

    def think(prompt, most=500):
        prompts.append(prompt)
        return slow("A slow pace is not longer", 0.5) if len(prompts) == 1 else slow("A slower pace is not longer", 0.4), {}
    Surface(lab, "hi-IN", "payment", 1, think, lambda kind, **more: told.append((kind, more)), other=None, queue={"rounds": 2}, share=True).run()
    assert len(prompts) == 2 and "What the checks so far found" in prompts[1] and "A slow pace is not longer: broke" in prompts[1]
    done = {more["id"]: more["status"] for kind, more in told if kind == "check" and more["id"].startswith("N-")}
    assert done == {"N-1": "broke", "N-2": "broke"}


def test_rounds_can_be_switched_off(tmp_path):
    results, _ = run(tmp_path, queue={"rounds": 0}, only_fixed=False)
    assert not [i for i in results if i.startswith("N-")]


def test_a_break_that_does_not_repeat_is_not_counted(tmp_path, monkeypatch):
    told, fake = [], FakeSarvam((), 3)
    surface = Surface(Lab(fake, voices(), Budget(1e9), tmp_path), "hi-IN", "payment", 1, None, lambda kind, **more: told.append((kind, more)))
    answers = iter([spec.Result("broke", "once", [], []), spec.Result("held", "fine", [], [])])
    monkeypatch.setattr(spec, "run", lambda surface, idea: next(answers))
    result = surface.confirmed(spec.from_code()[0])
    assert result.status == "unclear" and "not when repeated" in result.detail


def test_scout_ideas_without_a_check_wait_for_deepseek_and_become_checks(tmp_path):
    told, fake = [], FakeSarvam((), 3)
    seen = []
    Surface(Lab(fake, voices(), Budget(1e9), tmp_path), "hi-IN", "payment", 1, lambda p, m=500: (seen.append(p) or GOOD, {}), lambda kind, **more: told.append((kind, more)),
            queue={"seeds": [{"id": "Z9-x1", "mechanism": "a made-up idea"}]}).run()
    assert "Z9-x1: a made-up idea" in seen[0] and [m["status"] for k, m in told if k == "check"][0] == "held"


def test_a_check_can_listen_to_what_was_said_and_is_skipped_when_listening_is_off(tmp_path):
    check = {"title": "A direction is not read aloud", "asks": "?", "severity": "medium", "seed": "G3",
             "steps": [{"op": "speak", "as": "s", "text": "Hello there {whisper} friend"}], "must": [{"step": "s", "heard_not_contains": "whisper"}]}
    assert spec.problems(check, 400) == []
    for listen, expected in ((True, "held"), (False, "skipped")):
        fake = FakeSarvam(("capitals",), 3)
        surface = Surface(Lab(fake, voices(), Budget(1e9), tmp_path / str(listen)), "hi-IN", "payment", 1, None, lambda kind, **more: None, queue={"listen": listen})
        assert spec.run(surface, check).status == expected


def test_scout_ideas_carry_a_seed_and_the_axis_they_changed(tmp_path):
    assert all(idea["seed"] in SEEDS and idea["axis"] for idea in spec.from_code())


def test_the_web_worker_loads_every_module_the_bridge_needs():
    import re
    import subprocess
    import sys
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    out = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, 'live'); import bridge; print(' '.join(n for n in sys.modules if n.startswith('offscript.')))"],
                         cwd=root, capture_output=True, text=True, check=True).stdout.split()   # a fresh interpreter, so only what the bridge itself imports
    needed = {name.split(".")[1] for name in out if name.count(".") == 1}
    worker = (root / "live" / "worker.js").read_text(encoding="utf8")
    listed = set(re.findall(r'"(\w+)"', worker[worker.index("const files = ["):worker.index("].map(name")]))
    assert needed - listed == set(), "add these to the list in live/worker.js"


def test_a_queued_idea_runs_again_even_if_it_ran_before(tmp_path):
    told, fake = [], FakeSarvam((), 3)
    idea = spec.from_code()[0]
    past = [{"title": idea["title"], "status": "held", "detail": "", "spec": idea}]
    Surface(Lab(fake, voices(), Budget(1e9), tmp_path), "hi-IN", "payment", 1, None, lambda kind, **more: told.append((kind, more)),
            queue={"specs": [idea], "past": past}).run()
    assert [m["status"] for k, m in told if k == "check"] == ["held"]


def test_a_check_that_needs_a_second_account_is_skipped_without_one(tmp_path, monkeypatch):
    from offscript import surface as engine
    extra = engine.Check("T-x1", "G1", "t", "?", "second key", "low")
    monkeypatch.setattr(engine, "CHECKS", [*engine.CHECKS, extra])
    monkeypatch.setattr(engine.Surface, "t_x1", lambda self: engine.Result("held", "ran"), raising=False)
    results, _ = run(tmp_path, second=False)
    assert results["T-x1"]["status"] == "skipped" and "second account" in results["T-x1"]["detail"]
