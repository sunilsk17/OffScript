// Ideas to test, shown on the New test page: what the voice should get right, and rules the service should keep.
// What is ticked, new ideas and settings live in this browser only.
const Hypotheses = (() => {
  const store = (key, fallback) => { try { return JSON.parse(localStorage.getItem(key)) ?? fallback; } catch { return fallback; } };
  const save = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)); } catch { memory[key] = value; } };
  const memory = {};
  const get = (key, fallback) => memory[key] ?? store(key, fallback);
  const QUEUE = "offscript-queue", IMPORTED = "offscript-imported", IDEAS = "offscript-ideas", OPTIONS = "offscript-scout";
  const wished = () => $("focus-text").value.trim();     // the one box at the top also says what Scout should look at
  const queue = () => get(QUEUE, { keys: [], specs: {} }), options = () => ({ mode: "manual", count: 5, ...get(OPTIONS, {}), listen: true });      // listening is always on
  const SAYS = { held: "Held", broke: "Broke", noted: "Noted", unclear: "No clear answer", skipped: "Not run", invalid: "Test needs fixing", survived: "Survived", wrong: "Ruled out", open: "Open" };
  const GOOD = ["held", "noted", "survived"];
  // Ideas are written ten at a time, because a model gets careless with more. The team may ask for any number, and the page keeps going until it has them.
  const BURST = 10;
  const wanted = () => Math.max(1, Math.min(Server.may().team ? Infinity : BURST, Math.floor(Number(options().count)) || 5));
  let job = null;      // what is being written now: { kind, of, made, dry, stop, wish, dropped, mended }
  const start = (kind, more = {}) => job = { kind, of: wanted(), made: 0, dry: 0, asked: 0, stop: false, wish: wished(), dropped: [], mended: 0, ...more };
  const next = () => { job.asked += 1; return Math.min(BURST, job.of - job.made); };
  // After each batch: is there more to write? Twice in a row without anything new means there is no more to find.
  function goOn(added) {
    job.made += added;
    job.dry = added ? 0 : job.dry + 1;
    return !job.stop && !state?.going && job.made < job.of && job.dry < 2;
  }
  const short = done => done.made >= done.of || !done.made ? "" : done.stop || state?.going ? ` Stopped at ${done.made} of ${done.of}.` : ` You asked for ${done.of}, but nothing new came after that.`;
  function stopWriting() { if (job) { job.stop = true; draw(); } }
  const progress = () => job && { made: job.made, of: job.of, stop: job.stop };

  const NEEDS = { "second key": "A second key", feelings: "Feelings in the voice settings", flash: "A Flash voice", owner: "The owner's OK", websocket: "The command line" };
  const REQUIRES = { two_keys: "second key", one_key: "" };
  let cache = { rows: [], past: [], pairs: [] }, note = "", busy = false;

  // One row per built-in check, scouted idea, imported idea and agent cause. The newest result wins.
  async function rows() {
    const list = (about.hypotheses || []).map(item => ({ ...item, key: item.id, origin: "Built-in", tested: 0 })), byKey = new Map(list.map(row => [row.key, row]));
    const add = row => { byKey.set(row.key, row); list.push(row); return row; };
    for (const item of get(IDEAS, [])) add({ key: item.key, id: "New", seed: item.spec.seed || "new", title: item.spec.title, asks: item.spec.asks, axis: item.spec.axis, severity: item.spec.severity || "low", needs: "", spec: item.spec, origin: "Scout", by: item.by, at: item.at, tested: 0 });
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
        if (!["skipped", "invalid"].includes(event.status)) row.tested += 1;
        const result = { status: event.status, detail: event.detail, severity: event.severity, rows: event.rows || [], at: run.created, sim, run: run.id, evidence: event.evidence || [], judge: event.judge, clips: event.clips || [], id: event.id, fault: event.fault, language: event.language, review: run.reviews?.[start.every ? `${event.id} ${event.language}` : event.id] };
        if (!row.last) row.last = { ...result, all: [result] };
        else if (start.every && row.last.run === run.id) { const all = [...row.last.all, result]; row.last = { ...worst(all), all }; }      // one result in each language
      }
    }
    return list;
  }

  const statusOf = row => row.last ? SAYS[row.last.status] || row.last.status : "Not tested yet";
  const tone = row => row.last?.status === "broke" ? "bad" : GOOD.includes(row.last?.status) ? "good" : ["unclear", "invalid"].includes(row.last?.status) ? "warm" : "";

  // The queue
  function chosen() {
    const q = queue(), pick = prefix => q.keys.filter(key => key.startsWith(prefix)).map(key => q.specs[key]).filter(Boolean);
    return { ids: q.keys.filter(key => !/^(idea|scout):/.test(key)), specs: pick("idea:"), seeds: pick("scout:") };
  }
  const count = () => queue().keys.length;
  const running = () => count() || (setup().goal.value === "api" && options().mode !== "auto" ? fresh().length : 0);      // how many ideas about the service a run would test
  // Not tested yet. A simulation does not count as a test of the real voice.
  const untested = row => !row.last || (isReal() && row.last.sim) || (row.last.status === "skipped" && /limit/i.test(row.last.detail));     // one that cannot run here is not tried again
  const fresh = () => cache.rows.filter(row => queueable(row) && untested(row));
  // With nothing ticked, a service-only run takes what has not been tested. Auto mode writes its own.
  function onlyFresh() {
    const picked = chosen(), list = fresh();
    if (count() || options().mode === "auto" || setup().goal.value !== "api") return picked;
    return { ids: list.filter(row => !/^(idea|scout):/.test(row.key)).map(row => row.key), specs: list.filter(row => row.key.startsWith("idea:")).map(row => row.spec), seeds: list.filter(row => row.key.startsWith("scout:")).map(row => row.item) };
  }
  // A tick is used up once its idea has a result newer than the tick. Ticking it again runs it again.
  function untick() {
    const q = queue(), used = new Set(cache.rows.filter(row => !untested(row) && row.last.at >= (q.at?.[row.key] || 0)).map(row => row.key));
    if (q.keys.some(key => used.has(key))) save(QUEUE, { ...q, keys: q.keys.filter(key => !used.has(key)) });
  }
  function queueText(rounds) {
    if (again) return JSON.stringify(again);
    const o = options(), past = cache.past;
    return JSON.stringify({ ...onlyFresh(), rounds: o.mode === "auto" ? 20 : Number.isFinite(rounds) ? rounds : 2, auto: o.mode === "auto", listen: o.listen, wish: wished(), past, fixes: fixes() });
  }
  function describe() {
    const o = options();
    $("queue-note").textContent = o.mode === "auto" ? "Auto mode: a service-only run keeps writing, testing and following up until you press Stop or the spending limit is reached."
      : count() ? `${count()} ideas are ticked under New test, and only those run.` : "With nothing ticked, a service-only run tries only the ideas not tested yet.";
  }
  function toggle(row, on) {
    const q = queue(), has = q.keys.includes(row.key);
    if (on === undefined) on = !has;
    if (on && !has) { q.keys.push(row.key); (q.at ||= {})[row.key] = Date.now(); if (row.spec || row.item) q.specs[row.key] = row.spec || row.item; }
    if (!on && has) q.keys = q.keys.filter(key => key !== row.key);
    save(QUEUE, q);
  }
  const queueable = row => row.origin !== "Agent";

  // What the last results say, for Scout to read
  const pastOf = (list, live) => list.filter(row => row.last && !(live && row.last.sim) && (row.origin !== "Agent" || row.last.status === "survived")).map(row => ({ title: row.title, status: row.last.status, detail: `${row.last.all?.length > 1 && row.last.status === "broke" ? `Broke in ${brokeIn(row.last.all)}. ` : ""}${row.last.detail || ""}`.slice(0, 200), spec: row.spec }))
    .sort((a, b) => (b.status === "broke") - (a.status === "broke")).slice(0, 30);

  // Scout
  function scoutNow() {
    if (!ready) return problem("hyp-problem", "The page is still loading.");
    problem("hyp-problem");
    if (job) return;
    busy = true;
    note = "";
    start("scout");
    Board.render();
    askScout();
  }
  function askScout() {
    const f = setup(), live = isReal();
    worker.postMessage({ type: "scout", live, ideas: f.ideas.value.trim(), settings: voiceSettings(), count: next(), second: live ? Boolean(f.key2.value.trim()) : true, past: JSON.stringify(cache.past), key: ideaKey(), share: f.share.checked, have: JSON.stringify(get(IDEAS, []).map(item => item.spec.title)), wish: job.wish });
  }
  function scouted(data) {
    const mine = job?.kind === "scout" && data.by !== "a file" ? job : null;      // a file can be added while ideas are being written
    problem("hyp-problem");
    const ideas = get(IDEAS, []), q = queue();
    let added = 0;
    // A new batch is what runs next, so the ticks from before are cleared.
    if (data.ideas.length && !mine?.made) q.keys = [], q.at = {};
    for (const spec of data.ideas) q.keys.push(`idea:${spec.title}`), (q.at ||= {})[`idea:${spec.title}`] = Date.now();
    q.keys = [...new Set(q.keys)];
    const at = Date.now();     // one stamp for the whole batch, so the list can tell the latest from the older ones
    for (const spec of data.ideas) {
      const key = `idea:${spec.title}`;
      if (!ideas.some(item => item.key === key)) added += 1, ideas.push({ key, spec, by: data.by, at });
      q.specs[key] = spec;
    }
    save(IDEAS, ideas);
    save(QUEUE, q);
    if (mine) {
      mine.dropped.push(...data.dropped);
      mine.mended += data.mended || 0;
      if (goOn(added) && data.by !== "code") { refresh().then(setupReady); return askScout(); }
      data = { ...data, dropped: mine.dropped, mended: mine.mended };
      added = mine.made;
      busy = false;
      job = null;
    }
    const left = (mine ? short(mine) : "") + (data.mended ? ` DeepSeek had to write ${many(data.mended, "idea")} a second time, because the first version could not run.` : "") + (data.dropped.length ? ` ${data.dropped.length} left out${data.by === "code" ? "" : ", also after a second try"}: ${[...new Set(data.dropped.map(item => item.why))].join("; ")}.` : "");
    note = added ? `${many(added, "new idea")} from ${data.by === "code" ? "built-in code" : data.by}, already ticked.${left}` : "";
    if (!added) problem("hyp-problem", data.by === "a file" ? "Every idea in that file is already on the list." : data.by === "code" ? `Built-in code has no more ideas. Add a key in Settings, and DeepSeek writes new ones.${left}` : `DeepSeek wrote nothing new.${left || " Every idea was already on the list."} Try again.`);
    refresh().then(setupReady);
  }
  function scoutFailed(text) {
    note = job?.made ? `${many(job.made, "new idea")} written and ticked before it stopped.` : "";      // what was written already is kept
    busy = false;
    job = null;
    problem("hyp-problem", text);
    draw();
  }
  function keepCount(value) { save(OPTIONS, { ...options(), count: Math.max(1, Math.floor(Number(value)) || 5) }); $("cfg-count").value = wanted(); }
  function setOption(change) { save(OPTIONS, { ...options(), ...change }); draw(); }

  // Import what `harness scout --out` wrote, or whole checks written as data. Ideas no check covers go straight into the queue.
  async function importScout(event) {
    const [file] = event.target.files;
    event.target.value = "";
    if (!file) return;
    let items;
    try { items = JSON.parse(await file.text()); } catch { items = null; }
    if (Array.isArray(items) && items.length && items.every(item => item && item.title && Array.isArray(item.steps) && Array.isArray(item.must))) {
      return scouted({ ideas: items.map(item => ({ asks: "", severity: "low", ...item })), by: "a file", dropped: [] });      // vetted when they run, like every idea
    }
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

  // Drawing the ideas about the voice. board.js draws the ones about the service.

  const FEW = 3;
  let allVoice = false, tryWeak = true;
  const badge = (text, mood = "") => make("span", { className: `tag${mood}`, textContent: text });

  function idea({ on, title, asks, mark, flip }) {
    const box = make("input", { type: "checkbox", checked: on, onchange: () => flip(box.checked) });
    return make("li", {}, make("label", {}, box, make("span", {}, make("b", { textContent: title }), asks)), mark);
  }

  // The voice: each kind of test is an idea that the agent tries to break.
  function voiceIdeas() {
    const goal = setup().goal.value, feelings = goal === "feelings", where = $("voice-ideas");
    if (goal === "api") return where.replaceChildren();
    if (goal === "pairs") return pairIdeas(where);
    const every = isEvery(), rows = aims(goal) ? voiceRows(goal) : [];
    const name = feelings ? "styles" : "kinds", picked = plan?.[name] || [], voice = isReal() ? modelId() : pretendName(setup());
    const shown = allVoice ? rows : [...rows.filter(([id]) => picked.includes(id)), ...rows.filter(([id]) => !picked.includes(id))].slice(0, Math.max(FEW, picked.length));
    const weak = !every && (goal === "limits" || goal === "mistakes") && about.suspects?.[setup().language.value];
    const first = weak?.length ? [make("ul", {}, idea({ on: tryWeak, title: `Weak amounts: ${weak.map(n => n.toLocaleString("en-IN")).join(", ")}`, asks: "Under suspicion already. They are tried first, then explained digit by digit.", mark: badge("Suspect amounts", " none"), flip: on => { tryWeak = on; } }))] : [];
    where.replaceChildren(make("h4", { textContent: "About the voice" }), ...first, rows.length ? make("p", { className: "soft", textContent: picked.length ? every ? `${picked.length} ticked. Only these run, in every language.` : `${picked.length} ticked. ${plan.share}% of the tests stay on them.` : every ? "Nothing ticked, so all of them run, in every language." : "Nothing ticked, so the agent looks at all of them." }) : make("p", { className: "soft", textContent: goal === "customer" ? `The security test tries all ${Object.keys(about.threats).length} kinds of customer text.` : "Everyday messages use their own list of tests." }),
      rows.length ? make("ul", {}, shown.map(([id, title, asks]) => {
        const [takes, bad] = Learn.tally(every && goal === "mistakes" ? "sweep" : goal, voice, id);
        return idea({ on: picked.includes(id), title, asks, mark: badge(!takes ? "Not tested yet" : bad ? `${bad} of ${takes} unexplained` : `Fine in ${takes} takes`, !takes ? " none" : bad ? " bad" : ""), flip: on => { pickIdea(name, id, on); } });
      })) : "", rows.length > FEW ? button(allVoice ? "Show fewer" : `Show all ${rows.length}`, () => { allVoice = !allVoice; voiceIdeas(); }, { className: "text" }) : "");
  }

  // New ideas about the voice: one thing written two ways. DeepSeek writes them, the engine checks them, and they are kept in this browser.
  const PAIRS = "offscript-pairs";
  let writing = false, pairNote = "", papers = false, showAreas = false;
  const kept = () => get(PAIRS, { ideas: [], off: [] });
  const pairs = () => { const mine = kept().ideas, own = new Set(mine.map(idea => idea.id)); return [...mine, ...(about.starters || []).filter(idea => !own.has(idea.id))]; };
  const chosenPairs = () => { const off = new Set(kept().off); return pairs().filter(idea => !off.has(idea.id)); };
  function tickPairs(ids) { save(PAIRS, { ...kept(), off: pairs().map(idea => idea.id).filter(id => !ids.includes(id)) }); }
  // What was tried so far: in this browser, and by the whole team if this page may read the stored runs. The newest result of an idea counts.
  function triedPairs() {
    const data = Library.get(), live = isReal(), out = new Map(cache.pairs.map(row => [row.id, { ...row, by: "you" }]));
    if (data?.from === "team" && live) for (const row of [...data.rows].sort((a, b) => b.created - a.created)) for (const idea of row.ideas || []) if (!out.has(idea.id)) out.set(idea.id, { ...idea, by: "the team" });
    return out;
  }
  let asked = false;
  function askTeam() {
    if (asked || !Vault.canStore()) return;
    asked = true;
    let known = "";
    Library.watch(data => { const now = data?.rows.map(row => row.id).join(); if (now !== known && !writing && setup().goal.value === "pairs" && !$("view-new").hidden && !$("voice-ideas").contains(document.activeElement)) { known = now; draw(); } });
    if (!Library.get()) Library.load().catch(() => {});
  }
  // How many ideas there are for each area that research lists, and what they showed
  const GUESS = [[/time|hour/i, "time"], [/date|month/i, "date"], [/dose|unit|weight/i, "unit"], [/digit|number/i, "number"], [/rupee|money|amount/i, "money"], [/range/i, "range"]];      // for ideas from before each one named its area
  const areaOf = idea => idea?.area || GUESS.find(([shape]) => shape.test(idea?.title || ""))?.[1] || "";
  function coverage(tried) {
    const mine = pairs(), all = new Map([...mine.map(idea => [idea.id, areaOf(idea)]), ...[...tried.values()].map(row => [row.id, areaOf(row)])]);
    return (about.areas || []).map(area => {
      const ids = [...all].filter(([, where]) => where === area.id).map(([id]) => id), done = ids.map(id => tried.get(id)).filter(Boolean);
      return { ...area, ideas: ids.length, tested: done.length, bad: done.filter(row => row.bad).length };
    });
  }
  async function writePairs(area = "") {
    if (!ready || job) return;
    writing = true; pairNote = "";
    problem("hyp-problem");
    start("pair", { area });
    draw();
    let found = [], sorry = "";
    if (papers) { try { found = await Server.papers(job.wish); if (!found.length) sorry = " No new paper matched, so the ideas come from the areas alone."; } catch (error) { sorry = ` The paper search did not work (${error.message}), so the ideas come from the areas alone.`; } }
    paperNote = sorry;
    askPairs(found);
  }
  function askPairs(found = []) {
    const f = setup(), tried = triedPairs(), have = new Map([...pairs().map(idea => [idea.id, { title: idea.title, pair: idea.pairs[0] }]), ...[...tried.values()].map(row => [row.id, { title: row.title, pair: row.pair }])]);
    worker.postMessage({ type: "pair", ideas: f.ideas.value.trim(), key: ideaKey(), count: next(), have: JSON.stringify([...have.values()].reverse()), wish: job.wish, share: f.share.checked, area: job.area, papers: JSON.stringify(found),
      covered: JSON.stringify(Object.fromEntries(coverage(tried).map(row => [row.id, row.ideas]))),
      results: JSON.stringify([...tried.values()].filter(row => row.bad).map(row => `${row.title}: went wrong in ${row.bad} of ${row.all} languages (${row.where.join(", ")})`)) });
  }
  let paperNote = "";
  function paired(data) {
    const mine = job, before = mine.made ? chosenPairs().map(idea => idea.id) : [], old = kept(), fresh = data.ideas.map(idea => ({ ...idea, by: "DeepSeek", at: Date.now() })), ours = fresh.filter(idea => !idea.paper);
    if (fresh.length) { save(PAIRS, { ideas: [...fresh, ...old.ideas].slice(0, 1000), off: [] }); tickPairs([...before, ...ours.map(idea => idea.id)]); }      // a new batch is what runs next. An idea from a paper waits for a person to tick it
    mine.dropped.push(...data.dropped);
    mine.waits = (mine.waits || 0) + fresh.length - ours.length;
    if (goOn(fresh.length)) { draw(); setupReady(); return askPairs(); }
    writing = false;
    job = null;
    const why = [...new Set(mine.dropped.map(one => one.why))].slice(0, 3).join("; "), { waits, made } = mine;
    pairNote = `${made ? `${many(made, "new idea")} from DeepSeek.${made > waits ? ` ${made - waits} ticked already.` : ""}${waits ? ` ${waits} from new papers: read and tick the ones you want.` : ""}${short(mine)}` : "DeepSeek wrote nothing we could use. Try again."}${mine.dropped.length ? ` ${mine.dropped.length} left out, because ${why}.` : ""}${paperNote}`;
    draw();
    setupReady();
  }
  function pairFailed(text) { pairNote = `${job?.made ? `${many(job.made, "new idea")} written and ticked before it stopped. ` : ""}${text}`; writing = false; job = null; draw(); }
  // The parts of the Scout box that only voice ideas need
  function voicePanel() {
    const team = Vault.canStore(), search = make("input", { type: "checkbox", checked: papers && team, disabled: !team, onchange: () => { papers = search.checked; } });
    return { writing, note: pairNote, hasKey: Boolean(ideaKey() || setup().ideas.value.trim()), write: () => writePairs(),
      papers: make("label", { className: "switch" }, search, make("span", {}, make("b", { textContent: "Also look at new papers" }), make("span", { textContent: team ? "Searches arXiv for recent papers and shows DeepSeek their summaries. Your words above are sent to arXiv, so leave out anything private. Nobody has checked what these papers say, so you tick these ideas yourself." : "Needs the team code." }))) };
  }
  const paperLink = paper => make("a", { href: `https://arxiv.org/abs/${encodeURI(paper.id)}`, target: "_blank", rel: "noopener", textContent: paper.title || paper.id });
  function areaTable(rows, hasKey) {
    const done = rows.filter(row => row.tested).length, box = make("details", { className: "more", open: showAreas, ontoggle: () => { showAreas = box.open; } }, make("summary", { textContent: `What research lists: ${done} of ${rows.length} areas tested` }),
      make("p", { className: "soft", textContent: "Published papers name these kinds of text as hard. New ideas go to the areas with the fewest ideas so far. An area without a fault is not proven safe." }),
      make("div", { className: "scroll" }, make("table", {}, make("thead", {}, make("tr", {}, ["Area", "Named in", "Ideas", "Result", ""].map(text => make("th", { textContent: text })))), make("tbody", {}, rows.map(row => make("tr", {},
        make("td", {}, make("b", { textContent: row.title }), make("small", { textContent: ` ${row.risk}` })), make("td", {}, paperLink({ ...row.paper, title: row.paper.title.split(":")[0].slice(0, 40) })), make("td", { className: "num", textContent: row.ideas }),
        make("td", {}, badge(!row.tested ? "Not tested yet" : row.bad ? `${row.bad} of ${row.tested} went wrong` : `${row.tested} tested, all fine`, !row.tested ? " none" : row.bad ? " bad" : "")), make("td", {}, hasKey ? button("Write for this", () => writePairs(row.id), { className: "text" }) : "")))))));
    return box;
  }
  function pairIdeas(where) {
    askTeam();
    const on = new Set(chosenPairs().map(idea => idea.id)), hasKey = Boolean(ideaKey() || setup().ideas.value.trim()), rows = pairs(), tried = triedPairs();
    const shown = allVoice ? rows : rows.slice(0, Math.max(12, on.size));
    where.replaceChildren(make("h4", { textContent: `Ideas about the voice · ${rows.length}` }), make("p", { className: "soft", textContent: "Each idea is one thing written two ways that mean the same, so both should sound the same." }),
      areaTable(coverage(tried), hasKey),
      make("ul", {}, shown.map(idea_ => {
        const past = tried.get(idea_.id), [one, two] = idea_.pairs[0], only = idea_.languages?.map(languageName).join(", "), area = (about.areas || []).find(row => row.id === areaOf(idea_));
        const says = make("span", {}, `${one} should sound like ${two}. ${idea_.asks}${only ? ` Only in ${only}.` : ""}${area ? ` Area: ${area.title.toLowerCase()}.` : ""}${idea_.by ? ` By ${idea_.by}.` : ""}`, idea_.paper ? " From a new paper, not checked by us: " : "", idea_.paper ? paperLink(idea_.paper) : "", idea_.paper ? `, which says “${idea_.paper.quote}”` : "");
        return idea({ on: on.has(idea_.id), title: idea_.title, asks: says, mark: badge(!past ? "Not tested yet" : `${past.by === "you" ? "" : "Team: "}${past.bad ? `wrong in ${past.bad} of ${many(past.all, "language")}` : `fine in ${many(past.all, "language")}`}`, !past ? " none" : past.bad ? " bad" : ""),
          flip: yes => { tickPairs(rows.map(row => row.id).filter(id => id === idea_.id ? yes : on.has(id))); draw(); setupReady(); } });
      })), rows.length > shown.length || allVoice ? button(allVoice ? "Show fewer" : `Show all ${rows.length}`, () => { allVoice = !allVoice; draw(); }, { className: "text" }) : "", kept().ideas.length ? button("Remove the ideas DeepSeek wrote", () => { save(PAIRS, { ideas: [], off: [] }); pairNote = ""; draw(); setupReady(); }, { className: "text" }) : "");
  }
  // The newest result of each idea, from the runs in this browser. A simulation says nothing about the real voice.
  async function pairPast() {
    const live = isReal(), seen = new Map();
    for (const run of (await Store.runs()).sort((a, b) => b.created - a.created)) {
      const start = run.events.find(event => event.kind === "start");
      if (start?.goal !== "pairs" || Boolean(start.live) !== live) continue;
      const grid = run.events.filter(event => event.kind === "grid" && event.part === "voice").at(-1);
      for (const card of grid?.cards || []) {
        const cells = grid.cells.filter(([id, , takes]) => id === card.id && takes), wrong = cells.filter(cell => cell[4] === "failed");
        const idea = start.pairs?.find(idea => idea.id === card.id);
        if (cells.length && !seen.has(card.id)) seen.set(card.id, { id: card.id, title: card.title, pair: idea?.pairs[0] || null, area: idea?.area || "", all: cells.length, bad: wrong.length, where: wrong.map(cell => languageName(cell[1])) });
      }
    }
    return [...seen.values()];
  }

  const clear = () => save(QUEUE, { keys: [], specs: {} });
  function draw() {
    $("ideas-about").textContent = "Each idea is something that should be true. Scout writes them, tests them, and the agent tries to prove them wrong.";
    voiceIdeas();
    Board.render();
    describe();
  }
  // Fixes: how a check's requests are changed because they were built wrongly. Used in every later run, until undone.
  const FIXES = "offscript-fixes", fixes = () => get(FIXES, {});
  const specOf = title => get(IDEAS, []).find(item => item.key === `idea:${title}`)?.spec;
  function saveFix(key, { patch, spec, why, by, language, every }, old) {
    const all = fixes(), before = all[key]?.before || (spec ? old : null);
    all[key] = { patch: every ? {} : patch, why, by, language, at: Date.now(), ...(before && { before }) };
    if (every) all["*"] = { patch, why, by, language, at: Date.now() };
    save(FIXES, all);
    if (spec) keepSpec(key, spec, by);
  }
  function keepSpec(key, spec, by) {
    const ideas = get(IDEAS, []), q = queue(), at = ideas.findIndex(item => item.key === key);
    if (at < 0) ideas.push({ key, spec, by, at: Date.now() }); else ideas[at].spec = spec;
    if (q.specs[key]) q.specs[key] = spec;
    save(IDEAS, ideas);
    save(QUEUE, q);
  }
  function dropFix(key) {
    const all = fixes();
    if (all[key]?.before) keepSpec(key, all[key].before, "");
    delete all[key];
    save(FIXES, all);
  }

  // Runs one check again from scratch, several times, with the setup of the run it came from. What is ticked is left alone.
  let again = null, exact = null;      // exact: the speakers and pretend voice of the run being checked
  function verify(id, spec, run, repeat = 3, language = "") {
    if (state?.going) return "A run is going on. Wait for it to finish, or stop it.";
    if (!ready) return "The engine is still loading. Try again in a moment.";
    const f = setup(), names = ["goal", "language", "scene", "mode", "hidden"], before = names.map(name => f[name].value), asked = language || run.events.find(event => event.kind === "check" && event.id === id)?.language, spoken = asked || run.settings?.language, used = { ...run.settings, language: spoken, every: false, goal: "api", mode: run.settings?.live ? "live" : "sim" };
    for (const name of [...names, "seed"]) if (used[name] != null) f[name].value = used[name];
    again = { ids: spec ? [] : [id], specs: spec ? [spec] : [], seeds: [], rounds: 0, auto: false, listen: options().listen, past: [], repeat, fixes: fixes() };
    exact = { speakers: run.settings?.cast?.speakers[spoken] || used.speakers, language: spoken, voice: used.live ? 0 : used.voice };
    location.hash = "new";
    $("start").requestSubmit();
    again = exact = null;
    names.forEach((name, index) => { f[name].value = before[index]; });
    setupReady();
    return "";
  }
  // For board.js, which draws the ideas about the service.
  const board = () => ({ rows: cache.rows, past: cache.past, queued: new Set(queue().keys), busy, note, progress: progress() });
  // A request in plain words can point at checks of the service too.
  function tick(ids) { for (const row of cache.rows) if (ids.includes(row.key)) toggle(row, true); }

  async function refresh() { cache.rows = await rows(); cache.past = pastOf(cache.rows, isReal()); cache.pairs = await pairPast(); untick(); draw(); }
  return { show: refresh, refresh, draw, tryWeak: () => tryWeak, tick, clear, verify, exact: () => exact, board, toggle, queueable, scoutNow, importScout, statusOf, tone, count, running, fresh, queueText, options, setOption, keepCount, wanted, stopWriting, voicePanel, note: draw, scouted, scoutFailed, pairs, chosenPairs, paired, pairFailed, fixes, specOf, saveFix, dropFix };
})();
