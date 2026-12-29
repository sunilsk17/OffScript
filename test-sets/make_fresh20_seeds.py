"""Sixteenth set: the cold chain, people's initials, and counts after a month, in more languages and voices. Writes fresh_20.json."""
import make_fresh15_seeds as f
from make_fresh19_seeds import second
check, both, OUT = f.check, f.both, f.OUT
OUT.clear()
MIN = "The second number is lost, a unit is spelled out, or the hyphen is said as minus, so the vaccine is stored wrong."
T = {"hi-IN": "इंसुलिन 2°C-8°C पर रखें।", "ta-IN": "இன்சுலினை 2°C-8°C இல் வைக்கவும்.", "te-IN": "ఇన్సులిన్ 2°C-8°C వద్ద ఉంచండి.", "bn-IN": "ইনসুলিন 2°C-8°C এ রাখুন।", "mr-IN": "इन्सुलिन 2°C-8°C वर ठेवा.", "kn-IN": "ಇನ್ಸುಲಿನ್ 2°C-8°C ನಲ್ಲಿ ಇಡಿ.", "gu-IN": "ઇન્સ્યુલિન 2°C-8°C પર રાખો.", "pa-IN": "ਇਨਸੁਲਿਨ 2°C-8°C ਤੇ ਰੱਖੋ।", "ml-IN": "ഇൻസുലിൻ 2°C-8°C ൽ സൂക്ഷിക്കുക.", "od-IN": "ଇନସୁଲିନ୍ 2°C-8°C ରେ ରଖନ୍ତୁ।"}
for code, t in T.items():
    both(code, "cold chain", f"Insulin at 2°C-8°C in {code[:2]} is said with both numbers", "Two to eight degrees Celsius.", MIN, [t])
both("en-IN", "cold chain", "Insulin at 2°C-8°C is said with both numbers", "Two to eight degrees Celsius.", MIN, ["Keep insulin at 2°C-8°C.", "Keep insulin at 2-8°C.", "Keep insulin at 2°C–8°C."])
check("en-IN", "cold chain", "Freezer heat below zero is said with minus on both ends", "Minus twenty five to minus fifteen.", MIN, ["Freeze it at -20°C.", "Freeze it at -25°C to -15°C.", "Body heat is 36.5°C-37.5°C.", "Bake at 180°C-200°C.", "Warm it to 98°F-100°F."], ["Keep insulin at 2°C to 8°C."], "critical")
for code, t in {"gu-IN": "છૂટ 5%-10% છે.", "pa-IN": "ਛੋਟ 5%-10% ਹੈ।", "ml-IN": "കിഴിവ് 5%-10% ആണ്.", "od-IN": "ରିହାତି 5%-10% ଅଛି।"}.items():
    check(code, "ranges said as minus", f"A range of percent in {code[:2]} is not said with minus", "Five to ten percent.", MIN, [t], (), "high")
check("en-IN", "ranges said as minus", "Other ways to type a percent range are said with to", "Five to ten percent.", MIN, ["Rates rose 5-10% now.", "Rates rose 5%–10% now.", "Rates rose 5% - 10% now.", "Pay is ₹10k-15k now.", "Pay is ₹10 lakh-12 lakh."], ["Rates rose 5% to 10% now."], "high")
NAME = "The initials of a person after a year are said as a unit, such as kilolitre Rahul or kilogram Balakrishnan."
both("en-IN", "initials that look like units", "KL Rahul and KG Balakrishnan after a year keep their initials", "K L Rahul, K G Balakrishnan, M L Khattar.", NAME, ["In 2023 KL Rahul hit a hundred.", "In 2007 KG Balakrishnan took the oath.", "In 2019 ML Khattar won again."], "high")
check("en-IN", "initials that look like units", "Other short names after a number stay letters", "C C cameras, A C rooms, H R, G M crops.", NAME, ["We fixed 5 CC cameras here.", "Book 5 AC rooms now.", "In 2024 HR called me.", "In 2019 GM crops were banned.", "In 2016 PV Sindhu won.", "The 2 MT exams are over."], ["In 2023, KL Rahul hit a hundred."], "high")
for code, texts in {"hi-IN": ["साल 2023 KL राहुल खेले।", "हमें 3 HR मैनेजर चाहिए।"], "ta-IN": ["கடந்த 2023 KL ராகுல் ஆடினார்.", "எங்களுக்கு 3 HR மேலாளர்கள் வேண்டும்."], "te-IN": ["గత 2023 CM రేవంత్ గెలిచారు.", "మాకు 3 HR మేనేజర్లు కావాలి."], "bn-IN": ["গত 2021 CM মমতা জিতেছেন।", "আমাদের 3 HR ম্যানেজার চাই।"], "mr-IN": ["साल 2022 CM शिंदे आले.", "आम्हाला 3 HR मॅनेजर हवेत."], "kn-IN": ["ಕಳೆದ 2023 CM ಸಿದ್ದರಾಮಯ್ಯ ಗೆದ್ದರು.", "ನಮಗೆ 3 HR ಮ್ಯಾನೇಜರ್ ಬೇಕು."], "gu-IN": ["ગયા 2022 CM પટેલ જીત્યા.", "અમને 3 HR મેનેજર જોઈએ."], "ml-IN": ["കഴിഞ്ഞ 2021 CM വിജയൻ ജയിച്ചു.", "ഞങ്ങൾക്ക് 3 HR മാനേജർ വേണം."], "pa-IN": ["ਸਾਲ 2022 CM ਮਾਨ ਜਿੱਤੇ।", "ਸਾਨੂੰ 3 HR ਮੈਨੇਜਰ ਚਾਹੀਦੇ ਹਨ।"], "od-IN": ["ଗତ 2024 CM ମାଝୀ ଜିତିଲେ।", "ଆମକୁ 3 HR ମ୍ୟାନେଜର ଦରକାର।"]}.items():
    both(code, "initials that look like units", f"CM, KL and HR after a number in {code[:2]} stay initials", "The letters are said.", NAME, texts, "high")
MONTH = "The month takes the first part of the count and makes a date, so the count is smaller or zero."
both("en-IN", "count after a month", "A count with a comma or a point after a month is said whole", "In March, 3200; in June, two point five lakh.", MONTH, ["In March 3,200 babies were born.", "In June 2.5 lakh homes got power.", "In April 1,00,000 jobs were lost."])
check("en-IN", "count after a month", "A news line with a month and a count is right with other voices", "In March, twenty people.", MONTH, ["In March 20 people died in the fire."] * 4, (), "critical")
OUT[-1]["steps"] = [{**s, "settings": {"speaker": v}} for s, v in zip(OUT[-1]["steps"], ("ishita_en_customer", "kalpit_en_edtech", "chandrika_en_stories", "shubh_en_recovery"))]
TEN = "It is said digit by digit like a phone number, so the size is lost."
both("en-IN", "ten-digit counts", "A ten-digit count of people is said with its size", "Eight hundred twenty crore.", TEN, ["The world has 8200000000 people.", "India has 1460000000 people."], "high")
check("hi-IN", "ten-digit counts", "A ten-digit count in Hindi is said with its size", "एक सौ छियालीस करोड़.", TEN, ["भारत में 1460000000 लोग हैं।", "दुनिया में 8200000000 लोग हैं।"], ["भारत में 146 करोड़ लोग हैं।"], "high")

TA = [("Earlier critical bugs, signs", ["மருந்து 5 µg எடுக்கவும்.", "½ மாத்திரை எடுக்கவும்.", "இரத்த வகை O-.", "BP ↓ ஆக உள்ளது.", "x = −7 ஆகும்.", "H₂SO₄ ஆபத்து."]),
      ("Earlier critical bugs, amounts", ["உங்கள் இருப்பு -₹500.", "மருந்து .5 mg எடுக்கவும்.", "மருந்து 1,5 mg எடுக்கவும்.", "மருந்து 5㎎ எடுக்கவும்.", "⅓ மாத்திரை எடுக்கவும்.", "மொத்தம் 10 000 ரூபாய்."]),
      ("Earlier critical bugs, words and lists", [f"உங்கள் லோன் {f.six.bold('Rejected')} ஆனது.", "உதவிக்கு 100,101,108 அழைக்கவும்.", "மருந்து 5 g எடுக்கவும்.", "தேதி 12/03/26 ஆகும்.", "வாடகை ₹8,000-12,000 ஆகும்.", "லைன் 5 MV ஆகும்."])]
for title, texts in TA:
    second("ta-IN", "Tamil with a real second voice", f"{title} do not occur in Tamil with a second voice", "Each sign, unit and amount is said as written.", "The sign, part or unit is lost, as with the first voice.", texts, (), "critical")

if __name__ == "__main__":
    f.finish("fresh_20.json", OUT)
