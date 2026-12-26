// The store for real runs: a private dataset on Hugging Face. This is the only file that talks to it, so another store could take its place.
const Vault = (() => {
  const HUB = "https://huggingface.co", PART = 4e6;      // characters in one file. Bigger files would need another way of sending
  const where = () => $("start").elements.vault.value.trim().replace(/^https:\/\/huggingface\.co\/datasets\//, "").replace(/\/+$/, "");
  const token = () => $("start").elements.vaultkey.value.trim();

  class Problem extends Error {}
  const WHY = { 401: "Hugging Face did not accept the token. Copy it again.", 403: "This token may not write to the dataset. Give it write access to this dataset.", 404: "Hugging Face cannot find this dataset, or the token may not see it. Check the name and the token.",
    413: "Hugging Face says the file is too big.", 429: "Hugging Face asks us to slow down. Wait a few minutes and try again." };

  async function ask(path, more = {}) {
    let reply;
    try { reply = await fetch(HUB + path, { cache: "no-store", credentials: "omit", ...more, headers: { Authorization: `Bearer ${token()}`, ...more.headers } }); }
    catch { throw new Problem("No answer from Hugging Face. Either there is no connection, or it does not allow this from a web page."); }
    Debug.add(reply.ok ? "info" : "warn", "store", `${more.method || "GET"} ${path.split("?")[0]}: ${reply.status}`);
    if (!reply.ok) throw new Problem(WHY[reply.status] || `Hugging Face answered ${reply.status}.`);
    return reply;
  }

  // Text to base64, a piece at a time so that long texts do not overflow
  function encode(text) {
    const bytes = new TextEncoder().encode(text);
    let out = "";
    for (let i = 0; i < bytes.length; i += 24576) out += btoa(String.fromCharCode(...bytes.subarray(i, i + 24576)));     // a multiple of 3, so the pieces join up
    return out;
  }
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
  return { check, test };
})();
