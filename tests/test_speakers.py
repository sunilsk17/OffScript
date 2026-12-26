"""Wrong speakers are found before anything is tested, and put right when the service says which ones it knows."""

import json
import sys
from pathlib import Path

import pytest

from offscript.budget import Budget
from offscript.explore import refusal
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab, offered_speakers, speakers_for
from offscript.sarvam import ApiError

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "live"))

LISTED = "Speaker 'made_up_ta_customer' is not compatible with model secret:v9. Available speakers for this model are: ana_hi_conversational, bala_ta_narration, chitra_ta_conversational, devi_ta_customer, esha_or_customer"


class Picky(FakeSarvam):
    """Knows only its own speakers, and says so, as the real service does."""
    known, asked = ("bala_ta_narration", "chitra_ta_conversational", "devi_ta_customer", "ana_hi_conversational"), 0

    def speak(self, body, timeout=None, **more):
        self.asked += 1
        if body["speaker"] not in self.known:
            raise ApiError(400, f"Speaker '{body['speaker']}' is not compatible with model {body['model']}. Available speakers for this model are: {', '.join(self.known)}")
        return super().speak({**body, "speaker": "asha"}, timeout)


def lab(folder, api):
    return Lab(api, voices(), Budget(5), folder)


def test_the_list_is_read_whole_and_the_best_two_are_taken():
    assert len(offered_speakers(LISTED)) == 5
    assert speakers_for("ta-IN", LISTED) == ["devi_ta_customer", "chitra_ta_conversational"]
    assert speakers_for("od-IN", LISTED) == ["esha_or_customer"] and speakers_for("kn-IN", LISTED) == []
    assert speakers_for("kn-IN", "Available speakers are: anushka, manisha, vidya") == ["anushka", "manisha"]      # not tied to a language
    assert speakers_for("ta-IN", "text is too long") == []


def test_wrong_speakers_are_replaced_and_the_new_ones_are_tried(tmp_path):
    x = lab(tmp_path, Picky((), 1))
    assert x.ready("ta-IN") == ["devi_ta_customer", "chitra_ta_conversational"]
    assert x.voices["new"].speaker("ta-IN", 1) == "chitra_ta_conversational" and x.voices["new"].speaker("hi-IN") == "ana_hi_conversational"
    assert x.api.asked == 3         # one refusal, then one word from each new speaker


def test_good_speakers_are_left_alone(tmp_path):
    assert lab(tmp_path, FakeSarvam((), 1)).ready("ta-IN") is None


@pytest.mark.parametrize("language, message", [("kn-IN", None), ("ta-IN", "text is not allowed")])
def test_a_voice_that_cannot_be_put_right_is_not_tested(tmp_path, language, message):
    api = Picky((), 1)
    if message:
        api.speak = lambda *a, **k: (_ for _ in ()).throw(ApiError(400, message))
    with pytest.raises(ApiError):
        lab(tmp_path, api).ready(language)


def test_what_people_read_is_short_and_never_names_the_model():
    said = refusal(ApiError(400, LISTED), "secret:v9")["says"]
    assert said == "Speaker 'made_up_ta_customer' is not compatible with this model."


SETTINGS = '[voices.new]\nmodel = "secret:v9"\nprice_per_1000 = 1.0\n\n[voices.new.speakers]\n"ta-IN" = ["wrong_ta_one", "wrong_ta_two"]\n"kn-IN" = ["wrong_kn_one"]\n'


@pytest.mark.parametrize("language", ["ta-IN", "kn-IN"])
def test_the_page_uses_the_right_speakers_or_says_why_not(tmp_path, monkeypatch, language):
    import bridge
    api = Picky((), 1)
    monkeypatch.setattr(bridge, "LOOP", tmp_path / "loop")
    monkeypatch.setattr(bridge, "VOICES", tmp_path / "voices.toml")
    monkeypatch.setattr(bridge, "Sarvam", lambda *a, **k: api)
    monkeypatch.setattr(bridge, "Browser", lambda *a, **k: None)
    monkeypatch.setattr(FakeSarvam, "think", lambda self, prompt, most=500: ("[]", {}))
    told = []
    go = lambda: bridge.run_loop(True, "made-up-key-123", SETTINGS, language, "payment", "limits", 0, 5, 4, 1, lambda text: told.append(json.loads(text)))
    if language == "kn-IN":
        with pytest.raises(ValueError, match="no Kannada speaker, so nothing was tested. It speaks Hindi, Tamil"):
            go()
        return
    monkeypatch.setattr(Picky, "_validate", lambda self, body: None)
    go()
    assert next(m for m in told if m["type"] == "speakers")["speakers"] == ["devi_ta_customer", "chitra_ta_conversational"]
    assert told[-1]["why"] != "refused" and any(m.get("clips") for m in told)


def test_one_refusal_puts_every_language_right(tmp_path):
    x = lab(tmp_path, Picky((), 1))
    x.ready("ta-IN")
    speakers = x.voices["new"].speakers
    assert speakers["hi-IN"] == ["ana_hi_conversational"] and speakers["ta-IN"] == ["devi_ta_customer", "chitra_ta_conversational"]
    assert speakers["kn-IN"] == ["asha", "ravi"]        # none offered, so it stays as it was and says so when chosen
    asked = x.api.asked
    assert x.ready("hi-IN") is None and x.api.asked == asked + 1


def test_a_plain_manner_comes_before_an_advert():
    assert speakers_for("ta-IN", "Available speakers are: a_ta_ads, b_ta_narration, c_ta_narration") == ["b_ta_narration", "c_ta_narration"]
