// Touch-up optimizer (SPEC §24c): for every failing row of a QA audit (tools/web/audit.mjs, claude/kitchen-v2-qa),
// search a small eased correction for the entity at fault -- a rat's root (dx, dz, lift, dyaw) or a resting object
// (dx, dz, lift) -- scoring candidates with QA's own interpenetration / float / sunk test (tools/web/touchup_page.mjs,
// a copy of audit_page.mjs with a `focus` option) on that window's sample times only, then appends the best entry to
// content/scene/touchups.json. The schedule and the bake are never touched; the director applies touch-ups after the
// bake as a pure function of cycle time.
//
//   node tools/touchup_search.mjs --audit <dir with audit.json> [--allow <audit_allow.json>] [--max 200] [--dry 1]
import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { audit: null, allow: null, max: 400, dry: 0, out: "content/scene/touchups.json", focusR: 0.35, minGain: 0.5, part: 0, parts: 1, passes: 1 };
const av = process.argv.slice(2);
for (let i = 0; i < av.length; i += 2) opt[av[i].replace(/^--/, "")] = isNaN(Number(av[i + 1])) ? av[i + 1] : Number(av[i + 1]);
const A = JSON.parse(fs.readFileSync(path.join(opt.audit, "audit.json"), "utf8"));
const allow = opt.allow && fs.existsSync(opt.allow) ? JSON.parse(fs.readFileSync(opt.allow, "utf8")) : [];
const outPath = path.isAbsolute(opt.out) ? opt.out : path.join(root, opt.out);
const basePath = opt.base ? path.resolve(opt.base) : outPath;
const existing = fs.existsSync(basePath) ? JSON.parse(fs.readFileSync(basePath, "utf8")) : { entries: [] };

// ---- failing rows -> windows per entity ----
const _unusedParse = (r) => String(r || "").split(",").filter(Boolean).flatMap((x) => { const [a, b] = x.split("-").map(Number); if (isNaN(b)) return [a]; const o = []; for (let t = a; t <= b + 1e-6; t += A.step || 4) o.push(+t.toFixed(2)); return o; });
const mag = (w) => w?.depth ?? w?.gap ?? (w?.kind === "rat_overlap" || w?.kind === "rat_stacked" ? 0.02 : 0);
const rows = (A.episodes?.list || []).filter((e) => e.why && !/^(needle|poke):/.test(e.kind) && !/^(static_|zfight|no_director|nan|outside|audit_)/.test(e.kind));
const focusOf = (e) => {
	const ents = [e.a, e.b].filter(Boolean);
	const rat = ents.find((x) => /^rat:/.test(x)), obj = ents.find((x) => /^obj:/.test(x));
	if (/obj_float|prop_prop|held_vs_surface/.test(e.kind) && obj) return obj;
	if (opt.swap && /^rat_(rat|overlap|stacked)/.test(e.kind) && /^rat:/.test(e.a) && /^rat:/.test(e.b)) return e.b === rat ? e.a : e.b; // --swap: move the other rat of the pair
	return rat || obj || null;
};
const wins = [];
for (const e of rows) {
	const f = focusOf(e);
	if (!f) continue;
	// off-grid: score every opt.scoreStep (default 2 s) across the window incl. the 2 s ease margins, not just the audit's step grid
	const times = []; for (let t = Math.max(0, e.t0 - 2); t <= e.t1 + 2 + 1e-6; t += opt.scoreStep || 2) times.push(+t.toFixed(2));
	wins.push({ focus: f, kind: e.kind, other: e.a === f ? e.b : e.a, times, t0: e.t0, t1: e.t1 });
}
// merge windows of the same entity that overlap
wins.sort((a, b) => (a.focus < b.focus ? -1 : a.focus > b.focus ? 1 : a.t0 - b.t0));
const merged = [];
for (const w of wins) {
	const m = merged[merged.length - 1];
	if (m && m.focus === w.focus && w.t0 <= m.t1 + 4) { m.t1 = Math.max(m.t1, w.t1); m.times = [...new Set([...m.times, ...w.times])].sort((a, b) => a - b); m.kinds.push(w.kind); }
	else merged.push({ ...w, kinds: [w.kind] });
}
const hashE = (x) => [...x].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7);
const mine = merged.filter((w) => hashE(w.focus) % opt.parts === opt.part);
console.error(`rows ${rows.length} -> windows ${merged.length}, part ${opt.part}/${opt.parts}: ${mine.length}`);

// ---- page ----
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".wasm": "application/wasm" };
const server = http.createServer((req, res) => { let f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname)); if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); } res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(res); });
await new Promise((r) => server.listen(0, r));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 400, height: 250 } });
page.on("pageerror", (e) => console.error("PAGEERROR", e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/kitchen.html?t=0&quality=low&nointro=1&dynres=0&post=0&batch=0`, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 900000, polling: 500 });
await page.evaluate(async (o) => {
	window.__T = await import("/tools/web/touchup_page.mjs");
	await window.__T.init(o);
	try { const C = await import("/src/engine/camera.js"); const T = window.__engine.THREE; C.CameraRig.active?.set({ pos: new T.Vector3(0.3, 4.5, 3.0), target: new T.Vector3(0.3, 0.9, -0.3), fov: 100, fStop: 16 }); } catch {}
}, { allow, viewCams: [], floatTol: 0.01, sinkTol: 0.01 });

const score = (cand, w, base) => page.evaluate(async ({ cand, w, base, focusR }) => {
	const D = window.__engine.director;
	D.setTouchups(cand ? base.concat([cand]) : base);
	let s = 0, n = 0;
	for (const t of w.times) {
		await window.__seek(t, 1);
		const r = window.__T.sample(t, { focus: w.focus, focusR });
		// hard constraint: a rat's root stays over its own support (a push past the counter front read as no_support)
		if (w.focus.startsWith("rat:")) { const P = D.ratObjects[w.focus.slice(4)].position, g = D.ground(P.x, P.z, P.y + 0.02, 0.05); if (!(g > 0) || Math.abs(g - P.y) > 0.015) { s += 0.08; n++; } }
		for (const x of r.issues) {
			if (x.allowed || (x.a !== w.focus && x.b !== w.focus)) continue;
			const v = x.depth ?? x.gap ?? (/overlap|stacked/.test(x.kind) ? 0.02 : /no_support/.test(x.kind) ? 0.05 : 0);
			if (v > 0.003) { s += v - 0.003; n++; }
		}
	}
	return { s, n };
}, { cand, w, base, focusR: opt.focusR });

const accepted = [];
let fixed = 0, unfixed = [];
const T0 = Date.now();
for (const [wi, w] of mine.slice(0, opt.max).entries()) {
	const [kind, id] = w.focus.split(":");
	const base = existing.entries.concat(accepted);
	const b0 = await score(null, w, base);
	if (b0.s < 1e-4) { console.error(`#${wi} ${w.focus} t${w.t0}-${w.t1}: already clean`); continue; }
	const cur = { [kind]: id, t0: Math.max(0, w.t0 - 2), t1: w.t1 + 2, dpos: [0, 0, 0], dyaw: 0, lift: 0, ...(kind === "obj" ? { ease: 0.6 } : {}), note: `touchup_search: ${w.kinds.join("/")} vs ${w.other}` };
	let best = b0.s;
	const clone = (c) => JSON.parse(JSON.stringify(c));
	const tryC = async (c) => { const r = await score(c, w, base); if (r.s < best - 1e-5) { best = r.s; Object.assign(cur, clone(c)); return true; } return false; };
	const steps = opt.wide ? [0.015, 0.035, 0.06, 0.08] : [0.015, 0.035, 0.06];
	for (let pass = 0; pass < opt.passes && best > 1e-4; pass++) {
		for (const ax of [0, 2]) for (const sgn of [1, -1]) for (const st of steps) { const c = clone(cur); c.dpos[ax] = +(cur.dpos[ax] + sgn * st).toFixed(3); if (Math.abs(c.dpos[ax]) > (opt.wide ? 0.08 : 0.06)) continue; if (await tryC(c) && best < 1e-4) break; }
		for (const l of [0.01, 0.025]) { if (best < 1e-4) break; const c = clone(cur); c.lift = l; await tryC(c); }
		if (kind === "rat") for (const y of [15, -15]) { if (best < 1e-4) break; const c = clone(cur); c.dyaw = cur.dyaw + y; if (Math.abs(c.dyaw) > 25) continue; await tryC(c); }
	}
	const gain = 1 - best / b0.s;
	if (gain >= opt.minGain) { accepted.push(clone(cur)); if (best < 1e-4) fixed++; else unfixed.push(`${w.focus} t${w.t0}-${w.t1} partial ${(gain * 100).toFixed(0)}%`); }
	else unfixed.push(`${w.focus} t${w.t0}-${w.t1} (${w.kinds.join("/")}) gain ${(gain * 100).toFixed(0)}%`);
	console.error(`#${wi}/${merged.length} ${w.focus} t${w.t0}-${w.t1} ${(b0.s * 1000).toFixed(0)} -> ${(best * 1000).toFixed(0)} mm·n  dpos ${cur.dpos} lift ${cur.lift} yaw ${cur.dyaw}  (${((Date.now() - T0) / 1000).toFixed(0)}s)`);
}
await browser.close(); server.close();
console.log(JSON.stringify({ windows: merged.length, accepted: accepted.length, fullyFixed: fixed, unfixed }, null, 1));
if (!opt.dry) { if (opt.base) existing.entries = []; existing.entries = existing.entries.concat(accepted); fs.writeFileSync(outPath, JSON.stringify(existing, null, 1) + "\n"); console.error(`wrote ${accepted.length} entries to ${opt.out}`); }
