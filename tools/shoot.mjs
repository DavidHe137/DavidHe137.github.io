// Deterministic screenshot harness. Usage:
//   node tools/shoot.mjs "/kitchen.html?cam=default&t=3" .shots/x.png [--w 1600 --h 1000 --wait 4000 --timeout 180000]
// Serves the repo root on a free port, waits for window.__ready (or --wait ms fallback), screenshots via CDP.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const [, , urlPath = "/kitchen.html", out = ".shots/shot.png", ...rest] = process.argv;
const opt = { w: 1600, h: 1000, wait: 4000, timeout: 240000 };
for (let i = 0; i < rest.length; i += 2) opt[rest[i].replace(/^--/, "")] = Number(rest[i + 1]);

const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary", ".hdr": "application/octet-stream", ".ktx2": "image/ktx2", ".wasm": "application/wasm", ".svg": "image/svg+xml", ".woff2": "font/woff2" };
const server = http.createServer((req, res) => {
	let p = decodeURIComponent(new URL(req.url, "http://x").pathname);
	let f = path.join(root, p);
	if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, "index.html");
	if (!f.startsWith(root) || !fs.existsSync(f)) { res.writeHead(404); return res.end("404"); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const base = `http://127.0.0.1:${server.address().port}`;

const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: opt.w, height: opt.h }, deviceScaleFactor: 1 });
const errors = [];
page.on("console", (m) => { if (["error", "warning"].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text())) errors.push(`${m.type()}: ${m.text().slice(0, 300)}`); });
page.on("pageerror", (e) => errors.push(`pageerror: ${e.message}`));
const t0 = Date.now();
await page.goto(base + urlPath, { waitUntil: "load", timeout: opt.timeout });
let ready = false;
try { await page.waitForFunction(() => window.__ready === true, null, { timeout: opt.timeout, polling: 250 }); ready = true; } catch {}
await page.waitForTimeout(opt.wait);
const cdp = await page.context().newCDPSession(page);
const shot = await cdp.send("Page.captureScreenshot", { format: "png" });
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
fs.writeFileSync(out, Buffer.from(shot.data, "base64"));
const stats = await page.evaluate(() => window.__stats || null).catch(() => null);
console.log(JSON.stringify({ out, ready, ms: Date.now() - t0, stats, errors: errors.slice(0, 20) }, null, 1));
await browser.close();
server.close();
