// Camera rig: bookmarks (SPEC §3, §7), subtle mouse parallax, intro ease-in, and dolly transitions.
import * as THREE from "three";

const v = (x, y, z) => new THREE.Vector3(x, y, z);
// pos, target, vertical fov, focus distance (m), f-stop
export const BOOKMARKS = {
	// §17 diorama: slightly elevated three-quarter view over the counter run (rat-eye shots are bookmarks)
	default: { pos: v(0.3, 1.42, 1.45), target: v(0.22, 0.98, -0.4), fov: 40, fStop: 4.0 },
	counter: { pos: v(0.3, 1.06, 0.66), target: v(0.3, 1.0, -0.35), fov: 30, fStop: 2.0 },
	wide: { pos: v(0.35, 1.42, 2.55), target: v(0.1, 1.22, -0.5), fov: 38, fStop: 4.0 },
	chef: { pos: v(0.55, 1.1, 0.3), target: v(0.82, 1.08, -0.14), fov: 28, fStop: 2.0 },
	chopper: { pos: v(-0.2, 1.04, 0.22), target: v(-0.35, 0.985, -0.3), fov: 28, fStop: 1.8 },
	porters: { pos: v(-0.42, 1.05, 0.27), target: v(-0.65, 0.985, -0.48), fov: 30, fStop: 2.0 },
	herb: { pos: v(-0.55, 1.13, -0.02), target: v(-0.82, 1.07, -0.58), fov: 30, fStop: 1.8 },
	reader: { pos: v(0.42, 1.0, 0.08), target: v(0.6, 0.97, -0.45), fov: 28, fStop: 1.8 },
	posters: { pos: v(1.15, 2.02, 1.25), target: v(1.15, 2.22, -0.66), fov: 36, fStop: 5.6 },
	window: { pos: v(-0.75, 1.25, 0.55), target: v(-0.95, 1.75, -3.0), fov: 36, fStop: 2.8, focus: 600 },
};

const _fp = new THREE.Vector3();
const _zero2 = new THREE.Vector2();
const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const easeOut = (x) => 1 - Math.pow(1 - x, 4);

// portrait / narrow screens: keep the horizontal coverage of a 1.25:1 frame, 1:1 on a phone (vertical fov capped), and
// lens-shift the frame up so the counter + window band sits centre, not the cabinet fronts
export function lensFor(fov, aspect) {
	const minAspect = THREE.MathUtils.mapLinear(THREE.MathUtils.clamp(aspect, 0.7, 1), 0.7, 1, 1, 1.25);
	if (aspect < minAspect) fov = Math.min(80, THREE.MathUtils.radToDeg(2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(fov) / 2) * minAspect / aspect)));
	return { fov, shift: aspect < 1 ? Math.min(0.06, (1 - aspect) * 0.15) : 0 };
}
export class CameraRig {
	constructor(camera, dom, { frozen = false } = {}) {
		this.camera = camera;
		this.frozen = frozen;
		this.pos = new THREE.Vector3();
		this.target = new THREE.Vector3();
		this.fov = 30;
		this.focus = 1;
		this.fStop = 2;
		this.anim = null;
		this.parallax = new THREE.Vector2();
		this.pointer = new THREE.Vector2();
		this.parallaxAmount = new THREE.Vector2(0.035, 0.018);
		this.home = "default";
		this.set(BOOKMARKS.default);
		CameraRig.active = this; // tooling hook (multi-pose shoots): import camera.js in-page and call CameraRig.active.set(pose)
		dom.addEventListener("pointermove", (e) => {
			if (e.pointerType === "touch") return;
			this.pointer.set((e.clientX / innerWidth) * 2 - 1, -((e.clientY / innerHeight) * 2 - 1));
		});
		dom.addEventListener("pointerleave", () => this.pointer.set(0, 0));
		if (window.DeviceOrientationEvent && matchMedia("(pointer: coarse)").matches)
			addEventListener("deviceorientation", (e) => { if (e.gamma != null) this.pointer.set(THREE.MathUtils.clamp(e.gamma / 25, -1, 1), THREE.MathUtils.clamp((e.beta - 45) / 25, -1, 1) * 0.5); });
	}
	poseOf(b) {
		// portrait phones: a bookmark may carry its own portrait framing (engine.json bookmarks.<k>.portrait)
		if (b.portrait && this.camera.aspect < 0.8) b = { ...b, ...b.portrait, portrait: null };
		const focus = b.focus ?? b.pos.distanceTo(b.target);
		return { pos: b.pos.clone(), target: b.target.clone(), fov: b.fov, focus, fStop: b.fStop ?? 2 };
	}
	set(b) {
		this.last = b;
		this.lastPortrait = this.camera.aspect < 0.8;
		const p = this.poseOf(b);
		this.pos.copy(p.pos); this.target.copy(p.target); this.fov = p.fov; this.focus = p.focus; this.fStop = p.fStop;
		this.anim = null;
		this.follow = b.follow || null;
		this.orbit?.release();
	}
	current() { return { pos: this.pos.clone(), target: this.target.clone(), fov: this.fov, focus: this.focus, fStop: this.fStop }; }
	// Animate to a pose. arc lifts the path slightly so dollies feel hand-operated.
	goTo(b, duration = 1.6, { arc = 0.0, curve = ease } = {}) {
		const to = this.poseOf(b);
		const from = this.current();
		this.follow = null;
		this.orbit?.release();
		if (b.follow) to.onDone = () => { this.follow = b.follow; };
		return new Promise((resolve) => { this.anim = { from, to, t: 0, duration, arc, curve, resolve }; });
	}
	intro(b, duration = 3.6) {
		const p = this.poseOf(b);
		const back = p.pos.clone().sub(p.target).normalize();
		this.set({ pos: p.pos.clone().addScaledVector(back, 0.35).add(new THREE.Vector3(-0.06, 0.07, 0)), target: p.target.clone().add(new THREE.Vector3(0, 0.05, 0)), fov: p.fov + 4, focus: p.focus * 0.4, fStop: 1.4 });
		return this.goTo(b, duration, { curve: easeOut });
	}
	update(dt) {
		const exploring = !!this.orbit?.active;
		if (exploring) {
			this.orbit.update(dt);
			// §24e: depth of field follows what is under the screen centre (main.js raycasts it into focusTarget)
			if (this.focusTarget > 0) {
				const k = this.frozen || dt === 0 ? 1 : 1 - Math.exp(-dt * 5.0);
				this.focus = Math.exp(THREE.MathUtils.lerp(Math.log(Math.max(1e-3, this.focus)), Math.log(this.focusTarget), k));
			}
		}
		if (!exploring && this.last?.portrait && !this.anim && (this.camera.aspect < 0.8) !== this.lastPortrait) this.set(this.last);
		if (this.anim) {
			const a = this.anim;
			a.t = Math.min(1, a.t + dt / a.duration);
			const k = a.curve(a.t);
			this.pos.lerpVectors(a.from.pos, a.to.pos, k);
			this.pos.y += Math.sin(Math.PI * k) * a.arc;
			this.target.lerpVectors(a.from.target, a.to.target, k);
			this.fov = THREE.MathUtils.lerp(a.from.fov, a.to.fov, k);
			// focus pulls in log space (reads like a real follow-focus)
			this.focus = Math.exp(THREE.MathUtils.lerp(Math.log(a.from.focus), Math.log(a.to.focus), k));
			this.fStop = THREE.MathUtils.lerp(a.from.fStop, a.to.fStop, k);
			if (a.t >= 1) { this.anim = null; a.to.onDone?.(); a.resolve(); }
		}
		// bookmarks that follow a live object (bookmarkTargets): the framing offset stays fixed, the subject is
		// tracked with a soft critically-damped follow (exact under ?t= / frozen, where dt is 0)
		if (this.follow && !this.anim) {
			const f = this.follow;
			f.node.getWorldPosition(_fp).add(f.offset);
			const k = this.frozen || dt === 0 ? 1 : 1 - Math.exp(-dt * 3.0);
			this.target.lerp(_fp, k);
			this.pos.copy(this.target).add(f.camOffset);
			this.focus = f.camOffset.length();
		}
		// parallax: critically-damped follow of the pointer
		// (off while the user explores: the camera is theirs, a drifting offset would fight the drag)
		if (!this.frozen) {
			const k = 1 - Math.exp(-dt * 2.5);
			this.parallax.lerp(exploring ? _zero2 : this.pointer, k);
		}
		const cam = this.camera;
		const fwd = this.target.clone().sub(this.pos).normalize();
		const right = new THREE.Vector3().crossVectors(fwd, cam.up).normalize();
		const up = new THREE.Vector3().crossVectors(right, fwd);
		const scale = this.parallaxScale ?? 1;
		cam.position.copy(this.pos).addScaledVector(right, this.parallax.x * this.parallaxAmount.x * scale).addScaledVector(up, this.parallax.y * this.parallaxAmount.y * scale);
		cam.lookAt(this.target);
		const { fov, shift } = lensFor(this.fov, cam.aspect);
		const off = cam.view?.enabled ? cam.view.offsetY : 0;
		if (cam.fov !== fov || Math.abs(off + shift * 1000) > 1e-6) {
			cam.fov = fov;
			// (setViewOffset also sets camera.aspect = full width / full height: a square frame here stretched every phone's
			// picture to 1:1)
			const w = 1000 * cam.aspect;
			if (shift > 0) cam.setViewOffset(w, 1000, 0, -shift * 1000, w, 1000); else cam.clearViewOffset();
			cam.updateProjectionMatrix();
		}
	}
}

// §13 film: 10 s move. Opens on the rainy window and the bridge, racks focus from the city to the
// glass, then cranes down to the counter as the brigade cooks.
export let FILM_KEYS = [
	// t, pos, target, fov, focus, fStop
	[0.0, [-0.35, 1.38, 0.35], [-0.9, 1.75, -3.0], 34, 600, 2.8],
	[2.2, [-0.38, 1.36, 0.25], [-0.9, 1.72, -3.0], 33, 600, 2.8],
	[3.6, [-0.4, 1.34, 0.15], [-0.85, 1.62, -3.0], 32, 1.05, 2.0],
	[6.5, [0.0, 1.22, 0.7], [0.0, 1.02, -0.4], 32, 1.15, 2.2],
	[10.0, [0.3, 1.08, 0.66], [0.3, 1.0, -0.35], 30, 0.95, 2.0],
];
const smooth = (x) => x * x * (3 - 2 * x);
export function filmPose(t) {
	const k = FILM_KEYS;
	let i = 0;
	while (i < k.length - 2 && t > k[i + 1][0]) i++;
	const a = k[i], b = k[i + 1];
	const u = smooth(Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0]))));
	const L = (x, y) => x + (y - x) * u;
	return {
		pos: v(L(a[1][0], b[1][0]), L(a[1][1], b[1][1]), L(a[1][2], b[1][2])),
		target: v(L(a[2][0], b[2][0]), L(a[2][1], b[2][1]), L(a[2][2], b[2][2])),
		fov: L(a[3], b[3]),
		focus: Math.exp(L(Math.log(a[4]), Math.log(b[4]))),
		fStop: L(a[5], b[5]),
	};
}

// Apply content/scene/engine.json (bookmarks + film keys). Keeps code defaults for anything missing.
export function applyCameraData(data) {
	const pose = (b) => ({ pos: v(...b.pos), target: v(...b.target), fov: b.fov ?? 30, fStop: b.fStop ?? 2, ...(b.focus ? { focus: b.focus } : {}) });
	for (const [k, b] of Object.entries(data?.bookmarks || {})) BOOKMARKS[k] = { ...pose(b), ...(b.portrait ? { portrait: pose({ fov: b.fov, fStop: b.fStop, ...b.portrait }) } : {}) };
	if (data?.film?.keys?.length > 1) FILM_KEYS = data.film.keys;
}
// Re-aim bookmarks at live scene objects (rats move with the director's layout).
export function resolveBookmarkTargets(data, scene) {
	for (const [k, r] of Object.entries(data?.bookmarkTargets || {})) {
		if (k.startsWith("_") || !BOOKMARKS[k]) continue;
		const o = scene.getObjectByName(r.node);
		if (!o) continue;
		const p = new THREE.Vector3();
		o.getWorldPosition(p).add(new THREE.Vector3(...(r.offset || [0, 0, 0])));
		const b = BOOKMARKS[k];
		if (r.cam) {
			const q = new THREE.Quaternion();
			o.getWorldQuaternion(q);
			// keep the camera level: use only the object's heading
			const yaw = new THREE.Euler().setFromQuaternion(q, "YXZ").y;
			const c = new THREE.Vector3(...r.cam).applyAxisAngle(new THREE.Vector3(0, 1, 0), yaw);
			b.pos = p.clone().add(c);
		} else b.pos = p.clone().add(b.pos.clone().sub(b.target));
		b.target = p;
		if (r.follow !== false) b.follow = { node: o, offset: new THREE.Vector3(...(r.offset || [0, 0, 0])), camOffset: b.pos.clone().sub(p) };
		delete b.focus;
	}
}
