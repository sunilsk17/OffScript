// Copies only what the web page needs into public/. There is nothing to compile.
import { existsSync, cpSync, mkdirSync, rmSync } from "node:fs";

rmSync("public", { recursive: true, force: true });
mkdirSync("public");
for (const item of ["index.html", "tools.html", "listen.html", "live", "lines", "offscript", "voice-bugs", "ear_check", "demo", "voices.example.toml"]) {
  cpSync(item, `public/${item}`, { recursive: true, filter: path => !path.includes("__pycache__") });
}
// "node build.mjs --local" also adds your private voice settings. Never put that copy online.
const own = process.argv.includes("--local") && existsSync("voices.local.toml");
if (own) cpSync("voices.local.toml", "public/voices.local.toml");
// The private checks go into the same local copy. They are never part of an online build.
if (own && existsSync("private/pack.py")) { mkdirSync("public/private"); cpSync("private/pack.py", "public/private/pack.py"); }
console.log(own ? "The site is in public/, with your private voice settings. For this computer only." : "The site is in public/");
