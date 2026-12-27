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
  const panel = (title, about, ...parts) => make("section", { className: "sheet" }, make("h2", { textContent: title }), about && make("p", { className: "soft", textContent: about }), ...parts);
  const inWords = code => about.languages[code] || code, spoken = codes => codes.map(inWords).join(", ");
  const table = (className, head, rows) => make("div", { className: "scroll" }, make("table", { className }, make("thead", {}, make("tr", {}, head.map(text => make("th", { textContent: text })))), make("tbody", {}, rows)));
  const tag = (text, mood = "") => make("span", { className: "tag" + mood, textContent: text });
  // A count and what it could really be. Three out of three is weak proof, and the range says so.
  const counted = (right, all, none = "Not tested yet") => all ? [`${right} of ${all}`, make("small", { textContent: `Probably ${Combine.range(right, all)}` })] : none;
  const when = note => cap((note.says || "Not put into words yet").replace("It happens with ", ""));
  const twoLines = (first, second) => make("td", {}, make("b", { textContent: first }), second && make("small", { textContent: second }));
  // What a suspicion is about: the detail that was heard wrong, or the kind of test.
  const suspicion = row => row.check.startsWith("fact:") ? `Heard wrong: ${/amount/.test(row.check) && row.goal !== "details" ? `₹${Number(row.value).toLocaleString("en-IN")}` : row.value}` : fault(row.check);
  const place = row => [GOALS[row.goal], spokenAs(row.point), inWords(row.language)].filter(Boolean).join(", ");
  const ENDED = { missed: note => note.right ? "Stopped coming true in later runs" : "Did not come true when we tested it", people: () => "Careful listeners did not hear it", mistake: () => "The team found it was our own mistake", trial: () => "Runs with it did no better than runs without it", "": () => "Given up" };

  // A visitor without any notes sees what a filled notebook looks like. It is never saved and no run uses it.
  let example;
  async function showExample() {
    example ||= await fetch("live/example-notebook.json").then(reply => reply.json()).catch(() => null);
    const empty = make("div", { className: "sheet empty" }, make("h2", { textContent: "Your notebook is empty" }), make("p", { textContent: "Run a test with the notebook on. Every cause the agent proves is kept here, and the next run starts from it." }), make("a", { className: "main", href: "#new", textContent: "Set up a test" }));
    if (Object.keys(filled()).length) return;       // something arrived while this was loading
    $("notes-next").replaceChildren();
    if (!example) return $("notes-body").replaceChildren(empty);
    const [id, book] = Object.entries(example.voices)[0];
    $("notes-body").replaceChildren(empty, make("div", { className: "example-head", role: "note" }, tag("Example from a simulation", " off"), make("p", { textContent: "This is what a notebook looks like after a few runs. The voice is a pretend one with faults we planted, so nothing here is about a real voice." })), ...parts(book));
    $("notes-next").replaceChildren(map(id, book, true));
  }

  const filled = () => Object.fromEntries(Object.entries(read().voices).filter(([, book]) => book.runs || book.lessons.length || book.suspects?.length));
  function show() {
    problem("notes-problem");
    drawProof();
    const voices = Object.entries(filled()).sort((a, b) => b[1].runs - a[1].runs);
    $("notes-save").disabled = !voices.length;
    if (!voices.length) return showExample();
    const id = voices.some(([voice]) => voice === shown.voice) ? shown.voice : voices[0][0], book = read().voices[id];
    const select = make("select", { onchange: event => { shown.voice = event.target.value; show(); } }, voices.map(([voice]) => make("option", { value: voice, textContent: voiceName(voice), selected: voice === id })));
    const forget = button("Forget this voice", () => {
      if (forget.textContent !== "Forget for good?") { forget.textContent = "Forget for good?"; return; }
      delete kept.voices[id];
      save(kept);
      show();
    }, { className: "text" });
    $("notes-body").replaceChildren(make("form", { className: "filters", onsubmit: event => event.preventDefault() }, make("label", {}, "Voice", select), forget), ...parts(book));
    $("notes-next").replaceChildren(map(id, book));
  }

  // The page from top to bottom: what we believe, how good our predictions were, what we suspect, where we were wrong, and how well we hear.
  function parts(book) {
    const lessons = [...book.lessons].sort((a, b) => b.right - a.right || b.id - a.id), believed = lessons.filter(note => note.state === "active"), guesses = lessons.filter(note => note.state === "guess"), dropped = lessons.filter(note => note.state === "retired");
    const doubts = [...(book.suspects || [])].sort((a, b) => (b.state === "waiting") - (a.state === "waiting") || b.failed / b.takes - a.failed / a.takes || b.failed - a.failed), open = doubts.filter(row => ["waiting", "stuck"].includes(row.state)), wrong = doubts.filter(row => ["cleared", "listener"].includes(row.state));
    const first = row => row.state === "waiting" && open.filter(one => one.state === "waiting" && one.goal === row.goal && one.language === row.language).indexOf(row) < 3;      // as first_up() in notebook.py
    const [right, all] = lessons.reduce(([a, b], note) => [a + note.right, b + note.right + note.wrong], [0, 0]);
    return [
      make("section", { className: "sheet flush", id: "notes-believe" }, make("h2", { textContent: "What we believe" }), believed.length ? table("lessons", ["What happens", "When", "Came true again", "Sure?"], believed.map(note => make("tr", {}, twoLines(fault(note.check), note.shortest && `Shortest text: ${note.shortest}`), twoLines(when(note), spoken(note.languages)),
        make("td", { className: "num" }, counted(note.right, note.right + note.wrong)), make("td", {}, note.people === "heard" ? tag("Confirmed by people") : tag("Predicted new messages")))))
        : make("p", { className: "empty", textContent: "No cause has been proven for this voice yet." })),
      panel("Predictions, right and wrong", "Every lesson is a prediction. Each later run tests some of them again.", all ? [make("div", { className: "meter", title: `${right} of ${all}` }, make("span", { textContent: "Came true again" }), bar(right / all), make("span", { className: "num", textContent: `${right} of ${all}` })),
        make("p", { className: "soft", textContent: `${many(all - right, "prediction")} did not come true. From this many tests, the real share is probably ${Combine.range(right, all)}.` })] : make("p", { className: "empty", textContent: "No lesson has been tested again yet." })),
      make("section", { className: "sheet flush", id: "notes-suspect" }, make("h2", { textContent: "What we suspect" }), make("p", { className: "soft lead-in", textContent: "Heard at least twice, or waiting for a proof. Do not report these yet. The next run of the same test and language starts with them." }),
        open.length + guesses.length ? table("lessons", ["What we heard", "Where", "Went wrong", "Next"], [...open.map(row => make("tr", {}, twoLines(suspicion(row), row.english && `Message: ${row.english.replace(/\{n\}|\[(A|B|C|CODE|X)\]/g, "…")}`), make("td", { textContent: place(row) }), make("td", { className: "num" }, counted(row.failed, row.takes)), make("td", {}, first(row) ? tag("Goes first next time") : tag(row.state === "waiting" ? "Waiting" : "Came back, no cause found", " off")))),
          ...guesses.map(note => make("tr", {}, twoLines(fault(note.check)), twoLines(when(note), spoken(note.languages)), make("td", { className: "num", textContent: "Not tested yet" }), make("td", {}, tag(note.why === "team" ? "From your team, needs a proof" : "Needs a proof", " off"))))]) : make("p", { className: "empty", textContent: "Nothing is waiting." })),
      make("section", { className: "sheet flush", id: "notes-wrong" }, make("h2", { textContent: "Where we were wrong" }), dropped.length + wrong.length ? table("lessons", ["What we thought", "Where", "Count", "What it was"], [...dropped.map(note => make("tr", {}, twoLines(fault(note.check)), twoLines(when(note), spoken(note.languages)), make("td", { className: "num" }, counted(note.right, note.right + note.wrong, "–")), make("td", { textContent: (ENDED[note.ended || ""] || ENDED[""])(note) }))),
        ...wrong.map(row => make("tr", {}, twoLines(suspicion(row)), make("td", { textContent: place(row) }), make("td", { className: "num", textContent: `${row.failed} of ${row.takes}` }), make("td", { textContent: row.state === "listener" ? "The listener's mistake. The others heard it right" : "Did not come back when we said it again" })))]) : make("p", { className: "empty", textContent: "Nothing yet. Lessons that stop coming true and mistakes of our listeners are kept here." })),
      hearing(book)].filter(Boolean);
  }

  // The hearing test: an older voice said mistakes we planted. How many did our listeners notice?
  function hearing(book) {
    const rows = {};
    for (const [key, [of, bad]] of Object.entries(book.cells || {})) { const [area, language, kind] = key.split("|"); if (area === "ears") (rows[language] ||= {})[kind] = [of, bad]; }
    const kinds = Object.entries(about.planted || {});
    return Object.keys(rows).length > 0 && make("section", { className: "sheet flush", id: "notes-ears" }, make("h2", { textContent: "How well our listeners hear" }), make("p", { className: "soft lead-in", textContent: "An older voice said mistakes we planted, and the same messages without them. Where we miss many, a pass means less." }),
      table("lessons", ["Language", "Planted mistakes caught", "Missed", "Clean clips we accused"], Object.entries(rows).map(([language, row]) => {
        const mine = kinds.filter(([kind]) => row[kind]?.[0]), of = mine.reduce((sum, [kind]) => sum + row[kind][0], 0), missed = mine.reduce((sum, [kind]) => sum + row[kind][1], 0), clean = row.clean || [0, 0];
        return make("tr", {}, make("td", {}, make("b", { textContent: inWords(language) })), make("td", { className: "num" }, counted(of - missed, of)), make("td", { textContent: missed ? mine.filter(([kind]) => row[kind][1]).map(([kind, name]) => `${name} (${row[kind][1]} of ${row[kind][0]})`).join(", ") : "None" }), make("td", { className: "num", textContent: clean[0] ? `${clean[1]} of ${clean[0]}` : "–" }));
      })));
  }

  // Where to look next: every kind of test against every language, so the gaps are easy to see.
  const rowName = row => about.kinds[row]?.title || about.threats[row]?.title || (row === "word" ? "An ordinary word" : styleName(row));
  function map(id, book, example = false) {
    const goals = {}, languages = new Set();
    for (const [key, [takes, fresh]] of Object.entries(book.cells)) {
      const [goal, language, row] = key.split("|");
      if (!GOALS[goal]) continue;
      languages.add(language);
      const cell = ((goals[goal] ||= {})[row] ||= {})[language] ||= [0, 0];
      cell[0] += takes;
      cell[1] += fresh;
    }
    if (!languages.size) return "";
    // Tests with a list of kinds show the ones nobody tried as well. A whole test nobody tried is one row.
    for (const [kind, row] of Object.entries(about.kinds)) if (goals[row.goal]) goals[row.goal][kind] ||= {};
    const last = [...languages].sort(), sum = row => Object.values(row).reduce(([a, b], [takes, fresh]) => [a + takes, b + fresh], [0, 0]), all = Object.keys(GOALS).filter(goal => goal !== "api");
    const ranked = Object.entries(goals).flatMap(([goal, rows]) => Object.entries(rows).map(([row, cells]) => ({ goal, row, sum: sum(cells) }))).sort((a, b) => b.sum[1] / (b.sum[0] || 1) - a.sum[1] / (a.sum[0] || 1) || a.sum[0] - b.sum[0]);
    // One run is one test, so take the test with the most to explain, and in it the three best places.
    const goal = ranked[0]?.sum[1] ? ranked[0].goal : all.find(name => !goals[name]) || ranked[0].goal, next = ranked.filter(one => one.goal === goal && about.kinds[one.row]).slice(0, 3).map(one => one.row);
    const body = all.flatMap(name => goals[name] ? [make("tr", { className: "group" }, make("th", { colSpan: last.length + 1, textContent: GOALS[name] })), ...Object.entries(goals[name]).map(([row, cells]) => make("tr", {}, make("th", { textContent: rowName(row) }), last.map(code => { const [takes, fresh] = cells[code] || [0, 0]; return make("td", { className: !takes ? "" : fresh ? "bad" : "ok", textContent: takes ? `${fresh} of ${takes}` : "Not tried" }); })))]
      : [make("tr", { className: "group" }, make("th", { textContent: GOALS[name] }), last.map(() => make("td", { textContent: "Not tried" })))]);
    return panel("Where to look next", "Takes that went wrong for a reason the notebook cannot explain yet.", make("div", { className: "scroll" }, make("table", { className: "heat" }, make("thead", {}, make("tr", {}, make("th"), last.map(code => make("th", { textContent: inWords(code) })))), make("tbody", {}, body))),
      !example && make("div", { className: "line" }, button("Test these next", () => { const own = id.match(/^pretend voice (\d+), (\d+)/); if (own) { setup().pretend.value = own[1]; setup().hidden.value = own[2]; } planned({ text: "", goal, languages: [], scene: "", kinds: next, styles: [], share: 80, by: "code" }); plan.note = "Picked from the notebook."; drawPlan(); location.hash = "new"; goTo("ideas"); }, { className: "second" }), make("span", { className: "soft", textContent: [GOALS[goal], next.map(kind => about.kinds[kind].title).join(", ")].filter(Boolean).join(": ") })));
  }

  // People have the last word. Listeners who agree confirm a lesson or end it, and so does what the team decides in Analytics.
  const kind = check => check.startsWith("fact:") ? "fact" : check;
  const sameCause = (one, two) => JSON.stringify(Object.entries(one).sort()) === JSON.stringify(Object.entries(two).sort());
  // One change of the notebook at a time. Each starts from what the one before it wrote, or one of them would be lost.
  const jobs = [];
  let busy = false;
  function ask(job) { jobs.push(job); next(); }
  function next() {
    if (busy || !jobs.length || !ready || state?.going) return;
    busy = true;
    worker.postMessage({ ...jobs.shift(), text: text() });
  }
  function done() { busy = false; next(); }
  const judge = said => { if (Object.keys(said).length) ask({ type: "judge", said: JSON.stringify(said) }); };
  function people(meta, entry, verdict) {
    if (!meta?.book || !["heard", "not heard"].includes(verdict)) return;
    const note = (read().voices[meta.book]?.lessons || []).find(one => one.goal === meta.goal && kind(one.check) === kind(entry.check) && sameCause(one.when, entry.when));
    if (note) judge({ [meta.book]: { [note.id]: verdict } });
  }
  // `notes` is what the team decided about each fault: {"push:code": {state: "mistake"}}. The keys are those of Analytics.
  function decided(notes) {
    const all = {}, keys = note => note.when.push ? (note.when.push.length === 1 ? [`push:${note.when.push[0]}`] : []) : [`${note.when.text ? "text" : "say"}:${note.check}`];
    for (const [voice, book] of Object.entries(read().voices)) {
      if (/^pretend voice/.test(voice)) continue;       // the team only decides about real voices
      const said = {};
      for (const note of book.lessons) for (const key of keys(note)) {
        const what = notes?.[key]?.state;
        if (what === "mistake" && note.ended !== "mistake" && note.state !== "merged") said[note.id] = "mistake";
        if (what === "real" && note.people !== "heard" && ["active", "retired"].includes(note.state) && note.ended !== "missed" && note.ended !== "trial") said[note.id] = "real";
      }
      if (Object.keys(said).length) all[voice] = said;
    }
    judge(all);
  }
  if (typeof Library !== "undefined") Library.watch(data => { if (data?.from === "team") decided(data.notes); });
  function judged(data) {
    if (state?.going) return done();      // a run is writing its own notebook now. The team's decisions are read again later
    save(data.notes);
    done();
    setupReady();
    if (location.hash === "#learning") show();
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
  const lessons = voice => { const book = read().voices[voice]; const ears = Object.fromEntries(Object.entries(book?.cells || {}).filter(([key]) => key.startsWith("ears|"))); return book?.lessons.length || book?.suspects?.length || Object.keys(ears).length ? { version: 1, voices: { [voice]: { runs: book.runs, lessons: book.lessons, open: [], cells: ears, suspects: book.suspects || [] } } } : null; };
  let known = "";
  async function team(rows) {
    if (!Vault.canStore() || !ready || state?.going) return;
    try { rows ||= await Vault.list(); } catch { return; }      // no library, so only this browser's own lessons
    Vault.page?.("runs/_analytics/review.json").then(data => decided(data?.faults)).catch(() => {});      // what the team decided about each fault, if this page can read it
    const books = rows.map(row => row.book).filter(Boolean), stamp = JSON.stringify(books);
    if (!books.length || stamp === known || state?.going) return;
    known = stamp;
    ask({ type: "merge", voice: modelId() || "", others: JSON.stringify(books) });
  }
  function merged(data) {
    if (state?.going) { known = ""; return done(); }       // a run is writing its own notebook now, so try again later
    save(data.notes);
    done();
    $("notes-team").hidden = false;
    $("notes-team").textContent = data.new ? `${many(data.new, "lesson")} came from your team's runs. The next runs test ${data.new === 1 ? "it" : "them"} first.` : "You already know everything your team's runs have learned.";
    setupReady();
    if (location.hash === "#learning") show();
  }
  return { lessons, team, merged, people, decided, judged, failed: done, show, text, save, count, tally, compared(data) { seen[data.learns].push(data); drawSeen(); }, finished: drawSeen, opened(data) { save(data.notes); show(); } };
})();
