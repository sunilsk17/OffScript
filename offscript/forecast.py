"""A second forecaster. Sarvam Prism says how likely each new message is to go wrong, before anything is recorded.

Prism gets the same results we had, but never our rule or our reasons, and the messages come in a mixed order.
Its answers are sealed like the rule. Afterwards both are scored the same way, beside the simplest guess there is:
one answer for every message. If Prism does better than our rule, we say so.
"""

import json
import random
import time

from . import rules
from .sarvam import ApiError

LIKELY = 0.5        # from here on, Prism's answer counts as "this will go wrong"
FILE = "forecast.json"


def make(lab, rule, about, texts, question, results=()):
    """Asks once about all messages and seals the answers. None when Prism gives no usable answer."""
    order = list(range(len(texts)))
    random.Random(rule["fingerprint"]).shuffle(order)   # the rule lists its risky messages first, and that must not show
    names = {number: f"message {place}" for place, number in enumerate(order, 1)}
    state = {"about": about, "results so far": list(results), "new messages": {names[n]: texts[n] for n in order}}
    questions = {f"new{n}": {"type": "noul", "instructions": f"Look at {names[n]} under 'new messages'. {question}"} for n in order}
    try:
        answers = lab.judge(state, questions)
        chances = [round(float(answers[f"new{n}"]["noul"]), 3) for n in range(len(texts))]
    except (ApiError, KeyError, TypeError, ValueError):
        return None
    sealed = {"rule": rule["fingerprint"], "by": "a stand-in for Prism" if getattr(lab.api, "simulated", False) else "Prism",
              "chances": chances, "made": time.time()}
    return {**sealed, "fingerprint": rules._seal(sealed)}


def kept(lab, rule, ask):
    """The forecast saved beside the clips, for a proof that can stop and carry on. It is never made after recording began."""
    path = lab.folder / FILE
    if path.exists():
        saved = rules.check(json.loads(path.read_text(encoding="utf8")))
        return saved if saved["rule"] == rule["fingerprint"] else None
    if any(lab.folder.glob("*.wav")):
        return None
    made = ask()
    if made:
        path.write_text(json.dumps(made, indent=1), encoding="utf8")
    return made


def score(rows, forecast):
    """Each row says what the rule predicted, and whether a yes or a no turned out right. In between, nobody is right."""
    if not forecast:
        return None
    rules.check(forecast)
    right = lambda says: sum(row["yes"] if said else row["no"] for row, said in zip(rows, says))
    return {"by": forecast["by"], "of": len(rows), "rule": right([row["said"] for row in rows]),
            "prism": right([chance >= LIKELY for chance in forecast["chances"]]),
            "simple": max(right([True] * len(rows)), right([False] * len(rows))),
            "chances": forecast["chances"], "sealed": forecast["fingerprint"]}


def in_words(result):
    if not result:
        return ""
    name = result["by"][0].upper() + result["by"][1:]
    return f"Our rule got {result['rule']} of {result['of']}. {name} got {result['prism']}. The same guess for every message gets {result['simple']}."
