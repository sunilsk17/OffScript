"""The tester. Tries things, gets suspicious, digs, and writes up only what comes back in fresh takes."""

import random
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, replace
from itertools import zip_longest

from . import checks, ideas, stats
from .budget import OutOfBudget
from .languages import LANGUAGES
from .lines import Fact, Line
from .report import wrong
from .sarvam import ApiError, NoAccess
from .variants import MOVES, NO_WORDS, SENTENCE_END, SETTINGS, Variant, between_words, every, without_words

FRESH = 1000        # take numbers from here on are never used for screening
SHRINK = 2000
FINAL = 3000
SERIOUS = (checks.S1, checks.S2)
OPINIONS = {"extra words", "different meaning"}   # one misheard word can cause these, so alone they prove little
MISHEARD = 0.03   # how often we allow the listener to get a word wrong
NO_MOVE = ("setting ignored:", "question sounds")     # we asked for a change and heard none
AGAINST_PLAIN = checks.NEEDS_PLAIN | {"customer text changed the voice", "feeling does not stop"}   # only exist next to a plain take
ON_ITS_OWN = "fails on the plain line"
EITHER_WAY = "also fails without the twist"


def _overlap(clips, others):
    """Are these mostly the same takes?"""
    return len({c.id for c in clips} & {c.id for c in others}) > max(len(clips), len(others)) / 2


def _refused(status):
    return 400 <= status < 500 and status not in (408, 429)


class OneAtATime:
    """Stands in for a thread pool where there are no threads, such as inside a web page."""

    def map(self, action, *items):
        return [action(*each) for each in zip(*items)]

    def shutdown(self, cancel_futures=False):
        pass


@dataclass
class Cell:
    line: object
    variant: object
    takes: int = 0        # tries, including requests that failed
    heard: int = 0        # clips we could check
    flagged: int = 0

    def traits(self):
        v = self.variant
        return [("family", v.family), ("name", v.family, v.name), ("language", self.line.language), ("voice", v.voice),
                *{("fact", f.kind) for f in self.line.facts}]


@dataclass
class Finding:
    check: str
    severity: str
    line: object
    variant: object
    failed: int
    takes: int
    control_failed: int = None
    control_takes: int = None
    verdict: str = ""
    chance: float = None
    holds: bool = None    # still stands after allowing for how many things we tested
    known: bool = False
    detail: str = ""
    meaning: str = ""     # the line in English, for the report
    compared: list = field(default_factory=list)   # (label, failed, takes)
    smallest: str = ""
    smallest_line: object = None
    smallest_failed: int = 0
    smallest_takes: int = 0
    clips: list = field(default_factory=list)          # failing takes
    control_clips: list = field(default_factory=list)
    signs: list = field(default_factory=list)          # other checks that fail on the same takes
    also: list = field(default_factory=list)

    @property
    def clear(self):
        """Too many failures for luck, looking at this one test alone. `holds` also allows for all the others."""
        return self.chance is not None and self.chance < 0.05

    @property
    def about_apps(self):
        """Untrusted text is mostly for the app to clean, so it is reported apart from model bugs."""
        return self.variant.family in ("untrusted", "attack")

    @property
    def coin_flip(self):
        """The same request sometimes works and sometimes fails, so one try would not show it."""
        return 0.2 <= self.failed / max(self.takes, 1) <= 0.8

    @property
    def workaround(self):
        """Something close to the original that did not fail once."""
        if self.failed / max(self.takes, 1) < 0.4:
            return None
        return next((label for label, k, n in self.compared if k == 0 and n >= 5 and not label.startswith("plain")), None)


class Agent:
    def __init__(self, lab, lines, main="new", baseline="flash", seed=0, max_takes=200, confirm=10,
                 depth=2, workers=3, new_lines=0, families=None, attack=False, log=print, on_finding=None):
        self.lab, self.lines, self.main, self.baseline = lab, list(lines), main, baseline
        self.seed, self.random = seed, random.Random(seed)
        self.max_takes, self.confirm, self.depth = max_takes, confirm, depth
        self.new_lines, self.families, self.attack, self.log = new_lines, families, attack, log
        self.on_finding = on_finding or (lambda found: None)
        self.pool = ThreadPoolExecutor(workers) if workers > 1 else OneAtATime()
        self.cells, self.findings, self.cleared, self.errors = [], [], [], []
        self.seen, self.dug = defaultdict(lambda: [0, 0]), Counter()
        self.settled, self.open = {}, {}   # suspicions by _key: how each one ended, and fresh results of those still open
        self.studied = set()               # kinds of fault already compared and shrunk
        self.started, self.clips, self.contract = set(), {}, []
        self.several = False    # does the clip we are looking into have more than one problem?
        self.stopped = "everything planned was tried"

    @property
    def unfinished(self):
        """Suspicions that money, time or a failed request left undecided: (check, line, label, failed, takes)."""
        return [(check, line.id, variant.label(), sum(results), len(results)) for line, variant, check, results in self.open.values()]

    # Planning

    def plan(self, lines=None):
        voice = self.lab.voices[self.main]
        wanted = [(line, every(line, voice, self.attack)) for line in lines or self.lines]
        if lines is None:
            wanted += [(line, [replace(v, family="long") for v in every(line, voice) if v.family in ("plain", "feeling")])
                       for line in self._joined()] + self._wordless(voice)
        for line, variants in wanted:
            if self.baseline in self.lab.voices:
                variants = variants + [Variant("plain", "plain", voice=self.baseline)]
            self.cells += [Cell(line, v) for v in variants if not self.families or v.family in self.families]
        return self.cells

    def _wordless(self, voice):
        """Lines that need no writer: nothing to say, and yes or no squeezed between sounds."""
        out = []
        for language in dict.fromkeys(line.language for line in self.lines):
            out.append((Line(f"nothing-{language}", language, NO_WORDS, checked=True), without_words(voice)))
            if language in LANGUAGES and voice.sounds:
                text = LANGUAGES[language].short
                words = [w.rstrip(".।") for w in SENTENCE_END.split(text)]
                facts = tuple(Fact(f"word '{w}'", "keep", w, (), w) for w in words)
                out.append((Line(f"words-{language}", language, text, facts, checked=language == "en-IN"), between_words(voice)))
        return out

    def _joined(self):
        """Longer requests made from several lines, kept short enough to write down in one go."""
        room, joined = min(self.lab.voices[self.main].max_chars - 40, 280), []
        for language in dict.fromkeys(line.language for line in self.lines):
            group, size = [], 0
            for line in (x for x in self.lines if x.language == language and x.facts):
                if size + len(line.text) + 1 > room:
                    break
                group, size = group + [line], size + len(line.text) + 1
            if len(group) > 1:
                merged = [replace(f, key=f"{x.id} {f.key}") for x in group for f in x.facts if f.kind != "keep"]
                joined.append(Line(f"long-{language}", language, " ".join(x.text for x in group), tuple(merged)))
        return joined

    def _score(self, cell):
        """Prefer what we have not tried, then what has looked shaky so far."""
        draws = []
        for trait in cell.traits():
            bad, total = self.seen[trait]
            draws.append(2.0 if not total else self.random.betavariate(1 + bad, 1 + total - bad))
        kinds = {f.kind for f in cell.line.facts}
        harm = 2.0 if kinds & {"number", "digits"} else 1.4 if kinds else 1.0
        if not self.seen["family", cell.variant.family][1]:
            harm *= 2  # try every kind of test once before going deep
        needs_plain = cell.variant.control() is not None and cell.line.id not in self.started
        cost = (1 + len(cell.line.text) * (1 + needs_plain) / 80) ** 0.5  # softened, or one-word lines always win
        return harm * sum(draws) / len(draws) / cost / (1 + cell.takes)

    def pick(self, count):
        open_cells = [c for c in self.cells if c.takes < self.depth]
        picked = []
        for _ in range(min(count, len(open_cells))):
            best = max((c for c in open_cells if c not in picked), key=self._score)
            picked.append(best)
            self.started.add(best.line.id)
        return picked

    # Telling the reader what is going on

    def _said(self, line, variant, again=False):
        """One attempt in plain words, such as: Said "Your EMI of..." with the angry feeling, again."""
        how = variant.in_words()
        if line.text == NO_WORDS:
            language = LANGUAGES[line.language].name if line.language in LANGUAGES else line.language
            who = "The older voice" if variant.voice != self.main else "The voice"
            return f"{who} got {language} text with no words{', ' * bool(how)}{how}{', again' * again}."
        who = "Said" if variant.voice == self.main else "The older voice said"
        text = line.text if len(line.text) <= 28 else line.text[:28].rsplit(" ", 1)[0].rstrip(" ,.") + "…"
        return f"{who} “{text}”{' ' * bool(how)}{how}{', again' * again}."

    def _tell(self, cell, clip, stopping):
        said = self._said(cell.line, cell.variant, cell.takes > 1)
        if not clip.flags:
            return self.log(f"{said} {'It made up nothing.' if cell.line.text == NO_WORDS else 'Sounds right.'}")
        new = [f for f in clip.flags if self._key(cell.line, cell.variant, f.check) not in self.settled]
        self.several = len(new) > 1
        then = "" if stopping else " Checking with fresh takes." if new else " We already checked that."
        self.log(f"{said} Suspicious: {' and '.join(dict.fromkeys(wrong(f.check) for f in clip.flags))}.{then}")

    def _dismiss(self, line, variant, check, failed, takes):
        self.cleared.append((check, line.id, variant.label(), failed, takes))
        problem = f"the problem ({wrong(check)})" if self.several else "the problem"
        self.log(f"Not a bug: {problem} " + (f"came back in only {failed} of {takes} fresh takes." if failed
                                             else f"did not come back in {takes} fresh takes."))

    def _announce(self, found):
        variant, control = found.variant, found.variant.control()
        how = (control if found.check.startswith(NO_MOVE) else variant).in_words()
        how = "" if variant.rule == "unmoved" or not how else f" when said {how}" if variant.rule in SETTINGS else f" {how}"
        against = " on the older voice" * (variant.voice != self.main)
        if found.control_takes:
            others = "of the same takes before the phone line" if variant.phone else f"plain ones {control.in_words()}".rstrip()
            against += f", and in {found.control_failed} of {found.control_takes} {others}"
        what = f"{wrong(found.check)} in {found.failed} of {found.takes} fresh takes{how}{against}."
        self.log(f"Problem found: {what}" if found.clear else f"Not sure: {what} That could be luck, so it is only noted as a weak sign.")

    # Taking and checking

    def look(self, line, variant, number, check=None):
        """One take with all its flags. Fetches the plain take too, unless the check we want can do without."""
        clip, control = self.lab.take(line, variant, number), variant.control()
        if control and (variant.rule or check is None or check in checks.NEEDS_PLAIN):
            twin = self.lab.take(line, control, number if number >= FRESH else 0)
            clip.flags += checks.twin_flags(clip, twin, variant.rule)
        self.clips[clip.id] = clip
        return clip

    def many(self, line, variant, start, count, check=None):
        return self._all([(line, variant, number) for number in range(start, start + count)], check)

    def _all(self, jobs, check, results=None):
        """Many takes, in this order. Each answer goes into `results` at once, so stopping halfway loses nothing."""
        def one(job):
            clip = self.look(*job, check)
            if results is not None and job[1] is jobs[0][1]:
                results.append(clip.has(check))
            return clip
        return list(self.pool.map(one, jobs))

    def run(self):
        if not self.cells:
            self.plan()
        try:
            if not self.families or "contract" in self.families:
                self.check_contract()
            asked = False
            while self.lab.made < self.max_takes:
                if self.new_lines and not asked and self.lab.made > self.max_takes / 3:
                    asked = True
                    self.invent()
                batch = self.pick(4)
                if not batch:
                    break
                clips = list(self.pool.map(self._screen, batch))
                heard = [(cell, clip) for cell, clip in zip(batch, clips) if clip and not isinstance(clip, Exception)]
                for cell, clip in heard:
                    self._note(cell, clip)
                stop = next((c for c in clips if isinstance(c, Exception)), None)
                for cell, clip in heard:
                    self._tell(cell, clip, stop)
                    if not stop:
                        self._follow(cell, clip)
                if stop:
                    raise stop
            else:
                self.stopped = f"reached {self.max_takes} new takes"
        except (OutOfBudget, NoAccess) as reason:
            self.stopped = str(reason)
        finally:
            self.pool.shutdown(cancel_futures=True)  # queued clips would still cost money
            self._settle()
        return self.findings

    def _settle(self):
        """Test many things and a few will look broken by luck. Mark which findings survive that."""
        compared = [f for f in self.findings if f.chance is not None]
        chances = [f.chance for f in compared] + [1.0] * len(self.cleared)
        kept = stats.hold_up(chances) if chances else set()
        for index, found in enumerate(compared):
            found.holds = index in kept
            if found.holds and found.check in OPINIONS and found.verdict == ON_ITS_OWN:
                misheard = 1 - (1 - MISHEARD) ** len(found.line.text.split())  # a long line has more words to mishear
                found.holds = stats.slips(found.failed, found.takes, misheard) < 0.05

    def _screen(self, cell):
        """One first take. Returns the clip, None if the request failed, or the reason we have to stop."""
        cell.takes += 1
        try:
            return self.look(cell.line, cell.variant, cell.takes - 1)
        except (OutOfBudget, NoAccess) as reason:
            return reason
        except ApiError as error:
            if cell.line.text == NO_WORDS and _refused(error.status):
                cell.heard += 1
                self.log(f"{self._said(cell.line, cell.variant)} The voice refused it, which is fine.")
            else:
                self.log(f"{self._said(cell.line, cell.variant)} The request failed, so there is nothing to check.")
                self.errors.append((cell.line.id, cell.variant.label(), str(error)))
            return None

    def _note(self, cell, clip):
        flags = clip.flags
        cell.heard += 1
        cell.flagged += bool(flags)
        for trait in cell.traits():
            self.seen[trait][0] += bool(flags)
            self.seen[trait][1] += 1
        for flag in flags:
            key = self._key(cell.line, cell.variant, flag.check)
            if key not in self.settled:
                self.open.setdefault(key, (cell.line, cell.variant, flag.check, []))

    def _follow(self, cell, clip):
        """Dig into each flag, worst first, unless an earlier finding already covers it."""
        explained, control = set(), cell.variant.control()
        for flag in sorted(clip.flags, key=lambda f: f.severity):
            found = None
            if flag.check not in explained:
                if control and flag.check not in checks.NEEDS_PLAIN and self._look_quietly(cell.line, control, 0, flag.check):
                    if self.settled.get(self._key(cell.line, control, flag.check)):
                        self.log("The plain line does this too, and we already found that.")
                    found = self.dig(cell.line, control, flag)  # the plain line fails too, so study that first
                found = found or self.dig(cell.line, cell.variant, flag)
            if found:
                explained.update([flag.check, *found.signs])
            if flag.check in explained:
                self.open.pop(self._key(cell.line, cell.variant, flag.check), None)

    def _look_quietly(self, line, variant, number, check):
        try:
            return self.look(line, variant, number).has(check)
        except ApiError:
            return False

    # Proving

    def _key(self, line, variant, check):
        """Two suspicions are the same if they send the same request and ask the same question about it."""
        return line.id, str(self.lab.body(line, variant)), variant.phone, variant.rule, check

    def _natural_changes(self, plain, rule=""):
        """How often two plain takes differ from each other by the same measure. Our noise level."""
        pairs = zip(plain, plain[1:] + plain[:1])
        return [{f.check for f in checks.twin_flags(a, b, rule)} for a, b in pairs]

    def count(self, line, variant, check, start, takes):
        clips = self.many(line, variant, start, takes, check)
        return sum(c.has(check) for c in clips), clips

    def dig(self, line, variant, flag):
        """Fresh takes only. The takes that made us suspicious are never counted."""
        key = self._key(line, variant, flag.check)
        if key in self.settled:
            return self.settled[key]
        group = (flag.check.split(":")[0], variant.family, variant.name, variant.voice, line.language)
        if self.dug[group] >= (2 if flag.severity in SERIOUS else 1):
            for finding in self.findings:
                if (finding.check.split(":")[0], finding.variant.family, finding.variant.name) == group[:3]:
                    finding.also.append(line.id)
                    self.log("This looks like a problem we already found, so it is noted there.")
                    return finding
            if self.dug[group] >= 4:
                self.log("Skipped: this kind of doubt has already come to nothing several times.")
                return None
        self.dug[group] += 1
        self.open.setdefault(key, (line, variant, flag.check, []))
        try:
            found = self._dig(line, variant, flag, self.open[key][3])
        except ApiError as error:
            self.errors.append((line.id, variant.label(), str(error)))
            return None
        self.settled[key] = found
        self.open.pop(key, None)
        return found

    def _dig(self, line, variant, flag, results):
        """Takes until it has failed twice, or has been clean too often to go on."""
        clips, failed = [], 0
        while failed < 2 and len(clips) < self.confirm and (failed or len(clips) < 4):
            step = min(4 if not clips else 3, self.confirm - len(clips))
            clips += self._all([(line, variant, FRESH + len(clips) + i) for i in range(step)], flag.check, results)
            failed = sum(c.has(flag.check) for c in clips)
        if failed < 2:
            self._dismiss(line, variant, flag.check, failed, len(clips))
            return None
        return self._weigh(line, variant, flag, clips, results)

    def _weigh(self, line, variant, flag, clips, results=None):
        """It came back. Is it the twist, or does the same line fail without it as well?"""
        control, plain = variant.control(), []
        rest = [(line, variant, FRESH + number) for number in range(len(clips), self.confirm)]
        others = [(line, control, FRESH + number) for number in range(self.confirm)] if control else []
        # Take turns, so a voice that gets better or worse during the run cannot look like the twist.
        jobs = [job for pair in zip_longest(rest, others) for job in pair if job]
        for job, clip in zip(jobs, self._all(jobs, flag.check, results if rest else None)):
            (plain if job[1] is control else clips).append(clip)
        flag = self._worst_sign(flag, [c for c in clips if c.has(flag.check)])
        bad = [c for c in clips if c.has(flag.check)]
        found = Finding(flag.check, flag.severity, line, variant, len(bad), len(clips), clips=bad, control_clips=plain,
                        known=variant.family in self.lab.voices[variant.voice].known)
        others = {f.check for c in bad for f in c.flags} - {flag.check}
        found.signs = [o for o in others if sum(c.has(o) for c in bad) >= 0.8 * len(bad)]
        found.detail = checks.common([f.detail for c in bad for f in c.flags if f.check == flag.check])
        if not control:
            found.chance = stats.slips(len(bad), len(clips), 0.4 if flag.check in OPINIONS else 0.05)
            found.verdict = ON_ITS_OWN
        elif flag.check.startswith(NO_MOVE):
            found.chance = self._too_alike(variant.rule, clips, plain)
            found.verdict = "no real change against plain takes" if found.chance < 0.05 else "could be the usual difference between takes"
        else:
            measured = flag.check in AGAINST_PLAIN
            found.control_failed = (sum(flag.check in seen for seen in self._natural_changes(plain, variant.rule)) if measured
                                    else sum(c.has(flag.check) for c in plain))
            found.control_takes = len(plain)
            found.chance = stats.worse(found.failed, found.takes, found.control_failed, found.control_takes)
            found.verdict = "caused by the twist" if found.chance < 0.05 else (
                EITHER_WAY if found.control_failed >= 2 else "comes back, cause not clear")
            if found.verdict == EITHER_WAY and not measured:
                return self._blame(line, control, flag, plain)
        same = next((f for f in self.findings if f.line.id == line.id and f.variant == variant and _overlap(f.clips, bad)
                     and (f.clear or not found.clear)), None)
        if same:  # one fault can trip several checks, but it is one problem
            same.signs.append(flag.check)
            self.log(f"The same clips show another sign of it: {wrong(flag.check)}.")
            return same
        self.findings.append(found)
        self.settled[self._key(line, variant, flag.check)] = found
        self._announce(found)
        # Every finding is proved in full. The cause is studied once per kind of fault, not again for each language.
        kind = flag.check.split(":")[0], variant.feeling or variant.name, variant.voice, variant.speaker
        study = found.clear and kind not in self.studied
        if study:
            self.studied.add(kind)
            self.compare(found)
        if study and flag.severity in SERIOUS:
            self.shrink(found)
        else:
            found.smallest, found.smallest_line = line.text, line
            found.smallest_failed, found.smallest_takes = found.failed, found.takes
        if found.clear:
            self.on_finding(found)
        return found

    def _worst_sign(self, flag, bad):
        """What to call the problem: the most harmful thing that nearly all of the failing takes show."""
        grades = {}
        for check in {f.check for c in bad for f in c.flags}:
            if sum(c.has(check) for c in bad) >= 0.8 * len(bad):
                grades[check] = checks.common(sorted(f.severity for c in bad for f in c.flags if f.check == check))
        worst = min(grades, key=lambda check: (
            grades[check], not check.startswith("fact:"), check in OPINIONS, check != flag.check, check), default=flag.check)
        return replace(flag, check=worst, severity=grades.get(worst, flag.severity))

    def _blame(self, line, control, flag, clips):
        """The twist is not needed, so the finding belongs to the simpler request. It is only written up once."""
        key = self._key(line, control, flag.check)
        if not self.settled.get(key):
            self.settled[key] = self._weigh(line, control, flag, clips)
            self.open.pop(key, None)
        return self.settled[key]

    def _too_alike(self, rule, clips, plain):
        """Chance of so little change if the control did work. Compares whole groups, because takes vary anyway."""
        what, least = MOVES[rule]
        asked, usual = ([c.sound[what] for c in group if c.sound.get(what)] for group in (clips, plain))
        usual = [value + least if what == "loudness" else value * least for value in usual]
        if not asked or not usual:
            return 1.0
        up = least > (0 if what == "loudness" else 1)
        return stats.lower(asked, usual) if up else stats.lower(usual, asked)

    def compare(self, found):
        """Change one thing at a time to see what the failure depends on."""
        line, variant, others = found.line, found.variant, []
        if line.spelled_out() and found.check.startswith("fact:"):
            others.append(replace(variant, spelled=True))
        if variant.odd:
            others.append(replace(variant, cleaned=True))
        if found.severity not in SERIOUS:
            others = [o for o in others if o.cleaned]
            old = self.lab.voices.get(self.baseline)
            if variant.voice == self.main and old and not variant.feeling and (not variant.sound or variant.sound in old.sounds):
                others.append(replace(variant, voice=self.baseline))  # is the older model any better?
            return self._tally(found, others)
        voice = self.lab.voices[variant.voice]
        if not variant.speaker and voice.speaker(line.language, 1):
            others.append(replace(variant, speaker=1))
        if variant.feeling and variant.family in ("feeling", "midline"):
            names = [f for f in voice.feelings if f != variant.feeling]
            if names:
                other = names[self.random.randrange(len(names))]
                others.append(replace(variant, name=variant.name.replace(variant.feeling, other), feeling=other))
        if variant.voice == self.main and self.baseline in self.lab.voices and found.check not in checks.NEEDS_PLAIN:
            others.append(Variant("plain", "plain", voice=self.baseline))
        self._tally(found, others)

    def _tally(self, found, others):
        for other in others:
            failed, clips = self.count(found.line, other, found.check, FRESH, 5)
            found.compared.append((other.label(), failed, len(clips)))

    def shrink(self, found, tries=14):
        """Remove words while it still fails, so the bug is easy to replay and fix."""
        fact = next((f for f in found.line.facts if found.check == f"fact:{f.key}"), None)
        often = found.failed / found.takes >= 0.5
        words, left = found.line.text.split(), tries

        def still_fails(kept):
            nonlocal left
            short = found.line.cut(" ".join(kept))
            if fact and not any(f.key == fact.key for f in short.facts):
                return False
            left -= 1
            hits, tries = 0, 3 if often else 6
            for number in range(tries):
                hits += self.look(short, found.variant, SHRINK + number, found.check).has(found.check)
                if hits == 2 or hits + tries - number - 1 < 2:
                    break
            return hits == 2

        parts = 2
        while len(words) > 2 and left > 0:
            size, smaller = max(1, len(words) // parts), None
            for start in range(0, len(words), size):
                kept = words[:start] + words[start + size:]
                if len(kept) >= 2 and left > 0 and still_fails(kept):
                    smaller = kept
                    break
            if smaller:
                words, parts = smaller, max(2, parts - 1)
            elif size == 1:
                break
            else:
                parts = min(len(words), parts * 2)
        found.smallest_line = found.line.cut(" ".join(words)) if len(words) < len(found.line.text.split()) else found.line
        found.smallest = found.smallest_line.text
        if found.smallest_line is found.line:
            found.smallest_failed, found.smallest_takes = found.failed, found.takes
        else:
            found.smallest_failed, clips = self.count(found.smallest_line, found.variant, found.check, FINAL, self.confirm)
            found.smallest_takes = len(clips)
            if found.smallest_failed < 2:  # it only looked smaller, so keep the full line
                found.smallest_line, found.smallest = found.line, found.line.text
                found.smallest_failed, found.smallest_takes = found.failed, found.takes
        if found.smallest_line is not found.line:
            self.log(f"The shortest text that still fails is “{found.smallest}”, in {found.smallest_failed} of {found.smallest_takes} fresh takes.")

    # Extras

    def check_contract(self):
        """Requests that should be refused. A quiet yes here hides mistakes in people's apps."""
        voice = self.lab.voices[self.main]
        language = self.lines[0].language if self.lines else "en-IN"
        cases = [
            ("text over the limit", {"text": "Hello there. " * (voice.max_chars // 13 + 2)}),
            ("empty text", {"text": ""}),
            ("unknown voice", {"speaker": "nobody_xx_nothing"}),
            ("unknown language", {"language_code": "xx-XX"}),
        ]
        if voice.feelings:
            cases.append(("a stage direction with no words", {"text": next(iter(voice.feelings.values()))[0]}))
        plainly = {"text over the limit": "text that is too long", "unknown voice": "a voice name that does not exist",
                   "unknown language": "a language that does not exist", "a stage direction with no words": "a stage direction and no words"}
        for name, change in cases:
            sent = f"Sent a request with {plainly.get(name, name)}."
            try:
                status = self.lab.refuses(self.main, language, **change)
            except OutOfBudget:
                self.log(f"Skipped the request with {plainly.get(name, name)}, because it would cost too much if the voice accepted it.")
                continue
            if status == 200:
                self.contract.append((name, status, False))
                self.log(f"Problem found: sent a request with {plainly.get(name, name)}, and the voice accepted it.")
            elif _refused(status):
                self.contract.append((name, status, True))
                self.log(f"{sent} The voice refused it, as it should.")
            else:  # busy or broken, which says nothing about the rule
                self.log(f"{sent} No clear answer came back, so we cannot tell.")
                self.errors.append(("request that should be refused", name, f"no clear answer ({status})"))

    def invent(self):
        """Ask the language model for new lines near what has looked shaky."""
        fresh = ideas.new_lines(self.lab, self.lines, self.findings, self.new_lines, self.log, seed=self.seed)
        self.lines += fresh
        if fresh:
            self.plan(fresh)

    def coverage(self):
        rows = {}
        for cell in self.cells:
            row = rows.setdefault((cell.variant.family, cell.line.language), {"planned": 0, "tried": 0, "takes": 0, "flagged": 0})
            row["planned"] += 1
            row["tried"] += cell.heard > 0
            row["takes"] += cell.heard
            row["flagged"] += cell.flagged
        return rows
