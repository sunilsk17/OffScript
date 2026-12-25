"""An agent that forms its own ideas about what breaks a voice, and tries to prove them wrong.

    notice -> guess -> test -> learn -> lock -> prove -> remember

Sarvam 105B may suggest the ideas. Code checks their form, picks every test, keeps the score and stops at the limit.
The model sees counts only, never what the voice said, so the voice cannot give it instructions.
"""

import json
import random
import re
import time
from collections import Counter
from itertools import combinations, product
from math import exp, log

from . import rules, stats
from .budget import OutOfBudget
from .checks import S1, S2
from .lines import parse
from .sarvam import ApiError
from .variants import Variant

NONE = "none"
NUMBERS = {  # shape: (numbers used while exploring, numbers kept back for the proof)
    "exact": ((9990, 4719, 19069), (8370, 2645, 15083)),
    "round": ((9900, 4700, 19000), (8300, 2600, 15000)),
    "small": ((15, 47, 70), (18, 36, 90)),
}
SAYS = {
    "number": {"exact": "a detailed amount", "round": "an amount ending in 00", "small": "an amount under 100"},
    "speaker": {"first": "the first speaker", "second": "the second speaker"},
    "length": {"short": "a short message", "long": "a long message"},
}
# Everyday situations. The second list is never used until a prediction is locked.
MESSAGES = (
    [("Payment reminder", "Your payment of {n} is due on Friday."), ("Clinic", "The scan costs {n} at our clinic."),
     ("Travel", "Your ticket refund of {n} is on its way.")],
    [("School", "The exam fee of {n} must reach us this week."), ("Repair", "Fixing the fridge will cost {n} in total."),
     ("Rent", "We received {n} for the flat on Monday."), ("Delivery", "Please keep {n} ready for the driver.")],
)
MORE = "Please call our office if you have any questions about this message. We are open every day."

SCREEN, FRESH, TAKES, PROOF_TAKES = 2, 4, 4, 6
RIVALS, MOST_TESTS, ROUNDS, SURE = 3, 6, 3, 0.95
INSIDE, OUTSIDE, LUCK = 0.75, 0.04, 0.25     # how often a take fails where an idea says so, where it does not, and by luck
PROOF_SIDE, PROOF_NEED = 4, 7                # tests on each side, and how many of all eight must be right
FIRST, HELD, AGAIN = 20000, 30000, 40000     # take numbers no other part uses


def matches(when, point):
    return all(point[factor] in values for factor, values in when.items())


def chance(idea, point):
    """How often this idea says a take will fail here."""
    return LUCK if idea["when"] is None else INSIDE if matches(idea["when"], point) else OUTSIDE


def in_words(when, feelings):
    if when is None:
        return "It is just luck"
    parts = []
    for factor, values in when.items():
        if factor == "feeling":
            voiced = [v for v in values if v != NONE]
            parts.append("any feeling" if len(voiced) == len(feelings) and NONE not in values else
                         " or ".join("no feeling" if v == NONE else f"the {v} feeling" for v in values))
        else:
            parts.append(" or ".join(SAYS[factor][v] for v in values))
    return "It happens with " + " and ".join(parts)


def beliefs(ideas, evidence):
    """How much each idea is worth after the evidence: a list that adds up to 1."""
    scores = [sum(bad * log(chance(i, p)) + (n - bad) * log(1 - chance(i, p)) for p, bad, n in evidence) for i in ideas]
    top = max(scores)
    weights = [exp(s - top) for s in scores]
    return [w / sum(weights) for w in weights]


def fits(idea, evidence):
    """Does the idea agree with every place we have looked at properly?"""
    return all((bad * 2 >= n) if matches(idea["when"], p) else bad <= max(1, n // 4) for p, bad, n in evidence if n >= TAKES)


class Explorer:
    def __init__(self, lab, language="en-IN", seed=0, think=None, tell=lambda kind, **more: None, max_clips=400, finds=3):
        self.lab, self.language, self.random, self.think, self.tell = lab, language, random.Random(seed), think, tell
        self.max_clips, self.finds = max_clips, finds
        voice = lab.voices["new"]
        self.feelings = list(voice.feelings)[:5]
        self.space = {"feeling": [NONE, *self.feelings], "number": list(NUMBERS), "speaker": ["first"], "length": ["short", "long"]}
        if voice.speaker(language, 1):
            self.space["speaker"].append("second")
        self.points = [dict(zip(self.space, values)) for values in product(*self.space.values())]
        self.clips, self.used = [], Counter()     # (point, clip), and takes used per exact request
        self.memory, self.made, self.unexplained = [], 0, []

    # Recording

    def _say(self, point, message, number):
        text = message.replace("{n}", f"₹{number:,}") + (f" {MORE}" if point["length"] == "long" else "")
        line = parse({"id": "explore", "language": self.language, "text": text, "needs_native_check": False,
                      "expected_facts": [{"key": "amount", "kind": "number", "value": str(number)}]})
        feeling = "" if point["feeling"] == NONE else point["feeling"]
        return line, Variant("feeling" if feeling else "plain", feeling or "plain", feeling=feeling, speaker=int(point["speaker"] == "second"))

    def record(self, point, takes, held=None, first=FIRST):
        """Fresh takes at one point. `held` picks a kept-back message and number. Requests that fail are skipped."""
        out = []
        for _ in range(takes):
            if self.made >= self.max_clips:
                raise OutOfClips
            if held is None:
                (_, message), number = self.random.choice(MESSAGES[0]), self.random.choice(NUMBERS[point["number"]][0])
            else:
                message, number = held
            line, variant = self._say(point, message, number)
            key = (line.text, variant)
            self.used[key] += 1
            self.made += 1
            try:
                clip = self.lab.take(line, variant, first + self.used[key])
            except ApiError:
                continue
            out.append(clip)
            if held is None:
                self.clips.append((point, clip))
        return out

    # Evidence

    def evidence(self, check):
        """[(point, failed, takes)] for one kind of fault, from every clip so far."""
        rows = {}
        for point, clip in self.clips:
            row = rows.setdefault(json.dumps(point), [point, 0, 0])
            row[1] += clip.has(check)
            row[2] += 1
        return [tuple(row) for row in rows.values()]

    def _known(self, point, check):
        return any(entry["check"] == check and matches(entry["when"], point) for entry in self.memory + self.unexplained)

    def notice(self):
        """Looks around until the same fault comes back in fresh takes. Returns (check, point) or None."""
        seen = Counter(json.dumps(p) for p, _ in self.clips)
        order = self._spread([p for p in self.points if seen[json.dumps(p)] < SCREEN])
        for point in order:
            clips = self.record(point, SCREEN)
            self.tell("look", point=point, clips=[_note(c) for c in clips])
            serious = Counter(f.check for c in clips for f in {f.check: f for f in c.flags}.values() if f.severity in (S1, S2))
            for check, _ in sorted(serious.items(), key=lambda item: (not item[0].startswith("fact:"), -item[1])):
                if self._known(point, check):
                    continue
                again = self.record(point, FRESH)
                bad = sum(c.has(check) for c in again)
                self.tell("again", point=point, check=check, failed=bad, takes=len(again), clips=[_note(c, check) for c in again])
                if bad * 2 >= max(len(again), 1):
                    return check, point
        return None

    def _spread(self, points):
        """An order that visits every value of every factor early."""
        points, out, seen = self.random.sample(points, len(points)), [], Counter()
        while points:
            best = min(points, key=lambda p: sum(seen[item] for item in p.items()))
            points.remove(best)
            out.append(best)
            seen.update(best.items())
        return out

    # Ideas

    def _allowed(self, when, point):
        """Only ideas code can test: known factors, known values, true of what we saw, and not true of everything."""
        try:
            clean = {f: [v for v in self.space[f] if v in values] for f, values in when.items()}
        except (KeyError, TypeError, AttributeError):
            return None
        clean = {f: v for f, v in clean.items() if len(v) < len(self.space[f])}
        good = 1 <= len(clean) <= 2 and all(clean.values()) and matches(clean, point)
        return dict(sorted(clean.items())) if good else None

    def _own_ideas(self, evidence, point):
        """Simple ideas made by code: one or two things the failing takes have in common."""
        singles = [{f: [point[f]]} for f in self.space if len(self.space[f]) > 1]
        if point["feeling"] != NONE and len(self.feelings) > 1:
            singles.append({"feeling": list(self.feelings)})
        pairs = [{**a, **b} for a, b in combinations(singles, 2) if set(a) != set(b)]
        score = lambda when: sum(bad * log(INSIDE if matches(when, p) else OUTSIDE) + (n - bad) * log(1 - (INSIDE if matches(when, p) else OUTSIDE))
                                 for p, bad, n in evidence)
        return sorted(singles + pairs, key=lambda when: (-round(score(when), 1), len(when)))

    def _ask(self, evidence, point, check, tried):
        """Ideas from Sarvam 105B, if it is there and its answer can be used."""
        if self.think is None:
            return []
        looked = [{**p, "failed": bad, "takes": n} for p, bad, n in evidence]
        clean, broken = [r for r in looked if not r["failed"]], [r for r in looked if r["failed"]]
        prompt = (
            "A text-to-speech voice makes a mistake in some settings and not in others. Find the hidden cause.\n"
            f"Kind of mistake: {re.sub(r'[^a-z: ]', '', check.lower())}\n"
            f"Settings and their values: {json.dumps(self.space)}\n"
            f"The mistake first showed up here: {json.dumps(point)}\n"
            f"Settings where it went wrong: {json.dumps(broken)}\nSettings where it was fine: {json.dumps(clean)}\n"
            f"Causes already ruled out: {json.dumps(tried)}\n"
            "Suggest 3 different causes. A cause names only ONE or TWO of the settings, because the others do not matter. "
            f"For each setting you name, include the value from where it first showed up: {', '.join(f'{f} must include {v}' for f, v in point.items())}. "
            "You may add more values of the same setting. Do not copy all the settings. A good cause explains why the fine ones were fine.\n"
            'Answer with JSON only: [{"when": {"SETTING": ["VALUE"]}, "why": "one short sentence"}, '
            '{"when": {"SETTING": ["VALUE"], "OTHER SETTING": ["VALUE"]}, "why": "..."}]')
        try:
            reply = self.think(prompt)
            rows = json.loads(reply[reply.index("["): reply.rindex("]") + 1])
            return [(row.get("when"), re.sub(r"\s+", " ", str(row.get("why", "")))[:160]) for row in rows if isinstance(row, dict)][:5]
        except Exception as problem:  # an idea that cannot be read must not stop the run
            self.tell("log", text=f"Sarvam 105B gave no usable ideas ({type(problem).__name__}), so code suggested them.")
            return []

    def guess(self, check, point, tried):
        evidence, ideas = self.evidence(check), []
        offers = [(when, why, "Sarvam 105B") for when, why in self._ask(evidence, point, check, tried)]
        offers += [(when, "", "code") for when in self._own_ideas(evidence, point)]
        for when, why, by in offers:
            offered, when = when, self._allowed(when, point)
            if by != "code" and not when:
                self.tell("log", text=f"An idea from {by} was turned down, because code could not test it: {json.dumps(offered)[:120]}")
            if when and when not in tried and when not in [i["when"] for i in ideas] and len(ideas) < RIVALS:
                ideas.append({"when": when, "why": why, "by": by})
        ideas.append({"when": None, "why": "", "by": "always included"})
        for number, idea in enumerate(ideas):
            idea.update(id=number, says=in_words(idea["when"], self.feelings), state="open")
        return ideas

    # Testing

    def sharpest(self, ideas, check):
        """The place where the ideas we still believe disagree most. Looking there teaches us the most."""
        evidence = self.evidence(check)
        weights, done = beliefs(ideas, evidence), {json.dumps(p): n for p, _, n in evidence}

        def gap(point):
            middle = sum(w * chance(i, point) for w, i in zip(weights, ideas))
            return sum(w * (chance(i, point) - middle) ** 2 for w, i in zip(weights, ideas))
        fresh = [p for p in self.random.sample(self.points, len(self.points)) if done.get(json.dumps(p), 0) < TAKES]
        best = max(fresh, key=gap, default=None)
        return best if best and gap(best) > 1e-4 else None

    def explain(self, check, point):
        """Rounds of rival ideas and tests, until one idea fits everything we have seen."""
        tried = []
        for round_ in range(1, ROUNDS + 1):
            ideas = self.guess(check, point, tried)
            self.tell("ideas", round=round_, check=check, point=point, ideas=ideas, beliefs=beliefs(ideas, self.evidence(check)))
            for number in range(1, MOST_TESTS + 1):
                where = self.sharpest(ideas, check)
                if where is None:
                    break
                clips = self.record(where, TAKES)
                worth = beliefs(ideas, self.evidence(check))
                self.tell("test", round=round_, number=number, point=where, failed=sum(c.has(check) for c in clips), takes=len(clips),
                          expected=[chance(i, where) for i in ideas], beliefs=worth, clips=[_note(c, check) for c in clips])
                if number >= 3 and max(worth) >= SURE:
                    break
            evidence = self.evidence(check)
            worth = beliefs(ideas, evidence)
            best = ideas[worth.index(max(worth))]
            good = best["when"] is not None and max(worth) >= SURE and fits(best, evidence)
            for idea, w in zip(ideas, worth):
                idea["state"] = "survived" if idea is best and good else "wrong"
            self.tell("round", round=round_, ideas=ideas, beliefs=worth, survived=good)
            if good:
                return best
            tried += [i["when"] for i in ideas if i["when"]]
        return None

    # Proving

    def lock(self, idea, check):
        """Picks new messages and numbers, writes down what will happen, and seals it before recording."""
        luck = random.Random(self.random.random())
        inside = [p for p in self.points if matches(idea["when"], p)]
        outside = [p for p in self.points if not matches(idea["when"], p) and not self._known(p, check)]
        # Nearly the same as a risky place is the hardest kind of safe place, so take those first.
        near = lambda p: min(sum(p[f] != q[f] for f in p) for q in inside)
        luck.shuffle(inside), luck.shuffle(outside)
        outside.sort(key=near)
        close = [p for p in outside if near(p) == near(outside[0])]
        tests = []
        for side, places in ((True, inside), (False, close if len(close) >= PROOF_SIDE else outside)):
            for n in range(PROOF_SIDE):
                point = places[n % len(places)]
                scene, message = MESSAGES[1][n]
                number = NUMBERS[point["number"]][1][n % 3]
                tests.append({"point": point, "scene": scene, "message": message, "number": number, "fails": side})
        sealed = {"says": idea["says"], "when": idea["when"], "check": check, "tests": tests, "takes": PROOF_TAKES,
                  "locked_at": time.time(), "salt": rules.secrets.token_hex(16)}
        return {**sealed, "fingerprint": rules._seal(sealed)}

    def prove(self, rule):
        rules.check(rule)
        rows = []
        for test in rule["tests"]:
            clips = self.record(test["point"], rule["takes"], (test["message"], test["number"]), HELD)
            bad = sum(c.has(rule["check"]) for c in clips)
            right = len(clips) >= PROOF_TAKES - 1 and (bad * 2 >= len(clips) if test["fails"] else bad <= 1)
            rows.append({**test, "failed": bad, "made": len(clips), "right": right, "text": clips[0].line.text if clips else ""})
            self.tell("proof", number=len(rows), of=len(rule["tests"]), row=rows[-1], clips=[_note(c, rule["check"]) for c in clips])
        right = sum(row["right"] for row in rows)
        return {"held": right >= PROOF_NEED, "right": right, "of": len(rows), "rows": rows}

    # The whole loop

    def run(self):
        """Returns why it stopped. Everything found is in `memory`."""
        try:
            while len(self.memory) + len(self.unexplained) < self.finds:
                self.tell("stage", stage="notice")
                found = self.notice()
                if not found:
                    return "looked everywhere"
                check, point = found
                self.tell("stage", stage="guess", check=check, point=point)
                idea = self.explain(check, point)
                if idea is None:
                    # Leave this place alone from now on, or the loop would meet it again.
                    self.unexplained.append({"check": check, "when": {f: [v] for f, v in point.items()}})
                    self.tell("unexplained", check=check, point=point)
                    continue
                rule = self.lock(idea, check)
                self.tell("stage", stage="lock")
                self.tell("locked", rule=rule)
                self.tell("stage", stage="prove")
                result = self.prove(rule)
                entry = {"check": check, "when": idea["when"], "says": idea["says"], "by": idea["by"], "rule": rule, **result}
                self.memory.append(entry)
                self.tell("remember", entry=entry)
            return "found enough"
        except OutOfClips:
            return "clip limit"
        except OutOfBudget:
            return "spending limit"

    def coverage(self):
        """How much of the map we have looked at: {feeling: {number shape: [takes, places failing]}}."""
        table = {f: {n: [0, 0] for n in self.space["number"]} for f in self.space["feeling"]}
        for point, clip in self.clips:
            cell = table[point["feeling"]][point["number"]]
            cell[0] += 1
            cell[1] += any(f.severity in (S1, S2) for f in clip.flags)
        return table


class OutOfClips(Exception):
    pass


def _note(clip, check=None):
    """What the page needs to show one take."""
    return {"clip": clip.path.name, "text": clip.text, "heard": clip.transcript or "", "request_id": clip.request_id or "",
            "warnings": clip.warnings, "bad": clip.has(check) if check else any(f.severity in (S1, S2) for f in clip.flags),
            "flags": [f"{f.check}: {f.detail}" for f in clip.flags]}


def again(explorer, entry, takes=4):
    """Repeats a remembered fault with new takes, for example on a new version of the voice."""
    rules.check(entry["rule"])
    failed = total = 0
    rows = []
    for test in entry["rule"]["tests"]:
        if test["fails"]:
            clips = explorer.record(test["point"], takes, (test["message"], test["number"]), AGAIN)
            bad = sum(c.has(entry["check"]) for c in clips)
            failed, total = failed + bad, total + len(clips)
            rows.append({"text": clips[0].line.text if clips else "", "failed": bad, "takes": len(clips)})
    verdict = "cannot tell" if total < takes * 2 or 0 < failed < total / 4 else "still there" if failed else "looks fixed"
    return {"says": entry["says"], "verdict": verdict, "failed": failed, "takes": total, "could_be": stats.could_miss(total) if not failed else None, "rows": rows}
