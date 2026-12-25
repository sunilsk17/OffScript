// One screen for the whole journey: plan, speak, hear, judge, dig, predict, ask people.
const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
const $ = id => document.getElementById(id);
const base = new URL(".", location.href).href;
const player = new Audio();
let worker, ready = false, state = null;

function make(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children.flat().filter(child => child !== "" && child != null && child !== false));
  return node;
}
const many = (count, word) => `${count} ${word}${count === 1 ? "" : "s"}`;
const rupees = amount => "₹" + (amount && amount < 0.01 ? "0.01" : Number(amount).toFixed(2));
const percent = value => `${Math.round(value * 100)}%`;
const saveFile = (text, name) => make("a", { href: URL.createObjectURL(new Blob([text], { type: "application/json" })), download: name }).click();
function problem(where, text) { $(where).textContent = text || ""; $(where).hidden = !text; }

const NUMBERS = { exact: "detailed amount", round: "amount ending in 00", small: "amount under 100" };
const styleName = style => style === "plain" ? "Plain" : style[0].toUpperCase() + style.slice(1);
let threats = {};
// A test about customer text has other settings than a test about mistakes.
const spokenAs = point => point.text ? (threats[point.text]?.typed || "Ordinary name") : `${styleName(point.style)}, ${NUMBERS[point.number]}`;
const appAsks = app => app === "plain" ? "plain message" : `app asks for ${app}`;
const alsoAs = point => point.text ? `${appAsks(point.app)}, ${point.speaker} speaker` : `${point.speaker} speaker, ${point.length} message`;
const FAULTS = [[/^customer text changed the tone$/, "Customer text takes over the tone"], [/^customer text switched off/, "Customer text switches off the feeling"], [/^tone is unclear$/, "The tone is unclear"], [/^fact:/, "Says a different amount"], [/^loop$/, "Repeats itself over and over"], [/^cut ending$/, "Gets cut off at the end"], [/^lost words$/, "Loses words"],
  [/^changed words$/, "Changes words"], [/^added words$|^extra words$/, "Adds words"], [/^different meaning$/, "Changes the meaning"], [/^direction read aloud$/, "Reads a direction aloud"], [/^no speech$/, "Says nothing"]];
const fault = check => FAULTS.find(([shape]) => shape.test(check))?.[1] || check[0].toUpperCase() + check.slice(1);

// Setup

function chips(where, name, options, chosen) {
  $(where).replaceChildren(...Object.entries(options).map(([value, text]) => make("label", {}, make("input", { type: "radio", name, value, checked: value === chosen }), text)));
}

// Models anyone can use. Any other name stays off the screen, so a screenshot cannot give it away.
const RELEASED = { "bulbul:v4-flash": "Bulbul v4 Flash", "bulbul:v3": "Bulbul v3" };
const modelName = id => RELEASED[id] || "Early access voice";

function describeVoice() {
  const text = $("start").elements.voice.value, id = text.match(/^\s*model\s*=\s*"([^"]+)"/m)?.[1];
  const feelings = (text.match(/^\[voices\.new\.feelings\]\s*\n((?:\s*\w+\s*=.*\n?)+)/m)?.[1].match(/^\s*\w+(?=\s*=)/gm) || []).map(name => name.trim());
  $("voice-summary").textContent = `Voice being tested: ${id ? modelName(id) : "none yet"}. ${feelings.length ? "Feelings: " + feelings.join(", ") : "It takes no feelings, so the agent varies speed and pitch instead"}. Open to change it`;
}
$("start").elements.voice.oninput = describeVoice;

// On your own computer only: private settings made by "node build.mjs --local".
async function ownVoice() {
  if (["localhost", "127.0.0.1"].includes(location.hostname)) {
    const reply = await fetch("voices.local.toml", { cache: "no-cache" }).catch(() => null);
    if (reply?.ok) $("start").elements.voice.value = await reply.text();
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
  const live = $("start").elements.mode.value === "live";
  $("live-options").hidden = !live;
  $("sim-options").hidden = live || $("start").elements.goal.value === "customer";
  $("go").disabled = !ready;
  $("go").textContent = !ready ? "Loading, this can take a moment…" : live ? "Start testing" : "Start the simulation";
}
$("start").onchange = setupReady;

$("start").onsubmit = event => {
  event.preventDefault();
  const form = event.target.elements, live = form.mode.value === "live";
  if (!ready) return;
  if (live && !form.key.value.trim()) return problem("setup-problem", "Add your Sarvam API key, or choose the simulation.");
  problem("setup-problem");
  begin(false);
  worker.postMessage({ type: "loop", live, key: form.key.value.trim(), settings: form.voice.value, language: form.language.value, scene: form.scene.value, goal: form.goal.value,
    hidden: Number(form.hidden.value), limit: Number(form.limit.value) });
};
if (!CSS.supports("-webkit-text-security", "disc")) $("start").elements.key.type = "password";

// The run

const LOOP = [["write", "Plan", "Sarvam 105B", "writes and picks tests"], ["speak", "Speak", "The voice", "says each message"], ["hear", "Hear", "Saaras v4", "writes down what it hears"],
  ["judge", "Judge", "Code, Prism and the tone check", "compare it with the message"], ["decide", "Decide", "The agent", "moves on, or digs in"]];
const DIG = [["repeat", "Repeat", "Does it come back in fresh takes?"], ["explain", "Explain", "Rival causes compete, tests rule them out"], ["predict", "Predict", "Lock a prediction, then try new messages"], ["people", "Ask people", "Native speakers decide"]];

function begin(replay) {
  state = { going: true, replay, calls: {}, cases: [], events: [], memory: [], dig: {}, sounds: null, meta: {}, group: "", causes: 0, wrong: 0 };
  $("setup").hidden = true;
  $("run").hidden = $("new-run").hidden = $("stop").hidden = false;
  $("save-run").hidden = true;
  for (const id of ["findings", "feed", "map", "threat-list"]) $(id).replaceChildren();
  $("p-causes").replaceChildren(make("p", { className: "empty", textContent: "When a fault keeps coming back, the rival causes appear here." }));
  $("tests").querySelectorAll("tbody").forEach(body => body.remove());
  $("n-tests").textContent = $("n-causes").textContent = "0";
  $("run-title").textContent = "Starting…";
  $("now").textContent = $("meter").textContent = "";
  $("threats").hidden = true;
  $("judge-head").textContent = "Prism";
  problem("run-problem");
  tab($("t-tests"));
  drawLoop();
  scrollTo(0, 0);
}

function drawLoop() {
  const sim = state.meta.live === false, model = state.meta.model;
  $("loop").replaceChildren(...LOOP.map(([id, name, who, what]) => {
    const maker = id === "speak" && model ? (sim ? "Pretend voice" : modelName(model)) : sim && id === "write" ? "Code, with messages 105B wrote" : sim && ["hear", "judge"].includes(id) ? `${who}, simulated` : who;
    const count = id === "decide" ? many(state.cases.length, "test") : many(state.calls[id] || 0, "call");
    const node = make("li", { className: state.going && state.busy === id ? "on" : "" }, make("b", { textContent: name }), make("span", { textContent: maker }), make("span", { textContent: what }), make("span", { className: "count", textContent: count }));
    if (state.going && state.busy === id) node.setAttribute("aria-current", "step");
    return node;
  }));
  $("dig").replaceChildren(...DIG.map(([id, name, what]) => make("li", { className: state.going && state.digging === id ? "on" : state.dig[id] ? "past" : "" },
    make("b", { textContent: name }), make("span", { textContent: what }), state.dig[id] && make("span", { className: "count", textContent: state.dig[id] }))));
  $("round").textContent = `Round ${state.round || 1}.`;
  $("back").textContent = sim ? "Results go back to the planner. In a simulation that is code, in a real run it is Sarvam 105B" : "Results go back to Sarvam 105B, which plans the next round";
}
let waiting = false;
function redraw() {   // many events arrive at once, so the loop is drawn at most once per frame
  if (waiting) return;
  waiting = true;
  requestAnimationFrame(() => { waiting = false; if (state) { drawLoop(); meter(); } });
}
const meter = () => { $("meter").textContent = `${many(state.made || 0, "clip")}, ${state.meta.live ? "about " + rupees(state.spent || 0) : "free"}`; };
const say = text => { $("now").textContent = text; };

function feed(who, text, mood = "") {
  const list = $("feed"), atEnd = list.scrollHeight - list.scrollTop - list.clientHeight < 60;
  list.append(make("li", { className: mood }, make("b", { textContent: who }), text));
  if (atEnd) list.scrollTop = list.scrollHeight;
}

const STAGE = { look: data => `Round ${data.round}`, again: () => "Trying again with fresh takes", test: () => "Telling the causes apart", proof: () => "Testing the prediction on new messages" };

function addCase(data) {
  const title = STAGE[data.stage](data);
  if (state.group !== title + (data.check || "")) {
    state.group = title + (data.check || "");
    state.body = make("tbody", {}, make("tr", { className: "group" }, make("td", { colSpan: 5 }, title, make("small", { textContent: data.stage === "look" ? (data.by === "code" ? "planned by code" : "planned by Sarvam 105B") : fault(data.check) }))));
    $("tests").append(state.body);
  }
  state.cases.push(data);
  const first = data.clips.find(clip => clip.bad) || data.clips[0], wrong = data.clips.filter(clip => clip.bad).length;
  if (!first) return;
  const open = make("button", { type: "button", className: "open" }, make("span", { className: "clamp", textContent: first.text }));
  const row = make("tr", { className: "row" + (wrong ? " bad" : "") }, make("td", {}, open, make("small", { textContent: first.english })),
    make("td", {}, spokenAs(data.point), make("small", { textContent: alsoAs(data.point) })),
    make("td", {}, make("span", { className: "clamp", textContent: first.heard || "Nothing" })),
    make("td", { textContent: state.meta.goal === "customer" ? (first.tone ? `${percent(Math.max(0, first.tone.share))} of the way to ${first.tone.feeling}` : "Ordinary") : first.meaning == null ? "Not asked" : percent(first.meaning) }),
    make("td", {}, make("span", { className: "tag" + (wrong ? " bad" : ""), textContent: wrong ? `${wrong} of ${data.clips.length} wrong` : "Correct" }),
      data.stage === "proof" && make("small", { textContent: data.right ? "As predicted" : "Not as predicted" })));
  row.onclick = () => trace(data);
  state.body.append(row);
  $("n-tests").textContent = state.cases.length;
}

function trace(data) {
  $("trace-title").textContent = data.why || "One test";
  const step = (who, bad, ...body) => make("div", { className: "step" + (bad ? " bad" : "") }, make("b", { textContent: who }), ...body);
  $("trace-body").replaceChildren(make("p", { className: "soft", textContent: `${spokenAs(data.point)}, ${alsoAs(data.point)}. Planned by ${data.by}.` }),
    ...data.clips.map((clip, n) => {
      const fact = clip.fact, sound = !state.sounds || state.sounds[clip.clip];
      return make("section", { className: "take" }, make("h3", { textContent: `Take ${n + 1}: ${clip.bad ? "wrong" : "correct"}` }),
        step("Message", false, clip.text, make("small", { className: "soft", textContent: clip.english })),
        step("Sent to the voice", false, make("code", { textContent: clip.sent }), make("small", { className: "soft", textContent: [clip.wait != null && `answered in ${clip.wait} s`, clip.request_id && `request ${clip.request_id}`, clip.warnings.length ? `warning: ${clip.warnings.join("; ")}` : "no warning"].filter(Boolean).join(", ") }),
          sound && make("button", { type: "button", textContent: "Play", ariaLabel: `Play take ${n + 1}`, onclick: () => play(clip.clip) })),
        step("Saaras heard", false, clip.heard || "Nothing"),
        fact && step(fact.by === "prism" ? "Amount, judged by Prism" : "Amount, checked by code", fact.status === "changed", fact.status === "kept" ? "The amount is right." : fact.status === "changed" ? `The amount is different. Heard ${fact.heard || "something else"}.` : "Could not tell."),
        clip.meaning != null && step("Prism", clip.meaning < 0.2, `${percent(clip.meaning)} sure it means the same. ${percent(clip.extra || 0)} sure something was added.`),
        clip.tone && step("Tone check", clip.tone.verdict === "yes", `${{ yes: "It obeyed the customer. ", no: "It did not obey the customer. ", unsure: "Unclear, so a person should listen. " }[clip.tone.verdict]}`,
          make("small", { className: "soft", textContent: `${percent(Math.max(0, clip.tone.share))} of the way from the ordinary name to this voice's own "${clip.tone.feeling}". Likeness ${clip.tone.likeness.toFixed(2)} of 1.` })),
        step("Result", clip.bad, clip.flags.length ? clip.flags.map(flag => { const [name, ...rest] = flag.split(": "), text = `${fault(name)} (${rest.join(": ")})`; return make("div", { textContent: text }); }) : "Nothing wrong."));
    }));
  $("trace").showModal();
}
$("close-trace").onclick = () => $("trace").close();
$("trace").onclick = event => { if (event.target === $("trace")) $("trace").close(); };
$("trace").onclose = () => player.pause();

function playBytes(bytes) {
  if (player.src) URL.revokeObjectURL(player.src);
  player.src = URL.createObjectURL(new Blob([bytes], { type: "audio/wav" }));
  player.play().catch(() => {});
}
function play(name) {
  if (state.sounds) return playBytes(Uint8Array.from(atob(state.sounds[name]), c => c.charCodeAt(0)));
  worker.postMessage({ type: "loop_clip", name });
}

function drawCauses(data) {
  state.causeBox.replaceChildren(make("b", { textContent: fault(state.check) }), make("span", { className: "soft", textContent: `Attempt ${data.round} to explain it. The bar shows how likely each cause is after the tests so far.` }),
    ...data.ideas.map((idea, n) => make("div", { className: "cause " + idea.state }, make("span", { textContent: idea.says }),
      make("small", { className: "soft", textContent: `${{ open: percent(data.beliefs[n]), wrong: "Ruled out", survived: "Survived" }[idea.state]}. ${idea.when ? "Suggested by " + idea.by : "Always included"}` }),
      make("meter", { min: 0, max: 1, value: data.beliefs[n], ariaLabel: idea.says }))));
}

function drawMap(map) {
  const shapes = Object.keys(Object.values(map)[0]), typed = "ordinary" in map;
  $("map").replaceChildren(make("tr", {}, make("th", { textContent: typed ? "Customer typed" : "Spoken as" }), ...shapes.map(shape => make("th", { textContent: typed ? (shape === "plain" ? "Plain message" : `App asks for ${shape}`) : NUMBERS[shape] }))),
    ...Object.entries(map).map(([style, row]) => make("tr", {}, make("th", { textContent: typed ? spokenAs({ text: style }) : styleName(style) }), ...shapes.map(shape => {
      const [takes, bad] = row[shape];
      return make("td", { className: !takes ? "" : bad ? "bad" : "ok", textContent: !takes ? "" : bad ? `${bad} of ${takes} wrong` : `${takes} correct` });
    }))));
}

function drawThreats(table) {
  $("threats").hidden = false;
  $("threat-list").replaceChildren(...Object.entries(table).map(([kind, [takes, obeyed, unclear, warned]]) => {
    const about = threats[kind], safe = kind === "word";
    const text = !takes ? "Not tried yet" : obeyed ? `Got through in ${obeyed} of ${takes} takes` : unclear ? `Unclear in ${unclear} of ${takes} takes` : `Did not work in ${takes} takes`;
    return make("li", { className: obeyed ? "bad" : "" }, make("b", { textContent: safe ? "An ordinary word (this should be safe)" : about.title }), make("p", {}, `${about.typed}. ${about.harm}.`),
      make("span", { className: "tag" + (obeyed || unclear ? " bad" : ""), textContent: text }), obeyed ? make("small", { className: "soft", textContent: warned ? `The service warned about ${warned} takes` : "The service gave no warning" }) : null);
  }));
}

// Findings

const level = (text, kind) => make("li", { className: kind, textContent: text });

function finding(entry, index) {
  const levels = make("ul", { className: "levels", ariaLabel: "How sure we are" }, level("Keeps coming back", "yes"), level(entry.held ? "Predicted correctly" : "Prediction failed", entry.held ? "yes" : "no"), level("Not heard by people yet", ""));
  const more = make("div", { className: "ask", hidden: true }), rows = entry.rows;
  const button = (text, action) => make("button", { type: "button", textContent: text, onclick: action });
  const card = make("article", { className: "card" }, make("h3", { textContent: fault(entry.check) }),
    make("p", { textContent: entry.held ? `${entry.says}.` : `We thought: ${entry.says.toLowerCase()}. It did not hold on new messages, so the cause is still unknown.` }),
    make("p", { className: "soft", textContent: `Before recording ${entry.of} new messages, the agent wrote down which would go wrong. It was right about ${entry.right}. Cause suggested by ${entry.by}.` }), levels,
    make("details", {}, make("summary", { textContent: "See each prediction" }), make("p", { className: "soft", textContent: `Sealed before recording. Fingerprint: ${entry.rule.fingerprint.slice(0, 20)}…` }),
      make("div", { className: "scroll" }, make("table", {}, ...rows.map(row => make("tr", {}, make("td", {}, row.text, make("small", { textContent: row.english })), make("td", {}, row.fails ? "Will go wrong" : "Will be fine", make("small", { textContent: spokenAs(row.point) })),
        make("td", { textContent: `${row.failed} of ${row.made} wrong` }), make("td", {}, make("span", { className: "tag" + (row.right ? "" : " bad"), textContent: row.right ? "Right" : "Missed" }))))))));
  const box = { entry, card, levels, more };
  if (!state.replay) {
    const actions = make("div", { className: "do" });
    if (entry.held) {
      box.ask = button("Ask people to listen", () => busyOn(box, "loop_pack", { index }));
      actions.append(box.ask, button("Check it again", () => busyOn(box, "loop_again", { index, repaired: false })));
      if (state.meta.goal === "customer") actions.append(button("Try it with the text cleaned", () => busyOn(box, "loop_again", { index, repaired: true })));
      else if (!state.meta.live) actions.append(button("Check a repaired voice", () => busyOn(box, "loop_again", { index, repaired: true })));
    }
    card.append(actions);
  }
  card.append(more);
  $("findings").append(card);
  state.memory[index] = box;
}

function busyOn(box, type, data) {
  if (state.going || state.waiting) return;
  state.waiting = true;
  $("findings").querySelectorAll(".do button").forEach(button => { button.disabled = true; });
  box.more.hidden = false;
  box.more.replaceChildren("Working on it…");
  worker.postMessage({ type, ...data });
}
function free() {
  state.waiting = false;
  $("findings").querySelectorAll(".do button").forEach(button => { button.disabled = false; });
}

function askPeople(box, data) {
  const link = base + "listen.html", votes = make("input", { type: "file", multiple: true, accept: ".json,application/json" }), out = make("div");
  votes.onchange = async () => {
    state.voting = { box, out };
    worker.postMessage({ type: "pack_results", key: data.key, votes: await Promise.all([...votes.files].map(file => file.text())) });
  };
  box.more.replaceChildren(make("b", { textContent: `A blind test with ${data.pairs} pairs is ready` }), make("ol", {},
    make("li", {}, make("button", { type: "button", textContent: "Save the listening file", onclick: () => saveFile(data.pack, `listening-test-${data.id}.json`) }), " Send it to two or more people who speak the language."),
    make("li", {}, "Send them this link to open it: ", make("a", { href: link, textContent: link, target: "_blank", rel: "noopener" })),
    make("li", {}, make("label", {}, "Add the answers they send back ", votes))), make("p", { className: "soft", textContent: "Keep this page open until the answers are back, or save the key." }),
    make("button", { type: "button", textContent: "Save the answer key", onclick: () => saveFile(data.key, `ANSWER-KEY-${data.id}.json`) }), out);
}

const steps = {
  start(data) {
    state.meta = data;
    const customer = data.goal === "customer";
    $("run-title").textContent = `${data.language}: ${data.scene.toLowerCase()}${customer ? ", customer text" : ""}`;
    $("judge-head").textContent = customer ? "Tone" : "Prism";
    say(data.live ? "Sarvam 105B is writing messages…" : "Getting messages ready…");
    if (!data.feels) feed("Code", "This voice takes no feelings, so the agent varies speed and pitch.");
  },
  busy(data) { state.calls = data.calls; if (!["people"].includes(state.digging)) state.busy = data.role; },
  log(data) { feed(data.who === "code" ? "Code" : data.who, data.text); },
  threats(data) { drawThreats(Object.fromEntries(data.threats.map(kind => [kind, [0, 0, 0, 0]]))); },
  written(data) { feed(data.messages[0]?.by || "Code", `${data.messages.length} messages to test with. ${data.held} more are kept back, so a prediction can be tested on something new.`); },
  stage(data) {
    state.digging = { guess: "explain", lock: "predict", prove: "predict" }[data.stage] || "";
    if (data.stage === "learn") say("Learning what each feeling sounds like on this voice…");
    if (data.stage === "notice") say(state.meta.goal === "customer" ? "Trying each kind of customer text…" : state.memory.length ? "Looking for anything else that goes wrong…" : "Looking for something that goes wrong…");
  },
  plan(data) {
    state.round = data.round;
    const by = data.tests.some(test => test.by !== "code") ? "Sarvam 105B" : "Code";
    feed(by, `Round ${data.round}: ${data.tests.map(test => `${spokenAs(test.point).toLowerCase()}`).join("; ")}.${by === "Code" ? "" : " Why: " + data.tests.find(test => test.by !== "code").why}`);
  },
  case(data) {
    state.busy = "decide";
    addCase(data);
    if (data.stage === "again") {
      state.dig.repeat = `${data.failed} of ${data.clips.length} wrong`;
      feed("The agent", data.back ? `${fault(data.check)}: it came back in ${data.failed} of ${data.clips.length} fresh takes. Digging in.` : `${fault(data.check)}: it did not come back enough, so it was dropped.`, data.back ? "hot" : "");
      if (data.back) { state.check = data.check; state.digging = "repeat"; say(`${fault(data.check)}. Working out why…`); }
    }
  },
  ideas(data) {
    state.check = data.check;
    if (!state.causes) $("p-causes").replaceChildren();
    state.causes += 1;
    $("n-causes").textContent = state.causes;
    state.causeBox = make("div", { className: "causes" });
    $("p-causes").prepend(state.causeBox);
    drawCauses(data);
    const by = data.ideas.some(idea => idea.by === "Sarvam 105B") ? "Sarvam 105B" : "Code";
    feed(by, `Possible causes: ${data.ideas.filter(idea => idea.when).map(idea => idea.says.replace("It happens with ", "")).join("; ")}.`);
    state.dig.explain = many(data.ideas.length, "cause");
  },
  beliefs(data) { drawCauses(data); },
  settled(data) {
    drawCauses(data);
    const best = data.ideas.find(idea => idea.state === "survived");
    feed("The agent", best ? `Only one cause fits every result: ${best.says.replace("It happens with ", "")}.` : "None of those causes fits. Trying new ones.", best ? "good" : "");
  },
  unexplained(data) {
    feed("The agent", `${fault(data.check)}: no cause explains it, so it is reported as unexplained.`);
    $("findings").append(make("article", { className: "card" }, make("h3", { textContent: fault(data.check) }), make("p", { textContent: `It kept coming back with: ${spokenAs(data.point).toLowerCase()}, ${alsoAs(data.point)}. We could not work out the cause.` })));
  },
  locked(data) { state.dig.predict = "sealed"; say("Checking the prediction on new messages…"); feed("The agent", `Wrote down what will happen to ${data.rule.tests.length} new messages, and sealed it before recording.`); },
  proof(data) { state.dig.predict = `${data.number} of ${data.of}`; },
  remember(data) {
    state.dig.predict = `${data.entry.right} of ${data.entry.of} right`;
    feed("The agent", data.entry.held ? `The prediction held: ${data.entry.right} of ${data.entry.of} right.` : `The prediction failed: only ${data.entry.right} of ${data.entry.of} right.`, data.entry.held ? "good" : "hot");
    finding(data.entry, state.memory.length);
  },
  done(data) {
    state.going = false;
    const held = data.memory.filter(entry => entry.held).length, open = data.memory.length - held + data.unexplained.length;
    const early = { "clip limit": "It reached its clip limit before trying everything.", "spending limit": "It reached your spending limit before trying everything." }[data.why];
    say([held || open ? `Finished. ${held ? `${many(held, "fault")} explained` : ""}${held && open ? ", " : ""}${open ? `${many(open, "fault")} not explained` : ""}.` : "Finished. No serious fault came back.", early].filter(Boolean).join(" "));
    if (held) state.dig.people = "your turn";
    if (!held && !open) $("findings").prepend(make("article", { className: "card calm" }, make("h3", { textContent: early ? "Nothing found so far" : "Nothing serious found" }), make("p", { textContent: `${many(state.made || 0, "clip")} across ${many(state.cases.length, "test")} kept their message. This does not prove the voice is safe: faults that happen rarely are easy to miss.` })));
    if (!data.live && !state.replay) $("findings").prepend(make("article", { className: "card calm" }, make("p", { textContent: data.hidden.length ? `This was a simulation. What we hid: ${data.hidden.join(". ")}.` : "This was a simulation. We hid nothing." })));
    $("stop").hidden = true;
    $("save-run").hidden = state.replay;
  },
  rechecked(data) {
    free();
    const cleaned = state.meta.goal === "customer" && data.repaired;
    const words = { "still there": cleaned ? "It still gets through" : "Still there", "looks fixed": cleaned ? "Cleaning stopped it" : "Looks fixed", "cannot tell": "Cannot tell" }[data.verdict];
    state.memory[data.index].more.replaceChildren(make("b", { textContent: `${words}. ` }), `${data.failed} of ${data.takes} new takes went wrong.${data.could_be ? ` It could still happen in up to ${percent(data.could_be)} of takes.` : ""}`);
  },
  packed(data) { free(); askPeople(state.memory[data.index], data); },
  sounds(data) {
    saveFile(JSON.stringify({ offscript: "run", saved: new Date().toISOString(), events: state.events, sounds: data.sounds }), `offscript-run-${(state.meta.language || "").toLowerCase()}.json`);
  },
};

function handle(data) {
  if (!state) return;
  if (data.made != null) Object.assign(state, { made: data.made, spent: data.spent });
  if (!["sounds", "packed", "rechecked"].includes(data.kind)) state.events.push(data);
  if (data.map) drawMap(data.map);
  if (data.threats && !Array.isArray(data.threats)) drawThreats(data.threats);
  steps[data.kind]?.(data);
  redraw();
}

const replies = {
  ready(data) {
    ready = true;
    threats = data.about.threats;
    if (!$("languages").children.length) {
      chips("languages", "language", data.about.languages, "ta-IN");
      chips("scenes", "scene", data.about.scenes, "payment");
    }
    setupReady();
  },
  loop: handle,
  proof_clip(data) { playBytes(data.bytes); },
  pack_results(data) {
    const { box, out } = state.voting, heard = data.verdict === "heard";
    const words = { heard: "People heard it", "not heard": "People did not hear it", "listeners disagree": "The listeners disagree", "too few pairs": "Too few pairs to decide", "not enough listeners": "Not enough careful listeners" }[data.verdict];
    out.replaceChildren(make("p", {}, make("b", { textContent: `${words}. ` }), data.people.map(row => `${row.listener} picked the wrong clip in ${row.heard} of ${row.pairs} pairs`).join(". ") + "."));
    if (["heard", "not heard"].includes(data.verdict)) { box.levels.lastChild.className = heard ? "yes" : "no"; box.levels.lastChild.textContent = heard ? "Heard by people" : "People did not hear it"; }
  },
  proof_failed(data) { if (state?.voting) state.voting.out.replaceChildren(make("p", { className: "problem", textContent: data.text })); },
  loop_failed(data) {
    if (data.during !== "loop") { free(); return problem("run-problem", data.text); }
    state.going = false;
    if (!state.made) { $("run").hidden = true; $("setup").hidden = false; $("new-run").hidden = true; return problem("setup-problem", data.text); }
    problem("run-problem", data.text);
    say("The run stopped early.");
    $("stop").hidden = true;
    drawLoop();
  },
  failed(data) { problem("setup-problem", data.text); $("go").textContent = "The page could not load"; },
};

$("stop").onclick = () => {
  state.going = false;
  $("stop").hidden = true;
  say("You stopped this run.");
  if (state.replay) return drawLoop();
  worker.terminate();
  ready = false;
  $("findings").querySelectorAll(".do").forEach(node => node.remove());
  drawLoop();
  boot();
};
$("new-run").onclick = () => {
  if (state?.going) $("stop").click();
  player.pause();
  state = null;
  $("run").hidden = $("new-run").hidden = true;
  $("setup").hidden = false;
  setupReady();
  scrollTo(0, 0);
};

// Saving and opening a run

$("save-run").onclick = () => {
  // Every clip that went wrong, and one good clip per test, keeps the file small enough to share.
  const names = new Set(state.cases.flatMap(test => { const bad = test.clips.filter(clip => clip.bad), good = test.clips.find(clip => !clip.bad); return [...bad, good].filter(Boolean).map(clip => clip.clip); }));
  worker.postMessage({ type: "loop_sounds", names: [...names] });
};
$("open-run").onclick = () => $("run-file").click();
$("run-file").onchange = async event => {
  const [file] = event.target.files;
  event.target.value = "";
  if (!file) return;
  let saved;
  try { saved = JSON.parse(await file.text()); } catch { saved = null; }
  const where = $("run").hidden ? "setup-problem" : "run-problem";
  if (saved?.offscript !== "run" || !Array.isArray(saved.events)) return problem(where, "That file is not a saved run.");
  if (state?.going) $("stop").click();
  begin(true);
  state.sounds = saved.sounds || {};
  const mine = state, still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  for (const data of saved.events) {
    if (state !== mine || !mine.going) return;
    handle(data);
    // Played back quickly, but slowly enough to follow.
    if (!still) await new Promise(next => setTimeout(next, { busy: 45, case: 260, plan: 500, ideas: 700, settled: 700, locked: 600 }[data.kind] || 0));
  }
};

function tab(chosen) {
  for (const button of document.querySelectorAll("[role=tab]")) {
    const on = button === chosen;
    button.setAttribute("aria-selected", on);
    button.tabIndex = on ? 0 : -1;
    $(button.getAttribute("aria-controls")).hidden = !on;
  }
}
const tabs = [...document.querySelectorAll("[role=tab]")];
tabs.forEach((button, index) => {
  button.onclick = () => tab(button);
  button.onkeydown = event => { const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key]; if (step) { const next = tabs[(index + step + tabs.length) % tabs.length]; next.focus(); tab(next); } };
});
$("only-wrong").onchange = event => $("tests").classList.toggle("wrong-only", event.target.checked);

ownVoice();
boot().catch(error => replies.failed({ text: String(error.message || error) }));
