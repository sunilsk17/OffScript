"""Writes the report from stored takes and votes. Nothing here is typed by hand."""
import json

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
    out = [f"{r[k + ' failures']} of {r[k + ' takes']} {name} takes" for k, name in
           (("variant", "changed"), ("plain", "plain")) if k + " failures" in r]
    return "; ".join(out + [r["verdict"]])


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
    lines += ["", "## Screening", "", "| Line | Version | Facts correct | Clips counted |", "|---|---|---|---|"]
    for case, spec in c.cases.items():
        for v in [None, *c.variants(case)]:
            got = engine.good(engine.arm(case, v), "screen")
            facts = ", ".join(f"{f} {len(got) - engine.failed(got, f)} of {len(got)}" for f in spec["facts"])
            lines.append(f"| {case} | {v or 'plain'} | {facts or '-'} | {len(got)} |")
    lines += ["", "## Suspects", ""]
    if not suspects:
        lines.append("None. A clean result from a few takes is not proof that the voice is safe.")
    for s in suspects:
        lines += [f"### {s['id']}: {s['status']}", "", MEANING.get(s["status"], ""), "",
                  f"- Evidence: {evidence(s)}"]
        if s["notes"].get("other speaker"):
            lines.append(f"- Second speaker: {s['notes']['other speaker']}")
        if s["variant"]:
            shrunk = any(t.startswith("drop") for t in s["tried"])
            lines.append(f"- {'Shortest failing input found' if shrunk else 'Failing input, not shortened'}: `{c.text(s['case'], s['variant'], s['dropped'])}`")
        for who, v in s["notes"].get("listeners", {}).items():
            lines.append(f"- {who}: odd in {v['changed'][0]} of {v['changed'][1]} changed clips "
                         f"and {v['plain'][0]} of {v['plain'][1]} plain clips")
        lines += ["- Steps: " + "; ".join(f"{e['what']} ({e['detail']})" for e in store.events(s["id"])), ""]
    path = store.folder / "report.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (store.folder / "suspects.json").write_text(json.dumps(suspects, ensure_ascii=False, indent=1), encoding="utf-8")
    return path
