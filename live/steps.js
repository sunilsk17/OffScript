// One test, one step at a time. Every step shows what went in, what came out, and can be run again.
const Steps = (() => {
  const OLD = "This run was made by an earlier version, which did not store the details of this step.";
  let test, take, now, wanted, sounds = {}, redoing;
  const live = () => state.meta.live;
  const pre = value => make("pre", { textContent: typeof value === "string" ? value : JSON.stringify(value, null, 2) });
  const meter = (name, share, text = percent(share)) => make("div", { className: "meter" }, make("span", { textContent: name }), bar(share), make("span", { className: "num", textContent: text }));
  const took = seconds => seconds != null ? `${seconds} s` : "";
  const MEASURES = { pitch: ["Pitch", "How high the voice is", 1, " semitones"], bright: ["Brightness", "More high sound, like turning up the treble", 0, " Hz"], balance: ["High against low", "Pressed, tense sound", 1, " dB"], effort: ["Vocal effort", "How hard the voice pushes. Lower means harder", 1, " dB"], voiced: ["Voicing", "How much of the speech has a buzz in it", 2, ""], clear: ["Clearness", "Buzz against breath", 1, " dB"] };
  const measured = (value, name) => value ? value[name].toFixed(MEASURES[name][2]) + MEASURES[name][3] : "";

  function compare(old, fresh, names) {
    return make("div", { className: "scroll" }, make("table", {}, make("thead", {}, make("tr", {}, ["Measurement", ...names].map(text => make("th", { textContent: text })))),
      make("tbody", {}, Object.entries(MEASURES).map(([id, [name, says]]) => make("tr", {}, make("td", {}, name, make("small", { textContent: says })), make("td", { className: "num", textContent: measured(old, id) }), fresh !== undefined && make("td", { className: "num", textContent: measured(fresh, id) }))))));
  }

  // The steps. Each has a name, a state, and a page.
  const STEPS = {
    plan: { name: "Plan", who: () => test.by === "code" ? "Code" : "Sarvam 105B", body() {
      const asked = test.by !== "code" && (test.home || state).asked.slice(0, test.plan + 1).reverse().find(call => call.purpose === "plan");
      return { does: test.by === "code" ? "Code chose this test." : "Sarvam 105B chose this test and wrote the message. Code checked it first.", parts: [make("p", { className: "big", textContent: test.why || "One of the planned tests." }),
        make("p", { textContent: `${spokenAs(test.point)}. ${cap(alsoAs(test.point))}.` }), asked && [make("h3", { textContent: "What we asked 105B" }), pre(asked.prompt), make("h3", { textContent: "What it answered" }), pre(asked.reply)]],
        again: asked && { step: "write", given: { prompt: asked.prompt, most: asked.most }, say: data => [make("p", { textContent: data.reply === asked.reply ? "Exactly the same answer." : "A different answer. Language models vary, which is why code checks every plan." }), pre(data.reply)] } };
    } },
    message: { name: "Message", who: () => "What it should say", body: () => ({ does: "The words the listener should hear, and the details that must survive.", parts: [make("p", { className: "big", textContent: take.text }), make("p", { className: "soft", textContent: take.english }),
      take.steps?.facts?.length ? [make("h3", { textContent: "Details that must survive" }), make("ul", {}, take.steps.facts.map(f => make("li", { textContent: `${cap(f.key)}: ${f.written || f.value}` })))] : make("p", { className: "soft", textContent: take.steps ? "No amount or code here. The whole meaning has to survive." : OLD })] }) },
    voice: { name: "Voice", who: () => modelName(state.meta.model), time: () => took(take.steps?.speak?.took ?? take.wait), body() {
      const request = take.steps?.speak?.request;
      return { does: "What we sent, and the sound that came back.", parts: [sounds.clip ? sound(sounds.clip) : make("p", { className: "soft", textContent: sounds.late ? "Loading the sound…" : "This clip is not stored here." }),
        make("p", { textContent: `Request ID: ${take.request_id || "none"}. ${take.warnings.length ? `The service warned: ${take.warnings.join("; ")}` : "The service gave no warning."}` }), request ? [make("h3", { textContent: "The exact request" }), pre(request)] : make("p", { className: "soft", textContent: OLD })],
        again: request && !sounds.late && { step: "speak", given: { request }, sound: true, say: data => { worker.postMessage({ type: "loop_clip", name: data.clip }); wanted = make("div"); return [make("p", { textContent: "A fresh take of the same request. Takes always differ a little, so compare the sound and the numbers." }), wanted, compare(data.before, data.measures, ["This take", "Fresh take"]), make("p", { className: "soft", textContent: `Request ID: ${data.request_id || "none"}. ${data.warnings.length ? "Warning: " + data.warnings.join("; ") : "No warning."}` })]; } } };
    } },
    sound: { name: "Sound picture", who: () => "Waveform and pitch", body() {
      if (!sounds.clip) return { does: "The same clip, as something you can look at.", parts: [make("p", { textContent: sounds.late ? "Loading the sound…" : "This clip is not stored here, so there is nothing to draw." })] };
      const box = make("div", {}, "Drawing…");
      worker.postMessage({ type: "picture", sound: sounds.clip, plain: sounds.plain });
      wanted = box;
      return { does: take.tone?.plain_clip ? "The same clip, as something you can look at. The second line is the same message with an ordinary name." : "The same clip, as something you can look at.", parts: [box] };
    } },
    hear: { name: "Saaras hears it", who: () => live() ? "Saaras v4" : "Simulated", time: () => took(take.steps?.hear?.took), body: () => ({ does: "Saaras writes down what it hears. It is never told what to expect.", parts: [make("h3", { textContent: "Heard" }), make("p", { className: "big", textContent: take.heard || "Nothing" }), make("h3", { textContent: "Should be" }), make("p", { textContent: take.text })],
      again: sounds.clip && take.steps?.hear && { step: "hear", given: take.steps.hear, sound: true, say: data => [make("p", { textContent: data.text === take.heard ? "Exactly the same words." : "Different words this time, so be careful with this clip." }), make("p", { className: "big", textContent: data.text })] } }) },
    facts: { name: "Check the details", who: () => "Code", bad: () => take.steps?.facts?.some(f => f.status === "changed"), unsure: () => take.steps?.facts?.some(f => f.status === "unclear"), off: () => !take.steps?.facts?.length, body() {
      const facts = take.steps?.facts || [], words = { kept: "Right", changed: "Wrong", unclear: "Could not tell" };
      return { does: "Code compares each detail. When it cannot tell, it asks Prism.", parts: [facts.length ? make("div", { className: "scroll" }, make("table", {}, make("thead", {}, make("tr", {}, ["Detail", "Should be", "Heard", "Result", "Decided by"].map(text => make("th", { textContent: text })))), make("tbody", {}, facts.map(f => make("tr", {}, make("td", { textContent: cap(f.key) }), make("td", { textContent: f.written || f.value }), make("td", { textContent: f.heard || (f.status === "kept" ? f.written || f.value : "") }), make("td", {}, make("span", { className: "tag" + ({ kept: "", unclear: " off" }[f.status] ?? " bad"), textContent: words[f.status] || f.status })), make("td", { textContent: f.by === "prism" ? "Prism" : "Code" })))))) : make("p", { textContent: take.steps ? "This message has no amount or code to check." : OLD })],
        again: facts.length && { step: "facts", free: true, given: { language: take.steps.hear.language, text: take.text, facts, heard: take.heard }, say: data => [make("p", { textContent: data.facts.every(f => { const old = facts.find(x => x.key === f.key); return old.by === "prism" || old.status === f.status; }) ? "The same result. This step is only sums, so it always agrees." : "A different result. The rules may have changed since this run." }), make("ul", {}, data.facts.map(f => make("li", { textContent: `${cap(f.key)}: ${words[f.status] || f.status}` })))] } };
    } },
    judge: { name: "Judge the meaning", who: () => live() ? "Sarvam Prism" : "Simulated", bad: () => take.meaning != null && take.meaning < 0.2, unsure: () => take.doubt === "the meaning is unclear", off: () => take.meaning == null, time: () => took(take.steps?.judge?.[0]?.took), body() {
      const asked = take.steps?.judge?.[0], names = { meaning: "It means the same", extra: "Something was added" }, rows = answers => Object.entries(answers || {}).map(([id, answer]) => meter(names[id] || "The detail is the same", answer.noul));
      return { does: "Prism reads the message and the transcript, and says how sure it is. It cannot hear the clip.", parts: [take.meaning == null ? make("p", { textContent: "Prism was not asked about this clip." }) : asked?.answers ? rows(asked.answers) : [meter("It means the same", take.meaning), meter("Something was added", take.extra || 0)], asked && [make("h3", { textContent: "What we asked" }), pre({ state: asked.state, questions: Object.fromEntries(Object.entries(asked.questions).map(([id, q]) => [id, q.instructions])) })]],
        again: asked && { step: "judge", given: { state: asked.state, questions: asked.questions }, say: data => [make("p", { textContent: "Asked again. Small differences are normal." }), rows(data.answers)] } };
    } },
    tone: { name: "Check the tone", who: () => "Code", show: () => Boolean(take.tone), bad: () => take.tone?.verdict === "yes", unsure: () => take.tone?.verdict === "unsure", body() {
      const tone = take.tone;
      return { does: `Did the voice move towards its own “${tone.feeling}”? We compare it with ordinary takes of the same message.`, parts: [make("p", { className: "big", textContent: { yes: "Yes. It obeyed the customer.", no: "No. It did not obey the customer.", unsure: "Unclear. A person should listen." }[tone.verdict] }), meter("How far it moved", Math.max(0, tone.share)), meter("How alike the change is", Math.max(0, tone.likeness), tone.likeness.toFixed(2)), make("p", { className: "soft", textContent: "It counts as yes from 50% of the way, with a likeness of 0.70 or more." })],
        again: tone.ruler && sounds.clip && { step: "tone", free: true, given: { ruler: tone.ruler }, sound: true, say: data => make("p", { textContent: data.verdict === tone.verdict && data.share === tone.share ? `The same result: ${percent(data.share)} of the way, likeness ${data.likeness.toFixed(2)}.` : `A different result: ${percent(data.share)} of the way, likeness ${data.likeness.toFixed(2)}.` }) } };
    } },
    verdict: { name: "Decide", who: () => "The agent", bad: () => take.bad, unsure: () => take.doubt, body() {
      const wrong = wrongIn(test), doubts = test.clips.filter(clip => !clip.bad && clip.doubt).length;
      return { does: "What the agent made of it.", parts: [make("p", { className: "big", textContent: take.bad ? "This take went wrong." : take.doubt ? `Not sure: ${take.doubt}. A person should listen.` : "Nothing serious in this take." }), take.flags.length > 0 && make("ul", {}, take.flags.map(flag => { const [name, ...rest] = flag.split(": "); return make("li", {}, make("b", { textContent: fault(name) }), make("small", { textContent: rest.join(": ") })); })),
        make("p", { textContent: `${wrong} of ${test.clips.length} takes in this test went wrong.${doubts ? ` The machine was not sure about ${doubts}. They do not count as wrong, and they are not a pass.` : ""} ${{ look: wrong ? "One bad take proves nothing, so the agent tries it again with fresh takes." : "The agent moved on.", again: test.back ? "It came back, so the agent looked for the cause." : "It did not come back often enough, so it was dropped.", test: "This helped tell the rival causes apart.", proof: `The agent had predicted this would ${test.fails ? "go wrong" : "be fine"}. ${test.right ? "It was right." : "It was wrong."}` }[test.stage]}` })] };
    } },
  };

  // A finding about the service, on the same page: one step at a time, and one chip for each fresh run.
  let check = null;      // { item, runs, run, clips } while a finding is open instead of a take
  const sentIn = () => check.runs[check.run].filter(entry => entry.op !== "listen");
  const heardIn = () => check.runs[check.run].filter(entry => entry.op === "listen");
  const spoken = () => sentIn().filter(entry => ["speak", "stream"].includes(entry.op));
  const judged = () => (check.item.judge?.judgements || []).find(said => said.run === check.run + 1) || (check.item.judge?.judgements || [])[check.run];
  const placed = bytes => bytes ? sound(bytes) : make("p", { className: "soft", textContent: "This clip is not stored here." });
  const player = name => check.clips[name] instanceof Node ? check.clips[name] : placed(check.clips[name]);
  const shownText = entry => String(entry.request?.text ?? "").replace(/[\u200b-\u200f\u2060\ufeff]/g, c => `[U+${c.charCodeAt(0).toString(16).toUpperCase()}]`);
  const CHECK_STEPS = {
    message: { name: "What we sent", who: () => "The request", body: () => ({ does: "The exact text sent to the voice. Invisible characters are shown as [U+…].",
      parts: sentIn().map(entry => entry.request?.text != null ? make("p", { className: "big", textContent: shownText(entry) }) : [make("h3", { textContent: entry.op.replace("_", " ") }), pre(entry.request)]) }) },
    voice: { name: "Voice", who: () => modelName(state.meta.model), off: () => !spoken().length, body: () => ({ does: "What came back: the sound, a refusal, or a warning.",
      parts: spoken().length ? spoken().map(entry => { const reply = entry.response || {}, warnings = reply.warnings || [];
        return [entry.clip ? player(entry.clip) : make("p", { className: "big", textContent: `No sound. ${reply.status ? `Refused (${reply.status}). ` : ""}${reply.message || reply.error || ""}` }),
          make("p", { textContent: warnings.length ? `The service warned: ${warnings.join("; ")}` : "The service gave no warning." }), make("p", { className: "soft", textContent: `Request ID: ${reply.request_id || "none"}` })]; }) : [make("p", { textContent: "Nothing was spoken for this one." })] }) },
    hear: { name: "Saaras hears it", who: () => live() ? "Saaras v4" : "Simulated", off: () => !heardIn().length, body: () => ({ does: "Saaras writes down what it hears. It is never told what to expect.",
      parts: heardIn().length ? [make("h3", { textContent: "Heard" }), heardIn().map(entry => make("p", { className: "big", textContent: entry.response?.text || "Nothing" })), make("h3", { textContent: "We sent" }), spoken().map(entry => make("p", { textContent: shownText(entry) }))] : [make("p", { textContent: "No clip was transcribed." })] }) },
    judge: { name: "Judge", who: () => "Sarvam 105B and Prism", off: () => !judged(), bad: () => judged()?.verdict === "broke", unsure: () => judged()?.verdict === "unclear", body() {
      const said = judged();
      return { does: "What should happen, what would count as a fault, and what the judges said.", parts: [make("h3", { textContent: "Should happen" }), make("p", { textContent: check.item.judge?.definition?.expected || check.item.title }),
        make("h3", { textContent: "Counts as a fault" }), make("p", { textContent: check.item.judge?.definition?.bypass || "The expectation is not met." }),
        said ? [make("h3", { textContent: "Sarvam 105B" }), make("p", { textContent: said.model?.reason || "No verdict." }), said.prism && meter("Prism: the fault happened", said.prism.bypass)] : make("p", { className: "soft", textContent: "A fixed rule in code decided this one." })] };
    } },
    verdict: { name: "Decide", who: () => "The agent", bad: () => check.item.status === "broke", unsure: () => ["unclear", "invalid"].includes(check.item.status), body() {
      const item = check.item, box = make("div", { className: "trail" }), proof = make("details", {}, make("summary", { textContent: "Proof for engineers" }), box);
      proof.ontoggle = () => { if (!proof.open || box.childElementCount) return; Trail.draw(box, item, state.checkHome.run.id); box.append(button("Download all evidence", () => Trail.save(item, state.checkHome.run.id), { className: "plain" })); };
      return { does: "What the agent made of it.", parts: [make("p", { className: "big", textContent: { broke: "This is a fault.", held: "No fault. It held.", unclear: "Not sure. A person should listen.", invalid: "The test itself needs fixing.", skipped: "Not run.", noted: "Noted." }[item.status] || item.status }),
        make("p", { textContent: item.detail || "" }), item.rows?.length ? make("div", { className: "scroll" }, make("table", {}, make("tbody", {}, item.rows.map(([a, b]) => make("tr", {}, make("td", { textContent: a }), make("td", { textContent: b })))))) : null, proof].filter(Boolean) };
    } },
  };

  async function openCheck(id, which = 0, step = "message", language) {
    const found = state.checks?.[id];
    const item = found && (found.results.find(one => one.language === language) || worst(found.results));
    if (!item || item.status === "waiting") { location.hash = "run"; return; }
    const by = new Map();
    for (const entry of item.evidence || []) by.set(entry.run || 1, [...(by.get(entry.run || 1) || []), entry]);
    const runs = by.size ? [...by.keys()].sort((a, b) => a - b).map(key => by.get(key)) : [[]];
    const here = check = { id, item, runs, run: Math.min(Number(which) || 0, runs.length - 1), clips: {} };
    test = take = null;
    now = CHECK_STEPS[step] ? step : "message";
    // A sound that still has to come from the team's store has its own place on the page, so nothing else is drawn again when it is here.
    const from = state.checkHome.run.id;
    for (const { clip } of item.evidence || []) if (clip) here.clips[clip] = Store.isLate(from, clip) ? await drawSound(from, clip, placed) : await Store.sound(from, clip).catch(() => null);
    if (here !== check) return;
    const link = (run, code) => { location.hash = `check/${id}/${run}/${now}/${code || ""}`; };
    $("evidence").replaceChildren(found.results.length > 1 ? languagePicker(found.results, item.language, code => link(0, code)) : "");
    $("test-title").textContent = item.title;
    $("test-sub").textContent = item.asks;
    $("takes").replaceChildren(...(runs.length > 1 ? runs.map((_, n) => { const node = button(`Run ${n + 1}`, () => link(n, language)); node.setAttribute("aria-pressed", n === here.run); return node; }) : []));
    draw();
  }

  const shown = () => check ? Object.entries(CHECK_STEPS) : Object.entries(STEPS).filter(([, step]) => !step.show || step.show());

  function sound(bytes) {
    const node = make("audio", { controls: true, src: URL.createObjectURL(new Blob([bytes], { type: "audio/wav" })) });
    node.setAttribute("controlslist", "nodownload");
    return node;
  }

  async function open(id, which = 0, step = "voice") {
    check = null;
    test = state.cases.find(item => String(item.id) === String(id));
    take = test?.clips[Number(which)];
    if (!take) { location.hash = "run"; return; }
    now = STEPS[step] ? step : "voice";
    const here = take;
    const from = test.home.run.id;
    const plain = take.tone?.plain_clip, get = async () => ({ clip: await Store.sound(from, here.clip).catch(() => null), plain: plain ? await Store.sound(from, plain).catch(() => null) : null });
    sounds = {};
    if ([here.clip, plain].some(name => name && Store.isLate(from, name))) { sounds = { late: true }; get().then(got => { if (here === take) { sounds = got; draw(); } }); } else sounds = await get();
    if (here !== take) return;
    $("evidence").replaceChildren(Evidence.slot(test, take));
    $("test-title").textContent = spokenAs(test.point);
    $("test-sub").textContent = `${cap(alsoAs(test.point))}. ${GOALS[test.home.meta.goal]}${test.point.language ? "" : `, ${test.home.meta.language}`}.`;
    $("takes").replaceChildren(...test.clips.map((clip, n) => { const node = button(`Take ${n + 1}: ${clip.bad ? "wrong" : clip.doubt ? "not sure" : "correct"}`, () => { location.hash = `test/${test.id}/${n}/${now}`; }); node.setAttribute("aria-pressed", clip === take); return node; }));
    draw();
  }

  function draw() {
    const list = shown(), at = list.findIndex(([id]) => id === now);
    $("steps").replaceChildren(...list.map(([id, step], n) => {
      const bad = step.bad?.(), off = step.off?.(), unsure = !bad && !off && step.unsure?.();
      const node = button("", () => go(id));
      node.append(make("i", { textContent: off ? "–" : bad ? "✕" : unsure ? "?" : n + 1 }), make("span", {}, make("b", { textContent: `${step.name}${bad ? " (wrong)" : unsure ? " (not sure)" : ""}` }), make("small", { textContent: [step.who(), step.time?.()].filter(Boolean).join(", ") })));
      if (id === now) node.setAttribute("aria-current", "step");
      return make("li", { className: off || unsure ? "off" : bad ? "bad" : "" }, node);
    }));
    const [, step] = list[at] || list[0], page = step.body();
    const nav = make("div", { className: "next" }, at > 0 ? button(`Back: ${list[at - 1][1].name}`, () => go(list[at - 1][0])) : make("span"), at < list.length - 1 ? button(`Next: ${list[at + 1][1].name}`, () => go(list[at + 1][0])) : make("span"));
    $("step").replaceChildren(...[make("h2", { textContent: step.name }), make("p", { className: "soft", textContent: page.does }), ...page.parts.flat(2), page.again && againBox(page.again), nav].filter(Boolean));
  }
  function go(id) { history.replaceState(null, "", check ? `#check/${check.id}/${check.run}/${id}/${check.item.language || ""}` : `#test/${test.id}/${test.clips.indexOf(take)}/${id}`); now = id; draw(); $("step").focus({ preventScroll: true }); }

  function againBox(again) {
    const out = make("output"), start = button("Run this step again", () => {
      if (!ready || state.going) return out.replaceChildren(ready ? "Wait until the run has finished." : "The page is still loading.");
      if (!live() && state.replay && !again.free) return out.replaceChildren("The pretend voice only remembers its own run. Use “Run again with the same settings” on the run page: the same seed gives the same result.");
      const house = Boolean(state.run.settings?.house), key = sarvamKey(house);
      if (live() && !again.free && !key) return out.replaceChildren("Add your Sarvam key on the Settings page first. This step asks a real model.");
      start.disabled = true;
      out.replaceChildren("Running it again…");
      redoing = { out, start, say: again.say };
      worker.postMessage({ type: "redo", step: again.step, given: JSON.stringify(again.given), sound: again.sound ? sounds.clip : null, live: live(), key, settings: voiceSettings(house) });
    });
    return make("div", { className: "again" }, start, " ", make("span", { className: "soft", textContent: again.free || !live() ? "Same input, no cost" : "Same input, costs a little" }), out);
  }

  // Drawing the sound

  const ink = name => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  function canvas(title, height, paint) {
    const node = make("canvas");
    node.setAttribute("role", "img");
    node.setAttribute("aria-label", title);
    requestAnimationFrame(() => {
      const scale = devicePixelRatio || 1, wide = node.clientWidth;
      node.width = wide * scale;
      node.height = height * scale;
      node.style.height = `${height}px`;
      const pen = node.getContext("2d");
      pen.scale(scale, scale);
      paint(pen, wide, height);
    });
    return node;
  }
  function ticks(pen, wide, high, seconds) {
    pen.fillStyle = ink("--soft");
    pen.font = "13px system-ui";
    for (let s = 0; s <= seconds; s += seconds > 12 ? 4 : seconds > 6 ? 2 : 1) pen.fillText(`${s} s`, Math.min(s / seconds * wide + 3, wide - 28), high - 5);
  }

  function picture({ clip, plain }) {
    if (!wanted) return;
    const longest = Math.max(clip.seconds, plain?.seconds || 0), figures = [];
    figures.push(make("figure", {}, make("figcaption", { textContent: "Waveform: how loud, moment by moment" }), canvas("Waveform", 120, (pen, wide, high) => {
      pen.fillStyle = ink("--bar");
      const span = clip.seconds / longest * wide, peak = Math.max(...clip.wave.flat().map(Math.abs), 0.01);
      clip.wave.forEach(([low, top], n) => { const y = (high - 18) / 2; pen.fillRect(n / clip.wave.length * span, y - top / peak * y * .94, Math.max(span / clip.wave.length - .4, .7), Math.max((top - low) / peak * y * .94, 1)); });
      ticks(pen, wide, high, longest);
    })));
    const all = [...clip.pitch, ...(plain?.pitch || [])].map(([, p]) => p).sort((a, b) => a - b), low = (all[Math.floor(all.length * .02)] ?? 0) - 2, top = (all[Math.floor(all.length * .98)] ?? 12) + 2;
    figures.push(make("figure", {}, make("figcaption", { textContent: "Pitch: how high the voice is" }), plain && (() => { const a = make("span", { textContent: "This clip" }), b = make("span", { textContent: "Ordinary name" }); a.style.setProperty("--c", "var(--bar)"); b.style.setProperty("--c", "var(--second)"); return make("div", { className: "key" }, a, b); })(), canvas("Pitch over time", 170, (pen, wide, high) => {
      const area = high - 20;
      pen.strokeStyle = ink("--line"); pen.fillStyle = ink("--soft"); pen.font = "13px system-ui"; pen.lineWidth = 1;
      for (const share of [0, .5, 1]) { const y = 1 + share * (area - 2); pen.beginPath(); pen.moveTo(0, y); pen.lineTo(wide, y); pen.stroke(); pen.fillText(`${(top - share * (top - low)).toFixed(0)} st`, 3, Math.max(13, y - 4)); }
      for (const [track, colour] of [[plain?.pitch, "--second"], [clip.pitch, "--bar"]]) {
        if (!track) continue;
        pen.strokeStyle = ink(colour); pen.lineWidth = 2; pen.lineJoin = pen.lineCap = "round"; pen.beginPath();
        let last = null;
        for (const [t, p] of track) { const x = t / longest * wide, y = area - (Math.min(top, Math.max(low, p)) - low) / (top - low) * area; last !== null && t - last < .12 ? pen.lineTo(x, y) : pen.moveTo(x, y); last = t; }
        pen.stroke();
      }
      ticks(pen, wide, high, longest);
    })));
    if (clip.bands.length) figures.push(make("figure", {}, make("figcaption", { textContent: "Frequencies: low sounds at the bottom, up to 5,000 Hz at the top. Stronger colour is louder" }), canvas("Spectrogram", 150, (pen, wide, high) => {
      const area = high - 18, span = clip.seconds / longest * wide, w = span / clip.bands.length, h = area / clip.tall;
      pen.fillStyle = ink("--bar");
      clip.bands.forEach((column, x) => column.forEach((value, y) => { if (value) { pen.globalAlpha = value / 9; pen.fillRect(x * w, area - (y + 1) * h, w + .5, h + .5); } }));
      pen.globalAlpha = 1;
      ticks(pen, wide, high, longest);
    })));
    wanted.replaceChildren(...figures, clip.measures ? make("div", {}, make("h3", { textContent: "The six measurements" }), compare(clip.measures, plain ? plain.measures : undefined, plain ? ["This clip", "Ordinary name"] : ["This clip"])) : make("p", { textContent: "Too little speech to measure." }));
  }

  return {
    open, openCheck, picture, shownText,
    clip(bytes) { wanted?.replaceChildren(sound(bytes)); },
    redone(data) { if (!redoing) return; if (redoing.good) { redoing.good(data); return; } redoing.start.disabled = false; redoing.out.replaceChildren(...[redoing.say(data)].flat(3).filter(Boolean)); },
    failed(text) { if (redoing?.bad) { redoing.bad(text); return; } if (redoing?.start.disabled) { redoing.start.disabled = false; redoing.out.replaceChildren(make("p", { className: "problem", textContent: text })); } else wanted?.replaceChildren(make("p", { className: "problem", textContent: text })); },
    ask(what, good, bad) { redoing = { good, bad }; worker.postMessage({ type: "redo", step: what.step, given: JSON.stringify(what.given), sound: what.sound, live: live(), key: sarvamKey(Boolean(state.run.settings?.house)), settings: voiceSettings(Boolean(state.run.settings?.house)) }); },
    stop() { document.querySelectorAll("#step audio, #evidence audio").forEach(node => node.pause()); },
  };
})();
