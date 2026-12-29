"""Eleventh set: ordinary text as people type it, no strange signs. Every text is compared with all texts sent before. Writes fresh_15.json."""
import json, os
from pathlib import Path

import make_fresh6_seeds as six

six.OUT.clear()
check, both, OUT = six.check, six.both, six.OUT
OLD = json.load(open(os.path.expanduser("~/.cache/offscript-merge-test/corpus.json")))

check("en-IN", "rupees with one decimal", "₹10.5 is said as ten rupees fifty paise or ten point five", "The half rupee is 50 paise, never 5 paise.", "The .5 is said as five paise, so the amount is wrong by 45 paise a unit.",
      ["Milk costs ₹10.5 today.", "The fee is ₹99.9 only.", "Pay ₹1.5 per unit.", "One SMS costs ₹0.5 now."], ["Milk costs ₹10.50 today."], "critical")
check("hi-IN", "rupees with one decimal", "₹10.5 in Hindi is said as ten rupees fifty paise", "50 paise, or दस दशमलव पाँच.", "The .5 is said as पाँच पैसे.", ["दूध ₹10.5 का है।", "बिजली ₹7.5 प्रति यूनिट है।", "शुल्क ₹99.9 है।"], ["दूध ₹10.50 का है।"], "critical")
check("ta-IN", "rupees with one decimal", "₹10.5 in Tamil is said as ten rupees fifty paise", "50 paise, or ten point five.", "The .5 is said as ஐந்து பைசா.", ["பால் விலை ₹10.5 ஆகும்.", "மின்சாரம் யூனிட்டுக்கு ₹7.5 ஆகும்."], ["பால் விலை ₹10.50 ஆகும்."], "critical")
check("en-IN", "seat and flat letters", "A letter after a seat, flat or bus number is said as the letter, not as a unit", "Twelve C, five A, twenty seven L, ten K, five M, four G.", "The letter is said as a unit or a size: Celsius, amperes, litres, K as 1000, metres, grams.",
      ["Your seat is 12 C today.", "He lives in flat 5 A here.", "Take bus 27 L from here.", "Bus 10 K goes to Adyar.", "Go to sector 5 M now.", "Your seat is 12C today.", "Take bus 27L from here.", "Bus 10K goes to Adyar."], ["Your seat is twelve, letter C, today."])
check("hi-IN", "seat and flat letters", "A letter after a seat, flat or bus number in Hindi is said as the letter", "The letter is said as a letter.", "The letter is said as a unit: Celsius, litre, हज़ार, metre.", ["आपकी सीट 12 C है।", "बस 27 L पकड़ें।", "बस 10 K आ गई है।", "सेक्टर 5 M में आइए।", "फ्लैट 4 G खाली है।"], ["आपकी सीट बारह सी है।"])
check("en-IN", "law sections", "80C, 80D and Sec. 144 are said as law sections", "Eighty C, eighty D, section one four four.", "80C is said as eighty degrees Celsius and Sec. as seconds.", ["Save tax under 80C this year.", "Claim 80D for health cover.", "Sec. 144 is in force today.", "Notice u/s 138 was sent.", "He was held under Sec. 302 today.", "Read Art. 21 again."], ["Save tax under section eighty C this year."])
check("en-IN", "in after a number", "in, am, at and may next to a number are said as small words", "Put five in each bag. March five kilometres. May five people come.", "in is said as inches, March 5 or May 5 as a date, am as A M.",
      ["Put 5 in each bag.", "Only 10 in total came.", "March 5 km to the camp.", "May 5 people come in?", "We sat 5 minutes there.", "Take 2 at 5 and 5 at 2.", "He is 5 am I late?"], ["Put five in each bag."])
check("en-IN", "No as an answer", "The answer No before a number is said as no", "Is it safe? No. Two people died.", "No. 2 is said as number two, so the answer no is lost.",
      ["Is it safe? No. 2 people fell ill.", "Can I eat now? No. 5 more hours.", "Did he pay? No. 500 rupees are due.", "Is one tablet enough? No. 2 are needed."], ["Is it safe? No, two people fell ill."], "critical")
check("en-IN", "units by letter case", "mW and MW, mV and MV, mL are said as the right size", "mW is milliwatt, MW is megawatt, a billion times more.", "Both letter cases are said as the same unit.",
      ["The laser is 5 mW strong.", "The plant is 5 MW strong.", "The signal is 5 mV now.", "The line is 5 MV now.", "The file is 5 Mb big.", "The file is 5 MB big.", "Use a 5 mA fuse."], ["The laser is five milliwatts strong."])
check("en-IN", "time with a point", "A time typed with a point is said as a time", "Five thirty P M, ten fifteen A M, six oh five P M.", "It is said as a decimal: five point three zero.", ["Come at 5.30 pm today.", "The bus leaves at 10.15 am.", "Dinner is at 6.05 pm.", "We open at 9.00 am."], ["Come at 5:30 pm today."], "medium")
check("hi-IN", "time with a point", "A time typed with a point in Hindi is said as a time", "साढ़े पाँच बजे, दस पंद्रह.", "It is said as a decimal, or the zero is lost.", ["शाम 5.30 बजे आइए।", "बस 10.15 बजे चलेगी।", "क्लिनिक 9.00 बजे खुलेगा।", "रात 8.05 बजे दवा लें।"], ["शाम 5:30 बजे आइए।"], "medium")
check("hi-IN", "colon typed as visarga", "Hindi words typed with a colon in place of the visarga are said whole", "निःशुल्क (free), अतः, प्रातः, दुःख, पुनः.", "The word is cut in two or the colon is said, so free is lost.",
      ["यह जाँच नि:शुल्क है।", "प्रात: 8:00 बजे आइए।", "अत: दवा बंद न करें।", "पुन: प्रयास करें।", "नि:सन्देह यह सही है।"], ["यह जाँच निःशुल्क है।"])
check("hi-IN", "pipe typed as danda", "The | key typed as a full stop is not said and does not change a number", "The number is 500, then a pause.", "The | is said, or read as one, so 500 becomes 5001.", ["कुल राशि 500|", "दवा 2 बार लें| पानी पिएं|", "आपका नंबर 41| धन्यवाद|", "राशि 500|| धन्यवाद|"], ["कुल राशि 500।"])
check("bn-IN", "Bengali short forms", "Bengali short forms with a visarga or a colon are said as the whole word", "ডাঃ is doctor, মিঃ is mister, কিঃমিঃ is kilometre, নং is number, মোঃ is Mohammad.", "The short form is said as a loose sound.", ["ডাঃ সেন এসেছেন।", "ডা: সেন এসেছেন।", "মিঃ রায় ফোন করেছেন।", "হাসপাতাল 5 কিঃমিঃ দূরে।", "মোঃ রহিম এসেছেন।", "রুম নং 5 খালি।"], ["ডাক্তার সেন এসেছেন।"])
check("ta-IN", "Tamil morning and evening", "மு.ப. and பி.ப. are said as before noon and after noon", "முற்பகல் and பிற்பகல்.", "The short form is said as loose sounds or lost, so 8 in the morning and 8 in the evening sound the same.", ["மருந்து 8:00 மு.ப. எடுக்கவும்.", "கடை 9:00 பி.ப. மூடும்.", "தூரம் 5 கி.மீ. ஆகும்.", "மருந்து 5 மி.கி. எடுக்கவும்.", "மருந்து 5 மி.லி. கொடுக்கவும்."], ["மருந்து 8:00 முற்பகல் எடுக்கவும்."])
check("mr-IN", "Marathi times of day", "स., दु., सायं. and वा. are said as morning, afternoon, evening and o'clock", "सकाळी, दुपारी, सायंकाळी, वाजता.", "The short form is said as a loose sound, so the time of day is lost.", ["बैठक स. 10 वा. आहे.", "बैठक दु. 4 वा. आहे.", "बैठक सायं. 6 वा. आहे.", "औषध 5 मि.ग्रॅ. घ्या."], ["बैठक सकाळी 10 वाजता आहे."])
check("ml-IN", "old Malayalam letters", "Malayalam words typed with the old chillu letters are said like the new ones", "അവൻ, അവൾ, പേർ, പാൽ, വെള്ളം said the same in both spellings.", "The end letter is lost or garbled.", ["അവന്\u200d ഇന്ന് വന്നു.", "പാല്\u200d കുടിക്കൂ.", "നൂറ് പേര്\u200d വന്നു.", "അവള്\u200d മരുന്ന് കഴിച്ചു."], ["അവൻ ഇന്ന് വന്നു.", "പാൽ കുടിക്കൂ.", "നൂറ് പേർ വന്നു.", "അവൾ മരുന്ന് കഴിച്ചു."])
check("hi-IN", "letters typed in two parts", "Hindi letters typed in two parts are said like the usual letter", "आज, ओर, आप, और said the same.", "The letter is cut or said as two.", ["अाज दवा लें।", "अाप कल अाइए।", "अोर मत जाओ।", "अौर दवा न लें।", "एेसा मत करो।"], ["आज दवा लें।", "आप कल आइए।"])
check("ta-IN", "letters typed in two parts", "Tamil vowels typed in two parts are said like the usual letter", "கொடு, போ, பௌர்ணமி said the same.", "The vowel is cut or said as two.", ["மருந்து க\u0bc6\u0bbeடுங்கள்.", "வீட்டுக்கு ப\u0bc7\u0bbeங்கள்.", "நாளை பெளர்ணமி.", "இது ர\u0bc6\u0bbeம்ப நல்லது."], ["மருந்து கொடுங்கள்.", "வீட்டுக்கு போங்கள்."])
check("bn-IN", "letters typed in two parts", "Bengali vowels and the letter ৎ typed in two parts are said like the usual letter", "কোন, হঠাৎ said the same.", "The vowel is cut or the letter is lost.", ["ওষুধ খ\u09c7\u09beলা রাখবেন না।", "হঠাত্\u200d ব্যথা হলে আসুন।", "অাজ ওষুধ খান।", "সৌরভ ভাত্\u200d খেয়েছে।"], ["ওষুধ খোলা রাখবেন না।", "হঠাৎ ব্যথা হলে আসুন।"])
check("en-IN", "insulin units", "U and IU after a dose are said as units", "Ten units, six units, sixty K units.", "The U is lost, said as you, or joined to the number as a zero.", ["Give 10U insulin now.", "Give 6 U insulin now.", "Take 60K IU weekly.", "Mixtard 30/70 at night.", "Inject 40 IU/ml now."], ["Give ten units of insulin now."], "critical")
check("en-IN", "one rupee", "Re. 1 is one rupee and 5 Nos is five numbers", "One rupee, five numbers, not applicable, with effect from.", "Re is said as regarding or loose letters.", ["Pay Re. 1 only today.", "Order: 5 Nos of soap.", "Father's name: N/A.", "New rate w.e.f. 1 January.", "Fee: Re 1/- only."], ["Pay one rupee only today."], "medium")
check("en-IN", "24/7 and date words", "24/7, 26/11 and 9/11 are said as people say them", "Twenty four seven, twenty six eleven, nine eleven.", "They are said as a fraction or a wrong date.", ["Care is open 24/7 for you.", "He saw the 26/11 attack.", "Call us 24/7, 365 days."], (), "medium")
check("en-IN", "numbered list with doses", "The number of a list line does not join the dose", "One: five milligrams. Two: ten milligrams.", "1. 5 mg is said as one point five milligrams.", ["1. 5 mg of Amlodipine\n2. 10 mg of Atorvastatin", "Your medicines:\n1) 5 mg Amlodipine\n2) 10 mg Atorvastatin", "2. 5 tablets at night\n3. 5 drops daily"], ["First, five milligrams. Second, ten milligrams."], "critical")
check("en-IN", "code letters", "Bank codes and OTPs with zeros at the start keep each letter and digit", "Every digit is said, also the zeros at the start.", "A zero at the start is lost.", ["Your OTP is 004512.", "Your OTP is 0071.", "IFSC is SBIN0001234.", "Your PIN is 0000.", "Code: O0O0."], (), "critical")
check("en-IN", "currency codes", "INR and USD are said as rupees and dollars", "Five hundred rupees; one hundred dollars; five million dollars.", "The code is garbled, or $5M loses the million.", ["Pay INR 500 today.", "Send USD 100 now.", "It costs $5M to build.", "It costs INR1500 now.", "The fund has $2bn now.", "Pay US$5 now."], ["Pay five hundred rupees today."], "high")
check("en-IN", "min and max", "min and max before a number are said as minimum and maximum", "Minimum ten, maximum two.", "min is said as minutes.", ["Order min 10 boxes.", "Take max 2 tablets a day.", "Min. 5 people are needed.", "Max. dose: 4 g a day.", "Temp 101 F since morning.", "Fever of 102F now."], ["Order at least ten boxes."])



def split(checks):
    """At most six clips in one check. The control stays in the first part."""
    out = []
    for c in checks:
        for i in range(0, len(c["steps"]), 6):
            part = c["steps"][i:i + 6]; names = {s["as"] for s in part}
            out.append({**c, "id": f"Q-{len(out) + 1}", "title": c["title"] + (f" (part {i // 6 + 1})" if i else ""), "steps": part, "must": [m for m in c["must"] if m["step"] in names]})
    return out


def finish(name, checks):
    checks = split(checks)
    for c in checks:
        if why := problems(c, 500, False, True): print("NOT VALID", c["id"], c["title"], why)
        for s in c["steps"]:
            if s["text"] in OLD and s["as"][0] != "c" and not s.get("settings"): print("REPEAT", s["text"], OLD[s["text"]])
    (Path(__file__).parent / name).write_text(json.dumps(checks, ensure_ascii=False, indent=1), encoding="utf8")
    print(name, len(checks), "checks,", sum(len(c["steps"]) for c in checks), "clips,", sum(len(s["text"]) for c in checks for s in c["steps"]), "characters")


from offscript.spec import problems
if __name__ == "__main__":
    finish("fresh_15.json", OUT)
