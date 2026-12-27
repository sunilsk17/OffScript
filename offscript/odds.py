"""The sums behind repeat, explain and predict. A fault may strike in every take or only in one of three, and we never know which.

So nothing here assumes a rate. Every sum is an average over the rates a fault could have, and the takes decide which ones count.
"""

from functools import lru_cache
from math import comb, exp, log

FAULT = (0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.98)     # how often a fault may strike where it lives
CLEAN = (0.01, 0.03, 0.06, 0.1)                            # how often a good take is marked wrong by mistake
LUCK = (0.02, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)     # the same rate everywhere, so no setting matters
BACK, GONE, LEAST, MOST = 10, 1 / 8, 4, 16     # repeat: stop when it is 10 times likelier to be real, or 8 times likelier not to be
ODD = 20                                       # a place goes against an idea when a rate of its own explains it 20 times better


def seen(bad, n, rate):
    return rate ** bad * (1 - rate) ** (n - bad)


def _mean(values):
    values = list(values)
    return sum(values) / len(values)


@lru_cache(maxsize=4096)
def real(bad, n):
    """How many times likelier these fresh takes are if the fault is real, than if only our checks slipped."""
    return _mean(seen(bad, n, rate) for rate in FAULT) / _mean(seen(bad, n, rate) for rate in CLEAN)


def settled(bad, n, least=LEAST):
    """True: it came back. False: it did not. None: take another clip."""
    if n < least:
        return None
    worth = real(bad, n)
    return True if worth >= BACK and bad >= 2 else False if worth <= GONE or n >= MOST else None


class Idea:
    """One idea about the cause, after some evidence: how well it fits, and what it expects next."""

    def __init__(self, inside, evidence):
        """`inside` says if a place is one where the idea expects the fault. None means the idea is plain luck."""
        self.inside = inside
        self.rows = [(None if inside is None else bool(inside(place)), bad, n) for place, bad, n in evidence]
        # Takes inside all share one rate and takes outside another, so only four totals matter.
        self.score, self.weights = self._fit(self.rows)

    def _fit(self, rows):
        total = lambda side: (sum(b for s, b, _ in rows if s is side), sum(n for s, _, n in rows if s is side))
        if self.inside is None:
            pairs, (bad, n) = [(rate, rate) for rate in LUCK], total(None)
            logs = [bad * log(r) + (n - bad) * log(1 - r) for r, _ in pairs]
        else:
            pairs, (bad, n), (slips, others) = [(r, c) for r in FAULT for c in CLEAN], total(True), total(False)
            logs = [bad * log(r) + (n - bad) * log(1 - r) + slips * log(c) + (others - slips) * log(1 - c) for r, c in pairs]
        top = max(logs)
        raw = [exp(x - top) for x in logs]
        return top + log(sum(raw) / len(raw)), [(w / sum(raw), pair) for w, pair in zip(raw, pairs)]

    def _rates(self, side, weights=None):
        return [(w, c if side is False else r) for w, (r, c) in weights or self.weights]

    def rate(self, side=True):
        """The rate this idea now expects where it says the fault is, or with None the rate of plain luck."""
        return sum(w * r for w, r in self._rates(side))

    def expects(self, place, takes):
        """The chance of 0, 1, 2 ... failures in new takes at one place."""
        rates = self._rates(None if self.inside is None else bool(self.inside(place)))
        return [comb(takes, k) * sum(w * seen(k, takes, r) for w, r in rates) for k in range(takes + 1)]

    def odd(self, least):
        """Which rows go against the idea: those that a rate of their own explains far better than all the other places do."""
        out = []
        for i, (side, bad, n) in enumerate(self.rows):
            if n < least:
                continue
            _, weights = self._fit(self.rows[:i] + self.rows[i + 1:])
            shared = sum(w * seen(bad, n, r) for w, r in self._rates(side, weights))
            if _mean(seen(bad, n, r) for r in LUCK) > ODD * shared:
                out.append(i)
        return out


def weigh(ideas):
    """How much each idea is worth: a list that adds up to 1."""
    top = max(i.score for i in ideas)
    raw = [exp(i.score - top) for i in ideas]
    return [w / sum(raw) for w in raw]


def _entropy(chances):
    return -sum(p * log(p) for p in chances if p > 0)


def gain(ideas, weights, place, takes):
    """How much new takes at this place should tell us about which idea is right (expected information gain)."""
    each = [idea.expects(place, takes) for idea in ideas]
    mixed = [sum(w * row[k] for w, row in zip(weights, each)) for k in range(takes + 1)]
    return _entropy(mixed) - sum(w * _entropy(row) for w, row in zip(weights, each))


def _at_least(k, n, rates):
    return sum(w * comb(n, i) * seen(i, n, r) for w, r in rates for i in range(k, n + 1))


def plan(idea, side, need, sizes, power=0.9):
    """How many takes each new message needs, and how many must fail for "this goes wrong" to count.

    The smallest proof that a true idea would pass nine times in ten. A fault that strikes less often needs more takes.
    """
    best = None
    for n in sizes:
        for least in range(n // 2, 1, -1):
            risky, safe = _at_least(least, n, idea._rates(True)), 1 - _at_least(2, n, idea._rates(False))
            # Both sides have `side` messages, and at least `need` of them all have to be right.
            chance = sum(comb(side, a) * risky ** a * (1 - risky) ** (side - a) * comb(side, b) * safe ** b * (1 - safe) ** (side - b)
                         for a in range(side + 1) for b in range(side + 1) if a + b >= need)
            if best is None or chance > best[2]:
                best = n, least, chance
            if chance >= power:
                return n, least, chance
    return best
