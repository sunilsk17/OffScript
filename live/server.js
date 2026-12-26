// Our own small server (server/worker.js). It holds the keys, so people can test a real voice or see the stored runs without one.
// The page only ever has a code, and the server decides what that code may do.
const Server = (() => {
  const URL_ = document.querySelector('meta[name="offscript-server"]').content.replace(/\/+$/, ""), LINK = "offscript-link";
  const NOTHING = { team: false, results: false, tests: false, store: false, limit: null };
  let may = NOTHING, asked = Promise.resolve(), turn = 0;
  const linked = () => { try { return sessionStorage.getItem(LINK) || ""; } catch { return memory; } };
  let memory = "";
  const typed = () => $("start").elements.teamcode.value.trim();
  const code = () => { const text = typed() || linked(); return /^[\w-]+$/.test(text) ? text : ""; };

  // What this visitor may do. Asked when the page opens, and when a code changes.
  function check() {
    if (!URL_) return asked;
    const mine = ++turn;
    asked = fetch(`${URL_}/may`, { cache: "no-store", credentials: "omit", headers: code() ? { "x-offscript-code": code() } : {} })
      .then(reply => reply.ok ? reply.json() : NOTHING, () => NOTHING)
      .then(found => { if (mine === turn) { may = found; draw(); } });
    return asked;
  }
  function draw() {
    const f = setup();
    $("team-box").hidden = !URL_;
    $("mode-house").hidden = !may.tests;
    if (!may.tests && f.mode.value === "house") { f.mode.value = "sim"; Hypotheses.refresh(); }
    $("team-state").textContent = !typed() ? "" : may.team ? "✓ This code works. Runs can be stored, and real tests need no key." : "The server did not accept this code.";
    $("nav-shared").hidden = !(may.results || opened);
    if (typeof setupReady === "function") setupReady();
  }
  let opened = false;      // the dataset itself was made public
  // From the secret link. The code leaves the address bar at once, and lasts until this tab closes.
  function enter(text) {
    history.replaceState(null, "", "#shared");
    memory = text;
    try { sessionStorage.setItem(LINK, text); } catch { /* storage may be off */ }
    return check();
  }
  return {
    check, enter, code, url: URL_, may: () => may, ready: () => asked,
    show(open) { opened = open; draw(); },
    // Stands in for a Sarvam key. live/bridge.py sends requests with one of these to our server.
    key: () => `house|${URL_}|${code()}`,
  };
})();

// Which voice a run uses: "sim" is pretend, "live" is the visitor's own key, "house" is our key through the server.
const isHouse = () => setup().mode.value === "house";
const isReal = () => setup().mode.value !== "sim";
const sarvamKey = (house = isHouse()) => house ? Server.key() : setup().key.value.trim();
// Guests test the released voice this page comes with, whatever is typed in Settings. The server refuses any other.
const voiceSettings = (house = isHouse()) => house && !Server.may().team ? setup().voice.defaultValue : setup().voice.value;
