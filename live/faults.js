// How one fault is shown, on every page that lists faults: its name, how sure we are, how often it came, an example, and what the team decided.
const Faults = (() => {
  // How sure we are. [words, colour, what it means]
  const STATES = {
    real: ["Checked by us", " bad", "One of us looked at the evidence and agrees that it is real."],
    proven: ["Proven", " bad", "We wrote down which new messages would fail before recording them, and that came true."],
    strong: ["Strong lead", " bad", "It came back again and again, or in more than one run. Its cause has not been proven."],
    lead: ["Lead", " off", "It came back, but not often enough to be sure."],
    once: ["Seen once", " none", "It happened once. That can be chance."],
    mistake: ["Not the voice", " none", "Our own test or the speech recogniser was wrong, not the service."],
  };
  const nameOf = (one, kind) => { const [area, id] = [kind.slice(0, kind.indexOf(":")), kind.slice(kind.indexOf(":") + 1)]; return about[{ text: "threats", push: "kinds" }[area]]?.[id]?.title || one.names?.[kind] || id; };
  const where = one => one.where.map(kind => nameOf(one, kind));
  const NAMED = { "push:combining": "Garbled speech when marks are stacked on letters" };
  const title = one => one.note.title || NAMED[one.key] || (one.kind === "voice" ? fault(one.check) : one.rule ? `Did not hold: ${one.title}` : one.title);
  const tag = (one, more = "") => make("span", { className: `tag${STATES[one.state][1]}${more}`, textContent: STATES[one.state][0], title: STATES[one.state][2] });
  const range = (bad, of) => { const found = Digest.range(bad, of); return found ? `${percent(found[0])} to ${percent(found[1])}` : ""; };
  const often = one => one.kind === "service" ? `${one.bad < one.of ? `${one.bad} of ` : ""}${many(one.of, "check")} did not hold${one.of === 1 && one.got.again ? ", and again when repeated" : ""}` : `${one.bad} of ${one.of} ${one.unit}`;
  const likely = one => one.kind === "service" || !one.of ? "" : `The true rate is probably ${range(one.bad, one.of)}`;
  const advice = one => one.fix || (one.kind === "service" ? "" : Insight.advice(one.check));      // a check of the service has no advice of its own, and an empty phrase helps nobody
  const day = time => new Date(time).toLocaleDateString([], { day: "numeric", month: "short" });
  const dates = one => day(one.first) === day(one.last) ? day(one.last) : `${day(one.first)} to ${day(one.last)}`;
  const person = one => one.note.state ? `${one.note.by || "The team"}, ${day(one.note.at)}${one.note.why ? `: ${one.note.why}` : ""}` : one.got.heard ? "People listened and agreed. The team has not reviewed it" : "Not checked by a person yet";

  // What a customer can do until it is fixed. These are ideas: nobody has shown that they work, so the page says so.
  const UNTIL = [[/^fact:time of day/, "Write the part of the day in words, such as “8:30 in the evening”"], [/^fact:(lower|upper) end/, "Write the range in words, such as “ten to fifteen”"], [/^fact:date/, "Write the month as a word, such as “12 August 2026”"],
    [/^fact:(amount|number)/, "Write the number in words"], [/^(audio out of proportion|too long|added words|loop)/, "Remove marks and symbols that are not part of the language before sending the text"], [/changed the tone|switched off/, "Remove < > [ ] from customer text before sending it"]];
  const until = one => one.kind === "voice" && one.state !== "mistake" ? UNTIL.find(([shape]) => shape.test(one.check || ""))?.[1] || "" : "";
  // A run may have tried the amount in words already
  const tested = one => /^fact:(amount|number)/.test(one.check || "") ? (one.facts || []).find(([label]) => label === "With words")?.[1] || "" : "";
  // How someone who has only this page can hear the fault too
  function steps(one) {
    const bad = one.sample?.bad;
    if (!bad?.request) return [];
    return ["Send the request below to https://api.sarvam.ai/text-to-speech with your own key in the header api-subscription-key.", "The answer holds the sound as base64 text, in “audios”. Turn it into a WAV file and listen.",
      `Compare it with the text. ${bad.heard ? `We heard: ${bad.heard.replace(/[.।|\s]+$/, "")}` : "We heard no words"}.${bad.flags.length ? ` What was wrong: ${bad.flags.join("; ")}.` : ""}`, `Do it at least ${one.of && one.bad === one.of ? 4 : 10} times, because takes differ. We heard it in ${often(one)}.`];
  }

  // The facts about a fault, as [label, value]. Both pages and the text copy use these, so a new one is added here only.
  function facts(one) {
    const rate = one.rate, cause = one.kind === "voice" && one.says;
    return [
      ["When", one.kind === "voice" ? where(one).join(", ") : ""],
      ["What happened", one.kind === "service" ? one.says : ""],
      ["How often", `${often(one)}. ${likely(one)}`.replace(/\. $/, "")],
      ["Other takes", one.kind === "voice" && rate.proof[1] && rate.first[1] ? `${rate.first[0]} of ${rate.first[1]} first tries${rate.again[1] ? `, ${rate.again[0]} of ${rate.again[1]} follow-ups` : ""}` : ""],
      ["Compared with", one.elsewhere ? `None of ${one.elsewhere} first tries with other names or texts` : ""],
      ["Cause", cause ? (one.state === "proven" || one.level === "proven" ? `${one.says}. This predicted ${one.proof.reduce((sum, row) => sum + row.right, 0)} of ${one.proof.reduce((sum, row) => sum + row.of, 0)} new messages` : `We think: ${one.says.toLowerCase()}. Not proven`) : ""],
      ...(one.state === "mistake" ? [] : (one.facts || []).filter(([label, value]) => !/number cleaning/i.test(label) || !/^0 of/.test(value))),      // on some models this setting does nothing, so it is no fix that failed
      ["Languages", one.languages.join(", ")],
      ["Styles", one.styles.map(styleName).join(", ")],
      ["Did the service warn?", one.warned[1] ? (one.warned[0] ? `Yes, on ${one.warned[0]} of ${one.warned[1]}` : "No") : ""],
      ["Shortest text that fails", one.shortest ? `${one.shortest.text} (${one.shortest.failed} of ${one.shortest.takes} takes)` : ""],
      ["Cross-examined", one.exam],
      ["Same fault in", one.tests.length > 1 ? one.tests.join("; ") : ""],
      ["Be careful", one.ears && one.state !== "mistake" ? "Only speech recognition says so. Someone who speaks the language should listen first" : ""],
      ["Checked by a person", person(one)],
      ["Suggestion", one.state === "mistake" ? "" : advice(one)],
      ["Until it is fixed", until(one) && `${until(one)}. ${tested(one) ? `We tried it: ${tested(one)}` : "An idea, not tested yet"}`],
      ["Seen in", `${many(one.runs.length, "run")}, ${dates(one)}`],
      ["Request IDs", one.ids.length ? `${one.ids.slice(0, 5).join(", ")}${one.ids.length > 5 ? `, and ${one.ids.length - 5} more in the data` : ""}` : ""],
    ].filter(([, value]) => value);
  }
  const list = rows => make("dl", {}, rows.map(([label, value]) => [make("dt", { textContent: label }), make("dd", { textContent: value })]));

  // Sound is loaded when someone asks for it, because one file holds many clips
  let urls = [];
  function player(row, name, label) {
    const box = make("div", { className: "clip" }), go = button(label, async () => {
      go.disabled = true;
      go.textContent = "Loading…";
      try {
        const own = !row.folder && await Store.sound(row.id, name), sound = own ? new Blob([own], { type: "audio/wav" }) : row.folder ? await Vault.clip(row, name) : null;
        if (!sound) return box.replaceChildren(make("p", { className: "soft", textContent: "The sound of this take is not stored." }));
        const src = URL.createObjectURL(sound), audio = make("audio", { controls: true, src });
        urls.push(src);
        box.replaceChildren(make("small", { textContent: label.replace(/^Play /, "").replace(/^./, first => first.toUpperCase()) }), audio);
        audio.play().catch(() => {});
      } catch (error) { Debug.add("warn", "analytics", `Could not load a clip: ${error.message}`); go.disabled = false; go.textContent = `${label}. It did not load, try again`; }
    }, { className: "plain" });
    box.append(go);
    return box;
  }
  function quiet() { urls.forEach(url => URL.revokeObjectURL(url)); urls = []; }

  const code = value => make("pre", { textContent: JSON.stringify(value, null, 2) });
  function take(row, one, label) {
    const rows = [["Sent", one.sent], ["Meaning", one.english], ["Heard", one.heard || "No words"], ["Flags", one.flags.map(flag => { const [check, ...rest] = flag.split(": "); return `${fault(check)}${rest.length ? `: ${rest.join(": ")}` : ""}`; }).join("; ")], ["Request ID", one.id]].filter(([, value]) => value);
    return make("div", { className: "take" }, make("h4", { textContent: label }), list(rows), one.clip && player(row, one.clip, `Play ${label.toLowerCase()}`));
  }
  const besideOf = good => good.twin ? "The same, written the usual way" : "A take that was fine";
  // The example: a take that went wrong beside one that was fine, or what a check sent and got back
  function example(one) {
    const { sample, from } = one;
    if (!sample) return [make("p", { className: "soft", textContent: "The example is in the run itself. Open the run to see it." })];
    if (sample.steps) return [sample.rows.length > 0 && list(sample.rows), ...sample.clips.map((name, n) => player(from, name, `Play clip ${n + 1}`)),
      sample.steps.length > 0 && make("details", {}, make("summary", { textContent: "What was sent" }), sample.steps.map(step => [make("p", { className: "soft", textContent: `${cap(step.op.replace(/_/g, " "))}, ${step.account === "second" ? "second account" : "our account"}. Answer: ${step.status}${step.warned ? ", with a warning" : ""}` }), step.request && code(step.request)]))].filter(Boolean);
    return [make("div", { className: "takes" }, sample.bad && take(from, sample.bad, "A take that went wrong"), sample.good && take(from, sample.good, besideOf(sample.good))), sample.bad?.request && make("details", {}, make("summary", { textContent: "How to repeat it" }), make("ol", {}, steps(one).map(text => make("li", { textContent: text }))), code(sample.bad.request))].filter(Boolean);
  }

  // For the team: say what this fault really is. Everyone who opens the page sees it.
  function review(one, others) {
    if (Library.get()?.from !== "team" || !Vault.canStore()) return null;
    const note = one.note, input = (label, value, props = {}) => { const node = make("input", { type: "text", value: value || "", maxLength: 300, ...props }); return [make("label", {}, label, node), node]; };
    const state = make("select", {}, [["", "Not checked yet"], ["real", "It is real"], ["lead", "Only a lead"], ["mistake", "Our own mistake, or the recogniser's"], ["same", "The same as another fault"]].map(([value, text]) => make("option", { value, textContent: text })));
    const same = make("select", {}, others.filter(other => other.key !== one.key).map(other => make("option", { value: other.key, textContent: `${title(other)}${other.kind === "voice" ? `: ${where(other).join(", ")}` : ""}`.slice(0, 110) })));
    const [titleBox, name] = input("A clearer name (you can leave this empty)", note.title), [whyBox, why] = input("Why", note.why), [byBox, by] = input("Your name", note.by || remembered());
    const sameBox = make("label", { hidden: true }, "Which one?", same), said = make("p", { className: "soft" });
    said.setAttribute("role", "status");
    state.value = note.state || "";
    state.onchange = () => { sameBox.hidden = state.value !== "same"; };
    const save = button("Save for everyone", async () => {
      if (state.value && !by.value.trim()) { said.textContent = "Add your name, so the others know who checked it."; return by.focus(); }
      save.disabled = true;
      said.textContent = "Saving…";
      remember(by.value.trim());
      try { await Library.decide(one.key, !state.value ? null : state.value === "same" ? { same: same.value, by: by.value.trim(), why: why.value.trim() } : { state: state.value, same: undefined, title: name.value.trim() || undefined, why: why.value.trim(), by: by.value.trim() }); }
      catch (error) { save.disabled = false; said.textContent = `Not saved. ${error.message}`; }
    }, { className: "second" });
    return make("details", { className: "review" }, make("summary", { textContent: note.state ? "Change what we decided" : "Check this one" }), make("div", { className: "fields" }, make("label", {}, "What is it?", state), sameBox, whyBox, titleBox, byBox), make("div", { className: "do" }, save), said);
  }
  const NAME = "offscript-reviewer";
  function remembered() { try { return localStorage.getItem(NAME) || ""; } catch { return ""; } }
  function remember(name) { try { localStorage.setItem(NAME, name); } catch { /* storage may be off */ } }

  // Opens a run with its clips. Used by the lists of runs and by each fault.
  function openRunButton(row, label = "Open this run") {
    const go = button(label, async () => {
      go.disabled = true;
      try { if (row.folder) await Insight.openStored(row, (done, all) => { go.textContent = `Loading ${done} of ${all}`; }); else await openRun(row.id); }
      catch (error) { Debug.add("error", "analytics", `Could not open ${row.folder || row.id}: ${error.message}`, { trace: error.stack }); go.textContent = `Could not open it. ${error.message}`; go.disabled = false; return; }
      go.disabled = false;
      go.textContent = label;
    }, { className: "plain" });
    return go;
  }

  // One fault in a list. Its evidence is drawn when it is opened.
  function item(one, others) {
    const body = make("div", { className: "body" }), row = make("details", { className: "bug" },
      make("summary", {}, make("b", { textContent: title(one) }), make("span", { className: "num", textContent: often(one) }), tag(one), make("small", { textContent: [one.kind === "voice" ? where(one).join(", ") : "Sarvam's service", one.languages.join(", "), many(one.runs.length, "run"), one.checked ? "" : "not checked by a person yet"].filter(Boolean).join(" · ") })), body);
    row.dataset.key = one.key;
    row.ontoggle = () => { if (row.open && !body.childNodes.length) body.append(list(facts(one)), ...example(one), make("div", { className: "do" }, one.runs.slice(0, 3).map(run => openRunButton(run, one.runs.length > 1 ? `Open the run of ${when(run.created)}` : "Open the run"))), ...[review(one, others)].filter(Boolean)); };
    return row;
  }
  return { steps, STATES, title, where, nameOf, tag, often, likely, range, advice, facts, list, example, besideOf, item, openRunButton, quiet, dates, day, person };
})();
