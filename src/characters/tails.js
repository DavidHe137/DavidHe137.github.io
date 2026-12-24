// Where the tail of a rat that stays somewhere lies. The planner knows, before anything is drawn, who stands where, for how
// long, and what is about: so the lane behind a standing rat is found the way a walk is found, once for each stay, and the rig
// (rig.js, setTailWay) draws the tail into it. A tail that is only pushed about by what it runs into folds at a sharp corner
// where there is no room for it (between a rump and a chopping board), and stands out stiffly, or kinks, over an edge.
//
//   planTails(cx) -> way(id, t): {p, yaw, line: [[x, y, z], ...] every `seg` metres from just behind the rump} or null (it walks)
//
// A lane never bends more than BENDS allows at one joint, keeps CLEAR of what stands there and off other rats, runs over no
// edge if it need not (and over it in an arc if it must), and does not cross the lane of a neighbour that was there first.
import * as THREE from "three";

const DEG = Math.PI / 180;
const N = 15, WIDTH = 28, BENDS = [0, -7, 7, -14, 14, -21, 21, -27, 27].map((d) => d * DEG), PITCH = 27 * DEG, STEEP = 76 * DEG, CLEAR = 0.012;
const START = -0.071; // the second joint of the tail, behind the root of a rat of size 1

// cx: {ids, SEG, segAt(id, t), poseOf(seg, t) -> {p, yaw}, scaleOf(id), postureOf(clip), ground(x, z, y, reach), solidAbove(x, z, y0, y1),
//      standing(t0, t1) -> [{id, x, z, y0, y1, r | radiusAt(y) | {s, c, hx, hz}, flat}]}
export function planTails(cx) {
	const { ids, SEG, segAt, poseOf, scaleOf, postureOf, ground, solidAbove, standing, kept } = cx;
	const stays = {}; // rat -> [{t0, t1, p, yaw, up, line}]
	const swing = (a, b) => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b)));

	function staysOf(id) {
		if (stays[id]) return stays[id];
		const out = []; let s = null;
		for (const g of SEG[id]) {
			const { p, yaw } = poseOf(g, (g.t0 + g.t1) / 2), ends = g.kind !== "walk" && g.kind !== "hop" && [g.t0, g.t1 - 1e-3].map((t) => poseOf(g, t));
			if (!ends || ends.some((e) => e.p.distanceTo(p) > 0.006 || swing(e.yaw, yaw) > 0.09)) { s = null; continue; }
			const up = postureOf(g.clip) === "reared";
			if (s && s.p.distanceTo(p) < 0.006 && swing(s.yaw, yaw) < 0.09) { s.t1 = g.t1; s.up ||= up; } else out.push((s = { t0: g.t0, t1: g.t1, p: p.clone(), yaw, up, i: out.length }));
		}
		return (stays[id] = out);
	}
	const stayAt = (id, t) => { const L = staysOf(id); let lo = 0, hi = L.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (L[m].t0 <= t) lo = m; else hi = m - 1; } return L[lo] && t >= L[lo].t0 - 1e-6 && t < L[lo].t1 + 1e-6 ? L[lo] : null; };

	// how far (x, z) at height y is from the side of a thing; Infinity over or under it
	const off = (o, x, y, z) => {
		if (y > o.y1 + 0.002 || y < o.y0 - 0.006) return Infinity;
		if (o.c != null) { const X = x - o.x, Z = z - o.z, u = Math.abs(X * o.c - Z * o.s) - o.hx, v = Math.abs(X * o.s + Z * o.c) - o.hz; return u > 0 || v > 0 ? Math.hypot(Math.max(u, 0), Math.max(v, 0)) : Math.max(u, v); }
		return Math.hypot(x - o.x, z - o.z) - (o.radiusAt ? o.radiusAt(y - o.y0) : o.r);
	};
	const toCap = (q, x, z) => { const u = Math.max(0, Math.min(1, ((x - q.ax) * q.dx + (z - q.az) * q.dz) / (q.dx * q.dx + q.dz * q.dz || 1))); return Math.hypot(x - q.ax - q.dx * u, z - q.az - q.dz * u) - q.r; };
	const capOf = (p, yaw, up, k) => { const b = (up ? -0.045 : -0.062) * k, f = (up ? 0.03 : 0.066) * k, s = Math.sin(yaw), c = Math.cos(yaw); return { ax: p.x + s * b, az: p.z + c * b, dx: s * (f - b), dz: c * (f - b), r: 0.033 * k, y: p.y }; };

	function lane(id, S) {
		const k = scaleOf(id), seg = 0.0099 * k, floor = S.p.y - 0.15, long = S.t1 - S.t0;
		const near = (p, r = 0.3) => Math.abs(p.x - S.p.x) < r && Math.abs(p.z - S.p.z) < r;
		const O = standing(S.t0, S.t1).filter((o) => near(o, 0.42) && o.y1 > floor && o.y0 < S.p.y + 0.05);
		const own = capOf(S.p, S.yaw, true, k); own.r = 0.03 * k;
		const rats = [], tails = [];
		for (const q of ids) if (q !== id) {
			const seen = [];
			const step = Math.max(0.4, long / 60);
			for (let t = S.t0 + 0.05; t < S.t1; t += step) {
				const g = SEG[q][segAt(q, t)], w = poseOf(g, t); if (!near(w.p) || Math.abs(w.p.y - S.p.y) > 0.1) continue;
				const e = seen.find((s) => s.p.distanceTo(w.p) < 0.012 && swing(s.yaw, w.yaw) < 0.2), still = g.kind !== "walk" && g.kind !== "hop";
				if (e) e.n += 1; else seen.push({ p: w.p.clone(), yaw: w.yaw, n: 1, base: still ? 0.3 : 0.7, up: postureOf(g.clip) === "reared" });
			}
			for (const s of seen) rats.push({ ...capOf(s.p, s.yaw, s.up, scaleOf(q)), w: Math.min(1, s.base + (s.n * step) / Math.min(4, long)) });
			if (ids.indexOf(q) < ids.indexOf(id)) for (const s of staysOf(q)) if (Math.min(s.t1, S.t1) - Math.max(s.t0, S.t0) > 0.3 && near(s.p, 0.36) && Math.abs(s.p.y - S.p.y) < 0.12) tails.push({ line: lineOf(q, s), w: Math.min(1, 0.3 + (Math.min(s.t1, S.t1) - Math.max(s.t0, S.t0)) / Math.min(4, long)) });
		}
		const L = staysOf(id), was = S.i && L[S.i - 1], keep = was && S.t0 - was.t1 < 1.2 && was.p.distanceTo(S.p) < 0.06 && swing(was.yaw, S.yaw) < 0.5 ? lineOf(id, was) : null;

		const price = (x, y, z, i, gy) => {
			let c = 0; const r = (0.0052 - 0.0036 * i / N) * k;
			for (const o of O) {
				if (o.radiusAt && y < o.y1 && y > o.y0 - 0.006) { const R = o.radiusAt(o.y1 - o.y0), m = Math.hypot(x - o.x, z - o.z) - R - r; if (m < 0.006 && R - o.radiusAt(y - o.y0) < 0.06) c += m < 0 ? 5 : 2; } // (under the rim of a bowl it would be caught there as soon as it stirs)
				const d = off(o, x, y, z); if (d > CLEAR + r) continue;
				if (o.flat) { if (d < r) c += 3; continue; } // (it can lie across a spoon, but need not)
				const m = d - r; c += m < 0.002 ? 30 + 2000 * (0.002 - m) : 3 * ((CLEAR - m) / CLEAR) ** 2;
			}
			for (const q of rats) { if (Math.abs(q.y - y) > 0.1) continue; const m = toCap(q, x, z) - r; if (m < CLEAR) c += q.w * (m < 0.001 ? 14 + 400 * (0.001 - m) : 3 * ((CLEAR - m) / CLEAR) ** 2); }
			if (i > 2) { const m = toCap(own, x, z) - r; if (m < 0.004) c += 5 + 300 * (0.004 - m); }
			for (const T of tails) { let d = 1; for (let j = 0; j < T.line.length; j++) { const p = T.line[j]; if (Math.abs(p[1] - y) < 0.03) d = Math.min(d, Math.hypot(p[0] - x, p[2] - z)); } if (d < 0.02) c += T.w * (d < 0.009 ? 5 : 1.5 * ((0.02 - d) / 0.011) ** 2); }
			if (solidAbove(x, z, y + 0.004, y + 0.03)) c += 40;
			for (const [a, b] of [[0.009, 0], [-0.009, 0], [0, 0.009], [0, -0.009]]) { // what the room itself has beside it: a wall, an edge
				if (solidAbove(x + a, z + b, y + 0.004, y + 0.03)) c += 2.5;
				else if (Math.abs(y - gy) < 0.002) { const g = ground(x + a, z + b, y, 0.006); if (g < gy - 0.012) c += g < gy - 0.2 ? 3 : 0.5; }
			}
			if (keep) { let d = 0.03; for (const p of keep) d = Math.min(d, Math.hypot(p[0] - x, p[1] - y, p[2] - z)); c += 0.5 * (d / 0.03) ** 2; }
			return c;
		};
		const s0 = Math.sin(S.yaw), c0 = Math.cos(S.yaw), lie = 0.0036 * k, x0 = S.p.x + s0 * START * k, z0 = S.p.z + c0 * START * k;
		const side = ids.indexOf(id) % 2 ? 1 : -1; // (left to itself it lies in an easy curve to one side)
		let beam = [{ x: x0, y: S.p.y + lie, z: z0, h: S.yaw + Math.PI, turn: 0, pitch: 0, cost: 0, up: null }];
		for (let i = 1; i <= N; i++) {
			const next = [];
			for (const b of beam) for (const d of BENDS) {
				if (i === 1 && Math.abs(d) > 0.3) continue;
				const h = b.h + d, sx = Math.sin(h), sz = Math.cos(h);
				// down over an edge in an arc, and flat again before it is on the floor
				let y = b.y, pitch = 0, x = b.x + sx * seg, z = b.z + sz * seg, g = ground(x, z, b.y, 0.008);
				if (g < floor || !g) continue;
				if (b.y - g > lie + 0.002) {
					const R = seg / PITCH;
					for (const turn of [1, 0.5, 0, -0.5, -1]) { const a = Math.max(0, Math.min(STEEP, b.pitch + turn * PITCH)), Y = b.y - seg * Math.sin(a); if (Y - g - lie >= R * (1 - Math.cos(a)) * 0.9 || turn === -1) { pitch = a; y = Math.max(g + lie, Y); break; } }
					x = b.x + sx * seg * Math.cos(pitch); z = b.z + sz * seg * Math.cos(pitch); g = ground(x, z, b.y, 0.008); if (g < floor || !g) continue; y = Math.max(y, g + lie);
				} else y = g + lie;
				let cost = b.cost + 2.2 * (d / BENDS[8]) ** 2 + 1.2 * ((d - b.turn) / BENDS[8]) ** 2 + price(x, y, z, i, g) + (i < 9 ? 0.05 : 0.02) * Math.abs(d - side * 9 * DEG) / DEG / 9;
				if (y < S.p.y - 0.006) cost += 0.8; // (rather on what the rat itself stands on)
				if (y > b.y + 0.003) cost += 4; // (up over something)
				next.push({ x, y, z, h, turn: d, pitch, cost, up: b });
			}
			if (!next.length) break;
			next.sort((a, b) => a.cost - b.cost);
			beam = []; const cells = new Set(); // (the best of each little neighbourhood, or all of them would be one lane)
			for (const n of next) { const c = `${Math.round(n.x / 0.006)},${Math.round(n.z / 0.006)},${Math.round(n.h / 0.3)}`; if (cells.has(c)) continue; cells.add(c); beam.push(n); if (beam.length >= WIDTH) break; }
		}
		const line = []; S.cost = beam[0].cost; for (let b = beam[0]; b; b = b.up) line.unshift([b.x, b.y, b.z]);
		return line;
	}
	const keyOf = (id, S) => `${id}@${S.t0.toFixed(1)}`;
	// (found once and kept beside the ways, content/scene/stage.ways.json: millimetres, each point from the one before)
	const recall = (id, S) => { const K = kept?.[keyOf(id, S)]; if (!K || Math.abs(K[0] / 1000 - S.p.x) > 0.15 || Math.abs(K[2] / 1000 - S.p.z) > 0.15) return null; const out = [], q = [0, 0, 0]; for (let i = 0; i < K.length; i += 3) { for (let j = 0; j < 3; j++) q[j] += K[i + j]; out.push(q.map((v) => v / 1000)); } S.cost = 0; return out; };
	const lineOf = (id, S) => (S.line ||= recall(id, S) || lane(id, S));
	const keep = () => { const out = {}; for (const id of ids) for (const S of staysOf(id)) if (S.t1 - S.t0 >= 0.25) { const q = [0, 0, 0]; out[keyOf(id, S)] = lineOf(id, S).flatMap((p) => p.map((v, j) => { const d = Math.round(v * 1000) - q[j]; q[j] += d; return d; })); } return out; };
	return { keep, segsOf: (id) => SEG[id], segAt, at(id, t) { const S = stayAt(id, t); if (!S || S.t1 - S.t0 < 0.25) return null; lineOf(id, S); return S; }, staysOf, lineOf };
}
