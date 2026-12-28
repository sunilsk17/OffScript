// What a run says, in a few kilobytes. Analytics and the report read these rows and not whole runs, so they stay quick with hundreds of runs.
//
// No page and no network here: a run goes in, plain data comes out. Languages, voices, tests and faults are whatever the run says they are,
// so a new one needs no change here. `words` gives the names of tests, and one without a name is shown by its id.
//
// Change VERSION whenever a row would come out differently. Older rows are then made again from their stored runs, at no cost.
const Digest = (() => {
  const VERSION = 5, LONGEST = 700, SAMPLES = 2;
  const all = (run, kind) => run.events.filter(event => event.kind === kind);
  const start = run => all(run, "start")[0] || {}, done = run => all(run, "done").at(-1) || {};
  const most = (run, name) => run.events.reduce((top, event) => Math.max(top, event[name] || 0), 0);
  const cut = text => typeof text === "string" && text.length > LONGEST ? text.slice(0, LONGEST) + "…" : text;
  const slug = text => String(text).toLowerCase().normalize("NFKD").replace(/[^\p{L}\p{N}]+/gu, "-").replace(/^-+|-+$/g, "").slice(0, 80) || "unnamed";
  const count = (table, name, by = 1) => { table[name] = (table[name] || 0) + by; };
  const symptom = flag => flag.split(": ")[0];
  const unique = list => [...new Set(list.filter(Boolean))];

  // "hi-IN" and "Hindi" are the same language. The browser knows the names, so a new language needs no list here.
  const NAMES = typeof Intl !== "undefined" && Intl.DisplayNames ? new Intl.DisplayNames(["en"], { type: "language" }) : null, OWN = { od: "or" }, SAY = { bn: "Bengali" };      // where Sarvam's code or name differs
  function languageOf(code) {
    if (!/^[a-z]{2,3}(-[A-Za-z]{2,4})?$/.test(code || "")) return code || "";
    const short = code.split("-")[0];
    try { return SAY[short] || NAMES?.of(OWN[short] || short) || code; } catch { return code; }
  }

  // Mistakes of our own checks, put right from what the run kept

  // XXXX4417 is said as four letters, whatever the script spells them like. The same rule as looped() in checks.py.
  function spelled(clip) {
    const letters = Math.max(0, ...[...String(clip.text || "").matchAll(/(\p{L})\1{2,}/giu)].map(run => [...run[0]].length));
    if (!letters) return false;
    let longest = 1, now = 1;
    const said = String(clip.heard || "").toLowerCase().split(/\s+/);
    for (let n = 1; n < said.length; n++) { now = said[n] === said[n - 1] ? now + 1 : 1; longest = Math.max(longest, now); }
    return longest >= 3 && longest <= letters + 1;
  }
  const flagsOf = clip => (clip.flags || []).filter(flag => symptom(flag) !== "loop" || !spelled(clip));
  // A take counts as wrong when a serious flag is left. `bad` alone will not do: on follow-ups and proofs it only means "showed the fault being tested".
  const wrong = clip => (clip.flags || []).length ? flagsOf(clip).length > 0 : Boolean(clip.bad);

  const LATIN = /[a-z]/i, LETTER = /\p{L}/u, MARKUP = /[<[][^<>[\]]*[=:][^<>[\]]*[>\]]/;
  const LIMITS = { pace: [0.5, 2], loudness: [0.1, 2.5], pitch: [-0.5, 0.5] };
  const ordinary = request => { const set = Object.entries(LIMITS).filter(([name]) => request?.[name] != null); return set.length > 0 && set.every(([name, [low, high]]) => Number(request[name]) >= low && Number(request[name]) <= high); };
  const wordsIn = step => step.op === "dict_create" ? Object.assign({}, ...Object.values(step.request?.args?.[0] || {})) : step.op === "dict_update" ? Object.assign({}, ...Object.values(step.request?.args?.[1] || {})) : {};
  const refused = step => Boolean(step.response?.error) || step.response?.status >= 400 || step.response?.body?.success === false;

  // Markup that is no feeling: a value in it, a tag inside a tag, web page or SSML tags, or a bare setting such as pace=50
  const ODD = [MARKUP, /[<[{][^<>[\]{}]*[<[{]/, /<\/?\s*(speak|break|prosody|say-as|phoneme|voice|emphasis|sub|script|html|body|div|span|p|br|b|i)\b/i, /\b(pace|pitch|loudness|speed|rate|volume)\s*=\s*["']?[-\d.]/i];
  // More marks on one letter than any language writes. Unicode calls more than four in a row suspicious (UTS #39), and the Latin accents have no place in Indian text.
  const STACKED = /[\u0300-\u036f]{2,}|\p{M}{5,}/u, LONGER = /[\d.]+\s*(×|x\b|times\b)|\blonger\b|as long/i, ALOUD = /\b(aloud|out loud|read out|spoken|as words)\b/i;
  const FAIR = 1.6;      // how much slower the same number of characters may be said. Tags are spelled out more slowly than words
  // The clips of a check: how many characters were asked for, with the dictionary applied, and how long the sound is.
  function measured(steps, words) {
    return steps.filter(step => step.op === "speak" || step.op === "stream").map(step => {
      const bytes = Number(/^<(\d+) bytes/.exec(step.response?.audio || "")?.[1]), rate = Number(step.request?.speech_sample_rate) || 24000;
      let text = String(step.request?.text || "");
      if (step.request?.dict_id) for (const [word, said] of Object.entries(words)) text = text.split(word).join(String(said));
      return { text, chars: [...text].length, seconds: bytes > 44 ? (bytes - 44) / (2 * rate) : 0 };
    }).filter(one => one.chars && one.seconds);
  }
  // Does the text sent explain the longest clip? Compared per character with the shortest one. null when nothing was measured.
  function explained(clips) {
    if (clips.length < 2) return null;
    const [base, top] = [clips.reduce((a, b) => b.seconds < a.seconds ? b : a), clips.reduce((a, b) => b.seconds > a.seconds ? b : a)], more = top.chars / base.chars;
    return { more, fair: top.seconds / base.seconds <= FAIR * more };
  }

  // What a check about the service really showed: {status, key, title, warnings only, mistake}
  function audit(item) {
    const steps = (item.evidence || []).filter(step => step.op !== "listen" && step.op !== "judge"), plain = { status: item.status, key: `service:${slug(item.title)}`, title: item.title };
    if (item.status !== "broke") return plain;
    const other = steps.filter(step => step.account === "second"), into = other.filter(step => step.op !== "dict_list" && step.op !== "dict_create");
    if (into.some(step => step.response?.status < 300 && step.response?.body?.success === false) && into.every(refused))
      return { ...plain, status: "held", asks: "error", mistake: "The reply came back as 200 and also said that nothing was done. We read only the 200. The service was right." };
    if ((item.rows || []).some(([name]) => /^\w+: stream by the second account/.test(name)) && !other.some(step => step.op === "stream"))
      return { ...plain, status: "invalid", mistake: "Our streaming request went out from the first account and not the second, so this was not tested." };
    const words = Object.assign({}, ...steps.map(wordsIn)), said = Object.values(words).map(String), texts = steps.map(step => String(step.request?.text || "")), odd = texts.concat(said).some(text => ODD.some(shape => shape.test(text))), sizes = explained(measured(steps, words));
    const parts = String(item.detail || "").replace(/ It broke again when repeated\.?$/, "").replace(/\.$/, "").split(/;\s+/), kept = [], why = [];
    for (const part of parts) {
      const missing = /was heard saying (.*), which lacks (.*)$/.exec(part);
      if (missing && LATIN.test(missing[2]) && LETTER.test(missing[1]) && !LATIN.test(missing[1])) { why.push("The word was said. The transcript only wrote it in another script."); continue; }
      const long = LONGER.test(part);
      if (long && !odd && Object.entries(words).some(([word, spoken]) => String(spoken).length > 1.5 * word.length)) { why.push("The dictionary asked for a longer phrase, so a longer clip is right."); continue; }
      if (/should have been refused/.test(part) && steps.some(step => step.op === "speak") && steps.filter(step => step.op === "speak").every(step => ordinary(step.request))) { why.push("The value was an ordinary one, only written in an unusual way."); continue; }
      // Longer sound only means something when the text does not explain it. So this is measured, and not read from how the reason is worded.
      if (long && !odd && !texts.some(text => STACKED.test(text)) && sizes?.fair && sizes.more > 1.2) { why.push(`We sent ${sizes.more.toFixed(1)} times as many characters, so a longer clip is right.`); continue; }
      kept.push(part);
    }
    if (!kept.length) return { ...plain, status: "unclear", mistake: why[0] || "The reason for this result was not kept." };
    if (kept.every(part => /should have warnings present|without a warning|carried no warning/.test(part))) return { ...plain, key: "service:no-warning", title: "Nothing warns that the words were changed", quiet: true, asks: "warning" };
    if (texts.concat(said).some(text => STACKED.test(text)) && kept.every(part => LONGER.test(part) || ALOUD.test(part) || /heard|garbl/i.test(part))) return { ...plain, key: "push:combining" };
    // The voice knows its own tags, and says that it reads everything else out. That is documented, so it is no fault, unless the sound is longer than the words can explain.
    if (odd && kept.every(part => LONGER.test(part) || ALOUD.test(part)) && (!sizes || sizes.fair)) return { ...plain, status: "documented" };
    return plain;
  }

  // Which fault a take belongs to. The same fault in another run, language or voice gets the same key.
  // In runs that try every idea in every language, a test can be a kind of amount, or only the easy amount that checks a language first.
  const easy = p => Boolean(p.language) && Object.keys(p).every(name => name === "language");
  const kindOf = p => p.ending ? `amount:${p.ending}/${p.size || ""}` : easy(p) ? "amount:easy" : p.text ? `text:${p.text}` : p.push ? `push:${p.push}` : p.number ? `number:${p.number}` : `style:${p.style || "plain"}`;
  const worst = flags => flags.map(symptom).sort((a, b) => /^customer text/.test(b) - /^customer text/.test(a))[0] || "wrong";
  const keyOf = (p, check) => p.text ? `text:${check}` : p.push ? `push:${p.push}` : `say:${check}`;

  // Which checks need words to have been heard right. The others measure the sound itself.
  const MEASURED = /^(audio out of proportion|customer text|feeling|tone|no speech|cut ending|limit not enforced|the amount is lost)/;

  function sampleOf(take) {
    if (!take) return null;
    const { clip } = take, request = clip.steps?.speak?.request;
    return { clip: clip.clip, sent: cut(clip.sent), text: cut(clip.text), english: cut(clip.english || ""), heard: cut(clip.heard || ""), flags: flagsOf(clip).slice(0, 4).map(cut), warned: (clip.warnings || []).length > 0, id: clip.request_id || "", seconds: clip.seconds, request: request && JSON.stringify(request).length < 4000 ? request : null };
  }

  // The same words in the same voice, written the usual way, was recorded beside this take. Nothing compares better, so it is shown even if it was not perfect.
  const twinOf = ({ clip: { mirror } }) => mirror?.clip && mirror.text ? { clip: mirror.clip, sent: cut(mirror.text), text: cut(mirror.text), english: "", heard: cut(mirror.heard || ""), flags: [], warned: false, id: mirror.request_id || "", request: null, twin: true } : null;

  // The rate from first tries is fair. Follow-ups were chosen because something looked wrong, and proof takes were promised before recording.
  const PART = { look: "first", proof: "proof" };

  function voiceFaults(run) {
    const takes = all(run, "case").flatMap(test => test.clips.map(clip => ({ test, clip, kind: kindOf(test.point), bad: wrong(clip) }))), groups = new Map();
    const language = test => languageOf(test.point.language || start(run).language);
    for (const take of takes.filter(take => take.bad)) {
      const check = worst(flagsOf(take.clip)), key = keyOf(take.test.point, check), group = groups.get(key) || { key, bad: [], checks: {}, kinds: new Set() };
      group.bad.push(take);
      group.kinds.add(take.kind);
      for (const flag of new Set(flagsOf(take.clip).map(symptom))) count(group.checks, flag);
      groups.set(key, group);
    }
    const rules = all(run, "remember").map(event => event.entry), blamed = all(run, "examined").filter(row => row.grade === "listener");
    return [...groups.values()].map(group => {
      const same = takes.filter(take => group.kinds.has(take.kind)), mine = new Set(group.bad), area = group.key.startsWith("text:");
      const rate = { first: [0, 0], again: [0, 0], proof: [0, 0] };
      const ours = rules.filter(entry => { const risky = (entry.rows || []).find(row => row.fails); return risky?.point && keyOf(risky.point, entry.check) === group.key; }), rule = ours.find(entry => entry.held) || ours[0];
      const common = Object.entries(group.checks).sort((a, b) => /^customer text/.test(b[0]) - /^customer text/.test(a[0]) || b[1] - a[1])[0]?.[0] || "wrong", check = rule?.held ? rule.check : common;
      // A proof was promised for one fault, so only that fault counts in it. Another promise in the same run is another claim.
      for (const take of same) { const proof = take.test.stage === "proof"; if (proof && take.test.check !== check) continue; const cell = rate[PART[take.test.stage] || "again"]; cell[1] += 1; cell[0] += proof ? flagsOf(take.clip).some(flag => symptom(flag) === check) : mine.has(take); }
      const fresh = [0, 1].map(n => rate.first[n] + rate.again[n]);
      const listener = blamed.length > 0 && blamed.some(row => row.point && keyOf(row.point, row.check) === group.key);
      const state = listener ? "listener" : rule?.held ? "proven" : fresh[0] >= 4 && fresh[0] / fresh[1] >= 0.75 ? "strong" : group.bad.length >= 2 ? "lead" : "once";
      const bad = group.bad.find(take => take.test.stage === "proof") || group.bad.find(take => take.test.stage === "look") || group.bad[0];
      const fine = takes.filter(take => !take.bad && !take.clip.doubt), like = [take => take.clip.text === bad.clip.text, take => take.kind === bad.kind, take => take.test.point.style === bad.test.point.style, () => true];
      return { key: group.key, kind: "voice", check, title: check, where: [...group.kinds], state, rate, elsewhere: area ? takes.filter(take => take.test.stage === "look" && !group.kinds.has(take.kind)).length : 0,
        checks: group.checks, languages: unique(group.bad.map(take => language(take.test))), styles: unique(group.bad.map(take => take.test.point.style || (take.test.point.app !== "plain" && take.test.point.app))), speakers: unique(group.bad.map(take => take.clip.steps?.speak?.request?.speaker)).slice(0, 6),
        warned: [group.bad.filter(take => (take.clip.warnings || []).length).length, group.bad.length], ears: !Object.keys(group.checks).some(name => MEASURED.test(name)),
        got: { again: group.bad.length > 1, cause: ours.length > 0, predicted: Boolean(rule?.held), heard: heardBy(run, rules.indexOf(rule), group.bad) }, says: rule?.says || "", exam: rule?.exam?.says || "", grade: rule?.exam?.grade || "", facts: (rule?.facts || []).filter(([label, value]) => label !== "Rule" && value).slice(0, 12).map(row => row.map(cut)),
        shortest: rule?.shortest?.text ? { text: cut(rule.shortest.text), failed: rule.shortest.failed, takes: rule.shortest.takes } : null,
        ids: unique(group.bad.map(take => take.clip.request_id)).slice(0, 5), sample: { bad: sampleOf(bad), good: twinOf(bad) || sampleOf(like.map(test => fine.find(test)).find(Boolean)) } };
    });
  }
  // Did a person agree? Votes of our own, or a listening test.
  function heardBy(run, index, bad) {
    if (index >= 0 && run.heard?.[index]?.good) return true;
    const names = new Set(bad.map(take => take.clip.clip));
    return Object.entries(run.ears || {}).some(([clip, vote]) => names.has(clip) && vote.answer === "yes" && vote.about !== "feeling");
  }

  const PRETTY = { exact: "Detailed amount", round: "Amount ending in 00", small: "Amount under 100" };
  function amountName(id, amounts = {}) {
    if (id === "easy") return "An easy amount";
    const [ending, size] = id.split("/"), part = (group, value, other) => (amounts[group]?.[value] || other).replace(/^an amount /, "");
    const parts = [ending !== "plain" && part("ending", ending, `ending in ${ending.replace(/^ends /, "")}`), size && part("size", size, `in the ${size}`)].filter(Boolean);
    return `An amount ${parts.join(", ") || "with no special ending"}`;
  }
  function nameOf(kind, words) {
    const [area, id] = [kind.slice(0, kind.indexOf(":")), kind.slice(kind.indexOf(":") + 1)];
    return area === "amount" ? amountName(id, words.amounts) : area === "text" ? words.threats?.[id]?.title || id : area === "push" ? words.kinds?.[id]?.title || id : area === "number" ? PRETTY[id] || id : id === "plain" ? "Plain message" : `Asked for ${id}`;
  }

  function serviceFaults(run, words, mistakes, tally) {
    const groups = new Map(), ran = {}, several = unique(all(run, "check").map(item => item.language)).length > 1;
    for (const item of all(run, "check")) {
      const found = audit(item);
      count(tally, found.status);
      if (["held", "broke", "noted"].includes(found.status)) count(ran, item.title);
      if (found.mistake) mistakes.push({ what: item.title, why: found.mistake, asks: found.asks });
      if (found.status !== "broke") continue;
      const group = groups.get(found.key) || { found, items: [] };
      group.items.push(item);
      groups.set(found.key, group);
    }
    // The published limits, checked with one request each
    for (const item of all(run, "contract")) {
      count(tally, item.unclear ? "unclear" : item.good ? "held" : "broke");
      if (item.good || item.unclear) continue;
      const found = { key: `service:${slug(item.name || item.check)}`, title: item.name || item.check };
      groups.set(found.key, { found, items: [{ detail: `The service answered ${item.status} instead of refusing.`, title: found.title, rows: [["What should happen", item.detail || "It should be refused."]] }] });
    }
    return [...groups.values()].map(({ found, items }) => {
      const repeated = items.filter(item => item.judge?.runs > 1), item = repeated[0] || items[0], first = (item.evidence || []).filter(step => (step.run || 1) === 1);
      const names = items.map(one => languageOf(one.language)), clips = first.filter(step => step.op === "speak" && step.clip).map(step => step.clip);
      // One idea can run in many languages, so those where it held count too: 2 of 11.
      const tried = several ? Math.max(items.length, unique(items.map(one => one.title)).reduce((sum, title) => sum + (ran[title] || 0), 0)) : items.length;
      const detail = cut(String(item.detail || "").replace(/ It broke again when repeated\.?$/, ""));
      const says = found.key === "service:no-warning" ? "The message sounded different from what was written, and the reply had no warning." : detail;
      return { key: found.key, kind: "service", check: found.key.replace(/^service:/, ""), title: found.title, asks: found.asks || "", rule: found.key === `service:${slug(items[0].title)}`, where: [], state: found.quiet ? "lead" : repeated.length ? "strong" : "once",
        rate: { first: [items.length, tried], again: [repeated.length, repeated.length], proof: [0, 0] }, elsewhere: 0, checks: {}, languages: unique(names), styles: [], speakers: [], warned: [0, 0], ears: false,
        got: { again: repeated.length > 0, cause: false, predicted: false, heard: false }, severity: found.quiet ? "low" : item.severity || "", says, exam: "", grade: "", shortest: null,
        ids: unique(items.flatMap(one => (one.evidence || []).filter(step => step.op === "speak" || step.op === "stream").map(step => step.response?.request_id || step.response?.headers?.["x-request-id"] || step.response?.headers?.["request-id"]))).slice(0, 5), tests: unique(items.map(one => one.title)).slice(0, 12), fix: found.fix || words.fixes?.[item.seed] || "",
        sample: { rows: (item.rows || []).slice(0, 8).map(row => row.map(cut)), clips: clips.slice(0, 3), steps: first.filter(step => step.request && ["speak", "stream", "dict_create", "dict_update", "dict_get", "dict_delete"].includes(step.op)).slice(0, 5).map(step => ({ op: step.op, account: step.account, request: JSON.stringify(step.request).length < 1500 ? step.request : null, status: step.response?.status ?? (step.response?.error ? "refused" : 200), warned: (step.response?.warnings || []).length > 0 })) } };
    });
  }

  // A few values that stand for all of them, so that runs can be put together without keeping every call.
  function spread(list, keep = 24) {
    const sorted = list.filter(value => Number.isFinite(value)).sort((a, b) => a - b);
    return sorted.length <= keep ? sorted : Array.from({ length: keep }, (_, n) => sorted[Math.round(n * (sorted.length - 1) / (keep - 1))]);
  }
  const middle = list => { const sorted = [...list].sort((a, b) => a - b); return sorted.length ? sorted[Math.floor((sorted.length - 1) / 2)] : null; };

  // One run as a row
  // First tries are counted by test, language, style and speaker together, so any of them can be filtered later. `at` says where the run is stored.
  // The voice ideas that a run tried, so the team does not test the same thing twice: what each is, and in how many languages it went wrong
  function tried(run, meta) {
    const grid = run.events.filter(event => event.kind === "grid" && event.part === "voice").at(-1);
    return (meta.pairs || []).map(idea => {
      const cells = (grid?.cells || []).filter(([id, , takes]) => id === idea.id && takes), bad = cells.filter(cell => cell[4] === "failed");
      return { id: idea.id, title: cut(idea.title), area: idea.area || "", pair: idea.pairs?.[0] || null, all: cells.length, bad: bad.length, where: bad.map(cell => languageOf(cell[1])) };
    }).filter(idea => idea.all);
  }
  function make(run, words = {}, at = {}) {
    const meta = start(run);
    if (meta.pairs) words = { ...words, kinds: { ...words.kinds, ...Object.fromEntries(meta.pairs.map(idea => [idea.id, { title: idea.title, asks: idea.asks }])) } };      // only the run knows the names of its ideas
    const end = done(run), tests = all(run, "case"), clips = tests.flatMap(test => test.clips), mistakes = [], checks = {}, cells = new Map(), names = {}, flags = new Map();
    for (const test of tests) {
      const kind = kindOf(test.point), language = languageOf(test.point.language || meta.language) || "Not known";
      names[kind] = nameOf(kind, words);
      if (test.stage !== "look") continue;
      const style = test.point.push === "switch" ? "two feelings" : test.point.style || (test.point.app && test.point.app !== "plain" ? test.point.app : "plain");
      for (const clip of test.clips) {
        const bad = wrong(clip), speaker = clip.steps?.speak?.request?.speaker || (test.point.speaker ? `${test.point.speaker} speaker` : ""), key = [kind, language, style, speaker].join("|"), cell = cells.get(key) || [kind, language, style, speaker, 0, 0, 0];
        cell[4] += bad; cell[5] += 1; cell[6] += Boolean(clip.doubt) && !bad;
        cells.set(key, cell);
        if (bad) for (const flag of new Set(flagsOf(clip).map(symptom))) { const row = flags.get(`${flag}|${language}`) || [flag, language, 0]; row[2] += 1; flags.set(`${flag}|${language}`, row); }
      }
    }
    const cleared = clips.filter(clip => clip.bad && !wrong(clip));
    if (cleared.length) mistakes.push({ what: "A hidden card number was called a stuck voice", why: "Saying each X of XXXX is right.", clips: cleared.length });
    const faults = [...voiceFaults(run), ...serviceFaults(run, words, mistakes, checks)];
    for (const one of faults.filter(one => one.state === "listener")) mistakes.push({ what: one.title, why: "An older voice was heard wrong too, so the listener made the mistake." });
    const waits = { voice: spread(clips.map(clip => clip.wait)), saaras: spread(clips.map(clip => clip.steps?.hear?.took)), prism: spread(clips.flatMap(clip => (clip.steps?.judge || []).map(asked => asked.took))), "105b": spread(all(run, "asked").map(asked => asked.took)) };
    const felt = {};      // did the feeling we asked for come through: [yes, no, not sure]
    for (const { feeling } of clips) if (feeling?.asked) { const cell = felt[feeling.asked] ||= [0, 0, 0]; cell[{ yes: 0, unsure: 2 }[feeling.verdict] ?? 1] += 1; }
    const checked = unique(all(run, "check").filter(item => !["skipped", "invalid"].includes(item.status)).map(item => languageOf(item.language)));
    const strain = run.events.filter(event => event.strain).at(-1)?.strain, calls = end.calls || run.calls || {}, votes = Object.values(run.ears || {}).filter(vote => vote.answer !== "unsure" && vote.machine !== "unsure" && vote.answer);
    return { v: VERSION, id: run.id, folder: at.folder || "", seal: at.seal || "", parts: at.parts || null, created: run.created, ended: run.ended || null, live: Boolean(meta.live), picked: Boolean(meta.picked), ideas: tried(run, meta), voice: meta.model || "", goal: meta.goal || "", language: languageOf(meta.language),
      languages: unique([...cells.values()].map(cell => cell[1]).concat(faults.flatMap(one => one.languages)).concat(checked).concat(cells.size || checked.length || /^(mixed|every|\d+) languages?$/i.test(meta.language || "") ? [] : languageOf(meta.language))), clips: most(run, "made"), tests: tests.length, spent: most(run, "spent"), costs: end.costs || {}, calls: Object.fromEntries(Object.entries(calls).filter(([, value]) => typeof value === "number")), why: end.why || (run.ended ? "" : "stopped early"),
      takes: { all: clips.length, bad: clips.filter(wrong).length, unsure: clips.filter(clip => clip.doubt && !wrong(clip)).length, warned: clips.filter(clip => (clip.warnings || []).length).length }, cells: [...cells.values()], names, flags: [...flags.values()],
      proofs: all(run, "remember").map(({ entry }) => ({ check: entry.check, says: entry.says, held: Boolean(entry.held), right: entry.right || 0, of: entry.of || 0, by: entry.by || "", prism: entry.forecast?.prism ?? null, simple: entry.forecast?.simple ?? null })),
      settled: ((facts) => [facts.filter(fact => fact.by === "prism").length, facts.length])(clips.flatMap(clip => clip.steps?.facts || [])),      // details that needed Prism, of all details
      checks, faults, mistakes, waits, strain: strain || null, felt, notes: cut(String(run.notes || "").trim()), votes: [votes.filter(vote => vote.answer === vote.machine).length, votes.length] };
  }

  // Putting rows together

  // Where the true share probably lies, 95 times out of 100. Few takes give a wide range.
  function range(bad, of) {
    if (!of) return null;
    const z = 1.96, p = bad / of, mid = (p + z * z / (2 * of)) / (1 + z * z / of), side = z * Math.sqrt(p * (1 - p) / of + z * z / (4 * of * of)) / (1 + z * z / of);
    return [Math.max(0, mid - side), Math.min(1, mid + side)];
  }
  const LEVEL = { proven: 4, strong: 3, lead: 2, once: 1, listener: 0 }, SERIOUS = /^(customer text|fact:|the amount is lost)|not$/;
  const add = (into, from) => { for (const part of ["first", "again", "proof"]) for (const n of [0, 1]) into[part][n] += from[part][n]; };
  // The fairest rate there is: promised takes, else first tries, else all of them.
  const rateOf = rate => rate.proof[0] ? [...rate.proof, "new messages, predicted first"] : rate.first[0] ? [...rate.first, "first tries"] : [rate.again[0], rate.again[1], "follow-up takes"];

  // A note may say that a fault is the same as another. Notes can point on, but not in a circle.
  function leads(key, notes) { const seen = new Set(); while (notes[key]?.same && !seen.has(key)) { seen.add(key); key = notes[key].same; } return key; }

  // One entry for each fault, however many runs found it. `notes` is what people decided.
  function faults(rows, notes = {}) {
    const groups = new Map();
    for (const row of rows) for (const one of row.faults) {
      const key = leads(one.key, notes), group = groups.get(key) || { key, all: [], runs: new Map(), rate: { first: [0, 0], again: [0, 0], proof: [0, 0] }, elsewhere: 0, warned: [0, 0] };
      group.all.push({ ...one, run: row });
      group.runs.set(row.id, row);
      group.warned = group.warned.map((value, n) => value + (one.warned?.[n] || 0));
      groups.set(key, group);
    }
    return [...groups.values()].map(group => {
      const same = group.all.filter(one => one.key === group.key), voice = same.filter(one => one.kind === "voice"), own = voice.length ? voice : same, main = own.length ? own : group.all, best = [...main].sort((a, b) => LEVEL[b.state] - LEVEL[a.state] || b.run.created - a.run.created)[0], note = notes[group.key] || {};
      for (const one of main) { add(group.rate, one.rate); group.elsewhere += one.elsewhere || 0; }      // checks of another kind, joined by a note, are not added to a rate of takes
      const states = group.all.map(one => one.state), blamed = states.every(state => state === "listener"), lines = pick => unique(group.all.flatMap(pick));
      let level = blamed ? "listener" : best.state;
      if (["lead", "once"].includes(level) && group.runs.size > 1 && best.severity !== "low") level = group.runs.size > 2 || level === "lead" ? "strong" : "lead";      // it came back in another run
      const dates = [...group.runs.values()].map(row => row.created).sort((a, b) => a - b), samples = [...main].filter(one => one.sample).sort((a, b) => LEVEL[b.state] - LEVEL[a.state] || b.run.created - a.run.created);
      const state = note.state === "mistake" || (blamed && !note.state) ? "mistake" : level, [bad, of, unit] = rateOf(group.rate);
      // What puts a fault first: how sure we are, how much harm it does, and how many runs and languages it came up in
      const worth = LEVEL[level] * 6 + (SERIOUS.test(best.check) ? 5 : 0) + ({ critical: 4, high: 3, medium: 1 }[best.severity] || 0) + Math.min(3, group.runs.size) + Math.min(4, (lines(one => one.languages).length - 1) / 2 || 0) + (of ? 2 * bad / of : 0) + (note.state === "real" ? 6 : 0) + (Number(note.rank) || 0) * 100;
      return { key: group.key, kind: best.kind, check: best.check, title: note.title || best.title, asks: best.asks || "", rule: Boolean(best.rule), state, level, worth, note, checked: Boolean(note.state), names: Object.assign({}, ...[...group.runs.values()].map(row => row.names)), rate: group.rate, bad, of, unit: best.kind === "service" ? "checks" : unit, elsewhere: group.elsewhere, where: lines(one => one.where), languages: lines(one => one.languages).sort(), styles: lines(one => one.styles), speakers: lines(one => one.speakers), voices: lines(one => [one.run.voice]),
        checks: group.all.reduce((sum, one) => { for (const [name, n] of Object.entries(one.checks || {})) count(sum, name, n); return sum; }, {}), tests: lines(one => one.tests || []), warned: group.warned, ears: main.every(one => one.ears), severity: best.severity || "", says: best.says, exam: best.exam, grade: best.grade, facts: best.facts || [], shortest: best.shortest, fix: note.fix || best.fix || "",
        got: ["again", "cause", "predicted", "heard"].reduce((sum, name) => ({ ...sum, [name]: group.all.some(one => one.got?.[name]) || (name === "again" && group.runs.size > 1) }), {}), ids: lines(one => one.ids).slice(0, 12), runs: [...group.runs.values()].sort((a, b) => b.created - a.created), first: dates[0], last: dates.at(-1),
        proof: rows.filter(row => group.runs.has(row.id)).flatMap(row => row.proofs.filter(proof => proof.says && proof.says === best.says && proof.check === best.check)), sample: samples[0]?.sample || null, from: samples[0]?.run || best.run };
    }).sort((a, b) => b.worth - a.worth || b.last - a.last);
  }

  // Wrong of tried, for each kind of test in each language
  function map(rows, only = "") {
    const table = new Map(), languages = {}, names = {};
    for (const row of rows) for (const [kind, language, , , bad, of, unsure] of row.cells) {
      if (only && language !== only) continue;
      const line = table.get(kind) || {}, cell = line[language] ||= [0, 0, 0];
      [bad, of, unsure].forEach((value, n) => { cell[n] += value || 0; });
      table.set(kind, line);
      names[kind] = row.names?.[kind] || kind;
      count(languages, language, of);
    }
    const lines = [...table].map(([kind, cells]) => ({ kind, name: names[kind], cells, bad: Object.values(cells).reduce((sum, cell) => sum + cell[0], 0), of: Object.values(cells).reduce((sum, cell) => sum + cell[1], 0) }));
    return { lines: lines.sort((a, b) => b.bad / b.of - a.bad / a.of || b.of - a.of), languages: Object.keys(languages).sort((a, b) => languages[b] - languages[a] || a.localeCompare(b)) };
  }
  // Wrong of tried by "kind", "language", "style" or "speaker"
  const BY = { kind: 0, language: 1, style: 2, speaker: 3 };
  function by(rows, name, only = "") {
    const out = {};
    for (const row of rows) for (const cell of row.cells) { const label = cell[BY[name]]; if (!label || (only && cell[1] !== only)) continue; const pair = out[label] ||= [0, 0]; pair[0] += cell[4]; pair[1] += cell[5]; }
    return out;
  }
  function symptoms(rows, only = "") { const out = {}; for (const row of rows) for (const [flag, language, times] of row.flags) if (!only || language === only) count(out, flag, times); return out; }
  // Plain tables of numbers, such as costs, added up
  function sum(rows, name) { const out = {}; for (const row of rows) for (const [label, value] of Object.entries(row[name] || {})) if (typeof value === "number") count(out, label, value); return out; }
  const total = (rows, pick) => rows.reduce((sum, row) => sum + (pick(row) || 0), 0);
  function mistakes(rows) {
    const groups = new Map();
    for (const row of rows) for (const one of row.mistakes) { const key = `${one.what}|${one.why}`, group = groups.get(key) || { what: one.what, why: one.why, asks: one.asks || "", runs: new Set(), clips: 0, times: 0 }; group.runs.add(row.id); group.clips += one.clips || 0; group.times += 1; groups.set(key, group); }
    return [...groups.values()].map(group => ({ ...group, runs: group.runs.size })).sort((a, b) => b.clips - a.clips || b.times - a.times);
  }

  // A result that was measured outside the app, from a file. It may come from anyone, so only the right shape is taken. null when it is something else.
  function result(data) {
    const say = (value, most) => typeof value === "string" ? value.trim().slice(0, most) : "", whole = value => Number.isInteger(value) && value >= 0 && value < 1e6;
    if (data?.offscript !== "result" || data.version !== 1 || !say(data.title, 160) || !["proven", "strong", "lead"].includes(data.state) || !whole(data.bad) || !whole(data.of) || !data.of || data.bad > data.of) return null;
    const pairs = Array.isArray(data.facts) ? data.facts : data.facts === undefined ? [] : null;
    if (!pairs || !pairs.every(row => Array.isArray(row) && row.length === 2 && say(row[0], 60) && say(row[1], LONGEST))) return null;
    return { offscript: "result", version: 1, title: say(data.title, 160), state: data.state, bad: data.bad, of: data.of, unit: say(data.unit, 60) || "clips", voice: say(data.voice, 80), languages: (Array.isArray(data.languages) ? data.languages : []).map(name => say(name, 40)).filter(Boolean).slice(0, 12),
      facts: pairs.slice(0, 20).map(([label, value]) => [say(label, 60), say(value, LONGEST)]), ids: (Array.isArray(data.ids) ? data.ids : []).map(id => say(id, 80)).filter(Boolean).slice(0, 12), requests: (Array.isArray(data.requests) ? data.requests : []).filter(one => one && typeof one === "object" && JSON.stringify(one).length < 1500).slice(0, 4) };
  }

  // Examples are most of a row. The index keeps those of the best few runs for each fault, so it hardly grows with more runs.
  function lighten(rows) {
    const best = new Map();
    for (const row of rows) for (const one of row.faults) best.set(one.key, [...(best.get(one.key) || []), { row: row.id, level: LEVEL[one.state], at: row.created }]);
    for (const [key, list] of best) best.set(key, new Set(list.sort((a, b) => b.level - a.level || b.at - a.at).slice(0, SAMPLES).map(one => one.row)));
    return rows.map(row => ({ ...row, faults: row.faults.map(one => best.get(one.key).has(row.id) ? one : { ...one, sample: null }) }));
  }

  // Mistakes the run heard but never settled: {once: heard and not repeated, back: came back when repeated, gone: did not come back}, in kinds of test.
  function loose(cases) {
    const heard = new Map(), out = { clips: 0, once: 0, back: 0, gone: 0 }, key = (test, check) => `${kindOf(test.point || {})}|${check}`;
    for (const test of cases.filter(test => test.stage === "look")) for (const clip of test.clips.filter(wrong)) for (const check of new Set(flagsOf(clip).map(symptom))) {
      const row = heard.get(key(test, check)) || new Set();
      heard.set(key(test, check), row.add(clip.clip));
    }
    const again = new Map(), once = new Set();
    for (const test of cases.filter(test => test.stage === "again")) { const at = key(test, test.check); again.set(at, again.get(at) || test.clips.some(clip => flagsOf(clip).map(symptom).includes(test.check))); }
    for (const [at, clips] of heard) again.has(at) ? out[again.get(at) ? "back" : "gone"]++ : clips.forEach(clip => once.add(clip));
    return { ...out, clips: once.size, once: new Set([...heard.keys()].filter(at => !again.has(at)).map(at => at.split("|")[0])).size };
  }
  // The same in words, or "" when there is nothing to say.
  function looseWords(cases) {
    const { clips, back } = loose(cases), many = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
    return [clips && `Heard ${many(clips, "mistake")}, not repeated yet, so we cannot say if ${clips === 1 ? "it is" : "they are"} real.`,
      back && `${many(back, "mistake")} came back when repeated, but the run ended before ${back === 1 ? "it was" : "they were"} explained.`].filter(Boolean).join(" ");
  }

  return { result, loose, looseWords, VERSION, make, faults, map, by, symptoms, languageOf, sum, total, mistakes, range, middle, lighten, audit, wrong, slug, LEVEL };
})();
