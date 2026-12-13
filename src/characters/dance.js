// Choreography engine for the record-player dance break (dance track, choreo unit; SPEC §19,
// docs/agent-notes/dance.md §3).
//
//   import { createDance } from "./characters/dance.js";
//   const dance = createDance({ ids, meta, beatMap, layout, surfaces, obstacles, personalities, seed });
//   const p = dance.pose(id, clock);   // pure function of (id, clock.t)
//   p = {
//     root:  { x, y, z, yaw },                 // world; yaw about +Y, 0 = facing +Z
//     layers:[{ clip, time, weight }],         // ≤ 2 layers, weights sum to 1; time in clip seconds
//     look:  [x, y, z] | null,                 // world point for rig.js look-at
//     face:  { smile, mouth_open, brow_up, blink_L, blink_R },
//     joined: 0..1,                            // director blends task pose → dance pose by this
//     feet:  { L: bool, R: bool },             // planted per meta contacts (for foot IK locks)
//     style: { amp, size, age },               // personality scalars (rig may scale hips bounce)
//     info:  { label, clip, kind, section, beat, bar },   // debug
//   }
//
// Inputs (all optional except ids/beatMap; defaults come from dance_layout.js):
//   ids           rat ids to plan for (any subset of the roster)
//   meta          dance_meta object (clip name → schema of dance.md §2); default PLACEHOLDER_META
//   beatMap       parsed content/music/worlds_end_rhapsody.beats.json (or a music.js clock.map)
//   layout        { [id]: { pos:[x,y,z], yaw } } where each rat is when the needle drops
//   surfaces      [{ id, kind:"floor"|"perch", x:[a,b], z:[a,b], top, holes:[{x,z}] }]
//   obstacles     [{ id, kind:"box", x:[a,b], z:[a,b], band } | { kind:"circle", c:[x,z], r, band }]
//                 band: "counter" | "sill" | "shelf" (which surfaces the footprint blocks)
//   personalities { [id]: { tags, amp, cap, loose, size, age, glance, sleepy } }
//   groups        { sink:[ids], range:[ids], middle:[ids] }   (call-and-response)
//   pairs         [[idA, idB], …]                              (partner moves)
//   landmarks     { record:[x,y,z], rain:[x,y,z], camera:[x,y,z] }
//   seed          integer
//
// Async build (the plan takes seconds to compute; never build it on the main thread at the needle drop):
//   const dance = createDanceAsync({ danceData, beatMap, choreo, meta, character });   // same opts
//   director opts.danceDriver = dance.driver;  dance.ready → Promise<"live"|"late"|"failed">
// The plan is built in a module Worker (dance_worker.js). Until it arrives every rat grooves in place
// where the director left it (the napper keeps sleeping: driver returns null). choreo.json
// spacing.intro_hold_s keeps everyone home in the plan until then, so the switch is continuous; a plan
// that arrives after that stays unused (rats keep the in-place groove; no jump). ?song= shots should
// keep using the synchronous createDance. danceFromPlan(dance.toData(), meta) rebuilds pose() from
// plain data (that is what crosses the Worker boundary).
//
// Time warp: clips are authored at exactly 123 BPM. Song time maps to a continuous beat index
// piecewise-linearly between the real beats of beatMap.beats, and clip time = beat offset × 60/123,
// so every authored accent lands on a real beat. Crossfades happen on beats, ≥ 1 beat long, at
// phrase boundaries. Per-rat timing looseness is a constant offset within ±30 ms.
import { CLIP_BEAT, beatAt, barOf, sectionAtBeat, energyAt, prepareBeatMap } from "./dance_beats.js";
import { buildPlan, rngFor } from "./dance_plan.js";
import { PLACEHOLDER_META } from "./dance_placeholder_meta.js";
import { DEFAULT_SURFACES, DEFAULT_OBSTACLES, DEFAULT_LAYOUT, DEFAULT_PERSONALITIES, DEFAULT_GROUPS, DEFAULT_PAIRS, LANDMARKS, ROSTER } from "./dance_layout.js";
import { along } from "./dance_space.js";
import { checkFrame, checkMotion } from "./dance_check.js";

export { PLACEHOLDER_META, DEFAULT_SURFACES, DEFAULT_OBSTACLES, DEFAULT_LAYOUT, DEFAULT_PERSONALITIES, DEFAULT_GROUPS, DEFAULT_PAIRS, LANDMARKS, ROSTER };
export { propNodesFromGlb, propNodesFromObject, recordPlayerFrom } from "./dance_glb.js";

const smooth = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const wrap = (a) => { a = (a + Math.PI) % (Math.PI * 2); if (a < 0) a += Math.PI * 2; return a - Math.PI; };
const HEAD = 0.14; // look target height above a rat's root

/** Parse dance_meta from a glTF (extras.dance_meta JSON string on any node) — optional helper. */
/** Parse dance_meta straight from .glb bytes (node tests / tools; no three.js). */
export function readDanceMetaFromGlb(buf) {
	const u8 = buf instanceof Uint8Array ? buf : new Uint8Array(buf);
	const dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength);
	const len = dv.getUint32(12, true);
	const json = JSON.parse(new TextDecoder().decode(u8.subarray(20, 20 + len)));
	let out = null;
	for (const n of json.nodes || []) { const m = n.extras?.dance_meta; if (m) out = { ...(out || {}), ...(typeof m === "string" ? JSON.parse(m) : m) }; }
	return out;
}

export function readDanceMeta(gltf) {
	let out = null;
	const visit = (o) => {
		const s = o?.userData?.dance_meta;
		if (s && !out) out = typeof s === "string" ? JSON.parse(s) : s;
		for (const c of o?.children || []) visit(c);
	};
	visit(gltf?.scene);
	return out;
}

/**
 * Normalise createDance inputs. Accepts either the legacy option names or the director's
 * danceData() shape: { layout:{id:{pos,yaw}}, surfaces:[{x,z,top,name?}], obstacles:[{name,min,max}], rats:[ids], places }.
 */
export function normalizeDanceInputs(opts = {}) {
	const dd = opts.danceData || {};
	const layoutIn = opts.layout || dd.layout || null;
	const ids = (opts.ids || dd.rats || (layoutIn ? Object.keys(layoutIn) : ROSTER)).slice();
	const layout = layoutIn ? { ...layoutIn } : { ...DEFAULT_LAYOUT };
	for (const id of ids) if (!layout[id]) layout[id] = DEFAULT_LAYOUT[id] || { pos: [0, 0.92, -0.3], yaw: 0 };
	let surfaces = (opts.surfaces || dd.surfaces || DEFAULT_SURFACES).map((s, i) => ({ ...s, id: s.id || s.name || `surface_${i}` }));
	// classify: the biggest support (and anything level with it) is floor, the rest are perches
	if (surfaces.some((s) => !s.kind)) {
		const area = (s) => (s.x[1] - s.x[0]) * (s.z[1] - s.z[0]);
		const big = surfaces.reduce((a, b) => (area(b) > area(a) ? b : a));
		surfaces = surfaces.map((s) => ({ ...s, kind: s.kind || (s === big ? "floor" : "perch") })); // one walkable floor: the main counter
	}
	// a rat standing on something we were not told about (a matchbox) gets a small perch of its own
	for (const id of ids) {
		const [x, y, z] = layout[id].pos;
		const ok = surfaces.some((s) => x >= s.x[0] - 1e-3 && x <= s.x[1] + 1e-3 && z >= s.z[0] - 1e-3 && z <= s.z[1] + 1e-3 && Math.abs(s.top - y) < 0.004);
		if (!ok) surfaces.push({ id: `perch_${id}`, kind: "perch", x: [x - 0.04, x + 0.04], z: [z - 0.04, z + 0.04], top: y });
	}
	// the record player: the director's own obstacle wins, then the col box read from record_player.glb
	// (opts.recordPlayer = recordPlayerFrom(propNodesFrom…), see dance_glb.js), then the legacy default
	// sanity: a collision box wider than any counter prop (a container hull exported as its whole
	// bounding volume, e.g. a pot or wok spanning the counter) is input damage, not a prop: drop it
	// and say so (graceful degradation, SPEC §21), rather than let it wall off the whole stage
	const maxExt = opts.choreo?.spacing?.max_obstacle_extent ?? 0.7;
	const warnings = [];
	const obsIn = (opts.obstacles || dd.obstacles || DEFAULT_OBSTACLES).filter((o) => {
		if (!o.min || !o.max) return true;
		const ex = o.max[0] - o.min[0], ez = o.max[2] - o.min[2];
		if (ex > maxExt || ez > maxExt) { warnings.push(`obstacle ${o.name} ignored: footprint ${ex.toFixed(2)} × ${ez.toFixed(2)} m is larger than any prop (max_obstacle_extent ${maxExt})`); return false; }
		return true;
	});
	const rp = opts.recordPlayer || null;
	const ddRP = obsIn.find((o) => /record_player/.test(o.name || o.id || ""));
	if (rp?.obstacle && !ddRP) { const i = obsIn.findIndex((o) => o.id === "record_player"); if (i >= 0) obsIn.splice(i, 1); obsIn.push(rp.obstacle); }
	const obstacles = obsIn.map((o) => (o.min && o.max ? { id: o.name, kind: "box", x: [o.min[0], o.max[0]], z: [o.min[2], o.max[2]], y: [o.min[1], o.max[1]] } : o));
	const rpBox = ddRP?.min ? ddRP : rp?.obstacle;
	const landmarks = { ...(rp?.record ? { record: rp.record } : rpBox ? { record: [(rpBox.min[0] + rpBox.max[0]) / 2, rpBox.max[1], (rpBox.min[2] + rpBox.max[2]) / 2] } : {}), ...(opts.landmarks || {}) };
	// raised perches standing on the floor (crate, matchbox) block floor walkers, not their perchers
	const floor = surfaces.find((s) => s.kind === "floor");
	if (floor) for (const p of surfaces) if (p.kind === "perch" && p.top > floor.top + 0.004 && p.top < floor.top + 0.12 && p.x[1] > floor.x[0] && p.x[0] < floor.x[1] && p.z[1] > floor.z[0] && p.z[0] < floor.z[1] && !obstacles.some((o) => o.perchOnly === p.id))
		obstacles.push({ id: "perch_" + p.id, kind: "box", x: p.x.slice(), z: p.z.slice(), y: [floor.top, p.top], perchOnly: p.id });
	return { ids, layout, surfaces, obstacles, landmarks, warnings };
}

// Body footprint (oriented capsule, §20b) from the character contract (docs/contracts/character.json):
// rest nose / rump along +Z from the root, half width, reared nose reach. Missing fields are left out
// so choreo.json's footprint fills them in.
export function footprintFromCharacter(c) {
	if (!c?.rest) return {};
	const r = c.rest, rd = c.reared || {}, out = { source: `character.json v${c.version ?? "?"}` };
	if (Number.isFinite(r.nose_z)) out.nose = r.nose_z;
	if (Number.isFinite(r.rump_z)) out.rump = Math.abs(r.rump_z);
	if (Number.isFinite(r.half_width)) out.half_width = r.half_width;
	const rn = Number.isFinite(rd.nose_fwd) ? rd.nose_fwd : Array.isArray(rd.nose) ? rd.nose[2] : undefined;
	if (Number.isFinite(rn)) out.reared_nose = Math.max(rn, Number.isFinite(rd.paw_fwd) ? rd.paw_fwd : 0);
	return out;
}

export function createDance(opts = {}) {
	// degrade: no beat map → nobody dances (pose returns null; the director keeps its tasks)
	if (!opts.beatMap?.beats?.length) return { ids: [], plan: null, pose: () => null, driver: () => null, meta: {}, choreo: null, timeline: [], sections: [], beatAt: () => 0, timeAtBeat: () => 0, duration: 0 };
	let choreo = opts.choreo || null;
	// a character contract passed at runtime wins over the footprint copied into choreo.json
	if (choreo && opts.character) choreo = { ...choreo, footprint: { ...(choreo.footprint || {}), ...footprintFromCharacter(opts.character) } };
	const meta = { ...PLACEHOLDER_META, ...(opts.meta || {}) };
	const { ids, layout, surfaces, obstacles, landmarks, warnings: inputWarnings } = normalizeDanceInputs(opts);
	if (inputWarnings.length && opts.debug !== false && typeof console !== "undefined") for (const w of inputWarnings) console.warn("dance:", w);
	const plan = buildPlan({
		ids, meta, beatMap: opts.beatMap, layout, surfaces, obstacles, choreo,
		personalities: { ...(choreo ? {} : DEFAULT_PERSONALITIES), ...(choreo?.personalities || {}), ...(opts.personalities || {}) },
		groups: opts.groups || choreo?.groups || DEFAULT_GROUPS,
		pairs: opts.pairs || choreo?.pairs || DEFAULT_PAIRS,
		landmarks: { ...LANDMARKS, ...landmarks },
		seed: opts.seed ?? 7,
		debug: opts.debug,
		introHold: opts.introHold,
	});
	const { prep, rats, RES, PAD, nS } = plan;

	// finalize move lists: merge continuous repeats, clamp fades, note full turn loops
	const finalizeRat = (id) => {
		const r = rats[id];
		const m = [];
		for (const x of r.moves) {
			const prev = m[m.length - 1];
			const N = meta[x.clip]?.beats || 4;
			if (prev && prev.clip === x.clip && prev.b1 === x.b0 && prev.freeze == null && x.freeze == null && ((((x.anchor - prev.anchor) % N) + N) % N) < 1e-6 && prev.label === x.label) { prev.b1 = x.b1; continue; }
			m.push({ ...x });
		}
		for (let i = 0; i < m.length; i++) {
			const x = m[i], c = meta[x.clip] || {};
			x.N = c.beats || 4;
			x.loop = c.loop !== false;
			x.turn = c.turn || 0;
			x.fade = Math.max(0, Math.min(x.fade, i > 0 ? m[i - 1].b1 - m[i - 1].b0 : x.fade));
			if (x.turn) x.turnLoops = Math.floor((x.b1 - x.anchor) / x.N + 1e-6);
			x.accents = c.accents || [];
			x.contacts = c.contacts || null;
			x.amp = c.amp ?? 0.5;
			x.space = plan.vocab.byName[x.clip]?.space ?? c.space ?? 0.05;
		}
		r.moves = m;
		// blink schedule (song seconds)
		const rnd = rngFor(opts.seed ?? 7, id + ":blink");
		r.blinks = [];
		for (let t = -5 + rnd() * 3; t < 400; t += 2.2 + rnd() * 3.2) r.blinks.push(t);
	};
	for (const id of ids) finalizeRat(id);

	const { pose } = makePoser({ rats, prep, plan, meta, RES, PAD, nS });

	// ---------------------------------------------------------------- final clean-up (SPEC §23a)
	// Zero visible clipping beats ambition: sample the finished plan with the same checks as the test
	// (dance_check.js) and simplify wherever anything brushes, clips or hangs off. A rat away from home
	// gives up that whole trip (it grooves at home instead); a rat at home tucks in. Repeat until clean.
	const resolveLog = [], cancelWhy = [];
	if (opts.resolve !== false && plan.resolver) {
		const R = plan.resolver, space = plan.space;
		const CTX = { ids, space, surfaces, layout, choreo, duration: opts.beatMap.duration || prep.beats[prep.beats.length - 1], margin: opts.resolveMargin ?? 0.004 };
		const HZ0 = opts.resolveHz ?? 15, T = CTX.duration + 30;
		let HZ = HZ0;
		const heroOf = (id) => !!(choreo?.personalities?.[id]?.hero);
		for (let pass = 0; pass < (opts.resolvePasses ?? 20); pass++) {
			const acts = new Map(); // id → {replan, cancel, tuck: [beats]}
			const why = {}, hist = {};
			const want = (id, kind, b, v) => { const a = acts.get(id) || { replan: [], cancel: [], tuck: [], delay: [], stall: [], shift: [], shift2: [] }; a[kind].push([b, v.kind]); (a.whyOf = a.whyOf || {})[Math.round(b * 4)] = v.msg.slice(0, 120); acts.set(id, a); const key = id + ":" + kind + (kind === "cancel" ? ":" + Math.round(R.trip(rats[id], b)?.[0] ?? b) : ""); if (!why[key]) why[key] = v.msg + " @" + b.toFixed(1); };
			const canReplan = (id, b) => { const g = R.walkAt(rats[id], b); return !!g && !g.turnOnly && !g.side && !(g.replanned >= 3) && R.moving(rats[id], b); };
			let prev = null, nViol = 0;
			for (let k = -2 * HZ; k <= T * HZ; k++) {
				const t = k / HZ, P = {};
				for (const id of ids) P[id] = pose(id, { t });
				const V = checkFrame(P, t, CTX);
				if (prev) V.push(...checkMotion(prev, P, 1 / HZ, CTX));
				prev = P;
				for (const v of V) {
					nViol++;
					{ const hk = v.kind + " " + (v.msg.match(/\[(.*)\]/)?.[1] || v.msg.replace(/^\S+ /, "").replace(/[-\d.(),]+/g, "")).slice(0, 60); hist[hk] = (hist[hk] || 0) + 1; }
					const bs = v.ids.map((id) => P[id].info.beat);
					if (v.ids.length === 1) {
						const id = v.ids[0];
						if (canReplan(id, bs[0])) want(id, "replan", bs[0], v);
						else if (R.trip(rats[id], bs[0])) want(id, "cancel", bs[0], v);
						else want(id, "tuck", bs[0], v);
						continue;
					}
					// a pair: re-path a walker around the other; else the one away from home gives up its
					// trip (non-heroes first, shorter trips first); else both tuck in
					// a walker brushing a rat dancing at home: the one at home tucks in first (cheap, local)
					const home = v.ids.map((id, j) => ({ id, j })).filter((c) => !R.moving(rats[c.id], bs[c.j]) && !/makes way|PARTNER|SOLO/.test(P[c.id].info.label));
					if (home.length && home.length < 2) { want(home[0].id, "tuck", bs[home[0].j], v); continue; }
					// two walkers: re-time one of them (the later starter first)
					const wk = v.ids.map((id, j) => ({ id, j, g: R.walkAt(rats[id], bs[j]) })).filter((c) => c.g && R.moving(rats[c.id], bs[c.j]) && !c.g.side && !((c.g.shifted || 0) >= 8));
					if (wk.length === 2) { wk.sort((x, y) => y.g.b0 - x.g.b0 || (x.id < y.id ? -1 : 1)); want(wk[0].id, "shift", bs[wk[0].j], v); continue; }
					const rp = v.ids.map((id, j) => ({ id, j })).filter((c) => canReplan(c.id, bs[c.j]));
					if (rp.length) { const c = rp.sort((x, y) => R.walkAt(rats[y.id], bs[y.j]).b0 - R.walkAt(rats[x.id], bs[x.j]).b0)[0]; want(c.id, "replan", bs[c.j], v); continue; }
					const cand = v.ids.map((id, j) => ({ id, j, tp: R.trip(rats[id], bs[j]) })).filter((c) => c.tp);
					if (cand.length) {
						cand.sort((x, y) => heroOf(x.id) - heroOf(y.id) || (x.tp[1] - x.tp[0]) - (y.tp[1] - y.tp[0]) || (x.id < y.id ? -1 : 1));
						want(cand[0].id, "cancel", bs[cand[0].j], v);
					} else {
						// both standing after the record: one already at its station next to one still waiting
						// to leave → the one at its station arrives later
						const sw = v.ids.map((id, j) => ({ id, j, g: R.stationWalk(rats[id]) }));
						const arrived = sw.filter((c) => c.g && bs[c.j] >= c.g.b1), waiting = sw.filter((c) => c.g && bs[c.j] < c.g.b0);
						if (arrived.length === 1 && waiting.length === 1 && /makes way|waiting/.test(P[arrived[0].id].info.label + P[waiting[0].id].info.label)) want(arrived[0].id, "delay", bs[arrived[0].j], v);
						else for (let j = 0; j < 2; j++) want(v.ids[j], "tuck", bs[j], v);
					}
				}
			}
			resolveLog.push({ pass, hz: HZ, violations: nViol, rats: acts.size, why, hist });
			if (!nViol) { if (HZ >= 30) break; HZ = 30; continue; } // clean at 15 Hz: confirm at the test's 30 Hz
			HZ = HZ0;
			for (const [id, a] of [...acts].sort((x, y) => (x[0] < y[0] ? -1 : 1))) {
				const r = rats[id];
				if (a.delay.length) { const g = R.stationWalk(r); if (g) R.delayWalk(r, g, 2); }
				// shifts: one per walk per pass; the partner walk only if this one could not move
				const shifted = new Set();
				for (const [b] of a.shift) { const g = R.walkAt(r, b); if (!g || shifted.has(g)) continue; shifted.add(g); if (!R.shiftWalk(r, b, 2)) a.replan.push([b, "overlap"]); }
				for (const [b] of a.shift2) { const g = R.walkAt(r, b); if (!g || shifted.has(g) || a.shift.length) continue; shifted.add(g); if (!R.shiftWalk(r, b, 2)) a.replan.push([b, "overlap"]); }
				const segs = new Set();
				for (const [b, kind] of a.replan) {
					const g = R.walkAt(r, b);
					if (!g || segs.has(g)) continue;
					segs.add(g);
					if (!R.replanWalk(r, b, kind === "prop" || kind === "edge" ? 0.004 : 0)) {
						const tp = R.trip(r, b);
						if (tp && !(kind === "overlap" && R.stallHomeWalk(r, b))) a.cancel.push([b, kind]);
						else if (!tp && kind === "overlap" && g === R.stationWalk(r)) R.stallStationWalk(r, b); // last resort: wait a moment on the way back
					}
				}
				const done = [];
				for (const [b, kind] of a.cancel.sort((x, y) => x[0] - y[0])) { if (done.some(([e0, e1]) => b >= e0 && b <= e1)) continue; const tp = R.trip(r, b); if (tp && R.cancelTrip(r, b)) { done.push(tp); cancelWhy.push({ pass, id, trip: tp.slice(0, 2).map((x) => +x.toFixed(1)), why: a.whyOf?.[Math.round(b * 4)] || kind }); } }
				// tucks: merge nearby beats into spans
				const tb = a.tuck.map((x) => x[0]).filter((b) => !R.moving(r, b)).sort((x, y) => x - y);
				for (let k = 0; k < tb.length;) { let e = k; while (e + 1 < tb.length && tb[e + 1] - tb[e] < 2) e++; R.tuck(r, Math.floor(tb[k]) - 1.5, Math.ceil(tb[e]) + 1.5); k = e + 1; }
				finalizeRat(id);
			}
			R.settleHandback();
		}
		if (opts.debug) console.log("resolver", JSON.stringify(resolveLog));
	}

	return {
		ids, plan, pose, meta, choreo, resolveLog, cancelWhy, inputWarnings,
		/** Plain, structured-cloneable plan data; danceFromPlan(data, meta) rebuilds pose() from it. */
		toData: () => ({
			v: 1, ids, prep, RES, PAD, nS, conga: plan.conga || null,
			rats: Object.fromEntries(ids.map((id) => { const r = rats[id]; return [id, { moves: r.moves, track: r.track, joined: r.joined, look: r.look, blinks: r.blinks, loose: r.loose, pers: r.pers }]; })),
			timeline: plan.timeline, sections: plan.sections, inputWarnings, cancelWhy,
		}),
		/** director adapter: opts.danceDriver = dance.driver */
		driver: (id, clock) => pose(id, clock),
		/** Debug: the whole-song plan strip [{ b0, b1, type, label, who }] and section list. */
		timeline: plan.timeline, sections: plan.sections,
		beatAt: (t) => beatAt(prep, t), timeAtBeat: (b) => prep.beats[Math.max(0, Math.min(prep.n - 1, Math.round(b)))],
		duration: prep.beats[prep.n - 1] + 2,
	};
}

// Samples a finished plan (plain data only), shared by createDance and danceFromPlan.
function makePoser({ rats, prep, plan, meta, RES, PAD, nS }) {
	function moveIndex(r, b) {
		const m = r.moves;
		let lo = 0, hi = m.length - 1, ans = -1;
		while (lo <= hi) { const k = (lo + hi) >> 1; if (m[k].b0 <= b) { ans = k; lo = k + 1; } else hi = k - 1; }
		return ans;
	}
	function clipBeat(x, b) {
		if (x.freeze != null) return x.freeze; // held pose (freeze on an accent)
		const u = b - x.anchor;
		if (x.loop) return ((u % x.N) + x.N) % x.N;
		return Math.max(0, Math.min(x.N - 1e-3, u));
	}
	function rootAt(r, b) {
		const f = Math.max(0, Math.min(nS - 1.001, (b + PAD) * RES));
		const i = Math.floor(f), a = f - i, T = r.track, j = i * 4, k = j + 4;
		return {
			x: T[j] + (T[k] - T[j]) * a,
			z: T[j + 1] + (T[k + 1] - T[j + 1]) * a,
			yaw: T[j + 2] + wrap(T[k + 2] - T[j + 2]) * a,
			y: T[j + 3] + (T[k + 3] - T[j + 3]) * a,
		};
	}
	const tOf = (clock) => (typeof clock === "number" ? clock : clock?.t ?? 0);
	const beatOf = (id, t) => beatAt(prep, t + rats[id].loose);

	/** Layers (clip, clip beat, weight) for rat r at beat b. */
	function layersAt(r, b) {
		const i = moveIndex(r, b);
		const m = r.moves;
		const out = [];
		if (i < 0) { if (m.length && b >= m[0].b0 - m[0].fade) out.push({ x: m[0], w: 1 }); return out; } // first move: `joined` does the blend
		const cur = m[i], nxt = m[i + 1];
		if (b >= cur.b1) return out; // past the last move
		if (nxt && nxt.b0 === cur.b1 && b >= nxt.b0 - nxt.fade && nxt.fade > 0) {
			const w = smooth((b - (nxt.b0 - nxt.fade)) / nxt.fade);
			out.push({ x: cur, w: 1 - w }, { x: nxt, w });
		} else out.push({ x: cur, w: 1 });
		return out;
	}
	function joinedAt(r, b) {
		let v = 0;
		for (const j of r.joined) { if (b >= j.b1) v = j.to; else if (b >= j.b0) { v = j.from + (j.to - j.from) * smooth((b - j.b0) / (j.b1 - j.b0)); break; } else break; }
		return v;
	}
	function congaHeadAt(b) {
		const c = plan.conga;
		if (!c) return null;
		let best = null;
		for (const s of c.slots) if (b >= s.J && (!best || s.k < best.k)) best = s;
		if (!best) return null;
		const sEnd = c.headEnd - best.k * c.gap;
		const q = along(c.route, Math.min(sEnd, best.cs + (b - best.J) * c.v));
		return [q[0], 0.92 + HEAD, q[1]];
	}
	function lookAt(r, b, t) {
		let seg = null;
		for (const l of r.look) if (b >= l.b0 && b < l.b1) { seg = l; break; }
		if (!seg || !seg.target) return null;
		const g = seg.target;
		if (Array.isArray(g)) return g.slice();
		if (g.rat && rats[g.rat]) {
			const o = rats[g.rat];
			if (!g.conga || plan.conga?.slots.some((s) => s.id === g.rat && beatOf(g.rat, t) >= s.J)) { const q = rootAt(o, beatOf(g.rat, t)); return [q.x, q.y + HEAD, q.z]; }
		}
		if (g.conga) return congaHeadAt(b);
		return null;
	}

	function pose(id, clock) {
		const r = rats[id];
		if (!r) return null;
		const t = tOf(clock);
		const b = beatOf(id, t);
		const root = rootAt(r, b);
		const L = layersAt(r, b);
		// root yaw from in-place turns (spins), continuous across loop wraps
		for (const { x } of L) {
			if (!x.turn || b < x.anchor) continue;
			const u = b - x.anchor;
			if (u >= (x.turnLoops ?? 0) * x.N) continue;
			root.yaw = wrap(root.yaw + x.turn * smooth(((u % x.N) / x.N)));
		}
		const layers = L.map(({ x, w }) => ({ clip: x.clip, time: clipBeat(x, b) * CLIP_BEAT, weight: w }));
		const prim = L.length ? L.reduce((a, c) => (c.w > a.w ? c : a)) : null;
		// face
		const e = energyAt(prep, b);
		let mouth = 0, smile = 0.25 + 0.15 * r.pers.amp, brow = 0;
		if (prim) {
			const x = prim.x, cb = clipBeat(x, b);
			for (const a of x.accents) { const d = Math.min(Math.abs(cb - a), Math.abs(cb - a - x.N), Math.abs(cb - a + x.N)); mouth = Math.max(mouth, Math.exp(-(d * d) / 0.03) * x.amp * 0.7); }
			smile += x.amp * 0.35 + (e - 0.5) * 0.2;
			if (x.kind === "unison" || x.kind === "solo" || /watch|cheer|KICK|CONGA/.test(x.label)) brow = 0.35 + mouth * 0.5;
			if (x.kind === "wake") { const f = cb / x.N; smile = 0.1 + f * 0.5; mouth = Math.max(mouth, Math.exp(-((cb - 3) ** 2) / 0.6) * 0.9); /* yawn */ }
		}
		let blink = 0;
		for (const bt of r.blinks) { const d = t - bt; if (d > -0.07 && d < 0.09) { blink = 1 - Math.abs(d - 0.01) / 0.08; break; } if (bt > t + 1) break; }
		blink = Math.max(0, Math.min(1, blink));
		// §20b face: blink_L/R, nose_twitch, sniff, mouth_open, sampled from meta.face at the warped clip
		// time and blended by layer weight; procedural fallbacks where a clip carries no curve
		const face = { blink_L: 0, blink_R: 0, nose_twitch: 0, sniff: 0, mouth_open: 0 };
		let fw = { blink: 0, nose_twitch: 0, sniff: 0, mouth_open: 0 };
		for (const { x, w } of L) {
			const fm = meta[x.clip]?.face, spb = meta[x.clip]?.samples_per_beat || 15;
			if (!fm) continue;
			const cb = clipBeat(x, b), i = Math.max(0, Math.floor(cb * spb)), f = cb * spb - i;
			for (const k of Object.keys(fw)) { const arr = fm[k]; if (!arr || !arr.length) continue; const a0 = arr[Math.min(arr.length - 1, i)], a1 = arr[Math.min(arr.length - 1, i + 1)]; const v = a0 + (a1 - a0) * f; if (k === "blink") { face.blink_L += v * w; face.blink_R += v * w; } else face[k] += v * w; fw[k] += w; }
		}
		if (fw.blink < 0.5) { face.blink_L = Math.max(face.blink_L, blink); face.blink_R = Math.max(face.blink_R, blink); }
		if (fw.mouth_open < 0.5) face.mouth_open = Math.max(face.mouth_open, Math.min(1, mouth));
		if (fw.nose_twitch < 0.5) face.nose_twitch = Math.max(face.nose_twitch, Math.min(1, 0.5 * mouth + 0.2 * e));
		for (const k of Object.keys(face)) face[k] = Math.max(0, Math.min(1, face[k]));
		void smile; void brow;
		// feet from the dominant layer's contact ranges
		const feet = { L: true, R: true };
		if (prim && prim.x.contacts) {
			const cb = clipBeat(prim.x, b);
			for (const s of ["L", "R"]) { const rs = prim.x.contacts[s]; if (rs) feet[s] = rs.some(([a, c]) => cb >= a && cb < c); }
		}
		const sec = sectionAtBeat(prep, b);
		return {
			root, layers, look: lookAt(r, b, t), face, joined: joinedAt(r, b), feet,
			style: { amp: r.pers.amp, size: r.pers.size || "mid", age: r.pers.age || "adult" },
			info: { label: prim?.x.label || "", clip: prim?.x.clip || "", kind: prim?.x.kind || "", posture: prim?.x.posture || "fours", space: Math.max(0.03, ...L.filter((l) => l.w > 0.01).map((l) => l.x.space)), section: sec.name, beat: b, bar: barOf(prep, b) },
		};
	}

	return { pose };
}

/** Rebuild { pose, driver } from createDance(...).toData() (e.g. received from the Worker). */
export function danceFromPlan(data, metaIn = {}) {
	const meta = { ...PLACEHOLDER_META, ...metaIn };
	const prep = data.prep;
	const { pose } = makePoser({ rats: data.rats, prep, plan: { conga: data.conga }, meta, RES: data.RES, PAD: data.PAD, nS: data.nS });
	return {
		ids: data.ids, pose, meta, driver: (id, clock) => pose(id, clock),
		timeline: data.timeline, sections: data.sections, inputWarnings: data.inputWarnings || [], cancelWhy: data.cancelWhy || [],
		beatAt: (t) => beatAt(prep, t), timeAtBeat: (b) => prep.beats[Math.max(0, Math.min(prep.n - 1, Math.round(b)))],
		duration: prep.beats[prep.n - 1] + 2,
	};
}

/**
 * Non-blocking createDance: builds the plan in a module Worker and grooves in place meanwhile.
 * Returns { driver, ready, get status, dispose }. status: "building" | "live" | "late" | "failed".
 */
export function createDanceAsync(opts = {}) {
	const meta = { ...PLACEHOLDER_META, ...(opts.meta || {}) };
	if (!opts.beatMap?.beats?.length) return { driver: () => null, ready: Promise.resolve("failed"), status: "failed", dispose() {} };
	const prep = prepareBeatMap(opts.beatMap);
	const { ids, layout } = normalizeDanceInputs(opts);
	const choreo = opts.choreo || null;
	const sleepy = new Set(ids.filter((id) => (choreo?.personalities?.[id] || opts.personalities?.[id] || {}).sleepy));
	const holdS = opts.introHold ?? choreo?.spacing?.intro_hold_s ?? 0;
	const groove = ["dance_hop_bounce", "dance_tail_swish", "dance_ear_flop"].find((c) => meta[c]) || Object.keys(meta)[0];
	const N = meta[groove]?.beats || 8;
	const tOf = (clock) => (typeof clock === "number" ? clock : clock?.t ?? 0);
	function fallback(id, clock) {
		if (sleepy.has(id)) return null; // keeps napping until the real plan wakes it
		const L = layout[id];
		if (!L) return null;
		const t = tOf(clock), b = beatAt(prep, t) + (id.length % 3) * 0.5; // small per-rat phase offset
		return {
			root: { x: L.pos[0], y: L.pos[1], z: L.pos[2], yaw: L.yaw || 0 },
			layers: [{ clip: groove, time: (((b % N) + N) % N) * CLIP_BEAT, weight: 1 }],
			look: null, face: { blink_L: 0, blink_R: 0, nose_twitch: 0, sniff: 0, mouth_open: 0 }, joined: 1, feet: { L: true, R: true },
			style: { amp: 0.5, size: "mid", age: "adult" }, info: { label: "groove (plan building)", clip: groove, kind: "groove", section: "", beat: b, bar: 0 },
		};
	}
	let status = "building", cand = null, live = null, switchT = null, worker = null, resolveReady;
	const ready = new Promise((res) => (resolveReady = res));
	const finish = (s) => { if (status === "building" || status === "pending") { status = s; resolveReady(s); } };
	const SWITCH = 0.6; // s: crossfade from the in-place groove to the plan (positions already match)
	function driver(id, clock) {
		const t = tOf(clock);
		if (cand && !live && status === "pending") {
			// switch only while every rat is still where the director left it in the plan too
			const ok = t < holdS && ids.every((k) => { const p = cand.pose(k, t), L = layout[k]; return !p || !L || Math.hypot(p.root.x - L.pos[0], p.root.z - L.pos[2]) < 0.01; });
			if (ok) { live = cand; switchT = t; finish("live"); } else { finish("late"); if (typeof console !== "undefined") console.warn(`dance: plan arrived after the intro hold (${holdS}s); rats keep the in-place groove`); }
		}
		if (!live) return fallback(id, clock);
		const p = live.pose(id, clock);
		const u = switchT == null ? 1 : (t - switchT) / SWITCH;
		if (!p || u >= 1) return p;
		const f = fallback(id, clock);
		if (!f) return p;
		const w = Math.max(0, u), s = w * w * (3 - 2 * w);
		let dy = p.root.yaw - f.root.yaw; dy = Math.atan2(Math.sin(dy), Math.cos(dy));
		return { ...p, root: { ...p.root, yaw: f.root.yaw + dy * s }, layers: [...f.layers.map((l) => ({ ...l, weight: l.weight * (1 - s) })), ...p.layers.map((l) => ({ ...l, weight: l.weight * s }))] };
	}
	// structured-cloneable inputs only (drop anything that is not, e.g. three.js objects)
	const msg = {};
	for (const [k, v] of Object.entries(opts)) { try { msg[k] = typeof structuredClone === "function" ? structuredClone(v) : v; } catch { if (typeof console !== "undefined") console.warn(`dance: option ${k} is not cloneable; not sent to the Worker`); } }
	try {
		worker = new Worker(new URL("./dance_worker.js", import.meta.url), { type: "module" });
		worker.onmessage = (e) => {
			if (!e.data?.ok) { if (typeof console !== "undefined") console.error("dance worker:", e.data?.error); finish("failed"); }
			else { cand = danceFromPlan(e.data.data, meta); status = "pending"; }
			worker.terminate(); worker = null;
		};
		worker.onerror = (e) => { if (typeof console !== "undefined") console.error("dance worker error", e.message || e); finish("failed"); worker?.terminate(); worker = null; };
		worker.postMessage({ opts: msg });
	} catch (e) { if (typeof console !== "undefined") console.warn("dance: no module Worker; rats keep the in-place groove", e); finish("failed"); }
	return {
		driver, ready, ids,
		get status() { return status; }, get plan() { return live; },
		dispose() { worker?.terminate(); worker = null; },
	};
}
