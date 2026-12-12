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
import { prepareBeatMap, barBeat, sectionAtBeat, energyAt } from "./dance_beats.js";
import { createSpace, polyline, along, rounded } from "./dance_space.js";

export const RES = 8; // root samples per beat
const PAD = 16; // beats of padding either side of the song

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
function vocabulary(meta) {
	const all = Object.entries(meta).map(([name, m]) => ({ name, ...m, amp: m.amp ?? ({ low: 0.3, mid: 0.55, high: 0.8 }[m.energy] || 0.5), space: m.space ?? 0.05 }));
	const by = (f) => all.filter(f);
	const first = (...lists) => { for (const l of lists) if (l && l.length) return l; return all.slice(0, 1); };
	const grooves = by((c) => c.kind === "groove" && !c.role);
	return {
		all, byName: Object.fromEntries(all.map((c) => [c.name, c])),
		grooves: first(grooves, by((c) => c.kind === "groove")),
		ripple: first(by((c) => c.role === "ripple"), grooves),
		glance: first(by((c) => c.role === "glance"), by((c) => c.energy === "low" && c.kind === "groove")),
		watch: first(by((c) => c.role === "watch"), grooves),
		call: first(by((c) => c.role === "call"), by((c) => c.kind === "accent")),
		response: first(by((c) => c.role === "response"), by((c) => c.kind === "accent")),
		hit: first(by((c) => c.kind === "unison" && c.role === "hit"), by((c) => c.kind === "unison")),
		unison: first(by((c) => c.kind === "unison" && !c.role), by((c) => c.kind === "unison")),
		solo: first(by((c) => c.kind === "solo")),
		partnerA: by((c) => c.kind === "partner_a" && c.partner && meta[c.partner]),
		walk: first(by((c) => c.role === "walk"), by((c) => c.kind === "travel")),
		conga: first(by((c) => c.role === "conga"), by((c) => c.kind === "travel")),
		line: first(by((c) => c.role === "line"), by((c) => c.kind === "groove" && c.space <= 0.04)),
		kick: first(by((c) => c.role === "kick"), by((c) => c.kind === "unison" && c.space <= 0.04)),
		wake: first(by((c) => c.kind === "wake")),
		transition: by((c) => c.kind === "transition"),
		accent: by((c) => c.kind === "accent"),
	};
}
const clipTravelPerBeat = (c) => Math.hypot(...(c.travel || [0, 0])) / c.beats;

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
	const { ids, meta, beatMap, layout, surfaces, obstacles, personalities = {}, groups = {}, pairs = [], landmarks = {}, seed = 1 } = opts;
	const opts_ = opts;
	const prep = prepareBeatMap(beatMap);
	const V = vocabulary(meta);
	const space = createSpace(surfaces, obstacles);
	const nBeats = prep.n;
	const sections = prep.sections.map((s) => ({ ...s, tpl: TEMPLATE(s.name) }));
	const L = landmarks;
	const record = L.record || [-0.55, 1.06, -0.75];
	const rain = L.rain || [-1.0, 1.35, -0.87];
	const camera = L.camera || [0.3, 1.35, 1.2];

	// ---------- rats ----------
	const R = {};
	for (const id of ids) {
		const lay = layout[id] || { pos: [0, 0.92, -0.3], yaw: 0 };
		const pers = { tags: ["polite"], amp: 0.7, cap: 0.8, loose: 0.015, ...(personalities[id] || {}) };
		const rnd = rngFor(seed, id);
		const loose = Math.max(-0.03, Math.min(0.03, (rnd() * 2 - 1) * Math.min(0.03, pers.loose)));
		const surf = space.surfaceAt(lay.pos[0], lay.pos[2], lay.pos[1]) || space.surfaces[0];
		R[id] = { id, lay, pers, rnd, loose, surf, floor: surf.kind === "floor", moves: [], rootSegs: [], look: [], joined: [], tags: [], events: [] };
	}
	const list = ids.map((id) => R[id]);

	// ---------- home dance spots (spread so moves have room; perchers stay put) ----------
	const SEP = 0.122;
	for (const r of list) r.spot = [r.lay.pos[0], r.lay.pos[2]];
	for (let it = 0; it < 60; it++) {
		for (const a of list) {
			if (!a.floor) continue;
			let fx = 0, fz = 0;
			for (const b of list) {
				if (a === b || Math.abs(a.surf.top - b.surf.top) > 0.12) continue;
				const d = dist2(a.spot, b.spot);
				if (d < SEP && d > 1e-6) { const k = (SEP - d) / d * (b.floor ? 0.5 : 1); fx += (a.spot[0] - b.spot[0]) * k; fz += (a.spot[1] - b.spot[1]) * k; }
				else if (d <= 1e-6) { fx += 0.01 * (a.rnd() - 0.5); fz += 0.01; }
			}
			a.spot = space.settle(a.surf, a.spot[0] + fx * 0.6, a.spot[1] + fz * 0.6, 0.058);
		}
	}
	for (const r of list) {
		if (!r.floor) { r.free = Math.max(0.035, Math.min(0.07, space.propDist(r.surf, r.spot[0], r.spot[1]))); continue; }
		let nd = 1e9;
		for (const b of list) if (b !== r && Math.abs(b.surf.top - r.surf.top) < 0.12) nd = Math.min(nd, dist2(r.spot, b.spot) - 0.05);
		r.free = Math.max(0.035, Math.min(space.clearance(r.surf, r.spot[0], r.spot[1]), nd));
	}
	const yOf = (r, x, z) => (r.floor ? (space.surfaceAt(x, z, r.surf.top)?.top ?? r.surf.top) : r.lay.pos[1]);
	const ySpot = (r) => r.lay.pos[1] - r.surf.top + r.surf.top; // perchers keep their exact height

	// default facing: toward a point between the camera and the record player, personal variation
	const homeYaw = (r) => {
		const c = [camera[0] * 0.7 + record[0] * 0.3, camera[2] * 0.7 + record[2] * 0.3];
		return yawTo(r.spot, c) + (r.rnd() - 0.5) * 0.5;
	};
	for (const r of list) r.yaw0 = homeYaw(r);

	const hold = (r, b0, b1, face, at = r.spot) => r.rootSegs.push({ type: "hold", b0, b1, x: at[0], z: at[1], face });
	const fits = (r, c) => c.space <= r.free + 0.004 && c.amp <= r.pers.cap + 0.05;
	const addMove = (r, b0, b1, clip, o = {}) => { if (b1 > b0) paint(r.moves, b0, b1, { clip: clip.name, anchor: o.anchor ?? b0, fade: o.fade ?? 1, label: o.label || clip.name.replace(/^dance_/, ""), kind: clip.kind, space: clip.space }); };
	const setLook = (r, b0, b1, target) => paint(r.look, b0, b1, { target });

	// ---------- choose grooves per phrase with neighbour variety ----------
	const neighbours = {};
	for (const a of list) neighbours[a.id] = list.filter((b) => b !== a && dist2(a.spot, b.spot) < 0.3 && Math.abs(a.surf.top - b.surf.top) < 0.12).map((b) => b.id);
	function chooseGroove(r, bands, used, prev, extraTags = []) {
		let cands = V.grooves.filter((c) => bands.includes(c.energy) && fits(r, c) && c.name !== prev && !used.has(c.name));
		if (!cands.length) cands = V.grooves.filter((c) => fits(r, c) && c.name !== prev && !used.has(c.name));
		if (!cands.length) cands = V.grooves.filter((c) => fits(r, c));
		if (!cands.length) cands = V.grooves.slice();
		const tags = [...r.pers.tags, ...extraTags];
		const w = cands.map((c) => 0.25 + (c.personality || []).filter((t) => tags.includes(t)).length * 1.4 + (bands[0] === c.energy ? 0.5 : 0));
		let x = r.rnd() * w.reduce((a, b) => a + b, 0);
		for (let i = 0; i < cands.length; i++) { x -= w[i]; if (x <= 0) return cands[i]; }
		return cands[cands.length - 1];
	}
	function groovePhrase(rats, b0, b1, bands, o = {}) {
		const assigned = o.assigned || {};
		for (const r of rats) {
			const used = new Set((neighbours[r.id] || []).map((n) => assigned[n]).filter(Boolean));
			const c = chooseGroove(r, bands, used, r.lastGroove, o.tags);
			assigned[r.id] = c.name;
			r.lastGroove = c.name;
			addMove(r, b0, b1, c, { label: o.label });
			// young / wild rats can't help a flourish on the phrase's last downbeat
			const fl = V.accent.filter((a) => fits(r, a) && (a.personality || []).some((t) => r.pers.tags.includes(t)));
			if (fl.length && r.pers.tags.includes("wild") && !bands.includes("low") && b1 - b0 >= 8 && r.rnd() < 0.7) {
				const a = fl[Math.floor(r.rnd() * fl.length)];
				addMove(r, b1 - 4, b1 - 4 + a.beats, a, { label: "flourish " + a.name.replace(/^dance_/, "") });
			}
		}
		return assigned;
	}

	// ---------- the whole-song structure ----------
	const timeline = []; // for the debug strip: { b0, b1, type, label, who }
	const mark = (b0, b1, type, label, who) => timeline.push({ b0, b1, type, label, who });
	const bar = (k) => barBeat(prep, k);
	const sec = (i) => sections[i];
	const joinedRats = () => list.filter((r) => !r.pers.sleepy || r.awake);

	// highest-energy downbeat in a range (for unison hits)
	const bestDownbeat = (b0, b1) => {
		let best = b0, be = -1;
		for (let b = b0; b < b1; b += 4) { const e = energyAt(prep, b) + energyAt(prep, b + 1) * 0.5; if (e > be) { be = e; best = b; } }
		return best;
	};

	// baseline: every rat grooves at home through the song, 4-bar phrases, section-banded
	for (const s of sections) {
		const ph = s.tpl === "chorus" || s.tpl === "peak" || s.tpl === "build" ? 8 : 16;
		for (let b = s.b0; b < s.b1; b += ph) groovePhrase(list, b, Math.min(s.b1, b + ph), BANDS[s.tpl]);
	}
	for (const r of list) hold(r, -PAD, nBeats + PAD, { mode: "yaw", yaw: r.yaw0 });

	// ---- intro: drop-in, turn to the record, ripple, first unison hit ----
	const S0 = sections[0];
	const dropBeat = Math.max(2, S0.b0 + 2);
	for (const r of list) {
		const d = dist2(r.spot, [record[0], record[2]]);
		const j0 = dropBeat + Math.round(d * 2) / 2; // the music "reaches" far rats a little later
		if (r.pers.sleepy) continue;
		r.joined.push({ b0: j0, b1: j0 + 4, from: 0, to: 1 });
		setLook(r, j0, j0 + 8, record);
		r.dropIn = j0;
		const moved = dist2(r.spot, [r.lay.pos[0], r.lay.pos[2]]);
		r.rootSegs.push({ type: "walk", b0: j0, b1: j0 + 4, pl: polyline([[r.lay.pos[0], r.lay.pos[2]], r.spot]), face: { mode: "point", p: [record[0], record[2]] }, turnOnly: moved < 0.004, fromYaw: r.lay.yaw });
		r.rootSegs.push({ type: "hold", b0: j0 + 4, b1: S0.b1, x: r.spot[0], z: r.spot[1], face: { mode: "point", p: [record[0] * 0.5 + camera[0] * 0.5, record[2] * 0.5 + camera[2] * 0.5] } });
		if (moved > 0.004 && V.walk) addMove(r, j0, j0 + 4, V.walk[0], { label: "step in" });
		else addMove(r, j0, j0 + 4, V.grooves.find((c) => c.energy === "low") || V.grooves[0], { label: "listen" });
	}
	mark(dropBeat, dropBeat + 8, "drop", "needle drop: everyone stops & turns to the record");
	// napper wakes a few bars in
	const wakeBar = Math.ceil((dropBeat - prep.dbPhase) / 4) + 5;
	for (const r of list.filter((r) => r.pers.sleepy)) {
		const w0 = bar(wakeBar);
		r.wake = w0;
		r.awake = true;
		r.joined.push({ b0: w0, b1: w0 + V.wake[0].beats, from: 0, to: 1 });
		r.moves = r.moves.filter((m) => m.b0 >= w0 + V.wake[0].beats);
		addMove(r, w0, w0 + V.wake[0].beats, V.wake[0], { label: "wakes up", fade: 2 });
		setLook(r, w0 + 2, w0 + 10, record);
		r.rootSegs.push({ type: "hold", b0: -PAD, b1: w0 + V.wake[0].beats, x: r.lay.pos[0], z: r.lay.pos[2], face: { mode: "yaw", yaw: r.lay.yaw } });
		r.rootSegs.push({ type: "walk", b0: w0 + V.wake[0].beats, b1: w0 + V.wake[0].beats + 4, pl: polyline([[r.lay.pos[0], r.lay.pos[2]], r.spot]), face: { mode: "yaw", yaw: r.yaw0 }, turnOnly: dist2(r.spot, [r.lay.pos[0], r.lay.pos[2]]) < 0.004, fromYaw: r.lay.yaw });
		mark(w0, w0 + V.wake[0].beats, "wake", `${r.id} wakes up and joins`, [r.id]);
	}
	// ripple from the record player across the brigade (bar 4 of the intro)
	function ripple(b0, src, label) {
		const c = V.ripple[0];
		for (const r of joinedRats()) {
			if (r.wake && r.wake + 8 > b0) continue;
			const d = dist2(r.spot, [src[0], src[2]]);
			const delay = Math.round(d * 3 * 2) / 2; // half-beat quantised
			addMove(r, b0 + delay, b0 + delay + c.beats, c, { label: "whisker ripple", fade: 1 });
			r.events.push({ b: b0 + delay, type: "ripple" });
		}
		mark(b0, b0 + c.beats + 5, "ripple", label);
	}
	if (S0.b1 - S0.b0 >= 24) ripple(Math.max(dropBeat + 12, S0.b1 - 12), record, "whisker-wave ripple out from the turntable");
	function unisonHit(b, label, clip = V.hit[0]) {
		for (const r of joinedRats()) { addMove(r, b, b + clip.beats, clip, { label: "UNISON " + clip.name.replace(/^dance_/, ""), fade: 1 }); r.events.push({ b, type: "hit" }); }
		mark(b, b + clip.beats, "unison", label);
	}

	// canon: the same unison phrase rolls through the groups one bar apart
	function canon(b0, len, label) {
		const clip = V.unison.find((c) => !c.turn && c.beats >= 8) || V.unison[0];
		const gs = [groups.sink, groups.middle, groups.range].map((g) => (g || []).map((id) => R[id]).filter(Boolean));
		const seen = new Set(gs.flat());
		gs[1].push(...list.filter((r) => !seen.has(r)));
		gs.forEach((g, i) => { for (const r of g) if (!r.wake || r.wake + 8 <= b0) addMove(r, b0 + i * 4, b0 + len, clip, { label: `CANON ${clip.name.replace(/^dance_unison_/, "")} (${["sink", "middle", "range"][i]})` }); });
		mark(b0, b0 + len, "canon", label);
	}
	// domino: a stadium wave of jump hits running across the counter, half a beat per rat
	function domino(b0, label, dir = 1) {
		const clip = V.accent.find((c) => c.role === "hit") || V.hit[0];
		const rs = joinedRats().filter((r) => !r.wake || r.wake + 8 <= b0).sort((a, b) => dir * (a.spot[0] - b.spot[0]));
		rs.forEach((r, i) => { const b = b0 + Math.round(i * 0.5 * 2) / 2; addMove(r, b, b + clip.beats, clip, { label: "DOMINO hit", fade: 0.5 }); r.events.push({ b, type: "domino" }); });
		mark(b0, b0 + rs.length * 0.5 + clip.beats, "domino", label);
	}
	function unisonSway(b0, len, label) {
		const clip = V.grooves.find((c) => /sleepy|sway/.test(c.name) && c.beats >= 8) || V.grooves[0];
		for (const r of joinedRats()) addMove(r, b0, b0 + len, clip, { label: "UNISON slow sway" });
		mark(b0, b0 + len, "unison", label);
	}

	// ---- per-section templates ----
	let partnerDone = 0, callDone = 0, congaDone = false, congaInfo = null;
	const soloists = [];
	const pickSoloist = (want) => {
		for (const id of want) if (R[id] && !soloists.includes(id)) return R[id];
		const cand = list.filter((r) => !soloists.includes(r.id) && (r.pers.tags.includes("bold") || r.pers.tags.includes("wild")));
		return cand[0] || list[0];
	};
	function solo(r, b0, beats, clip, label) {
		soloists.push(r.id);
		addMove(r, b0, b0 + beats, clip, { label: "SOLO " + clip.name.replace(/^dance_solo_/, ""), fade: 1 });
		setLook(r, b0, b0 + beats, camera);
		hold(r, b0 - 2, b0 + beats, { mode: "point", p: [camera[0], camera[2]] });
		for (const o of joinedRats()) {
			if (o === r) continue;
			const w = (o.pers.tags.includes("wild") || o.pers.tags.includes("bold")) && V.watch.length > 1 ? V.watch[1] : V.watch[0];
			addMove(o, b0, b0 + beats, w, { label: "watch & clap" });
			setLook(o, b0 - 1, b0 + beats, { rat: r.id });
			if (Math.abs(o.surf.top - r.surf.top) < 0.3 || o.floor) hold(o, b0 - 2, b0 + beats, { mode: "point", p: r.spot });
		}
		mark(b0, b0 + beats, "solo", `${label}: ${r.id}`, [r.id]);
		const fin = V.hit[0];
		unisonHit(b0 + beats, `everyone answers the ${r.id} solo`, fin);
	}
	function callResponse(b0, b1) {
		const A = (groups.sink || []).map((id) => R[id]).filter(Boolean).filter((r) => r.awake !== false);
		const B = (groups.range || []).map((id) => R[id]).filter(Boolean);
		const M = list.filter((r) => !A.includes(r) && !B.includes(r));
		const cen = (g) => [g.reduce((a, r) => a + r.spot[0], 0) / g.length, g.reduce((a, r) => a + r.spot[1], 0) / g.length];
		const cA = cen(A), cB = cen(B);
		let k = 0;
		for (let b = b0; b + 8 <= b1; b += 8, k++) {
			const [caller, answer, cc, ca] = k % 2 ? [B, A, cB, cA] : [A, B, cA, cB];
			const callClip = k % 2 ? V.response : V.call;
			for (const r of caller) {
				const c = callClip[(hashStr(r.id) + k) % callClip.length];
				addMove(r, b, b + 8, fits(r, c) ? c : callClip[0], { label: k % 2 ? "RESPONSE" : "CALL" });
				hold(r, b - 1, b + 8, { mode: "point", p: ca });
			}
			for (const r of answer) { addMove(r, b, b + 8, chooseGroove(r, ["low"], new Set(), null), { label: "listen" }); hold(r, b - 1, b + 8, { mode: "point", p: cc }); setLook(r, b, b + 8, [cc[0], 1.0, cc[1]]); }
			for (const r of M) { addMove(r, b, b + 8, chooseGroove(r, ["low", "mid"], new Set(), r.lastGroove), { label: "head-turn watch" }); setLook(r, b, b + 8, [cc[0], 1.0, cc[1]]); }
			mark(b, b + 8, k % 2 ? "response" : "call", k % 2 ? "range crew answers" : "sink crew calls");
		}
	}
	function partnerPhrase(b0, b1) {
		const done = [];
		for (const [ia, ib] of pairs) {
			const a = R[ia], b = R[ib];
			if (!a || !b || !V.partnerA.length) continue;
			if (a.wake > b0 || b.wake > b0) continue;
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
			const travel = (r, p, start) => {
				const L0 = dist2(r.spot, p);
				if (L0 < 0.005) return 0;
				const path = space.findPath(r.surf, r.spot, p, 0.05);
				if (!path) return -1;
				return path;
			};
			const pathA = travel(a, pa), pathB = travel(b, pb);
			if (pathA === -1 || pathB === -1) { pa = a.spot; pb = b.spot; }
			const go = (r, p, path) => {
				if (!path || !path.length || path === -1) { hold(r, b0 - 1, b1, { mode: "point", p: r === a ? pb : pa }); return; }
				const pl = polyline(path);
				const w = Math.max(2, Math.ceil(pl.length / clipTravelPerBeat(V.walk[0])));
				r.rootSegs.push({ type: "walk", b0: b0 - w, b1: b0, pl, face: { mode: "heading" } });
				addMove(r, b0 - w, b0, V.walk[0], { label: "to partner" });
				hold(r, b0, b1 - w, { mode: "point", p: r === a ? pb : pa }, p);
				const back = polyline(path.slice().reverse());
				r.rootSegs.push({ type: "walk", b0: b1 - w, b1, pl: back, face: { mode: "heading" } });
				addMove(r, b1 - w, b1, V.walk[0], { label: "back home" });
			};
			const wA = Array.isArray(pathA) ? pathA : null, wB = Array.isArray(pathB) ? pathB : null;
			go(a, pa, pa === a.spot ? null : wA);
			go(b, pb, pb === b.spot ? null : wB);
			const end = (r) => r.moves.find((m) => m.label === "back home" && m.b1 === b1) ? b1 - Math.max(2, Math.ceil(dist2(r.spot, r === a ? pa : pb) / clipTravelPerBeat(V.walk[0]))) : b1;
			addMove(a, b0, Math.min(end(a), end(b)), clipA, { label: "PARTNER " + clipA.name.replace(/^dance_partner_/, "").replace(/_a$/, "") });
			addMove(b, b0, Math.min(end(a), end(b)), clipB, { label: "PARTNER " + clipB.name.replace(/^dance_partner_/, "").replace(/_b$/, "") });
			setLook(a, b0, b1, { rat: b.id });
			setLook(b, b0, b1, { rat: a.id });
			done.push(ia, ib);
		}
		partnerDone++;
		if (done.length) mark(b0, b1, "partner", `partners face off (${done.length / 2} pairs)`, done);
	}
	function lookoutGlances(b0, b1) {
		for (const r of list.filter((r) => r.pers.glance)) {
			for (let b = b0 + 4; b + 2 < b1; b += 8) {
				const o = Math.floor(r.rnd() * 3);
				setLook(r, b + o, b + o + 2 + (r.rnd() < 0.4 ? 1 : 0), rain);
			}
			if (V.glance.length) for (let b = b0; b + 16 <= b1; b += 32) addMove(r, b, b + 8, V.glance[0], { label: "glance at the rain" });
		}
	}

	for (let si = 0; si < sections.length; si++) {
		const s = sections[si];
		const len = s.b1 - s.b0;
		lookoutGlances(s.b0, s.b1);
		if (si > 0 && s.tpl !== "break" && s.tpl !== "outro") unisonHit(s.b0, `section hit: ${s.name}`);
		if (s.tpl === "verse") {
			if (!callDone && len >= 48 && partnerDone > 0) { callResponse(s.b0 + 4, s.b0 + 4 + Math.min(32, (len - 12) & ~7)); callDone++; const e = s.b0 + 4 + Math.min(32, (len - 12) & ~7); if (s.b1 - e >= 8) ripple(e, record, "ripple closes the call-and-response"); }
			else if (len >= 40) { partnerPhrase(s.b0 + 16, s.b0 + 32); if (len >= 72) domino(s.b0 + 44, "domino wave of jump hits, left to right"); const hb = bestDownbeat(s.b0 + 60, s.b1 - 4); unisonHit(hb, "unison hit on the hottest downbeat"); }
		} else if (s.tpl === "chorus") {
			// 8 bars of unison, a solo, partners, a ripple
			const u = V.unison[0];
			for (const r of joinedRats()) addMove(r, s.b0 + 4, s.b0 + 20, u, { label: "UNISON " + u.name.replace(/^dance_unison_/, "") });
			mark(s.b0 + 4, s.b0 + 20, "unison", "the whole brigade in unison");
			const u2 = V.unison[1] || u;
			if (len >= 72) {
				const r = pickSoloist(["chef"]);
				solo(r, s.b0 + 24, 16, V.solo[0], "solo spotlight on the crate");
				for (const o of joinedRats()) addMove(o, s.b0 + 44, s.b0 + 52, u2, { label: "UNISON " + u2.name.replace(/^dance_unison_/, "") });
				mark(s.b0 + 44, s.b0 + 52, "unison", "unison after the solo");
				if (len >= 100) partnerPhrase(s.b0 + 60, s.b0 + 76);
				if (len >= 120) ripple(s.b0 + 84, [-1.2, 1, -0.2], "ripple back from the sink");
				if (len >= 140) canon(s.b0 + 96, 32, "canon: the box step rolls sink → middle → range");
				if (len >= 150) domino(s.b0 + 130, "domino wave back, right to left", -1);
				const hb = bestDownbeat(s.b1 - 24, s.b1 - 4);
				unisonHit(hb, "unison hit");
			}
		} else if (s.tpl === "break") {
			if (len >= 48) {
				const r = pickSoloist(["reader"]);
				const sb = s.b0 + 16;
				const c = V.solo.find((c) => (c.personality || []).some((t) => r.pers.tags.includes(t))) || V.solo[V.solo.length - 1];
				solo(r, sb, 16, c, "surprise solo from the old head chef");
			}
			if (len >= 72) unisonSway(s.b0 + 40, 24, "half-time: everyone sways together");
			if (len >= 72) ripple(s.b1 - 16, [0.5, 1, -0.4], "slow ripple out of the break");
		} else if (s.tpl === "build") {
			// short build: wild rats bounce, everyone faces front; the last bar is a hit
			const hot = V.grooves.filter((c) => c.energy === "high");
			for (const r of joinedRats()) if (hot.length && r.pers.tags.includes("wild")) addMove(r, s.b0 + 4, s.b1, hot[0], { label: "build bounce" });
			mark(s.b0, s.b1, "build", "build: energy climbs");
		} else if (s.tpl === "peak" && !congaDone) {
			congaDone = true;
			if (!congaLoop(s)) conga(s);
		} else if (s.tpl === "outro") {
			const bow = V.transition.find((c) => /bow/.test(c.name));
			if (bow) { const b = s.b1 - 8; for (const r of joinedRats()) { addMove(r, b, b + bow.beats, bow, { label: "BOW" }); hold(r, b - 2, nBeats + PAD, { mode: "point", p: [camera[0], camera[2]] }); } mark(b, b + bow.beats, "unison", "final bow to camera"); }
			ripple(s.b0 + 8, [0.2, 1, -0.3], "last ripple");
		}
	}

	// ---------------------------------------------------------------- the conga line
	// Racetrack version: find a two-lane corridor along the counter front, gather the line on the
	// front lane during the build, run one lap on the peak's downbeat, stop as a kick line, go home.
	function findRacetrack(counter) {
		const z1 = counter.z[1] - 0.045, z2 = z1 - 0.082, zm = (z1 + z2) / 2, rad = (z1 - z2) / 2;
		const ok = (x) => space.clearance(counter, x, z1) >= 0.044 && space.clearance(counter, x, z2) >= 0.04 && space.clearance(counter, x, zm) >= 0.04;
		const runs = [];
		let a = null;
		for (let x = counter.x[0]; x <= counter.x[1] + 1e-9; x += 0.01) {
			if (ok(x)) { if (a === null) a = x; }
			else if (a !== null) { runs.push([a, x - 0.01]); a = null; }
		}
		if (a !== null) runs.push([a, counter.x[1]]);
		runs.sort((p, q) => q[1] - q[0] - (p[1] - p[0]));
		for (const [ra, rb] of runs) {
			// U-turn semicircles bulge out by `rad` beyond the lane ends
			const xa = ra + rad, xb = rb - rad;
			if (xb - xa < 0.6) continue;
			const pts = [];
			const N = 10;
			pts.push([xa, z1]);
			pts.push([xb, z1]);
			for (let k = 1; k < N; k++) { const t = Math.PI / 2 - (k / N) * Math.PI; pts.push([xb + Math.cos(t) * rad, zm + Math.sin(t) * rad]); }
			pts.push([xb, z2]);
			pts.push([xa, z2]);
			for (let k = 1; k < N; k++) { const t = -Math.PI / 2 - (k / N) * Math.PI; pts.push([xa + Math.cos(t) * rad, zm + Math.sin(t) * rad]); }
			pts.push([xa, z1]);
			if (pts.every((p) => space.clearance(counter, p[0], p[1]) >= 0.038)) return { pts, xa, xb, z1, z2, frontLen: xb - xa };
		}
		return null;
	}
	function congaLoop(s) {
		const counter = space.surfaces.find((x) => x.kind === "floor");
		if (!counter) return false;
		const rt = findRacetrack(counter);
		if (!rt) return false;
		const step = V.conga[0];
		const loop = polyline(rt.pts);
		const Lp = loop.length;
		const gap = Math.max(0.08, step.space * 2 + 0.01);
		const cap = Math.floor((Lp * 0.48) / gap);
		const near = (r) => { let d = 1e9; for (let u = 0; u < Lp; u += 0.01) { const q = along(loop, u); d = Math.min(d, dist2(q, r.spot)); } return d; };
		const floorRats = list.filter((r) => r.floor && r.surf === counter);
		for (const r of floorRats) r.loopDist = near(r);
		const mandatory = floorRats.filter((r) => r.loopDist < 0.1);
		const optional = floorRats.filter((r) => r.loopDist >= 0.1).sort((a, b) => a.loopDist - b.loopDist);
		let members = [...mandatory, ...optional.filter((r) => { const q = along(loop, rt.frontLen / 2); return space.findPath(counter, r.spot, [q[0], q[1]], 0.046); })].slice(0, Math.max(cap, mandatory.length));
		if (members.length > cap) return false;
		// slots: head at the right end of the front lane, the line trails back along the loop
		const sHead = rt.frontLen; // loop starts at (xa, z1) and runs +x along the front lane
		members.sort((a, b) => b.spot[0] - a.spot[0] || b.spot[1] - a.spot[1]);
		const wpb = clipTravelPerBeat(V.walk[0]) * 1.35; // a brisk walk to get in line
		const start = s.b0 + 4; // the line takes off on the bar after the peak hit
		const lapBeats = Math.round(Lp / clipTravelPerBeat(step) / 4) * 4; // whole bars
		const ramp = 2;
		const stop = start + lapBeats + ramp; // one lap: the formation ends where it started
		const vEff = Lp / (lapBeats);
		const kickBeats = 8;
		const gather0 = Math.max(s.b0 - 28, (sections[s.index - 1]?.b0 ?? s.b0 - 24) + 2);
		const plan = [];
		const sAt = (k) => (((sHead - k * gap) % Lp) + Lp) % Lp;
		const others = list.filter((r) => !members.includes(r));
		// gather paths (A* around props and the rats that stay put), longest walks leave first
		const statics = others.filter((o) => o.surf === counter).map((o) => [o.spot[0], o.spot[1], 0.1]);
		// members must be able to reach the loop at all (props can box a station in)
		members = members.filter((r) => { const q = along(loop, sHead); return r.loopDist < 0.1 || space.findPath(counter, r.spot, [q[0], q[1]], 0.046); });
		members.forEach((r, k) => {
			const q = along(loop, sAt(k));
			const path = space.findPath(counter, r.spot, [q[0], q[1]], 0.046, statics) || space.findPath(counter, r.spot, [q[0], q[1]], 0.046);
			plan.push({ r, k, s0: sAt(k), q, pl: polyline(path || [r.spot, [q[0], q[1]]]), ok: !!path });
		});
		// --- walk scheduler: "line → home" walks (gather is the same problem in reversed time) ---
		// Each walker stands at its line point until it departs, walks its path, then stands at home.
		// Departures are chosen greedily (in priority order) as the first beat with no conflicts.
		const lineAvoid = (p) => plan.filter((o) => o !== p).map((o) => [o.q[0], o.q[1], 0.08]);
		const homeAvoid = (p) => plan.filter((o) => o !== p).map((o) => [o.r.spot[0], o.r.spot[1], 0.04 + Math.min(0.062, o.r.free) + 0.004]);
		for (const p of plan) {
			// step out of (into) the line sideways, toward the inside of the racetrack, then A*
			const qa = [p.q[0] + Math.cos(p.q[2]) * 0.045, p.q[1] - Math.sin(p.q[2]) * 0.045];
			const lav = lineAvoid(p).map(([x, z]) => [x, z, 0.084]);
			const sub = space.findPath(counter, qa, p.r.spot, 0.042, [...statics, ...lav, ...homeAvoid(p)]) || space.findPath(counter, qa, p.r.spot, 0.042, [...statics, ...lav]);
			const path = sub ? [[p.q[0], p.q[1]], ...sub] : p.pl.pts.slice().reverse();
			p.home = polyline(path);
			p.w = Math.max(3, Math.ceil(p.home.length / wpb));
		}
		const walkPos = (pl, u) => { const q = along(pl, smooth(u) * pl.length); return [q[0], q[1]]; };
		function cost(p, h) {
			let bad = 0;
			for (let tt = h - 1; tt <= h + p.w + 2; tt += 0.25) {
				const me = tt < h ? [p.q[0], p.q[1]] : tt < h + p.w ? walkPos(p.home, (tt - h) / p.w) : p.r.spot;
				const meNeed = tt < h ? 0.036 : tt < h + p.w ? 0.04 : Math.min(0.062, p.r.free);
				for (const o of plan) {
					if (o === p) continue;
					let op, need;
					if (o.dep === undefined || tt < o.dep) { op = [o.q[0], o.q[1]]; need = meNeed + 0.036; }
					else if (tt < o.dep + o.w) { op = walkPos(o.home, (tt - o.dep) / o.w); need = meNeed + 0.04; }
					else { op = o.r.spot; need = meNeed + Math.min(0.062, o.r.free); }
					const d = dist2(me, op);
					if (d < need + 0.004) bad += need + 0.004 - d;
				}
				for (const st of statics) { const d = dist2(me, st) - 0.104; if (d < 0) bad -= d; }
			}
			return bad;
		}
		function schedule(order, earliest, latest) {
			for (let pass = 0; pass < 5; pass++) {
				let total = 0;
				for (const p of order) {
					const keep = p.dep;
					p.dep = undefined;
					let best = keep ?? earliest(p), bestBad = keep !== undefined ? cost(p, keep) : 1e9;
					for (let h = earliest(p); h <= latest(p); h += 1) {
						const bad = cost(p, h);
						if (bad < bestBad - 1e-9 || (bad === bestBad && pass === 0 && h < best)) { bestBad = bad; best = h; }
						if (bad === 0 && pass === 0) break;
					}
					p.dep = best;
					p.bad = bestBad;
					total += bestBad;
				}
				if (total === 0) break;
			}
		}
		// home walks after the kick line: tail of the line (k high) leaves first
		const homeStart = stop + kickBeats;
		schedule(plan.slice().sort((a, b) => b.k - a.k), () => homeStart, () => homeStart + 24);
		const homeDep = new Map(plan.map((p) => [p, p.dep]));
		// gather: reversed time τ = start - 2 - β; "departing" in τ = arriving in β
		for (const p of plan) p.dep = undefined;
		schedule(plan.slice().sort((a, b) => a.k - b.k), () => 0, (p) => Math.max(0, start - 2 - gather0 - p.w));
		for (const p of plan) { p.g1 = start - 2 - p.dep; p.g0 = p.g1 - p.w; p.hd = homeDep.get(p); if (opts.debug) console.log("gather", p.r.id, p.k, "dep", p.dep, "w", p.w, "bad", p.bad.toFixed(3), "g0", p.g0); }
		for (const p of plan) {
			const { r, k } = p;
			const gpl = polyline(p.home.pts.slice().reverse());
			r.rootSegs.push({ type: "walk", b0: p.g0, b1: p.g1, pl: gpl, face: { mode: "heading" } });
			addMove(r, p.g0, p.g1, V.walk[0], { label: "line up for the conga" });
			hold(r, p.g1, start, { mode: "yaw", yaw: Math.PI / 2 }, p.q);
			addMove(r, p.g1, start, V.line[0], { label: "in line, ready" });
			r.rootSegs.push({ type: "loop", b0: start, b1: stop + kickBeats, s0: p.s0, start, stop, ramp, v: vEff, loop });
			addMove(r, start, stop, step, { label: "CONGA", anchor: start });
			addMove(r, stop, stop + kickBeats, V.kick[0], { label: "KICK LINE" });
			setLook(r, p.g0, start, k > 0 ? { rat: plan[k - 1].r.id } : camera);
			setLook(r, start, stop, k > 0 ? { rat: plan[k - 1].r.id } : [p.q[0] + 0.6, 1.0, p.q[1]]);
			setLook(r, stop, stop + kickBeats, camera);
			const h0 = p.hd;
			r.rootSegs.push({ type: "hold", b0: stop + kickBeats, b1: h0, x: p.q[0], z: p.q[1], face: { mode: "yaw", yaw: 0 } });
			if (h0 > stop + kickBeats) addMove(r, stop + kickBeats, h0, V.line[0], { label: "waiting to leave the line" });
			r.rootSegs.push({ type: "walk", b0: h0, b1: h0 + p.w, pl: p.home, face: { mode: "heading" } });
			addMove(r, h0, h0 + p.w, V.walk[0], { label: "back home" });
			r.congaHome = h0 + p.w;
			r.events.push({ b: start, type: "conga" });
		}
		for (const r of others) {
			const w = V.watch.length > 1 && !r.pers.tags.includes("polite") ? V.watch[1] : V.watch[0];
			addMove(r, start, stop, w, { label: "cheer the conga" });
			setLook(r, start, stop, { conga: true });
			addMove(r, stop, stop + kickBeats, V.hit[0], { label: "KICK LINE" });
		}
		congaInfo = { mode: "loop", route: loop, path: rt.pts, v: vEff, gap, start, stop, ramp, Lp, sHead, gather0: Math.min(...plan.map((p) => p.g0)), slots: plan.map((p) => ({ id: p.r.id, k: p.k, s0: p.s0, J: start })) };
		mark(congaInfo.gather0, start, "gather", `${plan.length} rats line up along the counter front`, plan.map((p) => p.r.id));
		mark(start, stop, "conga", `CONGA LINE: ${plan.length} rats, one lap of the counter front`, plan.map((p) => p.r.id));
		mark(stop, stop + kickBeats, "unison", "conga stops: kick line to camera");
		const back = Math.max(...plan.map((p) => p.r.congaHome));
		const fb = Math.ceil((back - prep.dbPhase) / 4) * 4 + prep.dbPhase + 4;
		if (fb + 8 <= s.b1) {
			const sp = V.unison.find((c) => c.turn) || V.unison[0];
			for (const r of joinedRats()) addMove(r, fb, fb + 8, sp, { label: "UNISON " + sp.name.replace(/^dance_unison_/, "") });
			mark(fb, fb + 8, "unison", "everyone home: unison spin");
		}
		return true;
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
	for (const r of list) {
		r.rootSegs.sort((a, b) => a.b0 - b.b0);
		const tr = new Float32Array(nS * 4);
		let yaw = r.lay.yaw;
		for (let i = 0; i < nS; i++) {
			const b = i / RES - PAD;
			// latest-starting segment that covers b wins
			let seg = null;
			for (const g of r.rootSegs) if (b >= g.b0 && b < g.b1) seg = g;
			let x = r.spot[0], z = r.spot[1], ty = yaw, rate = 0.9;
			if (seg) {
				if (seg.type === "hold") { x = seg.x; z = seg.z; ty = faceYaw(seg.face, [x, z], yaw); }
				else if (seg.type === "walk") {
					const f = smooth((b - seg.b0) / (seg.b1 - seg.b0));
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
					ty = b < seg.stop ? q[2] : 0; rate = 1.4;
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
			// yaw slew (deterministic, precomputed forward in time)
			const dYaw = wrap(ty - yaw), maxStep = rate * (Math.PI / 2) / RES;
			yaw = wrap(yaw + Math.max(-maxStep, Math.min(maxStep, dYaw * 0.45)));
			tr[i * 4] = x; tr[i * 4 + 1] = z; tr[i * 4 + 2] = yaw; tr[i * 4 + 3] = yOf(r, x, z);
		}
		r.track = tr;
	}
	function faceYaw(face, p, cur) {
		if (!face) return cur;
		if (face.mode === "yaw") return face.yaw;
		if (face.mode === "point") return yawTo(p, face.p);
		return cur;
	}

	// joined: before drop 0, ramps as scheduled
	for (const r of list) r.joined.sort((a, b) => a.b0 - b.b0);
	timeline.sort((a, b) => a.b0 - b.b0);
	return { prep, rats: R, ids, timeline, sections, conga: congaInfo, space, vocab: V, nS, PAD, RES, landmarks: { record, rain, camera } };
}
