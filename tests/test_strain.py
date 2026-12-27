"""Breaking point: how much noise before the amount is lost."""

import numpy as np
import pytest

from offscript import audio, strain
from offscript.budget import Budget
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.strain import LADDER, WEAK, Strain, noisy, summary


def loop(tmp_path, bugs=(), language="hi-IN", seed=1):
    lab = Lab(FakeSarvam(tuple(bugs), seed, often=0.85), voices(), Budget(1e9), tmp_path)
    agent = Strain(lab, language, seed=seed, max_clips=500)
    agent.run()
    return agent


def tone(seconds=2, gain=0.2):
    t = np.arange(int(seconds * 24000)) / 24000
    return audio.write(np.sin(2 * np.pi * 440 * t) * gain * (np.sin(2 * np.pi * 2 * t) > 0), 24000)


def test_noise_is_repeatable_and_grows():
    wav = tone()
    assert noisy(wav, 6) == noisy(wav, 6)
    quiet = []
    for _, above in LADDER:
        samples, rate = audio.read(noisy(wav, above))
        assert rate == 8000 and abs(len(samples) / rate - 2) < 0.01
        frames = samples[: len(samples) // 160 * 160].reshape(-1, 160)
        quiet.append(np.percentile(np.sqrt((frames ** 2).mean(axis=1)), 10))
    assert quiet == sorted(quiet) and quiet[-1] > quiet[1] * 5


def test_a_quiet_voice_is_not_punished_for_being_quiet():
    loud, soft = (audio.read(noisy(tone(gain=g), 12))[0] for g in (0.5, 0.02))
    assert abs(np.sqrt((loud ** 2).mean()) / np.sqrt((soft ** 2).mean()) - 1) < 0.1


def test_silence_does_not_break_it():
    assert noisy(audio.write(np.zeros(24000), 24000), 6)


@pytest.mark.parametrize("bug, when", [("mumblesad", {"style": ["sad"]}), ("mumblesmall", {"number": ["small"]})])
def test_finds_the_weak_spot_before_anything_fails(tmp_path, bug, when):
    agent = loop(tmp_path, [bug])
    assert [(e["check"], e["when"], e["held"]) for e in agent.memory] == [(WEAK, when, True)]
    assert not any(flag.check.startswith("fact:") for _, clip in agent.clips for flag in clip.flags)      # every amount was right in full quality


def test_a_healthy_voice_has_no_weak_spot(tmp_path):
    agent = loop(tmp_path, language="te-IN")
    assert not agent.memory and all(row[1] == len(LADDER) for row in summary(agent).values())


def test_planted_faults_have_names():
    assert set(strain.FAULTS) == {"mumblesad", "mumblesmall"}
