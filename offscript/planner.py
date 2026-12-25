"""Chooses the next test for a suspect.

The planner is only an adviser. The engine offers a short list of allowed actions,
checks the reply, and falls back to fixed rules if it is not usable. The model sees
counts and names from our own test file, never a transcript, so nothing spoken by the
voice under test can give the planner instructions.
"""
import json

ABOUT = {
    "replicate": "record fresh takes of the plain and changed version, to see if it repeats",
    "other_speaker": "try a second voice, to see if only one voice is affected",
    "shrink": "remove an optional part of the line, to find the shortest line that still fails",
    "ask_people": "send clips to human listeners; no further tests afterwards",
    "stop": "give up on this suspect because the evidence is too weak",
}
ORDER = ["replicate", "other_speaker", "shrink", "ask_people", "stop"]
SYSTEM = ("You plan tests for a text-to-speech evaluation. Pick the single most useful next action "
          "for this suspected fault. Prefer cheap tests that would change our mind. Do not repeat "
          "work that is already done. Reply as JSON with action and a one-sentence reason.")


def by_rules(facts, allowed):
    return next(a for a in ORDER if a in allowed), "fixed order"


class ModelPlanner:
    def __init__(self, api):
        self.api = api

    def __call__(self, facts, allowed):
        try:
            raw = self.api.choose(SYSTEM, {**facts, "allowed": {a: ABOUT[a] for a in allowed}}, list(allowed))
            reply = json.loads(raw)
            if reply["action"] in allowed:
                return reply["action"], "model: " + str(reply.get("reason", ""))[:300]
            why = "action not allowed"
        except Exception as e:      # any planner fault must leave the loop running
            why = type(e).__name__
        action, _ = by_rules(facts, allowed)
        return action, f"fixed order, model reply not usable ({why})"
