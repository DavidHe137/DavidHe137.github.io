// What a rat does while it waits. rat_anims.glb has the kitchen work; between jobs there were only two in-place clips
// (look around, stand), and with 16 rats and one recipe most of the cycle is waiting. These clips are built once, by
// tools/bake_clips.mjs (not on the page), from the skeleton itself: a base pose of an existing clip, then world-space bends and two-bone IK per frame.
//
//   addIdleClips(animGltf)  -> appends the clips (and their meta: posture, face curves) to the loaded rat_anims.glb
//
// Reared (they start and end in reared_idle): groom_face, groom_flank_L/R, sniff_air, groom_belly.
// On four feet (from fours_idle): stretch, scratch_L/R, nap_in -> nap (loops) -> nap_out.
import * as THREE from "three";
import { readAnimMeta, rotateWorld, twoBoneIK } from "./rig.js";

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const X = V(1, 0, 0), Y = V(0, 1, 0), Z = V(0, 0, 1);
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const ss = (a, b, x) => { const u = clamp01((x - a) / (b - a)); return u * u * (3 - 2 * u); };
const hump = (a, b, c, d, x) => ss(a, b, x) * (1 - ss(c, d, x));

// A third of the work clips were made with the feet 4-5 cm in front of the hips and the legs pulled straight: the rat sat in the air
// behind its own feet, and they shot forward whenever such a clip began. The feet come back under it (as in reared_idle), hips and
// all above them stay where they are.
const UNDER = 0.013, AHEAD = 0.025; // metres from the hips to the ankles: as it should be; from where on it is wrong
export function tuckFeet(gltf) {
	const root = gltf?.scene, anims = gltf?.animations || [], bones = {}, rest = [], done = []; if (!root) return done;
	root.traverse((o) => { if (o.isBone || /^(hips|root)$/.test(o.name)) bones[o.name.replace(/[.]/g, "")] ||= o; rest.push([o, o.position.clone(), o.quaternion.clone(), o.scale.clone()]); });
	const B = (n) => bones[n], pos = (n) => B(n).getWorldPosition(V()), legs = ["L", "R"].flatMap((s) => ["thigh", "shin", "foot"].map((n) => n + s)); if (!B("hips") || legs.some((n) => !B(n))) return done;
	const mixer = new THREE.AnimationMixer(root), ahead = () => (pos("footL").z + pos("footR").z) / 2 - pos("hips").z;
	for (const c of anims) {
		const under = c.name === "peel_tug" ? 0.03 : UNDER; // (there they brace their feet against the pull, but on bent knees)
		mixer.stopAllAction(); for (const [o, p, r, k] of rest) { o.position.copy(p); o.quaternion.copy(r); o.scale.copy(k); } mixer.clipAction(c).reset().play();
		const at = (t) => { mixer.setTime(Math.min(t, c.duration * 0.9999)); root.updateMatrixWorld(true); }; // (it writes only what changes: whatever is bent below is put back)
		let sum = 0; for (let i = 0; i < 8; i++) { at((c.duration * i) / 8); sum += ahead(); }
		const back = sum / 8 - under; if (sum / 8 < AHEAD) continue;
		const n = Math.max(1, Math.round(c.duration * 30)), times = [], q = legs.map(() => []);
		for (let i = 0; i <= n; i++) {
			at((c.duration * i) / n); times.push((c.duration * i) / n); const was = legs.map((m) => B(m).quaternion.clone());
			for (const s of ["L", "R"]) {
				const f = B("foot" + s), w = f.getWorldQuaternion(new THREE.Quaternion()); twoBoneIK(B("thigh" + s), B("shin" + s), f, pos("foot" + s).add(V(0, 0, -back)));
				f.quaternion.copy(f.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(w)); f.updateMatrixWorld(true);
			}
			legs.forEach((m, k) => { q[k].push(...B(m).quaternion.toArray()); B(m).quaternion.copy(was[k]); });
		}
		const own = new Set(legs.map((m) => `${B(m).name}.quaternion`)); mixer.stopAllAction(); mixer.uncacheClip(c);
		c.tracks = c.tracks.filter((t) => !own.has(t.name)).concat(legs.map((m, k) => new THREE.QuaternionKeyframeTrack(`${B(m).name}.quaternion`, times, q[k]))); done.push(c.name);
	}
	mixer.uncacheRoot(root); for (const [o, p, r, k] of rest) { o.position.copy(p); o.quaternion.copy(r); o.scale.copy(k); } root.updateMatrixWorld(true);
	return done;
}

// On all fours the front paws hung 4.7 mm above the floor, in the clip where it stands and in the one where it walks: the wrists
// come down by that much wherever they are near the height they have when it stands.
const HUNG = 0.0047, FOURS = ["fours_idle", "quad_walk", "settle", "rear_up", "hop_up", "hop_down"];
// And upright at their work both hind feet were up to 7 mm in the air for as long as a stroke took: they are let down until the
// lower one touches, as in reared_idle (never raised: a rat may stand on its toes).
const WORK_NOT = /^(settle|rear_up|hop_|quad_|fours_|nap|stretch|scratch_|dance|jump)/;
export function plantPaws(gltf) {
	const root = gltf?.scene, anims = gltf?.animations || [], bones = {}, rest = []; if (!root) return 0;
	root.traverse((o) => { if (o.isBone || /^(hips|root)$/.test(o.name)) bones[o.name.replace(/[.]/g, "")] ||= o; rest.push([o, o.position.clone(), o.quaternion.clone(), o.scale.clone()]); });
	const B = (n) => bones[n], pos = (n) => B(n).getWorldPosition(V()), arms = ["L", "R"].flatMap((s) => ["upper_arm", "forearm", "hand"].map((n) => n + s)); if (arms.some((n) => !B(n))) return 0;
	const mixer = new THREE.AnimationMixer(root), reset = () => { for (const [o, p, r, k] of rest) { o.position.copy(p); o.quaternion.copy(r); o.scale.copy(k); } }; let floor = null, done = 0;
	for (const name of FOURS) {
		const c = anims.find((x) => x.name === name); if (!c) continue;
		mixer.stopAllAction(); reset(); mixer.clipAction(c).reset().play();
		const at = (t) => { mixer.setTime(Math.min(t, c.duration * 0.9999)); root.updateMatrixWorld(true); };
		if (floor == null) { at(0); floor = (pos("handL").y + pos("handR").y) / 2; } // (fours_idle comes first)
		const n = Math.max(1, Math.round(c.duration * 30)), times = [], q = arms.map(() => []);
		for (let i = 0; i <= n; i++) {
			at((c.duration * i) / n); times.push((c.duration * i) / n); const was = arms.map((m) => B(m).quaternion.clone());
			for (const s of ["L", "R"]) {
				const h = B("hand" + s), w = h.getWorldQuaternion(new THREE.Quaternion()), p = pos("hand" + s), k = 1 - ss(0.004, 0.03, p.y - floor); if (k <= 0) continue;
				twoBoneIK(B("upper_arm" + s), B("forearm" + s), h, p.add(V(0, -HUNG * k, 0))); h.quaternion.copy(h.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(w)); h.updateMatrixWorld(true);
			}
			arms.forEach((m, k) => { q[k].push(...B(m).quaternion.toArray()); B(m).quaternion.copy(was[k]); });
		}
		const own = new Set(arms.map((m) => `${B(m).name}.quaternion`)); mixer.stopAllAction(); mixer.uncacheClip(c);
		c.tracks = c.tracks.filter((t) => !own.has(t.name)).concat(arms.map((m, k) => new THREE.QuaternionKeyframeTrack(`${B(m).name}.quaternion`, times, q[k]))); done++;
	}
	const legs = ["L", "R"].flatMap((s) => ["thigh", "shin", "foot"].map((n) => n + s)), idle = anims.find((x) => x.name === "reared_idle");
	if (idle && B("toeL") && !legs.some((n) => !B(n))) {
		const play = (c) => { mixer.stopAllAction(); reset(); mixer.clipAction(c).reset().play(); }, at = (c, t) => { mixer.setTime(Math.min(t, c.duration * 0.9999)); root.updateMatrixWorld(true); }, toes = () => Math.min(pos("toeL").y, pos("toeR").y);
		play(idle); at(idle, 0); const down = toes();
		for (const c of anims) {
			if (c === idle || WORK_NOT.test(c.name)) continue;
			play(c); const n = Math.max(1, Math.round(c.duration * 30)); let most = 0; for (let i = 0; i <= n; i++) { at(c, (c.duration * i) / n); if (pos("chest").y - pos("hips").y < 0.022) { most = 0; break; } most = Math.max(most, toes() - down); }
			if (most < 0.0008 || most > 0.03) continue;
			const times = [], sat = [], q = legs.map(() => []);
			for (let i = 0; i <= n; i++) {
				at(c, (c.duration * i) / n); times.push((c.duration * i) / n); const was = legs.map((m) => B(m).quaternion.clone()), up = Math.max(0, toes() - down), hips = B("hips"), stood = hips.position.clone(), to = ["L", "R"].map((s) => pos("foot" + s).add(V(0, -up, 0)));
				if (up > 1e-4) { // where that would pull a leg straight, the hips come down a little too
					const more = Math.max(...["L", "R"].map((s, k) => { const a = pos("thigh" + s), b = pos("shin" + s); return a.distanceTo(to[k]) - 0.84 * (a.distanceTo(b) + b.distanceTo(pos("foot" + s))); }));
					if (more > 0) { hips.position.copy(hips.parent.worldToLocal(hips.getWorldPosition(V()).add(V(0, -Math.min(more, up), 0)))); hips.updateMatrixWorld(true); }
				}
				if (up > 1e-4) for (const [k, s] of ["L", "R"].entries()) { const f = B("foot" + s), w = f.getWorldQuaternion(new THREE.Quaternion()); twoBoneIK(B("thigh" + s), B("shin" + s), f, to[k]); f.quaternion.copy(f.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(w)); f.updateMatrixWorld(true); }
				legs.forEach((m, k) => { q[k].push(...B(m).quaternion.toArray()); B(m).quaternion.copy(was[k]); }); sat.push(...hips.position.toArray()); hips.position.copy(stood);
			}
			const own = new Set([...legs.map((m) => `${B(m).name}.quaternion`), `${B("hips").name}.position`]); mixer.stopAllAction(); mixer.uncacheClip(c);
			c.tracks = c.tracks.filter((t) => !own.has(t.name)).concat(legs.map((m, k) => new THREE.QuaternionKeyframeTrack(`${B(m).name}.quaternion`, times, q[k])), new THREE.VectorKeyframeTrack(`${B("hips").name}.position`, times, sat)); done++; (gltf.userData ||= {}).lowered = [...(gltf.userData.lowered || []), `${c.name} ${(most * 1000).toFixed(1)}`];
		}
	}
	mixer.uncacheRoot(root); reset(); root.updateMatrixWorld(true);
	return done;
}

// The model's feet are shorter than those the clips were made for (tools/rat_feet.mjs). Flat on the floor that is all there is to it:
// the ankle stays, the toes end sooner. With the heel up the toes would hang in the air: the ankle comes down until they are as
// high as they were, and as far ahead of it as when the foot is flat (so they still do not slide under a step).
export function fitFeet(gltf, model) {
	const root = gltf?.scene, anims = gltf?.animations || [], bones = {}, rest = []; if (!root) return null;
	root.traverse((o) => { bones[o.name.replace(/[.]/g, "")] ||= o; rest.push([o, o.position.clone(), o.quaternion.clone(), o.scale.clone()]); });
	const B = (n) => bones[n], pos = (n) => B(n).getWorldPosition(V()), legs = ["L", "R"].flatMap((s) => ["thigh", "shin", "foot"].map((n) => n + s)); if (!B("hips") || legs.some((n) => !B(n))) return null;
	root.updateMatrixWorld(true); model.updateMatrixWorld(true);
	const cut = {}, toe = {}; for (const s of ["L", "R"]) { // how much shorter, in the foot's own frame, and where the toes are to be in it
		const f = B("foot" + s), at = (r, n) => r.getObjectByName(n).getWorldPosition(V()), d = pos("toe" + s).sub(pos("foot" + s)).sub(at(model, "toe" + s).sub(at(model, "foot" + s)));
		cut[s] = d.applyQuaternion(f.getWorldQuaternion(new THREE.Quaternion()).invert()); toe[s] = B("toe" + s).position.clone().sub(cut[s]);
	}
	const mixer = new THREE.AnimationMixer(root), reset = () => { for (const [o, p, r, k] of rest) { o.position.copy(p); o.quaternion.copy(r); o.scale.copy(k); } }, floor = Math.min(pos("toeL").y, pos("toeR").y); let done = 0, most = 0; const short = {}, sunk = {}, BENT = 0.84;
	for (const c of anims) {
		mixer.stopAllAction(); reset(); mixer.clipAction(c).reset().play();
		const at = (t) => { mixer.setTime(Math.min(t, c.duration * 0.9999)); root.updateMatrixWorld(true); }, n = Math.max(1, Math.round(c.duration * 30)), times = [], q = legs.map(() => []), hq = [], hips = B("hips"); let any = 0, sink = 0;
		// a leg that was bent and would be pulled straight: the hips a little lower, the same through the whole clip
		for (let i = 0; i <= n; i++) {
			at((c.duration * i) / n);
			for (const s of ["L", "R"]) {
				const w = B("foot" + s).getWorldQuaternion(new THREE.Quaternion()), k = 1 - ss(0.012, 0.03, pos("toe" + s).y - floor), down = Math.min(0, cut[s].clone().applyQuaternion(w).y) * k; if (down > -1e-4) continue;
				const a = pos("thigh" + s), b = pos("shin" + s), f = pos("foot" + s), l0 = a.distanceTo(b) + b.distanceTo(f), is = a.distanceTo(f) / l0, flat = Math.hypot(a.x - f.x, a.z - f.z), to = Math.max(BENT, is) * l0;
				if (is < BENT + 0.03) sink = Math.max(sink, a.y - f.y - down - Math.sqrt(Math.max(0, to * to - flat * flat)));
			}
		}
		sink = Math.min(sink, 0.006); if (sink > 3e-4) sunk[c.name] = +(sink * 1000).toFixed(1); else sink = 0;
		for (let i = 0; i <= n; i++) {
			at((c.duration * i) / n); times.push((c.duration * i) / n); const was = legs.map((m) => B(m).quaternion.clone()), hp = hips.position.clone();
			if (sink) {
				const stood = ["L", "R"].map((s) => [s, pos("foot" + s), B("foot" + s).getWorldQuaternion(new THREE.Quaternion())]), h = pos("hips"); h.y -= sink; hips.position.copy(hips.parent.worldToLocal(h)); hips.updateMatrixWorld(true); any = Math.max(any, sink); hq.push(...hips.position.toArray());
				for (const [s, at, w] of stood) { const f = B("foot" + s); twoBoneIK(B("thigh" + s), B("shin" + s), f, at); f.quaternion.copy(f.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(w)); f.updateMatrixWorld(true); }
			}
			for (const s of ["L", "R"]) {
				const f = B("foot" + s), w = f.getWorldQuaternion(new THREE.Quaternion()), d = cut[s].clone().applyQuaternion(w), l = d.length(), k = 1 - ss(0.012, 0.03, pos("toe" + s).y - floor), down = Math.min(0, d.y) * k; if (down > -1e-4) continue;
				const h = V(d.x, 0, d.z), back = h.clone().sub(h.lengthSq() > 1e-10 ? h.clone().setLength(l) : V()).multiplyScalar(k); if (h.length() < 0.3 * l) back.set(0, 0, 0); // (a foot on its tips points nowhere)
				const from = pos("foot" + s), a = pos("thigh" + s), b = pos("shin" + s), l0 = a.distanceTo(b) + b.distanceTo(from), move = back.add(V(0, down, 0)), goal = pos("toe" + s).y;
				const reach = (u) => a.distanceTo(from.clone().addScaledVector(move, u)) / l0, limit = Math.max(0.95, reach(0)); let u = 1; while (u > 0 && reach(u) > limit) u -= 0.05; // (a leg is not pulled straight for it)
				twoBoneIK(B("thigh" + s), B("shin" + s), f, from.addScaledVector(move, Math.max(0, u))); f.quaternion.copy(f.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(w)); f.updateMatrixWorld(true);
				const t = toe[s].clone().applyMatrix4(f.matrixWorld), high = (t.y - goal) * k, v = t.sub(pos("foot" + s)), flat = Math.hypot(v.x, v.z); // what is missing then: the heel up a little more
				if (high > 2e-4 && flat > 0.004) rotateWorld(f, new THREE.Quaternion().setFromAxisAngle(V(v.z, 0, -v.x).normalize(), Math.asin(clamp01((high - v.y) / l)) - Math.asin(clamp01(-v.y / l))));
				any = Math.max(any, -down); most = Math.max(most, -down); if (u < 1) short[c.name] = Math.max(short[c.name] || 0, +((1 - u) * 100).toFixed(0));
			}
			legs.forEach((m, k) => { q[k].push(...B(m).quaternion.toArray()); B(m).quaternion.copy(was[k]); }); hips.position.copy(hp);
		}
		if (any < 2e-4) { mixer.stopAllAction(); mixer.uncacheClip(c); continue; }
		const own = new Set(legs.map((m) => `${B(m).name}.quaternion`)); if (sink) own.add(`${hips.name}.position`); mixer.stopAllAction(); mixer.uncacheClip(c);
		c.tracks = c.tracks.filter((t) => !own.has(t.name)).concat(legs.map((m, k) => new THREE.QuaternionKeyframeTrack(`${B(m).name}.quaternion`, times, q[k])), sink ? [new THREE.VectorKeyframeTrack(`${hips.name}.position`, times, hq)] : []); done++;
	}
	mixer.uncacheRoot(root); reset(); for (const s of ["L", "R"]) B("toe" + s).position.copy(toe[s]); root.updateMatrixWorld(true);
	return { clips: done, most: +(most * 1000).toFixed(1), short, sunk };
}

export function addIdleClips(gltf) {
	const root = gltf?.scene, anims = gltf?.animations;
	if (!root || !anims?.length || anims.some((c) => c.name === "groom_face")) return [];
	const bones = {}, rest = [];
	root.traverse((o) => { if (o.isBone || /^(hips|root)$/.test(o.name)) bones[o.name.replace(/[.]/g, "")] ||= o; });
	const B = (n) => bones[n];
	if (!B("hips") || !B("head") || !B("upper_armL") || !B("thighL")) return [];
	root.traverse((o) => rest.push([o, o.position.clone(), o.quaternion.clone(), o.scale.clone()]));
	const mixer = new THREE.AnimationMixer(root);
	const track = ["hips", "spine_01", "spine_02", "chest", "neck", "head", "ear_01L", "ear_01R", ...["L", "R"].flatMap((s) => ["upper_arm", "forearm", "hand", "thigh", "shin", "foot"].map((n) => n + s))].filter((n) => B(n));
	const pos = (n) => B(n).getWorldPosition(V());
	const bend = (n, axis, a) => { if (a) rotateWorld(B(n), new THREE.Quaternion().setFromAxisAngle(axis, a)); };
	// yaw / pitch (nose down +) / roll of the front of the body, shared out over the spine
	const spread = (list, axis, a) => { for (const [n, k] of list) bend(n, axis, a * k); };
	const move = (n, d) => { const b = B(n); b.position.add(b.parent.worldToLocal(pos(n).add(d)).sub(b.position)); b.updateMatrixWorld(true); };
	const aimHand = (s, dir) => { // fingers along dir
		const h = B("hand" + s), f = B("finger_2_01" + s) || B("prop" + s);
		if (f) rotateWorld(h, new THREE.Quaternion().setFromUnitVectors(pos(f.name.replace(/[.]/g, "")).sub(h.getWorldPosition(V())).normalize(), dir.clone().normalize()));
	};
	// elbow: which way it points (the arm is turned about the line from shoulder to wrist until it does), `w` how much
	const arm = (s, target, dir, elbow, w = 1) => {
		const ua = B("upper_arm" + s), fa = B("forearm" + s), hd = B("hand" + s); twoBoneIK(ua, fa, hd, target);
		if (elbow && w > 0) {
			const a = ua.getWorldPosition(V()), ax = hd.getWorldPosition(V()).sub(a).normalize(), flat = (v) => v.addScaledVector(ax, -v.dot(ax)).normalize(), e = flat(fa.getWorldPosition(V()).sub(a)), to = flat(elbow.clone());
			rotateWorld(ua, new THREE.Quaternion().setFromAxisAngle(ax, w * Math.atan2(ax.dot(V().crossVectors(e, to)), e.dot(to)))); ua.updateMatrixWorld(true);
		}
		if (dir) aimHand(s, dir);
	};
	// a place on the floor for a paw, no further away than the arm is long (it would hang in the air)
	const onFloor = (s, p) => {
		const a = pos("upper_arm" + s), b = pos("forearm" + s), l = 0.97 * (a.distanceTo(b) + b.distanceTo(pos("hand" + s))), dy = p.y - a.y, d = Math.hypot(p.x - a.x, p.z - a.z), m = Math.sqrt(Math.max(1e-8, l * l - dy * dy));
		return d > m ? V(a.x + ((p.x - a.x) * m) / d, p.y, a.z + ((p.z - a.z) * m) / d) : p;
	};
	const leg = (s, target, keep) => {
		const q = keep || B("foot" + s).getWorldQuaternion(new THREE.Quaternion());
		twoBoneIK(B("thigh" + s), B("shin" + s), B("foot" + s), target);
		const f = B("foot" + s);
		f.quaternion.copy(f.parent.getWorldQuaternion(new THREE.Quaternion()).invert().multiply(q));
		f.updateMatrixWorld(true);
	};

	const out = [], extra = {};
	// frame(u, t, P): P = the base pose's world positions / foot orientations, captured before any bend
	function clip(name, base, { length, fps = 20, loop = false, face = {} }, frame) {
		const src = anims.find((c) => c.name === base);
		if (!src) return;
		const n = Math.round(length * fps), times = [], q = track.map(() => []), hp = [];
		mixer.stopAllAction();
		for (const [o, p, r, k] of rest) { o.position.copy(p); o.quaternion.copy(r); o.scale.copy(k); }
		mixer.clipAction(src).reset().play();
		mixer.setTime(0);
		const start = rest.map(([o]) => [o, o.position.clone(), o.quaternion.clone(), o.scale.clone()]); // (the mixer writes only what changed: it will not put this back)
		for (let i = 0; i <= n; i++) {
			const t = i / fps;
			for (const [o, p, r, s] of start) { o.position.copy(p); o.quaternion.copy(r); o.scale.copy(s); }
			root.updateMatrixWorld(true);
			const P = {};
			for (const m of ["head", "neck", "chest", "handL", "handR", "footL", "footR", "hips"]) P[m] = pos(m);
			for (const s of ["L", "R"]) { P["q" + s] = B("foot" + s).getWorldQuaternion(new THREE.Quaternion()); const f = B("finger_2_01" + s) || B("prop" + s); P["d" + s] = f ? f.getWorldPosition(V()).sub(P["hand" + s]).normalize() : null; } // d: which way the paws point
			P.headQ = B("head").getWorldQuaternion(new THREE.Quaternion());
			frame(t / length, t, P);
			times.push(t);
			track.forEach((m, k) => q[k].push(...B(m).quaternion.toArray()));
			hp.push(...B("hips").position.toArray());
		}
		mixer.stopAllAction();
		const tr = track.map((m, k) => new THREE.QuaternionKeyframeTrack(`${B(m).name}.quaternion`, times, q[k]));
		tr.push(new THREE.VectorKeyframeTrack(`${B("hips").name}.position`, times, hp));
		// everything these clips do not move (tail, fingers, jaw) holds the base clip's first frame
		const have = new Set(tr.map((x) => x.name));
		for (const x of src.tracks) if (!have.has(x.name)) { const w = x.getValueSize(); tr.push(new x.constructor(x.name, [0, length], [...x.values.slice(0, w), ...x.values.slice(0, w)])); }
		out.push(new THREE.AnimationClip(name, length, tr));
		const curves = {};
		for (const k in face) curves[k] = Array.from({ length: Math.round(length * 30) }, (_, i) => +clamp01(face[k](i / 30 / length, i / 30)).toFixed(3));
		extra[name] = { length, frames: Math.round(length * 30), loop, fps: 30, events: [], face: curves, posture: base === "fours_idle" ? "fours" : "reared", noPlant: undefined };
	}
	// a point given relative to the base head, carried along by the head's new pose
	const onHead = (P, x, y, z) => { const h = B("head"), q = h.getWorldQuaternion(new THREE.Quaternion()).multiply(P.headQ.clone().invert()); return V(x, y, z).applyQuaternion(q).add(pos("head")); };
	const headDir = (P, d) => d.clone().applyQuaternion(B("head").getWorldQuaternion(new THREE.Quaternion()).multiply(P.headQ.clone().invert()));
	const UPPER = [["spine_02", 0.2], ["chest", 0.25], ["neck", 0.25], ["head", 0.3]];

	// washing its face: both paws up behind the ears, down over the cheeks to the nose; licks them; again
	const strokes = [[0.5, 1.15], [1.15, 1.75], [1.75, 2.5], [3.1, 3.7], [3.7, 4.4]];
	clip("groom_face", "reared_idle", { length: 5, face: { blink_L: (u, t) => (strokes.some(([a, b]) => t > a + 0.12 && t < b - 0.08) ? 0.9 : 0), blink_R: (u, t) => (strokes.some(([a, b]) => t > a + 0.12 && t < b - 0.08) ? 0.9 : 0), mouth_open: (u, t) => (t > 2.55 && t < 3.05 ? 0.25 + 0.25 * Math.sin(t * 38) : 0), nose_twitch: (u, t) => 0.4 + 0.4 * Math.sin(t * 40) } }, (u, t, P) => {
		const on = hump(0.05, 0.5, 4.4, 4.95, t);
		let k = 0, lick = hump(2.45, 2.65, 2.95, 3.12, t); // k: 0 at the nose, 1 behind the ears
		for (const [a, b] of strokes) if (t >= a && t < b) { const v = (t - a) / (b - a); k = v < 0.42 ? ss(0, 0.42, v) : 1 - ss(0.42, 0.95, v); }
		spread(UPPER, X, on * (0.62 - 0.34 * k + 0.05 * Math.sin(t * 9)));
		spread([["neck", 0.4], ["head", 0.6]], Z, on * 0.14 * Math.sin(t * 5.2));
		for (const s of ["L", "R"]) {
			const g = s === "L" ? 1 : -1;
			const a = V(g * 9, -16, 20), m = V(g * 21, -6, 12), b = V(g * 20, 3, 1); // the wrist: under the nose, by the cheek, under the ear (the fingers reach on)
			const p = a.clone().multiplyScalar((1 - k) ** 2).addScaledVector(m, 2 * k * (1 - k)).addScaledVector(b, k * k).multiplyScalar(0.001);
			if (lick) p.add(V(g * -0.002, -0.004, 0.002 + 0.002 * Math.sin(t * 38)).multiplyScalar(lick));
			const cur = pos("hand" + s);
			arm(s, cur.lerp(onHead(P, p.x, p.y, p.z), on), headDir(P, V(g * (-0.45 + 0.2 * k), 0.75 + 0.1 * k, 0.65 - 1.0 * k)).lerp(pos("prop" + s).sub(pos("hand" + s)).normalize(), 1 - on), V(g, -0.45, 0.25), on); // elbows out to the sides: the forearms go past the cheeks, not through them
		}
	});
	// combing its flank with the teeth: twisted right round to one side
	for (const s of ["L", "R"]) {
		const g = s === "L" ? 1 : -1;
		clip("groom_flank_" + s, "reared_idle", { length: 4.6, face: { blink_L: (u, t) => 0.6 * hump(0.6, 0.9, 3.8, 4.1, t), blink_R: (u, t) => 0.6 * hump(0.6, 0.9, 3.8, 4.1, t), mouth_open: (u, t) => hump(0.7, 0.9, 3.7, 3.9, t) * (0.2 + 0.2 * Math.sin(t * 34)) } }, (u, t, P) => {
			const on = hump(0.05, 0.8, 3.8, 4.5, t), nib = 0.07 * Math.sin(t * 26) + 0.1 * Math.sin(t * 2.6);
			spread([["spine_01", 0.2], ["spine_02", 0.26], ["chest", 0.24], ["neck", 0.16], ["head", 0.14]], Y, on * g * 1.6);
			const side = V(Math.cos(g * 1.5 * on), 0, -Math.sin(g * 1.5 * on)); // the head's right, once turned
			spread([["spine_02", 0.2], ["chest", 0.3], ["neck", 0.26], ["head", 0.24]], side, on * (0.95 + nib)); // (bent in the back as much as in the neck, or it looks folded)
			for (const h of ["L", "R"]) arm(h, pos("hand" + h).add(V(g * 0.004, -0.006, 0.002).multiplyScalar(on)));
		});
	}
	// nose up, reading the air: short bursts of sniffing, turning the head between them
	clip("sniff_air", "reared_idle", { length: 4.4, face: { nose_twitch: (u, t) => 0.5 + 0.5 * Math.sin(t * 44), sniff: (u, t) => 0.6 * hump(0.3, 0.6, 3.6, 4.0, t), brow_up: () => 0.4 } }, (u, t) => {
		const on = hump(0.05, 0.6, 3.7, 4.35, t), yaw = 0.42 * (ss(1.0, 1.4, t) * 2 - ss(2.3, 2.8, t) * 3 + 0) * (1 - ss(3.6, 4.2, t));
		const burst = Math.max(hump(0.5, 0.6, 1.0, 1.1, t), hump(1.5, 1.6, 2.2, 2.3, t), hump(2.9, 3.0, 3.6, 3.7, t));
		spread(UPPER, X, -on * (0.62 + 0.08 * burst * Math.sin(t * 40)));
		spread([["chest", 0.15], ["neck", 0.4], ["head", 0.45]], Y, on * yaw);
		for (const h of ["L", "R"]) arm(h, pos("hand" + h).add(V(0, -0.007 * on, 0.001 * on)), V(h === "L" ? -0.25 : 0.25, -0.8, 0.5).multiplyScalar(on).add(pos("prop" + h).sub(pos("hand" + h)).normalize().multiplyScalar(1 - on)));
	});
	// belly: bent right over, both paws combing down
	clip("groom_belly", "reared_idle", { length: 4, face: { blink_L: (u, t) => 0.7 * hump(0.5, 0.8, 3.2, 3.5, t), blink_R: (u, t) => 0.7 * hump(0.5, 0.8, 3.2, 3.5, t) } }, (u, t, P) => {
		const on = hump(0.05, 0.7, 3.2, 3.95, t), c = 0.5 - 0.5 * Math.cos(t * 9);
		spread([["spine_01", 0.12], ["spine_02", 0.22], ["chest", 0.22], ["neck", 0.24], ["head", 0.2]], X, on * (1.55 + 0.1 * c));
		for (const s of ["L", "R"]) { const g = s === "L" ? 1 : -1; arm(s, pos("hand" + s).lerp(V(g * 0.009, 0.066 - 0.014 * c, 0.013).applyMatrix4(root.matrixWorld), on)); }
	});
	// the long stretch: chest down, forepaws out in front, a yawn
	clip("stretch", "fours_idle", { length: 3.4, face: { mouth_open: (u, t) => hump(1.0, 1.5, 2.0, 2.4, t), blink_L: (u, t) => hump(0.9, 1.3, 2.1, 2.5, t), blink_R: (u, t) => hump(0.9, 1.3, 2.1, 2.5, t) } }, (u, t, P) => {
		const on = hump(0.1, 1.1, 2.2, 3.3, t), shake = 0.01 * Math.sin(t * 50) * hump(1.2, 1.5, 2.0, 2.2, t);
		move("hips", V(0, 0.004, -0.010).multiplyScalar(on));
		spread([["spine_01", 0.5], ["spine_02", 0.3], ["chest", 0.2]], X, on * 0.56);
		spread([["neck", 0.45], ["head", 0.55]], X, -on * (0.95 + shake));
		for (const s of ["L", "R"]) { leg(s, P["foot" + s], P["q" + s]); const g = s === "L" ? 1 : -1; arm(s, onFloor(s, P["hand" + s].clone().add(V(g * 0.003, 0, 0.016).multiplyScalar(on))), P["d" + s]); } // (the paws stay flat on the floor)
	});
	// scratching behind an ear with a hind foot
	for (const s of ["L", "R"]) {
		const g = s === "L" ? 1 : -1, o = s === "L" ? "R" : "L";
		clip("scratch_" + s, "fours_idle", { length: 3.2, fps: 30, face: { blink_L: (u, t) => 0.8 * hump(0.6, 0.8, 2.3, 2.6, t), blink_R: (u, t) => 0.8 * hump(0.6, 0.8, 2.3, 2.6, t) } }, (u, t, P) => {
			const on = hump(0.05, 0.6, 2.5, 3.15, t), go = hump(0.45, 0.65, 2.3, 2.45, t), w = Math.sin(t * 2 * Math.PI * 7.5);
			move("hips", V(-g * 0.004, -0.010, 0.004).multiplyScalar(on));
			bend("hips", Z, -g * 0.22 * on);
			spread([["spine_01", 0.25], ["spine_02", 0.25], ["chest", 0.2], ["neck", 0.2], ["head", 0.1]], Y, on * g * 1.15);
			const f = V(Math.sin(g * 1.0 * on), 0, Math.cos(g * 1.0 * on)); // where it faces now
			spread([["neck", 0.5], ["head", 0.5]], f, on * g * (0.75 + 0.05 * w * go));
			leg(o, P["foot" + o], P["q" + o]);
			const ear = onHead(P, g * 0.02, 0.006, -0.002);
			const near = pos("thigh" + s).lerp(ear, 0.93).add(V(0, 0.004 * w * go, 0.003 * w * go));
			const lift = P["foot" + s].clone().lerp(near, on);
			twoBoneIK(B("thigh" + s), B("shin" + s), B("foot" + s), lift);
			for (const h of ["L", "R"]) arm(h, P["hand" + h], P["d" + h]);
		});
	}
	// a nap: folded down on its feet, chin on the counter, slow breath
	const nap = (P, k, breath) => {
		move("hips", V(0, -0.024, 0.004).multiplyScalar(k));
		spread([["spine_01", 0.5], ["spine_02", 0.5]], X, k * (0.16 - 0.022 * breath));
		spread([["chest", 1]], X, k * (-0.08 + 0.03 * breath));
		bend("neck", X, k * 0.42); bend("head", X, -k * 0.42);
		for (const s of ["L", "R"]) {
			const g = s === "L" ? 1 : -1;
			bend("ear_01" + s, X, -k * 0.35);
			leg(s, P["foot" + s].clone().add(V(g * 0.003 * k, 0, 0.002 * k)), P["q" + s]);
			arm(s, P["hand" + s].clone().add(V(g * 0.004, -0.003, 0.014).multiplyScalar(k)), V(-g * 0.15, -0.12, 1).multiplyScalar(k).add(pos("prop" + s).sub(pos("hand" + s)).normalize().multiplyScalar(1 - k)), V(g * 0.8, 0.45, -1), k); // forearms flat before it, elbows out and back
		}
	};
	const shut = () => 1;
	clip("nap_in", "fours_idle", { length: 2.4, face: { mouth_open: (u, t) => 0.8 * hump(0.2, 0.6, 1.0, 1.4, t), blink_L: (u, t) => Math.max(hump(0.3, 0.6, 1.0, 1.3, t), ss(1.6, 2.3, t)), blink_R: (u, t) => Math.max(hump(0.3, 0.6, 1.0, 1.3, t), ss(1.6, 2.3, t)) } }, (u, t, P) => {
		const y = hump(0.15, 0.6, 1.0, 1.4, t);
		nap(P, ss(0.7, 2.35, t), 0);
		spread([["neck", 0.5], ["head", 0.5]], X, -0.5 * y);
	});
	clip("nap", "fours_idle", { length: 3.2, fps: 12, loop: true, face: { blink_L: shut, blink_R: shut } }, (u, t, P) => nap(P, 1, Math.sin(Math.PI * clamp01(u / 0.75)) ** 2));
	clip("nap_out", "fours_idle", { length: 1.6, face: { blink_L: (u, t) => 1 - ss(0.1, 0.5, t), blink_R: (u, t) => 1 - ss(0.1, 0.5, t) } }, (u, t, P) => nap(P, 1 - ss(0.35, 1.5, t), 0));

	mixer.uncacheRoot(root);
	for (const [o, p, r, s] of rest) { o.position.copy(p); o.quaternion.copy(r); o.scale.copy(s); }
	root.updateMatrixWorld(true);
	anims.push(...out);
	root.userData.anim_meta = { ...readAnimMeta({ scene: root }), ...extra };
	return out;
}
