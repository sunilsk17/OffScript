// The Hypotheses page: every idea about the service, its last result, the proof behind it and ways to check it.
// What is ticked here is ticked under New test too.

const Board = (() => {
  const NEEDS = { "second key": "A second key", feelings: "Feelings in the voice settings", flash: "A Flash voice", owner: "The owner's OK", websocket: "The command line" };
  const GOOD = ["held", "noted", "survived"], picks = { text: "", seed: "", origin: "", status: "", queue: "" };
  let cache = { rows: [], past: [] }, note = "", busy = false;
  const { toggle, queueable, scoutNow, importScout, statusOf, tone, setOption, options, count } = Hypotheses;
  const clear = () => Hypotheses.clear();

  function startRun() {
    location.hash = "new";
    setup().goal.value = "api";
    goTo(3, false);   // the form only starts a run from its last step
    $("start").requestSubmit();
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
    const o = options(), f = setup(), live = f.mode.value === "live", engine = live && f.ideas.value.trim() ? "DeepSeek" : live && f.key.value.trim() ? "DeepSeek via Sarvam" : "Built-in code";
    const seg = (label, mode) => make("button", { type: "button", ariaPressed: String(o.mode === mode), textContent: label, onclick: () => setOption({ mode }) });
    const pick = (label, value) => make("button", { type: "button", ariaPressed: String(f.mode.value === value), textContent: label, onclick: () => {
      const radio = [...document.querySelectorAll('#start [name="mode"]')].find(node => node.value === value);
      radio.checked = true; radio.dispatchEvent(new Event("change", { bubbles: true })); render();
    } });
    const target = live ? `Real run: calls Sarvam and spends your credits, up to ₹${f.limit.value}. ${f.key.value.trim() ? "Sarvam key added." : "No Sarvam key yet. Add it in Settings."}` : "Simulation: a pretend voice, free, no keys needed.";
    const picker = make("select", { ariaLabel: "How many ideas", onchange: event => setOption({ count: Number(event.target.value) }) }, [3, 5, 10].map(n => make("option", { value: n, textContent: `${n} ideas`, selected: n === o.count })));
    const actions = o.mode === "manual"
      ? [picker, make("button", { className: "go", type: "button", textContent: busy ? "Scouting…" : "Scout now", disabled: busy, onclick: scoutNow }), button("Run the queue", startRun, { disabled: !count(), className: "plain" })]
      : [make("button", { className: "go", type: "button", textContent: "Start auto run", onclick: startRun })];
    const copy = o.mode === "manual" ? "Burst: Scout writes a batch of new checks from the seeds and your past results, and adds them to the queue. Nothing is tested until you run the queue."
      : "Scout loops by itself: it writes ideas, tests them on the voice, judges each result, then reads the results to write the next batch. It stops when you press Stop or the spending limit is reached.";
    const reads = `${Object.keys(about.seeds || {}).length || 8} seeds, ${(about.hypotheses || []).length} built-in checks, ${cache.past.length} past ${cache.past.length === 1 ? "result" : "results"}`;
    $("hyp-scout").replaceChildren(
      make("div", {}, make("h2", { id: "scout-title" }, "Scout ", make("span", { className: "engine", textContent: engine })), make("div", { className: "seg", role: "group", ariaLabel: "Mode" }, seg("Manual (burst)", "manual"), seg("Auto", "auto")),
        make("div", { className: "seg", role: "group", ariaLabel: "Test on" }, pick("Simulation", "sim"), pick("Real Sarvam models", "live")), make("p", { className: "soft", textContent: target }),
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
      make("td", { className: "q" }, queueable(row) ? make("button", { type: "button", className: "switch-btn", role: "switch", ariaChecked: String(on), ariaLabel: `${on ? "Remove" : "Queue"} ${row.title}`, onclick: event => { event.stopPropagation(); toggle(row); Hypotheses.draw(); } }) : ""),
      make("td", { className: "name" }, make("b", {}, make("span", { className: "id", textContent: row.id }), row.title), make("span", { textContent: row.asks })),
      make("td", {}, make("span", { className: "badge", textContent: row.seed === "new" ? "New" : row.seed })),
      make("td", {}, make("span", { className: `badge ${tone(row)}`, textContent: status + (row.last?.sim ? " · sim" : "") }), row.last?.judge?.runs > 1 ? make("small", { className: "soft", textContent: ` ${row.last.judge.runs} runs` }) : "", row.last?.review ? make("small", { className: "soft", textContent: ` You: ${row.last.review.verdict}` }) : ""),
      make("td", {}, row.severity ? make("span", { className: `sev ${row.severity}`, textContent: row.severity }) : ""));
    const flip = () => { row.open = !row.open; (open[row.key] = row.open); show(); };
    main.onclick = flip;
    main.onkeydown = event => { if (event.key === "Enter" || event.key === " ") { event.preventDefault(); flip(); } };
    if (!expanded) return [main];
    const facts = [["Origin", row.origin + (row.by ? `, written by ${row.by}` : "")], ["Seed", row.seed === "new" ? "None named" : `${row.seed}${about.seeds?.[row.seed] ? `: ${about.seeds[row.seed]}` : ""}`], ...(row.axis ? [["What it changes", row.axis]] : []),
      ["Needs", NEEDS[row.needs] || "Nothing extra"], ["Times tested", String(row.tested)],
      ...(row.last ? [["Last result", `${status}${row.last.sim ? " (simulation)" : ""}, ${when(row.last.at)}`], ["What happened", row.last.detail], ...row.last.rows.map(([a, b]) => [a, b])] : [])];
    const detail = make("tr", { className: "more" }, make("td", { colSpan: 5 }, make("dl", {}, facts.filter(([, v]) => v).map(([label, value]) => [make("dt", { textContent: label }), make("dd", { textContent: value })])),
      ...(row.last ? [evidence(row)] : []),
      ...(row.spec ? [make("details", {}, make("summary", { textContent: "The check, as data" }), make("pre", { textContent: JSON.stringify(row.spec, null, 2) }))] : [])));
    return [main, detail];
  }
  const open = {};

  // Every request of the last test, its sounds, what Saaras heard and the verdict, kept with that run.
  function evidence(row) {
    const last = row.last, item = { id: last.id || row.id, title: row.title, asks: row.asks, seed: row.seed, status: last.status, detail: last.detail, rows: last.rows, evidence: last.evidence, judge: last.judge, clips: last.clips };
    const box = make("div", { className: "trail" }), details = make("details", { className: "trail-all" }, make("summary", { textContent: `Evidence from the last test (${last.evidence.length} ${last.evidence.length === 1 ? "request" : "requests"})` }), box);
    details.ontoggle = () => {
      if (!details.open || box.childElementCount) return;
      for (const clip of last.clips) { const audio = make("audio", { controls: true }); audio.dataset.clip = clip.clip; box.append(make("p", { className: "soft", textContent: clip.label }), audio); }
      Trail.draw(box, item, last.run);
      box.append(button("Download all evidence", () => Trail.save(item, last.run, row.title), { className: "plain" }));
      box.querySelectorAll("audio[data-clip]").forEach(async audio => { const bytes = await Store.sound(last.run, audio.dataset.clip).catch(() => null); if (bytes) audio.src = URL.createObjectURL(new Blob([bytes], { type: "audio/wav" })); });
    };
    return details;
  }

  function render() {
    const data = Hypotheses.board(), queued = data.queued;
    ({ rows: cache.rows, past: cache.past, busy, note } = data);
    if (!about.hypotheses) return;
    const all = cache.rows;
    all.forEach(row => { row.open = open[row.key]; });
    const shown = all.filter(row => fit(row, queued));
    $("hyp-about").textContent = `${all.length} hypotheses from ${new Set(all.map(r => r.seed)).size} seeds and agents. ${queued.size} queued.`;
    flow(all, queued);
    scoutPanel();
    filters(all);
    $("hyp-bar").replaceChildren(button(`Queue the ${shown.filter(queueable).length} shown`, () => { shown.filter(queueable).forEach(row => toggle(row, true)); Hypotheses.draw(); }), button("Clear the queue", () => { clear(); Hypotheses.draw(); }),
      make("label", { className: "file" }, "Import scout file", make("input", { type: "file", accept: ".json,application/json", onchange: importScout })));
    $("hyp-list").replaceChildren(...shown.flatMap(row => line(row, queued)));
    $("hyp-empty").hidden = shown.length > 0;
  }

  async function show() { await Hypotheses.refresh(); render(); }
  return { show, render };
})();
