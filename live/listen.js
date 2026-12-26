// The listener's page. It opens one file, collects answers, and saves another. It never talks to a server.
const $ = id => document.getElementById(id);
const sides = [$("first"), $("second")];
let pack, listener, votes = {}, order = [], at = 0, played = new Set();

function problem(text) {
  $("problem").textContent = text || "";
  $("problem").hidden = !text;
}

const place = () => `offscript-votes-${pack.id}-${listener.toLowerCase()}`;

// Everyone gets their own order. The same person gets the same order after a reload.
async function shuffled(trials) {
  const text = new TextEncoder();
  const keyed = await Promise.all(trials.map(async trial => [new Uint8Array(await crypto.subtle.digest("SHA-256", text.encode(listener.toLowerCase() + trial.code))).join(), trial]));
  const sorted = keyed.sort(([a], [b]) => a < b ? -1 : 1).map(([, trial]) => trial);
  // Typing comes first: later questions show the message, and that would give the amounts away.
  return [...sorted.filter(trial => trial.kind === "write"), ...sorted.filter(trial => trial.kind !== "write")];
}

const single = trial => trial.kind === "write" || trial.kind === "judge";

function readPack(text) {
  let data;
  try { data = JSON.parse(text); } catch { throw new Error("This file is damaged or incomplete. Ask for it again."); }
  if (data?.offscript === "answer key") throw new Error("This is the answer key, not the listening file. Please tell the person who sent it, and don't open it.");
  const fine = data?.offscript === "listening pack" && typeof data.id === "string" && Array.isArray(data.trials) && data.trials.length
    && data.trials.every(t => typeof t.code === "string" && Array.isArray(t.clips) && t.clips.length === (single(t) ? 1 : 2) && (t.kind !== "judge" || Array.isArray(t.choices)));
  if (!fine) throw new Error("This is not a listening file. Choose the file you were sent, which starts with \u201clistening-test\u201d.");
  return data;
}

$("begin").onsubmit = async event => {
  event.preventDefault();
  problem();
  try {
    listener = $("name").value.trim().replace(/\s+/g, " ");
    if (!listener) return problem("Type your name first.");
    pack = readPack(await $("pack").files[0].text());
    order = await shuffled(pack.trials);
    try { votes = JSON.parse(localStorage.getItem(place())) || {}; } catch { votes = {}; }
    votes = Object.fromEntries(Object.entries(votes).filter(([code]) => order.some(trial => trial.code === code)));
    $("start").hidden = true;
    $("same").textContent = String(pack.same || "About the same");
    next();
  } catch (error) { problem(error.message); }
};

function sound(text) {
  const raw = atob(text), bytes = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
  return URL.createObjectURL(new Blob([bytes]));
}

function next() {
  at = order.findIndex(trial => !votes[trial.code]);
  $("trial").hidden = at < 0;
  if (at < 0) return finish();
  const done = Object.keys(votes).length, trial = order[at], one = single(trial);
  $("question").textContent = String(one ? trial.ask : pack.question);
  $("count").textContent = `${done + 1} of ${order.length}`;
  $("second-side").hidden = one;
  $("first-name").textContent = one ? "The clip" : "First";
  $("choices").hidden = one;
  $("write").hidden = trial.kind !== "write";
  $("judge").hidden = trial.kind !== "judge";
  $("typed").value = "";
  $("judge").replaceChildren(...(trial.kind === "judge" ? trial.choices : []).map(([value, text]) => Object.assign(document.createElement("button"), { type: "button", value: String(value), textContent: String(text) })));
  $("bar").value = done / order.length;
  $("text").textContent = String(order[at].text || "");
  $("text").hidden = !order[at].text;
  played = new Set();
  sides.forEach((player, n) => {
    if (player.src) URL.revokeObjectURL(player.src);
    if (n && one) { player.removeAttribute("src"); return; }
    player.src = sound(trial.clips[n]);
  });
  ready();
  sides[0].play().catch(() => {});  // phones may ask for a tap first
}

function ready() {
  const one = single(order[at]), open = played.size === (one ? 1 : 2);
  document.querySelectorAll("#choices button, #judge button, #write button").forEach(button => { button.disabled = !open; });
  $("hint").textContent = one ? (open ? "You can play it again first." : "Listen all the way through.") : open ? "Pick one. You can play them again first." : "Listen to both, all the way through.";
}

sides.forEach((player, n) => {
  player.onplay = () => sides[1 - n].pause();
  player.onended = () => {
    const first = !played.has(n);
    played.add(n);
    ready();
    if (n === 0 && first && !played.has(1) && !single(order[at])) sides[1].play().catch(() => {});
  };
  player.onerror = () => player.src && problem("This device could not play a clip. Try another browser.");
});

function answered(answer) {
  votes[order[at].code] = answer;
  try { localStorage.setItem(place(), JSON.stringify(votes)); } catch { /* private mode: the answers stay on the page */ }
  sides.forEach(player => player.pause());
  next();
}
$("choices").onclick = $("judge").onclick = event => { if (event.target.value && !event.target.disabled) answered(event.target.value); };
$("no-idea").onclick = () => answered("unsure");
$("write").onsubmit = event => {
  event.preventDefault();
  const text = $("typed").value.trim();
  if (!/\p{Nd}/u.test(text)) { $("hint").textContent = "Type the amount in figures, such as 1250. Or press \u201cI can't tell\u201d."; return; }
  if (played.size) answered(text);
};

function sheet() {
  const text = JSON.stringify({ offscript: "votes", id: pack.id, listener, finished: new Date().toISOString(), votes });
  return new File([text], `votes-${listener.toLowerCase().replace(/[^\p{L}\p{M}\p{N}]+/gu, "-")}-${pack.id}.json`, { type: "application/json" });
}

function finish() {
  $("end").hidden = false;
  $("end").focus();
  $("share").hidden = !navigator.canShare?.({ files: [sheet()] });
}

$("save-votes").onclick = () => {
  const file = sheet();
  Object.assign(document.createElement("a"), { href: URL.createObjectURL(file), download: file.name }).click();
};
$("share").onclick = () => navigator.share({ files: [sheet()] }).catch(() => {});
