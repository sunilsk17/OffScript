"""Counts the numbers in the README again from the data in this folder. Free and offline: python voice-bugs/facts.py"""
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent


def facts():
    index = json.loads((HERE / "data" / "index.json").read_text(encoding="utf8"))
    findings, clips = index["findings"], {}
    for finding in findings:
        for row in json.loads((HERE / "data" / f"{finding['id']}.json").read_text(encoding="utf8"))["rows"]:
            clips[row["a"]] = row  # a clip can be evidence for more than one finding, and counts once here
    level = Counter(f["sev"] for f in findings)
    tests = [json.loads(p.read_text(encoding="utf8")) for p in sorted((HERE.parent / "test-sets").glob("*.json"))]
    return {
        "Findings": len(findings),
        "Critical, high, medium": f"{level['Critical']}, {level['High']}, {level['Medium']}",
        "Marked as confirmed by human": sum(f.get("ear") == "yes" for f in findings),
        "Clips": len(clips),
        "Clips with their own Sarvam request ID": len({row["r"]["request_id"] for row in clips.values() if "request_id" in row["r"]}),
        "Clips with no sound file": sum(not (HERE / "audio" / f"{name}.mp3").exists() for name in clips),
        "Different texts": len({row["t"] for row in clips.values()}),
        "Speaker voices": len({row["q"].get("speaker") for row in clips.values()}),
        "Languages": len({row["l"] for row in clips.values()}),
        "Findings with clips in all 11 languages": sum(len(f["langs"]) == 11 for f in findings),
        "Findings with clips in 5 or more": sum(len(f["langs"]) >= 5 for f in findings),
        "Checks in test-sets": sum("steps" in c for t in tests if isinstance(t, list) for c in t if isinstance(c, dict)),
    }


if __name__ == "__main__":
    for name, value in facts().items():
        print(f"{name:42}{value:>12,}" if isinstance(value, int) else f"{name:42}{value:>12}")
