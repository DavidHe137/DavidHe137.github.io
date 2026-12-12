// Camera rig: bookmarks (SPEC §3, §7), subtle mouse parallax, intro ease-in, and dolly transitions.
import * as THREE from "three";

const v = (x, y, z) => new THREE.Vector3(x, y, z);
// pos, target, vertical fov, focus distance (m), f-stop
export const BOOKMARKS = {
	default: { pos: v(0.05, 1.06, 0.62), target: v(0.05, 0.99, -0.35), fov: 30, fStop: 2.0 },
	wide: { pos: v(0.35, 1.42, 2.55), target: v(0.1, 1.22, -0.5), fov: 38, fStop: 4.0 },
	chef: { pos: v(0.72, 1.075, 0.27), target: v(0.93, 1.04, -0.17), fov: 28, fStop: 1.8 },
	chopper: { pos: v(-0.2, 1.04, 0.22), target: v(-0.35, 0.985, -0.3), fov: 28, fStop: 1.8 },
	porters: { pos: v(-0.42, 1.05, 0.27), target: v(-0.65, 0.985, -0.48), fov: 30, fStop: 2.0 },
	herb: { pos: v(-0.55, 1.13, -0.02), target: v(-0.82, 1.07, -0.58), fov: 30, fStop: 1.8 },
	reader: { pos: v(0.42, 1.0, 0.08), target: v(0.6, 0.97, -0.45), fov: 28, fStop: 1.8 },
	posters: { pos: v(1.22, 1.42, 1.05), target: v(1.22, 1.5, -0.66), fov: 40, fStop: 5.6 },
	window: { pos: v(-0.75, 1.25, 0.55), target: v(-0.95, 1.75, -3.0), fov: 36, fStop: 2.8, focus: 600 },
};

const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const easeOut = (x) => 1 - Math.pow(1 - x, 4);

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
		dom.addEventListener("pointermove", (e) => {
			if (e.pointerType === "touch") return;
			this.pointer.set((e.clientX / innerWidth) * 2 - 1, -((e.clientY / innerHeight) * 2 - 1));
		});
		dom.addEventListener("pointerleave", () => this.pointer.set(0, 0));
		if (window.DeviceOrientationEvent && matchMedia("(pointer: coarse)").matches)
			addEventListener("deviceorientation", (e) => { if (e.gamma != null) this.pointer.set(THREE.MathUtils.clamp(e.gamma / 25, -1, 1), THREE.MathUtils.clamp((e.beta - 45) / 25, -1, 1) * 0.5); });
	}
	poseOf(b) {
		const focus = b.focus ?? b.pos.distanceTo(b.target);
		return { pos: b.pos.clone(), target: b.target.clone(), fov: b.fov, focus, fStop: b.fStop ?? 2 };
	}
	set(b) {
		const p = this.poseOf(b);
		this.pos.copy(p.pos); this.target.copy(p.target); this.fov = p.fov; this.focus = p.focus; this.fStop = p.fStop;
		this.anim = null;
	}
	current() { return { pos: this.pos.clone(), target: this.target.clone(), fov: this.fov, focus: this.focus, fStop: this.fStop }; }
	// Animate to a pose. arc lifts the path slightly so dollies feel hand-operated.
	goTo(b, duration = 1.6, { arc = 0.0, curve = ease } = {}) {
		const to = this.poseOf(b);
		const from = this.current();
		return new Promise((resolve) => { this.anim = { from, to, t: 0, duration, arc, curve, resolve }; });
	}
	intro(b, duration = 3.6) {
		const p = this.poseOf(b);
		const back = p.pos.clone().sub(p.target).normalize();
		this.set({ pos: p.pos.clone().addScaledVector(back, 0.35).add(new THREE.Vector3(-0.06, 0.07, 0)), target: p.target.clone().add(new THREE.Vector3(0, 0.05, 0)), fov: p.fov + 4, focus: p.focus * 0.4, fStop: 1.4 });
		return this.goTo(b, duration, { curve: easeOut });
	}
	update(dt) {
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
			if (a.t >= 1) { this.anim = null; a.resolve(); }
		}
		// parallax: critically-damped follow of the pointer
		if (!this.frozen) {
			const k = 1 - Math.exp(-dt * 2.5);
			this.parallax.lerp(this.pointer, k);
		}
		const cam = this.camera;
		const fwd = this.target.clone().sub(this.pos).normalize();
		const right = new THREE.Vector3().crossVectors(fwd, cam.up).normalize();
		const up = new THREE.Vector3().crossVectors(right, fwd);
		const scale = this.parallaxScale ?? 1;
		cam.position.copy(this.pos).addScaledVector(right, this.parallax.x * this.parallaxAmount.x * scale).addScaledVector(up, this.parallax.y * this.parallaxAmount.y * scale);
		cam.lookAt(this.target);
		if (cam.fov !== this.fov) { cam.fov = this.fov; cam.updateProjectionMatrix(); }
	}
}
