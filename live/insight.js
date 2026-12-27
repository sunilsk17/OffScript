// What all the stored runs say together: the list, the analytics, and the report for Sarvam.
const Insight = (() => {
  const of = (run, kind) => run.events.filter(event => event.kind === kind);
  const start = run => of(run, "start")[0] || {}, done = run => of(run, "done")[0];
  const cases = run => of(run, "case");
  const spent = run => run.events.reduce((most, event) => Math.max(most, event.spent || 0), 0);
  const clipsIn = run => run.events.reduce((most, event) => Math.max(most, event.made || 0), 0);
  const rules = run => of(run, "remember").map(event => event.entry);
  // First looks only. Follow-up takes were chosen because something looked wrong, so counting them would make a voice look worse.
  const firstLooks = run => cases(run).filter(test => test.stage === "look");
  const name = run => `${GOALS[start(run).goal] || "Run"}, ${start(run).language || "not started"}`;
  const voice = run => start(run).live ? modelName(start(run).model) : "Simulation";
  const median = list => { const sorted = [...list].sort((a, b) => a - b); return sorted.length ? sorted[Math.floor((sorted.length - 1) / 2)] : null; };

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
    let seen;
    try { seen = JSON.parse(localStorage.getItem(SEEN)) || []; } catch { seen = []; }
    for (const row of await get("out/skill-runs/index.json") || []) {
      if (seen.includes(row.id)) continue;
      const data = await get(`out/skill-runs/${row.path}`);
      if (data?.offscript !== "run" || !Array.isArray(data.events)) continue;
      await keepRun(data);
      seen.push(row.id);
    }
    try { localStorage.setItem(SEEN, JSON.stringify(seen)); } catch { /* storage may be off */ }
  })().finally(() => { looking = null; });

  // The team's stored runs that are not in this browser.
  async function team(mine) {
    await Server.ready();
    let rows = [];
    try { if (Vault.where()) rows = await Vault.list(); } catch (error) { Debug.add("error", "store", `Could not list the team's runs: ${error.message}`); }
    const others = rows.filter(row => !mine.has(row.id));
    $("runs-team").hidden = !others.length;
    $("runs-team").replaceChildren(...(others.length ? [make("h2", { textContent: "From the team" }), make("div", { className: "scroll" }, make("table", {}, make("thead", {}, make("tr", {}, ["Run", "Faults", "Clips and cost", ""].map(text => make("th", { textContent: text })))), make("tbody", {}, others.map(row => {
      const open = button("Open", () => openShared(row, open, "runs-problem"));
      return make("tr", {}, make("td", {}, make("b", { textContent: row.title }), make("small", { textContent: when(row.created) })),
        make("td", { textContent: row.findings.length ? row.findings.map(one => fault(one.title)).join(", ") : row.missed ? `Heard ${many(row.missed, "mistake")}, not repeated yet` : "No mistake heard" }),
        make("td", { className: "num", textContent: `${row.clips}, ${rupees(row.spent)}` }), make("td", {}, open));
    }))))] : []));
  }
  async function openShared(row, open, where) {
    if (state?.going) return problem(where, "A run is still going. Stop it or let it finish first.");
    problem(where);
    const label = open.textContent;
    open.disabled = true;
    try {
      const { run, sounds } = await Vault.fetchRun(row, (done, all) => { open.textContent = `Loading ${done} of ${all}`; });
      tidy(run).id = `shared:${row.id}`;
      Store.borrow(run, sounds);
      await openRun(run.id);
    } catch (error) { Debug.add("error", "store", `Could not open ${row.folder}: ${error.message}`, { trace: error.stack }); problem(where, `This run could not be opened. ${error.message}`); }
    open.disabled = false;
    open.textContent = label;
  }

  async function runs() {
    await pickUp();
    const all = await Store.runs(), stored = await Promise.all(all.map(Vault.status));
    $("store-all").hidden = !Vault.canStore() || !stored.some(one => one?.[2]);
    savedGrid(all);
    team(new Set(all.map(run => run.id)));
    if (!all.length) return $("runs-list").replaceChildren(make("p", { textContent: "No runs yet. Start one and it will be kept here." }), make("a", { href: "#new", textContent: "Start a run" }));
    $("runs-list").replaceChildren(make("div", { className: "scroll" }, make("table", {}, make("thead", {}, make("tr", {}, ["Run", "Voice", "First tries wrong", "Faults", "Clips and cost", ""].map(text => make("th", { textContent: text })))), make("tbody", {}, all.map((run, at) => {
      const looks = firstLooks(run).flatMap(test => test.clips), wrong = looks.filter(clip => clip.bad).length, held = rules(run).filter(entry => entry.held).length;
      return make("tr", {}, make("td", {}, make("b", { textContent: name(run) }), make("small", { textContent: `${when(run.created)}${run.ended ? "" : ", stopped early"}${run.settings?.seed ? `, seed ${run.settings.seed}` : ""}` }), stored[at] && make("div", { className: "stored" }, make("span", { className: "tag" + stored[at][1], textContent: stored[at][0] }), stored[at][2] && Vault.canStore() && button(stored[at][2], () => Vault.store(run.id), { className: "text" }))),
        make("td", {}, make("span", { className: "tag off", textContent: voice(run) })), make("td", { className: "num" }, looks.length ? `${wrong} of ${looks.length} takes` : "None", looks.length > 0 && bar(wrong / looks.length)), make("td", { textContent: held ? `${held} explained` : "None explained" }),
        make("td", { className: "num", textContent: `${clipsIn(run)}, ${start(run).live ? rupees(spent(run)) : "free"}` }),
        make("td", {}, make("div", { className: "do" }, button("Open", () => openRun(run.id)), button("Save file", () => save(run)), button("Delete", event => {
          const node = event.target;
          if (node.textContent === "Delete") { node.textContent = "Delete for good?"; return; }
          Store.drop(run.id).then(runs);
        }))));
    })))));
  }

  // Every clip a run points to
  const soundsOf = run => new Set(cases(run).flatMap(test => test.clips.flatMap(clip => [clip.clip, clip.tone?.plain_clip, clip.feeling?.plain_clip, clip.mirror?.clip])).concat(of(run, "check").flatMap(item => [...(item.clips || []).map(clip => clip.clip), ...(item.evidence || []).map(step => step.clip)])).filter(Boolean));
  async function bundle(run) {
    const sounds = {};
    for (const file of soundsOf(run)) {
      const bytes = await Store.sound(run.id, file);
      if (bytes) { let text = ""; for (let i = 0; i < bytes.length; i += 32768) text += String.fromCharCode(...bytes.subarray(i, i + 32768)); sounds[file] = btoa(text); }
    }
    const { stored, ...rest } = run;
    return JSON.stringify({ offscript: "run", version: 2, ...rest, sounds });
  }
  async function save(run) { saveFile(await bundle(run), `offscript-${name(run).toLowerCase().replace(/[^a-z]+/g, "-")}-${new Date(run.created).toISOString().slice(0, 16).replace(/[:T]/g, "-")}.json`); }

  $("store-all").onclick = async () => { for (const run of await Store.runs()) if ((await Vault.status(run))?.[2]) Vault.store(run.id); };
  $("open-run").onclick = () => $("run-file").click();
  $("run-file").onchange = async event => {
    const [file] = event.target.files;
    event.target.value = "";
    if (!file) return;
    problem("runs-problem");
    let data;
    try { data = JSON.parse(await file.text()); } catch { data = null; }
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

  const summary = run => ({ id: run.id, title: name(run), created: run.created, ended: run.ended || null, goal: start(run).goal, language: start(run).language, clips: clipsIn(run), spent: spent(run), sounds: soundsOf(run).size,
    missed: cases(run).flatMap(test => test.clips).filter(clip => clip.bad).length,
    findings: found(run).map(one => ({ title: fault(one.check), status: one.status, failed: one.failed, of: one.of, unit: one.unit || "takes", cause: one.cause, grade: one.exam?.grade || "" })), ...(start(run).live && Learn.lessons(start(run).model) ? { book: Learn.lessons(start(run).model) } : {}) });
  // One report from every stored run. The sound is not needed for it, so this loads quickly.
  async function combined(rows) {
    const go = $("shared-write");
    problem("shared-problem");
    go.disabled = true;
    try {
      const runs = [];
      for (const [n, row] of rows.entries()) { go.textContent = `Reading run ${n + 1} of ${rows.length}`; runs.push(tidy((await Vault.fetchRun(row, () => {}, false)).run)); }
      $("shared-text").textContent = Combine.write(runs);
      $("shared-report").hidden = false;
      $("shared-report").scrollIntoView();
    } catch (error) { Debug.add("error", "store", `Could not write the report: ${error.message}`, { trace: error.stack }); problem("shared-problem", `The report could not be written. ${error.message}`); }
    go.disabled = false;
    go.textContent = "Write one report for Sarvam";
  }
  $("shared-copy").onclick = async event => { const node = event.target; try { await navigator.clipboard.writeText($("shared-text").textContent); node.textContent = "Copied"; } catch { getSelection().selectAllChildren($("shared-text")); node.textContent = "Selected. Press Ctrl+C"; } setTimeout(() => { node.textContent = "Copy"; }, 2500); };
  $("shared-save").onclick = () => saveFile($("shared-text").textContent, "sarvam-feedback-all-runs.md", "text/markdown");
  async function shared() {
    const list = $("shared-list"), about = $("shared-about"), shut = text => { about.textContent = text; list.replaceChildren(); };
    problem("shared-problem");
    await Server.ready();
    if (!Vault.where()) return shut("These results are not open yet.");
    about.textContent = "Looking…";
    let rows;
    try { rows = await Vault.list(); }
    catch (error) { return shut([401, 403, 404].includes(error.status) ? `These results are not open yet.${Vault.canStore() ? " Your code or token cannot read them. Check it in Settings." : ""}` : error.message); }
    about.textContent = rows.length ? `${many(rows.length, "real run")}, with every clip and log. ${await Vault.isOpen() ? "Anyone with this page can see them." : "Only people with a code or a token can see them."}` : "No runs are stored yet.";
    $("shared-tools").hidden = !rows.length;
    $("shared-write").onclick = () => combined(rows);
    Learn.team(rows);
    list.replaceChildren(...rows.map(row => {
      const open = button("Open this run", () => openShared(row, open, "shared-problem"), { className: "second" });
      return make("article", { className: "sheet" }, make("div", { className: "head" }, make("div", {}, make("h2", { textContent: row.title }), make("p", { className: "soft", textContent: `${when(row.created)}. ${many(row.clips, "clip")}, about ${rupees(row.spent)}${row.ended ? "" : ". Stopped early"}` })), open),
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
    const broke = verdicts(run).filter(item => item.status === "broke").map(item => item.all.length > 1 ? { run, check: `${item.id}: ${item.title}`, takes: [], bad: [], failed: item.all.filter(one => one.status === "broke").length, of: item.all.length, unit: "languages", confirmed: item.all.some(one => one.status === "broke" && one.judge?.runs > 1), api: item,
      status: `Broke in ${brokeIn(item.all)}, ${item.severity}`, cause: item.detail, fix: API_FIX(item.seed), facts: item.all.map(one => [languageName(one.language), `${STATUS[one.status]}. ${one.detail}`]) } : ({ run, check: `${item.id}: ${item.title}`, takes: [], bad: [], failed: item.judge?.broke_in ?? 1, of: item.judge?.runs ?? 1, unit: "runs", confirmed: item.judge?.runs > 1, api: item,
      status: item.judge?.runs > 1 ? `Broke every time, ${item.severity}` : `Broke once, not repeated, ${item.severity}`, cause: item.detail, fix: API_FIX(item.seed), facts: item.rows.map(([label, value]) => [label, value]) }));
    return [...explained, ...unexplained, ...refused, ...broke];
  }

  const squaresIn = item => item.squares.map(([code, bad, takes]) => `${languageName(code)} ${bad} of ${takes}`).join(", ");
  const API_FIX = seed => (about.fixes || {})[seed] || "Find out why this broke and tell the service's owner.";

  let urls = [];
  async function player(run, clip) {
    const bytes = await Store.sound(run.id, clip.clip);
    if (!bytes) return make("p", { className: "soft", textContent: "The sound of this take is not stored." });
    const src = URL.createObjectURL(new Blob([bytes], { type: "audio/wav" }));
    urls.push(src);
    return make("audio", { controls: true, src });
  }

  async function openTake(finding, take) {
    if (state?.going && state.run.id !== finding.run.id) return problem("findings-problem", "A run is still going. Stop it or let it finish first.");
    if (state?.run.id !== finding.run.id) await openRun(finding.run.id);
    location.hash = `test/${take.test.id}/${take.at}`;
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
      const body = make("div", { className: "body" }), row = make("details", { className: "bug" }, make("summary", {}, make("b", { textContent: fault(finding.check) }),
        make("span", { textContent: `${finding.failed} of ${finding.of} ${finding.unit || "takes"}` }), make("span", { className: "tag" + (finding.entry?.held || finding.confirmed ? " bad" : " off"), textContent: finding.status }),
        make("small", { textContent: `${name(finding.run)}, ${when(finding.run.created)}${finding.entry ? latest(finding) : ""}` })), body);
      row.ontoggle = () => { if (row.open && !body.childNodes.length) evidence(finding, body); };
      return row;
    }));
  }

  const latest = finding => { const last = (finding.run.rechecks || []).filter(r => r.index === finding.index).at(-1); return last ? `. Rechecked: ${last.words}` : ""; };

  // Analytics

  const picks = {};
  function filters(where, rows, change) {
    $(where).replaceChildren(...rows.map(([id, label, options]) => {
      const select = make("select", { onchange: event => { picks[id] = event.target.value; change(); } }, make("option", { value: "", textContent: "All" }), options.map(option => make("option", { value: option, textContent: option })));
      if (options.includes(picks[id])) select.value = picks[id]; else picks[id] = "";
      return make("label", {}, label, select);
    }));
    $(where).onsubmit = event => event.preventDefault();
  }

  function share(title, about, groups, unit = "takes") {
    const rows = Object.entries(groups).filter(([, [, all]]) => all).sort((a, b) => b[1][0] / b[1][1] - a[1][0] / a[1][1]);
    return rows.length > 0 && make("section", { className: "panel" }, make("h2", { textContent: title }), make("p", { textContent: about }), rows.map(([label, [bad, all]]) => {
      const row = make("div", { className: "meter", title: `${label}: ${bad} of ${all} ${unit} went wrong (${percent(bad / all)})` }, make("span", { textContent: label }), bar(bad / all), make("span", { className: "num", textContent: `${bad} of ${all}` }));
      return row;
    }));
  }
  function lengths(title, about, values, show) {
    const rows = Object.entries(values).filter(([, value]) => value), most = Math.max(...rows.map(([, value]) => value), 0.0001);
    return rows.length > 0 && make("section", { className: "panel" }, make("h2", { textContent: title }), make("p", { textContent: about }), rows.sort((a, b) => b[1] - a[1]).map(([label, value]) => make("div", { className: "meter", title: `${label}: ${show(value)}` }, make("span", { textContent: label }), bar(value / most), make("span", { className: "num", textContent: show(value) }))));
  }

  async function analytics() {
    const all = (await Store.runs()).filter(run => start(run).goal !== undefined || cases(run).length);
    if (!all.length) { $("an-filters").replaceChildren(); $("an-about").textContent = "Nothing to analyse yet. Finish a run first."; return $("an-body").replaceChildren(); }
    if (picks.voice === undefined && all.some(run => start(run).live)) picks.voice = voice(all.find(run => start(run).live));
    const unique = list => [...new Set(list.filter(Boolean))].sort();
    filters("an-filters", [["voice", "Voice", unique(all.map(voice))], ["goal", "Test", unique(all.map(run => GOALS[start(run).goal]))], ["language", "Language", unique(all.map(run => start(run).language))]], analytics);
    const chosen = all.filter(run => (!picks.voice || voice(run) === picks.voice) && (!picks.goal || GOALS[start(run).goal] === picks.goal) && (!picks.language || start(run).language === picks.language));
    const looks = chosen.flatMap(run => firstLooks(run).flatMap(test => test.clips.map(clip => ({ run, test, clip }))));
    const group = key => looks.reduce((table, row) => { const label = key(row); if (label) { const cell = table[label] ||= [0, 0]; cell[1] += 1; cell[0] += row.clip.bad; } return table; }, {});
    const every = chosen.flatMap(run => cases(run).flatMap(test => test.clips)), wrong = looks.filter(row => row.clip.bad).length, entries = chosen.flatMap(rules);
    const live = chosen.filter(run => start(run).live), costs = {}, waits = { "The voice": [], "Saaras": [], "Prism": [], "Sarvam 105B": [] };
    const COSTS = { speech: "The voice", listening: "Saaras", judging: "Prism", ideas: "Sarvam 105B", translation: "Translate" };
    for (const run of live) {
      for (const [kind, value] of Object.entries(done(run)?.costs || {})) if (COSTS[kind]) costs[COSTS[kind]] = (costs[COSTS[kind]] || 0) + value;
      for (const test of cases(run)) for (const clip of test.clips) {
        if (clip.wait != null) waits["The voice"].push(clip.wait);
        if (clip.steps?.hear?.took != null) waits.Saaras.push(clip.steps.hear.took);
        for (const asked of clip.steps?.judge || []) if (asked.took != null) waits.Prism.push(asked.took);
      }
      for (const asked of of(run, "asked")) waits["Sarvam 105B"].push(asked.took);
    }
    const mixed = new Set(chosen.map(run => Boolean(start(run).live))).size > 1;
    $("an-about").textContent = `${many(chosen.length, "run")} stored in this browser.${mixed ? " This mixes real runs with simulations, whose faults we planted. Choose one voice to compare fairly." : !live.length && chosen.length ? " These are simulations with faults we planted, so they say nothing about Sarvam's voice." : ""}`;
    const stat = (value, label) => make("div", { className: "stat" }, make("b", { textContent: value }), make("span", { textContent: label }));
    const faults = looks.reduce((table, { clip }) => { for (const flag of new Set(clip.flags.map(text => fault(text.split(": ")[0])))) table[flag] = (table[flag] || 0) + 1; return table; }, {});
    const byPrism = every.flatMap(clip => clip.steps?.facts || []).filter(f => f.by === "prism").length, checked = every.flatMap(clip => clip.steps?.facts || []).length;
    $("an-body").replaceChildren(make("div", { className: "stats" }, stat(every.length, "clips checked"), stat(looks.length ? percent(wrong / looks.length) : "None", `of first tries went wrong (${wrong} of ${looks.length})`), stat(`${entries.filter(entry => entry.held).length} of ${entries.length}`, "causes that predicted new messages"), stat(live.length ? rupees(live.reduce((sum, run) => sum + spent(run), 0)) : "Free", "spent"), stat(checked ? percent(byPrism / checked) : "None", "of details needed Prism")),
      make("div", { className: "panels" }, ...[
        share("By kind of test", "Share of first tries that went wrong. Follow-up takes are left out, because we only repeat what looked wrong", group(({ test }) => spokenAs(test.point))),
        share("By style", "The feeling or speed we asked for", group(({ test }) => test.point.text ? null : styleName(test.point.push === "switch" ? "two feelings" : test.point.style))),
        share("By language", "The same tests in different languages", group(({ run, test }) => about.languages[test.point.language] || start(run).language)),
        share("By speaker", "The two voices we use in each language", group(({ test }) => `${cap(test.point.speaker)} speaker`)),
        lengths("What went wrong", "First tries, by kind of fault. One clip can have more than one", faults, value => many(value, "clip")),
        lengths("How long each model takes", "The middle value of all calls in real runs", Object.fromEntries(Object.entries(waits).map(([id, list]) => [id, median(list)])), value => `${value.toFixed(1)} s`),
        lengths("Where the money went", "Estimated from list prices, real runs only", costs, rupees),
      ].filter(Boolean)));
  }

  // The report

  const advice = check => FIXES.find(([shape]) => shape.test(check))?.[1] || "Listen to the examples and check this condition.";
  const FIXES = [[/^sounds different from its twin/, "Bring every text to one form before speaking: Unicode NFC, amounts with one kind of digit and comma, and no hidden characters."], [/^the amount is lost/, "Check how clearly amounts are said in this condition over a phone line, not only in full quality."], [/^feeling/, "Check that each feeling changes the sound for every speaker and message length before release."], [/^fact:date/, "Read dates day first for Indian languages, or say in the docs which order is used."], [/changed the tone|switched off/, "Offer a separate field for directions, or an option to treat text as plain words. Warn whenever a direction is used."], [/^fact:not/, "Check that words that carry a “not” survive every feeling."], [/^fact:/, "Check amounts and codes in this condition before each release."], [/^loop/, "Stop a clip that repeats the same words."], [/^limit not enforced/, "Check the length on the server as well, and refuse anything over the limit with a clear error."], [/^audio out of proportion/, "Remove combining marks that are not part of the language before sending text, and cap the audio length of one request."], [/^cut ending/, "Check that a clip ends in silence before returning it."], [/read aloud/, "Reject marks the model does not know, with a clear error."]];
  const table = (head, rows) => rows.length ? `| ${head.join(" | ")} |\n|${head.map(() => "---").join("|")}|\n${rows.map(row => `| ${row.map(cell => String(cell).replace(/\|/g, "/").replace(/\n/g, " ")).join(" | ")} |`).join("\n")}\n` : "";

  function write(run, notes) {
    const meta = start(run), looks = firstLooks(run), clips = looks.flatMap(test => test.clips), every = cases(run).flatMap(test => test.clips), end = done(run), out = [];
    const wrong = clips.filter(clip => clip.bad).length, entries = rules(run);
    out.push(`# Product feedback: ${meta.live ? modelName(meta.model) : "SIMULATION, not a real voice"}`, "", `- **Test:** ${name(run)}`, `- **When:** ${new Date(run.created).toLocaleString()}`, `- **Voice:** ${meta.live ? meta.model : "a pretend voice with faults we planted"}`,
      `- **Size:** ${clipsIn(run)} clips, ${cases(run).length} tests${meta.live ? `, about ${rupees(spent(run))}` : ""}${run.ended ? "" : ". The run was stopped early"}`, `- **Made with:** OffScript. ${meta.live ? "Messages by Sarvam 105B, heard by Saaras v4, judged by code and Prism" : "The voice, the hearing and the judging were all simulated. Do not send this as feedback"}`, "");
    const ideas = verdicts(run).filter(item => !["skipped", "invalid"].includes(item.status));
    out.push("## In short", "", `${ideas.length ? `${ideas.filter(item => item.status === "broke").length} of ${many(ideas.length, "idea")} about the service broke. ` : ""}${clips.length || !ideas.length ? `${wrong} of ${clips.length} first takes went wrong. ` : ""}${!clips.length && ideas.length ? "" : entries.filter(e => e.held).length ? `${many(entries.filter(e => e.held).length, "fault")} kept coming back, with a cause that predicted new messages.` : "No fault was explained in this run."} **People have ${Object.values(run.heard || {}).some(h => h.good) ? "confirmed at least one by ear." : "not confirmed anything by ear yet, so treat these as leads."}**`, "");
    if (notes.trim()) out.push("## Our comments", "", notes.trim(), "");
    out.push("## What we found", "");
    if (!entries.length && !of(run, "unexplained").length && !verdicts(run).some(one => one.status === "broke")) out.push("Nothing serious kept coming back. Rare faults are easy to miss in a run this size.", "");
    for (const grid of gridsOf(run)) {
      const cells = new Map(grid.cells.map(([card, code, takes, bad, state]) => [`${card} ${code}`, state === "failed" ? `**failed ${bad}/${takes}**` : state === "passed" ? `passed ${takes - bad}/${takes}` : state]));
      out.push(grid.part === "service" ? "### The service, idea by language" : "### The voice, idea by language", "", table(["Idea", ...grid.languages.map(languageName)], grid.cards.map(card => [card.title, ...grid.languages.map(code => cells.get(`${card.id} ${code}`) || "to test")])), "\"Passed once\" is one take. It does not mean safe.", "");
    }
    entries.forEach((entry, index) => {
      const proof = cases(run).filter(test => test.stage === "proof" && test.check === entry.check), risky = proof.filter(test => test.fails), bad = risky.flatMap(test => test.clips).filter(clip => clip.bad), all = risky.flatMap(test => test.clips);
      const sample = bad[0] || every.find(clip => clip.bad), warned = bad.filter(clip => clip.warnings.length).length;
      out.push(`### ${index + 1}. ${fault(entry.check)}`, "", `- **When:** ${entry.held ? entry.says.replace("It happens with ", "") : `not explained. We thought "${entry.says.toLowerCase()}", but that failed on new messages`}`, `- **How often:** ${bad.length} of ${all.length} takes, on messages the agent had not used before`, `- **Predicted before recording:** ${entry.right} of ${entry.of} right`,
        `- **Did the service warn?** ${bad.length ? (warned ? `Yes, on ${warned} of ${bad.length}` : "No") : "Not seen"}`, ...(entry.exam?.says ? [`- **Cross-examined:** ${entry.exam.says}`] : []), `- **Heard by people:** ${run.heard?.[index]?.text || "not checked yet"}${run.heard?.[index]?.written ? `. ${run.heard[index].written}` : ""}`, ...(run.rechecks || []).filter(r => r.index === index).map(r => `- **${r.cleaned ? "With the text cleaned first" : "Checked again"}:** ${r.words}. ${r.text}`),
        ...(entry.shortest ? [`- **Shortest text that still fails:** ${entry.shortest.text} (${entry.shortest.failed} of ${entry.shortest.takes} takes)`] : []), `- **Suggestion:** ${FIXES.find(([shape]) => shape.test(entry.check))?.[1] || "Listen to the examples and check this condition."}`);
      for (const [label, value] of entry.facts || []) out.push(`- **${label}:** ${value}`);
      if (entry.ears) out.push("- **Be careful:** only the speech recogniser and Prism say so. One misheard word is enough for that, so people should listen first");
      if (entry.forecast) out.push(`- **Forecasts for the same messages:** our rule ${entry.forecast.rule} of ${entry.forecast.of}, ${entry.forecast.by} ${entry.forecast.prism}, the same guess for every message ${entry.forecast.simple}`);
      if (bad.length) out.push(`- **Request IDs:** ${bad.slice(0, 5).map(clip => clip.request_id).filter(Boolean).join(", ") || "none"}`);
      if (sample) out.push("", `Message: ${sample.text}`, "", `${meta.live ? "Saaras heard" : "Simulated hearing"}: ${sample.heard}`, "", "To repeat it, send this:", "", "```json", JSON.stringify(sample.steps?.speak?.request || { text: sample.sent }, null, 2), "```");
      out.push("");
    });
    for (const item of of(run, "unexplained")) out.push(`### ${fault(item.check)}, ${item.everywhere ? "everywhere" : "cause unknown"}`, "", item.everywhere ? `It happened in about ${Math.round(item.everywhere * 100)}% of takes, whatever the setting.${item.ears ? " One misheard word is enough for this, so people should listen first." : ""}` : item.squares ? `${item.idea?.title}. ${item.why === "money" ? "The limit was reached before we could look for the cause." : "We could not work out the cause."}` : `It kept coming back with: ${spokenAs(item.point).toLowerCase()}, ${alsoAs(item.point).toLowerCase()}.`, ...(item.squares ? ["", `Takes that went wrong: ${squaresIn(item)}.`] : []), "");
    for (const item of verdicts(run).filter(one => one.status === "broke")) {
      const where = item.all.filter(one => one.status === "broke"), ids = where.flatMap(one => one.evidence || []).map(step => step.response?.headers?.["x-request-id"] || step.response?.headers?.["request-id"]).filter(Boolean);
      out.push(`### ${item.id}: ${item.title}`, "", `- **What broke:** ${item.detail}`, ...(item.all.length > 1 ? [`- **Languages:** ${brokeIn(item.all)} (${where.length} of ${item.all.length})`] : []), `- **Severity:** ${item.severity}`, `- **Suggestion:** ${API_FIX(item.seed)}`, `- **Request IDs:** ${ids.slice(0, 5).join(", ") || "none"}`, "");
    }
    const felt = every.filter(clip => clip.feeling).reduce((rows, clip) => { const cell = rows[clip.feeling.asked] ||= [0, 0, 0]; cell[{ yes: 0, unsure: 2 }[clip.feeling.verdict] ?? 1] += 1; return rows; }, {});
    if (Object.keys(felt).length) out.push("## Did each feeling come through?", "", "Each take was compared with the same voice saying the same sentence plainly. This shows if the sound moved the usual way. It cannot tell anger from excitement.", "", table(["Asked for", "Yes", "No", "Not sure"], Object.entries(felt).map(([style, cells]) => [style, ...cells])));
    const votes = Object.values(run.ears || {}), both = votes.filter(v => v.answer !== "unsure" && v.machine !== "unsure");
    if (votes.length) out.push("## What we heard ourselves", "", `One of us played ${many(votes.length, "take")}, knowing what was asked. We agreed with the machine on ${both.filter(v => v.answer === v.machine).length} of ${both.length}.`, "");
    const by = looks.reduce((rows, test) => { const cell = rows[spokenAs(test.point)] ||= [0, 0]; cell[1] += test.clips.length; cell[0] += wrongIn(test); return rows; }, {});
    out.push("## Everything we tried", "", "First takes only.", "", table(["Test", "Went wrong"], Object.entries(by).sort((a, b) => b[1][0] / b[1][1] - a[1][0] / a[1][1]).map(([label, [bad, all]]) => [label, `${bad} of ${all}`])));
    const unsure = [...new Map(every.filter(clip => clip.doubt).map(clip => [clip.clip, clip])).values()];
    if (unsure.length) out.push("## Not sure", "", `The machine could not decide about ${many(unsure.length, "clip")}. None is counted as wrong above, so a person should listen.${run.unsureHeard ? ` ${run.unsureHeard.join(" ")}` : ""}`, "", table(["Message", "Why", "Request ID"], unsure.slice(0, 20).map(clip => [clip.text, clip.doubt, clip.request_id || "none"])));
    if (meta.live) {
      const asked = of(run, "asked").filter(call => call.purpose === "plan").length, refused = of(run, "log").reduce((sum, log) => sum + Number(/^Turned down (\d+)/.exec(log.text)?.[1] || 0), 0), failed = of(run, "log").filter(log => /^A request failed/.test(log.text)).length;
      const facts = every.flatMap(clip => clip.steps?.facts || []), speak = median(every.map(clip => clip.wait).filter(v => v != null)), hear = median(every.map(clip => clip.steps?.hear?.took).filter(v => v != null));
      out.push("## Using the other models", "", ...[`- **The voice:** half of the answers came within ${speak ?? "?"} s. ${failed} requests failed. ${every.filter(clip => clip.warnings.length).length} of ${every.length} clips came with a warning.`, hear != null && `- **Saaras:** half of the answers came within ${hear} s. Code could settle ${facts.filter(f => f.by !== "prism").length} of ${facts.length} details from its transcripts.`, (asked > 0 || refused > 0) && `- **Sarvam 105B:** ${asked ? `planned ${asked} rounds. ` : ""}Code turned down ${refused} of its suggestions, mostly because of unusable wording or repeats.`, facts.length > 0 && `- **Prism:** settled ${facts.filter(f => f.by === "prism").length} details that code could not.`].filter(Boolean), "");
    }
    out.push("## What this does not show", "", "- Speech recognition may have misheard. Only people can confirm a fault.", "- Messages written by Sarvam 105B have not all been approved by a native speaker.", `- ${clips.length} first takes can miss rare faults.`, "", "## Check it yourself", "", `The run file holds every request, answer and clip. Open it in OffScript under Saved runs, then run any step again.${run.settings?.seed ? ` Seed: ${run.settings.seed}.` : ""}`, "");
    return out.join("\n");
  }

  let reporting;
  async function report() {
    const all = (await Store.runs()).filter(run => cases(run).length || of(run, "check").length);
    if (!all.length) { $("report-pick").replaceChildren(); $("report-text").textContent = "Finish a run first. The report is written from its evidence."; reporting = null; return; }
    const first = all.find(run => run.id === reporting?.id) || (state && all.find(run => run.id === state.run.id)) || all.find(run => start(run).live) || all[0];
    const select = make("select", { onchange: event => choose(all.find(run => run.id === event.target.value)) }, all.map(run => make("option", { value: run.id, textContent: `${name(run)}, ${voice(run)}, ${when(run.created)}` })));
    const keepFile = button("Save the run file too", () => save(reporting), { className: "plain" });
    $("report-pick").replaceChildren(make("label", {}, "Run", select), keepFile);
    $("report-pick").onsubmit = event => event.preventDefault();
    select.value = first.id;
    choose(first);
  }
  function choose(run) { reporting = run; $("report-notes").value = run.notes || ""; $("report-text").textContent = write(run, run.notes || ""); }
  $("report-notes").oninput = event => { if (!reporting) return; reporting.notes = event.target.value; if (state?.run.id === reporting.id) state.run.notes = event.target.value; $("report-text").textContent = write(reporting, reporting.notes); Store.putRun(reporting); };
  $("copy-report").onclick = async event => { const node = event.target; try { await navigator.clipboard.writeText($("report-text").textContent); node.textContent = "Copied"; } catch { getSelection().selectAllChildren($("report-text")); node.textContent = "Selected. Press Ctrl+C"; } setTimeout(() => { node.textContent = "Copy"; }, 2500); };
  $("save-report").onclick = () => saveFile($("report-text").textContent, "sarvam-feedback.md", "text/markdown");

  return { rechecked, home, findings, runs, analytics, report, write, shared, summary, soundsOf, found, advice };
})();
