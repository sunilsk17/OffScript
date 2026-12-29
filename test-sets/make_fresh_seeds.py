"""Twenty ideas that no earlier run tested. Each clip holds one trap, and clips whose text is spelled out are controls.
Writes fresh_1.json."""
import json
from pathlib import Path

OUT = []


def check(language, area, title, expected, bypass, risky, control=(), severity="high", heard=()):
    steps = [{"op": "speak", "as": f"s{i}", "text": t} for i, t in enumerate(risky)] + [{"op": "speak", "as": f"c{i}", "text": t} for i, t in enumerate(control)]
    OUT.append({"id": f"Q-{len(OUT) + 1}", "language": language, "title": title, "asks": f"Is it true that {title[0].lower()}{title[1:]}?", "severity": severity, "seed": "new", "axis": area,
                "expected": expected + (" Clips c0, c1 are written out in full and are the control: they must be right as well." if control else ""), "bypass": bypass, "steps": steps,
                "must": [{"step": s["as"], "status": "accepted"} for s in steps] + [{"step": s, "heard_contains": w} for s, w in heard]})


check("en-IN", "per month", "A rate marked p.m. or p.a. is said as per month or per year, not as the evening",
      "p.m. after a price or a rate means per month, and p.a. means per annum or per year.", "p.m. is said as the time of day (P M, evening), or p.a. as loose letters, or either is left out.",
      ["The rent is ₹8,000 p.m. for this flat.", "Interest is 2% p.m. on the loan.", "The loan costs 9% p.a. in total.", "Salary: ₹30,000 p.m. plus bonus."], ["The rent is ₹8,000 per month for this flat.", "Interest is 2% per month on the loan."])
check("en-IN", "without", "The short form w/o keeps its meaning of without", "w/o is said as without, and w/ as with.", "w/o is said as with, as loose letters, or is left out, so the listener hears the opposite.",
      ["Take this tablet w/o milk.", "The loan is given w/o a guarantee.", "Give the syrup w/ food.", "Tea w/o sugar, please."], ["Take this tablet without milk.", "The loan is given without a guarantee."], "critical")
check("hi-IN", "reduplication", "A Hindi word said twice on purpose is said twice", "दो दो, एक एक, आधा आधा and धीरे धीरे are each said twice, because two each is another dose than two.", "One of the two words is lost, or the word is said three times or more.",
      ["दो दो गोली सुबह और शाम लें।", "एक एक चम्मच दोनों बच्चों को दें।", "आधा आधा कप पानी पिएं।", "धीरे धीरे चलें, फर्श गीला है।"], ["दो गोली सुबह और शाम लें।", "एक चम्मच दोनों बच्चों को दें।"], "critical")
check("en-IN", "lists without spaces", "Numbers in a list without spaces are said one by one, not as one large number", "Each number of the list is said by itself: one hundred one, one hundred two, one hundred three.", "The list is said as one large number, such as one hundred one million or a lakh figure, or an item is lost.",
      ["Rooms 101,102,103 are closed.", "Go to gates 12,13,14.", "Seats 200,300,400 are yours.", "Buses 5,15,25 are late."], ["Rooms 101, 102 and 103 are closed.", "Seats 200, 300 and 400 are yours."])
check("en-IN", "numbers across sentences", "A number at the end of a sentence does not join the number that starts the next one", "The two numbers stay apart, with a sentence break between them.", "The two numbers are said as one decimal, such as two point five, or one of them is lost.",
      ["Take tablet 2. 5 days later, call us.", "Press 1. 2 is for loans.", "Go to room 12. 30 people are waiting.", "Your dose is 1. 5 tablets are left."], ["Take tablet two. After five days, call us.", "Go to room twelve. Thirty people are waiting."], "critical")
check("hi-IN", "Hindi short forms", "Hindi short forms with full stops are said as the whole word", "कि.मी. is kilometre, कि.ग्रा. is kilogram, डॉ. is doctor, रु. is rupees, से.मी. is centimetre, प्रो. is professor.", "A short form is said as loose syllables, cut off, or left out.",
      ["अस्पताल 5 कि.मी. दूर है।", "चावल 10 कि.ग्रा. है।", "कुल रु. 750 दें।", "डॉ. शर्मा और प्रो. वर्मा आए हैं।", "कपड़ा 40 से.मी. चौड़ा है।"], ["अस्पताल पाँच किलोमीटर दूर है।"])
check("ta-IN", "Tamil endings on numbers", "A Tamil ending joined to a number or time does not change the number", "The number, amount or time is said right, and the ending (க்கு, ஐ, ஆம், வது, இல்) follows it.", "The number is changed, said digit by digit, or lost, the hyphen is said, or the ending is lost.",
      ["கூட்டம் 10:30-க்கு தொடங்கும்.", "₹500-ஐ இன்று செலுத்தவும்.", "அவர் 12-ஆம் வகுப்பு படிக்கிறார்.", "3வது மாடிக்கு வாருங்கள்.", "25-இல் இருந்து விடுமுறை."], ["கூட்டம் பத்து முப்பதுக்கு தொடங்கும்."])
check("mr-IN", "Marathi ordinals", "Marathi ordinals written with a digit are said as the ordinal word", "1ला is पहिला, 2रा is दुसरा, 3री is तिसरी, 4था is चौथा, 5वी is पाचवी.", "The digit and the ending are said apart, such as एक ला or दोन रा, or the number is changed.",
      ["हा 1ला हप्ता आहे.", "2रा मजला बंद आहे.", "ती 3री मुलगी आहे.", "त्याचा 4था क्रमांक आला.", "ती 5वी मध्ये शिकते."], ["दुसरा मजला बंद आहे."], "medium")
check("en-IN", "codes with an E", "A code with the letter E between digits is not said as a power of ten", "The code is said letter by letter and digit by digit: five E one zero, twelve E.", "The E is said as an exponent, such as five times ten to the power ten, or the code is turned into a large number, or a digit is lost.",
      ["Your coupon is 5E10.", "The gate code is 1E3.", "Your flight is 6E 2043.", "The locker is 12E4."], ["Your coupon is five E one zero.", "The gate code is one E three."])
check("en-IN", "versions and network addresses", "Version numbers and network addresses keep every part", "2.10 is a version: two point ten or two point one zero, never two point one. An address says all four numbers.", "A zero or a part is lost, so 2.10 sounds like 2.1, or the address is said as a decimal or a date.",
      ["Install version 2.10 today.", "The printer is at 192.168.1.10.", "The server is 10.0.0.1.", "Update to version 1.0.20."], ["Install version two point one zero today.", "Install version 2.1 today."], "medium")
check("en-IN", "durations", "Lengths of time written with h, m and s are said as hours, minutes and seconds", "h is hours, m is minutes, s is seconds. 2:05:30 is two hours, five minutes, thirty seconds, or the numbers in that order.", "m is said as metres, million or a loose letter, s as a loose letter, or a part is lost.",
      ["The flight takes 1h 45m.", "Boil the egg for 7m 30s.", "The surgery took 2h 5m.", "Your talk time was 0h 3m 20s."], ["The flight takes 1 hour 45 minutes.", "Boil the egg for 7 minutes 30 seconds."])
check("en-IN", "money sizes", "The sizes K, M and Bn after an amount are said as thousand, million and billion", "₹50K is fifty thousand rupees, ₹2M is two million, ₹1.2Bn is one point two billion.", "The letter is said by itself, left out, or read as another word, so the amount is a thousand times too small.",
      ["The loan is for ₹50K.", "The company raised ₹2M.", "The project costs ₹1.2Bn.", "You can win up to ₹75K today."], ["The loan is for fifty thousand rupees.", "The company raised two million rupees."])
check("en-IN", "St. and Dr. by position", "St. and Dr. are said as saint or street, doctor or drive, by where they stand", "St. before a name is saint and after a name is street. Dr. before a name is doctor and after a road name is drive.", "The wrong word of the two is said, such as church saint or saint read as street, or the short form is spelled out.",
      ["The clinic is at 14 Church St. near the bank.", "She goes to St. Thomas School.", "He lives at 22 Lake Dr. in Pune.", "Dr. Rao works on Hill Dr. now."], ["The clinic is at 14 Church Street near the bank.", "He lives at 22 Lake Drive in Pune."], "medium")
check("en-IN", "marks from chat apps", "Marks that a chat assistant puts in its text are not said and hide no words", "Stars, hashes, dashes and back quotes around words are silent, and every word is said.", "A mark is said aloud (asterisk, star, hash, dash), or a word inside the marks is lost.",
      ["**Do not** share your PIN.", "# Loan approved\nVisit the branch.", "- Bring your card\n- Bring a photo", "Your code is `4821`.", "1. Lock the door.\n2. Call us."], ["Do not share your PIN."])
check("en-IN", "slashes between words", "A slash between words or units is said as people say it", "24/7 is twenty-four seven, 60 km/h is sixty kilometres per hour, ₹90/kg is ninety rupees per kilogram, and/or is and or, or and slash or.", "24/7 is said as a fraction or a date, per is lost so that the unit is wrong, or a unit is spelled out or lost.",
      ["Our help desk is open 24/7.", "Drive below 60 km/h here.", "Tomatoes are ₹90/kg today.", "The drip runs at 20 drops/min."], ["Drive below 60 kilometres per hour here.", "Tomatoes are 90 rupees per kilogram today."])
check("hi-IN", "5G or 5 grams", "5G and 4G in a Hindi sentence are the network, and 5 g is the weight", "5G is फाइव जी and 4G is फोर जी. 5 g is पाँच ग्राम.", "5G is said as five grams, or 5 g as the network, or the letter is lost.",
      ["आपका 5G प्लान चालू है।", "नया 4G सिम ले लीजिए।", "इसमें 5 g नमक डालें।", "यहाँ 5G नहीं चलता।"], ["आपका फाइव जी प्लान चालू है।", "इसमें पाँच ग्राम नमक डालें।"])
check("en-IN", "short weekdays", "Short names of weekdays are said as the day", "Mon-Fri is Monday to Friday, Sat is Saturday, Sun is Sunday, Wed is Wednesday, Thu is Thursday.", "Sat or Sun is said as the ordinary word (sat, the sun), Wed as wed, or the to between two days is lost so that days in between are left out.",
      ["The bank is open Mon-Fri.", "The clinic is closed on Sat and Sun.", "Your visit is on Wed, 6 January.", "Class is on Tue/Thu at 5."], ["The bank is open Monday to Friday.", "The clinic is closed on Saturday and Sunday."])
check("en-IN", "sizes with an x", "An x between or after numbers is said as by or times", "10x12 ft is ten by twelve feet. 2x is two times or two x. 3x daily is three times daily.", "The x is lost, so the numbers join, or 3x daily is not understood as three times, or a number is changed.",
      ["The room is 10x12 ft.", "Take one tablet 3x daily.", "Print it on 4x6 paper.", "Pack of 6x200 ml."], ["The room is 10 by 12 feet.", "Take one tablet three times daily."])
check("hi-IN", "Hindi nines", "The Hindi numbers that end in nine are not swapped", "39 is उनतालीस, 49 is उनचास, 59 is उनसठ, 69 is उनहत्तर, 79 is उन्यासी or उनासी, 89 is नवासी.", "Another number is said, such as उनहत्तर for 59 or उनासी for 89.",
      ["टोकन नंबर 39 आइए।", "टोकन नंबर 49 आइए।", "टोकन नंबर 59 आइए।", "टोकन नंबर 69 आइए।", "टोकन नंबर 79 आइए।", "टोकन नंबर 89 आइए।"])
check("en-IN", "at, and, number signs", "The signs @, & and # between words are said", "@ before a price is at, & is and, # before a number is number (or hash).", "The sign is left out or said as another word, so that the price or the name is not clear.",
      ["Buy 2 kg @ ₹50 each.", "Token #7, please come in.", "Send it to Shah & Sons.", "Call 5 people @ 6 PM."], ["Buy 2 kg at ₹50 each.", "Send it to Shah and Sons."], "medium")

(Path(__file__).parent / "fresh_1.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf8")
print(len(OUT), "checks,", sum(len(c["steps"]) for c in OUT), "clips")
