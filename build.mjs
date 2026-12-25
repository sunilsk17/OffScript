// Copies only what the web page needs into public/. There is nothing to compile.
import { existsSync, cpSync, mkdirSync, rmSync } from "node:fs";

rmSync("public", { recursive: true, force: true });
mkdirSync("public");
for (const item of ["index.html", "tools.html", "listen.html", "live", "lines", "offscript"]) {
  cpSync(item, `public/${item}`, { recursive: true, filter: path => !path.includes("__pycache__") });
}
// "node build.mjs --local" also adds your private voice settings. Never put that copy online.
const own = process.argv.includes("--local") && existsSync("voices.local.toml");
if (own) cpSync("voices.local.toml", "public/voices.local.toml");
console.log(own ? "The site is in public/, with your private voice settings. For this computer only." : "The site is in public/");
