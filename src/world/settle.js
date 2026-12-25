// Small things in the models that did not stand on, hang from or stick to anything: put right once, at load, by moving single
// pieces or corners of the (merged) meshes. No new meshes and no extra draw calls. What moves as a whole is in MOVED (props.js).
// node tools/check_room.mjs finds such things; the places here are those of the .glb files, before MOVED.
import * as THREE from "three";

const v = new THREE.Vector3(), w = new THREE.Vector3(), V = (a) => new THREE.Vector3(...a);
const LEAF = 8e-3; // the generator's leaves begin 8 mm from the stem they belong to

// ---- new positions for a mesh (its own space), in the kind of numbers it had: meshes with other kinds are not drawn together (gpu_batch.js)
function store(mesh, xyz) {
	const g = mesh.geometry, old = g.attributes.position, b = new THREE.BufferAttribute(new old.array.constructor(xyz.length), 3, old.normalized), box = new THREE.Box3().setFromArray(xyz);
	if (old.normalized && Math.max(...box.max.toArray(), ...box.min.toArray().map((x) => -x)) > 1) { // 16 bits from -1 to 1, which the mesh scales to its size: another size
		const c = box.getCenter(new THREE.Vector3()), s = Math.max(...box.getSize(w).toArray()) / 2;
		for (let i = 0; i < xyz.length; i++) xyz[i] = (xyz[i] - c.getComponent(i % 3)) / s;
		mesh.position.add(c.multiply(mesh.scale).applyQuaternion(mesh.quaternion)); mesh.scale.multiplyScalar(s); mesh.updateMatrix(); mesh.updateMatrixWorld(true);
	}
	for (let i = 0; i < xyz.length; i++) b.setComponent(i / 3 | 0, i % 3, xyz[i]);
	g.setAttribute("position", b); g.computeBoundingBox(); g.computeBoundingSphere();
}

// ---- one mesh: its corners in the props' space, its connected pieces, and a way to write corners back
function open(mesh) {
	const g = mesh.geometry, old = g.attributes.position, n = old.count, xyz = new Float32Array(n * 3), up = new Int32Array(n), id = new Map(), index = g.index;
	mesh.updateWorldMatrix(true, false);
	for (let i = 0; i < n; i++) { v.fromBufferAttribute(old, i).applyMatrix4(mesh.matrixWorld).toArray(xyz, i * 3); }
	const M = {
		mesh, n, xyz, at: (i, to = new THREE.Vector3()) => to.fromArray(xyz, i * 3), put: (i, p) => { p.toArray(xyz, i * 3); M.dirty = true; },
		pieces() { // lists of corners
			if (M.list) return M.list;
			const find = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
			for (let i = 0; i < n; i++) { up[i] = i; const k = old.normalized ? (Math.round(old.getX(i) * 32767) * 65536 + Math.round(old.getY(i) * 32767)) * 65536 + Math.round(old.getZ(i) * 32767) : xyz.slice(i * 3, i * 3 + 3).join(); if (id.has(k)) up[i] = id.get(k); else id.set(k, i); }
			for (let i = 0; i < index.count; i += 3) { const r = find(index.getX(i)); up[find(index.getX(i + 1))] = r; up[find(index.getX(i + 2))] = r; }
			const by = new Map(); for (let i = 0; i < n; i++) { const r = find(i); if (!by.has(r)) by.set(r, []); by.get(r).push(i); }
			return (M.list = [...by.values()]);
		},
		low: (P) => P.reduce((b, i) => b.min(M.at(i, w)), new THREE.Vector3(9, 9, 9)), // a piece's lowest corner of its box
		close(add) {
			if (!M.dirty && !add) return;
			const m = n + (add ? add.xyz.length / 3 : 0), inv = mesh.matrixWorld.clone().invert(), all = new Float32Array(m * 3);
			for (let i = 0; i < m; i++) (i < n ? v.fromArray(xyz, i * 3) : v.fromArray(add.xyz, (i - n) * 3)).applyMatrix4(inv).toArray(all, i * 3);
			store(mesh, all);
			if (!add) return;
			const nm = new THREE.Matrix3().getNormalMatrix(inv);
			for (const [name, a] of Object.entries(g.attributes)) {
				if (name === "position") continue; // the new corners look like corner `add.like`, but for their normals
				const b = new THREE.BufferAttribute(new a.array.constructor(m * a.itemSize), a.itemSize, a.normalized);
				for (let i = 0; i < m; i++) for (let k = 0; k < a.itemSize; k++) b.setComponent(i, k, a.getComponent(i < n ? i : add.like, k));
				if (name === "normal") for (let i = n; i < m; i++) { v.fromArray(add.normal, (i - n) * 3).applyMatrix3(nm).normalize(); b.setXYZ(i, v.x, v.y, v.z); }
				g.setAttribute(name, b);
			}
			g.setIndex([...index.array, ...add.index.map((i) => i + n)]);
		},
	};
	return M;
}

// ---- thin round things that were left out: a line of points with a ring of `sides` corners around each
function tubes(lines, r, like, sides = 4) {
	const xyz = [], normal = [], index = [];
	for (const L of lines) {
		const base = xyz.length / 3;
		L.forEach((p, i) => {
			const along = new THREE.Vector3().subVectors(L[Math.min(i + 1, L.length - 1)], L[Math.max(i - 1, 0)]).normalize(), a = new THREE.Vector3().crossVectors(along, Math.abs(along.y) > 0.9 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0)).normalize(), b = new THREE.Vector3().crossVectors(along, a);
			for (let k = 0; k < sides; k++) { const t = (k / sides) * 2 * Math.PI, d = new THREE.Vector3().addScaledVector(a, Math.cos(t)).addScaledVector(b, Math.sin(t)); normal.push(...d); xyz.push(...d.multiplyScalar(r).add(p)); if (i) { const q = base + i * sides, k1 = (k + 1) % sides; index.push(q + k - sides, q + k1 - sides, q + k1, q + k - sides, q + k1, q + k); } }
		});
	}
	return { xyz, normal, index, like };
}

// ---- leaves: their base is drawn out to the stem it belongs to (the end of the leaf whose line runs into a stem)
function stalks(M, stems) {
	for (const P of M.pieces()) {
		let A = P[0], B = A; for (let k = 0; k < 3; k++) { const o = M.at(A, new THREE.Vector3()); B = P.reduce((b, i) => (M.at(i, v).distanceToSquared(o) > M.at(b, w).distanceToSquared(o) ? i : b), A); if (k < 2) A = B; }
		let best = 7e-3, end = null, to = null;
		for (const [a, b] of [[A, B], [B, A]]) {
			const pa = M.at(a, new THREE.Vector3()), dir = pa.clone().sub(M.at(b, v)), len = dir.length(); if (len < 0.015) continue; dir.divideScalar(len);
			const root = pa.clone().addScaledVector(dir, LEAF); for (const s of stems(P)) { const d = s.distanceTo(root); if (d < best) { best = d; end = pa; to = s; } }
		}
		if (end) for (const i of P) if (M.at(i, v).distanceTo(end) < 8e-4) M.put(i, to);
	}
}

// ---- leaves that grew through the wall of their pot: turned up about their base until they clear its rim
function overRim(M, [x, y, z], inner) {
	const inWall = (p) => p.y < y && Math.hypot(p.x - x, p.z - z) > inner;
	for (const P of M.pieces()) {
		if (!P.some((i) => inWall(M.at(i, v)))) continue;
		const from = P.map((i) => M.at(i)), base = from.reduce((a, b) => (Math.hypot(b.x - x, b.z - z) < Math.hypot(a.x - x, a.z - z) ? b : a)), out = new THREE.Vector3(); for (const p of from) out.add(p); out.divideScalar(from.length).sub(base).setY(0).normalize();
		const axis = new THREE.Vector3(-out.z, 0, out.x); for (let a = 0.05; a < 1.5; a += 0.05) { const to = from.map((p) => p.clone().sub(base).applyAxisAngle(axis, a).add(base)); if (to.some(inWall) && a < 1.45) continue; P.forEach((i, k) => M.put(i, to[k])); break; }
	}
}

const PIECES = { // mesh: [a piece's lowest corner, how it moves]
	prop_shelf_dressing_merged_MAT_atlas_2: [
		[[1.8822, 1.7199, -0.5777], [-1.2, 0.46, 0]], [[1.8869, 1.7801, -0.573], [-1.2, 0.46, 0]], // the small plant's shelf was never built: it hung in the air beside the hood
		...[[0.3766, 1.7199, -0.5936], [0.3809, 1.732, -0.5889], [0.3853, 1.744, -0.5846]].map((p) => [p, [0.016, 0, -0.045]]), // blue bowls, off the sugar jar
	],
	prop_rainwear_merged_MAT_atlas_2: [[-2.2367, 0.0587, -0.6182], [-2.24, 0.672, -0.6215], [-2.1598, -0.0005, -0.5442]].map((p) => [p, [0, 0, -0.0315]]), // the umbrella leant on nothing
	prop_crock_merged_MAT_atlas_2: [[[-0.3608, 0.932, -0.6071], [0, -0.0028, 0]]], // a spoon above the crock's floor
	prop_garlic_merged_FOOD_atlas_6: [[[-0.1444, 0.9245, -0.2611], [0, -0.0045, 0]]], // a clove above the counter
	prop_mug_merged_MAT_atlas_2: [[[0.1636, 0.9601, -0.3152], [-0.0032, 0, -0.0019]]], // the tea bag's tag, off the mug
	// two of the fridge's cards lay across the gap between its doors and behind the handles
	fridge_dressing_door_l_merged_MAT_atlas_ds: [[[2.4198, 1.5698, 0.0815], [-0.1, 0.045, 0]]], fridge_dressing_door_l_merged_MAT_atlas_2: [[[2.4559, 1.6419, 0.0815], [-0.1, 0.045, 0]]],
	fridge_dressing_door_r_merged_MAT_atlas_ds: [[[2.4901, 1.3024, 0.0814], [0.1, 0, 0]]], fridge_dressing_door_r_merged_MAT_atlas_2: [[[2.5828, 1.3847, 0.0813], [0.1, 0, 0]]],
	prop_dish_rack_merged_MAT_atlas_2: [[[-1.1597, 0.9327, -0.3797], null]], // the plates' blue rims, flat in the tray: gone
};

export function settleProps(props) {
	const get = (name) => { const o = props.getObjectByName(name); return o?.isMesh && o.geometry.index ? open(o) : null; };
	// the fridge's magnets and cards hung 2 m to the right of it, outside the room: the offset of the whole was in its halves too
	const cards = props.getObjectByName("prop_fridge_dressing"); for (const side of "lr") cards?.getObjectByName("fridge_dressing_door_" + side)?.position.sub(cards.position);
	props.updateMatrixWorld(true);
	for (const [name, list] of Object.entries(PIECES)) {
		const M = get(name); if (!M) continue;
		for (const [low, by] of list) {
			const P = M.pieces().find((P) => M.low(P).distanceTo(V(low)) < 1e-3); if (!P) { console.warn(`settle: no piece at ${low} in ${name}`); continue; }
			const p0 = M.at(P[0], new THREE.Vector3()); for (const i of P) M.put(i, by ? M.at(i, v).add(V(by)) : p0);
			if (/mug/.test(name)) { const a = M.mesh.geometry.attributes.normal; for (const i of P) a.setXYZ(i, -a.getX(i), -a.getY(i), -a.getZ(i)); a.needsUpdate = true; } // (and it was lit from behind)
		}
		// the hoops of the dish rack stood on nothing: two wires across under them
		M.close(/dish_rack/.test(name) ? tubes([-0.345, -0.255].map((z) => [V([-1.19, 0.9425, z]), V([-0.97, 0.9425, z])]), 0.0013, M.pieces().find((P) => M.low(P).distanceTo(V([-1.1761, 0.942, -0.3462])) < 1e-3)?.[0] ?? 0) : null);
	}
	// the tomato whose skin comes off: skin, its pale inside and the flesh under it were as good as in one place, and showed through each other in patches
	for (const [name, by] of [["tom_peeling_skin", 0.0014], ["tom_peeling_skin_inner", 0], ["tom_peeling_flesh", -0.0012]]) {
		const M = get(name), N = M?.mesh.geometry.attributes.normal; if (!N || !by) continue; const q = M.mesh.getWorldQuaternion(new THREE.Quaternion());
		for (let i = 0; i < M.n; i++) M.put(i, M.at(i, v).addScaledVector(w.fromBufferAttribute(N, i).applyQuaternion(q).normalize(), by));
		M.close();
	}
	const plant = get("prop_shelf_dressing_merged_FOOD_atlas_ds_21"), basil = get("prop_basil_merged_FOOD_atlas_ds_8"), stems = get("prop_basil_merged_FOOD_atlas_9"), all = (M) => Array.from({ length: M.n }, (_, i) => M.at(i));
	if (plant) { const own = new Map(plant.pieces().map((P) => [P, P.map((i) => plant.at(i))])); stalks(plant, (P) => [...own].flatMap(([Q, L]) => (Q === P ? [] : L))); plant.close(); }
	if (basil && stems) { const L = all(stems); stalks(basil, () => L); overRim(basil, [-1.15, 1.1065, -0.728], 0.052); basil.close(); }
	const pothos = get("prop_shelf_dressing_merged_FOOD_atlas_ds_8");
	if (pothos) { // its vines got lost on the way to the .glb (props_dress.py: pothos): their leaves hung in the air. [direction x, z, length]
		const vines = [[0.5418, 0.8405, 0.2113], [0.4256, 0.9049, 0.2025], [0.0769, 0.997, 0.2023], [-0.0732, 0.9973, 0.2385], [-0.4273, 0.9041, 0.2583]].map(([x, z, len], n) => Array.from({ length: 57 }, (_, k) => {
			const t = Math.max(0, k - 1) / 59, reach = 0.16 / z, hang = Math.max(0, t - 0.15) / 0.85, out = t < 0.15 ? (reach * t) / 0.15 : reach + 0.03 * hang;
			return new THREE.Vector3(0.28 + x * out + (hang && 0.02 * Math.sin(hang * 5 + n)), 1.802 + (hang ? -len * hang ** 1.2 : 0.01 * Math.sin((t / 0.15) * Math.PI)), -0.53 + z * out);
		}));
		const L = [...vines.flat(), ...Array.from({ length: 16 }, (_, k) => new THREE.Vector3(0.28 + 0.011 * Math.cos(k * 0.3927), 1.8005, -0.53 + 0.011 * Math.sin(k * 0.3927)))]; stalks(pothos, () => L); pothos.close(tubes(vines.map((P) => P.filter((_, k) => k < 12 ? k % 3 === 1 : k % 4 === 0)), 0.0016, pothos.pieces()[0][0], 3));
	}
}

// ---- the room itself: called once the kitchen is loaded
export function settleKitchen(kitchen) {
	const each = (name, f) => {
		const o = kitchen.getObjectByName(name); if (!o?.isMesh) return; // (kitchen.glb itself has other names)
		const a = o.geometry.attributes.position, inv = o.matrixWorld.clone().invert(), moved = []; let out = false;
		for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i).applyMatrix4(o.matrixWorld); if (f(v)) { v.applyMatrix4(inv); moved.push(i, v.x, v.y, v.z); out ||= Math.max(Math.abs(v.x), Math.abs(v.y), Math.abs(v.z)) > 1; } }
		if (!moved.length) return console.warn("settle: nothing to do in " + name);
		if (a.normalized && out) { const xyz = new Float32Array(a.count * 3); for (let i = 0; i < a.count; i++) v.fromBufferAttribute(a, i).toArray(xyz, i * 3); for (let k = 0; k < moved.length; k += 4) xyz.set(moved.slice(k + 1, k + 4), moved[k] * 3); store(o, xyz); } else { for (let k = 0; k < moved.length; k += 4) a.setXYZ(moved[k], moved[k + 1], moved[k + 2], moved[k + 3]); a.needsUpdate = true; }
	};
	kitchen.updateMatrixWorld(true);
	// thin sheets were stored in 1 mm steps, so that their backs (baked black) lie in or before their faces: no backs there
	const noBacks = (name, box, toward) => {
		const o = kitchen.getObjectByName(name), g = o?.isMesh && o.geometry, I = g?.index, a = g?.attributes.position, c = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], n = new THREE.Vector3(); if (!I) return;
		for (let t = 0; t < I.count; t += 3) {
			if (!c.every((p, k) => box.containsPoint(p.fromBufferAttribute(a, I.getX(t + k)).applyMatrix4(o.matrixWorld)))) continue;
			n.subVectors(c[1], c[0]).cross(w.subVectors(c[2], c[0])); if (n.dot(toward(c[0], w)) < 0) { I.setX(t + 1, I.getX(t)); I.setX(t + 2, I.getX(t)); }
		}
		I.needsUpdate = true;
	};
	noBacks("kitchen_counter", new THREE.Box3(V([-1.87, 0.64, -0.53]), V([-1.295, 0.884, -0.09])), (p, to) => (Math.hypot(p.x + 1.58, p.z + 0.41) < 0.06 && p.y < 0.68 ? to.set(0, 0, 0) : to.set(-1.58, 0.8, -0.31).sub(p))); // the sink, but for its drain
	noBacks("kitchen_cabinets", new THREE.Box3(V([1.61, 1.79, -0.1605]), V([1.74, 1.817, -0.1599])), (p, to) => to.set(0, 0, 1)); // the hood's buttons
	// the posts of the eight drawer pulls ended 10 mm in front of the drawers
	each("kitchen_cabinets", (p) => p.z > -0.0205 && p.z < -0.019 && p.x > -1.04 && p.x < 0.91 && [0.795, 0.583, 0.278].some((y) => Math.abs(p.y - y) < 0.009) && (p.z = -0.0299));
	// the pendant lamps: the cap on the cord is as wide as the hole in the shade
	each("kitchen_room", (p) => { if (Math.abs(p.y - 2.0491) > 6e-4) return false; const x = p.x > 0 ? 0.5506 : -0.5495, r = Math.hypot(p.x - x, p.z + 0.3); if (r > 0.0318) return false; p.x = x + ((p.x - x) / r) * 0.0362; p.z = -0.3 + ((p.z + 0.3) / r) * 0.0362; return true; });
	// the board over the window lay in one plane with the reveal behind it
	each("kitchen_wall", (p) => Math.abs(p.y - 2.8371) < 3e-4 && p.z > -0.662 && p.z < -0.647 && (p.x < -2.09 || p.x > 0.34) && !!(p.y -= 6e-4));
	// the beads round the window panes lay in one plane with the bars beside them: 0.6 mm into the bars
	const edge = (x, lows, highs) => (lows.some((e) => Math.abs(x - e) < 6e-4) ? -6e-4 : highs.some((e) => Math.abs(x - e) < 6e-4) ? 6e-4 : 0);
	each("kitchen_wall", (p) => {
		if (p.z < -0.867 || p.z > -0.8548) return false;
		const dx = edge(p.x, [-1.8505, -1.6215, -1.376, -1.3415, -1.1287, -0.8638, -0.6169, -0.3519, -0.1226], [-1.6271, -1.3981, -1.1342, -0.9204, -0.8859, -0.621, -0.374, -0.1281, 0.0995]), dy = edge(p.y, [1.0627, 1.0972, 1.6228, 2.1059, 2.4771], [1.6173, 2.059, 2.0935, 2.4729, 2.7999]);
		p.x += dx; p.y += dy; return dx || dy;
	});
	each("kitchen_emissive_3", (p) => p.y > 2.0293 && p.y < 2.03 && Math.hypot(Math.abs(p.x - 5e-4) - 0.55, p.z + 0.3) < 0.02 && (p.y = 2.0505)); // and their bulbs, by the neck, sit in it
}
