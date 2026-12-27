"""A hearing test for our own listeners: do they notice mistakes that we put there on purpose?

Listeners fail in two ways. They hear a mistake that is not there, or they write down what should have been said and hide a real
one (arXiv 2608.10606). No list of findings shows how often that happens. So an older voice says short messages with one mistake that
we planted, and the same messages without it, and the usual checks judge both against the right text.

This tells us, for each language, how many mistakes we would catch and how often we would accuse a voice of nothing. It needs no
native speaker, because we know what was sent. What it cannot show is a word that is there but pronounced badly.
"""

import json
import random
import re

from . import examine
from .checks import S1, S2
from .examine import FAR
from .limits import READY, SETS
from .lines import parse
from .sarvam import ApiError, NoAccess
from .variants import Variant

PLANTED = {"amount": "Another amount", "code": "A code without its last digit", "not": "A \"not\" left out", "word": "A word left out"}
COST = 2.0      # rupees, about. The same for every run, so a small run cannot afford it
EACH = 2        # messages for each kind of mistake. Every one is said with it and without it


def messages(language, luck):
    """[(kind, right line, text with the mistake)]"""
    ready, out = json.loads(READY.read_text(encoding="utf8"))[language], []
    for kind in PLANTED:
        for row in luck.sample(ready[{"amount": "near", "word": "mix"}.get(kind, kind)], EACH):
            (a, b, _), code = luck.choice(SETS)
            put = lambda text, first, digits: text.replace("[A]", f"₹{first:,}").replace("[B]", f"₹{b:,}").replace("[CODE]", digits)
            text, facts = put(row["text"], a, code), []
            facts += [{"key": key, "kind": "number", "value": str(value)} for mark, key, value in (("[A]", "amount", a), ("[B]", "second amount", b)) if mark in row["text"]]
            facts += [{"key": "code", "kind": "digits", "value": code}] if "[CODE]" in row["text"] else []
            facts += [{"key": "not", "kind": "keep", "value": row["must"], "written": row["must"]}] if row.get("must") else []
            if kind == "word":
                words = text.split()
                gone = max(range(1, len(words) - 1), key=lambda n: sum(c.isalpha() for c in words[n]) * (not re.search(r"\d", words[n])), default=0)
                wrong = " ".join(words[:gone] + words[gone + 1:])
            else:
                wrong = {"amount": put(row["text"], b, code), "code": put(row["text"], a, code[:-1]), "not": text.replace(row.get("must", ""), "")}[kind]
            out.append((kind, parse({"id": "hearing", "language": language, "text": text, "expected_facts": facts}), " ".join(wrong.split())))
    return out


def test(lab, language, seed=0, control="control"):
    """Returns what was caught, or None when the older voice cannot speak here. Costs 16 short clips of the older voice."""
    rows, right, accused, alone = {kind: {"says": says, "of": 0, "caught": 0, "alone": 0} for kind, says in PLANTED.items()}, 0, 0, 0
    serious = lambda clip: any(f.severity in (S1, S2) for f in clip.flags)
    for number, (kind, line, wrong) in enumerate(messages(language, random.Random(seed))):
        for planted in (False, True):
            try:
                clip = lab.take_as(line, wrong if planted else line.text, Variant("plain", "plain", voice=control), FAR + 500 + number)
            except (ApiError, NoAccess):
                continue
            if clip.transcript is None:
                continue
            examine.fair(lab, clip)
            first = serious(clip) or bool(clip.overruled)
            if planted:
                row = rows[kind]
                row.update(of=row["of"] + 1, alone=row["alone"] + first, caught=row["caught"] + serious(clip))
            else:
                right, alone, accused = right + 1, alone + first, accused + serious(clip)
    if not right or not any(row["of"] for row in rows.values()):
        return None
    return {"language": language, "model": lab.voices[control].model, "rows": rows, "right": right, "accused": accused, "accused_alone": alone}


def in_words(found):
    caught, of = (sum(row[name] for row in found["rows"].values()) for name in ("caught", "of"))
    missed = [row["says"].lower() for row in found["rows"].values() if row["caught"] < row["of"]]
    return (f"We planted {of} mistakes, and our listeners caught {caught}. "
            f"They found fault with {found['accused']} of {found['right']} clean clips." + (f" They can miss: {', '.join(missed)}." if missed else ""))
