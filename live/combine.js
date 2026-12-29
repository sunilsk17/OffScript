// One report for Sarvam from every real run in the Evidence Library. The same fault found in several runs is one finding.
const Combine = (() => {
  const GRADES = { A: "every check agrees", B: "most checks agree", C: "a lead only", older: "an older voice does it too", none: "not cross-examined" };
  const BEST = ["A", "B", "none", "C", "older"], SERIOUS = /^fact:|not$|lost on a phone line|changed the tone|switched off/;
  const of = (run, kind) => run.events.filter(event => event.kind === kind), start = run => of(run, "start")[0] || {};
  const mean = pairs => pairs.reduce(([bad, all], [b, a]) => [bad + b, all + a], [0, 0]);
  const cell = text => String(text ?? "").replace(/\|/g, "/").replace(/\s+/g, " ");
  const table = (head, rows) => [`| ${head.join(" | ")} |`, `|${head.map(() => "---").join("|")}|`, ...rows.map(row => `| ${row.map(cell).join(" | ")} |`), ""];

  // Where the true rate probably lies, 95 times out of 100. Few takes give a wide range.
  function range(bad, all) {
    if (!all) return "";
    const z = 1.96, p = bad / all, mid = (p + z * z / (2 * all)) / (1 + z * z / all), side = z * Math.sqrt(p * (1 - p) / all + z * z / (4 * all * all)) / (1 + z * z / all);
    return `${Math.round(Math.max(0, mid - side) * 100)} to ${Math.round(Math.min(1, mid + side) * 100)}%`;
  }

  // The same fault with the same cause is one finding, whichever language or run it came from.
  function key(one) {
    const { language, ...when } = one.entry?.when || {};
    return `${start(one.run).model}|${fault(one.check)}|${one.entry?.held ? JSON.stringify(Object.entries(when).sort()) : "open"}`;
  }
  function group(runs) {
    const groups = new Map();
    for (const one of runs.flatMap(Insight.found)) {
      const id = key(one), row = groups.get(id) || { check: one.check, held: Boolean(one.entry?.held), voice: true, all: [], languages: new Set(), exams: [] };
      row.voice = !one.unit && !one.confirmed;
      row.all.push(one);
      for (const code of one.entry?.when?.language || []) row.languages.add(about.languages[code] || code);
      if (!one.entry?.when?.language) row.languages.add(start(one.run).language);
      if (one.exam) row.exams.push(one.exam);
      groups.set(id, row);
    }
    return [...groups.values()].map(row => {
      const [failed, of_] = mean(row.all.map(one => [one.failed, one.of])), votes = row.exams.reduce((sum, exam) => ({ ...sum, [exam.grade]: (sum[exam.grade] || 0) + 1 }), {});
      // The grade most runs gave. When two are level, the more careful one.
      const grade = Object.entries(votes).sort((a, b) => b[1] - a[1] || BEST.indexOf(b[0]) - BEST.indexOf(a[0]))[0]?.[0] || "none";
      const runs = new Set(row.all.map(one => one.run.id)).size;
      const worth = (row.held ? 4 : 0) + (5 - BEST.indexOf(grade)) + (SERIOUS.test(row.check) ? 3 : 0) + Math.min(3, runs) + (of_ ? 2 * failed / of_ : 0);
      return { ...row, failed, of: of_, grade, runs, worth };
    }).sort((a, b) => b.worth - a.worth);
  }

  function one(row, number) {
    const best = row.all.find(item => item.entry?.held && item.bad.length) || row.all.find(item => item.bad.length) || row.all[0], clip = best.bad[0]?.clip, entry = best.entry, out = [];
    out.push(`### ${number}. ${fault(row.check)}`, "", `- **${entry ? "When" : "What"}:** ${cap(best.cause.replace("It happens with ", ""))}`, ...(row.of ? [`- **How often:** ${row.failed} of ${row.of} ${best.unit || "takes"}${row.voice ? `. The true rate is probably ${range(row.failed, row.of)}` : ""}`] : []),
      `- **Seen in:** ${many(row.runs, "run")}, ${[...row.languages].filter(Boolean).join(", ")}`, `- **Grade:** ${row.grade === "none" ? "" : row.grade.length === 1 ? `${row.grade}, ` : ""}${GRADES[row.grade]}`);
    if (row.exams[0]?.says) out.push(`- **Cross-examined:** ${row.exams[0].says}`);
    if (entry) out.push(`- **Predicted before recording:** ${entry.right} of ${entry.of} new messages went as we had sealed`);
    if (entry?.shortest) out.push(`- **Shortest text that still fails:** ${entry.shortest.text} (${entry.shortest.failed} of ${entry.shortest.takes} takes)`);
    out.push(`- **Suggestion:** ${best.fix || Insight.advice(row.check)}`);
    const ids = [...new Set(row.all.flatMap(item => item.bad.map(take => take.clip.request_id)))].filter(Boolean);
    if (ids.length) out.push(`- **Request IDs:** ${ids.slice(0, 8).join(", ")}${ids.length > 8 ? `, and ${ids.length - 8} more` : ""}`);
    if (clip) out.push("", `Message: ${clip.text}`, ...(clip.english ? [`Meaning: ${clip.english}`] : []), `Saaras heard: ${clip.heard || "nothing"}`, ...(clip.mirror ? [`The usual way of writing it: ${clip.mirror.text}`, `Heard then: ${clip.mirror.heard}`] : []), "", "```json", JSON.stringify(clip.steps?.speak?.request || { text: clip.sent }, null, 2), "```");
    return [...out, ""];
  }

  // First tries only, because follow-up takes were chosen for looking wrong.
  function map(runs) {
    const rows = {}, languages = new Set();
    for (const run of runs) for (const test of of(run, "case")) {
      if (test.stage !== "look") continue;
      const language = test.point.language ? about.languages[test.point.language] || test.point.language : start(run).language, name = `${GOALS[start(run).goal]}: ${spokenAs(test.point)}`;
      languages.add(language);
      const here = ((rows[name] ||= {})[language] ||= [0, 0]);
      here[0] += test.clips.filter(item => item.bad).length;
      here[1] += test.clips.length;
    }
    return { rows, languages: [...languages].sort() };
  }

  function write(runs) {
    runs = runs.filter(run => start(run).live && of(run, "case").length + of(run, "check").length);
    if (!runs.length) return "There are no real runs to report on yet.";
    const groups = group(runs), strong = groups.filter(row => ["A", "B"].includes(row.grade) || (row.held && row.grade === "none") || !row.voice), weak = groups.filter(row => !strong.includes(row)), cover = map(runs), out = [];
    const clips = runs.reduce((sum, run) => sum + run.events.reduce((most, event) => Math.max(most, event.made || 0), 0), 0), days = runs.map(run => new Date(run.created)).sort((a, b) => a - b), models = [...new Set(runs.map(run => modelName(start(run).model)))];
    const proofs = runs.flatMap(run => of(run, "remember").map(event => event.entry)), [right, sealed] = mean(proofs.map(entry => [entry.right, entry.of])), blamed = runs.flatMap(run => of(run, "examined")).filter(row => row.grade === "listener");
    out.push(`# Product feedback: ${models.join(" and ")}`, "", `Made with OffScript from ${many(runs.length, "real run")}: ${clips} clips in ${many(cover.languages.length, "language")}, ${days[0].toLocaleDateString()} to ${days.at(-1).toLocaleDateString()}.`, "");
    out.push("## In short", "", ...(strong.length ? strong.slice(0, 5).map((row, n) => `${n + 1}. **${fault(row.check)}.** ${cap(row.all[0].cause)} ${row.of ? `${row.failed} of ${row.of}. ` : ""}Grade: ${GRADES[row.grade]}.`) : ["No fault has passed our checks yet. The leads below need more takes."]), "");
    out.push("**These are machine results from the stored runs.** The bugs that native speakers checked by ear are on the [Voice bugs](https://sunilsk17.github.io/OffScript/voice-bugs/) page. Each result here came back in new takes, and was cross-examined with an older voice, Saaras in two modes, and Dictate. Those listeners may share a weakness.", "");
    if (strong.length) out.push("## Findings", "", ...strong.flatMap((row, n) => one(row, n + 1)));
    if (weak.length) out.push("## Leads, not proven", "", ...table(["What", "When", "How often", "Grade"], weak.map(row => [fault(row.check), row.all[0].cause, row.of ? `${row.failed} of ${row.of}` : "", GRADES[row.grade]])));
    const strain = runs.flatMap(run => { const last = run.events.filter(event => event.strain).at(-1)?.strain; return last ? Object.entries(last).filter(([, [takes]]) => takes).map(([style, [takes, steps, all]]) => [start(run).language, styleName(style), `${steps} of ${all} steps`, takes]) : []; });
    if (strain.length) out.push("## How much noise it takes to lose an amount", "", "Every take here was right in full quality. More steps is better, and the first step is a clean phone line.", "", ...table(["Language", "Style", "Half of the takes survive", "Takes"], strain));
    const names = Object.keys(cover.rows).sort();
    if (names.length) out.push("## Everything we tried", "", "Wrong of all first tries. A dash means not tried.", "", ...table(["Test", ...cover.languages], names.map(name => [name, ...cover.languages.map(code => cover.rows[name][code]?.join(" of ") || "-")])));
    const good = names.map(name => [name, ...mean(Object.values(cover.rows[name]))]).filter(([, bad, all]) => !bad && all >= 8);
    if (good.length) out.push("## What held up", "", ...good.map(([name, , all]) => `- ${name}: right in all ${all} first tries`), "");
    out.push("## About the listeners", "", ...(blamed.length ? [`${many(blamed.length, "suspicion")} turned out to be the listener's mistake, because an older voice was heard wrong too:`, "", ...blamed.slice(0, 12).map(row => `- ${fault(row.check)}, with: ${spokenAs(row.point).toLowerCase()}`)] : ["No suspicion turned out to be the listener's mistake."]), "");
    const every = runs.flatMap(run => of(run, "case")).flatMap(test => test.clips), cleared = every.filter(clip => !clip.bad && clip.overruled?.length).length;
    if (cleared) out.push(`One listener alone heard a mistake in ${many(cleared, "clip")} that two others heard correctly. We do not count those.`, "");
    const ears = runs.flatMap(run => of(run, "hearing")), tested = [...new Set(ears.map(row => row.name))].sort();
    if (tested.length) {
      const sum = (name, pick) => mean(ears.filter(row => row.name === name).map(pick)), kinds = Object.entries(ears[0].rows);
      out.push("## How well our own listeners hear", "", "An older voice said short messages with a mistake we had planted, and the same messages without it. A language where we caught few can hide faults, so passing there means less.", "",
        ...table(["Language", ...kinds.map(([, row]) => row.says), "Clean clips we accused"], tested.map(name => [name, ...kinds.map(([kind]) => sum(name, row => [row.rows[kind]?.caught || 0, row.rows[kind]?.of || 0]).join(" of ")), sum(name, row => [row.accused, row.right]).join(" of ")])));
    }
    if (sealed) out.push("## How good our predictions were", "", `We sealed ${sealed} predictions before recording, and ${right} came true. ${proofs.filter(entry => entry.held).length} of ${proofs.length} causes held.`, "");
    out.push("## What this does not show", "", "- Rare faults are easy to miss, and a rate from few takes is rough.", "- Test messages were written by Sarvam 105B or by us, and a native speaker has not approved them all.", "- The runs were not random samples of real use.", "", "Every clip, request and answer is in the Evidence Library, so any finding here can be opened and run again.", "");
    return out.join("\n");
  }
  return { write, group, range };
})();
