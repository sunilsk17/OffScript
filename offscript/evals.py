"""How good is the loop when its own listeners make mistakes? Free, on pretend voices whose faults we planted.

A tester that is only tried with a perfect listener looks better than it is. So here every listener slips: some slips are shared by
all of them and some are their own, and some words are misheard every time. We know which faults are real, so we can count what was
found, and what was blamed on a voice that did nothing wrong. This says nothing about a real voice.
"""

import tempfile
from pathlib import Path

from .budget import Budget
from .compare import truth
from .explore import Explorer
from .fake import LISTENER, FakeSarvam, voices
from .lab import Lab
from .limits import Limits

EARS = {"perfect": (0, 0), "some mistakes": (0.02, 0.02), "many mistakes": (0.05, 0.03)}     # share of words misheard now and then, and always
CASES = [(Limits, ()), (Explorer, ()), *((Limits, (bug,)) for bug in ("code", "echo", "filler", "english", "tail", "zero")), *((Explorer, (bug,)) for bug in ("digits", "ending", "loop")),
         (Limits, ("code", "deaf"))]        # the last one hides a fault of the voice where the listener is deaf
LANGUAGES = ("te-IN", "kn-IN", "mr-IN", "ml-IN")       # not Bengali: its messages have a comma after the code, and the planted fault skips those
CLIPS, LOOKS = 200, 20


def jobs(rounds, seed=1):
    return [(case, ears, seed * 100 + n) for case in range(len(CASES)) for ears in EARS for n in range(rounds)]


def one(job):
    case, ears, seed = job
    (goal, bugs), (now_and_then, always) = CASES[case], EARS[ears]
    with tempfile.TemporaryDirectory() as folder:
        lab = Lab(FakeSarvam(bugs, seed, mishears=now_and_then, hard=always, often=0.7), voices(), Budget(1e9), Path(folder))
        agent = goal(lab, LANGUAGES[seed % len(LANGUAGES)], seed=seed, max_clips=CLIPS, looks=LOOKS, exam=True)
        agent.run()
        held = [(truth(agent, entry), (entry.get("exam") or {}).get("grade")) for entry in agent.memory if entry["held"]]
    real = {fault for fault, _ in held if fault and fault not in LISTENER}
    false = [grade for fault, grade in held if not fault or fault in LISTENER]
    return {"ears": ears, "planted": len([bug for bug in bugs if bug not in LISTENER]), "found": len(real), "false": len(false), "false_top": sum(grade in ("A", "B") for grade in false),
            "clips": agent.made}


def summary(rows):
    """For each kind of listener: runs, planted, found, false alarms, and false alarms with a good grade."""
    return {ears: {"runs": len(mine), **{name: sum(row[name] for row in mine) for name in ("planted", "found", "false", "false_top", "clips")}}
            for ears in EARS if (mine := [row for row in rows if row["ears"] == ears])}
