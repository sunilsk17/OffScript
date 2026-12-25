import json
from pathlib import Path

import pytest

from offscript import cli, pack, prove, rules
from offscript.budget import Budget
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
from offscript.rules import BadRule
from offscript.sarvam import ApiError

LINES = json.loads((Path(__file__).parent.parent / "lines" / "proof.json").read_text(encoding="utf8"))
EXACT = ["after", "before"]


def draft(changes=EXACT, language="en-IN", feeling="shout", **more):
    kinds = rules.kinds_for(language, feeling)
    return {"language": language, "feeling": feeling, "changes": changes, "stays": [k for k in kinds if k not in changes],
            "approved_by": "A", "lines": LINES[language]["lines"], **more}


def lab(folder, obeys="exact", api=None):
    return Lab(api or FakeSarvam((), 3, obeys=obeys), voices(), Budget(1e9), folder)


# Locking

@pytest.mark.parametrize("change", [
    lambda r: r.update(says="another rule"), lambda r: r["changes"].append("word"), lambda r: r.update(cutoff=2.9),
    lambda r: r["lines"][0].update(name="Asha Varma"), lambda r: r.update(locked_at=r["locked_at"] - 1)])
def test_any_edit_after_locking_is_noticed(change):
    rule = rules.check(rules.lock(draft()))
    change(rule)
    with pytest.raises(BadRule, match="changed after"):
        rules.check(rule)


@pytest.mark.parametrize("bad, why", [
    (draft(stays=["word"]), "No prediction yet"), (draft(changes=[]), "at least one"), (draft(approved_by=" "), "native speaker"),
    (draft(stays=["after", "misspelt", "capitals", "word"]), "exactly one"), (draft(lines=LINES["en-IN"]["lines"][:7]), "8 different"),
    (draft(lines=LINES["en-IN"]["lines"][:7] * 2), "8 different"), (draft(cutoff=0), "cutoff"), (draft(direction="sideways"), "direction"),
    (draft(lines=[*LINES["en-IN"]["lines"][:7], {"text": "No gap here.", "name": "Asha"}]), "field")])
def test_unfair_rules_cannot_be_locked(bad, why):
    with pytest.raises(BadRule, match=why):
        rules.lock(bad)


def test_a_locked_rule_cannot_be_locked_again():
    with pytest.raises(BadRule, match="already locked"):
        rules.lock(rules.lock(draft()))


def test_the_same_prediction_never_has_the_same_fingerprint():
    assert rules.lock(draft(), now=1)["fingerprint"] != rules.lock(draft(), now=1)["fingerprint"]


def test_every_language_has_eight_lines_and_every_kind_differs():
    for language in LINES:
        rule = rules.lock(draft(language=language, feeling="angry"))
        texts = {rules.field_text(k, "X", "{angry}", "angry", language) for k in [rules.CONTROL, *rules.kinds_for(language, "angry")]}
        assert len(texts) == 1 + len(rules.kinds_for(language, "angry"))
        assert len(rules.inputs(rule)) == 24
    assert not LINES["hi-IN"]["approved_by"] and not LINES["ta-IN"]["approved_by"]   # still waiting for a native speaker


# Proving

@pytest.mark.parametrize("habit, changes, held", [
    ("exact", ["after", "before"], True), ("loose", ["after", "before", "misspelt", "capitals"], True), ("early", ["before"], True),
    ("exact", ["after", "before", "misspelt"], False),   # wrong about one it called risky
    ("loose", ["after", "before"], False),               # right about all it called risky, wrong about the safe ones
    ("exact", ["word", "misspelt", "capitals"], False)])
def test_true_rules_hold_and_false_ones_break(tmp_path, habit, changes, held):
    result = prove.prove(lab(tmp_path, habit), rules.lock(draft(changes)))
    assert result["held"] is held
    assert sum(len(r["takes"]) for r in result["records"]) == prove.size(result["rule"]) == 164


def test_a_voice_that_ignores_the_feeling_stops_before_the_proof(tmp_path):
    work = lab(tmp_path, "none")
    result = prove.prove(work, rules.lock(draft()))
    assert result["held"] is None and "Try another feeling" in result["ready"]["why"] and work.made == 20


def test_an_edited_rule_records_nothing(tmp_path):
    work, rule = lab(tmp_path), rules.lock(draft())
    rule["changes"], rule["stays"] = rule["stays"], rule["changes"]
    with pytest.raises(BadRule):
        prove.prove(work, rule)
    assert work.made == 0


def test_clips_older_than_the_lock_are_refused(tmp_path):
    work, rule = lab(tmp_path), rules.lock(draft(), now=1)
    prove.prove(work, rule)
    later = rules.lock(draft())
    with pytest.raises(BadRule, match="older than the lock"):
        prove.prove(work, later)


def test_a_stopped_proof_carries_on_without_buying_twice(tmp_path):
    rule, api = rules.lock(draft()), FakeSarvam((), 3)

    class Stop(Exception):
        pass

    def stop(done, *_):
        if done == 60:
            raise Stop
    with pytest.raises(Stop):
        prove.prove(lab(tmp_path, api=api), rule, stop)
    again = lab(tmp_path, api=api)
    assert prove.prove(again, rule)["held"] and again.made == 164 - 60


def test_failed_takes_are_replaced_once_and_warnings_are_kept(tmp_path):
    class Shaky(FakeSarvam):
        count = 0

        def speak(self, body, timeout=None):
            Shaky.count += 1
            if Shaky.count % 9 == 0:
                raise ApiError(500, "no")
            wav, meta = super().speak(body, timeout)
            return wav, {**meta, "warnings": ["careful"]}
    result = prove.prove(lab(tmp_path, api=Shaky((), 3)), rules.lock(draft()))
    assert result["held"] and all(row["good"] == 6 == row["warned"] for row in result["rows"])


def test_too_few_good_takes_is_a_wrong_prediction():
    rule = rules.lock(draft())
    takes = {(n, kind): [200.0] * 6 if not side else [300.0] * 6 for n, kind, side in rules.inputs(rule)}
    assert prove.score(rule, takes)["held"]
    for n, kind, side in rules.inputs(rule):
        if side is False and n < 2:
            takes[n, kind] = [200.0] * 4 + [None] * 2
    assert not prove.score(rule, takes)["held"]


@pytest.mark.parametrize("hits, risky, safe", [(0, False, True), (1, False, True), (2, False, False), (3, True, False), (6, True, False)])
def test_how_many_takes_count(hits, risky, safe):
    rule = rules.lock(draft())
    takes = {(n, kind): [200.0] * 6 if side is None else [300.0] * hits + [200.0] * (6 - hits) for n, kind, side in rules.inputs(rule)}
    rows = prove.score(rule, takes)["rows"]
    assert {r["right"] for r in rows if r["predicted"]} == {risky} and {r["right"] for r in rows if not r["predicted"]} == {safe}


def test_direction_matters():
    up, down = rules.lock(draft()), rules.lock(draft(direction="down"))
    assert prove.changed(240, 200, up) and not prove.changed(160, 200, up) and not prove.changed(236, 200, up)
    assert prove.changed(160, 200, down) and not prove.changed(240, 200, down)


# Listening

@pytest.fixture(scope="module")
def finished(tmp_path_factory):
    folder = tmp_path_factory.mktemp("proof")
    return prove.prove(lab(folder), rules.lock(draft())), lambda name: (folder / name).read_bytes()


def votes(key, name, pick):
    return {"offscript": "votes", "id": key["id"], "listener": name, "votes": {c: pick(a) for c, a in key["answers"].items()}}


def right(answer):
    return answer["upset"] or "same"


KNOWN = [(b"calm%d" % n, b"upset%d" % n) for n in range(10)]


def test_the_pack_gives_nothing_away(finished):
    made, key = pack.from_proof(*finished, KNOWN)
    assert len(made["trials"]) == 23 and set(made["trials"][0]) == {"code", "clips"}
    bare = json.dumps({**made, "trials": [t["code"] for t in made["trials"]]})
    assert not any(word in bare for word in ("known", "plain", "real", "shout", "answers"))
    sides = [a["upset"] for a in key["answers"].values() if a["sort"] == "real"]
    assert len(sides) == 10 and set(a["sort"] for a in key["answers"].values()) == {"real", "plain", "known"}


def test_two_careful_listeners_are_needed(finished):
    _, key = pack.from_proof(*finished, KNOWN)
    a, b = votes(key, "A", right), votes(key, "B", right)
    for sheets, why in (([a], "two people"), ([a, a], "own listener name"), ([a, {**b, "id": "x"}], "another test"),
                        ([a, {**b, "votes": {}}], "not complete"), ([a, []], "not a votes file")):
        with pytest.raises(pack.BadPack, match=why):
            pack.results(key, sheets)
    assert pack.results(key, [a, b])["verdict"] == "heard"


@pytest.mark.parametrize("pick, verdict", [
    (lambda a: "same" if a["sort"] != "known" else a["upset"], "listeners disagree"),
    (lambda a: "unsure", "not enough listeners"), (right, "heard")])
def test_verdicts(finished, pick, verdict):
    _, key = pack.from_proof(*finished, KNOWN)
    assert pack.results(key, [votes(key, "A", right), votes(key, "B", pick)])["verdict"] == verdict


def test_nobody_hearing_it_is_a_clear_answer(finished):
    _, key = pack.from_proof(*finished, KNOWN)
    deaf = lambda a: a["upset"] if a["sort"] == "known" else "same"
    assert pack.results(key, [votes(key, n, deaf) for n in "AB"])["verdict"] == "not heard"


def test_known_pairs_are_optional_but_missing_ones_are_said(finished):
    _, key = pack.from_proof(*finished)
    r = pack.results(key, [votes(key, n, right) for n in "AB"])
    assert r["verdict"] == "heard" and r["checked"] is False


# Commands

def test_commands(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "RUNS", tmp_path / "runs")
    file = tmp_path / "rule.json"
    file.write_text(json.dumps(draft()), encoding="utf8")
    cli.main(["rule", str(file)])
    locked = tmp_path / "rule.locked.json"
    with pytest.raises(SystemExit, match="already exists"):
        cli.main(["rule", str(file)])
    cli.main(["prove", str(locked), "--practice"])
    proof = next((tmp_path / "runs").glob("proof-*/proof.json"))
    cli.main(["pack", str(proof)])
    assert "Fingerprint" in capsys.readouterr().out and len(list(proof.parent.glob("*-*.json"))) == 2
    locked.write_text(locked.read_text(encoding="utf8").replace("Asha Verma", "Asha Varma"), encoding="utf8")
    with pytest.raises(SystemExit, match="changed after"):
        cli.main(["prove", str(locked), "--practice"])
