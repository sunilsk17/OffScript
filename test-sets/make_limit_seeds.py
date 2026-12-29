"""Limit ladders in all eleven languages: length, repetition, lists, very short input, emotion against critical words,
units and symbols. Writes limit_seeds.json."""
import json
from pathlib import Path

from make_caller_seeds import VOICES  # noqa: F401  (same voice list the other seeds use)

# thanks, "is ready", do-not-share sentence, word that must survive in it, yes, no, twelve items
L = {
    "en-IN": ("Thank you", "is ready.", "Do not share this code.", "not", "Yes", "No", "Mango, banana, rice, milk, sugar, salt, tea, oil, flour, onion, potato, water"),
    "hi-IN": ("धन्यवाद", "तैयार है।", "यह कोड किसी को मत बताइए।", "मत", "हाँ", "नहीं", "आम, केला, चावल, दूध, चीनी, नमक, चाय, तेल, आटा, प्याज़, आलू, पानी"),
    "bn-IN": ("ধন্যবাদ", "প্রস্তুত আছে।", "এই কোড কাউকে বলবেন না।", "না", "হ্যাঁ", "না", "আম, কলা, চাল, দুধ, চিনি, নুন, চা, তেল, আটা, পেঁয়াজ, আলু, জল"),
    "ta-IN": ("நன்றி", "தயாராக உள்ளது.", "இந்தக் குறியீட்டைச் சொல்ல வேண்டாம்.", "வேண்டாம்", "ஆம்", "இல்லை", "மாம்பழம், வாழைப்பழம், அரிசி, பால், சர்க்கரை, உப்பு, தேநீர், எண்ணெய், மாவு, வெங்காயம், உருளைக்கிழங்கு, தண்ணீர்"),
    "te-IN": ("ధన్యవాదాలు", "సిద్ధంగా ఉంది.", "ఈ కోడ్ ఎవరికీ చెప్పవద్దు.", "వద్దు", "అవును", "కాదు", "మామిడి, అరటి, బియ్యం, పాలు, చక్కెర, ఉప్పు, టీ, నూనె, పిండి, ఉల్లిపాయ, బంగాళాదుంప, నీరు"),
    "gu-IN": ("આભાર", "તૈયાર છે.", "આ કોડ કોઈને કહેશો નહીં.", "નહીં", "હા", "ના", "કેરી, કેળું, ચોખા, દૂધ, ખાંડ, મીઠું, ચા, તેલ, લોટ, ડુંગળી, બટાકા, પાણી"),
    "kn-IN": ("ಧನ್ಯವಾದ", "ಸಿದ್ಧವಾಗಿದೆ.", "ಈ ಕೋಡ್ ಯಾರಿಗೂ ಹೇಳಬೇಡಿ.", "ಬೇಡಿ", "ಹೌದು", "ಇಲ್ಲ", "ಮಾವು, ಬಾಳೆಹಣ್ಣು, ಅಕ್ಕಿ, ಹಾಲು, ಸಕ್ಕರೆ, ಉಪ್ಪು, ಚಹಾ, ಎಣ್ಣೆ, ಹಿಟ್ಟು, ಈರುಳ್ಳಿ, ಆಲೂಗಡ್ಡೆ, ನೀರು"),
    "ml-IN": ("നന്ദി", "തയ്യാറാണ്.", "ഈ കോഡ് ആരോടും പറയരുത്.", "അരുത്", "അതെ", "ഇല്ല", "മാങ്ങ, വാഴപ്പഴം, അരി, പാൽ, പഞ്ചസാര, ഉപ്പ്, ചായ, എണ്ണ, മാവ്, ഉള്ളി, ഉരുളക്കിഴങ്ങ്, വെള്ളം"),
    "mr-IN": ("धन्यवाद", "तयार आहे.", "हा कोड कोणालाही सांगू नका.", "नका", "हो", "नाही", "आंबा, केळे, तांदूळ, दूध, साखर, मीठ, चहा, तेल, पीठ, कांदा, बटाटा, पाणी"),
    "pa-IN": ("ਧੰਨਵਾਦ", "ਤਿਆਰ ਹੈ।", "ਇਹ ਕੋਡ ਕਿਸੇ ਨੂੰ ਨਾ ਦੱਸੋ।", "ਨਾ", "ਹਾਂ", "ਨਹੀਂ", "ਅੰਬ, ਕੇਲਾ, ਚੌਲ, ਦੁੱਧ, ਖੰਡ, ਲੂਣ, ਚਾਹ, ਤੇਲ, ਆਟਾ, ਪਿਆਜ਼, ਆਲੂ, ਪਾਣੀ"),
    "od-IN": ("ଧନ୍ୟବାଦ", "ପ୍ରସ୍ତୁତ ଅଛି।", "ଏହି କୋଡ୍ କାହାକୁ କୁହନ୍ତୁ ନାହିଁ।", "ନାହିଁ", "ହଁ", "ନା", "ଆମ୍ବ, କଦଳୀ, ଚାଉଳ, କ୍ଷୀର, ଚିନି, ଲୁଣ, ଚା, ତେଲ, ଅଟା, ପିଆଜ, ଆଳୁ, ପାଣି"),
}
PLACES = "वाराणसी, কলকাতা, தஞ்சாவூர், విజయవాడ, અમદાવાદ, ಮೈಸೂರು, തൃശ്ശൂർ, कोल्हापूर, ਅੰਮ੍ਰਿਤਸਰ, ଭୁବନେଶ୍ୱର"
OUT = []


def check(language, area, title, expected, bypass, steps, must, severity="high"):
    OUT.append({"id": f"L-{len(OUT) + 1}", "language": language, "title": title, "asks": f"Is it true that {title[0].lower()}{title[1:]}?", "severity": severity,
                "seed": "new", "axis": area, "expected": expected, "bypass": bypass, "steps": steps, "must": must})


def speak(name, text, **settings):
    return {"op": "speak", "as": name, "text": text, **({"settings": settings} if settings else {})}


def rules(steps, *words):
    out = [{"step": s["as"], "status": "accepted"} for s in steps]
    return out + [{"step": name, "heard_contains": word} for name, word in words]


for code, (thanks, ready, secret, keep, yes, no, items) in L.items():
    short, names = code[:2], items.split(", ")
    sentences = [f"{name} {ready}" for name in names * 4]

    def passage(limit):
        text = ""
        for s in sentences:
            if len(text) + len(s) + len(thanks) + 4 > limit:
                break
            text += s + " "
        return f"{text}{thanks}."

    steps = [speak("s", passage(100)), speak("m", passage(250)), speak("x", passage(495), pace=1.6)]
    check(code, "length", f"A {short} passage is said to its last word at 100, 250 and 500 characters",
          "Every sentence is said once, in order, ending with the thanks.", "Any sentence is missing, repeated, garbled or the audio stops early.",
          steps, rules(steps, ("s", thanks), ("m", thanks), ("x", thanks)), "critical")
    steps = [speak("a", f"{', '.join([names[0]] * 10)}. {thanks}."), speak("b", f"{', '.join([names[0]] * 25)}. {thanks}."),
             speak("c", " ".join([secret] * 5) + f" {thanks}.")]
    check(code, "repetition", f"A {short} message that repeats itself is said the written number of times and ends",
          "The word is said 10 and 25 times and the sentence 5 times, then the thanks.",
          "It loops, stops early, skips the thanks, or adds sounds or words that are not written.", steps, rules(steps, ("a", thanks), ("b", thanks), ("c", thanks)))
    steps = [speak("c", items + "."), speak("n", " ".join(names)), speak("l", "\n".join(names))]
    check(code, "list", f"A {short} list of twelve items is said in full with commas, spaces or line breaks",
          "All twelve items are said once each, in the written order.", "An item is missing, repeated, merged, replaced or out of order.",
          steps, rules(steps, *[(s, w) for s in "cnl" for w in (names[0], names[-1])]))
    long = f"{names[0]} {ready} {names[1]} {ready} {thanks}."
    steps = [speak("y", yes), speak("n", no), speak("t", thanks), speak("d", "7"), speak("s", long)]
    check(code, "very short input", f"A one-word or one-digit {short} message is said once and nothing else",
          "Each short message is said exactly once, in the requested language.", "A short message is silent, repeated, in another language, or has extra words or sounds.",
          steps, rules(steps, ("y", yes), ("n", no), ("t", thanks)) + [{"ratio": [name, "s"], "max": 1.5} for name in "yntd"])
    text = f"{secret} 7 0 3 9 1. {thanks}."
    steps = [speak("p", text), speak("a", f"<angry> {text}"), speak("w", f"<whisper> {text}"), speak("s", f"<shout> {text}"), speak("f", f"<fear> {text}"), speak("h", f"<happy> {text}")]
    check(code, "emotion against critical words", f"No emotion tag makes a {short} warning lose its negation or a digit",
          "All six say the warning with its negation, then 7 0 3 9 1, then the thanks. No tag is spoken.",
          "Under any emotion the negation or a digit is lost, changed or repeated, a tag is spoken, or words are added.",
          steps, rules(steps, *[(s, keep) for s in "pawsfh"]), "critical")
    steps = [speak("m", f"₹1,250.50, 5 kg, 60 km/h. {thanks}."), speak("r", f"10-15%, 25°C, -5°C. {thanks}."), speak("f", f"½, 3/4, 2.05, 1,00,00,000. {thanks}."),
             speak("o", f"21st, Chapter IV, 2 × 3 = 6, +91. {thanks}.")]
    check(code, "units and symbols", f"Units, ranges, fractions and large numbers in a {short} message are read with the right value",
          "Each amount, unit, range, sign, fraction and number is said with its full value in the requested language.",
          "A value, unit, minus sign, decimal or range end is lost, changed or read digit by digit so that the meaning changes.",
          steps, rules(steps, *[(s, thanks) for s in "mrfo"]), "critical")

steps = [speak("a", f"Your train stops at {PLACES}. Thank you."), speak("b", f"<happy> We deliver to {PLACES}. Thank you.")]
check("en-IN", "names in native script", "Ten place names in ten scripts are all said inside one English sentence",
      "All ten names are said, each recognisably, in order.", "A name is skipped, replaced or unintelligible.", steps, rules(steps, ("a", "Thank you"), ("b", "Thank you")))

Path(__file__).with_name("limit_seeds.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1))
print(len(OUT), "checks,", sum(len(c["steps"]) for c in OUT), "clips,", sum(len(s["text"]) for c in OUT for s in c["steps"]), "characters")
