"""Test messages written by Sarvam 105B, in any of the languages we know.

The model writes the words. We put the amount in, so we always know the right answer. Code checks every message
before it is used. A person who speaks the language still has to approve them before a result is final.
"""

import json
import re
from pathlib import Path

from .languages import LANGUAGES

SITUATIONS = {
    "payment": ("Payment reminders", "a bank or lender reminding a customer about a payment"),
    "clinic": ("Clinic and pharmacy", "a clinic or pharmacy telling a patient about costs or bills"),
    "delivery": ("Orders and refunds", "a shop or delivery service talking about an order, a price or a refund"),
    "school": ("Fees and bills", "a school, landlord or electricity office asking for a fee or a bill"),
}
AMOUNT = "[AMOUNT]"
# We put the rupee sign in, so a message that also says "rupees" would say it twice.
RUPEES = re.compile("rupee|रुप|रूप[एय]|ரூபா|ರೂಪಾಯ|ರೂ\\.|రూపాయ|രൂപ|টাকা|રૂપિ|ਰੁਪ|ଟଙ୍କା", re.I)
READY = Path(__file__).resolve().parent.parent / "lines" / "messages.json"


def usable(text, language, amounts=1):
    """Right script, one place for the amount, no other number, and nothing that looks like a direction."""
    text = " ".join(str(text).replace("₹" + AMOUNT, AMOUNT).replace("₹ " + AMOUNT, AMOUNT).split())
    rest = text.replace(AMOUNT, " ")
    letters = [c for c in rest if c.isalpha()]
    script = re.compile(f"[{LANGUAGES[language].letters}]")
    good = (text.count(AMOUNT) == amounts and 15 <= len(text) <= 160 and not re.search(r"\d", rest) and not set(rest) & set("<>[]{}₹")
            and not RUPEES.search(rest) and letters and sum(bool(script.match(c)) for c in letters) >= 0.7 * len(letters))
    return text.replace(AMOUNT, "{n}") if good else None


def rows(reply):
    """The JSON list in a model's answer. An answer that was cut off still gives its complete rows."""
    text = reply[reply.index("["):]
    try:
        found = json.loads(text[:text.rindex("]") + 1])
    except ValueError:
        found = []
        for piece in re.findall(r"\{(?:[^{}]|\{[^{}]*\})*\}", text):
            try:
                found.append(json.loads(piece))
            except ValueError:
                continue
    return [row for row in found if isinstance(row, dict)]


def ask(language, situation, count, avoid=()):
    name = LANGUAGES[language].name
    seen = "".join(f"\n- {text.replace('{n}', AMOUNT)}" for text in list(avoid)[:8])
    return (f"Write {count} short spoken messages in everyday {name}, in {name} script, that a phone system could read out. "
            f"Scene: {SITUATIONS[situation][1]}.\n"
            f"Each message is one natural sentence with {AMOUNT} exactly once where the money amount goes. Do not write a currency sign, the word for rupees, any digits, "
            "names of people or companies, threats or brackets. Make them clearly different from each other."
            + (f"\nDo not repeat these:{seen}" if seen else "")
            + f'\nAnswer with JSON only: [{{"say": "the {name} sentence", "english": "what it means in English"}}]')


def ask_endings(language):
    name = LANGUAGES[language].name
    return (f"Write 2 polite {name} sentences, in {name} script, that could end any phone message, such as asking people to call the office with questions. "
            f'No digits, names or brackets. Each 40 to 120 characters. Answer with JSON only: [{{"say": "...", "english": "..."}}]')


def write(think, language, situation, count, avoid=()):
    """Messages we can use, and how many were thrown away."""
    kept, thrown, taken = [], 0, set(avoid)
    for row in rows(think(ask(language, situation, count, avoid), 1800)):
        text = usable(row.get("say", ""), language)
        if text and text not in taken:
            taken.add(text)
            kept.append({"text": text, "english": str(row.get("english", ""))[:200].replace(AMOUNT, "{n}"), "by": "Sarvam 105B"})
        else:
            thrown += 1
    return kept[:count], thrown


def endings(think, language):
    out = []
    for row in rows(think(ask_endings(language), 700)):
        if text := usable(row.get("say", ""), language, amounts=0):
            out.append({"text": text, "english": str(row.get("english", ""))[:200]})
    return out


def ready_made(language, situation):
    """Messages Sarvam 105B wrote earlier, for runs without a key. Returns (to explore with, kept back, endings)."""
    book = json.loads(READY.read_text(encoding="utf8"))[language]
    found = [{**row, "by": "Sarvam 105B, earlier"} for row in book[situation]]
    return found[:3], found[3:7], book["endings"]
