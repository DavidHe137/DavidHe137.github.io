// Touch-up optimizer (SPEC §24c): for every failing row of a QA audit (tools/web/audit.mjs, claude/kitchen-v2-qa),
// search a small eased correction for the entity at fault -- a rat's root (dx, dz, lift, dyaw) or a resting object
// (dx, dz, lift) -- scoring candidates with QA's own interpenetration / float / sunk test (tools/web/touchup_page.mjs,
// a copy of audit_page.mjs with a `focus` option) on that window's sample times only, then appends the best entry to
// content/scene/touchups.json. The schedule and the bake are never touched; the director applies touch-ups after the
// bake as a pure function of cycle time.
//
//   node tools/touchup_search.mjs --audit <dir with audit.json> [--allow <audit_allow.json>] [--max 200] [--dry 1] [--objs 0]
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
// --needle T: the needle-drop rows of the break at T (recipe time frozen at T: an entry on [T-0.5, T+0.5] holds through the dance)
const NEEDLE = opt.needle ? Number(opt.needle) : null;
// --pokes 1: the poke-scenario rows, replayed with QA's fixed poke plan (absolute times, named rats; qa 57ac6bc)
const POKES = !!opt.pokes;
const PLAN = [[47, "porter_b", 1], [94, "cracker_2", 1], [101, "plater", 1], [108, "scallion_wash", 1], [116, "porter_a", 1], [124, "scorer", 1], [131, "cracker_1", 4]];
const rows = (A.episodes?.list || []).filter((e) => e.why && !/^(static_|zfight|no_director|nan|outside|audit_)/.test(e.kind) && (NEEDLE != null ? e.kind.startsWith("needle:") && String(e.worst?.scenario || "").startsWith(`needle@${NEEDLE}`) : POKES ? e.kind.startsWith("poke:") : !/^(needle|poke):/.test(e.kind))).map((e) => (NEEDLE != null ? { ...e, kind: e.kind.slice(7) } : POKES ? { ...e, kind: e.kind.slice(5) } : e));
const focusOf = (e) => {
	const ents = [e.a, e.b].filter(Boolean);
	const rat = ents.find((x) => /^rat:/.test(x)), obj = ents.find((x) => /^obj:/.test(x));
	if (opt.objs === 0) return rat || null; // --objs 0: rats only (the director ignores resting-object entries; a held one only slips out of the paw)
	if (/obj_float|prop_prop|held_vs_surface/.test(e.kind) && obj) return obj;
	if (opt.swap && /^rat_(rat|overlap|stacked)/.test(e.kind) && /^rat:/.test(e.a) && /^rat:/.test(e.b)) return e.b === rat ? e.a : e.b; // --swap: move the other rat of the pair
	return rat || obj || null;
};
const wins = [];
for (const e of rows) {
	const f = focusOf(e);
	if (!f) continue;
	// --only <regex on focus>, --tmin/--tmax: narrow the search to one entity / time span
	if (opt.only && !new RegExp(opt.only).test(f)) continue;
	// --skip <regex on "focus@t0">: windows whose accepted entry was pruned before (it added rows elsewhere)
	if (opt.skip && new RegExp(opt.skip).test(`${f}@${e.t0}`)) continue;
	if ((opt.tmin != null && e.t1 < opt.tmin) || (opt.tmax != null && e.t0 > opt.tmax)) continue;
	// off-grid: score every opt.scoreStep (default 2 s) across the window incl. the 2 s ease margins, not just the audit's step grid
	const times = []; for (let t = Math.max(0, e.t0 - 2); t <= e.t1 + 2 + 1e-6; t += opt.scoreStep || 2) times.push(+t.toFixed(2));
	if (POKES) { // the plan entry whose poke window holds this row: replay it whole
		const pl = PLAN.find(([pt, , n]) => e.t0 >= pt - 1 && e.t0 <= pt + n + 4);
		if (!pl) continue;
		const [pt, prat, pn] = pl;
		wins.push({ focus: f, kind: e.kind, other: e.a === f ? e.b : e.a, times: [], poke: { t: pt, rat: prat, n: pn }, t0: pt, t1: pt + pn + 3.5, e0: pt - 1, e1: pt + pn + 3.5 });
		continue;
	}
	wins.push({ focus: f, kind: e.kind, other: e.a === f ? e.b : e.a, times: NEEDLE != null ? times.filter((t) => t >= NEEDLE) : times, t0: e.t0, t1: e.t1, ...(NEEDLE != null ? { e0: NEEDLE - 0.5, e1: NEEDLE + 0.5 } : {}) });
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
await page.goto(`http://127.0.0.1:${server.address().port}/kitchen.html?t=${NEEDLE ?? (POKES ? 140 : 0)}${NEEDLE != null || POKES ? "&song=0" : ""}&quality=low&nointro=1&dynres=0&post=0&batch=0`, { waitUntil: "load" });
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
	const sampleTimes = [];
	if (w.poke) { // replay the plan entry: poke n times 1 s apart, sample each reaction at +0.4/+1.0 and the settle at +2.5/+3.5
		const R = D.rats.includes(w.poke.rat) ? w.poke.rat : D.rats.slice().sort().find((r) => r > w.poke.rat) || D.rats[0];
		for (let j = 0; j < w.poke.n; j++) { const tp = w.poke.t + j; sampleTimes.push({ poke: R, tp }); sampleTimes.push({ t: tp + 0.4 }); sampleTimes.push({ t: tp + 1.0 }); }
		sampleTimes.push({ t: w.poke.t + w.poke.n - 1 + 2.5 }); sampleTimes.push({ t: w.poke.t + w.poke.n - 1 + 3.5 });
	} else for (const t of w.times) sampleTimes.push({ t });
	for (const st of sampleTimes) {
		if (st.poke) { await window.__seek(st.tp, 1); D.poke(st.poke, { point: window.__engine.camera.position.clone() }); continue; }
		const t = st.t;
		await window.__seek(t, 1);
		const r = window.__T.sample(t, { focus: w.focus, focusR });
		// hard constraint: a rat's root stays over its own support (a push past the counter front read as no_support)
		if (w.focus.startsWith("rat:")) { const P = D.ratObjects[w.focus.slice(4)].position, g = D.ground(P.x, P.z, P.y + 0.02, 0.05); if (!(g > 0) || Math.abs(g - P.y) > 0.015) { s += 0.03; n++; } } // a penalty, not a reject (lift may fix a sunk root)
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
async function searchOne(w, focus, base, label) {
	const [kind, id] = focus.split(":");
	const ww = { ...w, focus };
	const b0 = await score(null, ww, base);
	if (b0.s < 1e-4) return { b0: 0, best: 0, entry: null };
	const cur = { [kind]: id, t0: w.e0 ?? Math.max(0, w.t0 - 2), t1: w.e1 ?? w.t1 + 2, dpos: [0, 0, 0], dyaw: 0, lift: 0, ...(kind === "obj" ? { ease: 0.6 } : {}), note: `touchup_search: ${w.kinds.join("/")} ${label}` };
	let best = b0.s;
	const clone = (c) => JSON.parse(JSON.stringify(c));
	const tryC = async (c) => { const r = await score(c, ww, base); if (r.s < best - 1e-5) { best = r.s; Object.assign(cur, clone(c)); return true; } return false; };
	const lim = kind === "obj" ? 0.12 : opt.wide ? 0.08 : 0.06;
	const steps = kind === "obj" ? [0.02, 0.05, 0.09, 0.12] : opt.wide ? [0.015, 0.035, 0.06, 0.08] : [0.015, 0.035, 0.06];
	for (let pass = 0; pass < opt.passes && best > 1e-4; pass++) {
		for (const ax of [0, 2]) for (const sgn of [1, -1]) for (const st of steps) { const c = clone(cur); c.dpos[ax] = +(cur.dpos[ax] + sgn * st).toFixed(3); if (Math.abs(c.dpos[ax]) > lim) continue; if (await tryC(c) && best < 1e-4) break; }
		for (const l of [-0.02, -0.01, 0.01, 0.025, 0.04]) { if (best < 1e-4) break; const c = clone(cur); c.lift = l; await tryC(c); }
		for (const y of kind === "rat" ? [15, -15] : [30, -30]) { if (best < 1e-4) break; const c = clone(cur); c.dyaw = cur.dyaw + y; if (Math.abs(c.dyaw) > (kind === "rat" ? 25 : 60)) continue; await tryC(c); }
	}
	return { b0: b0.s, best, entry: 1 - best / b0.s >= opt.minGain ? clone(cur) : null };
}
for (const [wi, w] of mine.slice(0, opt.max).entries()) {
	let base = existing.entries.concat(accepted);
	const r1 = await searchOne(w, w.focus, base, `vs ${w.other}`);
	if (r1.b0 === 0) { console.error(`#${wi} ${w.focus} t${w.t0}-${w.t1}: already clean`); continue; }
	if (r1.entry) { accepted.push(r1.entry); base = base.concat([r1.entry]); }
	let line = `${w.focus} ${(r1.b0 * 1000).toFixed(0)}->${(r1.best * 1000).toFixed(0)}`;
	// both sides of a pair: the object (bowl, dish, jar, slid up to 12 cm / turned) or the other rat, from the improved state
	if (r1.best > 1e-4 && w.other && (opt.objs === 0 ? /^rat:/ : /^(rat|obj):/).test(w.other)) {
		const r2 = await searchOne(w, w.other, base, `(other side of ${w.focus})`);
		if (r2.entry) accepted.push(r2.entry);
		line += `; ${w.other} ${(r2.b0 * 1000).toFixed(0)}->${(r2.best * 1000).toFixed(0)}`;
		if (r2.best < 1e-4) fixed++; else unfixed.push(`${w.focus}/${w.other} t${w.t0}-${w.t1}`);
	} else if (r1.best < 1e-4) fixed++; else unfixed.push(`${w.focus} t${w.t0}-${w.t1} (${w.kinds.join("/")})`);
	console.error(`#${wi}/${mine.length} t${w.t0}-${w.t1} ${line} mm·n (${((Date.now() - T0) / 1000).toFixed(0)}s)`);
}
await browser.close(); server.close();
console.log(JSON.stringify({ windows: merged.length, accepted: accepted.length, fullyFixed: fixed, unfixed }, null, 1));
if (!opt.dry) { if (opt.base) existing.entries = []; existing.entries = existing.entries.concat(accepted); fs.writeFileSync(outPath, JSON.stringify(existing, null, 1) + "\n"); console.error(`wrote ${accepted.length} entries to ${opt.out}`); }
