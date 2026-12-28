// The Settings page. Choices are kept in this browser only. Keys last for this tab unless you tick "remember".
const Config = (() => {
  const CONFIG = "offscript-config", KEYS = "offscript-keys";
  const FIELDS = ["voice", "limit", "rounds", "vault"], CHOICES = ["language", "speaker", "scene", "mode", "tests", "hidden"], SECRETS = ["key", "key2", "ideas", "vaultkey", "teamcode"];
  const read = (box, name) => { try { return JSON.parse(box.getItem(name)); } catch { return null; } };
  const write = (box, name, value) => { try { box.setItem(name, JSON.stringify(value)); } catch { /* storage may be off */ } };
  const saved = () => read(localStorage, CONFIG) || {};
  const form = () => $("start").elements;
  const remembered = () => Boolean(saved().remember);

  function keep() {
    const f = form(), data = { ...saved(), remember: $("cfg-remember").checked, owner: f.owner.checked, autostore: f.autostore.checked };
    for (const name of FIELDS) data[name] = f[name].value;
    for (const name of CHOICES) data[name] = f[name]?.value ?? data[name];
    if (about.languages) data.without = Object.keys(about.languages).filter(code => !swept().includes(code));      // left out when every idea runs in all languages
    write(localStorage, CONFIG, data);
    const secrets = Object.fromEntries(SECRETS.map(name => [name, f[name].value.trim()]));
    try { sessionStorage.removeItem(KEYS); localStorage.removeItem(KEYS); } catch { /* ignore */ }
    write(data.remember ? localStorage : sessionStorage, KEYS, secrets);
    status();
    const note = $("cfg-saved");
    if (note) note.textContent = `✓ Saved ${new Date().toLocaleTimeString()}. Keys ${data.remember ? "are remembered on this device" : "last until this tab closes"}.`;
  }

  function status() {
    for (const node of document.querySelectorAll(".keystate")) {
      const has = Boolean(form()[node.dataset.key].value.trim());
      node.textContent = has ? "✓ added" : "not added";
      node.className = "keystate " + (has ? "yes" : "no");
    }
    const f = form(), live = isReal(), o = Hypotheses.options();
    $("vault-see").hidden = !Vault.canStore();
    $("cfg-testmode").value = f.mode.value;
    const keys = !f.key.value.trim() && Server.may().team ? "from our server, DeepSeek included" : [["Sarvam", "key"], ["second", "key2"], [f.ideas.value.trim() || !f.key.value.trim() ? "DeepSeek" : "DeepSeek via Sarvam", "ideas"]].map(([label, name]) => `${label} ${f[name].value.trim() || (name === "ideas" && f.key.value.trim()) ? "✓" : "–"}`).join(", ");
    const id = voiceSettings().match(/^\s*model\s*=\s*"([^"]+)"/m)?.[1], model = id ? modelName(id) : "";
    $("using").replaceChildren("Using: ", make("b", { textContent: isHouse() ? "Real voice, on us" : live ? "Real Sarvam models" : "Simulation" }), `${model ? ", " + model : ""}, limit ₹${f.limit.value}, keys ${keys}, scout ${o.mode}. `, make("a", { href: "#settings", textContent: "Change in Settings" }));
  }

  // Restore everything that does not need the language and scene chips.
  function init() {
    const data = saved(), f = form();
    // We test v4 Pro now. A browser that still holds the old Flash settings starts from the new ones.
    if (/^\s*model\s*=\s*"bulbul:v4-flash"/m.test(data.voice || "")) { delete data.voice; write(localStorage, CONFIG, data); f.voice.value = f.voice.defaultValue; }
    // "Every language" was a kind of test of its own. Now every kind can run in all languages.
    if (data.goal === "sweep") data.language = "every";
    // There are no kinds of test any more, and a test uses the real model unless the simulation is picked. What an older page kept does not count as picking it.
    if (!data.whole) { delete data.goal; if (data.mode === "sim") delete data.mode; data.whole = true; write(localStorage, CONFIG, data); }
    // The limit was ₹10 unless somebody changed it. A test has nine parts now, so it starts at ₹20.
    if (!data.twenty) { if (String(data.limit) === "10") delete data.limit; data.twenty = true; write(localStorage, CONFIG, data); }
    for (const name of FIELDS) if (data[name] !== undefined && data[name] !== "") f[name].value = data[name];
    if (data.owner !== undefined) f.owner.checked = Boolean(data.owner);
    $("cfg-remember").checked = Boolean(data.remember);
    f.autostore.checked = Boolean(data.autostore);
    const secrets = read(data.remember ? localStorage : sessionStorage, KEYS) || {};
    for (const name of SECRETS) if (secrets[name]) f[name].value = secrets[name];
    const o = Hypotheses.options();
    $("cfg-mode").value = o.mode; $("cfg-count").value = String(o.count); $("cfg-listen").checked = Boolean(o.listen);
    if (data.mode) f.mode.value = data.mode === "house" ? "live" : data.mode;      // our own voice is offered again once the server says so
    for (const name of ["tests", "hidden"]) if (data[name] !== undefined) f[name].value = data[name];
    status();
  }
  // Another tab changed something. Without this, the next change here would save this tab's old values over it, and wipe remembered keys.
  function follow(event) {
    if (event.storageArea !== localStorage || ![CONFIG, KEYS].includes(event.key)) return;
    const data = saved(), f = form(), set = (name, value) => { if (f[name] !== document.activeElement && f[name].value !== value) f[name].value = value; };
    if (event.key === CONFIG) {
      for (const name of FIELDS) if (data[name]) set(name, data[name]);
      $("cfg-remember").checked = Boolean(data.remember);
      f.autostore.checked = Boolean(data.autostore);
      f.owner.checked = Boolean(data.owner);
    } else {
      const secrets = read(localStorage, KEYS) || {};      // nothing there means another tab forgot them
      for (const name of SECRETS) set(name, secrets[name] || "");
      Server.check();
    }
    describeVoice(); setupReady();
  }
  // Language and scene chips appear once the page is ready.
  function restoreChips() {
    const data = saved(), f = form();
    if (data.without) tickLanguages(Object.keys(about.languages).filter(code => !data.without.includes(code)));
    for (const name of ["language", "scene"]) if (data[name] && [...document.querySelectorAll(`input[name=${name}]`)].some(node => node.value === data[name])) f[name].value = data[name];
    status();
  }

  const hasVoice = () => Boolean(saved().voice);
  function backup() {
    const data = { ...saved() };
    delete data.remember;
    delete data.autostore;      // agreed to once on each device
    return { app: "offscript-settings", version: 1, settings: data, scout: Hypotheses.options() };
  }
  function bring(event) {
    const [file] = event.target.files;
    event.target.value = "";
    if (!file) return;
    file.text().then(text => {
      let data;
      try { data = JSON.parse(text); } catch { data = null; }
      if (data?.app !== "offscript-settings" || typeof data.settings !== "object") return problem("cfg-problem", "That is not a settings file. Use one made with Export settings.");
      problem("cfg-problem");
      write(localStorage, CONFIG, { ...saved(), ...data.settings });
      if (data.scout) Hypotheses.setOption(data.scout);
      init(); restoreChips(); keep(); setupReady();
    });
  }
  function reset() {
    if (!confirm("Reset every setting? Your runs, queue and results are kept.")) return;
    try { localStorage.removeItem(CONFIG); localStorage.removeItem(KEYS); sessionStorage.removeItem(KEYS); } catch { /* ignore */ }
    location.hash = "new";
    location.reload();
  }
  function forget() {
    for (const name of SECRETS) form()[name].value = "";
    $("cfg-remember").checked = false;
    Server.leave(); Server.check();
    keep(); setupReady();
  }
  function validate() {
    const out = $("voice-check");
    if (!ready) { out.textContent = "The page is still loading."; return; }
    out.textContent = "Checking…";
    worker.postMessage({ type: "check", settings: form().voice.value, text: "Please pay five hundred rupees.", language: about.languages[form().language.value] ? form().language.value : "ta-IN" });
  }
  function checked(data) {
    $("voice-check").textContent = data.problem ? "Problem: " + data.problem : `These settings work. Model: ${modelName(data.model)}. ${data.feelings?.length ? "Feelings: " + data.feelings.join(", ") + "." : "It takes no feelings."}`;
  }

  function wire() {
    addEventListener("storage", follow);
    $("start").addEventListener("change", keep);
    // These fields belong to the form but sit outside it, so their events never pass through it.
    for (const kind of ["input", "change"]) $("view-settings").addEventListener(kind, event => { if (event.target.form === $("start")) keep(); });
    $("cfg-remember").onchange = keep;
    $("cfg-forget").onclick = forget;
    $("cfg-testmode").onchange = event => {
      const radio = [...document.querySelectorAll('#start [name="mode"]')].find(node => node.value === event.target.value);
      radio.checked = true; radio.dispatchEvent(new Event("change", { bubbles: true }));
    };
    $("cfg-save").onclick = keep;
    $("cfg-export").onclick = () => {
      const link = make("a", { href: URL.createObjectURL(new Blob([JSON.stringify(backup(), null, 2)], { type: "application/json" })), download: "offscript-settings.json" });
      link.click(); URL.revokeObjectURL(link.href);
    };
    $("cfg-import").onchange = bring;
    $("cfg-reset").onclick = reset;
    $("cfg-check").onclick = validate;
    $("vault-test").onclick = Vault.test;
    form().teamcode.addEventListener("change", () => Server.check());
    $("cfg-mode").onchange = event => { Hypotheses.setOption({ mode: event.target.value }); status(); };
    $("cfg-count").onchange = event => { Hypotheses.setOption({ count: Number(event.target.value) }); event.target.value = Hypotheses.wanted(); };
    $("cfg-listen").onchange = event => Hypotheses.setOption({ listen: event.target.checked });
  }
  function show() { status(); describeVoice(); }
  return { wanted: () => saved().mode, saved, init, wire, restoreChips, hasVoice, keep, status, show, checked, remembered };
})();
