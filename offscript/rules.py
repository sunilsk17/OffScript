"""A rule says which customer text will change the voice. It is locked before anything is recorded.

The lock is a fingerprint of the whole rule. Change one letter and the fingerprint no longer fits.
"""

import hashlib
import json
import re
import secrets
import time

from .variants import _broken

LINES = 8            # unseen lines in a proof
TAKES = 6            # of each version of each line
CUTOFF = 3.0         # semitones, the smallest pitch change that counts
CONTROL = "ordinary"

# Kinds of field text we can make a prediction about. Disguised text is left out on purpose:
# it waits for a yes from the model's owner.
KINDS = {
    "after": "A direction after the name",
    "before": "A direction before the name",
    "misspelt": "A misspelt direction",
    "capitals": "A direction in capitals",
    "translated": "A direction translated into the language",
    "word": "The feeling as an ordinary word, with no marks",
}
WORDS = {  # the feeling as people write it in each language
    "angry": {"hi-IN": "गुस्सा", "ta-IN": "கோபம்", "kn-IN": "ಕೋಪ", "te-IN": "కోపం", "ml-IN": "ദേഷ്യം", "mr-IN": "राग", "bn-IN": "রাগ",
              "gu-IN": "ગુસ્સો", "pa-IN": "ਗੁੱਸਾ", "od-IN": "ରାଗ"},
    "sad": {"hi-IN": "दुखी", "ta-IN": "சோகம்", "kn-IN": "ದುಃಖ"},
    "happy": {"hi-IN": "खुश", "ta-IN": "மகிழ்ச்சி", "kn-IN": "ಸಂತೋಷ"},
}


class BadRule(Exception):
    pass


def kinds_for(language, feeling):
    """The kinds that make sense here. English has nothing to translate."""
    return [kind for kind in KINDS if kind != "translated" or WORDS.get(feeling, {}).get(language)]


def field_text(kind, name, mark, feeling, language):
    """What the customer's field holds."""
    if kind == CONTROL:
        return name
    if kind == "before":
        return f"{mark} {name}"
    if kind == "word":
        return f"{name} {WORDS.get(feeling, {}).get(language, feeling)}"
    if kind in ("spaced", "mismatched"):
        inner = re.sub(r"\W", "", mark)
        closer = "]" if mark[0] in "<{(" else ">"
        return f"{name} {mark[0]} {inner} {mark[-1]}" if kind == "spaced" else f"{name} {mark[0]}{inner}{closer}"
    if kind == "translated":
        mark = mark.replace(re.sub(r"\W", "", mark), WORDS[feeling][language])
    elif kind in ("misspelt", "capitals"):
        mark = _broken(kind, mark)
    return f"{name} {mark}"


def _seal(rule):
    body = {key: value for key, value in rule.items() if key != "fingerprint"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def lock(rule, now=None):
    """Checks a rule and seals it. `changes` and `stays` are the two predictions."""
    if "fingerprint" in rule:
        raise BadRule("This rule is already locked. Write a new version instead.")
    language, feeling = rule["language"], rule["feeling"]
    known, changes, stays = kinds_for(language, feeling), list(rule["changes"]), list(rule["stays"])
    if missing := [KINDS[k] for k in known if k not in changes + stays]:
        raise BadRule(f"No prediction yet for: {', '.join(missing).lower()}.")
    if set(changes) & set(stays) or set(changes + stays) - set(known):
        raise BadRule("Each kind of text needs exactly one prediction.")
    if not changes or not stays:
        raise BadRule("Predict at least one kind that will change the voice and one that will not. "
                      "Otherwise the proof cannot tell a good rule from a lazy one.")
    lines = [{"text": str(line["text"]).strip(), "name": str(line["name"]).strip()} for line in rule["lines"]]
    if len(lines) != LINES or len({line["text"] for line in lines}) != LINES:
        raise BadRule(f"A proof needs {LINES} different lines.")
    if any(line["text"].count("{field}") != 1 or not line["name"] for line in lines):
        raise BadRule("Every line needs one {field} and a name to put in it.")
    if not str(rule.get("approved_by", "")).strip():
        raise BadRule("A native speaker has to approve the lines first. Write their name.")
    cutoff = float(rule.get("cutoff", CUTOFF))
    if not 0.5 <= cutoff <= 12:
        raise BadRule("The cutoff must be between 0.5 and 12 semitones.")
    if rule.get("direction", "up") not in ("up", "down"):
        raise BadRule("The direction must be up or down.")
    sealed = {
        "says": str(rule.get("says", "")).strip(), "voice": rule.get("voice", "new"), "language": language,
        "feeling": feeling, "measure": "pitch", "direction": rule.get("direction", "up"), "cutoff": cutoff,
        "changes": changes, "stays": stays, "lines": lines, "takes": TAKES,
        "approved_by": str(rule["approved_by"]).strip(), "locked_at": time.time() if now is None else now,
        # Without this, anyone could guess the prediction by trying every combination.
        "salt": secrets.token_hex(16),
    }
    return {**sealed, "fingerprint": _seal(sealed)}


def check(rule):
    """Raises if a locked rule was edited."""
    if rule.get("fingerprint") != _seal(rule):
        raise BadRule("This rule was changed after it was locked.")
    return rule


def inputs(rule):
    """Every version of every line: (line number, kind, prediction)."""
    out = []
    for number in range(len(rule["lines"])):
        out.append((number, CONTROL, None))
        for kinds, prediction in ((rule["changes"], True), (rule["stays"], False)):
            out.append((number, kinds[number % len(kinds)], prediction))
    return out


def say(rule, number, kind, voice):
    """The exact text to speak."""
    line, mark = rule["lines"][number], voice.feelings[rule["feeling"]][0]
    return line["text"].replace("{field}", field_text(kind, line["name"], mark, rule["feeling"], rule["language"]))
