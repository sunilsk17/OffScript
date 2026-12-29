// What one check sent, what came back, the sound, what Saaras heard, and how it was judged. Stored with the run, in this browser only.

const Trail = (() => {
  const NAMES = { speak: "Speech request", stream: "Streaming speech request", listen: "Saaras transcription", dict_create: "Create dictionary", dict_update: "Update dictionary", dict_get: "Read dictionary", dict_list: "List dictionaries", dict_delete: "Delete dictionary", call: "Request", judge: "Judge request", translate: "Translation" };
  const pretty = value => JSON.stringify(value, null, 2);
  const outcome = step => step.response?.error ? (step.response.status >= 400 && step.response.status < 500 ? `refused (${step.response.status})` : `no answer${step.response.status ? ` (${step.response.status})` : ""}, ${step.response.error}`) : step.response?.status != null ? String(step.response.status) : "answered";

  async function play(run, name) {
    return drawSound(run, name, bytes => bytes ? make("audio", { controls: true, src: URL.createObjectURL(new Blob([bytes], { type: "audio/wav" })) }) : make("p", { className: "soft", textContent: name ? "The sound is not stored." : "No sound in this request." }));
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

  // When the request was wrong and not the service: say what is wrong, change the request, and run the check again.
  const fixing = new Map(), vetting = new Map();
  const answer = (waiting, data) => { waiting.get(data.id)?.(data); waiting.delete(data.id); };
  const fixed = data => answer(fixing, data), vetted = data => answer(vetting, data);
  const said = value => value === null ? "left out" : typeof value === "object" ? JSON.stringify(value) : String(value);
  const ROUTES = { speak: "speech", stream: "streaming" };

  // What a fix changes, one line per field, against what was sent.
  function changes(fix, spec, steps) {
    const out = Object.entries(fix.patch || {}).flatMap(([route, part]) => Object.entries(part).map(([name, value]) => [`${name}, ${ROUTES[route] || route} requests`, said(steps.find(step => step.op === route)?.request?.[name] ?? "not sent"), said(value)]));
    if (fix.spec && spec) {
      const old = spec.steps || [], now = Array.isArray(fix.spec.steps) ? fix.spec.steps : [];
      for (let i = 0; i < Math.max(old.length, now.length); i++) if (JSON.stringify(old[i]) !== JSON.stringify(now[i])) out.push([`Step ${i + 1}`, old[i] ? JSON.stringify(old[i]) : "none", now[i] ? JSON.stringify(now[i]) : "removed"]);
      if (JSON.stringify(spec.must) !== JSON.stringify(fix.spec.must)) out.push(["What must hold", JSON.stringify(spec.must), JSON.stringify(fix.spec.must)]);
    }
    return out;
  }

  async function repair(box, item, id) {
    const run = await find(id);
    if (!run) return;
    const was = run.events.filter(event => event.kind === "checks").flatMap(event => event.checks).findLast(check => check.id === item.id)?.spec, spec = was && (Hypotheses.specOf(item.title) || was);
    const key = spec ? `idea:${item.title}` : item.id, saved = Hypotheses.fixes()[key], everywhere = Hypotheses.fixes()["*"], steps = item.evidence || [], fault = item.fault, f = setup();
    const live = isLive(run), hasKey = Boolean(ideaKey() || f.ideas.value.trim()), language = item.language || run.settings?.language || "";
    const out = make("p", { role: "status", hidden: true }), says = (text, mood = "soft") => { out.className = mood; out.textContent = text; out.hidden = !text; };
    const wish = make("textarea", { rows: 2, maxLength: 600, placeholder: "Optional. For example: ask the streaming route for mp3", ariaLabel: "Tell the AI what is wrong or what to change" });
    const table = make("div"), by = { name: "you", why: "" }, every = make("input", { type: "checkbox" });
    const patchBox = make("textarea", { className: "code", rows: 5, spellcheck: false, ariaLabel: "Changes to the request" }), specBox = spec && make("textarea", { className: "code", rows: 12, spellcheck: false, ariaLabel: "The check, as data" });
    const empty = { speak: {}, stream: {} };
    const read = () => {
      let patch, changed;
      try { patch = JSON.parse(patchBox.value || "{}"); changed = specBox ? JSON.parse(specBox.value) : null; } catch (error) { throw new Error(`That is not valid JSON: ${error.message}`); }
      patch = patch && typeof patch === "object" && !Array.isArray(patch) ? Object.fromEntries(Object.entries(patch).filter(([, part]) => !part || typeof part !== "object" || Object.keys(part).length)) : patch;
      if (changed) changed = { ...changed, title: spec.title };      // results are kept under the title
      return { patch, spec: changed && JSON.stringify(changed) !== JSON.stringify(spec) ? changed : null };
    };
    const compare = () => {
      let rows = [];
      try { rows = changes(read(), spec, steps); } catch { /* still being typed */ }
      table.replaceChildren(rows.length ? make("table", { className: "diff" }, make("thead", {}, make("tr", {}, ["Change", "Before", "After"].map(textContent => make("th", { textContent })))), make("tbody", {}, rows.map(row => make("tr", {}, row.map(textContent => make("td", { textContent })))))) : "");
      again.disabled = only.disabled = !rows.length;
    };
    const fill = fix => { patchBox.value = pretty({ ...empty, ...fix?.patch }); if (specBox) specBox.value = pretty(fix?.spec || spec); by.name = fix?.by || "you"; by.why = fix?.why || ""; compare(); };
    const propose = data => {
      ask.disabled = false;
      if (data.text) return says(data.text, "problem");
      fill(data);
      says(data.problem || `${data.why || "Fix ready."} Suggested by ${data.by}. Check the change below, then run it.`, data.problem ? "problem" : "note");
    };
    const ask = button("Fix with AI", () => {
      if (!ready || state?.going) return says(ready ? "A run is going on. Wait for it to finish, or stop it." : "The engine is still loading.", "problem");
      ask.disabled = true;
      says(hasKey ? "DeepSeek is reading the request and the answer…" : "Looking for a rule that fixes this…");
      fixing.set(item.id, propose);
      worker.postMessage({ type: "fix", id: item.id, wish: wish.value, live, second: live ? Boolean(f.key2.value.trim()) : true, key: ideaKey(), ideas: f.ideas.value.trim(), settings: f.voice.value,
        item: JSON.stringify({ id: item.id, title: item.title, asks: item.asks, status: item.status, detail: item.detail, fault, evidence: steps, spec, patch: saved?.patch }) });
    }, { className: "main" });
    const store = then => () => {
      if (!ready || state?.going) return says(ready ? "A run is going on. Wait for it to finish, or stop it." : "The engine is still loading.", "problem");
      let fix;
      try { fix = read(); } catch (error) { return says(error.message, "problem"); }
      vetting.set(item.id, data => {
        if (data.problem) return says(data.problem, "problem");
        Hypotheses.saveFix(key, { ...fix, by: by.name, why: by.why, language, every: every.checked }, spec);
        if (!then) { says("Saved. Every later run of this check uses it.", "note"); return undo.hidden = false; }
        const no = Hypotheses.verify(item.id, fix.spec || spec, run, 1, item.language);
        if (no) says(no, "problem");
      });
      worker.postMessage({ type: "vet", id: item.id, patch: JSON.stringify(fix.patch), spec: fix.spec ? JSON.stringify(fix.spec) : "", live, second: live ? Boolean(f.key2.value.trim()) : true, settings: f.voice.value });
    };
    const again = button(live ? "Save the fix and run again (spends credits)" : "Save the fix and run again", store(true), { className: "main" }), only = button("Save only", store(false), { className: "second" });
    const undo = button("Undo this check's fix", () => { Hypotheses.dropFix(key); undo.hidden = true; fill(null); says("Undone. Later runs send the original request.", "note"); }, { className: "text", hidden: !saved });
    const wide = button("Undo the fix used in every check", () => { Hypotheses.dropFix("*"); wide.hidden = true; says("Undone for every check.", "note"); }, { className: "text", hidden: !everywhere });
    patchBox.oninput = () => { by.name = "you"; by.why = ""; compare(); };
    if (specBox) specBox.oninput = patchBox.oninput;
    const broken = item.status === "invalid";
    box.append(make("details", { className: `repair${broken ? " wrong" : ""}`, open: broken }, make("summary", { textContent: broken ? "This test needs fixing" : "Was the request wrong? Fix this test" }),
      make("p", { textContent: fault?.why || (broken ? item.detail : "Use this when the check failed because of how the request was built, such as its audio format, speaker or a setting. It cannot change what the check has to show.") }),
      fault?.message && make("p", { className: "soft" }, `Sarvam answered ${fault.status}: “${fault.message}”`),
      make("label", { className: "block" }, "Tell the AI what to change", wish), make("div", { className: "line" }, ask, make("span", { className: "soft", textContent: hasKey ? "Sends this check, its requests and Sarvam's answers to DeepSeek, without keys, ids, sound or the model's name. Costs a few paise." : "No key is set, so built-in rules look for the fix. They cannot read the box above. Add a key in Settings to use DeepSeek." })),
      out, table,
      make("details", {}, make("summary", { textContent: "Edit it by hand" }), make("label", { className: "block" }, "Request fields to change, by route. Use null to leave one out", patchBox), specBox && make("label", { className: "block" }, "The check itself", specBox)),
      make("label", { className: "tick" }, every, "Use the changed request fields in every service check"),
      make("div", { className: "line" }, again, only, undo, wide)));
    fill(fault?.fix ? { ...fault.fix, by: "built-in rules" } : saved && { ...saved, spec: null });
    if (fault?.fix) says(`${fault.fix.why} Suggested by a built-in rule. Run it, or ask the AI.`, "note");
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
      worker.postMessage({ type: "calibrate", id: item.id, spec: spec ? JSON.stringify(spec) : "", language: item.language || run.settings?.language || "hi-IN" });
    });
    const repeat = button(live ? "Run it 3 more times on the real voice (spends credits)" : "Run it 3 more times (simulation, free)", () => says(Hypotheses.verify(item.id, spec, run, 3, item.language)));
    const filed = reviewKey(run, item), mine = run.reviews?.[filed], note = make("input", { type: "text", placeholder: "Why? Optional", value: mine?.note || "", ariaLabel: "Your note" }), choices = make("div", { className: "seg", role: "group", ariaLabel: "Your verdict" });
    const mark = async verdict => {
      item.review = (run.reviews ||= {})[filed] = { verdict, note: note.value.trim(), at: Date.now() };
      paint();
      try { if (state?.run === run && state.going) await keep(true); else await Store.putRun(run); } catch (error) { says(`Your verdict could not be stored: ${error.message}`, "problem"); }
    };
    const paint = () => choices.replaceChildren(...["agree", "disagree", "not sure"].map(verdict => make("button", { type: "button", textContent: verdict[0].toUpperCase() + verdict.slice(1), ariaPressed: String(run.reviews?.[filed]?.verdict === verdict), onclick: () => mark(verdict) })));
    note.onchange = () => { const now = run.reviews?.[filed]; if (now) mark(now.verdict); };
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

  // What each judge said in one run of a check, and what the rule in code measured beside them.
  function opinions(said) {
    const model = said.model || {}, prism = said.prism;
    return make("dl", { className: "measured" }, [
      ["Run", String(said.run)],
      ["Sarvam 105B", model.verdict ? `${model.verdict}: ${model.reason || ""}${model.quote ? ` (\u201c${model.quote}\u201d)` : ""}` : "no verdict"],
      ["Prism", prism ? `bypass ${prism.bypass.toFixed(2)}, words match ${prism.match.toFixed(2)}` : "not asked"],
      ["Together", said.verdict === "broke" ? "bypass" : said.verdict === "held" ? "expected" : "needs your review"],
      ["Rule in code", said.code],
    ].map(([a, b]) => [make("dt", { textContent: a }), make("dd", { textContent: b })]).flat());
  }

  // Draws all of it into `box`. `item` is a "check" event, or what a hypothesis row keeps from one.
  function draw(box, item, run) {
    const steps = item.evidence || [];
    const judge = item.judge;
    const mend = make("div");
    box.append(mend);
    if (!["waiting", "skipped"].includes(item.status)) repair(mend, item, run);
    box.append(make("h4", { textContent: `Evidence: ${steps.length} ${steps.length === 1 ? "request" : "requests"}` }));
    if (!steps.length) box.append(make("p", { className: "soft", textContent: item.status === "skipped" ? "Nothing was sent, because this check was skipped." : "This run did not keep the requests. Run it again to record them." }));
    steps.forEach((entry, index) => box.append(step(run, entry, index)));
    if (judge) {
      box.append(make("h4", { textContent: "The verdict" }), make("dl", {}, [
        ["Question", judge.question], ["Verdict", judge.verdict], ["Why", judge.reason], ["Judged by", judge.judged_by], ...(judge.runs ? [["Fresh runs", judge.runs > 1 ? `Broke in ${judge.broke_in} of ${judge.runs}` : "1, not repeated yet"]] : []),
        ...(judge.fix ? [["Request changed by a fix", pretty(judge.fix)]] : []),
        ...(judge.rules ? [["Rules it had to meet", pretty(judge.rules)]] : []),
        ["Expected", judge.definition?.expected], ["Counts as a bypass", judge.definition?.bypass],
      ].filter(([, value]) => value).map(([label, value]) => [make("dt", { textContent: label }), make("dd", { textContent: value })])));
      (judge.judgements || []).forEach(said => box.append(opinions(said), make("details", {}, make("summary", { textContent: `What the judges were asked and answered, run ${said.run}` }),
        make("pre", { textContent: said.prompt }), make("pre", { textContent: said.reply || "" }), make("pre", { textContent: pretty({ asked: said.prism_asked, answered: said.prism }) }))));
    }
    const checks = make("div");
    box.append(checks);
    if (item.status !== "waiting") verify(checks, item, run);
  }

  // Everything, with the sounds, as one file the owner can keep or send.
  async function bundle(item, run, title) {
    const sounds = {}, missing = [];
    for (const name of new Set((item.evidence || []).map(entry => entry.clip).concat((item.clips || []).map(clip => clip.clip)).filter(Boolean))) {
      const bytes = await Store.sound(run, name).catch(() => null);
      if (bytes) { let text = ""; for (let i = 0; i < bytes.length; i += 32768) text += String.fromCharCode(...bytes.subarray(i, i + 32768)); sounds[name] = btoa(text); } else missing.push(name);
    }
    return JSON.stringify({ offscript: "evidence", version: 1, run, hypothesis: { id: item.id, title: title || item.title, asks: item.asks, seed: item.seed }, result: { status: item.status, detail: item.detail, rows: item.rows || [] },
      judge: item.judge, your_verdict: await find(run).then(kept => kept?.reviews?.[reviewKey(kept, item)]), language: item.language, requests: item.evidence || [], sounds, ...(missing.length && { sounds_not_loaded: missing }) }, null, 2);
  }
  async function save(item, run, title) {
    const name = String(item.id || title || "hypothesis").toLowerCase().replace(/[^a-z0-9]+/g, "-");
    saveFile(await bundle(item, run, title), `offscript-evidence-${name}.json`);
  }

  return { opinions, draw, save, bundle, calibrated, fixed, vetted, command };
})();
