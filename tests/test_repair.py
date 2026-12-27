"""A check that failed because its own request was wrong is caught, can be repaired, and is never counted."""

import json
import sys
from pathlib import Path

import pytest

from offscript import repair, spec
from offscript.budget import Budget
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.sarvam import Answer, ApiError, Sarvam
from offscript.surface import Surface
from offscript.trail import Recorded

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "live"))

STREAM = {"title": "Streaming answers", "asks": "?", "severity": "low", "steps": [{"op": "stream", "as": "t", "text": "Hello."}], "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"step": "t", "status": "accepted"}]}
REFUSED = {**STREAM, "title": "Streaming refuses an empty text", "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"step": "t", "status": "refused"}]}
FAST = {"title": "Fast speech works", "asks": "?", "severity": "low", "steps": [{"op": "speak", "as": "s", "text": "Hello.", "settings": {"pace": 9}}], "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"step": "s", "status": "accepted"}]}
CODEC = "output_audio_codec is required. Use one of mp3, wav, opus"


class Picky(FakeSarvam):
    """A pretend service that also cares how a request is built."""

    def stream(self, body, timeout=None):
        if body.get("output_audio_codec") != "mp3":
            return Answer(400, {"error": {"message": CODEC}})
        return super().stream(body, timeout)


def run(tmp_path, idea=None, fixes=None, **more):
    told = []
    lab = Lab(Recorded(Picky((), 3)), voices(), Budget(1e9), tmp_path)
    queue = {"specs": [json.loads(json.dumps(idea))] if idea else [], "fixes": fixes or {}, "rounds": 0, **more}
    Surface(lab, "hi-IN", "payment", 1, None, lambda kind, **data: told.append(data) if kind == "check" else None, queue=queue).run()
    return {item["title"] if idea else item["id"]: item for item in told}


@pytest.mark.parametrize("idea", [STREAM, REFUSED])
def test_a_wrongly_built_request_is_neither_a_finding_nor_a_pass(tmp_path, idea):
    got = run(tmp_path, idea)[idea["title"]]
    assert got["status"] == "invalid" and got["severity"] == "" and got["judge"]["verdict"] == "not valid" and "runs" not in got["judge"]
    assert got["fault"]["field"] == "output_audio_codec" and got["fault"]["message"] == CODEC and got["fault"]["fix"]["patch"] == {"stream": {"output_audio_codec": "mp3"}}


@pytest.mark.parametrize("key", ["idea:Streaming answers", "*"])
def test_a_saved_fix_is_used_and_shown_when_the_check_runs_again(tmp_path, key):
    got = run(tmp_path, STREAM, {key: {"patch": {"stream": {"output_audio_codec": "mp3"}}}})["Streaming answers"]
    assert got["status"] == "held" and got["fault"] is None
    assert got["judge"]["fix"] == {"stream": {"output_audio_codec": "mp3"}} and got["evidence"][0]["request"]["output_audio_codec"] == "mp3"


def test_a_fix_for_another_check_or_language_is_not_used(tmp_path):
    fixes = {"idea:Other": {"patch": {"stream": {"output_audio_codec": "mp3"}}}, "*": {"language": "ta-IN", "patch": {"speak": {"speaker": "someone_else"}}}}
    assert run(tmp_path, STREAM, fixes)["Streaming answers"]["status"] == "invalid"
    assert run(tmp_path / "b", None, fixes, ids=["G3-x1"])["G3-x1"]["status"] == "held"


def test_a_setting_out_of_range_is_repaired_in_the_idea_itself(tmp_path):
    fault = run(tmp_path, FAST)["Fast speech works"]["fault"]
    assert fault["field"] == "pace" and fault["fix"]["spec"]["steps"][0]["settings"]["pace"] == 2.0 and fault["fix"]["spec"]["must"] == FAST["must"]


def test_a_refusal_the_check_asked_for_is_left_alone(tmp_path):
    meant = {**FAST, "title": "Too fast is refused", "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"step": "s", "status": "refused"}]}
    assert run(tmp_path, meant)["Too fast is refused"]["status"] == "held"
    fixed = run(tmp_path / "b", None, ids=["G1-x1", "G2-x1"])
    assert {item["status"] for item in fixed.values()} == {"held"}, "too long and empty text are what these checks send on purpose"


def test_a_speaker_the_check_chose_itself_is_not_our_mistake():
    step = {"op": "speak", "request": {"speaker": "chosen", "language_code": "hi-IN"}, "response": {"status": 400, "message": "400: Speaker 'chosen' is not compatible with model x. Available speakers for this model are: asha_hi_customer, b_ta_y"}}
    assert repair.diagnose([step], {"speak": {"speaker": "usual"}}) is None
    fault = repair.diagnose([step], {"speak": {"speaker": "chosen"}})
    assert fault["field"] == "speaker" and fault["fix"]["patch"] == {"speak": {"speaker": "asha_hi_customer"}}


@pytest.mark.parametrize("message", ["Text must be at most 2500 characters for this model", "Dictionary not found", "text is empty", ""])
def test_messages_about_the_text_or_a_dictionary_are_not_called_our_mistake(message):
    step = {"op": "speak", "request": {"text": "x"}, "response": {"status": 400, "message": message}}
    assert repair.diagnose([step], {"speak": {}}) is None


@pytest.mark.parametrize("patch", [{"speak": {"text": "other words"}}, {"speak": {"model": "other"}}, {"speak": {"dict_id": "p_1"}}, {"speak": {"output_audio_codec": "mp3"}}, {"dict_get": {}}, {"stream": {"pace": 99}}, [], {"speak": {"speaker": "A b"}}])
def test_a_fix_may_only_change_how_a_request_is_built(patch):
    assert repair.patch_problems(patch)


ITEM = {"id": "N-1", "title": "Fast speech works", "asks": "?", "status": "invalid", "detail": "", "spec": FAST,
        "evidence": [{"op": "speak", "request": {"model": "secret-model", "dict_id": "p_0a1b2c3d"}, "response": {"status": 400, "message": "400: pace"}}]}


def test_a_model_can_repair_an_idea_but_not_what_it_has_to_show():
    seen = []
    changed = {**FAST, "title": "New title", "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"step": "s", "status": "refused"}], "steps": [{**FAST["steps"][0], "settings": {"pace": 1.5}}]}

    def think(prompt, most=500):
        seen.append(prompt)
        return "Sure:\n" + json.dumps({"why": "Too fast.", "patch": {"speak": {}, "stream": {}}, "spec": changed}), {}
    fix = repair.ask(think, ITEM, "secret-model", "use a normal speed")
    assert fix["spec"] == {**FAST, "steps": changed["steps"]} and fix["patch"] == {}
    assert "use a normal speed" in seen[0] and "secret-model" not in seen[0] and "p_0a1b2c3d" not in seen[0]


@pytest.mark.parametrize("reply", ["no idea", json.dumps({"why": "", "patch": {}, "spec": None, "cannot": "The request is fine."})])
def test_a_model_that_finds_nothing_says_so(reply):
    with pytest.raises(ValueError):
        repair.ask(lambda prompt, most=500: (reply, {}), ITEM)


def test_the_page_can_ask_for_a_fix_without_a_key_and_has_every_fix_checked():
    import bridge
    fault = {"fix": {"patch": {"stream": {"output_audio_codec": "mp3"}}, "spec": None, "why": "w"}}
    made = json.loads(bridge.fix_check(json.dumps({**ITEM, "fault": fault}), "", "", "", "", False, False))
    assert made["by"] == "built-in rules" and made["patch"] == fault["fix"]["patch"] and not made["problem"]
    with pytest.raises(ValueError, match="know no fix"):
        bridge.fix_check(json.dumps(ITEM), "", "", "", "", False, False)
    assert json.loads(bridge.vet_fix("N-1", json.dumps({"speak": {"text": "x"}}), "", "", False, False))["problem"].startswith("Not saved")
    assert not json.loads(bridge.vet_fix("N-1", "{}", json.dumps(FAST), "", False, False))["problem"]


def test_a_refused_stream_keeps_its_words():
    class Http:
        def request(self, *args, **more):
            return type("R", (), {"status_code": 400, "headers": {}, "content": b"{}", "json": lambda self: {"error": {"message": CODEC}}})()
    answer = Sarvam("abc", http=Http(), sleep=lambda s: None).stream({})
    assert answer.status == 400 and answer.body["error"]["message"] == CODEC


# Why Scout came back with nothing

def chat(content, reason="stop"):
    sent = {}

    class Http:
        def post(self, path, timeout, json):
            sent.update(json)
            return type("R", (), {"status_code": 200, "json": lambda self: {"choices": [{"message": {"content": content}, "finish_reason": reason}]}})()
    return Http(), sent


def test_the_model_does_not_spend_its_answer_on_thinking():
    from offscript.deepseek import MODEL, TOKEN_FACTORY_MODEL, DeepSeek
    http, sent = chat("hi")
    DeepSeek("abc", http, TOKEN_FACTORY_MODEL).think("x", 3000)
    assert sent["reasoning_effort"] == "none" and sent["max_tokens"] == 3000
    http, sent = chat("hi")
    DeepSeek("abc", http, MODEL).think("x")
    assert "reasoning_effort" not in sent
    with pytest.raises(ApiError, match="length"):
        DeepSeek("abc", chat(None, "length")[0]).think("x")


def test_ideas_survive_a_wrapper_and_a_reply_that_was_cut_off():
    whole = json.dumps([STREAM, FAST])
    for reply in (whole, "```json\n" + whole + "\n```", json.dumps({"checks": [STREAM, FAST]})):
        assert [i["title"] for i in spec.from_model(lambda p, m: (reply, {}), [], 400)] == [STREAM["title"], FAST["title"]]
    assert [i["title"] for i in spec.from_model(lambda p, m: (whole[:-40], {}), [], 400)] == [STREAM["title"]]
    with pytest.raises(spec.NoIdeas):
        spec.from_model(lambda p, m: ("I cannot help with that.", {}), [], 400)


def test_a_badly_shaped_idea_is_dropped_and_does_not_stop_the_rest():
    for steps, must in (([None], []), ([{"op": "speak", "as": "s", "text": "x", "settings": None}], [{"status": "accepted"}]), (["speak"], ["held"])):
        assert spec.problems({"title": "t", "asks": "?", "steps": steps, "expected": "what a correct service does", "bypass": "what it must not do", "must": must}, 400)


def test_a_burst_says_why_it_failed_and_does_not_write_the_same_ideas_twice(monkeypatch):
    import bridge
    first = json.loads(bridge.scout(False, "", "", 3, True, "[]"))["ideas"]
    again = json.loads(bridge.scout(False, "", "", 3, True, "[]", have=json.dumps([i["title"] for i in first])))["ideas"]
    assert first and not {i["title"] for i in first} & {i["title"] for i in again}
    monkeypatch.setattr(bridge, "writer", lambda *keys: lambda prompt, most=500: ("Sorry.", {}))
    with pytest.raises(ValueError, match="DeepSeek wrote no ideas"):
        bridge.scout(False, "", "", 3, True, "[]", "key")


# What a run against the real service showed

def test_the_id_of_a_new_dictionary_is_read_the_way_the_service_writes_it_and_the_dictionary_is_removed(tmp_path):
    idea = {"title": "Own dictionary", "asks": "?", "steps": [{"op": "dict_create", "as": "d", "words": {"a": "b"}}, {"op": "dict_get", "as": "g", "id": "$d"}], "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"step": "g", "status": "accepted"}]}
    assert Answer(200, {"dictionary_id": "p_1"}).made_id == "p_1" and Answer(400, {"dictionary_id": "p_1"}).made_id is None
    got = run(tmp_path, idea)["Own dictionary"]
    assert got["status"] == "held" and got["evidence"][1]["request"]["args"] == [got["evidence"][0]["response"]["body"]["dictionary_id"]]


def test_a_dictionary_that_could_not_be_made_is_never_used_with_an_empty_id(tmp_path, monkeypatch):
    monkeypatch.setattr(Picky, "dict_create", lambda self, words, **more: Answer(500))
    idea = {"title": "Own dictionary", "asks": "?", "steps": [{"op": "dict_create", "as": "d", "words": {"a": "b"}}, {"op": "dict_get", "as": "g", "id": "$d|upper"}], "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"step": "g", "status": "refused"}]}
    got = run(tmp_path, idea)["Own dictionary"]
    assert got["status"] == "unclear" and len(got["evidence"]) == 1


MAKE = {"op": "dict_create", "as": "d", "words": {"a": "b"}}


@pytest.mark.parametrize("steps, must", [
    ([MAKE, {"op": "speak", "as": "s", "text": "x", "dict_id": "$d|upper"}], [{"step": "s", "status": "accepted"}]),
    ([MAKE, {"op": "dict_get", "as": "g", "id": "$d|lower"}], [{"step": "g", "status": "refused"}]),
    ([MAKE, {"op": "dict_list", "as": "l"}], [{"step": "l", "not_contains": "$d"}]),
    ([MAKE, {"op": "dict_delete", "as": "x", "id": "$d"}, {"op": "dict_get", "as": "g", "id": "$d"}], [{"step": "g", "status": "accepted"}]),
    ([MAKE, {"op": "dict_get", "as": "g", "id": "$d"}, {"op": "dict_get", "as": "h", "id": "$d"}], [{"ratio": ["g", "h"], "max": 1.5}]),
    ([{"op": "speak", "as": "a", "text": "x"}, {"op": "speak", "as": "b", "text": "x"}], [{"ratio": ["a", "b"], "max": 1.1}]),
])
def test_an_idea_that_a_correct_service_would_fail_is_dropped(steps, must):
    assert spec.problems({"title": "t", "asks": "?", "steps": steps, "expected": "what a correct service does", "bypass": "what it must not do", "must": must}, 400)


def test_a_deleted_dictionary_may_be_looked_for_in_the_list():
    steps = [MAKE, {"op": "dict_delete", "as": "x", "id": "$d"}, {"op": "dict_list", "as": "l"}]
    assert not spec.problems({"title": "t", "asks": "?", "steps": steps, "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"step": "l", "not_contains": "$d"}]}, 400)


def test_the_seed_of_an_idea_is_found_when_the_model_names_a_check():
    assert spec.seed_of({"seed": "G1-x1"}) == "G1" and spec.seed_of({"seed": "nonsense"}) == "new" and spec.seed_of({}) == "new"


def test_ticked_ideas_are_reported_when_the_money_runs_out(tmp_path):
    from dataclasses import replace
    told, both = [], voices()
    both["new"] = replace(both["new"], price_per_1000=10)
    ideas = [{**FAST, "title": f"Idea {n}", "steps": [{"op": "speak", "as": "s", "text": "x" * size}]} for n, size in enumerate((200, 200, 5))]
    why = Surface(Lab(Recorded(Picky((), 3)), both, Budget(1.2), tmp_path), "hi-IN", "payment", 1, None, lambda kind, **data: told.append(data) if kind == "check" else None,
                  queue={"ids": ["G3-x1"], "specs": ideas}).run()
    status = {item["title"]: item["status"] for item in told}
    assert why == "spending limit" and status["Idea 0"] == status["Idea 1"] == "skipped" and status["Idea 2"] == "held"


def test_a_built_in_check_has_to_break_twice(tmp_path, monkeypatch):
    from offscript.surface import Result
    answers = iter([Result("broke", "once"), Result("held", "fine")])
    monkeypatch.setattr(Surface, "g3_x1", lambda self: next(answers))
    got = run(tmp_path, None, ids=["G3-x1"])["G3-x1"]
    assert got["status"] == "unclear" and got["judge"]["runs"] == 2 and got["judge"]["broke_in"] == 1


def answers(**said):
    return lambda prompt, most=500: (json.dumps({"why": "w", "patch": {}, "spec": None, **said}), {})


def test_a_model_is_not_asked_about_requests_that_were_accepted_and_cannot_invent_a_speaker():
    fine = {**ITEM, "spec": None, "evidence": [{"op": "stream", "request": {"speaker": "one_en"}, "response": {"status": 200, "body": {}}}]}
    with pytest.raises(ValueError, match="accepted every request"):
        repair.ask(lambda *a: pytest.fail("asked"), fine)
    invented = answers(patch={"stream": {"speaker": "two_en"}})
    with pytest.raises(ValueError, match="did not list"):
        repair.ask(invented, fine, wish="another voice")
    assert repair.ask(invented, fine, wish="use two_en")["patch"] == repair.ask(invented, fine, wish="x", speakers=["two_en"])["patch"] == {"stream": {"speaker": "two_en"}}


def test_a_setting_a_model_puts_in_the_patch_reaches_only_the_steps_that_set_it():
    idea = {**FAST, "steps": [{"op": "speak", "as": "a", "text": "x"}, {"op": "speak", "as": "s", "text": "x", "settings": {"pace": 9}}]}
    fix = repair.ask(answers(patch={"speak": {"pace": 2}}), {**ITEM, "spec": idea})
    assert fix["patch"] == {} and "settings" not in fix["spec"]["steps"][0] and fix["spec"]["steps"][1]["settings"] == {"pace": 2}


def test_an_idea_that_cannot_run_goes_back_to_the_model_once_with_the_reason():
    bad = {**STREAM, "title": "Broken", "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"ratio": ["t", "x"], "max": 1.5}]}
    why, asked = spec.problems(bad, 400)[0], []

    def think(prompt, most):
        asked.append(prompt)
        return json.dumps([{**FAST, "id": "R-2", "title": "Mended"}]), {}
    out = spec.rewrite(think, [STREAM, bad], [], 400)
    assert [i["title"] for i in out] == [STREAM["title"], "Mended"] and len(asked) == 1 and why in asked[0]
    assert spec.rewrite(think, [STREAM], [], 400) == [STREAM] and len(asked) == 1        # nothing wrong, so nothing is asked


def test_a_second_try_that_is_still_wrong_or_never_comes_changes_nothing():
    bad = {**STREAM, "title": "Broken", "expected": "what a correct service does", "bypass": "what it must not do", "must": [{"ratio": ["t", "x"], "max": 1.5}]}

    def silent(prompt, most):
        raise OSError("no connection")
    for think in (silent, lambda p, m: ("sorry", {}), lambda p, m: (json.dumps([{**bad, "id": "R-1"}]), {}), lambda p, m: (json.dumps([FAST]), {})):
        assert spec.rewrite(think, [bad], [], 400) == [bad]
