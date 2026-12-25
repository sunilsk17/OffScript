"""Saving, spending and the client. Nothing here touches the network."""

import base64
import json
from dataclasses import replace
from types import SimpleNamespace

import httpx
import numpy as np
import pytest

from offscript import audio, cli, report
from offscript import lab as lab_module
from offscript.agent import Agent, Finding
from offscript.budget import Budget, OutOfBudget
from offscript.config import read_env
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.lines import load
from offscript.sarvam import ApiError, Sarvam
from offscript.variants import Variant

LINE = next(line for line in load(["lines/english.jsonl"]) if line.id == "en-emi")
PLAIN = Variant("plain", "plain")
COST = len(LINE.text) * 10 / 1000  # the practice voice has no price, so the high guess applies


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    monkeypatch.setattr(lab_module.time, "sleep", lambda seconds: None)


def tone(pitches, hiss=0.0, rate=24000):
    """One second per pitch with a short gap after each. Hiss is steady noise under everything."""
    t = np.arange(int(0.8 * rate)) / rate
    parts = [x for p in pitches for x in (0.1 * sum(np.sin(2 * np.pi * p * k * t) / k for k in (1, 2, 3)), np.zeros(int(0.2 * rate)))]
    sound = np.concatenate(parts)
    return audio.write(sound + np.random.default_rng(0).normal(0, hiss, len(sound)) if hiss else sound, rate)


def spoken():
    return httpx.Response(200, json={"audios": [base64.b64encode(tone([200])).decode()], "request_id": "r1"})


def answers(**extra):
    """A stand-in for Sarvam. Each path gives its replies in order and then repeats the last one."""
    replies = {"/text-to-speech": [spoken()], "/speech-to-text": [httpx.Response(200, json={"transcript": LINE.text})],
               "/v2/systemone": [httpx.Response(200, json={"answers": {"meaning": {"noul": 0.9}, "extra": {"noul": 0.1}}, "usage": {"input_tokens": 100}})], **extra}
    calls = []

    def answer(request):
        calls.append(request)
        options = replies[request.url.path]
        reply = options.pop(0) if len(options) > 1 else options[0]
        if isinstance(reply, BaseException):
            raise reply
        return reply

    http = httpx.Client(transport=httpx.MockTransport(answer), base_url="https://example.test")
    return Sarvam("key", http=http, sleep=lambda s: None), calls


def speech_calls(calls):
    return sum(request.url.path == "/text-to-speech" for request in calls)


# Spending


@pytest.mark.parametrize("trouble,charged", [
    (httpx.ReadTimeout("slow"), 2),                # it may have been spoken and billed before we gave up
    (httpx.RemoteProtocolError("dropped"), 2),
    (httpx.Response(504), 2),
    (httpx.ConnectError("no route"), 1),           # never arrived
    (httpx.Response(503), 1),                      # turned away
])
def test_requests_that_may_have_been_billed_are_counted(tmp_path, trouble, charged):
    api, calls = answers(**{"/text-to-speech": [trouble, spoken()]})
    lab = Lab(api, voices(), Budget(100), tmp_path)
    assert lab.take(LINE, PLAIN, 0).request_id == "r1"
    assert speech_calls(calls) == 2
    assert lab.budget.by_kind["speech"] == pytest.approx(COST * charged)


def test_retries_cannot_pass_the_limit(tmp_path):
    api, calls = answers(**{"/text-to-speech": [httpx.ReadTimeout("slow")]})
    lab = Lab(api, voices(), Budget(COST * 2.5), tmp_path)
    with pytest.raises(OutOfBudget):
        lab.take(LINE, PLAIN, 0)
    assert speech_calls(calls) == 2 and lab.budget.spent <= lab.budget.limit


def test_an_unreadable_answer_still_counts_as_spent(tmp_path):
    api, _ = answers(**{"/text-to-speech": [httpx.Response(200, json={"surprise": 1})]})
    lab = Lab(api, voices(), Budget(100), tmp_path)
    with pytest.raises(KeyError):
        lab.take(LINE, PLAIN, 0)
    assert lab.budget.spent == pytest.approx(COST)


def test_a_refused_request_is_free(tmp_path):
    api, _ = answers(**{"/text-to-speech": [httpx.Response(400, json={"error": {"message": "no"}})]})
    lab = Lab(api, voices(), Budget(100), tmp_path)
    assert lab.refuses("new", "en-IN", text="") == 400 and lab.budget.spent == 0


def test_no_answer_to_a_bad_request_is_not_a_yes(tmp_path):
    api, _ = answers(**{"/text-to-speech": [httpx.ReadTimeout("slow")]})
    assert Lab(api, voices(), Budget(100), tmp_path).refuses("new", "en-IN", speaker="nobody") == 0


@pytest.mark.parametrize("limit", [float("nan"), -1])
def test_a_limit_that_makes_no_sense_buys_nothing(limit):
    with pytest.raises(OutOfBudget), Budget(limit).buying("speech", 0.1):
        pass


# Ideas from the language model


@pytest.mark.parametrize("content,expected", [("LINE: Pay ₹90 today.", "LINE: Pay ₹90 today."), (None, "")])
def test_ideas_come_back_as_plain_text_and_are_paid_for(tmp_path, content, expected):
    reply = {"choices": [{"message": {"content": content}}], "usage": {"prompt_tokens": 500, "completion_tokens": 400}}
    api, calls = answers(**{"/v2/chat/completions": [httpx.Response(200, json=reply)]})
    lab = Lab(api, voices(), Budget(0.025), tmp_path)
    assert lab.think("write lines") == expected
    assert lab.budget.by_kind["ideas"] == pytest.approx(0.015)
    sent = json.loads(calls[0].content)
    assert (sent["model"], sent["reasoning_effort"], sent["max_tokens"]) == ("sarvam-105b", "none", 500)
    assert "response_format" not in sent


# Saving


@pytest.mark.parametrize("last", [1, 2, 3])
def test_a_killed_run_leaves_no_half_files(tmp_path, monkeypatch, last):
    """Stop in the middle of the first, second or third file, then carry on."""
    real, writes, api = lab_module.Path.write_bytes, [], FakeSarvam(())

    def killed(path, data):
        writes.append(path)
        real(path, data if len(writes) < last else data[: len(data) // 2])
        if len(writes) == last:
            raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(lab_module.Path, "write_bytes", killed)
        with pytest.raises(KeyboardInterrupt):
            Lab(api, voices(), Budget(100), tmp_path).take(LINE, PLAIN, 0)
    clip = Lab(api, voices(), Budget(100), tmp_path).take(LINE, PLAIN, 0)
    assert clip.request_id and clip.transcript == LINE.text and clip.sound["seconds"] > 2
    assert sorted(p.suffix for p in tmp_path.iterdir()) == [".json", ".wav"]


def test_a_clip_never_lands_without_its_request_id(tmp_path, monkeypatch):
    real = lab_module.os.replace

    def killed(source, target):
        real(source, target)
        raise KeyboardInterrupt

    with monkeypatch.context() as patch:
        patch.setattr(lab_module.os, "replace", killed)
        with pytest.raises(KeyboardInterrupt):
            Lab(FakeSarvam(()), voices(), Budget(100), tmp_path).take(LINE, PLAIN, 0)
    assert all(p.with_suffix(".json").exists() for p in tmp_path.glob("*.wav"))
    assert Lab(FakeSarvam(()), voices(), Budget(100), tmp_path).take(LINE, PLAIN, 0).request_id


def test_a_new_recording_never_keeps_the_old_transcript(tmp_path):
    first = Lab(FakeSarvam(()), voices(), Budget(100), tmp_path).take(LINE, PLAIN, 0)
    note = first.path.with_suffix(".json")
    note.write_text(json.dumps({**json.loads(note.read_text()), "transcript": "something else"}))
    first.path.unlink()
    assert Lab(FakeSarvam(()), voices(), Budget(100), tmp_path).take(LINE, PLAIN, 0).transcript == LINE.text


def test_a_damaged_note_does_not_stop_the_run(tmp_path):
    api = FakeSarvam(())
    clip = Lab(api, voices(), Budget(100), tmp_path).take(LINE, PLAIN, 0)
    clip.path.with_suffix(".json").write_text('{"request_id": "pra')
    assert Lab(api, voices(), Budget(100), tmp_path).take(LINE, PLAIN, 0).transcript == LINE.text


# The command line


@pytest.fixture
def desk(tmp_path, monkeypatch):
    """The commands with a made-up Sarvam behind them and their own empty runs folder."""
    monkeypatch.setattr(cli, "RUNS", tmp_path)
    monkeypatch.setattr(cli, "read_env", lambda: {"SARVAM_API_KEY": "key"})
    monkeypatch.setattr(cli, "read_voices", lambda env: {name: replace(v, price_per_1000=1) for name, v in voices().items()})
    monkeypatch.setattr(cli, "own_lines", lambda env, languages=None: [LINE])

    def use(api):
        monkeypatch.setattr(cli, "Sarvam", lambda key: api)
        return tmp_path

    return use


def ledger(folder):
    path = folder / "spent.jsonl"
    return [json.loads(row) for row in path.read_text().splitlines()] if path.exists() else []


def test_a_resumed_run_starts_from_what_it_spent(desk, capsys):
    folder = desk(FakeSarvam(()))
    (folder / "spent.jsonl").write_text(
        json.dumps({"run": "a", "spent": 1.5, "at": 1}) + "\n" + json.dumps({"run": "b", "spent": 7, "at": 2}) + "\n")
    cli.main(["run", "--name", "a", "--limit", "3", "--only", "plain", "feeling"])
    assert 1.5 < sum(row["spent"] for row in ledger(folder) if row["run"] == "a") <= 3
    assert "Limit of Rs 3.00" in capsys.readouterr().out
    before = len(ledger(folder))
    cli.main(["run", "--name", "a", "--limit", "3", "--only", "plain", "feeling"])
    assert len(ledger(folder)) == before


def test_a_damaged_ledger_stops_before_spending(desk):
    api = FakeSarvam(())
    folder = desk(api)
    (folder / "spent.jsonl").write_text('{"run": "a", "sp')
    with pytest.raises(SystemExit, match="Line 1"):
        cli.main(["run", "--name", "a"])
    assert not api.calls


def test_replay_has_its_own_small_allowance(desk):
    """A run that used up its limit can still be replayed."""
    folder = desk(FakeSarvam(("capitals",)))
    cli.main(["run", "--name", "a", "--limit", "9", "--only", "markup"])
    with (folder / "spent.jsonl").open("a") as file:
        file.write(json.dumps({"run": "a", "spent": 50, "at": 1}) + "\n")
    before = len(ledger(folder))
    cli.main(["replay", "1", "--name", "a", "--takes", "2"])
    assert len(ledger(folder)) > before


@pytest.mark.parametrize("command", [["hello"], ["run", "--name", "a"]])
def test_spending_is_written_down_when_things_go_wrong(desk, command, capsys):
    api = FakeSarvam(())

    def broken(wav, language):
        raise RuntimeError("the listener fell over")

    api.listen = broken
    folder = desk(api)
    with pytest.raises(RuntimeError):
        cli.main(command)
    assert ledger(folder) and "Estimated cost" in capsys.readouterr().out
    if command[0] == "run":
        assert "RuntimeError" in (folder / "a" / "report.md").read_text()


def test_replay_writes_down_spending_when_it_stops(desk):
    api = FakeSarvam(("capitals",))
    folder = desk(api)
    cli.main(["run", "--name", "a", "--limit", "9", "--only", "markup"])
    before = len(ledger(folder))

    def broken(wav, language):
        raise ApiError(500, "down")

    api.listen = broken
    with pytest.raises(SystemExit):
        cli.main(["replay", "1", "--name", "a", "--takes", "2"])
    assert len(ledger(folder)) > before


def test_unknown_language_says_what_there_is():
    with pytest.raises(SystemExit) as problem:
        cli.own_lines({}, ["xx-XX"])
    assert "xx-XX" in str(problem.value) and "en-IN" in str(problem.value)


# Keys


@pytest.mark.parametrize("key", ["abc\ndef", "abc\x00def", "abc def", "ключ", "abc\u200bdef"])
def test_a_key_with_odd_characters_is_refused_and_never_shown(key):
    with pytest.raises(SystemExit) as problem:
        Sarvam(key)
    assert key not in str(problem.value) and problem.value.__cause__ is None


def test_env_file_is_read(tmp_path, monkeypatch):
    monkeypatch.delenv("SARVAM_API_KEY", raising=False)
    (tmp_path / "env").write_text('# note\nSARVAM_API_KEY = "abc"\n')
    assert read_env(tmp_path / "env") == {"SARVAM_API_KEY": "abc"}


# Hum and odd openings


def test_hum_and_a_different_opening_stand_out():
    clean, hum, turned = tone([200, 200, 200]), tone([200, 200, 200], hiss=0.02), tone([150, 200, 200])
    assert audio.beside(clean, clean) == {"hum": 0.0, "opening": 0.0}
    assert audio.beside(hum, clean)["hum"] > 20 and abs(audio.beside(hum, clean)["opening"]) < 0.5
    assert audio.beside(turned, clean)["opening"] == pytest.approx(-5, abs=0.5) and audio.beside(turned, clean)["hum"] == 0
    assert audio.beside(tone([200]), clean)["opening"] is None  # too short to have an opening and a rest


def test_the_free_demo_command_runs(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "RUNS", tmp_path)
    monkeypatch.setattr("sys.argv", ["offscript", "demo", "--takes", "12"])
    cli.main()
    assert (tmp_path / "demo" / "report.md").exists() and "new clips" in capsys.readouterr().out


# English meanings in the report


def found_in(lab, *ids):
    lines = {line.id: line for line in load(["lines/english.jsonl", "lines/odia.jsonl", "lines/telugu.jsonl"])}
    findings = [Finding("cut ending", "S2", lines[i], Variant("plain", "plain"), 4, 10) for i in ids]
    return SimpleNamespace(lab=lab, findings=findings, log=lambda text: None)


def test_a_finding_gets_its_meaning_in_english_once_per_line(tmp_path):
    api, calls = answers(**{"/translate": [httpx.Response(200, json={"translated_text": "Your seat is 15, not 50."})]})
    lab = Lab(api, voices(), Budget(1), tmp_path)
    agent = found_in(lab, "od-swap", "en-emi", "od-swap")
    report.add_meanings(agent)
    assert [f.meaning for f in agent.findings] == ["Your seat is 15, not 50.", "", "Your seat is 15, not 50."]
    sent, line = json.loads(calls[0].content), agent.findings[0].line
    assert len(calls) == 1 and sent == {"model": "sarvam-translate:v1", "input": line.text,
                                        "source_language_code": "od-IN", "target_language_code": "en-IN"}
    assert lab.budget.by_kind["translation"] == pytest.approx(len(line.text) * 0.002)


@pytest.mark.parametrize("reply,limit", [(httpx.Response(400, json={"error": {"message": "no"}}), 1), (httpx.Response(403), 1),
                                         (httpx.Response(200, json={"translated_text": "x"}), 0.001)])
def test_the_report_does_not_depend_on_the_meanings(tmp_path, reply, limit):
    api, _ = answers(**{"/translate": [reply]})
    agent = found_in(Lab(api, voices(), Budget(limit), tmp_path), "te-dose")
    report.add_meanings(agent)
    assert agent.findings[0].meaning == ""


def test_the_written_report_shows_the_meaning(tmp_path):
    api = FakeSarvam(["ending"])
    api.translate = lambda text, language: "Give 2.5 ml, 3 times a day."
    lab = Lab(api, voices(), Budget(1e9), tmp_path / "clips")
    lines = [line for line in load(["lines/odia.jsonl"]) if line.id == "od-dose"]
    agent = Agent(lab, lines, max_takes=80, families=["feeling"], log=lambda text: None)
    agent.run()
    report.add_meanings(agent)
    page = report.save(agent, tmp_path, "meanings").read_text(encoding="utf8")
    assert "- In English: Give 2.5 ml, 3 times a day. (machine translation, by Sarvam Translate)" in page
