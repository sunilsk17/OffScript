"""Test lines and the facts that must survive in each one."""

import json
import re
from dataclasses import dataclass, field, replace
from pathlib import Path

NUMBER = {"amount_inr", "volume_ml", "number", "percent", "quantity", "rate_decimal"}
DIGITS = {"digit_string"}
KEEP = {"must_keep"}
READING = {
    "date_dmy", "time_24h", "time_12h", "time", "name", "dose_schedule", "count_per_day",
    "insulin_units", "alnum_string", "initialism", "acronym_word", "expansion", "upi_id",
    "email", "address_number", "spoken_form", "date", "phrase",
}
NUMERAL = re.compile(r"\d+(?:,\d+)*(?:\.\d+)?")


@dataclass(frozen=True)
class Fact:
    key: str
    kind: str          # number, digits, keep, reading, or ear (only a person can judge it)
    value: str
    readings: tuple = ()
    written: str = ""  # how it appears in the line
    wrong: tuple = ()  # words that show it was read as something else, such as the other months


@dataclass(frozen=True)
class Line:
    id: str
    language: str
    text: str
    facts: tuple = ()
    feelings: tuple = ()
    checked: bool = False  # has a native speaker approved it?
    tags: tuple = field(default=())

    def cut(self, text):
        """The same line with words removed. Facts that are gone are dropped."""
        return replace(self, text=text, facts=tuple(f for f in self.facts if f.written and _spot(f.written).search(text)))

    def spelled_out(self):
        """The line with each number written in words, or None if we have no wording."""
        text, changed = self.text, False
        for fact in self.facts:
            if fact.kind in ("number", "digits") and fact.written and fact.readings:
                text, changed = _spot(fact.written).sub(lambda _: fact.readings[0], text, count=1), True
        return replace(self, text=text) if changed else None


def _spot(written):
    """Finds a detail in a line. A number has to match whole: the 5 in 15 is not a 5."""
    before = r"(?<![\d.,])" if written[0].isdigit() else ""
    after = r"(?!\d|[.,]\d)" if written[-1].isdigit() else ""
    return re.compile(before + re.escape(written) + after)


def _kind(raw):
    for name, group in (("number", NUMBER), ("digits", DIGITS), ("keep", KEEP), ("reading", READING)):
        if raw == name or raw in group:
            return name
    return "ear"


def _readings(raw):
    out = []
    for item in raw:
        if item.startswith("RULE:"):
            continue
        out += [re.sub(r"\((.*?)\)", r"\1", item), re.sub(r"\s*\(.*?\)\s*", " ", item)] if "(" in item else [item]
    return tuple(dict.fromkeys(out))


def _written(text, kind, value, readings):
    if kind in ("number", "digits"):
        for match in NUMERAL.finditer(text):
            if "".join(str(int(c)) if c.isdigit() else c for c in match.group().replace(",", "")) == value.replace(",", ""):
                start = match.start() - 1
                return text[start:match.end()] if start >= 0 and text[start] == "₹" else match.group()
    if value in text:
        return value
    return next((r for r in readings if r in text), "")


def parse(raw):
    facts = []
    for fact in raw.get("expected_facts", []):
        kind = _kind(fact["kind"])
        readings = _readings(raw.get("accepted_readings", {}).get(fact["key"], []))
        written = fact.get("written") or _written(raw["text"], kind, str(fact["value"]), readings)
        facts.append(Fact(fact["key"], kind, str(fact["value"]), readings, written))
    return Line(
        id=raw["id"], language=raw["language"], text=raw["text"], facts=tuple(facts),
        feelings=tuple(raw.get("suggested_feelings", ())), checked=not raw.get("needs_native_check", True),
    )


def load(paths, languages=None):
    found = {}
    for path in paths:
        for row in Path(path).expanduser().read_text(encoding="utf8").splitlines():
            if row.strip():
                line = parse(json.loads(row))
                if not languages or line.language in languages:
                    found[line.id] = line
    return list(found.values())
