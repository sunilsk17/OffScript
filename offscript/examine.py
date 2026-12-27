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

from dataclasses import replace
from difflib import SequenceMatcher
from math import ceil, log

from . import facts
from .checks import OPINIONS, S1, S2, even, looped, missing, word_changes
from .budget import OutOfBudget
from .sarvam import ApiError, NoAccess
from .variants import Variant

CONTROLS, MOST, CLIPS, FAR = 4, 8, 2, 70000        # takes by the control, at least and at most, bad clips heard again, and take numbers no other part uses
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
    line = as_heard(line)
    if check == "loop":
        return bool(looped(line, said))
    if check in ("lost words", "added words", "changed words", "different meaning", "extra words"):
        return any(f.severity in (S1, S2) for f in word_changes(said, line.text, line.text) + missing(line, said))
    return None


def as_heard(line):
    """The message as a listener would write it. Nobody writes down the marks that a wild test stacks on letters, and with them no word would match."""
    return replace(line, text=line.text.replace("\u0301", ""))


def places(said, script):
    """Where a transcript leaves the script: positions in the script. Spelling and numbers do not count. A number has a check of its own."""
    a, b, out = facts.plain(script).split(), facts.plain(said).split(), set()
    for kind, a1, a2, b1, b2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        old, new = "".join(a[a1:a2]), "".join(b[b1:b2])
        if kind == "equal" or any(c.isdigit() for c in old) or SequenceMatcher(None, old, new, autojunk=False).ratio() >= 0.6:
            continue
        out |= set(range(a1, a2)) or {a1}
    return out


def agrees(lab, check, clip, said):
    """Does another listener hear the same fault in this clip? None when it cannot tell.

    In a long message every listener slips somewhere. Two slips in different places are no agreement, so for words the place has to match.
    """
    vote = wrong(lab, check, clip.line, said)
    if not vote or check.startswith("fact:") or check == "loop":      # a detail and a repeat say themselves where they are
        return vote
    script = as_heard(clip.line).text
    return bool(places(said, script) & places(clip.transcript or "", script))


RESTS_ON_EARS = ("lost words", "added words", "changed words", "different meaning", "extra words", "loop")
OTHERS = (("Saaras, numbers as digits", {"mode": "transcribe"}), ("Dictate", {"route": "dictate"}))


def fair(lab, clip):
    """Every check that a clip has to face, whoever spoke it. The voices are only comparable when they face the same ones."""
    even(clip)
    if not any(flag.severity in (S1, S2) for flag in clip.flags):
        clip.flags = [*clip.flags, *missing(as_heard(clip.line), clip.transcript)]
    second_opinion(lab, clip)


def second_opinion(lab, clip):
    """Every fault that rests on what one listener wrote down goes to two others, and the majority decides.

    One recogniser alone makes a voice look two to three times worse than it is (arXiv 2610.31470). Hearing a clip again costs
    far less than a new clip. An accusation that falls stays visible in `clip.overruled`, so a person can still listen to it:
    the others may have repaired what was really said wrong.
    """
    kept, clip.overruled = [], []
    for flag in clip.flags:
        votes = []
        if flag.severity in (S1, S2) and (flag.check.startswith("fact:") or flag.check in RESTS_ON_EARS):
            for name, how in OTHERS:
                vote = agrees(lab, flag.check, clip, ear(lab, clip, name, how))
                if vote:
                    votes = []
                    break       # two of three hear it
                votes += [name] if vote is False else []
        (clip.overruled if len(votes) == len(OTHERS) else kept).append(flag)
    clip.flags = kept


def ear(lab, clip, name, how):
    """What one more listener wrote down. Each is asked once for each clip."""
    clip.others = getattr(clip, "others", None) or {}
    if name not in clip.others:
        clip.others[name] = _hear(lab, clip, **how)
    return clip.others[name]


def hints(check, line):
    """The right answer, written the ways a listener may expect it."""
    fact = next((f for f in line.facts if f"fact:{f.key}" == check), None)
    if not fact or fact.kind not in ("number", "digits"):
        return []
    plain = fact.value.replace(",", "")
    return list(dict.fromkeys(text for text in (fact.written, plain, f"{int(plain):,}" if plain.isdigit() and fact.kind == "number" else "") if text))[:3]


def examine(lab, check, clips, control="control"):
    """Asks the questions above about clips that showed this fault. Costs about as much as five new clips."""
    bad, rate = [clip for clip in clips if clip.has(check)][:CLIPS], sum(clip.has(check) for clip in clips) / max(len(clips), 1)
    out = {"check": check, "rate": round(rate, 2), "control": None, "ears": {}, "hinted": None, "grade": "C"}
    if not bad:
        return out
    if control in lab.voices:
        takes = failed = 0
        for n in range(controls(rate)):
            clip = bad[n % len(bad)]
            if again := control_takes(lab, clip.line, clip.variant.speaker, FAR + n, control):
                takes, failed = takes + 1, failed + (again.has(check) or check in OPINIONS and any(f.severity in (S1, S2) for f in again.flags))      # another fault hides an opinion
        if takes >= 2:
            out["control"] = {"failed": failed, "takes": takes, "model": lab.voices[control].model}
    for name, how in OTHERS:
        votes = [vote for clip in bad if (vote := agrees(lab, check, clip, ear(lab, clip, name, how))) is not None]
        if votes:
            out["ears"][name] = {"wrong": sum(votes), "of": len(votes)}
    told = [vote for clip in bad if (words := hints(check, clip.line)) and (vote := wrong(lab, check, clip.line, _hear(lab, clip, keyterms=words))) is not None]
    if told:
        out["hinted"] = {"wrong": sum(told), "of": len(told)}
    out["grade"] = grade(out)
    return out


def controls(rate):
    """How many clean takes by an older voice mean something. A fault that strikes now and then could miss a few by luck."""
    return MOST if rate <= 0 else max(CONTROLS, min(MOST, CONTROLS if rate >= 0.99 else ceil(log(0.1) / log(1 - rate))))


def control_takes(lab, line, speaker, first, control="control"):
    """One line, said by the older voice in a plain way. None if it cannot."""
    try:
        clip = lab.take(line, Variant("plain", "plain", voice=control, speaker=speaker if lab.voices[control].speaker(line.language, speaker) else 0), first)
        fair(lab, clip)
        return clip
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
    if control and control["failed"] and control["failed"] / control["takes"] >= found.get("rate", 1) / 2:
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
