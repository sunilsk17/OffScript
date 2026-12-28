// Everything the stored runs found, ready to show: one small row for each run, and what people decided about the faults.
//
// The rows are kept in one index beside the runs, so a visitor loads one file and not every run. The index repairs itself: whoever opens the page
// compares it with the folders that exist, reads the runs it lacks, and puts them in if they may. So nothing is lost when two people store
// at once, when a night campaign stores without a browser, or when this file learns something new and the rows are made again.
const Library = (() => {
  const INDEX = "runs/_analytics/index.json", NOTES = "runs/_analytics/review.json", TOGETHER = 3, WAIT = 30000;
  let state_ = null, loading = null, turn = 0;
  const listeners = [];
  const tell = () => { for (const listener of listeners) listener(state_); };

  // The names of tests come from the engine, which takes a few seconds to load
  let named;
  const names = new Promise(done => { named = done; });
  const words = () => ({ kinds: about.kinds, threats: about.threats, amounts: about.amounts, fixes: about.fixes });

  const fresh = () => ({ from: "team", rows: [], notes: {}, comments: null, results: [], reading: null, failed: [], saved: null, trouble: "" });
  // A row from a newer version is kept. Else two people with different versions of this page would make each other's rows again on every visit.
  const good = (index, folder, seal) => { const row = index.get(folder); return row?.v >= Digest.VERSION && row.seal === seal ? row : null; };
  const rowsOf = data => new Map((data?.offscript === "analytics index" && Array.isArray(data.rows) ? data.rows : []).map(row => [row.folder, row]));

  async function team(mine) {
    const [folders, data, notes] = await Promise.all([Vault.folders(), Vault.page(INDEX), Vault.page(NOTES)]), had = rowsOf(data), now = fresh();
    now.notes = notes?.faults || {};
    now.comments = notes?.comments || null;
    now.results = (notes?.results || []).map(Digest.result).filter(Boolean);
    now.saved = data?.at || null;
    now.rows = folders.map(({ folder, seal }) => good(had, folder, seal)).filter(Boolean);
    const missing = folders.filter(({ folder, seal }) => !good(had, folder, seal)).sort((a, b) => b.folder.localeCompare(a.folder));
    show(now, mine);
    if (!missing.length) return tidyUp(had, folders);
    // Rows from an older version of this page still say something, so they stay until the new ones are there.
    const old = new Map(missing.map(({ folder }) => [folder, had.get(folder)]).filter(([, row]) => row?.v >= Digest.VERSION));
    const ready = now.rows, made = new Map();
    let next = 0, tried = 0;
    const draw = () => { now.rows = [...ready, ...made.values(), ...[...old].filter(([folder]) => !made.has(folder)).map(([, row]) => row)]; now.reading = tried < missing.length ? [tried, missing.length] : null; show(now, mine); };
    draw();
    let timer;
    const known = await Promise.race([names.then(() => true), new Promise(done => { timer = setTimeout(() => done(false), WAIT); })]);
    clearTimeout(timer);
    await Promise.all(Array.from({ length: TOGETHER }, async () => {
      while (next < missing.length) {
        const { folder, seal } = missing[next++];
        try {
          const summary = await Vault.page(`${folder}/summary.json`);
          if (summary?.offscript === "stored run") {      // without a summary it is still being stored, so not a run yet
            const { run } = await Vault.fetchRun({ folder, parts: summary.parts }, () => {}, false);
            made.set(folder, Digest.make(run, words(), { folder, seal, parts: summary.parts }));
          }
        } catch (error) { now.failed.push(folder); Debug.add("warn", "analytics", `Could not read ${folder}: ${error.message}`, { trace: error.stack }); }
        tried += 1;
        draw();
      }
    }));
    if (made.size && known) await store(made);
  }
  // The index is rewritten when a run it lists is gone.
  const tidyUp = (had, folders) => had.size > folders.length ? store(new Map()) : null;

  // Someone else may have added rows in the meantime, so the newest index is read again first.
  async function store(made) {
    if (!Vault.canStore()) return;
    try {
      const [folders, data] = await Promise.all([Vault.folders(), Vault.page(INDEX)]), had = rowsOf(data);
      const rows = folders.map(({ folder, seal }) => made.get(folder)?.seal === seal ? made.get(folder) : had.get(folder)).filter(Boolean).sort((a, b) => b.created - a.created), at = Date.now();
      await Vault.keep("Update the analytics index", { [INDEX]: { offscript: "analytics index", version: 1, at, rows: Digest.lighten(rows) } });
      if (state_) { state_.saved = at; tell(); }
    } catch (error) { Debug.add("warn", "analytics", `The index could not be updated: ${error.message}`); }      // the page has all rows anyway, and the next visit tries again
  }

  // Runs of this browser only: simulations, and real runs that were never stored
  const kept = new Map();
  async function here(mine) {
    const now = { ...fresh(), from: "here" };
    for (const run of await Store.runs()) {
      if (!run.events.some(event => event.kind === "start")) continue;
      const mark = `${run.events.length}|${run.ended}|${Object.keys(run.ears || {}).length}|${Object.keys(about.kinds).length}`;
      if (kept.get(run.id)?.mark !== mark) { try { kept.set(run.id, { mark, row: Digest.make(run, words()) }); } catch (error) { Debug.add("warn", "analytics", `Could not read ${run.id}: ${error.message}`, { trace: error.stack }); continue; } }
      now.rows.push(kept.get(run.id).row);
    }
    show(now, mine);
  }

  // Only the latest load may draw. An earlier one can still be reading when someone changes what to look at.
  // Clips that were picked by hand to show a fault say nothing about how often it happens, so no page counts them.
  function show(now, mine = turn) { if (mine !== turn) return; now.rows = now.rows.filter(row => !row.picked).sort((a, b) => b.created - a.created); state_ = now; tell(); }

  // `from` is "team" or "here". Several calls at once are one load.
  let chosen = null;
  async function load(from = chosen, again = false) {
    const can = await Vault.canRead();
    const which = from || (can ? "team" : "here");
    if (loading && loading.which === which && !again) return loading.work;
    if (which === "team" && !again && state_?.from === "team" && !state_.trouble && Date.now() - state_.loaded < 60000) { tell(); return; }
    chosen = from;
    const mine = ++turn;
    const work = (which === "team" ? team(mine) : here(mine)).then(() => { if (mine === turn && state_) state_.loaded = Date.now(); }).catch(error => {
      Debug.add("error", "analytics", `Could not load the results: ${error.message}`, { trace: error.stack });
      show({ ...fresh(), from: which, rows: state_?.from === which ? state_.rows : [], notes: state_?.notes || {}, trouble: [401, 403, 404].includes(error.status) ? "These results are not open to you yet. Ask the team for the link." : error.message }, mine);
    }).finally(() => { if (loading?.work === work) loading = null; });
    loading = { which, work };
    return work;
  }

  // What the team decided about one fault, for example that it is our own mistake. Everyone who opens the page sees it.
  async function change(edit) {
    const data = await Vault.page(NOTES) || { offscript: "review", version: 1, faults: {} };
    data.faults ||= {};
    edit(data);
    data.at = Date.now();
    await Vault.keep("Update the review notes", { [NOTES]: data });
    if (state_) { state_.notes = data.faults; state_.comments = data.comments || null; state_.results = (data.results || []).map(Digest.result).filter(Boolean); tell(); }
  }
  const decide = (key, note) => change(data => { if (note) data.faults[key] = { ...data.faults[key], ...note, at: Date.now() }; else delete data.faults[key]; });
  const comment = (text, by) => change(data => { data.comments = text.trim() ? { text: text.trim().slice(0, 6000), by, at: Date.now() } : null; });

  // Results measured outside the app, kept beside the runs in the private store. Without that store they stay on this page only.
  async function addResult(one) {
    if (state_?.from === "team" && Vault.canStore()) return change(data => { data.results = [...(data.results || []).filter(old => old.title !== one.title), one].slice(-20); });
    state_.results = [...(state_.results || []).filter(old => old.title !== one.title), one];
    tell();
  }
  async function dropResult(title) {
    if (state_?.from === "team" && Vault.canStore()) return change(data => { data.results = (data.results || []).filter(old => old.title !== title); });
    state_.results = (state_.results || []).filter(old => old.title !== title);
    tell();
  }

  return { load, decide, comment, addResult, dropResult, names: () => named(), get: () => state_, watch(listener) { listeners.push(listener); } };
})();
