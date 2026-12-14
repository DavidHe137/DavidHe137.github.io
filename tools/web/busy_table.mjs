// Brigade busy/idle table (SPEC §24b). Loads /kitchen.html headless, reads director.schedule and reports, per rat:
// busy %, idle % (static idle clips), longest static stretch, gaps > fill threshold, plus "busy rats per 10 s".
// Usage: node tools/web/busy_table.mjs [--out docs/shots/director/busy.json] [--md docs/shots/director/busy.md] [--quality low]
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const opt = { out: "", md: "", quality: "low", extra: "", timeout: 900000 };
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i += 2) opt[a[i].replace(/^--/, "")] = a[i + 1];
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary", ".hdr": "application/octet-stream", ".ktx2": "image/ktx2", ".wasm": "application/wasm" };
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
const page = await browser.newPage({ viewport: { width: 640, height: 400 } });
const warnings = [];
page.on("console", (m) => { const t = m.text(); if (/\[director\]/.test(t)) warnings.push(t.slice(0, 300)); });
page.on("pageerror", (e) => warnings.push("pageerror: " + e.message));
await page.goto(`${base}/kitchen.html?t=1&quality=${opt.quality}&nointro=1&dynres=0&post=0${opt.extra}`, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: opt.timeout, polling: 500 });
const res = await page.evaluate(() => {
	const d = window.__engine.director, S = d.schedule.segments;
	const out = {};
	for (const id of Object.keys(S)) out[id] = S[id].map((s) => [s.kind, s.clip, +s.t0.toFixed(2), +s.t1.toFixed(2), s.fill || null]);
	return { cycle: d.duration, res: out, tasks: d.schedule.tasks };
});
await browser.close(); server.close();
// static = a rat standing still with nothing legible going on
const STATIC = new Set(["fours_idle", "idle", "reared_idle", "idle_breathe"]);
const FILL = 6, MAXSTATIC = 20;
const rows = [], C = res.cycle;
for (const [id, segs] of Object.entries(res.res)) {
	let stat = 0, longest = 0, run = 0, gaps = 0, lastEnd = 0, work = 0, fill = 0;
	for (const [kind, clip, t0, t1, isFill] of segs) {
		const isStatic = kind === "idle" || STATIC.has(clip);
		if (isFill) fill += t1 - t0; else if (!isStatic) work += t1 - t0;
		if (isStatic) { run += t1 - t0; stat += t1 - t0; } else { if (run > FILL) gaps++; longest = Math.max(longest, run); run = 0; }
		lastEnd = t1;
	}
	if (lastEnd < C) { run += C - lastEnd; stat += C - lastEnd; }
	if (run > FILL) gaps++;
	longest = Math.max(longest, run);
	rows.push({ id, workPct: +(100 * work / C).toFixed(1), fillPct: +(100 * fill / C).toFixed(1), busyPct: +(100 * (1 - stat / C)).toFixed(1), staticPct: +(100 * stat / C).toFixed(1), longestStatic: +longest.toFixed(1), staticGapsOver6s: gaps });
}
// busy rats per 10 s window
const timeline = [];
for (let t = 0; t < C; t += 10) {
	let busy = 0;
	for (const segs of Object.values(res.res)) {
		const s = segs.find((x) => x[2] <= t + 5 && x[3] > t + 5);
		if (s && !(s[0] === "idle" || STATIC.has(s[1]))) busy++;
	}
	timeline.push(busy);
}
const n = rows.length;
const summary = { cycle: C, avgWorkPct: +(rows.reduce((s, r) => s + r.workPct, 0) / rows.length).toFixed(1), tasks: Object.fromEntries(Object.entries(res.tasks || {}).map(([k, v]) => [k, +(+v).toFixed(1)])), rats: n, avgBusyPct: +(rows.reduce((s, r) => s + r.busyPct, 0) / n).toFixed(1), maxLongestStatic: Math.max(...rows.map((r) => r.longestStatic)), ratsOverLimit: rows.filter((r) => r.longestStatic > MAXSTATIC).map((r) => r.id), minBusyAtOnce: Math.min(...timeline), avgBusyAtOnce: +(timeline.reduce((s, x) => s + x, 0) / timeline.length).toFixed(1), directorWarnings: [...new Set(warnings)] };
console.log(JSON.stringify(summary, null, 1));
console.table(rows);
if (opt.out) { fs.mkdirSync(path.dirname(opt.out), { recursive: true }); fs.writeFileSync(opt.out, JSON.stringify({ summary, rows, timeline, res: res.res })); }
if (opt.md) {
	const md = [`# Brigade busy/idle table`, ``, `cycle ${C} s, ${n} rats; static = idle segments or ${[...STATIC].join("/")}.`, ``, `avg busy ${summary.avgBusyPct}% | longest static stretch ${summary.maxLongestStatic} s | busy rats at once: min ${summary.minBusyAtOnce}, avg ${summary.avgBusyAtOnce} of ${n}`, ``, `| rat | work % (recipe acts, walks) | fill % (watch/rear/sniff beats) | moving % (not a static clip) | static % | longest static (s) | static runs > ${FILL} s |`, `|---|---|---|---|---|---|---|`, ...rows.map((r) => `| ${r.id} | ${r.workPct} | ${r.fillPct} | ${r.busyPct} | ${r.staticPct} | ${r.longestStatic} | ${r.staticGapsOver6s} |`), ``, `busy rats per 10 s window: ${timeline.join(" ")}`, ``];
	fs.mkdirSync(path.dirname(opt.md), { recursive: true }); fs.writeFileSync(opt.md, md.join("\n"));
}
