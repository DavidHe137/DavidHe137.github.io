// Director v2 — data-driven choreography of the brigade (animation track; SPEC §18, §21).
//
// API (stable; old fields kept as aliases)
//   import { createDirector, install } from "./characters/director.js";
//   const d = await createDirector({
//     scene,                      // THREE.Scene; the director adds object stand-ins / props to it
//     anims,                      // loaded rat_anims.glb (GLTF)
//     rats,                       // optional { id: Object3D } already created (rat.js createRat().object)
//     ratFactory,                 // optional async (id, rosterEntry) => Object3D for missing roster ids
//     props, stands,              // props.js api: props.dyn (dyn_* nodes) / props.stands (stand_* nodes)
//     config, configUrl,          // animation.json object or URL (default /content/scene/animation.json)
//     quality: 'high'|'medium'|'low', seed,
//   });
//   d.update(dt)                  // advance the master clock (wraps at d.duration)
//   d.setTime(t)                  // jump deterministically (springs warmed from t-2.5 s)
//   d.setLookTarget(v3|null)      // the reader (head chef) looks at a world point (hovered poster)
//   d.enterDance(beatClock) / d.exitDance()   // §19: recipe time pauses; held things are parked in front
//                                             // of their rat; opts.danceDriver(id, clock) -> layers |
//                                             // {layers, root, look, face, feet} is crossfaded in (danceFade)
//   d.danceData()                 // {layout, surfaces, obstacles, rats, places} as plain data for createDance
//   opts.dance | cfg.dance = {start, end}       // a scripted break in master time (deterministic ?t= shots);
//                                             // opts.danceClockAt(songT) supplies the beat clock for it
//   d.duration, d.count, d.rats (ids), d.ratObjects, d.rigs, d.objects, d.schedule, d.ground, d.place
//
// How it works
//   content/scene/animation.json (+ fragments) declares places (resolved through sockets,
//   stands and named nodes; coordinates are only fallbacks), the roster, objects with states,
//   and tasks made of steps. compile turns that into, per rat, time segments (walk, act, hop,
//   idle) and, per object, intervals of where it is (placed, held, inside another object,
//   carried, moving) plus a state timeline. Everything is a pure function of the cycle time,
//   so ?t= shots are exact; only rig.js secondary motion is simulated (warm-up on setTime).
//
// Step vocabulary (positions are place names):
//   {rat, walk: place, via?: [place...]}        walk (carry_front if holding; hops between surfaces)
//   {rat, do: clip, for?: s, loops?: n, at?: place, face?: place|yawDeg, look?: rat|place|obj}
//   {rat, pick: obj, hand?: 'both'|'R'|'L'}      walk to the object, pick it up, attach at 'grab'
//   {rat, put: obj, at: place | {in: obj, slot}} walk there, put_down, detach at 'release'
//   {give: obj, from: rat, to: rat, at?: place}  meet, give/take, transfer at 'release'
//   {carry: obj, rats: [a, b], to: place}        two-rat carry (carry_walk), shared load
//   pick/put also take clip (its grab/release event), dist (standoff), walkClip; walk takes clip, speed
//   {crew: [lead, ...], do: {lead: clip, partner: clip} | {<rat>: clip}, tool: obj, grips: [g, g...],
//    for?|loops?, at?, to?}   cooperative job (§20b): the lead's clip drives the tool (its tool frame);
//                             partners line up along it and their paws are IK'd onto socket_grip_<g>
//                             (or 'brace_spine') of the moving tool
//   {fill: obj, rat?, from, to, on, until | dur}  animate a vessel's props 'level' (pour, drain)
//   put/move also take yaw (deg) and rot: [x, y, z] deg for the resting orientation (a jar on its side)
//   {rat, grab: obj, on: event, hand?, state?}  the object is in the rat's paws from that event of its last act
//   {rat, do: clip, wield: obj, to?: place}     the object follows the clip's tool frame for the act
//                                               (full rotation, adopted nodes too), then rests at `to`
//                                               or where it was. state/move anchor to the rat's last
//                                               act only if it is the latest segment, else to rs.t
//   {state: obj, to: state, rat?, on?: event}    state change at that rat's last action event
//   {move: obj, to: place|{in, slot}, rat?, dur?} object travels (pour, drop, slide) after an event
//   {rat, wait: s} | {sync: [rats]} | {rat, home: true}
//   Tasks: {id, after?: [taskIds], at?: s, steps: [...]}; a rat with no task idles at home.
import * as THREE from "three";
import { createRig, readAnimMeta, retargetClips, rng, propCorrection } from "./rig.js";

const V3 = (a) => new THREE.Vector3(a?.[0] ?? 0, a?.[1] ?? 0, a?.[2] ?? 0);
const smooth = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const warned = new Set();
const warn = (msg) => { if (!warned.has(msg)) { warned.add(msg); console.warn("[director]", msg); } };
// bounds of an object's solid geometry: engine FX (fx_*, steam, haze), col_* proxies, helpers and
// depth-less transparent sheets are skipped (an FX quad under the pot is 2 m wide)
const FX_RE = /^(fx_|col_)|steam|haze|helper|^GLASS/i;
const _bxTmp = new THREE.Box3();
export function solidBox(root, out = new THREE.Box3()) {
	out.makeEmpty();
	root.updateWorldMatrix(true, true);
	root.traverse((m) => {
		if (!m.isMesh || !m.visible) return;
		for (let n = m; n && n !== root.parent; n = n.parent) if (FX_RE.test(n.name) || n.visible === false) return;
		if (m.material?.transparent && m.material?.depthWrite === false) return;
		if (!m.geometry.boundingBox) m.geometry.computeBoundingBox();
		out.union(_bxTmp.copy(m.geometry.boundingBox).applyMatrix4(m.matrixWorld));
	});
	return out;
}
const CARRY_BEATS = /^(settle|rear_up|reared_idle|fours_idle|sniff|look_around|watch|idle|pick_up|put_down)/;
const lerpAngle = (a, b, u) => { let d = b - a; d = Math.atan2(Math.sin(d), Math.cos(d)); return a + d * u; };

// ---------------------------------------------------------------------------------
// Prop conventions (SPEC §16): dyn_* origin = primary grip, +Z toward the working end, +Y top.
// Clip tool frames use +Y toward the tip and +Z = spine; adoptProp wraps a node accordingly.
// ---------------------------------------------------------------------------------
const _basis = (x, y, z) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(new THREE.Vector3(...x), new THREE.Vector3(...y), new THREE.Vector3(...z)));
const TOOL_AXES = _basis([-1, 0, 0], [0, 0, 1], [0, 1, 0]);
// holder frame of a tool lying on the counter: tip (+Y) forward, spine (+Z) sideways, +X up
const LAY_FLAT = _basis([0, 1, 0], [0, 0, 1], [1, 0, 0]);
export const PROP_AXES = { knife: TOOL_AXES, paring_knife: TOOL_AXES, spoon: TOOL_AXES, chopsticks: TOOL_AXES, spider: TOOL_AXES, ladle: TOOL_AXES, tasting_spoon: TOOL_AXES, chopsticks_long: TOOL_AXES, scallion: TOOL_AXES, spatula: TOOL_AXES, egg: TOOL_AXES, egg_shell: TOOL_AXES, salt_cellar: TOOL_AXES, sponge: TOOL_AXES, towel: TOOL_AXES, brush: TOOL_AXES, pastry_brush: TOOL_AXES };
// Object3D.clone JSON-copies userData; engine batching leaves object references there (circular), which
// threw "Converting circular structure to JSON" when a template was cloned. Clone with userData set aside
// (object-valued entries dropped from the copy, primitives kept).
export function safeClone(node) {
	const saved = [];
	node.traverse((n) => { const u = n.userData; if (u && Object.values(u).some((v) => v && typeof v === "object")) { saved.push([n, u]); n.userData = Object.fromEntries(Object.entries(u).filter(([, v]) => !v || typeof v !== "object")); } });
	try { return node.clone(true); } finally { for (const [n, u] of saved) n.userData = u; }
}
export function adoptProp(name, node) {
	if (!node) return null;
	const h = new THREE.Group();
	h.name = "holder_" + name;
	node = node.clone ? safeClone(node) : node;
	node.position.set(0, 0, 0);
	node.quaternion.copy(PROP_AXES[name] || new THREE.Quaternion());
	node.scale.set(1, 1, 1);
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
// Stand-ins: every object type/state gets a readable primitive so the whole recipe runs before
// the props track's §18 meshes exist. Real meshes win: props.dyn[`${type}_${state}`], then
// props.dyn[type].
// ---------------------------------------------------------------------------------
const MAT = {};
const mat = (c, o = {}) => (MAT[c + JSON.stringify(o)] ||= new THREE.MeshStandardMaterial({ color: c, roughness: 0.5, ...o }));
// a type -> stand-in map for preview pages (anim_sheet.html)
export function makeStandIns(types = ["knife", "paring_knife", "spoon", "chopsticks", "spider", "ladle", "tasting_spoon", "egg", "egg_bowl", "dish", "tomato", "scrambled_egg"]) {
	// tool stand-ins are built in the props (dyn_*) convention, so they come back wrapped like adoptProp
	const mk = (t) => (PROP_AXES[t] ? adoptProp(t, standIn(t)) : standIn(t));
	return new Proxy(Object.fromEntries(types.map((t) => [t, mk(t)])), { get: (o, k) => (typeof k === "string" && !(k in o) ? (o[k] = mk(k)) : o[k]) });
}
export function standIn(type, state) {
	const g = new THREE.Group();
	const add = (geo, m, p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1]) => { const x = new THREE.Mesh(geo, m); x.position.set(...p); x.rotation.set(...r); x.scale.set(...s); g.add(x); return x; };
	switch (type) {
		case "egg":
			if (state === "shells") { add(new THREE.SphereGeometry(0.011, 12, 8, 0, 6.28, 0, 1.6), mat("#efe6d6", { side: 2 }), [0.006, 0.006, 0], [0.4, 0, 2.6]); add(new THREE.SphereGeometry(0.011, 12, 8, 0, 6.28, 0, 1.6), mat("#efe6d6", { side: 2 }), [-0.008, 0.005, 0.004], [-0.3, 0, 2.4]); }
			else add(new THREE.SphereGeometry(0.0115, 16, 12), mat("#f2e7d4"), [0, 0.0145, 0], [0, 0, 0], [1, 1.28, 1]);
			break;
		case "carton": add(new THREE.BoxGeometry(0.08, 0.035, 0.11), mat("#b9a98a"), [0, 0.0175, 0]); break;
		case "bowl": case "egg_bowl": case "serving_bowl": case "ice_bath": case "compost": case "dish": case "colander": {
			const r = { egg_bowl: 0.045, serving_bowl: 0.06, ice_bath: 0.06, compost: 0.05, dish: 0.03, colander: 0.07, bowl: 0.05 }[type];
			const col = { egg_bowl: "#e9e4da", serving_bowl: "#3d5f8f", ice_bath: "#cfdde6", compost: "#7a5c3c", dish: "#e8e0d0", colander: "#9aa0a6", bowl: "#d8d0c0" }[type];
			add(new THREE.SphereGeometry(r, 24, 10, 0, 6.28, 1.57, 1.57), mat(col, { side: 2, metalness: type === "colander" ? 0.8 : 0 }), [0, r * 0.95, 0], [0, 0, 0], [1, 0.95, 1]);
			const fill = { beaten: "#f2c64a", eggs: "#f4d27a", water: "#bfd6e6", ice: "#e8f2f8", noodles: "#e9d29a", served: "#c8462e", scraps: "#6b5a3a", full: "#6b5a3a", whites: "#e8efd8", greens: "#5c9a3c", oil: "#c8a02a" }[state];
			if (fill) { const f = add(new THREE.CircleGeometry(r * 0.85, 24), mat(fill), [0, r * 0.55, 0], [-1.57, 0, 0]); f.name = "fill"; f.userData.fullY = r * 0.55; } // setLevel lowers/shrinks it
			break;
		}
		case "tomato": {
			const col = { whole: "#d33b26", scored: "#d33b26", blanched: "#e0503a", peeling: "#e0603e", peeled: "#ee7a52", wedges: "#e4573a", cored: "#ee7a52" }[state] || "#d33b26";
			if (state === "wedges") for (let i = 0; i < 6; i++) add(new THREE.SphereGeometry(0.014, 8, 6, 0, 1.0), mat(col, { side: 2 }), [Math.cos(i) * 0.02, 0.008, Math.sin(i) * 0.02], [1.57, 0, i]);
			else add(new THREE.SphereGeometry(0.028, 20, 14), mat(col, { roughness: 0.25 }), [0, 0.026, 0], [0, 0, 0], [1, 0.9, 1]);
			if (state === "scored") add(new THREE.TorusGeometry(0.01, 0.0012, 4, 12), mat("#f6c3a0"), [0, 0.0015, 0], [1.57, 0, 0]);
			break;
		}
		case "skin": add(new THREE.SphereGeometry(0.02, 10, 6, 0, 2.2, 0, 1.4), mat("#c9301c", { side: 2 }), [0, 0.006, 0], [0, 0, 1.2], [1, 0.4, 1]); break;
		case "scallion": {
			if (!state || state === "bunch" || state === "rinsed") for (let i = 0; i < 5; i++) add(new THREE.CylinderGeometry(0.003, 0.003, 0.2, 6).rotateZ(1.57), mat(i % 2 ? "#6aa84f" : "#7fbf5a"), [0, 0.004, (i - 2) * 0.006]);
			if (state === "whites") for (let i = 0; i < 8; i++) add(new THREE.CylinderGeometry(0.003, 0.003, 0.002, 8), mat("#eef2dd"), [(i % 4) * 0.007 - 0.01, 0.002, Math.floor(i / 4) * 0.007]);
			if (state === "greens") for (let i = 0; i < 10; i++) add(new THREE.CylinderGeometry(0.003, 0.003, 0.002, 8), mat("#5c9a3c"), [(i % 5) * 0.006 - 0.012, 0.002, Math.floor(i / 5) * 0.007]);
			break;
		}
		case "noodles": add(new THREE.CylinderGeometry(0.012, 0.012, 0.11, 10).rotateZ(1.57), mat(state === "cooked" ? "#e8d39a" : "#e9d7a8"), [0, 0.012, 0]); break;
		case "pot": add(new THREE.CylinderGeometry(0.11, 0.105, 0.17, 32, 1, true), mat("#b8693d", { metalness: 1, roughness: 0.3, side: 2 }), [0, 0.085, 0]); if (state !== "empty") add(new THREE.CircleGeometry(0.104, 32), mat("#a9c4d4", { roughness: 0.05 }), [0, state === "low" ? 0.04 : 0.12, 0], [-1.57, 0, 0]); break;
		case "wok": add(new THREE.SphereGeometry(0.11, 28, 10, 0, 6.28, 1.9, 1.24), mat("#2b2b2d", { metalness: 0.7, roughness: 0.4, side: 2 }), [0, 0.11, 0]); if (state && state !== "empty") add(new THREE.CircleGeometry(0.06, 20), mat({ oil: "#b58a2a", egg: "#f2c64a", sauce: "#c8462e", done: "#d24f2e" }[state] || "#888"), [0, 0.012, 0], [-1.57, 0, 0]); break;
		case "plate": add(new THREE.CylinderGeometry(0.06, 0.05, 0.008, 28), mat("#f2efe8"), [0, 0.004, 0]); if (state === "egg") add(new THREE.SphereGeometry(0.03, 12, 6), mat("#f2c64a"), [0, 0.01, 0], [0, 0, 0], [1, 0.3, 1]); break;
		case "knife": case "paring_knife": add(new THREE.BoxGeometry(0.008, 0.012, type === "knife" ? 0.2 : 0.11), mat("#c9ccd1", { metalness: 1, roughness: 0.2 }), [0, 0, type === "knife" ? 0.06 : 0.03]); break;
		case "chopsticks_long": add(new THREE.CylinderGeometry(0.002, 0.003, 0.3, 6).rotateX(1.57), mat("#c49a6c"), [0.003, 0, 0.11]); add(new THREE.CylinderGeometry(0.002, 0.003, 0.3, 6).rotateX(1.57), mat("#c49a6c"), [-0.003, 0, 0.11]); break;
		case "scallion": for (let i = 0; i < 4; i++) add(new THREE.CylinderGeometry(0.003, 0.0035, 0.2, 6).rotateX(1.57), mat(i % 2 ? "#6aa84a" : "#7fbf5a"), [(i - 1.5) * 0.004, 0, 0.09]); add(new THREE.CylinderGeometry(0.009, 0.009, 0.03, 8).rotateX(1.57), mat("#eef2dd"), [0, 0, 0.0]); break;
		case "chopsticks": add(new THREE.CylinderGeometry(0.0018, 0.0025, 0.2, 6).rotateX(1.57), mat("#c49a6c"), [0.003, 0, 0.07]); add(new THREE.CylinderGeometry(0.0018, 0.0025, 0.2, 6).rotateX(1.57), mat("#c49a6c"), [-0.003, 0, 0.07]); break;
		case "spider": case "ladle": case "spoon": case "tasting_spoon": add(new THREE.CylinderGeometry(0.003, 0.003, 0.16, 6).rotateX(1.57), mat("#8a6a4a"), [0, 0, 0.05]); add(new THREE.SphereGeometry(type === "spider" ? 0.03 : 0.018, 12, 6, 0, 6.28, 1.57, 1.57), mat(type === "spider" ? "#c9a85c" : "#8a6a4a", { side: 2 }), [0, 0.005, 0.14]); break;
		case "sugar_jar": case "salt_cellar": add(new THREE.CylinderGeometry(0.025, 0.025, 0.06, 16), mat("#eef4f6", { transparent: true, opacity: 0.6 }), [0, 0.03, 0]); break;
		case "recipe_card": add(new THREE.PlaneGeometry(0.09, 0.056).translate(0, 0.028, 0), mat("#f4ecd8", { side: 2 })); break;
		// §16 frame: origin = grip, +Z toward the working end, +Y top
		case "towel": add(new THREE.SphereGeometry(0.022, 10, 8), mat("#c8d8e8"), [0, 0, 0.012], [0, 0, 0], [1, 0.7, 1.3]); add(new THREE.BoxGeometry(0.03, 0.003, 0.04), mat("#c8d8e8"), [0, -0.006, 0.04], [0.3, 0, 0]); break; // a bunched wad, corner trailing
		case "brush": case "pastry_brush": add(new THREE.CylinderGeometry(0.004, 0.005, 0.13, 8).rotateX(1.57), mat("#d9b27a"), [0, 0, 0.065]); add(new THREE.BoxGeometry(0.03, 0.008, 0.045), mat("#f0e2c0"), [0, 0, 0.152]); break; // handle end origin, bristle tip at 0.175
		case "sponge": add(new THREE.BoxGeometry(0.035, 0.02, 0.05), mat("#e8d24a"), [0, 0, 0.0]); add(new THREE.BoxGeometry(0.035, 0.005, 0.05), mat("#3c8a3c"), [0, 0.0125, 0]); break;
		case "scrambled_egg": for (let i = 0; i < 9; i++) add(new THREE.SphereGeometry(0.006 + (i % 3) * 0.002, 8, 6), mat(i % 4 ? "#f2c64a" : "#f7e7b0"), [Math.cos(i * 2.4) * 0.012 * Math.sqrt(i / 9), 0.004, Math.sin(i * 2.4) * 0.012 * Math.sqrt(i / 9)], [0, 0, 0], [1, 0.6, 1]); break;
		default: add(new THREE.BoxGeometry(0.03, 0.03, 0.03), mat("#ff00ff"), [0, 0.015, 0]);
	}
	g.traverse((m) => { if (m.isMesh) m.castShadow = m.receiveShadow = true; });
	return g;
}

// GLTFLoader de-duplicates repeated node names (socket_grip_0 -> socket_grip_0_2) and Blender
// exports .001 copies; find a socket by its base name under root.
export function findSocket(root, name) {
	if (!root) return null;
	let hit = root.getObjectByName?.(name) || null;
	if (hit) return hit;
	const re = new RegExp("^" + name.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "(_\\d+|\\.?\\d{3})?$");
	root.traverse((c) => { if (!hit && re.test(c.name)) hit = c; });
	return hit;
}

// ---------------------------------------------------------------------------------
// config loading (animation.json + fragments)
// ---------------------------------------------------------------------------------
async function loadConfig(opts) {
	let cfg = opts.config;
	const url = opts.configUrl || "/content/scene/animation.json";
	if (!cfg) {
		try { cfg = await (await fetch(url)).json(); } catch (e) { warn(`no ${url} (${e.message}); running with an empty recipe`); cfg = { roster: [], places: {}, objects: [], tasks: [] }; }
	}
	cfg = structuredClone(cfg);
	const base = url.replace(/[^/]*$/, "");
	for (const f of cfg.fragments || []) {
		try {
			const frag = await (await fetch(base + f)).json();
			Object.assign((cfg.places ||= {}), frag.places || {});
			if (frag.surfaces) (cfg.surfaces ||= []).push(...frag.surfaces); // appended (e.g. a crate top)
			for (const k of ["ropes", "obstacles"]) if (frag[k]) (cfg[k] ||= []).push(...frag[k]);
			(cfg.roster ||= []).push(...(frag.roster || []).filter((r) => !cfg.roster.some((q) => q.id === r.id)));
			for (const o of frag.objects || []) if (!(cfg.objects ||= []).some((x) => x.id === o.id)) cfg.objects.push(o);
			for (const t of frag.tasks || []) {
				const i = (cfg.tasks ||= []).findIndex((x) => x.id === t.id);
				if (i >= 0) cfg.tasks[i] = t; else cfg.tasks.push(t); // a unit may replace a task by id
			}
			for (const o of frag.objects || []) { const i = cfg.objects.findIndex((x) => x.id === o.id); if (i >= 0) cfg.objects[i] = o; }
		} catch (e) { warn(`fragment ${f} failed: ${e.message}`); }
	}
	return cfg;
}

// ---------------------------------------------------------------------------------
// content/scene/animation.collision.bin (tools/bake_cycle.mjs): "RCL1", u32 header length, JSON header
// {v, fp, hf:{x0,z0,cell,nx,nz,L,q}, surfaces, obstacles, places}, pad to 4, Uint8 level count per cell,
// pad to 2, Int16 levels (highest first per cell) * hf.q metres
export function parseCollision(buf) {
	const dv = new DataView(buf), n = dv.getUint32(4, true);
	const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, n)));
	let off = 8 + n; off += (4 - (off % 4)) % 4;
	const { x0, z0, cell, nx, nz, L, q } = head.hf;
	const counts = new Uint8Array(buf, off, nx * nz); off += nx * nz; off += off % 2;
	const vals = new Int16Array(buf, off, (buf.byteLength - off) >> 1);
	const levels = new Float32Array(nx * nz * L);
	for (let c = 0, k = 0; c < nx * nz; c++) for (let j = 0; j < counts[c]; j++) levels[c * L + j] = vals[k++] * q;
	const places = {};
	for (const [k, v] of Object.entries(head.places || {})) places[k] = v;
	return { head, hf: { x0, z0, cell, nx, nz, levels }, surfaces: head.surfaces || [], obstacles: head.obstacles || [], places };
}

export async function createDirector(opts) {
	const { scene, anims, props = {}, stands = {}, quality = "high", seed = 7 } = opts;
	const cfg = await loadConfig(opts);
	const meta = readAnimMeta(anims);
	const clipLen = (n) => meta[n]?.length || 1;
	const hasClip = (n) => !!meta[n];
	const CYCLE = cfg.cycle || 660;
	const FADE = cfg.fade ?? 0.3;
	const counter = cfg.counterY ?? 0.92;
	// §25d: the plan's collision data (height grid, surfaces, static obstacle boxes, resolved places) is baked
	// from the full-render scene by tools/bake_cycle.mjs, so the plan does not depend on which render
	// geometry is loaded (kitchen_lean/props_lean differ by millimetres and read differently in a raster).
	// ?collision=0 (or a missing file) scans the scene as before.
	let COLL = null;
	{
		const flag = typeof location !== "undefined" ? new URLSearchParams(location.search).get("collision") : null;
		const src = opts.collision ?? (flag === "0" ? null : cfg.collision);
		if (src) {
			try { COLL = parseCollision(src instanceof ArrayBuffer ? src : await (await fetch(src)).arrayBuffer()); }
			catch (e) { console.info("[director:collision] none, scanning the scene:", e.message); }
		}
	}

	// ---------- places ----------
	// environment sockets that ride a moving part are exported unparented with extras.rides_on
	// (GLTFLoader drops a mesh node's transform for child empties); attach them to it here
	{
		const riders = [];
		scene.traverse((n) => { if (n.userData?.rides_on) riders.push(n); });
		for (const n of riders) {
			const host = scene.getObjectByName(n.userData.rides_on);
			if (host && n.parent !== host) host.attach(n);
		}
	}
	const findNode = (name) => (name ? scene.getObjectByName(name) || props.object?.getObjectByName(name) || findSocket(scene, name) || findSocket(props.object, name) || null : null);
	const placeCache = {};
	function place(name) {
		if (placeCache[name]) return placeCache[name];
		const d = cfg.places?.[name];
		const cp = COLL?.places[name];
		if (cp) return (placeCache[name] = { p: V3(cp.p), yaw: cp.yaw, src: cp.src, inside: !!d?.inside });
		let p = null, yaw = 0, src = "fallback";
		if (!d) { warn(`unknown place '${name}'`); return (placeCache[name] = { p: new THREE.Vector3(0, counter, -0.3), yaw: 0 }); }
		if (d.stand) {
			const st = stands[d.stand] || stands["stand_" + d.stand] || findNode("stand_" + d.stand);
			let top = st?.userData?.top || st?.getObjectByName?.("socket_stand_top");
			if (!top && st) st.traverse((c) => { if (!top && /^socket_stand_top/.test(c.name)) top = c; }); // .001 duplicates
			if (top) {
				top.updateWorldMatrix(true, false); p = top.getWorldPosition(new THREE.Vector3()); yaw = new THREE.Euler().setFromQuaternion(top.getWorldQuaternion(new THREE.Quaternion()), "YXZ").y; src = "stand";
				// never below the stand's own top (a socket exported low would sink the rat into the crate)
				const bb = new THREE.Box3(); st.traverse((m) => { if (m.isMesh && !/^col_/.test(m.name)) bb.expandByObject(m); });
				if (!bb.isEmpty() && bb.max.y > p.y + 0.002 && bb.max.y - p.y < 0.05) { warn(`stand ${d.stand}: socket_stand_top is ${(bb.max.y - p.y).toFixed(3)} m below the stand top; using the top`); p.y = bb.max.y; }
			}
		}
		if (!p && (d.socket || d.node)) {
			const n = findNode(d.socket || d.node);
			if (n) { n.updateWorldMatrix(true, false); p = n.getWorldPosition(new THREE.Vector3()); yaw = new THREE.Euler().setFromQuaternion(n.getWorldQuaternion(new THREE.Quaternion()), "YXZ").y; src = "socket"; }
		}
		if (!p && d.ref) { const r = place(d.ref); p = r.p.clone(); yaw = r.yaw; src = "ref"; }
		if (!p) {
			const miss = d.socket || d.stand || d.node;
			// `pending: "<who ships it>"` marks a known gap (an info line, not a [director] warning)
			if (miss && d.pending) { if (!warned.has("p:" + name)) { warned.add("p:" + name); console.info(`[director:pending] place '${name}': ${miss} not shipped yet (${d.pending}); using its fallback`); } }
			else if (miss) warn(`place '${name}': ${miss} not found, using fallback`);
			p = V3(d.at);
			// a missing riser/stand: stand on whatever is really there, not in the air at the riser's height
			if (d.stand && !d.inside) { const g = ground(p.x, p.z, p.y + 0.01, 0.01); if (g > 0) p.y = g; }
		}
		if (d.offset) p.add(V3(d.offset).applyAxisAngle(new THREE.Vector3(0, 1, 0), d.offsetLocal ? yaw : 0));
		if (d.yaw != null) yaw = THREE.MathUtils.degToRad(d.yaw);
		if (d.y != null) p.y = d.y;
		// a hand-typed / offset height (fallback, ref) stands on the real surface under it: the range top
		// went flush with the counter, so the old 0.955 "deck" spots would float. Sockets and stands are exact.
		else if (HF && !d.inside && (src === "fallback" || src === "ref" || d.offset)) {
			const g = ground(p.x, p.z, p.y + 0.01, 0.01);
			if (g > 0 && Math.abs(g - p.y) < 0.06) p.y = g;
		}
		return (placeCache[name] = { p, yaw, src, inside: !!d.inside });
	}

	const surfaces = (cfg.surfaces || [{ x: [-2.0, 2.0], z: [-0.64, 0.0], top: counter }]).map((s) => ({ ...s }));
	// stand tops (stand_* with socket_stand_top) are surfaces too, from the stand's XZ bounds
	{
		const seenSt = new Set(), bbS = new THREE.Box3();
		const addStand = (key, st) => {
			if (!st || seenSt.has(st)) return;
			seenSt.add(st);
			let top = st.userData?.top || st.getObjectByName?.("socket_stand_top");
			if (!top) st.traverse((c) => { if (!top && /^socket_stand_top/.test(c.name)) top = c; });
			if (!top) return;
			st.updateWorldMatrix(true, true);
			bbS.setFromObject(st);
			if (bbS.isEmpty()) return;
			surfaces.push({ name: "stand_" + key, x: [bbS.min.x, bbS.max.x], z: [bbS.min.z, bbS.max.z], top: top.getWorldPosition(new THREE.Vector3()).y });
		};
		for (const [k, st] of Object.entries(stands)) addStand(k, st);
		props.object?.traverse((n) => { if (/^stand_/.test(n.name)) addStand(n.name.slice(6), n); });
	}
	// support height under (x, z). With y, only supports at most `reach` above y count (a rat on the
	// counter does not stand on the shelf 0.8 m overhead just because its toes are below it).
	// support height under (x, z). Primary source: a height grid raycast from the real static geometry
	// (kitchen + static props; built once below), so rats stand exactly on what the renderer shows
	// (range deck, crate, board edges, sink hole). Fallback: cfg.surfaces boxes.
	let HF = null; // {x0, z0, cell, nx, nz, levels: Float32Array(nx*nz*HF_L)}
	const HF_L = 16; // (oven racks below and wall-cabinet undersides above both fill cells; 8 dropped the range top) levels per cell: deck, hob, crate, shelves, hood ... (3 lost the range top under the hood)
	function ground(x, z, y = Infinity, reach = 0.05) {
		if (HF) {
			const i = Math.floor((x - HF.x0) / HF.cell), j = Math.floor((z - HF.z0) / HF.cell);
			if (i >= 0 && j >= 0 && i < HF.nx && j < HF.nz) {
				let best = 0;
				const o = (j * HF.nx + i) * HF_L;
				for (let k = 0; k < HF_L; k++) { const v = HF.levels[o + k]; if (v > 0 && v <= y + reach && v > best) best = v; }
				return best;
			}
		}
		let best = 0;
		for (const s of surfaces) if (x >= s.x[0] && x <= s.x[1] && z >= s.z[0] && z <= s.z[1] && s.top <= y + reach) best = Math.max(best, s.top);
		return best;
	}

	// is (x, z) and a ring of radius r around it on the support at height y (not over an edge/hole)?
	// something solid between y0 and y1 at (x, z)? (the hob top over the range deck)
	function solidAbove(x, z, y0, y1) {
		if (!HF) return false;
		const i = Math.floor((x - HF.x0) / HF.cell), j = Math.floor((z - HF.z0) / HF.cell);
		if (i < 0 || j < 0 || i >= HF.nx || j >= HF.nz) return false;
		const o = (j * HF.nx + i) * HF_L;
		for (let k = 0; k < HF_L; k++) { const v = HF.levels[o + k]; if (v > y0 && v <= y1) return true; }
		return false;
	}
	function onLevel(x, z, y, r = 0) {
		if (Math.abs(ground(x, z, y + 0.02, 0.03) - y) > 0.02) return false;
		if (solidAbove(x, z, y + 0.02, y + 0.09)) return false; // inside a raised block (hob, crate wall)
		if (r > 0) for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI * 2; if (Math.abs(ground(x + Math.cos(a) * r, z + Math.sin(a) * r, y + 0.02, 0.03) - y) > 0.02) return false; }
		return true;
	}

	// ---------- rats ----------
	const roster = cfg.roster || [];
	const R_ = Object.fromEntries(roster.map((r) => [r.id, r]));
	const ratObjects = { ...(opts.rats || {}) };
	for (const r of roster) {
		if (!ratObjects[r.id] && opts.ratFactory) {
			try { const o = await opts.ratFactory(r.id, r); if (o) { ratObjects[r.id] = o; if (!o.parent) scene.add(o); } } catch (e) { warn(`ratFactory(${r.id}) failed: ${e.message}`); }
		}
	}
	const ids = roster.map((r) => r.id).filter((id) => ratObjects[id]);
	for (const id of Object.keys(ratObjects)) if (!R_[id]) warn(`rat '${id}' is not in the roster; it is left alone`);
	const tierCount = { high: 26, medium: 16, low: 10 }[quality] ?? 26;
	const rigs = {}, propCorr = {};
	for (const id of ids) {
		const root = ratObjects[id];
		root.updateMatrixWorld(true);
		propCorr[id] = { L: propCorrection(anims.scene, root, "L"), R: propCorrection(anims.scene, root, "R") };
		const clips = retargetClips(anims.animations, anims.scene, root);
		const tierQ = ids.indexOf(id) < tierCount ? quality : "low";
		rigs[id] = createRig(root, { clips, meta, quality: tierQ, seed: ids.indexOf(id) + seed * 31, ground, disable: opts.disable });
	}

	// ---------- objects ----------
	const objects = {};
	for (const o of cfg.objects || []) {
		const holder = new THREE.Group();
		holder.name = "obj_" + o.id;
		objects[o.id] = { ...o, holder, states: {} };
		scene.add(holder);
	}
	// objects that already exist as static props (prop_<name> nodes in props.glb) are adopted:
	// the director moves the real node, toggles its state_<name> children and drives its 'level'
	for (const o of Object.values(objects)) {
		if (!o.node) continue;
		const n = findNode(o.node);
		if (!n) { warn(`object ${o.id}: node ${o.node} not found, using a stand-in`); continue; }
		n.updateWorldMatrix(true, false);
		const wp = n.getWorldPosition(new THREE.Vector3());
		o.adopted = n;
		o.anchor = wp; // its authored world position (used when the object has no 'at')
		o.holder.position.copy(wp);
		o.holder.updateMatrixWorld(true);
		o.holder.attach(n);
	}
	// ---------- obstacles ----------
	// every prop_* node with col_* proxies (props v2 contract) becomes an XZ box the walk planner
	// routes around. Boxes of adopted objects follow the object (sampled at walk-compile time).
	const RAT_R = cfg.ratRadius ?? 0.028;
	if (COLL) { surfaces.length = 0; surfaces.push(...COLL.surfaces.map((x) => ({ ...x }))); }
	const obstacles = COLL ? COLL.obstacles.map((o) => ({ name: o.name, obj: o.obj || undefined, anchor: V3(o.anchor), min: V3(o.min), max: V3(o.max) })) : [];
	if (!COLL) {
		const seen = new Set();
		const roots = [scene, props.object].filter(Boolean);
		const box = new THREE.Box3(), bb = new THREE.Box3();
		for (const r of roots) r.traverse((n) => {
			if (!/^prop_/.test(n.name) || seen.has(n.name) || (cfg.obstacleIgnore || []).includes(n.name)) return;
			seen.add(n.name);
			n.updateWorldMatrix(true, true);
			const anchor = n.getWorldPosition(new THREE.Vector3());
			const owner = Object.values(objects).find((o) => o.adopted === n);
			let hasCol = false;
			// one box per col_* proxy (a prop_bowls stack spread on the counter stays several boxes).
			// col_* are empties (props v2): box -> extras.dims centred on the node; hull/capsule without
			// dims -> the bounds of the meshes under the proxy's parent. Mesh proxies use their geometry.
			n.traverse((c) => {
				if (!/^col_/.test(c.name)) return;
				const dims = c.userData?.dims;
				bb.makeEmpty();
				if (c.geometry) { c.geometry.computeBoundingBox(); bb.copy(c.geometry.boundingBox).applyMatrix4(c.matrixWorld); }
				else if (Array.isArray(dims) && dims.length === 3) { const h = new THREE.Vector3(...dims).multiplyScalar(0.5); bb.set(h.clone().negate(), h).applyMatrix4(c.matrixWorld); }
				else bb.union(solidBox(c.parent, box)); // no dims: the host's solid geometry (not its 2 m FX quads)
				if (!bb.isEmpty()) obstacles.push({ name: n.name + "/" + c.name, obj: owner?.id, anchor, min: bb.min.clone().sub(anchor), max: bb.max.clone().sub(anchor) });
				hasCol = true;
			});
			// no col_* proxies yet (e.g. a freshly added prop): fall back to its visual bounds
			if (!hasCol) {
				solidBox(n, bb);
				if (!bb.isEmpty() && bb.max.x - bb.min.x < 0.6 && bb.max.z - bb.min.z < 0.6) obstacles.push({ name: n.name + "/bounds", obj: owner?.id, anchor, min: bb.min.clone().sub(anchor), max: bb.max.clone().sub(anchor) });
			}
		});
		for (const o of cfg.obstacles || []) { // extra hand-placed blockers: {at|place, size:[w,h,d]}
			const c = o.place ? place(o.place).p : V3(o.at), h = V3(o.size).multiplyScalar(0.5);
			obstacles.push({ name: o.name || "obstacle", anchor: c, min: h.clone().negate(), max: h });
		}
	}
	// ---------- height grid from the static scene ----------
	if (COLL) HF = COLL.hf;
	else if (cfg.heightGrid !== false) {
		const t0 = performance.now();
		const hg = cfg.heightGrid || {};
		const [x0, x1] = hg.x || [-2.05, 3.05], [z0, z1] = hg.z || [-0.82, 0.12], cell = hg.cell || 0.02;
		const ratSet = new Set(Object.values(ratObjects));
		const skip = new Set(Object.values(objects).map((o) => o.holder));
		const isSkipped = (m) => { for (let n = m; n; n = n.parent) if (ratSet.has(n) || skip.has(n)) return true; return false; };
		const targets = [];
		scene.updateMatrixWorld(true);
		scene.traverse((m) => {
			if (!m.isMesh || m.isSkinnedMesh || !m.visible || /^col_/.test(m.name) || isSkipped(m)) return;
			if (/^GLASS|haze|steam|fx|helper|rain|sky/i.test(m.name + (m.material?.name || ""))) return;
			if (m.material?.transparent && m.material?.depthWrite === false) return;
			m.geometry?.boundingBox || m.geometry?.computeBoundingBox();
			const bb = new THREE.Box3().copy(m.geometry.boundingBox).applyMatrix4(m.matrixWorld);
			if (bb.max.y < 0.5 || bb.min.y > 1.95 || bb.max.x < x0 || bb.min.x > x1 || bb.max.z < z0 || bb.min.z > z1) return;
			targets.push(m);
		});
		const nx = Math.ceil((x1 - x0) / cell), nz = Math.ceil((z1 - z0) / cell);
		const levels = new Float32Array(nx * nz * HF_L);
		// rasterize every upward-facing triangle into the grid (O(triangles + covered cells); a raycast
		// per cell without a BVH took ~30 s). Each cell keeps up to HF_L distinct levels, highest first.
		const insert = (o, yv) => {
			for (let k = 0; k < HF_L; k++) {
				const v = levels[o + k];
				if (v > 0 && Math.abs(v - yv) < 0.012) { if (yv > v) levels[o + k] = yv; return; }
			}
			// keep the LOWEST HF_L levels (rats live on the counter and shelves; undersides of the hood and
			// wall cabinets pile up overhead): sorted descending, a full cell drops its highest
			let n = 0;
			while (n < HF_L && levels[o + n] > 0) n++;
			if (n === HF_L) {
				if (yv >= levels[o]) return; // higher than everything kept
				for (let q = 0; q < HF_L - 1; q++) levels[o + q] = levels[o + q + 1];
				levels[o + HF_L - 1] = 0; n--;
			}
			let k = 0;
			while (k < n && levels[o + k] > yv) k++;
			for (let q = n; q > k; q--) levels[o + q] = levels[o + q - 1];
			levels[o + k] = yv;
		};
		const A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3();
		for (const m of targets) {
			const g = m.geometry, pos = g.attributes.position, idx = g.index;
			if (!pos) continue;
			const n = idx ? idx.count : pos.count;
			for (let f = 0; f + 2 < n; f += 3) {
				const ia = idx ? idx.getX(f) : f, ib = idx ? idx.getX(f + 1) : f + 1, ic = idx ? idx.getX(f + 2) : f + 2;
				A.fromBufferAttribute(pos, ia).applyMatrix4(m.matrixWorld);
				B.fromBufferAttribute(pos, ib).applyMatrix4(m.matrixWorld);
				C.fromBufferAttribute(pos, ic).applyMatrix4(m.matrixWorld);
				e1.subVectors(B, A); e2.subVectors(C, A);
				const ny = e1.z * e2.x - e1.x * e2.z; // y of (e1 x e2)... sign checked against the area below
				const area = (B.x - A.x) * (C.z - A.z) - (C.x - A.x) * (B.z - A.z);
				if (Math.abs(area) < 1e-12) continue;
				const len = e1.clone().cross(e2).length();
				if (Math.abs(ny) / len < 0.5) continue; // walls and steep faces are not floors (either winding: kitchen_cabinets_12's top is wound downward)
				// only faces pointing up (either winding): skip undersides by comparing with neighbours is
				// overkill here; a downward face would sit under an upward one and is merged/out-ranked
				const i0 = Math.max(0, Math.floor((Math.min(A.x, B.x, C.x) - x0) / cell)), i1 = Math.min(nx - 1, Math.floor((Math.max(A.x, B.x, C.x) - x0) / cell));
				const j0 = Math.max(0, Math.floor((Math.min(A.z, B.z, C.z) - z0) / cell)), j1 = Math.min(nz - 1, Math.floor((Math.max(A.z, B.z, C.z) - z0) / cell));
				let hits = 0;
				for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
					const px = x0 + (i + 0.5) * cell, pz = z0 + (j + 0.5) * cell;
					const w1 = ((B.x - px) * (C.z - pz) - (C.x - px) * (B.z - pz)) / area;
					const w2 = ((C.x - px) * (A.z - pz) - (A.x - px) * (C.z - pz)) / area;
					const w3 = 1 - w1 - w2;
					if (w1 < -1e-6 || w2 < -1e-6 || w3 < -1e-6) continue;
					insert((j * nx + i) * HF_L, w1 * A.y + w2 * B.y + w3 * C.y); hits++;
				}
				// thin tops (a 1.5 cm lip of the range body) can fall between cell centres: walk their edges
				// (only triangles that hit no centre, so ordinary objects are not inflated by a cell)
				if (!hits) for (const [P0, P1] of [[A, B], [B, C], [C, A]]) {
					const L2 = Math.hypot(P1.x - P0.x, P1.z - P0.z), st = Math.max(1, Math.ceil(L2 / (cell * 0.5)));
					for (let q = 0; q <= st; q++) {
						const u = q / st, x = P0.x + (P1.x - P0.x) * u, z = P0.z + (P1.z - P0.z) * u;
						const i = Math.floor((x - x0) / cell), j = Math.floor((z - z0) / cell);
						if (i >= 0 && j >= 0 && i < nx && j < nz) insert((j * nx + i) * HF_L, P0.y + (P1.y - P0.y) * u);
					}
				}
			}
		}
		if (targets.length) { HF = { x0, z0, cell, nx, nz, levels }; for (const k in placeCache) delete placeCache[k]; } // re-resolve places on the real surfaces
		console.info(`[director:info] height grid ${nx}x${nz} from ${targets.length} meshes in ${(performance.now() - t0).toFixed(0)} ms`);
	}
	const setLevel = (node, v) => {
		if (opts.propsApi?.setLevel && node.name?.startsWith?.("prop_")) return opts.propsApi.setLevel(node, v);
		node.traverse((m) => {
			const i = m.morphTargetDictionary?.level;
			if (i !== undefined) m.morphTargetInfluences[i] = v;
			else if (m.name === "fill" && m.userData.fullY !== undefined) { // stand-in vessels: the contents disc sinks and narrows
				m.visible = v > 0.03;
				m.position.y = m.userData.fullY * (0.15 + 0.85 * v);
				const k = 0.55 + 0.45 * v; m.scale.set(k, k, 1);
			}
		});
	};
	function visualFor(obj, state) {
		const key = state || "_";
		if (obj.adopted) {
			const n = obj.adopted;
			// state_<name> nodes may sit at any depth (prop_wok/wok_contents/state_scramble); state_x_2 = variant
			if (!obj.stateNodes) { obj.stateNodes = []; n.traverse((c) => { const m = /^state_(.+?)(_\d+)?$/.exec(c.name); if (m) obj.stateNodes.push([c, m[1]]); }); }
			const want = obj.show?.[state] || state; // alias: e.g. raw1..raw4 -> state_raw (+ levels)
			if (obj.stateNodes.length) for (const [c, nm] of obj.stateNodes) c.visible = nm === want;
			if (obj.levels && obj.levels[state] != null) setLevel(n, obj.levels[state]);
			n.visible = state !== "gone";
			return { set visible(v) {}, get visible() { return true; } };
		}
		const dyn = props.dyn || props;
		const node = (dyn && (dyn[`${obj.type}_${state}`] || dyn[obj.type])) || null;
		// one dyn node serving several states (state_* children inside): ONE clone, its children toggled
		// per state -- not a full copy per state (the ice bath was cloned once for each of its states)
		if (node?.isObject3D && !dyn[`${obj.type}_${state}`] && obj.sharedVis) {
			const want = obj.show?.[state] || state;
			if (obj.sharedKids.some(([, nm]) => nm === want)) for (const [c, nm] of obj.sharedKids) c.visible = nm === want;
			return (obj.states[key] = obj.sharedVis);
		}
		if (obj.states[key]) return obj.states[key];
		const v = node?.isObject3D ? (PROP_AXES[obj.type] ? adoptProp(obj.type, node) : safeClone(node)) : PROP_AXES[obj.type] ? adoptProp(obj.type, standIn(obj.type, state)) : standIn(obj.type, state);
		if (node?.isObject3D) { // a dyn node with state_* children shows only the one for this state
			const want = obj.show?.[state] || state;
			const kids = [];
			v.traverse((c) => { const m = /^state_(.+?)(_\d+)?$/.exec(c.name); if (m) kids.push([c, m[1]]); });
			if (kids.some(([, nm]) => nm === want)) for (const [c, nm] of kids) c.visible = nm === want;
			if (!dyn[`${obj.type}_${state}`]) { obj.sharedVis = v; obj.sharedKids = kids; }
		}
		v.visible = false;
		obj.holder.add(v);
		return (obj.states[key] = v);
	}

	// multi-rat grips (§20b): socket_grip_<i> / socket_brace_spine on dyn_<type>, in holder frame
	const gripCache = {};
	function gripLocal(type, g, obj = null) {
		// sockets on the object itself first (adopted prop_* nodes such as prop_egg_bowl), then dyn_<type>
		const okey = obj ? obj.id + ":" + g : null;
		if (okey && gripCache[okey]) return gripCache[okey];
		if (obj) {
			const sk = findSocket(obj.holder, typeof g === "number" ? `socket_grip_${g}` : `socket_${g}`);
			if (sk) { obj.holder.updateWorldMatrix(true, true); return (gripCache[okey] = obj.holder.worldToLocal(sk.getWorldPosition(new THREE.Vector3()))); }
		}
		const key = type + ":" + g;
		if (gripCache[key]) return gripCache[key];
		const name = typeof g === "number" ? `socket_grip_${g}` : `socket_${g}`;
		const dyn = (props.dyn || props)[type];
		let v = null;
		const sock = findSocket(dyn, name);
		if (sock) {
			dyn.updateWorldMatrix(true, true);
			v = dyn.worldToLocal(sock.getWorldPosition(new THREE.Vector3()));
			if (PROP_AXES[type]) v.applyQuaternion(PROP_AXES[type]);
		} else {
			if (dyn) warn(`${type}: ${name} missing, spacing grips along the tool`);
			v = new THREE.Vector3(0, typeof g === "number" ? -0.01 + g * 0.035 : 0.05, 0); // holder +Y = toward the tip
		}
		return (gripCache[key] = v);
	}
	const CREW = []; // {rat, t0, t1, tool, grip}: paws IK'd onto the moving tool
	const DRIVES = []; // {node, axis, key, scale, t0, clip}: env nodes rotated by a clip curve
	const FILLS = {}; // obj -> [{t0, t1, from, to}]: 'level' animations (pouring, draining)

	// =================================================================================
	// compile: tasks -> rat segments + object intervals (+ state timelines, look-ats)
	// =================================================================================
	const SEG = {}, OBJ = {}, OST = {}, LOOK = [], rs = {};
	const speedOf = (clip) => meta[clip]?.rootSpeed || 0.1;
	const yawTo = (a, b) => Math.atan2(b.x - a.x, b.z - a.z);
	// §20b quadruped mode (when the clip library has quad gaits): rats walk on all fours and rear
	// up for work. Every clip has a posture (meta.posture; acts default to 'reared'); the director
	// inserts rear_up / settle between postures and picks a gait from the distance.
	const QUAD = hasClip("quad_walk");
	const GAITS = cfg.gaits || [{ upTo: 0.25, clip: "quad_walk" }, { upTo: 0.7, clip: "quad_trot" }, { upTo: Infinity, clip: "scurry" }];
	const gaitFor = (d) => { for (const g of GAITS) if (d <= g.upTo && hasClip(g.clip)) return g.clip; return "quad_walk"; };
	const postureOf = (clip) => meta[clip]?.posture || (QUAD ? "reared" : null);
	const idleClip = (id) => {
		const S = rs[id], own = R_[id].idle;
		if (S.holdClip && hasClip(S.holdClip)) return S.holdClip; // {do, hold:true}: keep looping it
		if (!QUAD) return S.holding ? "hold" : own || "idle";
		if (S.holdClip && hasClip(S.holdClip)) return S.holdClip;
		if (own && hasClip(own) && postureOf(own) === S.posture) return own;
		return S.posture === "reared" ? (hasClip("reared_idle") ? "reared_idle" : "idle") : hasClip("fours_idle") ? "fours_idle" : "idle";
	};
	for (const id of ids) {
		const home = place(R_[id].home || id);
		rs[id] = { t: 0, p: home.p.clone(), yaw: home.yaw + THREE.MathUtils.degToRad(R_[id].faceYaw || 0), holding: null, lastAct: null, posture: R_[id].posture || (R_[id].idle && meta[R_[id].idle]?.posture) || "fours" };
		SEG[id] = [];
	}
	for (const o of Object.values(objects)) {
		const at = o.in ? null : o.at ? place(o.at) : o.anchor ? { p: o.anchor, yaw: 0 } : place("nowhere");
		OBJ[o.id] = [{ t0: 0, mode: o.in ? "in" : "at", in: o.in, slot: o.slot, p: at ? at.p.clone().add(V3(o.slot)) : null, yaw: at?.yaw || 0 }];
		OST[o.id] = [{ t: 0, state: o.state }];
	}
	// homes inside a prop's box start at its edge instead (unless the place says inside: true)
	for (const id of ids) if (!R_[id].pinned && !place(R_[id].home || id).inside) rs[id].p.copy(footing(clearSpot(rs[id].p, 0), 0));
	// §23a: waiting rats spread out (no herds): relax homes to >= HOME_GAP apart on their support,
	// out of props; then a little seeded variety in facing so they do not all stare the same way
	{
		const HOME_GAP = cfg.homeGap ?? 0.1;
		const free = ids.filter((id) => !R_[id].pinned && !place(R_[id].home || id).inside);
		const prevHome = Object.fromEntries(free.map((id) => [id, rs[id].p.clone()]));
		for (let it = 0; it < 40; it++) {
			let moved = false;
			for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
				const a = rs[ids[i]].p, b = rs[ids[j]].p;
				if (Math.abs(a.y - b.y) > 0.03) continue;
				const dx = a.x - b.x, dz = a.z - b.z, d = Math.hypot(dx, dz);
				if (d >= HOME_GAP) continue;
				const fi = free.includes(ids[i]), fj = free.includes(ids[j]);
				if (!fi && !fj) continue;
				const k = (HOME_GAP - d) / (fi && fj ? 2 : 1) + 0.001, nx = d > 1e-5 ? dx / d : 1, nz = d > 1e-5 ? dz / d : 0;
				if (fi) { a.x += nx * k; a.z += nz * k; }
				if (fj) { b.x -= nx * k; b.z -= nz * k; }
				moved = true;
			}
			for (const id of free) {
				const q = clearSpot(rs[id].p, 0); const g = ground(q.x, q.z, q.y + 0.04); if (g > 0) q.y = g;
				if (!onLevel(q.x, q.z, q.y, RAT_R * 0.8)) { q.copy(prevHome[id]); } // never pushed off an edge
				rs[id].p.copy(q); prevHome[id].copy(q);
			}
			if (!moved) break;
		}
		const jit = rng(seed * 7 + 3);
		for (const id of free) if (R_[id].faceYaw == null) rs[id].yaw += (jit() - 0.5) * 0.9;
	}
	const objStateAt = (id, t) => { let s = OST[id][0].state; for (const e of OST[id]) if (e.t <= t) s = e.state; return s; };
	function objPush(id, iv) {
		const L = OBJ[id];
		if (!L) { warn(`unknown object '${id}'`); return; }
		L[L.length - 1].t1 = iv.t0;
		L.push(iv);
	}
	function ivAt(id, t) {
		const L = OBJ[id];
		let iv = L[0];
		for (const x of L) if (x.t0 <= t) iv = x;
		return iv;
	}
	function objPosAt(id, t) {
		if (!OBJ[id]) return new THREE.Vector3();
		const iv = ivAt(id, t);
		if (iv.mode === "at") return iv.p.clone();
		if (iv.mode === "in") return objPosAt(iv.in, t).add(V3(iv.slot));
		if (iv.mode === "held") return rs[iv.rat].p.clone();
		if (iv.mode === "carried") return rs[iv.rats[0]].p.clone();
		if (iv.mode === "carried2") return rs[iv.rats[0]].p.clone().add(rs[iv.rats[1]].p).multiplyScalar(0.5);
		if (iv.mode === "front") return rs[iv.rats[0]].p.clone().addScaledVector(iv.dir, iv.dist);
		if (iv.mode === "frames") return rs[iv.rat].p.clone();
		return iv.p1 ? iv.p1.clone() : objPosAt(iv.inTo, t);
	}
	function addSeg(id, seg) {
		const S = rs[id];
		// fill any gap since the last segment (S.t can be bumped to a step's start with no segment)
		const L = SEG[id], tEnd = L.length ? L[L.length - 1].t1 : 0;
		if (seg.t0 > tEnd + 1e-6) L.push({ t0: tEnd, t1: seg.t0, kind: "idle", clip: idleClip(id), p: S.p.clone(), yaw: S.yaw });
		if (RES.team) seg.team = RES.team;
		SEG[id].push(seg);
		S.t = seg.t1;
	}
	// ---------- §25 space-time reservations ----------
	// Every compiled segment IS a reservation: the rat's body (a capsule along its heading) over the segment's
	// time window. Past its last segment a rat's spot is only provisional (its open tail: what it does next is
	// not compiled yet -- compile goes task by task, not in time order). So:
	//  - a new walk is checked against every other rat's compiled segments: its destination over
	//    [arrival, arrival + horizon] and its swept path over the walk. A clash is resolved by (1) a nearby
	//    free spot for the destination, (2) a detour round the rats holding still, (3) a later start (waiting
	//    where it stands), else (4) the walk as planned (counted in RES.stats/RES.log, never silent);
	//  - when a rat's open tail closes (its next walk or act is compiled) the idle gap it stood through is
	//    known: if anybody's compiled walk or station came through its spot in that gap, it steps aside in
	//    the gap (and back, if its next act is done on the spot) -- never delaying its own task.
	// Rats acting together in one step (crew, give, carry, push) form a team, exempt from each other.
	const RES = { trace: typeof location !== "undefined" ? (location.search.match(/[?&]rtrace=([a-z_0-9]+)/) || [])[1] : null, on: cfg.reserve !== false && !(typeof location !== "undefined" && /[?&]reserve=0(&|$)/.test(location.search)), dt: cfg.reserveDt ?? 0.2, horizon: cfg.reserveHorizon ?? 30, maxDelay: cfg.reserveMaxDelay ?? 2.2, solid: cfg.reserveSolid ?? 2.5, team: null, inGap: false, stats: { spot: 0, delay: 0, delayS: 0, reroute: 0, aside: 0, asideBack: 0, unresolved: 0, unresolvedSpot: 0, unresolvedGap: 0 }, log: [] };
	const R_HALF = cfg.capHalf ?? 0.05, R_FWD = cfg.capFwd ?? 0.008, R_SEP = (cfg.capSep ?? 0.058) + (cfg.reserveMargin ?? 0.01);
	const _rcs = [0, 0, 0, 0];
	const segIdx = (L, t) => { let lo = 0, hi = L.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (L[m].t0 <= t) lo = m; else hi = m - 1; } return lo; };
	const tailOf = (id) => (SEG[id].length ? SEG[id][SEG[id].length - 1].t1 : 0);
	// the first RES.solid s of a tail are firm: a rat that has just arrived cannot step aside in time
	const planPose = (id, t) => { // the compiled pose of a rat at t; null in its (provisional) open tail
		const L = SEG[id], te = L.length ? L[L.length - 1].t1 : 0;
		if (t >= te) return t < te + RES.solid ? { p: rs[id].p, yaw: rs[id].yaw } : null;
		const s = L[segIdx(L, t)];
		if (t < s.t0) return null;
		return ratPose(s, t);
	};
	const capGap = (pa, ya, pb, yb) => {
		const fa0 = Math.sin(ya), fa1 = Math.cos(ya), fb0 = Math.sin(yb), fb1 = Math.cos(yb);
		const ca = pa.x + fa0 * R_FWD, za = pa.z + fa1 * R_FWD, cb = pb.x + fb0 * R_FWD, zb = pb.z + fb1 * R_FWD;
		closestSeg(ca - fa0 * R_HALF, za - fa1 * R_HALF, ca + fa0 * R_HALF, za + fa1 * R_HALF, cb - fb0 * R_HALF, zb - fb1 * R_HALF, cb + fb0 * R_HALF, zb + fb1 * R_HALF, _rcs);
		return Math.hypot(_rcs[0] - _rcs[2], _rcs[1] - _rcs[3]);
	};
	const near2 = (p, q) => Math.abs(p.y - q.y) <= 0.05 && Math.abs(p.x - q.x) <= 0.2 && Math.abs(p.z - q.z) <= 0.2;
	const exemptOf = (id) => { const s = new Set([id]); if (RES.team) for (const r of RES.team) s.add(r); return s; };
	// first clash of a moving body pose(t) over [t0, t1] with the other rats' compiled segments, or null.
	// A rat already touching the walker at t0 (the partner of the step just done, side by side) is left
	// alone until they have come apart: the walk is leaving it, and no wait or detour can change the start
	function clashMove(id, pose, t0, t1, ex = exemptOf(id)) {
		const leaving = new Set();
		for (let t = t0; t <= t1 + 1e-6; t += RES.dt) {
			const a = pose(Math.min(t, t1));
			for (const o of ids) {
				if (ex.has(o)) continue;
				const b = planPose(o, t);
				if (!b || !near2(a.p, b.p)) { leaving.delete(o); continue; }
				const hit = capGap(a.p, a.yaw, b.p, b.yaw) < R_SEP;
				if (t === t0 && hit) { leaving.add(o); continue; }
				if (leaving.has(o) && t - t0 < 1.0) { if (!hit) leaving.delete(o); continue; } // at most 1 s (two leaving side by side are a clash)
				if (hit) return { t, o };
			}
		}
		return null;
	}
	// first clash of a body standing at p (heading yaw, or several) over [t0, tEnd] with the other rats'
	// compiled segments
	// (the earliest clash over all rats; `last`: the latest instead)
	function clashStand(id, p, yaw, t0, ex = exemptOf(id), tEnd = t0 + RES.horizon, last = false) {
		const yaws = Array.isArray(yaw) ? yaw : [yaw]; // the arrival heading and the facing it turns to
		let best = null;
		const hit = (t, o) => { if (!best || (last ? t > best.t : t < best.t)) best = { t, o }; };
		for (const o of ids) {
			if (ex.has(o)) continue;
			const L = SEG[o];
			let found = false;
			for (let i = L.length ? segIdx(L, t0) : 0; i < L.length && L[i].t0 < tEnd && (last || !found); i++) {
				const s = L[i];
				if (s.t1 < t0) continue;
				if (!s.pos && s.kind !== "hop") { const q = s.p; if (q && near2(p, q)) { let h = false; for (const ys of typeof s.yaw === "function" ? [s.yaw(Math.max(t0, s.t0)), s.yaw(s.t1)] : [s.yaw]) for (const y of yaws) if (capGap(p, y, q, ys) < R_SEP) h = true; if (h) { hit(last ? Math.min(s.t1, tEnd) : Math.max(t0, s.t0), o); found = true; } } continue; }
				for (let t = Math.max(t0, s.t0); t <= Math.min(s.t1, tEnd); t += RES.dt) { const b = ratPose(s, t); if (!near2(p, b.p)) continue; let h = false; for (const y of yaws) if (capGap(p, y, b.p, b.yaw) < R_SEP) h = true; if (h) { hit(t, o); found = true; if (!last) break; } }
			}
			const te = tailOf(o); // its firm tail
			if (te + RES.solid > t0 && te < tEnd && near2(p, rs[o].p)) for (const y of yaws) if (capGap(p, y, rs[o].p, rs[o].yaw) < R_SEP) { hit(last ? Math.min(tEnd, te + RES.solid) : Math.max(t0, te), o); break; }
		}
		return best;
	}
	// spots around p, nearest first (rings out to R, same support, out of prop boxes at t)
	function* spotsAround(p, t, R, step = 0.015) {
		const boxes = blockersAt(t, p.y);
		for (let r = step; r <= R + 1e-6; r += step) {
			const n = Math.max(8, Math.round((2 * Math.PI * r) / step));
			for (let k = 0; k < n; k++) {
				const a = (k / n) * Math.PI * 2, x = p.x + Math.cos(a) * r, z = p.z + Math.sin(a) * r;
				if (boxes.some((b) => x > b[0] && x < b[2] && z > b[1] && z < b[3])) continue;
				if (HF && !onLevel(x, z, p.y, RAT_R * 0.8)) continue;
				yield new THREE.Vector3(x, p.y, z);
			}
		}
	}
	// every object's own box (local, unrotated: half x/z, y0/y1 off its origin), cached
	const OBOX = {};
	const oboxOf = (k) => {
		if (OBOX[k] !== undefined) return OBOX[k];
		const o = objects[k];
		if (!o?.holder) return (OBOX[k] = null);
		const q = o.holder.quaternion.clone(), pp = o.holder.position.clone();
		o.holder.quaternion.identity(); o.holder.position.set(0, 0, 0);
		const bx = solidBox(o.holder);
		o.holder.quaternion.copy(q); o.holder.position.copy(pp); o.holder.updateWorldMatrix(true, true);
		return (OBOX[k] = bx.isEmpty() ? null : { cx: (bx.min.x + bx.max.x) / 2, cz: (bx.min.z + bx.max.z) / 2, hx: (bx.max.x - bx.min.x) / 2, hz: (bx.max.z - bx.min.z) / 2, y0: bx.min.y, y1: bx.max.y });
	};
	// does a rat body (capsule along each heading in yaws) standing at p keep `m` off every static obstacle and
	// every object resting anywhere near over [t0, t1]? (the objects the rat itself works with: `skip`)
	function bodyClear(p, yaws, t0, t1, m = cfg.reserveBodyGap ?? 0.012, skip = null) {
		const R = (cfg.capSep ?? 0.058) / 2 + m;
		const pts = [];
		for (const y of Array.isArray(yaws) ? yaws : [yaws]) for (const u of [-R_HALF, 0, R_HALF]) pts.push([p.x + Math.sin(y) * (R_FWD + u), p.z + Math.cos(y) * (R_FWD + u)]);
		const hitBox = (x0, z0, x1, z1) => pts.some(([x, z]) => { const dx = Math.max(x0 - x, 0, x - x1), dz = Math.max(z0 - z, 0, z - z1); return dx * dx + dz * dz < R * R; });
		for (const b of blockersAt(t0, p.y, 0)) if (hitBox(b[0], b[1], b[2], b[3])) return false;
		for (const k in OBJ) {
			if (skip && skip.has(k)) continue;
			const ob = oboxOf(k);
			if (!ob) continue;
			for (const iv of OBJ[k]) {
				if (iv.t0 > t1 || (iv.t1 ?? Infinity) < t0 || (iv.mode !== "at" && iv.mode !== "in")) continue;
				const c = objPosAt(k, Math.max(t0, iv.t0) + 1e-3);
				if (Math.abs(c.x - p.x) > 0.35 || Math.abs(c.z - p.z) > 0.35) continue;
				if (c.y + ob.y1 < p.y + 0.012 || c.y + ob.y0 > p.y + 0.13) continue; // flat on the surface, or overhead
				// the box in the object's yaw: test in its frame
				const yw = iv.yaw || 0, cs = Math.cos(yw), sn = Math.sin(yw);
				const loc = pts.map(([x, z]) => { const dx = x - c.x, dz = z - c.z; return [dx * cs - dz * sn - ob.cx, dx * sn + dz * cs - ob.cz]; });
				if (loc.some(([x, z]) => { const ex = Math.max(Math.abs(x) - ob.hx, 0), ez = Math.max(Math.abs(z) - ob.hz, 0); return ex * ex + ez * ez < R * R; })) return false;
			}
		}
		return true;
	}
	// the earliest time in [t0, t1] an object rests where a body standing at p would touch it
	function objClash(p, yaws, t0, t1, m = cfg.reserveBodyGap ?? 0.012) {
		const R = (cfg.capSep ?? 0.058) / 2 + m;
		const pts = [];
		for (const y of Array.isArray(yaws) ? yaws : [yaws]) for (const u of [-R_HALF, 0, R_HALF]) pts.push([p.x + Math.sin(y) * (R_FWD + u), p.z + Math.cos(y) * (R_FWD + u)]);
		let best = null;
		for (const k in OBJ) {
			const ob = oboxOf(k);
			if (!ob) continue;
			for (const iv of OBJ[k]) {
				if (iv.t0 > t1 || (iv.t1 ?? Infinity) < t0 || (iv.mode !== "at" && iv.mode !== "in")) continue;
				const ta = Math.max(t0, iv.t0);
				if (best && ta >= best.t) continue;
				const c = objPosAt(k, ta + 1e-3);
				if (Math.abs(c.x - p.x) > 0.35 || Math.abs(c.z - p.z) > 0.35) continue;
				if (c.y + ob.y1 < p.y + 0.012 || c.y + ob.y0 > p.y + 0.13) continue;
				const yw = iv.yaw || 0, cs = Math.cos(yw), sn = Math.sin(yw);
				if (pts.some(([x, z]) => { const dx = x - c.x, dz = z - c.z, lx = dx * cs - dz * sn - ob.cx, lz = dx * sn + dz * cs - ob.cz, ex = Math.max(Math.abs(lx) - ob.hx, 0), ez = Math.max(Math.abs(lz) - ob.hz, 0); return ex * ex + ez * ez < R * R; })) best = { t: ta, o: "obj:" + k, tEnd: iv.t1 ?? Infinity };
			}
		}
		return best;
	}
	// the nearest spot to p free from t0 on
	function freeSpot(id, p, yaw, t0) {
		if (!clashStand(id, p, yaw, t0)) return p;
		for (const q of spotsAround(p, t0, cfg.reserveSpotR ?? 0.08)) if (!clashStand(id, q, yaw, t0) && bodyClear(q, yaw, t0, t0 + RES.horizon)) { RES.stats.spot++; return q; }
		RES.stats.unresolvedSpot++;
		return p;
	}
	// a rat's idle gap [its last segment's end, tNext] closes: if a compiled walk or station of another rat
	// came through its spot meanwhile, it steps aside (a short walk inside the gap) to a spot free until tNext;
	// `back`: its next action is done on this spot, so it returns once the spot is free again
	function settleGap(id, tNext, back) {
		if (!RES.on || RES.inGap || R_[id].pinned) return;
		const S = rs[id];
		if (tNext - tailOf(id) < 0.8) return;
		let home = S.p.clone(), yaw0 = S.yaw;
		const ex = exemptOf(id), tSaved = S.t, station = S.p.clone(), stationYaw = S.yaw;
		RES.inGap = true;
		S.t = tailOf(id); // the task loop has already moved the clock to the next step's start: excursions are in the gap
		let backTo = null; // rested away from the station: return there for the next act
		try {
			// a long wait is not spent pressed against the props of the station just finished: a rest spot
			// nearby whose body keeps a comfortable gap to every prop and object (and clear of the rats) for it
			const RM = cfg.reserveRestMin ?? 5, rg = cfg.reserveRestGap ?? 0.03;
			const g00 = tailOf(id);
			if (cfg.reserveRest !== false && tNext - g00 >= RM && !bodyClear(home, yaw0, g00, tNext, rg)) {
				for (const q of spotsAround(home, g00, 0.3, 0.02)) {
					const yaw = yawTo(home, q), dd = home.distanceTo(q), dur = dd / Math.min(cfg.maxWalkSpeed ?? 0.42, speedOf(QUAD ? gaitFor(dd) : "walk")) + 0.3 + (S.posture === "reared" ? clipLen("settle") : 0);
					const tA = g00 + 0.2, arrive = tA + dur, tEndRest = back ? tNext - dur - 0.2 : tNext;
					if (tEndRest - arrive < 2) break;
					if (!bodyClear(q, yaw, arrive, tEndRest, rg) || clashStand(id, q, [yaw, yaw + Math.PI], arrive, ex, tEndRest)) continue;
					const pose = (t) => ({ p: home.clone().lerp(q, THREE.MathUtils.clamp((t - tA) / Math.max(0.3, dur - 0.3), 0, 1)), yaw });
					if (clashMove(id, pose, tA, arrive)) continue;
					walk(id, q, { start: tA, allowInside: true, straight: true });
					RES.stats.rest = (RES.stats.rest || 0) + 1;
					home = S.p.clone(); yaw0 = S.yaw;
					if (back) { backTo = { p: station, yaw: stationYaw, at: tEndRest }; tNext = tEndRest; }
					break;
				}
			}
			// one excursion per passing: aside before it comes, back once the home spot is free for a while
			let cur = tailOf(id);
			for (let k = 0; k < 80; k++) {
				const g0 = tailOf(id);
				cur = Math.max(cur, g0);
				if (tNext - cur < 0.8) return;
				// a rat coming through, or an object set down where the body is (§25 objects: only one that arrives
				// in the gap -- what rested there when the rat arrived is the station's business)
				const homeHit = (a, b) => { const r = clashStand(id, home, yaw0, a, ex, b), o = cfg.reserveObjects !== false ? objClash(home, yaw0, a, b) : null; const oo = o && o.t > g0 + 0.05 ? o : null; return !r ? oo : !oo ? r : r.t <= oo.t ? r : oo; };
				const c = homeHit(cur, tNext);
				if (RES.trace === id) RES.log.push({ id, kind: "gapcheck", g0: +g0.toFixed(1), tNext: +tNext.toFixed(1), c: c && { t: +c.t.toFixed(1), o: c.o } });
				if (!c) return;
				// the passing is over when the home spot stays free for 3 s (or the gap ends)
				let te = c.t;
				for (let t = c.t; t < tNext; t += 0.5) { const n = homeHit(t, Math.min(tNext, t + 3)); if (!n) { te = t; break; } te = Math.max(t, n.t) + 0.5; if (n.tEnd !== undefined) { te = Math.min(tNext, n.tEnd + 0.5); t = te - 0.5; } }
				te = Math.min(te, tNext);
				const stay = !back && te >= tNext - 0.5; // to the end of the gap and the next move starts from anywhere
				const tA = Math.max(g0, c.t - 2);
				let done = false;
				for (const q of spotsAround(home, tA, 0.3, 0.02)) {
					const yaw = yawTo(home, q), dd = home.distanceTo(q), dur = dd / Math.min(cfg.maxWalkSpeed ?? 0.42, speedOf(QUAD ? gaitFor(dd) : "walk")) + 0.3 + (S.posture === "reared" ? clipLen("settle") : 0), arrive = tA + dur;
					if (arrive > c.t + 0.4) continue;
					if (clashStand(id, q, [yaw, yaw0], tA + 0.3, ex, Math.min(tNext, te + dur + 0.5))) continue;
					if (!bodyClear(q, [yaw, yaw0], tA, Math.min(tNext, te + dur + 0.5))) continue;
					const pose = (t) => ({ p: home.clone().lerp(q, THREE.MathUtils.clamp((t - tA) / Math.max(0.3, dur - 0.3), 0, 1)), yaw });
					if (clashMove(id, pose, tA, arrive)) continue;
					walk(id, q, { start: tA, allowInside: true, straight: true });
					RES.stats.aside++;
					if (!stay) {
						walk(id, home, { start: Math.max(S.t, te), allowInside: true, straight: true });
						RES.stats.asideBack++;
						if (back && S.t > tNext + 0.05) RES.log.push({ id, t: +tNext.toFixed(1), kind: "late-back", by: +(S.t - tNext).toFixed(2) });
					}
					done = true;
					break;
				}
				if (!done) { RES.stats.unresolvedGap++; RES.log.push({ id, t: +c.t.toFixed(1), o: c.o, kind: "gap" }); cur = Math.max(te, c.t + 0.5); continue; }
				if (stay) break;
			}
		} finally {
			if (backTo) { // back to the station for the act, on time
				walk(id, backTo.p, { start: Math.max(S.t, backTo.at), allowInside: true, straight: true });
				S.yaw = S.yaw; // the act turns it to face its work
			}
			RES.inGap = false; S.t = Math.max(S.t, tSaved);
		}
	}
	// the other rats that hold still somewhere in [t0, t1] (compiled acts and idles), as XZ boxes the route
	// goes around: each body's capsule, grown by the separation
	function ratBoxes(id, t0, t1, ex = exemptOf(id)) {
		const out = [];
		const y = rs[id].p.y;
		for (const o of ids) {
			if (ex.has(o)) continue;
			const seen = [];
			for (let t = t0; t <= t1 + 1e-6; t += 0.5) {
				const L = SEG[o], te = tailOf(o);
				let q;
				if (t >= te) { if (t >= te + RES.solid) break; q = { p: rs[o].p, yaw: rs[o].yaw }; }
				else { const s = L[segIdx(L, t)]; if (s.pos || s.kind === "hop") continue; q = ratPose(s, t); }
				if (Math.abs(q.p.y - y) > 0.05) continue;
				if (seen.some((w) => w.p.distanceToSquared(q.p) < 1e-4 && Math.abs(w.yaw - q.yaw) < 0.2)) continue;
				seen.push({ p: q.p.clone(), yaw: q.yaw });
				const hx = Math.abs(Math.sin(q.yaw)) * R_HALF + R_SEP, hz = Math.abs(Math.cos(q.yaw)) * R_HALF + R_SEP;
				const cx = q.p.x + Math.sin(q.yaw) * R_FWD, cz = q.p.z + Math.cos(q.yaw) * R_FWD;
				out.push([cx - hx, cz - hz, cx + hx, cz + hz]);
			}
		}
		return out;
	}
	function standoff(id, target, dist) {
		const S = rs[id];
		const d = target.clone().sub(S.p).setY(0);
		const L = d.length();
		if (L < dist + 0.005) return { p: S.p.clone(), yaw: L > 1e-4 ? yawTo(S.p, target) : S.yaw };
		const p = S.p.clone().add(d.multiplyScalar((L - dist) / L));
		p.y = Math.abs(target.y - S.p.y) < 0.03 ? S.p.y : ground(p.x, p.z, Math.max(S.p.y, target.y)) || S.p.y;
		// the object is down in a hole (colander in the sink): reach from the rim -- the last point on
		// the line from the rat that keeps the rat (centre and flanks) on its own support level
		// ...or the spot has no footing at all (the carton on a fridge shelf past the counter's end)
		// The object is down in a hole (the colander in the sink), or the spot has no footing (the carton on a
		// fridge shelf past the counter's end): stand on the rat's own level as close to the object as that
		// level allows -- the nearest spot around the OBJECT (§24c: this used to search from the rat, so a rat
		// 3 m away "reached" across the kitchen, or a hole in the range grid became the standing spot)
		const holey = HF && !onLevel(p.x, p.z, p.y) && Math.abs(ground(p.x, p.z, p.y + 0.01, 0.01) - p.y) > 0.01;
		const inHole = target.y < counter - 0.03 && Math.abs(p.y - S.p.y) > 0.02; // below the counter: the sink basin
		const gridHole = Math.abs(p.y - S.p.y) > 0.06 && Math.abs(p.y - target.y) > 0.06; // the range top between grates
		if (inHole || holey || gridHole) {
			const lv = gridHole && !inHole && !holey ? ground(target.x, target.z, target.y + 0.01, 0.03) || S.p.y : inHole ? Math.max(S.p.y, counter) : S.p.y;
			let best = null, bd = Infinity;
			for (let r = Math.max(0.02, dist - 0.02); r <= dist + 0.3 && !best; r += 0.01) {
				for (let k = 0; k < 24; k++) {
					const an = (k / 24) * Math.PI * 2, x = target.x + Math.cos(an) * r, z = target.z + Math.sin(an) * r;
					if (Math.abs(ground(x, z, lv + 0.01, 0.02) - lv) > 0.015 || !onLevel(x, z, lv, RAT_R)) continue;
					const dd = Math.hypot(x - S.p.x, z - S.p.z);
					if (dd < bd) { bd = dd; best = new THREE.Vector3(x, lv, z); }
				}
				if (best) break;
			}
			if (best) return { p: best, yaw: yawTo(best, target) };
			return { p: S.p.clone(), yaw: yawTo(S.p, target) };
		}
		return { p, yaw: yawTo(p, target) };
	}
	let curWalker = null;
	function walk(id, to, opt = {}) {
		const S = rs[id];
		settleGap(id, Math.max(S.t, opt.start ?? 0), false);
		curWalker = id;
		const req = to.clone();
		if (!opt.allowInside && !R_[id].pinned && !opt.straight) to = spaceOut(id, clearSpot(to, Math.max(S.t, opt.start ?? 0)), Math.max(S.t, opt.start ?? 0));
		{ const g = ground(to.x, to.z, to.y + 0.045, 0); if (g > to.y + 0.004 && g < to.y + 0.045 && !R_[id].pinned) to = to.clone().setY(g); } // §24c: up to 4.5 cm (a spot on the cutting board, 3.8 cm, had the rat standing inside it) // stand ON the support: a small raise only (places are snapped already; a jar beside the spot is not a step)
		const wantY = to.y;
		if (!opt.allowInside && !R_[id].pinned) to = footing(to, Math.max(S.t, opt.start ?? 0)); // never inside a raised strip / over an edge
		// §24c: clearSpot/footing may land over a hole in the height grid (the range top between grates reads
		// as the oven rack 21 cm down): stay on the intended level, the nearest spot that has it
		if (Math.abs(to.y - wantY) > 0.06 && Math.abs(to.y - S.p.y) > 0.06) {
			let best = null;
			for (let r = 0; r <= 0.16 && !best; r += 0.01) for (let k = 0; k < (r ? 16 : 1); k++) {
				const a = (k / 16) * Math.PI * 2, x = to.x + Math.cos(a) * r, z = to.z + Math.sin(a) * r, g = ground(x, z, wantY + 0.02, 0.04);
				if (Math.abs(g - wantY) < 0.04 && onLevel(x, z, g, RAT_R * 0.7)) { best = new THREE.Vector3(x, g, z); break; }
			}
			if (best) to = best;
		}
		// §24c: clearSpot/spaceOut/footing are nudges; one that throws the target more than 25 cm (a hand-up
		// spot on the chef's crate sent the taster 1.2 m away, into the backsplash) is a planning error: keep
		// the requested spot
		if (to.distanceTo(req) > 0.25) to = req;
		// §24c: left counter <-> right deck crosses the hob only along the bars + back ledge (cfg.hobLane)
		const HL = cfg.hobLane;
		if (HL && !opt.via && !opt.pts && !opt.straight && !R_[id].pinned) {
			const side = (p) => (p.z < HL.z0 || p.z > HL.z1 ? 0 : p.x < HL.x0 ? -1 : p.x > HL.x1 ? 1 : 0);
			const sa = side(S.p), sb = side(to);
			if (sa && sb && sa !== sb) opt = { ...opt, via: sa < 0 ? HL.via : [...HL.via].reverse(), hopFwd: HL.hopFwd };
		}
		const pts = [S.p.clone(), ...(opt.via || []).map((v) => place(v).p.clone()), to.clone()];
		for (let i = 1; i < pts.length; i++) {
			const a = S.p.clone(), b = pts[i];
			const dy = b.y - a.y;
			if (Math.abs(dy) > 0.03) {
				const clip = dy > 0 ? "hop_up" : "hop_down";
				const hm = meta[clip]?.hop || { fwd: 0.06, takeoff: 0.33, land: 0.63 };
				const fwd = opt.hopFwd ?? hm.fwd; // a lane hop onto the range ledge is one longer diagonal leap (head clear of the ledge face)
				const dir = b.clone().sub(a).setY(0);
				const dl = dir.length();
				// §24c: going DOWN to a far spot, hop off first and walk on the lower level (walking at the tin's or the
				// ledge's height to 6 cm short of a target 1.7 m away floated the noodle cook 81 mm across the hob)
				if (dy < 0 && dl - fwd > 0.02 && cfg.hopFirst !== false) {
					const L = a.clone().add(dir.clone().setLength(fwd));
					const g = ground(L.x, L.z, a.y - 0.02, 0.25);
					if (g > 0 && a.y - g > 0.03) { L.y = g; pts.splice(i, 0, L); i--; continue; }
				}
				const edge = a.clone().add(dir.clone().setLength(Math.max(0, dl - fwd)));
				if (dl - fwd > 0.01) walkLeg(id, a, edge, opt);
				if (QUAD && S.posture === "reared" && hasClip("settle")) act(id, "settle", { start: opt.start });
				const t0 = Math.max(S.t, opt.start ?? 0);
				const yaw = yawTo(edge, b);
				addSeg(id, { t0, t1: t0 + clipLen(clip), kind: "hop", clip, tau: (t) => t - t0, from: S.p.clone(), to: b.clone(), yaw, hop: hm });
				if (QUAD) S.posture = "fours";
				S.p.copy(b);
				S.yaw = yaw;
			} else walkLeg(id, a, b, i === pts.length - 1 ? { ...opt, final: true } : opt);
		}
	}
	// boxes standing on this surface between a and b, inflated by the rat radius, at the time
	function blockersAt(t, y, infl = RAT_R, skipObj = null) {
		const out = [];
		for (const o of obstacles) {
			let c = o.anchor;
			if (o.obj) {
				const iv = ivAt(o.obj, t);
				if (iv.mode !== "at" && iv.mode !== "in") continue; // held / carried / flying: not a blocker
				c = objPosAt(o.obj, t);
			}
			const y0 = c.y + o.min.y, y1 = c.y + o.max.y;
			if (y1 < y + 0.012 || y0 > y + 0.16) continue; // flat on the surface, or overhead
			if (skipObj && o.obj === skipObj) continue;
			out.push([c.x + o.min.x - infl, c.z + o.min.z - infl, c.x + o.max.x + infl, c.z + o.max.z + infl]);
		}
		return out;
	}
	// a destination inside a prop's (inflated) box moves to the nearest free spot outside every box,
	// on the same support (candidates: just past each edge of each box it overlaps, and their corners)
	function clearSpot(p, t) {
		const boxes = blockersAt(t, p.y);
		const inside = (x, z) => boxes.some((b) => x > b[0] && x < b[2] && z > b[1] && z < b[3]);
		if (!inside(p.x, p.z)) return p.clone();
		const e = 0.004, cands = [];
		for (const b of boxes) {
			const xs = [b[0] - e, b[2] + e, p.x], zs = [b[1] - e, b[3] + e, p.z];
			for (const x of xs) for (const z of zs) cands.push([x, z]);
		}
		let best = null, bd = Infinity;
		for (const [x, z] of cands) {
			if (inside(x, z)) continue;
			if (!onLevel(x, z, p.y, RAT_R * 0.8)) continue; // stay on this support, off its edges
			const d = Math.hypot(x - p.x, z - p.z) - (z > p.z ? 0.004 : 0); // slight preference for the front
			if (d < bd) { bd = d; best = [x, z]; }
		}
		if (!best) { // nothing free on this support: accept a neighbouring one (a short hop) before giving up
			for (const [x, z] of cands) {
				if (inside(x, z)) continue;
				const g = ground(x, z, p.y + 0.05);
				if (g <= 0) continue;
				const d = Math.hypot(x - p.x, z - p.z);
				if (d < bd) { bd = d; best = [x, z, g]; }
			}
			if (!best) { warn(`no free spot near (${p.x.toFixed(2)}, ${p.z.toFixed(2)})${curWalker ? " for " + curWalker : ""}`); return p.clone(); }
			return new THREE.Vector3(best[0], best[2], best[1]);
		}
		return new THREE.Vector3(best[0], p.y, best[1]);
	}
	// a spot meant for the static surface (a grid level at its height) that is not cleanly on it (a
	// raised strip beside the range, an edge): the nearest spot within 15 cm that is, clear of props.
	// Spots on dynamic stands (no grid level there) are left alone.
	function footing(p, t) {
		if (!HF || onLevel(p.x, p.z, p.y, RAT_R * 0.6)) return p;
		let y = p.y;
		if (Math.abs(ground(p.x, p.z, p.y + 0.01, 0.01) - p.y) > 0.01) { // not on the static grid...
			if (ground(p.x, p.z, p.y + 0.01, 0) > p.y - 0.15) return p; // ...a stand top, a towel: leave it
			// ...nothing within 15 cm below (in the air past the counter, at the fridge handle's height):
			// the nearest support up to 12 cm lower
			let best = null;
			for (let r = 0; r <= 0.2 && !best; r += 0.01) for (let k = 0; k < (r ? 16 : 1); k++) {
				const a = (k / 16) * Math.PI * 2, g = ground(p.x + Math.cos(a) * r, p.z + Math.sin(a) * r, p.y + 0.01, 0);
				if (g > p.y - 0.12) { best = g; break; }
			}
			if (best === null) return p;
			y = best;
		}
		const boxes = blockersAt(t, y);
		for (let r = 0.01; r <= 0.2; r += 0.01) for (let k = 0; k < 16; k++) {
			const a = (k / 16) * Math.PI * 2, x = p.x + Math.cos(a) * r, z = p.z + Math.sin(a) * r;
			if (boxes.some((b) => x > b[0] && x < b[2] && z > b[1] && z < b[3])) continue;
			if (onLevel(x, z, y, RAT_R * 0.6)) return new THREE.Vector3(x, y, z);
		}
		return p;
	}
	// §23a: a target another rat is standing on (or heading to) moves to the nearest free spot around it
	// (rings of candidates, same support, out of props), so arrivals never collapse onto one point
	function spaceOut(id, p, t) {
		const gap = 2.2 * RAT_R;
		const others = ids.filter((r) => r !== id && Math.abs(rs[r].p.y - p.y) < 0.03).map((r) => rs[r].p);
		const free = (x, z) => others.every((q) => Math.hypot(q.x - x, q.z - z) >= gap);
		if (free(p.x, p.z)) return p;
		const boxes = blockersAt(t, p.y);
		const okBox = (x, z) => !boxes.some((b) => x > b[0] && x < b[2] && z > b[1] && z < b[3]);
		for (let ring = 1; ring <= 6; ring++) {
			const r = ring * 0.035;
			for (let k = 0; k < 12; k++) {
				const a = (k / 12) * Math.PI * 2 + ring * 0.4;
				const x = p.x + Math.cos(a) * r, z = p.z + Math.sin(a) * r;
				if (!free(x, z) || !okBox(x, z)) continue;
				if (!onLevel(x, z, p.y, RAT_R * 0.8)) continue;
				return new THREE.Vector3(x, p.y, z);
			}
		}
		return p;
	}
	const inBox = (q, b, e = 0) => q.x > b[0] - e && q.x < b[2] + e && q.z > b[1] - e && q.z < b[3] + e;
	function segHits(p, q, b) { // slab test, XZ
		let t0 = 0, t1 = 1;
		const d = [q.x - p.x, q.z - p.z], o = [p.x, p.z], lo = [b[0], b[1]], hi = [b[2], b[3]];
		for (let k = 0; k < 2; k++) {
			if (Math.abs(d[k]) < 1e-9) { if (o[k] <= lo[k] || o[k] >= hi[k]) return false; continue; }
			let a = (lo[k] - o[k]) / d[k], c = (hi[k] - o[k]) / d[k];
			if (a > c) [a, c] = [c, a];
			t0 = Math.max(t0, a); t1 = Math.min(t1, c);
			if (t0 >= t1) return false;
		}
		return true;
	}
	// shortest path a->b around the boxes (visibility graph over box corners, Dijkstra)
	// §24c: walk paths also go around loose resting objects (serving bowls, the pot, colander, carton, plates):
	// the chef walked through bowl_1. Footprint half-size per object from its solid box (cached; tools and
	// small food are left out). Destinations are not nudged by these (stations stand right beside them).
	const FOOT = {};
	const footOf = (k) => {
		if (FOOT[k] !== undefined) return FOOT[k];
		const o = objects[k];
		if (!o?.holder || PROP_AXES[o.type]) return (FOOT[k] = 0);
		const q = o.holder.quaternion.clone(), pp = o.holder.position.clone();
		o.holder.quaternion.identity(); o.holder.position.set(0, 0, 0);
		const bx = solidBox(o.holder);
		o.holder.quaternion.copy(q); o.holder.position.copy(pp); o.holder.updateWorldMatrix(true, true);
		const h = bx.isEmpty() ? 0 : Math.max(bx.max.x - bx.min.x, bx.max.z - bx.min.z) / 2;
		return (FOOT[k] = h >= 0.03 && h < 0.2 && bx.max.y - bx.min.y > 0.015 ? h : 0);
	};
	function looseBlockers(t, y, infl, skipObj) {
		const out = [];
		for (const k in objects) {
			if (k === skipObj || OBJ[k]?.[0]?.mode === undefined) continue;
			const iv = ivAt(k, t);
			if (iv.mode !== "at") continue;
			const f = footOf(k);
			if (!f) continue;
			const c = objPosAt(k, t);
			if (Math.abs(c.y - y) > 0.08) continue;
			out.push([c.x - f - infl, c.z - f - infl, c.x + f + infl, c.z + f + infl]);
		}
		return out;
	}
	// §25: every object (tools and small food too) resting at any time in [t0, t1] near level y, as XZ boxes
	// (its own box turned by its rest yaw, grown by infl): a walk planned at t0 must not go through the bowl
	// somebody sets down while it is under way
	function objRestBoxes(t0, t1, y, infl, skip = null) {
		const out = [];
		for (const k in OBJ) {
			if (skip && (skip === k || skip.has?.(k))) continue;
			const ob = oboxOf(k);
			if (!ob) continue;
			for (const iv of OBJ[k]) {
				if (iv.t0 > t1 || (iv.t1 ?? Infinity) < t0 || (iv.mode !== "at" && iv.mode !== "in")) continue;
				const c = objPosAt(k, Math.max(t0, iv.t0) + 1e-3);
				if (c.y + ob.y1 < y + 0.012 || c.y + ob.y0 > y + 0.13) continue;
				const yw = iv.yaw || 0, cs = Math.abs(Math.cos(yw)), sn = Math.abs(Math.sin(yw));
				const ex = ob.hx * cs + ob.hz * sn + infl, ez = ob.hx * sn + ob.hz * cs + infl;
				const cx = c.x + ob.cx * Math.cos(yw) + ob.cz * Math.sin(yw), cz = c.z - ob.cx * Math.sin(yw) + ob.cz * Math.cos(yw);
				out.push([cx - ex, cz - ez, cx + ex, cz + ez]);
			}
		}
		return out;
	}
	function route(a, b, t, infl = RAT_R, skipObj = null, strict = false, noLoose = false, extra = null) {
		const boxes = blockersAt(t, a.y, infl, skipObj).concat(noLoose ? [] : looseBlockers(t, a.y, infl * 0.8, skipObj), extra || []).filter((bx) => !inBox(a, bx) && !inBox(b, bx));
		const ZB = cfg.routeZ || [-0.665, -0.005]; // §24c: detour corners stay on the counter's depth (a pot carry went round by the window sill, a carry off the counter front)
		const clear = (p, q) => boxes.every((bx) => !segHits(p, q, bx));
		if (!boxes.length || clear(a, b)) return [a, b];
		const m = 0.006, nodes = [a, b];
		for (const bx of boxes) for (const [x, z] of [[bx[0] - m, bx[1] - m], [bx[2] + m, bx[1] - m], [bx[0] - m, bx[3] + m], [bx[2] + m, bx[3] + m]]) {
			const q = new THREE.Vector3(x, a.y, z);
			if ((z >= ZB[0] && z <= ZB[1] || Math.abs(x) > 2.1) && !boxes.some((o) => inBox(q, o)) && Math.abs(ground(x, z, a.y, 0.02) - a.y) < 0.02) nodes.push(q);
		}
		const N = nodes.length, dist = new Array(N).fill(Infinity), prev = new Array(N).fill(-1), done = new Array(N).fill(false);
		dist[0] = 0;
		for (;;) {
			let u = -1;
			for (let i = 0; i < N; i++) if (!done[i] && dist[i] < Infinity && (u < 0 || dist[i] < dist[u])) u = i;
			if (u < 0 || u === 1) break;
			done[u] = true;
			for (let v = 0; v < N; v++) {
				if (done[v] || v === u) continue;
				const w = dist[u] + nodes[u].distanceTo(nodes[v]);
				if (w < dist[v] && clear(nodes[u], nodes[v])) { dist[v] = w; prev[v] = u; }
			}
		}
		if (prev[1] < 0) { // boxed in: first squeeze through with less clearance (§24c: the fallback walked rats straight through the ice bath)
			if (cfg.routeSqueeze !== false && infl > RAT_R * 0.4) return route(a, b, t, infl * 0.6, skipObj, strict, noLoose, extra);
			if (extra) return strict ? null : route(a, b, t, RAT_R, skipObj, strict, noLoose); // the rats fence it in: plan as before (the caller waits)
			if (!noLoose && cfg.routeNoLoose !== false) return route(a, b, t, RAT_R, skipObj, strict, true); // loose things (jars, salt) fence it in: at least go round the fixed ones (the ice-bath glass)
			return strict ? null : [a, b]; // still boxed in: walk straight, better than standing still
		}
		const path = [];
		for (let i = 1; i >= 0; i = prev[i]) path.unshift(nodes[i]);
		return path;
	}
	function walkLeg(id, a, b, opt) {
		const S = rs[id];
		if (a.distanceTo(b) < 0.004) return;
		S.holdClip = null;
		if (QUAD && S.posture === "reared" && hasClip("settle") && !(opt.clip && postureOf(opt.clip) === "reared")) act(id, "settle", { start: opt.start });
		const clip = opt.clip || (QUAD ? gaitFor(a.distanceTo(b)) : S.holding && hasClip("carry_front") ? "carry_front" : "walk");
		const v = Math.min(cfg.maxWalkSpeed ?? 0.42, speedOf(clip) * (opt.speed || 1)); // §24c: <= 1.4 cm per 1/30 s frame (a 0.57 m/s scurry + the baked correction read as 2.4 cm root jumps)
		const turn = 0.25, R = 0.03; // corners are rounded over +-R of arclength
		const yaw0 = S.yaw;
		const plan = (t0, b, extra = null) => {
			// §25: round every object resting at any time during the walk (estimated from the straight line), not
			// just what rests at its start
			if (RES.on && !opt.pts && !opt.straight && cfg.reserveObjects !== false) {
				const est = (a.distanceTo(b) * 1.5) / v + 1.5;
				const ob = objRestBoxes(t0, t0 + est, a.y, cfg.reserveObjInfl ?? 0.034, S.holding);
				extra = extra ? extra.concat(ob) : ob;
			}
			const pts = opt.pts ? opt.pts.map((q) => q.clone()) : opt.straight ? [a.clone(), b.clone()] : route(a.clone(), b.clone(), t0, RAT_R, null, false, false, extra).map((q) => q.clone());
			const cum = [0];
			for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + pts[i - 1].distanceTo(pts[i]));
			const d = cum[cum.length - 1];
			const at = (s) => {
				s = THREE.MathUtils.clamp(s, 0, d);
				let i = 1;
				while (i < pts.length - 1 && cum[i] < s) i++;
				const u = (s - cum[i - 1]) / Math.max(1e-9, cum[i] - cum[i - 1]);
				return pts[i - 1].clone().lerp(pts[i], u);
			};
			const t1 = t0 + d / v + turn;
			const yawEnd = yawTo(pts[pts.length - 2], pts[pts.length - 1]);
			const heading = (s) => { const p = at(s - R), q = at(s + R); return q.distanceToSquared(p) < 1e-10 ? yawEnd : yawTo(p, q); };
			const yaw1 = heading(0);
			const sOf = (t) => Math.max(0, t - t0 - turn) * v;
			const yawF = (t) => (t - t0 < turn + 0.05 ? lerpAngle(yaw0, yaw1, smooth((t - t0) / 0.3)) : heading(sOf(t)));
			return { t0, t1, b, pts, yawEnd, sOf, at, yawF, pose: (t) => ({ p: at(sOf(t)), yaw: yawF(t) }) };
		};
		const tS = Math.max(S.t, opt.start ?? 0);
		let P = plan(tS, b);
		if (RES.on && !R_[id].pinned && !RES.inGap) {
			// (1) the destination: a nearby spot nobody else holds from arrival on (station spots marked
			// inside/exact, scripted point paths and pushes keep theirs)
			if (opt.final && !opt.pts && !opt.straight && !opt.allowInside) {
				const fy = opt.face ? [P.yawEnd, yawTo(P.b, opt.face)] : P.yawEnd;
				const q = freeSpot(id, P.b, fy, P.t1);
				if (q !== P.b) { P = plan(tS, q); b = q; }
			}
			// (2) the path: around the rats that stand still over the walk (as boxes, like props), else wait
			// where it stands until the way is clear
			if (clashMove(id, P.pose, P.t0, P.t1)) {
				let ok = false;
				if (!opt.pts && !opt.straight) {
					const extra = ratBoxes(id, P.t0, P.t1 + 1);
					if (extra.length) { const Q = plan(tS, b, extra); if (!clashMove(id, Q.pose, Q.t0, Q.t1)) { P = Q; ok = true; RES.stats.reroute++; } }
				}
				for (const dl of [0.4, 0.8, 1.2, 1.6, 2.2, 3, 4, 5, 6.5, 8]) {
					if (ok || dl > RES.maxDelay) break;
					const Q = plan(tS + dl, b);
					if (!clashMove(id, Q.pose, Q.t0, Q.t1)) { P = Q; ok = true; RES.stats.delay++; RES.stats.delayS += dl; break; }
					if (!opt.pts && !opt.straight) { const ex = ratBoxes(id, Q.t0, Q.t1 + 1); if (ex.length) { const Q2 = plan(tS + dl, b, ex); if (!clashMove(id, Q2.pose, Q2.t0, Q2.t1)) { P = Q2; ok = true; RES.stats.delay++; RES.stats.delayS += dl; break; } } }
				}
				if (!ok) { RES.stats.unresolved++; const c = clashMove(id, P.pose, P.t0, P.t1); const st0 = c.t - P.t0 < 0.01; if (st0) RES.stats.atStart = (RES.stats.atStart || 0) + 1; RES.log.push({ id, t: +c.t.toFixed(1), o: c.o, kind: st0 ? "start" : "path", ok: SEG[c.o][segIdx(SEG[c.o], c.t)]?.kind }); }
			}
		}
		const { t0, t1, pts, yawEnd, sOf, at, yawF } = P;
		addSeg(id, {
			t0, t1, kind: "walk", clip, path: pts,
			tau: (t) => sOf(t) / speedOf(clip),
			pos: (t) => at(sOf(t)),
			yaw: yawF,
		});
		S.p.copy(b);
		S.yaw = yawEnd;
	}
	const t0Of = (id, opt) => Math.max(rs[id].t, opt.start ?? 0);
	const WAIT_CLIPS = new Set(["fours_idle", "idle", "reared_idle", "idle_breathe"]);
	function act(id, clip, opt = {}) {
		const S = rs[id];
		// §25: an idle wait (a sync, a `wait` step, the end-of-cycle rest) is a gap too: whoever's compiled walk
		// comes through meanwhile, the waiter steps aside and back within the wait, which still ends on time
		if (WAIT_CLIPS.has(clip) && opt.for != null && !opt.hold && !opt._gap) {
			const tEnd = Math.max(S.t, opt.start ?? 0) + opt.for;
			settleGap(id, tEnd, true);
			const rest = tEnd - Math.max(S.t, opt.start ?? 0);
			if (rest < 0.05) return S.lastAct || SEG[id][SEG[id].length - 1];
			opt = { ...opt, for: rest };
		} else settleGap(id, Math.max(S.t, opt.start ?? 0), true);
		if (!hasClip(clip)) { warn(`clip '${clip}' missing; using 'work'`); clip = hasClip("work") ? "work" : "idle"; }
		if (QUAD && clip !== "rear_up" && clip !== "settle") {
			const want = postureOf(clip);
			if (want === "reared" && S.posture !== "reared" && hasClip("rear_up")) act(id, "rear_up", { start: opt.start, face: opt.face });
			else if (want === "fours" && S.posture === "reared" && hasClip("settle")) act(id, "settle", { start: opt.start });
		}
		const L = clipLen(clip);
		const once = meta[clip]?.loop === false;
		const dur = opt.for ?? (opt.loops ? opt.loops * L : L);
		const t0 = Math.max(S.t, opt.start ?? 0);
		let yaw = S.yaw;
		if (opt.face != null) {
			const f = opt.face;
			const fp = typeof f === "string" ? (objects[f] ? objPosAt(f, t0Of(id, opt)) : rs[f] ? rs[f].p : place(f).p) : f;
			yaw = typeof f === "number" ? THREE.MathUtils.degToRad(f) : fp.distanceTo(S.p) > 1e-4 ? yawTo(S.p, fp) : S.yaw;
		}
		const yaw0 = S.yaw;
		const off = opt.offset || 0;
		const seg = { t0, t1: t0 + dur, kind: "act", clip, once, tau: (t) => t - t0 + off, p: S.p.clone(), yaw: (t) => lerpAngle(yaw0, yaw, smooth((t - t0) / 0.35)), hold: !!opt.hold };
		addSeg(id, seg);
		S.yaw = yaw;
		S.lastAct = seg;
		if (!opt._gap) S.holdClip = opt.hold ? clip : null;
		if (QUAD) S.posture = postureOf(clip) || S.posture;
		if (opt.look) LOOK.push({ id, t0, t1: seg.t1, at: opt.look });
		return seg;
	}
	// a state/move step anchors to the rat's last act only if nothing (a walk) came after it
	const lastActOf = (id) => { const S = rs[id], L = SEG[id]; return S.lastAct && L[L.length - 1] === S.lastAct ? S.lastAct : null; };
	const evTime = (seg, name, frac = 0.5) => {
		const e = (meta[seg.clip]?.events || []).find((x) => x.name === name);
		return seg.t0 + (e ? e.t : (seg.t1 - seg.t0) * frac);
	};
	function lookTarget(spec) {
		if (typeof spec === "string" && ratObjects[spec]) return () => rigs[spec].bone("head").getWorldPosition(new THREE.Vector3());
		if (typeof spec === "string" && objects[spec]) return () => objects[spec].holder.getWorldPosition(new THREE.Vector3());
		if (typeof spec === "string") { const p = place(spec).p; return () => p; }
		return null;
	}

	// §24c: a crew partner stands cfg.crewGap (or step.gap) further from the lead than the clip authored: the
	// partner's paws are IK'd onto the tool grips anyway, and the bodies overlapped by 20-29 mm
	function crewGap(spot, leadP, st) {
		const g = st.gap ?? cfg.crewGap ?? 0.03;
		const v = spot.clone().sub(leadP).setY(0), L = v.length();
		if (g > 0 && L > 1e-4) spot.addScaledVector(v, g / L);
	}
	const taskEnd = {};
	// compile order: repeatedly the ready task (dependencies compiled) with the earliest start, so a
	// fragment's at:0 task is not queued behind the whole base recipe. Ties keep file order.
	const known = new Set((cfg.tasks || []).map((t) => t.id));
	const pending = (cfg.tasks || []).slice(), ordered = [];
	const startOf = (t) => Math.max(0, ...(t.after || []).filter((a) => known.has(a)).map((a) => taskEnd[a]), t.at ?? 0);
	const runTask = (task) => {
		const start = Math.max(0, ...(task.after || []).map((a) => taskEnd[a] ?? (warn(`task ${task.id}: unknown dependency ${a}`), 0)), task.at ?? 0);
		const touched = new Set();
		for (const st of task.steps || []) {
			const rat = st.rat;
			// §25: rats acting together in one step are a team (exempt from each other's reservations)
			const team = st.crew || st.rats || (st.give ? [st.from, st.to] : null);
			RES.team = team ? new Set(team) : null;
			if (rat && !rs[rat]) { warn(`task ${task.id}: rat '${rat}' missing`); continue; }
			const S = rat ? rs[rat] : null;
			if (S) { S.t = Math.max(S.t, start); touched.add(rat); }
			if (st.walk && S) walk(rat, place(st.walk).p, { via: st.via, start, clip: st.clip, speed: st.speed, allowInside: place(st.walk).inside || st.inside });
			else if (st.home && S) walk(rat, place(R_[rat].home || rat).p, { start, allowInside: place(R_[rat].home || rat).inside });
			else if (st.do && S) {
				if (st.at) { const f = st.face; const fp = typeof f === "string" ? (objects[f] ? objPosAt(f, S.t) : rs[f] ? rs[f].p.clone() : cfg.places?.[f] ? place(f).p.clone() : null) : null; walk(rat, place(st.at).p, { start, clip: st.walkClip, face: fp }); }
				const seg = act(rat, st.do, { ...st, start, look: st.look ? lookTarget(st.look) : null });
				// wield: for the act the object follows this clip's tool frame (full rotation, any object,
				// adopted nodes included); afterwards it rests at `to` (a place) or where it was before
				if (st.wield && objects[st.wield]) {
					const before = ivAt(st.wield, seg.t0);
					const rest = st.to ? { mode: "at", p: place(st.to).p.clone().add(V3(st.slot)), yaw: place(st.to).yaw } : { ...before };
					objPush(st.wield, { t0: seg.t0, mode: "held", rat, hand: meta[seg.clip]?.tool?.side || "R", wield: true });
					objPush(st.wield, { ...rest, t0: seg.t1 });
				}
			} else if (st.pick && S) {
				if (!objects[st.pick]) { warn(`pick: unknown object ${st.pick}`); continue; }
				const op = objPosAt(st.pick, S.t);
				const tool = st.hand === "R" || st.hand === "L";
				walk(rat, standoff(rat, op, st.dist ?? (tool ? 0.06 : 0.07)).p, { start, clip: st.walkClip, face: op });
				const seg = act(rat, st.clip || (tool ? "take" : "pick_up"), { face: op });
				objPush(st.pick, { t0: evTime(seg, "grab"), mode: "held", rat, hand: st.hand || "both" });
				S.holding = st.pick;
			} else if (st.put && S) {
				let tgt, inObj = null, slot = st.slot;
				if (typeof st.at === "object" && st.at.in) { inObj = st.at.in; slot = st.at.slot || slot; tgt = objPosAt(inObj, S.t); }
				else tgt = place(st.at).p.clone();
				walk(rat, standoff(rat, tgt, st.dist ?? 0.07).p, { start, clip: st.walkClip, face: tgt });
				const seg = act(rat, st.clip || "put_down", { face: tgt });
				const tr = evTime(seg, "release");
				const pyaw = typeof st.at === "string" && cfg.places?.[st.at]?.yaw != null ? place(st.at).yaw : null; // §24c: a place with a yaw sets the rest pose (not the rat's facing)
				objPush(st.put, inObj ? { t0: tr, mode: "in", in: inObj, slot } : { t0: tr, mode: "at", p: tgt.clone().add(V3(slot)), yaw: st.yaw != null ? THREE.MathUtils.degToRad(st.yaw) : pyaw ?? S.yaw, rot: st.rot });
				if (S.holding === st.put) S.holding = null;
			} else if (st.fill) {
				// {fill: obj, rat?, from: 1, to: 0, on: 'contact', until: 'drained', dur?}: animate the
				// vessel's 'level' (props morph) between two events of the rat's last act (or start + dur)
				const R0 = st.rat ? rs[st.rat] : null;
				const la = R0 && lastActOf(st.rat) ? R0.lastAct : null;
				const a = la ? evTime(la, st.on || "contact", 0.3) : R0 ? Math.max(R0.t, start) : start;
				const b = la && st.until ? evTime(la, st.until, 0.9) : a + (st.dur ?? 1.5);
				(FILLS[st.fill] ||= []).push({ t0: a, t1: Math.max(a + 0.05, b), from: st.from ?? 1, to: st.to ?? 0 });
			} else if (st.grab && S) {
				// {rat, grab: obj, on: event, hand?: 'both'}: the object jumps into the paws at an event of the
				// rat's last act (a skin strip peeled off, a noodle clump lifted) -- no separate pick clip
				if (!objects[st.grab]) { warn(`grab: unknown object ${st.grab}`); continue; }
				const tg = lastActOf(rat) ? evTime(S.lastAct, st.on || "grab", st.frac ?? 0.5) : Math.max(S.t, start);
				objPush(st.grab, { t0: tg, mode: "held", rat, hand: st.hand || "both" });
				if (st.state) (OST[st.grab] ||= [{ t: 0 }]).push({ t: tg, state: st.state });
			} else if (st.split) {
				// {split: obj, part: partObj, to: partner, on: 'split', key: 'partner'}: at the event the part
				// follows the lead clip's meta.parts[key].frames (lead root space), then the partner holds it
				const iv0 = ivAt(st.split, rs[st.rat || Object.keys(rs)[0]].t);
				const lead = st.rat || (iv0.mode === "held" ? iv0.rat : null);
				if (!lead || !rs[lead] || !objects[st.part]) { warn(`split: no lead/part for ${st.split}`); continue; }
				const seg = rs[lead].lastAct;
				const key = st.key || "partner";
				if (!seg || !meta[seg.clip]?.parts?.[key]?.frames) { warn(`split: clip ${seg?.clip} has no parts.${key}.frames`); continue; }
				const ts = evTime(seg, st.on || "split");
				objPush(st.part, { t0: ts, mode: "frames", rat: lead, seg, key });
				if (st.to && rs[st.to]) objPush(st.part, { t0: seg.t1, mode: "held", rat: st.to, hand: "both" });
			} else if (st.push) {
				// {push: obj, rats: [a, b?], to: place, clip?: 'push', dist?: 0.05}: get behind it, shove it there
				const pr = (st.rats || [st.rat]).filter((r) => rs[r]);
				if (!pr.length || !objects[st.push]) { warn(`push: missing rats/object ${st.push}`); continue; }
				for (const r of pr) { touched.add(r); rs[r].t = Math.max(rs[r].t, start); }
				const op = objPosAt(st.push, Math.max(...pr.map((r) => rs[r].t)));
				const to = place(st.to).p.clone();
				const dir = to.clone().sub(op).setY(0);
				const L = dir.length();
				if (L < 1e-4) continue;
				dir.divideScalar(L);
				const pushClip = st.clip || (hasClip("push") ? "push" : null);
				const side = new THREE.Vector3(dir.z, 0, -dir.x), dist = st.dist ?? meta[pushClip]?.pushDist ?? 0.05;
				pr.forEach((r, i) => walk(r, op.clone().addScaledVector(dir, -dist).addScaledVector(side, (i - (pr.length - 1) / 2) * 0.045), { start }));
				const t0 = Math.max(...pr.map((r) => rs[r].t));
				for (const r of pr) if (rs[r].t < t0) act(r, idleClip(r), { for: t0 - rs[r].t });
				pr.forEach((r, i) => walk(r, to.clone().addScaledVector(dir, -dist).addScaledVector(side, (i - (pr.length - 1) / 2) * 0.045), { start: t0, clip: st.clip || (hasClip("push") ? "push" : undefined), straight: true }));
				const t1 = Math.max(...pr.map((r) => rs[r].t));
				objPush(st.push, { t0, mode: "front", rats: pr, dist, dir: dir.clone(), roll: st.roll, p0: op.clone() });
				objPush(st.push, { t0: t1, mode: "at", p: to.clone(), yaw: ivAt(st.push, t0 - 1e-3)?.yaw || 0 });
			} else if (st.drive) {
				// {rat, do: clip, drive: node, axis?: 'y', curve?: meta key (default 'drive'), scale?: 1}
				// rotates an environment node (fridge door, faucet lever) by the clip's curve; it keeps the
				// last value until the next drive of that node
				if (!S) continue;
				const seg = act(rat, st.do, { ...st, start, look: st.look ? lookTarget(st.look) : null });
				DRIVES.push({ node: st.drive, axis: st.axis || "y", key: st.curve || "drive", scale: st.scale ?? 1, t0: seg.t0, clip: seg.clip, value: st.value });
			} else if (st.crew) {
				// {crew:[lead, ...], do:{lead: clip, partner: clip} | {<rat>: clip}, tool: obj, grips:[g|[g..]],
				//  for?|loops?, at?: place (for the lead), to?: place (tool rest), dist?}
				const crew = st.crew.filter((r) => rs[r]);
				if (crew.length < st.crew.length) warn(`crew: missing rats in ${st.crew.join(",")}`);
				if (!crew.length) continue;
				const [lead, ...partners] = crew;
				const clipOf = (r, i) => (typeof st.do === "string" ? st.do : st.do?.[r] || (i === 0 ? st.do?.lead : st.do?.partner) || "work");
				for (const r of crew) { touched.add(r); rs[r].t = Math.max(rs[r].t, start); }
				const tool = st.tool && objects[st.tool] ? st.tool : null;
				const toolP = tool ? objPosAt(tool, rs[lead].t) : st.at ? place(st.at).p.clone() : rs[lead].p.clone();
				if (st.at) walk(lead, place(st.at).p, { start, allowInside: place(st.at).inside }); // an `inside` station spot is exact (a scoop spot on a burner grate)
				else walk(lead, standoff(lead, toolP, st.dist ?? 0.06).p, { start });
				// partners line up along the tool, alternating sides, facing it -- or where the lead clip
				// says (meta.crew.partnerAt: [x, y] in the lead's Blender root axes = left, -forward)
				const leadP = rs[lead].p.clone();
				const faceSpec = st.face != null ? st.face : null;
				const faceP = faceSpec == null ? toolP : typeof faceSpec === "string" ? (objects[faceSpec] ? objPosAt(faceSpec, rs[lead].t) : rs[faceSpec] ? rs[faceSpec].p : place(faceSpec).p) : null;
				const leadYaw = typeof faceSpec === "number" ? THREE.MathUtils.degToRad(faceSpec) : faceP && faceP.distanceTo(leadP) > 1e-4 ? yawTo(leadP, faceP) : rs[lead].yaw;
				const pAt = meta[clipOf(lead, 0)]?.crew?.partnerAt;
				const axis = toolP.clone().sub(leadP).setY(0);
				if (axis.lengthSq() < 1e-8) axis.set(Math.sin(rs[lead].yaw), 0, Math.cos(rs[lead].yaw));
				axis.normalize();
				const side = new THREE.Vector3(axis.z, 0, -axis.x);
				partners.forEach((r, i) => {
					const g = [].concat(st.grips?.[i + 1] ?? i + 1)[0];
					const at = pAt ? (Array.isArray(pAt[0]) ? pAt[i] || pAt[0] : pAt) : null;
					if (at) {
						const spot = leadP.clone().add(new THREE.Vector3(at[0], 0, -(at[1] ?? 0)).applyAxisAngle(new THREE.Vector3(0, 1, 0), leadYaw));
						crewGap(spot, leadP, st);
						const gy = ground(spot.x, spot.z, rs[r].p.y);
						spot.y = gy > 0 ? gy : leadP.y;
						walk(r, spot, { start, allowInside: true });
						return;
					}
					const along = tool ? gripLocal(objects[tool].type, g, objects[tool]).y : 0.04 * (i + 1);
					const spot = leadP.clone().addScaledVector(axis, Math.max(0.02, along * 0.7)).addScaledVector(side, (i % 2 ? -1 : 1) * 0.05);
					crewGap(spot, leadP, st);
					const gy = ground(spot.x, spot.z, rs[r].p.y);
					spot.y = gy > 0 ? gy : leadP.y;
					walk(r, spot, { start });
				});
				const t0 = Math.max(...crew.map((r) => rs[r].t));
				for (const r of crew) if (rs[r].t < t0) act(r, idleClip(r), { for: t0 - rs[r].t });
				const lc = clipOf(lead, 0);
				const dur = st.for ?? (st.loops ? st.loops * clipLen(lc) : clipLen(lc));
				const faceAll = faceSpec != null ? faceSpec : tool ? toolP : null;
				const lseg = act(lead, lc, { for: dur, face: faceAll, look: st.look ? lookTarget(st.look) : null });
				partners.forEach((r, i) => act(r, clipOf(r, i + 1), { for: dur, face: faceAll ?? leadP, offset: pAt ? 0 : (i + 1) * 0.11 }));
				if (tool) {
					const before = ivAt(tool, lseg.t0);
					const rest = st.to ? { mode: "at", p: place(st.to).p.clone().add(V3(st.slot)), yaw: place(st.to).yaw } : { ...before };
					objPush(tool, { t0: lseg.t0, mode: "held", rat: lead, hand: meta[lc]?.tool?.side || "R", wield: true });
					objPush(tool, { ...rest, t0: lseg.t1 });
					// the lead clip may give the partners' paw targets itself (meta.crew.gripLocal: per partner
					// [x,y,z] for both paws or [[L],[R]], tool-local), overriding the sockets
					const gl = meta[lc]?.crew?.gripLocal;
					partners.forEach((r, i) => {
						let paws = null;
						// format: one entry per partner, each [x,y,z] (both paws) or [[xL,yL,zL],[xR,yR,zR]]
						const e = gl?.[i];
						if (e) paws = (Array.isArray(e[0]) ? e : [e, e]).map(V3);
						CREW.push({ rat: r, t0: lseg.t0 + 0.25, t1: lseg.t1 - 0.2, tool, grip: [].concat(st.grips?.[i + 1] ?? i + 1)[0], paws });
					});
				}
			} else if (st.give) {
				const A = rs[st.from], B = rs[st.to];
				if (!A || !B) { warn(`give: missing rat ${st.from}/${st.to}`); continue; }
				touched.add(st.from); touched.add(st.to);
				A.t = Math.max(A.t, start); B.t = Math.max(B.t, start);
				const meet = st.at ? place(st.at).p.clone() : A.p.clone().lerp(B.p, 0.5);
				const dir = B.p.clone().sub(A.p).setY(0).normalize();
				// each rat stands on its own support (a counter rat can hand up to the chef on the crate)
				const onGround = (q, r) => { const g = ground(q.x, q.z, rs[r].p.y, 0.015); q.y = g > 0 ? g : rs[r].p.y; return q; };
				const gh = cfg.giveGap ?? 0.055; // §24c: half the hand-over distance (0.045 put the bodies 20-24 mm into each other)
				walk(st.from, onGround(meet.clone().addScaledVector(dir, -gh), st.from), { start });
				walk(st.to, onGround(meet.clone().addScaledVector(dir, gh), st.to), { start });
				const t0 = Math.max(A.t, B.t);
				for (const r of [st.from, st.to]) if (rs[r].t < t0) act(r, idleClip(r), { for: t0 - rs[r].t });
				const g = act(st.from, "give", { face: B.p });
				act(st.to, "take", { face: A.p });
				objPush(st.give, { t0: evTime(g, "release"), mode: "held", rat: st.to, hand: "both" });
				A.holding = null;
				B.holding = st.give;
			} else if (st.carry && QUAD && hasClip("carry_pair") && !st.clip) {
				// §23a: a heavy load is carried by two REARED rats standing either side of it, paws on its
				// carry sockets (socket_carry_a/b, else its flanks), waddling along -- not on their backs
				const [a, b] = st.rats;
				const o = objects[st.carry];
				if (!rs[a] || !rs[b] || !o) { warn("carry: missing rat/object"); continue; }
				touched.add(a); touched.add(b);
				const tS = Math.max(rs[a].t, rs[b].t, start);
				const p0 = objPosAt(st.carry, tS), to = place(st.to).p.clone();
				const yawO = to.clone().sub(p0).setY(0).lengthSq() > 1e-6 ? yawTo(p0, to) : rs[a].yaw;
				o.holder.updateWorldMatrix(true, true);
				const sockLocal = (n, fb) => { const sk = findSocket(o.holder, n); return sk ? o.holder.worldToLocal(sk.getWorldPosition(new THREE.Vector3())) : fb; };
				const bb = solidBox(o.holder);
				const half = bb.isEmpty() ? 0.06 : Math.max(0.03, (bb.max.x - bb.min.x) / 2);
				const A = sockLocal("socket_carry_a", new THREE.Vector3(half, 0.05, 0)), B = sockLocal("socket_carry_b", new THREE.Vector3(-half, 0.05, 0));
				const rotO = (v) => v.clone().setY(0).applyAxisAngle(new THREE.Vector3(0, 1, 0), yawO);
				const out = (v) => rotO(v).setLength(rotO(v).length() + (meta.carry_pair?.carry?.side ?? 0.03));
				const spotA = (c) => { const q = c.clone().add(out(A)); q.y = ground(q.x, q.z, c.y + 0.02) || c.y; return q; };
				const spotB = (c) => { const q = c.clone().add(out(B)); q.y = ground(q.x, q.z, c.y + 0.02) || c.y; return q; };
				walk(a, spotA(p0), { start: tS, allowInside: true });
				walk(b, spotB(p0), { start: tS, allowInside: true });
				const t0 = Math.max(rs[a].t, rs[b].t);
				for (const r of [a, b]) if (rs[r].t < t0) act(r, idleClip(r), { for: t0 - rs[r].t });
				for (const r of [a, b]) act(r, "reared_idle", { for: 0.6, face: rs[r].p.clone().add(new THREE.Vector3(Math.sin(yawO), 0, Math.cos(yawO))) }); // grip and lift
				const tLift = Math.max(rs[a].t, rs[b].t) - 0.3;
				const pawH = meta.carry_pair?.carry?.pawHeight ?? 0.09;
				objPush(st.carry, { t0: tLift, mode: "carried2", rats: [a, b], A: A.clone(), B: B.clone(), yaw: yawO, pawH });
				// route the PAIR: the centre path keeps the whole formation (load + both rats) clear of props;
				// each rat follows it offset to its side, so the load turns with the path
				const span = Math.max(out(A).length(), out(B).length()) + RAT_R;
				// the largest clearance (down to a single rat's) for which neither end sits inside a box:
				// boxes containing an endpoint would otherwise be ignored and walked straight through
				let centre = null;
				for (const k of [1, 0.8, 0.6, 0.45]) {
					const infl = Math.max(RAT_R, span * k);
					const bxs = blockersAt(tLift, p0.y, infl, st.carry);
					if (bxs.some((bx) => inBox(p0, bx) || inBox(to, bx))) continue;
					centre = route(p0.clone(), to.clone(), tLift, infl, st.carry, true);
					if (centre) break;
				}
				if (!centre) centre = route(p0.clone(), to.clone(), tLift, RAT_R, st.carry);
				const offsetPath = (sideSign) => centre.map((c, i) => {
					const pv = centre[Math.max(0, i - 1)], nx = centre[Math.min(centre.length - 1, i + 1)];
					const dir = nx.clone().sub(pv).setY(0).normalize();
					const perp = new THREE.Vector3(dir.z, 0, -dir.x).multiplyScalar(sideSign);
					const q = c.clone().addScaledVector(perp, sideSign > 0 ? out(A).length() : out(B).length());
					q.y = ground(q.x, q.z, c.y + 0.02) || c.y;
					return q;
				});
				// which side is A? the sign that puts the offset closest to rat a's current spot
				const sA = rs[a].p.distanceTo(offsetPath(1)[0]) <= rs[a].p.distanceTo(offsetPath(-1)[0]) ? 1 : -1;
				const pathA = offsetPath(sA), pathB = offsetPath(-sA);
				walk(a, pathA[pathA.length - 1], { start: tLift + 0.3, clip: "carry_pair", pts: [rs[a].p.clone(), ...pathA.slice(1)], speed: st.speed, allowInside: true });
				walk(b, pathB[pathB.length - 1], { start: tLift + 0.3, clip: "carry_pair", pts: [rs[b].p.clone(), ...pathB.slice(1)], speed: st.speed, allowInside: true });
				const t1 = Math.max(rs[a].t, rs[b].t);
				for (const r of [a, b]) if (rs[r].t < t1) act(r, "carry_pair", { for: t1 - rs[r].t, offset: 0 });
				const eA = pathA[pathA.length - 1], eB = pathB[pathB.length - 1];
				const yawEnd = Math.atan2(-(eA.z - eB.z), eA.x - eB.x) - Math.atan2(-(A.z - B.z), A.x - B.x);
				objPush(st.carry, { t0: t1 + 0.3, mode: "at", p: eA.clone().add(eB).multiplyScalar(0.5).setY(to.y), yaw: yawEnd });
				CREW.push({ rat: a, t0: tLift - 0.2, t1: t1 + 0.2, tool: st.carry, paws: [A.clone().add(new THREE.Vector3(0, 0, 0.008)), A.clone().add(new THREE.Vector3(0, 0, -0.008))] });
				CREW.push({ rat: b, t0: tLift - 0.2, t1: t1 + 0.2, tool: st.carry, paws: [B.clone().add(new THREE.Vector3(0, 0, -0.008)), B.clone().add(new THREE.Vector3(0, 0, 0.008))] });
				for (const r of [a, b]) act(r, "reared_idle", { for: 0.5 }); // set it down
			} else if (st.carry) {
				const [a, b] = st.rats;
				if (!rs[a] || !rs[b]) { warn("carry: missing rat"); continue; }
				touched.add(a); touched.add(b);
				const t0 = Math.max(rs[a].t, rs[b].t, start);
				for (const r of [a, b]) if (rs[r].t < t0) act(r, idleClip(r), { for: t0 - rs[r].t });
				const to = place(st.to).p;
				const cc = st.clip || (QUAD ? (hasClip("carry_quad") ? "carry_quad" : "quad_walk") : "carry_walk"); // a quadruped pair carries on all fours
				walk(a, to.clone().add(new THREE.Vector3(0, 0, 0.04)), { clip: cc, start: t0, straight: true, speed: st.speed });
				walk(b, to.clone().add(new THREE.Vector3(0, 0, -0.04)), { clip: cc, start: t0, straight: true, speed: st.speed });
				objPush(st.carry, { t0, mode: "carried", rats: [a, b] });
				const t1 = Math.max(rs[a].t, rs[b].t);
				for (const r of [a, b]) if (rs[r].t < t1) act(r, QUAD ? idleClip(r) : "carry_walk", { for: t1 - rs[r].t });
				objPush(st.carry, { t0: t1, mode: "at", p: to.clone(), yaw: 0 });
				// step out from under the load (it is set down where they stood)
				const stepOut = st.stepOut ?? 0.07;
				if (stepOut > 0) for (const [r, sgn] of [[a, 1], [b, -1]]) walk(r, rs[r].p.clone().add(new THREE.Vector3(0, 0, sgn * stepOut)), { start: t1 + 0.4 });
			} else if (st.state) {
				const R0 = st.rat ? rs[st.rat] : null;
				const t = R0 ? (lastActOf(st.rat) ? evTime(R0.lastAct, st.on || "contact", st.frac ?? 0.6) : Math.max(R0.t, start)) : start;
				(OST[st.state] ||= [{ t: 0 }]).push({ t, state: st.to });
			} else if (st.move) {
				const R0 = st.rat ? rs[st.rat] : null;
				const t0 = R0 ? (lastActOf(st.rat) ? evTime(R0.lastAct, st.on || "release", st.frac ?? 0.5) : Math.max(R0.t, start)) : start;
				const p0 = objPosAt(st.move, t0);
				const was = ivAt(st.move, t0);
				let fromHeld = was.mode === "held" ? { rat: was.rat, hand: was.hand } : null; // starts at the hand, not the rat
				// a release event may carry `at`: where the object is, in rat-local axes (x left, y up,
				// z forward), e.g. a tomato tipped out of the spider. Deterministic and exact.
				const evd = R0 && lastActOf(st.rat) ? (meta[R0.lastAct.clip]?.events || []).find((e) => e.name === (st.on || "release")) : null;
				if (evd?.at) {
					const yawE = typeof R0.lastAct.yaw === "function" ? R0.lastAct.yaw(t0) : R0.lastAct.yaw;
					p0.copy(R0.lastAct.p).add(V3(evd.at).applyAxisAngle(new THREE.Vector3(0, 1, 0), yawE));
					fromHeld = null;
				}
				const dur = st.dur || 0.5;
				if (typeof st.to === "object" && st.to.in) {
					objPush(st.move, { t0, mode: "path", p0, inTo: st.to.in, slot: st.to.slot, dur, arc: st.arc, fromHeld });
					objPush(st.move, { t0: t0 + dur, mode: "in", in: st.to.in, slot: st.to.slot });
				} else {
					const p1 = place(st.to).p.clone().add(V3(st.slot));
					objPush(st.move, { t0, mode: "path", p0, p1, dur, arc: st.arc, fromHeld });
					objPush(st.move, { t0: t0 + dur, mode: "at", p: p1, yaw: st.yaw != null ? THREE.MathUtils.degToRad(st.yaw) : place(st.to).yaw || 0, rot: st.rot });
				}
			} else if (st.wait && S) act(rat, idleClip(rat), { for: st.wait, start });
			else if (st.sync) {
				const t = Math.max(start, ...st.sync.filter((r) => rs[r]).map((r) => rs[r].t));
				for (const r of st.sync) if (rs[r]) { if (t > rs[r].t + 1e-6) act(r, idleClip(r), { for: t - rs[r].t }); touched.add(r); }
			}
		}
		RES.team = null;
		taskEnd[task.id] = Math.max(start, ...[...touched].map((r) => rs[r].t));
	};
	while (pending.length) {
		let best = -1;
		for (let i = 0; i < pending.length; i++) {
			const t = pending[i];
			if ((t.after || []).some((a) => known.has(a) && taskEnd[a] === undefined)) continue;
			if (best < 0 || startOf(t) < startOf(pending[best]) - 1e-9) best = i;
		}
		if (best < 0) { warn(`tasks with circular dependencies: ${pending.map((t) => t.id).join(", ")}`); best = 0; }
		const [task] = pending.splice(best, 1);
		ordered.push(task.id);
		runTask(task);
	}
	// loop closure: everybody walks home and idles until the cycle ends
	for (const id of ids) {
		const S = rs[id];
		if (S.t < CYCLE - 3) walk(id, place(R_[id].home || id).p, { allowInside: place(R_[id].home || id).inside });
		if (S.t < CYCLE) act(id, idleClip(id), { for: CYCLE - S.t });
	}
	const lastEnd = Math.max(0, ...Object.values(taskEnd));
	if (lastEnd > CYCLE) warn(`recipe runs ${lastEnd.toFixed(0)} s, longer than the ${CYCLE} s cycle`);
	for (const L of Object.values(OBJ)) L[L.length - 1].t1 = Infinity;

	// =================================================================================
	// evaluation
	// =================================================================================
	const segAt = (id, t) => {
		const L = SEG[id];
		let lo = 0, hi = L.length - 1;
		while (lo < hi) { const m = (lo + hi + 1) >> 1; if (L[m].t0 <= t) lo = m; else hi = m - 1; }
		return lo;
	};
	function ratPose(seg, t) {
		const p = seg.pos ? seg.pos(t) : (seg.p || seg.from).clone();
		const yaw = typeof seg.yaw === "function" ? seg.yaw(t) : seg.yaw ?? 0;
		if (seg.kind === "hop") {
			const h = seg.hop, tt = t - seg.t0;
			// §24c: eased, with a lower arc (0.6 dy + 3 cm, linear in time, moved the root 3 cm in a 1/30 s frame)
			// the airborne window widens with the hop so the root never moves > ~1.8 cm per 1/30 s frame
			const mid = (h.takeoff + h.land) / 2, dist = seg.from.distanceTo(seg.to) + Math.abs(seg.to.y - seg.from.y) * 0.6;
			const half = Math.min(0.45, Math.max((h.land - h.takeoff) / 2, (1.5 * dist) / 0.55 / 2));
			const a0 = Math.max(0.02, mid - half), a1 = Math.min((seg.t1 - seg.t0) - 0.02, mid + half);
			const u = smooth(THREE.MathUtils.clamp((tt - a0) / (a1 - a0), 0, 1));
			p.copy(seg.from).lerp(seg.to, u);
			p.y += Math.sin(Math.PI * u) * (Math.abs(seg.to.y - seg.from.y) * 0.3 + 0.015);
		}
		return { p, yaw };
	}

	// ---------- §24b plan-time fill: no rat stands static for long ----------
	// A run of static segments (idle gaps, waits, syncs, the end-of-cycle rest) longer than cfg.fill.min
	// becomes a sequence of short legible beats in place: watching the nearest busy rat (rig look-at),
	// rearing up to look, sniffing, looking around. Same spot, same facing, same posture at both ends,
	// so nothing new can clip; a rat with something in its paws only turns its head. Zero runtime cost
	// beyond the LOOK entries (looked up per frame like any other).
	const FILL = { min: 6, beat: [2.5, 4.5], ...(cfg.fill || {}) };
	const STATIC_CLIPS = new Set(["fours_idle", "idle", "reared_idle", "idle_breathe"]);
	const isStatic = (s) => s.kind === "idle" || (s.kind === "act" && STATIC_CLIPS.has(s.clip) && !s.hold);
	const yawAt = (s, t) => (typeof s.yaw === "function" ? s.yaw(t) : s.yaw ?? 0);
	const HELD = new Set(["held", "carried", "carried2", "front", "frames"]);
	const holdsDuring = (id, a, b) => Object.values(OBJ).some((L) => L.some((iv) => HELD.has(iv.mode) && (iv.rat === id || iv.rats?.includes(id)) && iv.t0 < b && (iv.t1 ?? Infinity) > a));
	const busyAt = (id, t) => { const s = SEG[id][segAt(id, t)]; return s && !isStatic(s) && !s.fill; };
	function watchTarget(id, p, yaw, t) {
		let best = null, bd = Infinity;
		for (const o of ids) {
			if (o === id || !busyAt(o, t)) continue;
			const q = ratPose(SEG[o][segAt(o, t)], t).p, dx = q.x - p.x, dz = q.z - p.z, d = Math.hypot(dx, dz);
			if (d < 0.05 || d > 1.6 || Math.abs(q.y - p.y) > 0.5) continue;
			const ang = Math.abs(Math.atan2(Math.sin(Math.atan2(dx, dz) - yaw), Math.cos(Math.atan2(dx, dz) - yaw)));
			const score = d * (ang > 1.9 ? 3 : 1 + ang * 0.3); // in front of it first
			if (score < bd) { bd = score; best = o; }
		}
		return best;
	}
	let fillCount = 0;
	if (FILL.min > 0 && QUAD) for (const id of ids) {
		const L = SEG[id], out = [];
		const R = rng(seed * 31 + id.length * 977 + id.charCodeAt(0));
		for (let i = 0; i < L.length;) {
			if (!isStatic(L[i])) { out.push(L[i++]); continue; }
			let j = i;
			while (j + 1 < L.length && isStatic(L[j + 1]) && L[j + 1].p && L[i].p && L[j + 1].p.distanceTo(L[i].p) < 1e-4) j++;
			const first = L[i], a0 = first.t0, b = L[j].t1;
			if (b - a0 <= FILL.min || !first.p) { for (let k = i; k <= j; k++) out.push(L[k]); i = j + 1; continue; }
			// keep the first half second as authored (a turn to face may be easing in), then the beats
			const a = Math.min(b, a0 + 0.5);
			out.push({ ...first, t1: a });
			const p = first.p.clone(), yaw = yawAt(first, a), P0 = postureOf(first.clip) || "fours", paws = holdsDuring(id, a, b);
			const restClip = P0 === "reared" ? "reared_idle" : "fours_idle";
			let t = a, lastWatch = true; // the authored half second reads as a watch
			const lo = FILL.beat[0], hi = FILL.beat[1], up = P0 === "fours";
			const riseLen = (meta.rear_up?.length || 0.5) + (meta.settle?.length || 0.5);
			const beat = (clip, dur, look) => {
				const t0 = t, c = hasClip(clip) ? clip : restClip;
				out.push({ t0, t1: t0 + dur, kind: "act", clip: c, once: meta[c]?.loop === false, tau: (tt) => tt - t0, p, yaw, fill: true });
				if (look) { const w = watchTarget(id, p, yaw, t0 + dur * 0.5); if (w) LOOK.push({ id, t0, t1: t0 + dur, at: lookTarget(w) }); }
				t += dur;
			};
			const move = (dur) => { // a move that starts and ends in the run's posture
				const k = R();
				const body = "look_around"; // §24c: a reared_idle beat reads as static (busy_table) // §24c: no sniff beats -- the sniff clip puts the shoulders 6 mm over the counter (upper arm 17 mm through it)
				if (up) beat("rear_up", meta.rear_up?.length || 0.5, false);
				beat(body, dur - (up ? riseLen : 0), body !== "look_around");
				if (up) beat("settle", meta.settle?.length || 0.5, false);
				lastWatch = false;
			};
			while (b - t > 0.05) {
				const r = b - t, rest = lo + R() * (hi - lo);
				if (paws) { // something in its paws: watch; a reared rat alternates a sniff so a long hold never reads as frozen
					if (lastWatch && !up && r >= 2.2 && hasClip("look_around")) { beat("look_around", Math.min(r, 2.2 * (1 + (r > 6))), true); lastWatch = false; continue; }
					beat(restClip, Math.min(r, rest), true); lastWatch = true; continue;
				}
				if (lastWatch && r >= (up ? riseLen + 1.6 : 2.2)) { move(Math.min(r, (up ? riseLen : 0) + 2.2 + R() * 2.8)); continue; }
				// watch; never leave a remainder too short for the next move
				const w = r - rest < (up ? riseLen + 1.6 : 2.2) ? r : rest;
				beat(restClip, w, true);
				lastWatch = true;
			}
			fillCount++;
			i = j + 1;
		}
		SEG[id] = out;
	}
	let userLook = null;
	const LOOK_RAT = cfg.userLookRat || (R_.reader ? "reader" : ids[0]); // who follows the hovered poster (§24a: no head-chef reader)
	const LOOK_DANCE = {};
	// ---------- dance breaks (§19) ----------
	// Master time m always advances; recipe time pauses during a break. A break is a window
	// [start, end) in master time: live ones come from enterDance/exitDance, scripted ones from
	// cfg.dance = {start, end} (deterministic ?t= shots). Inside a window each rat crossfades (DANCE_FADE)
	// from its frozen recipe pose to opts.danceDriver(id, clock); whatever it holds is set down
	// in front of it on the support below; on exit everything blends back and the recipe resumes
	// exactly where it stopped.
	const DANCE_FADE = cfg.danceFade ?? 1.0;
	const breaks = []; // {start, end, clock?}
	const danceCfg = opts.dance || cfg.dance;
	if (danceCfg && danceCfg.start != null) breaks.push({ start: danceCfg.start, end: danceCfg.end ?? Infinity, scripted: true });
	const recipeTime = (m) => { let r = m; for (const b of breaks) if (m > b.start) r -= Math.min(m, b.end) - b.start; return r; };
	const breakAt = (m) => breaks.find((b) => m >= b.start && m < b.end + DANCE_FADE) || null;
	const danceWeight = (m, b) => (b ? Math.min(smooth((m - b.start) / DANCE_FADE), 1 - smooth((m - b.end) / DANCE_FADE)) : 0);
	function danceClockAt(m, b) {
		if (b.liveClock) return b.liveClock;
		if (opts.danceClockAt) return opts.danceClockAt(m - b.start);
		return { playing: true, t: m - b.start, beat: (m - b.start) * 2, beatPhase: ((m - b.start) * 2) % 1, energy: 0.6 };
	}
	// where each rat parks its held object for the break (on the support in front of it)
	const HALF = {};
	const objHalf = (k) => { if (HALF[k] !== undefined) return HALF[k]; const o = objects[k]; if (!o?.holder) return (HALF[k] = 0.025); const bx = solidBox(o.holder); return (HALF[k] = bx.isEmpty() ? 0.025 : Math.min(0.15, Math.max(0.025, Math.max(bx.max.x - bx.min.x, bx.max.z - bx.min.z) / 2))); };
	function dropSpot(id, tFreeze, objKey = null) {
		const half = objKey ? objHalf(objKey) : 0.025; // §24c: the whole parked thing clear, not its centre point (the spider lay in the backsplash)
		// §24c: a spot on the rat's own support, clear of prop boxes, resting objects and the other rats'
		// frozen spots: in front first, then the sides, then behind (5-9 cm out)
		const s = SEG[id][segAt(id, tFreeze)];
		const pose = ratPose(s, tFreeze);
		const others = ids.filter((o) => o !== id).map((o) => ratPose(SEG[o][segAt(o, tFreeze)], tFreeze).p);
		const resting = Object.keys(objects).filter((k) => { const m = ivAt(k, tFreeze).mode; return m === "at"; }).map((k) => objPosAt(k, tFreeze));
		const boxes = blockersAt(tFreeze, pose.p.y, Math.max(0.02, half));
		const used = Object.values(dropCache).map((d) => d.p);
		for (const r of [0.06, 0.08, 0.1, 0.13, 0.16].map((x) => x + Math.max(0, half - 0.04))) for (const da of [0, 0.7, -0.7, 1.4, -1.4, 2.2, -2.2, Math.PI]) {
			const a = pose.yaw + da, q = pose.p.clone().add(new THREE.Vector3(Math.sin(a), 0, Math.cos(a)).multiplyScalar(r));
			const g = ground(q.x, q.z, pose.p.y + 0.01, 0.02);
			if (Math.abs(g - pose.p.y) > 0.012 || !onLevel(q.x, q.z, g, Math.max(0.025, half))) continue;
			if (boxes.some((b) => q.x > b[0] && q.x < b[2] && q.z > b[1] && q.z < b[3])) continue;
			if (others.some((o) => Math.hypot(o.x - q.x, o.z - q.z) < 0.07 + half * 0.6) || resting.some((o) => Math.hypot(o.x - q.x, o.z - q.z) < 0.06) || used.some((o) => Math.hypot(o.x - q.x, o.z - q.z) < 0.06)) continue;
			q.y = g;
			return { p: q, yaw: a };
		}
		const p = pose.p.clone().add(new THREE.Vector3(Math.sin(pose.yaw), 0, Math.cos(pose.yaw)).multiplyScalar(0.05));
		const g = ground(p.x, p.z, pose.p.y, 0.02);
		p.y = g > 0 ? g : pose.p.y;
		return { p, yaw: pose.yaw };
	}
	// §24c: dance-formation spots (the dance track's layout) are kept clear of what rests on the counter:
	// head, root and tail points are pushed out of resting objects, parked items and prop boxes (a tail lay
	// in bowl_1, a head in the oil dish). Circles cached per frozen recipe time.
	let dcKey = null, dcCirc = [], dcBox = [];
	function danceClear(p, yaw, tt) {
		if (dcKey !== tt) {
			dcKey = tt; dcCirc = []; dcBox = blockersAt(tt, p.y, 0.012);
			for (const k in objects) { const iv = ivAt(k, tt); if (iv.mode !== "at") continue; const f = footOf(k) || 0.03; const c = objPosAt(k, tt); dcCirc.push([c.x, c.z, f + 0.03, c.y]); }
			for (const sp of Object.values(dropCache)) dcCirc.push([sp.p.x, sp.p.z, 0.05, sp.p.y]);
		}
		const fx = Math.sin(yaw), fz = Math.cos(yaw);
		for (let it = 0; it < 3; it++) for (const off of [0.06, 0, -0.11]) {
			const qx = p.x + fx * off, qz = p.z + fz * off;
			for (const [cx, cz, r, cy] of dcCirc) {
				if (Math.abs(cy - p.y) > 0.08) continue;
				const dx = qx - cx, dz = qz - cz, dd = Math.hypot(dx, dz);
				if (dd < r) { const k = (r - dd) / (dd || 1e-4); p.x += dx * k; p.z += dz * k; }
			}
			for (const b of dcBox) if (qx > b[0] && qx < b[2] && qz > b[1] && qz < b[3]) {
				const m = [[b[0] - qx, 0], [b[2] - qx, 0], [0, b[1] - qz], [0, b[3] - qz]].sort((u, v) => Math.hypot(...u) - Math.hypot(...v))[0];
				p.x += m[0]; p.z += m[1];
			}
		}
	}
	const LASTC = {}; // per-rat eased correction on the unbaked path (cleared by setTime)
	const DANCE_ROOM = {};
	let curBreak = null, curW = 0;
	const tmpA = new THREE.Vector3(), tmpB = new THREE.Vector3(), _m = new THREE.Matrix4();
	// personal space. Walkers yield most, standing rats a little, pinned rats (roster `pinned`, e.g.
	// the chef on the crate) never. Mobility blends across segment changes, so a rat that stops
	// next to a neighbour eases aside instead of popping. Stateless: a pure function of the
	// positions at t, so setTime stays deterministic.
	const MOB = { walk: 1, hop: 0, idle: 0.35, act: 0.35 };
	function mobility(id, t) {
		if (R_[id].pinned) return 0;
		const L = SEG[id], i = segAt(id, t), s = L[i];
		const m = MOB[s.kind] ?? 0.35;
		if (i === 0) return m;
		const u = smooth((t - s.t0) / 0.5);
		return u >= 1 ? m : (MOB[L[i - 1].kind] ?? 0.35) * (1 - u) + m * u;
	}
	// §24c: rats are capsules along their heading (body nose->hips), not discs: two rats side by side at the
	// disc gap still met head to hip (QA rat x rat 12-29 mm). Each body: the root +-CAP_HALF along the
	// heading, radius CAP_R; pushed apart along the closest points of the two segments
	const CAP_HALF = cfg.capHalf ?? 0.05, CAP_FWD = cfg.capFwd ?? 0.008, CAP_SEP = cfg.capSep ?? 0.058;
	function closestSeg(px, pz, qx, qz, rx, rz, sx, sz, out) { // closest points of segments pq and rs (Ericson 5.1.9)
		const ux = qx - px, uz = qz - pz, vx = sx - rx, vz = sz - rz, wx = px - rx, wz = pz - rz;
		const a = ux * ux + uz * uz, e = vx * vx + vz * vz, f = vx * wx + vz * wz, cl = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
		let S = 0, T = 0;
		if (a > 1e-12 || e > 1e-12) {
			if (a <= 1e-12) T = cl(f / e);
			else {
				const c = ux * wx + uz * wz;
				if (e <= 1e-12) S = cl(-c / a);
				else {
					const b = ux * vx + uz * vz, den = a * e - b * b;
					S = den > 1e-12 ? cl((b * f - c * e) / den) : 0;
					T = (b * S + f) / e;
					if (T < 0) { T = 0; S = cl(-c / a); } else if (T > 1) { T = 1; S = cl((b - c) / a); }
				}
			}
		}
		out[0] = px + S * ux; out[1] = pz + S * uz; out[2] = rx + T * vx; out[3] = rz + T * vz;
		return out;
	}
	const _cs = [0, 0, 0, 0];
	function separate(t) {
		const P = ids.map((id) => ratObjects[id].position), M = ids.map((id) => mobility(id, t));
		const F = ids.map((id) => { const y = ratObjects[id].rotation.y; return [Math.sin(y), Math.cos(y)]; });
		const G = ids.map((id) => /^(give|take)/.test(SEG[id][segAt(id, t)]?.clip || "")); // a paw-to-paw hand-over is meant to meet
		const push = ids.map(() => new THREE.Vector3());
		for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
			const mi = M[i], mj = M[j];
			if (mi + mj < 1e-4) continue;
			const a = P[i], b = P[j];
			if (Math.abs(a.y - b.y) > 0.03) continue;
			if (Math.abs(a.x - b.x) > 0.2 || Math.abs(a.z - b.z) > 0.2) continue;
			if (G[i] && G[j]) continue;
			const fa = F[i], fb = F[j], ca = a.x + fa[0] * CAP_FWD, za = a.z + fa[1] * CAP_FWD, cb = b.x + fb[0] * CAP_FWD, zb = b.z + fb[1] * CAP_FWD;
			closestSeg(ca - fa[0] * CAP_HALF, za - fa[1] * CAP_HALF, ca + fa[0] * CAP_HALF, za + fa[1] * CAP_HALF, cb - fb[0] * CAP_HALF, zb - fb[1] * CAP_HALF, cb + fb[0] * CAP_HALF, zb + fb[1] * CAP_HALF, _cs);
			let dx = _cs[0] - _cs[2], dz = _cs[1] - _cs[3], d = Math.hypot(dx, dz);
			if (d >= CAP_SEP) continue;
			if (d < 1e-5) { dx = a.x - b.x; dz = a.z - b.z; d = Math.hypot(dx, dz); if (d < 1e-5) { const k = (i * 7 + j * 13) % 360 * Math.PI / 180; dx = Math.cos(k); dz = Math.sin(k); } d = 1e-5; }
			const k = CAP_SEP - d, L = Math.hypot(dx, dz), nx = dx / L, nz = dz / L;
			const wi = mi / (mi + mj), wj = mj / (mi + mj);
			push[i].x += nx * k * wi; push[i].z += nz * k * wi;
			push[j].x -= nx * k * wj; push[j].z -= nz * k * wj;
		}
		for (let i = 0; i < ids.length; i++) P[i].add(push[i]);
	}
	// §23a: a rat's root never ends up inside what it stands near. Static supports: never below the
	// height grid. Resting objects (board, towel, tomato, mug ...): a broad flat one under the root is
	// stood on; a small one is stepped out of. Stateless (a function of the poses at t); hops skipped.
	const _rc = Object.assign(new THREE.Raycaster(), { firstHitOnly: true }), _dn = new THREE.Vector3(0, -1, 0), _o = new THREE.Vector3(), _sb = new THREE.Box3();
	let ratRoots = null, settleCache = null, GRATES = null;
	// §24c generic contact resolver (bake + unbaked runtime; the bake rate-limits the result, so nothing pops):
	// each rat is a few spheres off its root by posture (head, chest, belly, hips). Every sphere is tested
	// against the BVH of every rendered solid mesh (statics and resting objects) near it; a penetration pushes
	// the root out horizontally (summed per rat, capped). Small food/tools are skipped while the rat works
	// (an act): scoring, cutting and picking are meant to touch them. Bowls, plates, pots, furniture always count
	const SPH = {
		fours: [[0.068, 0.034, 0.017], [0.03, 0.034, 0.021], [-0.008, 0.034, 0.023], [-0.045, 0.034, 0.021]],
		reared: [[0.024, 0.104, 0.017], [0.012, 0.07, 0.021], [-0.02, 0.036, 0.023]],
	};
	const _c = new THREE.Vector3(), _lc = new THREE.Vector3(), _im = new THREE.Matrix4(), _tri = new THREE.Triangle(), _n = new THREE.Vector3(), _cp = { point: new THREE.Vector3(), distance: 0, faceIndex: 0 };
	const _va = new THREE.Vector3(), _vb = new THREE.Vector3(), _vc = new THREE.Vector3(), _bxR = new THREE.Box3();
	let resolveBoxes = null;
	// §24c touch-up layer (content/scene/touchups.json): small eased per-entity corrections applied AFTER the bake, as a
	// pure function of cycle time (so seeks, needle drops and pokes see the same thing), never changing the schedule.
	// Entry: {rat|obj, t0, t1, dpos:[x,y,z], dyaw (deg), lift (m)}; eased in/out over `ease` (default 0.3 s) outside [t0, t1]
	let TOUCH = [];
	if (typeof fetch !== "undefined" && opts.touchups !== false) { try { const r = await fetch(opts.touchupsUrl || "/content/scene/touchups.json"); if (r.ok) { const j = await r.json(); TOUCH = Array.isArray(j) ? j : j.entries || []; } } catch {} }
	const tuW = (e, tt) => { const r = e.ease ?? 0.3; if (tt < e.t0 - r || tt > e.t1 + r) return 0; return Math.min(smooth((tt - (e.t0 - r)) / r), smooth((e.t1 + r - tt) / r)); };
	function applyRatTouchups(tt) {
		for (const e of TOUCH) {
			if (!e.rat || !ratObjects[e.rat]) continue;
			const w = tuW(e, tt);
			if (w <= 0) continue;
			const o = ratObjects[e.rat], d = e.dpos || [0, 0, 0];
			o.position.x += d[0] * w; o.position.y += (d[1] + (e.lift || 0)) * w; o.position.z += d[2] * w;
			if (e.dyaw) o.rotation.y += THREE.MathUtils.degToRad(e.dyaw) * w;
		}
	}
	function applyObjTouchups(tt) {
		for (const e of TOUCH) {
			if (!e.obj || !objects[e.obj]?.holder) continue;
			const w = tuW(e, tt);
			if (w <= 0) continue;
			const h = objects[e.obj].holder, d = e.dpos || [0, 0, 0];
			h.position.x += d[0] * w; h.position.y += (d[1] + (e.lift || 0)) * w; h.position.z += d[2] * w;
			if (e.dyaw) h.rotation.y += THREE.MathUtils.degToRad(e.dyaw) * w;
			h.updateMatrixWorld(true);
		}
	}
	const LIVEP = {}, _zero3 = new THREE.Vector3();
	const RESOLVE = typeof location !== "undefined" && /[?&]resolve=1(&|$)/.test(location.search); // the bake's sampling page only: too heavy per frame live
	const BONE_SPH = [["head", 0.018], ["nose", 0.012], ["neck", 0.017], ["chest", 0.022], ["spine_02", 0.022], ["spine_01", 0.023], ["hips", 0.022], ["thighL", 0.018], ["thighR", 0.018], [["thighL", "shinL"], 0.016], [["thighR", "shinR"], 0.016], ["shinL", 0.012], ["shinR", 0.012], ["upper_armL", 0.012], ["upper_armR", 0.012], ["forearmL", 0.01], ["forearmR", 0.01], ["ear_01L", 0.011], ["ear_01R", 0.011], ["ear_02L", 0.009], ["ear_02R", 0.009], ["tail_01", 0.011], ["tail_02", 0.01], ["tail_03", 0.009], [["spine_01", "hips"], 0.023], [["neck", "head"], 0.017]]; // §24c: joints + limb/neck midpoints (joint-only spheres saw a 38 mm thigh-in-bowl as 4 mm)
	function triNormal(g, fi, out) {
		const ix = g.index, P = g.attributes.position;
		const i0 = ix ? ix.getX(fi * 3) : fi * 3, i1 = ix ? ix.getX(fi * 3 + 1) : fi * 3 + 1, i2 = ix ? ix.getX(fi * 3 + 2) : fi * 3 + 2;
		_tri.set(_va.fromBufferAttribute(P, i0), _vb.fromBufferAttribute(P, i1), _vc.fromBufferAttribute(P, i2));
		return _tri.getNormal(out);
	}
	function resolveContacts(t, only = null, staticOnly = false) {
		if (cfg.resolve === false || !settleCache) return;
		const { targets, owner } = settleCache;
		if (!resolveBoxes || resolveBoxes.t !== settleCache.t) {
			resolveBoxes = { t: settleCache.t, list: targets.filter((n) => n.geometry?.boundsTree).map((n) => { n.updateWorldMatrix(true, false); if (!n.geometry.boundingBox) n.geometry.computeBoundingBox(); const b = n.geometry.boundingBox.clone().applyMatrix4(n.matrixWorld); return { n, b, k: owner.get(n) || null, s: n.matrixWorld.getMaxScaleOnAxis() }; }) };
		}
		for (const e of resolveBoxes.list) if (e.k) { e.n.updateWorldMatrix(true, false); e.b.copy(e.n.geometry.boundingBox).applyMatrix4(e.n.matrixWorld); }
		const maxPush = cfg.resolveMax ?? 0.05;
		const WS = {};
		for (const id of ids) {
			if (R_[id].pinned || (only && !only.has(id))) continue;
			const s = SEG[id][segAt(id, t)];
			if (!s || s.kind === "hop") continue;
			if (s.kind === "idle" && place(R_[id].home || id).inside) continue;
			const o = ratObjects[id], P = o.position, sc = o.scale.y || 1, yaw = o.rotation.y, fx = Math.sin(yaw), fz = Math.cos(yaw);
			let sph = SPH[QUAD && postureOf(s.clip) === "fours" ? "fours" : "reared"], world = null;
			if (rigs[id]?.poseOnly && cfg.resolveBones !== false) { // the real clip pose: spheres on the bones
				o.updateMatrixWorld(true); rigs[id].poseOnly();
				world = [];
				for (const [bn, r] of BONE_SPH) {
					if (Array.isArray(bn)) { const b0 = rigs[id].bone(bn[0]), b1 = rigs[id].bone(bn[1]); if (b0 && b1) world.push([b0.getWorldPosition(new THREE.Vector3()).lerp(b1.getWorldPosition(new THREE.Vector3()), 0.5), r]); }
					else { const b = rigs[id].bone(bn); if (b) world.push([b.getWorldPosition(new THREE.Vector3()), r]); }
				}
				if (!world.length) world = null;
			}
			if (world) WS[id] = world;
			_bxR.min.set(P.x - 0.13, P.y, P.z - 0.13); _bxR.max.set(P.x + 0.13, P.y + 0.15, P.z + 0.13);
			const near = resolveBoxes.list.filter((e) => e.b.intersectsBox(_bxR) && !(e.k && s.kind === "act" && !footOf(e.k)));
			if (!near.length) continue;
			let px = 0, pz = 0;
			const list = world || sph.map(([f, u, r0]) => [new THREE.Vector3(P.x + fx * f * sc, P.y + u * sc, P.z + fz * f * sc), r0]);
			for (const [cw, r0] of list) {
				const r = r0 * sc;
				_c.copy(cw);
				for (const e of near) {
					if (_c.x < e.b.min.x - r || _c.x > e.b.max.x + r || _c.y < e.b.min.y - r || _c.y > e.b.max.y + r || _c.z < e.b.min.z - r || _c.z > e.b.max.z + r) continue;
					_im.copy(e.n.matrixWorld).invert();
					_lc.copy(_c).applyMatrix4(_im);
					const hit = e.n.geometry.boundsTree.closestPointToPoint(_lc, _cp, 0, r / e.s);
					if (!hit) continue;
					triNormal(e.n.geometry, hit.faceIndex, _n);
					const dx = _lc.x - hit.point.x, dy = _lc.y - hit.point.y, dz = _lc.z - hit.point.z;
					const inside = dx * _n.x + dy * _n.y + dz * _n.z < 0;
					const d = hit.distance * e.s, depth = inside ? r + d : r - d;
					if (depth <= 0.001) continue;
					_vb.copy(_n).transformDirection(e.n.matrixWorld);
					if (_vb.y > 0.7 && !inside && _vc.copy(hit.point).applyMatrix4(e.n.matrixWorld).y < P.y + 0.012) continue; // the support under it (counter, stand top, at its feet): settle's job, never a sideways shove; a bowl's rim or floor higher up is a contact
					// push direction (world, horizontal): away from the closest point, or the outward normal when inside
					_va.set(inside ? _n.x : dx, inside ? _n.y : dy, inside ? _n.z : dz).transformDirection(e.n.matrixWorld);
					let hx = _va.x, hz = _va.z, hl = Math.hypot(hx, hz);
					if (hl < 0.2) { hx = _c.x - (e.b.min.x + e.b.max.x) / 2; hz = _c.z - (e.b.min.z + e.b.max.z) / 2; hl = Math.hypot(hx, hz); if (hl < 1e-6) continue; } // a lid or a rim over the sphere: out the short way from the thing's middle
					px += (hx / hl) * depth; pz += (hz / hl) * depth;
				}
			}
			const L = Math.hypot(px, pz);
			if (L < 1e-4) continue;
			const k = Math.min(1, maxPush / L);
			// stay on the rat's own level: a push over a hole or an edge (the sink, the counter front) is shortened or dropped
			for (const f of [1, 0.5, 0.25]) {
				const nx = P.x + px * k * f, nz = P.z + pz * k * f;
				if (onLevel(nx, nz, P.y) && Math.abs(ground(nx, nz, P.y + 0.02, 0.03) - P.y) < 0.02) { P.x = nx; P.z = nz; break; }
			}
		}
		// rat x rat on the bone spheres (the capsule pass is coarser): pairs split the push by mobility
		if (cfg.resolveRats === false || staticOnly) return;
		const rid = Object.keys(WS);
		for (let i = 0; i < rid.length; i++) for (let j = i + 1; j < rid.length; j++) {
			const A = rid[i], B = rid[j], pa = ratObjects[A].position, pb = ratObjects[B].position;
			if (Math.abs(pa.x - pb.x) > 0.3 || Math.abs(pa.z - pb.z) > 0.3 || Math.abs(pa.y - pb.y) > 0.12) continue;
			const ga = /^(give|take)/.test(SEG[A][segAt(A, t)]?.clip || ""), gb = /^(give|take)/.test(SEG[B][segAt(B, t)]?.clip || "");
			if (ga && gb) continue;
			const ma = mobility(A, t), mb = mobility(B, t);
			if (ma + mb < 1e-4) continue;
			let px = 0, pz = 0;
			for (const [ca, ra] of WS[A]) for (const [cb, rb] of WS[B]) {
				const dx = ca.x - cb.x, dy = ca.y - cb.y, dz = ca.z - cb.z, d = Math.hypot(dx, dy, dz), need = ra + rb + 0.002;
				if (d >= need) continue;
				let hx = dx, hz = dz, hl = Math.hypot(hx, hz);
				if (hl < 1e-4) { hx = pa.x - pb.x; hz = pa.z - pb.z; hl = Math.hypot(hx, hz) || 1; }
				px += (hx / hl) * (need - d); pz += (hz / hl) * (need - d);
			}
			const L = Math.hypot(px, pz);
			if (L < 1e-4) continue;
			const k = Math.min(1, maxPush / L), wa = ma / (ma + mb), wb = mb / (ma + mb);
			for (const [P, w, sg] of [[pa, wa, 1], [pb, wb, -1]]) {
				if (w <= 0) continue;
				const nx = P.x + sg * px * k * w, nz = P.z + sg * pz * k * w;
				if (onLevel(nx, nz, P.y)) { P.x = nx; P.z = nz; }
			}
		}
	}
	function buildSettleCache(t) {
		ratRoots ||= new Set(Object.values(ratObjects));
		if (!settleCache || t < settleCache.t || t - settleCache.t > 0.25) {
			const holderOf = new Map();
			for (const k in objects) if (objects[k].holder) holderOf.set(objects[k].holder, k);
			const targets = [], owner = new Map();
			const walk = (n, k) => {
				if (n.visible === false || ratRoots.has(n) || FX_RE.test(n.name)) return;
				if (holderOf.has(n)) { k = holderOf.get(n); const mode = ivAt(k, t).mode; if (mode !== "at" && mode !== "in") return; }
				if (n.isMesh && !n.isSkinnedMesh && !(n.material?.transparent && n.material?.depthWrite === false)) { targets.push(n); if (k) owner.set(n, k); }
				for (const c of n.children) walk(c, k);
			};
			walk(scene, null);
			// BVH per target geometry (built once, kept on the geometry) when the page installed three-mesh-bvh
			for (const n of targets) { const g = n.geometry; if (g && !g.boundsTree && g.computeBoundsTree && !n.morphTargetInfluences) g.computeBoundsTree(); }
			settleCache = { t, targets, owner };
		}
	}
	function settleSupports(t) {
		// targets: every visible solid mesh that is not a rat (the scene's real geometry, as checks see it);
		// owner: the object (if any) whose holder it hangs under -- held/carried objects are skipped
		ratRoots ||= new Set(Object.values(ratObjects));
		placeObjects(t); // resting objects where they are at t (raycasts read matrixWorld)
		for (const k in objects) objects[k].holder?.updateMatrixWorld(true);
		buildSettleCache(t);
		const { targets, owner } = settleCache;
		// §24c: a burner grate is a support at its bar tops (rays and the 2 cm grid fall between the bars:
		// the blancher scooping on the back-left burner sank to the pan with only its head above the bars)
		GRATES ||= obstacles.filter((o) => /burner_grate/.test(o.name)).map((o) => ({ x0: o.anchor.x + o.min.x, x1: o.anchor.x + o.max.x, z0: o.anchor.z + o.min.z, z1: o.anchor.z + o.max.z, top: o.anchor.y + o.max.y }));
		for (const id of ids) {
			const s = SEG[id][segAt(id, t)];
			if (s.kind === "hop") continue;
			const P = ratObjects[id].position;
			const gr = GRATES.find((q) => P.x > q.x0 && P.x < q.x1 && P.z > q.z0 && P.z < q.z1 && Math.abs(q.top - P.y) < 0.03);
			if (gr) { P.y = gr.top; continue; }
			const g = ground(P.x, P.z, P.y + 0.045, 0);
			if (g > P.y + 0.004 && g < P.y + 0.045) P.y = g; // §24c: up to 4.5 cm (the 3.8 cm cutting board: rats stood inside it)
			if (s.kind === "idle" && place(R_[id].home || id).inside) continue; // tucked in on purpose (napper)
			if (!targets.length) continue;
			for (let pass = 0; pass < 3; pass++) {
				_rc.set(_o.set(P.x, P.y + 0.06, P.z), _dn);
				_rc.far = 0.1;
				const hit = _rc.intersectObjects(targets, false)[0];
				if (!hit || hit.point.y <= P.y + 0.006) break;
				const k = owner.get(hit.object);
				if (!k && hit.point.y - P.y < 0.045) { P.y = hit.point.y; break; } // static ledge: step on (deck lip, the cutting board)
				if (k) solidBox(objects[k].holder, _sb);
				else { _sb.setFromObject(hit.object); if (Math.max(_sb.max.x - _sb.min.x, _sb.max.z - _sb.min.z) > 0.4) break; } // small static clutter (the basil pot): step out; big furniture: leave
				const w = _sb.max.x - _sb.min.x, d = _sb.max.z - _sb.min.z;
				if (k && Math.min(w, d) >= 0.1 && _sb.max.y - _sb.min.y < 0.045 && hit.point.y - P.y < 0.05) { P.y = hit.point.y; break; } // flat & broad (board, towel): step on
				// small thing: step out of its footprint the short way
				const m = RAT_R * 0.6;
				const opts2 = [[_sb.min.x - m - P.x, 0], [_sb.max.x + m - P.x, 0], [0, _sb.min.z - m - P.z], [0, _sb.max.z + m - P.z]];
				opts2.sort((a, b) => Math.hypot(...a) - Math.hypot(...b));
				const mv = opts2.find(([dx, dz]) => onLevel(P.x + dx, P.z + dz, P.y)) || opts2[0];
				P.x += mv[0]; P.z += mv[1];
			}
			// §24c: the height grid can hold levels nothing renders (a thin lip, an underside, a piece the lean
			// kitchen does not have): if the real geometry right under the root is lower, step down onto it
			// (stand tops excepted: the slatted crate and open tins let a ray through)
			if (!surfaces.some((sf) => /^stand_/.test(sf.name || "") && Math.abs((sf.top ?? 0) - P.y) < 0.02 && P.x > sf.x[0] && P.x < sf.x[1] && P.z > sf.z[0] && P.z < sf.z[1])) {
				_rc.set(_o.set(P.x, P.y + 0.015, P.z), _dn);
				_rc.far = 0.2;
				const dn = _rc.intersectObjects(targets, false)[0];
				if (dn && dn.point.y < P.y - 0.025 && P.y - dn.point.y < 0.16) P.y = dn.point.y;
			}
			// over an edge with nothing underfoot (root past the range deck's lip): the nearest footing
			if (!onLevel(P.x, P.z, P.y)) {
				_rc.set(_o.set(P.x, P.y + 0.012, P.z), _dn);
				_rc.far = 0.03;
				const under = _rc.intersectObjects(targets, false)[0];
				if (under && owner.get(under.object)) continue; // standing on a resting object
				if (under && under.point.y > P.y - 0.015 && !solidAbove(P.x, P.z, P.y + 0.02, P.y + 0.09)) continue;
				const below = ground(P.x, P.z, P.y + 0.01, 0);
				if (below > 0 && P.y - below < (s.kind === "walk" ? 0.16 : 0.08) && onLevel(P.x, P.z, below)) { P.y = below; continue; } // what is really underfoot (§24c: a walk planned at a deck's height over the counter steps down, baked and eased, instead of being shoved back sideways)
				let best = null;
				for (let r = 0.008; r <= 0.12 && !best; r += 0.008) for (let k = 0; k < 12; k++) {
					const a = (k / 12) * Math.PI * 2, x = P.x + Math.cos(a) * r, z = P.z + Math.sin(a) * r;
					if (onLevel(x, z, P.y)) { best = [x, z]; break; }
				}
				if (best) { P.x = best[0]; P.z = best[1]; }
				else { const g2 = ground(P.x, P.z, P.y + 0.01, 0); if (g2 > 0 && P.y - g2 < 0.08) P.y = g2; } // no footing nearby: down onto what is there
			}
		}
	}
	function evaluate(m, dt, secondary, warm = false) {
		const t = recipeTime(m);
		const tt = ((t % CYCLE) + CYCLE) % CYCLE;
		const brk = breakAt(m), dw = danceWeight(m, brk), clock = brk ? danceClockAt(m, brk) : null;
		curBreak = brk; curW = dw;
		for (const id of ids) {
			const L = SEG[id];
			const i = segAt(id, tt);
			const s = L[i];
			const list = [{ name: s.clip, time: s.tau ? s.tau(tt) : tt - s.t0, weight: 1 }];
			const w = FADE > 0 && i > 0 ? smooth((tt - s.t0) / FADE) : 1;
			if (w < 1) {
				const p = L[i - 1];
				if (p.clip !== s.clip) { list[0].weight = w; list.push({ name: p.clip, time: p.tau ? p.tau(tt) : tt - p.t0, weight: 1 - w }); }
			}
			const pose = ratPose(s, tt);
			if (BAKE) BAKE.add(id, tt, pose.p);
			else poseP[id] = pose.p;
			let planting = s.kind !== "hop";
			rigs[id].setFace(null);
			if (dw > 0 && opts.danceDriver) {
				// driver -> [{name|clip, time, weight}] or {layers, root:{x,y,z,yaw}, look, face, feet}
				const d = opts.danceDriver(id, clock);
				let layers = Array.isArray(d) ? d : d?.layers;
				// §24c: a rat with no room at its frozen spot sways in its idle instead of the full dance (seated at
				// the meal, dancing put shoulders and heads into neighbours and bowls)
				if (layers && !(DANCE_ROOM[id + "@" + brk.start] ??= roomAt(id, ((recipeTime(brk.start) % CYCLE) + CYCLE) % CYCLE, 0.14, 0.1))) layers = [{ name: rigs[id].has?.("dance_rear_sway") ? "dance_rear_sway" : postureOf(s.clip) === "reared" && hasClip("reared_idle") ? "reared_idle" : "fours_idle", time: m - brk.start, weight: 1 }]; // in place, upright: the smallest footprint that still dances
				if (layers) {
					for (const l of list) l.weight *= 1 - dw;
					for (const l of layers) list.push({ name: l.name || l.clip, time: l.time, weight: (l.weight ?? 1) * dw });
				}
				if (d && !Array.isArray(d)) {
					// §24c zero-defect: the break is danced IN PLACE at the frozen recipe spot (validated by the plan and
					// the bake) with the recipe facing; formation travel put rats into bowls, plates and the sink. A rat
					// caught mid-hop finishes it (lands) first. cfg.danceTravel = true restores the formation roots.
					if (d.root && cfg.danceTravel) { tmpA.set(d.root.x, d.root.y, d.root.z); danceClear(tmpA, d.root.yaw ?? pose.yaw, ((recipeTime(brk.start) % CYCLE) + CYCLE) % CYCLE); pose.p.lerp(tmpA, dw); pose.yaw = lerpAngle(pose.yaw, d.root.yaw ?? pose.yaw, dw); }
					else if (s.kind === "hop" && s.to && s === L[segAt(id, ((recipeTime(brk.start) % CYCLE) + CYCLE) % CYCLE)]) pose.p.lerp(s.to, dw); // §24c: only the hop the break froze (one starting during the exit fade jumped 10 cm to its landing)
					if (d.face) rigs[id].setFace(d.face, dw);
					if (d.feet && dw > 0.5) planting = d.feet.L !== false || d.feet.R !== false;
					if (d.look && dw > 0.5) LOOK_DANCE[id] = tmpB.fromArray(d.look).clone(); else delete LOOK_DANCE[id];
				}
			} else {
				delete LOOK_DANCE[id];
				if (dw > 0) { for (const l of list) l.weight *= 1 - dw; list.push({ name: hasClip("idle_breathe") ? "idle_breathe" : "idle", time: m - brk.start, weight: dw }); } // no dance engine: a living hold
			}
			const rx = REACT[id];
			if (rx) {
				const u = m - rx.t0;
				if (u > rx.dur) delete REACT[id];
				else if (u >= 0) {
					const w = Math.min(smooth(u / REACT_FADE), 1 - smooth((u - rx.dur + REACT_FADE) / REACT_FADE)) * (1 - dw);
					// in place, root untouched; the clip only when the paws are free and no crew/walk/hop needs the body
					if (rx.clip && w > 0 && reactSafe(id, s, tt)) { for (const l of list) l.weight *= 1 - w; list.push({ name: rx.clip, time: u, weight: w }); }
					if (rx.face) rigs[id].setFace(rx.face, w);
				}
			}
			rigs[id].setClips(list);
			ratObjects[id].position.copy(pose.p);
			ratObjects[id].rotation.set(0, pose.yaw, 0);
			rigs[id].setPlanting(planting);
			rigs[id].lookAt(null);
		}
		if (!BAKE) { // §25d: a baked cycle already holds these (no per-frame raycasts)
			if (dw < 0.999) separate(tt);
			if (!warm) { settleSupports(tt); if (RESOLVE) { resolveContacts(tt); resolveContacts(tt); resolveContacts(tt, null, true); settleSupports(tt); } } // offline only (tools/bake_cycle.mjs sets ?resolve=1): two resolve passes converge, then re-seat
			// unbaked (a partial roster, ?bake=0, a stale bake): ease the passes' corrections at the bake's
			// 0.25 m/s, so a support shove is never a jump (test_dance_edges with 8 rats saw 3.5 cm in a frame)
			if (!warm && dt > 0) for (const id of ids) {
				const P = ratObjects[id].position, b = poseP[id];
				if (!b) continue;
				const c = tmpA.copy(P).sub(b), L = LASTC[id] ||= c.clone(), lim = 0.25 * dt;
				for (const k of ["x", "y", "z"]) c[k] = Math.max(L[k] - lim, Math.min(L[k] + lim, c[k]));
				L.copy(c); P.copy(b).add(c);
			}
		}
		// §24c live contact resolve for the states no bake covers: the dance break (in place, dance clips) and poke
		// reactions. The same bone-sphere resolver, on the rats that dance or react only, weighted by the blend
		// and eased per rat (<= 6 mm per frame), so the dance edges never jump
		if (cfg.liveResolve === true && !warm && dt > 0) { // off by default: with seeks (needle drops, the audit) the eased offset lagged and scenario contacts rose 41 -> 59
			const only = new Set();
			for (const id of ids) { const rx = REACT[id]; if (dw > 0.001 || (rx && m >= rx.t0 && m - rx.t0 < rx.dur)) only.add(id); }
			const want = {};
			if (only.size) {
				const before = {};
				for (const id of ids) before[id] = ratObjects[id].position.clone();
				buildSettleCache(tt);
				resolveContacts(tt, only);
				for (const id of ids) { const P = ratObjects[id].position; if (only.has(id)) { const rx = REACT[id]; const w = Math.max(dw, rx ? 1 : 0); want[id] = P.clone().sub(before[id]).multiplyScalar(Math.min(1, w)).setY(0); } P.copy(before[id]); }
			}
			for (const id of ids) {
				const L = LIVEP[id] ||= new THREE.Vector3(), w = want[id] || _zero3, lim = 0.006;
				if (L.lengthSq() < 1e-10 && !want[id]) continue;
				L.x += Math.max(-lim, Math.min(lim, w.x - L.x)); L.z += Math.max(-lim, Math.min(lim, w.z - L.z));
				ratObjects[id].position.add(L);
			}
		}
		if (TOUCH.length) applyRatTouchups(tt);
		for (const l of LOOK) if (tt >= l.t0 && tt < l.t1 && rigs[l.id]) rigs[l.id].lookAt(l.at());
		for (const id in LOOK_DANCE) rigs[id]?.lookAt(LOOK_DANCE[id]);
		applyPointerLooks(tt);
		for (const id in REACT) { const rx = REACT[id]; if (rx.look && m >= rx.t0 && m - rx.t0 < rx.dur - 0.2) rigs[id]?.lookAt(typeof rx.look === "function" ? rx.look() : rx.look); }
		if (userLook && rigs[LOOK_RAT]) rigs[LOOK_RAT].lookAt(userLook);
		for (const id of ids) rigs[id].mixer.update(0);
		for (const id of ids) ratObjects[id].updateMatrixWorld(true);
		const crewNow = CREW.filter((c) => tt >= c.t0 - 0.3 && tt < c.t1 + 0.3);
		if (crewNow.length) placeObjects(tt); // tools first, so partner paws can land on them
		for (const id of ids) { rigs[id].setHandTarget("L", null); rigs[id].setHandTarget("R", null); }
		for (const c of crewNow) {
			const o = objects[c.tool], rig = rigs[c.rat];
			if (!o || !rig) continue;
			const w = Math.min(smooth((tt - (c.t0 - 0.3)) / 0.3), 1 - smooth((tt - c.t1) / 0.3));
			if (c.paws) { rig.setHandTarget("L", tmpA.copy(c.paws[0]).applyMatrix4(o.holder.matrixWorld), w); rig.setHandTarget("R", tmpA.copy(c.paws[1]).applyMatrix4(o.holder.matrixWorld), w); continue; }
			const g = gripLocal(o.type, c.grip, o);
			for (const [hs, dx] of [["L", -0.007], ["R", 0.007]]) rig.setHandTarget(hs, tmpA.set(g.x + dx, g.y, g.z).applyMatrix4(o.holder.matrixWorld), w); // both paws together
		}
		if (secondary && !opts.noSecondary) for (const id of ids) rigs[id].update(dt);
		placeObjects(tt);
		if (TOUCH.length) applyObjTouchups(tt);
		if (DRIVES.length) applyDrives(tt);
		if (ropes.length) updateRopes(tt);
	}
	// ---------- environment drives + ropes ----------
	const driveBase = {};
	function sampleCurve(c, t) {
		if (!c) return 0;
		if (typeof c === "number") return c;
		const pts = Array.isArray(c) ? c : (c.t || []).map((x, i) => [x, c.v[i]]);
		if (!pts.length) return 0;
		if (t <= pts[0][0]) return pts[0][1];
		for (let i = 1; i < pts.length; i++) if (t <= pts[i][0]) { const [t0, v0] = pts[i - 1], [t1, v1] = pts[i]; return v0 + (v1 - v0) * smooth((t - t0) / Math.max(1e-6, t1 - t0)); }
		return pts[pts.length - 1][1];
	}
	function applyDrives(t) {
		const latest = {};
		for (const d of DRIVES) if (d.t0 <= t && (!latest[d.node] || d.t0 > latest[d.node].t0)) latest[d.node] = d;
		for (const name of new Set(DRIVES.map((d) => d.node))) {
			const n = findNode(name);
			if (!n) { warn(`drive: node ${name} not found`); continue; }
			driveBase[name] ||= n.rotation.clone();
			const d = latest[name];
			const v = d ? (d.value ?? sampleCurve(meta[d.clip]?.[d.key], t - d.t0)) * d.scale : 0;
			n.rotation.copy(driveBase[name]);
			n.rotation[d?.axis || "y"] += v;
		}
	}
	// cfg.ropes: [{id, anchor: {node|obj|place, socket?}, over?: place, rats: [...], clips?: [...], slack?: 0.06}]
	// twine from the anchor over an edge to the pullers' paws (in order), trailing slack behind the last
	const ropes = (cfg.ropes || []).map((r) => {
		const geo = new THREE.BufferGeometry();
		geo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(3 * 40), 3));
		const line = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: r.color || "#d8c9a3" }));
		line.frustumCulled = false; line.visible = false; line.name = "rope_" + r.id;
		scene.add(line);
		return { ...r, line };
	});
	function ropeAnchor(a) {
		if (!a) return null;
		if (a.obj && objects[a.obj]) { const h = objects[a.obj].holder; const sk = a.socket && findSocket(h, a.socket); return (sk || h).getWorldPosition(new THREE.Vector3()); }
		if (a.node) { const n = findNode(a.node); return n ? n.getWorldPosition(new THREE.Vector3()) : null; }
		if (a.place) return place(a.place).p.clone();
		return null;
	}
	function updateRopes(t) {
		for (const r of ropes) {
			const active = r.rats.filter((id) => rigs[id]).some((id) => { const sg = SEG[id][segAt(id, t)]; return r.clips ? r.clips.includes(sg.clip) : !!meta[sg.clip]?.rope; });
			r.line.visible = active;
			if (!active) continue;
			const pts = [];
			const a = ropeAnchor(r.anchor);
			if (a) pts.push(a);
			if (r.over) pts.push(place(r.over).p.clone());
			for (const id of r.rats) if (rigs[id]) pts.push(rigs[id].bone("prop.L").getWorldPosition(new THREE.Vector3()).add(rigs[id].bone("prop.R").getWorldPosition(new THREE.Vector3())).multiplyScalar(0.5));
			const last = pts[pts.length - 1], prev = pts[pts.length - 2] || last;
			const tail = last.clone().add(last.clone().sub(prev).setY(0).setLength(r.slack ?? 0.06));
			tail.y = (ground(tail.x, tail.z, last.y) || last.y - 0.02) + 0.001;
			pts.push(tail);
			// sample the polyline with a little sag on each span
			const arr = r.line.geometry.attributes.position.array, N = 40;
			const cum = [0];
			for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + pts[i].distanceTo(pts[i - 1]));
			for (let k = 0; k < N; k++) {
				const sd = (k / (N - 1)) * cum[cum.length - 1];
				let i = 1;
				while (i < pts.length - 1 && cum[i] < sd) i++;
				const u = (sd - cum[i - 1]) / Math.max(1e-6, cum[i] - cum[i - 1]);
				const q = pts[i - 1].clone().lerp(pts[i], u);
				q.y -= Math.sin(Math.PI * u) * 0.004 * (cum[i] - cum[i - 1]) * 10; // gentle sag
				arr[k * 3] = q.x; arr[k * 3 + 1] = q.y; arr[k * 3 + 2] = q.z;
			}
			r.line.geometry.attributes.position.needsUpdate = true;
		}
	}
	const dropCache = {}, _qd = new THREE.Quaternion(), _up = new THREE.Vector3(0, 1, 0);
	const _hp = new THREE.Vector3(), _hq = new THREE.Quaternion(), _hs = new THREE.Vector3(), _pm = new THREE.Matrix4();
	// a Blender tool-channel tuple (x,y,z, ex,ey,ez deg; root armature axes, rotation applied to TOOL_F0)
	// as a three.js matrix in the rat's root space
	const _F0 = new THREE.Matrix4().makeRotationZ(Math.PI);
	const _Cb = new THREE.Matrix4().set(1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1), _CbT = _Cb.clone().transpose();
	function toolTuple(t) {
		const d = Math.PI / 180;
		const Rb = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(t[3] * d, t[4] * d, t[5] * d, "ZYX")).multiply(_F0);
		Rb.setPosition(t[0], t[1], t[2]);
		return _Cb.clone().multiply(Rb).multiply(_CbT);
	}
	function heldPose(o, iv, seg, t, pos, quat) {
		const rig = rigs[iv.rat];
		const tm = meta[seg.clip]?.tool;
		// the clip's exported tool frame drives the object only when it is authored for this
		// object type (any hand, two-handed vessels included); a foreign clip's frame is ignored
		const own = tm && (iv.wield || tm.name === o.type || (!tm.name && tm.side === iv.hand));
		const nose = QUAD && (seg.kind === "walk" || seg.kind === "hop" || postureOf(seg.clip) === "fours") ? rig.bone("nose") || rig.bone("head") : null;
		if (nose && !own) { // on all fours a rat carries small things in its mouth
			nose.getWorldPosition(pos);
			pos.y -= 0.006 * ratObjects[iv.rat].scale.y;
			quat.setFromAxisAngle(_up, ratObjects[iv.rat].rotation.y);
		} else if (own || iv.hand === "R" || iv.hand === "L") {
			const side = own ? tm.side || "R" : iv.hand;
			_pm.multiplyMatrices(rig.bone(`prop.${side}`).matrixWorld, propCorr[iv.rat][side]);
			if (own) _pm.multiply(sampleTool(tm, seg.tau ? seg.tau(t) : t - seg.t0, 30, meta[seg.clip].loop !== false));
			_pm.decompose(pos, quat, _hs);
		} else {
			rig.bone("prop.L").getWorldPosition(tmpA);
			rig.bone("prop.R").getWorldPosition(tmpB);
			pos.copy(tmpA).add(tmpB).multiplyScalar(0.5);
			pos.y -= 0.012;
			quat.setFromAxisAngle(_up, ratObjects[iv.rat].rotation.y);
		}
	}
	// extras.parts = {<part>: {node: "dyn_egg_shell_b" | child name, bone: "prop.L", from: event, to: event,
	//   local: [x,y,z, qx,qy,qz,qw] (relative to that bone), offset?: [x,y,z, qx,qy,qz,qw] (relative to
	//   the object otherwise)}}. Between the events the part rides the bone; otherwise the object.
	const _pq = new THREE.Quaternion(), _pp = new THREE.Vector3();
	function applyParts(o, iv, seg, t) {
		const parts = meta[seg.clip]?.parts;
		if (!parts) { if (o.partNodes) for (const pn of Object.values(o.partNodes)) pn.visible = false; return; }
		o.partNodes ||= {};
		const tt = seg.tau ? seg.tau(t) : t - seg.t0;
		const ev = (n) => (meta[seg.clip].events || []).find((e) => e.name === n)?.t;
		for (const [k, p] of Object.entries(parts)) {
			if (!p || typeof p !== "object" || !p.bone) continue; // other part conventions (frames) are objects driven by a split step
			let n = o.partNodes[k];
			if (!n) {
				const src = (props.dyn || props)[p.node?.replace(/^dyn_/, "")] || o.holder.getObjectByName(p.node);
				n = o.partNodes[k] = src ? src.clone(true) : standIn(o.type, "shells");
				o.holder.parent.add(n);
			}
			n.visible = true;
			const on = ev(p.from) ?? Infinity, off = ev(p.to) ?? Infinity;
			if (tt >= on && tt < off && rigs[iv.rat].bone(p.bone || "prop.L")) {
				const b = rigs[iv.rat].bone(p.bone || "prop.L");
				_pm.copy(b.matrixWorld);
				const l = p.local || [0, 0, 0, 0, 0, 0, 1];
				_pm.multiply(new THREE.Matrix4().compose(_pp.fromArray(l), _pq.fromArray(l, 3), _hs.set(1, 1, 1)));
			} else {
				o.holder.updateMatrixWorld(true);
				_pm.copy(o.holder.matrixWorld);
				const l = p.offset || [0, 0, 0, 0, 0, 0, 1];
				_pm.multiply(new THREE.Matrix4().compose(_pp.fromArray(l), _pq.fromArray(l, 3), _hs.set(1, 1, 1)));
			}
			_pm.decompose(n.position, n.quaternion, n.scale);
		}
	}
	function placeObjects(t) {
		const done = new Set();
		const placeOne = (id) => {
			if (done.has(id) || !objects[id]) return;
			done.add(id);
			const o = objects[id];
			const st = objStateAt(id, t);
			if (!o.adopted) for (const v of Object.values(o.states)) v.visible = false;
			const vis = visualFor(o, st);
			vis.visible = st !== "gone";
			const fl = FILLS[id];
			if (fl) { // level = the latest fill animation started (held at its end value)
				let v = null;
				for (const f of fl) if (t >= f.t0) v = f.from + (f.to - f.from) * smooth((t - f.t0) / (f.t1 - f.t0));
				if (v !== null) setLevel(o.adopted || vis, v);
			}
			const L = OBJ[id];
			let iv = L[0];
			for (const x of L) if (x.t0 <= t) iv = x;
			const h = o.holder;
			if (iv.mode !== "held" && o.partNodes) for (const pn of Object.values(o.partNodes)) pn.visible = false;
			if (iv.mode === "at") {
				h.position.copy(iv.p);
				if (PROP_AXES[o.type] && !o.restUpright) { // a tool at rest lies on its side, tip along the place yaw...
					if (iv._restYaw === undefined) { // ...turned (90° steps) until its whole footprint lies on the support (no sticks off the edge)
						// §24c: tools are not centred on their grip (a spider is all basket at one end), so test the real
						// laid-flat box at each candidate yaw, and seat it on its lowest point (the basket sank 4.5 cm)
						const c = h.position.clone(), y0 = iv.yaw || 0, g0 = ground(c.x, c.z, c.y + 0.02, 0.03) || c.y;
						let pick = null;
						for (const d of [0, Math.PI / 2, -Math.PI / 2, Math.PI]) {
							h.position.copy(c); h.quaternion.setFromAxisAngle(_up, y0 + d).multiply(LAY_FLAT);
							const bx = solidBox(h);
							if (bx.isEmpty()) { pick ??= { yaw: y0 + d, seat: 0 }; break; }
							const m = 0.004, foot = [[bx.min.x + m, bx.min.z + m], [bx.max.x - m, bx.min.z + m], [bx.min.x + m, bx.max.z - m], [bx.max.x - m, bx.max.z - m], [(bx.min.x + bx.max.x) / 2, (bx.min.z + bx.max.z) / 2]];
							const gs = foot.map(([x, z]) => ground(x, z, c.y, 0.045)).filter((g) => g > 0), top = gs.length ? Math.max(...gs) : c.y; // the real support (a board 8 mm under the place height: the knife floated) // §24c: the range deck is 3.5 cm above the snapped place height
							const seat = bx.min.y - top;
							const ok = [[bx.min.x + m, bx.min.z + m], [bx.max.x - m, bx.min.z + m], [bx.min.x + m, bx.max.z - m], [bx.max.x - m, bx.max.z - m], [(bx.min.x + bx.max.x) / 2, (bx.min.z + bx.max.z) / 2]].every(([x, z]) => Math.abs(ground(x, z, c.y + 0.02, 0.03) - g0) < 0.012);
							if (ok) { pick = { yaw: y0 + d, seat }; break; }
							void foot;
							pick ??= { yaw: y0 + d, seat };
						}
						h.position.copy(c);
						iv._restYaw = pick.yaw; iv._restSeat = pick.seat;
					}
					h.quaternion.setFromAxisAngle(_up, iv._restYaw).multiply(LAY_FLAT); h.position.y += (o.restLift ?? 0.003) - (iv._restSeat || 0); // lowest point on the support
				}
				else {
					h.rotation.set(0, iv.yaw || 0, 0);
					if (iv.rot) h.quaternion.multiply(_qd.setFromEuler(new THREE.Euler(...iv.rot.map((d) => THREE.MathUtils.degToRad(d)), "YXZ"))); // e.g. a jar laid on its side
					// seat it on the surface by its lowest point (props food has its origin at the centre
					// of mass; stand-ins at the bottom). Cached per object and state.
					if ((!o.adopted || o.seat === true) && o.seat !== false) { // adopted props nodes opt in with seat: true (the salt cellar floated 44 mm)
						const key = (st || "_") + (iv.rot ? iv.rot.join(",") : "");
						o.seatY ||= {};
						if (o.seatY[key] === undefined) {
							h.updateMatrixWorld(true);
							const bx = solidBox(vis.isObject3D ? vis : h);
							o.seatY[key] = bx.isEmpty() ? 0 : bx.min.y - h.position.y;
						}
						h.position.y -= o.seatY[key];
						if (iv._lift === undefined) { // §24c: on the highest support under its footprint (a tomato on the range deck sank 3 cm)
							h.updateMatrixWorld(true);
							const bx = solidBox(vis.isObject3D ? vis : h), y0 = bx.min.y;
							const m = Math.min(0.01, (bx.max.x - bx.min.x) / 4);
							const top = bx.isEmpty() ? y0 : Math.max(...[[bx.min.x + m, bx.min.z + m], [bx.max.x - m, bx.min.z + m], [bx.min.x + m, bx.max.z - m], [bx.max.x - m, bx.max.z - m], [(bx.min.x + bx.max.x) / 2, (bx.min.z + bx.max.z) / 2]].map(([x, z]) => ground(x, z, y0 + 0.04, 0.05)));
							// an adopted props node is in the height grid itself at its home: it would stack on its own top (salt +44 mm)
							iv._lift = !o.adopted && top > y0 + 0.002 && top < y0 + 0.07 ? top - y0 : 0; // up to 7 cm: a bowl on the dish rack's wire
						}
						h.position.y += iv._lift;
					}
				}
			}
			else if (iv.mode === "in") { placeOne(iv.in); const c = objects[iv.in]?.holder; if (c) { h.position.copy(V3(iv.slot)).applyMatrix4(c.matrixWorld); h.quaternion.copy(c.quaternion); } }
			else if (iv.mode === "held") {
				const L = SEG[iv.rat], si = segAt(iv.rat, t);
				heldPose(o, iv, L[si], t, h.position, h.quaternion);
				// crossfading into/out of a clip with its own tool frame: blend the held transform too
				const w = FADE > 0 && si > 0 ? smooth((t - L[si].t0) / FADE) : 1;
				if (w < 1) {
					heldPose(o, iv, L[si - 1], t, _hp, _hq);
					h.position.lerp(_hp, 1 - w);
					h.quaternion.slerp(_hq, 1 - w);
				}
				h.scale.set(1, 1, 1);
				// §24c held clearance: carried along (walk/hop/idle beats), a held thing never dips into the surface under
				// it (the spider's basket dragged 20-35 mm through the counter and the range ledge); authored tool clips
				// (scoop, dip, cut) keep their own frames
				const sg = L[si];
				if (sg && (cfg.heldClearAll !== false || (!iv.wield && (sg.kind !== "act" || CARRY_BEATS.test(sg.clip))))) { // §24c: wielded tools too (the scoop, authored for the 3.5 cm higher range deck, put the basket 48 mm into the counter); pots and woks are objects, not the height grid, so a dip into them is untouched
					const bx = solidBox(h);
					if (!bx.isEmpty()) {
						const m = 0.006, y0 = bx.min.y;
						const gy = Math.max(...[[bx.min.x + m, bx.min.z + m], [bx.max.x - m, bx.min.z + m], [bx.min.x + m, bx.max.z - m], [bx.max.x - m, bx.max.z - m], [(bx.min.x + bx.max.x) / 2, (bx.min.z + bx.max.z) / 2]].map(([x, z]) => ground(x, z, y0 + 0.05, 0.09)));
						if (gy > 0 && y0 < gy + 0.003) h.position.y += Math.min(0.05, gy + 0.003 - y0);
					}
				}
				// parts (meta extras.parts): e.g. the egg's bottom shell rides prop.L between 'split' and 'nest'
				applyParts(o, iv, L[si], t);
			} else if (iv.mode === "frames") { // a part riding the lead's per-frame track (lead root space)
				const fr = meta[iv.seg.clip].parts[iv.key].frames;
				const f = Math.max(0, Math.min(fr.length - 1, Math.round((iv.seg.tau ? iv.seg.tau(t) : t - iv.seg.t0) * 30)));
				_pm.copy(ratObjects[iv.rat].matrixWorld).multiply(toolTuple(fr[f]));
				_pm.decompose(h.position, h.quaternion, h.scale);
				h.scale.set(1, 1, 1);
			} else if (iv.mode === "front") { // pushed: in front of the pushers
				h.position.set(0, 0, 0);
				for (const r of iv.rats) h.position.add(ratObjects[r].position);
				h.position.divideScalar(iv.rats.length).addScaledVector(iv.dir, iv.dist);
				if (o.frontMinY === undefined) { const q0 = h.quaternion.clone(), p0 = h.position.clone(); h.quaternion.identity(); h.position.set(0, 0, 0); h.updateMatrixWorld(true); const bx = solidBox(h); o.frontMinY = bx.isEmpty() ? 0 : bx.min.y; h.quaternion.copy(q0); h.position.copy(p0); }
				h.position.y = (ground(h.position.x, h.position.z, h.position.y + 0.01) || h.position.y) - Math.min(0, o.frontMinY) + 0.001; // §24c: rests on its lowest point (a rolled egg sat 22 mm into the counter)
				if (iv.roll) { // rolled along (an egg nudged to the bowl): angle = distance / radius
					const ang = h.position.distanceTo(iv.p0) / iv.roll;
					h.quaternion.setFromAxisAngle(tmpA.set(iv.dir.z, 0, -iv.dir.x), -ang);
				}
			} else if (iv.mode === "carried2") { // between two reared rats, sockets at paw height
				const pa = ratObjects[iv.rats[0]].position, pb = ratObjects[iv.rats[1]].position;
				h.position.copy(pa).add(pb).multiplyScalar(0.5);
				const sc = (ratObjects[iv.rats[0]].scale.y + ratObjects[iv.rats[1]].scale.y) / 2;
				// the load's A->B axis spans the two rats (it turns with a routed path)
				const ax = pa.x - pb.x, az = pa.z - pb.z;
				const aL = Math.hypot(iv.A.x - iv.B.x, iv.A.z - iv.B.z) > 1e-4;
				h.rotation.set(0, aL ? Math.atan2(-az, ax) - Math.atan2(-(iv.A.z - iv.B.z), iv.A.x - iv.B.x) : iv.yaw, 0);
				// sockets at paw height, but never below the counter: a load too tall to lift is held just
				// clear of it (the paws reach up to the handles as far as the arms allow)
				if (o.carryMinY === undefined) { h.position.set(0, 0, 0); h.updateMatrixWorld(true); const bx = solidBox(h); o.carryMinY = bx.isEmpty() ? 0 : bx.min.y; h.position.copy(pa).add(pb).multiplyScalar(0.5); }
				const floor = Math.max(pa.y, pb.y); // §24c: the higher carrier's support (one on the range ledge, one on the hob: the pot dragged through the ledge)
				h.position.y = Math.max(floor + iv.pawH * sc - (iv.A.y + iv.B.y) / 2, floor + 0.004 - o.carryMinY);
			} else if (iv.mode === "carried") {
				// biped rats carried loads on their heads; quadrupeds carry them on their backs
				const hs = iv.rats.map((r) => QUAD
					? rigs[r].bone("spine_02").getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, (cfg.backLoadY ?? 0.018) * ratObjects[r].scale.y, 0))
					: rigs[r].bone("head").getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, 0.045 * ratObjects[r].scale.y, 0)));
				h.position.copy(hs[0]).add(hs[1]).multiplyScalar(0.5);
				h.rotation.set(0, ratObjects[iv.rats[0]].rotation.y, 0);
			} else if (iv.mode === "path") {
				const u = smooth((t - iv.t0) / iv.dur);
				let p1 = iv.p1;
				if (iv.inTo) { placeOne(iv.inTo); p1 = V3(iv.slot).applyMatrix4(objects[iv.inTo].holder.matrixWorld); }
				let p0 = iv.p0;
				if (iv.fromHeld && rigs[iv.fromHeld.rat]) { // from the releasing hand (as it is now: stateless)
					const rg = rigs[iv.fromHeld.rat];
					p0 = iv.fromHeld.hand === "L" || iv.fromHeld.hand === "R" ? rg.bone(`prop.${iv.fromHeld.hand}`).getWorldPosition(tmpA) : rg.bone("prop.L").getWorldPosition(tmpA).add(rg.bone("prop.R").getWorldPosition(tmpB)).multiplyScalar(0.5);
				}
				h.position.copy(p0).lerp(p1, u);
				h.position.y += Math.sin(Math.PI * u) * (iv.arc ?? 0.03);
			}
			// dance break: anything held or carried is parked in front of its holder, then picked back up
			if (curBreak && curW > 0 && (iv.mode === "held" || iv.mode === "carried" || iv.mode === "carried2" || iv.mode === "front")) { // §24c: pair carries too (a bowl hung in the air)
				const holder = iv.rat || iv.rats[0];
				const key = id + "@" + curBreak.start;
				const spot = (dropCache[key] ||= dropSpot(holder, ((recipeTime(curBreak.start) % CYCLE) + CYCLE) % CYCLE, id));
				if (spot.seat === undefined) { // lie it down the way it rests (a tool flat, anything on its lowest point)
					const pq = h.position.clone(), qq = h.quaternion.clone();
					h.position.copy(spot.p);
					const flat = PROP_AXES[o.type] && !o.restUpright;
					for (const dy of [0, Math.PI / 2, -Math.PI / 2, Math.PI]) { // the whole footprint on the support (a parked knife's blade stuck past the edge)
						spot.q = new THREE.Quaternion().setFromAxisAngle(_up, spot.yaw + dy); if (flat) spot.q.multiply(LAY_FLAT);
						h.quaternion.copy(spot.q);
						const bx = solidBox(h), m = 0.004;
						spot.seat = bx.isEmpty() ? 0 : bx.min.y - spot.p.y;
						if (bx.isEmpty() || [[bx.min.x + m, bx.min.z + m], [bx.max.x - m, bx.min.z + m], [bx.min.x + m, bx.max.z - m], [bx.max.x - m, bx.max.z - m]].every(([x, z]) => Math.abs(ground(x, z, spot.p.y + 0.01, 0.02) - spot.p.y) < 0.015)) break;
					}
					h.position.copy(pq); h.quaternion.copy(qq);
				}
				const k = smooth(Math.min(1, curW / 0.6));
				h.position.lerp(_hp.copy(spot.p).setY(spot.p.y - spot.seat + 0.002), k);
				h.quaternion.slerp(spot.q, k);
			}
			h.updateMatrixWorld(true);
		};
		for (const id of Object.keys(objects)) placeOne(id);
	}

	// ---------- clip events -> FX (§18 Rule 0: splashes, steam, pours, falling greens) ----------
	// every act's meta events, laid out on the cycle (looping clips repeat them), so the engine/props
	// can key FX off them: director.onEvent(fn) or opts.onEvent({t, rat, clip, name, data, pos})
	const CLIP_EVENTS = [];
	for (const id of ids) for (const sg of SEG[id]) {
		const ev = meta[sg.clip]?.events;
		if (!ev?.length || sg.kind === "idle") continue;
		const L = clipLen(sg.clip), loop = meta[sg.clip]?.loop !== false, off = sg.tau ? sg.tau(sg.t0) : 0;
		for (const e of ev) for (let k = 0; ; k++) {
			const te = sg.t0 + e.t - off + k * L;
			if (te >= sg.t1 || (!loop && k > 0)) break;
			if (te >= sg.t0) CLIP_EVENTS.push({ t: te, rat: id, clip: sg.clip, name: e.name, data: e });
		}
	}
	CLIP_EVENTS.sort((a, b) => a.t - b.t);
	const listeners = opts.onEvent ? [opts.onEvent] : [];
	function fireEvents(r0, r1) {
		if (!listeners.length || r1 <= r0) return;
		const a = ((r0 % CYCLE) + CYCLE) % CYCLE, b = a + (r1 - r0);
		for (const e of CLIP_EVENTS) {
			const te = e.t < a ? e.t + CYCLE : e.t;
			if (te > a && te <= b) { const pos = ratObjects[e.rat].position.clone(); for (const fn of listeners) try { fn({ ...e, pos }); } catch (err) { warn(`onEvent: ${err.message}`); } }
		}
	}
	let time = 0;
	function setTime(t) {
		if (Math.abs(t - time) > 0.5) for (const k in LASTC) delete LASTC[k]; // a seek, not a frozen-clock step
		time = t;
		const dt = 1 / 60;
		for (const id of ids) rigs[id].reset();
		for (let s = t - 2.5; s < t - 1e-6; s += dt) evaluate(s, dt, true, true);
		evaluate(t, dt, true);
	}
	function update(dt) {
		dt = Math.min(dt, 0.1);
		const r0 = recipeTime(time);
		time += dt;
		evaluate(time, dt, true);
		fireEvents(r0, recipeTime(time));
	}
	let burnerSaved = null;
	function enterDance(beatClock) {
		const open = breaks.find((b) => b.end === Infinity && !b.scripted);
		if (open) { open.liveClock = beatClock || open.liveClock; return; }
		breaks.push({ start: time, end: Infinity, liveClock: beatClock || null });
		if (opts.propsApi?.setBurner) { burnerSaved = 1; for (const n of ["prop_wok", "prop_pot"]) try { opts.propsApi.setBurner(n, 0.2); } catch {} } // turned to low
	}
	function exitDance() {
		const open = breaks.find((b) => b.end === Infinity && !b.scripted);
		if (!open) return;
		open.end = time;
		if (burnerSaved && opts.propsApi?.setBurner) { for (const n of ["prop_wok", "prop_pot"]) try { opts.propsApi.setBurner(n, 1); } catch {} burnerSaved = null; }
	}
	// plain data for the dance engine (createDance): where everyone stands once things are set down
	function danceData() {
		const t = ((recipeTime(time) % CYCLE) + CYCLE) % CYCLE;
		const layout = {};
		for (const id of ids) { const p = ratObjects[id].position; layout[id] = { pos: [p.x, p.y, p.z], yaw: ratObjects[id].rotation.y }; }
		const parked = [];
		for (const id of Object.keys(objects)) {
			const iv = ivAt(id, t);
			if (iv.mode !== "held" && iv.mode !== "carried") continue;
			const holder = iv.rat || iv.rats[0];
			const sp = dropSpot(holder, t).p, r = 0.03;
			parked.push({ name: "parked_" + id, min: [sp.x - r, sp.y, sp.z - r], max: [sp.x + r, sp.y + 0.06, sp.z + r] });
		}
		return { layout, surfaces: surfaces.map((x) => ({ ...x })), obstacles: obstacles.map((o) => { const c = o.obj ? objPosAt(o.obj, t) : o.anchor; return { name: o.name, min: c.clone().add(o.min).toArray(), max: c.clone().add(o.max).toArray() }; }).concat(parked), rats: ids.slice(), places: Object.fromEntries(Object.keys(cfg.places || {}).map((k) => [k, place(k).p.toArray()])) };
	}

	// ---------- §25d baked root corrections ----------
	// tools/bake_cycle.mjs runs this director offline with the runtime passes (separation, support
	// settle) and records, per rat, how far those passes moved the root away from the compiled pose,
	// at bake.hz. At runtime the table is added to the compiled pose and the passes are skipped. The
	// bake carries a fingerprint of the compiled schedule; a stale bake is ignored (runtime passes run).
	const poseP = {};
	let BAKE = null;
	const fingerprint = (() => {
		let h = 2166136261;
		if (COLL) { // the plan's inputs, not the render geometry (§25d: identical under ?render=lean)
			const { bake, collision, ...plan } = cfg;
			const str = JSON.stringify(plan) + COLL.head.fp + ids.join(","); // the rats actually built (a ?rats=8 page plans differently)
			for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; }
			return "p" + h.toString(16);
		}
		const mix = (v) => { h ^= Math.round(v * 1e3) | 0; h = Math.imul(h, 16777619) >>> 0; };
		mix(CYCLE);
		for (const id of ids) { for (const c of id) mix(c.charCodeAt(0)); for (const g of SEG[id]) { mix(g.t0); mix(g.t1); const q = g.p || g.from; if (q) { mix(q.x); mix(q.y); mix(q.z); } } }
		return h.toString(16);
	})();
	function parseBake(buf) {
		const dv = new DataView(buf), n = dv.getUint32(4, true);
		const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, n)));
		const off = 8 + n + ((4 - ((8 + n) % 4)) % 4);
		const data = new Int16Array(buf, off, (buf.byteLength - off) >> 1);
		const runs = {}; // id -> [[f0, count, offset]]
		for (const [ri, f0, cnt, o] of head.runs) (runs[head.rats[ri]] ||= []).push([f0, cnt, o]);
		const q = head.q || 1e-4, hz = head.hz;
		return {
			head, hz,
			add(id, t, p) {
				const R = runs[id];
				if (!R) return;
				const f = t * hz, f0 = Math.floor(f), u = f - f0;
				for (const [a, cnt, o] of R) {
					if (f0 + 1 < a || f0 >= a + cnt) continue;
					const at = (k) => (k < a || k >= a + cnt ? 0 : 1);
					for (let c = 0; c < 3; c++) {
						const v0 = at(f0) ? data[o + (f0 - a) * 3 + c] : 0, v1 = at(f0 + 1) ? data[o + (f0 + 1 - a) * 3 + c] : 0;
						const v = (v0 + (v1 - v0) * u) * q;
						if (c === 0) p.x += v; else if (c === 1) p.y += v; else p.z += v;
					}
				}
			},
		};
	}
	{
		const flag = typeof location !== "undefined" ? new URLSearchParams(location.search).get("bake") : null;
		const src = opts.bake ?? (flag === "0" ? null : cfg.bake);
		if (src) {
			try {
				const buf = src instanceof ArrayBuffer ? src : await (await fetch(src)).arrayBuffer();
				const b = parseBake(buf);
				if (b.head.fingerprint !== fingerprint || b.head.cycle !== CYCLE) console.info(`[director:bake] stale bake (${b.head.fingerprint} != ${fingerprint}); runtime passes on. Re-run node tools/bake_cycle.mjs`);
				else BAKE = b;
			} catch (e) { console.info("[director:bake] no baked cycle, runtime passes on:", e.message); }
		}
	}
	// offline: sample the runtime passes' root corrections at cycle time t (BAKE must be off)
	function bakeSample(t) {
		evaluate(t, 0, false);
		return ids.map((id) => { const a = ratObjects[id].position, b = poseP[id]; return [a.x - b.x, a.y - b.y, a.z - b.z]; });
	}

	// ---------- §25f reactive layer: poke a rat ----------
	// director.poke(id, point) -- the engine's picking calls it (director.ratOf(object) maps a hit mesh to
	// an id). The rat reacts in place over the baked cycle: root untouched, crossfade REACT_FADE in and
	// out of its scheduled clip, look at the point. Pokes within cfg.reactions.memory seconds escalate
	// through cfg.reactions.levels; neighbours within cfg.reactions.glance.radius glance over. While the
	// paws hold something, a crew job, a walk or a hop needs the body, only the head and face react.
	const RX_CFG = { memory: 8, fade: 0.3, levels: [
		{ clip: "chef_react", dur: 2.4, face: { brow_up: 0.9, mouth_open: 0.5 }, look: "point" },
		{ clip: "look_around", dur: 2.6, face: { brow_up: 0.4, smile: 0.3 }, look: "point" },
		{ clip: "look_around", dur: 2.2, face: { brow_down: 0.7, cheek_puff: 0.6 }, look: "point" }, // §24c: was sniff (shoulders into the counter)
		{ clip: "fours_idle", dur: 3.0, face: { brow_angry: 0.9, cheek_puff: 0.8, blink_L: 0.6, blink_R: 0.6 }, look: "away" },
	], glance: { radius: 0.4, dur: 1.6, max: 3 }, ...(cfg.reactions || {}) };
	const REACT = {}, POKES = {}, REACT_FADE = RX_CFG.fade;
	const HELD_MODES = new Set(["held", "carried", "carried2", "front", "frames"]);
	const holdingAt = (id, t) => { for (const k in OBJ) { const iv = ivAt(k, t); if (HELD_MODES.has(iv.mode) && (iv.rat === id || iv.rats?.includes(id))) return true; } return false; };
	const crewAt = (id, t) => CREW.some((c) => c.rat === id && t >= c.t0 - 0.3 && t < c.t1 + 0.3);
	// body clips only with room around the rat (a startle or look-around among close neighbours put heads and hips into them)
	function reactSafe(id, s, t) { const me = ratObjects[id].position; return (s.kind === "act" || s.kind === "idle") && !holdingAt(id, t) && !crewAt(id, t) && ids.every((o) => o === id || Math.hypot(ratObjects[o].position.x - me.x, ratObjects[o].position.z - me.z) > 0.16 || Math.abs(ratObjects[o].position.y - me.y) > 0.08); }
	// engine form: poke(id, {point, camera, kind, t}); also poke(id, point)
	// §24c: room around a rat (no other rat within rr, no resting object within ro of its root) at cycle time t
	function roomAt(id, t, rr = 0.16, ro = 0.1) {
		const me = ratObjects[id].position;
		for (const o of ids) if (o !== id) { const q = ratObjects[o].position; if (Math.abs(q.y - me.y) < 0.08 && Math.hypot(q.x - me.x, q.z - me.z) < rr) return false; }
		for (const k in objects) { const iv = ivAt(k, t); if (iv.mode !== "at") continue; const c = objPosAt(k, t); if (Math.abs(c.y - me.y) < 0.1 && Math.hypot(c.x - me.x, c.z - me.z) < ro + (footOf(k) || 0.02)) return false; }
		return true;
	}
	function poke(id, arg = null) {
		if (!rigs[id]) return null;
		const point = arg && arg.point ? arg.point : arg && arg.x !== undefined ? arg : arg?.camera || null;
		const hist = (POKES[id] = (POKES[id] || []).filter((x) => time - x < RX_CFG.memory));
		hist.push(time);
		const lv = RX_CFG.levels[Math.min(hist.length - 1, RX_CFG.levels.length - 1)];
		const head = rigs[id].bone("head")?.getWorldPosition(new THREE.Vector3()) || ratObjects[id].position.clone();
		const pt = point ? new THREE.Vector3(point.x, point.y, point.z) : null;
		let look = null;
		const tt = ((recipeTime(time) % CYCLE) + CYCLE) % CYCLE, roomy = roomAt(id, tt);
		if (!roomy) { REACT[id] = { t0: time, dur: lv.dur, clip: null, face: lv.face, look: null }; return { id, level: Math.min(hist.length, RX_CFG.levels.length), glancers: [], reacted: true }; } // crowded: the face reacts, the head stays (a turn put heads into neighbours and bowls)
		if (lv.look === "point" && pt) look = pt;
		else if (lv.look === "away" && pt) look = head.clone().multiplyScalar(2).sub(pt).setY(head.y - 0.02); // turns its face away
		REACT[id] = { t0: time, dur: lv.dur, clip: hasClip(lv.clip) ? lv.clip : null, face: lv.face, look };
		// neighbours glance over (head only)
		const me = ratObjects[id].position;
		const near = ids.filter((o) => o !== id && !REACT[o] && ratObjects[o].position.distanceTo(me) < RX_CFG.glance.radius && roomAt(o, tt, 0.13, 0.08))
			.sort((a, b) => ratObjects[a].position.distanceTo(me) - ratObjects[b].position.distanceTo(me)).slice(0, RX_CFG.glance.max);
		for (const o of near) REACT[o] = { t0: time + 0.15, dur: RX_CFG.glance.dur, clip: null, face: { brow_up: 0.5 }, look: () => rigs[id].bone("head").getWorldPosition(new THREE.Vector3()) };
		return { id, level: Math.min(hist.length, RX_CFG.levels.length), glancers: near, reacted: true };
	}
	// hover: the hovered rat glances at the pointer (head only); cursor: idle-watching rats near the
	// pointer look at it instead of their watch target (engine calls at most once per frame)
	let hoverRat = null, hoverPt = null, cursorPt = null, cursorT = -1;
	function hover(id, point) { hoverRat = id && rigs[id] ? id : null; hoverPt = point ? new THREE.Vector3(point.x, point.y, point.z) : null; }
	function cursorLook(point) { cursorPt = point ? (cursorPt || new THREE.Vector3()).set(point.x, point.y, point.z) : null; cursorT = time; }
	function applyPointerLooks(tt) {
		if (hoverRat && hoverPt && !REACT[hoverRat]) rigs[hoverRat].lookAt(hoverPt);
		if (!cursorPt || time - cursorT > 2) return;
		for (const id of ids) {
			if (id === hoverRat || REACT[id]) continue;
			const sg = SEG[id][segAt(id, tt)];
			if (!sg.fill || !STATIC_CLIPS.has(sg.clip)) continue; // only rats that are just watching
			if (ratObjects[id].position.distanceTo(cursorPt) < 0.45) rigs[id].lookAt(cursorPt);
		}
	}
	const ratOf = (obj) => { for (let n = obj; n; n = n.parent) for (const id of ids) if (ratObjects[id] === n) return id; return null; };

	// ---------- §25b post-plan repair with the body model ----------
	// content/scene/animation.body.json: the rat's skinned mesh per clip phase as inscribed spheres + skin points
	// (tools/web/body_footprints.mjs; validated against QA's audit by tools/web/body_validate.mjs). With the whole
	// plan compiled, every standing run (idles, waits, fill beats -- not station work) whose body goes >= 8 mm
	// into a prop, a resting object or another rat moves to the nearest spot within 30 cm where the body stays
	// clear for the whole run (and on the way there and back): a walk out at its start, a walk back at its end.
	let BODY = null;
	const REP = { on: false, runs: 0, bad: 0, moved: 0, noSpot: 0, why: {}, envWhy: {}, log: [] };
	if (RES.on && cfg.bodyRepair !== false && typeof fetch !== "undefined" && !(typeof location !== "undefined" && /[?&]repair=0(&|$)/.test(location.search))) {
		try { const r = await fetch(opts.bodyUrl || "/content/scene/animation.body.json"); if (r.ok) BODY = await r.json(); } catch {}
	}
	if (BODY) { REP.on = true; try { repairStatics(); } catch (e) { warn(`body repair failed: ${e.message}`); } }
	function bodyFrame(clip, tau) {
		const C = BODY.clips[clip];
		if (!C) return null;
		const u = C.loop ? ((tau % C.dur) + C.dur) % C.dur : Math.min(Math.max(tau, 0), C.dur);
		let best = C.frames[0], bd = Infinity;
		for (const f of C.frames) { const d = Math.abs(f[0] - u); if (d < bd) { bd = d; best = f; } }
		return best[1];
	}
	// the body's spheres in world space: [x, y, z, r, group]
	function bodyAt(id, clip, tau, p, yaw) {
		const sp = bodyFrame(clip, tau);
		if (!sp) return null;
		const sc = ratObjects[id].scale.x, cs = Math.cos(yaw), sn = Math.sin(yaw), out = [];
		for (let i = 0; i < sp.length; i += 5) {
			const x = (sp[i] / 1000) * sc, y = (sp[i + 1] / 1000) * sc, z = (sp[i + 2] / 1000) * sc;
			out.push([p.x + x * cs + z * sn, p.y + y, p.z - x * sn + z * cs, (sp[i + 3] / 1000) * sc, BODY.groups[sp[i + 4]]]);
		}
		return out;
	}
	function repairStatics() {
		const TH = cfg.bodyRepairDepth ?? 0.008, CLEAR = cfg.bodyClearDepth ?? 0.006, FLOOR = 0.006;
		// scene geometry as QA's audit sees it: statics once, objects per time (placed by the real placeObjects)
		const ratRoots = new Set(Object.values(ratObjects));
		const holderOf = new Map(); for (const k in objects) if (objects[k].holder) holderOf.set(objects[k].holder, k);
		const statics = [], objMeshes = [];
		const walkN = (n, k) => {
			if (n.visible === false || ratRoots.has(n) || FX_RE.test(n.name)) return;
			if (holderOf.has(n)) k = holderOf.get(n);
			if (n.isMesh && !n.isSkinnedMesh && !n.isInstancedMesh && !n.isBatchedMesh && n.geometry?.attributes?.position && !(n.material?.transparent && n.material?.depthWrite === false)) (k ? objMeshes : statics).push({ n, k });
			for (const c of n.children) walkN(c, k);
		};
		walkN(scene, null);
		for (const x of statics.concat(objMeshes)) { const g = x.n.geometry; if (!g.boundsTree && g.computeBoundsTree) g.computeBoundsTree(); if (!g.boundingBox) g.computeBoundingBox(); }
		for (const x of statics) { x.n.updateWorldMatrix(true, false); x.wb = x.n.geometry.boundingBox.clone().applyMatrix4(x.n.matrixWorld); x.inv = x.n.matrixWorld.clone().invert(); const sz = x.wb.getSize(new THREE.Vector3()); x.small = Math.max(sz.x, sz.y, sz.z) < 0.5; }
		const objCache = new Map();
		const objsAt = (t) => {
			const key = Math.round(t * 2) / 2;
			let L = objCache.get(key);
			if (L) return L;
			placeObjects(key);
			L = [];
			for (const x of objMeshes) {
				const m = ivAt(x.k, key).mode;
				if (m !== "at" && m !== "in") continue;
				x.n.updateWorldMatrix(true, false);
				const wb = x.n.geometry.boundingBox.clone().applyMatrix4(x.n.matrixWorld);
				L.push({ n: x.n, k: x.k, wb, mw: x.n.matrixWorld.clone(), inv: x.n.matrixWorld.clone().invert(), small: true });
			}
			objCache.set(key, L);
			return L;
		};
		const lc = new THREE.Vector3(), hp = new THREE.Vector3(), nrm = new THREE.Vector3(), tri = new THREE.Triangle(), va = new THREE.Vector3(), vb = new THREE.Vector3(), vc = new THREE.Vector3(), hit = { point: new THREE.Vector3(), distance: 0, faceIndex: 0 }, sbb = new THREE.Box3();
		const meshDepth = (x, S, rootY) => {
			sbb.min.set(S[0] - S[3] - 0.002, S[1] - S[3] - 0.002, S[2] - S[3] - 0.002); sbb.max.set(S[0] + S[3] + 0.002, S[1] + S[3] + 0.002, S[2] + S[3] + 0.002);
			if (!sbb.intersectsBox(x.wb)) return 0;
			const bvh = x.n.geometry.boundsTree;
			if (!bvh) return 0;
			lc.set(S[0], S[1], S[2]).applyMatrix4(x.inv);
			bvh.closestPointToPoint(lc, hit);
			let inside = false;
			if (x.small) {
				const g = x.n.geometry, ia = g.index ? g.index.array : null, P = g.attributes.position, f = hit.faceIndex;
				const i0 = ia ? ia[f * 3] : f * 3, i1 = ia ? ia[f * 3 + 1] : f * 3 + 1, i2 = ia ? ia[f * 3 + 2] : f * 3 + 2;
				tri.set(va.fromBufferAttribute(P, i0), vb.fromBufferAttribute(P, i1), vc.fromBufferAttribute(P, i2)); tri.getNormal(nrm);
				inside = nrm.dot(va.copy(lc).sub(hit.point)) < 0 && hit.distance < 0.05 / (x.mw || x.n.matrixWorld).getMaxScaleOnAxis();
			}
			hp.copy(hit.point).applyMatrix4(x.mw || x.n.matrixWorld);
			if (hp.y < rootY + FLOOR) { // the surface it stands on: only the body going through it
				if (/^(tail|hand|foot|forearm)/.test(S[4])) return 0;
				return Math.hypot(hp.x - S[0], hp.z - S[2]) < 0.004 + S[3] * 0.5 ? hp.y - (S[1] - S[3]) : 0;
			}
			const d = Math.hypot(hp.x - S[0], hp.y - S[1], hp.z - S[2]) * (inside ? -1 : 1);
			return S[3] - d;
		};
		// objects this rat holds or handles within +-1.5 s of t are its own business
		const handles = (id, k, t) => OBJ[k].some((iv) => (iv.rat === id || iv.rats?.includes(id)) && iv.t0 < t + 1.5 && (iv.t1 ?? Infinity) > t - 1.5);
		let ENVD = null; // detail of the deepest env contact of the last envDepth call
		const envDepth = (id, B, rootY, t) => {
			let deep = 0; ENVD = null;
			const cx = B[0][0], cz = B[0][2];
			for (const L of [statics, objsAt(t)]) for (const x of L) {
				if (x.wb.max.x < cx - 0.35 || x.wb.min.x > cx + 0.35 || x.wb.max.z < cz - 0.35 || x.wb.min.z > cz + 0.35) continue;
				if (x.k && handles(id, x.k, t)) continue;
				for (const S of B) { const d = meshDepth(x, S, rootY); if (d > deep) { deep = d; ENVD = { mesh: x.n.name, k: x.k, grp: S[4] }; } }
			}
			return deep;
		};
		const teamOK = (a, b, t) => { const sa = SEG[a][segAt(a, t)], sb = SEG[b][segAt(b, t)]; return (sa.team && sa.team.has(b) && sb.team && sb.team.has(a)) || (/^(give|take)/.test(sa.clip || "") && /^(give|take)/.test(sb.clip || "")); };
		const ratDepth = (id, B, p, t) => {
			let deep = 0;
			for (const o of ids) {
				if (o === id) continue;
				const q = D_planPose(o, t);
				if (Math.abs(q.p.x - p.x) > 0.45 || Math.abs(q.p.z - p.z) > 0.45 || Math.abs(q.p.y - p.y) > 0.2) continue;
				if (teamOK(id, o, t)) continue;
				const C = bodyAt(o, q.clip, q.tau, q.p, q.yaw);
				if (!C) continue;
				for (const a of B) { if (!a[3]) continue; for (const b of C) { if (!b[3]) continue; const d = a[3] + b[3] - Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); if (d > deep) deep = d; } }
			}
			return deep;
		};
		const D_planPose = (id, t) => { const L = SEG[id], s = L[segAt(id, t)], q = ratPose(s, t); return { p: q.p, yaw: q.yaw, clip: s.clip, tau: typeof s.tau === "function" ? s.tau(t) : t - s.t0 }; };
		const STANDING = (s) => !s.pos && s.kind !== "hop" && (s.kind === "idle" || s.fill || (s.kind === "act" && WAIT_CLIPS.has(s.clip) && !s.hold));
		// a standing body at spot P over [a, b] (each segment's own clip/phase/yaw), sampled every 1 s:
		// [{t, env, rat}] -- env: props/objects, rat: other rats
		const segPose = (segs, t) => { const s = segs.find((x) => x.t0 <= t && x.t1 > t) || segs[segs.length - 1]; return { s, tau: typeof s.tau === "function" ? s.tau(t) : t - s.t0, yaw: typeof s.yaw === "function" ? s.yaw(t) : s.yaw ?? 0 }; };
		const runSamples = (id, segs, P, a, b, stopEnv = Infinity) => {
			const out = [];
			for (let t = a + 0.25; t < b; t += 1) {
				const { s, tau, yaw } = segPose(segs, t);
				const B = bodyAt(id, s.clip, tau, P, yaw);
				if (!B) continue;
				const e = envDepth(id, B, P.y, t);
				out.push({ t, env: e, rat: e >= stopEnv ? 0 : ratDepth(id, B, P, t) });
				if (e >= stopEnv) break;
			}
			return out;
		};
		const gaitSpeed = (d) => Math.min(cfg.maxWalkSpeed ?? 0.42, speedOf(QUAD ? gaitFor(d) : "walk"));
		const makeWalk = (from, to, t0, yawA, yawB) => {
			const d = from.distanceTo(to), clip = QUAD ? gaitFor(d) : "walk", v = gaitSpeed(d), t1 = t0 + d / v + 0.5, h = yawTo(from, to);
			const sOf = (t) => THREE.MathUtils.clamp((t - t0 - 0.25) * v, 0, d);
			return { t0, t1, kind: "walk", clip, path: [from.clone(), to.clone()], repair: true, tau: (t) => sOf(t) / speedOf(clip), pos: (t) => from.clone().lerp(to, d > 1e-6 ? sOf(t) / d : 1), yaw: (t) => (t - t0 < 0.3 ? lerpAngle(yawA, h, smooth((t - t0) / 0.3)) : t1 - t < 0.3 ? lerpAngle(h, yawB, smooth(1 - (t1 - t) / 0.3)) : h) };
		};
		const pathDepth = (id, w) => { let worst = 0; for (let t = w.t0 + 0.2; t < w.t1; t += 0.4) { const p = w.pos(t), B = bodyAt(id, w.clip, w.tau(t), p, w.yaw(t)); if (B) worst = Math.max(worst, envDepth(id, B, p.y, t), ratDepth(id, B, p, t)); } return worst; };
		// pieces of the standing segments over [t0, t1], moved to q
		const piece = (segs, t0, t1, q) => segs.filter((x) => x.t1 > t0 && x.t0 < t1).map((x) => ({ ...x, t0: Math.max(x.t0, t0), t1: Math.min(x.t1, t1), p: q ? q.clone() : x.p, repair: !!q || x.repair }));
		for (const id of ids) {
			if (R_[id].pinned) continue;
			const L = SEG[id];
			for (let i = 0; i < L.length; i++) {
				if (!STANDING(L[i])) continue;
				let j = i;
				const P = L[i].p;
				while (j + 1 < L.length && STANDING(L[j + 1]) && L[j + 1].p && L[j + 1].p.distanceTo(P) < 1e-3) j++;
				const a = L[i].t0, b = L[j].t1, segs = L.slice(i, j + 1);
				const pi = i; i = j;
				if (b - a < (cfg.bodyRepairMin ?? 4) || !P) continue;
				REP.runs++;
				// contact episodes in the run (env or rat >= TH; gaps <= 3 s merged)
				const smp = runSamples(id, segs, P, a, b);
				const eps = [];
				for (const x of smp) { if (Math.max(x.env, x.rat) < TH) continue; const e = eps[eps.length - 1]; if (e && x.t - e.b <= 3) { e.b = x.t; e.env = Math.max(e.env, x.env); e.rat = Math.max(e.rat, x.rat); } else eps.push({ a: x.t, b: x.t, env: x.env, rat: x.rat }); }
				if (!eps.length) continue;
				REP.bad += eps.length;
				// episodes in chunks of <= 20 s; for each chunk the rat stays where it is if that is clear, else goes
				// (from wherever it is) to the nearest clear spot round P; it returns to P when contact pauses > 6 s
				const chunks = [];
				for (const e of eps) for (let c0 = e.a; c0 <= e.b + 1e-6; c0 += 20) chunks.push({ a: c0, b: Math.min(e.b, c0 + 19), env: e.env, rat: e.rat });
				const out = [];
				let cur = a, loc = P, locYaw = null;
				const stayClear = (q, segs2, t0, t1, ratLim) => !runSamples(id, segs2, q, t0, t1, CLEAR).some((x) => x.env >= CLEAR || x.rat >= ratLim);
				for (let ci = 0; ci < chunks.length; ci++) {
					const e = chunks[ci], next = chunks[ci + 1];
					const ratLim = Math.max(CLEAR, e.rat * 0.5);
					const endHere = !next || next.a - e.b > 6; // contact pauses: back to P after this chunk
					// already away and still clear: stay
					if (loc !== P && stayClear(loc, piece(segs, cur, e.b + 1, loc), cur, Math.min(b, e.b + 1), ratLim)) {
						// (the stretch [cur, e.b+1] stays at loc; appended when leaving)
					} else {
						let done = false, tried = 0;
						for (const q of spotsAround(P, e.a, 0.3, 0.02)) {
							if (++tried > 70) break;
							const dd = loc.distanceTo(q), dW = dd / gaitSpeed(dd) + 0.5;
							const wa = Math.max(cur, e.a - 0.75 - dW);
							if (wa + dW > e.a + 1.5 || wa + dW > b - 1) { REP.why.time = (REP.why.time || 0) + 1; continue; }
							const ya = segPose(segs, wa).yaw;
							const wIn = makeWalk(loc, q, wa, locYaw ?? ya, ya);
							const tEnd = Math.min(b, e.b + 1);
							{ const sm = runSamples(id, piece(segs, wIn.t1, tEnd, q), q, wIn.t1, tEnd, CLEAR); const be = sm.some((x) => x.env >= CLEAR), br = sm.some((x) => x.rat >= ratLim); if (be || br) { REP.why[be ? "env" : "rat"] = (REP.why[be ? "env" : "rat"] || 0) + 1; if (be && ENVD) { const k = ENVD.mesh + "|" + ENVD.grp; REP.envWhy[k] = (REP.envWhy[k] || 0) + 1; } continue; } }
							if (pathDepth(id, wIn) >= TH) { REP.why.path = (REP.why.path || 0) + 1; continue; }
							out.push(...piece(segs, cur, wa, loc === P ? null : loc), wIn);
							cur = wIn.t1; loc = q; locYaw = ya;
							REP.moved++;
							REP.log.push({ id, a: +e.a.toFixed(1), b: +e.b.toFixed(1), env: +e.env.toFixed(3), rat: +e.rat.toFixed(3), to: [+q.x.toFixed(3), +q.z.toFixed(3)], r: +P.distanceTo(q).toFixed(3) });
							done = true;
							break;
						}
						if (!done) { REP.noSpot++; REP.log.push({ id, a: +e.a.toFixed(1), b: +e.b.toFixed(1), env: +e.env.toFixed(3), rat: +e.rat.toFixed(3), noSpot: true }); }
					}
					if (loc !== P && endHere) {
						// back to P once this chunk is over (and before the run ends)
						const dd = loc.distanceTo(P), dW = dd / gaitSpeed(dd) + 0.5;
						const wb = Math.min(b - dW, Math.max(cur, e.b + 0.75));
						const yb = segPose(segs, Math.min(b - 1e-3, wb + dW)).yaw;
						const wOut = makeWalk(loc, P, wb, locYaw ?? yb, yb);
						if (pathDepth(id, wOut) >= TH) REP.log.push({ id, t: +wb.toFixed(1), backPath: true });
						out.push(...piece(segs, cur, wb, loc), wOut);
						cur = wOut.t1; loc = P; locYaw = null;
					}
				}
				if (cur > a) { out.push(...piece(segs, cur, b, null)); L.splice(pi, j - pi + 1, ...out); i = pi + out.length - 1; }
			}
		}
	}
	setTime(opts.t ?? 0);

	return {
		update, setTime,
		setLookTarget(p) { userLook = p ? p.clone() : null; },
		enterDance, exitDance, danceData,
		poke: (id, arg) => !!poke(id, arg)?.reacted, pokeInfo: poke, ratOf, hover, lookAt: cursorLook,
		pickables: () => ids.map((id) => ({ id, object: ratObjects[id], radius: 0.07 })),
		get reacting() { return Object.keys(REACT); },
		onEvent(fn) { listeners.push(fn); return () => listeners.splice(listeners.indexOf(fn), 1); },
		eventsBetween: (a, b) => CLIP_EVENTS.filter((e) => e.t > a && e.t <= b),
		get dancing() { return curW > 0; },
		// what a rat is doing at cycle time t (checks exempt airborne hops and deliberate tuck-ins)
		stateOf(id, t = time) {
			if (!SEG[id]) return null;
			const tt = ((recipeTime(t) % CYCLE) + CYCLE) % CYCLE, s = SEG[id][segAt(id, tt)];
			return { kind: s.kind, clip: s.clip, airborne: s.kind === "hop", inside: s.kind === "idle" && !!place(R_[id].home || id).inside };
		},
		get recipeTime() { return recipeTime(time); },
		get time() { return time; },
		duration: CYCLE,
		count: ids.length,
		rats: ids,
		ratObjects,
		rigs,
		objects,
		schedule: { segments: SEG, objects: OBJ, states: OST, tasks: taskEnd },
		reserve: RES,
		repair: REP,
		// §25b: the compiled (planned, unbaked) pose of a rat at recipe time t: root, yaw, clip and clip time
		planPoseAt(id, t) { const L = SEG[id], s = L[segIdx(L, t)], q = ratPose(s, t); return { p: q.p, yaw: q.yaw, clip: s.clip, tau: typeof s.tau === "function" ? s.tau(t) : t - s.t0, kind: s.kind }; },
		_planDbg: { blockersAt: (t, y) => blockersAt(t, y, 0), looseBlockers: (t, y) => looseBlockers(t, y, 0), counter },
		// §25 diagnostic: a rat body (capsule) standing/walking into a resting object, per sample (not held, and
		// not an object this rat holds or handles within +-1.5 s)
		planObjConflicts(dt = 0.5) {
			const out = [];
			for (const id of ids) for (let t = 0; t < CYCLE; t += dt) {
				const L = SEG[id], s = L[segIdx(L, t)], q = ratPose(s, t);
				const c = objClash(q.p, q.yaw, t, t, 0);
				if (!c) continue;
				const k = c.o.slice(4), mine = OBJ[k].some((iv) => (iv.rat === id || iv.rats?.includes(id)) && iv.t0 < t + 1.5 && (iv.t1 ?? Infinity) > t - 1.5);
				if (mine) continue;
				out.push({ id, t, o: c.o, kind: s.kind + (s.fill ? ":fill" : ""), clip: s.clip });
			}
			const ep = [];
			for (const c of out) { const e = ep.find((x) => x.id === c.id && x.o === c.o && c.t - x.t1 <= dt * 1.5); if (e) e.t1 = c.t; else ep.push({ ...c, t0: c.t, t1: c.t }); }
			return ep;
		},
		// §25 diagnostic: rat x rat capsule overlaps in the COMPILED plan (before bake / resolvers), sampled every dt
		planConflicts(dt = 0.25, sep = cfg.capSep ?? 0.058) {
			const out = [];
			for (let t = 0; t < CYCLE; t += dt) {
				const P = ids.map((id) => { const L = SEG[id], s = L[segIdx(L, t)]; return { s, ...ratPose(s, t) }; });
				for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
					const a = P[i], b = P[j];
					if (Math.abs(a.p.y - b.p.y) > 0.05 || Math.abs(a.p.x - b.p.x) > 0.2 || Math.abs(a.p.z - b.p.z) > 0.2) continue;
					if (a.s.team && a.s.team.has(ids[j]) && b.s.team && b.s.team.has(ids[i])) continue;
					if (/^(give|take)/.test(a.s.clip || "") && /^(give|take)/.test(b.s.clip || "")) continue;
					const g = capGap(a.p, a.yaw, b.p, b.yaw);
					if (g < sep) out.push({ t: +t.toFixed(2), a: ids[i], b: ids[j], depth: +(sep - g).toFixed(3), ka: a.s.kind, kb: b.s.kind, x: +a.p.x.toFixed(2), z: +a.p.z.toFixed(2) });
				}
			}
			// episodes: merge consecutive samples of a pair
			const ep = [];
			for (const c of out) { const e = ep.find((x) => x.a === c.a && x.b === c.b && c.t - x.t1 <= dt * 1.5); if (e) { e.t1 = c.t; e.depth = Math.max(e.depth, c.depth); e.kinds.add(c.ka + "/" + c.kb); } else ep.push({ a: c.a, b: c.b, t0: c.t, t1: c.t, depth: c.depth, x: c.x, z: c.z, kinds: new Set([c.ka + "/" + c.kb]) }); }
			return ep.map((e) => ({ ...e, kinds: [...e.kinds].join(",") }));
		},
		// world-space XZ boxes of the props at cycle time t (for dance paths, the engine, debugging)
		obstacles: (t = 0) => obstacles.map((o) => { const c = o.obj ? objPosAt(o.obj, t) : o.anchor; return { name: o.name, obj: o.obj, min: c.clone().add(o.min), max: c.clone().add(o.max) }; }),
		events: { tasks: taskEnd },
		ground,
		place,
		config: cfg,
		_resolveProbe(id, t) { evaluate(t, 0, false); buildSettleCache(t); const o = ratObjects[id], b = new THREE.Box3(o.position.clone().addScalar(-0.13), o.position.clone().addScalar(0.13)); return (resolveBoxes = null, settleCache.targets.filter((n) => { n.updateWorldMatrix(true, false); if (!n.geometry.boundingBox) n.geometry.computeBoundingBox(); return n.geometry.boundingBox.clone().applyMatrix4(n.matrixWorld).intersectsBox(b); }).map((n) => [n.name, !!n.geometry.boundsTree, settleCache.owner.get(n) || null])); },
		setTouchups(list) { TOUCH = Array.isArray(list) ? list.slice() : []; },
		get touchups() { return TOUCH.slice(); },
		bake: { fingerprint, get active() { return !!BAKE; }, sample: bakeSample, collisionData: () => ({
			hf: HF && { x0: HF.x0, z0: HF.z0, cell: HF.cell, nx: HF.nx, nz: HF.nz, L: HF_L, levels: Array.from(HF.levels) },
			surfaces: surfaces.map((x) => ({ ...x })),
			obstacles: obstacles.map((o) => ({ name: o.name, obj: o.obj || null, anchor: o.anchor.toArray(), min: o.min.toArray(), max: o.max.toArray() })),
			places: Object.fromEntries(Object.keys(cfg.places || {}).map((k) => { const r = place(k); return [k, { p: r.p.toArray(), yaw: r.yaw, src: r.src }]; })),
			fromCollision: !!COLL,
		}) },
	};
}

// §11 module contract: the engine may call install() instead of createDirector().
export async function install(root, ctx) {
	if (!ctx?.animGltf || !ctx?.scene) return null;
	const d = await createDirector({ scene: ctx.scene, anims: ctx.animGltf, props: ctx.propsApi?.dyn || {}, stands: ctx.propsApi?.stands || {}, quality: ctx.quality, ratFactory: ctx.ratFactory });
	return { update: (dt) => d.update(dt), dispose() {}, director: d };
}
