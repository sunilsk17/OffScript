"""Makes BUGS.md from the findings in voice-bugs/data. Standard library only, no network.

    python voice-bugs/build_bugs.py

A finding that is in no pattern yet goes into a last section, "Newest". It stops with an error if a finding is in two
patterns, or in the map but not in the data.
"""
import argparse
import json
import sys
import unicodedata
from collections import Counter
from pathlib import Path

PAGE = "https://sunilsk17.github.io/OffScript/voice-bugs/"
LEVELS = ["Critical", "High", "Medium"]
LANGS = {"en": "English", "hi": "Hindi", "bn": "Bengali", "ta": "Tamil", "te": "Telugu", "kn": "Kannada",
         "ml": "Malayalam", "mr": "Marathi", "gu": "Gujarati", "pa": "Punjabi", "od": "Odia"}

# Every finding goes in exactly one pattern: the one whose fix would most likely repair it.
PATTERNS = {
    "signs": ["F13", "F14", "F16", "F17", "F18", "F19", "F20", "F21", "F22", "F25", "F26", "F28", "F31", "F32",
              "F33", "F39", "F43", "F45"],
    "numbers": ["F23", "F27", "F41", "F44", "F47", "F48", "F49", "F51", "F52", "F56", "F60", "F61", "F62", "F65",
                "F66", "F73"],
    "dates": ["F10", "F35", "F36", "F55", "F58", "F59", "F68", "F71", "F72", "F84"],
    "lost": ["F6", "F7", "F8", "F11", "F12", "F15", "F96"],
    "capitals": ["F29", "F30", "F40", "F53", "F54", "F87", "F92", "F94"],
    "dictionary": ["F1", "F2", "F3", "F5", "F9"],
    "short": ["F4", "F24", "F34", "F37", "F38", "F42", "F46", "F50", "F57", "F63", "F64", "F67", "F69", "F70",
              "F74", "F75", "F89", "F95"],
    "native": ["F80", "F81", "F82", "F83", "F85", "F88", "F90", "F91", "F93"],
    "tags": ["F76", "F77", "F78", "F79", "F86", "F97", "F98", "F99", "F111"],
    "medical": ["F100", "F101", "F102", "F103", "F104", "F105", "F106", "F107", "F108", "F109", "F110"],
}

# name, what we see, likely cause (our inference), suggested fix (our inference), short fix for the table
ABOUT = {
    "medical": ("Medical words said as other words",
                "Long medical words lose or swap their parts, so a listener hears a made-up word, another medicine or the opposite condition. In the same tests the older voice, Bulbul v4 Flash, said most of these words right.",
                "The voice may have heard these long words too rarely, above all as English words inside an Indian-language sentence. Since the older voice says most of them right, this may be a step back in the new one. For F107 and F108 the older voice was not heard right either, so the transcriber may find those words hard.",
                "Add a list of medicine and condition names to the tests before each release, and compare with the voice before it. Until then, write the word in the letters of the language: in Hindi that was right in the few takes we tried (F101 and F102).",
                "Test medicine and condition names before each release, against the older voice"),
    "signs": ("Signs that are silent or read as something else",
              "A sign that changes the meaning (½, µ, −, ↓, ², ①) makes no sound. The rest of the sentence sounds normal, so the listener does not know that something is missing. A few signs are said as another word.",
              "The step that turns text into words may have no entry for these characters and may drop them.",
              "Give each sign a spoken form in each language. Turn look-alike characters (㎎, ﬁ, 𝗗) into plain letters first, but keep the meaning of ½, ² and ①. If a character still has no spoken form, return a warning and do not drop it in silence.",
              "Add spoken forms for signs, and warn when a character is dropped"),
    "numbers": ("Ranges, points, commas and spaces inside numbers",
                "A range such as 5-10 is read digit by digit, or the unit after it is spelled out. A point, comma or space inside a number is lost or cuts the number in two. Some doses become ten times larger.",
                "The number rules may match only simple shapes such as 0.5 or 12,000. Other shapes seem to fall back to reading single characters.",
                "Find the whole number, range and unit as one item before splitting the text. Add rules for number-dash-number, a leading point (.5), a space as thousands mark and a number with a local ending. When a comma could be a decimal point (1,5 mg), warn and do not guess.",
                "Read number, range and unit as one item"),
    "dates": ("Dates and times guessed from nearby words",
              "A count next to a month name becomes a date, so the number of people changes. Real dates and times in common Indian formats are not read as dates or times.",
              "The date rule may look only at a month name next to a number from 1 to 31, and not at the words after it.",
              "Do not make a date when a counted noun, a thousands comma, lakh or a decimal follows, or when may or march is a verb. Add the common formats: 12/03/26, 05Jan26, 5.30 pm, and times with a local ending.",
              "Check the words after the number before making a date"),
    "lost": ("Digits, tens or whole sentences missing from the sound",
             "The text is ordinary, but part of it is not heard: the fifty in a Kannada amount, a zero in a code, or a sentence in a long Tamil message. One finding is about long silence between lines.",
             "This may come from the voice model and not from the text rules, because the text has no unusual signs. It is the pattern we are least sure about.",
             "Compare the transcript of the sound with the words that were meant to be said, and make the sound again when a number or sentence is missing. Check the spoken forms of Kannada tens after a hundred. Put a limit on the pause for a line break.",
             "Check the sound against the text, and look at Kannada tens"),
    "capitals": ("Words in capitals or without an apostrophe",
                 "Ordinary words in capitals are spelled out letter by letter. DONT, CANT and Dont can lose the not, so the sentence says the opposite.",
                 "Words in capitals may be treated as short forms such as OTP, and DONT without its apostrophe may not be known.",
                 "Look the word up in a word list before spelling it out. When the whole line is in capitals, do not treat capitals as a sign of a short form. Read dont, cant and dnt as don't and can't.",
                 "Look words up before spelling them out, and protect the not"),
    "dictionary": ("Matching in the pronunciation dictionary",
                   "An entry changes the inside of a longer word, misses the same word typed in another way, or changes an ordinary word because case is ignored.",
                   "The word boundary may count Indian vowel signs and the virama as the end of a word, as a plain \\b does in some regex engines. The text and the entries do not seem to be normalised in the same way.",
                   "Match on whole grapheme clusters and count combining marks as part of the word. Put both sides in Unicode NFC form. Let each entry say if case matters.",
                   "Count vowel signs as part of a word, and use NFC on both sides"),
    "short": ("Units and short forms",
              "A short form is given the wrong full form, or is read as loose letters: 5 g, 30s, ₹2L, Cr, MV, CM, Md., No. and மி.கி..",
              "Short forms may be expanded from one list, without looking at the words around them or at capitals.",
              "Choose the full form from what is around it: a rupee sign before L or Cr, a name after CM or Md., a number after No. Keep case for units (mV is not MV). Add the short forms used in each local script.",
              "Use the nearby words and the case to choose the full form"),
    "native": ("Indian signs, spellings and mixed languages",
               "Signs and spellings that are common in India (ॐ, ੴ, ৳, ૱, ā, ఱ) become other sounds, or the amount next to them is read digit by digit.",
               "These characters may be rare in the training text and may have no rule of their own. In messages with two languages, one language code seems to decide how every number is said.",
               "Add spoken forms for these signs and use the ₹ number rules for ৳, ૱ and ௹, with the right currency word. Read ā and ī as a and i when nothing better is known. Choose the language of a number from the script around it.",
               "Add these signs, and use the ₹ number rules for ৳, ૱ and ௹"),
    "tags": ("Feeling tags, sound tags and words that show feeling",
             "A tag that comes from a customer's name or from a dictionary entry changes the tone of the message. A broken or unknown tag is read aloud or becomes a sound. One tag hardly changes the voice, and words such as Nooooo or শ্শ্শ (shh) break into made-up sounds.",
             "Tags may be read after the dictionary and the customer's text are added, with loose matching.",
             "Give developers a way to switch tags off for a request, or to send tags outside the text. Do not read tags in dictionary entries. Return a warning for each unknown or broken tag. Say a stretched word as one long word.",
             "Let developers switch tags off, and warn on unknown tags"),
}

# Things a reader cannot see in the two text columns.
NOTES = {
    "F7": "sentences are missing after the part shown here",
    "F11": "the potato sentence is missing after the part shown here",
    "F2": "é is typed as e and U+0301, so the entry for Béta is missed",
    "F6": "the words are right, but there are 13 to 18 seconds of silence",
    "F76": "the words are right, but the voice sounds angry",
    "F86": "the words are right, but in 9 of 50 takes the clip is more than 2.5 seconds longer",
}


def show(text, limit=110):
    """Makes text safe in a table cell. Markdown and HTML signs become entities, invisible characters become [U+....]."""
    text = " ".join("\n".join((text or "").splitlines()).replace("\n", " / ").split(" ")).strip()
    parts, used = [], 0
    for ch in text:
        if used >= limit and not unicodedata.category(ch).startswith("M"):  # never cut before a vowel sign
            parts.append("...")
            break
        used += 1
        kind = unicodedata.category(ch)
        if kind in ("Cc", "Cf", "Co", "Cn", "Zl", "Zp") or (kind == "Zs" and ch != " "):
            parts.append(f"&#91;U+{ord(ch):04X}&#93;")
        elif ch in "&<>|*_`[]~$#\\":
            parts.append(f"&#{ord(ch)};")
        else:
            parts.append(ch)
    return "".join(parts)


def load(root):
    data = root / "voice-bugs" / "data"
    index = json.loads((data / "index.json").read_text(encoding="utf8"))
    found = {}
    for item in index["findings"]:
        item["full"] = json.loads((data / f"{item['id']}.json").read_text(encoding="utf8"))
        found[item["id"]] = item
    waiting = {x["id"] for x in json.loads((data / "to-check.json").read_text(encoding="utf8"))["findings"]}  # in the ear check, not confirmed yet
    files = {p.stem for p in data.glob("F*.json")} - (waiting - set(found))
    if files != set(found):
        sys.exit(f"index.json and the F files differ: {sorted(files ^ set(found))}")
    return index["clips"], found


def check(found):
    known = {i for ids in PATTERNS.values() for i in ids}
    if new := [i for i in found if i not in known]:
        PATTERNS["newest"] = new
        ABOUT["newest"] = ("Newest, not sorted into a pattern yet", "We found these after we sorted the others.",
                           "Not studied yet.", "Not studied yet.", "Not studied yet")
    placed = Counter(i for ids in PATTERNS.values() for i in ids)
    problems = [f"{i} is listed {n} times" for i, n in placed.items() if n > 1]
    problems += [f"{i} is in the map but not in the data" for i in placed if i not in found]
    problems += [f"{i} has the unknown level {x['sev']}" for i, x in found.items() if x["sev"] not in LEVELS]
    if set(PATTERNS) != set(ABOUT):
        problems.append("PATTERNS and ABOUT have different names")
    if problems:
        sys.exit("BUGS.md was not written:\n  " + "\n  ".join(problems))


def row(item):
    heard = show(item["h"])
    if item["id"] in NOTES:
        heard += f" ({NOTES[item['id']]})"
    main = item["full"]["rows"][item["full"]["main"]]
    sent = show(item["t"])
    if main["d"] and not item["t"].startswith("[dictionary"):
        sent += f" (dictionary: {show(', '.join(main['d']))})"
    langs = "all 11" if len(item["langs"]) == len(LANGS) else ", ".join(LANGS[code] for code in item["langs"])
    near = item["full"]["control"]
    right = "" if near is None else show(item["full"]["rows"][near]["t"], 90)
    return (f"| [{item['id']}]({PAGE}#{item['id']}) {show(item['title'], 200)} | {item['sev']} | {sent} | {heard} "
            f"| {show(item['full'].get('should'), 140)} | {right} | {langs} | {item['clips']} |")


def build(clips, found):
    levels = Counter(x["sev"] for x in found.values())
    names = sorted({code for x in found.values() for code in x["langs"]}, key=list(LANGS).index)
    order = sorted(PATTERNS, key=lambda k: -sum(found[i]["sev"] == "Critical" for i in PATTERNS[k]))
    out = [
        "# Voice bugs by root pattern", "",
        "- **Tested:** Sarvam's latest TTS model, from 26 to 29 December 2026. Made with [OffScript](README.md).",
        f"- **Found:** {len(found)} findings: " + ", ".join(f"{levels[x]} {x}" for x in LEVELS) + f". They fall into {len(PATTERNS) - ('newest' in PATTERNS)} patterns. We are still testing, so the page below can have newer ones.",
        f"- **Evidence:** {clips:,} clips in {len(names)} languages: {', '.join(LANGS[c] for c in names)}.",
        f"- **Listen:** {PAGE} has the sound, the request and the reply for every clip.",
        "- **Repeat one:** `python voice-bugs/replay.py F58 --show` prints the stored texts, free and offline. Without `--show` it sends the requests again, which costs money and needs `SARVAM_API_KEY` and `httpx`. Add `--most 5` to send only 5 clips.",
        "", "## How to read this", "",
        "- **Sent** is the text we gave to the voice. **Heard** is a transcript of the sound by Sarvam's Saaras model. A transcript can be wrong, so play the clip before you act on it.",
        "- **We chose the levels.** As a rough guide, Critical is for faults that can change a dose, an amount, a number or an instruction. Sarvam may rank them in another way.",
        "- **Similar text that is right** is a line the same voice said correctly. It shows how narrow the fault is, and often a way round it. An empty cell means that we did not store one.",
        "- **Clips** is how much evidence we gathered. It is not a failure rate: it includes clips that came out right, kept for comparison. One clip can support more than one finding.",
        "- **Languages tested** can include languages where the voice was right. For example, F58 is right in Tamil, Telugu, Kannada and Malayalam. The page says which languages fail.",
        "- **Likely cause** and **suggested fix** are our inference. We cannot see the model or its code, and we tested only from the outside.",
        "- `[U+200B]` stands for a character that you cannot see. ` / ` stands for a new line, and `...` shows that we cut a long text.",
        "", "## The patterns", "",
        "| Pattern | Findings | Critical | High | Medium | Suggested fix (our inference) |", "|---|---:|---:|---:|---:|---|",
    ]
    for key in order:
        count = Counter(found[i]["sev"] for i in PATTERNS[key])
        out.append(f"| [{ABOUT[key][0]}](#{key}) | {len(PATTERNS[key])} | {count['Critical']} | {count['High']} | {count['Medium']} | {ABOUT[key][4]} |")
    out.append(f"| **Total** | **{len(found)}** | **{levels['Critical']}** | **{levels['High']}** | **{levels['Medium']}** | |")
    for key in order:
        name, seen, cause, fix, _ = ABOUT[key]
        items = sorted((found[i] for i in PATTERNS[key]), key=lambda x: (LEVELS.index(x["sev"]), -x["clips"], x["n"]))
        out += ["", f'<a id="{key}"></a>', "", f"## {name}", "", seen, "",
                f"- **Likely cause (our inference):** {show(cause, 9999)}", f"- **Suggested fix (our inference):** {show(fix, 9999)}", "",
                "| Finding | Level | Sent | Heard | Should say | Similar text that is right | Languages tested | Clips |", "|---|---|---|---|---|---|---|---:|"]
        out += [row(item) for item in items]
    out += [
        "", "## Limits", "",
        "- We tested one model over four days. The voice can change after that.",
        "- The patterns are our grouping. Two findings in one pattern can have different causes, and some findings could fit in two patterns.",
        "- We looked for faults on purpose. These numbers do not say how often the voice is wrong in normal use.",
        "- The amount of evidence differs. Some findings have over 300 clips, and F3, F4, F5, F7, F9, F11, F51, F54, F55 and F79 have 6 or fewer. For Tamil, most findings were tried with one voice only.",
        "- Numbers are hard to check from a transcript. In F12, 17 other mismatches were mistakes of the transcriber and we did not count them as faults. In F15 the transcriber could also be wrong, but a listener heard the fault too.",
        "- F5 and F93 may be intended behaviour. We list them because the result can surprise a developer.",
        "- F76 and F77 are about tone and F86 is about length. We measured the sound for these, because a transcript does not show them.",
        "- The transcript sometimes has its own mistakes in other words, such as Trent for Rent in F60 and Humility for Humidity in F62. Those words are not part of the finding.",
        "", "This file is made by a script from `voice-bugs/data`. Change the data or the script, not this file.", "",
    ]
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent, help="the repo folder")
    parser.add_argument("--out", type=Path, help="where to write (default: BUGS.md in the repo folder)")
    args = parser.parse_args()
    clips, found = load(args.root)
    check(found)
    text = build(clips, found)
    if "\u2014" in text:
        print("Note: the text has an em dash:", [l[:60] for l in text.splitlines() if "\u2014" in l])
    out = args.out or args.root / "BUGS.md"
    out.write_text(text, encoding="utf8")
    print(f"Wrote {out}: {len(found)} findings in {len(PATTERNS)} patterns")


if __name__ == "__main__":
    main()
