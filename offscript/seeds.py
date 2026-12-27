"""The seed ideas new checks grow from. Each is one sentence about a mechanism, so a new check can change one thing about it.

These are generic examples. A private pack (private/pack.py, not in this repository) adds the real ones.
"""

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
