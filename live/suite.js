// A test runs the parts that its ideas need, or the parts a person ticked, one after another. The parts share one spending limit:
// each gets an even share of what is left, so what one part does not use goes to the ones after it. Every part is kept as a run of its own.
const Suite = (() => {
  const ALL = "all", PARTS = ["api", "mistakes", "limits", "details", "feelings", "mirror", "pairs", "customer", "strain"], LEAST = 0.2;      // rupees. Less than this buys no useful test
  let now = null;      // the test that is going on: { id, at, limit, spent, rows: [{ goal, state, run, says }] }
  const ABOUT = { api: ["chart", "Plain rules about Sarvam's service, such as dictionaries, length limits and timing"], mistakes: ["message", "Does it say the right amount in every feeling?"], limits: ["limits", "Similar amounts, long codes, a “not” that matters, mixed languages and more"],
    details: ["report", "Dates, times, doses, percentages, phone numbers and more"], feelings: ["people", "Ask for angry or sad. Does it sound angry or sad?"], mirror: ["people", "The same message, written two ways that look alike. Does it sound the same?"],
    pairs: ["learn", "Ideas that Scout writes: one thing, written two ways. Do both sound the same?"], customer: ["shield", "Can something typed into a name field take over how the voice speaks?"], strain: ["sim", "How much noise on a phone line until the amount is lost?"] };
  const KEPT = "offscript-parts", USUAL = "limits";      // USUAL: what runs when nobody ticked an idea or a part
  let old = null;      // an old test to do again: { goal: what that part was run with }
  const can = goal => goal !== "api" || !(isHouse() && !Server.may().team);      // our own voice for guests cannot use dictionaries and the like
  const own = () => setup().pick.value === "own";
  // The parts that the ticked ideas and the plan need
  const needed = () => PARTS.filter(goal => can(goal) && ({ api: Hypotheses.count() > 0 || Hypotheses.options().mode === "auto", pairs: Hypotheses.ticked().twins > 0 }[goal] || (plan?.goal === "sweep" ? "mistakes" : plan?.goal) === goal));
  const ticks = () => [...document.querySelectorAll("#parts input")];
  const parts = () => { if (old) return PARTS.filter(goal => old[goal] && can(goal)); if (own()) return ticks().filter(node => node.checked && can(node.value)).map(node => node.value); const list = needed(); return list.length ? list : [USUAL]; };
  const named = goals => goals.map(goal => GOALS[goal]).join(" + ");
  // The name of a whole test: what ran in it
  const title = goals => !goals?.length || goals.length >= PARTS.length - 1 ? "Full test" : goals.length <= 2 ? goals.map(goal => GOALS[goal]).join(" + ") : `${goals.length} parts`;
  function redo(map) { old = map; }
  // What is ticked, and what that means, in words
  function choose() {
    if (!ticks().length) {
      let kept = null;
      try { kept = JSON.parse(localStorage.getItem(KEPT)); } catch { /* storage may be off */ }
      $("parts").append(...PARTS.map(goal => { const icon = document.createElement("span"); icon.innerHTML = `<svg class="icon" aria-hidden="true"><use href="#i-${ABOUT[goal][0]}"/></svg>`; return make("label", {}, make("input", { type: "checkbox", value: goal, checked: Boolean(kept?.goals?.includes(goal)) }), icon.firstChild, make("span", {}, make("b", { textContent: GOALS[goal] }), ABOUT[goal][1])); }));
      if (kept?.own) setup().pick.value = "own";
    }
    if (own() && $("parts").hidden && !ticks().some(node => node.checked)) { const list = needed(); for (const node of ticks()) node.checked = (list.length ? list : [USUAL]).includes(node.value); }      // start from what we would choose
    $("parts").hidden = !own();
    for (const node of ticks()) node.disabled = !can(node.value);
    if (!now) try { localStorage.setItem(KEPT, JSON.stringify({ own: own(), goals: ticks().filter(node => node.checked).map(node => node.value) })); } catch { /* storage may be off */ }
    const list = parts(), left = own() && !old ? needed().filter(goal => !list.includes(goal)) : [], blocked = !can("api") && !old && Hypotheses.count() > 0;
    $("parts-note").textContent = (old ? `Runs the same parts as the old test: ${named(list)}.` : !list.length ? "Tick at least one part." : own() ? `This test runs ${many(list.length, "part")}: ${named(list)}.` : needed().length ? `Your ideas need ${many(list.length, "part")}: ${named(list)}. Nothing else runs.` : `No idea is ticked, so this runs ${named(list)}. Tick or write ideas below, and the parts follow.`)
      + (left.length ? ` You have ticked ideas for ${named(left)}, which will not run.` : "") + (blocked ? " The ticked checks of the service need your own Sarvam key, so they will not run." : "");
  }
  const going = () => Boolean(now);
  const share = () => { const left = now.rows.filter(row => row.state === "waiting").length + 1; return Math.floor((now.limit - now.spent) / left * 100) / 100; };

  function start() {
    const f = setup();
    now = { id: `test-${Date.now()}`, limit: mostSpent(), spent: 0, live: isReal(), mode: f.mode.value, old, rows: parts().map(goal => ({ goal, state: "waiting" })) };
    old = null;
    next();
  }
  function next() {
    const row = now?.rows.find(row => row.state === "waiting");
    if (!row) return finish();
    const f = setup(), mode = f.mode.value;
    row.state = "going";
    const limit = now.live ? share() : now.limit;
    if (now.old) { repeat = now.old[row.goal]; if (repeat.seed) f.seed.value = repeat.seed; }
    if (now.live && limit < LEAST) { row.state = "waiting"; return finish("The spending limit was reached"); }
    f.goal.value = row.goal;
    f.mode.value = now.mode;      // what is picked on the page meanwhile is for the next test
    try { row.run = launch({ limit, suite: { id: now.id, part: now.rows.indexOf(row) + 1, of: now.rows.length, goals: now.rows.map(one => one.goal), limit: now.limit } }); }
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
    if (left && why) { $("run-note").hidden = false; $("run-note").textContent = `${why}, so ${many(left, "part")} did not run.`; }
    setupReady();
    setTimeout(wrap);      // after the part itself has said that it is over
  }

  // The parts are shown as one run: findings, clips, tests and log of all of them on one page.
  const same = (one, other) => Boolean(one?.settings?.suite) && one.settings.suite.id === other?.settings?.suite?.id;
  async function family(run) {
    if (!run.settings?.suite) return [run];
    const lent = Store.isBorrowed(run.id), all = lent ? Store.borrowed() : await Store.runs();
    return all.filter(one => same(one, run)).sort((a, b) => a.settings.suite.part - b.settings.suite.part);
  }
  const broke = run => new Set(run.events.filter(event => event.kind === "check" && event.status === "broke").map(event => event.id)).size;
  // Heard wrong, but the part ended before it was proven or dropped. Without these a fault that was heard every time would not show at all.
  function leads() {
    const out = new Map();
    for (const home of state.homes) {
      const settled = new Set(home.run.events.flatMap(event => event.kind === "remember" ? [fault(event.entry.check)] : event.kind === "unexplained" ? [fault(event.check)] : event.kind === "case" && event.stage === "again" && !event.back ? [fault(event.check)] : []));
      const tests = state.cases.filter(test => test.home === home && ["look", "again"].includes(test.stage));
      for (const test of tests) for (const [at, clip] of test.clips.entries()) {
        if (!clip.bad) continue;
        const named = clip.flags.map(flag => fault(flag.split(": ")[0]));
        if (!named.length || named.some(name => settled.has(name))) continue;
        const key = `${home.run.id} ${named[0]}`, row = out.get(key) || { name: named[0], home, bad: 0, where: new Set(), link: `test/${test.id}/${at}`, clip };
        row.bad += 1;
        row.where.add(JSON.stringify(test.point));
        out.set(key, row);
      }
    }
    for (const row of out.values()) row.of = state.cases.filter(test => test.home === row.home && ["look", "again"].includes(test.stage) && row.where.has(JSON.stringify(test.point))).reduce((sum, test) => sum + test.clips.length, 0);
    return [...out.values()].sort((a, b) => b.bad - a.bad);
  }
  // Once, when every part is over: what the whole test found
  function wrap() {
    if (!state?.run.settings?.suite || !state.homes) return;
    const open = leads(), events = state.homes.flatMap(home => home.run.events), hidden = [...new Set(events.filter(event => event.kind === "done").flatMap(event => event.hidden || []))];
    $("findings").querySelectorAll(".wrapped").forEach(node => node.remove());
    for (const row of open) $("findings").append(make("article", { className: "sheet finding open wrapped" }, make("p", { className: "tag off", textContent: "Heard wrong, not proven yet" }), partOf(row.home), make("h2", { textContent: row.name }),
      make("p", { textContent: `Wrong in ${row.bad} of ${many(row.of, "take")}. ${row.home.cut ? "The money for this part ran out before we could look for the cause." : "It was not repeated often enough to be sure."}` }), make("p", { className: "says", textContent: row.clip.text }), make("p", { className: "soft", textContent: `Heard: ${row.clip.heard || "nothing"}` }), make("div", { className: "do" }, button("See the evidence", () => { location.hash = row.link; }))));
    const proven = events.filter(event => event.kind === "remember" && event.entry.held).length, unsure = events.filter(event => event.kind === "unexplained" || (event.kind === "remember" && !event.entry.held)).length, checks = state.homes.reduce((sum, home) => sum + broke(home.run), 0), all = proven + unsure + checks + open.length;
    if (!all) $("findings").append(make("article", { className: "sheet wrapped" }, make("h2", { textContent: "No fault was found" }), make("p", { textContent: "This does not prove the voice is safe: faults that happen rarely are easy to miss." })));
    if (state.meta.live === false) $("findings").append(make("p", { className: "note wrapped", textContent: hidden.length ? `This was a simulation. What we hid: ${hidden.join(". ")}.` : "This was a simulation. We hid nothing." }));
    const missing = state.run.settings.suite.of - state.homes.length;
    say(`${missing || !state.run.ended ? "Stopped early" : "Finished"}. ${all ? [proven && `${many(proven, "fault")} explained`, unsure && `${many(unsure, "fault")} without a known cause`, checks && `${many(checks, "listed check")} broke`, open.length && `${many(open.length, "mistake")} heard but not proven`].filter(Boolean).join(", ") : "No fault was found"}.${state.homes.some(home => home.cut) ? " Some parts used up their share of the limit before trying everything." : ""}`);
    draw();
    redraw();
  }
  const partOf = home => home.run.settings?.suite ? make("small", { className: "part-of", textContent: `Found in: ${GOALS[home.run.settings.goal].toLowerCase()}` }) : "";
  // One line that says how far the test is
  function draw() {
    const box = $("suite"), mine = state?.run.settings?.suite;
    box.hidden = !mine;
    if (!mine) return;
    const goals = mine.goals || PARTS.slice(-mine.of), on = now?.id === mine.id, ran = state.homes.map(home => home.run.settings.goal), missing = goals.filter(goal => !ran.includes(goal));
    box.replaceChildren(make("b", { textContent: on ? `${goals.length > 1 ? `Part ${mine.part} of ${goals.length}: ` : ""}${GOALS[state.run.settings.goal]}` : missing.length ? `${ran.length} of ${many(goals.length, "part")} ran` : goals.length > 1 ? `${goals.length === 2 ? "Both" : `All ${goals.length}`} parts ran` : `${GOALS[goals[0]]} ran` }), bar((ran.length - (on ? 1 : 0)) / goals.length),
      missing.length && !on ? make("small", { textContent: `Not run: ${missing.map(goal => GOALS[goal].toLowerCase()).join(", ")}.` }) : "");
  }
  return { ALL, parts, choose, redo, title, start, over, finish, going, draw, wrap, same, family, partOf };
})();
