"""What the agent remembers from one run to the next.

A lesson is a cause that already predicted new messages correctly. The next run starts by testing the lessons it has, and
leaves alone what it can already explain, so its clips go to new faults. A lesson that stops coming true is retired.

A guess is an idea that still has to be proved: one that ran out of clips, one that turned out too wide, or two lessons that
may be one. The next run puts it through the same sealed proof as any other idea.

Code writes every line in here. No model can edit it, change how it is scored, or see what the voice said.
"""

import json
from copy import deepcopy

from .digits import PLACES
from .grid import relatives

MOST_LESSONS, MOST_OPEN, CHECKS, PROOFS = 60, 40, 2, 2     # at the start of each run: lessons tested, and guesses put to the proof
MISSES = 2                                      # wrong this many times in a row, and a lesson is retired
STATES = ("active", "guess", "retired", "merged")
WHY = ("unfinished", "narrower", "wider", "")     # where a guess came from, the most promising first
EMPTY = {"runs": 0, "lessons": [], "open": [], "cells": {}}


MOST_AMOUNTS, MOST_RULES = 30, 12


class BadNotebook(ValueError):
    pass


def family(check):
    """A wrong amount and a wrong code are the same sort of fault."""
    return "fact" if check.startswith("fact:") else check


class Notebook:
    """The notes about one voice. Notes about other voices stay in the same file, and only ever suggest ideas."""

    def __init__(self, voice, data=None):
        self.voice, self.all = voice, _checked(data) if data not in (None, {}) else {"version": 1, "voices": {}}
        self.mine = self.all["voices"].setdefault(voice, deepcopy(EMPTY))

    def dump(self):
        return deepcopy(self.all)

    def all_but_empty(self):
        return {**self.dump(), "voices": {name: book for name, book in self.dump()["voices"].items() if name}}

    @property
    def lessons(self):
        return self.mine["lessons"]

    @property
    def run(self):
        return self.mine["runs"]

    def open_run(self):
        self.mine["runs"] += 1

    # Lessons

    def trusted(self, goal):
        return [n for n in self.lessons if n["goal"] == goal and n["state"] == "active"]

    def due(self, goal):
        """The lessons nobody has tested for longest."""
        return sorted(self.trusted(goal), key=lambda n: (n["checked"], n["id"]))[:CHECKS]

    def guesses(self, goal):
        waiting = [n for n in self.lessons if n["goal"] == goal and n["state"] == "guess"]
        return sorted(waiting, key=lambda n: (WHY.index(n["why"]), n["id"]))[:PROOFS]

    def suppose(self, goal, language, check, when, says, why, sources=()):
        """Keeps an idea for the next run, unless we already have it, or had it and it failed."""
        if not any(n["goal"] == goal and n["when"] == when and family(n["check"]) == family(check) for n in self.lessons):
            self._add(goal=goal, check=check, signs=[check], when=when, says=says, shortest="", languages=[language], state="guess", why=why, sources=list(sources))

    def learn(self, goal, language, check, signs, when, says, shortest=""):
        for note in self.lessons:
            if note["goal"] == goal and family(note["check"]) == family(check) and note["when"] == when:
                if note["state"] == "guess":
                    note["right"] += 1
                    for old in self.lessons:
                        if old["id"] in note["sources"] and old["state"] == "active":
                            old["state"] = "merged"
                note.update(state="active", misses=0, checked=self.run, signs=sorted({*note["signs"], *signs}), shortest=note["shortest"] or shortest)
                note["languages"] = sorted({*note["languages"], language})
                return note
        note = self._add(goal=goal, check=check, signs=sorted({check, *signs}), when=when, says=says, shortest=shortest, languages=[language], state="active")
        self._widen(note)
        return note

    def _add(self, **more):
        note = {"id": max((n["id"] for n in self.lessons), default=0) + 1, "born": self.run, "checked": self.run, "right": 0, "wrong": 0, "misses": 0, "sources": [], "why": "", **more}
        self.lessons.append(note)
        while len(self.lessons) > MOST_LESSONS:
            self.lessons.remove(min(self.lessons, key=lambda n: (n["state"] in ("active", "guess"), n["checked"], n["id"])))
        return note

    def _widen(self, new):
        """Two lessons that share one cause may be one wider fault. That is only a guess, so the next run has to test it."""
        for old in self.trusted(new["goal"]):
            shared = {f: v for f, v in new["when"].items() if old["when"].get(f) == v}
            if old is new or family(old["check"]) != family(new["check"]) or len(shared) != 1 or shared in (old["when"], new["when"]):
                continue
            self.suppose(new["goal"], new["languages"][0], new["check"], shared, "", "wider", [old["id"], new["id"]])

    def score(self, note, came_true, language):
        """Marks one prediction. Returns the lesson's state afterwards."""
        note["checked"] = self.run
        if came_true:
            note.update(right=note["right"] + 1, misses=0, languages=sorted({*note["languages"], language}))
        else:
            note.update(wrong=note["wrong"] + 1, misses=note["misses"] + 1)
            if note["state"] == "guess" or note["misses"] >= MISSES:
                note["state"] = "retired"
        return note["state"]

    def hints(self, goal, check):
        """Causes that held on other voices. They are only ideas here, and have to prove themselves again."""
        return [note["when"] for voice, book in self.all["voices"].items() if voice != self.voice for note in book["lessons"]
                if note["goal"] == goal and note["state"] == "active" and family(note["check"]) == family(check)]

    # Questions nobody has answered

    def leave_open(self, goal, language, check, when):
        self.mine["open"] = [*self.mine["open"], {"goal": goal, "language": language, "check": check, "when": when, "run": self.run}][-MOST_OPEN:]

    def resting_as_known(self, goal, language):
        """Dead ends from the last run. They get one run off, then another chance."""
        return [{**row, "signs": [row["check"]]} for row in self.mine["open"] if row["goal"] == goal and row["language"] == language and row["run"] == self.run - 1]

    # The map

    def suspects(self, language):
        """Amounts seen wrong and not yet explained, newest first."""
        return [number for code, number in reversed(self.mine.setdefault("amounts", [])) if code == language]

    def suspect(self, language, number):
        amounts = self.mine.setdefault("amounts", [])
        if [language, number] in amounts:
            amounts.remove([language, number])
        amounts.append([language, number])
        del amounts[:-MOST_AMOUNTS]

    # Digit rules

    def rules_for(self, language):
        """Digit rules proven in a related language and not tried in this one yet, the newest first. They are ideas here, not facts."""
        near = relatives(language)
        return [rule for rule in reversed(self.mine.get("rules", [])) if rule["language"] in near and language not in rule["tried"]]

    def keep_rule(self, language, fits, number, says):
        rules = self.mine.setdefault("rules", [])
        rules[:] = [r for r in rules if (r["language"], r["fits"]) != (language, fits)]
        rules.append({"language": language, "fits": fits, "number": number, "says": says, "tried": [language]})
        del rules[:-MOST_RULES]
        return rules[-1]

    def count(self, goal, language, row, column, takes, new_faults):
        cell = self.mine["cells"].setdefault(f"{goal}|{language}|{row}|{column}", [0, 0])
        cell[0] += takes
        cell[1] += new_faults

    def worth(self, goal, language, row, column, luck):
        """How much a new clip is worth here, from 0 to 1. High where we have hardly looked, or where faults we cannot explain turn up."""
        takes, bad = self.mine["cells"].get(f"{goal}|{language}|{row}|{column}", (0, 0))
        return 0.6 / (1 + takes / 2) + 0.4 * luck.betavariate(1 + bad, 1 + takes - bad)


def _checked(data):
    """A notebook from a file is somebody else's data, so take only what has the right shape."""
    try:
        data = json.loads(data) if isinstance(data, str) else data
        out = {"version": 1, "voices": {}}
        if data["version"] != 1:
            raise BadNotebook("This notebook was made by a newer version.")
        for voice, book in data["voices"].items():
            lessons = [_lesson(n) for n in book["lessons"][:MOST_LESSONS]]
            cells = {str(k): [_whole(v[0]), min(_whole(v[0]), _whole(v[1]))] for k, v in list(book["cells"].items())[:5000] if str(k).count("|") == 3}
            opened = [{"goal": str(r["goal"]), "language": str(r["language"]), "check": str(r["check"])[:80], "when": _when(r["when"]), "run": _whole(r["run"])} for r in book["open"][:MOST_OPEN]]
            amounts = [[str(code)[:10], _whole(number)] for code, number in book.get("amounts", [])[-MOST_AMOUNTS:]]
            rules = [_rule(r) for r in book.get("rules", [])[-MOST_RULES:]]
            out["voices"][str(voice)[:80]] = {"runs": _whole(book["runs"]), "lessons": lessons, "open": opened, "cells": cells, **({"amounts": amounts} if amounts else {}), **({"rules": rules} if rules else {})}
        return out
    except BadNotebook:
        raise
    except (KeyError, TypeError, ValueError, AttributeError, IndexError):
        raise BadNotebook("That file is not a notebook.") from None


def _whole(value):
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value < 10**7:
        raise BadNotebook("That file is not a notebook.")
    return value


def _when(when):
    if not isinstance(when, dict) or not when or not all(isinstance(v, list) and v and all(isinstance(x, str) for x in v) for v in when.values()):
        raise BadNotebook("That file is not a notebook.")
    return {str(k)[:40]: [x[:40] for x in v] for k, v in when.items()}


def _rule(rule):
    fits = {str(int(place)): sorted({_whole(d) for d in allowed}) for place, allowed in rule["fits"].items()}
    if not fits or any(int(place) not in PLACES or not allowed or allowed[-1] > 9 for place, allowed in fits.items()):
        raise BadNotebook("That file is not a notebook.")
    return {"language": str(rule["language"])[:10], "fits": fits, "number": _whole(rule["number"]), "says": str(rule["says"])[:300], "tried": [str(x)[:10] for x in rule["tried"][:20]]}


def _lesson(note):
    if note["state"] not in STATES or note["why"] not in WHY:
        raise BadNotebook("That file is not a notebook.")
    return {**{k: _whole(note[k]) for k in ("id", "born", "checked", "right", "wrong", "misses")}, "state": note["state"], "why": note["why"], "goal": str(note["goal"])[:20],
            "check": str(note["check"])[:80], "signs": [str(s)[:80] for s in note["signs"][:20]], "when": _when(note["when"]), "says": str(note["says"])[:300],
            "shortest": str(note["shortest"])[:400], "languages": [str(x)[:10] for x in note["languages"][:20]], "sources": [_whole(x) for x in note["sources"][:10]]}
