// Keeps every run and every clip in this browser. Nothing is sent anywhere.
const Store = (() => {
  const memory = { runs: new Map(), sounds: new Map() };   // used when the browser does not allow storage
  const opened = new Promise(done => {
    let ask;
    try { ask = indexedDB.open("offscript", 1); } catch { return done(null); }
    ask.onupgradeneeded = () => { ask.result.createObjectStore("runs", { keyPath: "id" }); ask.result.createObjectStore("sounds"); };
    ask.onsuccess = () => done(ask.result);
    ask.onerror = () => done(null);
  });
  const act = async (name, mode, work) => {
    const db = await opened;
    if (!db) return null;
    return new Promise((done, fail) => {
      const deal = db.transaction(name, mode), result = work(deal.objectStore(name));
      deal.oncomplete = () => done(result?.result);
      deal.onerror = deal.onabort = () => fail(deal.error || new Error("This browser is out of space."));
    });
  };
  // Runs saved before clips carried a "not sure" reason. The same rule as doubt() in checks.py.
  const doubt = clip => {
    if (clip.bad || clip.flags?.some(flag => !flag.startsWith("tone is unclear"))) return "";
    const unclear = clip.steps?.facts?.find(fact => fact.status === "unclear");
    if (unclear) return `the ${unclear.key} is unclear`;
    if (clip.tone?.verdict === "unsure") return "the tone is unclear";
    return clip.meaning != null && clip.meaning >= 0.2 && clip.meaning < 0.5 && clip.text.split(/\s+/).length >= 4 ? "the meaning is unclear" : "";
  };
  // Runs made with a speaker the model does not have. Every request was refused for that reason, so their verdicts mean nothing.
  const misled = event => event.kind === "check" && !["skipped", "invalid"].includes(event.status) && event.evidence?.some(step => /is not compatible with model/.test(step.response?.message || ""));
  const settle = run => { for (const event of run?.events || []) if (misled(event)) { event.status = "invalid"; event.severity = ""; event.detail = "Not a valid test: the speaker in the settings does not exist on this model, so Sarvam refused the request before the check could mean anything."; if (event.judge) Object.assign(event.judge, { verdict: "not valid", reason: event.detail }); }
    for (const event of run?.events || []) for (const clip of event.kind === "case" ? event.clips : []) clip.doubt ??= doubt(clip); return run; };
  const has = async () => Boolean(await opened);
  const borrowed = new Map();      // runs from the team's store, opened to look at. They stay in memory and never mix with your own
  return {
    borrow(run, sounds, find) { borrowed.set(run.id, { run, sounds, find }); },      // find: gets one sound from the team's store when somebody wants to hear it
    isLate: (id, name) => Boolean(borrowed.get(id)?.find && !borrowed.get(id).sounds[name]),
    isBorrowed: id => borrowed.has(id),
    borrowed: () => [...borrowed.values()].map(one => settle(one.run)),
    async putRun(run) { if (borrowed.has(run.id)) return; if (!await has()) return memory.runs.set(run.id, run); return act("runs", "readwrite", s => s.put(run)); },
    async run(id) { if (borrowed.has(id)) return settle(borrowed.get(id).run); return settle(await has() ? await act("runs", "readonly", s => s.get(id)) : memory.runs.get(id)); },
    async runs() { const all = await has() ? await act("runs", "readonly", s => s.getAll()) : [...memory.runs.values()]; return all.map(settle).sort((a, b) => b.created - a.created); },
    async putSound(run, name, bytes) { if (borrowed.has(run)) { borrowed.get(run).sounds[name] = bytes; return; } if (!await has()) return memory.sounds.set(`${run}/${name}`, bytes); return act("sounds", "readwrite", s => s.put(bytes, `${run}/${name}`)); },
    async sound(run, name) { if (borrowed.has(run)) { const { sounds, find } = borrowed.get(run); if (!sounds[name] && find) { const bytes = await find(name); if (bytes) sounds[name] = bytes; } return sounds[name]; } return await has() ? act("sounds", "readonly", s => s.get(`${run}/${name}`)) : memory.sounds.get(`${run}/${name}`); },
    async drop(id) {
      if (!await has()) { memory.runs.delete(id); return; }
      await act("runs", "readwrite", s => s.delete(id));
      await act("sounds", "readwrite", s => s.delete(IDBKeyRange.bound(`${id}/`, `${id}/\uffff`)));
    },
  };
})();
