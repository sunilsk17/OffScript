// What one check sent, what came back, the sound, what Saaras heard, and how it was judged. Stored with the run, in this browser only.

const Trail = (() => {
  const NAMES = { speak: "Speech request", stream: "Streaming speech request", listen: "Saaras transcription", dict_create: "Create dictionary", dict_update: "Update dictionary", dict_get: "Read dictionary", dict_list: "List dictionaries", dict_delete: "Delete dictionary", call: "Request", judge: "Judge request", translate: "Translation" };
  const pretty = value => JSON.stringify(value, null, 2);
  const outcome = step => step.response?.error ? (step.response.status >= 400 && step.response.status < 500 ? `refused (${step.response.status})` : `no answer${step.response.status ? ` (${step.response.status})` : ""}, ${step.response.error}`) : step.response?.status != null ? String(step.response.status) : "answered";

  async function play(run, name) {
    const bytes = name ? await Store.sound(run, name).catch(() => null) : null;
    return bytes ? make("audio", { controls: true, src: URL.createObjectURL(new Blob([bytes], { type: "audio/wav" })) }) : make("p", { className: "soft", textContent: name ? "The sound is not stored." : "No sound in this request." });
  }

  const find = async id => state?.run.id === id ? state.run : await Store.run(id);
  const isLive = run => run?.settings?.live ?? run?.events.find(event => event.kind === "start")?.live ?? false;

  // The same request as a command, to repeat it without any of our code.
  function command(item) {
    const quote = text => `'${String(text).replaceAll("'", "'\\''")}'`, base = "https://api.sarvam.ai", dicts = `${base}/text-to-speech/pronunciation-dictionary`, args = item.request?.args || [];
    if (JSON.stringify(item.request || "").includes("characters in all)")) return "";     // it was shortened to store it
    const key = item.account === "second" ? "$SECOND_SARVAM_KEY" : "$SARVAM_API_KEY", start = `curl -sS -w '\nHTTP %{http_code}\n' -H "api-subscription-key: ${key}"`;
    const file = words => `printf %s ${quote(JSON.stringify({ pronunciations: words }))} > dictionary.json\n`, id = value => encodeURIComponent(value);
    return { speak: () => `${start} -H 'Content-Type: application/json' -d ${quote(JSON.stringify(item.request))} -o answer.json ${base}/text-to-speech\n# The sound: python3 -c "import json,base64;open('answer.wav','wb').write(base64.b64decode(json.load(open('answer.json'))['audios'][0]))"`,
      stream: () => `${start} -H 'Content-Type: application/json' -d ${quote(JSON.stringify(item.request))} -o answer.bin ${base}/text-to-speech/stream`,
      listen: () => `${start} -F 'file=@clip.wav;type=audio/wav' -F model=saaras:v4 -F mode=verbatim -F language_code=${item.request.language_code} ${base}/speech-to-text`,
      dict_create: () => `${file(args[0])}${start} -F 'file=@dictionary.json;type=application/json' ${dicts}`,
      dict_update: () => `${file(args[1])}${start} -X PUT -F 'file=@dictionary.json;type=application/json' ${quote(`${dicts}?dict_id=${id(args[0])}`)}`,
      dict_get: () => `${start} ${quote(`${dicts}/${id(args[0])}`)}`, dict_list: () => `${start} ${dicts}`,
      dict_delete: () => `${start} -X DELETE ${quote(`${dicts}?dict_id=${id(args[0])}`)}` }[item.op]?.() || "";
  }

  // Three ways to check a verdict: test the judge, repeat the check, and say what you think.
  const asked = new Map();
  function calibrated(data) { asked.get(data.id)?.(data); asked.delete(data.id); }
  async function verify(box, item, id) {
    const run = await find(id);
    if (!run) return;
    const spec = run.events.filter(event => event.kind === "checks").flatMap(event => event.checks).findLast(check => check.id === item.id)?.spec, live = isLive(run), out = make("p", { className: "soft", role: "status" });
    const says = (text, mood = "soft") => { out.className = mood; out.textContent = text; };
    const judgeTest = button("Test the judge (free)", () => {
      if (!ready || state?.going) return says(ready ? "A run is going on. Wait for it to finish, or stop it." : "The engine is still loading.");
      judgeTest.disabled = true;
      says("Trying this check on pretend voices whose faults we know…");
      asked.set(item.id, data => {
        judgeTest.disabled = false;
        if (data.text) return says(data.text, "problem");
        if (data.healthy === "skipped") return says(`It could not run on the pretend voice: ${data.detail} So the judge is untested here.`);
        if (data.healthy !== "held" && data.healthy !== "noted") return says(`Do not trust this check yet: on a voice with no faults it said "${data.healthy}". ${data.detail}`, "problem");
        says(data.caught.length ? `It passed. A healthy voice held, and it broke on ${data.caught.length} of ${data.tried} planted faults: ${data.caught.join("; ")}. The others are not its job.`
          : `Half proven. A healthy voice held, but none of the ${data.tried} planted faults makes it break, so nothing shows it can catch a real one.`);
      });
      worker.postMessage({ type: "calibrate", id: item.id, spec: spec ? JSON.stringify(spec) : "", language: run.settings?.language || "hi-IN" });
    });
    const repeat = button(live ? "Run it 3 more times on the real voice (spends credits)" : "Run it 3 more times (simulation, free)", () => says(Hypotheses.verify(item.id, spec, run)));
    const mine = run.reviews?.[item.id], note = make("input", { type: "text", placeholder: "Why? Optional", value: mine?.note || "", ariaLabel: "Your note" }), choices = make("div", { className: "seg", role: "group", ariaLabel: "Your verdict" });
    const mark = async verdict => {
      item.review = (run.reviews ||= {})[item.id] = { verdict, note: note.value.trim(), at: Date.now() };
      paint();
      try { if (state?.run === run && state.going) await keep(true); else await Store.putRun(run); } catch (error) { says(`Your verdict could not be stored: ${error.message}`, "problem"); }
    };
    const paint = () => choices.replaceChildren(...["agree", "disagree", "not sure"].map(verdict => make("button", { type: "button", textContent: verdict[0].toUpperCase() + verdict.slice(1), ariaPressed: String(run.reviews?.[item.id]?.verdict === verdict), onclick: () => mark(verdict) })));
    note.onchange = () => { const now = run.reviews?.[item.id]; if (now) mark(now.verdict); };
    paint();
    box.append(make("h4", { textContent: "Verify it" }), make("ol", { className: "verify" },
      make("li", {}, make("b", { textContent: "Is the judge right? " }), "Tries this check on pretend voices with known faults.", make("div", {}, judgeTest)),
      make("li", {}, make("b", { textContent: "Does it repeat? " }), "Fresh requests each time. Runs that disagree are not counted as a finding.", make("div", {}, repeat)),
      make("li", {}, make("b", { textContent: "Look for yourself. " }), live ? "Open a request above, play the sound, or copy its command and run it without this tool." : "Open a request above and play the sound. A simulation says nothing about the real voice."),
      make("li", {}, make("b", { textContent: "Do you agree with the verdict? " }), make("div", { className: "verify-row" }, choices, note))), out);
  }

  function step(run, item, index) {
    const body = make("div", { className: "trail-body" }), opened = { done: false };
    const who = item.account === "second" ? "second account" : "first account";
    const node = make("details", { className: "trail-step" }, make("summary", {}, make("b", { textContent: `${index + 1}. ${NAMES[item.op] || item.op}` }), make("span", { className: "soft", textContent: `${item.run ? ` run ${item.run},` : ""} ${who}, ${outcome(item)}, ${item.took ?? "?"} s${item.shared_with ? ", shared with an earlier check" : ""}` })), body);
    node.ontoggle = async () => {
      if (!node.open || opened.done) return;
      opened.done = true;
      body.append(make("p", { className: "soft", textContent: "Sent" }), make("pre", { textContent: pretty(item.request) }));
      body.append(make("p", { className: "soft", textContent: item.op === "listen" ? "What Saaras heard" : "Came back" }));
      if (item.op === "listen" && item.response?.text != null) body.append(make("p", { className: "heard", textContent: `“${item.response.text}”` }));
      body.append(make("pre", { textContent: pretty(item.response) }));
      if (item.clip) body.append(make("p", { className: "soft", textContent: item.op === "listen" ? "The sound that was listened to" : "The sound that came back" }), await play(run, item.clip));
      const text = isLive(await find(run)) ? command(item) : "";
      if (text) body.append(make("p", { className: "soft", textContent: "Repeat it yourself. This spends credits. Set the key in your own terminal first" }), make("pre", { textContent: text }), button("Copy the command", async event => { await navigator.clipboard.writeText(text); event.target.textContent = "Copied"; }, { className: "plain" }));
    };
    return node;
  }

  // Draws all of it into `box`. `item` is a "check" event, or what a hypothesis row keeps from one.
  function draw(box, item, run) {
    const steps = item.evidence || [];
    const judge = item.judge;
    box.append(make("h4", { textContent: `Evidence: ${steps.length} ${steps.length === 1 ? "request" : "requests"}` }));
    if (!steps.length) box.append(make("p", { className: "soft", textContent: item.status === "skipped" ? "Nothing was sent, because this check was skipped." : "This run did not keep the requests. Run it again to record them." }));
    steps.forEach((entry, index) => box.append(step(run, entry, index)));
    if (judge) {
      box.append(make("h4", { textContent: "The verdict" }), make("dl", {}, [
        ["Question", judge.question], ["Verdict", judge.verdict], ["Why", judge.reason], ["Judged by", judge.judged_by], ...(judge.runs ? [["Fresh runs", judge.runs > 1 ? `Broke in ${judge.broke_in} of ${judge.runs}` : "1, not repeated yet"]] : []),
        ...(judge.rules ? [["Rules it had to meet", pretty(judge.rules)]] : []),
      ].filter(([, value]) => value).map(([label, value]) => [make("dt", { textContent: label }), make("dd", { textContent: value })])));
    }
    const checks = make("div");
    box.append(checks);
    if (item.status !== "waiting") verify(checks, item, run);
  }

  // Everything, with the sounds, as one file the owner can keep or send.
  async function bundle(item, run, title) {
    const sounds = {};
    for (const name of new Set((item.evidence || []).map(entry => entry.clip).concat((item.clips || []).map(clip => clip.clip)).filter(Boolean))) {
      const bytes = await Store.sound(run, name).catch(() => null);
      if (bytes) { let text = ""; for (let i = 0; i < bytes.length; i += 32768) text += String.fromCharCode(...bytes.subarray(i, i + 32768)); sounds[name] = btoa(text); }
    }
    return JSON.stringify({ offscript: "evidence", version: 1, run, hypothesis: { id: item.id, title: title || item.title, asks: item.asks, seed: item.seed }, result: { status: item.status, detail: item.detail, rows: item.rows || [] },
      judge: item.judge, your_verdict: (await find(run))?.reviews?.[item.id], requests: item.evidence || [], sounds }, null, 2);
  }
  async function save(item, run, title) {
    const name = String(item.id || title || "hypothesis").toLowerCase().replace(/[^a-z0-9]+/g, "-");
    saveFile(await bundle(item, run, title), `offscript-evidence-${name}.json`);
  }

  return { draw, save, bundle, calibrated, command };
})();
