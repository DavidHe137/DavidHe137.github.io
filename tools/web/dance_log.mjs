// Per-rat dance log (engine dance-wiring unit): at ?song=<s>, what the choreography asks of every rat
// (label, clip, root) vs where the rat is and which clip its rig plays. Prints JSON.
// Usage: node tools/web/dance_log.mjs [--song 250] [--rats 25] [--quality low]
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const opt = { song: 250, rats: 25, quality: "low", extra: "", dump: "", timeout: 900000, w: 800, h: 500, radius: 0.026, sinkTol: 0.012, floatTol: 0.02 };
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i += 2) { const k = a[i].replace(/^--/, ""); opt[k] = isNaN(Number(a[i + 1])) ? a[i + 1] : Number(a[i + 1]); }
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary" };
const server = http.createServer((req, res) => {
	let f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname));
	if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, "index.html");
	if (!f.startsWith(root) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: opt.w, height: opt.h } });
const warnings = [], errors = [];
page.on("console", (m) => {
	const t = m.text();
	if (/\[director\]/.test(t)) warnings.push(t.slice(0, 240));
	else if (m.type() === "error" && !/Failed to load resource/.test(t)) errors.push(t.slice(0, 240));
});
page.on("pageerror", (e) => errors.push("pageerror: " + e.message));

await page.goto(`${base}/kitchen.html?t=${opt.song + 20}&song=${opt.song}&rats=${opt.rats}&quality=${opt.quality}&nointro=1&dynres=0&post=0${opt.extra}`, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true && window.__dance?.debug && window.__engine?.director, null, { timeout: opt.timeout, polling: 500 });
const r = await page.evaluate((s) => {
	const d = window.__engine.director;
	const rows = window.__dance.debug(s) || [];
	for (const x of rows) x.err = x.root && x.at ? +Math.hypot(x.root[0] - x.at[0], x.root[2] - x.at[2]).toFixed(3) : null;
	const dz = window.__engine.dance && window.__dance;
	window.__danceDump = { danceData: d.danceData(), timeline: null };
	return { song: s, dancing: d.dancing, roster: d.rats.length, danceDataRats: d.danceData().rats.length, plan: window.__dance.plan, rows };
}, opt.song);
if (opt.dump) {
	const dump = await page.evaluate(() => { const d = window.__engine.director; return { danceData: d.danceData(), timeline: window.__dance.timeline?.() ?? null }; });
	fs.writeFileSync(opt.dump, JSON.stringify(dump));
}
console.log(JSON.stringify({ ...r, warnings: [...new Set(warnings)].filter((w) => !/missing/.test(w)).slice(0, 10), errors }, null, 1));
await browser.close(); server.close();
