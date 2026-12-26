"""API checks: questions about the service itself, not about how a voice sounds.

Every check has a plain rule that code can apply, so no model has to judge it and none of the clips are transcribed.
A check can only show that something held or broke in the cases tried. It cannot show that the service is safe.

This file is the engine and three generic example checks. Real checks live in a private pack (private/pack.py, not
in this repository) that registers itself here through `install()` when it is present.
"""

import json
from collections import namedtuple

from . import audio, spec
from .budget import OutOfBudget
from .seeds import FIXES, SEEDS
from .sarvam import ApiError, Lost, NoAccess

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


def install(checks=(), methods=None, seeds=None, fixes=None, why=None, needs=None, shared=None, starters=()):
    """How a private pack adds its checks. Everything is added to the public registries, nothing is replaced."""
    CHECKS.extend(c for c in checks if c.id not in {x.id for x in CHECKS})
    SEEDS.update(seeds or {})
    FIXES.update(fixes or {})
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
        self.share = share      # may the model that writes ideas see what real runs found?
        self.notes = notes      # a notebook and a plain-words focus belong to the other goals. This one has neither
        self.voice = lab.voices["new"]
        self.looks, self.memory, self.unexplained = len(CHECKS), [], []
        self.owned, self.clips, self.results, self.specs = [], 0, {}, {}
        self.trail, self.mark, self.named, self.proof = getattr(lab.api, "trail", None), 0, {}, {}   # trail: every request made, kept as evidence
        if self.trail is not None:
            self.trail.clear()      # what a voice test or the speaker check sent is not this run's evidence
        # A queue picks what to run: some of the fixed checks and some saved ideas. Without one, everything runs and new ideas are asked for.
        queue = queue or {}
        self.auto, self.listen = bool(queue.get("auto")), bool(queue.get("listen"))
        self.rounds = max(0, min(20 if self.auto else 5, int(queue.get("rounds", 2))))
        self.past = [item for item in queue.get("past", []) if isinstance(item, dict) and item.get("title")][:30]
        self.repeat, self.tally = max(1, min(5, int(queue.get("repeat", 1) or 1))), {}      # repeat: how many fresh runs a verdict must rest on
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
                wav = entry.pop("_wav", None)
                steps.append({**entry, "clip": self.file(wav)} if wav else entry)
            self.mark = len(self.trail)
        key = self.work(check)
        if steps:
            self.proof[key] = steps
        elif key in self.proof and result.status != "skipped":
            steps = [{**step, "shared_with": key} for step in self.proof[key]]      # a check that reuses another's requests shows them
        judge = {"verdict": result.status, "reason": result.detail, "question": check.asks, "judged_by": "a fixed rule in code, not a model", "severity_if_broken": check.severity}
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
        dict_id = reply.body.get("dict_id")
        if reply.ok and dict_id:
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
                api.dict_delete(dict_id)
            except (ApiError, Lost, NoAccess):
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
            for check in self.todo:
                if not self.can(check):
                    continue
                try:
                    key = self.work(check)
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
            if why == "finished" and (self.rounds or self.queue) and (not self.queue or self.queue.get("specs") or self.queue.get("seeds")):
                why = self.new_ideas()
        finally:
            self.clean_up()
        return why

    def new_ideas(self):
        """The loop: write new checks as data, vet them, queue them, run them, judge them, then write follow-ups from what came back.

        Nobody writes or approves them. A broken result is run once more before it counts. Rounds, the spending limit and the
        scope check bound it."""
        by = "DeepSeek" if self.think else "code"
        known, number, why, empty = [c.title for c in CHECKS], 0, "finished", 0
        public = list(known)
        history = [(item.get("spec"), item.get("status", ""), item["title"], str(item.get("detail", ""))) for item in self.past]   # what earlier runs found
        known += [item["title"] for item in self.past if item["title"] not in known]
        seen = {json.dumps([item["spec"].get("steps"), item["spec"].get("must")], sort_keys=True) for item in self.past if isinstance(item.get("spec"), dict)}
        checks = [f"{c.id}: {c.title}. {c.asks}" for c in CHECKS]
        queued = [dict(item) for item in (self.queue or {}).get("specs", [])]
        seeds = (self.queue or {}).get("seeds", [])
        for round_ in range(1, (1 if self.queue and not self.auto else self.rounds) + 1):
            try:
                if round_ == 1 and self.queue:
                    ideas = queued + (spec.from_model(self.think, public, self.cap(), seeds=seeds) if seeds and self.think else [])
                    if seeds and not self.think:
                        self.tell("log", who="code", text="Scout hypotheses without a check need a DeepSeek key to be turned into checks. Skipped.")
                else:
                    # What a real run found stays here unless someone chose to share it. The model that writes ideas belongs to someone else.
                    ideas = (spec.from_model(self.think, known if self.share else public, self.cap(), history=history if self.share else (), checks=checks) if self.think
                             else spec.from_code([h for h in history if h[0]] if history else ()))
            except (ApiError, Lost, OutOfBudget, NoAccess, OSError) as error:
                self.tell("log", who=by, text=f"Could not get new ideas ({type(error).__name__}: {error}). Stopping the loop.")
                break
            ready = []
            forced = len(queued) if round_ == 1 and self.queue else 0   # what a person queued runs again even if it ran before
            for place, idea in enumerate(ideas):
                number += 1
                idea["id"] = f"N-{number}"
                problems = spec.problems(idea, self.cap(), second=bool(self.other))
                signature = json.dumps([idea.get("steps"), idea.get("must")], sort_keys=True)
                if problems or (signature in seen and place >= forced):
                    self.tell("log", who=by, text=f"Dropped a new idea ({idea.get('title', 'no title')}): {problems[0] if problems else 'it repeats a check already queued'}.")
                    continue
                seen.add(signature)
                severity = idea.get("severity") if idea.get("severity") in ("low", "medium", "high", "critical") else "low"
                seed = idea.get("seed") if idea.get("seed") in SEEDS else "new"
                check = Check(idea["id"], seed, idea["title"], idea["asks"], by, severity)
                ready.append(check)
                self.specs[check.id] = idea
                known.append(check.title)
            if not ready:
                empty += 1
                if empty >= (3 if self.auto else 1):
                    break
                continue
            empty = 0
            self.tell("checks", checks=[{**c._asdict(), "spec": self.specs[c.id], "axis": self.specs[c.id].get("axis", "")} for c in ready], more=True, round=round_)
            for check in ready:
                try:
                    idea = self.specs[check.id]
                    result = self.tried(check, lambda: spec.run(self, idea)) if self.repeat > 1 else self.confirmed(idea)
                except OutOfBudget:
                    self.report(check, Result("skipped", "It would cost more than your spending limit."))
                    return "spending limit"
                except (ApiError, Lost):
                    result = Result("unclear", "The service gave no clear answer, so this could not be judged.")
                self.report(check, result)
                history.append((self.specs[check.id], result.status, check.title, result.detail))
        return why

    def once(self, number, work):
        """One run of a check. Its requests are marked with the number, so the evidence shows which run they belong to."""
        start = len(self.trail or [])
        try:
            return work()
        finally:
            for entry in (self.trail or [])[start:]:
                entry["run"] = number

    def tried(self, check, work):
        """Runs a check from scratch as often as asked. The verdict only stands if every run agrees."""
        if self.repeat == 1:
            result = self.once(1, work)
            self.tally[self.work(check)] = (int(result.status == "broke"), 1)
            return result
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
        self.tally[self.work(check)] = (broke, of)
        rows = [[f"Run {number}", f"{r.status}: {r.detail}"] for number, r in enumerate(results, 1)]
        clips = [{**clip, "label": f"Run {number}: {clip['label']}"} for number, r in enumerate(results, 1) for clip in r.clips]
        if len({r.status for r in results}) == 1:
            status, words = results[0].status, f"All {of} fresh runs agree. {results[0].detail}" if of > 1 else results[0].detail
        else:
            status, words = "unclear", f"It broke in {broke} of {of} fresh runs, so the result is not stable."
        if of < self.repeat:
            words += f" The spending limit stopped it after {of} of {self.repeat} runs."
        return Result(status, words, rows, clips)

    def confirmed(self, idea):
        """Runs a check, and runs a broken one again from scratch. It only counts if it breaks both times."""
        first = self.once(1, lambda: spec.run(self, idea))
        self.tally[idea["id"]] = (int(first.status == "broke"), 1)
        if first.status != "broke":
            return first
        again = self.once(2, lambda: spec.run(self, idea))
        self.tally[idea["id"]] = (1 + int(again.status == "broke"), 2)
        if again.status != "broke":
            return Result("unclear", f"It broke once ({first.detail}) but not when repeated, so it was not counted.", first.rows, first.clips)
        return Result("broke", f"{first.detail} It broke again when repeated.", first.rows, first.clips)

    def work(self, check):
        """Checks that ask the same question share one set of requests."""
        return SHARED.get(check.id, check.id)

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
        self.tell("check", evidence=steps, judge=judge, id=check.id, seed=check.seed, title=check.title, asks=check.asks, status=result.status,
                  severity=check.severity if result.status == "broke" else "", detail=result.detail,
                  rows=[list(r) for r in result.rows], clips=list(result.clips))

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
        if ratio > 1.3:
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
