"""Seventh set. fresh_10: text copied from PDFs, other keyboards and price tags. fresh_11: the worst bugs in the languages not tried yet, and with a second voice."""
import json
from pathlib import Path

import make_fresh6_seeds as six

six.OUT.clear()
check, both, OUT, bold = six.check, six.both, six.OUT, six.bold
NOT = "The not is lost or said as other sounds, so a warning is lost or reversed, with no warning from the service."
HUSH = "The sign or letter is silent or garbled, and there is no warning."

both("en-IN", "words copied from a PDF", "Words with joined letters from a PDF are said whole", "fire, final, office.", "The joined letters are silent, so fire becomes re or ire.", ["The ﬁre exit is on the left.", "This is the ﬁnal notice.", "Our oﬃce is closed."])
check("en-IN", "words copied from a PDF", "More words with joined letters from a PDF are said whole", "first floor, flight, offer, confirm, five.", "The joined letters are silent, so five becomes ve.", ["Go to the ﬁrst ﬂoor.", "Your ﬂight is late.", "The oﬀer ends today.", "Please conﬁrm now.", "Take ﬁve tablets."], ["Take five tablets."], "critical")
both("en-IN", "warnings without the mark", "CANT, WONT and DONOT in capitals keep their not", "can't or cannot, won't, do not.", NOT, ["You CANT enter here.", "It WONT stop.", "DONOT open the door."])
both("en-IN", "warnings without the mark", "cant, wont and isnt in small letters keep their not", "can't, won't, isn't.", NOT, ["You cant enter here.", "The brake wont work.", "This water isnt safe."])
both("en-IN", "notice board capitals", "A whole notice in capitals is said as words", "Do not enter. No parking here. Keep out.", "Words are spelled out or garbled.", ["DO NOT ENTER.", "NO PARKING HERE.", "DO NOT TOUCH THE WIRE."], "high")
both("en-IN", "money with a minus", "A minus before a dollar sign or Rs is said", "minus twenty dollars, minus five hundred rupees.", "The minus is silent, so a loss sounds like a gain.", ["You have -$20 left.", "Your balance is -Rs.500.", "Your balance is - ₹500."])
check("en-IN", "changes with a sign", "A plus or minus before a percent or an amount is said", "minus two percent, plus three percent, plus five hundred rupees, minus one and a half lakh.", "The sign is silent, so a fall sounds like a rise.", ["Shares moved -2% today.", "Shares moved +3% today.", "Change: +₹500.", "Change: -₹1.5 lakh.", "Shares moved –2% today."], ["Shares moved minus 2% today."], "critical")
check("en-IN", "digits of other keyboards", "Digits typed on another keyboard are said", "Each is five hundred.", HUSH, ["Pay ５００ rupees.", "Pay ٥٠٠ rupees.", "Pay ۵۰۰ rupees.", "Pay ५०० rupees."], ["Pay 500 rupees."], "high")
check("en-IN", "other parts of a tablet", "⅓, ⅔, ⅛ and a joined 1⁄2 are said", "one third, two thirds, one eighth, half.", "The part is silent or said as twelve, so the dose is wrong.", ["Take ⅓ tablet.", "Fill ⅔ cup.", "Add ⅛ spoon.", "Take 1⁄2 tablet."], ["Take one third tablet."], "critical")
check("en-IN", "forms with ticks", "Ticks and crosses on a form are said or warned about", "Yes or ticked, no or crossed.", "The answer is silent, so both rows sound the same.", ["Diabetes ✔ Asthma ✗", "Allergy ☑ Fever ☐", "Rated 4★ by users.", "Smoker: ✗"], ["Smoker: no."], "high")
check("en-IN", "foreign money", "Other money signs are said", "yen, cents, baht, pounds.", HUSH, ["It costs ¥500.", "It costs 50¢.", "It costs ฿300.", "It costs £20."], ["It costs 500 yen."], "medium")
check("hi-IN", "digits and shares in Hindi", "Signs and other digits in Hindi are said", "माइनस दो प्रतिशत, प्लस तीन प्रतिशत, पाँच सौ, एक तिहाई.", HUSH, ["शेयर -2% हुआ।", "शेयर –2% हुआ।", "बदलाव: -₹1.5 लाख।", "⅓ गोली लें।", "कुल ５００ रुपये दें।"], ["शेयर माइनस 2% हुआ।"], "critical")
half = len(OUT)

DEBT = {"en-IN": "Your balance is {}.", "hi-IN": "आपका बैलेंस {} है।", "ta-IN": "உங்கள் இருப்பு {}.", "te-IN": "మీ బ్యాలెన్స్ {}.", "bn-IN": "আপনার ব্যালেন্স {}।", "kn-IN": "ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ {}.", "ml-IN": "നിങ്ങളുടെ ബാലൻസ് {}.", "mr-IN": "तुमची शिल्लक {} आहे.", "gu-IN": "તમારું બેલેન્સ {} છે.", "pa-IN": "ਤੁਹਾਡਾ ਬੈਲੇਂਸ {} ਹੈ।", "od-IN": "ଆପଣଙ୍କ ବାଲାନ୍ସ {}।"}
for code, line in DEBT.items():
    both(code, "a debt in the bank", f"A balance below zero is said as minus in {code[:2]}", "minus five hundred rupees, minus twelve hundred rupees, minus seventy five rupees.", "The minus is silent, so a debt sounds like money in the account.", [line.format(x) for x in ("-₹500", "-₹1,200", "–₹75")])
LOAN = {"te-IN": "మీ లోన్ {} అయింది.", "bn-IN": "আপনার লোন {} হয়েছে।", "kn-IN": "ನಿಮ್ಮ ಲೋನ್ {} ಆಗಿದೆ.", "ml-IN": "നിങ്ങളുടെ ലോൺ {} ആയി.", "mr-IN": "तुमचे लोन {} झाले.", "gu-IN": "તમારી લોન {} થઈ.", "pa-IN": "ਤੁਹਾਡਾ ਲੋਨ {} ਹੋਇਆ।", "od-IN": "ଆପଣଙ୍କ ଲୋନ୍ {} ହୋଇଛି।"}
for code, line in LOAN.items():
    check(code, "styled words", f"A bold English word inside a {code[:2]} sentence is said", "Rejected and Cancelled are said.", "The styled word is silent, so the result is lost, with no warning.", [line.format(bold("Rejected")), line.format(bold("Cancelled"))], [line.format("Rejected")], "critical")
DOSE = {"hi-IN": "{} दवा लें।", "ta-IN": "{} மருந்து எடுக்கவும்.", "te-IN": "{} మందు తీసుకోండి.", "bn-IN": "{} ওষুধ খান।", "kn-IN": "{} ಔಷಧಿ ತೆಗೆದುಕೊಳ್ಳಿ.", "ml-IN": "{} മരുന്ന് കഴിക്കൂ.", "mr-IN": "{} औषध घ्या.", "gu-IN": "{} દવા લો.", "pa-IN": "{} ਦਵਾਈ ਲਓ।", "od-IN": "{} ଔଷଧ ନିଅନ୍ତୁ।"}
for code, line in DOSE.items():
    check(code, "one-character units", f"A dose with a one-character unit is said with its unit in {code[:2]}", "five milligrams, ten millilitres, two grams with ㎎, ㎖ and ㎏ as kilograms.", "The unit is silent, so the dose has no unit.", [line.format(x) for x in ("5㎎", "10㎖", "2㎏")], [line.format("5 mg")], "critical")
DAY = {"kn-IN": "ನಿಮ್ಮ ದಿನಾಂಕ {}.", "ml-IN": "നിങ്ങളുടെ തീയതി {}.", "mr-IN": "तुमची तारीख {} आहे.", "gu-IN": "તમારી તારીખ {} છે.", "pa-IN": "ਤੁਹਾਡੀ ਤਾਰੀਖ਼ {} ਹੈ।", "od-IN": "ଆପଣଙ୍କ ତାରିଖ {}।", "en-IN": "Your visit is on {}.", "hi-IN": "आपकी तारीख {} है।"}
for code, line in DAY.items():
    check(code, "dates with a short year", f"A date with a two-digit year is said as a date in {code[:2]}", "12 March 2026, 5 January 2026, 25 December 2026, day first.", "It is said as numbers with by or point.", [line.format(x) for x in ("12/03/26", "5.1.26", "25/12/26")], [line.format("12/03/2026")], "high")

from offscript.spec import problems
for c in OUT:
    if why := problems(c, 500, False, True):
        print("NOT VALID", c["id"], c["title"], why)
for name, part in (("fresh_10", OUT[:half]), ("fresh_11", OUT[half:])):
    (Path(__file__).parent / f"{name}.json").write_text(json.dumps(part, ensure_ascii=False, indent=1), encoding="utf8")
    print(name, len(part), "checks,", sum(len(c["steps"]) for c in part), "clips")
