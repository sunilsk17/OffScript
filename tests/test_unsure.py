import json
from types import SimpleNamespace

import pytest

from offscript import checks, cli, facts, review
from offscript.budget import Budget
from offscript.explore import Explorer
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.threats import CustomerText


def clip(status="kept", meaning=0.9, flags=(), text="Please pay ₹90 before Monday."):
    return SimpleNamespace(line=SimpleNamespace(text=text), facts=[facts.Result("amount", status, "", "prism")], meaning=meaning, flags=list(flags))


@pytest.mark.parametrize("given, why", [
    (clip(), ""), (clip("unclear"), "the amount is unclear"), (clip(meaning=0.44), "the meaning is unclear"),
    (clip(meaning=0.5), ""), (clip(meaning=None), ""), (clip(meaning=0.3, text="Tomorrow."), ""),        # Prism is unsure about one word on its own
    (clip(flags=[checks.Flag("tone is unclear", "S3", "")]), "the tone is unclear"),
    (clip("unclear", flags=[checks.Flag("loop", "S2", "")]), "")])       # already called wrong
def test_when_the_machine_is_not_sure(given, why):
    assert checks.doubt(given) == why


class Vague(FakeSarvam):
    """Prism is unsure about every third clip."""
    def judge(self, state, questions):
        answers, tokens = super().judge(state, questions)
        if "script" in state and len(self._said) % 3 == 0:
            answers["meaning"] = {"noul": 0.4}
        return answers, tokens


def explored(folder, api, Loop=Explorer, **more):
    x = Loop(Lab(api, voices(), Budget(1e9), folder), "ta-IN", seed=2, **more)
    x.run()
    return x


def test_unsure_clips_hide_among_sure_ones(tmp_path):
    x = explored(tmp_path, Vague(("digits",), 2, often=0.9), finds=1)
    items = review.loop_queue(x)
    roles = [item["role"] for item in items]
    assert {role: roles.count(role) for role in set(roles)} == {"unsure": review.UNSURE, "suspect": review.SURE, "passed": review.SURE}
    assert roles != sorted(roles) and len({item["clip"] for item in items}) == len(items)
    assert {bool(item["why"]) for item in items if item["role"] != "unsure"} == {False}
    assert len(x.heard) == x.made > len(x.clips)        # the proofs count too


def test_a_tone_question_never_gives_the_answer_away(tmp_path):
    x = explored(tmp_path, FakeSarvam((), 2, obeys="loose"), CustomerText, finds=1)
    items = [i for i in review.loop_queue(x) if i["question"] == "tone"]
    assert {i["role"] for i in items} >= {"suspect", "passed"}       # both sorts get the same question
    points = {c.path.name: p for p, c in x.heard}
    assert all(i["wrong"] == (["angry", "calm"] if points[i["clip"]]["text"] == "stop" else ["angry"]) for i in items)
    assert all(set(i["wrong"]) < {a for a, _ in review.QUESTIONS["tone"][1]} for i in items)


def test_the_page_never_shows_why_or_which(tmp_path, monkeypatch):
    item = {"clip": "a.wav", "line": "Hello", "language": "ta-IN", "question": "tone", "role": "unsure", "finding": None, "also": [], "wrong": ["angry"], "why": "secret"}
    (tmp_path / "review.json").write_text(json.dumps([item]))
    monkeypatch.setattr(review, "ROOT", tmp_path)
    page, sent = review.handler("run", tmp_path), []
    fake = SimpleNamespace(path="/items", _ours=lambda: True, _send=lambda status, body=b"", kind="": sent.append(body))
    page.do_GET(fake)
    told = json.loads(sent[0])
    assert told["items"] == [{"clip": "a.wav", "line": "", "language": "ta-IN", "question": "tone"}] and told["languages"]["or-IN" if "or-IN" in told["languages"] else "od-IN"] == "Odia"


def votes(*rows):
    return {(name, "words", by): {"answer": answer} for name, by, answer in rows}


def item(name, role, finding=None):
    return {"clip": name, "question": "words", "role": role, "finding": finding, "wrong": ["different"]}


def test_people_settle_what_the_machine_could_not():
    items = [item("s1", "suspect", 1), item("p1", "passed"), item("p2", "passed"), item("t1", "twin", 1), item("h1", "suspect", review.HINT),
             item("u1", "unsure"), item("u2", "unsure"), item("u3", "unsure"), item("u4", "unsure")]
    found = review.agreement(items, votes(
        ("s1", "A", "different"), ("s1", "B", "different"), ("p1", "A", "different"), ("p1", "B", "different"), ("p2", "A", "exact"),
        ("u1", "A", "different"), ("u1", "B", "different"), ("u2", "A", "exact"), ("u2", "B", "exact"),
        ("u3", "A", "exact"), ("u3", "B", "different"), ("u4", "A", "exact"), ("u4", "B", "unsure")))
    assert (found["agreed"], found["judged"], found["sure"], found["people"]) == (1, 2, 3, 2)     # one answer is not enough for p2
    assert (found["wrong"], found["fine"], found["open"]) == (["u1"], ["u2"], ["u3", "u4"])
    first, second = review.agreement_says(found)
    assert "1 of 2" in first and "4 clips" in second and "2 still need" in second


def test_unsure_clips_never_count_for_or_against_a_finding():
    counts, passed = review.tally([item("u1", "unsure")], votes(("u1", "A", "different")))
    assert counts == {} and passed == [0, 0]


def test_nothing_is_claimed_before_anyone_listened():
    says = review.agreement_says(review.agreement([item("s1", "suspect", 1)], {}))
    assert len(says) == 1 and "Nobody can say yet" in says[0]


def test_commands(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "RUNS", tmp_path)
    monkeypatch.setattr(review, "ROOT", tmp_path)
    cli.main(["explore", "--practice", "--language", "te-IN", "--tests", "6"])
    assert (tmp_path / "explore-practice" / "review.json").exists()
    assert "offscript review" not in capsys.readouterr().out        # nobody should be sent to listen to beeps
    cli.main(["agree", "--name", "explore-practice"])
    assert "People who listened: 0" in capsys.readouterr().out
