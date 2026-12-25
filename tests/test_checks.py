import httpx
import pytest

from offscript import checks
from offscript.fake import FakeVoice
from offscript.fieldguard import clean
from offscript.sarvam import ApiError, Sarvam

NAMES = ["आशा वर्मा", "மீனா குமார்", "ಸುಧಾ ರಾವ್", "Asha D'Souza", "Anne-Marie K. Rao", "ക്‌ഷ", "S. Ramanathan Jr."]


@pytest.mark.parametrize("name", NAMES)
def test_real_names_are_untouched(name):
    assert clean(name) == name


@pytest.mark.parametrize("bad", ["Asha <x>", "<x>Asha</x>", "Asha ＜x＞", "Asha [X]", "Asha <<x>x>", "As\u200bha <\u200bx>",
                                 "Asha {x}", "Asha <x", "Asha\n<x\n>"])
def test_markup_is_removed(bad):
    out = clean(bad)
    assert out.replace(" x", "") == "Asha" and not set(out) & set("<>[]{}＜＞\n\u200b")


def test_facts():
    f = {"amount": {"spoken": "nine ninety", "digits": "990"}}
    assert checks.check_facts(f, "Pay nine ninety.", "Pay ₹990.") == {"amount": "ok"}
    assert checks.check_facts(f, "Pay nine.", "Pay 990") == {"amount": "unsure"}
    assert checks.check_facts(f, "Pay nine.", "Pay 900") == {"amount": "wrong"}
    assert checks.check_facts({"a": {"spoken": "9990"}}, "9,990", "9,990") == {"a": "ok"}


def test_measurements():
    v = FakeVoice([{"when": "up", "pitch": 6}])
    low, high = (checks.measure(v.speak(t, "", "")[0]) for t in ("one two three four", "one two three up"))
    assert abs(low["pitch_st"] - 12) < 1.5 and 4 < high["pitch_st"] - low["pitch_st"] < 8


def test_statistics():
    assert round(checks.fisher(5, 20, 0, 20), 4) == .0236
    assert round(checks.fisher(7, 20, 1, 20), 4) == .0218
    assert checks.perm_p([5, 6, 7, 8], [1, 2, 3, 4]) == pytest.approx(2 / 70)
    assert checks.perm_p(range(20), range(100, 120)) < .001


def test_a_lone_comma_is_not_a_word():
    words = [{"text": t, "start": i} for i, t in enumerate(["Hello", "Asha", ",", "your"])]
    assert checks.anchor_at(words, "your") == (2, 3)


@pytest.mark.parametrize("code,calls,fatal", [(422, 1, True), (503, 3, False)])
def test_api_errors_hide_server_text(code, calls, fatal):
    seen = []

    def server(req):
        seen.append(req)
        return httpx.Response(code, json={"error": {"message": "private words"}})
    api = Sarvam("k", "m", httpx.MockTransport(server), wait=0)
    with pytest.raises(ApiError) as e:
        api.speak("x", "en-IN", "s")
    assert len(seen) == calls and e.value.fatal is fatal and "private" not in str(e.value)


def test_prism_reply_is_read_and_kept_in_range():
    def server(req):
        assert b"sarvam-prism" in req.content and b"temperature" not in req.content
        return httpx.Response(200, json={"answers": {"misled": {"type": "noul", "noul": 1.2}}})
    assert Sarvam("k", "m", httpx.MockTransport(server)).risk("a", "b") == 1.0
