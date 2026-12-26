// The debug log: everything the page asks for, every request and answer, and full errors. Kept in memory, and saved with each run in this browser.

const Debug = (() => {
  const MOST = 4000, SHOWN = 500, list = [], keys = new Set(), picks = { level: "", area: "", text: "", run: "" };
  let waiting, old = null;

  // Keys are never logged on purpose. This also removes one that turns up inside some other text.
  function clean(text) {
    for (const name of ["key", "key2", "ideas", "vaultkey", "teamcode"]) { const value = document.getElementById("start")?.elements[name]?.value.trim(); if (value?.length > 5) keys.add(value); }
    if (typeof Server !== "undefined" && Server.code()) keys.add(Server.code());
    for (const key of keys) text = text.replaceAll(key, "[key removed]");
    return text;
  }
  function add(level, area, text, data) {
    let kept;
    try { kept = data === undefined ? undefined : JSON.parse(clean(JSON.stringify(data, (name, value) => value instanceof Uint8Array ? `<${value.length} bytes>` : value))); } catch { kept = "(could not be shown)"; }
    list.push({ at: Date.now(), level, area, text: clean(String(text)), ...(kept === undefined ? {} : { data: kept }) });
    if (list.length > MOST) list.splice(0, list.length - MOST);
    if (!document.getElementById("view-debug")?.hidden) { clearTimeout(waiting); waiting = setTimeout(draw, 200); }
  }

  // Everything the worker says
  function from(data) {
    if (data.type === "debug") return add(data.level, data.area, data.text, data.data);
    if (data.type === "sound" || data.type === "take" || data.type === "proof_clip") return add("info", "run", `Sound received${data.name ? `: ${data.name}` : ""}, ${data.bytes?.length || 0} bytes`);
    if (/failed$/.test(data.type)) return add("error", "engine", `${data.during || data.type} failed: ${data.text}`, { trace: data.trace });
    if (data.type !== "loop") return add("info", "engine", `Answer: ${data.type}`, data.type === "ready" ? undefined : data);
    const { type, kind, made, spent, evidence, ...rest } = data;
    if (kind === "check") return add(["broke", "unclear", "invalid"].includes(data.status) ? "warn" : "info", "check", `${data.id} ${data.status}: ${data.detail}`, { ...rest, requests: evidence?.length || 0, spent });
    add(kind === "log" && /could not|dropped|no answer/i.test(data.text) ? "warn" : "info", "run", kind === "busy" ? `Calling: ${data.role}` : kind === "doing" ? `Now: ${data.check || data.stage}${data.take ? `, take ${data.take} of ${data.of}` : ""}` : kind === "sending" ? `Sending: ${data.op}` : `${kind}${data.text ? `: ${data.text}` : data.why ? `: ${data.why}` : ""}`, kind === "busy" ? undefined : { ...rest, spent });
  }
  // Everything the page asks the worker for, without the keys
  function tap(worker) {
    const send = worker.postMessage.bind(worker);
    worker.postMessage = (message, ...more) => {
      const { key, key2, ideas, sound, plain, past, notes, ...rest } = message;
      add("info", "page", `Asked the engine to: ${message.type}`, { ...rest, keys: { sarvam: Boolean(key), second: Boolean(key2), deepseek: Boolean(ideas) } });
      send(message, ...more);
    };
  }
  addEventListener("error", event => add("error", "page", event.message, { where: `${event.filename}:${event.lineno}`, trace: event.error?.stack }));
  addEventListener("unhandledrejection", event => add("error", "page", String(event.reason?.message || event.reason), { trace: event.reason?.stack }));

  const since = time => list.filter(entry => entry.at >= time);
  const clock = at => { const d = new Date(at); return `${d.toLocaleTimeString([], { hour12: false })}.${String(d.getMilliseconds()).padStart(3, "0")}`; };
  const entries = () => (old ? old.debug : list).filter(entry => (!picks.level || entry.level === "error" || (picks.level === "warn" && entry.level === "warn")) && (!picks.area || entry.area === picks.area) && (!picks.text || (entry.text + JSON.stringify(entry.data || "")).toLowerCase().includes(picks.text.toLowerCase())));
  const lines = items => items.map(entry => `${new Date(entry.at).toISOString()} ${entry.level.toUpperCase().padEnd(5)} ${entry.area.padEnd(6)} ${entry.text}${entry.data ? `\n    ${JSON.stringify(entry.data)}` : ""}`).join("\n");
  function report() {
    const f = setup(), used = old?.settings;
    const facts = { page: location.origin, browser: navigator.userAgent, log: old ? `saved run ${old.id}` : "this session", engine: document.getElementById("engine-text").textContent, settings: used || { mode: f.mode.value, goal: f.goal.value, language: f.language?.value, limit: f.limit.value }, voice: old ? undefined : f.voice.value };
    return `OffScript debug log\n${clean(JSON.stringify(facts, null, 2))}\n\n${lines(entries())}\n`;
  }

  function draw() {
    const items = entries(), box = $("debug-list"), open = new Set([...box.querySelectorAll("details[open]")].map(node => node.dataset.at));
    $("debug-about").textContent = `${items.length} of ${(old ? old.debug : list).length} entries${items.length > SHOWN ? `, the last ${SHOWN} shown. The download has them all` : ""}. Newest first.`;
    box.replaceChildren(...items.slice(-SHOWN).reverse().map((entry, index) => {
      const head = [make("time", { textContent: clock(entry.at) }), make("b", { textContent: entry.area }), make("span", { textContent: entry.text })];
      if (!entry.data) return make("div", { className: `debug-line ${entry.level}` }, head);
      const node = make("details", { className: `debug-line ${entry.level}` }, make("summary", {}, head)), id = `${entry.at}-${entry.text}`;
      node.dataset.at = id;
      const fill = () => { if (node.open && node.childElementCount === 1) node.append(make("pre", { textContent: [entry.data.trace, JSON.stringify({ ...entry.data, trace: undefined }, null, 2)].filter(text => text && text !== "{}").join("\n") })); };
      node.ontoggle = fill;
      if (open.has(id)) { node.open = true; fill(); }
      return node;
    }));
  }
  async function show() {
    const runs = [...await Store.runs(), ...Store.borrowed()].filter(run => run.debug?.length);
    old = runs.find(run => run.id === picks.run) || null;
    const select = (label, id, values, after = draw) => make("label", {}, label, make("select", { onchange: event => { picks[id] = event.target.value; after(); } }, values.map(([value, text]) => make("option", { value, textContent: text, selected: picks[id] === value }))));
    $("debug-bar").replaceChildren(
      select("Log of", "run", [["", "This session"], ...runs.map(run => [run.id, `${GOALS[run.settings?.goal] || "Run"}, ${when(run.created)}`])], show),
      select("Show", "level", [["", "Everything"], ["warn", "Warnings and errors"], ["error", "Errors only"]]),
      select("Part", "area", [["", "All"], ["http", "Requests to services"], ["store", "Storing runs"], ["check", "Check verdicts"], ["run", "Run steps"], ["engine", "Engine"], ["page", "Page"]]),
      make("label", {}, "Search", make("input", { type: "search", value: picks.text, oninput: event => { picks.text = event.target.value; draw(); } })),
      button("Copy", async event => { const node = event.target; try { await navigator.clipboard.writeText(report()); node.textContent = "Copied"; } catch { node.textContent = "Could not copy. Download it"; } setTimeout(() => { node.textContent = "Copy"; }, 1800); }, { className: "plain" }),
      button("Download", () => saveFile(report(), `offscript-debug-${new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-")}.txt`, "text/plain"), { className: "plain" }));
    draw();
  }
  return { add, from, tap, since, show, report };
})();
