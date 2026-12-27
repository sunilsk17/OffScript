"""One idea, every language. A cheap sweep shows where the costly deep dive should go.

Every idea card (a kind of amount) is said once in every language. The squares that fail are repeated at once, then tried in
related languages. A fault that comes back is explained and proven by the same loop as every other run. The settings it can
blame are properties of the number and the language, so it can say "amounts ending in 90, in Telugu".

A square that passed once is only "passed once", never "safe".
"""

from dataclasses import replace
from itertools import product

from . import messages
from .budget import OutOfBudget
from .checks import even
from .digits import indian
from .explore import FRESH, SAYS, Explorer, OutOfClips, Refused, refusal
from .lines import parse
from .variants import Variant

ENDINGS = {"00": "ending in 00", "90": "ending in 90", "09": "ending in 09 or 19", "0x": "with a zero before the last digit", "plain": "with no special ending"}
SIZES = {"hundreds": "in the hundreds", "thousands": "in the thousands", "tens": "with five digits", "lakh": "in lakhs"}
# For each ending, the last two digits. The first two are explored with, the other four are kept back for the proof.
LAST = {"00": (0, 0, 0, 0, 0, 0), "90": (90, 90, 90, 90, 90, 90), "09": (9, 19, 9, 19, 9, 19), "0x": (5, 7, 2, 4, 6, 8), "plain": (37, 46, 62, 73, 54, 28)}
FRONT = {"hundreds": (5, 7, 2, 4, 6, 8), "thousands": (99, 47, 83, 26, 68, 35), "tens": (190, 312, 458, 527, 643, 871), "lakh": (1250, 2734, 3846, 4561, 5372, 6483)}
EASY = "easy"
CARDS = (   # (id, title, ending, size). The easy one comes first: if it fails, the listener or the sentence is the problem
    (EASY, "An easy round amount", "00", "hundreds"),
    ("ends90", "Ends in 90", "90", "thousands"),
    ("ends09", "Ends in 09 or 19", "09", "thousands"),
    ("zero", "A zero before the last digit", "0x", "thousands"),
    ("round", "Ends in 00", "00", "thousands"),
    ("join", "Just past a hundred", "plain", "hundreds"),
    ("five", "Five digits", "plain", "tens"),
    ("lakh", "Lakhs", "plain", "lakh"),
)
RELATED = (("ta-IN", "te-IN", "kn-IN", "ml-IN"), ("hi-IN", "mr-IN", "gu-IN", "pa-IN", "bn-IN", "od-IN"))
KEPT_FOR_PROOF = 0.2
SAYS.update(ending={key: f"an amount {words}" for key, words in ENDINGS.items()}, size={key: f"an amount {words}" for key, words in SIZES.items()})


def number(ending, size, n):
    """Amount number `n` (0 to 5) with these properties. 0 and 1 are explored with, 2 to 5 are never said until the proof."""
    return FRONT[size][n] * 100 + LAST[ending][n]


class Sweep(Explorer):
    ROWS, COLUMNS = "ending", "size"
    LOOK_FIRST = True
    GOAL, SHORTENS = "sweep", False

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        self.styles, self.feels = [], False
        self.mix([self.language])
        self.failed, self.unsure, self.left_out = set(), set(), set()      # squares, and languages the easy amount broke

    def mix(self, languages):
        """The settings are the two properties of a number, and the language."""
        self.space = {"ending": list(ENDINGS), "size": list(SIZES), "language": list(languages)}
        self.points = [dict(zip(self.space, values)) for values in product(*self.space.values())]
        self.looks = len(CARDS) * len(languages)
        self.groups = {"language": [group for group in ([c for c in family if c in languages] for family in RELATED) if 1 < len(group) < len(languages)]}
        self.mixed = True

    def coverage(self):
        return {}       # the grid of ideas by languages takes the place of the coverage map

    # Saying

    def load(self):
        """Every language uses its own ready-made sentences, the same ones in every run, so squares can be compared."""
        ready, kept_back, endings = messages.ready_made(self.language, self.situation)
        self.bank, self.held, self.endings = list(ready), kept_back, endings
        self.tell("written", messages=self.bank, held=len(self.held))

    def pick(self, point):
        return self.bank[0]

    def amount(self, point, kept_back=None):
        return number(point["ending"], point["size"], self.random.randrange(2) if kept_back is None else 2 + kept_back % 4)

    def _say(self, point, message, number):
        line = parse({"id": "sweep", "language": point["language"], "text": message["text"].replace("{n}", f"₹{indian(number)}"),
                      "expected_facts": [{"key": "amount", "kind": "number", "value": str(number)}]})
        return line, Variant("plain", "plain")

    def brief(self):
        return "We want to find which kinds of money amount it gets wrong, and in which languages."

    def inspect(self, clip, point, message, amount):
        """Tells different mistakes apart by the digits that came out wrong, so two faults are not explained as one."""
        heard = next((f.heard for f in clip.facts if f.key == "amount" and f.status == "changed"), "")
        if heard.isdigit():
            clip.flags = [replace(f, check=f"fact:amount:{wrong_digits(str(amount), heard)}") if f.check == "fact:amount" else f for f in clip.flags]

    # The grid

    def square(self, card, language):
        return {"ending": card[2], "size": card[3], "language": language}

    def grid(self):
        """What each square of ideas by languages shows so far."""
        cells = []
        for card, language in product(CARDS, self.space["language"]):
            point = self.square(card, language)
            clips = [c for p, c in self.clips if p == point]
            bad, key = sum(_wrong(c) for c in clips), (card[0], language)
            state = ("left out" if language in self.left_out else "failed" if key in self.failed else "not sure" if key in self.unsure or bad
                     else "passed once" if len(clips) == 1 else "passed" if clips else "to test")
            cells.append([card[0], language, len(clips), bad, state])
        return {"cards": [{"id": c[0], "title": c[1]} for c in CARDS], "languages": self.space["language"], "cells": cells}

    def show(self):
        self.tell("grid", **self.grid())

    # The sweep

    def spent_enough(self):
        """A fifth of the clips and of the money is kept for proving what was found."""
        return self.made >= (1 - KEPT_FOR_PROOF) * self.max_clips or self.lab.budget.spent >= (1 - KEPT_FOR_PROOF) * self.lab.budget.limit

    def look(self, card, language):
        """One clip for a square. A wrong one is repeated at once. Returns (check, point) if the fault comes back."""
        point = self.square(card, language)
        clips = self.record(point, 1)
        self.looked.add((card[0], language))
        self.case("look", point, clips, why=f"{card[1]}, one clip.", by="code", round=1)
        found = None
        if any(map(_wrong, clips)):
            found = self._repeat(point, clips)
            (self.failed if found else self.unsure).add((card[0], language))
        self.show()
        return found

    def sweep(self):
        """Every idea in every language. Returns the faults that came back, in the order they were met."""
        self.show()
        found = []
        for language in self.space["language"]:
            if self.look(CARDS[0], language):
                self.left_out.add(language)
                self.tell("log", who="code", text=f"Even the easy amount fails in {language}. The listener or the sentence may be the problem, so that language is left out.")
                self.show()
        queue = [(card, language) for card in CARDS[1:] for language in self.space["language"] if language not in self.left_out]
        while queue and not self.spent_enough():
            card, language = queue.pop(0)
            if fault := self.look(card, language):
                found.append(fault)
                related = next((family for family in RELATED if language in family), ())
                queue.sort(key=lambda square: not (square[0] == card and square[1] in related))      # its relatives next
        if queue:
            self.tell("log", who="code", text=f"{len(queue)} squares were not tried, to keep a fifth of the limit for the proof.")
        return found

    def evidence(self, check):
        """A language the easy amount broke says nothing about the others."""
        return [row for row in super().evidence(check) if row[0]["language"] not in self.left_out]

    def run(self):
        try:
            self.prepare()
            if self.notes:
                self.notes.open_run()
                self.tell("stage", stage="recall")
                self.recall()
                self.try_guesses()
            self.tell("stage", stage="notice")
            faults = self.sweep()
            for check, point in faults:
                if len(self.memory) + len(self.unexplained) >= self.finds:
                    return "found enough"
                if self._known(point, check):
                    continue        # an earlier proof already accounts for this square
                self.tell("stage", stage="guess", check=check, point=point)
                idea = self.explain(check, point)
                if idea is None:
                    here = {f: [v] for f, v in point.items()}
                    self.unexplained.append({"check": check, "when": here})
                    self.tell("unexplained", check=check, point=point, everywhere=self.everywhere, ears=False)
                    if self.notes:
                        self.notes.leave_open(self.GOAL, point["language"], check, here)
                    continue
                self._settle(idea, check)
            return "looked everywhere"
        except OutOfClips:
            return "clip limit"
        except OutOfBudget:
            return "spending limit"
        except Refused as stop:
            self.refusal = refusal(stop.problem, self.lab.voices["new"].model)
            return "refused"
        finally:
            self.show()
            if self.notes and self.clips:
                self._close()


def wrong_digits(said, heard):
    """Which places came out wrong, such as "tens" for 4,170 heard as 4,100."""
    if len(said) != len(heard):
        return "length"
    places = ("units", "tens", "hundreds", "thousands", "ten thousands", "lakhs", "ten lakhs")
    return "+".join(places[n] if n < len(places) else "higher" for n, (a, b) in enumerate(zip(said[::-1], heard[::-1])) if a != b)


def _wrong(clip):
    return any(f.check.startswith("fact:amount") for f in clip.flags)
