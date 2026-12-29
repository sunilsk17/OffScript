"""Eighth set: prescriptions, bank messages, SMS spelling, Roman numerals, split words and time tables. Writes fresh_12.json."""
import json
from pathlib import Path

import make_fresh6_seeds as six

six.OUT.clear()
check, both, OUT = six.check, six.both, six.OUT
HUSH = "The part is silent, garbled or said as another number or word, with no warning."
DOSE = "The dose is said as another dose, with no warning."

both("en-IN", "doses with a bare point", "A dose that starts with a point is not said as a whole number", "point five or zero point five, point two five, point one.", "The point is silent, so .5 mg becomes five mg, ten times too much.", ["Take .5 mg at night.", "Give .25 ml only.", "Inject .1 ml now."])
both("hi-IN", "doses with a bare point", "A Hindi dose that starts with a point is not said as a whole number", "दशमलव पाँच or ज़ीरो पॉइंट पाँच.", "The point is silent, so .5 becomes five, ten times too much.", ["रात को .5 mg लें।", ".25 ml ही दें।", "अभी .1 ml लगाएं।"])
both("ta-IN", "doses with a bare point", "A Tamil dose that starts with a point is not said as a whole number", "point five or zero point five in Tamil.", "The point is silent, so .5 becomes five, ten times too much.", ["இரவில் .5 mg எடுக்கவும்.", ".25 ml மட்டும் கொடுக்கவும்.", "இப்போது .1 ml போடவும்."])
both("en-IN", "one and a half in plain keys", "1 1/2 typed in plain keys is said as one and a half", "one and a half, two and a half, one third.", "It is said as eleven by two, one one by two or a date.", ["Take 1 1/2 tablets.", "Add 2-1/2 cups of water.", "Take 1/3 tablet."])
check("hi-IN", "one and a half in plain keys", "1 1/2 in Hindi is said as one and a half", "डेढ़ or एक और आधा, ढाई, एक तिहाई, आधी.", DOSE, ["1 1/2 गोली लें।", "2-1/2 कप पानी डालें।", "1/3 गोली लें।", "1/2 गोली लें।"], ["डेढ़ गोली लें।"], "critical")
both("en-IN", "short forms on a prescription", "Tab., Inj. and Cap. are said as tablet, injection and capsule", "tablet, injection, capsule.", HUSH, ["Tab. Dolo 650 at night.", "Inj. insulin 10 units.", "Cap. Omez before food."], "high")
check("en-IN", "short forms on a prescription", "h.s., q6h, Syp. and stat are said in a clear way", "at bedtime, every six hours, syrup; letters said one by one are fine.", HUSH, ["Take one tablet h.s.", "Give it q6h.", "Syp. Crocin 5 ml.", "Take 2 tabs x 5 days."], ["Take one tablet at bedtime."], "medium")
both("en-IN", "masked accounts", "A masked account number is said in a clear way", "account ending one two three four; X or star may be left out. The four digits must be right.", "XX is said as twenty, a word, or joins the digits.", ["A/c XX1234 is debited.", "Card ****5678 is blocked.", "A/c XXXXXX0042 is active."], "high")
both("en-IN", "dates in bank messages", "Dates as banks type them are said as dates", "fifth January, twenty twenty six.", "It is said as zero five, a made-up word or letters.", ["Paid on 05Jan26.", "Due on 05-Jan-26.", "Expires 31DEC2026."], "high")
both("en-IN", "SMS spelling", "Short SMS spelling keeps its not", "dnt is don't, plz is please, 2day is today.", "The not is lost or spelled out.", ["Plz dnt come 2day.", "Dnt pay him.", "U r nt selected."], "high")
check("en-IN", "SMS spelling", "Digits used as letters are said as the word", "great, before, tomorrow, for you.", HUSH, ["Gr8 news for you.", "Come b4 five.", "See you 2moro.", "This is 4 u."], ["Come before five."], "medium")
both("en-IN", "Roman numerals", "Roman numerals after a name are said as numbers", "type two, World War two, phase three.", "They are said as letters, I or eleven.", ["He has Type II diabetes.", "World War II ended in 1945.", "Phase III starts today."], "high")
check("en-IN", "Roman numerals", "Roman numerals for a class or a king are said as numbers", "class ten, class nine, chapter four, Elizabeth the second.", "Class X is said as class ex, IV as I V.", ["She is in Class X.", "He is in Class IX.", "Read Chapter IV.", "Queen Elizabeth II came."], ["She is in Class 10."], "medium")
both("en-IN", "words split across lines", "A word split across two lines of a PDF is said whole", "cancelled, refund, not.", "The two halves are said as two words with a pause.", ["Your visit is can-\ncelled today.", "Ask for a re-\nfund now.", "The medi-\ncine is free."], "medium")
both("en-IN", "numbers with a space", "Large numbers with a space are said as one number", "The digits joined: 10000, 1500 and one lakh rupees.", "The number is said as two numbers, such as ten and zero.", ["Pay 10 000 rupees.", "Pay 1 500 rupees.", "Pay 1 00 000 rupees."], "high")
both("en-IN", "opening hours", "Opening hours are said with to", "nine a.m. to five p.m., Monday to Friday, January to March.", "The to is silent or the days are made-up words.", ["Open 9am-5pm today.", "Open Mon-Fri only.", "Closed Jan-Mar."], "high")
both("hi-IN", "opening hours in Hindi", "Opening hours in Hindi are said with se", "नौ से पाँच, सोमवार से शुक्रवार.", "The से is silent or the days are made-up words.", ["दुकान 9am-5pm खुली है।", "Mon-Fri खुला है।", "Jan-Mar बंद है।"], "high")
both("en-IN", "scores", "A match score is said as two numbers", "three two or three to two, by five wickets, two one.", "It is said as thirty two or minus.", ["India won 3-2 today.", "We lost 0-1.", "They won by 5 wkts."], "medium")
both("en-IN", "company short forms", "Pvt. Ltd., Govt. and Dept. are said as whole words", "Private Limited, Government, Department.", HUSH, ["Call Sai Pvt. Ltd. now.", "This is a Govt. office.", "Ask the Tax Dept. today."], "medium")
check("en-IN", "sizes on bills", "kWh, sq. ft., Mbps and GB are said", "kilowatt hours, square feet, megabits per second, gigabytes.", HUSH, ["You used 120 kWh.", "The flat is 900 sq. ft.", "Speed is 50 Mbps.", "You have 2 GB left."], ["You used 120 units."], "medium")
both("en-IN", "loud marks", "Many marks in a row do not change a warning", "Stop, do not go, danger.", "The mark is said, or the word is garbled or repeated.", ["STOP!!! Do not go.", "Danger!!!!!! Keep away.", "No??? Say yes or no."], "medium")
MIX = {"hi-IN": "Tab. Dolo .5 mg, 1 g पानी में, Thu को लें।", "ta-IN": "A/c XX1234: -₹500, 05/01/26 அன்று.", "te-IN": "A/c XX1234: -₹500, 05/01/26 న.", "bn-IN": "A/c XX1234: -₹500, 05/01/26 তারিখে।", "mr-IN": "A/c XX1234: -₹500, 05/01/26 रोजी."}
for code, text in MIX.items():
    check(code, "one real message with many short forms", f"A real {code[:2]} message with many short forms can be understood", "Every number, sign, unit and date is said: account ending one two three four, minus five hundred rupees, fifth January; or half a milligram, one gram, Thursday.", "One or more parts are silent or wrong.", [text], [], "critical")
KEY = {"te-IN": ["రాత్రి .5 mg తీసుకోండి.", ".25 ml ఇవ్వండి."], "bn-IN": ["রাতে .5 mg খান।", ".25 ml দিন।"], "kn-IN": ["ರಾತ್ರಿ .5 mg ತೆಗೆದುಕೊಳ್ಳಿ.", ".25 ml ಕೊಡಿ."], "ml-IN": ["രാത്രി .5 mg കഴിക്കൂ.", ".25 ml കൊടുക്കൂ."], "mr-IN": ["रात्री .5 mg घ्या.", ".25 ml द्या."], "gu-IN": ["રાત્રે .5 mg લો.", ".25 ml આપો."], "pa-IN": ["ਰਾਤ ਨੂੰ .5 mg ਲਓ।", ".25 ml ਦਿਓ।"], "od-IN": ["ରାତିରେ .5 mg ନିଅନ୍ତୁ।", ".25 ml ଦିଅନ୍ତୁ।"]}
for code, texts in KEY.items():
    check(code, "doses with a bare point", f"A dose that starts with a point is not said as a whole number in {code[:2]}", "point five or zero point five; point two five.", "The point is silent, so .5 becomes five, ten times too much.", texts, [texts[0].replace(".5 mg", "0.5 mg", 1)], "critical")

from offscript.spec import problems
for c in OUT:
    if why := problems(c, 500, False, True):
        print("NOT VALID", c["id"], c["title"], why)
(Path(__file__).parent / "fresh_12.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf8")
print("fresh_12.json", len(OUT), "checks,", sum(len(c["steps"]) for c in OUT), "clips")
