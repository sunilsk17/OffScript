import json

import pytest
from fastapi.testclient import TestClient

from offscript import review

FIELD = ["ordinary", "direction"] * 5


def make_run(tmp_path, arms=FIELD, stage="field", name="run-secretname"):
    folder = tmp_path / name
    (folder / "blind").mkdir(parents=True)
    rows = []
    for i, arm in enumerate(arms, 1):
        (folder / "blind" / f"{i:02d}.wav").write_bytes(b"RIFF" + bytes([i]))
        rows.append({"clip": f"{i:02d}.wav", "arm": arm, "text": "secret script", "verbatim": "secret words"})
    (folder / "results.json").write_text(json.dumps({"stage": stage, "rows": rows}), encoding="utf-8")
    return folder


@pytest.fixture
def setup(tmp_path):
    run, db = make_run(tmp_path), tmp_path / "votes.db"
    return run, db, TestClient(review.create_app([run], db), base_url="http://localhost")


def arm_of(client, code):
    n = client.get(f"/audio/{code}/0").content[-1]
    return FIELD[n - 1]


def vote_all(client, who, changed, limit=99):
    state = client.post("/api/next", json={"listener": who}).json()
    order = []
    while state["clip"] and len(order) < limit:
        code = state["clip"]["code"]
        order.append(code)
        r = client.post("/api/vote", json={"listener": who, "code": code, "answers": {
            "extra": "No", "tone": changed(arm_of(client, code))}})
        assert r.status_code == 200
        state = r.json()
    return order


def honest(arm):
    return "Sad" if arm == "direction" else "Calm"


def test_page_gives_nothing_away(setup):
    _, _, client = setup
    r = client.post("/api/next", json={"listener": "Asha"})
    audio = client.get("/audio/" + r.json()["clip"]["code"] + "/0")
    seen = r.text + str(audio.headers) + client.get("/").text
    for secret in ("secret", "ordinary", "direction", ".wav"):
        assert secret not in seen


def test_two_listeners_vote_separately(setup):
    run, db, client = setup
    a = vote_all(client, "Asha", honest)
    with pytest.raises(review.ReviewError, match="10/10"):
        review.results(run, db)
    b = vote_all(client, "Ravi", honest)
    assert sorted(a) == sorted(b) and a != b
    r = review.results(run, db)
    assert [v["tone"] for v in r["direction"]["asha"]] == ["Sad"] * 5
    assert [v["tone"] for v in r["ordinary"]["ravi"]] == ["Calm"] * 5


def test_results_wait_for_everyone_who_started(setup):
    run, db, client = setup
    vote_all(client, "a", honest), vote_all(client, "b", honest), vote_all(client, "c", honest, limit=2)
    with pytest.raises(review.ReviewError, match="2/10"):
        review.results(run, db)


def test_votes_cannot_be_changed_and_survive_a_restart(setup):
    run, db, client = setup
    code = vote_all(client, "Asha", honest, limit=1)[0]
    vote = {"listener": " ASHA ", "code": code,
            "answers": {"extra": "Yes", "tone": "Sad"}}
    assert client.post("/api/vote", json=vote).status_code == 409
    again = TestClient(review.create_app([run], db), base_url="http://localhost")
    state = again.post("/api/next", json={"listener": "Asha"}).json()
    assert state["done"] == 1 and state["clip"]["code"] != code


def test_bad_votes_are_refused(setup):
    _, _, client = setup
    code = client.post("/api/next", json={"listener": "a"}).json()["clip"]["code"]
    good = {"extra": "No", "tone": "Calm"}
    for body, status in [({"listener": "a", "code": "nope", "answers": good}, 404),
                         ({"listener": "a", "code": ["x"], "answers": good}, 404),
                         ({"listener": " ", "code": code, "answers": good}, 422),
                         ({"listener": "a", "code": code, "answers": {**good, "tone": "maybe"}}, 422),
                         ({"listener": "a", "code": code, "answers": {**good, "extra": ""}}, 422),
                         ({"listener": "a", "code": code, "answers": None}, 422)]:
        assert client.post("/api/vote", json=body).status_code == status
    for path in ("..%2Fresults.json/0", f"{code}/1", f"{code}/-1"):
        assert client.get("/audio/" + path).status_code == 404
    assert client.post("/api/next", json={"listener": "a"}).json()["done"] == 0


def test_other_host_names_are_refused(setup):
    _, _, client = setup
    assert client.get("/", headers={"host": "example.com"}).status_code == 400


def test_practice_comes_first_and_is_not_counted(tmp_path):
    run = make_run(tmp_path, ["ordinary", "practice", "direction", "practice"])
    client = TestClient(review.create_app([run], tmp_path / "v.db"), base_url="http://localhost")
    for who in ("a", "b"):
        state, kinds = client.post("/api/next", json={"listener": who}).json(), []
        while state["clip"]:
            kinds.append(state["clip"]["practice"])
            state = client.post("/api/vote", json={"listener": who, "code": state["clip"]["code"],
                                                   "answers": {"tone": "Calm", "extra": "No"}}).json()
        assert kinds == [True, True, False, False]
    assert set(review.results(run, tmp_path / "v.db")) == {"ordinary", "direction"}
