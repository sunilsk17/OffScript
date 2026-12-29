// The store for real runs: a private dataset on Hugging Face. This is the only file that talks to it, so another store could take its place.
//
// Every run has a folder: its sound in parts, its log, the run itself, and last a summary. A folder without a summary is not finished.
// While the dataset is private, only people with a token can read it. Once it is public, the page shows a link to it by itself.
const Vault = (() => {
  const HUB = "https://huggingface.co", PART = 4e6;      // bytes in one file, about. Bigger files would need another way of sending
  const SHARED = "Offscript-team/voice-runs";      // owner/name of the team's dataset, so that visitors can see it once it is public. The name gives no access
  const typed = () => $("start").elements.vault.value.trim().replace(/^https:\/\/huggingface\.co\/datasets\//, "").replace(/\/+$/, "");
  const where = () => typed() || SHARED;
  // A token typed on this device goes straight to Hugging Face. Otherwise our server, which has its own, if it lets us.
  const token = () => $("start").elements.vaultkey.value.trim();

  const helped = () => !token() && where() === SHARED && Server.may().results;

  class Problem extends Error {}
  const WHY = { 401: "Hugging Face did not accept the token. Copy it again.", 403: "This token may not write to the dataset. Give it write access to this dataset.", 404: "Hugging Face cannot find this dataset, or the token may not see it. Check the name and the token.",
    413: "Hugging Face says the file is too big.", 429: "Hugging Face asks us to slow down. Wait a few minutes and try again." };

  async function ask(path, more = {}) {
    let reply;
    try { reply = await fetch((helped() ? `${Server.url}/hub` : HUB) + path, { cache: "no-store", credentials: "omit", ...more, headers: { ...(helped() ? Server.code() && { "x-offscript-code": Server.code() } : token() && { Authorization: `Bearer ${token()}` }), ...more.headers } }); }
    catch { throw Object.assign(new Problem("No answer from Hugging Face. Either there is no connection, or it does not allow this from a web page."), { cut: true }); }
    Debug.add(reply.ok ? "info" : "warn", "store", `${more.method || "GET"} ${path.split("?")[0]}: ${reply.status}`);
    if (!reply.ok) throw Object.assign(new Problem(WHY[reply.status] || `Hugging Face answered ${reply.status}.`), { status: reply.status });
    return reply;
  }
  // Busy or broken for a moment, or a teammate storing at the same time, is not a reason to give up on a whole run.
  async function patient(work) {
    for (const wait of [5, 20, 60]) {
      try { return await work(); }
      catch (error) { if (![409, 412, 429].includes(error.status) && !(error.status >= 500)) throw error; await new Promise(done => setTimeout(done, wait * pause)); }
    }
    return work();
  }
  // Reading again does no harm, so a connection that was cut is tried again as well. Nobody waits long for that.
  async function steady(work) {
    for (const wait of [1, 4]) {
      try { return await work(); }
      catch (error) { if (!error.cut && error.status !== 429 && !(error.status >= 500)) throw error; await new Promise(done => setTimeout(done, wait * pause)); }
    }
    return work();
  }
  let pause = 1000;

  // Base64, a piece at a time so that long texts do not overflow
  function base64(bytes) {
    let out = "";
    for (let i = 0; i < bytes.length; i += 24576) out += btoa(String.fromCharCode(...bytes.subarray(i, i + 24576)));     // a multiple of 3, so the pieces join up
    return out;
  }
  const encode = text => base64(new TextEncoder().encode(text));
  // One commit. `files` maps a path to its text, or to null to delete it. Returns the commit's ID.
  async function commit(summary, files) {
    const rows = [{ key: "header", value: { summary } }, ...Object.entries(files).map(([path, text]) => text === null ? { key: "deletedFile", value: { path } } : { key: "file", value: { path, content: encode(text), encoding: "base64" } })];
    const reply = await ask(`/api/datasets/${where()}/commit/main`, { method: "POST", headers: { "Content-Type": "application/x-ndjson" }, body: rows.map(row => JSON.stringify(row)).join("\n") });
    return (await reply.json()).commitOid;
  }
  const read = async (path, version = "main") => (await ask(`/datasets/${where()}/resolve/${version}/${path}`)).text();

  // A made-up run, for the test below. Nothing in it comes from a real voice.
  function madeUp() {
    const long = new Uint8Array(3.2e6), short = new Uint8Array(5000);       // the long clip does not fit in one file
    for (let at = 0; at < long.length; at += 65536) crypto.getRandomValues(long.subarray(at, at + 65536));
    crypto.getRandomValues(short);
    const now = Date.now(), clips = ["long.wav", "short.wav"].map(clip => ({ clip, text: "வணக்கம் 😊 \"test\"", heard: "வணக்கம்", bad: false, flags: [], warnings: [] }));
    return { sounds: { "long.wav": long, "short.wav": short }, run: { id: `test-${now}`, created: now, ended: now, debug: [{ at: now, level: "info", area: "store", text: "Made-up log line" }],
      events: [{ kind: "start", goal: "mistakes", language: "Tamil", live: false }, { kind: "case", id: 1, stage: "look", clips }, { kind: "done", made: 2, spent: 0 }] } };
  }
  // Does everything a real run needs, once, with the same code: store, list, open, compare, delete. `say` gets each step as it is done.
  async function check(say) {
    if (!/^[\w.-]+\/[\w.-]+$/.test(where())) throw new Problem("Write the dataset as owner/name, for example my-team/voice-runs.");
    if (!canStore()) throw new Problem("Add your team code or your Hugging Face token first.");
    const about = await (await ask(`/api/datasets/${where()}`)).json();
    if (about.private !== true) throw new Problem("Stopped: this dataset is public, so anyone could see what is stored. Make it private on Hugging Face first.");
    say("Found the dataset, and it is private.");
    const { run, sounds } = madeUp(), { folder, files } = await pack(run, "connection-test", async name => sounds[name]), written = [], started = Date.now();
    const at = async (step, work) => { try { return await work(); } catch (error) { if (error instanceof Problem) error.message = `${step}: ${error.message}`; throw error; } };
    try {
      await at("Storing", () => put(files, {}, () => {}, path => { written.push(path); }));
      say(`Stored a made-up run in ${files.length} files, in ${((Date.now() - started) / 1000).toFixed(1)} seconds.`);
      const row = (await at("Listing", () => list("connection-test"))).find(one => one.id === run.id);
      if (!row) throw new Problem("Listing: the run we just stored is not in the list.");
      say("Found it in the list.");
      const got = await at("Opening", () => fetchRun(row));
      if (JSON.stringify(got.run) !== JSON.stringify({ ...unnamed(run).run, debug: run.debug })) throw new Problem("Opening: the run that came back is not what we sent.");
      for (const [name, bytes] of Object.entries(sounds)) if (got.sounds[name]?.length !== bytes.length || got.sounds[name].some((byte, n) => byte !== bytes[n])) throw new Problem("Opening: the sound that came back is not what we sent.");
      say("Opened it. The results, log and sound are the same.");
    } finally {
      if (written.length) await commit("Remove the connection test", Object.fromEntries(written.map(path => [path, null]))).then(() => say("Deleted the test run.")).catch(() => say(`Could not delete the test run. Delete the folder ${folder} on Hugging Face.`, "no"));
    }
  }

  // Packing a run: everything becomes text files that are small enough

  const digest = async text => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)))].slice(0, 12).map(b => b.toString(16).padStart(2, "0")).join("");
  const LETTERS = Math.floor(PART / 3);      // an Indian letter takes three bytes, so a piece of text has fewer characters than a piece of sound
  const pieces = text => Array.from({ length: Math.max(1, Math.ceil(text.length / LETTERS)) }, (_, n) => text.slice(n * LETTERS, (n + 1) * LETTERS));
  const number = n => String(n + 1).padStart(3, "0");
  const folderOf = (run, root) => `${root}/${new Date(run.created).toISOString().slice(0, 16).replace(/[:T]/g, "-")}-${String(run.id).replace(/[^\w-]+/g, "-").slice(-40)}`;

  // Listeners are real people, so their names stay here. The log of a listening test holds their whole answer sheet, so that part goes too.
  function unnamed(run) {
    const { stored, debug = [], heard, ...rest } = run, names = new Map();
    const alias = name => { if (!names.has(name)) names.set(name, `Listener ${names.size + 1}`); return names.get(name); };
    const people = heard && Object.fromEntries(Object.entries(heard).map(([index, row]) => [index, { ...row, people: row.people?.map(one => ({ ...one, listener: alias(one.listener) })) }]));
    const log = debug.map(entry => /pack_results|make_pack|packed/.test(entry.text) ? { ...entry, data: "(left out, because it holds listeners' answers)" } : entry);
    return { run: { ...rest, ...(people && { heard: people }) }, debug: log, names: [...names.keys()].filter(name => name?.length > 1) };
  }
  const LOOKS_SECRET = /\bhf_[A-Za-z0-9]{20,}|\bsk_[A-Za-z0-9_-]{16,}/;
  function safe(text, names) {
    const secrets = ["key", "key2", "ideas", "vaultkey", "teamcode"].map(name => $("start").elements[name].value.trim()).concat(Server.code()).filter(value => value.length > 5);
    if (LOOKS_SECRET.test(text) || secrets.some(secret => text.includes(secret))) throw new Problem("Stopped: a key turned up in this run, so it was not sent.");
    if (names.some(name => text.toLowerCase().includes(`"${name.toLowerCase()}"`))) throw new Problem("Stopped: a listener's name turned up in this run, so it was not sent.");
  }
  // What people can change after a run ended. When this differs from what was sent, the run has to be sent again.
  const mark = run => digest(JSON.stringify([run.ears, run.heard, run.rechecks, run.notes, run.unsureHeard, run.ended, run.events.length]));

  // Sending

  const isLive = run => run.events.some(event => event.kind === "start" && event.live);
  const doing = new Map();      // runs being sent, or that could not be: {done, of} or {failed}
  let line = Promise.resolve();
  const current = async id => state?.run.id === id ? state.run : Store.run(id);     // the one the page is using, if there is one
  function tell(id, news) { news ? doing.set(id, news) : doing.delete(id); show(id); }

  async function send(id) {
    const live = await current(id);
    if (!live || !isLive(live)) return;
    if (Store.isBorrowed(id)) throw new Problem("This run already comes from the team's store.");
    const about = await (await patient(() => ask(`/api/datasets/${where()}`))).json();
    if (about.private !== true) throw new Problem("Stopped: this dataset is public, so nothing was sent.");
    const { folder, files, stamp } = await pack(live, "runs", name => Store.sound(id, name));
    const had = live.stored?.where === where() ? live.stored.files || {} : {}, now = {};
    const note = async more => { const target = await current(id); if (target) { target.stored = { where: where(), folder, files: { ...had, ...now }, ...more }; await Store.putRun(target); } };
    await put(files, had, n => tell(id, { done: n, of: files.length }), async (path, seal) => { now[path] = seal; await note({ stamp: live.stored?.stamp }); });
    await note({ stamp, at: Date.now() });
  }
  // Turns a run into its files: [path, function that makes the text]. `sound` gives the bytes of one clip.
  async function pack(live, root, sound) {
    const { run, debug, names } = unnamed(live), folder = folderOf(live, root), stamp = await mark(live), texts = { run: JSON.stringify(run), debug: JSON.stringify(debug) };
    for (const text of Object.values(texts)) safe(text, names);
    const files = [];       // functions, so that only one part is in memory at a time
    let part = [], size = 0;
    const close = () => { if (part.length) { const rows = part; files.push([`${folder}/sounds-${number(files.length)}.json`, async () => JSON.stringify(await Promise.all(rows.map(async ([name, from, to, n, of]) => [name, n, of, base64((await sound(name)).subarray(from, to))])))]); part = []; size = 0; } };
    const step = PART / 4 * 3;
    for (const name of [...Insight.soundsOf(live)].sort()) {
      const length = (await sound(name))?.length || 0, of = Math.ceil(length / step);
      for (let n = 0; n < of; n++) {
        const from = n * step, to = Math.min(length, from + step), cost = Math.ceil((to - from) / 3) * 4 + 100;
        if (size + cost > PART * 1.01) close();
        part.push([name, from, to, n, of]);
        size += cost;
      }
    }
    close();
    const parts = { sounds: files.length };
    for (const [name, text] of Object.entries(texts)) { const all = pieces(text); parts[name] = all.length; all.forEach((piece, n) => files.push([`${folder}/${name}-${number(n)}.json`, async () => JSON.stringify(piece)])); }
    files.push([`${folder}/summary.json`, async () => JSON.stringify({ offscript: "stored run", version: 1, ...Insight.summary(live), parts, stamp })]);
    return { folder, files, stamp };
  }
  // Sends the files one by one, and skips those that are already there.
  async function put(files, had, before, after) {
    for (const [n, [path, make]] of files.entries()) {
      before(n);
      const text = await make(), seal = await digest(text);
      if (had[path] !== seal) await patient(() => commit(`Store ${path.split("/").slice(1).join("/")}`, { [path]: text }));
      await after(path, seal);
    }
  }
  // One run at a time. The copy in this browser is never changed, whatever happens here.
  function store(id) {
    if (doing.get(id) && !doing.get(id).failed) return line;
    tell(id, { done: 0, of: 0 });
    line = line.then(() => send(id)).then(() => tell(id), error => { Debug.add("error", "store", `Could not store ${id}: ${error.message}`, { trace: error.stack }); tell(id, { failed: error instanceof Problem ? error.message : "Something went wrong. The debug log has the details." }); });
    return line;
  }
  const canStore = () => Boolean(where() && (token() || (helped() && Server.may().store)));
  // When a run ends. A visitor with only a Sarvam key has no token here, so nothing of theirs is ever sent.
  function auto(run) { if (canStore() && $("start").elements.autostore.checked && isLive(run)) store(run.id); }
  addEventListener("beforeunload", event => { if ([...doing.values()].some(one => !one.failed)) event.preventDefault(); });

  // What to show beside a run: [words, mood, may it be sent now]
  async function status(run) {
    if (!isLive(run) || (!canStore() && !run.stored)) return null;
    const news = doing.get(run.id);
    if (news?.failed) return [`Not stored. ${news.failed}`, " bad", "Try again"];
    if (news) return [news.of ? `Sending ${news.done + 1} of ${news.of}` : "Waiting to send", " none", ""];
    if (!run.stored?.at) return ["Only in this browser", " off", "Store"];
    return await mark(run) === run.stored.stamp ? ["Stored for the team", "", ""] : ["Changed since stored", " off", "Store again"];
  }
  async function show(id) {
    if (location.hash === "#runs") Insight.runs();
    if (!state || state.replay || !state.homes.some(home => home.run.id === id)) return;
    // The parts of a test are stored one by one, and shown as one: whatever still needs something comes first.
    const mine = state.homes.map(home => home.run.id), all = (await Promise.all(mine.map(async one => { const run = await current(one), words = run && await status(run); return words && { one, words }; }))).filter(Boolean), box = $("run-store");
    const says = (all.find(row => row.words[1] === " bad") || all.find(row => row.words[1] === " none") || all.find(row => row.words[2]) || all.at(-1))?.words;
    box.hidden = !says;
    if (says) box.replaceChildren(make("span", { className: "tag" + says[1], textContent: says[0] }), ...(says[2] && !state.going ? [button(says[2], () => { for (const row of all) if (row.words[2]) store(row.one); }, { className: "text" })] : []));
  }

  // Reading

  // The summaries of all runs also sit together in one file, so a visitor reads that one and not a file for each run. A folder's seal changes when
  // anything in it does, so only new and changed runs are read one by one. Whoever may write puts those in for the next visitor.
  const LIST = "runs/_analytics/list.json", seen = new Map();
  const halves = new Map();      // folders whose upload never finished, so they have no summary. Asked for again only when something in them changes
  const asking = new Map();      // several parts of the page ask at the same time, and one answer is enough
  function list(root = "runs") {
    const key = `${where()} ${root}`;
    if (!asking.has(key)) asking.set(key, listed(root).finally(() => asking.delete(key)));
    return asking.get(key);
  }
  async function listed(root) {
    let rows;
    try { rows = await (await ask(`/api/datasets/${where()}/tree/main/${root}?limit=1000`)).json(); }
    catch (error) { if (error.status === 404 && (await ask(`/api/datasets/${where()}`)).ok) return []; throw error; }     // nothing stored yet
    const runs = rows.filter(row => row.type === "directory" && !/\/_[^/]*$/.test(row.path) && !(row.oid && halves.get(row.path) === row.oid));
    const known = row => row.oid && seen.get(`${where()} ${row.path}`)?.seal === row.oid ? seen.get(`${where()} ${row.path}`).summary : null, note = (path, seal, summary) => seen.set(`${where()} ${path}`, { seal, summary });
    if (root === "runs" && runs.some(row => !known(row))) for (const row of (await page(LIST).catch(() => null))?.rows || []) note(row.folder, row.seal, row.summary);
    const lacking = runs.filter(row => !known(row));
    const found = await Promise.all(runs.map(async row => { try { if (!known(row)) note(row.path, row.oid, JSON.parse(await steady(() => read(`${row.path}/summary.json`)))); return { folder: row.path, ...seen.get(`${where()} ${row.path}`).summary }; } catch (error) { if (error.status === 404) halves.set(row.path, row.oid); if (error.status === 404 || error instanceof SyntaxError) return null; throw error; } }));
    if (root === "runs" && lacking.some(known) && ![...doing.values()].some(one => !one.failed) && canStore()) keep("Update the list of runs", { [LIST]: { offscript: "list of runs", version: 1, at: Date.now(), rows: runs.filter(known).map(row => ({ folder: row.path, seal: row.oid, summary: known(row) })) } }).catch(error => Debug.add("warn", "store", `The list of runs could not be updated: ${error.message}`));
    return found.filter(row => row?.offscript === "stored run" && row.version === 1).sort((a, b) => b.created - a.created);
  }
  async function fetchRun(row, say = () => {}, sound = true) {
    const names = Object.entries(row.parts).filter(([kind]) => sound === true || kind === (sound || "run")).flatMap(([kind, count]) => Array.from({ length: count }, (_, n) => [kind, `${row.folder}/${kind}-${number(n)}.json`])), got = {};
    let next = 0, done = 0;
    await Promise.all([0, 1, 2].map(async () => { while (next < names.length) { const [, path] = names[next++]; got[path] = JSON.parse(await steady(() => read(path))); say(++done, names.length); } }));
    const all = kind => names.filter(([which]) => which === kind).map(([, path]) => got[path]), clips = {};
    for (const [name, n, , text] of all("sounds").flat()) (clips[name] ||= [])[n] = Uint8Array.from(atob(text), c => c.charCodeAt(0));
    const sounds = Object.fromEntries(Object.entries(clips).map(([name, list]) => { const whole = new Uint8Array(list.reduce((sum, one) => sum + one.length, 0)); let at = 0; for (const one of list) { whole.set(one, at); at += one.length; } return [name, whole]; }));
    if (sound === "debug") return { debug: JSON.parse(all("debug").join("") || "[]") };
    return { run: { ...JSON.parse(all("run").join("")), debug: sound ? JSON.parse(all("debug").join("")) : [] }, sounds };
  }
  // The folders of the runs, without opening any. `seal` changes when anything in a folder does.
  async function folders(root = "runs") {
    try { return (await (await steady(() => ask(`/api/datasets/${where()}/tree/main/${root}?limit=1000`))).json()).filter(row => row.type === "directory" && !/\/_[^/]*$/.test(row.path)).map(row => ({ folder: row.path, seal: row.oid || "" })); }
    catch (error) { if (error.status === 404) return []; throw error; }
  }
  // One small file that belongs to no run, such as the index. Null when there is none yet.
  async function page(path) { try { return JSON.parse(await steady(() => read(path))); } catch (error) { if (error.status === 404) return null; throw error; } }
  // Writes such files. The same care as for a run: only to a private dataset, and never with a key inside.
  async function keep(summary, files) {
    if (!canStore()) throw new Problem("Only the team can change this.");
    const texts = Object.fromEntries(Object.entries(files).map(([path, value]) => [path, JSON.stringify(value)]));
    for (const text of Object.values(texts)) safe(text, []);
    if ((await (await steady(() => ask(`/api/datasets/${where()}`))).json()).private !== true) throw new Problem("Stopped: this dataset is public, so nothing was sent.");
    return patient(() => commit(summary, texts));
  }
  // One clip of a stored run, without loading the others. The parts are in order of name, so the right one is found by halving.
  const lately = new Map();
  async function part(folder, n) {
    const path = `${folder}/sounds-${number(n)}.json`;
    if (!lately.has(path)) { lately.set(path, steady(() => read(path)).then(JSON.parse)); lately.get(path).catch(() => lately.delete(path)); if (lately.size > 6) lately.delete(lately.keys().next().value); }
    return lately.get(path);
  }
  // near: where it should be, from 0 to 1. Then the first try is usually right, or next to it.
  async function clip(row, name, near) {
    let low = 0, high = (row.parts?.sounds || 0) - 1, guess = near >= 0 ? Math.min(high, Math.floor(near * (high + 1))) : -1, tries = 0;
    while (low <= high) {
      const at = guess >= low && guess <= high ? guess : (low + high) >> 1, rows = await part(row.folder, at), mine = rows.filter(one => one[0] === name);
      if (mine.length) {
        const got = [], of = mine[0][2], take = list => { for (const one of list) if (one[0] === name) got[one[1]] = Uint8Array.from(atob(one[3]), c => c.charCodeAt(0)); };      // a long clip can go on in the next part
        take(mine);
        for (let next = at - 1; next >= 0 && !got[0]; next--) take(await part(row.folder, next));
        for (let next = at + 1; next < row.parts.sounds && !got[of - 1]; next++) take(await part(row.folder, next));
        return got.filter(Boolean).length === of ? new Blob(got, { type: "audio/wav" }) : null;
      }
      if (name < rows[0][0]) high = at - 1; else low = at + 1;
      guess = guess >= 0 && ++tries < 3 ? (name < rows[0][0] ? high : low) : -1;
    }
    return null;
  }
  // Gets the sounds of a run one at a time, when somebody wants to hear them
  function finder(row, names) {
    const all = [...names].sort();
    return async name => { const sound = await clip(row, name, all.indexOf(name) / all.length); return sound && new Uint8Array(await sound.arrayBuffer()); };
  }
  const log = async row => (await fetchRun({ ...row, parts: { debug: row.parts.debug } }, () => {}, "debug")).debug;
  // May this visitor read the stored runs?
  let public_;
  async function canRead() { await Server.ready(); return Boolean(token() || helped() || await (public_ ||= isOpen())); }
  // Can anyone read the team's dataset? Asked without a token, so this is what a visitor would get.
  async function isOpen() {
    if (!SHARED) return false;
    try { const reply = await fetch(`${HUB}/api/datasets/${SHARED}`, { credentials: "omit" }); return reply.ok && (await reply.json()).private === false; } catch { return false; }
  }

  // The private/ pack from the dataset, for the local agent to run. Only what the engine loads: the folder also holds evidence of many megabytes. {subpath: text}.
  // Best-effort: {} when there is no access or nothing stored, so the app falls back to whatever this host ships.
  async function privatePack() {
    if (!token() && !helped()) return {};      // no way in, so do not even ask
    let rows;
    try { rows = await (await ask(`/api/datasets/${where()}/tree/main/private?recursive=true&limit=1000`)).json(); }
    catch { return {}; }
    const out = {};
    await Promise.all(rows.filter(row => /^private\/(pack|__init__)\.py$/.test(row.path)).map(async row => {
      try { out[row.path.replace(/^private\//, "")] = await read(row.path); } catch { /* skip a file we cannot read */ }
    }));
    return out;
  }

  // The button in Settings
  async function test() {
    const list = $("vault-steps"), go = $("vault-test"), say = (text, mood = "") => list.append(make("li", { className: mood, textContent: text }));
    list.replaceChildren();
    go.disabled = true;
    go.textContent = "Testing…";
    try { await check(say); say("Everything works. Real runs can be stored here.", "yes"); }
    catch (error) { say(error instanceof Problem ? error.message : `Something went wrong: ${error.message}`, "no"); if (!(error instanceof Problem)) Debug.add("error", "store", String(error), { trace: error.stack }); }
    go.disabled = false;
    go.textContent = "Test the connection";
  }
  return { check, test, store, auto, status, show, list, folders, page, keep, clip, finder, log, canRead, fetchRun, isOpen, privatePack, canStore, isLive, where, hurry() { pause = 1; } };
})();
