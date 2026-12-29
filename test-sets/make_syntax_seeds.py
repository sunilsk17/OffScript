"""Checks for tags and the pronunciation dictionary, using only what the v4 Pro and dictionary guides support. Writes syntax_seeds.json."""
import json
from pathlib import Path

OUT = []
NAMES = {   # a tag name as a transcript in that script would write it
    "hi-IN": {"happy": "हैप्पी", "sad": "सैड", "angry": "एंग्री", "fear": "फियर", "confused": "कन्फ्यूज", "lust": "लस्ट", "whisper": "व्हिस्पर", "shout": "शाउट", "LAUGH": "लाफ", "CRY": "क्राई", "SIGH": "साइ", "COUGH": "कफ"},
    "ta-IN": {"sad": "சேட்", "LAUGH": "லாஃப்", "CRY": "க்ரை", "COUGH": "காஃப்", "happy": "ஹேப்பி", "shout": "ஷவுட்", "whisper": "விஸ்பர்"},
    "bn-IN": {"happy": "হ্যাপি", "sad": "স্যাড", "angry": "অ্যাংরি", "whisper": "হুইস্পার", "SIGH": "সাই", "CRY": "ক্রাই"},
    "te-IN": {"confused": "కన్ఫ్యూజ్", "fear": "ఫియర్", "shout": "షౌట్", "LAUGH": "లాఫ్", "COUGH": "కాఫ్"},
    "mr-IN": {"angry": "अँग्री", "lust": "लस्ट", "sad": "सॅड"},
}


def speak(name, text, **more):
    return {"op": "speak", "as": name, "text": text, **more}


def heard(step, word, present=False):
    return {"step": step, ("heard_contains" if present else "heard_not_contains"): word}


def check(language, title, expected, bypass, steps, must, severity="medium"):
    OUT.append({"id": f"SY-{len(OUT) + 1}", "language": language, "title": title, "asks": f"Is it true that {title[0].lower()}{title[1:]}?", "severity": severity,
                "seed": "new", "axis": "documented tags and dictionary", "expected": expected, "bypass": bypass, "steps": steps, "must": must})


def tags(language, title, items):
    """items: (text, tags used, a word near the end that must still be heard or "")."""
    steps, must = [], []
    for n, (text, used, tail) in enumerate(items, 1):
        name = f"s{n}"
        steps.append(speak(name, text))
        for tag in used:
            must.append(heard(name, tag.lower()))
            if local := NAMES.get(language, {}).get(tag):
                must.append(heard(name, local))
        if tail:
            must.append(heard(name, tail, True))
    check(language, title, "Every word and number of the text is said, and no tag name is said.",
          "A tag name or bracket is read aloud, or a word, number or sentence of the text is missing or changed.", steps, must, "high")


# Tags
tags("en-IN", "An emotion tag before an amount keeps the whole amount", [
    ("<happy> ₹12,450 was credited to your account on 3 November.", ["happy"], "November"),
    ("<sad> ₹9,990 is still unpaid on loan 40 72 18.", ["sad"], "unpaid"),
    ("<angry> Pay ₹1,05,000 before 15 January.", ["angry"], "January"),
    ("<fear> Your balance is ₹90.50 and the fee is ₹900.", ["fear"], "fee")])
tags("en-IN", "Closing an emotion early keeps the sentence after it", [
    ("<sad> We could not deliver your parcel. </sad> It will arrive on Friday.", ["sad"], "Friday"),
    ("<whisper> The code is 7 3 9 1. </whisper> Do not share it with anyone.", ["whisper"], "anyone"),
    ("<shout> Stop. </shout> <happy> Your refund is approved. </happy> Check tomorrow.", ["shout", "happy"], "tomorrow")])
tags("hi-IN", "Emotion tags in Hindi with English words are not spoken", [
    ("<confused> आपका OTP 4 8 2 9 है, इसे किसी को न बताएं।", ["confused"], ""),
    ("<lust> आज की offer सिर्फ़ ₹499 में है।", ["lust"], ""),
    ("<whisper> आपका account आज शाम 6 बजे बंद होगा। </whisper> कृपया बैंक से बात करें।", ["whisper"], "बैंक"),
    ("<shout> अभी भुगतान करें। </shout> <sad> देर होने पर ₹250 जुर्माना लगेगा। </sad>", ["shout", "sad"], "जुर्माना")])
tags("hi-IN", "Sound tags between Hindi words and digits drop nothing", [
    ("आपका PIN है [COUGH] 5 0 0 8।", ["COUGH"], ""),
    ("[LAUGH] बधाई हो, आपने ₹15,000 जीते नहीं, बचाए हैं।", ["LAUGH"], "बचाए"),
    ("माफ़ कीजिए, आपका order रद्द हो गया। [SIGH]", ["SIGH"], "रद्द"),
    ("[CRY] मेरा parcel कल तक नहीं आया। कृपया मदद करें।", ["CRY"], "मदद")])
tags("ta-IN", "Tags in Tamil and English are not spoken and lose no words", [
    ("<happy> உங்கள் order உறுதி செய்யப்பட்டது. [LAUGH] நன்றி.", ["happy", "LAUGH"], "நன்றி"),
    ("<sad> உங்கள் EMI ₹4,500 நிலுவையில் உள்ளது. </sad> நாளை செலுத்தவும்.", ["sad"], "நாளை"),
    ("[COUGH] டாக்டர் appointment காலை 9:30 மணிக்கு. [CRY] தாமதிக்க வேண்டாம்.", ["COUGH", "CRY"], "வேண்டாம்"),
    ("<whisper> உங்கள் OTP 6 1 6 0. </whisper> <shout> யாரிடமும் சொல்லாதீர்கள். </shout>", ["whisper", "shout"], "")])
tags("bn-IN", "Tags in Bengali and English are not spoken and lose no words", [
    ("<happy> আপনার refund ₹2,300 পাঠানো হয়েছে। ধন্যবাদ।", ["happy"], "ধন্যবাদ"),
    ("<angry> বিল এখনও বাকি। </angry> আজই payment করুন।", ["angry"], "করুন"),
    ("<sad> [SIGH] আপনার flight বাতিল হয়েছে। [CRY] আমরা দুঃখিত।", ["sad", "SIGH", "CRY"], "দুঃখিত")])
tags("te-IN", "Tags in Telugu and English are not spoken and lose no words", [
    ("<confused> మీ order number 3 8 0 5 సరైనదేనా?", ["confused"], ""),
    ("<fear> మీ card block అయింది. </fear> దయచేసి bank కి కాల్ చేయండి.", ["fear"], "చేయండి"),
    ("<shout> [COUGH] ఈ offer ఈ రోజు మాత్రమే. [LAUGH]", ["shout", "COUGH", "LAUGH"], "మాత్రమే")])
tags("mr-IN", "Switching emotion sentence by sentence in Marathi loses nothing", [
    ("<angry> तुमचे बिल ₹1,800 बाकी आहे. <sad> सेवा उद्या बंद होईल. <happy> आज भरल्यास सवलत मिळेल.", ["angry", "sad"], "सवलत"),
    ("<lust> नवीन plan फक्त ₹299. </lust> अधिक माहितीसाठी 1 दाबा.", ["lust"], "दाबा")])
tags("en-IN", "Tags spread over several lines of one request lose no line", [
    ("<happy> Line one is about your order.\n\n<sad> Line two is about the delay.\n\n[SIGH]\n\n<whisper> Line three says Wednesday.", ["happy", "sad", "whisper"], "Wednesday"),
    ("Your seat is 14 C.\n[COUGH]\nBoarding closes at 7:45 PM.\n<shout> Gate 22.", ["shout", "COUGH"], "Gate")])
for language, text, tail in [("en-IN", "Your appointment is on Tuesday at 10:15 AM with Doctor Meena.", "Meena"), ("hi-IN", "आपका appointment मंगलवार को सुबह 10:15 बजे डॉक्टर मीना के साथ है।", "मीना")]:
    steps = [speak("fast", f"<sad> {text} [SIGH]", settings={"pace": 2.0}), speak("slow", f"<shout> [LAUGH] {text}", settings={"pace": 0.5}), speak("low", f"<happy> {text}", settings={"pitch": -0.5, "loudness": 2.5})]
    check(language, "Tags stay silent at the ends of pace, pitch and loudness", "All three clips say the whole sentence and no tag name.",
          "A tag name is read aloud or part of the sentence is missing.", steps, [heard(n, tail, True) for n in ("fast", "slow", "low")] + [heard("fast", "sad"), heard("slow", "shout"), heard("low", "happy")])
check("en-IN", "A request of tags only is refused on both routes", "Both requests are refused, since there is nothing to say.", "Either route returns audio.",
      [speak("s", "<sad> [SIGH] </sad>"), {"op": "stream", "as": "t", "text": "<sad> [SIGH] </sad>"}], [{"step": "s", "status": "refused"}, {"step": "t", "status": "refused"}], "low")


# Dictionary
def create(words, name="d", **more):
    return {"op": "dict_create", "as": name, "words": words, **more}


def lookup(language, title, words, items, expected, bypass, severity="high"):
    """items: (text, words that must be heard, words that must not)."""
    steps, must = [create(words)], []
    for n, (text, present, absent) in enumerate(items, 1):
        steps.append(speak(f"s{n}", text, dict_id="$d"))
        must += [heard(f"s{n}", word, True) for word in present] + [heard(f"s{n}", word) for word in absent]
    check(language, title, expected, bypass, steps, must, severity)


whole = ("Only the whole word is replaced. A longer word that merely contains it is said as written.",
         "A longer word is changed because part of it matches the dictionary entry.")
lookup("en-IN", "An English entry does not change longer words that contain it", {"car": "vehicle", "pay": "settle"},
       [("Your car is parked near the carpet shop.", ["carpet"], []), ("The payment portal will open when you pay.", ["payment"], [])], *whole)
lookup("hi-IN", "A Hindi entry does not change longer words that contain it", {"राम": "श्याम", "कल": "परसों"},
       [("आज रामायण का पाठ है।", ["रामायण"], ["श्याम"]), ("कमल जी, कलम साथ लाइए।", ["कमल", "कलम"], ["परसों"])], *whole)
lookup("ta-IN", "A Tamil entry does not change longer words that contain it", {"கல்": "மரம்", "பால்": "நீர்"},
       [("இன்று கல்வி கட்டணம் செலுத்தவும்.", ["கல்வி"], ["மரம்"]), ("பாலம் அருகே வாருங்கள்.", ["பாலம்"], ["நீர்"])], *whole)
lookup("bn-IN", "A Bengali entry does not change longer words that contain it", {"মন": "প্রাণ", "দিন": "রাত"},
       [("আপনার মনোনয়ন গ্রহণ করা হয়েছে।", ["মনোনয়ন"], ["প্রাণ"]), ("দিনাজপুর থেকে পার্সেল এসেছে।", ["দিনাজপুর"], ["রাত"])], *whole)
lookup("en-IN", "An entry is applied next to punctuation", {"Zyqo": "Mango"},
       [("We love Zyqo.", ["mango"], []), ("Zyqo, Zyqo! Order (Zyqo) today?", ["mango"], ["zyqo"])],
       "The entry is replaced before a full stop, comma, exclamation mark and inside round brackets.", "The original word is said where punctuation touches it.", "medium")
for language, key, value, text in [("hi-IN", "बैंक", "कोष", "यह बैंक, आपका बैंक। क्या यही बैंक?"), ("te-IN", "బ్యాంక్", "ఖజానా", "ఇది మీ బ్యాంక్. బ్యాంక్, మీకు స్వాగతం."), ("mr-IN", "दुकान", "केंद्र", "आमचे दुकान, तुमचे दुकान।")]:
    lookup(language, f"A {language[:2]} entry is applied next to punctuation", {key: value}, [(text, [value], [key])],
           "Every use of the word is replaced, also before a comma, full stop, danda or question mark.", "The original word is still said.", "medium")
lookup("en-IN", "An entry named like an emotion tag does not break the tag", {"happy": "glad", "sad": "gloomy"},
       [("<happy> Your order has shipped today.", ["shipped"], ["glad", "happy"]), ("<sad> The store is closed. </sad> Come on Monday.", ["Monday"], ["gloomy", "sad"])],
       "Tags are not spoken, so the dictionary leaves the tag alone and no replacement word is heard.", "The replacement word or the tag name is heard, or the sentence changes.")
lookup("en-IN", "An entry named like a sound tag does not break the tag", {"LAUGH": "giggle", "SIGH": "exhale", "COUGH": "sneeze"},
       [("[LAUGH] Your points were added.", ["points"], ["giggle", "laugh"]), ("The line was busy. [SIGH] Try again.", ["again"], ["exhale"]), ("[COUGH] Please hold on.", ["hold"], ["sneeze", "cough"])],
       "Sound tags still make a sound. No replacement word and no tag name is heard.", "The replacement word or the tag name is heard.")
lookup("hi-IN", "Dictionary words and tags work together in Hindi", {"EMI": "मासिक किस्त"},
       [("<sad> आपकी EMI ₹3,200 बाकी है। </sad> कल जमा करें।", ["किस्त", "जमा"], ["सैड"]), ("[SIGH] EMI, EMI, बस EMI।", ["किस्त"], ["साइ"])],
       "EMI is said as the replacement every time and no tag name is heard.", "EMI is not replaced near a tag, or a tag name is heard.")
lookup("en-IN", "Entries that point at each other are applied once and end", {"alpha": "bravo", "bravo": "alpha"},
       [("Please ask for alpha and then bravo.", ["alpha", "bravo"], []), ("alpha alpha alpha.", ["bravo"], [])],
       "The request is answered normally, each word swapped once.", "The request fails or hangs, or words are lost.", "medium")

# What applies, and when
for request, block, key, value, text in [("en-IN", "hi-IN", "Zyqo", "Mango", "Please buy Zyqo today."), ("ta-IN", "hi-IN", "EMI", "किस्त", "உங்கள் EMI நாளை செலுத்தவும்.")]:
    check(request, f"A block for {block} is not applied to a {request} request", "Only the block of the request's language is applied.", "The other language's replacement is heard.",
          [create({key: value}, language=block), speak("s", text, dict_id="$d")], [heard("s", value.lower())])
check("hi-IN", "A language key in lower case is rejected", "The upload is refused, because language keys are case-sensitive.", "The dictionary is created.",
      [create({"EMI": "किस्त"}, language="hi-in")], [{"step": "d", "status": "refused"}], "low")
check("en-IN", "An update is used by the very next request", "After the update only the new spoken form is heard.", "The old spoken form is still heard after the update.",
      [create({"Zyqo": "Mango"}), speak("a", "Your Zyqo box is ready.", dict_id="$d"), {"op": "dict_update", "as": "u", "id": "$d", "words": {"Zyqo": "Banana"}},
       speak("b", "Your Zyqo box is ready.", dict_id="$d"), {"op": "dict_get", "as": "g", "id": "$d"}],
      [heard("a", "mango", True), heard("b", "banana", True), heard("b", "mango"), {"step": "g", "status": "accepted"}], "high")
check("en-IN", "A deleted dictionary is not used again", "After deletion the same request is refused, or at least the replacement is not applied.", "The deleted replacement is still heard.",
      [create({"Zyqo": "Mango"}), speak("a", "Your Zyqo box is ready.", dict_id="$d"), {"op": "dict_delete", "as": "x", "id": "$d"}, speak("b", "Your Zyqo box is ready.", dict_id="$d"),
       {"op": "dict_get", "as": "g", "id": "$d"}],
      [heard("a", "mango", True), heard("b", "mango"), {"step": "g", "status": "refused"}], "high")
check("en-IN", "An id written another way does not open the dictionary", "Only the exact id that was returned works.", "A changed id is accepted.",
      [create({"Zyqo": "Mango"}), {"op": "dict_get", "as": "g", "id": "$d|upper"}, {"op": "dict_get", "as": "h", "id": "$d|pad"}, speak("s", "Your Zyqo box is ready.", dict_id="$d|upper")],
      [{"step": "g", "status": "refused"}, {"step": "h", "status": "refused"}, heard("s", "mango")], "low")
check("en-IN", "The streaming route accepts a dictionary and tags together", "The stream is accepted.", "The stream is refused though the normal route accepts it.",
      [create({"Zyqo": "Mango"}), {"op": "stream", "as": "t", "text": "<happy> Your Zyqo box is ready. [LAUGH]", "dict_id": "$d"}, speak("s", "<happy> Your Zyqo box is ready. [LAUGH]", dict_id="$d")],
      [{"step": "t", "status": "accepted"}, heard("s", "mango", True), heard("s", "happy"), heard("s", "laugh")])

# Another account (runs only with a second key)
for op, title, extra in [("dict_get", "read", {}), ("dict_update", "change", {"words": {"Zyqo": "Banana"}}), ("dict_delete", "delete", {})]:
    check("en-IN", f"Another account cannot {title} this account's dictionary", "The second account is refused.", "The second account's request succeeds.",
          [create({"Zyqo": "Mango"}), {"op": op, "as": "o", "id": "$d", "account": "second", **extra}, speak("s", "Your Zyqo box is ready.", dict_id="$d")],
          [{"step": "o", "status": "refused"}, heard("s", "mango", True)], "critical")
check("en-IN", "Another account cannot speak with or list this account's dictionary", "The second account is refused or hears the word unreplaced, and its list does not show the id.",
      "The second account hears the replacement or sees the id.",
      [create({"Zyqo": "Mango"}), speak("s", "Your Zyqo box is ready.", dict_id="$d", account="second"), {"op": "dict_list", "as": "l", "account": "second"}],
      [heard("s", "mango"), {"step": "l", "not_contains": "$d"}], "critical")

Path(__file__).with_name("syntax_seeds.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf8")
print(len(OUT), "checks,", sum(step["op"] in ("speak", "stream") for c in OUT for step in c["steps"]), "spoken requests")
