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
  const has = async () => Boolean(await opened);
  return {
    async putRun(run) { if (!await has()) return memory.runs.set(run.id, run); return act("runs", "readwrite", s => s.put(run)); },
    async run(id) { return await has() ? act("runs", "readonly", s => s.get(id)) : memory.runs.get(id); },
    async runs() { const all = await has() ? await act("runs", "readonly", s => s.getAll()) : [...memory.runs.values()]; return all.sort((a, b) => b.created - a.created); },
    async putSound(run, name, bytes) { if (!await has()) return memory.sounds.set(`${run}/${name}`, bytes); return act("sounds", "readwrite", s => s.put(bytes, `${run}/${name}`)); },
    async sound(run, name) { return await has() ? act("sounds", "readonly", s => s.get(`${run}/${name}`)) : memory.sounds.get(`${run}/${name}`); },
    async drop(id) {
      if (!await has()) { memory.runs.delete(id); return; }
      await act("runs", "readwrite", s => s.delete(id));
      await act("sounds", "readwrite", s => s.delete(IDBKeyRange.bound(`${id}/`, `${id}/\uffff`)));
    },
  };
})();
