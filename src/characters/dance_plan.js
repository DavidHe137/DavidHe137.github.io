// Whole-song choreography planner (dance track, choreo unit).
//
// buildPlan(opts) → plan. Runs once at createDance time; pose() only samples the result.
// Everything is a pure function of the inputs + seed (no time, no Math.random).
//
// Plan per rat:
//   moves: [{ b0, b1, clip, anchor, fade, label, kind }]  — beat ranges (continuous beat index);
//          weight ramps in over [b0 - fade, b0]; clip beat 0 sits on `anchor`
//   root:  sampled track (x, z, yaw, y) at RES samples per beat, built from root segments
//   look:  [{ b0, b1, target }] — target: [x,y,z] | { rat } | { conga } | null
//   joined:[{ b0, b1, from, to }] ramps
import { prepareBeatMap, barBeat, sectionAtBeat, energyAt, beatAt } from "./dance_beats.js";
import { createSpace, polyline, along, rounded } from "./dance_space.js";

export const RES = 8; // root samples per beat
const PAD = 64; // beats of padding either side of the song

// ---------------------------------------------------------------- seeded randomness
function hashStr(s) { let h = 2166136261 >>> 0; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
export function rngFor(seed, key) {
	let a = (hashStr(String(key)) ^ Math.imul(seed | 0, 2654435761)) >>> 0;
	return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const wrap = (a) => { a = (a + Math.PI) % (Math.PI * 2); if (a < 0) a += Math.PI * 2; return a - Math.PI; };
const smooth = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const yawTo = (from, to) => Math.atan2(to[0] - from[0], to[1] - from[1]);
const dist2 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);

// ---------------------------------------------------------------- clip vocabulary
function vocabulary(meta, choreo) {
	// space is clamped to a sane range: interim mocap meta reports 0.17–0.21 m (hip-height units bug)
	const maxSp = choreo?.spacing?.max_space ?? 0.07;
	const reared = (name) => /rear|sig_|watch|bow|solo|paw_/.test(name);
	const mk = (name) => { const m = meta[name]; return { name, ...m, posture: m.posture || (reared(name) ? "reared" : "fours"), amp: m.amp ?? ({ low: 0.3, mid: 0.55, high: 0.8 }[m.energy] || 0.5), space: Math.max(0.03, Math.min(maxSp, m.space ?? 0.05)) }; };
	const all = Object.keys(meta).map(mk);
	const byName = Object.fromEntries(all.map((c) => [c.name, c]));
	const by = (f) => all.filter(f);
	// slot → clip list: real clips first (in the choreo's order), then placeholders
	const slotNames = choreo?.slots || {
		groove_low: by((c) => c.kind === "groove" && !c.role && c.energy === "low").map((c) => c.name),
		groove_mid: by((c) => c.kind === "groove" && !c.role && c.energy === "mid").map((c) => c.name),
		groove_high: by((c) => c.kind === "groove" && !c.role && c.energy === "high").map((c) => c.name),
		unison_hit: by((c) => c.kind === "unison" && c.role === "hit").map((c) => c.name),
		unison_block: by((c) => c.kind === "unison" && !c.role && !c.turn).map((c) => c.name),
		unison_spin: by((c) => c.kind === "unison" && c.turn).map((c) => c.name),
		ripple: by((c) => c.role === "ripple" || c.role === "hit").map((c) => c.name),
		domino: by((c) => c.role === "hit").map((c) => c.name),
		partner_a: by((c) => c.kind === "partner_a").map((c) => c.name), partner_b: by((c) => c.kind === "partner_b").map((c) => c.name),
		travel: by((c) => c.role === "walk" || c.kind === "travel").map((c) => c.name), conga: by((c) => c.role === "conga").map((c) => c.name),
		watch: by((c) => c.role === "watch").map((c) => c.name), solo: by((c) => c.kind === "solo").map((c) => c.name),
		wake: by((c) => c.kind === "wake").map((c) => c.name), bow: by((c) => /bow|tableau/.test(c.name)).map((c) => c.name),
		exit: by((c) => /shake/.test(c.name)).map((c) => c.name), make_way: by((c) => c.role === "tuck").map((c) => c.name),
	};
	const list = (k) => { const L = (slotNames[k] || []).filter((n) => byName[n]); const real = L.filter((n) => !byName[n].placeholder); return [...real, ...L.filter((n) => byName[n].placeholder)].map((n) => byName[n]); };
	const grooves = [];
	for (const band of ["low", "mid", "high"]) {
		const L = list("groove_" + band), real = L.filter((c) => !c.placeholder), use = real.length ? real : L;
		for (const c of use) if (!grooves.some((g) => g.name === c.name)) grooves.push({ ...c, energy: band, kind: "groove", role: undefined, texture: c.role === (choreo?.texture_role || "texture") });
	}
	if (!grooves.length) grooves.push(...by((c) => c.kind === "groove").slice(0, 3), ...(all.length ? [] : []));
	if (!grooves.length && all.length) grooves.push(all[0]);
	const g0 = grooves[0];
	const S = (k, fb = g0) => list(k)[0] || fb;
	const pa = list("partner_a")[0], pb = list("partner_b")[0];
	return {
		all, byName, grooves, slot: S, slots: list,
		ripple: [S("ripple", S("unison_hit"))], glance: [S("glance", grooves.find((c) => c.energy === "low") || g0)],
		watch: list("watch").length ? list("watch") : [g0], call: [S("call", S("unison_hit"))], response: [S("response", S("unison_hit"))],
		hit: [{ ...S("unison_hit"), role: "hit" }], unison: [S("unison_block"), S("unison_spin", S("unison_block"))],
		solo: list("solo").length ? list("solo") : [g0], soloPolite: S("solo_polite", S("solo")),
		partnerA: pa && pb ? [{ ...pa, partner: pb.name }] : [], walk: [[...list("travel")].sort((a, b) => a.space - b.space)[0] || S("travel")], conga: [S("conga", S("travel"))],
		line: [S("line_wait")], kick: [S("kick", S("unison_hit"))], wake: [S("wake")],
		accent: [{ ...S("domino", S("unison_hit")), role: "hit" }], makeWay: [...list("make_way"), S("make_way")].sort((a, b) => a.space - b.space)[0], hop: S("hop", S("travel")),
		sleepy: S("sleepy", grooves.find((c) => c.energy === "low") || g0), spin: S("unison_spin", S("unison_block")),
		bow: S("bow"), tableau: S("tableau", S("bow")), exit: S("exit"), entry: S("entry"),
		// the most compact clip of a slot that fits `max` metres (lines, tight formations)
		fit: (clip, max) => {
			for (const k of Object.keys(slotNames)) { const L = list(k); if (!L.some((c) => c.name === clip.name)) continue; const f = L.find((c) => c.space <= max); if (f) return { ...f, kind: clip.kind, role: clip.role, energy: clip.energy }; }
			const g = grooves.filter((c) => c.space <= max).sort((a, b) => b.space - a.space)[0];
			return g ? { ...g, kind: clip.kind } : clip;
		},
		compact: (k, max) => { const L = list(k); return L.find((c) => c.space <= max) || L.slice().sort((a, b) => a.space - b.space)[0] || g0; },
	};
}
// travel speed per beat; clips that barely travel (v0.1 biped conga_step) fall back to a scurry pace
const clipTravelPerBeat = (c) => Math.max(0.035, Math.hypot(...(c.travel || [0, 0])) / c.beats);

// energy bands per section template
const BANDS = {
	intro: ["low"], verse: ["low", "mid"], chorus: ["mid", "high"], break: ["low"], build: ["mid", "high"], peak: ["high", "mid"], outro: ["low", "mid"],
};
const TEMPLATE = (name) => (BANDS[name] ? name : "verse");

// ---------------------------------------------------------------- timeline painting
function paint(list, b0, b1, item) {
	// replace [b0, b1) in a sorted list of { b0, b1 } items
	const out = [];
	for (const it of list) {
		if (it.b1 <= b0 || it.b0 >= b1) { out.push(it); continue; }
		if (it.b0 < b0) out.push({ ...it, b1: b0 });
		if (it.b1 > b1) out.push({ ...it, b0: b1 });
	}
	out.push({ ...item, b0, b1 });
	out.sort((a, b) => a.b0 - b.b0);
	list.length = 0;
	list.push(...out);
}

// =====================================================================================
export function buildPlan(opts) {
	const { ids, meta, beatMap, layout, surfaces, obstacles, personalities = {}, groups = {}, pairs = [], landmarks = {}, seed = 1, choreo = null } = opts;
	const opts_ = opts;
	const prep = prepareBeatMap(beatMap);
	const V = vocabulary(meta, choreo);
	const space = createSpace(surfaces, obstacles);
	const nBeats = prep.n;
	const sections = prep.sections.map((s) => ({ ...s, label: s.label || s.name, tpl: choreo?.sections?.[s.label || s.name]?.template || TEMPLATE(s.name) }));
	const L = landmarks;
	const record = L.record || [-0.55, 1.06, -0.75];
	const rain = L.rain || [-1.0, 1.35, -0.87];
	const camera = L.camera || [0.3, 1.35, 1.2];

	// ---------- rats ----------
	const R = {};
	for (const id of ids) {
		const lay = layout[id] || { pos: [0, 0.92, -0.3], yaw: 0 };
		const pers = { tags: ["polite"], amp: 0.7, cap: 0.8, loose: 0.015, ...(choreo?.default_personality || {}), ...(personalities[id] || {}) };
		// job → signature slot → clip (choreo.jobs), unless a clip name is given directly
		if (pers.job && choreo?.jobs?.[pers.job]) { const c = V.slot(choreo.jobs[pers.job], null); if (c) pers.signature = c.name; }
		const rnd = rngFor(seed, id);
		const loose = Math.max(-0.03, Math.min(0.03, (rnd() * 2 - 1) * Math.min(0.03, pers.loose)));
		const surf = space.surfaceAt(lay.pos[0], lay.pos[2], lay.pos[1]) || space.surfaces[0];
		R[id] = { id, lay, pers, rnd, loose, surf, floor: surf.kind === "floor", moves: [], rootSegs: [], look: [], joined: [], tags: [], events: [] };
	}
	const list = ids.map((id) => R[id]);

	// ---------- home dance spots (spread so moves have room; perchers stay put) ----------
	const SEP = choreo?.spacing?.home_sep ?? 0.122, FRONT = choreo?.spacing?.front_strip ?? 0.185;
	const BODY = Math.max(choreo?.footprint?.nose ?? 0.07, choreo?.footprint?.rump ?? 0.07) + 0.006; // nose / rump clearance
	// rats mostly face the camera (±z), so homes need more room front-to-back than side-to-side:
	// an ellipse metric, z axis = body length + two limb reaches
	const SEPZ = Math.max(SEP, (choreo?.footprint?.nose ?? 0.07) + (choreo?.footprint?.rump ?? 0.07) + 0.05);
	const edist = (a, b) => Math.hypot((a[0] - b[0]) / SEP, (a[1] - b[1]) / SEPZ) * SEP; // = SEP at the ellipse
	for (const r of list) r.spot = [r.lay.pos[0], r.lay.pos[2]];
	const roomy = (r) => r.floor || (r.surf.x[1] - r.surf.x[0]) * (r.surf.z[1] - r.surf.z[0]) > 0.04; // shelf, range: spread out there too
	// floor homes: a staggered grid behind the front strip (home_sep side to side, body + reach front to
	// back), each with prop clearance and a clear lane forward; rats take the free cell nearest to where
	// the director left them (greedy by distance). Any spacing between cells holds for any subset.
	const homeLayout = choreo?.spacing?.home_layout ?? "force";
	const gridHomes = homeLayout === "grid" || homeLayout === "front";
	if (gridHomes) {
		const floorR = list.filter((r) => r.floor);
		const surf = floorR[0]?.surf;
		if (surf) {
			// "front": homes in the open front strip (first row on the formation line), so the formations
			// and the conga need only short walks on a crowded counter; "grid": behind the front strip
			const zTop = homeLayout === "front" ? surf.z[1] - Math.max(choreo?.spacing?.formation_space ?? 0.05, choreo?.footprint?.nose ?? 0.084) - 0.012 : surf.z[1] - FRONT, zBot = surf.z[0] + BODY;
			const cells = [];
			const GX = choreo?.spacing?.home_grid_x ?? 0.15; // side by side, facing camera: 0.15 m leaves a walker's way between
			const win = choreo?.spacing?.stage_window || [surf.x[0], surf.x[1]];
			const gx0 = Math.max(surf.x[0] + 0.06, win[0]), gx1 = Math.min(surf.x[1] - 0.06, win[1]);
			for (let row = 0, z = zTop; z >= zBot - 1e-9; row++, z -= SEPZ) for (let x = gx0 + (row % 2) * GX / 2; x <= gx1; x += GX) {
				const q = [x, z];
				if (space.clearance(surf, q[0], q[1]) < 0.058 || (homeLayout === "grid" && !space.lineFree(surf, 0.045, q, [q[0], surf.z[1] - FRONT + 0.06]))) continue;
				cells.push(q);
			}
			const pairs = [];
			for (const r of floorR) for (const c of cells) pairs.push([dist2([r.lay.pos[0], r.lay.pos[2]], c), r, c]);
			pairs.sort((a, b) => a[0] - b[0] || (a[1].id < b[1].id ? -1 : 1));
			const gotR = new Set(), gotC = new Set();
			for (const [, r, c] of pairs) {
				if (gotR.has(r) || gotC.has(c)) continue;
				const L = [r.lay.pos[0], r.lay.pos[2]], pth = space.findPath(surf, L, c, 0.04);
				if (!pth || polyline(pth).length > dist2(L, c) * 1.6 + 0.15) continue;
				gotR.add(r); gotC.add(c); r.spot = c.slice(); r.gridHome = true;
			}
			// second pass: anyone left takes the nearest free cell it can reach at all
			for (const [, r, c] of pairs) {
				if (gotR.has(r) || gotC.has(c)) continue;
				if (!space.findPath(surf, [r.lay.pos[0], r.lay.pos[2]], c, 0.03)) continue;
				gotR.add(r); gotC.add(c); r.spot = c.slice(); r.gridHome = true;
			}
			if (opts_.debug) console.log("home grid", cells.length, "cells for", floorR.length, "floor rats; unplaced", floorR.filter((r) => !gotR.has(r)).map((r) => r.id).join(","));
		}
	}
	for (let it = 0; it < 60; it++) {
		for (const a of list) {
			if (!roomy(a) || a.gridHome) continue;
			let fx = 0, fz = 0;
			for (const b of list) {
				if (a === b || Math.abs(a.surf.top - b.surf.top) > 0.12) continue;
				const d = edist(a.spot, b.spot);
				if (d < SEP && d > 1e-6) { const k = (SEP - d) / d * (b.floor ? 0.5 : 1); fx += (a.spot[0] - b.spot[0]) * k; fz += (a.spot[1] - b.spot[1]) * k; }
				else if (d <= 1e-6) { fx += 0.01 * (a.rnd() - 0.5); fz += 0.01; }
			}
			// keep the front strip clear for formations / the conga: home spots sit behind it
			const zMax = a.floor ? a.surf.z[1] - FRONT : a.surf.z[1] - Math.min(BODY, (a.surf.z[1] - a.surf.z[0]) / 2);
			const zMin = a.floor ? a.surf.z[0] + BODY : a.surf.z[0] + Math.min(BODY, (a.surf.z[1] - a.surf.z[0]) / 2);
			a.spot = space.settle(a.surf, a.spot[0] + fx * 0.6, Math.max(zMin, Math.min(zMax, a.spot[1] + fz * 0.6)), a.floor ? 0.058 : 0.04);
			a.spot[1] = Math.max(zMin, Math.min(zMax, a.spot[1]));
		}
	}
	// a floor home needs a clear straight lane forward to the front strip (formations, the conga) and no
	// big detour from where the director left the rat: no homes in pockets between props
	const frontLane = (a, q) => space.lineFree(a.surf, 0.045, q, [q[0], a.surf.z[1] - FRONT + 0.06]) && (() => { const L = [a.lay.pos[0], a.lay.pos[2]], pth = space.findPath(a.surf, L, q, 0.04); return !!pth && polyline(pth).length <= dist2(L, q) * 1.5 + 0.12; })();
	for (const a of list) {
		if (!a.floor || a.gridHome) continue;
		const zMax = a.surf.z[1] - FRONT;
		const crowded = !frontLane(a, a.spot) || list.some((b) => b !== a && Math.abs(b.surf.top - a.surf.top) < 0.12 && edist(b.spot, a.spot) < SEP - 0.005) || space.clearance(a.surf, a.spot[0], a.spot[1]) < 0.058;
		if (a.spot[1] <= zMax + 0.005 && !crowded) continue;
		let best = null, bd = 1e9;
		for (let dx = -0.5; dx <= 0.5; dx += 0.02) for (let z = zMax; z >= a.surf.z[0] + BODY; z -= 0.02) {
			const q = [a.spot[0] + dx, z];
			if (space.clearance(a.surf, q[0], q[1]) < 0.058) continue;
			if (list.some((b) => b !== a && Math.abs(b.surf.top - a.surf.top) < 0.12 && edist(b.spot, q) < SEP)) continue;
			if (!frontLane(a, q)) continue;
			const d = dist2(q, a.spot);
			if (d < bd) { bd = d; best = q; }
		}
		if (best) a.spot = best;
		else if (space.clearance(a.surf, a.spot[0], a.spot[1]) < 0.058) a.spot = space.settle(a.surf, a.spot[0], Math.min(zMax, a.spot[1]), 0.058); // crowded: at least clear of props
	}
	for (const r of list) {
		if (!r.floor) { let nd = 1e9; for (const b of list) if (b !== r && Math.abs(b.surf.top - r.surf.top) < 0.05) nd = Math.min(nd, dist2(r.spot, b.spot) - 0.045); r.free = Math.max(0.03, Math.min(0.07, space.propDist(r.surf, r.spot[0], r.spot[1]), nd)); continue; }
		let nd = 1e9;
		for (const b of list) if (b !== r && Math.abs(b.surf.top - r.surf.top) < 0.12) nd = Math.min(nd, dist2(r.spot, b.spot) / 2 - 0.005);
		r.free = Math.max(0.035, Math.min(space.clearance(r.surf, r.spot[0], r.spot[1]), nd));
	}
	const yOf = (r, x, z) => space.surfaceAt(x, z, r.lay.pos[1])?.top ?? r.lay.pos[1];
	const ySpot = (r) => r.lay.pos[1] - r.surf.top + r.surf.top; // perchers keep their exact height

	// default facing: toward a point between the camera and the record player, personal variation
	const homeYaw = (r) => {
		const c = [camera[0] * 0.7 + record[0] * 0.3, camera[2] * 0.7 + record[2] * 0.3];
		return yawTo(r.spot, c) + (r.rnd() - 0.5) * 0.5;
	};
	for (const r of list) r.yaw0 = homeYaw(r);

	const hold = (r, b0, b1, face, at = r.spot) => r.rootSegs.push({ type: "hold", b0, b1, x: at[0], z: at[1], face });
	// is the rat free to be sent somewhere in [b0, b1)? (no travel and no stay away from home already planned)
	const isFree = (r, b0, b1) => !r.rootSegs.some((g) => g.b0 < b1 && g.b1 > b0 && g.b0 > -PAD + 1e-6 && (g.type !== "hold" || Math.hypot(g.x - r.spot[0], g.z - r.spot[1]) > 0.008));
	const fits = (r, c) => c.space <= r.free + 0.004 && c.amp <= r.pers.cap + 0.05;
	// a dance move that would not fit where the rat stands swaps for the slot's most suitable smaller clip
	const allowedAt = (r, b) => {
		if ((r.fwin || []).some(([a, z]) => b >= a && b < z)) return FS_;
		if (r.inLine && b >= r.inLine[0] && b < r.inLine[1]) return 0.04;
		return r.free ?? 0.07;
	};
	let FS_ = 0.05;
	const addMove = (r, b0, b1, clip, o = {}) => {
		if (!(b1 > b0)) return;
		if (!o.noFit && clip.kind !== "travel" && !/hop/.test(o.label || "") && r.free !== undefined) { const lim = allowedAt(r, (b0 + b1) / 2) + 0.004; if (clip.space > lim) { const f = V.fit(clip, lim); if (f.name !== clip.name && o.label) o = { ...o, label: o.label.replace(clip.name.replace(/^dance_(unison_)?/, ""), f.name.replace(/^dance_/, "")) }; clip = f; } }
		paint(r.moves, b0, b1, { clip: clip.name, anchor: o.anchor ?? b0, fade: o.fade ?? 1, label: o.label || clip.name.replace(/^dance_/, ""), kind: clip.kind, space: clip.space, posture: clip.posture || "fours", freeze: o.freeze ?? null });
	};
	const setLook = (r, b0, b1, target) => paint(r.look, b0, b1, { target });

	// ---------- per-rat repertoire: a signature move from the rat's job + two favourite grooves ----------
	// Rats keep coming back to the same few moves (readable characters), with the signature as their
	// "tell". Calm sections use the rat's calm groove.
	const neighbours = {};
	for (const a of list) neighbours[a.id] = list.filter((b) => b !== a && dist2(a.spot, b.spot) < 0.3 && Math.abs(a.surf.top - b.surf.top) < 0.12).map((b) => b.id);
	// clip quality weights from the moves critics (choreo.clip_weights, default 1): front-row and hero
	// rats lean hard on the strong clips, back rows keep the weaker ones as variety
	const counter0 = space.surfaces.find((x) => x.kind === "floor");
	const CW = choreo?.clip_weights || {};
	const frontZ = counter0 ? counter0.z[1] - (choreo?.spacing?.front_strip ?? 0.27) : -Infinity;
	const isFront = (r) => r.pers.hero || (r.surf === counter0 && r.spot[1] >= frontZ);
	function weighted(r, cands, tags) {
		const ex = isFront(r) ? 2 : 0.5;
		const w = cands.map((c) => (0.2 + (c.personality || []).filter((t) => tags.includes(t)).length * 1.5) * Math.pow(CW[c.name] ?? 1, ex));
		let x = r.rnd() * w.reduce((a, b) => a + b, 0);
		for (let i = 0; i < cands.length; i++) { x -= w[i]; if (x <= 0) return cands[i]; }
		return cands[cands.length - 1];
	}
	{
		const taken = {};
		for (const r of list) {
			const tags = r.pers.tags;
			const sig = V.byName[r.pers.signature] && fits(r, V.byName[r.pers.signature]) ? V.byName[r.pers.signature] : null;
			const used = new Set((neighbours[r.id] || []).map((n) => taken[n]).filter(Boolean));
			const okTex = (c) => !c.texture || !r.pers.hero; // mocap texture grooves: background rats only
			const mids = V.grooves.filter((c) => c.energy !== "low" && fits(r, c) && c !== sig && okTex(c));
			const lows = V.grooves.filter((c) => c.energy === "low" && fits(r, c) && okTex(c));
			const smallest = V.grooves.slice().sort((a, b) => a.space - b.space).slice(0, 2);
			const fav1 = weighted(r, mids.filter((c) => !used.has(c.name)).length ? mids.filter((c) => !used.has(c.name)) : mids.length ? mids : smallest, tags);
			const fav2 = weighted(r, mids.filter((c) => c !== fav1).length ? mids.filter((c) => c !== fav1) : [fav1], tags);
			const calm = weighted(r, lows.length ? lows : smallest, tags);
			if (!V.grooves.some((c) => fits(r, c))) r.free = Math.max(r.free, smallest[0].space); // nothing fits: smallest groove, tucked
			taken[r.id] = fav1.name;
			r.rep = { sig, fav: [fav1, fav2], calm };
		}
	}
	// phrase p of a section: signature on every other phrase in mid/high sections, favourites otherwise
	function groovePhrase(rats, b0, b1, bands, p) {
		const calmOnly = bands.length === 1 && bands[0] === "low";
		const assigned = {};
		for (const r of rats) {
			const opts = calmOnly ? [r.rep.calm, r.rep.fav[0]] : [p % 2 === 1 && r.rep.sig ? r.rep.sig : r.rep.fav[(p >> 1) % 2], r.rep.fav[((p >> 1) + 1) % 2], r.rep.calm];
			const nb = new Set((neighbours[r.id] || []).map((n) => assigned[n]).filter(Boolean));
			const c = opts.find((o) => o && !nb.has(o.name)) || opts[0];
			assigned[r.id] = c.name;
			addMove(r, b0, b1, c, { label: c === r.rep.sig ? "signature " + c.name.replace(/^dance_sig_/, "") : undefined });
			// young / wild rats can't help a flourish on the phrase's last bar
			const fl = V.accent.filter((a) => a.role === "hit" && fits(r, a));
			if (fl.length && r.pers.tags.includes("wild") && !calmOnly && b1 - b0 >= 16 && r.rnd() < 0.6) addMove(r, b1 - 4, b1 - 4 + fl[0].beats, fl[0], { label: "flourish" });
		}
	}

	// ---------- the whole-song structure ----------
	const timeline = []; // for the debug strip: { b0, b1, type, label, who }
	const mark = (b0, b1, type, label, who) => timeline.push({ b0, b1, type, label, who });
	const bar = (k) => barBeat(prep, k);
	const joinedRats = (b = 1e9) => list.filter((r) => !r.pers.sleepy || (r.awake && r.wake + 8 <= b));

	// baseline: every rat grooves at home, 4-bar phrases, section-banded, from its repertoire
	for (const s of sections) {
		const ph = s.tpl === "chorus" || s.tpl === "peak" || s.tpl === "build" ? 16 : 16;
		for (let b = s.b0, p = 0; b < s.b1; b += ph, p++) groovePhrase(list, b, Math.min(s.b1, b + ph), BANDS[s.tpl], p + s.index);
	}
	for (const r of list) hold(r, -PAD, nBeats + PAD, { mode: "yaw", yaw: r.yaw0 });

	// ---- intro: drop-in, turn to the record ----
	const S0 = sections[0];
	const dropBeat = Math.max(2, S0.b0 + 2);
	for (const r of list) {
		const d = dist2(r.spot, [record[0], record[2]]);
		const j0 = dropBeat + Math.round(d * 2) / 2; // the music "reaches" far rats a little later
		if (r.pers.sleepy) continue;
		r.joined.push({ b0: j0, b1: j0 + 4, from: 0, to: 1 });
		setLook(r, j0, j0 + 8, record);
		const moved = dist2(r.spot, [r.lay.pos[0], r.lay.pos[2]]);
		r.dropIn = j0;
		r.rootSegs.push({ type: "hold", b0: -PAD, b1: S0.b1, x: r.lay.pos[0], z: r.lay.pos[2], face: { mode: "point", p: [record[0], record[2]] } });
		addMove(r, j0, j0 + 4, r.rep.calm, { label: "listen" });
		r.needsStep = moved > 0.004 && r.floor;
	}
	mark(dropBeat, dropBeat + 8, "drop", "needle drop: everyone stops & turns to the record");
	const wakeBar = Math.ceil((dropBeat - prep.dbPhase) / 4) + 5;
	for (const r of list.filter((r) => r.pers.sleepy)) {
		const w0 = bar(wakeBar), wl = V.wake[0].beats;
		r.wake = w0;
		r.awake = true;
		r.joined.push({ b0: w0, b1: w0 + wl, from: 0, to: 1 });
		r.moves = r.moves.filter((m) => m.b0 >= w0 + wl);
		addMove(r, w0, w0 + wl, V.wake[0], { label: "wakes up", fade: 2 });
		setLook(r, w0 + 2, w0 + 10, record);
		r.rootSegs.push({ type: "hold", b0: -PAD, b1: w0 + wl, x: r.lay.pos[0], z: r.lay.pos[2], face: { mode: "yaw", yaw: r.lay.yaw } });
		r.rootSegs.push({ type: "walk", b0: w0 + wl, b1: w0 + wl + 4, pl: polyline([[r.lay.pos[0], r.lay.pos[2]], r.spot]), face: { mode: "yaw", yaw: r.yaw0 }, turnOnly: dist2(r.spot, [r.lay.pos[0], r.lay.pos[2]]) < 0.004 });
		mark(w0, w0 + wl, "wake", `${r.id} wakes up, stretches, and joins`, [r.id]);
		r.groggy = [w0 + wl, w0 + wl + 8];
	}

	// ---- reusable devices ----
	const pos = (r, b) => { let p = r.spot; for (const g of r.rootSegs) if (b >= g.b0 && b < g.b1 && g.type === "hold") p = [g.x, g.z]; return p; };
	function ripple(b0, src, label) {
		const c = V.ripple[0];
		for (const r of joinedRats(b0)) {
			const d = dist2(pos(r, b0), [src[0], src[2]]);
			const delay = Math.round(d * 3 * 2) / 2; // half-beat quantised, ~0.33 m per beat
			addMove(r, b0 + delay, b0 + delay + c.beats, c, { label: "whisker ripple", fade: 1 });
			r.events.push({ b: b0 + delay, type: "ripple" });
		}
		mark(b0, b0 + c.beats + 5, "ripple", label);
	}
	function unison(b0, len, clip, label, who = joinedRats(b0), type = "unison") {
		for (const r of who) { addMove(r, b0, b0 + len, clip, { label: "UNISON " + clip.name.replace(/^dance_(unison_)?/, ""), fade: 1 }); r.events.push({ b: b0, type: "hit" }); }
		mark(b0, b0 + len, type, label);
	}
	const unisonHit = (b, label) => unison(b, V.hit[0].beats, V.hit[0], label);
	function canon(b0, len, label, clip = V.unison.find((c) => !c.turn && c.beats >= 8) || V.unison[0]) {
		const gs = [groups.sink, groups.middle, groups.range].map((g) => (g || []).map((id) => R[id]).filter(Boolean));
		const seen = new Set(gs.flat());
		gs[1].push(...list.filter((r) => !seen.has(r)));
		gs.forEach((g, i) => { for (const r of g) if (joinedRats(b0).includes(r)) addMove(r, b0 + i * 4, b0 + len, clip, { label: `CANON ${clip.name.replace(/^dance_unison_/, "")} (${["sink", "middle", "range"][i]})` }); });
		mark(b0, b0 + len, "canon", label);
	}
	function domino(b0, src, label) {
		const clip = V.accent.find((c) => c.role === "hit") || V.hit[0];
		const rs = joinedRats(b0).sort((a, b) => dist2(pos(a, b0), [src[0], src[2]]) - dist2(pos(b, b0), [src[0], src[2]]));
		rs.forEach((r, i) => { const b = b0 + i * 0.5; addMove(r, b, b + clip.beats, clip, { label: "DOMINO hit", fade: 0.5 }); r.events.push({ b, type: "domino" }); });
		mark(b0, b0 + rs.length * 0.5 + clip.beats, "domino", label);
	}
	function watchers(focus, b0, b1, except, label = "watch & clap") {
		for (const o of joinedRats(b0)) {
			if (except.includes(o)) continue;
			const w = (o.pers.tags.includes("wild") || o.pers.tags.includes("bold")) && V.watch.length > 1 ? V.watch[1] : V.watch[0];
			addMove(o, b0, b1, w, { label });
			setLook(o, b0 - 1, b1, { rat: focus.id });
			if (o.floor) { const p = pos(o, b0); hold(o, b0 - 2, b1, { mode: "point", p: pos(focus, b0) }, p); }
		}
	}
	function feature(ids_, b0, len, clipName, label, faceEach = true) {
		const who = ids_.map((id) => R[id]).filter((r) => r && joinedRats(b0).includes(r));
		const clip = V.byName[clipName];
		if (who.length < 2 || !clip) return;
		for (const r of who) {
			addMove(r, b0, b0 + len, clip, { label: "FEATURE " + label });
			if (faceEach && r.floor) { const c = [who.reduce((a, o) => a + o.spot[0], 0) / who.length, who.reduce((a, o) => a + o.spot[1], 0) / who.length]; if (dist2(c, r.spot) > 0.02) hold(r, b0 - 1, b0 + len, { mode: "point", p: c }); }
		}
		for (const o of list) if (!who.includes(o) && joinedRats(b0).includes(o) && who.some((w) => dist2(w.spot, o.spot) < 0.45 && Math.abs(w.surf.top - o.surf.top) < 0.1)) setLook(o, b0, b0 + len, { rat: who[0].id });
		mark(b0, b0 + len, "feature", `feature: ${label} (${who.map((r) => r.id).join(", ")})`, who.map((r) => r.id));
	}
	// roll call: every rat's signature in turn, a beat apart, rolling from the record player outward
	function rollCall(b0, label) {
		const rs = joinedRats(b0).filter((r) => r.rep.sig).sort((a, b) => (a.home ?? 0) - (b.home ?? 0)).filter((r, i, arr) => true).sort((a, b) => dist2(pos(a, b0), [record[0], record[2]]) - dist2(pos(b, b0), [record[0], record[2]]));
		rs.forEach((r, i) => { const b = Math.max(b0 + i, Math.ceil(r.home ?? 0)); addMove(r, b, b + 4, r.rep.sig, { label: "ROLL CALL signature " + r.rep.sig.name.replace(/^dance_sig_/, "") }); r.events.push({ b, type: "rollcall" }); });
		mark(b0, b0 + rs.length + 4, "feature", label, rs.map((r) => r.id));
		return b0 + rs.length + 4;
	}
	function lookoutGlances(b0, b1) {
		for (const r of list.filter((r) => r.pers.glance)) {
			for (let b = b0 + 4; b + 2 < b1; b += 8) { const o = Math.floor(r.rnd() * 3); setLook(r, b + o, b + o + 2 + (r.rnd() < 0.4 ? 1 : 0), rain); }
			if (V.glance.length) for (let b = b0; b + 16 <= b1; b += 32) addMove(r, b, b + 8, V.glance[0], { label: "glance at the rain" });
		}
	}
	function callResponse(b0, b1) {
		const A = (groups.sink || []).map((id) => R[id]).filter((r) => r && joinedRats(b0).includes(r));
		const B = (groups.range || []).map((id) => R[id]).filter((r) => r && joinedRats(b0).includes(r));
		const M = list.filter((r) => !A.includes(r) && !B.includes(r) && joinedRats(b0).includes(r));
		const cen = (g) => [g.reduce((a, r) => a + r.spot[0], 0) / g.length, g.reduce((a, r) => a + r.spot[1], 0) / g.length];
		const cA = cen(A), cB = cen(B);
		let k = 0;
		for (let b = b0; b + 8 <= b1; b += 8, k++) {
			const [caller, answer, cc, ca] = k % 2 ? [B, A, cB, cA] : [A, B, cA, cB];
			for (const r of caller) {
				// call with your job: the signature move, punctuated by the call / response accent
				const acc = (k % 2 ? V.response : V.call)[0];
				if (r.rep.sig) { addMove(r, b, b + 6, r.rep.sig, { label: (k % 2 ? "RESPONSE " : "CALL ") + r.rep.sig.name.replace(/^dance_sig_/, "") }); addMove(r, b + 6, b + 8, V.hit[0].beats <= 2 ? V.hit[0] : (V.accent.find((c) => c.beats <= 2) || acc), { label: k % 2 ? "RESPONSE hit" : "CALL hit" }); }
				else addMove(r, b, b + 8, fits(r, acc) ? acc : V.call[0], { label: k % 2 ? "RESPONSE" : "CALL" });
				hold(r, b - 1, b + 8, { mode: "point", p: ca });
			}
			// watchers' heads ping-pong between the callers, a new caller every two beats
			const pingLook = (r) => { for (let q = 0; q < 4; q++) setLook(r, b + q * 2, b + q * 2 + 2, { rat: caller[(q + hashStr(r.id)) % caller.length].id }); };
			for (const r of answer) { addMove(r, b, b + 8, r.rep.calm, { label: "listen" }); hold(r, b - 1, b + 8, { mode: "point", p: cc }); pingLook(r); }
			for (const r of M) { addMove(r, b, b + 8, r.rep.calm, { label: "head-turn watch" }); pingLook(r); }
			mark(b, b + 8, k % 2 ? "response" : "call", k % 2 ? "range crew answers with their jobs" : "sink crew calls with their jobs");
		}
	}
	function rePair() {
		const used = new Set(pairs.flatMap((p) => [p[0] + "|" + p[1], p[1] + "|" + p[0]]));
		const pool = list.filter((r) => r.floor && !r.pers.sleepy);
		const taken = new Set(), out = [];
		const cand = [];
		for (const a of pool) for (const b of pool) if (a.id < b.id && !used.has(a.id + "|" + b.id)) cand.push([dist2(a.spot, b.spot), a, b]);
		cand.sort((x, y) => x[0] - y[0]);
		for (const [d, a, b] of cand) if (!taken.has(a) && !taken.has(b) && d < 0.42 && d > 0.13) { taken.add(a); taken.add(b); out.push([a.id, b.id]); }
		return out;
	}
	function partnerPhrase(b0, b1, pairList = pairs) {
		const done = [];
		for (const [ia, ib] of pairList) {
			const a = R[ia], b = R[ib];
			if (!a || !b || !V.partnerA.length) continue;
			if (!joinedRats(b0 - 8).includes(a) || !joinedRats(b0 - 8).includes(b)) continue;
			const d = dist2(a.spot, b.spot);
			if (Math.abs(a.surf.top - b.surf.top) > 0.05 || d > 0.42) continue;
			const clipA = V.partnerA[(hashStr(ia) + partnerDone) % V.partnerA.length], clipB = V.byName[clipA.partner];
			let pa = a.spot, pb = b.spot;
			if (a.floor && b.floor && d > 0.14) {
				const mid = [(a.spot[0] + b.spot[0]) / 2, (a.spot[1] + b.spot[1]) / 2], ux = (b.spot[0] - a.spot[0]) / d, uz = (b.spot[1] - a.spot[1]) / d;
				const others = list.filter((o) => o !== a && o !== b).map((o) => [o.spot[0], o.spot[1], 0.115]);
				pa = space.settle(a.surf, mid[0] - ux * 0.062, mid[1] - uz * 0.062, 0.055, others);
				pb = space.settle(b.surf, mid[0] + ux * 0.062, mid[1] + uz * 0.062, 0.055, [...others, [pa[0], pa[1], 0.112]]);
				if (dist2(pa, pb) < 0.105) { pa = a.spot; pb = b.spot; }
			}
			// partners only meet when their homes are close: the meet-up walks are not group-scheduled, so
			// long ones through a crowded counter would cut across other rats (SPEC §23a: simpler is better)
			if (dist2(a.spot, b.spot) > (choreo?.spacing?.partner_reach ?? 0.24)) continue;
			const path = (r, p) => (dist2(r.spot, p) < 0.005 ? null : space.findPath(r.surf, r.spot, p, 0.05));
			let A = path(a, pa), B = path(b, pb);
			if ((pa !== a.spot && !A) || (pb !== b.spot && !B)) { pa = a.spot; pb = b.spot; A = B = null; }
			const wOf = (pth) => (pth ? Math.max(2, Math.ceil(polyline(pth).length / clipTravelPerBeat(V.walk[0]))) : 0);
			const w = Math.max(wOf(A), wOf(B));
			if (w > 8) continue; // too far round the props to meet up
			if ((a.home ?? -1e9) > b0 - w - 1 || (b.home ?? -1e9) > b0 - w - 1) continue; // still walking back from a formation
			if (!isFree(a, b0 - w - 1, b1 + w + 1) || !isFree(b, b0 - w - 1, b1 + w + 1)) continue; // already sent somewhere
			const go = (r, p, pth, other) => {
				if (!pth) { hold(r, b0 - 1, b1, { mode: "point", p: other }); return; }
				const pl = polyline(pth);
				r.rootSegs.push({ type: "walk", b0: b0 - w, b1: b0, pl, face: { mode: "heading" } });
				addMove(r, b0 - w, b0, V.walk[0], { label: "to partner" });
				hold(r, b0, b1, { mode: "point", p: other }, p);
				r.rootSegs.push({ type: "walk", b0: b1, b1: b1 + w, pl: polyline(pth.slice().reverse()), face: { mode: "heading" } });
				addMove(r, b1, b1 + w, V.walk[0], { label: "back home (partner)" });
			};
			go(a, pa, A, pb); go(b, pb, B, pa);
			addMove(a, b0, b1, clipA, { label: "PARTNER " + clipA.name.replace(/^dance_partner_/, "").replace(/_a$/, "") });
			addMove(b, b0, b1, clipB, { label: "PARTNER " + clipB.name.replace(/^dance_partner_/, "").replace(/_b$/, "") });
			setLook(a, b0, b1, { rat: b.id });
			setLook(b, b0, b1, { rat: a.id });
			done.push(ia, ib);
		}
		partnerDone++;
		if (done.length) mark(b0, b1, "partner", `partners face off (${done.length / 2} pairs, across the counter)`, done);
	}
	function solo(r, b0, beats, clip, label, at = null) {
		soloists.push(r.id);
		addMove(r, b0, b0 + beats, clip, { label: "SOLO " + clip.name.replace(/^dance_solo_/, ""), fade: 1, noFit: true });
		setLook(r, b0, b0 + beats, camera);
		hold(r, at ? b0 : b0 - 2, b0 + beats, { mode: "point", p: [camera[0], camera[2]] }, at || pos(r, b0));
		watchers(r, b0, b0 + beats, [r]);
		mark(b0, b0 + beats, "solo", `${label}: ${r.id}`, [r.id]);
		unisonHit(b0 + beats, `everyone answers the ${r.id} solo`);
	}

	// ---------------------------------------------------------------- group travel
	// Walk a set of rats from "outside" positions to "inside" targets (gather) or back (disperse),
	// on A* paths around props and around each other's targets; departures are scheduled greedily so
	// that no two walkers (or a walker and a standing rat) come closer than their spaces.
	const counter = space.surfaces.find((x) => x.kind === "floor");
	const wpb = clipTravelPerBeat(V.walk[0]) * 1.35; // brisk walk (m / beat)
	const walkPos = (pl, u) => { const q = along(pl, smooth(u) * pl.length); return [q[0], q[1]]; };
	// oriented body capsules (same model as the test): rump → nose along yaw
	const FPg = choreo?.footprint || {}, HWg = FPg.half_width ?? 0.03;
	const NOSEg = Math.max(0, (FPg.nose ?? 0.093) - HWg), RUMPg = Math.max(0, (FPg.rump ?? 0.068) - HWg);
	const capSeg = (p, yaw) => { const sx = Math.sin(yaw), sz = Math.cos(yaw); return [[p[0] - sx * RUMPg, p[1] - sz * RUMPg], [p[0] + sx * NOSEg, p[1] + sz * NOSEg]]; };
	const ptSegG = (q, a, b) => { const dx = b[0] - a[0], dz = b[1] - a[1], L = dx * dx + dz * dz, u = L > 1e-12 ? Math.max(0, Math.min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dz) / L)) : 0; return Math.hypot(q[0] - a[0] - u * dx, q[1] - a[1] - u * dz); };
	const capDist = (p, ya, q, yb) => { const [a0, a1] = capSeg(p, ya), [b0, b1] = capSeg(q, yb); return Math.min(ptSegG(a0, b0, b1), ptSegG(a1, b0, b1), ptSegG(b0, a0, a1), ptSegG(b1, a0, a1)); };
	let DBG = null;
	const whyRoute = {}; // debug: why a route failed / degraded, per rat
	function plan2(items, { mode, fixed, until, standIn, statics, approach }) {
		// mode "in": everyone must be inside by `fixed` (latest departure from outside ≥ until);
		// mode "out": departures from inside in [fixed, until].
		for (const p of items) {
			// with a fill order, only the slots filled before mine (and left after mine) are in the way
			// filled slots are bodies (capsules along the slot's yaw): side by side they leave a walker's
			// width between them, which one big circle per slot would wall off
			const slotYaw = (o) => (o.q ? o.q[2] : o.yaw ?? 0);
			const avoidIn = items.filter((o) => o !== p && (o.ord === undefined || o.ord < p.ord)).flatMap((o) => { const R = standIn + HWg + 0.006, [a, c] = capSeg(o.at, slotYaw(o)); return [[o.at[0], o.at[1], R], [a[0], a[1], R], [c[0], c[1], R]]; });
			const avoidOut = items.filter((o) => o !== p).map((o) => [o.out[0], o.out[1], o.outSpace + 0.042]);
			const a0r = approach ? approach(p) : null;
			// an approach is one point, or a lead-out list (e.g. along the lane, then a step upstage)
			const leads = a0r ? (Array.isArray(a0r[0]) ? a0r : [a0r]) : [];
			const a0 = leads.length ? leads[leads.length - 1] : null;
			const start = a0 || p.at;
			// a standing rat can tuck in ("make way"): if the roomy path fails, plan against tucked radii
			const PATHC = choreo?.spacing?.path_clearance ?? 0.042;
			// tucked-in rats ("make way") need only their tuck reach + a walker's half width (capsules, §20b)
			const TK = (V.makeWay?.space ?? 0.036) + HWg + 0.002;
			const tight = (L) => L.map(([x, z, r]) => [x, z, Math.min(r, TK)]);
			const tighter = (L) => L.map(([x, z, r]) => [x, z, Math.min(r, TK - 0.008)]);
			// a crowded home sits inside its neighbours' circles: shrink any circle that swallows an end point
			const ends = (L) => L.map(([x, z, r]) => [x, z, Math.min(r, Math.hypot(x - start[0], z - start[1]) - 0.003, Math.hypot(x - p.out[0], z - p.out[1]) - 0.003)]).filter((c) => c[2] > 0.008);
			const fp = space.findPath;
			space.findPath = (sf, a, b, cl, L) => fp(sf, a, b, cl, L && ends(L));
			const tries = [
				() => space.findPath(counter, start, p.out, PATHC, [...statics, ...avoidIn, ...avoidOut]),
				() => space.findPath(counter, start, p.out, PATHC, [...tight(statics), ...avoidIn, ...tight(avoidOut)]),
				() => space.findPath(counter, start, p.out, PATHC, [...tight(statics), ...tight(avoidIn), ...tight(avoidOut)]),
				() => space.findPath(counter, start, p.out, 0.034, [...tighter(statics), ...tighter(avoidIn), ...tighter(avoidOut)]),
				() => space.findPath(counter, start, p.out, 0.034, [...tighter(statics), ...tighter(avoidOut)]),
				() => space.findPath(counter, start, p.out, 0.034, tighter(statics)),
				() => space.findPath(counter, start, p.out, PATHC),
			];
			let sub = null, lvl = 0;
			// every accepted path keeps the prop clearance on every segment (some fallbacks do not)
			const propsOk = (pth) => !!pth && pth.every((q, i) => i === 0 || space.lineFree(counter, Math.min(PATHC, 0.0415), pth[i - 1], q));
			try { for (; lvl < tries.length && !sub; lvl++) { sub = tries[lvl](); if (sub && !propsOk(sub)) sub = null; } if (!sub) sub = tries[tries.length - 1](); if (opts_.debug && lvl > 4) console.log("why", p.r.id, mode, fixed, "statics", !!space.findPath(counter, start, p.out, PATHC, statics), "slots", !!space.findPath(counter, start, p.out, PATHC, avoidIn), "homes", !!space.findPath(counter, start, p.out, PATHC, avoidOut), "none", !!space.findPath(counter, start, p.out, PATHC), JSON.stringify(start), JSON.stringify(p.out)); } finally { space.findPath = fp; }
			if (opts_.debug && lvl > 1) (whyRoute[p.r.id] = whyRoute[p.r.id] || []).push(`${mode}@${fixed}: path needed fallback level ${lvl} (${["roomy", "tight statics", "tight all", "tighter", "no slots", "statics only", "props only"][lvl - 1]})`);
			if (opts_.debug && lvl > 3) console.log("path level", lvl, p.r.id, mode, fixed);
			if (false) sub = space.findPath(counter, start, p.out, PATHC, [...statics, ...avoidIn, ...avoidOut]) || space.findPath(counter, start, p.out, PATHC, [...tight(statics), ...avoidIn, ...tight(avoidOut)]) || space.findPath(counter, start, p.out, PATHC, [...tight(statics), ...tight(avoidIn), ...tight(avoidOut)]) || space.findPath(counter, start, p.out, 0.037, [...tight(statics), ...tight(avoidIn)]) || space.findPath(counter, start, p.out, 0.034, [...tighter(statics), ...tighter(avoidIn), ...tighter(avoidOut)]) || space.findPath(counter, start, p.out, PATHC);
			if (!sub) { sub = [start, p.out]; if (opts_.debug) console.log("no path", p.r.id, start, p.out); }
			p.path = polyline(a0 ? [p.at, ...leads.slice(0, -1), ...sub] : sub);
			p.nLead = leads.length;
			p.w = Math.max(2, Math.ceil(p.path.length / wpb));
			p.dep = undefined;
		}
		const ear = (p) => (mode === "in" ? 0 : fixed), lat = (p) => (mode === "in" ? Math.max(0, fixed - until - p.w) : Math.max(fixed, until - p.w));
		// yaws for the capsule cost: walkers face along their path, rats standing in a slot face its yaw
		// (formations face the camera), rats at home face their home yaw
		const walkYaw = (pl, u) => along(pl, Math.max(0, Math.min(1, smooth(u))) * pl.length)[2];
		const yawIn = (p) => (p.q ? p.q[2] : p.yaw ?? (mode === "in" || p.r.spot !== p.out ? 0 : p.r.yaw0));
		const yawOut = (p) => (dist2(p.out, p.r.spot) < 0.01 ? p.r.yaw0 ?? 0 : 0);
		const cost = (p, h) => {
			let bad = 0;
			for (let tt = h - 1; tt <= h + p.w + 2; tt += 0.25) {
				const me = tt < h ? p.at : tt < h + p.w ? walkPos(p.path, (tt - h) / p.w) : p.out;
				const myaw = tt < h ? yawIn(p) : tt < h + p.w ? walkYaw(p.path, (tt - h) / p.w) : yawOut(p);
				// capsule rule (§20b, as the test measures it): a walker is its body half width; a rat back at
				// home can tuck in to let it pass (make-way pass), so it counts with its tuck reach
				const WB = HWg + 0.004, HOME = (sp) => Math.min(sp, TUCK);
				const ms = tt < h ? (mode === "in" ? standIn : Math.max(standIn, tt > h - 1 ? WB : 0)) : tt < h + p.w - 1 ? WB : tt < h + p.w ? Math.max(WB, mode === "in" ? standIn : HOME(p.outSpace)) : HOME(p.outSpace);
				for (const o of items) {
					if (o === p) continue;
					let op, os, oy;
					if (o.dep === undefined || tt < o.dep) { op = o.at; os = standIn; oy = yawIn(o); }
					else if (tt < o.dep + o.w) { op = walkPos(o.path, (tt - o.dep) / o.w); os = tt < o.dep + o.w - 1 ? WB : Math.max(WB, HOME(o.outSpace)); oy = walkYaw(o.path, (tt - o.dep) / o.w); }
					else { op = o.out; os = HOME(o.outSpace); oy = yawOut(o); }
					if (Math.abs(me[0] - op[0]) > 0.4 || Math.abs(me[1] - op[1]) > 0.4) continue;
					// oriented capsules (rump → nose along yaw), as the test measures them
					const d = capDist(me, myaw, op, oy), need = Math.max(HWg, ms - 0.004) + Math.max(HWg, os - 0.004) + 0.002;
					if (d < need) { bad += need - d; if (DBG) DBG[o.r.id + (tt < h ? "@pre" : tt < h + p.w ? "@walk" : "@post")] = (DBG[o.r.id + (tt < h ? "@pre" : tt < h + p.w ? "@walk" : "@post")] || 0) + need - d; }
				}
				for (const st of statics) { const d = dist2(me, st) - st[2] - (ms - 0.04); if (d < 0) { bad -= d; if (DBG) DBG.statics = (DBG.statics || 0) - d; } }
			}
			return bad;
		};
		const WS = V.walk[0].space;
		const TUCK = (V.makeWay?.space ?? 0.041) + 0.002;
		if (items.length && items[0].ord !== undefined) {
			// ordered fill: last-in / first-out slots are scheduled first, departures never decrease
			items.sort((a, b) => b.ord - a.ord);
			let lo = null;
			for (const p of items) {
				let best = null, bb = 1e9;
				const from_ = Math.max(ear(p), lo ?? ear(p));
				for (let h = from_; h <= Math.max(from_, lat(p)); h += 0.5) {
					const c = cost(p, h);
					if (c < bb - 1e-9) { bb = c; best = h; }
					if (c === 0) break;
				}
				p.dep = best; p.bad = bb; lo = best;
			}
		} else {
		items.sort((a, b) => b.w - a.w);
		for (let pass = 0; pass < 10; pass++) {
			let total = 0;
			if (pass > 0) items.sort((a, b) => (b.bad || 0) - (a.bad || 0));
			for (const p of items) {
				const keep = p.dep;
				p.dep = undefined;
				let best = keep ?? ear(p), bb = keep !== undefined ? cost(p, keep) : 1e9;
				for (let h = ear(p); h <= lat(p); h += 0.5) {
					const c = cost(p, h);
					if (c < bb - 1e-9) { bb = c; best = h; }
					if (c === 0 && pass === 0) break;
				}
				p.dep = best; p.bad = bb; total += bb;
			}
			if (total === 0) break;
		}
		}
		if (opts_.debug) for (const p of items) if (p.bad > 0.02) { DBG = {}; cost(p, p.dep); console.log("travel", mode, fixed, p.r.id, "bad", p.bad.toFixed(3), JSON.stringify(Object.fromEntries(Object.entries(DBG).map(([k, v]) => [k, +v.toFixed(3)])))); DBG = null; }
		for (const p of items) {
			if (mode === "in") { p.g1 = fixed - p.dep; p.g0 = p.g1 - p.w; p.inPath = polyline(p.path.pts.slice().reverse()); }
			else { p.h0 = p.dep; p.h1 = p.dep + p.w; }
		}
		return items;
	}
	// standing rats as oriented capsules (rump, middle, nose circles along their home yaw, §20b)
	const CAPS_SHRINK = choreo?.spacing?.capsule_static_shrink ?? 0.03;
	const staticsFor = (who) => list.filter((o) => o.surf === counter && !who.includes(o)).flatMap((o) => {
		const R = 0.04 + Math.min(0.062, o.free) + 0.004, [a, b] = capSeg(o.spot, o.yaw0 ?? 0), rc = Math.max(0.04 + 0.004, R - (CAPS_SHRINK ?? 0.03));
		return [[o.spot[0], o.spot[1], R], [a[0], a[1], rc], [b[0], b[1], rc], [(a[0] + o.spot[0]) / 2, (a[1] + o.spot[1]) / 2, rc], [(b[0] + o.spot[0]) / 2, (b[1] + o.spot[1]) / 2, rc]];
	});
	// formations centre on the camera's x where the front strip allows
	const CX = Math.max(counter ? counter.x[0] + 0.5 : 0, Math.min(counter ? counter.x[1] - 0.5 : 0, camera[0]));
	const reachable = (r, q) => (r.surf === counter || r.hopper) && !!space.findPath(counter, outPos(r), q, 0.04);

	// ---------------------------------------------------------------- formations
	// Two staggered rows along the counter front, centred on the hero zone, facing camera; perched
	// rats (sill, shelf, stands, range ledge) are the natural high tier behind them.
	// formation spacing: a fixed budget (moves are swapped for compact variants to fit, see addMove)
	const FS = choreo?.spacing?.formation_space ?? 0.05;
	FS_ = FS;
	const SP = 2 * FS + 0.012;
	const FILL_OUT_IN = (choreo?.spacing?.formation_fill ?? "out_in") === "out_in"; // outer slots first: the row is a wall once filled
	const SOLO_SP = Math.max(0.05, ...V.solo.map((c) => c.space));
	// oriented capsule: a rat facing the camera reaches half a body length toward the edge (§20b)
	const HL = choreo?.footprint?.nose ?? (choreo?.footprint?.length ?? 0.14) / 2; // root → nose (rig contract)
	const stageSpot = (centre) => [centre, counter.z[1] - Math.max(SOLO_SP, HL) - 0.012]; // downstage, near the lip
	function formationSlots(n, { centre = CX, stage = false } = {}) {
		if (!counter) return [];
		// the featured rat takes the centre slot of the front row (a separate stage spot in front of the
		// row would push the whole line upstage into the props)
		const zA = counter.z[1] - Math.max(FS, HL) - 0.012, zB = zA - Math.sqrt(Math.max(0, SP * SP - (SP / 2) ** 2)) - 0.002;
		const stg = stageSpot(centre);
		const cand = [];
		for (const [z, off, row] of [[zA, 0, 0]]) { void zB;
			for (let x = centre - 1.6 + off; x <= centre + 1.6; x += SP) {
				if (space.clearance(counter, x, z) < FS + 0.002) continue;

				cand.push({ at: [x, z], row, d: Math.abs(x - centre) + row * 0.05 });
			}
		}
		// keep only slots connected to the centre (props can split the front strip)
		// only the contiguous front strip around the centre: the slot must be reachable along the row
		const ok = cand.filter((c) => { const pth = space.findPath(counter, c.at, [centre, zA], 0.04); return pth && polyline(pth).length <= Math.abs(c.at[0] - centre) + 0.08; });
		ok.sort((a, b) => a.d - b.d);
		const out = ok.slice(0, n);
		if (stage && out.length) out[0].stage = true; // nearest the centre
		return out;
	}
	function formation(who, arrive, leave, { label, stage = null, gatherFrom = arrive - 16, leaveUntil = leave + 16, from = null, face = 0, noDisperse = false } = {}) {
		// who: floor rats that can reach the front; stage: rat that takes the front-centre stage slot
		const cand = who.filter((r) => reachable(r, [CX, counter.z[1] - FS - 0.006]) && isFree(r, gatherFrom - 1, leaveUntil + 1));
		const all0 = formationSlots(cand.length + 6, { stage: !!stage });
		if (!all0.length) return [];
		const src0 = (r) => (from ? from(r) : outPos(r));
		let members = cand.slice();
		let rest, centreSlot;
		for (;;) {
			// slots must keep clear of the homes of every counter rat that is NOT in the formation
			const outsiders = list.filter((o) => o.surf === counter && !members.includes(o));
			const okSlot = (sl) => outsiders.every((o) => dist2(o.spot, sl.at) >= (sl.stage ? SOLO_SP : FS) + Math.min(0.062, o.free) + 0.008);
			const slots = all0.filter(okSlot);
			centreSlot = stage && members.includes(stage) ? slots.find((x) => x.stage) : null;
			rest = slots.filter((x) => !x.stage);
			const need = members.length - (centreSlot ? 1 : 0);
			if (rest.length >= need || members.length <= 2) { rest = rest.slice(0, need); break; }
			// drop the member furthest from any slot
			let worst = null, wd = -1;
			for (const r of members) { if (r === stage) continue; const d = Math.min(...rest.map((x) => dist2(src0(r), x.at)), 9); if (d > wd) { wd = d; worst = r; } }
			members = members.filter((r) => r !== worst);
		}
		if (centreSlot) members = members.filter((r) => r !== stage);
		if (opts_.debug) console.log("formation", label, "cand", cand.length, "slots0", all0.length, "members", members.length, "rest", rest.length, all0.map((x) => x.at[0].toFixed(2)).join(","));
		// assign by greedy nearest pairs (rats already standing near a slot take it → short, uncrossed walks)
		const src = (r) => (from ? from(r) : outPos(r));
		// order-preserving assignment along the row (rats by x of where they start, slots by x): no two
		// walks cross, so nobody has to walk past the whole line
		const assign = [];
		{
			const rs = members.slice().sort((a, b) => src(a)[0] - src(b)[0] || (a.id < b.id ? -1 : 1));
			const sl = rest.slice().sort((a, b) => a.at[0] - b.at[0]);
			for (let i = 0; i < Math.min(rs.length, sl.length); i++) assign.push([rs[i], sl[i]]);
		}
		const items = assign.map(([r, sl]) => ({ r, at: sl.at, out: src(r), outSpace: from ? 0.04 : outSp(r), row: sl.row, ord: sl.row * 100 + (FILL_OUT_IN ? -Math.abs(sl.at[0] - CX) : Math.abs(sl.at[0] - CX)) }));
		if (stage && centreSlot && cand.includes(stage)) items.push({ r: stage, at: centreSlot.at, out: from ? from(stage) : outPos(stage), outSpace: from ? 0.04 : outSp(stage), row: 0, ord: -1 });
		let all = items.map((p) => p.r);
		let st = staticsFor(all);
		plan2(items, { mode: "in", fixed: arrive, until: gatherFrom + 2, standIn: FS, statics: st });
		// anyone who cannot get in without brushing someone stays home this time (and retry once)
		for (let k = 0; k < 4 && items.some((p) => p.bad > 0.25); k++) {
			const drop = items.filter((p) => p.bad > 0.25 && p.r !== stage).sort((a, b) => b.bad - a.bad).slice(0, 1);
			if (opts_.debug) console.log("formation drop", drop.map((d) => d.r.id + ":" + d.bad.toFixed(2)).join(" "));
			if (!drop.length) break;
			for (const d of drop) items.splice(items.indexOf(d), 1);
			all = items.map((p) => p.r);
			st = staticsFor(all);
			plan2(items, { mode: "in", fixed: arrive, until: gatherFrom + 2, standIn: FS, statics: st });
		}
		for (const p of items) {
			if (!from) hopDown(p.r, p.g0);
			if (from && p.g0 > gatherFrom) { hold(p.r, gatherFrom, p.g0, { mode: "yaw", yaw: 0 }, p.out); addMove(p.r, gatherFrom, p.g0, V.line[0], { label: "in line" }); }
			p.r.rootSegs.push({ type: "walk", b0: p.g0, b1: p.g1, pl: p.inPath, face: { mode: "heading" } });
			addMove(p.r, p.g0, p.g1, V.walk[0], { label: "into formation" });
			if (arrive > p.g1) addMove(p.r, p.g1, arrive, V.line[0], { label: "in formation" });
			hold(p.r, p.g1, leave, { mode: "yaw", yaw: face }, p.at);
			(p.r.fwin = p.r.fwin || []).push([p.g1, leave]);
			addMove(p.r, arrive, leave, V.line[0], { label: "in formation" });
		}
		if (noDisperse) { mark(Math.min(...items.map((p) => p.g0)), arrive, "formation", `${label}: ${items.length} rats travel into a line facing camera`, all.map((r) => r.id)); return items; }
		// disperse back home
		const back = items.map((p) => ({ r: p.r, at: p.at, out: outPos(p.r), outSpace: outSp(p.r), ord: p.ord }));
		plan2(back, { mode: "out", fixed: leave, until: leaveUntil - 2, standIn: FS, statics: st });
		for (const p of back) {
			hold(p.r, leave, p.h0, { mode: "yaw", yaw: face }, p.at);
			if (p.h0 > leave) addMove(p.r, leave, p.h0, V.line[0], { label: "waiting to go home" });
			p.r.rootSegs.push({ type: "walk", b0: p.h0, b1: p.h1, pl: p.path, face: { mode: "heading" } });
			addMove(p.r, p.h0, p.h1, V.walk[0], { label: "back home" });
			p.r.home = hopUp(p.r, p.h1);
		}
		mark(Math.min(...items.map((p) => p.g0)), arrive, "formation", `${label}: ${items.length} rats travel into a front line facing camera`, all.map((r) => r.id));
		mark(leave, Math.max(...back.map((p) => p.h1)), "formation", "formation breaks: everyone home", all.map((r) => r.id));
		return items;
	}
	// perched rats on low perches (stands, the sill) hop down to the counter for the travel beats
	for (const r of list) {
		if (!counter || r.floor || r.surf.top - counter.top > 0.1 || /ledge/.test(r.surf.id)) continue;
		const avoid = list.filter((o) => o !== r && o.surf === counter).flatMap((o) => [[o.spot[0], o.spot[1], 0.11], [o.lay.pos[0], o.lay.pos[2], 0.1]]);
		let best = null;
		for (const [dx, dz] of [[0, 0.11], [-0.11, 0.04], [0.11, 0.04], [-0.12, 0], [0.12, 0], [0, -0.11], [0, 0.17], [0, 0.22]]) {
			const q = space.settle(counter, r.spot[0] + dx, Math.min(counter.z[1] - 0.05, Math.max(counter.z[0] + 0.05, r.spot[1] + dz)), 0.05, avoid);
			const segClear = list.filter((o) => o !== r && o.surf === counter).every((o) => { for (let f = 0; f <= 1; f += 0.1) if (dist2([r.spot[0] + (q[0] - r.spot[0]) * f, r.spot[1] + (q[1] - r.spot[1]) * f], o.spot) < 0.085) return false; return true; });
			if (segClear && space.clearance(counter, q[0], q[1]) >= 0.049 && avoid.every(([ax, az, ar]) => Math.hypot(q[0] - ax, q[1] - az) >= ar - 1e-3) && dist2(q, r.spot) < 0.26) { best = q; break; }
		}
		if (best) { r.entry = best; r.hopper = true; }
	}
	const outPos = (r) => (r.hopper ? r.entry : r.spot);
	const outSp = (r) => (r.hopper ? 0.045 : Math.min(0.062, r.free));
	const hopDown = (r, b1) => { if (!r.hopper) return; r.rootSegs.push({ type: "hop", b0: b1 - 2, b1, from: r.spot, to: r.entry, y0: r.lay.pos[1], y1: counter.top }); addMove(r, b1 - 2.5, b1 + 1, V.hop, { label: "hop down" }); (r.hops = r.hops || []).push([b1 - 2.5, b1 + 1, "hop down"]); };
	const hopUp = (r, b0) => { if (!r.hopper) return b0; r.rootSegs.push({ type: "hop", b0, b1: b0 + 2, from: r.entry, to: r.spot, y0: counter.top, y1: r.lay.pos[1] }); addMove(r, b0 - 0.5, b0 + 3, V.hop, { label: "hop back up" }); (r.hops = r.hops || []).push([b0 - 0.5, b0 + 3, "hop back up"]); hold(r, b0 + 2, b0 + 3, { mode: "yaw", yaw: r.yaw0 }); return b0 + 2; };
	const floorRats = () => list.filter((r) => (r.surf === counter || r.hopper) && !r.pers.sleepy);
	const floorAll = (b) => list.filter((r) => (r.surf === counter || r.hopper) && joinedRats(b).includes(r));

	// intro: rats whose dance spot differs from their task spot step over, scheduled so nobody bumps
	{
		const st = list.filter((r) => r.floor && r.needsStep && !r.pers.sleepy);
		const items = st.map((r) => ({ r, at: [r.lay.pos[0], r.lay.pos[2]], out: r.spot, outSpace: Math.min(0.062, r.free) }));
		// intro hold (seconds, choreo.spacing.intro_hold_s or opts.introHold): nobody leaves home before it,
		// so an async (Worker) build can arrive during the intro and take over from in-place grooves
		const holdS = opts.introHold ?? choreo?.spacing?.intro_hold_s ?? 0;
		const holdB = holdS > 0 ? beatAt(prep, holdS) : -1e9;
		const fixed = Math.max(Math.max(...st.map((r) => r.dropIn), dropBeat) + 2, holdB);
		if (items.length) {
			plan2(items, { mode: "out", fixed, until: Math.max(S0.b1 - 2, fixed + 6), standIn: 0.04, statics: staticsFor(st).filter(() => true) });
			for (const p of items) {
				const r = p.r;
				r.rootSegs.push({ type: "walk", b0: p.h0, b1: p.h1, pl: p.path, face: { mode: "heading" } });
				addMove(r, p.h0, p.h1, V.walk[0], { label: "step in" });
				hold(r, p.h1, S0.b1, { mode: "point", p: [record[0] * 0.5 + camera[0] * 0.5, record[2] * 0.5 + camera[2] * 0.5] });
			}
		}
		for (const r of list.filter((r) => !r.floor && !r.pers.sleepy && dist2(r.spot, [r.lay.pos[0], r.lay.pos[2]]) > 0.004)) {
			const pth = space.findPath(r.surf, [r.lay.pos[0], r.lay.pos[2]], r.spot, 0.03) || [[r.lay.pos[0], r.lay.pos[2]], r.spot];
			const b0 = Math.max(r.dropIn + 4, holdB), w = Math.max(2, Math.ceil(polyline(pth).length / 0.05));
			r.rootSegs.push({ type: "walk", b0, b1: b0 + w, pl: polyline(pth), face: { mode: "heading" } });
			addMove(r, b0, b0 + w, V.walk[0], { label: "step in" });
			hold(r, b0 + w, S0.b1, { mode: "point", p: [record[0] * 0.5 + camera[0] * 0.5, record[2] * 0.5 + camera[2] * 0.5] });
			r.stepped = true;
		}
		for (const r of list.filter((r) => !r.needsStep && !r.stepped && !r.pers.sleepy)) hold(r, r.dropIn + 4, S0.b1, { mode: "point", p: [record[0] * 0.5 + camera[0] * 0.5, record[2] * 0.5 + camera[2] * 0.5] });
	}
	// ---------------------------------------------------------------- per-section templates
	let partnerDone = 0, congaInfo = null;
	const soloists = [];
	const pickSoloist = (want) => {
		for (const id of want) if (R[id] && !soloists.includes(id)) return R[id];
		return list.find((r) => !soloists.includes(r.id) && (r.pers.tags.includes("bold") || r.pers.tags.includes("wild"))) || list[0];
	};
	// ---------------------------------------------------------------- devices (choreo events)
	function soloDownstage(r, b0, len, c, label) {
		const stg = stageSpot(CX);
		if (!(counter && (r.surf === counter || r.hopper) && space.clearance(counter, stg[0], stg[1]) >= SOLO_SP) || !isFree(r, b0 - 18, b0 + len + 22)) return solo(r, b0, len, c, label);
		{
				const it = [{ r, at: stg, out: outPos(r), outSpace: outSp(r) }];
				const sb = b0;
				const st = staticsFor([r]);
				plan2(it, { mode: "in", fixed: sb, until: sb - 14, standIn: SOLO_SP, statics: st });
				const p = it[0];
				hopDown(r, p.g0);
				r.rootSegs.push({ type: "walk", b0: p.g0, b1: p.g1, pl: p.inPath, face: { mode: "heading" } });
				addMove(r, p.g0, p.g1, V.walk[0], { label: "the old chef shuffles downstage" });
				hold(r, p.g1, sb + len, { mode: "point", p: [camera[0], camera[2]] }, stg);
				if (sb > p.g1) addMove(r, p.g1, sb, r.rep.sig || r.rep.calm, { label: "settling in" });
				solo(r, sb, len, c, label, stg);
				const bk = [{ r, at: stg, out: outPos(r), outSpace: outSp(r) }];
				plan2(bk, { mode: "out", fixed: sb + len + 4, until: sb + len + 20, standIn: SOLO_SP, statics: st });
				hold(r, sb + len, bk[0].h0, { mode: "point", p: [camera[0], camera[2]] }, stg);
				r.rootSegs.push({ type: "walk", b0: bk[0].h0, b1: bk[0].h1, pl: bk[0].path, face: { mode: "heading" } });
				addMove(r, bk[0].h0, bk[0].h1, V.walk[0], { label: "back to the matchbox" });
				hopUp(r, bk[0].h1);
		}
	}
	function finale(s) {
		const lastDown = prep.dbPhase + Math.floor((nBeats - 1 - prep.dbPhase) / 4) * 4;
		const bow = V.bow;
		const tab = V.tableau || bow;
		const endHold = nBeats + 2, leave = endHold + 4;
		const ff = lastFormation?.persist && lastFormation.items.length ? lastFormation.items : formation(floorAll(s.b1 - 30), lastDown - 12, leave, { label: "final formation", gatherFrom: s.b1 - 50, noDisperse: true });
		if (lastFormation?.persist) mark(lastDown - 12, leave, "formation", `final formation: the apex line stays up, ${ff.length} rats`, ff.map((p) => p.r.id));
		const inF = new Set(ff.map((p) => p.r));
		if (bow) unison(lastDown - 8, bow.beats, bow, "final bow to camera");
		if (tab) unison(lastDown, endHold - lastDown, tab, "final tableau on the last downbeat");
		for (const r of list.filter((r) => !r.floor && !inF.has(r))) hold(r, lastDown - 10, leave, { mode: "point", p: [camera[0], camera[2]] });
		// after the last note: shake it off, walk home, then back to the station; joined ramps down there
		const shake = V.exit;
		if (shake) for (const r of list) addMove(r, endHold, leave, shake, { label: "shake it off" });
		mark(endHold, leave + 24, "drop", "after the record: shake it off, back to the stations");
		// straight from the tableau (or home spot) back to each rat's task station
		const t0 = leave;
		const lp = (r) => [r.lay.pos[0], r.lay.pos[2]];
		const its = [];
		for (const p of ff) its.push({ r: p.r, at: p.at, out: p.r.hopper ? p.r.entry : lp(p.r), outSpace: 0.04, ord: p.ord });
		for (const r of list) if (r.floor && !inF.has(r) && dist2(r.spot, lp(r)) > 0.004) its.push({ r, at: r.spot, out: lp(r), outSpace: 0.04, ord: 1000 });
		if (its.length) plan2(its, { mode: "out", fixed: t0, until: t0 + (choreo?.spacing?.station_walk_beats ?? 40), standIn: 0.045, statics: staticsFor(its.map((p) => p.r)) });
		let tEnd = t0;
		for (const p of its) {
			const r = p.r;
			hold(r, t0, p.h0, { mode: "yaw", yaw: inF.has(r) ? 0 : r.yaw0 }, p.at);
			if (p.h0 > t0) addMove(r, t0, p.h0, V.line[0], { label: "waiting to go back to work" });
			r.rootSegs.push({ type: "walk", b0: p.h0, b1: p.h1, pl: p.path, face: { mode: "heading" } });
			addMove(r, p.h0, p.h1, V.walk[0], { label: "back to the station" });
			const e = r.hopper ? hopUp(r, p.h1) : p.h1;
			if (!r.hopper) hold(r, p.h1, nBeats + PAD, { mode: "yaw", yaw: r.lay.yaw }, p.out);
			else hold(r, e, nBeats + PAD, { mode: "yaw", yaw: r.lay.yaw }, r.spot);
			tEnd = Math.max(tEnd, e);
		}
		// rats that never left their spot (perchers) or hopped back up to it still have to end exactly on
		// the director's layout pose: a short walk along their own perch / spot
		const inIts = new Set(its.filter((p) => !p.r.hopper).map((p) => p.r));
		for (const r of list) {
			if (inIts.has(r)) continue;
			const from = r.hopper ? Math.max(t0, ...its.filter((p) => p.r === r).map((p) => p.h1 + 2)) : t0;
			if (dist2(r.spot, lp(r)) <= 0.004) continue;
			const w = Math.max(2, Math.ceil(dist2(r.spot, lp(r)) / (wpb * 0.6)));
			r.rootSegs.push({ type: "walk", b0: from + 1, b1: from + 1 + w, pl: polyline([r.spot, lp(r)]), face: { mode: "yaw", yaw: r.lay.yaw }, toLayout: true });
			hold(r, from + 1 + w, nBeats + PAD, { mode: "yaw", yaw: r.lay.yaw }, lp(r));
			addMove(r, from + 1, from + 1 + w, V.walk[0], { label: "back to the station" });
			tEnd = Math.max(tEnd, from + 1 + w);
		}
		for (const r of list) r.joined.push({ b0: tEnd + 1, b1: tEnd + 5, from: 1, to: 0 });
	}
	function freeze(b, len, label) {
		for (const r of joinedRats(b)) {
			const m = r.moves.find((x) => x.b0 <= b && b < x.b1);
			if ((m && (m.kind === "travel" || /CONGA|line/i.test(m.label))) || (r.inLine && b >= r.inLine[0] && b < r.inLine[1])) continue;
			addMove(r, b, b + len, V.hit[0], { label: "FREEZE", fade: 0.25, freeze: 0.5 });
		}
		mark(b, b + len, "unison", label || "freeze");
	}
	function rivalry(b, len, label) {
		const rv = choreo?.rivalry; if (!rv) return;
		const a = R[rv.a], o = R[rv.b];
		const r = soloists[soloists.length - 1] === rv.a ? o : a;
		if (!r || !joinedRats(b).includes(r)) return;
		addMove(r, b, b + len, V.solo[0], { label: "RIVALRY: " + r.id + " answers, bigger", noFit: true });
		for (const w of joinedRats(b)) if (w !== r) setLook(w, b, b + len, { rat: r.id });
		const other = r === a ? o : a;
		if (other && joinedRats(b).includes(other)) addMove(other, b, b + len, V.sleepy || other.rep.calm, { label: "RIVALRY: " + other.id + " is not impressed" });
		mark(b, b + len, "feature", label || `rivalry: ${r.id} vs ${other?.id}`, [r.id, other?.id].filter(Boolean));
	}
	function napperRelapse(b, len, label) {
		for (const r of list.filter((r) => r.pers.sleepy && joinedRats(b).includes(r))) {
			addMove(r, b, b + len - 2, V.sleepy || r.rep.calm, { label: "dozes off mid-groove", anchor: b + 1 });
			const nb = list.filter((o) => o !== r && o.floor && Math.abs(o.surf.top - r.surf.top) < 0.1).sort((x, y) => dist2(x.spot, r.spot) - dist2(y.spot, r.spot))[0];
			if (nb) { addMove(nb, b + len - 3, b + len - 1, V.hit[0], { label: "nudges the napper" }); setLook(nb, b, b + len, { rat: r.id }); }
			addMove(r, b + len - 2, b + len, V.hit[0], { label: "jolts awake!" });
			mark(b, b + len, "wake", label || `${r.id} dozes off again — nudged awake`, [r.id]);
		}
	}
	function ritardando(b0, b1) {
		for (const r of joinedRats(b0)) addMove(r, b0, b1, r.rep.calm, { label: "winding down" });
		mark(b0, b1, "build", "ritardando: half-time grooves");
	}
	const srcOf = (f) => (Array.isArray(f) ? f : f === "record" ? record : f === "sink" ? [-1.2, 1, -0.3] : f === "range" ? [1.3, 1, -0.3] : f === "center" ? [CX, 1, -0.3] : record);

	// ---------------------------------------------------------------- section runner (choreo.sections)
	let lastFormation = null;
	const accentsIn = (s, kind) => (beatMap.accents || []).filter((a) => a.beat >= s.b0 && a.beat < s.b1 && (!kind || a.kind === kind)).map((a) => a.beat);
	function T(expr, s, si) {
		if (typeof expr === "number") return s.b0 + expr;
		const m = String(expr).match(/^([a-z]+(?::[a-z]+)?(?::\d+)?|-?\d+(?:\.\d+)?)([+-]\d+(?:\.\d+)?)?$/);
		if (!m) return s.b0;
		const base = m[1], off = m[2] ? Number(m[2]) : 0;
		let b;
		if (/^-?\d/.test(base)) b = s.b0 + Number(base);
		else if (base === "end") b = s.b1;
		else if (base === "next") b = sections[si + 1]?.b0 ?? s.b1;
		else if (base === "prev") b = sections[si - 1]?.b0 ?? s.b0;
		else if (base.startsWith("phrase")) b = s.b0 + 16 * Number(base.split(":")[1] || 0);
		else if (base.startsWith("accent")) { const [, kind, i] = base.split(":"); const L = accentsIn(s, kind); b = L[Number(i || 0)] ?? L[L.length - 1] ?? s.b0; }
		else b = s.b0;
		return b + off;
	}
	for (let si = 0; si < sections.length; si++) {
		const s = sections[si];
		lookoutGlances(s.b0, s.b1);
		const cfg = choreo?.sections?.[s.label] || choreo?.sections?.[s.name] || null;
		const events = cfg?.events || accentsIn(s, "drop").map((b) => ({ at: b - s.b0, device: "hit", label: "drop" }));
		for (const e of events) {
			const b = T(e.at, s, si), len = e.len || 8;
			try {
				switch (e.device) {
					case "hit": unisonHit(b, e.label || "hit"); break;
					case "unison": unison(b, len, V.slot(e.slot || "unison_block"), e.label || "unison"); break;
					case "ripple": ripple(b, srcOf(e.from), e.label || "ripple"); break;
					case "domino": domino(b, srcOf(e.from), e.label || "domino"); break;
					case "partners": partnerPhrase(b, b + len, e.repair ? rePair() : pairs); break;
					case "feature": { const f = choreo?.features?.[e.feature]; if (f) feature(f.who, b, len, V.slot(f.slot).name, f.label); break; }
					case "call_response": callResponse(b, b + len); break;
					case "canon": canon(b, len, e.label || "canon", V.slot(e.slot || "unison_block")); break;
					case "freeze": freeze(b, e.len || 1, e.label); break;
					case "rivalry": rivalry(b, len, e.label); break;
					case "napper_relapse": napperRelapse(b, len, e.label); break;
					case "roll_call": rollCall(b, e.label || "signature roll call"); break;
					case "ritardando": ritardando(b, T(e.until || "end-12", s, si)); break;
					case "finale": finale(s); break;
					case "formation": {
						const st = e.stage ? R[e.stage] : null;
						// hold_to_finale: the line stays up through the outro and becomes the final formation
						// (on a crowded counter the walk home and back out again is where rats would brush)
						const persist = !!e.hold_to_finale, lv = persist ? nBeats + 6 : T(e.leave || "+52", s, si);
						const items = formation(floorAll(T(e.gather_from || "end-36", s, si)), b, lv, { label: e.label || "formation", stage: st, gatherFrom: T(e.gather_from || "end-36", s, si), leaveUntil: lv + 20, noDisperse: persist });
						lastFormation = { items, stage: st && items.some((p) => p.r === st) ? st : null, persist };
						break;
					}
					case "solo": {
						const r = e.who === "stage" ? lastFormation?.stage || pickSoloist(["chef"]) : R[e.who] || pickSoloist([]);
						const c = r.pers.tags.includes("polite") ? V.soloPolite : V.solo[0];
						solo(r, b, len, c, e.label || "solo");
						break;
					}
					case "solo_downstage": { const r = R[e.who] || pickSoloist([]); soloDownstage(r, b, len, r.pers.tags.includes("polite") ? V.soloPolite : V.solo[0], e.label || "downstage solo"); break; }
					case "conga": if (!congaInfo && !congaLoop(s, sections[si - 1])) conga(s); break;
					default: if (opts_.debug) console.log("unknown device", e.device);
				}
			} catch (err) { if (opts_.debug) console.log("device failed", e.device, err.message); }
		}
	}

	// ---------------------------------------------------------------- the conga line
	function congaLoop(s, prevSec) {
		if (!counter) return false;
		const stepC = V.conga[0];
		const vC = Math.max(Math.hypot(...(stepC.travel || [0, 0])) / stepC.beats, choreo?.spacing?.conga_speed ?? 0.05);
		const lapMax = choreo?.spacing?.conga_lap_beats ?? 64;
		const rt = findLoopAround(counter, stepC.space) || findRacetrack(counter, stepC.space, (lapMax * vC - Math.PI * 0.09) / 2);
		if (!rt) return false;
		const step = V.conga[0];
		const loop = polyline(rt.pts);
		const Lp = loop.length;
		// nose-to-tail on all fours: body length + a gap (clip meta line_spacing or choreo spacing)
		const gap = Math.max(step.space * 2 + 0.02, step.line_spacing ?? 0, choreo?.spacing?.conga_gap ?? 0.08);
		const cap = Math.floor((Lp * 0.85) / gap);
		const sHead = rt.frontLen;
		const qHead = along(loop, sHead);
		let members = floorAll(s.b0 - 24).filter((r) => reachable(r, [qHead[0], qHead[1]]) && isFree(r, s.b0 - 40, s.b0 + lapMax + 48));
		// rats whose home is on (or next to) the loop must ride, everyone else fills by distance
		const loopS = []; for (let u = 0; u < Lp; u += 0.02) loopS.push(along(loop, u));
		for (const r of members) r.loopNear = Math.min(...loopS.map((q) => dist2(q, r.spot)));
		members.sort((a, b) => a.loopNear - b.loopNear);
		members = members.slice(0, cap);
		members.sort((a, b) => b.spot[0] - a.spot[0] || b.spot[1] - a.spot[1]);
		const start = s.b0; // the line takes off on the peak's first downbeat
		const lapBeats = Math.max(16, Math.round(Lp / vC / 4) * 4);
		const ramp = 2;
		const stop = start + lapBeats; // one lap: the formation ends where it started
		const vEff = Lp / (lapBeats - ramp);
		const kickBeats = 8;
		const laneSp = Math.min(counter.z[1] - rt.z1, gap / 2) - 0.003;
		// the two lanes pass body to body: moves done in the line must fit the cross-lane gap
		const crossSp = choreo?.spacing?.conga_cross_space ?? 0.037;
		const rearedOnly = (k) => { const R = V.slots(k).filter((c) => c.posture === "reared").sort((a, b) => a.space - b.space); return R.filter((c) => c.space <= crossSp).concat(R.filter((c) => c.space > crossSp)).filter((c, i, A) => c.space <= crossSp || i === A.length - 1 && !A.some((x) => x.space <= crossSp)); };
		const kickC = rearedOnly("kick")[0] || V.compact("kick", laneSp), spinC = rearedOnly("unison_block")[0] || V.compact("unison_spin", laneSp), lineC = rearedOnly("line_wait")[0] || V.slots("make_way").find((c) => c.posture === "reared") || V.compact("line_wait", laneSp);
		const gather0 = s.b0 - 40;
		const sAt = (k) => (((sHead - k * gap) % Lp) + Lp) % Lp;
		// a filled lane is a wall (slot gap < body length + a walker's width): the front lane fills
		// first and empties last (ordered fill), every rat steps in from the upstage side
		const laneOf = (q) => (rt.z1 === undefined || rt.z2 === undefined ? 0 : Math.abs(q[1] - rt.z1) <= Math.abs(q[1] - rt.z2) ? 0 : 1);
		const items = members.map((r, k) => { const q = along(loop, sAt(k)); return { r, k, s0: sAt(k), q, at: [q[0], q[1]], out: outPos(r), outSpace: outSp(r), ord: laneOf(q) * 10 + Math.abs(q[0] - (rt.xa + rt.xb) / 2) * 0 }; });
		const st = staticsFor(members);
		// front lane: sidestep upstage into the (empty) back lane before turning, so the turn never swings
		// a rump or nose past the lip; back lane: straight in / out from behind when that is clear
		const approach = (p) => {
			if (laneOf(p.q) === 0 && rt.z2 !== undefined) return [p.q[0], rt.z2];
			const a = [p.q[0], p.q[1] - 0.045];
			if (space.clearance(counter, a[0], a[1]) >= 0.046) return a;
			// no room straight upstage (a prop right behind the lane): walk on along the lane first, to
			// where there is, so nobody turns on the spot a body's width from the front lane
			const dir = Math.sign(Math.sin(p.q[2])) || 1;
			for (let dx = 0.04; dx <= 0.6; dx += 0.02) {
				const u = [p.q[0] + dir * dx, p.q[1]], up = [u[0], p.q[1] - 0.045];
				if (space.clearance(counter, up[0], up[1]) >= 0.046 && space.lineFree(counter, 0.04, [p.q[0], p.q[1]], u)) return [u, up];
			}
			return null;
		};
		const SIDE = 1.5;
		// back lane with a lead-out: along the lane (facing along it) → step upstage (still facing along
		// it) → turn and walk on; inward it is mirrored (turn on the upstage point first)
		const pushLead = (r, b0, b1, pl, inward) => {
			const pts = inward ? pl.pts.slice().reverse() : pl.pts; // slot → along → up → rest
			const yawL = Math.atan2(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]);
			const La = dist2(pts[0], pts[1]), rest = polyline(pts.slice(2)), tA = Math.max(1, Math.ceil((La / Math.max(1e-6, pl.length)) * (b1 - b0) * 2) / 2);
			const segs = [
				{ pl: polyline([pts[0], pts[1]]), d: tA, face: { mode: "yaw", yaw: yawL }, side: true },
				{ pl: polyline([pts[1], pts[2]]), d: SIDE, face: { mode: "yaw", yaw: yawL }, side: true },
				{ pl: rest, d: Math.max(2, b1 - b0 - tA - SIDE), face: { mode: "heading" } },
			];
			if (!inward) { let b = b0; for (const g of segs) { r.rootSegs.push({ type: "walk", b0: b, b1: b + g.d, pl: g.pl, face: g.face, side: g.side }); b += g.d; } return; }
			// inward: rest (reversed) → turn on the upstage point → step down → along the lane to the slot
			let b = b1 - tA - SIDE - 0.75 - segs[2].d;
			r.rootSegs.push({ type: "walk", b0: b, b1: b + segs[2].d, pl: polyline(rest.pts.slice().reverse()), face: { mode: "heading" } }); b += segs[2].d;
			r.rootSegs.push({ type: "hold", b0: b, b1: b + 0.75, x: pts[2][0], z: pts[2][1], face: { mode: "yaw", yaw: yawL + Math.PI } }); b += 0.75;
			r.rootSegs.push({ type: "walk", b0: b, b1: b + SIDE, pl: polyline([pts[2], pts[1]]), face: { mode: "yaw", yaw: yawL + Math.PI }, side: true }); b += SIDE;
			r.rootSegs.push({ type: "walk", b0: b, b1: b + tA, pl: polyline([pts[1], pts[0]]), face: { mode: "yaw", yaw: yawL + Math.PI }, side: true });
		};
		const pushWalk = (r, b0, b1, pl, inward) => {
			const pts = pl.pts, sideAt = inward ? pts.length - 2 : 1;
			if (pts.length < 3 || b1 - b0 < SIDE + 1.5 || Math.abs(pts[sideAt][0] - pts[inward ? pts.length - 1 : 0][0]) > 1e-6) { r.rootSegs.push({ type: "walk", b0, b1, pl, face: { mode: "heading" } }); return; }
			const yawL = Math.PI / 2 * (laneOf(pts[inward ? pts.length - 1 : 0]) === 0 ? 1 : -1);
			// inward: walk to the upstage point (starting a beat early), turn on the spot to face along the
			// lane, then sidestep in (a turn during the sidestep would swing the nose past the lip)
			if (inward) { const a0 = pts[pts.length - 2]; r.rootSegs.push({ type: "walk", b0: b0 - 1, b1: b1 - 1.75, pl: polyline(pts.slice(0, -1)), face: { mode: "heading" } }); r.rootSegs.push({ type: "hold", b0: b1 - 1.75, b1: b1 - 1, x: a0[0], z: a0[1], face: { mode: "yaw", yaw: yawL } }); r.rootSegs.push({ type: "walk", b0: b1 - 1, b1, pl: polyline(pts.slice(-2)), face: { mode: "yaw", yaw: yawL }, side: true }); }
			else { r.rootSegs.push({ type: "walk", b0, b1: b0 + SIDE, pl: polyline(pts.slice(0, 2)), face: { mode: "yaw", yaw: yawL }, side: true }); r.rootSegs.push({ type: "walk", b0: b0 + SIDE, b1, pl: polyline(pts.slice(1)), face: { mode: "heading" } }); }
		};
		plan2(items, { mode: "in", fixed: start - 1, until: gather0 + 2, standIn: 0.036, statics: st, approach });
		const others = list.filter((r) => !members.includes(r));
		const front = items.filter((p) => laneOf(p.q) === 0);
		for (const p of items) {
			const { r, k } = p;
			hopDown(r, p.g0);
			if (laneOf(p.q) === 0) pushWalk(r, p.g0, p.g1, p.inPath, true); else if (p.nLead === 2 && p.inPath.pts.length >= 4) pushLead(r, p.g0, p.g1, p.inPath, true); else r.rootSegs.push({ type: "walk", b0: p.g0, b1: p.g1, pl: p.inPath, face: { mode: "heading" } });
			addMove(r, p.g0, p.g1, V.walk[0], { label: "line up for the conga" });
			hold(r, p.g1, start, { mode: "yaw", yaw: p.q[2] }, p.at);
			addMove(r, p.g1, start, V.line[0], { label: "in line, ready" });
			r.rootSegs.push({ type: "loop", b0: start, b1: laneOf(p.q) === 0 ? stop + kickBeats : stop, s0: p.s0, start, stop, ramp, v: vEff, loop });
			addMove(r, start, stop, step, { label: "CONGA", anchor: start });
			// the quadruped "kick line": a rear-up ripple running down the line from the head
			setLook(r, p.g0, stop, k > 0 ? { rat: items[k - 1].r.id } : [p.q[0] + 0.6, 1.0, p.q[1]]);
			r.events.push({ b: start, type: "conga" });
			if (laneOf(p.q) !== 0) { r.inLine = [p.g0, stop + 2]; continue; }
			const kf = front.indexOf(p);
			const kb = stop + Math.round(kf * 0.5 * 2) / 2;
			r.inLine = [p.g0, stop + kickBeats + 12];
			addMove(r, stop, kb, lineC, { label: "line holds" });
			addMove(r, kb, kb + kickC.beats, kickC, { label: "REAR-UP ripple down the line" });
			if (kb + kickC.beats < stop + kickBeats) addMove(r, kb + V.kick[0].beats, stop + kickBeats, lineC, { label: "line holds" });
			setLook(r, stop, stop + kickBeats, camera);
		}
		// the lanes pass body to body, so the back lane peels home the moment the line stops and the
		// front lane (nearest the camera) dances the ripple, the spin canon and the hit on its own
		const backL = items.filter((p) => laneOf(p.q) !== 0).map((p) => ({ r: p.r, q: p.q, at: p.at, out: outPos(p.r), outSpace: outSp(p.r) }));
		if (backL.length) {
			const frontCaps = front.flatMap((p) => { const [a, b] = capSeg(p.at, p.q[2]), R = 0.028 + 0.042 + 0.004; return [[p.at[0], p.at[1], R], [a[0], a[1], R], [b[0], b[1], R]]; });
			plan2(backL, { mode: "out", fixed: stop, until: stop + (choreo?.spacing?.conga_back_peel_beats ?? 6), standIn: 0.036, statics: [...staticsFor(members), ...frontCaps], approach });
			for (const p of backL) {
				hold(p.r, stop, p.h0, { mode: "yaw", yaw: p.q[2] }, p.at);
				if (p.h0 > stop) addMove(p.r, stop, p.h0, lineC, { label: "line holds" });
				if (p.nLead === 2 && p.path.pts.length >= 4) pushLead(p.r, p.h0, p.h1, p.path, false); else pushWalk(p.r, p.h0, p.h1, p.path, false); // sidestep upstage before turning (the front lane is a body away)
				addMove(p.r, p.h0, p.h1, V.walk[0], { label: "back home" });
				p.r.home = hopUp(p.r, p.h1);
				setLook(p.r, stop, p.h1, camera);
			}
		}
		for (const r of others) {
			if (!joinedRats(start).includes(r)) continue;
			const w = V.watch.length > 1 && !r.pers.tags.includes("polite") ? V.watch[1] : V.watch[0];
			addMove(r, start, stop + kickBeats, w, { label: "sideline chorus: claps on 2 & 4" });
			if (!r.floor) for (let b = start + 8; b + 8 <= stop; b += 16) addMove(r, b, b + 8, r.rep.sig || V.call[0], { label: "BALCONY call-back " + (r.rep.sig?.name.replace(/^dance_sig_/, "") || "") });
			setLook(r, start, stop + kickBeats, { conga: true });
			if (r.floor) hold(r, start - 2, stop + kickBeats, { mode: "point", p: [(rt.xa + rt.xb) / 2, (rt.z1 + rt.z2) / 2] });
		}
		congaInfo = { mode: "loop", route: loop, path: rt.pts, v: vEff, gap, start, stop, ramp, Lp, sHead, gather0: Math.min(...items.map((p) => p.g0)), slots: items.map((p) => ({ id: p.r.id, k: p.k, s0: p.s0, J: start })) };
		mark(congaInfo.gather0, start, "gather", `${items.length} rats line up along the counter front`, members.map((r) => r.id));
		if (others.some((r) => !r.floor)) mark(start + 8, stop, "call", "balcony rats (shelf, sill, ledge) answer the line every other phrase");
		mark(start, stop, "conga", `CONGA LINE: ${items.length} rats, one lap of the counter front; ${others.length} on the sidelines clap 2 & 4`, members.map((r) => r.id));
		mark(stop, stop + kickBeats, "domino", "conga stops: a rear-up ripple runs down the line");
		// finale in the line itself: kick line → line spin → hit, then everyone peels off home
		const spin = spinC;
		const fin = stop + kickBeats;
		for (const p of front) {
			const c0 = fin + 2 * Math.floor((front.indexOf(p) * 3) / Math.max(1, front.length)); // three waves: spin in canon
			addMove(p.r, fin, c0, lineC, { label: "line holds" });
			addMove(p.r, c0, c0 + spin.beats, spin, { label: "FINALE spin (canon)" });
			addMove(p.r, c0 + spin.beats, fin + 8, lineC, { label: "line holds" });
			addMove(p.r, fin + 8, fin + 12, kickC, { label: "FINALE rear-up hit" });
			setLook(p.r, fin, fin + 12, camera);
			hold(p.r, stop + kickBeats, fin + 12, { mode: "yaw", yaw: p.q[2] }, p.at);
		}
		mark(fin, fin + 12, "canon", "finale: spin in canon down the line, then everyone rears up");
		const back = front.map((p) => ({ r: p.r, q: p.q, at: p.at, out: outPos(p.r), outSpace: outSp(p.r) }));
		plan2(back, { mode: "out", fixed: fin + 12, until: Math.min(s.b1 + 4, fin + 12 + (choreo?.spacing?.conga_peel_beats ?? 12)), standIn: 0.036, statics: staticsFor(front.map((p) => p.r)), approach });
		for (const p of back) {
			hold(p.r, fin + 12, p.h0, { mode: "yaw", yaw: p.q[2] }, p.at);
			if (p.h0 > fin + 12) addMove(p.r, fin + 12, p.h0, V.line[0], { label: "waiting to go home" });
			if (laneOf(p.q) === 0) pushWalk(p.r, p.h0, p.h1, p.path, false); else p.r.rootSegs.push({ type: "walk", b0: p.h0, b1: p.h1, pl: p.path, face: { mode: "heading" } });
			addMove(p.r, p.h0, p.h1, V.walk[0], { label: "back home" });
			p.r.home = hopUp(p.r, p.h1);
		}
		mark(fin + 12, Math.max(...back.map((p) => p.h1)), "formation", "the line peels off home", members.map((r) => r.id));
		const homeMid = back.map((p) => p.r.home ?? p.h1).sort((a, b) => a - b)[Math.floor(back.length * 0.6)] ?? fin + 24;
		const rc = s.b0 + Math.ceil((homeMid + 1 - s.b0) / 4) * 4;
		void rc;
		unisonHit(s.b0 + Math.floor((s.b1 - 4 - s.b0) / 4) * 4, "peak out");
		return true;
	}

	// ---------------------------------------------------------------- the conga line
	// Racetrack version: find a two-lane corridor along the counter front, gather the line on the
	// front lane during the build, run one lap on the peak's downbeat, stop as a kick line, go home.
	// Conga around a prop: a rounded rectangle hugging one prop footprint inside the stage window
	// (the board is the classic), so the whole line stays on screen. Returns the racetrack shape.
	function findLoopAround(counter, cs = 0.04) {
		const win = choreo?.spacing?.stage_window || [-0.6, 1.1];
		const off = Math.max(cs, HL * 0.6) + 0.014, rad = off;
		const cands = space.obstacles.filter((o) => o.kind === "box" && !o.perchOnly && (!o.y || (o.y[0] <= counter.top + 0.03 && o.y[1] >= counter.top + 0.006)) && o.x[0] - off >= win[0] && o.x[1] + off <= win[1] && o.z[0] - off > counter.z[0] && o.z[1] + off < counter.z[1]);
		const out = [];
		for (const o of cands) {
			const x0 = o.x[0] - off, x1 = o.x[1] + off, z0 = o.z[0] - off, z1 = o.z[1] + off;
			const per = 2 * (x1 - x0 + z1 - z0);
			if (per < 1.0 || per > 3.4) continue;
			// counter-clockwise seen from above, starting at the front-left corner, running +x along the front
			const pts = [], N = 6, arc = (cx, cz, a0) => { for (let k = 1; k < N; k++) { const t = a0 + (k / N) * (Math.PI / 2); pts.push([cx + Math.cos(t) * rad, cz + Math.sin(t) * rad]); } };
			pts.push([x0 + rad, z1]); pts.push([x1 - rad, z1]); arc(x1 - rad, z1 - rad, Math.PI / 2 * -1 + Math.PI); // placeholder, replaced below
			pts.length = 0;
			pts.push([x0 + rad, z1], [x1 - rad, z1]);
			for (let k = 1; k < N; k++) { const t = Math.PI / 2 - (k / N) * (Math.PI / 2); pts.push([x1 - rad + Math.cos(t) * rad, z1 - rad + Math.sin(t) * rad]); }
			pts.push([x1, z1 - rad], [x1, z0 + rad]);
			for (let k = 1; k < N; k++) { const t = 0 - (k / N) * (Math.PI / 2); pts.push([x1 - rad + Math.cos(t) * rad, z0 + rad + Math.sin(t) * rad]); }
			pts.push([x1 - rad, z0], [x0 + rad, z0]);
			for (let k = 1; k < N; k++) { const t = -Math.PI / 2 - (k / N) * (Math.PI / 2); pts.push([x0 + rad + Math.cos(t) * rad, z0 + rad + Math.sin(t) * rad]); }
			pts.push([x0, z0 + rad], [x0, z1 - rad]);
			for (let k = 1; k < N; k++) { const t = Math.PI - (k / N) * (Math.PI / 2); pts.push([x0 + rad + Math.cos(t) * rad, z1 - rad + Math.sin(t) * rad]); }
			pts.push([x0 + rad, z1]);
			// clear of everything except the prop it circles (which it keeps `off` from by construction)
			const okPt = (p) => space.edgeDist(counter, p[0], p[1]) >= Math.max(cs, HL) + 0.004 * 0 && space.obstacles.every((q) => q === o || q.perchOnly || (q.y && !(q.y[0] <= counter.top + 0.03 && q.y[1] >= counter.top + 0.006)) || (q.kind === "circle" ? Math.hypot(p[0] - q.c[0], p[1] - q.c[1]) - q.r : Math.max(q.x[0] - p[0], 0, p[0] - q.x[1]) === 0 && Math.max(q.z[0] - p[1], 0, p[1] - q.z[1]) === 0 ? -1 : Math.hypot(Math.max(q.x[0] - p[0], 0, p[0] - q.x[1]), Math.max(q.z[0] - p[1], 0, p[1] - q.z[1]))) >= cs);
			const dense = polyline(pts);
			let ok = true;
			for (let u = 0; u < dense.length && ok; u += 0.01) { const q = along(dense, u); ok = okPt([q[0], q[1]]); }
			if (!ok) continue;
			const cx = (o.x[0] + o.x[1]) / 2;
			out.push({ pts, xa: x0 + rad, xb: x1 - rad, z1, z2: z0, frontLen: x1 - x0 - 2 * rad, around: o.id, score: Math.abs(cx - camera[0]) - per * 0.05 });
		}
		out.sort((a, b) => a.score - b.score);
		return out[0] || null;
	}
	function findRacetrack(counter, cs = 0.04, maxFront = 9) {
		// lanes: on all fours the line runs along x, so the lip only needs the side reach; the two lanes
		// pass body to body (capsules). The kick / finale use reared moves (short nose) so nothing hangs off.
		const HWl = choreo?.footprint?.half_width ?? 0.03;
		const laneGap = 2 * HWl + (choreo?.spacing?.conga_lane_clear ?? 0.01), rU = laneGap / 2, noseL = choreo?.footprint?.nose ?? 0.084;
		// on a U-turn the nose leads along the tangent: it reaches sqrt(r² + nose²) from the turn centre
		const z1 = counter.z[1] - Math.max(cs + 0.006, Math.sqrt(rU * rU + noseL * noseL) - rU + 0.003), z2 = z1 - laneGap, zm = (z1 + z2) / 2, rad = (z1 - z2) / 2;
		const ok = (x) => space.clearance(counter, x, z1) >= cs + 0.004 && space.clearance(counter, x, z2) >= cs && space.clearance(counter, x, zm) >= cs;
		const runs = [];
		let a = null;
		for (let x = counter.x[0]; x <= counter.x[1] + 1e-9; x += 0.01) {
			if (ok(x)) { if (a === null) a = x; }
			else if (a !== null) { runs.push([a, x - 0.01]); a = null; }
		}
		if (a !== null) runs.push([a, counter.x[1]]);
		// keep the loop inside the stage window (what the default / diorama camera sees)
		const win = choreo?.spacing?.stage_window;
		if (win) for (const r of runs) { r[0] = Math.max(r[0], win[0]); r[1] = Math.min(r[1], win[1]); }
		// prefer a run that holds the whole lap, then the one nearest the camera's x (the conga must read on screen)
		const needLen = Math.min(maxFront, 3) + 2 * rad;
		const camDist = (r) => Math.max(0, r[0] - camera[0], camera[0] - r[1]);
		runs.sort((p, q) => Math.min(needLen, q[1] - q[0]) - Math.min(needLen, p[1] - p[0]) || camDist(p) - camDist(q));
		if (opts_.debug) console.log("racetrack runs", cs, maxFront, z1, z2, runs.slice(0, 4));
		for (const [ra0, rb0] of runs) {
			// U-turn semicircles bulge out by `rad` beyond the lane ends; keep the lap to the asked length,
			// centred on the camera where the run allows
			let ra = ra0, rb = rb0;
			if (rb - ra > maxFront + 2 * rad) { const c = Math.max(ra + maxFront / 2 + rad, Math.min(rb - maxFront / 2 - rad, camera[0])); ra = c - maxFront / 2 - rad; rb = c + maxFront / 2 + rad; }
			// on the U-turn ends the nose leads past the run by (nose − clearance): pull the ends in
			const endIn = Math.max(0, (choreo?.footprint?.nose ?? 0.084) - cs) + 0.004;
			const xa = ra + rad + endIn, xb = rb - rad - endIn;
			if (xb - xa < (choreo?.spacing?.conga_min_front ?? 0.3)) continue; // a short conga beats none (SPEC §23a: never 0 rats)
			const pts = [];
			const N = 24;
			pts.push([xa, z1]);
			pts.push([xb, z1]);
			for (let k = 1; k < N; k++) { const t = Math.PI / 2 - (k / N) * Math.PI; pts.push([xb + Math.cos(t) * rad, zm + Math.sin(t) * rad]); }
			pts.push([xb, z2]);
			pts.push([xa, z2]);
			for (let k = 1; k < N; k++) { const t = -Math.PI / 2 - (k / N) * Math.PI; pts.push([xa + Math.cos(t) * rad, zm + Math.sin(t) * rad]); }
			pts.push([xa, z1]);
			if (pts.every((p) => space.clearance(counter, p[0], p[1]) >= cs - 0.002)) return { pts, xa, xb, z1, z2, frontLen: xb - xa };
		}
		return null;
	}
	function conga(s) {
		const step = V.conga[0];
		const v = clipTravelPerBeat(step) || 0.0375;
		const counter = space.surfaces.find((x) => x.kind === "floor");
		const members = list.filter((r) => r.floor && r.surf === counter && !soloists.slice(0, 0).includes(r.id));
		if (members.length < 3 || !counter) return;
		const rLane = 0.043;
		// route: along the front edge from the leftmost to the rightmost member, A* around props
		const xs = members.map((r) => r.spot[0]);
		const zFront = counter.z[1] - rLane - 0.006;
		const pB = space.settle(counter, Math.max(...xs) + 0.03, zFront, rLane + 0.012);
		let path = null;
		// walk the start rightwards until the front run connects (props can wall off the far left)
		for (let x0 = Math.min(...xs) - 0.02; !path && x0 < pB[0] - 0.4; x0 += 0.04) {
			const pA = space.settle(counter, x0, zFront, rLane + 0.012);
			path = space.findPath(counter, pA, pB, rLane + 0.012);
		}
		if (!path) return;
		path = rounded(path, 0.03, 4);
		const route = polyline(path);
		// project members, order by s descending (the line sweeps toward +s and picks rats up)
		const proj = (p) => { let best = 0, bd = 1e9; for (let s = 0; s <= route.length; s += 0.005) { const q = along(route, s); const d = dist2(q, p); if (d < bd) { bd = d; best = s; } } return [best, bd]; };
		for (const r of members) [r.cs, r.cd] = proj(r.spot);
		members.sort((a, b) => b.cs - a.cs);
		const gap = Math.max(0.085, step.space * 2 + 0.012);
		const start = s.b0 + 8; // two bars after the peak hit
		const kickBeats = 8, homeMax = 8;
		const lastStop = s.b1 - kickBeats - homeMax - 16; // leave room for the finale
		const slots = [];
		for (const r of members) {
			const k = slots.length;
			if (r.cs + k * gap > route.length - 0.002) continue; // no room: stays and cheers
			// join path: A* from the spot to its route point, around props and rats still at home
			const q = along(route, r.cs);
			const J = start + (r.cs + k * gap) / v;
			const avoid = list.filter((o) => o !== r && !slots.includes(o)).map((o) => [o.spot[0], o.spot[1], 0.1]);
			const jp = r.cd < 0.004 ? [r.spot.slice(), r.spot.slice()] : space.findPath(counter, r.spot, [q[0], q[1]], 0.046, avoid);
			if (!jp) continue;
			r.joinPath = polyline(jp);
			slots.push(r);
		}
		// s_head(β) = v (β - start); slot k at s_head - k gap; member k joins when its slot reaches cs
		let headEnd = Math.min(route.length, v * (lastStop - start));
		// make sure every slot has joined before the stop
		while (slots.length && slots.some((r, k) => r.cs + k * gap > headEnd)) slots.pop();
		const stop = start + headEnd / v;
		const out = slots.map((r, k) => ({ r, k, J: start + (r.cs + k * gap) / v }));
		congaInfo = { route, path, v, gap, start, stop, headEnd, slots: out.map((o) => ({ id: o.r.id, k: o.k, J: o.J, cs: o.r.cs })) };
		const others = list.filter((r) => !slots.includes(r));
		const kickClip = V.hit[0];
		for (const { r, k, J } of out) {
			const w = Math.max(2, Math.ceil(r.joinPath.length / clipTravelPerBeat(V.walk[0])));
			const sEnd = headEnd - k * gap;
			r.rootSegs.push({ type: "conga", b0: J - w, b1: stop + kickBeats, k, J, w, cs: r.cs, sEnd, from: r.spot.slice(), join: r.joinPath, route, v });
			addMove(r, J - w, J, V.walk[0], { label: "hop on the conga" });
			addMove(r, J, stop, step, { label: "CONGA", anchor: start });
			addMove(r, stop, stop + kickBeats, kickClip, { label: "KICK LINE" });
			r.events.push({ b: J, type: "conga_join" });
			setLook(r, J - w, stop, { rat: k > 0 ? slots[k - 1].id : null, conga: true });
			setLook(r, stop, stop + kickBeats, camera);
			// home
			const endP = along(route, sEnd);
			const home = space.findPath(counter, [endP[0], endP[1]], r.spot, 0.045) || [[endP[0], endP[1]], r.spot];
			const pl = polyline(home);
			const hw = Math.min(homeMax, Math.max(2, Math.ceil(pl.length / (clipTravelPerBeat(V.walk[0]) * 1.4))));
			const h0 = stop + kickBeats + Math.min(4, Math.floor(k / 5)); // stagger: the front of the line peels first
			r.rootSegs.push({ type: "hold", b0: stop + kickBeats, b1: h0, x: endP[0], z: endP[1], face: { mode: "yaw", yaw: 0 } });
			r.rootSegs.push({ type: "walk", b0: h0, b1: h0 + hw, pl, face: { mode: "heading" } });
			addMove(r, h0, h0 + hw, V.walk[0], { label: "back home" });
			r.congaHome = h0 + hw;
		}
		for (const r of others) {
			const w = V.watch.length > 1 && !r.pers.tags.includes("polite") ? V.watch[1] : V.watch[0];
			addMove(r, start, stop, w, { label: "cheer the conga" });
			setLook(r, start, stop, { conga: true });
			addMove(r, stop, stop + kickBeats, kickClip, { label: "KICK LINE" });
		}
		mark(start, stop, "conga", `CONGA LINE across the counter front (${slots.length} rats)`, slots.map((r) => r.id));
		mark(stop, stop + kickBeats, "unison", "conga stops: kick line to camera");
		const back = Math.max(...out.map((o) => o.r.congaHome));
		// finale of the peak: unison spin on the hottest downbeat after everyone is home
		const fb = Math.ceil((back - prep.dbPhase) / 4) * 4 + prep.dbPhase + 4;
		if (fb + 8 <= s.b1) {
			const sp = V.unison.find((c) => c.turn) || V.unison[0];
			for (const r of joinedRats()) addMove(r, fb, fb + 8, sp, { label: "UNISON " + sp.name.replace(/^dance_unison_/, "") });
			mark(fb, fb + 8, "unison", "everyone home: unison spin");
		}
	}

	// ---------------------------------------------------------------- bake roots
	const nS = (nBeats + 2 * PAD) * RES + 1;
	// walk progress with optional yield knots: [[b, u], ...] (u = path fraction before easing)
	const walkU = (seg, b) => {
		const K = seg.warp;
		if (!K) return smooth((b - seg.b0) / (seg.b1 - seg.b0));
		let i = 1; while (i < K.length - 1 && K[i][0] < b) i++;
		const [ba, ua] = K[i - 1], [bb, ub] = K[i];
		const f = bb > ba ? Math.max(0, Math.min(1, (b - ba) / (bb - ba))) : 1;
		return smooth(ua + (ub - ua) * f);
	};
	const VMAX = choreo?.spacing?.max_root_speed ?? 0.5; // m/s
	const spbAt = (b) => { const k = Math.max(0, Math.min(prep.beats.length - 2, Math.floor(b))); return prep.beats.length > 1 ? prep.beats[k + 1] - prep.beats[k] : 60 / 123; };
	const bake = (r) => {
		r.capHits = [];
		r.rootSegs.sort((a, b) => a.b0 - b.b0);
		// a walk / hop moves the rat on: an older segment still covering past its start would drag the
		// rat back once the walk ends (snap-back teleport), so it ends where the walk begins
		for (const W of r.rootSegs) if (W.type === "walk" || W.type === "hop") for (const S of r.rootSegs) if (S !== W && S.b0 > -PAD + 1e-6 && S.b0 < W.b0 && S.b1 > W.b0) S.b1 = W.b0;
		// a hold at a walk's destination that starts while the walk is still under way waits for it
		for (const W of r.rootSegs) if (W.type === "walk") { const e = W.pl.pts[W.pl.pts.length - 1]; for (const S of r.rootSegs) if (S.type === "hold" && S.b0 > W.b0 && S.b0 < W.b1 && S.b1 > W.b1 && Math.hypot(S.x - e[0], S.z - e[1]) < 0.01) S.b0 = W.b1; }
		r.rootSegs.sort((a, b) => a.b0 - b.b0);
		const tr = new Float32Array(nS * 4);
		let yaw = r.lay.yaw;
		for (let i = 0; i < nS; i++) {
			const b = i / RES - PAD;
			// latest-starting segment that covers b wins
			let seg = null;
			for (const g of r.rootSegs) if (b >= g.b0 && b < g.b1) seg = g;
			let x = i ? tr[(i - 1) * 4] : r.spot[0], z = i ? tr[(i - 1) * 4 + 1] : r.spot[1], ty = yaw, rate = 0.9, hopY = null, exact = false;
			if (seg) {
				if (seg.type === "hold") { x = seg.x; z = seg.z; ty = faceYaw(seg.face, [x, z], yaw); }
				else if (seg.type === "hop") {
					const u = Math.max(0, Math.min(1, (b - seg.b0) / (seg.b1 - seg.b0) / 0.8)), f = smooth(u); // lands at 80%, then settles
					// out first, then down (or up first, then out): never dips below the edge it leaves
					const down = seg.y1 < seg.y0, fx = smooth(down ? Math.min(1, u / 0.55) : Math.max(0, (u - 0.35) / 0.65)), fy = smooth(down ? Math.max(0, (u - 0.45) / 0.55) : Math.min(1, u / 0.55));
					x = seg.from[0] + (seg.to[0] - seg.from[0]) * fx; z = seg.from[1] + (seg.to[1] - seg.from[1]) * fx;
					hopY = u >= 1 ? null : seg.y0 + (seg.y1 - seg.y0) * fy + 0.03 * Math.sin(Math.PI * Math.min(1, u / 0.85));
					ty = yawTo(seg.from, seg.to); rate = 2;
				}
				else if (seg.type === "walk") {
					const f = walkU(seg, b);
					const p = seg.turnOnly ? [seg.pl.pts[seg.pl.pts.length - 1][0], seg.pl.pts[seg.pl.pts.length - 1][1], 0] : along(seg.pl, f * seg.pl.length);
					x = p[0]; z = p[1];
					ty = seg.turnOnly || seg.pl.length < 0.01 || f > 0.96 ? faceYaw(seg.face, [x, z], yaw) : p[2];
					rate = 1.6;
				} else if (seg.type === "loop") {
					const T = seg.stop - seg.start, a = seg.ramp, tau = Math.max(0, Math.min(T, b - seg.start));
					const g = tau < a ? (tau * tau) / (2 * a) : tau > T - a ? T - a - ((T - tau) ** 2) / (2 * a) : tau - a / 2;
					const L = seg.loop.length, u = (((seg.s0 + seg.v * g) % L) + L) % L;
					const q = along(seg.loop, u);
					x = q[0]; z = q[1];
					ty = q[2]; rate = 1.4; // keeps facing along the line after it stops (bodies nose to rump, two lanes side by side)
					exact = true; // tight U-turns: a lagging yaw would swing the nose out past the lip
				} else if (seg.type === "conga") {
					const sH = (bb) => Math.min(seg.sEnd, seg.cs + (bb - seg.J) * seg.v);
					if (b < seg.J) {
						const u = Math.max(0, (b - (seg.J - seg.w)) / seg.w), f = u * u * (2 - u); // ease in, arrive moving
						const q = along(seg.join, f * seg.join.length);
						x = q[0]; z = q[1];
						ty = seg.join.length > 0.01 && f < 0.9 ? q[2] : along(seg.route, seg.cs)[2];
						rate = 1.6;
					} else if (b < seg.J + (seg.sEnd - seg.cs) / seg.v + 1e-6 && seg.sEnd > seg.cs) {
						const q = along(seg.route, sH(b)); x = q[0]; z = q[1]; ty = q[2]; rate = 1.4;
					} else {
						const q = along(seg.route, seg.sEnd); x = q[0]; z = q[1]; ty = 0; rate = 1.2;
					}
				}
			}
			// speed cap (no teleports, no skating): a root never moves faster than max_root_speed; a rat
			// that falls behind its path catches up on the next hold (hops are ballistic and exempt)
			if (i > 0 && hopY === null) {
				const px = tr[(i - 1) * 4], pz = tr[(i - 1) * 4 + 1], d = Math.hypot(x - px, z - pz), mx = VMAX * spbAt(b) / RES;
				if (d > mx) { if (d > mx * 1.5 && opts_.debug) (r.capHits = r.capHits || []).push([+b.toFixed(2), +(d / mx).toFixed(1), seg?.type, seg?.label || ""]); x = px + ((x - px) * mx) / d; z = pz + ((z - pz) * mx) / d; }
			}
			// yaw slew (deterministic, precomputed forward in time)
			const dYaw = wrap(ty - yaw), maxStep = rate * (Math.PI / 2) / RES;
			yaw = exact && Math.abs(dYaw) < 0.6 ? wrap(ty) : wrap(yaw + Math.max(-maxStep, Math.min(maxStep, dYaw * 0.45)));
			tr[i * 4] = x; tr[i * 4 + 1] = z; tr[i * 4 + 2] = yaw; tr[i * 4 + 3] = hopY ?? yOf(r, x, z);
		}
		r.track = tr;
	};
	for (const r of list) bake(r);

	// ---------------------------------------------------------------- runtime yielding
	// Two walkers about to brush: the one that started later pauses (its path progress holds) and
	// catches up afterwards, so start and arrival beats, and every later plan, stay as scheduled.
	{
		const posAt = (r, b) => { const i = Math.max(0, Math.min(nS - 1, Math.round((b + PAD) * RES))); return [r.track[i * 4], r.track[i * 4 + 1], r.track[i * 4 + 3], r.track[i * 4 + 2]]; };
		const walkAt = (r, b) => { let g = null; for (const x of r.rootSegs) if (b >= x.b0 && b < x.b1) g = x; return g && g.type === "walk" && !g.turnOnly && g.pl.length > 0.02 ? g : null; };
		void 0;
		for (let pass = 0; pass < 4; pass++) {
			let changed = 0;
			for (let b = -4; b < nBeats + PAD - 2; b += 0.25) {
				for (let i = 0; i < list.length; i++) for (let j = i + 1; j < list.length; j++) {
					const A = list[i], B = list[j];
					const ga = walkAt(A, b), gb = walkAt(B, b);
					if (!ga || !gb) continue;
					const pa = posAt(A, b), pb = posAt(B, b);
					if (Math.abs(pa[2] - pb[2]) > 0.1 || dist2(pa, pb) > 0.3 || capDist([pa[0], pa[1]], pa[3], [pb[0], pb[1]], pb[3]) >= 2 * HWg + 0.012) continue;
					// the later starter yields (ties: the one with more time left)
					const [Y, gy] = ga.b0 > gb.b0 || (ga.b0 === gb.b0 && ga.b1 - b > gb.b1 - b) ? [A, ga] : [B, gb];
					if (gy.b1 - b < 1.5) continue; // no room left to catch up
					const u0 = (() => { const K = gy.warp || [[gy.b0, 0], [gy.b1, 1]]; let k = 1; while (k < K.length - 1 && K[k][0] < b - 0.75) k++; const [ba, ua] = K[k - 1], [bb, ub] = K[k]; return ua + (ub - ua) * Math.max(0, Math.min(1, (b - 0.75 - ba) / Math.max(1e-6, bb - ba))); })();
					const hold0 = Math.max(gy.b0, b - 0.75), hold1 = Math.min(gy.b1 - 1, b + 1.25);
					// only if the catch-up afterwards stays under the speed cap (smoothstep peak ≈ 1.5× mean)
					if ((1 - u0) * gy.pl.length * 1.5 > VMAX * spbAt(hold1) * (gy.b1 - hold1) * 0.95) continue;
					const K = (gy.warp || [[gy.b0, 0], [gy.b1, 1]]).filter(([kb]) => kb < hold0 || kb > hold1);
					K.push([hold0, u0], [hold1, u0]);
					K.sort((x, y) => x[0] - y[0]);
					for (let k = 1; k < K.length; k++) if (K[k][1] < K[k - 1][1]) K[k][1] = K[k - 1][1];
					gy.warp = K;
					bake(Y);
					changed++;
				}
			}
			if (!changed) break;
		}
	}
	function faceYaw(face, p, cur) {
		if (!face) return cur;
		if (face.mode === "yaw") return face.yaw;
		if (face.mode === "point") return yawTo(p, face.p);
		return cur;
	}

	// the napper is groggy: sways a beat behind everyone for two bars, then jolts into time
	for (const r of list.filter((r) => r.groggy)) {
		const [g0, g1] = r.groggy;
		const sway = V.sleepy || r.rep.calm;
		addMove(r, g0, g1, sway, { label: "groggy — a beat behind", anchor: g0 + 1 });
		const jolt = V.accent.find((c) => c.role === "hit") || V.hit[0];
		addMove(r, g1, g1 + jolt.beats, jolt, { label: "jolts awake, catches up!" });
		mark(g0, g1 + jolt.beats, "wake", `${r.id}: groggy a beat behind, then jolts into time`, [r.id]);
	}

	// ---------------------------------------------------------------- make way
	// Final safety pass: wherever a rat would come closer to another than their two moves' spaces
	// (a walker brushing past a dancer, a formation slot next to someone still at home), the rat that
	// is NOT travelling tucks in for those beats with a compact "make way" groove (and if both stand,
	// both tuck). Roots are untouched, so this never changes where anyone is.
	{
		const tuck = V.makeWay || V.line[0];
		const moveAt = (r, b) => { let m = null; for (const x of r.moves) { if (x.b0 <= b + 1 && b < x.b1) m = !m || x.space > m.space ? x : m; } return m; };
		const isTravel = (m) => m && (m.kind === "travel" || /hop/.test(m.label) || /step in|walk|line up|formation|back home|station|to partner/.test(m.label));
		const hopping = (r, b) => r.moves.some((x) => x.b0 - 1 <= b && b < x.b1 + 1 && /hop/.test(x.label));
		// re-assert every hop (later events may have painted over them)
		for (const r of list) for (const [a, z, l] of r.hops || []) addMove(r, a, z, V.hop, { label: l });
		const hopMoves = list.map((r) => [r, r.moves.filter((x) => /hop/.test(x.label)).map((x) => ({ ...x }))]);
		const rootAt_ = (r, b) => { const i = Math.max(0, Math.min(nS - 1, Math.round((b + PAD) * RES))); return [r.track[i * 4], r.track[i * 4 + 1], r.track[i * 4 + 3], r.track[i * 4 + 2]]; };
		// oriented capsule distance (rump → nose along yaw), as the test measures it
		const FPc = choreo?.footprint || {}, HW = FPc.half_width ?? 0.03;
		const seg = (p, m) => { const rd = m?.posture === "reared"; const n = Math.max(0, (rd ? FPc.reared_nose ?? 0.03 : FPc.nose ?? 0.093) - HW), c = Math.max(0, (rd ? FPc.reared_rump ?? 0.03 : FPc.rump ?? 0.068) - HW); const sx = Math.sin(p[3]), sz = Math.cos(p[3]); return [[p[0] - sx * c, p[1] - sz * c], [p[0] + sx * n, p[1] + sz * n]]; };
		const ptSeg = (q, a, b) => { const dx = b[0] - a[0], dz = b[1] - a[1], L = dx * dx + dz * dz, u = L > 1e-12 ? Math.max(0, Math.min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dz) / L)) : 0; return Math.hypot(q[0] - a[0] - u * dx, q[1] - a[1] - u * dz); };
		const capD = (pa, ma, pb, mb) => { const [a0, a1] = seg(pa, ma), [b0, b1] = seg(pb, mb); return Math.min(ptSeg(a0, b0, b1), ptSeg(a1, b0, b1), ptSeg(b0, a0, a1), ptSeg(b1, a0, a1)); };
		for (let pass = 0; pass < 3; pass++) {
			const marks = new Map();
			for (let b = -4; b < nBeats + PAD - 2; b += 0.125) {
				// a rat whose root is moving is a walker whatever move it dances: it never tucks
				const movingAt = (r) => { const a = rootAt_(r, b - 0.25), c = rootAt_(r, b + 0.25); return Math.hypot(c[0] - a[0], c[1] - a[1]) > 0.01; };
				const P = list.map((r) => { const m = moveAt(r, b); return [r, rootAt_(r, b), m && movingAt(r) ? { ...m, kind: "travel" } : m]; });
				// a dancer too close to an edge or a prop for its move also tucks in
				for (const [r, p_, m] of P) {
					if (!m || isTravel(m) || hopping(r, b) || m.space <= tuck.space + 1e-6) continue;
					const sf = space.surfaceAt(p_[0], p_[1], p_[2]);
					if (sf && (sf.kind === "floor" ? space.clearance(sf, p_[0], p_[1]) : space.propDist(sf, p_[0], p_[1])) < m.space + 0.004) marks.set(r, (marks.get(r) || new Set()).add(Math.floor(b)));
				}
				for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) {
					const [ra, pa, ma] = P[i], [rb, pb, mb] = P[j];
					if (!ma || !mb || Math.abs(pa[2] - pb[2]) > 0.1) continue;
					const d = capD(pa, ma, pb, mb);
					if (d >= Math.max(HW, ma.space) + Math.max(HW, mb.space) + 0.008) continue;
					if (/PARTNER|boop/i.test(ma.label + mb.label)) continue;
					for (const [r, m, o] of [[ra, ma, mb], [rb, mb, ma]]) {
						if (isTravel(m) || hopping(r, b) || m.space <= tuck.space + 1e-6) continue;
						if (isTravel(o) || pass > 0 || true) { const k = Math.floor(b); marks.set(r, (marks.get(r) || new Set()).add(k)); }
					}
				}
			}
			if (!marks.size) break;
			for (const [r, ks] of marks) {
				const sorted = [...ks].sort((a, b) => a - b);
				let a0 = null, prev = null;
				const flush = () => { if (a0 !== null) addMove(r, a0 - 1.5, prev + 2.5, tuck, { label: "makes way", fade: 0.5 }); };
				for (const k of sorted) { if (prev !== null && k <= prev + 2) { prev = k; continue; } flush(); a0 = k; prev = k; }
				flush();
			}
			for (const r of list) for (const m of r.moves) if (m.space === undefined) m.space = V.byName[m.clip]?.space ?? 0.05;
		}
		// hops always win over tucks (a rat in the air does not "make way")
		for (const [r, hs] of hopMoves) for (const h of hs) paint(r.moves, h.b0, h.b1, h);
	}

	// joined: before drop 0, ramps as scheduled
	for (const r of list) r.joined.sort((a, b) => a.b0 - b.b0);
	timeline.sort((a, b) => a.b0 - b.b0);
	// ---------------------------------------------------------------- resolver API (dance.js)
	// The final clean-up pass in createDance samples the finished plan with the shared checks
	// (dance_check.js) and simplifies wherever something would brush, clip or hang off: a rat's whole
	// trip away from home (formation, conga, feature) is cancelled and it dances at home instead, or
	// a rat at home tucks in. Both edit rootSegs / moves and re-bake that one rat.
	const homeY = (r) => yOf(r, r.spot[0], r.spot[1]);
	const awayAt = (r, i) => { const T = r.track; return Math.hypot(T[i * 4] - r.spot[0], T[i * 4 + 1] - r.spot[1]) > 0.008 || Math.abs(T[i * 4 + 3] - homeY(r)) > 0.004; };
	const idxOf = (b) => Math.max(0, Math.min(nS - 1, Math.round((b + PAD) * RES)));
	const resolver = {
		away: (r, b) => awayAt(r, idxOf(b)),
		trip(r, b) {
			let i = idxOf(b);
			if (!awayAt(r, i)) return null;
			let a = i, z = i;
			while (a > 0 && awayAt(r, a - 1)) a--;
			while (z < nS - 1 && awayAt(r, z + 1)) z++;
			if (a === 0) return null; // the walk in from the director's layout
			if (z === nS - 1) {
				// the last trip runs on into the walk back to the station: cancel up to that walk, which
				// then leaves from home instead
				const W = r.rootSegs.filter((g) => g.type === "walk" && g.b0 > a / RES - PAD).sort((x, y) => y.b0 - x.b0)[0];
				const L = [r.lay.pos[0], r.lay.pos[2]];
				if (!W || Math.hypot(W.pl.pts[W.pl.pts.length - 1][0] - L[0], W.pl.pts[W.pl.pts.length - 1][1] - L[1]) > 0.01 || W.b0 - 1 <= a / RES - PAD) return null;
				return [a / RES - PAD, W.b0 - 0.8, W];
			}
			return [a / RES - PAD, (z + 1) / RES - PAD];
		},
		cancelTrip(r, b) {
			const tp = resolver.trip(r, b);
			if (!tp) return false;
			const [e0, e1, W] = tp;
			if (W) { const e = W.pl.pts[W.pl.pts.length - 1]; W.pl = polyline(space.findPath(counter, r.spot, [e[0], e[1]], 0.042) || [r.spot, [e[0], e[1]]]); delete W.warp; }
			r.rootSegs = r.rootSegs.filter((g) => !(g.b0 >= e0 - 0.75 && g.b1 <= e1 + 0.75 && g.b0 > -PAD + 1e-6)).map((g) => (g.b0 > -PAD + 1e-6 && g.b0 < e1 && g.b1 > e1 && g.b0 >= e0 - 0.75 ? { ...g, b0: e1 } : g));
			r.rootSegs.push({ type: "hold", b0: e0 - 0.75, b1: e1 + 0.75, x: r.spot[0], z: r.spot[1], face: { mode: "yaw", yaw: r.yaw0 } });
			r.hops = (r.hops || []).filter(([a]) => a < e0 - 1 || a > e1 + 1);
			// a compact groove: everyone else's paths were planned while this rat was away
			const gh = [r.rep.calm, r.rep.fav?.[0], ...V.grooves].filter((c) => c && c.space <= (choreo?.spacing?.home_groove_space ?? 0.045)).sort((a, b) => (CW[b.name] ?? 1) - (CW[a.name] ?? 1))[0] || V.makeWay || V.line[0];
			addMove(r, e0 - 0.75, e1 + 0.75, gh, { label: "grooves at home", fade: 1, noFit: true });
			setLook(r, e0, e1, camera);
			(r.cancelled = r.cancelled || []).push([e0, e1]);
			bake(r);
			return true;
		},
		// re-path the walk covering beat b around every rat that stands still while it runs (their
		// body capsules at their actual baked positions); timing is kept. Returns false if no path.
		replanWalk(r, b, extra = 0) {
			let seg = null;
			for (const g of r.rootSegs) if (b >= g.b0 && b < g.b1 && g.type === "walk") seg = g;
			if (!seg || seg.turnOnly || seg.replanned >= 3 || seg.side || seg.surfCheck === false) return false;
			if (Math.abs(yOf(r, seg.pl.pts[0][0], seg.pl.pts[0][1]) - counter.top) > 0.004) return false; // perch walks stay as they are
			const P0 = seg.pl.pts[0], P1 = seg.pl.pts[seg.pl.pts.length - 1];
			const avoid = [];
			const i0 = idxOf(seg.b0 - 1), i1 = idxOf(seg.b1 + 1);
			for (const o of list) {
				if (o === r || !o.track) continue;
				let mx = Infinity, Mx = -Infinity, mz = Infinity, Mz = -Infinity, near = false;
				for (let i = i0; i <= i1; i += 2) {
					const x = o.track[i * 4], z = o.track[i * 4 + 1];
					if (Math.abs(o.track[i * 4 + 3] - counter.top) > 0.03) continue;
					mx = Math.min(mx, x); Mx = Math.max(Mx, x); mz = Math.min(mz, z); Mz = Math.max(Mz, z); near = true;
				}
				if (!near) continue;
				if (Mx - mx > 0.04 || Mz - mz > 0.04) {
					// moving: avoid where it is while our walk runs, sampled every beat
					for (let i = i0; i <= i1; i += RES) { const q = [o.track[i * 4], o.track[i * 4 + 1]]; avoid.push([q[0], q[1], 2 * HWg + 0.008]); const [a, c] = capSeg(q, o.track[i * 4 + 2]); avoid.push([a[0], a[1], 2 * HWg + 0.008], [c[0], c[1], 2 * HWg + 0.008]); }
					continue;
				}
				const i = Math.round((i0 + i1) / 2), q = [o.track[i * 4], o.track[i * 4 + 1]], yw = o.track[i * 4 + 2];
				let sp = 0.03; for (const m of o.moves) if (m.b0 < seg.b1 && m.b1 > seg.b0) sp = Math.max(sp, m.space ?? 0.04);
				const R0 = Math.max(HWg, sp) + HWg + (seg.replanned ? 0.0 : 0.008) + (Mx - mx + Mz - mz) / 2;
				const [a, c] = capSeg(q, yw);
				avoid.push([q[0], q[1], R0], [a[0], a[1], R0], [c[0], c[1], R0], [(a[0] + q[0]) / 2, (a[1] + q[1]) / 2, R0], [(c[0] + q[0]) / 2, (c[1] + q[1]) / 2, R0]);
			}
			// the end points themselves may sit inside an avoid circle (a slot next to a neighbour): keep them reachable
			const clear = avoid.map(([x, z, rr]) => [x, z, Math.min(rr, Math.hypot(x - P0[0], z - P0[1]) - 0.002, Math.hypot(x - P1[0], z - P1[1]) - 0.002)]).filter((c) => c[2] > 0.01);
			let pth = space.findPath(counter, [P0[0], P0[1]], [P1[0], P1[1]], 0.043 + extra, clear) || space.findPath(counter, [P0[0], P0[1]], [P1[0], P1[1]], 0.042 + extra, clear);
			if (!pth) {
				// an end point inside a prop's clearance (the director's drop spot by a station prop): leave
				// it along the old path to the first point with clearance, plan from there
				const ok = (q) => space.clearance(counter, q[0], q[1]) >= 0.043 + extra && clear.every(([x, z, rr]) => Math.hypot(q[0] - x, q[1] - z) > rr);
				const L = seg.pl.length;
				let ua = 0, ub = L;
				while (ua < L && !ok(along(seg.pl, ua))) ua += 0.01;
				while (ub > ua && !ok(along(seg.pl, ub))) ub -= 0.01;
				if (ua < L && ub > ua) {
					const qa = along(seg.pl, ua), qb = along(seg.pl, ub);
					const mid = space.findPath(counter, [qa[0], qa[1]], [qb[0], qb[1]], 0.043 + extra, clear);
					if (mid) pth = [[P0[0], P0[1]], ...mid, [P1[0], P1[1]]];
				}
			}
			if (!pth) return false;
			seg.pl = polyline(pth);
			delete seg.warp;
			seg.replanned = (seg.replanned || 0) + 1;
			bake(r);
			return true;
		},
		// the walk back to the station is open-ended: start it later (it waits where it stands) and push
		// everyone's hand-back to the director (joined ramp) past its new arrival
		delayStationWalk(r, b, d = 2) {
			const W = resolver.walkAt(r, b);
			if (!W || !W.pl) return false;
			const L = [r.lay.pos[0], r.lay.pos[2]], e = W.pl.pts[W.pl.pts.length - 1];
			if (Math.hypot(e[0] - L[0], e[1] - L[1]) > 0.01 || (W.delayed || 0) >= 12) return false;
			const p0 = W.pl.pts[0];
			r.rootSegs.push({ type: "hold", b0: W.b0, b1: W.b0 + d, x: p0[0], z: p0[1], face: { mode: "yaw", yaw: Math.atan2(W.pl.pts[1][0] - p0[0], W.pl.pts[1][1] - p0[1]) } });
			W.b0 += d; W.b1 += d; W.delayed = (W.delayed || 0) + d; delete W.warp;
			for (const m of r.moves) if (m.label === "back to the station" && m.b0 >= W.b0 - d - 1e-6) { m.b0 += d; m.b1 += d; }
			const end = W.b1 + 1;
			for (const o of list) { const j = o.joined[o.joined.length - 1]; if (j && j.to === 0 && j.b0 < end) { const L2 = j.b1 - j.b0; j.b0 = end; j.b1 = end + L2; } }
			bake(r);
			return true;
		},
		stationWalk(r) {
			const L = [r.lay.pos[0], r.lay.pos[2]];
			return r.rootSegs.filter((g) => g.type === "walk" && g.pl && Math.hypot(g.pl.pts[g.pl.pts.length - 1][0] - L[0], g.pl.pts[g.pl.pts.length - 1][1] - L[1]) < 0.01).sort((x, y) => y.b0 - x.b0)[0] || null;
		},
		// pause the (open-ended) walk back to the station for a couple of beats at beat b and arrive later
		stallStationWalk(r, b, d = 2, W = resolver.stationWalk(r)) {
			if (!W || b < W.b0 || b >= W.b1 || (W.stalled || 0) >= 16) return false;
			const K = (W.warp || [[W.b0, 0], [W.b1, 1]]).map((k) => k.slice());
			const uAt = (bb) => { let k = 1; while (k < K.length - 1 && K[k][0] < bb) k++; const [ba, ua] = K[k - 1], [b2, ub] = K[k]; return ua + (ub - ua) * Math.max(0, Math.min(1, (bb - ba) / Math.max(1e-6, b2 - ba))); };
			const h0 = Math.max(W.b0, b - 1), u0 = uAt(h0);
			const K2 = K.filter(([kb]) => kb < h0).concat([[h0, u0], [h0 + d, u0]], K.filter(([kb]) => kb > h0).map(([kb, u]) => [kb + d, u]));
			W.warp = K2; W.b1 += d; W.stalled = (W.stalled || 0) + d;
			for (const m of r.moves) if (/back to the station|back home/.test(m.label) && m.b1 >= W.b1 - d - 1e-6 && m.b0 <= h0) m.b1 += d;
			bake(r);
			return true;
		},
		// re-time one walk of a pair that would brush: a walk home leaves later (the rat waits in its slot),
		// a walk out from home leaves earlier (the rat stands in its slot longer); only into free time
		shiftWalk(r, b, d = 2) {
			const W = resolver.walkAt(r, b);
			if (!W || !W.pl || W.side || W.turnOnly || (W.shifted || 0) >= 8) return false;
			const P0 = W.pl.pts[0], P1 = W.pl.pts[W.pl.pts.length - 1];
			const atSpot = (q) => Math.hypot(q[0] - r.spot[0], q[1] - r.spot[1]) < 0.01;
			const hereHold = (g, q) => g.type === "hold" && Math.hypot(g.x - q[0], g.z - q[1]) < 0.01;
			const others = r.rootSegs.filter((g) => g !== W && g.b0 > -PAD + 1e-6);
			const mv = (lab) => r.moves.find((m) => m.b0 <= W.b0 + 0.01 && m.b1 >= W.b1 - 0.01 && /walk|step|formation|home|station|line up|downstage|partner|matchbox/.test(m.label))?.label || lab;
			if (atSpot(P1)) {
				// going home: later. Nothing may start before the new arrival except holds at home
				if (others.some((g) => g.b0 > W.b0 && g.b0 < W.b1 + d + 1 && !hereHold(g, r.spot))) return false;
				const pre = others.filter((g) => hereHold(g, P0) && g.b1 >= W.b0 - 0.01 && g.b0 < W.b0).sort((x, y) => y.b0 - x.b0)[0];
				if (!pre) return false;
				const lab = mv("back home");
				pre.b1 = W.b0 + d; const ob0 = W.b0; W.b0 += d; W.b1 += d; delete W.warp; W.shifted = (W.shifted || 0) + d;
				addMove(r, ob0, W.b0, V.line[0], { label: "waiting to go home" });
				addMove(r, W.b0, W.b1, V.walk[0], { label: lab });
			} else if (atSpot(P0)) {
				// leaving home: earlier. Nothing may end inside the new departure window except holds at home
				if (others.some((g) => g.b1 > W.b0 - d - 1 && g.b0 < W.b0 && !hereHold(g, r.spot) && !(g.type === "hop"))) return false;
				const post = others.filter((g) => hereHold(g, P1) && g.b0 <= W.b1 + 0.01 && g.b1 > W.b1).sort((x, y) => x.b0 - y.b0)[0];
				if (!post) return false;
				const lab = mv("into formation");
				post.b0 = W.b1 - d; const ob1 = W.b1; W.b0 -= d; W.b1 -= d; delete W.warp; W.shifted = (W.shifted || 0) + d;
				addMove(r, W.b0, W.b1, V.walk[0], { label: lab });
				addMove(r, W.b1, ob1, V.line[0], { label: "in formation" });
			} else return false;
			bake(r);
			return true;
		},
		// a walk home may wait a moment too when nothing else is planned right after it
		stallHomeWalk(r, b, d = 2) {
			const W = resolver.walkAt(r, b);
			if (!W || !W.pl) return false;
			const e = W.pl.pts[W.pl.pts.length - 1];
			if (Math.hypot(e[0] - r.spot[0], e[1] - r.spot[1]) > 0.01) return false;
			if (r.rootSegs.some((g) => g !== W && g.b0 > W.b0 && g.b0 < W.b1 + d + 3 && !(g.type === "hold" && Math.hypot(g.x - r.spot[0], g.z - r.spot[1]) < 0.01))) return false;
			return resolver.stallStationWalk(r, b, d, W);
		},
		delayWalk(r, W, d = 2) { return resolver.delayStationWalk(r, (W.b0 + W.b1) / 2, d); },
		// the hand-back to the director (joined → 0) waits until every rat really stands on its layout pose
		settleHandback() {
			let end = -Infinity;
			for (const r of list) {
				const L = [r.lay.pos[0], r.lay.pos[2]];
				let i = nS - 1;
				while (i > 0 && Math.hypot(r.track[i * 4] - L[0], r.track[i * 4 + 1] - L[1]) <= 0.004) i--;
				end = Math.max(end, (i + 1) / RES - PAD + 1);
			}
			for (const o of list) { const j = o.joined[o.joined.length - 1]; if (j && j.to === 0 && j.b0 < end) { const L2 = j.b1 - j.b0; j.b0 = end; j.b1 = end + L2; } }
			return end;
		},
		moving(r, b) { const i = idxOf(b - 0.25), j = idxOf(b + 0.25), T = r.track; return Math.hypot(T[j * 4] - T[i * 4], T[j * 4 + 1] - T[i * 4 + 1]) > 0.01; },
		walkAt(r, b) { let seg = null; for (const g of r.rootSegs) if (b >= g.b0 && b < g.b1 && g.type === "walk") seg = g; return seg; },
		tuck(r, b0, b1) { addMove(r, b0, b1, V.makeWay || V.line[0], { label: "makes way", fade: 0.5, noFit: true }); },
		rebake: (r) => bake(r),
	};

	return { resolver, prep, rats: R, ids, timeline, sections, conga: congaInfo, space, vocab: V, nS, PAD, RES, landmarks: { record, rain, camera } };
}
