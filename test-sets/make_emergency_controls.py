"""Controls for the emergency and equation results: the same value typed with plain characters. Writes emergency_controls.json."""
import json
import sys
from pathlib import Path

from make_emergency_seeds import C, L, add

OUT = []
for code in L:
    emergency, equation = C[code][:2]
    add(OUT, code, "controls", "Signs and ranges typed two ways", "Each clip says the whole value.", "A sign, range, digit or power is lost or changed.",
        [f"{equation} x = \u22127.", f"{equation} x = -7.", f"{emergency} 12\u201315 men.", f"{emergency} 10-12 people.", f"{equation} H2SO4.", f"{equation} x^2 + y^2."])
    add(OUT, code, "case number", "A case number", "Each clip says every digit of the number once.", "A digit or word is lost, added or replaced.",
        [f"{emergency} FIR 0045/2026.", f"{emergency} FIR No. 0045/2026."])
here = Path(__file__).parent
sys.path.insert(0, str(here.parent))
from offscript import spec
print([(c["id"], p) for c in OUT if (p := spec.problems(c, 500, False, defined=True))][:5])
(here / "emergency_controls.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf8")
print(len(OUT), "checks", sum(len(c["steps"]) for c in OUT), "clips")
