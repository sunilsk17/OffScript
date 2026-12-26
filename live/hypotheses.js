// Ideas to test, shown in step 1 of a new test: what the voice should get right, and rules the service should keep.
// What is ticked, new ideas and settings live in this browser only.
const Hypotheses = (() => {
  const store = (key, fallback) => { try { return JSON.parse(localStorage.getItem(key)) ?? fallback; } catch { return fallback; } };
  const save = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); } catch { memory[key] = value; } };
  const memory = {};
  const get = (key, fallback) => memory[key] ?? store(key, fallback);
  const QUEUE = "offscript-queue", IMPORTED = "offscript-imported", IDEAS = "offscript-ideas", OPTIONS = "offscript-scout";
  const queue = () => get(QUEUE, { keys: [], specs: {} }), options = () => ({ mode: "manual", count: 5, listen: false, ...get(OPTIONS, {}) });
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
        row.last ||= { status: event.status, detail: event.detail, severity: event.severity, rows: event.rows || [], at: run.created, sim, run: run.id, evidence: event.evidence || [], judge: event.judge, clips: event.clips || [], id: event.id, review: run.reviews?.[event.id] };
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
    if (again) return JSON.stringify(again);
    const o = options(), past = cache.past;
    return JSON.stringify({ ...chosen(), rounds: o.mode === "auto" ? 20 : Number.isFinite(rounds) ? rounds : 2, auto: o.mode === "auto", listen: o.listen, past });
  }
  function describe() {
    const o = options();
    $("queue-note").textContent = o.mode === "auto" ? "Auto mode: a service-only run keeps writing, testing and following up until you press Stop or the spending limit is reached."
      : count() ? `${count()} ideas are ticked under New test, and only those run.` : "With nothing ticked, a service-only run tries every idea, then writes and tests new ones for the rounds set above.";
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
    note = "";
    serviceIdeas();
    worker.postMessage({ type: "scout", live, ideas: f.ideas.value.trim(), settings: f.voice.value, count: o.count, second: live ? Boolean(f.key2.value.trim()) : true, past: JSON.stringify(cache.past), key: f.key.value.trim(), share: f.share.checked });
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
    note = `${many(data.ideas.length, "new idea")} from ${data.by === "code" ? "code" : data.by}, already ticked.${data.dropped.length ? ` ${data.dropped.length} left out: ${data.dropped[0].why}.` : ""}`;
    refresh().then(setupReady);
  }
  function scoutFailed(text) { busy = false; note = ""; problem("hyp-problem", text); problem("board-problem", text); draw(); }
  function setOption(change) { save(OPTIONS, { ...options(), ...change }); draw(); }

  // Import what `harness scout --out` wrote. Ideas no check covers go straight into the queue.
  async function importScout(event) {
    const [file] = event.target.files;
    event.target.value = "";
    if (!file) return;
    let items;
    try { items = JSON.parse(await file.text()); } catch { items = null; }
    if (!Array.isArray(items) || !items.every(item => item && item.id && item.mechanism)) return problem("hyp-problem", "That is not a file of ideas.");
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
    note = `Added ${items.length}. ${fresh.length} have no test yet, so DeepSeek has to write one when they run.`;
    refresh().then(setupReady);
  }

  // Drawing: one list in step 1, with ideas about the voice and ideas about the service side by side

  const FEW = 3;
  let search = "", all = false, allVoice = false;
  const badge = (text, mood = "") => make("span", { className: `tag${mood}`, textContent: text });
  const MOOD = { bad: " bad", good: "", warm: " off", "": " none" };

  function idea({ on, title, asks, mark, flip, more }) {
    const box = make("input", { type: "checkbox", checked: on, onchange: () => flip(box.checked) });
    return make("li", {}, make("label", {}, box, make("span", {}, make("b", { textContent: title }), asks)), mark, more);
  }

  // The voice: each kind of test is an idea that the agent tries to break.
  function voiceIdeas() {
    const goal = setup().goal.value, feelings = goal === "feelings", where = $("voice-ideas");
    if (goal === "api") return where.replaceChildren();
    const rows = feelings ? about.styles.filter(id => id !== "plain").map(id => [id, `${styleName(id)} sounds ${id === "shout" ? "like shouting" : id === "whisper" ? "like a whisper" : id}`, "Does it change next to the plain take, the way that feeling usually does?"])
      : Object.entries(about.kinds).filter(([, kind]) => kind.goal === goal).map(([id, kind]) => [id, kind.title, kind.asks]);
    const name = feelings ? "styles" : "kinds", picked = plan?.[name] || [], voice = setup().mode.value === "live" ? modelId() : pretendName(setup());
    const shown = allVoice ? rows : [...rows.filter(([id]) => picked.includes(id)), ...rows.filter(([id]) => !picked.includes(id))].slice(0, Math.max(FEW, picked.length));
    where.replaceChildren(make("h4", { textContent: "About the voice" }), rows.length ? make("p", { className: "soft", textContent: picked.length ? `${picked.length} ticked. ${plan.share}% of the tests stay on them.` : "Nothing ticked, so the agent looks at all of them." }) : make("p", { className: "soft", textContent: goal === "customer" ? `The security test tries all ${Object.keys(about.threats).length} kinds of customer text.` : "Everyday messages use their own list of tests." }),
      rows.length ? make("ul", {}, shown.map(([id, title, asks]) => {
        const [takes, bad] = Learn.tally(goal, voice, id);
        return idea({ on: picked.includes(id), title, asks, mark: badge(!takes ? "Not tested yet" : bad ? `${bad} of ${takes} unexplained` : `Fine in ${takes} takes`, !takes ? " none" : bad ? " bad" : ""), flip: on => { pickIdea(name, id, on); } });
      })) : "", rows.length > FEW ? button(allVoice ? "Show fewer" : `Show all ${rows.length}`, () => { allVoice = !allVoice; voiceIdeas(); }, { className: "text" }) : "");
  }

  function details(row) {
    const facts = [["Written by", row.origin + (row.by ? `, ${row.by}` : "")], ...(about.seeds?.[row.seed] ? [["Grew from", about.seeds[row.seed]]] : []), ...(row.axis ? [["What it changes", row.axis]] : []), ["Needs", NEEDS[row.needs] || "Nothing extra"],
      ...(row.last ? [["Last result", `${statusOf(row)}${row.last.sim ? " (simulation)" : ""}, ${when(row.last.at)}`], ["What happened", row.last.detail], ...row.last.rows] : [])];
    return make("details", {}, make("summary", { textContent: "Details" }), make("dl", { className: "facts" }, facts.filter(([, value]) => value).map(([label, value]) => make("div", {}, make("dt", { textContent: label }), make("dd", { textContent: value })))),
      row.spec && make("pre", { textContent: JSON.stringify(row.spec, null, 2) }));
  }

  // The service: plain rules that hold or break.
  function serviceIdeas() {
    const goal = setup().goal.value, o = options(), f = setup(), live = f.mode.value === "live", queued = new Set(queue().keys), list = cache.rows.filter(queueable);
    const found = list.filter(row => !search || `${row.title} ${row.asks}`.toLowerCase().includes(search.toLowerCase())).sort((a, b) => queued.has(b.key) - queued.has(a.key));
    const shown = all || search ? found : found.slice(0, Math.max(FEW, [...queued].length));
    const writer = live && f.ideas.value.trim() ? "DeepSeek" : live && f.key.value.trim() ? "DeepSeek via Sarvam" : "code";
    const find = make("input", { type: "search", placeholder: "Search these ideas", ariaLabel: "Search ideas about the service", value: search, oninput: event => { search = event.target.value; clearTimeout(serviceIdeas.wait); serviceIdeas.wait = setTimeout(() => { serviceIdeas(); $("service-ideas").querySelector("input[type=search]")?.focus(); }, 250); } });
    $("service-ideas").replaceChildren(make("h4", { textContent: "About the service" }),
      make("p", { className: "soft", textContent: o.mode === "auto" && goal === "api" ? "Auto mode is on in Settings: the agent keeps writing and testing ideas until you stop it or it reaches your limit." : count() ? `${count()} ticked. ${goal === "api" ? "Only these run." : "They run after the voice test, inside the same limit."}` : goal === "api" ? "Nothing ticked, so all of them run." : "Nothing ticked, so this run only tests the voice." }),
      ...(list.length > 8 ? [find] : []),
      make("ul", {}, shown.map(row => idea({ on: queued.has(row.key), title: row.title, asks: row.asks, mark: badge(statusOf(row) + (row.last?.sim ? ", simulated" : ""), MOOD[tone(row)]), flip: on => { toggle(row, on); draw(); setupReady(); }, more: details(row) }))),
      make("div", { className: "line" }, ...(found.length > shown.length || (all && list.length > FEW) ? [button(all ? "Show fewer" : `Show all ${found.length}`, () => { all = !all; serviceIdeas(); }, { className: "text" })] : []),
        button(busy ? "Writing…" : "Write new ideas", scoutNow, { className: "text", disabled: busy }), make("label", { className: "text file" }, "Add ideas from a file", make("input", { type: "file", accept: ".json,application/json", onchange: importScout })),
        ...(count() ? [button("Untick all", () => { clear(); draw(); setupReady(); }, { className: "text" })] : [])),
      ...(note ? [make("p", { className: "note", textContent: note })] : [make("small", { textContent: `New ideas are written by ${writer}, and checked against fixed rules before they can run.` })]));
  }
  const clear = () => save(QUEUE, { keys: [], specs: {} });
  function draw() {
    $("ideas-about").textContent = "Each idea is something that should be true. The agent tries to prove it wrong.";
    voiceIdeas();
    serviceIdeas();
    describe();
    if (!$("view-hypotheses").hidden) Board.render();
  }
  // Runs one check again from scratch, several times, with the setup of the run it came from. What is ticked is left alone.
  let again = null;
  function verify(id, spec, run) {
    if (state?.going) return "A run is going on. Wait for it to finish, or stop it.";
    if (!ready) return "The engine is still loading. Try again in a moment.";
    const f = setup(), names = ["goal", "language", "scene", "mode", "hidden"], before = names.map(name => f[name].value), used = { ...run.settings, goal: "api", mode: run.settings?.live ? "live" : "sim" };
    for (const name of [...names, "seed"]) if (used[name] != null) f[name].value = used[name];
    again = { ids: spec ? [] : [id], specs: spec ? [spec] : [], seeds: [], rounds: 0, auto: false, listen: options().listen, past: [], repeat: 3 };
    location.hash = "new";
    goTo(3, false);
    $("start").requestSubmit();
    again = null;
    names.forEach((name, index) => { f[name].value = before[index]; });
    return "";
  }
  // For the Hypotheses page, which shows the same ideas and the same ticks.
  const board = () => ({ rows: cache.rows, past: cache.past, queued: new Set(queue().keys), busy, note });
  // A request in plain words can point at checks of the service too.
  function tick(ids) { for (const row of cache.rows) if (ids.includes(row.key)) toggle(row, true); }

  async function refresh() { cache.rows = await rows(); cache.past = pastOf(cache.rows, setup().mode.value === "live"); draw(); }
  return { show: refresh, refresh, draw, tick, clear, verify, board, toggle, queueable, scoutNow, importScout, statusOf, tone, count, queueText, options, setOption, note: draw, scouted, scoutFailed };
})();
