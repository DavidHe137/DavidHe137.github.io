// Load smoothness trace (boot perf): long tasks (PerformanceObserver "longtask") from navigation to 15 s after
// window.__ready, with a mouse drag at ready + 3 s, plus the loader-veil lift time, __stats.load marks and the
// longest rAF gap after the veil lifted.
// Usage: node tools/web/load_trace.mjs ["/kitchen.html?..."] [--runs 1] [--after 15000] [--w 1280 --h 800]
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const args = process.argv.slice(2);
const urlPath = args[0] && !args[0].startsWith("--") ? args.shift() : "/kitchen.html";
const opt = { runs: 1, after: 15000, w: 1280, h: 800 };
for (let i = 0; i < args.length; i += 2) opt[args[i].replace(/^--/, "")] = Number(args[i + 1]);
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
const results = [];
for (let run = 0; run < opt.runs; run++) {
	const page = await browser.newPage({ viewport: { width: opt.w, height: opt.h } });
	const errors = [];
	page.on("pageerror", (e) => errors.push(e.message));
	await page.addInitScript(() => {
		const L = (window.__lt = { tasks: [], veil: null, ready: null, gaps: [], phaseAt: [] });
		new PerformanceObserver((l) => { for (const e of l.getEntries()) L.tasks.push([Math.round(e.startTime), Math.round(e.duration), window.__stats?.phase || "?"]); }).observe({ type: "longtask", buffered: true });
		let last = 0;
		const raf = (t) => {
			if (last && t - last > 50) L.gaps.push([Math.round(last), Math.round(t - last)]);
			last = t;
			if (L.veil === null && document.getElementById("loader")?.classList.contains("done")) L.veil = Math.round(t);
			if (L.ready === null && window.__ready) L.ready = Math.round(t);
			requestAnimationFrame(raf);
		};
		requestAnimationFrame(raf);
	});
	await page.goto(base + urlPath, { waitUntil: "load" });
	await page.waitForFunction(() => window.__ready === true, null, { timeout: 300000, polling: 100 });
	await page.waitForTimeout(3000);
	// first orbit drag
	const dragAt = await page.evaluate(() => Math.round(performance.now()));
	await page.mouse.move(opt.w / 2, opt.h / 2);
	await page.mouse.down();
	for (let i = 1; i <= 12; i++) { await page.mouse.move(opt.w / 2 + i * 14, opt.h / 2 + i * 3); await page.waitForTimeout(16); }
	await page.mouse.up();
	await page.waitForTimeout(opt.after - 3000);
	const r = await page.evaluate(() => ({ ...window.__lt, load: window.__stats?.load, focusBvhMs: window.__stats?.focusBvhMs, boot: window.__stats?.boot }));
	r.dragAt = dragAt;
	r.errors = errors;
	const afterVeil = r.tasks.filter((t) => t[0] + t[1] > r.veil);
	r.summary = {
		veil: r.veil, ready: r.ready,
		longAfterVeil: afterVeil.map((t) => t[1]),
		maxAfterVeil: Math.max(0, ...afterVeil.map((t) => t[1])),
		over100AfterVeil: afterVeil.filter((t) => t[1] > 100).length,
		afterReady: r.tasks.filter((t) => t[0] > r.ready).map((t) => `${t[0] - r.ready}+${t[1]}`),
		drag: r.tasks.filter((t) => t[0] >= r.dragAt - 5 && t[0] < r.dragAt + 1000).map((t) => t[1]),
		maxGapAfterVeil: Math.max(0, ...r.gaps.filter((g) => g[0] >= r.veil).map((g) => g[1])),
		load: r.load,
	};
	console.log(JSON.stringify(r.summary));
	if (errors.length) console.log("errors:", errors.slice(0, 5));
	results.push(r);
	await page.close();
}
fs.mkdirSync(path.join(root, ".shots"), { recursive: true });
fs.writeFileSync(path.join(root, ".shots/load_trace.json"), JSON.stringify(results, null, 1));
await browser.close();
server.close();
