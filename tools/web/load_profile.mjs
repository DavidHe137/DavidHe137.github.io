// CPU profile of the kitchen boot (boot perf): V8 sampling profile from navigation to window.__ready + --after ms,
// then the top self-time and inclusive-time functions, optionally in a window [--from, --to] (ms since navigation).
// Usage: node tools/web/load_profile.mjs ["/kitchen.html?..."] [--after 2000] [--from 0 --to 1e9] [--rel 1] [--top 40] [--tree fn]
//   --rel 1: --from/--to in ms relative to window.__ready instead of navigation
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const args = process.argv.slice(2);
const urlPath = args[0] && !args[0].startsWith("--") ? args.shift() : "/kitchen.html";
const opt = { after: 2000, from: 0, to: 1e9, top: 40, w: 640, h: 400, tree: "", rel: 0 };
for (let i = 0; i < args.length; i += 2) { const k = args[i].replace(/^--/, ""); opt[k] = k === "tree" ? args[i + 1] : Number(args[i + 1]); }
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
const cdp = await page.context().newCDPSession(page);
await cdp.send("Profiler.enable");
await cdp.send("Profiler.setSamplingInterval", { interval: 200 });
await cdp.send("Profiler.start");
await page.goto(base + urlPath, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 300000, polling: 100 });
await page.waitForTimeout(opt.after);
const { profile } = await cdp.send("Profiler.stop");
const info = await page.evaluate(() => ({ load: window.__stats?.load, origin: performance.timeOrigin, now: performance.now() }));
if (opt.rel) { const readyAt = info.now - opt.after; opt.from += readyAt; opt.to += readyAt; } // approx: ready seen ~100 ms late
fs.mkdirSync(path.join(root, ".shots"), { recursive: true });
fs.writeFileSync(path.join(root, ".shots/load.cpuprofile"), JSON.stringify(profile));
// samples -> time (profile times are in microseconds, monotonic; align to navigation via the first sample = startTime)
const nodes = new Map(profile.nodes.map((n) => [n.id, n]));
const parent = new Map();
for (const n of profile.nodes) for (const c of n.children || []) parent.set(c, n.id);
const self = new Map(), incl = new Map();
let t = profile.startTime;
const key = (n) => `${n.callFrame.functionName || "(anon)"} ${n.callFrame.url.split("/").slice(-2).join("/")}:${n.callFrame.lineNumber + 1}`;
const t0 = profile.startTime;
for (let i = 0; i < profile.samples.length; i++) {
	t += profile.timeDeltas[i];
	const ms = (t - t0) / 1000;
	if (ms < opt.from || ms > opt.to) continue;
	const dt = (profile.timeDeltas[i + 1] ?? profile.timeDeltas[i]) / 1000;
	let id = profile.samples[i];
	const n = nodes.get(id);
	self.set(key(n), (self.get(key(n)) || 0) + dt);
	const seen = new Set();
	while (id) { const k = key(nodes.get(id)); if (!seen.has(k)) { seen.add(k); incl.set(k, (incl.get(k) || 0) + dt); } id = parent.get(id); }
}
// --tree <functionName>: inclusive time of the direct children (by call site) under every node of that function
if (opt.tree) {
	const sub = new Map(), total = new Map();
	for (const n of profile.nodes) total.set(n.id, 0);
	let tt = profile.startTime;
	for (let i = 0; i < profile.samples.length; i++) {
		tt += profile.timeDeltas[i];
		const dt = (profile.timeDeltas[i + 1] ?? profile.timeDeltas[i]) / 1000;
		let id = profile.samples[i], child = null;
		while (id) {
			const n = nodes.get(id);
			if (n.callFrame.functionName === opt.tree) { const k = child ? key(nodes.get(child)) : "(self)"; sub.set(k, (sub.get(k) || 0) + dt); break; }
			child = id; id = parent.get(id);
		}
	}
	console.log(`--- children of ${opt.tree}\n` + [...sub].sort((a, b) => b[1] - a[1]).slice(0, opt.top).map(([k, v]) => `${v.toFixed(0).padStart(7)} ${k}`).join("\n"));
}
const top = (m) => [...m].sort((a, b) => b[1] - a[1]).slice(0, opt.top).map(([k, v]) => `${v.toFixed(0).padStart(7)} ${k}`).join("\n");
console.log("load marks", JSON.stringify(info.load));
console.log("--- self\n" + top(self));
console.log("--- inclusive\n" + top(incl));
await browser.close();
server.close();
