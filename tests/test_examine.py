"""Is it the voice, or the listener?"""

import json

import pytest

from offscript.budget import Budget
from offscript.checks import doubt
from offscript.examine import GRADES, control_takes, controls, examine, fair, grade, hints
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.limits import Limits
from offscript.lines import parse
from offscript.sarvam import NoAccess, Sarvam
from offscript.variants import Variant


def loop(tmp_path, bugs, api=None, known=None, seed=1):
    events = []
    lab = Lab(api or FakeSarvam(tuple(bugs), seed, often=0.85), known or voices(), Budget(1e9), tmp_path)
    agent = Limits(lab, "hi-IN", seed=seed, max_clips=700, exam=True, tell=lambda kind, **row: events.append((kind, row)))
    agent.run()
    return agent, [row for kind, row in events if kind == "examined"]


def test_a_fault_of_the_voice_gets_the_best_grade(tmp_path):
    agent, found = loop(tmp_path, ["code"])
    assert found[0]["grade"] == "A" and found[0]["control"] == {"failed": 0, "takes": 4, "model": "practice-old"}
    assert found[0]["ears"]["Dictate"] == {"wrong": 2, "of": 2} and agent.memory[0]["exam"]["grade"] == "A"


def test_a_mistake_of_the_listener_is_not_blamed_on_the_voice(tmp_path):
    agent, found = loop(tmp_path, ["deaf"])
    assert not found and not agent.memory and not agent.unexplained      # two others heard it right, so nobody is even suspected
    cleared = [clip for point, clip in agent.heard if point["push"] == "code"]
    assert cleared and all(clip.overruled[0].check == "fact:code" and doubt(clip) for clip in cleared)      # but a person is still asked


def test_a_fault_of_the_voice_is_found_where_the_listener_is_weak(tmp_path):
    """Skipping the places where a listener does badly would hide the voice's worst faults (arXiv 2610.31470)."""
    agent, _ = loop(tmp_path, ["code", "deaf"])
    assert agent.memory[0]["held"] and agent.memory[0]["when"] == {"push": ["code"]} and agent.memory[0]["exam"]["grade"] == "A"


def heard_as(tmp_path, first, second, third, text="कृपया याद रखें कि इस महीने का बकाया जल्द से जल्द चुकाना है।"):
    """One clip, and what each of the three listeners wrote down."""
    class Three(FakeSarvam):
        def listen(self, wav, language, **how):
            super().listen(wav, language)
            return {"text": first if not how else second if "mode" in how else third}
    lab = Lab(Three(()), voices(), Budget(1e9), tmp_path)
    clip = lab.take(parse({"id": "x", "language": "hi-IN", "text": text, "expected_facts": []}), Variant("plain", "plain"), 1)
    fair(lab, clip)
    return [flag.check for flag in clip.flags], [flag.check for flag in clip.overruled]


SAID = "कृपया याद रखें कि इस महीने का बकाया जल्द से जल्द चुकाना है।"


def test_two_of_three_listeners_decide(tmp_path):
    short = SAID.replace("महीने ", "")
    assert heard_as(tmp_path / "a", short, short, SAID) == (["lost words"], [])
    assert heard_as(tmp_path / "b", short, SAID, short) == (["lost words"], [])
    assert heard_as(tmp_path / "c", short, SAID, SAID) == ([], ["lost words"])
    assert heard_as(tmp_path / "d", SAID, short, short) == ([], [])


def test_two_slips_in_different_places_are_no_agreement(tmp_path):
    assert heard_as(tmp_path, SAID.replace("महीने ", ""), SAID.replace("चुकाना ", ""), SAID.replace("कृपया ", "")) == ([], ["lost words"])


@pytest.mark.parametrize("push", ["combining", "near", "long", "tiny", "marks"])
def test_a_real_repeat_is_never_blamed_on_the_listener(tmp_path, push):
    """With marks stacked on the letters no word matched, so the other listeners could not agree and a real fault was dismissed."""
    agent = Limits(Lab(FakeSarvam(("loop",), 3, often=1.0), voices(), Budget(1e9), tmp_path), "kn-IN", seed=2, max_clips=99, exam=True)
    agent.prepare()
    for clip in agent.record({"push": push, "style": "plain", "speaker": "second"}, 3):
        assert clip.has("loop") and not clip.overruled


def test_a_repeat_is_not_dismissed_because_the_amount_is_wrong_too(tmp_path):
    agent = Limits(Lab(FakeSarvam(("loop", "zero"), 3, often=1.0), voices(), Budget(1e9), tmp_path), "hi-IN", seed=2, max_clips=99, exam=True)
    agent.prepare()
    for clip in agent.record({"push": "tiny", "style": "sad", "speaker": "second"}, 3):
        assert clip.has("loop") and not clip.overruled


def test_another_spelling_is_not_a_lost_word(tmp_path):
    assert heard_as(tmp_path / "a", SAID.replace("बकाया", "बक़ाया"), SAID, SAID)[0] == []
    assert heard_as(tmp_path / "b", SAID.replace("याद रखें", "यादरखें"), SAID, SAID)[0] == []


def test_the_older_voice_faces_the_same_checks(tmp_path):
    """It used to skip one of them, so it always looked better than the voice under test."""
    class Adds(FakeSarvam):
        def _perform(self, body, bugs, luck):
            sound, words = super()._perform(body, bugs, luck)
            return sound, words + " so anyway where were we"
    lab = Lab(Adds(()), voices(), Budget(1e9), tmp_path)
    line = parse({"id": "x", "language": "hi-IN", "text": SAID, "expected_facts": []})
    assert control_takes(lab, line, 0, 1).has("extra words")


def test_a_rare_fault_needs_more_takes_by_the_older_voice():
    assert [controls(rate) for rate in (1, 0.85, 0.5, 0.4, 0.3, 0.1, 0)] == [4, 4, 4, 5, 7, 8, 8]
    assert grade({"rate": 0.4, "control": {"failed": 1, "takes": 5}, "ears": ears(1, 1), "hinted": None}) == "older"
    assert grade({"rate": 0.9, "control": {"failed": 1, "takes": 4}, "ears": ears(1, 1), "hinted": None}) == "B"


def test_an_ear_that_is_not_there_does_not_stop_the_run(tmp_path):
    class NoDictate(FakeSarvam):
        def listen(self, wav, language, **how):
            if how.get("route") == "dictate":
                raise NoAccess("Not available here.")
            return super().listen(wav, language, **how)
    _, found = loop(tmp_path, [], NoDictate(("code",), 1, often=0.85))
    assert list(found[0]["ears"]) == ["Saaras, numbers as digits"] and found[0]["grade"] == "B"


def test_without_an_older_voice_there_is_no_best_grade(tmp_path):
    _, found = loop(tmp_path, ["code"], known={"new": voices()["new"]})
    assert found[0]["control"] is None and found[0]["grade"] == "B"


def ears(*votes):
    return {str(n): {"wrong": 2 if v else 0, "of": 2} for n, v in enumerate(votes)}


@pytest.mark.parametrize("control, votes, hinted, expected", [
    ((0, 4), (1, 1), 2, "A"), ((0, 4), (1, 1), 0, "B"), ((0, 4), (1, 0), 2, "B"), ((1, 4), (1, 1), 2, "B"), ((0, 4), (0, 0), 0, "C"), ((1, 4), (0, 0), 0, "listener"),
    ((4, 4), (0, 0), 0, "listener"), ((4, 4), (1, 1), 2, "older"), ((0, 4), (), None, "B"), (None, (1, 1), 2, "B"), (None, (), None, "C")])
def test_grades(control, votes, hinted, expected):
    found = {"control": control and {"failed": control[0], "takes": control[1]}, "ears": ears(*votes), "hinted": None if hinted is None else {"wrong": hinted, "of": 2}}
    assert grade(found) == expected and expected in GRADES


def test_no_bad_clips_is_only_a_lead(tmp_path):
    assert examine(Lab(FakeSarvam(()), voices(), Budget(1), tmp_path), "fact:amount", [])["grade"] == "C"


def test_the_hint_is_the_right_answer():
    line = parse({"id": "x", "language": "hi-IN", "text": "₹19,069 बाकी है।", "expected_facts": [{"key": "amount", "kind": "number", "value": "19069"}]})
    assert "19,069" in " ".join(hints("fact:amount", line)) and hints("loop", line) == []


def test_the_other_ears_are_asked_in_the_documented_way():
    sent = []

    class Http:
        def post(self, path, **more):
            sent.append((path, more["data"]))
            return type("Reply", (), {"status_code": 200, "headers": {}, "json": lambda self: {"transcript": "x", "text": "y"}})()
    api = Sarvam("made-up", http=Http(), sleep=lambda s: None)
    assert [api.listen(b"w", "hi-IN", **how)["text"] for how in ({}, {"mode": "transcribe"}, {"keyterms": ["19,069"]}, {"route": "dictate"})] == ["x"] * 4
    assert sent[0] == ("/speech-to-text", {"model": "saaras:v4", "mode": "verbatim", "language_code": "hi-IN"}) and sent[1][1]["mode"] == "transcribe"
    assert json.loads(sent[2][1]["keyterms"]) == ["19,069"] and sent[3] == ("/v2/dictate", {"language_code": "hi-IN"})


def test_a_proven_fault_is_kept_when_the_money_ends_during_the_questions(tmp_path, monkeypatch):
    from offscript import explore
    from offscript.budget import OutOfBudget
    from offscript.notebook import Notebook
    book = Notebook("practice-new")
    book.suppose("limits", "hi-IN", "fact:code", {"push": ["code"]}, "It happens with a long code", "unfinished")

    def broke(*args, **more):
        raise OutOfBudget("no money left")
    monkeypatch.setattr(explore.examine, "examine", broke)
    lab = Lab(FakeSarvam(("code",), 1, often=0.85), voices(), Budget(1e9), tmp_path)
    agent = Limits(lab, "hi-IN", seed=1, max_clips=700, exam=True, notes=book)
    agent.run()
    assert agent.memory and agent.memory[0]["held"] and agent.memory[0]["exam"] is None


def test_the_page_gets_every_file_the_engine_reads():
    """The browser has only the files on this list. A missing one stops every real run."""
    import re
    from pathlib import Path
    root = Path(__file__).parents[1]
    worker, build = (root / "live/worker.js").read_text(encoding="utf8"), (root / "build.mjs").read_text(encoding="utf8")
    modules = set(re.findall(r'"(\w+)"', re.search(r"const files = \[(.*?)\]\.map", worker, re.S)[1]))
    needed = {path.stem for path in (root / "offscript").glob("*.py")} - {"campaign", "cli", "evals", "guard", "teamsync"}
    assert needed <= modules
    assert '"voices.example.toml"' in worker and '"voices.example.toml"' in build


def test_each_service_has_its_own_pace():
    """Speaking must not wait for listening. One shared limit made long runs several times slower than Sarvam allows."""
    from offscript import sarvam
    waits, now = [], [0.0]

    class Http:
        def post(self, path, **more):
            return type("Reply", (), {"status_code": 200, "headers": {}, "json": lambda self: {"transcript": "x", "answers": {}, "audios": ["AAAA"]}})()
    api = Sarvam("made-up", http=Http(), sleep=waits.append)
    api.speak({}), api.listen(b"w", "hi-IN"), api.judge({}, {}), api.listen(b"w", "hi-IN", route="dictate")
    assert max(waits) == 0      # four services, so nobody waits
    api.speak({}), api.speak({})
    assert 0.8 < waits[-1] / (2 * 60 / (150 * sarvam.SHARE)) <= 1
