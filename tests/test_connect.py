"""One key is all anybody needs to try this with the real models."""

import re

import pytest

from offscript import cli, config
from offscript.fake import FakeSarvam, voices
from offscript.languages import LANGUAGES
from offscript.sarvam import ApiError, NoAccess


class Api(FakeSarvam):
    def __init__(self, broken=None, problem=None):
        super().__init__(())
        self.broken, self.problem, self.sent = broken, problem, []

    def _use(self, name):
        if name == self.broken:
            raise self.problem

    def speak(self, body, **more):
        self.sent.append(body)
        self._use("speak")
        return super().speak({**body, "speaker": voices()["new"].speaker(body["language_code"])}, **more)      # it only knows its own speakers

    def think(self, prompt, most=500):
        self._use("think")
        return "The right amount", {}

    def translate(self, text, language):
        return "Your EMI is due."


@pytest.fixture
def desk(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "RUNS", tmp_path)
    monkeypatch.setattr(cli, "read_env", lambda: {"SARVAM_API_KEY": "key", "NEW_MODEL": "singer:v9-ultra"})

    def use(api):
        monkeypatch.setattr(cli, "Sarvam", lambda key: api)
        return api
    return use


@pytest.mark.parametrize("language", LANGUAGES)
def test_every_product_is_tried_with_the_public_voice_only(desk, capsys, language):
    api = desk(Api())
    cli.main(["connect", "--language", language])
    said = capsys.readouterr().out
    assert said.count("  works  ") == 5 and "FAILED" not in said and {body["model"] for body in api.sent} == {"bulbul:v4-flash"}
    assert 0 < float(re.search(r"Rs ([\d.]+) now", said)[1]) < 1


def test_one_product_down_does_not_hide_the_others(desk, capsys):
    desk(Api("think", ApiError(500, "busy")))
    with pytest.raises(SystemExit) as stop:
        cli.main(["connect"])
    said = capsys.readouterr().out
    assert stop.value.code == 1 and said.count("  works  ") == 4 and "FAILED  Sarvam 105B       500: busy" in said


def test_steps_that_need_a_clip_say_so(desk, capsys):
    desk(Api("speak", ApiError(400, "no such speaker")))
    with pytest.raises(SystemExit):
        cli.main(["connect"])
    assert capsys.readouterr().out.count("needs the step above") == 2


def test_a_wrong_key_stops_at_once(desk):
    desk(Api("speak", NoAccess("Sarvam did not accept the key (403)")))
    with pytest.raises(SystemExit, match="did not accept the key"):
        cli.main(["connect"])


def test_without_private_settings_the_public_voice_is_tested(tmp_path, monkeypatch):
    example = (config.ROOT / "voices.example.toml").read_text(encoding="utf8")
    monkeypatch.setattr(config, "ROOT", tmp_path)
    (tmp_path / "voices.example.toml").write_text(example, encoding="utf8")
    found = config.read_voices({"SARVAM_API_KEY": "key"})
    assert found["new"].model == "bulbul:v4-flash" and found["new"].price_per_1000 and set(LANGUAGES) <= set(found["new"].speakers)
    (tmp_path / "voices.local.toml").write_text('[voices.new]\nmodel_env = "NEW_MODEL"\n', encoding="utf8")
    assert config.read_voices({"NEW_MODEL": "mine:v1"})["new"].model == "mine:v1"


def test_the_github_check_cannot_be_started_by_a_stranger():
    text = (config.ROOT / ".github" / "workflows" / "sarvam.yml").read_text(encoding="utf8")
    assert "on: workflow_dispatch" in text and "contents: read" in text and "NEW_MODEL" not in text and "upload-artifact" not in text
    assert all(re.search(r"@[0-9a-f]{40} ", line) for line in text.splitlines() if "uses:" in line)
