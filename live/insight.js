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

  async function runs() {
    const all = await Store.runs();
    if (!all.length) return $("runs-list").replaceChildren(make("p", { textContent: "No runs yet. Start one and it will be kept here." }), make("a", { href: "#new", textContent: "Start a run" }));
    $("runs-list").replaceChildren(make("div", { className: "scroll" }, make("table", {}, make("thead", {}, make("tr", {}, ["Run", "Voice", "First tries wrong", "Faults", "Clips and cost", ""].map(text => make("th", { textContent: text })))), make("tbody", {}, all.map(run => {
      const looks = firstLooks(run).flatMap(test => test.clips), wrong = looks.filter(clip => clip.bad).length, held = rules(run).filter(entry => entry.held).length;
      return make("tr", {}, make("td", {}, make("b", { textContent: name(run) }), make("small", { textContent: `${when(run.created)}${run.ended ? "" : ", stopped early"}${run.settings?.seed ? `, seed ${run.settings.seed}` : ""}` })),
        make("td", {}, make("span", { className: "tag off", textContent: voice(run) })), make("td", { className: "num" }, looks.length ? `${wrong} of ${looks.length} takes` : "None", looks.length > 0 && bar(wrong / looks.length)), make("td", { textContent: held ? `${held} explained` : "None explained" }),
        make("td", { className: "num", textContent: `${clipsIn(run)}, ${start(run).live ? rupees(spent(run)) : "free"}` }),
        make("td", {}, make("div", { className: "do" }, button("Open", () => openRun(run.id)), button("Save file", () => save(run)), button("Delete", event => {
          const node = event.target;
          if (node.textContent === "Delete") { node.textContent = "Delete for good?"; return; }
          Store.drop(run.id).then(runs);
        }))));
    })))));
  }

  async function bundle(run) {
    const names = new Set(cases(run).flatMap(test => test.clips.flatMap(clip => [clip.clip, clip.tone?.plain_clip, clip.feeling?.plain_clip])).filter(Boolean)), sounds = {};
    for (const file of names) {
      const bytes = await Store.sound(run.id, file);
      if (bytes) { let text = ""; for (let i = 0; i < bytes.length; i += 32768) text += String.fromCharCode(...bytes.subarray(i, i + 32768)); sounds[file] = btoa(text); }
    }
    return JSON.stringify({ offscript: "run", version: 2, ...run, sounds });
  }
  async function save(run) { saveFile(await bundle(run), `offscript-${name(run).toLowerCase().replace(/[^a-z]+/g, "-")}-${new Date(run.created).toISOString().slice(0, 16).replace(/[:T]/g, "-")}.json`); }

  $("open-run").onclick = () => $("run-file").click();
  $("run-file").onchange = async event => {
    const [file] = event.target.files;
    event.target.value = "";
    if (!file) return;
    problem("runs-problem");
    let data;
    try { data = JSON.parse(await file.text()); } catch { data = null; }
    if (data?.offscript !== "run" || !Array.isArray(data.events)) return problem("runs-problem", "That file is not a saved run.");
    const { sounds = {}, offscript, version, ...run } = data;
    run.id ||= `file-${Date.now()}`;
    run.created ||= Date.parse(data.saved) || file.lastModified || Date.now();
    run.ended ||= done(run) ? run.created : null;
    run.events.forEach((item, n) => { if (item.kind === "case") item.id ??= n; if (item.kind === "start") item.goal ||= "mistakes"; });
    for (const [file, text] of Object.entries(sounds)) await Store.putSound(run.id, file, Uint8Array.from(atob(text), c => c.charCodeAt(0)));
    await Store.putRun(run);
    openRun(run.id);
  };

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
        share("By language", "The same tests in different languages", group(({ run }) => start(run).language)),
        share("By speaker", "The two voices we use in each language", group(({ test }) => `${cap(test.point.speaker)} speaker`)),
        lengths("What went wrong", "First tries, by kind of fault. One clip can have more than one", faults, value => many(value, "clip")),
        lengths("How long each model takes", "The middle value of all calls in real runs", Object.fromEntries(Object.entries(waits).map(([id, list]) => [id, median(list)])), value => `${value.toFixed(1)} s`),
        lengths("Where the money went", "Estimated from list prices, real runs only", costs, rupees),
      ].filter(Boolean)));
  }

  // The report

  const FIXES = [[/^feeling/, "Check that each feeling changes the sound for every speaker and message length before release."], [/^fact:date/, "Read dates day first for Indian languages, or say in the docs which order is used."], [/changed the tone|switched off/, "Offer a separate field for directions, or an option to treat text as plain words. Warn whenever a direction is used."], [/^fact:not/, "Check that words that carry a “not” survive every feeling."], [/^fact:/, "Check amounts and codes in this condition before each release."], [/^loop/, "Stop a clip that repeats the same words."], [/^cut ending/, "Check that a clip ends in silence before returning it."], [/read aloud/, "Reject marks the model does not know, with a clear error."]];
  const table = (head, rows) => rows.length ? `| ${head.join(" | ")} |\n|${head.map(() => "---").join("|")}|\n${rows.map(row => `| ${row.map(cell => String(cell).replace(/\|/g, "/").replace(/\n/g, " ")).join(" | ")} |`).join("\n")}\n` : "";

  function write(run, notes) {
    const meta = start(run), looks = firstLooks(run), clips = looks.flatMap(test => test.clips), every = cases(run).flatMap(test => test.clips), end = done(run), out = [];
    const wrong = clips.filter(clip => clip.bad).length, entries = rules(run);
    out.push(`# Product feedback: ${meta.live ? modelName(meta.model) : "SIMULATION, not a real voice"}`, "", `- **Test:** ${name(run)}`, `- **When:** ${new Date(run.created).toLocaleString()}`, `- **Voice:** ${meta.live ? meta.model : "a pretend voice with faults we planted"}`,
      `- **Size:** ${clipsIn(run)} clips, ${cases(run).length} tests${meta.live ? `, about ${rupees(spent(run))}` : ""}${run.ended ? "" : ". The run was stopped early"}`, `- **Made with:** OffScript. ${meta.live ? "Messages by Sarvam 105B, heard by Saaras v4, judged by code and Prism" : "The voice, the hearing and the judging were all simulated. Do not send this as feedback"}`, "");
    out.push("## In short", "", `${wrong} of ${clips.length} first takes went wrong. ${entries.filter(e => e.held).length ? `${many(entries.filter(e => e.held).length, "fault")} kept coming back, with a cause that predicted new messages.` : "No fault was explained in this run."} **People have ${Object.values(run.heard || {}).some(h => h.good) ? "confirmed at least one by ear." : "not confirmed anything by ear yet, so treat these as leads."}**`, "");
    if (notes.trim()) out.push("## Our comments", "", notes.trim(), "");
    out.push("## What we found", "");
    if (!entries.length && !of(run, "unexplained").length) out.push("Nothing serious kept coming back. Rare faults are easy to miss in a run this size.", "");
    entries.forEach((entry, index) => {
      const proof = cases(run).filter(test => test.stage === "proof" && test.check === entry.check), risky = proof.filter(test => test.fails), bad = risky.flatMap(test => test.clips).filter(clip => clip.bad), all = risky.flatMap(test => test.clips);
      const sample = bad[0] || every.find(clip => clip.bad), warned = bad.filter(clip => clip.warnings.length).length;
      out.push(`### ${index + 1}. ${fault(entry.check)}`, "", `- **When:** ${entry.held ? entry.says.replace("It happens with ", "") : `not explained. We thought "${entry.says.toLowerCase()}", but that failed on new messages`}`, `- **How often:** ${bad.length} of ${all.length} takes, on messages the agent had not used before`, `- **Predicted before recording:** ${entry.right} of ${entry.of} right`,
        `- **Did the service warn?** ${bad.length ? (warned ? `Yes, on ${warned} of ${bad.length}` : "No") : "Not seen"}`, `- **Heard by people:** ${run.heard?.[index]?.text || "not checked yet"}`, ...(run.rechecks || []).filter(r => r.index === index).map(r => `- **${r.cleaned ? "With the text cleaned first" : "Checked again"}:** ${r.words}. ${r.text}`),
        ...(entry.shortest ? [`- **Shortest text that still fails:** ${entry.shortest.text} (${entry.shortest.failed} of ${entry.shortest.takes} takes)`] : []), `- **Suggestion:** ${FIXES.find(([shape]) => shape.test(entry.check))?.[1] || "Listen to the examples and check this condition."}`);
      if (entry.forecast) out.push(`- **Forecasts for the same messages:** our rule ${entry.forecast.rule} of ${entry.forecast.of}, ${entry.forecast.by} ${entry.forecast.prism}, the same guess for every message ${entry.forecast.simple}`);
      if (bad.length) out.push(`- **Request IDs:** ${bad.slice(0, 5).map(clip => clip.request_id).filter(Boolean).join(", ") || "none"}`);
      if (sample) out.push("", `Message: ${sample.text}`, "", `${meta.live ? "Saaras heard" : "Simulated hearing"}: ${sample.heard}`, "", "To repeat it, send this:", "", "```json", JSON.stringify(sample.steps?.speak?.request || { text: sample.sent }, null, 2), "```");
      out.push("");
    });
    for (const item of of(run, "unexplained")) out.push(`### ${fault(item.check)}, cause unknown`, "", `It kept coming back with: ${spokenAs(item.point).toLowerCase()}, ${alsoAs(item.point).toLowerCase()}.`, "");
    const felt = every.filter(clip => clip.feeling).reduce((rows, clip) => { const cell = rows[clip.feeling.asked] ||= [0, 0, 0]; cell[{ yes: 0, unsure: 2 }[clip.feeling.verdict] ?? 1] += 1; return rows; }, {});
    if (Object.keys(felt).length) out.push("## Did each feeling come through?", "", "Each take was compared with the same voice saying the same sentence plainly. This shows if the sound moved the usual way. It cannot tell anger from excitement.", "", table(["Asked for", "Yes", "No", "Not sure"], Object.entries(felt).map(([style, cells]) => [style, ...cells])));
    const votes = Object.values(run.ears || {}), both = votes.filter(v => v.answer !== "unsure" && v.machine !== "unsure");
    if (votes.length) out.push("## What we heard ourselves", "", `One of us played ${many(votes.length, "take")}, knowing what was asked. We agreed with the machine on ${both.filter(v => v.answer === v.machine).length} of ${both.length}.`, "");
    const by = looks.reduce((rows, test) => { const cell = rows[spokenAs(test.point)] ||= [0, 0]; cell[1] += test.clips.length; cell[0] += wrongIn(test); return rows; }, {});
    out.push("## Everything we tried", "", "First takes only.", "", table(["Test", "Went wrong"], Object.entries(by).sort((a, b) => b[1][0] / b[1][1] - a[1][0] / a[1][1]).map(([label, [bad, all]]) => [label, `${bad} of ${all}`])));
    const unsure = [...new Map(every.filter(clip => clip.doubt).map(clip => [clip.clip, clip])).values()];
    if (unsure.length) out.push("## Not sure", "", `The machine could not decide about ${many(unsure.length, "clip")}. None is counted as wrong above, so a person should listen.`, "", table(["Message", "Why", "Request ID"], unsure.slice(0, 20).map(clip => [clip.text, clip.doubt, clip.request_id || "none"])));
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
    const all = (await Store.runs()).filter(run => cases(run).length);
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

  return { runs, analytics, report, write };
})();
