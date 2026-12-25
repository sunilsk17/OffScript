import json
from dataclasses import replace

import pytest

from offscript import cli, explore, rules
from offscript.budget import Budget
from offscript.explore import Explorer, again, beliefs, chance, fits, matches
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.sarvam import ApiError

CAUSES = {"digits": {"feeling": ["angry"], "number": ["exact"]}, "ending": {"feeling": ["whisper"]}, "loop": {"speaker": ["second"]}}
ANGRY = {"feeling": "angry", "number": "exact", "speaker": "first", "length": "short"}


def agent(folder, bugs=(), seed=1, often=0.9, limit=1e9, **more):
    return Explorer(Lab(FakeSarvam(bugs, seed, often=often), voices(), Budget(limit), folder), seed=seed, **more)


# The whole loop

@pytest.mark.parametrize("bug", CAUSES)
def test_finds_the_true_cause_and_predicts_with_it(tmp_path, bug):
    x = agent(tmp_path, (bug,), finds=1)
    assert x.run() == "found enough"
    assert x.memory[0]["when"] == CAUSES[bug] and x.memory[0]["held"]


def test_a_healthy_voice_gives_no_ideas_at_all(tmp_path):
    x = agent(tmp_path)
    assert x.run() == "looked everywhere" and not x.memory and not x.unexplained


def test_a_fault_with_no_pattern_is_called_unexplained(tmp_path):
    class Moody(FakeSarvam):
        """Goes wrong often, wherever it is."""
        def speak(self, body, timeout=None):
            if len(self._said) % 5 < 3:
                body = {**body, "text": body["text"].replace(" is ", " was never ").replace(" of ", " off the ")}
            return super().speak(body, timeout)
    x = agent(tmp_path, finds=2)
    x.lab.api = Moody((), 1)
    x.run()
    assert not any(entry["held"] for entry in x.memory)


@pytest.mark.parametrize("most", [10, 37, 90])
def test_the_clip_limit_is_never_passed(tmp_path, most):
    x = agent(tmp_path, ("digits",), max_clips=most)
    assert x.run() == "clip limit" and x.lab.made <= x.made == most


def test_the_spending_limit_stops_it(tmp_path):
    assert agent(tmp_path, ("digits",), limit=0.5).run() == "spending limit"


def test_failed_requests_do_not_stop_it(tmp_path):
    class Shaky(FakeSarvam):
        count = 0

        def speak(self, body, timeout=None):
            Shaky.count += 1
            if Shaky.count % 10 == 0:
                raise ApiError(500, "no")
            return super().speak(body, timeout)
    x = agent(tmp_path, finds=1)
    x.lab.api = Shaky(("loop",), 1, often=1)
    x.run()
    assert x.memory[0]["when"] == CAUSES["loop"]


# Fair predictions

def test_predictions_are_sealed_first_and_use_nothing_already_heard(tmp_path):
    events = []
    x = agent(tmp_path, ("digits",), finds=1, tell=lambda kind, **more: events.append((kind, more)))
    x.run()
    kinds = [kind for kind, _ in events]
    assert kinds.index("locked") < kinds.index("proof") and "look" not in kinds[kinds.index("locked"):]
    rule = x.memory[0]["rule"]
    explored = {clip.line.text for _, clip in x.clips}
    assert not explored & {row["text"] for row in x.memory[0]["rows"]}
    assert [t["fails"] for t in rule["tests"]] == [True] * 4 + [False] * 4
    assert all(matches(rule["when"], t["point"]) is t["fails"] for t in rule["tests"])
    rule["tests"][0]["fails"] = False
    with pytest.raises(rules.BadRule):
        x.prove(rule)


def test_a_wrong_idea_breaks_on_new_messages(tmp_path):
    x = agent(tmp_path, ("digits",))
    wrong = {"when": {"feeling": ["angry"]}, "says": "It happens with the angry feeling"}
    held = [x.prove(x.lock(wrong, "fact:amount"))["held"] for _ in range(3)]
    assert not any(held)


# Ideas

def test_beliefs_follow_the_evidence():
    ideas = [{"when": {"feeling": ["angry"]}}, {"when": {"number": ["exact"]}}, {"when": None}]
    calm = {**ANGRY, "feeling": "sad"}
    assert beliefs(ideas, []) == pytest.approx([1 / 3] * 3)
    worth = beliefs(ideas, [(ANGRY, 4, 4), (calm, 0, 4)])
    assert worth[0] > 0.95 and sum(worth) == pytest.approx(1)
    assert fits(ideas[0], [(ANGRY, 4, 4), (calm, 0, 4)]) and not fits(ideas[1], [(calm, 0, 4)])
    assert chance(ideas[2], ANGRY) == explore.LUCK


GOOD = '[{"when": {"feeling": ["angry"], "number": ["exact"]}, "why": "It rounds."}]'


@pytest.mark.parametrize("reply, used", [
    (f"Here you go: {GOOD} Hope it helps", True), ("I am not sure", False), ("[]", False), ('[{"when": null}]', False), ("[1, 2]", False),
    ('[{"when": {"mood": ["angry"]}}]', False), ('[{"when": {"feeling": ["sad"]}}]', False), ('[{"when": {}}]', False),
    ('[{"when": {"feeling": 5}}]', False), ('[{"when": {"length": ["short", "long"]}}]', False)])
def test_only_usable_ideas_from_the_model_are_taken(tmp_path, reply, used):
    x = agent(tmp_path, think=lambda prompt: reply)
    ideas = x.guess("fact:amount", ANGRY, [])
    assert any(i["by"] == "Sarvam 105B" for i in ideas) is used
    assert len(ideas) == 4 and ideas[-1]["when"] is None and all(i["when"] is None or matches(i["when"], ANGRY) for i in ideas)


def test_a_broken_model_does_not_stop_the_loop(tmp_path):
    def think(prompt):
        raise ApiError(500, "down")
    x = agent(tmp_path, ("loop",), finds=1, think=think)
    x.run()
    assert x.memory[0]["held"]


def test_the_model_never_sees_what_the_voice_said(tmp_path):
    prompts = []
    x = agent(tmp_path, ("digits",), finds=1, think=lambda prompt: prompts.append(prompt) or "[]")
    x.run()
    said = {word for _, clip in x.clips for word in (clip.transcript or "").split() if len(word) > 5}
    assert prompts and not any(word in prompt for prompt in prompts for word in said)


def test_ruled_out_ideas_do_not_come_back(tmp_path):
    x = agent(tmp_path)
    first = [i["when"] for i in x.guess("loop", ANGRY, [])][:-1]
    assert not [i for i in x.guess("loop", ANGRY, first) if i["when"] in first]


# Remembering

def test_checking_again_tells_fixed_from_broken(tmp_path):
    x = agent(tmp_path, ("ending",), finds=1)
    x.run()
    entry = json.loads(json.dumps(x.memory[0]))
    assert again(x, entry)["verdict"] == "still there"
    x.lab.api = FakeSarvam((), 5)
    fixed = again(x, entry)
    assert fixed["verdict"] == "looks fixed" and 0 < fixed["could_be"] < 0.25


def test_a_voice_without_feelings_can_still_be_explored(tmp_path):
    plain = replace(voices()["new"], feelings={})
    x = Explorer(Lab(FakeSarvam(("loop",), 1, often=1), {"new": plain}, Budget(1e9), tmp_path), seed=1, finds=1)
    x.run()
    assert x.memory[0]["when"] == CAUSES["loop"]


def test_commands(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "RUNS", tmp_path)
    cli.main(["explore", "--practice", "--takes", "300"])
    path = tmp_path / "explore-practice" / "learned.json"
    assert path.exists() and "Stopped:" in capsys.readouterr().out
    x = agent(tmp_path / "x", ("loop",), finds=1)
    x.run()
    path.write_text(json.dumps(x.memory), encoding="utf8")
    cli.main(["recheck", str(path), "--practice"])
    assert "the second speaker" in capsys.readouterr().out
    path.write_text("[]", encoding="utf8")
    with pytest.raises(SystemExit, match="nothing to check"):
        cli.main(["recheck", str(path), "--practice"])
