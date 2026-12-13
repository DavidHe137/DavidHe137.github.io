// Screen-size fur LOD (SPEC §17). Shell fur is an InstancedBufferGeometry whose instance index is the shell
// (src/characters/fur.js), so LOD is free: set geometry.instanceCount and the uShells uniform together and
// the fur keeps its length with fewer, coarser shells. Off-screen rats drop their fur entirely; the body
// stays so its shadow and silhouette remain. A global triangle budget scales every rat down if needed.
import * as THREE from "three";

const _s = new THREE.Sphere(), _f = new THREE.Frustum(), _m = new THREE.Matrix4(), _p = new THREE.Vector3();

export class FurLOD {
	constructor(quality) {
		this.rats = [];
		this.budget = { high: 3.0e6, medium: 1.4e6, low: 0.6e6 }[quality.name] ?? 2e6; // fur triangles per frame
		this.minPx = 22; // below this screen height (px), no fur
	}
	add(rat) {
		const shells = [];
		rat.object.traverse((o) => {
			const U = o.material?.userData?.uniforms;
			if (o.isMesh && U?.uShells && o.geometry?.isInstancedBufferGeometry) shells.push({ mesh: o, U, max: U.uShells.value, faces: (o.geometry.index?.count ?? 0) / 3 });
		});
		// shadows: only the body casts (eyes, teeth, whiskers, accessories add draw calls, not visible shadow)
		let body = null, nv = 0;
		rat.object.traverse((o) => { if (o.isMesh && !o.geometry?.isInstancedBufferGeometry) { const v = o.geometry.attributes.position?.count || 0; if (v > nv) { nv = v; body = o; } } });
		rat.object.traverse((o) => { if (o.isMesh && o !== body) o.castShadow = false; });
		if (shells.length) this.rats.push({ rat, shells, height: 0.17 * (rat.object.scale.y || 1) });
	}
	update(camera, viewportH) {
		if (!this.rats.length) return null;
		_m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
		_f.setFromProjectionMatrix(_m);
		const k = viewportH / (2 * Math.tan(THREE.MathUtils.degToRad(camera.getEffectiveFOV()) / 2));
		let want = 0;
		for (const r of this.rats) {
			r.rat.object.getWorldPosition(_p);
			_s.set(_p.setY(_p.y + r.height * 0.5), r.height * 0.9);
			const vis = _f.intersectsSphere(_s);
			const px = vis ? (r.height / Math.max(0.05, _s.center.distanceTo(camera.position))) * k : 0;
			r.px = px;
			// shells ∝ screen size: full shells at ~260 px tall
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
		return { furTris: Math.round(tris), budgetScale: +scale.toFixed(2) };
	}
}
