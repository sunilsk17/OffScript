"""Ask for a feeling: does it come?"""

import importlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from offscript import audio, cli, details, feelings
from offscript.budget import Budget
from offscript.checks import doubt
from offscript.fake import FLAT, RATE, FakeSarvam, voices
from offscript.feelings import Feelings, compare, in_words, measure, summary
from offscript.lab import Lab

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "live"))


def agent(folder, bugs=(), language="ta-IN", seed=2, **more):
    return Feelings(Lab(FakeSarvam(bugs, seed, often=0.85, acts=True), voices(), Budget(1e9), folder), language, seed=seed, **more)


def sound(pitch=190.0, gain=0.1, breath=0.0, seconds=1.5, wobble=0.0):
    """A buzz with edges, so that it has an end. `breath` replaces the buzz with noise."""
    t = np.arange(int(seconds * RATE)) / RATE
    phase = 2 * np.pi * np.cumsum(pitch * 2 ** (wobble * np.sin(2 * np.pi * 1.5 * t) / 12)) / RATE
    wave = sum(np.sin(k * phase) / k for k in range(1, 20)) * gain * (1 - breath) + np.random.default_rng(1).normal(0, gain, len(t)) * breath
    return measure(audio.write(np.concatenate([np.zeros(2400), wave, np.zeros(2400)]), RATE))


PLAIN = sound()


@pytest.mark.parametrize("asked, take, verdict", [
    ("angry", sound(pitch=230, gain=0.2), "yes"), ("angry", sound(), "no"), ("angry", sound(pitch=191, gain=0.102), "no"),
    ("angry", sound(pitch=150, gain=0.05), "wrong way"), ("sad", sound(pitch=160, gain=0.06, seconds=1.8), "yes"), ("sad", sound(pitch=230, gain=0.2), "wrong way"),
    ("happy", sound(pitch=230, wobble=3), "yes"), ("whisper", sound(breath=1.0), "yes"), ("angry", sound(breath=1.0), "unsure"),
    ("angry", sound(pitch=230), "unsure"), ("proud", sound(pitch=230, gain=0.2), "unsure")])
def test_the_verdict_follows_the_sound(asked, take, verdict):
    assert compare(asked, take, PLAIN)["verdict"] == verdict


def test_the_reasons_are_words_a_listener_can_check():
    said = in_words(compare("angry", sound(pitch=230, gain=0.2), PLAIN))
    assert "3.3 semitones higher" in said and "6 dB louder" in said
    assert in_words(compare("angry", PLAIN, PLAIN)) == "nothing a listener would notice"
    assert measure(audio.write(np.zeros(RATE), RATE)) is None


def test_a_voice_that_acts_well_passes_every_feeling(tmp_path):
    x = agent(tmp_path)
    assert x.run() == "looked everywhere" and not x.memory and not x.unexplained
    assert all(takes and yes == takes for takes, yes, *_ in summary(x).values())


@pytest.mark.parametrize("bug, cause", [("flatsecond", {"speaker": ["second"]}), ("flatlong", {"length": ["long"]}), ("flatsad", {"style": ["sad"]})])
def test_it_finds_where_a_feeling_goes_missing(tmp_path, bug, cause):
    x = agent(tmp_path, (bug,), language="hi-IN")
    x.run()
    assert [(e["check"], e["when"], e["held"]) for e in x.memory] == [("feeling is missing", cause, True)]


def test_every_take_carries_what_a_person_needs_to_judge_it(tmp_path):
    told = []
    x = agent(tmp_path, looks=4, tell=lambda kind, **more: told.append((kind, more)))
    x.run()
    clips = [c for kind, more in told if kind == "case" for c in more["clips"]]
    assert clips and all(c["feeling"]["asked"] and c["feeling"]["noticed"] and (tmp_path / c["feeling"]["plain_clip"]).exists() for c in clips)
    assert json.dumps(clips)


def test_an_unclear_feeling_goes_to_a_person(tmp_path):
    x = agent(tmp_path, looks=2)
    x.run()
    clip = x.heard[0][1]
    clip.flags = [feelings.Flag("tone is unclear", feelings.S3, "")]
    assert doubt(clip) == "the tone is unclear"


def test_a_voice_without_feelings_is_refused(tmp_path):
    with pytest.raises(ValueError, match="no feelings"):
        Feelings(Lab(FakeSarvam((), 1), {"new": voices()["flash"]}, Budget(1e9), tmp_path), "ta-IN")


@pytest.mark.parametrize("most", [3, 17, 80])
def test_plain_takes_count_towards_the_limit(tmp_path, most):
    x = agent(tmp_path, ("flatsad",), max_clips=most)
    x.run()
    assert x.made <= most


# The page

def test_the_page_can_run_the_new_tests_and_make_a_plain_take(tmp_path, monkeypatch):
    import bridge
    monkeypatch.setattr(bridge, "LOOP", tmp_path / "loop")
    for goal in ("feelings", "details"):
        told = []
        bridge.run_loop(False, "", "", "hi-IN", "payment", goal, 1, 5, 8, 3, lambda text: told.append(json.loads(text)), "{}", "", 1)
        done = next(m for m in told if m.get("kind") == "done")
        assert done["hidden"][0] in {**FLAT, **details.FAULTS}.values() and done["feelings" if goal == "feelings" else "kinds"]
        named = {m["name"] for m in told if m["type"] == "sound"}
        assert all(c["feeling"]["plain_clip"] in named for m in told if m.get("kind") == "case" for c in m["clips"] if c["feeling"])
    clip = next(c for m in told if m.get("kind") == "case" for c in m["clips"] if "{angry}" in c["sent"])

    class Sound(bytes):
        def to_bytes(self):
            return bytes(self)
    wav = Sound((tmp_path / "loop" / clip["clip"]).read_bytes())
    out = json.loads(bridge.redo("plain", json.dumps({"request": clip["steps"]["speak"]["request"], "text": clip["text"], "asked": "angry"}), wav, False, "", ""))
    assert out["feeling"]["verdict"] == "yes" and (tmp_path / "loop" / out["clip"]).exists()


def test_every_module_can_be_loaded_first():
    """The browser loads them in another order than the command line does."""
    root = Path(feelings.__file__).parent
    names = [p.stem for p in root.glob("*.py") if p.stem != "__init__"]
    code = "import importlib, sys\nfor name in sys.argv[1:]:\n    for old in [m for m in sys.modules if m.startswith('offscript')]: del sys.modules[old]\n    importlib.import_module('offscript.' + name)"
    assert subprocess.run([sys.executable, "-c", code, *names], capture_output=True, text=True).stderr == ""


def test_the_command(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "RUNS", tmp_path)
    for goal, says in (("feelings", "Did each feeling come through?"), ("details", "A date in figures")):
        cli.main(["explore", "--practice", "--goal", goal, "--language", "hi-IN", "--fresh", "--tests", "60"])
        assert says in capsys.readouterr().out
        cli.main(["recheck", str(tmp_path / "explore-practice" / "learned.json"), "--practice"])
        assert "It happens with" in capsys.readouterr().out
