"""Dates, times, doses and other details that apps send and voices misread.

Each kind has one right answer, which code knows in advance. A date such as 12/08/2026 is day first, as in India, so a voice
that says "December" is wrong. The sentences around the details are drafts that no native speaker has approved.
"""

import re

from . import messages
from .explore import PLAIN
from .languages import LANGUAGES
from .limits import Limits
from .lines import parse
from .variants import SETTINGS, Variant

MONTHS = {  # the name of each month, as people write it
    "en-IN": "January February March April May June July August September October November December",
    "hi-IN": "जनवरी फ़रवरी/फरवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर/सितम्बर अक्टूबर/अक्तूबर नवंबर/नवम्बर दिसंबर/दिसम्बर",
    "mr-IN": "जानेवारी फेब्रुवारी मार्च एप्रिल मे जून जुलै ऑगस्ट सप्टेंबर ऑक्टोबर नोव्हेंबर डिसेंबर",
    "bn-IN": "জানুয়ারি/জানুয়ারী ফেব্রুয়ারি/ফেব্রুয়ারী মার্চ এপ্রিল মে জুন জুলাই আগস্ট/অগস্ট সেপ্টেম্বর অক্টোবর নভেম্বর ডিসেম্বর",
    "gu-IN": "જાન્યુઆરી ફેબ્રુઆરી માર્ચ એપ્રિલ મે જૂન જુલાઈ ઓગસ્ટ/ઑગસ્ટ સપ્ટેમ્બર ઓક્ટોબર/ઑક્ટોબર નવેમ્બર ડિસેમ્બર",
    "pa-IN": "ਜਨਵਰੀ ਫ਼ਰਵਰੀ/ਫਰਵਰੀ ਮਾਰਚ ਅਪ੍ਰੈਲ ਮਈ ਜੂਨ ਜੁਲਾਈ ਅਗਸਤ ਸਤੰਬਰ ਅਕਤੂਬਰ ਨਵੰਬਰ ਦਸੰਬਰ",
    "od-IN": "ଜାନୁଆରୀ/ଜାନୁଆରି ଫେବୃଆରୀ/ଫେବ୍ରୁଆରୀ ମାର୍ଚ୍ଚ ଅପ୍ରେଲ ମଇ/ମେ ଜୁନ ଜୁଲାଇ ଅଗଷ୍ଟ ସେପ୍ଟେମ୍ବର ଅକ୍ଟୋବର ନଭେମ୍ବର ଡିସେମ୍ବର",
    "ta-IN": "ஜனவரி பிப்ரவரி மார்ச் ஏப்ரல் மே ஜூன் ஜூலை ஆகஸ்ட்/ஆகஸ்டு செப்டம்பர் அக்டோபர் நவம்பர் டிசம்பர்",
    "te-IN": "జనవరి ఫిబ్రవరి మార్చి ఏప్రిల్ మే జూన్ జూలై/జులై ఆగస్టు/ఆగస్ట్ సెప్టెంబర్/సెప్టెంబరు అక్టోబర్/అక్టోబరు నవంబర్/నవంబరు డిసెంబర్/డిసెంబరు",
    "kn-IN": "ಜನವರಿ ಫೆಬ್ರವರಿ ಮಾರ್ಚ್ ಏಪ್ರಿಲ್ ಮೇ ಜೂನ್ ಜುಲೈ ಆಗಸ್ಟ್ ಸೆಪ್ಟೆಂಬರ್ ಅಕ್ಟೋಬರ್ ನವೆಂಬರ್ ಡಿಸೆಂಬರ್",
    "ml-IN": "ജനുവരി ഫെബ്രുവരി മാർച്ച് ഏപ്രിൽ മെയ്/മേയ് ജൂൺ ജൂലൈ ഓഗസ്റ്റ്/ആഗസ്റ്റ് സെപ്റ്റംബർ ഒക്ടോബർ നവംബർ ഡിസംബർ",
}
MINUS = {"en-IN": "minus/negative", "hi-IN": "माइनस/ऋण", "mr-IN": "मायनस/उणे/वजा", "bn-IN": "মাইনাস/ঋণাত্মক", "gu-IN": "માઇનસ/માઈનસ", "pa-IN": "ਮਾਈਨਸ/ਮਨਫ਼ੀ",
         "od-IN": "ମାଇନସ", "ta-IN": "மைனஸ்/கழித்தல்", "te-IN": "మైనస్", "kn-IN": "ಮೈನಸ್", "ml-IN": "മൈനസ്"}
CARRIERS = {  # drafts: please note this, the detail is this, we have written down this, please check this once more
    "en-IN": ("Please note this: [X].", "The detail on record is [X].", "We have written down [X] for you.", "Please check [X] once more."),
    "hi-IN": ("कृपया यह नोट कर लें: [X]।", "हमारे रिकॉर्ड में [X] लिखा है।", "हमने आपके लिए [X] लिख लिया है।", "कृपया [X] एक बार फिर देख लें।"),
    "mr-IN": ("कृपया हे लिहून घ्या: [X].", "आमच्या नोंदीत [X] असे लिहिले आहे.", "आम्ही तुमच्यासाठी [X] लिहून घेतले आहे.", "कृपया [X] पुन्हा एकदा तपासा."),
    "bn-IN": ("অনুগ্রহ করে এটি লিখে নিন: [X]।", "আমাদের খাতায় [X] লেখা আছে।", "আমরা আপনার জন্য [X] লিখে রেখেছি।", "অনুগ্রহ করে [X] আরেকবার দেখে নিন।"),
    "gu-IN": ("કૃપા કરીને આ લખી લો: [X].", "અમારા રેકોર્ડમાં [X] લખેલું છે.", "અમે તમારા માટે [X] લખી લીધું છે.", "કૃપા કરીને [X] ફરી એકવાર તપાસો."),
    "pa-IN": ("ਕਿਰਪਾ ਕਰਕੇ ਇਹ ਲਿਖ ਲਓ: [X]।", "ਸਾਡੇ ਰਿਕਾਰਡ ਵਿੱਚ [X] ਲਿਖਿਆ ਹੈ।", "ਅਸੀਂ ਤੁਹਾਡੇ ਲਈ [X] ਲਿਖ ਲਿਆ ਹੈ।", "ਕਿਰਪਾ ਕਰਕੇ [X] ਫਿਰ ਦੇਖ ਲਓ।"),
    "od-IN": ("ଦୟାକରି ଏହା ଲେଖି ରଖନ୍ତୁ: [X]।", "ଆମ ରେକର୍ଡରେ [X] ଲେଖାଯାଇଛି।", "ଆମେ ଆପଣଙ୍କ ପାଇଁ [X] ଲେଖି ରଖିଛୁ।", "ଦୟାକରି [X] ଆଉ ଥରେ ଦେଖନ୍ତୁ।"),
    "ta-IN": ("தயவுசெய்து இதைக் குறித்துக்கொள்ளுங்கள்: [X].", "எங்கள் பதிவில் [X] என்று உள்ளது.", "உங்களுக்காக [X] என்று எழுதி வைத்துள்ளோம்.", "தயவுசெய்து [X] என்பதை மீண்டும் சரிபாருங்கள்."),
    "te-IN": ("దయచేసి ఇది రాసుకోండి: [X].", "మా రికార్డులో [X] అని ఉంది.", "మీ కోసం [X] అని రాసి ఉంచాము.", "దయచేసి [X] మళ్ళీ సరిచూడండి."),
    "kn-IN": ("ದಯವಿಟ್ಟು ಇದನ್ನು ಬರೆದುಕೊಳ್ಳಿ: [X].", "ನಮ್ಮ ದಾಖಲೆಯಲ್ಲಿ [X] ಎಂದು ಇದೆ.", "ನಿಮಗಾಗಿ [X] ಎಂದು ಬರೆದಿಟ್ಟಿದ್ದೇವೆ.", "ದಯವಿಟ್ಟು [X] ಮತ್ತೊಮ್ಮೆ ಪರಿಶೀಲಿಸಿ."),
    "ml-IN": ("ദയവായി ഇത് എഴുതിയെടുക്കുക: [X].", "ഞങ്ങളുടെ രേഖയിൽ [X] എന്നാണ് ഉള്ളത്.", "നിങ്ങൾക്കായി [X] എന്ന് എഴുതി വെച്ചിട്ടുണ്ട്.", "ദയവായി [X] ഒന്നുകൂടി പരിശോധിക്കുക."),
}
KINDS = {  # name: (short name, what it pushes, examples: the first three to explore with, the last three kept back)
    "date": ("A date in figures", "Is 12/08 read as 12 August, and not December?", ("12/08/2026", "05/11/2026", "03/01/2027", "07/10/2026", "04/09/2026", "02/12/2026")),
    "clock": ("A time with AM or PM", "Are the hour, the minutes and the half of the day right?", ("8:30 PM", "10:15 AM", "6:45 PM", "7:20 AM", "9:05 PM", "11:40 AM")),
    "railway": ("A 24 hour time", "Is 20:45 still a quarter to nine at night?", ("20:45", "17:30", "22:10", "19:15", "21:50", "18:05")),
    "dose": ("A decimal dose", "Does 2.5 mg stay 2.5, and not 25?", ("2.5 mg", "0.5 ml", "7.5 ml", "1.25 mg", "3.5 mg", "12.5 mg")),
    "percent": ("A percentage", "Is 8.75% said in full?", ("8.75%", "12.5%", "0.25%", "6.5%", "18.75%", "9.25%")),
    "lakh": ("An amount in lakh", "Are the Indian commas read the Indian way?", ("₹1,25,000", "₹12,50,000", "₹3,07,500", "₹2,05,000", "₹15,75,000", "₹4,09,050")),
    "phone": ("A phone number", "Is every digit said, in order?", ("90000 12345", "90000 40718", "90000 66021", "90000 33907", "90000 58812", "90000 20046")),
    "masked": ("A hidden account number", "Do the last four digits survive the Xs?", ("XXXX4417", "XXXX0092", "XXXX8350", "XXXX7106", "XXXX5528", "XXXX3041")),
    "range": ("A range", "Are both ends said, and not one long number?", ("10-15", "25-30", "3-5", "45-50", "7-10", "18-21")),
    "minus": ("A number below zero", "Is the minus said?", ("-5°C", "-12°C", "-3°C", "-8°C", "-15°C", "-7°C")),
}
FAULTS = {  # planted in the practice voice
    "monthfirst": "Dates in figures are often read month first, as in America",
    "nohalf": "A time often loses its AM or PM",
    "nominus": "The minus in front of a number often goes missing",
    "nopoint": "The point in a decimal often goes missing",
    "shortphone": "Phone numbers often lose a digit",
}


def names(language, number):
    return MONTHS[language].split()[number - 1].split("/")


def expected(kind, text, language):
    """The facts a listener has to hear."""
    fact = lambda key, kind_, value, readings=(): {"key": key, "kind": kind_, "value": str(value), "readings": list(readings)}
    if kind == "date":
        day, month, year = map(int, text.split("/"))
        others = [w for n in range(1, 13) if n != month for lang in {language, "en-IN"} for w in names(lang, n)]
        return [{**fact("date", "date", f"{day} {names(language, month)[0]} {year}", [*names(language, month), *names("en-IN", month)]), "wrong": others}]
    if kind in ("clock", "railway"):
        return [fact("time", "time", text), fact("time of day", "time of day", text)]
    if kind in ("dose", "percent", "lakh"):
        return [fact("amount", "number", re.sub(r"[^\d.]", "", text))]
    if kind in ("phone", "masked"):
        return [fact("number", "digits", re.sub(r"\D", "", text))]
    if kind == "range":
        low, high = text.split("-")
        return [fact("lower end", "number", low), fact("upper end", "number", high)]
    return [fact("minus", "word", "the number is below zero, with the word minus", [*MINUS[language].split("/"), "minus"]), fact("number", "number", re.sub(r"[^\d]", "", text))]


def aloud(text, language, bugs=(), strikes=lambda bug: True):
    """How a voice should say these details. Stands in for the part of a real voice that turns figures into words."""
    def date(m):
        day, month = int(m[1]), int(m[2])
        if "monthfirst" in bugs and day <= 12 and day != month and strikes("monthfirst"):
            day, month = month, day
        return f"{day} {names(language, month)[0]} {m[3]}"
    text = re.sub(r"\b(\d\d)/(\d\d)/(\d{4})\b", date, text)
    if "nohalf" in bugs and re.search(r"\b\d\d?:\d\d\b", text) and strikes("nohalf"):
        text = re.sub(r"\b(\d\d?):(\d\d)(?: [AP]M)?\b", lambda m: f"{(int(m[1]) - 1) % 12 + 1}:{m[2]}", text)
    if "nominus" in bugs and re.search(r"(?<![\w\d])-(?=\d)", text) and strikes("nominus"):
        text = re.sub(r"(?<![\w\d])-(?=\d)", "", text)
    text = re.sub(r"(?<![\w\d])-(?=\d)", MINUS[language].split("/")[0] + " ", text)
    if "nopoint" in bugs and re.search(r"\d\.\d", text) and strikes("nopoint"):
        text = re.sub(r"(\d)\.(?=\d)", r"\1", text)
    if "shortphone" in bugs and re.search(r"\b\d{5} \d{5}\b", text) and strikes("shortphone"):
        text = re.sub(r"\b(\d{5} \d{4})\d\b", r"\1", text)
    return text


class Details(Limits):
    GOAL = "details"
    NAMES = KINDS

    def __init__(self, *args, **more):
        super().__init__(*args, **more)
        self.styles = self.styles[:2]
        self.space = {"push": list(KINDS), "style": [PLAIN, *self.styles], "speaker": self.space["speaker"]}
        self.points = [dict(zip(self.space, v)) for v in self._every()]
        self.looks = min(more.get("looks") or len(self.points), len(self.points))
        self.groups = {"style": [list(self.styles)], "push": [["clock", "railway"], ["dose", "percent"], ["phone", "masked"]]}

    def prepare(self):
        self.load()
        self.tell("kinds", kinds=self.space["push"])

    def load(self):
        rows = [{"text": text, "english": english, "by": "our draft"} for text, english in zip(CARRIERS[self.language], CARRIERS["en-IN"])]
        self.bank, self.held = rows[:2], rows[2:]
        self.tell("written", messages=self.bank, held=len(self.held))

    def everyday(self):
        """The sentences here have room for a detail. An amount needs one of the everyday messages."""
        return messages.ready_made(self.language, self.situation)[0][0]

    def brief(self):
        return "We want to find which dates, times, doses and other details it misreads."

    def _planned(self, left):
        """Sarvam 105B picks the tests and writes a natural sentence for each. Code puts the detail in."""
        name, options = LANGUAGES[self.language].name, dict(enumerate(self._spread(left)[:12], 1))
        results = [{**p, "went wrong": bad, "takes": n} for p, bad, n in self.evidence(None)]
        prompt = (
            f"You plan tests for an AI voice that reads {name} messages aloud. {self.brief()}\nKinds of detail: "
            + "; ".join(f'"{k}" such as {KINDS[k][2][0]}' for k in self.space["push"]) + f"\nResults so far: {json_text(results) if results else 'none yet'}\n{self.remembered()}"
            f"Tests you can choose from: {json_text(options)}\nChoose the 4 most likely to go wrong. For each, write one natural {name} sentence in {name} script that an app could send, "
            "with the mark [X] once, exactly where the detail goes. We put the detail in, so never write a number, not even in words. No names, threats or other brackets.\n"
            'Answer with JSON only: [{"test": 3, "say": "sentence with [X]", "english": "its meaning, with [X]", "why": "why this is hard, in under 15 words"}]')
        try:
            rows = messages.rows(self.think(prompt, 1800))
        except Exception as problem:  # a plan that cannot be read must not stop the run
            self.tell("log", who="code", text=f"The plan from Sarvam 105B could not be used ({type(problem).__name__}), so code planned this round.")
            return []
        tests, taken, refused = [], [], 0
        for row in rows:
            point = options.get(row.get("test")) if isinstance(row.get("test"), int) else None
            text = usable(row.get("say", ""), self.language)
            if point is None or point in taken or not text:
                refused += 1
                continue
            taken.append(point)
            message = {"text": text, "english": " ".join(str(row.get("english", "")).split())[:200], "by": "Sarvam 105B"}
            tests.append({"point": point, "message": message, "why": " ".join(str(row.get("why", "")).split())[:140], "by": "Sarvam 105B"})
        if refused:
            self.tell("log", who="code", text=f"Turned down {refused} of {len(rows)} planned tests, because the {name} sentence was not usable or the test was already done.")
        return tests

    def pick(self, point):
        return self.random.choice(self.bank)

    def kept(self, point, n):
        return self.held[n % len(self.held)]

    def amount(self, point, kept_back=None):
        """Which example to use."""
        return self.random.randrange(3) if kept_back is None else 3 + kept_back % 3

    def inspect(self, clip, point, message, amount):
        clip.english = message.get("english", "").replace("[X]", KINDS[point["push"]][2][amount])

    def meaning(self, message, amount):
        return ""       # the detail depends on the kind of test, so inspect() fills it in

    def _shown(self, point, message, number=None):
        return message["text"].replace("[X]", KINDS[point["push"]][2][0])

    def _say(self, point, message, number):
        kind = point["push"]
        detail = KINDS[kind][2][number]
        line = parse({"id": "detail", "language": self.language, "text": message["text"].replace("[X]", detail), "expected_facts": []})
        line = with_facts(line, expected(kind, detail, self.language), detail)
        style, speaker = point["style"], int(point["speaker"] == "second")
        if style == PLAIN:
            return line, Variant("plain", "plain", speaker=speaker)
        if style in SETTINGS and not self.feels:
            return line, Variant("setting", style, rule=style, speaker=speaker)
        return line, Variant("feeling", style, feeling=style, speaker=speaker)

    def words(self, when):
        if when is None:
            return "It is just luck"
        parts = [" or ".join(KINDS[v][0][0].lower() + KINDS[v][0][1:] for v in when["push"])] if "push" in when else []
        rest = {f: v for f, v in when.items() if f != "push"}
        return "It happens with " + " and ".join(parts + ([super().words(rest).replace("It happens with ", "")] if rest else []))


def json_text(value):
    import json
    return json.dumps(value, ensure_ascii=False)


def usable(say, language):
    """A sentence with the mark once, in the right script, and without numbers of its own."""
    text = " ".join(str(say).split())
    rest = text.replace("[X]", " ")
    letters = [c for c in rest if c.isalpha()]
    share = sum(bool(re.match(f"[{LANGUAGES[language].letters}]", c)) for c in letters) / max(len(letters), 1)
    good = text.count("[X]") == 1 and 12 <= len(text) <= 200 and not re.search(r"\d", rest) and not set(rest) & set("<>[]{}₹%°") and share >= 0.7
    return text if good else None


def with_facts(line, rows, detail):
    from dataclasses import replace

    from .lines import Fact
    return replace(line, facts=tuple(Fact(r["key"], r["kind"], r["value"], tuple(r["readings"]), detail if r["kind"] in ("number", "digits") else "", tuple(r.get("wrong", ()))) for r in rows))
