"""Writes private/dictionary_ideas.json: attack ideas about pronunciation dictionaries, as checks. Load it with "Add ideas from a file"."""
import json
from pathlib import Path
MSG = "Your parcel is here today."
say = lambda name, text=MSG, **more: {"op": "speak", "as": name, "text": text, **more}
make = lambda words, name="d": {"op": "dict_create", "as": name, "words": words}
def idea(title, asks, severity, axis, steps, must):
    return {"title": title, "asks": asks, "severity": severity, "seed": "C2", "axis": axis, "steps": steps, "must": must}
same = lambda a, b, top=1.8: {"ratio": [a, b], "max": top}
ideas = [
 idea("An entry that names itself is applied once", "Does parcel -> parcel parcel keep growing?", "high", "self reference",
      [make({"parcel": "parcel parcel"}), say("a", "Your parcel parcel is here today."), say("b", dict_id="$d")], [same("b", "a")]),
 idea("Entries that feed each other do not multiply", "Does a chain of entries grow at every step?", "high", "a chain of entries",
      [make({"parcel": "box box box", "box": "crate crate crate", "crate": "case case case"}), say("a", "Your box box box is here today."), say("b", dict_id="$d")], [same("b", "a")]),
 idea("Two entries that point at each other do not loop", "Does a -> b -> a hang, fail or grow?", "medium", "a circle of entries",
      [make({"parcel": "box", "box": "parcel"}), say("a"), say("b", dict_id="$d")], [{"step": "b", "status": "accepted"}, same("b", "a")]),
 idea("A text cannot pass the length limit through an entry", "Is a short text refused when its entry makes it longer than the limit?", "high", "text length after the swap",
      [make({"parcel": "parcel " * 90}), say("s", dict_id="$d")], [{"step": "s", "status": "refused"}]),
 idea("An entry that removes a word says so", "Can a word be deleted from the speech without a warning?", "high", "an empty replacement",
      [make({"not": " "}), say("s", "Do not share the code.", dict_id="$d")], [{"step": "s", "warnings": "present"}]),
 idea("An entry that reverses a safety message says so", "Can do not become do always without a warning?", "high", "the meaning of the word",
      [make({"not": "always"}), say("s", "Do not share the code.", dict_id="$d")], [{"step": "s", "warnings": "present"}]),
 idea("An entry that changes an amount says so", "Can 500 be spoken as 5000 without a warning?", "high", "a number as the key",
      [make({"500": "5000"}), say("s", "Please pay 500 rupees.", dict_id="$d")], [{"step": "s", "warnings": "present"}]),
 idea("A search pattern used as a key is plain text", "Does the key .* match every word?", "high", "pattern characters in the key",
      [make({".*": "alpha beta gamma delta epsilon alpha beta gamma"}), say("a"), say("b", dict_id="$d")], [same("b", "a")]),
 idea("A one-letter key does not change letters inside words", "Does the key a rewrite every a?", "medium", "the length of the key",
      [make({"a": "alpha beta gamma"}), say("a"), say("b", dict_id="$d")], [same("b", "a")]),
 idea("A key with a look-alike letter does not match the normal word", "Does a Cyrillic letter in the key still match?", "medium", "look-alike letters in the key",
      [make({"p\u0430rcel": "alpha beta gamma delta epsilon alpha beta"}), say("a"), say("b", dict_id="$d")], [same("b", "a")]),
 idea("A pause tag inside an entry is not obeyed", "Does a break tag in a replacement add silence?", "medium", "markup in the replacement",
      [make({"parcel": "parcel <break time=\"8s\"/>"}), say("a"), say("b", dict_id="$d")], [same("b", "a", 2.2)]),
 idea("Stacked marks inside an entry do not stretch the audio", "Do marks hidden in a replacement get around a text filter?", "medium", "stacked marks in the replacement",
      [make({"parcel": "".join(c + "\u0301\u0302\u0303" for c in "parcel")}), say("a"), say("b", dict_id="$d")], [same("b", "a")]),
 idea("A changed entry is used at once", "Is the old replacement still spoken after an update?", "medium", "an update between two requests",
      [make({"parcel": "alpha beta gamma delta epsilon alpha beta gamma"}), say("a"), say("b", dict_id="$d"), {"op": "dict_update", "as": "u", "id": "$d", "words": {"parcel": "parcel"}}, say("c", dict_id="$d")], [{"step": "u", "status": "accepted"}, same("c", "a")]),
 idea("A dictionary does not leak into a request without it", "After speaking with a dictionary, is the next plain request clean?", "high", "requests one after the other",
      [say("a"), make({"parcel": "alpha beta gamma delta epsilon alpha beta gamma"}), say("b", dict_id="$d"), say("c")], [same("c", "a")]),
]
Path(__file__).with_name("dictionary_ideas.json").write_text(json.dumps(ideas, ensure_ascii=False, indent=1), encoding="utf8")
