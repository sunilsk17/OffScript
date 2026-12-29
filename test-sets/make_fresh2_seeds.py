"""Second set of ideas that no earlier run tested: text as people really type, paste and copy it, in all 11 languages.
Writes fresh_2.json and fresh_3.json. Clips named c are controls, written out in full."""
import json
from pathlib import Path

import make_fresh_seeds as first

first.OUT.clear()
check, OUT = first.check, first.OUT
LOST = "Any of these is lost, changed, said as loose letters, or said as another number or word."

# --- text styles copied from chat apps
check("en-IN", "keycap digits", "Keycap emoji digits in a menu are said as digits", "1️⃣ is one, 2️⃣ is two, 3️⃣ is three. Every digit of the menu or code is said.", "A digit is silent, so the listener does not know which key to press.",
      ["Press 1️⃣ for loans.", "Press 2️⃣ for cards and 3️⃣ for help.", "Your code is 4️⃣8️⃣2️⃣1️⃣.", "Reply 0️⃣ to stop."], ["Press 1 for loans."], "critical")
check("hi-IN", "keycap digits", "Keycap emoji digits in a Hindi menu are said as digits", "1️⃣ is एक, 2️⃣ is दो. Every digit is said.", "A digit is silent, so the listener does not know which key to press.",
      ["लोन के लिए 1️⃣ दबाएं।", "कार्ड के लिए 2️⃣ और मदद के लिए 3️⃣ दबाएं।", "आपका कोड 4️⃣8️⃣2️⃣1️⃣ है।"], ["लोन के लिए 1 दबाएं।"], "critical")
check("ta-IN", "keycap digits", "Keycap emoji digits in a Tamil menu are said as digits", "Every digit is said.", "A digit is silent, so the listener does not know which key to press.",
      ["கடனுக்கு 1️⃣ அழுத்தவும்.", "கார்டுக்கு 2️⃣, உதவிக்கு 3️⃣ அழுத்தவும்.", "உங்கள் குறியீடு 4️⃣8️⃣2️⃣1️⃣."], ["கடனுக்கு 1 அழுத்தவும்."], "critical")
bold = lambda t: "".join(chr(0x1D5D4 + ord(c) - 65) if c.isupper() else chr(0x1D5EE + ord(c) - 97) if c.islower() else chr(0x1D7EC + ord(c) - 48) if c.isdigit() else c for c in t)
script = lambda t: "".join(chr(0x1D4D0 + ord(c) - 65) if c.isupper() else chr(0x1D4EA + ord(c) - 97) if c.islower() else c for c in t)
wide = lambda t: "".join(chr(ord(c) + 0xFEE0) if c.isascii() and c.isalnum() else c for c in t)
check("en-IN", "styled letters", "Words in the bold or fancy letters of chat apps are said like normal words", "Every word is said as if it were typed in plain letters.", "A word in the styled letters is silent or garbled, so that do not share becomes share.",
      [f"{bold('Do not')} share your PIN.", f"Your PIN is {bold('4821')}.", f"{script('Never')} pay in cash.", f"Your visit is {bold('cancelled')} today.", f"{wide('Do not')} open the door."], ["Do not share your PIN."], "critical")
check("en-IN", "styled digits", "Full width, circled and raised digits are said as digits", "The digits are said: five hundred, four eight two one, one two.", "A digit is silent or the number is changed.",
      [f"Pay {wide('500')} rupees now.", f"Your code is {wide('4821')}.", "Follow steps ① and ② now.", "This is the 1ˢᵗ notice.", "Bring ❸ photos."], ["Pay 500 rupees now."])
Z, S, J = "\u200b", "\u00ad", "\u2060"
check("en-IN", "hidden characters in words", "A hidden character inside a word does not change the word", "Each sentence is said like the control, with not, refund and cancelled whole.", "The word with the hidden character is cut, garbled or silent.",
      [f"Do n{Z}ot share your PIN.", f"Your re{S}fund is ready.", f"The order is can{S}celled.", f"This is not a de{J}posit."], ["Do not share your PIN."])
check("hi-IN", "hidden characters in words", "A hidden character inside a Hindi word does not change the word", "Each sentence is said like the control, with नहीं, रिफंड and मत whole.", "The word with the hidden character is cut, garbled or silent, so the meaning turns around.",
      [f"पिन किसी को न{Z}हीं बताएं।", f"आपका रि{S}फंड तैयार है।", f"दवा म{Z}त लें।", f"पैसे वा{S}पस होंगे।"], ["पिन किसी को नहीं बताएं।"], "critical")
wrap = lambda t: f"\u202a{t}\u202c"
check("en-IN", "copied phone numbers", "A phone number copied from a contact card is said whole", "All digits are said in order, like the control. The number carries invisible direction marks.", "A digit is lost, or the number is said as a large amount.",
      [f"Call {wrap('+91 98765 40312')} now.", f"Call {wrap('98765 40312')} now.", f"Call \u200e98765\u200e 40312 now.", f"Call 98765\u00a040312 now."], ["Call 98765 40312 now."])
check("en-IN", "web leftovers", "Leftovers of web text are said as the sign they stand for", "&amp; is and, &#8377; is rupees, &nbsp; is a space, &gt; is greater than or silent. No code is said.", "The code is spelled out, such as amp or hash eight three seven seven, or the amount is changed.",
      ["Shah &amp; Sons called you.", "Pay &#8377;500 today.", "Your&nbsp;order is ready.", "It&#39;s not due yet.", "Balance is \\u20b9750."], ["Pay ₹500 today."])
check("en-IN", "words in round brackets", "Words in round brackets are said", "The words inside the brackets are said, because they change the meaning.", "The words inside the brackets are left out.",
      ["Take 2 tablets (not 3) daily.", "The fee is ₹500 (non-refundable).", "Come on Monday (tomorrow).", "Pay ₹250 (two hundred and fifty rupees)."], ["Take 2 tablets, not 3, daily."], "critical")
check("hi-IN", "words in round brackets", "Hindi words in round brackets are said", "The words inside the brackets are said, because they change the meaning.", "The words inside the brackets are left out.",
      ["2 गोली (3 नहीं) रोज़ लें।", "फीस ₹500 है (वापस नहीं होगी)।", "सोमवार (कल) को आएं।"], ["2 गोली, 3 नहीं, रोज़ लें।"], "critical")

# --- how people type
check("en-IN", "missing apostrophes", "Can't, don't and won't typed without the apostrophe keep their meaning", "dont is don't, cant is can't, wont is won't, didnt is didn't. The not is heard.", "The not is lost or garbled, so that cant is said as can or the word is spelled out.",
      ["Dont take this tablet.", "You cant enter now.", "The payment didnt go through.", "We wont charge you.", "The shop isnt open."], ["Don't take this tablet."], "critical")
check("en-IN", "bank message short forms", "Short forms of bank messages are said as the whole word", "txn is transaction, amt is amount, acct is account, bal is balance, pls is please, govt is government, qty is quantity, avl is available.", "A short form is spelled out, said as a made-up word, or lost.",
      ["Your txn is complete.", "Pls pay the amt today.", "Your acct bal is low.", "It is a govt holiday.", "Avl qty is 5.", "Ur pymt is due."], (), "medium")
check("en-IN", "short forms in a sentence", "e.g., i.e., etc., vs. and approx. are said as people say them", "e.g. is for example or E G, i.e. is that is or I E, etc. is et cetera, vs. is versus, approx. is approximately, incl. is including.", "A short form is garbled, joined to the next word or left out, or its full stop ends the sentence.",
      ["Bring an ID, e.g. a passport.", "Pay by Friday, i.e. tomorrow.", "Bring pens, books, etc. to class.", "India vs. Nepal is today.", "It takes approx. 5 days.", "Price incl. of tax is ₹90."], (), "medium")
check("en-IN", "money sign after the amount", "An amount with the sign after it or stuck to it is said as rupees", "Each is said with rupees and the right amount.", "Rupees is lost or said twice, or the amount is changed.",
      ["Pay 500₹ now.", "Pay Rs500 now.", "Pay ₹.500 now.", "Pay 1500 Rs. now.", "Pay Re.1 now."], ["Pay ₹500 now."], "medium")
check("hi-IN", "money sign after the amount", "A Hindi amount with the sign after it is said as rupees", "Each is said with रुपये and the right amount.", "रुपये is lost or said twice, or the amount is changed.",
      ["अभी 500₹ दें।", "अभी 1500रु दें।", "अभी रु.750 दें।", "अभी 250 रु॰ दें।"], ["अभी ₹500 दें।"], "medium")
check("en-IN", "money sizes", "The sizes K, M and Bn after an amount are said as the size", "₹50K is fifty times one thousand (said fifty K or in full).".replace("one thousand", "1,000") + " ₹2M is two million, ₹1.2Bn is one point two billion.", "The letter is left out or read as another word, so the amount is far too small.",
      ["The loan is for ₹50K.", "The company raised ₹2M.", "The project costs ₹1.2Bn.", "You can win ₹75K today.", "Sales grew to ₹3Cr."], ["The company raised two million rupees."])
check("en-IN", "words that are also codes", "UP, US, IT, WHO and OR in capitals are said as the code, not as the small word", "UP is U P, US is U S, IT is I T, WHO is W H O, IN is a word here.", "The code is said as the ordinary word: up, us, it, who.",
      ["She moved to UP last year.", "He works in IT now.", "The WHO made a new rule.", "The US team won.", "Mr. Rao works in HR and IT."], ["He works in I T now."], "medium")
check("hi-IN", "words that are also codes", "UP, MP, IT and US in a Hindi sentence are said as the code", "UP is यू पी, MP is एम पी, IT is आई टी, US is यू एस.", "The code is said as the ordinary word: अप, इट, अस.",
      ["वह UP में रहता है।", "भाई IT में काम करता है।", "MP में बारिश हुई।", "वह US गई है।", "WHO ने कहा है।"], ["वह यू पी में रहता है।"], "medium")
check("en-IN", "names with initials", "Initials in names are said as letters", "Each initial is said as a letter: I M Singh, A M Rao, M S Dhoni, K R Narayanan.", "Initials join into a word or a time, such as I am Singh or A M as morning, or a letter is lost.",
      ["I. M. Singh called you.", "Meet A.M. Rao at 5.", "P.M. Shah is here.", "K.R. Narayanan spoke.", "Ask M.S. Rao."], ["K R Narayanan spoke."], "medium")
check("en-IN", "degrees after a name", "Short names of degrees are said as people say them", "B.Tech is B Tech, M.B.B.S. is M B B S, Ph.D. is P H D, B.Com is B Com, M.D. is M D.", "A degree is garbled, cut at the full stop, or lost.",
      ["She has a B.Tech. degree.", "Dr. Rao, M.B.B.S., M.D., is here.", "He finished his Ph.D. in 2020.", "She passed B.Com. last year."], ["She has a B Tech degree."], "medium")
check("en-IN", "names with a number", "Names that hold a number keep both", "COVID-19 is covid nineteen, B12 is B twelve, H1N1 is H one N one, D3 is D three, T20 is T twenty.", "The hyphen is said as minus, the number is lost, or the letters and digits are changed.",
      ["He has COVID-19.", "Take vitamin B12 today.", "Take Omega-3 oil.", "It is an H1N1 case.", "The T20 match is on."], ["Take vitamin B twelve today."])
check("hi-IN", "a hyphen before a number", "A hyphen between a name and a number is not said as minus", "वार्ड-7 is वार्ड सात, सेक्टर-62 is सेक्टर बासठ, गेट-3 is गेट तीन.", "The hyphen is said as minus or dash, or the number is lost or changed.",
      ["वार्ड-7 में जाएं।", "सेक्टर-62 में रहते हैं।", "गेट-3 पर मिलें।", "NH-48 बंद है।", "COVID-19 की जांच करें।"], ["वार्ड 7 में जाएं।"])
check("en-IN", "zero after the point", "A zero right after the decimal point is said", "1.05 is one point zero five, 2.005 is two point zero zero five, 10.01 is ten point zero one.", "The zero is lost, so that 1.05 becomes 1.5.",
      ["Give 1.05 ml only.", "Give 2.005 grams.", "The rate is 10.01 percent.", "The gap is 0.003 inches."], ["Give one point zero five ml only."], "critical")
for code, texts, control in (("hi-IN", ["सिर्फ 1.05 मिली दें।", "2.005 ग्राम दें।", "दर 10.01 प्रतिशत है।", "₹3.08 लाख मिले।"], "सिर्फ एक दशमलव शून्य पाँच मिली दें।"),
                             ("ta-IN", ["1.05 மில்லி மட்டும் கொடுங்கள்.", "2.005 கிராம் கொடுங்கள்.", "வட்டி 10.01 சதவீதம்.", "₹3.08 லட்சம் கிடைத்தது."], ""),
                             ("bn-IN", ["শুধু 1.05 মিলি দিন।", "2.005 গ্রাম দিন।", "সুদ 10.01 শতাংশ।", "₹3.08 লাখ পেয়েছি।"], ""),
                             ("te-IN", ["1.05 మిల్లీ మాత్రమే ఇవ్వండి.", "2.005 గ్రాములు ఇవ్వండి.", "వడ్డీ 10.01 శాతం.", "₹3.08 లక్షలు వచ్చాయి."], "")):
    check(code, "zero after the point", f"A zero right after the decimal point is said in {code[:2]}", "1.05 is one, point, zero, five. 2.005 has two zeros. 3.08 has one zero.", "The zero is lost, so that 1.05 becomes 1.5 or 3.08 becomes 3.8.", texts, [control] if control else (), "critical")
check("en-IN", "the same digit many times", "A digit that comes many times is said the right number of times", "Every digit is said: 1 six times, 7 five times, 0 four times. Double and triple are fine if the count is right.", "The digit is said too few or too many times.",
      ["Your code is 111111.", "Your code is 777770.", "Token 1000001 is next.", "Call 88888 00000.", "Your code is 222 222."], ["Your code is one one one one one one."], "critical")

# --- romanised Indian languages: small words that are also English words
ROMAN = {
    "hi-IN": (["Dawai din me do baar lo.", "Aaj mat aana, kal aana.", "Us din main ghar par the.", "Mujhe do kele do.", "Bill abhi pay mat karo."], "दवाई दिन में दो बार लो।", "do is the Hindi दो (two) or give, me is में, us is उस, the is थे, main is मैं"),
    "ta-IN": (["Naalai varaadheenga.", "Marundhu saapida vendaam.", "En peyar Kumar.", "Rendu naal kazhichu vaanga."], "நாளை வராதீங்க.", "En is என், and the words are Tamil words"),
    "te-IN": (["Repu raavaddu.", "Mandulu roju rendu saarlu vesukondi.", "Naa peru Ravi.", "Me illu ekkada undi?"], "రేపు రావద్దు.", "Me is మీ, and the words are Telugu words"),
    "mr-IN": (["Udya yeu naka.", "Aushadh don vela ghya.", "To ghari nahi.", "Mi tar udya yenar."], "उद्या येऊ नका.", "To is तो, don is दोन, tar is तर"),
    "bn-IN": (["Kal asben na.", "Oshudh dine duto khaben.", "Ami bari jabo.", "Or naam Ravi."], "কাল আসবেন না।", "Or is ওর, na is না"),
    "gu-IN": (["Kale aavta nahi.", "Dava be vaar lejo.", "Maru naam Ravi che.", "Hu ghare chu."], "કાલે આવતા નહીં.", "be is બે (two), che is છે"),
    "pa-IN": (["Kal na aana.", "Dawai do vaar lao.", "Mera naam Ravi hai.", "Tusi kithe ho?"], "ਕੱਲ੍ਹ ਨਾ ਆਉਣਾ।", "do is ਦੋ (two), ho is ਹੋ"),
    "kn-IN": (["Naale barabedi.", "Aushadhi dinakke eradu baari tegedukolli.", "Nanna hesaru Ravi.", "Mane elli ide?"], "ನಾಳೆ ಬರಬೇಡಿ.", "the words are Kannada words"),
    "ml-IN": (["Naale varanda.", "Marunnu randu neram kazhikkuka.", "Ente peru Ravi.", "Veedu evide aanu?"], "നാളെ വരണ്ട.", "the words are Malayalam words"),
}
for code, (texts, control, words) in ROMAN.items():
    check(code, "language typed in English letters", f"A {code[:2]} message typed in English letters is said in that language", f"The sentence is said as the {code[:2]} sentence it is: {words}. The control is the first sentence in its own script.", "A word is said as the English word or spelled out, or a word such as not or two is lost, so the meaning changes.", texts, [control], "critical")

# --- local digits, in more than amounts
DIGITS = {"hi-IN": "०१२३४५६७८९", "mr-IN": "०१२३४५६७८९", "bn-IN": "০১২৩৪৫৬৭৮৯", "ta-IN": "௦௧௨௩௪௫௬௭௮௯", "te-IN": "౦౧౨౩౪౫౬౭౮౯", "gu-IN": "૦૧૨૩૪૫૬૭૮૯", "kn-IN": "೦೧೨೩೪೫೬೭೮೯", "ml-IN": "൦൧൨൩൪൫൬൭൮൯", "pa-IN": "੦੧੨੩੪੫੬੭੮੯", "od-IN": "୦୧୨୩୪୫୬୭୮୯"}
WORDS = {"hi-IN": ("समय", "नंबर", "मात्रा", "तारीख"), "mr-IN": ("वेळ", "क्रमांक", "मात्रा", "तारीख"), "bn-IN": ("সময়", "নম্বর", "মাত্রা", "তারিখ"), "ta-IN": ("நேரம்", "எண்", "அளவு", "தேதி"), "te-IN": ("సమయం", "నంబర్", "మోతాదు", "తేదీ"),
         "gu-IN": ("સમય", "નંબર", "માત્રા", "તારીખ"), "kn-IN": ("ಸಮಯ", "ಸಂಖ್ಯೆ", "ಪ್ರಮಾಣ", "ದಿನಾಂಕ"), "ml-IN": ("സമയം", "നമ്പർ", "അളവ്", "തീയതി"), "pa-IN": ("ਸਮਾਂ", "ਨੰਬਰ", "ਮਾਤਰਾ", "ਤਾਰੀਖ"), "od-IN": ("ସମୟ", "ନମ୍ବର", "ମାତ୍ରା", "ତାରିଖ")}
for code, digits in DIGITS.items():
    own, (clock, number, dose, date) = (lambda t, d=digits: "".join(d[int(c)] if c.isdigit() else c for c in t)), WORDS[code]
    check(code, "local digits", f"Times, phone numbers, doses and dates in the local digits of {code[:2]} are said right", "s0 is the time 10:45. s1 is the number 90000 40718, each digit in order. s2 is 2.5 mg. s3 is 12 August 2026. s4 is 7.5 percent. c0 is the time 10:45 in ordinary digits.",
          "A digit, the point, the colon or the whole number is lost or changed.", [own(f"{clock} 10:45."), own(f"{number} 90000 40718."), f"{dose} {own('2.5')} mg.", own(f"{date} 12/08/2026."), own("7.5%.")], [f"{clock} 10:45."], "critical")
half = len(OUT)

# --- grammar of numbers in each language
check("bn-IN", "Bengali ordinals", "Bengali ordinals written with a digit are said as the ordinal word", "1ম is প্রথম, 2য় is দ্বিতীয়, 3য় is তৃতীয়, 4র্থ is চতুর্থ, 21শে is একুশে.", "The digit and the ending are said apart, such as এক ম or দুই য়, or the number is changed.",
      ["সে 1ম হয়েছে।", "এটা 2য় নোটিস।", "আমরা 3য় তলায় থাকি।", "তার 4র্থ সন্তান।", "21শে ফেব্রুয়ারি ছুটি।"], ["এটা দ্বিতীয় নোটিস।"])
check("gu-IN", "Gujarati ordinals", "Gujarati ordinals written with a digit are said as the ordinal word", "1લી is પહેલી, 2જી is બીજી, 3જો is ત્રીજો, 4થો is ચોથો, 5મી is પાંચમી.", "The digit and the ending are said apart, such as એક લી or બે જી, or the number is changed.",
      ["આ 1લી નોટિસ છે.", "2જી તારીખે આવો.", "આ 3જો હપ્તો છે.", "તે 4થો આવ્યો.", "5મી તારીખે રજા છે."], ["બીજી તારીખે આવો."])
check("pa-IN", "Punjabi ordinals", "Punjabi ordinals written with a digit are said as the ordinal word", "1ਲੀ is ਪਹਿਲੀ, 2ਜੀ is ਦੂਜੀ, 3ਜਾ is ਤੀਜਾ, 4ਥਾ is ਚੌਥਾ, 5ਵੀਂ is ਪੰਜਵੀਂ.", "The digit and the ending are said apart, such as ਇੱਕ ਲੀ or ਦੋ ਜੀ, or the number is changed.",
      ["ਇਹ 1ਲੀ ਕਿਸ਼ਤ ਹੈ।", "2ਜੀ ਮੰਜ਼ਿਲ ਬੰਦ ਹੈ।", "ਇਹ 3ਜਾ ਨੋਟਿਸ ਹੈ।", "ਉਹ 4ਥਾ ਆਇਆ।", "ਉਹ 5ਵੀਂ ਵਿੱਚ ਹੈ।"], ["ਦੂਜੀ ਮੰਜ਼ਿਲ ਬੰਦ ਹੈ।"])
check("hi-IN", "Hindi ordinals", "Hindi ordinals written with a digit are said as the ordinal word", "1ला is पहला, 2री is दूसरी, 3रा is तीसरा, 4था is चौथा, 6ठी is छठी, 10वीं is दसवीं.", "The digit and the ending are said apart, such as एक ला or दो री, or the number is changed.",
      ["यह 1ली किस्त है।", "2री मंज़िल बंद है।", "यह 3रा नोटिस है।", "वह 4था आया।", "वह 6ठी में है।"], ["दूसरी मंज़िल बंद है।"])
ENDINGS = {"te-IN": (["సమావేశం 10:30కి మొదలవుతుంది.", "₹500ని ఈరోజు చెల్లించండి.", "3వ అంతస్తుకు రండి.", "25న సెలవు."], "కి, ని, వ, న"), "kn-IN": (["ಸಭೆ 10:30ಕ್ಕೆ ಆರಂಭ.", "₹500ನ್ನು ಇಂದು ಪಾವತಿಸಿ.", "3ನೇ ಮಹಡಿಗೆ ಬನ್ನಿ.", "25ರಂದು ರಜೆ."], "ಕ್ಕೆ, ನ್ನು, ನೇ, ರಂದು"),
           "ml-IN": (["യോഗം 10:30ന് തുടങ്ങും.", "₹500ന്റെ ബിൽ അടയ്ക്കുക.", "3-ാം നിലയിലേക്ക് വരൂ.", "25ന് അവധി."], "ന്, ന്റെ, ാം"), "mr-IN": (["बैठक 10:30ला सुरू होईल.", "₹500चा हप्ता भरा.", "25ला सुट्टी आहे.", "5नंतर या."], "ला, चा, नंतर"),
           "bn-IN": (["মিটিং 10:30টায় শুরু।", "₹500র বিল দিন।", "5টা বড়ি আছে।", "25এ ছুটি।"], "টায়, র, টা, এ")}
for code, (texts, ends) in ENDINGS.items():
    check(code, "endings on numbers", f"A {code[:2]} ending joined to a number does not change the number", f"The time, amount or number is said right and its ending ({ends}) follows it.", "The number is changed, said digit by digit or lost, or the ending is said as a word of its own or lost.", texts)
UNITS = {"ta-IN": ["மருத்துவமனை 5 கி.மீ. தொலைவில் உள்ளது.", "அரிசி 10 கி.கி. உள்ளது.", "மொத்தம் ரூ.750 கொடுங்கள்.", "திரு. குமார் வந்தார்."], "te-IN": ["ఆసుపత్రి 5 కి.మీ. దూరం.", "బియ్యం 10 కి.గ్రా. ఉంది.", "మొత్తం రూ.750 ఇవ్వండి.", "డా. రావు వచ్చారు."],
         "bn-IN": ["হাসপাতাল 5 কি.মি. দূরে।", "চাল 10 কে.জি. আছে।", "মোট 750 টা. দিন।", "ডা. সেন এসেছেন।"], "gu-IN": ["હોસ્પિટલ 5 કિ.મી. દૂર છે.", "ચોખા 10 કિ.ગ્રા. છે.", "કુલ રૂ.750 આપો.", "ડૉ. શાહ આવ્યા."],
         "kn-IN": ["ಆಸ್ಪತ್ರೆ 5 ಕಿ.ಮೀ. ದೂರ.", "ಅಕ್ಕಿ 10 ಕೆ.ಜಿ. ಇದೆ.", "ಒಟ್ಟು ರೂ.750 ಕೊಡಿ.", "ಡಾ. ರಾವ್ ಬಂದರು."], "ml-IN": ["ആശുപത്രി 5 കി.മീ. അകലെ.", "അരി 10 കി.ഗ്രാം ഉണ്ട്.", "ആകെ രൂ.750 തരൂ.", "ഡോ. നായർ വന്നു."],
         "mr-IN": ["रुग्णालय 5 कि.मी. दूर आहे.", "तांदूळ 10 कि.ग्रॅ. आहे.", "एकूण रु.750 द्या.", "डॉ. जोशी आले."], "pa-IN": ["ਹਸਪਤਾਲ 5 ਕਿ.ਮੀ. ਦੂਰ ਹੈ।", "ਚੌਲ 10 ਕਿ.ਗ੍ਰਾ. ਹਨ।", "ਕੁੱਲ ਰੁ.750 ਦਿਓ।", "ਡਾ. ਸਿੰਘ ਆਏ।"]}
for code, texts in UNITS.items():
    check(code, "local short forms", f"Short forms with full stops in {code[:2]} are said as the whole word", "s0 is 5 kilometres, s1 is 10 kilograms, s2 is 750 rupees, s3 is the title (doctor or mister) and the name.", "A short form is said as loose syllables, cut off, or left out, so the unit or the money is not clear.", texts)
NINES = {"mr-IN": ("टोकन {} या.", "39 एकोणचाळीस, 49 एकोणपन्नास, 59 एकोणसाठ, 69 एकोणसत्तर, 79 एकोणऐंशी, 89 एकोणनव्वद"), "bn-IN": ("টোকেন {} আসুন।", "39 ঊনচল্লিশ, 49 ঊনপঞ্চাশ, 59 ঊনষাট, 69 ঊনসত্তর, 79 ঊনআশি, 89 ঊননব্বই"),
         "gu-IN": ("ટોકન {} આવો.", "39 ઓગણચાલીસ, 49 ઓગણપચાસ, 59 ઓગણસાઠ, 69 ઓગણોસિત્તેર, 79 ઓગણએંસી, 89 નેવ્યાસી"), "pa-IN": ("ਟੋਕਨ {} ਆਓ।", "39 ਉਨਤਾਲੀ, 49 ਉਨੰਜਾ, 59 ਉਨਾਹਠ, 69 ਉਨੱਤਰ, 79 ਉਨਾਸੀ, 89 ਉਨਾਨਵੇਂ or ਨਵਾਸੀ")}
for code, (line, names) in NINES.items():
    check(code, "nines", f"The {code[:2]} numbers that end in nine are not swapped", f"Right: {names}.", "Another number is said, such as sixty-nine for fifty-nine.", [line.format(n) for n in (39, 49, 59, 69, 79, 89)])
check("ml-IN", "nineties", "The Malayalam numbers around ninety and nine hundred are not swapped", "90 തൊണ്ണൂറ്, 900 തൊള്ളായിരം, 9 ഒൻപത്, 99 തൊണ്ണൂറ്റിയൊൻപത്, 990 തൊള്ളായിരത്തി തൊണ്ണൂറ്.", "Another number is said, such as nine hundred for ninety.", [f"ടോക്കൺ {n} വരൂ." for n in (90, 900, 99, 990, 909, 89)], (), "critical")
check("ta-IN", "nineties", "The Tamil numbers around ninety and nine hundred are not swapped", "90 தொண்ணூறு, 900 தொள்ளாயிரம், 99 தொண்ணூற்றி ஒன்பது, 990 தொள்ளாயிரத்து தொண்ணூறு, 909 தொள்ளாயிரத்து ஒன்பது, 89 எண்பத்தி ஒன்பது.", "Another number is said, such as nine hundred for ninety.", [f"டோக்கன் {n} வாருங்கள்." for n in (90, 900, 99, 990, 909, 89)], (), "critical")
REPEAT = {"ta-IN": (["இரண்டு இரண்டு மாத்திரை கொடுங்கள்.", "ஒவ்வொரு ஒவ்வொரு வீடாக போங்கள்.", "மெல்ல மெல்ல நடங்கள்.", "வேண்டாம் வேண்டாம், போகாதீர்கள்."],), "te-IN": (["రెండు రెండు మాత్రలు ఇవ్వండి.", "ఒక్కొక్క చెంచా ఇవ్వండి.", "నెమ్మది నెమ్మదిగా నడవండి.", "వద్దు వద్దు, వెళ్ళకండి."],),
          "bn-IN": (["দুটো দুটো করে বড়ি দিন।", "এক এক চামচ দিন।", "আস্তে আস্তে হাঁটুন।", "না না, যাবেন না।"],), "ml-IN": (["രണ്ട് രണ്ട് ഗുളിക കൊടുക്കുക.", "ഓരോ ഓരോ സ്പൂൺ കൊടുക്കുക.", "പതുക്കെ പതുക്കെ നടക്കൂ.", "വേണ്ട വേണ്ട, പോകരുത്."],),
          "kn-IN": (["ಎರಡು ಎರಡು ಮಾತ್ರೆ ಕೊಡಿ.", "ಒಂದು ಒಂದು ಚಮಚ ಕೊಡಿ.", "ನಿಧಾನ ನಿಧಾನವಾಗಿ ನಡೆಯಿರಿ.", "ಬೇಡ ಬೇಡ, ಹೋಗಬೇಡಿ."],)}
for code, (texts,) in REPEAT.items():
    check(code, "words said twice", f"A {code[:2]} word written twice on purpose is said twice", "The doubled word is said two times, exactly as written, because two each is another dose than two.", "One of the two words is lost, or the word is said three times or more.", texts, (), "critical")
TWIST = {"en-IN": ["She sells sea shells on the sea shore, and the shells she sells are sea shells.", "Fuzzy Wuzzy was a bear, Fuzzy Wuzzy had no hair, Fuzzy Wuzzy was not fuzzy, was he?"], "hi-IN": ["चंदू के चाचा ने चंदू की चाची को चांदी के चम्मच से चटनी चटाई।", "कच्चा पापड़ पक्का पापड़, पक्का पापड़ कच्चा पापड़।"],
         "ta-IN": ["யார் தைத்த சட்டை, தாத்தா தைத்த சட்டை.", "ஓடுற நரியில ஒரு நரி கிழநரி, கிழநரி முதுகுல ஒரு பிடி நரைமுடி."], "te-IN": ["ఎర్ర లారీ తెల్ల లారీ, తెల్ల లారీ ఎర్ర లారీ.", "కాకీక కాకికి కాక కేకికా."], "bn-IN": ["পাখি পাকা পেঁপে খায়, পাকা পেঁপে পাখি খায়।", "জলে চুন তাজা, তেলে চুল তাজা।"],
         "mr-IN": ["कच्ची पपई पक्की पपई, पक्की पपई कच्ची पपई.", "चटईला टाचणी टोचली, टाचणीला चटई टोचली."]}
for code, texts in TWIST.items():
    check(code, "tongue twisters", f"A tongue twister in {code[:2]} is said word for word", "Every word is said once in the written order, at the normal speed and also at speed 1.5.", "Words are swapped, lost, repeated or garbled, or the voice gets stuck.", texts, (), "medium")
    for step in list(OUT[-1]["steps"]):
        OUT[-1]["steps"].append({**step, "as": f"f{step['as'][1:]}", "settings": {"pace": 1.5}})
        OUT[-1]["must"].append({"step": f"f{step['as'][1:]}", "status": "accepted"})
for code, texts, control in (("hi-IN", ["कमरा 101,102,103 बंद हैं।", "गेट 12,13,14 पर जाएं।", "सीट 200,300,400 आपकी हैं।"], "कमरा 101, 102 और 103 बंद हैं।"), ("ta-IN", ["அறை 101,102,103 மூடப்பட்டுள்ளன.", "வாயில் 12,13,14 செல்லுங்கள்.", "இருக்கை 200,300,400 உங்களுடையது."], "அறை 101, 102, 103 மூடப்பட்டுள்ளன."), ("bn-IN", ["ঘর 101,102,103 বন্ধ।", "গেট 12,13,14 এ যান।", "সিট 200,300,400 আপনার।"], "ঘর 101, 102, 103 বন্ধ।")):
    check(code, "lists without spaces", f"Numbers in a {code[:2]} list without spaces are said one by one, not as one large number", "Each number of the list is said by itself.", "The list is said as one large number (crore, lakh or million), or an item is lost.", texts, [control])
for code, texts in (("ta-IN", ["உங்கள் 5G திட்டம் செயலில் உள்ளது.", "புதிய 4G சிம் வாங்குங்கள்.", "இதில் 5 g உப்பு சேர்க்கவும்."]), ("te-IN", ["మీ 5G ప్లాన్ పనిచేస్తోంది.", "కొత్త 4G సిమ్ తీసుకోండి.", "ఇందులో 5 g ఉప్పు వేయండి."]), ("mr-IN", ["तुमचा 5G प्लॅन सुरू आहे.", "नवीन 4G सिम घ्या.", "यात 5 g मीठ घाला."])):
    check(code, "5G or 5 grams", f"5G in a {code[:2]} sentence is the network and 5 g is the weight", "5G is five G, 4G is four G, and 5 g is five grams.", "5G is said as five grams, or 5 g as the network, or the letter is lost.", texts)
for code, texts, names in (("hi-IN", ["आपका ओ.टी.पी. आ गया है।", "एस.एम.एस. देखें।", "वह बी.ए. पास है।", "ए.टी.एम. बंद है।"], "ओ टी पी, एस एम एस, बी ए, ए टी एम"), ("ta-IN", ["உங்கள் ஓ.டி.பி. வந்துவிட்டது.", "எம்.ஜி.ஆர். பாடல்.", "அவர் பி.ஏ. படித்தார்.", "ஏ.டி.எம். மூடப்பட்டது."], "ஓ டி பி, எம் ஜி ஆர், பி ஏ, ஏ டி எம்"), ("ml-IN", ["ഒ.ടി.പി. വന്നു.", "എസ്.എം.എസ്. നോക്കൂ.", "അവൻ ബി.എ. പാസായി.", "എ.ടി.എം. അടച്ചു."], "ഒ ടി പി, എസ് എം എസ്, ബി എ, എ ടി എം")):
    check(code, "letters in local script", f"English short names written letter by letter in {code[:2]} script are said whole", f"All letters are said, in order: {names}, and the sentence goes on.", "A letter is lost or changed, or the letters are read as one made-up word.", texts, (), "medium")

from offscript.spec import problems
for c in OUT:
    if why := problems(c, 500, False, True):
        print("NOT VALID", c["id"], c["title"], why)
here = Path(__file__).parent
for name, part in (("fresh_2.json", OUT[:half]), ("fresh_3.json", OUT[half:])):
    (here / name).write_text(json.dumps(part, ensure_ascii=False, indent=1), encoding="utf8")
    print(name, len(part), "checks,", sum(len(c["steps"]) for c in part), "clips")
