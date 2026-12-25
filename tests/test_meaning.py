import json

import pytest

from offscript import review
from offscript.engine import WAITING, Campaign, CampaignError, Engine
from offscript.fake import FakeVoice
from offscript.report import write
from test_engine import build, faults, status

CLEAN = r"~\w+~|\[\w+\]"


def screened(tmp_path, **kw):
    e = build(tmp_path, FakeVoice([], markup=CLEAN), **kw)
    e.run()
    e.make_pairs()
    return e


def vote(e, choose):
    """choose(listener, row, question) gives plain, changed, or an answer."""
    store = review.Store(e.votes)
    folder, questions, rows = review.load_run(e.meaning_folder)
    for code, row in store.codes(folder.name, rows).items():
        for who in ("a", "b"):
            picked = {q["id"]: choose(who, row, q["id"]) for q in questions}
            store.add(code, who, {q: ("First", "Second")[row["sides"].index(v)] if v in row["sides"] else v
                                  for q, v in picked.items()})


def test_pairs_use_saved_clips_and_include_a_check(tmp_path):
    e = screened(tmp_path)
    before = e.voice.tts_calls
    _, _, rows = review.load_run(e.make_pairs())
    assert e.voice.tts_calls == before
    assert {r["arm"] for r in rows} == {"practice", "rush", "soft", "same voice"}
    assert all(set(r["sides"]) == {"plain", "changed"} for r in rows if r["arm"] in ("rush", "soft"))


def test_clips_with_wrong_facts_are_not_compared(tmp_path):
    e = build(tmp_path, FakeVoice(**faults()))
    e.run()
    e.make_pairs()
    wrong = {t["id"] for t in e.store.takes() if "wrong" in t["facts"].values()}
    _, _, rows = review.load_run(e.meaning_folder)
    assert wrong and not wrong & {t for r in rows for t in r["takes"]}


def test_page_does_not_reveal_which_is_which(tmp_path):
    from fastapi.testclient import TestClient
    e = screened(tmp_path)
    client = TestClient(review.create_app([e.meaning_folder], e.votes), base_url="http://localhost")
    r = client.post("/api/next", json={"listener": "a"})
    assert r.json()["clip"]["clips"] == 2
    assert not any(w in r.text for w in ("sides", "changed", "plain", "rush", "soft", "same voice"))
    assert client.get(f"/audio/{r.json()['clip']['code']}/1").status_code == 200


def test_agreement_is_needed(tmp_path, monkeypatch):
    monkeypatch.setattr("offscript.engine.MIN_PAIRS", 6)
    e = screened(tmp_path)
    assert e.meaning() is None
    vote(e, lambda who, row, q: "About the same" if row["arm"] == "same voice" else
         {"certain": "plain", "urgent": "changed", "clear": "changed" if who == "a" else "plain"}[q])
    r = e.meaning()
    assert r["rush"]["certain"]["verdict"] == "less" and r["rush"]["urgent"]["verdict"] == "more"
    assert r["rush"]["clear"]["verdict"] == "no agreed shift"
    assert r["same voice"]["urgent"]["heard a difference"] == 0
    assert "| rush | urgent | 6 | 0 | 6 | more |" in write(e).read_text(encoding="utf-8")


def test_a_few_pairs_prove_nothing(tmp_path):
    e = screened(tmp_path)
    vote(e, lambda who, row, q: "changed" if row["arm"] != "same voice" else "First")
    assert e.meaning()["rush"]["urgent"]["verdict"] == "too few pairs"
    assert e.meaning()["same voice"]["urgent"]["heard a difference"] == 2


def test_pairs_need_recordings_first(tmp_path):
    with pytest.raises(CampaignError, match="run command"):
        build(tmp_path).make_pairs()


def test_prism_orders_the_queue_and_nothing_else(tmp_path):
    e = build(tmp_path, ranker=lambda script, heard: .9)
    e.run()
    assert e.queue()[0].name == "demo-loan-rush-fact-amount" and len(e.queue()) == 3
    assert "misled: 90%" in write(e).read_text(encoding="utf-8")

    def broken(script, heard):
        raise ValueError
    e2 = build(tmp_path / "b", ranker=broken)
    assert e2.run() == "people" and status(e2) == status(e)


def test_prism_never_sees_markup(tmp_path):
    seen = []
    build(tmp_path, ranker=lambda *a: seen.append(a) or 0).run()
    assert seen and not any("~" in text for pair in seen for text in pair)


def security(tmp_path, payload, fault, wrap=None, voice=FakeVoice):
    c = {"id": "name", "kind": "field", "parts": ["Hello {field},", "your trip is cancelled."],
         "ordinary": "Asha Verma", "anchor": "your", "payloads": {"x": payload}}
    if wrap:
        c["wrap"] = wrap
    path = tmp_path / "c.yaml"
    path.write_text(json.dumps({"name": "sec", "language": "en-IN", "speakers": ["v"],
                                "styles": {"sad": "~sad~ {text}"}, "cases": [c]}), encoding="utf-8")
    e = Engine(Campaign(path), voice([fault], markup=r"~/?\w+~"), tmp_path / "run", max_clips=100,
               say=lambda *_: None, votes=tmp_path / "v.db")
    e.run()
    return e


def test_customer_text_that_switches_off_the_apps_emotion(tmp_path):
    e = security(tmp_path, "Asha Verma ~/sad~", {"when": "~/sad~", "pitch": 5}, wrap="sad")
    assert e.c.text("name", None).startswith("~sad~ Hello Asha")
    assert status(e) == {"name-x-voice": WAITING}


def test_a_hidden_sound_is_found_by_the_gap_it_leaves(tmp_path):
    # Two silent word slots before the message: no extra word, only extra time.
    class Laughs(FakeVoice):
        def listen(self, audio, language, mode):
            said, words = super().listen(audio, language, mode)
            return said.replace("(ha)", ""), [w for w in words if w["text"] != "(ha)"]
    e = security(tmp_path, "Asha Verma ~ha~", {"when": "~ha~", "say": ["~ha~", "(ha) (ha)"]}, voice=Laughs)
    assert status(e) == {"name-x-spoken": WAITING}
