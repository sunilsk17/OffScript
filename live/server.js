// Our own small server (server/worker.js). It holds the keys, so people can test a real voice or see the stored runs without one.
// The page only ever has a code, and the server decides what that code may do.
const Server = (() => {
  const URL_ = document.querySelector('meta[name="offscript-server"]').content.replace(/\/+$/, ""), LINK = "offscript-link", TEAM = "offscript-team";
  const NOTHING = { team: false, results: false, tests: false, store: false, limit: null };
  let may = NOTHING, asked = Promise.resolve(), turn = 0;
  const linked = () => { try { return localStorage.getItem(TEAM) || sessionStorage.getItem(LINK) || memory; } catch { return memory; } };
  let memory = "";
  const typed = () => $("start").elements.teamcode.value.trim();
  const code = () => { const text = typed() || linked(); return /^[\w-]+$/.test(text) ? text : ""; };

  // What this visitor may do. Asked when the page opens, and when a code changes.
  function check() {
    if (!URL_) return asked;
    const mine = ++turn;
    const headers = code() ? { "x-offscript-code": code() } : {}, get = () => fetch(`${URL_}/may`, { cache: "no-store", credentials: "omit", headers, signal: AbortSignal.timeout(8000) });
    asked = get().catch(get).catch(get)      // a connection that hangs is tried again, instead of telling a visitor that nothing is open
      .then(reply => reply.ok ? reply.json() : NOTHING, () => NOTHING)
      .then(found => { if (mine === turn) { may = found; draw(); } });
    return asked;
  }
  // Recent papers about a subject, found on arXiv by our server. Only the team may ask.
  async function papers(about) {
    const reply = await fetch(`${URL_}/papers?q=${encodeURIComponent(about.slice(0, 200))}`, { cache: "no-store", credentials: "omit", headers: { "x-offscript-code": code() } }), data = await reply.json().catch(() => ({}));
    if (!reply.ok || !Array.isArray(data.papers)) throw new Error(reply.status === 404 ? "the server does not have it yet" : "no answer");
    return data.papers;
  }
  function draw() {
    const f = setup();
    $("team-box").hidden = !URL_;
    $("mode-house").hidden = !may.tests;
    $("cfg-house").hidden = $("cfg-house").disabled = !may.tests;
    if (!may.tests && f.mode.value === "house") { f.mode.value = "live"; Hypotheses.refresh(); }
    $("team-state").textContent = !typed() && !may.team ? "" : may.team ? "✓ This code works. Runs can be stored, and real tests need no key." : "The server did not accept this code.";
    if (may.tests && !settled) { settled = true; if (Config.wanted() === "house" || (Config.wanted() !== "sim" && f.mode.value !== "sim" && !f.key.value.trim())) { f.mode.value = "house"; Hypotheses.refresh(); } }      // chosen before this page was reloaded, or there is no key for the real model
    $("nav-shared").hidden = !(may.results || opened);
    if (typeof about !== "undefined" && about?.hypotheses) Hypotheses.draw();      // the team may ask for more ideas
    if (typeof setupReady === "function") setupReady();
  }
  let settled = false;
  let opened = false;      // the dataset itself was made public
  // From the secret link. The code leaves the address bar at once, and lasts until this tab closes.
  function enter(text) {
    history.replaceState(null, "", "#shared");
    memory = text;
    try { sessionStorage.setItem(LINK, text); } catch { /* storage may be off */ }
    return check();
  }
  // From the team link. This browser keeps the code, and stores real runs by itself from now on.
  async function join(text) {
    history.replaceState(null, "", "#settings");
    memory = text;
    try { localStorage.setItem(TEAM, text); } catch { /* storage may be off */ }
    await check();
    if (!may.team) { leave(); $("team-box").hidden = false; $("team-state").textContent = "The server did not accept this team link. Ask for a new one."; return; }
    setup().autostore.checked = may.store;
    if (may.tests) { setup().mode.value = "house"; Hypotheses.refresh(); }      // nothing runs until someone presses Start
    Config.keep();
    $("team-box").scrollIntoView({ block: "center" });
  }
  function leave() {
    memory = "";
    try { localStorage.removeItem(TEAM); sessionStorage.removeItem(LINK); } catch { /* ignore */ }
  }
  // Do visitors without any code see the stored runs? Asked without the code, so the answer is the same for everyone.
  const isOpen = () => URL_ ? fetch(`${URL_}/may`, { cache: "no-store", credentials: "omit" }).then(async reply => reply.ok && (await reply.json()).results === true).catch(() => false) : Promise.resolve(false);
  return { isOpen,
    papers,
    check, enter, join, leave, code, url: URL_, may: () => may, ready: () => asked,
    show(open) { opened = open; draw(); },
    // Stands in for a Sarvam key. live/bridge.py sends requests with one of these to our server.
    key: () => `house|${URL_}|${code()}`,
  };
})();

// Which voice a run uses: "sim" is pretend, "live" is the visitor's own key, "house" is our key through the server.
const isHouse = () => setup().mode.value === "house";
const isReal = () => setup().mode.value !== "sim";
// What one test may spend. Our server stops a guest at the daily amount, so a guest's test is planned for no more than that.
const mostSpent = () => { const typed = Number(setup().limit.value), may = Server.may(); return isHouse() && !may.team && may.limit ? Math.min(typed, may.limit) : typed; };
const sarvamKey = (house = isHouse()) => house ? Server.key() : setup().key.value.trim();
// DeepSeek runs on a Sarvam key too, through Sarvam. So it needs no key of its own, and the team code is enough.
const ideaKey = () => setup().key.value.trim() || (Server.may().team ? Server.key() : "");
// Guests test the voice this page comes with, whatever is typed in Settings. The server refuses any other.
const voiceSettings = (house = isHouse()) => house && !Server.may().team ? setup().voice.defaultValue : setup().voice.value;
