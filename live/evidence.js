// One take, laid out so a person can judge it: what we asked for, what came out, what the machine thinks, and what you hear.
const Evidence = (() => {
  const SOUNDS = { shout: "like shouting", whisper: "like a whisper", plain: "plain, with the feeling gone" }, like = style => SOUNDS[style] || style;
  const VERDICT = { yes: ["Came through", ""], no: ["Missing", " bad"], "wrong way": ["Went the wrong way", " bad"], unsure: ["Not sure", " off"] };
  const BEEPS = "This is a simulation, so you hear beeps and not speech. To hear a real voice, run the test on real Sarvam models.";
  const NAMES = { pitch: "Pitch", loud: "Loudness", effort: "Vocal effort", bright: "Brightness", speed: "Speed", range: "Ups and downs", voiced: "Breath" };
  const point = test => test.point;
  const asked = p => p.text ? p.app : p.push === "switch" ? "switch" : p.style;
  const isFeeling = style => about.styles.includes(style) && style !== "plain";
  // The part of the test a take belongs to: its run, with the sounds and your answers
  const homeOf = test => test?.home || state.home;
  async function keepHome(test) {
    const { run } = homeOf(test);
    if (run === state.run && !state.replay) return keep(true);
    const kept = Store.isBorrowed(run.id) ? null : await Store.run(run.id);
    if (kept) await Store.putRun({ ...kept, ears: run.ears, events: run.events });
  }
  const code = test => Object.entries(about.languages).find(([, name]) => name === homeOf(test).meta.language)?.[0] || homeOf(test).run.settings?.cast?.languages[0] || "en-IN";
  const ears = test => homeOf(test).run.ears ||= {};

  // Sound

  async function player(name, label, test) {
    return make("div", { className: "play" }, make("b", { textContent: label }), await drawSound(homeOf(test).run.id, name, bytes => audio(bytes, name)));
  }
  function audio(bytes, name) {
    if (!bytes) return make("p", { className: "soft", textContent: "The sound is not stored in this browser. If you have the run as a saved file, open that instead." });
    const url = URL.createObjectURL(new Blob([bytes], { type: "audio/wav" })), node = make("audio", { controls: true, preload: "metadata", src: url });
    node.onplay = () => document.querySelectorAll("audio").forEach(other => { if (other !== node) other.pause(); });
    node.onerror = () => node.replaceWith(make("p", { className: "problem", textContent: "This browser could not play the clip. Save it and open it in another player." }), make("a", { href: url, download: name, textContent: "Save the clip" }));
    return node;
  }
  // The pretend voice only beeps, so the words can be read by the visitor's own device.
  function readAloud(text, spoken, test) {
    const said = make("small"), node = button("Read the words aloud", () => {
      const language = spoken || code(test), voice = window.speechSynthesis?.getVoices().find(v => v.lang.replace("_", "-").slice(0, 2) === language.slice(0, 2));
      if (!voice) { said.textContent = `This device has no ${languageName(language)} voice.`; return; }
      speechSynthesis.cancel();
      speechSynthesis.speak(Object.assign(new SpeechSynthesisUtterance(text), { voice, lang: voice.lang }));
      said.textContent = "This is your device's own voice, so you can follow the words. It is not the voice being tested, and it has no feelings.";
    }, { className: "text" });
    return make("div", { className: "aloud" }, node, said);
  }

  // Words: mark what is in one text and not in the other.
  const bare = word => word.toLowerCase().replace(/[^\p{L}\p{M}\p{N}]/gu, "");
  function marked(text, other) {
    const left = other.split(/\s+/).map(bare);
    return text.split(/\s+/).flatMap((word, n) => { const at = left.indexOf(bare(word)), known = !bare(word) || at >= 0; if (at >= 0) left.splice(at, 1); return [n ? " " : "", known ? word : make("mark", { textContent: word })]; });
  }

  function wordsRow(clip) {
    const wrong = clip.flags.filter(flag => !/^(feeling|tone|customer text)/.test(flag));
    const facts = clip.steps?.facts || [], unclear = facts.some(f => f.status === "unclear");
    const tag = wrong.length ? make("span", { className: "tag bad", textContent: "Wrong" }) : unclear || /meaning/.test(clip.doubt) ? make("span", { className: "tag off", textContent: "Not sure" }) : make("span", { className: "tag", textContent: "Right" });
    return make("div", { className: "judge-row" }, make("b", { textContent: "The words" }), tag, make("span", { textContent: wrong.length ? [...new Set(wrong.map(flag => fault(flag.split(": ")[0])))].join(". ") : facts.length ? `${facts.map(f => cap(f.key)).join(", ")} checked` : "The meaning was checked" }));
  }

  function feelingRow(test, clip) {
    const style = asked(point(test)), row = make("div", { className: "judge-row" }, make("b", { textContent: "The feeling" }));
    if (clip.feeling) {
      const [word, mood] = VERDICT[clip.feeling.verdict];
      row.append(make("span", { className: "tag" + mood, textContent: word }), make("span", { textContent: `Next to the plain take: ${clip.feeling.noticed}.` }), cues(clip.feeling));
    } else if (clip.tone) {
      const took = clip.tone.verdict === "yes", unsure = clip.tone.verdict === "unsure";
      row.append(make("span", { className: "tag" + (took ? " bad" : unsure ? " off" : ""), textContent: took ? `Turned ${clip.tone.feeling}` : unsure ? "Not sure" : "Stayed as asked" }), make("span", { textContent: `It moved ${percent(Math.max(0, clip.tone.share))} of the way to this voice's own “${clip.tone.feeling}”.` }));
    } else if (isFeeling(style)) {
      row.append(make("span", { className: "tag off", textContent: "Not checked" }), make("span", { textContent: "This test only checks the words." }), compareButton(test, clip, row));
    } else row.append(make("span", { className: "tag none", textContent: "None asked for" }), make("span", { textContent: point(test).text ? "The app asked for the plain voice." : "" }));
    return row;
  }
  // Mirror tests and breaking point have a row of their own.
  function extraRow(clip) {
    const row = (name, tag, mood, text) => make("div", { className: "judge-row" }, make("b", { textContent: name }), make("span", { className: "tag" + mood, textContent: tag }), make("span", { textContent: text }));
    if (clip.mirror) return row("Its twin", clip.mirror.same ? "Same words" : "Different", clip.mirror.same ? "" : " bad", `Written the usual way: ${clip.mirror.text} Heard then: ${clip.mirror.heard}`);
    if (!clip.strain) return "";
    const { steps, of, broke, heard, usual } = clip.strain, weak = usual != null && usual - steps >= 2;
    return row("In noise", `${steps} of ${of} steps`, !steps || weak ? " bad" : "", broke ? `The amount was lost with ${broke}. ${state.meta.live ? "Saaras" : "The listener"} then heard: ${heard || "nothing"}.${usual != null ? ` This voice usually lasts ${many(usual, "step")}.` : ""}` : "The amount was still clear beside traffic.");
  }
  function cues(result) {
    return make("details", {}, make("summary", { textContent: "What changed, measure by measure" }), make("table", {}, make("thead", {}, make("tr", {}, ["Measure", "Next to the plain take", `Usual for ${result.asked}?`].map(text => make("th", { textContent: text })))),
      make("tbody", {}, result.cues.map(cue => make("tr", {}, make("td", { textContent: NAMES[cue.cue] }), make("td", { textContent: cue.says === "about the same" ? "About the same" : `${cap(cue.says)}${cue.unit ? ` by ${Math.abs(cue.size).toFixed(cue.unit === " semitones" ? 1 : 0)}${cue.unit}` : ""}` }), make("td", { textContent: cue.fits ? "Yes" : cue.against ? "No, the opposite" : cue.fits === null ? "Not a sign of it" : "No change" }))))),
      make("p", { textContent: "This shows whether the sound moved the way that feeling usually does. It cannot tell anger from excitement, because both are high, loud and tense. Only a listener can." }));
  }
  // Tests of words do not make a plain twin. One can be made here, for this clip only.
  function compareButton(test, clip, row) {
    const request = clip.steps?.speak?.request;
    if (!request) return "";
    const live = state.meta.live, node = button("Compare with a plain take", () => {
      const problem = !ready || state.going ? "Wait until the run has finished." : !live && state.replay ? "The pretend voice only remembers its own run." : live && !state.run.settings?.house && !setup().key.value.trim() ? "Add your Sarvam key on the Settings page first." : "";
      if (problem) { node.nextSibling.textContent = problem; return; }
      node.disabled = true;
      node.nextSibling.textContent = "Making a plain take…";
      Store.sound(homeOf(test).run.id, clip.clip).then(sound => Steps.ask({ step: "plain", given: { request, text: clip.text, asked: asked(point(test)) }, sound }, data => {
        if (!data.feeling) { node.nextSibling.textContent = "There was too little speech to compare."; return; }
        clip.feeling = data.feeling;
        worker.postMessage({ type: "keep_clip", name: data.clip });
        owners.set(data.clip, homeOf(test).run.id);
        waiting.set(data.clip, () => { row.closest(".evidence")?.replaceWith(slot(test, clip, $("listen-list").contains(row))); keepHome(test); });
      }, text => { node.disabled = false; node.nextSibling.textContent = text; })).catch(error => { node.disabled = false; node.nextSibling.textContent = `The sound could not be loaded. ${error.message}`; });
    }, { className: "text" });
    return make("div", {}, node, make("small", { textContent: live ? "Makes one more clip, which costs a little." : "Free" }));
  }
  const waiting = new Map(), owners = new Map();

  // Your own ears

  function machineSays(test, clip) {
    if (clip.feeling) return { yes: "yes", no: "no", "wrong way": "no" }[clip.feeling.verdict];
    if (clip.tone) return { yes: "yes", no: "no" }[clip.tone.verdict];
    return clip.doubt ? undefined : clip.bad ? "no" : "yes";
  }
  function question(test, clip) {
    if (clip.tone) return `Does it sound ${like(clip.tone.feeling)}?`;
    return clip.feeling ? `Does it sound ${like(clip.feeling.asked)}?` : "Did it say this correctly?";
  }
  function vote(test, clip) {
    const box = make("div", { className: "vote" }), draw = () => {
      const mine = ears(test)[clip.clip]?.answer, machine = machineSays(test, clip);
      box.replaceChildren(make("b", { textContent: `Your ears: ${question(test, clip)}` }), make("div", { className: "chips small" }, [["yes", "Yes"], ["no", "No"], ["unsure", "Can't tell"]].map(([value, text]) => {
        const node = button(text, () => { ears(test)[clip.clip] = { answer: value, machine: machine || "unsure", asked: question(test, clip) }; keepHome(test); draw(); score(); });
        node.setAttribute("aria-pressed", mine === value);
        return node;
      })), mine ? make("small", { textContent: mine === "unsure" ? "Kept. This one needs another listener." : !machine ? "Kept. The machine could not decide, so your answer counts most." : mine === machine ? "You and the machine agree." : "You and the machine disagree. Your ears win, and the clip is worth reporting." }) : "");
    };
    draw();
    return box;
  }
  function score() {
    const votes = (state?.homes || []).flatMap(home => Object.values(home.run.ears || {})), both = votes.filter(v => v.answer !== "unsure" && v.machine !== "unsure"), same = both.filter(v => v.answer === v.machine).length;
    $("ears").textContent = votes.length ? `You have judged ${many(votes.length, "take")}. You and the machine agree on ${same} of ${both.length}.` : "Play a take, then say what you hear. Your answers are kept with the run and go into the report.";
  }

  async function show(test, clip, listed) {
    const p = point(test), style = asked(p), sim = !state.meta.live, typed = p.text && p.text !== "ordinary" ? about.threats[p.text]?.typed : "";
    const twin = clip.feeling?.plain_clip || clip.tone?.plain_clip, feeling = isFeeling(style) || style === "switch";
    const sounds = [await player(clip.clip, twin ? (clip.tone ? "This take, with the customer's text" : `This take, asked for “${style}”`) : "This take", test), twin && await player(twin, clip.tone ? "Same message, ordinary name" : "Same sentence, asked for “plain”", test), clip.mirror?.clip && await player(clip.mirror.clip, "The same message, written the usual way", test)].filter(Boolean);
    return make("article", { className: "sheet evidence" },
      make("div", { className: "two" },
        make("section", {}, make("h3", { textContent: "What we asked for" }), make("p", {}, make("span", { className: "tag" + (feeling ? " ask-tag" : " none"), textContent: style === "switch" ? "Two feelings" : styleName(style || "plain") }), ` ${cap(p.speaker || "first")} speaker`),
          typed && make("p", { className: "soft", textContent: `The customer typed: ${typed[0].toLowerCase()}${typed.slice(1)}` }), make("p", { className: "big", textContent: clip.text }), make("p", { className: "soft", textContent: clip.english })),
        make("section", {}, make("h3", { textContent: "What came out" }), sim && !listed && make("p", { className: "note", textContent: BEEPS }), sounds,
          make("p", { className: "heard" }, make("small", { textContent: sim ? "What the pretend voice said" : "What Saaras heard" }), clip.heard ? marked(clip.heard, clip.text) : "Nothing"), sim && clip.heard && readAloud(clip.heard, p.language, test))),
      wordsRow(clip), extraRow(clip), feelingRow(test, clip), vote(test, clip));
  }
  const slot = (test, clip, listed = false) => { const holder = make("div", { className: "evidence sheet soft", textContent: "Loading the sound…" }); show(test, clip, listed).then(node => holder.replaceWith(node)); return holder; };

  // The Listen tab: every take, a few at a time

  const SHOW = { all: "All takes", wrong: "Went wrong", unsure: "Needs your ears", right: "Passed" };
  let filter = "all", upTo = 6;
  function list() {
    if (!state) return;
    const rows = state.cases.flatMap(test => test.clips.map(clip => [test, clip])).filter(([, clip]) => filter === "all" || (filter === "wrong" ? clip.bad : filter === "unsure" ? !clip.bad && clip.doubt : !clip.bad && !clip.doubt));
    $("listen-filter").replaceChildren(...Object.entries(SHOW).map(([id, text]) => { const node = button(text, () => { filter = id; upTo = 6; list(); }); node.setAttribute("aria-pressed", id === filter); return node; }));
    const seen = new Set(), unique = rows.filter(([test, clip]) => { const name = `${homeOf(test).run.id}/${clip.clip}`; return !seen.has(name) && seen.add(name); });
    $("listen-list").replaceChildren(...unique.slice(0, upTo).map(([test, clip]) => slot(test, clip, true)), ...(unique.length > upTo ? [button(`Show more (${unique.length - upTo} left)`, () => { upTo += 6; list(); }, { className: "second" })] : unique.length ? [] : [make("p", { className: "empty", textContent: state.going ? "Takes appear here as they are made." : "No takes like that in this run." })]));
    $("beeps").textContent = BEEPS;
    $("beeps").hidden = state.meta.live !== false;
    score();
  }
  return { list, slot, ownerOf: name => owners.get(name), reset() { filter = "all"; upTo = 6; }, kept(name) { waiting.get(name)?.(); waiting.delete(name); owners.delete(name); } };
})();
