"""Finding which digits make an amount go wrong. Every fault here is made up."""

import random
from pathlib import Path

import pytest

from offscript import amounts, cli
from offscript.amounts import BIGGEST, Digger, digit, labels, write
from offscript.languages import LANGUAGES
from offscript.seeds import fits, number_ideas

RULES = {
    "a lost ten": lambda n: n % 10 == 0 and digit(n, 1) in (1, 2, 5, 9) and digit(n, 2) not in (0, None),
    "ends in 7 or 9": lambda n: n % 10 in (7, 9),
    "teens": lambda n: 11 <= n % 100 <= 19,
    "zero inside": lambda n: "0" in str(n).rstrip("0"),
    "lakhs": lambda n: n >= 100_000,
    "five digits or more": lambda n: n >= 10_000,
    "ends in 47": lambda n: n % 100 == 47,
    "hundreds digit 4": lambda n: digit(n, 2) == 4,
    "a 6 anywhere": lambda n: "6" in str(n),
}


def some(fits, wanted, dice):
    while True:
        size = dice.randrange(1, 7)
        n = dice.randrange(10 ** (size - 1), min(10**size, BIGGEST + 1))
        if fits(n) == wanted:
            return n


def dig(fits, seed, strikes=1.0):
    dice = random.Random(seed)
    return Digger(lambda n: fits(n) and dice.random() < strikes, seed=seed).dig(some(fits, True, dice))


def test_amounts_are_written_the_indian_way():
    assert [write(n) for n in (7, 999, 1000, 19069, 150000, 199999, 12345678)] == ["7", "999", "1,000", "19,069", "1,50,000", "1,99,999", "1,23,45,678"]


def test_every_amount_gets_the_right_labels():
    names = amounts.PLACES
    for n in range(1, BIGGEST + 1):
        got, text = labels(n), str(n)
        assert [got[name] for name in names] == [int(text[-1 - place]) if place < len(text) else None for place in range(6)]
        assert got["length"] == len(text) and got["lakhs or more"] == (len(text) == 6) and got["commas"] == (len(text) > 3) + (len(text) > 5)
        assert got["round tens"] == (len(text) > 1 and text[-1] == "0" and text[-2] != "0") and got["round hundreds"] == (len(text) > 2 and text[-2:] == "00")
        assert got["teens"] == (len(text) > 1 and text[-2] == "1" and text[-1] != "0") and got["zero inside"] == any(c == "0" and text[at:].strip("0") for at, c in enumerate(text))


@pytest.mark.parametrize("name", RULES)
def test_a_steady_fault_gets_a_rule_that_holds_for_new_amounts(name):
    fits, scores = RULES[name], []
    for seed in range(12):
        found, dice = dig(fits, seed), random.Random(seed + 500)
        new = [n for n in (some(fits, side, dice) for side in (True, False) for _ in range(50)) if n not in found.heard]
        scores.append(sum(found.rule.fits(n) == fits(n) for n in new) / len(new) if found.rule else 0)
        assert found.clips <= amounts.MOST and not set(found.sealed) - set(found.heard)
    assert sum(scores) / len(scores) >= 0.9


@pytest.mark.parametrize("name", RULES)
def test_nothing_is_claimed_about_a_fault_that_comes_and_goes(name):
    assert not any(dig(RULES[name], seed, strikes=0.6).rule for seed in range(25))


def test_a_healthy_voice_and_a_voice_that_is_always_wrong_get_no_rule():
    healthy, broken = Digger(lambda n: False).dig(9990), Digger(lambda n: True).dig(9990)
    assert healthy.rule is None and "did not come out the same" in healthy.why
    assert broken.rule is None and "not about the digits" in broken.why


def test_one_slip_of_the_listener_does_not_end_the_hunt():
    said = []

    def say(n):
        said.append(n)
        return RULES["lakhs"](n) != (len(said) == 2)        # the second take is misheard
    found = Digger(say).dig(150_000)
    assert found.rule and found.rule.fits(120_000) and not found.rule.fits(12_000)


def test_it_stops_when_nobody_can_tell_or_the_clips_run_out():
    assert "Nobody could tell" in Digger(lambda n: None).dig(150).why
    short = Digger(RULES["a lost ten"], most=10).dig(9990)
    assert short.rule is None and short.clips == 10 and "limit" in short.why


def test_the_rule_is_said_in_plain_words():
    said = dig(RULES["ends in 7 or 9"], 1).rule.says()
    assert said == "The amount goes wrong when the ones digit is 7 or 9"


def test_the_command_finds_the_planted_fault(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "RUNS", tmp_path)
    cli.main(["digits", "--amount", "4120", "--language", "ta-IN", "--practice"])
    out = capsys.readouterr().out
    assert "The amount goes wrong when the ones digit is 0 and the tens digit is 1 or 2" in out and (tmp_path / "digits-ta-IN-4120-practice" / "digits.json").exists()


def test_ideas_about_amounts_are_listed_without_a_clip(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "RUNS", tmp_path)
    cli.main(["digits", "--language", "kn-IN"])
    out = capsys.readouterr().out
    assert "9,990" in out and "Try 83," in out and "not from a voice" in out and not list(tmp_path.iterdir())
    cli.main(["digits", "--language", "ta-IN"])
    assert "No ideas" in capsys.readouterr().out


def test_each_idea_agrees_with_its_own_examples():
    for idea in number_ideas():
        assert idea["language"] in LANGUAGES and all(fits(idea, n) for n in idea["try"]) and not any(fits(idea, n) for n in idea["compare"])


def test_the_number_library_is_not_needed():
    root = Path(__file__).resolve().parent.parent
    assert "numtowords" not in (root / "pyproject.toml").read_text(encoding="utf8")
    assert '"lines/numbers.json"' in (root / "live" / "worker.js").read_text(encoding="utf8")
