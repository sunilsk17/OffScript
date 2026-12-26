// Every hypothesis, its path from idea to result, the scout that writes new ones, and the queue for the next run.
// Queue, scouted ideas and settings live in this browser only.
const Hypotheses = (() => {
  const store = (key, fallback) => { try { return JSON.parse(localStorage.getItem(key)) ?? fallback; } catch { return fallback; } };
  const save = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); } catch { memory[key] = value; } };
  const memory = {};
  const get = (key, fallback) => memory[key] ?? store(key, fallback);
  const QUEUE = "offscript-queue", IMPORTED = "offscript-imported", IDEAS = "offscript-ideas", OPTIONS = "offscript-scout";
  const queue = () => get(QUEUE, { keys: [], specs: {} }), options = () => ({ mode: "manual", count: 5, listen: false, ...get(OPTIONS, {}) });
  const picks = { text: "", seed: "", origin: "", status: "", queue: "" };
  const SAYS = { held: "Held", broke: "Broke", noted: "Noted", unclear: "No clear answer", skipped: "Not run", survived: "Survived", wrong: "Ruled out", open: "Open" };
  const GOOD = ["held", "noted", "survived"];
  const NEEDS = { "second key": "A second key", feelings: "Feelings in the voice settings", flash: "A Flash voice", owner: "The owner's OK", websocket: "The command line" };
  const REQUIRES = { two_keys: "second key", one_key: "" };
  let cache = { rows: [], past: [] }, note = "", busy = false;

  // One row per built-in check, scouted idea, imported idea and agent cause. The newest result wins.
  async function rows() {
    const list = (about.hypotheses || []).map(item => ({ ...item, key: item.id, origin: "Built-in", tested: 0 })), byKey = new Map(list.map(row => [row.key, row]));
    const add = row => { byKey.set(row.key, row); list.push(row); return row; };
    for (const item of get(IDEAS, [])) add({ key: item.key, id: "New", seed: item.spec.seed || "new", title: item.spec.title, asks: item.spec.asks, axis: item.spec.axis, severity: item.spec.severity || "low", needs: "", spec: item.spec, origin: "Scout", by: item.by, tested: 0 });
    for (const item of get(IMPORTED, [])) {
      if (!byKey.has(item.id)) add({ key: `scout:${item.id}`, id: item.id, seed: String(item.id).split("-")[0], title: item.mechanism, asks: item.why || "", needs: REQUIRES[item.requires] ?? "", severity: item.severity_if_confirmed || "low", origin: "Imported", item: { id: item.id, mechanism: item.mechanism, why: item.why }, tested: 0 });
    }
    for (const run of await Store.runs()) {
      const start = run.events.find(e => e.kind === "start") || {}, goal = GOALS[start.goal] || "Run", sim = start.live === false;
      const planned = new Map(run.events.filter(e => e.kind === "checks").flatMap(e => e.checks).map(item => [item.id, item]));
      let failing = "";
      for (const event of run.events) {
        if (event.kind === "ideas") failing = event.check;
        if (event.kind === "ideas" || event.kind === "settled") {
          for (const idea of event.ideas.filter(idea => idea.when)) {
            const key = `cause:${failing}|${idea.says}`, row = byKey.get(key) || add({ key, id: "Cause", seed: goal, title: idea.says, asks: `Does this explain "${fault(failing)}"? Suggested by ${idea.by}.`, needs: "", severity: "", origin: "Agent", tested: 0 });
            if (event.kind === "settled") row.tested += 1;
            if (!row.last || (event.kind === "settled" && row.last.run === run.id && row.last.status === "open")) row.last = { status: idea.state, detail: idea.state === "survived" ? "It explained every result." : idea.state === "wrong" ? "A result did not fit it." : "Still being tested when the run ended.", rows: [], at: run.created, sim, run: run.id };
          }
        }
        if (event.kind !== "check") continue;
        const plan = planned.get(event.id) || {}, key = /^N-/.test(event.id) ? `idea:${event.title}` : event.id;
        let row = byKey.get(key);
        if (!row) {
          if (!plan.spec) continue;
          row = add({ key, id: "New", seed: plan.seed || "new", title: event.title, asks: event.asks, axis: plan.axis, severity: event.severity || plan.severity || "low", needs: "", spec: plan.spec, origin: "Scout", by: plan.needs, tested: 0 });
        }
        if (event.status !== "skipped") row.tested += 1;
        row.last ||= { status: event.status, detail: event.detail, severity: event.severity, rows: event.rows || [], at: run.created, sim, run: run.id };
      }
    }
    return list;
  }

  const statusOf = row => row.last ? SAYS[row.last.status] || row.last.status : "Not tested yet";
  const tone = row => row.last?.status === "broke" ? "bad" : GOOD.includes(row.last?.status) ? "good" : row.last?.status === "unclear" ? "warm" : "";

  // The queue
  function chosen() {
    const q = queue(), pick = prefix => q.keys.filter(key => key.startsWith(prefix)).map(key => q.specs[key]).filter(Boolean);
    return { ids: q.keys.filter(key => !/^(idea|scout):/.test(key)), specs: pick("idea:"), seeds: pick("scout:") };
  }
  const count = () => queue().keys.length;
  function queueText(rounds) {
    const o = options(), past = cache.past;
    return JSON.stringify({ ...chosen(), rounds: o.mode === "auto" ? 20 : Number.isFinite(rounds) ? rounds : 2, auto: o.mode === "auto", listen: o.listen, past });
  }
  function describe() {
    const o = options();
    $("queue-note").textContent = o.mode === "auto" ? "Scout is in Auto mode: it keeps writing, testing and following up until you press Stop or the spending limit is reached."
      : count() ? `${count()} queued hypotheses will run instead of the full list, with no follow-up rounds. Change the queue under Hypotheses.` : "Nothing is queued, so every check runs, then Scout writes, tests and follows up new ideas for the rounds set below.";
  }
  function toggle(row, on) {
    const q = queue(), has = q.keys.includes(row.key);
    if (on === undefined) on = !has;
    if (on && !has) { q.keys.push(row.key); if (row.spec || row.item) q.specs[row.key] = row.spec || row.item; }
    if (!on && has) q.keys = q.keys.filter(key => key !== row.key);
    save(QUEUE, q);
  }
  const queueable = row => row.origin !== "Agent";

  // What the last results say, for Scout to read
  const pastOf = (list, live) => list.filter(row => row.last && !(live && row.last.sim) && (row.origin !== "Agent" || row.last.status === "survived")).map(row => ({ title: row.title, status: row.last.status, detail: String(row.last.detail || "").slice(0, 200), spec: row.spec }))
    .sort((a, b) => (b.status === "broke") - (a.status === "broke")).slice(0, 30);

  // Scout
  function scoutNow() {
    const f = setup(), o = options(), live = f.mode.value === "live";
    if (!ready) return problem("hyp-problem", "The page is still loading.");
    problem("hyp-problem");
    busy = true;
    note = "Scout is writing ideas…";
    render();
    worker.postMessage({ type: "scout", live, ideas: f.ideas.value.trim(), settings: f.voice.value, count: o.count, second: live ? Boolean(f.key2.value.trim()) : true, past: JSON.stringify(cache.past) });
  }
  function scouted(data) {
    busy = false;
    const ideas = get(IDEAS, []), q = queue();
    for (const spec of data.ideas) {
      const key = `idea:${spec.title}`;
      if (!ideas.some(item => item.key === key)) ideas.push({ key, spec, by: data.by, at: Date.now() });
      if (!q.keys.includes(key)) q.keys.push(key);
      q.specs[key] = spec;
    }
    save(IDEAS, ideas);
    save(QUEUE, q);
    note = `Scout (${data.by}) wrote ${data.ideas.length} ${data.ideas.length === 1 ? "idea" : "ideas"} and queued ${data.ideas.length === 1 ? "it" : "them"}.${data.dropped.length ? ` ${data.dropped.length} dropped by the scope check: ${data.dropped[0].why}.` : ""}`;
    show();
  }
  function scoutFailed(text) { busy = false; note = ""; problem("hyp-problem", text); render(); }
  function startRun() {
    location.hash = "new";
    setup().goal.value = "api";
    setupReady();
    $("start").requestSubmit();
  }
  function setOption(change) { save(OPTIONS, { ...options(), ...change }); describe(); render(); }

  // Import what `harness scout --out` wrote. Ideas no check covers go straight into the queue.
  async function importScout(event) {
    const [file] = event.target.files;
    event.target.value = "";
    if (!file) return;
    let items;
    try { items = JSON.parse(await file.text()); } catch { items = null; }
    if (!Array.isArray(items) || !items.every(item => item && item.id && item.mechanism)) return problem("hyp-problem", "That is not a scout file. Make one with: harness scout --out hypotheses.json");
    problem("hyp-problem");
    const have = new Map(get(IMPORTED, []).map(item => [item.id, item]));
    items.forEach(item => have.set(item.id, item));
    save(IMPORTED, [...have.values()]);
    const covered = new Set((about.hypotheses || []).map(item => item.id)), q = queue(), fresh = items.filter(item => !covered.has(item.id));
    for (const item of fresh) {
      if (!q.keys.includes(`scout:${item.id}`)) q.keys.push(`scout:${item.id}`);
      q.specs[`scout:${item.id}`] = { id: item.id, mechanism: item.mechanism, why: item.why };
    }
    save(QUEUE, q);
    note = `Imported ${items.length} from the scout file. ${fresh.length} had no check yet, so they are queued for Scout to turn into checks.`;
    show();
  }

  // Drawing
  const fit = (row, queued) => (!picks.text || `${row.id} ${row.title} ${row.asks}`.toLowerCase().includes(picks.text.toLowerCase())) && (!picks.seed || row.seed === picks.seed)
    && (!picks.origin || row.origin === picks.origin) && (!picks.status || (picks.status === "Passed" ? GOOD.includes(row.last?.status) : picks.status === "Tested" ? row.tested : statusOf(row) === picks.status))
    && (!picks.queue || (picks.queue === "queued") === queued.has(row.key));

  function flow(all, queued) {
    const tiles = [["Ideas written", all.filter(r => r.origin === "Scout" || r.origin === "Imported").length, "Scout", { origin: "Scout" }, ""], ["Queued", queued.size, "Queue", { queue: "queued" }, ""],
      ["Tested", all.filter(r => r.tested).length, "Test", { status: "Tested" }, ""], ["Passed", all.filter(r => GOOD.includes(r.last?.status)).length, "Judge", { status: "Passed" }, "good"],
      ["Findings", all.filter(r => r.last?.status === "broke").length, "Result", { status: "Broke" }, "bad"]];
    $("hyp-flow").replaceChildren(...tiles.map(([label, value, , change, tint]) => {
      const on = Object.entries(change).every(([k, v]) => picks[k] === v);
      return make("li", { className: tint }, make("button", { type: "button", ariaPressed: String(on), onclick: () => { for (const key of Object.keys(picks)) picks[key] = on ? "" : (change[key] ?? (key === "text" ? picks.text : "")); show(); } }, make("b", { textContent: value }), make("span", { textContent: label })));
    }));
  }

  function scoutPanel() {
    const o = options(), f = setup(), live = f.mode.value === "live", engine = live && f.ideas.value.trim() ? "DeepSeek" : "Built-in code";
    const seg = (label, mode) => make("button", { type: "button", ariaPressed: String(o.mode === mode), textContent: label, onclick: () => setOption({ mode }) });
    const picker = make("select", { ariaLabel: "How many ideas", onchange: event => setOption({ count: Number(event.target.value) }) }, [3, 5, 10].map(n => make("option", { value: n, textContent: `${n} ideas`, selected: n === o.count })));
    const actions = o.mode === "manual"
      ? [picker, make("button", { className: "go", type: "button", textContent: busy ? "Scouting…" : "Scout now", disabled: busy, onclick: scoutNow }), button("Run the queue", startRun, { disabled: !count(), className: "plain" })]
      : [make("button", { className: "go", type: "button", textContent: "Start auto run", onclick: startRun })];
    const copy = o.mode === "manual" ? "Burst: Scout writes a batch of new checks from the seeds and your past results, and adds them to the queue. Nothing is tested until you run the queue."
      : "Scout loops by itself: it writes ideas, tests them on the voice, judges each result, then reads the results to write the next batch. It stops when you press Stop or the spending limit is reached.";
    const reads = `${Object.keys(about.seeds || {}).length || 8} seeds, ${(about.hypotheses || []).length} built-in checks, ${cache.past.length} past ${cache.past.length === 1 ? "result" : "results"}`;
    $("hyp-scout").replaceChildren(
      make("div", {}, make("h2", { id: "scout-title" }, "Scout ", make("span", { className: "engine", textContent: engine })), make("div", { className: "seg", role: "group", ariaLabel: "Mode" }, seg("Manual (burst)", "manual"), seg("Auto", "auto")),
        make("p", { className: "soft", textContent: copy }), make("div", { className: "scout-actions" }, ...actions), note ? make("p", { className: "scouted", textContent: note }) : ""),
      make("div", {}, make("h2", { textContent: "How it judges" }),
        make("p", { className: "soft", textContent: `Reads ${reads}. Each idea is checked against the scope rules, run on the voice in your settings, and judged by a fixed rule. A break is run again before it counts as a finding.` }),
        make("label", { className: "switch" }, make("button", { type: "button", className: "switch-btn", role: "switch", ariaChecked: String(o.listen), ariaLabel: "Listen with Saaras", onclick: () => setOption({ listen: !o.listen }) }),
          "Listen to each clip with Saaras, for checks about what was said")));
  }

  function filters(all) {
    const unique = list => [...new Set(list)].filter(Boolean).sort();
    const select = (label, id, values) => make("label", {}, label, make("select", { onchange: event => { picks[id] = event.target.value; show(); } }, make("option", { value: "", textContent: "All" }), values.map(([value, text]) => make("option", { value, textContent: text, selected: picks[id] === value }))));
    $("hyp-filters").replaceChildren(
      make("label", {}, "Search", make("input", { type: "search", placeholder: "Search hypotheses", value: picks.text, oninput: event => { picks.text = event.target.value; clearTimeout(show.wait); show.wait = setTimeout(show, 250); } })),
      select("Seed", "seed", unique(all.map(r => r.seed)).map(v => [v, v === "new" ? "New" : v])), select("Origin", "origin", unique(all.map(r => r.origin)).map(v => [v, v])),
      select("Result", "status", ["Not tested yet", "Held", "Broke", "Noted", "No clear answer", "Not run", "Survived", "Ruled out", "Open"].map(v => [v, v])), select("Queue", "queue", [["queued", "Queued"], ["not", "Not queued"]]));
    $("hyp-filters").onsubmit = event => event.preventDefault();
  }

  function line(row, queued) {
    const on = queued.has(row.key), status = statusOf(row), expanded = row.open;
    const main = make("tr", { className: "row", tabIndex: 0, ariaExpanded: String(Boolean(expanded)) },
      make("td", { className: "q" }, queueable(row) ? make("button", { type: "button", className: "switch-btn", role: "switch", ariaChecked: String(on), ariaLabel: `${on ? "Remove" : "Queue"} ${row.title}`, onclick: event => { event.stopPropagation(); toggle(row); show(); } }) : ""),
      make("td", { className: "name" }, make("b", {}, make("span", { className: "id", textContent: row.id }), row.title), make("span", { textContent: row.asks })),
      make("td", {}, make("span", { className: "badge", textContent: row.seed === "new" ? "New" : row.seed })),
      make("td", {}, make("span", { className: `badge ${tone(row)}`, textContent: status + (row.last?.sim ? " · sim" : "") })),
      make("td", {}, row.severity ? make("span", { className: `sev ${row.severity}`, textContent: row.severity }) : ""));
    const flip = () => { row.open = !row.open; (open[row.key] = row.open); show(); };
    main.onclick = flip;
    main.onkeydown = event => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); flip(); } };
    if (!expanded) return [main];
    const facts = [["Origin", row.origin + (row.by ? `, written by ${row.by}` : "")], ["Seed", row.seed === "new" ? "None named" : `${row.seed}${about.seeds?.[row.seed] ? `: ${about.seeds[row.seed]}` : ""}`], ...(row.axis ? [["What it changes", row.axis]] : []),
      ["Needs", NEEDS[row.needs] || "Nothing extra"], ["Times tested", String(row.tested)],
      ...(row.last ? [["Last result", `${status}${row.last.sim ? " (simulation)" : ""}, ${when(row.last.at)}`], ["What happened", row.last.detail], ...row.last.rows.map(([a, b]) => [a, b])] : [])];
    const detail = make("tr", { className: "more" }, make("td", { colSpan: 5 }, make("dl", {}, facts.filter(([, v]) => v).map(([label, value]) => [make("dt", { textContent: label }), make("dd", { textContent: value })])),
      ...(row.spec ? [make("details", {}, make("summary", { textContent: "The check, as data" }), make("pre", { textContent: JSON.stringify(row.spec, null, 2) }))] : [])));
    return [main, detail];
  }
  const open = {};

  function render() {
    const all = cache.rows, queued = new Set(queue().keys);
    all.forEach(row => { row.open = open[row.key]; });
    const shown = all.filter(row => fit(row, queued));
    $("hyp-about").textContent = `${all.length} hypotheses from ${new Set(all.map(r => r.seed)).size} seeds and agents. ${queued.size} queued.`;
    flow(all, queued);
    scoutPanel();
    filters(all);
    $("hyp-bar").replaceChildren(button(`Queue the ${shown.filter(queueable).length} shown`, () => { shown.filter(queueable).forEach(row => toggle(row, true)); show(); }), button("Clear the queue", () => { save(QUEUE, { keys: [], specs: {} }); show(); }),
      make("label", { className: "file" }, "Import scout file", make("input", { type: "file", accept: ".json,application/json", onchange: importScout })));
    $("hyp-list").replaceChildren(...shown.flatMap(row => line(row, queued)));
    $("hyp-empty").hidden = shown.length > 0;
  }

  async function refresh() { cache.rows = await rows(); cache.past = pastOf(cache.rows, setup().mode.value === "live"); describe(); }
  async function show() { await refresh(); render(); }
  return { show, refresh, queueText, options, setOption, note: describe, scouted, scoutFailed };
})();
