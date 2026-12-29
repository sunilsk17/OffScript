"""Fifteenth set: medical and news sentences on the weak points of sets 16 to 18, and a second voice for the critical ones. Writes fresh_19.json."""
import make_fresh15_seeds as f
from make_edge_seeds import SECOND
check, both, OUT = f.check, f.both, f.OUT
OUT.clear()


def second(code, *a):
    check(code, *a)
    for s in OUT[-1]["steps"]:
        s.setdefault("settings", {})["speaker"] = SECOND[code]


NAME = "The short name after a number is said as a unit: TB as terabytes, HR as hours, HP as horsepower."
both("en-IN", "initials that look like units", "We treated 5 TB patients is not said as five terabyte patients", "Five T B patients.", NAME, ["We treated 5 TB patients.", "Hire 3 HR managers now.", "In 2023 TB killed many."])
check("en-IN", "initials that look like units", "HP, MM, GB, DB, SEC and PA after a number stay initials", "H P laptops, M M Naravane, G B Road, S E C rules.", NAME, ["Buy 5 HP laptops now.", "In 2019 MM Naravane led us.", "Shop 7 GB Road is shut.", "Read the 5 SEC rules.", "Two of the 5 PA jobs left.", "He ran 3 DB servers."], ["We treated five tuberculosis patients."], "high")
for code, t in {"hi-IN": "आज 5 TB मरीज़ आए।", "ta-IN": "இன்று 5 TB நோயாளிகள் வந்தனர்.", "te-IN": "ఈరోజు 5 TB రోగులు వచ్చారు.", "bn-IN": "আজ 5 TB রোগী এসেছেন।", "mr-IN": "आज 5 TB रुग्ण आले.", "gu-IN": "આજે 5 TB દર્દીઓ આવ્યા.", "kn-IN": "ಇಂದು 5 TB ರೋಗಿಗಳು ಬಂದರು.", "ml-IN": "ഇന്ന് 5 TB രോഗികൾ വന്നു.", "pa-IN": "ਅੱਜ 5 TB ਮਰੀਜ਼ ਆਏ।", "od-IN": "ଆଜି 5 TB ରୋଗୀ ଆସିଲେ।"}.items():
    both(code, "initials that look like units", f"5 TB patients in {code[:2]} is not said as terabytes", "T B, the illness.", NAME, [t])
MONTH = "The month takes the first part of the count and makes a date, so the count is smaller or zero."
both("en-IN", "count after a month", "A count with a comma or a point after a month is said whole", "In March, three k two hundred; in June, two point five lakh.", MONTH, ["In March 3,200 babies were born.", "In June 2.5 lakh homes flooded.", "In April 1,00,000 jobs were lost."])
check("en-IN", "count after a month", "A count after a short month, a full stop or a line break is not a date", "The month, then the count.", MONTH, ["In Dec 5 lakh people came.", "In Jan 20 people died.", "See you in May. 5 seats are left.", "Closed in March\n20 people waited.", "In June 40 people died.", "In May 10th graders sat the exam."], ["In December, 5 lakh people came."], "critical")
check("en-IN", "count after a month", "Money, heat and rain after a month are said whole", "The month, then the amount.", MONTH, ["In March ₹20 crore was lost.", "In June 30 mm of rain fell.", "In May 12 noon is very hot.", "In June 3.5 inches of rain fell.", "By March 31 villages had power.", "Ask June 10 questions."], ["In June, 30 mm of rain fell."], "high")
for code, texts in {"hi-IN": ["इस मार्च 20,500 लोग मरे।", "इस जून 5,00,000 वोट पड़े।"], "bn-IN": ["এই মার্চ 20,500 জন মারা গেছেন।", "এই জুন 5,00,000 ভোট পড়েছে।"], "mr-IN": ["या मार्च 20,500 लोक आले.", "या जून 5,00,000 मते पडली."], "gu-IN": ["આ માર્ચ 20,500 લોકો આવ્યા.", "આ જૂન 5,00,000 મત પડ્યા."], "pa-IN": ["ਇਸ ਮਾਰਚ 20,500 ਲੋਕ ਆਏ।", "ਇਸ ਜੂਨ 5,00,000 ਵੋਟਾਂ ਪਈਆਂ।"], "od-IN": ["ଏହି ମାର୍ଚ୍ଚ 20,500 ଲୋକ ଆସିଥିଲେ।", "ଏହି ଜୁନ 5,00,000 ଭୋଟ ପଡ଼ିଲା।"]}.items():
    both(code, "count after a month", f"In March 20,500 people in {code[:2]} keeps the whole count", "The month, then the whole count.", MONTH, texts)
MIN = "The hyphen is said as minus, or to is lost, so a warm range becomes a frost."
both("en-IN", "ranges said as minus", "Store at 2°C-8°C is said with to, never minus", "Two to eight degrees Celsius.", MIN, ["Store the vaccine at 2°C-8°C.", "Humidity must be 40%-60%.", "Store at 20°C - 25°C only."])
for code, t in {"hi-IN": ["टीका 2°C-8°C पर रखें।", "छूट 5%-10% है।"], "ta-IN": ["தடுப்பூசியை 2°C-8°C இல் வைக்கவும்.", "தள்ளுபடி 5%-10% ஆகும்."], "te-IN": ["టీకాను 2°C-8°C వద్ద ఉంచండి.", "తగ్గింపు 5%-10% ఉంది."], "bn-IN": ["টিকা 2°C-8°C এ রাখুন।", "ছাড় 5%-10% আছে।"], "mr-IN": ["लस 2°C-8°C वर ठेवा.", "सूट 5%-10% आहे."], "kn-IN": ["ಲಸಿಕೆಯನ್ನು 2°C-8°C ನಲ್ಲಿ ಇಡಿ.", "ರಿಯಾಯಿತಿ 5%-10% ಇದೆ."]}.items():
    check(code, "ranges said as minus", f"A range of heat or percent in {code[:2]} is not said with minus", "Two to eight degrees.", MIN, t, (), "critical")
GL = "A part of the date is spelled out letter by letter, such as T W E N T Y, or a day is lost."
both("en-IN", "date ranges", "20-25 March is said with two days and to", "Twentieth to twenty fifth of March.", GL, ["The office is shut 20-25 March.", "The camp is on March 5-8 here.", "Exams run 10-12 June 2026."])
check("en-IN", "date lists", "Two days of one month typed together are both said", "Fifth and sixth of March.", GL, ["Come on 5,6 March.", "Come on 5/6 March.", "Come on 5 & 6 March.", "Come on 5-March-2026.", "Stay 01/02/2026-05/02/2026.", "Stay 5 March-10 March."], ["Come on 5 and 6 March."], "high")
SP = "The word rupees is spelled out as R U P E E S and the next number is said digit by digit."
for code, t in {"hi-IN": "किराया ₹15,000-20,000 है।", "ta-IN": "வாடகை ₹15,000-20,000 ஆகும்.", "te-IN": "అద్దె ₹15,000-20,000 ఉంది.", "bn-IN": "ভাড়া ₹15,000-20,000 হবে।", "mr-IN": "भाडे ₹15,000-20,000 आहे.", "kn-IN": "ಬಾಡಿಗೆ ₹15,000-20,000 ಇದೆ.", "gu-IN": "ભાડું ₹15,000-20,000 છે.", "pa-IN": "ਕਿਰਾਇਆ ₹15,000-20,000 ਹੈ।", "ml-IN": "വാടക ₹15,000-20,000 ആണ്.", "od-IN": "ଭଡ଼ା ₹15,000-20,000 ଅଟେ।"}.items():
    second(code, "price ranges, second voice", f"A price range in {code[:2]} is said with to by a second voice", "Fifteen to twenty k rupees.", SP, [t], (), "critical")

if __name__ == "__main__":
    f.finish("fresh_19.json", OUT)
