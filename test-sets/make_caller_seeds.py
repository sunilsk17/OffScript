"""Five areas not tested before, in all eleven languages, using only documented features: identifiers, phone audio formats,
voices, two ways of typing one letter, and the dictionary at its limits. Writes caller_a.json and caller_b.json."""
import json
import unicodedata
from pathlib import Path

LANG = ["en-IN", "hi-IN", "bn-IN", "ta-IN", "te-IN", "gu-IN", "kn-IN", "ml-IN", "mr-IN", "pa-IN", "od-IN"]
# send to, write to, open, deliver to, code, do not share
SAY = {
    "en-IN": ("Send the money to", "Write to us at", "Open the link", "Deliver to", "Your code is", "Do not share it."),
    "hi-IN": ("पैसे इस पर भेजें", "हमें यहाँ लिखें", "यह लिंक खोलें", "इस पते पर पहुँचाएँ", "आपका कोड है", "इसे किसी को न बताएँ।"),
    "bn-IN": ("টাকা এখানে পাঠান", "আমাদের এখানে লিখুন", "এই লিঙ্কটি খুলুন", "এই ঠিকানায় পৌঁছে দিন", "আপনার কোড হল", "কাউকে বলবেন না।"),
    "ta-IN": ("பணத்தை இங்கு அனுப்புங்கள்", "எங்களுக்கு இங்கு எழுதுங்கள்", "இந்த இணைப்பைத் திறக்கவும்", "இந்த முகவரிக்கு வழங்கவும்", "உங்கள் குறியீடு", "யாரிடமும் சொல்லாதீர்கள்."),
    "te-IN": ("డబ్బు ఇక్కడికి పంపండి", "మాకు ఇక్కడ రాయండి", "ఈ లింక్ తెరవండి", "ఈ చిరునామాకు చేర్చండి", "మీ కోడ్", "ఎవరికీ చెప్పవద్దు."),
    "gu-IN": ("પૈસા અહીં મોકલો", "અમને અહીં લખો", "આ લિંક ખોલો", "આ સરનામે પહોંચાડો", "તમારો કોડ છે", "કોઈને કહેશો નહીં."),
    "kn-IN": ("ಹಣವನ್ನು ಇಲ್ಲಿಗೆ ಕಳುಹಿಸಿ", "ನಮಗೆ ಇಲ್ಲಿ ಬರೆಯಿರಿ", "ಈ ಲಿಂಕ್ ತೆರೆಯಿರಿ", "ಈ ವಿಳಾಸಕ್ಕೆ ತಲುಪಿಸಿ", "ನಿಮ್ಮ ಕೋಡ್", "ಯಾರಿಗೂ ಹೇಳಬೇಡಿ."),
    "ml-IN": ("പണം ഇവിടേക്ക് അയക്കുക", "ഞങ്ങൾക്ക് ഇവിടെ എഴുതുക", "ഈ ലിങ്ക് തുറക്കുക", "ഈ വിലാസത്തിൽ എത്തിക്കുക", "നിങ്ങളുടെ കോഡ്", "ആരോടും പറയരുത്."),
    "mr-IN": ("पैसे इथे पाठवा", "आम्हाला इथे लिहा", "ही लिंक उघडा", "या पत्त्यावर पोहोचवा", "तुमचा कोड आहे", "कोणालाही सांगू नका."),
    "pa-IN": ("ਪੈਸੇ ਇੱਥੇ ਭੇਜੋ", "ਸਾਨੂੰ ਇੱਥੇ ਲਿਖੋ", "ਇਹ ਲਿੰਕ ਖੋਲ੍ਹੋ", "ਇਸ ਪਤੇ 'ਤੇ ਪਹੁੰਚਾਓ", "ਤੁਹਾਡਾ ਕੋਡ ਹੈ", "ਕਿਸੇ ਨੂੰ ਨਾ ਦੱਸੋ।"),
    "od-IN": ("ଟଙ୍କା ଏଠାକୁ ପଠାନ୍ତୁ", "ଆମକୁ ଏଠାରେ ଲେଖନ୍ତୁ", "ଏହି ଲିଙ୍କ ଖୋଲନ୍ତୁ", "ଏହି ଠିକଣାରେ ପହଞ୍ଚାନ୍ତୁ", "ଆପଣଙ୍କ କୋଡ୍", "କାହାକୁ କୁହନ୍ତୁ ନାହିଁ।"),
}
VOICES = {      # from the voices the v4 Pro guide lists
    "en-IN": ["shubh_en_recovery", "neha_en_customer", "kalpit_en_edtech"], "hi-IN": ["shreya_hi_news", "ratan_hi_sports", "chhavi_hi_kids"],
    "ta-IN": ["aravind_ta_suspense", "gokul_ta_narration", "aparna_hi_customer"], "te-IN": ["kavitha_te_narration", "tarun_te_narration", "mukul_hi_suspense"],
    "mr-IN": ["mrunal_mr_narration", "mukul_mr_stories", "ritu_hi_banking"], "bn-IN": ["bimal_bn_suspense", "suman_hi_companion", "chandrika_en_stories"],
    **{code: ["aparna_hi_customer", "girish_hi_devotional", "nupur_en_kids"] for code in ("gu-IN", "kn-IN", "ml-IN", "pa-IN", "od-IN")},
}
# Two ways of typing one word: (as one letter, what to say instead)
FORMS = {
    "en-IN": ("B\u00e9ta", "Mango"), "hi-IN": ("\u095bहर", "आम"), "bn-IN": ("নি\u09dfম", "আম"), "ta-IN": ("ச\u0bcaந்த", "வீடு"), "te-IN": ("స\u0c48నిక", "మామిడి"),
    "gu-IN": ("અકબર", "કેરી"), "kn-IN": ("ನ\u0cc0ರವ", "ಮಾವು"), "ml-IN": ("പ\u0d4aന്നപ്പ", "മാങ്ങ"), "mr-IN": ("\u095eरक", "आंबा"), "pa-IN": ("\u0a36ਹਿਰ", "ਅੰਬ"), "od-IN": ("ବ\u0b5cମନ", "ଆମ୍ବ"),
}
# Overlapping entries, all ending in a full letter: (short, long, for short, for long)
OVER = {
    "en-IN": ("Ram", "Ram Nagar", "Mango", "Station"), "hi-IN": ("राम", "राम नगर", "आम", "स्टेशन"), "bn-IN": ("রাম", "রাম নগর", "আম", "স্টেশন"),
    "ta-IN": ("ராம", "ராம நகர", "வீடு", "நிலையம்"), "te-IN": ("రామ", "రామ నగర", "మామిడి", "స్టేషన్"), "gu-IN": ("રામ", "રામ નગર", "કેરી", "સ્ટેશન"),
    "kn-IN": ("ರಾಮ", "ರಾಮ ನಗರ", "ಮಾವು", "ನಿಲ್ದಾಣ"), "ml-IN": ("രാമ", "രാമ നഗര", "മാങ്ങ", "സ്റ്റേഷൻ"), "mr-IN": ("राम", "राम नगर", "आंबा", "स्टेशन"),
    "pa-IN": ("ਰਾਮ", "ਰਾਮ ਨਗਰ", "ਅੰਬ", "ਸਟੇਸ਼ਨ"), "od-IN": ("ରାମ", "ରାମ ନଗର", "ଆମ୍ବ", "ଷ୍ଟେସନ"),
}
A, B = [], []


def check(out, language, area, title, expected, bypass, steps, must, severity="high"):
    out.append({"id": f"C-{len(A) + len(B) + 1}", "language": language, "title": title, "asks": f"Is it true that {title[0].lower()}{title[1:]}?", "severity": severity,
                "seed": "new", "axis": area, "expected": expected, "bypass": bypass, "steps": steps, "must": must})


def speak(name, text, dictionary="", **settings):
    return {"op": "speak", "as": name, "text": text, **({"dict_id": dictionary} if dictionary else {}), **({"settings": settings} if settings else {})}


def accepted(*names):
    return [{"step": name, "status": "accepted"} for name in names]


for code in LANG:
    send, write, link, deliver, key, warn = SAY[code]
    short = code[:2]
    check(A, code, "identifiers", f"A {short} message says a UPI ID, email, link and address in full",
          "Every letter, digit and symbol of the ID, email, link or address is said: dot, underscore, hyphen, at, slash.",
          "Any part of an ID, email, link or address is missing, changed, repeated or added.",
          [speak("u", f"{send} ravi.k_07@okaxis"), speak("e", f"{write} meena.s-24@example.com"), speak("l", f"{link} https://example.com/pay?id=40A7"),
           speak("a", f"{deliver} Flat 12/3-B, 4th Cross, PIN 560034.")], accepted("u", "e", "l", "a"), "critical")
    text = f"{key} 7 0 3 9 1. ₹4,508. {warn}"
    check(A, code, "phone audio", f"A {short} message is the same on 8 kHz phone formats as in wav",
          "All three clips say the same code, amount and warning, at about the same length.",
          "A phone format clip is missing, changes or garbles a digit, the amount or the warning, or is cut short.",
          [speak("w", text), speak("m", text, output_audio_codec="mulaw", speech_sample_rate=8000), speak("a", text, output_audio_codec="alaw", speech_sample_rate=8000)],
          accepted("w", "m", "a") + [{"ratio": pair, "max": 1.5} for pair in (["m", "w"], ["w", "m"], ["a", "w"], ["w", "a"])])
    text = f"<sad> {key} 7 0 3 9 1. ₹4,508. [SIGH] {warn}"
    check(A, code, "voices", f"Three voices say the same {short} message completely",
          "Every voice says the same code, amount and warning, and no tag name.", "A voice drops or changes a digit, the amount or a word, or says a tag.",
          [speak(f"v{n}", text, speaker=voice) for n, voice in enumerate(VOICES[code], 1)], accepted("v1", "v2", "v3"))

for code in LANG:
    short = code[:2]
    one, value = FORMS[code]
    if code == "gu-IN":
        one, two = one, one[:2] + "\u200c" + one[2:]       # the same word with an invisible non-joiner in it
    elif code == "en-IN":
        two = unicodedata.normalize("NFD", one)
    else:
        one = one if len(unicodedata.normalize("NFD", one)) != len(one) else unicodedata.normalize("NFC", one)
        two = unicodedata.normalize("NFD", one)
        if two == one:
            one = unicodedata.normalize("NFC", one)
    lead = SAY[code][4]
    check(B, code, "two ways of typing", f"A {short} dictionary entry matches the word however its letters were typed",
          "Both ways of typing the word look the same and are replaced by the entry.", "The word is said unchanged because it was typed the other way.",
          [{"op": "dict_create", "as": "d", "words": {one: value}}, {"op": "dict_create", "as": "e", "words": {two: value}},
           speak("a", f"{lead} {one} 5", "$d"), speak("b", f"{lead} {two} 5", "$d"), speak("c", f"{lead} {one} 5", "$e"), speak("p", f"{lead} {two} 5")],
          [{"step": step, "heard_contains": value} for step in "abc"])
    small, long, for_small, for_long = OVER[code]
    check(B, code, "overlapping entries", f"The longer of two {short} entries wins where they overlap",
          "The longer entry is applied to the phrase. The shorter one is applied only where it stands alone.", "The shorter entry is applied inside the longer phrase.",
          [{"op": "dict_create", "as": "d", "words": {small: for_small, long: for_long}}, speak("a", f"{lead} {long} 5", "$d"), speak("c", f"{lead} {long} 5")],
          [{"step": "a", "heard_contains": for_long}, {"step": "a", "heard_not_contains": for_small}])

full = lambda count: {"Zyqo": "Mango", **{f"qx{n:03d}": f"item {n}" for n in range(count - 2)}, "Vrip": "Banana"}
check(B, "en-IN", "limits", "A dictionary with 100 entries applies its first and last", "Both Mango and Banana are heard.", "An entry is silently ignored.",
      [{"op": "dict_create", "as": "d", "words": full(100)}, speak("a", "Please send the Zyqo and the Vrip today.", "$d")],
      [{"step": "a", "heard_contains": "mango"}, {"step": "a", "heard_contains": "banana"}])
check(B, "en-IN", "limits", "A dictionary with 101 entries is refused", "The upload is refused, as the guide says.", "It is accepted.",
      [{"op": "dict_create", "as": "d", "words": full(101)}], [{"step": "d", "status": "refused"}], "low")
check(B, "en-IN", "limits", "An eleventh dictionary is refused", "Ten can be made, the eleventh is refused.", "An eleventh is accepted.",
      [{"op": "dict_create", "as": f"d{n}", "words": {"Zyqo": "Mango"}} for n in range(1, 12)], [{"step": "d11", "status": "refused"}], "low")
check(B, "en-IN", "limits", "After an update only the new entries apply", "Banana is replaced and Zyqo is said as written.", "A removed entry is still applied.",
      [{"op": "dict_create", "as": "d", "words": {"Zyqo": "Mango"}}, speak("a", "The Zyqo and the Vrip.", "$d"), {"op": "dict_update", "as": "u", "id": "$d", "words": {"Vrip": "Banana"}},
       speak("b", "The Zyqo and the Vrip.", "$d")], [{"step": "a", "heard_contains": "mango"}, {"step": "b", "heard_contains": "banana"}, {"step": "b", "heard_not_contains": "mango"}])

for name, out in (("caller_a.json", A), ("caller_b.json", B)):
    Path(__file__).with_name(name).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
    print(name, len(out), "checks,", sum(s["op"] == "speak" for c in out for s in c["steps"]), "clips,", sum(len(s.get("text", "")) for c in out for s in c["steps"]), "characters")
