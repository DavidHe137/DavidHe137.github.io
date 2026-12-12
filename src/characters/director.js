// Director: the brigade's choreography (animation track, SPEC §4/§9/§10).
//
// API
//   import { createDirector } from "./characters/director.js";
//   const director = await createDirector({
//     scene,                       // THREE.Scene (slices / leaves / stand-in props are added here)
//     rats,                        // { chef, chopper, porter_a, porter_b, herb, reader } — rat.glb clones
//                                  //   already in the scene (SkeletonUtils.clone). Director owns their
//                                  //   root position/rotation (never scale).
//     anims,                       // loaded rat_anims.glb (GLTF result)
//     props,                       // optional { knife, spoon, zucchini, slice, basil_leaf, cheese, recipe_card }
//                                  //   dyn_* Object3Ds; stand-ins are used for anything missing
//     stands,                      // optional { chef, reader, … } Object3Ds with a socket_stand_top child
//     layout,                      // optional overrides of DEFAULT_LAYOUT (station positions, path)
//     surfaces,                    // optional [{ x:[a,b], z:[a,b], top }] support boxes (ground lookup)
//     quality = "high", seed = 7,
//   });
//   director.update(dt)            // advance the master clock (loops every director.duration seconds)
//   director.setTime(t)            // jump to t deterministically (re-simulates springs from t-2.5 s)
//   director.setLookTarget(v|null) // reader (and a glance from the chef) look at a world point, e.g. a hovered poster
//   director.duration              // master loop length (s)
//   director.layout, director.rigs // resolved station layout and per-rat rig.js instances
//
// Everything is a pure function of the master time t except the secondary dynamics in
// rig.js (tail, ears, springs), which are warmed up on setTime. Clip times and weights are
// computed per segment (no mixer state), events (knife contact, leaf release) are
// pre-scanned from the timeline, and slice / leaf physics are pre-integrated, so `?t=`
// screenshots are exact.
import * as THREE from "three";
import { createRig, readAnimMeta, retargetClips, rng, boneKey, propCorrection } from "./rig.js";

const T = 48; // master loop (s)
const COUNTER = 0.92;
const smooth = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));

export const DEFAULT_LAYOUT = {
	counterY: COUNTER,
	// yaw: radians about +Y, 0 = facing +Z (toward the default camera). Positions match
	// props.glb (board, crate, matchbox, basil sockets); stands passed in override them.
	chopper: { pos: [-0.422, COUNTER, -0.478], yaw: -0.1 }, // behind the board, on the zucchini's cut line
	chef: { pos: [0.775, COUNTER + 0.125, -0.17], yaw: Math.PI / 2 }, // on the crate, pot centre 0.145 m ahead
	herb: { pos: [-0.165, 1.0, -0.765], yaw: -0.45 }, // on the sill beside the basil (to its right), clear of the pot
	reader: { pos: [0.5, COUNTER + 0.034, -0.46], yaw: 0.314 }, // stand_reader top
	// porters' closed loop: from the jars, forward round the eggplant, along the front of the
	// board (delivery), U-turn by the front edge, back along the front, up to the jars
	path: { points: [[-0.80, -0.40], [-0.80, -0.20], [-0.72, -0.105], [-0.55, -0.10], [-0.43, -0.10], [-0.39, -0.065], [-0.43, -0.035], [-0.62, -0.035], [-0.86, -0.045], [-0.90, -0.16], [-0.88, -0.36]], deliverX: -0.47 },
	gap: 0.078, // porter spacing along the path
};

// ---------------------------------------------------------------------------------
// stand-ins in the tool-frame convention (origin = grip, +Y = toward tip, +Z = spine/bowl up)
// ---------------------------------------------------------------------------------
export function makeStandIns() {
	const wood = new THREE.MeshStandardMaterial({ color: "#6b4426", roughness: 0.55 });
	const steel = new THREE.MeshStandardMaterial({ color: "#c9ccd1", roughness: 0.22, metalness: 1 });
	const out = {};
	{
		const g = new THREE.Group();
		const h = new THREE.Mesh(new THREE.CapsuleGeometry(0.0055, 0.07, 4, 12), wood);
		h.position.y = -0.022;
		const s = new THREE.Shape();
		s.moveTo(0.022, -0.004); s.lineTo(0.03, -0.034); s.lineTo(0.11, -0.033); s.quadraticCurveTo(0.128, -0.03, 0.135, -0.006); s.lineTo(0.022, -0.001); s.closePath();
		const bg = new THREE.ExtrudeGeometry(s, { depth: 0.0012, bevelEnabled: false });
		bg.translate(0, 0, -0.0006);
		bg.applyMatrix4(new THREE.Matrix4().makeBasis(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1), new THREE.Vector3(1, 0, 0)));
		g.add(h, new THREE.Mesh(bg, steel));
		out.knife = g;
	}
	{
		const g = new THREE.Group();
		const h = new THREE.Mesh(new THREE.CapsuleGeometry(0.0036, 0.13, 4, 10), wood);
		h.position.y = 0.02;
		const bowl = new THREE.Mesh(new THREE.SphereGeometry(0.014, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), wood);
		bowl.scale.set(1, 0.4, 1.4);
		bowl.rotation.x = Math.PI;
		bowl.position.set(0, 0.11, 0.0);
		g.add(h, bowl);
		out.spoon = g;
	}
	const zg = new THREE.CapsuleGeometry(0.018, 0.16, 6, 20).rotateZ(Math.PI / 2);
	out.zucchini = new THREE.Mesh(zg, new THREE.MeshStandardMaterial({ color: "#2f5a22", roughness: 0.45, side: THREE.DoubleSide }));
	out.slice = new THREE.Mesh(new THREE.CylinderGeometry(0.0175, 0.0175, 0.004, 22).rotateZ(Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#dfe7a6", roughness: 0.5 }));
	{
		const g = new THREE.Group();
		const c = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.045, 0.034, 3, 1, false, 0, Math.PI / 3).rotateY(-Math.PI / 6 - Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#f2c94c", roughness: 0.5, side: THREE.DoubleSide }));
		c.position.x = -0.022;
		g.add(c);
		out.cheese = g;
	}
	{
		const sh = new THREE.Shape();
		sh.moveTo(0, 0); sh.quadraticCurveTo(0.008, 0.01, 0, 0.026); sh.quadraticCurveTo(-0.008, 0.01, 0, 0);
		const geo = new THREE.ShapeGeometry(sh, 6).rotateX(-Math.PI / 2);
		out.basil_leaf = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: "#3f8f2f", roughness: 0.5, side: THREE.DoubleSide }));
	}
	// same convention as props.glb dyn_recipe_card: card in the XY plane facing +Z, bottom edge at y=0
	out.recipe_card = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.056).translate(0, 0.028, 0), new THREE.MeshStandardMaterial({ color: "#f4ecd8", roughness: 0.8, side: THREE.DoubleSide }));
	{
		const g = new THREE.Group();
		const copper = new THREE.MeshStandardMaterial({ color: "#b8693d", roughness: 0.3, metalness: 1, side: THREE.DoubleSide });
		const wall = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.072, 0.085, 40, 1, true), copper);
		wall.position.y = 0.0425;
		const stew = new THREE.Mesh(new THREE.CircleGeometry(0.073, 40).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: "#a0431c", roughness: 0.25 }));
		stew.position.y = 0.05;
		g.add(wall, stew);
		out.pot = g;
	}
	out.board = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.018, 0.17), new THREE.MeshStandardMaterial({ color: "#b98a5a", roughness: 0.6 }));
	out.crate = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.028, 0.08), wood);
	out.matchbox = new THREE.Mesh(new THREE.BoxGeometry(0.053, 0.015, 0.036), new THREE.MeshStandardMaterial({ color: "#c0392b", roughness: 0.7 }));
	for (const o of Object.values(out)) o.traverse((m) => { if (m.isMesh) m.castShadow = m.receiveShadow = true; });
	return out;
}

// dyn_* nodes from props.glb use: origin = grip, +Z toward the tip/bowl, +Y = spine/up.
// The clips' tool frame uses +Y toward the tip and +Z = spine. adoptProp() wraps a dyn node
// in a holder group whose local frame is the clip convention.
const _basis = (x, y, z) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(new THREE.Vector3(...x), new THREE.Vector3(...y), new THREE.Vector3(...z)));
export const PROP_AXES = {
	knife: _basis([-1, 0, 0], [0, 0, 1], [0, 1, 0]),
	spoon: _basis([-1, 0, 0], [0, 0, 1], [0, 1, 0]),
	slice: _basis([0, 1, 0], [1, 0, 0], [0, 0, -1]), // disc axis +Y -> +X
};
export function adoptProp(name, node) {
	if (!node) return null;
	const h = new THREE.Group();
	h.name = "holder_" + name;
	node.position.set(0, 0, 0);
	node.quaternion.copy(PROP_AXES[name] || new THREE.Quaternion());
	node.scale.set(1, 1, 1);
	node.updateMatrixWorld(true);
	if (name === "zucchini") {
		// centre the zucchini on its bounding box (the director slides it along local X)
		const b = new THREE.Box3().setFromObject(node);
		node.position.sub(b.getCenter(new THREE.Vector3()));
	}
	h.add(node);
	h.traverse((m) => { if (m.isMesh) m.castShadow = m.receiveShadow = true; });
	return h;
}

// sample a per-frame tool track ([px,py,pz,qx,qy,qz,qw] per frame, relative to the prop bone)
const _q0 = new THREE.Quaternion(), _q1 = new THREE.Quaternion();
export function sampleTool(tool, t, fps = 30, loop = true, target = new THREE.Matrix4()) {
	const fr = tool.frames;
	let f = t * fps;
	const n = fr.length - 1;
	if (loop) f = ((f % n) + n) % n;
	f = Math.max(0, Math.min(n - 1e-4, f));
	const i = Math.floor(f), a = f - i, A = fr[i], B = fr[i + 1];
	_q0.set(A[3], A[4], A[5], A[6]);
	_q1.set(B[3], B[4], B[5], B[6]);
	_q0.slerp(_q1, a);
	target.compose(new THREE.Vector3(A[0] + (B[0] - A[0]) * a, A[1] + (B[1] - A[1]) * a, A[2] + (B[2] - A[2]) * a), _q0, new THREE.Vector3(1, 1, 1));
	return target;
}

// ---------------------------------------------------------------------------------
// timeline helpers
// ---------------------------------------------------------------------------------
// seg: { clip, t0, t1, fade, tau(t) -> clip time }
function sequence(list, meta, total = T) {
	// list items: [clip, seconds | {loops}, opts]; the last item stretches to fill `total`
	const segs = [];
	let t = 0;
	list.forEach(([clip, dur, o = {}], i) => {
		const L = meta[clip]?.length || 1;
		let d = typeof dur === "object" ? dur.loops * L / (o.ts || 1) : dur;
		if (i === list.length - 1) d = total - t;
		const t0 = t, ts = o.ts || 1, off = o.offset || 0;
		segs.push({ clip, t0, t1: t0 + d, fade: o.fade ?? 0.35, tau: o.tau || ((tt) => (tt - t0) * ts + off), ...o });
		t += d;
	});
	return segs;
}

function clipsAt(segs, t) {
	t = ((t % T) + T) % T;
	let i = segs.findIndex((s) => t >= s.t0 && t < s.t1);
	if (i < 0) i = segs.length - 1;
	const s = segs[i];
	const out = [];
	const w = s.fade > 0 ? smooth((t - s.t0) / s.fade) : 1;
	out.push({ name: s.clip, time: s.tau(t), weight: w, seg: s });
	if (w < 1) {
		const p = segs[(i - 1 + segs.length) % segs.length];
		const tp = i === 0 ? t + T : t;
		out.push({ name: p.clip, time: p.tau(tp), weight: 1 - w, seg: p });
	}
	return out;
}

// ---------------------------------------------------------------------------------
// porters' closed path along the back of the counter
// ---------------------------------------------------------------------------------
function makePath({ points }) {
	const curve = new THREE.CatmullRomCurve3(points.map(([x, z]) => new THREE.Vector3(x, 0, z)), true, "centripetal");
	const pts = curve.getSpacedPoints(800);
	const cum = [0];
	for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + pts[i].distanceTo(pts[i - 1]));
	const length = cum[cum.length - 1];
	function at(s) {
		s = ((s % length) + length) % length;
		let lo = 0, hi = cum.length - 1;
		while (hi - lo > 1) { const m = (lo + hi) >> 1; if (cum[m] <= s) lo = m; else hi = m; }
		const a = (s - cum[lo]) / (cum[hi] - cum[lo] || 1);
		const p = pts[lo].clone().lerp(pts[hi], a);
		// heading from a short look-ahead keeps the turn smooth
		const q = pts[Math.min(hi + 6, pts.length - 1)], r = pts[Math.max(lo - 6, 0)];
		const d = q.clone().sub(r).normalize();
		return { p, yaw: Math.atan2(d.x, d.z) };
	}
	// first arc length at which the path's x passes `x` (scanning forward from s0)
	function sAtX(x, s0 = 0) {
		for (let s = s0; s < s0 + length; s += 0.002) if (at(s).p.x >= x) return s;
		return s0;
	}
	return { at, length, sAtX };
}

// ---------------------------------------------------------------------------------
// falling-leaf model: quadratic drag, lift from the leaf's tilt makes it glide and rock
// (a 2D "falling paper" pendulum in the plane of travel), plus a slow spin.
// ---------------------------------------------------------------------------------
function simulateLeaf(p0, v0, ground, R, dur = 5, hz = 120) {
	const p = p0.clone(), v = v0.clone();
	let th = (R() - 0.5) * 0.6, om = (R() - 0.5) * 6; // tilt about the travel-horizontal axis
	let spin = R() * 6.28, spinRate = (R() - 0.5) * 5;
	const samples = [];
	const dt = 1 / hz;
	let landed = false, restY = 0;
	const flat = new THREE.Quaternion();
	for (let i = 0; i < dur * hz; i++) {
		if (!landed) {
			const hv = new THREE.Vector3(v.x, 0, v.z);
			const hs = hv.length();
			const dir = hs > 1e-4 ? hv.clone().divideScalar(hs) : new THREE.Vector3(Math.cos(spin), 0, Math.sin(spin));
			const speed = v.length();
			// path angle and angle of attack
			const gamma = Math.atan2(v.y, hs);
			const aoa = th - gamma;
			const drag = 6 + 22 * Math.abs(Math.sin(aoa)); // broadside falls are draggy
			const lift = 9 * Math.sin(2 * aoa);
			const ax = -drag * speed * Math.cos(gamma) + lift * speed * -Math.sin(gamma) * 0.5;
			const ay = -9.8 - drag * speed * Math.sin(gamma) + lift * speed * Math.cos(gamma) * 0.5;
			const acc = dir.clone().multiplyScalar(ax);
			acc.y = ay;
			// restoring torque toward flat with pitch-up from airflow (pendulum-like rocking)
			const alpha = -40 * Math.sin(th) - 2.5 * om + 18 * speed * Math.sin(aoa) * Math.sign(hs + 1e-6);
			om += alpha * dt;
			th += om * dt;
			th = THREE.MathUtils.clamp(th, -1.2, 1.2);
			v.addScaledVector(acc, dt);
			p.addScaledVector(v, dt);
			spin += spinRate * dt;
			const gy = ground(p.x, p.z) + 0.0006;
			if (p.y <= gy) { p.y = gy; landed = true; restY = gy; v.set(0, 0, 0); }
			const tilt = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(-dir.z, 0, dir.x), th);
			flat.setFromAxisAngle(new THREE.Vector3(0, 1, 0), spin).premultiply(tilt);
		} else {
			// settle flat with a little rock
			th *= 0.9; om = 0;
			const tilt = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), th);
			flat.setFromAxisAngle(new THREE.Vector3(0, 1, 0), spin).premultiply(tilt);
		}
		if (i % (hz / 60) === 0) samples.push([p.x, p.y, p.z, flat.x, flat.y, flat.z, flat.w]);
	}
	return samples;
}

// zucchini slice: topples from upright onto the board about its bottom edge, bounces,
// slides a little away from the blade
function simulateSlice(R) {
	const hz = 120, dt = 1 / hz, out = [];
	let th = 0.02 + R() * 0.03, om = 0.8 + R() * 0.8; // radians from upright, pushed off by the blade
	let slide = 0, sv = 0.02 + R() * 0.02;
	const rr = 0.0175, g = 9.8;
	for (let i = 0; i < 1.2 * hz; i++) {
		const alpha = (g / (rr * 1.6)) * Math.sin(th);
		om += alpha * dt;
		th += om * dt;
		if (th >= Math.PI / 2) { th = Math.PI / 2; om = -om * 0.28; if (Math.abs(om) < 0.3) om = 0; }
		slide += sv * dt;
		sv *= 0.94;
		if (i % 2 === 0) out.push([th, slide]);
	}
	return out;
}

// ---------------------------------------------------------------------------------
export async function createDirector(opts) {
	const { scene, rats, anims, props = {}, stands = {}, quality = "high", seed = 7 } = opts;
	const layout = structuredClone(DEFAULT_LAYOUT);
	Object.assign(layout, opts.layout || {});
	const R = rng(seed);
	const meta = readAnimMeta(anims);
	const standins = makeStandIns();
	const P = {};
	for (const k of ["knife", "spoon", "zucchini", "slice", "basil_leaf", "cheese", "recipe_card"]) P[k] = props[k] ? adoptProp(k, props[k]) : standins[k];
	const counter = layout.counterY;

	// stations from stand sockets when provided
	for (const [id, st] of Object.entries(stands)) {
		const s = st?.getObjectByName?.("socket_stand_top") || st;
		if (!s || !layout[id]) continue;
		s.updateWorldMatrix(true, false);
		const p = s.getWorldPosition(new THREE.Vector3());
		const off = { chef: [0.01, 0, 0] }[id] || [0, 0, 0]; // chef stands at the pot side of the crate
		layout[id].pos = [p.x + off[0], p.y + off[1], p.z + off[2]];
		if (id === "reader") layout[id].yaw = new THREE.Euler().setFromQuaternion(s.getWorldQuaternion(new THREE.Quaternion()), "YXZ").y;
	}

	// support surfaces for feet / tail / falling things
	const surfaces = opts.surfaces || [
		{ x: [-2.0, 2.0], z: [-0.64, 0.0], top: counter },
		{ x: [-2.0, 0.35], z: [-0.8, -0.64], top: 1.0 },
	];
	const ch = layout.chopper;
	const chopRoot = new THREE.Object3D();
	chopRoot.position.set(...ch.pos);
	chopRoot.rotation.y = ch.yaw;
	chopRoot.updateMatrixWorld(true);
	const BT = meta.chop?.board ?? 0.018;
	const boardC = new THREE.Vector3(0.07, 0, (meta.chop?.cutFwd ?? 0.17) - 0.01).applyMatrix4(chopRoot.matrixWorld);
	if (!opts.surfaces) {
		surfaces.push({ x: [ch.pos[0] - 0.3, ch.pos[0] + 0.3], z: [ch.pos[2] - 0.3, ch.pos[2] + 0.3], top: counter, local: chopRoot, box: { x: [-0.10, 0.24], z: [0.05, 0.31] }, topLocal: counter + BT });
		const c = layout.chef.pos, r = layout.reader.pos;
		surfaces.push({ x: [c[0] - 0.05, c[0] + 0.05], z: [c[2] - 0.04, c[2] + 0.04], top: c[1] });
		surfaces.push({ x: [r[0] - 0.03, r[0] + 0.03], z: [r[2] - 0.022, r[2] + 0.022], top: r[1] });
	}
	const _lp = new THREE.Vector3();
	const chopInv = chopRoot.matrixWorld.clone().invert();
	function ground(x, z) {
		let best = 0;
		for (const s of surfaces) {
			if (s.box) {
				_lp.set(x, 0, z).applyMatrix4(chopInv);
				if (_lp.x >= s.box.x[0] && _lp.x <= s.box.x[1] && _lp.z >= s.box.z[0] && _lp.z <= s.box.z[1]) best = Math.max(best, s.topLocal);
			}
			if (x >= s.x[0] && x <= s.x[1] && z >= s.z[0] && z <= s.z[1]) best = Math.max(best, s.top);
		}
		return best;
	}

	// stand-in static props only when the scene has none (asset viewer / animation previews)
	if (opts.standinStatics) {
		standins.board.position.set(boardC.x, counter + BT / 2, boardC.z);
		standins.board.rotation.y = ch.yaw;
		const pot = standins.pot;
		pot.position.set(0.93, layout.chef.pos[1] - 0.1, -0.17);
		pot.scale.set(1.48, 2.0, 1.48);
		const ch_ = layout.chef.pos[1] - counter;
		standins.crate.scale.set(1.2, ch_ / 0.028, 1.6);
		standins.crate.position.set(layout.chef.pos[0] - 0.02, counter + ch_ / 2, layout.chef.pos[2]);
		standins.matchbox.scale.set(1, (layout.reader.pos[1] - counter) / 0.015, 1);
		standins.matchbox.position.set(layout.reader.pos[0], (layout.reader.pos[1] + counter) / 2, layout.reader.pos[2]);
		standins.matchbox.rotation.y = layout.reader.yaw;
		if (opts.standinStatics === "chef") scene.add(pot, standins.crate);
		else scene.add(standins.board, pot, standins.crate, standins.matchbox);
	}

	// ---------- rigs ----------
	const ids = ["chef", "chopper", "porter_a", "porter_b", "herb", "reader"].filter((k) => rats[k]);
	const rigs = {};
	const propCorr = {};
	for (const id of ids) {
		const root = rats[id];
		root.updateMatrixWorld(true);
		propCorr[id] = { L: propCorrection(anims.scene, root, "L"), R: propCorrection(anims.scene, root, "R") };
		const clips = retargetClips(anims.animations, anims.scene, root);
		const fixed = layout[id];
		rigs[id] = createRig(root, { clips, meta, quality, disable: opts.disable, seed: ids.indexOf(id) + seed * 10, ground, breathRate: id === "reader" ? 0.8 : id === "herb" ? 1.25 : 1 });
		if (fixed) { root.position.set(...fixed.pos); root.rotation.set(0, fixed.yaw, 0); }
	}

	// ---------- schedules ----------
	const Lc = (n) => meta[n]?.length || 1;
	const sched = {};
	// chef: stir, lean in to sniff (spoon left in the pot), stir, taste, stir
	sched.chef = sequence([
		["stir", { loops: 7 }, { fade: 0.4 }],
		["sniff", { loops: 1 }, { fade: 0.35 }],
		["stir", { loops: 8 }, { fade: 0.4 }],
		["taste", { loops: 1 }, { fade: 0.35 }],
		["stir", 0, { fade: 0.4 }],
	], meta);
	// chopper: chop runs start/end with the knife resting on the board (clip time 0.2 s)
	const CH0 = 0.2;
	sched.chopper = sequence([
		["chop", { loops: 11 }, { offset: CH0, fade: 0.3 }],
		["idle", 4.0, { fade: 0.45, offset: 1.0 }],
		["chop", { loops: 15 }, { offset: CH0, fade: 0.3 }],
		["look_around", 3.5, { fade: 0.45, offset: 0.4 }],
		["chop", { loops: 4 }, { offset: CH0, fade: 0.3 }],
		["idle_breathe", 0, { fade: 0.45 }],
	], meta);
	// herb
	sched.herb = sequence([
		["pluck_toss", { loops: 3 }, { fade: 0.3 }],
		["look_around", 5.0, { fade: 0.5 }],
		["pluck_toss", { loops: 4 }, { fade: 0.4 }],
		["idle", 4.0, { fade: 0.5 }],
		["pluck_toss", { loops: 3 }, { fade: 0.4 }],
		["idle_breathe", 0, { fade: 0.5 }],
	], meta);
	// reader: 10 read/point cycles per loop; a point lands as the porters set the cheese down
	const rpL = Lc("read_point") * 0.96;
	sched.reader = [{ clip: "read_point", t0: 0, t1: T, fade: 0, tau: (t) => (t / 0.96 + 1.0) }];

	// porters: path distance of the leading rat s(t), piecewise; clips phase-locked to distance
	const path = makePath(layout.path);
	const vC = meta.carry_walk?.rootSpeed || 0.075;
	const cycC = Lc("carry_walk");
	const st = meta.carry_stumble?.rootSpeedCurve || [];
	const stumbleDist = (u) => { // distance covered u seconds into the stumble
		let d = 0; const f = Math.min(u * 30, st.length - 1);
		for (let i = 0; i < Math.floor(f); i++) d += (st[i] + st[i + 1]) / 60;
		const i = Math.floor(f), a = f - i; if (i + 1 < st.length) d += (st[i] + (st[i] + (st[i + 1] - st[i]) * a)) / 2 * (a / 30);
		return d;
	};
	const stumbleLen = Lc("carry_stumble"), stumbleTotal = stumbleDist(stumbleLen);
	const gap = layout.gap;
	const s0 = gap + 0.01; // start: both rats at the jars, the rear one at the path origin
	const arrive1S_pre = (from) => path.sAtX(layout.path.deliverX, from);
	const pick1 = 4.2, go1 = 5.2;
	const stumbleAt = go1 + Math.max(1, Math.round(((arrive1S_pre(s0) - s0) * 0.35) / vC / cycC)) * cycC; // on a left-foot contact
	const sStum = s0 + (stumbleAt - go1) * vC;
	const arrive1S = path.sAtX(layout.path.deliverX, s0); // front porter stops in front of the board
	if (sStum + stumbleTotal > arrive1S - 0.05) console.warn("director: stumble runs past the delivery point");
	const arrive1 = stumbleAt + stumbleLen + (arrive1S - sStum - stumbleTotal) / vC;
	const down1 = arrive1, pick2 = 19.0, go2 = 20.0;
	const arrive2S = s0 + path.length; // all the way round, back to the jars
	const arrive2 = go2 + (arrive2S - arrive1S) / vC;
	const PT = { pick1, go1, stumbleAt, arrive1, pick2, go2, arrive2 };
	function sFront(t) {
		if (t < go1) return s0;
		if (t < stumbleAt) return s0 + (t - go1) * vC;
		if (t < stumbleAt + stumbleLen) return sStum + stumbleDist(t - stumbleAt);
		if (t < arrive1) return sStum + stumbleTotal + (t - stumbleAt - stumbleLen) * vC;
		if (t < go2) return arrive1S;
		if (t < arrive2) return arrive1S + (t - go2) * vC;
		return arrive2S;
	}
	// ease the stops: last 0.35 s of each walk decelerates (cadence follows distance)
	const sEase = (t) => sFront(t);
	const carryTau = (sOf, start, phase) => (t) => (sOf(t) - start) / vC + phase;
	sched.porter_a = [
		{ clip: "idle", t0: 0, t1: pick1, fade: 0.5, tau: (t) => t + 0.3 },
		{ clip: "carry_walk", t0: pick1, t1: stumbleAt, fade: 0.9, tau: (t) => Math.max(0, sFront(t) - s0) / vC },
		{ clip: "carry_stumble", t0: stumbleAt, t1: stumbleAt + stumbleLen, fade: 0.08, tau: (t) => t - stumbleAt },
		{ clip: "carry_walk", t0: stumbleAt + stumbleLen, t1: arrive1, fade: 0.12, tau: (t) => (sFront(t) - sStum - stumbleTotal) / vC },
		{ clip: "look_around", t0: arrive1, t1: pick2, fade: 0.8, tau: (t) => t - arrive1 + 0.2 },
		{ clip: "carry_walk", t0: pick2, t1: arrive2, fade: 0.9, tau: (t) => (sFront(t) - arrive1S) / vC },
		{ clip: "idle_breathe", t0: arrive2, t1: 37, fade: 0.8, tau: (t) => t - arrive2 },
		{ clip: "look_around", t0: 37, t1: 42.5, fade: 0.6, tau: (t) => t - 37 + 2.4 },
		{ clip: "idle", t0: 42.5, t1: T, fade: 0.6, tau: (t) => t - 42.5 },
	];
	const sRear = (t) => sFront(t) - gap;
	const ph = cycC * 0.5; // rear rat steps half a cycle out of phase (no twinning)
	sched.porter_b = [
		{ clip: "idle_breathe", t0: 0, t1: pick1 + 0.15, fade: 0.5, tau: (t) => t + 2 },
		{ clip: "carry_walk", t0: pick1 + 0.15, t1: arrive1, fade: 0.9, tau: (t) => (sRear(t) - (s0 - gap)) / vC + ph },
		{ clip: "idle", t0: arrive1, t1: pick2 + 0.1, fade: 0.8, tau: (t) => t - arrive1 + 1.7 },
		{ clip: "carry_walk", t0: pick2 + 0.1, t1: arrive2, fade: 0.9, tau: (t) => (sRear(t) - (arrive1S - gap)) / vC + ph },
		{ clip: "look_around", t0: arrive2, t1: 39, fade: 0.8, tau: (t) => t - arrive2 + 1.0 },
		{ clip: "idle_breathe", t0: 39, t1: T, fade: 0.6, tau: (t) => t - 39 + 1.3 },
	];

	// ---------- look-at schedule (glances) ----------
	let userLook = null;
	const headPos = (id) => rigs[id]?.bone("head")?.getWorldPosition(new THREE.Vector3());
	const glances = [
		{ id: "porter_a", t0: PT.stumbleAt + 1.9, t1: PT.stumbleAt + 3.0, at: () => headPos("porter_b") },
		{ id: "porter_b", t0: PT.stumbleAt + 2.0, t1: PT.stumbleAt + 3.2, at: () => headPos("porter_a") },
		{ id: "chopper", t0: PT.arrive1 - 1.2, t1: PT.arrive1 + 2.5, at: () => headPos("porter_a") },
		{ id: "porter_a", t0: PT.arrive1 + 1.0, t1: PT.arrive1 + 3.0, at: () => headPos("reader") },
		{ id: "porter_b", t0: PT.arrive1 + 1.3, t1: PT.arrive1 + 2.8, at: () => headPos("reader") },
		{ id: "chef", t0: 21.5, t1: 23.2, at: () => headPos("chopper") },
		{ id: "chopper", t0: 37.6, t1: 39.6, at: () => headPos("chef") },
		{ id: "reader", t0: PT.arrive1 - 0.5, t1: PT.arrive1 + 2.2, at: () => headPos("porter_a") },
		{ id: "porter_a", t0: 44, t1: 45.5, at: () => headPos("herb") },
	];

	// ---------- events pre-scan ----------
	function eventTimes(id, clip, name) {
		const out = [];
		const ev = (meta[clip]?.events || []).filter((e) => e.name === name);
		const L = Lc(clip);
		for (const s of sched[id]) {
			if (s.clip !== clip) continue;
			for (const e of ev) {
				// solve tau(t) = e.t + k L inside the segment (tau is monotonic)
				for (let k = 0; k < 400; k++) {
					const target = e.t + k * L;
					let lo = s.t0, hi = s.t1;
					if (s.tau(hi) < target) continue;
					if (s.tau(lo) > target) continue;
					for (let it = 0; it < 40; it++) { const m = (lo + hi) / 2; if (s.tau(m) < target) lo = m; else hi = m; }
					if (hi > s.t0 + 1e-3) out.push(hi);
				}
			}
		}
		return out.sort((a, b) => a - b);
	}

	// pose a rat at time t (clips only, no secondary) — for pre-scans
	function poseRaw(id, t) {
		const rig = rigs[id];
		rig.setClips(clipsAt(sched[id], t));
		rig.mixer.update(0);
		placeRoot(id, t);
		rats[id].updateMatrixWorld(true);
	}

	function placeRoot(id, t) {
		const root = rats[id];
		if (id === "porter_a" || id === "porter_b") {
			const tt = ((t % T) + T) % T;
			const s = id === "porter_a" ? sFront(tt) : sRear(tt);
			const { p, yaw } = path.at(s);
			root.position.set(p.x, counter, p.z);
			root.rotation.set(0, yaw, 0);
		}
	}

	// ---------- dynamic props ----------
	const toolMat = new THREE.Matrix4();
	function attachTool(obj, id, clip, time) {
		const m = meta[clip];
		const pb = rigs[id].bone(`prop.${m.tool.side}`);
		pb.updateWorldMatrix(true, false);
		obj.matrix.multiplyMatrices(pb.matrixWorld, propCorr[id][m.tool.side]).multiply(sampleTool(m.tool, time, 30, m.loop !== false, toolMat));
		obj.matrix.decompose(obj.position, obj.quaternion, obj.scale);
	}
	for (const k of ["knife", "spoon", "zucchini", "cheese", "recipe_card"]) { P[k].matrixAutoUpdate = true; if (!P[k].parent) scene.add(P[k]); }
	if (props.recipe_card) { P.recipe_card = props.recipe_card; P.recipe_card.removeFromParent(); scene.add(P.recipe_card); } // world-placed each frame

	// knife / spoon frozen ("set down") poses = the clip pose at the hand-off clip time
	const frozen = {};
	function frozenPose(id, clip, time, key) {
		const rig = rigs[id];
		rig.setClips([{ name: clip, time, weight: 1 }]);
		rig.mixer.update(0);
		placeRoot(id, 0);
		rats[id].updateMatrixWorld(true);
		const o = new THREE.Object3D();
		attachTool(o, id, clip, time);
		frozen[key] = { p: o.position.clone(), q: o.quaternion.clone() };
	}
	if (rigs.chopper) frozenPose("chopper", "chop", CH0, "knife");
	if (rigs.chef) frozenPose("chef", "stir", 0, "spoon");

	// chop contacts -> slices; zucchini slides between cuts (during the lift)
	const contacts = rigs.chopper ? eventTimes("chopper", "chop", "contact") : [];
	const TH = 0.0042; // slice thickness
	const slideWin = contacts.map((c) => [c - 0.95, c - 0.55]); // the lift phase of the preceding cycle
	const zMesh = P.zucchini;
	const zBox = new THREE.Box3().setFromObject(zMesh);
	const zLen = zBox.max.x - zBox.min.x;
	const zR = (zBox.max.y - zBox.min.y) / 2;
	const zClip = new THREE.Plane();
	zMesh.traverse((o) => { if (o.material) { o.material = o.material.clone(); o.material.clippingPlanes = [zClip]; } });
	const cap = P.slice.clone();
	cap.traverse((o) => { if (o.material) o.material = o.material.clone(); });
	scene.add(cap);
	// knife-plane origin in chopper-local space at contact (x = cut plane, z = blade centre)
	let cutLocal = new THREE.Vector3(0, BT + zR, 0.125);
	if (rigs.chopper && contacts.length) {
		poseRaw("chopper", contacts[0]);
		const o = new THREE.Object3D();
		attachTool(o, "chopper", "chop", 0);
		const lp = o.position.clone().applyMatrix4(chopInv);
		cutLocal = new THREE.Vector3(lp.x, BT + zR, lp.z + 0.075);
	}
	const sliceSims = contacts.map(() => simulateSlice(R));
	const sliceJitter = contacts.map(() => [(R() - 0.5) * 0.006, (R() - 0.5) * 0.5]);
	const slices = contacts.map(() => { const s = P.slice.clone(); s.visible = false; scene.add(s); return s; });

	// herb leaves: grab -> in hand, release -> pre-integrated flight
	const grabs = rigs.herb ? eventTimes("herb", "pluck_toss", "grab") : [];
	const releases = rigs.herb ? eventTimes("herb", "pluck_toss", "release") : [];
	const leafFlights = [];
	const leaves = [];
	const leafInHand = new THREE.Matrix4().compose(new THREE.Vector3(0, 0.004, 0.006), new THREE.Quaternion().setFromEuler(new THREE.Euler(0.4, 0, 0.3)), new THREE.Vector3(1, 1, 1));
	for (const tr of releases) {
		const p1 = new THREE.Vector3(), p0 = new THREE.Vector3();
		poseRaw("herb", tr - 1 / 30);
		rigs.herb.bone("prop.R").getWorldPosition(p0);
		poseRaw("herb", tr);
		rigs.herb.bone("prop.R").getWorldPosition(p1);
		const v = p1.clone().sub(p0).multiplyScalar(30);
		v.multiplyScalar(1.8).add(new THREE.Vector3(0, 0.35, 0).add(new THREE.Vector3(0, 0, 0.45).applyQuaternion(rats.herb.quaternion)));
		leafFlights.push({ t: tr, sim: simulateLeaf(p1, v, ground, R) });
		const lf = P.basil_leaf.clone();
		lf.visible = false;
		scene.add(lf);
		leaves.push(lf);
	}

	// cheese: rests at the jars at t=0; carried between the porters' hands; set down at the board
	const cheese = P.cheese;
	const cheeseH = new THREE.Box3().setFromObject(cheese).getSize(new THREE.Vector3()).y || 0.034;
	const cheeseSpring = { x: new THREE.Vector3(), v: new THREE.Vector3(), init: false };
	function cheeseRest(sMid) {
		const { p, yaw } = path.at(sMid);
		return { p: new THREE.Vector3(p.x, counter + cheeseH / 2, p.z), yaw };
	}

	// recipe card on the reader's left hand
	const cardOff = new THREE.Matrix4().compose(new THREE.Vector3(0.0, 0.01, 0.0), new THREE.Quaternion().setFromEuler(new THREE.Euler(0.0, 0, 1.3)), new THREE.Vector3(1, 1, 1));

	// ---------- per-frame evaluation ----------
	let time = 0;
	const tmpV = new THREE.Vector3(), tmpQ = new THREE.Quaternion();

	function evaluate(t, dt, secondary = true) {
		const tt = ((t % T) + T) % T;
		for (const id of ids) {
			const cl = clipsAt(sched[id], tt);
			rigs[id].setClips(cl);
			placeRoot(id, tt);
		}
		// look targets
		for (const id of ids) {
			let tgt = null;
			for (const g of glances) if (g.id === id && tt >= g.t0 && tt < g.t1) tgt = g.at();
			if (id === "reader" && userLook) tgt = userLook;
			if (id === "herb") {
				const lf = leafFlights.find((f) => tt >= f.t - 0.1 && tt < f.t + 1.6);
				if (lf) { const i = Math.min(lf.sim.length - 1, Math.max(0, Math.round((tt - lf.t) * 60))); tgt = tmpV.fromArray(lf.sim[i]).clone(); }
			}
			rigs[id].lookAt(tgt);
		}
		// porters share the cheese: hand IK onto grips of a load that follows their hands
		const carrying = (tt >= PT.pick1 && tt < PT.arrive1 + 0.9) || (tt >= PT.pick2 && tt < PT.arrive2 + 0.9);
		let cheeseOnHands = 0;
		if (rigs.porter_a && rigs.porter_b) {
			const lift = (a, b) => smooth((tt - a) / (b - a));
			if (tt >= PT.pick1 && tt < PT.arrive1) cheeseOnHands = lift(PT.pick1 + 0.25, PT.go1 + 0.1);
			else if (tt >= PT.arrive1 && tt < PT.arrive1 + 0.9) cheeseOnHands = 1 - lift(PT.arrive1, PT.arrive1 + 0.6);
			else if (tt >= PT.pick2 && tt < PT.arrive2) cheeseOnHands = lift(PT.pick2 + 0.25, PT.go2 + 0.1);
			else if (tt >= PT.arrive2 && tt < PT.arrive2 + 0.9) cheeseOnHands = 1 - lift(PT.arrive2, PT.arrive2 + 0.6);
		}
		for (const id of ids) rigs[id].mixer.update(0);
		for (const id of ids) rats[id].updateMatrixWorld(true);

		if (rigs.porter_a && rigs.porter_b) {
			// the wedge rides on both heads; it lags the heads (spring) and tilts with their
			// height difference; both rats' hands are IK'd onto its lower side edges
			const top = (id) => rigs[id].bone("head").localToWorld(new THREE.Vector3(0, 0, 0)).add(new THREE.Vector3(0, 0.042 * rats[id].scale.y, 0));
			const ta = top("porter_a"), tb = top("porter_b");
			const along = ta.clone().sub(tb).setY(0).normalize();
			const yawC = Math.atan2(along.x, along.z);
			const carried = ta.clone().add(tb).multiplyScalar(0.5);
			carried.y += cheeseH / 2;
			const tilt = Math.atan2(ta.y - tb.y, Math.max(ta.clone().setY(0).distanceTo(tb.clone().setY(0)), 0.02));
			const rest = cheeseRest(tt < PT.pick1 || tt >= PT.arrive2 ? s0 - gap / 2 : tt < PT.pick2 ? Math.min(sFront(tt), arrive1S) - gap / 2 : sFront(tt) - gap / 2);
			const w = cheeseOnHands;
			const target = rest.p.clone().lerp(carried, w);
			const sp = cheeseSpring;
			if (!sp.init || !secondary) { sp.x.copy(target); sp.v.set(0, 0, 0); sp.init = true; }
			else {
				const k = (2 * Math.PI * 4.5) ** 2, c = 2 * 0.55 * Math.sqrt(k), h = Math.min(dt, 1 / 30);
				const acc = target.clone().sub(sp.x).multiplyScalar(k).addScaledVector(sp.v, -c);
				sp.v.addScaledVector(acc, h);
				sp.x.addScaledVector(sp.v, h);
			}
			const lagged = sp.x.clone().lerp(target, 1 - w); // springy only while carried
			cheese.position.copy(lagged);
			const wob = THREE.MathUtils.clamp(sp.v.y * 2.5, -0.15, 0.15) * w;
			const qc = new THREE.Quaternion().setFromEuler(new THREE.Euler(-tilt * w + wob, w > 0 ? yawC : rest.yaw, 0, "YXZ"));
			cheese.quaternion.copy(qc);
			const handW = carrying ? Math.min(1, w * 1.5 + (w > 0 ? 0.4 : 0)) : 0;
			for (const [id, end] of [["porter_a", 1], ["porter_b", -1]]) {
				for (const s of ["L", "R"]) {
					const side = s === "L" ? 1 : -1; // both face along +Z of the cheese (toward porter_a)
					const g = new THREE.Vector3(0.036 * side, -cheeseH * 0.38, 0.03 * end).applyQuaternion(qc).add(cheese.position);
					rigs[id].setHandTarget(s, handW > 0.01 ? g : null, handW);
				}
			}
		}

		if (secondary && !opts.noSecondary) for (const id of ids) rigs[id].update(dt);
		else for (const id of ids) rats[id].updateMatrixWorld(true);

		// knife: in hand while chopping, resting on the board otherwise
		if (rigs.chopper) {
			const cl = clipsAt(sched.chopper, tt);
			const chop = cl.find((c) => c.name === "chop");
			const inHand = chop && (cl[0].name === "chop" ? cl[0].weight > 0.5 : chop.weight > 0.5);
			if (inHand) attachTool(P.knife, "chopper", "chop", chop.time);
			else { P.knife.position.copy(frozen.knife.p); P.knife.quaternion.copy(frozen.knife.q); }
			// zucchini + slices
			let n = 0;
			while (n < contacts.length && contacts[n] <= tt) n++;
			let sl = 0;
			if (n < contacts.length) { const [w0, w1] = slideWin[n]; sl = smooth((tt - w0) / (w1 - w0)); }
			const nearX = cutLocal.x + TH * 0.5 - TH * sl;
			const farX = cutLocal.x + TH * 0.5 + zLen - TH * (n + sl);
			const zc = new THREE.Vector3(farX - zLen / 2, cutLocal.y, cutLocal.z).applyMatrix4(chopRoot.matrixWorld);
			zMesh.position.copy(zc);
			zMesh.quaternion.setFromEuler(new THREE.Euler(0, ch.yaw, 0));
			const nW = new THREE.Vector3(1, 0, 0).applyQuaternion(zMesh.quaternion);
			const pW = new THREE.Vector3(nearX, 0, 0).applyMatrix4(chopRoot.matrixWorld);
			zClip.setFromNormalAndCoplanarPoint(nW, pW);
			cap.position.copy(new THREE.Vector3(nearX + 0.001, cutLocal.y, cutLocal.z).applyMatrix4(chopRoot.matrixWorld));
			cap.quaternion.copy(zMesh.quaternion);
			cap.scale.set(0.25, 1, 1);
			for (let i = 0; i < slices.length; i++) {
				const s = slices[i];
				s.visible = i < n;
				if (!s.visible) continue;
				const sim = sliceSims[i];
				const k = Math.min(sim.length - 1, Math.max(0, Math.round((tt - contacts[i]) * 60)));
				const [th, slide] = sim[k];
				const [jx, jr] = sliceJitter[i];
				// pile: later slices land on earlier ones (shingled), drifting off the blade
				const pileX = -0.006 - slide - Math.min(i, 14) * 0.0022 + jx;
				const r = 0.0175;
				// topple about the bottom edge on the blade-away side
				const lx = cutLocal.x - TH * 0.5 + pileX - Math.sin(th) * r + Math.sin(th) * 0.002;
				const ly = BT + Math.cos(th) * r + Math.sin(th) * (TH / 2 + Math.min(i, 14) * 0.0006);
				const lz = cutLocal.z + jr * 0.01 * Math.sin(th);
				s.position.set(lx, ly, lz).applyMatrix4(chopRoot.matrixWorld);
				s.quaternion.setFromEuler(new THREE.Euler(0, ch.yaw + jr * Math.sin(th), th, "YXZ"));
			}
		}

		// spoon: in hand while stirring, leaning in the pot otherwise
		if (rigs.chef) {
			const cl = clipsAt(sched.chef, tt);
			const st = cl.find((c) => c.name === "stir");
			if (st && (cl[0].name === "stir" ? cl[0].weight > 0.5 : st.weight > 0.5)) attachTool(P.spoon, "chef", "stir", st.time);
			else { P.spoon.position.copy(frozen.spoon.p); P.spoon.quaternion.copy(frozen.spoon.q); }
		}

		// leaves
		for (let i = 0; i < leaves.length; i++) {
			const lf = leaves[i], fl = leafFlights[i], tg = grabs[i] ?? fl.t - 1.5;
			if (tt < tg) { lf.visible = false; continue; }
			lf.visible = true;
			if (tt < fl.t) {
				const pb = rigs.herb.bone("prop.R");
				lf.matrix.multiplyMatrices(pb.matrixWorld, propCorr.herb.R).multiply(leafInHand);
				lf.matrix.decompose(lf.position, lf.quaternion, lf.scale);
			} else {
				const k = Math.min(fl.sim.length - 1, Math.round((tt - fl.t) * 60));
				const s = fl.sim[k];
				lf.position.set(s[0], s[1], s[2]);
				lf.quaternion.set(s[3], s[4], s[5], s[6]);
				lf.scale.set(1, 1, 1);
			}
		}

		// recipe card
		if (rigs.reader) {
			// held by its bottom corner in the left hand, face turned toward the reader's eyes
			const hand = rigs.reader.bone("prop.L").getWorldPosition(new THREE.Vector3());
			const eyes = rigs.reader.bone("head").localToWorld(new THREE.Vector3(0, 0, 0));
			const n = eyes.clone().sub(hand).normalize();
			const upv = new THREE.Vector3(0, 1, 0).addScaledVector(n, -n.y).normalize();
			const xv = upv.clone().cross(n).normalize();
			const qcard = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(xv, upv, n));
			const c = P.recipe_card;
			const b = new THREE.Box3().setFromObject(c.children?.[0] || c);
			c.quaternion.copy(qcard);
			c.scale.setScalar(rats.reader.scale.y * 0.75);
			c.position.copy(hand).add(new THREE.Vector3(0.04, -0.004, 0).multiplyScalar(c.scale.x).applyQuaternion(qcard));
		}
	}

	function setTime(t) {
		time = t;
		const warm = 2.5, dt = 1 / 60;
		for (const id of ids) rigs[id].reset();
		for (let s = t - warm; s < t - 1e-6; s += dt) evaluate(s, dt, true);
		evaluate(t, dt, true);
	}

	function update(dt) {
		dt = Math.min(dt, 0.1);
		time += dt;
		evaluate(time, dt, true);
	}

	setTime(0);
	return {
		update, setTime,
		setLookTarget(p) { userLook = p ? p.clone() : null; },
		get time() { return time; },
		duration: T,
		layout, rigs, schedule: sched, events: { contacts, releases, porters: PT },
		ground,
	};
}
