// The stage compiler: content/scene/stage.json -> rat segments and object intervals (played by director.js).
//
// It never moves anything away from where the script put it, and the script cannot say where a rat stands to work:
//   * WHERE A RAT WORKS comes from the clip. Every working clip records where its bowl, board, wok or partner is
//     relative to the rat (rat_anims.glb meta), so {do, on: <thing>, face} has exactly one answer.
//   * A THING is always one of: resting in a slot, inside a container, in somebody's paws, or rolling/sliding on the
//     counter in front of a rat. It falls (`drop`) at most DROP_MAX from the paws that let go of it.
//   * A WALK goes round what stands on the counter and round whoever stands there, and does not set off until the
//     way is free of everybody who moves. If it never is, that is an error, not a squeeze.
// What cannot be done is collected in `problems` (tools/check_stage.mjs fails on any).
import * as THREE from "three";

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const UP = V(0, 1, 0), DEG = Math.PI / 180;
export const BODY = { r: 0.034, nose: 0.062, up: 0.016, rump: -0.07 }; // a rat on the counter, as a capsule along its heading (`up`: how far it comes forward when it sits or stands on its hind legs)
const DROP_MAX = 0.16;
const STILL = /^(fours_idle|idle|reared_idle|idle_breathe)$/;

// where a working clip has its thing, in the rat's root space: [left, forward]
// how a rat holds a thing in both paws: straight in front of its chest. The same frame is used to stand in front of it
// (so it is lifted straight up; `push`: too big to carry, it stays on the counter and is pushed), to carry it, and to hand it over (two rats two frames apart: it does not move at all)
export function holdOf(box, own = {}, tool = false) {
	if (tool) return { r: 0.008, h: 0.014, rim: false, tool: true, z: own.holdZ ?? 0.047, y: 0.064 }; // upright before the chest, both paws on the shaft
	const r = Math.max(0.004, (box.max.z - box.min.z) / 2), h = box.max.y - box.min.y, flat = h < 0.75 * r * 2 || own.rim; // a dish or bowl is held by its rim, a ball by its middle
	return { r, h, rim: flat, push: !!own.push, z: (own.holdZ ?? 0.022) + r, y: own.push ? 0 : flat ? (own.holdY ?? 0.078) - h : 0.064 - h / 2 };
}

export function stationOf(m) {
	const b = m?.bowl || null, s = m?.station || null;
	if (b?.center) return [b.center[0], -b.center[1]];
	if (b?.fwd) return [0, b.fwd];
	if (m?.board?.bunch) return [-0.125, 0.11]; // across in front of it, the root end just past the knife, the leaves away to its right
	if (m?.potStation?.fwd) return [0, m.potStation.fwd];
	if (m?.wok) return [0, m.wok.fwd ?? m.wok.center[0]];
	if (s?.tomato) return [s.tomato[0], -s.tomato[1]];
	if (s?.potDist) return [-Math.sin(-s.potHeading * DEG) * s.potDist, Math.cos(s.potHeading * DEG) * s.potDist];
	if (s?.center) return [s.center[0], -s.center[1]];
	if (m?.pot?.center) return [m.pot.center[0], -m.pot.center[1]];
	return null;
}

// distance between two segments in the plane
function segSeg(ax, az, bx, bz, cx, cz, dx, dz) {
	const pt = (px, pz, qx, qz, rx, rz) => { const ex = rx - qx, ez = rz - qz, l = ex * ex + ez * ez, u = l > 1e-12 ? Math.max(0, Math.min(1, ((px - qx) * ex + (pz - qz) * ez) / l)) : 0; return Math.hypot(px - qx - ex * u, pz - qz - ez * u); };
	const o = (px, pz, qx, qz, rx, rz) => Math.sign((qx - px) * (rz - pz) - (qz - pz) * (rx - px));
	if (o(ax, az, bx, bz, cx, cz) !== o(ax, az, bx, bz, dx, dz) && o(cx, cz, dx, dz, ax, az) !== o(cx, cz, dx, dz, bx, bz)) return 0;
	return Math.min(pt(ax, az, cx, cz, dx, dz), pt(bx, bz, cx, cz, dx, dz), pt(cx, cz, ax, az, bx, bz), pt(dx, dz, ax, az, bx, bz));
}

export function compileStage(cx) {
	const { holdFrame, cfg, ids, R_, rs, SEG, OBJ, OST, LOOK, CREW, FILLS, DRIVES, CYCLE, objects, meta, place, ground, onLevel, solidAbove, hasClip, clipLen, postureOf, act, walkLeg, addSeg, objPush, ivAt, objPosAt, evTime, idleClip, lookTarget, rigs, ratObjects, sizeOf, toolAt, lieFlat, isTool, setSrc } = cx;
	const problems = [], trace = []; // cfg.trace: a step ("task#n") whose search for a way is written down
	for (const k in objects) if (cfg.places?.[k]) problems.push(`'${k}' is the name of a place and of a thing`);
	let SRC = "";
	const bad = (msg) => { problems.push(`${SRC}: ${msg}`); };
	for (const c of cfg.clashes || []) problems.push(`names: ${c}`);
	const at2 = (n) => place(n);
	const posOf = (what, t) => (typeof what !== "string" ? V(what[0], what[1], what[2]) : objects[what] ? objPosAt(what, t) : place(what).p.clone());
	const rot = (l, f, yaw) => V(l, 0, f).applyAxisAngle(UP, yaw);
	const slotAt = (k, slot, t) => posOf(k, t).add(V(...(slot || [0, 0, 0])).applyAxisAngle(UP, ivAt(k, t).yaw || 0)); // a slot turns with what it is in

	// ---------- who and what is in the way ----------
	const segAt = (id, t) => { const L = SEG[id]; for (let i = L.length - 1; i >= 0; i--) if (L[i].t0 <= t + 1e-9) return L[i]; return null; };
	const poseAt = (id, t) => { // where a rat is at t, as far as it has been planned; after that it stays put
		const s = segAt(id, t);
		if (!s || t > rs[id].t) return { p: rs[id].p, yaw: rs[id].yaw, y: rs[id].p.y, nose: rs[id].posture === "reared" ? BODY.up : BODY.nose };
		const p = s.pos ? s.pos(Math.min(t, s.t1)) : s.kind === "hop" ? s.from.clone().lerp(s.to, Math.min(1, Math.max(0, (t - s.t0) / (s.t1 - s.t0)))) : s.p;
		return { p, yaw: typeof s.yaw === "function" ? s.yaw(Math.min(t, s.t1)) : s.yaw ?? 0, nose: s.clip !== "settle" && s.clip !== "rear_up" && postureOf(s.clip) === "reared" ? BODY.up : BODY.nose };
	};
	const cap = (q) => { const s = Math.sin(q.yaw), c = Math.cos(q.yaw); const n = q.nose ?? BODY.nose; return [q.p.x + s * BODY.rump, q.p.z + c * BODY.rump, q.p.x + s * n, q.p.z + c * n]; };
	const armful = (id, t) => { const c = CREW.find((x) => x.sides && x.rat === id && t >= x.t0 && t < x.t1); if (!c) return null; const H = holdFrame(c.tool); return isTool(c.tool) ? { ...H, r: 0.045, h: 0.03, y: 0.05 } : H; };
	const load = (q, H) => [q.p.x + Math.sin(q.yaw) * H.z, q.p.z + Math.cos(q.yaw) * H.z];
	// a, b: poses; Ha, Hb: what each has in its arms (a disc in front of its chest)
	const gapRats = (a, b, Ha = null, Hb = null) => {
		if (Math.abs(a.p.y - b.p.y) > 0.13) return 1;
		let d = segSeg(...cap(a), ...cap(b)) - 2 * BODY.r;
		if (Ha) { const l = load(a, Ha); d = Math.min(d, segSeg(...l, ...l, ...cap(b)) - Ha.r - BODY.r); }
		if (Hb) { const l = load(b, Hb); d = Math.min(d, segSeg(...l, ...l, ...cap(a)) - Hb.r - BODY.r); }
		if (Ha && Hb) { const l = load(a, Ha), m = load(b, Hb); d = Math.min(d, Math.hypot(l[0] - m[0], l[1] - m[1]) - Ha.r - Hb.r); }
		return d;
	};
	// things lying or standing at height y at time t: [cx, cz, half x, half z, yaw, id]
	const boxes = {};
	const boxOf = (k) => (boxes[k] ||= (() => { const b = sizeOf(k); return b.isEmpty() ? new THREE.Box3(V(-0.022, 0, -0.022), V(0.022, 0.03, 0.022)) : b; })()); // (what is not there yet, like half an eggshell: the size of one)
	function things(t, y, skip = []) {
		const out = [];
		for (const k in objects) {
			if (skip.includes(k) || objects[k].ghost) continue;
			const iv = ivAt(k, t);
			if (iv.mode !== "at") continue;
			let st = OST[k]?.[0]?.state; for (const e of OST[k] || []) if (e.t <= t) st = e.state;
			if (st === "gone") continue;
			const b = boxOf(k); if (!b) continue;
			const p = iv.p, tool = isTool(k);
			const sc = objects[k].type === "scallion", h = sc ? b.max.z - b.min.z : tool ? b.max.x - b.min.x : b.max.y - b.min.y; // (as director.js lays them: layFlat)
			if (p.y + h < y + 0.012 || p.y > y + 0.12) continue;
			// a tool lies along its yaw (its +Y), anything else stands
			const [a0, a1, c0, c1] = sc ? [b.min.x, b.max.x, b.min.y, b.max.y] : tool ? [b.min.y, b.max.y, b.min.z, b.max.z] : [b.min.z, b.max.z, b.min.x, b.max.x];
			const yaw = iv.yaw || 0, m = rot((c0 + c1) / 2, (a0 + a1) / 2, yaw), round = !tool && Math.abs((a1 - a0) - (c1 - c0)) < 0.012;
			out.push({ flat: h < 0.0135, top: p.y + h, x: p.x + m.x, z: p.z + m.z, hx: (c1 - c0) / 2, hz: (a1 - a0) / 2, yaw, id: k, r: round ? (a1 - a0) / 2 : cfg.rims?.[k]?.[0] || 0 });
		}
		return out;
	}
	// what a rat at rest could have its nose in: the things, and the wok and the pot (their places are worked at up close, so the ways do not know them as things)
	const nearby = (t, y) => { const out = things(t, y).filter((o) => !o.flat); for (const k in cfg.vessels || {}) if (objects[k]?.ghost) { const p = posOf(k, t), v = cfg.vessels[k]; if (Math.abs(p.y - y) < 0.09) out.push({ x: p.x, z: p.z, hx: v.r, hz: v.r, yaw: 0, id: k, r: v.r }); } return out; };
	const toThing = (x, z, o) => { // distance from a point to a thing's footprint
		if (o.r) return Math.hypot(x - o.x, z - o.z) - o.r;
		const s = Math.sin(o.yaw), c = Math.cos(o.yaw), dx = x - o.x, dz = z - o.z, u = Math.abs(dx * c - dz * s) - o.hx, v = Math.abs(dx * s + dz * c) - o.hz;
		return u > 0 || v > 0 ? Math.hypot(Math.max(u, 0), Math.max(v, 0)) : Math.max(u, v);
	};
	const capToThing = (q, o) => { const [ax, az, bx, bz] = cap(q); let d = Infinity; for (let i = 0; i <= 6; i++) d = Math.min(d, toThing(ax + (bx - ax) * i / 6, az + (bz - az) * i / 6, o)); return d - BODY.r; };

	// ---------- finding a way (1 cm grid, A*) ----------
	const TAIL = { r: 0.046, cost: 6 }; // (half the width of a walker, and the tail)
	const X0 = -2.02, Z0 = -0.64, NX = 408, NZ = 63, CELL = 0.01, LANE = cfg.laneZ ?? -0.075;
	const statics = {}; // height -> Uint8Array: is there clear floor at this height for a body's half width?
	function floorAt(y, H = null) { // H: what is carried has to clear what stands there, too
		const key = y.toFixed(3) + (H ? `|${H.r.toFixed(3)}|${H.y.toFixed(3)}` : "");
		if (statics[key]) return statics[key];
		const raw = new Uint8Array(NX * NZ), out = new Uint8Array(NX * NZ), R = H ? Math.max(3, Math.ceil(H.r / CELL)) : 3;
		if (H) floorAt(y);
		for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const x = X0 + i * CELL, z = Z0 + j * CELL; raw[j * NX + i] = H ? (solidAbove(x, z, y + Math.max(0.008, H.y - 0.004), y + H.y + H.h) ? 1 : 0) : Math.abs(ground(x, z, y + 0.02, 0.03) - y) < 0.012 && !solidAbove(x, z, y + 0.02, y + 0.09) ? 0 : 1; }
		for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) {
			let b = 0;
			for (let dj = -R; dj <= R && !b; dj++) for (let di = -R; di <= R; di++) if (di * di + dj * dj <= R * R + 1) { const a = i + di, c = j + dj; if (a < 0 || c < 0 || a >= NX || c >= NZ ? !H : raw[c * NX + a]) { b = 1; break; } }
			if (H) {
				(statics[key + "|"] ||= new Uint8Array(NX * NZ))[j * NX + i] = b;
				let near = R + 1; if (b) for (let dj = -R; dj <= R; dj++) for (let di = -R; di <= R; di++) { const a = i + di, c = j + dj; if (a >= 0 && c >= 0 && a < NX && c < NZ && raw[c * NX + a]) near = Math.min(near, Math.hypot(di, dj)); }
				(statics[key + "~"] ||= new Float32Array(NX * NZ))[j * NX + i] = near * CELL;
			}
			out[j * NX + i] = b || (H && floorAt(y)[j * NX + i]);
		}
		return (statics[key] = out);
	}
	const loadAt = (y, H) => { floorAt(y, H); return statics[`${y.toFixed(3)}|${H.r.toFixed(3)}|${H.y.toFixed(3)}|`]; }; // where the middle of what is carried cannot be
	const ix = (x) => Math.round((x - X0) / CELL), iz = (z) => Math.round((z - Z0) / CELL);
	const bases = {};
	const base = (y, H) => (bases[y.toFixed(3) + (H ? H.r.toFixed(3) : "")] ||= (() => { const F = floorAt(y, H), c = new Float32Array(NX * NZ); for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) c[j * NX + i] = F[j * NX + i] ? Infinity : 1 + 0.5 * Math.min(1, Math.abs(Z0 + j * CELL - LANE) / 0.1); return c; })());
	// what it costs to be anywhere at a moment. a, b: where the walk begins and ends (a post may be close to things). alone:
	// as if nobody else were there (is waiting any use?)
	function costs(a, b, t, who, skip, alone, H) {
		const y = a.y, cost = base(y, H).slice(), wide = Math.max(BODY.r, H?.r || 0) + 0.004;
		const [ai, aj, bi, bj] = [ix(a.x), iz(a.z), ix(b.x), iz(b.z)];
		if (bi < 0 || bj < 0 || bi >= NX || bj >= NZ) return null;
		const F = floorAt(y, H), end = (x, z) => Math.min(Math.hypot(x - a.x, z - a.z), Math.hypot(x - b.x, z - b.z));
		for (const [ci, cj] of [[ai, aj], [bi, bj]]) for (let j = Math.max(0, cj - 4); j <= Math.min(NZ - 1, cj + 4); j++) for (let i = Math.max(0, ci - 4); i <= Math.min(NX - 1, ci + 4); i++) if (F[j * NX + i] && Math.hypot(i - ci, j - cj) < 3.6) cost[j * NX + i] = 2; // a post may be close to an edge
		const stamp = (x0, z0, x1, z1, dist, near, need) => { // only the cells round it
			const m = need + 0.04;
			for (let j = Math.max(0, iz(z0 - m)); j <= Math.min(NZ - 1, iz(z1 + m)); j++) for (let i = Math.max(0, ix(x0 - m)); i <= Math.min(NX - 1, ix(x1 + m)); i++) {
				const k = j * NX + i; if (cost[k] === Infinity) continue;
				const x = X0 + i * CELL, z = Z0 + j * CELL, d = dist(x, z);
				if (d < need && !near(end(x, z), d)) cost[k] = Infinity; else if (d < need + 0.04) cost[k] += 4 * (1 - Math.max(0, d - need) / 0.04);
			}
		};
		for (const o of things(t, y, skip)) { if (o.flat) continue; const R = o.r || Math.hypot(o.hx, o.hz); stamp(o.x - R, o.z - R, o.x + R, o.z + R, (x, z) => toThing(x, z, o), (e, d) => e < 0.05 && d > 0.024, H && o.top > y + H.y ? wide : BODY.r + 0.004); }
		if (!alone) for (const id of ids) {
			if (who.includes(id)) continue;
			const q = poseAt(id, t); if (Math.abs(q.p.y - y) > 0.12) continue;
			const [p0, p1, p2, p3] = cap(q);
			stamp(Math.min(p0, p2) - BODY.r, Math.min(p1, p3) - BODY.r, Math.max(p0, p2) + BODY.r, Math.max(p1, p3) + BODY.r, (x, z) => segSeg(x, z, x, z, p0, p1, p2, p3) - BODY.r, (e) => e < 0.03, wide);
			// behind whoever stands there lies its tail: a way over it costs as much as a detour of some hand's breadths
			const g = segAt(id, t); if (!g || t > rs[id].t || (g.kind !== "walk" && g.kind !== "hop")) {
				const s = Math.sin(q.yaw), c = Math.cos(q.yaw), T0 = [q.p.x - s * 0.085, q.p.z - c * 0.085], T1 = [q.p.x - s * 0.18, q.p.z - c * 0.18], m = TAIL.r;
				for (let j = Math.max(0, iz(Math.min(T0[1], T1[1]) - m)); j <= Math.min(NZ - 1, iz(Math.max(T0[1], T1[1]) + m)); j++) for (let i = Math.max(0, ix(Math.min(T0[0], T1[0]) - m)); i <= Math.min(NX - 1, ix(Math.max(T0[0], T1[0]) + m)); i++) { const x = X0 + i * CELL, z = Z0 + j * CELL, d = segSeg(x, z, x, z, ...T0, ...T1); if (d < m) cost[j * NX + i] += TAIL.cost * (1 - 0.6 * d / m); }
			}
			const A = armful(id, t); if (A) { const [lx, lz] = load(q, A); stamp(lx - A.r, lz - A.r, lx + A.r, lz + A.r, (x, z) => Math.hypot(x - lx, z - lz) - A.r, (e) => e < 0.03, wide); }
		}
		return cost;
	}
	// which cells hang together: no need to look for a way between two that do not
	function areas(cost) {
		if (!cost) return { cost, joined: () => false };
		const of = new Int16Array(NX * NZ), todo = new Int32Array(NX * NZ); let n = 0;
		for (let k0 = 0; k0 < of.length; k0++) {
			if (of[k0] || cost[k0] === Infinity) continue;
			let a = 0, b = 0; todo[b++] = k0; of[k0] = ++n;
			while (a < b) { const k = todo[a++], i = k % NX, j = (k / NX) | 0; for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) { const x = i + di, z = j + dj; if (x < 0 || z < 0 || x >= NX || z >= NZ) continue; const q = z * NX + x; if (!of[q] && cost[q] !== Infinity) { of[q] = n; todo[b++] = q; } } }
		}
		return { cost, joined: (p, q) => { const i = ix(p.x), j = iz(p.z), m = of[iz(q.z) * NX + ix(q.x)]; if (!m) return false; for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) if (of[(j + dj) * NX + i + di] === m) return true; return false; } };
	}
	const gCost = new Float32Array(NX * NZ), gFrom = new Int32Array(NX * NZ);
	function findWay(a, b, t, who, skip, alone = false, H = null, cost = costs(a, b, t, who, skip, alone, H)) {
		const y = a.y, [ai, aj, bi, bj] = [ix(a.x), iz(a.z), ix(b.x), iz(b.z)];
		if (bi < 0 || bj < 0 || bi >= NX || bj >= NZ || ai < 0 || aj < 0 || ai >= NX || aj >= NZ) return null;
		const N = NX * NZ, g = gCost.fill(Infinity), from = gFrom.fill(-1), open = [[0, aj * NX + ai]], goal = bj * NX + bi;
		g[aj * NX + ai] = 0;
		const push = (f, k) => { let i = open.push([f, k]) - 1; while (i) { const p = (i - 1) >> 1; if (open[p][0] <= open[i][0]) break; [open[p], open[i]] = [open[i], open[p]]; i = p; } };
		const pop = () => { const top = open[0], l = open.pop(); if (open.length) { open[0] = l; let i = 0; for (;;) { let c = 2 * i + 1; if (c >= open.length) break; if (c + 1 < open.length && open[c + 1][0] < open[c][0]) c++; if (open[i][0] <= open[c][0]) break; [open[i], open[c]] = [open[c], open[i]]; i = c; } } return top; };
		while (open.length) {
			const [f, k] = pop(), i = k % NX, j = (k / NX) | 0;
			if (k === goal) break;
			if (f > g[k] + Math.hypot(i - bi, j - bj) + 1e-3) continue;
			for (let dj = -1; dj <= 1; dj++) for (let di = -1; di <= 1; di++) {
				if (!di && !dj) continue;
				const a2 = i + di, c2 = j + dj; if (a2 < 0 || c2 < 0 || a2 >= NX || c2 >= NZ) continue;
				const q = c2 * NX + a2, w = g[k] + (di && dj ? 1.414 : 1) * (cost[q] === Infinity ? Infinity : cost[q]);
				if (w < g[q]) { g[q] = w; from[q] = k; push(w + Math.hypot(a2 - bi, c2 - bj), q); }
			}
		}
		if (g[goal] === Infinity) return null;
		let P = []; for (let k = goal; k >= 0; k = from[k]) P.push([X0 + (k % NX) * CELL, Z0 + ((k / NX) | 0) * CELL]);
		P.reverse(); P[0] = [a.x, a.z]; P[P.length - 1] = [b.x, b.z];
		// pull the string tight where the straight line costs no more than the way round
		const lineCost = (p, q, most = Infinity) => { // (no further than `most`: a sum only grows)
			const dx = q[0] - p[0], dz = q[1] - p[1], L = Math.hypot(dx, dz), n = Math.max(1, Math.ceil(L / 0.008)), stop = (most * n) / (L || 1); let s = 0; if (n - 1 > stop) return Infinity; // (a cell costs 1 at least)
			for (let i = 1; i < n; i++) { const c = cost[Math.round((p[1] + dz * i / n - Z0) / CELL) * NX + Math.round((p[0] + dx * i / n - X0) / CELL)]; s += c; if (s > stop) return Infinity; }
			return (s / n) * L;
		};
		const upTo = [0]; for (let k = 1; k < P.length; k++) { const l = Math.hypot(P[k][0] - P[k - 1][0], P[k][1] - P[k - 1][1]), c = lineCost(P[k - 1], P[k]); upTo.push(upTo[k - 1] + (c < Infinity ? c || l : l * 2)); } // cost of the way round, summed once
		const out = [P[0]];
		for (let i = 0; i < P.length - 1;) { let j = P.length - 1; while (j > i + 1 && lineCost(P[i], P[j], (upTo[j] - upTo[i]) * 1.06 + 1e-4) === Infinity) j -= j - i > 24 ? 3 : 1; out.push(P[j]); i = j; }
		return out.map(([x, z]) => V(x, y, z));
	}

	// ---------- walking ----------
	const LATER = {}; let mayWait = false;
	// Which way everybody goes, and when, is found once and kept in a file (content/scene/stage.ways.json, tools/stage_ways.mjs):
	// what a visitor sees is the round that was checked, and it does not have to be searched for again. Without the file, or
	// when the script no longer asks the same questions in the same order, it is searched for.
	let kept = cx.ways?.length ? cx.ways : null; const took = [], r4 = (v) => Math.round(v * 1e4) / 1e4, r4p = (p) => [r4(p.x), r4(p.y), r4(p.z)];
	const recall = (id, t, to) => { // -> the answer of last time
		if (!kept) return null;
		const w = kept[took.length]; if (w && w[0] === id && Math.abs(w[1] - t) < 0.02 && Math.abs(w[2] - to.x) < 0.002 && Math.abs(w[3] - to.z) < 0.002) { took.push(w); return w[4]; }
		console.info(`[stage] the kept ways are not for this script (at ${took.length}, ${id})`); kept = null; return null;
	};
	const note = (id, t, to, ans) => { took.push([id, r4(t), r4(to.x), r4(to.z), ans]); return ans; };
	const yawTo = (a, b) => Math.atan2(b.x - a.x, b.z - a.z);
	const lvl = (a, b) => Math.abs(a.y - b.y) < 0.02;
	function hop(id, to, start) { // between two levels: straight, authored length
		const S = rs[id], clip = to.y > S.p.y ? "hop_up" : "hop_down";
		if (S.posture === "reared" && hasClip("settle")) act(id, "settle", { start });
		const yaw = yawTo(S.p, to), d = Math.hypot(to.x - S.p.x, to.z - S.p.z);
		if (d > 0.21) bad(`${id} hops ${(d * 100).toFixed(0)} cm`);
		const dy = Math.atan2(Math.sin(yaw - S.yaw), Math.cos(yaw - S.yaw)); // turn to face it first
		if (Math.abs(dy) > 0.2) act(id, "fours_idle", { start, for: 0.7, face: yaw / DEG });
		const t0 = Math.max(S.t, start);
		addSeg(id, { t0, t1: t0 + clipLen(clip), kind: "hop", clip, tau: (t) => t - t0, from: S.p.clone(), to: to.clone(), yaw, hop: meta[clip].hop });
		S.posture = "fours"; S.p.copy(to); S.yaw = yaw;
	}
	// would its nose be in something there, on all fours? (the bowl it is on its way to, too)
	const noseDip = (p, yaw, t) => nearby(t, p.y).reduce((d, o) => (o.top > p.y + 0.02 ? Math.max(d, -0.012 - capToThing({ p, yaw, nose: BODY.nose }, o)) : d), 0); // (how far)
	const noseIn = (p, yaw, t) => nearby(t, p.y).some((o) => o.top > p.y + 0.02 && capToThing({ p, yaw, nose: BODY.nose }, o) < -0.012); // (a head is 1.2 cm narrower than a body on every side)
	const held = (id, t) => Object.keys(objects).filter((k) => { const iv = ivAt(k, t); return iv.mode === "held" && iv.rat === id; });
	// go to a spot; `with`: the others of a crew that set off together (they do not wait for each other)
	function go(id, to, { start = 0, face = null, clip = null, skip = [], crew = [], speed = 1 } = {}) {
		const S = rs[id];
		S.t = Math.max(S.t, start);
		let d = Math.hypot(to.x - S.p.x, to.z - S.p.z);
		// the last few centimetres to a bowl it walks upright: on all fours its head would be in the rim before it can sit up
		if (d > 0.09 && !clip && face != null && lvl(S.p, to) && !held(id, S.t).some((k) => !objects[k].mouth) && noseIn(to, face * DEG, S.t)) {
			const pre = to.clone().sub(rot(0, 0.062, face * DEG));
			const me = { p: pre, yaw: face * DEG };
			if (roomAt(pre, S.t, [id, ...crew], skip, null) && !noseIn(pre, me.yaw, S.t) && !ids.some((o) => o !== id && !crew.includes(o) && gapRats(me, poseAt(o, Math.max(S.t, rs[o].t)), null, null) < 0.004)) { go(id, pre, { face, skip, crew, speed }); if (S.posture !== "reared") act(id, "rear_up", {}); shift(id, to, face, "carry_pair"); return; }
		}
		if (!lvl(S.p, to)) {
			// up or down: walk to the foot of it, hop, walk on
			const up = to.y > S.p.y, hi = up ? to : S.p, lo = up ? S.p : to, free = (x, z, y) => onLevel(x, z, y, y === lo.y ? 0.045 : 0.03) && /* (down there its hind feet land behind it: not in what it came from) */ !things(S.t, y, skip).some((o) => toThing(x, z, o) < BODY.r);
			const mem = d > 0.2 || !up ? recall(id, S.t, to) : null;
			if (mem) { const [a, b] = mem.hop.map((p) => V(...p)); go(id, up ? a : b, { start, skip, crew }); hop(id, up ? b : a, S.t); go(id, to, { face, skip, crew }); return; }
			if (d > 0.2 || !up) {
				let best = null; const all = [], who = [id, ...crew], sk = [...skip, ...held(id, S.t)], open = areas(costs(lo, lo, S.t, who, sk, false, null)), far = up ? S.p : to;
				for (const r of [0, 0.05, 0.1, 0.15, 0.2, 0.25]) for (let k = 0; k < (r ? 12 : 1); k++) { // the edge it goes over: a spot on top, and one below
					const b = (k / 12) * Math.PI * 2, u = hi.x + Math.cos(b) * r, v = hi.z + Math.sin(b) * r; if (r && !free(u, v, hi.y)) continue;
					for (let n = 0; n < 16; n++) for (const q of [0.1, 0.12, 0.14, 0.17]) { const a = (n / 16) * Math.PI * 2, x = u + Math.cos(a) * q, z = v + Math.sin(a) * q; if (!free(x, z, lo.y)) continue; const c = Math.hypot(x - lo.x, z - lo.z) + r + q * 0.5; all.push([c, V(x, lo.y, z), V(u, hi.y, v)]); }
				}
				all.sort((a, b) => a[0] - b[0]);
				best = all.find((c) => open.joined(far, c[1])) || all[0]; // where one can get away from it, past everybody
				if (best) { const m = note(id, S.t, to, { hop: [r4p(best[1]), r4p(best[2])] }).hop; best = [0, V(...m[0]), V(...m[1])]; }
				if (!best) bad(`${id}: nowhere to hop ${up ? "up from" : "down to"}`);
				else if (up) { go(id, best[1], { start, skip, crew }); hop(id, best[2], S.t); go(id, to, { face, skip, crew }); return; }
				else { go(id, best[2], { start, skip, crew }); hop(id, best[1], S.t); go(id, to, { face, skip, crew }); return; }
			}
			hop(id, to, S.t);
			if (face != null) turn(id, face);
			return;
		}
		if (d > 0.004) {
			const has = held(id, S.t), small = d < 0.045, H = armful(id, S.t + 0.01);
			const slid = () => (recall(id, S.t, to) || note(id, S.t, to, { slide: slides(id, to, face, [id, ...crew], [...skip, ...has], H) ? 1 : 0 })).slide === 1; // (kept too: it takes the map of the whole floor)
			const gait = clip || (has.length && !has.every((k) => objects[k].mouth) ? "carry_pair" : null);
			if (small || (d < 0.2 && S.p.y > (cfg.counterY ?? 0.92) + 0.03 && onStand(S.p, to))) { shift(id, to, face, gait); return; } // on a stand there is only room for a few steps
			if (d < 0.13 && (face == null || Math.abs(Math.atan2(Math.sin(face * DEG - S.yaw), Math.cos(face * DEG - S.yaw))) < 0.7) && slid()) { shift(id, to, face, gait); return; }
			// it steps back from its work before it turns round, and walks up to the next with it straight ahead: a rat that
			// turned on the spot there would sweep its nose and tail through what is on either side of it
			const t00 = S.t, sk = [...skip, ...has], me0 = [id, ...crew], dirOf = (y) => V(Math.sin(y), 0, Math.cos(y)), up = S.posture === "reared" && !gait ? clipLen("settle") : 0;
			const steps = [[0, 0], [0.07, 0], [0.11, 0], [0.13, 0.5], [0.13, -0.5], [0.16, 0], [0.19, 0.45], [0.19, -0.45]], y1 = face != null ? face * DEG : null;
			const outOf = (p, yaw, k) => (k[0] ? p.clone().addScaledVector(dirOf(yaw + k[1]), -k[0]) : p.clone());
			let done = null; const why = {}, no = (r, c = "") => { why[r] = (why[r] || 0) + 1; if (cfg.trace === SRC && trace.length < 200) trace.push(`${S.t.toFixed(1)} ${JSON.stringify(c)}: ${r}`); };
			const mem = recall(id, t00, to);
			if (mem?.later) throw LATER;
			if (mem) done = { ...mem, pts: mem.pts?.map((p) => V(...p)), a: mem.a && V(...mem.a) };
			const settled = mem ? 0 : Math.max(t00, ...ids.filter((o) => !me0.includes(o)).map((o) => rs[o].t)) + 0.5, ways = {}, grids = {}, stuck = {}; // after that nobody moves any more: no use waiting
			// somebody stands there for good, as far as is known
			const goal = { p: to, yaw: face != null ? face * DEG : S.yaw }, taken = !mem && face != null ? ids.find((o) => !me0.includes(o) && gapRats(goal, poseAt(o, rs[o].t + 1), H, armful(o, rs[o].t + 1)) < -0.002) : null;
			if (taken) no(`${taken} stands there`);
			const stuckIn = !gait && noseIn(S.p, S.yaw, t00), T0 = performance.now(); // over a bowl: it steps back before it turns
			// had: the room there was to everybody so far (first: as it sets off). Whoever is too near when it sets off does not get nearer than
			// that; and once it is clear it does not go back into anybody (3 cm: these bodies are drawn that much wider than the fur is)
			const meets = (me, o, q) => gapRats(H ? { ...me, nose: BODY.up } : me, poseAt(o, q), H, armful(o, q)), backing = (a, back, t, q) => ({ p: S.p.clone().lerp(a, back > up ? Math.min(1, Math.max(0, (q - t - up) / (back - up))) : 1), yaw: S.yaw });
			const bumps = (me, q, t, had) => { for (const o of ids) if (!me0.includes(o)) { const g = meets(me, o, q), [first, was] = (had[o] ??= Array(2).fill(meets({ p: S.p, yaw: S.yaw }, o, t))); if (g > was) had[o][1] = g; if (g < 0.004 && (g < first - 0.001 || (g < was - 0.001 && g < -0.03))) { if (cfg.trace === SRC) trace.push(`  ${q.toFixed(1)}: ${id} at ${me.p.x.toFixed(2)}, ${me.p.z.toFixed(2)} yaw ${(me.yaw / DEG).toFixed(0)}, ${o} at ${poseAt(o, q).p.toArray().map((v) => v.toFixed(2))}, gap ${(g * 100).toFixed(1)} cm`); return o; } } return null; };
			for (let w = 0; w < 70 && !done && !taken; w++) {
				const t = t00 + (w < 10 ? w * 0.5 : w - 5); if (t > settled + 0.5 || performance.now() - T0 > 40000) break; // (the longest search that ever found something took 14 s)
				const sig = signature(t, me0), backTime = (b0) => (b0 ? up + Math.abs(b0) / 0.07 + 0.2 : 0);
				if (sig in stuck) continue; // nothing has changed since it could not even set off
				const clear = (p, yaw, k) => { if (!H) return true; const T = about(t, p.y, sk), g = (q) => Math.min(loadGap({ p: q, yaw }, H, T), wallGap({ p: q, yaw }, H)); return g(outOf(p, yaw, k)) >= Math.min(0, g(p)) - 0.004; }; // (what it carries has room there, too)
				const T0s = about(t, S.p.y, sk), among = (p) => T0s.reduce((g, o) => Math.min(g, capToThing({ p, yaw: S.yaw, nose: H ? BODY.up : BODY.nose }, o)), 0), had0 = among(S.p); // (stepping back, its rump does not go into what stands behind it)
				const A = [...steps, [-0.08, 0], [-0.13, 0]].filter((k) => !k[0] || (roomAt(outOf(S.p, S.yaw, k), t, me0, sk, H) && clear(S.p, S.yaw, k) && among(outOf(S.p, S.yaw, k)) >= had0 - 0.03)), B = y1 == null ? [steps[0]] : steps.filter((k) => !k[0] || (roomAt(outOf(to, y1, k), t, me0, sk, H) && clear(to, y1, k)));
				const combos = A.flatMap((a) => B.map((b) => [a, b])).sort((a, b) => Math.abs(a[0][0]) + a[1][0] + (stuckIn && !a[0][0]) - Math.abs(b[0][0]) - b[1][0] - (stuckIn && !b[0][0]));
				let paths = 0, poor = null;
				for (const [[b0, f0], [b1, f1]] of combos) {
					const a = outOf(S.p, S.yaw, [b0, f0]), b = b1 ? outOf(to, y1, [b1, f1]) : to;
					if (!b1 && (b0 || H) && y1 != null && a.distanceTo(to) < (H ? 0.18 : 0.07)) { // almost there: turn, and one step aside (with its arms full: a few)
						const back = backTime(b0), had = {}; let hit = null; for (let q = t; b0 && q <= t + back + 0.3 && !hit; q += 0.15) hit = bumps(backing(a, back, t, q), q, t, had); // (the step back is a step like any other)
						const by = hit ? null : sweep(id, a, S.yaw, y1, t, me0, sk, H);
						if (by != null && slides(id, to, face, me0, sk, H, { p: a, yaw: y1, t: t + 2 })) { done = { t, b0, a, by }; break; }
					}
					const key = `${sig}|${b0}|${f0}|${b1}|${f1}`, found = key in ways ? ways[key] : (ways[key] = (grids[sig] ||= areas(costs(S.p, to, t, me0, sk, false, H))).joined(a, b) ? findWay(a, b, t, me0, sk, false, H, grids[sig].cost) : null); if (!found) { no("no path", [b0, f0, b1, f1]); continue; } const pts = [...found];
					if (b1) pts.push(to.clone());
					const back = backTime(b0), yOut = yawTo(pts[0], pts[1]);
					const out = sweep(id, a, S.yaw, yOut, t, me0, sk, H), into = out == null || y1 == null ? 0 : sweep(id, to, yawTo(pts[pts.length - 2], pts[pts.length - 1]), y1, t, me0, sk, H, true);
					if (out == null || into == null) { no("no room to turn", [b0, f0, b1, f1, out == null ? "leaving" : "arriving"]); continue; }
					paths++;
					const seg = trial(id, pts, t + back + (Math.abs(out) > 0.9 ? 0.35 + Math.abs(out) * 0.34 : 0), gait, speed, !!b0);
					// look at everybody else all along the way and afterwards
					let hit = null;
					if (H) { const T = about(t, to.y, sk), lim = Math.min(0, loadGap({ p: S.p, yaw: S.yaw }, H, T), y1 != null ? loadGap({ p: to, yaw: y1 }, H, T) : 0) - 0.004; for (let q = t + back; q <= seg.t1 && !hit; q += 0.1) if (loadGap({ p: seg.pos(q), yaw: seg.yaw(q) }, H, T) < lim) hit = "something with what it carries"; }
					const had = {};
					for (let q = t; q <= seg.t1 && !hit; q += 0.15) { hit = bumps(q < t + back ? backing(a, back, t, q) : { p: seg.pos(q), yaw: seg.yaw(q) }, q, t, had); }
					if (!hit) { const me = { p: to, yaw: y1 ?? seg.yaw(seg.t1) }; for (const o of ids) if (!me0.includes(o)) for (let q = seg.t1; q < Math.min(rs[o].t, seg.t1 + 30) && !hit; q += 0.25) if (meets(me, o, q) < 0 && meets(me, o, seg.t1) >= 0) hit = o; }
					if (hit) no(`runs into ${hit}`, [b0, f0, b1, f1]);
					if (!hit) {
						const one = { t, pts, b0, a, out, into }; let dip = 0; if (!H) for (let q = t + back + (stuckIn ? 0.7 : 0.2); q < seg.t1 - 0.3; q += 0.1) dip = Math.max(dip, noseDip(seg.pos(q), seg.yaw(q), q)); dip = Math.max(0, dip - Math.max(noseDip(S.p, S.yaw, t), noseDip(to, y1 ?? seg.yaw(seg.t1), t))); // (further than where it comes from and where it goes)
						if (cfg.trace === SRC) trace.push(`  ${t.toFixed(1)}: [${[b0, f0, b1, f1]}] nose ${(dip * 1000).toFixed(0)} mm over something`); const took = seg.t1 - t; if (poor && took > poor.took + 1) continue;
						if (dip) { if (!poor || dip < poor.dip - 0.005) poor = Object.assign(one, { dip, took }); continue; } // (with its nose over a bowl on the way: only if every other way takes a second longer)
						done = one; break;
					}
				}
				if (!done) done = poor;
				if (!done && !paths) stuck[sig] = true;
			}
			if (!done && mayWait && findWay(S.p, to, t00, me0, sk, true, H)) { note(id, t00, to, { later: 1 }); throw LATER; } // somebody is in the way: let the others do what comes next for them first
			if (!done) { const free = findWay(S.p, to, t00, [id], sk, true, H), inWay = free ? blockers(id, free, to, t00, H) : wall(to, S.p.y, t00, sk); bad(`${id} finds no way (${free ? "in the way: " + inWay : inWay}) from (${S.p.x.toFixed(2)}, ${S.p.z.toFixed(2)}) to (${to.x.toFixed(2)}, ${to.z.toFixed(2)}) at ${t00.toFixed(0)} s [${Object.entries(why).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([k, n]) => `${k} ${n}`).join("; ")}]`); done = { t: t00, pts: [S.p.clone(), to.clone()], b0: 0 }; }
			if (!mem) { const q = note(id, t00, to, { t: r4(done.t), b0: done.b0, ...(done.by != null ? { by: r4(done.by) } : {}), ...(done.a ? { a: r4p(done.a) } : {}), ...(done.pts ? { pts: done.pts.map(r4p) } : {}), ...(done.out != null ? { out: r4(done.out) } : {}), ...(done.into != null ? { into: r4(done.into) } : {}) }); done = { ...q, pts: q.pts?.map((p) => V(...p)), a: q.a && V(...q.a) }; }
			if (done.t > t00 + 0.01) act(id, idleClip(id), { for: done.t - t00 });
			if (done.b0) backOff(id, done.a, gait);
			if (done.by != null) { turn(id, null, 0, done.by); S.yaw = face * DEG; if (S.p.distanceTo(to) > 0.004) shift(id, to, face, gait); return; }
			if (Math.abs(done.out) > 0.9) { if (!gait && S.posture === "reared" && hasClip("settle")) act(id, "settle", {}); turn(id, null, 0, done.out); }
			walkLeg(id, S.p.clone(), to.clone(), { pts: done.pts, clip: gait, speed, start: S.t, ends: true });
			if (face != null) { turn(id, null, 0, done.into); S.yaw = face * DEG; return; }
		}
		if (face != null) turn(id, face);
	}
	const signature = (t, who) => ids.filter((o) => !who.includes(o)).map((o) => { const q = poseAt(o, t); return `${(q.p.x * 200) | 0},${(q.p.z * 200) | 0},${(q.yaw * 12) | 0}`; }).join() + things(t, 0.92).map((o) => `${(o.x * 200) | 0},${(o.z * 200) | 0}`).join();
	const roomAt = (p, t, who, skip, H) => { const i = ix(p.x), j = iz(p.z), y = p.y; if (i < 0 || j < 0 || i >= NX || j >= NZ || floorAt(y, H)[j * NX + i]) return false; return !things(t, y, skip).some((o) => !o.flat && toThing(p.x, p.z, o) < BODY.r); }; // (it steps over a chopstick)
	// turning on the spot from one heading to another brings it no nearer to anything than it is at either end
	// (nor what it carries through a wall). Gives the angle to turn by, the short way round or else the long one; null: no room
	// how much room what it carries has from what stands there (0.004: enough). It has to have that all along a way
	const about = (t, y, skip) => things(t, y, skip).filter((o) => !o.flat);
	const loadGap = (q, H, T) => { const l = load(q, H); let d = 0.004; for (const o of T) if (o.top > q.p.y + H.y) d = Math.min(d, toThing(l[0], l[1], o) - H.r); return d; };
	const wallGap = (q, H) => { // how far what it carries is from the nearest step or wall (up to 0.004; less than 0: in it)
		floorAt(q.p.y, H); const M = statics[`${q.p.y.toFixed(3)}|${H.r.toFixed(3)}|${H.y.toFixed(3)}~`], l = load(q, H), u = Math.max(0, Math.min(NX - 1.001, (l[0] - X0) / CELL)), v = Math.max(0, Math.min(NZ - 1.001, (l[1] - Z0) / CELL)), i = Math.floor(u), j = Math.floor(v), f = u - i, g = v - j;
		return Math.min(0.004, (M[j * NX + i] * (1 - f) + M[j * NX + i + 1] * f) * (1 - g) + (M[(j + 1) * NX + i] * (1 - f) + M[(j + 1) * NX + i + 1] * f) * g - H.r);
	};
	function sweep(id, p, y0, y1, t, who, skip, H = null, into = false) { // into: it arrives with y0, so that is no excuse for y1
		const dy = Math.atan2(Math.sin(y1 - y0), Math.cos(y1 - y0)); if (Math.abs(dy) < 0.3) return dy;
		const T = things(t, p.y, skip).filter((o) => !o.flat && Math.hypot(o.x - p.x, o.z - p.z) < 0.35), R = ids.filter((o) => !who.includes(o)).map((o) => [poseAt(o, t), armful(o, t)]).filter(([q]) => q.p.distanceTo(p) < 0.3), F = floorAt(p.y), W = H && loadAt(p.y, H);
		const in_ = (G, x, z) => { const i = ix(x), j = iz(z); return i < 0 || j < 0 || i >= NX || j >= NZ || G[j * NX + i]; };
		const at = (y) => {
			const q = { p, yaw: y, nose: H ? BODY.up : BODY.nose }, c = cap(q); let d = 0.004;
			for (const o of T) d = Math.min(d, capToThing(q, o)); for (const [r, A] of R) d = Math.min(d, gapRats(q, r, H, A));
			if (in_(F, c[0], c[1]) || in_(F, c[2], c[3])) d = Math.min(d, -0.01);
			if (H) { const l = load(q, H); if (in_(W, ...l)) d = Math.min(d, -0.01); for (const o of T) if (o.top > p.y + H.y) d = Math.min(d, toThing(l[0], l[1], o) - H.r); }
			return d;
		};
		const wall = (y) => (H ? wallGap({ p, yaw: y }, H) : 0), walled = Math.min(0, wall(y0), wall(y1)) - 0.006; // (what it carries does not go through a wall either, however little room the rat itself has)
		const lim = Math.min(at(y0), at(y1)) - 0.004, room = H ? Math.min(0, loadGap({ p, yaw: y1 }, H, T), into ? 0 : loadGap({ p, yaw: y0 }, H, T)) - 0.004 : 0;
		for (const w of Math.abs(dy) > 1.6 ? [dy, dy - Math.sign(dy) * 2 * Math.PI] : [dy]) { let ok = true; const n = Math.ceil(Math.abs(w) / 0.25); for (let k = 1; k < n && ok; k++) { const y = y0 + w * k / n; ok = at(y) >= lim && (!H || loadGap({ p, yaw: y }, H, T) >= room) && wall(y) >= walled; } if (ok) return w; }
		return null;
	}
	function backOff(id, to, gait) { // straight back (or on), on all fours unless its arms are full
		const S = rs[id], a = S.p.clone(), yaw = S.yaw, down = S.posture === "reared" && !gait && hasClip("settle");
		if (down && noseIn(a, yaw, S.t) && !noseIn(to, yaw, S.t)) { shift(id, to, yaw / DEG, "carry_pair"); act(id, "settle", {}); return; } // out of the bowl first, then down on all fours
		if (down) act(id, "settle", {});
		const t0 = S.t, d = a.distanceTo(to), dur = d / 0.07 + 0.2, clip = gait || "quad_walk", L = clipLen(clip), u = (t) => { const k = Math.max(0, Math.min(1, (t - t0) / dur)); return k * k * (3 - 2 * k); }, on = (to.x - a.x) * Math.sin(yaw) + (to.z - a.z) * Math.cos(yaw) > 0;
		addSeg(id, { t0, t1: t0 + dur, kind: "walk", clip, tau: (t) => ((((on ? t - t0 : dur - (t - t0)) * 0.8) % L) + L) % L, pos: (t) => a.clone().lerp(to, u(t)), yaw: () => yaw, path: [a, to.clone()] });
		S.p.copy(to); S.holdClip = null;
	}
	// who is in the way, and what (for the error)
	const blockers = (id, pts, to, t, H) => { const out = new Set(); for (let i = 0; i + 1 < pts.length; i++) for (let u = 0; u <= 1; u += 0.1) { const me = { p: pts[i].clone().lerp(pts[i + 1], u), yaw: yawTo(pts[i], pts[i + 1]) }; for (const o of ids) if (o !== id) for (const q of [t, rs[o].t]) if (gapRats(me, poseAt(o, q), H, armful(o, q)) < 0.004) out.add(o); } return [...out].join(", ") || "somebody on the move"; };
	const wall = (to, y, t, skip) => { const F = floorAt(y), k = iz(to.z) * NX + ix(to.x), o = things(t, y, skip).filter((o) => toThing(to.x, to.z, o) < BODY.r).map((o) => o.id); return o.length ? `its goal is ${o} itself` : F[k] ? "no room to stand at its goal" : "walled in"; };
	const onStand = (a, b) => { for (let i = 0; i <= 8; i++) { const q = a.clone().lerp(b, i / 8); if (Math.abs(ground(q.x, q.z, a.y + 0.02, 0) - a.y) > 0.012) return false; } return true; };
	// a step or two to one side, facing where it will work: no turning round for 2 cm
	function slides(id, to, face, who, skip, H, S = rs[id]) { // is there room for that?
		const y1 = face != null ? face * DEG : S.yaw, dy = Math.atan2(Math.sin(y1 - S.yaw), Math.cos(y1 - S.yaw)), t0 = S.t, T = things(t0, to.y, skip).filter((o) => !o.flat && Math.hypot(o.x - to.x, o.z - to.z) < 0.35);
		const at = (u, t) => { const q = { p: S.p.clone().lerp(to, u), yaw: S.yaw + dy * u, nose: H ? BODY.up : undefined }; let g = 0.004; for (const o of T) g = Math.min(g, capToThing(q, o)); for (const o of ids) if (!who.includes(o)) g = Math.min(g, gapRats(q, poseAt(o, t), H, armful(o, t))); return g; };
		const lim = Math.min(at(0, t0), 0) - 0.002, F = floorAt(to.y, H), arm = (u) => loadGap({ p: S.p.clone().lerp(to, u), yaw: S.yaw + dy * u }, H, T), room = H ? Math.min(0, arm(0), arm(1)) - 0.004 : 0;
		for (let k = 1; k <= 10; k++) { const u = k / 10, p = S.p.clone().lerp(to, u); if (H && arm(u) < room) return false; if (k < 9 && k > 1 && F[iz(p.z) * NX + ix(p.x)] && F[iz(to.z) * NX + ix(to.x)] === 0) return false; for (const t of [t0 + u * 2, t0 + 3 + u]) if (at(u, t) < lim) return false; }
		return true;
	}
	function shift(id, to, face, gait = null) {
		const S = rs[id]; if (!gait && S.posture === "reared" && S.p.distanceTo(to) < 0.045) gait = "carry_pair"; // for a step it does not get down on all fours
		if (!gait && (noseIn(S.p, S.yaw, S.t) || noseIn(to, face != null ? face * DEG : S.yaw, S.t))) { gait = "carry_pair"; if (S.posture !== "reared") act(id, "rear_up", {}); } // over a bowl: upright
		const a = S.p.clone(), b = to.clone(), y0 = S.yaw, y1 = face != null ? face * DEG : S.yaw, d = a.distanceTo(b), dy = Math.atan2(Math.sin(y1 - y0), Math.cos(y1 - y0));
		if (S.posture === "reared" && !gait && hasClip("settle")) act(id, "settle", {});
		const t0 = S.t, dur = Math.max(0.5, d / 0.06, Math.abs(dy) / 2.5), u = (t) => { const k = Math.max(0, Math.min(1, (t - t0) / dur)); return k * k * (3 - 2 * k); };
		addSeg(id, { t0, t1: t0 + dur, kind: "walk", clip: gait || "quad_walk", tau: (t) => (t - t0) * 0.9, pos: (t) => a.clone().lerp(b, u(t)), yaw: (t) => y0 + dy * u(t), path: [a, b] });
		S.p.copy(b); S.yaw = y1; S.holdClip = null;
	}
	const trial = (id, pts, t, clip, speed, down = false) => { // what walkLeg will add, without adding it
		const S = rs[id], keep = { t: S.t, p: S.p.clone(), yaw: S.yaw, posture: S.posture, holdClip: S.holdClip, lastAct: S.lastAct }, n = SEG[id].length;
		S.t = Math.max(S.t, t); if (down && !clip) S.posture = "fours"; walkLeg(id, pts[0].clone(), pts[pts.length - 1].clone(), { pts, clip, speed, start: t });
		const seg = SEG[id][SEG[id].length - 1]; SEG[id].length = n;
		Object.assign(S, { t: keep.t, yaw: keep.yaw, posture: keep.posture, holdClip: keep.holdClip, lastAct: keep.lastAct }); S.p.copy(keep.p);
		return seg;
	};
	function turn(id, deg, start = 0, by = null) {
		const S = rs[id], y0 = S.yaw, d = by ?? Math.atan2(Math.sin(deg * DEG - y0), Math.cos(deg * DEG - y0)); deg ??= (y0 + d) / DEG;
		S.t = Math.max(S.t, start);
		if (Math.abs(d) < 0.03) { S.yaw = deg * DEG; return; }
		const up = S.posture === "reared", t0 = S.t, dur = 0.35 + Math.abs(d) * 0.34, big = Math.abs(d) > 0.35;
		addSeg(id, { t0, t1: t0 + dur, kind: "act", clip: big ? (up ? "carry_pair" : "quad_walk") : idleClip(id), tau: (t) => t - t0, p: S.p.clone(), yaw: (t) => { const x = Math.max(0, Math.min(1, (t - t0) / dur)); return y0 + d * x * x * (3 - 2 * x); }, turning: true });
		S.yaw = y0 + d; S.holdClip = null;
	}

	// ---------- the paws of a clip ----------
	const probes = {};
	const _q = new THREE.Quaternion(), _p = V();
	function paws(id, clip, tau) { // both paws and the nose at a time of a clip, in the rat's root space (metres)
		const key = `${id}:${clip}:${tau.toFixed(3)}`;
		if (probes[key]) return probes[key];
		const root = ratObjects[id], keepP = root.position.clone(), keepR = root.rotation.clone();
		root.position.set(0, 0, 0); root.rotation.set(0, 0, 0);
		rigs[id].probe(clip, tau); root.updateMatrixWorld(true);
		const g = (n) => rigs[id].bone(n).getWorldPosition(V());
		const out = { L: g("prop.L"), R: g("prop.R"), nose: g("nose"), tool: toolAt(id, clip, tau) };
		out.mid = out.L.clone().add(out.R).multiplyScalar(0.5);
		root.position.copy(keepP); root.rotation.copy(keepR);
		return (probes[key] = out);
	}
	// the tool of a clip as this one is held: `slip` (per object, in the tool's own frame): how far it is pushed through the paws, away from the chest
	function toolOf(k, id, clip, tau) {
		const T = paws(id, clip, tau).tool, sl = objects[k]?.slip; if (!T || !sl) return T;
		return { quat: T.quat, pos: V(...sl).applyQuaternion(T.quat).add(T.pos) };
	}
	// bend down as far as the height `h` of what is to be taken (above the feet), stay a moment, and up again the same way
	function bend(id, clip, h, opt = {}) { // -> the act and the moment of taking or letting go
		const S = rs[id], tg = evT("pick_up", "grab"), P = (t) => paws(id, "pick_up", t).mid.y;
		let tc = tg; for (let t = 0; t <= tg; t += 1 / 60) if (P(t) <= h + 0.004) { tc = t; break; }
		tc = Math.max(0.12, tc);
		const pace = 0.75, dur = (2 * tc) / pace + 0.3, seg = act(id, "pick_up", { ...opt, for: dur }), t0 = seg.t0;
		seg.tau = (t) => { const u = (t - t0) * pace, d = 0.3 * pace; return u < tc ? u : u < tc + d ? tc : Math.max(0, 2 * tc + d - u); };
		S.holdClip = null;
		return { seg, t: t0 + tc / pace + 0.15 };
	}
	const grabY = (k, H, y, feet) => y + (H.rim ? H.h - 0.004 : H.h * 0.5) - feet; // where the paws take it
	const evT = (clip, name, frac = 0.5) => { const e = (meta[clip]?.events || []).find((x) => x.name === name); return e ? e.t : clipLen(clip) * frac; };
	// set a tool down right under where a clip has it, lying the way it points
	function under(id, clip, tau, tool, p, yaw) {
		const T = toolOf(tool, id, clip, tau); if (!T) return null;
		const q = T.pos.clone().applyAxisAngle(UP, yaw).add(p), d = V(0, 1, 0).applyQuaternion(T.quat).applyAxisAngle(UP, yaw);
		const g = ground(q.x, q.z, p.y + 0.06, 0.03) || p.y;
		return { mode: "at", p: V(q.x, g, q.z), yaw: isTool(tool) ? Math.atan2(d.x, d.z) : yaw, gap: q.y - g };
	}

	// ---------- the steps ----------
	const cues = {}; // name -> time
	const ends = {};
	const stepRats = (st) => [st.rat, ...(st.crew || []), ...(st.rats || []), st.from, st.to].filter((r) => rs[r]);
	const rest = (st, key = "to") => { const q = place(st[key]); return { mode: "at", p: q.p.clone().add(V(...(st.slot || [0, 0, 0]))), yaw: st.yaw != null ? st.yaw * DEG : q.yaw || 0 }; };
	const standFor = (clip, thing, faceDeg, t) => { const l = stationOf(meta[clip]); if (!l) { bad(`${clip} has no station: say where with at`); return null; } const o = posOf(thing, t); return o.clone().sub(rot(l[0], l[1], faceDeg * DEG)); };
	const footOf = (k, o) => { const iv = OBJ[k].at(-1), b = boxOf(k); return iv.mode === "at" || !b ? o.y : o.y + b.min.y; }; // the height of its underside
	const onFloor = (p, y) => { const g = ground(p.x, p.z, y + 0.06, 0); return p.clone().setY(g > 0 && Math.abs(g - y) < 0.13 ? g : y); }; // the floor at a spot: the counter, or the board or stand that is there
	function hold(id, obj, t0, t1) { if (!objects[obj].mouth) CREW.push({ rat: id, t0, t1, tool: obj, sides: true }); }
	const letGo = (id, obj, t) => { for (const c of CREW) if (c.rat === id && c.tool === obj && c.t1 === Infinity) c.t1 = t; };

	const VERBS = {
		// {rat, go: place, face?}
		go(st, start) { const q = place(st.go); go(st.rat, q.p, { start, face: st.face ?? (cfg.places[st.go]?.yaw != null ? q.yaw / DEG : null), clip: st.clip, speed: st.speed }); },
		// {rat, stepBack: metres, side?: degrees}: back from its work, still facing it (less than 0: up to it. past: [things] it may touch there, its own work)
		stepBack(st, start) { const S = rs[st.rat]; S.t = Math.max(S.t, start); const to = onFloor(S.p.clone().sub(rot(0, st.stepBack, S.yaw + (st.side || 0) * DEG)), S.p.y); if (!roomAt(to, S.t, [st.rat], st.past || [], null)) bad(`${st.rat} has no room to step back ${(st.stepBack * 100).toFixed(0)} cm`); backOff(st.rat, to, st.clip || null); },
		// {rat, do: clip, on?: thing, at?: place, face?, for?|loops?, look?}
		do(st, start) {
			const S = rs[st.rat]; S.t = Math.max(S.t, start);
			const face = st.face ?? (st.at && cfg.places[st.at]?.yaw != null ? place(st.at).yaw / DEG : S.yaw / DEG);
			if (st.on) { const p = standFor(st.do, st.on, face, S.t); if (p) go(st.rat, onFloor(p, st.at ? place(st.at).p.y : S.p.y), { start, face, skip: [st.on] }); }
			else if (st.at) go(st.rat, place(st.at).p, { start, face });
			const seg = act(st.rat, st.do, { for: st.for ?? (st.loops || 1) * clipLen(st.do), face, look: st.look ? lookTarget(st.look) : null, hold: st.hold });
			if (st.back) { const n = clipLen(st.do), t0 = seg.t0; seg.tau = (t) => Math.max(0, n - 1e-3 - (t - t0)); } // played backwards (a dish that is filled, not emptied)
			if (st.tool) tool(st, [st.rat], seg, st.do);
		},
		// {crew: [lead, partner], do: {lead, partner}, on: thing, face, tool?, grips?, loops?|for?, keep?, to?}
		crew(st, start) {
			const crew = st.crew.filter((r) => rs[r]), [lead, ...ps] = crew;
			for (const r of crew) rs[r].t = Math.max(rs[r].t, start);
			const clip = (i) => (typeof st.do === "string" ? st.do : i === 0 ? st.do.lead : Array.isArray(st.do.partner) ? st.do.partner[i - 1] : st.do.partner), lc = clip(0);
			const face = st.face ?? 0, yaw = face * DEG;
			const p = st.at ? place(st.at).p.clone() : standFor(lc, st.on, face, rs[lead].t); if (!p) return;
			const sl = !st.at && isTool(st.tool || "") && objects[st.tool]?.slip; if (sl) { const q = paws(lead, lc, evTime({ clip: lc, t0: 0, t1: clipLen(lc) }, "contact")).tool?.quat; if (q) { const m = V(...sl).applyQuaternion(q).applyAxisAngle(UP, yaw); p.x -= m.x; p.z -= m.z; } } // (held further up its handle, it is that much nearer to the work)
			const lp = st.at ? p : st.level != null ? p.clone().setY(st.level) : onFloor(p, rs[lead].p.y), pa = meta[lc]?.crew?.partnerAt;
			const skip = [st.on, st.tool].filter(Boolean);
			const spots = [lp, ...ps.map((r, i) => { const q = st.partnerAt || (Array.isArray(pa?.[0]) ? pa[i] : pa) || [0.07, 0], g = 1 + (st.gap ?? 0) / Math.max(0.01, Math.hypot(q[0], q[1])); return onFloor(lp.clone().add(rot(q[0] * g, -q[1] * g, yaw)), lp.y); })];
			// whoever has further to go sets off first
			const order = crew.map((r, i) => [r, spots[i]]).sort((a, b) => b[1].distanceTo(rs[b[0]].p) - a[1].distanceTo(rs[a[0]].p));
			for (const [r, q] of order) go(r, q, { start, face, skip, crew: st.together ? crew : [] });
			const t0 = Math.max(...crew.map((r) => rs[r].t));
			// all of them up on their haunches before it starts
			for (const r of crew) if (rs[r].t < t0) act(r, idleClip(r), { for: t0 - rs[r].t });
			if (st.tool && OBJ[st.tool]?.length === 1 && objects[st.tool].at === "hand" && t0 < 3 && SEG[lead].every((g) => g.kind !== "walk")) rs[lead].posture = postureOf(lc); // (it has stood ready like this since the round began)
			const up = Math.max(...crew.map((r) => (rs[r].posture === "reared" || postureOf(lc) !== "reared" ? 0 : clipLen("rear_up"))));
			for (const r of crew) { const w = up - (rs[r].posture === "reared" ? 0 : clipLen("rear_up")); if (up && w > 0.01) act(r, idleClip(r), { for: w }); if (up && rs[r].posture !== "reared") act(r, "rear_up", {}); }
			const dur = st.for ?? (st.loops || 1) * clipLen(lc);
			const seg = act(lead, lc, { for: dur, face, look: st.look ? lookTarget(st.look) : null });
			ps.forEach((r, i) => act(r, clip(i + 1), { for: dur, face, offset: st.offset || 0 }));
			if (st.tool) tool(st, crew, seg, lc);
		},
		// {rat, pick: thing, face}: stands in front of it, bends down to it, lifts it straight up
		// {rat, has: thing}: first step of a rat that stands there with something in its paws when the round begins
		has(st) {
			const S = rs[st.rat], k = st.has; if (S.t > 0.01) bad(`has: ${st.rat} must begin with it`);
			Object.assign(OBJ[k][0], { mode: "held", rat: st.rat, hand: "both" }); S.posture = "reared"; S.holding = k; hold(st.rat, k, -1, Infinity);
		},
		pick(st, start) {
			const S = rs[st.rat]; S.t = Math.max(S.t, start);
			const k = st.pick, H = holdFrame(k), o = posOf(k, S.t), was = ivAt(k, S.t), foot = footOf(k, o);
			if (was.mode === "held") { bad(`${k} is in ${was.rat}'s paws, not lying there`); return; }
			const face = st.face ?? yawTo(S.p, o) / DEG;
			go(st.rat, onFloor(o.clone().sub(rot(0, objects[k].mouth ? 0.075 : H.z, face * DEG)), S.p.y), { start, face, skip: [k, was.in].filter(Boolean) });
			if (H.push) { if (S.posture !== "reared") act(st.rat, "rear_up", {}); const t = S.t; act(st.rat, idleClip(st.rat), { for: 0.6, face }); objPush(k, { t0: t + 0.3, mode: "held", rat: st.rat, hand: "both" }); S.holding = k; hold(st.rat, k, t + 0.25, Infinity); return; }
			const { seg, t } = bend(st.rat, "pick_up", grabY(k, H, foot, S.p.y), { face });
			objPush(k, { t0: t, mode: "held", rat: st.rat, hand: "both", lift: [t, seg.t1 + (st.raise ?? 0.1), foot, seg.t1 + 0.1] });
			S.holding = k; if (st.raise) act(st.rat, idleClip(st.rat), { for: st.raise, face }); // (a long thing goes up once the head is out of its way)
			hold(st.rat, k, t - 0.2, Infinity);
		},
		// {rat, put: thing, to: place | {in, slot}, face}
		put(st, start) {
			const S = rs[st.rat]; S.t = Math.max(S.t, start);
			const k = st.put, H = holdFrame(k), was = ivAt(k, S.t);
			if (was.mode !== "held" || was.rat !== st.rat) { bad(`${st.rat} does not hold ${k}`); return; }
			const inn = typeof st.to === "object" ? st.to : null, o = inn ? slotAt(inn.in, inn.slot, S.t) : rest(st).p, foot = inn ? o.y + boxOf(k).min.y : o.y;
			const face = st.face ?? yawTo(S.p, o) / DEG;
			go(st.rat, onFloor(o.clone().sub(rot(0, objects[k].mouth ? 0.075 : H.z, face * DEG)), S.p.y), { start, face, skip: [k, inn?.in].filter(Boolean) });
			if (H.push && !inn) { const t = S.t + 0.2; act(st.rat, idleClip(st.rat), { for: 0.5, face }); objPush(k, { ...rest(st), t0: t, yaw: face * DEG }); letGo(st.rat, k, t + 0.1); S.holding = null; return; }
			const { seg, t } = bend(st.rat, "put_down", grabY(k, H, foot, S.p.y), { face });
			was.lower = [seg.t0, t, foot];
			objPush(k, inn ? { t0: t, mode: "in", in: inn.in, slot: inn.slot || [0, 0, 0] } : { ...rest(st), t0: t, yaw: st.yaw != null ? st.yaw * DEG : cfg.places[st.to]?.yaw != null ? place(st.to).yaw : face * DEG });
			letGo(st.rat, k, t + 0.1);
			S.holding = null;
		},
		// {give: thing, from, to}: both turn to each other and it changes paws where it is. They must stand two holds apart
		give(st, start) {
			const A = rs[st.from], B = rs[st.to], H = holdFrame(st.give), was = ivAt(st.give, Math.max(A.t, start));
			if (was.mode !== "held" || was.rat !== st.from) { bad(`${st.from} does not hold ${st.give}`); return; }
			const d = Math.hypot(A.p.x - B.p.x, A.p.z - B.p.z), dy = B.p.y - A.p.y;
			if (Math.abs(d - 2 * H.z) > 0.012) bad(`${st.from} and ${st.to} stand ${(d * 100).toFixed(1)} cm apart to hand over ${st.give}, not ${(200 * H.z).toFixed(1)}`);
			turn(st.from, yawTo(A.p, B.p) / DEG, start); turn(st.to, yawTo(B.p, A.p) / DEG, start);
			const t0 = Math.max(A.t, B.t, start);
			for (const r of [st.from, st.to]) if (rs[r].t < t0 - 1e-6) act(r, idleClip(r), { for: t0 - rs[r].t });
			// level: both upright; handed up: the taker bends down to it; handed down: the giver does
			const ca = dy < -0.03 ? "put_down" : "reared_idle", cb = dy > 0.03 ? "pick_up" : "reared_idle", tm = dy < -0.03 ? evT("put_down", "release") : dy > 0.03 ? evT("pick_up", "grab") : 0.45, dur = Math.max(tm + 0.4, ca === "put_down" ? clipLen(ca) : 0, cb === "pick_up" ? clipLen(cb) : 0);
			const up = clipLen("rear_up"), wa = A.posture === "reared" ? 0 : up, wb = B.posture === "reared" ? 0 : up, w = Math.max(wa, wb);
			for (const [r, x] of [[st.from, wa], [st.to, wb]]) if (w - x > 0.01) act(r, idleClip(r), { for: w - x });
			const g = act(st.from, ca, { for: dur }); act(st.to, cb, { for: dur });
			const t = g.t0 + tm, yA = A.p.y + H.y, yB = B.p.y + H.y, yM = dy > 0.03 ? yA : dy < -0.03 ? yB : (yA + yB) / 2;
			was.lower = [g.t0, t, yM];
			objPush(st.give, { t0: t, mode: "held", rat: st.to, hand: "both", lift: [t, t + 0.45, yM] });
			letGo(st.from, st.give, t + 0.12);
			A.holding = null; B.holding = st.give; hold(st.to, st.give, t - 0.22, Infinity);
		},
		// {swing: bowl, crew: [lead, partner], from: face, face, at: place of the lead afterwards, slot?}: two rats side by
		// side (7 cm apart, the partner on the left) lift a big bowl off its slot (or have it already), and turn with it between them; {down: place}: set it down
		// there. way: "left" | "right": which way round they turn
		swing(st, start) {
			const [a, b] = st.crew, k = st.swing || null, A = rs[a], B = rs[b], H = k && holdFrame(k), off = k && V(0.035, 0, H.z), L = Math.max(A.t, B.t, start), was = k && ivAt(k, L), has = k && was.mode === "held" && was.rat === a;
			const toBowl = (yaw, q = posOf(k, L)) => onFloor(q.sub(off.clone().applyAxisAngle(UP, yaw)), A.p.y);
			const together = () => { const t0 = Math.max(A.t, B.t, start); for (const r of [a, b]) if (rs[r].t < t0 - 1e-6) act(r, idleClip(r), { for: t0 - rs[r].t }); for (const r of [a, b]) if (rs[r].posture !== "reared") act(r, "rear_up", {}); const t1 = Math.max(A.t, B.t); for (const r of [a, b]) if (rs[r].t < t1 - 1e-6) act(r, idleClip(r), { for: t1 - rs[r].t }); };
			// side by side to `end` (the lead's spot) and round to face yaw1, as one; `by`: [x, z] metres out of the straight way in the middle of it
			const by = V(st.by?.[0] || 0, 0, st.by?.[1] || 0);
			const move = (end, yaw1, way, dur0) => {
				if (A.p.distanceTo(end) < 0.004 && Math.abs(Math.sin((A.yaw - yaw1) / 2)) < 0.01) return;
				const apart = B.p.distanceTo(A.p.clone().add(rot(0.07, 0, A.yaw))); if (apart > 0.02) bad(`${a} and ${b} are not side by side (${(apart * 100).toFixed(1)} cm off)`);
				together(); const t0 = Math.max(A.t, B.t), yaw0 = A.yaw, dy0 = Math.atan2(Math.sin(yaw1 - yaw0), Math.cos(yaw1 - yaw0)), dy = way === "left" && dy0 < 0 ? dy0 + 2 * Math.PI : way === "right" && dy0 > 0 ? dy0 - 2 * Math.PI : dy0;
				const pb = end.clone().add(rot(0.07, 0, yaw1)), m0 = A.p.clone().add(B.p).multiplyScalar(0.5), m1 = end.clone().add(pb).multiplyScalar(0.5), dur = dur0 ?? Math.max(1.2, Math.abs(dy) * 1.5, m0.distanceTo(m1) / 0.06), u = (t) => { const x = Math.max(0, Math.min(1, (t - t0) / dur)); return x * x * (3 - 2 * x); };
				for (const [r, sg] of [[a, -1], [b, 1]]) {
					addSeg(r, { t0, t1: t0 + dur, kind: "walk", clip: "carry_pair", tau: (t) => t - t0, pos: (t) => m0.clone().lerp(m1, u(t)).addScaledVector(by, Math.sin(Math.PI * u(t))).add(rot(0.035 * sg, 0, yaw0 + dy * u(t))), yaw: (t) => yaw0 + dy * u(t), path: [rs[r].p.clone(), r === a ? end : pb], pair: true });
					rs[r].p.copy(r === a ? end : pb); rs[r].yaw = yaw1; rs[r].holdClip = null;
				}
			};
			if (k && !has) {
				move(toBowl(st.from * DEG), st.from * DEG, st.wayIn);
				const f0 = posOf(k, A.t).y, hy = grabY(k, H, f0, A.p.y), { seg: g, t } = bend(a, "pick_up", hy); bend(b, "pick_up", hy);
				objPush(k, { t0: t, mode: "held", rat: a, hand: "both", off: off.clone(), lift: [t, g.t1 + 0.2, f0] });
				hold(a, k, t - 0.2, Infinity); hold(b, k, t - 0.2, Infinity); A.holding = k;
			}
			const yaw1 = st.face * DEG;
			if (st.helpers) OBJ[k].at(-1).helpers = st.helpers; // (who stands by below and puts its paws under it as it comes past)
			if (st.rest) OBJ[k].at(-1).rest = st.rest; // ([x0, x1, z0, z1] of what it is slid across: only over the edges is it lifted)
			move(st.at ? place(st.at).p.clone() : toBowl(yaw1, place(st.down).p.clone()), yaw1, st.way, st.dur);
			if (st.down) {
				const iv = OBJ[k].at(-1), q = place(st.down).p.clone(), hy = grabY(k, H, q.y, A.p.y), { seg: g, t } = bend(a, "put_down", hy); bend(b, "put_down", hy); iv.lower = [g.t0 - 0.1, t, q.y];
				objPush(k, { t0: t, mode: "at", p: q, yaw: place(st.down).yaw || 0 }); letGo(a, k, t + 0.1); letGo(b, k, t + 0.1); A.holding = null;
			}
		},
		// {rat, turn: clip, tau, face, with?: tool}: holds still at one moment of a clip and turns on the spot (a skimmer full of noodles)
		turn(st, start) {
			const S = rs[st.rat]; S.t = Math.max(S.t, start); const t0 = S.t, y0 = S.yaw, y1 = st.face * DEG, dy = Math.atan2(Math.sin(y1 - y0), Math.cos(y1 - y0)), dur = st.for ?? Math.max(0.8, Math.abs(dy) * 0.75);
			const seg = { t0, t1: t0 + dur, kind: "act", clip: st.turn, once: true, tau: () => st.tau, p: S.p.clone(), yaw: (t) => { const x = Math.max(0, Math.min(1, (t - t0) / (dur * 0.9))); return y0 + dy * x * x * (3 - 2 * x); } };
			addSeg(st.rat, seg); S.yaw = y1; S.lastAct = seg; S.posture = postureOf(st.turn) || S.posture;
			if (st.with) objPush(st.with, { t0, mode: "held", rat: st.rat, hand: meta[st.turn].tool?.side || "R", wield: true });
		},
		// {roll: thing, rat, to: place}: nudged along the counter with the nose and paws, rolling (eggs, tomatoes)
		roll(st, start) { shove(st, start, "roll", "egg_roll", meta.egg_roll.egg.ahead - meta.egg_roll.egg.radius, true); },
		// {slide: thing, rat, to: place}: a bowl pushed along with both paws
		slide(st, start) { shove(st, start, "slide", "tip_bin", meta.tip_bin.pushDist - meta.tip_bin.station.r, false); },
		// {drop: thing, into: container, slot | to: place, rat, on: event of its last act | "now"}: let go over a bowl or a pan
		drop(st, start) {
			const S = rs[st.rat], now = st.on === "now" ? (S.t = Math.max(S.t, start), act(st.rat, "reared_idle", { for: 0.9 })) : null, t0 = now ? now.t0 + 0.4 : S.lastAct ? evTime(S.lastAct, st.on || "release") + (st.delay || 0) : Math.max(S.t, start), was = ivAt(st.drop, t0);
			const ev = (meta[S.lastAct?.clip]?.events || []).find((e) => e.name === (st.on || "release"));
			let p0 = was.mode === "held" ? null : objPosAt(st.drop, t0);
			if (ev?.at) p0 = S.lastAct.p.clone().add(V(...ev.at).applyAxisAngle(UP, S.yaw));
			if (!p0) { const P = paws(was.rat, SEG[was.rat].at(-1).clip, t0 - S.lastAct.t0), T = P.tool && was.wield ? P.tool.pos : P.mid; p0 = T.clone().applyAxisAngle(UP, S.lastAct.yaw(t0)).add(S.lastAct.p); }
			const end = st.into ? slotAt(st.into, st.slot, t0) : rest(st).p, far = Math.hypot(end.x - p0.x, end.z - p0.z);
			if (far > (st.far ?? DROP_MAX)) bad(`${st.drop} flies ${(far * 100).toFixed(0)} cm into ${st.into || st.to}`);
			const dur = st.dur ?? Math.max(0.16, Math.sqrt(2 * Math.max(0.01, p0.y - end.y) / 9.8) + far * 1.6);
			for (const c of CREW) if (c.tool === st.drop && c.t1 === Infinity) c.t1 = t0;
			if (st.into && was.mode === "held" && isTool(st.drop) && !st.lift && !st.over) objPush(st.drop, { t0, mode: "in", in: st.into, slot: st.slot || [0, 0, 0], ...(st.slotRot ? { rot: new THREE.Quaternion().setFromEuler(new THREE.Euler(...st.slotRot.map((v) => v * DEG))) } : {}) }); // (a tool is not let fall: the paws lay it there, see passOn in director.js)
			else if (st.into) { objPush(st.drop, { t0, mode: "path", p0, inTo: st.into, slot: st.slot || [0, 0, 0], dur, arc: st.arc ?? far * 0.35, ...(st.lift ? { lift: st.lift, by: st.rat, ...(st.slotRot ? { rot: new THREE.Quaternion().setFromEuler(new THREE.Euler(...st.slotRot.map((v) => v * DEG))) } : {}) } : {}), ...(st.over ? { over: { v: st.over, slot: was.slot || [0, 0, 0] } } : {}) }); objPush(st.drop, { t0: t0 + dur, mode: "in", in: st.into, slot: st.slot || [0, 0, 0], ...(st.slotRot ? { rot: new THREE.Quaternion().setFromEuler(new THREE.Euler(...st.slotRot.map((v) => v * DEG))) } : {}) }); }
			else { const r = rest(st); objPush(st.drop, { t0, mode: "path", p0, p1: r.p, dur, arc: st.arc ?? far * 0.35 }); objPush(st.drop, { ...r, t0: t0 + dur }); }
			if (S.holding === st.drop) S.holding = null;
		},
		// {split: egg, part, to: partner, rat: lead, on, key}: one half stays with the partner
		split(st) {
			const seg = rs[st.rat].lastAct, ts = evTime(seg, st.on || "split") + (st.delay || 0);
			if (!st.to) { objPush(st.part, { t0: ts, mode: "frames", rat: st.rat, seg, key: st.key || "partner" }); return; }
			// the partner straightens up with its half as soon as it has it
			const B = rs[st.to]; B.lastAct.t1 = B.t = ts;
			for (const c of CREW) if (c.rat === st.to && c.tool === st.split && c.t1 > ts) c.t1 = ts;
			objPush(st.part, { t0: ts, mode: "held", rat: st.to, hand: "both", apart: st.split }); hold(st.to, st.part, ts - 0.1, Infinity); B.holding = st.part;
			act(st.to, "reared_idle", { for: Math.max(0.5, seg.t1 - ts) });
		},
		// {state: thing, is: state, rat?, on?: event, frac?, delay?}
		state(st, start) { const S = st.rat && rs[st.rat], t = S?.lastAct ? evTime(S.lastAct, st.on || "contact", st.frac ?? 0.6) : S ? Math.max(S.t, start) : start; (OST[st.state] ||= [{ t: 0 }]).push({ t: t + (st.delay || 0), state: st.is }); },
		// {fill: vessel, rat, from, to, on, until}: its level between two events of the rat's act
		fill(st, start) { const la = rs[st.rat]?.lastAct, a = la ? evTime(la, st.on || "contact", 0.3) : start, b = la && st.until ? evTime(la, st.until, 0.9) : a + (st.dur ?? 1.5); (FILLS[st.fill] ||= []).push({ t0: a, t1: Math.max(a + 0.05, b), from: st.fromLevel ?? 1, to: st.toLevel ?? 0 }); },
		wait(st, start) { const S = rs[st.rat]; act(st.rat, idleClip(st.rat), { for: st.wait, start: Math.max(S.t, start) }); },
		sync(st, start) { const t = Math.max(start, ...st.sync.map((r) => rs[r].t)); for (const r of st.sync) if (t > rs[r].t + 1e-6) act(r, idleClip(r), { for: t - rs[r].t }); },
		cue(st, start) { cues[st.cue] = Math.max(start, ...(st.rats || [st.rat]).filter((r) => rs[r]).map((r) => rs[r].t)); },
	};
	// the tool of an act, in the lead's paws by the clip's own track. Before it: lying ready under the paws (at: "auto"), in
	// the paws from the start (at: "hand"), or wherever it was left. After it: back down there; {keep: "ready"}: stays in the
	// paws, the rat waits with it; {keep: true}: held in front of the chest; {lean: vessel}: left in the pan, on its rim
	const READY = [];
	function tool(st, crew, seg, clip) {
		const k = st.tool, L = OBJ[k], lead = crew[0], S = rs[lead]; if (!L) { bad(`no object ${k}`); return; }
		const was = ivAt(k, seg.t0), p = S.p, yaw = S.yaw, tau0 = seg.tau(seg.t0), len = clipLen(clip), tau1 = meta[clip]?.loop === false ? Math.min(len, seg.t1 - seg.t0) : (seg.t1 - seg.t0 + tau0) % len, side = meta[clip]?.tool?.side || "R";
		if (L.length === 1 && objects[k].at === "auto") Object.assign(L[0], under(lead, clip, tau0, k, p, yaw), { mode: "at" });
		else if (L.length === 1 && objects[k].at === "hand") { Object.assign(L[0], { mode: "held", rat: lead, hand: side, wield: true }); READY.push({ rat: lead, k, t0: 0, clip, tau: tau0 }); }
		else if (L.length === 1 && objects[k].at?.lean) Object.assign(L[0], lean(k, lead, clip, tau0, p, yaw, objects[k].at.lean));
		else if (was.mode === "at") { const T = toolOf(k, lead, clip, tau0), q = T && T.pos.clone().applyAxisAngle(UP, yaw).add(p); if (q) { const d = Math.hypot(q.x - was.p.x, q.z - was.p.z); if (d > (st.reach ?? 0.06)) bad(`${k} lies ${(d * 100).toFixed(0)} cm from the paws that take it (${clip})`); } }
		if (was.mode === "held" && was.rat !== lead) bad(`${k} is in ${was.rat}'s paws, not ${lead}'s`);
		for (const c of CREW) if (c.tool === k && c.t1 === Infinity) c.t1 = seg.t0;
		objPush(k, { t0: seg.t0, mode: "held", rat: lead, ...(isTool(k) && !meta[clip]?.tool ? { hand: "both" } : { hand: side, wield: true }), ...(st.tip ? { tip: st.tip, ...(cfg.rims?.[st.on] ? { onto: st.on } : {}) } : {}) }); // (a clip that does not work with a tool: it is just held)
		if (st.keep === "ready") { READY.push({ rat: lead, k, t0: seg.t1, clip, tau: st.readyAt ?? 0 }); S.holding = null; }
		else if (st.keep) { objPush(k, { t0: seg.t1, mode: "held", rat: lead, hand: "both", ...(was.off ? { off: was.off.clone() } : {}) }); S.holding = k; for (const r of was.off ? crew : [lead]) hold(r, k, seg.t1, Infinity); }
		else if (st.gone) { /* a drop follows */ }
		else objPush(k, { ...(st.lean ? lean(k, lead, clip, tau1, p, yaw, st.lean) : st.to ? rest(st) : was.mode === "in" ? was : under(lead, clip, tau1, k, p, yaw)), t0: seg.t1 });
		const gl = meta[clip]?.crew?.gripLocal;
		crew.slice(1).forEach((r, i) => { const e = gl?.[i], pw = e ? (Array.isArray(e[0]) ? e : [e, e]).map((a) => V(...a).sub(V(...(objects[k].slip || [0, 0, 0])))) : null; CREW.push({ rat: r, t0: seg.t0 + 0.25, t1: seg.t1 - 0.2, tool: k, rim: st.rim, grip: [].concat(st.grips?.[i + 1] ?? meta[clip]?.crew?.grips?.[i + 1] ?? i + 1)[0], paws: pw }); });
	}
	// a tool left in a pan as the clip has it, tipped about its working end until its shaft lies on the rim.
	// cfg.vessels: {wok: {r: rim radius, h: rim height above its place}}
	function lean(k, id, clip, tau, p, yaw, vessel) {
		const T = toolOf(k, id, clip, tau), rim = cfg.rims?.[vessel], ves = rim ? { r: rim[0], h: rim[1] } : cfg.vessels[vessel], c = posOf(vessel, rs[id].t), b = boxOf(k);
		const q0 = new THREE.Quaternion().setFromAxisAngle(UP, yaw).multiply(T.quat), o = T.pos.clone().applyAxisAngle(UP, yaw).add(p), d = V(0, 1, 0).applyQuaternion(q0);
		const L = isTool(k) ? [b.min.y, b.max.y] : [0, 0], tip = o.clone().addScaledVector(d, Math.abs(L[1]) > Math.abs(L[0]) ? L[1] : L[0]);
		const back = o.clone().sub(tip), h = V(back.x, 0, back.z).normalize(), m = V(tip.x - c.x, 0, tip.z - c.z), B = m.dot(h), s = -B + Math.sqrt(Math.max(0, B * B - m.lengthSq() + ves.r * ves.r)); // how far to the rim
		const want = V(h.x * s, c.y + ves.h + 0.008 - tip.y, h.z * s).normalize(), turnQ = new THREE.Quaternion().setFromUnitVectors(back.clone().normalize(), want);
		const pos = tip.clone().add(back.applyQuaternion(turnQ)), quat = turnQ.multiply(q0);
		return { mode: "in", in: vessel, slot: pos.sub(c).toArray(), rot: quat };
	}
	function shove(st, start, key, clip, reach, rolls) {
		const k = st[key], S = rs[st.rat]; S.t = Math.max(S.t, start);
		const b = boxOf(k), r = (b.max.x - b.min.x) / 2, o = posOf(k, S.t), to = rest(st).p, d = to.clone().sub(o).setY(0), L = d.length(); if (L < 0.004) return;
		d.divideScalar(L); const dist = reach + r, face = Math.atan2(d.x, d.z) / DEG;
		go(st.rat, onFloor(o.clone().addScaledVector(d, -dist), S.p.y), { start, face, skip: [k] });
		if (S.posture === "reared") act(st.rat, "settle", {});
		const t0 = S.t, end = onFloor(to.clone().addScaledVector(d, -dist), S.p.y);
		for (const x of things(t0, o.y, [k])) for (let i = 0; i <= 20; i++) { const q = o.clone().lerp(to, i / 20), g = toThing(q.x, q.z, x) - r; if (g < 0) { bad(`${k} would go through ${x.id}`); break; } }
		walkLeg(st.rat, S.p.clone(), end, { pts: [S.p.clone(), end], clip, start: t0, speed: st.speed || 1, exact: true });
		objPush(k, { t0, mode: "front", rats: [st.rat], dist, dir: d.clone(), roll: rolls ? r : 0, p0: o.clone() });
		objPush(k, { ...rest(st), t0: S.t });
	}

	// ---------- run: always the step that can start first ----------
	// A walk that somebody blocks is put off: undone, and tried again when another task has moved on (who stands there may
	// have left by then). Only when nobody else can do anything either is it an error.
	const keep = () => ({ rs: Object.fromEntries(ids.map((id) => { const S = rs[id]; return [id, { ...S, p: S.p.clone() }]; })), seg: Object.fromEntries(ids.map((id) => [id, SEG[id].length])), look: LOOK.length, crew: CREW.length });
	const undo = (k) => { for (const id of ids) { const { p, ...r } = k.rs[id]; Object.assign(rs[id], r); rs[id].p.copy(p); SEG[id].length = k.seg[id]; } LOOK.length = k.look; CREW.length = k.crew; };
	let moves = 0;
	const tasks = (cfg.tasks || []).map((t) => ({ ...t, i: 0, t: t.at ?? 0, touched: new Set() })), known = new Set(tasks.map((t) => t.id));
	const ready = (T) => {
		if (T.i === 0) for (const a of T.after || []) { if (known.has(a) ? ends[a] == null : cues[a] == null) return null; }
		const st = T.steps[T.i]; if (st?.after && [].concat(st.after).some((a) => (known.has(a) ? ends[a] : cues[a]) == null)) return null;
		const start = Math.max(T.t, st?.at0 ?? 0, ...(T.i === 0 ? (T.after || []).map((a) => ends[a] ?? cues[a] ?? 0) : [0]), ...(st?.after ? [].concat(st.after).map((a) => ends[a] ?? cues[a]) : [0]));
		return { start, key: Math.max(start, ...stepRats(st || {}).map((r) => rs[r].t)) };
	};
	const VK = ["has", "swing", "crew", "pick", "put", "give", "turn", "roll", "slide", "drop", "split", "state", "fill", "wait", "sync", "cue", "stepBack", "go", "do"]; // (a crew step also has a `do`)
	const T00 = performance.now(), slow = {}; // slow: how long each step was thought about, all tries together (ms)
	for (;;) {
		if (performance.now() - T00 > 200000) { SRC = "compile"; bad("took over three minutes: stopped"); break; }
		let best = null;
		for (const T of tasks) { if (T.done || T.blocked === moves) continue; const r = ready(T); if (r && r.key > (cfg.until ?? Infinity)) continue; if (r && (!best || r.key < best.key - 1e-6)) best = { T, ...r }; }
		mayWait = !!best;
		if (!best) { for (const T of tasks) if (!T.done && T.blocked === moves) { const r = ready(T); if (r && r.key > (cfg.until ?? Infinity)) continue; if (r && (!best || r.key < best.key - 1e-6)) best = { T, ...r }; } } // stuck: do the first of them and say what is wrong
		if (!best && cfg.until) break; // (only the beginning, for a quick look)
		if (!best) { const left = tasks.filter((t) => !t.done); if (left.length) { SRC = left[0].id; bad(`waits for something that never happens: ${left.map((t) => `${t.id}#${t.i} after ${JSON.stringify(t.i ? t.steps[t.i]?.after : t.after)}`).join("; ")}`); } break; }
		const { T, start } = best, before = keep(), t00 = T.t; T.t = start;
		if (T.i === 0) for (const o of tasks) if (o !== T && !o.done && o.i > 0 && !o.steps[o.i].after) { // called away in the middle of another task (which is not waiting for anything): what it left there comes much too late
			const r = stepRats(T.steps[0]).find((q) => o.touched.has(q) && o.steps.slice(o.i).some((x) => x.go !== undefined && x.rat === q)); if (r) { SRC = T.id; bad(`calls ${r} away from ${o.id} at ${start.toFixed(0)} s (${o.id} has ${o.steps.length - o.i} steps to go)`); }
		}
		const st = T.steps[T.i++];
		SRC = `${T.id}#${T.i - 1}`; setSrc(SRC); const tm = performance.now(), key = SRC, spent = () => { slow[key] = (slow[key] || 0) + performance.now() - tm; };
		const verb = VK.find((v) => st[v] !== undefined);
		if (!verb) bad(`no such step: ${JSON.stringify(st)}`);
		else { const miss = [st.rat, ...(st.crew || [])].filter((r) => r && !rs[r]); if (miss.length) bad(`no rat ${miss}`); else { try { VERBS[verb](st, start); } catch (e) { if (e === LATER) { spent(); undo(before); T.i--; T.t = t00; T.blocked = moves; continue; } bad(`${verb} failed: ${e.message}`); } for (const r of stepRats(st)) T.touched.add(r); } }
		moves++; spent();
		if (st.as) cues[st.as] = Math.max(start, ...stepRats(st).map((r) => rs[r].t));
		if (T.i >= T.steps.length) { T.done = true; ends[T.id] = Math.max(T.t, ...[...T.touched].map((r) => rs[r].t)); }
	}
	SRC = "loop_close"; setSrc(SRC);
	const last = Math.max(0, ...ids.map((id) => rs[id].t));
	// {cut: true}: nobody goes home, the picture goes dark at the end and the next round begins
	for (const id of ids) { const S = rs[id], h = place(R_[id].home || id); if (!cfg.cut && S.t < CYCLE - 8 && S.p.distanceTo(h.p) > 0.01) go(id, h.p, { face: h.yaw / DEG }); if (S.t < CYCLE) act(id, idleClip(id), { for: CYCLE - S.t }); }
	if (last > CYCLE) bad(`the script runs ${last.toFixed(0)} s, longer than the ${CYCLE} s cycle`);
	for (const c of CREW) if (c.t1 === Infinity) c.t1 = CYCLE;
	for (const w of READY) { // whoever waits with its tool in its paws keeps the pose of the clip it is for, and breathes
		const L = OBJ[w.k], n = L.find((iv) => iv.t0 > w.t0 + 1e-6), t1 = n ? n.t0 : CYCLE, A = clipLen(w.clip) - 0.01;
		for (const s of SEG[w.rat]) {
			if (s.t1 <= w.t0 + 1e-6 || s.t0 >= t1 - 1e-6) continue;
			if (s.kind === "walk" || s.kind === "hop") { SRC = `${w.rat} @${s.t0.toFixed(0)}`; bad(`walks off with ${w.k} in working pose`); break; }
			if (s.kind === "idle" || STILL.test(s.clip)) Object.assign(s, { kind: "act", clip: w.clip, once: true, hold: true, tau: (t) => Math.min(A, w.tau + 0.05 * (1 - Math.cos((t - s.t0) * 1.7))) });
		}
	}
	setSrc(null);
	const tracks = {}; // the tool of every working clip, in the frame of the rat that works with it
	for (const k in OBJ) for (const iv of OBJ[k]) if (iv.wield) for (const s of SEG[iv.rat]) { if (s.t1 <= iv.t0 || s.t0 >= (iv.t1 ?? CYCLE) || !meta[s.clip]?.tool) continue; tracks[iv.rat + ":" + s.clip] ||= Array.from({ length: Math.round(clipLen(s.clip) * 30) + 1 }, (_, i) => toolOf(k, iv.rat, s.clip, Math.min(i / 30, clipLen(s.clip) - 1e-3))); }
	// a spoon that a clip turns end over end from one frame to the next is turned in half a second, about the paws that hold it
	for (const key in tracks) {
		const T = tracks[key], [id, clip] = key.split(":"), n = T.length;
		for (let i = 0; i + 1 < n; i++) {
			if (!T[i] || !T[i + 1] || (T[i].quat.angleTo(T[i + 1].quat) < 1 && T[i].pos.distanceTo(T[i + 1].pos) < 0.05)) continue;
			const a = Math.max(0, i - 5), b = Math.min(n - 1, i + 11), at = (k) => paws(id, clip, Math.min(k / 30, clipLen(clip) - 1e-3)).mid.clone(), dir = (q) => V(0, 1, 0).applyQuaternion(q), A = T[a], B = T[b], sA = at(a).sub(A.pos).dot(dir(A.quat)), sB = at(b).sub(B.pos).dot(dir(B.quat)); // sA, sB: how far along the shaft the paws are
			const oA = A.pos.clone().addScaledVector(dir(A.quat), sA).sub(at(a)), oB = B.pos.clone().addScaledVector(dir(B.quat), sB).sub(at(b));
			for (let k = a + 1; k < b; k++) { let u = (k - a) / (b - a); u = u * u * (3 - 2 * u); const q = A.quat.clone().slerp(B.quat, u); T[k] = { ...T[k], quat: q, pos: at(k).add(oA.clone().lerp(oB, u)).addScaledVector(dir(q), -(sA + (sB - sA) * u)) }; }
			i = b;
		}
	}
	// where on the tool its paws are, in the tool's own frame
	for (const key in tracks) { const [id, clip] = key.split(":"); tracks[key].forEach((x, i) => { if (!x) return; const P = paws(id, clip, Math.min(i / 30, clipLen(clip) - 1e-3)), q = x.quat.clone().invert(); x.L = P.L.clone().sub(x.pos).applyQuaternion(q); x.R = P.R.clone().sub(x.pos).applyQuaternion(q); });
		for (const hs of ["L", "R"]) { // where a clip whirls a long tool round faster than its paws follow, they stay on the handle
			const T = tracks[key].filter(Boolean), off = (x) => Math.hypot(x[hs].x, x[hs].z), med = T.map(off).sort((a, b) => a - b)[T.length >> 1]; if (!(med < 0.01)) continue;
			for (const x of T) { const o = off(x), m = med + 0.005; if (o > m) { x[hs].x *= m / o; x[hs].z *= m / o; x.held = true; } }
		}
	}
	// nobody stands about with its nose in something (what a working clip touches is the business of the mesh check)
	if (!kept) for (const id of ids) {
		const seen = new Set();
		for (const s of SEG[id]) {
			if (s.kind !== "act" || s.t1 - s.t0 < 0.4 || s.turning || !(STILL.test(s.clip) || /^(groom|sniff|stretch|scratch|nap|look|take_break)/.test(s.clip))) continue;
			const t = (s.t0 + Math.min(s.t1, s.t0 + 20)) / 2, q = poseAt(id, t), mine = held(id, t); if (s.t1 - s.t0 > 1.3) q.nose = BODY.up; // (it waits on its haunches where its nose would be in something: director.js, onHaunches)
			for (const o of things(t, q.p.y)) { if (o.flat || mine.includes(o.id) || seen.has(o.id)) continue; const g = capToThing(q, o); if (g < (q.nose === BODY.nose ? -0.012 : -0.03)) { seen.add(o.id); SRC = "wait"; bad(`${id} waits at (${q.p.x.toFixed(2)}, ${q.p.z.toFixed(2)}) at ${t.toFixed(0)} s with its ${q.nose === BODY.nose ? "nose" : "body"} ${(-g * 100).toFixed(1)} cm into ${o.id}`); } }
		}
	}
	return { problems, slow, ways: took, kept: !!kept, trace, tracks, ends, cues, last, bend, lean, floorAt, loadAt, cap, load, findWay, armful, poseAt, gapRats, things, nearby, capToThing, paws, len: clipLen, meta };
}
