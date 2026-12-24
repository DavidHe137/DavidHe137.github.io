// Is everything that is held in somebody's paws, everything that lies somewhere lying on something, and does nothing jump?
// Runs in the kitchen page, frame by frame (30 a second), with the exact mesh check of check_page.js every `step` seconds.
//   grip      a held thing further than 6 mm from every paw that should hold it (or a partner's paws off the shared tool)
//   rest      a thing that lies more than 3 mm above what is under it, or whose middle is not over what carries it
//   foot      a rat that stands still with a foot over nothing
//   handoff   a thing that moves more than 12 mm in the frame in which it changes hands
//   jump      a thing or a rat that moves more than 5 cm in one frame
import * as THREE from "three";
import * as C from "./check_page.js";

const v = new THREE.Vector3(), w = new THREE.Vector3(), DOWN = new THREE.Vector3(0, -1, 0), r3 = (x) => Math.round(x * 1000) / 1000, arr = (p) => [r3(p.x), r3(p.y), r3(p.z)];
const SOFT = 0.014, LIM = { grip: 0.006, partner: 0.012, rest: 0.003, foot: 0.012, handoff: 0.012, jump: 0.05 };
let D, E;

export async function setup(opts = {}) {
	E = window.__engine; D = E.director;
	return C.init(opts);
}

const stateAt = (k, t) => { let s = D.schedule.states[k]?.[0]?.state; for (const e of D.schedule.states[k] || []) if (e.t <= t) s = e.state; return s; };
const sideOf = (n) => (/[._]?L(\d|$|\.|_)|\.L/.test(n) ? "L" : "R");
// how far each front paw of a rat is from a thing (metres to its surface; 0 when touching or inside)
export function pawGaps(R, parts) {
	const out = { L: Infinity, R: Infinity };
	for (const c of R.caps) {
		if (!c.paw) continue;
		const s = sideOf(c.name);
		for (const P of parts) for (const q of [c.a, c.b]) { const d = C.signedDist(P, q, 0.2); if (d != null) out[s] = Math.min(out[s], Math.max(0, d - c.r)); }
	}
	return out;
}
function rests(k, parts, W, t, out) {
	const verts = [];
	for (const P of parts) { const p = P.geom.attributes.position; for (let i = 0; i < p.count; i++) verts.push(new THREE.Vector3().fromBufferAttribute(p, i).applyMatrix4(P.mesh.matrixWorld)); }
	if (!verts.length) return;
	let lo = Infinity; const c = new THREE.Vector3(); for (const p of verts) { lo = Math.min(lo, p.y); c.add(p); } c.divideScalar(verts.length);
	const foot = verts.filter((p) => p.y < lo + 0.004), step = Math.max(1, Math.floor(foot.length / 80)), box = new THREE.Box3().setFromPoints(foot).expandByScalar(0.02);
	const rc = new THREE.Raycaster(); rc.layers.enableAll(); rc.firstHitOnly = true; rc.far = 0.3;
	const targets = W.statics.filter((P) => P.box.intersectsBox(box)).map((P) => P.mesh).concat(W.objs.filter((P) => P.key !== k && P.box.intersectsBox(box) && ["at", "in"].includes(C.ivAt(P.key, t)?.mode)).map((P) => P.mesh), W.glassSupport);
	let gap = Infinity; const on = [];
	for (let i = 0; i < foot.length; i += step) { rc.set(v.set(foot[i].x, foot[i].y + 0.01, foot[i].z), DOWN); const h = rc.intersectObjects(targets, false)[0]; if (!h) continue; const g = foot[i].y - h.point.y; gap = Math.min(gap, g); if (g < 0.005) on.push(foot[i]); }
	if (gap > LIM.rest) { out.push({ t, kind: "rest", a: "obj:" + k, b: "air", depth: Math.min(1, gap), at: arr(c), note: `lies ${isFinite(gap) ? (gap * 1000).toFixed(0) + " mm" : "far"} above what is under it` }); return; }
	rc.set(v.copy(c), DOWN); rc.far = 0.045; if (D.objects[k].holder && rc.intersectObjects(targets, false)[0]) return; // (a ladle lies on its cup and the end of its handle: fine as long as it does not stick out over an edge)
	for (let a = 0; a < 8; a++) { w.set(Math.cos(a * Math.PI / 4), 0, Math.sin(a * Math.PI / 4)); let far = -Infinity; for (const p of on) far = Math.max(far, v.subVectors(p, c).dot(w)); if (far < -0.006) { out.push({ t, kind: "rest", a: "obj:" + k, b: "edge", depth: -far, at: arr(c), note: `its middle is ${(-far * 1000).toFixed(0)} mm beyond what carries it` }); return; } }
}

// a rat that sits or lies down presses its belly and its flank flat on what it is on: up to SOFT below its feet is no fault
const soft = (x) => x.kind === "rat_prop" && x.depth <= SOFT && /hips|spine|chest|thigh|upper_arm|forearm|tail/i.test(x.bone || "") && [x.a, x.b].some((q) => /^rat:/.test(q) && x.at[1] <= D.ratObjects[q.slice(4)].position.y + 0.003);

export async function run({ t0, t1, step = 0.5, first = true, mesh = true, focus = null }) { // focus: ids of rats and things, to look only at what concerns them (quicker)
	focus = focus?.length ? new Set(focus) : null; const ofUs = (x) => !focus || [x.a, x.b].some((q) => focus.has(String(q || "").replace(/^\w+:/, "")));
	const out = [], FPS = 30, dt = 1 / FPS, n = Math.round((t1 - t0) * FPS), every = Math.max(1, Math.round(step * FPS)), last = {}, O = D.objects, sched = D.schedule.objects, todo = [];
	for (const k in sched) for (const g of sched[k]) if (g.mode === "at" && (g.t1 ?? 1e9) - g.t0 > 0.45) { if ((g.t0 >= t0 && g.t0 < t1) || (first && g.t0 <= t0 && (g.t1 ?? 1e9) > t0)) todo.push([Math.max(t0, g.t0) + 0.4, k]); }
	todo.sort((a, b) => a[0] - b[0]);
	D.setTime(t0);
	for (let i = 0; i <= n; i++) {
		const t = t0 + i * dt;
		if (i) D.update(dt);
		for (const k in O) {
			const iv = C.ivAt(k, t), h = O[k].holder, L = (last[k] ||= { p: h.position.clone(), iv, vis: h.visible }), d = L.p.distanceTo(h.position), st = stateAt(k, t);
			if (i && h.visible && L.vis && st !== "gone" && L.st !== "gone") {
				if (iv !== L.iv && d > LIM.handoff) out.push({ t, kind: "handoff", a: "obj:" + k, b: iv.rat ? "rat:" + iv.rat : iv.mode, depth: d, at: arr(h.position), note: `${L.iv.mode}${L.iv.rat ? " " + L.iv.rat : ""} -> ${iv.mode}${iv.rat ? " " + iv.rat : ""}` });
				else if (d > LIM.jump) out.push({ t, kind: "jump", a: "obj:" + k, b: iv.mode, depth: d, at: arr(h.position) });
			}
			L.p.copy(h.position); L.iv = iv; L.vis = h.visible; L.st = st;
		}
		for (const [id, r] of Object.entries(D.ratObjects)) { const L = (last["r" + id] ||= r.position.clone()), d = L.distanceTo(r.position); if (i && d > LIM.jump) out.push({ t, kind: "jump", a: "rat:" + id, b: "", depth: d, at: arr(r.position) }); L.copy(r.position); }
		const due = todo.length && todo[0][0] <= t;
		if (i % every && !due) continue;
		E.scene.updateMatrixWorld(true);
		if (mesh && i % every === 0) for (const x of C.sample(t, { focus })) if (!x.allowed && !soft(x)) out.push({ ...x, t });
		const W = C.world(), by = {}; for (const P of W.objs) (by[P.key] ||= []).push(P);
		while (todo.length && todo[0][0] <= t) { const [, k] = todo.shift(); if (by[k] && C.ivAt(k, t).mode === "at") rests(k, by[k], W, t, out); }
		if (i % every) continue;
		const rat = Object.fromEntries(W.rats.map((R) => [R.id, R])); for (const R of W.rats) C.poseRat(R);
		for (const k in by) { // held things
			const iv = C.ivAt(k, t); if (iv.mode !== "held" || stateAt(k, t) === "gone" || t - iv.t0 < 0.1 || O[k].mouth) continue;
			const g = pawGaps(rat[iv.rat], by[k]), best = Math.min(g.L, g.R);
			if (best > LIM.grip) out.push({ t, kind: "grip", a: "obj:" + k, b: "rat:" + iv.rat, depth: Math.min(1, best), at: arr(O[k].holder.position), note: `no paw nearer than ${(best * 1000).toFixed(0)} mm` });
			else if (!iv.wield && Math.max(g.L, g.R) > 0.02 && O[k].holder.position.y > 0) out.push({ t, kind: "grip", a: "obj:" + k, b: "rat:" + iv.rat, depth: Math.min(1, Math.max(g.L, g.R)), at: arr(O[k].holder.position), note: `one paw ${(Math.max(g.L, g.R) * 1000).toFixed(0)} mm off` });
		}
		for (const c of D.schedule.crew || []) { // partners on a shared tool
			if (c.sides || t < c.t0 + 0.35 || t > c.t1 - 0.35 || !by[c.tool]) continue;
			const g = pawGaps(rat[c.rat], by[c.tool]), best = Math.min(g.L, g.R); if (best > LIM.partner) out.push({ t, kind: "grip", a: "obj:" + c.tool, b: "rat:" + c.rat, depth: Math.min(1, best), at: arr(O[c.tool].holder.position), note: `partner's paws ${(best * 1000).toFixed(0)} mm off` });
		}
		const rc = new THREE.Raycaster(); rc.layers.enableAll(); rc.firstHitOnly = true; rc.far = 0.3;
		for (const R of W.rats) { // feet
			const s = D.stateOf(R.id, t); if (s.airborne || s.inside || s.kind === "walk" || s.kind === "hop") continue;
			R.foot ||= (() => { const L = []; R.root.traverse((o) => { if (o.isBone && /^(toe|foot)/i.test(o.name)) L.push(o); }); return L; })();
			const y0 = R.root.position.y, bad = {};
			for (const b of R.foot) { b.getWorldPosition(v); if (v.y > y0 + 0.012) continue; const p = v.clone(); rc.set(w.copy(p).setY(y0 + 0.02), DOWN); const h = rc.intersectObjects(W.statics.filter((P) => P.box.min.x < p.x && P.box.max.x > p.x && P.box.min.z < p.z && P.box.max.z > p.z).map((P) => P.mesh).concat(W.glassSupport), false)[0], g = h ? y0 - h.point.y : 0.3; bad[sideOf(b.name)] = Math.min(bad[sideOf(b.name)] ?? 1, g); }
			for (const s2 in bad) if (bad[s2] > LIM.foot) out.push({ t, kind: "foot", a: "rat:" + R.id, b: "air", depth: Math.min(0.3, bad[s2]), at: arr(R.root.position), bone: "foot." + s2 });
		}
		if (i % (every * 6) === 0) await 0;
	}
	if (focus) out.splice(0, out.length, ...out.filter(ofUs));
	for (const x of out) x.doing = [x.a, x.b].filter((q) => /^rat:/.test(q || "")).map((q) => { const s = D.stateOf(q.slice(4), x.t); return s?.clip || s?.kind; }).join(", "); // the clip each rat is in
	return out;
}
// one line per thing that is wrong, with the stretch of time it is wrong for
export function merge(L, step = 0.5) {
	const by = new Map(), key = (x) => [x.kind, x.a, x.b, x.kind === "handoff" ? x.t : ""].join("|"), out = [];
	for (const x of L.slice().sort((a, b) => a.t - b.t)) { const k = key(x), g = by.get(k); if (g && x.t - g.t1 <= step * 2.2 + 1e-6) { g.t1 = x.t; g.n++; if (x.depth > g.depth) Object.assign(g, { depth: x.depth, tw: x.t, at: x.at, bone: x.bone, note: x.note, bMesh: x.bMesh, aMesh: x.aMesh, doing: x.doing }); } else { const q = { ...x, t0: x.t, t1: x.t, tw: x.t, n: 1 }; by.set(k, q); out.push(q); } }
	return out;
}
