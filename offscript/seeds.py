"""The seed ideas new checks grow from. Each is one sentence about a mechanism, so a new check can change one thing about it.

These are generic examples. A private pack (private/pack.py, not in this repository) adds the real ones.

The number ideas are amounts that a public library puts into the wrong words. It was scanned once and is not needed to run this.
"""

import json
from pathlib import Path

NUMBERS = Path(__file__).resolve().parent.parent / "lines" / "numbers.json"

SEEDS = {
    "G1": "the documented length limit is not enforced the way it is written",
    "G2": "a message with nothing to say is accepted and billed",
    "G3": "the same request gives noticeably different results each time",
}
# A short, plain-language category for each seed, shown instead of the raw code on the New test page.
# Generic examples; a private pack adds the real ones. A seed with no entry falls back to its code.
CATEGORIES = {
    "G1": "Length limits",
    "G2": "Empty requests",
    "G3": "Repeatability",
}
# What to tell the owner of the service when a check from a seed breaks.
FIXES = {
    "G1": "Enforce the documented limit, counted the same way, on every route.",
    "G2": "Refuse a message with nothing to say instead of billing for it.",
    "G3": "Look at why the same request gives different results.",
}


def number_ideas(language=None):
    """Amounts worth trying first in a language, or in all of them. Ideas, not findings."""
    return [idea for idea in json.loads(NUMBERS.read_text(encoding="utf8"))["ideas"] if language in (None, idea["language"])]


def fits(idea, number):
    """Does the idea say that this amount goes wrong?"""
    if idea["after"] == "a hundreds digit":
        return number % 100 in idea["ends"] and number // 100 % 10 not in [0, *idea.get("except hundreds", [])]
    return number % 100 in idea["ends"] or number // 1000 % 100 in idea["ends"]
