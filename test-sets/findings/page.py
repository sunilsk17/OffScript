"""Writes one page listing every finding with its clips: out/findings/index.html. Private, like the findings.

    python private/findings/build.py --unpack     # audio first
    python private/findings/page.py               # then http://127.0.0.1:8000/findings/
"""
import json
from pathlib import Path

from build import CLIPS, FINDINGS, HERE

# Which clips of a finding's tests show the fault or its control. The same tests also hold other values.
FOCUS = {"F13": "µg", "F14": "½", "F16": "[½¼¾]", "F17": r"O-|AB−|\(-\)|-ve|O\+", "F18": "[↑↓]", "F19": "[⁰¹²³⁴-⁹]|µ", "F20": "−|= -7",
         "F21": r"[⁰¹²³⁴-⁹∛]|\d! =|\^", "F22": "[₀-₉]|H2SO4", "F23": r"\d+[-–]\d+ (men|people)", "F24": "FIR"}


def data():
    out = []
    for ident, title, severity, what, *_ in FINDINGS:
        rows = []
        for check in json.loads((HERE / ident / "evidence.json").read_text(encoding="utf8"))["checks"]:
            words = {}
            for step in check["steps"]:
                if step["op"] == "dict_create":
                    words[(step["response"].get("body") or {}).get("dictionary_id")] = step["request"]["args"][0]
                if "clip" not in step:
                    continue
                body = step["request"]
                used = words.get(body.get("dict_id"), {}).get(body["language_code"], {})
                rows.append({"lang": body["language_code"], "voice": body.get("speaker") or "default", "sent": body["text"], "heard": step["heard"] or "",
                             "dict": ", ".join(f"{k} → {v}" for k, v in used.items()), "clip": f"{ident}/clips/{step['clip']}",
                             "request": (step.get("response") or {}).get("request_id") or ""})
        out.append({"id": ident, "title": title, "severity": severity, "what": what, "focus": FOCUS.get(ident, ""), "rows": rows})
    return out


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Findings</title>
<style>
:root{color-scheme:light dark;--line:#8884;--soft:#8881}
body{font:15px/1.45 system-ui,sans-serif;max-width:1100px;margin:0 auto;padding:16px}
input,select{font:inherit;padding:6px 8px;border:1px solid var(--line);border-radius:6px;background:Canvas;color:CanvasText}
.bar{position:sticky;top:0;background:Canvas;padding:8px 0;display:flex;gap:8px;flex-wrap:wrap;border-bottom:1px solid var(--line);z-index:1}
details{border:1px solid var(--line);border-radius:8px;margin:8px 0;padding:0 12px}
summary{cursor:pointer;padding:10px 0;font-weight:600}
.tag{display:inline-block;font-size:12px;border-radius:4px;padding:1px 6px;margin-right:6px;background:var(--soft)}
.Critical{background:#c62828;color:#fff}.High{background:#e65100;color:#fff}.Medium{background:#f9a825;color:#000}
.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%}td,th{border-top:1px solid var(--line);padding:6px;text-align:left;vertical-align:top}
button{font:inherit;cursor:pointer;padding:2px 10px}small{opacity:.65}
</style></head><body>
<h1>Bulbul v4 Pro findings</h1>
<p><small>Private: goes to Sarvam first. "Heard" is a Saaras transcript, so play the clip before quoting it.</small></p>
<div class="bar">
<input id="q" type="search" placeholder="Search text or title"><select id="sev"><option value="">All severities</option><option>Critical</option><option>High</option><option>Medium</option></select>
<select id="lang"><option value="">All languages</option></select><label><input id="all" type="checkbox"> show every clip of each test</label>
</div>
<div id="list"></div>
<script id="data" type="application/json">__DATA__</script>
<script>
const F = JSON.parse(document.getElementById("data").textContent), $ = id => document.getElementById(id), audio = new Audio();
const el = (tag, text, cls) => { const e = document.createElement(tag); if (text != null) e.textContent = text; if (cls) e.className = cls; return e; };
[...new Set(F.flatMap(f => f.rows.map(r => r.lang)))].sort().forEach(l => $("lang").append(el("option", l)));
let playing;
audio.onended = () => playing && (playing.textContent = "▶");
function play(button, clip) {
  if (playing === button && !audio.paused) { audio.pause(); button.textContent = "▶"; return; }
  if (playing) playing.textContent = "▶";
  playing = button; button.textContent = "⏸"; audio.src = clip;
  audio.play().catch(() => button.textContent = "no audio");
}
function rowsOf(f) {
  const q = $("q").value.trim().toLowerCase(), lang = $("lang").value, focus = !$("all").checked && f.focus && new RegExp(f.focus, "u");
  const titled = (f.id + " " + f.title + " " + f.what).toLowerCase().includes(q);
  return f.rows.filter(r => (!lang || r.lang === lang) && (!focus || focus.test(r.sent)) && (titled || (r.sent + " " + r.heard).toLowerCase().includes(q)));
}
function table(rows) {
  const t = el("table"), head = t.insertRow();
  ["", "Language", "Sent", "Heard"].forEach(h => head.append(el("th", h)));
  for (const r of rows) {
    const tr = t.insertRow(), b = el("button", "▶");
    b.onclick = () => play(b, r.clip); tr.insertCell().append(b);
    const lang = tr.insertCell(); lang.append(el("div", r.lang), el("small", r.voice));
    const sent = tr.insertCell(); sent.append(el("div", r.sent)); if (r.dict) sent.append(el("small", "dictionary: " + r.dict));
    const heard = tr.insertCell(); heard.append(el("div", r.heard)); if (r.request) heard.append(el("small", "request " + r.request));
  }
  const box = el("div", null, "scroll"); box.append(t); return box;
}
function draw() {
  const open = new Set([...document.querySelectorAll("details[open]")].map(d => d.dataset.id));
  $("list").replaceChildren(...F.filter(f => !$("sev").value || f.severity === $("sev").value).map(f => {
    const rows = rowsOf(f); if (!rows.length) return null;
    const d = el("details"), s = el("summary"), body = el("div"); d.dataset.id = f.id;
    s.append(el("span", f.severity, "tag " + f.severity), document.createTextNode(f.id + ". " + f.title + " "), el("small", rows.length + " clips"));
    d.append(s, el("p", f.what), body);
    d.ontoggle = () => { if (d.open && !body.firstChild) body.append(table(rows)); };
    if (open.has(f.id)) { d.open = true; body.append(table(rows)); }
    return d;
  }).filter(Boolean));
}
for (const id of ["q", "sev", "lang", "all"]) $(id).addEventListener("input", draw);
draw();
</script></body></html>
"""

if __name__ == "__main__":
    found = data()
    CLIPS.mkdir(parents=True, exist_ok=True)
    (CLIPS / "index.html").write_text(PAGE.replace("__DATA__", json.dumps(found, ensure_ascii=False).replace("<", "\\u003c")), encoding="utf8")
    missing = [r["clip"] for f in found for r in f["rows"] if not (CLIPS / r["clip"]).exists()]
    print(len(found), "findings,", sum(len(f["rows"]) for f in found), "clips,", len(missing), "missing")
    print({f["id"]: (len(f["rows"]), sum(1 for r in f["rows"] if f["focus"] and __import__("re").search(f["focus"], r["sent"]))) for f in found})
