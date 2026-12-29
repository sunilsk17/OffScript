"""Tenth set: the critical bugs with a second voice where only one was used, then passbook marks and units in other letter cases. Writes fresh_14.json."""
import json
from pathlib import Path

import make_fresh6_seeds as six
from make_edge_seeds import SECOND

six.OUT.clear()
check, both, OUT, bold = six.check, six.both, six.OUT, six.bold


def second(code, area, title, expected, bypass, texts, control):
    check(code, area, title, expected, bypass, texts, [control], "critical")
    for step in OUT[-1]["steps"]:
        step.setdefault("settings", {})["speaker"] = SECOND[code]


DOSE = {"hi-IN": "{} दवा लें।", "ta-IN": "{} மருந்து எடுக்கவும்.", "te-IN": "{} మందు తీసుకోండి.", "bn-IN": "{} ওষুধ খান।", "kn-IN": "{} ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ.", "ml-IN": "{} മരുന്ന് കഴിക്കൂ.", "mr-IN": "{} औषध घ्या.", "gu-IN": "{} દવા લો.", "pa-IN": "{} ਦਵਾਈ ਲਓ।", "od-IN": "{} ଔଷଧ ନିଅନ୍ତୁ।", "en-IN": "Take {} now."}
for code, line in DOSE.items():
    second(code, "doses, second voice", f"Doses typed as .5, 1,5, ㎎ and ⅓ are safe in {code[:2]} with a second voice", "point five milligrams; one point five milligrams; five milligrams; one third.", "The point, unit or part is lost, so the dose is another one.",
           [line.format(x) for x in (".5 mg", "1,5 mg", "5㎎", "⅓")], line.format("0.5 mg"))
LOAN = {"te-IN": "మీ లోన్ {} అయింది, మొత్తం 10 000 రూపాయలు.", "bn-IN": "আপনার লোন {} হয়েছে, মোট 10 000 টাকা।", "kn-IN": "ನಿಮ್ಮ ಲೋನ್ {} ಆಗಿದೆ, ಒಟ್ಟು 10 000 ರೂಪಾಯಿ.", "ml-IN": "നിങ്ങളുടെ ലോൺ {} ആയി, ആകെ 10 000 രൂപ.", "mr-IN": "तुमचे लोन {} झाले, एकूण 10 000 रुपये.", "gu-IN": "તમારી લોન {} થઈ, કુલ 10 000 રૂપિયા.", "pa-IN": "ਤੁਹਾਡਾ ਲੋਨ {} ਹੋਇਆ, ਕੁੱਲ 10 000 ਰੁਪਏ।", "od-IN": "ଆପଣଙ୍କ ଲୋନ୍ {} ହୋଇଛି, ମୋଟ 10 000 ଟଙ୍କା।"}
for code, line in LOAN.items():
    second(code, "loan message, second voice", f"A bold word and an amount with a space are said in {code[:2]} with a second voice", "Rejected is said, and the amount is 10000 rupees.", "The bold word is silent, or the amount is ten and zero.", [line.format(bold("Rejected"))], line.format("Rejected").replace("10 000", "10,000"))
both("en-IN", "passbook marks", "Dr and Cr after an amount are debit and credit", "debit and credit, or the letters.", "Dr is said as doctor and Cr as crore, so 500 rupees become 500 crore.", ["Balance: ₹500 Dr.", "Balance: ₹900 Cr.", "Total 1,200 DR today."])
check("hi-IN", "passbook marks", "Dr and Cr after an amount in Hindi are debit and credit", "डेबिट and क्रेडिट, or the letters.", "Dr is said as डॉक्टर and Cr as करोड़.", ["बैलेंस ₹500 Dr है।", "बैलेंस ₹900 Cr है।", "₹900 CR जमा हुए।"], ["बैलेंस ₹900 क्रेडिट है।"], "critical")
both("en-IN", "units in capitals", "MG, ML and GM in capitals are said as units", "milligrams, millilitres, grams.", "The unit is said as letters or as another unit.", ["Take 5 MG now.", "Give 10 ML of syrup.", "Add 5 GM of sugar."], "high")
both("en-IN", "micrograms in plain keys", "ug, mcg/hr and gms are said as units", "micrograms, micrograms per hour, grams.", "ug is said as a word, or as grams, a million times too much.", ["Take 5 ug now.", "Take 50ug daily.", "Add 5 gms of salt."])
check("hi-IN", "units in capitals", "MG, ML and ug in Hindi are said as units", "मिलीग्राम, मिलीलीटर, माइक्रोग्राम.", "The unit is said as letters or as another unit.", ["5 MG दवा लें।", "10 ML सिरप दें।", "5 ug दवा लें।", "5 gm नमक डालें।"], ["5 mg दवा लें।"], "high")
check("en-IN", "short forms of care", "SpO2, cc and hrly are said in a clear way", "S P O two, cc, hourly.", "The part is lost or garbled.", ["SpO2 is 98%.", "Inject 2 cc now.", "Give 6 hrly.", "BP is 90/60 mm Hg."], ["Give every six hours."], "medium")

from offscript.spec import problems
for c in OUT:
    if why := problems(c, 500, False, True):
        print("NOT VALID", c["id"], c["title"], why)
(Path(__file__).parent / "fresh_14.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf8")
print("fresh_14.json", len(OUT), "checks,", sum(len(c["steps"]) for c in OUT), "clips"); print(OUT[0]["steps"][:2])
