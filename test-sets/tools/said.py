"""What the voice was sent and what was heard, for each check of a saved run. python private/tools/said.py RUN_FOLDER"""
import json, sys
from pathlib import Path
d = json.loads((Path(sys.argv[1]) / "run.json").read_text())
for e in d["events"]:
    if e.get("kind") != "check": continue
    print(f"\n## {e['id']} [{e['status']}] {e.get('language','')} {e['title']}")
    sent, heard = {}, {}
    for s in e.get("evidence") or []:
        if s["op"] == "speak":
            r = s["request"]; sent.setdefault((r.get("text"), r.get("speaker"), r.get("pace")), []).append(s.get("clip"))
        if s["op"] == "listen": heard.setdefault(s.get("clip"), []).append((s.get("response") or {}).get("text"))
    for (t, v, p), clips in sent.items():
        out = [h for c in clips for h in heard.get(c, ["(not heard)"])]
        print("  ", str(t).replace("\n", "⏎"), f"@{p}" if p else "", "=>", " || ".join(dict.fromkeys(map(str, out))), f"x{len(out)}")
