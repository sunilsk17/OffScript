// Tests of what Analytics and the report are made from: live/digest.js, live/library.js and one part of live/vault.js. Run by tests/test_results.py.
// Every run here is made up.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const read = name => readFileSync(new URL(`../${name}`, import.meta.url), "utf8");
const load = (names, world, give) => { const context = vm.createContext({ console, setTimeout, clearTimeout, URL, Blob, atob, Intl, TextEncoder, structuredClone, ...world }); return vm.runInContext(`${names.map(read).join("\n")};({${give}})`, context); };
const plain = value => JSON.parse(JSON.stringify(value));
const { Digest } = load(["live/digest.js"], {}, "Digest");

// Made-up runs
const clip = (name, flags = [], more = {}) => ({ clip: `${name}.wav`, sent: "hello", text: "hello", heard: "hello", request_id: `id-${name}`, warnings: [], bad: flags.length > 0, doubt: "", flags, seconds: 1, ...more });
const test = (id, stage, point, clips, more = {}) => ({ kind: "case", id, stage, point, clips, ...more });
const run = (id, events, more = {}) => ({ id, created: 1000 + Number(id.replace(/\D/g, "") || 0), ended: 9000, events: [{ kind: "start", live: true, model: "voice-a", goal: "limits", language: "Tamil", ...more }, ...events, { kind: "done", why: "finished", costs: { speech: 1 }, made: 4, spent: 2 }] });
const make = (...args) => plain(Digest.make(...args)), found = (rows, notes) => plain(Digest.faults(rows, notes));
const step = (op, account, request, response) => ({ op, account, request, response, run: 1 });
const check = (title, evidence, more = {}) => ({ kind: "check", id: "N-1", title, status: "broke", severity: "high", detail: "s was 3.0× as long as b, above 1.5×.", rows: [], evidence, language: "hi-IN", ...more });

const cards = () => load(["live/faults.js"], { Digest, Insight: { advice: () => "Fix it." }, Library: { get: () => null, names: () => ({}) }, about: {}, modelName: id => id, styleName: name => name, list: items => items.join(", "), cap: text => text, percent: n => `${Math.round(100 * n)}%`, many: (n, word) => `${n} ${word}${n === 1 ? "" : "s"}` }, "Faults").Faults;

const TESTS = {
  "a row keeps how many details needed Prism"() {
    const facts = [{ by: "code" }, { by: "prism" }, { by: "code" }], one = { ...clip("a"), steps: { facts } };
    assert.deepEqual(plain(Digest.make(run("r1", [test(1, "look", { push: "clock", style: "plain" }, [one, clip("b")])])).settled), [1, 3]);
  },
  "kinds of amount have their own names and languages"() {
    const words = { amounts: { ending: { 90: "an amount ending in 90", plain: "an amount with no special ending" }, size: { thousands: "an amount in the thousands", tens: "an amount with five digits" } } };
    const row = Digest.make(run("r1", [test(1, "look", { language: "ta-IN" }, [clip("a")]), test(2, "look", { ending: "90", size: "thousands", language: "ta-IN" }, [clip("b", ["fact:amount: heard 5"])]),
      test(3, "look", { ending: "90", size: "thousands", language: "hi-IN" }, [clip("c")]), test(4, "look", { ending: "plain", size: "tens", language: "hi-IN" }, [clip("d")]), test(5, "look", { ending: "ends 11", size: "thousands", language: "hi-IN" }, [clip("e")])],
      { goal: "sweep", language: "Every language", every: true }), words);
    const map = plain(Digest.map([row]));
    assert.deepEqual(map.lines.map(line => line.name).sort(), ["An amount ending in 11, in the thousands", "An amount ending in 90, in the thousands", "An amount with five digits", "An easy amount"]);
    assert.deepEqual(map.lines[0].cells, { Tamil: [1, 1, 0], Hindi: [0, 1, 0] });
    assert.deepEqual(plain(row.languages).sort(), ["Hindi", "Tamil"]);
    assert.equal(cards().where(Digest.faults([row])[0])[0], "An amount ending in 90, in the thousands");
    assert.equal(Digest.make(run("r2", [test(1, "look", { ending: "90", size: "tens" }, [clip("a")])])).names["amount:90/tens"], "An amount ending in 90, in the tens", "a name is there without the engine");
  },
  "an idea tried in every language counts the ones where it held"() {
    const tried = (language, status, title = "Spaces are refused") => check(title, [], { language, status, detail: "It was accepted." }), every = { language: "3 languages", every: true, goal: "api" };
    const row = make(run("r1", [tried("ta-IN", "broke"), tried("hi-IN", "held"), tried("bn-IN", "broke"), tried("te-IN", "skipped"), tried("hi-IN", "held", "Another idea")], every)), [fault] = found([row]);
    assert.deepEqual([fault.bad, fault.of], [2, 3]);
    assert.deepEqual([...row.languages].sort(), ["Bengali", "Hindi", "Tamil"], "no language is called 3 languages");
    assert.equal(cards().often(fault), "2 of 3 checks did not hold");
    const [alone] = found([make(run("r2", [tried("hi-IN", "held"), tried("hi-IN", "broke")]))]);
    assert.deepEqual([alone.bad, alone.of, cards().often(alone)], [1, 1, "1 check did not hold"], "one language counts as before");
  },
  "what a digit rule found is shown with the fault"() {
    const point = { number: "exact", style: "plain", language: "hi-IN" }, bad = ["fact:amount: heard 5"], facts = [["Rule", "An amount goes wrong when the tens digit is 4"], ["Said wrong", "₹1,240, ₹3,340"], ["With words", "4 of 4 came out right"], ["Likely cause, not proven", "made up"], ["Empty", ""]];
    const remember = entry => ({ kind: "remember", entry: { check: "fact:amount", says: "the tens digit is 4", held: true, right: 1, of: 1, ...entry } });
    const [fault] = Digest.faults([Digest.make(run("r1", [test(1, "look", point, [clip("a", bad)]), test(2, "proof", point, [clip("b", bad)], { check: "fact:amount", fails: true }), remember({ facts, digits: true, rows: [{ number: 1240, fails: true, point }] })]))]);
    const shown = Object.fromEntries(plain(cards().facts(fault)));
    assert.equal(shown["Said wrong"], "₹1,240, ₹3,340");
    assert.equal(shown["Likely cause, not proven"], "made up");
    assert.match(shown["Until it is fixed"], /in words\. We tried it: 4 of 4 came out right/);
    assert.deepEqual([shown.Rule, shown.Empty], [undefined, undefined]);
    const odd = make(run("r2", [test(1, "look", point, [clip("a", bad)]), remember({ rows: [{ number: 1240, fails: true }] }), { kind: "unexplained", check: "fact:amount", point, idea: { id: "x", title: "X" }, squares: [["hi-IN", 1, 1]], why: "money" }]));
    assert.equal(odd.faults.length, 1, "a proof without a point, or a fault told by language, stops nothing");
  },
  "a stranger gets the steps to repeat a fault, and an idea until it is fixed"() {
    const Faults = cards();
    const request = { text: "Come at 8:30 PM.", speaker: "a" }, bad = { ...clip("a", ["fact:time of day: no AM or PM"], { heard: "come at eight thirty." }), steps: { speak: { request } } };
    const [fault] = Digest.faults([Digest.make(run("r1", [test(1, "look", { push: "clock", style: "plain" }, [bad, clip("b")])]))]);
    const steps = plain(Faults.steps(fault)), facts = Object.fromEntries(plain(Faults.facts(fault)));
    assert.equal(steps.length, 4);
    assert.match(steps[2], /We heard: come at eight thirty\. What was wrong: fact:time of day/);
    assert.match(steps[3], /at least 10 times.*1 of 2/);
    assert.match(facts["Until it is fixed"], /in the evening.*not tested yet/);
    assert.equal(Faults.steps({ sample: null }).length, 0);
  },
  "mistakes that were never repeated are said plainly"() {
    const range = { push: "range", style: "plain" }, clock = { push: "clock", style: "plain" }, bad = ["fact:amount: heard 3"], other = ["fact:time: heard 9"];
    const looked = [test(1, "look", range, [clip("a", bad), clip("b", bad)]), test(2, "look", clock, [clip("c", other), clip("d")])];
    assert.equal(Digest.looseWords(looked), "Heard 3 mistakes, not repeated yet, so we cannot say if they are real.");
    const back = test(3, "again", clock, [clip("e", other), clip("f")], { check: "fact:time" }), gone = test(3, "again", clock, [clip("e"), clip("f")], { check: "fact:time" });
    assert.equal(Digest.looseWords([...looked, back]), "Heard 2 mistakes, not repeated yet, so we cannot say if they are real. 1 mistake came back when repeated, but the run ended before it was explained.");
    assert.equal(Digest.looseWords([looked[1], gone]), "", "a mistake that did not come back is settled");
    assert.equal(Digest.looseWords([test(1, "look", range, [clip("a", ["loop: repeats 'x'"], { text: "XXXX4417", heard: "x x x x four" })])]), "", "our own mistake is not counted");
  },
  "a proof counts only the fault it promised"() {
    const point = { push: "odd", style: "plain" }, long = ["too long: twice"];
    const row = make(run("r1", [test(1, "look", point, [clip("a", long), clip("b", long)]), test(2, "proof", point, [clip("c", long), clip("d", long)], { check: "too long", fails: true }),
      test(3, "proof", point, [clip("e", long, { bad: false }), clip("f", long, { bad: false })], { check: "another fault", fails: true }),
      { kind: "remember", entry: { check: "too long", says: "It happens with odd", held: true, right: 2, of: 2, rows: [{ fails: true, point }] } }, { kind: "remember", entry: { check: "another fault", says: "It happens with odd", held: false, right: 0, of: 2, rows: [{ fails: true, point }] } }]));
    const [fault] = found([row]);
    assert.equal(fault.state, "proven");
    assert.deepEqual([fault.bad, fault.of], [2, 2]);
    assert.deepEqual(fault.proof.map(one => [one.right, one.of]), [[2, 2]]);
    assert.equal(row.takes.bad, 6, "a take with a serious flag is wrong, whatever was being tested");
  },
  "hidden digits read letter by letter are our mistake"() {
    const right = clip("a", ["loop: x x x x"], { text: "Card XXXX1234", heard: "card x x x x one two" }), stuck = clip("b", ["loop: x"], { text: "Card XXXX1234", heard: `card ${"x ".repeat(12)}` });
    const row = make(run("r1", [test(1, "look", { push: "masked" }, [right, stuck])]));
    assert.equal(row.takes.bad, 1);
    assert.equal(row.mistakes[0].clips, 1);
  },
  "a 200 that says it failed is not a break-in"() {
    const row = make(run("r1", [check("Others cannot delete it", [step("dict_delete", "second", { args: ["$d"] }, { status: 200, body: { success: false } })])]));
    assert.deepEqual([row.checks.held, row.faults.length, row.mistakes.length], [1, 0, 1]);
    const real = make(run("r2", [check("Others cannot delete it", [step("dict_delete", "second", { args: ["$d"] }, { status: 200, body: { success: true } })])]));
    assert.deepEqual([real.checks.broke, real.faults.length], [1, 1], "a real one still counts");
  },
  "a word in another script is not called missing"() {
    const lacks = heard => make(run("r1", [check("Says it", [], { detail: `s was heard saying '${heard}', which lacks 'echo'.` })]));
    assert.equal(lacks("எக்கோ").checks.unclear, 1);
    assert.equal(lacks("something").checks.broke, 1);
  },
  "marks read aloud are one fault, however many checks found it"() {
    const tag = [step("speak", "first", { text: "<x=1>hello" }, { warnings: [] })];
    const [fault, ...rest] = found([make(run("r1", [check("An unknown mark is ignored", tag), check("A broken mark is ignored", tag, { id: "N-2" })])), make(run("r2", [check("Another mark is ignored", tag)]))]);
    assert.equal(rest.length, 0);
    assert.deepEqual([fault.of, fault.runs.length, fault.tests.length], [3, 2, 3]);
  },
  "the same fault in more runs is counted once, and becomes a stronger lead"() {
    const looks = id => make(run(id, [test(1, "look", { push: "date" }, [clip("a", ["changed words: one"]), clip("b"), clip("c"), clip("d")]), test(2, "again", { push: "date" }, [clip("e", ["changed words: one"]), clip("f")], { check: "changed words" })]));
    assert.equal(found([looks("r1")])[0].state, "lead");
    const [fault, ...rest] = found([looks("r1"), looks("r2")]);
    assert.equal(rest.length, 0);
    assert.deepEqual([fault.state, fault.bad, fault.of, fault.runs.length], ["strong", 2, 8, 2]);
  },
  "what a person decided comes first"() {
    const rows = [make(run("r1", [test(1, "look", { push: "date" }, [clip("a", ["changed words: x"]), clip("b", ["changed words: x"])]), test(2, "look", { push: "time" }, [clip("c", ["changed words: x"]), clip("d", ["changed words: x"])])]))];
    assert.deepEqual(found(rows, { "push:date": { state: "mistake" } }).map(one => one.state).sort(), ["lead", "mistake"]);
    const joined = found(rows, { "push:date": { same: "push:time", state: undefined } });
    assert.equal(joined.length, 1);
    assert.deepEqual([joined[0].bad, joined[0].of], [2, 2], "the rate stays that of the main fault");
    assert.equal(found(rows, { "push:date": { same: "push:time" }, "push:time": { same: "push:date" } }).length > 0, true, "notes that point in a circle do no harm");
  },
  "new languages, voices and tests need no change"() {
    const row = make(run("r1", [test(1, "look", { push: "something-new", language: "mr-IN" }, [clip("a", ["never seen before: x"])]), test(2, "look", { push: "something-new", language: "od-IN" }, [clip("b")])], { language: "Mixed languages", model: "voice-z", goal: "unheard-of" }));
    const { lines, languages } = plain(Digest.map([row]));
    assert.deepEqual([...languages].sort(), ["Marathi", "Odia"]);
    assert.equal(lines[0].name, "something-new");
    assert.equal(found([row])[0].check, "never seen before");
    assert.equal(Digest.languageOf("bn-IN"), "Bengali");
    assert.equal(Digest.languageOf("Hindi"), "Hindi");
  },
  "a run with almost nothing in it does not break the page"() {
    for (const events of [[], [test(1, "look", {}, [])], [{ kind: "check", id: "N", title: "t", status: "skipped" }], [{ kind: "contract", check: "limits", name: "Too long", status: 200, good: false, unclear: false }]]) assert.ok(make(run("r1", events)).id);
    assert.ok(make({ id: "x", created: 1, events: [{ kind: "start", live: true }] }).id);
  },
  "the range is wide for few takes"() {
    const few = Digest.range(4, 4), many = Digest.range(400, 400);
    assert.ok(few[0] < 0.55 && many[0] > 0.98 && Digest.range(0, 0) === null);
  },
  "the index keeps examples for the best runs only"() {
    const rows = Array.from({ length: 50 }, (_, n) => make(run(`r${n}`, [test(1, "look", { push: "date" }, [clip("a", ["changed words: x"]), clip("b")])])));
    const light = plain(Digest.lighten(rows));
    assert.equal(light.filter(row => row.faults[0].sample).length, 2);
    assert.ok(found(light)[0].sample.bad.sent, "the fault still has an example");
    assert.ok(rows[0].faults[0].sample, "the rows on the page are not changed");
  },

  // The shared index
  async "the index is built once, and repairs itself"() {
    const hub = team(["runs/a", "runs/b"]), first = library(hub);
    await first.load();
    assert.equal(first.get().rows.length, 2);
    assert.equal(hub.files["runs/_analytics/index.json"].rows.length, 2);
    hub.fetched = [];
    const second = library(hub);
    await second.load();
    assert.deepEqual([second.get().rows.length, hub.fetched.length], [2, 0], "a visitor reads no run again");
    hub.add("runs/c");                                    // stored by a night campaign, which writes no index
    hub.seals["runs/a"] = "changed";                       // someone voted on a clip and stored the run again
    const third = library(hub);
    await third.load();
    assert.deepEqual([third.get().rows.length, [...hub.fetched].sort()], [3, ["runs/a", "runs/c"]]);
    assert.equal(hub.files["runs/_analytics/index.json"].rows.length, 3);
  },
  async "two versions of the page do not undo each other"() {
    const hub = team(["runs/a", "runs/b"]);
    await library(hub).load();
    const index = hub.files["runs/_analytics/index.json"];
    index.rows.find(row => row.folder === "runs/a").v = Digest.VERSION + 1;
    index.rows.find(row => row.folder === "runs/b").v = Digest.VERSION - 1;
    hub.fetched = [];
    const page = library(hub);
    await page.load();
    assert.deepEqual([page.get().rows.length, [...hub.fetched]], [2, ["runs/b"]], "a newer row stays, an older one is made again");
    assert.deepEqual(hub.files["runs/_analytics/index.json"].rows.map(row => row.v).sort(), [Digest.VERSION, Digest.VERSION + 1]);
  },
  async "two people storing at once lose nothing"() {
    const hub = team(["runs/a"]), one = library(hub), two = library(hub);
    hub.add("runs/b");
    await Promise.all([one.load(), two.load()]);
    hub.files["runs/_analytics/index.json"].rows.pop();      // as if the other one had written over it
    const later = library(hub);
    await later.load();
    assert.equal(later.get().rows.length, 2);
    assert.equal(hub.files["runs/_analytics/index.json"].rows.length, 2);
  },
  async "a guest reads everything and writes nothing"() {
    const hub = team(["runs/a", "runs/b"]);
    hub.may = false;
    const guest = library(hub);
    await guest.load();
    assert.equal(guest.get().rows.length, 2);
    assert.equal(hub.files["runs/_analytics/index.json"], undefined);
  },
  async "a run that is half stored, or cannot be read, does not stop the others"() {
    const hub = team(["runs/a", "runs/half", "runs/broken"]);
    hub.half = "runs/half";
    hub.broken = "runs/broken";
    const page = library(hub);
    await page.load();
    assert.deepEqual([page.get().rows.length, page.get().failed.length, page.get().reading], [1, 1, null]);
    assert.equal(hub.files["runs/_analytics/index.json"].rows.length, 1);
  },
  async "a deleted run leaves the index"() {
    const hub = team(["runs/a", "runs/b"]);
    await library(hub).load();
    hub.folders_ = hub.folders_.filter(name => name !== "runs/a");
    await library(hub).load();
    assert.deepEqual(hub.files["runs/_analytics/index.json"].rows.map(row => row.folder), ["runs/b"]);
  },
  async "a decision is saved beside those of others"() {
    const hub = team(["runs/a"]), one = library(hub), two = library(hub);
    await one.load();
    await two.load();
    await one.decide("push:date", { state: "real", by: "A" });
    await two.decide("push:time", { state: "mistake", by: "B" });
    assert.deepEqual(Object.keys(hub.files["runs/_analytics/review.json"].faults), ["push:date", "push:time"]);
    await two.decide("push:time", null);
    assert.deepEqual(Object.keys(hub.files["runs/_analytics/review.json"].faults), ["push:date"]);
  },

  // One clip out of many
  async "a clip is found without loading every sound"() {
    const code = Buffer.from("sound").toString("base64"), parts = Array.from({ length: 16 }, (_, n) => [0, 1, 2].map(k => [`${String(n * 3 + k).padStart(3, "0")}.wav`, 0, 1, code]));
    parts[7][2][2] = 2; parts[8].unshift([parts[7][2][0], 1, 2, code]);      // one clip goes on in the next part
    let asked = 0;
    const { Vault } = vault(path => { asked += 1; return parts[Number(/sounds-(\d+)/.exec(path)[1]) - 1]; });
    const row = { folder: "runs/a", parts: { sounds: 16 } };
    assert.equal((await Vault.clip(row, "040.wav")).size, 5);
    assert.ok(asked <= 5, `asked for ${asked} parts`);
    assert.equal((await Vault.clip(row, parts[7][2][0])).size, 10);
    assert.equal(await Vault.clip(row, "not-there.wav"), null);
    assert.equal(await Vault.clip({ folder: "runs/b", parts: { sounds: 0 } }, "a.wav"), null);
  },

  // The server
  async "the server lets a guest read the index, and only the team change it"() {
    const { default: server } = await import(`data:text/javascript,${encodeURIComponent(read("server/worker.js").replace(/^import .*cloudflare:workers.*$/m, "class DurableObject {}"))}`);
    const env = { TEAM_CODE: "made-up-team-code-1", GUEST_CODE: "made-up-guest-code-1", HF_TOKEN: "made-up", DATASET: "a/b" }, real = globalThis.fetch;
    globalThis.fetch = async () => new Response("{}", { status: 200 });
    const ask = async (path, code, method = "GET") => (await server.fetch(new Request(`https://x.dev/hub/${path}`, { method, headers: { origin: "https://sunilsk17.github.io", "x-offscript-code": code }, ...(method === "POST" && { body: "{}" }) }), env)).status;
    try {
      for (const name of ["index", "review"]) {
        assert.equal(await ask(`datasets/a/b/resolve/main/runs/_analytics/${name}.json`, env.GUEST_CODE), 200);
        assert.equal(await ask(`datasets/a/b/resolve/main/runs/_analytics/${name}.json`, "nobody"), 403);
      }
      assert.equal(await ask("api/datasets/a/b/commit/main", env.TEAM_CODE, "POST"), 200);
      assert.equal(await ask("api/datasets/a/b/commit/main", env.GUEST_CODE, "POST"), 403);
    } finally { globalThis.fetch = real; }
  },
};

// A pretend store for the library
function team(folders) {
  const hub = { files: {}, folders_: [], seals: {}, fetched: [], may: true, add(name) { hub.folders_.push(name); hub.seals[name] = `seal ${name}`; } };
  folders.forEach(hub.add);
  return hub;
}
function library(hub) {
  const Vault = {
    canRead: async () => true, canStore: () => hub.may, folders: async () => hub.folders_.map(folder => ({ folder, seal: hub.seals[folder] })),
    page: async path => { if (path.endsWith("summary.json")) return path.startsWith(hub.half) ? null : { offscript: "stored run", parts: { run: 1, sounds: 0 } }; return hub.files[path] ? structuredClone(hub.files[path]) : null; },
    fetchRun: async ({ folder }) => { hub.fetched.push(folder); if (folder === hub.broken) throw new Error("cut off"); return { run: run(`r${folder.length}${folder.at(-1).charCodeAt(0)}`, [test(1, "look", { push: "date" }, [clip("a", ["changed words: x"]), clip("b")])]) }; },
    keep: async (_, files) => { if (!hub.may) throw new Error("not allowed"); Object.assign(hub.files, plain(files)); },
  };
  const { Library } = load(["live/digest.js", "live/library.js"], { Vault, Store: { runs: async () => [] }, Debug: { add() {} }, about: { kinds: {}, threats: {}, fixes: {} } }, "Library");
  Library.names();
  return Library;
}
// The real vault, with a pretend Hugging Face
function vault(give) {
  const field = { value: "", checked: false }, elements = new Proxy({}, { get: () => field });
  return load(["live/vault.js"], { $: () => ({ elements }), addEventListener() {}, Server: { may: () => ({ results: true }), code: () => "", url: "https://x", ready: async () => {} }, Debug: { add() {} }, fetch: async url => ({ ok: true, status: 200, text: async () => JSON.stringify(give(url)) }), crypto: {}, location: { hash: "" } }, "Vault");
}

let failed = 0;
for (const [name, work] of Object.entries(TESTS)) {
  try { await work(); console.log(`ok   ${name}`); }
  catch (error) { failed += 1; console.log(`FAIL ${name}\n     ${error.stack}`); }
}
console.log(`${Object.keys(TESTS).length - failed} of ${Object.keys(TESTS).length} passed`);
process.exitCode = failed ? 1 : 0;
