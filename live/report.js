// The report for Sarvam, from every stored run or from one. Read it here, save it as a PDF, or copy it as text.
//
// SECTIONS makes the content once, as simple blocks, and the page and the text copy are drawn from the same blocks. To add a section, add an entry.
// Blocks: {p}, {points: [..]}, {table: [head, rows]} and {fault, number}.
const Dossier = (() => {
  const MOST = 25, picks = { voice: "", run: "" };
  const { voiceOf, goalOf } = Analytics, unique = list => [...new Set(list.filter(Boolean))], sentence = text => /[.!?…]$/.test(text) ? text : `${text}.`;
  const add = pairs => pairs.reduce(([bad, of], [b, o]) => [bad + b, of + o], [0, 0]);

  // Not faults: things that work as designed, where another design would help the people who use the voice.
  const WISHES = { tone: "An option to treat the text as plain words. Without it, a customer whose name or message holds a tag can change how the voice sounds.", warning: "A warning when a dictionary changes the words. The message sounds different from what was sent, and the reply does not say so.", error: "An error status when a delete does nothing. The reply says 200, and only its body says that nothing was deleted." };
  const wish = one => one.state === "mistake" ? "" : /^customer text/.test(one.check) ? "tone" : one.asks;

  function gather(data) {
    const real = data.rows.filter(row => row.live), pool = real.length ? real : data.rows, voices = unique(pool.map(voiceOf)), tally = name => pool.filter(row => voiceOf(row) === name).length;
    if (!voices.includes(picks.voice)) picks.voice = [...voices].sort((a, b) => tally(b) - tally(a))[0] || "";
    const mine = pool.filter(row => voiceOf(row) === picks.voice);
    if (!mine.some(row => row.id === picks.run)) picks.run = "";
    const rows = mine.filter(row => !picks.run || row.id === picks.run), every = Digest.faults(rows, data.notes), asked = every.filter(wish), faults = every.filter(one => !asked.includes(one)), wrongs = Digest.mistakes(rows);
    const results = picks.run ? [] : (data.results || []).filter(one => !one.voice || voiceOf({ live: true, voice: one.voice }) === picks.voice);
    return { data, voices, mine, rows, faults, asked, results, sureResults: results.filter(one => one.state !== "lead"), sure: faults.filter(one => ["real", "proven", "strong"].includes(one.state)), leads: faults.filter(one => ["lead", "once"].includes(one.state)), ours: faults.filter(one => one.state === "mistake"),
      wrongs, map: Digest.map(rows), checks: Digest.sum(rows, "checks"), proofs: rows.flatMap(row => row.proofs).filter(one => one.of), comments: picks.run ? rows[0]?.notes : data.comments?.text || "", languages: unique(rows.flatMap(row => row.languages)).sort() };
  }

  const SECTIONS = [
    ["In short", ({ rows, sure, sureResults, leads, languages, proofs, checks, faults }) => {
      const [bad, of] = add(rows.flatMap(row => row.cells.map(cell => [cell[4], cell[5]]))), [right, sealed] = add(proofs.map(one => [one.right, one.of])), checked = faults.filter(one => one.state === "real").length;
      return [
        { p: `We ran ${many(rows.length, "test run")} with ${many(Digest.total(rows, row => row.clips), "clip")} in ${many(languages.length, "language")}: ${languages.join(", ")}.` },
        sure.length + sureResults.length > 0 && { points: [...sureResults.map(one => `${sentence(one.title)} ${one.bad} of ${one.of} ${one.unit}. ${Faults.STATES[one.state][0]}`), ...sure].slice(0, 6).map(one => typeof one === "string" ? one : `${sentence(`${Faults.title(one)}${one.kind === "voice" && one.where.length ? ` (${Faults.where(one).join(", ").toLowerCase()})` : ""}`)} ${Faults.often(one)}. ${Faults.STATES[one.state][0]}`) },
        !sure.length && !sureResults.length && { p: "No fault has passed our checks yet." },
        { p: [`${many(sure.length + sureResults.length, "fault")} below, and ${many(leads.length, "lead")} that need more takes.`, of && `${bad} of ${of} first tries went wrong. The tests are hard on purpose, so this is not how often an ordinary message fails.`, sealed && `${right} of ${sealed} sealed predictions came true.`, checks.held && `${checks.held} checks of the service held.`, checked ? `One of us has checked ${checked} of the faults.` : "No person has confirmed these yet."].filter(Boolean).join(" ") },
      ];
    }],
    ["Our comments", ({ comments }) => comments && [{ p: comments }]],
    ["What we found", ({ sure, sureResults }) => sure.length + sureResults.length > 0 && [...sureResults.map((one, n) => ({ result: one, number: n + 1 })), ...sure.slice(0, MOST).map((one, n) => ({ fault: one, number: sureResults.length + n + 1 })), sure.length > MOST && { p: `And ${sure.length - MOST} more. The Analytics page lists all of them.` }]],
    ["Leads, not proven", ({ leads, results }) => leads.length + results.filter(one => one.state === "lead").length > 0 && [{ p: "These came up, but not often enough to be sure." }, { table: [["What", "When", "How often", "Languages"], [...results.filter(one => one.state === "lead").map(one => [one.title, "", `${one.bad} of ${one.of} ${one.unit}`, one.languages.join(", ")]), ...leads.slice(0, MOST).map(one => [Faults.title(one), Faults.where(one).join(", ") || "Sarvam's service", Faults.often(one), one.languages.join(", ")])]] }]],
    ["Requests", ({ asked, wrongs }) => { const all = unique([...asked.map(wish), ...wrongs.map(one => one.asks)]); return all.length > 0 && [{ p: "These work as designed. We ask for a change because of what we saw." }, { points: Object.keys(WISHES).filter(name => all.includes(name)).map(name => { const seen = asked.filter(one => wish(one) === name)[0]; return `${WISHES[name]}${seen ? ` Seen in ${Faults.often(seen).replace(/ did not hold.*/, "")}.` : ""}`; }) }]; }],
    ["Works as documented", ({ checks }) => checks.documented > 0 && [{ p: `Tags the voice does not know are read out as words. ${many(checks.documented, "check")} showed it, and the guide says so.` }]],
    ["What held up", ({ map, checks, rows }) => {
      const names = { names: Object.assign({}, ...rows.map(row => row.names)) }, good = map.lines.filter(line => !line.bad && line.of >= 8);
      return (good.length > 0 || checks.held > 0) && [{ points: [...good.map(line => `${Faults.nameOf(names, line.kind)}: right in all ${line.of} first tries (${Object.keys(line.cells).join(", ")}). The true error rate is probably below ${percent(Digest.range(0, line.of)[1])}.`), checks.held > 0 && `${checks.held} of ${checks.held + (checks.broke || 0)} checks of the service held, such as limits, refusals and dictionaries.`].filter(Boolean) }];
    }],
    ["Everything we tried", ({ map, rows }) => {
      const names = { names: Object.assign({}, ...rows.map(row => row.names)) };
      return map.lines.length > 0 && [{ p: "Wrong of all first tries. A dash means not tested." }, { table: [["Test", ...map.languages], map.lines.map(line => [Faults.nameOf(names, line.kind), ...map.languages.map(name => line.cells[name] ? `${line.cells[name][0]} of ${line.cells[name][1]}` : "–")])] }];
    }],
    ["Did the feelings come through?", ({ rows }) => {
      const felt = {};
      for (const row of rows) for (const [asked, cell] of Object.entries(row.felt || {})) cell.forEach((value, n) => { (felt[asked] ||= [0, 0, 0])[n] += value; });
      return Object.keys(felt).length > 0 && [{ p: "Each take was compared with the same voice saying the same sentence plainly. This shows if the sound moved the usual way. It cannot tell anger from excitement." }, { table: [["Asked for", "Yes", "No", "Not sure"], Object.entries(felt).map(([asked, cells]) => [asked, ...cells])] }];
    }],
    ["The other models we used", ({ rows }) => {
      const wait = id => { const value = Digest.middle(rows.filter(row => row.live).flatMap(row => row.waits?.[id] || [])); return value == null ? "" : ` Half of the answers came within ${value.toFixed(1)} s.`; }, [prism, details] = add(rows.map(row => row.settled || [0, 0])), [same, votes] = add(rows.map(row => row.votes || [0, 0])), unsure = Digest.total(rows, row => row.takes?.unsure);
      const points = [wait("voice") && `The voice.${wait("voice")}`, (wait("saaras") || details > 0) && `Saaras.${wait("saaras")}${details ? ` Code could settle ${details - prism} of ${details} details from its transcripts.` : ""}`, (wait("prism") || prism > 0) && `Prism.${wait("prism")}${prism ? ` It was asked about ${many(prism, "detail")} that code could not settle.` : ""}`, wait("105b") && `Sarvam 105B.${wait("105b")}`,
        unsure > 0 && `The machine could not decide about ${many(unsure, "clip")}. None is counted as wrong, so a person should listen.`, votes > 0 && `One of us played ${many(votes, "take")}, knowing what was asked, and agreed with the machine on ${same}.`].filter(Boolean);
      return points.length > 0 && [{ points }];
    }],
    ["False alarms we caught", ({ wrongs, ours }) => (wrongs.length > 0 || ours.length > 0) && [{ p: "These looked like faults and were not. Our own test or the speech recogniser was wrong, so please ignore them if you meet them in our data." }, { points: [...ours.map(one => `${sentence(Faults.title(one))} ${sentence(one.note.why || "The speech recogniser heard it wrong")}`), ...wrongs.map(one => `${sentence(one.what)} ${one.why}`)] }]],
    ["How we test", ({ proofs }) => {
      const both = proofs.filter(one => one.prism != null), [right, of] = add(both.map(one => [one.right, one.of])), prism = both.reduce((sum, one) => sum + one.prism, 0);
      return [{ points: ["Sarvam 105B writes the messages. The voice speaks them, Saaras writes down what it heard, and Prism and plain code compare the two.", "When something goes wrong twice, we look for the cause, write down which new messages will fail, and only then record them.", "The range beside each rate shows where the true rate probably lies, 95 times out of 100.", of > 0 && `On the same new messages, our rules were right ${right} times of ${of}, and Prism's guess ${prism}.`].filter(Boolean) }];
    }],
    ["What this does not show", ({ faults }) => [{ points: ["Speech recognition can mishear. Only people who speak the language can confirm a fault.", "Messages written by Sarvam 105B have not all been approved by a native speaker.", "Rare faults are easy to miss, and a rate from few takes is rough.", "The tests are not a random sample of real messages, so the rates say nothing about everyday use.", faults.some(one => one.note.state) ? "Where one of us checked a fault, it says so." : "Nobody on our team has confirmed these faults by ear yet."] }]],
  ];

  // Built once for each draw. A section with nothing to say is left out.
  const build = found => SECTIONS.map(([title, make_]) => [title, (make_(found) || []).filter(Boolean)]).filter(([, blocks]) => blocks.length);
  const heading = ({ rows, voices }) => rows[0]?.live ? `Product feedback: ${picks.voice}` : "Simulation, not a real voice";
  const about = ({ rows }) => { const days = rows.map(row => row.created).sort((a, b) => a - b), first = Faults.day(days[0]), last = Faults.day(days.at(-1)); return `Made with OffScript from ${picks.run ? `one run: ${goalOf(rows[0])}, ${rows[0].language}` : many(rows.length, "run")}, ${first === last ? last : `${first} to ${last}`} ${new Date(days.at(-1)).getFullYear()}.`; };

  const outside = one => [["How often", `${one.bad} of ${one.of} ${one.unit}. The true rate is probably ${Faults.range(one.bad, one.of)}`], ...one.facts, ["Languages", one.languages.join(", ")], ["Request IDs", one.ids.join(", ")]].filter(([, value]) => value);

  // On the page
  function draw(block) {
    if (block.p) return make("p", { className: "prose", textContent: block.p });
    if (block.points) return make("ul", { className: "points" }, block.points.map(text => make("li", { textContent: text })));
    if (block.table) return make("div", { className: "scroll" }, make("table", {}, make("thead", {}, make("tr", {}, block.table[0].map(text => make("th", { textContent: text })))), make("tbody", {}, block.table[1].map(cells => make("tr", {}, cells.map(text => make("td", { textContent: text })))))));
    if (block.result) { const one = block.result; return make("article", { className: "finding-card" }, make("h3", {}, `${block.number}. ${one.title} `, Faults.tag(one)), Faults.list(outside(one)), one.requests.length > 0 && make("details", {}, make("summary", { textContent: "The exact request, to repeat it" }), one.requests.map(request => make("pre", { textContent: JSON.stringify(request, null, 2), tabIndex: 0 }))), current.data.from !== "team" || Vault.canStore() ? button("Take this result out", () => Library.dropResult(one.title), { className: "text no-print" }) : ""); }
    const one = block.fault;
    return make("article", { className: "finding-card" }, make("h3", {}, `${block.number}. ${Faults.title(one)} `, Faults.tag(one)), Faults.list(Faults.facts(one)), ...Faults.example(one));
  }

  // As text
  const cell = text => String(text ?? "").replace(/\|/g, "/").replace(/\s+/g, " ");
  function lines(block) {
    if (block.p) return [block.p, ""];
    if (block.points) return [...block.points.map(text => `- ${text}`), ""];
    if (block.table) return [`| ${block.table[0].map(cell).join(" | ")} |`, `|${block.table[0].map(() => "---").join("|")}|`, ...block.table[1].map(row => `| ${row.map(cell).join(" | ")} |`), ""];
    if (block.result) { const one = block.result; return [`### ${block.number}. ${one.title}`, "", `- **How sure:** ${Faults.STATES[one.state][0]}. ${Faults.STATES[one.state][2]}`, ...outside(one).map(([label, value]) => `- **${label}:** ${value}`), "", ...one.requests.flatMap(request => ["```json", JSON.stringify(request, null, 2), "```", ""])]; }
    const one = block.fault, bad = one.sample?.bad, good = one.sample?.good;
    return [`### ${block.number}. ${Faults.title(one)}`, "", `- **How sure:** ${Faults.STATES[one.state][0]}. ${Faults.STATES[one.state][2]}`, ...Faults.facts(one).map(([label, value]) => `- **${label}${/\?$/.test(label) ? "" : ":"}** ${value}`), "",
      ...(bad ? [`Sent: ${bad.sent}`, "", `Heard: ${bad.heard || "no words"}`, "", ...(good ? [`${Faults.besideOf(good)}: ${good.sent}`, "", `Heard: ${good.heard || "no words"}`, ""] : []), ...(bad.request ? ["How to repeat it:", "", ...Faults.steps(one).map((text, n) => `${n + 1}. ${text}`), "", "```json", JSON.stringify(bad.request, null, 2), "```", ""] : [])] : []),
      ...(one.sample?.steps || []).filter(step => step.request).flatMap(step => [`${step.op}, answer ${step.status}:`, "", "```json", JSON.stringify(step.request, null, 2), "```", ""])];
  }
  const write = found => [`# ${heading(found)}`, "", about(found), "", ...build(found).flatMap(([title, blocks]) => [`## ${title}`, "", ...blocks.flatMap(lines)])].join("\n");

  let current = null;
  function show() {
    const data = Library.get();
    if (!data || $("view-report").hidden) return;
    const page = $("report-page");
    current = data.rows.length ? gather(data) : null;
    for (const id of ["copy-report", "save-report", "print-report", "data-report"]) $(id).disabled = !current;
    $("report-state").textContent = data.reading ? `Reading runs: ${data.reading[0]} of ${data.reading[1]}. The report fills in as they arrive.` : data.failed.length ? `${many(data.failed.length, "run")} could not be read, so this report is not complete.` : "";
    if (!current) { $("report-pick").replaceChildren(); $("report-comments").hidden = true; return page.replaceChildren(make("p", { className: "soft", textContent: data.trouble || (data.reading ? "Reading the stored runs…" : "Finish a run first. The report is written from its evidence. The team's real runs open with the link we sent you.") })); }
    const select = (label, name, options) => { const node = make("select", { onchange: event => { picks[name] = event.target.value; show(); } }, options.map(([value, text]) => make("option", { value, textContent: text }))); node.value = picks[name]; return make("label", {}, label, node); };
    $("report-pick").replaceChildren(...[current.voices.length > 1 && select("Voice", "voice", current.voices.map(name => [name, name])), select("From", "run", [["", `All ${many(current.mine.length, "run")}`], ...current.mine.map(row => [row.id, `${goalOf(row)}, ${row.language}, ${when(row.created)}`])])].filter(Boolean));
    $("report-pick").onsubmit = event => event.preventDefault();
    const mine = data.from === "team" && Vault.canStore() && !picks.run;
    $("report-comments").hidden = !mine;
    if (mine && document.activeElement !== $("report-notes")) $("report-notes").value = data.comments?.text || "";
    Faults.quiet();
    page.replaceChildren(make("h1", { textContent: heading(current) }), make("p", { className: "soft", textContent: about(current) }), ...build(current).map(([title, blocks]) => make("section", {}, make("h2", { textContent: title }), ...blocks.map(draw))));
  }
  let waiting = null;
  Library.watch(() => { clearTimeout(waiting); waiting = setTimeout(show, 150); });      // many runs can arrive at once

  const stamp = () => new Date().toISOString().slice(0, 10);
  $("copy-report").onclick = async event => { const node = event.currentTarget; try { await navigator.clipboard.writeText(write(current)); node.textContent = "Copied"; } catch { getSelection().selectAllChildren($("report-page")); node.textContent = "Selected. Press Ctrl+C"; } setTimeout(() => { node.textContent = "Copy as text"; }, 2500); };
  $("save-report").onclick = () => saveFile(write(current), `offscript-report-${stamp()}.md`, "text/markdown");
  $("data-report").onclick = () => saveFile(JSON.stringify({ offscript: "report data", version: 1, made: Date.now(), runs: current.rows, review: current.data.notes }, null, 1), `offscript-report-data-${stamp()}.json`);
  // On paper nothing can be opened, so every request is open while it prints
  $("print-report").onclick = () => { const shut = [...$("report-page").querySelectorAll("details:not([open])")]; for (const node of shut) node.open = true; print(); for (const node of shut) node.open = false; };
  $("add-result").onclick = () => $("result-file").click();
  $("result-file").onchange = async event => {
    const [file] = event.target.files || [], said = $("report-state");
    event.target.value = "";
    if (!file) return;
    let one = null;
    try { one = Digest.result(JSON.parse(await file.text())); } catch { /* said below */ }
    if (!one) { said.textContent = "That file is not a result we can read. It needs a title, a state, and how many clips went wrong."; return; }
    try { await Library.addResult(one); } catch (error) { said.textContent = `Not saved. ${error.message}`; }
  };
  $("save-notes").onclick = async event => {
    const node = event.currentTarget, said = $("notes-state");
    node.disabled = true;
    said.textContent = "Saving…";
    try { await Library.comment($("report-notes").value, ""); said.textContent = "Saved. Everyone who opens the report sees it."; } catch (error) { said.textContent = `Not saved. ${error.message}`; }
    node.disabled = false;
  };

  async function open() {
    if (!Library.get()) $("report-page").replaceChildren(make("p", { className: "soft", textContent: "Loading…" }));
    await Library.load();
  }
  return { open, write: () => current && write(current) };
})();
