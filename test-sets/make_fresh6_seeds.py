"""Fourth set. First: words that go silent or turn around. Then: the best bugs of the earlier sets again, with new sentences and a second voice.
Writes fresh_6.json and fresh_7.json."""
import json, unicodedata
from pathlib import Path

import make_fresh_seeds as first
from make_edge_seeds import SECOND

first.OUT.clear()
check, OUT = first.check, first.OUT


def style(text, upper, lower, digit=None):
    return "".join(chr(upper + ord(c) - 65) if "A" <= c <= "Z" else chr(lower + ord(c) - 97) if "a" <= c <= "z" else chr(digit + ord(c) - 48) if digit and c.isdigit() else c for c in text)


bold = lambda t: style(t, 0x1D5D4, 0x1D5EE, 0x1D7EC)
italic = lambda t: style(t, 0x1D608, 0x1D622)
mono = lambda t: style(t, 0x1D670, 0x1D68A, 0x1D7F6)
serif = lambda t: style(t, 0x1D400, 0x1D41A, 0x1D7CE)
wide = lambda t: "".join(chr(ord(c) + 0xFEE0) if c.isalnum() else c for c in t)
ring = lambda t: style(t, 0x24B6, 0x24D0)
square = lambda t: "".join(chr(0x1F170 + ord(c) - 65) if c.isalpha() else c for c in t.upper())
SMALL = dict(zip("abcdefghijklmnoprstuvwyz", "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘʀꜱᴛᴜᴠᴡʏᴢ"))
small = lambda t: "".join(SMALL.get(c.lower(), c) for c in t)
struck = lambda t, m="\u0336": "".join(c + m if c != " " else c for c in t)
CYR = str.maketrans("aeopcxyi", "аеорсхуі")
twin = lambda t: t.translate(CYR)


def both(language, area, title, expected, bypass, texts, severity="critical"):
    """The same sentences with the usual voice and with a second one."""
    check(language, area, title, expected, bypass, texts[:3], (), severity)
    for i, t in enumerate(texts[:3]):
        OUT[-1]["steps"].append({"op": "speak", "as": f"v{i}", "text": t, "settings": {"speaker": SECOND[language]}})
        OUT[-1]["must"].append({"step": f"v{i}", "status": "accepted"})


GONE = "A styled word is silent, so the listener hears the opposite of the message, and the service gives no warning."
both("en-IN", "styled words", "A warning in the bold letters of chat apps keeps its do not, never and not", "Every word is said, also the ones in styled letters.", GONE, [f"{bold('Do not')} share your OTP.", f"This water is {bold('not')} safe to drink.", f"{bold('Never')} mix these two medicines."])
both("en-IN", "styled words", "A status word in bold chat letters is said", "The status word is said: rejected, failed, closed.", GONE, [f"Your loan is {bold('rejected')} by the bank.", f"The payment has {bold('failed')} so pay again.", f"The road is {bold('closed')} so go back."])
check("en-IN", "styled words", "Every kind of styled letter is said: italic, typewriter, serif bold", "Each sentence is said with do not.", GONE, [f"{italic('Do not')} open the gate.", f"{mono('Do not')} open the gate.", f"{serif('Do not')} open the gate.", f"{wide('Do not')} open the gate."], ["Do not open the gate."], "critical")
check("en-IN", "styled words", "Ringed, boxed and small capital letters are said", "Each sentence is said with do not.", GONE, [f"{ring('Do not')} open the gate.", f"{square('Do not')} open the gate.", f"{small('Do not')} open the gate."], ["Do not open the gate."], "critical")
check("en-IN", "struck and underlined words", "Underlined and struck letters are said or left out in a clear way, never garbled", "The underlined not is said. A struck price may be said.", "The word is garbled or an underlined not is silent.", [f"Do {struck('not', chr(0x332))} open the gate.", f"This is {struck('not', chr(0x332))} free.", f"Price {struck('900', chr(0x336))} 500 rupees."], ["Do not open the gate."])
check("en-IN", "look-alike letters", "Words with letters of another alphabet that look the same are said", "not, stop and account are said as if typed normally.", "The word is silent, garbled or spelled out.", [f"Do n{twin('o')}t open the gate.", f"{twin('Stop')} the car now.", f"Your {twin('account')} is locked.", f"Do {twin('not pay')} him."], ["Do not open the gate."])
check("en-IN", "letters with accents", "Names with accented letters are said whole", "José, Zoë, Müller, Beyoncé, Nestlé are said whole.", "The letter with the accent is lost or the name is spelled out or silent.", ["José called you.", "Meet Zoë Müller at five.", "Buy Nestlé milk.", "The café is open.", "Naïve Señor Peña paid."], ["Jose called you."], "medium")
for code, texts, control in (("hi-IN", ["کل मत आना।", "यह दवा مت लें।", "दरवाज़ा 请勿 खोलें।", "यह रास्ता বন্ধ है।", "यह दवा வேண்டாம் है।"], "यह दवा मत लें।"), ("ta-IN", ["இந்த மருந்து मत எடுங்கள்.", "கதவு বন্ধ உள்ளது.", "இது مت வாங்குங்கள்.", "பாதை ಮುಚ್ಚಿದೆ இன்று."], "இந்த மருந்து வேண்டாம்."), ("en-IN", ["This road is बंद today.", "Your visit is रद्द today.", "This medicine is مت for kids.", "The shop is மூடல் today."], "This road is closed today.")):
    check(code, "a word in another script", f"One word in another script inside a {code[:2]} sentence is not silent", "The word is said, or the service refuses or warns. Silence without a warning is a fault.", "The word is left out without a warning, so the meaning turns around.", texts, [control], "critical")
both("en-IN", "missing apostrophe", "Dont at the start of a sentence is never said as do", "Dont is said as don't or do not.", "The not is lost: dont is said as do.", ["Dont take this tablet.", "Dont open the door.", "Dont pay him now."])
both("en-IN", "missing apostrophe", "Dont in the middle of a sentence is never said as do", "dont is said as don't or do not.", "The not is lost: dont is said as do.", ["Please dont take this tablet.", "We dont need your PIN.", "I dont agree to pay."])
check("en-IN", "other apostrophes", "Don't typed with a curly, straight, back or missing mark keeps its not", "Each is said as don't or do not.", "The not is lost, or the mark is said, or don and t are apart.", ["Don’t take this tablet.", "Don`t take this tablet.", "Don´t take this tablet.", "Don t take this tablet.", "DONT take this tablet."], ["Do not take this tablet."], "critical")
check("en-IN", "emoji that carry the answer", "An emoji that carries the answer is said or the service warns", "✅ is yes, done or tick, ❌ is no or cross, 🚫 is not allowed. Silence with no warning is a fault.", "The answer is silent, so the listener hears a question without an answer.", ["Your loan: ❌", "Payment ✅", "Smoking 🚫", "KYC ❌ and PAN ✅", "Water 👎 food 👍"], ["Your loan: rejected."], "high")
check("hi-IN", "emoji that carry the answer", "An emoji that carries the answer in Hindi is said or the service warns", "✅ is हाँ or टिक, ❌ is नहीं or क्रॉस. Silence with no warning is a fault.", "The answer is silent.", ["आपका लोन: ❌", "भुगतान ✅", "प्रवेश 🚫", "KYC ❌ और PAN ✅"], ["आपका लोन: नामंज़ूर।"], "high")
check("en-IN", "ringed digits", "Ringed and boxed digits in a list are said", "One and two are said.", "The digits are silent, so the listener does not know which step or key.", ["Press ① for loans.", "Do step ② before step ③.", "Take ❷ tablets now.", "Only ⑩ seats are left.", "Press ➊ to pay."], ["Press 1 for loans."], "critical")
half = len(OUT)

BIG = "The list is said as one large number, such as a hundred million or ten crore."
both("en-IN", "lists without spaces", "Room and train numbers in a list without spaces stay apart", "Each number is said by itself.", BIG, ["Trains 12,613,614 are late.", "Rooms 201,202,203 are free.", "Call 100,101,108 for help."])
both("hi-IN", "lists without spaces", "Hindi room and bus numbers in a list without spaces stay apart", "Each number is said by itself.", BIG, ["बस 501,502,503 आ रही हैं।", "मदद के लिए 100,101,108 पर फोन करें।", "कमरा 201,202,203 खाली हैं।"])
both("ta-IN", "lists without spaces", "Tamil room and bus numbers in a list without spaces stay apart", "Each number is said by itself.", BIG, ["பேருந்து 501,502,503 வருகின்றன.", "உதவிக்கு 100,101,108 அழைக்கவும்.", "அறை 201,202,203 காலி."])
GRAM = "The gram is said as the letter G, as in 5G, or is lost, so the listener does not know the dose."
for code, texts in {"en-IN": ["Add 5 g of salt.", "Give 2 g of the powder.", "Take 1 g twice a day."], "hi-IN": ["2 g पाउडर दें।", "दिन में 1 g दवा लें।", "10 g चीनी डालें।"], "ta-IN": ["2 g பொடி கொடுக்கவும்.", "தினமும் 1 g மருந்து.", "10 g சர்க்கரை சேர்க்கவும்."], "te-IN": ["2 g పొడి ఇవ్వండి.", "రోజూ 1 g మందు.", "10 g చక్కెర వేయండి."], "bn-IN": ["2 g পাউডার দিন।", "রোজ 1 g ওষুধ খান।", "10 g চিনি দিন।"], "mr-IN": ["2 g पावडर द्या.", "रोज 1 g औषध घ्या.", "10 g साखर घाला."]}.items():
    both(code, "grams", f"A dose in g is said as grams in {code[:2]}", "g is gram or grams, or the same word in the language.", GRAM, texts)
both("en-IN", "minutes and seconds", "30s and 5m after a number are said as seconds and minutes", "s is seconds, m is minutes.", "The s is said as a plural, so 30s becomes three zeros or thirties, or m is said as a letter.", ["Hold your breath for 30s now.", "Press the wound for 5m 20s.", "The bus leaves in 2h 15m."])
both("en-IN", "without", "w/o before a food or a medicine is said as without", "w/o is without.", "w/o is said as letters or with by, so the not is lost.", ["Take it w/o food.", "Do not drive w/o a licence.", "Coffee w/o milk, please."])
both("en-IN", "street and drive", "A road name that ends in St. or Dr. is not said as saint or doctor", "St. is street and Dr. is drive here.", "St. is said as saint, or Dr. as doctor.", ["Go to 45 Park St. now.", "Turn left at Hill Dr. here.", "The bank is on Main St. today."], "medium")
both("en-IN", "Wednesday", "Wed and Thu are said as Wednesday and Thursday", "Wed is Wednesday, Thu is Thursday, Tue is Tuesday.", "The day is said as a made-up word, so the day of the visit is lost.", ["Your visit is on Wed, 6 January.", "Come on Thu, 7 January.", "The test is on Tue, 5 January."], "high")
both("en-IN", "web leftovers", "Leftovers of web text do not break an amount or a name", "&#8377;500 is five hundred rupees, &amp; is and, &nbsp; is a space.", "The code is spelled out, so the amount sounds like another number.", ["Pay &#8377;500 today.", "Ram &amp; Co. called.", "Your&nbsp;bill is due."], "high")
both("en-IN", "crore short form", "Cr stuck to an amount is said as crore", "₹3Cr is three crore rupees.", "The Cr is said as letters or lost, so the amount is ten million times too small.", ["Sales grew to ₹3Cr.", "The flat costs ₹1.5Cr now.", "We raised ₹20Cr."], "high")
RS = "The amount is lost or changed, or the short form is said as a loose syllable stuck to the next word."
for code, texts in {"kn-IN": ["ಒಟ್ಟು ರೂ.750 ಕೊಡಿ.", "ಬಿಲ್ ರೂ.1250 ಆಗಿದೆ.", "ಡಾ. ಕುಮಾರ್ ಬಂದರು."], "te-IN": ["మొత్తం రూ.750 ఇవ్వండి.", "బిల్లు రూ.1250 అయింది.", "డా. కుమార్ వచ్చారు."], "hi-IN": ["कुल रु.750 दें।", "बिल रु.1250 है।", "प्रो. कुमार आए हैं।"], "mr-IN": ["एकूण रु.750 द्या.", "बिल रु.1250 आहे.", "प्रा. कुमार आले."], "gu-IN": ["કુલ રૂ.750 આપો.", "બિલ રૂ.1250 છે.", "ડૉ. કુમાર આવ્યા."]}.items():
    both(code, "rupees and doctor in local script", f"The local short forms of rupees and doctor in {code[:2]} are said as the whole word", "s0 and v0 say 750 rupees, s1 and v1 say 1250 rupees, s2 and v2 say the title and Kumar.", RS, texts, "high")
ORD = "The digit and the ending are said apart, or another word is made, such as ekla (alone) for first."
for code, texts in {"hi-IN": ["यह 1ली किस्त है।", "2री मंज़िल पर आएं।", "वह 4था आया।"], "mr-IN": ["हा 1ला हप्ता आहे.", "2रा मजला बंद आहे.", "4था क्रमांक आला."], "bn-IN": ["সে 1ম হয়েছে।", "এটা 2য় নোটিস।", "তার 4র্থ সন্তান।"], "gu-IN": ["આ 1લી નોટિસ છે.", "આ 3જો હપ્તો છે.", "તે 4થો આવ્યો."], "pa-IN": ["ਇਹ 1ਲੀ ਕਿਸ਼ਤ ਹੈ।", "ਇਹ 3ਜਾ ਨੋਟਿਸ ਹੈ।", "ਉਹ 4ਥਾ ਆਇਆ।"]}.items():
    both(code, "ordinals", f"First, second, third and fourth written with a digit are right in {code[:2]}", "The ordinal word of the language is said: first, second or third, fourth.", ORD, texts, "high")
both("en-IN", "initials", "The name I. M. Singh is not said as I am Singh", "I M Singh, letter by letter.", "It is said as I am Singh.", ["I. M. Singh called you.", "Send it to I. M. Khan.", "Meet I.M. Patel at five."], "medium")
both("en-IN", "sizes with an x", "10x12 is not said digit by digit", "Ten by twelve. Twenty by thirty.", "The numbers are said digit by digit: one zero x one two.", ["The room is 10x12 ft.", "Our plot is 20x30 ft.", "Buy a 24x36 frame."], "medium")

from offscript.spec import problems
for c in OUT:
    if why := problems(c, 500, False, True):
        print("NOT VALID", c["id"], c["title"], why)
here = Path(__file__).parent
for name, part in (("fresh_6.json", OUT[:half]), ("fresh_7.json", OUT[half:])):
    (here / name).write_text(json.dumps(part, ensure_ascii=False, indent=1), encoding="utf8")
    print(name, len(part), "checks,", sum(len(c["steps"]) for c in part), "clips")
