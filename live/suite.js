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
    now = { id: `test-${Date.now()}`, limit: Number(f.limit.value), spent: 0, live: isReal(), mode: f.mode.value, rows: parts().map(goal => ({ goal, state: "waiting" })) };
    next();
  }
  function next() {
    const row = now?.rows.find(row => row.state === "waiting");
    if (!row) return finish();
    const f = setup(), mode = f.mode.value;
    row.state = "going";
    const limit = now.live ? share() : now.limit;
    if (now.live && limit < LEAST) { row.state = "waiting"; return finish("The spending limit was reached"); }
    f.goal.value = row.goal;
    f.mode.value = now.mode;      // what is picked on the page meanwhile is for the next test
    try { row.run = launch({ limit, suite: { id: now.id, part: now.rows.indexOf(row) + 1, of: now.rows.length } }); }
    finally { f.goal.value = ALL; f.mode.value = mode; }
    setupReady();
    draw();
  }
  // A part is over. `why` says so when the rest makes no sense either, such as a key that is refused.
  function over(run, why = "") {
    const row = now?.rows.find(row => row.run === run?.id);
    if (!row) return;
    row.state = "done";
    now.spent += state?.spent || 0;
    if (why) return finish(why);
    const mine = now;
    setTimeout(() => { if (now === mine) next(); }, 400);      // the last clips of this part are still being stored
  }
  function finish(why = "") {
    if (!now) return;
    const rows = now.rows, left = rows.filter(row => row.state === "waiting").length;
    now = null;
    if (left && why) { $("run-note").hidden = false; $("run-note").textContent = `${why}, so ${many(left, "part")} did not run: ${rows.filter(row => row.state === "waiting").map(row => GOALS[row.goal].toLowerCase()).join(", ")}.`; }
    setupReady();
    draw();
    setTimeout(draw, 1500);      // the last part is stored by then, so it is on the list too
  }

  // The parts of the test this run belongs to. Those that are over can be opened.
  async function draw() {
    const box = $("suite"), run = state?.run, mine = run?.settings?.suite;
    box.hidden = !mine;
    if (!mine) return;
    const kept = now?.id === mine.id ? [] : (await Store.runs()).filter(one => one.settings?.suite?.id === mine.id).sort((a, b) => a.settings.suite.part - b.settings.suite.part);
    if (state?.run !== run) return;      // another run was opened meanwhile
    const rows = now?.id === mine.id ? now.rows : kept.map(one => ({ goal: one.settings.goal, run: one.id, state: "done" }));
    box.replaceChildren(make("b", { textContent: now?.id === mine.id ? `Part ${mine.part} of ${mine.of}` : `All ${many(rows.length, "part")} of this test` }), make("ol", {}, rows.map(row => {
      const node = make("li", { className: row.state }, row.state === "done" && row.run !== run.id && !now ? button(GOALS[row.goal], () => openRun(row.run), { className: "text" }) : make("span", { textContent: GOALS[row.goal] }));
      if (row.run === run.id) node.setAttribute("aria-current", "step");
      return node;
    })));
  }
  return { ALL, parts, start, over, finish, going, draw };
})();
