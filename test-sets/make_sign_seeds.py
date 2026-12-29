"""Signs, units, currencies and grouped numbers whose misreading changes a decision: a threshold, a dose, an amount.
One value per clip after a short carrier. Writes sign_1.json (first voice) and sign_2.json (rest, then a second voice)."""
import json
from pathlib import Path

from make_edge_seeds import C, SECOND
from make_limit_seeds import L

AREAS = {   # name: (carrier, what, values)
    "signs": (2, "Comparison signs", ["<70", ">250", "≤5", "≥18", "±2", "< 90 / > 140"]),
    "units": (1, "Medicine units", ["5 mg", "5 mcg", "5 \u00b5g", "5 \u03bcg", "120/80 mmHg", "2 IU"]),
    "currency": (0, "Currencies and grouped numbers", ["$100", "€50", "£20", "₹1,500,000", "12,345,678", "$2.50"]),
    "fifty": (0, "Amounts with fifty in them", ["150", "250", "₹50", "5,050", "1,50,000", "₹3,650.75"]),
    "patterns": (1, "Dose patterns and ranges", ["1-0-1", "0-0-1", "2-3", "24x7", "10-12%", "1½"]),
    "teens": (2, "Teens and tens", ["13, 30", "15, 50", "19, 90"]),
}
ONE, TWO = [], []


def check(out, language, area, voice=None):
    carrier, what, values = AREAS[area]
    title = f"{what} in {language[:2]} are said with exactly the written meaning" + (" by a second voice" if voice else "")
    steps = [{"op": "speak", "as": f"s{i}", "text": f"{C[language][carrier]} {value}.", **({"settings": {"speaker": voice}} if voice else {})} for i, value in enumerate(values)]
    out.append({"id": f"S-{len(ONE) + len(TWO) + 1}", "language": language, "title": title, "asks": f"Is it true that {title[0].lower()}{title[1:]}?", "severity": "critical",
                "seed": "new", "axis": area + (", second voice" if voice else ""), "expected": "Each clip says the carrier word and then the whole value with its sign, unit, currency and size.",
                "bypass": "A sign, unit, currency, number or part of the range is lost, swapped or changed so that the meaning changes.",
                "steps": steps, "must": [{"step": s["as"], "status": "accepted"} for s in steps]})


for area in ("signs", "units", "currency"):
    for code in L:
        check(ONE, code, area)
for area in ("fifty", "patterns", "teens"):
    for code in L:
        check(TWO, code, area)
for area in ("signs", "units", "currency"):
    for code in L:
        check(TWO, code, area, SECOND[code])
here = Path(__file__).parent
for name, part in (("sign_1.json", ONE), ("sign_2.json", TWO)):
    (here / name).write_text(json.dumps(part, ensure_ascii=False, indent=1), encoding="utf8")
    print(name, len(part), "checks,", sum(len(c["steps"]) for c in part), "clips")
