// Predicting and listening. Shares the worker and the small helpers with app.js, which loads first.
const proof = { kinds: {}, state: "loading", rule: null, result: null, pack: "", key: "" };
const form = $("proof"), field = name => form.elements[name];

const saveFile = (text, name, type = "application/json") =>
  make("a", { href: URL.createObjectURL(new Blob([text], { type })), download: name }).click();

function problem(where, text) {
  $(where).textContent = text || "";
  $(where).hidden = !text;
}

function setup() {
  if (!Object.keys(planted).length || run || ["locked", "recording"].includes(proof.state)) return;
  worker.postMessage({ type: "proof_setup", settings: $("settings").elements.voice.value, language: field("language").value, practice: field("voice").value === "practice" });
}

function showKinds() {
  const chosen = Object.fromEntries([...$("kinds").querySelectorAll(":checked")].map(box => [box.name, box.value]));
  $("kinds").replaceChildren(...(proof.kinds[field("feeling").value] || []).map(kind =>
    make("fieldset", {}, make("legend", { textContent: kind.says }), make("code", { textContent: kind.example }),
      ...[["yes", "Will change it"], ["no", "Won't"]].map(([value, text]) =>
        make("label", {}, make("input", { type: "radio", name: "kind-" + kind.id, value, checked: chosen["kind-" + kind.id] === value }), text)))));
  ready();
}

const answers = value => [...$("kinds").querySelectorAll(`input[value=${value}]:checked`)].map(box => box.name.slice(5));

function ready() {
  const kinds = proof.kinds[field("feeling").value] || [], left = kinds.length - answers("yes").length - answers("no").length;
  const text = !kinds.length ? "Nothing to predict yet" : left ? `${left} still to predict` : !field("approved").value.trim() ? "Say who approved the lines" : "Lock my prediction";
  $("lock").textContent = proof.state === "loading" ? "Loading, this can take a moment…" : text;
  $("lock").disabled = proof.state !== "open" || text !== "Lock my prediction";
}

function stage(state) {
  proof.state = state;
  for (const item of form.elements) if (!["lock", "again"].includes(item.id)) item.disabled = state !== "open";
  $("lock").hidden = !["open", "loading"].includes(state);
  $("again").hidden = !["locked", "done"].includes(state);
  $("locked").hidden = !["locked", "recording", "done"].includes(state);
  $("prove").hidden = $("save-rule").hidden = state === "done";
  $("prove").disabled = $("save-rule").disabled = state === "recording";
  $("proof-result").hidden = state !== "done";
  $("make-pack").disabled = !proof.result;
  $("make-pack").textContent = proof.result ? "Make the listening test" : "Finish a proof first";
  ready();
}

const oldReady = heard.ready;
Object.assign(heard, {
  ready(data) {
    oldReady(data);
    // A fresh worker has forgotten any rule it was holding.
    if (proof.state !== "done") { proof.rule = null; stage("open"); }
    setup();
    votesReady();
  },
  proof_setup(data) {
    if (data.practice !== (field("voice").value === "practice") || data.language !== field("language").value) return;  // an old answer
    problem("proof-problem");
    proof.kinds = data.kinds;
    const before = field("feeling").value, names = Object.keys(data.kinds);
    field("feeling").replaceChildren(...names.map(name => make("option", { value: name, textContent: name })));
    if (names.includes(before)) field("feeling").value = before;
    field("lines").value = data.lines;
    field("approved").value = data.approved_by;
    const note = $("proof-note");
    note.className = "before " + (data.practice || names.length ? "fine" : "stop");
    note.textContent = data.practice
      ? "This is a game with a made-up voice that speaks in tones. It has a hidden habit, picked at random each time you lock. It shows how the method works and says nothing about a real voice."
      : names.length ? "This uses the key, the spending limit and the voice settings from the Sarvam voice tab. A native speaker has to approve the lines first."
      : "The voice settings list no feelings, so there is nothing to predict. Bulbul v4 Flash takes no stage directions. Open the Sarvam voice tab and add a voice that does.";
    showKinds();
  },
  locked(data) {
    proof.rule = data.rule;
    proof.result = null;
    $("fingerprint").textContent = data.fingerprint;
    $("proof-progress").textContent = `${new Date(data.locked_at * 1000).toLocaleString()}. Next: ${data.clips} clips, ${data.practice ? "free" : "about " + rupees(data.cost)}.`;
    stage("locked");
    $("locked").scrollIntoView({ behavior: calm(), block: "nearest" });
  },
  proof_progress(data) {
    $("proof-bar").hidden = false;
    $("proof-bar").value = data.done / data.total;
    $("proof-progress").textContent = `${data.stage === "check" ? "Checking that this feeling can be measured" : "Recording"}: ${data.done} of ${data.total} clips.`;
  },
  proof_done(data) {
    buttons("Start the hunt", true);
    $("proof-bar").hidden = true;
    proof.result = data.result.held === null ? null : data.result;
    const result = data.result, kinds = Object.fromEntries((proof.kinds[result.rule.feeling] || []).map(kind => [kind.id, kind.says]));
    $("proof-progress").textContent = data.practice ? "Finished." : `Finished. About ${rupees(data.spent)} spent.`;
    stage("done");
    const rows = result.rows || [];
    $("proof-rows").hidden = !rows.length;
    $("save-proof").hidden = $("to-people").hidden = !rows.length;
    if (result.held === null) {
      $("verdict").textContent = "We stopped before the proof";
      $("verdict-why").textContent = result.ready.why;
    } else {
      $("verdict").textContent = result.held ? "Your rule holds" : "Your rule breaks";
      const wrong = [...new Set(rows.filter(row => !row.right).map(row => kinds[row.kind].toLowerCase()))];
      $("verdict-why").textContent = `You were right about ${result.risky_right} of ${result.of} texts you called risky and ${result.safe_right} of ${result.of} you called safe. A rule needs 7 of each.`
        + (wrong.length ? ` It went wrong on: ${list(wrong)}.` : "") + (data.habit ? ` This practice voice ${data.habit}.` : "");
      const warned = rows.reduce((sum, row) => sum + row.warned, 0);
      if (result.forecast) $("verdict-why").textContent += ` You got ${result.forecast.rule} of ${result.forecast.of} in all. ${result.forecast.by[0].toUpperCase()}${result.forecast.by.slice(1)}, asked before recording and without seeing your predictions, got ${result.forecast.prism}. The same guess for every text gets ${result.forecast.simple}.`;
      if (!data.practice) $("verdict-why").textContent += warned ? ` The voice gave a warning on ${many(warned, "take")}.` : " The voice gave no warning.";
    }
    const clipsOf = (line, kind) => (result.records.find(r => r.where[0] === line && r.where[1] === kind)?.takes || []).filter(take => take.clip);
    $("proof-rows").tBodies[0].replaceChildren(...rows.map(row => make("tr", { className: row.right ? "right" : "wrong" },
      make("td", {}, make("b", { textContent: kinds[row.kind] }), make("br"), make("span", { textContent: row.text })),
      make("td", { textContent: row.predicted ? "Will change" : "Won't" }),
      make("td", { textContent: `${row.changed} of ${row.good} takes` }),
      make("td", {}, make("b", { textContent: row.enough ? (row.right ? "Right" : "Wrong") : "Too few takes" }), make("br"),
        ...[["Play", row.kind], ["Plain", "ordinary"]].map(([text, kind]) => [text, clipsOf(row.line, kind)[0]]).filter(([, take]) => take)
          .map(([text, take]) => make("button", { type: "button", className: "small", textContent: text, onclick: () => worker.postMessage({ type: "proof_clip", name: take.clip }) }))))));
    $("proof-result").scrollIntoView({ behavior: calm(), block: "nearest" });
  },
  proof_clip(data) {
    URL.revokeObjectURL(player.src);
    player.src = URL.createObjectURL(new Blob([data.bytes], { type: "audio/wav" }));
    player.play();
  },
  pack_made(data) {
    proof.pack = data.pack;
    proof.key = data.key;
    proof.id = data.id;
    $("listen-link").href = $("listen-link").textContent = base + "listen.html";
    $("pack-ready").hidden = false;
    $("make-pack").disabled = false;
    $("make-pack").textContent = `Made, with ${data.pairs} pairs. Make another`;
  },
  pack_results(data) {
    const words = {
      heard: ["People heard it", "Every listener picked the changed clip in at least 7 of 10 pairs."],
      "not heard": ["People did not hear it", "The change can be measured, but nobody noticed it. We would not call this a bug."],
      "listeners disagree": ["The listeners disagree", "At least one heard it and at least one did not. That is not enough to call it."],
      "too few pairs": ["Too few pairs to say", "A verdict needs 10 pairs. The counts are below."],
      "not enough listeners": ["Not enough listeners passed the check", "Two people need at least 8 of 10 known answers right."],
    }[data.verdict];
    $("heard-verdict").textContent = words[0];
    $("heard-why").textContent = words[1] + (data.checked ? "" : " This test had no known answers, so we cannot tell how carefully people listened.");
    $("heard-rows").tBodies[0].replaceChildren(...data.people.map(row => make("tr", { className: row.counts ? "" : "wrong" },
      make("td", { textContent: row.listener + (row.counts ? "" : " (not counted)") }), make("td", { textContent: `${row.heard} of ${row.pairs}` }),
      make("td", { textContent: `${row.imagined} of ${row.plain_of}` }), make("td", { textContent: row.known_of ? `${row.known} of ${row.known_of}` : "Not checked" }))));
    $("heard").hidden = false;
    votesReady();
  },
  proof_failed(data) {
    const listening = ["make_pack", "pack_results"].includes(data.during);
    problem(listening ? "people-problem" : "proof-problem", data.text);
    if (data.during === "prove") { buttons("Start the hunt", true); $("proof-bar").hidden = true; $("proof-progress").textContent = "Stopped. Press the button to carry on, saved clips are kept."; stage("locked"); }
    if (data.during === "proof_setup") { proof.kinds = {}; showKinds(); }
    if (data.during === "lock") stage("open");
    if (data.during === "make_pack") $("make-pack").disabled = false;
    votesReady();
  },
});

form.oninput = event => {
  if (["voice", "language"].includes(event.target.name)) { $("kinds").replaceChildren(); setup(); }
  else if (event.target.name === "feeling") showKinds();
  else ready();
};
$("tab-predict").addEventListener("click", setup);  // the voice settings may have changed

form.onsubmit = event => {
  event.preventDefault();
  if (run || $("lock").disabled) return;
  const settings = $("settings").elements, practice = field("voice").value === "practice";
  if (!practice && !settings.key.value.trim()) return problem("proof-problem", "Add your Sarvam key on the Sarvam voice tab first.");
  problem("proof-problem");
  $("lock").disabled = true;
  worker.postMessage({ type: "lock", practice, key: settings.key.value.trim(), settings: settings.voice.value, limit: Number(settings.limit.value), language: field("language").value,
    feeling: field("feeling").value, changes: answers("yes"), stays: answers("no"), lines: field("lines").value, approved_by: field("approved").value });
};
$("again").onclick = () => {
  proof.rule = proof.result = null;
  $("pack-ready").hidden = true;
  stage("open");
  setup();
};
$("prove").onclick = () => {
  if (run) return problem("proof-problem", "The hunt is still running. Stop it or let it finish first.");
  problem("proof-problem");
  stage("recording");
  buttons("A proof is running…", false);
  worker.postMessage({ type: "prove" });
};
$("save-rule").onclick = () => saveFile(JSON.stringify(proof.rule, null, 1), "locked-rule.json");
$("save-proof").onclick = () => saveFile(JSON.stringify(proof.result, null, 1), "proof.json");
$("to-people").onclick = () => { open($("tab-people")); scrollTo({ top: 0, behavior: calm() }); };

// The listening test

const bytesOf = async input => Promise.all([...input.files].map(async file => new Uint8Array(await file.arrayBuffer())));

$("make-pack").onclick = async () => {
  problem("people-problem");
  $("make-pack").disabled = true;
  worker.postMessage({ type: "make_pack", calm: await bytesOf($("calm")), upset: await bytesOf($("upset")) });
};
$("save-pack").onclick = () => saveFile(proof.pack, `listening-test-${proof.id}.json`);
$("save-key").onclick = () => saveFile(proof.key, `ANSWER-KEY-${proof.id}.json`);

function votesReady() {
  $("show-votes").disabled = !Object.keys(planted).length || !$("key-file").files.length || !$("vote-files").files.length;
}
$("key-file").onchange = $("vote-files").onchange = votesReady;
$("show-votes").onclick = async () => {
  problem("people-problem");
  $("heard").hidden = true;
  $("show-votes").disabled = true;
  const [key] = await Promise.all([...$("key-file").files].map(file => file.text()));
  worker.postMessage({ type: "pack_results", key, votes: await Promise.all([...$("vote-files").files].map(file => file.text())) });
};

stage("loading");
