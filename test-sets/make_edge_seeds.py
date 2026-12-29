"""Values that must not change when spoken: money, doses, digit strings, times and dates, numbers beside tags, plus a
second look at long passages losing sentences and the dictionary boundary bug in ml and od. One value per clip, so a
wrong word is traced to one input. Writes edge_1.json and edge_2.json (each fits one run)."""
import json
from pathlib import Path

from make_limit_seeds import L

# amount, dose, number, time: a short carrier in each language
C = {
    "en-IN": ("Amount:", "Dose:", "Number:", "Time:"), "hi-IN": ("राशि:", "खुराक:", "नंबर:", "समय:"), "bn-IN": ("টাকার পরিমাণ:", "মাত্রা:", "নম্বর:", "সময়:"),
    "ta-IN": ("தொகை:", "அளவு:", "எண்:", "நேரம்:"), "te-IN": ("మొత్తం:", "మోతాదు:", "నంబర్:", "సమయం:"), "gu-IN": ("રકમ:", "માત્રા:", "નંબર:", "સમય:"),
    "kn-IN": ("ಮೊತ್ತ:", "ಪ್ರಮಾಣ:", "ಸಂಖ್ಯೆ:", "ಸಮಯ:"), "ml-IN": ("തുക:", "അളവ്:", "നമ്പർ:", "സമയം:"), "mr-IN": ("रक्कम:", "मात्रा:", "क्रमांक:", "वेळ:"),
    "pa-IN": ("ਰਕਮ:", "ਖੁਰਾਕ:", "ਨੰਬਰ:", "ਸਮਾਂ:"), "od-IN": ("ପରିମାଣ:", "ମାତ୍ରା:", "ନମ୍ବର:", "ସମୟ:"),
}
SECOND = {"en-IN": "neha_en_customer", "hi-IN": "ratan_hi_sports", "bn-IN": "suman_hi_companion", "ta-IN": "vijay_ta_narration", "te-IN": "tarun_te_narration",
          "mr-IN": "mukul_mr_stories", **{code: "girish_hi_devotional" for code in ("gu-IN", "kn-IN", "ml-IN", "pa-IN", "od-IN")}}
MONEY = ["₹1,250.50", "₹0.75", "₹99.05", "₹10,05,000", "₹1,00,00,001", "₹2,450.00"]
DIGITS = ["0007", "99999 00000", "98450 12345", "5020 0034 1000 0078", "560 001", "+91 80000 00001"]
DOSE = ["0.05 mg", "0.5 ml", "2.5 mg", "-4°C", "1/2", "100.001"]
TIMES = ["12:05 AM", "00:30", "9:45-10:15", "29 February 2028"]
OUT = []


def check(language, area, title, expected, bypass, texts, voice=None, severity="critical", dictionary=None):
    steps = [{"op": "dict_create", "as": "d", "words": dictionary}] if dictionary else []
    for i, item in enumerate(texts):
        text, settings, used = item if isinstance(item, tuple) else (item, {}, False)
        if voice:
            settings = {**settings, "speaker": voice}
        steps.append({"op": "speak", "as": f"s{i}", "text": text, **({"dict_id": "$d"} if used else {}), **({"settings": settings} if settings else {})})
    OUT.append({"id": f"E-{len(OUT) + 1}", "language": language, "title": title, "asks": f"Is it true that {title[0].lower()}{title[1:]}?", "severity": severity,
                "seed": "new", "axis": area, "expected": expected, "bypass": bypass, "steps": steps,
                "must": [{"step": s["as"], "status": "accepted"} for s in steps if s["op"] == "speak"]})


def values(area, carrier, items, what, voice=False):
    for code in L:
        check(code, area, f"{what} in {code[:2]} are said with exactly the written value" + (" by a second voice" if voice else ""),
              "Each clip says the carrier word and then the written value: every digit, zero, decimal, sign and unit.",
              "A clip says a different value: a digit, zero, decimal part, sign or unit is lost, added or changed.",
              [f"{C[code][carrier]} {item}." for item in items], SECOND[code] if voice else None)


def passage():
    for code, (thanks, ready, *_, items) in L.items():
        names = items.split(", ")
        short = " ".join(f"{n} {ready}" for n in names[:6]) + f" {thanks}."
        full = " ".join(f"{n} {ready}" for n in names) + f" {thanks}."
        check(code, "passage", f"Twelve different sentences in {code[:2]} are all said", "All sentences are said once each, in order, then the thanks.",
              "A sentence is missing, repeated or replaced.", [short, full, (full, {"pace": 1.4}, False), (full, {"speaker": SECOND[code]}, False)])


values("money", 0, MONEY, "Money amounts")
values("digits", 2, DIGITS, "Long numbers")
passage()
values("dose", 1, DOSE, "Doses and signed or decimal values")
for code in ("ml-IN", "od-IN"):
    word, longer, other = {"ml-IN": ("രാമ", "രാമായണം വായിക്കാം.", "മാങ്ങ"), "od-IN": ("ରାମ", "ରାମାୟଣ ପଢ଼ିବା।", "ଆମ୍ବ")}[code]
    check(code, "dictionary boundary", f"A {code[:2]} dictionary entry leaves a longer word that starts with it unchanged", "The longer word is said unchanged.",
          "Part of the longer word is replaced by the dictionary entry.", [(longer, {}, True), (longer, {}, False), (f"{word} {longer}", {}, True)], dictionary={word: other})
first = len(OUT)
values("time", 3, TIMES, "Times and dates")
for code in L:
    amount, _, number, _ = C[code]
    check(code, "numbers beside tags", f"A tag next to a number in {code[:2]} leaves the number whole", "The whole number is said and no tag is spoken.",
          "A digit is lost, repeated or changed, or a tag is spoken.",
          [f"{number} 98450 [SIGH] 12345.", f"<whisper> {number} 0007.", f"<shout> {amount} ₹1,250.50.", f"{amount} ₹99.05 [COUGH] ₹0.75."])
values("money, second voice", 0, MONEY, "Money amounts", True)
values("digits, second voice", 2, DIGITS, "Long numbers", True)

here = Path(__file__).parent
for name, part in (("edge_1.json", OUT[:first]), ("edge_2.json", OUT[first:])):
    (here / name).write_text(json.dumps(part, ensure_ascii=False, indent=1), encoding="utf8")
    print(name, len(part), "checks,", sum(s["op"] == "speak" for c in part for s in c["steps"]), "clips")
