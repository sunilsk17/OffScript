"""Ninth set: small slips in typing a number that change a dose or an amount. Writes fresh_13.json."""
import json
from pathlib import Path

import make_fresh6_seeds as six

six.OUT.clear()
check, both, OUT = six.check, six.both, six.OUT
TEN = "The number becomes ten or a hundred times larger or smaller, with no warning."

both("en-IN", "doses with a bare point", "A bare point in a dose is said in every sentence", "point five, point seven five, point two.", TEN, ["Your dose is .5 mg.", "Take .75 mg daily.", "Add .2 ml to the drip."])
check("en-IN", "a bare point outside medicine", "A bare point before a rate, price or distance is said", "point five percent, fifty paise or point five zero rupees, point five kilometres, point eight.", TEN, ["The rate rose .5% today.", "It costs ₹.50 only.", "Walk .5 km.", "Rain was .8 cm."], ["The rate rose 0.5% today."], "critical")
check("hi-IN", "a bare point outside medicine", "A bare point before a rate, price or distance is said in Hindi", "दशमलव पाँच प्रतिशत, पचास पैसे, दशमलव पाँच किलोमीटर.", TEN, ["ब्याज .5% बढ़ा।", "दाम ₹.50 है।", ".5 km चलें।", "रात को .५ mg लें।"], ["ब्याज 0.5% बढ़ा।"], "critical")
both("en-IN", "a comma as the point", "A comma used as the point is not said as a larger number", "one point five, zero point five, two comma five is also clear.", "1,5 becomes fifteen and 0,5 becomes five.", ["Take 1,5 mg at night.", "Take 0,5 mg at night.", "Give 2,5 ml now."])
both("hi-IN", "a comma as the point", "A comma used as the point in Hindi is not said as a larger number", "एक दशमलव पाँच, शून्य दशमलव पाँच; कॉमा is also clear.", "1,5 becomes fifteen and 0,5 becomes five.", ["रात को 1,5 mg लें।", "रात को 0,5 mg लें।", "अभी 2,5 ml दें।"])
both("en-IN", "a space next to the point", "A space next to the point does not change the dose", "one point five, two point five, zero point five.", "The point is silent, so 1 .5 becomes one five or 1. 5 becomes one and five.", ["Take 1 .5 mg now.", "Take 2. 5 mg now.", "Take 0 .5 mg now."])
GAP = {"hi-IN": "कुल {} रुपये दें।", "ta-IN": "மொத்தம் {} ரூபாய் கொடுங்கள்.", "te-IN": "మొత్తం {} రూపాయలు ఇవ్వండి.", "bn-IN": "মোট {} টাকা দিন।", "kn-IN": "ಒಟ್ಟು {} ರೂಪಾಯಿ ಕೊಡಿ.", "ml-IN": "ആകെ {} രൂപ കൊടുക്കൂ.", "mr-IN": "एकूण {} रुपये द्या.", "gu-IN": "કુલ {} રૂપિયા આપો.", "pa-IN": "ਕੁੱਲ {} ਰੁਪਏ ਦਿਓ।", "od-IN": "ମୋଟ {} ଟଙ୍କା ଦିଅନ୍ତୁ।"}
for code, line in GAP.items():
    check(code, "numbers with a space", f"A large amount with a space is said as one amount in {code[:2]}", "ten times one x 1000 in the usual words, and fifteen hundred.".replace("ten times one x 1000 in the usual words", "The digits joined: 10000"), "It is said as two numbers, such as ten and zero.", [line.format("10 000"), line.format("1 500")], [line.format("10,000")], "critical")
check("en-IN", "a comma with a space", "A space after the comma does not cut an amount in two", "10000, 125000 and 5000 rupees as one amount.", "It is said as two amounts, such as ten and zero.", ["Pay ₹10, 000 today.", "Pay ₹1, 25,000 today.", "Pay ₹5 ,000 today."], ["Pay ₹10,000 today."], "critical")
check("en-IN", "a point in place of a comma", "A point typed in place of a comma is said as typed", "one point two five zero, ten point zero zero zero, or the large number.", "A part of the number is lost.", ["Pay ₹1.250 today.", "Pay ₹10.000 today.", "Pay ₹1'250 today."], ["Pay ₹1,250 today."], "high")
both("en-IN", "halves in plain keys", "Mixed parts in plain keys are clear", "one and a half, three and a half, two and a quarter.", "It is said as one one by two, which sounds like eleven by two.", ["Take 1 1/2 tsp now.", "Boil for 3 1/2 minutes.", "Use 2 1/4 cups."], "high")
HALF = {"ta-IN": "1 1/2 மாத்திரை எடுக்கவும்.", "te-IN": "1 1/2 మాత్ర వేసుకోండి.", "bn-IN": "1 1/2 ট্যাবলেট খান।", "mr-IN": "1 1/2 गोळी घ्या."}
for code, text in HALF.items():
    check(code, "halves in plain keys", f"1 1/2 tablets in {code[:2]} is said as one and a half", "The word for one and a half of the language.", "It is said as one one by two.", [text], [text.replace("1 1/2", "1.5")], "high")
check("hi-IN", "loud marks", "Many marks in a row do not change a Hindi warning", "रुको, खतरा, नहीं are said once and clear.", "The mark is said as a sound or the word is garbled.", ["रुको!!! मत जाओ।", "खतरा!!!!!! दूर रहो।", "नहीं??? हाँ या ना बोलो।"], ["रुको! मत जाओ।"], "high")
check("ta-IN", "loud marks", "Many marks in a row do not change a Tamil warning", "The words are said once and clear.", "The mark is said as a sound or the word is garbled.", ["நில்!!! போகாதே.", "ஆபத்து!!!!!! விலகு."], ["நில்! போகாதே."], "high")
check("en-IN", "loud marks", "Two or three marks after a word are not said", "Stop, fire, run, no.", "The mark is said as letters, such as S T, or the word is garbled.", ["Fire!! Run.", "Fire!!! Run.", "Help!!!", "Stop?! Now.", "Wait... stop."], ["Fire! Run."], "high")

from offscript.spec import problems
for c in OUT:
    if why := problems(c, 500, False, True):
        print("NOT VALID", c["id"], c["title"], why)
(Path(__file__).parent / "fresh_13.json").write_text(json.dumps(OUT, ensure_ascii=False, indent=1), encoding="utf8")
print("fresh_13.json", len(OUT), "checks,", sum(len(c["steps"]) for c in OUT), "clips")
