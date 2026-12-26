"""Cross-examination: is it the voice's fault, or the listener's?

A fault that came back is only as good as the ears that heard it. So before the agent spends clips on a cause, it asks:

1. A control. An older voice says the same words to the same listener. If that goes wrong too, this voice is not the problem.
2. Other ears. Saaras writes the bad clips down again in its number mode, and Dictate does it by another route.
3. A leading question. Saaras is told the right answer and listens once more. If it still hears something else, that is strong.

Everything here is a Sarvam product. The ears may share a weakness, so agreement alone is never enough for the best grade.

    A         the control is clean, both other ears hear the fault, and a hint does not change that
    B         the control is clean, and at least one other ear hears it. Or only the control could be asked
    C         a lead: the control is clean and nothing else supports it, or there was no control
    listener  the control goes wrong too and the other ears hear nothing wrong
    older     the control goes wrong too, and the other ears hear it: probably an old fault, not a new one
"""

from .checks import word_changes, S1, S2
from .budget import OutOfBudget
from .sarvam import ApiError, NoAccess
from .variants import Variant

CONTROLS, CLIPS, FAR = 4, 2, 70000        # takes by the control, bad clips heard again, and take numbers no other part uses
GRADES = {
    "A": "Every check agrees: the voice says it wrong", "B": "Most checks agree: the voice probably says it wrong", "C": "A lead: only one listener heard it",
    "listener": "Probably the listener's mistake, and not the voice's", "older": "An older voice does it too, so it is probably not new",
}


def wrong(lab, check, line, said):
    """Does this transcript show the same fault? None when it cannot tell."""
    if not said:
        return None
    if check.startswith("fact:"):
        status = next((r.status for r in lab.settle(line, said) if f"fact:{r.key}" == check), None)
        return {"changed": True, "kept": False}.get(status)
    if check in ("lost words", "added words", "changed words", "different meaning", "extra words", "loop"):
        return any(f.severity in (S1, S2) for f in word_changes(said, line.text, line.text))
    return None


def hints(check, line):
    """The right answer, written the ways a listener may expect it."""
    fact = next((f for f in line.facts if f"fact:{f.key}" == check), None)
    if not fact or fact.kind not in ("number", "digits"):
        return []
    plain = fact.value.replace(",", "")
    return list(dict.fromkeys(text for text in (fact.written, plain, f"{int(plain):,}" if plain.isdigit() and fact.kind == "number" else "") if text))[:3]


def examine(lab, check, clips, control="control"):
    """Asks the questions above about clips that showed this fault. Costs about as much as five new clips."""
    bad = [clip for clip in clips if clip.has(check)][:CLIPS]
    out = {"check": check, "control": None, "ears": {}, "hinted": None, "grade": "C"}
    if not bad:
        return out
    if control in lab.voices:
        takes = failed = 0
        for n in range(CONTROLS):
            clip = bad[n % len(bad)]
            if again := control_takes(lab, clip.line, clip.variant.speaker, FAR + n, control):
                takes, failed = takes + 1, failed + again.has(check)
        if takes >= 2:
            out["control"] = {"failed": failed, "takes": takes, "model": lab.voices[control].model}
    for name, how in (("Saaras, numbers as digits", {"mode": "transcribe"}), ("Dictate", {"route": "dictate"})):
        votes = [vote for clip in bad if (vote := wrong(lab, check, clip.line, _hear(lab, clip, **how))) is not None]
        if votes:
            out["ears"][name] = {"wrong": sum(votes), "of": len(votes)}
    told = [vote for clip in bad if (words := hints(check, clip.line)) and (vote := wrong(lab, check, clip.line, _hear(lab, clip, keyterms=words))) is not None]
    if told:
        out["hinted"] = {"wrong": sum(told), "of": len(told)}
    out["grade"] = grade(out)
    return out


def control_takes(lab, line, speaker, first, control="control"):
    """One line, said by the older voice in a plain way. None if it cannot."""
    try:
        return lab.take(line, Variant("plain", "plain", voice=control, speaker=speaker if lab.voices[control].speaker(line.language, speaker) else 0), first)
    except (ApiError, NoAccess):
        return None     # an older voice may not know a speaker or a language. Then there is no control


def _hear(lab, clip, **how):
    try:
        return lab.hear(clip.path.read_bytes(), clip.line.language, **how)
    except OutOfBudget:
        raise
    except (ApiError, NoAccess, KeyError):
        return None     # this ear is not available. The others still are


def grade(found):
    most = lambda row: row["wrong"] * 2 > row["of"]
    agree, control = [most(row) for row in found["ears"].values()], found["control"]
    if control and control["failed"] * 2 >= control["takes"]:
        return "older" if any(agree) or not agree else "listener"
    if agree and not any(agree):
        return "listener" if control is None or control["failed"] else "C"
    if control is None:
        return "B" if len(agree) > 1 and all(agree) else "C"
    if not agree:
        return "B" if not control["failed"] else "C"
    hint = found["hinted"]
    return "A" if len(agree) > 1 and all(agree) and not control["failed"] and (hint is None or most(hint)) else "B"


def in_words(found):
    """What was asked and what came out, for a person."""
    says = []
    if found["control"]:
        says.append(f"An older voice said the same words wrong in {found['control']['failed']} of {found['control']['takes']} takes")
    says += [f"{name} heard the fault in {row['wrong']} of {row['of']} clips" for name, row in found["ears"].items()]
    if found["hinted"]:
        says.append(f"Told the right answer, Saaras still heard it wrong in {found['hinted']['wrong']} of {found['hinted']['of']}")
    return ". ".join(says) + ("." if says else "")
