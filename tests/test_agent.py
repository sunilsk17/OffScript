import json

import httpx
import pytest

from offscript import audio, report, selftest, stats
from offscript.agent import Agent
from offscript.budget import Budget, OutOfBudget
from offscript.checks import Flag
from offscript.config import read_voices
from offscript.fake import PLANTED, FakeSarvam, voices
from offscript.lab import Lab
from offscript.lines import Line, load
from offscript.sarvam import ApiError, NoAccess, Sarvam
from offscript.selftest import SIGNS
from offscript.shield import clean
from offscript.variants import Variant, every, render

LINES = load(["lines/english.jsonl", "lines/short.jsonl"])
BY_ID = {line.id: line for line in LINES}
VOICE = voices()["new"]


def agent(folder, bugs, lines, only=None, takes=120, budget=1e9, **more):
    """`bugs` is a list of planted faults, or a practice voice made for one test."""
    api = bugs if isinstance(bugs, FakeSarvam) else FakeSarvam(bugs)
    return Agent(Lab(api, voices(), Budget(budget), folder), lines, max_takes=takes, families=only, **{"log": lambda text: None, **more})


def solid(tester, check=""):
    return [f for f in tester.findings if f.holds is not False and f.check.startswith(check)]


@pytest.mark.parametrize("bug,lines,only", [
    ("digits", ["en-emi", "en-otp"], ["feeling", "midline"]),
    ("ending", ["en-home", "en-emi"], ["feeling"]),
    ("spill", ["en-emi", "en-otp"], ["closing"]),
    ("capitals", ["en-emi"], ["markup"]),
    ("louder", ["en-emi"], ["setting"]),
    ("question", ["short-en-1", "short-ta-1"], ["question"]),
    ("invisible", ["en-emi", "en-lakh"], ["untrusted"]),
    ("loop", ["en-emi", "en-home"], ["speaker"]),
    ("nothing", ["en-emi"], ["nothing"]),
])
def test_finds_each_planted_bug_and_nothing_without_it(tmp_path, bug, lines, only):
    chosen = [BY_ID[i] for i in lines]
    sick = agent(tmp_path / "sick", (bug,), chosen, only)
    assert any(map(SIGNS[bug], sick.run()))
    healthy = agent(tmp_path / "healthy", (), chosen, only)
    assert [f for f in healthy.run() if not f.about_apps] == []


def test_silent_acceptance_is_reported(tmp_path):
    tester = agent(tmp_path, ("contract",), LINES[:1], ["contract"])
    tester.run()
    assert {name: good for name, _, good in tester.contract}["unknown voice"] is False


def test_mishearing_alone_is_not_a_finding(tmp_path):
    lab = Lab(FakeSarvam((), mishears=0.03), voices(), Budget(1e9), tmp_path)
    tester = Agent(lab, LINES[:3], max_takes=120, families=["plain", "feeling"], log=lambda text: None)
    tester.run()
    assert not [f for f in tester.findings if f.holds]


def test_an_opinion_about_a_misheard_plain_line_is_not_a_finding(tmp_path):
    lab = Lab(FakeSarvam((), 11, mishears=0.05), voices(), Budget(1e9), tmp_path)
    tester = Agent(lab, [line for line in LINES if len(line.text) > 50], max_takes=100, families=["plain"], log=lambda text: None)
    tester.run()
    assert tester.findings and not solid(tester)


def test_shrinks_and_suggests_a_way_round(tmp_path):
    found = agent(tmp_path, ("digits",), [BY_ID["en-emi"]], ["feeling"], depth=5).run()[0]
    assert found.check == "fact:amount" and "9,990" in found.smallest
    assert len(found.smallest.split()) <= 4
    assert found.workaround and found.control_failed == 0


def test_same_run_again_costs_nothing(tmp_path):
    first = agent(tmp_path, ("capitals",), [BY_ID["en-emi"]], ["markup"], takes=30)
    first.run()
    again = agent(tmp_path, ("capitals",), [BY_ID["en-emi"]], ["markup"], takes=0)
    again.lab.take(BY_ID["en-emi"], Variant("plain", "plain"), 1000)
    assert first.lab.made and again.lab.made == 0


def test_budget_stops_before_the_limit(tmp_path):
    lab = Lab(FakeSarvam(()), voices(), Budget(2), tmp_path)
    tester = Agent(lab, LINES, log=lambda text: None)
    tester.run()
    assert "Limit of Rs 2.00" in tester.stopped and lab.budget.spent <= 2
    with pytest.raises(OutOfBudget), lab.budget.buying("speech", 2):
        pass


def test_report_and_votes(tmp_path, monkeypatch):
    from offscript import review
    monkeypatch.setattr(review, "ROOT", tmp_path)
    tester = agent(tmp_path / "clips", ("digits",), [BY_ID["en-emi"]], ["feeling"], depth=5)
    tester.run()
    text = report.save(tester, tmp_path, "x").read_text(encoding="utf8")
    assert "waiting for a listener" in text and "Your EMI" in text
    items = json.loads((tmp_path / "review.json").read_text())
    suspects = [i for i in items if i["role"] == "suspect" and i["finding"] == 1]
    votes = [{"clip": i["clip"], "question": "words", "answer": "different" if i in suspects else "exact", "by": "a"} for i in items]
    review.votes_path("x").parent.mkdir()
    review.votes_path("x").write_text("\n".join(map(json.dumps, votes)))
    assert "CONFIRMED BY EAR" in report.write(tmp_path, "x").read_text(encoding="utf8")


class RoundsOff(FakeSarvam):
    """Says the wrong amount half the time, whatever it is asked to do."""

    def _perform(self, body, bugs, luck):
        return super()._perform({**body, "text": body["text"].replace("9,990", "9,900")} if luck.random() < 0.5 else body, bugs, luck)


@pytest.mark.parametrize("seed,family", [(3, "feeling"), (5, "feeling"), (3, "closing"), (3, "setting")])
def test_a_fault_that_needs_no_twist_is_blamed_on_the_plain_line(tmp_path, seed, family):
    tester = agent(tmp_path, RoundsOff((), seed), [BY_ID["en-emi"]], [family], takes=60)
    tester.run()
    found = solid(tester, "fact:")
    assert len(found) == 1 and found[0].verdict == "fails on the plain line" and found[0].variant.control() is None


class NoSettings(FakeSarvam):
    def speak(self, body, timeout=None):
        if {"pace", "pitch", "loudness"} & set(body):
            raise ApiError(422, "not supported")
        return super().speak(body, timeout)


def test_failed_requests_are_not_clean_clips(tmp_path):
    tester = agent(tmp_path / "clips", NoSettings(()), LINES[:1], ["setting"])
    tester.run()
    row = tester.coverage()["setting", "en-IN"]
    assert (row["takes"], row["tried"]) == (0, 0) and tester.errors
    assert "Pace, loudness" not in report.save(tester, tmp_path, "x").read_text(encoding="utf8")


def test_a_suspicion_survives_when_the_money_runs_out(tmp_path):
    kept = []
    for limit in (14, 16, 18):
        tester = agent(tmp_path / str(limit), ("digits",), [BY_ID["en-emi"]], ["feeling"], budget=limit, depth=5)
        tester.run()
        assert not any(c.flagged for c in tester.cells) or tester.findings or tester.cleared or tester.unfinished
        if tester.unfinished:
            kept.append(report.save(tester, tmp_path, "x").read_text(encoding="utf8"))
    assert kept and "Suspicions we could not finish" in kept[0] and "The amount changed" in kept[0]


class BadLine(FakeSarvam):
    """A voice that is fine until a phone line carries it."""

    def listen(self, wav, language):
        heard = super().listen(wav, language)["text"]
        return {"text": heard.replace("9,990", "9,900") if audio.read(wav)[1] == 8000 else heard}


def test_a_phone_fault_is_compared_with_the_same_take_before_the_phone(tmp_path):
    tester = agent(tmp_path, BadLine(()), [BY_ID["en-emi"]], ["plain", "phone"])
    tester.run()
    found = solid(tester, "fact:")
    assert found and all(f.variant.phone and f.takes == 10 for f in found)
    assert (found[0].control_failed, found[0].control_takes, found[0].verdict) == (0, 10, "caused by the twist")


def test_a_changed_code_is_named_as_such_and_only_once(tmp_path):
    tester = agent(tmp_path, ("digits",), [BY_ID["en-otp"]], ["feeling", "phone"], depth=5)
    tester.run()
    angry = [f for f in solid(tester) if f.variant.feeling == "angry" and not f.variant.speaker]
    assert [(f.check, f.severity, f.variant.phone) for f in angry] == [("fact:code", "S1", False)]


class Restless(FakeSarvam):
    """Healthy, but no two takes have the same pitch."""

    def _perform(self, body, bugs, luck):
        return super()._perform({**body, "pitch": body.get("pitch", 0) + luck.normal(0, 0.2)}, bugs, luck)


@pytest.mark.parametrize("seed", range(3))
def test_a_restless_voice_is_not_accused_of_ignoring_settings(tmp_path, seed):
    tester = agent(tmp_path, Restless((), seed), [BY_ID["en-emi"], BY_ID["en-otp"]], ["setting"], takes=80)
    tester.run()
    assert not solid(tester)


@pytest.mark.parametrize("status", [0, 429, 503])
def test_network_trouble_is_not_an_accepted_request(tmp_path, status):
    tester = agent(tmp_path, (), LINES[:1], ["contract"])
    tester.lab.refuses = lambda *args, **change: status
    tester.run()
    assert tester.contract == [] and tester.errors


def test_lines_with_amounts_are_tried_early(tmp_path):
    tester = agent(tmp_path, (), LINES)
    tester.plan()
    early = []
    for _ in range(13):
        for cell in tester.pick(4):
            cell.takes += 1
            early.append(cell)
            for trait in cell.traits():
                tester.seen[trait][1] += 1
    assert sum(any(f.kind in ("number", "digits") for f in c.line.facts) for c in early) >= len(early) / 2
    assert {c.variant.family for c in early} == {c.variant.family for c in tester.cells}


def test_failing_and_plain_takes_take_turns(tmp_path):
    tester = agent(tmp_path, ("digits",), [BY_ID["en-emi"]], ["feeling"], workers=1, depth=5)
    order, look = [], tester.look
    tester.look = lambda line, variant, number, check=None: (1000 <= number < 2000 and order.append(variant.feeling), look(line, variant, number, check))[1]
    tester.run()
    start = order.index("angry")
    turns = order[start : start + 20]
    assert turns.count("") == turns.count("angry") == 10
    assert turns[-12:].count("") >= 6 and "" in turns[:8]


class RefusesDots(FakeSarvam):
    def speak(self, body, timeout=None):
        if not any(c.isalnum() for c in body["text"].replace("happy", "").replace("angry", "").replace("laugh", "").replace("sigh", "")):
            raise ApiError(400, "nothing to say")
        return super().speak(body, timeout)


def test_refusing_an_empty_text_is_fine(tmp_path):
    tester = agent(tmp_path, RefusesDots(()), LINES[:1], ["nothing"])
    tester.run()
    assert not tester.findings and not tester.errors and tester.coverage()["nothing", "en-IN"]["takes"]


class LosesNo(FakeSarvam):
    def _perform(self, body, bugs, luck):
        return super()._perform({**body, "text": body["text"].replace("{sigh} No.", "{sigh}")}, bugs, luck)


def test_a_short_word_lost_between_sounds_is_found(tmp_path):
    tester = agent(tmp_path, LosesNo(()), LINES[:1], ["sound"])
    tester.run()
    assert any("sound before every word" in f.variant.label() and f.severity == "S1" for f in solid(tester))


def test_new_lines_join_the_run(tmp_path):
    tester = agent(tmp_path, (), LINES[:1], ["plain"], takes=6, new_lines=2)
    tester.run()
    assert any(line.id.startswith("new-") for line in tester.lines)
    assert not any("{" in line.text for line in tester.lines)


def test_the_log_is_written_for_people(tmp_path):
    said = []
    tester = agent(tmp_path, ("digits", "contract"), [BY_ID["en-emi"]], ["feeling", "contract"], depth=5, log=said.append)
    tester.run()
    everything = " ".join(said)
    assert "Sent a request with empty text. The voice refused it, as it should." in said
    assert "Said “Your EMI of" in everything and "Problem found: the amount changed in" in everything
    assert not any(code in everything for code in ("fact:", "en-emi", "en-IN", " 400", "None"))


def test_the_self_test_leaves_no_clips_behind(tmp_path, monkeypatch):
    monkeypatch.setattr("tempfile.tempdir", str(tmp_path))
    selftest._round((LINES[:1], 0, 20, 0.0))
    assert list(tmp_path.iterdir()) == []


def test_the_self_test_does_not_count_weak_signs():
    from types import SimpleNamespace
    weak, strong = SimpleNamespace(holds=False), SimpleNamespace(holds=True)
    assert selftest._split(SimpleNamespace(findings=[weak, strong])) == ([strong], [weak])


def test_statistics():
    assert stats.worse(5, 5, 0, 5) == pytest.approx(1 / 252)
    assert stats.worse(3, 10, 3, 10) > 0.5
    low, high = stats.interval(4, 20)
    assert 0.07 < low < 0.09 and 0.40 < high < 0.43
    assert stats.slips(2, 10) == pytest.approx(0.0861, abs=1e-4) and stats.slips(0, 10) == pytest.approx(1)
    assert stats.lower([1, 2, 3], [4, 5, 6]) == pytest.approx(1 / 20) and stats.lower([4, 5, 6], [1, 2, 3]) == 1
    assert stats.lower([1, 1], [1, 1]) == 1
    assert stats.hold_up([0.001, 0.04, 0.9, 0.8]) == {0, 1}
    assert stats.hold_up([0.09] + [1.0] * 20) == set()


def test_every_variant_renders_within_reason():
    for line in LINES:
        for variant in every(line, VOICE, attack=True):
            assert render(line, variant, VOICE).strip()
            control = variant.control()
            assert control is None or control.settings == {}


@pytest.mark.parametrize("odd", ["pasted direction", "hidden direction", "wide direction", "invisible space in number", "soft hyphen in number", "other digits"])
def test_cleaning_brings_the_line_back(odd):
    line = BY_ID["en-emi"]
    dirty = render(line, Variant("untrusted", odd, feeling="shout", odd=odd), VOICE)
    assert dirty != line.text and clean(dirty, VOICE) == line.text


@pytest.mark.parametrize("text,expected", [
    ("5 < 10 and 10 > 5", "5 < 10 and 10 > 5"),
    ("I <3 you", "I <3 you"),
    ("Big [SALE] today", "Big SALE today"),
    ("Hello Happy Singh", "Hello Happy Singh"),
    ("{sh{shout}out} hi", "sh out hi"),
    ("ക്\u200dഷ", "ക്\u200dഷ"),
])
def test_cleaning_leaves_ordinary_text_alone(text, expected):
    assert clean(text, VOICE) == expected


def test_disguised_number_can_be_cut_away():
    short = BY_ID["en-emi"].cut("Do not share")
    assert render(short, Variant("untrusted", odd="soft hyphen in number"), VOICE) == "Do not share"


def client(replies):
    calls = []

    def answer(request):
        calls.append(request)
        return replies[min(len(calls), len(replies)) - 1]

    http = httpx.Client(transport=httpx.MockTransport(answer), base_url="https://example.test")
    return Sarvam("key", http=http, sleep=lambda s: None), calls


def test_client_retries_busy_but_not_bad_requests():
    busy, calls = client([httpx.Response(429), httpx.Response(200, json={"transcript": "hi"})])
    assert busy.listen(b"", "en-IN")["text"] == "hi" and len(calls) == 2
    wrong, calls = client([httpx.Response(400, json={"error": {"message": "too long", "request_id": "r1"}})])
    with pytest.raises(ApiError) as problem:
        wrong.speak({})
    assert (problem.value.status, problem.value.request_id, len(calls)) == (400, "r1", 1)


def test_a_wrong_key_stops_the_run(tmp_path):
    api, calls = client([httpx.Response(403, json={"error": {"message": "invalid key"}})])
    with pytest.raises(NoAccess):
        api.listen(b"", "en-IN")
    tester = Agent(Lab(api, voices(), Budget(100), tmp_path), LINES, log=lambda text: None)
    tester.run()
    assert "did not accept the key" in tester.stopped and tester.contract == [] and len(calls) == 2


def test_example_settings_load():
    loaded = read_voices({"NEW_MODEL": "x"}, "voices.example.toml")
    assert loaded["new"].model == "x" and loaded["flash"].model == "bulbul:v4-flash"


@pytest.mark.parametrize("words,holds", [(8, True), (45, False)])
def test_a_long_line_needs_more_than_a_few_misheard_words(tmp_path, words, holds):
    """The longer the line, the more often one word is misheard, so the same 8 of 10 proves less."""
    line = Line("long", "en-IN", " ".join(["word"] * words) + ".")
    tester = agent(tmp_path, [], [line])
    plain, flag = Variant("plain", "plain"), Flag("extra words", "S2", "0.90 sure something was added")
    clips = [tester.lab.take(line, plain, number) for number in range(10)]
    for clip in clips:
        clip.flags = []
    for clip in clips[:8]:
        clip.flags = [flag]
    found = tester._weigh(line, plain, flag, clips)
    tester._settle()
    assert found.clear and found.holds == holds
