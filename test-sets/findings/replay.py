"""Sends a finding's requests again, exactly as before, and shows what is heard now next to what was heard then.

    python private/findings/replay.py F3              # one finding. Real API, costs money. Needs SARVAM_API_KEY
    python private/findings/replay.py F1 N-1 N-89     # only these checks
    python private/findings/replay.py F3 --show       # offline: print the stored requests and transcripts
"""
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent))


def replay(api, check, folder):
    """New dictionaries stand in for the old ids. Every dictionary made here is deleted again."""
    ids, made, rows = {}, [], []
    try:
        for number, step in enumerate(check["steps"], 1):
            op, body = step["op"], step["request"]
            if op == "dict_create":
                new = api.dict_create(body["args"][0]).made_id
                old = (step["response"].get("body") or {}).get("dictionary_id")
                if new:
                    ids[old] = new
                    made.append(new)
                elif old:
                    raise RuntimeError("could not create the dictionary (is the account at its limit of 10?)")
            elif op == "dict_update":
                api.dict_update(ids[body["args"][0]], body["args"][1])
            elif op == "speak" and "clip" in step:
                sent = {**body, **({"dict_id": ids[body["dict_id"]]} if body.get("dict_id") else {})}
                wav, _ = api.speak(sent)
                name = f"{check['check']}-{number}.wav"
                (folder / name).write_bytes(wav)
                rows.append({"check": check["check"], "text": body["text"], "dictionary": bool(body.get("dict_id")), "before": step["heard"],
                             "now": api.listen(wav, body["language_code"])["text"], "clip": name})
    finally:
        for dict_id in made:
            api.dict_delete(dict_id)
    return rows


def main(argv):
    show = "--show" in argv
    argv = [a for a in argv if a != "--show"]
    if not argv:
        sys.exit(__doc__)
    ident, wanted = argv[0], set(argv[1:])
    data = json.loads((HERE / ident / "evidence.json").read_text(encoding="utf8"))
    checks = [c for c in data["checks"] if not wanted or c["check"] in wanted]
    print(ident, data["title"])
    if show:
        for check in checks:
            for step in check["steps"]:
                if "clip" in step:
                    print(f"  {check['check']} {'+dictionary ' if step['request'].get('dict_id') else ''}sent {step['request']['text']!r}\n      heard {step['heard']!r}  (out/findings/{ident}/clips/{step['clip']})")
        return
    from offscript.sarvam import Sarvam
    if not (key := os.environ.get("SARVAM_API_KEY")):
        sys.exit("Set SARVAM_API_KEY. Nothing was sent.")
    folder = HERE.parent.parent / "out" / "findings" / ident / f"replay-{time.strftime('%Y-%m-%d-%H%M%S')}"      # audio stays out of private/
    folder.mkdir(parents=True)
    api, rows = Sarvam(key), []
    for check in checks:
        for row in replay(api, check, folder):
            rows.append(row)
            same = "same as before" if row["now"] == row["before"] else "DIFFERENT"
            print(f"  {row['check']} {'+dictionary ' if row['dictionary'] else ''}{row['text']!r}\n      before {row['before']!r}\n      now    {row['now']!r}  [{same}]")
        (folder / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf8")
    print("Saved:", folder)


if __name__ == "__main__":
    main(sys.argv[1:])
