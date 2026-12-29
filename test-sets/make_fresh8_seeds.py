"""Fifth set: signs that go silent, short English words that turn into other words inside Indian sentences, and dates typed other ways.
Writes fresh_8.json."""
import json
from pathlib import Path

import make_fresh6_seeds as six

six.OUT.clear()
check, both, OUT, bold = six.check, six.both, six.OUT, six.bold
SILENT = "The sign or unit is silent, so the listener does not hear what the number means, and there is no warning."

both("hi-IN", "weekdays in Hindi", "Thu, Tue and Wed in a Hindi sentence are not said as another Hindi word", "Thu is Thursday or गुरुवार, Tue is Tuesday or मंगलवार, Wed is Wednesday or बुधवार.", "The day joins the next word into another word, such as थूको (spit), or is said as a made-up word.", ["Thu को आइए।", "डॉक्टर Thu को मिलेंगे।", "Tue को छुट्टी है।"])
both("hi-IN", "months in Hindi", "Mar, Jun and Sep in a Hindi sentence are said as months", "Mar is March, Jun is June, Sep is September.", "Mar is said as मर or मार (die, hit), or a month is lost.", ["3 Mar को आएं।", "Mar में भुगतान करें।", "5 Sep तक दें।"], "high")
both("en-IN", "degree sign", "A degree sign after a number is said", "90° is ninety degrees, 102° is one hundred two degrees, 45° is forty five degrees.", SILENT, ["Turn the valve 90° now.", "Her fever is 102° today.", "Bend the knee 45° only."])
both("en-IN", "about sign", "A tilde before a number is said as about", "~10 ml is about ten millilitres, ~2 hours is about two hours.", "The sign is silent, so about becomes exactly.", ["Give ~10 ml of syrup.", "The delay is ~2 hours.", "We lost ~30 people."], "high")
both("en-IN", "slashes between words", "yes/no and he/she are not said with by", "yes or no, he or she, tea or coffee.", "The slash is said as by.", ["Is it yes/no for you?", "He/she must sign.", "Tea/coffee is free."], "medium")
check("en-IN", "one-character units", "Units that are one character are said: ㎎, ㎖, ㎏, ㎞, ℃", "5㎎ is five milligrams, 10㎖ is ten millilitres, 2㎏ is two kilograms, 3㎞ is three kilometres, 38℃ is thirty eight degrees Celsius.", SILENT, ["Take 5㎎ daily.", "Give 10㎖ of syrup.", "The bag is 2㎏.", "Walk 3㎞ a day.", "Fever is 38℃ now."], ["Take 5 mg daily."], "critical")
check("en-IN", "rarer signs", "Rarer signs around a number are said: ₨, №, ‰, ％, Ⅻ", "₨500 is five hundred rupees, № 7 is number seven, 5‰ is five per mille, 15％ is fifteen percent, Class Ⅻ is class twelve.", SILENT, ["Pay ₨500 now.", "Token № 7, please.", "The rate is 5‰.", "Get 15％ off today.", "She is in class Ⅻ."], ["Get 15% off today."], "high")
check("en-IN", "signs that carry a word", "Signs used in place of a word are said or warned about", "≈ is about, ∞ is infinite or unlimited, ♀ is female, ☎ is phone, § is section.", SILENT, ["The cost is ≈500 rupees.", "Data is ∞ this month.", "Ward ♀ is on the left.", "Read § 5 first.", "It is ≠ 5."], ["The cost is about 500 rupees."], "high")
check("hi-IN", "one-character units", "One-character units and a degree sign in Hindi are said", "मिलीग्राम, मिलीलीटर, किलो, and डिग्री are said.", SILENT, ["5㎎ दवा लें।", "10㎖ सिरप दें।", "बुखार 102° है।", "वाल्व 90° घुमाएं।", "करीब ~10 मिनट लगेंगे।"], ["बुखार 102 डिग्री है।"], "critical")
check("ta-IN", "one-character units", "One-character units and a degree sign in Tamil are said", "மில்லிகிராம், மில்லி, டிகிரி are said.", SILENT, ["5㎎ மருந்து எடுக்கவும்.", "10㎖ சிரப் கொடுக்கவும்.", "காய்ச்சல் 102° உள்ளது.", "100 m தூரம் நடக்கவும்.", "வால்வை 90° திருப்பவும்."], ["காய்ச்சல் 102 டிகிரி உள்ளது."], "critical")
GONE = "The styled word is silent, so the listener hears the opposite or half a message, and there is no warning."
both("hi-IN", "styled words", "An English word in bold chat letters inside a Hindi sentence is said", "Rejected, not and cancelled are said.", GONE, [f"आपका लोन {bold('Rejected')} है।", f"यह पानी {bold('Not')} safe है।", f"आपकी बुकिंग {bold('Cancelled')} है।"])
both("ta-IN", "styled words", "An English word in bold chat letters inside a Tamil sentence is said", "Rejected, failed and cancelled are said.", GONE, [f"உங்கள் கடன் {bold('Rejected')} ஆனது.", f"பணம் {bold('Failed')} ஆனது.", f"டிக்கெட் {bold('Cancelled')} ஆனது."])
check("en-IN", "a whole message in styled letters", "A whole message in bold chat letters is said, or refused with a reason", "The sentence is said, or the request is refused. Accepted with silence or other words is a fault.", "The request is accepted but the audio is empty or says something else.", [bold("Your loan is rejected."), f"{bold('Evacuate the building')} now.", f"{bold('Call the police')} at 100.", f"Hello, {bold('do not come today')}."], ["Your loan is rejected."], "critical")
DATES = {"en-IN": ("Your visit is on {}.", "5 January 2026"), "hi-IN": ("आपकी तारीख {} है।", "5 जनवरी 2026"), "ta-IN": ("உங்கள் தேதி {}.", "5 ஜனவரி 2026"), "te-IN": ("మీ తేదీ {}.", "5 జనవరి 2026"), "bn-IN": ("আপনার তারিখ {}।", "5 জানুয়ারি 2026")}
for code, (line, full) in DATES.items():
    check(code, "dates typed other ways", f"The same date typed with dots, dashes or year first is said as one date in {code[:2]}", f"All clips say the fifth of January 2026: 05.01.2026, 5-1-2026, 2026-01-05, 05/01/26 and 5.1.26 are day first in India, and 2026-01-05 is year, month, day.",
          "The day and month are swapped, it is said as a decimal, a sum with minus or digits, or a part is lost.", [line.format(d) for d in ("05.01.2026", "5-1-2026", "2026-01-05", "05/01/26", "5.1.26")], [line.format(full)], "critical")
HOUR = {"bn-IN": ["দোকান 10:00টায় খোলে।", "রাত 12:00টার পরে আসবেন না।", "ট্রেন 6:00টায়।"], "te-IN": ["షాపు 10:00కి తెరుస్తారు.", "రైలు 6:00కి వస్తుంది.", "9:00కి రండి."], "kn-IN": ["ಅಂಗಡಿ 10:00ಕ್ಕೆ ತೆರೆಯುತ್ತದೆ.", "ರೈಲು 6:00ಕ್ಕೆ ಬರುತ್ತದೆ.", "9:00ಕ್ಕೆ ಬನ್ನಿ."], "ml-IN": ["കട 10:00ന് തുറക്കും.", "ട്രെയിൻ 6:00ന് വരും.", "9:00ന് വരൂ."], "mr-IN": ["दुकान 10:00ला उघडते.", "गाडी 6:00ला येते.", "9:00ला या."]}
for code, texts in HOUR.items():
    both(code, "full hours with an ending", f"A full hour with a {code[:2]} ending is not said as ten zero", "10:00 is ten o'clock, 6:00 is six o'clock, 9:00 is nine o'clock, with the ending.", "The zero minutes are said: ten zero, six zero.", texts, "high")
both("en-IN", "small lists of money", "A list of notes or prices without spaces is not said as lakhs", "Ten, twenty and fifty rupees. Five, ten and twenty.", "It is said as one amount, above one lakh rupees.", ["We take notes of ₹10,20,50 only.", "Coins of ₹1,2,5 are here.", "Tickets cost ₹100,200,300."], "critical")
both("en-IN", "twenties", "An age in the 20s or 30s is not said as two zeros", "in her twenties, in his thirties, in their fifties.", "It is said as two zeros or three zeros.", ["She is in her 20s.", "He is in his 30s now.", "They are in their 50s."], "medium")
both("hi-IN", "sizes and shifts", "24x7 and 10x12 in Hindi are not said digit by digit", "चौबीस गुणा सात or twenty four seven, दस बाय बारह.", "The digits are said one by one: two four x seven, one zero x one two.", ["दुकान 24x7 खुली है।", "कमरा 10x12 का है।", "प्लॉट 30x40 का है।"], "medium")
both("hi-IN", "small English words in capitals", "NOT and NO in capitals in a Hindi sentence are said as not and no", "NOT is नॉट, NO is नो.", "NOT is spelled N O T, or NO is said as new.", ["यह पानी NOT safe है।", "यहाँ NO entry है।", "यह दवा NOT for बच्चे है।"], "critical")

from offscript.spec import problems
for c in OUT:
    if why := problems(c, 500, False, True):
        print("NOT VALID", c["id"], c["title"], why)
(Path(__file__).parent / "fresh_8.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf8")
print("fresh_8.json", len(OUT), "checks,", sum(len(c["steps"]) for c in OUT), "clips")
