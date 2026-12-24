// Is everything that is held in somebody's paws, everything that lies somewhere lying on something, and does nothing jump?
// Runs in the kitchen page, frame by frame (30 a second), with the exact mesh check of check_page.js every `step` seconds.
//   grip      a held thing further than 6 mm from every paw that should hold it (or a partner's paws off the shared tool)
//   through   a body part or a tool on both sides of the wall of a bowl, a pan or an eggshell (how deep something is inside such a
//             thing says nothing: that is never more than the wall is thick)
//   rest      a thing that lies more than 3 mm above what is under it, or whose middle is not over what carries it
//   foot      a rat that stands still with a foot over nothing
//   handoff   a thing that moves more than 12 mm in the frame in which it changes hands
//   jump      a thing or a rat that moves more than 5 cm in one frame
import * as THREE from "three";
import * as C from "./check_page.js";

const v = new THREE.Vector3(), w = new THREE.Vector3(), DOWN = new THREE.Vector3(0, -1, 0), r3 = (x) => Math.round(x * 1000) / 1000, arr = (p) => [r3(p.x), r3(p.y), r3(p.z)];
const SOFT = 0.014, LIM = { grip: 0.006, partner: 0.012, through: 0.006, rest: 0.003, foot: 0.012, handoff: 0.012, jump: 0.05 };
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
// ---------- walls: what is on the far side of one from the bone (or the shaft) it belongs to, has gone through it ----------
const THIN = /bowl|wok$|^pot$|compost|dish|colander/, isThin = (k, P) => THIN.test(k) || /shell/.test(P.label), ray = new THREE.Ray(), qa = new THREE.Vector3(), qb = new THREE.Vector3(), near = { point: new THREE.Vector3(), distance: 0, faceIndex: 0 };
function wallBetween(P, a, b) { // -> how far from `a` on the way to `b` there is a wall of P (metres), or null
	qa.copy(a).applyMatrix4(P.inv); qb.copy(b).applyMatrix4(P.inv).sub(qa); const l = qb.length(); if (l < 1e-6) return null;
	ray.set(qa, qb.divideScalar(l)); const h = P.bvh.raycastFirst(ray, THREE.DoubleSide); return h && h.distance < l ? h.distance * P.scale : null;
}
const toWall = (P, p) => { qa.copy(p).applyMatrix4(P.inv); return P.bvh.closestPointToPoint(qa, near) ? near.distance * P.scale : 0; };
function throughRat(R, P) {
	let worst = null; const ax = new THREE.Vector3(), seg = new THREE.Line3(), p = new THREE.Vector3();
	for (const c of R.caps) {
		if (c.paw || !c.box.intersectsBox(P.box)) continue;
		seg.set(c.a, c.b);
		for (const [m, i] of c.verts) {
			m.getVertexPosition(i, p); p.applyMatrix4(m.matrixWorld); if (!P.box.containsPoint(p)) continue;
			seg.closestPointToPoint(p, true, ax); if (wallBetween(P, ax, p) == null) continue;
			const d = toWall(P, p); if (d > (worst?.d ?? 0)) worst = { d, at: arr(p), bone: c.name };
		}
	}
	return worst;
}
const SHAFT = /spoon|ladle|chopsticks|whisk|spider|knife|brush/, shafts = {};
function shaftOf(k, parts) { // the middle line of a tool, in its own frame: 9 points from end to end
	if (shafts[k]) return shafts[k]; const inv = new THREE.Matrix4().copy(D.objects[k].holder.matrixWorld).invert(), pts = [];
	for (const P of parts) { const a = P.geom.attributes.position; for (let i = 0; i < a.count; i++) pts.push(new THREE.Vector3().fromBufferAttribute(a, i).applyMatrix4(P.mesh.matrixWorld).applyMatrix4(inv)); }
	const b = new THREE.Box3().setFromPoints(pts), s = b.getSize(new THREE.Vector3()), x = s.x > s.y && s.x > s.z ? "x" : s.y > s.z ? "y" : "z", N = 9, out = [];
	for (let i = 0; i < N; i++) { const lo = b.min[x] + s[x] * i / N, hi = lo + s[x] / N, q = pts.filter((p) => p[x] >= lo && p[x] <= hi); if (!q.length) continue; const m = new THREE.Box3().setFromPoints(q).getCenter(new THREE.Vector3()); out.push(m); }
	return (shafts[k] = out);
}
function throughTool(k, parts, P) {
	const L = shaftOf(k, parts).map((p) => p.clone().applyMatrix4(D.objects[k].holder.matrixWorld)); let worst = null;
	for (let i = 0; i + 1 < L.length; i++) {
		const h = wallBetween(P, L[i], L[i + 1]); if (h == null) continue; const at = L[i].clone().lerp(L[i + 1], h / L[i].distanceTo(L[i + 1]));
		let a = L[i].distanceTo(at), b = L[i + 1].distanceTo(at); for (let j = 0; j < i; j++) a += L[j].distanceTo(L[j + 1]); for (let j = i + 1; j + 1 < L.length; j++) b += L[j].distanceTo(L[j + 1]);
		const d = Math.min(a, b, P.box.max.y - at.y); if (d > (worst?.d ?? 0)) worst = { d, at: arr(at) };
	}
	const p = new THREE.Vector3(), c = new THREE.Vector3(), ax = new THREE.Vector3(), seg = new THREE.Line3(); // and what is wide about it: a net, a bowl, a blade
	for (const Q of parts) {
		const a = Q.geom.attributes.position, step = Math.max(1, Math.floor(a.count / 300));
		for (let i = 0; i < a.count; i += step) {
			p.fromBufferAttribute(a, i).applyMatrix4(Q.mesh.matrixWorld); if (!P.box.containsPoint(p)) continue;
			let best = Infinity; for (let j = 0; j + 1 < L.length; j++) { seg.set(L[j], L[j + 1]).closestPointToPoint(p, true, c); const e = c.distanceTo(p); if (e < best) { best = e; ax.copy(c); } }
			if (best < 0.006 || wallBetween(P, ax, p) == null) continue; const d = Math.min(toWall(P, p), P.box.max.y - p.y); if (d > (worst?.d ?? 0)) worst = { d, at: arr(p) };
		}
	}
	return worst;
}
// two vessels whose walls cross: how far below both their rims (a bowl tipped over the rim of the wok crosses nothing)
const RIMS = (await (await fetch("/content/scene/stage.json")).json()).rims || {}, edgesOf = {};
function throughShell(k, P, q, Q) {
	const E = (edgesOf[q + Q.label] ||= (() => { const a = Q.geom.attributes.position, ix = Q.geom.index, n = ix ? ix.count : a.count, out = [], seen = new Set(); for (let i = 0; i < n; i += 3) for (let e = 0; e < 3; e++) { const p = ix ? ix.getX(i + e) : i + e, r = ix ? ix.getX(i + (e + 1) % 3) : i + (e + 1) % 3, id = Math.min(p, r) + "_" + Math.max(p, r); if (!seen.has(id)) { seen.add(id); out.push([p, r]); } } return out; })());
	const a = Q.geom.attributes.position, w = []; for (let i = 0; i < a.count; i++) w.push(new THREE.Vector3().fromBufferAttribute(a, i).applyMatrix4(Q.mesh.matrixWorld));
	const hk = D.objects[k].holder, hq = D.objects[q].holder, below = (o, h, S, at) => { const y = h.worldToLocal(new THREE.Vector3().copy(at)).y; return RIMS[o] ? RIMS[o][1] - y : S.box.max.y - at.y; }, eb = new THREE.Box3(), cut = new THREE.Box3(); let worst = null;
	for (const [i, j] of E) { eb.makeEmpty().expandByPoint(w[i]).expandByPoint(w[j]); if (!eb.intersectsBox(P.box)) continue; const h = wallBetween(P, w[i], w[j]); if (h == null) continue; const at = w[i].clone().lerp(w[j], h / w[i].distanceTo(w[j])), d = Math.min(below(k, hk, P, at), below(q, hq, Q, at)); if (d > 0) cut.expandByPoint(at); if (d > (worst?.d ?? 0)) worst = { d, at: arr(at) }; }
	if (worst) worst.d = Math.min(worst.d, cut.getSize(new THREE.Vector3()).lengthSq() / 0.28); // (two round walls that touch cut a small ring: this deep, for a radius of 3.5 cm)
	return worst;
}
function rests(k, parts, W, t, out) {
	const all = new THREE.Box3(), big = (b) => [Math.max(b.max.x - b.min.x, b.max.z - b.min.z), b.max.y - b.min.y]; for (const P of parts) all.union(P.box); const [W0, H0] = big(all), own = parts.filter((P) => { const [w, h] = big(P.box); return w >= 0.6 * W0 && h >= 0.5 * H0; }); if (THIN.test(k) && own.length) parts = own; // (not what is in it)
	const verts = [];
	for (const P of parts) { const p = P.geom.attributes.position; for (let i = 0; i < p.count; i++) verts.push(new THREE.Vector3().fromBufferAttribute(p, i).applyMatrix4(P.mesh.matrixWorld)); }
	if (!verts.length) return;
	let lo = Infinity; const c = new THREE.Vector3(); for (const p of verts) { lo = Math.min(lo, p.y); c.add(p); } c.divideScalar(verts.length);
	const foot = verts.filter((p) => p.y < lo + (k === "wok" ? 0.03 : 0.004)), step = Math.max(1, Math.floor(foot.length / (k === "wok" ? 600 : 80))), box = new THREE.Box3().setFromPoints(foot).expandByScalar(0.02);
	const rc = new THREE.Raycaster(); rc.layers.enableAll(); rc.firstHitOnly = true; rc.far = 0.3;
	const targets = W.statics.filter((P) => P.box.intersectsBox(box)).map((P) => P.mesh).concat(W.objs.filter((P) => P.key !== k && P.box.intersectsBox(box) && ["at", "in"].includes(C.ivAt(P.key, t)?.mode)).map((P) => P.mesh), W.glassSupport);
	let gap = Infinity; const on = [];
	for (let i = 0; i < foot.length; i += step) { rc.set(v.set(foot[i].x, foot[i].y + 0.01, foot[i].z), DOWN); const h = rc.intersectObjects(targets, false)[0]; if (!h) continue; const g = foot[i].y - h.point.y; gap = Math.min(gap, g); if (g < 0.005) on.push(foot[i]); }
	if (gap > LIM.rest) { out.push({ t, kind: "rest", a: "obj:" + k, b: "air", depth: Math.min(1, gap), at: arr(c), note: `lies ${isFinite(gap) ? (gap * 1000).toFixed(0) + " mm" : "far"} above what is under it` }); return; }
	if (k === "wok") return; // (its round bottom hangs between the bars)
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
		for (const e of i ? D.eventsBetween(t - dt - 1e-6, t - 1e-6) : []) { // what is poured, sprinkled or cracked open goes into something
			const w = { pour: "lip", sprinkle: "paws", split: "tip" }[e.name] || (e.data?.what === "greens" ? "paws" : null); if (w && e.at?.[w] && !e.at.under[w].in) out.push({ t: e.t, kind: "spill", a: "rat:" + e.rat, b: e.at.tool ? "obj:" + e.at.tool : "", depth: 0.05, at: arr(e.at[w]), note: `${e.clip} ${e.name}: nothing under it to catch it` });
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
			const iv = C.ivAt(k, t); if ((iv.mode !== "held" && !(iv.mode === "frames" && iv.to && t - iv.t0 > 0.25)) || stateAt(k, t) === "gone" || t - iv.t0 < 0.1 || O[k].mouth) continue;
			if (iv.wield) { const L = D.schedule.objects[k], b = L[L.indexOf(iv) - 1]; if (b?.mode === "at" && b.p.distanceTo(O[k].holder.position) < 0.006) continue; } // (it still lies there: the paws are on their way)
			const who = iv.mode === "frames" ? iv.to : iv.rat, g = pawGaps(rat[who], by[k]), best = Math.min(g.L, g.R);
			if (iv.wield && t - iv.t0 < 0.4 && best < 0.022) continue; // (swung from carrying to working, or picked up: closing in on it)
			if (best > LIM.grip) out.push({ t, kind: "grip", a: "obj:" + k, b: "rat:" + who, depth: Math.min(1, best), at: arr(O[k].holder.position), note: `no paw nearer than ${(best * 1000).toFixed(0)} mm` });
			else if (!iv.wield && Math.max(g.L, g.R) > 0.02 && O[k].holder.position.y > 0) out.push({ t, kind: "grip", a: "obj:" + k, b: "rat:" + iv.rat, depth: Math.min(1, Math.max(g.L, g.R)), at: arr(O[k].holder.position), note: `one paw ${(Math.max(g.L, g.R) * 1000).toFixed(0)} mm off` });
		}
		for (const k in by) { // walls
			const all = new THREE.Box3(); for (const P of by[k]) all.union(P.box);
			for (const P of by[k]) {
				if (!isThin(k, P) || P.box.max.x - P.box.min.x < 0.6 * (all.max.x - all.min.x) || P.box.max.y - P.box.min.y < 0.5 * (all.max.y - all.min.y)) continue; // (not what is in it)
				for (const q in by) if (q !== k && THIN.test(q) && [k, q].some((o) => ["held", "path"].includes(C.ivAt(o, t)?.mode))) for (const Q of by[q]) if (Q.box.intersectsBox(P.box) && Q.box.max.y - Q.box.min.y > 0.03) { const x = throughShell(k, P, q, Q); if (x && x.d > 0.004) out.push({ t, kind: "through", a: "obj:" + q, b: "obj:" + k, depth: Math.min(1, x.d), at: x.at, note: "their walls cross" }); }
				for (const R of W.rats) if (R.box.intersectsBox(P.box)) { const x = throughRat(R, P); if (x && x.d > LIM.through) out.push({ t, kind: "through", a: "obj:" + k, b: "rat:" + R.id, depth: Math.min(1, x.d), at: x.at, bone: x.bone }); }
				for (const q in by) if (q !== k && SHAFT.test(q) && by[q].some((p) => p.box.intersectsBox(P.box))) { const x = throughTool(q, by[q], P); if (x && x.d > 0.008) out.push({ t, kind: "through", a: "obj:" + q, b: "obj:" + k, depth: Math.min(1, x.d), at: x.at }); }
			}
		}
		for (const c of D.schedule.crew || []) { // partners on a shared tool
			if (c.sides || t < c.t0 + 0.35 || t > c.t1 - 0.35 || !by[c.tool]) continue;
			const g = pawGaps(rat[c.rat], by[c.tool]), best = Math.min(g.L, g.R); if (best > LIM.partner) out.push({ t, kind: "grip", a: "obj:" + c.tool, b: "rat:" + c.rat, depth: Math.min(1, best), at: arr(O[c.tool].holder.position), note: `partner's paws ${(best * 1000).toFixed(0)} mm off` });
		}
		const rc = new THREE.Raycaster(); rc.layers.enableAll(); rc.firstHitOnly = true; rc.far = 0.3;
		for (const R of W.rats) { // feet
			const s = D.stateOf(R.id, t); if (s.airborne || s.inside || s.kind === "walk" || s.kind === "hop" || /^(nap_|scratch_|stretch)/.test(s.clip)) continue; // (a foot in the air is what these are about)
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
