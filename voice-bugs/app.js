// The list comes from data/index.json. Opening a finding loads data/F58.json, and a sound loads only when it is played.
const L = { en: "English", hi: "Hindi", ta: "Tamil", te: "Telugu", bn: "Bengali", mr: "Marathi", kn: "Kannada", ml: "Malayalam", gu: "Gujarati", pa: "Punjabi", od: "Odia" };
const ORDER = { Critical: 0, High: 1, Medium: 2 }, FIRST = ["F58", "F61", "F47", "F76", "F60", "F25", "F59", "F26", "F48"], STEP = 20;
const $ = id => document.getElementById(id);
const el = (tag, name, ...parts) => { const node = document.createElement(tag); if (name) node.className = name; node.append(...parts.filter(part => part != null && part !== "")); return node; };
const count = (n, word) => `${n.toLocaleString("en-IN")} ${word}${n === 1 ? "" : "s"}`;
let all = [], hit = [], severity = "", playing = null, wanted = 0, last = "";
const loaded = {};

const human = f => f.ear === "yes" ? el("span", "ear", "✓ Confirmed by human") : f.ear === "no" ? el("span", "ear no", "Heard by human: not a bug") : null;
const real = list => list.filter(f => f.ear !== "no");   // a finding that a human did not hear is shown last and not counted

// A hidden character breaks some texts, so the page shows where it is.
const seen = text => text.replaceAll("\u200b", "[hidden character]");

// The wrong words in red. `bad` holds them in order, with | between two places.
function mark(text, bad) {
  const out = el("span");
  let rest = text;
  for (const word of (bad || "").split("|").filter(Boolean)) {
    const at = rest.indexOf(word);
    if (at < 0) continue;
    out.append(rest.slice(0, at), el("span", "w", word));
    rest = rest.slice(at + word.length);
  }
  out.append(rest);
  return out;
}

function quiet() { playing?.pause(); playing = null; }

function player(row, small) {
  const box = el("div", "player"), button = el("button", "", "▶"), note = el("span", "soft", small ? "" : "Play the sound");
  button.type = "button";
  button.setAttribute("aria-label", `Play: ${row.t.slice(0, 80)}`);
  const sound = new Audio();
  sound.preload = "none";
  sound.src = `audio/${row.a}.mp3`;
  const line = el("progress");
  line.max = 1; line.value = 0; line.setAttribute("aria-label", "How far the sound has played");
  sound.ontimeupdate = () => { line.value = sound.duration ? sound.currentTime / sound.duration : 0; note.textContent = sound.duration ? `${sound.currentTime.toFixed(1)} of ${sound.duration.toFixed(1)} s` : ""; };
  sound.onplay = () => { button.textContent = "❚❚"; };
  sound.onpause = () => { button.textContent = "▶"; };
  const failed = () => { button.textContent = "▶"; note.textContent = "The sound did not load. Try again."; };
  sound.onerror = failed;
  button.onclick = () => {
    if (!sound.paused) { sound.pause(); return; }
    if (playing !== sound) quiet();
    playing = sound;
    sound.play().catch(error => { if (error.name !== "AbortError") failed(); });
  };
  box.append(button, line, note);
  return box;
}

const say = (content, text) => el("p", `say${text.length > 110 ? " long" : ""}`, content);
function code(title, value) {
  const box = el("details", "", el("summary", "soft", title));
  box.ontoggle = () => { if (box.open && box.children.length === 1) box.append(el("pre", "", JSON.stringify(value, null, 2))); };
  return box;
}

function clips(full) {
  const box = el("div"), list = el("div"), more = el("button", "chip"), pick = el("select", "pick"), langs = [...new Set(full.rows.map(row => row.l))];
  let most = 8;
  more.type = "button";
  pick.setAttribute("aria-label", "Language of the clips");
  pick.append(new Option("All languages", ""), ...langs.map(l => new Option(L[l], l)));
  const draw = () => {
    const rows = full.rows.filter(row => !pick.value || row.l === pick.value);
    list.replaceChildren(...rows.slice(0, most).map(row => {
      const inside = el("details", "", el("summary", "soft", `${L[row.l]}, voice ${row.v}${row.d.length ? `, dictionary: ${row.d.join(", ")}` : ""}`));
      inside.ontoggle = () => { if (inside.open && inside.children.length === 1) inside.append(el("span", "lab", "Request"), el("pre", "", JSON.stringify(row.q, null, 2)), el("span", "lab", "Reply"), el("pre", "", JSON.stringify(row.r, null, 2))); };
      return el("div", "clip", el("span", "lab", "Sent"), el("q", "", seen(row.t)), el("span", "lab", "Heard"), el("q", "", row.h || "Nothing"), row.m ? el("p", "soft", row.m) : null, player(row, true), inside);
    }));
    more.hidden = rows.length <= most;
    more.textContent = `Show more (${rows.length - most} left)`;
  };
  more.onclick = () => { most += STEP; draw(); };
  pick.onchange = () => { most = 8; draw(); };
  draw();
  box.append(...(langs.length > 1 ? [pick] : []), list, more);
  return box;
}

function draw(found, full) {
  const at = hit.indexOf(found), link = (target, text) => { if (!target) return null; const a = el("a", "", text); a.href = `#${target.id}`; return a; };
  const back = el("a", "", "← All findings");
  back.href = "#";
  const main = full.rows[full.main], control = full.control == null ? null : full.rows[full.control], many = Object.keys(found.langs).length, steps = [];
  if (main.d.length) steps.push(["", "We added this dictionary", say(main.d.join(", "), ""), el("p", "soft", "A dictionary tells the voice to say one word in place of another.")]);
  steps.push(["", "We sent this text", say(seen(main.t), main.t), el("p", "soft", `${L[main.l]}, voice ${main.v}, model Bulbul v4 Pro.`), code("Show the exact request", main.q)]);
  const warned = main.r.warnings || [];
  steps.push(["", "Sarvam sent back this sound", player(main), el("p", "soft", warned.length ? `Sarvam gave this general warning: “${warned.join(" ")}”` : "Sarvam gave no warning with it."), code("Show the exact reply", main.r)]);
  steps.push(["bad", "This is what was heard", say(mark(main.h, found.bad), main.h), el("p", "", el("span", "lab", "It should say"), el("span", "g", full.should)), el("p", "soft", main.m ? `Listen to the tone, not only to the words. ${main.m}` : "Sarvam’s Saaras model wrote down the words. Play the sound to check them.")]);
  if (main.p) steps.push(["good", "The same voice in its normal tone", player({ a: main.p, t: "the same voice in its normal tone" }), el("p", "soft", "Play this, then play the sound above again. Compare the feeling.")]);
  steps.push(["bad", "What goes wrong", el("p", "", full.what)]);
  if (control) steps.push(["good", "A similar sentence, written another way, is right", say(seen(control.t), control.t), player(control), el("p", "", el("span", "lab", "Heard"), el("span", "g", control.h))]);
  steps.push(["", many > 1 ? `We tried it in ${many} languages` : "We tried it in one language", el("p", "langs", ...Object.entries(found.langs).sort((a, b) => b[1] - a[1]).map(([l, n]) => el("span", "", `${L[l]} `, el("span", "soft", count(n, "clip")))))]);
  steps.push(["", `All ${count(found.clips, "clip")}`, clips(full)]);
  steps.push(["", "Try it yourself", el("p", "", "This sends the same text to the real voice. It needs your own Sarvam key, and it costs money."), el("pre", "", `python replay.py ${found.id}`)]);
  const title = el("h1", "", found.title);
  title.tabIndex = -1;
  $("one").replaceChildren(...[el("nav", "nav", back, link(hit[at - 1], "Previous"), at < 0 ? null : link(hit[at + 1], "Next")), title,
    el("p", "soft", el("span", found.sev, `${found.sev}. `), `${found.id}, ${found.topic.toLowerCase()}. `, human(found) || ""),
    el("ol", "", ...steps.map(([tone, name, ...parts], i) => el("li", tone, el("span", "n", String(i + 1)), el("h2", "", name), ...parts)))].filter(Boolean));
  document.title = `${found.id}: ${found.title}`;
  scrollTo(0, 0);
  title.focus({ preventScroll: true });
}

async function route() {
  quiet();
  const id = location.hash.slice(1), found = all.find(f => f.id === id), turn = ++wanted;
  $("home").hidden = !!found;
  $("one").hidden = !found;
  if (!found) {
    document.title = "OffScript voice bugs: where an Indian-language voice says the wrong thing";
    if (last) document.querySelector(`[data-id="${last}"]`)?.scrollIntoView({ block: "center" });
    return;
  }
  last = id;
  try {
    if (!loaded[id]) { $("one").replaceChildren(el("p", "soft", "Loading the evidence.")); loaded[id] = await get(`data/${id}.json`); }
    if (turn === wanted) draw(found, loaded[id]);
  } catch {
    if (turn !== wanted) return;
    const back = el("a", "", "← All findings"), again = el("button", "chip", "Try again");
    back.href = "#"; again.onclick = route;
    $("one").replaceChildren(el("nav", "nav", back), el("p", "fail", "The evidence did not load. Check your connection."), again);
  }
}

async function get(path) {
  const reply = await fetch(path);
  if (!reply.ok) throw new Error(String(reply.status));
  return reply.json();
}

function list() {
  const q = $("q").value.trim().toLowerCase(), topic = $("topic").value, lang = $("lang").value, by = $("ear").checked;
  hit = all.filter(f => (!severity || f.sev === severity) && (!topic || f.topic === topic) && (!lang || f.langs[lang]) && (!by || f.ear === "yes")
    && (!q || f.id.toLowerCase() === q || [f.title, f.topic, f.t, f.h, f.find, ...Object.keys(f.langs).map(l => L[l])].join(" ").toLowerCase().includes(q)));
  $("count").textContent = hit.length ? count(real(hit).length, "finding") + (hit.length > real(hit).length ? `, and ${hit.length - real(hit).length} that is not a bug` : "") : "No finding matches. Clear the search or pick another topic.";
  const head = el("div", "row head", el("span", "", "S.No."), el("span", "", "ID"), el("span", "", "Finding"), el("span", "sev", "Level"));
  $("list").replaceChildren(...(hit.length ? [head] : []), ...hit.map((f, i) => {
    const row = el("a", "row", el("span", "no", String(i + 1)), el("span", "id", f.id), el("span", "t", f.title, human(f) || ""), el("span", `sev ${f.sev}`, f.sev), el("span", "go", "›"),
      el("span", "pair", el("span", "", "Sent"), el("q", "", seen(f.t)), el("span", "", "Heard"), el("span", "", el("q", "", mark(f.h, f.bad)), f.m && !f.bad ? el("span", "w", " in the wrong tone") : null)));
    row.href = `#${f.id}`;
    row.dataset.id = f.id;
    return row;
  }));
  $("sev").replaceChildren(...["", "Critical", "High", "Medium"].map(s => {
    const chip = el("button", "chip", `${s || "All"} ${real(all).filter(f => !s || f.sev === s).length}`);
    chip.type = "button";
    chip.setAttribute("aria-pressed", s === severity);
    chip.onclick = () => { severity = s; list(); };
    return chip;
  }));
}

(async () => {
  try {
    const data = await get("data/index.json"), rank = f => { const i = FIRST.indexOf(f.id); return f.ear === "no" ? 99 : i < 0 || !f.ear ? FIRST.length : i; };
    all = data.findings.sort((a, b) => rank(a) - rank(b) || ORDER[a.sev] - ORDER[b.sev] || !a.ear - !b.ear || b.n - a.n);
    $("facts").textContent = `${count(real(all).length, "finding")}, ${all.every(f => f.ear === "yes") ? "all" : all.filter(f => f.ear === "yes").length} confirmed by human. ${count(data.clips, "clip")}, 11 languages. Tested from 26 to 29 December 2026.`;
  } catch {
    $("count").textContent = "The findings did not load. Check your connection, then reload the page.";
    return;
  }
  document.querySelector(".only").hidden = all.every(f => f.ear === "yes");
  for (const topic of [...new Set(all.map(f => f.topic))].sort()) $("topic").append(new Option(topic, topic));
  for (const [l, name] of Object.entries(L)) $("lang").append(new Option(name, l));
  for (const id of ["q", "topic", "lang", "ear"]) $(id).oninput = list;
  list();
  addEventListener("hashchange", route);
  route();
})();
