// Copy of QA's tools/web/audit_page.mjs (claude/kitchen-v2-qa @ 57ac6bc) with a `focus` option for tools/touchup_search.mjs.
// In-page half of the QA audit (SPEC §24c). Loaded by tools/web/audit.mjs with
//   const A = await import("/__qa/audit_page.mjs"); A.init(opts); A.sample(t) ...
// It reads only public hooks: window.__engine (scene, director, propsApi), director.schedule / stateOf.
//
// Entities: every eligible mesh belongs to one entity
//   rat:<id>      skinned rat (baked to world space per sample with StaticGeometryGenerator)
//   obj:<id>      director object holder (obj_<id> under the scene)
//   prop:<name>   a top-level child of the props root (static)
//   kitchen       kitchen.glb (static; kitchen<->kitchen pairs are not checked)
//   misc:<name>   anything else at scene top level (record player, posters, letterboard)
// Meshes that are not solid are skipped: FX, glass, liquids, contact shadows, col_* proxies (SKIP_* below).
//
// Interpenetration depth (metres): for an intersecting pair (BVH bvhcast + exact tri-tri test), the max
// over A's vertices in the overlap box of their distance inside B (closest point on B, sign from B's face
// normal) and vice versa, capped at CAP. Resting contacts (feet on counters) stay below opts.depthTol.
import * as THREE from "three";
import { MeshBVH, StaticGeometryGenerator } from "three-mesh-bvh";

const SKIP_NAME = /^col_|^fx_|fx$|steam|haze|smoke|shadow|decal|droplet|puddle|helper|bubbles|flame|reflection/i;
const SKIP_MAT = /^(GLASS|LIQUID|FX_|SHADOW)|shadow|decal|reflection/i;
const CAP = 0.05;
const _v = new THREE.Vector3(), _w = new THREE.Vector3(), _m = new THREE.Matrix4(), _inv = new THREE.Matrix4();
const _line = new THREE.Line3(), _cp = { point: new THREE.Vector3(), distance: 0, faceIndex: 0 };

let E, D, THREE_, O = {}, kitchenRoot, ratRoot = new Map(), objHolder = new Map(), propRoot, setBox;
let glassSupport = [], standBoxes = [], viewCams = [], templates = [], staticParts = [], ratGen = {}, prev = { t: null, rat: {}, obj: {} }, idleRun = {};

// gpu_batch moves batched source meshes to a layer no camera renders; a default Raycaster (layer 0) would skip
// them, so every audit ray tests all layers
function rcAll() { const r = new THREE.Raycaster(); r.layers.enableAll(); return r; }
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
		if (n.parent === E.scene) return { id: "misc:" + (n.name === "Scene" ? firstMeshName(n) : n.name || n.type), kind: "misc" };
	}
	return { id: "misc:?", kind: "misc" };
}
function firstMeshName(n) { let s = null; n.traverse((o) => { if (!s && o.isMesh && o.name) s = o.name; }); return /record|platter|tonearm/.test(s || "") ? "record_player" : s || "group"; }
function bvhOf(geom) { if (!geom.boundsTree) geom.boundsTree = new MeshBVH(geom, { maxLeafSize: 8 }); return geom.boundsTree; }
function worldBox(part) { if (!part.geom.boundingBox) part.geom.computeBoundingBox(); return new THREE.Box3().copy(part.geom.boundingBox).applyMatrix4(part.mw); }
const r3 = (x) => +x.toFixed(4);
const arr = (v) => [r3(v.x), r3(v.y), r3(v.z)];

export async function init(opts = {}) {
	E = window.__engine; D = E.director; THREE_ = E.THREE || THREE;
	O = { depthTol: 0.004, pawR: 0.014, pawTol: 0.010, sinkTol: 0.012, floatTol: 0.02, objFloatTol: 0.008, ratR: 0.026, maxVerts: 3000, allow: [], ...opts };
	O.allowRx = (O.allow || []).map((a) => ({ ...a, A: new RegExp(a.a), B: new RegExp(a.b || ".*"), K: new RegExp(a.kind || ".*") }));
	propRoot = E.propsApi?.object || E.props?.object || null;
	// viewer cameras for "would anyone see it" (default + counter bookmarks, 16:10)
	viewCams = [];
	try {
		const C = await import("/src/engine/camera.js");
		for (const name of O.viewCams || ["default", "counter"]) {
			const b = C.BOOKMARKS?.[name]; if (!b) continue;
			const cam = new THREE.PerspectiveCamera(b.fov || 40, 1.6, 0.02, 40);
			cam.position.copy(b.pos); cam.lookAt(b.target); cam.updateMatrixWorld(true); cam.updateProjectionMatrix();
			viewCams.push({ name, cam });
		}
	} catch {}
	for (const [id, o] of Object.entries(D?.ratObjects || {})) ratRoot.set(o, id);
	for (const [id, o] of Object.entries(D?.objects || {})) if (o.holder) objHolder.set(o.holder, id);
	kitchenRoot = null;
	E.scene.traverse((o) => { if (!kitchenRoot && /^kitchen_counter/.test(o.name)) { let n = o; while (n.parent && n.parent !== E.scene) n = n.parent; kitchenRoot = n; } });
	E.scene.updateMatrixWorld(true);
	setBox = kitchenRoot ? new THREE.Box3().setFromObject(kitchenRoot) : new THREE.Box3(new THREE.Vector3(-3, -0.1, -3), new THREE.Vector3(4, 3, 2));
	standBoxes = [];
	{ const seen = new Set(); const add = (n) => { if (!n || seen.has(n)) return; seen.add(n); n.updateWorldMatrix(true, true); const b = new THREE.Box3().setFromObject(n); if (!b.isEmpty()) standBoxes.push(b); };
		for (const n of Object.values(E.propsApi?.stands || {})) add(n);
		E.scene.traverse((o) => { if (/^stand_/.test(o.name || "") && !/^stand_.*_\d+$/.test(o.name)) add(o); }); }
	// glass shelves (fridge) are real support even though they are skipped for interpenetration
	glassSupport = [];
	E.scene.traverse((o) => { const m = Array.isArray(o.material) ? o.material[0] : o.material; if (o.isMesh && worldVisible(o) && /glass|frost/i.test((m?.name || "") + o.name) && !/window|kitchen_glass|poster|jar|bottle|votive|wine|oven/i.test((m?.name || "") + o.name)) glassSupport.push(o); });
	// static parts: world matrices fixed after load
	staticParts = []; templates = [];
	const t0 = performance.now();
	E.scene.traverse((o) => {
		if (!eligible(o) || o.isSkinnedMesh) return;
		const ent = entityOf(o);
		if (ent.kind === "rat" || ent.kind === "obj") return;
		if (!worldVisible(o)) return;
		if (/^prop:dyn_/.test(ent.id)) return; // director source nodes (templates), not scene props; see templateCheck()
		const part = { mesh: o, geom: o.geometry, mw: o.matrixWorld.clone(), ent: ent.id, kind: ent.kind, label: o.name || "?" };
		part.box = worldBox(part);
		if (part.box.isEmpty() || !isFinite(part.box.min.x)) return;
		part.bvh = bvhOf(o.geometry);
		staticParts.push(part);
	});
	return { statics: staticParts.length, buildMs: Math.round(performance.now() - t0), setBox: [arr(setBox.min), arr(setBox.max)], rats: D?.rats?.length || 0, objects: Object.keys(D?.objects || {}).length, standins: E.standins ? [...(E.standins.keys?.() || [])] : window.__stats?.standins ?? null };
}

// ---------------- geometry helpers ----------------
function faceNormal(geom, fi, out) {
	const idx = geom.index, pos = geom.attributes.position;
	const i0 = idx ? idx.getX(fi * 3) : fi * 3, i1 = idx ? idx.getX(fi * 3 + 1) : fi * 3 + 1, i2 = idx ? idx.getX(fi * 3 + 2) : fi * 3 + 2;
	const a = new THREE.Vector3().fromBufferAttribute(pos, i0), b = new THREE.Vector3().fromBufferAttribute(pos, i1), c = new THREE.Vector3().fromBufferAttribute(pos, i2);
	return out.subVectors(c, b).cross(_w.subVectors(a, b)).normalize();
}
// max depth of A's vertices (inside `box`, world) inside B; `skip(p)` exempts world points (paws)
function depthInside(A, B, box, skip) {
	const pos = A.geom.attributes.position, n = pos.count, stride = Math.max(1, Math.ceil(n / O.maxVerts));
	_inv.copy(B.mw).invert();
	const sB = new THREE.Vector3().setFromMatrixScale(B.mw), scaleB = (Math.abs(sB.x) + Math.abs(sB.y) + Math.abs(sB.z)) / 3 || 1;
	const nrm = new THREE.Vector3(), p = new THREE.Vector3(), q = new THREE.Vector3();
	let best = 0, at = null, skipped = 0;
	for (let i = 0; i < n; i += stride) {
		p.fromBufferAttribute(pos, i).applyMatrix4(A.mw);
		if (!box.containsPoint(p)) continue;
		q.copy(p).applyMatrix4(_inv);
		const hit = B.bvh.closestPointToPoint(q, _cp, 0, CAP / scaleB);
		if (!hit) continue;
		faceNormal(B.geom, hit.faceIndex, nrm);
		_v.subVectors(q, hit.point);
		const len = _v.length();
		if (nrm.dot(_v) >= 0) continue; // outside
		if (len > 1e-5 && -nrm.dot(_v) / len < 0.7) continue; // beside an open edge (planes, shells), not inside
		const d = Math.min(CAP, hit.distance * scaleB);
		if (d <= best) continue;
		if (!parityInside(B, q)) continue; // merged/open meshes: the face-normal test alone over-reports
		if (skip && skip(p)) { skipped++; continue; }
		best = d; at = p.clone();
	}
	return { d: best, at, skipped };
}
// ray-parity inside test (local space of B): odd crossings along at least 2 of 3 axis rays
const _ray = new THREE.Ray(), DIRS = [new THREE.Vector3(1, 0.013, 0.007).normalize(), new THREE.Vector3(0.011, 1, 0.009).normalize(), new THREE.Vector3(0.006, 0.017, -1).normalize()];
function parityInside(B, q) {
	let odd = 0;
	for (const d of DIRS) {
		_ray.set(q, d);
		const hits = B.bvh.raycast(_ray, THREE.DoubleSide);
		if (hits.length % 2 === 1) odd++;
	}
	return odd >= 2;
}
// exact intersection of two parts; returns null or {segs, size, centre, depth, at}
function intersect(A, B, skip) {
	_m.copy(A.mw).invert().multiply(B.mw);
	const segBox = new THREE.Box3();
	let count = 0;
	A.bvh.bvhcast(B.bvh, _m, {
		intersectsTriangles(t1, t2) {
			if (t1.intersectsTriangle(t2, _line)) {
				count++;
				segBox.expandByPoint(_v.copy(_line.start).applyMatrix4(A.mw));
				segBox.expandByPoint(_v.copy(_line.end).applyMatrix4(A.mw));
				if (count > 400) return true;
			}
			return false;
		},
	});
	if (!count) return null;
	const box = new THREE.Box3().copy(A.box).intersect(B.box).expandByScalar(0.004);
	const ab = depthInside(A, B, box, skip), ba = depthInside(B, A, box, skip);
	const w = ab.d >= ba.d ? ab : ba;
	return { tris: count, size: segBox.getSize(_v).length(), centre: segBox.getCenter(new THREE.Vector3()), depth: w.d, at: w.at || segBox.getCenter(new THREE.Vector3()), skipped: ab.skipped + ba.skipped };
}

// ---------------- schedule helpers ----------------
function ivAt(id, t) { const L = D.schedule?.objects?.[id]; if (!L) return null; let iv = L[0]; for (const x of L) if (x.t0 <= t) iv = x; return iv; }
function containerChain(id, t) { const out = []; let iv = ivAt(id, t), g = 0; while (iv && iv.mode === "in" && iv.in && g++ < 6) { out.push(iv.in); iv = ivAt(iv.in, t); } if (iv && iv.mode === "path" && iv.inTo) out.push(iv.inTo); return out; }
function holdersOf(id, t) { const iv = ivAt(id, t); if (!iv) return []; return iv.rat ? [iv.rat] : iv.rats ? iv.rats.slice() : []; }
function recipeT(t) { const c = D.duration || 720; const rt = D.recipeTime ?? t; return ((rt % c) + c) % c; }
function pawPoints(ratId) {
	const rig = D.rigs?.[ratId]; if (!rig) return [];
	const out = [];
	for (const b of ["handL", "handR", "propL", "propR", "finger_2_02L", "finger_2_02R"]) { const bone = rig.bone?.(b); if (bone) out.push(bone.getWorldPosition(new THREE.Vector3())); }
	return out;
}
// index of the baked rat geometry without whisker triangles (vertex order follows the source meshes)
function solidIndex(meshes, baked) {
	const keep = [];
	let base = 0;
	for (const m of meshes) {
		const g = m.geometry, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, bones = m.skeleton?.bones || [];
		const bad = new Set(bones.map((b, i) => (/whisker/i.test(b.name) ? i : -1)).filter((i) => i >= 0));
		const vBad = (v) => { if (!si) return false; let best = 0, bi = -1; for (let k = 0; k < 4; k++) { const w = sw.getComponent(v, k); if (w > best) { best = w; bi = si.getComponent(v, k); } } return bad.has(bi); };
		const idx = g.index, n = idx ? idx.count : g.attributes.position.count;
		for (let i = 0; i < n; i += 3) {
			const a = idx ? idx.getX(i) : i, b = idx ? idx.getX(i + 1) : i + 1, c = idx ? idx.getX(i + 2) : i + 2;
			if (vBad(a) || vBad(b) || vBad(c)) continue;
			keep.push(a + base, b + base, c + base);
		}
		base += g.attributes.position.count;
	}
	if (base !== baked.attributes.position.count) { const idx = baked.index; return idx ? idx.clone() : null; } // unexpected layout: keep all
	return new THREE.BufferAttribute(new Uint32Array(keep), 1);
}
// merged dressing / room meshes are not closed solids: "inside" can mean "inside the room box". Tag such
// pairs "verify" (look at the close-up) instead of "high" confidence.
const lowConf = (p) => p.kind === "kitchen" && !/counter|cabinets|room_8|room_9/.test(p.label) || /dressing_merged|glass_merged/.test(p.label);
const boneCache = {};
function nearestBone(ratId, p) {
	const L = boneCache[ratId] || (boneCache[ratId] = (() => { const out = []; D.ratObjects[ratId]?.traverse((o) => { if (o.isBone && !/^(root|ik_|prop|whisker|eye|brow|lid|ear_02|jaw|nose)/.test(o.name)) out.push(o); }); return out; })());
	let best = null, bd = Infinity;
	for (const b of L) { const d = b.getWorldPosition(_w).distanceToSquared(p); if (d < bd) { bd = d; best = b.name; } }
	return best;
}
// allowlist entry {a, b, kind, reason, within?}: `within` = a director object id; the entry only applies when the
// issue point lies inside that object's bounds (+2 cm), e.g. contents piled in one vessel
function allowed(a, b, kind, at, t, bone, meshes) {
	for (const r of O.allowRx) {
		if (r.mesh && !(meshes || []).some((m) => new RegExp(r.mesh).test(m || ""))) continue; // e.g. the kitchen's compost bin
		// `bones`: the contact must be at these rat bones (paws on handles), never body/head/tail/thigh
		if (r.bones && !(bone && bone.split("/").every((x) => new RegExp(r.bones).test(x || "")))) continue;
		// `withinOther`: the contact point must lie inside the bounds of the obj side matching `b` (tool tip in its vessel)
		if (r.withinOther) {
			const ob = [a, b].find((e) => /^obj:/.test(e) && r.B.test(e)); const o = ob && D?.objects?.[ob.slice(4)];
			if (!o || !at) continue;
			const bb = new THREE.Box3().setFromObject(o.holder).expandByScalar(0.01);
			if (!bb.containsPoint(new THREE.Vector3(...at))) continue;
		}
		if (!(r.K.test(kind) && ((r.A.test(a) && r.B.test(b)) || (r.A.test(b) && r.B.test(a))))) continue;
		if (r.t && (t == null || t < r.t[0] || t > r.t[1])) continue; // authored window in cycle time
		if (r.clips) { // authored station pose: some rat of the pair is in one of these clips (survives retimes)
			const rats = [a, b].filter((e) => /^rat:/.test(e)).map((e) => e.slice(4));
			if (!rats.some((id) => r.clips.includes(D?.stateOf?.(id, t)?.clip))) continue;
		}
		if (r.within) {
			const o = D?.objects?.[r.within]; if (!o || !at) continue;
			const bb = new THREE.Box3().setFromObject(o.holder).expandByScalar(0.02);
			if (!bb.containsPoint(new THREE.Vector3(...at))) continue;
		}
		return r;
	}
	return null;
}

// is world point `at` on screen (with a margin) and unoccluded for each viewer camera? Occluders: static meshes
// and resting objects, minus the meshes involved in the issue
const _frus = new THREE.Frustum(), _pm = new THREE.Matrix4();
let _vrc = null;
function visibility(at, skipMeshes, occluders) {
	const out = [];
	const P = new THREE.Vector3(...at);
	for (const { name, cam } of viewCams) {
		_v.copy(P).project(cam);
		if (_v.z > 1 || Math.abs(_v.x) > 0.95 || Math.abs(_v.y) > 0.95) continue;
		const dir = P.clone().sub(cam.position), dist = dir.length();
		_vrc ||= rcAll(); _vrc.set(cam.position, dir.normalize()); _vrc.far = dist - 0.012; _vrc.firstHitOnly = true;
		const hit = _vrc.intersectObjects(occluders.filter((m) => !skipMeshes.has(m.name)), false)[0];
		if (!hit) out.push(name);
	}
	return out;
}
// ---------------- one sample ----------------
export function sample(t, { geometry = true, focus = null, focusR = 0.35 } = {}) {
	// touchup_page: `focus` ("rat:id" | "obj:id") builds only entities near it and scores only pairs that include it
	let FP = null;
	if (focus) { const [fk, fid] = focus.split(":"); const fo = fk === "rat" ? D.ratObjects[fid] : D.objects[fid]?.holder; FP = fo ? fo.getWorldPosition(new THREE.Vector3()) : null; }
	const nearF = (p) => !FP || p.distanceTo(FP) < focusR;
	const issues = [], T = { start: performance.now() }, mark = (k) => (T[k] = Math.round(performance.now() - T.start));
	const push = (x) => { const al = allowed(x.a || "", x.b || "", x.kind, x.seam || x.at, x.t, x.bone, [x.aMesh, x.bMesh]); if (al) { x.allowed = al.reason || true; } issues.push(x); };
	if (!D) return { t, issues: [{ t, kind: "no_director" }] };
	E.scene.updateMatrixWorld(true);
	const rt = recipeT(t);
	const ids = D.rats || [];
	// ---- dynamic parts ----
	const dyn = [];
	const ratPos = {};
	for (const id of ids) {
		const root = D.ratObjects[id];
		const p = root.getWorldPosition(new THREE.Vector3());
		ratPos[id] = p;
		if (!isFinite(p.x + p.y + p.z)) { push({ t, kind: "nan_position", a: "rat:" + id }); continue; }
		if (!setBox.clone().expandByScalar(0.05).containsPoint(p)) push({ t, kind: "outside_set", a: "rat:" + id, at: arr(p) });
		if (!geometry || root.visible === false) continue;
		if (FP && ("rat:" + id) !== focus && !nearF(p)) continue;
		const meshes = []; root.traverse((o) => { if (o.isSkinnedMesh && eligible(o)) meshes.push(o); });
		if (!meshes.length) continue;
		let g = ratGen[id];
		if (!g) { g = ratGen[id] = { gen: new StaticGeometryGenerator(meshes), geom: new THREE.BufferGeometry() }; g.gen.attributes = ["position"]; g.gen.applyWorldTransforms = true; }
		g.gen.generate(g.geom);
		// skinning is only refreshed for rats the renderer drew: a culled rat bakes at a stale pose (metres off).
		// The driver keeps every rat on screen (overview camera); anything still off is reported, not tested.
		g.geom.computeBoundingBox();
		const off = g.geom.boundingBox.getCenter(new THREE.Vector3()).distanceTo(p);
		if (off > 0.2 || meshes.some((m) => !worldVisible(m))) { push({ t, kind: "audit_stale_skin", a: "rat:" + id, dist: r3(off) }); continue; }
		// whiskers are open strips: the inside test can't use them (and whisker touches are not clipping
		// anyone would see). Drop triangles skinned to whisker bones; the rest of the rat is closed.
		if (!g.index) g.index = solidIndex(meshes, g.geom);
		g.solid = g.solid || new THREE.BufferGeometry();
		g.solid.setAttribute("position", g.geom.attributes.position);
		g.solid.setIndex(g.index);
		g.solid.boundsTree = null;
		g.solid.computeBoundingBox();
		const bvh = new MeshBVH(g.solid, { maxLeafSize: 8 });
		const part = { geom: g.solid, bvh, mw: new THREE.Matrix4(), ent: "rat:" + id, kind: "rat", key: id, label: id };
		part.box = g.solid.boundingBox.clone();
		dyn.push(part);
	}
	const objVisible = {};
	for (const [oid, o] of Object.entries(D.objects || {})) {
		const meshes = [];
		o.holder.traverse((m) => { if (eligible(m) && worldVisible(m)) meshes.push(m); });
		objVisible[oid] = meshes.length > 0;
		if (!meshes.length) continue;
		const bb = new THREE.Box3(); for (const m of meshes) bb.expandByObject(m);
		const c = bb.getCenter(new THREE.Vector3());
		if (FP && ("obj:" + oid) !== focus && !nearF(c)) continue;
		if (!isFinite(c.x + c.y + c.z)) { push({ t, kind: "nan_position", a: "obj:" + oid }); continue; }
		if (!setBox.clone().expandByScalar(0.05).containsPoint(c)) push({ t, kind: "outside_set", a: "obj:" + oid, at: arr(c) });
		// teleport: moved between samples while no interval that moves it overlapped (prev.t, t]
		const pr = prev.obj[oid];
		if (pr && prev.t !== null && t > prev.t && t - prev.t <= 3) {
			const moved = (id, g = 0) => {
				const L = D.schedule?.objects?.[id] || [];
				if (L.some((iv) => (iv.mode !== "at" && iv.mode !== "in" && iv.t0 <= rt && (iv.t1 ?? Infinity) >= prev.rt) || (iv.t0 > prev.rt && iv.t0 <= rt))) return true;
				const iv = ivAt(id, rt);
				return g < 6 && iv?.mode === "in" && iv.in ? moved(iv.in, g + 1) : false;
			};
			if (rt >= prev.rt && !moved(oid) && pr.distanceTo(c) > 0.03) push({ t, kind: "teleport", a: "obj:" + oid, dist: r3(pr.distanceTo(c)), from: arr(pr), at: arr(c) });
		}
		objPos[oid] = c;
		if (!geometry) continue;
		for (const m of meshes) {
			const part = { mesh: m, geom: m.geometry, bvh: bvhOf(m.geometry), mw: m.matrixWorld, ent: "obj:" + oid, kind: "obj", key: oid, label: m.name || oid };
			part.box = worldBox(part);
			if (!part.box.isEmpty()) dyn.push(part);
		}
	}
	// rat teleport / long idle (§24b: no idle stretch over ~20 s)
	for (const id of ids) {
		const st = D.stateOf?.(id, t) || {};
		if (prev.rat[id] && prev.t !== null && t > prev.t && t - prev.t <= 3) {
			const dist = prev.rat[id].distanceTo(ratPos[id]);
			if (dist > 0.6 * (t - prev.t) + 0.05 && !st.airborne) push({ t, kind: "rat_jump", a: "rat:" + id, dist: r3(dist), at: arr(ratPos[id]) });
		}
		const idle = st.kind === "idle" && /idle/.test(st.clip || "idle");
		const run = idleRun[id] || (idleRun[id] = { start: null, clip: null });
		if (idle) { if (run.start === null) { run.start = t; run.clip = st.clip; } }
		else if (run.start !== null) { if (t - run.start > (O.idleMax ?? 20)) push({ t: run.start, kind: "long_idle", a: "rat:" + id, dur: +(t - run.start).toFixed(1), clip: run.clip }); run.start = null; }
	}
	prev = { t, rt, rat: Object.fromEntries(Object.entries(ratPos).map(([k, v]) => [k, v.clone()])), obj: { ...objPos } };
	for (const k of Object.keys(objPos)) delete objPos[k];

	mark("dyn");
	// ---- rats: support / stacked (check_scene logic) ----
	{
		const targets = staticParts.map((p) => p.mesh).concat(glassSupport);
		for (const p of dyn) if (p.kind === "obj" && ivAt(p.key, rt)?.mode === "at") targets.push(p.mesh); // a rat can stand on a resting object, not on one in a paw
		const rc = rcAll(); rc.firstHitOnly = false;
		for (const id of ids) {
			const p = ratPos[id];
			const st = D.stateOf?.(id, t) || {};
			rc.set(new THREE.Vector3(p.x, p.y + 0.06, p.z), new THREE.Vector3(0, -1, 0)); rc.far = 0.6;
			let hit = rc.intersectObjects(targets, false)[0];
			// grates and wire racks: the centre ray can fall between bars. For FLOAT use the highest of 5 rays across
			// the rat's footprint (r 15 mm); SUNK keeps the centre ray
			let gyMax = hit ? hit.point.y : -Infinity;
			for (const [dx, dz] of [[0.015, 0], [-0.015, 0], [0, 0.015], [0, -0.015]]) {
				rc.set(new THREE.Vector3(p.x + dx, p.y + 0.06, p.z + dz), new THREE.Vector3(0, -1, 0)); rc.far = 0.6;
				const h = rc.intersectObjects(targets, false)[0];
				if (h) { gyMax = Math.max(gyMax, h.point.y); if (!hit) hit = h; }
			}
			if (!hit) { push({ t, kind: "no_support", a: "rat:" + id, at: arr(p) }); continue; }
			let gy = hit.point.y;
			// open-top tins and slatted crates (stand_*): a down-ray falls inside the tin / between the slats. A rat
			// over a stand's footprint, within 2 cm of its top, stands on it (check_scene's rule, for every stand)
			for (const sb of standBoxes) if (p.x > sb.min.x - 0.005 && p.x < sb.max.x + 0.005 && p.z > sb.min.z - 0.005 && p.z < sb.max.z + 0.005 && Math.abs(p.y - sb.max.y) < 0.02) gy = Math.max(gy, sb.max.y);
			if (gy > p.y + O.sinkTol && !st.inside) push({ t, kind: "rat_sunk", a: "rat:" + id, b: entityOf(hit.object).id, bMesh: hit.object.name, depth: r3(gy - p.y), at: arr(p) });
			else if (Math.max(gy, Math.min(gyMax, p.y + 0.02)) < p.y - O.floatTol && !st.airborne) push({ t, kind: "rat_float", a: "rat:" + id, b: entityOf(hit.object).id, bMesh: hit.object.name, gap: r3(p.y - Math.max(gy, gyMax)), at: arr(p) });
		}
		for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
			if (D.stateOf?.(ids[i], t)?.airborne || D.stateOf?.(ids[j], t)?.airborne) continue;
			const A = ratPos[ids[i]], B = ratPos[ids[j]];
			const dxz = Math.hypot(A.x - B.x, A.z - B.z), dy = Math.abs(A.y - B.y);
			if (dxz < 2 * O.ratR * 0.75 && dy < 0.08) push({ t, kind: dy > 0.02 ? "rat_stacked" : "rat_overlap", a: "rat:" + ids[i], b: "rat:" + ids[j], dist: r3(dxz), dy: r3(dy), at: arr(A) });
		}
	}
	// ---- resting objects: float (sinking shows up as interpenetration) ----
	if (geometry) {
		const targets = staticParts.map((p) => p.mesh).concat(dyn.filter((p) => p.kind === "obj").map((p) => p.mesh));
		const rc = rcAll();
		for (const [oid, o] of Object.entries(D.objects || {})) {
			const iv = ivAt(oid, rt);
			if (!iv || iv.mode !== "at" || !objVisible[oid]) continue;
			const own = dyn.filter((p) => p.key === oid && p.kind === "obj");
			if (!own.length) continue;
			const bb = new THREE.Box3(); for (const p of own) bb.union(p.box);
			const sz = bb.getSize(new THREE.Vector3()), c = bb.getCenter(new THREE.Vector3());
			const ownSet = new Set(own.map((p) => p.mesh));
			const tg = targets.filter((m) => !ownSet.has(m));
			let best = -Infinity, hits = 0;
			for (const [fx, fz] of [[0, 0], [0.3, 0.3], [-0.3, 0.3], [0.3, -0.3], [-0.3, -0.3]]) {
				rc.set(new THREE.Vector3(c.x + fx * sz.x, Math.max(bb.min.y + 0.02, c.y), c.z + fz * sz.z), new THREE.Vector3(0, -1, 0)); rc.far = 0.5 + sz.y;
				const h = rc.intersectObjects(tg, false)[0];
				if (h) { hits++; best = Math.max(best, h.point.y); }
			}
			for (const sb of standBoxes) if (c.x > sb.min.x && c.x < sb.max.x && c.z > sb.min.z && c.z < sb.max.z && Math.abs(bb.min.y - sb.max.y) < 0.02) { hits++; best = Math.max(best, sb.max.y); } // on a stand (crate/tin top)
			if (!hits) push({ t, kind: "obj_no_support", a: "obj:" + oid, at: arr(c) });
			else if (bb.min.y - best > O.objFloatTol) push({ t, kind: "obj_float", a: "obj:" + oid, gap: r3(bb.min.y - best), at: arr(c) });
		}
	}
	mark("support");
	// ---- interpenetration: dyn vs static, dyn vs dyn ----
	if (geometry) {
		const pairs = [];
		for (let i = 0; i < dyn.length; i++) {
			const A = dyn[i];
			if (!focus || A.ent === focus) for (const S of staticParts) if (A.box.intersectsBox(S.box)) pairs.push([A, S]);
			for (let j = i + 1; j < dyn.length; j++) { const B = dyn[j]; if (focus && A.ent !== focus && B.ent !== focus) continue; if (B.ent !== A.ent && A.box.intersectsBox(B.box)) pairs.push([A, B]); }
		}
		const worst = new Map();
		for (const [A, B] of pairs) {
			// container rule: food in its bowl/wok, eggs in the carton -- skipped (documented allowance)
			if (A.kind === "obj" && B.kind === "obj" && (containerChain(A.key, rt).includes(B.key) || containerChain(B.key, rt).includes(A.key))) continue;
			// paw rule: a rat's paws may touch/close around an object; held by that rat -> paws exempt,
			// otherwise paw contacts get the looser pawTol
			let skip = null, tol = O.depthTol, mode = "";
			const rat = A.kind === "rat" ? A : B.kind === "rat" ? B : null, other = rat === A ? B : A;
			if (rat && other.kind !== "rat") {
				const paws = pawPoints(rat.key), r2 = O.pawR * O.pawR;
				const holders = other.kind === "obj" ? holdersOf(other.key, rt) : [];
				const inPaw = (p) => paws.some((q) => q.distanceToSquared(p) < r2);
				if (holders.includes(rat.key)) { skip = inPaw; mode = "held"; }
				else { skip = inPaw; tol = O.depthTol; mode = "paw"; }
			}
			const r = intersect(A, B, skip);
			if (!r) continue;
			if (mode === "paw" && r.skipped && r.depth <= tol) {
				// paws were exempted but this isn't a held object: re-measure without the exemption, looser tolerance
				const r2_ = intersect(A, B, null);
				if (r2_ && r2_.depth > O.pawTol) Object.assign(r, r2_, { pawContact: true });
			}
			if (r.depth <= tol && !r.pawContact) continue;
			const kind = A.kind === "rat" && B.kind === "rat" ? "rat_rat" : rat ? (other.kind === "obj" && holdersOf(other.key, rt).includes(rat.key) ? "held_vs_holder" : "rat_prop") : (A.kind === "obj" && holdersOf(A.key, rt).length) || (B.kind === "obj" && holdersOf(B.key, rt).length) ? "held_vs_surface" : "prop_prop";
			const [a, b] = A.ent < B.ent ? [A, B] : [B, A];
			const key = kind + "|" + a.ent + "|" + b.ent;
			const rec = { t, kind, a: a.ent, b: b.ent, aMesh: a.label, bMesh: b.label, depth: r3(r.depth), size: r3(r.size), tris: r.tris, at: arr(r.at), seam: arr(r.centre), mode: rat ? mode : undefined };
			if (rat) rec.bone = nearestBone(rat.key, r.at);
			rec.conf = lowConf(a) || lowConf(b) ? "verify" : "high";
			if (A.kind === "rat" && B.kind === "rat") {
				rec.bone = nearestBone(A.key, r.at) + "/" + nearestBone(B.key, r.at);
				// authored hand-ups / crew grips: paws meeting paws (or a paw on the partner's forearm)
				if (rec.bone.split("/").every((b) => /^(hand|finger)/.test(b || ""))) rec.allowed = "paw-to-paw contact (hand-up / crew grip)";
			}
			const w = worst.get(key);
			if (!w || w.depth < rec.depth) worst.set(key, rec);
		}
		for (const rec of worst.values()) push(rec);
	}
	mark("pen");
	if (geometry && viewCams.length && !focus) {
		const occ = staticParts.map((p) => p.mesh).concat(dyn.filter((p) => p.kind === "obj").map((p) => p.mesh));
		for (const x of issues) if (x.at && !x.allowed) x.vis = visibility(x.seam || x.at, new Set(), occ); // the seam (where the surfaces cross) lies on both surfaces: that is what a viewer would see
	}
	mark("vis");
	return { t, rt: +rt.toFixed(2), issues, ms: T };
}
const objPos = {};

// static prop<->prop / prop<->kitchen interpenetration + z-fighting hints (coplanar overlapping faces of
// different meshes with different materials). Run once: these parts never move.
export function staticCheck() {
	const issues = [], zf = new Map();
	const n = new THREE.Vector3(), n2 = new THREE.Vector3();
	for (let i = 0; i < staticParts.length; i++) for (let j = i + 1; j < staticParts.length; j++) {
		const A = staticParts[i], B = staticParts[j];
		if (!A.box.intersectsBox(B.box)) continue;
		const sameEnt = A.ent === B.ent;
		const mA = (Array.isArray(A.mesh.material) ? A.mesh.material[0] : A.mesh.material), mB = (Array.isArray(B.mesh.material) ? B.mesh.material[0] : B.mesh.material);
		const zfCheck = mA !== mB && !mA?.polygonOffset && !mB?.polygonOffset;
		_m.copy(A.mw).invert().multiply(B.mw);
		const cop = { n: 0, area: 0, at: null, seen: new Set() };
		A.bvh.bvhcast(B.bvh, _m, {
			intersectsTriangles(t1, t2, i1) {
				if (!zfCheck || cop.seen.has(i1)) return false;
				t1.getNormal(n); t2.getNormal(n2);
				if (n.dot(n2) < 0.9995) return false; // opposite-facing coplanar faces are a contact, not z-fighting
				const p = new THREE.Plane().setFromNormalAndCoplanarPoint(n, t1.a);
				if (Math.abs(p.distanceToPoint(t2.a)) > 0.0003 || Math.abs(p.distanceToPoint(t2.b)) > 0.0003 || Math.abs(p.distanceToPoint(t2.c)) > 0.0003) return false;
				const c2 = new THREE.Vector3().addVectors(t2.a, t2.b).add(t2.c).divideScalar(3), c1 = new THREE.Vector3().addVectors(t1.a, t1.b).add(t1.c).divideScalar(3);
				if (t1.containsPoint(c2) || t2.containsPoint(c1)) { cop.seen.add(i1); cop.n++; cop.area += Math.min(t1.getArea(), t2.getArea()); if (!cop.at) cop.at = c1.clone().applyMatrix4(A.mw); }
				return cop.n > 200;
			},
		});
		const sc = new THREE.Vector3().setFromMatrixScale(A.mw), s2 = Math.abs(sc.x * sc.z) || 1;
		if (cop.n && cop.area * s2 > 2e-5) {
			const k = A.label + "|" + B.label;
			zf.set(k, { kind: "zfight_hint", a: A.ent, b: B.ent, aMesh: A.label, bMesh: B.label, mats: [mA?.name, mB?.name], tris: cop.n, areaCm2: +(cop.area * s2 * 1e4).toFixed(2), at: arr(cop.at) });
		}
		if (sameEnt || (A.kind === "kitchen" && B.kind === "kitchen")) continue;
		const r = intersect(A, B, null);
		if (r && r.depth > O.depthTol) issues.push({ t: 0, kind: "static_prop_prop", a: A.ent, b: B.ent, aMesh: A.label, bMesh: B.label, depth: r3(r.depth), size: r3(r.size), tris: r.tris, at: arr(r.at) });
	}
	const out = issues.concat([...zf.values()], templates);
	for (const x of out) { const al = allowed(x.a || "", x.b || "", x.kind); if (al) x.allowed = al.reason || true; }
	return out;
}

// ---------------- render-side probes ----------------
// screen rect of the window glass for the current camera (CSS px), or null
export function windowRect() {
	let glass = null;
	E.scene.traverse((o) => { if (!glass && o.isMesh && /^kitchen_glass$/.test(o.name)) glass = o; });
	if (!glass) return null;
	const b = new THREE.Box3().setFromObject(glass), cam = E.camera, el = E.renderer.domElement;
	const W = el.clientWidth, H = el.clientHeight;
	let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
	for (let i = 0; i < 8; i++) {
		_v.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).project(cam);
		if (_v.z > 1) continue;
		x0 = Math.min(x0, (_v.x * 0.5 + 0.5) * W); x1 = Math.max(x1, (_v.x * 0.5 + 0.5) * W);
		y0 = Math.min(y0, (-_v.y * 0.5 + 0.5) * H); y1 = Math.max(y1, (-_v.y * 0.5 + 0.5) * H);
	}
	x0 = Math.max(0, x0); y0 = Math.max(0, y0); x1 = Math.min(W, x1); y1 = Math.min(H, y1);
	return x1 - x0 > 8 && y1 - y0 > 8 ? [Math.round(x0), Math.round(y0), Math.round(x1), Math.round(y1)] : null;
}
// close-up camera for an issue at `at`: try view directions (audience side first) and keep the first whose
// line of sight to the point is not blocked by anything but the entities involved
export function closeupPose(at, d, from, ents = [], meshNames = []) {
	const P = new THREE.Vector3(...at), dirs = [];
	if (from) dirs.push(new THREE.Vector3(from[0] - at[0], Math.max(0.15, from[1] - at[1]), from[2] - at[2]).normalize());
	for (const [x, y, z] of [[0, 0.6, 1], [0.7, 0.6, 0.7], [-0.7, 0.6, 0.7], [0, 1, 0.25], [1, 0.4, 0], [-1, 0.4, 0], [0, 0.3, 1]]) dirs.push(new THREE.Vector3(x, y, z).normalize());
	const skip = new Set(ents.filter((e) => /^(obj|rat|misc):/.test(e))), skipM = new Set(meshNames);
	const targets = [];
	E.scene.traverse((o) => { if (o.isMesh && eligible(o) && worldVisible(o) && !skip.has(entityOf(o).id) && !skipM.has(o.name) && !o.isSkinnedMesh) targets.push(o); });
	const rc = rcAll();
	for (const dir of dirs) {
		rc.set(P.clone().addScaledVector(dir, 0.01), dir); rc.far = d;
		if (!rc.intersectObjects(targets, false).length) { const p = P.clone().addScaledVector(dir, d); return { pos: p.toArray(), target: at, fov: 38, focus: d, dir: dir.toArray() }; }
	}
	const p = P.clone().addScaledVector(dirs[0], d); return { pos: p.toArray(), target: at, fov: 38, focus: d, occluded: true };
}
// dyn_* templates left visible (engine hideTemplates runs inside batchStatic, so only meaningful at ?batch=1)
export function templateCheck() {
	const out = [];
	for (const c of propRoot?.children || []) if (/^dyn_/.test(c.name) && worldVisible(c)) { let n = 0; c.traverse((o) => o.isMesh && o.visible && n++); if (n) out.push({ t: 0, kind: "visible_template", a: "prop:" + c.name, meshes: n, at: arr(c.getWorldPosition(new THREE.Vector3())) }); }
	return out;
}
// project a world point to CSS px
export function project(p) { _v.set(p[0], p[1], p[2]).project(E.camera); const el = E.renderer.domElement; return [(_v.x * 0.5 + 0.5) * el.clientWidth, (-_v.y * 0.5 + 0.5) * el.clientHeight, _v.z]; }

// per-frame pixel hook: after every post.render, read the drawing buffer (same task, so it's intact) and
// keep a coarse block grid of luminance + exact-black counts. frames[] is drained by the driver.
let hook = null;
export function installFrameHook({ block = 16 } = {}) {
	if (hook) return;
	const r = E.renderer, gl = r.getContext(), post = E.post;
	const orig = post.render.bind(post);
	hook = { frames: [], on: false, block, buf: null };
	post.render = (...args) => {
		const res = orig(...args);
		if (hook.on) {
			const W = gl.drawingBufferWidth, H = gl.drawingBufferHeight;
			if (!hook.buf || hook.buf.length !== W * H * 4) hook.buf = new Uint8Array(W * H * 4);
			r.setRenderTarget(null);
			gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, hook.buf);
			const B = hook.block, bw = Math.ceil(W / B), bh = Math.ceil(H / B), lum = new Float32Array(bw * bh), blk = new Uint16Array(bw * bh), cnt = new Uint16Array(bw * bh);
			const px = hook.buf;
			for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) {
				const i = (y * W + x) * 4, k = Math.floor((H - 1 - y) / B) * bw + Math.floor(x / B);
				const l = 0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2];
				lum[k] += l; cnt[k]++; if (px[i] === 0 && px[i + 1] === 0 && px[i + 2] === 0) blk[k]++;
			}
			for (let k = 0; k < lum.length; k++) lum[k] /= Math.max(1, cnt[k]);
			hook.frames.push({ f: window.__frames, t: E.time?.t, W, H, bw, bh, lum: Array.from(lum, (x) => Math.round(x * 10) / 10), black: Array.from(blk, (b, k) => +(b / Math.max(1, cnt[k])).toFixed(2)) });
		}
		return res;
	};
}
export function hookOn(v) { if (hook) { hook.on = v; if (!v) { const f = hook.frames; hook.frames = []; return f; } } return []; }
export function drainFrames() { if (!hook) return []; const f = hook.frames; hook.frames = []; return f; }
