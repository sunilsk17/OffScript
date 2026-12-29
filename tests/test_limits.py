import json
import random
import sys
from pathlib import Path

import numpy as np
import pytest

from offscript import audio, cli, facts, focus, tone
from offscript.budget import Budget
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.languages import LANGUAGES
from offscript.limits import KINDS, PARTS, READY, SETS, WAYS, WRITTEN, Limits, summary, usable
from offscript.sweep import EveryLimit

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "live"))


def agent(folder, bugs=(), language="ta-IN", seed=4, **more):
    return Limits(Lab(FakeSarvam(bugs, seed, often=0.85), voices(), Budget(1e9), folder), language, seed=seed, **more)


def test_a_healthy_voice_passes_the_wild_tests(tmp_path):
    x = agent(tmp_path, language="hi-IN", looks=54)
    x.run()
    assert not x.memory and not x.unexplained
    assert all(takes and not bad for takes, bad in summary(x).values())


@pytest.mark.parametrize("bugs, language, cause", [(("digits",), "ta-IN", "angry"), (("loop",), "bn-IN", "second speaker")])
def test_wild_tests_find_the_true_cause(tmp_path, bugs, language, cause):
    x = agent(tmp_path, bugs, language, seed=6, looks=54)
    x.run()
    assert [e for e in x.memory if e["held"] and cause in e["says"]]


def test_marks_that_balloon_the_audio_are_flagged_only_on_a_faulty_voice(tmp_path):
    sick, healthy = agent(tmp_path / "sick", ("inflate",), looks=60), agent(tmp_path / "healthy", looks=60)
    sick.run(), healthy.run()
    assert any(clip.has("audio out of proportion") for point, clip in sick.clips if point["push"] == "combining")
    assert not any(clip.has("audio out of proportion") for _, clip in healthy.clips)
    assert not any(clip.has("audio out of proportion") for point, clip in sick.clips if point["push"] != "combining")


@pytest.mark.parametrize("bugs, accepted", [((), False), (("overrun",), True)])
def test_the_length_limit_is_checked_once_with_one_request(tmp_path, bugs, accepted):
    told = []
    x = Limits(Lab(FakeSarvam(bugs, 4), voices(), Budget(1e9), tmp_path), "ta-IN", seed=4, tell=lambda kind, **more: told.append((kind, more)))
    x.prepare()
    (found,) = [more for kind, more in told if kind == "contract"]
    assert found["good"] is not accepted and (found["status"] == 200) is accepted and found["check"] == "limit not enforced"


def test_every_language_has_wild_messages_that_pass_our_own_check():
    ready = json.loads(READY.read_text(encoding="utf8"))
    assert set(ready) == set(LANGUAGES)
    for language, kinds in ready.items():
        assert all((kind in kinds) == (language in WAYS) for kind in PARTS)
        for kind in (k for k in WRITTEN if k in kinds):
            assert len({row["text"] for row in kinds[kind]}) == 7
            assert all(usable(kind, {**row, "say": row["text"]}, language) for row in kinds[kind]), (language, kind)


@pytest.mark.parametrize("kind, row", [
    ("near", {"say": "மொத்தம் [A] தான், தயவுசெய்து கவனிக்கவும்."}), ("code", {"say": "உங்கள் குறியீடு 4 மற்றும் [CODE] ஆகும்."}),
    ("not", {"say": "இந்த மருந்தை வெறும் வயிற்றில் சாப்பிட வேண்டாம்.", "must": "missing"}), ("near", {"say": "The total is [A] and not [B] today."})])
def test_unusable_sentences_are_turned_down(kind, row):
    assert usable(kind, row, "ta-IN") is None


def test_the_right_answers_are_put_in_by_code(tmp_path):
    x = agent(tmp_path)
    x.prepare()
    for kind in KINDS:
        point = {"push": kind, "style": "plain", "speaker": "first"}
        line, _ = x._say(point, x.pick(point), 0)
        assert "[" not in line.text and "{" not in line.text
        if kind in ("near", "list", "marks"):
            assert "9,990" in line.text and len(line.facts) == {"near": 2, "list": 3, "marks": 1}[kind]
        if kind == "code":
            assert SETS[0][1] in line.text


@pytest.mark.parametrize("language", WAYS)
@pytest.mark.parametrize("kind", PARTS)
def test_a_lost_direction_or_medical_word_is_noticed_in_every_feeling(tmp_path, kind, language):
    x = agent(tmp_path, language=language)
    x.prepare()
    for style in x.space["style"]:
        for message in (m for side in x.books[kind] for m in side):
            line, variant = x._say({"push": kind, "style": style, "speaker": "first"}, message, 0)
            assert {r.status for r in facts.check(line, line.text)} == {"kept"} and (variant.feeling or "plain") == style
            assert "unclear" in {r.status for r in facts.check(line, line.text.replace(message["must"][-1], ""))}


def test_the_opposite_illness_is_not_taken_for_the_right_one(tmp_path):
    x = agent(tmp_path, language="en-IN")
    x.prepare()
    line, _ = x._say({"push": "term", "style": "plain", "speaker": "first"}, x.books["term"][0][0], 0)
    status = lambda heard: [r.status for r in facts.check(line, heard)]
    assert status(line.text.replace("hypoglycemia", "hypoglycaemia")) == ["kept", "kept"]
    assert status(line.text.replace("hypoglycemia", "hyperglycemia")) == ["unclear", "kept"]


def test_directions_are_only_tested_where_we_have_sentences(tmp_path):
    assert "way" not in Limits(Lab(FakeSarvam((), 4), voices(), Budget(1e9), tmp_path), "bn-IN", seed=4).space["push"]
    grid = EveryLimit(Lab(FakeSarvam((), 4), voices(), Budget(1e9), tmp_path), "bn-IN", seed=4)
    grid.mix(["bn-IN", "hi-IN"])
    assert {p["language"] for p in grid.points if p["push"] == "way"} == {"hi-IN"}


def test_a_request_about_directions_and_feelings_tests_both():
    card = focus._by_code("Directions such as left and right in Hindi, with emotions, angry and whisper")
    assert (card["goal"], card["kinds"], card["styles"]) == ("limits", ["way"], ["angry", "whisper"])


# The page: stored steps, sound pictures and running a step again

class Sound(bytes):
    def to_bytes(self):
        return bytes(self)


def run(bridge, folder, monkeypatch, goal="limits", seed=11, tests=8):
    monkeypatch.setattr(bridge, "LOOP", folder)
    told = []
    bridge.run_loop(False, "", "", "ta-IN", "payment", goal, 1, 5, tests, seed, lambda text: told.append(json.loads(text)))
    return told


def test_the_same_seed_gives_the_same_run(tmp_path, monkeypatch):
    bridge = pytest.importorskip("bridge")

    def seen(told):
        return [(e["point"], [(c["text"], c["heard"], c["bad"]) for c in e["clips"]]) for e in told if e.get("kind") == "case"]
    first, again, other = (seen(run(bridge, tmp_path / str(n), monkeypatch, seed=s)) for n, s in enumerate((11, 11, 12)))
    assert first and first == again != other


def test_every_step_is_kept_and_can_be_run_again(tmp_path, monkeypatch):
    bridge = pytest.importorskip("bridge")
    told = run(bridge, tmp_path / "loop", monkeypatch)
    named = {e["name"] for e in told if e["type"] == "sound"}
    for clip in [c for e in told if e.get("kind") == "case" for c in e["clips"]]:
        assert clip["clip"] in named and clip["request_id"]
        steps = clip["steps"]
        sound = Sound((tmp_path / "loop" / clip["clip"]).read_bytes())

        def redo(step, given):
            return json.loads(bridge.redo(step, json.dumps(given), sound, False, "", ""))
        assert redo("hear", steps["hear"])["text"] == clip["heard"]
        for asked in steps["judge"]:
            assert redo("judge", asked)["answers"] == asked["answers"]
        code = [f for f in steps["facts"] if f["by"] != "prism"]
        if code:
            fresh = redo("facts", {"language": "ta-IN", "text": clip["text"], "facts": steps["facts"], "heard": clip["heard"]})["facts"]
            assert {f["key"]: f["status"] for f in fresh if f["key"] in {c["key"] for c in code}} == {f["key"]: f["status"] for f in code}
    out = redo("speak", steps["speak"])
    assert out["clip"] and out["measures"]
    done = told[-1]
    assert done["kind"] == "done" and done["calls"]["speak"] == done["made"] + sum(e.get("kind") == "contract" for e in told) and set(done["kinds"]) == set(KINDS)


def test_the_tone_step_gives_the_same_answer_again(tmp_path, monkeypatch):
    bridge = pytest.importorskip("bridge")
    told = run(bridge, tmp_path / "loop", monkeypatch, goal="customer")
    clips = [c for e in told if e.get("kind") == "case" for c in e["clips"] if c["tone"]]
    assert clips
    for clip in clips[:12]:
        out = json.loads(bridge.redo("tone", json.dumps({"ruler": clip["tone"]["ruler"]}), Sound((tmp_path / "loop" / clip["clip"]).read_bytes()), False, "", ""))
        assert (out["verdict"], out["share"]) == (clip["tone"]["verdict"], clip["tone"]["share"])


def test_a_sound_picture_shows_the_sound():
    rate = 24000
    t = np.arange(rate * 2) / rate
    seen = tone.picture(audio.write(np.where(t < 1, np.sin(2 * np.pi * 200 * t) + np.sin(2 * np.pi * 400 * t), 0) * 0.2, rate))
    assert seen["seconds"] == 2 and len(seen["wave"]) == 480
    assert seen["wave"][100][1] > 0.1 and seen["wave"][400][1] == 0
    assert all(p == pytest.approx(12, abs=0.3) for _, p in seen["pitch"][3:-3])      # 200 Hz is 12 semitones above 100
    assert tone.picture(audio.write(np.zeros(rate), rate))["measures"] is None


def test_the_command(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "RUNS", tmp_path)
    cli.main(["explore", "--practice", "--goal", "limits", "--tests", "6"])
    assert "How hard we pushed" in capsys.readouterr().out
    x = agent(tmp_path / "x", ("digits",), seed=6, looks=54)
    x.run()
    path = tmp_path / "learned.json"
    path.write_text(json.dumps([e for e in x.memory if e["held"]]), encoding="utf8")
    cli.main(["recheck", str(path), "--practice"])
    assert "It happens with" in capsys.readouterr().out
