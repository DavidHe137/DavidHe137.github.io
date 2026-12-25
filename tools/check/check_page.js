// Meshes against meshes, in-page half (used by stage_page.js). No rendering, no GPU skinning: it reads the
// director's CPU-side state while stepping the clock and tests cheap proxies.
//   rats     capsules fitted once per bone to the vertices that bone dominates (bone-local, so they follow
//            the pose exactly); whisker/eye bones skipped; hand/finger/prop bones are "paw" capsules
//   props    the meshes themselves (three-mesh-bvh), statics prebuilt once, director objects per sample
// Tests per sample: rat capsule vs mesh (closest point + inside test), rat vs rat (capsule pairs), object
// vertices vs meshes (decimated), rat support (down-rays). Kinds and rules follow the QA audit
// (tools/web/audit_page.mjs on the QA branch) so results line up with its gate: rat_rat, rat_prop,
// held_vs_holder, held_vs_surface, prop_prop, rat_sunk, rat_float. Plus rat_edge: a rat on the worktop whose hips or planted feet are past the counter's front edge.
import * as THREE from "three";
import { MeshBVH, acceleratedRaycast } from "three-mesh-bvh";

const SKIP_NAME = /^col_|^fx_|fx$|steam|haze|smoke|shadow|decal|droplet|puddle|helper|bubbles|flame|reflection/i;
const SKIP_MAT = /^(GLASS|LIQUID|FX_|SHADOW)|shadow|decal|reflection/i;
const SKIP_BONE = /whisker|eye|lid|brow|^ik_|^root$|tongue|teeth/i;
const PAW_BONE = /^(hand|finger|prop|thumb)/i;
let CAP = 0.05;
const EDGE = { y: 0.92, z: 0, x0: -2.04, x1: 1.05 }; // the worktop's front edge (the stove starts at x1)
const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _q = new THREE.Vector3(), _n = new THREE.Vector3();
const _cp = { point: new THREE.Vector3(), distance: 0, faceIndex: 0 };
const r3 = (x) => +x.toFixed(4);
const arr = (v) => [r3(v.x), r3(v.y), r3(v.z)];

let E, D, O, propRoot, kitchenRoot, statics = [], standBoxes = [], glassSupport = [], rats = [], objHolder = new Map(), ratRoot = new Map(), cams = [];

const worldVisible = (o) => { for (let n = o; n; n = n.parent) if (!n.visible) return false; return true; };
function eligible(o) {
	if (!o.isMesh || o.isInstancedMesh || o.isBatchedMesh || !o.geometry?.attributes?.position) return false;
	const m = Array.isArray(o.material) ? o.material[0] : o.material;
	if (SKIP_NAME.test(o.name) || SKIP_MAT.test(m?.name || "")) return false;
	if (m && m.transparent && m.depthWrite === false) return false;
	if (m && m.colorWrite === false) return false;
	return true;
}
function entityOf(mesh) {
	for (let n = mesh; n; n = n.parent) {
		if (objHolder.has(n)) return { id: "obj:" + objHolder.get(n), kind: "obj", key: objHolder.get(n) };
		if (ratRoot.has(n)) return { id: "rat:" + ratRoot.get(n), kind: "rat", key: ratRoot.get(n) };
		if (n.parent === propRoot) return { id: "prop:" + (n.name || "?"), kind: "prop" };
		if (n === kitchenRoot) return { id: "kitchen", kind: "kitchen" };
		if (n.parent === E.scene) return { id: "misc:" + (n.name || n.type), kind: "misc" };
	}
	return { id: "misc:?", kind: "misc" };
}
// Every ray of the check goes through a tree of its own (the live page has none: it draws its meshes in batches). "indirect"
// leaves the order of the triangles alone. A mesh whose points move gets the tree refitted.
const plainRaycast = THREE.Mesh.prototype.raycast; globalThis.__plain = (m, ray, hits) => plainRaycast.call(m, ray, hits); // (to compare)
THREE.Mesh.prototype.raycast = function (ray, hits) {
	const g = this.geometry, p = g?.attributes.position;
	if (this.isSkinnedMesh || this.isBatchedMesh || this.isInstancedMesh || !p || this.morphTargetInfluences?.length || (g.index || p).count < 300) return plainRaycast.call(this, ray, hits);
	const v = (p.data || p).version + (g.index?.version || 0);
	if (!g.boundsTree) { g.boundsTree = new MeshBVH(g, { maxLeafSize: 8, indirect: true }); g.userData._treeV = v; }
	else if (g.userData._treeV !== undefined && g.userData._treeV !== v) { g.boundsTree.refit(); g.userData._treeV = v; }
	return acceleratedRaycast.call(this, ray, hits);
};
function bvhOf(g) { if (!g.boundsTree) g.boundsTree = new MeshBVH(g, { maxLeafSize: 8 }); return g.boundsTree; }
function rcAll() { const r = new THREE.Raycaster(); r.layers.enableAll(); r.firstHitOnly = true; return r; }
function faceNormal(geom, fi, out) {
	const idx = geom.index, pos = geom.attributes.position;
	const i0 = idx ? idx.getX(fi * 3) : fi * 3, i1 = idx ? idx.getX(fi * 3 + 1) : fi * 3 + 1, i2 = idx ? idx.getX(fi * 3 + 2) : fi * 3 + 2;
	const a = new THREE.Vector3().fromBufferAttribute(pos, i0), b = new THREE.Vector3().fromBufferAttribute(pos, i1), c = new THREE.Vector3().fromBufferAttribute(pos, i2);
	return out.subVectors(c, b).cross(_w.subVectors(a, b)).normalize();
}
const _ray = new THREE.Ray(), DIRS = [new THREE.Vector3(1, 0.013, 0.007).normalize(), new THREE.Vector3(0.011, 1, 0.009).normalize(), new THREE.Vector3(0.006, 0.017, -1).normalize()];
function parityInside(bvh, q) { let odd = 0; for (const d of DIRS) { _ray.set(q, d); if (bvh.raycast(_ray, THREE.DoubleSide).length % 2 === 1) odd++; } return odd >= 2; }
// signed distance of world point p to part (negative = inside), limited to `maxD` (null when farther)
function signedDist(part, p, maxD) {
	_q.copy(p).applyMatrix4(part.inv);
	const hit = part.bvh.closestPointToPoint(_q, _cp, 0, maxD / part.scale);
	if (!hit) return null;
	const d = hit.distance * part.scale;
	faceNormal(part.geom, hit.faceIndex, _n);
	_v.subVectors(_q, hit.point);
	const len = _v.length();
	const behind = _n.dot(_v) < 0 && !(len > 1e-5 && -_n.dot(_v) / len < 0.7);
	if (behind && parityInside(part.bvh, _q)) return -d;
	return d;
}
// like signedDist but without the parity confirmation: {d, behind} or null
function sdRaw(part, p, maxD) {
	_q.copy(p).applyMatrix4(part.inv);
	const hit = part.bvh.closestPointToPoint(_q, _cp, 0, maxD / part.scale);
	if (!hit) return null;
	faceNormal(part.geom, hit.faceIndex, _n);
	_v.subVectors(_q, hit.point);
	const len = _v.length();
	return { d: hit.distance * part.scale, behind: _n.dot(_v) < 0 && !(len > 1e-5 && -_n.dot(_v) / len < 0.7), face: hit.faceIndex };
}
function within(part, p, r) { _q.copy(p).applyMatrix4(part.inv); return !!part.bvh.closestPointToPoint(_q, _cp, 0, r / part.scale); }
// deepest confirmed point among candidates [{d, p}] (parity checked deepest-first, at most `tries`)
function confirmDeepest(part, cands, tries = 6) {
	cands.sort((x, y) => y.d - x.d);
	for (let i = 0; i < Math.min(tries, cands.length); i++) { _q.copy(cands[i].p).applyMatrix4(part.inv); if (parityInside(part.bvh, _q)) return cands[i]; }
	return null;
}
function makePart(mesh, ent) {
	const mw = mesh.matrixWorld, s = new THREE.Vector3().setFromMatrixScale(mw);
	if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox();
	const path = []; for (let n = mesh; n && n.parent && n !== E.scene; n = n.parent) path.push(n.parent.children.indexOf(n));
	const part = { sid: ent.id + "/" + (mesh.name || "?") + "#" + path.join("."), mesh, geom: mesh.geometry, bvh: bvhOf(mesh.geometry), mw, inv: new THREE.Matrix4().copy(mw).invert(), scale: (Math.abs(s.x) + Math.abs(s.y) + Math.abs(s.z)) / 3 || 1, ent: ent.id, kind: ent.kind, key: ent.key, label: mesh.name || "?" };
	part.box = new THREE.Box3().copy(mesh.geometry.boundingBox).applyMatrix4(mw);
	return part;
}
// do the two meshes' surfaces cross? (cached per sample)
let crossCache = new Map();
function crosses(A, B) {
	const k = A.mesh.uuid + B.mesh.uuid;
	let v = crossCache.get(k);
	if (v === undefined) { _m4.copy(A.inv).multiply(B.mw); v = A.bvh.intersectsGeometry(B.geom, _m4); crossCache.set(k, v); }
	return v;
}
const _m4 = new THREE.Matrix4();
function refreshPart(part) { part.inv.copy(part.mw).invert(); part.box.copy(part.geom.boundingBox).applyMatrix4(part.mw); }

// ---- rat capsules: per bone, a capsule fitted (PCA) to the bone's dominant vertices in bone space ----
function fitRat(id) {
	const root = D.ratObjects[id];
	root.updateMatrixWorld(true);
	const byBone = new Map();
	root.traverse((m) => {
		if (!m.isSkinnedMesh || !eligible(m)) return;
		m.skeleton.update();
		const g = m.geometry, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, n = g.attributes.position.count, bones = m.skeleton.bones;
		const inv = new Map();
		for (let i = 0; i < n; i++) {
			let best = 0, bi = -1;
			for (let k = 0; k < 4; k++) { const w = sw.getComponent(i, k); if (w > best) { best = w; bi = si.getComponent(i, k); } }
			const bone = bones[bi]; if (!bone || SKIP_BONE.test(bone.name)) continue;
			m.getVertexPosition(i, _v); _v.applyMatrix4(m.matrixWorld);
			let I = inv.get(bone); if (!I) { I = new THREE.Matrix4().copy(bone.matrixWorld).invert(); inv.set(bone, I); }
			let L = byBone.get(bone); if (!L) byBone.set(bone, (L = []));
			const lp = _v.clone().applyMatrix4(I); lp.m = m; lp.i = i;
			L.push(lp);
		}
	});
	const caps = [];
	for (const [bone, P] of byBone) {
		if (P.length < 12) continue;
		const c = new THREE.Vector3(); for (const p of P) c.add(p); c.divideScalar(P.length);
		// principal axis by power iteration on the covariance
		let xx = 0, xy = 0, xz = 0, yy = 0, yz = 0, zz = 0;
		for (const p of P) { const x = p.x - c.x, y = p.y - c.y, z = p.z - c.z; xx += x * x; xy += x * y; xz += x * z; yy += y * y; yz += y * z; zz += z * z; }
		const u = new THREE.Vector3(1, 0.3, 0.2).normalize();
		for (let it = 0; it < 24; it++) { u.set(xx * u.x + xy * u.y + xz * u.z, xy * u.x + yy * u.y + yz * u.z, xz * u.x + yz * u.y + zz * u.z).normalize(); }
		const s = P.map((p) => _v.subVectors(p, c).dot(u)).sort((a, b) => a - b);
		const q = (arr, f) => arr[Math.min(arr.length - 1, Math.max(0, Math.floor(f * (arr.length - 1))))];
		let s0 = q(s, 0.04), s1 = q(s, 0.96);
		const a = c.clone().addScaledVector(u, s0), b = c.clone().addScaledVector(u, s1);
		const seg = new THREE.Line3(a, b);
		const rr = P.map((p) => seg.closestPointToPoint(p, true, _w).distanceTo(p)).sort((x, y) => x - y);
		const r = q(rr, O.capQ);
		// pull the end caps in by r so the capsule ends where the vertices end
		const len = s1 - s0;
		if (len > 2 * r) { a.addScaledVector(u, r * 0.8); b.addScaledVector(u, -r * 0.8); } else { a.copy(c); b.copy(c); }
		// bone space -> world radius: bones of a scaled rat carry the scale
		const sc = new THREE.Vector3().setFromMatrixScale(bone.matrixWorld), k = (sc.x + sc.y + sc.z) / 3;
		const stride = Math.max(1, Math.floor(P.length / O.boneVerts)), verts = [];
		for (let i = 0; i < P.length; i += stride) verts.push([P[i].m, P[i].i]);
		const rCore = q(rr, O.coreQ) * k;
		caps.push({ bone, name: bone.name, la: a, lb: b, rLocal: r, k, verts, rCore, paw: PAW_BONE.test(bone.name), a: new THREE.Vector3(), b: new THREE.Vector3(), r: r * k, box: new THREE.Box3() });
	}
	return { id, root, caps, box: new THREE.Box3() };
}
function poseRat(R) {
	R.root.updateMatrixWorld(true);
	R.box.makeEmpty();
	for (const c of R.caps) {
		c.a.copy(c.la).applyMatrix4(c.bone.matrixWorld); c.b.copy(c.lb).applyMatrix4(c.bone.matrixWorld);
		c.box.makeEmpty(); c.box.expandByPoint(c.a); c.box.expandByPoint(c.b); c.box.expandByScalar(c.r);
		R.box.union(c.box);
	}
}
// closest distance between segments p1-q1 and p2-q2 (Ericson 5.1.9); returns [d, point on 1]
const _d1 = new THREE.Vector3(), _d2 = new THREE.Vector3(), _r = new THREE.Vector3(), _c1 = new THREE.Vector3(), _c2 = new THREE.Vector3();
function segSeg(p1, q1, p2, q2) {
	_d1.subVectors(q1, p1); _d2.subVectors(q2, p2); _r.subVectors(p1, p2);
	const a = _d1.dot(_d1), e = _d2.dot(_d2), f = _d2.dot(_r);
	let s, t;
	if (a <= 1e-12 && e <= 1e-12) { s = t = 0; }
	else if (a <= 1e-12) { s = 0; t = Math.min(1, Math.max(0, f / e)); }
	else {
		const c = _d1.dot(_r);
		if (e <= 1e-12) { t = 0; s = Math.min(1, Math.max(0, -c / a)); }
		else {
			const b = _d1.dot(_d2), den = a * e - b * b;
			s = den !== 0 ? Math.min(1, Math.max(0, (b * f - c * e) / den)) : 0;
			t = (b * s + f) / e;
			if (t < 0) { t = 0; s = Math.min(1, Math.max(0, -c / a)); } else if (t > 1) { t = 1; s = Math.min(1, Math.max(0, (b - c) / a)); }
		}
	}
	_c1.copy(p1).addScaledVector(_d1, s); _c2.copy(p2).addScaledVector(_d2, t);
	return _c1.distanceTo(_c2);
}

// ---- schedule helpers (same rules as the audit) ----
function recipeT(t) { const c = D.duration; return ((t % c) + c) % c; }
function ivAt(id, t) { const L = D.schedule?.objects?.[id]; if (!L) return null; let iv = L[0]; for (const x of L) if (x.t0 <= t) iv = x; return iv; }
function containerChain(id, t) { const out = []; let iv = ivAt(id, t), g = 0; while (iv && iv.mode === "in" && iv.in && g++ < 6) { out.push(iv.in); iv = ivAt(iv.in, t); } if (iv && iv.mode === "path" && iv.inTo) out.push(iv.inTo); return out; }
function holdersOf(id, t) { const iv = ivAt(id, t); if (!iv) return []; return iv.rat ? [iv.rat] : iv.rats ? iv.rats.slice() : []; }
function allowed(x, t) {
	for (const r of O.allowRx) {
		const a = x.a || "", b = x.b || "";
		if (!(r.K.test(x.kind) && ((r.A.test(a) && r.B.test(b)) || (r.A.test(b) && r.B.test(a))))) continue;
		if (r.mesh && ![x.aMesh, x.bMesh].some((m) => new RegExp(r.mesh).test(m || ""))) continue;
		if (r.bones && !(x.bone && x.bone.split("/").every((y) => new RegExp(r.bones).test(y || "")))) continue;
		if (r.t && (t < r.t[0] || t > r.t[1])) continue;
		if (r.mode && ![a, b].every((e) => ivAt(e.slice(4), recipeT(t))?.mode === r.mode)) continue; // both of them on their way through the air, say
		if (r.clips) { const rs = [a, b].filter((e) => /^rat:/.test(e)).map((e) => e.slice(4)); if (!rs.some((id) => r.clips.includes(D.stateOf?.(id, t)?.clip))) continue; }
		const inObj = (oid, pad) => { const o = D.objects?.[oid]; if (!o || !x.at) return false; o.holder.updateWorldMatrix(true, true); return new THREE.Box3().setFromObject(o.holder).expandByScalar(pad).containsPoint(new THREE.Vector3(...x.at)); };
		if (r.within && !inObj(r.within, 0.02)) continue;
		if (r.withinOther) { const ob = [a, b].find((e) => /^obj:/.test(e) && r.B.test(e)); if (!ob || !inObj(ob.slice(4), 0.01)) continue; }
		return r.reason || true;
	}
	return null;
}

export async function init(opts = {}) {
	E = window.__engine; D = E.director;
	O = { tol: 0.010, ratTol: 0.005, pawTol: 0.016, sinkTol: 0.010, floatTol: 0.010, objTol: 0.010, capQ: 0.9, coreQ: 0.5, ratStride: 3, gateK: 1, boneVerts: 80, objVerts: 160, allow: [], viewCams: ["default", "counter", "wide"], ...opts };
	CAP = O.cap || 0.05;
	O.allowRx = (O.allow || []).map((a) => ({ ...a, A: new RegExp(a.a), B: new RegExp(a.b || ".*"), K: new RegExp(a.kind || ".*") }));
	propRoot = E.propsApi?.object || E.props?.object || null;
	for (const [id, o] of Object.entries(D.ratObjects || {})) ratRoot.set(o, id);
	for (const [id, o] of Object.entries(D.objects || {})) if (o.holder) objHolder.set(o.holder, id);
	E.scene.traverse((o) => { if (!kitchenRoot && /^kitchen_counter/.test(o.name)) { let n = o; while (n.parent && n.parent !== E.scene) n = n.parent; kitchenRoot = n; } });
	E.scene.updateMatrixWorld(true);
	const T0 = performance.now();
	statics = [];
	E.scene.traverse((o) => {
		if (!eligible(o) || o.isSkinnedMesh || !worldVisible(o)) return;
		const ent = entityOf(o);
		if (ent.kind === "rat" || ent.kind === "obj" || /^prop:dyn_/.test(ent.id)) return;
		const p = makePart(o, ent);
		if (!p.box.isEmpty() && isFinite(p.box.min.x)) { p.mw = o.matrixWorld.clone(); p.inv.copy(p.mw).invert(); statics.push(p); }
	});
	standBoxes = [];
	{ const seen = new Set(); const add = (n) => { if (!n || seen.has(n)) return; seen.add(n); const b = new THREE.Box3().setFromObject(n); if (!b.isEmpty()) standBoxes.push(b); };
		for (const n of Object.values(E.propsApi?.stands || {})) add(n);
		E.scene.traverse((o) => { if (/^stand_/.test(o.name || "") && !/^stand_.*_\d+$/.test(o.name)) add(o); }); }
	glassSupport = [];
	E.scene.traverse((o) => { const m = Array.isArray(o.material) ? o.material[0] : o.material; if (o.isMesh && worldVisible(o) && /glass|frost/i.test((m?.name || "") + o.name) && !/window|kitchen_glass|poster|jar|bottle|votive|wine|oven/i.test((m?.name || "") + o.name)) glassSupport.push(o); });
	rats = (D.rats || []).map(fitRat);
	cams = [];
	try {
		const C = await import("/src/engine/camera.js");
		for (const name of O.viewCams) { const b = C.BOOKMARKS?.[name]; if (!b) continue; const cam = new THREE.PerspectiveCamera(b.fov || 40, 1.6, 0.02, 40); cam.position.copy(b.pos); cam.lookAt(b.target); cam.updateMatrixWorld(true); cam.updateProjectionMatrix(); cams.push({ name, cam }); }
	} catch {}
	const staticSig = statics.map((p) => p.sid + ":" + matSig(p.mw) + ":" + p.geom.attributes.position.count).join(",");
	return { staticSig, statics: statics.length, rats: rats.length, capsules: rats.map((R) => R.caps.length), ms: Math.round(performance.now() - T0) };
}

// object parts for this sample (visible, eligible meshes of each director object)
function objectParts(ids = null) { // ids: only these
	const out = [];
	for (const [oid, o] of Object.entries(D.objects || {})) {
		if (ids && !ids.includes(oid)) continue;
		o.holder.updateMatrixWorld(true);
		o.holder.traverse((m) => {
			if (!eligible(m) || !worldVisible(m)) return;
			let p = m.userData.__chk; if (!p) p = m.userData.__chk = makePart(m, { id: "obj:" + oid, kind: "obj", key: oid });
			refreshPart(p);
			if (!p.box.isEmpty()) out.push(p);
		});
	}
	return out;
}
// CPU-skinned rat: one geometry (whisker triangles dropped) + BVH refitted per sample
function skinRat(R) {
	if (R.skinT === sampleId) return R.S;
	let S = R.S;
	if (!S) {
		const refs = [], idx = [], paw = [];
		R.root.traverse((m) => {
			if (!m.isSkinnedMesh || !eligible(m)) return;
			const g = m.geometry, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, bones = m.skeleton.bones, base = refs.length, n = g.attributes.position.count;
			const dom = new Int32Array(n);
			for (let v = 0; v < n; v++) { let best = 0, bi = -1; for (let k = 0; k < 4; k++) { const w = sw.getComponent(v, k); if (w > best) { best = w; bi = si.getComponent(v, k); } } dom[v] = bi; refs.push([m, v]); paw.push(PAW_BONE.test(bones[bi]?.name || "")); }
			const bad = (v) => /whisker/i.test(bones[dom[v]]?.name || "");
			const I = g.index, cnt = I ? I.count : n;
			for (let t = 0; t < cnt; t += 3) { const a = I ? I.getX(t) : t, b = I ? I.getX(t + 1) : t + 1, c = I ? I.getX(t + 2) : t + 2; if (bad(a) || bad(b) || bad(c)) continue; idx.push(a + base, b + base, c + base); }
		});
		const geom = new THREE.BufferGeometry();
		geom.setAttribute("position", new THREE.BufferAttribute(new Float32Array(refs.length * 3), 3));
		geom.setIndex(idx);
		S = R.S = { refs, geom, paw, bvh: null, part: null };
	}
	R.root.traverse((m) => m.isSkinnedMesh && m.skeleton.update());
	const pos = S.geom.attributes.position;
	const rootP = R.root.getWorldPosition(new THREE.Vector3());
	S.nan = 0;
	for (let v = 0; v < S.refs.length; v++) {
		const [m, vi] = S.refs[v]; m.getVertexPosition(vi, _pt); _pt.applyMatrix4(m.matrixWorld);
		if (!isFinite(_pt.x + _pt.y + _pt.z)) { _pt.copy(rootP); S.nan++; } // a non-finite bone matrix (reported as rig_nan)
		pos.setXYZ(v, _pt.x, _pt.y, _pt.z);
	}
	pos.needsUpdate = true;
	S.geom.computeBoundingBox();
	if (!S.bvh) { S.bvh = new MeshBVH(S.geom, { maxLeafSize: 8 }); S.geom.boundsTree = S.bvh; } else S.bvh.refit();
	const I4 = new THREE.Matrix4();
	S.part = S.part || { mesh: { uuid: "rat_" + R.id }, geom: S.geom, bvh: S.bvh, mw: I4, inv: I4.clone(), scale: 1, ent: "rat:" + R.id, kind: "rat", key: R.id, label: R.id, box: new THREE.Box3() };
	S.part.box.copy(S.geom.boundingBox);
	R.skinT = sampleId;
	return S;
}
function pawPoints(R) { return R.caps.filter((c) => c.paw).map((c) => c.a.clone().lerp(c.b, 0.5)); }
// max depth over: S's vertices inside P, and P's vertices inside S (both within the boxes' overlap).
// skipPaw: S vertices dominated by paw bones are exempt; pawPts: P vertices within 14 mm of a paw are exempt
function pairDepth(S, P, skipPaw, pawPts) {
	const ov = new THREE.Box3().copy(S.part.box).intersect(P.box).expandByScalar(0.004);
	if (ov.isEmpty()) return null;
	const pos = S.geom.attributes.position, inP = [], inS = [];
	for (let v = 0; v < pos.count; v += O.ratStride) {
		if (skipPaw && skipPaw[v]) continue;
		_pt.fromBufferAttribute(pos, v);
		if (!ov.containsPoint(_pt)) continue;
		const r = sdRaw(P, _pt, CAP);
		if (r && r.behind && r.d > O.tol * 0.5) inP.push({ d: r.d, p: _pt.clone() });
	}
	const W = worldVerts(P);
	for (let v = 0; v < W.length; v += 3) {
		_pt.set(W[v], W[v + 1], W[v + 2]);
		if (!ov.containsPoint(_pt)) continue;
		if (pawPts && pawPts.some((q) => q.distanceToSquared(_pt) < 0.014 * 0.014)) continue;
		const r = sdRaw(S.part, _pt, CAP);
		if (r && r.behind && r.d > O.tol * 0.5) inS.push({ d: r.d, p: _pt.clone() });
	}
	const a = inP.length ? confirmDeepest(P, inP) : null, b = inS.length ? confirmDeepest(S.part, inS) : null;
	const w = !a ? b : !b ? a : a.d >= b.d ? a : b;
	return w ? { d: w.d, at: w.p } : null;
}
// world-space vertex positions of a part: cached for statics, refreshed per sample for moving parts
function worldVerts(P) {
	const pos = P.geom.attributes.position;
	if (P.wv && (P.wvT === sampleId || (P.kind !== "obj" && P.kind !== "rat"))) return P.wv; // (a rat kept the points of the first sample for ever: false touches, and true ones missed)
	const W = P.wv && P.wv.length === pos.count * 3 ? P.wv : new Float32Array(pos.count * 3);
	for (let v = 0; v < pos.count; v++) { _w.fromBufferAttribute(pos, v).applyMatrix4(P.mw); W[v * 3] = _w.x; W[v * 3 + 1] = _w.y; W[v * 3 + 2] = _w.z; }
	P.wv = W; P.wvT = sampleId;
	return W;
}
let sampleId = 0;
function boneOfPoint(R, p) { let best = null, bd = Infinity; for (const c of R.caps) { const d = new THREE.Line3(c.a, c.b).closestPointToPoint(p, true, _w).distanceTo(p) - c.r; if (d < bd) { bd = d; best = c.name; } } return best; }
const _seg = new THREE.Line3(), _pt = new THREE.Vector3();

// opts.only: check just that rat (its props, its rat pairs, objects it holds, its support), uncached
export function sample(t, { only = null, focus = null } = {}) { // focus: Set of rats and things: only what has to do with one of them
	const noCache = !!only;
	const issues = [];
	crossCache = new Map();
	sampleId++;
	let _tm = performance.now();
	const rt = recipeT(t);
	const push = (x) => { x.t = t; const al = allowed(x, t); if (al) x.allowed = al; issues.push(x); };
	for (const R of rats) poseRat(R);
	const objs = objectParts();
	const heldBy = (oid) => holdersOf(oid, rt);
	TM.rig = (TM.rig || 0) + performance.now() - _tm; _tm = performance.now();
	// rig sanity: a bone whose world matrix is not finite collapses its vertices (or hides them) in the render
	for (const R of only ? [] : rats) {
		const bad = [];
		R.root.traverse((o) => { if (o.isBone && !o.matrixWorld.elements.every(Number.isFinite)) bad.push(o.name); });
		if (bad.length) push({ kind: "rig_nan", a: "rat:" + R.id, rat: R.id, depth: 0, bone: bad.slice(0, 4).join(","), at: arr(R.root.getWorldPosition(new THREE.Vector3())) });
	}
	TM.start = (TM.start || 0) + performance.now() - _tm; _tm = performance.now();
	// rat vs static parts and object parts: fat capsules find candidate pairs; then the rat is CPU-skinned into
	// a refitted BVH and depth is measured both ways (rat vertices inside the prop, prop vertices inside the
	// rat), as the audit does with the real meshes. A held object ignores the holder's paw vertices.
	for (const R of rats) {
		if (R.root.visible === false || (only && R.id !== only)) continue;
		// cache: same pose (every bone matrix) + same nearby objects (matrices, held state) = same answer
		R.hash = poseHash(R);
		const mine = !focus || focus.has(R.id), near = objs.filter((P) => R.box.intersectsBox(P.box) && (mine || focus.has(P.key)));
		if (!mine && !near.length) continue;
		const ck = (mine ? "rp|" : "rf|") + R.id + "|" + R.hash + "|" + near.map((P) => P.sid + ":" + matSig(P.mw) + (heldBy(P.key).includes(R.id) ? "h" : "")).join(",");
		const hitC = noCache ? null : CACHE.get(ck);
		if (hitC) { STATS.hit++; for (const x of hitC) push({ ...x }); continue; }
		STATS.miss++;
		const worst = new Map();
		for (const P of mine ? statics.concat(near) : near) {
			if (!R.box.intersectsBox(P.box)) continue;
			const isObj = P.kind === "obj";
			const held = isObj && heldBy(P.key).includes(R.id);
			let touch = false;
			for (const c of R.caps) {
				if (touch) break;
				if (!c.box.intersectsBox(P.box) || (held && c.paw)) continue;
				const len = c.a.distanceTo(c.b), n = Math.min(6, Math.max(2, Math.ceil(len / Math.max(0.004, c.r)) + 1));
				const g = Math.max(c.rCore, c.r - O.tol * O.gateK); // clearly deeper than a resting touch
				for (let i = 0; i < n && !touch; i++) { _pt.lerpVectors(c.a, c.b, i / (n - 1)); if (within(P, _pt, g)) touch = true; }
			}
			if (!touch) continue;
			const S = skinRat(R);
			if (!crosses(P, S.part)) continue; // no surface crossing: apart, or wholly inside a closed shell (merged room/dressing)
			const r = pairDepth(S, P, held ? S.paw : null, held ? pawPoints(R) : null);
			if (!r || r.d <= O.tol) continue;
			const bone = boneOfPoint(R, r.at);
			const tol = PAW_BONE.test(bone || "") ? O.pawTol : O.tol;
			if (r.d <= tol) continue;
			const kind = held ? "held_vs_holder" : "rat_prop", me = "rat:" + R.id, key = kind + "|" + P.ent, w = worst.get(key);
			if (!w || w.depth < r.d) worst.set(key, { kind, a: P.ent < me ? P.ent : me, b: P.ent < me ? me : P.ent, rat: R.id, obj: isObj ? P.key : null, aMesh: P.label, bMesh: R.id, depth: r3(Math.min(r.d, CAP)), at: arr(r.at), bone });
		}
		if (!noCache) CACHE.set(ck, [...worst.values()]);
		for (const x of worst.values()) push({ ...x });
	}
	TM.ratprop = (TM.ratprop || 0) + performance.now() - _tm; _tm = performance.now();
	// rat vs rat: fat capsules for candidates, exact skinned depth both ways
	for (let i = 0; i < rats.length; i++) for (let j = i + 1; j < rats.length; j++) {
		const A = rats[i], B = rats[j];
		if (only && A.id !== only && B.id !== only) continue;
		if (focus && !focus.has(A.id) && !focus.has(B.id)) continue;
		if (!A.box.intersectsBox(B.box)) continue;
		let cand = false;
		for (const ca of A.caps) { for (const cb of B.caps) { if (ca.box.intersectsBox(cb.box) && segSeg(ca.a, ca.b, cb.a, cb.b) < Math.max(ca.rCore + cb.rCore, ca.r + cb.r - O.ratTol * O.gateK)) { cand = true; break; } } if (cand) break; }
		if (!cand) continue;
		const ck = "rr|" + A.id + "|" + A.hash + "|" + B.id + "|" + B.hash;
		let x = noCache ? undefined : CACHE.get(ck);
		if (x === undefined) {
			STATS.miss++;
			const SA = skinRat(A), SB = skinRat(B);
			const cut = crosses(SA.part, SB.part), r1 = cut && pairDepth(SA, SB.part, null), r2 = cut && pairDepth(SB, SA.part, null);
			const r = !r1 ? r2 : !r2 ? r1 : r1.d >= r2.d ? r1 : r2;
			x = !r || r.d <= O.ratTol ? null : { kind: "rat_rat", a: "rat:" + A.id, b: "rat:" + B.id, rats: [A.id, B.id], depth: r3(Math.min(r.d, CAP)), at: arr(r.at), bone: boneOfPoint(A, r.at) + "/" + boneOfPoint(B, r.at) };
			if (!noCache) CACHE.set(ck, x);
		} else STATS.hit++;
		if (!x) continue;
		x = { ...x };
		const bone = x.bone;
		if (bone.split("/").every((b) => /^(hand|finger)/.test(b))) x.allowed = "paw-to-paw contact (hand-up / crew grip)";
		push(x);
	}
	TM.ratrat = (TM.ratrat || 0) + performance.now() - _tm; _tm = performance.now();
	// objects vs statics / other objects: vertices both ways (deepest-first parity), surfaces must cross
	{
		const byObj = new Map();
		for (const p of objs) { let L = byObj.get(p.key); if (!L) byObj.set(p.key, (L = [])); L.push(p); }
		const depthIn = (A, B, ov) => { // A's vertices inside B
			const W = worldVerts(A), cands = [];
			for (let v = 0; v < W.length; v += 3) {
				_pt.set(W[v], W[v + 1], W[v + 2]);
				if (!ov.containsPoint(_pt)) continue;
				const r = sdRaw(B, _pt, CAP);
				if (r && r.behind && r.d > O.objTol) cands.push({ d: r.d, p: _pt.clone() });
			}
			return cands.length ? confirmDeepest(B, cands) : null;
		};
		for (const [oid, parts] of byObj) {
			const box = new THREE.Box3(); for (const p of parts) box.union(p.box);
			const chain = containerChain(oid, rt), holders = heldBy(oid);
			if (only && !holders.includes(only)) continue;
			const worst = new Map();
			for (const B of statics.concat(objs)) {
				if (B.kind === "obj" && (only ? B.key === oid : B.key <= oid)) continue; // each object pair once (and not itself)
				if (!box.intersectsBox(B.box)) continue;
				if (B.kind === "obj" && (chain.includes(B.key) || containerChain(B.key, rt).includes(oid))) continue; // food in its bowl
				for (const A of parts) {
					if (!A.box.intersectsBox(B.box)) continue;
					// memo: a pair whose two world matrices did not change since it was last measured (resting
					// objects, statics) gives the same answer
					const mk = "pp|" + A.sid + "|" + B.sid + "|" + matSig(A.mw) + "|" + matSig(B.mw);
					let m = noCache ? null : CACHE.get(mk);
					if (!m) {
						let r = null;
						if (crosses(A, B)) { // no seam: apart, or wholly inside a closed shell (a room box)
							const ov = new THREE.Box3().copy(A.box).intersect(B.box).expandByScalar(0.002);
							const r1 = depthIn(A, B, ov), r2 = depthIn(B, A, ov);
							r = !r1 ? r2 : !r2 ? r1 : r1.d >= r2.d ? r1 : r2;
							if (r) r = { d: r.d, p: arr(r.p) };
						}
						m = { r }; if (!noCache) CACHE.set(mk, m);
					}
					const r = m.r;
					if (!r) continue;
					const kind = holders.length || (B.kind === "obj" && heldBy(B.key).length) ? "held_vs_surface" : "prop_prop";
					const [a, b] = A.ent < B.ent ? [A.ent, B.ent] : [B.ent, A.ent];
					const key = kind + "|" + a + "|" + b, w = worst.get(key);
					if (!w || w.depth < r.d) worst.set(key, { kind, a, b, obj: oid, aMesh: A.label, bMesh: B.label, depth: r3(Math.min(r.d, CAP)), at: r.p, holders: holders.length ? holders : B.kind === "obj" ? heldBy(B.key) : [] });
				}
			}
			for (const x of worst.values()) push(x);
		}
	}
	TM.objs = (TM.objs || 0) + performance.now() - _tm; _tm = performance.now();
	// rat support (down-rays at the root, as in the audit)
	{
		const targets = statics.map((p) => p.mesh).concat(glassSupport);
		for (const p of objs) if (ivAt(p.key, rt)?.mode === "at") targets.push(p.mesh);
		const rc = rcAll();
		for (const R of rats) {
			if (only && R.id !== only) continue;
			const p = R.root.getWorldPosition(new THREE.Vector3()), st = D.stateOf?.(R.id, t) || {};
			// past the front edge: the root can stand on the counter while the pose (a tug, a sprawl) hangs in the air
			if (!st.airborne && !st.inside && Math.abs(p.y - EDGE.y) < 0.012 && p.x > EDGE.x0 && p.x < EDGE.x1) {
				if (!R.edgeBones) { R.edgeBones = []; R.root.traverse((o) => { if (o.isBone && /^(hips|pelvis|foot|toe)/i.test(o.name)) R.edgeBones.push(o); }); }
				let d = 0, at = null, bone = null;
				for (const b of R.edgeBones) {
					b.getWorldPosition(_v);
					const hips = /^(hips|pelvis)/i.test(b.name);
					if (!hips && _v.y > EDGE.y + 0.02) continue; // a foot in the air may be anywhere
					const over = _v.z - (hips ? EDGE.z - 0.015 : EDGE.z - 0.002);
					if (over > d) { d = over; at = arr(_v); bone = b.name; }
				}
				if (d > O.tol * 0.5) push({ kind: "rat_edge", a: "rat:" + R.id, b: "counter_edge", rat: R.id, bone, depth: r3(d), at });
			}
			let hit = null, gyMax = -Infinity;
			for (const [dx, dz] of [[0, 0], [0.015, 0], [-0.015, 0], [0, 0.015], [0, -0.015]]) {
				rc.set(new THREE.Vector3(p.x + dx, p.y + 0.06, p.z + dz), new THREE.Vector3(0, -1, 0)); rc.far = 0.6;
				const h = rc.intersectObjects(targets, false)[0];
				if (h) { gyMax = Math.max(gyMax, h.point.y); if (!hit) hit = h; }
			}
			if (!hit) { push({ kind: "no_support", a: "rat:" + R.id, rat: R.id, depth: 0, at: arr(p) }); continue; }
			let gy = hit.point.y;
			for (const sb of standBoxes) if (p.x > sb.min.x - 0.005 && p.x < sb.max.x + 0.005 && p.z > sb.min.z - 0.005 && p.z < sb.max.z + 0.005 && Math.abs(p.y - sb.max.y) < 0.02) gy = Math.max(gy, sb.max.y);
			const ent = entityOf(hit.object).id;
			if (gy > p.y + O.sinkTol && !st.inside) push({ kind: "rat_sunk", a: "rat:" + R.id, b: ent, rat: R.id, bMesh: hit.object.name, depth: r3(gy - p.y), at: arr(p) });
			else if (Math.max(gy, Math.min(gyMax, p.y + 0.02)) < p.y - O.floatTol && !st.airborne) push({ kind: "rat_float", a: "rat:" + R.id, b: ent, rat: R.id, bMesh: hit.object.name, depth: r3(p.y - Math.max(gy, gyMax)), at: arr(p) });
		}
	}
	TM.support = (TM.support || 0) + performance.now() - _tm;
	return issues;
}
export const TM = {};
// result cache, persisted by the driver between runs
let CACHE = new Map();
export const STATS = { hit: 0, miss: 0 };
export function importCache(entries) { CACHE = new Map(entries || []); }
export function exportCache() { return [...CACHE.entries()]; }
const _bones = new WeakMap();
function poseHash(R) {
	let L = _bones.get(R); if (!L) { L = []; R.root.traverse((o) => o.isBone && !SKIP_BONE.test(o.name) && L.push(o)); _bones.set(R, L); }
	let h = 0;
	for (const b of L) { const e = b.matrixWorld.elements; for (let i = 0; i < 16; i++) if (i % 4 !== 3) h = (Math.imul(h, 31) + Math.round(e[i] * 1e6)) | 0; }
	return h.toString(36);
}
function matSig(m) { const e = m.elements; let h = 0; for (let i = 0; i < 16; i++) h = (Math.imul(h, 31) + Math.round(e[i] * 1e6)) | 0; return h.toString(36); }

// which viewer cameras see world point `at` (on screen, not occluded by static meshes)
export function visibility(at) {
	const out = [], P = new THREE.Vector3(...at), rc = rcAll(), occ = statics.map((p) => p.mesh);
	for (const { name, cam } of cams) {
		_v.copy(P).project(cam);
		if (_v.z > 1 || Math.abs(_v.x) > 0.95 || Math.abs(_v.y) > 0.95) continue;
		const dir = P.clone().sub(cam.position), dist = dir.length();
		rc.set(cam.position, dir.normalize()); rc.far = dist - 0.012;
		if (!rc.intersectObjects(occ, false)[0]) out.push(name);
	}
	return out;
}
// provenance: the task step whose segment the rat is in at t (director segments carry .src)
export function sourceOf(rat, t) {
	const rt = recipeT(t), L = D.schedule?.segments?.[rat] || [];
	for (const s of L) if (s.t0 <= rt && rt < s.t1) return { src: s.src || null, kind: s.kind, clip: s.clip, waiting: !!(s.fill || s.kind === "idle") };
	return null;
}
export function stepOf(src) {
	if (!src || !/#/.test(src)) return null;
	const [task, ix] = src.split("#");
	const T = (D.config?.tasks || []).find((x) => x.id === task);
	const st = T?.steps?.[+ix];
	if (!st) return null;
	const s = { ...st }; delete s.note; delete s._note;
	return JSON.stringify(s).slice(0, 160);
}
// debugging: the intermediate values for one rat/object pair at the current pose
export function debug(ratId, objId) {
	const R = rats.find((r) => r.id === ratId); poseRat(R);
	const parts = objectParts().filter((p) => p.key === objId);
	const S = skinRat(R);
	return { ratBox: [arr(R.box.min), arr(R.box.max)], solidBox: [arr(S.part.box.min), arr(S.part.box.max)], root: arr(R.root.getWorldPosition(new THREE.Vector3())),
		parts: parts.map((P) => ({ label: P.label, box: [arr(P.box.min), arr(P.box.max)], hit: R.box.intersectsBox(P.box), depth: pairDepth(S, P, null, null) })) };
}

// for tools/check/stage_page.js
export const world = (ids = null) => ({ statics, objs: objectParts(ids), rats, glassSupport, standBoxes });
// a part for a mesh whose points are in the world already and move
export function skinPart(S, geom, id) { if (!S) { const I = new THREE.Matrix4(); S = { mesh: { uuid: "part_" + id }, geom, bvh: new MeshBVH(geom, { maxLeafSize: 8 }), mw: I, inv: I.clone(), scale: 1, ent: "rat:" + id, kind: "rat", key: id, label: id, box: new THREE.Box3() }; geom.boundsTree = S.bvh; } else S.bvh.refit(); S.box.copy(geom.boundingBox); return S; }
export { signedDist, sdRaw, faceNormal, confirmDeepest, within, ivAt, recipeT, entityOf, poseRat, skinRat, allowed, objectParts };
