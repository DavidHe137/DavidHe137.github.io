// Is everything that is held in somebody's paws, everything that lies somewhere lying on something, and does nothing jump?
// Runs in the kitchen page, frame by frame (30 a second), with the exact mesh check of check_page.js every `step` seconds.
//   grip      a held thing further than 6 mm from every paw that should hold it (or a partner's paws off the shared tool). Between the
//             samples too, ten times a second and to the skin of the paws: 6 mm from both for 0.2 s in steady use (0.4 s after taking it to
//             0.4 s before letting go), 10 mm at any moment, unless the thing still lies where it was or lies already where it goes
//   through   a body part or a tool on both sides of the wall of a bowl, a pan or an eggshell (how deep something is inside such a
//             thing says nothing: that is never more than the wall is thick)
//   rest      a thing that lies more than 3 mm above what is under it, or whose middle is not over what carries it
//   foot      a rat that stands still with a foot over nothing
//   handoff   a thing that moves more than 12 mm in the frame in which it changes hands
//   jump      a thing or a rat that moves more than 5 cm in one frame
//   support   a tool that lies, leans or stands somewhere (not food) with its weight more than 3 mm outside what it touches (within 3 mm),
//             or on end with nothing to lean on: 5 degrees tip it, and it touches nothing in the upper half of the way to its weight
//   overhang  a rat that lies on its belly with chest or head more than 10 mm past the edge of what carries it, 12 mm or more above the next thing
//   tail      a tail through another tail, or through a thing that lies there: to clear it, it would have to be more than 3 mm higher or lower (at a tool that is
//             thinner than that, 1.2 times the radius of the tail: its middle is in it); through a board, a box or a crate: its middle
//             more than 4.5 mm inside
//   self      a paw or the outer half of a forearm in its own body: out again on the far side of head or trunk, or more than 10 mm inside
//             the head, 12.5 mm inside the trunk (less than that is how the paws are drawn in at the chest; not for a rat that lies down)
//   stuck     two things at rest whose surfaces cross along a seam that runs up and down: a crate's lid through the wall of a bowl
//   rump      a rat on its haunches whose hips are over nothing: more than 3 mm past the edge of what it stands on
//   hover     paws in the air: standing or lying on all fours a front paw more than 2 mm above the floor; walking both front or both hind
//             ones (6 mm in front), upright both hind feet more than 2.5 mm, unless it sits on its backside
//   legs      a rat on its haunches with a hind leg pulled straight (over 85 % of its length): it hangs behind its own feet
//   neck      a head turned or folded more than 125 degrees against the chest
//   fold      a tail with a corner in it: more than 60 degrees at one joint
//   tread     a paw put down on somebody else's tail
//   adrift    a thing that lies somewhere, or is on its way there, and moves although no paw is within 13 mm of it (what is dropped in or poured is no such thing)
//   spill     what is poured, flicked, sprinkled, cracked open or dropped in with no vessel or dish under the spot where it leaves
import * as THREE from "three";
import * as C from "./check_page.js";

const v = new THREE.Vector3(), w = new THREE.Vector3(), DOWN = new THREE.Vector3(0, -1, 0), r3 = (x) => Math.round(x * 1000) / 1000, arr = (p) => [r3(p.x), r3(p.y), r3(p.z)];
const SOFT = 0.014, LIM = { miss: 0.0105, grip: 0.006, partner: 0.012, through: 0.0045, rest: 0.003, foot: 0.012, handoff: 0.012, jump: 0.05, support: 0.003, drop: 0.012, over: 0.01, tail: 0.003, sunk: 0.0045, inHead: 0.01, inBody: 0.0125, loose: 0.01, balance: 0.045, shaft: 0.004, rump: 0.003, leg: 0.85, neck: 125, fold: 60, tread: 0.002, adrift: 0.013 }, UPRIGHT = Math.tan(5 * Math.PI / 180);
let D, E;

export async function setup(opts = {}) {
	E = window.__engine; D = E.director;
	return C.init(opts);
}

const stateAt = (k, t) => { let s = D.schedule.states[k]?.[0]?.state; for (const e of D.schedule.states[k] || []) if (e.t <= t) s = e.state; return s; };
const sideOf = (n) => (/[._]?L(\d|$|\.|_)|\.L/.test(n) ? "L" : "R");
// how far each front paw of a rat is from the mesh of a thing (metres; 0 when touching or inside). Quick: from the middle of the hand and
// of each finger; the skinned skin of the paw itself where that says it is further than 3 mm
export function pawGaps(R, parts) {
	const out = { L: Infinity, R: Infinity }, paws = R.caps.filter((c) => c.paw), p = new THREE.Vector3(), to = (q, s, r) => { for (const P of parts) { const d = C.signedDist(P, q, 0.2); if (d != null) out[s] = Math.min(out[s], Math.max(0, d - r)); } };
	for (const c of paws) for (const q of [c.a, c.b]) to(q, sideOf(c.name), c.r);
	for (const s of ["L", "R"]) if (out[s] > 0.003 && out[s] < 0.06) { out[s] = Infinity; for (const c of paws) if (sideOf(c.name) === s) for (const [m, i] of c.verts) { m.getVertexPosition(i, p); to(p.applyMatrix4(m.matrixWorld), s, 0); } }
	return out;
}
function gripOf(k, iv) { // from when until when this rat has it like this, without a break
	const L = D.schedule.objects[k], same = (x) => x && x.mode === iv.mode && x.rat === iv.rat; let i = L.indexOf(iv), j = i; while (same(L[i - 1])) i--; while (same(L[j + 1])) j++;
	return { t0: L[i].t0, t1: L[j].t1 ?? Infinity, before: L[i - 1], after: L[j + 1] };
}
function loose(k, rat, t, parts, was, out) { // no paw at a thing that somebody has hold of: looked at ten times a second (was.from: where it lay before anybody had it)
	const iv = C.ivAt(k, t), h = D.objects[k].holder; if (iv.mode !== "held" || D.objects[k].mouth || stateAt(k, t) === "gone") return; const g = gripOf(k, iv);
	if (was.from?.distanceTo(h.position) < 0.006 || (g.after?.mode === "at" && g.after.p.distanceTo(h.position) < 0.006)) return; // (it lies there still, or already: the paws are on their way)
	const R = rat[iv.rat]; if (!R) return; C.poseRat(R); const d = pawGaps(R, parts), best = Math.min(d.L, d.R), steady = t - g.t0 > 0.4 && g.t1 - t > 0.4;
	if (steady && D.objects[k].level && Math.min(d.L, d.R) > 0.0025) out.push({ t, kind: "grip", a: "obj:" + k, b: "rat:" + iv.rat, depth: best, at: arr(h.position), note: `a handful, ${(best * 1000).toFixed(1)} mm over the paws it lies on` });
	const off = steady && best > LIM.grip, before = was.off; was.off = off; if (best > LIM.loose || (off && before)) out.push({ t, kind: "grip", a: "obj:" + k, b: "rat:" + iv.rat, depth: Math.min(1, best), at: arr(h.position), note: `no paw nearer than ${(best * 1000).toFixed(0)} mm` });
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
	if (/^(wok|pot)$/.test(k)) return; // (a round bottom hangs between the bars, a flat one stands on their knobs)
	{ let m = 0; const q = new THREE.Vector3(), tri = [0, 1, 2].map(() => new THREE.Vector3()); c.set(0, 0, 0); // (where its weight is: every bit of its surface weighs the same)
		for (const P of parts) { const a = P.geom.attributes.position, ix = P.geom.index, n = ix ? ix.count : a.count; for (let f = 0; f < n; f += 3) { for (let e = 0; e < 3; e++) tri[e].fromBufferAttribute(a, ix ? ix.getX(f + e) : f + e).applyMatrix4(P.mesh.matrixWorld); q.subVectors(tri[1], tri[0]).cross(w.subVectors(tri[2], tri[0])); const l = q.length(); m += l; for (const p of tri) c.addScaledVector(p, l / 3); } } c.divideScalar(m || 1); }
	for (let a = 0; a < 8; a++) { w.set(Math.cos(a * Math.PI / 4), 0, Math.sin(a * Math.PI / 4)); let far = -Infinity; for (const p of on) far = Math.max(far, v.subVectors(p, c).dot(w)); if (far < -0.01) { out.push({ t, kind: "rest", a: "obj:" + k, b: "edge", depth: -far, at: arr(c), note: `its middle is ${(-far * 1000).toFixed(0)} mm beyond what carries it` }); return; } }
}

// two things at rest that stand in one another: their surfaces cross along a line that goes up and down (one on top of the
// other, or side by side, they only touch). Depth says nothing here: the wall of a bowl is 2 mm thick, whatever is stuck through it
const _sm = new THREE.Matrix4(), _sl = new THREE.Line3(), _sb = new THREE.Box3();
function seam(A, B) { // -> how high and how long it is
	if (!A.box.intersectsBox(B.box) || !A.bvh || !B.bvh) return null; _sb.makeEmpty(); let n = 0; _sm.copy(A.mesh.matrixWorld).invert().multiply(B.mesh.matrixWorld);
	A.bvh.bvhcast(B.bvh, _sm, { intersectsTriangles(x, y) { if (x.intersectsTriangle(y, _sl, true) && _sl.distanceSq() > 1e-12) { n++; for (const q of [_sl.start, _sl.end]) _sb.expandByPoint(v.copy(q).applyMatrix4(A.mesh.matrixWorld)); } return false; } });
	if (!n) return null; const s = _sb.getSize(new THREE.Vector3()); return { up: s.y, along: Math.hypot(s.x, s.z), at: arr(_sb.getCenter(v)) };
}
function stuck(k, parts, W, t, out) {
	const best = {};
	for (const P of parts) for (const Q of W.statics.concat(W.objs)) {
		if (Q.key === k || (Q.kind === "obj" && (C.ivAt(Q.key, t)?.mode !== "at" || (C.ivAt(Q.key, t).t0 === C.ivAt(k, t).t0 && Q.key < k)))) continue; const x = seam(P, Q); if (!x || x.up < 0.006 || x.along < 0.006) continue;
		const e = Q.ent; if (!best[e] || best[e].x.up < x.up) best[e] = { x, P, Q };
	}
	for (const e in best) { const { x, P, Q } = best[e]; out.push({ t, kind: "stuck", a: "obj:" + k, b: e, aMesh: P.label, bMesh: Q.label, depth: Math.min(1, x.up), at: x.at, note: `they stand in one another: the seam is ${(x.up * 1000).toFixed(0)} mm high and ${(x.along * 1000).toFixed(0)} mm long` }); }
}
function stuckProps(S, t, out) { // the same for what never moves
	const best = {};
	for (let i = 0; i < S.length; i++) for (let j = i + 1; j < S.length; j++) { const P = S[i], Q = S[j]; if (P.ent === Q.ent) continue; const x = seam(P, Q), e = P.ent + "|" + Q.ent; if (x && x.up > 0.006 && x.along > 0.006 && (!best[e] || best[e].x.up < x.up)) best[e] = { x, P, Q }; }
	for (const { x, P, Q } of Object.values(best)) out.push({ t, kind: "stuck", a: P.ent, b: Q.ent, aMesh: P.label, bMesh: Q.label, depth: Math.min(1, x.up), at: x.at, note: `they stand in one another: the seam is ${(x.up * 1000).toFixed(0)} mm high and ${(x.along * 1000).toFixed(0)} mm long` });
}
const TOUCH = 0.003;
// ---------- does it stand or lie so that it would stay there? what touches it, and is its weight over that ----------
function surfaceOf(parts, gap = 0.004) { // points all over a thing, and where its weight is (of a solid; of the skin if the mesh is open)
	const pts = [], a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3(), o = parts[0].box.getCenter(new THREE.Vector3()), vol = new THREE.Vector3(), skin = new THREE.Vector3(); let V = 0, A = 0;
	for (const P of parts) {
		const pos = P.geom.attributes.position, ix = P.geom.index, m = ix ? ix.count : pos.count, at = (i, q) => q.fromBufferAttribute(pos, ix ? ix.getX(i) : i).applyMatrix4(P.mesh.matrixWorld).sub(o);
		for (let i = 0; i < m; i += 3) {
			at(i, a); at(i + 1, b); at(i + 2, c); const v6 = a.dot(n.crossVectors(b, c)), ar = n.subVectors(b, a).cross(w.subVectors(c, a)).length() / 2; V += v6; A += ar;
			n.copy(a).add(b).add(c); vol.addScaledVector(n, v6 / 4); skin.addScaledVector(n, ar / 3);
			const k = Math.min(40, Math.max(1, Math.ceil(Math.max(a.distanceTo(b), b.distanceTo(c), c.distanceTo(a)) / gap)));
			for (let p = 0; p <= k; p++) for (let q = 0; q <= k - p; q++) pts.push(new THREE.Vector3().copy(o).addScaledVector(a, p / k).addScaledVector(b, q / k).addScaledVector(c, (k - p - q) / k));
		}
	}
	const S = skin.divideScalar(A || 1).add(o), box = new THREE.Box3().setFromPoints(pts); let com = S;
	if (Math.abs(V) > 1e-10) { const q = vol.divideScalar(V).add(o); if (box.containsPoint(q)) com = q; }
	return { pts, com, skin: S, box };
}
function hullMargin(P, c) { // how far c is inside the area that the points P span, seen from above (negative: outside)
	const L = P.slice().sort((a, b) => a.x - b.x || a.z - b.z), turn = (a, b, q) => (b.x - a.x) * (q.z - a.z) - (b.z - a.z) * (q.x - a.x), half = (L) => { const h = []; for (const p of L) { while (h.length > 1 && turn(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); } h.pop(); return h; };
	if (!L.length) return -Infinity; const H = half(L).concat(half(L.slice().reverse())); if (H.length < 2) return -Math.hypot(c.x - L[0].x, c.z - L[0].z);
	let inside = H.length > 2, d = Infinity; for (let i = 0; i < H.length; i++) { const a = H[i], b = H[(i + 1) % H.length], ex = b.x - a.x, ez = b.z - a.z, s = Math.max(0, Math.min(1, ((c.x - a.x) * ex + (c.z - a.z) * ez) / (ex * ex + ez * ez || 1))); d = Math.min(d, Math.hypot(c.x - a.x - s * ex, c.z - a.z - s * ez)); if (turn(a, b, c) < 0) inside = false; }
	return inside ? d : -d;
}
export function standing(k, parts, W) { // what it touches (within TOUCH), and how far inside that its weight is: {margin, tall, on, low, high}
	const { pts, com, skin, box } = surfaceOf(parts), all = box.clone().expandByScalar(TOUCH), near = W.statics.concat(W.objs.filter((P) => P.key !== k)).filter((P) => P.box.intersectsBox(all)), reach = near.map((P) => P.box.clone().expandByScalar(TOUCH)), on = [], by = new Set();
	for (const p of pts) for (let i = 0; i < near.length; i++) if (reach[i].containsPoint(p) && C.within(near[i], p, TOUCH)) { on.push(p); by.add(near[i].ent); break; }
	let low = Infinity, high = -Infinity; for (const p of on) { low = Math.min(low, p.y); high = Math.max(high, p.y); }
	return { margin: Math.max(hullMargin(on, com), hullMargin(on, skin)), tall: com.y - low, on, low, high, com, by: [...by] }; // (of wood and iron: its weight is somewhere between the middle of the solid and the middle of the skin)
}
// ---------- could it be carried like that? its weight is over, or near, the paws that hold it and whatever else it lies on ----------
const COM = {}, _bc = new THREE.Vector3();
function balance(k, parts, W, t, out) {
	const iv = C.ivAt(k, t), g = gripOf(k, iv); if (iv.mode !== "held" || D.objects[k].mouth || t - g.t0 < 0.5 || g.t1 - t < 0.5 || (iv.lift && t < iv.lift[1]) || (iv.lower && t > iv.lower[0])) return; // (not while one end of it comes up from where it lies)
	const h = D.objects[k].holder, key = k + ":" + stateAt(k, t); const c = _bc.copy(COM[key] ||= h.worldToLocal(surfaceOf(parts, 1).com)).applyMatrix4(h.matrixWorld);
	const all = parts.reduce((b, P) => b.union(P.box), new THREE.Box3()).expandByScalar(0.02), on = [], q = new THREE.Vector3();
	for (const R of W.rats) if (R.box.intersectsBox(all)) for (const x of R.caps) if (x.paw) { q.copy(x.a).add(x.b).multiplyScalar(0.5); if (!all.containsPoint(q)) continue; for (const P of parts) { const d = C.signedDist(P, q, 0.05); if (d != null && d - x.r < 0.007) { on.push(q.clone()); break; } } }
	if (!on.length || -hullMargin(on, c) < LIM.balance) return; // (no paw at all: `grip`)
	const off = -hullMargin(on.concat(standing(k, parts, W).on), c); if (off > LIM.balance) out.push({ t, kind: "balance", a: "obj:" + k, b: "rat:" + iv.rat, depth: Math.min(1, off), at: arr(c), note: `its weight is ${(off * 1000).toFixed(0)} mm from the paws that hold it, and it lies on nothing` });
}
const FOOD = /^(egg_\d|skins|slice|tomato|noodle|scallions$|greens|wok_eggs)/, rested = {};
function supports(k, parts, W, t, out) { // a tool that lies, leans or stands somewhere
	const h = D.objects[k].holder, all = parts.reduce((b, P) => b.union(P.box), new THREE.Box3()).expandByScalar(0.01), sig = [k, ...h.matrixWorld.elements.map((x) => x.toFixed(4)), ...W.objs.filter((P) => P.key !== k && P.box.intersectsBox(all)).map((P) => P.key + P.mesh.matrixWorld.elements.slice(12, 15).map((x) => x.toFixed(3)))].join(); // (measured again when something has moved)
	const q = rested[k]?.sig === sig ? rested[k].q : (rested[k] = { sig, q: standing(k, parts, W) }).q, mm = (x) => (x * 1000).toFixed(0), say = (depth, note) => out.push({ t, kind: "support", a: "obj:" + k, b: q.by.find((x) => !FOOD.test(x.slice(4))) || q.by[0] || "air", depth: Math.min(1, depth), at: arr(q.com), note });
	if (!q.on.length) return say(1, "touches nothing at all");
	if (q.margin < -LIM.support) return say(-q.margin, `its weight is ${mm(-q.margin)} mm beyond everything it touches`);
	if (q.margin < UPRIGHT * q.tall && q.high - q.low < 0.5 * q.tall) say(q.tall, `stands on end with nothing to lean on: its weight is ${mm(q.tall)} mm up, it touches nothing higher than ${mm(q.high - q.low)} mm above its foot`);
}
// ---------- a rat that lies down: is there something under its chest and its head? ----------
function lowOf(R, re, y) { // the middle of the underside of a part of it
	const p = new THREE.Vector3(), L = []; let lo = Infinity; for (const c of R.caps) if (re.test(c.name)) for (const [m, i] of c.verts) { m.getVertexPosition(i, p); p.applyMatrix4(m.matrixWorld); lo = Math.min(lo, p.y); L.push(p.clone()); }
	const u = L.filter((q) => q.y < lo + 0.006), c = new THREE.Vector3(); for (const q of u) c.add(q); return c.divideScalar(u.length || 1).setY(lo);
}
function groundAt(W, t, x, z, y, far = 0.3) { // the height of the first thing under a spot that carries something, seen from y down
	const rc = new THREE.Raycaster(v.set(x, y, z), DOWN, 0, far); rc.layers.enableAll(); rc.firstHitOnly = true;
	const L = W.statics.concat(W.objs.filter((P) => C.ivAt(P.key, t)?.mode === "at")).filter((P) => P.box.min.x <= x && P.box.max.x >= x && P.box.min.z <= z && P.box.max.z >= z && P.box.min.y < y).map((P) => P.mesh).concat(W.glassSupport);
	return rc.intersectObjects(L, false)[0]?.point.y ?? y - far;
}
export function overhang(R, W, t, out) {
	const y0 = R.root.position.y, chest = lowOf(R, /^(chest|spine_02)$/); if (chest.y > y0 + 0.012) return; const belly = lowOf(R, /^spine_01$/), head = lowOf(R, /^(head|jaw)$/); if (belly.y > y0 + 0.008) return; // (on its feet)
	const under = (p) => y0 - groundAt(W, t, p.x, p.z, y0 + 0.02), L = [["chest", chest], ["head", head]].filter(([, p]) => p.y < y0 + 0.03 && under(p) > LIM.drop); if (!L.length) return;
	const tip = L[L.length - 1][1], q = tip.clone(), back = new THREE.Vector3().subVectors(belly, tip).setY(0), len = back.length(); let d = 0.002; back.normalize(); while (d < len && under(q.copy(tip).addScaledVector(back, d)) > LIM.drop) d += 0.002; // back towards the belly until something carries
	const n = L.map((x) => x[0]).join(" and "), g = under(tip); if (d > LIM.over) out.push({ t, kind: "overhang", a: "rat:" + R.id, b: "air", depth: d, at: arr(tip), bone: L.map((x) => x[0]).join("+"), note: `lies with its ${n} over nothing: ${(d * 1000).toFixed(0)} mm past the edge${g < 0.27 ? `, ${(g * 1000).toFixed(0)} mm above what is below` : ""}` });
}
// ---------- how a rat on its haunches stands: over its stand, on bent legs, its head where a neck can turn it ----------
export function stance(R) { // -> {hips, up, leg, neck}: where its hips are, how far the chest is above them, how much of its length the straighter hind leg takes, degrees between head and chest
	const J = (R.joints ||= (() => { const b = {}, rest = {}; let sk = null; R.root.traverse((o) => { if (o.isBone) b[o.name.replace(/[.]/g, "")] ||= o; if (o.isSkinnedMesh) sk ||= o.skeleton; }); for (const n of ["chest", "head"]) { const i = sk.bones.indexOf(b[n]); rest[n] = new THREE.Quaternion().setFromRotationMatrix(sk.boneInverses[i].clone().invert()); } b.rest = rest.chest.clone().invert().multiply(rest.head); return b; })());
	const p = (n) => new THREE.Vector3().setFromMatrixPosition(J[n].matrixWorld), q = (n) => J[n].getWorldQuaternion(new THREE.Quaternion()), hips = p("hips");
	const leg = Math.max(...["L", "R"].map((s) => { const a = p("thigh" + s), k = p("shin" + s), f = p("foot" + s); return a.distanceTo(f) / (a.distanceTo(k) + k.distanceTo(f)); }));
	return { hips, up: p("chest").y - hips.y, leg, neck: q("chest").invert().multiply(q("head")).angleTo(J.rest) * 180 / Math.PI };
}
function posture(R, W, t, out) {
	const x = stance(R); if (x.up < 0.022) return; const y0 = R.root.position.y, off = (p) => y0 - groundAt(W, t, p.x, p.z, y0 + 0.012) > 0.02, say = (kind, depth, note) => out.push({ t, kind, a: "rat:" + R.id, b: "itself", depth, at: arr(x.hips), note });
	if (off(x.hips)) { const q = x.hips.clone(), to = new THREE.Vector3().subVectors(R.root.position, q).setY(0), len = to.length(); let d = 0.001; to.normalize(); while (d < len && off(q.copy(x.hips).addScaledVector(to, d))) d += 0.001; if (d > LIM.rump) say("rump", d, `its hips are over nothing, ${(d * 1000).toFixed(0)} mm past the edge`); }
	if (x.leg > LIM.leg) say("legs", x.leg - 0.8, `a hind leg is pulled straight (${(x.leg * 100).toFixed(0)} % of its length)`);
	if (x.neck > LIM.neck) say("neck", Math.min(1, x.neck / 1000), `its head is turned ${x.neck.toFixed(0)} degrees against its chest`);
}
// ---------- paws on the floor ----------
const PAWS = { fl: /^(hand|finger).*L\d*$/, fr: /^(hand|finger).*R\d*$/, hl: /^(foot|toe).*L\d*$/, hr: /^(foot|toe).*R\d*$/, seat: /^(hips|spine_01|thigh)/ };
function hover(R, W, t, s, out) {
	const K = (R.pawSkin ||= (() => {
		let m = null; R.root.traverse((o) => { if (o.isSkinnedMesh && (!m || o.geometry.attributes.position.count > m.geometry.attributes.position.count)) m = o; }); const J = m.geometry.attributes.skinIndex, G = m.geometry.attributes.skinWeight, N = m.skeleton.bones.map((b) => b.name.replace(/[.]/g, "")), I = { fl: [], fr: [], hl: [], hr: [], seat: [] };
		for (let i = 0; i < J.count; i++) for (let k = 0; k < 4; k++) if (G.getComponent(i, k) > 0.5) for (const q in PAWS) if (PAWS[q].test(N[J.getComponent(i, k)])) I[q].push(i);
		return { m, I };
	})()), y0 = R.root.position.y, gap = (q) => { // the lowest point of the paw; of a paw over an edge, the point nearest to what is under it
		const P = K.I[q].map((i) => { const p = K.m.getVertexPosition(i, new THREE.Vector3()); return p.applyMatrix4(K.m.matrixWorld); }).sort((a, b) => a.y - b.y), over = (p) => p.y - groundAt(W, t, p.x, p.z, y0 + 0.015); if (!P.length) return [0, null];
		let d = over(P[0]), at = P[0]; if (d > 0.002) for (const p of P) { if (p.y > P[0].y + 0.005) break; const e = over(p); if (e < d) { d = e; at = p; } } return [d, at];
	};
	const say = ([d, at], who) => { if (d < 0.05) out.push({ t, kind: "hover", a: "rat:" + R.id, b: "itself", depth: d, at: arr(at), note: `${who} ${(d * 1000).toFixed(1)} mm above the floor` }); }; // (further: past an edge, which is another fault)
	const low = (a, b) => (a[0] < b[0] ? a : b), front = () => [gap("fl"), gap("fr")], hind = low(gap("hl"), gap("hr"));
	const step = Math.abs(groundAt(W, t, hind[1].x, hind[1].z, y0 + 0.015) - groundAt(W, t, R.root.position.x, R.root.position.z, y0 + 0.015)) > 0.004; // (it steps over the edge of a board)
	if (hind[0] > (s.kind === "walk" || /^(quad_|carry_pair)/.test(s.clip || "") ? 0.006 : 0.0025) && !step && gap("seat")[0] > 0.004) say(hind, "both hind feet are"); // (it may sit on its backside with its feet up)
	if (/^(fours_idle|nap$|stretch|scratch_)/.test(s.clip || "")) { const [l, r] = front(), w = l[0] > r[0] ? l : r; if (w[0] > 0.0025) say(w, "a front paw is"); }
	else if (/^quad_walk/.test(s.clip || "")) { const w = low(...front()); if (w[0] > 0.006) say(w, "both front paws are"); } // (a trot has a moment like that)
}
// ---------- a tail through what lies there ----------
const TAIL = /^tail_(\d+)/;
export function tailLine(R) { // the middle of the tail every 2 mm, and how thick it is there
	R.tail ||= (() => { const L = []; R.root.traverse((o) => { if (o.isBone && TAIL.test(o.name)) L.push(o); }); L.sort((a, b) => +a.name.match(TAIL)[1] - +b.name.match(TAIL)[1]); const cap = {}; for (const c of R.caps) cap[c.name] = c.r * 0.85; let r = 0.006; return L.map((o) => [o, (r = Math.min(r, cap[o.name] ?? r))]); })();
	const P = R.tail.map(([o, r]) => ({ p: o.getWorldPosition(new THREE.Vector3()), r, n: o.name })), out = [], z = P.length - 1; const e = P[z].p.clone().sub(P[z - 1].p); P.push({ p: P[z].p.clone().add(e.multiplyScalar(0.8)), r: P[z].r * 0.7, n: P[z].n });
	for (let i = 0; i + 1 < P.length; i++) { const n = Math.max(1, Math.ceil(P[i].p.distanceTo(P[i + 1].p) / 0.002)); for (let j = 0; j < n; j++) out.push({ p: P[i].p.clone().lerp(P[i + 1].p, j / n), r: P[i].r + (P[i + 1].r - P[i].r) * j / n, n: P[i].n }); }
	return out;
}
function foldOf(R) { // the sharpest corner in a tail (its first two joints are in the fur)
	const P = R.tail.map(([o]) => [o.getWorldPosition(new THREE.Vector3()), o.name]), a = new THREE.Vector3(), b = new THREE.Vector3(); let w = { deg: 0, p: P[0][0], n: "" };
	for (let i = 3; i + 1 < P.length; i++) { const d = a.subVectors(P[i][0], P[i - 1][0]).angleTo(b.subVectors(P[i + 1][0], P[i][0])) * 180 / Math.PI; if (d > w.deg) w = { deg: d, p: P[i][0], n: P[i][1] }; }
	return w;
}
function treads(Q, line) { // does a paw of Q stand in the tail? (from its ankle or wrist to the tips of its toes, as low as the tail is)
	const F = (Q.soles ||= [["foot", "toe"], ["hand", "finger"]].flatMap(([a, b]) => ["L", "R"].map((s) => { let h = null, L = []; Q.root.traverse((o) => { if (!o.isBone) return; const n = o.name.replace(/[._]/g, ""); if (new RegExp(`^${a}${s}`).test(n)) h ||= o; if (new RegExp(`^${b}.*${s}\\d*$`).test(n)) L.push(o); }); return h && { h, tip: L[L.length - 1] || h, n: h.name }; })).filter(Boolean)); let w = null;
	const a = new THREE.Vector3(), b = new THREE.Vector3();
	for (const { h, tip, n } of F) {
		h.getWorldPosition(a); tip.getWorldPosition(b); if (Math.min(a.y, b.y) > Q.root.position.y + 0.012) continue; const dx = b.x - a.x, dz = b.z - a.z, l = dx * dx + dz * dz || 1;
		for (const { p, r } of line) { if (Math.abs(p.y - Math.min(a.y, b.y)) > 0.007) continue; const u = Math.max(0, Math.min(1.25, ((p.x - a.x) * dx + (p.z - a.z) * dz) / l)), d = 0.0035 + r - Math.hypot(p.x - a.x - dx * u, p.z - a.z - dz * u); if (d > LIM.tread && d > (w?.d ?? 0)) w = { d, p, n }; }
	}
	return w;
}
const UP = new THREE.Vector3(0, 1, 0);
export function throughTail(line, P, tool = SHAFT.test(P.key || "")) { // straight above and below the middle of the tail: how far it would have to be lifted (or lowered) to come clear of P
	let worst = null; const dir = new THREE.Vector3(), a = new THREE.Vector3();
	for (const { p, r, n: bone } of line) {
		if (p.x < P.box.min.x || p.x > P.box.max.x || p.z < P.box.min.z || p.z > P.box.max.z || p.y + r < P.box.min.y || p.y - r > P.box.max.y) continue;
		const y1 = P.box.max.y + 0.002; a.set(p.x, y1, p.z).applyMatrix4(P.inv); dir.copy(DOWN).transformDirection(P.inv); ray.set(a, dir);
		const ys = [...new Set(P.bvh.raycast(ray, THREE.DoubleSide).map((h) => +(y1 - h.distance * P.scale).toFixed(5)))].sort((i, j) => j - i); let d = 0;
		for (let i = 0; i + 1 < ys.length; i += ys.length % 2 ? 1 : 2) d = Math.max(d, Math.min(ys[i] - (p.y - r), p.y + r - ys[i + 1]));
		if (d > (tool && r > 0.001 ? Math.min(LIM.tail, 1.2 * r) : LIM.tail) && d > (worst?.d ?? 0)) worst = { d, at: arr(p), bone }; // (a handle is no thicker than the tail; the last millimetres of the tip against the foot of a bowl are nothing)
	}
	return worst;
}
// ---------- a paw in its own head, neck or chest ----------
const TRUNK = /^(head|jaw|neck|chest|spine|hips)/, uniq = (m, L) => { const a = m.geometry.attributes.position, seen = new Set(); return L.filter((i) => { const k = [a.getX(i), a.getY(i), a.getZ(i)].map((x) => x.toFixed(5)).join(); return !seen.has(k) && seen.add(k); }); };
export function ownBody(R) { // its trunk as a mesh of its own (posed anew each time), and the points of its paws and of the outer half of its forearms
	if (R.own) return R.own; let m = null; R.root.traverse((o) => { if (o.isSkinnedMesh && (!m || o.geometry.attributes.position.count > m.geometry.attributes.position.count)) m = o; });
	const g = m.geometry, pos = g.attributes.position, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, bones = m.skeleton.bones, n = pos.count, id = new Map(), rep = new Int32Array(n), dom = [];
	for (let i = 0; i < n; i++) { const k = [pos.getX(i), pos.getY(i), pos.getZ(i)].map((x) => x.toFixed(5)).join(); if (!id.has(k)) id.set(k, i); rep[i] = id.get(k); let b = 0, j = 0; for (let q = 0; q < 4; q++) { const x = sw.getComponent(i, q); if (x > b) { b = x; j = si.getComponent(i, q); } } dom.push(bones[j]?.name || ""); }
	const up = [...Array(n).keys()], f = (x) => { while (up[x] !== x) x = up[x] = up[up[x]]; return x; }, I = g.index, T = (I ? I.count : n) / 3, tri = []; for (let i = 0; i < T; i++) { const q = [0, 1, 2].map((j) => rep[I ? I.getX(i * 3 + j) : i * 3 + j]); tri.push(q); up[f(q[0])] = f(q[1]); up[f(q[1])] = f(q[2]); }
	const root = f(rep[dom.findIndex((x) => x === "hips")]), at = new Map(), src = [], idx = []; for (const q of tri) if (f(q[0]) === root) for (const i of q) { if (!at.has(i)) { at.set(i, src.length); src.push(i); } idx.push(at.get(i)); }
	const geom = new THREE.BufferGeometry(); geom.setAttribute("position", new THREE.BufferAttribute(new Float32Array(src.length * 3), 3)); geom.setIndex(idx);
	const arms = ["L", "R"].map((s) => { const B = (n) => bones.find((b) => sideOf(b.name) === s && n.test(b.name)), arm = B(/^forearm/), hand = B(/^hand/), L = []; const e = new THREE.Vector3(), h = new THREE.Vector3(), p = new THREE.Vector3(); arm.getWorldPosition(e); hand.getWorldPosition(h).sub(e); const l2 = h.lengthSq();
		for (const i of uniq(m, [...Array(n).keys()].filter((i) => sideOf(dom[i]) === s && /^(forearm|hand|finger)/.test(dom[i])))) { if (/^forearm/.test(dom[i])) { m.getVertexPosition(i, p); if (p.applyMatrix4(m.matrixWorld).sub(e).dot(h) < 0.5 * l2) continue; } L.push(i); }
		return { s, pts: L, paws: L.filter((i) => !/^forearm/.test(dom[i])).length, line: [arm, hand, ...bones.filter((b) => sideOf(b.name) === s && /^finger_[23]_02/.test(b.name))] }; });
	const bind = src.map((i) => new THREE.Vector3().fromBufferAttribute(pos, i)), rest = (fi) => { const x = geom.index, [i, j, k] = [0, 1, 2].map((q) => bind[x.getX(fi * 3 + q)]); return new THREE.Vector3().subVectors(j, i).cross(new THREE.Vector3().subVectors(k, i)).normalize(); }; // (which way a face looks when it stands on four feet: x to its left, y up)
	const mid = (fi) => { const x = geom.index, c = new THREE.Vector3(); for (let q = 0; q < 3; q++) c.add(bind[x.getX(fi * 3 + q)]); return c.divideScalar(3); };
	return (R.own = { m, src, geom, rest, mid, dom: src.map((i) => dom[i]), names: dom, arms, part: null });
}
export function armsIn(R) { // for each arm: how deep the paw and the outer half of the forearm are inside its own head (or neck) and its own body, and how long the arm runs through it if it comes out on the far side
	const O = ownBody(R), pos = O.geom.attributes.position, p = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), out = [];
	for (let i = 0; i < O.src.length; i++) { O.m.getVertexPosition(O.src[i], p); p.applyMatrix4(O.m.matrixWorld); pos.setXYZ(i, p.x, p.y, p.z); }
	O.geom.computeBoundingBox(); const P = (O.part = C.skinPart(O.part, O.geom, R.id)), ix = O.geom.index;
	const where = (fi) => { const c = {}; for (let j = 0; j < 3; j++) { const n = O.dom[ix.getX(fi * 3 + j)]; c[n] = (c[n] || 0) + 1; } return Object.keys(c).sort((x, y) => c[y] - c[x])[0]; }, isHead = (n) => /^(head|jaw|neck)/.test(n);
	for (const A of O.arms) {
		const H = [], B = []; let n = 0; for (const i of A.pts) { const paw = !/^forearm/.test(O.names[i]); O.m.getVertexPosition(i, p); p.applyMatrix4(O.m.matrixWorld); if (!P.box.containsPoint(p)) continue; const d = C.sdRaw(P, p, 0.04); if (!d?.behind || d.d < 0.002) continue; const w = where(d.face); if (paw) n++; (isHead(w) ? H : B).push({ d: d.d, p: p.clone(), bone: O.names[i], in: w }); }
		const head = H.length ? C.confirmDeepest(P, H, 4) : null, body = B.length ? C.confirmDeepest(P, B, 4) : null; let thru = null;
		if (head || body) for (const tip of A.line.slice(2)) { // from the elbow along the hand to a finger tip: where does it go in, where does it come out?
			const L = [A.line[0].getWorldPosition(new THREE.Vector3()), A.line[1].getWorldPosition(new THREE.Vector3()), tip.getWorldPosition(new THREE.Vector3())], cut = []; L[2].add(a.subVectors(L[2], L[1]).multiplyScalar(0.3)); let s0 = 0;
			for (let j = 0; j < 2; j++) { const l = L[j].distanceTo(L[j + 1]); ray.set(L[j], a.subVectors(L[j + 1], L[j]).divideScalar(l)); for (const h of P.bvh.raycast(ray, THREE.DoubleSide)) if (h.distance < l) cut.push({ s: s0 + h.distance, face: h.faceIndex, p: h.point.clone(), w: where(h.faceIndex), out: C.faceNormal(O.geom, h.faceIndex, new THREE.Vector3()).dot(ray.direction) > 0 }); s0 += l; }
			cut.sort((x, y) => x.s - y.s); const z = cut[cut.length - 1]; if (!z?.out || z.s < 0.5 * L[0].distanceTo(L[1])) continue; const u = cut[cut.length - 2], nz = O.rest(z.face); // comes out here, beyond the middle of the forearm
			const l = z.s - (u ? u.s : 0), own = A.s === "L" ? 1 : -1, far = isHead(z.w) ? (u ? O.rest(u.face).dot(nz) < 0.2 : nz.y > -0.5) : O.mid(z.face).x * own < -0.005 && (nz.y > 0.2 || nz.x * own < -0.5); // out of its head on the far side of where it went in (or anywhere but under the chin); out of the other half of its body, at the back or at the side
			if (far && l > (thru?.l ?? 0)) thru = { l, p: z.p, in: z.w, from: u ? u.w : "elbow", tip: s0 - z.s };
		}
		out.push({ side: A.s, head, body, thru, gone: n / A.paws });
	}
	return out;
}
export function selfHit(R) { // the worst of it, if it is a fault
	let worst = null; const lies = lowOf(R, /^(chest|spine_02)$/).y < R.root.position.y + 0.012; // (asleep on its paws, its chin on them)
	for (const x of armsIn(R)) {
		const o = x.thru?.tip > 0.0015 && x.thru.l > 0.004 && (/^(head|jaw|neck)/.test(x.thru.in) ? (x.head?.d ?? 0) > 0.005 : Math.max(x.body?.d ?? 0, x.head?.d ?? 0) > 0.006) ? x.thru : null;
		const q = o ? [x.head, x.body].filter(Boolean).sort((a, b) => b.d - a.d)[0] : lies ? null : x.head?.d > LIM.inHead ? x.head : x.body?.d > LIM.inBody ? x.body : null; if (!q || q.d + (o ? 0.02 : 0) <= (worst?.rank ?? 0)) continue;
		const what = `${x.side === "L" ? "left" : "right"} ${/^forearm/.test(q.bone) ? "forearm" : "paw"}`, mm = (d) => (d * 1000).toFixed(0);
		worst = { rank: q.d + (o ? 0.02 : 0), d: q.d, at: arr(o ? o.p : q.p), bone: q.bone + "/" + (o ? o.in : q.in), note: o ? `its ${what} goes through its own ${o.in} and comes out on the far side (${mm(o.tip)} mm of it stick out)` : `its ${what} is ${mm(q.d)} mm inside its own ${q.in}` };
	}
	return worst;
}

// a shaft that runs through a rat: how deep the middle of a handle gets into a head or a body (it is a few millimetres thick, so the
// walls of one are never deep inside the other; the arms that hold it are left out). Only right after armsIn(R)
const SIX = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]].map((q) => new THREE.Vector3(...q).normalize());
const walled = (P, p) => { let n = 0; for (const u of SIX) { ray.set(p, u); const h = P.bvh.raycastFirst(ray, THREE.DoubleSide); if (h && C.faceNormal(P.geom, h.faceIndex, qb).dot(u) > 0) n++; } return n >= 5; }; // (the skin is open where the arms were: it has to be the inside of it that is seen, to nearly every side)
export function skewered(k, parts, R) {
	const P = ownBody(R).part, H = D.objects[k].holder.matrixWorld, L = shaftOf(k, parts).map((p) => p.clone().applyMatrix4(H)), p = new THREE.Vector3(); let worst = null;
	for (let i = 0; i + 1 < L.length; i++) for (let u = 0, n = Math.ceil(L[i].distanceTo(L[i + 1]) / 0.002); u < n; u++) {
		p.lerpVectors(L[i], L[i + 1], u / n); if (!P.box.containsPoint(p)) continue; const d = C.sdRaw(P, p, 0.04); if (d?.behind && d.d > (worst?.d ?? 0) && walled(P, p)) worst = { d: d.d, at: arr(p) };
	}
	return worst;
}

// ---------- what is poured, sprinkled, cracked open or dropped goes into something ----------
const FROM = { pour: "lip", flick: "lip", sprinkle: "paws", split: "tip", splash: "fell" }, FROM_CLIP = { "pour contact": "lip", "pour drained": "lip", "crack_lead drop": "tip" };
export function spills(e, out) { // e.at: where it starts and what is straight below that, as the director noted it when the moment passed
	let w = FROM[e.name] || FROM_CLIP[e.clip + " " + e.name] || (e.data?.what === "greens" ? "paws" : null); if (!w) return; if (w === "fell" && !e.at?.fell) w = "paws"; const p = e.at?.[w], what = `${e.clip} ${e.name}`;
	if (p && e.at.under[w]?.in) return; out.push({ t: e.t, kind: "spill", a: "rat:" + e.rat, b: e.at?.tool ? "obj:" + e.at.tool : "", depth: p ? Math.min(1, Math.max(0.001, p.y - e.at.under[w].y)) : 1, at: arr(p || D.ratObjects[e.rat].position), note: p ? `${what}: nothing under it to catch it, it falls ${((p.y - e.at.under[w].y) * 1000).toFixed(0)} mm` : `${what}: nothing in its paws that it could come out of` });
}

// a rat that sits or lies down presses its belly and its flank flat on what it is on: up to SOFT below its feet is no fault
const soft = (x) => x.kind === "rat_prop" && x.depth <= SOFT && /hips|spine|chest|thigh|upper_arm|forearm|tail/i.test(x.bone || "") && [x.a, x.b].some((q) => /^rat:/.test(q) && x.at[1] <= D.ratObjects[q.slice(4)].position.y + 0.003);

export async function run({ t0, t1, step = 0.5, first = true, mesh = true, focus = null }) { // focus: ids of rats and things, to look only at what concerns them (quicker)
	focus = focus?.length ? new Set(focus) : null; const ofUs = (x) => !focus || [x.a, x.b].some((q) => focus.has(String(q || "").replace(/^\w+:/, "")));
	const out = [], FPS = 30, dt = 1 / FPS, n = Math.round((t1 - t0) * FPS), every = Math.max(1, Math.round(step * FPS)), last = {}, still = {}, told = { push: (x) => C.allowed(x, x.t) || out.push(x) }, O = D.objects, sched = D.schedule.objects, todo = [];
	for (const k in sched) for (const g of sched[k]) if (g.mode === "at" && (g.t1 ?? 1e9) - g.t0 > 0.45) { if ((g.t0 >= t0 && g.t0 < t1) || (first && g.t0 <= t0 && (g.t1 ?? 1e9) > t0)) todo.push([Math.max(t0, g.t0) + 0.4, k]); }
	let props = false; todo.sort((a, b) => a[0] - b[0]);
	D.setTime(t0);
	for (let i = 0; i <= n; i++) {
		const t = t0 + i * dt;
		if (i) D.update(dt);
		for (const k in O) {
			const iv = C.ivAt(k, t), h = O[k].holder, L = (last[k] ||= { p: h.position.clone(), from: iv.mode === "held" ? sched[k][sched[k].indexOf(iv) - 1]?.p?.clone?.() || (t - iv.t0 < 0.3 ? h.position.clone() : undefined) : h.position.clone(), iv, vis: h.visible }), d = L.p.distanceTo(h.position), st = stateAt(k, t);
			if (i && h.visible && L.vis && st !== "gone" && L.st !== "gone") {
				if (iv !== L.iv && d > LIM.handoff) out.push({ t, kind: "handoff", a: "obj:" + k, b: iv.rat ? "rat:" + iv.rat : iv.mode, depth: d, at: arr(h.position), note: `${L.iv.mode}${L.iv.rat ? " " + L.iv.rat : ""} -> ${iv.mode}${iv.rat ? " " + iv.rat : ""}` });
				else if (d > LIM.jump) out.push({ t, kind: "jump", a: "obj:" + k, b: iv.mode, depth: d, at: arr(h.position) });
			}
			if (iv !== L.iv && L.iv.mode !== "held") L.from = L.p.clone();
			L.p.copy(h.position); L.iv = iv; L.vis = h.visible; L.st = st;
		}
		for (const e of i ? D.eventsBetween(t - dt - 1e-6, t - 1e-6) : []) spills(e, told);
		for (const [id, r] of Object.entries(D.ratObjects)) { const L = (last["r" + id] ||= r.position.clone()), d = L.distanceTo(r.position); if (i && d > LIM.jump) out.push({ t, kind: "jump", a: "rat:" + id, b: "", depth: d, at: arr(r.position) }); L.copy(r.position); }
		if (i % 3 === 0) { // paws at what is held, ten times a second
			const held = Object.keys(O).filter((k) => O[k].holder.visible && C.ivAt(k, t)?.mode === "held" && (!focus || focus.has(k) || focus.has(C.ivAt(k, t).rat))), by = {}, rat = {}; for (const P of held.length ? C.objectParts(held) : []) (by[P.key] ||= []).push(P);
			if (held.length) for (const R of C.world([]).rats) rat[R.id] = R; for (const k in by) loose(k, rat, t, by[k], last[k], told);
		}
		if (i % 3 === 0) for (const id in D.ratObjects) for (const s of focus && !focus.has(id) ? [] : ["L", "R"]) { // a paw that reaches for something gets there: one paw at a bowl does not carry it
			const m = D.rigs[id].missed(s), L = (last["m" + id + s] ||= { n: 0 }); L.n = m > LIM.miss && !Object.keys(O).some((k) => O[k]._pass && C.ivAt(k, t)?.rat === id) ? L.n + 1 : 0; /* (not while a thing goes from one to the other: it is on its way to the paws) */ if (L.n > 6) told.push({ t, kind: "reach", a: "rat:" + id, b: "paw " + s, depth: m, at: arr(D.ratObjects[id].position), note: `its ${s === "L" ? "left" : "right"} paw stops ${(m * 1000).toFixed(0)} mm short of what it reaches for` });
		}
		if (i % 3 === 0) { // what moves is moved by somebody, ten times a second
			const mv = []; for (const k in O) {
				const iv = C.ivAt(k, t), L = last[k], h = O[k].holder; if (!iv || !h.visible || (iv.mode !== "at" && iv.mode !== "in" && !(iv.mode === "path" && SHAFT.test(k))) || stateAt(k, t) === "gone" || O[k].mouth) { L.rel = null; continue; }
				const on = iv.mode === "in" ? O[iv.in]?.holder : null, rel = on ? on.worldToLocal(h.position.clone()) : h.position.clone(), q = on ? on.quaternion.clone().invert().multiply(h.quaternion) : h.quaternion.clone(), was = L.rel?.on === on ? L.rel : null; L.rel = { p: rel, q, on, st: stateAt(k, t) };
				const B = sched[k][sched[k].indexOf(iv) - 1]; if (!SHAFT.test(k) && ((B?.mode === "path" && t - iv.t0 < 0.6) || (was && was.st !== L.rel.st))) continue; // (it fell in and comes to rest, or has just been cut)
				if (was && (was.p.distanceTo(rel) > 0.004 || was.q.angleTo(q) > 0.12) && (!focus || focus.has(k))) mv.push([k, was.p.distanceTo(rel)]);
			}
			if (mv.length) { const by = {}; for (const P of C.objectParts(mv.map((x) => x[0]))) (by[P.key] ||= []).push(P); const near = C.world([]).rats; for (const R of near) C.poseRat(R);
				for (const [k, d] of mv) if (by[k]) { let best = Infinity, who = ""; for (const R of near) if (R.root.position.distanceTo(O[k].holder.position) < 0.35) { const g = pawGaps(R, by[k]), m = Math.min(g.L, g.R); if (m < best) { best = m; who = R.id; } } if (best > LIM.adrift) told.push({ t, kind: "adrift", a: "obj:" + k, b: who ? "rat:" + who : "air", depth: Math.min(1, best), at: arr(O[k].holder.position), note: `moves by itself (${(d * 1000).toFixed(0)} mm in a tenth of a second): ${who ? `the nearest paw, ${who}'s, is ${(Math.min(9.99, best) * 1000).toFixed(0)} mm away` : "nobody is near"}` }); } }
		}
		const due = todo.length && todo[0][0] <= t;
		if (i % every && !due) continue;
		E.scene.updateMatrixWorld(true);
		if (mesh && i % every === 0) for (const x of C.sample(t, { focus })) if (!x.allowed && !soft(x)) out.push({ ...x, t });
		const W = C.world(), by = {}; for (const P of W.objs) (by[P.key] ||= []).push(P);
		if (first && t0 < 0.1 && !props) { props = true; if (!focus) stuckProps(W.statics, t, told); }
		while (todo.length && todo[0][0] <= t) { const [, k] = todo.shift(); if (by[k] && C.ivAt(k, t).mode === "at") { rests(k, by[k], W, t, told); stuck(k, by[k], W, t, told); } }
		if (i % every) continue;
		const rat = Object.fromEntries(W.rats.map((R) => [R.id, R])); for (const R of W.rats) C.poseRat(R);
		for (const k in by) if (C.ivAt(k, t).mode === "held" && O[k].holder.visible) balance(k, by[k], W, t, told);
		for (const k in by) { // held things
			const iv = C.ivAt(k, t); if ((iv.mode !== "held" && !(iv.mode === "frames" && iv.to && t - iv.t0 > 0.25)) || stateAt(k, t) === "gone" || t - iv.t0 < 0.1 || O[k].mouth) continue;
			if (last[k]?.from?.distanceTo(O[k].holder.position) < 0.006) continue; // (it still lies there: the paws are on their way)
			const who = iv.mode === "frames" ? iv.to : iv.rat, g = pawGaps(rat[who], by[k]), best = Math.min(g.L, g.R);
			if (iv.wield && t - iv.t0 < 0.4 && best < 0.022) continue; // (swung from carrying to working, or picked up: closing in on it)
			if (best > LIM.grip) out.push({ t, kind: "grip", a: "obj:" + k, b: "rat:" + who, depth: Math.min(1, best), at: arr(O[k].holder.position), note: `no paw nearer than ${(best * 1000).toFixed(0)} mm` });
			else if (!iv.wield && Math.max(g.L, g.R) > 0.02 && O[k].holder.position.y > 0) out.push({ t, kind: "grip", a: "obj:" + k, b: "rat:" + iv.rat, depth: Math.min(1, Math.max(g.L, g.R)), at: arr(O[k].holder.position), note: `one paw ${(Math.max(g.L, g.R) * 1000).toFixed(0)} mm off` });
		}
		for (const k in by) { // walls
			const all = new THREE.Box3(); for (const P of by[k]) all.union(P.box);
			for (const P of by[k]) {
				if (!isThin(k, P) || P.box.max.x - P.box.min.x < 0.6 * (all.max.x - all.min.x) || P.box.max.y - P.box.min.y < 0.5 * (all.max.y - all.min.y)) continue; // (not what is in it)
				for (const q in by) if (q !== k && THIN.test(q) && [k, q].some((o) => ["held", "path"].includes(C.ivAt(o, t)?.mode))) for (const Q of by[q]) if (Q.box.intersectsBox(P.box) && Q.box.max.y - Q.box.min.y > 0.03) { const x = throughShell(k, P, q, Q); if (x && x.d > 0.004) told.push({ t, kind: "through", a: "obj:" + q, b: "obj:" + k, depth: Math.min(1, x.d), at: x.at, note: "their walls cross" }); }
				for (const R of W.rats) if (R.box.intersectsBox(P.box)) { const x = throughRat(R, P); if (x && x.d > LIM.through) told.push({ t, kind: "through", a: "obj:" + k, b: "rat:" + R.id, depth: Math.min(1, x.d), at: x.at, bone: x.bone }); }
				for (const q in by) if (q !== k && SHAFT.test(q) && by[q].some((p) => p.box.intersectsBox(P.box))) { const x = throughTool(q, by[q], P); if (x && x.d > 0.008) out.push({ t, kind: "through", a: "obj:" + q, b: "obj:" + k, depth: Math.min(1, x.d), at: x.at }); }
			}
		}
		for (const k in by) if (SHAFT.test(k) && C.ivAt(k, t)?.mode === "held" && O[k].holder.visible) { // a handle through a shelf: far too thin to be deep in anything
			let x = null; for (const P of W.statics) if (by[k].some((p) => p.box.intersectsBox(P.box))) { const y = throughTool(k, by[k], P); if (y && y.d > 0.008 && y.d > (x?.d ?? 0)) x = { ...y, P }; }
			if (x) out.push({ t, kind: "through", a: "kitchen", b: "obj:" + k, aMesh: x.P.label, depth: Math.min(1, x.d), at: x.at, note: "it goes right through it" });
		}
		for (const c of D.schedule.crew || []) { // partners on a shared tool
			if (c.sides || t < c.t0 + 0.35 || t > c.t1 - 0.35 || !by[c.tool]) continue;
			const g = pawGaps(rat[c.rat], by[c.tool]), best = Math.min(g.L, g.R); if (best > LIM.partner) out.push({ t, kind: "grip", a: "obj:" + c.tool, b: "rat:" + c.rat, depth: Math.min(1, best), at: arr(O[c.tool].holder.position), note: `partner's paws ${(best * 1000).toFixed(0)} mm off` });
		}
		const mine = (R) => !focus || focus.has(R.id);
		for (const k in by) { // tools that lie, lean or stand somewhere, once they are still
			const m = ["at", "in"].includes(C.ivAt(k, t)?.mode) && stateAt(k, t) !== "gone" && (SHAFT.test(k) || C.ivAt(k, t).mode === "in") && !FOOD.test(k), sig = m && O[k].holder.matrixWorld.elements.map((x) => x.toFixed(5)).join(); if (m && still[k] === sig) supports(k, by[k], W, t, told); still[k] = sig;
		}
		const lying = W.objs.filter((P) => P.key && ["at", "in"].includes(C.ivAt(P.key, t)?.mode) && stateAt(P.key, t) !== "gone");
		for (const R of W.rats) if (mine(R) || focus) {
			const s = D.stateOf(R.id, t); if (!s.airborne && !s.inside) { overhang(R, W, t, told); if (s.kind !== "hop" && !/^(settle|rear_up|hop_)/.test(s.clip) && !(t - s.t0 < 0.4)) hover(R, W, t, s, told); if (s.kind !== "walk" && s.kind !== "hop" && !/^(nap|scratch_|stretch|settle|rear_up)/.test(s.clip)) posture(R, W, t, told); }
			const line = tailLine(R), box = new THREE.Box3().setFromPoints(line.map((x) => x.p)).expandByScalar(0.008), worst = {}; // tails
			for (const P of lying) if (P.box.intersectsBox(box)) { const x = throughTail(line, P); if (x && x.d > (worst[P.key]?.d ?? 0)) worst[P.key] = x; }
			const c = {}; for (const P of W.statics) if (/^prop:/.test(P.ent) && P.box.intersectsBox(box)) { const L = []; for (const q of line) if (P.box.containsPoint(q.p)) { const d = C.sdRaw(P, q.p, 0.03); if (d?.behind && d.d > LIM.sunk) L.push({ d: d.d, p: q.p, n: q.n }); } const x = L.length && C.confirmDeepest(P, L, 4); if (x && x.d > (c[P.ent]?.d ?? 0)) c[P.ent] = x; }
			for (const k in c) told.push({ t, kind: "tail", a: k, b: "rat:" + R.id, depth: c[k].d, at: arr(c[k].p), bone: c[k].n, note: `its tail goes through it (the middle of it is ${(c[k].d * 1000).toFixed(0)} mm inside)` });
			for (const k in worst) told.push({ t, kind: "tail", a: "obj:" + k, b: "rat:" + R.id, depth: worst[k].d, at: worst[k].at, bone: worst[k].bone, note: `its tail goes through it (it would have to be ${(worst[k].d * 1000).toFixed(0)} mm higher or lower)` });
			for (const Q of W.rats) if (Q.id < R.id && Q.root.position.distanceTo(R.root.position) < 0.4) { // two tails through each other
				let w = null; for (const p of line) for (const q of tailLine(Q)) { const d = p.r + q.r - p.p.distanceTo(q.p); if (d > 0.0045 && d > 0.5 * (p.r + q.r) && d > (w?.d ?? 0)) w = { d, p }; }
				if (w) told.push({ t, kind: "tail", a: "rat:" + Q.id, b: "rat:" + R.id, depth: w.d, at: arr(w.p.p), bone: w.p.n, note: `their tails go through each other (${(w.d * 1000).toFixed(0)} mm)` });
			}
			const f = foldOf(R); if (f.deg > LIM.fold) told.push({ t, kind: "fold", a: "rat:" + R.id, b: "itself", depth: Math.min(1, f.deg / 1000), at: arr(f.p), bone: f.n, note: `its tail is folded: a corner of ${f.deg.toFixed(0)} degrees at one joint` });
			for (const Q of W.rats) if (Q.id !== R.id && Q.root.position.distanceTo(R.root.position) < 0.4) { const w = treads(Q, line); if (w) told.push({ t, kind: "tread", a: "rat:" + R.id, b: "rat:" + Q.id, depth: w.d, at: arr(w.p), bone: w.n, note: `${Q.id} has a paw on its tail` }); }
			const x = selfHit(R); if (x) told.push({ t, kind: "self", a: "rat:" + R.id, b: "itself", depth: x.d, at: x.at, bone: x.bone, note: x.note });
			for (const k in by) if (SHAFT.test(k) && by[k].some((p) => p.box.intersectsBox(R.box))) { const y = skewered(k, by[k], R); if (y && y.d > LIM.shaft) told.push({ t, kind: "through", a: "obj:" + k, b: "rat:" + R.id, depth: y.d, at: y.at, note: `its handle runs ${(y.d * 1000).toFixed(0)} mm under the skin` }); }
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
	for (const x of L.slice().sort((a, b) => a.t - b.t)) { const k = key(x), g = by.get(k); if (g && x.t - g.t1 <= (/^(self|tail)$/.test(x.kind) ? 3 : step * 2.2) + 1e-6) { g.t1 = x.t; g.n++; if (x.depth > g.depth) Object.assign(g, { depth: x.depth, tw: x.t, at: x.at, bone: x.bone, note: x.note, bMesh: x.bMesh, aMesh: x.aMesh, doing: x.doing }); } else { const q = { ...x, t0: x.t, t1: x.t, tw: x.t, n: 1 }; by.set(k, q); out.push(q); } }
	return out;
}
