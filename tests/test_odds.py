"""The sums behind repeat, explain and predict."""

import random

import pytest

from offscript import checks, odds
from offscript.budget import Budget
from offscript.explore import Explorer
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.limits import Limits
from offscript.notebook import Notebook

CAUSES = {"digits": {"style": ["angry"], "number": ["exact"]}, "ending": {"style": ["whisper"]}, "loop": {"speaker": ["second"]}}


def agent(folder, bugs=(), seed=1, often=None, language="ta-IN", mishears=0.0, **more):
    return Explorer(Lab(FakeSarvam(bugs, seed, mishears=mishears, often=often), voices(), Budget(1e9), folder), language, seed=seed, **more)


def repeats(rate, tries=2000):
    luck, real, takes = random.Random(1), 0, 0
    for _ in range(tries):
        bad = n = 0
        while (said := odds.settled(bad, n)) is None:
            bad, n = bad + (luck.random() < rate), n + 1
        real, takes = real + said, takes + n
    return real / tries, takes / tries


def test_repeat_is_quick_when_it_is_clear_and_patient_when_it_is_not():
    assert [odds.settled(*row) for row in ((4, 4), (0, 4), (1, 4), (1, 3))] == [True, False, None, None]
    for rate, least in ((0.3, 0.55), (0.5, 0.9), (0.9, 0.99)):
        assert repeats(rate)[0] >= least
    called, takes = repeats(0.04)
    assert called < 0.02 and takes < 8
    assert all(odds.settled(bad, odds.MOST) is not None for bad in range(odds.MOST + 1))


def test_one_slip_is_never_called_a_fault():
    assert not any(odds.settled(1, n) for n in range(1, odds.MOST + 1))


def test_an_idea_learns_the_rate_from_the_takes():
    here, there = {"a": 1}, {"a": 2}
    rare = odds.Idea(lambda p: p == here, [(here, 6, 20), (there, 0, 20)])
    often = odds.Idea(lambda p: p == here, [(here, 19, 20), (there, 0, 20)])
    assert 0.25 < rare.rate() < 0.4 and often.rate() > 0.85 and rare.rate(False) < 0.06
    assert sum(rare.expects(here, 4)) == pytest.approx(1)


def test_a_place_that_cannot_share_the_rate_is_odd():
    places = [{"n": n} for n in range(4)]
    idea = odds.Idea(lambda p: p["n"] < 3, [(places[0], 8, 8), (places[1], 8, 8), (places[2], 0, 8), (places[3], 0, 8)])
    assert idea.odd(4) == [2]
    rare = odds.Idea(lambda p: p["n"] < 3, [(places[0], 3, 8), (places[1], 1, 8), (places[2], 0, 4), (places[3], 0, 8)])
    assert rare.odd(4) == []        # three in ten, so an empty place is no surprise


def test_the_best_test_is_where_the_ideas_disagree():
    a, b, c = ({"n": n} for n in range(3))
    evidence = [(a, 3, 4)]
    ideas = [odds.Idea(lambda p: p in (a, b), evidence), odds.Idea(lambda p: p == a, evidence)]
    weights = odds.weigh(ideas)
    assert odds.gain(ideas, weights, b, 4) > 0.2 and odds.gain(ideas, weights, c, 4) == pytest.approx(0, abs=1e-9)


def test_a_rare_fault_gets_a_bigger_proof():
    here, there = {"a": 1}, {"a": 2}
    plan = lambda bad: odds.plan(odds.Idea(lambda p: p == here, [(here, bad, 40), (there, 0, 40)]), 4, 7, (6, 8, 10, 12))
    (many, least, power), (few, _, sure) = plan(12), plan(38)
    assert few == 6 and sure >= 0.9 and many > few and least >= 2 and power > 0.7


@pytest.mark.parametrize("bug", CAUSES)
def test_a_fault_that_strikes_in_two_takes_of_five_is_still_explained(tmp_path, bug):
    right = 0
    for seed in range(3):
        x = agent(tmp_path / str(seed), (bug,), seed, often=0.4, finds=1)
        x.run()
        right += any(e["held"] and e["when"] == CAUSES[bug] for e in x.memory)
    assert right >= 2


def test_what_would_count_is_sealed_with_the_prediction(tmp_path):
    x = agent(tmp_path, ("loop",), often=1, finds=1)
    x.run()
    rule = x.memory[0]["rule"]
    assert rule["takes"] == 6 and 2 <= rule["least"] <= 3 and rule["rate"] > 0.8 and rule["power"] >= 0.9
    assert all(row["made"] == rule["takes"] for row in x.memory[0]["rows"])


def test_every_setting_is_checked_for_extra_words(tmp_path):
    """This check once looked at plain takes only, so the loop blamed the plain voice for what the listener misheard."""
    x = agent(tmp_path, mishears=0.05)
    x.prepare()
    for point in x.points:
        if point["number"] == "exact" and point["length"] == "long":
            assert any(clip.has("extra words") for clip in x.record(point, 8)), point


def test_only_a_misheard_word_is_not_proof(tmp_path):
    for seed in range(4):
        x = agent(tmp_path / str(seed), seed=seed, mishears=0.02, looks=24)
        x.run()
        assert all(entry["ears"] for entry in x.memory if entry["held"])


def test_a_lesson_about_a_rare_fault_is_not_thrown_away(tmp_path):
    book = Notebook("practice")
    book.open_run()
    book.learn("mistakes", "ta-IN", "loop", ["loop"], CAUSES["loop"], "It happens with the second speaker")
    kept = 0
    for seed in range(6):
        notes = Notebook("practice", book.dump())
        x = agent(tmp_path / str(seed), ("loop",), seed, often=0.5, notes=notes, looks=1)
        x.prepare()
        notes.open_run()
        x.recall()
        kept += bool(x.known)
    assert kept >= 5


class Clip:
    def __init__(self, bad):
        self.bad, self.flags = bad, []

    def has(self, check):
        return self.bad


@pytest.mark.parametrize("known, fault", [({"style": ["angry"]}, {"style": ["whisper"]}), ({"number": ["round"]}, {"number": ["exact"]})])
def test_a_known_fault_next_door_does_not_hide_a_new_one(tmp_path, known, fault):
    """We never test places a lesson explains, so two causes that differ only there can never be told apart."""
    right = 0
    for seed in range(4):
        x, luck = agent(tmp_path, seed=seed), random.Random(seed)
        x.known = [{"when": known, "signs": ["loop"]}]

        def record(point, takes, *rest, **more):
            out = [Clip(luck.random() < (0.9 if all(point[f] in v for f, v in fault.items()) else 0.0)) for _ in range(takes)]
            x.clips += [(point, clip) for clip in out]
            return out
        x.record, x.case = record, lambda *a, **k: None
        start = next(p for p in x.points if all(p[f] in v for f, v in fault.items()))
        record(start, 4)
        best = x.explain("loop", start)
        right += bool(best) and best["when"] == fault
    assert right >= 3


def test_a_failed_request_does_not_dismiss_a_fault(tmp_path):
    x = agent(tmp_path)
    script = [[True, False, False, False], [], *[[True]] * 12]
    x.record = lambda point, takes, *rest, **more: [Clip(bad) for bad in script.pop(0)]
    x.case = lambda *a, **k: None
    first = Clip(True)
    first.flags = [checks.Flag("loop", checks.S2, "")]
    assert x._repeat(x.points[0], [first]) == ("loop", x.points[0]) and not x.dropped


def test_a_sign_that_may_be_misheard_is_followed_up_at_once(tmp_path):
    """Added words show up only as "extra words". Leaving such signs for last hid real faults from every short run."""
    x = agent(tmp_path)

    def record(point, takes, *rest, **more):
        out = [Clip(True) for _ in range(takes)]
        for clip in out:
            clip.flags = [checks.Flag("extra words", checks.S2, "")]
        return out
    x.record, x.case = record, lambda *a, **k: None
    x.prepare()
    assert x.notice()[0] == "extra words" and len(x.looked) <= 4      # in the first round, not after looking everywhere


def test_added_words_are_traced_to_the_row_of_dots(tmp_path):
    for seed in range(3):
        x = Limits(Lab(FakeSarvam(("filler",), seed, often=0.85), voices(), Budget(1e9), tmp_path / str(seed)), "hi-IN", seed=seed, max_clips=150, looks=30)      # as many as the page asks for
        x.run()
        assert [entry["when"] for entry in x.memory if entry["held"] and entry["ears"]] == [{"push": ["marks"]}]
