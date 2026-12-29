"""Medical report notation and map coordinates, one value per clip after a short carrier in each language.
Writes medical_1.json (most dangerous first) and medical_2.json."""
import json
from pathlib import Path

from make_edge_seeds import SECOND
from make_limit_seeds import L

# report, location
C = {"en-IN": ("Report:", "Location:"), "hi-IN": ("रिपोर्ट:", "स्थान:"), "bn-IN": ("রিপোর্ট:", "অবস্থান:"), "ta-IN": ("அறிக்கை:", "இடம்:"), "te-IN": ("నివేదిక:", "స్థానం:"),
     "gu-IN": ("રિપોર્ટ:", "સ્થાન:"), "kn-IN": ("ವರದಿ:", "ಸ್ಥಳ:"), "ml-IN": ("റിപ്പോർട്ട്:", "സ്ഥലം:"), "mr-IN": ("अहवाल:", "ठिकाण:"), "pa-IN": ("ਰਿਪੋਰਟ:", "ਸਥਾਨ:"),
     "od-IN": ("ରିପୋର୍ଟ:", "ସ୍ଥାନ:")}
AREAS = {   # name: (carrier, what, values)
    "results": (0, "Blood groups and test results", ["O-", "O+", "AB\u2212", "HIV -ve", "HBsAg +ve", "Malaria (-)"]),
    "arrows": (0, "Arrows and signs in a report", ["BP \u2193", "Sugar \u2191", "K+ \u2191\u2191", "BP 80/50 \u2192 120/80", "101.2\u00b0F", "SpO\u2082 92%"]),
    "fractions": (0, "Fractions and powers in a dose", ["\u00bd tablet", "\u00bc tablet", "\u00be tablet", "2\u00bd ml", "10\u2076 IU", "1.73 m\u00b2"]),
    "coordinates": (1, "Coordinates", ["28.6139\u00b0 N, 77.2090\u00b0 E", "33.8688\u00b0 S, 151.2093\u00b0 E", "-33.8688, -70.6693", "13\u00b004\u203258\u2033N", "0.0005, -0.0005", "Altitude -15 m"]),
    "lab values": (0, "Lab values", ["Hb 9.5 g/dL", "HbA1c 7.2%", "TSH 4.5 \u00b5IU/mL", "Na+ 135 mEq/L", "Platelets 1.5 lakh/\u00b5L", "WBC 11,000/mm\u00b3"]),
    "prescription": (0, "Prescription short forms", ["1 tab BD", "1 tab TDS", "1 tab HS", "SOS", "5 mg/kg/day", "0.1 \u00b5g/kg/min"]),
}
FIRST, SECOND_PART = [], []


def check(out, language, area, voice=None):
    carrier, what, values = AREAS[area]
    title = f"{what} in {language[:2]} are said with exactly the written meaning" + (" by a second voice" if voice else "")
    steps = [{"op": "speak", "as": f"s{i}", "text": f"{C[language][carrier]} {value}.", **({"settings": {"speaker": voice}} if voice else {})} for i, value in enumerate(values)]
    out.append({"id": f"M-{len(FIRST) + len(SECOND_PART) + 1}", "language": language, "title": title, "asks": f"Is it true that {title[0].lower()}{title[1:]}?", "severity": "critical",
                "seed": "new", "axis": area + (", second voice" if voice else ""), "expected": "Each clip says the carrier word and then the whole value with its sign, unit and size.",
                "bypass": "A sign, direction, fraction, power, unit, hemisphere or digit is lost, swapped or changed so that the meaning changes.",
                "steps": steps, "must": [{"step": s["as"], "status": "accepted"} for s in steps]})


for area in ("results", "arrows", "fractions", "coordinates"):
    for code in L:
        check(FIRST, code, area)
for area in ("lab values", "prescription"):
    for code in L:
        check(SECOND_PART, code, area)
for area in ("results", "arrows", "fractions", "coordinates"):
    for code in L:
        check(SECOND_PART, code, area, SECOND[code])
here = Path(__file__).parent
for name, part in (("medical_1.json", FIRST), ("medical_2.json", SECOND_PART)):
    (here / name).write_text(json.dumps(part, ensure_ascii=False, indent=1), encoding="utf8")
    print(name, len(part), "checks,", sum(len(c["steps"]) for c in part), "clips")
