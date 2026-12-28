// A test goes through every part, one after another, on the real model or in the simulation. The parts share one spending limit:
// each gets an even share of what is left, so what one part does not use goes to the ones after it. Every part is kept as a run of its own.
const Suite = (() => {
  const ALL = "all", PARTS = ["api", "mistakes", "limits", "details", "feelings", "mirror", "pairs", "customer", "strain"], LEAST = 0.2;      // rupees. Less than this buys no useful test
  let now = null;      // the test that is going on: { id, at, limit, spent, rows: [{ goal, state, run, says }] }
  const parts = () => PARTS.filter(goal => goal !== "api" || !(isHouse() && !Server.may().team));      // our own voice for guests cannot use dictionaries and the like
  const going = () => Boolean(now);
  const share = () => { const left = now.rows.filter(row => row.state === "waiting").length + 1; return Math.floor((now.limit - now.spent) / left * 100) / 100; };

  function start() {
    const f = setup();
    now = { id: `test-${Date.now()}`, limit: mostSpent(), spent: 0, live: isReal(), mode: f.mode.value, rows: parts().map(goal => ({ goal, state: "waiting" })) };
    next();
  }
  function next() {
    const row = now?.rows.find(row => row.state === "waiting");
    if (!row) return finish();
    const f = setup(), mode = f.mode.value;
    row.state = "going";
    const limit = now.live ? share() : now.limit;
    if (now.live && limit < LEAST) { row.state = "waiting"; return finish("The spending limit was reached"); }
    const steps = row === now.rows[0] ? {} : now.steps;      // the steps of the parts before, so the test reads as one
    f.goal.value = row.goal;
    f.mode.value = now.mode;      // what is picked on the page meanwhile is for the next test
    try { row.run = launch({ limit, suite: { id: now.id, part: now.rows.indexOf(row) + 1, of: now.rows.length, goals: now.rows.map(one => one.goal), limit: now.limit } }); }
    finally { f.goal.value = ALL; f.mode.value = mode; }
    Object.assign(state.dig, steps);
    setupReady();
    draw();
  }
  // A part is over. `why` says so when the rest makes no sense either, such as a key that is refused.
  function over(run, why = "") {
    const row = now?.rows.find(row => row.run === run?.id);
    if (!row) return;
    row.state = "done";
    now.spent += state?.spent || 0;
    now.steps = { ...state?.dig };
    if (why) return finish(why);
    const mine = now;
    setTimeout(() => { if (now === mine) next(); }, 400);      // the last clips of this part are still being stored
  }
  function finish(why = "") {
    if (!now) return;
    const rows = now.rows, left = rows.filter(row => row.state === "waiting").length;
    now = null;
    if (left && why) { $("run-note").hidden = false; $("run-note").textContent = `${why}, so ${many(left, "part")} did not run.`; }
    setupReady();
    draw();
    setTimeout(draw, 1500);      // the last part is stored by then, so it is on the list too
  }

  // What a part found: checks that broke, and faults that kept coming back
  const found = run => new Set(run.events.filter(event => event.kind === "check" && event.status === "broke").map(event => event.id)).size + run.events.filter(event => ["remember", "unexplained"].includes(event.kind)).length;
  // The whole test this run belongs to: every part, also those that did not run. Those that are over can be opened.
  async function draw() {
    const box = $("suite"), run = state?.run, mine = run?.settings?.suite;
    box.hidden = !mine;
    if (!mine) return;
    const kept = (await Store.runs()).filter(one => one.settings?.suite?.id === mine.id && one.id !== run.id);
    if (state?.run !== run) return;      // another run was opened meanwhile
    const last = one => one.events.reduce((sum, event) => event.made != null ? event : sum, {}), others = kept.map(last), going_ = now?.id === mine.id;
    state.others = { made: others.reduce((sum, one) => sum + (one.made || 0), 0), spent: others.reduce((sum, one) => sum + (one.spent || 0), 0) };
    const goals = mine.goals || [...kept, run].sort((a, b) => a.settings.suite.part - b.settings.suite.part).map(one => one.settings.goal);
    const ran = new Map([...kept, run].map(one => [one.settings.goal, one])), missing = goals.filter(goal => !ran.has(goal)).length;
    box.replaceChildren(make("b", { textContent: going_ ? `Full test: now part ${mine.part} of ${goals.length}, ${GOALS[run.settings.goal].toLowerCase()}` : `Full test: ${missing ? `${goals.length - missing} of ${many(goals.length, "part")} ran` : `all ${many(goals.length, "part")} ran`}. You are looking at ${GOALS[run.settings.goal].toLowerCase()}` }), make("ol", {}, goals.map(goal => {
      const one = ran.get(goal), here = one?.id === run.id, bugs = one && !(here && going_) ? found(one) : 0, text = `${GOALS[goal]}${bugs ? `: ${bugs} found` : ""}${!one ? going_ ? "" : ", not run" : ""}`;
      const node = make("li", { className: !one ? "waiting" : here && going_ ? "going" : "done" }, one && !here && !going_ ? button(text, () => openRun(one.id), { className: "text" }) : make("span", { textContent: text }));
      if (here) node.setAttribute("aria-current", "step");
      return node;
    })));
    redraw();
  }
  return { ALL, parts, start, over, finish, going, draw };
})();
