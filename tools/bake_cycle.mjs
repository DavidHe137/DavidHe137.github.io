// Offline cycle bake (SPEC §25d, stage 1). Loads /kitchen.html headless with the runtime passes ON (?bake=0),
// steps the director through the whole cycle at --hz and records, per rat, how far the runtime passes
// (separation + support settle) move the root off the compiled pose. Writes the sparse table the
// director plays back (no per-frame raycasts at runtime), and an audit of the baked roots.
// Also writes content/scene/animation.collision.bin (the plan's height grid, surfaces, obstacles, places).
// Usage: node tools/bake_cycle.mjs [--hz 10] [--out content/scene/animation.bake.bin] [--report docs/shots/director/bake_report.json]
// Format: "RBK1" u32 headerLen, JSON header {v, hz, cycle, fingerprint, plan, q, rats, runs:[[ratIdx, f0, count, offset]]},
// pad to 4, Int16 triples (dx, dy, dz) * q metres. Re-run after any change to animation.json, props or the director.
// Afterwards it runs the fast checker (tools/check_cycle.mjs) on the new bake against the committed
// docs/shots/director/check_report.json and lists NEW visible clipping/float/sink episodes with the task step that
// caused each (--check 0 skips it; --strict 1 exits 1 on new ones).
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
const url = (q) => `http://127.0.0.1:${server.address().port}/kitchen.html?t=0&render=full&bake=0&resolve=1&still=1&quality=${opt.quality}&nointro=1&dynres=0&post=0${q}`;
// 1. the plan's collision data, scanned from the FULL render scene (?collision=0), written as the file every
//    render path then plans on (§25d: ?render=lean must compile the identical plan)
opt.collisionOut ??= "content/scene/animation.collision.bin";
await page.goto(url("&collision=0"), { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: opt.timeout, polling: 500 });
{
	const C = await page.evaluate(() => window.__engine.director.bake.collisionData());
	const { x0, z0, cell, nx, nz, L, levels } = C.hf, q = 0.0002;
	const counts = new Uint8Array(nx * nz), vals = [];
	for (let c = 0; c < nx * nz; c++) { let k = 0; while (k < L && levels[c * L + k] > 0) { vals.push(Math.round(levels[c * L + k] / q)); k++; } counts[c] = k; }
	const fp = (() => { let h = 2166136261; const mix = (v) => { h ^= v | 0; h = Math.imul(h, 16777619) >>> 0; }; for (const v of vals) mix(v); for (const c of counts) mix(c); const str = JSON.stringify([C.surfaces, C.obstacles, C.places, C.sizes]); for (let i = 0; i < str.length; i++) mix(str.charCodeAt(i)); return h.toString(16); })();
	const head = Buffer.from(JSON.stringify({ v: 1, fp, hf: { x0, z0, cell, nx, nz, L, q }, surfaces: C.surfaces, obstacles: C.obstacles, sizes: C.sizes, places: C.places }));
	let off = 8 + head.length; const pad1 = (4 - (off % 4)) % 4; off += pad1;
	const cOff = off; off += counts.length; const pad2 = off % 2; off += pad2;
	const buf = Buffer.alloc(off + vals.length * 2);
	buf.write("RCL1", 0, "ascii"); buf.writeUInt32LE(head.length, 4); head.copy(buf, 8);
	Buffer.from(counts.buffer).copy(buf, cOff);
	Buffer.from(new Int16Array(vals).buffer).copy(buf, off);
	fs.writeFileSync(path.resolve(root, opt.collisionOut), buf);
	console.error(`collision: ${(buf.length / 1024).toFixed(0)} KB, ${vals.length} levels, fp ${fp}`);
}
// 2. the cycle, planned on that file, with the runtime passes on (FULL path: sampling the support passes on
//    the lean scene gave 2x the clashes)
await page.goto(url(""), { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: opt.timeout, polling: 500 });
if (!(await page.evaluate(() => window.__engine.director.bake.collisionData().fromCollision))) throw new Error("the director did not load the collision file (cfg.collision)");
// where the long waits go (director.js stepAside): searched here once, looked up by every page after
{
	const asides = await page.evaluate(() => window.__engine.director.bake.collisionData().asides), f = path.resolve(root, opt.collisionOut);
	const old = fs.readFileSync(f), n = old.readUInt32LE(4), pad = (k) => (4 - (k % 4)) % 4;
	const head = Buffer.from(JSON.stringify({ ...JSON.parse(old.subarray(8, 8 + n).toString()), asides }));
	const rest = old.subarray(8 + n + pad(8 + n)), out = Buffer.alloc(8 + head.length + pad(8 + head.length) + rest.length);
	out.write("RCL1", 0, "ascii"); out.writeUInt32LE(head.length, 4); head.copy(out, 8); rest.copy(out, out.length - rest.length);
	fs.writeFileSync(f, out);
	console.error(`asides: ${asides.list.length} long waits, ${asides.list.filter((v) => v[3]).length} moved`);
}
// plan again from the saved search: replaying it may cut a wait into one piece more than searching did, and the bake must
// describe the plan a visitor's page compiles (a different count of segments makes the page drop the bake)
await page.goto(url(""), { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: opt.timeout, polling: 500 });
const info = await page.evaluate(() => { const d = window.__engine.director; return { cycle: d.duration, rats: d.rats, fingerprint: d.bake.fingerprint, active: d.bake.active, plan: d.bake.planDigest() }; });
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
// A rat that stays put gets ONE correction for the whole stay. The passes answer every sample on its own, and a rat
// between two things was pushed left, right, left: +-2 cm, ten times a second, feet planted, legs dragged along (found
// with tools/check_limbs.mjs, "rats at rest that move"). While it walks the correction is smoothed, and blends from
// the one stay's value to the next one's. The stay's value is its medoid: a correction the passes really returned.
const medoid = (V) => { const st = Math.max(1, Math.floor(V.length / 80)), C = V.filter((_, i) => i % st === 0); let best = null, bd = Infinity; for (const a of C) { let d = 0; for (const b of C) d += Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); if (d < bd) { bd = d; best = a; } } return best.slice(0, 3); };
info.rats.forEach((id, ri) => {
	const R = frames.map((fr) => fr[ri]), moved = (a, b) => Math.hypot(a[3] - b[3], a[4] - b[4], a[5] - b[5]) > 0.0008;
	const still = R.map((v, f) => !(f > 0 && moved(v, R[f - 1])) && !(f < N - 1 && moved(v, R[f + 1])));
	const out = R.map((v) => v.slice(0, 3)), spans = [];
	for (let f = 0; f < N;) { let g = f; while (g < N && still[g] === still[f]) g++; spans.push([f, g, still[f] && g - f >= 3]); f = g; }
	for (const s of spans) if (s[2]) { s[3] = medoid(R.slice(s[0], s[1])); for (let f = s[0]; f < s[1]; f++) out[f] = s[3].slice(); }
	// two stays a step apart (under 4 cm) whose corrections differ by more than the step leaves time for: the shorter one
	// takes the longer one's. (Else the rest of the change happened after the rat had sat down: a 12 cm glide.)
	for (let pass = 0; pass < 3; pass++) for (let k = 0; k + 2 < spans.length; k++) {
		const a = spans[k], m = spans[k + 1], b = spans[k + 2];
		if (!a[3] || m[2] || !b[3]) continue;
		const pa = R[a[1] - 1], pb = R[b[0]];
		if (Math.hypot(pa[3] - pb[3], pa[5] - pb[5]) > 0.04 || Math.abs(pa[4] - pb[4]) > 0.01) continue;
		if (Math.hypot(a[3][0] - b[3][0], a[3][2] - b[3][2]) <= 0.13 * (m[1] - m[0]) / opt.hz + 0.01) continue;
		const [from, to] = a[1] - a[0] >= b[1] - b[0] ? [a, b] : [b, a];
		to[3] = from[3].slice(); for (let f = to[0]; f < to[1]; f++) out[f] = to[3].slice();
	}
	const G = [-6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6].map((k) => [k, Math.exp(-k * k / 18)]);
	for (let k = 0; k < spans.length; k++) {
		const [f0, f1, st] = spans[k];
		if (st) continue;
		const n = f1 - f0, sm = [], A = spans[k - 1]?.[3], B = spans[k + 1]?.[3];
		for (let f = f0; f < f1; f++) { const v = [0, R[f][1], 0]; for (const c of [0, 2]) { let s = 0, w = 0; for (const [d, g] of G) { const h = Math.max(f0, Math.min(f1 - 1, f + d)); s += g * R[h][c]; w += g; } v[c] = s / w; } sm.push(v); }
		const ramp = Math.min(8, n / 2);
		for (let i = 0; i < n; i++) for (const c of [0, 2]) {
			const wa = A ? Math.max(0, 1 - (i + 1) / (ramp + 1)) : 0, wb = B ? Math.max(0, 1 - (n - i) / (ramp + 1)) : 0;
			out[f0 + i][c] = sm[i][c] + (A ? A[c] - sm[0][c] : 0) * wa + (B ? B[c] - sm[n - 1][c] : 0) * wb;
		}
	}
	for (let f = 0; f < N; f++) frames[f][ri] = out[f];
});
// No teleports: the runtime passes could shove a root 10-45 cm for a frame or two (a walk path crossing a
// tomato, the edge-footing search). Offline we can look ahead: rate-limit each correction (forward then
// backward pass, so it eases in before and out after) to --vmax m/s. A one-frame shove becomes a small
// lean-aside; sustained offsets (stepping onto a board, off a lip) are kept, eased over a few frames.
opt.vmax ??= 0.13; // §24c: 0.25 per axis + a scurry read as 2.5-3 cm root jumps per 1/30 s frame (test_dance_edges)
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
const head = { v: 1, hz: opt.hz, cycle: info.cycle, fingerprint: info.fingerprint, plan: info.plan, q, rats: info.rats, runs }; // plan: the compiled plan in brief; a page whose plan moved past a tolerance treats the bake as stale
const hb = Buffer.from(JSON.stringify(head));
const pad = (4 - ((8 + hb.length) % 4)) % 4;
const buf = Buffer.alloc(8 + hb.length + pad + data.length * 2);
buf.write("RBK1", 0, "ascii"); buf.writeUInt32LE(hb.length, 4); hb.copy(buf, 8);
const i16 = new Int16Array(data);
Buffer.from(i16.buffer).copy(buf, 8 + hb.length + pad);
fs.mkdirSync(path.dirname(path.resolve(root, opt.out)), { recursive: true });
fs.writeFileSync(path.resolve(root, opt.out), buf);
const maxCorr = Math.max(0, ...frames.flat().map((v) => Math.hypot(...v)));
const report = { cycle: info.cycle, hz: opt.hz, frames: N, rats: info.rats.length, fingerprint: info.fingerprint, bytes: buf.length, runs: runs.length, correctedFramesPct: +(100 * data.length / 3 / (N * info.rats.length)).toFixed(1), maxCorrection: +maxCorr.toFixed(4), overlap: audit.overlap.length, smoothedFrames: spikes.length, smoothedAt: [...new Set(spikes.map(([id, t]) => `${id}@${Math.round(t)}`))].slice(0, 60), overlapSamples: audit.overlap.slice(0, 40), directorWarnings: [...new Set(warnings)] };
fs.mkdirSync(path.dirname(path.resolve(root, opt.report)), { recursive: true });
fs.writeFileSync(path.resolve(root, opt.report), JSON.stringify(report, null, 1));
console.log(JSON.stringify({ ...report, overlapSamples: report.overlapSamples.slice(0, 8) }, null, 1));
// the page as visitors get it must accept this bake: a dropped one costs seconds of planning and other positions
if (opt.out === "content/scene/animation.bake.bin") {
	const stale = [], p2 = await browser.newPage({ viewport: { width: 320, height: 200 } });
	p2.on("console", (m) => { if (/\[director:bake\]/.test(m.text())) stale.push(m.text()); });
	await p2.goto(`http://127.0.0.1:${server.address().port}/kitchen.html?t=0&still=1&nointro=1`, { waitUntil: "load" });
	await p2.waitForFunction(() => window.__ready === true, null, { timeout: opt.timeout, polling: 500 });
	if (!(await p2.evaluate(() => window.__engine.director.bake.active))) { console.error("BAKE NOT ACCEPTED by the normal page: " + stale.join(" ")); process.exitCode = 2; } else console.error("bake accepted by the normal page");
}
await browser.close();
server.close();
// fast checker on the new bake, compared with the committed report (what this change made better or worse)
if (opt.check !== 0) {
	const { execFileSync, spawnSync } = await import("node:child_process");
	const rel = "docs/shots/director/check_report.json", basePath = path.join(root, ".cache", "check_baseline.json");
	let base = null;
	try { fs.mkdirSync(path.dirname(basePath), { recursive: true }); fs.writeFileSync(basePath, execFileSync("git", ["show", "HEAD:" + rel], { cwd: root, maxBuffer: 1 << 26 })); base = basePath; } catch { console.error("check: no committed report yet (first run writes one)"); }
	const args = [path.join(root, "tools/check_cycle.mjs"), "--out", rel, "--fail", opt.strict ? "new" : "none", ...(base ? ["--baseline", base] : [])];
	const r = spawnSync(process.execPath, args, { cwd: root, stdio: "inherit" });
	if (opt.strict && r.status) process.exit(1);
}

