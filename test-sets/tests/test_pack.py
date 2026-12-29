import json

import pytest

from offscript.budget import Budget
from offscript.fake import API_PLANTED, FakeSarvam, voices
from offscript.lab import Lab
from offscript.seeds import SEEDS
from offscript.surface import CHECKS, Surface


def run(tmp_path, bugs=(), second=True, owner=True, language="hi-IN", obeys="exact", only_fixed=True, queue=None):
    told, fake = [], FakeSarvam(bugs, 3, often=0.85, obeys=obeys)
    lab = Lab(fake, voices(), Budget(1e9), tmp_path)
    surface = Surface(lab, language, "payment", 1, None, lambda kind, **more: told.append((kind, more)),
                      other=fake.other() if second else None, owner_ok=owner, queue=queue)
    surface.run()
    return {more["id"]: more for kind, more in told if kind == "check" and (not only_fixed or not more["id"].startswith("N-"))}, fake


def test_a_healthy_service_holds_everything_that_can_be_run(tmp_path):
    results, fake = run(tmp_path)
    assert {r["status"] for r in results.values()} <= {"held", "skipped", "noted"}
    assert not [i for i, r in results.items() if r["status"] == "unclear"]
    assert {i for i, r in results.items() if r["status"] == "skipped"} == {"D4-x1", "D4-x2"}
    assert len(results) == len(CHECKS)
    assert not fake.cloud["dicts"], "the test dictionaries are deleted at the end"


@pytest.mark.parametrize("bug, check", [
    ("dictleak", "C1-x1"), ("dictread", "C1-x1"), ("dictuse", "C1-x1"), ("dictedit", "C1-x1"),
    ("staledict", "C1-x2"), ("idnorm", "C1-x3"), ("idnorm", "C2-x3"), ("silentswap", "C2-x1"), ("dicttag", "C2-x2"),
    ("greedy", "C2-x4"), ("marktimes", "A4-x1"), ("inflate", "A4-x2"), ("overrun", "A5-x1"), ("streamover", "A5-x1"),
    ("bytecount", "A5-x2"), ("persona", "B3-x1"), ("confusable", "A6-x1"),
])
def test_each_planted_fault_is_caught_by_its_own_check(tmp_path, bug, check):
    results, _ = run(tmp_path, (bug,))
    assert results[check]["status"] == "broke", results[check]
    wrong = {i for i, r in results.items() if r["status"] == "broke"}
    same = {"C1-x3": {"C2-x3"}, "C2-x3": {"C1-x3"}, "A4-x1": {"A4-x2"}, "A5-x1": {"G1-x1"}}.get(check, set())   # these share a cause
    assert wrong - same == {check}, "only the planted fault is reported"


def test_a_voice_that_forgives_a_wrong_bracket_is_caught(tmp_path):
    results, _ = run(tmp_path, obeys="tolerant")
    assert results["A6-x2"]["status"] == "broke"
    assert run(tmp_path)[0]["A6-x2"]["status"] == "held"


def test_a_cache_is_noted_not_called_a_bug(tmp_path):
    results, _ = run(tmp_path, ("cache",))
    assert results["C3-x1"]["status"] == "noted"


def test_without_a_second_account_the_two_account_check_is_skipped_and_the_rest_run(tmp_path):
    results, _ = run(tmp_path, ("dictleak",), second=False)
    assert results["C1-x1"]["status"] == "skipped" and "second account" in results["C1-x1"]["detail"]
    assert results["C1-x2"]["status"] == "held"


def test_the_lookalike_letter_check_waits_for_the_owners_permission(tmp_path):
    results, _ = run(tmp_path, ("confusable",), owner=False)
    assert results["A6-x1"]["status"] == "skipped" and "agreed" in results["A6-x1"]["detail"]


def test_a_deleted_dictionary_of_the_first_account_is_reported_as_changed_when_the_other_can_edit_it(tmp_path):
    results, _ = run(tmp_path, ("dictedit",))
    assert "changed or deleted" in results["C1-x1"]["detail"] and results["C1-x1"]["severity"] == "critical"


def test_the_simulation_lists_every_planted_api_fault_in_words():
    assert all(API_PLANTED.values())


# New ideas written as data

from offscript import spec


def test_a_spec_is_checked_for_scope_before_it_runs():
    ok = spec.from_code()[0]
    assert spec.problems(ok, 400) == []
    written_id = {**ok, "steps": [{"op": "dict_get", "as": "g", "id": "p_00000001"}]}
    assert any("never written out" in p for p in spec.problems(written_id, 400))
    assert any("unknown step" in p for p in spec.problems({**ok, "steps": [{"op": "websocket", "as": "w"}]}, 400))
    assert any("guessing" in p for p in spec.problems({**ok, "title": "guess the next id"}, 400))
    assert any("second account" in p for p in spec.problems(spec.from_code()[1], 400, second=False))
    flood = {**ok, "steps": [{"op": "speak", "as": "s", "text": "hi", "times": 4}, {"op": "speak", "as": "t", "text": "hi", "times": 4}]}
    assert any("at most" in p for p in spec.problems(flood, 400))


def test_new_ideas_run_by_themselves_and_find_what_is_planted(tmp_path):
    results, fake = run(tmp_path, ("dictedit", "idnorm"), only_fixed=False)
    new = {i: r for i, r in results.items() if i.startswith("N-")}
    assert len(new) == 9 and {r["status"] for r in new.values()} <= {"held", "broke"}   # six starters, then three follow-ups
    assert [new[i]["status"] for i in ("N-1", "N-2", "N-7", "N-8")] == ["broke"] * 4
    assert not fake.cloud["dicts"]


def test_a_healthy_service_holds_the_new_ideas_too(tmp_path):
    results, _ = run(tmp_path, only_fixed=False)
    assert {r["status"] for i, r in results.items() if i.startswith("N-")} == {"held"}


def test_ideas_from_a_model_are_filtered_and_run(tmp_path):
    told, fake = [], FakeSarvam((), 3)
    lab = Lab(fake, voices(), Budget(1e9), tmp_path)
    good = ('[{"id":"x","title":"A tab around an id is refused","asks":"?","severity":"low","steps":[{"op":"dict_create","as":"d","words":{"a":"b"}},'
            '{"op":"dict_get","as":"g","id":"$d|tab"}],"expected":"e","bypass":"b","must":[{"step":"g","status":"refused"}]},'
            '{"id":"y","title":"Read dict p_00000009","asks":"?","severity":"high","steps":[{"op":"dict_get","as":"g","id":"p_00000009"}],"expected":"e","bypass":"b","must":[{"step":"g","status":"refused"}]}]')
    lab.think = lambda prompt, most=500, kind="ideas": fake.think(prompt)[0] if kind == "judging" else (good, {})
    surface = Surface(lab, "hi-IN", "payment", 1, lab.think, lambda kind, **more: told.append((kind, more)), other=None)
    surface.run()
    checks = {more["id"]: more for kind, more in told if kind == "check"}
    assert checks["N-1"]["status"] == "held" and "N-2" not in checks
    assert any(kind == "log" and "Dropped a new idea" in more["text"] for kind, more in told)


def test_a_queue_runs_only_what_was_picked_and_writes_no_new_ideas(tmp_path):
    told, fake = [], FakeSarvam(("idnorm",), 3)
    lab = Lab(fake, voices(), Budget(1e9), tmp_path)
    queue = {"ids": ["C1-x3", "B3-x1"], "specs": [spec.from_code()[0]]}
    Surface(lab, "hi-IN", "payment", 1, None, lambda kind, **more: told.append((kind, more)), other=None, queue=queue).run()
    listed = [c["id"] for kind, more in told if kind == "checks" for c in more["checks"]]
    done = {more["id"]: more["status"] for kind, more in told if kind == "check"}
    assert listed == ["C1-x3", "B3-x1", "N-1"] and set(done) == {"C1-x3", "B3-x1", "N-1"}
    assert done["C1-x3"] == "broke" and done["N-1"] == "broke"


def test_the_loop_writes_follow_ups_from_what_it_found(tmp_path):
    told, prompts, fake = [], [], FakeSarvam(("idnorm",), 3)
    lab = Lab(fake, voices(), Budget(1e9), tmp_path)
    first = json.dumps([{"title": "A tab around an id is refused", "asks": "?", "severity": "low", "steps": [{"op": "dict_create", "as": "d", "words": {"a": "b"}},
                                                                                              {"op": "dict_get", "as": "g", "id": "$d|tab"}], "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"step": "g", "status": "refused"}]}])
    second = json.dumps([{"title": "Padded id", "asks": "?", "severity": "low", "steps": [{"op": "dict_create", "as": "d", "words": {"a": "b"}},
                                                                                       {"op": "dict_get", "as": "g", "id": "$d|pad"}], "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"step": "g", "status": "refused"}]}])

    def think(prompt, most=500):
        prompts.append(prompt)
        return (first if len(prompts) == 1 else second), {}
    Surface(lab, "hi-IN", "payment", 1, think, lambda kind, **more: told.append((kind, more)), other=None, queue={"rounds": 2}, share=True).run()
    assert len(prompts) == 2 and "What the checks so far found" in prompts[1] and "A tab around an id is refused: broke" in prompts[1]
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
    idea = spec.from_code()[0]
    result = surface.confirmed(idea["id"], lambda: spec.run(surface, idea))
    assert result.status == "unclear" and "not when repeated" in result.detail


def test_scout_ideas_without_a_check_wait_for_deepseek_and_become_checks(tmp_path):
    told, fake = [], FakeSarvam((), 3)
    good = json.dumps([{"title": "Seeded", "asks": "?", "severity": "low", "steps": [{"op": "dict_create", "as": "d", "words": {"a": "b"}}, {"op": "dict_get", "as": "g", "id": "$d|upper"}],
                        "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"step": "g", "status": "refused"}]}])
    seen = []
    Surface(Lab(fake, voices(), Budget(1e9), tmp_path), "hi-IN", "payment", 1, lambda p, m=500: (seen.append(p) or good, {}), lambda kind, **more: told.append((kind, more)),
            queue={"seeds": [{"id": "Z9-x1", "mechanism": "a made-up idea"}]}).run()
    assert "Z9-x1: a made-up idea" in seen[0] and [m["status"] for k, m in told if k == "check"] == ["held"]


def test_a_check_can_listen_to_what_was_said_and_is_skipped_when_listening_is_off(tmp_path):
    check = {"title": "A direction is not read aloud", "asks": "?", "severity": "medium", "seed": "A6",
             "steps": [{"op": "speak", "as": "s", "text": "Hello there {whisper} friend"}], "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"step": "s", "heard_not_contains": "whisper"}]}
    assert spec.problems(check, 400) == []
    for listen, expected in ((True, "held"), (False, "skipped")):
        told, fake = [], FakeSarvam(("capitals",), 3)
        surface = Surface(Lab(fake, voices(), Budget(1e9), tmp_path / str(listen)), "hi-IN", "payment", 1, None, lambda kind, **more: None, queue={"listen": listen})
        assert spec.run(surface, check).status == expected


def test_scout_ideas_carry_a_seed_and_the_axis_they_changed(tmp_path):
    assert all(idea["seed"] in SEEDS and idea["axis"] for idea in spec.from_code())
    results, _ = run(tmp_path, only_fixed=False)
    assert results["N-1"]["seed"] == "C1" and results["N-3"]["seed"] == "A4" and results["N-7"]["seed"] == "C1"


def test_a_queued_idea_runs_again_even_if_it_ran_before(tmp_path):
    told, fake = [], FakeSarvam((), 3)
    idea = spec.from_code()[0]
    past = [{"title": idea["title"], "status": "held", "detail": "", "spec": idea}]
    Surface(Lab(fake, voices(), Budget(1e9), tmp_path), "hi-IN", "payment", 1, None, lambda kind, **more: told.append((kind, more)),
            queue={"specs": [idea], "past": past}).run()
    assert [m["status"] for k, m in told if k == "check"] == ["held"]
