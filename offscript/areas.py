"""What published research lists as hard for a voice, so the ideas we test cover it area by area.

The papers name the kinds of text. The examples and the words about what goes wrong in India are ours, and only show what is meant.
A few areas are in no paper on the list. We added those because people in India write that way, and they say so.
Nothing here says that a voice gets an area wrong. That is for the tests to find out.
"""

PAPERS = {
    "polynorm": {"id": "2511.03080", "title": "PolyNorm: Few-Shot LLM-Based Text Normalization for Text-to-Speech"},
    "indicoov": {"id": "2407.13435", "title": "Enhancing Out-of-Vocabulary Performance of Indian TTS Systems for Practical Applications"},
    "emergent": {"id": "2505.23009", "title": "EmergentTTS-Eval"},
}
_ROWS = (   # id, name, paper, what may go wrong, an example of two ways to write one thing
    ("number", "Whole numbers", "polynorm", "Grouping in lakhs, or digits said one by one", "1200 / 1,200"),
    ("decimal", "Decimals", "polynorm", "The point is lost, or read as something else", "3.50 / 3.5"),
    ("fraction", "Fractions", "polynorm", "Read as a date or as two numbers", "2/5 / two fifths"),
    ("ordinal", "Ordinals", "polynorm", "The ending is spelled out", "4th / fourth"),
    ("date", "Dates", "polynorm", "Day and month are swapped, or a short month is spelled out", "6/11/2026 / 6 November 2026"),
    ("time", "Times", "polynorm", "The half of the day or the minutes are lost", "19:45 / 7:45 PM"),
    ("money", "Money", "polynorm", "The currency is said twice, or in the wrong place", "INR 640 / ₹640"),
    ("currency", "Currency signs", "polynorm", "The sign is left out, or read as other money. Name the language that uses it", "৳640 / 640 taka"),
    ("unit", "Units and measures", "polynorm", "A short unit is spelled out", "40 kmph / 40 kilometres per hour"),
    ("phone", "Phone numbers", "polynorm", "Digits are grouped into one large number", "90000 12345 / 9000012345"),
    ("percent", "Signs and percentages", "polynorm", "A sign is left out", "12 % / 12 percent"),
    ("maths", "Sums", "polynorm", "Plus, minus or equals are left out", "4 + 3 / 4 plus 3"),
    ("score", "Scores", "polynorm", "Read as a date, a fraction or a sum", "3-1 / 3 to 1"),
    ("range", "Ranges", "polynorm", "The hyphen is read as minus, or lost", "20-25 / 20 to 25"),
    ("roman", "Roman numerals", "polynorm", "Read as letters", "Part III / Part 3"),
    ("short", "Short forms and titles", "polynorm", "Read letter by letter", "Prof. / Professor"),
    ("version", "Version and serial numbers", "polynorm", "The dots are read as decimals", "v2 / version 2"),
    ("vehicle", "Number plates and product codes", "polynorm", "Letters run together as a word", "DL 8C / DL8C"),
    ("address", "Addresses", "polynorm", "Short forms for flat, floor and road", "Flat No 7 / Flat number 7"),
    ("legal", "Sections and clauses", "polynorm", "The section sign or the short form is left out", "Sec. 80 / Section 80"),
    ("acronym", "Acronyms", "indicoov", "Said as one word, or the other way round", "G.S.T. / GST"),
    ("scheme", "Government schemes and forms", "indicoov", "Mixed letters and numbers", "Form-16 / Form 16"),
    ("place", "Places and directions", "indicoov", "Short forms on signs", "2nd Cross / Second Cross"),
    ("mixed", "English inside an Indian sentence", "indicoov", "Said in the wrong language, or the case of the letters matters", "OK / ok"),
    ("ending", "Endings joined to a word or number", "indicoov", "The part before the ending is read in another way", "name the language and use its endings"),
)
_OURS = (   # the same, for areas that none of these papers names
    ("sacred", "Religious signs", None, "The sign is left out. Name the language, except for ॐ", "ॐ शांति / ओम शांति"),
    ("medical", "Medical words", None, "A small change makes it another illness or drug", "HYPOGLYCEMIA / hypoglycemia"),
    ("verse", "Chapter and verse", None, "Read as a time or a decimal. Write the name of the book first, on both sides", "Gita 2.47 / Gita chapter 2 verse 47"),
)
_area = lambda row: {"id": row[0], "title": row[1], "paper": PAPERS.get(row[2]), "risk": row[3], "example": row[4]}
AREAS = {row[0]: _area(row) for row in _ROWS}       # what research lists
EVERY = {**AREAS, **{row[0]: _area(row) for row in _OURS}}


def choose(count, covered=None, wanted=""):
    """The areas to write about next: the one a person asked for, else those with the fewest ideas so far, in the order above."""
    if wanted in EVERY:
        return [wanted]
    covered = covered or {}
    return sorted(EVERY, key=lambda name: covered.get(name, 0))[:count]
