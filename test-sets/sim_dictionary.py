"""Free: runs the dictionary ideas and the built-in C1/C2 checks on the pretend service, healthy and with each planted fault."""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from offscript import spec, surface as s
from offscript.budget import Budget, speech_cost
from offscript.fake import FakeSarvam, voices
from offscript.lab import Lab
ideas = json.loads(Path(__file__).with_name("dictionary_ideas.json").read_text(encoding="utf8"))
for i in ideas:
    if p := spec.problems(i, 500): print("PROBLEM", i["title"], p)
chars = sum(len(st["text"]) for i in ideas for st in i["steps"] if st["op"] == "speak")
print(len(ideas), "ideas,", sum(st["op"] == "speak" for i in ideas for st in i["steps"]), "clips,", chars, "characters")
fixed = [c.id for c in s.CHECKS if c.id[:2] in ("C1", "C2")]
for bug in ("", "dictleak", "dictread", "dictuse", "dictedit", "staledict", "idnorm", "silentswap", "dicttag", "greedy"):
    told, fake = [], FakeSarvam((bug,) if bug else (), 3, often=1)
    with tempfile.TemporaryDirectory() as d:
        s.Surface(Lab(fake, voices(), Budget(1e9), Path(d)), "en-IN", "payment", 1, None, lambda k, **m: told.append((k, m)), other=fake.other(), owner_ok=True,
                  queue={"ids": fixed, "specs": json.loads(json.dumps(ideas))}).run()
    r = [m for k, m in told if k == "check"]
    print(f"\n== {bug or 'healthy'}:", {x: sum(m["status"] == x for m in r) for x in {m["status"] for m in r}}, "left over", len(fake.cloud["dicts"]))
    for m in r:
        if m["status"] != "held": print("  ", m["status"], m["id"], m["title"], "|", m["detail"][:130])
