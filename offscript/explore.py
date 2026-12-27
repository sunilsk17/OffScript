"""The agent loop. It works in every language in languages.py.

    write -> speak -> hear -> judge -> learn -> plan the next round
                                 |
                                 +-> something odd -> guess why -> test the guesses -> lock -> prove -> remember

Who does what: Sarvam 105B writes the messages, plans rounds of tests and suggests causes. The voice under test speaks.
Saaras writes down what it hears. Code compares the facts, and asks Prism when it is not sure. Code checks every plan,
picks the tests that separate rival causes, keeps the score and stops at the limit. People decide what is a real bug.

The model that plans sees counts only, never what the voice said, so the voice cannot give it instructions.

With a notebook, the loop also learns between runs: it first tests what it learned before, then spends its clips on what it
cannot explain yet. With a focus, most tests stay on what the person asked for. Without either, every run starts fresh.
"""

import json
import random
import re
import time
from collections import Counter
from dataclasses import replace
from itertools import combinations, product

from . import digits, examine, facts, focus, forecast, messages, odds, rules, stats
from .budget import OutOfBudget
from .checks import OPINIONS, S1, S2, doubt, even
from .languages import LANGUAGES
from .lines import parse
from .notebook import family
from .sarvam import ApiError, NoAccess
from .variants import SETTINGS, Variant

PLAIN = "plain"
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
EARS = {"lost words", "added words", "changed words", "different meaning", "extra words", "loop"}      # faults that rest on a transcript
PLANNED, SCREEN, FRESH, TAKES = 4, 2, 4, 4
PROOF_TAKES = (6, 8, 10, 12)      # takes for each new message: more when the fault strikes less often
GIVE_UP, GIVE_UP_LATER = 4, 8     # refusals in a row before we stop: from the start, and after something has worked
POOL = 120                        # with several languages: how many of the tests left to choose the next ones from
RIVALS, MOST_TESTS, ROUNDS, SURE = 3, 8, 4, 0.95
MOST_THERE, LITTLE = 12, 0.01                # most takes at one place while explaining, and when a test would teach us too little
PROOF_SIDE, PROOF_NEED = 4, 7                # tests on each side, and how many of all eight must be right
SUSPECT_TRIES = 4     # most suspect amounts to try before anything else
RULES = 2             # most digit rules from related languages to try before anything else
RESERVE = 0.8         # when this much is used, we go back to what went wrong and keep the rest for proof
SHORTEN = 6                                  # most versions to try when looking for the shortest text that fails
FIRST, HELD, AGAIN, TWIN, SHORT, DIGITS = 20000, 30000, 40000, 50000, 60000, 70000     # take numbers no other part uses


def matches(when, point):
    return all(point.get(factor) in values for factor, values in when.items())     # a run in one language has no such setting


def _odds(idea, evidence):
    return odds.Idea(None if idea["when"] is None else lambda point: matches(idea["when"], point), evidence)


def style_says(style):
    return {PLAIN: "the plain voice", "faster": "faster speech", "slower": "slower speech", "louder": "louder speech", "quieter": "quieter speech",
            "higher": "a higher pitch", "lower": "a lower pitch"}.get(style, f"the {style} feeling")


def in_words(when, styles):
    if when is None:
        return "It is just luck"
    parts = []
    for factor, values in when.items():
        if factor == "style" and len(values) == len(styles) and PLAIN not in values:
            parts.append("any style except plain")
        else:
            parts.append(" or ".join(style_says(v) if factor == "style" else LANGUAGES[v].name if factor == "language" else SAYS[factor][v] for v in values))
    return "It happens with " + " and ".join(parts)


def beliefs(ideas, evidence):
    """How much each idea is worth after the evidence: a list that adds up to 1."""
    return odds.weigh([_odds(i, evidence) for i in ideas])


def fits(idea, evidence):
    """Does the idea agree with every place we have looked at properly?"""
    return not odd_places(idea, evidence)


def odd_places(idea, evidence):
    """Places where the results go against the idea."""
    return [evidence[i][0] for i in _odds(idea, evidence).odd(TAKES)]


class Watched:
    """Passes every request on, and says which model is busy and how often each was used."""

    ROLES = {"think": "write", "speak": "speak", "listen": "hear", "judge": "judge", "translate": "write"}

    def __init__(self, api, tell):
        self._api, self._tell, self.calls, self.took = api, tell, Counter(), {role: [] for role in set(self.ROLES.values())}

    def __getattr__(self, name):
        found = getattr(self._api, name)
        role = self.ROLES.get(name)
        if not role:
            return found

        def call(*args, **more):
            self.calls[role] += 1
            self._tell("busy", role=role, calls=dict(self.calls))
            started = time.time()
            try:
                answer = found(*args, **more)
            except ApiError as problem:
                problem.service = role      # so a person can be told which model said no
                raise
            took = round(time.time() - started, 2)
            self.took[role].append(took)
            if name == "think":
                reply, usage = answer
                self._tell("asked", purpose=_purpose(args[0]), prompt=args[0], reply=reply, took=took, most=args[1] if len(args) > 1 else 500, usage=usage)
            return answer
        return call


def _purpose(prompt):
    return "plan" if "You plan tests" in prompt else "causes" if "Find the hidden cause" in prompt else "messages"


class Explorer:
    ROWS, COLUMNS = "style", "number"     # how the coverage map is laid out
    LOOK_FIRST = False                    # look everywhere before explaining anything
    GOAL, SHORTENS = "mistakes", True
    PROOF_SIZES = PROOF_TAKES
    WORKERS = 1                           # requests side by side. A web page has no threads, so there it stays 1

    def __init__(self, lab, language="hi-IN", situation="payment", seed=0, think=None, tell=lambda kind, **more: None,
                 max_clips=400, finds=3, looks=None, notes=None, wanted=None, exam=False, ears=False):
        self.lab, self.language, self.situation = lab, language, situation
        self.waiting = set()      # clips that are made and paid for, and not looked at yet
        self.random, self.think, self.tell = random.Random(seed), think, tell
        self.max_clips, self.finds = max_clips, finds
        self.refusals, self.answered, self.refusal = 0, False, None     # requests turned down in a row, and why we gave up
        self.notes, self.focus, self.known = notes, wanted, []     # known: what earlier runs, or this one, can already explain
        voice = lab.voices["new"]
        self.styles = list(voice.feelings)[:5] or ["faster", "slower", "higher", "lower"]
        self.feels = bool(voice.feelings)
        self.space = {"style": [PLAIN, *self.styles], "number": list(NUMBERS), "speaker": ["first"], "length": ["short", "long"]}
        if voice.speaker(language, 1):
            self.space["speaker"].append("second")
        self.points = [dict(zip(self.space, values)) for values in product(*self.space.values())]
        self.looks = min(looks or len(self.points), len(self.points))
        self.heard = []     # every clip with its settings, also those from the proofs
        self.clips, self.used, self.looked, self.queue = [], Counter(), set(), []
        self.memory, self.made, self.unexplained, self.rounds, self.cases = [], 0, [], 0, 0
        self.bank, self.held, self.endings, self.dropped = [], [], [], set()
        self.groups = {"style": [list(self.styles)]} if len(self.styles) > 1 else {}     # values that belong together in one cause
        self.tongues, self.mixed, self.spoken = {}, False, [language]
        self.returned = []      # suspicions of an earlier run that came back: (check, point, the clips)
        self.ears = ears      # test our own listeners first, once for each language
        self.exam, self.suspects, self.blamed = exam, [], []     # blamed: what turned out to be the listener's mistake
        self.swapped, self.reserved, self.try_listed = set(), False, True
        self.rule = None    # the last digit rule that was proven here

    # Several languages in one run

    def mix(self, languages):
        """Gives every test a language of its own. The language is then one more setting, so it can also turn out to be the cause."""
        voice = self.lab.voices["new"]
        self.space = {**self.space, "language": list(languages)}
        self.points = [{**p, "language": code} for p in self.points for code in languages if p["speaker"] == "first" or voice.speaker(code, 1)]
        self.mixed, self.spoken = True, list(languages)

    def at(self, point):
        """Turns to the language of this test, with its own messages. They are written the first time a language comes up."""
        code = point.get("language", self.language)
        if code == self.language:
            return
        self.tongues[self.language] = self.pages()
        self.language = code
        if code in self.tongues:
            self.turn(self.tongues[code])
        else:
            self.load()

    def pages(self):
        return {"bank": self.bank, "held": self.held, "endings": self.endings}

    def turn(self, pages):
        for name, value in pages.items():
            setattr(self, name, value)

    def words(self, when):
        return in_words(when, self.styles)

    def brief(self):
        """What the planner has to know about the settings."""
        return ('We want to find where it makes mistakes.\n"number" is the kind of money amount: exact like 9,990, round like 9,900, small like 47.')

    def amount(self, point, kept_back=None):
        """An amount to explore with, or one that was kept back for the proof."""
        shape = NUMBERS[point.get("number", "exact")]
        return self.random.choice(shape[0]) if kept_back is None else shape[1][kept_back % 3]

    def pick(self, point):
        """A message to explore this point with."""
        return self.random.choice(self.bank)

    def kept(self, point, n):
        """A message nobody has used, for the proof."""
        return self.held[n % len(self.held)]

    def meaning(self, message, amount):
        return message.get("english", "").replace("{n}", f"₹{amount:,}")

    def inspect(self, clip, point, message, amount):
        """A place for checks that need more than the clip itself."""

    def question(self, point, clip):
        """What to ask a listener about a clip, and which answers mean a fault."""
        return "words", ["broken", "different", "extra"]

    # Writing

    def prepare(self):
        """What has to be ready before the first test."""
        self.load()

    def load(self):
        """Gets messages to test with, and keeps some back for the proof. The planner never sees those."""
        ready, kept_back, endings = messages.ready_made(self.language, self.situation)
        if self.think:
            try:
                fresh, thrown = messages.write(self.think, self.language, self.situation, 8)
                pool = fresh + [m for m in ready + kept_back if m["text"] not in {f["text"] for f in fresh}]
                ready, kept_back = pool[:3], pool[3:7]
                self.tell("log", who="Sarvam 105B", text=f"Wrote {len(fresh)} {LANGUAGES[self.language].name} messages. Code turned down {thrown}.")
                endings = messages.endings(self.think, self.language) or endings
            except (ApiError, ValueError) as problem:
                self.tell("log", who="code", text=f"Sarvam 105B gave no usable messages ({type(problem).__name__}), so we use ones it wrote earlier.")
        self.bank, self.held, self.endings = list(ready), kept_back, endings
        self.tell("written", messages=self.bank, held=len(self.held))

    def plan(self):
        """The next few tests: what to say, how, and why. Sarvam 105B plans them if it can, and code checks each one."""
        left = [p for p in self.points if json.dumps(p) not in self.looked]
        if self.mixed and len(left) > POOL:
            left = self.random.sample(left, POOL)     # plenty to choose from, and quick to put in order
        room = min(PLANNED, self.looks - len(self.looked), len(left))
        tests = self._planned(left)[:room] if self.think and room > 0 and not self.mixed else []
        chosen = [t["point"] for t in tests]
        for point in self._spread([p for p in left if p not in chosen])[:max(0, room - len(tests))]:
            self.at(point)
            tests.append({"point": point, "message": self.pick(point), "why": "Covers something we have not tried yet.", "by": "code"})
        if tests:
            self.rounds += 1
            for test in tests:
                self.looked.add(json.dumps(test["point"]))
            self.tell("plan", round=self.rounds, tests=[{**t, "says": self._shown(t["point"], t["message"])} for t in tests])
        return tests

    def _planned(self, left):
        results = [{**p, "went wrong": bad, "takes": n} for p, bad, n in self.evidence(None)]
        name = LANGUAGES[self.language].name
        options = dict(enumerate(self._spread(left)[:12], 1))
        prompt = (
            f"You plan tests for an AI voice that reads {name} messages aloud. {self.brief()}\n"
            f"Scene: {messages.SITUATIONS[self.situation][1]}.\n"
            f"Results so far: {json.dumps(results) if results else 'none yet'}\n{self.remembered()}"
            f"Tests you can choose from: {json.dumps(options)}\n"
            f"Choose the {PLANNED} most useful tests. If something went wrong, choose ones close to it. If nothing did, choose ones that differ most.\n"
            f"For each, write one new natural {name} sentence in {name} script, with the mark {messages.AMOUNT} where the amount goes. "
            f"We put the amount in ourselves, so never write a number, not even in words. Example: {self.bank[0]['text'].replace('{n}', messages.AMOUNT)}\n"
            "No currency sign, no word for rupees, no names, threats or other brackets.\n"
            f'Answer with JSON only: [{{"test": 3, "say": "{name} sentence with {messages.AMOUNT}", "english": "its meaning", "why": "what this test can show, in under 15 words"}}]')
        try:
            rows = messages.rows(self.think(prompt, 1800))
        except Exception as problem:  # a plan that cannot be read must not stop the run
            self.tell("log", who="code", text=f"The plan from Sarvam 105B could not be used ({type(problem).__name__}), so code planned this round.")
            return []
        tests, taken, refused = [], [], 0
        known = {m["text"] for m in self.bank + self.held}
        for row in rows:
            point = options.get(row.get("test")) if isinstance(row.get("test"), int) else None
            text = messages.usable(row.get("say", ""), self.language)
            if point is None or point in taken or not text or text in known:
                refused += 1
                continue
            taken.append(point)
            known.add(text)
            message = {"text": text, "english": str(row.get("english", ""))[:200].replace(messages.AMOUNT, "{n}"), "by": "Sarvam 105B"}
            self.bank.append(message)
            tests.append({"point": point, "message": message, "why": re.sub(r"\s+", " ", str(row.get("why", "")))[:140], "by": "Sarvam 105B"})
        if refused:
            self.tell("log", who="code", text=f"Turned down {refused} of {len(rows)} planned tests, because the {name} sentence was not usable or the test was already done.")
        return tests

    def _shown(self, point, message, number=None):
        return message["text"].replace("{n}", f"₹{number:,}" if number else "₹…")

    # Recording

    def turned_down(self, problem):
        """One bad request can be skipped. When every one is refused there is nothing to test, and saying "no fault" would be wrong."""
        self.tell("log", who="code", text=f"A request failed and was skipped ({problem.status}).")
        self.refusals += 1
        if self.refusals >= (GIVE_UP_LATER if self.answered else GIVE_UP):
            raise Refused(problem)

    def went_through(self):
        self.refusals, self.answered = 0, True

    def _say(self, point, message, number):
        text = message["text"].replace("{n}", f"₹{digits.indian(number)}")
        if point["length"] == "long" and self.endings:
            text += " " + self.endings[0]["text"]
        line = parse({"id": "loop", "language": self.language, "text": text,
                      "expected_facts": [{"key": "amount", "kind": "number", "value": str(number)}]})
        style, speaker = point["style"], int(point["speaker"] == "second")
        if style == PLAIN:
            return line, Variant("plain", "plain", speaker=speaker)
        if style in SETTINGS and not self.feels:
            return line, Variant("setting", style, rule=style, speaker=speaker)
        return line, Variant("feeling", style, feeling=style, speaker=speaker)

    def record(self, point, takes, message=None, number=None, first=FIRST, doing="look", counts=None):
        """Fresh takes at one point. Without a number, the message and amount come from the ones we explore with.

        `counts` says if these takes are evidence about where a fault is. Unless told otherwise, they are when the amount was ours to pick."""
        self.at(point)
        out, exploring = [], number is None if counts is None else counts
        if self.WORKERS > 1 and takes > 1 and message and number is not None:
            self.make_ahead([(*self._say(point, message, number), first)] * min(takes, self.max_clips - self.made))
        for turn in range(1, takes + 1):
            if self.made >= self.max_clips:
                raise OutOfClips
            say, amount = message or self.pick(point), self.amount(point) if number is None else number
            line, variant = self._say(point, say, amount)
            self.tell("doing", stage=doing, point=point, text=line.text[:300], take=turn, of=takes, next=[t["point"] for t in self.queue[:4]] if doing == "look" else [])
            clip = self._take(line, variant, first)
            if clip is None:
                continue
            clip.asked = say, amount        # enough to say exactly this again in another run
            clip.english = self.meaning(say, amount)
            self.inspect(clip, point, say, amount)
            out.append(clip)
            self.heard.append((point, clip))
            if exploring:
                self.clips.append((point, clip))
        return out

    def make_ahead(self, jobs):
        """Makes clips side by side that are about to be asked for: [(line, variant, first take number)]. The run then finds them saved.

        It only saves time. Everything is judged and told in the usual order, and one that fails here is simply asked for again."""
        from concurrent.futures import ThreadPoolExecutor
        coming, numbered = Counter(), []
        for line, variant, first in jobs:
            coming[line.text, variant, first] += 1
            numbered.append((line, variant, first + self.used[line.text, variant] + coming[line.text, variant, first]))

        def make(job):
            line, variant, number = job
            try:
                self.lab.take(line, variant, number)
                self.waiting.add((line.text, variant, number))
            except (ApiError, NoAccess, OutOfBudget):
                pass
        with ThreadPoolExecutor(self.WORKERS) as pool:
            list(pool.map(make, numbered))

    def _take(self, line, variant, first):
        """One fresh take of exactly this line, or None when the request was turned down."""
        key = (line.text, variant)
        self.used[key] += 1
        self.made += 1
        self.waiting.discard((*key, first + self.used[key]))
        try:
            clip = self.lab.take(line, variant, first + self.used[key])
        except ApiError as problem:
            self.turned_down(problem)
            return None
        self.went_through()
        examine.fair(self.lab, clip) if self.exam else even(clip)
        clip.saved = self.lab.note(clip.path)
        return clip

    # Amounts, digit by digit

    def probe(self, point, message, number, takes, first=DIGITS, spoken=None, doing="test", **setting):
        """Takes of one amount in a plain sentence. `spoken` says it in words instead of digits."""
        self.at(point)
        out = []
        for turn in range(1, takes + 1):
            if self.made >= self.max_clips:
                raise OutOfClips
            line, variant = Explorer._say(self, {**point, "length": "short", "style": point.get("style", PLAIN), "speaker": point.get("speaker", "first")}, message, number)
            if spoken:
                line = parse({"id": "loop", "language": self.language, "text": message["text"].replace("{n}", spoken),
                              "expected_facts": [{"key": "amount", "kind": "number", "value": str(number)}]})
            self.tell("doing", stage=doing, point=point, text=line.text[:300], take=turn, of=takes, next=[])
            clip = self._take(line, replace(variant, **setting), first)
            if clip is None:
                continue
            clip.english = Explorer.meaning(self, message, number)
            out.append(clip)
            self.heard.append((point, clip))
        return out

    def in_words_of(self, number):
        """The amount spelt out, checked by reading it back. None when nobody could write it properly."""
        if not self.think:
            return None
        name = LANGUAGES[self.language].name
        try:
            reply = self.think(f"Write the number {number} in {name} words, in {name} script, as a person reads a money amount aloud. "
                               "Answer with the words only, and no digits.").strip().strip('."\'')
        except Exception as problem:
            self.tell("log", who="code", text=f"The amount could not be written in words ({type(problem).__name__}).")
            return None
        good = not re.search(r"\d", reply) and facts.numbers(reply) == [float(number)]
        return reply if good else None

    def everyday(self):
        """An everyday sentence with room for an amount."""
        return self.bank[0]

    def _digit_test(self, point, message, sealed):
        """What digits.py works with: one function says an amount and tells if it came out wrong, the other follows what is tried."""
        said = "fact:amount"

        def say(amount):
            stage = "proof" if sealed else "test"
            clips = self.probe(point, message, amount, 1, doing=stage)
            if not clips:
                return None
            clip = clips[0]
            wrong = clip.has(said)
            self.case(stage, point, clips, said, by="code", why="Changing one digit at a time.", fails=wrong, right=True)
            return None if doubt(clip) and not wrong else wrong

        def told(stage, **more):
            if stage == "swap":
                self.tell("log", who="code", text=f"The {more['place']} digit: goes wrong with {', '.join(map(str, more['allowed']))}.")
            if stage == "sealed":
                body = {"check": said, "when": {}, "says": more["rule"]["says"], "takes": more["rule"]["takes"], "least": more["rule"]["takes"] // 2 + 1,
                        "rate": 1.0, "power": 1.0, "language": self.language, "locked_at": more["rule"]["locked_at"], "salt": more["rule"]["salt"],
                        "tests": [{"point": point, "message": message, **test} for test in more["rule"]["tests"]]}
                sealed.update(body, fingerprint=rules._seal(body))
                self.tell("stage", stage="lock")
                self.tell("locked", rule=sealed)
                self.tell("stage", stage="prove")
            if stage == "proof":
                self.tell("proof", number=more["number"], of=more["of"], right=more["row"]["right"])
        return say, told

    def swap_digits(self, check, point, number):
        """Changes one digit at a time to find which digits matter, then proves the rule on new amounts."""
        if (check, self.language) in self.swapped or not self.bank or not 10 <= number < 1000000:
            return False
        self.swapped.add((check, self.language))
        message, said, sealed, longer = self.everyday(), "fact:amount", {}, []
        # A fault that needs a feeling or a setting is not about digits alone, so it is left to the ordinary explanation.
        if point.get("style", PLAIN) != PLAIN:
            plain = self.probe({**point, "style": PLAIN}, message, number, SCREEN)
            if len(plain) < SCREEN or not all(c.has(said) for c in plain):
                return False
            point = {**point, "style": PLAIN}
        self.tell("stage", stage="guess", check=check, point=point)
        say, told = self._digit_test(point, message, sealed)

        def twin(amount):
            spoken = self.in_words_of(amount)
            if not spoken:
                return None
            clips = self.probe(point, message, amount, 1, spoken=spoken, doing="proof")
            if not clips:
                return None
            digit_clip = next((c for _, c in reversed(self.heard) if digits.indian(amount) in c.line.text and c.line.language == self.language and not c.variant.normalised), None)
            if digit_clip and digit_clip.sound.get("seconds") and clips[0].sound.get("seconds"):
                longer.append(clips[0].sound["seconds"] - digit_clip.sound["seconds"])
            return clips[0].has(said)

        def cleaned(amount):
            clips = self.probe(point, message, amount, 1, doing="proof", normalised=True)
            return clips[0].has(said) if clips else None

        result = digits.explain(number, say, self.random, told, twin, cleaned)
        if not result.get("held"):
            why = result.get("why") or f"The rule “{result['claim']}” got {result['right']} of {result['of']} new amounts right, so it is not claimed."
            self.tell("log", who="code", text=why)
            return False
        self.rule = self._remember_digits(check, point, result, sealed, message, longer)
        return True

    def offer_rule(self, rule):
        """Tries a digit rule that was proven in another language. Here it is only an idea, so it has to predict eight new amounts."""
        name, source = LANGUAGES[self.language].name, LANGUAGES[rule["language"]].name
        point, message, sealed = self.plain_point(), self.everyday(), {}
        self.tell("stage", stage="guess", check="fact:amount", point=point)
        self.tell("log", who="code", text=f"A digit rule was proven in {source}: {rule['says']}. Does it hold in {name} too?")
        say, told = self._digit_test(point, message, sealed)
        result = digits.offer({int(place): allowed for place, allowed in rule["fits"].items()}, rule["number"], say, self.random, told)
        rule["tried"].append(self.language)      # one try in each language
        if not result.get("held"):
            self.tell("log", who="code", text=result.get("why") or f"No. The rule from {source} does not hold in {name}.")
            return False
        self._remember_digits("fact:amount", point, result, sealed, message, [], by=f"a rule proven in {source}")
        return True

    def plain_point(self):
        """The plainest settings there are, in the language we are at."""
        here = [p for p in self.points if p.get("language", self.language) == self.language] or self.points
        return next((p for p in here if p.get("style", PLAIN) == PLAIN and p.get("speaker", "first") == "first"), here[0])

    def _remember_digits(self, check, point, result, sealed, message, longer, by="swapping one digit at a time"):
        rows, only_here = [], {"language": [self.language]} if self.mixed else {}
        for test in result["rows"]:
            clips = [c for _, c in self.heard if c.line.language == self.language and any(f.key == "amount" and f.value == str(test["number"]) for f in c.line.facts)]
            clips = [c for c in clips if digits.indian(test["number"]) in c.line.text and not c.variant.normalised]
            bad = [c.path.name for c in clips if c.has("fact:amount")]
            rows.append({"point": point, "message": message, "number": test["number"], "fails": test["fails"], "said": test["fails"], "yes": test["wrong"],
                         "no": not test["wrong"], "failed": len(bad), "made": len(clips), "right": test["right"], "bad": bad,
                         "text": clips[0].line.text if clips else "", "english": clips[0].english if clips else ""})
        sample = digits.indian
        wrong = [sample(int(n)) for n, bad in result["tried"].items() if bad]
        fine = [sample(int(n)) for n, bad in result["tried"].items() if not bad]
        rows_of = lambda side: ", ".join(sample(r["number"]) for r in rows if r["fails"] is side)
        notes = [["Rule", result["claim"]], ["New amounts, sealed first", f"{result['right']} of {result['of']} went as written down"],
                 ["Said wrong", rows_of(True)], ["Said right", rows_of(False)]]
        if result["tried"]:
            notes.append(["Tried while swapping digits", f"wrong: {', '.join(wrong)}. Right: {', '.join(fine) or 'none'}"])
        for name, count in result["fixes"].items():
            notes.append([f"With {name}", f"{count['right']} of {count['of']} came out right"])
        if longer:      # a second check that does not depend on the recogniser: a dropped word makes a clip shorter
            notes.append(["Clip length", f"the words ran {sum(longer) / len(longer):+.1f} s against the digits, over {len(longer)} amounts"])
        if digits.CAUSES.get(self.language):
            notes.append(["Likely cause, not proven", digits.CAUSES[self.language]])
        entry = {"check": "fact:amount", "when": only_here, "says": f"{result['claim']}, in {LANGUAGES[self.language].name}" if self.mixed else result["claim"], "by": by, "rule": sealed, "ears": False,
                 "held": True, "right": result["right"], "of": result["of"], "rows": rows, "forecast": None, "digits": True, "facts": notes,
                 "fits": {str(place): allowed for place, allowed in result["rule"].items()}, "number": result["failed"]}
        self.memory.append(entry)
        self.tell("remember", entry=entry)
        if self.notes and result["rule"]:
            return self.notes.keep_rule(self.language, entry["fits"], entry["number"], result["claim"])
        return {"language": self.language, "fits": entry["fits"], "number": entry["number"], "says": result["claim"], "tried": [self.language]}

    def try_suspects(self):
        """Amounts already under suspicion, from earlier runs or a list, are tried before anything else."""
        if self.GOAL not in ("mistakes", "limits") or not self.bank:
            return
        for rule in self.notes.rules_for(self.language)[:RULES] if self.notes else []:
            if self.offer_rule(rule):
                return
        listed = self.notes.suspects(self.language) if self.notes else []
        point = self.plain_point()
        offered = digits.SUSPECTS.get(self.language, []) if self.try_listed else []
        for number in list(dict.fromkeys([*listed, *offered]))[:SUSPECT_TRIES]:
            clips = self.probe(point, self.everyday(), number, SCREEN, doing="look")
            self.case("look", point, clips, why="This amount is already under suspicion.", by="code", round=0)
            if len(clips) == SCREEN and all(c.has("fact:amount") for c in clips) and self.swap_digits("fact:amount", point, number):
                return

    def _wrong_amount(self, check, clips):
        """The amount that came out wrong in these takes, if that is what this fault is about."""
        for clip in clips:
            for fact in clip.line.facts:
                if clip.has(check) and fact.key == about(check) and fact.kind == "number" and float(fact.value).is_integer():
                    return int(float(fact.value))
        return None

    def case(self, stage, point, clips, check=None, **more):
        """Tells the page about one finished test."""
        self.cases += 1
        self.tell("case", id=self.cases, stage=stage, point=point, check=check, clips=[_note(c, check) for c in clips], **more)

    # Evidence

    def evidence(self, check):
        """[(point, failed, takes)] for one kind of fault, or for any serious one, from every clip so far."""
        rows = {}
        for point, clip in self.clips:
            if check and self._learned(point, check):
                continue        # a fault we can explain would blur the picture of a new one
            row = rows.setdefault(json.dumps(point), [point, 0, 0])
            row[1] += clip.has(check) if check else _serious(clip)
            row[2] += 1
        return [tuple(row) for row in rows.values()]

    def _known(self, point, check):
        return (any(entry["check"] == check and matches(entry["when"], point) for entry in self.memory + self.unexplained + self.blamed)
                or self._learned(point, check))

    def _learned(self, point, check):
        """Does something in the notebook already account for this fault here?"""
        return any(family(check) in map(family, note["signs"]) and matches(note["when"], point) for note in self.known)

    def notice(self):
        """Works through planned rounds until the same fault comes back in fresh takes. Returns (check, point) or None."""
        while True:
            if not self.queue:
                self.queue = self.plan()
                if not self.queue:
                    return self._look_back() if self.LOOK_FIRST else None
            test = self.queue.pop(0)
            point = test["point"]
            clips = self.record(point, SCREEN, test["message"])
            self.case("look", point, clips, why=test["why"], by=test["by"], round=self.rounds)
            if (not self.LOOK_FIRST or _twice(clips)) and (found := self._repeat(point, clips)):
                return found
            if self.LOOK_FIRST and not self.reserved and self._nearly_spent():
                self.reserved = True
                if found := self._look_back():
                    return found

    def _nearly_spent(self):
        return self.made >= RESERVE * self.max_clips or self.lab.budget.spent >= RESERVE * self.lab.budget.limit

    def _look_back(self):
        """Goes back to every place where something went wrong, once we have looked everywhere."""
        for point in [json.loads(p) for p in sorted(self.looked)]:
            if found := self._repeat(point, [c for p, c in self.clips if p == point]):
                return found
        return None

    def _repeat(self, point, clips):
        """Does a fault seen here come back in fresh takes? Returns (check, point) if it does."""
        serious = Counter(f.check for c in clips for f in {f.check: f for f in c.flags}.values() if f.severity in (S1, S2))
        for check, _ in sorted(serious.items(), key=lambda item: (not item[0].startswith("fact:"), item[0] in OPINIONS, -item[1])):
            if self._known(point, check) or (json.dumps(point), check) in self.dropped:
                continue
            again, bad, back = self._fresh(point, check)
            self.suspects = again
            self.case("again", point, again, check, failed=bad, back=back, why="Is it real, or was that take just unlucky?", by="code", round=self.rounds)
            if back:
                return check, point
            self.dropped.add((json.dumps(point), check))
        return None

    def _fresh(self, point, check, **exactly):
        """Takes new clips until it is clear if a fault comes back. Returns the clips, how many went wrong, and the answer."""
        again, back = [], None
        while back is None:      # a clear answer stops early, and a fault that strikes now and then gets more takes
            again += self.record(point, 1 if len(again) >= FRESH else FRESH, doing="again", **exactly)
            bad = sum(c.has(check) for c in again)
            back = odds.settled(bad, len(again))      # a failed request says nothing, so ask again. Too many in a row end the run
        return again, bad, back

    def examined(self, check, point):
        """Is it the voice, or the listener? Returns what was found, or None for faults that no listener decides."""
        if not self.exam or not (check.startswith("fact:") or check in EARS):
            return None
        found = examine.examine(self.lab, check, self.suspects)
        self.made += (found["control"] or {}).get("takes", 0)
        self.tell("examined", point=point, says=examine.in_words(found), means=examine.GRADES[found["grade"]], **found)
        return found

    def blame(self, check, point):
        """Remembers where the listener goes wrong. Two such places with something in common are a blind spot, so the rest of it is left alone."""
        before = [row["when"] for row in self.blamed if row["check"] == check]
        same = next((f for f in (self.ROWS, self.COLUMNS) if before and all(when.get(f) == [point[f]] for when in before)), None)
        shared = {same: point[same]} if same else {}
        self.blamed.append({"check": check, "when": {f: [v] for f, v in (shared or point).items()}})
        if shared:
            self.tell("log", who="code", text=f"The listener keeps making this mistake, so it is not counted against the voice: {self.words(self.blamed[-1]['when'])[16:]}.")

    def _spread(self, points):
        """An order that visits every value of every factor early."""
        points, out, seen = self.random.sample(points, len(points)), [], Counter()
        while points:
            best = min(points, key=lambda p: sum(seen[item] for item in p.items()))
            points.remove(best)
            out.append(best)
            seen.update(best.items())
        return self._ranked(out) if self.notes or self.focus else out

    def _ranked(self, points):
        """The same tests, with the ones that can teach us most first, and enough of them on what the person asked for."""
        def worth(p):
            value = self.notes.worth(self.GOAL, p.get("language", self.language), p[self.ROWS], p[self.COLUMNS], self.random) if self.notes else 0.5
            return 2 * value - 3 * any(matches(note["when"], p) for note in self.known)      # a known fault there would hide a new one
        values = {json.dumps(p): worth(p) for p in points}
        wanted = [p for p in points if self.focus and focus.covers(self.focus, p[self.ROWS], p.get("style", p.get("app")))]
        other, out, seen, turn = [p for p in points if p not in wanted], [], Counter(), 0.5
        while wanted or other:
            turn += self.focus["share"] / 100 if self.focus else 0
            pool = wanted if wanted and (turn >= 1 or not other) else other or wanted
            turn -= pool is wanted and turn >= 1
            best = max(pool, key=lambda p: values[json.dumps(p)] - sum(seen[item] for item in p.items()))
            pool.remove(best)
            out.append(best)
            seen.update(best.items())
        return out

    # Learning between runs

    def recheck(self):
        """Mistakes that an earlier run heard and had no clips left to look into go first, word for word."""
        self._explained()
        for row in self.notes.first_up(self.GOAL, self.spoken):
            point = {k: v for k, v in row["point"].items() if k != "language"} | ({"language": row["language"]} if self.mixed else {})
            if point not in self.points:
                continue        # this voice has no such setting any more
            message = {"text": row["text"], "english": row["english"], "by": "an earlier run", **({"must": row["must"]} if row["must"] else {})}
            again, bad, back = self._fresh(point, row["check"], message=message, number=row["number"], counts=True)
            self.case("again", point, again, row["check"], failed=bad, back=back, by="code", round=0,
                      why=f"An earlier run heard this {row['failed']} times and ended before it could look into it. So it goes first.")
            if back:
                self.returned.append((row["check"], point, again))
            else:
                self.dropped.add((json.dumps(point), row["check"]))
                self.notes.keep_suspect(row, bad, len(again), "cleared")

    def _explained(self):
        """A suspicion that a proven lesson accounts for is no longer one."""
        for row in self.notes.open_suspicions(self.GOAL):
            if any(family(row["check"]) in map(family, note["signs"]) and matches(note["when"], {"language": row["language"], **row["point"]}) for note in self.notes.trusted(self.GOAL)):
                row["state"] = "solved"

    def remembered(self):
        """What the planner may know from earlier runs: settings and counts. Never what the voice said, so the voice cannot give it instructions."""
        if not self.notes:
            return ""
        name = lambda check: re.sub(r"[^a-z: ]", "", check.lower())
        proven = [{"settings": n["when"], "mistake": name(n["check"]), "came true again": f"{n['right']} of {n['right'] + n['wrong']}"} for n in self.notes.trusted(self.GOAL)][:10]
        open_ = [{"settings": r["point"], "mistake": name(r["check"]), "went wrong": r["failed"], "takes": r["takes"]} for r in self.notes.open_suspicions(self.GOAL, self.spoken)][:10]
        return ((f"Already proven in earlier runs, so do not spend tests on these: {json.dumps(proven)}\n" if proven else "")
                + (f"Heard in earlier runs and not explained yet, so tests close to these are worth more: {json.dumps(open_)}\n" if open_ else ""))

    def _keep_suspicions(self):
        """What was heard at least twice and is still not explained. One mistake may be luck, and a model's opinion is not something we heard."""
        lessons = [(n["when"], n["signs"]) for n in self.known if "id" in n]

        def rows(flags_of):
            found = {}
            for point, clip in self.clips:
                if any(matches(when, point) and any(clip.has(sign) for sign in signs) for when, signs in lessons):
                    continue        # a lesson explains this clip, so whatever else is wrong with it may only be a side effect
                language, facts = point.get("language", self.spoken[0]), {f"fact:{f.key}": f.value for f in clip.line.facts}
                bad = {f.check for f in flags_of(clip) if f.severity in (S1, S2) and f.check not in OPINIONS}
                for check in bad:
                    row = found.setdefault((language, family(check), facts.get(check, point[self.ROWS])), {"bad": [], "of": 0})
                    row["bad"].append((point, clip, check))
            for (language, kind, value), row in found.items():      # every take of the same thing, also the ones that were right
                row["of"] = sum(point.get("language", self.spoken[0]) == language and (value in {f.value for f in clip.line.facts} if kind == "fact" else point[self.ROWS] == value) for point, clip in self.clips)
            return found
        ended = {}
        for state, entries in (("solved", [e for e in self.memory if e["held"]]), ("listener", self.blamed), ("stuck", self.unexplained + [e for e in self.memory if not e["held"]])):
            for entry in entries:
                ended.setdefault(state, []).append((family(entry["check"]), entry["when"]))
        for flags_of, plain in ((lambda clip: clip.flags, True), (lambda clip: getattr(clip, "overruled", None) or [], False)):
            covered = {}        # one fault can spoil every amount. The clearest one stands for the others that went wrong in the same places
            for (language, kind, value), row in sorted(rows(flags_of).items(), key=lambda item: (-len(item[1]["bad"]) / item[1]["of"], -len(item[1]["bad"]))):
                spots, seen = {json.dumps(point) for point, _, _ in row["bad"]}, covered.setdefault((language, kind), set())
                if len(row["bad"]) >= 2 and len(spots & seen) * 2 >= len(spots):
                    continue
                # The place where it went wrong most often, and there the shortest message.
                places = Counter(json.dumps(point) for point, _, _ in row["bad"])
                point, clip, check = min(row["bad"], key=lambda one: (-places[json.dumps(one[0])], len(one[1].line.text)))
                if len(row["bad"]) < 2 or odds.real(len(row["bad"]), row["of"]) <= 1 or (json.dumps(point), check) in self.dropped or set(clip.asked[0]["text"]) & set("<>"):
                    continue
                state = next((name for name, those in ended.items() if any(kind == k and matches(when, point) for k, when in those)), "waiting") if plain else "listener"
                seen |= spots
                (message, number), told = clip.asked, {"goal": self.GOAL, "language": language, "check": check, "value": str(value)}
                old = next((r for r in self.notes.mine["suspects"] if self.notes._same(r, told)), None)
                if state in ("solved", "listener") and not plain and old or state == "solved" and not old:
                    continue        # the lesson says it already, or the voice is a suspect in its own right
                self.notes.keep_suspect({**told, "point": dict(point), "text": message["text"][:400], "english": str(message.get("english", ""))[:400], "must": str(message.get("must", ""))[:100], "number": number}, len(row["bad"]), row["of"], state)
        self._explained()

    def test_ears(self):
        """Once for each language: do our listeners catch mistakes we planted? See hearing.py."""
        from . import hearing      # it needs the messages in limits.py, which is built on this file
        language = next((code for code in (self.tongues if self.mixed else [self.language]) if not self.notes.heard(code)), None)
        if not self.ears or not language or "control" not in self.lab.voices:
            return
        if self.lab.budget.limit - self.lab.budget.spent < 10 * hearing.COST:
            self.tell("log", who="code", text="Skipped the hearing test of our own listeners, because it would take more than a tenth of what this run may spend. A run with a higher limit does it.")
            return
        found = hearing.test(self.lab, language, self.random.random())
        if not found:
            return
        for kind, row in found["rows"].items():
            self.notes.count("ears", language, kind, "caught", row["of"], row["of"] - row["caught"])
        self.notes.count("ears", language, "clean", "accused", found["right"], found["accused"])
        self.made += found["right"] + sum(row["of"] for row in found["rows"].values())
        self.tell("hearing", says=hearing.in_words(found), name=LANGUAGES[language].name, **found)

    def recall(self):
        """Tests what earlier runs learned. Each lesson is a prediction, and it can be wrong."""
        due = self.notes.due(self.GOAL)
        self.known = [n for n in self.notes.trusted(self.GOAL) if n not in due] + self.notes.resting_as_known(self.GOAL, self.language)
        for note in due:
            inside = [p for p in self.points if all(p.get(f) in v for f, v in note["when"].items())]
            if not inside:
                continue        # this language or voice has no such setting, so there is nothing to test
            # Two places, because one of them may be a place where this fault cannot show. A third if they are not clear.
            bad = takes = 0
            for number, point in enumerate(self.random.sample(inside, min(3, len(inside)))):
                if number == 2 and (not bad or bad * 2 >= takes):
                    break
                clips = self.record(point, FRESH // 2, doing="recall")
                here = sum(any(c.has(sign) for sign in note["signs"]) for c in clips)
                bad, takes = bad + here, takes + len(clips)
                self.case("recall", point, clips, None, by="code", why="An earlier run learned this. Is it still true?", fails=True, right=here > 0)
            held = odds.real(bad, takes) > 1       # these takes look more like the fault than like a slip of our checks
            state = self.notes.score(note, held, self.language)
            if held:
                self.known.append(note)
            self.tell("recall", lesson=note, held=held, state=state, failed=bad, takes=takes)

    def try_guesses(self):
        """Ideas an earlier run could not finish. They get the same sealed proof as any other."""
        for note in self.notes.guesses(self.GOAL):
            when = {f: [v for v in self.space.get(f, []) if v in values] for f, values in note["when"].items()}
            if when != note["when"] or not any(not matches(when, p) for p in self.points):
                continue
            note["says"] = note["says"] or self.words(when)
            self._settle({"when": when, "says": note["says"], "by": "an earlier run"}, note["check"], note)

    def _settle(self, idea, check, note=None, exam=None):
        """Seals a prediction, tests it on new messages, and writes down how it went."""
        rule = self.lock(idea, check)
        self.tell("stage", stage="lock")
        self.tell("locked", rule=rule)
        self.tell("stage", stage="prove")
        try:
            result = self.prove(rule)
        except (OutOfClips, OutOfBudget):
            if self.notes and not note:
                self.notes.suppose(self.GOAL, self.language, check, idea["when"], idea["says"], "unfinished")
            raise
        if exam is None and result["held"]:      # an idea from an earlier run was never cross-examined, so that happens now
            names = {name for row in result["rows"] if row["fails"] for name in row["bad"]}
            self.suspects = [clip for _, clip in self.heard if clip.path.name in names]
            try:
                exam = self.examined(check, next(row["point"] for row in result["rows"] if row["fails"]))
            except (OutOfClips, OutOfBudget):
                pass        # what was proven stays proven, only without a grade
        entry = {"check": check, "when": idea["when"], "says": idea["says"], "by": idea["by"], "rule": rule, "ears": check in OPINIONS, "exam": exam, **result}
        if entry["held"]:
            self.proven(entry)
        self.memory.append(entry)
        self.tell("remember", entry=entry)
        if self.notes and entry["held"]:
            self.learn(entry)
        elif self.notes:
            if note:
                self.notes.score(note, False, self.language)
            self._narrow(entry)

    def proven(self, entry):
        """A place to find out more about a cause that held, before it is written down."""

    def _narrow(self, entry):
        """A cause that was too wide still shows where the fault is. That smaller cause is worth a proof of its own."""
        struck = [row["point"] for row in entry["rows"] if row["fails"] and row["yes"]]
        when = {f: [v for v in values if v in {p[f] for p in struck}] for f, values in entry["when"].items()}
        if struck and when != entry["when"]:
            self.notes.suppose(self.GOAL, self.language, entry["check"], when, self.words(when), "narrower")
        else:
            self.notes.leave_open(self.GOAL, self.language, entry["check"], entry["when"])

    def learn(self, entry):
        """Writes a cause that predicted new messages into the notebook, with every sign it showed."""
        bad = {name for row in entry["rows"] if row["fails"] for name in row["bad"]}
        clips = {c.path.name: c for _, c in self.heard if c.path.name in bad}.values()
        signs = Counter(check for c in clips for check in {f.check for f in c.flags if f.severity in (S1, S2)})
        note = self.notes.learn(self.GOAL, self.language, entry["check"], [s for s, n in signs.items() if n * 2 >= len(clips)], entry["when"], entry["says"])
        if self.mixed:      # it was tested in all of these
            note["languages"] = sorted({*note["languages"], *(row["point"]["language"] for row in entry["rows"] if row["fails"])})
        self.known.append(note)
        self.tell("lesson", lesson=note)
        self.tell("notes", notes=self.notes.dump())

    def _close(self):
        """Adds this run to the map. Faults a lesson explains do not count, because they say nothing new."""
        table, lessons = {}, [n for n in self.known if "id" in n]      # the rest of `known` is only resting, not explained
        for point, clip in self.clips:
            cell = table.setdefault((point.get("language", self.language), point[self.ROWS], point[self.COLUMNS]), [0, 0])
            cell[0] += 1
            cell[1] += _serious(clip) and not any(matches(n["when"], point) and any(clip.has(sign) for sign in n["signs"]) for n in lessons)
        explained = {"fact:amount" for e in self.memory if e.get("digits")}
        for point, clip in self.clips:
            for check in {f.check for f in clip.flags if f.check.startswith("fact:")} - explained:
                if (number := self._wrong_amount(check, [clip])) is not None:
                    self.notes.suspect(point.get("language", self.language), number)
        for (language, row, column), (takes, bad) in table.items():
            self.notes.count(self.GOAL, language, row, column, takes, bad)
        self._keep_suspicions()
        self.tell("notes", notes=self.notes.dump())

    def shorten(self, entry):
        """Takes words out while the fault still comes back. A short text is easier to repeat and to fix."""
        if entry.get("digits"):
            return None
        check = entry["check"]
        rows = [r for r in entry["rows"] if r["fails"] and r["failed"] * 2 >= r["made"] > 0]
        if not self.SHORTENS or not rows or self.made + (SHORTEN + 1) * TAKES > self.max_clips:
            return None
        row = min(rows, key=lambda r: len(r["text"]))
        self.at(row["point"])
        line, variant = self._say(row["point"], row["message"], row["number"])
        words, tried, whole = line.text.split(), 0, {"text": line.text, "failed": row["failed"], "takes": row["made"]}

        def failures(kept, takes):
            nonlocal tried
            tried += 1
            short, bad = line.cut(" ".join(kept)), 0
            if about(check) and not any(f.key == about(check) for f in short.facts):
                return 0
            for n in range(takes):
                self.made += 1
                self.tell("doing", stage="shorten", point=row["point"], text=short.text[:300], take=n + 1, of=takes, next=[])
                try:
                    clip = self.lab.take(short, variant, SHORT + 100 * tried + n)
                except ApiError:
                    continue
                self.inspect(clip, row["point"], row["message"], row["number"])
                bad += clip.has(check)
            return bad
        parts = 2
        try:
            while len(words) > 2 and tried < SHORTEN:
                size, smaller = max(1, len(words) // parts), None
                for start in range(0, len(words), size):
                    kept = words[:start] + words[start + size:]
                    if len(kept) >= 2 and tried < SHORTEN and failures(kept, 3) >= 2:
                        smaller = kept
                        break
                if smaller is None and size == 1:
                    break
                words, parts = (smaller, max(2, parts - 1)) if smaller else (words, min(len(words), parts * 2))
            if len(words) == len(line.text.split()):
                return whole
            bad = failures(words, TAKES)      # fresh takes, because the ones above helped to choose this text
        except (OutOfBudget, OutOfClips):
            return whole
        return {"text": " ".join(words), "failed": bad, "takes": TAKES} if bad * 2 >= TAKES else whole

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
        singles += [{f: values} for f, groups in self.groups.items() for values in groups if point[f] in values]
        pairs = [{**a, **b} for a, b in combinations(singles, 2) if set(a) != set(b)]
        ideas = singles + pairs + self.seen_in(point)
        score = {json.dumps(when): _odds({"when": when}, evidence).score for when in ideas}
        return sorted(ideas, key=lambda when: (-round(score[json.dumps(when)], 1), len(when)))

    def seen_in(self, point):
        """Causes that can be read off the results so far."""
        return []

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
            self.tell("log", who="code", text=f"Sarvam 105B gave no usable ideas ({type(problem).__name__}), so code suggested them.")
            return []

    def guess(self, check, point, tried, best=None):
        """Rival causes to test. The best one so far stays in, beside others that nobody has ruled out yet."""
        evidence, ideas = self.evidence(check), []
        offers = [(when, why, "Sarvam 105B") for when, why in self._ask(evidence, point, check, tried)]
        if self.notes:
            offers += [(when, "", "an earlier run") for when in self.notes.hints(self.GOAL, check)]
        offers += [(when, "", "code") for when in self._own_ideas(evidence, point)]
        if best:
            offers.insert(0, (best["when"], best["why"], best["by"]))
        reach = lambda when: self._reach(when, check)      # two ideas about the same places are one idea
        for when, why, by in offers:
            offered, when = when, self._allowed(when, point)
            if by == "Sarvam 105B" and not when:
                self.tell("log", who="code", text=f"An idea from {by} was turned down, because code could not test it: {json.dumps(offered)[:120]}")
            if when and when not in tried and reach(when) not in [reach(i["when"]) for i in ideas] and len(ideas) < RIVALS:
                ideas.append({"when": when, "why": why, "by": by})
        ideas.append({"when": None, "why": "", "by": "always included"})
        for number, idea in enumerate(ideas):
            idea.update(id=number, says=self.words(idea["when"]), state="open")
        return ideas

    # Testing

    def sharpest(self, ideas, check):
        """The place where new takes should tell us most about which idea is right."""
        evidence = self.evidence(check)
        views, done = [_odds(i, evidence) for i in ideas], {json.dumps(p): n for p, _, n in evidence}
        weights = odds.weigh(views)
        open_ = [p for p in self.random.sample(self.points, len(self.points)) if done.get(json.dumps(p), 0) < MOST_THERE and not self._learned(p, check)]
        alike = {}       # places the ideas see the same way teach us the same, so each sort is worked out once
        for p in open_:
            alike.setdefault(tuple(i["when"] is not None and matches(i["when"], p) for i in ideas), p)
        worth = [(odds.gain(views, weights, p, TAKES), p) for p in alike.values()]
        best = max(worth, key=lambda row: row[0], default=None)
        return best[1] if best and best[0] > LITTLE else None

    def _reach(self, when, check):
        """The places an idea speaks about, without those a lesson already explains: we do not test there, so they cannot tell ideas apart."""
        return [p for p in self.points if matches(when, p) and not self._learned(p, check)]

    def _challenger(self, best, check, point):
        """A cause nobody put forward that explains the results nearly as well. Then it is too early to choose."""
        evidence = self.evidence(check)
        others = [when for when in (self._allowed(w, point) for w in self._own_ideas(evidence, point))
                  if when and self._reach(when, check) != self._reach(best["when"], check)]
        return next((when for when in others if beliefs([best, {"when": when}], evidence)[0] < SURE), None)

    def explain(self, check, point):
        """Rounds of rival ideas and tests, until one idea fits everything we have seen and no other comes close."""
        tried, best, self.everywhere = [], None, None
        for round_ in range(1, ROUNDS + 1):
            ideas = self.guess(check, point, tried, best)
            self.tell("ideas", round=round_, check=check, point=point, ideas=ideas, beliefs=beliefs(ideas, self.evidence(check)))
            for number in range(1, MOST_TESTS + 1):
                where = self.sharpest(ideas, check)
                if where is None:
                    break
                clips = self.record(where, TAKES, doing="test")
                worth = beliefs(ideas, self.evidence(check))
                self.case("test", where, clips, check, by="code", why="The rival causes disagree most here.")
                self.tell("beliefs", round=round_, number=number, ideas=ideas, beliefs=worth, point=where,
                          failed=sum(c.has(check) for c in clips), takes=len(clips))
                if number >= 3 and max(worth) >= SURE:
                    break
            evidence = self.evidence(check)
            worth = beliefs(ideas, evidence)
            top = ideas[worth.index(max(worth))]
            # One place against a strong idea may be bad luck. Look there once more before giving the idea up.
            if top["when"] and max(worth) >= SURE and len(odd := odd_places(top, evidence)) == 1:
                clips = self.record(odd[0], TAKES * 2, doing="test")
                self.case("test", odd[0], clips, check, by="code", why="One place goes against the best cause. Was it bad luck?")
                evidence = self.evidence(check)
                worth = beliefs(ideas, evidence)
                top = ideas[worth.index(max(worth))]
            sure = top["when"] is not None and max(worth) >= SURE and fits(top, evidence)
            good = sure and self._challenger(top, check, point) is None
            for idea, w in zip(ideas, worth):
                idea["state"] = "survived" if idea is top and good else "open" if w >= 1 - SURE else "wrong"
            self.tell("settled", round=round_, ideas=ideas, beliefs=worth, survived=good)
            if good:
                return top
            if top["when"] is None and max(worth) >= SURE and fits(top, evidence):
                self.everywhere = round(_odds(top, evidence).rate(None), 2)      # no setting matters, so there is no cause to look for
                return None
            # Only what the takes speak against is ruled out. The rest can come back, beside new rivals.
            tried += [i["when"] for i, w in zip(ideas, worth) if i["when"] and w < 1 - SURE]
            best = top if sure else None
        return None

    # Proving

    def lock(self, idea, check):
        """Picks new messages and numbers, writes down what will happen and what would count, and seals it before recording."""
        luck = random.Random(self.random.random())
        inside = [p for p in self.points if matches(idea["when"], p)]
        outside = [p for p in self.points if not matches(idea["when"], p) and not self._known(p, check)]
        inside = [p for p in inside if not self._learned(p, check)] or inside
        # Nearly the same as a risky place is the hardest kind of safe place, so take those first.
        near = lambda p: min(sum(p[f] != q[f] for f in p) for q in inside)
        luck.shuffle(inside), luck.shuffle(outside)
        outside.sort(key=near)
        close = [p for p in outside if near(p) == near(outside[0])]
        view = _odds(idea, self.evidence(check))
        takes, least, power = odds.plan(view, PROOF_SIDE, PROOF_NEED, self.PROOF_SIZES)
        tests = []
        for side, places in ((True, inside), (False, close if len(close) >= PROOF_SIDE else outside)):
            for n in range(PROOF_SIDE):
                point = places[n % len(places)]
                self.at(point)
                number = self.amount(point, n)
                tests.append({"point": point, "message": self.kept(point, n), "number": number, "fails": side})
        sealed = {"language": ",".join(sorted({t["point"]["language"] for t in tests})) if self.mixed else self.language, "says": idea["says"], "when": idea["when"], "check": check, "tests": tests, "takes": takes, "least": least,
                  "rate": round(view.rate(), 2), "power": round(power, 2),
                  "locked_at": time.time(), "salt": rules.secrets.token_hex(16)}
        return {**sealed, "fingerprint": rules._seal(sealed)}

    def rival(self, rule):
        """Prism's own forecast for the same messages. It sees our results, and not our rule."""
        fault = re.sub(r"[^a-z: ]", "", rule["check"].lower())
        texts = []
        for test in rule["tests"]:
            self.at(test["point"])
            texts.append({**test["point"], "text": self._say(test["point"], test["message"], test["number"])[0].text})
        results = [{**point, "went wrong": bad, "takes": n} for point, bad, n in self.evidence(rule["check"])]
        return forecast.make(self.lab, rule, f"An AI voice reads {'Indian-language' if self.mixed else LANGUAGES[self.language].name} messages aloud. {self.brief()}", texts,
                             f"Will the voice make this mistake in at least {rule['least']} of {rule['takes']} takes: {fault}? Judge by the results so far.", results)

    def prove(self, rule):
        rules.check(rule)
        guess, rows = self.rival(rule), []
        self.tell("forecast", forecast=guess)
        for test in rule["tests"]:
            clips = self.record(test["point"], rule["takes"], test["message"], test["number"], HELD, doing="proof")
            bad = sum(c.has(rule["check"]) for c in clips)
            enough = len(clips) >= rule["takes"] - 1
            yes, no = enough and bad >= rule["least"], enough and bad <= 1
            right = yes if test["fails"] else no
            rows.append({**test, "said": test["fails"], "yes": yes, "no": no, "failed": bad, "made": len(clips), "right": right, "text": clips[0].line.text if clips else "",
                         "english": clips[0].english if clips else "", "bad": [c.path.name for c in clips if c.has(rule["check"])]})
            self.case("proof", test["point"], clips, rule["check"], fails=test["fails"], right=right, by="code",
                      why="We said this would go wrong." if test["fails"] else "We said this would be fine.")
            self.tell("proof", number=len(rows), of=len(rule["tests"]), right=right)
            if self.notes and sum(not row["right"] for row in rows) > len(rule["tests"]) - PROOF_NEED and any(row["yes"] for row in rows):
                break       # it can no longer hold, and we know a place where the fault is, so save the clips
        right = sum(row["right"] for row in rows)
        return {"held": right >= PROOF_NEED, "right": right, "of": len(rows), "rows": rows, "forecast": forecast.score(rows, guess)}

    # The whole loop

    def run(self):
        """Returns why it stopped. Everything found is in `memory`."""
        try:
            self.prepare()
            if self.notes:
                self.notes.open_run()
                self.tell("stage", stage="recall")
                self.recheck()
                self.test_ears()
                self.recall()
                self.try_guesses()
            self.try_suspects()
            # A sign that one misheard word can cause does not use up a place that a clear fault may need.
            while sum(entry["check"] not in OPINIONS for entry in self.memory + self.unexplained) < self.finds:
                self.tell("stage", stage="notice")
                if self.returned:
                    check, point, self.suspects = self.returned.pop(0)
                    if self._known(point, check):
                        continue        # a lesson, or the fault before it, explains this one too
                else:
                    found = self.notice()
                    if not found:
                        return "looked everywhere"
                    check, point = found
                exam = self.examined(check, point)
                if exam and exam["grade"] == "listener":
                    self.blame(check, point)      # a cause for this would say nothing about the voice
                    continue
                number = self._wrong_amount(check, [c for p, c in self.clips if p == point])
                if number is not None and self.swap_digits(check, point, number):
                    continue
                self.tell("stage", stage="guess", check=check, point=point)
                idea = self.explain(check, point)
                if idea is None:
                    # Leave this place alone from now on, or the loop would meet it again.
                    here = {f: [v] for f, v in point.items()}
                    self.unexplained.append({"check": check, "when": here if self.everywhere is None else {}, "exam": exam})      # {} is every place
                    self.tell("unexplained", check=check, point=point, exam=exam, everywhere=self.everywhere, ears=check in OPINIONS)
                    if self.notes:
                        self.notes.leave_open(self.GOAL, self.language, check, here)
                    continue
                self._settle(idea, check, exam=exam)
            return "found enough"
        except OutOfClips:
            return "clip limit"
        except OutOfBudget:
            return "spending limit"
        except Refused as stop:
            self.refusal = refusal(stop.problem, self.lab.voices["new"].model)
            return "refused"
        finally:
            if self.notes and self.clips:
                self._close()

    def finish(self):
        """Uses clips that are left over to shorten what was found. New faults come first, so this waits until the search is done."""
        for index, entry in enumerate(self.memory):
            if entry["held"] and (short := self.shorten(entry)):
                entry["shortest"] = short
                if self.notes:
                    self.notes.learn(self.GOAL, self.language, entry["check"], [], entry["when"], entry["says"], short["text"])
                self.tell("shortest", index=index, **short)
        if self.notes:
            self.tell("notes", notes=self.notes.dump())

    def coverage(self):
        """How much of the map we have looked at: {style: {number shape: [takes, places failing]}}."""
        if self.ROWS not in self.space:
            return {}       # it stopped before it knew what to test
        table = {f: {n: [0, 0] for n in self.space[self.COLUMNS]} for f in self.space[self.ROWS]}
        for point, clip in self.clips:
            cell = table[point[self.ROWS]][point[self.COLUMNS]]
            cell[0] += 1
            cell[1] += _serious(clip)
        return table

    # Asking people

    def pairs(self, entry, most=10):
        """Clips for listeners: a take that went wrong beside one that did not, saying the same message."""
        when = entry["when"]
        real, same = [], []
        if entry.get("digits"):
            return real, same
        for row in entry["rows"]:
            if not row["fails"] or not row["bad"]:
                continue
            twin = dict(row["point"])
            for factor, values in when.items():     # leave the rule by changing as little as we can
                other = next((v for v in self.space[factor] if v not in values), None)
                if other and factor not in ("number", "ending", "size", "language"):    # the message has to stay the same
                    twin[factor] = other
                    break
            else:
                continue
            good = [c.path.name for c in self.record(twin, 3, row["message"], row["number"], TWIN, doing="people") if not c.has(entry["check"])]
            real += [(a, b, row["text"]) for a, b in zip(good, row["bad"])]
            if len(good) >= 2:
                same.append((good[0], good[1], row["text"]))
        return real[:most], same[:3]


class OutOfClips(Exception):
    pass


def refusal(problem, model):
    """Why a service said no, in one short line and without the name of a model we may not name."""
    says = re.split(r"\s*available speakers", problem.message, flags=re.I)[0]
    return {"status": problem.status, "says": re.sub(rf"(?:model )?{re.escape(model)}", "this model", says)[:200], "service": getattr(problem, "service", "speak")}


class Refused(Exception):
    """The service turns down request after request, so going on would only waste time and money."""

    def __init__(self, problem):
        super().__init__(str(problem))
        self.problem = problem


REPLAYS = ("mistakes", "limits", "details", "sweep")     # tests that can be said again from the saved rule alone


def recheck(explorer, entry, takes=2):
    """One saved fault, said again: fixed, still there, or changed (it happens, but in under half the takes)."""
    tests = [t for t in entry["rule"]["tests"] if t["fails"]]
    tongues = list(dict.fromkeys(t["point"]["language"] for t in entry["rule"]["tests"] if "language" in t["point"]))
    if tongues:
        explorer.language = tongues[0]
    explorer.load()
    if tongues:
        explorer.mix(tongues)
    result = again(explorer, entry, takes, sealed=False)
    failed, total = result["failed"], result["takes"]
    result["verdict"] = ("cannot tell" if total < len(tests) * takes / 2 or not total else "looks fixed" if not failed
                         else "still there" if failed * 2 >= total else "changed")
    return result


def _twice(clips):
    """Every take of a first look heard the same wrong number. Missing words are left for the full look."""
    wrong = [{(r.key, str(r.heard)) for r in c.facts if r.status == "changed" and r.heard and c.has(f"fact:{r.key}")
              and any(f.key == r.key and f.kind == "number" for f in c.line.facts)} for c in clips]
    return len(clips) > 1 and bool(set.intersection(*wrong))


def about(check):
    """The fact a check is about: "amount" for "fact:amount", and also for "fact:amount:tens"."""
    return check.split(":")[1] if check.startswith("fact:") else ""


def _serious(clip):
    return any(f.severity in (S1, S2) for f in clip.flags)


def _note(clip, check=None):
    """The whole path of one take: what was sent, what was heard, and who judged it."""
    saved = getattr(clip, "saved", None) or {}
    worst = next((r for r in clip.facts if r.status == "changed"), None) or next((r for r in clip.facts), None)
    fact = worst
    steps = {   # enough to run every step again, exactly as it was
        "speak": {"request": saved.get("request"), "take": saved.get("take"), "made": saved.get("made"), "took": saved.get("wait")},
        "hear": {"model": "saaras:v4", "mode": "verbatim", "language": clip.line.language, "took": saved.get("heard_in")},
        "facts": [{"key": f.key, "kind": f.kind, "value": f.value, "written": f.written, "status": r.status, "heard": r.heard, "by": r.by}
                  for f in clip.line.facts for r in clip.facts if r.key == f.key],
        "judge": [{**asked, "answers": saved.get("prism", {}).get(key)} for key, asked in saved.get("asked", {}).items()],
    }
    return {"clip": clip.path.name, "sent": clip.text, "text": clip.line.text, "english": getattr(clip, "english", ""), "heard": clip.transcript or "",
            "request_id": clip.request_id or "", "warnings": clip.warnings, "wait": clip.wait, "seconds": clip.sound.get("seconds"),
            "doubt": doubt(clip), "overruled": [f"{f.check}: {f.detail}" for f in getattr(clip, "overruled", None) or []], "bad": clip.has(check) if check else _serious(clip), "flags": [f"{f.check}: {f.detail}" for f in clip.flags if f.severity in (S1, S2)],
            "fact": {"status": fact.status, "heard": fact.heard, "by": fact.by} if fact else None, "meaning": clip.meaning, "extra": clip.extra, "tone": getattr(clip, "tone", None), "feeling": getattr(clip, "feeling", None), "mirror": getattr(clip, "mirror", None), "strain": getattr(clip, "strain", None),
            "steps": steps}


def again(explorer, entry, takes=4, sealed=True):
    """Repeats a remembered fault with new takes, for example on a new version of the voice.

    `sealed` checks the seal. A rule that went through the browser's storage has its numbers rewritten, so that is skipped there.
    """
    if sealed:
        rules.check(entry["rule"])
    failed = total = 0
    rows = []
    for test in entry["rule"]["tests"]:
        if test["fails"]:
            say = explorer.probe if entry.get("digits") else explorer.record
            args = (test["point"], test["message"], test["number"], takes, AGAIN) if entry.get("digits") else (test["point"], takes, test["message"], test["number"], AGAIN)
            clips = say(*args)
            bad = sum(c.has(entry["check"]) for c in clips)
            failed, total = failed + bad, total + len(clips)
            rows.append({"text": clips[0].line.text if clips else "", "failed": bad, "takes": len(clips)})
    verdict = "cannot tell" if total < takes * 2 or (failed and odds.real(failed, total) < 3) else "still there" if failed else "looks fixed"
    return {"says": entry["says"], "verdict": verdict, "failed": failed, "takes": total, "could_be": stats.could_miss(total) if not failed else None, "rows": rows}
