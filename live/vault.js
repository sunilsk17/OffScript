// The store for real runs: a private dataset on Hugging Face. This is the only file that talks to it, so another store could take its place.
//
// Every run has a folder: its sound in parts, its log, the run itself, and last a summary. A folder without a summary is not finished.
// While the dataset is private, only people with a token can read it. Once it is public, the page shows a link to it by itself.
const Vault = (() => {
  const HUB = "https://huggingface.co", PART = 4e6;      // bytes in one file, about. Bigger files would need another way of sending
  const SHARED = "";      // owner/name of the team's dataset, so that visitors can see it once it is public. The name gives no access
  const typed = () => $("start").elements.vault.value.trim().replace(/^https:\/\/huggingface\.co\/datasets\//, "").replace(/\/+$/, "");
  const where = () => typed() || SHARED;
  const token = () => $("start").elements.vaultkey.value.trim();

  class Problem extends Error {}
  const WHY = { 401: "Hugging Face did not accept the token. Copy it again.", 403: "This token may not write to the dataset. Give it write access to this dataset.", 404: "Hugging Face cannot find this dataset, or the token may not see it. Check the name and the token.",
    413: "Hugging Face says the file is too big.", 429: "Hugging Face asks us to slow down. Wait a few minutes and try again." };

  async function ask(path, more = {}) {
    let reply;
    try { reply = await fetch(HUB + path, { cache: "no-store", credentials: "omit", ...more, headers: { ...(token() && { Authorization: `Bearer ${token()}` }), ...more.headers } }); }
    catch { throw new Problem("No answer from Hugging Face. Either there is no connection, or it does not allow this from a web page."); }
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

  // Does everything a real run needs, once: see the dataset, write, read back, delete. `say` gets each step as it is done.
  async function check(say) {
    if (!/^[\w.-]+\/[\w.-]+$/.test(where())) throw new Problem("Write the dataset as owner/name, for example my-team/voice-runs.");
    if (!token()) throw new Problem("Add your Hugging Face token first.");
    const about = await (await ask(`/api/datasets/${where()}`)).json();
    if (about.private !== true) throw new Problem("Stopped: this dataset is public, so anyone could see what is stored. Make it private on Hugging Face first.");
    say("Found the dataset, and it is private.");
    const folder = `connection-test/${Date.now()}`, random = Array.from({ length: 4096 }, () => Math.random().toString(36).slice(2, 12).padEnd(10, "0")).join("");
    const files = { [`${folder}/small.json`]: JSON.stringify({ hello: "வணக்கம்", at: Date.now() }), [`${folder}/part.json`]: JSON.stringify({ sound: random.repeat(Math.ceil(PART / random.length)).slice(0, PART) }) };
    let written = [];
    try {
      for (const [path, text] of Object.entries(files)) {
        const big = path.endsWith("part.json"), started = Date.now(), version = await commit("Connection test", { [path]: text });
        written.push(path);
        say(big ? `Wrote a file as big as the sound of a run is split into, in ${((Date.now() - started) / 1000).toFixed(1)} seconds.` : "Wrote a small file.");
        if (await read(path, version) !== text) throw new Problem("What came back is not what we sent.");
        say(big ? "Read it back, and it is the same." : "Read it back, and it is the same.");
      }
    } finally {
      if (written.length) await commit("Remove the connection test", Object.fromEntries(written.map(path => [path, null]))).then(() => say("Deleted the test files.")).catch(() => say(`Could not delete the test files. Delete the folder ${folder} by hand.`));
    }
  }

  // Packing a run: everything becomes text files that are small enough

  const digest = async text => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)))].slice(0, 12).map(b => b.toString(16).padStart(2, "0")).join("");
  const LETTERS = Math.floor(PART / 3);      // an Indian letter takes three bytes, so a piece of text has fewer characters than a piece of sound
  const pieces = text => Array.from({ length: Math.max(1, Math.ceil(text.length / LETTERS)) }, (_, n) => text.slice(n * LETTERS, (n + 1) * LETTERS));
  const number = n => String(n + 1).padStart(3, "0");
  const folderOf = run => `runs/${new Date(run.created).toISOString().slice(0, 16).replace(/[:T]/g, "-")}-${String(run.id).replace(/[^\w-]+/g, "-").slice(-40)}`;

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
    const secrets = ["key", "key2", "ideas", "vaultkey"].map(name => $("start").elements[name].value.trim()).filter(value => value.length > 5);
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
    const { run, debug, names } = unnamed(live), folder = folderOf(live), stamp = await mark(live), texts = { run: JSON.stringify(run), debug: JSON.stringify(debug) };
    for (const text of Object.values(texts)) safe(text, names);
    const files = [];       // [path, function that makes the text], so that only one part is in memory at a time
    let part = [], size = 0;
    const close = () => { if (part.length) { const rows = part; files.push([`${folder}/sounds-${number(files.length)}.json`, async () => JSON.stringify(await Promise.all(rows.map(async ([name, from, to, n, of]) => [name, n, of, base64((await Store.sound(id, name)).subarray(from, to))])))]); part = []; size = 0; } };
    const step = PART / 4 * 3;
    for (const name of [...Insight.soundsOf(live)].sort()) {
      const length = (await Store.sound(id, name))?.length || 0, of = Math.ceil(length / step);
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
    const had = live.stored?.where === where() ? live.stored.files || {} : {}, now = {};
    const note = async more => { const target = await current(id); if (target) { target.stored = { where: where(), folder, files: { ...had, ...now }, ...more }; await Store.putRun(target); } };
    for (const [n, [path, make]] of files.entries()) {
      tell(id, { done: n, of: files.length });
      const text = await make(), seal = await digest(text);
      if (had[path] !== seal) { await patient(() => commit(`Store ${path.split("/").slice(1).join("/")}`, { [path]: text })); }
      now[path] = seal;
      await note({ stamp: live.stored?.stamp });
    }
    await note({ stamp, at: Date.now() });
  }
  // One run at a time. The copy in this browser is never changed, whatever happens here.
  function store(id) {
    if (doing.get(id) && !doing.get(id).failed) return line;
    tell(id, { done: 0, of: 0 });
    line = line.then(() => send(id)).then(() => tell(id), error => { Debug.add("error", "store", `Could not store ${id}: ${error.message}`, { trace: error.stack }); tell(id, { failed: error instanceof Problem ? error.message : "Something went wrong. The debug log has the details." }); });
    return line;
  }
  const canStore = () => Boolean(where() && token());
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
    if (state?.run.id !== id || state.replay) return;
    const says = await status(state.run), box = $("run-store");
    box.hidden = !says;
    if (says) box.replaceChildren(make("span", { className: "tag" + says[1], textContent: says[0] }), ...(says[2] && !state.going ? [button(says[2], () => store(id), { className: "text" })] : []));
  }

  // Reading

  async function list() {
    let rows;
    try { rows = await (await ask(`/api/datasets/${where()}/tree/main/runs?limit=1000`)).json(); }
    catch (error) { if (error.status === 404 && (await ask(`/api/datasets/${where()}`)).ok) return []; throw error; }     // nothing stored yet
    const found = await Promise.all(rows.filter(row => row.type === "directory").map(async row => { try { return { folder: row.path, ...JSON.parse(await read(`${row.path}/summary.json`)) }; } catch (error) { if (error.status === 404 || error instanceof SyntaxError) return null; throw error; } }));
    return found.filter(row => row?.offscript === "stored run" && row.version === 1).sort((a, b) => b.created - a.created);
  }
  async function fetchRun(row, say = () => {}) {
    const names = Object.entries(row.parts).flatMap(([kind, count]) => Array.from({ length: count }, (_, n) => [kind, `${row.folder}/${kind}-${number(n)}.json`])), got = {};
    let next = 0, done = 0;
    await Promise.all([0, 1, 2].map(async () => { while (next < names.length) { const [, path] = names[next++]; got[path] = JSON.parse(await patient(() => read(path))); say(++done, names.length); } }));
    const all = kind => names.filter(([which]) => which === kind).map(([, path]) => got[path]), clips = {};
    for (const [name, n, , text] of all("sounds").flat()) (clips[name] ||= [])[n] = Uint8Array.from(atob(text), c => c.charCodeAt(0));
    const sounds = Object.fromEntries(Object.entries(clips).map(([name, list]) => { const whole = new Uint8Array(list.reduce((sum, one) => sum + one.length, 0)); let at = 0; for (const one of list) { whole.set(one, at); at += one.length; } return [name, whole]; }));
    return { run: { ...JSON.parse(all("run").join("")), debug: JSON.parse(all("debug").join("")) }, sounds };
  }
  // Can anyone read the team's dataset? Asked without a token, so this is what a visitor would get.
  async function isOpen() {
    if (!SHARED) return false;
    try { const reply = await fetch(`${HUB}/api/datasets/${SHARED}`, { credentials: "omit" }); return reply.ok && (await reply.json()).private === false; } catch { return false; }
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
  return { check, test, store, auto, status, show, list, fetchRun, isOpen, canStore, isLive, where, hurry() { pause = 1; } };
})();
