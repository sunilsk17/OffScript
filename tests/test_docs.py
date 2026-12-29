"""The README and BUGS.md must say what the data says, and their links must lead somewhere."""
import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "voice-bugs" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_readme_never_says_more_than_the_data():
    """The list grows, so the README gives the count of one evening. New findings must not break this."""
    facts, readme = load("facts").facts(), (ROOT / "README.md").read_text(encoding="utf8")
    said = {"Findings": r"\*\*Findings\*\* \| \*\*(\d+)\*\*", "Clips": r"\*\*([\d,]+) clips\*\*", "Different texts": r"\*\*([\d,]+) different texts\*\*",
            "Speaker voices": r"(\d+) speaker voices", "Checks in test-sets": r"\[([\d,]+) checks"}
    for name, words in said.items():
        assert int(re.search(words, readme)[1].replace(",", "")) <= facts[name], name
    assert int(re.search(r"found (\d+)\+ voice bugs", readme)[1]) <= facts["Findings"]
    assert not facts["Clips with no sound file"]


def test_bugs_md_can_be_made_from_the_data_and_new_findings_get_a_place():
    bugs = load("build_bugs")
    clips, found = bugs.load(ROOT)
    found["F9999"] = {**found["F48"], "id": "F9999"}
    bugs.check(found)
    text = bugs.build(clips, found)
    assert "## Newest" in text and all(f"[{name}](" in text for name in found)


def test_links_in_the_docs_lead_somewhere():
    for page in (ROOT / "README.md", ROOT / "BUGS.md", *ROOT.glob("docs/*.md"), *(ROOT / f / "README.md" for f in ("voice-bugs", "ear_check", "test-sets"))):
        for link in re.findall(r"\]\((?!https?:|mailto:)([^)#]+)", page.read_text(encoding="utf8")):
            assert (page.parent / link).exists(), f"{page.name}: {link}"
