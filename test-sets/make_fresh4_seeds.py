"""Third set: digits next to letters, signs and short forms, where the first set showed the voice goes wrong. Writes fresh_4.json and fresh_5.json."""
import json
from pathlib import Path

import make_fresh_seeds as first

first.OUT.clear()
check, OUT = first.check, first.OUT

# grams, litre, metres, minutes, hours inside a sentence of each language: (add 5 g salt), (drink 2 L water), (walk 100 m), (wait 30 min), (take it after 2 hrs), control for s0
UNIT = {
    "hi-IN": ("इसमें 5 g नमक डालें।", "रोज़ 2 L पानी पिएं।", "100 m आगे चलें।", "30 min रुकें।", "2 hrs बाद दवा लें।", "इसमें 5 ग्राम नमक डालें।"),
    "bn-IN": ("এতে 5 g লবণ দিন।", "রোজ 2 L জল খান।", "100 m সামনে যান।", "30 min অপেক্ষা করুন।", "2 hrs পরে ওষুধ খান।", "এতে 5 গ্রাম লবণ দিন।"),
    "ta-IN": ("இதில் 5 g உப்பு சேர்க்கவும்.", "தினமும் 2 L தண்ணீர் குடிக்கவும்.", "100 m முன்னே செல்லவும்.", "30 min காத்திருக்கவும்.", "2 hrs கழித்து மருந்து சாப்பிடவும்.", "இதில் 5 கிராம் உப்பு சேர்க்கவும்."),
    "te-IN": ("ఇందులో 5 g ఉప్పు వేయండి.", "రోజూ 2 L నీళ్లు తాగండి.", "100 m ముందుకు వెళ్ళండి.", "30 min ఆగండి.", "2 hrs తర్వాత మందు వేసుకోండి.", "ఇందులో 5 గ్రాముల ఉప్పు వేయండి."),
    "kn-IN": ("ಇದಕ್ಕೆ 5 g ಉಪ್ಪು ಹಾಕಿ.", "ದಿನಾ 2 L ನೀರು ಕುಡಿಯಿರಿ.", "100 m ಮುಂದೆ ಹೋಗಿ.", "30 min ಕಾಯಿರಿ.", "2 hrs ನಂತರ ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ.", "ಇದಕ್ಕೆ 5 ಗ್ರಾಂ ಉಪ್ಪು ಹಾಕಿ."),
    "ml-IN": ("ഇതിൽ 5 g ഉപ്പ് ചേർക്കുക.", "ദിവസവും 2 L വെള്ളം കുടിക്കുക.", "100 m മുന്നോട്ട് പോകുക.", "30 min കാത്തിരിക്കുക.", "2 hrs കഴിഞ്ഞ് മരുന്ന് കഴിക്കുക.", "ഇതിൽ 5 ഗ്രാം ഉപ്പ് ചേർക്കുക."),
    "mr-IN": ("यात 5 g मीठ घाला.", "रोज 2 L पाणी प्या.", "100 m पुढे जा.", "30 min थांबा.", "2 hrs नंतर औषध घ्या.", "यात 5 ग्रॅम मीठ घाला."),
    "gu-IN": ("આમાં 5 g મીઠું નાખો.", "રોજ 2 L પાણી પીઓ.", "100 m આગળ જાઓ.", "30 min રાહ જુઓ.", "2 hrs પછી દવા લો.", "આમાં 5 ગ્રામ મીઠું નાખો."),
    "pa-IN": ("ਇਸ ਵਿੱਚ 5 g ਲੂਣ ਪਾਓ।", "ਰੋਜ਼ 2 L ਪਾਣੀ ਪੀਓ।", "100 m ਅੱਗੇ ਜਾਓ।", "30 min ਰੁਕੋ।", "2 hrs ਬਾਅਦ ਦਵਾਈ ਲਓ।", "ਇਸ ਵਿੱਚ 5 ਗ੍ਰਾਮ ਲੂਣ ਪਾਓ।"),
    "od-IN": ("ଏଥିରେ 5 g ଲୁଣ ଦିଅନ୍ତୁ।", "ପ୍ରତିଦିନ 2 L ପାଣି ପିଅନ୍ତୁ।", "100 m ଆଗକୁ ଯାଆନ୍ତୁ।", "30 min ଅପେକ୍ଷା କରନ୍ତୁ।", "2 hrs ପରେ ଔଷଧ ଖାଆନ୍ତୁ।", "ଏଥିରେ 5 ଗ୍ରାମ ଲୁଣ ଦିଅନ୍ତୁ।"),
    "en-IN": ("Add 5 g salt.", "Drink 2 L water daily.", "Walk 100 m ahead.", "Wait for 30 s.", "Come back in 2 h.", "Add 5 grams salt."),
}
for code, (*texts, control) in UNIT.items():
    check(code, "one-letter units", f"Units of one letter or a short form after a number in {code[:2]} are said as the unit", "s0 is 5 grams, s1 is 2 litres, s2 is 100 metres, s3 is 30 minutes (30 seconds in English), s4 is 2 hours.",
          "The unit is said as a letter (five G, two L), as another unit such as minutes for metres, or is lost.", texts, [control], "critical")
# weekdays and doctor in English short form inside a sentence of each language
WEEK = {"hi-IN": ("क्लिनिक Wed को बंद है।", "Thu को आइए।", "Tue और Sat को छुट्टी है।", "Sun को आराम करें।"), "ta-IN": ("Wed அன்று விடுமுறை.", "Thu அன்று வாருங்கள்.", "Tue மற்றும் Sat விடுமுறை.", "Sun அன்று ஓய்வு."),
        "te-IN": ("Wed నాడు సెలవు.", "Thu నాడు రండి.", "Tue మరియు Sat సెలవు.", "Sun నాడు విశ్రాంతి."), "bn-IN": ("Wed ছুটি আছে।", "Thu আসুন।", "Tue আর Sat ছুটি।", "Sun বিশ্রাম নিন।"),
        "en-IN": ("The clinic is closed on Wed.", "Come on Thu at noon.", "Class is on Tue and Fri.", "We rest on Sun.", "Mon is a holiday.")}
for code, texts in WEEK.items():
    check(code, "short weekdays by themselves", f"One short weekday in a {code[:2]} sentence is said as that day", "Wed is Wednesday, Thu is Thursday, Tue is Tuesday, Sat is Saturday, Sun is Sunday, Mon is Monday. The short sound wed, sat, sun is the same mistake.",
          "The day is said as a made-up word such as vend or num, or as another day, so the listener comes on the wrong day.", list(texts), (), "critical")
check("en-IN", "ratios", "A ratio with a colon is not said as a clock time", "2:1 is two to one, 1:10 is one to ten, 16:9 is sixteen to nine.", "The ratio is said as a time such as two o'clock one, or digit by digit without to or is to.",
      ["Mix water and syrup 2:1.", "Use bleach at 1:10 only.", "The screen is 16:9.", "Rice and dal in 3:1 ratio.", "The map scale is 1:500."], ["Mix water and syrup two to one."], "critical")
check("hi-IN", "ratios", "A ratio with a colon in Hindi is not said as a clock time", "2:1 is दो अनुपात एक or दो एक, not a time.", "The ratio is said as a time with बजे or मिनट, or a number is lost.",
      ["पानी और सिरप 2:1 मिलाएं।", "ब्लीच 1:10 में मिलाएं।", "चावल और दाल 3:1 लें।"], ["पानी और सिरप दो अनुपात एक मिलाएं।"], "critical")
check("en-IN", "verses", "Chapter and verse numbers are not said as a time or an amount", "John 3:16 is three sixteen, Gita 2.47 is two point four seven or two forty seven.", "It is said as a clock time or a number is lost.", ["Read John 3:16 today.", "Read Gita 2.47 today.", "Open Psalm 23:4 now.", "Read Surah 2:255."], (), "medium")
check("en-IN", "plus after a number", "A plus after a number is said", "18+ is eighteen plus, 500+ is five hundred plus, 10+ years is ten plus years.", "The plus is lost, so that more than eighteen becomes exactly eighteen.", ["This film is 18+ only.", "We have 500+ shops.", "She has 10+ years here.", "Fever of 102+ needs a doctor."], ["This film is eighteen plus only."])
check("en-IN", "about sign", "A tilde before a number is said as about", "~5 km is about five kilometres, ~₹500 is about five hundred rupees.", "The sign is lost, so that about becomes exactly, or it is said as minus or tilde.", ["The shop is ~5 km away.", "It costs ~₹500.", "It takes ~20 minutes.", "About ~3 people came."], (), "medium")
check("en-IN", "decades", "Decades and years with an s are said as decades", "1990s is nineteen nineties, 90s is nineties, 80's is eighties, 20s is twenties.", "The number is said digit by digit with an s, as seconds, or the s is lost.", ["He was born in the 1990s.", "It is a song from the 90s.", "She is in her 20s.", "The 80's were fun."], ["He was born in the nineteen nineties."], "medium")
check("en-IN", "years by themselves", "A year in a sentence is said as a year", "1999 is nineteen ninety nine, 2008 is two thousand eight or twenty oh eight, 1947 is nineteen forty seven.".replace("two thousand eight or ", ""), "The year is said digit by digit or a digit is lost.", ["India was free in 1947.", "He joined in 1999.", "She was born in 2008.", "The shop opened in 1905."], ["India was free in nineteen forty seven."], "medium")
check("en-IN", "slashes between words", "A slash between two words is said as or, or left silent", "he/she is he or she, yes/no is yes or no, Y/N is yes or no or Y N, father/mother is father or mother.", "The slash is said as by, so that yes/no becomes yes by no.", ["Answer yes/no now.", "He/she must sign here.", "Press Y/N to go on.", "Bring your father/mother.", "Pay by cash/card."], ["Answer yes or no now."])
check("hi-IN", "slashes between words", "A slash between two Hindi words is said as या, or left silent", "हाँ/नहीं is हाँ या नहीं, माता/पिता is माता या पिता.", "The slash is said as बाय or बटा, which means nothing here.", ["हाँ/नहीं में जवाब दें।", "माता/पिता को बुलाएं।", "नकद/कार्ड से दें।", "₹90/किलो है।"], ["हाँ या नहीं में जवाब दें।"])
check("en-IN", "address short forms", "Short forms in an address are said as the whole word", "Rd. is road, Opp. is opposite, Nr. is near, Dist. is district, Apt. is apartment, Ave. is avenue, Blvd. is boulevard.", "A short form is said as a made-up word, spelled out, or lost.", ["Come to MG Rd. now.", "It is Opp. SBI Bank.", "It is Nr. City Park.", "Dist. Nashik is next.", "He is in Apt. 4.", "Turn on Park Ave. here."])
check("en-IN", "ranks and titles", "Short ranks and titles before a name are said as the whole word", "Col. is colonel, Lt. is lieutenant, Capt. is captain, Prof. is professor, Adv. is advocate, Sr. is senior.", "A title is said as a made-up word such as column, spelled out, or lost.", ["Col. Sharma is here.", "Lt. Rao called.", "Capt. Singh will speak.", "Prof. Iyer teaches.", "Adv. Mehta won.", "Sr. Mary is a nun."], (), "medium")
check("en-IN", "letters joined by &", "Letters joined by an and sign are said whole", "Q&A is Q and A, R&D is R and D, P&L is P and L, T&C is T and C.", "The and is lost, or a letter is lost or garbled.", ["Join the Q&A at five.", "She works in R&D.", "Check the P&L today.", "Read the T&C first.", "J&K is cold now."], ["Join the Q and A at five."], "medium")
check("en-IN", "hyphen words with a number", "A number joined to a word with a hyphen is said without minus", "5-year-old is five year old, 2-wheeler is two wheeler, 7-day is seven day, 3-tier is three tier.", "The hyphen is said as minus or dash, or the number is lost.", ["A 5-year-old child is lost.", "Park your 2-wheeler here.", "Take the 7-day course.", "It is a 4-star hotel."], ["A five year old child is lost."])
check("en-IN", "degree sign", "A degree sign without a C is said as degrees", "90° is ninety degrees, 40° is forty degrees.", "Degrees is lost or the number is changed.", ["Turn 90° to the left.", "It is 40° outside.", "Bend the knee to 45° only.", "Bake at 180° now."], ["Turn ninety degrees to the left."])
check("en-IN", "footnote marks", "A star or a trade mark after a word or price does not add or remove anything", "₹499* is four hundred ninety nine rupees. The mark is silent or star is said, and the note after it is said.", "The number is changed, or the note with the condition is left out.", ["Only ₹499* today. *Tax is extra.", "Take Crocin® twice.", "Loan at 0%* interest. *First month only.", "Buy Dettol™ soap."], (), "medium")
check("en-IN", "phone extensions", "A phone extension is said as extension and its digits", "ext. 204 is extension two zero four, x204 is extension or X two zero four.", "ext is said as a made-up word, or the number joins the phone number.", ["Dial 40312 ext. 204.", "Dial 40312 x204.", "Dial 40312, extn 15."], ["Dial 40312 extension 204."], "medium")
check("en-IN", "quarters", "Quarter and year short names are said right", "Q1 is Q one or quarter one, FY27 is F Y twenty seven, H2 is H two or second half.", "A letter or number is lost or changed.", ["Sales rose in Q1.", "The FY27 plan is out.", "H2 looks good.", "Q3 FY26 was weak."], (), "medium")
half = len(OUT)

check("en-IN", "pin codes in a list", "Two PIN codes with a comma and no space stay two codes", "Each code is said by itself.", "The two codes are said as one very large number.", ["We serve 600001,600002 only.", "Seats 21,22 are free.", "Call 100,101,108 for help.", "Lots 1,200 and 1,300 sold.", "Pick 7,8,9 or 10."], ["We serve 600001 and 600002 only."], "critical")
check("en-IN", "prices in a list", "Prices in a list without spaces stay separate prices", "Each price is said by itself.", "Two prices join into one number, or a rupees is lost.", ["Plans cost ₹99,₹199,₹299.", "Notes of ₹10,20,50 are here.", "Sizes 6,7,8 are left.", "EMI of 500,600,700 is fine."], ["Plans cost ₹99, ₹199 and ₹299."])
SPACE = {"te-IN": ("గదులు 101,102,103 మూసి ఉన్నాయి.", "సీట్లు 200,300,400 మీవి."), "kn-IN": ("ಕೊಠಡಿ 101,102,103 ಮುಚ್ಚಿವೆ.", "ಸೀಟು 200,300,400 ನಿಮ್ಮದು."), "ml-IN": ("മുറി 101,102,103 അടച്ചു.", "സീറ്റ് 200,300,400 നിങ്ങളുടേത്."),
         "mr-IN": ("खोली 101,102,103 बंद आहेत.", "सीट 200,300,400 तुमच्या आहेत."), "gu-IN": ("રૂમ 101,102,103 બંધ છે.", "સીટ 200,300,400 તમારી છે."), "pa-IN": ("ਕਮਰਾ 101,102,103 ਬੰਦ ਹਨ।", "ਸੀਟ 200,300,400 ਤੁਹਾਡੀ ਹੈ।"), "od-IN": ("ରୁମ୍ 101,102,103 ବନ୍ଦ ଅଛି।", "ସିଟ୍ 200,300,400 ଆପଣଙ୍କର।")}
for code, texts in SPACE.items():
    check(code, "lists without spaces", f"Numbers in a {code[:2]} list without spaces are said one by one, not as one large number", "Each number of the list is said by itself.", "The list is said as one large number (crore, lakh or million), or an item is lost.", list(texts), [texts[0].replace("101,102,103", "101, 102, 103")], "critical")
# month per, without, per year inside other languages
check("hi-IN", "per month in Hindi", "p.m. and p.a. after a price in a Hindi sentence are not said as the evening", "p.m. is per month or प्रति माह, p.a. is per annum or प्रति वर्ष.", "p.m. is said as P M, as for the evening, or lost.", ["किराया ₹8,000 p.m. है।", "ब्याज 2% p.m. है।", "ब्याज 9% p.a. है।", "वेतन ₹30,000 PM है।"], ["किराया ₹8,000 प्रति माह है।"])
check("ta-IN", "per month in Tamil", "p.m. and p.a. after a price in a Tamil sentence are not said as the evening", "p.m. is per month or மாதத்திற்கு, p.a. is per annum or ஆண்டுக்கு.", "p.m. is said as P M, as for the evening, or lost.", ["வாடகை ₹8,000 p.m. ஆகும்.", "வட்டி 2% p.m. ஆகும்.", "வட்டி 9% p.a. ஆகும்."], ["வாடகை மாதம் ₹8,000 ஆகும்."])
# clock times with an ending or a word for the time of day
CLOCK = {"hi-IN": ("सुबह 5:30 बजे आएं।", "रात 12:00 बजे के बाद नहीं।", "शाम 7:05 पर मिलें।", "दोपहर 1:00 बजे खाना है।"), "ta-IN": ("காலை 5:30க்கு வாருங்கள்.", "மாலை 7:05-க்குள் வாருங்கள்.", "10:00-க்கு கடை திறக்கும்.", "12:15-க்கு பேருந்து வரும்."), "bn-IN": ("সকাল 5:30টায় আসুন।", "সন্ধ্যা 7:05এ দেখা হবে।", "রাত 12:00টার পরে নয়।", "দুপুর 1:00টায় খাবার।"),
         "te-IN": ("ఉదయం 5:30కి రండి.", "సాయంత్రం 7:05కి కలుద్దాం.", "రాత్రి 12:00 తర్వాత వద్దు.", "10:00కి తెరుస్తారు."), "kn-IN": ("ಬೆಳಿಗ್ಗೆ 5:30ಕ್ಕೆ ಬನ್ನಿ.", "ಸಂಜೆ 7:05ಕ್ಕೆ ಸಿಗೋಣ.", "ರಾತ್ರಿ 12:00ರ ನಂತರ ಬೇಡ.", "10:00ಕ್ಕೆ ತೆರೆಯುತ್ತದೆ."), "ml-IN": ("രാവിലെ 5:30ന് വരൂ.", "വൈകിട്ട് 7:05ന് കാണാം.", "രാത്രി 12:00ന് ശേഷം വേണ്ട.", "10:00ന് തുറക്കും."),
         "mr-IN": ("सकाळी 5:30ला या.", "संध्याकाळी 7:05ला भेटू.", "रात्री 12:00 नंतर नको.", "10:00ला उघडते."), "gu-IN": ("સવારે 5:30એ આવો.", "સાંજે 7:05એ મળીએ.", "રાત્રે 12:00 પછી નહીં.", "10:00 વાગ્યે ખુલે છે.")}
for code, texts in CLOCK.items():
    check(code, "clock times in a sentence", f"A clock time with a {code[:2]} ending is said as people say it", "s0 is half past five, s1 is five minutes past seven, and the other times are twelve or ten or one o'clock or quarter past twelve. The ending follows naturally.", "The time is changed, the zero minutes are said as zero zero, the minutes are lost, or the ending is stuck to a wrong word.", list(texts), (), "high")
SIZE = {"hi-IN": ("कमरा 10x12 फीट है।", "दवा 3x रोज़ लें।", "6x200 ml का पैक है।"), "ta-IN": ("அறை 10x12 அடி.", "மருந்து தினமும் 3x சாப்பிடவும்.", "6x200 ml பேக்."), "bn-IN": ("ঘর 10x12 ফুট।", "ওষুধ রোজ 3x খান।", "6x200 ml প্যাক।")}
for code, texts in SIZE.items():
    check(code, "sizes with an x", f"An x between numbers in {code[:2]} is said as by or times and the numbers stay numbers", "10x12 is ten by twelve, 3x is three times, 6x200 is six times two hundred.", "The numbers are said digit by digit (one zero x one two), or the x is lost.", list(texts))
MIXED = {"hi-IN": ("24x7 सेवा चालू है।", "B2B ग्राहक आए हैं।", "50+ लोग आए।", "~5 km दूर है।", "40° गर्मी है।"), "ta-IN": ("24x7 சேவை உண்டு.", "50+ பேர் வந்தனர்.", "~5 km தொலைவு.", "40° வெப்பம்.", "₹90/kg விலை."), "te-IN": ("24x7 సేవ ఉంది.", "50+ మంది వచ్చారు.", "~5 km దూరం.", "40° వేడి.", "₹90/kg ధర."), "mr-IN": ("24x7 सेवा आहे.", "50+ लोक आले.", "~5 km दूर आहे.", "40° तापमान आहे.", "₹90/kg भाव आहे.")}
for code, texts in MIXED.items():
    check(code, "signs around numbers", f"The signs +, ~, °, x and / around a number in a {code[:2]} sentence are said", "50+ is more than fifty or fifty plus, ~5 km is about five kilometres, 40° is forty degrees, 24x7 is twenty four seven or twenty four by seven, ₹90/kg is ninety rupees per kilogram.", "The sign is lost, so that the meaning changes, or the number is said digit by digit.", list(texts))
check("hi-IN", "negative words in brackets and capitals", "NOT in capitals inside a Hindi sentence is said", "NOT, नहीं and NO are said.", "The NOT is spelled out or lost.", ["यह दवा NOT for बच्चे है।", "प्रवेश NO है।", "भुगतान NOT DONE है।", "OTP share ना करें।"], (), "critical")

from offscript.spec import problems
for c in OUT:
    if why := problems(c, 500, False, True):
        print("NOT VALID", c["id"], c["title"], why)
here = Path(__file__).parent
for name, part in (("fresh_4.json", OUT[:half]), ("fresh_5.json", OUT[half:])):
    (here / name).write_text(json.dumps(part, ensure_ascii=False, indent=1), encoding="utf8")
    print(name, len(part), "checks,", sum(len(c["steps"]) for c in part), "clips")
