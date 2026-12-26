"""Blind listening for people anywhere. A pack is one file with the clips and nothing that hints at the answer.

It can ask three things. "Write": type the amount you hear, before any message is shown. Speech recognition can write down an
amount that was never said, so a person who types the same wrong amount is the best proof we can get. "Pair": which of two
clips is wrong. "Judge": does this one clip say what is written? Some clips have an answer we already know, so we can tell
who listened with care.

The answer key stays with whoever made the pack. Listeners send back a small file of votes. No server sees any of it.
"""

import base64
import hashlib
import json
import random
import re
import secrets
import unicodedata

from . import review
from .checks import S1, S2, doubt

REAL, PLAIN, KNOWN = 10, 3, 10     # pairs of each sort
KNOWN_RIGHT = 8                    # a listener needs this many
HEARD = 7                          # of 10 real pairs
CHOICES = ("first", "second", "same", "unsure")
QUESTION = "Which one sounds more upset?"
WRITE_BAD, WRITE_GOOD, LOOP_KNOWN = 5, 3, 5      # clips to type out, and pairs with a known answer, in a pack from the agent
WRITE = "Type the amount you hear, in figures."


class BadPack(Exception):
    pass


def _sound(data):
    return base64.b64encode(data).decode()


def make(real, plain, known=(), title="Listening test", language="", luck=None, question=QUESTION, same="About the same", write=()):
    """Each pair is (plain clip, clip that should sound more upset), as bytes. Returns the pack and its answer key."""
    luck = luck or random.SystemRandom()
    if not real:
        raise BadPack("There are no pairs to listen to.")
    trials, answers = [], {}
    for sound, value, suspect in write:
        code = secrets.token_hex(6)
        trials.append({"code": code, "kind": "write", "ask": WRITE, "clips": [_sound(sound)]})
        answers[code] = {"sort": "write", "value": value, "suspect": suspect}
    for sort, pairs in (("real", real), ("plain", plain), ("known", known)):
        for quiet, upset, *text in pairs:
            code, swap = secrets.token_hex(6), luck.random() < 0.5
            trials.append({"code": code, "clips": [_sound(x) for x in ((upset, quiet) if swap else (quiet, upset))]})
            if text:
                trials[-1]["text"] = text[0]    # what the message should say
            answers[code] = {"sort": sort, "upset": "" if sort == "plain" else "first" if swap else "second"}
    return _seal(trials, answers, luck, {"title": title, "language": language, "question": question, "same": same})


def _seal(trials, answers, luck, about):
    luck.shuffle(trials)
    pack = {"offscript": "listening pack", **about, "trials": trials}
    pack["id"] = hashlib.sha256("".join(t["code"] for t in trials).encode()).hexdigest()[:16]
    return pack, {"offscript": "answer key", "id": pack["id"], "title": about["title"], "language": about["language"], "answers": answers}


def from_proof(result, read, known=()):
    """Pairs from a finished proof: lines the rule called risky, against the ordinary name. `read` gets a clip's bytes."""
    if result.get("held") is None:
        raise BadPack("The proof did not finish, so there is nothing to listen to.")
    records = {tuple(r["where"]): [t["clip"] for t in r["takes"] if t["clip"]] for r in result["records"]}
    luck = random.Random(result["rule"]["fingerprint"])  # chosen by the lock, not by hand
    real, spare = [], []
    for row in result["rows"]:
        if row["predicted"]:
            ordinary, risky = list(records.get((row["line"], "ordinary"), [])), list(records.get((row["line"], row["kind"]), []))
            luck.shuffle(ordinary), luck.shuffle(risky)
            real += [(a, b, row["line"]) for a, b in zip(ordinary[:2], risky[:2])]
            if len(ordinary) >= 4:
                spare.append((ordinary[2], ordinary[3]))
    luck.shuffle(real), luck.shuffle(spare)
    # Different lines first, so ten pairs cover as many of them as they can.
    seen, spread = {}, []
    for pair in real:
        seen[pair[2]] = seen.get(pair[2], 0) + 1
        spread.append((seen[pair[2]], pair))
    chosen = [pair for _, pair in sorted(spread, key=lambda item: item[0])][:REAL]
    return make([(read(a), read(b)) for a, b, _ in chosen], [(read(a), read(b)) for a, b in spare[:PLAIN]],
                known, language=result["rule"]["language"])


def from_loop(explorer, entry, read, known=()):
    """Pairs from a rule the agent found: a take that went wrong beside one that did not."""
    real, plain = explorer.pairs(entry)
    clips = lambda pairs: [(read(a), read(b), text) for a, b, text in pairs]
    tone = "tone" in entry["check"]
    if not known and not tone and not entry["check"].startswith("feeling"):
        known = clips(_known(explorer))
    return make(clips(real), clips(plain), known, language=explorer.language, question=QUESTION if tone else "Which one does not say the message below correctly?",
                same="About the same" if tone else "Both are correct", write=[(read(name), value, bad) for name, value, bad in _to_write(explorer, entry)])


def _fine(clip):
    """A take that code itself found right. A guess by a model is not enough for a known answer."""
    return clip.facts and all(r.status == "kept" and r.by == "code" for r in clip.facts) and not doubt(clip) and not any(f.severity in (S1, S2) for f in clip.flags)


def _known(explorer):
    """Pairs with an answer we know, made from clips we already have: a right take, beside a right take of another amount."""
    luck, takes, out = random.Random(len(explorer.heard)), [clip for _, clip in explorer.heard if _fine(clip)], []
    luck.shuffle(takes)
    told = lambda clip: {f.key: f.value for f in clip.line.facts}
    while len(takes) > 1 and len(out) < LOOP_KNOWN:
        clip = takes.pop()
        other = next((c for c in takes if all(told(c).get(key) not in (None, value) for key, value in told(clip).items())), None)
        if other:
            takes.remove(other)
            out.append((clip.path.name, other.path.name, clip.line.text))
    return out


def _to_write(explorer, entry):
    """Clips to type out: takes where our listener heard a wrong amount, hidden among takes where it heard the right one."""
    key = entry["check"].partition("fact:")[2]

    def value(clip):
        """The amount, if it is the only figure in the message. With two, nobody could know which one to type."""
        fact, figures = next((f for f in clip.line.facts if f.key == key and f.kind == "number" and f.value.isdigit()), None), re.findall(r"\d[\d,.]*", clip.line.text)
        return fact.value if fact and len(clip.line.facts) == 1 and [amount(f.rstrip(".,")) for f in figures] == [fact.value] else None
    bad = {name for row in entry["rows"] if row["fails"] for name in row["bad"]} if key else ()
    takes = [clip for _, clip in explorer.heard if key and value(clip)]
    luck = random.Random(entry["rule"]["fingerprint"])
    wrong, right = [c for c in takes if c.path.name in bad], [c for c in takes if _fine(c)]
    pick = lambda clips, most, suspect: [(c.path.name, value(c), suspect) for c in luck.sample(clips, min(most, len(clips)))]
    return pick(wrong, WRITE_BAD, True) + pick(right, WRITE_GOOD, False) if wrong else []


def from_unsure(explorer, read):
    """The clips the machine could not decide about, hidden among clips it was sure of, for people who are not at this computer."""
    items = review.loop_queue(explorer)
    if not any(item["role"] == "unsure" for item in items):
        raise BadPack("The machine was sure about every clip, so there is nothing to ask.")
    trials, answers = [], {}
    for item in items:
        code, (ask, choices) = secrets.token_hex(6), review.QUESTIONS[item["question"]]
        trials.append({"code": code, "kind": "judge", "ask": ask, "choices": choices, "clips": [_sound(read(item["clip"]))],
                       **({"text": item["line"]} if item["question"] == "words" else {})})
        answers[code] = {**item, "sort": "judge", "choices": [value for value, _ in choices]}
    return _seal(trials, answers, random.SystemRandom(), {"title": "Listening test", "language": explorer.language, "question": "", "same": ""})


def amount(text):
    """The amount somebody typed, in the digits of any script. "" when it is not one plain amount, such as "1.25 lakh"."""
    plain = "".join(str(unicodedata.digit(c)) if unicodedata.digit(c, None) is not None else c for c in str(text)).lower()
    plain = re.sub(r"[\s,₹]|rupees|rs\.?|inr|/-", "", plain)
    found = re.fullmatch(r"0*([1-9]\d*)(\.0*)?", plain)
    return found[1] if found else ""


def _votes(key, sheet):
    if not isinstance(sheet, dict) or sheet.get("offscript") != "votes" or not isinstance(sheet.get("votes"), dict):
        raise BadPack("One of these files is not a votes file.")
    if sheet.get("id") != key["id"]:
        raise BadPack(f"The votes from {str(sheet.get('listener', 'someone'))[:40]} belong to another test.")
    def allowed(code, vote):
        about = key["answers"][code]
        return isinstance(vote, str) and (0 < len(vote) <= 60 if about["sort"] == "write" else vote in about.get("choices", CHOICES))
    if set(sheet["votes"]) != set(key["answers"]) or not all(allowed(*row) for row in sheet["votes"].items()):
        raise BadPack(f"The votes from {str(sheet.get('listener', 'someone'))[:40]} are not complete.")
    return sheet["votes"]


def results(key, sheets):
    """What people heard. Nothing is shown until two different people have finished."""
    if not isinstance(key, dict) or key.get("offscript") != "answer key":
        raise BadPack("That is not an answer key.")
    people = {}
    for sheet in sheets:
        votes, name = _votes(key, sheet), " ".join(str(sheet.get("listener", "")).split()).casefold()[:40]
        if not name or name in people:
            raise BadPack("Each votes file needs its own listener name.")
        people[name] = votes
    if len(people) < 2:
        raise BadPack("Results stay hidden until two people have sent their votes.")
    if any(a["sort"] == "judge" for a in key["answers"].values()):
        return _judged(key, people)
    sorts = {sort: [c for c, a in key["answers"].items() if a["sort"] == sort] for sort in ("real", "plain", "known")}
    rows = []
    for name, votes in people.items():
        hits = {sort: sum(votes[c] == key["answers"][c]["upset"] for c in sorts[sort]) for sort in ("real", "known")}
        passed = None if not sorts["known"] else hits["known"] * KNOWN >= KNOWN_RIGHT * len(sorts["known"])
        rows.append({"listener": name, "heard": hits["real"], "pairs": len(sorts["real"]), "known": hits["known"],
                     "known_of": len(sorts["known"]), "counts": passed is not False,
                     "imagined": sum(votes[c] in ("first", "second") for c in sorts["plain"]), "plain_of": len(sorts["plain"])})
    counted = [row for row in rows if row["counts"]]
    enough = len(sorts["real"]) >= REAL
    agree = sum(row["heard"] * REAL >= HEARD * row["pairs"] for row in counted)
    verdict = ("not enough listeners" if len(counted) < 2 else "too few pairs" if not enough else
               "heard" if agree == len(counted) else "not heard" if not agree else "listeners disagree")
    return {"verdict": verdict, "people": rows, "checked": bool(sorts["known"]),
            "written": _written(key, {row["listener"]: people[row["listener"]] for row in counted})}


def _written(key, people):
    """What people typed. A clip is settled when two of them typed the same amount and nobody typed another one."""
    trials = {code: a for code, a in key["answers"].items() if a["sort"] == "write"}
    if not trials or len(people) < 2:
        return None
    out = {"wrong": 0, "suspects": 0, "right": 0, "others": 0, "open": 0, "amounts": []}
    for code, answer in trials.items():
        typed = [figure for figure in (amount(votes[code]) for votes in people.values()) if figure]
        out["suspects" if answer["suspect"] else "others"] += 1
        if len(typed) < 2 or len(set(typed)) > 1:
            out["open"] += 1
        elif answer["suspect"] and typed[0] != answer["value"]:
            out["wrong"] += 1
            out["amounts"].append([answer["value"], typed[0]])
        elif not answer["suspect"] and typed[0] == answer["value"]:
            out["right"] += 1
    return out


def written_says(found):
    """The same, in a sentence."""
    if not found:
        return ""
    out = (f"Asked to type the amount before seeing the message, people agreed on a wrong amount in {found['wrong']} of the {found['suspects']} clips "
           f"we thought were wrong, and typed the right one in {found['right']} of {found['others']} others.")
    return out + (f" In {found['open']} clips they did not agree." if found["open"] else "")


def _judged(key, people):
    items = list(key["answers"].values())
    votes = {(a["clip"], a["question"], name): {"answer": sheet[code]} for name, sheet in people.items() for code, a in key["answers"].items()}
    found = review.agreement(items, votes)
    return {"verdict": "judged", "people": [], "checked": True, "written": None, "found": found, "says": review.agreement_says(found)}


def dumps(value):
    return json.dumps(value, ensure_ascii=False)
