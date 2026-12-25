import json
import socket
import threading
from http.server import ThreadingHTTPServer

import httpx
import pytest

from offscript import review


@pytest.fixture
def page(tmp_path, monkeypatch):
    monkeypatch.setattr(review, "ROOT", tmp_path)
    (tmp_path / "clips").mkdir()
    (tmp_path / "clips" / "a1.wav").write_bytes(b"RIFF")
    (tmp_path / "secret.wav").write_bytes(b"no")
    item = {"clip": "a1.wav", "line": "Hello", "language": "en-IN", "question": "words", "role": "suspect", "finding": 1}
    (tmp_path / "review.json").write_text(json.dumps([item]))
    server = ThreadingHTTPServer(("127.0.0.1", 0), review.handler("run", tmp_path))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with httpx.Client(base_url=f"http://127.0.0.1:{server.server_address[1]}") as http:
        yield http
    server.shutdown()


def test_listener_never_sees_what_was_asked(page):
    assert set(page.get("/items").json()["items"][0]) == {"clip", "line", "language", "question"}


def test_votes_are_saved(page):
    good = {"clip": "a1.wav", "question": "words", "answer": "different", "by": "Ravi", "note": "said nine"}
    assert page.post("/vote", json=good).status_code == 200
    assert page.post("/vote", json={**good, "answer": "exact"}).status_code == 200
    assert [v["answer"] for v in review.read_votes("run").values()] == ["exact"]
    assert page.post("/vote", json={**good, "answer": "nonsense"}).status_code == 400
    assert page.post("/vote", json={**good, "clip": "b.wav"}).status_code == 400


def test_only_listed_clips_and_only_this_machine(page):
    assert page.get("/clip/a1.wav").content == b"RIFF"
    for path in ("/clip/secret.wav", "/clip/../secret.wav", "/clip/%2e%2e/secret.wav", "/review.json"):
        assert page.get(path).status_code == 404
    assert page.get("/items", headers={"Host": "evil.example"}).status_code == 403
    assert page.post("/vote", json={}, headers={"Origin": "http://evil.example"}).status_code == 403


@pytest.mark.parametrize("size", ["-1", "0", "9999999", "many"])
def test_a_strange_size_is_refused_at_once(page, size):
    with socket.create_connection(("127.0.0.1", page.base_url.port), timeout=3) as line:
        line.sendall((f"POST /vote HTTP/1.1\r\nHost: 127.0.0.1:{page.base_url.port}\r\n"
                      f"Content-Type: application/json\r\nContent-Length: {size}\r\n\r\n").encode())
        assert b" 403 " in line.recv(200)


def test_other_pages_cannot_frame_it(page):
    for path in ("/", "/items", "/clip/a1.wav", "/nothing"):
        headers = page.get(path).headers
        assert headers["x-frame-options"] == "DENY" and headers["x-content-type-options"] == "nosniff"


def heard(suspects, twins=()):
    """The verdict for one finding. Each clip is a list of answers from different people."""
    items, votes = [], {}
    for role, clips in (("suspect", suspects), ("twin", twins)):
        for number, said in enumerate(clips):
            name = f"{role}{number}.wav"
            items.append({"clip": name, "question": "words", "role": role, "finding": 1})
            votes |= {(name, "words", f"p{i}"): {"answer": answer} for i, answer in enumerate(said)}
    return review.verdict(review.tally(items, votes)[0].get(1))


def test_one_clip_heard_by_many_people_is_not_enough():
    assert "CONFIRMED" not in heard([["different"] * 3])


def test_most_listeners_must_agree_on_a_clip():
    split = ["different", "exact", "exact"]
    assert "CONFIRMED" not in heard([split, split, split])
    assert "CONFIRMED" not in heard([["different", "exact"], ["different", "exact"]])
    assert "CONFIRMED BY EAR (2 of 2" in heard([["different", "different", "exact"], ["extra", "unsure"]])


def test_half_of_the_suspects_must_be_wrong():
    assert "CONFIRMED" not in heard([["different"], ["different"], ["exact"], ["exact"], ["exact"]])
    assert "CONFIRMED" in heard([["different"], ["different"], ["exact"], ["exact"]])


def test_plain_clips_must_sound_better():
    assert "CONFIRMED" not in heard([["different"], ["different"]], [["different"], ["broken"]])
    assert "CONFIRMED" in heard([["different"], ["different"]], [["exact"], ["different"]])


def test_nobody_has_listened_yet():
    assert heard([["unsure"]]) == heard([[]]) == "waiting for a listener"


def test_a_clip_shared_by_two_findings_is_heard_once_and_counted_for_both(tmp_path):
    from types import SimpleNamespace

    line = SimpleNamespace(text="Pay ₹90.", language="en-IN")
    clips = [SimpleNamespace(id=f"c{n}", path=tmp_path / f"c{n}.wav", line=line, flags=[1], transcript="x") for n in range(3)]
    findings = [SimpleNamespace(check="amount changed", clips=clips[:2], control_clips=clips[2:]),
                SimpleNamespace(check="words added", clips=clips, control_clips=[])]
    items = review.queue(SimpleNamespace(findings=findings, clips={}))
    assert sorted(i["clip"] for i in items) == ["c0.wav", "c1.wav", "c2.wav"]
    votes = {(f"c{n}.wav", "words", "me"): {"answer": "different" if n < 2 else "exact"} for n in range(3)}
    counts, _ = review.tally(items, votes)
    assert counts == {1: [2, 2, 0, 1], 2: [2, 3, 0, 0]}
