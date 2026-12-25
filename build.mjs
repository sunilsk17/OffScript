// Copies only what the web page needs into public/. There is nothing to compile.
import { cpSync, mkdirSync, rmSync } from "node:fs";

rmSync("public", { recursive: true, force: true });
mkdirSync("public");
for (const item of ["index.html", "tools.html", "listen.html", "live", "lines", "offscript"]) {
  cpSync(item, `public/${item}`, { recursive: true, filter: path => !path.includes("__pycache__") });
}
console.log("The site is in public/");
