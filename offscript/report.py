"""Writes up a run: report.md for people, findings.json for replays."""

import json
from dataclasses import asdict
from statistics import median

from . import stats
from .budget import OutOfBudget
from .checks import S1, S2, sounds_asked
from .review import HINT, agreement, agreement_says, queue, read_votes, tally, verdict
from .sarvam import ApiError, NoAccess
from .variants import FAMILIES, NO_WORDS

WRONG = {  # check: what went wrong, in plain words. The live log uses these too.
    "no speech": "there was no speech",
    "speaks when there is nothing to say": "it made up words when there was nothing to say",
    "direction read aloud": "a stage direction was read out loud",
    "loop": "a phrase was repeated over and over",
    "different meaning": "the meaning was different",
    "added words": "there were extra words",
    "extra words": "something extra was said",
    "lost words": "some words were missing",
    "changed words": "some words were different",
    "cut ending": "the end was cut off",
    "long silence": "there was a long silence",
    "distortion": "the sound was distorted",
    "customer text changed the voice": "a stage direction inside customer text changed the voice",
    "question sounds like a statement": "the question sounded like a statement",
    "feeling does not stop": "the feeling carried on after it should have stopped",
    "setting ignored:faster": "it did not get faster", "setting ignored:slower": "it did not get slower",
    "setting ignored:louder": "it did not get louder", "setting ignored:quieter": "it did not get quieter",
    "setting ignored:higher": "the pitch did not go up", "setting ignored:lower": "the pitch did not go down",
}
LEVELS = {"S1": "changes a fact", "S2": "breaks the clip", "S3": "noticeable", "S4": "minor"}


def wrong(check):
    if check.startswith("fact:"):  # joined lines put the line's id in front
        name = check[5:].split(" ", 1)
        return f"the {(name[1] if len(name) > 1 and '-' in name[0] else check[5:]).replace('_', ' ')} changed"
    return WRONG.get(check, check)


def add_meanings(agent):
    """Puts the English meaning next to each line that is not in English. The report is still written if this fails."""
    known = {}
    for found in agent.findings:
        line = found.line
        if line.language == "en-IN" or line.text == NO_WORDS or not hasattr(agent.lab.api, "translate"):
            continue
        try:
            if line.text not in known:
                known[line.text] = agent.lab.meaning(line)
        except (ApiError, NoAccess, OutOfBudget) as problem:
            agent.log(f"No English meanings in this report: {problem}")
            return
        found.meaning = known[line.text]


def save(agent, folder, run):
    """Everything needed to rebuild the report later, once people have listened."""
    lab = agent.lab
    agent.findings.sort(key=lambda f: (f.severity, f.holds is False, -f.failed / f.takes))
    findings = [{
        "number": number, "check": f.check, "severity": f.severity, "line": asdict(f.line), "variant": asdict(f.variant),
        "label": f.variant.label(), "meaning": f.meaning, "asked": f.variant.in_words() or "nothing special", "family": f.variant.family, "failed": f.failed, "takes": f.takes,
        "control_failed": f.control_failed, "control_takes": f.control_takes, "verdict": f.verdict, "chance": f.chance,
        "holds": f.holds, "known": f.known, "about_apps": f.about_apps, "coin_flip": f.coin_flip, "detail": f.detail,
        "compared": f.compared, "workaround": f.workaround, "smallest": f.smallest,
        "smallest_line": asdict(f.smallest_line or f.line), "smallest_failed": f.smallest_failed, "smallest_takes": f.smallest_takes,
        "also": f.also, "signs": f.signs, "request": lab.body(f.smallest_line or f.line, f.variant),
        "clips": [{"file": c.path.name, "request_id": c.request_id, "heard": c.transcript} for c in f.clips],
    } for number, f in enumerate(agent.findings, 1)]
    first_tries = {}
    for clip in agent.clips.values():
        if clip.take < 1000 and not clip.variant.odd and not clip.variant.broken:
            row = first_tries.setdefault(clip.variant.voice, {"good": 0, "all": 0, "waits": []})
            row["all"] += 1
            row["good"] += not any(f.severity in (S1, S2) for f in clip.flags)
            row["waits"] += [clip.wait] if clip.wait else []
    answers = [sounds_asked(clip) for clip in agent.clips.values()]
    data = {
        "run": run, "stopped": agent.stopped, "new_takes": lab.made, "clips": len(agent.clips), "spent": round(lab.budget.spent, 2),
        "by_kind": lab.budget.by_kind, "price_known": bool(lab.voices[agent.main].price_per_1000), "findings": findings,
        "cleared": agent.cleared, "unfinished": agent.unfinished, "contract": agent.contract, "errors": agent.errors,
        "coverage": [[*key, row] for key, row in agent.coverage().items()],
        "first_tries": {name: {"good": r["good"], "all": r["all"], "wait": median(r["waits"]) if r["waits"] else None} for name, r in first_tries.items()},
        "went_up": [answers.count(True), len(answers) - answers.count(None)],
        "unchecked_lines": sorted({line.id for line in agent.lines if not line.checked}),
    }
    (folder / "findings.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf8")
    (folder / "review.json").write_text(json.dumps(queue(agent), ensure_ascii=False, indent=1), encoding="utf8")
    return write(folder, run)


def write(folder, run):
    data = json.loads((folder / "findings.json").read_text(encoding="utf8"))
    items, votes = json.loads((folder / "review.json").read_text(encoding="utf8")), read_votes(run)
    counts, passed = tally(items, votes)
    path = folder / "report.md"
    path.write_text(_page(data, counts, passed, agreement_says(agreement(items, votes))), encoding="utf8")
    return path


def _page(data, counts, passed, people=()):
    findings = data["findings"]
    solid = [f for f in findings if f["holds"] is not False and not f["known"] and not f["about_apps"]]
    groups = [
        ("Problems found", solid, "These came back in fresh takes. A machine found them, so each one still needs a listener."),
        ("Text safety", [f for f in findings if f["about_apps"] and not f["known"]],
         "What happens when an app sends customer text straight to the voice. The fix is usually in the app: clean the text first."),
        ("Already described in the docs", [f for f in findings if f["known"]], "Listed so nobody reports them twice."),
        ("Weak signs", [f for f in findings if f["holds"] is False and not f["known"] and not f["about_apps"]],
         "Came back at least twice, but could be luck once we allow for how many things we tried."),
    ]
    out = ["# OffScript report", "", _summary(data, solid), ""]
    for title, group, note in groups:
        if group:
            out += [f"## {title}", "", note, ""]
            for f in group:
                out += _finding(f, counts.get(f["number"]))
    out += _hint(data, counts.get(HINT)) + _undecided(data) + _quiet(data) + _rest(data, passed, people)
    return "\n".join(out) + "\n"


def _summary(data, solid):
    worst = sum(f["severity"] == S1 for f in solid)
    text = (f"{data['clips']} clips checked, {len(solid)} problems that hold up in fresh takes ({worst} change a fact), "
            f"{len(data['cleared'])} suspicions dismissed. Run ended because: {data['stopped']}.\n")
    for name, row in data["first_tries"].items():
        wait = f", typical wait {row['wait']:.1f} s" if row["wait"] else ""
        text += f"\n- Voice `{name}`: {stats.say(row['good'], row['all'])} clean on the first try{wait}"
    return text


def _title(check):
    return wrong(check)[0].upper() + wrong(check)[1:]


def _hint(data, votes):
    up, judged = data.get("went_up", (0, 0))
    if not up:
        return []
    return ["## A hint, not a bug", "", f"The voice went up at the end, as a question does, in {up} of {judged} statements. "
            "This check says yes too often, so it counts for nothing until people have listened.", "", f"- By ear: {verdict(votes)}", ""]


def _undecided(data):
    """A reader must see these, because a run that stops early would otherwise look clean."""
    if not data.get("unfinished"):  # runs saved by an older version have none
        return []
    return ["## Suspicions we could not finish", "", "The run ended, or a request failed, before we could tell. Neither found nor dismissed.", "",
            *(f"- {_title(check)} on `{line}` ({label}): " + (f"{failed} of {takes} fresh takes so far" if takes else "no fresh takes yet")
              for check, line, label, failed, takes in data["unfinished"]), ""]


def _finding(f, votes):
    out = [f"### {f['number']}. {_title(f['check'])} ({f['severity']}, {LEVELS[f['severity']]})", ""]
    out.append(f"- Line: {f['line']['text']}")
    if f.get("meaning"):
        out.append(f"- In English: {f['meaning']} (machine translation, by Sarvam Translate)")
    out += [f"- Asked for: {f.get('asked', f['label'])}", f"- Fails: {stats.say(f['failed'], f['takes'])}"]
    if f["control_takes"]:
        out.append(f"- Same line without it: {f['control_failed']} of {f['control_takes']} takes. So it is: {f['verdict']}")
    else:
        out.append(f"- Verdict: {f['verdict']}")
    if f["detail"]:
        out.append(f"- What we measured: {f['detail']}")
    if f["signs"]:
        out.append(f"- Same takes also show: {', '.join(map(wrong, f['signs']))}")
    if f["coin_flip"]:
        out.append("- Comes and goes: the same request passes on some tries, so one test would not show it")
    if f["smallest"] and f["smallest"] != f["line"]["text"]:
        out.append(f"- Smallest text that still fails: **{f['smallest']}** ({f['smallest_failed']} of {f['smallest_takes']} fresh takes)")
    out += [f"- With {label}: {k} of {n} fail" for label, k, n in f["compared"]]
    if f["workaround"]:
        out.append(f"- Works instead: {f['workaround']}")
    if f["also"]:
        out.append(f"- Also flagged once, not retested: {', '.join(dict.fromkeys(f['also']))}")
    out.append(f"- By ear: {verdict(votes)}")
    heard = next((c["heard"] for c in f["clips"] if c["heard"]), None)
    if heard:
        out.append(f"- One bad take, as written down by the recogniser: {heard}")
    ids = [c["request_id"] for c in f["clips"] if c["request_id"]]
    if ids:
        out.append(f"- Request IDs: {', '.join(ids[:5])}")
    return out + [f"- Try it again: `offscript replay {f['number']}`", ""]


def _quiet(data):
    out = ["## What held up", "", "No flags here. The last column is how high the failure rate could still be (95%).", "",
           "| Test | Language | Clips | Could still be |", "| --- | --- | --- | --- |"]
    rows = [f"| {FAMILIES.get(family, family)} | {language} | {row['takes']} | {stats.could_miss(row['takes']):.0%} |"
            for family, language, row in sorted(data["coverage"], key=lambda r: r[:2]) if row["takes"] and not row["flagged"]]
    return out + rows + [""] if rows else []


def _rest(data, passed, people=()):
    out = []
    if data["contract"]:
        out += ["## Requests that should be refused", "", "| Request | Reply | As expected |", "| --- | --- | --- |"]
        out += [f"| {name} | {status} | {'yes' if good else '**no**'} |" for name, status, good in data["contract"]] + [""]
    out += ["## Limits of this run", ""]
    if passed[1]:
        out.append(f"- Listeners heard a problem in {passed[0]} of {passed[1]} clips the machine had passed.")
    else:
        out.append("- Nobody has listened to the passing clips yet, so we do not know what the machine missed.")
    out += [f"- {text}" for text in people]
    if data["unchecked_lines"]:
        out.append(f"- {len(data['unchecked_lines'])} lines still need a native speaker's approval.")
    if data["errors"]:
        out.append(f"- {len(data['errors'])} requests failed and were skipped.")
    untried = sum(row["planned"] - row["tried"] for *_, row in data["coverage"])
    out.append(f"- {untried} planned combinations were not tried.")
    out.append(f"- Estimated cost: Rs {data['spent']:.2f}" + ("" if data["price_known"] else ", using a high guess for the new model's price") + ".")
    return out
