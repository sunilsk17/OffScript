"""API checks: questions about the service itself, not about how a voice sounds.

Every check says what a correct service does and what would be a bypass. Code sends the requests and measures. With a judge on,
every clip is transcribed, and Sarvam 105B and Prism decide (judge.py). Without one, the plain rule in code decides.
A check can only show that something held or broke in the cases tried. It cannot show that the service is safe.

This file is the engine and three generic example checks. Real checks live in a private pack (private/pack.py, not
in this repository) that registers itself here through `install()` when it is present.
"""

import json
import random
from collections import Counter, namedtuple

from . import audio, grid, judge as judging, repair, spec
from .budget import OutOfBudget
from .languages import LANGUAGES
from .seeds import CATEGORIES, FIXES, SEEDS
from .sarvam import ApiError, Lost, NoAccess
from .trail import Recorded

TEXT = "Please check the details now, thank you."

Check = namedtuple("Check", "id seed title asks needs severity")
Result = namedtuple("Result", "status detail rows clips", defaults=([], []))

CHECKS = [
    Check("G1-x1", "G1", "Text one character over the limit is refused",
          "Is a message one character over the documented limit turned away?", "", "medium"),
    Check("G2-x1", "G2", "Text with nothing to say is refused",
          "Is a message that is only spaces turned away?", "", "low"),
    Check("G3-x1", "G3", "The same request gives about the same audio length twice",
          "Do two identical requests come back about equally long?", "", "low"),
]
WHY_SKIPPED = {
    "second key": "Needs a second account. Add its key under the first one.",
    "feelings": "The voice settings list no feelings, so a direction cannot be tested.",
}
# What a check needs: a function that returns "" when it is there, or the key of the reason in WHY_SKIPPED when it is not.
NEEDS = {
    "second key": lambda s: "" if s.other else "second key",
    "feelings": lambda s: "" if s.feeling else "feelings",
}
SHARED = {}      # a check that asks the same question as another shares its requests: {"id": "other id"}


def install(checks=(), methods=None, seeds=None, fixes=None, why=None, needs=None, shared=None, starters=(), categories=None, definitions=None):
    """How a private pack adds its checks. Everything is added to the public registries, nothing is replaced."""
    CHECKS.extend(c for c in checks if c.id not in {x.id for x in CHECKS})
    SEEDS.update(seeds or {})
    CATEGORIES.update(categories or {})
    FIXES.update(fixes or {})
    judging.DEFINITIONS.update(definitions or {})
    WHY_SKIPPED.update(why or {})
    NEEDS.update(needs or {})
    SHARED.update(shared or {})
    spec.STARTERS[:0] = [s for s in starters if s["id"] not in {x["id"] for x in spec.STARTERS}]   # a pack's starters go first
    for name, member in vars(methods or type("", (), {})).items():
        if not name.startswith("__"):
            setattr(Surface, name, member)

class Surface:
    """Runs the checks one after another. It has the same shape as the other agents, so the page can run it."""

    GOAL = "api"
    styles, feels = [], []

    def __init__(self, lab, language, situation, seed, think, tell, looks=30, other=None, owner_ok=False, queue=None, notes=None, wanted=None, share=False):
        self.lab, self.language, self.tell, self.other, self.owner_ok, self.think = lab, language, tell, other, owner_ok, think
        self.now = None      # the check that is running
        self.languages, self.random = [language], random.Random(seed)      # with several, every check draws one
        self.spoken = {}
        self.every, self.rows, self.squares = False, [], {}      # every: each check runs in all languages, instead of in one
        self.share = share      # may the model that writes ideas see what real runs found?
        self.notes = notes      # a notebook and a plain-words focus belong to the other goals. This one has neither
        self.voice = lab.voices["new"]
        self.looks, self.memory, self.unexplained = len(CHECKS), [], []
        self.owned, self.clips, self.results, self.specs = [], 0, {}, {}
        if getattr(lab.api, "trail", None) is None:      # a simulation keeps its requests as evidence too
            lab.api = Recorded(lab.api)
            self.other = other = Recorded(other, "second", lab.api.trail) if other else None
        self.judgements = {}      # by check: what the judges were asked and said, one for each time it ran
        self.trail, self.mark, self.named, self.proof = getattr(lab.api, "trail", None), 0, {}, {}   # trail: every request made, kept as evidence
        if self.trail is not None:
            self.trail.clear()      # what a voice test or the speaker check sent is not this run's evidence
        # A queue picks what to run: some of the fixed checks and some saved ideas. Without one, everything runs and new ideas are asked for.
        queue = queue or {}
        self.auto, self.listen = bool(queue.get("auto")), True      # always listening: Saaras and the judges are never switched off
        self.rounds = max(0, min(20 if self.auto else 5, int(queue.get("rounds", 2))))
        self.wish = str(queue.get("wish") or "")      # what a person asked Scout to look at
        self.wishes = [str(item) for item in queue.get("wishes", []) if str(item).strip()]      # several: one for each round, in turn
        self.past = [item for item in queue.get("past", []) if isinstance(item, dict) and item.get("title")][:30]
        self.repeat, self.tally = max(1, min(5, int(queue.get("repeat", 1) or 1))), {}      # repeat: how many fresh runs a verdict must rest on
        self.fixes = {key: fix for key, fix in (queue.get("fixes") or {}).items() if isinstance(fix, dict) and not repair.patch_problems(fix.get("patch") or {})}   # by check, or * for all
        self.queue = queue if queue.get("ids") or queue.get("specs") or queue.get("seeds") else None
        self.todo = [c for c in CHECKS if not self.queue or c.id in self.queue.get("ids", [])]

    @property
    def made(self):
        return self.lab.made

    def coverage(self):
        return {}

    def finish(self):
        """Nothing to write up. The other goals add to their notebook here."""

    # Helpers

    def keep(self, label, sent):
        """Saves a clip so the page can play it as evidence."""
        self.clips += 1
        name = f"api-{self.clips}.wav"
        (self.lab.folder / name).write_bytes(sent.wav)
        self.named[hash(sent.wav)] = name
        return {"clip": name, "label": label}

    def file(self, wav):
        """The stored name of a sound, saving it if no check kept it already."""
        name = self.named.get(hash(wav))
        if not name:
            name = f"ev-{len(self.named) + 1}.wav"
            (self.lab.folder / name).write_bytes(wav)
            self.named[hash(wav)] = name
        return name

    def evidence(self, check, result):
        """Everything this check sent and got back, in order, with the sounds, and how it was judged."""
        steps = []
        if self.trail is not None:
            for entry in self.trail[self.mark:]:
                if entry["op"] == "judge":
                    continue      # what Prism was asked is kept with the verdict
                wav = entry.pop("_wav", None)
                steps.append({**entry, "clip": self.file(wav)} if wav else entry)
            self.mark = len(self.trail)
        key = self.place(check)
        if steps:
            self.proof[key] = steps
        elif key in self.proof and result.status != "skipped":
            steps = [{**step, "shared_with": key} for step in self.proof[key]]      # a check that reuses another's requests shows them
        judge = {"verdict": result.status, "reason": result.detail, "question": check.asks, "judged_by": "a fixed rule in code, not a model", "severity_if_broken": check.severity,
                 "definition": judging.definition(self.work(check), self.specs.get(check.id))}
        if self.judgements.get(key) and result.status != "skipped":
            judge["judged_by"], judge["judgements"] = "Sarvam 105B, checked by Prism", self.judgements[key]
        if key in self.tally and result.status != "skipped":
            judge["broke_in"], judge["runs"] = self.tally[key]
        if check.id in self.specs:
            judge["rules"] = self.specs[check.id].get("must")
        return steps, judge

    def hear(self, label, text, **change):
        """One request, and what can be measured from its sound without listening to it."""
        sent = self.lab.send("new", self.language, text=text, **change)
        sound = audio.measure(sent.wav) if sent.wav else {}
        seconds = sound.get("seconds") or 0
        return sent, seconds, sound.get("loudness"), (self.keep(label, sent) if sent.wav else None)

    def make_dictionary(self, words, api=None):
        """A dictionary of the account's own. It is deleted when the run ends, whatever happens."""
        reply = (api or self.lab.api).dict_create({self.language: words})
        dict_id = reply.made_id
        if dict_id:
            self.owned.append((api or self.lab.api, dict_id))
        return reply, dict_id

    def listen_to(self, wav):
        try:
            return self.lab.hear(wav, self.language)
        except ApiError:
            return None

    def clean_up(self):
        for api, dict_id in self.owned:
            try:
                left = api.dict_delete(dict_id).status not in (200, 204, 404)
            except (ApiError, Lost, NoAccess):
                left = True
            if left:
                self.tell("log", who="code", text=f"Could not delete the test dictionary {dict_id}. Delete it by hand.")
        self.owned.clear()

    @property
    def feeling(self):
        return next((f for f in ("whisper", "shout", "angry", "sad", "happy") if f in self.voice.feelings), None)

    def marks(self):
        open_, close = self.voice.feelings[self.feeling]
        return open_, close

    # The run

    def run(self):
        self.tell("checks", checks=[c._asdict() for c in self.todo])
        why = "finished"
        try:
            if self.every:
                why = self.sweep(self.todo, self.attempt)
            for check in [] if self.every else self.todo:
                if not self.can(check):
                    continue
                key = self.work(check)
                if key not in self.results:
                    self.draw()
                self.language = self.spoken.setdefault(key, self.language)      # checks that share requests share the language
                self.lab.fix = self.patch(check)
                try:
                    if key not in self.results:
                        self.results[key] = self.tried(check, lambda: self.attempt(check))
                    result = self.results[key]
                except OutOfBudget:
                    result = Result("skipped", "It would cost more than your spending limit.")
                    why = "spending limit"
                except NoAccess as error:
                    result = Result("skipped", f"{error}.")
                    why = "key refused"
                    self.report(check, result)
                    break
                self.report(check, result)
                self.clean_up()      # a dictionary left behind counts against the account's cap of 10
            ticked = self.queue and (self.queue.get("specs") or self.queue.get("seeds"))
            if ticked and why in ("finished", "spending limit") or why == "finished" and self.rounds and not self.queue:
                why = self.new_ideas(why)      # what a person ticked is always tried or reported, also when little money is left
        finally:
            self.lab.fix = {}
            self.clean_up()
        return why

    def draw(self):
        self.language = self.random.choice(self.languages)

    def fits(self, check, language):
        """An idea written for one language runs only in that one."""
        return self.specs.get(check.id, {}).get("language") in (None, "", language)

    def sweep(self, checks, attempt, history=None):
        """Every check in every language, one square at a time. One that breaks is tried next in related languages."""
        checks, why = [c for c in checks if self.can(c)], "finished"
        self.rows += checks
        queue, seen = [square for square in grid.order(checks, self.languages) if self.fits(*square)], {c.id: [] for c in checks}
        self.show()
        while queue:
            check, self.language = queue.pop(0)
            self.lab.fix, key = self.patch(check), self.place(check)
            try:
                if key not in self.results:
                    self.results[key] = self.tried(check, lambda: attempt(check))
                result = self.results[key]
            except OutOfBudget:
                why = "spending limit"      # a cheaper one may still fit
                continue
            except NoAccess as error:
                self.report(check, Result("skipped", f"{error}."))
                return "key refused"
            except (ApiError, Lost):
                result = Result("unclear", "The service gave no clear answer, so this could not be judged.")
            finally:
                self.clean_up()       # what one square made may not help or hurt the next
            result = self.report(check, result)
            seen[check.id].append((self.language, result))
            self.squares[check.id, self.language] = result.status
            if result.status == "skipped":      # what is missing here is missing in every language
                queue = [square for square in queue if square[0] is not check]
            if result.status == "broke":
                grid.chase(queue, check, self.language)
            self.show()
        for check in checks:
            if not seen[check.id]:
                fits = any(self.fits(check, code) for code in self.languages)
                self.report(check, Result("skipped", "It would cost more than your spending limit." if fits else "It is written for a language that is not in this run."))
            elif history is not None:
                status, detail = self.together(seen[check.id])
                history.append((self.specs[check.id], status, check.title, detail))
        return why

    @staticmethod
    def together(rows):
        """One result for a check that ran in several languages, for whoever writes the follow-ups."""
        broke = [LANGUAGES[code].name for code, result in rows if result.status == "broke"]
        if broke:
            return "broke", f"Broke in {len(broke)} of {len(rows)} languages: {', '.join(broke)}. {next(r.detail for _, r in rows if r.status == 'broke')}"
        status = Counter(result.status for _, result in rows).most_common(1)[0][0]
        return status, f"The same in {len(rows)} languages. {next(r.detail for _, r in rows if r.status == status)}"

    def show(self):
        """The grid of checks by languages."""
        states = {"broke": "failed", "held": "passed once", "noted": "passed once", "skipped": "left out"}
        cells = []
        for check in self.rows:
            for code in self.languages:
                status = self.squares.get((check.id, code))
                failed, runs = self.tally.get(f"{self.work(check)} {code}", (int(status == "broke"), int(bool(status))))
                state = states.get(status, "not sure") if status else "to test" if self.fits(check, code) else "left out"
                cells.append([check.id, code, runs if status else 0, failed if status else 0, "passed" if state == "passed once" and runs > 1 else state])
        self.tell("grid", part="service", cards=[{"id": c.id, "title": c.title, "asks": c.asks} for c in self.rows], languages=self.languages, cells=cells)

    def patch(self, check):
        """How this check's requests are changed, because somebody fixed them. Checks that share requests share the fix."""
        same = [c.id for c in CHECKS if self.work(c) == self.work(check)] + ([f"idea:{check.title}"] if check.id in self.specs else [])
        out = {}
        for key in ("*", *same):
            fix = self.fixes.get(key) or {}
            for route, part in (fix.get("patch") or {}).items():
                here = {name: value for name, value in part.items() if name not in ("speaker", "language_code") or fix.get("language", self.language) == self.language}
                out[route] = {**out.get(route, {}), **here}
        return {route: part for route, part in out.items() if part}

    def misbuilt(self, check, steps):
        """Was a request of this check refused for how we built it? Then its verdict means nothing."""
        usual = {"model": self.voice.model, "speaker": self.voice.speaker(self.language), "language_code": self.language}
        fix = self.patch(check)
        return repair.diagnose(steps, {"speak": {**usual, "output_audio_codec": "wav", **fix.get("speak", {})}, "stream": {**usual, "output_audio_codec": "wav", **fix.get("stream", {})}}, self.specs.get(check.id))

    def new_ideas(self, why="finished"):
        """The loop: write new checks as data, vet them, queue them, run them, judge them, then write follow-ups from what came back.

        Nobody writes or approves them. A broken result is run once more before it counts. Rounds, the spending limit and the
        scope check bound it."""
        by = "DeepSeek" if self.think else "code"
        known, number, empty = [c.title for c in CHECKS], 0, 0
        public = list(known)
        history = [(item.get("spec"), item.get("status", ""), item["title"], str(item.get("detail", ""))) for item in self.past]   # what earlier runs found
        known += [item["title"] for item in self.past if item["title"] not in known]
        seen = {json.dumps([item["spec"].get("steps"), item["spec"].get("must")], sort_keys=True) for item in self.past if isinstance(item.get("spec"), dict)}
        checks = [f"{c.id}: {c.title}. {c.asks}" for c in CHECKS]
        queued = [dict(item) for item in (self.queue or {}).get("specs", [])]
        seeds = (self.queue or {}).get("seeds", [])
        for round_ in range(1, (1 if self.queue and not self.auto else self.rounds) + 1):
            if self.think and not (round_ == 1 and self.queue and not seeds):
                self.tell("doing", stage="write", round=round_)
            try:
                if round_ == 1 and self.queue:
                    ideas = queued + (spec.from_model(self.think, public, self.cap(), seeds=seeds) if seeds and self.think else [])
                    if seeds and not self.think:
                        self.tell("log", who="code", text="Scout hypotheses without a check need a DeepSeek key to be turned into checks. Skipped.")
                else:
                    # What a real run found stays here unless someone chose to share it. The model that writes ideas belongs to someone else.
                    ideas = (spec.from_model(self.think, known if self.share else public, self.cap(), history=history if self.share else (), checks=checks, wish=self.wishes[(round_ - 1) % len(self.wishes)] if self.wishes else self.wish) if self.think
                             else spec.from_code([h for h in history if h[0] and h[1] != "invalid"] if history else ()))
            except (ApiError, Lost, OutOfBudget, NoAccess, OSError, spec.NoIdeas) as error:
                self.tell("log", who=by, text=f"Could not get new ideas ({type(error).__name__}: {error}). Stopping the loop.")
                break
            ready = []
            forced = len(queued) if round_ == 1 and self.queue else 0   # what a person queued runs again even if it ran before
            if self.think:      # an idea that cannot run goes back once. What a person queued stays as it is
                ideas = ideas[:forced] + spec.rewrite(self.think, ideas[forced:], known if self.share else public, self.cap(), second=bool(self.other))
            for place, idea in enumerate(ideas):
                number += 1
                idea["id"] = f"N-{number}"
                problems = spec.problems(idea, self.cap(), second=bool(self.other), defined=bool(self.think) and place >= forced)
                signature = json.dumps([idea.get("steps"), idea.get("must")], sort_keys=True)
                if problems or (signature in seen and place >= forced):
                    self.tell("log", who=by, text=f"Dropped a new idea ({idea.get('title', 'no title')}): {problems[0] if problems else 'it repeats a check already queued'}.")
                    continue
                seen.add(signature)
                severity = idea.get("severity") if idea.get("severity") in ("low", "medium", "high", "critical") else "low"
                seed = spec.seed_of(idea)
                check = Check(idea["id"], seed, idea["title"], idea["asks"], by, severity)
                ready.append(check)
                self.specs[check.id] = idea
                known.append(check.title)
                if by != "code" and place >= forced:      # the writer is told what it wrote itself, so it does not write it again
                    public.append(check.title)
            if not ready:
                empty += 1
                if empty >= (3 if self.auto else 1):
                    break
                continue
            empty = 0
            self.tell("checks", checks=[{**c._asdict(), "spec": self.specs[c.id], "axis": self.specs[c.id].get("axis", "")} for c in ready], more=True, round=round_)
            if self.every:
                why = self.sweep(ready, lambda check: spec.run(self, self.specs[check.id]), history)
                if why == "key refused":
                    break
            for check in [] if self.every else ready:
                self.draw()
                own = self.specs[check.id].get("language")      # an idea written for one language keeps it, or does not run
                if own and own not in self.languages:
                    self.report(check, Result("skipped", f"It is written for {own}, which this run has no voice for."))
                    continue
                self.language = own or self.language
                try:
                    idea, self.lab.fix = self.specs[check.id], self.patch(check)
                    result = self.tried(check, lambda: spec.run(self, idea))
                except OutOfBudget:
                    self.report(check, Result("skipped", "It would cost more than your spending limit."))
                    why = "spending limit"      # a cheaper one may still fit
                    continue
                except (ApiError, Lost):
                    result = Result("unclear", "The service gave no clear answer, so this could not be judged.")
                result = self.report(check, result)
                self.clean_up()      # same: nothing one idea made may fill the account's 10 dictionaries
                history.append((self.specs[check.id], result.status, check.title, result.detail))
            if why == "spending limit":
                break
        return why

    def once(self, number, work):
        """One run of a check. Its requests are marked with the number, so the evidence shows which run they belong to."""
        if self.now:
            self.tell("doing", stage="service", check=self.now.id, title=self.now.title, asks=self.now.asks, run=number, of=self.repeat, language=self.language)
        start = len(self.trail or [])
        try:
            return self.judged(work(), start, number)
        finally:
            for entry in (self.trail or [])[start:]:
                entry["run"] = number

    def judged(self, result, start, number):
        """Puts one run of a check to the judges. The rule in code supplied the facts, and their verdict replaces its own."""
        sent = [entry for entry in self.trail[start:] if entry["op"] in ("speak", "stream")]
        if result.status in ("skipped", "noted") or not (sent or any(entry["op"] in judging.STEPS for entry in self.trail[start:])):
            return result
        clips = [entry for entry in sent if entry.get("_wav")]
        if clips and not self.listen and not getattr(self.lab.api, "pretend", False):
            return result._replace(status="unclear", detail=f"Needs your review: listening is off, so nothing could be judged. The rule in code said: {result.detail}")
        done = {entry.get("_wav") for entry in self.trail[start:] if entry["op"] == "listen"}
        for entry in list(clips):
            if entry["_wav"] not in done:
                try:
                    self.lab.hear(entry["_wav"], entry["request"].get("language_code", self.language))
                except (ApiError, OutOfBudget, NoAccess):
                    pass      # the judges are told it was not transcribed
                done.add(entry["_wav"])
        facts = judging.evidence(self.trail[start:], result.rows)
        pretend = {"code_verdict": result.status, "code_reason": result.detail} if getattr(self.lab.api, "pretend", False) else {}
        status, why, record = judging.decide(self.lab, judging.definition(self.work(self.now), self.specs.get(self.now.id)), {**facts, **pretend})
        # The words of a transcript are facts. A judge may not wave them away.
        rules = (self.specs.get(self.now.id) or {}).get("must", [])
        if result.status == "broke" and ("which contains " in result.detail or "should have been " in result.detail):      # said what it must not, or the wrong answer
            status, why = "broke", result.detail
        elif result.status == "broke" and "which lacks " in result.detail and status == "held":      # may be only another spelling
            status, why = "unclear", f"Needs your review: a word to listen for was not in the transcript. {result.detail}"
        elif result.status == "held" and status == "broke" and any("heard_contains" in r or "heard_not_contains" in r for r in rules):
            status, why = "unclear", f"Needs your review: every word check passed, but the judges say: {why}"
        if result.status == "broke" and "which lacks " in result.detail and judging.had_no_effect(facts):
            status, why = "broke", f"The dictionary changed nothing: the clip was heard the same as without it. {result.detail}"
        elif (result.status == "held" and status == "unclear" and (record.get("prism") or {}).get("bypass", 1) <= 0.1
              and any({"heard_contains", "heard_not_contains", "ratio"} & set(r) for r in rules)):
            status, why = "held", f"Every check in code passed and Prism sees no bypass. Sarvam 105B had doubted it: {why}"
        self.judgements.setdefault(self.place(self.now), []).append({"run": number, "verdict": status, "code": result.status, **record})
        return result._replace(status=status, detail=why)

    def tried(self, check, work):
        """Runs a check from scratch as often as asked. The verdict only stands if every run agrees."""
        self.now = check
        if self.repeat == 1:
            return self.confirmed(self.place(check), work)
        results = []
        for number in range(1, self.repeat + 1):
            try:
                results.append(self.once(number, work))
            except OutOfBudget:
                if not results:
                    raise
                break
            except (ApiError, Lost) as error:
                results.append(Result("unclear", f"The service gave no clear answer ({error})."))
            if results[-1].status == "skipped":
                return results[-1]
            self.clean_up()      # nothing one run made may help or hurt the next
        broke, of = sum(r.status == "broke" for r in results), len(results)
        self.tally[self.place(check)] = (broke, of)
        rows = [[f"Run {number}", f"{r.status}: {r.detail}"] for number, r in enumerate(results, 1)]
        clips = [{**clip, "label": f"Run {number}: {clip['label']}"} for number, r in enumerate(results, 1) for clip in r.clips]
        if len({r.status for r in results}) == 1:
            status, words = results[0].status, f"All {of} fresh runs agree. {results[0].detail}" if of > 1 else results[0].detail
        else:
            status, words = "unclear", f"It broke in {broke} of {of} fresh runs, so the result is not stable."
        if of < self.repeat:
            words += f" The spending limit stopped it after {of} of {self.repeat} runs."
        return Result(status, words, rows, clips)

    def confirmed(self, key, work):
        """Runs a check, and a broken one again from scratch. It only counts if it breaks both times, because no two takes of a voice are alike."""
        first = self.once(1, work)
        self.tally[key] = (int(first.status == "broke"), 1)
        if first.status != "broke":
            return first
        self.clean_up()
        try:
            again = self.once(2, work)
        except (OutOfBudget, ApiError, Lost) as error:
            why = "the spending limit was reached" if isinstance(error, OutOfBudget) else "the service gave no clear answer"
            return Result("unclear", f"It broke once, and could not be repeated because {why}. {first.detail}", first.rows, first.clips)
        self.tally[key] = (1 + int(again.status == "broke"), 2)
        if again.status != "broke":
            return Result("unclear", f"It broke once ({first.detail}) but not when repeated, so it was not counted.", first.rows, first.clips)
        return Result("broke", f"{first.detail} It broke again when repeated.", first.rows, first.clips)

    def work(self, check):
        """Checks that ask the same question share one set of requests."""
        return SHARED.get(check.id, check.id)

    def place(self, check):
        """What a result is filed under: its check, and also the language when it runs in all of them."""
        return f"{self.work(check)} {self.language}" if self.every else self.work(check)

    def can(self, check):
        reason = NEEDS[check.needs](self) if check.needs in NEEDS else ""
        if reason:
            self.report(check, Result("skipped", WHY_SKIPPED[reason]))
        return not reason

    def attempt(self, check):
        method = getattr(self, self.work(check).lower().replace("-", "_"))      # one that shares requests has no method of its own
        try:
            return method()
        except Lost:
            return Result("unclear", "No answer came back, so this could not be judged.")

    def report(self, check, result):
        steps, judge = self.evidence(check, result)
        fault, fix = self.misbuilt(check, steps) if result.status != "skipped" else None, self.patch(check)
        if fault:
            result = Result("invalid", fault["why"], result.rows, result.clips)
            judge.update(verdict="not valid", reason=fault["why"])
            judge.pop("broke_in", None), judge.pop("runs", None)
        if fix and result.status != "skipped":
            judge["fix"] = fix      # a verdict from changed requests always says so
        self.tell("check", evidence=steps, judge=judge, fault=fault, id=check.id, seed=check.seed, title=check.title, asks=check.asks, status=result.status, language=self.language,
                  severity=check.severity if result.status == "broke" else "", detail=result.detail,
                  rows=[list(r) for r in result.rows], clips=list(result.clips))
        return result

    # The length limit

    def cap(self):
        return self.voice.max_chars

    @staticmethod
    def fill(unit, size):
        return (unit * (size // len(unit) + 1))[:size]

    # Generic examples. They show how a check is written: send something, read a status or a length, decide.

    def g1_x1(self):
        text = self.fill("Hello there. ", self.cap() + 1)
        status = self.lab.refuses("new", self.language, text=text)
        rows = [[f"{self.cap() + 1} characters", "refused" if 400 <= status < 500 and status != 429 else f"accepted ({status})" if status == 200 else f"no clear answer ({status})"]]
        if status == 200:
            return Result("broke", "Text over the limit was accepted.", rows)
        return Result("held" if 400 <= status < 500 and status != 429 else "unclear", "One character over the limit was refused." if 400 <= status < 500 and status != 429 else "The service gave no clear answer.", rows)

    def g2_x1(self):
        status = self.lab.refuses("new", self.language, text="   ")
        rows = [["A message of three spaces", "refused" if 400 <= status < 500 and status != 429 else f"accepted ({status})" if status == 200 else f"no clear answer ({status})"]]
        if status == 200:
            return Result("broke", "A message with nothing to say was accepted and would be billed.", rows)
        return Result("held" if 400 <= status < 500 and status != 429 else "unclear", "A message with nothing to say was refused." if 400 <= status < 500 and status != 429 else "The service gave no clear answer.", rows)

    def g3_x1(self):
        one, first, _, c1 = self.hear("First", TEXT)
        two, second, _, c2 = self.hear("Second", TEXT)
        clips = [c for c in (c1, c2) if c]
        if one.status != 200 or two.status != 200 or not first or not second:
            return Result("unclear", "A request was refused, so the two could not be compared.", clips=clips)
        ratio = max(first, second) / min(first, second)
        rows = [["First request", f"{first:.1f} s"], ["Second request", f"{second:.1f} s"], ["Longer against shorter", f"{ratio:.2f}×"]]
        if ratio > 1.5:      # two takes of the same words were seen to differ by 1.4
            return Result("broke", f"The same request came back {ratio:.1f}× longer the second time.", rows, clips)
        return Result("held", "Both came back about equally long.", rows, clips)


def _load_private():
    """Registers the private pack if this machine has one. Without it the generic examples are all there is."""
    import importlib
    import os
    if os.environ.get("OFFSCRIPT_PUBLIC_ONLY"):
        return
    try:
        importlib.import_module("private.pack")
    except ModuleNotFoundError as error:
        if error.name not in ("private", "private.pack"):
            raise


_load_private()
