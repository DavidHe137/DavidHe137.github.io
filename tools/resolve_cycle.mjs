// Automatic, verified clash resolver. It runs the fast checker for the episode list, then for every visible
// rat episode searches a small eased root correction (tools/check/resolve_page.js) and keeps it only if
// the re-simulated window has clearly less penetration for that rat and no new clash. Accepted corrections
// are appended to content/scene/touchups.json, anchored to the task step they belong to
// (anchor: {src, t}), so a retime upstream moves them along. Re-run after schedule edits.
//
// Usage: node tools/resolve_cycle.mjs [--limit N] [--minDepth 0.010] [--pad 0.5] [--verify 3] [--dry 1]
//          [--kinds rat_prop,rat_rat,held_vs_surface,rat_sunk,rat_float,rat_edge] [--report <check report>]
//          [--tmin s --tmax s --out new_entries.json]  (a time slice; with --out only the new entries are written
//          there and touchups.json is left alone: run slices in parallel, then merge)
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { limit: 1e9, minDepth: 0.010, pad: 0.5, verify: 3, tol: 0.010, kinds: "rat_prop,rat_rat,held_vs_surface,rat_sunk,rat_float,rat_edge", touchups: "content/scene/touchups.json", quality: "low" };
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i += 2) { const k = a[i].replace(/^--/, ""); opt[k] = isNaN(Number(a[i + 1])) ? a[i + 1] : Number(a[i + 1]); }
const T0 = Date.now();
// 1. the episode list
let reportPath = opt.report;
if (!reportPath) {
	reportPath = path.join(root, ".cache", "resolve_pre.json");
	console.error("checking the cycle for episodes ...");
	spawnSync(process.execPath, [path.join(root, "tools/check_cycle.mjs"), "--out", path.relative(root, reportPath), "--outWindow", "1", "--fail", "none"], { cwd: root, stdio: ["ignore", "ignore", "inherit"] });
}
const report = JSON.parse(fs.readFileSync(reportPath, "utf8"));
const kinds = new Set(String(opt.kinds).split(","));
const eps = report.visible.filter((e) => kinds.has(e.kind) && e.depth >= opt.minDepth && e.t0 >= (opt.tmin ?? -1) && e.t0 < (opt.tmax ?? 1e9)).sort((x, y) => y.depth - x.depth);
console.error(`${eps.length} visible rat episodes to try (of ${report.visible.length} visible)`);

// 2. the page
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
page.on("pageerror", (e) => console.error("pageerror: " + e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/kitchen.html?t=0&batch=0&still=1&quality=${opt.quality}&nointro=1&dynres=0&post=0`, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 300000, polling: 250 });
const allow = JSON.parse(fs.readFileSync(path.join(root, "tools/check/allow.json"), "utf8")).filter((x) => x.reason);
await page.evaluate(async ({ allow, tol }) => {
	window.__C = await import("/tools/check/check_page.js");
	window.__R = await import("/tools/check/resolve_page.js");
	await window.__C.init({ allow, tol });
}, { allow, tol: opt.tol });

// 3. resolve
const tuPath = path.resolve(root, opt.touchups);
const file = JSON.parse(fs.readFileSync(tuPath, "utf8"));
const base = (Array.isArray(file) ? file : file.entries).slice(), n0 = base.length;
const save = () => { if (opt.dry) return;
	if (opt.out) { fs.writeFileSync(opt.out, JSON.stringify({ entries: base.slice(n0) }, null, 1) + "\n"); return; } if (Array.isArray(file)) fs.writeFileSync(tuPath, JSON.stringify(base, null, 1) + "\n"); else { file.entries = base; fs.writeFileSync(tuPath, JSON.stringify(file, null, 1) + "\n"); } };
const stats = { fixed: 0, clean: 0, none: 0, unverified: 0, skipped: 0 };
let n = 0;
for (const e of eps) {
	if (n++ >= opt.limit) break;
	const ratsOf = () => {
		if (e.kind === "rat_rat") return [e.a, e.b].map((x) => x.slice(4));
		if (e.kind === "held_vs_surface") return (e.src || []).map((s) => s.rat).filter(Boolean).slice(0, 1);
		return [e.a, e.b].filter((x) => /^rat:/.test(x || "")).map((x) => x.slice(4));
	};
	const rats = ratsOf();
	if (!rats.length) { stats.skipped++; continue; }
	let done = null;
	for (const rat of rats) {
		const ep = { kind: e.kind, t0: e.t0, t1: e.t1, tWorst: e.tWorst, at: e.at, depth: e.depth };
		const r = await page.evaluate(({ ep, rat, base, opt }) => window.__R.resolve(ep, rat, base, opt), { ep, rat, base, opt: { pad: opt.pad, verify: opt.verify, tol: opt.tol } });
		if (r.status === "fixed") {
			const anchor = await page.evaluate(({ rat, t }) => window.__R.anchorOf(rat, t), { rat, t: e.tWorst ?? e.t0 });
			const ent = { ...r.entry, note: `resolve_cycle: ${e.kind} ${e.a} x ${e.b} ${Math.round(e.depth * 1000)} mm; window penalty ${r.base.toFixed(3)} -> ${r.after.toFixed(3)}` };
			for (const k of ["t0", "t1"]) ent[k] = +ent[k].toFixed(2);
			if (anchor) ent.anchor = anchor;
			base.push(ent);
			stats.fixed++; done = r;
			console.log(`[${n}/${eps.length}] fixed  ${e.kind} ${e.a} x ${e.b} t ${e.t0}-${e.t1} ${Math.round(e.depth * 1000)} mm via ${rat} dpos ${ent.dpos} yaw ${ent.dyaw} lift ${ent.lift} (${r.base.toFixed(3)} -> ${r.after.toFixed(3)})`);
			if (stats.fixed % 5 === 0) save();
			break;
		}
		if (r.status === "clean") { stats.clean++; done = r; console.log(`[${n}/${eps.length}] clean  ${e.kind} ${e.a} x ${e.b} t ${e.t0} (already fixed by an earlier entry)`); break; }
		done = r;
	}
	if (done && done.status !== "fixed" && done.status !== "clean") { stats[done.status]++; console.log(`[${n}/${eps.length}] ${done.status.padEnd(6)} ${e.kind} ${e.a} x ${e.b} t ${e.t0}-${e.t1} ${Math.round(e.depth * 1000)} mm`); }
}
save();
await browser.close();
server.close();
console.log(`\nresolve: ${JSON.stringify(stats)} in ${Math.round((Date.now() - T0) / 1000)} s; ${base.length} touch-up entries`);
