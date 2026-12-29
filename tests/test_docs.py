"""The README and BUGS.md must say what the data says, and their links must lead somewhere."""
import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "voice-bugs" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def newer_findings_than(page):
    """New findings can arrive before the pages are updated: python voice-bugs/build_bugs.py, then the counts in the README."""
    count = int(re.search(r"(\d+) (?:voice bugs|findings)", (ROOT / page).read_text(encoding="utf8"))[1])
    return load("facts").facts()["Findings"] > count


def test_the_readme_says_what_the_data_says():
    if newer_findings_than("README.md"):
        pytest.skip("New findings are not in the README yet")
    facts, readme = load("facts").facts(), (ROOT / "README.md").read_text(encoding="utf8")
    high = facts["Critical, high, medium"].split(", ")
    for words in (f"found {facts['Findings']} voice bugs", f"{high[0]} critical, {high[1]} high, {high[2]} medium", f"**{facts['Clips']:,} clips**", f"{facts['Clips with their own Sarvam request ID']:,} of them",
                  f"**{facts['Different texts']:,} different texts**, {facts['Speaker voices']} speaker voices", f"{facts['Checks in test-sets']:,} checks",
                  f"{facts['Findings with clips in 5 or more']} findings were tested in five or more languages, and {facts['Findings with clips in all 11 languages']} in all {facts['Languages']}"):
        assert words in readme, words
    assert not facts["Clips with no sound file"]
    assert facts["Marked as confirmed by human"] == facts["Findings"]


def test_bugs_md_is_made_from_the_data():
    if newer_findings_than("BUGS.md"):
        pytest.skip("New findings are not in BUGS.md yet")
    bugs = load("build_bugs")
    clips, found = bugs.load(ROOT)
    bugs.check(found)
    assert bugs.build(clips, found) == (ROOT / "BUGS.md").read_text(encoding="utf8"), "run python voice-bugs/build_bugs.py"


def test_links_in_the_docs_lead_somewhere():
    for page in (ROOT / "README.md", ROOT / "BUGS.md", *ROOT.glob("docs/*.md"), *(ROOT / f / "README.md" for f in ("voice-bugs", "ear_check", "test-sets"))):
        for link in re.findall(r"\]\((?!https?:|mailto:)([^)#]+)", page.read_text(encoding="utf8")):
            assert (page.parent / link).exists(), f"{page.name}: {link}"
