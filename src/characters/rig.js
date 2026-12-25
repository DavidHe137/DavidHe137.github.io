// Runtime rig layer for the rat brigade (animation track, SPEC §9).
//
//   import { createRig, retargetClips, readAnimMeta } from "./rig.js";
//   const meta = readAnimMeta(animsGltf);                       // userData.anim_meta of rat_anims.glb
//   const clips = retargetClips(animsGltf.animations, animsGltf.scene, ratRoot); // no-op if rests match
//   const rig = createRig(ratRoot, { clips, meta, quality, seed, ground: (x, z) => 0.92 });
//   rig.play("stir", { fade: 0.35 });        // crossfade to a looping clip
//   rig.play("carry_stumble", { fade: 0.15, once: true, then: "carry_walk" });
//   rig.setLayer("idle_breathe", 0.6);      // additive layer weight (made additive vs. its first frame)
//   rig.lookAt(worldVec3 | null);           // head/eyes with lag, saccades, blink on big shifts
//   rig.setHandTarget("L", worldVec3 | null, weight);  // arm IK on top of the clip (shared loads)
//   rig.update(dt);                         // after moving the rat root; advances mixer + secondary
//   rig.reset();                            // clear springs/locks (call before a deterministic re-sim)
//   rig.clipTime() / rig.current            // main clip time and name (director reads events off this)
//
// What happens in update(), in order, all on top of the sampled clip pose:
//   1. mixer (crossfades + additive layers)             5. look-at: chest/neck/head share, lagged
//   2. breathing (irregular inhale/exhale) + belly       6. eyes: lead the head, micro-saccades
//      jiggle from hips acceleration                     7. blinks / face shape keys from clip curves
//   3. foot IK: clip contact → plant on the real         8. tail: verlet chain pulled toward the clip
//      surface height, lock XZ in the world while            pose, gravity, drag, collides with ground
//      planted, two-bone IK thigh/shin                    9. ear + whisker springs driven by head accel
//   4. hand IK targets (optional)
import * as THREE from "three";

const V = () => new THREE.Vector3();
const Q = () => new THREE.Quaternion();
const _v1 = V(), _v2 = V(), _v3 = V(), _v4 = V(), _q1 = Q(), _q2 = Q(), _q3 = Q(), _m1 = new THREE.Matrix4();
const UP = new THREE.Vector3(0, 1, 0);

export const boneKey = (n) => n.replace(/[\[\]\.:\/]/g, "").replace(/\s/g, "_");

export function readAnimMeta(gltf) {
	let meta = {};
	// rat_anims.glb carries 'anim_meta'; rat_dances.glb (dance track) carries 'dance_meta'. Both merge.
	gltf.scene.traverse((o) => {
		for (const k of ["anim_meta", "dance_meta"]) {
			const v = o.userData?.[k];
			if (v) Object.assign(meta, typeof v === "string" ? JSON.parse(v) : v);
		}
	});
	return meta;
}

// deterministic PRNG
export function rng(seed = 1) {
	let s = seed >>> 0 || 1;
	return () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return ((s >>> 0) % 1e9) / 1e9; };
}

// where a node is, read off its world matrix as it stands: during update() every change is followed by updateMatrixWorld,
// and Object3D.getWorldPosition() recomputes the whole chain up to the scene each time (a third of the frame's CPU time)
const _wp = new THREE.Vector3(), _ws = new THREE.Vector3();
const wpos = (n, v) => v.setFromMatrixPosition(n.matrixWorld), wquat = (n, q) => { n.matrixWorld.decompose(_wp, q, _ws); return q; };

// rotate a bone by a world-space rotation q (pivot at the bone origin)
const _rwP = new THREE.Quaternion(), _rwL = new THREE.Quaternion();
export function rotateWorld(bone, q) {
	wquat(bone.parent, _rwP);
	_rwL.copy(_rwP).invert().multiply(q).multiply(_rwP); // parent-local version of q
	bone.quaternion.premultiply(_rwL);
	bone.updateMatrixWorld(true);
}

// ---------------------------------------------------------------------------------
// Retargeting: clips authored on the proxy skeleton -> any T-pose skeleton with the same
// bone names. Rotations transfer as armature-space deltas over rest (roll independent),
// hips translation scales by hip height.
// ---------------------------------------------------------------------------------
export function retargetClips(clips, srcScene, dstRoot, opts) {
	const g = retargetSteps(clips, srcScene, dstRoot, opts);
	let r;
	while (!(r = g.next()).done);
	return r.value;
}
// Load perf (engine boot): the same computation with `await yieldFn()` after every clip, so a long uncached retarget
// (114 clips, ~0.4 s) does not freeze the page. Fills the same cache: a later retargetClips() with the same inputs
// returns this result. The source skeleton must not be touched by anyone else until it resolves.
export async function retargetClipsAsync(clips, srcScene, dstRoot, yieldFn, opts) {
	const g = retargetSteps(clips, srcScene, dstRoot, opts);
	let r;
	while (!(r = g.next()).done) if (yieldFn) await yieldFn();
	return r.value;
}
function* retargetSteps(clips, srcScene, dstRoot, { force = false } = {}) {
	const find = (root, n) => root.getObjectByName(n);
	const names = new Set();
	for (const c of clips) for (const t of c.tracks) names.add(t.name.split(".")[0]);
	// armature-space rest transforms for both skeletons
	const srcArm = find(srcScene, "hips")?.parent?.parent || srcScene;
	const dstHips = find(dstRoot, "hips");
	if (!dstHips) return clips;
	const dstArm = dstHips.parent.parent; // hips <- root <- armature node
	const restOf = (arm) => {
		arm.updateMatrixWorld(true);
		const inv = _m1.copy(arm.matrixWorld).invert().clone();
		const map = {};
		arm.traverse((o) => { if (o !== arm) { const m = inv.clone().multiply(o.matrixWorld); const p = V(), q = Q(), s = V(); m.decompose(p, q, s); map[o.name] = { p, q, o }; } });
		return map;
	};
	const S = restOf(srcArm), D = restOf(dstArm);
	// perf: the result depends only on (clips, source rest, destination rest). 25 rats share a handful of
	// skeleton rests, so cache by a rounded signature of the destination rest (load: ~9 s -> well under 1 s)
	const r5 = (x) => Math.round(x * 1e5);
	const sig = (force ? "F|" : "") + Object.keys(D).sort().map((n) => { const { p, q } = D[n]; return `${n}:${r5(p.x)},${r5(p.y)},${r5(p.z)},${r5(q.x)},${r5(q.y)},${r5(q.z)},${r5(q.w)}`; }).join("|");
	let perClips = _retargetCache.get(clips);
	if (!perClips) _retargetCache.set(clips, (perClips = new Map()));
	const hit = perClips.get(sig);
	if (hit && hit.src === srcScene) return hit.out;
	const result = yield* retargetUncached(clips, srcScene, srcArm, S, D, names, force);
	perClips.set(sig, { src: srcScene, out: result });
	return result;
}
const _retargetCache = new WeakMap();
function* retargetUncached(clips, srcScene, srcArm, S, D, names, force) {
	let same = !force;
	// raw clips are only safe when every animated bone AND its parent have the same LOCAL rest
	// (an unanimated root carrying the Y-up correction on one rig but not the other broke this)
	const localSame = (a, b) => a && b && a.quaternion.angleTo(b.quaternion) < 1e-3 && a.position.distanceTo(b.position) < 1e-4;
	for (const n of names) {
		if (!S[n] || !D[n] || S[n].q.angleTo(D[n].q) > 1e-3 || S[n].p.distanceTo(D[n].p) > 1e-4) { same = false; break; }
		const ps = S[n].o.parent, pd = D[n].o.parent;
		if (!localSame(S[n].o, D[n].o) || (ps !== srcArm && !localSame(ps, pd))) { same = false; break; }
	}
	if (same) return clips;
	const hipScale = D.hips && S.hips ? D.hips.p.y / S.hips.p.y : 1;
	// order bones parent-first
	const order = [];
	srcArm.traverse((o) => { if (o !== srcArm && names.has(o.name) && D[o.name]) order.push(o.name); });
	// perf (load): per bone, its armature-space rotation this sample (reused) and where its parent's comes from:
	// the parent's animated rotation when the parent is in `order` (parent-first, so already computed this sample),
	// else the parent's rest, else identity. Same operations, in the same order, as the allocating version.
	const inOrder = new Set(order);
	const W = {}, PQ = {};
	for (const n of order) W[n] = Q();
	for (const n of order) { const pn = D[n].o.parent.name; PQ[n] = inOrder.has(pn) ? W[pn] : D[pn]?.q || Q(); }
	const _mm = new THREE.Matrix4(), _p = V(), _q = Q(), _s = V(), _inv = Q(), _pqi = Q(), _loc = Q();
	const mixer = new THREE.AnimationMixer(srcArm);
	const out = [];
	const saved = {};
	srcArm.traverse((o) => (saved[o.name] = [o.position.clone(), o.quaternion.clone()]));
	for (const clip of clips) {
		// sample on the UNION of every track's key times (track 0 alone was sparse for most resampled clips: coarse,
		// up to 176 deg off), and play once + clamp so the key at t = duration is not wrapped to frame 0
		const all = [];
		for (const tr of clip.tracks) for (const t of tr.times) all.push(t);
		all.sort((a, b) => a - b);
		const times = [];
		for (const t of all) if (!times.length || t - times[times.length - 1] > 1e-4) times.push(t);
		const nt = times.length;
		const tracks = {};
		for (const n of order) tracks[n] = { q: new Float32Array(nt * 4), p: n === "hips" ? new Float32Array(nt * 3) : null };
		const act = mixer.clipAction(clip);
		act.setLoop(THREE.LoopOnce, 1);
		act.clampWhenFinished = true;
		act.play();
		for (let k = 0; k < nt; k++) {
			mixer.setTime(times[k]);
			srcArm.updateMatrixWorld(true);
			const armInv = _m1.copy(srcArm.matrixWorld).invert();
			for (const n of order) {
				_mm.multiplyMatrices(armInv, S[n].o.matrixWorld);
				_mm.decompose(_p, _q, _s);
				const wq = W[n].multiplyQuaternions(_q, _inv.copy(S[n].q).invert()).multiply(D[n].q); // D_total, then onto the dst rest
				const pq = PQ[n];
				const local = _loc.multiplyQuaternions(_pqi.copy(pq).invert(), wq);
				const tq = tracks[n].q;
				tq[k * 4] = local.x; tq[k * 4 + 1] = local.y; tq[k * 4 + 2] = local.z; tq[k * 4 + 3] = local.w;
				if (n === "hips") {
					const parentName = D[n].o.parent.name;
					const dp = _p.sub(S[n].p).multiplyScalar(hipScale).add(D[n].p);
					const pp = D[parentName]?.p || V();
					const lp = dp.sub(pp).applyQuaternion(_pqi.copy(pq).invert());
					const tp = tracks[n].p;
					tp[k * 3] = lp.x; tp[k * 3 + 1] = lp.y; tp[k * 3 + 2] = lp.z;
				}
			}
		}
		act.stop();
		mixer.uncacheAction(clip);
		const tr = [];
		const t32 = new Float32Array(times);
		for (const n of order) {
			tr.push(new THREE.QuaternionKeyframeTrack(`${n}.quaternion`, t32.slice(), tracks[n].q));
			if (tracks[n].p) tr.push(new THREE.VectorKeyframeTrack(`${n}.position`, t32.slice(), tracks[n].p));
		}
		out.push(new THREE.AnimationClip(clip.name, clip.duration, tr));
		yield;
	}
	srcArm.traverse((o) => { if (saved[o.name]) { o.position.copy(saved[o.name][0]); o.quaternion.copy(saved[o.name][1]); } });
	return out;
}

// Tool frames in anim_meta are relative to the prop bone of the skeleton the clips were baked
// on. If the model's prop bone rests differently (roll/offset), compose with this correction:
//   toolWorld = modelPropBone.matrixWorld * propCorrection(...) * toolRel
export function propCorrection(animScene, modelRoot, side) {
	const armSpace = (root, name) => {
		const b = root.getObjectByName(boneKey(name));
		const hips = root.getObjectByName("hips");
		if (!b || !hips) return null;
		const arm = hips.parent.parent;
		arm.updateMatrixWorld(true);
		return new THREE.Matrix4().copy(arm.matrixWorld).invert().multiply(b.matrixWorld);
	};
	const a = armSpace(animScene, `prop.${side}`), m = armSpace(modelRoot, `prop.${side}`);
	if (!a || !m) return new THREE.Matrix4();
	// remove scale (variant scale lives on the model's object, not the skeleton)
	const pa = V(), qa = Q(), sa = V(), pm = V(), qm = Q(), sm = V();
	a.decompose(pa, qa, sa); m.decompose(pm, qm, sm);
	const A = new THREE.Matrix4().compose(pa, qa, new THREE.Vector3(1, 1, 1));
	const M = new THREE.Matrix4().compose(pm, qm, new THREE.Vector3(1, 1, 1));
	return M.invert().multiply(A);
}

// ---------------------------------------------------------------------------------
// small dynamics helpers
// ---------------------------------------------------------------------------------
// semi-implicit Euler on x'' = -k x - c x' is stable only for small steps (omega*h < 2, and less with heavy
// damping): substep so omega*h <= 1 and c*h <= 1.5. At 60 fps every spring here takes one step, as before;
// at 30 fps and below the stiff ones take 2-3 (they had diverged to NaN: eyes, whiskers)
function stableSteps(k, c, dt) { return Math.max(1, Math.ceil(dt * Math.max(Math.sqrt(k), c / 1.5))); }
class Spring3 {
	// critically-ish damped vector spring toward a target
	constructor(freq = 4, damp = 0.8) { this.x = V(); this.v = V(); this.k = (2 * Math.PI * freq) ** 2; this.c = 2 * damp * Math.sqrt(this.k); this.init = false; }
	step(target, dt) {
		if (!this.init) { this.x.copy(target); this.init = true; return this.x; }
		// substeps keep semi-implicit Euler stable (see stableSteps): the 7 Hz eye spring went NaN at 30 fps
		const n = stableSteps(this.k, this.c, dt), h = dt / n;
		for (let i = 0; i < n; i++) {
			_v4.copy(target).sub(this.x).multiplyScalar(this.k).addScaledVector(this.v, -this.c);
			this.v.addScaledVector(_v4, h);
			this.x.addScaledVector(this.v, h);
		}
		if (!Number.isFinite(this.x.x + this.x.y + this.x.z + this.v.x + this.v.y + this.v.z)) { this.x.copy(target); this.v.set(0, 0, 0); }
		return this.x;
	}
	reset() { this.init = false; this.v.set(0, 0, 0); }
}

class Osc {
	// damped angular oscillator driven by an external acceleration
	constructor(freq, damp) { this.k = (2 * Math.PI * freq) ** 2; this.c = 2 * damp * Math.sqrt(this.k); this.x = V(); this.v = V(); }
	// the 9.5 Hz whisker spring at 30 fps (omega*dt 1.99) grew without bound and went NaN: substeps (stableSteps)
	step(force, dt) {
		const n = stableSteps(this.k, this.c, dt), h = dt / n;
		for (let i = 0; i < n; i++) {
			_v4.copy(this.x).multiplyScalar(-this.k).addScaledVector(this.v, -this.c).add(force);
			this.v.addScaledVector(_v4, h);
			this.x.addScaledVector(this.v, h);
		}
		if (!Number.isFinite(this.x.x + this.x.y + this.x.z + this.v.x + this.v.y + this.v.z)) this.reset();
		return this.x;
	}
	reset() { this.x.set(0, 0, 0); this.v.set(0, 0, 0); }
}

// two-bone IK in world space: rotates upper & lower so `end` reaches target, bending
// in the plane the clip already had (keeps the animator's knee/elbow direction).
export function twoBoneIK(upper, lower, end, target, poleHint = null) {
	const a = wpos(upper, V()), b = wpos(lower, V()), c = wpos(end, V());
	const l1 = a.distanceTo(b), l2 = b.distanceTo(c);
	const t = target.clone();
	const at = t.clone().sub(a);
	let d = at.length();
	const dmax = (l1 + l2) * 0.999, dmin = Math.abs(l1 - l2) + 1e-5;
	if (d > dmax) { at.setLength(dmax); d = dmax; }
	if (d < dmin) { at.setLength(dmin); d = dmin; }
	// bend plane normal from current pose (or pole)
	const ab = b.clone().sub(a), ac = c.clone().sub(a);
	let n = ab.clone().cross(ac);
	if (poleHint) n = at.clone().cross(poleHint.clone().sub(a)).negate();
	if (n.lengthSq() < 1e-12) n.set(1, 0, 0);
	n.normalize();
	const cosA = THREE.MathUtils.clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1);
	const u = at.clone().normalize();
	const knee = a.clone().addScaledVector(u.clone().applyAxisAngle(n, -Math.acos(cosA)), l1); // on the side where it is already (n turns a->b towards a->c: back from u)
	// rotate upper so a->b points to a->knee
	_q1.setFromUnitVectors(ab.normalize(), knee.clone().sub(a).normalize());
	rotateWorld(upper, _q1);
	const b2 = wpos(lower, V()), c2 = wpos(end, V());
	_q1.setFromUnitVectors(c2.sub(b2).normalize(), a.clone().add(at).sub(b2).normalize());
	rotateWorld(lower, _q1);
}

// irregular breath: inhale quick, exhale slow, pause; cycle lengths vary
class Breath {
	constructor(r, rate = 1) { this.r = r; this.rate = rate; this.t = 0; this.next(); this.t = r() * this.len; }
	next() { const r = this.r; this.inh = (0.9 + r() * 0.5) / this.rate; this.exh = (1.3 + r() * 0.9) / this.rate; this.pause = (0.2 + r() * 0.8) / this.rate; this.depth = 0.7 + r() * 0.5; this.len = this.inh + this.exh + this.pause; }
	step(dt) {
		this.t += dt;
		if (this.t > this.len) { this.t -= this.len; this.next(); }
		const t = this.t;
		const sm = (x) => x * x * (3 - 2 * x);
		if (t < this.inh) return this.depth * sm(t / this.inh);
		if (t < this.inh + this.exh) return this.depth * (1 - sm((t - this.inh) / this.exh));
		return 0;
	}
}

// the points of a skinned mesh that belong to bone i and stick out furthest, looked at from all sides (kept per geometry)
const OUTER = new WeakMap(), SIDES = [];
for (const x of [-1, 0, 1]) for (const y of [-1, 0, 1]) for (const z of [-1, 0, 1]) if (x || y || z) SIDES.push(new THREE.Vector3(x, y, z).normalize());
function outermost(mesh, i) {
	const g = mesh.geometry; let by = OUTER.get(g);
	if (!by) { // the points of every bone, once
		OUTER.set(g, (by = {})); const P = g.attributes.position, J = g.attributes.skinIndex, W = g.attributes.skinWeight;
		const p = P.array, j = J.array, w = W.array; for (let v = 0; v < P.count; v++) for (let k = v * 4; k < v * 4 + 4; k++) if (w[k] > 0.5) (by[j[k]] ||= []).push(new THREE.Vector3(p[v * 3], p[v * 3 + 1], p[v * 3 + 2]));
	}
	const all = by[i] || []; if (all.done) return all.done;
	return (all.done = [...new Set(SIDES.map((d) => all.reduce((b, p) => (!b || p.dot(d) > b.dot(d) ? p : b), null)).filter(Boolean))]);
}

// the outline of a part of the body in the frame of one of its bones: how far its skin is from an axis along that bone (y), by height
// and by direction. Measured once per geometry, in the bind pose. names: the bones whose skin counts
const SHELLS = new WeakMap(), SH_N = 14, SH_A = 16, SH_SIN = Array.from({ length: SH_A }, (_, a) => Math.sin((a * 2 * Math.PI) / SH_A)), SH_COS = Array.from({ length: SH_A }, (_, a) => Math.cos((a * 2 * Math.PI) / SH_A));
function shellOf(mesh, bone, names) {
	const g = mesh.geometry; let by = SHELLS.get(g); if (!by) SHELLS.set(g, (by = {})); if (by[bone.name]) return by[bone.name];
	const i = mesh.skeleton.bones.indexOf(bone), P = g.attributes.position.array, J = g.attributes.skinIndex.array, W = g.attributes.skinWeight.array, n = P.length / 3, I = g.index?.array;
	const m = new THREE.Matrix4().multiplyMatrices(mesh.skeleton.boneInverses[i], mesh.bindMatrix).elements, mine = mesh.skeleton.bones.map((b) => names.test(b.name)), own = new Uint8Array(n), at = new Float64Array(n * 3), T = [], lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
	for (let v = 0; v < n; v++) {
		let w = 0, j = 0; for (let k = 0; k < 4; k++) if (W[v * 4 + k] > w) { w = W[v * 4 + k]; j = J[v * 4 + k]; } if (!mine[j]) continue; own[v] = 1;
		const x = P[v * 3], y = P[v * 3 + 1], z = P[v * 3 + 2]; for (let k = 0; k < 3; k++) at[v * 3 + k] = m[k] * x + m[k + 4] * y + m[k + 8] * z + m[k + 12];
	}
	for (let k = 0, e = I ? I.length : n; k < e; k += 3) { const a = I ? I[k] : k, b = I ? I[k + 1] : k + 1, c = I ? I[k + 2] : k + 2; if (own[a] && own[b] && own[c]) { T.push(a, b, c); for (const v of [a, b, c]) for (let q = 0; q < 3; q++) { lo[q] = Math.min(lo[q], at[v * 3 + q]); hi[q] = Math.max(hi[q], at[v * 3 + q]); } } }
	const S = { y0: lo[1], y1: hi[1], x: 0, z: (lo[2] + hi[2]) / 2, r: new Float32Array((SH_N + 1) * SH_A), most: 0 }, cut = [0, 0, 0, 0];
	for (let u = 0; u <= SH_N; u++) { // a cut through the skin at each height: where its lines cross the rays out from the axis
		const y = S.y0 + (S.y1 - S.y0) * Math.min(0.985, Math.max(0.015, u / SH_N));
		for (let k = 0; k < T.length; k += 3) {
			let c = 0; for (let e = 0; e < 3 && c < 4; e++) { const p = T[k + e] * 3, q = T[k + ((e + 1) % 3)] * 3, h = at[p + 1] - y, l = at[q + 1] - y; if (h < 0 === l < 0) continue; const f = h / (h - l); cut[c++] = at[p] + (at[q] - at[p]) * f - S.x; cut[c++] = at[p + 2] + (at[q + 2] - at[p + 2]) * f - S.z; }
			if (c < 4) continue;
			const [ax, az, bx, bz] = cut;
			for (let a = 0; a < SH_A; a++) { const s = SH_SIN[a], o = SH_COS[a], da = ax * o - az * s, db = bx * o - bz * s; if (da < 0 === db < 0) continue; const f = da / (da - db), r = (ax + (bx - ax) * f) * s + (az + (bz - az) * f) * o, i = u * SH_A + a; if (r > S.r[i]) S.r[i] = r; }
		}
	}
	for (const r of S.r) S.most = Math.max(S.most, r);
	return (by[bone.name] = S);
}
// how deep a point (in the frame of that bone) is inside, and which way is out (towards the skin, square to the axis)
function inShell(S, p, out) {
	const u = (p.y - S.y0) / (S.y1 - S.y0) * SH_N; if (u < 0 || u > SH_N) return 0;
	const x = p.x - S.x, z = p.z - S.z, l = Math.hypot(x, z); if (l > S.most) return 0;
	const f = ((Math.atan2(x, z) / (2 * Math.PI) + 1) % 1) * SH_A, i = Math.min(SH_N - 1, Math.floor(u)), a = Math.floor(f) % SH_A, b = (a + 1) % SH_A, g = f - Math.floor(f), k = u - i, R = (j, c) => S.r[j * SH_A + c];
	const r = (R(i, a) * (1 - g) + R(i, b) * g) * (1 - k) + (R(i + 1, a) * (1 - g) + R(i + 1, b) * g) * k; if (l >= r) return 0;
	if (l > 1e-5) out.set(x / l, 0, z / l); else out.set(0, 0, 1); return r - l;
}

// ---------------------------------------------------------------------------------
export function createRig(root, opts = {}) {
	const { clips = [], meta = {}, quality = "high", seed = 1, ground = () => 0 } = opts;
	const off = new Set(opts.disable || []); // debug: "breath","feet","hands","look","eyes","face","ears","tail"
	const R = rng(seed * 7919 + 13);
	const B = {};
	root.traverse((o) => { if (o.isBone || o.type === "Bone" || o.name) B[o.name] = B[o.name] || o; });
	const bone = (n) => B[boneKey(n)] || B[n];
	const morphMeshes = [];
	root.traverse((o) => { if (o.isMesh && o.morphTargetDictionary) morphMeshes.push(o); });
	const hasMorph = (k) => morphMeshes.some((m) => k in m.morphTargetDictionary);
	const setMorph = (k, v) => { for (const m of morphMeshes) { const i = m.morphTargetDictionary[k]; if (i !== undefined) m.morphTargetInfluences[i] = v; } };

	const mixer = new THREE.AnimationMixer(root);
	const clipByName = Object.fromEntries(clips.map((c) => [c.name, c]));
	const actions = {};
	const additive = {};
	const getAction = (name) => {
		if (!actions[name]) actions[name] = mixer.clipAction(clipByName[name]);
		return actions[name];
	};
	let current = null, currentAction = null, queued = null;

	function play(name, { fade = 0.3, once = false, then = null, timeScale = 1, at = 0, sync = false } = {}) {
		if (!clipByName[name]) { console.warn("rig: no clip", name); return; }
		const a = getAction(name);
		a.enabled = true;
		a.setLoop(once ? THREE.LoopOnce : THREE.LoopRepeat, Infinity);
		a.clampWhenFinished = once;
		a.timeScale = timeScale;
		if (a !== currentAction) {
			a.reset();
			a.time = at;
			a.setEffectiveWeight(1);
			a.play();
			if (currentAction && fade > 0) currentAction.crossFadeTo(a, fade, false);
			else if (currentAction) currentAction.stop();
		}
		current = name;
		currentAction = a;
		queued = once ? then : null;
		return a;
	}

	function setLayer(name, w) {
		if (!clipByName[name]) return;
		if (!additive[name]) {
			const c = THREE.AnimationUtils.makeClipAdditive(clipByName[name].clone(), 0);
			c.name = name + "+add";
			const a = mixer.clipAction(c);
			a.blendMode = THREE.AdditiveAnimationBlendMode;
			a.play();
			additive[name] = a;
		}
		additive[name].setEffectiveWeight(w);
	}

	// ---------- secondary state ----------
	const S = {};
	const tailBones = [];
	for (let i = 1; i <= 20; i++) { const b = bone(`tail_${String(i).padStart(2, "0")}`); if (b) tailBones.push(b); }
	let lying = []; // long things that lie about, which the tail goes over: [{ax, az, ay, dx, dz, dy, w, h}], from a to a + d, w to each side, h above its middle (setLying)
	let others = []; // who and what the tail lies beside: [{ax, az, dx, dz, r}], from a to a + d, r wide; a bowl: {ax, az, dx: 0, dz: 0, y0, prof: [[height, radius]..]}; a box: {ax, az, s, c, hx, hz} (setOthers)
	let lane = null; // where the tail of a rat that stays here is to lie: {line: [[x, y, z]..], w: 0..1, t} (setTailWay; tails.js)
	const tail = { p: [], pp: [], len: [], on: tailBones.length > 2 }; // §24c: on every tier (low had the raw clip tail, 30-44 mm through the counter)
	const breath = new Breath(R, opts.breathRate || 1);
	// rest orientation of the head relative to the character root (for "where is the head facing")
	root.updateMatrixWorld(true);
	const headRestInv = (() => { const h = bone("head"); if (!h) return Q(); return root.getWorldQuaternion(Q()).invert().multiply(h.getWorldQuaternion(Q())).invert(); })();
	const lids = (() => { // the eyes, and which way is inwards (they look forward and a little outwards)
		const h = bone("head"), a = bone("eye.L"), b = bone("eye.R"), m = morphMeshes.find((x) => x.isSkinnedMesh && x.skeleton.bones.includes(h)); if (!h || !a || !b || a.parent !== h || b.parent !== h || !m) return {};
		const M = m.skeleton.boneInverses[m.skeleton.bones.indexOf(h)].clone().multiply(m.bindMatrix), dir = (x) => new THREE.Vector3(x, 0, -0.91).transformDirection(M);
		return { L: { eye: a, at: a.position.clone(), in: dir(-0.42) }, R: { eye: b, at: b.position.clone(), in: dir(0.42) } };
	})();
	const look = { goal: V(), target: null, cur: new Spring3(1.6, 0.85), eye: new Spring3(7, 0.9), sacc: V(), saccT: 0, weight: 0, lastDir: V() };
	const blink = { t: 1 + R() * 3, phase: -1, dbl: false };
	for (const s of ["L", "R"]) { const e = bone(`ear_01.${s}`); if (e) e.position.addScaledVector(V().set(0, 1, 0).applyQuaternion(e.quaternion), -0.008); } // (the model's ears touch the skull at one corner only and looked loose from behind: seated in it)
	const ears = { L: new Osc(3.2, 0.32), R: new Osc(3.0, 0.3), wL: new Osc(9, 0.25), wR: new Osc(9.5, 0.25) };
	const belly = new Osc(5.5, 0.22);
	const headPrev = { p: V(), v: V(), q: Q(), init: false };
	const hipPrev = { p: V(), v: V(), init: false };
	const feet = { L: { lock: null, w: 0 }, R: { lock: null, w: 0 } };
	// the points of the skin that can touch the floor: for each bone the outermost ones, in that bone's own frame
	const PAW = (s) => ["hand", "finger_1_01", "finger_2_01", "finger_3_01", "finger_4_01"].map((n) => `${n}.${s}`);
	const FLOOR_BONES = { L: ["foot.L", "toe.L"], R: ["foot.R", "toe.R"], body: ["hips", "spine_01", "thigh.L", "thigh.R"], pawL: PAW("L"), pawR: PAW("R") };
	const soles = (() => {
		const mesh = []; root.traverse((o) => { if (o.isSkinnedMesh && (!mesh[0] || o.geometry.attributes.position.count > mesh[0].geometry.attributes.position.count)) mesh[0] = o; });
		const out = { L: [], R: [], body: [], pawL: [], pawR: [] }, m = mesh[0]; if (!m) return out;
		for (const k in FLOOR_BONES) for (const n of FLOOR_BONES[k]) {
			const b = bone(n), i = m.skeleton.bones.indexOf(b); if (i < 0) continue;
			for (const p of outermost(m, i)) out[k].push([b, p.clone().applyMatrix4(m.bindMatrix).applyMatrix4(m.skeleton.boneInverses[i])]);
		}
		return out;
	})();
	// how far these points are under what the rat stands on (or a board a foot is on), at most 3 cm: further down is another thing
	const _sp = V();
	function sunk(pts, rootY) {
		let d = 0;
		for (const [b, p] of pts) { _sp.copy(p).applyMatrix4(b.matrixWorld); if (_sp.y > rootY + 0.02) continue; const g = ground(_sp.x, _sp.z, rootY), e = g - _sp.y; if (e > d && e < 0.03 && g < rootY + 0.014) d = e; } // (a higher step beside it is a wall, not its floor)
		return d;
	}
	// its own head and trunk, and the points of its paws and of its forearms: [bone, point, how much further the wrist has to go than the point (0: near the elbow, that only swings out), how much of the give of the fur it may use]
	const _own = V(), _own2 = V(), own = (() => {
		const o = { shells: [], arms: {}, push: { L: V(), R: V() } }; let m = null; root.traverse((x) => { if (x.isSkinnedMesh && (!m || x.geometry.attributes.position.count > m.geometry.attributes.position.count)) m = x; }); if (!m) return o;
		for (const [n, names, soft] of [["head", /^(head|jaw|nose)/, 0.0015], ["chest", /^(chest|neck|spine_02)/, 0.005], ["spine_01", /^(spine_01|spine_02|hips)/, 0.005]]) { const b = bone(n); if (b && m.skeleton.bones.includes(b)) o.shells.push({ bone: b, shell: shellOf(m, b, names), soft, chin: n === "head" ? 1 : 0, inv: new THREE.Matrix4() }); }
		for (const s of ["L", "R"]) { const L = (o.arms[s] = []), hd = bone(`hand.${s}`), l = hd ? hd.position.length() : 0; for (const n of ["forearm", "hand", "finger_1_01", "finger_2_01", "finger_3_01", "finger_4_01"]) { const b = bone(`${n}.${s}`), i = m.skeleton.bones.indexOf(b); if (i < 0) continue; for (const p of outermost(m, i)) { const q = p.clone().applyMatrix4(m.bindMatrix).applyMatrix4(m.skeleton.boneInverses[i]), f = n === "forearm" ? q.dot(hd.position) / (l * l) : 1; if (f > 0.12) L.push([b, q, f > 0.5 ? Math.min(1.8, 1 / f) : 0, n === "forearm" ? 1 : 0.1]); } } }
		return o;
	})();
	const handTargets = { L: null, R: null }, grasp = { L: null, R: null }; let handShift = null, handTurn = null; // handShift: how far both paws are from where the clip has them
	const clear = { list: [], a: 0 }, HEAD_BALLS = [[0.1, 0.018], [0.55, 0.016], [1, 0.007]]; // the head as three balls between its joint and the nose
	let plantEnabled = true, stride = null; // stride: {clip, t, x, z (unit, world: where the body goes), w}
	const strideDir = { x: 0, z: 0 }, STANCE = 0.62;
	let simTime = 0;

	function reset() {
		tail.p.length = 0;
		look.cur.reset(); look.eye.reset();
		for (const o of Object.values(ears)) o.reset();
		belly.reset(); own.push.L.set(0, 0, 0); own.push.R.set(0, 0, 0);
		headPrev.init = hipPrev.init = false;
		feet.L.lock = feet.R.lock = null;
		feet.L.w = feet.R.w = 0;
	}

	function faceValue(name, key) {
		const m = meta[name]?.face?.[key];
		if (!m) return null;
		const a = actions[name];
		const f = (a.time * 30) % (m.length - 1 || 1);
		const i = Math.floor(f), k = f - i;
		return m[i] + ((m[Math.min(i + 1, m.length - 1)] ?? m[i]) - m[i]) * k;
	}

	const FACE_KEYS = ["smile", "mouth_open", "brow_up", "brow_down", "brow_angry", "sniff", "cheek_puff", "blink_L", "blink_R", "nose_twitch"];
	function noBlinkNow() {
		for (const [n, a] of Object.entries(actions)) {
			if (a.getEffectiveWeight() < 0.5) continue;
			const w = meta[n]?.noBlink;
			if (w && w.some(([s, e]) => a.time >= s && a.time <= e)) return true;
		}
		return false;
	}

	// ---------- update ----------
	// Deterministic drive: the director sets every active clip's time and weight directly
	// (no mixer state), so any time t can be reproduced exactly.
	let driven = false;
	// three's PropertyMixer only writes values that changed since its last write, so the
	// secondary layer would accumulate on held poses. Keep the clean clip pose and restore
	// it before the mixer runs each frame.
	const poseBones = [];
	root.traverse((o) => { if (o.isBone) poseBones.push(o); });
	const clean = poseBones.map((b) => [b.position.clone(), b.quaternion.clone(), b.scale.clone()]);
	function restoreClean() { poseBones.forEach((b, i) => { b.position.copy(clean[i][0]); b.quaternion.copy(clean[i][1]); b.scale.copy(clean[i][2]); }); }
	function saveClean() { poseBones.forEach((b, i) => { clean[i][0].copy(b.position); clean[i][1].copy(b.quaternion); clean[i][2].copy(b.scale); }); }
	function setClips(list) {
		driven = true;
		restoreClean();
		for (const a of Object.values(actions)) { a.enabled = false; a.setEffectiveWeight(0); }
		let best = null;
		for (const { name, time, weight } of list) {
			if (!clipByName[name] || weight <= 0) continue;
			const a = getAction(name);
			a.enabled = true;
			a.setLoop(THREE.LoopRepeat, Infinity);
			if (!a.isRunning()) a.play();
			a.paused = true;
			const d = clipByName[name].duration;
			a.time = meta[name]?.loop === false ? Math.min(Math.max(time, 0), d - 1e-4) : ((time % d) + d) % d;
			a.setEffectiveWeight(weight);
			if (!best || weight > best.w) best = { name, a, w: weight };
		}
		if (best) { current = best.name; currentAction = best.a; }
	}

	// a paw at a point, turned as asked: the wrist goes where that takes it, and does not swing round with the forearm
	function putPaw(s, at, q) {
		const hd = bone(`hand.${s}`), pr = bone(`prop.${s}`) || hd, off = wpos(pr, V()).sub(wpos(hd, V())).applyQuaternion(wquat(hd, Q()).invert()).applyQuaternion(q);
		twoBoneIK(bone(`upper_arm.${s}`), bone(`forearm.${s}`), hd, at.clone().sub(off));
		hd.quaternion.copy(wquat(hd.parent, Q()).invert().multiply(q)); hd.updateMatrixWorld(true);
	}

	function update(dt) {
		simTime += dt;
		if (!driven) restoreClean();
		mixer.update(driven ? 0 : dt);
		saveClean();
		if (currentAction && queued && !currentAction.isRunning()) play(queued, { fade: 0.2 });
		root.updateMatrixWorld(true);
		const sdt = Math.min(dt, 1 / 30);

		// 2. breathing + belly
		const br = breath.step(dt);
		const chest = bone("chest"), sp1 = bone("spine_01"), sp2 = bone("spine_02"), hips = bone("hips");
		wquat(root, _q1);
		const right = V().set(1, 0, 0).applyQuaternion(_q1);
		if (chest && !off.has("breath")) {
			rotateWorld(chest, _q2.setFromAxisAngle(right, -0.035 * br));
			for (const s of ["L", "R"]) { const sh = bone(`shoulder.${s}`); if (sh) sh.position.y += 0; }
		}
		if (hips && sp1 && sp2 && !off.has("belly")) {
			const hp = wpos(hips, V());
			if (!hipPrev.init) { hipPrev.p.copy(hp); hipPrev.init = true; }
			const v = hp.clone().sub(hipPrev.p).divideScalar(Math.max(dt, 1e-4));
			const acc = v.clone().sub(hipPrev.v).divideScalar(Math.max(dt, 1e-4));
			hipPrev.v.copy(v); hipPrev.p.copy(hp);
			acc.clampLength(0, 25);
			const jig = belly.step(_v1.set(0, -acc.y * 0.006, 0), sdt);
			const sq = THREE.MathUtils.clamp(jig.y, -0.06, 0.06);
			const bulge = 1 + 0.025 * br * 0.6 - sq * 0.5;
			sp1.scale.set(bulge, 1 + sq, bulge);
			sp2.scale.set(1 / bulge, 1 / (1 + sq), 1 / bulge);
			sp1.updateMatrixWorld(true);
		}

		// 2b. a rat that carries with another faces the load and walks backwards or sideways, but the clip only steps
		// forwards: its feet slid along with the body. The clip's stride (known: anim_clips_quad.py carry_pair, `foot`) is
		// taken out of each foot and put back along the way the body really goes
		if (stride) {
			const k = Math.min(1, dt * 7), dur = clipByName[stride.clip]?.duration || 1, len = ((meta[stride.clip]?.rootSpeed || 0.1) * dur) / 2;
			strideDir.x += (stride.x - strideDir.x) * k; strideDir.z += (stride.z - strideDir.z) * k;
			const fw = V().set(0, 0, 1).applyQuaternion(wquat(root, Q()));
			for (const [s, off0] of [["L", 0], ["R", 0.5]]) {
				const thigh = bone(`thigh.${s}`), shin = bone(`shin.${s}`), foot = bone(`foot.${s}`);
				if (!thigh || !foot) continue;
				const ph = (((stride.t / dur + off0) % 1) + 1) % 1, u = ph < STANCE ? ph / STANCE : (ph - STANCE) / (1 - STANCE);
				const d = (ph < STANCE ? 0.5 - u : -0.5 + u * u * (3 - 2 * u)) * len * stride.w * root.getWorldScale(_v4).y;
				const fq = wquat(foot, Q()), target = wpos(foot, V());
				target.x += d * (strideDir.x - fw.x); target.z += d * (strideDir.z - fw.z);
				twoBoneIK(thigh, shin, foot, target);
				wquat(foot.parent, _q2);
				foot.quaternion.copy(_q2.invert().multiply(fq));
				foot.updateMatrixWorld(true);
			}
		}

		// 3. foot IK + planting
		// reared work clips keep their hind feet still by construction; runtime planting fought rolled
		// (tiptoe) feet and stretched the legs, so it only runs for them when a clip asks (plant: true)
		const seated = meta[current]?.noPlant || (meta[current]?.posture === "reared" && !meta[current]?.plant);
		if (plantEnabled && !seated && !off.has("feet")) {
			const rootY = wpos(root, _v3).y;
			for (const s of ["L", "R"]) {
				const thigh = bone(`thigh.${s}`), shin = bone(`shin.${s}`), foot = bone(`foot.${s}`), toe = bone(`toe.${s}`);
				if (!thigh || !toe) continue;
				const fp = wpos(foot, V()), tp = wpos(toe, V());
				const scaleY = root.getWorldScale(_v4).y;
				const hToe = (tp.y - rootY) / scaleY, hFoot = (fp.y - rootY) / scaleY;
				const contact = hToe < 0.0035 && hFoot < 0.019;
				const F = feet[s];
				const gy = ground(tp.x, tp.z, rootY);
				const lift = gy - rootY; // surface vs. the plane the clip assumes
				const target = fp.clone();
				target.y += lift;
				if (contact) {
					if (!F.lock) F.lock = { x: fp.x, z: fp.z, ox: 0, oz: 0 };
					F.w = Math.min(1, F.w + dt * 12);
				} else {
					F.w = Math.max(0, F.w - dt * 8);
					if (F.w === 0) F.lock = null;
				}
				if (F.lock && Math.hypot(F.lock.x - fp.x, F.lock.z - fp.z) > 0.02) { F.lock = null; F.w = 0; } // (the body has gone on, or turned: a leg is not pulled after an old footprint)
				if (F.lock) {
					// world lock, eased out as the clip lifts the foot
					target.x += (F.lock.x - fp.x) * F.w;
					target.z += (F.lock.z - fp.z) * F.w;
				}
				if (target.distanceToSquared(fp) > 1e-10) {
					const fq = wquat(foot, Q()); // keep the animated foot orientation
					twoBoneIK(thigh, shin, foot, target);
					wquat(foot.parent, _q2);
					foot.quaternion.copy(_q2.invert().multiply(fq));
					foot.updateMatrixWorld(true);
				}
			}
		}

		else for (const s of ["L", "R"]) { feet[s].lock = null; feet[s].w = 0; } // (or its first step on all fours would reach for where it stood before it sat up)

		// 3b. nothing of it is under the floor: between two clips (a blend) or in one, hips and feet came up to 18 mm into the
		// counter. The body is raised by what it is short of, the feet stay where they were, or are raised themselves
		if (hips && !off.has("floor")) {
			const rootY = wpos(root, _v3).y, up = sunk(soles.body, rootY), foot = { L: sunk(soles.L, rootY), R: sunk(soles.R, rootY) };
			if (up > 3e-4 || foot.L > 3e-4 || foot.R > 3e-4) {
				const was = ["L", "R"].map((s) => { const f = bone(`foot.${s}`); return f && [s, wpos(f, V()), wquat(f, Q())]; }).filter(Boolean), paw = up > 3e-4 ? ["L", "R"].map((s) => [s, wpos(bone(`hand.${s}`), V()), wquat(bone(`hand.${s}`), Q())]) : [];
				if (up > 3e-4) { const p = wpos(hips, V()); p.y += up; hips.position.copy(hips.parent.worldToLocal(p)); hips.updateMatrixWorld(true); }
				for (const [s, p, q] of was) {
					if (up <= 3e-4 && foot[s] <= 3e-4) continue;
					const f = bone(`foot.${s}`); p.y += foot[s];
					twoBoneIK(bone(`thigh.${s}`), bone(`shin.${s}`), f, p);
					wquat(f.parent, _q2); f.quaternion.copy(_q2.invert().multiply(q)); f.updateMatrixWorld(true);
				}
				for (const [s, p, q] of paw) { const h = bone(`hand.${s}`); twoBoneIK(bone(`upper_arm.${s}`), bone(`forearm.${s}`), h, p); wquat(h.parent, _q2); h.quaternion.copy(_q2.invert().multiply(q)); h.updateMatrixWorld(true); } // (the paws stay at their work)
			}
		}

		// 4. hand IK targets. Paws that have to reach further than the arms are long take the back along: it bends forward from
		// the hips up, a third in each joint, and the neck brings the head up again
		if (handTurn || (handShift && handShift.lengthSq() > 1e-7)) for (const s of ["L", "R"]) { const h = handTargets[s]; if (h?.w >= 1) continue; const p = wpos(bone(`prop.${s}`) || bone(`hand.${s}`), V()); if (handTurn) p.add(handTurn.to.clone().sub(p).add(p.clone().sub(handTurn.from).applyQuaternion(handTurn.q)).clampLength(0, 0.07)); else p.add(handShift); handTargets[s] = { p: h ? p.lerp(h.p, h.w) : p, w: 1, lean: h?.lean ?? 0.3 }; }
		// how a paw lies on what it holds: on a shaft its palm is against the side it is on and its fingers go across, in front (or below, if the shaft
		// points away); under a heap the palm is up. Fingers are +y of the hand, the palm is -z
		const palm = {}; for (const s of ["L", "R"]) if (grasp[s] && grasp[s].w > 0.01) {
			const q = wquat(root, Q()), side = V().set(s === "L" ? -1 : 1, 0, 0).applyQuaternion(q), f = V(), n = V();
			if (grasp[s].axis) { const a = grasp[s].axis; f.set(0, -0.35, 1).applyQuaternion(q); f.addScaledVector(a, -f.dot(a)).normalize(); n.copy(a).cross(f).normalize(); if (n.dot(side) < 0) n.negate(); }
			else { f.set(s === "L" ? -0.35 : 0.35, 0, 1).applyQuaternion(q).normalize(); n.set(0, 1, 0); }
			palm[s] = { w: grasp[s].w, q: Q().setFromRotationMatrix(new THREE.Matrix4().makeBasis(f.clone().cross(n.clone().negate()), f, n.clone().negate())), at: wpos(bone(`prop.${s}`) || bone(`hand.${s}`), V()) };
		}
		const reachers = ["L", "R"].filter((s) => handTargets[s]?.lean && handTargets[s].w > 0);
		if (reachers.length && !off.has("lean")) {
			const back = ["spine_01", "spine_02", "chest"].map(bone).filter(Boolean), axis = V().set(1, 0, 0).applyQuaternion(wquat(root, Q())), q = Q(); let bent = 0;
			const most = Math.max(...reachers.map((s) => (handTargets[s].lean === true ? 0.8 : handTargets[s].lean)));
			const lacks = () => {
				let lack = 0;
				for (const s of reachers) {
					const h = handTargets[s], ua = bone(`upper_arm.${s}`), fa = bone(`forearm.${s}`), hd = bone(`hand.${s}`), a = wpos(ua, V()), b = wpos(fa, V()), c = wpos(hd, V());
					const goal = h.p.clone().sub(wpos(bone(`prop.${s}`) || hd, V())).multiplyScalar(h.w).add(c);
					if (palm[s] && bone(`prop.${s}`)) goal.lerp(h.p.clone().sub(bone(`prop.${s}`).getWorldPosition(V()).sub(c).applyQuaternion(wquat(hd, _q2).invert()).applyQuaternion(palm[s].q)), 0.85 * palm[s].w * h.w); // (as the paw will be turned)
					lack = Math.max(lack, goal.distanceTo(a) - 0.97 * (a.distanceTo(b) + b.distanceTo(c)));
				}
				return lack;
			};
			if (reachers.length > 1) { // what is beside it, not before it: first the chest turns that way, as far as 30 degrees, so that the far paw gets there too
				const m = root.worldToLocal(handTargets.L.p.clone().add(handTargets.R.p).multiplyScalar(0.5)), side = Math.atan2(m.x, Math.max(0.02, m.z)), w = Math.min(handTargets.L.w, handTargets.R.w), far = Math.max(0, Math.min(1, lacks() / 0.012)), turn = Math.sign(side) * Math.max(0, Math.min(0.5, Math.abs(side) - 0.2)) * far * far * (3 - 2 * far) * w;
				if (Math.abs(turn) > 1e-3) { const up = V().set(0, 1, 0); for (const b of back) rotateWorld(b, q.setFromAxisAngle(up, turn / back.length)); axis.applyAxisAngle(up, turn); }
			}
			for (let i = 0; i < 8 && bent < most; i++) {
				const lack = lacks(); if (lack < 2e-4) break;
				const an = Math.min(0.14, most - bent, lack / (0.05 * root.getWorldScale(_v4).y)); bent += an;
				for (const b of back) rotateWorld(b, q.setFromAxisAngle(axis, an / back.length));
			}
			const nk = bone("neck"), hd = bone("head"); if (bent && nk) { rotateWorld(nk, q.setFromAxisAngle(axis, -0.65 * bent)); if (hd) rotateWorld(hd, q.setFromAxisAngle(axis, -0.15 * bent)); } // (it looks where it reaches, chin up over the rim)
		}
		for (const s of ["L", "R"]) if (grasp[s]?.curl) for (const n of [1, 2, 3, 4]) for (const [j, a] of [[1, 0.95], [2, 0.8]]) { const b = bone(`finger_${n}_0${j}.${s}`); if (b) b.quaternion.multiply(_q2.setFromAxisAngle(_v4.set(1, 0, 0), -a * grasp[s].curl * grasp[s].w)); } // (round the handle, towards the palm)
		for (const s of ["L", "R", "L", "R", "L", "R"]) { // (three times: the wrist turns with the forearm, and takes the paw a few millimetres off)
			const P = palm[s], h = handTargets[s]?.w > 0 ? handTargets[s] : P ? { p: P.at, w: 1 } : null;
			if (!h) continue;
			const ua = bone(`upper_arm.${s}`), fa = bone(`forearm.${s}`), hd = bone(`hand.${s}`), pr = bone(`prop.${s}`) || hd;
			if (P) { putPaw(s, wpos(pr, V()).lerp(h.p, h.w), wquat(hd, Q()).slerp(P.q, 0.85 * grasp[s].w)); continue; }
			const cur = wpos(pr, V());
			const wrist = wpos(hd, V());
			const goal = h.p.clone().sub(cur).multiplyScalar(h.w).add(wrist);
			twoBoneIK(ua, fa, hd, goal);
		}
		// §24c: a paw or elbow never goes below the support under it (reared rats' forearms dipped 13-20 mm into
		// the counter): lift the arm by IK to just above the surface. Hands with an IK target are left alone.
		if (!off.has("hands")) for (const s of ["L", "R"]) {
			if (handTargets[s]?.w > 0) continue;
			const ua = bone(`upper_arm.${s}`), fa = bone(`forearm.${s}`), hd = bone(`hand.${s}`);
			if (!ua || !fa || !hd) continue;
			const ry = root.position.y, lift = (up) => { const q = wquat(hd, Q()), w = wpos(hd, V()); twoBoneIK(ua, fa, hd, w.setY(w.y + up)); wquat(hd.parent, _q2); hd.quaternion.copy(_q2.invert().multiply(q)); hd.updateMatrixWorld(true); };
			const paw = sunk(soles[`paw${s}`], ry); if (paw > 3e-4) lift(paw);
			const elbow = wpos(fa, V()), ge = ground(elbow.x, elbow.z, ry + 0.03), low = ge > 0 && ge > ry - 0.05 && ge < ry + 0.014 ? ge + 0.01 - elbow.y : 0; if (low <= 3e-4) continue;
			// a low elbow swings up about the line from shoulder to wrist, as little as it takes; the paw stays on the floor
			const a = wpos(ua, V()), ax = wpos(hd, V()).sub(a).normalize(), foot = a.clone().addScaledVector(ax, elbow.clone().sub(a).dot(ax)), e = elbow.clone().sub(foot);
			const A = e.y, C = V().crossVectors(ax, e).y, R1 = Math.hypot(A, C), h = elbow.y + low - foot.y, top = Math.atan2(C, A), d = Math.acos(THREE.MathUtils.clamp(h / Math.max(R1, 1e-6), -1, 1)), wrap = (x) => Math.atan2(Math.sin(x), Math.cos(x)), t1 = wrap(top - d), t2 = wrap(top + d);
			if (R1 > 1e-4) { const q = wquat(hd, Q()); rotateWorld(ua, _q1.setFromAxisAngle(ax, Math.abs(t1) < Math.abs(t2) ? t1 : t2)); ua.updateMatrixWorld(true); wquat(hd.parent, _q2); hd.quaternion.copy(_q2.invert().multiply(q)); hd.updateMatrixWorld(true); }
			const rest = h - R1; if (rest > 1e-3) lift(rest); // (not enough: the whole arm)
		}

		// 5./6. look-at: rotate chest/neck/head so the *animated* head direction turns toward
		// the (lagged) target direction; eyes lead with a faster spring and micro-saccades.
		const head = bone("head"), neck = bone("neck");
		let grooms = 0; for (const n in actions) if (/^(groom|scratch|wash)/.test(n)) grooms += actions[n].enabled ? actions[n].getEffectiveWeight() : 0; grooms = Math.min(1, grooms); // (it washes where the clip has its head: turned to look at something, the paws would be beside it)
		if (head && neck && !off.has("look")) {
			const rq = wquat(root, Q()), rqi = rq.clone().invert();
			const hp = wpos(head, V());
			const headFwd = () => V().set(0, 0, 1).applyQuaternion(rqi.clone().multiply(wquat(head, Q())).multiply(headRestInv));
			look.weight += ((look.target ? 1 : 0) - look.weight) * Math.min(1, dt * 2.5);
			const upw = V().set(0, 1, 0).applyQuaternion(rq), rgt = V().set(1, 0, 0).applyQuaternion(rq);
			if (look.weight > 0.001 && look.target) look.goal.copy(look.target);
			if (look.weight > 0.001) {
				const want = look.goal.clone().sub(hp).applyQuaternion(rqi).normalize();
				const sm = look.cur.step(want, sdt).clone().normalize();
				const f = headFwd();
				let yaw = Math.atan2(sm.x, sm.z) - Math.atan2(f.x, f.z);
				yaw = Math.atan2(Math.sin(yaw), Math.cos(yaw));
				let pitch = Math.asin(THREE.MathUtils.clamp(sm.y, -1, 1)) - Math.asin(THREE.MathUtils.clamp(f.y, -1, 1));
				const fy = Math.atan2(f.x, f.z); yaw = THREE.MathUtils.clamp(yaw, Math.min(0, -1.3 - fy), Math.max(0, 1.3 - fy)); // (no neck turns further than that, whatever the clip has done already)
				yaw = THREE.MathUtils.clamp(yaw, -1.2, 1.2) * look.weight * (1 - grooms);
				pitch = THREE.MathUtils.clamp(pitch, -0.6, 0.5) * look.weight * (1 - grooms);
				const at = ["L", "R"].map((s) => wpos(bone(`prop.${s}`) || bone(`hand.${s}`), V())); const aq = ["L", "R"].map((s) => wquat(bone(`hand.${s}`), Q()));
				const busy = Math.max(handTargets.L?.w || 0, handTargets.R?.w || 0); // (with its paws at something it looks round with the neck, not the chest)
				for (const [b, ys, ps] of [[chest, 0.1 * (1 - busy), 0.1 * (1 - busy)], [neck, 0.37 + 0.05 * busy, 0.35], [head, 0.53 + 0.05 * busy, 0.55 + 0.1 * busy]]) {
					if (!b) continue;
					_q1.setFromAxisAngle(upw, yaw * ys);
					_q2.setFromAxisAngle(rgt, -pitch * ps);
					rotateWorld(b, _q1.multiply(_q2));
				}
				// the chest turns with it, the paws stay where they are and as they are if they hold something or are on the floor
				if (chest) ["L", "R"].forEach((s, i) => { if (handTargets[s]?.w > 0 || grasp[s] || at[i].y < root.position.y + 0.035) putPaw(s, at[i], aq[i]); }); // (empty paws before its chest go along with it)
			}
			look.saccT -= dt;
			if (look.saccT <= 0) { look.saccT = 0.25 + R() * 1.4; look.sacc.set((R() - 0.5) * 0.09, (R() - 0.5) * 0.05, 0); }
			const f = headFwd();
			let ey = look.sacc.x, ep = look.sacc.y;
			if (look.weight > 0.01) {
				const want = look.goal.clone().sub(hp).applyQuaternion(rqi).normalize();
				const e = look.eye.step(want, sdt).clone().normalize();
				let dy = Math.atan2(e.x, e.z) - Math.atan2(f.x, f.z);
				dy = Math.atan2(Math.sin(dy), Math.cos(dy));
				const dp = Math.asin(THREE.MathUtils.clamp(e.y, -1, 1)) - Math.asin(THREE.MathUtils.clamp(f.y, -1, 1));
				ey += THREE.MathUtils.clamp(dy, -0.55, 0.55) * look.weight;
				ep += THREE.MathUtils.clamp(dp, -0.35, 0.35) * look.weight;
			}
			const hq = rqi.clone().multiply(wquat(head, Q())).multiply(headRestInv);
			const hup = V().set(0, 1, 0).applyQuaternion(hq).applyQuaternion(rq), hr = V().set(1, 0, 0).applyQuaternion(hq).applyQuaternion(rq);
			for (const s of ["L", "R"]) {
				const e = bone(`eye.${s}`);
				if (!e) continue;
				_q1.setFromAxisAngle(hup, ey);
				_q2.setFromAxisAngle(hr, -ep);
				rotateWorld(e, _q1.multiply(_q2));
			}
			if (look.target) {
				const d = look.target.clone().sub(hp).normalize();
				if (look.lastDir.lengthSq() > 0 && d.angleTo(look.lastDir) > 0.45 && blink.phase < 0) { blink.phase = 0; blink.dbl = false; }
				look.lastDir.copy(d);
			}
		}

		// 6b. the head stays out of what the rat holds or stands at: it is lifted as far as that takes (setClear)
		const skull = own.shells.find((H) => H.chin), onTool = []; // its paws on a tool cannot give way: then the head does, too
		if (skull) for (const q of ["L", "R"]) if (handTargets[q]?.w > 0.2) for (const [b, p, k] of own.arms[q] || []) if (k) onTool.push(p.clone().applyMatrix4(b.matrixWorld));
		if (head && neck && (clear.list.length || onTool.length || clear.a > 1e-3) && !off.has("clear")) {
			const ns = bone("nose") || head, sc = root.getWorldScale(_v4).y, h0 = V(), n0 = V(), p = V(), rgt = V().set(1, 0, 0).applyQuaternion(wquat(root, Q())), kN = neck.quaternion.clone(), kH = head.quaternion.clone();
			const tilt = (a) => { neck.quaternion.copy(kN); head.quaternion.copy(kH); neck.updateMatrixWorld(true); if (a) { rotateWorld(neck, _q1.setFromAxisAngle(rgt, -0.55 * a)); rotateWorld(head, _q1.setFromAxisAngle(rgt, -0.45 * a)); } };
			const deep = () => { // how far it is in one of them
				wpos(head, h0); wpos(ns, n0); let d = 0;
				for (const c of clear.list) for (const [u, r] of HEAD_BALLS) { p.lerpVectors(h0, n0, u); const R = r * sc; if (p.y + R < c.y0) continue; d = Math.max(d, Math.min(c.r + R - Math.hypot(p.x - c.x, p.z - c.z), c.y1 + R - p.y)); }
				if (onTool.length) { skull.inv.copy(skull.bone.matrixWorld).invert(); for (const q of onTool) d = Math.max(d, (inShell(skull.shell, p.copy(q).applyMatrix4(skull.inv), _own2) - 0.004) * sc); }
				return d;
			};
			let want = 0;
			if ((clear.list.length || onTool.length) && deep() > 5e-4) {
				let lo = 0, hi = 0, best = Infinity;
				for (let a = 0.15; a <= 0.91; a += 0.15) { tilt(a); const d = deep(); if (d < best - 1e-4) { best = d; hi = a; } if (d <= 5e-4) break; }
				if (best <= 5e-4) { lo = hi - 0.15; for (let i = 0; i < 4; i++) { const m = (lo + hi) / 2; tilt(m); if (deep() > 5e-4) lo = m; else hi = m; } }
				want = hi;
			}
			clear.a += (want - clear.a) * Math.min(1, dt * (want > clear.a ? 26 : 10)); tilt(clear.a);
		}

		// 6c. its paws and forearms stay out of its own head and body: whatever the clip, the reach or the turned head does, they lie
		// against the skin (a little in it: it gives)
		const washing = 1 - grooms;
		if (own.shells.length && !off.has("own")) for (const s of ["L", "R"]) {
			const A = own.arms[s], h = handTargets[s], S = own.push[s], ua = bone(`upper_arm.${s}`), fa = bone(`forearm.${s}`), hd = bone(`hand.${s}`); if (!A || !ua || !fa || !hd) continue;
			const most = 0.045 + (0.006 - 0.045) * Math.min(1, (h?.w > 0 ? h.w : 0) * 1.4), w0 = wpos(hd, V()), D = V(), dir = V(), q = V(), best = V(), sc = root.getWorldScale(_v4).y, qu = ua.quaternion.clone(), qf = fa.quaternion.clone(), down = V(), fwd = V();
			const cb = !h && washing > 0 && bone("chest"), cy = cb ? wpos(cb, dir).y - root.position.y : 0; // empty paws of a rat on its haunches, that the clip has in its chest or under its chin, rest before the chest, elbows at its sides
			if (cy > 0.06 * sc) {
				let in0 = 0; for (const H of own.shells) { H.inv.copy(H.bone.matrixWorld).invert(); for (const [b, p, k] of A) if (k) in0 = Math.max(in0, inShell(H.shell, q.copy(p).applyMatrix4(b.matrixWorld).applyMatrix4(H.inv), best)); }
				const w = washing * THREE.MathUtils.smoothstep(in0, 0.0005, 0.005); if (w > 0) { q.set(s === "L" ? 0.013 : -0.013, -0.008, 0.036).multiplyScalar(sc).applyQuaternion(wquat(root, _q1)).add(dir); D.copy(q).sub(w0).multiplyScalar(w).clampLength(0, most); twoBoneIK(ua, fa, hd, q.copy(w0).add(D)); }
			}
			for (let i = 0; i < 6; i++) {
				let deep = 0;
				for (const H of own.shells) {
					H.inv.copy(H.bone.matrixWorld).invert(); down.set(s === "L" ? 0.25 : -0.25, -1, 0.45).applyQuaternion(root.quaternion).transformDirection(H.inv); fwd.set(s === "L" ? 0.2 : -0.2, 0, 1).applyQuaternion(root.quaternion).transformDirection(H.inv);
					for (const [b, p, k, f] of A) { if (!k) continue; const soft = H.soft * f; // (a forearm sinks into the fur a little, a paw lies on it: its fingers would come out again)
						q.copy(p).applyMatrix4(b.matrixWorld).applyMatrix4(H.inv); let e = inShell(H.shell, q, dir) - soft; if (e <= 0) continue;
						let u = H.chin * washing * THREE.MathUtils.smoothstep(-dir.dot(down), -0.3, 0.4); // washing its face it wipes over the skin; else a paw does not go up over cheek and eye but down and out under the chin
						if (!H.chin && (u = THREE.MathUtils.smoothstep(-dir.dot(fwd), -0.5, 0.2))) dir.lerp(fwd, 0.8 * u); // out of its chest or belly to the front, never through to the back or the side
						if (u > 0) { if (H.chin) dir.lerp(down, u); dir.normalize(); _own.copy(q); let l = 0; do { l += 0.002; _own.addScaledVector(dir, 0.002); } while (l < 0.05 && inShell(H.shell, _own, _own2) > soft); e = Math.max(e, l - 0.001); }
						e *= k; if (e > deep) { deep = e; best.copy(dir).transformDirection(H.bone.matrixWorld); }
					}
				}
				if (deep < 3e-4) break;
				D.addScaledVector(best, deep * sc * 1.05).clampLength(0, most); twoBoneIK(ua, fa, hd, q.copy(w0).add(D));
			}
			if (D.lengthSq() < 1e-9 && S.lengthSq() < 1e-7) { S.set(0, 0, 0); if (!(Math.abs(own.swing?.[s]) > 1e-3)) continue; }
			S.lerp(D, Math.min(1, dt * (D.lengthSq() > S.lengthSq() ? 45 : 18))); ua.quaternion.copy(qu); fa.quaternion.copy(qf); ua.updateMatrixWorld(true); if (S.lengthSq() > 1e-8) twoBoneIK(ua, fa, hd, q.copy(w0).add(S));
			// the paw stays where it is now (on a handle, or against the fur): if the forearm is still inside, the elbow swings out, about the line from shoulder to wrist
			const O = (own.swing ||= { L: 0, R: 0 }); let want = 0;
			if (!h || h.w > 0.7 || Math.abs(O[s]) > 1e-3) {
				const ku = ua.quaternion.clone(), kh = hd.quaternion.clone(), hq = wquat(hd, Q()), line = wpos(hd, V()).sub(wpos(ua, V())).normalize();
				const turn = (a) => { ua.quaternion.copy(ku); hd.quaternion.copy(kh); ua.updateMatrixWorld(true); if (a) { rotateWorld(ua, _q1.setFromAxisAngle(line, a)); wquat(hd.parent, _q2); hd.quaternion.copy(_q2.invert().multiply(hq)); hd.updateMatrixWorld(true); } };
				const deep = () => { let d = 0; for (const H of own.shells) { H.inv.copy(H.bone.matrixWorld).invert(); for (const [b, p, k, f] of A) d = Math.max(d, (k || 1) * (inShell(H.shell, q.copy(p).applyMatrix4(b.matrixWorld).applyMatrix4(H.inv), dir) - H.soft * f)); } return d; };
				let least = !h || h.w > 0.7 ? deep() : 0;
				if (least > 0.002) for (const a of [0.3, -0.3, 0.6, -0.6, 0.9, -0.9, 1.2, -1.2]) { turn(a); const d = deep(); if (d < least - 5e-4) { least = d; want = a; } if (d <= 0.001) break; }
				O[s] += (want - O[s]) * Math.min(1, dt * (Math.abs(want) > Math.abs(O[s]) ? 45 : 12)); turn(Math.abs(O[s]) > 1e-3 ? O[s] : 0);
			}
		}

		// 7. blinks + face curves
		blink.t -= dt;
		if (blink.t <= 0 && blink.phase < 0 && !noBlinkNow()) { blink.phase = 0; blink.dbl = R() < 0.25; blink.t = 1.8 + R() * 4.5; }
		let bl = 0;
		if (blink.phase >= 0) {
			blink.phase += dt;
			const p = blink.phase, close = 0.06, hold = 0.03, open = 0.11;
			bl = p < close ? (p / close) ** 2 : p < close + hold ? 1 : p < close + hold + open ? 1 - ((p - close - hold) / open) ** 0.7 : 0;
			if (p > close + hold + open) { blink.phase = blink.dbl ? -0.08 : -1; if (blink.dbl) { blink.dbl = false; blink.phase = 0 - 0.08; } }
		}
		const face = {};
		for (const k of FACE_KEYS) face[k] = 0;
		for (const [n, a] of Object.entries(actions)) {
			const w = a.getEffectiveWeight();
			if (w < 1e-3 || !meta[n]?.face) continue;
			for (const k of FACE_KEYS) { const v = faceValue(n, k); if (v != null) face[k] += v * w; }
		}
		// external face (e.g. a dance pose): blended in by weight; unknown keys are ignored silently
		if (faceOverride && faceOverride.w > 0) for (const k of FACE_KEYS) if (faceOverride.v[k] != null) face[k] += (faceOverride.v[k] - face[k]) * faceOverride.w;
		face.blink_L = Math.min(1, Math.max(face.blink_L, bl));
		face.blink_R = Math.min(1, Math.max(face.blink_R, bl * 0.97));
		if (actions.nap) { const w = Math.min(1, 1.3 * actions.nap.getEffectiveWeight()); face.blink_L = Math.max(face.blink_L, w); face.blink_R = Math.max(face.blink_R, w); } // (the clip leaves them a slit open)
		for (const k of FACE_KEYS) setMorph(k, face[k]);
		for (const s of ["L", "R"]) if (lids[s]) { const k = face[`blink_${s}`] ** 3; lids[s].eye.position.copy(lids[s].at).addScaledVector(lids[s].in, 0.0025 * k); lids[s].eye.scale.setScalar(1 - 0.45 * k); } // a shut eye is a flat disc: it draws back until only its edge shows, or from above it looks half open
		if (!hasMorph("blink_L") && !off.has("face")) {
			for (const s of ["L", "R"]) {
				const lid = bone(`lid_upper.${s}`);
				if (!lid) continue;
				rotateWorld(lid, _q1.setFromAxisAngle(V().set(1, 0, 0).applyQuaternion(wquat(root, Q())), 1.35 * face[`blink_${s}`]));
			}
		}
		S.face = face;

		// 9. ear + whisker springs from head acceleration (head-local)
		if (head && !off.has("ears")) {
			const hp = wpos(head, V());
			if (!headPrev.init) { headPrev.p.copy(hp); headPrev.init = true; }
			const v = hp.clone().sub(headPrev.p).divideScalar(Math.max(dt, 1e-4));
			const acc = v.clone().sub(headPrev.v).divideScalar(Math.max(dt, 1e-4)).clampLength(0, 30);
			headPrev.v.copy(v); headPrev.p.copy(hp);
			const rq = wquat(root, Q());
			const la = acc.applyQuaternion(rq.clone().invert()); // character frame: x right(left), y up, z fwd
			const right = V().set(1, 0, 0).applyQuaternion(rq), fw = V().set(0, 0, 1).applyQuaternion(rq);
			for (const s of ["L", "R"]) {
				const sg = s === "L" ? 1 : -1;
				const e1 = bone(`ear_01.${s}`), e2 = bone(`ear_02.${s}`);
				const o = ears[s].step(_v1.set(-la.z * 0.9 + la.y * 0.3, la.x * 0.6 * sg, 0), sdt);
				if (e1) {
					rotateWorld(e1, _q1.setFromAxisAngle(right, THREE.MathUtils.clamp(o.x, -0.5, 0.5)).multiply(_q2.setFromAxisAngle(fw, THREE.MathUtils.clamp(o.y, -0.4, 0.4) * sg)));
				}
				if (e2) rotateWorld(e2, _q1.setFromAxisAngle(right, THREE.MathUtils.clamp(o.x * 0.8, -0.5, 0.5)));
				const w = bone(`whiskers.${s}`);
				const wo = ears["w" + s].step(_v1.set(-la.y * 0.5 - la.z * 0.3, la.x * 0.3 * sg, 0), sdt);
				if (w) rotateWorld(w, _q1.setFromAxisAngle(right, THREE.MathUtils.clamp(wo.x, -0.3, 0.3)));
			}
		}

		// 8. tail verlet
		if (tail.on && !off.has("tail")) updateTail(sdt);
	}

	const BEND = [[2, 0.96], [4, 0.86], [8, 0.62]], STIFF = 0.22, FOLD = 0.68; // (FOLD: the most that one joint ever bends, rad)
	const climb = (q) => (q.y < root.position.y - 0.003 ? q.y + 0.016 : Math.max(q.y, root.position.y) + 0.02); // how high the next piece can lie, from one that is at q
	const laneFrom = (p) => { // how far along its lane the third joint is (the hips move about while it stays)
		const L = lane.line; let best = 1e9, at = 0, s = 0;
		for (let i = 1; i < Math.min(L.length, 7); i++) { const [ax, , az] = L[i - 1], dx = L[i][0] - ax, dz = L[i][2] - az, l = Math.hypot(dx, L[i][1] - L[i - 1][1], dz), u = Math.max(0, Math.min(1, ((p.x - ax) * dx + (p.z - az) * dz) / (dx * dx + dz * dz || 1))), d = Math.hypot(p.x - ax - dx * u, p.z - az - dz * u); if (d < best) { best = d; at = s + l * u; } s += l; }
		return at;
	};
	const laneAt = (s, u, out) => { // the point s along it; its end stirs a little
		const L = lane.line; let i = 1, l = 0; for (; i < L.length; i++) { l = Math.hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1], L[i][2] - L[i - 1][2]); if (s <= l || i === L.length - 1) break; s -= l; }
		if (i >= L.length) return null; const a = L[i - 1], b = L[i], k = s / (l || 1), dx = b[0] - a[0], dz = b[2] - a[2], q = 0.004 * u * u * u * Math.sin(lane.t * 0.9 + seed * 1.7) / (Math.hypot(dx, dz) || 1);
		return out.set(a[0] + dx * k + dz * q, a[1] + (b[1] - a[1]) * k, a[2] + dz * k - dx * q);
	};
	const _tH = V(), _tC = V(), _tW = V();
	const girthAt = (o, y) => { const P = o.prof, h = y - o.y0; if (h < P[0][0] - 0.004 || h > P[P.length - 1][0] + 0.003) return 0; for (let i = 1; i < P.length; i++) if (h <= P[i][0]) { const k = Math.max(0, (h - P[i - 1][0]) / (P[i][0] - P[i - 1][0])); return P[i - 1][1] + (P[i][1] - P[i - 1][1]) * k + 0.003; } return P[P.length - 1][1] + 0.003; }; // how wide a bowl is at a height
	function updateTail(dt) {
		const n = tailBones.length;
		const anim = [];
		for (let i = 0; i < n; i++) anim.push(wpos(tailBones[i], V()));
		// tip = last bone head + its direction * segment length
		const lastLen = anim[n - 1].distanceTo(anim[n - 2]);
		const tipDir = V().set(0, 1, 0).applyQuaternion(wquat(tailBones[n - 1], Q()));
		anim.push(anim[n - 1].clone().addScaledVector(tipDir, lastLen));
		const m = anim.length;
		if (tail.p.length !== m) {
			tail.p = anim.map((a) => a.clone());
			tail.pp = anim.map((a) => a.clone());
			tail.len = anim.slice(1).map((a, i) => a.distanceTo(anim[i]));
			if (lane?.w > 0.5) { let s = laneFrom(anim[2]); for (let i = 3; i < m; i++) if (laneAt(s += tail.len[i - 1], i / m, _v1)) { tail.p[i].copy(_v1); tail.pp[i].copy(_v1); } } // (it lies where it lay)
		}
		const g = -9.8 * dt * dt;
		const scale = root.getWorldScale(_v4).y;
		const lw = lane?.w || 0; let at = lw ? laneFrom(anim[2]) : 0;
		for (let i = 1; i < m; i++) {
			const p = tail.p[i], pp = tail.pp[i];
			const vel = _v1.copy(p).sub(pp).multiplyScalar(0.94 - 0.14 * lw); // air drag
			pp.copy(p);
			p.add(vel);
			p.y += g;
			// pull toward the animated pose: the clip steers the base and the tail's lateral
			// S-curve (bending stiffness in the horizontal plane), gravity owns the vertical
			const own = i <= 2 ? 1 : 1 - lw;
			const kh = i <= 2 ? 0.45 : own * (0.10 * Math.pow(1 - i / m, 0.8) + 0.02);
			const kv = i <= 2 ? 0.45 : own * (0.05 * Math.pow(1 - i / m, 1.5) + 0.003);
			if (lw > 0 && i > 2) laneAt(at += tail.len[i - 1], i / m, _v1) && p.addScaledVector(_v1.sub(p), lw * Math.min(0.2, 0.05 * (i - 2)));
			p.x += (anim[i].x - p.x) * kh;
			p.z += (anim[i].z - p.z) * kh;
			p.y += (anim[i].y - p.y) * kv;
		}
		tail.p[0].copy(anim[0]);
		tail.pp[0].copy(anim[0]);
		const r = 0.0035 * scale;
		for (let it = 0; it < 4; it++) {
			for (let i = 1; i < m; i++) {
				const a = tail.p[i - 1], b = tail.p[i];
				const d = _v1.copy(b).sub(a);
				const L = d.length() || 1e-6;
				const corr = (L - tail.len[i - 1]) / L;
				if (i === 1) b.addScaledVector(d, -corr);
				else { a.addScaledVector(d, corr * 0.5); b.addScaledVector(d, -corr * 0.5); }
			}
			// a tail does not fold: any three points in a row stay at least 96% as far apart as their two segments are
			// long (a bend of 33 deg), five in a row 86%. Without it a tail squeezed under a reared rat lay in a zigzag
			for (const [gap, open] of BEND) for (let i = gap; i < m; i++) {
				const a = tail.p[i - gap], b = tail.p[i];
				let least = 0;
				for (let k = i - gap; k < i; k++) least += tail.len[k];
				least *= open;
				const d = _v1.copy(b).sub(a), L = d.length() || 1e-6;
				if (L >= least) continue;
				d.multiplyScalar((least - L) / L);
				if (i === gap) b.add(d);
				else { b.addScaledVector(d, 0.65); a.addScaledVector(d, -0.35); }
			}
			// ... and it is springy: each joint is drawn to the line between its neighbours. That takes out the crimp (left,
			// right, left at every joint) that friction kept in the tail of a rat that sat back on it; long curves stay
			for (let i = 2; i < m - 1; i++) {
				const a = tail.p[i - 1], b = tail.p[i], c = tail.p[i + 1];
				_v1.copy(a).add(c).multiplyScalar(0.5).sub(b).multiplyScalar(STIFF);
				b.add(_v1);
				a.addScaledVector(_v1, i === 2 ? 0 : -0.5); c.addScaledVector(_v1, -0.5);
			}
			// ground collision with friction (the tail drags on the counter)
			for (let i = 1; i < m; i++) {
				const p = tail.p[i];
				// a wall, the drop behind the counter, or something taller than 2 cm in the way is gone round: the segment is
				// turned about its parent until it lies free, trying the side it took last time first. (Pulled straight back, or
				// lifted to the thing's top, the tail stood up behind the rat like an aerial.)
				if (i > 1) {
					const q = tail.p[i - 1], top = climb(q), bot = root.position.y - 0.16;
					const inside = (o, x, z, y) => {
						if (o.hx) { const X = x - o.ax, Z = z - o.az, u = Math.abs(X * o.c - Z * o.s) - o.hx, v = Math.abs(X * o.s + Z * o.c) - o.hz; return -(u > 0 || v > 0 ? Math.hypot(Math.max(u, 0), Math.max(v, 0)) : Math.max(u, v)); }
						const u = Math.max(0, Math.min(1, ((x - o.ax) * o.dx + (z - o.az) * o.dz) / (o.dx * o.dx + o.dz * o.dz || 1))); return (o.prof ? girthAt(o, y) : o.r) - Math.hypot(x - o.ax - o.dx * u, z - o.az - o.dz * u);
					};
					const shut = (x, z) => { for (const o of others) if (inside(o, x, z, p.y) > 0) return true; const y = ground(x, z, root.position.y); return y > top || y < bot || !!opts.solid?.(x, z, root.position.y + 0.03, root.position.y + 0.1); }; // (solid: a wall higher than the ground lookup goes, as the backsplash is behind the tomato board)
					// from above it hangs over the rim of a bowl, not down into it or through its side
					for (const o of others) if (o.prof) { const P = o.prof, lip = o.y0 + P[P.length - 1][0] + r * 0.8; if (q.y > lip - 0.004 && p.y < lip && p.y > lip - 0.045 && Math.hypot(p.x - o.ax, p.z - o.az) < P[P.length - 1][1] + 0.01) p.y = lip; }
					// where its root is in there, too, it is eased out to the nearest side
					for (const o of others) {
						const d = inside(o, p.x, p.z, p.y); if (d <= 0 || inside(o, q.x, q.z, q.y) <= 0) continue; const e = 5e-4, gx = inside(o, p.x - e, p.z, p.y) - inside(o, p.x + e, p.z, p.y), gz = inside(o, p.x, p.z - e, p.y) - inside(o, p.x, p.z + e, p.y), l = Math.hypot(gx, gz) || 1, m = Math.min(d + 1e-4, 0.005);
						p.x += gx / l * m; p.z += gz / l * m;
					}
					if (shut(p.x, p.z) && !shut(q.x, q.z)) {
						let dx = p.x - q.x, dz = p.z - q.z, l = Math.hypot(dx, dz); const len = tail.len[i - 1];
						if (l < 0.4 * len) { const o = tail.p[i - 2]; dx = q.x - o.x; dz = q.z - o.z; l = Math.hypot(dx, dz) || 1; }
						dx *= len / l; dz *= len / l;
						const side = tail.side || 1;
						for (const an of [0.35, 0.7, 1.05, 1.4, 1.75, -0.35, -0.7, -1.05, -1.4, -1.75, 2.2, -2.2]) {
							const c = Math.cos(an * side), s = Math.sin(an * side), x = q.x + dx * c - dz * s, z = q.z + dx * s + dz * c;
							if (shut(x, z)) continue;
							p.x = x; p.z = z; p.y = Math.min(p.y, q.y); if (an < 0) tail.side = -side;
							break;
						}
					}
				}
				// §24c: past the counter's back edge (the backsplash) the height lookup returns the floor and
				// the tail used to fall through the wall: a point over a drop of > 6 cm is pulled back toward
				// its parent until it is over the rat's own support again (3 cm: off the range's back ledge the tail hung
				// 5.5 cm down through the ledge's front face). A low drop (crate, grate, board: under 16 cm) it hangs over:
				// held on top of the crate, the chef's tail was wound into a coil
				const low = (q) => { const y = ground(q.x, q.z, root.position.y); return y < root.position.y - 0.16; };
				for (let k = 0; k < 4 && low(p); k++) { const a = tail.p[i - 1]; p.x = (p.x + a.x) * 0.5; p.z = (p.z + a.z) * 0.5; }
				// where it hangs over an edge, what stands beside it down there is no floor to be lifted onto
				if (i > 1) { const q = tail.p[i - 1], up = climb(q); for (let k = 0; k < 4 && ground(p.x, p.z, root.position.y) > up; k++) { p.x = (p.x + q.x) * 0.5; p.z = (p.z + q.z) * 0.5; } }
				let gy = ground(p.x, p.z, root.position.y) + r * (1 - i / m * 0.6);
				for (const o of lying) { const L2 = o.dx * o.dx + o.dz * o.dz || 1, u = ((p.x - o.ax) * o.dx + (p.z - o.az) * o.dz) / L2; if (u < -0.03 || u > 1.03) continue; const c = Math.max(0, Math.min(1, u)), off = Math.abs((p.x - o.ax) * o.dz - (p.z - o.az) * o.dx) / Math.sqrt(L2); if (off < o.w + 0.008) gy = Math.max(gy, o.ay + o.dy * c + o.h + r); }
				if (i > 1) { const q = tail.p[i - 1]; for (const u of [0.25, 0.5, 0.75]) { const y = q.y + (p.y - q.y) * u, v = u - Math.min(0.24, 0.007 / tail.len[i - 1]), gx = q.x + (p.x - q.x) * v, gz = q.z + (p.z - q.z) * v, e = Math.min(p.y, q.y) < root.position.y - 0.003 ? 0.006 : 0; let g = Math.max(ground(q.x + (p.x - q.x) * u, q.z + (p.z - q.z) * u, root.position.y), ground(gx, gz, root.position.y)); if (e) g = Math.max(g, ground(gx + e, gz, root.position.y), ground(gx - e, gz, root.position.y), ground(gx, gz + e, root.position.y), ground(gx, gz - e, root.position.y)); if (g > climb(q)) continue; g += r * 0.8; if (g > y && g < y + 0.03) gy = Math.max(gy, p.y + (g - y) / u); } } // it goes over the edge of a board or a lid, not through its corner
				if (p.y < gy) {
					p.y = gy;
					const pp = tail.pp[i];
					pp.x += (p.x - pp.x) * 0.35;
					pp.z += (p.z - pp.z) * 0.35;
				}
			}
		}
		// whatever it was pushed into: no joint is a corner. From the root out every piece turns by FOLD at the most and stays on the
		// floor; then a corner at the foot of a slope is lifted to where the slope runs out, and the same again
		const floorAt = (p, i) => ground(p.x, p.z, root.position.y) + r * (1 - i / m * 0.6);
		for (let it = 0; it < 12; it++) {
			let bad = false;
			for (let i = 2; i < m; i++) {
				const q = tail.p[i - 1], p = tail.p[i], l = tail.len[i - 1], a = _v1.copy(q).sub(tail.p[i - 2]), b = _v2.copy(p).sub(q), an = a.angleTo(b);
				if (an > FOLD) { const ax = a.clone().cross(b); if (ax.lengthSq() < 1e-14) ax.set(0, 1, 0); p.copy(q).add(a.applyAxisAngle(ax.normalize(), FOLD).setLength(l)); } // (straight back on itself: to the side)
				else if (it) p.copy(q).add(b.setLength(l)); else continue;
				const gy = floorAt(p, i); if (p.y >= gy || gy >= climb(q)) continue;
				const dy = Math.max(-l * 0.9, Math.min(l * 0.9, gy - q.y)), h = Math.hypot(p.x - q.x, p.z - q.z) || 1e-6, k = Math.sqrt(l * l - dy * dy) / h; p.set(q.x + (p.x - q.x) * k, q.y + dy, q.z + (p.z - q.z) * k);
			}
			for (let i = m - 2; i > 1; i--) {
				const a = tail.p[i - 1], b = tail.p[i], c = tail.p[i + 1]; if (_v1.copy(b).sub(a).angleTo(_v2.copy(c).sub(b)) < FOLD * 1.15) continue;
				bad = true; const up = (a.y + c.y) / 2 - b.y; if (up > 0) b.y += up * 0.6;
			}
			if (!bad) break;
		}
		// write bones: align each bone's direction with its particle segment, base to tip
		// (one pass: each bone's world matrix is made once, from its parent's finished one)
		for (let i = 0; i < n; i++) {
			const b = tailBones[i];
			b.matrixWorld.multiplyMatrices(b.parent.matrixWorld, b.matrix);
			const h = _tH.setFromMatrixPosition(b.matrixWorld);
			const cur = i + 1 < n ? _tC.copy(tailBones[i + 1].position).applyMatrix4(b.matrixWorld).sub(h).normalize() : _tC.set(0, 1, 0).applyQuaternion(wquat(b, _q2));
			const want = _tW.copy(tail.p[i + 1]).sub(h).normalize();
			if (cur.dot(want) < 0.99999) {
				wquat(b.parent, _rwP);
				b.quaternion.premultiply(_rwL.copy(_rwP).invert().multiply(_q1.setFromUnitVectors(cur, want)).multiply(_rwP));
				b.updateMatrix();
				b.matrixWorld.multiplyMatrices(b.parent.matrixWorld, b.matrix);
			}
		}
		for (const b of tailBones) for (const c of b.children) if (!tailBones.includes(c)) c.updateMatrixWorld(true);
	}

	var faceOverride = null;
	return {
		mixer, play, setLayer, setClips, update, reset,
		get current() { return current; },
		clipTime: () => currentAction?.time ?? 0,
		action: (n) => actions[n],
		has: (n) => !!clipByName[n],
		addClips(list) { for (const c of list) clipByName[c.name] ||= c; }, // (the dance moves, which come later)
		// a pose looked at in passing (stage.js measures paws with it). What it leaves on the bones is the clean pose from here
		// on: the mixer writes only what changed since it last wrote, and would leave a mixture of two poses otherwise
		probe(clip, time) { setClips([{ name: clip, time, weight: 1 }]); mixer.update(0); saveClean(); },
		poseOnly() { mixer.update(0); root.updateMatrixWorld(true); }, // the clip pose at the set times, no IK/sim (bake-time contact checks)
		lookAt(p) { look.target = p ? (look.target || V()).copy(p) : null; },
		setClear(list) { clear.list = list; }, // [{x, z, r, y0, y1}]: upright cylinders (world) the head stays out of
		setHandTarget(side, p, w = 1, lean = false) { handTargets[side] = p ? { p: p.clone(), w, lean } : null; },
		// how far a paw is from what it reaches for (null: it does not); for the checker
		missed(side) { const h = handTargets[side], b = bone(`prop.${side}`) || bone(`hand.${side}`); return h?.w >= 0.99 && b ? wpos(b, V()).distanceTo(h.p) : null; },
		setGrasp(side, w = 0, axis = null, curl = 1) { grasp[side] = w > 0 ? { w, axis: axis?.clone() ?? null, curl } : null; }, // it holds a shaft along `axis` (world), or has the palm under something (no axis)
		setHandShift(d) { handShift = d ? d.clone().clampLength(0, 0.07) : null; handTurn = null; },
		// the tool is not where the clip has it (from: place and turn in the clip; to: as it is): the paws stay where they are on it
		setHandGrip(fromP, fromQ, toP, toQ) { const q = toQ.clone().multiply(fromQ.clone().invert()); handShift = null; handTurn = fromP.distanceToSquared(toP) > 1e-7 || Math.abs(q.w) < 0.99999 ? { from: fromP.clone(), to: toP.clone(), q } : null; },
		setOthers(list) { others = list; },
		setLying(list) { lying = list; },
		setTailWay(line, w = 0, t = 0) { lane = line && w > 0 ? { line, w, t } : null; },
		tailLine() { return tail.p; }, // where its tail lay last (world)
		setPlanting(on) { plantEnabled = on; },
		setStride(v) { if (v && !stride) { strideDir.x = v.x; strideDir.z = v.z; } stride = v; },
		setFace(v, w = 1) { faceOverride = v ? { v, w } : null; },
		bone,
		state: S,
		meta,
	};
}
