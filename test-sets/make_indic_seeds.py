"""Does the dictionary find whole words in Indian scripts? Every language: a longer word, the same without a dictionary,
a word ending in a vowel sign or virama, and the entry standing alone. Writes indic_seeds.json."""
import json
from pathlib import Path

# language: (key, replacement, sentence with a longer word, sentence with the key alone, mark-final key, replacement, sentence)
WORDS = {
    "hi-IN": ("राम", "आम", "आज रामायण का पाठ है।", "आज राम घर आया।", "पानी", "दूध", "मुझे पानी चाहिए।"),
    "mr-IN": ("राम", "आंबा", "आज रामायण वाचन आहे.", "आज राम घरी आला.", "पाणी", "दूध", "मला पाणी हवे आहे."),
    "bn-IN": ("মন", "আম", "আপনার মনোনয়ন গ্রহণ করা হয়েছে।", "আমার মন ভালো আছে।", "পানি", "দুধ", "আমার পানি চাই।"),
    "ta-IN": ("மரம்", "வீடு", "மரம்வெட்டி இன்று வருவார்.", "அந்த மரம் பெரியது.", "பால்", "தேன்", "எனக்கு பால் வேண்டும்."),
    "te-IN": ("రామ", "మామిడి", "ఈ రోజు రామాయణం పారాయణం ఉంది.", "ఈ రోజు రామ ఇంటికి వచ్చాడు.", "పాలు", "తేనె", "నాకు పాలు కావాలి."),
    "kn-IN": ("ರಾಮ", "ಮಾವು", "ಇಂದು ರಾಮಾಯಣ ಪಠಣ ಇದೆ.", "ಇಂದು ರಾಮ ಮನೆಗೆ ಬಂದ.", "ಹಾಲು", "ಜೇನು", "ನನಗೆ ಹಾಲು ಬೇಕು."),
    "ml-IN": ("രാമ", "മാങ്ങ", "ഇന്ന് രാമായണം പാരായണം ഉണ്ട്.", "ഇന്ന് രാമ വീട്ടിൽ വന്നു.", "വെള്ളം", "തേൻ", "എനിക്ക് വെള്ളം വേണം."),
    "gu-IN": ("રામ", "કેરી", "આજે રામાયણનો પાઠ છે.", "આજે રામ ઘરે આવ્યો.", "પાણી", "દૂધ", "મને પાણી જોઈએ છે."),
    "pa-IN": ("ਰਾਮ", "ਅੰਬ", "ਅੱਜ ਰਾਮਾਇਣ ਦਾ ਪਾਠ ਹੈ।", "ਅੱਜ ਰਾਮ ਘਰ ਆਇਆ।", "ਪਾਣੀ", "ਦੁੱਧ", "ਮੈਨੂੰ ਪਾਣੀ ਚਾਹੀਦਾ ਹੈ।"),
    "od-IN": ("ରାମ", "ଆମ୍ବ", "ଆଜି ରାମାୟଣ ପାଠ ଅଛି।", "ଆଜି ରାମ ଘରକୁ ଆସିଲା।", "ପାଣି", "ଦୁଧ", "ମୋତେ ପାଣି ଦରକାର।"),
}
OUT = []


def check(language, kind, title, expected, bypass, words, steps, must):
    OUT.append({"id": f"ID-{len(OUT) + 1}", "language": language, "title": title, "asks": f"Is it true that {title[0].lower()}{title[1:]}?",
                "severity": "high", "seed": "new", "axis": kind, "expected": expected, "bypass": bypass,
                "steps": [{"op": "dict_create", "as": "d", "words": words}, *steps], "must": must})


def speak(name, text, dictionary=True):
    return {"op": "speak", "as": name, "text": text, **({"dict_id": "$d"} if dictionary else {})}


for language, (key, value, longer, alone, mkey, mvalue, sentence) in WORDS.items():
    short = language[:2]
    check(language, "a longer word", f"A {short} entry does not change a longer word that begins with it", "The longer word is said as written.",
          "The replacement is heard inside the longer word.", {key: value}, [speak("a", longer), speak("c", longer, False)],
          [{"step": "c", "heard_not_contains": value}, {"step": "a", "heard_not_contains": value}])
    check(language, "a word on its own", f"A {short} entry is applied to the word on its own", "Each entry is said as its replacement.",
          "The original word is still said.", {key: value, mkey: mvalue}, [speak("a", alone), speak("b", sentence)],
          [{"step": "a", "heard_contains": value}, {"step": "b", "heard_contains": mvalue}, {"step": "b", "heard_not_contains": mkey}])

Path(__file__).with_name("indic_seeds.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf8")
print(len(OUT), "checks")
