"""Writes the report from stored takes and votes. Nothing here is typed by hand."""
import json

from .engine import AGREE, MIN_PAIRS
from .fieldguard import clean

MEANING = {
    "confirmed": "At least two people heard it, and it repeated in fresh takes.",
    "rejected": "People did not hear a problem.",
    "listeners disagree": "People did not agree, so it is not a bug yet.",
    "needs people": "It repeated in fresh takes. Not a bug until people have listened.",
    "suspect": "Flagged in screening. Not checked further yet.",
    "did not repeat": "Fresh takes did not show it.",
    "not enough clean takes": "Too many clips failed or came with a service warning.",
    "stopped": "The planner judged it not worth more clips.",
}


def evidence(s):
    r = s["notes"].get("repeat")
    if not r:
        return "screening only"
    if s["kind"] == "fact":
        out = [f"{r[k + ' failures']} of {r[k + ' takes']} {name} takes" for k, name in
               (("variant", "changed"), ("plain", "plain")) if k + " failures" in r]
    elif s["kind"] == "voice":
        out = [f"{k} {v['change']:+} ({v['n'][0]} and {v['n'][1]} takes)" for k, v in r.get("moved", {}).items()]
    else:
        out = [f"{r['variant takes']} and {r['plain takes']} takes compared"]
    return "; ".join(out + [r["verdict"]])


def meaning(engine):
    table = engine.meaning()
    if table is None:
        return ["## Meaning", "", "Not run, or listeners have not finished."]
    lines = ["## Meaning", "", "Pairs where every fact was correct. A shift counts only when all listeners agree "
             f"on at least {AGREE:.0%} of {MIN_PAIRS} or more pairs.", "",
             "| Version | Question | Agreed more | Agreed less | Pairs | Result |", "|---|---|---|---|---|---|"]
    for arm, qs in table.items():
        for q, r in qs.items():
            lines.append(f"| {arm} | {q} | {r['more']} | {r['less']} | {r['pairs']} | {r['verdict']} |" if "more" in r else
                         f"| {arm} (check) | {q} | - | - | {r['pairs']} | "
                         f"someone heard a difference in {r['heard a difference']} |")
    return lines


def write(engine):
    c, store = engine.c, engine.store
    takes, suspects = store.takes(), store.suspects()
    count = lambda status: sum(t["status"] == status for t in takes)
    lines = [f"# {c.name}: what else moved", "",
             f"{len(takes)} clips: {count('ok')} counted, {count('warned')} left out because the service "
             f"warned about them, {len(takes) - count('ok') - count('warned')} failed.",
             f"{len(suspects)} suspects from {sum(len(c.variants(k)) for k in c.cases)} comparisons."]
    if not c.reviewed_by:
        lines.append("**Draft wording: no native speaker has approved these lines, so nothing here is final.**")
    lines += ["", "## Screening", "", "| Line | Version | Facts correct | Clips counted | Left out |",
              "|---|---|---|---|---|"]
    for case, spec in c.cases.items():
        for v in [None, *c.variants(case)]:
            got = engine.good(engine.arm(case, v), "screen")
            out = len(store.takes(engine.arm(case, v), "screen")) - len(got)
            facts = ", ".join(f"{f} {len(got) - engine.failed(got, f)} of {len(got)}" for f in spec["facts"])
            lines.append(f"| {case} | {v or 'plain'} | {facts or '-'} | {len(got)} | {out} |")
    lines += ["", "## Suspects", ""]
    if not suspects:
        lines.append("None. A clean result from a few takes is not proof that the voice is safe.")
    for s in suspects:
        lines += [f"### {s['id']}: {s['status']}", "", MEANING.get(s["status"], ""), "",
                  f"- Evidence: {evidence(s)}"]
        if s["notes"].get("risk") is not None:
            lines.append(f"- Prism's guess that a listener would be misled: {s['notes']['risk']:.0%}. "
                         "Used only to order the listening queue.")
        if s["notes"].get("other speaker"):
            lines.append(f"- Second speaker: {s['notes']['other speaker']}")
        if s["variant"]:
            shrunk = any(t.startswith("drop") for t in s["tried"])
            lines.append(f"- {'Shortest failing input found' if shrunk else 'Failing input, not shortened'}: `{c.text(s['case'], s['variant'], s['dropped'])}`")
        if s["kind"] in ("voice", "spoken"):
            spec = c.cases[s["case"]]
            same = clean(spec["payloads"][s["variant"]]) == clean(spec["ordinary"])
            lines.append("- Cleaning the field first: " + ("gives exactly the ordinary name, so the fault cannot occur"
                                                           if same else "changes the text, but needs its own test"))
        for who, v in s["notes"].get("listeners", {}).items():
            lines.append(f"- {who}: odd in {v['changed'][0]} of {v['changed'][1]} changed clips "
                         f"and {v['plain'][0]} of {v['plain'][1]} plain clips")
        lines += ["- Steps: " + "; ".join(f"{e['what']} ({e['detail']})" for e in store.events(s["id"])), ""]
    lines += meaning(engine)
    path = store.folder / "report.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (store.folder / "suspects.json").write_text(json.dumps(suspects, ensure_ascii=False, indent=1), encoding="utf-8")
    return path
