// The Analytics page: what all stored runs say together. The numbers come from live/library.js, which keeps one small row for each run.
//
// Every part of the page is one entry in PARTS: it gets the chosen rows and returns something to show, or nothing. To add a part, add an entry.
const Analytics = (() => {
  const STEP = 20, MORE = { found: STEP, runs: STEP };
  const picks = { from: "", voice: "", goal: "", language: "", days: "", find: "" };
  let shown = "found", drawn = "";
  const voiceOf = row => row.live ? modelName(row.voice) : "Simulation", goalOf = row => GOALS[row.goal] || cap(row.goal || "run");
  const unique = list => [...new Set(list.filter(Boolean))];
  const box = (title, about, ...children) => make("section", { className: "panel" }, make("h2", { textContent: title }), about && make("p", { textContent: about }), ...children);
  const wide = (title, about, ...children) => make("section", { className: "sheet wide" }, make("h2", { textContent: title }), about && make("p", { className: "soft", textContent: about }), ...children);
  const more = (list, all, redraw) => all > MORE[list] && button(`Show ${Math.min(STEP, all - MORE[list])} more of ${all}`, () => { MORE[list] += STEP; redraw(); }, { className: "second more-rows" });
  const DAYS = [["1", "Last 24 hours"], ["7", "Last 7 days"], ["30", "Last 30 days"]];

  // What is chosen lives in the address, so a view can be shared as a link. Names only: never a model's id or a code.
  function readLink(text) { if (text == null) return; const set = new URLSearchParams(text); for (const name of Object.keys(picks)) picks[name] = set.get(name) || ""; }
  function writeLink() { const set = new URLSearchParams(Object.entries(picks).filter(([, value]) => value)); history.replaceState(null, "", `#analytics${set.size ?? [...set].length ? `/${set}` : ""}`); }

  function filters(data) {
    const rows = data.rows, voices = unique(rows.map(voiceOf));
    if (!voices.includes(picks.voice)) picks.voice = "";
    // Different voices are different products, so one is chosen from the start: the real one with the most runs
    if (!picks.voice && drawn !== data.from && voices.length > 1) { const real = rows.filter(row => row.live), tally = Digest.sum(real.map(row => ({ t: { [voiceOf(row)]: 1 } })), "t"); picks.voice = Object.entries(tally).sort((a, b) => b[1] - a[1])[0]?.[0] || ""; }
    drawn = data.from;
    const options = { voice: voices, goal: unique(rows.map(goalOf)).sort(), language: unique(rows.flatMap(row => row.languages)).sort() };
    const select = (name, label, list, none) => { if (picks[name] && !list.some(one => (Array.isArray(one) ? one[0] : one) === picks[name])) picks[name] = ""; const node = make("select", { onchange: event => { picks[name] = event.target.value; MORE.found = MORE.runs = STEP; writeLink(); draw(); } }, make("option", { value: "", textContent: none }), list.map(one => Array.isArray(one) ? make("option", { value: one[0], textContent: one[1] }) : make("option", { value: one, textContent: one }))); node.value = picks[name]; return make("label", {}, label, node); };
    $("an-filters").replaceChildren(...[
      canTeam && make("label", {}, "Runs", (() => { const node = make("select", { onchange: event => { picks.from = event.target.value; picks.voice = ""; drawn = ""; writeLink(); Library.load(picks.from || "team"); } }, make("option", { value: "", textContent: "Stored by the team" }), make("option", { value: "here", textContent: "In this browser" })); node.value = data.from === "here" ? "here" : ""; return node; })()),
      select("voice", "Voice", options.voice, "All voices"), select("goal", "Test", options.goal, "All tests"), select("language", "Language", options.language, "All languages"), select("days", "When", DAYS, "Any time"),
    ].filter(Boolean));
    $("an-filters").onsubmit = event => event.preventDefault();
  }
  const choose = rows => rows.filter(row => (!picks.voice || voiceOf(row) === picks.voice) && (!picks.goal || goalOf(row) === picks.goal) && (!picks.language || row.languages.includes(picks.language)) && (!picks.days || Date.now() - row.created < picks.days * 864e5));

  // Bars for shares of first tries. The numbers stand beside each bar, so nothing depends on its length or colour alone.
  function shares(title, about, table, name = label => label) {
    const rows = Object.entries(table).filter(([, [, of]]) => of).sort((a, b) => b[1][0] / b[1][1] - a[1][0] / a[1][1] || b[1][1] - a[1][1]), top = rows.slice(0, 12);
    return rows.length > 0 && box(title, about, ...top.map(([label, [bad, of]]) => make("div", { className: "meter", title: `${name(label)}: ${bad} of ${of} first tries went wrong. The true rate is probably ${Faults.range(bad, of)}.` }, make("span", { textContent: name(label) }), bar(bad / of), make("span", { className: "num", textContent: `${bad} of ${of}` }))), rows.length > top.length && make("p", { className: "soft", textContent: `And ${rows.length - top.length} more, with a lower share.` }));
  }
  function lengths(title, about, rows, show) {
    const list = rows.filter(([, value]) => value > 0).sort((a, b) => b[1] - a[1]).slice(0, 12), most = Math.max(...list.map(([, value]) => value), 0.0001);
    return list.length > 0 && box(title, about, ...list.map(([label, value]) => make("div", { className: "meter", title: `${label}: ${show(value)}` }, make("span", { textContent: label }), bar(value / most), make("span", { className: "num", textContent: show(value) }))));
  }

  const PARTS = [
    // The totals
    ({ rows, faults }) => {
      const stat = (value, label, about) => make("div", { className: "stat", title: about || "" }, make("b", { textContent: typeof value === "number" ? value.toLocaleString() : value }), make("span", { textContent: label }));
      const sure = faults.filter(one => ["real", "proven"].includes(one.state)).length, strong = faults.filter(one => one.state === "strong").length, first = Object.values(Digest.by(rows, "language", picks.language)).reduce(([bad, of], pair) => [bad + pair[0], of + pair[1]], [0, 0]), checks = Digest.sum(rows, "checks"), proofs = rows.flatMap(row => row.proofs);
      const languages = unique(rows.flatMap(row => row.languages)).length;
      return make("div", { className: "stats" }, stat(rows.length, `${rows.every(row => row.live) ? "real " : ""}run${rows.length === 1 ? "" : "s"}, ${many(languages, "language")}`), stat(Digest.total(rows, row => row.clips), `clips recorded, ${rupees(Digest.total(rows, row => row.live ? row.spent : 0))}`, "Estimated from list prices"),
        stat(sure, `fault${sure === 1 ? "" : "s"} proven or checked by us, and ${many(strong, "strong lead")}`), stat(first[1] ? percent(first[0] / first[1]) : "None", `of first tries went wrong (${first[0]} of ${first[1]})`, "Many tests are hard on purpose, so this is not how often an ordinary message fails"),
        (checks.held || checks.broke) && stat(checks.held || 0, `service checks held, ${checks.broke || 0} did not`), proofs.length > 0 && stat(`${proofs.reduce((sum, one) => sum + one.right, 0)} of ${proofs.reduce((sum, one) => sum + one.of, 0)}`, "sealed predictions came true"));
    },
    // What was found, by how sure we are
    ({ faults, rows }) => {
      const groups = { found: ["Found", faults.filter(one => ["real", "proven", "strong"].includes(one.state))], leads: ["Leads", faults.filter(one => ["lead", "once"].includes(one.state))], mistakes: ["Our mistakes", faults.filter(one => one.state === "mistake")] };
      const wrongs = Digest.mistakes(rows), list = make("div", {}), search = make("input", { type: "search", placeholder: "Search", value: picks.find, className: "find" });
      search.setAttribute("aria-label", "Search the faults");
      if (!groups[shown][1].length) shown = groups.found[1].length ? "found" : groups.leads[1].length ? "leads" : shown;
      const ABOUT = { found: "Each fault is counted once, however many runs found it. Open one to hear it and to see the exact request.", leads: "Seen, but not often enough to be sure. More takes would settle these.", mistakes: "Where our own test or the speech recogniser was wrong, and not the service. We keep these in sight, so nobody reports them." };
      const tabs = make("div", { className: "seg" }, Object.entries(groups).map(([id, [name, items]]) => { const node = button(`${name} ${items.length + (id === "mistakes" ? wrongs.length : 0)}`, () => { shown = id; MORE.found = STEP; fill(); }); node.dataset.id = id; return node; })), note = make("p", { className: "soft" });
      function fill() {
        const words = picks.find.toLowerCase().split(/\s+/).filter(Boolean), items = groups[shown][1].filter(one => { const text = [Faults.title(one), ...Faults.where(one), ...one.languages, one.says, ...one.styles].join(" ").toLowerCase(); return words.every(word => text.includes(word)); });
        for (const node of tabs.children) node.setAttribute("aria-pressed", node.dataset.id === shown);
        note.textContent = ABOUT[shown];
        list.replaceChildren(...[...items.slice(0, MORE.found).map(one => Faults.item(one, faults)), more("found", items.length, fill),
          shown === "mistakes" && wrongs.length > 0 && make("ul", { className: "plain-list" }, wrongs.map(one => make("li", {}, make("span", { className: "tag none", textContent: "Our mistake" }), make("b", { textContent: one.what }), make("small", { textContent: `${one.why} In ${many(one.runs, "run")}${one.clips ? `, ${many(one.clips, "clip")}` : ""}.` })))),
          !items.length && !(shown === "mistakes" && wrongs.length) && make("p", { className: "soft", textContent: words.length ? "Nothing matches your search." : "Nothing here yet." })].filter(Boolean));
      }
      search.oninput = () => { picks.find = search.value; MORE.found = STEP; writeLink(); fill(); };
      fill();
      return wide("What we found", "", make("div", { className: "line" }, tabs, search), note, list);
    },
    // Which test in which language
    ({ rows }) => {
      const { lines, languages } = Digest.map(rows, picks.language);
      if (!lines.length) return null;
      const LEVELS = [[0.6, 4], [0.35, 3], [0.15, 2], [0, 1]], names = { names: Object.assign({}, ...rows.map(row => row.names)) }, untested = Object.values(about.languages).filter(name => !languages.includes(name) && !picks.language);
      const cell = (line, language) => {
        const found = line.cells[language];
        if (!found) return make("td", { className: "gap", textContent: "–", title: `${language}: not tested` });
        const [bad, of, unsure] = found, level = bad ? LEVELS.find(([from]) => bad / of > from)[1] : 0;
        return make("td", { className: `h${level}`, title: `${Faults.nameOf(names, line.kind)}, ${language}: ${bad} of ${of} first tries went wrong. The true rate is probably ${Faults.range(bad, of)}.${unsure ? ` The machine was not sure about ${unsure}.` : ""}` }, `${bad} of ${of}`);
      };
      return wide("Every test, in every language", "How many first tries went wrong. Follow-up takes are left out, because we only repeat what looked wrong. Many of these tests are hard on purpose.",
        make("div", { className: "scroll" }, make("table", { className: "grid-map" }, make("thead", {}, make("tr", {}, make("th", { textContent: "Test" }), languages.map(name => make("th", { textContent: name })))), make("tbody", {}, lines.map(line => make("tr", {}, make("th", { textContent: Faults.nameOf(names, line.kind) }), languages.map(name => cell(line, name))))))),
        make("p", { className: "scale" }, make("span", { className: "h0", textContent: "none wrong" }), make("span", { className: "h1", textContent: "up to 15%" }), make("span", { className: "h2", textContent: "up to 35%" }), make("span", { className: "h3", textContent: "up to 60%" }), make("span", { className: "h4", textContent: "more" }), make("span", { className: "gap", textContent: "– not tested" })),
        untested.length > 0 && make("p", { className: "soft", textContent: `Languages not in this map yet: ${untested.join(", ")}.` }));
    },
    ({ rows }) => { const only = picks.language, flags = Digest.symptoms(rows, only), asked = [0, 1].map(n => Digest.total(rows.filter(row => row.live), row => row.settled?.[n]));
      return make("div", { className: "panels" }, ...[
        lengths("What went wrong", "First tries, by kind of fault. One clip can have more than one", Object.entries(Object.entries(flags).reduce((sum, [flag, times]) => ({ ...sum, [fault(flag)]: (sum[fault(flag)] || 0) + times }), {})), value => many(value, "clip")),
        shares("By style", "The feeling or speed we asked for", Digest.by(rows, "style", only), styleName),
        shares("By speaker", "The voices we used", Digest.by(rows, "speaker", only), name => cap(name.replace(/_/g, " "))),
        !only && shares("By language", "Runs differ in how hard they were, so compare with care", Digest.by(rows, "language")),
        predictions(rows), service(rows), feelings(rows), strain(rows),
        lengths("How long each model takes", `The middle value of the calls in real runs.${asked[1] ? ` ${asked[0]} of ${asked[1]} details needed Prism, the rest were settled by code.` : ""}`, Object.entries({ voice: "The voice", saaras: "Saaras", prism: "Prism", "105b": "Sarvam 105B" }).map(([id, name]) => [name, Digest.middle(rows.filter(row => row.live).flatMap(row => row.waits[id] || []))]), value => `${value.toFixed(1)} s`),
        lengths("Where the money went", "Estimated from list prices, real runs only", Object.entries(Digest.sum(rows.filter(row => row.live), "costs")).map(([id, value]) => [COSTS[id] || cap(id), value]), rupees),
      ].filter(Boolean)); },
    // Every run
    ({ rows }) => {
      const body = make("div", {}), draw = () => body.replaceChildren(make("div", { className: "scroll" }, make("table", { className: "all-runs" }, make("thead", {}, make("tr", {}, ["Run", "First tries wrong", "Faults", "Clips and cost", "How it ended", ""].map(text => make("th", { textContent: text })))), make("tbody", {}, rows.slice(0, MORE.runs).map(row => {
        const first = row.cells.reduce(([bad, of], cell) => [bad + cell[4], of + cell[5]], [0, 0]), faults = row.faults.filter(one => one.state !== "listener").length;
        return make("tr", {}, make("td", {}, make("b", { textContent: `${goalOf(row)}, ${row.language || "not started"}` }), make("small", { textContent: `${when(row.created)}${row.live ? "" : ", simulation"}` })), make("td", { className: "num", textContent: first[1] ? `${first[0]} of ${first[1]}` : "–" }), make("td", { className: "num", textContent: faults || "None" }), make("td", { className: "num" }, many(row.clips, "clip"), row.live && make("small", { textContent: rupees(row.spent) })), make("td", { textContent: cap(row.why || "finished") }), make("td", {}, Faults.openRunButton(row, "Open")));
      })))), ...[more("runs", rows.length, () => draw())].filter(Boolean));
      draw();
      return wide("Every run", "", body);
    },
  ];
  const COSTS = { speech: "The voice", listening: "Saaras", judging: "Prism", ideas: "Sarvam 105B", translation: "Translate" };

  function predictions(rows) {
    const proofs = rows.flatMap(row => row.proofs).filter(one => one.of), of = proofs.reduce((sum, one) => sum + one.of, 0), both = proofs.filter(one => one.prism != null), other = both.reduce((sum, one) => sum + one.of, 0);
    if (!of) return null;
    const meter = (label, right, all) => all > 0 && make("div", { className: "meter", title: `${label}: ${right} of ${all}` }, make("span", { textContent: label }), bar(right / all), make("span", { className: "num", textContent: `${right} of ${all}` }));
    return box("How good our predictions were", "Written down before recording, for new messages", ...[meter("Our rule", proofs.reduce((sum, one) => sum + one.right, 0), of), meter("Prism's guess", both.reduce((sum, one) => sum + one.prism, 0), other), meter("Same guess for all", both.reduce((sum, one) => sum + (one.simple || 0), 0), other)].filter(Boolean),
      make("p", { className: "soft", textContent: `${proofs.filter(one => one.held).length} of ${many(proofs.length, "cause")} held.` }));
  }
  function service(rows) {
    const checks = Digest.sum(rows, "checks"), NAMES = { held: "Held", noted: "Noted", broke: "Did not hold", unclear: "Could not tell", documented: "Works as documented", skipped: "Skipped", invalid: "Not a valid test" }, all = Object.values(checks).reduce((sum, n) => sum + n, 0);
    return all > 0 && box("Checks of the service", "Plain rules about the API, such as limits and dictionaries", ...Object.entries(NAMES).filter(([id]) => checks[id]).map(([id, name]) => make("div", { className: "meter", title: `${name}: ${checks[id]} of ${all}` }, make("span", { textContent: name }), bar(checks[id] / all), make("span", { className: "num", textContent: `${checks[id]} of ${all}` }))));
  }
  function feelings(rows) {
    const sum = {};
    for (const row of rows) for (const [asked, cell] of Object.entries(row.felt || {})) cell.forEach((value, n) => { (sum[asked] ||= [0, 0, 0])[n] += value; });
    return Object.keys(sum).length > 0 && box("Did the feeling come through?", "Compared with the same voice speaking plainly", make("table", {}, make("thead", {}, make("tr", {}, ["Asked for", "Yes", "No", "Not sure"].map(text => make("th", { textContent: text })))), make("tbody", {}, Object.entries(sum).map(([asked, cell]) => make("tr", {}, make("td", { textContent: styleName(asked) }), cell.map(value => make("td", { className: "num", textContent: value })))))));
  }
  function strain(rows) {
    const list = rows.filter(row => row.strain).flatMap(row => Object.entries(row.strain).filter(([, cell]) => Array.isArray(cell) && cell[0]).map(([style, [takes, steps, all]]) => [row.language, styleName(style), `${steps} of ${all} steps`, takes]));
    return list.length > 0 && box("How much noise an amount survives", "More steps is better", make("table", {}, make("thead", {}, make("tr", {}, ["Language", "Style", "Half survive", "Takes"].map(text => make("th", { textContent: text })))), make("tbody", {}, list.slice(0, 30).map(cells => make("tr", {}, cells.map(value => make("td", { textContent: value })))))));
  }

  let canTeam = false;
  function said(data, rows) {
    if (data.trouble) return data.trouble;
    if (!data.rows.length && data.reading) return `Reading ${many(data.reading[1], "stored run")}…`;
    if (!data.rows.length) return data.from === "team" ? "No runs are stored yet." : "Nothing here yet. Finish a run first. The team's real runs open with the link we sent you.";
    const newest = new Date(Math.max(...data.rows.map(row => row.created)));
    return data.from === "team" ? `${many(rows.length, "real run")} stored by the team. The newest is from ${when(newest)}.` : `${many(rows.length, "run")} kept in this browser.${rows.some(row => !row.live) ? " Simulations have faults we planted, so they say nothing about a real voice." : ""}`;
  }
  function draw() {
    const data = Library.get();
    if (!data || $("view-analytics").hidden) return;
    const open = new Set([...document.querySelectorAll("#an-body .bug[open]")].map(node => node.dataset.key)), typing = document.activeElement?.classList.contains("find");
    if (data.rows.length) filters(data); else $("an-filters").replaceChildren();
    const rows = choose(data.rows), faults = Digest.faults(rows, data.notes).filter(one => !picks.language || one.languages.includes(picks.language) || !one.languages.length);
    $("an-about").textContent = said(data, rows);
    $("an-state").textContent = data.reading && data.rows.length ? `Reading new runs: ${data.reading[0]} of ${data.reading[1]}` : data.failed.length ? `${many(data.failed.length, "run")} could not be read. Press Refresh to try again.` : "";
    Faults.quiet();
    $("an-body").replaceChildren(...!rows.length ? [data.rows.length > 0 && make("p", { className: "note", textContent: "No run fits these filters." })].filter(Boolean) : PARTS.map(part => { try { return part({ rows, faults }); } catch (error) { Debug.add("error", "analytics", `A part of the page could not be drawn: ${error.message}`, { trace: error.stack }); return null; } }).filter(Boolean));
    for (const node of document.querySelectorAll("#an-body .bug")) if (open.has(node.dataset.key)) node.open = true;
    if (typing) { const node = document.querySelector("#an-body .find"); node?.focus(); node?.setSelectionRange(node.value.length, node.value.length); }
  }
  // New runs arrive while the page is open, so it is not drawn again while someone reads an open fault or types a note.
  let waiting = null;
  function gently() {
    clearTimeout(waiting);
    const busy = document.querySelector("#an-body audio, #an-body .review[open]");
    if (busy && Library.get()?.reading) { waiting = setTimeout(gently, 1500); return; }
    draw();
  }
  Library.watch(gently);
  $("an-refresh").onclick = async event => { const node = event.currentTarget; node.disabled = true; await Library.load(picks.from || undefined, true); node.disabled = false; };

  async function open(link) {
    if (link !== undefined) readLink(link);
    if (!Library.get()) $("an-about").textContent = "Loading…";
    canTeam = await Vault.canRead();
    await Library.load(picks.from || (canTeam ? "team" : "here"));
  }
  return { open, voiceOf, goalOf };
})();
