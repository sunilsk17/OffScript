"""One idea, every language. A square is one idea in one language, and this says which square to look at next.

Every idea and every language gets an early turn, so a run that ends early has still looked widely. When a square fails, the
same idea goes next to the languages related to that one.
"""

from collections import Counter

RELATED = (("ta-IN", "te-IN", "kn-IN", "ml-IN"), ("hi-IN", "mr-IN", "gu-IN", "pa-IN", "bn-IN", "od-IN"))


def relatives(language):
    """The other languages of the same family."""
    return [code for family in RELATED if language in family for code in family if code != language]


def families(languages):
    """The groups of related languages among these, where a group is more than one and less than all."""
    groups = [[code for code in family if code in languages] for family in RELATED]
    return [group for group in groups if 1 < len(group) < len(languages)]


def order(ideas, languages, together=False):
    """Every square once, as [(idea, language)]. With `together`, one language is finished before the next one starts."""
    if together:
        return [(idea, language) for language in languages for idea in ideas]
    left, turns, out = [(number, language) for number in range(len(ideas)) for language in languages], Counter(), []
    while left:
        best = min(left, key=lambda square: turns[square[0]] + turns[square[1]])
        left.remove(best)
        turns.update(best)
        out.append((ideas[best[0]], best[1]))
    return out


def chase(queue, idea, language):
    """Moves the same idea in related languages to the front of the queue."""
    near = relatives(language)
    queue.sort(key=lambda square: not (square[0] is idea and square[1] in near))
