import json
from pathlib import Path

import pytest
import yaml

from offscript import review
from offscript.__main__ import main
from offscript.engine import WAITING, Campaign, CampaignError, Engine
from offscript.fake import FakeVoice
from offscript.planner import ModelPlanner
from offscript.report import write
from offscript.sarvam import ApiError

DEMO = Path(__file__).resolve().parent.parent / "testlines" / "public" / "demo.yaml"
PLANTED = {"loan-rush-fact-amount", "visit-direction-voice"}


def faults(rate=1):
    """The demo's planted faults. By default they happen every time, so tests are not left to luck."""
    fake = Campaign(DEMO).fake
    return {**fake, "faults": [{**f, "rate": rate} for f in fake["faults"]]}


def build(tmp_path, voice=None, seed=1, **kw):
    c = Campaign(DEMO)
    kw.setdefault("max_clips", 300)
    voice = voice or FakeVoice(**faults(), seed=seed)
    return Engine(c, voice, tmp_path / "run", say=lambda *_: None, votes=tmp_path / "votes.db", **kw)


def status(e):
    return {s["id"]: s["status"] for s in e.store.suspects()}


def vote(e, answer):
    """answer(listener, arm, question) for every clip of every waiting batch."""
    store = review.Store(e.votes)
    for s in e.store.suspects(WAITING):
        folder, questions, rows = review.load_run(e.batch(s))
        for code, row in store.codes(folder.name, rows).items():
            for who in ("a", "b"):
                store.add(code, who, {q["id"]: answer(who, row["arm"], q) for q in questions})


def truthful(who, arm, q):
    if arm != "changed":
        return {"tone": "Calm", "extra": "No", "fact": "9,990"}[q["id"]]
    return {"tone": "Angry or upset", "extra": "Yes", "fact": "9,900"}[q["id"]]


def test_finds_the_planted_faults_and_waits_for_people(tmp_path):
    e = build(tmp_path)
    assert e.run() == "people"
    assert PLANTED <= {k for k, v in status(e).items() if v == WAITING}
    # The unknown bracket really is read aloud, so it is the only other suspect.
    assert set(status(e)) == PLANTED | {"visit-nonsense-spoken"}
    assert "confirmed" not in status(e).values()
    loan = next(s for s in e.store.suspects() if s["id"] == "loan-rush-fact-amount")
    assert loan["dropped"] == [0, 2] and loan["notes"]["other speaker"] == "same fault"


def test_finds_a_fault_that_only_happens_sometimes(tmp_path):
    found = 0
    for seed in range(8):
        e = build(tmp_path / str(seed), FakeVoice(**faults(.7), seed=seed))
        e.run()
        found += status(e).get("loan-rush-fact-amount") == WAITING
    assert found >= 5        # three screening takes can miss it, about 1 time in 37


@pytest.mark.parametrize("seed", range(12))
def test_a_clean_voice_never_reaches_people(tmp_path, seed):
    e = build(tmp_path, FakeVoice([], markup=r"~\w+~|\[\w+\]", seed=seed))
    assert e.run() == "done" and WAITING not in status(e).values()


def test_people_decide(tmp_path):
    e = build(tmp_path)
    e.run()
    assert e.run() == "people"                      # nothing changes without votes
    vote(e, truthful)
    assert e.run() == "done"
    assert set(status(e).values()) == {"confirmed"}
    assert "a: odd in 5 of 5 changed clips and 0 of 5 plain clips" in write(e).read_text(encoding="utf-8")


def test_people_can_reject_or_disagree(tmp_path):
    e = build(tmp_path)
    e.run()
    vote(e, lambda who, arm, q: truthful(who, "plain", q))
    e.run()
    assert set(status(e).values()) == {"rejected"}
    e2 = build(tmp_path / "two")
    e2.run()
    vote(e2, lambda who, arm, q: truthful(who, arm if who == "a" else "plain", q))
    e2.run()
    assert set(status(e2).values()) == {"listeners disagree"}


def test_not_sure_is_not_a_yes(tmp_path):
    e = build(tmp_path)
    e.run()
    vote(e, lambda who, arm, q: "Not sure")
    e.run()
    assert "confirmed" not in status(e).values()


def test_a_fault_in_the_plain_voice_is_not_blamed_on_emotion(tmp_path):
    e = build(tmp_path, FakeVoice([{"when": "ninety", "say": ["hundred ninety", "hundred"]}],
                                  markup=r"~\w+~|\[\w+\]"))
    e.run()
    assert set(status(e)) == {"loan-plain-fact-amount"}
    s = e.store.suspects()[0]
    assert s["notes"]["repeat"]["verdict"] == "plain voice also fails" and s["status"] == WAITING


@pytest.mark.parametrize("limit", [10, 27, 40])
def test_budget_is_never_passed_and_raising_it_continues(tmp_path, limit):
    e = build(tmp_path, max_clips=limit)
    assert e.run() == "budget" and e.voice.tts_calls <= limit
    e.max_clips = 300
    assert e.run() == "people" and PLANTED <= set(status(e))


def test_when_clips_run_out_repeated_suspects_still_reach_people(tmp_path):
    e = build(tmp_path, max_clips=75)       # exactly screening plus fresh takes for three suspects
    assert e.run() == "people" and e.voice.tts_calls == 75
    assert set(status(e).values()) == {WAITING}


def test_resumes_after_a_crash_without_repeating_clips(tmp_path):
    class Dies(FakeVoice):
        left = 50

        def speak(self, *a):
            self.left -= 1
            if self.left < 0:
                raise KeyboardInterrupt
            return super().speak(*a)
    e = build(tmp_path, Dies(**faults()))
    with pytest.raises(KeyboardInterrupt):
        e.run()
    before = {t["id"] for t in e.store.takes() if t["status"] == "ok"}
    again = build(tmp_path)
    again.run()
    assert before <= {t["id"] for t in again.store.takes()} and PLANTED <= set(status(again))


def test_service_errors_stop_the_run(tmp_path):
    class Down(FakeVoice):
        def __init__(self, fatal):
            super().__init__()
            self.fatal = fatal

        def speak(self, *a):
            self.tts_calls += 1
            raise ApiError("HTTP 000", self.fatal)
    e = build(tmp_path, Down(True))
    assert e.run() == "error" and e.voice.tts_calls <= 2
    e = build(tmp_path / "b", Down(False))
    assert e.run() == "error" and e.voice.tts_calls <= 5


def test_clips_with_warnings_are_never_evidence(tmp_path):
    class Warns(FakeVoice):
        def speak(self, *a):
            return super().speak(*a)[0], ["careful"]
    e = build(tmp_path, Warns(**faults()))
    assert e.run() == "done" and status(e) == {}


@pytest.mark.parametrize("reply", ['{"action": "confirm", "reason": "x"}', "not json", "[]", "null", None])
def test_a_bad_planner_reply_cannot_break_the_loop(tmp_path, reply):
    class Api:
        def choose(self, system, facts, options):
            if reply is None:
                raise ApiError("down")
            return reply
    e = build(tmp_path, planner=ModelPlanner(Api()))
    assert e.run() == "people" and PLANTED <= set(status(e))


def test_planner_sees_no_transcripts(tmp_path):
    seen = []

    class Api:
        def choose(self, system, facts, options):
            seen.append(json.dumps(facts))
            return json.dumps({"action": options[0], "reason": "r"})
    build(tmp_path, planner=ModelPlanner(Api())).run()
    assert seen and not any("rupees" in s or "Asha" in s or "appointment" in s for s in seen)


def test_changing_the_lines_or_model_mid_campaign_is_refused(tmp_path):
    build(tmp_path)
    with pytest.raises(CampaignError, match="voice model"):
        build(tmp_path, model="other")


@pytest.mark.parametrize("change", [lambda d: d["cases"][0].update(kind="x"), lambda d: d["cases"][2].pop("anchor"),
                                    lambda d: d["cases"].append(d["cases"][0]), lambda d: d.update(name="../x"),
                                    lambda d: d["cases"][1].update(parts=["x" * 501])])
def test_bad_test_files_are_refused(tmp_path, change):
    d = yaml.safe_load(DEMO.read_text(encoding="utf-8"))
    change(d)
    (tmp_path / "bad.yaml").write_text(yaml.safe_dump(d), encoding="utf-8")
    with pytest.raises(CampaignError):
        Campaign(tmp_path / "bad.yaml")


def test_command_line(tmp_path, capsys):
    assert main(["plan", str(DEMO)]) == 0
    assert main(["run", str(DEMO), "--max-clips", "200", "--runs", str(tmp_path)]) == 0
    assert "Waiting for people" in capsys.readouterr().out
    assert (tmp_path / "demo" / "report.md").exists()
