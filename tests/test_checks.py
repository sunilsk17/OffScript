import httpx
import pytest

from offscript import checks
from offscript.fake import FakeVoice
from offscript.sarvam import ApiError, Sarvam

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
