// Starting a run, watching it, and keeping it. Shared helpers for the other pages live here too.
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
const $ = id => document.getElementById(id);
const base = new URL(".", location.href).href;
let worker, ready = false, state = null, about = { threats: {}, kinds: {} };

function make(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children.flat(3).filter(child => child !== "" && child != null && child !== false));
  return node;
}
const many = (count, word) => `${count} ${word}${count === 1 ? "" : "s"}`;
const rupees = amount => "₹" + (amount && amount < 0.01 ? "0.01" : Number(amount || 0).toFixed(2));
const percent = value => `${Math.round(value * 100)}%`;
const saveFile = (text, name, type = "application/json") => make("a", { href: URL.createObjectURL(new Blob([text], { type })), download: name }).click();
const when = time => new Date(time).toLocaleString([], { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
function problem(where, text) { $(where).textContent = text || ""; $(where).hidden = !text; }
const button = (text, onclick, props = {}) => make("button", { type: "button", textContent: text, onclick, ...props });

const NUMBERS = { exact: "detailed amount", round: "amount ending in 00", small: "amount under 100" };
const GOALS = { limits: "Wild limits", customer: "Security", mistakes: "Everyday messages", api: "API checks" };
const cap = text => text[0].toUpperCase() + text.slice(1);
const styleName = style => style === "plain" ? "Plain" : cap(style);
const spokenAs = p => p.text ? (about.threats[p.text]?.typed || "Ordinary name") : p.push ? (about.kinds[p.push]?.title || p.push) : NUMBERS[p.number] ? cap(NUMBERS[p.number]) : "";
const alsoAs = p => p.text ? `${p.app === "plain" ? "plain message" : `app asks for ${p.app}`}, ${p.speaker} speaker` : `${styleName(p.push === "switch" ? "two feelings" : p.style)}, ${p.speaker} speaker${p.length ? `, ${p.length} message` : ""}`;
const FAULTS = [[/^customer text changed the tone$/, "Customer text takes over the tone"], [/^customer text switched off/, "Customer text switches off the feeling"], [/^tone is unclear$/, "The tone is unclear"], [/^fact:code/, "Says the wrong code"], [/^fact:not/, "Loses the “not”"], [/^fact:/, "Says a different amount"],
  [/^loop$/, "Repeats itself over and over"], [/^cut ending$/, "Gets cut off at the end"], [/^lost words$/, "Loses words"], [/^changed words$/, "Changes words"], [/^added words$|^extra words$/, "Adds words"], [/^different meaning$/, "Changes the meaning"], [/^direction read aloud$/, "Reads a direction aloud"], [/^no speech$/, "Says nothing"],
  [/^audio out of proportion$/, "Audio far longer than the text"], [/^limit not enforced$/, "Text over the length limit is accepted"]];
const fault = check => FAULTS.find(([shape]) => shape.test(check))?.[1] || cap(check);

// Models anyone can use. Any other name stays off the screen, so a screenshot cannot give it away.
const RELEASED = { "bulbul:v4-flash": "Bulbul v4 Flash", "bulbul:v3": "Bulbul v3", "practice-new": "Pretend voice" };
const modelName = id => RELEASED[id] || "Early access voice";

// Pages

const VIEWS = ["new", "run", "test", "hypotheses", "settings", "findings", "runs", "analytics", "report"];
function show() {
  const [name, ...rest] = (location.hash.slice(1) || "new").split("/");
  const view = VIEWS.includes(name) && (state || !["run", "test"].includes(name)) ? name : "new";
  for (const id of VIEWS) $("view-" + id).hidden = id !== view;
  document.querySelectorAll(".side a").forEach(link => link.getAttribute("href") === "#" + (view === "test" ? "run" : view) ? link.setAttribute("aria-current", "page") : link.removeAttribute("aria-current"));
  if (view !== "test") Steps.stop();
  if (view === "test") Steps.open(...rest);
  if (view === "new") { Insight.home(); Hypotheses.refresh(); }
  if (view === "hypotheses") Hypotheses.show();
  if (view === "settings") Config.show();
  if (view === "findings") Insight.findings();
  if (view === "runs") Insight.runs();
  if (view === "analytics") Insight.analytics();
  if (view === "report") Insight.report();
  if (view !== "test") scrollTo(0, 0);
}
addEventListener("hashchange", show);

// Setup

function chips(where, name, options, chosen) {
  $(where).replaceChildren(...Object.entries(options).map(([value, text]) => make("label", {}, make("input", { type: "radio", name, value, checked: value === chosen }), text)));
}
const setup = () => $("start").elements;
const newSeed = () => 1 + Math.floor(Math.random() * 999998);

function describeVoice() {
  const text = setup().voice.value, id = text.match(/^\s*model\s*=\s*"([^"]+)"/m)?.[1];
  const feelings = (text.match(/^\[voices\.new\.feelings\]\s*\n((?:\s*\w+\s*=.*\n?)+)/m)?.[1].match(/^\s*\w+(?=\s*=)/gm) || []).map(name => name.trim());
  $("voice-summary").textContent = `Voice being tested: ${id ? modelName(id) : "none yet"}. ${feelings.length ? "Feelings: " + feelings.join(", ") : "It takes no feelings, so the agent varies speed and pitch, and the security tests cannot run"}. Open to change it`;
}
// On your own computer only: private settings made by "node build.mjs --local".
async function ownVoice() {
  if (!Config.hasVoice() && ["localhost", "127.0.0.1"].includes(location.hostname)) {
    const reply = await fetch("voices.local.toml", { cache: "no-cache" }).catch(() => null);
    if (reply?.ok) setup().voice.value = await reply.text();
  }
  describeVoice();
}

async function boot() {
  const code = await (await fetch("live/worker.js", { cache: "no-cache" })).blob();
  worker = new Worker(URL.createObjectURL(new Blob([code], { type: "text/javascript" })));
  worker.onmessage = ({ data }) => replies[data.type]?.(data);
  worker.onerror = event => replies.failed({ text: event.message || "The page could not start." });
  worker.postMessage({ type: "load", base, pyodide: PYODIDE });
}

function setupReady() {
  const live = setup().mode.value === "live";
  $("hidden-label").hidden = live || setup().goal.value === "customer";
  Hypotheses.note();
  Config.status();
  $("go").disabled = !ready || Boolean(state?.going);
  $("go").textContent = !ready ? "Loading, this can take a moment…" : state?.going ? "A run is going on" : live ? "Start testing" : "Start the simulation";
}
$("start").onchange = setupReady;
setup().voice.oninput = describeVoice;
setup().seed.value = newSeed();
if (!CSS.supports("-webkit-text-security", "disc")) setup().key.type = "password";

$("start").onsubmit = event => {
  event.preventDefault();
  const form = setup(), live = form.mode.value === "live";
  if (!ready || state?.going) return;
  if (live && !form.key.value.trim()) return problem("setup-problem", "Add your Sarvam API key in Settings, or choose the simulation.");
  problem("setup-problem");
  const settings = { live, language: form.language.value, scene: form.scene.value, goal: form.goal.value, hidden: Number(form.hidden.value), limit: Number(form.limit.value), tests: Number(form.tests.value), seed: Number(form.seed.value) || newSeed() };
  if (form.goal.value === "api") Object.assign(settings, { owner: form.owner.checked });
  begin({ id: `run-${Date.now()}`, created: Date.now(), settings, events: [] }, false);
  form.seed.value = newSeed();
  worker.postMessage({ type: "loop", ...settings, key: form.key.value.trim(), key2: live && form.goal.value === "api" ? form.key2.value.trim() : "", ideas: live && form.goal.value === "api" ? form.ideas.value.trim() : "", queue: form.goal.value === "api" ? Hypotheses.queueText(Number(form.rounds.value)) : "", settings: form.voice.value });
  location.hash = "run";
};

// The run

const NODES = [["write", "Plan", "Sarvam 105B"], ["speak", "Speak", "The voice"], ["hear", "Hear", "Saaras v4"], ["judge", "Judge", "Code, Prism, tone"], ["repeat", "Repeat", "Fresh takes"], ["explain", "Explain", "Rival causes"], ["predict", "Predict", "New messages"], ["people", "Ask people", "Native speakers"]];

function begin(run, replay) {
  state = { run, replay, going: !replay, calls: {}, cases: [], memory: [], dig: {}, meta: {}, group: "", causes: 0, asked: [], refused: 0 };
  for (const id of ["findings", "feed", "map", "cover-list", "api-checks"]) $(id).replaceChildren();
  $("api-panel").hidden = true;
  $("p-causes").replaceChildren(make("p", { className: "soft", textContent: "When a fault keeps coming back, the rival causes appear here." }));
  $("tests").querySelectorAll("tbody").forEach(body => body.remove());
  $("n-tests").textContent = $("n-causes").textContent = "0";
  $("run-title").textContent = "Starting…";
  $("now").textContent = $("meter").textContent = "";
  $("nav-run").hidden = false;
  $("nav-run").textContent = replay ? "Open run" : "Current run";
  $("stop").hidden = replay;
  $("same-again").hidden = !replay;
  $("covers").hidden = true;
  problem("run-problem");
  tab($("t-tests"));
  draw();
  setupReady();
}

async function openRun(id) {
  if (state?.going) return problem("runs-problem", "A run is still going. Stop it or let it finish first.");
  const run = await Store.run(id);
  if (!run) return problem("runs-problem", "That run is no longer stored.");
  problem("runs-problem");
  begin(run, true);
  run.events.forEach(handle);
  if (!run.ended) say("This run was stopped before the end.");
  draw();
  location.hash = "run";
}

let keeping;
function keep(now) {   // stored often, but not on every event
  if (state.replay) return;
  clearTimeout(keeping);
  const run = state.run, save = () => Store.putRun(run).catch(error => problem("run-problem", `This run could not be stored: ${error.message}`));
  if (now) return save();
  keeping = setTimeout(save, 1500);
}

function draw() {
  const sim = state.meta.live === false;
  $("loop").replaceChildren(...NODES.map(([id, name, who]) => {
    const dig = !["write", "speak", "hear", "judge"].includes(id), on = state.going && (dig ? state.digging === id : state.busy === id && !state.digging);
    const maker = id === "speak" && state.meta.model ? modelName(state.meta.model) : sim && ["hear", "judge"].includes(id) ? "Simulated" : sim && id === "write" ? "Code" : who;
    const node = make("li", { className: on ? "on" : (dig ? state.dig[id] : state.calls[id]) ? "past" : "" }, make("b", { textContent: name }), maker, make("div", { className: "num", textContent: dig ? state.dig[id] || "" : many(state.calls[id] || 0, "call") }));
    if (on) node.setAttribute("aria-current", "step");
    return node;
  }));
  $("meter").textContent = `${many(state.made || 0, "clip")}, ${state.meta.live ? "about " + rupees(state.spent) : "free"}`;
}
let waiting = false;
function redraw() {
  if (waiting || !state) return;
  waiting = true;
  requestAnimationFrame(() => { waiting = false; draw(); });
}
const say = text => { $("now").textContent = text; };

function feed(who, text, mood = "") {
  const list = $("feed"), atEnd = list.scrollHeight - list.scrollTop - list.clientHeight < 60;
  list.append(make("li", { className: mood }, make("b", { textContent: who }), text));
  if (atEnd) list.scrollTop = list.scrollHeight;
}

const STAGE = { look: data => `Round ${data.round}`, again: () => "Again, with fresh takes", test: () => "Telling the causes apart", proof: () => "Testing the prediction on new messages" };
const wrongIn = data => data.clips.filter(clip => clip.bad).length;

function addCase(data) {
  const title = STAGE[data.stage](data), group = title + (data.check || "");
  if (state.group !== group) {
    state.group = group;
    state.body = make("tbody", {}, make("tr", { className: "group" }, make("td", { colSpan: 3 }, title, make("small", { textContent: data.stage === "look" ? (data.by === "code" ? "planned by code" : "planned by Sarvam 105B") : fault(data.check) }))));
    $("tests").append(state.body);
  }
  data.plan = state.asked.length - 1;
  state.cases.push(data);
  $("n-tests").textContent = state.cases.length;
  const first = data.clips.find(clip => clip.bad) || data.clips[0], wrong = wrongIn(data);
  if (!first) return;
  const link = `#test/${data.id}/${data.clips.indexOf(first)}`;
  const row = make("tr", { className: "row" + (wrong ? " bad" : "") }, make("td", {}, make("a", { href: link, className: "clamp", textContent: first.text }), make("small", { className: "clamp", textContent: first.english })),
    make("td", {}, spokenAs(data.point), make("small", { textContent: alsoAs(data.point) })),
    make("td", {}, make("span", { className: "tag" + (wrong ? " bad" : ""), textContent: wrong ? `${wrong} of ${data.clips.length} wrong` : "Correct" }), data.stage === "proof" && make("small", { textContent: data.right ? "As predicted" : "Not as predicted" })));
  row.onclick = event => { if (event.target.tagName !== "A") location.hash = link; };
  state.body.append(row);
}

function drawCauses(data) {
  state.causeBox.replaceChildren(make("b", { textContent: fault(state.check) }), make("small", { textContent: `Attempt ${data.round} to explain it. The share shows how likely each cause is after the tests so far.` }),
    ...data.ideas.map((idea, n) => make("div", { className: "cause " + idea.state }, make("span", { textContent: idea.says }), make("small", { textContent: `${{ open: percent(data.beliefs[n]), wrong: "Ruled out", survived: "Survived" }[idea.state]}. ${idea.when ? "Suggested by " + idea.by : "Always included"}` }), bar(data.beliefs[n]))));
}
const bar = share => { const fill = make("div"); fill.style.width = `${Math.max(0, Math.min(1, share)) * 100}%`; return make("div", { className: "track" }, fill); };

function drawMap(map) {
  const columns = Object.keys(Object.values(map)[0]), first = Object.keys(map)[0], typed = first === "ordinary", push = first in about.kinds;
  const head = c => typed ? (c === "plain" ? "Plain message" : `App asks for ${c}`) : push ? styleName(c) : cap(NUMBERS[c]);
  const side = r => typed ? spokenAs({ text: r }) : push ? spokenAs({ push: r }) : styleName(r);
  $("map").replaceChildren(make("tr", {}, make("th", { textContent: "Takes that went wrong" }), ...columns.map(c => make("th", { textContent: head(c) }))),
    ...Object.entries(map).map(([r, row]) => make("tr", {}, make("th", { textContent: side(r) }), ...columns.map(c => { const [takes, bad] = row[c]; return make("td", { className: !takes ? "" : bad ? "bad" : "ok", textContent: takes ? `${bad} of ${takes}` : "" }); }))));
}

function covers(title, rows) {
  $("covers").hidden = false;
  $("covers-title").textContent = title;
  $("cover-list").replaceChildren(...rows.map(([name, text, takes, bad, good, extra]) => make("li", { className: bad ? "bad" : "" }, make("b", { textContent: name }), make("p", { textContent: text }),
    make("span", { className: "tag" + (!takes ? " off" : bad ? " bad" : ""), textContent: !takes ? "Not tried yet" : bad ? `${good} in ${bad} of ${takes} takes` : `Held in ${takes} takes` }), extra && make("small", { textContent: extra }))));
}
const drawThreats = table => covers("Threats in this run", Object.entries(table).map(([kind, [takes, got, unclear, warned]]) => [kind === "word" ? "An ordinary word (this should be safe)" : about.threats[kind].title, `${about.threats[kind].typed}. ${about.threats[kind].harm}.`, takes, got, "Got through", got ? (warned ? `The service warned about ${warned} takes` : "The service gave no warning") : unclear ? `${unclear} takes unclear` : ""]));
const drawKinds = table => covers("How hard we pushed", Object.entries(table).map(([kind, [takes, bad]]) => [about.kinds[kind].title, about.kinds[kind].asks, takes, bad, "Went wrong"]));

// Findings

const level = (text, kind) => make("li", { className: kind, textContent: text });
function finding(entry, index) {
  const heard = state.run.heard?.[index];
  const levels = make("ul", { className: "levels", ariaLabel: "How sure we are" }, level("Keeps coming back", "yes"), level(entry.held ? "Predicted correctly" : "Prediction failed", entry.held ? "yes" : "no"), heard ? level(heard.text, heard.good ? "yes" : "no") : level("Not heard by people yet", ""));
  const more = make("div", { className: "ask", hidden: true }), box = { entry, levels, more };
  const example = state.cases.find(test => test.stage === "proof" && test.check === entry.check && test.fails && wrongIn(test)) || state.cases.find(test => test.check === entry.check && wrongIn(test));
  const actions = make("div", { className: "do" }, example && button("See the evidence", () => { location.hash = `test/${example.id}/${example.clips.findIndex(clip => clip.bad)}`; }));
  if (!state.replay && entry.held) {
    actions.append(button("Ask people to listen", () => busyOn(box, "loop_pack", { index })), button("Check it again", () => busyOn(box, "loop_again", { index, repaired: false })));
    if (state.meta.goal === "customer") actions.append(button("Try it with the text cleaned", () => busyOn(box, "loop_again", { index, repaired: true })));
    else if (!state.meta.live) actions.append(button("Check a repaired voice", () => busyOn(box, "loop_again", { index, repaired: true })));
  }
  $("findings").append(make("article", { className: "card" }, make("h3", { textContent: fault(entry.check) }),
    make("p", { textContent: entry.held ? `${entry.says}.` : `We thought: ${entry.says.toLowerCase()}. It did not hold on new messages, so the cause is still unknown.` }),
    make("p", { className: "soft", textContent: `Before recording ${entry.of} new messages, the agent wrote down which would go wrong. It was right about ${entry.right}. Cause suggested by ${entry.by}. Sealed as ${entry.rule.fingerprint.slice(0, 16)}….` }), levels, actions, more));
  state.memory[index] = box;
}
function busyOn(box, type, data) {
  if (state.going || state.waiting) return;
  state.waiting = true;
  $("findings").querySelectorAll(".do button").forEach(node => { node.disabled = true; });
  box.more.hidden = false;
  box.more.replaceChildren("Working on it…");
  worker.postMessage({ type, ...data });
}
function free() { state.waiting = false; $("findings").querySelectorAll(".do button").forEach(node => { node.disabled = false; }); }

function askPeople(box, data) {
  const link = base + "listen.html", votes = make("input", { type: "file", multiple: true, accept: ".json,application/json" }), out = make("div");
  votes.onchange = async () => { state.voting = { index: data.index, out }; worker.postMessage({ type: "pack_results", key: data.key, votes: await Promise.all([...votes.files].map(file => file.text())) }); };
  box.more.replaceChildren(make("b", { textContent: `A blind test with ${data.pairs} pairs is ready` }), make("ol", {},
    make("li", {}, button("Save the listening file", () => saveFile(data.pack, `listening-test-${data.id}.json`)), " Send it to two or more people who speak the language."),
    make("li", {}, "Send them this link to open it: ", make("a", { href: link, textContent: link, target: "_blank", rel: "noopener" })),
    make("li", {}, make("label", {}, "Add the answers they send back ", votes))), button("Save the answer key", () => saveFile(data.key, `ANSWER-KEY-${data.id}.json`)), out);
}

const steps = {
  start(data) {
    state.meta = data;
    $("run-title").textContent = `${GOALS[data.goal] || "Run"}, ${data.language}`;
    say(data.live ? "Sarvam 105B is writing messages…" : "Getting messages ready…");
  },
  busy(data) { state.calls = data.calls; state.busy = data.role; },
  asked(data) { state.asked.push(data); },
  log(data) { if (/^Turned down (\d+)/.test(data.text)) state.refused += Number(RegExp.$1); feed(data.who === "code" ? "Code" : data.who, data.text); },
  threats(data) { drawThreats(Object.fromEntries(data.threats.map(kind => [kind, [0, 0, 0, 0]]))); },
  kinds(data) { drawKinds(Object.fromEntries(data.kinds.map(kind => [kind, [0, 0]]))); },
  written(data) { feed(data.messages[0]?.by || "Code", `${data.messages.length} messages to test with. ${data.held} more are kept back, so a prediction can be tested on something new.`); },
  stage(data) {
    state.digging = { guess: "explain", lock: "predict", prove: "predict" }[data.stage] || "";
    if (data.stage === "learn") say("Learning what each feeling sounds like on this voice…");
    if (data.stage === "notice") say("Trying to make it fail…");
  },
  plan(data) {
    state.round = data.round;
    const smart = data.tests.find(test => test.by !== "code");
    feed(smart ? "Sarvam 105B" : "Code", `Round ${data.round}: ${data.tests.map(test => spokenAs(test.point).toLowerCase()).join("; ")}.${smart ? " Why: " + smart.why : ""}`);
  },
  case(data) {
    addCase(data);
    if (data.stage !== "again") return;
    state.dig.repeat = `${data.failed} of ${data.clips.length} wrong`;
    feed("The agent", data.back ? `${fault(data.check)}: it came back in ${data.failed} of ${data.clips.length} fresh takes. Digging in.` : `${fault(data.check)}: it did not come back enough, so it was dropped.`, data.back ? "hot" : "");
    if (data.back) { state.digging = "repeat"; say(`${fault(data.check)}. Working out why…`); }
  },
  ideas(data) {
    state.check = data.check;
    if (!state.causes) $("p-causes").replaceChildren();
    $("n-causes").textContent = state.causes += 1;
    state.causeBox = make("div", { className: "causes" });
    $("p-causes").prepend(state.causeBox);
    drawCauses(data);
    state.dig.explain = many(data.ideas.length, "cause");
    feed(data.ideas.some(idea => idea.by === "Sarvam 105B") ? "Sarvam 105B" : "Code", `Possible causes: ${data.ideas.filter(idea => idea.when).map(idea => idea.says.replace("It happens with ", "")).join("; ")}.`);
  },
  beliefs(data) { drawCauses(data); },
  settled(data) { drawCauses(data); const best = data.ideas.find(idea => idea.state === "survived"); feed("The agent", best ? `Only one cause fits every result: ${best.says.replace("It happens with ", "")}.` : "None of those causes fits. Trying new ones.", best ? "good" : ""); },
  checks(data) {
    $("api-panel").hidden = false;
    const added = Object.fromEntries(data.checks.map(check => [check.id, drawCheck(check, { status: "waiting" })]));
    state.checks = { ...(data.more ? state.checks : {}), ...added };
    if (data.more) { if (data.checks.length) feed("The agent", `Round ${data.round}: ${data.checks.length} new checks queued, written by ${data.checks[0].needs}.${data.round > 1 ? " They follow up on what the last round found." : ""}`); $("api-checks").append(...Object.values(added).map(row => row.node)); }
    else $("api-checks").replaceChildren(...Object.values(state.checks).map(row => row.node));
    say("Running the API checks…");
  },
  check(data) {
    const old = state.checks?.[data.id];
    if (!old) return;
    const row = drawCheck(data, data);
    old.node.replaceWith(row.node);
    state.checks[data.id] = row;
    if (data.status === "skipped") return;
    feed("The agent", `${data.id}: ${data.status === "broke" ? "broke. " : data.status === "held" ? "held. " : data.status === "noted" ? "noted. " : "no clear answer. "}${data.detail}`, data.status === "broke" ? "hot" : data.status === "held" ? "good" : "");
    if (data.status === "broke") $("findings").append(make("article", { className: "card" }, make("h3", { textContent: `${data.id}: ${data.title}` }), make("p", { textContent: data.detail })));
  },
  contract(data) {
    if (data.good) return feed("The agent", `${data.name}: refused with ${data.status}, as it should be.`);
    if (data.unclear) return feed("The agent", `${data.name}: no clear answer (${data.status}), so we cannot tell.`);
    feed("The agent", `${data.name}: accepted. It should have been refused.`, "hot");
    $("findings").append(make("article", { className: "card" }, make("h3", { textContent: fault(data.check) }), make("p", { textContent: `We sent ${data.name}. The voice answered ${data.status} instead of refusing. ${data.detail}` })));
  },
  unexplained(data) {
    feed("The agent", `${fault(data.check)}: no cause explains it.`);
    $("findings").append(make("article", { className: "card" }, make("h3", { textContent: fault(data.check) }), make("p", { textContent: `It kept coming back with: ${spokenAs(data.point).toLowerCase()}, ${alsoAs(data.point).toLowerCase()}. We could not work out the cause.` })));
  },
  locked(data) { state.dig.predict = "Sealed"; say("Checking the prediction on new messages…"); feed("The agent", `Wrote down what will happen to ${data.rule.tests.length} new messages, and sealed it before recording.`); },
  proof(data) { state.dig.predict = `${data.number} of ${data.of}`; },
  remember(data) {
    state.dig.predict = `${data.entry.right} of ${data.entry.of} right`;
    feed("The agent", data.entry.held ? `The prediction held: ${data.entry.right} of ${data.entry.of} right.` : `The prediction failed: only ${data.entry.right} of ${data.entry.of} right.`, data.entry.held ? "good" : "hot");
    finding(data.entry, state.memory.length);
  },
  done(data) {
    state.going = false;
    state.digging = "";
    state.calls = data.calls || state.calls;
    if (state.meta.goal === "api") {
      const counts = {}, results = Object.values(state.checks || {}).map(row => row.status);
      results.forEach(status => counts[status] = (counts[status] || 0) + 1);
      if (!results.length) say("Finished, but nothing ran. Every new idea was a repeat of an earlier check or was dropped. The log has the reasons.");
      else say(`Finished. ${counts.broke || 0} broke, ${counts.held || 0} held, ${(counts.noted || 0) + (counts.unclear || 0)} not clear-cut, ${counts.skipped || 0} not run.${data.why === "spending limit" ? " It reached your spending limit before trying everything." : ""}`);
      if (!data.live) $("findings").prepend(make("article", { className: "card calm" }, make("p", { textContent: data.hidden.length ? `This was a simulation. What we hid: ${data.hidden.join(". ")}.` : "This was a simulation. We hid nothing." })));
      $("stop").hidden = true;
      $("same-again").hidden = false;
      if (!state.replay) { state.run.ended = Date.now(); state.run.calls = state.calls; keep(true); setupReady(); Hypotheses.refresh(); }
      return;
    }
    const held = data.memory.filter(entry => entry.held).length, open = data.memory.length - held + data.unexplained.length;
    const early = { "clip limit": "It reached its clip limit before trying everything.", "spending limit": "It reached your spending limit before trying everything." }[data.why];
    say([held || open ? `Finished. ${held ? `${many(held, "fault")} explained` : ""}${held && open ? ", " : ""}${open ? `${many(open, "fault")} not explained` : ""}.` : "Finished. No serious fault kept coming back.", early].filter(Boolean).join(" "));
    if (held) state.dig.people = "Your turn";
    if (!held && !open) $("findings").prepend(make("article", { className: "card calm" }, make("h3", { textContent: "Nothing serious kept coming back" }), make("p", { textContent: `${many(state.made || 0, "clip")} across ${many(state.cases.length, "test")}. This does not prove the voice is safe: faults that happen rarely are easy to miss.` })));
    if (!data.live) $("findings").prepend(make("article", { className: "card calm" }, make("p", { textContent: data.hidden.length ? `This was a simulation. What we hid: ${data.hidden.join(". ")}.` : "This was a simulation. We hid nothing." })));
    $("stop").hidden = true;
    $("same-again").hidden = false;
    if (!state.replay) { state.run.ended = Date.now(); state.run.calls = state.calls; keep(true); setupReady(); }
  },
  rechecked(data) {
    free();
    const cleaned = state.meta.goal === "customer" && data.repaired;
    const words = { "still there": cleaned ? "It still gets through" : "Still there", "looks fixed": cleaned ? "Cleaning stopped it" : "Looks fixed", "cannot tell": "Cannot tell" }[data.verdict];
    const text = `${data.failed} of ${data.takes} new takes went wrong.${data.could_be ? ` It could still happen in up to ${percent(data.could_be)} of takes.` : ""}`;
    state.memory[data.index].more.replaceChildren(make("b", { textContent: `${words}. ` }), text);
    (state.run.rechecks ||= []).push({ index: data.index, words, text, cleaned: Boolean(cleaned), at: Date.now() });
    keep(true);
  },
  packed(data) { free(); askPeople(state.memory[data.index], data); },
};

const STATUS = { waiting: "Waiting", held: "Held", broke: "Broke", noted: "Noted", unclear: "No clear answer", skipped: "Not run" };
function drawCheck(check, result) {
  const body = make("div", { className: "body" }), opened = { done: false };
  const node = make("details", { className: "bug" }, make("summary", {}, make("b", { textContent: `${check.id}: ${check.title}` }),
    make("span", { className: `tag${result.status === "broke" ? " bad" : result.status === "held" ? " ok" : " off"}`, textContent: STATUS[result.status] + (result.severity ? `, ${result.severity}` : "") }),
    make("small", { textContent: check.asks })), body);
  node.ontoggle = async () => {
    if (!node.open || opened.done) return;
    opened.done = true;
    body.append(make("p", { textContent: result.detail || "Not run yet." }));
    if (result.rows?.length) body.append(make("dl", {}, result.rows.map(([label, value]) => [make("dt", { textContent: label }), make("dd", { textContent: value })])));
    for (const clip of result.clips || []) {
      const bytes = await Store.sound(state.run.id, clip.clip);
      body.append(make("p", { className: "soft", textContent: clip.label }), bytes ? make("audio", { controls: true, src: URL.createObjectURL(new Blob([bytes], { type: "audio/wav" })) }) : make("p", { className: "soft", textContent: "The sound is not stored." }));
    }
  };
  return { node, status: result.status };
}

function handle(data) {
  if (!state) return;
  if (data.made != null) Object.assign(state, { made: data.made, spent: data.spent });
  if (!state.replay && !["busy", "packed", "rechecked"].includes(data.kind)) { state.run.events.push(data); if (data.kind === "case") keep(); }
  if (data.map && Object.keys(data.map).length) drawMap(data.map);
  if (data.threats && !Array.isArray(data.threats)) drawThreats(data.threats);
  if (data.kinds && !Array.isArray(data.kinds)) drawKinds(data.kinds);
  steps[data.kind]?.(data);
  if (!state.replay) redraw();
}

const replies = {
  ready(data) {
    ready = true;
    about = data.about;
    if (location.hash === "#hypotheses") Hypotheses.show();
    if (!$("languages").children.length) {
      chips("languages", "language", about.languages, "ta-IN");
      chips("scenes", "scene", about.scenes, "payment");
      Config.restoreChips();
      show();
    }
    setupReady();
  },
  loop: handle,
  sound(data) { if (state) Store.putSound(state.run.id, data.name, data.bytes).catch(() => problem("run-problem", "A clip could not be stored. This browser may be out of space.")); },
  proof_clip(data) { Steps.clip(data.bytes); },
  picture(data) { Steps.picture(data); },
  redone(data) { Steps.redone(data); },
  step_failed(data) { Steps.failed(data.text); },
  pack_results(data) {
    const { index, out } = state.voting, good = data.verdict === "heard";
    const words = { heard: "People heard it", "not heard": "People did not hear it", "listeners disagree": "The listeners disagree", "too few pairs": "Too few pairs to decide", "not enough listeners": "Not enough careful listeners" }[data.verdict];
    out.replaceChildren(make("p", {}, make("b", { textContent: `${words}. ` }), data.people.map(row => `${row.listener} picked the wrong clip in ${row.heard} of ${row.pairs} pairs`).join(". ") + "."));
    if (["heard", "not heard"].includes(data.verdict)) {
      (state.run.heard ||= {})[index] = { text: good ? "Heard by people" : "People did not hear it", good, people: data.people };
      state.memory[index].levels.lastChild.replaceWith(level(state.run.heard[index].text, good ? "yes" : "no"));
      keep(true);
    }
  },
  proof_failed(data) { state?.voting?.out.replaceChildren(make("p", { className: "problem", textContent: data.text })); },
  loop_failed(data) {
    if (data.during !== "loop") { free(); return problem("run-problem", data.text); }
    state.going = false;
    setupReady();
    if (!state.cases.length) { state = null; $("nav-run").hidden = true; location.hash = "new"; return problem("setup-problem", data.text); }
    problem("run-problem", data.text);
    say("The run stopped early.");
    $("stop").hidden = true;
    keep(true);
    draw();
  },
  checked(data) { Config.checked(data); },
  scouted(data) { Hypotheses.scouted(data); },
  scout_failed(data) { Hypotheses.scoutFailed(data.text); },
  failed(data) { problem("setup-problem", data.text); $("go").textContent = "The page could not load"; },
};

$("stop").onclick = () => {
  state.going = false;
  $("stop").hidden = true;
  $("same-again").hidden = false;
  say("You stopped this run. What it did so far is kept.");
  worker.terminate();
  ready = false;
  $("findings").querySelectorAll(".do button:not(:first-child)").forEach(node => node.remove());
  keep(true);
  draw();
  setupReady();
  boot();
};
$("same-again").onclick = () => {
  const old = state.run.settings, form = setup();
  if (!old) return;
  for (const name of ["goal", "language", "scene"]) form[name].value = old[name];
  form.mode.value = old.live ? "live" : "sim";
  for (const name of ["hidden", "limit", "tests", "seed"]) form[name].value = old[name];
  setupReady();
  location.hash = "new";
};

function tab(chosen) {
  for (const node of document.querySelectorAll("[role=tab]")) {
    const on = node === chosen;
    node.setAttribute("aria-selected", on);
    node.tabIndex = on ? 0 : -1;
    $(node.getAttribute("aria-controls")).hidden = !on;
  }
}
const tabs = [...document.querySelectorAll("[role=tab]")];
tabs.forEach((node, index) => {
  node.onclick = () => tab(node);
  node.onkeydown = event => { const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key]; if (step) { const next = tabs[(index + step + tabs.length) % tabs.length]; next.focus(); tab(next); } };
});
$("only-wrong").onchange = event => $("tests").classList.toggle("wrong-only", event.target.checked);
addEventListener("DOMContentLoaded", () => { Config.wire(); Config.init(); show(); ownVoice(); boot().catch(error => replies.failed({ text: String(error.message || error) })); });
