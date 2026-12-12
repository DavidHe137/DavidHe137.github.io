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
// Time warp: clips are authored at exactly 123 BPM. Song time maps to a continuous beat index
// piecewise-linearly between the real beats of beatMap.beats, and clip time = beat offset × 60/123,
// so every authored accent lands on a real beat. Crossfades happen on beats, ≥ 1 beat long, at
// phrase boundaries. Per-rat timing looseness is a constant offset within ±30 ms.
import { CLIP_BEAT, beatAt, barOf, sectionAtBeat, energyAt } from "./dance_beats.js";
import { buildPlan, rngFor } from "./dance_plan.js";
import { PLACEHOLDER_META } from "./dance_placeholder_meta.js";
import { DEFAULT_SURFACES, DEFAULT_OBSTACLES, DEFAULT_LAYOUT, DEFAULT_PERSONALITIES, DEFAULT_GROUPS, DEFAULT_PAIRS, LANDMARKS, ROSTER } from "./dance_layout.js";
import { along } from "./dance_space.js";

export { PLACEHOLDER_META, DEFAULT_SURFACES, DEFAULT_OBSTACLES, DEFAULT_LAYOUT, DEFAULT_PERSONALITIES, DEFAULT_GROUPS, DEFAULT_PAIRS, LANDMARKS, ROSTER };

const smooth = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const wrap = (a) => { a = (a + Math.PI) % (Math.PI * 2); if (a < 0) a += Math.PI * 2; return a - Math.PI; };
const HEAD = 0.14; // look target height above a rat's root

/** Parse dance_meta from a glTF (extras.dance_meta JSON string on any node) — optional helper. */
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

export function createDance(opts = {}) {
	const ids = opts.ids || ROSTER;
	const meta = opts.meta || PLACEHOLDER_META;
	const layout = { ...DEFAULT_LAYOUT, ...(opts.layout || {}) };
	const plan = buildPlan({
		ids, meta, beatMap: opts.beatMap, layout,
		surfaces: opts.surfaces || DEFAULT_SURFACES,
		obstacles: opts.obstacles || DEFAULT_OBSTACLES,
		personalities: { ...DEFAULT_PERSONALITIES, ...(opts.personalities || {}) },
		groups: opts.groups || DEFAULT_GROUPS,
		pairs: opts.pairs || DEFAULT_PAIRS,
		landmarks: { ...LANDMARKS, ...(opts.landmarks || {}) },
		seed: opts.seed ?? 7,
		debug: opts.debug,
	});
	const { prep, rats, RES, PAD, nS } = plan;

	// finalize move lists: merge continuous repeats, clamp fades, note full turn loops
	for (const id of ids) {
		const r = rats[id];
		const m = [];
		for (const x of r.moves) {
			const prev = m[m.length - 1];
			const N = meta[x.clip]?.beats || 4;
			if (prev && prev.clip === x.clip && prev.b1 === x.b0 && ((((x.anchor - prev.anchor) % N) + N) % N) < 1e-6 && prev.label === x.label) { prev.b1 = x.b1; continue; }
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
			x.space = c.space ?? 0.05;
		}
		r.moves = m;
		// blink schedule (song seconds)
		const rnd = rngFor(opts.seed ?? 7, id + ":blink");
		r.blinks = [];
		for (let t = -5 + rnd() * 3; t < 400; t += 2.2 + rnd() * 3.2) r.blinks.push(t);
	}

	function moveIndex(r, b) {
		const m = r.moves;
		let lo = 0, hi = m.length - 1, ans = -1;
		while (lo <= hi) { const k = (lo + hi) >> 1; if (m[k].b0 <= b) { ans = k; lo = k + 1; } else hi = k - 1; }
		return ans;
	}
	function clipBeat(x, b) {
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
		const face = { smile: Math.max(0, Math.min(1, smile)), mouth_open: Math.max(0, Math.min(1, mouth)), brow_up: Math.max(0, Math.min(1, brow)), blink_L: blink, blink_R: blink };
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
			info: { label: prim?.x.label || "", clip: prim?.x.clip || "", kind: prim?.x.kind || "", space: Math.max(0.035, ...L.filter((l) => l.w > 0.01).map((l) => l.x.space)), section: sec.name, beat: b, bar: barOf(prep, b) },
		};
	}

	return {
		ids, plan, pose, meta,
		/** Debug: the whole-song plan strip [{ b0, b1, type, label, who }] and section list. */
		timeline: plan.timeline, sections: plan.sections,
		beatAt: (t) => beatAt(prep, t), timeAtBeat: (b) => prep.beats[Math.max(0, Math.min(prep.n - 1, Math.round(b)))],
		duration: prep.beats[prep.n - 1] + 2,
	};
}
