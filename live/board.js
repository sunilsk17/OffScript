// The ideas about the service on the New test page: every one with its last result, the proof behind it, and ways to check or fix it.
// A short list at first. "Show all" opens the counts, the filters and the rest.

const Board = (() => {
  const NEEDS = { "second key": "A second key", feelings: "Feelings in the voice settings", flash: "A Flash voice", owner: "The owner's OK", websocket: "The command line" };
  const GOOD = ["held", "noted", "survived"], FEW = 3, MOST = 8, picks = { text: "", seed: "", origin: "", status: "", queue: "" };
  let cache = { rows: [], past: [] }, note = "", busy = false, all = false;
  const { toggle, queueable, scoutNow, importScout, statusOf, tone, setOption, options, count } = Hypotheses;
  const unpick = () => { for (const key of Object.keys(picks)) picks[key] = ""; };
  const change = () => { Hypotheses.draw(); setupReady(); };

  const fit = (row, queued) => (!picks.text || `${row.id} ${row.title} ${row.asks}`.toLowerCase().includes(picks.text.toLowerCase())) && (!picks.seed || row.seed === picks.seed)
    && (!picks.origin || row.origin === picks.origin) && (!picks.status || (picks.status === "Passed" ? GOOD.includes(row.last?.status) : picks.status === "Tested" ? row.tested : statusOf(row) === picks.status))
    && (!picks.queue || (picks.queue === "queued") === queued.has(row.key));

  function flow(rows, queued) {
    const having = test => rows.filter(test).length, broken = having(row => row.last?.status === "invalid");
    const tiles = [["Ideas written", having(row => row.origin === "Scout"), { origin: "Scout" }, ""], ["Ticked", having(row => queued.has(row.key)), { queue: "queued" }, ""],
      ["Tested", having(row => row.tested), { status: "Tested" }, ""], ["Passed", having(row => GOOD.includes(row.last?.status)), { status: "Passed" }, "good"],
      ["Findings", having(row => row.last?.status === "broke"), { status: "Broke" }, "bad"], ...(broken ? [["Need fixing", broken, { status: "Test needs fixing" }, "warm"]] : [])];
    $("hyp-flow").replaceChildren(...tiles.map(([label, value, want, tint]) => {
      const on = Object.entries(want).every(([key, wanted]) => picks[key] === wanted);
      return make("li", { className: tint }, make("button", { type: "button", ariaPressed: String(on), onclick: () => { unpick(); if (!on) Object.assign(picks, want); render(); } }, make("b", { textContent: value }), make("span", { textContent: label })));
    }));
  }

  // Who writes new ideas, and how
  function scoutPanel() {
    const o = options(), f = setup(), live = isReal(), api = f.goal.value === "api", auto = o.mode === "auto";
    const engine = f.ideas.value.trim() ? "DeepSeek" : ideaKey() ? "DeepSeek via Sarvam" : "Built-in code";
    const seg = (label, on, pick) => make("button", { type: "button", ariaPressed: String(on), textContent: label, onclick: pick });
    const target = value => () => { const radio = [...document.querySelectorAll('#start [name="mode"]')].find(node => node.value === value); radio.checked = true; radio.dispatchEvent(new Event("change", { bubbles: true })); };
    const picker = make("select", { ariaLabel: "How many ideas", onchange: event => setOption({ count: Number(event.target.value) }) }, [3, 5, 10].map(n => make("option", { value: n, textContent: `${n} ideas`, selected: n === o.count })));
    const ready = make("button", { className: "go", type: "button", textContent: "Set up an auto run", onclick: () => { f.goal.value = "api"; drawPlan(); goTo("set-review"); } });
    const copy = !auto ? `Writes new ideas from the ${Object.keys(about.seeds || {}).length} seeds and ${about.hypotheses.length} built-in checks${f.share.checked || engine === "Built-in code" ? `, and what ${many(cache.past.length, "earlier test")} found` : ""}. They are added below, already ticked. Nothing runs until you press Start.`
      : `The agent writes ideas, tests them, judges the results and follows up, until you press Stop or it reaches your limit.${api ? " Press Start below." : " It needs the kind “The service only”."}`;
    $("hyp-scout").replaceChildren(
      make("div", {}, make("b", {}, "Scout ", make("span", { className: "engine", textContent: engine })), make("p", { className: "soft", textContent: copy }),
        engine === "Built-in code" ? make("p", { className: "soft" }, "Built-in code only knows a few ideas. ", make("a", { href: "#settings", textContent: "Add a key" }), " and DeepSeek writes them.") : make("p", { className: "soft", textContent: `Each burst costs a few paise of ${engine === "DeepSeek" ? "your DeepSeek" : f.key.value.trim() ? "your Sarvam" : "the team's Sarvam"} credits${live ? "" : ", also while testing a simulation"}.` }),
        note ? make("p", { className: "scouted", role: "status", textContent: note }) : ""),
      make("div", { className: "scout-side" },
        make("div", { className: "line" }, make("div", { className: "seg", role: "group", ariaLabel: "How Scout works" }, seg("Manual (burst)", !auto, () => setOption({ mode: "manual" })), seg("Auto", auto, () => setOption({ mode: "auto" }))),
          make("div", { className: "seg", role: "group", ariaLabel: "Test on" }, seg("Simulation", !live, target("sim")), Server.may().tests ? seg("Real voice, on us", isHouse(), target("house")) : "", seg("Real Sarvam models", live && !isHouse(), target("live")))),
        make("div", { className: "scout-actions" }, ...(auto ? [api ? "" : ready] : [picker, make("button", { className: "go", type: "button", textContent: busy ? "Writing…" : "Write new ideas", disabled: busy, onclick: scoutNow })]),
          make("label", { className: "text file" }, "Add ideas from a file", make("input", { type: "file", accept: ".json,application/json", onchange: importScout }))),
        make("label", { className: "tick" }, make("input", { type: "checkbox", checked: o.listen, onchange: event => setOption({ listen: event.target.checked }) }), "Listen to each clip with Saaras, for ideas about what was said")));
  }

  function filters(rows) {
    const unique = list => [...new Set(list)].filter(Boolean).sort();
    const select = (label, id, values) => make("label", {}, label, make("select", { onchange: event => { picks[id] = event.target.value; render(); } }, make("option", { value: "", textContent: "All" }), values.map(([value, text]) => make("option", { value, textContent: text, selected: picks[id] === value }))));
    const typing = document.activeElement?.id === "hyp-search", at = typing && document.activeElement.selectionStart;
    $("hyp-filters").replaceChildren(
      make("label", {}, "Search", make("input", { id: "hyp-search", type: "search", placeholder: "Search ideas", value: picks.text, oninput: event => { picks.text = event.target.value; clearTimeout(render.wait); render.wait = setTimeout(render, 250); } })),
      select("Seed", "seed", unique(rows.map(row => row.seed)).map(v => [v, v === "new" ? "New" : v])), select("Written by", "origin", unique(rows.map(row => row.origin)).map(v => [v, v])),
      select("Result", "status", ["Tested", "Passed", "Not tested yet", "Held", "Broke", "Test needs fixing", "Noted", "No clear answer", "Not run", "Survived", "Ruled out", "Open"].map(v => [v, v])), select("Ticked", "queue", [["queued", "Ticked"], ["not", "Not ticked"]]));
    if (typing) { $("hyp-search").focus(); $("hyp-search").setSelectionRange(at, at); }
  }

  const open = {}, kept = new Map();     // an open row keeps its details as they are, so nothing typed or playing there is lost
  function line(row, queued) {
    const status = statusOf(row), fix = Hypotheses.fixes()[row.key], waits = fix && (!row.last || fix.at > row.last.at);
    const main = make("tr", { className: "row", tabIndex: 0, ariaExpanded: String(Boolean(open[row.key])) },
      make("td", { className: "q" }, queueable(row) ? make("input", { type: "checkbox", checked: queued.has(row.key), ariaLabel: `Test: ${row.title}`, onclick: event => event.stopPropagation(), onchange: event => { toggle(row, event.target.checked); change(); } }) : ""),
      make("td", { className: "name" }, make("b", {}, make("span", { className: "id", textContent: row.id }), row.title), make("span", { textContent: row.asks })),
      make("td", {}, make("span", { className: "badge", textContent: row.seed === "new" ? "New" : row.seed })),
      make("td", {}, make("span", { className: `badge ${tone(row)}`, textContent: status + (row.last?.sim ? ", simulated" : "") }), waits ? make("small", { textContent: "Fixed, not run again yet" }) : "", row.last?.judge?.runs > 1 ? make("small", { textContent: `${row.last.judge.runs} fresh runs` }) : "", row.last?.review ? make("small", { textContent: `You: ${row.last.review.verdict}` }) : ""),
      make("td", {}, row.severity ? make("span", { className: `sev ${row.severity}`, textContent: row.severity }) : ""));
    const flip = () => { open[row.key] = !open[row.key]; if (!open[row.key]) kept.delete(row.key); render(); };
    main.onclick = event => { if (!event.target.closest(".q")) flip(); };
    main.onkeydown = event => { if (event.target === main && ["Enter", " "].includes(event.key)) { event.preventDefault(); flip(); } };
    if (!open[row.key]) return [main];
    const stamp = `${row.last?.run} ${row.last?.status} ${row.last?.review?.verdict}`;
    if (kept.get(row.key)?.stamp !== stamp) kept.set(row.key, { stamp, node: more(row, status) });
    return [main, kept.get(row.key).node];
  }

  function more(row, status) {
    const facts = [["Written by", row.origin + (row.by ? `, ${row.by}` : "")], ["Seed", row.seed === "new" ? "None named" : `${row.seed}${about.seeds?.[row.seed] ? `: ${about.seeds[row.seed]}` : ""}`], ...(row.axis ? [["What it changes", row.axis]] : []),
      ["Needs", NEEDS[row.needs] || "Nothing extra"], ["Times tested", String(row.tested)],
      ...(row.last ? [["Last result", `${status}${row.last.sim ? " (simulation)" : ""}, ${when(row.last.at)}`], ["What happened", row.last.detail], ...row.last.rows.map(([a, b]) => [a, b])] : [])];
    return make("tr", { className: "more" }, make("td", { colSpan: 5 }, make("dl", {}, facts.filter(([, v]) => v).map(([label, value]) => [make("dt", { textContent: label }), make("dd", { textContent: value })])),
      row.last && row.origin !== "Agent" && evidence(row), row.spec && make("details", {}, make("summary", { textContent: "The check, as data" }), make("pre", { textContent: JSON.stringify(row.spec, null, 2) }))));
  }

  // The repair box, every request of the last test, its sounds, what Saaras heard and the verdict, kept with that run.
  function evidence(row) {
    const last = row.last, item = { id: last.id || row.id, title: row.title, asks: row.asks, seed: row.seed, status: last.status, detail: last.detail, rows: last.rows, evidence: last.evidence, judge: last.judge, clips: last.clips, fault: last.fault };
    const box = make("div", { className: "trail" }), details = make("details", { className: "trail-all" }, make("summary", { textContent: `Evidence, verify and fix (${many(last.evidence.length, "request")})` }), box);
    details.ontoggle = () => {
      if (!details.open || box.childElementCount) return;
      for (const clip of last.clips) { const audio = make("audio", { controls: true }); audio.dataset.clip = clip.clip; box.append(make("p", { className: "soft", textContent: clip.label }), audio); }
      Trail.draw(box, item, last.run);
      box.append(button("Download all evidence", () => Trail.save(item, last.run, row.title), { className: "plain" }));
      box.querySelectorAll("audio[data-clip]").forEach(async audio => { const bytes = await Store.sound(last.run, audio.dataset.clip).catch(() => null); if (bytes) audio.src = URL.createObjectURL(new Blob([bytes], { type: "audio/wav" })); });
    };
    details.open = last.status === "invalid";
    return details;
  }

  function render() {
    if (!about.hypotheses) return;
    const data = Hypotheses.board(), queued = data.queued, rows = data.rows, api = setup().goal.value === "api", ticked = rows.filter(row => queued.has(row.key)).length;
    ({ past: cache.past, busy, note } = { past: data.past, busy: data.busy, note: data.note });
    $("service-ideas").hidden = false;
    $("svc-about").textContent = options().mode === "auto" && api ? "Auto mode is on, so the agent keeps writing and testing ideas by itself."
      : count() ? `${ticked} ticked. ${api ? "Only these run." : "They run before the voice test, inside the same limit."}` : api ? "Nothing ticked, so all of them run." : "Nothing ticked, so this run only tests the voice.";
    scoutPanel();
    $("svc-all").hidden = !all;
    const shown = all ? rows.filter(row => fit(row, queued)) : rows.filter(queueable).sort((a, b) => queued.has(b.key) - queued.has(a.key)).slice(0, Math.min(MOST, Math.max(FEW, ticked)));
    if (all) {
      flow(rows, queued);
      filters(rows);
      const pickable = shown.filter(queueable);
      $("hyp-bar").replaceChildren(button(`Tick the ${pickable.length} shown`, () => { pickable.forEach(row => toggle(row, true)); change(); }, { disabled: !pickable.length }));
    }
    $("hyp-list").replaceChildren(...shown.flatMap(row => line(row, queued)));
    $("hyp-empty").hidden = shown.length > 0;
    $("svc-more").replaceChildren(...(rows.length > FEW ? [button(all ? "Show fewer" : `Show all ${rows.length}, with filters`, () => { all = !all; unpick(); render(); }, { className: "text" })] : []),
      ...(count() ? [button("Untick all", () => { Hypotheses.clear(); change(); }, { className: "text" })] : []));
  }

  // Enter in a box of this list must not send the form it sits in.
  document.getElementById("ideas").addEventListener("keydown", event => { if (event.key === "Enter" && event.target.matches("input:not([type=checkbox])")) event.preventDefault(); });
  return { render };
})();
