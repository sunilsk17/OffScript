"""Is it the voice, or the listener?"""

import json

import pytest

from offscript.budget import Budget
from offscript.examine import GRADES, examine, grade, hints
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.limits import Limits
from offscript.lines import parse
from offscript.sarvam import NoAccess, Sarvam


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
    assert {row["grade"] for row in found} == {"listener"} and not agent.memory and not agent.unexplained
    assert len(found) == 2 and agent.blamed[-1]["when"] == {"push": ["code"]}      # after two places it is a blind spot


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
    needed = {path.stem for path in (root / "offscript").glob("*.py")} - {"campaign", "cli", "guard"}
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
