// The notebook: what the agent learned, where to look next, and whether any of it helps.
const Learn = (() => {
  const KEY = "offscript-notebook";
  let kept = null, shown = {}, seen = {}, proof;
  const read = () => { if (!kept) { try { kept = JSON.parse(localStorage.getItem(KEY)); } catch { kept = null; } kept ||= { version: 1, voices: {} }; } return kept; };
  const text = () => Object.keys(read().voices).length ? JSON.stringify(kept) : "{}";
  function save(notes) {
    kept = notes;
    try { localStorage.setItem(KEY, JSON.stringify(notes)); } catch { problem("run-problem", "The notebook could not be stored in this browser."); }
  }
  const count = (goal, voice) => (read().voices[voice]?.lessons || []).filter(note => note.goal === goal && note.state === "active").length;
  // How one kind of test went so far, in every language: [takes, takes that went wrong for a reason we cannot explain].
  const tally = (goal, voice, kind) => Object.entries(read().voices[voice]?.cells || {}).reduce((sum, [key, [takes, fresh]]) => { const [g, , row] = key.split("|"); return g === goal && row === kind ? [sum[0] + takes, sum[1] + fresh] : sum; }, [0, 0]);
  const voiceName = id => { const own = id.match(/^pretend voice (\d+), (\d+) hidden$/); return own ? `Pretend voice ${own[1]}, ${many(Number(own[2]), "hidden fault")}` : modelName(id); };
  const STATES = { active: ["In use", ""], guess: ["Needs a proof", " off"], retired: ["No longer true", " off"], merged: ["Part of a wider lesson", " off"] };
  const panel = (title, about, ...parts) => make("section", { className: "sheet" }, make("h2", { textContent: title }), about && make("p", { className: "soft", textContent: about }), ...parts);

  function show() {
    const voices = Object.entries(read().voices).filter(([, book]) => book.runs || book.lessons.length).sort((a, b) => b[1].runs - a[1].runs);
    problem("notes-problem");
    drawProof();
    $("notes-save").disabled = !voices.length;
    if (!voices.length) return $("notes-body").replaceChildren(make("div", { className: "sheet empty" }, make("h2", { textContent: "The notebook is empty" }), make("p", { textContent: "Run a test with the notebook on. Every cause the agent proves is kept here, and the next run starts from it." }), make("a", { className: "main", href: "#new", textContent: "Set up a test" })));
    const id = voices.some(([voice]) => voice === shown.voice) ? shown.voice : voices[0][0], book = read().voices[id];
    const select = make("select", { onchange: event => { shown.voice = event.target.value; show(); } }, voices.map(([voice]) => make("option", { value: voice, textContent: voiceName(voice), selected: voice === id })));
    const forget = button("Forget this voice", () => {
      if (forget.textContent !== "Forget for good?") { forget.textContent = "Forget for good?"; return; }
      delete kept.voices[id];
      save(kept);
      show();
    }, { className: "text" });
    const lessons = [...book.lessons].sort((a, b) => Object.keys(STATES).indexOf(a.state) - Object.keys(STATES).indexOf(b.state) || b.id - a.id), told = lessons.reduce((sum, note) => [sum[0] + note.right, sum[1] + note.right + note.wrong], [0, 0]);
    $("notes-body").replaceChildren(make("form", { className: "filters", onsubmit: event => event.preventDefault() }, make("label", {}, "Voice", select), forget),
      make("dl", { className: "gauges" }, facts([["Runs", String(book.runs)], ["Lessons in use", String(lessons.filter(note => note.state === "active").length)], ["Later predictions that came true", told[1] ? `${told[0]} of ${told[1]}` : "None yet"], ["Ideas waiting for a proof", String(lessons.filter(note => note.state === "guess").length)]])),
      make("section", { className: "sheet flush" }, make("h2", { textContent: "Lessons" }), lessons.length ? make("div", { className: "scroll" }, make("table", { className: "lessons" }, make("thead", {}, make("tr", {}, ["What happens", "When", "Came true again", "Status"].map(name => make("th", { textContent: name })))),
        make("tbody", {}, lessons.map(note => make("tr", {}, make("td", {}, make("b", { textContent: fault(note.check) }), note.shortest && make("small", { textContent: `Shortest text: ${note.shortest}` })), make("td", {}, cap((note.says || "Not put into words yet").replace("It happens with ", "")), make("small", { textContent: note.languages.map(code => about.languages[code] || code).join(", ") })),
          make("td", { className: "num", textContent: note.right + note.wrong ? `${note.right} of ${note.right + note.wrong}` : "Not tested yet" }), make("td", {}, make("span", { className: "tag" + STATES[note.state][1], textContent: note.state === "guess" && note.why === "team" ? "From your team, needs a proof" : STATES[note.state][0] }))))))) : make("p", { className: "empty", textContent: "No cause has been proven for this voice yet." })),
      map(id, book));
  }

  // Where to look next: every kind of test against every language, so the gaps are easy to see.
  function map(id, book) {
    const cells = {}, languages = new Set();
    for (const [key, [takes, fresh]] of Object.entries(book.cells)) {
      const [goal, language, row] = key.split("|");
      if (goal !== "limits") continue;
      languages.add(language);
      const cell = (cells[row] ||= {})[language] ||= [0, 0];
      cell[0] += takes;
      cell[1] += fresh;
    }
    if (!languages.size) return "";
    const wild = Object.entries(about.kinds).filter(([, row]) => row.goal === "limits"), last = [...languages], total = kind => last.reduce((sum, language) => { const [takes, fresh] = cells[kind]?.[language] || [0, 0]; return [sum[0] + takes, sum[1] + fresh]; }, [0, 0]);
    const next = wild.map(([kind]) => kind).sort((a, b) => { const [x, y] = [total(a), total(b)]; return y[1] / (y[0] || 1) - x[1] / (x[0] || 1) || x[0] - y[0]; }).slice(0, 3);
    return panel("Where to look next", "Takes that went wrong for a reason the notebook cannot explain yet.", make("div", { className: "scroll" }, make("table", { className: "heat" }, make("thead", {}, make("tr", {}, make("th"), last.map(code => make("th", { textContent: about.languages[code] || code })))),
      make("tbody", {}, wild.map(([kind, row]) => make("tr", {}, make("th", { textContent: row.title }), last.map(code => { const [takes, fresh] = cells[kind]?.[code] || [0, 0]; return make("td", { className: !takes ? "" : fresh ? "bad" : "ok", textContent: takes ? `${fresh} of ${takes}` : "Not tried" }); })))))),
      make("div", { className: "line" }, button("Test these next", () => { const own = id.match(/^pretend voice (\d+), (\d+)/); if (own) { setup().pretend.value = own[1]; setup().hidden.value = own[2]; } planned({ text: "", goal: "limits", languages: [], scene: "", kinds: next, styles: [], share: 80, by: "code" }); plan.note = "Picked from the notebook."; drawPlan(); location.hash = "new"; goTo("ideas"); }, { className: "second" }), make("span", { className: "soft", textContent: next.map(kind => about.kinds[kind].title).join(", ") })));
  }

  // The proof: the same number of clips, with and without the notebook

  const svg = (name, props, ...children) => { const node = document.createElementNS("http://www.w3.org/2000/svg", name); for (const [key, value] of Object.entries(props)) node.setAttribute(key, value); node.append(...children); return node; };
  function chart(curves, most, clips) {
    const W = 640, H = 250, L = 34, R = 128, T = 14, B = 34, x = v => L + v / clips * (W - L - R), y = v => H - B - v / most * (H - T - B);
    const words = (at, up, text, props = {}) => svg("text", { x: at, y: up, ...props }, text), parts = [];
    for (let n = 0; n <= most; n++) parts.push(svg("line", { x1: L, x2: W - R, y1: y(n), y2: y(n), class: "grid" }), words(L - 9, y(n) + 4, String(n), { "text-anchor": "end" }));
    for (let n = 0; n <= clips; n += clips / 4) parts.push(words(x(n), H - 12, String(n), { "text-anchor": "middle" }));
    for (const [side, name] of [["fresh", "Starts fresh"], ["learns", "With notebook"]]) {
      const line = curves[side], [, end] = line[line.length - 1];
      parts.push(svg("polyline", { points: line.map(([a, b]) => `${x(a)},${y(b)}`).join(" "), class: side }), svg("circle", { cx: x(clips), cy: y(end), r: 4, class: side }), words(x(clips) + 11, y(end) + 5, `${name} ${end.toFixed(1)}`, { class: "name" }));
    }
    return svg("svg", { viewBox: `0 0 ${W} ${H}`, class: "chart", role: "img", "aria-label": `Different faults found per voice after ${clips} clips: ${curves.fresh.at(-1)[1].toFixed(1)} starting fresh, ${curves.learns.at(-1)[1].toFixed(1)} with the notebook.` }, ...parts);
  }
  async function drawProof() {
    if (proof) return;
    proof = await fetch("live/learning.json").then(reply => reply.json()).catch(() => null);
    if (!proof) return $("proof-body").replaceChildren(make("p", { className: "soft", textContent: "The saved comparison could not be loaded." }));
    const { fresh, learns } = proof;
    $("proof-body").replaceChildren(make("p", { className: "big", textContent: `With the notebook it found ${learns.found} of ${proof.planted} planted faults. Starting fresh each time, it found ${fresh.found}.` }),
      make("p", { className: "soft", textContent: `${proof.pairs} pretend voices, each tested both ways: ${proof.runs} runs of up to ${proof.clips} clips. The notebook won ${proof.wins} of ${proof.pairs}. False alarms: ${learns.false} with it, ${fresh.false} without.` }),
      make("figure", {}, make("figcaption", { textContent: "Different faults found per voice, by clips used. Each voice has 4" }), chart(proof.curves, 4, proof.runs * proof.clips)),
      make("p", { className: "note", textContent: `This is a simulation, and says nothing yet about a real voice. These are four kinds of fault we planted and did not use while building the notebook. On the five kinds we did use, it helped less: ${proof.practice.learns.found} of ${proof.practice.planted} against ${proof.practice.fresh.found}, with ${proof.practice.wins} wins, ${proof.practice.losses} losses, ${proof.practice.ties} ties and ${many(proof.practice.learns.false, "false alarm")}.` }));
  }

  $("compare-go").onclick = () => {
    comparing = true;
    seen = { false: [], true: [] };
    setupReady();
    $("compare-out").replaceChildren(make("p", { textContent: "Testing a new pretend voice…" }));
    worker.postMessage({ type: "compare", seed: newSeed() });
  };
  const different = data => new Set(data.found.map(row => row.fault)).size;
  function drawSeen(end) {
    const row = (name, list) => make("tr", {}, make("th", { textContent: name }), [0, 1, 2, 3].map(n => make("td", { className: "num", textContent: list[n] ? String(different(list[n])) : "…" })));
    $("compare-out").replaceChildren(make("table", { className: "heat" }, make("thead", {}, make("tr", {}, ["Different faults found", "Run 1", "Run 2", "Run 3", "Run 4"].map(text => make("th", { textContent: text })))), make("tbody", {}, row("Starts fresh", seen.false), row("With notebook", seen.true))), ...(end ? [make("p", { className: "soft", textContent: `One voice is only an example, and the notebook can lose. We hid 4 faults: ${end.hidden.map(text => text[0].toLowerCase() + text.slice(1)).join("; ")}.` })] : []));
  }

  $("notes-save").onclick = () => saveFile(text(), "offscript-notebook.json");
  $("notes-open").onclick = () => $("notes-file").click();
  $("notes-file").onchange = async event => {
    const [file] = event.target.files;
    event.target.value = "";
    if (!file) return;
    if (!ready || state?.going) return problem("notes-problem", "Wait until the page is ready and no run is going on.");
    worker.postMessage({ type: "notebook", text: await file.text() });     // the engine checks the file, because it may come from anyone
  };
  // The team's lessons. Each stored run carries the notebook it ended with, so everyone starts from what all have learned.
  const lessons = voice => { const book = read().voices[voice]; const ears = Object.fromEntries(Object.entries(book?.cells || {}).filter(([key]) => key.startsWith("ears|"))); return book?.lessons.length || Object.keys(ears).length ? { version: 1, voices: { [voice]: { runs: book.runs, lessons: book.lessons, open: [], cells: ears } } } : null; };
  let known = "";
  async function team(rows) {
    if (!Vault.canStore() || !ready || state?.going) return;
    try { rows ||= await Vault.list(); } catch { return; }      // no library, so only this browser's own lessons
    const books = rows.map(row => row.book).filter(Boolean), stamp = JSON.stringify(books);
    if (!books.length || stamp === known || state?.going) return;
    known = stamp;
    worker.postMessage({ type: "merge", text: text(), voice: modelId() || "", others: JSON.stringify(books) });
  }
  function merged(data) {
    if (state?.going) { known = ""; return; }       // a run is writing its own notebook now, so try again later
    save(data.notes);
    $("notes-team").hidden = false;
    $("notes-team").textContent = data.new ? `${many(data.new, "lesson")} came from your team's runs. The next runs test ${data.new === 1 ? "it" : "them"} first.` : "You already know everything your team's runs have learned.";
    setupReady();
    if (location.hash === "#learning") show();
  }
  return { lessons, team, merged, show, text, save, count, tally, compared(data) { seen[data.learns].push(data); drawSeen(); }, finished: drawSeen, opened(data) { save(data.notes); show(); } };
})();
