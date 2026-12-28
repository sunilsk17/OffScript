"""Many runs by themselves, on a pretend service and a pretend library."""

import base64
import json
from concurrent.futures import Future

import pytest

from offscript import campaign, cli
from offscript.campaign import Library, Stopped, files, jobs, model_of, one, page_settings, run
from offscript.fake import FakeSarvam
from offscript.languages import LANGUAGES

SETTINGS = """[voices.new]
model = "practice-new"
max_chars = 400
price_per_1000 = 2.0
[voices.new.speakers]
"kn-IN" = ["asha", "ravi"]
"hi-IN" = ["asha", "ravi"]
[voices.new.feelings]
angry = ["{angry}", "{/angry}"]
sad = ["{sad}", "{/sad}"]
"""


class Hub:
    """Hugging Face, as far as we use it."""

    def __init__(self, private=True, writes=200):
        self.files, self.private, self.writes = {}, private, writes

    def request(self, method, path, **more):
        reply = lambda status, body=None: type("Reply", (), {"status_code": status, "json": lambda self: body})()
        if method == "POST":
            for row in map(json.loads, more["content"].split("\n")):
                if row["key"] == "file" and self.writes == 200:
                    self.files[row["value"]["path"]] = base64.b64decode(row["value"]["content"]).decode()
            return reply(self.writes)
        if "/tree/" in path:
            folders = sorted({name.rsplit("/", 1)[0] for name in self.files})
            return reply(200, [{"type": "directory", "path": folder} for folder in folders])
        if "/resolve/" in path:
            return reply(200, json.loads(self.files[path.split("/main/", 1)[1]]))
        return reply(200, {"private": self.private})


class Now:
    """A pool that does the work at once."""

    def __init__(self, workers): ...
    def __enter__(self): return self
    def __exit__(self, *_): ...

    def submit(self, work, *args):
        future = Future()
        future.set_result(work(*args))
        return future


def pretend(bugs=()):
    def work(job, key, settings, notes, share):
        return one(job, key, settings, notes, share, api=FakeSarvam(tuple(bugs), job[4], often=0.9)), None
    return work


def campaign_on(hub, monkeypatch, bugs=("splitletter",), rupees=75, **more):
    monkeypatch.setattr(campaign, "page_settings", lambda: SETTINGS)
    said = []
    run("made-up-key", Library("made-up-token", http=hub), rupees, 25, ("mirror",), ("kn-IN",), workers=1, seed=3, say=said.append, work=more.pop("work", pretend(bugs)), pool=Now, able=more.pop("able", lambda key, settings, languages: languages), **more)
    return said


def test_it_tests_the_voice_the_page_tests():
    assert model_of(page_settings()) == "bulbul:v4-pro"


def test_every_test_and_language_comes_early():
    order, seen = jobs(campaign.GOALS, tuple(LANGUAGES), 1), []
    for _ in range(11):
        seen.append(next(order))
    assert len({language for _, language in seen}) == 11 and {goal for goal, _ in seen} == set(campaign.GOALS)


def test_runs_are_stored_and_the_next_one_starts_from_what_was_learned(monkeypatch):
    hub = Hub()
    said = campaign_on(hub, monkeypatch)
    summaries = [json.loads(text) for name, text in sorted(hub.files.items()) if name.endswith("summary.json")]
    assert len(summaries) == 3 and all(row["offscript"] == "stored run" for row in summaries)
    first, second, third = (row["book"]["voices"]["practice-new"]["lessons"][0] for row in summaries)
    # The money of the first run was gone before the proof. The next run starts with that proof, and the third only checks the lesson.
    assert (first["state"], first["why"]) == ("guess", "unfinished") and not summaries[0]["findings"]
    assert second["state"] == "active" and second["when"] == {"push": ["letters"]} and [summaries[1]["findings"][0][name] for name in ("status", "grade")] == ["Cause confirmed", "C"]      # this pretend service has no older voice to ask
    assert third["state"] == "active" and third["right"] >= 1 and not summaries[2]["findings"]
    # And somebody else's campaign tomorrow starts from there.
    assert "Lessons from earlier runs: 1" in campaign_on(hub, monkeypatch, rupees=25)[0]
    assert "Lessons from earlier runs: 0" in said[0]


def test_the_public_log_says_nothing_about_the_results(monkeypatch):
    text = " ".join(campaign_on(Hub(), monkeypatch)).lower()
    for private in ("kannada", "kn-in", "mirror", "letters", "twin", "practice-new", "made-up"):
        assert private not in text


def test_the_total_is_never_passed(monkeypatch):
    spent = []

    def work(job, *rest):
        spent.append(job[2])
        return ({"id": f"r{len(spent)}", "created": 1, "ended": 2, "debug": [], "settings": {"goal": "mirror"}, "events": [{"kind": "start", "spent": job[2], "made": 5}]}, {}, {}), None
    campaign_on(Hub(), monkeypatch, rupees=80, work=work)
    assert sum(spent) == 75


def test_a_public_dataset_or_a_bad_token_stops_it_before_it_spends(monkeypatch):
    for hub, why in ((Hub(private=False), "public"), (type("No", (Hub,), {"request": lambda self, *a, **b: type("R", (), {"status_code": 401})()})(), "HF_TOKEN")):
        with pytest.raises(Stopped, match=why):
            campaign_on(hub, monkeypatch, work=lambda *a: pytest.fail("it must not start"))


def test_a_language_without_a_speaker_is_left_out_for_free():
    from offscript.sarvam import ApiError

    class Api:
        def speak(self, body):
            raise ApiError(400, "Speaker 'nobody_xx_nothing' is not recognized. Available speakers for bulbul:v4-pro are: gokul_ta_narration, chetan_kn_conversation, debasish_or_narration")
    assert campaign.able("k", page_settings(), ("ta-IN", "ml-IN", "kn-IN", "od-IN"), Api()) == ["ta-IN", "kn-IN", "od-IN"]

    class Silent:
        def speak(self, body):
            raise ApiError(500, "try later")
    assert campaign.able("k", page_settings(), ("ta-IN", "ml-IN"), Silent()) == ["ta-IN", "ml-IN"]      # no list, so nothing is left out


def test_nothing_starts_when_no_language_can_be_spoken(monkeypatch):
    with pytest.raises(Stopped, match="no speaker"):
        campaign_on(Hub(), monkeypatch, able=lambda *a: [], work=lambda *a: pytest.fail("it must not start"))


def test_three_failures_in_a_row_end_it(monkeypatch):
    tried = []
    with pytest.raises(Stopped, match="Three runs"):
        campaign_on(Hub(), monkeypatch, rupees=500, work=lambda *a: (tried.append(1), (None, "NoAccess"))[1])
    assert len(tried) == 3


def test_a_key_in_a_run_is_never_sent():
    hub = Hub()
    with pytest.raises(Stopped, match="key"):
        Library("t", http=hub).store({"runs/x/run-001.json": "my made-up-key is here"}, ("made-up-key", "t0ken"))
    assert not hub.files


def test_big_sounds_are_split_and_the_summary_goes_last(monkeypatch):
    monkeypatch.setattr(campaign, "PART", 1000)
    made = {"id": "night-1", "created": 1_700_000_000_000, "ended": 1, "debug": [], "settings": {"goal": "strain"}, "events": [{"kind": "start", "language": "Hindi", "model": "v"}]}
    out = files(made, {"a.wav": bytes(range(256)) * 10, "b.wav": b"xy"}, {})
    rows = [row for name in out if "/sounds-" in name for row in json.loads(out[name])]
    assert b"".join(base64.b64decode(row[3]) for row in rows if row[0] == "a.wav") == bytes(range(256)) * 10 and {row[2] for row in rows if row[0] == "a.wav"} == {3}
    assert list(out)[-1].endswith("summary.json") and json.loads(out[list(out)[-1]])["parts"]["sounds"] == sum("/sounds-" in name for name in out)
    assert json.loads("".join(json.loads(out[name]) for name in out if "/run-" in name))["id"] == "night-1"


@pytest.mark.parametrize("goal", [*campaign.GOALS, "pairs"])
def test_every_kind_of_run_can_be_stored(goal):
    made = {"id": "day-1", "created": 1_700_000_000_000, "ended": 1, "debug": [], "settings": {"goal": goal}, "events": [{"kind": "start", "language": "Hindi", "model": "v"}]}
    summary = json.loads(list(files(made, {"a.wav": b"xy"}, {}).values())[-1])
    assert summary["goal"] == goal and summary["title"].endswith(", Hindi") and len(summary["title"]) > len(", Hindi")


def test_the_command_checks_what_it_is_given(monkeypatch):
    for words, why in ((["--rupees", "20", "--goals", "nonsense"], "nonsense"), (["--rupees", "5"], "at least as much"), (["--rupees", "900", "--each", "60"], "50")):
        with pytest.raises(SystemExit, match=why):
            cli.main(["campaign", *words])


def test_no_test_can_reach_the_internet():
    with pytest.raises(AssertionError, match="tried to reach api.example.test"):
        campaign._direct("no key", "https://api.example.test").post("/text-to-speech")
