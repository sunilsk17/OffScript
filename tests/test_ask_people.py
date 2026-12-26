"""What people type and judge, and how careless listeners are caught."""

import json
import sys
from pathlib import Path

import pytest

from offscript import pack
from offscript.budget import Budget
from offscript.checks import doubt
from offscript.explore import Explorer
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab

sys.path.insert(0, str(Path(__file__).parent.parent / "live"))


@pytest.fixture(scope="module")
def found(tmp_path_factory):
    folder = tmp_path_factory.mktemp("clips")
    x = Explorer(Lab(FakeSarvam(("digits",), 1, often=1), voices(), Budget(1e9), folder), "ta-IN", seed=1, finds=1)
    x.run()
    return x, *pack.from_loop(x, x.memory[0], lambda name: (folder / name).read_bytes())


def sheet(key, name, write=lambda a: a["value"], pair=lambda a: a["upset"] or "same"):
    return {"offscript": "votes", "id": key["id"], "listener": name,
            "votes": {c: write(a) if a["sort"] == "write" else pair(a) for c, a in key["answers"].items()}}


wrong = lambda a: "₹9,900" if a["suspect"] else a["value"]


def test_the_file_never_gives_the_amount_away(found):
    _, made, key = found
    typed = [t for t in made["trials"] if t.get("kind") == "write"]
    assert typed and all(set(t) == {"code", "kind", "ask", "clips"} for t in typed)
    assert {key["answers"][t["code"]]["suspect"] for t in typed} == {True, False}


def test_two_people_who_type_the_same_wrong_amount_settle_it(found):
    _, _, key = found
    got = pack.results(key, [sheet(key, "A", wrong), sheet(key, "B", wrong)])["written"]
    assert got["wrong"] == got["suspects"] == 5 and got["right"] == got["others"] == 3 and not got["open"]
    got = pack.results(key, [sheet(key, "A", wrong), sheet(key, "B")])["written"]
    assert got["wrong"] == 0 and got["open"] == 5 and "did not agree" in pack.written_says(got)
    got = pack.results(key, [sheet(key, "A"), sheet(key, "B")])["written"]     # our listener was wrong, not the voice
    assert got["wrong"] == 0 and got["open"] == 0


def test_a_careless_listener_does_not_count(found):
    _, _, key = found
    got = pack.results(key, [sheet(key, "A", wrong), sheet(key, "B", wrong), sheet(key, "C", lambda a: "1", lambda a: "same")])
    lazy = next(row for row in got["people"] if row["listener"] == "c")
    assert got["checked"] and lazy["known_of"] == pack.LOOP_KNOWN and not lazy["counts"]
    assert got["verdict"] == "heard" and got["written"]["wrong"] == 5


def test_pairs_with_a_known_answer_really_have_one(found):
    x, _, _ = found
    clips = {c.path.name: c for _, c in x.heard}
    for right, other, text in pack._known(x):
        assert clips[right].line.text == text and clips[right].line.facts[0].value != clips[other].line.facts[0].value


@pytest.mark.parametrize("typed, figure", [("9,900", "9900"), ("₹ 9900/-", "9900"), ("௯௯௦௦", "9900"), ("९९००", "9900"), ("no idea", ""), ("unsure", ""), ("0047", "47"), ("9,990.00", "9990"), ("Rs. 9,990/-", "9990"), ("1.25 lakh", ""), ("9990.50", ""), ("9990 or 9900", "")])
def test_amounts_can_be_typed_in_any_script(typed, figure):
    assert pack.amount(typed) == figure


@pytest.mark.parametrize("vote", ["", "9" * 61, 5, None])
def test_a_damaged_answer_is_refused(found, vote):
    _, _, key = found
    with pytest.raises(pack.BadPack, match="not complete"):
        pack.results(key, [sheet(key, "A", lambda a: vote), sheet(key, "B")])


def test_clips_the_machine_could_not_decide_go_to_people_anywhere(tmp_path):
    class Torn(FakeSarvam):
        def judge(self, state, questions):
            answers, tokens = super().judge(state, questions)
            if "meaning" in answers and len(state["heard"]) % 2:
                answers["meaning"] = {"noul": 0.4}
            return answers, tokens
    x = Explorer(Lab(Torn((), 1), voices(), Budget(1e9), tmp_path), "ta-IN", seed=1, looks=12)
    read = lambda name: (tmp_path / name).read_bytes()
    x.run()
    if not any(doubt(clip) for _, clip in x.heard):
        pytest.skip("no unsure clip this time")
    made, key = pack.from_unsure(x, read)
    assert all(t["kind"] == "judge" and len(t["clips"]) == 1 for t in made["trials"]) and '"role"' not in json.dumps({**made, "trials": [{**t, "clips": []} for t in made["trials"]]})
    votes = {code: "exact" for code in key["answers"]}
    got = pack.results(key, [{"offscript": "votes", "id": key["id"], "listener": n, "votes": votes} for n in "AB"])
    assert got["verdict"] == "judged" and got["found"]["fine"] and not got["found"]["open"] and got["says"]


def test_nothing_to_ask_is_said_plainly(tmp_path):
    x = Explorer(Lab(FakeSarvam((), 1), voices(), Budget(1e9), tmp_path), "ta-IN", seed=1, looks=2)
    x.run()
    with pytest.raises(pack.BadPack, match="sure about every clip"):
        pack.from_unsure(x, None)


def test_the_page_builds_and_reads_both_sorts(found, monkeypatch):
    import bridge
    x, _, _ = found
    monkeypatch.setattr(bridge, "LOOP", x.lab.folder)
    monkeypatch.setitem(bridge.trip, "agent", x)
    made = json.loads(bridge.loop_pack(0))
    key = json.loads(made["key"])
    got = json.loads(bridge.pack_results(made["key"], [json.dumps(sheet(key, n, wrong)) for n in "AB"]))
    assert got["verdict"] == "heard" and "agreed on a wrong amount in 5 of the 5" in got["written_says"]
    with pytest.raises(pack.BadPack):
        bridge.loop_pack(-1)


def test_nobody_is_asked_to_type_an_amount_when_the_message_has_two(found):
    """They would type the first one, and that would look like proof of a fault."""
    from dataclasses import replace
    from types import SimpleNamespace
    x, _, _ = found
    entry = x.memory[0]
    assert pack._to_write(x, entry)
    two = SimpleNamespace(heard=[(p, replace(c, line=replace(c.line, text=c.line.text + " 500"))) for p, c in x.heard])
    assert pack._to_write(two, entry) == []
    both = SimpleNamespace(heard=[(p, replace(c, line=replace(c.line, facts=[*c.line.facts, replace(c.line.facts[0], key="second amount")]))) for p, c in x.heard])
    assert pack._to_write(both, entry) == []
