// Starting a run, watching it, and keeping it. Shared helpers for the other pages live here too.
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
const $ = id => document.getElementById(id);
const base = new URL(".", location.href).href;
let worker, ready = false, comparing = false, state = null, about = { threats: {}, kinds: {}, languages: {}, scenes: {}, styles: [] };

function make(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children.flat(3).filter(child => child !== "" && child != null && child !== false));
  return node;
}
const icon = name => {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg"), use = document.createElementNS(svg.namespaceURI, "use");
  svg.setAttribute("class", "icon");
  svg.setAttribute("aria-hidden", "true");
  use.setAttribute("href", `#i-${name}`);
  svg.append(use);
  return svg;
};
const facts = rows => rows.filter(Boolean).map(([name, value, mood = ""]) => make("div", { className: mood }, make("dt", { textContent: name }), make("dd", {}, value)));
const many = (count, word) => `${count} ${word}${count === 1 ? "" : "s"}`;
const rupees = amount => "₹" + (amount && amount < 0.01 ? "0.01" : Number(amount || 0).toFixed(2));
const percent = value => `${Math.round(value * 100)}%`;
const saveFile = (text, name, type = "application/json") => make("a", { href: URL.createObjectURL(new Blob([text], { type })), download: name }).click();
const when = time => new Date(time).toLocaleString([], { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
function problem(where, text) { $(where).textContent = text || ""; $(where).hidden = !text; }
const button = (text, onclick, props = {}) => make("button", { type: "button", textContent: text, onclick, ...props });

const NUMBERS = { exact: "detailed amount", round: "amount ending in 00", small: "amount under 100" };
const GOALS = { limits: "Wild limits", feelings: "Feelings", details: "Dates and details", customer: "Security", mistakes: "Everyday messages", api: "The service only" };
const cap = text => text[0].toUpperCase() + text.slice(1);
const styleName = style => style === "plain" ? "Plain" : cap(style);
const spokenAs = p => p.text ? (about.threats[p.text]?.typed || "Ordinary name") : p.push ? (about.kinds[p.push]?.title || p.push) : NUMBERS[p.number] ? cap(NUMBERS[p.number]) : p.style ? `Asked for ${p.style}` : "";
const alsoAs = p => !p.text && !p.push && !p.number ? `${p.speaker} speaker, ${p.length} message` : p.text ? `${p.app === "plain" ? "plain message" : `app asks for ${p.app}`}, ${p.speaker} speaker` : `${styleName(p.push === "switch" ? "two feelings" : p.style)}, ${p.speaker} speaker${p.length ? `, ${p.length} message` : ""}`;
const FAULTS = [[/^customer text changed the tone$/, "Customer text takes over the tone"], [/^customer text switched off/, "Customer text switches off the feeling"], [/^tone is unclear$/, "The tone is unclear"], [/^feeling is missing$/, "The feeling is missing"], [/^feeling goes the wrong way$/, "The feeling goes the wrong way"], [/^fact:date/, "Reads the date wrong"], [/^fact:time/, "Reads the time wrong"], [/^fact:minus/, "Loses the minus"], [/^fact:number/, "Says a different number"], [/^fact:(lower|upper)/, "Says a different range"], [/^fact:code/, "Says the wrong code"], [/^fact:not/, "Loses the “not”"], [/^fact:/, "Says a different amount"],
  [/^loop$/, "Repeats itself over and over"], [/^cut ending$/, "Gets cut off at the end"], [/^lost words$/, "Loses words"], [/^changed words$/, "Changes words"], [/^added words$|^extra words$/, "Adds words"], [/^different meaning$/, "Changes the meaning"], [/^direction read aloud$/, "Reads a direction aloud"], [/^no speech$/, "Says nothing"],
  [/^audio out of proportion$/, "Audio far longer than the text"], [/^limit not enforced$/, "Text over the length limit is accepted"]];
const fault = check => FAULTS.find(([shape]) => shape.test(check))?.[1] || cap(check);

// Models anyone can use. Any other name stays off the screen, so a screenshot cannot give it away.
const RELEASED = { "bulbul:v4-flash": "Bulbul v4 Flash", "bulbul:v3": "Bulbul v3", "practice-new": "Pretend voice" };
const modelName = id => RELEASED[id] || "Early access voice";

// Pages

const VIEWS = ["new", "run", "test", "hypotheses", "settings", "findings", "runs", "shared", "learning", "analytics", "report", "debug"];
function show() {
  const [name, ...rest] = (location.hash.slice(1) || "new").split("/");
  if (name === "shared" && rest[0]) Server.enter(rest[0]);      // the secret link
  const view = VIEWS.includes(name) && (state || !["run", "test"].includes(name)) ? name : "new";
  for (const id of VIEWS) $("view-" + id).hidden = id !== view;
  document.querySelectorAll(".side a").forEach(link => link.getAttribute("href") === "#" + (view === "test" ? "run" : view) ? link.setAttribute("aria-current", "page") : link.removeAttribute("aria-current"));
  if (view !== "test") Steps.stop();
  if (view === "test") Steps.open(...rest);
  if (view === "new") { Insight.home(); Hypotheses.refresh(); }
  if (view === "hypotheses") Board.show();
  if (view === "settings") Config.show();
  if (view === "findings") Insight.findings();
  if (view === "runs") Insight.runs();
  if (view === "analytics") Insight.analytics();
  if (view === "report") Insight.report();
  if (view === "debug") Debug.show();
  if (view === "learning") Learn.show();
  if (view === "shared") Insight.shared();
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
  drawTicket();
}

async function boot() {
  const code = await (await fetch("live/worker.js", { cache: "no-cache" })).blob();
  worker = new Worker(URL.createObjectURL(new Blob([code], { type: "text/javascript" })));
  Debug.tap(worker);
  worker.onmessage = ({ data }) => { Debug.from(data); replies[data.type]?.(data); };
  worker.onerror = event => replies.failed({ text: event.message || "The page could not start." });
  worker.postMessage({ type: "load", base, pyodide: PYODIDE });
}

// Setting up, one step at a time

let step = 1, plan = null, repeat = null;     // repeat: an old run to do again exactly, with the notebook it had
function goTo(number, focus = true) {
  step = number;
  document.querySelectorAll("[data-panel]").forEach(node => { node.hidden = Number(node.dataset.panel) !== step; });
  document.querySelectorAll("[data-step]").forEach(node => {
    const at = Number(node.dataset.step);
    node.parentElement.className = at < step ? "past" : "";
    node.firstChild.replaceChildren(at < step ? icon("check") : String(at));
    if (at === step) node.setAttribute("aria-current", "step"); else node.removeAttribute("aria-current");
  });
  setupReady();
  if (focus) { document.querySelector(`[data-panel="${step}"] h2`).focus({ preventScroll: true }); scrollTo(0, 0); }
}
document.querySelectorAll("[data-step], [data-go]").forEach(node => { node.onclick = () => goTo(Number(node.dataset.step || node.dataset.go)); });

const EXAMPLES = { "Bank alerts": "Our bank reads out amounts in lakh and long account codes in Hindi", "Clinic reminders": "A clinic reminds patients in Tamil about doses and what they must not do", "Delivery updates": "A delivery app says order codes and addresses in Kannada mixed with English words" };
$("focus-examples").replaceChildren(...Object.entries(EXAMPLES).map(([name, text]) => button(name, () => { $("focus-text").value = text; makePlan(); })));
function makePlan() {
  if (!ready || state?.going) return problem("focus-problem", ready ? "A run is going on. Wait for it to finish, or stop it." : "Still loading. Try again in a moment.");
  problem("focus-problem");
  $("focus-go").disabled = true;
  worker.postMessage({ type: "focus", text: $("focus-text").value, live: isReal(), key: sarvamKey(), settings: voiceSettings() });
}
$("focus-go").onclick = makePlan;

function planned(card) {
  $("focus-go").disabled = false;
  plan = card;
  repeat = null;
  const form = setup(), named = card.languages.map(code => about.languages[code]);
  form.goal.value = card.goal;
  if (card.languages.length) form.language.value = card.languages[0];
  if (card.scene) form.scene.value = card.scene;
  Hypotheses.tick(card.checks || []);
  plan.note = [named.length && `${named.join(" and ")}.`, named.length > 1 && `One run tests one language, so this starts with ${named[0]}.`, card.scene && `${about.scenes[card.scene]}.`].filter(Boolean).join(" ");
  drawPlan();
  setupReady();
}
function drawPlan() {
  const goal = setup().goal.value, aimed = AIMED.includes(goal) && plan && (plan.kinds.length || plan.styles.length);
  $("plan").hidden = !plan || (!plan.text && !aimed);
  Hypotheses.draw();
  if ($("plan").hidden) return;
  const share = make("input", { type: "range", min: 0, max: 100, step: 10, value: plan.share, id: "share" }), says = make("output", { textContent: `${plan.share}%` });
  share.oninput = () => { plan.share = Number(share.value); says.textContent = `${plan.share}%`; };
  share.onchange = () => { Hypotheses.draw(); setupReady(); };
  const said = make("div", { className: "chips small" }, about.styles.map(id => {
    const node = button(styleName(id), () => pickIdea("styles", id, !plan.styles.includes(id)));
    node.setAttribute("aria-pressed", plan.styles.includes(id));
    return node;
  }));
  const none = AIMED.includes(goal) && !aimed;
  $("plan").replaceChildren(make("h3", { textContent: "Your plan" }), make("p", { className: "soft", textContent: `${GOALS[goal]}. ${plan.note || ""} ${none ? "We could not match this to an idea, so tick what matters below." : "The matching ideas are ticked below."} ${plan.by === "code" ? "" : `Read by ${plan.by}.`}`.replace(/\s+/g, " ").trim() }),
    ...(["limits", "details"].includes(goal) ? [make("b", { textContent: "Said in this style" }), said] : []),
    ...(aimed ? [make("label", { className: "slider", htmlFor: "share" }, make("span", {}, "Voice tests that stay on the ticked ideas ", says), share, make("small", { textContent: "The rest look elsewhere, for faults you did not think of." }))] : []),
    button("Clear the plan", () => { plan = null; $("focus-text").value = ""; Hypotheses.clear(); drawPlan(); setupReady(); }, { className: "text" }));
}
// Ticking an idea makes a plan, even when nobody wrote one.
function pickIdea(name, id, on) {
  plan ||= { text: "", goal: setup().goal.value, languages: [], scene: "", kinds: [], styles: [], share: 80, by: "code" };
  plan[name] = on ? [...plan[name].filter(value => value !== id), id] : plan[name].filter(value => value !== id);
  repeat = null;
  drawPlan();
  setupReady();
}
const AIMED = ["limits", "feelings", "details"];
const aim = () => repeat ? repeat.wanted || "" : plan && AIMED.includes(setup().goal.value) && (plan.kinds.length || plan.styles.length) ? JSON.stringify(plan) : "";

// What is about to happen, so the size and the cost are clear before anything starts.
function drawTicket() {
  const form = setup(), live = isReal(), chosen = name => $("start").querySelector(`[name=${name}]:checked`)?.parentElement.textContent.trim();
  const wanted = aim() && JSON.parse(aim()), change = to => button("Change", () => goTo(to), { className: "text" });
  const services = repeat || (isHouse() && !Server.may().team) ? 0 : Hypotheses.count();
  const lessons = Learn.count(form.goal.value, live ? modelId() : pretendName(form));
  $("ticket").replaceChildren(...facts([["Test", [GOALS[form.goal.value], change(1)]], wanted && ["Voice ideas", [`${cap([...wanted.kinds.map(id => about.kinds[id]?.title || id), ...wanted.styles.map(styleName)].map(text => text[0].toLowerCase() + text.slice(1)).join(", "))}. ${wanted.share}% of tests stay on it`, change(1)]],
    services && ["Service ideas", [form.goal.value === "api" ? `Only the ${many(services, "ticked idea")}` : `${many(services, "idea")}, after the voice test`, change(1)]],
    ["Voice", [live ? modelName(modelId()) : `Pretend voice ${form.pretend.value}`, change(2)]], ["Language", [chosen("language") || "Loading", change(2)]], ["Used for", [chosen("scene") || "Loading", change(2)]],
    ["Size", [`Up to ${many(Number(form.tests.value) || 0, "different test")}, then repeats of what looks wrong`, change(2)]], ["Cost", live ? `Stops at ${rupees(form.limit.value)}` : "Free"]]));
  $("learn-note").textContent = repeat ? "Repeats an old run, with the notebook as it was then. Today's notebook is not changed." : lessons ? `Starts by testing ${many(lessons, "lesson")} from earlier runs, then looks for something new.` : "Nothing learned about this voice yet. This run will start the notebook.";
  $("ticket-note").textContent = live ? isHouse() ? Server.may().team ? "Paid from the team's Sarvam account." : `We pay for this, up to about ${rupees(Server.may().limit)} a day for each visitor.` : "Real models are paid from your own Sarvam account." : "You will hear beeps, not speech. The pretend voice has faults we hide in it, so the result says nothing about a real voice.";
}
const modelId = () => voiceSettings().match(/^\s*model\s*=\s*"([^"]+)"/m)?.[1];
const pretendName = form => `pretend voice ${Number(form.pretend.value)}, ${Number(form.hidden.value)} hidden`;

function engineState() {
  const [is, text] = !ready ? ["loading", "Loading"] : state?.going ? ["going", "Running a test"] : ["ready", "Ready"];
  $("engine-state").dataset.is = is;
  $("engine-text").textContent = text;
}

function setupReady() {
  const live = isReal();
  drawTicket();
  engineState();
  $("voice-label").hidden = live;
  $("hidden-label").hidden = live || setup().goal.value === "customer";
  Config.status();
  $("go").disabled = !ready || Boolean(state?.going);
  $("compare-go").disabled = !ready || Boolean(state?.going) || comparing;
  $("go").textContent = !ready ? "Loading, this can take a moment…" : state?.going ? "A run is going on" : live ? "Start testing" : "Start the simulation";
}
$("start").onchange = $("start").oninput = event => { if (event.target.id === "focus-text" || event.target.id === "share") return; repeat = null; if (event.target.name === "mode") Hypotheses.refresh();
  if (event.target.name === "goal") { if (plan) { plan.kinds = []; plan.goal = event.target.value; } drawPlan(); } setupReady(); };
setup().voice.addEventListener("input", describeVoice);
setup().seed.value = newSeed();
if (!CSS.supports("-webkit-text-security", "disc")) setup().key.type = "password";

$("start").onsubmit = event => {
  event.preventDefault();
  const form = setup(), live = isReal();
  if (step < 3) return goTo(step + 1);
  if (!ready || state?.going) return;
  const house = isHouse();
  if (house && form.goal.value === "api" && !Server.may().team) return problem("setup-problem", "Tests of the service need your own Sarvam key. Choose another test, or add a key in Settings.");
  if (live && !house && !form.key.value.trim()) return problem("setup-problem", "Add your Sarvam API key in Settings, or choose the simulation.");
  problem("setup-problem");
  const settings = { live, house, language: form.language.value, scene: form.scene.value, goal: form.goal.value, hidden: Number(form.hidden.value), limit: Number(form.limit.value), tests: Number(form.tests.value), seed: Number(form.seed.value) || newSeed(),
    voice: live ? 0 : repeat ? repeat.voice || 0 : Number(form.pretend.value) || 1, wanted: aim(), notes: repeat ? repeat.notes || "" : form.learn.checked ? Learn.text() : "", repeated: Boolean(repeat) };
  // Ideas about the service run on their own, or after the voice test.
  const service = (!house || Server.may().team) && (form.goal.value === "api" || (repeat ? repeat.queue : Hypotheses.count()));
  Object.assign(settings, { owner: form.owner.checked, share: form.share.checked, queue: repeat?.queue || (service ? Hypotheses.queueText(Number(form.rounds.value)) : "") });
  repeat = null;
  begin({ id: `run-${Date.now()}`, created: Date.now(), settings, events: [] }, false);
  form.seed.value = newSeed();
  worker.postMessage({ type: "loop", ...settings, key: sarvamKey(), key2: live && service ? form.key2.value.trim() : "", ideas: live && service ? form.ideas.value.trim() : "", settings: voiceSettings() });
  goTo(1, false);
  location.hash = "run";
};

// The run

const PHASES = [["recall", "Recall", "Test old lessons"], ["search", "Search", "Look for faults"], ["repeat", "Repeat", "Is it real?"], ["explain", "Explain", "Find the cause"], ["predict", "Predict", "Test the cause"], ["service", "Service", "Test the rules"], ["people", "Ask people", "Do they hear it?"]];
const SERVICES = { speak: "The voice", hear: "Saaras", judge: "Prism", write: "Sarvam 105B" };
const MODELS = [["write", "Sarvam 105B", "plans"], ["speak", "The voice", "speaks"], ["hear", "Saaras v4", "listens"], ["judge", "Prism", "judges"]];

function begin(run, replay) {
  state = { run, replay, going: !replay, calls: {}, cases: [], memory: [], cut: false, phase: "", dig: {}, meta: {}, group: "", causes: 0, asked: [], refused: 0 };
  for (const id of ["findings", "recalled", "feed", "map", "cover-list", "trace", "api-checks"]) $(id).replaceChildren();
  $("api-panel").hidden = $("run-note").hidden = $("run-store").hidden = true;
  $("p-causes").replaceChildren(make("p", { className: "empty", textContent: "When a fault keeps coming back, the rival causes appear here." }));
  $("tests").querySelectorAll("tbody").forEach(body => body.remove());
  $("n-tests").textContent = $("n-causes").textContent = $("n-findings").textContent = "";
  $("run-title").textContent = "Starting…";
  $("run-kind").textContent = $("now").textContent = "";
  $("nav-run").hidden = false;
  $("nav-run-name").textContent = replay ? "Open run" : "Current run";
  $("stop").hidden = replay;
  $("same-again").hidden = !replay;
  $("covers").hidden = true;
  problem("run-problem");
  tab($("t-findings"));
  Evidence.reset();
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
  const run = state.run, save = () => { run.debug = Debug.since(run.created); return Store.putRun(run); }, store = () => save().catch(error => problem("run-problem", `This run could not be stored: ${error.message}`));
  if (now) return store();
  keeping = setTimeout(store, 1500);
}

// The run is over: keep it here, and send it to the team's store if this device does that.
function ended() { const run = state.run; keep(true).then(() => { Vault.auto(run); Vault.show(run.id); }); }

function draw() {
  const first = state.cases.filter(test => test.stage === "look").flatMap(test => test.clips), wrong = first.filter(clip => clip.bad).length, held = state.memory.filter(box => box?.entry.held).length, limit = state.run.settings?.limit;
  const at = PHASES.findIndex(([id]) => id === state.phase), learns = state.meta.book != null || state.dig.recall;
  const only = state.meta.goal === "api", rules = Object.values(state.checks || {}), judged = rules.filter(row => row.status !== "waiting").length;
  if (rules.length) state.dig.service = `${judged} of ${rules.length} done`;
  const over = state.going ? "" : state.meta.goal && state.cut ? "Not reached" : state.meta.goal ? "Not needed" : "";
  $("loop").replaceChildren(...PHASES.filter(([id]) => only ? id === "service" : id === "recall" ? learns : id !== "service" || rules.length || state.run.settings?.queue).map(([id, name, what]) => {
    const on = state.going && id === state.phase, done = state.dig[id] || (id === "search" && state.round && `${many(state.round, "round")}`);
    const node = make("li", { className: on ? "on" : done ? "past" : "" }, make("i", {}, icon({ search: "limits", recall: "learn", service: "chart" }[id] || id)), make("b", { textContent: name }), make("span", { textContent: done || (id === "recall" && state.round ? "No lessons yet" : over || what) }));
    if (on) node.setAttribute("aria-current", "step");
    return node;
  }));
  $("gauges").replaceChildren(...facts([["Clips made", String(state.made || 0)], ["First tries wrong", first.length ? `${wrong} of ${first.length}` : "None yet"], ["Faults explained", String(held)], ["Spent", state.meta.live ? `${rupees(state.spent)}${limit ? ` of ₹${limit}` : ""}` : "Free"]]));
  $("models").replaceChildren(...facts(MODELS.map(([id, name, does]) => [state.meta.live === false ? `Stand-in for ${id === "speak" ? "the voice" : name}, ${does}` : `${id === "speak" && state.meta.model ? modelName(state.meta.model) : name} ${does}`, many(state.calls[id] || 0, "call")])));
  const found = $("findings").querySelectorAll(".finding").length;
  $("n-findings").textContent = found || "";
  $("no-findings").hidden = found > 0 || !state.going;
  $("no-findings").textContent = "Nothing proven yet. A fault appears here once it keeps coming back.";
}

// One mark for every take. A taller mark is worse, so it reads without colour too.
function trace(data) {
  const marks = data.clips.map((clip, n) => {
    const mood = clip.bad ? "bad" : clip.doubt ? "off" : "ok";
    const node = make("i", { className: mood, title: `${spokenAs(data.point)}, take ${n + 1}: ${{ bad: "wrong", off: "not sure", ok: "correct" }[mood]}` });
    node.dataset.go = `test/${data.id}/${n}`;
    return node;
  });
  $("trace").append(make("span", { className: data.stage === "look" ? "" : "dug" }, marks));
  const all = state.cases.flatMap(test => test.clips), bad = all.filter(clip => clip.bad).length, unsure = all.filter(clip => !clip.bad && clip.doubt).length;
  $("trace").setAttribute("aria-label", `${many(all.length, "take")}: ${bad} wrong, ${unsure} not sure, ${all.length - bad - unsure} correct. The Tests table below lists them.`);
}
$("trace").onclick = event => { if (event.target.dataset.go) location.hash = event.target.dataset.go; };

let waiting = false;
function redraw() {
  if (waiting || !state) return;
  waiting = true;
  requestAnimationFrame(() => { waiting = false; draw(); });
}
const say = text => { $("now").textContent = text; };

function feed(who, text, mood = "") {
  const list = $("feed"), atEnd = list.scrollHeight - list.scrollTop - list.clientHeight < 60;
  list.append(make("li", { className: mood }, make("b", { className: "who" + (/^(Code|The agent)$/.test(who) ? "" : " model"), textContent: who }), make("span", { textContent: text })));
  if (atEnd) list.scrollTop = list.scrollHeight;
}

const STAGE = { recall: () => "Lessons from earlier runs", look: data => `Round ${data.round}`, again: () => "Again, with fresh takes", test: () => "Telling the causes apart", proof: () => "Testing the prediction on new messages" };
const wrongIn = data => data.clips.filter(clip => clip.bad).length;

function addCase(data) {
  const title = STAGE[data.stage](data), group = title + (data.check || "");
  if (state.group !== group) {
    state.group = group;
    state.body = make("tbody", {}, make("tr", { className: "group" }, make("td", { colSpan: 3 }, title, make("small", { textContent: data.stage === "look" ? (data.by === "code" ? "planned by code" : "planned by Sarvam 105B") : data.check ? fault(data.check) : "" }))));
    $("tests").append(state.body);
  }
  data.plan = state.asked.length - 1;
  state.cases.push(data);
  trace(data);
  $("n-tests").textContent = state.cases.length;
  const first = data.clips.find(clip => clip.bad) || data.clips.find(clip => clip.doubt) || data.clips[0], wrong = wrongIn(data), unsure = !wrong && data.clips.some(clip => clip.doubt);
  if (!first) return;
  const link = `#test/${data.id}/${data.clips.indexOf(first)}`;
  const row = make("tr", { className: "row" + (wrong ? " bad" : "") }, make("td", {}, make("a", { href: link, className: "clamp", textContent: first.text }), make("small", { className: "clamp", textContent: first.english })),
    make("td", {}, spokenAs(data.point), make("small", { textContent: alsoAs(data.point) })),
    make("td", {}, make("span", { className: "tag" + (wrong ? " bad" : unsure ? " off" : ""), textContent: wrong ? `${wrong} of ${data.clips.length} wrong` : unsure ? "Not sure" : "Correct" }), ["proof", "recall"].includes(data.stage) && make("small", { textContent: data.right ? "As predicted" : "Not as predicted" })));
  row.onclick = event => { if (event.target.tagName !== "A") location.hash = link; };
  state.body.append(row);
}

function drawCauses(data) {
  state.causeBox.replaceChildren(make("b", { textContent: fault(state.check) }), make("small", { textContent: `Attempt ${data.round} to explain it. The share shows how likely each cause is after the tests so far.` }),
    ...data.ideas.map((idea, n) => make("div", { className: "cause " + idea.state }, make("span", { textContent: idea.says }), make("small", { textContent: `${{ open: percent(data.beliefs[n]), wrong: "Ruled out", survived: "Survived" }[idea.state]}. ${idea.when ? "Suggested by " + idea.by : "Always included"}` }), bar(data.beliefs[n]))));
}
const bar = share => { const fill = make("div"); fill.style.width = `${Math.max(0, Math.min(1, share)) * 100}%`; return make("div", { className: "track" }, fill); };

function drawMap(map) {
  const feelings = state.meta.goal === "feelings", columns = Object.keys(Object.values(map)[0]), first = Object.keys(map)[0], typed = first === "ordinary", push = first in about.kinds;
  const head = c => feelings ? `${cap(c)} message` : typed ? (c === "plain" ? "Plain message" : `App asks for ${c}`) : push ? styleName(c) : cap(NUMBERS[c]);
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
const drawFeelings = table => covers("Did each feeling come through?", Object.entries(table).map(([style, [takes, yes, no, unsure, like]]) => [styleName(style), `Yes in ${yes}, no in ${no}, not sure in ${unsure}${like ? `. It moves much like ${like}, so the two may be hard to tell apart` : ""}`, takes, no, "Missing"]));
const drawKinds = table => covers(state.meta.goal === "details" ? "Details we tried" : "How hard we pushed", Object.entries(table).map(([kind, [takes, bad]]) => [about.kinds[kind].title, about.kinds[kind].asks, takes, bad, "Went wrong"]));

// Findings

// Prism forecasts the same messages. Older saved runs have no forecast.
const rivals = guess => guess ? `${guess.by[0].toUpperCase()}${guess.by.slice(1)} forecast the same messages without seeing our rule, and got ${guess.prism} of ${guess.of}. The same guess for every message gets ${guess.simple}.` : "";
const level = (text, kind) => make("li", { className: kind, textContent: text });
function finding(entry, index) {
  const heard = state.run.heard?.[index];
  const sure = make("ul", { className: "levels", ariaLabel: "How sure we are" }, level("Keeps coming back", "yes"), level(entry.held ? "Predicted correctly" : "Prediction failed", entry.held ? "yes" : "no"), heard ? level(heard.text, heard.good ? "yes" : "no") : level("Not heard by people yet", ""));
  const more = make("div", { className: "ask", hidden: true }), short = make("div", { className: "short" }), box = { entry, levels: sure, more, short };
  const example = state.cases.find(test => test.stage === "proof" && test.check === entry.check && test.fails && wrongIn(test)) || state.cases.find(test => test.check === entry.check && wrongIn(test));
  const actions = make("div", { className: "do" }, example && button("See the evidence", () => { location.hash = `test/${example.id}/${example.clips.findIndex(clip => clip.bad)}`; }));
  if (!state.replay && entry.held) {
    actions.append(button("Ask people to listen", () => busyOn(box, "loop_pack", { index })), button("Check it again", () => busyOn(box, "loop_again", { index, repaired: false })));
    if (state.meta.goal === "customer") actions.append(button("Try it with the text cleaned", () => busyOn(box, "loop_again", { index, repaired: true })));
    else if (!state.meta.live) actions.append(button("Check a repaired voice", () => busyOn(box, "loop_again", { index, repaired: true })));
  }
  const risky = entry.rows.filter(row => row.fails), bad = risky.reduce((sum, row) => sum + row.failed, 0), all = risky.reduce((sum, row) => sum + row.made, 0);
  $("findings").append(make("article", { className: "sheet finding" + (entry.held ? "" : " open") }, make("p", { className: "tag" + (entry.held ? " bad" : " off"), textContent: entry.held ? "Fault explained" : "Cause still unknown" }), make("h2", { textContent: fault(entry.check) }),
    make("p", { textContent: entry.held ? `${entry.says}. ${bad} of ${all} takes went wrong there, on messages the agent had not used before.` : `We thought: ${entry.says.toLowerCase()}. It did not hold on new messages.${state.meta.book != null ? " The notebook keeps the question open for later runs." : ""}` }), short, sure, actions, more,
    make("details", {}, make("summary", { textContent: "How we know" }), entry.ears && make("p", { textContent: "Only the speech recogniser and Prism say so, and one misheard word is enough for that. Ask people to listen before you report it." }), make("p", { textContent: `Before recording new messages, the agent wrote down which would go wrong, and sealed it as ${entry.rule.fingerprint.slice(0, 16)}…. ${entry.rule.least ? ` "Goes wrong" meant at least ${entry.rule.least} of ${entry.rule.takes} takes.` : ""} It was right about ${entry.right} of ${entry.of}. Cause suggested by ${entry.by}.` }), entry.forecast && make("p", { textContent: rivals(entry.forecast) }))));
  if (entry.shortest) drawShort(box, entry.shortest);
  state.memory[index] = box;
}
function drawShort(box, short) { box.short.replaceChildren(make("span", { textContent: "Shortest text that still fails" }), make("code", { textContent: short.text }), make("small", { textContent: `${short.failed} of ${short.takes} takes` })); }
function busyOn(box, type, data) {
  if (state.going || state.waiting) return;
  state.waiting = true;
  $("findings").querySelectorAll(".do button").forEach(node => { node.disabled = true; });
  box.more.hidden = false;
  box.more.replaceChildren("Working on it…");
  worker.postMessage({ type, ...data });
}
function free() { state.waiting = false; $("findings").querySelectorAll(".do button").forEach(node => { node.disabled = false; }); }

// Clips the machine could not decide about can go to people who are somewhere else.
function offerUnsure() {
  const count = new Set(state.cases.flatMap(test => test.clips).filter(clip => clip.doubt).map(clip => clip.clip)).size, box = $("ask-unsure");
  box.hidden = !count || state.replay || state.cut;
  if (box.hidden) return;
  box.replaceChildren(make("p", { textContent: `The machine could not decide about ${many(count, "clip")}. People can, in a blind test that mixes them with clips it was sure of.` }),
    button("Ask people about these", () => { state.waiting = true; box.replaceChildren("Working on it…"); worker.postMessage({ type: "loop_pack", index: -1 }); }));
}

function askPeople(box, data) {
  const link = base + "listen.html", votes = make("input", { type: "file", multiple: true, accept: ".json,application/json" }), out = make("div");
  votes.onchange = async () => { state.voting = { index: data.index, out }; worker.postMessage({ type: "pack_results", key: data.key, votes: await Promise.all([...votes.files].map(file => file.text())) }); };
  box.more.replaceChildren(make("b", { textContent: `A blind test with ${data.pairs} short questions is ready` }), make("ol", {},
    make("li", {}, button("Save the listening file", () => saveFile(data.pack, `listening-test-${data.id}.json`)), " Send it to two or more people who speak the language."),
    make("li", {}, "Send them this link to open it: ", make("a", { href: link, textContent: link, target: "_blank", rel: "noopener" })),
    make("li", {}, make("label", {}, "Add the answers they send back ", votes))), button("Save the answer key", () => saveFile(data.key, `ANSWER-KEY-${data.id}.json`)), out);
}

const steps = {
  start(data) {
    state.meta = data;
    $("ask-unsure").hidden = true;
    $("run-title").textContent = `${GOALS[data.goal] || "Run"}, ${data.language}`;
    const number = state.run.settings?.voice;
    $("run-kind").replaceChildren(make("span", { className: "tag" + (data.live ? "" : " off"), textContent: data.live ? modelName(data.model) : "Simulation" }), data.live ? ` ${data.scene}` : ` ${number ? `Pretend voice ${number}` : "A pretend voice"} with faults we planted. ${data.scene}`);
    say(data.live ? "Sarvam 105B is writing messages…" : "Getting messages ready…");
  },
  busy(data) { state.calls = data.calls; state.busy = data.role; },
  asked(data) { state.asked.push(data); },
  log(data) { if (/^Turned down (\d+)/.test(data.text)) state.refused += Number(RegExp.$1); feed(data.who === "code" ? "Code" : data.who, data.text); },
  threats(data) { drawThreats(Object.fromEntries(data.threats.map(kind => [kind, [0, 0, 0, 0]]))); },
  kinds(data) { drawKinds(Object.fromEntries(data.kinds.map(kind => [kind, [0, 0]]))); },
  written(data) { feed(data.messages[0]?.by || "Code", `${data.messages.length} messages to test with. ${data.held} more are kept back, so a prediction can be tested on something new.`); },
  stage(data) {
    state.phase = { recall: "recall", learn: "search", notice: "search", guess: "explain", lock: "predict", prove: "predict", service: "service" }[data.stage] || state.phase;
    if (data.stage === "recall") say("Checking what earlier runs learned…");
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
    if (data.back) { state.phase = "repeat"; say(`${fault(data.check)}. Working out why…`); }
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
  settled(data) { drawCauses(data); const best = data.ideas.find(idea => idea.state === "survived"); feed("The agent", best ? `Only one cause fits every result: ${best.says.replace("It happens with ", "")}.` : data.ideas.some(idea => idea.when && idea.state === "open") ? "Not settled yet. More rival causes to test." : "None of those causes fits. Trying new ones.", best ? "good" : ""); },
  checks(data) {
    $("api-panel").hidden = false;
    const added = Object.fromEntries(data.checks.map(check => [check.id, drawCheck(check, { status: "waiting" })]));
    state.checks = { ...(data.more ? state.checks : {}), ...added };
    if (data.more) { if (data.checks.length) feed("The agent", `Round ${data.round}: ${data.checks.length} new checks queued, written by ${data.checks[0].needs}.${data.round > 1 ? " They follow up on what the last round found." : ""}`); $("api-checks").append(...Object.values(added).map(row => row.node)); }
    else $("api-checks").replaceChildren(...Object.values(state.checks).map(row => row.node));
    state.phase = "service";
    say("Testing the ideas about the service…");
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
    const often = data.everywhere && `It happens in about ${percent(data.everywhere)} of takes, whatever the setting${data.ears ? ". One misheard word is enough for this, so people should listen first" : ""}`;
    feed("The agent", `${fault(data.check)}: ${often ? `${often[0].toLowerCase()}${often.slice(1)}` : "no cause explains it"}.`);
    $("findings").append(make("article", { className: "sheet finding open" }, make("p", { className: "tag off", textContent: often ? "Happens everywhere" : "Cause still unknown" }), make("h2", { textContent: fault(data.check) }), make("p", { textContent: often ? `${often}.` : `It kept coming back with: ${spokenAs(data.point).toLowerCase()}, ${alsoAs(data.point).toLowerCase()}. We could not work out the cause.` })));
  },
  locked(data) { state.dig.predict = "Sealed"; say("Checking the prediction on new messages…"); feed("The agent", `Wrote down what will happen to ${data.rule.tests.length} new messages, and sealed it before recording.${data.rule.least ? ` "Goes wrong" means at least ${data.rule.least} of ${data.rule.takes} takes, because this fault strikes in about ${percent(data.rule.rate)} of them.` : ""}`); },
  forecast(data) { if (data.forecast) feed(data.forecast.by === "Prism" ? "Prism" : "Stand-in for Prism", "Made its own forecast for the same messages, sealed before recording. It saw our results, and not our rule."); },
  proof(data) { state.dig.predict = `${data.number} of ${data.of}`; },
  remember(data) {
    state.dig.predict = `${data.entry.right} of ${data.entry.of} right`;
    feed("The agent", data.entry.held ? `The prediction held: ${data.entry.right} of ${data.entry.of} right.` : `The prediction failed: only ${data.entry.right} of ${data.entry.of} right.`, data.entry.held ? "good" : "hot");
    finding(data.entry, state.memory.length);
  },
  recall(data) {
    const seen = state.recalled ||= []; seen.push(data.held);
    state.dig.recall = `${seen.filter(Boolean).length} of ${seen.length} still happen`;
    const word = data.held ? "Still happens" : data.state === "retired" ? "No longer true, so it is retired" : "Not seen this time";
    if (seen.length === 1) $("recalled").replaceChildren(make("section", { className: "sheet" }, make("h2", { textContent: "From earlier runs" }), make("ul", { className: "plain-list" })));
    $("recalled").querySelector("ul").append(make("li", {}, make("span", { className: "tag" + (data.held ? " bad" : " off"), textContent: word }), make("span", { textContent: `${fault(data.lesson.check)}. ${data.lesson.says}. ` }), make("small", { textContent: `${data.failed} of ${data.takes} takes went wrong` })));
    feed("Notebook", `${data.lesson.says}: ${word.toLowerCase()}.`, data.held ? "good" : "");
  },
  lesson(data) { feed("Notebook", `New lesson: ${data.lesson.says.replace("It happens with ", "")}. Later runs will start from this.`, "good"); },
  notes(data) { if (!state.replay && !state.run.settings.repeated) Learn.save(data.notes); },
  shortest(data) { const box = state.memory[data.index]; box.entry.shortest = data; drawShort(box, data); },
  done(data) {
    state.going = false;
    state.phase = "";
    state.calls = data.calls || state.calls;
    state.cut = ["refused", "clip limit", "spending limit", "key refused"].includes(data.why);
    if (state.meta.goal === "api") {
      const counts = {}, results = Object.values(state.checks || {}).map(row => row.status);
      results.forEach(status => counts[status] = (counts[status] || 0) + 1);
      if (!results.length) say("Finished, but nothing ran. Every new idea was a repeat of an earlier check or was dropped. The log has the reasons.");
      else say(`Finished. ${counts.broke || 0} broke, ${counts.held || 0} held, ${(counts.noted || 0) + (counts.unclear || 0)} not clear-cut, ${counts.skipped || 0} not run.${data.why === "spending limit" ? " It reached your spending limit before trying everything." : ""}`);
      if (!data.live) $("findings").prepend(make("article", { className: "card calm" }, make("p", { textContent: data.hidden.length ? `This was a simulation. What we hid: ${data.hidden.join(". ")}.` : "This was a simulation. We hid nothing." })));
      $("stop").hidden = true;
      $("same-again").hidden = false;
      if (!state.replay) { state.run.ended = Date.now(); state.run.calls = state.calls; ended(); setupReady(); Hypotheses.refresh(); }
      return;
    }
    if (data.why === "refused") {
      const no = data.refusal || {}, who = SERVICES[no.service] || "Sarvam";
      const some = state.cases.some(test => test.clips.length);
      say(`Stopped. ${who} ${no.status ? "refused" : "did not answer"} ${some ? "request after request, so the test could not go on" : "any request, so nothing was tested"}.`);
      problem("run-problem", `${no.status ? `It answered ${no.status}${no.says ? `: ${no.says}` : ""}.` : "No answer came back. Check your connection."} ${no.status && no.service === "speak" ? "Check the model and the speakers in Settings. " : ""}This is not a result about the voice.`);
      feed("The agent", "Stopped, because request after request was refused.", "hot");
    }
    const held = data.memory.filter(entry => entry.held).length, open = data.memory.length - held + data.unexplained.length;
    const early = { "clip limit": "It reached its clip limit before trying everything.", "spending limit": "It reached your spending limit before trying everything." }[data.why];
    const unsure = new Set(state.cases.flatMap(test => test.clips).filter(clip => clip.doubt).map(clip => clip.clip)).size;
    const clips = state.cases.reduce((sum, test) => sum + test.clips.length, 0), rulesBroke = Object.values(state.checks || {}).filter(row => row.status === "broke").length, rulesRan = Object.values(state.checks || {}).filter(row => row.status !== "skipped" && row.status !== "waiting").length;
    if (data.why !== "refused") say([held || open ? `Finished. ${held ? `${many(held, "fault")} explained` : ""}${held && open ? ", " : ""}${open ? `${many(open, "fault")} not explained` : ""}.` : clips ? "Finished. Nothing kept going wrong, so there was nothing to repeat or explain." : "Finished, but no clip could be judged. The log has the reasons.", rulesRan && `Service: ${rulesBroke} of ${many(rulesRan, "idea")} broke.`, unsure && `The machine could not decide about ${many(unsure, "clip")}, so a person has to listen.`, early].filter(Boolean).join(" "));
    if (held) state.dig.people = "Your turn";
    if (!$("p-listen").hidden) Evidence.list();
    offerUnsure();
    if (!held && !open && clips && data.why !== "refused") $("findings").prepend(make("article", { className: "sheet" }, make("h2", { textContent: "Nothing new kept coming back" }), make("p", { textContent: `${many(state.made || 0, "clip")} across ${many(state.cases.length, "test")}. This does not prove the voice is safe: faults that happen rarely are easy to miss.` })));
    if (!data.live) $("findings").append(make("p", { className: "note", textContent: data.hidden.length ? `This was a simulation. What we hid: ${data.hidden.join(". ")}.` : "This was a simulation. We hid nothing." }));
    $("stop").hidden = true;
    $("same-again").hidden = false;
    if (!state.replay) { state.run.ended = Date.now(); state.run.calls = state.calls; ended(); setupReady(); }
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
  packed(data) { free(); askPeople(data.index === -1 ? { more: $("ask-unsure") } : state.memory[data.index], data); },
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
    if (result.status !== "waiting") {
      const item = { ...check, ...result }, box = make("div", { className: "trail" });
      Trail.draw(box, item, state.run.id);
      box.append(button("Download all evidence", () => Trail.save(item, state.run.id), { className: "plain" }));
      body.append(box);
    }
  };
  return { node, status: result.status };
}

function handle(data) {
  if (!state) return;
  if (data.made != null) Object.assign(state, { made: data.made, spent: data.spent });
  if (!state.replay && !["busy", "packed", "rechecked", "notes"].includes(data.kind)) { state.run.events.push(data); if (["case", "check"].includes(data.kind)) keep(); }
  if (data.map && Object.keys(data.map).length) drawMap(data.map);
  if (data.threats && !Array.isArray(data.threats)) drawThreats(data.threats);
  if (data.kinds && !Array.isArray(data.kinds)) drawKinds(data.kinds);
  if (data.feelings) drawFeelings(data.feelings);
  steps[data.kind]?.(data);
  if (!state.replay) redraw();
}

const replies = {
  ready(data) {
    ready = true;
    about = data.about;
    Hypotheses.refresh().then(() => { if (location.hash === "#hypotheses") Board.show(); });
    if (!$("languages").children.length) {
      chips("languages", "language", about.languages, "ta-IN");
      chips("scenes", "scene", about.scenes, "payment");
      Config.restoreChips();
      show();
    }
    goTo(step, false);
  },
  loop: handle,
  // The model turned down the speakers in Settings and listed the ones it knows, so the run uses two of those.
  speakers(data) {
    const field = setup().voice;
    for (const [language, names] of Object.entries(data.all)) {
      // A row may be indented, quoted either way or not at all, and spread over several lines.
      const row = `"${language}" = [${names.map(name => `"${name}"`).join(", ")}]`, old = new RegExp(`^[ \\t]*(["']?)${language}\\1[ \\t]*=[ \\t]*\\[[^\\]]*\\]`, "m");
      const [before, ...after] = field.value.split(/^(?=[ \t]*\[voices\.new\.speakers\])/m), part = after.join("");
      const end = part.search(/\n[ \t]*\[(?!voices\.new\.speakers\])/), own = end < 0 ? part : part.slice(0, end), rest = end < 0 ? "" : part.slice(end);
      field.value = !part ? `${before.trimEnd()}\n\n[voices.new.speakers]\n${row}\n` : before + (old.test(own) ? own.replace(old, () => row) : own.replace(/\[voices\.new\.speakers\]/, head => `${head}\n${row}`)) + rest;
    }
    Config.keep();
    describeVoice();
    $("run-note").hidden = false;
    $("run-note").textContent = `Fixed, and the test is running normally. The speakers in Settings belonged to another model, so we changed them to ones this model knows, in every language. This run uses ${data.speakers.join(" and ")}.`;
  },
  focus(data) { planned(data.card); },
  focus_failed(data) { $("focus-go").disabled = false; problem("focus-problem", data.text); },
  notebook(data) { Learn.opened(data); },
  notebook_failed(data) { problem("notes-problem", data.text); },
  compare(data) { Learn.compared(data); },
  compared(data) { comparing = false; setupReady(); Learn.finished(data); },
  compare_failed(data) { comparing = false; setupReady(); $("compare-out").replaceChildren(make("p", { className: "problem", textContent: data.text })); },
  sound(data) { if (state) Store.putSound(state.run.id, data.name, data.bytes).then(() => Evidence.kept(data.name)).catch(() => problem("run-problem", "A clip could not be stored. This browser may be out of space.")); },
  proof_clip(data) { Steps.clip(data.bytes); },
  picture(data) { Steps.picture(data); },
  redone(data) { Steps.redone(data); },
  step_failed(data) { Steps.failed(data.text); },
  pack_results(data) {
    if (data.verdict === "judged") {
      state.voting.out.replaceChildren(...data.says.map(text => make("p", { textContent: text })));
      state.run.unsureHeard = data.says;
      keep(true);
      return;
    }
    const { index, out } = state.voting, good = data.verdict === "heard";
    const words = { heard: "People heard it", "not heard": "People did not hear it", "listeners disagree": "The listeners disagree", "too few pairs": "Too few pairs to decide", "not enough listeners": "Not enough careful listeners" }[data.verdict];
    out.replaceChildren(make("p", {}, make("b", { textContent: `${words}. ` }), data.people.map(row => `${row.listener} picked the wrong clip in ${row.heard} of ${row.pairs} pairs${row.counts ? "" : `, but got only ${row.known} of ${row.known_of} checks right, so this does not count`}`).join(". ") + "."),
      data.written_says && make("p", { textContent: data.written_says }));
    if (["heard", "not heard"].includes(data.verdict)) {
      (state.run.heard ||= {})[index] = { text: good ? "Heard by people" : "People did not hear it", good, people: data.people, written: data.written_says };
      state.memory[index].levels.lastChild.replaceWith(level(state.run.heard[index].text, good ? "yes" : "no"));
      keep(true);
    }
  },
  proof_failed(data) { state?.voting?.out.replaceChildren(make("p", { className: "problem", textContent: data.text })); },
  loop_failed(data) {
    if (data.during !== "loop") { free(); offerUnsure(); return problem("run-problem", data.text); }
    state.going = false;
    setupReady();
    if (!state.cases.length && !state.run.events.some(event => event.kind === "check")) { state = null; $("nav-run").hidden = true; goTo(3, false); location.hash = "new"; return problem("setup-problem", data.text); }
    problem("run-problem", data.text);
    say("The run stopped early.");
    $("stop").hidden = true;
    ended();
    draw();
  },
  calibrated(data) { Trail.calibrated(data); },
  calibrate_failed(data) { Trail.calibrated(data); },
  checked(data) { Config.checked(data); },
  scouted(data) { Hypotheses.scouted(data); },
  scout_failed(data) { Hypotheses.scoutFailed(data.text); },
  failed(data) { problem("setup-problem", data.text); $("go").textContent = "The page could not load"; $("engine-state").dataset.is = "failed"; $("engine-text").textContent = "Did not load"; },
};

$("stop").onclick = () => {
  state.going = false;
  state.cut = true;
  $("stop").hidden = true;
  $("same-again").hidden = false;
  say("You stopped this run. What it did so far is kept.");
  worker.terminate();
  ready = false;
  $("findings").querySelectorAll(".do button:not(:first-child)").forEach(node => node.remove());
  ended();
  draw();
  setupReady();
  boot();
};
$("same-again").onclick = () => {
  const old = state.run.settings, form = setup();
  if (!old) return;
  for (const name of ["goal", "language", "scene"]) form[name].value = old[name];
  form.mode.value = !old.live ? "sim" : old.house && Server.may().tests ? "house" : "live";
  for (const name of ["hidden", "limit", "tests", "seed"]) form[name].value = old[name];
  if (old.voice) form.pretend.value = old.voice;
  plan = null;
  drawPlan();
  repeat = { notes: old.notes, wanted: old.wanted, voice: old.voice, queue: old.queue };
  goTo(3);
  location.hash = "new";
};

function tab(chosen) {
  for (const node of document.querySelectorAll("[role=tab]")) {
    const on = node === chosen;
    node.setAttribute("aria-selected", on);
    node.tabIndex = on ? 0 : -1;
    $(node.getAttribute("aria-controls")).hidden = !on;
  }
  if (chosen.id === "t-listen") Evidence.list();
}
const tabs = [...document.querySelectorAll("[role=tab]")];
tabs.forEach((node, index) => {
  node.onclick = () => tab(node);
  node.onkeydown = event => { const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key]; if (step) { const next = tabs[(index + step + tabs.length) % tabs.length]; next.focus(); tab(next); } };
});
$("only-wrong").onchange = event => $("tests").classList.toggle("wrong-only", event.target.checked);
addEventListener("DOMContentLoaded", () => { Server.check(); Vault.isOpen().then(Server.show); Config.wire(); Config.init(); goTo(1, false); show(); ownVoice(); boot().catch(error => replies.failed({ text: String(error.message || error) })); });
