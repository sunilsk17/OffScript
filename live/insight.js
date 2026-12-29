// What the runs of this browser say together: the list, the home page figures and the findings. Analytics and the report have their own files.
const Insight = (() => {
  const of = (run, kind) => run.events.filter(event => event.kind === kind);
  const start = run => of(run, "start")[0] || {}, done = run => of(run, "done")[0];
  const cases = run => of(run, "case");
  const spent = run => run.events.reduce((most, event) => Math.max(most, event.spent || 0), 0);
  const clipsIn = run => run.events.reduce((most, event) => Math.max(most, event.made || 0), 0);
  const rules = run => of(run, "remember").map(event => event.entry);
  // First looks only. Follow-up takes were chosen because something looked wrong, so counting them would make a voice look worse.
  const firstLooks = run => cases(run).filter(test => test.stage === "look");
  // A run is named "Topic · Languages". The date, voice and cost are shown beside it, and a simulation says so first.
  const codesIn = text => String(text || "").split(",").filter(code => /^[a-z]{2}-[A-Z]{2}$/.test(code));
  function label(topic, goal, language, asked, live) {
    const codes = codesIn(asked).length ? codesIn(asked) : Object.keys(about.languages).filter(code => about.languages[code] === language);
    const short = code => code.slice(0, 2).toUpperCase();
    const spoken = codes.length > 5 ? `${codes.length} languages` : codes.length ? codes.map(short).join(" ") : language === "Every language" ? "All languages" : language || "not started";
    return [live ? "" : "Sim", topic || (goal === "api" ? "API checks" : GOALS[goal]) || "Run", spoken].filter(Boolean).join(" \u00b7 ");
  }
  const name = run => label(run.name || (start(run).picked ? "Picked clips" : ""), start(run).goal, start(run).language, run.settings?.language, start(run).live);
  // Clips picked by hand to show faults. They come first in the library, because people are sent there to listen.
  const handpicked = row => row.findings?.length > 0 && row.findings.every(one => one.status === "Picked by hand");
  const rowName = row => label(row.name || (handpicked(row) ? "Picked clips" : ""), row.goal, row.language, row.codes, true);      // only real runs are stored
  // The same name twice on one day: the later ones are #2, #3.
  function numbered(items, say) {
    const seen = new Map();
    return new Map([...items].sort((a, b) => a.created - b.created).map(item => {
      const key = `${say(item)} ${new Date(item.created).toDateString()}`, n = (seen.get(key) || 0) + 1;
      seen.set(key, n);
      return [item.id, n > 1 ? `${say(item)} #${n}` : say(item)];
    }));
  }
  const voice = run => start(run).live ? modelName(start(run).model) : "Simulation";

  // Saved runs

  // The last grid of each part of a run: ideas about the voice, and ideas about the service.
  const gridsOf = run => ["service", "voice"].map(part => run.events.findLast(event => event.kind === "grid" && (event.part || "voice") === part)).filter(Boolean);
  // One table out of every run in all languages. Real runs if there are any, else the simulations, never the two mixed.
  function savedGrid(all) {
    const found = all.flatMap(run => gridsOf(run).map(grid => ({ run, grid })));
    // The same id can mean something else in another kind of test, and a new idea gets a new number in every run.
    const unique = (run, grid, id) => id === "easy" ? id : grid.part === "service" && /^N-/.test(id) ? grid.cards.find(card => card.id === id)?.title || id : `${start(run).goal === "sweep" ? "mistakes" : grid.part === "service" ? "service" : start(run).goal} ${id}`;
    const real = found.filter(one => start(one.run).live), use = real.length ? real : found;
    $("runs-grid").hidden = !use.length;
    if (!use.length) return;
    const cards = new Map(), languages = new Set(), cells = new Map(), RANK = ["to test", "not here", "left out", "passed once", "passed", "not sure", "failed"];
    for (const { run, grid } of use) {
      grid.cards.forEach(card => { const id = unique(run, grid, card.id); cards.set(id, { ...card, id }); });
      grid.languages.forEach(code => languages.add(code));
      for (const [id, language, takes, bad, state] of grid.cells) {
        const card = unique(run, grid, id);
        const cell = cells.get(`${card} ${language}`) || [card, language, 0, 0, "to test"];
        cell[2] += takes, cell[3] += bad;
        if (RANK.indexOf(state) > RANK.indexOf(cell[4])) cell[4] = state;
        if (cell[4] === "passed once" && cell[2] > 1) cell[4] = "passed";
        cells.set(`${card} ${language}`, cell);
      }
    }
    $("runs-grid").replaceChildren(make("h2", { textContent: "Every idea, every language" }), make("p", { className: "soft", textContent: `From ${many(new Set(use.map(one => one.run)).size, real.length ? "saved real run" : "saved simulation")}.${real.length ? "" : " A simulation says nothing about a real voice."}` }),
      gridTable({ cards: [...cards.values()], languages: [...languages], cells: [...cells.values()] }), make("p", { className: "soft", textContent: GRID_KEY }));
  }

  // Runs made on this computer by the offscript skill. They are picked up once, so one that you delete stays deleted.
  const SEEN = "offscript-skill-runs", local = ["localhost", "127.0.0.1"].includes(location.hostname);
  let looking = null;
  const pickUp = () => looking ||= (async () => {
    if (!local) return;
    const get = path => fetch(path, { cache: "no-store" }).then(reply => reply.ok ? reply.json() : null).catch(() => null);
    let seen, added = false;
    try { seen = JSON.parse(localStorage.getItem(SEEN)) || []; } catch { seen = []; }
    for (const row of await get("out/skill-runs/index.json") || []) {
      if (seen.includes(row.id)) continue;
      const data = await get(`out/skill-runs/${row.path}`);
      if (data?.offscript !== "run" || !Array.isArray(data.events)) continue;
      await keepRun(data);
      seen.push(row.id);
      added = true;
      try { localStorage.setItem(SEEN, JSON.stringify(seen)); } catch { /* storage may be off */ }
    }
    return added;
  })().finally(() => { looking = null; });

  // The stored parts of one test, as one row
  function wholes(rows) {
    const out = new Map();
    for (const row of rows) { const key = row.suite?.id || row.id; out.set(key, [...(out.get(key) || []), row]); }
    return [...out.values()].map(list => {
      if (!list[0].suite) return list[0];
      const parts = list.sort((a, b) => a.suite.part - b.suite.part), sum = name => parts.reduce((total, row) => total + (row[name] || 0), 0);
      return { ...parts[0], name: Suite.title(parts[0].suite.goals), clips: sum("clips"), spent: sum("spent"), missed: sum("missed"), findings: parts.flatMap(row => row.findings) };
    });
  }
  // The team's stored runs that are not in this browser.
  async function team(mine) {
    await Server.ready();
    let rows = [];
    try { if (Vault.where()) rows = await Vault.list(); } catch (error) { Debug.add("error", "store", `Could not list the team's runs: ${error.message}`); }
    const others = wholes(rows.filter(row => !mine.has(row.id))), titles = numbered(others, rowName);
    $("runs-team").hidden = !others.length;
    $("runs-team").replaceChildren(...(others.length ? [make("h2", { textContent: "From the team" }), make("div", { className: "scroll" }, make("table", {}, make("thead", {}, make("tr", {}, ["Run", "Faults", "Clips and cost", ""].map(text => make("th", { textContent: text })))), make("tbody", {}, others.map(row => {
      const open = button("Open", () => openShared(row, open, "runs-problem"));
      const faults = [...new Set(row.findings.map(one => fault(one.title)))], all = faults.join(". ");
      const said = faults.length ? `${faults.slice(0, 2).map(text => text.length > 90 ? `${text.slice(0, 89)}\u2026` : text).join(". ")}${faults.length > 2 ? `, and ${faults.length - 2} more` : ""}` : row.missed ? `Heard ${many(row.missed, "mistake")}, not repeated yet` : "No mistake heard";
      return make("tr", {}, make("td", {}, make("b", { textContent: titles.get(row.id) }), make("small", { textContent: when(row.created) })),
        make("td", { textContent: said, title: all }),
        make("td", { className: "num", textContent: `${row.clips}, ${rupees(row.spent)}` }), make("td", {}, open));
    }))))] : []));
  }
  async function openShared(row, open, where) {
    if (state?.going) return problem(where, "A run is still going. Stop it or let it finish first.");
    problem(where);
    const label = open.textContent;
    open.disabled = true;
    try {
      await openStored(row, (done, all) => { open.textContent = `Loading ${done} of ${all}`; });
    } catch (error) { Debug.add("error", "store", `Could not open ${row.folder}: ${error.message}`, { trace: error.stack }); problem(where, `This run could not be opened. ${error.message}`); }
    open.disabled = false;
    open.textContent = label;
  }

  // The parts of a whole test are one row
  function grouped(all) {
    const out = new Map();
    for (const run of all) { const key = run.settings?.suite?.id || run.id; out.set(key, [...(out.get(key) || []), run]); }
    return [...out.values()].map(list => {
      if (!list[0].settings?.suite) return list[0];
      const parts = list.sort((a, b) => a.settings.suite.part - b.settings.suite.part), last = parts.at(-1), whole = last.settings.suite.part === last.settings.suite.of;
      return { ...parts[0], id: parts[0].settings.suite.id, name: Suite.title(parts[0].settings.suite.goals), parts, ended: whole ? last.ended : null, events: parts.flatMap(part => part.events) };
    });
  }
  // What is here already is shown at once. Runs made on this computer outside the page can take a while to copy in.
  async function runs() {
    await drawRuns();
    if (await pickUp() && location.hash === "#runs") await drawRuns();
  }
  async function drawRuns() {
    const all = await Store.runs(), stored = await Promise.all(all.map(Vault.status));
    $("store-all").hidden = !Vault.canStore() || !stored.some(one => one?.[2]);
    savedGrid(all);
    const groups = grouped(all), titles = numbered(groups, name);
    team(new Set(all.map(run => run.id)));
    if (!all.length) return $("runs-list").replaceChildren(make("p", { textContent: "No runs yet. Start one and it will be kept here." }), make("a", { href: "#new", textContent: "Start a run" }));
    $("runs-list").replaceChildren(make("div", { className: "scroll" }, make("table", {}, make("thead", {}, make("tr", {}, ["Run", "Voice", "First tries wrong", "Faults", "Clips and cost", ""].map(text => make("th", { textContent: text })))), make("tbody", {}, groups.map(run => {
      const mine = run.parts || [run], says = mine.map(one => stored[all.indexOf(one)]).filter(Boolean), sent = says.find(one => one[2]) || says.find(one => one[1] === " none") || says[0];
      const looks = firstLooks(run).flatMap(test => test.clips), wrong = looks.filter(clip => clip.bad).length, held = rules(run).filter(entry => entry.held).length;
      return make("tr", {}, make("td", {}, make("b", { textContent: titles.get(run.id) }), make("small", { textContent: `${when(run.created)}${run.ended ? "" : ", stopped early"}${run.settings?.seed ? `, seed ${run.settings.seed}` : ""}` }), sent && make("div", { className: "stored" }, make("span", { className: "tag" + sent[1], textContent: sent[0] }), sent[2] && Vault.canStore() && button(sent[2], () => mine.forEach(one => { if (stored[all.indexOf(one)]?.[2]) Vault.store(one.id); }), { className: "text" }))),
        make("td", {}, make("span", { className: "tag off", textContent: voice(run) })), make("td", { className: "num" }, looks.length ? `${wrong} of ${looks.length} takes` : "None", looks.length > 0 && bar(wrong / looks.length)), make("td", { textContent: held ? `${held} explained` : "None explained" }),
        make("td", { className: "num", textContent: `${mine.reduce((sum, one) => sum + clipsIn(one), 0)}, ${start(run).live ? rupees(mine.reduce((sum, one) => sum + spent(one), 0)) : "free"}` }),
        make("td", {}, make("div", { className: "do" }, button("Open", () => openRun(mine[0].id)), button("Save file", () => save(run)), button("Delete", event => {
          const node = event.target;
          if (node.textContent === "Delete") { node.textContent = "Delete for good?"; return; }
          Promise.all(mine.map(one => Store.drop(one.id))).then(runs);
        }))));
    })))));
  }

  // Every clip a run points to
  const soundsOf = run => new Set(cases(run).flatMap(test => test.clips.flatMap(clip => [clip.clip, clip.tone?.plain_clip, clip.feeling?.plain_clip, clip.mirror?.clip])).concat(of(run, "check").flatMap(item => [...(item.clips || []).map(clip => clip.clip), ...(item.evidence || []).map(step => step.clip)])).filter(Boolean));
  async function bundle(run) {
    const sounds = {};
    for (const file of [...soundsOf(run)].sort()) {
      const bytes = await Store.sound(run.id, file);
      if (bytes) { let text = ""; for (let i = 0; i < bytes.length; i += 32768) text += String.fromCharCode(...bytes.subarray(i, i + 32768)); sounds[file] = btoa(text); }
    }
    const { stored, ...rest } = run;
    return JSON.stringify({ offscript: "run", version: 2, ...rest, sounds });
  }
  async function save(run) {
    const bundles = [];
    for (const part of run.parts || []) bundles.push(await bundle(part));
    saveFile(run.parts ? `{"offscript":"test","version":1,"runs":[${bundles.join(",")}]}` : await bundle(run), `offscript-${name(run).toLowerCase().replace(/[^a-z]+/g, "-")}-${new Date(run.created).toISOString().slice(0, 16).replace(/[:T]/g, "-")}.json`);
  }

  $("store-all").onclick = async () => { for (const run of await Store.runs()) if ((await Vault.status(run))?.[2]) Vault.store(run.id); };
  $("open-run").onclick = () => $("run-file").click();
  $("run-file").onchange = async event => {
    const [file] = event.target.files;
    event.target.value = "";
    if (!file) return;
    problem("runs-problem");
    let data;
    try { data = JSON.parse(await file.text()); } catch { data = null; }
    if (data?.offscript === "test" && Array.isArray(data.runs) && data.runs.length && data.runs.every(run => Array.isArray(run.events))) {      // a whole test, with all its parts
      let id;
      for (const run of data.runs) id = await keepRun(run, file.lastModified);
      return openRun(id);
    }
    if (data?.offscript !== "run" || !Array.isArray(data.events)) return problem("runs-problem", "That file is not a saved run.");
    openRun(await keepRun(data, file.lastModified));
  };
  async function keepRun(data, changed) {
    const { sounds = {}, offscript, version, stored, ...run } = data;
    tidy(run, changed, data.saved);
    for (const [file, text] of Object.entries(sounds)) await Store.putSound(run.id, file, Uint8Array.from(atob(text), c => c.charCodeAt(0)));
    await Store.putRun(run);
    return run.id;
  }
  // Runs from older versions and from other places can lack a few things.
  function tidy(run, changed, saved) {
    run.id ||= `file-${Date.now()}`;
    run.created ||= Date.parse(saved) || changed || Date.now();
    run.ended ||= done(run) ? run.created : null;
    run.events.forEach((item, n) => { if (item.kind === "case") item.id ??= n; if (item.kind === "start") item.goal ||= "mistakes"; });
    return run;
  }

  // The team's store: what a stored run says about itself, and the page that lists them

  // Clips picked by hand to show faults that were measured elsewhere, with one line for each fault
  const picked = run => [...new Set(cases(run).map(test => test.check))].map(check => { const takes = cases(run).filter(test => test.check === check).flatMap(test => test.clips); return { title: fault(check), status: "Picked by hand", failed: takes.filter(clip => clip.bad).length, of: takes.length, unit: "clips", cause: "Chosen to show the fault. The report has the real counts.", grade: "" }; });
  const summary = run => ({ id: run.id, ...(run.settings?.suite && { suite: { id: run.settings.suite.id, part: run.settings.suite.part, goals: run.settings.suite.goals } }), title: name(run), name: run.name || "", codes: codesIn(run.settings?.language).join(","), created: run.created, ended: run.ended || null, goal: start(run).goal, language: start(run).language, clips: clipsIn(run), spent: spent(run), sounds: soundsOf(run).size,
    missed: cases(run).flatMap(test => test.clips).filter(clip => clip.bad).length,
    findings: start(run).picked ? picked(run) : found(run).map(one => ({ title: fault(one.check), status: one.status, failed: one.failed, of: one.of, unit: one.unit || "takes", cause: one.cause, grade: one.exam?.grade || "" })), ...(start(run).live && Learn.lessons(start(run).model) ? { book: Learn.lessons(start(run).model) } : {}) });
  // One report from every stored run. The sound is not needed for it, so this loads quickly.
  async function combined(rows) {
    const go = $("shared-write");
    problem("shared-problem");
    go.disabled = true;
    try {
      const runs = [];
      for (const [n, row] of rows.entries()) { go.textContent = `Reading run ${n + 1} of ${rows.length}`; const { run } = await Vault.fetchRun(row, () => {}, false); if (!start(run).picked) runs.push(tidy(run)); }
      $("shared-text").textContent = Combine.write(runs);
      $("shared-report").hidden = false;
      $("shared-report").scrollIntoView();
    } catch (error) { Debug.add("error", "store", `Could not write the report: ${error.message}`, { trace: error.stack }); problem("shared-problem", `The report could not be written. ${error.message}`); }
    go.disabled = false;
    go.textContent = "Write one report for Sarvam";
  }
  $("shared-copy").onclick = async event => { const node = event.target; try { await navigator.clipboard.writeText($("shared-text").textContent); node.textContent = "Copied"; } catch { getSelection().selectAllChildren($("shared-text")); node.textContent = "Selected. Press Ctrl+C"; } setTimeout(() => { node.textContent = "Copy"; }, 2500); };
  $("shared-save").onclick = () => saveFile($("shared-text").textContent, "sarvam-feedback-all-runs.md", "text/markdown");
  // Loads a run of the team with its sound, and opens it. `row` needs its folder, its parts and its id.
  async function openStored(row, say) {
    if (state?.going) throw new Error("A run is still going. Stop it or let it finish first.");
    // Without the sounds, which can be many megabytes. Each one comes when somebody plays it, and the log comes on its own.
    const lend = async one => {
      const { run } = await Vault.fetchRun(one, say, false);
      tidy(run).id = `shared:${one.id}`;
      Store.borrow(run, {}, Vault.finder(one, soundsOf(run)));
      return run;
    };
    const run = await lend(row);
    // The other parts of the same test
    const others = run.settings?.suite ? (await Vault.list()).filter(one => one.suite?.id === run.settings.suite.id && one.id !== row.id && !Store.isBorrowed(`shared:${one.id}`)) : [];
    const parts = [run, ...await Promise.all(others.map(lend))];
    await openRun(run.id);
    [row, ...others].forEach((one, n) => Vault.log(one).then(log => { parts[n].debug = log; if (location.hash === "#debug") Debug.show(); }, error => Debug.add("warn", "store", `Could not read the log of ${one.folder}: ${error.message}`)));
  }
  async function shared() {
    const list = $("shared-list"), about = $("shared-about"), shut = text => { about.textContent = text; list.replaceChildren(); };
    problem("shared-problem");
    await Server.ready();
    if (!Vault.where()) return shut("These results are not open yet.");
    about.textContent = "Looking…";
    let rows;
    try { rows = await Vault.list(); }
    catch (error) { return shut([401, 403, 404].includes(error.status) ? `These results are not open yet.${Vault.canStore() ? " Your code or token cannot read them. Check it in Settings." : ""}` : error.message); }
    about.textContent = rows.length ? `${many(rows.length, "real run")}, with every clip and log. ${await Server.isOpen() || await Vault.isOpen() ? "Anyone with this page can see them." : "Only people with a code or a token can see them."}` : "No runs are stored yet.";
    $("shared-tools").hidden = !rows.length;
    $("shared-write").onclick = () => combined(rows);
    Learn.team(rows);
    list.replaceChildren(...wholes(rows).sort((a, b) => handpicked(b) - handpicked(a)).map(row => {
      const open = button("Open this run", () => openShared(row, open, "shared-problem"), { className: "second" });
      return make("article", { className: "sheet" }, make("div", { className: "head" }, make("div", {}, make("h2", { textContent: rowName(row) }), make("p", { className: "soft", textContent: handpicked(row) ? `Start here to listen. ${many(row.clips, "clip")}: each fault, and in most rows the same message said right. Open the run, then the Tests tab.` : `${when(row.created)}. ${many(row.clips, "clip")}, about ${rupees(row.spent)}${row.ended ? "" : ". Stopped early"}` })), open),
        row.findings.length ? make("ul", { className: "plain-list" }, row.findings.map(one => make("li", {}, make("span", { className: "tag" + (/confirmed|every time/i.test(one.status) && !/not/i.test(one.status) ? " bad" : " off"), textContent: one.status }), make("b", { textContent: fault(one.title) }), make("small", { textContent: `${one.failed} of ${one.of} ${one.unit}. ${one.cause}${GRADE[one.grade] ? ` ${GRADE[one.grade][0]}.` : ""}` })))) : make("p", { className: "soft", textContent: row.missed ? `Heard ${many(row.missed, "mistake")}, not repeated yet.` : "No mistake was heard in this run." }));
    }));
  }

  // Home page figures

  // One verdict for each idea about the service. In a run in all languages the worst one speaks for the idea, and `all` has the rest.
  const verdicts = run => { const ideas = new Map(); for (const item of of(run, "check")) ideas.set(item.id, [...(ideas.get(item.id) || []), item]); return [...ideas.values()].map(all => ({ ...worst(all), all })); };

  // A hypothesis is a possible cause of a fault. It is tested once it gets a verdict, and passes if it then predicts new messages.
  function hypotheses(run) {
    const proposed = new Set(), tested = new Set();
    let check;
    for (const event of run.events) {
      if (event.kind === "ideas") check = event.check;
      if (event.kind !== "ideas" && event.kind !== "settled") continue;
      for (const idea of event.ideas.filter(idea => idea.when)) {
        proposed.add(`${check}|${idea.says}`);
        if (event.kind === "settled") tested.add(`${check}|${idea.says}`);
      }
    }
    // The API checks are hypotheses too. One counts as tested once it ran, whatever it found.
    const ran = verdicts(run).filter(item => !["skipped", "invalid"].includes(item.status)).length;
    return { proposed: proposed.size + of(run, "checks").reduce((sum, item) => sum + item.checks.length, 0), tested: tested.size + ran };
  }

  // The home page figures and the findings list count the same runs: real ones once there are any.
  async function counted() {
    const all = await Store.runs(), live = all.filter(run => start(run).live);
    return { all, live, chosen: live.length ? live : all, about: !all.length ? "No runs yet. These fill in once you start one." : live.length ? `From ${many(live.length, "real run")} stored in this browser. Simulations are not counted.` : `From ${many(all.length, "simulation")} stored in this browser, with faults we planted. They say nothing about Sarvam's voice.` };
  }

  async function home() {
    const { chosen, about: note } = await counted();
    const total = count => chosen.reduce((sum, run) => sum + count(run), 0);
    const figures = [
      [total(run => hypotheses(run).proposed), "Hypotheses", "possible causes proposed"],
      [total(run => hypotheses(run).tested), "Tested", "given a verdict by tests"],
      [total(run => rules(run).filter(entry => entry.held).length + verdicts(run).filter(item => ["held", "noted"].includes(item.status)).length), "Passed", "predictions held, API checks held"],
      [total(run => found(run).length), "Findings", "faults that kept coming back"],
    ];
    $("kpis").replaceChildren(...figures.map(([value, label, about]) => make(label === "Findings" ? "a" : "div", { className: "stat", ...(label === "Findings" && { href: "#findings" }) }, make("b", { textContent: value }), label, make("span", { textContent: `, ${about}${label === "Findings" ? ". See the list" : ""}` }))));
    $("kpi-about").textContent = note;
    $("kpis").parentElement.hidden = !chosen.length;      // four zeros tell a new visitor nothing
  }

  // Findings

  // One finding is a fault that kept coming back in a run: explained by a cause, or not.
  function found(run) {
    const all = cases(run).flatMap(test => test.clips.map((clip, at) => ({ test, clip, at })));
    const explained = rules(run).map((entry, index) => {
      const risky = entry.rows.filter(row => row.fails), names = new Set(risky.flatMap(row => row.bad));
      return { run, check: entry.check, entry, exam: entry.exam, index, point: risky[0]?.point, takes: all.filter(take => take.test.stage === "proof" && take.test.check === entry.check),
        bad: all.filter(take => names.has(take.clip.clip)), failed: risky.reduce((sum, row) => sum + row.failed, 0), of: risky.reduce((sum, row) => sum + row.made, 0),
        facts: entry.facts, status: entry.held ? "Cause confirmed" : "Cause not confirmed", cause: entry.held ? `${entry.says}.` : `We thought: ${entry.says.toLowerCase()}. It did not hold on new messages.` };
    });
    const unexplained = of(run, "unexplained").map(item => {
      if (item.squares) {      // one idea, in every language it failed in
        const card = gridsOf(run).find(grid => grid.part !== "service")?.cards.find(one => one.id === item.idea?.id) || {}, takes = all.filter(take => item.squares.some(([code]) => casesOf([take.test], card, code).length)), bad = takes.filter(take => take.clip.bad);
        const everywhere = item.everywhere ? ` It happens in about ${percent(item.everywhere)} of takes, whatever the setting.` : "";
        return { run, check: item.check, point: item.point, takes, bad, failed: item.squares.reduce((sum, row) => sum + row[1], 0), of: item.squares.reduce((sum, row) => sum + row[2], 0), status: "Cause unknown", facts: [["Idea", item.idea?.title], ["Languages", squaresIn(item)]],
          cause: item.why === "money" ? "It kept coming back, but the limit was reached before we could look for the cause." : `It kept coming back, but we could not work out the cause.${everywhere}` };
      }
      const takes = all.filter(take => take.test.check === item.check && JSON.stringify(take.test.point) === JSON.stringify(item.point)), bad = takes.filter(take => take.clip.bad);
      return { run, check: item.check, exam: item.exam, point: item.point, takes, bad, failed: bad.length, of: takes.length, status: "Cause unknown", cause: "It kept coming back, but we could not work out the cause." };
    });
    const refused = of(run, "contract").filter(item => !item.good && !item.unclear).map(item => ({ run, check: item.check, takes: [], bad: [], failed: 1, of: 1, unit: "requests", confirmed: true, status: "Confirmed in one request",
      cause: `${item.name}: the voice answered ${item.status} instead of refusing.`, facts: [["What we sent", item.name], ["What should happen", item.detail]] }));
    const broke = verdicts(run).filter(item => item.status === "broke").map(item => item.all.length > 1 ? { run, check: item.title, takes: [], bad: [], failed: item.all.filter(one => one.status === "broke").length, of: item.all.length, unit: "languages", confirmed: item.all.some(one => one.status === "broke" && one.judge?.runs > 1), api: item,
      status: `Broke in ${brokeIn(item.all)}, ${item.severity}`, cause: item.detail, fix: API_FIX(item.seed), facts: item.all.map(one => [languageName(one.language), `${STATUS[one.status]}. ${one.detail}`]) } : ({ run, check: item.title, takes: [], bad: [], failed: item.judge?.broke_in ?? 1, of: item.judge?.runs ?? 1, unit: "runs", confirmed: item.judge?.runs > 1, api: item,
      status: item.judge?.runs > 1 ? `Broke every time, ${item.severity}` : `Broke once, not repeated, ${item.severity}`, cause: item.detail, fix: API_FIX(item.seed), facts: item.rows.map(([label, value]) => [label, value]) }));
    return [...explained, ...unexplained, ...refused, ...broke];
  }

  const squaresIn = item => item.squares.map(([code, bad, takes]) => `${languageName(code)} ${bad} of ${takes}`).join(", ");
  const API_FIX = seed => (about.fixes || {})[seed] || "Find out why this broke and tell the service's owner.";

  let urls = [];
  async function player(run, clip) {
    return drawSound(run.id, clip.clip, bytes => {
      if (!bytes) return make("p", { className: "soft", textContent: "The sound of this take is not stored." });
      const src = URL.createObjectURL(new Blob([bytes], { type: "audio/wav" }));
      urls.push(src);
      return make("audio", { controls: true, src });
    });
  }

  const isOpen = run => Boolean(state?.homes.some(home => home.run.id === run.id));      // a part of a whole test counts too
  async function openCheck(finding) {
    if (state?.going && !isOpen(finding.run)) return problem("findings-problem", "A run is still going. Stop it or let it finish first.");
    if (!isOpen(finding.run)) await openRun(finding.run.id);
    location.hash = `check/${finding.api.id}`;
  }

  async function openTake(finding, take) {
    if (state?.going && !isOpen(finding.run)) return problem("findings-problem", "A run is still going. Stop it or let it finish first.");
    if (!isOpen(finding.run)) await openRun(finding.run.id);
    location.hash = `test/${caseId(finding.run, take.test.id)}/${take.at}`;
  }

  async function evidence(finding, where) {
    const { run, entry } = finding, take = finding.bad[0], clip = take?.clip;
    const good = finding.takes.find(other => !other.clip.bad && (!clip || other.clip.text === clip.text)) || finding.takes.find(other => !other.clip.bad);
    const facts = [["Cause", finding.cause],
      ["How often", `${finding.failed} of ${finding.of} ${finding.unit || "takes"} went wrong`],
      ["Where", finding.point ? `${spokenAs(finding.point)}, ${alsoAs(finding.point).toLowerCase()}` : ""],
      ["Prediction", entry ? `${entry.right} of ${entry.of} new messages went as written down before recording. Cause suggested by ${entry.by}.` : ""],
      ["Cross-examined", finding.exam?.says || ""],
      ["Heard by people", (entry && run.heard?.[finding.index]?.text) || "Not checked yet"],
      ["Suggestion", finding.fix || FIXES.find(([shape]) => shape.test(finding.check))?.[1] || "Listen to the examples and check this condition."],
      ["Run", `${name(run)}, ${voice(run)}, ${when(run.created)}`], ...(finding.facts || [])].filter(([, value]) => value);
    const nodes = [make("dl", {}, facts.map(([label, value]) => [make("dt", { textContent: label }), make("dd", { textContent: value })]))];
    if (clip) {
      const sample = [["Sent", clip.sent], ["Meaning", clip.english], ["Heard", clip.heard || "No words"], ["Flags", clip.flags.join("; ")], ["Request ID", clip.request_id]].filter(([, value]) => value);
      nodes.push(make("h3", { textContent: "A take that went wrong" }), make("dl", {}, sample.map(([label, value]) => [make("dt", { textContent: label }), make("dd", { textContent: value })])), await player(run, clip));
      if (good) nodes.push(make("h3", { textContent: "A take that was fine, to compare" }), make("p", { textContent: `Sent: ${good.clip.sent}` }), make("p", { textContent: `Heard: ${good.clip.heard || "No words"}` }), await player(run, good.clip));
      nodes.push(make("details", {}, make("summary", { textContent: "The exact request, to repeat it" }), make("pre", { textContent: JSON.stringify(clip.steps?.speak?.request || { text: clip.sent }, null, 2) })));
    } else if (finding.api) {
      const all = finding.api.all || [finding.api], holder = make("div"), show = async item => {
        const parts = all.length > 1 ? [languagePicker(all, item.language, language => show(all.find(one => one.language === language)))] : [];
        for (const clip of item.clips || []) parts.push(make("p", { className: "soft", textContent: clip.label }), await player(run, clip));
        const box = make("div", { className: "trail" });
        Trail.draw(box, item, run.id);
        box.append(button("Download all evidence", () => Trail.save(item, run.id), { className: "plain" }));
        holder.replaceChildren(...parts, box);
      };
      await show(finding.api);
      nodes.push(holder);
    } else nodes.push(make("p", { textContent: "No failing take is stored for this finding." }));
    if (finding.bad.length) nodes.push(make("h3", { textContent: "All takes that went wrong" }), make("ul", {}, finding.bad.map(other => make("li", {}, button(`Heard: ${other.clip.heard || "no words"}`, () => openTake(finding, other), { className: "plain" })))));
    where.replaceChildren(...nodes);
  }

  // After a model update: every saved voice fault is said again, and marked.
  let checking = null;
  async function savedFaults() {
    return (await Store.runs()).filter(run => start(run).live).flatMap(run => rules(run).map((entry, index) => ({ run, entry, index }))).filter(one => one.entry.held);
  }
  function rerunAll(faults) {
    const say = text => { $("recheck-note").textContent = text; };
    if (state?.going || checking) return say("Something is already running. Wait for it to finish.");
    const key = sarvamKey();
    if (!ready || !key) return say(ready ? "This needs a Sarvam key. Add one in Settings." : "Still loading. Try again in a moment.");
    const cast = Object.assign({}, ...faults.map(one => one.run.settings?.cast?.speakers).reverse());
    checking = faults;
    say(`Checking ${many(faults.length, "fault")}…`);
    worker.postMessage({ type: "recheck_all", key, limit: Number(setup().limit.value), settings: withCast(voiceSettings(), cast),
      items: JSON.stringify(faults.map(({ run, entry, index }) => ({ run: run.id, index, entry, goal: run.settings?.goal, language: run.settings?.language, scene: run.settings?.scene }))) });
  }
  async function rechecked(data) {
    if (data.done || data.last) checking = null;
    if (data.done) return void ($("recheck-note").textContent = `Checked. About ${rupees(data.spent)} spent.`);
    const run = await Store.run(data.run), words = { "still there": "Still there", "looks fixed": "Fixed", changed: "Changed", "cannot tell": "Cannot tell" }[data.verdict] || cap(data.verdict);
    if (!run) return;
    if (data.takes) {
      (run.rechecks ||= []).push({ index: data.index, words, text: `${data.failed} of ${data.takes} new takes went wrong.`, cleaned: false, at: Date.now() });
      await Store.putRun(run);
    }
    $("recheck-note").textContent = `${data.number} of ${data.of}: ${words.toLowerCase()}.`;
    findings();
  }

  async function findings() {
    const faults = await savedFaults();
    $("recheck-bar").hidden = !faults.length;
    $("recheck-go").onclick = () => rerunAll(faults);
    $("recheck-go").textContent = `Rerun all ${many(faults.length, "saved fault")}`;
    $("recheck-cost").textContent = `About ${rupees(faults.reduce((sum, one) => sum + one.entry.rows.filter(row => row.fails).length * 2, 0) * 0.25)} on a real voice, within your limit.`;
    const { chosen, about: note } = await counted(), list = chosen.flatMap(found);
    urls.forEach(url => URL.revokeObjectURL(url));
    urls = [];
    problem("findings-problem");
    $("findings-about").textContent = list.length ? `${many(list.length, "finding")}. Click one to see its evidence. ${note}` : `No findings yet. ${note}`;
    $("findings-list").replaceChildren(...list.map(finding => {
      // A finding about the service opens on the same step-by-step page as a test.
      if (finding.api) return make("a", { className: "bug bug-link", href: "#findings", onclick: event => { event.preventDefault(); openCheck(finding); } }, make("b", { textContent: finding.check }),
        make("span", { className: "tag" + (finding.confirmed ? " bad" : " off"), textContent: finding.status }), make("small", { textContent: `${finding.failed} of ${finding.of} ${finding.unit} went wrong. ${name(finding.run)}, ${when(finding.run.created)}` }));
      const body = make("div", { className: "body" }), row = make("details", { className: "bug" }, make("summary", {}, make("b", { textContent: fault(finding.check) }),
        make("span", { textContent: `${finding.failed} of ${finding.of} ${finding.unit || "takes"}` }), make("span", { className: "tag" + (finding.entry?.held || finding.confirmed ? " bad" : " off"), textContent: finding.status }),
        make("small", { textContent: `${name(finding.run)}, ${when(finding.run.created)}${finding.entry ? latest(finding) : ""}` })), body);
      row.ontoggle = () => { if (row.open && !body.childNodes.length) evidence(finding, body); };
      return row;
    }));
  }

  const latest = finding => { const last = (finding.run.rechecks || []).filter(r => r.index === finding.index).at(-1); return last ? `. Rechecked: ${last.words}` : ""; };

  // What to do about each kind of fault

  const advice = check => FIXES.find(([shape]) => shape.test(check))?.[1] || "Listen to the examples and check this condition.";
  const FIXES = [[/^sounds different from its twin \(/, "Turn both ways of writing into the same words before speaking. Until then, write it the plain way."], [/^sounds different from its twin/, "Bring every text to one form before speaking: Unicode NFC, amounts with one kind of digit and comma, and no hidden characters."], [/^the amount is lost/, "Check how clearly amounts are said in this condition over a phone line, not only in full quality."], [/^feeling/, "Check that each feeling changes the sound for every speaker and message length before release."], [/^fact:date/, "Read dates day first for Indian languages, or say in the docs which order is used."], [/changed the tone|switched off/, "Offer a separate field for directions, or an option to treat text as plain words. Warn whenever a direction is used."], [/^fact:time of day/, "Say AM and PM, or a word such as evening. Read a 24 hour time as it is written, or add the part of the day."], [/^fact:(lower|upper) end/, "Read a range as two whole numbers with a word such as “to” between them, not digit by digit."], [/^fact:not/, "Check that words that carry a “not” survive every feeling."], [/^fact:/, "Check amounts and codes in this condition before each release."], [/^loop/, "Stop a clip that repeats the same words."], [/^limit not enforced/, "Check the length on the server as well, and refuse anything over the limit with a clear error."], [/^audio out of proportion/, "Remove combining marks that are not part of the language before sending text, and cap the audio length of one request."], [/^cut ending/, "Check that a clip ends in silence before returning it."], [/read aloud/, "Reject marks the model does not know, with a clear error."]];

  const open = async id => { await pickUp(); await openRun(id); };
  return { label, open, rechecked, home, findings, runs, shared, openStored, summary, soundsOf, found, advice };
})();
