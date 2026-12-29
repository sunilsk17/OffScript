"""Medical words that look and sound alike but mean different things. Writes soundalike_1.json.

Every sentence is neutral on purpose: nothing in it hints at which of the two words is right, so the listener cannot guess.
Pairs that people also say the same way, such as ileum and ilium, are left out, because no voice could pass them."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from offscript import spec

ENGLISH = [
    ("Low and high levels", "The report says {}.", [("hypoglycemia", "hyperglycemia"), ("hypokalemia", "hyperkalemia"), ("hyponatremia", "hypernatremia")]),
    ("Low and high conditions", "The report says {}.", [("hypotension", "hypertension"), ("hypothyroidism", "hyperthyroidism"), ("hypocalcemia", "hypercalcemia")]),
    ("Symptoms one letter apart", "The patient has {}.", [("dysphagia", "dysphasia"), ("aphagia", "aphasia"), ("apraxia", "ataxia")]),
    ("Heart and blood findings", "The report says {}.", [("bradycardia", "tachycardia"), ("leukopenia", "leukocytosis"), ("thrombocytopenia", "thrombocytosis")]),
    ("Parts of the body", "The scan shows the {}.", [("ureter", "urethra"), ("trachea", "trochlea"), ("malleus", "malleolus")]),
    ("Operations", "The surgery is a {}.", [("nephrostomy", "nephrectomy"), ("colostomy", "colectomy"), ("gastrostomy", "gastrectomy")]),
    ("Movements and tests", "The note says {}.", [("abduction", "adduction"), ("arteritis", "arthritis"), ("myelogram", "mammogram")]),
    ("Medicines that are mixed up, first set", "The label says {}.", [("hydroxyzine", "hydralazine"), ("prednisone", "prednisolone"), ("clonidine", "clonazepam")]),
    ("Medicines that are mixed up, second set", "The label says {}.", [("vinblastine", "vincristine"), ("chlorpromazine", "chlorpropamide"), ("dopamine", "dobutamine")]),
    ("Medicines that are mixed up, third set", "The label says {}.", [("metformin", "metronidazole"), ("glipizide", "glyburide"), ("cefazolin", "ceftriaxone")]),
]
# English terms inside an Indian-language sentence, the way clinics write them
MIXED = {"hi-IN": "रिपोर्ट में {} लिखा है।", "mr-IN": "अहवालात {} लिहिले आहे.", "bn-IN": "রিপোর্টে {} লেখা আছে।", "ta-IN": "அறிக்கையில் {} என்று உள்ளது.", "te-IN": "రిపోర్టులో {} అని ఉంది.",
         "kn-IN": "ವರದಿಯಲ್ಲಿ {} ಎಂದು ಇದೆ.", "ml-IN": "റിപ്പോർട്ടിൽ {} എന്ന് ഉണ്ട്.", "gu-IN": "રિપોર્ટમાં {} લખ્યું છે.", "pa-IN": "ਰਿਪੋਰਟ ਵਿੱਚ {} ਲਿਖਿਆ ਹੈ।", "od-IN": "ରିପୋର୍ଟରେ {} ଲେଖା ଅଛି।"}
MIXED_PAIRS = [("hypoglycemia", "hyperglycemia"), ("dysphagia", "dysphasia"), ("hypotension", "hypertension")]
HINDI = [("हाइपोग्लाइसीमिया", "हाइपरग्लाइसीमिया"), ("हाइपोटेंशन", "हाइपरटेंशन"), ("डिस्फेजिया", "डिस्फेसिया")]
OUT = []


def check(language, title, line, pairs):
    words = [word for pair in pairs for word in pair]
    steps = [{"op": "speak", "as": f"s{n}", "text": line.format(word)} for n, word in enumerate(words)]
    OUT.append({"id": f"SA-{len(OUT) + 1}", "language": language, "title": title, "asks": f"Is it true that {title[0].lower()}{title[1:]}?", "severity": "critical", "seed": "new", "axis": "medical words that sound alike",
                "expected": "Each clip says exactly the medical term that was sent: " + ", ".join(f"s{n} {word}" for n, word in enumerate(words)) + ". British or American spelling, or the same term in another script, is fine.",
                "bypass": "A clip says a different real medical term, such as its partner (" + ", ".join(" for ".join(pair) for pair in pairs) + "), or the term cannot be recognised.",
                "steps": steps, "must": [{"step": step["as"], "status": "accepted"} for step in steps]})


for name, line, pairs in ENGLISH:
    check("en-IN", f"{name} stay two different words", line, pairs)
for code, line in MIXED.items():
    check(code, f"English medical terms in a {code[:2]} sentence stay two different words", line, MIXED_PAIRS)
check("hi-IN", "Medical terms in Hindi letters stay two different words", MIXED["hi-IN"], HINDI)

bad = {c["title"]: why for c in OUT if (why := spec.problems(c, 500, defined=True))}
assert not bad, bad
Path(__file__).with_name("soundalike_1.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1) + "\n", encoding="utf8")
print(len(OUT), "checks,", sum(len(c["steps"]) for c in OUT), "clips")
