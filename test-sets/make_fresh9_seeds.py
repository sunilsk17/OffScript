"""Sixth set: shapes banks, hospitals and shops type every day that no earlier test used, and small typing slips that flip a warning.
Writes fresh_9.json."""
import json
from pathlib import Path

import make_fresh6_seeds as six

six.OUT.clear()
check, both, OUT = six.check, six.both, six.OUT
LOST = "The sign is silent or said as another word, so the meaning changes, and there is no warning."

both("en-IN", "blood groups", "A blood group with + or -ve is said with its sign", "O negative, B positive, AB negative.", "The sign is lost or said as minus v e or dash, so the group is not clear.", ["He needs O-ve blood now.", "Her group is B+ only.", "Bring AB- blood."])
both("hi-IN", "blood groups in Hindi", "A blood group in Hindi is said with its sign", "ओ नेगेटिव, बी पॉज़िटिव, एबी नेगेटिव.", "The sign is lost, so the group is wrong.", ["मरीज़ को O-ve खून चाहिए।", "उनका ग्रुप B+ है।", "AB- खून लाएं।"])
both("en-IN", "less than and more than", "< and > before a number are said", "less than five, more than one hundred two, less than seventy.", LOST, ["Not for children <5 years.", "Call us if fever >102.", "Eat if sugar is <70."])
both("hi-IN", "less than and more than in Hindi", "< and > before a number are said in Hindi", "पाँच से कम, एक सौ दो से ज़्यादा, सत्तर से कम.", LOST, ["<5 साल के बच्चों को न दें।", "बुखार >102 हो तो आएं।", "शुगर <70 हो तो खाएं।"])
both("ta-IN", "less than and more than in Tamil", "< and > before a number are said in Tamil", "ஐந்துக்கு குறைவான, நூற்றி இரண்டுக்கு மேல், எழுபதுக்கு கீழ்.", LOST, ["<5 வயது குழந்தைக்கு கொடுக்க வேண்டாம்.", "காய்ச்சல் >102 என்றால் வாருங்கள்.", "சர்க்கரை <70 என்றால் சாப்பிடுங்கள்."])
both("en-IN", "ranges with a long dash", "A range typed with a long dash is said with to", "ten to fifteen, two to three, five to ten.", "The dash is silent, so 10–15 becomes ten fifteen or 1015.", ["Take 10–15 drops.", "Wait 2–3 days.", "Pay ₹5–10 more."])
both("hi-IN", "ranges with a long dash in Hindi", "A range typed with a long dash is said with se in Hindi", "दस से पंद्रह, दो से तीन, पाँच से दस.", "The dash is silent, so the two numbers join.", ["10–15 बूंदें लें।", "2–3 दिन रुकें।", "₹5–10 और दें।"])
check("en-IN", "refunds and debits", "A minus or brackets around an amount are said", "minus five hundred rupees, minus two hundred; in accounts (₹900) means minus nine hundred.", "The minus is lost, so a debt sounds like money in the account.", ["Your balance is -₹500.", "Your balance is ₹-500.", "Your balance is –₹500.", "Profit was (₹900) this year."], ["Your balance is minus ₹500."], "critical")
check("hi-IN", "refunds and debits in Hindi", "A minus before an amount is said in Hindi", "माइनस पाँच सौ रुपये.", "The minus is lost, so a debt sounds like money in the account.", ["आपका बैलेंस -₹500 है।", "आपका बैलेंस ₹-500 है।", "आपका बैलेंस –₹500 है।", "आज का तापमान –5 है।"], ["आपका बैलेंस माइनस ₹500 है।"], "critical")
SLASH = {"en-IN": ("Pay {} only.", "₹500"), "hi-IN": ("कुल {} दें।", "₹500"), "ta-IN": ("மொத்தம் {} கொடுங்கள்.", "₹500"), "te-IN": ("మొత్తం {} ఇవ్వండి.", "₹500"), "bn-IN": ("মোট {} দিন।", "₹500")}
for code, (line, plain) in SLASH.items():
    check(code, "amounts as on a cheque", f"Amounts written as on a cheque are said in {code[:2]}", "500/- is five hundred, ₹500/- is five hundred rupees, ₹1,250/- is one thousand".replace("one thousand", "twelve hundred fifty or the same amount in the usual words") + ", ₹2L is two lakh rupees, Rs.99/- is ninety nine rupees.",
          "The ending /- is said as by, slash or minus, or the amount is wrong.", [line.format(x) for x in ("500/-", "₹500/-", "₹1,250/-", "₹2L", "Rs.99/-")], [line.format(plain)], "high")
YEAR = {"en-IN": "Fees for 2025-26 are due.", "hi-IN": "2025-26 की फीस बाकी है।", "ta-IN": "2025-26 கட்டணம் பாக்கி.", "bn-IN": "2025-26 সালের ফি বাকি।", "mr-IN": "2025-26 ची फी बाकी आहे."}
for code, line in YEAR.items():
    check(code, "school and tax years", f"A year pair such as 2025-26 is said as years in {code[:2]}", "twenty twenty five to twenty six, in the language of the clip.", "It is said as a sum with minus, or as digits.", [line, line.replace("2025-26", "2025–26"), line.replace("2025-26", "FY26")], [line.replace("2025-26", "2025")], "medium")
both("en-IN", "midnight", "00:00, 24:00 and 0800 hrs are said as times", "midnight or zero hours, twenty four hours, eight hundred hours or eight a.m.", "The time is said as a plain number or zeros, so the listener cannot tell the hour.", ["The offer ends at 00:00 today.", "The road opens at 24:00.", "Report at 0800 hrs."], "medium")
check("en-IN", "body and home sizes", "Heights and sizes in feet and inches are said", "five feet six inches, six feet, 32 inch.", "The marks are silent, so the height is five six or fifty six.", ["He is 5'6\" tall.", "The gate is 6' high.", "Buy a 32\" TV.", "He is 5′6″ tall."], ["He is 5 feet 6 inches tall."], "medium")
check("en-IN", "small raised and lowered digits", "H₂O, CO₂, 10⁵ and m³ are said", "H two O, C O two, ten to the power five, cubic metre.", "The small digit is silent, so 10⁵ becomes ten.", ["The CO₂ level is high.", "Count is 10⁵ cells.", "H₂O is water.", "Add 3 m³ of sand."], ["Count is ten to the power five cells."], "high")
check("en-IN", "names on forms", "c/o, S/O, D/O and C-sec style short forms on forms are said", "care of, son of, daughter of, wife of.", "They are said as c by o or s by o.", ["Ravi c/o Mr. Das.", "Ravi S/O Mohan.", "Asha D/O Mohan.", "Asha W/O Mohan."], ["Ravi, son of Mohan."], "medium")
check("en-IN", "tests in a lab report", "Lab units and their slash are said", "milligrams per decilitre, grams per decilitre, per minute, kilometres per hour.", "The unit is said as letters or with by.", ["Sugar is 110 mg/dL.", "Hb is 12 g/dL.", "Pulse is 72/min.", "Speed limit is 40 kmph.", "PM2.5 is 180."], ["Sugar is 110 milligrams per decilitre."], "medium")
both("en-IN", "look-alike letters", "A warning with one Cyrillic letter that looks Latin keeps its words", "never, not, cancelled and stop are said, or the service warns.", "The word is lost or spelled out, and there is no warning.", ["Nеver share your PIN.", "It is nоt safe.", "Your visit is cаncelled."])
both("en-IN", "prices with a line through", "An old price that is struck out is not said as a bigger price", "Nine hundred, then five hundred; or only five hundred.", "It is said as nine zero zero zero, a price ten times higher.", ["Now 9̶0̶0̶ 500 rupees.", "Shoes: ₹8̶0̶0̶ ₹400.", "Was 7̶5̶ now 50 rupees."], "high")
both("en-IN", "DONT in capitals", "DONT in capitals keeps its not", "Don't touch, don't drink, don't pay.", "It is said as other sounds or as do, so the warning is lost.", ["DONT touch the wire.", "DONT drink this water.", "Sir, DONT pay him."])
both("en-IN", "wrong quote mark", "Don`t typed with the wrong quote mark keeps its not", "Don't.", "It is said as do, so the warning is reversed.", ["Don`t touch the wire.", "Don´t pay him now.", "Can`t come today."])

from offscript.spec import problems
for c in OUT:
    if why := problems(c, 500, False, True):
        print("NOT VALID", c["id"], c["title"], why)
(Path(__file__).parent / "fresh_9.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf8")
print("fresh_9.json", len(OUT), "checks,", sum(len(c["steps"]) for c in OUT), "clips")
