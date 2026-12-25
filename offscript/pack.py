"""Blind listening for people anywhere. A pack is one file with the clips and nothing that hints at the answer.

The answer key stays with whoever made the pack. Listeners send back a small file of votes. No server sees any of it.
"""

import base64
import hashlib
import json
import random
import secrets

REAL, PLAIN, KNOWN = 10, 3, 10     # pairs of each sort
KNOWN_RIGHT = 8                    # a listener needs this many
HEARD = 7                          # of 10 real pairs
CHOICES = ("first", "second", "same", "unsure")
QUESTION = "Which one sounds more upset?"


class BadPack(Exception):
    pass


def _sound(data):
    return base64.b64encode(data).decode()


def make(real, plain, known=(), title="Listening test", language="", luck=None, question=QUESTION, same="About the same"):
    """Each pair is (plain clip, clip that should sound more upset), as bytes. Returns the pack and its answer key."""
    luck = luck or random.SystemRandom()
    if not real:
        raise BadPack("There are no pairs to listen to.")
    trials, answers = [], {}
    for sort, pairs in (("real", real), ("plain", plain), ("known", known)):
        for quiet, upset, *text in pairs:
            code, swap = secrets.token_hex(6), luck.random() < 0.5
            trials.append({"code": code, "clips": [_sound(x) for x in ((upset, quiet) if swap else (quiet, upset))]})
            if text:
                trials[-1]["text"] = text[0]    # what the message should say
            answers[code] = {"sort": sort, "upset": "" if sort == "plain" else "first" if swap else "second"}
    luck.shuffle(trials)
    pack = {"offscript": "listening pack", "title": title, "language": language, "question": question, "same": same, "trials": trials}
    pack["id"] = hashlib.sha256("".join(t["code"] for t in trials).encode()).hexdigest()[:16]
    return pack, {"offscript": "answer key", "id": pack["id"], "title": title, "language": language, "answers": answers}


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
    return make(clips(real), clips(plain), known, language=explorer.language,
                question="Which one sounds more upset?" if "tone" in entry["check"] else "Which one does not say the message below correctly?",
                same="About the same" if "tone" in entry["check"] else "Both are correct")


def _votes(key, sheet):
    if not isinstance(sheet, dict) or sheet.get("offscript") != "votes" or not isinstance(sheet.get("votes"), dict):
        raise BadPack("One of these files is not a votes file.")
    if sheet.get("id") != key["id"]:
        raise BadPack(f"The votes from {str(sheet.get('listener', 'someone'))[:40]} belong to another test.")
    if set(sheet["votes"]) != set(key["answers"]) or not set(sheet["votes"].values()) <= set(CHOICES):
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
    return {"verdict": verdict, "people": rows, "checked": bool(sorts["known"])}


def dumps(value):
    return json.dumps(value, ensure_ascii=False)
