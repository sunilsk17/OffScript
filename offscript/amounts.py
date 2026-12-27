"""Which amounts does a voice get wrong? Finds the rule by swapping one digit at a time.

    say the amount again -> swap each digit -> write the rule and its rivals -> try amounts where they disagree
        -> say failing amounts once more -> seal eight new amounts -> claim the rule, or say why not

Like a mechanic who changes one part at a time until the noise stops. It only works for a fault that is always there, so it
stops as soon as the same amount is said right once and wrong once. A rule is only claimed after it was right about amounts
nobody had tried, with digits nobody had tried.
"""

import random
from dataclasses import dataclass, field

PLACES = ("ones", "tens", "hundreds", "thousands", "ten thousands", "lakhs")
BIGGEST = 199_999
SEALED, TAKES, NEED = 4, 2, 7       # new amounts on each side, takes of each, and how many of the eight must come out as the rule says
STEADY, AGAIN = 3, 4                # more takes of the first amount, and failing amounts to say once more before sealing
SLIPS = 1                           # odd takes that may be the listener's mistake
SURE = 5                            # takes in a row that make up for one
MOST = 90                           # clips


def write(number):
    """The Indian way: 1,50,000."""
    text = str(number)
    if len(text) <= 3:
        return text
    head, tail = text[:-3], text[-3:]
    parts = []
    while head:
        parts.insert(0, head[-2:])
        head = head[:-2]
    return ",".join([*parts, tail])


def digit(number, place):
    """The digit at a place, or None when the number is too short to have one."""
    return number // 10**place % 10 if number >= 10**place else None


def labels(number):
    """Everything about an amount that a voice might trip over."""
    text, end = str(number), number % 100
    return {
        **{name: digit(number, place) for place, name in enumerate(PLACES)},
        "length": len(text),
        "round tens": end >= 10 and end % 10 == 0,      # 10, 20 ... 90
        "round hundreds": number >= 100 and end == 0,
        "teens": 11 <= end <= 19,
        "zero inside": "0" in text.rstrip("0"),
        "lakhs or more": number >= 100_000,
        "commas": write(number).count(","),
    }


# ---- Parts of a rule

@dataclass(frozen=True)
class At:
    """One of these digits stands at this place."""
    place: int
    digits: frozenset

    def fits(self, number):
        return digit(number, self.place) in self.digits

    def says(self):
        name, own = PLACES[self.place], sorted(self.digits)
        if len(own) == 9 and 0 not in self.digits:
            return f"there is a {name} digit and it is not 0"
        if len(own) == 9:
            return f"the {name} digit is not {next(d for d in range(10) if d not in self.digits)}"
        return f"the {name} digit is {listed(own)}"


@dataclass(frozen=True)
class Long:
    """At least this many digits, and at most that many."""
    least: int
    most: int = 99

    def fits(self, number):
        return self.least <= len(str(number)) <= self.most

    def says(self):
        return f"it has {self.least} digits" + ("" if self.most == self.least else " or more")


@dataclass(frozen=True)
class Inner:
    """A zero with another digit somewhere after it."""

    def fits(self, number):
        return "0" in str(number).rstrip("0")

    def says(self):
        return "there is a 0 inside it"


@dataclass(frozen=True)
class Anywhere:
    digit: int

    def fits(self, number):
        return str(self.digit) in str(number)

    def says(self):
        return f"there is a {self.digit} anywhere in it"


def listed(items):
    items = [str(i) for i in items]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " or " + items[-1]


@dataclass(frozen=True)
class Rule:
    parts: frozenset

    def fits(self, number):
        return all(part.fits(number) for part in self.parts)

    def says(self):
        order = sorted(self.parts, key=lambda part: (not isinstance(part, At), getattr(part, "place", 0)))
        return "The amount goes wrong when " + " and ".join(part.says() for part in order) if order else "Every amount goes wrong"


@dataclass
class Found:
    """What came out. `rule` is None when nothing may be claimed, and `why` says so in plain words."""
    rule: object = None
    why: str = ""
    clips: int = 0
    heard: dict = field(default_factory=dict)       # amount: takes, True when it was wrong
    sealed: dict = field(default_factory=dict)      # amount: should it go wrong?
    right: int = 0
    rivals: list = field(default_factory=list)      # rules that were ruled out by a test


class Stop(Exception):
    pass


class Digger:
    """`say(number)` speaks an amount once, and answers True if it came out wrong, False if right, None if nobody can tell."""

    def __init__(self, say, seed=0, most=MOST, tell=lambda text: None):
        self.say, self.random, self.most, self.tell = say, random.Random(seed), most, tell
        self.heard, self.clips, self.slips = {}, 0, 0

    # ---- Listening

    def take(self, number):
        for _ in range(3):
            if self.clips >= self.most:
                raise Stop(f"It reached its limit of {self.most} clips before the rule was clear.")
            self.clips += 1
            wrong = self.say(number)
            if wrong is not None:
                self.heard.setdefault(number, []).append(bool(wrong))
                return bool(wrong)
        raise Stop(f"Nobody could tell if ₹{write(number)} was right, three times in a row.")

    def wrong(self, number):
        """What we believe about an amount: what most of its takes say."""
        takes = self.heard.get(number) or [self.take(number)]
        return sum(takes) * 2 > len(takes)

    def steady(self, number, more, wanted=True):
        """The same amount, the same result. A listener slips now and then, so once in a hunt an odd take is checked with five more."""
        for _ in range(more):
            if self.take(number) == wanted:
                continue
            self.slips += 1
            if self.slips > SLIPS or any(self.take(number) != wanted for _ in range(SURE)):
                raise Stop(f"₹{write(number)} did not come out the same every time. A fault that comes and goes needs many more takes, so no rule is claimed.")

    # ---- Swapping

    def swapped(self, number, place, to):
        return number + (to - number // 10**place % 10) * 10**place

    def _digits_that_fail(self, start, place, all_of_them=False):
        """Swaps one digit. Zero and two others first, and the rest only if one of those made a difference."""
        own, top = digit(start, place), len(str(start)) - 1
        others = [d for d in range(10) if d != own and not (d == 0 and place == top == 0)]
        first = [0] * (0 in others) + self.random.sample([d for d in others if d], 2)
        rows = {own: True, **{d: self.wrong(self.swapped(start, place, d)) for d in first}}
        if all(rows.values()) and not all_of_them:
            return None             # this digit does not matter
        if not all_of_them and all(wrong for d, wrong in rows.items() if d) and own:
            return frozenset(range(1, 10))      # only the zero is different, as far as we have seen
        rows |= {d: self.wrong(self.swapped(start, place, d)) for d in others if d not in rows}
        return frozenset(d for d, wrong in rows.items() if wrong)

    def swap(self, start, closely=()):
        """Every place whose digit matters, with the digits that fail there."""
        size = len(str(start))
        found = {}
        for place in sorted(range(size), key=lambda p: (p != 1, p)):       # the tens first
            digits = self._digits_that_fail(start, place, place in closely)
            if digits is not None and len(digits) < 10:
                found[place] = digits
        return found

    # ---- Rules

    def rules(self, start, found):
        """The plain reading of the swaps, and other rules that would have given the same swaps."""
        size, choices = len(str(start)), []
        for place, digits in found.items():
            options = [At(place, digits)]
            if digits == frozenset(range(1, 10)):
                options += [Long(place + 1)]
                if place == size - 1:
                    options += [Long(size, size)]
            if digits == {0}:
                options += [Inner()]
            if len(digits) == 1 and digits != {0}:
                options += [Anywhere(*digits)]
            choices.append(options)
        made = [frozenset()]
        for options in choices:
            made = [parts | {option} for parts in made for option in options]
        text = str(start)       # what one swap cannot show: the length, and a digit that is there twice
        hidden = [Long(least) for least in range(2, size + 1)] + [Long(size, size)] + [Anywhere(int(d)) for d in sorted(set(text)) if d != "0" and text.count(d) > 1]
        hidden += [Inner()] * (text.rstrip("0").count("0") > 1)
        made += [parts | {part} for parts in made for part in hidden if part not in parts]
        return [Rule(parts) for parts in dict.fromkeys(made)]

    def misses(self, rule):
        return [number for number in self.heard if rule.fits(number) != self.wrong(number)]

    def some(self, count=300):
        """Amounts of every length, and amounts one swap away from what was heard."""
        near = [self.swapped(n, p, self.random.randrange(10)) for n in list(self.heard) for p in range(len(str(n)))]
        longer = [int(f"{self.random.choice([1, 1, 2, 5])}{self.random.choice(['', '0', '7'])}{n}") for n in self.heard]
        shorter = [int(str(n)[cut:]) for n in self.heard for cut in range(1, len(str(n)))]
        mixed = [self.random.randrange(10**k, min(10 ** (k + 1), BIGGEST + 1)) for k in range(6) for _ in range(count // 6)]
        return [n for n in dict.fromkeys(near + longer + shorter + mixed) if 0 < n <= BIGGEST and n not in self.heard]

    def settle(self, rules):
        """Says amounts that the rules disagree about, until one is left."""
        out = []
        while True:
            left = [rule for rule in rules if not self.misses(rule)]
            out += [rule for rule in rules if rule not in left]
            rules = left
            if len(rules) < 2:
                break
            sides = {n: sum(rule.fits(n) for rule in rules) for n in self.some()}
            best = max(sides, key=lambda n: min(sides[n], len(rules) - sides[n]), default=None)
            if best is None or not 0 < sides[best] < len(rules):
                break               # they say the same about every amount we can think of
            self.take(best)
        return rules, out

    # ---- The sealed test

    def seal(self, rule):
        """New amounts, half that should fail and half that should not, with digits at places that nobody tried."""
        tried = {(place, digit(n, place)) for n in self.heard for place in range(6)}
        fresh = lambda n: sum((place, digit(n, place)) not in tried for place in range(len(str(n))))
        matter = [part.place for part in rule.parts if isinstance(part, At)]
        bad, good = [], []
        for _ in range(4000):
            size = self.random.randrange(2, 7)
            n = self.random.randrange(10 ** (size - 1), min(10**size, BIGGEST + 1))
            for part in rule.parts:         # half the time, build one that should fail, so that rare rules get their four
                if isinstance(part, At) and self.random.random() < 0.8 and n >= 10**part.place:
                    n = self.swapped(n, part.place, self.random.choice(sorted(part.digits)))
            if n and n not in self.heard and n <= BIGGEST:
                (bad if rule.fits(n) else good).append(n)
        chosen = {}
        for side, group in ((True, list(dict.fromkeys(bad))), (False, list(dict.fromkeys(good)))):
            picks, seen = [], set()
            for _ in range(SEALED):
                near = lambda n: sum(not part.fits(n) for part in rule.parts) == 1      # only just outside the rule: the hard ones
                pool = [n for n in group if n not in picks]
                if not pool:
                    return {}
                best = max(pool, key=lambda n: (len({(p, digit(n, p)) for p in matter} - seen), 0 if side else near(n), fresh(n)))
                picks.append(best)
                seen |= {(p, digit(best, p)) for p in matter}
            chosen |= dict.fromkeys(picks, side)
        return chosen

    def prove(self, rule):
        """Returns how many of the sealed amounts came out as promised, and which did not."""
        sealed = self.seal(rule)
        if not sealed:
            raise Stop("Every amount we tried came out wrong, so this is not about the digits." if not rule.parts else "There are not enough other amounts to test this rule on.")
        self.tell("Sealed: " + ", ".join(f"₹{write(n)} {'wrong' if bad else 'right'}" for n, bad in sealed.items()))
        order, failed = list(sealed), []
        self.random.shuffle(order)
        for n in order:
            first = self.take(n)
            self.steady(n, TAKES - 1, first)
            if first != sealed[n]:
                failed.append(n)
        return sealed, failed

    # ---- All of it

    def dig(self, start):
        """Starts from one amount that came out wrong."""
        found = Found(heard=self.heard)
        try:
            self.steady(start, STEADY)
            closely = ()
            for attempt in range(2):        # a second try gets fresh sealed amounts, never the old ones
                places = self.swap(start, closely)
                rules = self.rules(start, places)
                rules, out = self.settle(rules)
                found.rivals += [rule.says() for rule in out]
                if not rules:
                    self.recheck(self.rules(start, places))
                    rules, out = self.settle(self.rules(start, places))
                if not rules:
                    raise Stop("No simple rule about the digits fits everything that was heard.")
                rule = min(rules, key=lambda rule: len(rule.parts))
                failing = [n for n, takes in self.heard.items() if all(takes) and n != start]
                for n in self.random.sample(failing, min(AGAIN, len(failing))):
                    self.steady(n, 1)
                sealed, failed = self.prove(rule)
                found.sealed, found.right = sealed, len(sealed) - len(failed)
                if found.right >= NEED:
                    found.rule, found.why = rule, f"{found.right} of {len(sealed)} sealed amounts came out as the rule said."
                    break
                found.why = f"Only {found.right} of {len(sealed)} sealed amounts came out as the rule said, so it is not claimed."
                closely = tuple(places)     # look at every digit of the places that matter
        except Stop as reason:
            found.why = str(reason)
        found.clips = self.clips
        return found

    def recheck(self, rules):
        """One misheard clip can rule out the truth. Says the amounts that the closest rule cannot explain twice more."""
        closest = min(rules, key=lambda rule: len(self.misses(rule)))
        odd = self.misses(closest)
        if len(odd) <= 3:
            for n in odd:
                self.take(n), self.take(n)
