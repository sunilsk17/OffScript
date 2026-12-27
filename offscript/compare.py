"""Does the notebook help? Runs the loop with and without it on the same pretend voices, with the same number of clips.

We planted the faults, so we know the truth: a finding only counts if the fault it points to is really there.
This says nothing about a real voice.
"""

import random
import tempfile
from collections import Counter
from math import comb
from pathlib import Path

from .budget import Budget
from .fake import FakeSarvam, voices
from .lab import Lab
from .limits import Limits
from .notebook import Notebook, family

PRACTICE = ("digits", "ending", "loop", "zero", "tail")     # the faults we built the notebook with
HELD_OUT = ("code", "english", "echo", "filler")            # faults we kept away until the notebook was finished
RUNS, CLIPS, LOOKS = 4, 150, 16
LANGUAGES = ("hi-IN", "ta-IN", "kn-IN", "te-IN", "bn-IN", "mr-IN")


def truth(agent, entry):
    """The planted fault behind a finding, or None if the finding is a false alarm."""
    bad, struck = {name for row in entry["rows"] if row["fails"] for name in row["bad"]}, Counter()
    clips = {c.path.name: c for _, c in agent.heard if c.path.name in bad}.values()
    for clip in clips:
        struck.update(agent.lab.api.struck.get(clip.request_id, ()))
    name, count = next(iter(struck.most_common(1)), (None, 0))
    return name if count * 2 > len(clips) else None


def arm(faults, seed, learns, runs=RUNS, clips=CLIPS, looks=LOOKS, step=lambda **more: None):
    """Several runs in a row on one voice. Returns every proven finding with the number of clips spent so far."""
    found, spent, notes, luck = [], 0, None, random.Random(seed)
    order = luck.sample(LANGUAGES, len(LANGUAGES))
    for number in range(runs):
        with tempfile.TemporaryDirectory() as folder:
            lab = Lab(FakeSarvam(tuple(faults), seed * 100 + number, often=0.85), voices(), Budget(1e9), Path(folder))
            book = Notebook("practice", notes) if learns else None
            at = []

            def tell(kind, **more):
                if kind == "remember" and more["entry"]["held"]:
                    at.append((agent.made, more["entry"]))
            agent = Limits(lab, order[number % len(order)], "payment", seed * 100 + number, None, tell, clips, looks=looks, notes=book)
            agent.run()
            agent.finish()
            found += [{"clips": spent + made, "run": number + 1, "fault": truth(agent, entry), "says": entry["says"]} for made, entry in at]
            spent += agent.made
            notes = book.dump() if book else None
            step(learns=learns, run=number + 1, of=runs, clips=spent, found=[row for row in found if row["fault"]])
    return {"found": found, "clips": spent, "notes": notes}


TRIALS = 6     # voices' worth of luck for each lesson: the same six seeds with it and without it


def _worth(faults, data, voice, goal, seed, clips):
    """One run that starts from this notebook. Every fault it can explain counts, and more so when it could explain it early.

    A lesson from the notebook only counts when this run saw it come true. So nothing here needs to know which faults we planted.
    """
    explained = {}

    def tell(kind, **more):
        if kind == "recall" and more["held"]:
            explained.setdefault((family(more["lesson"]["check"]), str(more["lesson"]["when"])), agent.made)
        elif kind == "remember" and more["entry"]["held"]:
            explained.setdefault((family(more["entry"]["check"]), str(more["entry"]["when"])), agent.made)
    with tempfile.TemporaryDirectory() as folder:
        lab = Lab(FakeSarvam(tuple(faults), seed, often=0.85), voices(), Budget(1e9), Path(folder))
        agent = goal(lab, LANGUAGES[seed % len(LANGUAGES)], "payment", seed, None, tell, clips, looks=LOOKS, notes=Notebook(voice, data))
        agent.run()
    return sum(1 - at / (clips + 1) for at in explained.values()), sum(at is not None for at in explained.values())


def trial(faults, data, voice, lesson, goal=Limits, seed=1, trials=TRIALS, clips=CLIPS):
    """Does this lesson help? The same runs with it and without it, on a pretend voice with these faults.

    It is alone in the notebook, because a run has time for two lessons and others would take its turn. It stays only if the runs
    with it did better. A tie is not enough, because every lesson costs clips to test."""
    book, without = Notebook(voice, data), Notebook(voice)
    book.lessons[:] = [n for n in book.lessons if n["id"] == lesson]
    book.mine.update(suspects=[], open=[])
    for notes in (book, without):
        notes.mine["runs"] = Notebook(voice, data).run
    scores = [(_worth(faults, book.dump(), voice, goal, seed * 100 + n, clips)[0], _worth(faults, without.dump(), voice, goal, seed * 100 + n, clips)[0]) for n in range(trials)]
    better, worse = sum(a > b for a, b in scores), sum(a < b for a, b in scores)
    luck = sum(comb(better + worse, k) for k in range(better, better + worse + 1)) / 2 ** (better + worse) if better + worse else 1.0
    return {"with": round(sum(a for a, _ in scores) / trials, 2), "without": round(sum(b for _, b in scores) / trials, 2), "better": better, "worse": worse, "trials": trials, "keep": luck < 0.1}


def pair(job):
    faults, seed, sizes = job
    out = {"seed": seed, "faults": list(faults)}
    for name, learns in (("fresh", False), ("learns", True)):
        got = arm(faults, seed, learns, **sizes)
        firsts = {}
        for row in got["found"]:
            if row["fault"]:
                firsts.setdefault(row["fault"], row["clips"])
        out[name] = {"clips": got["clips"], "firsts": sorted(firsts.values()), "faults": sorted(firsts), "proofs": len(got["found"]),
                     "false": sum(not row["fault"] for row in got["found"])}
    return out


def jobs(pairs, pool, planted=4, seed=1, **sizes):
    luck = random.Random(seed)
    return [(tuple(sorted(luck.sample(pool, min(planted, len(pool))))), seed * 1000 + n, sizes) for n in range(pairs)]


def curve(rows, side, points=40, clips=RUNS * CLIPS):
    """Different faults found per voice, after each number of clips. An average over all pairs."""
    return [[round(clips * n / points), round(sum(sum(first <= clips * n / points for first in r[side]["firsts"]) for r in rows) / len(rows), 3)] for n in range(points + 1)]


def summary(rows):
    """Wins, ties and losses, faults per 100 clips, and how likely the wins are by luck alone."""
    score = lambda side, row: len(row[side]["faults"])
    wins, losses = sum(score("learns", r) > score("fresh", r) for r in rows), sum(score("learns", r) < score("fresh", r) for r in rows)
    decided = wins + losses
    out = {"pairs": len(rows), "wins": wins, "losses": losses, "ties": len(rows) - decided,
           "luck": sum(comb(decided, k) for k in range(wins, decided + 1)) / 2 ** decided if decided else 1.0, "planted": sum(len(r["faults"]) for r in rows)}
    for side in ("fresh", "learns"):
        clips, found = sum(r[side]["clips"] for r in rows), sum(score(side, r) for r in rows)
        out[side] = {"found": found, "clips": clips, "per_100": round(100 * found / clips, 2) if clips else 0, "false": sum(r[side]["false"] for r in rows), "proofs": sum(r[side]["proofs"] for r in rows)}
    return out
