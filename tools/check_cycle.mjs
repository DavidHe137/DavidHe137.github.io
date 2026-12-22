// Fast cycle checker: steps the director through the cycle in a headless page (no rendering) and tests cheap
// proxies (rat bone capsules, prop meshes) for clipping, floating and sinking. About a minute for the whole
// cycle, seconds for a window, versus ~16 min for bake + QA audit. Every issue names the task step that put
// each rat there (director segments carry src = "<task>#<step index>"), so a failure points at the JSON.
//
// Usage: node tools/check_cycle.mjs [--t0 0] [--t1 <cycle>] [--step 1] [--hz 10] [--tol 0.010]
//          [--out docs/shots/director/check_report.json] [--baseline <report.json>] [--all 0]
//          [--allow tools/check/allow.json] [--query "&touchups=0"] [--fail new|visible|none]
// Exit code 1 when --fail matches: "new" (default with --baseline) = visible episodes not in the baseline;
// "visible" = any visible episode; "none" = never.
// Episodes: per (kind, a, b), samples within 2 steps merge. "visible" = the worst point is on screen and not
// behind static geometry for one of the default/counter/wide cameras (as the QA gate counts them).
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { cache: ".cache/check_cycle.json", step: 1, hz: 10, tol: 0.010, out: "docs/shots/director/check_report.json", allow: "tools/check/allow.json", quality: "low", query: "", all: 0, timeout: 300000 };
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i += 2) { const k = a[i].replace(/^--/, ""); opt[k] = isNaN(Number(a[i + 1])) || a[i + 1] === "" ? a[i + 1] : Number(a[i + 1]); }
opt.fail ??= opt.baseline ? "new" : "none";
const T_START = Date.now();
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary", ".wasm": "application/wasm", ".bin": "application/octet-stream" };
const server = http.createServer((req, res) => {
	const f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname));
	if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 320, height: 200 } });
const logs = [];
page.on("console", (m) => { if (/\[director/.test(m.text())) logs.push(m.text().slice(0, 300)); });
page.on("pageerror", (e) => logs.push("pageerror: " + e.message));
const t0 = opt.t0 ?? 0;
await page.goto(`http://127.0.0.1:${server.address().port}/kitchen.html?t=${t0}&batch=0&still=1&quality=${opt.quality}&nointro=1&dynres=0&post=0${opt.query}`, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: opt.timeout, polling: 250 });
const allow = fs.existsSync(path.resolve(root, opt.allow)) ? JSON.parse(fs.readFileSync(path.resolve(root, opt.allow), "utf8")).filter((x) => x.reason) : [];
const init = await page.evaluate(async ({ allow, tol }) => {
	window.__C = await import("/tools/check/check_page.js");
	const d = window.__engine.director;
	return { ...(await window.__C.init({ allow, tol })), cycle: d.duration, bake: d.bake.active, fingerprint: d.bake.fingerprint };
}, { allow, tol: opt.tol });
// result cache: valid while the checker code, its options and the static scene are unchanged
import crypto from "node:crypto";
const cacheKey = crypto.createHash("sha1").update(fs.readFileSync(path.join(root, "tools/check/check_page.js"))).update(JSON.stringify([opt.tol, allow, init.statics, init.staticSig])).digest("hex").slice(0, 16);
const cachePath = opt.cache ? path.resolve(root, opt.cache) : null;
let cacheIn = 0;
if (cachePath && fs.existsSync(cachePath)) {
	try { const c = JSON.parse(fs.readFileSync(cachePath, "utf8")); if (c.key === cacheKey) { await page.evaluate((e) => window.__C.importCache(e), c.entries); cacheIn = c.entries.length; } } catch {}
}
const t1 = Math.min(opt.t1 ?? init.cycle, init.cycle);
const loadS = (Date.now() - T_START) / 1000;
console.error(`page ready in ${loadS.toFixed(0)} s: ${init.statics} static meshes, ${init.rats} rats (${init.capsules[0]} capsules each), bake ${init.bake ? "on" : "STALE (runtime passes)"}`);
if (!init.bake) console.error("  note: the bake is stale for this plan, so rats run the live passes; re-bake for exact results");

// step the clock; sample every opt.step
const samples = [];
const perFrame = Math.max(1, Math.round(opt.step * opt.hz));
const N = Math.round((t1 - t0) * opt.hz);
await page.evaluate((t) => window.__engine.director.setTime(t), t0);
for (let f = 0; f < N;) { // [t0, t1): t1 = cycle is t0 again
	const f1 = Math.min(N, f + 40 * perFrame);
	const chunk = await page.evaluate(({ f, f1, hz, perFrame, t0, dbg }) => {
		const d = window.__engine.director, out = [];
		for (let k = f; k < f1; k++) {
			if (k > 0) d.update(1 / hz);
			if (k % perFrame === 0) { const t = t0 + k / hz; out.push({ t, issues: window.__C.sample(t) }); if (dbg && Math.abs(t - dbg[0]) < 1e-6) out[out.length - 1].debug = window.__C.debug(dbg[1], dbg[2]); }
		}
		return out;
	}, { f, f1, hz: opt.hz, perFrame, t0, dbg: opt.debug ? String(opt.debug).split(",").map((v, i) => (i ? v : +v)) : null });
	samples.push(...chunk);
	f = f1;
	process.stderr.write(`\rchecked ${(t0 + Math.min(f, N) / opt.hz).toFixed(0)} / ${t1.toFixed(0)} s`);
}
process.stderr.write("\n");

if (opt.raw) fs.writeFileSync(opt.raw, JSON.stringify(samples));
// episodes
const eps = new Map();
for (const s of samples) for (const x of s.issues) {
	const key = [x.kind, x.a || "", x.b || ""].join("|");
	let L = eps.get(key); if (!L) eps.set(key, (L = []));
	// allowed and not-allowed samples are separate episodes: one frame outside its allowance does not drag minutes in
	const last = L.findLast((e) => e.allowed === !!x.allowed);
	if (last && x.t - last.t1 <= 2 * opt.step + 1e-6) { last.t1 = x.t; last.n++; if (x.depth > last.worst.depth) last.worst = x; }
	else L.push({ key, kind: x.kind, a: x.a, b: x.b, t0: x.t, t1: x.t, n: 1, worst: x, allowed: !!x.allowed });
}
const episodes = [...eps.values()].flat();
const stats = await page.evaluate(() => window.__C.STATS);
if (cachePath) {
	const entries = await page.evaluate(() => window.__C.exportCache());
	fs.mkdirSync(path.dirname(cachePath), { recursive: true });
	fs.writeFileSync(cachePath, JSON.stringify({ key: cacheKey, entries }));
}
// visibility + provenance at each episode's worst sample
const ann = await page.evaluate((list) => list.map(({ at, t, rats }) => ({
	vis: at ? window.__C.visibility(at) : [],
	src: rats.map((r) => { const s = window.__C.sourceOf(r, t); return s ? { rat: r, ...s, step: window.__C.stepOf(s.src) } : { rat: r }; }),
})), episodes.map((e) => ({ at: e.worst.at, t: e.worst.t, rats: [e.worst.rat, ...(e.worst.rats || []), ...(e.worst.holders || [])].filter(Boolean).filter((v, i, A) => A.indexOf(v) === i) })));
episodes.forEach((e, i) => Object.assign(e, ann[i]));
await browser.close();
server.close();

const sig = (e) => `${e.kind}|${e.a}|${e.b}|${Math.round(e.t0 / 10)}`; // a baseline match: same pair, start within ~10 s
const visible = episodes.filter((e) => !e.allowed && e.vis.length).sort((x, y) => y.worst.depth - x.worst.depth);
const hidden = episodes.filter((e) => !e.allowed && !e.vis.length);
let base = null, isNew = () => false, fixed = [];
if (opt.baseline && fs.existsSync(opt.baseline)) {
	base = JSON.parse(fs.readFileSync(opt.baseline, "utf8"));
	const near = (e, b) => b.kind === e.kind && b.a === e.a && b.b === e.b && Math.abs(b.t0 - e.t0) <= 12;
	isNew = (e) => !(base.visible || []).some((b) => near(e, b)) && !(base.hidden || []).some((b) => near(e, b));
	fixed = (base.visible || []).filter((b) => !visible.some((e) => near(e, b)) && b.t0 >= t0 && b.t1 <= t1);
}
const fmt = (e) => {
	const w = e.worst, mm = Math.round(w.depth * 1000);
	const where = e.src.filter((s) => s.src).map((s) => `${s.rat} ${s.waiting ? "waiting after" : "in"} ${s.src} (${s.kind} ${s.clip})${s.step ? " " + s.step : ""}`).join("; ");
	return `${isNew(e) ? "NEW " : ""}${e.kind} ${e.a} x ${e.b} | t ${e.t0.toFixed(1)}-${e.t1.toFixed(1)} | ${mm} mm${w.bone ? " @" + w.bone : ""} | ${e.vis.join("/") || "hidden"}${where ? "\n      " + where : ""}`;
};
const report = {
	v: 1, when: new Date().toISOString(), window: [t0, t1], step: opt.step, tol: opt.tol, bake: init.bake, fingerprint: init.fingerprint,
	seconds: Math.round((Date.now() - T_START) / 1000), loadSeconds: Math.round(loadS),
	counts: { visible: visible.length, hidden: hidden.length, allowed: episodes.filter((e) => e.allowed).length, new: base ? visible.filter(isNew).length : null, fixed: base ? fixed.length : null },
	visible: visible.map(({ worst, ...e }) => ({ ...e, depth: worst.depth, at: worst.at, bone: worst.bone, tWorst: worst.t, meshes: [worst.aMesh, worst.bMesh] })),
	hidden: hidden.map(({ worst, ...e }) => ({ ...e, depth: worst.depth, at: worst.at, bone: worst.bone, tWorst: worst.t })),
	logs: [...new Set(logs)].slice(0, 20),
};
const full = opt.t0 == null && opt.t1 == null;
// one episode per line: the committed report diffs readably
const lines = (L) => "[\n" + L.map((e) => JSON.stringify(e)).join(",\n") + "\n]";
const text = "{" + Object.entries(report).map(([k, v]) => JSON.stringify(k) + ": " + (k === "visible" || k === "hidden" ? lines(v) : JSON.stringify(v))).join(",\n") + "}\n";
if (opt.out && (full || opt.outWindow)) { fs.mkdirSync(path.dirname(path.resolve(root, opt.out)), { recursive: true }); fs.writeFileSync(path.resolve(root, opt.out), text); }
console.log(`\ncache: ${stats.hit} reused, ${stats.miss} computed (${cacheIn} entries loaded)`);
console.log(`${visible.length} visible, ${hidden.length} hidden, ${report.counts.allowed} allowed  (${report.seconds} s; window ${t0}-${t1.toFixed(0)} s, step ${opt.step} s, tol ${opt.tol * 1000} mm)`);
if (base) console.log(`vs baseline: ${report.counts.new} new, ${report.counts.fixed} fixed`);
for (const e of visible) console.log("- " + fmt(e));
if (opt.all) for (const e of hidden) console.log("  (hidden) " + fmt(e));
if (base && fixed.length) { console.log("fixed:"); for (const b of fixed) console.log(`  ${b.kind} ${b.a} x ${b.b} | t ${b.t0}-${b.t1}`); }
if (report.logs.length) console.log("logs:\n  " + report.logs.join("\n  "));
const failing = opt.fail === "new" ? visible.filter(isNew).length : opt.fail === "visible" ? visible.length : 0;
process.exit(failing ? 1 : 0);
