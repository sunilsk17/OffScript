"""New test lines from Sarvam 105B.

We choose the number, so we always know the right answer. The model only writes the sentence around it.
Every sentence is checked here, and the lines count as unapproved until a native speaker has read them.
"""

import random
import re

from .lines import parse

# name and script of each language the model may be asked for
LANGUAGES = {
    "bn-IN": ("Bengali", "\u0980-\u09ff"), "en-IN": ("English", "a-zA-Z"), "gu-IN": ("Gujarati", "\u0a80-\u0aff"),
    "hi-IN": ("Hindi", "\u0900-\u097f"), "kn-IN": ("Kannada", "\u0c80-\u0cff"), "ml-IN": ("Malayalam", "\u0d00-\u0d7f"),
    "mr-IN": ("Marathi", "\u0900-\u097f"), "od-IN": ("Odia", "\u0b00-\u0b7f"), "pa-IN": ("Punjabi", "\u0a00-\u0a7f"),
    "ta-IN": ("Tamil", "\u0b80-\u0bff"), "te-IN": ("Telugu", "\u0c00-\u0c7f"),
}
# what the number is, how it is written, and where someone would hear it
SCENES = (
    ("amount", "₹{}", (90, 119, 350, 1050, 4719, 9090, 19069), ("at a bank", "at a shop", "from a landlord")),
    ("dose", "{} ml", (5, 15, 50, 12, 20, 70), ("at a clinic", "from a nurse on the phone")),
    ("count", "{}", (13, 30, 17, 70, 40, 14), ("in a family call", "at a railway station")),
)


def prompt(language, count, written, number, place):
    name = LANGUAGES[language][0]
    return f"""Write {count} different everyday {name} sentences someone might hear {place}. Use {name} script and natural spoken {name}.
Each sentence must contain {written} written exactly like that, once, with no other number, and be under 100 characters.
Then write how the number {number} alone is said aloud, in {name} words only, without any unit.
Use no names of real people or companies, no threats, no scams, and no brackets.
Answer with exactly {count + 1} rows and nothing else. Start the last row with WORDS:"""


def _in_script(text, language, share=0.8):
    letters = [c for c in text if c.isalpha()]
    script = re.compile(f"[{LANGUAGES[language][1]}]")
    return bool(letters) and sum(bool(script.match(c)) for c in letters) >= share * len(letters)


def read(answer, language, written, taken=()):
    """Sentences and spoken words we can use from the model's answer, and how many rows were thrown away."""
    sentences, spoken, thrown = [], [], 0
    for row in (answer or "").splitlines():
        row = row.strip()
        if not row:
            continue
        if row.upper().startswith("WORDS:"):
            words = row[6:].strip(" .")
            if _in_script(words, language) and not re.search(r"\d", words):
                spoken.append(words)
            continue
        text = re.sub(r"^\d{1,2}[.)]\s+", "", row)
        rest = text.replace(written, "", 1)
        good = (8 <= len(text) <= 160 and written in text and not re.search(r"\d", rest) and not set(text) & set("<>[]{}")
                and _in_script(rest.replace("OTP", ""), language) and text not in taken and text not in sentences)
        if good:
            sentences.append(text)
        else:
            thrown += 1
    return sentences, spoken, thrown


def new_lines(lab, lines, findings, count, log=print, seed=0):
    rng = random.Random(f"{seed} {len(findings)} {len(lines)}")
    languages = [x for x in sorted({line.language for line in lines}) if x in LANGUAGES]
    failing = [f.line.language for f in findings if f.line.language in languages]
    rng.shuffle(languages)
    languages.sort(key=lambda x: -failing.count(x))         # ask more where something already failed
    kept, rejected, taken = [], 0, {line.text for line in lines}
    for at, language in enumerate(languages[:count]):
        want = count // len(languages) + (at < count % len(languages))
        got = 0
        for _ in range(2):                                  # ask once more if too little was usable
            if got >= want:
                break
            name, shape, values, places = rng.choice(SCENES)
            value = rng.choice(values)
            number = f"{value:,}"
            written = shape.format(number)
            answer = lab.think(prompt(language, want - got, written, number, rng.choice(places)))
            sentences, spoken, thrown = read(answer, language, written, taken)
            rejected += thrown
            for text in sentences[:want - got]:
                got += 1
                taken.add(text)
                kept.append(parse({
                    "id": f"new-{len(kept) + 1:02d}", "language": language, "text": text,
                    "expected_facts": [{"key": name, "kind": "number", "value": str(value), "written": number}],
                    "accepted_readings": {name: spoken},
                }))
    log(f"  ideas    {len(kept)} new lines kept, {rejected} rejected")
    return kept
