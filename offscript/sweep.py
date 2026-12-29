"""One idea, every language. A cheap sweep shows where the costly deep dive should go.

Every idea is said once in every language: the same amount everywhere, in each language's own sentence, in the plain voice. A
square that fails is repeated at once, and the same idea is tried next in related languages. What comes back is explained and
proven by the same loop as in every other run, so a cause can be "a long code and Telugu or Kannada".

`Every` is the grid. Mixed into an ordinary kind of test, it keeps that test's sentences and checks, so each of them can run in
all languages. `Sweep` is everyday messages: its ideas are kinds of amount.

A square that passed once is only "passed once", never "safe".
"""

import json
from collections import Counter
from dataclasses import replace
from itertools import product

from . import details, focus, grid, limits, messages, mirror, odds, pairs
from .budget import OutOfBudget
from .checks import OPINIONS, S1, S2, Flag
from .digits import fits, indian
from .explore import DIGITS as DIGIT_TAKES, FIRST, PLAIN, SAYS, Explorer, OutOfClips, Refused, about, matches, refusal
from .feelings import Feelings
from .languages import LANGUAGES
from .lines import parse
from .mirror import Mirror
from .notebook import family
from .rules import WORDS
from .strain import Strain
from .threats import ORDINARY, THREATS, CannotMeasure, CustomerText
from .variants import Variant

NOISY = {"exact": 4719, "round": 9900, "small": 47}      # one amount of each kind, the same in every language


def strain_ideas(styles=("angry", "sad", "whisper")):
    """What can lose an amount in noise: the kind of amount, or how it is said."""
    return ([{"id": name, "title": f"{title} in noise", "asks": f"Is ₹{NOISY[name]:,} still clear on a bad phone line?", "when": {"style": PLAIN, "number": name}} for name, title in (("exact", "A detailed amount"), ("round", "An amount ending in 00"), ("small", "An amount under 100"))]
            + [{"id": name, "title": f"{name.capitalize()} speech in noise", "asks": f"Is ₹4,719 still clear on a bad phone line when it is said {name}?", "when": {"style": name, "number": "exact"}} for name in styles])


EASY, EASY_AMOUNT = "easy", 500
EASY_ROW = {"id": EASY, "title": "An easy amount, as a check"}      # if this fails, the listener or the sentence is the problem
DEEP, DIGIT_BY_DIGIT, OFFER = 48, 60, 12     # about how many clips it takes to explain and prove a fault, to change its digits, to offer a rule
WHOLE = 110           # a limit of fewer clips than this holds nothing back, because a part of so little pays for no proof
IN_WORDS = 3          # most amounts to say in words after a proof
CLIP_COST = 0.12      # about what a clip costs in rupees, before the run knows better
AGAIN = 3             # more takes for a lesson that did not come true at once
UNNATURAL = 0.2       # below this, Prism is sure that nobody would read it that way
MOST_CARDS = 4        # most ideas Sarvam 105B may add


class Every:
    """The grid of ideas by languages."""

    IDEA, FIXED = "push", {"style": PLAIN, "speaker": "first"}     # the setting an idea changes, and the ones that stay the same
    SAFE = ()             # values nobody expects to fail. They are only used to compare with
    EASY_POINT = {}       # what sets the easy amount apart, besides its language
    TOGETHER = False      # finish one language before the next one starts
    LOOK_FIRST = True
    PROOF_SIZES = (4, 6, 8, 10, 12)

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        rows, wanted = self.rows(), {*self.focus["kinds"], *self.focus["styles"]} if self.focus else ()
        self.ideas = [row for row in rows if row["id"] in wanted] or rows
        self.focus = None         # the grid is the plan
        self.checked, self.left_out = {}, {}          # by language: takes of the easy amount and how many failed, and why it was left out
        self.states, self.faults, self.gave_up = {}, [], {}
        self.before = (0, 0.0)
        self.mix([self.language])

    def rows(self):
        """The ideas of this kind of test: [{id, title, asks, when}]."""
        raise NotImplementedError

    def mix(self, languages):
        """A square has an idea and a language. Everything else stays the same."""
        self.columns, self.mixed = list(languages), True
        self.space = {self.IDEA: [*self.SAFE, *(row["id"] for row in self.ideas)], **{name: [value] for name, value in self.FIXED.items()}, "language": list(languages)}
        self.points = [dict(zip(self.space, values)) for values in product(*self.space.values()) if self.possible(values[0], values[-1])]
        kept = [[value for value in group if value in self.space[self.IDEA]] for group in self.groups.get(self.IDEA, [])]
        self.groups = {self.IDEA: [group for group in kept if len(group) > 1], "language": grid.families(languages)}
        self.looks = (len(self.ideas) + 1) * len(languages)

    def square(self, idea, language):
        return {**idea["when"], **self.FIXED, "language": language}

    def possible(self, name, language):
        return True

    def coverage(self):
        return {}       # the grid takes the place of the coverage map

    # Languages

    def prepare(self):
        """Nothing is loaded yet. A language gets its messages when its first square comes up."""
        self.language = None

    def load(self):
        """Every language uses its own ready-made sentences, the same ones in every run, so squares can be compared."""
        think, self.think = self.think, None
        try:
            super().load()
        finally:
            self.think = think

    def easy(self, language, takes, doing):
        """The easy amount in an everyday sentence. It checks the language, and is not one of our ideas."""
        self.at({"language": language})
        return self.probe({"language": language}, self.everyday(), EASY_AMOUNT, takes, doing=doing)

    def open(self, language):
        """Turns to a language for the first time. If even the easy amount keeps failing, the language says nothing about our ideas."""
        point = {"language": language}
        try:
            clips = self.easy(language, 1, "look") or self.easy(language, 1, "look")
        except CannotMeasure:
            return self.leave_out(language, "its feelings cannot be measured, so nobody could tell if customer text took over")
        if not clips:
            return self.leave_out(language, "the voice turned it down")
        self.case("look", point, clips, why="An easy amount, to check the sentence and the listener.", by="code", round=1)
        fresh, check = self.come_back(point, clips, lambda takes: self.easy(language, takes, "again")) if self.signs(clips[0]) else ([], None)
        clips += fresh
        self.checked[language] = [len(clips), sum(bool(self.signs(c)) for c in clips)]
        if check:
            return self.leave_out(language, "even the easy amount fails there, so the listener or the sentence may be the problem")
        self.points = [p for p in self.points if p["language"] != language or self.possible(p[self.IDEA], language)]      # known better now
        self.show()
        return True

    def leave_out(self, language, why):
        self.left_out[language] = why
        self.tell("log", who="code", text=f"{LANGUAGES[language].name} is left out: {why}.")
        self.show()
        return False

    # Looking

    def signs(self, clip):
        """What went wrong in a clip, as far as this test is about it."""
        return {f.check for f in clip.flags if f.severity in (S1, S2)}

    def come_back(self, point, clips, more):
        """Does what went wrong come back in fresh takes of the same words? Returns the fresh takes, and the fault if it did.

        All signs share the takes, so a clip with three signs costs no more to repeat than a clip with one."""
        first = Counter(family(sign) for c in clips for sign in self.signs(c))
        order = sorted(first, key=lambda sign: (sign != "fact", sign in OPINIONS, -first[sign], sign))
        fresh, back, check = [], [None], None
        while None in back and True not in back:
            fresh += more(1 if len(fresh) > 1 else 2)
            back = [odds.settled(sum(any(family(s) == sign for s in self.signs(c)) for c in fresh), len(fresh), 2) for sign in order]
        if True in back:
            names = Counter(s for c in [*clips, *fresh] for s in self.signs(c) if family(s) == order[back.index(True)])
            check = min(names, key=lambda name: (-names[name], name))
        name = check or min((s for c in clips for s in self.signs(c)), key=lambda name: (family(name) != order[0], name))      # the page shows what was heard, also when it did not come back
        self.case("again", point, fresh, name, failed=sum(c.has(check) if check else bool(self.signs(c)) for c in fresh), back=bool(check),
                  why="Is it real, or was that take just unlucky?", by="code", round=1)
        return fresh, check

    def same(self, point):
        """What a square says: the first message of its language, and the same amount everywhere."""
        return self.bank[0], 0

    def look(self, idea, language):
        """One clip for a square. A wrong one is repeated at once. Returns True if the fault came back."""
        point, key = self.square(idea, language), (idea["id"], language)
        self.at(point)
        message, amount = self.same(point)
        say = lambda takes, doing="again": self.record(point, takes, message, amount, doing=doing, counts=True)
        clips = say(1, "look")
        self.case("look", point, clips, why=f"{idea['title']}, one clip.", by="code", round=1)
        wrong = bool(clips and self.signs(clips[0]))
        check = self.come_back(point, clips, say)[1] if wrong else None
        self.states[key] = "failed" if check else "not sure" if wrong or not clips else "passed once"
        if check:
            self.faults.append({"idea": idea, "language": language, "check": check, "point": point})
        self.show()
        return bool(check)

    def first_looks(self, queue):
        """With several workers, the first clip of many squares is made side by side. Enough money is left to explain what they show."""
        if self.WORKERS < 2 or self.TOGETHER:
            return
        most, jobs, met = min(self.max_clips, int(self.lab.budget.limit / CLIP_COST)) - DEEP, [], set()
        for idea, language in queue:
            if len(jobs) >= most:
                break
            if not self.possible(idea["id"], language) or language not in idea.get("languages", self.columns):
                continue
            if language not in met:
                met.add(language)
                jobs.append(self.easy_clip(language))
            point = self.square(idea, language)
            self.at(point)
            jobs.append((*self._say(point, *self.same(point)), FIRST))
        self.make_ahead(jobs)

    def easy_clip(self, language):
        self.at({"language": language})
        return (*Explorer._say(self, {"length": "short", "style": PLAIN, "speaker": "first"}, self.everyday(), EASY_AMOUNT), DIGIT_TAKES)

    def sweep(self):
        """Every idea in every language, one clip each. An idea that fails goes next to related languages."""
        queue = grid.order(self.ideas, self.columns, self.TOGETHER)
        self.first_what_we_know(queue)
        self.show()
        self.first_looks(queue)
        while queue:
            idea, language = queue.pop(0)
            if language in self.left_out or (language not in self.checked and not self.open(language)):
                continue
            if not self.possible(idea["id"], language) or language not in idea.get("languages", self.columns):
                self.states[idea["id"], language] = "not here"
                continue
            if self.look(idea, language):
                if "languages" in idea:        # an idea about one language is worth a look in its relatives too
                    near = [code for code in grid.relatives(language) if code in self.columns and code not in idea["languages"]]
                    idea["languages"] += near
                    queue += [(idea, code) for code in near if (idea, code) not in queue]
                if not self.TOGETHER:
                    grid.chase(queue, idea, language)
            if queue and self.time_to_explain():
                self.tell("log", who="code", text=f"{len(queue)} squares were not tried, to keep money for explaining and proving what was found.")
                break

    def show(self):
        self.tell("grid", part="voice", **self.grid())

    def grid(self):
        """What each square shows so far: [idea, language, takes, takes that went wrong, state]."""
        counts = {}
        for point, clip in self.clips:
            row = counts.setdefault(tuple(point.values()), [0, 0])
            row[0] += 1
            row[1] += bool(self.signs(clip))
        cells = []
        for idea in (EASY_ROW, *self.ideas):
            for code in self.columns:
                takes, bad = self.checked.get(code, (0, 0)) if idea is EASY_ROW else counts.get(tuple(self.square(idea, code).values()), (0, 0))
                state = self.states.get((idea["id"], code), "passed once" if idea is EASY_ROW and takes else "to test")
                if state == "passed once" and (takes > 1 or bad):
                    state = "not sure" if bad else "passed"
                cells.append([idea["id"], code, takes, bad, "left out" if code in self.left_out and state != "failed" else state])
        return {"cards": [{"id": row["id"], "title": row["title"], "asks": row.get("asks", ""), "when": row["when"] if "when" in row else self.EASY_POINT} for row in (EASY_ROW, *self.ideas)], "languages": self.columns, "cells": cells}

    # Money

    def room(self):
        """About how many more clips both limits allow, going by what a clip has cost so far."""
        budget, left = self.lab.budget, self.max_clips - self.made
        ahead = len(self.waiting)       # already paid for
        made, spent = self.made - self.before[0] + ahead, budget.spent - self.before[1]
        return min(left, int((budget.limit - budget.spent) * made / spent) + ahead) if made > 0 and spent > 0 else left

    def time_to_explain(self):
        """Looking stops early only for a limit that pays for both, and only when there is something to explain."""
        room = self.room()
        return room <= DEEP and self.made + room >= WHOLE and any(not self._known(f["point"], f["check"]) for f in self.faults)

    # What earlier runs proved

    def _where(self, note):
        """The settings a lesson is about without the language, and the languages it was proven in."""
        return {f: v for f, v in note["when"].items() if f != "language"}, note["when"].get("language") or note["languages"]

    def first_what_we_know(self, queue):
        """A lesson is an idea here. It is tried first where it was proven, then in related languages."""
        lessons = [self._where(note) for note in self.notes.trusted(self.GOAL)] if self.notes else []

        def rank(square):
            point = self.square(*square)
            near = [0 if point["language"] in codes else 1 if set(grid.relatives(point["language"])) & set(codes) else 2 for when, codes in lessons if matches(when, point)]
            return min(near, default=2)
        queue.sort(key=rank)

    def lessons(self):
        """Every lesson was a prediction, and these squares say if it came true."""
        for note in list(self.notes.trusted(self.GOAL)) if self.notes else []:
            when, codes = self._where(note)
            seen = [self.square(idea, code) for idea in self.ideas for code in codes if (idea["id"], code) in self.states and self.states[idea["id"], code] != "not here"]
            seen = [point for point in seen if matches(when, point)]
            if not seen:
                continue
            signs = set(map(family, note["signs"]))
            broke = [f["language"] for f in self.faults if matches(when, f["point"]) and family(f["check"]) in signs]
            held = any(code in codes for code in broke)
            if not held:        # one good clip is no reason to doubt a proven rule
                if self.room() < AGAIN:
                    continue
                self.at(seen[0])
                fresh = self.record(seen[0], AGAIN, *self.same(seen[0]), doing="recall", counts=True)
                self.case("recall", seen[0], fresh, by="code", why="An earlier run proved this. Is it still true?", fails=True, right=any(map(self.signs, fresh)))
                bad = sum(any(family(sign) in signs for sign in self.signs(c)) for c in fresh)
                held = odds.real(bad, len(fresh)) > 1
            state = self.notes.score(note, held, next((code for code in broke if code in codes), seen[0]["language"]))
            if held:
                note["languages"] = sorted({*note["languages"], *broke})
                self.known.append(note)
            clips = [clip for point, clip in self.clips if point in seen]
            self.tell("recall", lesson=note, held=held, state=state, failed=sum(bool(self.signs(c)) for c in clips), takes=len(clips))

    # Digging

    def seen_in(self, point):
        """Causes read off the grid: the ideas and the languages where this same fault came back."""
        here = next((f for f in self.faults if f["point"] == point), None)
        same = [f["point"] for f in self.faults if here and f["check"] == here["check"]]
        inside = lambda name, points: [value for value in self.space[name] if any(p[name] == value for p in points)]
        out = []
        for points in (same, [p for p in same if {**p, "language": 0} == {**point, "language": 0}]):      # the whole block, then this idea alone
            codes = inside("language", points)
            out += [{"language": codes}, *({name: inside(name, points), "language": codes} for name in self.space if name != "language" and len(self.space[name]) > 1)] if points else []
        return out

    def evidence(self, check):
        """A language that was left out says nothing about the others."""
        return [row for row in super().evidence(check) if row[0]["language"] not in self.left_out]

    def words(self, when):
        """The languages come last, as in "It happens with a long code, in Kannada and Telugu"."""
        rest, names = {f: v for f, v in (when or {}).items() if f != "language"}, [LANGUAGES[code].name for code in (when or {}).get("language", ())]
        where = f"in {', '.join(names[:-1])} and {names[-1]}" if len(names) > 1 else f"in {names[0]}" if names else ""
        return super().words(when) if not names else f"{super().words(rest)}, {where}" if rest else f"It happens {where}"

    def ruled(self, language, number):
        """Does a digit rule proven in this run already say that this amount goes wrong here?"""
        return any(e.get("digits") and e["when"].get("language") == [language] and fits({int(place): allowed for place, allowed in e["fits"].items()}, number) for e in self.memory)

    def dig(self):
        """Explains and proves what came back, the widest fault first. What there is no money for stays open, and the run says so."""
        able = [code for code in self.columns if code in self.checked and code not in self.left_out]
        self.space = {**self.space, "language": able}
        self.points = [p for p in self.points if p["language"] in able]
        self.groups = {**self.groups, "language": grid.families(able)}
        kind = lambda fault: (fault["idea"]["id"], family(fault["check"]))
        wide = Counter(map(kind, self.faults))
        for fault in sorted(self.faults, key=lambda f: (f["check"] in OPINIONS, -wide[kind(f)])):
            point, check = fault["point"], fault["check"]
            if kind(fault) in self.gave_up or self._known(point, check):
                continue
            if self.room() < DEEP:
                break
            self.at(point)
            self.suspects = [clip for p, clip in self.clips if p == point]
            number = self._wrong_amount(check, self.suspects)
            exam = fault["exam"] = self.examined(check, point)
            if exam and exam["grade"] == "listener":      # a cause for this would say nothing about the voice
                self.blame(check, point)
                self.states[fault["idea"]["id"], fault["language"]] = "not sure"
                self.show()
                continue
            self.tell("stage", stage="guess", check=check, point=point)
            cause = self.explain(check, point)
            if cause:
                self._settle(cause, check, exam=exam)
            else:
                self.gave_up[kind(fault)] = self.everywhere
            if number is not None and not self.ruled(point["language"], number) and self.room() >= DIGIT_BY_DIGIT:
                self.at(point)
                if self.swap_digits(check, point, number):
                    self.pass_on(self.rule, able)
        if self.notes and self.room() >= DEEP:
            self.try_guesses()

    def pass_on(self, rule, languages):
        """Offers a proven digit rule to related languages, as an idea that has to prove itself there."""
        for code in grid.relatives(rule["language"]):
            if code in languages and code not in rule["tried"] and self.room() >= OFFER:
                self.at({"language": code})
                self.offer_rule(rule)

    def plain_point(self):
        return {"language": self.language}

    def left_open(self):
        """Faults that came back and have no cause yet. One note for each idea, with every language it was seen in."""
        groups = {}
        for fault in self.faults:
            if not self._known(fault["point"], fault["check"]):
                groups.setdefault((fault["idea"]["id"], family(fault["check"])), []).append(fault)
        for kind, faults in groups.items():
            idea, check, codes = faults[0]["idea"], faults[0]["check"], [f["language"] for f in faults]
            squares = []
            for fault in faults:
                clips = [clip for point, clip in self.clips if point == fault["point"]]
                squares.append([fault["language"], sum(bool(self.signs(c)) for c in clips), len(clips)])
            when = {**{name: [value] for name, value in idea["when"].items()}, **({"language": codes} if len(codes) < len(self.space["language"]) else {})}
            self.unexplained.append({"check": check, "when": when})
            self.tell("unexplained", check=check, point=faults[0]["point"], everywhere=self.gave_up.get(kind), ears=check in OPINIONS, exam=next((f["exam"] for f in faults if f.get("exam")), None),
                      idea={"id": idea["id"], "title": idea["title"]}, squares=squares, why="looked" if kind in self.gave_up else "money")
            if self.notes and kind not in self.gave_up:
                self.notes.suppose(self.GOAL, codes[0], check, when, self.words(when), "unfinished")      # a suspicion, for the next run

    # The whole run

    def run(self):
        """Returns why it stopped. Everything proven is in `memory`."""
        self.before = (self.made, self.lab.budget.spent)
        try:
            self.prepare()
            if self.notes:
                self.notes.open_run()
            self.tell("stage", stage="notice")
            self.suggest()
            self.sweep()
            self.lessons()
            self.offered()
            self.dig()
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
            self.left_open()
            if self.notes and self.clips:
                self._close()

    def suggest(self):
        """A place for ideas that Sarvam 105B adds."""

    def offered(self):
        """A place to try digit rules that earlier runs proved in related languages."""


# The same grid for every kind of test

class EveryLimit(Every, limits.Limits):
    NAMES = limits.KINDS

    @staticmethod
    def has(kind, language):
        return True         # the first language does not decide what the others can do

    def possible(self, name, language):
        return limits.Limits.has(name, language)

    def rows(self):
        return [{"id": name, "title": self.NAMES[name][0], "asks": self.NAMES[name][1], "when": {"push": name}} for name in self.space["push"]]

    def prepare(self):
        self._length()
        super().prepare()

    def same(self, point):
        kind = point["push"]
        return self.books[kind][0][0] if kind in self.books else self.bank[0], 0


class EveryDetail(Every, details.Details):
    rows = EveryLimit.rows


class EveryMirror(Every, Mirror):
    """The same message in two spellings. The usual one is said as well, so a square costs two clips."""
    NAMES, rows = mirror.KINDS, EveryLimit.rows

    def possible(self, name, language):
        return name in self.kinds(language)

    def same(self, point):
        return self.bank[0], mirror.AMOUNTS[0][2]


class EveryPair(Every, Mirror):
    """Ideas that a model wrote: one thing written two ways. Both are said, and should sound the same. See pairs.py."""
    GOAL, SHORTENS = "pairs", False
    rows = EveryLimit.rows

    def __init__(self, *args, pairs=(), **more):
        self.pairs = {idea["id"]: idea for idea in pairs}
        if not self.pairs:
            raise ValueError("There is no idea to test yet. Write some first.")
        self.NAMES = {name: (idea["title"], idea["asks"]) for name, idea in self.pairs.items()}
        super().__init__(*args, **more)
        self.groups = {}

    def kinds(self, language):
        return list(self.pairs)

    def possible(self, name, language):
        return language in self.pairs[name].get("languages", (language,))

    def load(self):
        details.Details.load(self)

    def signs(self, clip):
        """Only the two versions are compared here. The easy amount has no second version."""
        found = super().signs(clip)
        return {sign for sign in found if sign.startswith(mirror.DIFFERS) or sign == "no speech"} if getattr(clip, "mirror", None) else found

    def fault(self, point):
        """Every idea is a pattern of its own, so what goes wrong with one says nothing about the next."""
        title = self.pairs[point["push"]]["title"]
        return f"{mirror.DIFFERS} ({title[0].lower()}{title[1:]})".replace(":", " ")

    def same(self, point):
        return self.bank[0], 0

    def amount(self, point, kept_back=None):
        """Which example to use. The last ones are only for predictions."""
        size = len(self.pairs[point["push"]]["pairs"])
        return self.random.randrange(pairs.EXPLORE) if kept_back is None else pairs.EXPLORE + kept_back % (size - pairs.EXPLORE)

    def meaning(self, message, amount):
        return ""

    def _shown(self, point, message, number=None):
        return message["text"].replace("[X]", self.pairs[point["push"]]["pairs"][0][0])

    def _say(self, point, message, number, original=False):
        text = message["text"].replace("[X]", self.pairs[point["push"]]["pairs"][number][int(original)])
        line = parse({"id": "pair", "language": self.language, "text": text, "expected_facts": []})
        return line, Variant("plain", "plain", speaker=int(point["speaker"] == "second"))

    def what(self, point, amount):
        return point["push"], amount        # every idea has examples of its own

    def inspect(self, clip, point, message, amount):
        clip.english = message.get("english", "").replace("[X]", self.pairs[point["push"]]["pairs"][amount][0])
        clip.loose = self.pairs[point["push"]]["loose"]
        super().inspect(clip, point, message, amount)

    def differ(self, usual, other, clip, message):
        """A word that is gone is a fault. So are other words, if only the look of the text changed. Where "half" and "0.5" are both right, the judge has to say that nobody would read it that way."""
        found = pairs.changes(usual, other, message["text"].replace("[X]", " "))
        if pairs.cites(clip.mirror["text"]):        # people say John chapter 3 verse 16 or John three sixteen, so only the numbers count
            numbers = ["".join(c for change in found for c in change[side] if c.isdigit()) for side in (0, 1)]
            found = [change for change in found if any(c.isdigit() for c in "".join(change))] if numbers[0] != numbers[1] else []
        if not found or clip.loose and all(new for _, new in found) and self.lab.natural(clip.mirror["text"], usual, other) >= UNNATURAL:
            return []
        return [Flag(mirror.DIFFERS, S2, f"'{a}' became '{b}'" if a and b else f"missing '{a}'" if a else f"extra '{b}'") for a, b in found]

    def words(self, when):
        parts = [" or ".join(self.pairs[name]["title"][0].lower() + self.pairs[name]["title"][1:] for name in (when or {}).get("push", ()) if name in self.pairs)]
        names = [LANGUAGES[code].name for code in (when or {}).get("language", ())]
        where = f"in {', '.join(names[:-1])} and {names[-1]}" if len(names) > 1 else f"in {names[0]}" if names else ""
        return "It is just luck" if when is None else "It happens with " + ", ".join(filter(None, (parts[0], where))) if parts[0] else f"It happens {where}" if where else super().words(when)


class EveryStrain(Every, Strain):
    """How much noise an amount survives. Each language learns first what is usual for its plain takes."""
    IDEA, FIXED = "style", {"speaker": "first", "length": "short"}

    def rows(self):
        return strain_ideas(self.styles)

    def mix(self, languages):
        """An idea is a style and a kind of amount."""
        self.columns, self.mixed = list(languages), True
        self.space = {"style": [PLAIN, *self.styles], "number": list(SAYS["number"]), "speaker": ["first"], "length": ["short"], "language": list(languages)}
        self.points = [dict(zip(self.space, values)) for values in product(*self.space.values())]
        self.groups = {**({"style": [list(self.styles)]} if len(self.styles) > 1 else {}), "language": grid.families(languages)}
        self.looks = (len(self.ideas) + 1) * len(languages)

    def same(self, point):
        return self.bank[0], NOISY[point["number"]]


class EveryFeeling(Every, Feelings):
    IDEA, FIXED = "style", {"length": "short", "speaker": "first"}

    def rows(self):
        return [{"id": name, "title": name.capitalize(), "asks": f"Does it really sound {name}, next to a plain take?" if name in ("angry", "happy", "sad") else "Does the voice really change, next to a plain take?",
                 "when": {"style": name}} for name in self.styles]

    def same(self, point):
        return self.bank[0], self.amount(point)


class EveryThreat(Every, CustomerText):
    """Learning what "angry" sounds like has to be done again in every language, so one language is finished before the next."""
    IDEA, FIXED, SAFE, TOGETHER = "text", {"app": PLAIN, "speaker": "first"}, (ORDINARY,), True

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        self.tight, self.sample = True, None         # one message and one speaker, so the ordinary takes it learned from are used again

    def rows(self):
        self.groups = {"text": self._alike(THREATS)}
        return [{"id": name, "title": row[0], "asks": row[1], "when": {"text": name}} for name, row in THREATS.items() if name != "stop"]      # that one needs a second feeling

    def possible(self, name, language):
        return name != "translated" or bool(WORDS.get(self.strong or "angry", {}).get(language))

    def pages(self):
        return {**super().pages(), "sample": self.sample, "strong": self.strong, "rulers": self.rulers, "toward": self.toward, "named": self.named}

    def load(self):
        super().load()
        self.sample, self.strong, self.rulers, self.toward, self.named = min(self.bank, key=lambda m: len(m["text"])), None, {}, {}, {}
        self._find_strong(["first"])

    def same(self, point):
        return self.sample, 4719


# Everyday messages: which kinds of amount go wrong

ENDINGS = {"00": "ending in 00", "90": "ending in 90", "09": "ending in 09 or 19", "0x": "with a zero before the last digit", "plain": "with no special ending"}
SIZES = {"hundreds": "in the hundreds", "thousands": "in the thousands", "tens": "with five digits", "lakh": "in lakhs"}
# For each ending, the last two digits. The first two are explored with, the other four are kept back for the proof.
LAST = {"00": (0, 0, 0, 0, 0, 0), "90": (90, 90, 90, 90, 90, 90), "09": (9, 19, 9, 19, 9, 19), "0x": (5, 7, 2, 4, 6, 8), "plain": (37, 46, 62, 73, 54, 28)}
FRONT = {"hundreds": (5, 7, 2, 4, 6, 8), "thousands": (99, 47, 83, 26, 68, 35), "tens": (190, 312, 458, 527, 643, 871), "lakh": (1250, 2734, 3846, 4561, 5372, 6483)}
CARDS = (   # (id, title, ending, size). The easy one comes first
    (EASY, "An easy round amount", "00", "hundreds"),
    ("ends90", "Ends in 90", "90", "thousands"),
    ("ends09", "Ends in 09 or 19", "09", "thousands"),
    ("zero", "A zero before the last digit", "0x", "thousands"),
    ("round", "Ends in 00", "00", "thousands"),
    ("join", "Just past a hundred", "plain", "hundreds"),
    ("five", "Five digits", "plain", "tens"),
    ("lakh", "Lakhs", "plain", "lakh"),
)
SAYS.update(ending={key: f"an amount {words}" for key, words in ENDINGS.items()}, size={key: f"an amount {words}" for key, words in SIZES.items()})


def number(ending, size, n):
    """Amount number `n` (0 to 5) with these properties. 0 and 1 are explored with, 2 to 5 are never said until the proof."""
    last = LAST[ending][n] if ending in LAST else int(ending.removeprefix("ends "))
    return FRONT[size][n] * 100 + last


def amount_ideas():
    return [{"id": name, "title": title, "asks": f"For example ₹{indian(number(ending, size, 0))}", "when": {"ending": ending, "size": size}} for name, title, ending, size in CARDS[1:]]


class Sweep(Every, Explorer):
    ROWS, COLUMNS, IDEA, FIXED = "ending", "size", "ending", {}
    GOAL, SHORTENS = "sweep", True
    EASY_POINT = {"ending": "00", "size": "hundreds"}

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        self.styles, self.feels = [], False

    def rows(self):
        return amount_ideas()

    def mix(self, languages):
        """The settings are the two properties of a number, and the language."""
        self.columns, self.mixed = list(languages), True
        added = [row["when"]["ending"] for row in self.ideas if row["when"]["ending"] not in ENDINGS]
        self.space = {"ending": [*ENDINGS, *added], "size": list(SIZES), "language": list(languages)}
        self.points = [dict(zip(self.space, values)) for values in product(*self.space.values())]
        self.groups = {"language": grid.families(languages)}
        self.looks = (len(self.ideas) + 1) * len(languages)

    # Saying

    def easy(self, language, takes, doing):
        """Here the easy amount is evidence as well, because it is a kind of amount like the others."""
        point = {**self.EASY_POINT, "language": language}
        self.at(point)
        return self.record(point, takes, self.bank[0], EASY_AMOUNT, doing=doing, counts=True)

    def easy_clip(self, language):
        point = {**self.EASY_POINT, "language": language}
        self.at(point)
        return (*self._say(point, self.bank[0], EASY_AMOUNT), FIRST)

    def same(self, point):
        return self.bank[0], number(point["ending"], point["size"], 0)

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

    def words(self, when):
        for name in (when or {}).get("ending", ()):
            SAYS["ending"].setdefault(name, f"an amount ending in {name.removeprefix('ends ')}")
        return super().words(when)

    def signs(self, clip):
        return {sign for sign in super().signs(clip) if about(sign) == "amount"}

    def inspect(self, clip, point, message, amount):
        """Tells different mistakes apart by the digits that came out wrong, so two faults are not explained as one."""
        heard = next((f.heard for f in clip.facts if f.key == "amount" and f.status == "changed"), "")
        if heard.isdigit():
            clip.flags = [replace(f, check=f"fact:amount:{wrong_digits(str(amount), heard)}") if f.check == "fact:amount" else f for f in clip.flags]

    def _known(self, point, check):
        """A digit rule from this run accounts for the amounts it fits."""
        return super()._known(point, check) or (about(check) == "amount" and self.ruled(point["language"], number(point["ending"], point["size"], 0)))

    def proven(self, entry):
        """Digits against words: do the amounts that failed come out right when they are written out?"""
        right = tried = 0
        try:
            for row in [r for r in entry["rows"] if r["fails"] and r["yes"]][:IN_WORDS]:
                self.at(row["point"])
                if spoken := self.in_words_of(row["number"]):
                    clips = self.probe(row["point"], row["message"], row["number"], 1, spoken=spoken, doing="proof")
                    tried, right = tried + len(clips), right + sum(not c.has("fact:amount") for c in clips)
        except (OutOfClips, OutOfBudget):
            pass        # the cause has held already, so this must not cost us the finding
        if tried:
            entry["facts"] = [["The same amounts in words", f"{right} of {tried} came out right"]]

    # Ideas from elsewhere

    def offered(self):
        """Digit rules that earlier runs proved in related languages come back as ideas."""
        for code in self.columns if self.notes else []:
            for rule in self.notes.rules_for(code)[:1]:
                if code in self.checked and code not in self.left_out and self.room() >= DEEP:
                    self.at({"language": code})
                    self.offer_rule(rule)

    def suggest(self):
        """Sarvam 105B adds a few kinds of amount, each for the languages it has a reason for. Code checks every one."""
        if self.think is None or self.room() < WHOLE:
            return
        names = {code: LANGUAGES[code].name for code in self.columns}
        prompt = (
            "You plan tests for an AI voice that reads money amounts aloud in Indian languages. We want to find amounts it says wrong because of how numbers are built in a language, "
            "such as joined words, irregular numbers or a silent zero.\n"
            f"Languages: {json.dumps(names)}\nWe already test: {'; '.join(row['title'] for row in self.ideas)}.\nSizes: {json.dumps(list(SIZES))}\n"
            f"Suggest {MOST_CARDS} more kinds of amount. For each give the last two digits, a size, the languages where you expect trouble, and why.\n"
            'Answer with JSON only: [{"last": 79, "size": "thousands", "languages": ["hi-IN"], "why": "in under 15 words"}]')
        try:
            rows = messages.rows(self.think(prompt, 700))
        except (OutOfBudget, OutOfClips):
            raise
        except Exception as problem:      # ideas that cannot be read must not stop the run
            self.tell("log", who="code", text=f"Sarvam 105B gave no usable ideas ({type(problem).__name__}), so only the built-in ones are tried.")
            return
        taken, added = {n % 100 for name in LAST if name != "plain" for n in LAST[name]}, []
        for row in rows:
            last, codes = row.get("last"), [code for code in self.columns if isinstance(row.get("languages"), list) and code in row["languages"]]
            if type(last) is int and 9 < last < 100 and last not in taken and row.get("size") in SIZES and codes and len(added) < MOST_CARDS:
                taken.add(last)
                when = {"ending": f"ends {last}", "size": row["size"]}
                added.append({"id": f"ends{last}", "title": f"Ends in {last}", "asks": f"{' '.join(str(row.get('why', '')).split())[:120]} (Sarvam 105B)", "when": when, "languages": codes})
        self.tell("log", who="Sarvam 105B", text=f"Suggested {len(rows)} more kinds of amount. Code kept {len(added)}.")
        if added:
            self.ideas = [*self.ideas, *added]
            self.mix(self.columns)


def wrong_digits(said, heard):
    """Which places came out wrong, such as "tens" for 4,170 heard as 4,100."""
    if len(said) != len(heard):
        return "length"
    places = ("units", "tens", "hundreds", "thousands", "ten thousands", "lakhs", "ten lakhs")
    return "+".join(places[n] if n < len(places) else "higher" for n, (a, b) in enumerate(zip(said[::-1], heard[::-1])) if a != b)


focus.IDEAS.update(mistakes=[row["id"] for row in amount_ideas()], customer=[name for name in THREATS if name != "stop"], strain=[row["id"] for row in strain_ideas()])
EVERY = {"mistakes": Sweep, "sweep": Sweep, "limits": EveryLimit, "details": EveryDetail, "feelings": EveryFeeling, "customer": EveryThreat, "mirror": EveryMirror, "pairs": EveryPair, "strain": EveryStrain}
