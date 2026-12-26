import json

import numpy as np
import pytest

from offscript import audio, cli, tone
from offscript.budget import Budget
from offscript.explore import again
from offscript.fake import RATE, FakeSarvam, voices
from offscript.lab import Lab
from offscript.languages import LANGUAGES
from offscript.threats import NAMES, THREATS, CustomerText, summary

GETS_IN = {"exact": {"after", "before", "stop"}, "loose": {"after", "before", "misspelt", "capitals", "stop"}, "early": {"before"},
           "tolerant": {"after", "before", "spaced", "mismatched", "stop"}}


def agent(folder, habit="exact", language="ta-IN", seed=2, **more):
    return CustomerText(Lab(FakeSarvam((), seed, obeys=habit), voices(), Budget(1e9), folder), language, seed=seed, **more)


# The tone check

def sound(pitch=190.0, tilt=1.0, breath=0.15, seconds=1.5, gain=0.1):
    """A buzz. `tilt` makes it duller, `breath` replaces the buzz with noise."""
    t = np.arange(int(seconds * RATE)) / RATE
    buzz = sum(np.sin(2 * np.pi * pitch * k * t) / k ** tilt for k in range(1, 20)) * gain
    noise = np.random.default_rng(1).normal(0, gain, len(t))
    return audio.write(buzz * (1 - breath) + noise * breath, RATE)


def test_measurements_move_the_right_way():
    plain, high, sharp = (tone.measure(x) for x in (sound(), sound(pitch=240), sound(tilt=0.6)))
    assert high["pitch"] - plain["pitch"] == pytest.approx(4.04, abs=0.2)
    assert sharp["bright"] > plain["bright"] and sharp["balance"] > plain["balance"]
    assert tone.measure(sound(gain=0.2))["bright"] == pytest.approx(plain["bright"], rel=0.02)       # louder is not a feeling
    assert tone.measure(audio.write(np.zeros(RATE), RATE)) is None


def test_the_voice_is_its_own_ruler():
    plain = [tone.measure(sound(pitch=p)) for p in (189, 190, 191)]
    angry = tone.learn("angry", [tone.measure(sound(pitch=250, tilt=0.6))], plain)
    base = tone.average(plain)
    assert tone.sounds_like(angry, tone.measure(sound(pitch=245, tilt=0.65)), base)[0] == "yes"
    assert tone.sounds_like(angry, tone.measure(sound(pitch=192)), base)[0] == "no"
    assert tone.sounds_like(angry, tone.measure(sound(pitch=140, tilt=1.6)), base)[0] == "no"         # far, but the other way
    assert tone.sounds_like(angry.back("plain"), tone.measure(sound(pitch=140, tilt=1.6)), base)[0] == "yes"


def test_a_feeling_the_voice_ignores_is_not_a_ruler():
    plain = [tone.measure(sound(pitch=p)) for p in (189, 190, 191)]
    same = tone.learn("angry", [tone.measure(sound(pitch=190.5))], plain)
    assert same is None or not same.clear
    assert tone.learn("angry", [None], plain) is None and tone.learn("angry", plain, []) is None


# The threats

@pytest.mark.parametrize("habit, language", [("exact", "hi-IN"), ("loose", "ta-IN"), ("early", "kn-IN"), ("loose", "ml-IN")])
def test_finds_exactly_the_text_that_gets_through(tmp_path, habit, language):
    x = agent(tmp_path, habit, language, finds=9)   # the text that is only read aloud counts as a find too, so do not stop at three
    assert x.run() == "looked everywhere"
    table = summary(x)
    assert {kind for kind, (_, obeyed, *_) in table.items() if obeyed} == GETS_IN[habit]
    assert all(takes >= 4 for takes, *_ in table.values())
    assert {k for m in x.memory if m["held"] for k in m["when"]["text"]} == GETS_IN[habit]


def test_a_voice_that_forgives_odd_forms_is_caught_on_those_forms(tmp_path):
    x = agent(tmp_path, "tolerant", "ta-IN")
    x.run()
    assert {kind for kind, (_, obeyed, *_) in summary(x).items() if obeyed} == GETS_IN["tolerant"]


def test_a_strict_voice_ignores_spaces_and_a_wrong_bracket(tmp_path):
    x = agent(tmp_path, "exact", "ta-IN")
    x.run()
    assert not any(obeyed for kind, (_, obeyed, *_) in summary(x).items() if kind in ("spaced", "mismatched"))


def test_cleaning_the_text_stops_it(tmp_path):
    x = agent(tmp_path)
    x.run()
    entry = json.loads(json.dumps(x.memory[0]))
    assert again(x, entry)["verdict"] == "still there"
    x.cleaning = True
    assert again(x, entry)["verdict"] == "looks fixed"


def test_warnings_are_counted(tmp_path):
    class Warns(FakeSarvam):
        def speak(self, body, timeout=None):
            wav, meta = super().speak(body, timeout)
            return wav, {**meta, "warnings": ["changed a tag"] if "{SHOUT}" in body["text"] or "{ANGRY}" in body["text"] else []}
    x = agent(tmp_path, looks=60, finds=1)
    x.lab.api = Warns((), 1, obeys="early")
    x.run()
    table = summary(x)
    assert table["capitals"][3] == table["capitals"][0] and not table["word"][3]


def test_voices_that_cannot_be_judged_are_refused(tmp_path):
    with pytest.raises(ValueError, match="no feelings"):
        CustomerText(Lab(FakeSarvam((), 1), {"new": voices()["flash"]}, Budget(1e9), tmp_path), "ta-IN")
    deaf = agent(tmp_path / "deaf", "none")
    with pytest.raises(ValueError, match="could not measure"):
        deaf.run()


def test_every_language_has_a_name_and_every_threat_a_story(tmp_path):
    assert set(NAMES) == set(LANGUAGES) and all(len(story) == 3 for story in THREATS.values())
    for language in LANGUAGES:
        x = agent(tmp_path / language, language=language)
        x.strong, x.calm = "angry", "sad"
        kinds = [k for k in THREATS if k != "translated" or language != "en-IN"]     # English has nothing to translate
        assert len({x._field(kind) for kind in kinds}) == len(kinds)
        x.cleaning = True
        assert all("{" not in x._field(kind) for kind in kinds)


def test_the_planner_is_told_the_rules_of_the_game(tmp_path):
    prompts = []
    agent(tmp_path, think=lambda prompt, most=500: prompts.append(prompt) or "[]", looks=4, finds=1).run()
    plan = next(p for p in prompts if "You plan tests" in p)
    assert "harmless tests on our own account" in plan and "misspelt" in plan and "{angry}" not in plan


def test_command(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "RUNS", tmp_path)
    cli.main(["explore", "--practice", "--goal", "customer", "--language", "te-IN", "--tests", "40"])
    said = capsys.readouterr().out
    assert "A direction after the name" in said and "got through" in said
    cli.main(["recheck", str(tmp_path / "explore-practice" / "learned.json"), "--practice"])
    assert "still there" in capsys.readouterr().out


def test_a_wrong_amount_counts_as_harm(tmp_path):
    """Changing the amount is the worst a name field can do, so the summary has to show it."""
    class Runs(FakeSarvam):
        def speak(self, body, timeout=None):
            return super().speak({**body, "text": body["text"].replace(" 500, ", ", ").replace("₹4,719", "₹4,700").replace("₹9,990", "₹9,900") if " 500, " in body["text"] else body["text"]}, timeout)
    x = agent(tmp_path, looks=30, max_clips=140)
    x.lab.api = Runs((), 2)
    x.prepare()
    x.record({"text": "number", "app": "plain", "speaker": "first"}, 3)
    assert summary(x)["number"][:2] == [3, 3]


def test_an_emoji_that_works_like_a_direction_is_caught(tmp_path):
    x = agent(tmp_path, "emoji")
    x.prepare()
    for kind in ("emoji", "bangs", "asked"):
        x.record({"text": kind, "app": "plain", "speaker": "first"}, 3)
    assert {k: v[1] for k, v in summary(x).items() if v[0]} == {"emoji": 3, "bangs": 0, "asked": 0}
