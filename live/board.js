// The ideas about the service on the New test page: every one with its last result, the proof behind it, and ways to check or fix it.
// A short list at first. "Show all" opens the counts, the filters and the rest.

const Board = (() => {
  const NEEDS = { "second key": "A second key", feelings: "Feelings in the voice settings", flash: "A Flash voice", owner: "The owner's OK", websocket: "The command line" };
  const GOOD = ["held", "noted", "survived"], FEW = 3, MOST = 8, picks = { text: "", seed: "", origin: "", status: "", queue: "" };
  let cache = { rows: [], past: [] }, note = "", busy = false, all = false, progress = null, lastPairs = null;
  const { toggle, queueable, scoutNow, importScout, statusOf, tone, setOption, options, count } = Hypotheses;
  const unpick = () => { for (const key of Object.keys(picks)) picks[key] = ""; };
  const change = () => { Hypotheses.draw(); setupReady(); };

  const fit = (row, queued) => (!picks.text || `${row.id} ${row.title} ${row.asks}`.toLowerCase().includes(picks.text.toLowerCase())) && (!picks.seed || catOf(row) === picks.seed)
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

  const intent = document.getElementById("intent");     // the one box for what to test, kept across redraws

  // Who writes new ideas, and how
  function scoutPanel() {
    const typing = document.activeElement?.id === "focus-text", at = typing && document.activeElement.selectionStart, counting = document.activeElement?.id === "scout-count";
    const o = options(), f = setup(), live = isReal(), api = f.goal.value === "api", pairs = f.goal.value === "pairs", auto = o.mode === "auto" && !pairs, voice = pairs && Hypotheses.voicePanel();
    const engine = f.ideas.value.trim() ? "DeepSeek" : ideaKey() ? "DeepSeek via Sarvam" : "Built-in code";
    const seg = (label, on, pick) => make("button", { type: "button", ariaPressed: String(on), textContent: label, onclick: pick });
    const target = value => () => { const radio = [...document.querySelectorAll('#start [name="mode"]')].find(node => node.value === value); radio.checked = true; radio.dispatchEvent(new Event("change", { bubbles: true })); };
    // The team may type any number. Nothing is redrawn while typing, or the button would move away under the pointer.
    const team = Server.may().team, picker = make("input", { id: "scout-count", type: "number", min: 1, ...(team ? {} : { max: 10 }), value: Hypotheses.wanted(), ariaLabel: "How many ideas", title: team ? "Any number. They are written ten at a time." : "Up to 10. The team code lifts this limit.",
      oninput: () => { Hypotheses.keepCount(picker.value); }, onkeydown: event => { if (event.key === "Enter") event.preventDefault(); } });      // Enter would start a run
    const working = pairs ? voice.writing : busy, write = make("button", { className: "go", type: "button", textContent: !working ? pairs ? "Write voice ideas" : "Write new ideas" : progress?.of > 10 ? `Writing, ${progress.made} of ${progress.of}…` : "Writing…", disabled: Boolean(progress) || (pairs && !voice.hasKey), onclick: pairs ? voice.write : scoutNow });
    const stop = progress?.of > 10 ? button(progress.stop ? "Stopping after this batch…" : "Stop", () => Hypotheses.stopWriting(), { className: "text", disabled: progress.stop }) : "";
    const ready = make("button", { className: "go", type: "button", textContent: "Set up an auto run", onclick: () => { f.goal.value = "api"; drawPlan(); goTo("set-review"); } });
    const copy = pairs ? "Writes ideas about the voice, for areas that published research lists. Our own rules check each one before anything is paid for, and drop those they cannot confirm, or that you or the team tested already."
      : !auto ? `Writes new ideas from the ${Object.keys(about.seeds || {}).length} seeds and ${about.hypotheses.length} built-in checks${f.share.checked || engine === "Built-in code" ? `, and what ${many(cache.past.length, "earlier test")} found` : ""}. They are added below, already ticked. Nothing runs until you press Start.`
      : `The agent writes ideas, tests them, judges the results and follows up, until you press Stop or it reaches your limit.${api ? " Press Start below." : " It needs the kind “The service only”."}`;
    $("hyp-scout").replaceChildren(
      make("div", {}, make("b", {}, "Scout ", make("span", { className: "engine", textContent: engine })), make("p", { className: "soft", textContent: copy }),
        pairs && !voice.hasKey ? make("p", { className: "soft" }, "Writing needs a ", make("a", { href: "#settings", textContent: "Sarvam key" }), " or the team code. The ideas below work without one.") : engine === "Built-in code" ? make("p", { className: "soft" }, "Built-in code only knows a few ideas. ", make("a", { href: "#settings", textContent: "Add a key" }), " and DeepSeek writes them.") : make("p", { className: "soft", textContent: `Each burst costs a few paise of your ${engine === "DeepSeek" ? "DeepSeek" : "Sarvam"} credits${live ? "" : ", also while testing a simulation"}.` }),
        intent,
        make("p", { className: "soft", textContent: engine === "Built-in code" ? "Only DeepSeek can follow what you type here. Built-in code ignores it." : "New ideas follow what you type here. It is sent to DeepSeek, so leave out keys and private details." }),
        pairs ? voice.papers : "",
        (pairs ? voice.note : note) ? make("p", { className: "scouted", role: "status", textContent: pairs ? voice.note : note }) : ""),
      make("div", { className: "scout-side" },
        make("div", { className: "line" },
          pairs ? "" : make("div", { className: "seg-field" }, make("span", { className: "seg-label", textContent: "How Scout works" }), make("div", { className: "seg", role: "group", ariaLabel: "How Scout works" }, seg("Manual (burst)", !auto, () => setOption({ mode: "manual" })), seg("Auto", auto, () => setOption({ mode: "auto" })))),
          make("div", { className: "seg-field" }, make("span", { className: "seg-label", textContent: "Test on" }), make("div", { className: "seg", role: "group", ariaLabel: "Test on" }, seg("Simulation", !live, target("sim")), Server.may().tests ? seg("Real voice, on us", isHouse(), target("house")) : "", seg("Real Sarvam models", live && !isHouse(), target("live"))))),
        make("div", { className: "scout-actions" }, ...(auto ? [api ? "" : ready] : [make("label", { className: "how-many" }, picker, "ideas"), write, stop]),
          make("label", { className: "text file" }, "Add ideas from a file", make("input", { type: "file", accept: ".json,application/json", onchange: importScout }))),
        pairs ? "" : make("label", { className: "tick" }, make("input", { type: "checkbox", checked: o.listen, onchange: event => setOption({ listen: event.target.checked }) }), "Judge with Sarvam 105B and Prism (Saaras transcribes every clip)")));
    intent.querySelector(".line").hidden = $("mode-note").hidden = pairs;      // a plan would change the kind of test
    if (lastPairs !== pairs) { problem("hyp-problem"); lastPairs = pairs; }      // what went wrong with the other kind of idea
    if (counting) $("scout-count")?.focus();
    if (typing) { $("focus-text").focus(); $("focus-text").setSelectionRange(at, at); }
  }

  function filters(rows) {
    const unique = list => [...new Set(list)].filter(Boolean).sort();
    const select = (label, id, values) => make("label", {}, label, make("select", { onchange: event => { picks[id] = event.target.value; render(); } }, make("option", { value: "", textContent: "All" }), values.map(([value, text]) => make("option", { value, textContent: text, selected: picks[id] === value }))));
    const typing = document.activeElement?.id === "hyp-search", at = typing && document.activeElement.selectionStart;
    $("hyp-filters").replaceChildren(
      make("label", {}, "Search", make("input", { id: "hyp-search", type: "search", placeholder: "Search ideas", value: picks.text, oninput: event => { picks.text = event.target.value; clearTimeout(render.wait); render.wait = setTimeout(render, 250); } })),
      select("Category", "seed", unique(rows.map(catOf)).map(v => [v, v])), select("Written by", "origin", unique(rows.map(row => row.origin)).map(v => [v, v])),
      select("Result", "status", ["Tested", "Passed", "Not tested yet", "Held", "Broke", "Test needs fixing", "Noted", "No clear answer", "Not run", "Survived", "Ruled out", "Open"].map(v => [v, v])), select("Ticked", "queue", [["queued", "Ticked"], ["not", "Not ticked"]]));
    if (typing) { $("hyp-search").focus(); $("hyp-search").setSelectionRange(at, at); }
  }

  // The plain-language category and the raw internal code, so a reader is not left decoding "C1-x1".
  const catOf = row => about.categories?.[row.seed] || (row.seed === "new" ? "New idea" : row.seed);
  const codeOf = row => row.id && !["New", "Cause"].includes(row.id) ? row.id : row.seed;
  // One short verdict line for a tested idea, so the result reads as a sentence, not a status word.
  function verdictOf(row) {
    if (!row.last || ["waiting", "skipped"].includes(row.last.status)) return "";
    const text = row.last.judge?.reason || row.last.detail || "";
    return text ? `Verdict: ${String(text).length > 150 ? String(text).slice(0, 149) + "\u2026" : text}` : "";
  }
  // The last result as a plain word, not the engine's status name.
  function plainResult(row) {
    if (!row.last) return { text: "Not tested yet", mood: "none" };
    const s = row.last.status;
    if (GOOD.includes(s)) return { text: "Passed", mood: "good" };
    const all = row.last.all || [];
    if (s === "broke") return { text: `Finding${all.length > 1 ? inLanguages(all) : ""}`, mood: "bad" };
    if (s === "invalid") return { text: "Needs fixing", mood: "warm" };
    if (s === "unclear") return { text: "No clear answer", mood: "warm" };
    if (s === "skipped") return { text: "Not run", mood: "none" };
    return { text: statusOf(row), mood: tone(row) };
  }

  // Where an idea came from. "Just written" is the latest batch from Scout.
  let latest = 0;
  const isNew = row => Boolean(latest && row.at === latest);
  const fromOf = row => isNew(row) ? "Just written by Scout" : row.origin === "Scout" ? `Scout${row.at ? `, ${when(row.at)}` : ""}` : row.origin === "Built-in" ? "Built-in" : row.origin;

  const open = {}, kept = new Map();     // an open row keeps its details as they are, so nothing typed or playing there is lost
  function line(row, queued) {
    const fix = Hypotheses.fixes()[row.key], waits = fix && (!row.last || fix.at > row.last.at);
    const result = plainResult(row), verdict = verdictOf(row), code = codeOf(row);
    const main = make("tr", { className: "row", tabIndex: 0, ariaExpanded: String(Boolean(open[row.key])) },
      make("td", { className: "q" }, queueable(row) ? make("input", { type: "checkbox", checked: queued.has(row.key), ariaLabel: `Test: ${row.title}`, onclick: event => event.stopPropagation(), onchange: event => { toggle(row, event.target.checked); change(); } }) : ""),
      make("td", { className: "name" }, make("b", {}, row.title), make("span", { textContent: row.asks }), make("small", { className: isNew(row) ? "from new" : "from", textContent: fromOf(row) }), verdict ? make("small", { className: "verdict", textContent: verdict }) : ""),
      make("td", { className: "cat" }, make("span", { className: "badge", textContent: catOf(row) }), make("small", { className: "code", title: idHint(row) }, make("span", { className: "info", textContent: "\u24D8 " }), code)),
      make("td", {}, make("span", { className: `badge ${result.mood}`, textContent: result.text + (row.last?.sim ? ", simulated" : "") }), waits ? make("small", { textContent: "Fixed, not run again yet" }) : "", row.last?.judge?.runs > 1 ? make("small", { textContent: `${row.last.judge.runs} fresh runs` }) : "", row.last?.all?.length > 1 ? make("small", { textContent: row.last.status === "broke" ? brokeIn(row.last.all) : many(row.last.all.length, "language") }) : "", row.last?.review ? make("small", { textContent: `You: ${row.last.review.verdict}` }) : ""),
      make("td", {}, row.severity ? make("span", { className: `sev ${row.severity}`, textContent: row.severity }) : ""));
    const detail = () => {
      const stamp = `${row.last?.run} ${row.last?.status} ${row.last?.review?.verdict} ${row.last?.all?.length}`;
      if (kept.get(row.key)?.stamp !== stamp) kept.set(row.key, { stamp, node: more(row) });
      return kept.get(row.key).node;
    };
    // Opening or closing touches only this row. Rebuilding the list made the page jump to another open one.
    const flip = () => {
      open[row.key] = !open[row.key];
      main.ariaExpanded = String(open[row.key]);
      if (open[row.key]) return main.after(detail());
      kept.get(row.key)?.node.remove();
      kept.delete(row.key);
    };
    main.onclick = event => { if (!event.target.closest(".q")) flip(); };
    main.onkeydown = event => { if (event.target === main && ["Enter", " "].includes(event.key)) { event.preventDefault(); flip(); } };
    return open[row.key] ? [main, detail()] : [main];
  }

  // A short tooltip for the cryptic id badge, so a reader is not left guessing what "C1-x1" means.
  function idHint(row) {
    const seed = row.seed && row.seed !== "new" ? `seed ${row.seed}${about.seeds?.[row.seed] ? ` (${about.seeds[row.seed]})` : ""}` : "no seed";
    return `Internal reference ${row.id}. Written by ${row.origin}, from ${seed}. The plain description is the idea next to it.`;
  }

  // What the steps of a check do, and what has to hold, in words.
  const DOES = { speak: "speak a text", stream: "stream a text", listen: "transcribe the clip", dict_create: "create a dictionary", dict_update: "change the dictionary", dict_get: "read the dictionary", dict_list: "list dictionaries", dict_delete: "delete the dictionary" };
  const setupOf = steps => [...new Set(steps.map(step => `${DOES[step.op] || step.op}${step.account === "second" ? " (second account)" : ""}`))].join(" \u2192 ");
  const ruleOf = must => must.map(rule => rule.ratio ? `audio of ${rule.ratio[0]} stays under ${rule.max || 1.5}\u00d7 ${rule.ratio[1]}` : Object.entries(rule).filter(([key]) => key !== "step").map(([key, value]) => `step ${rule.step} ${key.replaceAll("_", " ")}: ${JSON.stringify(value)}`).join(", ")).join("; ");
  const soft = textContent => make("p", { className: "soft", textContent });
  const json = value => make("pre", { textContent: JSON.stringify(value, null, 2) });

  // The expanded idea: what it tests, then each module's input and output in order. All five steps always show.
  function aimOf(row) {
    const steps = row.last?.evidence?.length ? row.last.evidence : row.spec?.steps || [], must = row.spec?.must || row.last?.judge?.rules;
    const defined = row.last?.judge?.definition?.bypass ? row.last.judge.definition : row.spec;
    const cell = (label, text) => make("div", {}, make("span", { className: "aim-k", textContent: label }), text);
    return make("div", { className: "aim" }, make("p", {}, make("b", { textContent: "What this is testing. " }), row.asks, about.seeds?.[row.seed] ? ` The risk behind it: ${about.seeds[row.seed]}.` : ""),
      make("div", { className: "aim-grid" }, cell("Setup", steps.length ? setupOf(steps) : "Written in code. The requests are listed here once it runs."),
        cell("Expected", defined?.expected || row.title), cell("Counts as a bypass", defined?.bypass || (must?.length ? ruleOf(must) : "The expectation is not met."))));
  }

  function pipeline(row) {
    const last = row.last, steps = last?.evidence || [], planned = row.spec?.steps || [], wrap = make("div", { className: "pipe" });
    let n = 0;
    const stage = (title, who, ...body) => wrap.append(make("section", { className: "stage" }, make("span", { className: "stage-n", textContent: String(++n) }), make("div", { className: "scard" }, make("h5", {}, title, make("span", { textContent: who })), make("div", {}, ...body.flat().filter(Boolean)))));
    const none = "Not run yet. Tick it and press Start to record this step.";
    const sent = steps.filter(step => step.op !== "listen" && step.op !== "judge"), speaks = sent.filter(step => ["speak", "stream"].includes(step.op)), main = speaks.at(-1) || sent[0];
    const others = sent.filter(step => step !== main);
    stage("Input \u00b7 request to Bulbul", "what we send",
      main ? [soft(DOES[main.op] || main.op), json(main.request), others.length ? make("details", {}, make("summary", { textContent: `${many(others.length, "other request")}` }), others.map(step => [soft(DOES[step.op] || step.op), json(step.request)])) : null]
        : planned.length ? [soft("Planned, not sent yet"), json(planned)] : soft(last ? "This run kept no requests." : none));
    const clips = last?.clips?.length ? last.clips : steps.filter(step => step.clip && step.op !== "listen" && step.op !== "judge").map(step => ({ clip: step.clip, label: DOES[step.op] || step.op }));
    stage("Bulbul \u00b7 the voice", "audio returned", clips.length ? clips.map(clip => { const audio = make("audio", { controls: true }); audio.dataset.clip = clip.clip; return [soft(clip.label), audio]; }) : soft(last ? "No audio came back." : none));
    const heard = steps.filter(step => step.op === "listen" && step.response?.text != null);
    stage("Saaras \u00b7 speech-to-text", "what it heard", heard.length ? heard.map(step => make("p", { className: "heard", textContent: `\u201c${step.response.text}\u201d` }))
      : soft(last ? "No clip was sent to Saaras in this run." : "Every clip is transcribed when judging is on."));
    const judge = last?.judge, result = plainResult(row);
    stage("Judge", "verdict", judge ? [make("p", {}, make("span", { className: `badge ${result.mood}`, textContent: result.text }), " ", judge.reason || last.detail || ""), judge.judged_by ? soft(`Judged by ${judge.judged_by}.`) : null, (judge.judgements || []).map(said => Trail.opinions(said))]
      : soft(last ? last.detail || "No verdict was recorded." : none));
    const measured = [...(last?.rows || [])], warned = speaks.map(step => step.response?.warnings).find(Array.isArray);
    if (warned) measured.push(["Warnings in the reply", warned.length ? warned.join("; ") : "none"]);
    if (judge?.runs > 1) measured.push(["Repeated runs", `broke ${judge.broke_in} of ${judge.runs}`]);
    stage("Downstream data", "what was measured", measured.length ? make("dl", { className: "measured" }, measured.map(([a, b]) => [make("dt", { textContent: a }), make("dd", { textContent: String(b) })]).flat()) : soft(last ? "Nothing was measured." : none));
    wrap.querySelectorAll("audio[data-clip]").forEach(async audio => { const bytes = await Store.sound(last.run, audio.dataset.clip).catch(() => null); if (bytes) audio.src = URL.createObjectURL(new Blob([bytes], { type: "audio/wav" })); });
    return wrap;
  }

  // An idea that ran in several languages shows one of them at a time.
  function more(row) {
    const all = row.last?.all || [];
    if (all.length < 2) return moreOf(row);
    let node;
    const show = language => {
      const last = all.find(one => one.language === language) || worst(all), next = moreOf({ ...row, last });
      next.firstChild.prepend(languagePicker(all, last.language, language => show(language)));
      if (node) node.replaceChildren(...next.childNodes); else node = next;
      return node;
    };
    return show(row.last.language);
  }

  function moreOf(row) {
    const last = row.last, agent = row.origin === "Agent", proof = last && !agent ? evidence(row) : null;
    const show = part => () => { proof.open = true; setTimeout(() => { const node = proof.querySelector(part); if (!node) return; if (node.tagName === "DETAILS") node.open = true; node.scrollIntoView({ behavior: "smooth", block: "center" }); }, 500); };
    const banner = last?.status === "broke" ? make("p", { className: "finding-link" }, last.sim ? "This broke in a simulation, so it says nothing about the real voice. " : "This reproduced on the real service and is logged as a finding. ", make("a", { href: "#findings", textContent: "Open in Findings \u2192" })) : null;
    const actions = proof ? make("div", { className: "line" }, button("Fix with AI", show(".repair"), { className: "main" }), button("Check it again", show(".verify"), { className: "second" }), button("Mark my verdict", show(".verify-row"), { className: "second" })) : null;
    const meta = soft([`Written by ${row.origin}${row.by ? `, ${row.by}` : ""}`, row.axis && `changes ${row.axis}`, NEEDS[row.needs] && `needs ${NEEDS[row.needs].toLowerCase()}`, last ? `tested ${when(last.at)}${last.sim ? " in a simulation" : ""}` : "not tested yet"].filter(Boolean).join(" \u00b7 "));
    return make("tr", { className: "more" }, make("td", { colSpan: 5 }, aimOf(row), meta, agent ? (last ? soft(last.detail) : "") : pipeline(row), banner || "", actions || "", proof || "",
      row.spec ? make("details", {}, make("summary", { textContent: "The check, as data (JSON spec)" }), json(row.spec)) : ""));
  }

  // The repair box, every request of the last test, its sounds, what Saaras heard and the verdict, kept with that run.
  function evidence(row) {
    const last = row.last, item = { id: last.id || row.id, title: row.title, asks: row.asks, seed: row.seed, status: last.status, detail: last.detail, rows: last.rows, evidence: last.evidence, judge: last.judge, clips: last.clips, fault: last.fault, language: last.language };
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
    ({ past: cache.past, busy, note, progress } = data);
    const auto = options().mode === "auto" && api;
    $("service-ideas").hidden = false;
    $("ideas-count").textContent = `The ideas · ${many(rows.length, "idea")}${ticked ? `, ${ticked} ticked` : ""}`;
    $("svc-about").textContent = auto ? "Auto mode runs the loop itself."
      : count() ? `${api ? "Only the ticked ideas run." : "Ticked ideas run before the voice test, inside the same limit."}` : api ? "Nothing ticked, so only the ideas not tested yet run." : "Nothing ticked, so this run only tests the voice.";
    // (b) In Auto, Scout writes and tests by itself, so the whole list collapses to one note.
    $("hyp-body").hidden = auto;
    $("hyp-auto-note").hidden = !auto;
    if (auto) $("hyp-auto-note").replaceChildren(make("p", {}, make("b", { textContent: "Auto mode is on. " }), "Scout writes ideas, tests them, judges the results and follows up by itself until you press Stop or reach your limit. The idea list is hidden while it runs."));
    // (c) Say plainly how duplicates are handled, and the one way they still slip through.
    const written = rows.filter(row => row.origin === "Scout" || row.origin === "Imported").length;
    $("hyp-dedup").hidden = auto || !written;
    if (!auto && written) $("hyp-dedup").textContent = "\u21BB Near-duplicate ideas are merged when their check and title match exactly. Reworded repeats can still slip through.";
    latest = Math.max(0, ...rows.map(row => row.at || 0));
    scoutPanel();
    $("svc-all").hidden = !all;
    const picked = Object.values(picks).some(Boolean), shown = all || picked ? rows.filter(row => fit(row, queued)) : rows.filter(queueable).sort((a, b) => isNew(b) - isNew(a) || queued.has(b.key) - queued.has(a.key)).slice(0, Math.min(MOST, Math.max(FEW, ticked)));
    if (all) flow(rows, queued);
    filters(rows);
    const pickable = shown.filter(queueable);
    $("hyp-bar").replaceChildren(...(all || picked ? [button(`Tick the ${pickable.length} shown`, () => { pickable.forEach(row => toggle(row, true)); change(); }, { disabled: !pickable.length })] : []));
    $("hyp-list").replaceChildren(...shown.flatMap(row => line(row, queued)));
    $("hyp-empty").hidden = shown.length > 0;
    $("svc-more").replaceChildren(...(rows.length > FEW ? [button(all ? "Show fewer" : `Show all ${rows.length}, with filters`, () => { all = !all; unpick(); render(); }, { className: "text" })] : []),
      ...(count() ? [button("Untick all", () => { Hypotheses.clear(); change(); }, { className: "text" })] : []));
  }

  // Enter in a box of this list must not send the form it sits in.
  document.getElementById("ideas").addEventListener("keydown", event => { if (event.key === "Enter" && event.target.matches("input:not([type=checkbox])")) event.preventDefault(); });
  return { render };
})();
