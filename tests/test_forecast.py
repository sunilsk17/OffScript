import json

import pytest

from offscript import forecast, prove, rules
from offscript.budget import Budget
from offscript.explore import Explorer
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.rules import BadRule
from offscript.sarvam import ApiError
from test_proof import draft


class Asked(FakeSarvam):
    """Remembers what Prism was asked, and how many clips existed by then."""
    def __init__(self, *args, answer=None, **more):
        super().__init__(*args, **more)
        self.asked, self.answer, self.spoken = [], answer, 0

    def speak(self, body, timeout=60):
        self.spoken += 1
        return super().speak(body, timeout)

    def judge(self, state, questions):
        if "new messages" not in state:
            return super().judge(state, questions)
        self.asked.append((state, questions, self.spoken))
        if isinstance(self.answer, Exception):
            raise self.answer
        return ({name: {"noul": self.answer} for name in questions}, 100) if self.answer is not None else super().judge(state, questions)


def lab(folder, api):
    return Lab(api, voices(), Budget(1e9), folder)


def explored(folder, **more):
    api = Asked(("digits",), 1, often=0.9, **more)
    x = Explorer(lab(folder, api), "ta-IN", seed=1, finds=1)
    x.run()
    return x.memory[0], api


def test_the_agent_asks_prism_and_scores_it_the_same_way(tmp_path):
    entry, api = explored(tmp_path)
    result = entry["forecast"]
    assert result["rule"] == entry["right"] == 8 and result["of"] == 8 and len(result["chances"]) == 8
    assert 0 <= result["prism"] <= 8 and result["simple"] == 4
    assert result["by"] == "a stand-in for Prism"       # a simulation must never pass for the real model


def test_prism_never_sees_the_rule(tmp_path):
    entry, api = explored(tmp_path)
    (state, questions, _), = api.asked
    sent = json.dumps([state, questions], ensure_ascii=False)
    assert entry["says"] not in sent and '"fails"' not in sent and entry["rule"]["fingerprint"] not in sent
    assert state["results so far"] and all(set(row) >= {"went wrong", "takes"} for row in state["results so far"])
    risky = {json.dumps(t["point"]) for t in entry["rule"]["tests"] if t["fails"]}
    order = [json.dumps({k: v for k, v in m.items() if k != "text"}) in risky for m in state["new messages"].values()]
    assert sorted(order) == [False] * 4 + [True] * 4


def test_the_messages_are_mixed():
    class Quiet:
        api, seen = FakeSarvam(), []

        def judge(self, state, questions):
            self.seen.append(list(state["new messages"].values()))
            return {name: {"noul": 0.5} for name in questions}
    work, texts = Quiet(), list("abcdefgh")
    for n in range(20):
        forecast.make(work, {"fingerprint": f"{n}"}, "", texts, "")
    assert all(sorted(seen) == texts for seen in work.seen) and sum(seen == texts for seen in work.seen) == 0


def test_each_answer_belongs_to_its_message():
    class Reader:
        api = FakeSarvam()

        def judge(self, state, questions):
            find = lambda q: next(text for name, text in state["new messages"].items() if f"Look at {name} under" in q["instructions"])
            return {name: {"noul": int(find(q)) / 100} for name, q in questions.items()}
    made = forecast.make(Reader(), {"fingerprint": "x"}, "", [str(n) for n in range(12)], "")
    assert made["chances"] == [n / 100 for n in range(12)]


@pytest.mark.parametrize("answer", [ApiError(500, "no"), "maybe"])
def test_no_answer_from_prism_does_not_stop_the_proof(tmp_path, answer):
    entry, _ = explored(tmp_path, answer=answer)
    assert entry["held"] and entry["forecast"] is None and forecast.in_words(None) == ""


def test_scoring():
    rows = [dict(said=s, yes=y, no=n) for s, y, n in [(True, True, False), (True, False, False), (False, False, True), (False, True, False)]]
    sealed = {"rule": "r", "by": "Prism", "chances": [0.5, 0.9, 0.49, 0.8], "made": 1}
    result = forecast.score(rows, {**sealed, "fingerprint": rules._seal(sealed)})
    assert (result["rule"], result["prism"], result["simple"], result["of"]) == (2, 3, 2, 4)     # row two is in between: nobody is right
    assert forecast.in_words(result) == "Our rule got 2 of 4. Prism got 3. The same guess for every message gets 2."
    with pytest.raises(BadRule):
        forecast.score(rows, {**sealed, "chances": [1, 1, 1, 1], "fingerprint": rules._seal(sealed)})


# With a rule file

def test_a_proof_asks_before_the_first_take_and_only_once(tmp_path):
    rule, api = rules.lock(draft()), Asked((), 3)
    result = prove.prove(lab(tmp_path, api), rule)
    assert [spoken for *_, spoken in api.asked] == [0] and result["held"]
    assert result["forecast"]["rule"] == result["risky_right"] + result["safe_right"] == 16 and result["forecast"]["of"] == 16
    again = prove.prove(lab(tmp_path, api), rule)
    assert len(api.asked) == 1 and again["forecast"] == result["forecast"]


def test_a_forecast_is_never_made_after_recording_began(tmp_path):
    rule, api = rules.lock(draft()), Asked((), 3)
    prove.prove(lab(tmp_path, api), rule)
    (tmp_path / forecast.FILE).unlink()
    assert prove.prove(lab(tmp_path, api), rule)["forecast"] is None and len(api.asked) == 1


def test_an_edited_forecast_is_noticed(tmp_path):
    rule, api = rules.lock(draft()), Asked((), 3)
    prove.prove(lab(tmp_path, api), rule)
    path = tmp_path / forecast.FILE
    saved = json.loads(path.read_text())
    path.write_text(json.dumps({**saved, "chances": [1] * 16}))
    with pytest.raises(BadRule):
        prove.prove(lab(tmp_path, api), rule)


def test_asking_prism_is_paid_for(tmp_path):
    budget = Budget(1)
    Lab(Asked(answer=0.5), voices(), budget, tmp_path).judge({"new messages": {}}, {"a": {}})
    assert budget.by_kind["judging"] == pytest.approx(100 * 4 / 1e6)
