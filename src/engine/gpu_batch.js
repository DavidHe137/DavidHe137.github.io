// §25a draw-call lever for the lean path: every eligible non-skinned mesh is drawn through one THREE.BatchedMesh per
// (material, attribute layout). Statics, props AND the director's moving objects share a batch; each frame the
// instance matrices / visibility are mirrored from the source meshes, which stay in the scene graph (the director,
// props code and picking keep working on them) but move to a layer no camera renders (HIDDEN_LAYER).
//
//   const b = gpuBatch(scene, { minPerBatch: 2, exclude: (o) => bool });
//   b.update();  // once per frame, after the director / props updates and scene.updateMatrixWorld()
//   b.stats      // { batches, instances, sources }
//
// Not batched: skinned/instanced/batched meshes, morph targets, multi-material or grouped geometry, transparent or
// alpha-tested materials, shader materials, non-default layers (the glass), custom onBeforeRender, and `exclude`.
// A batch casts shadows if any of its sources does (a shadow costs one draw per batch, not per object).
import * as THREE from "three";

export const HIDDEN_LAYER = 30; // (not 31: 1 << 31 is negative in JS while three stores layer masks unsigned)
const _m = new THREE.Matrix4();
function unbatchedClone(recursive) {
	const c = Object.getPrototypeOf(this).clone.call(this, recursive);
	c.layers.set(0);
	delete c.clone;
	return c;
}

function layoutKey(g) {
	const parts = [];
	for (const name of Object.keys(g.attributes).sort()) {
		const a = g.attributes[name];
		const arr = a.isInterleavedBufferAttribute ? a.data.array : a.array;
		parts.push(`${name}:${a.itemSize}:${a.normalized ? 1 : 0}:${arr.constructor.name}`);
	}
	return parts.join("|") + (g.index ? "|idx" : "|noidx");
}
// BatchedMesh copies attribute arrays directly: de-interleave (same array type, same normalisation)
function plainGeometry(g) {
	let out = null;
	for (const [name, a] of Object.entries(g.attributes)) {
		if (!a.isInterleavedBufferAttribute) continue;
		out ||= g.clone();
		const arr = new a.data.array.constructor(a.count * a.itemSize);
		// raw stored values (getComponent would denormalise a normalised Int16 to -1..1 and truncate it to 0 here)
		const src = a.data.array, stride = a.data.stride, off = a.offset;
		for (let i = 0; i < a.count; i++) for (let c = 0; c < a.itemSize; c++) arr[i * a.itemSize + c] = src[i * stride + off + c];
		out.setAttribute(name, new THREE.BufferAttribute(arr, a.itemSize, a.normalized));
	}
	return out || g;
}
function eligible(o, exclude) {
	if (!o.isMesh || o.isSkinnedMesh || o.isInstancedMesh || o.isBatchedMesh) return false;
	const m = o.material, g = o.geometry;
	if (!m || Array.isArray(m) || !g?.attributes?.position || g.morphAttributes?.position || (g.groups?.length > 1)) return false;
	if (m.transparent || m.alphaTest > 0 || m.isShaderMaterial || m.isRawShaderMaterial || m.visible === false) return false;
	if (!(m.isMeshBasicMaterial || m.isMeshLambertMaterial || m.isMeshStandardMaterial || m.isMeshPhongMaterial)) return false;
	if (o.layers.mask !== 1 || o.onBeforeRender !== THREE.Object3D.prototype.onBeforeRender || o.renderOrder !== 0) return false;
	if (o.userData.noBatch || o.userData.batched) return false; // batchStatic's hidden sources: its merged mesh is batched instead
	if (exclude?.(o)) return false;
	return true;
}
// visible = the mesh and every ancestor visible, still in the scene
function effVisible(o, scene) {
	for (let p = o; p; p = p.parent) { if (!p.visible) return false; if (p === scene) return true; }
	return false;
}

export function gpuBatch(scene, { minPerBatch = 2, exclude = null, maxGroupSize = 1024 } = {}) {
	scene.updateMatrixWorld(true);
	const groups = new Map();
	scene.traverse((o) => {
		if (!eligible(o, exclude)) return;
		const key = o.material.uuid + "#" + layoutKey(o.geometry);
		let G = groups.get(key);
		if (!G) groups.set(key, (G = { material: o.material, list: [] }));
		G.list.push(o);
	});
	const batches = [];
	const host = new THREE.Group();
	host.name = "gpu_batches";
	let sources = 0;
	for (const G of groups.values()) {
		if (G.list.length < minPerBatch) continue;
		for (let s = 0; s < G.list.length; s += maxGroupSize) {
			const list = G.list.slice(s, s + maxGroupSize);
			const geoms = new Map(); // shared geometry (eggs, tomatoes) is stored once
			let verts = 0, idx = 0;
			for (const o of list) if (!geoms.has(o.geometry)) { const g = plainGeometry(o.geometry); geoms.set(o.geometry, { g, id: -1 }); verts += g.attributes.position.count; idx += g.index ? g.index.count : 0; }
			const bm = new THREE.BatchedMesh(list.length, verts, Math.max(idx, 1), G.material);
			bm.name = `BATCH_${G.material.name || "mat"}_${batches.length}`;
			bm.userData.gpuBatch = true;
			bm.frustumCulled = false;
			bm.perObjectFrustumCulled = new URLSearchParams(location.search).get("bmcull") === "1";
			bm.sortObjects = new URLSearchParams(location.search).get("bmsort") === "1";
			bm.castShadow = list.some((o) => o.castShadow);
			bm.receiveShadow = list.some((o) => o.receiveShadow);
			for (const e of geoms.values()) e.id = bm.addGeometry(e.g);
			const inst = [];
			for (const o of list) {
				const id = bm.addInstance(geoms.get(o.geometry).id);
				bm.setMatrixAt(id, o.matrixWorld);
				bm.setVisibleAt(id, effVisible(o, scene));
				inst.push([o, id, o.matrixWorld.clone(), true]);
				o.layers.set(HIDDEN_LAYER); // no camera (main, shadow, glass) renders it; it stays in the graph
				// non-enumerable: Object3D.copy JSON-clones userData, and bm.userData.inst points back at o (circular)
				Object.defineProperty(o.userData, "gpuBatched", { value: bm, enumerable: false, configurable: true, writable: true });
				// a clone made later (director state visuals, props slices) is not in any batch: give it the default
				// layer so it renders itself instead of copying the hidden one
				if (!Object.prototype.hasOwnProperty.call(o, "clone")) o.clone = unbatchedClone;
			}
			bm.userData.inst = inst;
			host.add(bm);
			batches.push(bm);
			sources += list.length;
		}
	}
	scene.add(host);
	const stats = { batches: batches.length, sources, groups: groups.size };
	// A ball round what a batch shows: three.js passes it by when none of it is in the picture (on a phone held upright that is
	// every third one). With a margin: the contact passes move things aside by up to 7 cm in the vertex shader.
	const ball = new THREE.Sphere(), MARGIN = 0.08; let frame = 0;
	const bound = (bm) => {
		const B = (bm.boundingSphere ||= new THREE.Sphere()).makeEmpty();
		for (const [o, , m, vis] of bm.userData.inst) { if (!vis) continue; const g = o.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); B.union(ball.copy(g.boundingSphere).applyMatrix4(m)); }
		if (B.isEmpty()) B.set(ball.center.set(0, -1e4, 0), 0); else B.radius += MARGIN;
	};
	return {
		stats, batches,
		update() {
			if (++frame === 4) for (const bm of batches) bm.frustumCulled = true; // (everything is drawn once first, so that nothing has to be sent to the GPU when the view turns)
			for (const bm of batches) {
				let changed = !bm.boundingSphere;
				for (const it of bm.userData.inst) {
					const [o, id, last] = it;
					// a source whose material was swapped (props cooking states) leaves the batch for good: draw it itself
					if (it[4]) continue;
					if (o.material !== bm.material) { it[4] = true; o.layers.set(0); bm.setVisibleAt(id, false); it[3] = false; changed = true; continue; }
					const vis = effVisible(o, scene) && o.layers.mask === 1 << HIDDEN_LAYER;
					if (vis !== it[3]) { bm.setVisibleAt(id, vis); it[3] = vis; changed = true; }
					if (vis && (!last.equals(o.matrixWorld) || !it[5])) { last.copy(o.matrixWorld); bm.setMatrixAt(id, _m.copy(o.matrixWorld)); it[5] = changed = true; }
				}
				if (changed) bound(bm);
			}
		},
		dispose() {
			for (const bm of batches) { for (const [o] of bm.userData.inst) { o.layers.set(0); delete o.userData.gpuBatched; if (o.clone === unbatchedClone) delete o.clone; } bm.dispose(); }
			host.removeFromParent();
		},
	};
}
