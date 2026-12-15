// QA "zero sloppiness" audit (SPEC §24c). Deterministic over the whole cycle via ?t= / window.__seek.
//
//   node tools/web/audit.mjs [--root <checkout>] [--label baseline] [--step 2] [--t0 0] [--t1 720]
//        [--workers 2] [--shotEvery 6] [--cams default,counter] [--flicker 60,300,600] [--closeups 40]
//        [--phases geo,render] [--quality low] [--extra "&rats=12"]
//
// --root lets you audit another branch's worktree (git worktree add ../wt origin/<branch>); the in-page
// half (/__qa/audit_page.mjs) is always served from this checkout.
//
// Phase "geo" (W parallel pages, ?batch=0&post=0, small viewport): every `step` s of cycle time runs
// audit_page.sample(t): BVH interpenetration (rat<->prop, prop<->prop, rat<->rat, held object vs holder /
// surfaces), rat float/sunk/stacked (check_scene logic + director.stateOf exemptions), resting objects
// floating, outside-the-set, object teleports, rat jumps, idle stretches > 20 s; plus a one-off static
// prop<->prop/kitchen pass with z-fighting hints (coplanar same-facing faces of different materials).
// Phase "render" (1 page, production settings): contact-sheet frames for every camera every `shotEvery` s,
// a per-frame pixel hook (black/NaN blocks), and flicker probes (consecutive frames at fixed t, frozen and
// live) over the window/background region. Then close-ups of the worst issue groups.
//
// Output: <out>/audit.json (groups + every raw record), <out>/report.md, <out>/sheet_<cam>_<n>.jpg,
// <out>/issues/<n>.jpg. Allowlist: tools/web/audit_allow.json [{a, b, kind, reason}] (regexes; every
// entry needs a reason). Exit code 1 when any non-allowed issue remains.
import fs from "node:fs";
import path from "node:path";
import { openKitchen, repoRoot } from "./audit_lib.mjs";

const opt = { root: repoRoot, label: "run", step: 2, t0: 0, t1: "auto", workers: 2, shotEvery: 8, cams: "default,counter", flicker: "60,300,600", closeups: 0, crops: 20, phases: "geo,render,budget,scenarios", quality: "low", extra: "", out: "", w: 480, h: 300 };
const av = process.argv.slice(2);
for (let i = 0; i < av.length; i += 2) { const k = av[i].replace(/^--/, ""); opt[k] = isNaN(Number(av[i + 1])) || av[i + 1] === "" ? av[i + 1] : Number(av[i + 1]); }
opt.root = path.resolve(opt.root);
const out = path.resolve(opt.out || path.join(repoRoot, "docs/shots/qa", String(opt.label)));
fs.mkdirSync(path.join(out, "issues"), { recursive: true });
const phases = new Set(String(opt.phases).split(","));
const allow = JSON.parse(fs.readFileSync(path.join(repoRoot, "tools/web/audit_allow.json"), "utf8")).filter((a) => a.reason);
const T0 = Date.now();
const initOpts = { allow, viewCams: String(opt.viewCams ?? "default,counter,wide").split(","), floatTol: 0.01, sinkTol: 0.01 };
const log = (...a) => console.error(`[audit ${((Date.now() - T0) / 1000).toFixed(0)}s]`, ...a);
// cycle length: director.duration (720 s on 8a58cdf, 535 s on director v2) unless --t1 is given
let times = [];
const makeTimes = (t1) => { times = []; for (let t = opt.t0; t < t1 - 1e-6; t += opt.step) times.push(+t.toFixed(2)); return times; };
if (opt.t1 === "auto") {
	const k = await openKitchen({ root: opt.root, query: `t=0&quality=low&nointro=1&dynres=0&post=0&batch=0${opt.extra}`, w: 160, h: 100 });
	opt.t1 = k.ready ? await k.page.evaluate(() => window.__engine?.director?.duration || 720) : 720;
	opt.budgetProbe = k.ready ? { net: k.net, load: k.log.load } : null;
	await k.close();
	log(`cycle ${opt.t1} s`);
}
makeTimes(opt.t1);
const q = (extra = "") => `t=${opt.t0}&quality=${opt.quality}&nointro=1&dynres=0${opt.extra}${extra}`;
let commit = "?"; try { commit = fs.readFileSync(path.join(opt.root, ".git"), "utf8"); } catch {}
try { const { execSync } = await import("node:child_process"); commit = execSync("git rev-parse --short HEAD", { cwd: opt.root }).toString().trim() + " " + execSync("git rev-parse --abbrev-ref HEAD", { cwd: opt.root }).toString().trim(); } catch {}

// ---------------- geometry workers ----------------
async function geoWorker(wi, chunk, withStatic) {
	const k = await openKitchen({ root: opt.root, query: q("&batch=0&post=0"), w: 400, h: 250 });
	if (!k.ready) { await k.close(); return { wi, ready: false, log: k.log, samples: [], statics: [] }; }
	const info = await k.page.evaluate(async (o) => { window.__A = await import("/__qa/audit_page.mjs"); return window.__A.init(o); }, initOpts);
	// overview camera: every rat on screen, so the renderer refreshes every skeleton (culled rats skin stale)
	await k.page.evaluate(async () => { try { const C = await import("/src/engine/camera.js"); const T = window.__engine.THREE; C.CameraRig.active?.set({ pos: new T.Vector3(0.3, 4.5, 3.0), target: new T.Vector3(0.3, 0.9, -0.3), fov: 100, fStop: 16 }); } catch {} });
	const statics = withStatic ? await k.page.evaluate(() => window.__A.staticCheck()) : [];
	const samples = [];
	for (const t of chunk) {
		await k.page.evaluate((t) => window.__seek(t, 1), t);
		samples.push(await k.page.evaluate((t) => window.__A.sample(t), t));
		if (samples.length % 30 === 0) log(`geo#${wi} ${samples.length}/${chunk.length} (t=${t})`);
	}
	const res = { wi, ready: true, info, log: k.log, loadMs: k.loadMs, samples, statics };
	await k.close();
	return res;
}

// ---------------- render page ----------------
async function renderPhase() {
	const k = await openKitchen({ root: opt.root, query: q(), w: opt.w, h: opt.h });
	if (!k.ready) { await k.close(); return { ready: false, log: k.log }; }
	const { page } = k;
	const camInfo = await page.evaluate(async (o) => {
		window.__A = await import("/__qa/audit_page.mjs");
		await window.__A.init(o);
		window.__A.installFrameHook({ block: 16 });
		window.__TPL = window.__A.templateCheck();
		try { window.__CAM = await import("/src/engine/camera.js"); } catch (e) { return { err: e.message }; }
		return { bookmarks: Object.keys(window.__CAM.BOOKMARKS || {}), rig: !!window.__CAM.CameraRig?.active };
	}, initOpts);
	const setCam = (name) => page.evaluate((name) => {
		const C = window.__CAM, rig = C?.CameraRig?.active, b = C?.BOOKMARKS?.[name];
		if (!rig || !b) return false;
		rig.set(b);
		return true;
	}, name);
	const setPose = (pose) => page.evaluate((p) => {
		const T = window.__engine.THREE, rig = window.__CAM?.CameraRig?.active;
		if (!rig) return false;
		rig.set({ pos: new T.Vector3(...p.pos), target: new T.Vector3(...p.target), fov: p.fov, fStop: 11, focus: p.focus });
		return true;
	}, pose);
	const cams = String(opt.cams).split(",");
	const frames = {}, glitches = [];
	for (const c of cams) frames[c] = [];
	const checkStats = (stats, ctx) => {
		for (const s of stats) {
			const { bw, bh, lum, black } = s;
			let mean = 0; for (const l of lum) mean += l; mean /= lum.length;
			if (mean < 3) { glitches.push({ ...ctx, kind: "black_frame", frame: s.f, mean: +mean.toFixed(1) }); continue; }
			const blocks = [];
			for (let y = 0; y < bh; y++) for (let x = 0; x < bw; x++) {
				const k_ = y * bw + x;
				if (black[k_] < 0.9) continue;
				let nb = 0, nn = 0;
				for (const [dx, dy] of [[-2, 0], [2, 0], [0, -2], [0, 2]]) { const xx = x + dx, yy = y + dy; if (xx >= 0 && yy >= 0 && xx < bw && yy < bh) { nb += lum[yy * bw + xx]; nn++; } }
				if (nn && nb / nn > 18) blocks.push([x * 16, y * 16]);
			}
			if (blocks.length) glitches.push({ ...ctx, kind: "black_block", frame: s.f, blocks: blocks.length, px: blocks.slice(0, 6) });
		}
	};
	let shots = 0;
	for (const t of times.filter((t) => Math.abs(t / opt.shotEvery - Math.round(t / opt.shotEvery)) < 1e-6)) {
		for (const c of cams) {
			if (!(await setCam(c))) { if (shots === 0) log(`camera '${c}' unavailable; using whatever the page shows`); }
			await page.evaluate(() => window.__A.hookOn(true));
			await page.evaluate((t) => window.__seek(t, 3), t);
			const st = await page.evaluate(() => window.__A.hookOn(false));
			checkStats(st, { t, cam: c });
			frames[c].push({ t, jpg: (await k.shot("jpeg", 70)).toString("base64") });
			shots++;
		}
		if (shots % 40 === 0) log(`render ${shots} shots (t=${t})`);
	}
	// flicker: consecutive frames at fixed t over the window region, frozen and live
	const flicker = [];
	for (const t of String(opt.flicker).split(",").filter(Boolean).map(Number)) for (const c of [cams[0], "window"]) {
		if (!(await setCam(c))) continue;
		await page.evaluate((t) => window.__seek(t, 4), t);
		const rect = await page.evaluate(() => window.__A.windowRect());
		if (!rect) continue;
		for (const live of [false, true]) {
			const st = await page.evaluate(async ({ t, live }) => {
				const E = window.__engine;
				window.__A.hookOn(true);
				if (live) { E.time.frozen = null; await new Promise((r) => { const f0 = window.__frames; const chk = () => (window.__frames >= f0 + 24 ? r() : requestAnimationFrame(chk)); chk(); }); E.time.frozen = t; }
				else await window.__seek(t, 24);
				return window.__A.hookOn(false);
			}, { t, live });
			checkStats(st, { t, cam: c, flicker: live ? "live" : "frozen" });
			// per block in the window rect: |x_f - median(neighbours)| outliers
			const B = 16, s0 = st[0];
			if (!s0) continue;
			const bx0 = Math.floor(rect[0] / B), bx1 = Math.ceil(rect[2] / B), by0 = Math.floor(rect[1] / B), by1 = Math.ceil(rect[3] / B);
			let worst = { d: 0 }, outliers = 0;
			const series = [];
			for (let f = 0; f < st.length; f++) { let m = 0, n = 0; for (let y = by0; y < by1; y++) for (let x = bx0; x < bx1; x++) { const v = st[f].lum[y * s0.bw + x]; if (v != null) { m += v; n++; } } series.push(n ? m / n : 0); }
			for (let f = 2; f < st.length - 2; f++) for (let y = by0; y < by1; y++) for (let x = bx0; x < bx1; x++) {
				const k_ = y * s0.bw + x, nb = [st[f - 2], st[f - 1], st[f + 1], st[f + 2]].map((s) => s.lum[k_]).sort((a, b) => a - b);
				const med = (nb[1] + nb[2]) / 2, spread = Math.abs(nb[3] - nb[0]), d = Math.abs(st[f].lum[k_] - med);
				if (d > Math.max(30, 3 * spread)) { outliers++; if (d > worst.d) worst = { d: +d.toFixed(1), frame: f, block: [x * B, y * B], v: st[f].lum[k_], med }; }
			}
			const rec = { t, cam: c, mode: live ? "live" : "frozen", rect, frames: st.length, outliers, worst, meanSeries: series.map((x) => +x.toFixed(1)) };
			flicker.push(rec);
			if (outliers) glitches.push({ t, cam: c, kind: "flicker", flicker: rec.mode, outliers, worst });
		}
	}
	const defaultPos = await page.evaluate(() => { const b = window.__CAM?.BOOKMARKS?.default; return b ? b.pos.toArray() : null; });
	for (const x of await page.evaluate(() => window.__TPL || [])) glitches.push({ ...x, cam: "-" });
	// live playback (no seeking) across a window, e.g. 320-420: exercises the per-frame paths (batched clones,
	// director update(dt)) that __seek skips. Pixel hook on every frame; page errors are collected by the harness.
	let live = null;
	if (opt.live) {
		const [L0, L1] = String(opt.live).split("-").map(Number);
		await setCam(cams[0]);
		const res = await page.evaluate(async ({ L0, L1, wall, speed }) => {
			const E = window.__engine, T0 = performance.now(), f0 = window.__frames;
			await window.__seek(L0, 2);
			E.time.frozen = null; E.time.t = L0; E.time.speed = speed; // dt is capped at 0.1 s/frame; SwiftShader frames are slow
			window.__A.hookOn(true);
			const stats = [];
			await new Promise((r) => { const chk = () => { const s = window.__A.drainFrames(); stats.push(...s.slice(-1)); if (E.time.t >= L1 || performance.now() - T0 > wall) r(); else setTimeout(chk, 500); }; chk(); });
			const rest = window.__A.hookOn(false);
			const reached = E.time.t; E.time.frozen = reached; E.time.speed = 1;
			return { reached: +reached.toFixed(1), frames: window.__frames - f0, wallS: Math.round((performance.now() - T0) / 1000), stats: stats.concat(rest) };
		}, { L0, L1, wall: Number(opt.liveWallS ?? 420) * 1000, speed: Number(opt.liveSpeed ?? 3) });
		checkStats(res.stats, { t: L0, cam: cams[0], flicker: "live-run" });
		live = { from: L0, to: L1, reached: res.reached, frames: res.frames, wallS: res.wallS };
	}
	return { ready: true, defaultPos, k, page, setPose, setCam, camInfo, frames, glitches, flicker, live, log: k.log, loadMs: k.loadMs };
}

// ---------------- run ----------------
const geoP = phases.has("geo") ? (() => {
	const W = Math.max(1, opt.workers), per = Math.ceil(times.length / W), jobs = [];
	for (let i = 0; i < W; i++) jobs.push(geoWorker(i, times.slice(i * per, (i + 1) * per), i === 0));
	return Promise.all(jobs);
})() : Promise.resolve([]);
const renP = phases.has("render") ? renderPhase() : Promise.resolve(null);
// §25f scenarios: a needle drop mid-recipe (?song=0 starts a scripted dance break at T; __seek(T+x) is song
// time x), sampled through the break with the same gates. Pokes: run when director.poke(id) exists.
const OVERVIEW = async (page) => page.evaluate(async () => { try { const C = await import("/src/engine/camera.js"); const T = window.__engine.THREE; C.CameraRig.active?.set({ pos: new T.Vector3(0.3, 4.5, 3.0), target: new T.Vector3(0.3, 0.9, -0.3), fov: 100, fStop: 16 }); } catch {} });
async function scenarioPage(T, withPokes) {
	const k = await openKitchen({ root: opt.root, query: `t=${T}&song=0&quality=${opt.quality}&nointro=1&dynres=0&batch=0&post=0${opt.extra}`, w: 400, h: 250 });
	if (!k.ready) { await k.close(); return { ready: false, log: k.log, samples: [] }; }
	await k.page.evaluate(async (o) => { window.__A = await import("/__qa/audit_page.mjs"); return window.__A.init(o); }, initOpts);
	await OVERVIEW(k.page); // every rat on screen so every skeleton is fresh
	const samples = [];
	let pokePlan = null;
	for (let x = 0; x <= Number(opt.danceS ?? 60); x += opt.step) {
		await k.page.evaluate((t) => window.__seek(t, 1), T + x);
		const s = await k.page.evaluate((t) => window.__A.sample(t), T + x);
		for (const i of s.issues) i.scenario = `needle@${T}+${x}`;
		samples.push(s);
	}
	// pokes (§25f): seeded random rats at random times before the break, plus one rat poked 4x in a row
	// (escalation); sample through each reaction with the same gates
	const hasPoke = await k.page.evaluate(() => typeof window.__engine?.director?.poke === "function");
	if (withPokes && hasPoke) {
		// FIXED schedule (absolute seconds, rats by name) so the scenario rows don't move when the cycle length
		// or the roster changes; a rat that is no longer in the roster is replaced by the next one alphabetically
		const rats = (await k.page.evaluate(() => window.__engine.director.rats)).slice().sort();
		const pick = (name) => rats.includes(name) ? name : rats.find((r) => r > name) || rats[0];
		const PLAN = [[47, "porter_b", 1], [94, "cracker_2", 1], [101, "plater", 1], [108, "scallion_wash", 1], [116, "porter_a", 1], [124, "scorer", 1], [131, "cracker_1", 4]];
		const plan = PLAN.filter(([t]) => t < T - 6).map(([t, r, n]) => ({ t, rats: [pick(r)], n }));
		for (const p of plan) {
			const id = p.rats[0];
			for (let j = 0; j < p.n; j++) {
				const tp = p.t + j * 1.0;
				const reacted = await k.page.evaluate(({ tp, id }) => window.__seek(tp, 1).then(() => window.__engine.director.poke(id, { point: window.__engine.camera.position.clone() })), { tp, id });
				if (j === 0) p.reacted = !!reacted;
				for (const dt of [0.4, 1.0]) {
					await k.page.evaluate((t) => window.__seek(t, 1), tp + dt);
					const s = await k.page.evaluate((t) => window.__A.sample(t), tp + dt);
					for (const i of s.issues) i.scenario = `poke:${id}x${j + 1}@${tp}`;
					samples.push(s);
				}
			}
			for (const dt of [2.5, 3.5]) { // after the reaction: back on the baked cycle
				const t = p.t + (p.n - 1) + dt;
				await k.page.evaluate((t) => window.__seek(t, 1), t);
				const s = await k.page.evaluate((t) => window.__A.sample(t), t);
				for (const i of s.issues) i.scenario = `poke:${id}-after@${p.t}`;
				samples.push(s);
			}
		}
		pokePlan = plan;
	}
	const res = { ready: true, T, hasPoke, pokePlan, log: k.log, samples };
	await k.close();
	return res;
}
// needle drops at several cycle fractions (--needles 0.2,0.5,0.8), pokes on the first page
async function scenarioPhase() {
	// FIXED absolute needle times (not cycle fractions), clipped to the cycle
	const Ts = String(opt.needles ?? "140,350,560").split(",").map(Number).filter((t) => t < opt.t1 - 60);
	const pages = [];
	for (let i = 0; i < Ts.length; i++) pages.push(await scenarioPage(Ts[i], i === 0));
	return { ready: pages.every((p) => p.ready), T: Ts.join(","), hasPoke: pages[0]?.hasPoke, pokePlan: pages[0]?.pokePlan, log: { warnings: pages.flatMap((p) => p.log?.warnings || []), errors: pages.flatMap((p) => p.log?.errors || []) }, samples: pages.flatMap((p) => p.samples) };
}
const scnP = phases.has("scenarios") ? scenarioPhase() : Promise.resolve(null);
const [geo, ren, scn] = await Promise.all([geoP, renP, scnP]);
if (scn) geo.push({ ...scn, statics: [] });
log("phases done");

// ---------------- budget (SPEC §25a): one page at the page's default quality ----------------
let budget = null;
if (phases.has("budget")) {
	const k = await openKitchen({ root: opt.root, query: `t=${opt.t0 + 30}&nointro=1${opt.extra}`, w: 1280, h: 800 });
	if (k.ready) {
		await k.page.evaluate(async () => { const C = await import("/src/engine/camera.js"); const r = C.CameraRig?.active; if (r && C.BOOKMARKS.default) r.set(C.BOOKMARKS.default); await window.__seek(window.__engine.time.t, 4); });
		const info = await k.page.evaluate(() => { const r = window.__engine.renderer, i = r.info; return { calls: i.render.calls, triangles: i.render.triangles, programs: i.programs?.length ?? null, geometries: i.memory.geometries, textures: i.memory.textures, quality: typeof window.__engine.quality === "string" ? window.__engine.quality : window.__engine.quality?.name || window.__engine.quality?.tier || JSON.stringify(window.__engine.tier ?? null), stats: window.__stats ? { calls: window.__stats.calls, tris: window.__stats.tris, load: window.__stats.load } : null }; });
		const top = Object.entries(k.net.byUrl).sort((a, b) => b[1] - a[1]).slice(0, 12).map(([u, b]) => [u.slice(0, 90), +(b / 1e6).toFixed(2)]);
		budget = { mb: +(k.net.bytes / 1e6).toFixed(2), top, fetchedTwice: Object.keys(k.net.repeats).filter((u) => k.net.byUrl[u] > 1e5), ...info, loadLine: k.log.load, loadMs: k.loadMs, limits: { mb: 5, calls: 150, programs: 30, triangles: 300000 } };
		budget.fails = [budget.mb > 5 && `transfer ${budget.mb} MB > 5`, info.calls > 150 && `draw calls ${info.calls} > 150`, info.programs > 30 && `programs ${info.programs} > 30`, info.triangles > 300000 && `triangles ${info.triangles} > 300k`].filter(Boolean);
	} else budget = { ready: false };
	await k.close();
	log("budget", JSON.stringify({ mb: budget.mb, calls: budget.calls, programs: budget.programs, triangles: budget.triangles }));
}

// ---------------- group issues ----------------
const raw = [];
for (const x of ren?.glitches || []) if (x.kind === "visible_template") raw.push(x);
for (const g of geo) { for (const x of g.statics || []) raw.push(x); for (const s of g.samples) for (const x of s.issues) raw.push(x); }
const SEV = { held_vs_holder: 3, held_vs_surface: 3, rat_prop: 3, prop_prop: 3, rat_rat: 3, rat_stacked: 3, rat_overlap: 2, rat_sunk: 3, rat_float: 3, obj_float: 3, obj_no_support: 3, no_support: 3, outside_set: 3, nan_position: 4, teleport: 3, rat_jump: 2, long_idle: 2, static_prop_prop: 2, zfight_hint: 1, visible_template: 1, audit_stale_skin: 1 };
const groups = new Map();
for (const x of raw) {
	const scen = x.scenario ? x.scenario.split(/[:@]/)[0] : "";
	const key = [x.kind, x.a || "", x.b || "", scen, x.allowed ? "allowed" : ""].join("|");
	let g = groups.get(key);
	if (!g) groups.set(key, (g = { kind: scen ? scen + ":" + x.kind : x.kind, a: x.a, b: x.b, count: 0, first: x.t, last: x.t, times: [], worst: x, allowed: x.allowed || false }));
	g.count++; g.first = Math.min(g.first, x.t); g.last = Math.max(g.last, x.t); g.times.push(x.t);
	if ((x.depth ?? x.gap ?? x.dist ?? x.dur ?? 0) > (g.worst.depth ?? g.worst.gap ?? g.worst.dist ?? g.worst.dur ?? 0)) g.worst = x;
}
const ranges = (ts) => { const s = [...new Set(ts)].sort((a, b) => a - b), r = []; for (const t of s) { const l = r[r.length - 1]; if (l && t - l[1] <= opt.step + 1e-6) l[1] = t; else r.push([t, t]); } return r.map(([a, b]) => (a === b ? `${a}` : `${a}-${b}`)).join(","); };
for (const g of groups.values()) { g.ranges = ranges(g.times); g.dur = +(g.count * opt.step).toFixed(1); delete g.times; g.sev = SEV[g.kind.replace(/^(needle|poke):/, "")] ?? 2; g.conf = g.worst.conf || "high"; g.score = (g.conf === "verify" ? -15 : 0) + g.sev * 10 + Math.min(10, (g.worst.depth || g.worst.gap || 0) * 300) + Math.min(5, g.count / 10); }
if (ren?.glitches) for (const x of ren.glitches) {
	if (x.kind === "visible_template") continue;
	const key = [x.kind, x.cam, x.flicker || ""].join("|");
	let g = groups.get(key);
	if (!g) groups.set(key, (g = { kind: x.kind, a: "cam:" + x.cam, b: x.flicker || "", count: 0, first: x.t, last: x.t, worst: x, sev: 4, score: 45, ranges: "" }));
	g.count++; g.last = Math.max(g.last, x.t); g.ranges += (g.ranges ? "," : "") + x.t;
}
const list = [...groups.values()].sort((a, b) => b.score - a.score);
const open = list.filter((g) => !g.allowed);

// ---------------- episodes: what a viewer would actually see ----------------
// one episode = one (kind, a, b, scenario) run of consecutive samples (gaps <= 2 steps). Visible = the seam is on
// screen and unoccluded in a viewer camera (default/counter) in at least one sample. Rank by depth x visible time.
const EPS = [];
{
	const byKey = new Map();
	for (const x of raw) {
		if (x.allowed || x.kind === "visible_template" || x.kind === "zfight_hint" || x.kind === "audit_stale_skin" || x.kind === "long_idle") continue;
		const scen = x.scenario ? x.scenario.split(/[:@]/)[0] : "";
		const key = [x.kind, x.a || "", x.b || "", scen].join("|");
		(byKey.get(key) || byKey.set(key, []).get(key)).push(x);
	}
	for (const [key, L] of byKey) {
		L.sort((p, q) => p.t - q.t);
		let cur = null;
		const close = () => { if (cur) EPS.push(cur); cur = null; };
		for (const x of L) {
			if (cur && x.t - cur.t1 > 2 * opt.step + 1e-6) close();
			if (!cur) cur = { key, kind: (x.scenario ? x.scenario.split(/[:@]/)[0] + ":" : "") + x.kind, a: x.a, b: x.b, t0: x.t, t1: x.t, n: 0, nVis: 0, cams: new Set(), depth: 0, visDepth: 0, worst: x, visWorst: null };
			cur.t1 = x.t; cur.n++;
			const d = x.depth ?? x.gap ?? 0.02; // non-metric kinds (no_support, outside, teleport) count as 2 cm
			cur.depth = Math.max(cur.depth, d);
			if (d >= (cur.worst.depth ?? cur.worst.gap ?? 0)) cur.worst = x;
			if (x.vis?.length) { cur.nVis++; x.vis.forEach((c) => cur.cams.add(c)); if (d >= cur.visDepth) { cur.visDepth = d; cur.visWorst = x; } }
		}
		close();
	}
	for (const e of EPS) {
		e.dur = +((e.t1 - e.t0) + opt.step).toFixed(1);
		e.visDur = +(e.nVis * opt.step).toFixed(1);
		e.cams = [...e.cams];
		e.visible = e.nVis > 0 && e.visDepth >= 0.004;
		e.score = +(e.visDepth * 1000 * Math.sqrt(e.visDur)).toFixed(1);
		e.hiddenDeep = !e.visible && e.depth >= 0.01;
	}
	EPS.sort((p, q) => q.score - p.score);
}
const visEps = EPS.filter((e) => e.visible);
// ---------------- DONE gate (orchestrator 2026-12-15) ----------------
// (a) visible episodes >= 10 mm (non-allowlisted); floats/sunk/no-support >= 10 mm count visible or not
// (c) props hidden inside furniture: prop x kitchen / held x surface >= 10 mm, even when not visible
// (e) render: black frames/blocks, frozen-mode flicker, page errors, director warnings
const isSupport = (k) => /(float|sunk|no_support)$/.test(k);
const gateFails = EPS.filter((e) => {
	const k = e.kind.replace(/^\w+:/, "");
	if (e.visible && e.visDepth >= 0.01) return (e.why = "visible >= 10 mm");
	if (isSupport(k) && e.depth >= 0.01) return (e.why = "float/sunk >= 10 mm");
	if (/^(prop_prop|held_vs_surface|static_prop_prop)$/.test(k) && (e.a === "kitchen" || e.b === "kitchen" || /^prop:/.test(e.a || "") || /^prop:/.test(e.b || "")) && e.depth >= 0.01) return (e.why = "prop inside furniture");
	return false;
});

log(`episodes: ${EPS.length}, visible ${visEps.length}, hidden >=1cm ${EPS.filter((e) => e.hiddenDeep).length}`);
// crops: the viewer's own camera at the worst visible sample, clipped around the seam, ring drawn
if (ren?.ready) {
	await ren.page.setViewportSize({ width: 800, height: 500 });
	let n = 0;
	for (const e of gateFails.filter((x) => x.visible).concat(visEps.filter((x) => !gateFails.includes(x))).slice(0, Number(opt.crops ?? 20))) {
		const w = e.visWorst, cam = w.vis[0], P = w.seam || w.at;
		try {
			await ren.setCam(cam);
			await ren.page.evaluate((t) => window.__seek(t, 3), w.t);
			const [x, y] = await ren.page.evaluate((P) => { const [x, y] = window.__A.project(P); const m = document.createElement("div"); m.id = "__qa_mark"; m.style.cssText = `position:fixed;left:${x - 12}px;top:${y - 12}px;width:20px;height:20px;border:2px solid #f0f;border-radius:50%;z-index:99999;pointer-events:none`; document.body.appendChild(m); return [x, y]; }, P);
			const cw = 280, ch = 175, cx = Math.max(0, Math.min(800 - cw, x - cw / 2)), cy = Math.max(0, Math.min(500 - ch, y - ch / 2));
			const shot = await ren.k.cdp.send("Page.captureScreenshot", { format: "jpeg", quality: 85, clip: { x: cx, y: cy, width: cw, height: ch, scale: 2 } });
			const f = `episodes/${String(++n).padStart(2, "0")}_${e.kind.replace(/[^\w]+/g, "-")}_${(e.a || "").replace(/[^\w]+/g, "-")}_${(e.b || "").replace(/[^\w]+/g, "-")}_t${w.t}.jpg`.slice(0, 120);
			fs.mkdirSync(path.join(out, "episodes"), { recursive: true });
			fs.writeFileSync(path.join(out, f), Buffer.from(shot.data, "base64"));
			await ren.page.evaluate(() => document.getElementById("__qa_mark")?.remove());
			e.crop = f;
		} catch (er) { log(`crop failed: ${er.message.split("\n")[0]}`); }
	}
}

// ---------------- close-ups of the worst groups (render page) ----------------
if (ren?.ready) {
	let n = 0;
	await ren.page.setViewportSize({ width: 800, height: 500 });
	for (const g of open) {
		if (n >= opt.closeups) break;
		const w = g.worst;
		if (!w.at || g.kind === "visible_template" || g.kind === "long_idle") continue;
		const at = w.at, d = g.kind === "zfight_hint" || g.kind === "static_prop_prop" ? 0.5 : 0.26;
		try {
		// look from the default camera's side (what the audience sees) unless something blocks the view
		const pose = await ren.page.evaluate(({ at, d, from, ents, meshes, t }) => window.__seek(t, 1).then(() => window.__A.closeupPose(at, d, from, ents, meshes)), { at, d, from: ren.defaultPos, ents: [g.a, g.b].filter(Boolean), meshes: [w.aMesh, w.bMesh].filter(Boolean), t: w.t ?? 0 });
		if (!(await ren.setPose(pose))) break;
		await ren.page.evaluate((t) => window.__seek(t, 3), w.t ?? 0);
		await ren.page.evaluate((at) => { const [x, y] = window.__A.project(at); const m = document.createElement("div"); m.id = "__qa_mark"; m.style.cssText = `position:fixed;left:${x - 14}px;top:${y - 14}px;width:24px;height:24px;border:2px solid #f0f;border-radius:50%;z-index:99999;pointer-events:none`; document.body.appendChild(m); }, at);
		const f = `issues/${String(++n).padStart(2, "0")}_${g.kind}_${(g.a || "").replace(/[^\w]+/g, "-")}_${(g.b || "").replace(/[^\w]+/g, "-")}.jpg`.slice(0, 120);
		fs.writeFileSync(path.join(out, f), await ren.k.shot("jpeg", 80));
		await ren.page.evaluate(() => document.getElementById("__qa_mark")?.remove());
		g.shot = f;
		} catch (e) { log(`close-up ${g.kind} failed: ${e.message.split("\n")[0]}`); }
	}
}

// ---------------- contact sheets (composited in the page with a 2D canvas) ----------------
const sheets = [];
if (ren?.ready) {
	const per = 20, cols = 4;
	for (const [cam, fr] of Object.entries(ren.frames)) for (let i = 0; i < fr.length; i += per) {
		const part = fr.slice(i, i + per);
		const jpg = await ren.page.evaluate(async ({ part, cols, cam }) => {
			const tw = 400, th = 250, rows = Math.ceil(part.length / cols);
			const cv = document.createElement("canvas"); cv.width = tw * cols; cv.height = th * rows;
			const g = cv.getContext("2d"); g.fillStyle = "#111"; g.fillRect(0, 0, cv.width, cv.height);
			for (let j = 0; j < part.length; j++) {
				const img = new Image(); img.src = "data:image/jpeg;base64," + part[j].jpg; await img.decode();
				const x = (j % cols) * tw, y = Math.floor(j / cols) * th;
				g.drawImage(img, x, y, tw, th);
				g.fillStyle = "rgba(0,0,0,.6)"; g.fillRect(x, y, 112, 20); g.fillStyle = "#fff"; g.font = "13px monospace"; g.fillText(`${cam} t=${part[j].t}`, x + 4, y + 14);
			}
			return cv.toDataURL("image/jpeg", 0.72).split(",")[1];
		}, { part, cols, cam });
		const f = `sheet_${cam}_${String(i / per + 1).padStart(2, "0")}.jpg`;
		fs.writeFileSync(path.join(out, f), Buffer.from(jpg, "base64"));
		sheets.push({ cam, file: f, t0: part[0].t, t1: part[part.length - 1].t });
	}
}
if (ren?.k) await ren.k.close();

// ---------------- report ----------------
const counts = {}; for (const g of open) counts[g.kind] = (counts[g.kind] || 0) + 1;
const result = {
	label: opt.label, commit, root: opt.root, quality: opt.quality, step: opt.step, cycle: [opt.t0, opt.t1], cams: String(opt.cams).split(","), runtimeS: Math.round((Date.now() - T0) / 1000),
	ready: geo.every((g) => g.ready) && (ren ? ren.ready : true), info: geo[0]?.info, loadMs: geo.map((g) => g.loadMs).concat(ren?.loadMs ?? []),
	pass: open.length === 0, openGroups: open.length, countsByKind: counts,
	directorWarnings: [...new Set(geo.flatMap((g) => g.log?.warnings || []).concat(ren?.log?.warnings || []))],
	pageErrors: [...new Set(geo.flatMap((g) => g.log?.errors || []).concat(ren?.log?.errors || []))].slice(0, 20),
	scenarios: scn ? { needleAt: scn.T, samples: scn.samples?.length, pokes: scn.hasPoke ? (scn.pokePlan || []).map((p) => `${p.rats[0]}x${p.n}@${p.t}`).join(' ') : 'skipped: no director.poke(id) API on this branch' } : null,
	episodes: { total: EPS.length, visible: visEps.length, hiddenDeep: EPS.filter((e) => e.hiddenDeep).length, list: EPS.slice(0, 300).map(({ worst, visWorst, key, ...e }) => ({ ...e, worst: visWorst || worst })) },
	budget, live: ren?.live, camInfo: ren?.camInfo, flicker: ren?.flicker, sheets, groups: list, raw,
};
if (result.directorWarnings.length || budget?.fails?.length) result.pass = false;
{
	const renderFails = (ren?.glitches || []).filter((x) => /^black_/.test(x.kind) || (x.kind === "flicker" && x.flicker === "frozen"));
	const pokesDead = (scn?.pokePlan || []).filter((p) => p.reacted === false).map((p) => `${p.rats[0]}@${p.t}`);
	result.gate = { met: !gateFails.length && !renderFails.length && !result.pageErrors.length && !result.directorWarnings.length && !pokesDead.length,
		fails: gateFails.length, byWhy: gateFails.reduce((m, e) => ((m[e.why] = (m[e.why] || 0) + 1), m), {}), renderFails: renderFails.length, pageErrors: result.pageErrors.length, directorWarnings: result.directorWarnings.length, pokesNotReacting: pokesDead,
		liveFlickerNotes: (ren?.glitches || []).filter((x) => x.kind === "flicker" && x.flicker !== "frozen").length };
	const line = (e) => { const w = e.visWorst || e.worst; const mm = Math.round((e.visible ? e.visDepth : e.depth) * 1000); return `- [${e.why}] ${e.kind} ${e.a || ""} × ${e.b || ""} | t ${e.t0}-${e.t1} (${e.dur} s${e.visible ? `, ${e.visDur} s visible @ ${e.cams.join("/")}` : ", hidden"}) | ${mm} mm | ${w.aMesh || ""}${w.bMesh ? " / " + w.bMesh : ""}${w.bone ? " (" + w.bone + ")" : ""} | at ${JSON.stringify(w.seam || w.at || "")}${e.crop ? " | " + e.crop : ""}`; };
	fs.writeFileSync(path.join(out, "gate_failures.md"), [`# Gate failures: ${opt.label} (${commit}), step ${opt.step} s`, "", `gate ${result.gate.met ? "MET" : "NOT MET"}: ${gateFails.length} episode failures ${JSON.stringify(result.gate.byWhy)}; render ${renderFails.length}; page errors ${result.pageErrors.length}; director warnings ${result.directorWarnings.length}; pokes not reacting ${pokesDead.length}`, "", ...gateFails.sort((p, q) => q.depth - p.depth).map(line), ...renderFails.map((x) => `- [render] ${x.kind} t=${x.t} cam=${x.cam} ${JSON.stringify(x.px || x.worst || "")}`)].join("\n"));
}
fs.writeFileSync(path.join(out, "audit_raw.json"), JSON.stringify(raw)); // every sample record (git-ignored)
delete result.raw;
fs.writeFileSync(path.join(out, "audit.json"), JSON.stringify(result, null, 1));
const fmt = (g) => { const w = g.worst; const m = w.depth != null ? `depth ${(w.depth * 1000).toFixed(0)} mm` : w.gap != null ? `gap ${(w.gap * 1000).toFixed(0)} mm` : w.dist != null ? `dist ${w.dist} m` : w.dur != null ? `${w.dur} s in ${w.clip}` : w.outliers != null ? `${w.outliers} outliers` : ""; return `| ${g.kind} | ${g.conf || ""} | ${g.a || ""} | ${g.b || ""} | ${w.aMesh || ""}${w.bMesh ? " / " + w.bMesh : ""}${w.bone ? " (" + w.bone + ")" : ""} | ${m} | ${g.count} | ${g.ranges.length > 40 ? g.ranges.slice(0, 40) + "…" : g.ranges} | ${g.shot ? `[img](${g.shot})` : ""} |`; };
const md = [
	`# QA audit: ${opt.label}`, "",
	`- commit: \`${commit}\`, quality=${opt.quality}, every ${opt.step} s over ${opt.t0}-${opt.t1} s, cams ${opt.cams}; runtime ${result.runtimeS} s`,
	`- **${result.pass ? "PASS" : "FAIL"}**: ${open.length} open issue groups (${Object.entries(counts).map(([k, v]) => `${k} ${v}`).join(", ") || "none"}); ${list.length - open.length} allowlisted`,
	`- **DONE gate: ${result.gate.met ? "MET" : "NOT MET"}**: ${result.gate.fails} episode failures ${JSON.stringify(result.gate.byWhy)}, render ${result.gate.renderFails}, page errors ${result.gate.pageErrors}, director warnings ${result.gate.directorWarnings}, pokes not reacting ${result.gate.pokesNotReacting.length} (full list: [gate_failures.md](gate_failures.md))`,
	`- director warnings: ${result.directorWarnings.length}; page errors: ${result.pageErrors.length}`,
	...(result.live ? [`- live playback ${result.live.from}-${result.live.to}: reached t=${result.live.reached} in ${result.live.wallS} s wall (${result.live.frames} frames); glitches in that run are tagged live-run; page errors below cover it`] : []),
	...(result.scenarios ? [`- scenarios (§25f): needle drop at t=${result.scenarios.needleAt}, ${result.scenarios.samples} samples through the break (issues tagged scenario); pokes ${result.scenarios.pokes}`] : []),
	...(budget ? [`- budget (§25a, default quality${budget.quality ? " = " + budget.quality : ""}, 1280x800, default cam): **${budget.mb} MB** transferred (uncompressed local server; limit 5), **${budget.calls}** draw calls (150), **${budget.programs}** programs (30), **${budget.triangles}** triangles (300k)${budget.fails?.length ? " → FAIL: " + budget.fails.join("; ") : " → ok"}`, `  - load: ${budget.loadLine || "?"}`, `  - biggest: ${(budget.top || []).slice(0, 8).map(([u, m]) => `${u.split("/").pop()} ${m}`).join(", ")}`] : []),
	`- contact sheets: ${sheets.map((s) => `[${s.cam} ${s.t0}-${s.t1}](${s.file})`).join(" · ") || "none"}`, "",
	`## Visible episodes (what a viewer sees at the default/counter camera): ${visEps.length} (plus ${EPS.filter((e) => e.hiddenDeep).length} hidden ones ≥ 1 cm, ${EPS.length} episodes in all)`, "",
	"An episode is one continuous run of one issue. Score = visible depth (mm) × √(visible seconds). Crop = that camera at the worst visible sample (magenta ring on the seam).", "",
	"| # | kind | a | b | t | visible s / total s | depth | cams | where (bone) | crop |", "|---|---|---|---|---|---|---|---|---|---|",
	...visEps.slice(0, 40).map((e, i) => { const w = e.visWorst; return `| ${i + 1} | ${e.kind} | ${e.a || ""} | ${e.b || ""} | ${e.t0}-${e.t1} | ${e.visDur} / ${e.dur} | ${(e.visDepth * 1000).toFixed(0)} mm | ${e.cams.join(",")} | ${w.aMesh || ""}${w.bMesh ? " / " + w.bMesh : ""}${w.bone ? " (" + w.bone + ")" : ""} | ${e.crop ? `[crop](${e.crop})` : ""} |`; }), "",
	"## All issue groups (by sample)", "",
	"Depth = how far one mesh's vertices sit inside the other (BVH closest point + face normal); resting contacts are < 4 mm. `t` is cycle time (open `/kitchen.html?t=<t>`).", "",
	"`conf=verify`: one side is a merged dressing/room mesh (not a closed solid), so check the close-up before acting.", "",
	"| kind | conf | a | b | meshes (bone) | worst | samples | t ranges | shot |", "|---|---|---|---|---|---|---|---|---|",
	...open.map(fmt), "",
	...(result.directorWarnings.length ? ["## Director warnings", ...result.directorWarnings.map((w) => "- " + w), ""] : []),
	...(result.pageErrors.length ? ["## Page errors", ...result.pageErrors.map((w) => "- " + w), ""] : []),
	...(list.length - open.length ? ["## Allowlisted", ...list.filter((g) => g.allowed).map((g) => `- ${g.kind} ${g.a} / ${g.b}: ${g.allowed} (${g.count})`), ""] : []),
];
fs.writeFileSync(path.join(out, "report.md"), md.join("\n"));
log(`done: ${result.pass ? "PASS" : "FAIL"} ${open.length} groups -> ${path.relative(process.cwd(), out)}/report.md`);
process.exit(result.pass ? 0 : 1);
