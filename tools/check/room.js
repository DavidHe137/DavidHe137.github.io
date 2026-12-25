// The still room (everything that never moves): does it all stand on, hang from or stick to something, and does nothing stand
// in anything else? Runs in the kitchen page (node tools/check_room.mjs). Every mesh is cut into its connected pieces, because
// most props are merged into one mesh; then all pieces are looked at together, whatever mesh or prop they come from:
//   float    a piece (with all that is joined to it) further than 2.5 mm from everything that is joined to the room
//   hang     a prop that touches things at its side only: nothing under it, nothing it hangs from
//   sheet    a card, a label or a print that hangs 0.8 to 2.5 mm in front of what it is stuck to
//   stuck    two pieces whose surfaces cross along a line that goes up and down (as `seam` in stage_page.js), also within one prop
//   flicker  two faces in one plane, both to be seen, of different colour: which one wins is up to the order they are drawn in.
//            Found by drawing the room twice, the second time with all triangles in reverse order: no pixel may change
//   back     the dark back of a thin sheet, seen in front of its face
// What the stage script moves is not looked at here (tools/check_stage.mjs does that). ALLOW: what may stay, and why.
import * as THREE from "three";
import { MeshBVH, ExtendedTriangle } from "three-mesh-bvh";

export const LIM = { gap: 0.0025, joined: 0.0004, seamUp: 0.006, seamAlong: 0.006, plane: 0.0003, sheet: 0.0008, pixels: 20 };
const ALLOW = [ // [kind, a pattern for the line it would be reported with, why it may stay]
	["float", /^float  fridge_interior\//, "the fridge's shelves end 4 mm from its walls; its doors stay shut"],
	["float", /^float  (oven_window\/oven_window_2|kitchen_cabinets @1\.43,0\.69,-0\.25)/, "the oven's inner pane and its rack: behind the dark glass of the oven door"],
	["float", /^float  prop_wine\/wine_inside /, "the wine, 3 mm inside the glass of its bottle"],
	["stuck", /^stuck  (posters\/poster_\w+) x \1 /, "a print's board in the groove of its frame"],
	["stuck", /^stuck  (prop_(basil|shelf_dressing)\/\w+_ds_\d+) x \1 /, "leaves of one plant"],
	["stuck", /^stuck  prop_basil\/prop_basil_merged_MAT_atlas_2 x \S*MAT_atlas_2 /, "the soil in its pot"],
	["stuck", /^stuck  prop_jars\/prop_jars_merged_FOOD_atlas\S* x prop_jars\/prop_jars_merged_FOOD_atlas/, "pasta and beans, in their jars"],
	["stuck", /^stuck  (prop_jars\/jar_beans\/jar_beans_cork x |prop_oil\/oil_glass x prop_oil\/prop_oil_merged)/, "corks in their necks"],
	["stuck", /^stuck  prop_ice_bath\/\S*ICE_cubes x /, "ice cubes frozen to each other"],
	["stuck", /^stuck  (prop_(crock|dish_rack|mug)\/\w+) x \1 /, "a whisk's wires in its handle, plates in their rack, a mug's handle"],
	["stuck", /^stuck  prop_rainwear\/\S+ x prop_rainwear\//, "sleeves sewn on, the loop over the hook"],
	["stuck", /^stuck  prop_shelf_dressing\/\S+MAT_atlas_2 x \S+MAT_atlas_2 @0\.72,1\.73/, "the little guitar in its stand"],
	["stuck", /^stuck  kitchen_cabinets x prop_towel\/towel /, "the towel folded over the oven's handle"],
	["stuck", /^stuck  prop_egg_carton\//, "an egg in its cup"],
];
const SHELL = /^(kitchen_|fridge_|oven_|range_knob|faucet|compost_bin)/; // the room itself is built of boxes that go through one another
const SKIP = /^fx_|glow|halo|flame|steam|dust|shadow|HELPER|_contact$/i, v = new THREE.Vector3(), w = new THREE.Vector3();
const mm = (x) => +(x * 1000).toFixed(1), arr = (p) => [p.x, p.y, p.z].map((x) => +x.toFixed(4));

// ---------- the pieces ----------
export function collect(E) {
	const D = E.director, out = [], rats = new Set(Object.values(D.ratObjects || {})), objs = new Map(Object.entries(D.objects || {}).map(([k, o]) => [o.holder, k]));
	E.scene.updateMatrixWorld(true);
	const walk = (o, ent, still) => {
		if (rats.has(o) || /^bite_/.test(o.name) || (o.parent?.name === "props" && /^dyn_/.test(o.name))) return; // (templates: hidden for visitors; morsels: in somebody's paws)
		if (objs.has(o)) { ent = "obj:" + objs.get(o); still = false; }
		else if (/^(prop_|stand_|poster_|letterboard$|record_player$)/.test(o.name) && still && !/_merged/.test(o.name) && !(ent && /^(prop_|stand_)/.test(ent))) ent = o.name;
		else if (o.parent?.name === "kitchen") ent = o.name;
		const merged = o.userData.merged; // low quality: everything in one mesh; the parts still know whose they are
		if (!o.visible && !merged) return;
		if (o.isMesh && !o.isInstancedMesh && !o.userData.mergeOf && !SKIP.test(o.name) && !o.material?.isShaderMaterial && o.material?.blending !== THREE.AdditiveBlending && o.geometry.attributes.position) out.push({ mesh: o, ent: ent || o.name || "?", still });
		for (const c of o.children) walk(c, ent, still);
	};
	walk(E.scene, null, true); return out;
}
const pathOf = (o) => { const L = []; for (let p = o; p && !/^(props|kitchen|Scene)$/.test(p.name) && p.parent; p = p.parent) if (p.name && !/^(Group|Mesh)$/.test(p.name)) L.unshift(p.name); return L.join("/"); };
export function pieces(list) {
	const P = [], pos = [], idx = [], comp = []; // one mesh of everything, in world space; comp: which piece a corner belongs to
	for (const { mesh, ent, still } of list) {
		const g = mesh.geometry, a = g.attributes.position, n = a.count, ix = g.index, m = ix ? ix.count : n, id = new Map(), rep = new Int32Array(n), up = new Int32Array(n), wp = new Float32Array(n * 3);
		const find = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
		for (let i = 0; i < n; i++) { mesh.getVertexPosition ? mesh.getVertexPosition(i, v) : v.fromBufferAttribute(a, i); v.applyMatrix4(mesh.matrixWorld); wp.set([v.x, v.y, v.z], i * 3); const k = `${Math.round(v.x * 5e4)},${Math.round(v.y * 5e4)},${Math.round(v.z * 5e4)}`; if (!id.has(k)) id.set(k, i); rep[i] = id.get(k); up[i] = i; }
		const at = (i) => rep[ix ? ix.getX(i) : i];
		for (let i = 0; i < m; i += 3) { const r = find(at(i)); up[find(at(i + 1))] = r; up[find(at(i + 2))] = r; }
		const mine = new Map(), base = pos.length / 3; for (const x of wp) pos.push(x); for (let i = 0; i < n; i++) comp.push(-1);
		const col = mesh.material?.color, alpha = mesh.material?.alphaTest > 0 || mesh.material?.transparent;
		for (let i = 0; i < m; i += 3) {
			const q = [at(i), at(i + 1), at(i + 2)], raw = [0, 1, 2].map((k) => (ix ? ix.getX(i + k) : i + k)); if (q[0] === q[1] || q[1] === q[2] || q[0] === q[2]) continue;
			const r = find(q[0]); if (!mine.has(r)) { mine.set(r, P.length); P.push({ i: P.length, ent, still, mesh, name: pathOf(mesh), box: new THREE.Box3(), tris: 0, area: 0, face: new THREE.Vector3(), alpha, basic: !mesh.geometry.attributes.normal }); }
			const p = P[mine.get(r)]; p.tris++; for (const k of raw) { comp[base + k] = p.i; idx.push(base + k); p.box.expandByPoint(v.set(wp[k * 3], wp[k * 3 + 1], wp[k * 3 + 2])); }
			const [A, B, C] = raw.map((k) => new THREE.Vector3(wp[k * 3], wp[k * 3 + 1], wp[k * 3 + 2])); B.sub(A).cross(C.sub(A)).multiplyScalar(0.5); p.area += B.length(); p.face.add(B);
		}
	}
	const geom = new THREE.BufferGeometry(); geom.setAttribute("position", new THREE.BufferAttribute(new Float32Array(pos), 3)); geom.setIndex(idx);
	const bvh = new MeshBVH(geom, { maxLeafSize: 6 }); return { P, geom, bvh, comp };
}

// ---------- which pieces touch, cross or lie in one plane ----------
export function contacts({ P, geom, bvh, comp }) {
	const I = geom.index, a = geom.attributes.position, n = I.count / 3, pairs = new Map(), A = new ExtendedTriangle(), box = new THREE.Box3(), L = new THREE.Line3(), pa = new THREE.Vector3(), pb = new THREE.Vector3(), na = new THREE.Vector3(), nb = new THREE.Vector3();
	const cOf = (t) => comp[I.getX(t * 3)], pair = (i, j) => { const k = i < j ? i * 65536 + j : j * 65536 + i; let q = pairs.get(k); if (!q) pairs.set(k, (q = { a: Math.min(i, j), b: Math.max(i, j), d: Infinity, p: null, dir: null, seam: null, flat: null })); return q; };
	for (let t = 0; t < n; t++) {
		const c = cOf(t); A.a.fromBufferAttribute(a, I.getX(t * 3)); A.b.fromBufferAttribute(a, I.getX(t * 3 + 1)); A.c.fromBufferAttribute(a, I.getX(t * 3 + 2)); A.needsUpdate = true; A.update?.(); A.getNormal(na);
		box.setFromPoints([A.a, A.b, A.c]).expandByScalar(LIM.gap);
		bvh.shapecast({
			intersectsBounds: (b) => b.intersectsBox(box),
			intersectsTriangle: (B, u) => {
				if (u <= t) return false; const e = cOf(u); if (e === c) return false; const q = pair(c, e); B.getNormal(nb); const par = Math.abs(na.dot(nb)) > 0.9998;
				if (par) { // in one plane?
					const h = Math.abs(v.subVectors(B.a, A.a).dot(na)); if (h < LIM.plane) { const s = overlap(A, B, na); if (s) { q.flat ||= { area: 0, at: [] }; q.flat.area += s.area; q.flat.at.push([s.area, s.p, na.clone(), h, t, u]); q.d = Math.min(q.d, h); if (!q.p) { q.p = s.p; q.dir = na.clone(); } } if (h < 1e-5) return false; }
				} else if (A.intersectsTriangle(B, L, true) && L.distanceSq() > 1e-12) { q.seam ||= new THREE.Box3(); q.seam.expandByPoint(L.start); q.seam.expandByPoint(L.end); q.d = 0; q.p ||= L.start.clone(); return false; }
				if (q.d > LIM.joined / 4) { const d = A.distanceToTriangle(B, pa, pb); if (d < q.d) { q.d = d; q.p = pa.clone(); q.dir = c === q.a ? pb.clone().sub(pa) : pa.clone().sub(pb); if (d < 1e-5) q.dir.copy(Math.abs(na.y) > Math.abs(nb.y) ? na : nb); q.dir.normalize(); } }
				return false;
			},
		});
	}
	return [...pairs.values()].filter((q) => q.d < LIM.gap || q.seam);
}
// what two triangles in one plane have in common: its area and its middle (Sutherland-Hodgman in the plane)
function overlap(A, B, n) {
	const ux = new THREE.Vector3().subVectors(A.b, A.a).normalize(), uy = new THREE.Vector3().crossVectors(n, ux), to = (p) => [v.subVectors(p, A.a).dot(ux), v.dot(uy)];
	let S = [B.a, B.b, B.c].map(to); const T = [A.a, A.b, A.c].map(to); if ((T[1][0] - T[0][0]) * (T[2][1] - T[0][1]) - (T[1][1] - T[0][1]) * (T[2][0] - T[0][0]) < 0) T.reverse();
	for (let e = 0; e < 3 && S.length; e++) { const p = T[e], q = T[(e + 1) % 3], side = (r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]), O = []; for (let i = 0; i < S.length; i++) { const r = S[i], s = S[(i + 1) % S.length], d = side(r), f = side(s); if (d >= 0) O.push(r); if (d * f < 0) { const k = d / (d - f); O.push([r[0] + (s[0] - r[0]) * k, r[1] + (s[1] - r[1]) * k]); } } S = O; }
	if (S.length < 3) return null; let area = 0, x = 0, y = 0; for (let i = 0; i < S.length; i++) { const r = S[i], s = S[(i + 1) % S.length]; area += (r[0] * s[1] - r[1] * s[0]) / 2; x += r[0] / S.length; y += r[1] / S.length; }
	area = Math.abs(area); return area > 1e-8 ? { area, p: new THREE.Vector3().copy(A.a).addScaledVector(ux, x).addScaledVector(uy, y) } : null;
}

// how far a set of pieces is from everything that is not in it, and where
export function nearest({ P, geom, bvh, comp }, set, max = 0.6) {
	const I = geom.index, a = geom.attributes.position, A = new ExtendedTriangle(), box = new THREE.Box3(), pa = new THREE.Vector3(), pb = new THREE.Vector3(); let best = { d: max };
	for (let t = 0; t < I.count / 3; t++) {
		if (!set.has(comp[I.getX(t * 3)])) continue;
		A.a.fromBufferAttribute(a, I.getX(t * 3)); A.b.fromBufferAttribute(a, I.getX(t * 3 + 1)); A.c.fromBufferAttribute(a, I.getX(t * 3 + 2)); A.needsUpdate = true; box.setFromPoints([A.a, A.b, A.c]);
		bvh.shapecast({ boundsTraverseOrder: (b) => box.distanceToPoint(b.getCenter(v)), intersectsBounds: (b) => dist(b, box) < best.d, intersectsTriangle: (B, u) => { const e = comp[I.getX(u * 3)]; if (set.has(e)) return false; const d = A.distanceToTriangle(B, pa, pb); if (d < best.d) best = { d, from: arr(pa), to: arr(pb), piece: P[e] }; return false; } });
	}
	return best;
}
const dist = (a, b) => Math.hypot(Math.max(0, a.min.x - b.max.x, b.min.x - a.max.x), Math.max(0, a.min.y - b.max.y, b.min.y - a.max.y), Math.max(0, a.min.z - b.max.z, b.min.z - a.max.z));

// ---------- drawn in another order, is it the same picture? ----------
const VIEWS = [ // [from, to, field of view]: what visitors see, and a closer look at each part of the room
	[[-0.42, 1.4, 0.97], [0.22, 1.085, -0.37], 46], [[0.35, 1.42, 2.55], [0.1, 1.22, -0.5], 38], [[-1.4, 1.3, 0.4], [-1.4, 1.6, -0.85], 45], [[-0.4, 1.4, 0.4], [-0.5, 1.7, -0.85], 45], [[-0.9, 2.2, 1.2], [-0.9, 2.3, -0.85], 45], [[0.6, 1.7, 0.4], [0.6, 1.85, -0.55], 42],
	[[1.4, 1.5, 0.5], [1.4, 1.9, -0.5], 48], [[1.4, 1.25, 0.3], [1.4, 0.95, -0.4], 40], [[1.4, 1.05, 0.9], [1.4, 0.6, 0], 45], [[-1.6, 1.4, 0.3], [-1.6, 0.95, -0.4], 48], [[1.6, 1.4, 1.8], [2.5, 1.2, 0], 45], [[-0.5, 1.1, 1.5], [-0.5, 0.5, 0], 50],
];
export function flicker(E, S, list, W = 720, H = 460) {
	const R = E.renderer, rt = new THREE.WebGLRenderTarget(W, H), cam = new THREE.PerspectiveCamera(40, W / H, E.camera.near, E.camera.far), LAYER = 7, on = [], geoms = new Set(), still = new Set(list.filter((l) => l.still).map((l) => l.mesh));
	E.scene.traverse((o) => { if (o.isLight || (o.isMesh && (still.has(o) || o.userData.mergeOf) && ![o.material].flat().some((m) => m.transparent))) { o.layers.enable(LAYER); on.push(o); if (o.isMesh && o.geometry.index) geoms.add(o.geometry); } });
	const turn = () => { for (const g of geoms) { const a = g.index; for (let i = 0, j = a.count - 3; i < j; i += 3, j -= 3) for (let k = 0; k < 3; k++) { const x = a.getX(i + k); a.setX(i + k, a.getX(j + k)); a.setX(j + k, x); } a.needsUpdate = true; } };
	const aim = ([from, to, fov]) => { cam.fov = fov; cam.position.set(...from); cam.lookAt(...to); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); }, old = R.getRenderTarget(), shadows = R.shadowMap.autoUpdate; cam.layers.set(LAYER); R.shadowMap.autoUpdate = false;
	const draw = () => VIEWS.map((q) => { aim(q); R.setRenderTarget(rt); R.clear(); R.render(E.scene, cam); const b = new Uint8Array(W * H * 4); R.readRenderTargetPixels(rt, 0, 0, W, H, b); return b; });
	const A = draw(); turn(); R.setOpaqueSort((a, b) => b.id - a.id); const B = draw(); turn(); R.setOpaqueSort(null); R.setRenderTarget(old); R.shadowMap.autoUpdate = shadows; for (const o of on) o.layers.disable(LAYER); rt.dispose();
	const ray = new THREE.Raycaster(), at = new THREE.Vector2(), I = S.geom.index, pos = S.geom.attributes.position, by = new Map();
	const flat = (h, g) => Math.abs(h.dot(g)) > 0.999, touch = (t, u) => [0, 1, 2].some((i) => [0, 1, 2].some((k) => v.fromBufferAttribute(pos, I.getX(t * 3 + i)).distanceTo(w.fromBufferAttribute(pos, I.getX(u * 3 + k))) < 1e-4)); // two sides of one edge
	VIEWS.forEach((q, n) => {
		aim(q); const count = new Map();
		for (let i = 0; i < W * H; i++) {
			let d = 0; for (let k = 0; k < 3; k++) d = Math.max(d, Math.abs(Math.sqrt(A[n][i * 4 + k] / 255) - Math.sqrt(B[n][i * 4 + k] / 255))); if (d < 0.09) continue;
			at.set((((i % W) + 0.5) / W) * 2 - 1, ((Math.floor(i / W) + 0.5) / H) * 2 - 1); ray.setFromCamera(at, cam); cam.getWorldDirection(v);
			const hits = S.bvh.raycast(ray.ray, THREE.DoubleSide).sort((a, b) => a.distance - b.distance).map((h) => ({ d: h.distance, p: h.point, t: h.faceIndex, n: h.face.normal, q: S.P[S.comp[I.getX(h.faceIndex * 3)]] })).filter((h) => h.q.still && !h.q.alpha), one = hits[0], two = hits[1]; if (!two || two.d - one.d > 6e-4 || (touch(one.t, two.t) && !flat(one.n, two.n))) continue; // (else it is the edge of something)
			const k = [one.q.i, two.q.i].sort((a, b) => a - b).join(); const c = count.get(k) || { n: 0, p: new THREE.Vector3(), a: one.q, b: two.q }; c.n++; c.p.add(one.p); count.set(k, c);
		}
		for (const [k, c] of count) if (c.n >= LIM.pixels && c.n > (by.get(k)?.n || 0)) by.set(k, { ...c, p: c.p.divideScalar(c.n), view: n });
	});
	return [...by.values()];
}

// ---------- the back of a thin sheet, seen in front of its face ----------
// Only where the light is baked in: there the back has colours of its own (black, mostly), and a sheet can be thinner than the
// steps its corners are stored in (1 mm in the kitchen's own model).
export function backs(E, S, W = 200, H = 128) {
	const ray = new THREE.Raycaster(), cam = new THREE.PerspectiveCamera(40, W / H), I = S.geom.index, at = new THREE.Vector2(), by = new Map();
	for (const [from, to, fov] of VIEWS) {
		cam.fov = fov; cam.position.set(...from); cam.lookAt(...to); cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
		for (let i = 0; i < W * H; i++) {
			at.set((((i % W) + 0.5) / W) * 2 - 1, ((Math.floor(i / W) + 0.5) / H) * 2 - 1); ray.setFromCamera(at, cam); const one = S.bvh.raycastFirst(ray.ray, THREE.DoubleSide); if (!one || one.face.normal.dot(ray.ray.direction) < 0.05) continue;
			const p = S.P[S.comp[I.getX(one.faceIndex * 3)]]; if (!p.basic || !p.still) continue; w.copy(ray.ray.origin); ray.ray.origin.copy(one.point); const two = S.bvh.raycast(ray.ray, THREE.DoubleSide).filter((h) => h.faceIndex !== one.faceIndex && h.distance < 3e-3 && h.face.normal.dot(ray.ray.direction) < -0.05 && S.comp[I.getX(h.faceIndex * 3)] === p.i)[0]; ray.ray.origin.copy(w); if (!two) continue;
			const g = by.get(p.i) || { a: p, n: 0, box: new THREE.Box3() }; g.n++; g.box.expandByPoint(one.point); by.set(p.i, g);
		}
	}
	return [...by.values()].filter((g) => g.n > 7);
}

// ---------- all of it ----------
export function audit(E, { pictures = true } = {}) {
	const T = [performance.now()], list = collect(E), S = pieces(list); T.push(performance.now()); for (const p of S.P) if (p.box.max.y < -0.1) p.still = false; // (props that are not used lie under the floor)
	const C = contacts(S), { P } = S, out = []; T.push(performance.now());
	const say = (kind, name, p, text) => { const line = `${kind}  ${name} @${arr(p).map((x) => x.toFixed(2)).join(",")}  ${text}`; out.push({ kind, line, why: ALLOW.find(([k, re]) => k === kind && re.test(line))?.[2] }); };
	const mid = (b) => b.getCenter(new THREE.Vector3()), sets = (ok) => { const u = P.map((_, i) => i), f = (i) => { while (u[i] !== i) i = u[i] = u[u[i]]; return i; }; for (const q of C) if (P[q.a].still && P[q.b].still && ok(q)) u[f(q.a)] = f(q.b); const m = new Map(); for (const p of P) if (p.still) { const r = f(p.i); if (!m.has(r)) m.set(r, []); m.get(r).push(p); } return [...m.values()]; };
	// float: whatever is not joined to the room
	const G = sets(() => true).sort((a, b) => b.reduce((s, p) => s + p.area, 0) - a.reduce((s, p) => s + p.area, 0));
	for (const s of G.slice(1)) { const b = s.reduce((x, p) => x.union(p.box), new THREE.Box3()), n = nearest(S, new Set(s.map((p) => p.i))); say("float", s[0].name, mid(b), n.piece ? `${mm(n.d)} mm from ${n.piece.name}${s.length > 1 ? ` (${s.length} pieces)` : ""}` : "far from everything"); }
	// hang: a prop with nothing under or over it that it touches
	const ents = new Map(); for (const q of C) for (const [a, b, s] of [[P[q.a], P[q.b], 1], [P[q.b], P[q.a], -1]]) if (a.still && b.still && a.ent !== b.ent && !SHELL.test(a.ent)) { const e = ents.get(a.ent) || { box: new THREE.Box3(), held: false }; ents.set(a.ent, e); e.box.union(a.box); e.held ||= !!q.seam || Math.abs(q.dir?.y ?? 0) > 0.5; }
	for (const [name, e] of ents) if (!e.held) say("hang", name, mid(e.box), "touches things at its side only");
	// sheet: flat pieces, not quite on what they are stuck to
	const near = new Map(); for (const q of C) for (const i of [q.a, q.b]) near.set(i, Math.min(near.get(i) ?? 1, q.d)); for (const p of P) if (p.still && p.face.length() > 0.98 * p.area && near.get(p.i) > LIM.sheet && !SHELL.test(p.ent)) say("sheet", p.name, mid(p.box), `${mm(near.get(p.i))} mm in front of what is behind it`);
	// stuck
	const within = (a, b) => (a.alpha || b.alpha) && [[a, b], [b, a]].some(([x, y]) => y.box.clone().expandByScalar(0.002).containsBox(x.box)), many = new Map(); // (what is in a glass touches the glass)
	for (const q of C) {
		const a = P[q.a], b = P[q.b]; if (!q.seam || !a.still || !b.still || (SHELL.test(a.ent) && SHELL.test(b.ent)) || within(a, b)) continue; const z = q.seam.getSize(v), up = z.y, along = Math.max(z.x, z.z); if (up < LIM.seamUp || along < LIM.seamAlong) continue;
		const k = [a.name, b.name].sort().join(" x "), g = many.get(k), size = `${mm(along)} x ${mm(up)} mm`; if (!g) many.set(k, { n: 1, up: up * along, size, p: mid(q.seam) }); else { g.n++; if (up * along > g.up) Object.assign(g, { up: up * along, size, p: mid(q.seam) }); }
	}
	for (const [k, g] of many) say("stuck", k, g.p, g.size + (g.n > 1 ? ` (${g.n} places)` : ""));
	T.push(performance.now());
	for (const g of backs(E, S)) say("back", g.a.name, mid(g.box), `the back of a sheet before its face, ${g.n} times in the pictures`);
	if (pictures) for (const f of flicker(E, S, list)) say("flicker", [f.a.name, f.b.name].sort().join(" x "), f.p, `${f.n} pixels`);
	T.push(performance.now());
	return { faults: out.filter((x) => !x.why).map((x) => x.line), allowed: out.filter((x) => x.why).map((x) => `${x.line}  (${x.why})`), pieces: P.length, meshes: list.length, ms: T.slice(1).map((t, i) => Math.round(t - T[i])) };
}
