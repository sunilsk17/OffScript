"""Asking or telling, and the listening page that settles it."""

import json
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest

from offscript import audio, checks, report, review
from offscript.agent import Agent, Finding
from offscript.budget import Budget
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.lines import Line, load
from offscript.variants import Variant

RATE = 24000
PAID = Line("paid", "en-IN", "You paid it.")


def spoken(move, noise=0.0, start=150.0):
    """A second of voice that moves by this many semitones over its last 0.3 seconds, then falls silent."""
    t = np.arange(int(1.2 * RATE)) / RATE
    hz = start * 2 ** (np.clip((t - 0.9) / 0.25, 0, 1) * move / 12)
    turn = 2 * np.pi * np.cumsum(hz) / RATE
    wave = sum(np.sin(k * turn) / k for k in range(1, 6)) * 0.1
    wave = np.concatenate([wave, np.zeros(int(0.4 * RATE))])
    return audio.measure(audio.write(wave + np.random.default_rng(1).normal(0, noise, len(wave)), RATE))


def clip(sound, text="You paid it.", transcript="You paid it", **how):
    variant = Variant(**{"family": "plain", "name": "plain", **how})
    return SimpleNamespace(line=PAID, variant=variant, sound=sound, transcript=transcript, facts=[], meaning=None, extra=None, text=text)


@pytest.mark.parametrize("move", [5, 8, 12])
@pytest.mark.parametrize("noise", [0, 0.003])
@pytest.mark.parametrize("start", [110, 220])
def test_the_end_of_the_tune_is_measured(move, noise, start):
    assert spoken(move, noise, start)["rise"] == pytest.approx(move, abs=1.6)
    assert spoken(-move, noise, start)["rise"] < -0.6 * move   # a deep voice falls below what we can follow
    assert abs(spoken(0, noise, start)["rise"]) < 1


def names(flags):
    return {f.check for f in flags}


def test_a_statement_that_goes_up_is_only_a_hint():
    assert checks.sounds_asked(clip(spoken(8))) is True
    assert checks.sounds_asked(clip(spoken(0))) is False
    assert checks.sounds_asked(clip(spoken(-8))) is False
    assert checks.sounds_asked(clip(spoken(3), transcript="You paid it?")) is True
    assert checks.sounds_asked(clip(spoken(3))) is False
    assert not [name for name in names(checks.clip_flags(PAID, clip(spoken(8)), [])) if "question" in name]


def test_a_rise_we_asked_for_is_not_judged():
    up = clip(spoken(8))
    up.line = replace(PAID, text="You paid it?")
    assert checks.sounds_asked(up) is None
    for how in ({"family": "question", "rule": "asks"}, {"family": "midline", "feeling": "shout"}, {"family": "phone", "phone": True}):
        assert checks.sounds_asked(clip(spoken(8), **how)) is None


def test_people_hear_the_hint_and_the_report_calls_it_one(tmp_path, monkeypatch):
    lab = Lab(FakeSarvam((), 3), voices(), Budget(1e9), tmp_path / "clips")
    agent = Agent(lab, load(["lines/english.jsonl"]), workers=1, max_takes=40, seed=3, log=lambda text: None)
    agent.run()
    plain = [c for c in agent.clips.values() if checks.sounds_asked(c) is False]
    for c in plain[:3]:
        c.sound["rise"] = 9.0
    monkeypatch.setattr(review, "votes_path", lambda run: tmp_path / "votes.jsonl")
    page = report.save(agent, tmp_path, "x").read_text(encoding="utf8")
    assert "A hint, not a bug" in page and f"in 3 of {len(plain)} statements" in page and "By ear: waiting for a listener" in page
    items = [i for i in json.loads((tmp_path / "review.json").read_text()) if review.HINT in (i["finding"], *(f for _, f in i["also"]))]
    assert sorted((i["question"], *i["wrong"]) for i in items) == [("asks", "asking")] * 7
    assert not any("question" in f.check for f in agent.findings)


def test_a_question_needs_a_higher_end_than_its_statement():
    question, flat = clip(spoken(8), family="question", rule="asks"), clip(spoken(0), family="question", rule="asks")
    check = "question sounds like a statement"
    assert check not in names(checks.twin_flags(question, clip(spoken(-4)), "asks"))
    assert check in names(checks.twin_flags(flat, clip(spoken(0)), "asks"))
    assert not checks.twin_flags(flat, clip(spoken(8)), "asks")   # the statement itself asks, so it proves nothing


def test_prism_does_not_judge_one_word():
    one = Line("one", "ta-IN", "நாளைக்கு.")
    unsure = clip(spoken(0), transcript="நாளைக்கு")
    unsure.meaning = 0.1
    assert "different meaning" not in names(checks.clip_flags(one, unsure, []))
    longer = replace(PAID, text="You paid it on Monday.")
    assert "different meaning" in names(checks.clip_flags(longer, unsure, []))


def test_the_healthy_voice_never_asks(tmp_path):
    lab = Lab(FakeSarvam((), 3), voices(), Budget(1e9), tmp_path)
    agent = Agent(lab, load(["lines/short.jsonl", "lines/english.jsonl"]), workers=1, max_takes=150, seed=3, log=lambda text: None)
    agent.run()
    assert not [c for c in agent.clips.values() if checks.sounds_asked(c)]


# Listening

def test_the_right_answer_depends_on_the_clip():
    assert review.wrong_answers("asks", clip({}, "You paid it?")) == ["telling"]
    assert review.wrong_answers("asks", clip({}, "You paid it.")) == ["asking"]
    assert review.wrong_answers("mood", clip({}, family="closing", feeling="sad")) == ["same"]
    assert review.wrong_answers("mood", clip({})) == ["changes"]


@pytest.mark.parametrize("answer, said", [("asking", "CONFIRMED"), ("telling", "not confirmed")])
def test_a_statement_heard_as_a_question_is_confirmed(answer, said):
    items = [{"clip": f"{role}{n}.wav", "question": "asks", "role": role, "finding": 1, "wrong": ["asking"]}
             for role in ("suspect", "twin") for n in range(2)]
    votes = {(i["clip"], "asks", "a"): {"answer": answer if i["role"] == "suspect" else "telling"} for i in items}
    assert review.verdict(review.tally(items, votes)[0][1]).startswith(said)


def test_every_question_gets_plain_twins(tmp_path):
    def heard(name, text, **how):
        made = clip({}, text, **how)
        made.path, made.id, made.flags = tmp_path / f"{name}.wav", name, []
        return made
    bad = [heard(f"bad{n}", "You paid it?", family="question", rule="asks") for n in range(3)]
    found = Finding("question sounds like a statement", "S3", PAID, bad[0].variant, 3, 10, clips=bad,
                    control_clips=[heard(f"plain{n}", "You paid it.") for n in range(3)])
    items = review.queue(SimpleNamespace(findings=[found], clips={}))
    assert sorted((i["role"], *i["wrong"]) for i in items) == [("suspect", "telling")] * 3 + [("twin", "asking")] * 2


# Nothing is lost

def test_a_sound_the_older_voice_lacks_is_not_sent_to_it(tmp_path):
    lab = Lab(FakeSarvam((), 0), voices(), Budget(1e9), tmp_path)
    agent = Agent(lab, [PAID], workers=1, log=lambda text: None)
    agent.compare(Finding("long silence", "S3", PAID, Variant("sound", "sigh", sound="sigh"), 5, 10))


def test_a_mistake_of_ours_keeps_the_live_report(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend("live")
    bridge = pytest.importorskip("bridge")
    monkeypatch.setattr(bridge, "RUN", tmp_path)
    lab = Lab(FakeSarvam(("louder",), 0), voices(), Budget(1e9), tmp_path / "clips")
    real, calls, told = lab.take, [], []

    def take(*args):
        calls.append(args)
        if len(calls) == 120:
            raise ValueError("made up")
        return real(*args)

    lab.take = take
    bridge._start(lab, load(["lines/english.jsonl"]), 300, lambda text: told.append(json.loads(text)), 0, families=["setting"])
    done = told[-1]
    assert done["type"] == "done" and "went wrong in OffScript itself" in done["stopped"] and done["errors"] == 1
    assert [t for t in told if t["type"] == "finding"] and done["report"]
