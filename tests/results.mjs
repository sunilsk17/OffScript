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

// A clip a check asked for: 24,000 samples a second, two bytes each, and what was heard in it
const spoken = (name, text, seconds, heard = text) => ({ ...step("speak", "first", { text, speech_sample_rate: 24000 }, { audio: `<${44 + seconds * 48000} bytes of sound>`, request_id: `id-${name}`, warnings: [] }), clip: `${name}.wav`, heard });
// The whole report as text
function report(rows, results = []) {
  const shown = () => ({ hidden: false, value: "", textContent: "", replaceChildren() {}, append() {}, setAttribute() {}, set onclick(_) {}, set onsubmit(_) {} }), nodes = {};
  const world = { Digest, Insight: { advice: () => "Fix it." }, Library: { get: () => ({ from: "team", rows, notes: {}, results, comments: null, reading: null, failed: [] }), names() {}, watch: draw => { world.redraw = draw; }, load: async () => {} }, Analytics: { voiceOf: row => row.live ? row.voice : "Pretend voice", goalOf: row => row.goal }, Vault: { canStore: () => false },
    about: { threats: {}, kinds: {} }, modelName: id => id, styleName: name => name, fault: check => check, list: items => items.join(", "), cap: text => text[0].toUpperCase() + text.slice(1), percent: n => `${Math.round(100 * n)}%`, many: (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`,
    $: id => nodes[id] ||= shown(), make: () => shown(), button: () => shown(), when: String, document: { activeElement: null }, setTimeout: work => work(), saveFile() {}, FileReader: class {} };
  const { Dossier } = load(["live/faults.js", "live/report.js"], world, "Dossier");
  world.redraw();
  return Dossier.write();
}

const cards = () => load(["live/faults.js"], { Digest, Insight: { advice: () => "Fix it." }, Library: { get: () => null, names: () => ({}) }, about: {}, modelName: id => id, styleName: name => name, fault: check => check, list: items => items.join(", "), cap: text => text, percent: n => `${Math.round(100 * n)}%`, many: (n, word) => `${n} ${word}${n === 1 ? "" : "s"}` }, "Faults").Faults;

const TESTS = {
  async "clips picked by hand are kept but never counted"() {
    const hub = Object.assign(team(["runs/a", "runs/b"]), { picked: "runs/b" });
    for (const visit of [1, 2]) { const page = library(hub); await page.load(); assert.deepEqual(plain(page.get().rows.map(row => row.folder)), ["runs/a"], `visit ${visit}`); }
    assert.equal(hub.files["runs/_analytics/index.json"].rows.length, 2);
    assert.equal(hub.fetched.length, 2);
  },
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
  "a tag that is read out as words works as documented, however the reason is worded"() {
    const said = [spoken("a", "Hello there", 1), spoken("b", "<pace=50>Hello there", 1.9, "pace fifty hello there")];
    const why = ["b was 1.9× as long as a, above 1.5×.", "The tagged clip is 1.90x longer than the plain one.", "The audio is more than 1.5 times the length of the control.", "The tag was read aloud as words and not ignored."];
    const rows = why.map((detail, n) => make(run(`r${n}`, [check(`Odd tag ${n}`, said, { detail })])));
    assert.equal(found(rows).length, 0);
    assert.deepEqual(rows.map(row => row.checks), why.map(() => ({ documented: 1 })));
    const nested = make(run("r9", [check("Tags in tags", [spoken("a", "Hello", 1), spoken("b", "<happy<sad>>Hello", 2.4)], { detail: "It is 2.4 times longer." })]));
    assert.equal(nested.faults.length, 0);
  },
  "a tag that does something odd is still a fault"() {
    const louder = make(run("r1", [check("An unknown tag is ignored", [spoken("a", "Hello there", 1), spoken("b", "<volume=9>Hello there", 1)], { detail: "The tagged clip is 9 dB louder." })]));
    const endless = make(run("r2", [check("An unknown tag is ignored", [spoken("a", "Hello there", 1), spoken("b", "<x=1>Hello there", 30)], { detail: "It is 30 times longer." })]));
    assert.deepEqual([louder.faults.length, endless.faults.length], [1, 1], "thirty times the sound for one and a half times the text is not reading aloud");
  },
  "longer audio for longer text is right"() {
    const row = make(run("r1", [check("A row of signs stays short", [spoken("a", "Hello", 1), spoken("b", "Hello and good evening to you", 5)], { detail: "b was 5.0× as long as a, above 1.5×." })]));
    assert.deepEqual([row.faults.length, row.checks.unclear], [0, 1]);
    assert.match(row.mistakes[0].why, /5\.8 times as many characters/);
  },
  "stacked marks are one fault, from both kinds of test"() {
    const point = { push: "combining", style: "plain" }, bad = ["audio out of proportion: x"], marks = `He${"\u0301".repeat(6)}llo`;
    const rows = [make(run("r1", [test(1, "look", point, [clip("a", bad), clip("b", bad)])])), make(run("r2", [check("Marks do not stretch the audio", [spoken("a", "Hello", 1), spoken("b", marks, 6)], { detail: "It is 6 times longer." })]))];
    const [fault, ...rest] = found(rows);
    assert.equal(rest.length, 0);
    assert.deepEqual([fault.bad, fault.of, fault.unit, fault.runs.length], [2, 2, "first tries", 2], "a check is not added to a rate of takes");
    assert.match(cards().title(Digest.faults(rows)[0]), /garbled/i);
    assert.match(cards().title(Digest.faults(rows.slice(1))[0]), /garbled/i);
  },
  "the report has a place for requests, and one line for what is documented"() {
    const customer = test(1, "look", { text: "tag", app: "plain" }, [clip("a", ["customer text changed the tone: x"]), clip("b", ["customer text changed the tone: x"])]);
    const quiet = check("A changed word is announced", [step("dict_create", "first", { args: [{ "en-IN": { a: "b" } }] }, { status: 200 }), spoken("a", "a", 1)], { detail: "s came back without a warning." });
    const row = make(run("r1", [customer, quiet, check("Others cannot delete it", [step("dict_delete", "second", { args: ["$d"] }, { status: 200, body: { success: false } })]),
      check("Odd tag", [spoken("a", "Hello there", 1), spoken("b", "<pace=50>Hello there", 1.9)], { detail: "It is 1.9 times longer." }), ...Array.from({ length: 4 }, (_, n) => test(9 + n, "look", { push: "date" }, [clip(`x${n}`, ["changed words: y"])]))]));
    const text = report([row]), part = name => text.split(`## ${name}\n`)[1]?.split("\n## ")[0] || "";
    assert.match(part("Requests"), /plain words/);
    assert.match(part("Requests"), /warning/);
    assert.match(part("Requests"), /error/);
    assert.equal(part("Works as documented").trim().split("\n").length, 1);
    assert.doesNotMatch(part("What we found") + part("Leads, not proven"), /customer text|warns|tag/i);
    assert.match(part("What we found"), /changed words/i);
    assert.doesNotMatch(text, /Make sure this is always true/);
  },
  "a service check shows its request IDs"() {
    const [fault] = Digest.faults([Digest.make(run("r1", [check("Too long is refused", [spoken("a", "Hello", 1), spoken("b", "Hello", 1)], { detail: "It was accepted." })]))]);
    assert.match(Object.fromEntries(plain(cards().facts(fault)))["Request IDs"], /id-a, id-b/);
    assert.equal(Object.fromEntries(plain(cards().facts(fault))).Suggestion, undefined, "no suggestion is better than an empty one");
  },
  "a result from outside the app comes first in the report, and is checked"() {
    const row = make(run("r1", [test(1, "look", { push: "date" }, [clip("a"), clip("b")])]));
    const good = { offscript: "result", version: 1, title: "A made-up fault", state: "proven", voice: "voice-a", bad: 4, of: 4, unit: "new messages", facts: [["When", "always"]], ids: ["id-z"], requests: [{ text: "Hello" }] };
    const text = report([row], [Digest.result(good)]);
    assert.match(text, /## What we found\n\n### 1\. A made-up fault/);
    assert.match(text, /4 of 4 new messages/);
    assert.match(text, /id-z/);
    assert.match(text.split("## In short")[1], /A made-up fault/);
    for (const broken of [{}, { ...good, title: "" }, { ...good, bad: 9 }, { ...good, state: "sure" }, { ...good, facts: "x" }]) assert.equal(Digest.result(broken), null);
    assert.equal(Digest.result({ ...good, facts: [["When", "x".repeat(5000)]] }).facts[0][1].length < 800, true);
  },
  "a take with a twin is shown beside its twin, and never beside a take of something else"() {
    const twin = { text: "hello, in full", heard: "hello in full", clip: "twin.wav", same: false }, bad = clip("a", ["sounds different from its twin (x): y"], { mirror: twin });
    const [fault] = Digest.faults([Digest.make(run("r1", [test(1, "look", { push: "p1" }, [bad]), test(2, "look", { push: "p2" }, [clip("b")])]))]);
    assert.deepEqual([fault.sample.good.clip, fault.sample.good.sent, fault.sample.good.twin], ["twin.wav", "hello, in full", true]);
    const [other] = Digest.faults([Digest.make(run("r2", [test(1, "look", { push: "p1" }, [clip("a", ["changed words: x"])]), test(2, "look", { push: "p2" }, [clip("b")])]))]);
    assert.deepEqual([other.sample.good.clip, Boolean(other.sample.good.twin)], ["b.wav", false]);
  },
  "of two faults that are equally sure, the one in more languages comes first"() {
    const languages = ["Hindi", "Tamil", "Telugu", "Bengali", "Marathi"], flag = check => [`${check}: x`];
    const wide = languages.map((language, n) => ({ ...test(n + 1, "look", { push: "wide", language }, [clip(`w${n}`, flag("changed words"))]) }));
    const narrow = test(9, "look", { push: "narrow", language: "Hindi" }, languages.map((_, n) => clip(`n${n}`, flag("lost words"))));
    const order = tests => plain(Digest.faults([Digest.make(run("r1", tests))])).map(one => [one.state, one.languages.length]);
    for (const tests of [[...wide, narrow], [narrow, ...wide]]) { const [first, second] = order(tests); assert.equal(first[0], second[0]); assert.deepEqual([first[1], second[1]], [5, 1]); }
  },
  "number cleaning that did nothing is never shown as a failed fix"() {
    const point = { number: "exact", style: "plain" }, bad = ["fact:amount: heard 5"];
    const [fault] = Digest.faults([Digest.make(run("r1", [test(1, "look", point, [clip("a", bad)]), { kind: "remember", entry: { check: "fact:amount", says: "x", held: true, right: 1, of: 1, rows: [{ fails: true, point }], facts: [["With words", "4 of 4 came out right"], ["With number cleaning", "0 of 4 came out right"]] } }]))]);
    const shown = Object.fromEntries(plain(cards().facts(fault)));
    assert.deepEqual([shown["With words"], shown["With number cleaning"]], ["4 of 4 came out right", undefined]);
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
  async "a result from outside is kept for the team, once, and can be taken out"() {
    const hub = team(["runs/a"]), one = library(hub), good = Digest.result({ offscript: "result", version: 1, title: "Made up", state: "strong", bad: 3, of: 4 });
    await one.load();
    await one.addResult(good);
    await one.addResult({ ...good, bad: 4 });
    const other = library(hub);
    await other.load();
    assert.deepEqual(plain(other.get().results).map(row => [row.title, row.bad]), [["Made up", 4]]);
    await other.decide("push:date", { state: "real", by: "A" });
    assert.equal(hub.files["runs/_analytics/review.json"].results.length, 1, "a decision does not lose it");
    await other.dropResult("Made up");
    assert.equal(other.get().results.length, 0);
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
  async "a stored run is read without its sounds, and a sound comes when it is played"() {
    const code = Buffer.from("sound").toString("base64"), names = Array.from({ length: 48 }, (_, n) => `${String(n).padStart(3, "0")}.wav`), asked = [];
    const files = path => { asked.push(path.split("/").at(-1)); const n = Number(/-(\d+)\.json/.exec(path)[1]) - 1; return path.includes("sounds-") ? names.slice(n * 3, n * 3 + 3).map(name => [name, 0, 1, code]) : path.includes("run-") ? '{"id":"r"}' : '[{"text":"log"}]'; };
    const { Vault } = vault(files), row = { folder: "runs/a", parts: { sounds: 16, run: 1, debug: 1 } };
    assert.equal((await Vault.fetchRun(row, () => {}, false)).run.id, "r");
    assert.deepEqual(asked, ["run-001.json"]);
    asked.length = 0;
    const find = Vault.finder(row, new Set([...names].reverse()));
    assert.equal(Buffer.from(await find("040.wav")).toString(), "sound");
    assert.deepEqual(asked, ["sounds-014.json"], "the right file at the first try");
    assert.equal(await find("nothing.wav"), null);
    assert.deepEqual(plain(await Vault.log(row)), [{ text: "log" }]);
  },
  async "the list of runs comes from one file, and only new runs are read one by one"() {
    const summary = (id, created) => ({ offscript: "stored run", version: 1, id, created, parts: {} }), asked = [];
    const { Vault } = vault(url => {
      if (url.includes("/tree/")) return ["a", "b", "c"].map(name => ({ type: "directory", path: `runs/${name}`, oid: `seal ${name}` }));
      asked.push(url.split("/main/")[1]);
      if (url.includes("list.json")) return { rows: [{ folder: "runs/a", seal: "seal a", summary: summary("a", 1) }, { folder: "runs/b", seal: "an old seal", summary: summary("old", 2) }] };
      return summary(url.split("/").at(-2), 3);
    });
    assert.deepEqual(plain((await Vault.list()).map(row => row.id)).sort(), ["a", "b", "c"]);
    assert.deepEqual(asked.sort(), ["runs/_analytics/list.json", "runs/b/summary.json", "runs/c/summary.json"]);
    asked.length = 0;
    await Promise.all([Vault.list(), Vault.list()]);
    assert.deepEqual(asked, [], "nothing is read twice");
  },

  // The server
  async "only the team can search for papers, and gets clean text"() {
    const { default: server } = await import(`data:text/javascript,${encodeURIComponent(read("server/worker.js").replace(/^import .*cloudflare:workers.*$/m, "class DurableObject {}"))}`), asked = [], real = globalThis.fetch;
    globalThis.fetch = async url => { asked.push(new URL(url)); if (asked.length === 1) return new Response("busy", { status: 503 }); return new Response('<feed><entry><id>http://arxiv.org/abs/2511.03080v2</id><published>2025-11-05T00:00:00Z</published><title>Dates &amp;\n  times</title><summary> A <b>short</b> one </summary></entry><entry><id>http://arxiv.org/abs/bad id</id><title>x</title></entry></feed>'); };
    try {
      const ask = (code, q) => server.fetch(new Request(`https://x.dev/papers?q=${encodeURIComponent(q)}`, { headers: { origin: "https://sunilsk17.github.io", "x-offscript-code": code } }), { TEAM_CODE: "t".repeat(16), GUEST_CODE: "g".repeat(16) });
      assert.equal((await ask("g".repeat(16), "dates")).status, 403);
      assert.equal(asked.length, 0);
      assert.deepEqual(await (await ask("t".repeat(16), 'medicine labels") OR all:cats')).json(), { papers: [{ id: "2511.03080", title: "Dates & times", summary: "A short one", published: "2025-11-05" }] });
      const query = asked[0].searchParams.get("search_query");
      assert.ok(query.includes("abs:medicine OR abs:labels") && !query.includes('labels"') && !query.includes("all:cats") && asked.length === 3);
    } finally { globalThis.fetch = real; }
  },
  "a row keeps which voice ideas were tried and where they went wrong"() {
    const ideas = [{ id: "p-1", title: "Units", area: "unit", asks: "", pairs: [["5 km", "5 kilometres"]] }, { id: "p-2", title: "Not reached", asks: "", pairs: [["a", "b"]] }];
    const row = make(run("r1", [{ kind: "grid", part: "voice", cards: [], languages: [], cells: [["p-1", "hi-IN", 3, 3, "failed"], ["p-1", "ta-IN", 1, 0, "passed once"], ["p-2", "hi-IN", 0, 0, "to test"]] }], { goal: "pairs", pairs: ideas }));
    assert.deepEqual(row.ideas, [{ id: "p-1", title: "Units", area: "unit", pair: ["5 km", "5 kilometres"], all: 2, bad: 1, where: ["Hindi"] }]);
  },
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
    fetchRun: async ({ folder }) => { hub.fetched.push(folder); if (folder === hub.broken) throw new Error("cut off"); return { run: run(`r${folder.length}${folder.at(-1).charCodeAt(0)}`, [test(1, "look", { push: "date" }, [clip("a", ["changed words: x"]), clip("b")])], folder === hub.picked ? { picked: true } : {}) }; },
    keep: async (_, files) => { if (!hub.may) throw new Error("not allowed"); Object.assign(hub.files, plain(files)); },
  };
  const { Library } = load(["live/digest.js", "live/library.js"], { Vault, Store: { runs: async () => [] }, Debug: { add() {} }, about: { kinds: {}, threats: {}, fixes: {} } }, "Library");
  Library.names();
  return Library;
}
// The real vault, with a pretend Hugging Face
function vault(give) {
  const field = { value: "", checked: false }, elements = new Proxy({}, { get: () => field });
  return load(["live/vault.js"], { $: () => ({ elements }), addEventListener() {}, Server: { may: () => ({ results: true }), code: () => "", url: "https://x", ready: async () => {} }, Debug: { add() {} }, fetch: async url => ({ ok: true, status: 200, text: async () => JSON.stringify(give(url)), json: async () => give(url) }), crypto: {}, location: { hash: "" } }, "Vault");
}

let failed = 0;
for (const [name, work] of Object.entries(TESTS)) {
  try { await work(); console.log(`ok   ${name}`); }
  catch (error) { failed += 1; console.log(`FAIL ${name}\n     ${error.stack}`); }
}
console.log(`${Object.keys(TESTS).length - failed} of ${Object.keys(TESTS).length} passed`);
process.exitCode = failed ? 1 : 0;
