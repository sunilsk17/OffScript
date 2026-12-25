// Runs the Python agent away from the page, so the page stays responsive.
let ready;

async function start(base, pyodideBase) {
  importScripts(pyodideBase + "pyodide.js");
  const python = await loadPyodide({ indexURL: pyodideBase });
  await python.loadPackage("numpy", { messageCallback: () => {} });
  const files = ["__init__", "agent", "audio", "budget", "checks", "config", "facts", "fake", "ideas", "lab", "languages", "lines",
    "report", "review", "sarvam", "selftest", "shield", "stats", "variants"].map(name => `offscript/${name}.py`);
  files.push("live/bridge.py", ...["bengali", "english", "gujarati", "hindi", "kannada", "malayalam", "marathi", "odia", "punjabi", "short", "tamil", "telugu"].map(name => `lines/${name}.jsonl`));
  for (const folder of ["offscript", "live", "lines"]) python.FS.mkdirTree("/app/" + folder);
  await Promise.all(files.map(async file => {
    const reply = await fetch(base + file, { cache: "no-cache" });
    if (!reply.ok) throw new Error("Could not load " + file);
    python.FS.writeFile("/app/" + file, await reply.text());
  }));
  python.runPython("import sys; sys.path[:0] = ['/app', '/app/live']");
  return python.pyimport("bridge");
}

onmessage = async ({ data }) => {
  try {
    if (data.type === "load") {
      ready = start(data.base, data.pyodide);
      return postMessage({ type: "ready", planted: JSON.parse((await ready).planted()) });
    }
    const agent = await ready;
    const tell = text => {
      const message = JSON.parse(text);
      if (message.type !== "take") return postMessage(message);
      const bytes = agent.clip(message.name);  // hand the sound over with the message
      message.bytes = bytes.toJs();
      bytes.destroy();
      postMessage(message);
    };
    if (data.type === "practise") agent.practise(data.bugs, data.takes, data.seed, tell);
    if (data.type === "real") agent.test_real(data.key, data.settings, data.text, data.language, data.limit, tell);
    if (data.type === "check") tell(agent.ask_before(data.settings, data.text, data.language));
    if (data.type === "clean") postMessage({ type: "cleaned", text: agent.tidy(data.text) });
  } catch (error) {
    const lines = String(error.message || error).trim().split("\n");
    postMessage({ type: "failed", text: lines[lines.length - 1].replace(/^[\w.]+: /, "") }); // without the error's class name
  }
};
