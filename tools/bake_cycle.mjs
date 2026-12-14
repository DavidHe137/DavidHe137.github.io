// Offline cycle bake (SPEC §25d, stage 1). Loads /kitchen.html headless with the runtime passes ON (?bake=0),
// steps the director through the whole cycle at --hz and records, per rat, how far the runtime passes
// (separation + support settle) move the root off the compiled pose. Writes the sparse table the
// director plays back (no per-frame raycasts at runtime), and an audit of the baked roots.
// Usage: node tools/bake_cycle.mjs [--hz 10] [--out content/scene/animation.bake.bin] [--report docs/shots/director/bake_report.json]
// Format: "RBK1" u32 headerLen, JSON header {v, hz, cycle, fingerprint, q, rats, runs:[[ratIdx, f0, count, offset]]},
// pad to 4, Int16 triples (dx, dy, dz) * q metres. Re-run after any change to animation.json, props or the director.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { hz: 10, out: "content/scene/animation.bake.bin", report: "docs/shots/director/bake_report.json", quality: "low", eps: 0.0003, timeout: 900000 };
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i += 2) { const k = a[i].replace(/^--/, ""); opt[k] = isNaN(Number(a[i + 1])) ? a[i + 1] : Number(a[i + 1]); }
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary", ".wasm": "application/wasm", ".bin": "application/octet-stream" };
const server = http.createServer((req, res) => {
	let f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname));
	if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 320, height: 200 } });
const warnings = [];
page.on("console", (m) => { if (/\[director\]/.test(m.text())) warnings.push(m.text().slice(0, 300)); });
page.on("pageerror", (e) => warnings.push("pageerror: " + e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/kitchen.html?t=0&bake=0&still=1&quality=${opt.quality}&nointro=1&dynres=0&post=0`, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: opt.timeout, polling: 500 });
const info = await page.evaluate(() => { const d = window.__engine.director; return { cycle: d.duration, rats: d.rats, fingerprint: d.bake.fingerprint, active: d.bake.active }; });
if (info.active) throw new Error("bake playback is active; the bake must sample the runtime passes (?bake=0)");
const N = Math.ceil(info.cycle * opt.hz);
const frames = []; // frames[f][rat] = [dx,dy,dz]
const audit = { samples: 0, float: [], sunk: [], overlap: [] };
for (let f0 = 0; f0 < N; f0 += 200) {
	const chunk = await page.evaluate(({ f0, f1, hz }) => {
		const e = window.__engine, d = e.director, out = [], aud = [];
		const ids = d.rats, objs = d.ratObjects;
		for (let f = f0; f < f1; f++) {
			const t = f / hz;
			out.push(d.bake.sample(t));
			if (f % Math.round(hz / 2) === 0) { // every 0.5 s: stacked/overlapping rats on the baked roots
				const P = ids.map((id) => objs[id].position);
				for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
					if (d.stateOf(ids[i], t).airborne || d.stateOf(ids[j], t).airborne) continue;
					const dxz = Math.hypot(P[i].x - P[j].x, P[i].z - P[j].z), dy = Math.abs(P[i].y - P[j].y);
					if (dxz < 0.039 && dy < 0.08) aud.push({ t, a: ids[i], b: ids[j], dist: +dxz.toFixed(3) });
				}
			}
		}
		return { out, aud };
	}, { f0, f1: Math.min(N, f0 + 200), hz: opt.hz });
	frames.push(...chunk.out);
	audit.overlap.push(...chunk.aud);
	process.stderr.write(`\rbaked ${frames.length}/${N}`);
}
process.stderr.write("\n");
await browser.close();
server.close();
// No teleports: the runtime passes could shove a root 10-45 cm for a frame or two (a walk path crossing a
// tomato, the edge-footing search). Offline we can look ahead: rate-limit each correction (forward then
// backward pass, so it eases in before and out after) to --vmax m/s. A one-frame shove becomes a small
// lean-aside; sustained offsets (stepping onto a board, off a lip) are kept, eased over a few frames.
opt.vmax ??= 0.25;
const spikes = [];
info.rats.forEach((id, ri) => {
	const lim = opt.vmax / opt.hz;
	for (let c = 0; c < 3; c++) {
		const raw = frames.map((fr) => fr[ri][c]);
		const v = raw.slice();
		for (let pass = 0; pass < 2; pass++) {
			for (let f = 1; f < N; f++) v[f] = Math.max(v[f - 1] - lim, Math.min(v[f - 1] + lim, v[f]));
			for (let f = N - 2; f >= 0; f--) v[f] = Math.max(v[f + 1] - lim, Math.min(v[f + 1] + lim, v[f]));
		}
		for (let f = 0; f < N; f++) { if (Math.abs(v[f] - raw[f]) > 0.03) spikes.push([id, f / opt.hz, c]); frames[f][ri][c] = v[f]; }
	}
});
// sparse runs per rat (a gap of < 3 zero frames stays inside a run)
const q = 1e-4, runs = [], data = [];
info.rats.forEach((id, ri) => {
	const nz = frames.map((fr) => Math.max(...fr[ri].map(Math.abs)) > opt.eps);
	for (let f = 0; f < N;) {
		if (!nz[f]) { f++; continue; }
		let g = f, last = f;
		while (g < N && (nz[g] || g - last < 3)) { if (nz[g]) last = g; g++; }
		const cnt = last - f + 1;
		runs.push([ri, f, cnt, data.length]);
		for (let k = f; k <= last; k++) for (const v of frames[k][ri]) data.push(Math.max(-32767, Math.min(32767, Math.round(v / q))));
		f = last + 1;
	}
});
const head = { v: 1, hz: opt.hz, cycle: info.cycle, fingerprint: info.fingerprint, q, rats: info.rats, runs };
const hb = Buffer.from(JSON.stringify(head));
const pad = (4 - ((8 + hb.length) % 4)) % 4;
const buf = Buffer.alloc(8 + hb.length + pad + data.length * 2);
buf.write("RBK1", 0, "ascii"); buf.writeUInt32LE(hb.length, 4); hb.copy(buf, 8);
const i16 = new Int16Array(data);
Buffer.from(i16.buffer).copy(buf, 8 + hb.length + pad);
fs.mkdirSync(path.dirname(path.join(root, opt.out)), { recursive: true });
fs.writeFileSync(path.join(root, opt.out), buf);
const maxCorr = Math.max(0, ...frames.flat().map((v) => Math.hypot(...v)));
const report = { cycle: info.cycle, hz: opt.hz, frames: N, rats: info.rats.length, fingerprint: info.fingerprint, bytes: buf.length, runs: runs.length, correctedFramesPct: +(100 * data.length / 3 / (N * info.rats.length)).toFixed(1), maxCorrection: +maxCorr.toFixed(4), overlap: audit.overlap.length, smoothedFrames: spikes.length, smoothedAt: [...new Set(spikes.map(([id, t]) => `${id}@${Math.round(t)}`))].slice(0, 60), overlapSamples: audit.overlap.slice(0, 40), directorWarnings: [...new Set(warnings)] };
fs.mkdirSync(path.dirname(path.join(root, opt.report)), { recursive: true });
fs.writeFileSync(path.join(root, opt.report), JSON.stringify(report, null, 1));
console.log(JSON.stringify({ ...report, overlapSamples: report.overlapSamples.slice(0, 8) }, null, 1));
