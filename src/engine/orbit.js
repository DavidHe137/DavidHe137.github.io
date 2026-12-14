// §24e explorable camera: drag to orbit, right-drag / two fingers to pan, wheel / pinch to zoom, with inertia and
// hard limits that keep the camera inside the built part of the room. Double-click or the "home" button eases back.
//
// It drives CameraRig (camera.js) directly: while the user explores, rig.pos / rig.target are written here and the
// rig's own animation, follow and pointer parallax are off. A rig.goTo() (poster, home) takes over again.
// Limits live in content/scene/engine.json -> explore (see DEFAULTS); everything is in world metres / degrees.
//   yaw:    azimuth of the camera around its target, 0 = camera on +Z looking at -Z (the back wall). The room is
//           only built on the -Z side (back wall z -0.66..-0.9, side walls x -2.6..3.05, floor 0, ceiling 3).
//   pitch:  elevation of the camera above its target (positive = looking down).
//   dist:   camera-target distance.
//   target: box the orbit centre is kept in (the counter run, the posters, the window).
//   cam:    box the camera itself is kept in (above the counter top, in front of the cabinets, under the ceiling).
//   avoid:  boxes inside that box the camera may not enter (pushed out toward +Z).
import * as THREE from "three";

export const DEFAULTS = {
	yaw: [-42, 42], pitch: [-12, 60], dist: [0.18, 2.9],
	target: { min: [-1.75, 0.86, -0.72], max: [2.25, 2.1, 0.15] },
	cam: { min: [-1.85, 0.97, 0.12], max: [2.6, 2.35, 2.75] },
	// solids the camera is pushed out of, toward +Z (the open side): the fridge, the range hood column
	avoid: [{ min: [1.95, 0, -0.8], max: [3.1, 1.95, 0.32] }, { min: [0.95, 1.6, -0.8], max: [1.9, 3, 0.22] }],
	rotateSpeed: 0.0055, // rad per css px
	damping: 6.0, // 1/s, inertia decay
	zoomSpeed: 0.0012, // per wheel delta unit
	dragPx: 6, // a press that moves less than this is a click
};
const D2R = Math.PI / 180;
const _v = new THREE.Vector3(), _r = new THREE.Vector3(), _u = new THREE.Vector3(), _f = new THREE.Vector3();

export class OrbitInput {
	constructor(rig, dom, opts = {}) {
		this.rig = rig;
		this.dom = dom;
		this.set(opts);
		this.enabled = true;
		this.active = false; // the user has taken the camera (until home / a rig.goTo)
		this.vel = { yaw: 0, pitch: 0, px: 0, py: 0, zoom: 0 };
		this.ptrs = new Map();
		this.dragged = false; // the last press was a drag: swallow the click that follows
		this.lastInput = -1e9;
		this.onChange = null; // (active) => {} for the home button
		rig.orbit = this;
		const opt = { passive: false };
		dom.addEventListener("pointerdown", (e) => this._down(e));
		dom.addEventListener("pointermove", (e) => this._move(e));
		dom.addEventListener("pointerup", (e) => this._up(e));
		dom.addEventListener("pointercancel", (e) => this._up(e));
		dom.addEventListener("wheel", (e) => this._wheel(e), opt);
		dom.addEventListener("contextmenu", (e) => e.preventDefault());
		addEventListener("keydown", (e) => this._key(e));
	}
	set(opts) {
		const o = { ...DEFAULTS, ...opts };
		o.target = { ...DEFAULTS.target, ...(opts.target || {}) };
		o.cam = { ...DEFAULTS.cam, ...(opts.cam || {}) };
		this.o = o;
		this.tMin = new THREE.Vector3(...o.target.min); this.tMax = new THREE.Vector3(...o.target.max);
		this.cMin = new THREE.Vector3(...o.cam.min); this.cMax = new THREE.Vector3(...o.cam.max);
		this.avoid = (o.avoid || []).map((b) => new THREE.Box3(new THREE.Vector3(...b.min), new THREE.Vector3(...b.max)));
	}
	// Spherical state from the rig's current pose (called when the user grabs the camera)
	_grab() {
		const r = this.rig;
		if (!this.active) {
			if (r.anim) { r.anim = null; } // cancel intro / dolly where it is
			r.follow = null;
			// bake the parallax offset into the pose so grabbing doesn't jump
			r.pos.copy(r.camera.position);
			r.parallax.set(0, 0);
			this.active = true;
			this.onChange?.(true);
		}
		_v.copy(r.pos).sub(r.target);
		this.dist = Math.max(1e-3, _v.length());
		this.yaw = Math.atan2(_v.x, _v.z);
		this.pitch = Math.asin(THREE.MathUtils.clamp(_v.y / this.dist, -1, 1));
		this.lastInput = performance.now();
	}
	resume() { this._grab(); } // re-take an explored pose after a poster closes (shows the home button again)
	release() { // a rig.goTo() / set() takes the camera back
		if (!this.active) return;
		this.active = false;
		this.vel.yaw = this.vel.pitch = this.vel.px = this.vel.py = this.vel.zoom = 0;
		this.onChange?.(false);
	}
	_down(e) {
		if (!this.enabled) return;
		this.dom.setPointerCapture?.(e.pointerId);
		this.ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, button: e.button, shift: e.shiftKey || e.ctrlKey || e.metaKey });
		if (this.ptrs.size === 1) this.dragged = false;
		this._pinch = null;
	}
	_move(e) {
		const p = this.ptrs.get(e.pointerId);
		if (!p || !this.enabled) return;
		const dx = e.clientX - p.x, dy = e.clientY - p.y;
		p.x = e.clientX; p.y = e.clientY;
		if (!this.dragged && Math.hypot(p.x - p.x0, p.y - p.y0) < this.o.dragPx && this.ptrs.size === 1) return;
		if (!this.dragged) { this.dragged = true; this._grab(); }
		this.lastInput = performance.now();
		const dt = Math.max(1 / 240, (e.timeStamp - (this._lastT ?? e.timeStamp - 16)) / 1000);
		this._lastT = e.timeStamp;
		if (this.ptrs.size >= 2) {
			// two fingers: pan with the midpoint, pinch to zoom
			const [a, b] = [...this.ptrs.values()];
			const mid = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }, d = Math.hypot(a.x - b.x, a.y - b.y);
			if (this._pinch) {
				this._pan(mid.x - this._pinch.x, mid.y - this._pinch.y, dt);
				if (d > 1 && this._pinch.d > 1) this._zoom(Math.log(this._pinch.d / d), dt);
			}
			this._pinch = { x: mid.x, y: mid.y, d };
			return;
		}
		if (p.button === 2 || p.button === 1 || p.shift) this._pan(dx, dy, dt);
		else this._rotate(dx, dy, dt);
	}
	_up(e) {
		this.ptrs.delete(e.pointerId);
		this._pinch = null;
		// a finger lifted after a pause: no fling
		if (performance.now() - this.lastInput > 90) this.vel.yaw = this.vel.pitch = this.vel.px = this.vel.py = 0;
	}
	_wheel(e) {
		if (!this.enabled) return;
		e.preventDefault();
		this._grab();
		let d = e.deltaY * (e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? 400 : 1);
		if (e.ctrlKey) d *= 3; // trackpad pinch arrives as ctrl+wheel with small deltas
		this.vel.zoom += THREE.MathUtils.clamp(d * this.o.zoomSpeed, -0.6, 0.6) * this.o.damping;
	}
	_key(e) {
		if (!this.enabled || e.target?.closest?.("input,textarea,a,button,[role=dialog]")) return;
		if (e.key === "Home" || e.key === "h" || e.key === "H") { this.onHome?.(); return; }
		const k = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
		if (!k) return;
		e.preventDefault();
		this._grab();
		this.vel.yaw += k[0] * 1.2; this.vel.pitch += k[1] * 0.8;
	}
	_rotate(dx, dy, dt) {
		const s = this.o.rotateSpeed;
		this._applyRot(-dx * s, dy * s);
		this.vel.yaw = THREE.MathUtils.lerp(this.vel.yaw, (-dx * s) / dt, 0.5);
		this.vel.pitch = THREE.MathUtils.lerp(this.vel.pitch, (dy * s) / dt, 0.5);
	}
	_applyRot(dyaw, dpitch) { this.yaw += dyaw; this.pitch += dpitch; this._commit(); }
	// pan in the view plane; screen px -> metres at the target distance
	_pan(dx, dy, dt) {
		const k = this._pxToM();
		this._applyPan(-dx * k, dy * k);
		this.vel.px = THREE.MathUtils.lerp(this.vel.px, (-dx * k) / dt, 0.5);
		this.vel.py = THREE.MathUtils.lerp(this.vel.py, (dy * k) / dt, 0.5);
	}
	_pxToM() { return (2 * this.dist * Math.tan(this.rig.camera.fov * 0.5 * D2R)) / Math.max(1, this.dom.clientHeight || innerHeight); }
	_applyPan(mx, my) {
		const cam = this.rig.camera;
		_f.copy(this.rig.target).sub(this.rig.pos).normalize();
		_r.crossVectors(_f, cam.up).normalize();
		_u.crossVectors(_r, _f);
		this.rig.target.addScaledVector(_r, mx).addScaledVector(_u, my);
		this._commit();
	}
	_zoom(dlog) { this.dist *= Math.exp(dlog); this._commit(); }
	// clamp to the limits and write rig.pos / rig.target
	_commit() {
		const o = this.o, r = this.rig;
		this.yaw = THREE.MathUtils.clamp(this.yaw, o.yaw[0] * D2R, o.yaw[1] * D2R);
		this.pitch = THREE.MathUtils.clamp(this.pitch, o.pitch[0] * D2R, o.pitch[1] * D2R);
		this.dist = THREE.MathUtils.clamp(this.dist, o.dist[0], o.dist[1]);
		r.target.clamp(this.tMin, this.tMax);
		const cp = Math.cos(this.pitch);
		r.pos.set(Math.sin(this.yaw) * cp, Math.sin(this.pitch), Math.cos(this.yaw) * cp).multiplyScalar(this.dist).add(r.target);
		_v.copy(r.pos).clamp(this.cMin, this.cMax);
		for (const b of this.avoid) if (b.containsPoint(_v)) _v.z = b.max.z;
		if (!_v.equals(r.pos)) {
			// the camera hit a wall of its box: keep it there and re-derive the orbit (no tug-of-war next frame)
			r.pos.copy(_v);
			_v.copy(r.pos).sub(r.target);
			this.dist = Math.max(1e-3, _v.length());
			this.yaw = Math.atan2(_v.x, _v.z);
			this.pitch = Math.asin(THREE.MathUtils.clamp(_v.y / this.dist, -1, 1));
		}
	}
	// Inertia; called from CameraRig.update
	update(dt) {
		if (!this.active || dt <= 0) return;
		const v = this.vel;
		const held = this.ptrs.size > 0;
		if (!held) {
			if (v.yaw || v.pitch) this._applyRot(v.yaw * dt, v.pitch * dt);
			if (v.px || v.py) this._applyPan(v.px * dt, v.py * dt);
		}
		if (v.zoom) this._zoom(v.zoom * dt);
		const k = Math.exp(-dt * this.o.damping);
		for (const key of ["yaw", "pitch", "px", "py"]) { if (!held) v[key] *= k; if (Math.abs(v[key]) < 1e-4) v[key] = 0; }
		v.zoom *= Math.exp(-dt * this.o.damping * 1.4); if (Math.abs(v.zoom) < 1e-4) v.zoom = 0;
	}
	// a drag happened on the last press: the click that follows must not open a poster or toggle the record player
	consumeDrag() { const d = this.dragged; this.dragged = false; return d; }
	// tooling: put the camera at an explicit orbit (clamped like user input). Returns the clamped state.
	setOrbit({ yaw, pitch, dist, target }) {
		this._grab();
		if (target) this.rig.target.set(...target);
		if (yaw !== undefined) this.yaw = yaw * D2R;
		if (pitch !== undefined) this.pitch = pitch * D2R;
		if (dist !== undefined) this.dist = dist;
		this._commit();
		return { yaw: this.yaw / D2R, pitch: this.pitch / D2R, dist: this.dist, target: this.rig.target.toArray(), pos: this.rig.pos.toArray() };
	}
}
