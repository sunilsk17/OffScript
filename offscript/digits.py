"""Finds the rule about digits behind a wrong amount, the way a mechanic swaps one part at a time.

    say it again -> swap each digit -> write the rule -> seal 8 new amounts -> test them -> try fixes

The rule is "this digit is one of these" for some places, all of them together. A fault of any other shape fails the
sealed test, so nothing is claimed about it. A fault that comes and goes gets no claim either.
"""

import random
import secrets
import time

from . import rules

PLACES = (1, 10, 100, 1000, 10000, 100000)
NAMES = {1: "last", 10: "tens", 100: "hundreds", 1000: "thousands", 10000: "ten thousands", 100000: "lakhs"}
SIDE = 4             # sealed amounts on each side, and all eight must be right
EASY = 100           # an amount every voice gets right, said in the same sentence
SUSPECTS = {}        # {language: [amounts worth trying first]}. A private pack fills this
CAUSES = {}          # {language: a sentence on the likely cause}. A private pack fills this


def indian(number):
    """150000 is written 1,50,000 here."""
    text = str(number)
    head, tail = text[:-3], text[-3:]
    groups = []
    while head:
        head, group = head[:-2], head[-2:]
        groups.insert(0, group)
    return ",".join([*groups, tail])


def digit(number, place):
    return number // place % 10


def labels(number):
    """What can be said about an amount without saying which amount it is."""
    places = [p for p in PLACES if p <= number]
    return {**{NAMES[p]: digit(number, p) for p in places}, "length": len(places), "round tens": number % 10 == 0 and digit(number, 10) != 0,
            "teens": 11 <= number % 100 <= 19, "zero inside": "0" in str(number).rstrip("0"), "lakhs": number >= 100000}


def fits(rule, number):
    return all(digit(number, place) in allowed for place, allowed in rule.items())


def words(rule):
    """The rule as a sentence."""
    if not rule:
        return "Every amount goes wrong"
    parts = []
    for place, allowed in sorted(rule.items()):
        name, others = f"the {NAMES[place]} digit", [d for d in range(10) if d not in allowed]
        listed = lambda values: " or ".join(map(str, values)) if len(values) < 3 else f"{', '.join(map(str, values[:-1]))} or {values[-1]}"
        parts.append(f"{name} is not {listed(others)}" if len(others) < len(allowed) else f"{name} is {listed(sorted(allowed))}")
    return "An amount goes wrong when " + " and ".join(parts)


class Flaky(Exception):
    """The fault does not strike often enough for a rule to be told apart from luck."""


def explain(number, say, luck=None, tell=lambda **more: None, words_twin=None, clean_twin=None):
    """`say(amount)` records one take and returns True when the amount came out wrong, or None when the take says nothing.

    Returns a result with `held` True or False, or {"claim": None, "why": ...} when no rule may be claimed.
    `words_twin` and `clean_twin` do the same with the amount in words, and with number cleaning on.
    """
    luck = luck or random.Random(number)
    tried = {}

    def heard(amount, takes):
        answers = []
        for _ in range(takes):
            answer = say(amount)
            if answer is not None:
                answers.append(answer)
            if answers.count(True) * 2 > takes or answers.count(False) * 2 > takes:
                break
        if not answers or answers.count(True) == answers.count(False):
            raise Flaky("A take could not be judged.")
        return answers.count(True) * 2 > len(answers)

    first = [say(number) for _ in range(3)]
    if first.count(True) < 2:
        return {"claim": None, "why": "It comes and goes, so no rule can be told apart from luck."}
    takes = 1 if first.count(True) == 3 else 3
    if heard(EASY, takes):
        return {"claim": None, "why": f"Even {EASY} was heard wrong in the same sentence, so the fault may be in the listening or the sentence."}
    tried[number] = True
    rule = {}
    try:
        for place in (p for p in PLACES if p <= number):
            allowed = {digit(number, place)}
            for value in range(10):
                other = number + (value - digit(number, place)) * place
                if value == digit(number, place) or other <= 0:
                    continue
                if other not in tried:
                    tried[other] = heard(other, takes)
                if tried[other]:
                    allowed.add(value)
            if 0 not in allowed and number + (0 - digit(number, place)) * place <= 0:
                allowed.add(0)        # it could not be tried, so it says nothing against
            if len(allowed) < 10:
                rule[place] = sorted(allowed)
            tell(stage="swap", place=NAMES[place], allowed=sorted(allowed))
        sealed = _seal(number, rule, takes, tried, luck)
        if sealed is None:
            return {"claim": None, "why": "Every amount tried went wrong, so there are no safe amounts to compare with."}
        tell(stage="sealed", rule=sealed)
        rows = []
        for test in sealed["tests"]:
            wrong = heard(test["number"], takes)
            rows.append({**test, "wrong": wrong, "right": wrong == test["fails"]})
            tell(stage="proof", row=rows[-1], number=len(rows), of=len(sealed["tests"]))
    except Flaky as why:
        return {"claim": None, "why": str(why)}
    right = sum(row["right"] for row in rows)
    result = {"claim": words(rule), "rule": rule, "sealed": sealed, "rows": rows, "right": right, "of": len(rows), "held": right == len(rows),
              "takes": takes, "failed": number, "tried": {str(k): v for k, v in tried.items()},
              "rivals": [f"An amount goes wrong when it ends in {number % 100:02d}", "It is just luck"], "fixes": {}}
    if result["held"]:
        risky = [row["number"] for row in rows if row["fails"]]
        for name, twin in (("words", words_twin), ("number cleaning", clean_twin)):
            if twin:
                answers = [a for a in map(twin, risky) if a is not None]
                if answers:
                    result["fixes"][name] = {"right": answers.count(False), "of": len(answers)}
    return result


def offer(rule, number, say, luck=None, tell=lambda **more: None):
    """Tries a rule that was proven somewhere else: eight sealed amounts, said once each. The first one that goes against it ends it."""
    sealed = _seal(number, rule, 1, {}, luck or random.Random(number))
    if sealed is None:
        return {"claim": None, "why": "There are no safe amounts to compare with."}
    tell(stage="sealed", rule=sealed)
    rows = []
    for test in sealed["tests"]:
        answers = [say(test["number"])]
        if answers[0] is not test["fails"]:        # one take may be bad luck, so two more decide
            answers += [say(test["number"]) for _ in range(2)]
        wrong = None if answers.count(True) == answers.count(False) else answers.count(True) > answers.count(False)
        rows.append({**test, "wrong": wrong, "right": wrong is test["fails"]})
        tell(stage="proof", row=rows[-1], number=len(rows), of=len(sealed["tests"]))
        if not rows[-1]["right"]:
            break
    right = sum(row["right"] for row in rows)
    return {"claim": words(rule), "rule": rule, "sealed": sealed, "rows": rows, "right": right, "of": len(sealed["tests"]), "held": right == len(sealed["tests"]),
            "takes": 1, "failed": rows[0]["number"], "tried": {}, "fixes": {}}


def _seal(number, rule, takes, tried, luck):
    """Eight amounts nobody has tried: four inside the rule, and four that miss it by one digit."""
    top = max(p for p in PLACES if p <= number)
    shortest, longest = max(1, top // 10), min(99999 if top < 100000 else 999999, top * 100 - 1)

    def fresh(want, among):
        for _ in range(4000):
            amount = luck.randint(shortest, longest)
            for place, allowed in rule.items():      # most random amounts miss the rule, so put the digits in
                choice = luck.choice(among.get(place, allowed))
                amount += (choice - digit(amount, place)) * place
            if amount > 0 and amount not in tried and amount not in taken and fits(rule, amount) == want:
                taken.add(amount)
                return amount
        return None

    taken, risky, safe = set(), [], []
    for _ in range(SIDE):
        risky.append(fresh(True, {}))
    outside = {place: [d for d in range(10) if d not in allowed] for place, allowed in rule.items()}
    for n in range(SIDE):
        if not outside:
            break
        place = sorted(outside)[n % len(outside)]
        safe.append(fresh(False, {place: outside[place]}))
    if len(safe) < SIDE or None in risky or None in safe:
        return None
    body = {"says": words(rule), "number": number, "takes": takes, "locked_at": time.time(), "salt": secrets.token_hex(16),
            "tests": [{"number": n, "fails": True} for n in risky] + [{"number": n, "fails": False} for n in safe]}
    return {**body, "fingerprint": rules._seal(body)}
