"""Pharmacy and clinic calls for the "details" test, with awkward values. Used by run.py --topic pharma.

It only changes what the test says: the sentences and the values put into them. The checks are the usual ones. The sentences
are drafts that no native speaker has approved. Units (mg, ml, mcg) and medicine names are not checked by code.
"""

from offscript import details

FUZZ = {  # the first three are explored with, the last three are kept back to test a rule
    "date": ("01/02/2027", "12/08/2026", "03/11/2027", "10/12/2026", "05/06/2027", "11/01/2027"),        # day or month first?
    "clock": ("12:15 AM", "9:30 PM", "8:00 AM", "12:00 PM", "6:45 AM", "10:05 PM"),
    "railway": ("00:30", "20:00", "14:05", "22:00", "06:15", "18:45"),
    "dose": ("0.5 mg", "12.5 mg", "0.125 mg", "0.25 mg", "62.5 mcg", "2.5 ml"),
    "percent": ("0.9%", "0.05%", "2.5%", "0.5%", "7.5%", "0.025%"),
    "phone": ("90000 10800", "90000 40004", "90000 66066", "90000 33007", "90000 58012", "90000 20046"),
    "masked": ("XXXX0017", "XXXX4040", "XXXX1005", "XXXX7001", "XXXX0900", "XXXX3004"),
    "range": ("1-2", "4-6", "12-14", "2-3", "6-8", "15-30"),
    "minus": ("-20°C", "-2°C", "-70°C", "-8°C", "-15°C", "-5°C"),
}
CARRIERS = {
    "en-IN": ("Your pharmacy note for Paracetamol says [X].", "The doctor wrote [X] on your Metformin prescription.", "Please confirm [X] before taking Warfarin.", "The clinic record for your Insulin shows [X]."),
    "hi-IN": ("आपकी पैरासिटामोल की पर्ची पर [X] लिखा है।", "डॉक्टर ने मेटफॉर्मिन के पर्चे पर [X] लिखा है।", "वारफेरिन लेने से पहले कृपया [X] जाँच लें।", "आपके इंसुलिन के क्लिनिक रिकॉर्ड में [X] दर्ज है।"),
    "ta-IN": ("உங்கள் பாராசிட்டமால் மருந்துச் சீட்டில் [X] என்று உள்ளது.", "மெட்ஃபார்மின் பரிந்துரையில் மருத்துவர் [X] என்று எழுதியுள்ளார்.", "வார்ஃபரின் எடுப்பதற்கு முன் [X] என்பதைச் சரிபாருங்கள்.", "உங்கள் இன்சுலின் மருத்துவப் பதிவில் [X] என்று உள்ளது."),
    "te-IN": ("మీ పారాసిటమాల్ మందుల చీటీలో [X] అని ఉంది.", "మెట్‌ఫార్మిన్ ప్రిస్క్రిప్షన్‌లో డాక్టర్ [X] అని రాశారు.", "వార్ఫరిన్ వేసుకునే ముందు దయచేసి [X] సరిచూడండి.", "మీ ఇన్సులిన్ క్లినిక్ రికార్డులో [X] అని ఉంది."),
    "bn-IN": ("আপনার প্যারাসিটামলের প্রেসক্রিপশনে [X] লেখা আছে।", "ডাক্তার মেটফর্মিনের প্রেসক্রিপশনে [X] লিখেছেন।", "ওয়ারফারিন খাওয়ার আগে অনুগ্রহ করে [X] মিলিয়ে নিন।", "আপনার ইনসুলিনের ক্লিনিক রেকর্ডে [X] লেখা আছে।"),
}
BRIEF = ("We want to find what it misreads on pharmacy and clinic calls: doses, dosing times, expiry dates, storage temperatures and patient numbers. "
         "Write each sentence as a pharmacy or clinic would say it on a call, naming a common medicine.")


def apply():
    details.KINDS.pop("lakh", None)      # money is not part of this topic
    for kind, values in FUZZ.items():
        name, asks, _ = details.KINDS[kind]
        details.KINDS[kind] = (name, asks, values)
    details.CARRIERS.update(CARRIERS)
    details.Details.brief = lambda self: BRIEF
