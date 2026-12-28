// Runs the Python agent away from the page, so the page stays responsive.
let ready;

async function start(base, pyodideBase, privateFiles) {
  importScripts(pyodideBase + "pyodide.js");
  const python = await loadPyodide({ indexURL: pyodideBase });
  await python.loadPackage("numpy", { messageCallback: () => {} });
  const files = ["__init__", "agent", "amounts", "areas", "audio", "budget", "checks", "compare", "config", "deepseek", "details", "digits", "explore", "facts", "fake", "feelings", "focus", "forecast", "grid", "ideas", "judge", "lab", "languages", "limits", "lines", "mirror", "strain", "examine", "hearing",
    "messages", "notebook", "odds", "pack", "pairs", "prove", "repair", "report", "review", "rules", "sarvam", "seeds", "selftest", "shield", "spec", "stats", "surface", "sweep", "trail", "threats", "tone", "variants"].map(name => `offscript/${name}.py`);
  files.push("live/bridge.py", "voices.example.toml", "lines/proof.json", "lines/messages.json", "lines/limits.json", "lines/numbers.json", ...["bengali", "english", "gujarati", "hindi", "kannada", "malayalam", "marathi", "odia", "punjabi", "short", "tamil", "telugu"].map(name => `lines/${name}.jsonl`));
  for (const folder of ["offscript", "live", "lines"]) python.FS.mkdirTree("/app/" + folder);
  await Promise.all(files.map(async file => {
    const reply = await fetch(base + file, { cache: "no-cache" });
    if (!reply.ok) throw new Error("Could not load " + file);
    python.FS.writeFile("/app/" + file, await reply.text());
  }));
  // The private checks. From the team's Hugging Face dataset when the page has access (so app-only sessions stay
  // current), otherwise from this host if it ships them. A host without them answers 404 or the home page, both ignored.
  if (privateFiles && Object.keys(privateFiles).length) {
    for (const [sub, text] of Object.entries(privateFiles)) {
      const full = "/app/private/" + sub;
      python.FS.mkdirTree(full.slice(0, full.lastIndexOf("/")));
      python.FS.writeFile(full, text);
    }
  } else {
    const extra = await fetch(base + "private/pack.py", { cache: "no-cache" }).catch(() => null);
    if (extra?.ok && !(extra.headers.get("content-type") || "").includes("text/html")) {
      python.FS.mkdirTree("/app/private");
      python.FS.writeFile("/app/private/pack.py", await extra.text());
    }
  }
  python.runPython("import sys; sys.path[:0] = ['/app', '/app/live']");
  const bridge = python.pyimport("bridge");
  bridge.listen_in(text => postMessage({ type: "debug", ...JSON.parse(text) }));
  return bridge;
}

onmessage = async ({ data }) => {
  try {
    if (data.type === "load") {
      ready = start(data.base, data.pyodide, data.private);
      return postMessage({ type: "ready", planted: JSON.parse((await ready).planted()), about: JSON.parse((await ready).about()) });
    }
    const agent = await ready;
    const tell = text => {
      const message = JSON.parse(text);
      if (message.type === "sound") {      // bytes travel beside the message, for the page to store
        const sound = agent.loop_clip(message.name);
        postMessage({ ...message, bytes: sound.toJs() });
        return sound.destroy();
      }
      if (message.type !== "take") return postMessage(message);
      const bytes = agent.clip(message.name);  // hand the sound over with the message
      message.bytes = bytes.toJs();
      bytes.destroy();
      postMessage(message);
    };
    if (data.type === "practise") agent.practise(data.bugs, data.takes, data.seed, tell);
    if (data.type === "real") agent.test_real(data.key, data.settings, data.text, data.language, data.limit, tell);
    if (data.type === "check") tell(agent.ask_before(data.settings, data.text, data.language));
    if (data.type === "proof_setup") tell(agent.proof_setup(data.settings, data.language, data.practice));
    if (data.type === "lock") tell(agent.lock_rule(data.practice, data.key, data.settings, data.language, data.feeling, data.changes, data.stays, data.lines, data.approved_by, data.limit));
    if (data.type === "prove") agent.run_proof(tell);
    if (data.type === "loop") agent.run_loop(data.live, data.key, data.settings, data.language, data.scene, data.goal, data.hidden, data.limit, data.tests, data.seed, tell, data.notes || "", data.wanted || "", data.voice || 0, data.key2 || "", data.owner || false, data.ideas || "", data.queue || "", data.share || false, data.shuffle || false, data.suspects !== false, data.every || false, data.pairs || "");
    if (data.type === "focus") tell(agent.read_focus(data.text, data.live, data.key, data.settings));
    if (data.type === "recheck_all") agent.recheck_all(data.items, data.key, data.settings, data.limit, tell);
    if (data.type === "notebook") tell(agent.read_notebook(data.text));
    if (data.type === "merge") tell(agent.merge_notebooks(data.text, data.voice, data.others));
    if (data.type === "judge") tell(agent.judge_lessons(data.text, data.said));
    if (data.type === "compare") agent.compare_once(data.seed, tell);
    if (data.type === "scout") tell(agent.scout(data.live, data.ideas || "", data.settings, data.count, data.second, data.past, data.key || "", data.share || false, data.have || "", data.wish || ""));
    if (data.type === "pair") tell(agent.voice_ideas(data.ideas || "", data.key || "", data.count, data.have, data.wish || "", data.results || "", data.share || false, data.covered || "", data.area || "", data.papers || ""));
    if (data.type === "fix") tell(agent.fix_check(data.item, data.wish || "", data.ideas || "", data.key || "", data.settings, data.live, data.second));
    if (data.type === "vet") tell(agent.vet_fix(data.id, data.patch, data.spec || "", data.settings, data.live, data.second));
    if (data.type === "calibrate") tell(agent.calibrate(data.id, data.spec || "", data.language));
    if (data.type === "loop_again") agent.loop_again(data.index, data.repaired, tell);
    if (data.type === "loop_pack") tell(agent.loop_pack(data.index));
    if (data.type === "picture") tell(agent.picture(data.sound, data.plain || null));
    if (data.type === "redo") tell(agent.redo(data.step, data.given, data.sound || null, data.live, data.key, data.settings));
    if (data.type === "proof_clip" || data.type === "loop_clip") {
      const sound = agent[data.type](data.name);
      postMessage({ type: "proof_clip", bytes: sound.toJs() });
      sound.destroy();
    }
    if (data.type === "keep_clip") {
      const sound = agent.loop_clip(data.name);
      postMessage({ type: "sound", name: data.name, bytes: sound.toJs() });
      sound.destroy();
    }
    if (data.type === "make_pack") tell(agent.make_pack(data.calm, data.upset));
    if (data.type === "pack_results") tell(agent.pack_results(data.key, data.votes));
    if (data.type === "clean") postMessage({ type: "cleaned", text: agent.tidy(data.text) });
  } catch (error) {
    const lines = String(error.message || error).trim().split("\n");
    const ours = ["proof_setup", "lock", "prove", "proof_clip", "make_pack", "pack_results"].includes(data.type);
    postMessage({ type: data.type === "scout" ? "scout_failed" : data.type.startsWith("loop") ? "loop_failed" : ["focus", "compare", "notebook", "merge", "judge", "calibrate", "fix", "vet", "pair"].includes(data.type) ? `${data.type}_failed` : ["picture", "redo"].includes(data.type) ? "step_failed" : ours ? "proof_failed" : "failed", during: data.type, id: data.id, trace: String(error.message || error), text: lines[lines.length - 1].replace(/^[\w.]+: /, "") }); // without the error's class name
  }
};
