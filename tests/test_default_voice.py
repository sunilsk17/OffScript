"""The voice the pages start with. We test Bulbul v4 Pro, so Settings must not offer another one."""

import html
import re
import tomllib
from pathlib import Path

import pytest

from offscript.languages import LANGUAGES

ROOT = Path(__file__).parents[1]


@pytest.mark.parametrize("page", ["index.html", "tools.html"])
def test_settings_start_with_v4_pro(page):
    box = re.search(r'<textarea[^>]*name="voice"[^>]*>(.*?)</textarea>', (ROOT / page).read_text(encoding="utf8"), re.S)[1]
    voices = tomllib.loads(html.unescape(box))["voices"]
    assert list(voices) == ["new"] and voices["new"]["model"] == "bulbul:v4-pro" and "flash" not in box.lower()
    assert set(voices["new"]["speakers"]) == set(LANGUAGES)
    assert {"angry", "happy", "sad"} <= set(voices["new"]["feelings"]) and voices["new"]["price_per_1000"] > 0
