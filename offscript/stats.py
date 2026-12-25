"""Small sums for 'k of n takes'."""

from math import comb, sqrt


def interval(k, n):
    """95% Wilson range for a rate."""
    if not n:
        return 0.0, 1.0
    z, p = 1.96, k / n
    middle, spread = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (middle - spread) / (1 + z * z / n)), min(1.0, (middle + spread) / (1 + z * z / n))


def worse(k, n, control_k, control_n):
    """Chance of a gap this big if the twist did nothing (Fisher's exact test, one-sided)."""
    failures, total = k + control_k, n + control_n
    return sum(comb(n, i) * comb(control_n, failures - i) for i in range(k, min(n, failures) + 1)
               if failures - i <= control_n) / comb(total, failures)


def slips(k, n, rate=0.05):
    """Chance of k or more bad takes if the voice were fine and only our checks slipped this often."""
    return sum(comb(n, i) * rate**i * (1 - rate) ** (n - i) for i in range(k, n + 1))


def lower(a, b):
    """Chance that group a comes out this low, or lower, if both groups were alike (exact rank-sum test)."""
    both = sorted(a + b)
    ranks = {value: 2 * both.index(value) + both.count(value) + 1 for value in both}  # doubled, so ties stay whole
    ways = {(0, 0): 1}
    for value in both:
        for (size, total), count in list(ways.items()):
            if size < len(a):
                step = (size + 1, total + ranks[value])
                ways[step] = ways.get(step, 0) + count
    seen = sum(ranks[value] for value in a)
    return sum(count for (size, total), count in ways.items() if size == len(a) and total <= seen) / comb(len(both), len(a))


def could_miss(n):
    """If n takes were all clean, the failure rate could still be up to this (95%)."""
    return 1 - 0.05 ** (1 / n) if n else 1.0


def hold_up(chances, rate=0.1):
    """Which results survive after allowing for how many we tested (Benjamini-Hochberg)."""
    order = sorted(range(len(chances)), key=lambda i: chances[i])
    last = max((rank for rank, i in enumerate(order, 1) if chances[i] <= rate * rank / len(chances)), default=0)
    return {i for i in order[:last]}


def say(k, n):
    low, high = interval(k, n)
    return f"{k} of {n} takes (range {low:.0%} to {high:.0%})"
