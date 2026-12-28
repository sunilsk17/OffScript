// The small server between the page and the services. It holds the keys, so the page never does.
//
// Three kinds of caller:
//   team    sends TEAM_CODE. May test any voice, and read and add stored runs.
//   guest   sends GUEST_CODE, from the secret link. May read stored runs and test the voices below, within the limits.
//   anyone  has no code. Gets what a guest gets, but only what SHOW_RESULTS and OPEN_TESTS switch on.
//
// Nothing here logs or returns a key, a code, a text or a sound.
import { DurableObject } from "cloudflare:workers";

const SITES = ["https://sunilsk17.github.io"];
const LOCAL = /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/;      // a teammate's own computer. Still needs a code
const VOICES = ["bulbul:v4-pro", "bulbul:v4-flash", "bulbul:v3"];      // the voices guests may test. Keep in step with KNOWN in live/run.js
const MB = 1e6;

const there = key => Boolean(key) && key !== "unset";                  // a key that was removed arrives as "unset"
const on = value => String(value).toLowerCase() === "on";
const answer = (status, body, headers = {}) => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json", ...headers } });
const refuse = (status, message) => answer(status, { error: { message, by: "offscript" } });

// Compares fingerprints, so the time it takes says nothing about the code.
async function same(given, code) {
  if (!code || code.length < 16 || !given) return false;        // a short code could be guessed, so it opens nothing
  const [a, b] = await Promise.all([given, code].map(async text => new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)))));
  return a.every((byte, n) => byte === b[n]);
}

async function rights(request, env) {
  const given = request.headers.get("x-offscript-code") || "";
  if (await same(given, env.TEAM_CODE)) return { team: true, results: true, tests: true, store: true };
  const guest = await same(given, env.GUEST_CODE);
  return { team: false, results: guest || on(env.SHOW_RESULTS), tests: guest || on(env.OPEN_TESTS), store: false };
}

// What a guest may ask of Sarvam. Each gives the cost in rupees, a little high on purpose, or the reason it is refused.
// The prices are those in offscript/budget.py and voices.example.toml.
const text = value => typeof value === "string";
const GUEST = {
  "/text-to-speech": { most: 0.05 * MB, cost: body => !VOICES.includes(body.model) ? "That voice cannot be tested here." : !text(body.text) || body.text.length > 2500 ? "That text is too long." : 0.002 + body.text.length * 0.0022 },
  "/speech-to-text": { most: 4 * MB, form: true, cost: (_, bytes) => 0.002 + bytes / 48000 / 60 * 0.55 },
  "/v2/dictate": { most: 4 * MB, form: true, cost: (_, bytes) => 0.002 + bytes / 48000 / 60 * 0.55 },
  "/v2/systemone": { most: 0.1 * MB, cost: (body, bytes) => body.model === "sarvam-prism" ? 0.001 + bytes * 3e-6 : "Not available here." },
  "/v2/chat/completions": { most: 0.1 * MB, cost: (body, bytes) => body.model === "sarvam-105b" && body.max_tokens > 0 && body.max_tokens <= 2000 && !body.stream ? body.max_tokens * 3e-5 + bytes * 5e-6 : "Not available here." },
};
const TEAM = /^\/(text-to-speech(\/stream|\/pronunciation-dictionary(\/[\w.%-]+)?)?|speech-to-text|translate|v2\/dictate|v2\/systemone|v2\/chat\/completions)$/;

const keysOf = env => [env.SARVAM_API_KEY, env.SARVAM_API_KEY_2, env.SARVAM_API_KEY_3].filter(there);
let first = 0;      // the key that worked last, so an empty one is not tried every time

async function sarvam(request, env, may, path, search) {
  if (!may.tests) return refuse(403, "Testing on our credits is not open.");
  const keys = keysOf(env);
  if (!keys.length) return refuse(503, "The server has no Sarvam key yet.");
  if (may.team ? !TEAM.test(path) || !["GET", "POST", "PUT", "DELETE"].includes(request.method) : !Object.hasOwn(GUEST, path) || request.method !== "POST") return refuse(403, "Not available here.");
  const rule = may.team ? { most: 10 * MB } : GUEST[path];
  if (Number(request.headers.get("content-length")) > rule.most) return refuse(413, "That is too big.");
  let body = ["GET", "DELETE"].includes(request.method) ? undefined : await request.arrayBuffer();
  if (body?.byteLength > rule.most) return refuse(413, "That is too big.");
  let undo = async () => {};
  if (!may.team) {
    let data = {};
    if (!rule.form) { try { data = JSON.parse(new TextDecoder().decode(body)); } catch { data = null; } }
    if (!data || typeof data !== "object") return refuse(400, "That request could not be read.");
    const cost = rule.cost(data, body.byteLength);
    if (text(cost)) return refuse(403, cost);
    if (!rule.form) body = JSON.stringify(data);      // exactly what was checked, so nothing can be hidden in how it was written
    const book = env.BOOK.get(env.BOOK.idFromName("book")), who = await visitor(request, env), limits = limitsOf(env);
    const over = await book.take(who, cost, limits);
    if (over) return refuse(402, over);
    undo = () => book.give(who, cost);
  }
  const type = request.headers.get("content-type"), base = env.SARVAM_URL || "https://api.sarvam.ai";
  let reply;
  for (let n = 0; n < keys.length; n++) {
    const at = (first + n) % keys.length;
    try { reply = await fetch(base + path + search, { method: request.method, body, redirect: "manual", headers: { "api-subscription-key": keys[at], ...(type && { "Content-Type": type }) } }); }
    catch { await undo(); return refuse(502, "Sarvam did not answer."); }
    // Only an empty or refused key is passed over. "Too many requests" is not: that limit is Sarvam's to set.
    if (![401, 402].includes(reply.status)) { first = at; break; }
  }
  if (!reply.ok) await undo();
  return new Response(reply.body, { status: reply.status, headers: { "Content-Type": reply.headers.get("content-type") || "application/json" } });
}

const number = (value, otherwise) => Number.isFinite(parseFloat(value)) ? Math.max(0, parseFloat(value)) : otherwise;
const limitsOf = env => ({ visitor: number(env.VISITOR_RUPEES, 15), day: number(env.DAY_RUPEES, 150), total: number(env.TOTAL_RUPEES, 500) });
// An address is only kept as a fingerprint that cannot be turned back without a key, and only for a day.
async function visitor(request, env) {
  const bytes = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(`${env.SARVAM_API_KEY}|${request.headers.get("cf-connecting-ip") || "unknown"}`));
  return [...new Uint8Array(bytes)].slice(0, 12).map(byte => byte.toString(16).padStart(2, "0")).join("");
}

// The team's dataset, and nothing else on Hugging Face.
async function hub(request, env, may, path, search) {
  const set = env.DATASET, api = `/api/datasets/${set}`, reading = request.method === "GET";
  const known = reading && (path === api || new RegExp(`^${api}/tree/main/(runs|connection-test)$`).test(path) || (path.startsWith(`/datasets/${set}/resolve/main/`) && /^(runs|connection-test)\/[\w-]+\/[\w-]+\.json$/.test(path.slice(`/datasets/${set}/resolve/main/`.length))));
  const adding = request.method === "POST" && path === `${api}/commit/main`;
  if (!known && !adding) return refuse(403, "Not available here.");
  if (adding ? !may.store : !may.results) return refuse(403, "These results are not open yet.");
  if (!may.team && path.includes("connection-test")) return refuse(403, "Not available here.");
  if (!there(env.HF_TOKEN)) return refuse(503, "The server has no Hugging Face token yet.");
  let reply;
  try {
    reply = await fetch((env.HUB_URL || "https://huggingface.co") + path + search, { method: request.method, body: adding ? request.body : undefined, headers: { Authorization: `Bearer ${env.HF_TOKEN}`, ...(adding && { "Content-Type": "application/x-ndjson" }) } });
  } catch { return refuse(502, "Hugging Face did not answer."); }
  if (reply.status === 401) return refuse(502, "Hugging Face did not accept the server's token.");
  if (path === api && reply.ok) return answer(200, { private: (await reply.json()).private });      // the rest is nobody's business
  return new Response(reply.body, { status: reply.status, headers: { "Content-Type": reply.headers.get("content-type") || "application/json" } });
}

// Recent papers on what voices read wrongly, from arXiv's free search. Only titles and summaries. The page cannot ask arXiv itself.
const SPEECH = '(ti:"text-to-speech" OR ti:TTS OR ti:"speech synthesis" OR abs:"text-to-speech")', READING = '(abs:pronunciation OR abs:normalization OR abs:numbers OR abs:"named entities" OR abs:mispronunciation)';
const NEWEST = `${SPEECH} AND (abs:"text normalization" OR abs:mispronunciation OR abs:"pronunciation errors" OR ((ti:benchmark OR ti:evaluating OR ti:evaluation) AND ${READING}))`;
async function papers(env, may, words) {
  if (!may.team) return refuse(403, "Only the team can search for papers.");
  const asked = [...new Set(words.toLowerCase().replace(/[^a-z0-9 ]/g, " ").split(/\s+/).filter(word => word.length > 2 && !COMMON.has(word)))].slice(0, 6);
  const plain = text => (text || "").replace(/<[^>]*>/g, " ").replace(/&(lt|gt|amp|quot|#39|apos);/g, (_, name) => ({ lt: "<", gt: ">", amp: "&", quot: '"' })[name] || "'").replace(/\s+/g, " ").trim();
  const part = (entry, name) => plain(entry.match(new RegExp(`<${name}>([\\s\\S]*?)</${name}>`))?.[1]);
  const search = async (query, most) => {
    const ask = () => fetch(`${env.PAPERS_URL || "https://export.arxiv.org"}/api/query?${new URLSearchParams({ search_query: query, max_results: String(most), sortBy: "submittedDate" })}`, { cf: { cacheTtl: 86400, cacheEverything: true } }).catch(() => null);
    let reply = await ask();
    if (!reply?.ok) { await new Promise(done => setTimeout(done, 3000)); reply = await ask(); }      // arXiv asks for three seconds between requests, and sometimes refuses one
    if (!reply?.ok) throw new Error("no answer");
    return [...(await reply.text()).matchAll(/<entry>([\s\S]*?)<\/entry>/g)].map(([, entry]) => ({ id: part(entry, "id").replace(/^.*\/abs\//, "").replace(/v\d+$/, ""), title: part(entry, "title").slice(0, 160), summary: part(entry, "summary").slice(0, 1200), published: part(entry, "published").slice(0, 10) }));
  };
  let found;
  try { found = [...(asked.length ? await search(`${SPEECH} AND ${READING} AND (${asked.map(word => `abs:${word}`).join(" OR ")})`, 3) : []), ...await search(NEWEST, 6)]; } catch { return refuse(502, "arXiv did not answer."); }
  return answer(200, { papers: [...new Map(found.filter(one => /^[\w.-]+(\/\d+)?$/.test(one.id) && one.title).map(one => [one.id, one])).values()] });
}
const COMMON = new Set("the and for with from that this what are how our about into like text texts voice voices speech message messages test tests words word india indian".split(" "));

export default {
  async fetch(request, env) {
    const url = new URL(request.url), origin = request.headers.get("origin") || "";
    const cors = { "Access-Control-Allow-Origin": origin, Vary: "Origin", "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff" };
    if (!SITES.includes(origin) && !LOCAL.test(origin)) return refuse(403, "This server only works with OffScript.");
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: { ...cors, "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE", "Access-Control-Allow-Headers": "content-type, x-offscript-code", "Access-Control-Max-Age": "86400" } });
    let reply;
    try {
      const may = await rights(request, env);
      if (LOCAL.test(origin) && !request.headers.get("x-offscript-code")) reply = refuse(403, "Add a code to use this from your own computer.");
      else if (url.pathname === "/may" && request.method === "GET") reply = answer(200, { ...may, tests: may.tests && keysOf(env).length > 0, results: may.results && there(env.HF_TOKEN), store: may.store && there(env.HF_TOKEN), limit: may.team ? null : limitsOf(env).visitor });
      else if (url.pathname.startsWith("/sarvam/")) reply = await sarvam(request, env, may, url.pathname.slice(7), url.search);
      else if (url.pathname === "/papers" && request.method === "GET") reply = await papers(env, may, (url.searchParams.get("q") || "").slice(0, 200));
      else if (url.pathname.startsWith("/hub/")) reply = await hub(request, env, may, url.pathname.slice(4), url.search);
      else reply = refuse(404, "Not found.");
    } catch { reply = refuse(500, "The server had a problem."); }      // the reason could hold something private
    for (const [name, value] of Object.entries(cors)) reply.headers.set(name, value);
    return reply;
  },
};

// One book for everyone, so that two visitors at the same moment cannot both spend the last rupee.
export class Book extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    ctx.storage.sql.exec("CREATE TABLE IF NOT EXISTS spent (name TEXT PRIMARY KEY, day TEXT, rupees REAL NOT NULL)");
  }
  #today() { return new Date().toISOString().slice(0, 10); }
  #spent(name) { return this.ctx.storage.sql.exec("SELECT rupees FROM spent WHERE name = ?", name).toArray()[0]?.rupees || 0; }
  #add(who, rupees) {
    const day = this.#today();
    for (const [name, until] of [["total", null], ["day", day], [`who ${who}`, day]]) this.ctx.storage.sql.exec("INSERT INTO spent VALUES (?, ?, MAX(0, ?)) ON CONFLICT (name) DO UPDATE SET rupees = MAX(0, rupees + ?)", name, until, rupees, rupees);
  }
  // Sets the money aside before the request. Returns why not, if there is none left.
  take(who, rupees, limits) {
    this.ctx.storage.sql.exec("DELETE FROM spent WHERE day IS NOT NULL AND day != ?", this.#today());
    if (this.#spent("total") + rupees > limits.total) return "The credits set aside for visitors are used up. The simulation still works.";
    if (this.#spent("day") + rupees > limits.day) return "Today's credits for visitors are used up. Try again tomorrow, or use the simulation.";
    if (this.#spent(`who ${who}`) + rupees > limits.visitor) return "You have used today's free real tests. The simulation still works, and so does your own key.";
    this.#add(who, rupees);
    return "";
  }
  give(who, rupees) { this.#add(who, -rupees); }
}
