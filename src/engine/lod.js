// Screen-size rat LOD + culling (SPEC §17). Owned by the engine perf unit. main.js: furLod.add(rat) per rat,
// furLod.update(camera, viewportH) once per frame before rendering → stats.
//
// 1) Culling. Rats are SkinnedMeshes and the character track sets frustumCulled=false (a skinned mesh's
//    bind-pose bounds are wrong once it animates). We give every rat mesh a hand-made bounding sphere each
//    frame, centred on the rat's root bone, and turn frustumCulled back on. three then culls it per pass:
//    against the main camera AND against each shadow camera, so off-light rats skip that shadow map too.
// 2) Mesh LOD. The low-poly character exposes rat.setLOD(0|1|2) (a draw range: 0 hero = all parts,
//    1 mid = no mouth interior, 2 far = no whiskers). We pick it from the rat's projected height in pixels,
//    with hysteresis so it doesn't flicker at a threshold.
// 3) Fur LOD (fur look only). Shell fur is an InstancedBufferGeometry whose instance index is the shell
//    (src/characters/fur.js), so set geometry.instanceCount and the uShells uniform together and the fur
//    keeps its length with fewer, coarser shells. Off-screen rats drop their fur; a global triangle budget
//    scales every rat down if needed.
// 4) Tiny rats (< tier.ratShadowPx tall on screen) stop casting shadows: their shadow is a few pixels.
// Tunables live in TIERS (src/engine/quality.js): ratLodPx [hero, mid], ratMaxLod, ratShadowPx, furBudget.
import * as THREE from "three";

const _s = new THREE.Sphere(), _f = new THREE.Frustum(), _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _inv = new THREE.Matrix4();
const R_WORLD = 0.17; // culling radius (m at rat scale 1): covers nose to tail tip, reared, and a held prop
const H_WORLD = 0.11; // "height" used for screen size: between all-fours (0.075) and reared (0.136)

export class FurLOD {
	constructor(quality) {
		this.q = quality;
		this.rats = [];
		this.budget = quality.furBudget ?? { high: 3.0e6, medium: 1.4e6, low: 0.6e6 }[quality.name] ?? 2e6; // fur triangles per frame
		this.minPx = 22; // below this screen height (px), no fur
		this.lodPx = quality.ratLodPx ?? [110, 40]; // >= [0] hero, >= [1] mid, else far
		this.maxLod = quality.ratMaxLod ?? 2; // finest allowed LOD index (low tier: never hero)
		this.shadowPx = quality.ratShadowPx ?? 0;
		this.cull = quality.ratCull !== false;
	}
	add(rat) {
		const shells = [], meshes = [];
		rat.object.traverse((o) => {
			const U = o.material?.userData?.uniforms;
			if (o.isMesh && U?.uShells && o.geometry?.isInstancedBufferGeometry) shells.push({ mesh: o, U, max: U.uShells.value, faces: (o.geometry.index?.count ?? 0) / 3 });
			else if (o.isMesh) meshes.push(o);
		});
		// shadows: only the body casts (eyes, teeth, whiskers, accessories add draw calls, not visible shadow)
		let body = null, nv = 0;
		for (const o of meshes) { const v = o.geometry.attributes.position?.count || 0; if (v > nv) { nv = v; body = o; } }
		for (const o of meshes) if (o !== body) o.castShadow = false;
		const r = { rat, shells, meshes, body, bodyCasts: !!body?.castShadow, root: rat.root || null, lod: -1, scale: rat.object.scale.y || 1 };
		if (this.cull) for (const o of meshes) { o.frustumCulled = true; o.boundingSphere = new THREE.Sphere(); }
		this.rats.push(r);
	}
	update(camera, viewportH) {
		if (!this.rats.length) return null;
		_m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
		_f.setFromProjectionMatrix(_m);
		const k = viewportH / (2 * Math.tan(THREE.MathUtils.degToRad(camera.getEffectiveFOV()) / 2));
		let want = 0, onScreen = 0;
		const lodCount = [0, 0, 0];
		for (const r of this.rats) {
			const obj = r.rat.object;
			// the director moves rat.object, but rope/climb rigs can move the root bone: centre on the root bone
			if (r.root) r.root.getWorldPosition(_p); else obj.getWorldPosition(_p);
			const sc = obj.scale.y || 1;
			_p.y += 0.05 * sc;
			_s.set(_p, R_WORLD * sc);
			const vis = obj.visible && _f.intersectsSphere(_s);
			const px = vis ? ((H_WORLD * sc) / Math.max(0.05, _s.center.distanceTo(camera.position))) * k : 0;
			r.px = px;
			if (vis) onScreen++;
			// per-pass culling: the sphere, in each mesh's local space
			if (this.cull) for (const o of r.meshes) {
				_inv.copy(o.matrixWorld).invert();
				o.boundingSphere.center.copy(_s.center).applyMatrix4(_inv);
				o.boundingSphere.radius = _s.radius / Math.max(1e-6, o.matrixWorld.getMaxScaleOnAxis());
			}
			// mesh LOD with 15% hysteresis around the thresholds
			// brigade.js owns mesh LOD selection when it drives screenLOD (per-tier data in brigade.json)
			if (r.rat.setLOD && !r.rat.lodOwner) {
				const [hp, mp] = this.lodPx, cur = r.lod;
				const h = (t, lvl) => t * (cur > lvl ? 1.15 : cur === lvl ? 0.87 : 1); // harder to go finer, easier to stay
				let l = px >= h(hp, 0) ? 0 : px >= h(mp, 1) ? 1 : 2;
				l = Math.max(l, 2 - this.maxLod);
				if (l !== cur) { r.rat.setLOD(l); r.lod = l; }
				lodCount[l]++;
			}
			if (r.body && r.bodyCasts) r.body.castShadow = px === 0 || px >= this.shadowPx; // off-screen rats still cast into view
			// fur shells ∝ screen size: full shells at ~260 px tall
			r.frac = px < this.minPx ? 0 : Math.min(1, Math.max(0.2, px / 260));
			for (const s of r.shells) want += s.faces * Math.round(s.max * r.frac);
		}
		const scale = want > this.budget ? this.budget / want : 1;
		let tris = 0;
		for (const r of this.rats) for (const s of r.shells) {
			const n = r.frac === 0 ? 0 : Math.max(4, Math.round(s.max * r.frac * scale));
			s.mesh.visible = n > 0;
			if (n > 0 && s.mesh.geometry.instanceCount !== n) { s.mesh.geometry.instanceCount = n; s.U.uShells.value = n; }
			tris += s.faces * n;
		}
		return { furTris: Math.round(tris), budgetScale: +scale.toFixed(2), ratsOnScreen: onScreen, ratLod: lodCount.join("/") };
	}
}
