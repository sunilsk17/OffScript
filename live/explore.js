// The explorer's page: what it noticed, the ideas it had, the tests that ruled them out, and what is left.
const STAGES = [["notice", "Notice", "places"], ["guess", "Guess", "ideas"], ["test", "Test", "tests"], ["lock", "Lock", "locked"], ["prove", "Prove", "held"], ["remember", "Remember", "kept"]];
const trip = { going: false, counts: {}, memory: [], last: null };
const tripForm = $("trip"), PLACES = { exact: "detailed amount", round: "amount ending in 00", small: "under 100" };

const place = point => [point.feeling === "none" ? "no feeling" : point.feeling, PLACES[point.number], `${point.speaker} speaker`, `${point.length} message`].join(", ");
const lower = check => title(check).toLowerCase();

function explorerReady() {
  const loaded = Object.keys(planted).length > 0;
  const practice = tripForm.elements.voice.value === "practice";
  $("faults-label").hidden = !practice;
  $("trip-note").textContent = practice
    ? "This voice speaks in tones, not words, and we planted its faults ourselves. It shows how the agent thinks. It says nothing about a real voice."
    : "This uses the key, spending limit and voice settings from the Sarvam voice tab. Sarvam 105B suggests the ideas, and code picks every test.";
  $("explore-go").textContent = trip.going ? "Exploring…" : loaded ? "Start exploring" : "Loading, this can take a moment…";
  $("explore-go").disabled = !loaded || trip.going || Boolean(run) || proof.state === "recording";
  $("explore-stop").hidden = !trip.going;
  for (const button of [$("again-same"), $("again-fixed")]) button.disabled = trip.going;
}

function strip(now) {
  if (now) trip.stage = now;
  const at = STAGES.findIndex(([id]) => id === trip.stage);
  $("strip").replaceChildren(...STAGES.map(([id, name, unit], n) => {
    const node = make("li", { className: !trip.going ? "past" : n < at ? "past" : n === at ? "now" : "" }, make("b", { textContent: name }), `${trip.counts[id] || 0} ${unit}`);
    if (trip.going && n === at) node.setAttribute("aria-current", "step");
    return node;
  }));
}

const saySo = text => { $("trip-now").textContent = text; };

function showMap(map) {
  const shapes = Object.keys(Object.values(map)[0]);
  $("map").replaceChildren(make("tr", {}, make("th", { textContent: "Feeling" }), ...shapes.map(s => make("th", { textContent: PLACES[s] }))),
    ...Object.entries(map).map(([feeling, row]) => make("tr", {}, make("th", { textContent: feeling === "none" ? "no feeling" : feeling }),
      ...shapes.map(s => make("td", { className: !row[s][0] ? "" : row[s][1] ? "bad" : "ok", textContent: !row[s][0] ? "" : row[s][1] ? `${row[s][1]} of ${row[s][0]} wrong` : `${row[s][0]} fine` })))));
}

function trail(text, takes, note = "") {
  const box = make("details", {}, make("summary", { textContent: `${takes.filter(t => t.bad).length} of ${takes.length} takes wrong` }));
  // Rows are built only when opened: a long trip has hundreds of clips.
  box.ontoggle = () => {
    if (!box.open || box.children.length > 1) return;
    box.append(...takes.map(take => make("div", { className: "take" + (take.bad ? " bad" : "") },
      make("button", { type: "button", className: "small", textContent: "Play", ariaLabel: `Play: ${take.text}`, onclick: () => worker.postMessage({ type: "explore_clip", name: take.clip }) }),
      ...[["Sent", take.text], ["Heard", take.heard || "nothing"], ["Wrong", take.flags.join("; ")], ["Warning", take.warnings.join("; ")], ["Request", take.request_id]]
        .filter(([, value]) => value).flatMap(([name, value]) => [make("br"), make("b", { textContent: name + ": " }), value]))));
  };
  $("trail").append(make("li", {}, make("b", { textContent: text }), note && make("div", { textContent: note }), box));
}

function drawIdeas(data) {
  trip.round.replaceChildren(make("p", {}, make("b", { textContent: `${title(data.check || trip.check)}. ` }), `Why? Round ${data.round}.`),
    ...trip.ideas.map((idea, n) => {
      const worth = Math.round(data.beliefs[n] * 100);
      return make("div", { className: "idea " + idea.state }, make("span", { textContent: idea.says }), " ",
        make("small", { textContent: { open: `${worth}%`, wrong: "ruled out", survived: "survived" }[idea.state] + (idea.by === "Sarvam 105B" ? ", from Sarvam 105B" : "") }),
        make("meter", { min: 0, max: 100, value: worth, ariaLabel: `Worth ${worth} of 100` }));
    }));
}

function level(name, state) { return make("li", { className: state, textContent: name }); }

function learned(entry) {
  const node = make("article", { className: "finding" }, make("h3", { textContent: title(entry.check) }),
    make("p", { textContent: entry.held ? `${entry.says}.` : `The idea was: ${entry.says.toLowerCase()}. It failed on new messages, so we do not believe it.` }),
    make("p", { textContent: `Before recording, it said which of ${entry.of} new messages would go wrong. It was right about ${entry.right}.` }),
    make("details", {}, make("summary", { textContent: "See the predictions" }),
      make("p", { className: "code", textContent: "Sealed before recording: " + entry.rule.fingerprint.slice(0, 24) + "…" }),
      make("div", { className: "scroll" }, make("table", {}, make("tbody", {}, ...entry.rows.map(row => make("tr", { className: row.right ? "right" : "wrong" },
        make("td", {}, make("b", { textContent: row.scene }), make("br"), make("span", { textContent: row.text })), make("td", { textContent: row.fails ? "Will go wrong" : "Will be fine" }),
        make("td", { textContent: `${row.failed} of ${row.made} wrong` }), make("td", {}, make("b", { textContent: row.right ? "Right" : "Wrong" })))))))),
    make("ul", { className: "levels", ariaLabel: "How sure we are" }, level("Suspected", "yes"), level("Comes back", "yes"),
      level(entry.held ? "Predicted new messages" : "Prediction failed", entry.held ? "yes" : "no"), level("Heard by people: not yet", "")));
  $("learned").append(node);
}

const steps = {
  start() { strip("notice"); saySo("Looking around…"); },
  stage(data) {
    strip(data.stage);
    if (data.stage === "notice") saySo(trip.memory.length ? "Looking for anything else…" : "Looking around…");
    if (data.stage === "lock") saySo("One idea is left. Sealing its predictions…");
  },
  look(data) {
    trip.counts.notice = (trip.counts.notice || 0) + 1;
    strip();
    trail(`Looked at: ${place(data.point)}`, data.clips);
  },
  again(data) {
    trail(`Something odd: ${lower(data.check)}. Tried again with fresh takes`, data.clips, data.failed * 2 >= data.takes ? "It came back." : "It did not come back often enough, so it was dropped.");
    if (data.failed * 2 >= data.takes) saySo(`Noticed: ${lower(data.check)}. Working out why…`);
  },
  ideas(data) {
    trip.check = data.check;
    trip.ideas = data.ideas;
    trip.counts.guess = (trip.counts.guess || 0) + data.ideas.length;
    trip.round = make("div", { className: "idea-round" });
    $("ideas").prepend(trip.round);
    strip("guess");
    drawIdeas(data);
  },
  test(data) {
    trip.counts.test = (trip.counts.test || 0) + 1;
    strip("test");
    drawIdeas(data);
    trail(`Test ${data.number}, where the ideas disagree most: ${place(data.point)}`, data.clips);
  },
  round(data) {
    trip.ideas = data.ideas;
    drawIdeas(data);
    if (!data.survived) saySo("None of those ideas fits. Thinking again…");
  },
  unexplained(data) {
    $("learned").append(make("article", { className: "finding" }, make("h3", { textContent: title(data.check) }),
      make("p", { textContent: `It came back at: ${place(data.point)}. No idea explained it, so the cause is unknown.` }),
      make("ul", { className: "levels" }, level("Suspected", "yes"), level("Comes back", "yes"), level("Cause unknown", "no"))));
  },
  locked() { trip.counts.lock = (trip.counts.lock || 0) + 1; strip("lock"); },
  proof(data) {
    if (data.number === 1) strip("prove");
    saySo(`Recording new messages: ${data.number} of ${data.of}`);
    trail(`Prediction ${data.number}: ${data.row.fails ? "will go wrong" : "will be fine"}. ${data.row.right ? "Right." : "Wrong."}`, data.clips);
  },
  remember(data) {
    trip.memory.push(data.entry);
    if (data.entry.held) trip.counts.prove = (trip.counts.prove || 0) + 1, trip.counts.remember = (trip.counts.remember || 0) + 1;
    strip("remember");
    learned(data.entry);
  },
  done(data) {
    trip.going = false;
    trip.last = data;
    strip();
    const held = data.memory.filter(entry => entry.held).length, open = data.unexplained.length + data.memory.length - held;
    saySo((held ? `${many(held, "rule")} held on new messages` : open ? "No rule held" : "Nothing serious came back") + (open ? `, ${many(open, "problem")} not explained` : "") + `. ${many(data.made, "clip")}, ${data.practice ? "free" : "about " + rupees(data.spent)}.`);
    const end = { "clip limit": "It stopped at its clip limit, so some places were not tried.", "spending limit": "It stopped at your spending limit, so some places were not tried." }[data.why];
    if (end || data.practice) {
      $("learned").prepend(make("p", { className: end ? "before" : "before fine" }, [end, data.practice && (data.hidden.length ? `What we hid: ${data.hidden.join(". ")}.` : "We hid nothing.")].filter(Boolean).join(" ")));
    }
    if (!held && !open && !end) $("learned").append(make("p", { textContent: "A few takes in each place cannot prove that a voice is safe." }));
    $("again-box").hidden = !held;
    $("again-fixed").hidden = !data.practice;
    buttons("Start the hunt", true);
    explorerReady();
    setup();
  },
  again_done(data) {
    trip.going = false;
    $("again-rows").replaceChildren(...data.rows.map(row => make("p", {}, make("b", { textContent: { "still there": "Still there. ", "looks fixed": "Looks fixed. ", "cannot tell": "Cannot tell. " }[row.verdict] }),
      `${row.says}: ${row.failed} of ${row.takes} new takes went wrong.` + (row.could_be ? ` It could still happen in up to ${Math.round(row.could_be * 100)}% of takes.` : ""))));
    buttons("Start the hunt", true);
    explorerReady();
  },
  log(data) { $("trail").append(make("li", { textContent: data.text })); },
};

const readyBefore = heard.ready;
Object.assign(heard, {
  ready(data) { readyBefore(data); trip.going = false; explorerReady(); },
  explore(data) {
    if (data.map) showMap(data.map);
    steps[data.kind]?.(data);
  },
  explore_failed(data) {
    trip.going = false;
    problem("trip-problem", data.text);
    saySo("Stopped");
    buttons("Start the hunt", true);
    explorerReady();
  },
});

tripForm.oninput = explorerReady;
$("tab-explore").addEventListener("click", explorerReady);
tripForm.onsubmit = event => {
  event.preventDefault();
  if ($("explore-go").disabled) return;
  const settings = $("settings").elements, practice = tripForm.elements.voice.value === "practice";
  if (!practice && !settings.key.value.trim()) return problem("trip-problem", "Add your Sarvam key on the Sarvam voice tab first.");
  problem("trip-problem");
  Object.assign(trip, { going: true, counts: {}, memory: [], last: null });
  for (const id of ["learned", "ideas", "trail", "map", "again-rows"]) $(id).replaceChildren();
  $("again-box").hidden = true;
  $("trip-live").hidden = false;
  buttons("The agent is exploring…", false);
  explorerReady();
  worker.postMessage({ type: "explore", practice, key: settings.key.value.trim(), settings: settings.voice.value, faults: tripForm.elements.faults.value, limit: Number(settings.limit.value) });
};
$("explore-stop").onclick = () => {
  worker.terminate();
  trip.going = false;
  saySo("You pressed stop.");
  buttons("Loading, this can take a moment…", false);
  $("explore-go").disabled = true;
  $("explore-stop").hidden = true;
  boot();
};
for (const [id, fixed] of [["again-same", false], ["again-fixed", true]]) {
  $(id).onclick = () => {
    trip.going = true;
    problem("trip-problem");
    $("again-rows").replaceChildren(make("p", { textContent: "Checking…" }));
    buttons("The agent is busy…", false);
    explorerReady();
    worker.postMessage({ type: "explore_again", fixed });
  };
}
$("save-memory").onclick = () => saveFile(JSON.stringify(trip.memory.filter(entry => entry.held), null, 1), "learned.json");
explorerReady();
