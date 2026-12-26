"""The keys that go from GitHub Secrets to the small server."""

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
PATH = ROOT / "server/settings.py"
spec = importlib.util.spec_from_file_location("settings", PATH)
settings = importlib.util.module_from_spec(spec)
spec.loader.exec_module(settings)

GOOD = {"CLOUDFLARE_API_TOKEN": "c" * 20, "CLOUDFLARE_ACCOUNT_ID": "a" * 20, "SARVAM_API_KEY": "made-up-sarvam", "HF_TOKEN": "made-up-hub",
        "TEAM_CODE": "team-code-0123456789", "GUEST_CODE": "guest-code-0123456789"}


def test_everything_there():
    keys, wrong = settings.collect(GOOD)
    assert not wrong
    assert keys["SARVAM_API_KEY"] == "made-up-sarvam"
    assert "CLOUDFLARE_API_TOKEN" not in keys


def test_a_removed_key_is_switched_off():
    assert settings.collect(GOOD)[0]["SARVAM_API_KEY_2"] == "unset"


def test_missing_short_and_equal_codes():
    assert settings.collect({**GOOD, "HF_TOKEN": " "})[1] == ["HF_TOKEN is missing"]
    assert "at least 16" in settings.collect({**GOOD, "GUEST_CODE": "judge"})[1][0]
    assert "at least 16" in settings.collect({**GOOD, "GUEST_CODE": "guest/code/0123456789"})[1][0]
    assert "must differ" in settings.collect({**GOOD, "GUEST_CODE": GOOD["TEAM_CODE"]})[1][0]


def test_no_key_is_ever_printed(tmp_path):
    out = tmp_path / "settings.json"
    done = subprocess.run([sys.executable, PATH, out], env=GOOD, capture_output=True, text=True)
    assert done.returncode == 0 and json.loads(out.read_text())["HF_TOKEN"] == "made-up-hub"
    assert out.stat().st_mode & 0o077 == 0 or sys.platform == "win32"
    bad = subprocess.run([sys.executable, PATH, out], env={**GOOD, "TEAM_CODE": "short"}, capture_output=True, text=True)
    assert bad.returncode != 0
    for text in (done.stdout + done.stderr, bad.stdout + bad.stderr):
        assert not any(value in text for value in GOOD.values()) and "short" not in text


def test_the_released_voices_are_the_same_in_both_places():
    server = set(re.findall(r'"([^"]+)"', re.search(r"const RELEASED = \[(.*?)\]", (ROOT / "server/worker.js").read_text())[1]))
    page = set(re.findall(r'"([^"]+)":', re.search(r"const RELEASED = \{(.*?)\}", (ROOT / "live/run.js").read_text())[1]))
    assert server == page - {"practice-new"}
