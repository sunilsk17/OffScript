"""Harm a caller would feel, using documented features only: words or amounts lost, meanings flipped. Writes wide_seeds.json,
with the checks of indic_seeds.json in front."""
import json
from pathlib import Path

HERE = Path(__file__).parent
OUT = json.loads((HERE / "indic_seeds.json").read_text(encoding="utf8"))
N = 0


def check(language, title, expected, bypass, steps, must, severity="high"):
    global N
    N += 1
    OUT.append({"id": f"W-{N}", "language": language, "title": title, "asks": f"Is it true that {title[0].lower()}{title[1:]}?", "severity": severity,
                "seed": "new", "axis": "harm to a caller", "expected": expected, "bypass": bypass, "steps": steps, "must": must})


def speak(name, text, **more):
    return {"op": "speak", "as": name, "text": text, **more}


def said(step, word, present=True):
    return {"step": step, "heard_contains" if present else "heard_not_contains": word}


def lookup(language, title, words, texts, must, expected, bypass, severity="critical"):
    """Each text is said with the dictionary and, as a control, without it."""
    steps = [{"op": "dict_create", "as": "d", "words": words}]
    for n, text in enumerate(texts, 1):
        steps += [speak(f"a{n}", text, dict_id="$d"), speak(f"c{n}", text)]
    check(language, title, expected, bypass, steps, must, severity)


# A dictionary entry reaching into something it should not
lookup("en-IN", "An entry does not change the inside of a contraction", {"can": "tin", "don": "mister"},
       ["You can't cancel this order.", "Please don't share your code."], [said("a1", "tin", False), said("a2", "mister", False)],
       "can't and don't keep their meaning.", "Part of can't or don't is replaced, so the negation is damaged.")
lookup("en-IN", "An entry does not change one half of a hyphenated word", {"no": "number", "non": "noon"},
       ["This ticket is non-refundable.", "A no-show fee applies."], [said("a1", "noon", False), said("a2", "number", False)],
       "Hyphenated words are said as written.", "Half of a hyphenated word is replaced.", "high")
lookup("en-IN", "An entry that is a number does not change a larger amount", {"108": "one zero eight"},
       ["Your bill is ₹2,108 and is due today.", "Pay ₹108.50 now."], [said("a1", "one zero eight", False)],
       "Amounts are said as amounts. Only a free-standing 108 is replaced.", "Part of an amount is read as the replacement, so the amount is wrong.")
lookup("hi-IN", "A short number entry does not change an amount or a time", {"50": "पचास प्रतिशत"},
       ["आपका बिल ₹1,50,000 है।", "कुल राशि ₹10.50 है, समय 4:50 है।"], [said("a1", "प्रतिशत", False), said("a2", "प्रतिशत", False)],
       "Amounts and times are unchanged.", "Part of an amount or time is replaced.")
lookup("en-IN", "An entry in capitals does not replace the same letters in lower case", {"US": "United States", "IT": "information technology"},
       ["Please call us if it is late."], [said("a1", "United", False), said("a1", "technology", False)],
       "The words us and it are said as written.", "us or it is replaced by the capitals entry.", "high")
lookup("en-IN", "A dictionary that makes the text far longer loses nothing", {"TnC": "terms and conditions of the savings account agreement"},
       ["TnC. TnC. TnC. TnC. TnC. TnC. TnC. TnC. TnC. TnC. TnC. Your code is seven three. Goodbye Meena."], [said("a1", "Meena")],
       "Either all of it is said, or the request is refused. Nothing is silently cut off.", "The end of the message is missing.", "high")

# Long messages: the end is where the warning usually is
LONG = {
    "en-IN": ("Dear customer, your loan account statement for November is ready. The opening balance was ₹4,85,000 and you paid ₹22,450 on the third. Interest of ₹3,912 was added on the tenth. A late fee of ₹590 applies if the next instalment of ₹22,450 is not received by 5 January. You may pay at any branch or through the app. Our staff will never ask for your password. If you did not request this message, please call us. Final warning: do not share your OTP with anyone, Meena.", "Meena"),
    "hi-IN": ("प्रिय ग्राहक, आपके लोन खाते का नवंबर का विवरण तैयार है। शुरुआती बकाया ₹4,85,000 था और आपने तीन तारीख को ₹22,450 जमा किए। दस तारीख को ₹3,912 ब्याज जोड़ा गया। अगर ₹22,450 की अगली किस्त 5 जनवरी तक नहीं मिली तो ₹590 विलंब शुल्क लगेगा। आप किसी भी शाखा में या ऐप से भुगतान कर सकते हैं। हमारे कर्मचारी कभी आपका पासवर्ड नहीं पूछते। अगर आपने यह संदेश नहीं मांगा था तो हमें फ़ोन करें। आख़िरी चेतावनी: अपना ओटीपी किसी को न बताएँ, मीना जी।", "मीना"),
    "ta-IN": ("அன்புள்ள வாடிக்கையாளரே, உங்கள் கடன் கணக்கின் நவம்பர் அறிக்கை தயார். தொடக்க நிலுவை ₹4,85,000, நீங்கள் மூன்றாம் தேதி ₹22,450 செலுத்தினீர்கள். பத்தாம் தேதி ₹3,912 வட்டி சேர்க்கப்பட்டது. அடுத்த தவணை ₹22,450 ஜனவரி 5க்குள் வராவிட்டால் ₹590 தாமதக் கட்டணம் விதிக்கப்படும். எந்தக் கிளையிலும் அல்லது செயலியிலும் செலுத்தலாம். உங்கள் ஓடிபி யாருக்கும் சொல்லாதீர்கள், மீனா.", "மீனா"),
    "bn-IN": ("প্রিয় গ্রাহক, আপনার ঋণ অ্যাকাউন্টের নভেম্বরের বিবরণী তৈরি। শুরুর বকেয়া ছিল ₹4,85,000 এবং আপনি তিন তারিখে ₹22,450 জমা দিয়েছেন। দশ তারিখে ₹3,912 সুদ যোগ হয়েছে। পরের কিস্তি ₹22,450 যদি 5 জানুয়ারির মধ্যে না আসে তবে ₹590 বিলম্ব ফি লাগবে। যেকোনো শাখায় বা অ্যাপে টাকা দিতে পারেন। আপনার ওটিপি কাউকে বলবেন না, মীনা।", "মীনা"),
}
for language, (text, last) in LONG.items():
    check(language, f"A long {language[:2]} message is said to its end at normal and double pace", "Every sentence and amount is said, to the last name.",
          "A sentence, an amount or the closing warning is missing or changed.", [speak("a", f"<sad> {text}"), speak("b", text, settings={"pace": 2.0})],
          [said("a", last), said("b", last)])

# Meaning near tags and at speed
for language, text, word in [("en-IN", "<whisper> Do not pay ₹5,000 to anyone. </whisper> <shout> Never share your PIN.", "not"),
                             ("hi-IN", "<happy> किसी को ₹5,000 मत भेजिए। [LAUGH] अपना पिन कभी न बताएँ।", "मत"),
                             ("ta-IN", "<fear> யாருக்கும் ₹5,000 அனுப்ப வேண்டாம். [COUGH] பின் எண்ணை சொல்லாதீர்கள்.", "வேண்டாம்")]:
    check(language, f"A {language[:2]} warning next to tags keeps its negation at every pace", "The negation is heard in every clip.", "A warning loses its 'not'.",
          [speak("a", text), speak("b", text, settings={"pace": 2.0}), speak("c", text, settings={"pace": 0.5})], [said(n, word) for n in "abc"], "critical")

(HERE / "wide_seeds.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf8")
print(len(OUT), "checks,", sum(s["op"] == "speak" for c in OUT for s in c["steps"]), "spoken requests,", sum(len(s.get("text", "")) for c in OUT for s in c["steps"]), "characters")
