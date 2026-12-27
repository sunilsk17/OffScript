"""Do our own listeners notice mistakes that we planted?"""

import random
import re

import pytest

from offscript import hearing
from offscript.budget import Budget
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.languages import LANGUAGES
from offscript.limits import Limits
from offscript.notebook import Notebook


def lab(folder, api=None):
    return Lab(api or FakeSarvam((), 1), voices(), Budget(1e9), folder)


@pytest.mark.parametrize("language", LANGUAGES)
def test_every_planted_mistake_is_a_real_one(language):
    for seed in range(20):
        rows = hearing.messages(language, random.Random(seed))
        assert len(rows) == 8
        for kind, line, wrong in rows:
            assert wrong != line.text and len(wrong) > 8 and not re.search(r"\[|\]", wrong + line.text), (kind, line.text, wrong)


@pytest.mark.parametrize("language", LANGUAGES)
def test_a_good_listener_catches_them_all_and_accuses_nobody(tmp_path, language):
    found = hearing.test(lab(tmp_path), language)
    assert [(row["caught"], row["of"]) for row in found["rows"].values()] == [(2, 2)] * 4 and (found["accused"], found["right"]) == (0, 8)


def test_a_listener_that_repairs_mistakes_is_noticed(tmp_path):
    """It writes the full code although one digit was never said, so real faults would stay hidden."""
    class Repairs(FakeSarvam):
        def listen(self, wav, language, **how):
            return {"text": re.sub(r"(?<![\d,])\d{5}(?![\d,])", lambda m: next(code for _, code in hearing.SETS if code.startswith(m[0])), super().listen(wav, language, **how)["text"])}
    found = hearing.test(lab(tmp_path, Repairs((), 1)), "hi-IN")
    assert found["rows"]["code"]["caught"] == 0 and found["rows"]["amount"]["caught"] == 2
    assert "caught 6" in hearing.in_words(found) and "a code without its last digit" in hearing.in_words(found)


def test_it_runs_once_for_each_language_and_the_team_shares_it(tmp_path):
    def go(book, language, folder):
        told = []
        Limits(lab(tmp_path / folder), language, seed=1, max_clips=40, looks=4, exam=True, ears=True, notes=book, tell=lambda kind, **row: told.append((kind, row))).run()
        return [row for kind, row in told if kind == "hearing"]
    mine = Notebook("practice-new")
    first = go(mine, "hi-IN", "a")
    assert first[0]["language"] == "hi-IN" and mine.ears()["ears|hi-IN|code|caught"] == [2, 0]
    assert not go(mine, "hi-IN", "b") and go(mine, "ta-IN", "c")
    theirs = Notebook("practice-new")
    theirs.merge(mine.dump())
    assert theirs.heard("hi-IN") and theirs.heard("ta-IN") and not go(theirs, "ta-IN", "d")


@pytest.mark.parametrize("limit, tested", [(2, False), (10, False), (25, True)])
def test_a_small_run_spends_its_money_on_the_voice(tmp_path, limit, tested):
    """It took all of a Rs 2 run and a fifth of a Rs 10 run before the voice under test had said a word."""
    told, book = [], Notebook("practice-new")
    small = Lab(FakeSarvam((), 1), voices(), Budget(limit), tmp_path)
    Limits(small, "hi-IN", seed=1, max_clips=30, looks=4, exam=True, ears=True, notes=book, tell=lambda kind, **row: told.append((kind, row))).run()
    assert any(kind == "hearing" for kind, _ in told) is tested and book.heard("hi-IN") is tested
    assert any("Skipped the hearing test" in row.get("text", "") for kind, row in told if kind == "log") is not tested
    assert any(kind == "case" for kind, _ in told)


def test_without_an_older_voice_it_is_skipped(tmp_path):
    alone = Lab(FakeSarvam((), 1), {"new": voices()["new"]}, Budget(1e9), tmp_path)
    book = Notebook("practice-new")
    Limits(alone, "hi-IN", seed=1, max_clips=20, looks=4, exam=True, ears=True, notes=book).run()
    assert not book.ears()
