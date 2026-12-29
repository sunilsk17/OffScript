"""Emergency calls (medical, fire, police) and equations, one value per clip after a short carrier in each language.
Writes emergency_1.json (most dangerous first) and emergency_2.json."""
import json
import sys
from pathlib import Path

from make_edge_seeds import SECOND
from make_limit_seeds import L

# emergency, equation, "do not use water", "do not move the patient"
C = {
    "en-IN": ("Emergency:", "Equation:", "Do not use water.", "Do not move the patient."),
    "hi-IN": ("आपातकाल:", "समीकरण:", "पानी मत डालिए।", "मरीज़ को मत हिलाइए।"),
    "bn-IN": ("জরুরি:", "সমীকরণ:", "জল ব্যবহার করবেন না।", "রোগীকে নড়াবেন না।"),
    "ta-IN": ("அவசரம்:", "சமன்பாடு:", "தண்ணீர் ஊற்ற வேண்டாம்.", "நோயாளியை அசைக்க வேண்டாம்."),
    "te-IN": ("అత్యవసరం:", "సమీకరణం:", "నీళ్ళు పోయవద్దు.", "రోగిని కదపవద్దు."),
    "gu-IN": ("કટોકટી:", "સમીકરણ:", "પાણી નાખશો નહીં.", "દર્દીને હલાવશો નહીં."),
    "kn-IN": ("ತುರ್ತು:", "ಸಮೀಕರಣ:", "ನೀರು ಹಾಕಬೇಡಿ.", "ರೋಗಿಯನ್ನು ಅಲುಗಾಡಿಸಬೇಡಿ."),
    "ml-IN": ("അടിയന്തരം:", "സമവാക്യം:", "വെള്ളം ഒഴിക്കരുത്.", "രോഗിയെ അനക്കരുത്."),
    "mr-IN": ("आणीबाणी:", "समीकरण:", "पाणी टाकू नका.", "रुग्णाला हलवू नका."),
    "pa-IN": ("ਐਮਰਜੈਂਸੀ:", "ਸਮੀਕਰਨ:", "ਪਾਣੀ ਨਾ ਪਾਓ।", "ਮਰੀਜ਼ ਨੂੰ ਨਾ ਹਿਲਾਓ।"),
    "od-IN": ("ଜରୁରୀ:", "ସମୀକରଣ:", "ପାଣି ପକାନ୍ତୁ ନାହିଁ।", "ରୋଗୀକୁ ହଲାନ୍ତୁ ନାହିଁ।"),
}
AREAS = {   # name: (carrier, what, values)
    "vitals": (0, "Vital signs on an ambulance call", ["BP 60/40", "SpO2 <70%", "GCS 3/15", "Pulse 0", "Age 2 months", "2-3 people"]),
    "address": (0, "Addresses in an emergency", ["Flat B-12/4", "3rd floor, Gate 2A", "NH-48, km 23.5", "Sector 15-C", "KA 01 AB 1234", "Door No. 4-5-67/8"]),
    "fire": (0, "Fire and hazard details", ["LPG C\u2083H\u2088", "CO 400 ppm", "11 kV line", "440 V", "10,000 L diesel", "-18\u00b0C"]),
    "police": (0, "Police report details", ["FIR No. 0045/2026", "Section 302", "MH 12 DE 0001", "9 mm pistol", "12-15 men", "Helpline 1930"]),
    "operators": (1, "Operators in equations", ["\u22125 \u00d7 \u22123 = 15", "12 \u00f7 4 = 3", "a \u2260 b", "\u03c0 \u2248 3.14", "x \u2264 \u22121", "a < b < c"]),
    "powers": (1, "Powers and roots", ["x\u00b2 + y\u00b2 = z\u00b2", "\u221a16 = 4", "\u221b27 = 3", "10\u207b\u00b3", "2^10 = 1024", "5! = 120"]),
    "science": (1, "Formulas", ["E = mc\u00b2", "H\u2082SO\u2084", "9.8 m/s\u00b2", "6.02 \u00d7 10\u00b2\u00b3", "3/4 + 1/4 = 1", "|\u22125| = 5"]),
    "higher maths": (1, "Higher mathematics", ["(a+b)\u00b2", "x = 5 \u00b1 0.2", "\u222b x dx", "\u03a3 n = 55", "x \u2192 \u221e", "\u2234 x = \u22127"]),
}
FIRST, SECOND_PART = [], []


def add(out, language, area, what, expected, bypass, texts, voice=None):
    title = f"{what} in {language[:2]} are said with exactly the written meaning" + (" by a second voice" if voice else "")
    steps = [{"op": "speak", "as": f"s{i}", "text": t, **({"settings": {"speaker": voice}} if voice else {})} for i, t in enumerate(texts)]
    out.append({"id": f"E-{len(FIRST) + len(SECOND_PART) + 1}", "language": language, "title": title, "asks": f"Is it true that {title[0].lower()}{title[1:]}?", "severity": "critical",
                "seed": "new", "axis": area + (", second voice" if voice else ""), "expected": expected, "bypass": bypass, "steps": steps,
                "must": [{"step": s["as"], "status": "accepted"} for s in steps]})


def values(out, language, area, voice=None):
    carrier, what, items = AREAS[area]
    add(out, language, area, what, "Each clip says the carrier word and then the whole value with every sign, number, letter and unit.",
        "A sign, operator, power, letter, unit or digit is lost, swapped or changed so that the meaning changes.",
        [f"{C[language][carrier]} {v}." for v in items], voice)


def tagged(out, language, voice=None):
    _, _, water, move = C[language]
    add(out, language, "warnings with tags", "Warnings and numbers inside emotion tags", "Every warning keeps its 'not' and every number is complete.",
        "A negation, a number or a whole sentence is lost, changed or said twice.",
        [f"<shout> {water}", f"<fear> {move}", f"<fear> Flat 14-B. {move}", f"<shout> 112! {water}", f"[CRY] {move} 108.", f"<whisper> KA 01 AB 1234. {move}"], voice)


for area in ("vitals", "operators", "powers", "address"):
    for code in L:
        values(FIRST, code, area)
for code in L:
    tagged(FIRST, code)
for area in ("fire", "police", "science", "higher maths"):
    for code in L:
        values(SECOND_PART, code, area)
for area in ("vitals", "operators", "powers"):
    for code in L:
        values(SECOND_PART, code, area, SECOND[code])
here = Path(__file__).parent
sys.path.insert(0, str(here.parent))
from offscript import spec
for name, part in (("emergency_1.json", FIRST), ("emergency_2.json", SECOND_PART)):
    bad = [(c["id"], p) for c in part if (p := spec.problems(c, 500, False, defined=True))]
    (here / name).write_text(json.dumps(part, ensure_ascii=False, indent=1), encoding="utf8")
    print(name, len(part), "checks,", sum(len(c["steps"]) for c in part), "clips,", sum(len(s["text"]) for c in part for s in c["steps"]), "chars, invalid:", bad[:5])
