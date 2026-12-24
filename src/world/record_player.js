// Record player runtime (dance track, record unit; SPEC §11, §19; docs/agent-notes/dance.md).
//
//   import { install, createRecordPlayer } from "./record_player.js";
//   const rp = createRecordPlayer(gltf.scene, { THREE });
//   rp.setState("cueing", t)   // "off" | "cueing" | "playing" | "stopping" | "skipping"
//   rp.setProgress(0.42)       // song progress 0..1 (tonearm tracks inward while playing)
//   rp.update(dt, t)           // deterministic: pose is a pure function of t and the setState history
//   rp.onClick(cb)             // cb({ state, t }) when the engine reports a click via rp.click()
//   rp.hitMeshes               // meshes to raycast for hover/click (the engine owns highlight + cursor)
//   rp.collider                // the hidden col_record_player box (for rat navigation)
//   rp.sockets                 // { needle, record_center, tonearm_rest, tonearm_lead_in, tonearm_run_out, rat_stage }
//
// No audio here (music.js owns audio). Animate only from the t passed to update(); transitions are
// keyed to the t at which setState was called (pass it; otherwise the last update's t is used).
// Every time-dependent quantity is closed-form, so jumping straight to any t gives the same pose.

const STATES = ["off", "cueing", "playing", "stopping", "skipping"];
const CUE_DUR = 1.6;
const STOP_ARM_DUR = 1.7;
const STOP_SPIN_TAU = 0.62; // platter coast-down time constant (s) -> ~2 s to a visual stop
const SPIN_UP_TAU = 0.32;
const SKIP_PERIOD = 0.8;
const SKIP_SPEED = 0.32; // fraction of rated speed while skipping

const clamp01 = (x) => Math.min(1, Math.max(0, x));
const lerp = (a, b, t) => a + (b - a) * t;
const easeInOut = (x) => { x = clamp01(x); return x * x * x * (x * (x * 6 - 15) + 10); };
const easeOut = (x) => { x = clamp01(x); return 1 - (1 - x) ** 3; };
const easeIn = (x) => { x = clamp01(x); return x * x * x; };
// overshooting ease (back-out) for the swing, settles at 1
const backOut = (x, s = 1.2) => { x = clamp01(x) - 1; return 1 + x * x * ((s + 1) * x + s); };
const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

export function createRecordPlayer(root, { THREE, renderer, scene } = {}) {
	const object = root.getObjectByName("record_player") || root;
	if (object !== root) object.position.z += 0.0095; // its open lid stood 9 mm in the post of the window behind it
	let meta = {};
	try { meta = JSON.parse(object.userData.rp_meta || "{}"); } catch { meta = {}; }
	const Y = meta.yaw || { rest: 0.06, lead_in: -0.749, run_out: -1.01 };
	const LIFT = meta.lift_rad ?? -0.065;
	const CUE_UP = meta.cue_up_rad ?? -0.42;
	const OMEGA = ((meta.rpm || 45) * 2 * Math.PI) / 60;
	const DIR = meta.platter_dir ?? -1;
	const ARM_L = meta.arm_length || 0.135;

	const n = (name) => object.getObjectByName(name);
	const platter = n("rp_platter");
	const tonearm = n("rp_tonearm");
	const lift = n("rp_tonearm_lift");
	const cue = n("rp_cue_lever");
	const lid = n("rp_lid");
	const record = n("record");
	const label = n("record_label");
	const collider = object.getObjectByName("col_record_player");
	if (collider) { collider.visible = false; collider.userData.collider = true; }
	const sockets = {};
	for (const k of ["needle", "record_center", "tonearm_rest", "tonearm_lead_in", "tonearm_run_out", "rat_stage"]) sockets[k] = n(`socket_${k}`) || null;

	// record + label ride on a warp pivot so the disc can wobble a hair (a gently warped 7").
	let warp = null;
	if (platter && record && THREE) {
		object.updateMatrixWorld(true);
		warp = new THREE.Group();
		warp.name = "rp_record_warp";
		warp.position.y = 0.0004; // lift a hair so the tilted disc never dips into the mat
		platter.add(warp);
		for (const o of [record, label]) if (o) warp.attach(o);
	}

	// materials: anisotropic vinyl sheen, lamp handle
	const hitMeshes = [];
	let lampMat = null, lampOn = 7.0, lampIdle = 0;
	object.traverse((o) => {
		if (!o.isMesh || o === collider) return;
		hitMeshes.push(o);
		const m = o.material;
		if (!m) return;
		if (/^LAMP_/.test(m.name)) {
			lampMat = m;
			// the suitcase's pilot jewel has a flat emissive colour; the mcm grille glow carries its own
			// amber gradient in emissiveMap (keep its colour). Strength/idle come from material extras.
			if (!m.emissiveMap) m.emissive?.set?.(0xff5a1e);
			else m.emissive?.set?.(0xffffff);
			lampOn = m.userData.on_strength ?? 7.0;
			lampIdle = m.userData.idle_level ?? 0;
			m.emissiveIntensity = lampOn * lampIdle;
		}
		if (m.userData.acrylic || /^MAT_acrylic/.test(m.name)) {
			// cheap smoked acrylic: plain transparency, no transmission; draw after opaque, no depth write
			m.transparent = true;
			m.depthWrite = false;
			o.renderOrder = 2;
			o.castShadow = false;
		}
		if (/^VINYL_/.test(m.name) && THREE && !m.userData.rpUpgraded) {
			const pm = new THREE.MeshPhysicalMaterial();
			THREE.MeshStandardMaterial.prototype.copy.call(pm, m);
			pm.name = m.name;
			pm.anisotropy = 0.3;
			pm.anisotropyMap = tangentialAnisotropyMap(THREE);
			pm.clearcoat = 0.2;
			pm.clearcoatRoughness = 0.12;
			pm.specularIntensity = 0.55;   // black vinyl: keep the warm room from washing it bronze
			pm.envMapIntensity = 0.55;
			pm.userData.rpUpgraded = true;
			o.material = pm;
		}
	});
	// sharper grazing-angle texture filtering (grille weave, grooves, tolex grain)
	const maxAniso = renderer?.capabilities?.getMaxAnisotropy?.() || 0;
	if (maxAniso) object.traverse((o) => {
		const m = o.material;
		if (!m) return;
		for (const k of ["map", "normalMap", "roughnessMap", "metalnessMap"]) if (m[k]) m[k].anisotropy = Math.min(8, maxAniso);
	});
	// SPEC §21: resolve the sill through the scene, never trust baked coordinates blindly.
	// If the environment's socket_window_sill is present, drop the player onto its height.
	const sill = scene?.getObjectByName?.("socket_window_sill");
	if (sill && THREE) {
		const p = new THREE.Vector3();
		sill.getWorldPosition(p);
		const parentInv = object.parent ? object.parent.matrixWorld.clone().invert() : new THREE.Matrix4();
		const w = object.getWorldPosition(new THREE.Vector3());
		if (Math.abs(w.y - p.y) > 1e-4 && Math.abs(w.y - p.y) < 0.1) {
			w.y = p.y;
			object.position.copy(w.applyMatrix4(parentInv));
		}
	} else if (scene && !sill) console.warn("record_player: socket_window_sill not found; using the baked placement");
	const contact = object.getObjectByName("rp_contact_shadow");
	if (contact) { contact.castShadow = false; contact.receiveShadow = false; contact.renderOrder = 1; if (contact.material) contact.material.depthWrite = false; }

	// ---- state history (deterministic)
	let progress = 0;
	let lastT = 0;
	let cur = { state: "off", t0: -1e9, from: { yaw: Y.rest, lift: 0, ang: 0, w: 0, lamp: 0 } };
	const clickCbs = new Set();

	const playYaw = (p) => lerp(Y.lead_in, Y.run_out, clamp01(p));

	// platter angle + angular velocity, closed form from the state's start
	function spin(seg, t) {
		const tau = Math.max(0, t - seg.t0);
		const { ang: a0, w: w0 } = seg.from;
		let w1, k;
		switch (seg.state) {
			case "off": if (w0 === 0) return { ang: a0, w: 0 }; w1 = 0; k = STOP_SPIN_TAU; break;
			case "cueing":
			case "playing": w1 = OMEGA; k = SPIN_UP_TAU; break;
			case "skipping": w1 = OMEGA * SKIP_SPEED; k = SPIN_UP_TAU; break;
			case "stopping": w1 = 0; k = STOP_SPIN_TAU; break;
			default: w1 = 0; k = 1;
		}
		const e = Math.exp(-tau / k);
		let w = w1 + (w0 - w1) * e;
		let ang = a0 + w1 * tau + (w0 - w1) * k * (1 - e);
		if ((seg.state === "stopping" || seg.state === "off") && w < 0.02) w = 0; // friction finally wins
		return { ang, w };
	}

	// arm move: lift, swing (with a little overshoot), lower onto `yaw1` with a tiny settle bounce
	function armMove(from, yaw1, tau, dur = CUE_DUR, landLift = 0, overshoot = 0.9) {
		const s = dur / CUE_DUR;
		const tLift = 0.34 * s, tSwing0 = 0.36 * s, tSwing1 = 1.12 * s, tDrop0 = 1.08 * s, tDrop1 = 1.46 * s;
		// anticipation: the arm eases a hair the other way before it goes
		const dirn = Math.sign(yaw1 - from.yaw) || 1;
		const antic = -dirn * 0.012 * Math.sin(Math.PI * clamp01(tau / (0.3 * s)));
		const sw = overshoot > 0 ? backOut((tau - tSwing0) / (tSwing1 - tSwing0), overshoot) : easeInOut((tau - tSwing0) / (tSwing1 - tSwing0));
		let yaw = lerp(from.yaw, yaw1, sw) + (tau < 0.3 * s ? antic : 0);
		let l;
		if (tau < tDrop0) l = lerp(from.lift, LIFT, easeOut(tau / tLift));
		else {
			const d = (tau - tDrop0) / (tDrop1 - tDrop0);
			l = lerp(LIFT, landLift, easeIn(d));
			if (d >= 1) { // touchdown settle: tiny damped bounce
				const q = tau - tDrop1;
				l = landLift + LIFT * 0.07 * Math.exp(-q * 14) * Math.abs(Math.sin(q * 30));
			}
		}
		return { yaw, lift: l, done: tau >= tDrop1 + 0.15 };
	}

	function poseAt(seg, t) {
		const tau = Math.max(0, t - seg.t0);
		const sp = spin(seg, t);
		const f = seg.from;
		let yaw = Y.rest, l = 0, lamp = 0;
		const onRecord = (y) => y < Y.lead_in + 0.05; // needle over the grooves
		const warpLift = (ang) => -0.0018 * (1 + Math.sin(ang + 0.7)) * 0.5 / (ARM_L / 0.135);
		switch (seg.state) {
			case "off": {
				// already resting -> hold; otherwise put the arm away like "stopping" (lamp off at once)
				if (Math.abs(f.yaw - Y.rest) < 1e-3 && Math.abs(f.lift) < 1e-3) { yaw = Y.rest; l = 0; }
				else { const m = armMove(f, Y.rest, tau, STOP_ARM_DUR, 0, 0); yaw = m.yaw; l = m.lift; }
				lamp = 0;
				break;
			}
			case "cueing": {
				const m = armMove(f, Y.lead_in, tau);
				yaw = m.yaw; l = m.lift + (m.done ? warpLift(sp.ang) : 0);
				lamp = easeOut(tau / 0.25);
				break;
			}
			case "playing": {
				const target = playYaw(progress);
				const near = Math.abs(f.yaw - target) < 0.06 && f.lift > LIFT * 0.5;
				if (near) {
					const b = easeInOut(tau / 0.35);
					yaw = lerp(f.yaw, target, b);
					l = lerp(f.lift, 0, b);
				} else {
					const m = armMove(f, target, tau);
					yaw = m.yaw; l = m.lift;
				}
				// eccentricity sway + warp ride
				yaw += 0.0022 * Math.sin(sp.ang * DIR * -1 + 1.3) * clamp01(tau / 0.6);
				if (l > LIFT * 0.2) l += warpLift(sp.ang);
				lamp = 1;
				break;
			}
			case "skipping": {
				const target = Y.lead_in - 0.03;
				const settle = Math.abs(f.yaw - target) < 0.06 && f.lift > LIFT * 0.5 ? 0.35 : CUE_DUR;
				let m;
				if (settle < 1) { const b = easeInOut(tau / settle); m = { yaw: lerp(f.yaw, target, b), lift: lerp(f.lift, 0, b) }; }
				else m = armMove(f, target, tau);
				yaw = m.yaw; l = m.lift;
				const ts = tau - settle - 0.2;
				if (ts > 0) {
					const k = Math.floor(ts / SKIP_PERIOD);
					const ph = ts - k * SKIP_PERIOD;
					// hop: quick pop up, gravity fall, then a soft little rebound
					const up = 0.09, fall = 0.17;
					const hop = ph < up ? easeOut(ph / up) : ph < up + fall ? 1 - ((ph - up) / fall) ** 2 : 0;
					const reb = ph >= up + fall ? 0.18 * Math.exp(-(ph - up - fall) * 18) * Math.abs(Math.sin((ph - up - fall) * 40)) : 0;
					l += LIFT * 0.65 * (hop + reb); // ~9 mm hop at the stylus: readable from the default camera
					// each hop lands a groove or two off, then the arm drifts back
					const jump = (hash(k) - 0.35) * 0.016;
					const drift = Math.exp(-ph * 3.2);
					yaw += jump * (ph < up ? easeOut(ph / up) : drift);
					// tiny jitter right after landing
					const j = ph - up - fall;
					if (j > 0) yaw += 0.0012 * Math.exp(-j * 22) * Math.sin(j * 95 + k);
				}
				lamp = 0.85 + 0.15 * Math.sin(tau * 1.7);
				break;
			}
			case "stopping": {
				// lift first, then back to the rest and down onto it
				// parks into the fork without overshooting past it (the fork would stop it)
				const m = armMove(f, Y.rest, tau, STOP_ARM_DUR, 0, 0);
				yaw = m.yaw; l = m.lift;
				lamp = 1 - easeInOut(tau / 1.8);
				break;
			}
		}
		void onRecord;
		return { yaw, lift: l, ang: sp.ang, w: sp.w, lamp };
	}

	function apply(p) {
		if (tonearm) tonearm.rotation.y = p.yaw;
		if (lift) lift.rotation.x = p.lift;
		if (cue) cue.rotation.x = CUE_UP * clamp01(p.lift / LIFT);
		if (platter) platter.rotation.y = DIR * p.ang;
		if (warp) { warp.rotation.x = 0.0045; warp.rotation.z = 0.0025; }
		if (lampMat) lampMat.emissiveIntensity = lampOn * (lampIdle + (1 - lampIdle) * clamp01(p.lamp)); // standby glow -> full while playing
	}

	// music.js states are accepted as aliases, so music.onState can feed setState directly
	const ALIAS = { loading: "cueing", paused: "stopping", blocked: "skipping", stopped: "stopping" };
	function setState(state, t = lastT) {
		if (state === "loading" && cur.state === "playing") return api; // buffering mid-song: keep the needle down
		if (ALIAS[state]) state = ALIAS[state];
		if (state === "off" && cur.state !== "off" && cur.state !== "stopping") state = "stopping"; // music "off" while playing → lift the arm
		if (!STATES.includes(state)) { console.warn(`record_player: unknown state ${state}, ignored`); return api; }
		if (state === cur.state) return api; // repeated notifications (e.g. buffering → playing) keep the current motion
		const p = poseAt(cur, t);
		cur = { state, t0: t, from: { yaw: p.yaw, lift: Math.min(0, p.lift), ang: p.ang, w: p.w, lamp: p.lamp } };
		return api;
	}

	const api = {
		object, hitMeshes, collider, sockets, meta,
		get state() {
			if (cur.state === "stopping" && lastT - cur.t0 > Math.max(STOP_ARM_DUR + 0.2, 2.6)) return "off";
			return cur.state;
		},
		setState,
		setProgress(p) { progress = clamp01(p); return api; },
		get progress() { return progress; },
		poseAt: (t) => poseAt(cur, t),
		update(dt, t) {
			lastT = t;
			apply(poseAt(cur, t));
		},
		click() { for (const cb of clickCbs) cb({ state: api.state, t: lastT }); },
		onClick(cb) { clickCbs.add(cb); return () => clickCbs.delete(cb); },
		dispose() {
			clickCbs.clear();
			object.traverse((o) => { if (o.material?.anisotropyMap?.userData?.rpOwned) o.material.anisotropyMap.dispose(); });
		},
	};
	apply(poseAt(cur, 0));
	return api;
}

let _anisoTex = null;
function tangentialAnisotropyMap(THREE, N = 256) {
	if (_anisoTex) return _anisoTex;
	const data = new Uint8Array(N * N * 4);
	for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
		const x = (i + 0.5) / N - 0.5, y = (j + 0.5) / N - 0.5;
		const r = Math.hypot(x, y) || 1;
		const tx = -y / r, ty = x / r; // tangential direction in UV space
		const k = (j * N + i) * 4;
		data[k] = Math.round((tx * 0.5 + 0.5) * 255);
		data[k + 1] = Math.round((ty * 0.5 + 0.5) * 255);
		const rr = Math.hypot(x, y) * 2; // groove band ~0.62..0.96 of the radius
		data[k + 2] = rr > 0.6 && rr < 0.97 ? 255 : 40;
		data[k + 3] = 255;
	}
	_anisoTex = new THREE.DataTexture(data, N, N, THREE.RGBAFormat);
	_anisoTex.colorSpace = THREE.NoColorSpace;
	_anisoTex.minFilter = THREE.LinearMipmapLinearFilter;
	_anisoTex.magFilter = THREE.LinearFilter;
	_anisoTex.generateMipmaps = true;
	_anisoTex.needsUpdate = true;
	_anisoTex.userData.rpOwned = true;
	return _anisoTex;
}

// SPEC §11 hook: install(root, ctx) -> { update, dispose, player }
export async function install(root, ctx = {}) {
	const player = createRecordPlayer(root, { THREE: ctx.THREE, renderer: ctx.renderer, scene: ctx.scene });
	root.userData.recordPlayer = player;
	if (ctx.t != null) player.update(0, ctx.t);
	return { update: (dt, t) => player.update(dt, t), dispose: () => player.dispose(), player };
}
export const applyMaterials = install;
