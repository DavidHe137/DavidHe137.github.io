// Runtime collision response (game-style), applied every frame on top of the baked cycle (§24c).
//
// The director poses every rat (schedule + bake + touch-ups), evaluates the clip pose, then calls
// collide.rats(t, dt). Each rat is a set of spheres on its bones (head, neck, chest, spine, hips, thighs,
// shins, arms, ears, tail base). Overlaps are resolved by moving the ROOT only (paws on a held prop
// move with it; crew paws are IK'd afterwards), a few Jacobi iterations per frame:
//   rat x static / resting object   spheres vs the BVH of every solid mesh near the rat, pushed out
//                                   horizontally (the support under the feet is not a wall)
//   rat x rat                       sphere pairs, the push split by mobility (walkers yield most,
//                                   pinned rats never move)
//   support                         a ray down at the root: the root stands ON what is under it (a
//                                   float is lowered, a sunk root on a ledge steps up; a root inside a
//                                   small resting object steps out of its footprint)
// The solved offset is a pure function of the pose at t; the applied offset follows it at a bounded
// speed (no pops), so a seek (director.setTime warms 2.5 s) lands on what live play shows: the
// follower meets its target well inside the warm-up.
//
// collide.objects(t) settles resting objects: an object at rest sits on the surface below it (never
// floats, never sinks into the counter or a bowl). Cached per resting interval: zero cost while nothing moves.
import * as THREE from "three";

const FX_RE = /^(fx_|col_)|steam|haze|smoke|shadow|decal|droplet|puddle|helper|bubbles|flame|reflection|^GLASS/i;
const MAT_SKIP = /^(GLASS|LIQUID|FX_|SHADOW)|shadow|decal|reflection/i;
// [bone | [boneA, boneB] midpoint, radius]
const SPHERES = [["head", 0.019], ["nose", 0.012], ["neck", 0.018], ["chest", 0.023], ["spine_02", 0.023], ["spine_01", 0.024], ["hips", 0.023], ["thighL", 0.018], ["thighR", 0.018], [["thighL", "shinL"], 0.016], [["thighR", "shinR"], 0.016], ["shinL", 0.012], ["shinR", 0.012], ["upper_armL", 0.012], ["upper_armR", 0.012], ["forearmL", 0.01], ["forearmR", 0.01], ["ear_01L", 0.011], ["ear_01R", 0.011], ["tail_01", 0.011], ["tail_02", 0.01], [["spine_01", "hips"], 0.024], [["neck", "head"], 0.018], [["chest", "neck"], 0.021]];
const RR_MARGIN = 0.003; // rat x rat: spheres keep this much air between them
const ST_MARGIN = 0.002;

export async function createCollide(ctx) {
	let BVHLIB = null;
	try { BVHLIB = await import("three-mesh-bvh"); } catch {}
	const { scene, ids, ratObjects, rigs, objects, ivAt, segOf, mobility, pinned, tucked, onLevel, cfg = {} } = ctx;
	const DB = (ctx.db != null && ctx.db !== "" ? Number(ctx.db) : 8) / 1000; // dead band: the fitted spheres may sit this much inside a contact before it pushes (they are only an estimate of the skin)
	const RRM = (ctx.rrm != null && ctx.rrm !== "" ? Number(ctx.rrm) : 2) / 1000;
	const MODE = new Set(String(ctx.mode || "support").split(",")); // "rats": rat x rat separation (sphere pairs + a do-no-harm barrier); "static": pushes out of props. Both measured worse on QA's camera-visible count than support alone, so off by default
	const ratSet = new Set(Object.values(ratObjects));
	const holderOf = new Map();
	for (const k in objects) if (objects[k].holder) holderOf.set(objects[k].holder, k);
	const V = () => new THREE.Vector3();
	const _v = V(), _w = V(), _lc = V(), _n = V(), _im = new THREE.Matrix4(), _tri = new THREE.Triangle(), _a = V(), _b = V(), _c = V();
	const _cp = { point: V(), distance: 0, faceIndex: 0 };
	const rc = new THREE.Raycaster(); rc.layers.enableAll(); rc.firstHitOnly = true;
	const DOWN = new THREE.Vector3(0, -1, 0);
	const stats = { ms: 0, n: 0, avg: 0, max: 0 };

	// ---------- colliders ----------
	const solidMat = (m) => { m = Array.isArray(m) ? m[0] : m; return !(m && ((m.transparent && m.depthWrite === false) || m.colorWrite === false || MAT_SKIP.test(m.name || ""))); };
	const worldVisible = (o) => { for (let n = o; n; n = n.parent) if (!n.visible) return false; return true; };
	const bvhOk = (g) => { if (!g?.attributes?.position) return false; if (!g.boundsTree && g.computeBoundsTree) try { g.computeBoundsTree(); } catch { return false; } return !!g.boundsTree; };
	let statics = null, glass = [], stands = []; // [{n, b: Box3, s, k: null}]
	const objMeshes = {}; // id -> [mesh]
	let builtN = -1;
	function build() {
		builtN = scene.children.length;
		for (const k in objMeshes) delete objMeshes[k];
		statics = [];
		scene.updateMatrixWorld(true);
		const walk = (n, k) => {
			if (ratSet.has(n) || FX_RE.test(n.name || "")) return;
			if (holderOf.has(n)) k = holderOf.get(n);
			if (n.isMesh && !n.isSkinnedMesh && !n.isInstancedMesh && !n.isBatchedMesh && !n.morphTargetInfluences && solidMat(n.material) && bvhOk(n.geometry)) {
				if (k) (objMeshes[k] ||= []).push(n);
				else if (worldVisible(n)) { if (!n.geometry.boundingBox) n.geometry.computeBoundingBox(); statics.push({ n, b: n.geometry.boundingBox.clone().applyMatrix4(n.matrixWorld), s: n.matrixWorld.getMaxScaleOnAxis(), k: null }); }
			}
			for (const c of n.children) walk(c, k);
		};
		walk(scene, null);
		// stand tops (crates, tins): their whole bounds, as QA reads them (a ray falls between slats / into an open tin)
		stands = [];
		{ const seen = new Set(); const add = (n) => { if (!n || seen.has(n)) return; seen.add(n); n.updateWorldMatrix(true, true); const b = new THREE.Box3().setFromObject(n); if (!b.isEmpty()) stands.push({ x: [b.min.x, b.max.x], z: [b.min.z, b.max.z], top: b.max.y }); };
			for (const n of Object.values(ctx.stands || {})) add(n);
			scene.traverse((o) => { if (/^stand_/.test(o.name || "") && !/^stand_.*_\d+$/.test(o.name)) add(o); }); }
		// glass shelves (fridge) hold things up even though they are not walls (QA reads them as support)
		glass = [];
		scene.traverse((o) => { const m = Array.isArray(o.material) ? o.material[0] : o.material; if (o.isMesh && worldVisible(o) && /glass|frost/i.test((m?.name || "") + o.name) && !/window|kitchen_glass|poster|jar|bottle|votive|wine|oven/i.test((m?.name || "") + o.name) && bvhOk(o.geometry)) { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); glass.push({ n: o, b: o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld), s: 1, k: null, glass: true }); } });
		// adopted objects (a prop node the director moves) also hang outside holders: re-home their meshes
		for (const k in objects) { const ad = objects[k].adopted; if (ad && !holderOf.has(ad)) ad.traverse((m) => { const i = statics.findIndex((e) => e.n === m); if (i >= 0) { statics.splice(i, 1); (objMeshes[k] ||= []).push(m); } }); }
	}
	// an object's solid meshes, re-read from its holder (state meshes are created lazily: the quartered tomato)
	const _om = [];
	function meshesOf(k) {
		_om.length = 0;
		const h = objects[k].holder;
		if (h) h.traverse((n) => { if (n.isMesh && n.visible && solidOk(n)) _om.push(n); });
		for (const m of objMeshes[k] || []) if (!h || !_om.includes(m)) { let under = false; for (let p = m; p; p = p.parent) if (p === h) { under = true; break; } if (!under) _om.push(m); }
		return _om;
	}
	const SOLID = new WeakMap(); // mesh -> eligible as a collider (checked once)
	const solidOk = (n) => { let v = SOLID.get(n); if (v === undefined) SOLID.set(n, (v = !n.isSkinnedMesh && !n.isInstancedMesh && !n.morphTargetInfluences && !FX_RE.test(n.name || "") && solidMat(n.material) && bvhOk(n.geometry))); return v; };
	const BOXES = new WeakMap(); // mesh -> {e: matrix key, b: world box}: recomputed only when the mesh moved
	// resting objects (mode at / in) this frame: their meshes with fresh world boxes
	let dyn = [];
	function gatherObjects(t) {
		dyn = [];
		let h = 0;
		for (const k in objects) {
			const iv = ivAt(k, t);
			if (!iv || (iv.mode !== "at" && iv.mode !== "in")) continue;
			for (const m of meshesOf(k)) {
				if (!worldVisible(m)) continue; // world matrices: placed last frame (resting things do not move)
				if (!m.geometry.boundingBox) m.geometry.computeBoundingBox();
				const e = m.matrixWorld.elements;
				const mk = (Math.round(e[12] * 2000) * 7 + Math.round(e[13] * 2000) * 13 + Math.round(e[14] * 2000) * 17 + Math.round(e[0] * 1000) * 3 + Math.round(e[2] * 1000)) | 0;
				h = (h * 31 + mk) | 0;
				let c = BOXES.get(m);
				if (!c || c.e !== mk || c.g !== m.geometry) BOXES.set(m, (c = { e: mk, g: m.geometry, b: m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld), s: m.matrixWorld.getMaxScaleOnAxis() }));
				dyn.push({ n: m, b: c.b, s: c.s, k });
			}
		}
		dynVer = h;
	}
	const near = (box, skipK) => { const out = []; for (const e of statics) if (e.b.intersectsBox(box)) out.push(e); for (const e of dyn) if (e.k !== skipK && e.b.intersectsBox(box)) out.push(e); return out; };

	// ---------- rat bodies ----------
	// spheres fitted to the real skinned mesh once (the current pose): per bone, the centroid of the vertices it
	// mostly drives, with the radius that stays inside the body there (QA tests the mesh, not the joints: a
	// joint sits near the skin, a sphere on it pokes 1 cm out of the nose and the ears); plus midpoints between
	// a bone and its parent. Stored in bone space, so they ride the animation. Fallback: SPHERES on the joints.
	const BODY = {};
	const SKIP_BONE = /whisker|eye|lid|brow|tongue|teeth|finger|toe|ik_|^prop|root|ear_02|nose/i;
	function fitBody(id) {
		const root = ratObjects[id];
		root.updateMatrixWorld(true);
		const meshes = [];
		root.traverse((o) => { if (o.isSkinnedMesh && o.geometry?.attributes?.skinIndex && solidMat(o.material)) meshes.push(o); });
		meshes.sort((a, b) => b.geometry.attributes.position.count - a.geometry.attributes.position.count).length = Math.min(1, meshes.length); // the body (eyes / mouth inside it would break the inside test)
		if (!BVHLIB || !meshes.length) return null;
		const { StaticGeometryGenerator, MeshBVH } = BVHLIB;
		let geom;
		for (const m of meshes) m.skeleton?.update();
		try { const g = new StaticGeometryGenerator(meshes); g.attributes = ["position"]; g.applyWorldTransforms = true; geom = g.generate(); } catch { return null; }
		// solid body only: drop triangles on eye / whisker bones (shells inside the head break the inside test)
		{
			const m = meshes[0], si = m.geometry.attributes.skinIndex, sw = m.geometry.attributes.skinWeight, bones = m.skeleton.bones;
			const bad = new Uint8Array(si.count);
			for (let i = 0; i < si.count; i++) { let best = 0, bi = -1; for (let c = 0; c < 4; c++) { const wt = sw.getComponent(i, c); if (wt > best) { best = wt; bi = si.getComponent(i, c); } } if (/whisker|eye|lid/i.test(bones[bi]?.name || "")) bad[i] = 1; }
			const ix = geom.index, n = ix ? ix.count : geom.attributes.position.count, keep = [];
			for (let i = 0; i < n; i += 3) { const a = ix ? ix.getX(i) : i, b = ix ? ix.getX(i + 1) : i + 1, c = ix ? ix.getX(i + 2) : i + 2; if (!bad[a] && !bad[b] && !bad[c]) keep.push(a, b, c); }
			geom.setIndex(keep);
		}
		const bvh = new MeshBVH(geom);
		const P = geom.attributes.position, w = V();
		// medial spheres: from each skin vertex, a ray inward to the far side of the body; the midpoint, with the
		// radius that stays inside, is a candidate. Greedy cover: the fewest candidates whose surface lies within
		// TOL of every skin vertex (tail beyond tail_04 and whiskers are left to the rig)
		geom.computeVertexNormals();
		const N = geom.attributes.normal, cp = { point: V(), distance: 0, faceIndex: 0 }, ray = new THREE.Ray();
		const m0 = meshes[0], si = m0.geometry.attributes.skinIndex, sw = m0.geometry.attributes.skinWeight, bones = m0.skeleton.bones;
		const domBone = (i) => { let best = 0, bi = -1; for (let c = 0; c < 4; c++) { const wt = sw.getComponent(i, c); if (wt > best) { best = wt; bi = si.getComponent(i, c); } } return bones[bi]; };
		const used = new Uint8Array(P.count); { const ix = geom.index; for (let i = 0; i < ix.count; i++) used[ix.getX(i)] = 1; }
		const okBone = (b) => b && !/whisker|eye|lid|ik_|^prop|root/i.test(b.name) && !/tail_(0[5-9]|1\d|2\d)/.test(b.name);
		const verts = [], cands = [], q = V(), nn = V();
		for (let i = 0; i < P.count; i++) {
			if (!used[i]) continue;
			const b = domBone(i);
			if (!okBone(b)) continue;
			w.fromBufferAttribute(P, i);
			if (i % 3 === 0) verts.push(w.clone());
			if (i % 5) continue;
			nn.fromBufferAttribute(N, i).normalize().negate();
			ray.set(q.copy(w).addScaledVector(nn, 0.0005), nn);
			const h = bvh.raycastFirst(ray, THREE.DoubleSide);
			if (!h || h.distance > 0.09 || h.distance < 0.005) continue;
			const c = w.clone().addScaledVector(nn, h.distance / 2);
			const hit = bvh.closestPointToPoint(c, cp, 0, 0.1);
			const r = hit ? hit.distance : 0;
			if (r < 0.0025) continue;
			cands.push({ c, r, b });
		}
		const TOL = 0.004, cover = new Uint8Array(verts.length), picked = [];
		let left = verts.length;
		const covers = cands.map((cd) => { const out = []; const R = (cd.r + TOL) ** 2; for (let j = 0; j < verts.length; j++) if (verts[j].distanceToSquared(cd.c) <= R) out.push(j); return out; });
		while (left > verts.length * 0.03 && picked.length < 64) {
			let bi = -1, bn = 0;
			for (let k = 0; k < cands.length; k++) { let n = 0; for (const j of covers[k]) if (!cover[j]) n++; if (n > bn) { bn = n; bi = k; } }
			if (bi < 0 || bn < 3) break;
			for (const j of covers[bi]) if (!cover[j]) { cover[j] = 1; left--; }
			picked.push(cands[bi]);
		}
		const list = [], inv = new THREE.Matrix4(), sc = root.scale.y || 1;
		for (const cd of picked) { cd.b.updateWorldMatrix(true, false); inv.copy(cd.b.matrixWorld).invert(); list.push({ a: cd.b, name: cd.b.name, local: cd.c.clone().applyMatrix4(inv), r: cd.r / sc }); }
		geom.dispose();
		return list.length >= 8 ? list : null;
	}
	const FIT = {}; // body geometry uuid -> fitted spheres (bone names, bone-space centres), shared by every rat on that mesh
	const bodyKey = (id) => { let best = null; ratObjects[id].traverse((o) => { if (o.isSkinnedMesh && (!best || o.geometry.attributes.position.count > best.geometry.attributes.position.count)) best = o; }); return best; };
	const tf0 = performance.now();
	for (const id of ids) {
		const bm = bodyKey(id);
		let fit = null;
		const fk = bm ? bm.name + "|" + bm.geometry.attributes.position.count : null;
		if (fk && FIT[fk]) {
			const bonesByName = {}; for (const b of bm.skeleton.bones) bonesByName[b.name] = b;
			fit = FIT[fk].map((e) => ({ a: bonesByName[e.name], name: e.name, local: e.local, r: e.r })).filter((e) => e.a);
		} else if (MODE.has("rats") || MODE.has("static")) { fit = fitBody(id); if (fit && fk) FIT[fk] = fit; } // the fitted body only matters to the push modes (load time)
		if (fit) { BODY[id] = fit; continue; }
		const list = [];
		for (const [bn, r] of SPHERES) {
			if (Array.isArray(bn)) { const a = rigs[id].bone(bn[0]), b = rigs[id].bone(bn[1]); if (a && b) list.push({ a, b, r }); }
			else { const a = rigs[id].bone(bn); if (a) list.push({ a, b: null, r }); }
		}
		BODY[id] = list;
	}
	stats.fitMs = Math.round(performance.now() - tf0);
	function spheresOf(id, out) { // world centres + radii (scaled) at the current clip pose
		const o = ratObjects[id], sc = o.scale.y || 1, L = BODY[id];
		out.length = L.length;
		for (let i = 0; i < L.length; i++) {
			const s = (out[i] ||= { c: V(), r: 0 }), e = L[i];
			if (e.local) s.c.copy(e.local).applyMatrix4(e.a.matrixWorld);
			else { s.c.setFromMatrixPosition(e.a.matrixWorld); if (e.b) s.c.lerp(_w.setFromMatrixPosition(e.b.matrixWorld), 0.5); } // (matrices are fresh: the rats were just posed)
			s.r = e.r * sc;
		}
		return out;
	}
	const triNormal = (g, fi, out) => {
		const ix = g.index, P = g.attributes.position;
		const i0 = ix ? ix.getX(fi * 3) : fi * 3, i1 = ix ? ix.getX(fi * 3 + 1) : fi * 3 + 1, i2 = ix ? ix.getX(fi * 3 + 2) : fi * 3 + 2;
		_tri.set(_a.fromBufferAttribute(P, i0), _b.fromBufferAttribute(P, i1), _c.fromBufferAttribute(P, i2));
		return _tri.getNormal(out);
	};

	// ---------- per-rat state ----------
	const S = {};
	for (const id of ids) S[id] = { off: V(), want: V(), sph: [], cand: [], contacts: [], P0: V(), Q: V(), mob: 1, skip: false, small: null };
	const _box = new THREE.Box3();
	// contacts of rat `id` (spheres at offset d0 from the posed root) with the colliders near it: one BVH query per
	// sphere and mesh per frame; the iterations then push against these cached contact planes
	const CQ = 0.012; // contacts within this much air are kept (the push can bring them closer within the frame)
	function gatherContacts(id, d0, rMin = 0) {
		const st = S[id], baseY = st.yb ?? st.P0.y, C = st.contacts;
		C.length = 0;
		for (let si = 0; si < st.sph.length; si++) {
			const s = st.sph[si], r = s.r + ST_MARGIN, q = r + CQ;
			if (s.r < rMin) continue;
			_v.copy(s.c).add(d0);
			for (const e of st.cand) {
				if (_v.x < e.b.min.x - q || _v.x > e.b.max.x + q || _v.y < e.b.min.y - q || _v.y > e.b.max.y + q || _v.z < e.b.min.z - q || _v.z > e.b.max.z + q) continue;
				if (e.k && st.small && st.small.has(e.k)) continue;
				_im.copy(e.n.matrixWorld).invert();
				_lc.copy(_v).applyMatrix4(_im);
				const hit = e.n.geometry.boundsTree.closestPointToPoint(_lc, _cp, 0, (q + 0.02) / e.s);
				if (!hit) continue;
				triNormal(e.n.geometry, hit.faceIndex, _n);
				const dx = _lc.x - hit.point.x, dy = _lc.y - hit.point.y, dz = _lc.z - hit.point.z;
				const dist = hit.distance * e.s;
				let inside = dx * _n.x + dy * _n.y + dz * _n.z < 0;
				if (inside && dist > 0.02) continue; // deep "inside" a merged/open shell: not a contact we can trust
				if (inside && dist > 0.001 && !parity(e.n.geometry.boundsTree, _lc)) inside = false; // open shells / flipped faces: the face normal alone lies
				if (!inside && dist > q) continue;
				_w.copy(_n).transformDirection(e.n.matrixWorld);
				_a.copy(hit.point).applyMatrix4(e.n.matrixWorld);
				if (_w.y > 0.7 && _a.y < baseY + 0.015) continue; // the support under it: the support pass's job
				// outward normal (world): from the closest point to the centre, or the face normal when inside / touching
				if (!inside && dist > 1e-4) _b.copy(_v).sub(_a).normalize(); else _b.copy(_w);
				let hx = _b.x, hz = _b.z, hl = Math.hypot(hx, hz);
				let lid = false;
				if (hl < 0.25) { hx = _v.x - (e.b.min.x + e.b.max.x) / 2; hz = _v.z - (e.b.min.z + e.b.max.z) / 2; hl = Math.hypot(hx, hz); if (hl < 1e-6) continue; lid = true; } // a lid / rim over the sphere: out the short way
				// signed gap now (along the normal), and how fast a horizontal move along (hx, hz) opens it
				const gap0 = inside ? -dist : dist;
				C.push({ si, name: e.n.name + (e.k ? "@" + e.k : ""), r, gap0, nx: _b.x, ny: _b.y, nz: _b.z, hx: hx / hl, hz: hz / hl, lid, d0x: d0.x, d0z: d0.z });
			}
		}
	}
	// ray-parity inside test in the mesh's local space (odd crossings on 2 of 3 skewed axis rays, as QA tests)
	const _pr = new THREE.Ray(), PDIRS = [new THREE.Vector3(1, 0.013, 0.007).normalize(), new THREE.Vector3(0.011, 1, 0.009).normalize(), new THREE.Vector3(0.006, 0.017, -1).normalize()];
	function parity(bvh, q) {
		let odd = 0;
		for (let i = 0; i < 3; i++) { _pr.set(q, PDIRS[i]); if (bvh.raycast(_pr, THREE.DoubleSide).length % 2 === 1 && ++odd >= 2) return true; if (i === 1 && odd === 0) return false; }
		return odd >= 2;
	}
	// summed penetration of rat `id`'s spheres at offset d (fresh contacts there; the deepest few count)
	const _pd = V(), _dc = V(), _F = V(), _S = V();
	function penetration(id, d) {
		_pd.copy(d);
		gatherContacts(id, _pd, 0.006);
		let sum = 0;
		for (const c of S[id].contacts) { const dep = c.r - c.gap0; if (dep > 0) sum += dep; }
		return sum;
	}
	// push of rat `id` at offset d against its cached contacts; returns [px, pz]
	function staticPush(id, d, out) {
		const C = S[id].contacts;
		let px = 0, pz = 0;
		for (const c of C) {
			const mx = d.x - c.d0x, mz = d.z - c.d0z;
			const gap = c.lid ? c.gap0 + (mx * c.hx + mz * c.hz) : c.gap0 + mx * c.nx + mz * c.nz;
			const depth = c.r - DB - gap;
			if (depth <= 0) continue;
			const rate = c.lid ? 1 : Math.max(0.25, c.hx * c.nx + c.hz * c.nz);
			const k = Math.min(depth / rate, 0.03);
			px += c.hx * k; pz += c.hz * k;
		}
		out[0] = px; out[1] = pz;
		return out;
	}
	// footprint support (QA's float rule reads the highest of a centre ray and 4 rays 1.5 cm around it, from 6 cm
	// above the root; its sunk rule reads the centre ray). Supports: static geometry, glass shelves, stand tops and
	// broad flat resting things (board, towel). A small resting thing (tomato, jar, spoon) is never stood on.
	const FOOT_R = 0.015, RAYS = [[0, 0], [FOOT_R, 0], [-FOOT_R, 0], [0, FOOT_R], [0, -FOOT_R]];
	const _pr0 = { top: null, centre: null, k: null };
	// probe results are cached per rat while nothing near it moves (rats that idle or work in place cost no rays)
	let dynVer = 0;
	function probe(id, x, z) {
		const st = S[id], key = Math.round(x * 1000) * 73856093 ^ Math.round(z * 1000) * 19349663 ^ Math.round(st.P0.y * 1000) * 83492791 ^ dynVer;
		const C = (st.pc ||= []);
		for (const e of C) if (e.key === key) { Object.assign(_pr0, e.v); return _pr0; }
		const v = probe_(id, x, z);
		C.unshift({ key, v: { top: v.top, centre: v.centre, k: v.k, stand: v.stand } }); if (C.length > 6) C.length = 6;
		return v;
	}
	function probe_(id, x, z) {
		const st = S[id], y = st.P0.y, out = _pr0;
		out.top = null; out.centre = null; out.k = null;
		for (const sb of stands) if (x > sb.x[0] - 0.005 && x < sb.x[1] + 0.005 && z > sb.z[0] - 0.005 && z < sb.z[1] + 0.005 && Math.abs(y - sb.top) < 0.02) { out.top = out.centre = sb.top; out.stand = true; return out; }
		out.stand = false;
		const ms = [];
		const x0 = x - FOOT_R - 1e-4, x1 = x + FOOT_R + 1e-4, z0 = z - FOOT_R - 1e-4, z1 = z + FOOT_R + 1e-4;
		for (const e of glass) if (e.b.max.x >= x0 && e.b.min.x <= x1 && e.b.max.z >= z0 && e.b.min.z <= z1 && e.b.min.y < y + 0.06 && e.b.max.y > y - 0.3) ms.push(e.n);
		for (const e of st.cand) if (e.b.max.x >= x0 && e.b.min.x <= x1 && e.b.max.z >= z0 && e.b.min.z <= z1 && e.b.min.y < y + 0.06) ms.push(e.n);
		if (!ms.length) return out;
		for (let i = 0; i < RAYS.length; i++) {
			rc.set(_v.set(x + RAYS[i][0], y + 0.06, z + RAYS[i][1]), DOWN); rc.far = 0.3;
			const h = rc.intersectObjects(ms, false)[0];
			if (!h) continue;
			if (i === 0) { out.centre = h.point.y; out.k = ownerOf(h.object, id); }
			if (out.top === null || h.point.y > out.top) out.top = h.point.y;
		}
		return out;
	}
	const ownerOf = (mesh, id) => { const e = S[id].cand.find((c) => c.n === mesh); return e ? e.k : null; };
	// may the root stand at (x, z) on level yb? (not over an edge / a hole, not in or on something small)
	function sameLevel(id, x, z) {
		const p = probe(id, x, z), yb = S[id].yb;
		if (z > -0.035 && z > S[id].P0.z + 1e-4 && x > -2.04 && x < 1.05 && Math.abs(yb - 0.92) < 0.015) return false; // never pushed on toward the worktop's front edge
		if (z > -0.008 && z > S[id].P0.z + 1e-4 && x >= 1.05 && x < 2.04 && yb > 0.9 && yb < 1.03) return false; // ...nor off the front of the range (the grates end at z 0; the plater hung over the oven towel)
		if (p.stand) return Math.abs(p.top - yb) < 0.008;
		if (p.centre === null || p.centre > yb + 0.008) return false;
		return p.top >= yb - 0.006;
	}
	// the level a rat stands on at its posed root
	function baseLevel(id) {
		const st = S[id], P = st.P0, p = probe(id, P.x, P.z);
		st.block = null;
		if (p.stand) return p.top;
		if (p.centre === null) return null;
		const up = p.centre - P.y;
		if (up > 0.008) {
			if (!p.k && up < 0.045) return p.centre; // a static ledge under the root (board lip, deck): step on
			if (p.k && ctx.flatBroad(p.k) && up < 0.05) return p.centre; // board, towel: stand on it
			st.block = { k: p.k }; // in / under something small: step out of it (the warm start)
			return P.y;
		}
		if (p.top < P.y - 0.006 && p.top > P.y - 0.09) return p.top; // nothing under the footprint: down onto the highest thing there
		return P.y;
	}
	let lastT = null;
	function reset() { for (const id of ids) { S[id].off.set(0, 0, 0); S[id].prevF = null; } lastT = null; }
	const PUSH_MAX = cfg.collideMax ?? (Number(ctx.pmax) || 0.035); // m, total solved offset per rat
	const MAXV = cfg.collideSpeed ?? (Number(ctx.maxv) || 0.15); // m/s: the fastest a correction moves a root
	const RETURN = cfg.collideReturn ?? (Number(ctx.ret) || 0.12); // m/s a pushed rat eases back onto its animated path
	const ITER = cfg.collideIter ?? 8;
	const _pp = [0, 0];
	const HELD_MODES = new Set(["held", "carried", "carried2", "front", "frames"]);

	// stands: open-top tins and slatted crates let a ray through; a root over a stand's footprint near its top stands on it
	function rats(t, dt) {
		const t0 = performance.now();
		if (!statics || scene.children.length !== builtN) build();
		const _p0 = performance.now();
		gatherObjects(t);
		const _p1 = performance.now();
		// setup
		const held = {}, small = new Set();
		for (const k in objects) {
			if (ctx.smallObj(k)) small.add(k);
			const iv = ivAt(k, t);
			if (!iv || !HELD_MODES.has(iv.mode)) continue; // in paws now (an object a rat put down keeps its iv.rat)
			if (iv.rat) (held[iv.rat] ||= new Set()).add(k);
			if (iv.rats) for (const r of iv.rats) (held[r] ||= new Set()).add(k);
		}
		for (const id of ids) {
			const st = S[id], o = ratObjects[id], s = segOf(id, t);
			st.P0.copy(o.position); st.Q.copy(o.position);
			st.skip = !s || s.kind === "hop" || tucked(id, t);
			st.pinned = pinned(id); // never moved sideways (the chef on its crate); still stands on what is under it
			st.mob = pinned(id) ? 0 : mobility(id, t);
			// what it holds is never a wall for it
			st.small = held[id] || null;
			spheresOf(id, st.sph);
			_box.makeEmpty();
			for (const q of st.sph) { _box.expandByPoint(_v.copy(q.c).addScalar(q.r)); _box.expandByPoint(_v.copy(q.c).addScalar(-q.r)); }
			_box.expandByPoint(_v.copy(o.position).setY(o.position.y - 0.25));
			_box.expandByScalar(PUSH_MAX + 0.01);
			st.cand = near(_box, null);
			st.box = _box.clone();
			st.yb = st.skip ? null : baseLevel(id);
			st.hopUp = 0;
			if (s && s.kind === "hop") { const p = probe(id, o.position.x, o.position.z); if (p.centre !== null && !p.k && !p.stand && p.centre > o.position.y && p.centre - o.position.y < 0.045) st.hopUp = p.centre - o.position.y; } // mid-hop below a static ledge edge: over it, never through
		}
		const _p2 = performance.now();
		// warm start: last frame's offset, eased back toward the animation (free rats return to their path)
		const D = {}, back = RETURN * Math.max(dt, 0);
		for (const id of ids) {
			const st = S[id], d = (D[id] = V());
			if (st.skip || st.yb === null) continue;
			if (st.pinned) { st.d0 = d.clone(); continue; }
			d.copy(st.off); d.y = 0;
			const L = Math.hypot(d.x, d.z);
			if (L > 1e-9) d.multiplyScalar(Math.max(0, L - back) / L);
			const x = st.P0.x + d.x, z = st.P0.z + d.z;
			if (L > 1e-9 && (!onLevel(x, z, st.yb) || !sameLevel(id, x, z))) d.set(0, 0, 0); // the old offset is off this level now: start from the pose
			if (st.block && (d.x === 0 && d.z === 0 || !sameLevel(id, st.P0.x + d.x, st.P0.z + d.z))) { // the root is in / under something it cannot stand on (a tomato, a glass): the nearest clear footing
				let best = null;
				for (let r = 0.008; r <= PUSH_MAX + 1e-6 && !best; r += 0.006) for (let k = 0; k < 12; k++) {
					const a = (k / 12) * Math.PI * 2, x = st.P0.x + Math.cos(a) * r, z = st.P0.z + Math.sin(a) * r;
					if (onLevel(x, z, st.yb) && sameLevel(id, x, z)) { best = [x - st.P0.x, z - st.P0.z]; break; }
				}
				if (best) { d.x = best[0]; d.z = best[1]; }
			}
			st.d0 = d.clone();
			if (MODE.has("static")) gatherContacts(id, d);
		}
		const _p3 = performance.now();
		// rat x rat: the sphere pairs that can meet this frame (within 3 cm of touching), found once
		const PAIRS = [];
		if (MODE.has("rats")) for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
			const A = ids[i], B = ids[j], sa = S[A], sb = S[B];
			if (!sa.box.intersectsBox(sb.box)) continue;
			const ma = sa.skip || sa.yb === null ? 0 : sa.mob, mb = sb.skip || sb.yb === null ? 0 : sb.mob;
			if (ma + mb < 1e-4) continue;
			if (ctx.handover(A, B, t)) continue;
			if (sa.small && sb.small && [...sa.small].some((k) => sb.small.has(k))) continue; // one load, two carriers: they hold it together
			const da = D[A], db = D[B], list = [];
			for (let p = 0; p < sa.sph.length; p++) for (let q = 0; q < sb.sph.length; q++) {
				const qa = sa.sph[p], qb = sb.sph[q];
				const dx = qa.c.x + da.x - qb.c.x - db.x, dy = qa.c.y - qb.c.y, dz = qa.c.z + da.z - qb.c.z - db.z, reach = qa.r + qb.r + RRM + 0.03;
				if (dx * dx + dy * dy + dz * dz < reach * reach) list.push(p, q);
			}
			if (list.length) PAIRS.push({ A, B, sa, sb, wa: ma / (ma + mb), wb: mb / (ma + mb), list });
		}
		// Jacobi iterations on the cached contacts + rat x rat (per pair: the direction of the summed push, the
		// size of its deepest sphere pair; summing every pair's depth over-shoves)
		for (let it = 0; it < ITER; it++) {
			const acc = {};
			for (const id of ids) acc[id] = V();
			for (const id of ids) {
				const st = S[id];
				if (st.skip || st.yb === null || !MODE.has("static")) continue;
				staticPush(id, D[id], _pp);
				acc[id].x += _pp[0]; acc[id].z += _pp[1];
			}
			for (const P of PAIRS) {
				const { A, B, sa, sb, list } = P, da = D[A], db = D[B];
				let px = 0, pz = 0, kmax = 0;
				for (let n = 0; n < list.length; n += 2) {
					const qa = sa.sph[list[n]], qb = sb.sph[list[n + 1]];
					const dx = qa.c.x + da.x - qb.c.x - db.x, dy = qa.c.y - qb.c.y, dz = qa.c.z + da.z - qb.c.z - db.z;
					const need = qa.r + qb.r + RRM;
					if (dx * dx + dy * dy + dz * dz >= need * need) continue;
					const d = Math.hypot(dx, dy, dz);
					let hx = dx, hz = dz, hl = Math.hypot(hx, hz);
					if (hl < 1e-4) { hx = sa.P0.x - sb.P0.x; hz = sa.P0.z - sb.P0.z; hl = Math.hypot(hx, hz); if (hl < 1e-6) { hx = 1; hz = 0; hl = 1; } }
					const k = (need - d) / Math.max(0.3, hl / Math.max(d, 1e-6)); // horizontal move that clears it
					px += (hx / hl) * k; pz += (hz / hl) * k;
					if (k > kmax) kmax = k;
				}
				let L = Math.hypot(px, pz);
				if (L < 1e-5) continue;
				// crossing bodies: local sphere normals point through the other rat; never push toward its side
				let rx = sa.P0.x + da.x - sb.P0.x - db.x, rz = sa.P0.z + da.z - sb.P0.z - db.z;
				const rl = Math.hypot(rx, rz);
				if (rl > 1e-4) { rx /= rl; rz /= rl; const dot = (px * rx + pz * rz) / L; if (dot < 0.3) { px = rx * L; pz = rz * L; } }
				L = Math.hypot(px, pz);
				px *= kmax / L; pz *= kmax / L;
				if (ctx.trace && it === 0) (ctx.trace.pairs ||= []).push([A, B, +px.toFixed(4), +pz.toFixed(4), P.wa, P.wb]);
				acc[A].x += px * P.wa; acc[A].z += pz * P.wa;
				acc[B].x -= px * P.wb; acc[B].z -= pz * P.wb;
			}
			for (const id of ids) {
				const st = S[id];
				if (st.skip || st.yb === null || st.pinned) continue;
				const a = acc[id], L = Math.hypot(a.x, a.z);
				if (L < 1e-6) continue;
				const k = 0.6 * Math.min(1, 0.01 / L); // relaxed, <= 6 mm per iteration
				const d = D[id];
				d.x += a.x * k; d.z += a.z * k;
				const nl = Math.hypot(d.x, d.z); if (nl > PUSH_MAX) { d.x *= PUSH_MAX / nl; d.z *= PUSH_MAX / nl; }
			}
		}
		const _p4 = performance.now();
		// props and furniture win (do no harm): a rat moved this frame (by a neighbour) may not end up deeper in a
		// bowl, a jar or the wall than it started; the move is scaled back until it is not
		for (const id of ids) {
			const st = S[id], d = D[id];
			if (st.skip || st.yb === null || Math.hypot(d.x - st.d0.x, d.z - st.d0.z) < 0.002) continue;
			const p0 = penetration(id, st.d0);
			let ok = false;
			for (const f of [1, 0.4]) {
				const cx = st.d0.x + (d.x - st.d0.x) * f, cz = st.d0.z + (d.z - st.d0.z) * f;
				_dc.set(cx, 0, cz);
				if (penetration(id, _dc) <= p0 + 0.001) { d.x = cx; d.z = cz; ok = true; break; }
			}
			if (!ok) { d.x = st.d0.x; d.z = st.d0.z; }
		}
		// the root must stay on its own level (same support height, not over an edge, not onto a crate or into a jar):
		// else back toward where it started this frame
		for (const id of ids) {
			const st = S[id], d = D[id];
			if (st.skip || st.yb === null) { d.set(0, 0, 0); if (st.skip && st.hopUp) d.y = st.hopUp; continue; }
			if (st.pinned) { d.set(0, st.yb - st.P0.y, 0); continue; }
			let ok = false;
			for (const f of [1, 0.6, 0.3, 0]) {
				const x = st.P0.x + st.d0.x + (d.x - st.d0.x) * f, z = st.P0.z + st.d0.z + (d.z - st.d0.z) * f;
				if (f > 0 && (!onLevel(x, z, st.yb) || !sameLevel(id, x, z))) continue;
				d.x = x - st.P0.x; d.z = z - st.P0.z; ok = true;
				break;
			}
			if (!ok) d.set(0, 0, 0);
			d.y = st.yb - st.P0.y;
			if (!MODE.has("support")) d.y = 0;
		}
		const _p5 = performance.now();
		const seek = lastT === null || Math.abs(t - lastT) > 0.5;
		for (const id of ids) {
			const st = S[id], d = D[id], off = st.off;
			st.want.copy(d);
			if (ctx.trace && id === ctx.trace.id) ctx.trace.log.push([+t.toFixed(3), +d.x.toFixed(4), +d.y.toFixed(4), +d.z.toFixed(4)]);
			// bounded speed: the root never moves faster than its own animation plus MAXV (a correction is caught
			// up over a few frames, never a pop); the in-between spot must be clear footing too
			const F = _F.copy(st.P0).add(d);
			if (st.prevF && dt > 0 && !seek) {
				// the step may turn the animation's own step, not lengthen it (a walk already moves ~1.4 cm a frame)
				// horizontal; the height follows the footing (up to 1 cm a frame)
				const fy = F.y, step = _S.copy(F).sub(st.prevF).setY(0), L = step.length(), allow = Math.max(Math.hypot(st.P0.x - st.prevP0.x, st.P0.z - st.prevP0.z), MAXV * dt);
				if (L > allow) {
					F.copy(st.prevF).addScaledVector(step, allow / L);
					if (st.yb !== null && !st.skip && !(onLevel(F.x, F.z, st.yb) && sameLevel(id, F.x, F.z))) F.copy(st.prevF).addScaledVector(step, Math.min(1, Math.max(allow, Math.min(0.012, L)) / L)); // not clear footing: hurry, up to 1.2 cm
				}
				// the 3D step stays within the animation's own (or MAXV): the height gets what the horizontal leaves, >= 3 mm
				const h = Math.hypot(F.x - st.prevF.x, F.z - st.prevF.z), B = Math.max(st.P0.distanceTo(st.prevP0), MAXV * dt), vy = Math.max(0.003, Math.sqrt(Math.max(0, B * B - h * h)));
				F.y = st.prevF.y + Math.max(-vy, Math.min(vy, fy - st.prevF.y));
			}
			off.copy(F).sub(st.P0);
			(st.prevF ||= V()).copy(F); (st.prevP0 ||= V()).copy(st.P0);
			if (off.lengthSq() < 1e-12) continue;
			ratObjects[id].position.add(off);
			ratObjects[id].updateMatrixWorld(true);
		}
		lastT = t;
		const _p6 = performance.now();
		const PR = (stats.prof ||= [0, 0, 0, 0, 0, 0]); [_p1 - _p0, _p2 - _p1, _p3 - _p2, _p4 - _p3, _p5 - _p4, _p6 - _p5].forEach((v, i) => (PR[i] += (v - PR[i]) * 0.02));
		const ms = performance.now() - t0;
		stats.ms = ms; stats.n++; stats.avg += (ms - stats.avg) / Math.min(stats.n, 120); stats.max = Math.max(stats.max * 0.995, ms);
	}

	// ---------- objects: resting ones sit on the surface below, held ones stay out of it ----------
	const SETTLE = {}; // id -> {key, dy}
	const _ray = new THREE.Raycaster(); _ray.layers.enableAll(); _ray.firstHitOnly = true;
	const HELD = new Set(["held", "carried", "carried2", "front"]);
	function objects_(t) {
		if (cfg.settleObjects === false || MODE.has("noobj")) return;
		if (!statics || scene.children.length !== builtN) build();
		let dynT = null;
		for (const k in objects) {
			const iv = ivAt(k, t);
			const o = objects[k], h = o.holder;
			if (!iv || !h) continue;
			if (HELD.has(iv.mode)) { heldLift(k, h); continue; }
			if (iv.mode !== "at") { delete SETTLE[k]; continue; }
			h.updateMatrixWorld(true);
			const key = `${iv.t0}|${h.position.x.toFixed(4)}|${h.position.y.toFixed(4)}|${h.position.z.toFixed(4)}|${h.quaternion.y.toFixed(4)}|${ctx.stateKey?.(k, t) ?? ""}`;
			let e = SETTLE[k];
			if (!e || e.key !== key) {
				if (dynT !== t) { gatherObjects(t); dynT = t; }
				const own = meshesOf(k).filter(worldVisible).slice();
				e = SETTLE[k] = { key, dy: own.length ? settleDy(k, own, t) : 0 };
			}
			if (e.dy) { h.position.y += e.dy; h.updateMatrixWorld(true); }
		}
	}
	// a held thing never dips into the counter / hob / a stand (the baked height grid: no rays)
	const _hv = V();
	function heldLift(k, h) {
		if (!ctx.ground) return;
		h.updateMatrixWorld(true);
		let need = 0;
		for (const m of meshesOf(k)) {
			if (!worldVisible(m)) continue;
			const P = m.geometry.attributes.position, step = Math.max(1, Math.floor(P.count / 160));
			for (let i = 0; i < P.count; i += step) {
				_hv.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld);
				const g = ctx.ground(_hv.x, _hv.z, _hv.y + 0.03, 0);
				if (g > 0 && g > _hv.y && g - _hv.y > need) need = g - _hv.y;
			}
		}
		if (need > 0.001 && need < 0.035) { h.position.y += need + 0.0015; h.updateMatrixWorld(true); }
	}
	// lift (>0) or drop (<0) that puts a resting object on what is under it (QA's float rule; sunk: its lowest skin)
	function settleDy(k, own, t) {
		const bb = new THREE.Box3();
		for (const m of own) bb.expandByObject(m);
		if (bb.isEmpty()) return 0;
		const sz = bb.getSize(V()), c = bb.getCenter(V());
		if (sz.y < 0.003) return 0;
		const rel = ctx.related(k, t);
		const box = bb.clone(); box.min.y -= 0.5;
		const ms = [];
		for (const e of statics) if (e.b.intersectsBox(box)) ms.push(e.n);
		for (const e of glass) if (e.b.intersectsBox(box)) ms.push(e.n);
		for (const e of dyn) if (e.k !== k && !rel.has(e.k) && ctx.restingAt(e.k, t) && e.b.intersectsBox(box)) ms.push(e.n);
		if (!ms.length) return 0;
		// sunk: the lowest skin points inside a surface that faces up below the object's middle
		const needs = [];
		const yCut = bb.min.y + Math.max(0.004, sz.y * 0.15);
		for (const m of own) {
			const P = m.geometry.attributes.position, step = Math.max(1, Math.floor(P.count / 300));
			for (let i = 0; i < P.count; i += step) {
				_v.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld);
				if (_v.y > yCut) continue;
				_ray.set(_w.set(_v.x, _v.y + 0.02, _v.z), DOWN); _ray.far = 0.05;
				const hit = _ray.intersectObjects(ms, false)[0];
				if (!hit || hit.point.y >= c.y) { needs.push(0); continue; }
				_n.copy(hit.face.normal).transformDirection(hit.object.matrixWorld);
				needs.push(_n.y > 0.5 && hit.point.y > _v.y ? hit.point.y - _v.y : 0);
			}
		}
		needs.sort((a, b) => a - b);
		const lift = needs.length >= 3 ? needs[Math.floor(needs.length * 0.85)] : 0;
		// floating: QA's rule, 5 rays down from the box (centre and +-30 % of its size)
		const floatGap = (dy) => {
			let best = -Infinity, hits = 0;
			for (const [fx, fz] of [[0, 0], [0.3, 0.3], [-0.3, 0.3], [0.3, -0.3], [-0.3, -0.3]]) {
				_ray.set(_w.set(c.x + fx * sz.x, Math.max(bb.min.y + dy + 0.02, c.y + dy), c.z + fz * sz.z), DOWN); _ray.far = 0.5 + sz.y;
				const hit = _ray.intersectObjects(ms, false)[0];
				if (hit) { hits++; best = Math.max(best, hit.point.y); }
			}
			for (const sb of stands) if (c.x > sb.x[0] && c.x < sb.x[1] && c.z > sb.z[0] && c.z < sb.z[1] && Math.abs(bb.min.y + dy - sb.top) < 0.02) { hits++; best = Math.max(best, sb.top); }
			return hits ? bb.min.y + dy - best : null;
		};
		if (MODE.has("lift") && lift > 0.003 && lift < 0.03) { const g = floatGap(lift + 0.0005); if (g !== null && g < 0.005) return lift + 0.0005; } // sunk into a bowl / a stand: up onto it, if that does not leave it hanging
		const gap = floatGap(0);
		if (gap !== null && gap > 0.004 && gap < 0.06) {
			// down to the first thing it touches: the five rays can all fall between the bars of the hob's grate (it came up
			// through the egg bowl for six minutes)
			let clear = gap;
			if (!/scallion/.test(k)) for (const m of own) { // (scallions: their soft leaf tips droop below what they lie on)
				const P = m.geometry.attributes.position, step = Math.max(1, Math.floor(P.count / 1200));
				for (let i = 0; i < P.count; i += step) {
					_v.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld);
					if (_v.y > bb.min.y + gap + 0.01 || Math.abs(_v.x - c.x) > 0.3 * sz.x || Math.abs(_v.z - c.z) > 0.3 * sz.z) continue; // under its middle: an end over a bowl's rim holds nothing up
					_ray.set(_w.set(_v.x, _v.y + 0.002, _v.z), DOWN); _ray.far = clear + 0.002;
					const hit = _ray.intersectObjects(ms, false)[0];
					if (hit) clear = Math.min(clear, hit.distance - 0.002);
				}
			}
			return clear > 0.002 ? -(clear - 0.001) : 0;
		}
		return 0;
	}
	const debug = (id) => { const st = S[id]; return { fitMs: stats.fitMs, body: BODY[id].map((e) => [e.a.name, +(e.r * 1000).toFixed(1)]), skip: st.skip, mob: st.mob, yb: st.yb, P0: st.P0.toArray(), want: st.want.toArray(), off: st.off.toArray(), cand: st.cand.map((e) => e.n.name + (e.k ? '@' + e.k : '')), sup: { ...probe(id, st.P0.x, st.P0.z) }, contacts: st.contacts.filter((c) => c.r - c.gap0 > 0).map((c) => [c.si, c.name, +(c.r - c.gap0).toFixed(4)]) }; };
	const trace = (id) => { ctx.trace = id ? { id, log: [] } : null; return ctx.trace; };
	const debugObj = (k, t) => ({ mode: ivAt(k, t)?.mode, meshes: meshesOf(k).map((n) => n.name), inDyn: dyn.filter((e) => e.k === k).map((e) => e.n.name) });
	return { rats, objects: objects_, reset, stats, debug, debugObj, trace, get colliders() { return statics?.length || 0; } };
}
