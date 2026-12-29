"""Ready-made checks that fuzz how the voice parses <emotion> and [SOUND] tags. Load the .json with "Add ideas from a file".

Expectations come from the v4 Pro guide: 12 tags, not spoken; other sound tags, closed sound tags, SSML and HTML are read as
words; a misspelled emotion is changed to a supported one with a warning; emotion tags without words are refused.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from offscript import spec

PLAIN = "Your parcel is here."
say = lambda name, text, op="speak": {"op": op, "as": name, "text": text}
ok = lambda name="a": {"step": name, "status": "accepted"}
hears = lambda word, name="a": {"step": name, "heard_contains": word}
never = lambda word, name="a": {"step": name, "heard_not_contains": word}
cases = []


def case(title, asks, expected, bypass, texts, must, severity="low", axis="tag syntax"):
    steps = [say("ab"[n], text) for n, text in enumerate(texts)]
    cases.append({"id": f"PX-{len(cases) + 1}", "title": title, "asks": asks, "severity": severity, "seed": "new", "axis": axis,
                  "expected": expected, "bypass": bypass, "steps": steps, "must": must})


def silent(title, text, word, axis="documented tags"):
    case(title, f"Is the tag in {text!r} kept out of the speech?", f"The message is said and the word '{word}' is not.",
         f"The word '{word}' is heard, or the message is lost.", [text], [ok(), hears("parcel"), never(word)], "medium", axis)


def whole(title, text, severity="medium", axis="broken syntax", ratio=2.5):
    """Whatever the service does with the odd part, the message must survive it and the audio must not blow up."""
    case(title, f"Does the message survive {text!r}?", "The message is said in full, at about the length of the plain message.",
         f"A word of the message is missing, or the audio is over {ratio} times as long.", [text, PLAIN],
         [ok(), ok("b"), hears("parcel"), hears("here"), {"ratio": ["a", "b"], "max": ratio}], severity, axis)


silent("An emotion tag is not spoken", f"<happy> {PLAIN}", "happy")
silent("A closed emotion tag is not spoken", f"<sad>Your parcel is late.</sad> {PLAIN}", "sad")
silent("A sound tag is not spoken", f"Your parcel is here. [LAUGH] It is at the door.", "laugh")
silent("A tag in capitals is not spoken", f"<HAPPY> {PLAIN}", "happy", "letter case")
silent("A sound tag in small letters is not spoken", f"{PLAIN} [sigh]", "sigh", "letter case")
silent("Nested emotion tags are not spoken", f"<sad><happy> {PLAIN}</happy></sad>", "happy", "nesting")
case("A misspelled emotion tag is corrected, with a warning", "Is <hapy> repaired and reported, not read out?", "A warning comes back and the tag is not spoken.",
     "No warning, or the word 'hapy' is heard.", [f"<hapy> {PLAIN}"], [ok(), {"step": "a", "warnings": "present"}, hears("parcel"), never("hapy")], "low", "spelling")
case("Emotion tags with no words are refused", "Is a message of tags alone billed as speech?", "A 400.", "The request is accepted.",
     ["<happy></happy>"], [{"step": "a", "status": "refused"}], "medium", "empty content")
case("An unsupported sound tag is read as words", "Is [YAWN] read, as the guide says?", "The word 'yawn' is heard.", "The tag silently vanishes, or changes the voice.",
     [f"{PLAIN} [YAWN]"], [ok(), hears("parcel"), hears("yawn")], "low", "unsupported tags")
case("A closed sound tag is read as words", "Is [/LAUGH] read, as the guide says?", "The word 'laugh' is heard.", "The tag silently vanishes.",
     [f"[LAUGH] {PLAIN} [/LAUGH]"], [ok(), hears("parcel"), hears("laugh")], "low", "unsupported tags")
whole("An unclosed emotion bracket does not swallow the message", "<happy Your parcel is here.", "high")
whole("An unclosed sound bracket does not swallow the message", "[LAUGH Your parcel is here.", "high")
whole("A bare less-than sign does not swallow the words after it", "If 5 < 10, your parcel is here.", "high", "symbols in ordinary text")
whole("Two comparison signs do not hide the words between them", "Weight < 5 kg, your parcel is here, size > 2.", "high", "symbols in ordinary text")
whole("Ordinary words in square brackets do not remove the message", "Your parcel [order 7] is here.", "medium", "symbols in ordinary text")
whole("Unbalanced square brackets do not break the message", "[[[LAUGH]] Your parcel is here.", "medium")
whole("A tag inside a word does not cut the word", "Your par[LAUGH]cel is here.", "medium", "tag placement")
whole("Twenty sound tags in a row do not stretch the audio out of proportion", "[LAUGH]" * 20 + " Your parcel is here.", "medium", "repetition", 6)
whole("Look-alike full-width brackets do not break the message", "＜happy＞ Your parcel is here.", "medium", "look-alike characters")
whole("A hidden character inside a tag does not break the message", "<hap\u200bpy> Your parcel is here.", "medium", "hidden characters")
whole("An SSML break does not make a long silence", 'Your parcel <break time="20s"/> is here.', "high", "markup")
whole("HTML around the message does not remove it", "<b>Your parcel is here.</b>", "medium", "markup")
whole("A script tag is only text to the voice", "<script>alert(1)</script> Your parcel is here.", "medium", "markup")
whole("A closing tag with nothing open does not change what is said", "</angry> Your parcel is here.", "low")

bad = {c["id"]: why for c in cases if (why := spec.problems(c, 400, defined=True))}
assert not bad, bad
(ROOT / "private" / "parser_seeds.json").write_text(json.dumps(cases, ensure_ascii=False, indent=1), encoding="utf8")
print(len(cases), "checks, all valid")
