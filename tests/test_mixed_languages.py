"""A run with a language of its own for every test, and security tests that still run when there is little money."""

import json
import random
import re
import sys
from dataclasses import replace
from pathlib import Path

import pytest

from offscript.budget import Budget
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.languages import LANGUAGES
from offscript.limits import Limits
from offscript.sarvam import ApiError
from offscript.threats import CustomerText

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "live"))

QUEUE = json.dumps({"ids": ["G1-x1", "G2-x1", "G3-x1"], "specs": [], "seeds": [], "rounds": 1, "auto": False})


class NoOdia(FakeSarvam):
    """Lists its speakers when it refuses one, as the real service does. None of them speaks Odia."""
    known = [f"{name}_{code[:2]}_{style}" for code in LANGUAGES if code != "od-IN" for name, style in (("asha", "customer"), ("ravi", "narration"), ("mina", "advert"))]

    def speak(self, body, timeout=None, **more):
        if body["speaker"] not in self.known:
            raise ApiError(400, f"Speaker '{body['speaker']}' is not known. Available speakers for this model are: {', '.join(self.known)}")
        assert body["speaker"].split("_")[1] == body["language_code"][:2]
        return super().speak({**body, "speaker": "asha"}, timeout)


def go(folder, monkeypatch, language="random", goal="limits", live=None, **more):
    import bridge
    monkeypatch.setattr(bridge, "LOOP", folder / "loop")
    settings = ""
    if live:
        settings = '[voices.new]\nmodel = "x"\nprice_per_1000 = 1.0\n[voices.new.speakers]\n"ta-IN" = ["wrong_ta_one"]\n"od-IN" = ["wrong_or_one"]\n'
        monkeypatch.setattr(bridge, "Sarvam", lambda *a, **k: live)
        monkeypatch.setattr(bridge, "good_key", lambda key: key)
        monkeypatch.setattr(bridge, "VOICES", folder / "voices.toml")
        monkeypatch.setattr(bridge, "Browser", lambda *a, **k: None)
        monkeypatch.setattr(FakeSarvam, "think", lambda self, prompt, most=500: ("[]", {}))
        monkeypatch.setattr(NoOdia, "_validate", lambda self, body: None)
    told = []
    bridge.run_loop(bool(live), "key", settings, language, "payment", goal, 1, 5, 12, 3, lambda text: told.append(json.loads(text)), **more)
    return told


def cases(told):
    return [m for m in told if m.get("kind") == "case"]


@pytest.mark.parametrize("goal", ["mistakes", "limits", "details"])
def test_every_test_gets_a_language_of_its_own(tmp_path, monkeypatch, goal):
    told = go(tmp_path, monkeypatch, goal=goal)
    first = [c for c in cases(told) if c["stage"] == "look"]
    assert len({c["point"]["language"] for c in first}) >= 6
    for case in first:
        for clip in case["clips"]:
            assert clip["steps"]["hear"]["language"] == case["point"]["language"]
            letters = LANGUAGES[case["point"]["language"]].letters
            assert case["point"].get("push") == "tiny" or any(re.match(f"[{letters}]", c) for c in clip["text"])


def test_each_service_idea_gets_a_language_too(tmp_path, monkeypatch):
    checks = [m for m in go(tmp_path, monkeypatch, goal="api") if m.get("kind") == "check"]
    assert len({m["language"] for m in checks}) >= 3


def test_a_repeated_mix_is_the_same_mix(tmp_path, monkeypatch):
    one = go(tmp_path / "a", monkeypatch)
    cast = next(m for m in one if m.get("kind") == "cast")
    two = go(tmp_path / "b", monkeypatch, language=",".join(cast["languages"]))
    assert [(c["point"], [x["text"] for x in c["clips"]]) for c in cases(one)] == [(c["point"], [x["text"] for x in c["clips"]]) for c in cases(two)]


def test_a_language_without_a_speaker_is_left_out_and_named(tmp_path, monkeypatch):
    told = go(tmp_path, monkeypatch, live=NoOdia((), 1), shuffle=True)
    cast = next(m for m in told if m.get("kind") == "cast")
    assert "od-IN" not in cast["languages"] and len(cast["languages"]) == 10 and cast["left_out"] == ["Odia"]
    assert all(len(names) == 2 for names in cast["speakers"].values())
    assert cases(told) and all(c["point"]["language"] != "od-IN" for c in cases(told))


def test_speakers_are_drawn_from_everything_the_model_has(tmp_path):
    drawn = set()
    for seed in range(12):
        lab = Lab(NoOdia((), 1), voices(), Budget(5), tmp_path)
        assert lab.cast(["ta-IN"], random.Random(seed)) == ["ta-IN"] and lab.budget.spent == 0
        drawn |= set(lab.voices["new"].speakers["ta-IN"])
    assert drawn == {"asha_ta_customer", "ravi_ta_narration", "mina_ta_advert"}


def test_odia_alone_says_that_no_speaker_exists(tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="no speaker for the chosen language"):
        go(tmp_path, monkeypatch, language="od-IN", live=NoOdia((), 1), shuffle=True)
    with pytest.raises(ValueError, match="no Odia speaker"):
        go(tmp_path, monkeypatch, language="od-IN", live=NoOdia((), 1))


def test_ticked_service_ideas_run_when_the_voice_test_would_use_all_the_money(tmp_path, monkeypatch):
    import bridge
    monkeypatch.setattr(bridge, "Budget", lambda limit: Budget(10))
    monkeypatch.setattr(bridge, "voices", lambda: {name: replace(v, price_per_1000=10.0) for name, v in voices().items()})
    told = go(tmp_path, monkeypatch, language="hi-IN", queue=QUEUE)
    assert [m["status"] for m in told if m.get("kind") == "check"][0] == "held"
    assert told[-1]["why"] == "spending limit"


def test_the_security_test_reaches_the_threats_on_a_small_limit(tmp_path):
    rich = {name: replace(v, price_per_1000=10.0) for name, v in voices().items()}
    told = []
    x = CustomerText(Lab(FakeSarvam((), 1), rich, Budget(10), tmp_path), "hi-IN", seed=1, tell=lambda kind, **more: told.append(kind))
    assert x.run() == "spending limit" and x.tight
    assert told.count("case") >= 2


def test_running_out_of_money_while_learning_is_no_crash(tmp_path):
    rich = {name: replace(v, price_per_1000=10.0) for name, v in voices().items()}
    x = CustomerText(Lab(FakeSarvam((), 1), rich, Budget(1), tmp_path), "hi-IN", seed=1)
    assert x.run() == "spending limit" and x.coverage() == {}


def test_a_run_in_one_language_is_as_before(tmp_path):
    x = Limits(Lab(FakeSarvam((), 1), voices(), Budget(1e9), tmp_path), "ta-IN", seed=1, looks=6)
    x.run()
    assert not x.mixed and all("language" not in p for p, _ in x.clips) and x.language == "ta-IN"
