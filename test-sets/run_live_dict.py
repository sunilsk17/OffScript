import json, sys, time
from pathlib import Path
sys.path.insert(0, 'live'); sys.path.insert(0, '.')
import bridge
keys = sys.argv[1], sys.argv[2]
k1 = Path(keys[0]).read_text().strip(); k2 = Path(keys[1]).read_text().strip()
settings = Path('/tmp/claude-1000/voice.toml').read_text()
ideas = json.loads(Path('private/dictionary_ideas.json').read_text(encoding='utf8'))
fixed = ["C1-x1","C1-x2","C1-x3","C2-x1","C2-x2","C2-x3","C2-x4"]
queue = {"ids": fixed, "specs": ideas, "seeds": [], "rounds": 0, "auto": False, "listen": True, "past": [], "fixes": {}}
events=[]
def tell(s):
    try: d=json.loads(s)
    except Exception: return
    events.append(d)
    if d.get("type")=="loop" and d.get("kind")=="check":
        print(f"  {d.get('status'):8} {d.get('id'):6} {str(d.get('title'))[:60]} | {str(d.get('detail'))[:90]}", flush=True)
    if d.get("type")=="loop" and d.get("kind") in ("stage","sending"):
        pass
    if d.get("type")=="log": print("  LOG", d.get("text")[:120], flush=True)
t0=time.time()
try:
    bridge.run_loop(True, k1, settings, "en-IN", "payment", "api", 0, 10, 30, 7, tell,
                    second_key=k2, owner=True, ideas_key="", queue=json.dumps(queue), share=False)
except Exception as e:
    print("ERROR", type(e).__name__, e, flush=True)
done=[d for d in events if d.get("kind")=="done"]
if done:
    d=done[0]
    print("\nDONE why:", d.get("why"), "spent ₹", round(sum((d.get('costs') or {}).values()),3), "calls", d.get("calls"), "took(s)", round(time.time()-t0,1))
checks=[d for d in events if d.get("kind")=="check"]
from collections import Counter
print("summary", dict(Counter(c.get("status") for c in checks)), "of", len(checks))
