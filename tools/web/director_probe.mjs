// Director probe: evaluate a function against the live director in headless /kitchen.html and print the result.
// Usage: node tools/web/director_probe.mjs "(d, e) => JSON.stringify(d.schedule.tasks)"   [env BAKE=0, LEAN=1, COLL=0]
// d = window.__engine.director, e = window.__engine. Handy checks: compiled segments (d.schedule.segments),
// object intervals (d.schedule.objects), d.setTime(t) + d.ratObjects[id].position, d.ground(x, z, y, reach).
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url); const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const server = http.createServer((req, res) => { let f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname)); if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); } res.writeHead(200, { "content-type": { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".wasm": "application/wasm" }[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(res); });
await new Promise((r) => server.listen(0, r));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 640, height: 400 } });
page.on("console", (m) => { if (/\[director\]/.test(m.text()) || (process.env.VERBOSE && m.type() === "error")) console.log("W", m.text().slice(0, 400)); });
page.on("pageerror", (e) => console.log("PAGEERROR", e.message));
const q = `t=1${process.env.CAM ? "&cam=" + process.env.CAM : ""}${process.env.RENDER ? "&render=" + process.env.RENDER : ""}${process.env.RATS ? "&rats=" + process.env.RATS : ""}&quality=low&bake=${process.env.BAKE ?? 1}${process.env.LEAN ? "&render=lean" : ""}${process.env.COLL === "0" ? "&collision=0" : ""}&nointro=1&dynres=0&post=0${process.env.Q || ""}`;
await page.goto(`http://127.0.0.1:${server.address().port}/kitchen.html?${q}`, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 900000, polling: 500 });
console.log(await page.evaluate(new Function("return (" + process.argv[2] + ")(window.__engine.director, window.__engine)")));
await browser.close(); server.close();
