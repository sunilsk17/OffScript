const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/";
const $ = id => document.getElementById(id);
const base = new URL(".", location.href).href;
let worker, planted = {}, run = null, report = "";
let clips = new Map();  // every clip of the last run on a real voice, by file name
const player = new Audio();

function make(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

// The worker starts from a blob so that this page's security policy applies inside it too.
async function boot() {
  const code = await (await fetch("live/worker.js", { cache: "no-cache" })).blob();
  worker = new Worker(URL.createObjectURL(new Blob([code], { type: "text/javascript" })));
  worker.onmessage = ({ data }) => heard[data.type]?.(data);
  worker.onerror = event => heard.failed({ text: event.message || "The page could not start." });
  worker.postMessage({ type: "load", base, pyodide: PYODIDE });
}

function buttons(text, enabled) {
  document.querySelectorAll(".go").forEach(button => { button.textContent = text; button.disabled = !enabled; });
}

const heard = {
  ready(data) {
    if (!Object.keys(planted).length) {
      planted = data.planted;
      $("switches").replaceChildren(...Object.entries(planted).map(([name, text]) =>
        make("label", {}, make("input", { type: "checkbox", name, checked: ["digits", "invisible", "question"].includes(name) }), text)));
    }
    buttons("Start the hunt", true);
    tidy();
    askBefore();
  },
  progress(data) {
    run.made = data.made;
    run.spent = data.spent;
    headline();
  },
  log(data) {
    const feed = $("feed"), row = make("li", { textContent: data.text });
    if (/^(Problem found|FOUND)/.test(data.text)) row.className = "hit";
    const atEnd = feed.scrollHeight - feed.scrollTop - feed.clientHeight < 40;
    feed.append(row);
    if (atEnd) feed.scrollTop = feed.scrollHeight;
  },
  finding(data) {
    data.card = card(data);
    for (const name of data.bad) clips.get(name)?.row.classList.add("hit");
    run.found.push(data);
    data.bugs.forEach(tick);
    $(data.about_apps ? "app-findings" : "findings").append(data.card);
    sections();
    headline();
  },
  checked(data) {
    const note = $("before");
    note.hidden = false;
    note.className = "before " + (data.problem ? "stop" : data.feelings.length ? "fine" : "");
    if (data.problem) note.replaceChildren(make("b", { textContent: "This will not start yet. " }), data.problem);
    else if (data.feelings.length) note.replaceChildren(make("b", { textContent: "This run tests feelings: " }), data.feelings.join(", ") + ".");
    else note.replaceChildren(make("b", { textContent: "Feelings will not be tested in this run. " }), noFeelings(data.model) + " It will check speed, loudness, pitch and phone sound. ", HOW_TO_ADD);
  },
  done(data) {
    report = data.report;
    $("save").hidden = false;
    data.results.forEach((result, index) => {
      const found = run.found[index];
      found.weak = result === "weak";
      if (found.weak) {
        found.card.prepend(make("p", { className: "note", textContent: "Weak sign. It came back, but that could be luck after this many checks." }));
        found.card.parentNode.append(found.card);  // weak ones go last
      }
    });
    for (const name of data.accepted) {
      if (name === "unknown voice") tick("contract");
      $("findings").prepend(make("article", { className: "finding" }, make("h3", { textContent: "Bad request accepted without an error" }),
        make("p", { textContent: `The voice answered normally to a request with this mistake: ${name}.` })));
    }
    sections();
    finish(data);
  },
  failed(data) {
    if (run) finish({ failed: data.text });
    else buttons(data.text, false);
  },
  cleaned(data) { $("cleaned").textContent = data.text; },
  take: addClip,
};

function tick(bug) {
  const item = document.querySelector(`#caught [data-bug="${bug}"]`);
  if (item && !item.classList.contains("yes")) {
    item.className = "yes";
    item.prepend("Caught: ");
  }
}

const noFeelings = model => `That is our main test, but ${/bulbul:v4-flash$/.test(model) ? "Bulbul v4 Flash takes no stage directions" : "the voice settings list no stage directions"}, so the agents cannot ask for an angry or sad voice.`;
const HOW_TO_ADD = "Do you have a model that takes them? Open Voice settings, put it in, and write its directions under [voices.new.feelings].";

const many = (count, word) => `${count} ${word}${count === 1 ? "" : "s"}`;
const list = items => items.length < 2 ? items.join("") : items.slice(0, -1).join(", ") + " and " + items.at(-1);
const rupees = amount => "₹" + (amount && amount < 0.01 ? "0.01" : amount.toFixed(2));

function sections() {
  $("found").hidden = !$("findings").children.length;
  $("for-apps").hidden = !$("app-findings").children.length;
}

function headline(text) {
  const problems = run.found.filter(found => !found.about_apps).length, apps = run.found.length - problems;
  $("headline").textContent = text || `Listening… ${many(run.made, "clip")}, ${many(problems, "problem")} so far${apps ? `, ${apps} for apps to fix` : ""}${run.practice ? "" : `, about ${rupees(run.spent)} spent`}`;
}

// When a run ends: first the verdict, then what was tested, what was not, and what it cost.
function finish(data) {
  $("stop").hidden = true;
  buttons("Start again", true);
  $("steps").open = false;
  const solid = run.found.filter(found => !found.about_apps && !found.weak), missing = notTested(data);
  if (data.failed) {
    headline(run.made ? `The run stopped after ${many(run.made, "clip")}` : "The run did not start");
    warn(data.failed + (run.found.length ? " What it found until then is below." : ""));
    rows(run.made && !run.practice ? [["Cost", `About ${rupees(run.spent)} so far.`]] : []);
  } else if (!data.ways.length) {
    headline("Nothing could be tested");
    warn(data.error || data.stopped);
    rows([["Cost", cost(data)]]);
  } else {
    const problems = solid.length + data.accepted.length;
    if (run.practice) practiceVerdict(data);
    else {
      headline(`${problems ? many(problems, "problem") : "No problems"} found in ${data.lines < data.all_lines ? `the ${many(data.lines, "line")} it got to` : run.own ? (data.all_lines === 1 ? "your line" : `your ${data.all_lines} lines`) : `our ${many(data.all_lines, "test line")}`}`);
      if (!data.felt) warn("Feelings such as angry or sad were not tested. That is our main test. See \u201cNot tested\u201d below.");
    }
    rows([
      ["Tested", `${many(data.made, "clip")}. The ${data.all_lines === 1 ? "line was" : "lines were"} spoken ${list(data.ways)}.`
        + (data.lines < data.all_lines ? ` ${data.lines} of ${data.all_lines} lines were reached.` : "")
        + (data.wordless ? " The voice also got requests with no words in them, to see if it makes something up." : "")],
      ["Not tested", missing],
      ["Suspicions", suspicions(data)],
      ["Bad requests", data.accepted.length ? `${data.accepted.length} of ${data.refused[1]} were accepted without an error. See below.`
        : data.refused[1] ? `All ${data.refused[1]} were refused, as they should be.` : ""],
      ["Cost", run.practice ? "Nothing. The practice voice is free." : cost(data)],
    ]);
  }
  run = null;
  if (!data.closed) { tidy(); askBefore(); }
  if (!$("hunt").classList.contains("away")) $("hunt").scrollIntoView({ behavior: calm() });
}

function practiceVerdict(data) {
  const caught = new Set(run.found.filter(found => !found.weak).flatMap(found => found.bugs));
  if (data.accepted.includes("unknown voice")) caught.add("contract");
  const imagined = run.found.filter(found => !found.weak && !found.about_apps && !found.bugs.some(bug => run.bugs.includes(bug))).length;
  const right = run.bugs.filter(bug => caught.has(bug)).length;
  if (run.bugs.length) headline(`The agents caught ${right} of the ${many(run.bugs.length, "fault")} you hid`);
  else headline(imagined ? `You hid nothing, but the agents reported ${many(imagined, "problem")}` : "You hid nothing, and the agents found no fault in the voice");
  if (run.bugs.length && imagined) warn(`It also reported ${many(imagined, "problem")} you did not hide.`);
}

function notTested(data) {
  if (!data.ways) return [];
  const out = [];
  if (!data.feelings.length) out.push(`Feelings. ${noFeelings(data.model)} ${HOW_TO_ADD}`);
  else if (!data.felt) out.push("Feelings, our main test. The run ended before it got to them.");
  if (data.left) out.push(`${data.left} of ${data.cells} planned checks. ${run.practice ? "The demo stops after about 800 clips." : `Why: ${data.stopped}.${/^limit/i.test(data.stopped) ? " A higher limit gets further." : ""}`}`);
  if (data.open.length) out.push(`${many(data.open.length, "suspicion")} could not be settled before the run ended: ${list(data.open.slice(0, 3).map(([check, label]) => `${title(check).toLowerCase()} (${label})`))}.`);
  if (data.errors) out.push(`${many(data.errors, "request")} failed. The first error was: ${data.error || "no answer"}.`);
  return out;
}

function suspicions(data) {
  const weak = run.found.filter(found => found.weak).length, sure = run.found.length - weak, out = [];
  if (sure) out.push(`${many(sure, "suspicion")} came back in new clips, so ${sure === 1 ? "it is" : "they are"} listed below.`);
  if (data.dropped.length) {
    const shown = data.dropped.slice(0, 2).map(([check, label, failed, takes]) => `\u201c${title(check)}\u201d came back in only ${failed} of ${takes} new clips (${label})`);
    out.push(`${many(data.dropped.length, "suspicion")} checked again with new clips and dropped. ${data.dropped.length > 2 ? "For example, " : ""}${list(shown)}.`);
  }
  if (weak) out.push(`${many(weak, "weak sign")}, listed last. Worth a listen, not proof.`);
  return out.length || data.open.length ? out : ["Nothing looked wrong, so nothing needed a second look."];
}

function cost(data) {
  if (!data.spent) return "Nothing.";
  return `About ${rupees(data.spent)} of your ${rupees(data.limit)} limit.${data.price_known ? "" : " The settings give no price, so this is a high guess."}`;
}

function warn(text) {
  $("but").textContent = text;
  $("but").hidden = false;
}

function rows(pairs) {
  const nodes = pairs.map(([name, value]) => [name, [value].flat().filter(Boolean)]).filter(([, value]) => value.length)
    .flatMap(([name, value]) => [make("dt", { textContent: name }), make("dd", {}, ...value.map(text => make("p", { textContent: text })))]);
  $("summary").replaceChildren(...nodes);
  $("summary").hidden = !nodes.length;
}

function calm() {
  return matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
}

// Clips

function play(name) {
  const clip = clips.get(name);
  player.src = clip.url;
  player.play();
  document.querySelectorAll("#clips .on").forEach(row => row.classList.remove("on"));
  clip.row.classList.add("on");
}

function addClip(data) {
  const key = data.line + "\n" + data.asked, take = [...clips.values()].filter(clip => clip.key === key).length + 1;
  const asked = data.asked + (take > 1 ? `, take ${take}` : "");
  const row = make("li", {}, make("button", { type: "button", textContent: "Play", onclick: () => play(data.name), ariaLabel: `Play ${asked}: ${data.line}` }),
    make("span", {}, make("b", { textContent: asked }), make("br"), data.heard ? "Heard: " + data.heard : "No words heard"));
  let group = [...$("clips").children].find(node => node.dataset.line === data.line);
  if (!group) {
    group = make("section", {}, make("h4", { textContent: data.line.trim() || "No words" }), make("ol"));
    group.dataset.line = data.line;
    $("clips").append(group);
  }
  group.lastChild.append(row);
  const blob = new Blob([data.bytes], { type: "audio/wav" });
  clips.set(data.name, { ...data, bytes: data.bytes, key, asked, row, url: URL.createObjectURL(blob) });
  $("listen").hidden = false;
  $("clip-count").textContent = `Listen to ${clips.size === 1 ? "the clip" : `all ${clips.size} clips`}`;
}

function forgetClips() {
  player.pause();
  clips.forEach(clip => URL.revokeObjectURL(clip.url));
  clips = new Map();
  $("clips").replaceChildren();
  $("listen").hidden = true;
  $("listen").open = false;
}

const CRC = Array.from({ length: 256 }, (_, n) => { for (let i = 0; i < 8; i++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });

// A plain zip file without compression, since sound hardly shrinks anyway.
function zip(files) {
  const parts = [], index = [], text = new TextEncoder();
  let at = 0;
  const words = (...pairs) => { const bytes = []; for (const [value, size] of pairs) for (let i = 0; i < size; i++) bytes.push((value >>> (8 * i)) & 255); return new Uint8Array(bytes); };
  for (const [name, bytes] of files) {
    const title = text.encode(name);
    let crc = 0xffffffff;
    for (const byte of bytes) crc = CRC[(crc ^ byte) & 255] ^ (crc >>> 8);
    const about = [[20, 2], [0x800, 2], [0, 2], [0, 2], [0x21, 2], [(crc ^ 0xffffffff) >>> 0, 4], [bytes.length, 4], [bytes.length, 4], [title.length, 2], [0, 2]];
    parts.push(words([0x04034b50, 4], ...about), title, bytes);
    index.push(words([0x02014b50, 4], [20, 2], ...about, [0, 2], [0, 2], [0, 2], [0, 4], [at, 4]), title);
    at += 30 + title.length + bytes.length;
  }
  const size = index.reduce((sum, part) => sum + part.length, 0);
  return new Blob([...parts, ...index, words([0x06054b50, 4], [0, 2], [0, 2], [files.length, 2], [files.length, 2], [size, 4], [at, 4], [0, 2])], { type: "application/zip" });
}

$("save-clips").onclick = () => {
  const files = [], table = [["file", "script", "asked for", "heard", "request id"]];
  [...clips.values()].forEach((clip, number) => {
    const name = `${String(number + 1).padStart(3, "0")}-${clip.asked.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60)}.wav`;
    files.push([name, clip.bytes]);
    table.push([name, clip.line, clip.asked, clip.heard, clip.request_id]);
  });
  const sheet = table.map(row => row.map(cell => String(cell).replace(/\s+/g, " ")).join("\t")).join("\n") + "\n";
  files.push(["clips.tsv", new TextEncoder().encode("\ufeff" + sheet)]);
  make("a", { href: URL.createObjectURL(zip(files)), download: "offscript-clips.zip" }).click();
};

const TITLES = [
  [/^fact:(.*)/, m => `Said a different ${m[1]}`], [/^setting ignored:(.*)/, m => `Asked for ${m[1]}, nothing changed`],
  [/^loop$/, () => "Repeated a phrase over and over"], [/^customer text changed the voice/, () => "A stage direction inside customer text took effect"],
];

function title(check) {
  const [match, words] = TITLES.map(([shape, words]) => [check.match(shape), words]).find(([match]) => match) || [];
  return match ? words(match) : check[0].toUpperCase() + check.slice(1);
}

function card(data) {
  const rows = [["Script", data.line], ["Heard", data.heard && data.heard !== data.line ? data.heard : ""], ["Asked for", data.asked],
    ["Works instead", data.workaround]].filter(([, value]) => value);
  const plain = data.plain_takes ? `, against ${data.plain_failed} of ${data.plain_takes} for the plain line` : "";
  const node = make("article", { className: "finding" }, make("h3", { textContent: title(data.check) }),
    make("p", { textContent: `Failed ${data.failed} of ${data.takes} fresh takes${plain}.` }),
    make("dl", {}, ...rows.flatMap(([name, value]) => [make("dt", { textContent: name }), make("dd", { textContent: value })])));
  if (data.smallest && data.smallest !== data.line) {
    node.querySelector("dl").append(make("dt", { textContent: "Smallest text that fails" }), make("dd", {}, make("mark", { textContent: data.smallest })));
  }
  if (!run.practice) {
    for (const [text, name] of [["Play a bad take", data.clips[0]], ["Play the plain take", data.plain_clips[0]]]) {
      if (name) node.append(make("button", { type: "button", textContent: text, onclick: () => play(name) }));
    }
  }
  return node;
}

function begin(message, bugs) {
  run = { practice: Boolean(bugs), own: Boolean(message.text?.trim()), bugs: bugs || [], found: [], made: 0, spent: 0 };
  $("caught").replaceChildren(...run.bugs.map(bug => { const li = make("li", { textContent: planted[bug] }); li.dataset.bug = bug; return li; }));
  forgetClips();
  $("feed").replaceChildren();
  $("findings").replaceChildren();
  $("app-findings").replaceChildren();
  $("for-apps").hidden = $("found").hidden = $("save").hidden = $("but").hidden = $("summary").hidden = true;
  $("steps").open = true;
  $("stop").hidden = $("hunt").hidden = false;
  $("hunt").dataset.tab = bugs ? "tab-practice" : "tab-real";
  showResults();
  buttons("Hunting…", false);
  headline();
  worker.postMessage(message);
  $("hunt").scrollIntoView({ behavior: calm() });
}

$("faults").onsubmit = event => {
  event.preventDefault();
  const bugs = [...$("switches").querySelectorAll(":checked")].map(box => box.name);
  begin({ type: "practise", bugs, takes: 800, seed: Math.floor(Math.random() * 1000) }, bugs);
};

// The key is a text field that shows dots, so browsers do not offer to save it as a password.
if (!CSS.supports("-webkit-text-security", "disc")) $("settings").elements.key.type = "password";

$("settings").onsubmit = event => {
  event.preventDefault();
  const form = event.target.elements;
  begin({ type: "real", key: form.key.value.trim(), settings: form.voice.value, text: form.text.value, language: form.language.value, limit: Number(form.limit.value) });
};

// Looks over the settings while the visitor types, so problems show up before any money is spent.
let pause;
function askBefore() {
  clearTimeout(pause);
  const form = $("settings").elements;
  if (!run && Object.keys(planted).length) pause = setTimeout(() => run || worker.postMessage({ type: "check", settings: form.voice.value, text: form.text.value, language: form.language.value }), 250);
}
$("settings").oninput = event => event.target.name !== "key" && askBefore();

$("stop").onclick = () => {
  worker.terminate();
  finish({ failed: "You pressed stop.", closed: true });
  buttons("Loading, this can take a moment…", false);
  boot();
};

$("save").onclick = () => {
  const link = make("a", { href: URL.createObjectURL(new Blob([report], { type: "text/markdown" })), download: "offscript-report.md" });
  link.click();
};

// The text cleaner

const NAMES = { "\u200b": "hidden space", "\u00ad": "hidden hyphen", "\u202e": "reversed text", "\u2060": "hidden joiner", "\ufeff": "hidden mark" };
// Hidden characters (joiners are fine inside Indian and Arabic words and emoji), digits from other scripts, and stage directions.
const ODD = new RegExp([
  "((?<![\\u0620-\\u06ff\\u0900-\\u0dff\\p{Extended_Pictographic}\\ufe0f])[\\u200c\\u200d]|(?![\\u200c\\u200d])[\\p{Cf}\\u034f\\u115f\\u1160\\u17b4\\u17b5\\u180b-\\u180f\\u2800\\u3164\\uffa0]|(?![\\n\\r\\t])\\p{Cc})",
  "([^\\P{Nd}0-9]+)",
  "([\\[{][^\\[\\]{}\\n]*[\\]}]|<[^<>\\s\\d][^<>\\n]*>)"].join("|"), "gu");
$("dirty").value = "Refund \u20b99,99\u200b0 to Happy Singh, account ending \u096a\u096a71 {shout} please hurry";

function tidy() {
  const text = $("dirty").value, parts = [];
  let from = 0;
  for (const match of text.matchAll(ODD)) {
    const [piece, hidden, digits] = match;
    const label = hidden ? NAMES[piece] || "hidden character" : digits ? piece + " other script" : piece + " stage direction";
    parts.push(text.slice(from, match.index), make("span", { className: "hidden-mark", textContent: label }));
    from = match.index + piece.length;
  }
  parts.push(text.slice(from));
  $("exposed").replaceChildren(...parts);
  if (run || !Object.keys(planted).length) $("cleaned").textContent = "The agents are busy. This updates when they finish.";
  else worker.postMessage({ type: "clean", text });
}
$("dirty").oninput = tidy;

// Tabs

// Results stay under the tab that made them.
function showResults() {
  const chosen = document.querySelector('[role=tab][aria-selected="true"]').id;
  $("hunt").classList.toggle("away", chosen !== $("hunt").dataset.tab);
}

const tabs = [...document.querySelectorAll("[role=tab]")];
function open(tab) {
  tabs.forEach(other => {
    const chosen = other === tab;
    other.setAttribute("aria-selected", chosen);
    other.tabIndex = chosen ? 0 : -1;
    $(other.getAttribute("aria-controls")).hidden = !chosen;
  });
  showResults();
}
tabs.forEach((tab, index) => {
  tab.onclick = () => open(tab);
  tab.onkeydown = event => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    if (step) { const next = tabs[(index + step + tabs.length) % tabs.length]; next.focus(); open(next); }
  };
});

boot().catch(error => heard.failed({ text: String(error.message || error) }));
