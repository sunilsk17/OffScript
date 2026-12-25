"""Each language needs its numbers, its ways to say no, its own lines, and ordinary words left alone."""

from collections import defaultdict
from pathlib import Path

import pytest

from offscript import checks, facts
from offscript.languages import COUNTED, GLUED, LANGUAGES, SPELLINGS
from offscript.lines import Fact, Line, load

LINES = load(sorted(Path("lines").glob("*.jsonl")))
SPOKEN = {  # one row for each value, one column for each language, the way people say it
    9990: "తొమ్మిది వేల తొమ్మిది వందల తొంభై|ഒമ്പതിനായിരത്തി തൊള്ളായിരത്തി തൊണ്ണൂറ്|नऊ हजार नऊशे नव्वद|নয় হাজার নয়শো নব্বই|નવ હજાર નવસો નેવું|ਨੌਂ ਹਜ਼ਾਰ ਨੌਂ ਸੌ ਨੱਬੇ|ନଅ ହଜାର ନଅ ଶହ ନବେ",
    19069: "పంతొమ్మిది వేల అరవై తొమ్మిది|പത്തൊമ്പതിനായിരത്തി അറുപത്തിയൊമ്പത്|एकोणीस हजार एकोणसत्तर|উনিশ হাজার ঊনসত্তর|ઓગણીસ હજાર ઓગણસિત્તેર|ਉੱਨੀ ਹਜ਼ਾਰ ਉਨੱਤਰ|ଊଣେଇଶ ହଜାର ଅଣସ୍ତରି",
    105090: "లక్షా ఐదు వేల తొంభై|ഒരു ലക്ഷത്തി അയ്യായിരത്തി തൊണ്ണൂറ്|एक लाख पाच हजार नव्वद|এক লাখ পাঁচ হাজার নব্বই|એક લાખ પાંચ હજાર નેવું|ਇੱਕ ਲੱਖ ਪੰਜ ਹਜ਼ਾਰ ਨੱਬੇ|ଏକ ଲକ୍ଷ ପାଞ୍ଚ ହଜାର ନବେ",
    150: "నూటయాభై|നൂറ്റമ്പത്|दीडशे|দেড়শো|દોઢસો|ਡੇਢ ਸੌ|ଦେଢ଼ଶହ",
    350: "మూడొందల యాభై|മുന്നൂറ്റമ്പത്|साडेतीनशे|সাড়ে তিনশো|સાડા ત્રણસો|ਸਾਢੇ ਤਿੰਨ ਸੌ|ସାଢ଼େ ତିନି ଶହ",
    2.5: "రెండున్నర|രണ്ടര|अडीच|আড়াই|અઢી|ਢਾਈ|ଅଢ଼େଇ",
    7.5: "ఏడున్నర|ഏഴര|साडेसात|সাড়ে সাত|સાડા સાત|ਸਾਢੇ ਸੱਤ|ସାଢ଼େ ସାତ",
    8.05: "ఎనిమిది పాయింట్ సున్నా ఐదు|എട്ട് പോയിന്റ് പൂജ്യം അഞ്ച്|आठ पॉइंट शून्य पाच|আট পয়েন্ট শূন্য পাঁচ|આઠ પોઇન્ટ શૂન્ય પાંચ|ਅੱਠ ਪੁਆਇੰਟ ਜ਼ੀਰੋ ਪੰਜ|ଆଠ ପଏଣ୍ଟ ଶୂନ ପାଞ୍ଚ",
}


@pytest.mark.parametrize("value,said", [(value, said) for value, row in SPOKEN.items() for said in row.split("|")])
def test_amounts_as_people_say_them(value, said):
    assert facts.numbers(said) == [value]


@pytest.mark.parametrize("said", [
    "ఆరోగ్యం బాగుంది", "లక్ష్యం", "వందనం",                       # health, goal, greeting
    "അവൻ അവിടെ ആയിരുന്നു", "ശരി ആയിരിക്കും", "ഒന്നും വേണ്ട",         # was, will be, nothing
    "सातारा", "सवाल", "સવારે આવો", "એસી ચાલુ કરો",                  # a city, question, morning, the AC
    "আপনি জানি", "ਤੇਰਾ ਨਾਮ", "ਕਿਸੇ ਨੂੰ ਨਾ ਦੱਸੋ",                    # you, your name, do not tell anyone
])
def test_ordinary_words_are_not_numbers(said):
    assert facts.numbers(said) == []


def test_the_bengali_nine_is_also_the_word_for_not():
    assert facts.numbers("পনেরো, পঞ্চাশ নয়") == [15, 50]
    assert facts.numbers("দুই হাজার নয়শো") == [2900]
    assert facts.numbers("নয় দিন") == [9]


def test_no_spelling_means_two_numbers():
    meanings = defaultdict(set)
    for code, words in COUNTED.items():
        assert len(words.split()) == 100, code
        for value, forms in enumerate(words.split()):
            for word in facts._spellings(forms, SPELLINGS.get(code, [])):
                meanings[facts.bare(word)].add(value)
                assert facts.numbers(word) == [value], (code, word)
    assert not {word: values for word, values in meanings.items() if len(values) > 1}


def test_every_language_is_complete():
    assert set(LANGUAGES) == set(COUNTED) | set(GLUED) | {"en-IN"}
    for code, language in LANGUAGES.items():
        own = [line for line in LINES if line.language == code and line.facts]
        assert len(own) >= 8, code
        assert len(language.digits) == 10 and [facts.plain(d) for d in language.digits] == list("0123456789")
        assert any(line.language == code and not line.facts for line in LINES), f"{code} has no short line"


@pytest.mark.parametrize("line", [line for line in LINES if any(f.key.startswith("not") for f in line.facts)], ids=lambda line: line.id)
def test_a_lost_not_is_always_noticed(line):
    for fact in (f for f in line.facts if f.key.startswith("not")):
        word = [w for w in fact.value.split() if checks.NOT.fullmatch(facts.plain(w))][-1]
        heard = line.text.replace(fact.value, fact.value.replace(word, ""), 1)
        assert [f.severity for f in checks._meaning_flips(heard, line.text, line.text)] == ["S1"]


@pytest.mark.parametrize("language,code,heard,expected", [
    ("te-IN", "507208", "ఐదు సున్నా ఏడు రెండు సున్నా ఎనిమిది", "kept"),
    ("ml-IN", "406209", "ഫോർ സീറോ സിക്സ് ടു സീറോ നയൻ", "kept"),
    ("bn-IN", "407205", "চার শূন্য সাত দুই শূন্য ছয়", "changed"),
    ("gu-IN", "608305", "છ શૂન્ય આઠ ત્રણ શૂન્ય પાંચ", "kept"),
    ("pa-IN", "407208", "ਚਾਰ ਜ਼ੀਰੋ ਸੱਤ ਦੋ ਜ਼ੀਰੋ ਏਟਟ", "unclear"),   # a spelling we do not know is not a wrong code
])
def test_codes(language, code, heard, expected):
    line = next(x for x in LINES if x.language == language and any(f.value == code for f in x.facts))
    assert {r.key: r.status for r in facts.check(line, heard)}["code"] == expected


# Wrong amounts in Indian number words are caught by code, without asking Prism

AMOUNTS = [(line, fact, reading) for line in LINES for fact in line.facts for reading in fact.readings
           if fact.kind == "number" and "₹" in fact.written and line.language != "en-IN" and len(reading.split()) > 1
           and facts.numbers(reading) == [float(fact.value)] and not any(n.sure for n in facts.heard_numbers(reading))]


def amount(line, fact, said):
    return next(r for r in facts.check(line, line.text.replace(fact.written, said)) if r.key == fact.key)


def without_the_small_part(reading):
    """'nineteen thousand ninety rupees' without the 'ninety', or None if it is all one word."""
    words = reading.split()
    small = [i for i, word in enumerate(words) if facts.numbers(word) and 0 < facts.numbers(word)[0] < 100 and i and facts.is_number_word(words[i - 1])]
    return " ".join(words[:small[-1]] + words[small[-1] + 1:]) if small else None


def test_every_indian_language_has_an_amount_to_test():
    assert {line.language for line, _, reading in AMOUNTS if without_the_small_part(reading)} == set(LANGUAGES) - {"en-IN"}


def test_an_amount_that_lost_its_last_part_has_changed():
    for line, fact, reading in AMOUNTS:
        if said := without_the_small_part(reading):
            result = amount(line, fact, said)
            assert (result.status, result.by) == ("changed", "code") and float(result.heard) < float(fact.value), said


def test_a_misspelt_amount_is_never_called_wrong():
    """Drop or double any letter. A recogniser's slip must go to Prism, not become a bug."""
    for line, fact, reading in AMOUNTS:
        words = reading.split()
        for at, word in enumerate(words):
            for i in range(len(word)):
                for slip in (word[:i] + word[i + 1:], word[:i] + word[i] + word[i:]):
                    said = " ".join(words[:at] + [slip] + words[at + 1:])
                    assert amount(line, fact, said).status != "changed", said


@pytest.mark.parametrize("said", ["सात", "साठे सात", "सात अज्ञात"])
def test_a_number_beside_something_unread_is_not_certain(said):
    line = Line("x", "hi-IN", "सिरप 7.5 दीजिए", (Fact("dose", "number", "7.5", (), "7.5"),))
    assert facts.check(line, f"सिरप {said} दीजिए")[0].status == "unclear"
