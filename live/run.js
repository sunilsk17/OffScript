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
// Draws a sound of a run. One that still has to come from the team's store says so, and is drawn when it is here.
async function drawSound(run, name, draw) {
  const bytes = () => name ? Store.sound(run, name).catch(() => null) : null;
  if (!name || !Store.isLate(run, name)) return draw(await bytes());
  const box = make("div", {}, make("p", { className: "soft", role: "status", textContent: "Loading the sound…" }));
  bytes().then(sound => box.replaceChildren(draw(sound)));
  return box;
}
const button = (text, onclick, props = {}) => make("button", { type: "button", textContent: text, onclick, ...props });

const NUMBERS = { exact: "detailed amount", round: "amount ending in 00", small: "amount under 100" };
const GOALS = { limits: "Wild limits", feelings: "Feelings", details: "Dates and details", customer: "Security", mistakes: "Everyday messages", mirror: "Mirror tests", pairs: "Same thing, two ways", strain: "Breaking point", sweep: "Everyday messages", api: "Listed checks", all: "Everything" };
const cap = text => text[0].toUpperCase() + text.slice(1);
const styleName = style => style === "plain" ? "Plain" : cap(style);
const amountAs = (part, value) => about.amounts?.[part]?.[value]?.replace("an amount ", "") || String(value).replace(/^ends /, "ending in ");
const onlyLanguage = p => Object.keys(p).every(name => name === "language");      // the easy amount that checks a language first
const spokenAs = p => p.ending ? `An amount ${amountAs("ending", p.ending)}` : onlyLanguage(p) ? "An easy amount" : p.text ? (about.threats[p.text]?.typed || "Ordinary name") : p.push ? (about.kinds[p.push]?.title || p.push) : NUMBERS[p.number] ? cap(NUMBERS[p.number]) : p.style ? `Asked for ${p.style}` : "";
const alsoAs = p => [inOther(p), p.language && `in ${languageName(p.language)}`].filter(Boolean).join(", ");
const languageName = code => about.languages?.[code] || code;
const inOther = p => p.ending ? amountAs("size", p.size) : onlyLanguage(p) ? "" : !p.text && !p.push && !p.number ? `${p.speaker} speaker, ${p.length} message` : p.text ? `${p.app === "plain" ? "plain message" : `app asks for ${p.app}`}, ${p.speaker} speaker` : `${styleName(p.push === "switch" ? "two feelings" : p.style)}, ${p.speaker} speaker${p.length ? `, ${p.length} message` : ""}`;
const FAULTS = [[/^sounds different from its twin$/, "Says the same message differently when it is written another way"], [/^the amount is lost in noise/, "The amount gets lost in noise sooner than usual"], [/^the amount is lost on a phone/, "The amount gets lost on a phone line"], [/^customer text changed the tone$/, "Customer text takes over the tone"], [/^customer text switched off/, "Customer text switches off the feeling"], [/^tone is unclear$/, "The tone is unclear"], [/^feeling is missing$/, "The feeling is missing"], [/^feeling goes the wrong way$/, "The feeling goes the wrong way"], [/^fact:date/, "Reads the date wrong"], [/^fact:time of day/, "Leaves out whether a time is morning or evening"], [/^fact:time/, "Reads the time wrong"], [/^fact:minus/, "Loses the minus"], [/^fact:number/, "Says a different number"], [/^fact:(lower|upper)/, "Says a different range"], [/^fact:code/, "Says the wrong code"], [/^fact:not/, "Loses the “not”"], [/^fact:/, "Says a different amount"],
  [/^loop$/, "Repeats itself over and over"], [/^cut ending$/, "Gets cut off at the end"], [/^lost words$/, "Loses words"], [/^changed words$/, "Changes words"], [/^added words$|^extra words$/, "Adds words"], [/^different meaning$/, "Changes the meaning"], [/^direction read aloud$/, "Reads a direction aloud"], [/^no speech$/, "Says nothing"],
  [/^audio out of proportion$/, "Audio far longer than the text"], [/^limit not enforced$/, "Text over the length limit is accepted"]];
const PAIR = /^sounds different from its twin \((.+)\)$/;      // the name of the idea it is about
const fault = check => PAIR.test(check || "") ? `Not said like the plain way of writing it: ${check.match(PAIR)[1]}` : FAULTS.find(([shape]) => shape.test(check))?.[1] || cap(check || "a mistake");      // runs stored before 28 December can lack the name

// Models anyone can use. Any other name stays off the screen, so a screenshot cannot give it away.
const KNOWN = { "bulbul:v4-pro": "Bulbul v4 Pro", "bulbul:v4-flash": "Bulbul v4 Flash", "bulbul:v3": "Bulbul v3", "practice-new": "Pretend voice" };
const modelName = id => KNOWN[id] || "Unnamed voice";

// Pages

const VIEWS = ["new", "run", "test", "settings", "findings", "runs", "shared", "learning", "analytics", "report", "debug"];
function show() {
  const [name, ...rest] = (location.hash.slice(1) || "new").split("/");
  if (name === "shared" && rest[0]) Server.enter(rest[0]);      // the secret link
  if (name === "team" && rest[0]) { Server.join(rest[0]); return show(); }
  if (name === "open" && rest[0] && ready) return void Insight.open(rest.join("/"));      // a link to one saved run
  const view = name === "check" && state ? "test" : VIEWS.includes(name) && (state || !["run", "test"].includes(name)) ? name : "new";
  for (const id of VIEWS) $("view-" + id).hidden = id !== view;
  document.querySelectorAll(".side a").forEach(link => link.getAttribute("href") === "#" + (view === "test" ? "run" : view) ? link.setAttribute("aria-current", "page") : link.removeAttribute("aria-current"));
  if (view !== "test") Steps.stop();
  if (view === "test") name === "check" ? Steps.openCheck(...rest) : Steps.open(...rest);
  if (view === "new") { Insight.home(); Hypotheses.refresh(); }
  if (view === "settings") Config.show();
  if (view === "findings") Insight.findings();
  if (view === "runs") Insight.runs();
  if (view === "analytics") Analytics.open(rest[0]);
  if (view === "report") Dossier.open();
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
  drawSpeakers();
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
  const privateFiles = await Vault.privatePack().catch(() => ({}));
  worker.postMessage({ type: "load", base, pyodide: PYODIDE, private: privateFiles });
}

// Setting up. Everything is on one page.

let plan = null, repeat = null;     // repeat: an old run to do again exactly, with the notebook it had
function goTo(part) {
  setupReady();
  setTimeout(() => { $(part).scrollIntoView(); $(part).querySelector("h2").focus({ preventScroll: true }); }, 60);      // after the page has switched, which scrolls to the top
}
// Enter in a box must not start a run, because a real one costs money. Only the button starts it.
document.addEventListener("keydown", event => { if (event.key === "Enter" && event.target.tagName === "INPUT" && event.target.form === $("start")) event.preventDefault(); });

// The speakers in Settings, by language. A row may be indented, quoted either way or not at all, and spread over several lines.
const rowOf = language => new RegExp(`^[ \\t]*(["']?)${language}\\1[ \\t]*=[ \\t]*\\[[^\\]]*\\]`, "m");
function speakerPart(text) {
  const [before, ...after] = text.split(/^(?=[ \t]*\[voices\.new\.speakers\])/m), part = after.join("");
  const end = part.search(/\n[ \t]*\[(?!voices\.new\.speakers\])/);
  return { before, own: end < 0 ? part : part.slice(0, end), rest: end < 0 ? "" : part.slice(end) };
}
function withSpeakers(text, language, names) {
  const row = `"${language}" = [${names.map(name => `"${name}"`).join(", ")}]`, old = rowOf(language), { before, own, rest } = speakerPart(text);
  return !own ? `${before.trimEnd()}\n\n[voices.new.speakers]\n${row}\n` : before + (old.test(own) ? own.replace(old, () => row) : own.replace(/\[voices\.new\.speakers\]/, head => `${head}\n${row}`)) + rest;
}
const speakersOf = language => [...(speakerPart(voiceSettings()).own.match(rowOf(language))?.[0].split("=")[1] || "").matchAll(/["']([^"']+)["']/g)].map(found => found[1]);

const RANDOM = "random", EVERY = "every", any = list => list[Math.floor(Math.random() * list.length)];
// The real voice has named speakers. The pretend voice has a number, and each number has its own faults.
let speakersShown = "";
function drawSpeakers() {
  const form = setup(), live = isReal(), language = form.language?.value;
  if (!language) return;
  const names = live && ![RANDOM, EVERY].includes(language) ? speakersOf(language) : [], now = JSON.stringify([live, names]);
  if (now !== speakersShown) {
    const chosen = form.speaker?.value || Config.saved().speaker || "";
    speakersShown = now;
    chips("speakers", "speaker", { "": live ? "As in Settings" : "The number in More settings", ...Object.fromEntries(names.map(name => [name, name])), [RANDOM]: "Random" }, names.includes(chosen) || chosen === RANDOM ? chosen : "");
  }
  $("speaker-legend").textContent = live ? "Speaker" : "Pretend voice";
  $("speaker-note").textContent = !live ? "Random picks a new pretend voice for every run. Each one has its own faults."
    : `${names.length ? "The speaker you choose does most of the talking. A second one is used to see if a fault follows the speaker." : "Every language has its own speakers."} Random draws two from all the speakers this model has in the language.`;
}
// "All languages" runs every idea in each ticked language. It works for every kind of test.
const allOf = () => setup().language?.value === EVERY, isEvery = () => allOf() || setup().goal?.value === "pairs";      // new ideas always run as a grid, also in one language
const tickLanguages = codes => document.querySelectorAll("#sweep-languages input").forEach(node => { node.checked = codes.includes(node.value); });
const swept = () => { const one = setup().language?.value; return isEvery() && !allOf() ? one === RANDOM ? Object.keys(about.languages) : [one] : [...document.querySelectorAll("#sweep-languages input:checked")].map(node => node.value); };
// Estimates: rupees and seconds a clip, rupees a service idea in one language, clips a proof needs, and clips to learn what a voice sounds like in one language.
const CLIP_COST = 0.12, CLIP_TIME = 3.8, SERVICE_COST = 0.11, PROOF_CLIPS = 48, LEARN_CLIPS = { customer: 15 };
const voiceRows = goal => goal === "feelings" ? about.styles.filter(id => id !== "plain").map(id => [id, `${styleName(id)} sounds ${id === "shout" ? "like shouting" : id === "whisper" ? "like a whisper" : id}`, "Does it change next to the plain take, the way that feeling usually does?"])
  : goal === "mistakes" ? Object.entries(about.cards || {}).map(([id, card]) => [id, card.title, card.asks])
  : goal === "pairs" ? Hypotheses.pairs().map(idea => [idea.id, idea.title, idea.asks])
  : goal === "strain" ? (about.strains || []).map(row => [row.id, row.title, row.asks])
  : goal === "customer" ? Object.entries(about.threats).filter(([id]) => id !== "stop").map(([id, threat]) => [id, threat.title, `${threat.typed}. ${threat.harm}.`])
  : Object.entries(about.kinds).filter(([, kind]) => kind.goal === goal).map(([id, kind]) => [id, kind.title, kind.asks]);
// How big a first pass over all the squares is.
function firstPass() {
  const goal = setup().goal.value;
  return goal !== Suite.ALL ? sizeOf(goal) : Suite.parts().map(sizeOf).reduce((sum, one) => ({ ...sum, ...Object.fromEntries(["ideas", "services", "squares", "clips", "cost", "time"].map(name => [name, sum[name] + one[name]])) }), { ...sizeOf("api"), ideas: 0, services: 0, squares: 0, clips: 0, cost: 0, time: 0 });
}
function sizeOf(goal) {
  const languages = swept().length, voice = goal !== "api", picked = goal === "pairs" ? Hypotheses.chosenPairs().length : voice && plan?.goal === goal ? plan[goal === "feelings" ? "styles" : "kinds"].length : 0, ideas = voice ? picked || voiceRows(goal).length : 0;
  const services = voice || (isHouse() && !Server.may().team) ? 0 : Hypotheses.running(), clips = voice ? languages * (ideas * (["feelings", "mirror", "pairs"].includes(goal) ? 2 : 1) + 1 + (LEARN_CLIPS[goal] || 0)) : 0;
  const listed = services ? Hypotheses.load(swept()) : { squares: 0, clips: 0 };
  return { languages, ideas, services, squares: ideas * languages + listed.squares, clips, cost: clips * CLIP_COST + listed.clips * SERVICE_COST, time: (clips + listed.clips * 2) * CLIP_TIME };
}
function sweepNote() {
  const size = firstPass(), limit = Number(setup().limit.value), live = isReal(), minutes = Math.max(1, Math.round(size.time / 60));
  if (!size.languages) return "Tick at least one language.";
  const what = [size.ideas && many(size.ideas, "idea"), size.services && many(size.services, "listed check")].filter(Boolean).join(" and ");
  if (!what) return "No idea is ticked, so there is nothing to run yet.";
  const said = `${what} in ${many(size.languages, "language")}: ${many(size.squares, "square")}, each tried once. What fails is repeated, tried next in related languages, and explained.`;
  const text = size.services ? " Listed checks keep their own text, usually English. Only the language setting and the speaker change. One written for a single language runs only in that one." : "";
  if (!live) return `${said} Free.${text}`;
  const all = Math.ceil(size.cost), proof = Math.ceil(size.cost + (size.ideas ? PROOF_CLIPS * CLIP_COST : 0));
  return `${said} The first pass costs about ${rupees(all)} and takes about ${many(minutes, "minute")} (estimates).${limit < all ? ` Your ${rupees(limit)} limit covers about ${percent(limit / size.cost)} of it.${all > 50 ? " The highest limit is \u20b950, so untick some languages or ideas to see every square." : ""}` : limit < proof ? ` Your ${rupees(limit)} limit covers that, but may not be enough to prove a cause. About ${rupees(Math.min(50, proof))} is.` : ""}${text}`;
}

// The squares of ideas by languages, from one run or from several added together.
const SQUARE = { "passed once": "good", passed: "good", failed: "bad", "not sure": "warm", "left out": "none", "not here": "none", "to test": "none" };
const GRID_KEY = "✗ failed, with the takes that went wrong. ✓ passed, and 1/1 means only once, which is not proof that it is safe. ? not sure. – not tried. Out: left out, the log says why.";
function gridTable(grid, open) {      // open: what a click on a square that ran does
  const cells = new Map(grid.cells.map(([card, language, takes, bad, state]) => [`${card} ${language}`, { takes, bad, state }]));
  return make("div", { className: "scroll" }, make("table", { className: "grid" }, make("thead", {}, make("tr", {}, make("th", { textContent: "Idea" }), grid.languages.map(code => make("th", { textContent: languageName(code) })))),
    make("tbody", {}, grid.cards.map(card => make("tr", {}, make("th", { textContent: card.title, title: card.asks || "" }), grid.languages.map(code => {
      const cell = cells.get(`${card.id} ${code}`) || { takes: 0, bad: 0, state: "to test" };
      return make("td", {}, make(open && cell.takes ? "button" : "span", { className: `badge ${SQUARE[cell.state]}`, ...(open && cell.takes && { type: "button", onclick: () => open(card, code), ariaLabel: `${card.title}, ${languageName(code)}: ${cell.state}. Open the evidence` }), title: cap(cell.state) + (cell.takes ? `, ${cell.bad} of ${many(cell.takes, "take")} went wrong` : ""), textContent: cell.state === "failed" ? `✗ ${cell.bad}/${cell.takes}` : /^passed/.test(cell.state) ? `✓ ${cell.takes - cell.bad}/${cell.takes}` : cell.state === "not sure" ? "?" : cell.state === "left out" ? "out" : "–" }));
    }))))));
}

// What "Random" means for this run. The place and the pretend voice are drawn here. The languages and the real speakers are drawn by the
// engine, which knows whom the model can speak as. It tells us with "cast", and that is stored so the run can be repeated.
function drawLots() {
  const form = setup(), live = isReal(), mixed = [RANDOM, EVERY].includes(form.language.value), wantSpeaker = form.speaker.value === RANDOM, wantScene = form.scene.value === RANDOM;
  const names = live && !mixed ? speakersOf(form.language.value) : [], main = names.includes(form.speaker.value) ? form.speaker.value : "";
  return { language: isEvery() ? swept().join(",") : form.language.value, scene: wantScene ? any(Object.keys(about.scenes)) : form.scene.value, speakers: main ? [main, ...names.filter(name => name !== main)] : [], shuffle: live && wantSpeaker,
    voice: live ? 0 : wantSpeaker ? 1 + Math.floor(Math.random() * 999) : Number(form.pretend.value) || 1, random: [wantSpeaker && (live ? "speakers" : "pretend voice"), wantScene && "where it is used"].filter(Boolean) };
}
// The settings text with the speakers this run has to use.
const withCast = (text, cast) => Object.entries(cast || {}).reduce((out, [code, names]) => names.length ? withSpeakers(out, code, names) : out, text);

const EXAMPLES = { "Directions with feelings": "Directions such as left, right, east and west in Hindi, in an angry voice, a sad voice and a whisper", "Medical words": "A clinic says medical words such as hypoglycemia and hyperglycemia in Hindi, in an angry voice, a sad voice and a whisper", "Bank alerts": "Our bank reads out amounts in lakh and long account codes in Hindi", "Clinic reminders": "A clinic reminds patients in Tamil about doses and what they must not do", "Delivery updates": "A delivery app says order codes and addresses in Kannada mixed with English words" };
$("focus-examples").replaceChildren(...Object.entries(EXAMPLES).map(([name, text]) => button(name, () => { $("focus-text").value = text; const area = { "Directions with feelings": "place", "Medical words": "medical" }[name]; if (area) Hypotheses.tickArea(area); makePlan(); })));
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
  form.goal.value = Suite.ALL;
  if (card.languages.length === 1) form.language.value = card.languages[0];
  if (card.languages.length > 1) { form.language.value = EVERY; tickLanguages(card.languages); }
  if (card.scene) form.scene.value = card.scene;
  Hypotheses.tick(card.checks || []);
  plan.note = [named.length && `${named.length === Object.keys(about.languages).length ? "All languages" : named.join(", ")}${named.length > 1 ? ", with every idea in each" : ""}.`, card.scene && `${about.scenes[card.scene]}.`].filter(Boolean).join(" ");
  drawPlan();
  setupReady();
}
// The part of the test that the plan is about
const planGoal = () => setup().goal.value === Suite.ALL ? plan?.goal || "" : setup().goal.value;
function drawPlan() {
  const goal = planGoal(), aimed = aims(goal) && plan && picked(goal).length > 0;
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
  const none = aims(goal) && !aimed;
  $("plan").replaceChildren(make("h3", { textContent: "Your plan" }), make("p", { className: "soft", textContent: `${plan.note || ""} ${none || !aimed ? "" : `Most of the part “${GOALS[goal]}” goes to: ${picked(goal).map(id => voiceRows(goal).find(([name]) => name === id)?.[1] || styleName(id)).join(", ")}.`} ${plan.by === "code" ? "" : `Read by ${plan.by}.`}`.replace(/\s+/g, " ").trim() }),
    ...(["limits", "details", "mirror"].includes(goal) && !isEvery() ? [make("b", { textContent: "Said in this style" }), said] : []),
    ...(aimed && !isEvery() ? [make("label", { className: "slider", htmlFor: "share" }, make("span", {}, "Voice tests that stay on the ticked ideas ", says), share, make("small", { textContent: "The rest look elsewhere, for faults you did not think of." }))] : []),
    button("Clear the plan", () => { plan = null; $("focus-text").value = ""; Hypotheses.clear(); drawPlan(); setupReady(); }, { className: "text" }));
}
// Ticking an idea makes a plan, even when nobody wrote one.
function pickIdea(name, id, on) {
  plan ||= { text: "", goal: planGoal(), languages: [], scene: "", kinds: [], styles: [], share: 80, by: "code" };
  plan[name] = on ? [...plan[name].filter(value => value !== id), id] : plan[name].filter(value => value !== id);
  repeat = null;
  drawPlan();
  setupReady();
}
const AIMED = ["limits", "feelings", "details", "mirror"];
// In all languages the ticked ideas are the rows of the grid, so amounts and customer text can be ticked too. A style is an idea only for feelings.
const aims = goal => AIMED.includes(goal) || (isEvery() && ["mistakes", "customer", "strain"].includes(goal));
const picked = goal => !plan ? [] : isEvery() ? plan[goal === "feelings" ? "styles" : "kinds"] : [...plan.kinds, ...plan.styles];
const aim = () => repeat ? repeat.wanted || "" : plan?.goal === setup().goal.value && aims(setup().goal.value) && picked(setup().goal.value).length ? JSON.stringify({ ...plan, goal: setup().goal.value }) : "";

// What is about to happen, so the size and the cost are clear before anything starts.
function drawTicket() {
  const form = setup(), live = isReal(), chosen = name => $("start").querySelector(`[name=${name}]:checked`)?.parentElement.textContent.trim();
  const wanted = aim() && JSON.parse(aim()), change = to => button("Change", () => goTo(to), { className: "text" }), speaker = chosen("speaker"), lots = !repeat && form.speaker?.value === RANDOM;
  const guest = isHouse() && !Server.may().team, services = repeat || guest ? 0 : Hypotheses.count();
  const full = form.goal.value === Suite.ALL, parts = Suite.parts().length;
  const every = repeat ? repeat.every : isEvery(), lessons = lots && !live ? 0 : Learn.count(every && form.goal.value === "mistakes" ? "sweep" : form.goal.value, live ? modelId() : pretendName(form));
  $("ticket").replaceChildren(...facts([["Test", full ? [parts ? `${many(parts, "part")}: ${Suite.parts().map(goal => GOALS[goal].toLowerCase()).join(", ")}` : "No part is ticked", change("set-test")] : `Again: ${GOALS[form.goal.value]}`], full && Hypotheses.sayTicked(Suite.parts()) && ["Ideas from the list", [Hypotheses.sayTicked(Suite.parts()), change("ideas")]], form.goal.value === "pairs" && !repeat && ["Voice ideas", [Hypotheses.chosenPairs().length ? `${cap(Hypotheses.chosenPairs().map(idea => idea.title.toLowerCase()).join(", "))}. Only these run` : "None ticked yet", change("ideas")]], wanted && ["Voice ideas", [`${cap([...wanted.kinds.map(id => voiceRows(wanted.goal).find(([name]) => name === id)?.[1] || id), ...(every && wanted.goal !== "feelings" ? [] : wanted.styles.map(styleName))].map(text => text[0].toLowerCase() + text.slice(1)).join(", "))}. ${every ? "Only these run" : `${wanted.share}% of tests stay on it`}`, change("ideas")]],
    full ? null : services ? ["Service ideas", [form.goal.value === "api" ? `Only the ${many(services, "ticked idea")}` : `${many(services, "idea")}, before the voice test`, change("ideas")]] : !repeat && form.goal.value !== "api" && ["Service ideas", guest ? ["Need your own Sarvam key, so they will not run", change("set-voice")] : ["None ticked, so the security checks of the service will not run", change("ideas")]],
    ["Voice", [live ? modelName(modelId()) : lots ? "A random pretend voice, picked when you press Start" : `Pretend voice ${repeat?.voice || form.pretend.value}`, change("set-voice")]], live && ["Speaker", [repeat ? repeat.speakers?.[0] || "As in Settings" : lots ? "Random, picked when you press Start" : speaker || "Loading", change("set-voice")]],
    ["Language", [every ? `${many(repeat ? repeat.language.split(",").length : swept().length, "language")}, every idea in each` : form.language?.value === RANDOM ? (form.goal.value === "customer" ? "One random language for the voice test, a different one for each service idea" : "A mix. Every test gets a random language") : chosen("language") || "Loading", change("set-voice")]], ["Used for", [form.scene?.value === RANDOM ? "Random, picked when you press Start" : chosen("scene") || "Loading", change("set-voice")]],
    ["Size", [repeat && every ? "The same as last time" : every ? `${many(firstPass().squares, "square")}, then repeats of what looks wrong` : `Up to ${many(Number(form.tests.value) || 0, "different test")}${full && parts > 1 ? " in each part" : ""}, then repeats of what looks wrong`, change("set-voice")]], ["Cost", !live ? "Free" : full && parts > 1 ? `Stops at ${rupees(mostSpent())}, shared by the ${parts} parts: about ${rupees(mostSpent() / parts)} each.${mostSpent() / parts < PROOF_CLIPS * CLIP_COST ? ` Proving a cause takes about ${rupees(PROOF_CLIPS * CLIP_COST)}, so expect faults to be found, but few to be explained.` : ""}` : `Stops at ${rupees(mostSpent())}`]]));
  $("learn-note").textContent = repeat ? "Repeats an old run, with the notebook as it was then. Today's notebook is not changed." : lots && !live ? "Starts with the lessons learned about the pretend voice that is picked, if there are any." : full ? "Each part starts from what earlier runs learned about this voice, then looks for something new." : lessons ? `Starts by testing ${many(lessons, "lesson")} from earlier runs, then looks for something new.` : "Nothing learned about this voice yet. This run will start the notebook.";
  $("start-line").textContent = [full ? parts ? Suite.title(Suite.parts()) : "No part is ticked" : GOALS[form.goal.value], live ? modelName(modelId()) : "Simulation", every ? `${many(repeat ? repeat.language.split(",").length : swept().length, "language")}` : form.language?.value === RANDOM ? "mixed languages" : chosen("language"), full && parts > 1 && many(parts, "part"), live ? `stops at ${rupees(mostSpent())}` : "free"].filter(Boolean).join(" · ");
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
  if (about.hypotheses) { Suite.choose(); Board.sayRuns(); }
  const live = isReal();
  drawSpeakers();
  drawTicket();
  engineState();
  $("voice-label").hidden = live || setup().speaker?.value === RANDOM;
  $("hidden-label").hidden = live || setup().goal.value === "customer";
  Config.status();
  $("many-languages").hidden = !allOf();
  $("tests-label").hidden = isEvery();
  if (isEvery() && about.languages) $("sweep-note").textContent = sweepNote();
  $("go").disabled = !ready || Boolean(state?.going) || Suite.going();
  $("compare-go").disabled = !ready || Boolean(state?.going) || comparing;
  $("go").textContent = !ready ? "Loading, this can take a moment…" : state?.going || Suite.going() ? "A test is going on" : live ? "Start testing" : "Start the simulation";
}
$("start").onchange = $("start").oninput = event => { if (event.target.id === "focus-text" || event.target.id === "share") return; repeat = null; Suite.redo(null); setup().goal.value = Suite.ALL; if (event.target.name === "language") drawPlan(); if (event.target.name === "mode" || event.target.name === "language") Hypotheses.refresh(); setupReady(); };
setup().voice.addEventListener("input", describeVoice);
setup().seed.value = newSeed();
if (!CSS.supports("-webkit-text-security", "disc")) setup().key.type = "password";

$("start").onsubmit = event => {
  event.preventDefault();
  const form = setup(), live = isReal();
  if (!ready || state?.going || Suite.going()) return;
  const house = isHouse(), own = !house || Server.may().team;
  if (!own && form.goal.value === "api") return problem("setup-problem", "Tests of the service need your own Sarvam key. Choose another test, or add a key in Settings.");
  if (live && !house && !form.key.value.trim()) return problem("setup-problem", Server.may().tests ? "Real Sarvam models needs your own key, in Settings. To test without one, choose Real voice, on us." : "This browser has no Sarvam key yet. Paste it in Settings, and tick Remember to use it in other tabs too. Or choose the simulation.");
  if (isEvery() && !repeat && !swept().length) return problem("setup-problem", "Tick at least one language.");
  if (form.goal.value === Suite.ALL && !Suite.parts().length) return problem("setup-problem", "Tick at least one part.");
  problem("setup-problem");
  if (form.goal.value === Suite.ALL) Suite.start(); else { launch(); form.goal.value = Suite.ALL; setupReady(); }
};
// Starts one part. Gives the id of its run.
function launch(part = {}) {
  const form = setup(), live = isReal(), house = isHouse(), own = !house || Server.may().team;
  const exact = repeat || Hypotheses.exact(), lots = { ...drawLots(), ...(exact && { language: exact.cast?.languages.join(",") || exact.language || form.language.value, scene: form.scene.value, speakers: exact.speakers || [], shuffle: false, random: [] }) };
  const settings = { live, house, language: lots.language, speakers: lots.speakers, random: lots.random, scene: lots.scene, goal: form.goal.value, hidden: Number(form.hidden.value), limit: part.limit || mostSpent(), ...(part.suite && { suite: part.suite }), tests: Number(form.tests.value), seed: Number(form.seed.value) || newSeed(),
    voice: live ? 0 : exact?.voice != null ? exact.voice : lots.voice, every: repeat ? Boolean(repeat.every) : isEvery(), wanted: aim(), ...(form.goal.value === "pairs" && { pairs: repeat?.pairs || JSON.stringify(Hypotheses.chosenPairs()) }), suspects: Hypotheses.tryWeak(), notes: repeat ? repeat.notes || "" : form.learn.checked ? Learn.text() : "", repeated: Boolean(repeat) };
  // Ideas about the service run on their own, or before the voice test.
  const service = own && (form.goal.value === "api" || Boolean(repeat?.queue));
  Object.assign(settings, { owner: form.owner.checked, share: form.share.checked, queue: repeat?.queue || (service ? Hypotheses.queueText(Number(form.rounds.value)) : "") });
  repeat = null;
  const id = `run-${Date.now()}`;
  begin({ id, created: Date.now(), settings, events: [] }, false);
  form.seed.value = newSeed();
  worker.postMessage({ type: "loop", ...settings, key: sarvamKey(), key2: live && service ? form.key2.value.trim() : "", ideas: live && service ? form.ideas.value.trim() : "", shuffle: lots.shuffle, settings: withCast(voiceSettings(), exact?.cast?.speakers || (settings.every ? {} : { [settings.language]: settings.speakers })) });
  if (!(part.suite?.part > 1)) location.hash = "run";      // whoever looks at another page meanwhile stays there
  return id;
}

// The run

const PHASES = [["service", "Checks", "Test the listed ideas"], ["recall", "Recall", "Test old lessons"], ["search", "Search", "Look for faults"], ["repeat", "Repeat", "Is it real?"], ["explain", "Explain", "Find the cause"], ["predict", "Predict", "Test the cause"], ["people", "Ask people", "Do they hear it?"]];
const SERVICES = { speak: "The voice", hear: "Saaras", judge: "Prism", write: "Sarvam 105B" };
const MODELS = [["write", "Sarvam 105B", "plans"], ["speak", "The voice", "speaks"], ["hear", "Saaras v4", "listens"], ["judge", "Prism", "judges"]];

// The next part of the same test. What the parts before it found stays on the page.
function carryOn(run, replay) {
  const before = state.before, covers = $("covers"), map = $("map");
  if (!covers.hidden || map.children.length) {
    const kept = make("section", {}, make("h2", { textContent: GOALS[state.run.settings.goal] }), covers.hidden ? "" : covers.cloneNode(true), map.children.length ? make("div", { className: "sheet flush scroll" }, map.cloneNode(true)) : "");
    kept.querySelectorAll("[id]").forEach(node => node.removeAttribute("id"));
    $("covered").append(kept);
  }
  covers.hidden = true;
  map.replaceChildren();
  $("findings").querySelectorAll(".engine-only").forEach(node => node.remove());      // the engine only remembers the part it is on
  for (const [role, count] of Object.entries(state.calls)) before.calls[role] = (before.calls[role] || 0) + count;
  before.made += state.made || 0;
  before.spent += state.spent || 0;
  before.held += state.memory.filter(box => box?.entry.held).length;
  const home = { run, meta: {}, asked: [] };
  Object.assign(state, { run, replay, going: !replay, home, homes: [...state.homes, home], asked: home.asked, grids: {}, gridBox: null, calls: {}, memory: [], made: 0, spent: 0, cut: false, phase: "", meta: {}, group: "", doing: null, sending: null, busy: null, round: 0, waiting: false });
  $("stop").hidden = replay;
  $("same-again").hidden = !replay;
  feed("The agent", `Next step: ${GOALS[run.settings.goal].toLowerCase()}.`);
  draw();
  setupReady();
  Suite.draw();
}
function begin(run, replay) {
  if (state && Suite.same(run, state.run) && run.settings.suite.part > state.run.settings.suite.part) return carryOn(run, replay);
  const home = { run, meta: {}, asked: [] };
  state = { home, homes: [home], before: { made: 0, spent: 0, held: 0, calls: {} }, run, replay, going: !replay, grids: {}, broke: {}, calls: {}, cases: [], memory: [], cut: false, phase: "", dig: {}, meta: {}, group: "", causes: 0, asked: home.asked, refused: 0 };
  for (const id of ["findings", "recalled", "feed", "map", "cover-list", "trace", "api-checks", "sweep-grid", "covered"]) $(id).replaceChildren();
  $("sweep-grid").hidden = true;
  $("api-panel").hidden = $("run-note").hidden = $("run-store").hidden = true;
  $("p-causes").replaceChildren(make("p", { className: "empty", textContent: "When a fault keeps coming back, the rival causes appear here." }));
  $("tests").querySelectorAll("tbody").forEach(body => body.remove());
  $("n-tests").textContent = $("n-causes").textContent = $("n-findings").textContent = "";
  if (!replay && run.settings.live) state.first = "Checking that the voice and its speakers answer…";
  $("run-title").textContent = "Starting…";
  $("run-kind").textContent = "";
  say(state.first || "");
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
  Suite.draw();
}

async function openRun(id) {
  if (state?.going || Suite.going()) return problem("runs-problem", "A run is still going. Stop it or let it finish first.");
  const run = await Store.run(id);
  if (!run) return problem("runs-problem", "That run is no longer stored.");
  problem("runs-problem");
  const parts = await Suite.family(run);
  state = null;      // opened from the start, also when a part of the same test is open
  for (const part of parts) { begin(part, true); part.events.forEach(handle); }
  const picked = run.events.some(event => event.kind === "start" && event.picked);
  if (picked) say("These clips were picked by hand to show faults. The report has the real counts.");
  else if (run.settings?.suite) Suite.wrap();
  else if (!run.ended) say("This run was stopped before the end.");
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
function ended(why = "") { const run = state.run; Suite.over(run, why); keep(true).then(() => { Vault.auto(run); Vault.show(run.id); }); }

function draw() {
  const first = state.cases.filter(test => test.stage === "look").flatMap(test => test.clips), wrong = first.filter(clip => clip.bad).length, held = state.before.held + state.memory.filter(box => box?.entry.held).length, limit = state.run.settings?.limit;
  const at = PHASES.findIndex(([id]) => id === state.phase), learns = state.meta.book != null || state.dig.recall;
  const suite = state.run.settings?.suite, only = state.meta.goal === "api" && !suite, rules = Object.values(state.checks || {}), judged = rules.filter(row => !["waiting", "skipped"].includes(row.status)).length;
  if (state.grids.voice) state.dig.search = `${state.grids.voice.cells.filter(cell => cell[4] !== "to test").length} of ${state.grids.voice.cells.length} squares`;
  const squares = (state.grids.service?.cells || []).filter(cell => cell[4] !== "not here"), tried = squares.filter(cell => cell[4] !== "to test").length;
  if (rules.length) state.dig.service = squares.length ? `${tried} of ${squares.length} squares` : `${judged} of ${rules.length} done`;
  const over = state.going ? "" : suite && Suite.going() ? "" : state.meta.goal && (state.cut || !state.run.ended || state.homes.some(home => home.cut)) ? "Not reached" : state.meta.goal ? "Not needed" : "";
  $("loop").replaceChildren(...PHASES.filter(([id]) => suite ? true : only ? id === "service" : id === "recall" ? learns : id !== "service" || rules.length || state.run.settings?.queue).map(([id, name, what]) => {
    const on = state.going && id === state.phase, done = state.dig[id] || (id === "search" && state.round && `${many(state.round, "round")}`);
    const node = make("li", { className: on ? "on" : done ? "past" : "" }, make("i", {}, icon({ search: "limits", recall: "learn", service: "chart" }[id] || id)), make("b", { textContent: name }), make("span", { textContent: done || (id === "recall" && state.round ? "No lessons yet" : over || what) }));
    if (on) node.setAttribute("aria-current", "step");
    return node;
  }));
  $("gauges").replaceChildren(...facts([["Clips made", String((state.made || 0) + state.before.made)], ...(rules.length ? [["Checks that broke", `${rules.filter(row => row.status === "broke").length} of ${judged}`]] : []), ...(only ? [] : [["First tries wrong", first.length ? `${wrong} of ${first.length}` : "None yet"], ["Faults explained", String(held)]]), ["Spent", state.meta.live ?? state.run.settings?.live ? `${rupees((state.spent || 0) + state.before.spent)}${(suite ? suite.limit : limit) ? ` of ₹${suite ? suite.limit : limit}` : ""}` : "Free"]]));
  $("models").replaceChildren(...facts(MODELS.map(([id, name, does]) => [state.meta.live === false ? `Stand-in for ${id === "speak" ? "the voice" : name}, ${does}` : `${id === "speak" && state.meta.model ? modelName(state.meta.model) : name} ${does}`, many((state.calls[id] || 0) + (state.before.calls[id] || 0), "call")])));
  drawDoing();
  const found = $("findings").querySelectorAll(".finding, .broke").length;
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

// What is happening this second. The engine says so before each take and each request, so it shows while it runs and not only afterwards.
const DOING = { look: "Looking for faults", again: "Something went wrong here, so trying it again", recall: "Checking a lesson from an earlier run", test: "Testing possible causes", proof: "Testing the prediction", shorten: "Looking for the shortest message that fails", people: "Making pairs for people to compare" };
const REQUESTS = { speak: "Asking for speech", stream: "Asking for streamed speech", listen: "Saaras is listening", dict_create: "Creating a dictionary", dict_update: "Changing a dictionary", dict_get: "Reading a dictionary", dict_list: "Listing dictionaries", dict_delete: "Deleting a dictionary", judge: "Prism is judging" };
function drawDoing() {
  const now = state?.going && state.doing, box = $("doing");
  box.hidden = !now;
  if (!now) return;
  const head = (title, right) => make("header", {}, make("b", { textContent: title }), make("span", { className: "soft" }, right ? `${right} · ` : "", make("span", { id: "doing-time" })));
  if (now.stage === "write") box.replaceChildren(head("DeepSeek is writing new ideas", now.round > 1 && `Round ${now.round}`), make("p", { className: "soft", textContent: "They are tested as soon as they are ready." }));
  else if (now.stage === "service") {
    const rows = Object.values(state.checks || {}), sent = state.sending;
    box.replaceChildren(head(`${now.check}: ${now.title}`, `Idea ${Math.min(rows.length, rows.filter(row => row.status !== "waiting").length + 1)} of ${rows.length}`), make("p", { className: "soft", textContent: `${now.asks}${now.language ? ` In ${about.languages[now.language] || now.language}.` : ""}` }),
      ...(now.run > 1 ? [make("p", { textContent: now.of > 1 ? `Run ${now.run} of ${now.of}` : "It broke once, so it is running again to be sure." })] : []),
      ...(sent ? [make("p", {}, make("b", { textContent: `${REQUESTS[sent.op] || "Sending a request"}${sent.account === "second" ? " with the second account" : ""}` }), sent.text ? `: “${sent.text}”` : "")] : []));
  } else {
    const step = state.busy, next = [...new Set((now.next || []).map(point => `${spokenAs(point)} (${alsoAs(point).toLowerCase()})`))];
    box.replaceChildren(head(DOING[now.stage] || "Testing", `Take ${now.take} of ${now.of}`), make("p", { className: "soft", textContent: `${spokenAs(now.point)}, ${alsoAs(now.point).toLowerCase()}` }), make("p", { className: "says", textContent: now.text }),
      make("ol", {}, [["speak", "The voice speaks"], ["hear", "Saaras listens"], ["judge", "Prism judges"]].map(([id, text]) => { const node = make("li", { textContent: text }); if (id === step) node.setAttribute("aria-current", "step"); return node; })),
      ...(step === "write" ? [make("p", { className: "soft", textContent: "Sarvam 105B is thinking about what to test next." })] : next.length ? [make("p", { className: "soft", textContent: `Next: ${next.join("; ")}` })] : []));
  }
  tick();
}
function tick() { const node = $("doing-time"); if (node && state?.doingAt) node.textContent = `${Math.max(0, Math.round((Date.now() - state.doingAt) / 1000))} s`; }
setInterval(tick, 1000);

function feed(who, text, mood = "") {
  const list = $("feed"), atEnd = list.scrollHeight - list.scrollTop - list.clientHeight < 60;
  list.append(make("li", { className: mood }, make("b", { className: "who" + (/^(Code|The agent)$/.test(who) ? "" : " model"), textContent: who }), make("span", { textContent: text })));
  if (atEnd) list.scrollTop = list.scrollHeight;
}

const STAGE = { recall: () => "Lessons from earlier runs", look: data => `Round ${data.round}`, again: () => "Again, with fresh takes", test: () => "Telling the causes apart", proof: () => "Testing the prediction on new messages" };
// The evidence behind one square: a failing take if there is one, else the first look.
const casesOf = (cases, card, code) => { const when = Object.entries(card.when || {}); return cases.filter(test => test.point.language === code && (when.length ? when.every(([name, value]) => test.point[name] === value) : onlyLanguage(test.point))); };
function openSquare(part, card, code, home) {
  if (part === "service") {
    const row = state.checks?.[card.id];
    if (row) location.hash = `check/${card.id}/0/message/${code}`;
    return;
  }
  const tests = casesOf(state.cases, card, code).filter(test => test.home === home && test.clips.length), test = tests.find(one => one.clips.some(clip => clip.bad)) || tests[0];
  if (test) location.hash = `test/${test.id}/${Math.max(0, test.clips.findIndex(clip => clip.bad))}`;
}
const wrongIn = data => data.clips.filter(clip => clip.bad).length;

function addCase(data) {
  const title = `${state.run.settings?.suite ? `${GOALS[state.run.settings.goal]}: ` : ""}${STAGE[data.stage](data)}`, group = title + (data.check || "");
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
const drawStrain = table => covers("How much noise it takes to lose the amount", Object.entries(table).map(([style, [takes, steps, of]]) => [styleName(style), takes ? `Half of these takes still have the amount after ${steps} of ${of} steps. The first step is a clean phone line, the last is a phone beside traffic.` : "No take was right to begin with.", takes, 0, ""]));
const drawKinds = table => covers({ details: "Details we tried", mirror: "Other ways to write it" }[state.meta.goal] || "How hard we pushed", Object.entries(table).map(([kind, [takes, bad]]) => [about.kinds[kind].title, about.kinds[kind].asks, takes, bad, "Went wrong"]));

// Findings

// Prism forecasts the same messages. Older saved runs have no forecast.
const rivals = guess => guess ? `${guess.by[0].toUpperCase()}${guess.by.slice(1)} forecast the same messages without seeing our rule, and got ${guess.prism} of ${guess.of}. The same guess for every message gets ${guess.simple}.` : "";
// What cross-examination said about a finding. Runs from before this existed have none.
const GRADE = { A: ["Grade A", "yes"], B: ["Grade B", "yes"], C: ["Only a lead", ""], older: ["An older voice does it too", ""] };
const graded = exam => GRADE[exam?.grade] && level(...GRADE[exam.grade]);
const level = (text, kind) => make("li", { className: kind, textContent: text });
function finding(entry, index) {
  const heard = state.run.heard?.[index];
  const sure = make("ul", { className: "levels", ariaLabel: "How sure we are" }, level("Keeps coming back", "yes"), level(entry.held ? "Predicted correctly" : "Prediction failed", entry.held ? "yes" : "no"), graded(entry.exam) || "", heard ? level(heard.text, heard.good ? "yes" : "no") : level("Not heard by people yet", ""));
  const more = make("div", { className: "ask", hidden: true }), short = make("div", { className: "short" }), box = { entry, levels: sure, more, short };
  const mine = state.cases.filter(test => test.home === state.home), example = mine.find(test => test.stage === "proof" && test.check === entry.check && test.fails && wrongIn(test)) || mine.find(test => test.check === entry.check && wrongIn(test));
  const actions = make("div", { className: "do" }, example && button("See the evidence", () => { location.hash = `test/${example.id}/${example.clips.findIndex(clip => clip.bad)}`; }));
  if (!state.replay && entry.held && entry.digits) actions.append(button("Check it again", () => busyOn(box, "loop_again", { index, repaired: false }), { className: "engine-only" }));
  if (!state.replay && entry.held && !entry.digits) {
    actions.append(button("Ask people to listen", () => busyOn(box, "loop_pack", { index }), { className: "engine-only" }), button("Check it again", () => busyOn(box, "loop_again", { index, repaired: false }), { className: "engine-only" }));
    if (state.meta.goal === "customer") actions.append(button("Try it with the text cleaned", () => busyOn(box, "loop_again", { index, repaired: true }), { className: "engine-only" }));
    else if (!state.meta.live) actions.append(button("Check a repaired voice", () => busyOn(box, "loop_again", { index, repaired: true }), { className: "engine-only" }));
  }
  const risky = entry.rows.filter(row => row.fails), bad = risky.reduce((sum, row) => sum + row.failed, 0), all = risky.reduce((sum, row) => sum + row.made, 0);
  $("findings").append(make("article", { className: "sheet finding" + (entry.held ? "" : " open") }, make("p", { className: "tag" + (entry.held ? " bad" : " off"), textContent: entry.held ? "Fault explained" : "Cause still unknown" }), Suite.partOf(state.home), make("h2", { textContent: fault(entry.check) }),
    make("p", { textContent: entry.held ? `${entry.says}. ${bad} of ${all} takes went wrong there, on messages the agent had not used before.` : `We thought: ${entry.says.toLowerCase()}. It did not hold on new messages.${state.meta.book != null ? " The notebook keeps the question open for later runs." : ""}` }), short, sure, actions, more,
    make("details", {}, make("summary", { textContent: "How we know" }), entry.exam && make("p", { textContent: `Cross-examined. ${entry.exam.says || ""}`.trim() }), entry.ears && make("p", { textContent: "Only the speech recogniser and Prism say so, and one misheard word is enough for that. Ask people to listen before you report it." }), make("p", { textContent: `Before recording new messages, the agent wrote down which would go wrong, and sealed it as ${entry.rule.fingerprint.slice(0, 16)}…. ${entry.rule.least ? ` "Goes wrong" meant at least ${entry.rule.least} of ${entry.rule.takes} takes.` : ""} It was right about ${entry.right} of ${entry.of}. Cause suggested by ${entry.by}.` }), entry.forecast && make("p", { textContent: rivals(entry.forecast) }))));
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
  const count = new Set(state.cases.filter(test => test.home === state.home).flatMap(test => test.clips).filter(clip => clip.doubt).map(clip => clip.clip)).size, box = $("ask-unsure");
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
    state.meta = state.home.meta = data;
    for (const idea of data.pairs || []) about.kinds[idea.id] ||= { title: idea.title, asks: idea.asks, goal: "pairs" };      // names for ideas that only this run knows
    $("ask-unsure").hidden = true;
    $("run-title").textContent = Insight.label(state.run.settings?.suite ? Suite.title(state.run.settings.suite.goals) : state.run.name, data.goal, data.language, state.run.settings?.language, data.live);
    const number = state.run.settings?.voice;
    $("run-kind").replaceChildren(make("span", { className: "tag" + (data.live ? "" : " off"), textContent: data.live ? modelName(data.model) : "Simulation" }), data.live ? ` ${data.scene}` : ` ${number ? `Pretend voice ${number}` : "A pretend voice"} with faults we planted. ${data.scene}`,
      state.run.settings?.speakers?.length ? ` · Speaker: ${state.run.settings.speakers[0]}` : "", state.run.settings?.random?.length ? ` · Picked at random: ${state.run.settings.random.join(", ")}` : "");
    say(data.live ? "Sarvam 105B is writing messages…" : "Getting messages ready…");
  },
  cast(data) {
    if (!state.replay) { state.run.settings.cast = { languages: data.languages, speakers: data.speakers }; if (data.languages.length === 1) state.run.settings.speakers = data.speakers[data.languages[0]] || []; }
    const names = data.languages.map(code => about.languages[code] || code), who = Object.entries(data.speakers).map(([code, list]) => `${about.languages[code] || code}: ${list.join(" and ")}`).join("; ");
    feed("Code", `${data.languages.length > 1 ? `Every test gets one of these languages: ${names.join(", ")}.` : ""}${data.left_out.length ? ` Left out, because this model has no speaker for ${data.left_out.length === 1 ? "it" : "them"}: ${data.left_out.join(", ")}.` : ""}${who ? ` Speakers: ${who}.` : ""}`.trim());
    if (data.left_out.length) { $("run-note").hidden = false; $("run-note").textContent = `${data.left_out.join(", ")} ${data.left_out.length === 1 ? "is" : "are"} left out, because this model has no speaker for ${data.left_out.length === 1 ? "it" : "them"}.`; }
  },
  busy(data) { state.calls = data.calls; state.busy = data.role; },
  doing(data) {
    state.doing = data; state.doingAt = Date.now(); state.sending = state.busy = null;
    const row = state.checks?.[data.check]?.node.querySelector(".tag");
    if (row) { row.textContent = "Running now"; row.className = "tag now"; }
  },
  sending(data) { state.sending = data; },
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
  grid(data) {
    state.grids[data.part || "voice"] = data;
    const names = { service: "Listed checks, in every language", voice: state.run.settings?.suite ? GOALS[state.run.settings.goal] : "Ideas about the voice, in every language" };
    const home = state.home;
    $("sweep-grid").hidden = false;
    if (state.run.settings?.suite) $("no-findings").after($("sweep-grid")); else $("p-findings").prepend($("sweep-grid"));      // in a whole test what was found comes first
    if (!state.gridBox) $("sweep-grid").append(state.gridBox = make("div"));
    state.gridBox.replaceChildren(...["service", "voice"].filter(part => state.grids[part]).map(part => make("section", { className: "sheet" }, make("h2", { textContent: names[part] }), gridTable(state.grids[part], (card, code) => openSquare(part, card, code, home)), make("p", { className: "soft", textContent: GRID_KEY + " Click a square for its evidence." }))));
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
  hearing(data) {
    feed("Our own ears", `A hearing test in ${data.name}. ${data.says}`);
  },
  examined(data) {
    feed("The agent", `Is it the voice, or the listener? ${data.says} ${data.means}.`, data.grade === "listener" ? "" : "hot");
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
    state.checkHome = state.home;
    const added = Object.fromEntries(data.checks.map(check => [check.id, drawCheck(check, [{ status: "waiting" }])]));
    state.checks = { ...(data.more ? state.checks : {}), ...added };
    if (data.more) { if (data.checks.length) feed("The agent", `Round ${data.round}: ${data.checks.length} new checks queued, written by ${data.checks[0].needs}.${data.round > 1 ? " They follow up on what the last round found." : ""}`); $("api-checks").append(...Object.values(added).map(row => row.node)); }
    else $("api-checks").replaceChildren(...Object.values(state.checks).map(row => row.node));
    state.phase = "service";
    say("Testing the listed ideas…");
  },
  check(data) {
    const old = state.checks?.[data.id];
    if (!old) return;
    const every = state.meta.every, results = every ? [...old.results.filter(one => one.status !== "waiting" && one.language !== data.language), data] : [data];
    const row = drawCheck(data, results);
    old.node.replaceWith(row.node);
    state.checks[data.id] = row;
    if (data.status === "skipped") return;
    feed("The agent", `${data.id}${every ? ` in ${languageName(data.language)}` : ""}: ${data.status === "broke" ? "broke. " : data.status === "held" ? "held. " : data.status === "noted" ? "noted. " : data.status === "invalid" ? "the test itself needs fixing. " : "no clear answer. "}${data.detail}`, data.status === "broke" ? "hot" : data.status === "held" ? "good" : "");
    if (data.status !== "broke") return;
    const card = make("article", { className: "sheet finding broke" }, make("p", { className: "tag bad", textContent: `Broke${data.severity ? `, ${data.severity}` : ""}` }), make("h2", {}, make("a", { href: `#check/${data.id}`, textContent: data.title })), every && make("p", {}, make("b", { textContent: `Broke in ${brokeIn(results)}.` })), broken(data));
    if (state.broke[data.id]) state.broke[data.id].replaceWith(card); else $("findings").append(card);
    state.broke[data.id] = card;
  },
  contract(data) {
    if (data.good) return feed("The agent", `${data.name}: refused with ${data.status}, as it should be.`);
    if (data.unclear) return feed("The agent", `${data.name}: no clear answer (${data.status}), so we cannot tell.`);
    feed("The agent", `${data.name}: accepted. It should have been refused.`, "hot");
    $("findings").append(make("article", { className: "card" }, make("h3", { textContent: fault(data.check) }), make("p", { textContent: `We sent ${data.name}. The voice answered ${data.status} instead of refusing. ${data.detail}` })));
  },
  unexplained(data) {
    const often = data.everywhere && `It happens in about ${percent(data.everywhere)} of takes, whatever the setting${data.ears ? ". One misheard word is enough for this, so people should listen first" : ""}`;
    const squares = (data.squares || []).map(([code, bad, takes]) => `${languageName(code)} ${bad} of ${takes}`).join(", ");
    feed("The agent", `${fault(data.check)}: ${often ? `${often[0].toLowerCase()}${often.slice(1)}` : "no cause explains it"}.`);
    $("findings").append(make("article", { className: "sheet finding open" }, make("p", { className: "tag off", textContent: often ? "Happens everywhere" : "Cause still unknown" }), Suite.partOf(state.home), make("h2", { textContent: fault(data.check) }), graded(data.exam) && make("ul", { className: "levels" }, graded(data.exam)), make("p", { textContent: often ? `${often}.` : data.idea ? `${data.idea.title}. Takes that went wrong: ${squares}. ${data.why === "money" ? "The limit was reached before we could look for the cause." : "We could not work out the cause."}` : `It kept coming back with: ${spokenAs(data.point).toLowerCase()}, ${alsoAs(data.point).toLowerCase()}. We could not work out the cause.` }), often && squares ? make("p", { textContent: `${data.idea?.title || "Seen"}: ${squares}.` }) : ""));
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
    state.cut = state.home.cut = ["refused", "clip limit", "spending limit", "key refused"].includes(data.why);
    const suite = state.run.settings?.suite;      // a whole test sums up once, at its end
    if (state.meta.goal === "api") {
      const counts = {}, results = Object.values(state.checks || {}).map(row => row.status);
      results.forEach(status => counts[status] = (counts[status] || 0) + 1);
      if (!results.length) say("Finished, but nothing ran. Every new idea was a repeat of an earlier check or was dropped. The log has the reasons.");
      else say(`Finished. ${counts.broke || 0} broke, ${counts.held || 0} held, ${(counts.noted || 0) + (counts.unclear || 0)} not clear-cut, ${counts.skipped || 0} not run.${counts.invalid ? ` ${many(counts.invalid, "test")} sent a wrong request and can be fixed: open ${counts.invalid === 1 ? "it" : "them"} below.` : ""}${data.why === "spending limit" ? " It reached your spending limit before trying everything." : ""}`);
      if (!data.live && !suite) $("findings").prepend(make("article", { className: "card calm" }, make("p", { textContent: data.hidden.length ? `This was a simulation. What we hid: ${data.hidden.join(". ")}.` : "This was a simulation. We hid nothing." })));
      $("stop").hidden = true;
      $("same-again").hidden = false;
      if (!state.replay) { state.run.ended = Date.now(); state.run.calls = state.calls; ended({ refused: "Request after request was refused", "key refused": "The key was refused" }[data.why]); setupReady(); Hypotheses.refresh(); }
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
    const clips = state.cases.reduce((sum, test) => sum + test.clips.length, 0), rulesBroke = Object.values(state.checks || {}).filter(row => row.status === "broke").length, rulesRan = Object.values(state.checks || {}).filter(row => !["skipped", "waiting", "invalid"].includes(row.status)).length;
    const loose = held || open ? "" : Digest.looseWords(state.cases);
    const missed = state.cases.flatMap(test => test.clips).filter(clip => clip.bad).length;
    if (data.why !== "refused") say([held || open ? `Finished. ${held ? `${many(held, "fault")} explained` : ""}${held && open ? ", " : ""}${open ? `${many(open, "fault")} not explained` : ""}.` : loose ? `Finished. ${loose}` : missed ? "Finished. Nothing went wrong twice, so there was nothing to explain." : clips ? "Finished. No mistake was heard." : rulesRan && data.why === "spending limit" ? "Finished. The service ideas went first and used the money, so the voice test did not get its turn." : "Finished, but no clip could be judged. The log has the reasons.", rulesRan && `Checks: ${rulesBroke} of ${many(rulesRan, "idea")} broke.`, unsure && `The machine could not decide about ${many(unsure, "clip")}, so a person has to listen.`, early].filter(Boolean).join(" "));
    if (held) state.dig.people = "Your turn";
    if (!$("p-listen").hidden) Evidence.list();
    offerUnsure();
    if (!suite && !held && !open && clips && data.why !== "refused") $("findings").prepend(make("article", { className: "sheet" }, make("h2", { textContent: loose ? "Not settled yet" : "Nothing new kept coming back" }), make("p", { textContent: `${loose ? `${loose} ` : ""}${many(state.made || 0, "clip")} across ${many(state.cases.length, "test")}. This does not prove the voice is safe: faults that happen rarely are easy to miss.` })));
    if (!data.live && !suite) $("findings").append(make("p", { className: "note", textContent: data.hidden.length ? `This was a simulation. What we hid: ${data.hidden.join(". ")}.` : "This was a simulation. We hid nothing." }));
    $("stop").hidden = true;
    $("same-again").hidden = false;
    if (!state.replay) { state.run.ended = Date.now(); state.run.calls = state.calls; ended({ refused: "Request after request was refused", "key refused": "The key was refused" }[data.why]); setupReady(); }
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

const STATUS = { waiting: "Waiting", held: "Held", broke: "Broke", noted: "Noted", unclear: "No clear answer", skipped: "Not run", invalid: "Test needs fixing" };
// One idea can have a result in every language. The worst one speaks for the idea.
const WORST = ["broke", "invalid", "unclear", "noted", "held", "skipped", "waiting"];
const worst = results => [...results].sort((a, b) => WORST.indexOf(a.status) - WORST.indexOf(b.status))[0];
const brokeIn = results => results.filter(one => one.status === "broke").map(one => languageName(one.language)).join(", ");
const inLanguages = results => { const same = results.filter(one => one.status === worst(results).status).length; return results.length > 1 ? ` in ${same} of ${results.length} languages` : ""; };
// Buttons to pick whose result is shown.
const languagePicker = (results, chosen, pick) => make("div", { className: "chips small", role: "group", ariaLabel: "Which language" }, results.map(one => { const node = button(`${languageName(one.language)}: ${STATUS[one.status].toLowerCase()}`, () => pick(one.language)); node.setAttribute("aria-pressed", one.language === chosen); return node; }));
const reviewKey = (run, item) => run.events.find(event => event.kind === "start")?.every && item.language ? `${item.id} ${item.language}` : item.id;

// One line for each finding. It opens on the same step-by-step page as a test.
// What a broken check shows on its card: what should happen, and what was sent next to what was heard. The judge's own words come last.
function broken(data) {
  const first = (data.evidence || []).filter(entry => (entry.run || 1) === 1), control = new Set((data.clips || []).filter(clip => /^c\d/.test(clip.label || "")).map(clip => clip.clip));
  const heard = new Map(first.filter(entry => entry.op === "listen").map(entry => [entry.clip, entry.response?.text || "Nothing"]));
  const pairs = first.filter(entry => entry.request?.text != null && entry.clip && heard.has(entry.clip) && !control.has(entry.clip));
  const should = (data.judge?.definition?.expected || "").replace(/\s*Clips? c\d[^.]*\.(?=\s|$)/g, "").trim();
  const rows = pairs.slice(0, 4).map(entry => make("tr", {}, [Steps.shownText(entry), heard.get(entry.clip)].map(textContent => make("td", { textContent }))));
  return [should && make("p", {}, make("b", { textContent: "Should happen: " }), should),
    rows.length ? make("div", { className: "scroll" }, make("table", { className: "sent-heard" }, make("thead", {}, make("tr", {}, ["We sent", "Saaras heard"].map(textContent => make("th", { textContent })))), make("tbody", {}, rows))) : null,
    pairs.length > 4 && make("p", { className: "soft", textContent: `And ${pairs.length - 4} more.` }),
    rows.length ? make("details", {}, make("summary", { textContent: "What the judge said" }), make("p", { textContent: data.detail })) : make("p", { textContent: data.detail }),
    make("p", {}, make("a", { href: `#check/${data.id}`, textContent: "Listen and see every step" }))].filter(Boolean);
}

function drawCheck(check, results) {
  const top = worst(results), done = top.status !== "waiting";
  const node = make(done ? "a" : "div", { className: "bug bug-link", ...(done ? { href: `#check/${check.id}` } : {}) }, make("b", { textContent: check.title }),
    make("span", { className: `tag${top.status === "broke" ? " bad" : top.status === "held" ? " ok" : " off"}`, textContent: STATUS[top.status] + inLanguages(results) + (top.severity ? `, ${top.severity}` : "") }),
    make("small", { textContent: check.asks }));
  return { node, status: top.status, results };
}

// Every part counts its tests from the start, so in a whole test the number of the part goes in front.
const caseId = (run, id) => run.settings?.suite ? `${run.settings.suite.part}-${id}` : id;
function handle(data) {
  if (!state) return;
  if (data.made != null) Object.assign(state, { made: data.made, spent: data.spent });
  if (!state.replay && !["busy", "doing", "sending", "packed", "rechecked", "notes"].includes(data.kind)) {
    if (data.kind === "grid") state.run.events = state.run.events.filter(event => event.kind !== "grid" || (event.part || "voice") !== (data.part || "voice"));      // each one replaces the last
    state.run.events.push(data); if (["case", "check"].includes(data.kind)) keep(); }
  if (data.kind === "case") data = { ...data, home: state.home, id: caseId(state.run, data.id) };
  if (data.map && Object.keys(data.map).length) drawMap(data.map);
  if (data.threats && !Array.isArray(data.threats)) drawThreats(data.threats);
  if (data.kinds && !Array.isArray(data.kinds)) drawKinds(data.kinds);
  if (data.feelings) drawFeelings(data.feelings);
  if (data.strain) drawStrain(data.strain);
  steps[data.kind]?.(data);
  if (!state.replay) redraw();
}

const replies = {
  rechecked_all(data) { Insight.rechecked(data); },
  ready(data) {
    ready = true;
    about = data.about;
    Library.names();
    Hypotheses.refresh();
    if (!$("languages").children.length) {
      chips("languages", "language", { ...about.languages, [RANDOM]: "Random", [EVERY]: "All languages" }, "ta-IN");
      $("sweep-languages").replaceChildren(...Object.entries(about.languages).map(([value, text]) => make("label", {}, make("input", { type: "checkbox", name: "sweep", value, checked: true }), text)));
      chips("scenes", "scene", { ...about.scenes, [RANDOM]: "Random" }, "payment");
      Config.restoreChips();
      show();
      Server.ready().then(() => Learn.team());
    }
    setupReady();
  },
  loop: handle,
  // The model turned down the speakers in Settings and listed the ones it knows, so the run uses two of those.
  speakers(data) {
    const field = setup().voice;
    for (const [language, names] of Object.entries(data.all)) field.value = withSpeakers(field.value, language, names);
    if (state?.run.settings?.speakers?.length) state.run.settings.speakers = data.speakers;
    Config.keep();
    describeVoice();
    $("run-note").hidden = false;
    $("run-note").textContent = `Fixed, and the test is running normally. The speakers in Settings belonged to another model, so we changed them to ones this model knows, in every language. This run uses ${data.speakers.join(" and ")}.`;
  },
  focus(data) { planned(data.card); },
  focus_failed(data) { $("focus-go").disabled = false; problem("focus-problem", data.text); },
  notebook(data) { Learn.opened(data); },
  merged(data) { Learn.merged(data); },
  judged(data) { Learn.judged(data); },
  judge_failed(data) { Learn.failed(); Debug.add("warn", "run", `An answer could not be added to the notebook: ${data.text}`); },
  merge_failed(data) { Learn.failed(); Debug.add("warn", "run", `The team's lessons could not be read: ${data.text}`); },
  notebook_failed(data) { problem("notes-problem", data.text); },
  compare(data) { Learn.compared(data); },
  compared(data) { comparing = false; setupReady(); Learn.finished(data); },
  compare_failed(data) { comparing = false; setupReady(); $("compare-out").replaceChildren(make("p", { className: "problem", textContent: data.text })); },
  sound(data) { if (state) Store.putSound(Evidence.ownerOf(data.name) || state.run.id, data.name, data.bytes).then(() => Evidence.kept(data.name)).catch(() => problem("run-problem", "A clip could not be stored. This browser may be out of space.")); },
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
      Learn.people(state.meta, state.memory[index].entry, data.verdict);
    }
  },
  proof_failed(data) { state?.voting?.out.replaceChildren(make("p", { className: "problem", textContent: data.text })); },
  loop_failed(data) {
    if (data.during !== "loop") { free(); offerUnsure(); return problem("run-problem", data.text); }
    state.going = false;
    setupReady();
    if (!state.cases.length && !state.run.events.some(event => event.kind === "check")) { Suite.finish("A part could not start"); state = null; $("nav-run").hidden = true; location.hash = "new"; return problem("setup-problem", data.text); }
    problem("run-problem", data.text);
    say("The run stopped early.");
    $("stop").hidden = true;
    ended("The run stopped early");
    draw();
  },
  fixed(data) { Trail.fixed(data); },
  fix_failed(data) { Trail.fixed(data); },
  vetted(data) { Trail.vetted(data); },
  vet_failed(data) { Trail.vetted({ ...data, problem: data.text }); },
  calibrated(data) { Trail.calibrated(data); },
  calibrate_failed(data) { Trail.calibrated(data); },
  checked(data) { Config.checked(data); },
  scouted(data) { Hypotheses.scouted(data); },
  paired(data) { Hypotheses.paired(data); },
  pair_failed(data) { Hypotheses.pairFailed(data.text); },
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
  $("findings").querySelectorAll(".engine-only").forEach(node => node.remove());
  ended("You stopped the test");
  draw();
  setupReady();
  boot();
};
$("same-again").onclick = () => {
  const old = state.run.settings, form = setup();
  if (!old) return;
  form.goal.value = old.goal === "sweep" ? "mistakes" : old.goal;
  form.scene.value = old.scene;
  const every = old.every || old.goal === "sweep";
  if (every) tickLanguages(old.language.split(","));
  form.language.value = every ? EVERY : /^random$|,/.test(old.language) ? RANDOM : old.language;
  form.mode.value = !old.live ? "sim" : old.house && Server.may().tests ? "house" : "live";
  for (const name of ["hidden", ...(old.suite ? [] : ["limit"]), "tests", "seed"]) form[name].value = old[name];
  if (old.voice) form.pretend.value = old.voice;
  plan = null;
  drawPlan();
  drawSpeakers();
  form.speaker.value = speakersOf(old.language).includes(old.speakers?.[0]) && old.live ? old.speakers[0] : "";
  const asIt = old => ({ notes: old.notes, wanted: old.wanted, voice: old.voice, speakers: old.speakers, cast: old.cast, language: old.language, queue: old.queue, pairs: old.pairs, every: old.every || old.goal === "sweep", seed: old.seed });
  repeat = asIt(old);
  if (old.suite) { repeat = null; form.goal.value = Suite.ALL; Suite.redo(Object.fromEntries(state.homes.map(home => [home.run.settings.goal, asIt(home.run.settings)]))); form.limit.value = old.suite.limit || form.limit.value; setupReady(); }      // the whole test again, part by part, as each one was
  location.hash = "new";
  goTo("set-review");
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
addEventListener("DOMContentLoaded", () => { Config.wire(); Config.init(); Server.check(); Vault.isOpen().then(Server.show); setupReady(); show(); ownVoice(); boot().catch(error => replies.failed({ text: String(error.message || error) })); });
