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
import { dishModel } from "../world/dishes.js";
import * as THREE from "three";
import { createRig, readAnimMeta, retargetClips, rng, propCorrection } from "./rig.js";
import { createCollide } from "./collide.js";
import { compileStage, holdOf } from "./stage.js";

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
// the scallions are long along holder +X, flat along Z: laid down, X points forward and Z up (LAY_FLAT stood the bunch on its leaf tips)
const LAY_LONG_X = _basis([0, 0, 1], [1, 0, 0], [0, 1, 0]);
const layFlat = (o) => (o.type === "scallion" ? LAY_LONG_X : LAY_FLAT);
// layRoll (deg, per object): a laid-down tool turned about its long axis (holder +Y, the tool axis), e.g. a pastry brush flat on its bristle face
const layRollQ = (o) => (o._layRollQ ||= new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), THREE.MathUtils.degToRad(o.layRoll)));
export const PROP_AXES = { knife: TOOL_AXES, paring_knife: TOOL_AXES, spoon: TOOL_AXES, chopsticks: TOOL_AXES, spider: TOOL_AXES, ladle: TOOL_AXES, tasting_spoon: TOOL_AXES, chopsticks_long: TOOL_AXES, scallion: TOOL_AXES, spatula: TOOL_AXES, egg: TOOL_AXES, egg_shell: TOOL_AXES, salt_cellar: TOOL_AXES, sponge: TOOL_AXES, towel: TOOL_AXES, brush: TOOL_AXES, pastry_brush: TOOL_AXES };
// a long tool carried (not wielded) points ahead of its carrier and up: with the bare heading its tool axis (+Y) stood
// on end, a 30 cm ladle held aloft like a flag. deg = tilt above the horizontal.
const LONG_TOOL = /^(knife|paring_knife|spoon|chopsticks|chopsticks_long|spider|ladle|tasting_spoon|spatula|brush|pastry_brush)$/;
const _tilt = (deg) => new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -THREE.MathUtils.degToRad(deg)).multiply(LAY_FLAT);
const CARRY_TILT = { mouth: _tilt(24), both: _tilt(48) };
const carryTilt = (o, mode) => (LONG_TOOL.test(o.type) ? CARRY_TILT[mode] : null);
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
	const made = dishModel(type, state);
	if (made) return made;
	const g = new THREE.Group();
	const add = (geo, m, p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1]) => { const x = new THREE.Mesh(geo, m); x.position.set(...p); x.rotation.set(...r); x.scale.set(...s); g.add(x); return x; };
	switch (type) {
		case "egg":
			if (state === "shells") { add(new THREE.SphereGeometry(0.011, 12, 8, 0, 6.28, 0, 1.6), mat("#efe6d6", { side: 2 }), [0.006, 0.006, 0], [0.4, 0, 2.6]); add(new THREE.SphereGeometry(0.011, 12, 8, 0, 6.28, 0, 1.6), mat("#efe6d6", { side: 2 }), [-0.008, 0.005, 0.004], [-0.3, 0, 2.4]); }
			else add(new THREE.SphereGeometry(0.0115, 16, 12), mat("#f2e7d4"), [0, 0.0145, 0], [0, 0, 0], [1, 1.28, 1]);
			break;
		case "carton": { // a 2 x 2 pulp egg carton in the old 0.08 x 0.035 x 0.11 box (the plan's footprint and grips are unchanged)
			const pulp = mat("#cdbfa3", { roughness: 1, side: 2 }), W = 0.08, D = 0.11, top = 0.022, cells = [[-0.022, -0.029], [0.022, -0.029], [-0.022, 0.029], [0.022, 0.029]];
			const deck = new THREE.Shape(); deck.moveTo(-W / 2, -D / 2); deck.lineTo(W / 2, -D / 2); deck.lineTo(W / 2, D / 2); deck.lineTo(-W / 2, D / 2); deck.closePath();
			for (const [x, z] of cells) { const h = new THREE.Path(); h.absarc(x, -z, 0.0175, 0, Math.PI * 2, true); deck.holes.push(h); }
			add(new THREE.ExtrudeGeometry(deck, { depth: 0.002, bevelEnabled: false, curveSegments: 20 }).rotateX(-Math.PI / 2), pulp, [0, top - 0.002, 0]);
			const cup = new THREE.LatheGeometry([[0.0001, 0.001], [0.009, 0.0012], [0.0135, 0.006], [0.0165, 0.014], [0.0175, top]].map(([r, y]) => new THREE.Vector2(r, y)), 20);
			for (const [x, z] of cells) add(cup, pulp, [x, 0, z]);
			add(new THREE.BoxGeometry(W, top - 0.004, 0.002), pulp, [0, (top - 0.004) / 2, -D / 2 + 0.001]); add(new THREE.BoxGeometry(W, top - 0.004, 0.002), pulp, [0, (top - 0.004) / 2, D / 2 - 0.001]); // end walls
			add(new THREE.BoxGeometry(0.002, top - 0.004, D), pulp, [-W / 2 + 0.001, (top - 0.004) / 2, 0]); add(new THREE.BoxGeometry(0.002, top - 0.004, D), pulp, [W / 2 - 0.001, (top - 0.004) / 2, 0]); // side walls
			add(new THREE.CylinderGeometry(0.0028, 0.006, 0.013, 10), pulp, [0, top + 0.0065, 0]); // the centre post between the cups
			break;
		}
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
// {v, fp, hf:{x0,z0,cell,nx,nz,L,q}, surfaces, obstacles, sizes, places, asides}, pad to 4, Uint8 level count per cell,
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
	return { head, hf: { x0, z0, cell, nx, nz, levels }, surfaces: head.surfaces || [], obstacles: head.obstacles || [], sizes: head.sizes || {}, places };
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
	const STRICT = !!cfg.strict; // a stage script (stage.js): nothing is moved away from where the script puts it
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

	// (stage script) the ways that were found when it was last checked: see stage.js, `kept`. ?ways=0: look for them again
	let WAYS = null;
	if (cfg.strict && cfg.ways && opts.ways !== null && !(typeof location !== "undefined" && new URLSearchParams(location.search).get("ways") === "0")) {
		try { const j = await (await fetch(cfg.ways)).json(); if (j.collision === COLL?.head.fp) WAYS = j.ways; else console.info("[director] the kept ways are from another room"); } catch (e) { console.info("[director] no kept ways:", e.message); }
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
		const cp = STRICT ? null : COLL?.places[name];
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
	// the worktop's front edge: a root this close to it leaves the hips, or a whole sprawl, in the air (tools/check_cycle.mjs rat_edge)
	const EDGE_Z = cfg.edgeClear ?? -0.05;
	const nearEdge = (x, y, z, m = EDGE_Z) => z > m && z < 0.1 && x > -2.04 && x < 1.05 && Math.abs(y - 0.92) < 0.015;
	const offEdge = (p) => (nearEdge(p.x, p.y, p.z) ? new THREE.Vector3(p.x, p.y, EDGE_Z) : p);
	function onLevel(x, z, y, r = 0) {
		if (r > 0 && nearEdge(x, y, z, EDGE_Z + 0.001)) return false;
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
		o.was = { parent: n.parent, p: n.position.clone(), q: n.quaternion.clone(), s: n.scale.clone() };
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
	const MODEL = { scallion_rinsed: "scallion_bunch" }; // states drawn by another state's model (the washed bunch fell back to five green tubes)
	function visualFor(obj, state) {
		const key = state || "_";
		if (obj.adopted) {
			const n = obj.adopted;
			// state_<name> nodes may sit at any depth (prop_wok/wok_contents/state_scramble); state_x_2 = variant
			if (!obj.stateNodes) { obj.stateNodes = []; n.traverse((c) => { const m = /^state_(.+?)(_\d+)?$/.exec(c.name); if (m) obj.stateNodes.push([c, m[1]]); }); }
			const want = obj.show?.[state] || state; // alias: e.g. raw1..raw4 -> state_raw (+ levels)
			if (obj.stateNodes.length) for (const [c, nm] of obj.stateNodes) c.visible = nm === want;
			if (obj.levels && obj.levels[state] != null) setLevel(n, obj.levels[state]);
			const eggs = +/^raw(\d)$/.exec(state)?.[1] || 9; // as many yolks as eggs cracked so far (the first egg put four in the bowl)
			for (const y of (obj.yolks ||= [0, 1, 2, 3].map((i) => n.getObjectByName("yolk_" + i)).filter(Boolean))) { y.visible = +y.name.slice(5) < eggs; y.position.y = (y.userData.y0 ??= y.position.y) - ([0, 0.0155, 0.0122, 0.0065][eggs] || 0); if (eggs < 9) setLevel(y, 0.85 + 0.0375 * eggs); } // (each its full size, sunk in the white: they swelled with the level)
			if (obj.type === "compost") { const c = (obj.heap ??= n.getObjectByName("compost_contents") || false); if (c) c.visible = state !== "empty"; } // (level 0 still drew a small heap: it came back from the bin with scraps in it)
			n.visible = state !== "gone";
			return { set visible(v) {}, get visible() { return true; } };
		}
		const dyn = props.dyn || props;
		const node = (dyn && (dyn[MODEL[`${obj.type}_${state}`] || `${obj.type}_${state}`] || dyn[obj.type])) || null;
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
		if (!STRICT && own && hasClip(own) && postureOf(own) === S.posture) return own; // (idle_breathe and look_around are filed as reared but stand on all fours)
		return S.posture === "reared" ? (hasClip("reared_idle") ? "reared_idle" : "idle") : hasClip("fours_idle") ? "fours_idle" : "idle";
	};
	for (const id of ids) {
		const home = place(R_[id].home || id);
		rs[id] = { t: 0, p: home.p.clone(), yaw: home.yaw + THREE.MathUtils.degToRad(R_[id].faceYaw || 0), holding: null, lastAct: null, posture: R_[id].posture || (R_[id].idle && meta[R_[id].idle]?.posture) || "fours" };
		SEG[id] = [];
	}
	for (const o of Object.values(objects)) {
		const later = STRICT && !o.in && ((!o.at && !o.node) || o.at === "auto" || o.at === "hand" || typeof o.at === "object"); // the stage compiler finds out where it is
		const at = o.in ? null : later ? { p: new THREE.Vector3(0, -2, 0), yaw: 0 } : o.at && o.at !== "auto" ? place(o.at) : o.anchor ? { p: o.anchor, yaw: 0 } : place("nowhere");
		OBJ[o.id] = [{ t0: 0, mode: o.in ? "in" : "at", in: o.in, slot: o.slot, rot: o.in && o.slotRot ? new THREE.Quaternion().setFromEuler(new THREE.Euler(...o.slotRot.map((v) => (v * Math.PI) / 180))) : null, p: at ? at.p.clone().add(V3(o.slot)) : null, yaw: o.yaw != null ? THREE.MathUtils.degToRad(o.yaw) : at?.yaw || 0 }]; // slotRot (deg): how it sits in its container (eggs upright in the carton cups)
		OST[o.id] = [{ t: 0, state: o.state }];
	}
	// homes inside a prop's box start at its edge instead (unless the place says inside: true)
	if (!STRICT) for (const id of ids) if (!R_[id].pinned && !place(R_[id].home || id).inside) rs[id].p.copy(footing(clearSpot(offEdge(rs[id].p), 0), 0));
	// §23a: waiting rats spread out (no herds): relax homes to >= HOME_GAP apart on their support,
	// out of props; then a little seeded variety in facing so they do not all stare the same way
	if (!STRICT) {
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
	let SRC = null; // provenance: "<task>#<step index>" of the step being compiled (tools/check_cycle.mjs names it)
	function addSeg(id, seg) {
		const S = rs[id];
		if (SRC && !seg.src) seg.src = SRC;
		// fill any gap since the last segment (S.t can be bumped to a step's start with no segment)
		const L = SEG[id], tEnd = L.length ? L[L.length - 1].t1 : 0;
		if (seg.t0 > tEnd + 1e-6) L.push({ t0: tEnd, t1: seg.t0, kind: "idle", clip: idleClip(id), p: S.p.clone(), yaw: S.yaw, src: SRC });
		SEG[id].push(seg);
		S.t = seg.t1;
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
	// something the director places (a tin, a bowl's rim, a folded towel) holds a rat at this height
	const onLooseTop = (p, t) => obstacles.some((o) => {
		if (!o.obj) return false; // (fixed things are in the height grid)
		const iv = ivAt(o.obj, t);
		if (iv.mode !== "at" && iv.mode !== "in") return false;
		const c = objPosAt(o.obj, t);
		return Math.abs(c.y + o.max.y - p.y) < 0.02 && p.x > c.x + o.min.x - 0.01 && p.x < c.x + o.max.x + 0.01 && p.z > c.z + o.min.z - 0.01 && p.z < c.z + o.max.z + 0.01;
	});
	// the height of the support under a walk, by arclength: a leg between two heights (or between two spots on a crate with
	// a gap in between) used to be a straight line through the air. The rat stays on its level, steps down where that
	// ends and up onto a lip of up to 4.5 cm (the cutting board); slots under 4.5 cm wide are walked over. It costs no
	// time, so the schedule does not move. null: the ground is not known here, keep the straight line.
	const STEP_UP = 0.045, MAX_DROP = 0.16;
	function groundProfile(at, d, t, loose) {
		const ds = 0.01, n = Math.max(1, Math.ceil(d / ds)), P = [], G = [];
		for (let i = 0; i <= n; i++) P.push(at((d * i) / n));
		for (const q of [P[0], P[n]]) if (Math.abs(ground(q.x, q.z, q.y + 0.012, 0) - q.y) > 0.012 && loose(q, t)) return null;
		let y = P[0].y;
		{ const g = ground(P[0].x, P[0].z, y + 0.012, 0); if (!(g > 0) || y - g > MAX_DROP) return null; }
		const cap = Math.max(P[0].y, P[n].y) + STEP_UP; // one lip, never a stack of them
		const sup = (i) => ground(P[i].x, P[i].z, Math.min(cap, y + STEP_UP), 0);
		for (let i = 0; i <= n; i++) {
			const g = sup(i);
			if (g > y + 0.004) y = g;
			else if (g < y - 0.004) {
				let j = i; // a slot between two bars, or the end of this level?
				while (j <= n && j - i < 5 && sup(j) < y - 0.004) j++;
				const slot = j <= n && j - i < 5;
				if (!slot && g > 0 && y - g < MAX_DROP) y = g;
			}
			G.push(y);
		}
		if (Math.max(...G) - Math.min(...G) < 0.004 && Math.abs(G[0] - P[0].y) < 0.004 && Math.abs(G[n] - P[n].y) < 0.004) return null;
		// steps: up before the lip, down after the edge, eased over a stride
		const H = G.slice();
		for (let i = 1; i <= n; i++) {
			const dy = G[i] - G[i - 1];
			if (Math.abs(dy) < 0.004) continue;
			const w = Math.min(8, Math.max(4, Math.round(Math.abs(dy) * 80)));
			if (dy > 0) for (let k = 1; k <= w && i - k >= 0; k++) H[i - k] = Math.max(H[i - k], G[i - 1] + dy * smooth(1 - k / (w + 1)));
			else for (let k = 0; k < w && i + k <= n; k++) H[i + k] = Math.max(H[i + k], G[i] - dy * (1 - smooth((k + 1) / (w + 1))));
		}
		H[n] = G[n];
		return (s) => { const f = THREE.MathUtils.clamp((s / d) * n, 0, n), i = Math.min(n - 1, Math.floor(f)); return H[i] + (H[i + 1] - H[i]) * (f - i); };
	}
	function walk(id, to, opt = {}) {
		const S = rs[id];
		curWalker = id;
		const req = to.clone();
		if (!R_[id].pinned) to = offEdge(to);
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
			// how far from a perch at height y (going along dir) its edge and a landing below it are: [distance, landing height]
			const leap = (p, dir, y, f0, drop) => {
				let first = null;
				for (let f = f0; f <= 0.17; f += 0.01) {
					const x = p.x + dir.x * f, z = p.z + dir.z * f, g = ground(x, z, y + 0.01, 0);
					if (!(g > 0) || y - g < drop) continue;
					first ??= [f, g];
					// room to land: nothing much higher or lower round the spot (grate bars, 3.5 cm, are ground enough)
					if ([0, 1, 2, 3, 4, 5].every((k) => Math.abs(ground(x + Math.cos(k * 1.047) * RAT_R, z + Math.sin(k * 1.047) * RAT_R, y + 0.01, 0) - g) < 0.04)) return [f, g, true];
				}
				return first;
			};
			// from one perch to another of much the same height with lower ground between them: down, across, and a hop up at
			// the end (the walk came down off the books, could not climb the box by the wok and hung off the range, 533 s)
			if (Math.abs(dy) <= 0.03 && !opt.pts && !opt.straight && !opt.via && cfg.followGround !== false) {
				const dir = b.clone().sub(a).setY(0), dl = dir.length();
				if (dl > 0.2 && Math.abs(ground(b.x, b.z, b.y + 0.005, 0) - b.y) < 0.012) {
					dir.normalize();
					const A = leap(a, dir, a.y, meta.hop_down?.hop?.fwd ?? 0.06, 0.04), B = leap(b, dir.clone().negate(), b.y, meta.hop_up?.hop?.fwd ?? 0.06, 0.04);
					if (A && B && A[0] + B[0] < dl - 0.03) {
						pts.splice(i, 0, a.clone().addScaledVector(dir, A[0]).setY(A[1]), b.clone().addScaledVector(dir, -B[0]).setY(B[1]));
						i--; continue;
					}
				}
			}
			if (Math.abs(dy) > 0.03 && !opt.pts) { // (a given path, a pair carry, is walked whole: no hop with a bowl between two rats)
				const clip = dy > 0 ? "hop_up" : "hop_down";
				const hm = meta[clip]?.hop || { fwd: 0.06, takeoff: 0.33, land: 0.63 };
				let fwd = opt.hopFwd ?? hm.fwd; // a lane hop onto the range ledge is one longer diagonal leap (head clear of the ledge face)
				const dir = b.clone().sub(a).setY(0);
				const dl = dir.length();
				// §24c: going DOWN to a far spot, hop off first and walk on the lower level (walking at the tin's or the
				// ledge's height to 6 cm short of a target 1.7 m away floated the noodle cook 81 mm across the hob)
				if (dy < 0 && dl - fwd > 0.02 && cfg.hopFirst !== false) {
					// past the edge, not onto the same box again; if the way ahead is blocked (the wok), off another side
					let L = null;
					for (const deg of dl > 0.2 ? [0, 30, -30, 60, -60, 90, -90, 120, -120, 150, -150, 180] : [0]) {
						const u = dir.clone().normalize().applyAxisAngle(new THREE.Vector3(0, 1, 0), THREE.MathUtils.degToRad(deg)), q = leap(a, u, a.y, fwd, 0.03);
						if (!q || (!q[2] && dl > 0.2)) continue;
						const c = a.clone().addScaledVector(u, q[0]).setY(q[1]);
						if (nearEdge(c.x, c.y, c.z)) continue;
						L = c; break;
					}
					if (L && (dl > 0.2 || dl - L.distanceTo(a) > 0.02)) { pts.splice(i, 0, L); i--; continue; }
				}
				if (dy > 0 && !opt.hopFwd) { const q = leap(b, dir.clone().normalize().negate(), b.y, fwd, 0.03); if (q && q[0] < dl) fwd = q[0]; } // take off before the box, not inside it
				const edge = a.clone().add(dir.clone().setLength(Math.max(0, dl - fwd)));
				if (dl - fwd > 0.01) walkLeg(id, a, edge, opt);
				if (QUAD && S.posture === "reared" && hasClip("settle")) act(id, "settle", { start: opt.start });
				const t0 = Math.max(S.t, opt.start ?? 0);
				const yaw = yawTo(edge, b);
				addSeg(id, { t0, t1: t0 + clipLen(clip), kind: "hop", clip, tau: (t) => t - t0, from: S.p.clone(), to: b.clone(), yaw, hop: hm });
				if (QUAD) S.posture = "fours";
				S.p.copy(b);
				S.yaw = yaw;
			} else walkLeg(id, a, b, opt);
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
	const segNear = (p, q, [cx, cz, r]) => { const dx = q.x - p.x, dz = q.z - p.z, l = dx * dx + dz * dz, u = l > 1e-12 ? THREE.MathUtils.clamp(((cx - p.x) * dx + (cz - p.z) * dz) / l, 0, 1) : 0; return Math.hypot(p.x + dx * u - cx, p.z + dz * u - cz) < r - 1e-5; };
	// shortest path a->b around the boxes (visibility graph over box corners, Dijkstra)
	// §24c: walk paths also go around loose resting objects (serving bowls, the pot, colander, carton, plates):
	// the chef walked through bowl_1. Footprint half-size per object from its solid box (cached; tools and
	// small food are left out). Destinations are not nudged by these (stations stand right beside them).
	const FOOT = {}, SIZE = {};
	// an object's solid box in its own frame. Most props load after the plan is made: measured then, a bowl was a box of no
	// size, and every route went through the bowls, the tomatoes and the dishes. The sizes come with the collision data.
	const HOLDF = {}, holdFrame = (k) => (HOLDF[k] ||= holdOf(sizeOf(k), objects[k], !!PROP_AXES[objects[k].type] && !objects[k].restUpright));
	const sizeOf = (k) => {
		if (SIZE[k]) return SIZE[k];
		const b = COLL?.sizes?.[k];
		return (SIZE[k] = b ? new THREE.Box3(V3(b.min), V3(b.max)) : measure(k));
	};
	const measure = (k) => {
		const h = objects[k].holder, q = h.quaternion.clone(), pp = h.position.clone();
		h.quaternion.identity(); h.position.set(0, 0, 0);
		const bx = solidBox(h);
		h.quaternion.copy(q); h.position.copy(pp); h.updateWorldMatrix(true, true);
		return bx;
	};
	const footOf = (k) => {
		if (FOOT[k] !== undefined) return FOOT[k];
		const o = objects[k];
		if (!o?.holder || PROP_AXES[o.type]) return (FOOT[k] = 0);
		const bx = sizeOf(k), h = bx.isEmpty() ? 0 : Math.max(bx.max.x - bx.min.x, bx.max.z - bx.min.z) / 2;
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
			out[out.length - 1].round = [c.x, c.z, f];
		}
		return out;
	}
	// a box whose padding reaches the start or the end used to be dropped, so a rat stationed beside a bowl walked
	// straight through it: pull the padding in on that box only, until both ends are outside it (null: an end is truly inside)
	const fitBox = (a, b, bx, pad) => {
		for (const f of [0, 0.25, 0.5, 0.75, 1]) {
			const q = [bx[0] + pad * f, bx[1] + pad * f, bx[2] - pad * f, bx[3] - pad * f];
			if (!inBox(a, q) && !inBox(b, q)) return q;
		}
		return null;
	};
	const ROUTE_R = cfg.routeRadius ?? 0.045; // a walking rat is ~10 cm long and swings round corners: more room than its standing radius where there is any
	const pathLen = (P) => { let l = 0; for (let i = 1; i < P.length; i++) l += P[i].distanceTo(P[i - 1]); return l; };
	// the roomy way, unless a slightly tighter one saves a real detour (a rat went 2 m round the tomatoes to get 30 cm)
	function route(a, b, t, infl = ROUTE_R, skipObj = null, strict = false, noLoose = false, band) {
		const P = routeAt(a, b, t, infl, skipObj, strict, noLoose, band);
		if (!P || strict || cfg.routeTight === false) return P;
		let best = P, bl = pathLen(P);
		const d = a.distanceTo(b);
		if (bl < d + 0.12) return P;
		for (const f of [0.8, 0.62, 0.45]) {
			const Q = routeAt(a, b, t, infl * f, skipObj, strict, noLoose, band), l = Q ? pathLen(Q) + (1 - f) * 0.35 : Infinity;
			if (l < bl && !(Q.length === 2 && P.length > 2 && !routeAt.free)) { bl = l; best = Q; }
		}
		return best;
	}
	function routeAt(a, b, t, infl = ROUTE_R, skipObj = null, strict = false, noLoose = false, band = [-0.665, EDGE_Z - 0.015]) { // band: the depths a strict route may use (a big load needs more room to the wall and to the edge)
		const near = (bx, pad) => (strict === true || cfg.routeFit === false ? (inBox(a, bx) || inBox(b, bx) ? null : bx) : fitBox(a, b, bx, pad));
		// a round thing is a circle, pulled in until both ends are outside it
		const ring = (bx, pad) => {
			const [cx, cz, f] = bx.round, da = Math.hypot(a.x - cx, a.z - cz), db = Math.hypot(b.x - cx, b.z - cz), R = Math.min(f + pad, da - 1e-4, db - 1e-4);
			if (R < (strict === true ? f + pad - 1e-3 : f * 0.6)) return null;
			const o = [cx - R, cz - R, cx + R, cz + R];
			o.c = [cx, cz, R];
			return o;
		};
		routeAt.free = false;
		const boxes = blockersAt(t, a.y, infl, skipObj).map((bx) => near(bx, infl)).concat(noLoose ? [] : looseBlockers(t, a.y, infl * 0.8, skipObj).map((bx) => ring(bx, infl * 0.8))).filter(Boolean);
		const ZB = cfg.routeZ || (strict ? band : [-0.665, -0.03]); // §24c: detour corners stay on the counter's depth (a pot carry went round by the window sill, a carry off the counter front)
		const clear = (p, q) => boxes.every((bx) => !(bx.c ? segNear(p, q, bx.c) : segHits(p, q, bx)));
		if (!boxes.length || clear(a, b)) { routeAt.free = true; return [a, b]; }
		const m = 0.006, nodes = [a, b];
		// a corner is usable at the level of either end: from the hob to the counter only the hob's own height counted, no
		// corner was left, and the pot went home in a straight line through the wok (378-412 s)
		const lv = [a.y, b.y], up = Math.max(...lv);
		const onWay = (x, z) => { const g = ground(x, z, up, 0.02); return lv.some((y) => Math.abs(g - y) < 0.02); };
		const corners = (bx) => (bx.c ? [0, 1, 2, 3, 4, 5, 6, 7].map((k) => { const an = ((k + 0.5) * Math.PI) / 4, R = bx.c[2] / Math.cos(Math.PI / 8) + 0.002; return [bx.c[0] + Math.cos(an) * R, bx.c[1] + Math.sin(an) * R]; }) : [[bx[0] - m, bx[1] - m], [bx[2] + m, bx[1] - m], [bx[0] - m, bx[3] + m], [bx[2] + m, bx[3] + m]]);
		for (const bx of boxes) for (const [x, z] of corners(bx)) {
			const q = new THREE.Vector3(x, a.y, z);
			if ((z >= ZB[0] && z <= ZB[1] || Math.abs(x) > 2.1) && !boxes.some((o) => (o.c ? Math.hypot(q.x - o.c[0], q.z - o.c[1]) < o.c[2] : inBox(q, o))) && onWay(x, z)) nodes.push(q);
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
			if (cfg.routeSqueeze !== false && infl > RAT_R * 0.4) return routeAt(a, b, t, infl * (strict ? 0.9 : 0.75), skipObj, strict, noLoose, band);
			if (!noLoose && cfg.routeNoLoose !== false) return routeAt(a, b, t, strict ? RAT_R : ROUTE_R, skipObj, strict, true, band); // loose things (jars, salt) fence it in: at least go round the fixed ones (the ice-bath glass)
			return strict ? null : [a, b]; // still boxed in: walk straight, better than standing still
		}
		const path = [];
		for (let i = 1; i >= 0; i = prev[i]) path.unshift(nodes[i]);
		return path;
	}
	// --- two rats carrying a load between them (carry: obj, rats: [a, b]) --------------------------------------------
	// Like movers: they take hold on level ground either side of it, facing it, turn to single file for the trip (side by
	// side a pot and its carriers are 36 cm wide, wider than any lane on this counter: they went through the wok, the ice
	// bath and the mug), and turn again to set it down where both of them stand level.
	// -> { a: [Vector3], b: [Vector3], c: [Vector3] }: the three paths, sampled together
	function pairPlan(obj, a, b, p0, to, D, half, t, handles) { // handles: the world angle of its handles, if it has any (taken hold of there)
		const floorAt = (c) => ground(c.x, c.z, c.y + 0.005, 0) || c.y; // the level under the load, not the load's own height (the top bowl of a stack)
		const boxesAt = (y, infl) => blockersAt(t, y, infl, obj).concat(looseBlockers(t, y, infl, obj));
		const front = EDGE_Z + 0.02, V = (c, ang, d) => new THREE.Vector3(c.x + Math.cos(ang) * d, c.y, c.z + Math.sin(ang) * d);
		const R = RAT_R * 0.7, ring = [[0, 0], [R, 0], [-R, 0], [0, R], [0, -R]];
		// how badly a carrier stands at q, for a load over floor f (0: level and clear)
		const stand = (q, f, boxes) => {
			let w = 0;
			for (const [u, v] of ring) {
				const g = ground(q.x + u, q.z + v, f + 0.1, 0);
				if (!(g > 0) || g < f - 0.045) w += 3; else if (Math.abs(g - f) > 0.012) w += 0.4 + Math.abs(g - f) * 15;
			}
			if (q.z > front - 0.02) w += 6 + (q.z - front) * 100;
			if (q.z < -0.645) w += 6 + (-0.645 - q.z) * 100; // the wall
			for (const bx of boxes) if (inBox(q, bx)) w += 3;
			return w;
		};
		const angs = Array.from({ length: 24 }, (_, i) => (i * Math.PI) / 12);
		const turnTo = (x, y) => { let d = (y - x) % (2 * Math.PI); if (d > Math.PI) d -= 2 * Math.PI; if (d < -Math.PI) d += 2 * Math.PI; return d; };
		// the load's own way: a lane for the load and one rat in front of it
		let cen = null;
		for (const k of [1.25, 1.1, 1, 0.9, 0.8, 0.7, 0.6, 0.5]) {
			if ((cen = route(p0.clone(), to.clone(), t, Math.max(half, RAT_R) * k, obj, "fit", false, [-0.68 + half, Math.min(EDGE_Z - 0.015, -half)]))) break;
		}
		// no lane that wide: the load may brush things, but never the wall (the pot went round the wok with its rim in the tiles)
		if (!cen) cen = route(p0.clone(), to.clone(), t, RAT_R, obj).map((q, i, l) => (i && i < l.length - 1 && q.z < half - 0.68 ? q.clone().setZ(half - 0.68) : q));
		const cum = [0]; for (let i = 1; i < cen.length; i++) cum.push(cum[i - 1] + Math.hypot(cen[i].x - cen[i - 1].x, cen[i].z - cen[i - 1].z));
		const L = cum[cum.length - 1], at = (s) => { s = THREE.MathUtils.clamp(s, 0, L); let i = 1; while (i < cen.length - 1 && cum[i] < s) i++; return cen[i - 1].clone().lerp(cen[i], cum[i] > cum[i - 1] ? (s - cum[i - 1]) / (cum[i] - cum[i - 1]) : 0); };
		const N = Math.max(8, Math.ceil(L / 0.015)), C = [], TH = [];
		for (let i = 0; i <= N; i++) { // corners rounded over 8 cm (less near the ends, which stay put)
			const s = (L * i) / N, r = Math.min(0.08, s, L - s), q = new THREE.Vector3();
			for (let k = -4; k <= 4; k++) q.add(at(s + (r * k) / 4));
			C.push(q.multiplyScalar(1 / 9));
		}
		for (let i = 0; i <= N; i++) { const p = C[Math.max(0, i - 4)], q = C[Math.min(N, i + 4)]; TH.push(Math.atan2(q.z - p.z, q.x - p.x)); }
		for (let i = 1; i <= N; i++) TH[i] = TH[i - 1] + turnTo(TH[i - 1], TH[i]);
		const F = C.map((c) => floorAt(c.clone().setY(p0.y + ((to.y - p0.y) * C.indexOf(c)) / N)));
		const bx0 = boxesAt(F[0], RAT_R * 0.8), near = (c, d) => (bx) => c.x > bx[0] - d && c.x < bx[2] + d && c.z > bx[1] - d && c.z < bx[3] + d;
		// the ends: every formation angle by how level and clear both stand
		const ends = (c, f, away) => angs.map((x) => ({ x, w: stand(V(c, x, D), f, bx0) + stand(V(c, x, -D), f, bx0) + away(x) })).sort((p, q) => p.w - q.w);
		const S0 = ends(C[0], F[0], (x) => (handles === null ? 0 : 5 * Math.abs(Math.sin(x - handles))) + 0.6 * (rs[a].p.distanceTo(V(C[0], x, D)) + rs[b].p.distanceTo(V(C[0], x, -D)))).slice(0, 4);
		const S1 = ends(C[N], F[N], () => 0).slice(0, 6);
		const file = L > 0.45, Lt = file ? Math.min(0.3, L * 0.4) : L;
		let best = null;
		for (const s0 of S0) for (const s1 of S1) for (const lead of file ? [0, Math.PI] : [0]) {
			const al = [], d0 = turnTo(s0.x, TH[0] + lead), base = TH.map((x) => x + lead);
			const k0 = base[0] - (s0.x + d0), d1 = turnTo(base[N] - k0, s1.x), dd = turnTo(s0.x, s1.x);
			for (let i = 0; i <= N; i++) {
				const s = (L * i) / N;
				al.push(file ? s0.x + d0 + (base[i] - base[0]) - d0 * (1 - smooth(s / Lt)) + d1 * smooth((s - (L - Lt)) / Lt) : s0.x + dd * smooth(s / L));
			}
			let w = (s0.w + s1.w) * 8 + 0.8 * (file ? Math.abs(d0) + Math.abs(d1) : Math.abs(dd));
			for (let i = 0; i <= N; i += 2) {
				const bxs = bx0.filter(near(C[i], D));
				w += 0.12 * (stand(V(C[i], al[i], D), F[i], bxs) + stand(V(C[i], al[i], -D), F[i], bxs));
				if (best && w > best.w) break;
			}
			if (!best || w < best.w) best = { w, al };
		}
		const lvl = (q, f) => { q.y = ground(q.x, q.z, f + 0.045, 0) || f; if (q.y < f - 0.045) q.y = f; return q; };
		return { w: best.w, c: C, a: C.map((c, i) => lvl(V(c, best.al[i], D), F[i])), b: C.map((c, i) => lvl(V(c, best.al[i], -D), F[i])) };
	}
	// walk the planned pair, in step: the slower of the two (the outside of a turn) sets the pace
	function pairMove(a, b, plan, t0, speed) {
		const clip = "carry_pair", v = Math.min(cfg.maxWalkSpeed ?? 0.42, speedOf(clip) * speed), N = plan.c.length - 1, T = [0], flat = (p, q) => Math.hypot(p.x - q.x, p.z - q.z);
		for (let i = 1; i <= N; i++) T.push(T[i - 1] + Math.max(flat(plan.c[i], plan.c[i - 1]), flat(plan.a[i], plan.a[i - 1]), flat(plan.b[i], plan.b[i - 1])) / v);
		const t1 = t0 + T[N];
		const idx = (t) => { const u = THREE.MathUtils.clamp(t - t0, 0, T[N]); let i = 1; while (i < N && T[i] < u) i++; return i - 1 + (u - T[i - 1]) / Math.max(1e-9, T[i] - T[i - 1]); };
		for (const [id, P] of [[a, plan.a], [b, plan.b]]) {
			const S = rs[id], cum = [0];
			for (let i = 1; i <= N; i++) cum.push(cum[i - 1] + flat(P[i], P[i - 1]));
			const lerpP = (Q, x) => { const i = Math.min(N - 1, Math.floor(x)); return Q[i].clone().lerp(Q[i + 1], x - i); };
			const prof = cfg.followGround === false ? null : groundProfile((s) => lerpP(P, (s / cum[N]) * N), cum[N], t0, onLooseTop);
			const pos = (t) => { const x = idx(t), p = lerpP(P, x); p.y = prof ? prof((x / N) * cum[N]) : P[0].y + ((P[N].y - P[0].y) * x) / N; return p; };
			const yaw0 = S.yaw, face = (t) => { const x = idx(t); return yawTo(lerpP(P, x), lerpP(plan.c, x)); };
			addSeg(id, {
				t0, t1, kind: "walk", clip, path: P.filter((q, i) => i % 6 === 0 || i === N), grounded: !!prof, pair: true,
				tau: (t) => { const x = idx(t), i = Math.min(N - 1, Math.floor(x)); return (cum[i] + (cum[i + 1] - cum[i]) * (x - i)) / (speedOf(clip) * 0.806); }, // a planted foot goes back 0.5 stride in 0.62 of a step: at the clip's own speed it would slide by a fifth
				pos, yaw: (t) => (t - t0 < 0.3 ? lerpAngle(yaw0, face(t), smooth((t - t0) / 0.3)) : face(t)),
			});
			S.p.copy(pos(t1)); S.yaw = face(t1); P[N].y = S.p.y;
			S.holdClip = null; S.posture = postureOf(clip) || S.posture;
		}
		return t1;
	}
	function walkLeg(id, a, b, opt) {
		const S = rs[id];
		if (a.distanceTo(b) < 0.004) return;
		S.holdClip = null;
		if (QUAD && S.posture === "reared" && hasClip("settle") && !(opt.clip && postureOf(opt.clip) === "reared")) act(id, "settle", { start: opt.start });
		const t0 = Math.max(S.t, opt.start ?? 0);
		const pts = opt.pts ? opt.pts.map((q) => q.clone()) : opt.straight ? [a.clone(), b.clone()] : route(a.clone(), b.clone(), t0).map((q) => q.clone());
		const cum = [0];
		for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + pts[i - 1].distanceTo(pts[i]));
		const d = cum[cum.length - 1];
		const clip = opt.clip || (QUAD ? gaitFor(d) : S.holding && hasClip("carry_front") ? "carry_front" : "walk"); // by the way it takes, not the straight line
		const v = Math.min(cfg.maxWalkSpeed ?? 0.42, speedOf(clip) * (opt.speed || 1)); // §24c: <= 1.4 cm per 1/30 s frame (a 0.57 m/s scurry + the baked correction read as 2.4 cm root jumps)
		const at = (s) => {
			s = THREE.MathUtils.clamp(s, 0, d);
			let i = 1;
			while (i < pts.length - 1 && cum[i] < s) i++;
			const u = (s - cum[i - 1]) / Math.max(1e-9, cum[i] - cum[i - 1]);
			return pts[i - 1].clone().lerp(pts[i], u);
		};
		const prof = cfg.followGround === false ? null : groundProfile(at, d, t0, onLooseTop);
		if (prof) { b = b.clone().setY(prof(d)); pts[pts.length - 1].y = b.y; }
		const turn = 0.25, R = 0.03; // corners are rounded over +-R of arclength
		const t1 = t0 + d / v + turn;
		const yaw0 = S.yaw, yawEnd = yawTo(pts[pts.length - 2], pts[pts.length - 1]);
		const heading = (s) => { const p = at(s - R), q = at(s + R); return q.distanceToSquared(p) < 1e-10 ? yawEnd : yawTo(p, q); };
		const yaw1 = heading(0);
		const sOf = (t) => Math.max(0, t - t0 - turn) * v;
		addSeg(id, {
			t0, t1, kind: "walk", clip, path: pts,
			tau: (t) => sOf(t) / speedOf(clip),
			pos: prof ? (t) => { const p = at(sOf(t)); p.y = prof(Math.min(d, sOf(t))); return p; } : (t) => at(sOf(t)),
			grounded: !!prof,
			yaw: (t) => (t - t0 < turn + 0.05 ? lerpAngle(yaw0, yaw1, smooth((t - t0) / 0.3)) : heading(sOf(t))),
		});
		S.p.copy(b);
		S.yaw = yawEnd;
	}
	const t0Of = (id, opt) => Math.max(rs[id].t, opt.start ?? 0);
	function act(id, clip, opt = {}) {
		const S = rs[id];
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
	// the height a partner stands at: the lead's own level where that carries it, else the top of whatever is there (the
	// taster stirred from inside the crate the chef stood on)
	const beside = (q, leadP, own) => (onLevel(q.x, q.z, leadP.y) ? ground(q.x, q.z, leadP.y + 0.012) : ground(q.x, q.z, Math.max(own, leadP.y + 0.08)));
	const taskEnd = {};
	// compile order: repeatedly the ready task (dependencies compiled) with the earliest start, so a
	// fragment's at:0 task is not queued behind the whole base recipe. Ties keep file order.
	const known = new Set((cfg.tasks || []).map((t) => t.id));
	const pending = (cfg.tasks || []).slice(), ordered = [];
	const startOf = (t) => Math.max(0, ...(t.after || []).filter((a) => known.has(a)).map((a) => taskEnd[a]), t.at ?? 0);
	const runTask = (task) => {
		const start = Math.max(0, ...(task.after || []).map((a) => taskEnd[a] ?? (warn(`task ${task.id}: unknown dependency ${a}`), 0)), task.at ?? 0);
		const touched = new Set();
		let stepIx = 0;
		for (const st of task.steps || []) {
			SRC = task.id + "#" + stepIx++;
			const rat = st.rat;
			if (rat && !rs[rat]) { warn(`task ${task.id}: rat '${rat}' missing`); continue; }
			const S = rat ? rs[rat] : null;
			if (S) { S.t = Math.max(S.t, start); touched.add(rat); }
			if (st.walk && S) walk(rat, place(st.walk).p, { via: st.via, start, clip: st.clip, speed: st.speed, allowInside: place(st.walk).inside || st.inside });
			else if (st.home && S) walk(rat, place(R_[rat].home || rat).p, { start, allowInside: place(R_[rat].home || rat).inside });
			else if (st.do && S) {
				if (st.at) walk(rat, place(st.at).p, { start, clip: st.walkClip });
				const seg = act(rat, st.do, { ...st, start, look: st.look ? lookTarget(st.look) : null });
				// wield: for the act the object follows this clip's tool frame (full rotation, any object,
				// adopted nodes included); afterwards it rests at `to` (a place) or where it was before
				if (st.wield && objects[st.wield]) {
					const before = ivAt(st.wield, seg.t0);
					const rest = st.keep ? { mode: "held", rat, hand: "both" } : st.to ? { mode: "at", p: place(st.to).p.clone().add(V3(st.slot)), yaw: place(st.to).yaw } : { ...before };
					objPush(st.wield, { t0: seg.t0, mode: "held", rat, hand: meta[seg.clip]?.tool?.side || "R", wield: true });
					objPush(st.wield, { ...rest, t0: seg.t1 });
				}
			} else if (st.pick && S) {
				if (!objects[st.pick]) { warn(`pick: unknown object ${st.pick}`); continue; }
				const op = objPosAt(st.pick, S.t);
				const tool = st.hand === "R" || st.hand === "L";
				walk(rat, st.stand ? place(st.stand).p : standoff(rat, op, st.dist ?? (tool ? 0.06 : 0.07)).p, { start, clip: st.walkClip }); // stand: a place to do it from, where the default spot is taken
				const seg = act(rat, st.clip || (tool ? "take" : "pick_up"), { face: op });
				objPush(st.pick, { t0: evTime(seg, "grab"), mode: "held", rat, hand: st.hand || "both" });
				S.holding = st.pick;
			} else if (st.put && S) {
				let tgt, inObj = null, slot = st.slot;
				if (typeof st.at === "object" && st.at.in) { inObj = st.at.in; slot = st.at.slot || slot; tgt = objPosAt(inObj, S.t); }
				else tgt = place(st.at).p.clone();
				walk(rat, st.stand ? place(st.stand).p : standoff(rat, tgt, st.dist ?? 0.07).p, { start, clip: st.walkClip });
				const seg = act(rat, st.clip || "put_down", { face: tgt });
				const tr = evTime(seg, "release");
				const pyaw = typeof st.at === "string" && cfg.places?.[st.at]?.yaw != null ? place(st.at).yaw : null; // §24c: a place with a yaw sets the rest pose (not the rat's facing)
				const r0 = OBJ[st.put]?.[0]; // back where it began (the skimmer in its pot): the same way up
				objPush(st.put, inObj ? { t0: tr, mode: "in", in: inObj, slot, rot: r0?.in === inObj ? r0.rot : null } : { t0: tr, mode: "at", p: tgt.clone().add(V3(slot)), yaw: st.yaw != null ? THREE.MathUtils.degToRad(st.yaw) : pyaw ?? S.yaw, rot: st.rot });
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
						const gy = beside(spot, leadP, rs[r].p.y);
						spot.y = gy > 0 ? gy : leadP.y;
						walk(r, spot, { start, allowInside: true });
						return;
					}
					const along = tool ? gripLocal(objects[tool].type, g, objects[tool]).y : 0.04 * (i + 1);
					const spot = leadP.clone().addScaledVector(axis, Math.max(0.02, along * 0.7)).addScaledVector(side, (i % 2 ? -1 : 1) * 0.05);
					crewGap(spot, leadP, st);
					const gy = beside(spot, leadP, rs[r].p.y);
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
					const rest = st.keep ? { mode: "held", rat: lead, hand: "both" } : st.to ? { mode: "at", p: place(st.to).p.clone().add(V3(st.slot)), yaw: place(st.to).yaw } : { ...before }; // keep: the lead holds on to it for the next step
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
				// whoever has further to go sets the time; the other stays where it is and leaves so as to arrive with it (it
				// used to go at once and wait at the meeting point, up against whoever worked there)
				const way = [[st.from, onGround(meet.clone().addScaledVector(dir, -gh), st.from)], [st.to, onGround(meet.clone().addScaledVector(dir, gh), st.to)]]
					.map(([r, q]) => ({ r, q, d: q.distanceTo(rs[r].p) / 0.2 + 1 })).sort((u, v) => rs[v.r].t + v.d - rs[u.r].t - u.d);
				walk(way[0].r, way[0].q, { start });
				walk(way[1].r, way[1].q, { start: Math.max(start, rs[way[0].r].t - way[1].d) });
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
				o.holder.updateWorldMatrix(true, true);
				const sockLocal = (n, fb) => { const sk = findSocket(o.holder, n); return sk ? o.holder.worldToLocal(sk.getWorldPosition(new THREE.Vector3())) : fb; };
				const bb = solidBox(o.holder);
				const half = bb.isEmpty() ? 0.06 : Math.max(0.03, (bb.max.x - bb.min.x) / 2);
				// where the paws go: the model's carry sockets, the object's `carryAt` (its handles), else its flanks 5 cm up
				const hold = (n, i, fb) => (o.carryAt ? new THREE.Vector3(...o.carryAt[i]) : sockLocal(n, fb));
				const A = hold("socket_carry_a", 0, new THREE.Vector3(half, 0.05, 0)), B = hold("socket_carry_b", 1, new THREE.Vector3(-half, 0.05, 0));
				const D = (Math.hypot(A.x, A.z) + Math.hypot(B.x, B.z)) / 2 + (o.carryReach ?? cfg.carryReach ?? 0.045);
				const plan = pairPlan(st.carry, a, b, p0, to, D, half, tS, o.carryAt || findSocket(o.holder, "socket_carry_a") ? Math.atan2(A.z, A.x) - (ivAt(st.carry, tS).yaw || 0) : null);
				walk(a, plan.a[0], { start: tS, allowInside: true });
				walk(b, plan.b[0], { start: tS, allowInside: true });
				const t0 = Math.max(rs[a].t, rs[b].t);
				for (const r of [a, b]) if (rs[r].t < t0) act(r, idleClip(r), { for: t0 - rs[r].t });
				for (const r of [a, b]) act(r, "reared_idle", { for: 0.6, face: p0.clone().setY(rs[r].p.y) }); // grip and lift
				const tLift = Math.max(rs[a].t, rs[b].t) - 0.3;
				const pawH = meta.carry_pair?.carry?.pawHeight ?? 0.09;
				objPush(st.carry, { t0: tLift, mode: "carried2", rats: [a, b], A: A.clone(), B: B.clone(), yaw: yawTo(p0, to), pawH });
				const t1 = pairMove(a, b, plan, tLift + 0.3, st.speed || 1);
				const eA = plan.a[plan.a.length - 1], eB = plan.b[plan.b.length - 1];
				const yawEnd = Math.atan2(-(eA.z - eB.z), eA.x - eB.x) - Math.atan2(-(A.z - B.z), A.x - B.x);
				objPush(st.carry, { t0: t1 + 0.3, mode: "at", p: eA.clone().add(eB).multiplyScalar(0.5).setY(to.y), yaw: yawEnd });
				const g = cfg.carryPaws ?? 0.014;
				CREW.push({ rat: a, t0: tLift - 0.2, t1: t1 + 0.2, tool: st.carry, paws: [A.clone().add(new THREE.Vector3(0, 0, g)), A.clone().add(new THREE.Vector3(0, 0, -g))] });
				CREW.push({ rat: b, t0: tLift - 0.2, t1: t1 + 0.2, tool: st.carry, paws: [B.clone().add(new THREE.Vector3(0, 0, -g)), B.clone().add(new THREE.Vector3(0, 0, g))] });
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
				(OST[st.state] ||= [{ t: 0 }]).push({ t: t + (st.delay || 0), state: st.to });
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
		taskEnd[task.id] = Math.max(start, ...[...touched].map((r) => rs[r].t));
	};
	let STAGE = null;
	if (STRICT) {
		pending.length = 0;
		// the tool of a clip at a time, in the frame of the rat as it stands
		const toolAt = (id, clip, tau) => {
			const tm = meta[clip]?.tool; if (!tm) return null;
			const m = new THREE.Matrix4().multiplyMatrices(rigs[id].bone(`prop.${tm.side || "R"}`).matrixWorld, propCorr[id][tm.side || "R"]).multiply(sampleTool(tm, tau, 30, meta[clip].loop !== false)), pos = new THREE.Vector3(), quat = new THREE.Quaternion();
			m.decompose(pos, quat, new THREE.Vector3());
			return { pos, quat };
		};
		const tS = performance.now();
		STAGE = compileStage({ ways: WAYS, holdFrame, cfg, ids, R_, rs, SEG, OBJ, OST, LOOK, CREW, FILLS, DRIVES, CYCLE, objects, meta, place, ground, onLevel, solidAbove, hasClip, clipLen, postureOf, act, walkLeg, addSeg, objPush, ivAt, objPosAt, evTime, idleClip, lookTarget, rigs, ratObjects, sizeOf, toolAt, isTool: (k) => !!PROP_AXES[objects[k].type] && !objects[k].restUpright, setSrc: (s) => { SRC = s; } });
		STAGE.ms = Math.round(performance.now() - tS);
		for (const m of STAGE.problems) console.warn("[stage]", m);
	}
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
	SRC = "loop_close";
	if (!STRICT) for (const id of ids) {
		const S = rs[id];
		if (S.t < CYCLE - 3) walk(id, place(R_[id].home || id).p, { allowInside: place(R_[id].home || id).inside });
		if (S.t < CYCLE) act(id, idleClip(id), { for: CYCLE - S.t });
	}
	SRC = null;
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
	// Headings as planned change at the seams between segments, in 0.3 s whatever the angle: a rat spun half round on the
	// spot like a weathercock, some 40 times a minute in all. On screen the heading is the plan's, averaged over
	// +-TURN seconds, so a turn starts a little before the seam and takes as long as a turn takes (evaluate() has the
	// rat step round meanwhile). Sampled every 0.05 s as time gets there; no cost to speak of
	const TURN = cfg.turn ?? 0.5, TDT = 0.05, TN = Math.round(CYCLE / TDT), HEAD = {};
	const plannedYaw = (id, k) => {
		const A = (HEAD[id] ||= new Float32Array(TN).fill(NaN)); k = ((k % TN) + TN) % TN;
		if (A[k] !== A[k]) A[k] = yawAt(SEG[id][segAt(id, k * TDT)], k * TDT);
		return A[k];
	};
	function headingAt(id, t) { // -> [yaw, rate rad/s]
		const k0 = Math.ceil((t - TURN) / TDT), k1 = Math.floor((t + TURN) / TDT);
		let u = plannedYaw(id, k0), last = u, W = 0, S = 0, D = 0;
		for (let k = k0; k <= k1; k++) {
			const y = plannedYaw(id, k), d = y - last; last = y; u += Math.atan2(Math.sin(d), Math.cos(d));
			const x = (k * TDT - t) / TURN, w = (1 - x * x) ** 2; W += w; S += w * u; D += w * x * u;
		}
		const m = S / W; let D0 = 0;
		for (let k = k0; k <= k1; k++) { const x = (k * TDT - t) / TURN; D0 += (1 - x * x) ** 2 * x; }
		return [m, ((D - D0 * m) / W) * 7 / TURN]; // slope of the weighted samples (the weight's variance is 1/7)
	}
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
	// a burner grate is a floor at its bar tops, also between the bars (and between the grates, which stand edge to edge:
	// their boxes cover only the middles)
	let GRATES = null;
	const grateAt = (x, z, y, reach = 0.03) => {
		if (!GRATES) {
			GRATES = obstacles.filter((o) => /burner_grate/.test(o.name)).map((o) => ({ x0: o.anchor.x + o.min.x, x1: o.anchor.x + o.max.x, z0: o.anchor.z + o.min.z, z1: o.anchor.z + o.max.z, top: o.anchor.y + o.max.y }));
			if (GRATES.length > 1) GRATES.push({ x0: Math.min(...GRATES.map((q) => q.x0)), x1: Math.max(...GRATES.map((q) => q.x1)), z0: Math.min(...GRATES.map((q) => q.z0)), z1: Math.max(...GRATES.map((q) => q.z1)), top: GRATES[0].top });
		}
		return GRATES.find((q) => x > q.x0 && x < q.x1 && z > q.z0 && z < q.z1 && Math.abs(q.top - y) < reach);
	};
	// ---------- a long wait is spent somewhere with room ----------
	// A step leaves its rat where the work was, which says nothing about how long it will stand there: a porter groomed for
	// three minutes with its rump in the egg bowl. Now the whole plan is known: a wait of ASIDE.min seconds or more that
	// has a bowl, a wall of the counter or somebody else's way in it moves to the nearest clear spot (or only turns), and
	// the rat is back, facing as before, when its next step starts. The schedule does not move.
	const ASIDE = { min: 6.5, reach: 0.34, far: 0.7, ...(cfg.aside || {}) };
	const asides = [], found = []; // found: every long wait and where it goes ([id, t0, t1, [w, x, z, yaw, r] | null]), saved by the bake: the search takes a second or two
	const planKey = () => {
		const { bake, collision, ...plan } = cfg, str = JSON.stringify(plan) + COLL.head.fp + ids.join(",");
		let h = 2166136261;
		for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; }
		return "p" + h.toString(16);
	};
	const saved = COLL?.head.asides?.plan === (COLL && planKey()) ? COLL.head.asides.list : null;
	// a tool at rest lies on its side, tip along the place's yaw, turned by 90° steps until its whole footprint lies on the
	// support, and seated on its lowest point (§24c: tools are not centred on their grip, a skimmer is all basket at one end)
	const _rh = new THREE.Matrix4(), _rq = new THREE.Quaternion(), _rb = new THREE.Box3(), _yAxis = new THREE.Vector3(0, 1, 0);
	const VERTS = {}; // every point of a thing as it looks now, in its own frame (boxes of turned parts are too big: a bunch lay 12 mm above its board)
	const vertsOf = (k) => {
		const h = objects[k].holder, st = objStateAt(k, 0), key = k + ":" + st; if (VERTS[key]) return VERTS[key];
		h.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(h.matrixWorld).invert(), m4 = new THREE.Matrix4(), out = [];
		const vis = visualFor(objects[k], st);
		vis.traverse((m) => { if (!m.isMesh || (m.material?.transparent && m.material?.depthWrite === false)) return; for (let n = m; n && n !== vis; n = n.parent) if (FX_RE.test(n.name) || n.visible === false) return; m4.multiplyMatrices(inv, m.matrixWorld); const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i++) out.push(new THREE.Vector3().fromBufferAttribute(p, i).applyMatrix4(m4)); });
		return (VERTS[key] = out);
	};
	function restPick(k, iv) {
		if (iv._restYaw !== undefined) return iv._restYaw;
		const o = objects[k], c = iv.p, y0 = iv.yaw || 0, g0 = ground(c.x, c.z, c.y + 0.02, 0.03) || c.y;
		let pick = null;
		if (!sizeOf(k).isEmpty()) for (const d of [0, Math.PI / 2, -Math.PI / 2, Math.PI]) {
			_rq.setFromAxisAngle(_yAxis, y0 + d).multiply(layFlat(o)); if (o.layRoll) _rq.multiply(layRollQ(o));
			const bx = _rb.copy(sizeOf(k)).applyMatrix4(_rh.makeRotationFromQuaternion(_rq).setPosition(c)), m = 0.004;
			const foot = [[bx.min.x + m, bx.min.z + m], [bx.max.x - m, bx.min.z + m], [bx.min.x + m, bx.max.z - m], [bx.max.x - m, bx.max.z - m], [(bx.min.x + bx.max.x) / 2, (bx.min.z + bx.max.z) / 2]];
			const gs = foot.map(([x, z]) => ground(x, z, c.y, 0.045)).filter((g) => g > 0), top = gs.length ? Math.max(...gs) : c.y; // the real support (a board 8 mm under the place height: the knife floated)
			const seat = bx.min.y - top;
			if (foot.every(([x, z]) => Math.abs(ground(x, z, c.y + 0.02, 0.03) - g0) < 0.012)) { pick = { yaw: y0 + d, seat }; break; }
			pick ??= { yaw: y0 + d, seat };
		}
		iv._restSeat = pick?.seat ?? 0;
		if (STRICT && pick) { // down until its first point touches what is under that point
			_rq.setFromAxisAngle(_yAxis, pick.yaw).multiply(layFlat(o)); if (o.layRoll) _rq.multiply(layRollQ(o));
			let low = Infinity; const q = new THREE.Vector3(); for (const p of vertsOf(k)) { q.copy(p).applyQuaternion(_rq); low = Math.min(low, q.y + c.y - (ground(q.x + c.x, q.z + c.z, c.y + 0.02, 0.05) || -9)); }
			if (isFinite(low)) iv._restSeat = low;
		}
		return (iv._restYaw = pick?.yaw ?? y0);
	}
	// everything lying about counts here, down to a saucer (routes leave the small things out): [along0, along1, across0, across1, top]
	const LIES = {};
	const liesOf = (k) => {
		if (LIES[k] !== undefined) return LIES[k];
		const o = objects[k];
		if (!o?.holder) return (LIES[k] = null);
		const { min: n, max: x } = sizeOf(k), tool = PROP_AXES[o.type] && !o.restUpright; // (a tool lies on its side, its length along its yaw)
		const l = sizeOf(k).isEmpty() ? null : tool && o.type === "scallion" ? [n.x, x.x, n.y, x.y, x.z - n.z] : tool ? [n.y, x.y, n.z, x.z, x.x - n.x] : [n.z, x.z, n.x, x.x, x.y - n.y];
		return (LIES[k] = l && Math.max(l[1] - l[0], l[3] - l[2]) > 0.016 && Math.max(l[1] - l[0], l[3] - l[2]) < 0.4 && l[4] > 0.008 ? l : null);
	};
	const lying = (t, y) => { // as boxes about as long as they are wide
		const out = [];
		for (const k in objects) {
			const l = OBJ[k]?.[0]?.mode === undefined ? null : liesOf(k);
			if (!l) continue;
			const iv = ivAt(k, t);
			if (iv.mode !== "at" && iv.mode !== "in") continue;
			const c = objPosAt(k, t);
			if (Math.abs(c.y - y) > 0.06 && (c.y + l[4] < y + 0.006 || c.y > y + 0.12)) continue;
			const yaw = iv.mode === "at" && PROP_AXES[objects[k].type] && !objects[k].restUpright ? restPick(k, iv) : iv.yaw || 0, sn = Math.sin(yaw), cs = Math.cos(yaw), U = l[1] - l[0], W = l[3] - l[2], w = Math.max(0.012, Math.min(U, W)), nu = Math.min(12, Math.max(1, Math.round(U / w))), nv = Math.min(12, Math.max(1, Math.round(W / w)));
			for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) {
				const u = l[0] + (U * (i + 0.5)) / nu, v = l[2] + (W * (j + 0.5)) / nv, px = c.x + v * cs + u * sn, pz = c.z - v * sn + u * cs, h = w * 0.48;
				out.push([px - h, pz - h, px + h, pz + h]);
			}
		}
		return out;
	};
	function stepAside(id) {
		const L = SEG[id];
		const BODY = [[0.075, 0.027], [0.035, 0.034], [0, 0.036], [-0.04, 0.036], [-0.075, 0.024]]; // along the body: nose, chest, middle, hips, tail root [offset, radius]
		for (let i = 0; i < L.length;) {
			if (!isStatic(L[i]) || !L[i].p) { i++; continue; }
			let j = i;
			while (j + 1 < L.length && isStatic(L[j + 1]) && L[j + 1].p && L[j + 1].p.distanceTo(L[i].p) < 1e-4) j++;
			const first = L[i], last = L[j], a = first.t0, b = last.t1, p = first.p, next = j + 1;
			i = next;
			if (b - a < ASIDE.min || holdsDuring(id, a, b)) continue;
			// already worked out by the bake?
			const known = saved?.find((v) => v[0] === id && Math.abs(v[1] - a) < 0.05 && Math.abs(v[2] - b) < 0.05);
			const y = grateAt(p.x, p.z, p.y, 0.06)?.top ?? Math.max(p.y, ground(p.x, p.z, p.y + 0.02, 0) || p.y); // what it really stands on
			const yawB = yawAt(last, b);
			let best = known ? known[3] : null, was = 0, bw = 0;
			if (!known) {
			// what is about, every couple of seconds
			const T = []; for (let t = a + 0.5, dt = Math.max(1, (b - a) / 120); t < b; t += dt) T.push(t);
			const far = ASIDE.far + 0.2;
			const world = T.map((t) => ({
				bx: blockersAt(t, y, 0).concat(lying(t, y)).filter((o) => o[0] < p.x + far && o[2] > p.x - far && o[1] < p.z + far && o[3] > p.z - far),
				rats: ids.filter((o) => o !== id).map((o) => ratPose(SEG[o][segAt(o, t)], t)).filter((q) => Math.abs(q.p.y - p.y) < 0.08 && Math.hypot(q.p.x - p.x, q.p.z - p.z) < far + 0.1).map((q) => [-0.06, 0, 0.06].map((f) => [q.p.x + Math.sin(q.yaw) * f, q.p.z + Math.cos(q.yaw) * f])),
			}));
			const flat = (x, z) => !!grateAt(x, z, y) || onLevel(x, z, y);
			const LV = new Map(), level = (x, z) => { const k = Math.round(x * 100) * 4096 + Math.round(z * 100); let v = LV.get(k); if (v === undefined) LV.set(k, (v = flat(Math.round(x * 100) / 100, Math.round(z * 100) / 100))); return v; };
			const room = b - a > 40 ? 0.062 : 0.034; // a long waiter needs room to turn and leave (errands)
			const cost = (x, z, yaw, cap) => { // mean depth (m) of the body in things, edges and other rats
				const sx = Math.sin(yaw), sz = Math.cos(yaw), pts = BODY.map(([f, r]) => [x + sx * f, z + sz * f, r]);
				let w = 0;
				for (const [px, pz, r] of pts) { if (!level(px, pz)) w += 0.03; if (pz + r > EDGE_Z) w += pz + r - EDGE_Z; }
				if (w > cap) return Infinity;
				w *= T.length;
				let worst = 0; // (a rat walked into for six seconds of a three-minute wait counts too)
				for (const q of world) {
					const w0 = w;
					for (const [px, pz, r] of pts) {
						for (const o of q.bx) {
							const dx = Math.max(o[0] - px, px - o[2]), dz = Math.max(o[1] - pz, pz - o[3]);
							const d = dx > 0 && dz > 0 ? Math.hypot(dx, dz) : Math.max(dx, dz);
							if (d < r) w += r - d;
						}
						for (const R of q.rats) for (const [rx, rz] of R) { const d = Math.hypot(rx - px, rz - pz); if (d < r + room) w += (r + room - d) * 0.6; }
					}
					if (w - w0 > worst) worst = w - w0;
					if (w > cap * T.length) return Infinity;
				}
				return w / T.length + worst * 0.12;
			};
			const mid0 = (a + b) / 2, c0 = cost(p.x, p.z, yawAt(L.slice(L.indexOf(first), j + 1).findLast((q) => q.t0 <= mid0), mid0), Infinity);
			was = c0;
			if (c0 >= 0.004) {
			const homeward = [yawB, ...[1, -1, 2, -2, 3, -3, 4].map((k) => yawB + (k * Math.PI) / 4)];
			bw = c0 * 0.5;
			const search = (r0, r1, dr) => {
				const cands = [];
				for (let r = r0; r <= r1; r += dr) for (let k = 0; k < (r ? 16 : 1); k++) {
					const an = (k / 16) * Math.PI * 2, x = p.x + Math.cos(an) * r, z = p.z + Math.sin(an) * r;
					if (r && !(grateAt(x, z, y) || onLevel(x, z, y, RAT_R))) continue;
					let hole = 0, wide = 0; // the same level all the way (a rat on a crate chose the window sill and walked there over the pot, through the air)
					for (let q = 0.02; q < r; q += 0.02) { hole = level(p.x + Math.cos(an) * q, p.z + Math.sin(an) * q) ? 0 : hole + 0.02; if (hole > wide) wide = hole; }
					if (wide > 0.05) continue;
					homeward.forEach((yaw, n) => cands.push([r * 0.02 + (n ? 0.0006 : 0), x, z, yaw, r]));
				}
				cands.sort((u, v) => u[0] - v[0]);
				for (const c of cands) { if (c[0] >= bw) break; const w = c[0] + cost(c[1], c[2], c[3], bw - c[0]); if (w < bw) { bw = w; best = c; } }
			};
			search(0, ASIDE.reach, 0.034);
			if (bw > 0.02 && b - a > 20) search(ASIDE.reach + 0.03, ASIDE.far, 0.06); // crowded: a longer way off, if there is time
			}
			found.push([id, a, b, best && best.map((v) => +v.toFixed(5))]);
			}
			if (!best) continue;
			// there and back, compiled by the ordinary walk and act on a scratch track
			const keep = { ...rs[id] }, all = SEG[id], P0 = postureOf(first.clip) || "fours", q = new THREE.Vector3(best[1], ground(best[1], best[2], p.y + 0.012, 0.02) || p.y, best[2]), clip0 = first.clip;
			const run = (t0, from, yaw0, posture, fn) => { SEG[id] = []; Object.assign(rs[id], { t: t0, p: from.clone(), yaw: yaw0, posture, holding: null, lastAct: null, holdClip: null }); fn(); const out = SEG[id].filter((x) => x.t0 > t0 - 1e-6), end = { t: rs[id].t, p: rs[id].p.clone(), yaw: rs[id].yaw, posture: rs[id].posture }; return { out, end }; };
			const src0 = SRC; SRC = first.src || null; curWalker = id;
			const there = run(a, p, yawAt(first, a), P0, () => { act(id, clip0, { for: 0.4 }); if (best[4]) walkLeg(id, p.clone(), q, {}); act(id, "fours_idle", { for: 0.5, face: THREE.MathUtils.radToDeg(best[3]) }); });
			const back = (t0) => run(t0, there.end.p, there.end.yaw, there.end.posture, () => { if (best[4]) walkLeg(id, there.end.p.clone(), p.clone(), {}); act(id, P0 === "reared" ? "reared_idle" : "fours_idle", { for: 0.6, face: THREE.MathUtils.radToDeg(yawB) }); });
			const D = back(0).end.t;
			if (there.end.t + D < b - 3) {
				const B = back(b - D), mid = { t0: there.end.t, t1: b - D, kind: "idle", clip: "fours_idle", p: there.end.p.clone(), yaw: there.end.yaw, src: SRC };
				const n0 = all.indexOf(first), put = [...there.out, mid, ...B.out];
				put[put.length - 1].t1 = b;
				all.splice(n0, all.indexOf(last) - n0 + 1, ...put);
				i = n0 + put.length;
				asides.push({ id, src: SRC, t: [a, b].map((v) => +v.toFixed(1)), by: +best[4].toFixed(3), was: +was.toFixed(4), now: +(bw - best[0]).toFixed(4), at: [q.x, q.z].map((v) => +v.toFixed(3)) });
			}
			SRC = src0; SEG[id] = all; Object.assign(rs[id], keep);
		}
	}
	{ const ms = performance.now(); if (QUAD && ASIDE.min > 0 && !STRICT) for (const id of ids) if (!R_[id].pinned) stepAside(id); asides.ms = performance.now() - ms; }
	// ---------- errands ----------
	// The recipe is a chain (eggs, tomatoes, wok), so a cook waits its turn four minutes in five: sixteen rats, twelve of them
	// standing about. A long wait is now broken up by short outings with a reason (cfg.errands.sights: read the recipe card, peer into the
	// ice bath, warm the paws at the candle; or a look in on a colleague at work) and the rat is back at its post, facing as before.
	// Each outing is compiled by the ordinary walk and act, then checked against everything and everybody along its whole
	// way and time; one that would touch anything is dropped and another tried. At most `atOnce` rats are out together.
	// The search is slow (the bake does it and saves the outings beside the asides); replaying them is not.
	const ERR = { min: 18, rest: [13, 30], stay: [2.5, 5.5], atOnce: 5, far: 0.95, tries: 14, visit: 1, sights: [], ...(cfg.errands || {}) };
	const outings = [], savedOut = saved && COLL.head.asides.outings;
	const tripsAt = (a, b) => outings.reduce((n, o) => n + (o[1] < b && o[2] > a ? 1 : 0), 0);
	const BODY5 = [[0.075, 0.027], [0.035, 0.034], [0, 0.036], [-0.04, 0.036], [-0.075, 0.024]];
	const thingsAt = (() => { // what is about at height y, by the half second
		const M = new Map();
		return (t, y) => { const k = Math.round(t * 2) * 1000 + Math.round(y * 100); let v = M.get(k); if (!v) M.set(k, (v = blockersAt(Math.round(t * 2) / 2, y, 0).concat(lying(Math.round(t * 2) / 2, y)))); return v; };
	})();
	const loads = (t, id) => { // things on the move, as circles
		const out = [];
		for (const k in OBJ) {
			const iv = ivAt(k, t);
			if (!iv || !HELD.has(iv.mode)) continue;
			const who = iv.rats || (iv.rat ? [iv.rat] : []), r = footOf(k);
			if (!who.length || !r || who.includes(id)) continue;
			let x = 0, z = 0, y = 0;
			for (const o of who) { const q = ratPose(SEG[o][segAt(o, t)], t); const f = who.length > 1 ? 0 : 0.07; x += q.p.x + Math.sin(q.yaw) * f; z += q.p.z + Math.cos(q.yaw) * f; y += q.p.y; }
			out.push([x / who.length, z / who.length, r, y / who.length]);
		}
		return out;
	};
	const clearOf = (id, p, yaw, t, slack, edge, post = null) => { // does a rat standing so touch anything?
		const sx = Math.sin(yaw), sz = Math.cos(yaw), pts = BODY5.map(([f, r]) => [p.x + sx * f, p.z + sz * f, r]);
		if (edge && p.z > EDGE_Z) return false;
		if (edge) for (const [x, z, r] of pts) if (z + r > 0.012 || !(grateAt(x, z, p.y) || onLevel(x, z, p.y))) return false;
		if (slack < 1) for (const o of thingsAt(t, p.y)) for (const [x, z, r] of pts) {
			const dx = Math.max(o[0] - x, x - o[2]), dz = Math.max(o[1] - z, z - o[3]);
			if ((dx > 0 && dz > 0 ? Math.hypot(dx, dz) : Math.max(dx, dz)) < r - slack) return false;
		}
		for (const o of ids) {
			if (o === id) continue;
			const q = ratPose(SEG[o][segAt(o, t)], t);
			if (Math.abs(q.p.y - p.y) > 0.12 || Math.hypot(q.p.x - p.x, q.p.z - p.z) > 0.24) continue;
			const gapTo = (P) => { let g = Infinity; for (const f of [-0.07, 0, 0.07]) { const rx = q.p.x + Math.sin(q.yaw) * f, rz = q.p.z + Math.cos(q.yaw) * f; for (const [x, z, r] of P) g = Math.min(g, Math.hypot(rx - x, rz - z) - r); } return g; };
			const g = gapTo(pts);
			if (g >= (slack > 0.02 ? 0.012 : slack > 0.01 ? 0.028 : 0.036)) continue;
			if (post && g >= gapTo(post) - 0.006) continue; // a neighbour at its own post: no closer than it already stood
			return false;
		}
		for (const [lx, lz, lr, ly] of loads(t, id)) if (Math.abs(ly - p.y) < 0.12) for (const [x, z, r] of pts) if (Math.hypot(lx - x, lz - z) < lr + r) return false;
		return true;
	};
	function errands(id, pass) {
		const L = SEG[id], R = rng(seed * 57 + id.length * 389 + id.charCodeAt(id.length - 1) * 7 + id.charCodeAt(0) + pass * 101);
		const between = ([u, v]) => u + R() * (v - u), seen = [];
		for (let i = 0; i < L.length;) {
			if (!isStatic(L[i]) || !L[i].p) { i++; continue; }
			let j = i;
			while (j + 1 < L.length && isStatic(L[j + 1]) && L[j + 1].p && L[j + 1].p.distanceTo(L[i].p) < 1e-4) j++;
			const n0 = i, first = L[i], last = L[j], a = first.t0, b = last.t1, home = first.p.clone();
			i = j + 1;
			if (b - a < ERR.min || holdsDuring(id, a, b)) continue;
			const known = savedOut?.filter((o) => o[0] === id && o[1] > a - 0.05 && o[2] < b + 0.05).sort((u, v) => u[1] - v[1]);
			const P0 = postureOf(first.clip) || "fours", rest = P0 === "reared" ? "reared_idle" : "fours_idle", yawB = yawAt(last, b);
			const keep = { ...rs[id] }, src0 = SRC, put = [];
			SRC = first.src || null;
			const compile = (t0, yaw0, stops) => { // the whole outing on a scratch track -> { segs, end }
				const all = SEG[id];
				SEG[id] = []; Object.assign(rs[id], { t: t0, p: home.clone(), yaw: yaw0, posture: P0, holding: null, lastAct: null, holdClip: null });
				for (const [x, y, z, deg, clip, dur, who] of stops) {
					walk(id, new THREE.Vector3(x, y, z), { allowInside: true });
					act(id, "fours_idle", { for: 0.6, face: deg });
					act(id, clip, { for: dur, look: who ? lookTarget(who) : undefined });
				}
				walk(id, home.clone(), { allowInside: true });
				act(id, rest, { for: 0.6, face: THREE.MathUtils.radToDeg(yawB) });
				const segs = SEG[id].filter((q) => q.t0 > t0 - 1e-6), end = rs[id].t, back = rs[id].p.distanceTo(home) < 0.004;
				SEG[id] = all;
				return { segs, end, back };
			};
			const post = BODY5.map(([f, r]) => [home.x + Math.sin(yawB) * f, home.z + Math.cos(yawB) * f, r]);
			const clear = (segs) => {
				for (const q of segs) for (let t = q.t0; t < q.t1; t += q.kind === "act" ? 0.5 : 0.12) {
					const w = ratPose(q, t);
					const dh = Math.hypot(w.p.x - home.x, w.p.z - home.z), near = dh < 0.17;
					const atHome = Math.hypot(w.p.x - home.x, w.p.z - home.z) < 0.08; // (its own post may be a tight one)
					if (q.kind === "hop") { if (!clearOf(id, w.p, w.yaw, t, near || Math.hypot(q.to.x - home.x, q.to.z - home.z) < 0.01 ? 1 : 0.03, false, near ? post : null)) return false; }
					else if (!clearOf(id, w.p, w.yaw, t, atHome ? 1 : q.kind === "act" ? 0.006 : near ? 0.03 : 0.016, q.kind === "act" && !atHome, near ? post : null)) return false;
				}
				return true;
			};
			const sights = (t) => { // where one might go: [weight, stops maker, name]
				const out = [];
				for (const g of ERR.sights) {
					const c = g.obj ? (["at", "in"].includes(ivAt(g.obj, t).mode) ? objPosAt(g.obj, t) : null) : new THREE.Vector3(g.at[0], cfg.counterY ?? 0.92, g.at[1]);
					if (c && Math.hypot(c.x - home.x, c.z - home.z) < ERR.far) out.push([(g.w ?? 1) * (seen.includes(g.id) ? 0.12 : 1), c, g.r ?? 0.05, g.do, g.id, null]);
				}
				for (const o of ids) { // a colleague hard at it
					if (o === id || !busyAt(o, t + 4) || !busyAt(o, t + 8)) continue;
					const q = ratPose(SEG[o][segAt(o, t + 6)], t + 6).p;
					if (Math.abs(q.y - 0.92) < 0.08 && Math.hypot(q.x - home.x, q.z - home.z) < ERR.far) out.push([ERR.visit * (seen.includes(o) ? 0.2 : 1), q, 0.075, ["look_around", "sniff_air", "reared_idle"], o, o]);
				}
				return out;
			};
			const stopAt = (c, r, t, clips, who) => { // a clear spot beside it, facing it
				const y = cfg.counterY ?? 0.92, spots = [];
				for (let k = 0; k < 16; k++) for (const d of [r + 0.085, r + 0.11, r + 0.14, r + 0.17]) {
					const an = (k / 16) * Math.PI * 2, x = c.x + Math.sin(an) * d, z = c.z + Math.cos(an) * d;
					spots.push([Math.hypot(x - home.x, z - home.z) * 0.5 + R() * 0.4, x, z]);
				}
				spots.sort((u, v) => u[0] - v[0]);
				for (const [, x, z] of spots) {
					const g = ground(x, z, y + 0.02, 0);
					if (!(Math.abs(g - y) < 0.012)) continue;
					const p = new THREE.Vector3(x, g, z), yaw = Math.atan2(c.x - x, c.z - z);
					if (!clearOf(id, p, yaw, t, 0.004, true) || !clearOf(id, p, yaw, t + 5, 0.004, true)) continue;
					const clip = clips[Math.floor(R() * clips.length)], L1 = clipLen(clip);
					const dur = meta[clip]?.loop === false ? L1 : Math.max(L1 > 5 ? 3 : L1, between(ERR.stay));
					return [x, g, z, THREE.MathUtils.radToDeg(yaw), hasClip(clip) ? clip : rest, dur, who];
				}
				return null;
			};
			let t = a, yaw = yawAt(first, a), n = 0;
			const stand = (t1) => { if (t1 > t + 1e-6) put.push(t === a && first.t1 >= t1 ? { ...first, t1 } : { t0: t, t1, kind: "idle", clip: rest, p: home.clone(), yaw: t === a ? first.yaw : yaw, src: SRC }); t = t1; };
			const go = (t0, stops) => {
				const c = compile(t0, t0 > a ? (t === a ? yawAt(first, a) : yaw) : yawAt(first, a), stops);
				return c;
			};
			const accept = (t0, c, stops) => { stand(t0); put.push(...c.segs); t = c.end; yaw = yawB; outings.push([id, t0, c.end, stops]); n++; };
			if (known) for (const o of known) accept(o[1], go(o[1], o[3]), o[3]);
			else {
				let looksN = LOOK.length;
				let t0 = a + between([3, ERR.rest[1]]) * (b - a > 60 ? 1 : 0.4);
				while (t0 < b - 9) {
					let ok = false;
					if (tripsAt(t0, t0 + 10) < ERR.atOnce) {
						const pool = sights(t0), looks0 = LOOK.length;
						for (let k = 0; k < ERR.tries && pool.length && !ok; k++) {
							let q = R() * pool.reduce((u, v) => u + v[0], 0), m = 0;
							while (m < pool.length - 1 && (q -= pool[m][0]) > 0) m++;
							const [, c, r, clips, name, who] = pool.splice(m, 1)[0];
							const walkT = Math.hypot(c.x - home.x, c.z - home.z) / 0.25 + 1.5, s1 = stopAt(c, r, t0 + walkT, clips, who);
							if (!s1) continue;
							let stops = [s1], trip = go(t0, stops);
							const fits = (u) => u.back && u.end < b - 1.5 && clear(u.segs);
							if (!fits(trip)) continue;
							// while it is out: something else on the way?
							for (let more = 0; more < 3 && pool.length && R() < 0.75; more++) {
								const near = pool.map((u, i2) => [Math.hypot(u[1].x - s1[0], u[1].z - s1[2]) + R() * 0.3, i2]).sort((u, v) => u[0] - v[0])[0][1];
								const [, c2, r2, clips2, , who2] = pool.splice(near, 1)[0], s2 = stopAt(c2, r2, trip.end, clips2, who2);
								if (!s2) continue;
								const longer = go(t0, [...stops, s2]);
								if (fits(longer)) { stops = [...stops, s2]; trip = longer; }
							}
							LOOK.length = looks0; trip = go(t0, stops); // (compiled once more: only this one's glances stay)
							accept(t0, trip, stops); seen.push(name); if (seen.length > 5) seen.shift(); ok = true;
						}
					}
					if (!ok) LOOK.length = Math.min(LOOK.length, looksN); else looksN = LOOK.length;
					t0 = ok ? t + between(ERR.rest) : t0 + 4;
				}
			}
			if (n) { stand(b); L.splice(n0, j - n0 + 1, ...put); i = n0 + put.length; }
			SRC = src0; Object.assign(rs[id], keep);
		}
	}
	{ const ms = performance.now(); if (QUAD && !STRICT && ERR.sights.length && ASIDE.min > 0) for (let pass = 0; pass < (savedOut ? 1 : 2); pass++) for (const id of ids) errands(id, pass); outings.ms = performance.now() - ms; }
	// what a waiting rat does with itself (idle_clips.js): grooming and sniffing on its haunches, a stretch or a scratch on
	// four feet, a nap when it has nothing to do for a long time. Never the same thing twice running; at most FILL.asleep
	// rats nap at once, so the kitchen always looks staffed.
	const REAR_ACTS = [["groom_face", 3], ["groom_flank_L", 1.1], ["groom_flank_R", 1.1], ["groom_belly", 0.9], ["sniff_air", 2.2], ["look_around", 2]].filter(([c]) => hasClip(c));
	const FOUR_ACTS = [["stretch", 1], ["scratch_L", 1], ["scratch_R", 1]].filter(([c]) => hasClip(c));
	const NAPS = [], CAN_NAP = hasClip("nap") && hasClip("nap_in") && hasClip("nap_out"), napEdge = (meta.nap_in?.length || 0) + (meta.nap_out?.length || 0);
	const asleep = (a, b) => NAPS.filter(([x, y]) => x < b && y > a).length;
	let fillCount = 0;
	if (FILL.min > 0 && QUAD) for (const id of ids) {
		const L = SEG[id], out = [];
		const R = rng(seed * 31 + id.length * 977 + id.charCodeAt(0));
		for (let i = 0; i < L.length;) {
			if (!isStatic(L[i])) { out.push(L[i++]); continue; }
			let j = i;
			while (j + 1 < L.length && isStatic(L[j + 1]) && L[j + 1].p && L[i].p && L[j + 1].p.distanceTo(L[i].p) < 1e-4) j++;
			const first = L[i], a0 = first.t0; let b = L[j].t1;
			// (stage script) at its work a rat waits on its haunches: on all fours its nose would be in the bowl
			const nx = L[j + 1], onHaunches = STRICT && first.p && (postureOf(first.clip) || "fours") === "fours" && b - a0 > 1.3 && [a0 + 0.02, (a0 + b) / 2, b - 0.02].some((q) => {
				const o = { p: first.p, yaw: yawAt(first, a0) }, up = { ...o, nose: 0.016 };
				return STAGE.nearby(q, o.p.y).some((x) => STAGE.capToThing(o, x) < 0.004 && STAGE.capToThing(up, x) > STAGE.capToThing(o, x) + 0.004) || ids.some((x) => { if (x === id) return false; const w = STAGE.poseAt(x, q), g = STAGE.gapRats(o, w); return g < 0 && STAGE.gapRats(up, w) > g + 0.004; });
			});
			let head = 0;
			if (onHaunches) {
				const pv = out[out.length - 1], yaw = yawAt(first, a0), seg = (t0, clip) => ({ t0, t1: t0 + clipLen(clip), kind: "act", clip, once: true, tau: (t) => t - t0, p: first.p.clone(), yaw, fill: true, src: first.src });
				if (pv?.clip === "settle" && pv.p?.distanceTo(first.p) < 1e-4) Object.assign(pv, { clip: "reared_idle", once: false }); // it never came down
				else if (a0 > 0.01) { out.push(seg(a0, "rear_up")); head = clipLen("rear_up"); }
				if (nx?.clip === "rear_up" && nx.p?.distanceTo(first.p) < 1e-4) Object.assign(nx, { clip: "reared_idle", once: false });
				else if (nx && postureOf(nx.clip) !== "reared") { b -= clipLen("settle"); L.splice(j + 1, 0, seg(b, "settle")); }
			}
			if (b - a0 <= FILL.min + head && onHaunches) { out.push({ ...first, t0: a0 + head, t1: b, kind: "act", clip: "reared_idle", tau: (t) => t - a0, yaw: yawAt(first, a0) }); i = j + 1; continue; }
			if (b - a0 <= FILL.min || !first.p) { for (let k = i; k <= j; k++) out.push(L[k]); i = j + 1; continue; }
			// keep the first half second as authored (a turn to face may be easing in), then the beats
			const a = Math.min(b, a0 + head + 0.5);
			out.push(onHaunches ? { ...first, t0: a0 + head, t1: a, kind: "act", clip: "reared_idle", tau: (t) => t - a0, yaw: yawAt(first, a0) } : { ...first, t1: a });
			const p = first.p.clone(), yaw = yawAt(first, a), P0 = onHaunches ? "reared" : postureOf(first.clip) || "fours", paws = holdsDuring(id, a, b);
			const restClip = P0 === "reared" ? "reared_idle" : "fours_idle";
			const roomAhead = (...ts) => ts.every((q) => { // a stretch reaches 2 cm further than standing
				const bx = blockersAt(q, p.y, 0.012).concat(looseBlockers(q, p.y, 0.012));
				return [0.05, 0.07, 0.085].every((d) => { const x = p.x + Math.sin(yaw) * d, z = p.z + Math.cos(yaw) * d; return !bx.some((o) => x > o[0] && x < o[2] && z > o[1] && z < o[3]) && onLevel(x, z, p.y); })
					&& ids.every((o) => { if (o === id) return true; const w = ratPose(SEG[o][segAt(o, q)], q).p; return Math.hypot(w.x - p.x - Math.sin(yaw) * 0.07, w.z - p.z - Math.cos(yaw) * 0.07) > 0.07; });
			});
			let lastAct = null, awake = a + 6 + R() * 40; // no nap before this
			// (stage script) with something right before its chest a rat does not stretch
			const close = (q) => STRICT && (STAGE.nearby(q, p.y).some((o) => STAGE.capToThing({ p, yaw }, o) < 0.012) || ids.some((o) => o !== id && STAGE.gapRats({ p, yaw }, STAGE.poseAt(o, q)) < -0.004));
			const choose = (list, r) => { // weighted, that fits, not the one just done
				const near = close(t) || close(t + 3);
				const c = list.filter(([n]) => n !== lastAct && (!STRICT || (n !== "look_around" && (!near || !/^(stretch|scratch)/.test(n)))) && (n !== "stretch" || roomAhead(t, t + 4)) && (n === "look_around" ? 2.2 : clipLen(n)) <= r);
				let k = R() * c.reduce((q, x) => q + x[1], 0);
				for (const [n, w] of c) if ((k -= w) <= 0) return n;
				return c.length ? c[c.length - 1][0] : null;
			};
			let t = a, lastWatch = true; // the authored half second reads as a watch
			const lo = FILL.beat[0], hi = FILL.beat[1], up = P0 === "fours";
			const riseLen = (meta.rear_up?.length || 0.5) + (meta.settle?.length || 0.5);
			const beat = (clip, dur, look) => {
				const t0 = t, c = hasClip(clip) ? clip : restClip;
				out.push({ t0, t1: t0 + dur, kind: "act", clip: c, once: meta[c]?.loop === false, tau: (tt) => tt - t0, p, yaw, fill: true, src: first.src });
				if (look) { const w = watchTarget(id, p, yaw, t0 + dur * 0.5); if (w) LOOK.push({ id, t0, t1: t0 + dur, at: lookTarget(w) }); }
				t += dur;
			};
			const move = (dur) => { // a move that starts and ends in the run's posture
				const calm = up && R() < 0.34 ? choose(FOUR_ACTS, dur) : null; // stays on its feet
				if (calm) { beat(calm, clipLen(calm), false); lastAct = calm; lastWatch = false; return; }
				// (no sniff beats: that clip puts the shoulders 6 mm over the counter)
				let left = dur - (up ? riseLen : 0);
				const body = choose(REAR_ACTS, left) || (STRICT ? "reared_idle" : "look_around");
				if (up) beat("rear_up", meta.rear_up?.length || 0.5, false);
				beat(body, body === "look_around" || body === "reared_idle" ? Math.min(left, 2.2 + R() * 2.4) : clipLen(body), false);
				lastAct = body;
				if (up) beat("settle", meta.settle?.length || 0.5, false);
				lastWatch = false;
			};
			while (b - t > 0.05) {
				const r = b - t, rest = lo + R() * (hi - lo);
				if (paws) { // something in its paws: watch; a reared rat alternates a sniff so a long hold never reads as frozen
					if (lastWatch && !up && !STRICT && r >= 2.2 && hasClip("look_around")) { beat("look_around", Math.min(r, 2.2 * (1 + (r > 6))), true); lastWatch = false; continue; }
					beat(restClip, Math.min(r, rest), true); lastWatch = true; continue;
				}
				if (CAN_NAP && up && t > awake && r > 26) {
					const d = Math.min(r - 3, 16 + R() * 26), loops = Math.max(3, Math.floor((d - napEdge) / clipLen("nap")));
					const D = napEdge + loops * clipLen("nap");
					if (D < r - 1 && asleep(t, t + D) < (FILL.asleep ?? 3)) {
						NAPS.push([t, t + D]);
						beat("nap_in", clipLen("nap_in"), false); beat("nap", loops * clipLen("nap"), false); beat("nap_out", clipLen("nap_out"), false);
						if (b - t > clipLen("stretch") + 1 && hasClip("stretch") && roomAhead(t, t + 4)) { beat("stretch", clipLen("stretch"), false); lastAct = "stretch"; }
						awake = t + 45 + R() * 60; lastWatch = false; continue;
					}
				}
				if (lastWatch && r >= (up ? riseLen + 1.6 : 2.2)) { move(Math.min(r, (up ? riseLen : 0) + 6)); continue; }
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
	const objHalf = (k) => { if (HALF[k] !== undefined) return HALF[k]; const o = objects[k]; if (!o?.holder) return (HALF[k] = 0.025); const bx = sizeOf(k); return (HALF[k] = bx.isEmpty() ? 0.025 : Math.min(0.15, Math.max(0.025, Math.max(bx.max.x - bx.min.x, bx.max.z - bx.min.z) / 2))); };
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
	let ratRoots = null, settleCache = null;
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
	// Entries may carry anchor: {src, t}: written when step `src` ("<task>#<i>", see addSeg) started at t for that rat.
	// If the step now starts elsewhere (a retime upstream), the entry moves with it. If the step is gone, so is the entry.
	// tools/resolve_cycle.mjs writes anchored entries, so they survive schedule edits.
	// A nudge eases in and out while its rat walks. After a re-plan the walk may be elsewhere, and the nudge would drag a
	// rat across the counter on planted feet: such an entry is dropped (more than 1 cm sideways, ramp mostly at rest).
	const inWalk = (e, a, b) => {
		if (Math.hypot(e.dpos?.[0] || 0, e.dpos?.[2] || 0) < 0.01) return true;
		let w = 0;
		for (const g of SEG[e.rat]) if (g.kind === "walk" || g.kind === "hop") for (const s of [0, CYCLE, -CYCLE]) w += Math.max(0, Math.min(b, g.t1 + s) - Math.max(a, g.t0 + s));
		return w > (b - a) * 0.5;
	};
	const anchorTouch = (L) => {
		const out = [];
		for (const e of L) {
			if (!e.anchor || !e.rat || !SEG[e.rat]) { out.push(e); continue; }
			const seg = SEG[e.rat].find((g) => g.src === e.anchor.src && !g.fill);
			if (!seg) continue;
			const sh = seg.t0 - e.anchor.t, m = Math.abs(sh) < 1e-6 ? e : { ...e, t0: e.t0 + sh, t1: e.t1 + sh };
			if (!inWalk(m, m.t0 - (m.ease ?? 0.3), m.t0) || !inWalk(m, m.t1, m.t1 + (m.ease ?? 0.3))) continue;
			out.push(m);
		}
		return out;
	};
	let TOUCH = [];
	if (typeof fetch !== "undefined" && opts.touchups !== false && !STRICT) { try { const r = await fetch(opts.touchupsUrl || "/content/scene/touchups.json"); if (r.ok) { const j = await r.json(); TOUCH = anchorTouch(Array.isArray(j) ? j : j.entries || []); } } catch {} }
	if (typeof location !== "undefined" && /[?&]objtouch=0/.test(location.search)) TOUCH = TOUCH.filter((e) => !e.obj);
	// a resting object never moves by itself: an object entry applies only if the object is in someone's paws at both ends
	// of its ramps (the spoon slid 12 cm across the counter on its own; QA saw those as teleports). ?objtouch=all: every entry
	const OBJ_TOUCH_ALL = typeof location !== "undefined" && /[?&]objtouch=all/.test(location.search);
	const OBJ_TOUCH_OK = new WeakMap();
	const objTouchOk = (e) => { if (OBJ_TOUCH_ALL || !OBJ[e.obj]) return true; const r = e.ease ?? 0.3; const still = (t) => { const iv = ivAt(e.obj, ((t % CYCLE) + CYCLE) % CYCLE); return !HELD.has(iv.mode); }; return !(still(e.t0 - r / 2) || still(e.t1 + r / 2)); };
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
			let ok = OBJ_TOUCH_OK.get(e); if (ok === undefined) OBJ_TOUCH_OK.set(e, (ok = objTouchOk(e))); if (!ok) continue;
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
		gliding = false; placeObjects(t); gliding = true; // resting objects where they are at t (raycasts read matrixWorld)
		for (const k in objects) objects[k].holder?.updateMatrixWorld(true);
		buildSettleCache(t);
		const { targets, owner } = settleCache;
		// §24c: a burner grate is a support at its bar tops (rays and the 2 cm grid fall between the bars:
		// the blancher scooping on the back-left burner sank to the pan with only its head above the bars)
		for (const id of ids) {
			const s = SEG[id][segAt(id, t)];
			if (s.kind === "hop") continue;
			const P = ratObjects[id].position;
			const gr = grateAt(P.x, P.z, P.y);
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
	const NOSE_IN = /^(eat|sniff|wok_sniff|peel|taste|pinch|dig_in|nose)/, ROUND = STRICT ? Object.keys(objects).filter((k) => /^(egg|egg_bowl|tomato|serving_bowl|compost|salt_cellar|dish)$/.test(objects[k].type) && !objects[k].mouth) : [];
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
			if (STRICT && s.kind === "hop") { // it crouches to jump and gives way as it lands, but its chest does not go through the floor
				const u = tt - s.t0, k = Math.max(u < 0.32 ? 0.62 * Math.sin((Math.PI * u) / 0.32) : 0, u > 0.46 ? 0.6 * Math.min(1, (u - 0.46) / 0.14) : 0);
				if (k > 0.01) { for (const l of list) l.weight *= 1 - k; list.push({ name: "fours_idle", time: tt - s.t0, weight: k }); }
			}
			const pose = ratPose(s, tt);
			if (TURN > 0 && !s.pair) {
				const [y, rate] = headingAt(id, tt), turn = Math.abs(rate);
				pose.yaw = y;
				// turning on the spot, on four feet: it steps round (planting keeps a foot where it was set down)
				const v = s.kind === "walk" || s.kind === "hop" ? 0 : smooth(THREE.MathUtils.clamp((turn - 0.6) / 1.6, 0, 1)) * 0.85;
				if (v > 0 && postureOf(s.clip) !== "reared" && hasClip("quad_walk")) { for (const l of list) l.weight *= 1 - v; list.push({ name: "quad_walk", time: tt * 1.5, weight: v }); }
			}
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
			if (s.pair && s.pos && dw < 0.5) {
				const p0 = s.pos(Math.max(s.t0, tt - 0.05)), p1 = s.pos(Math.min(s.t1, tt + 0.05)), l = Math.hypot(p1.x - p0.x, p1.z - p0.z);
				if (l > 1e-4) rigs[id].setStride({ clip: s.clip, t: s.tau(tt), x: (p1.x - p0.x) / l, z: (p1.z - p0.z) / l, w });
			} else rigs[id].setStride(null);
			rigs[id].lookAt(null);
		}
		if (!BAKE && !STRICT) { // §25d: a baked cycle already holds these (no per-frame raycasts)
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
		if (TOUCH.length && !RESOLVE) applyRatTouchups(tt); // the bake samples the runtime passes only: touch-ups go on top of the bake at playback (baking them in applied them twice)
		for (const l of LOOK) if (tt >= l.t0 && tt < l.t1 && rigs[l.id]) rigs[l.id].lookAt(l.at());
		for (const id in LOOK_DANCE) rigs[id]?.lookAt(LOOK_DANCE[id]);
		applyPointerLooks(tt);
		for (const id in REACT) { const rx = REACT[id]; if (rx.look && m >= rx.t0 && m - rx.t0 < rx.dur - 0.2) rigs[id]?.lookAt(typeof rx.look === "function" ? rx.look() : rx.look); }
		if (userLook && rigs[LOOK_RAT]) rigs[LOOK_RAT].lookAt(userLook);
		for (const id of ids) rigs[id].mixer.update(0);
		for (const id of ids) ratObjects[id].updateMatrixWorld(true);
		heatPot(tt);
		if (COLLIDE) COLLIDE.rats(tt, dt); // runtime collision response on the clip pose (src/characters/collide.js)
		const crewNow = CREW.filter((c) => tt >= c.t0 - 0.3 && tt < c.t1 + 0.3);
		if (crewNow.length) placeObjects(tt); // tools first, so partner paws can land on them
		for (const id of ids) { rigs[id].setHandTarget("L", null); rigs[id].setHandTarget("R", null); }
		if (STRICT) for (const id of ids) { // its head stays out of the round things it holds or stands at (unless it eats, smells or peels)
			const r = ratObjects[id].position, s = SEG[id][segAt(id, tt)], near = [];
			if (!brk && !NOSE_IN.test(s.clip)) for (const k of ROUND) {
				const h = objects[k].holder, p = h.position; if (!h.visible || Math.abs(p.x - r.x) > 0.2 || Math.abs(p.z - r.z) > 0.2 || Math.abs(p.y - r.y) > 0.14 || ivAt(k, tt).mode === "in") continue;
				const b = sizeOf(k), R = Math.min(b.max.x - b.min.x, b.max.z - b.min.z) / 2;
				near.push({ x: p.x, z: p.z, r: R, y0: p.y + b.min.y, y1: p.y + b.max.y });
			}
			rigs[id].setClear(near);
		}
		for (const c of crewNow) {
			const o = objects[c.tool], rig = rigs[c.rat];
			if (!o || !rig) continue;
			if (c.sides) { // both paws on whatever it holds, also while it is lifted, handed over and set down: on the rim nearest to the rat
				const H = holdFrame(c.tool), r = ratObjects[c.rat], bx = sizeOf(c.tool), w2 = Math.min(smooth((tt - (c.t0 - 0.2)) / 0.25), 1 - smooth((tt - c.t1) / 0.25)), hp = o.holder.position;
				if (H.tool) { for (const [hs, sg] of [["L", 1], ["R", -1]]) rig.setHandTarget(hs, tmpA.set(0.006 * sg, 0.004 * sg, 0).applyAxisAngle(_up, r.rotation.y).add(hp), w2, true); continue; }
				const an = Math.atan2(r.position.x - hp.x, r.position.z - hp.z), ph = Math.asin(Math.min(0.85, 0.023 / H.r)), y = hp.y + bx.min.y + (H.rim ? H.h - 0.004 : H.h * 0.5), R = H.r * (H.rim ? 0.97 : 0.95);
				for (const [hs, sg] of [["L", -1], ["R", 1]]) rig.setHandTarget(hs, tmpA.set(hp.x + Math.sin(an + sg * ph) * R, y, hp.z + Math.cos(an + sg * ph) * R), w2, true);
				continue;
			}
			const w = Math.min(smooth((tt - (c.t0 - 0.3)) / 0.3), 1 - smooth((tt - c.t1) / 0.3)) * (1 - (o.glide?.left || 0)); // a tool still on its way is not reached for
			if (c.paws) { rig.setHandTarget("L", tmpA.copy(c.paws[0]).applyMatrix4(o.holder.matrixWorld), w, STRICT); rig.setHandTarget("R", tmpA.copy(c.paws[1]).applyMatrix4(o.holder.matrixWorld), w, STRICT); continue; }
			const g = gripLocal(o.type, c.grip, o);
			for (const [hs, dx] of [["L", -0.007], ["R", 0.007]]) rig.setHandTarget(hs, tmpA.set(g.x + dx, g.y, g.z).applyMatrix4(o.holder.matrixWorld), w, STRICT); // both paws together
		}
		if (secondary && !opts.noSecondary) for (const id of ids) rigs[id].update(dt);
		placeObjects(tt);
		if (TOUCH.length && !RESOLVE) applyObjTouchups(tt);
		if (COLLIDE) COLLIDE.objects(tt);
		if (DRIVES.length) applyDrives(tt);
		if (ropes.length) updateRopes(tt);
	}
	// ---------- environment drives + ropes ----------
	// a thing in both paws (stage script): in its hold frame; rises from where it lay, sinks to where it is put
	function holdPose(k, iv, t, pos, quat) {
		const H = holdFrame(k), r = ratObjects[iv.rat], b = sizeOf(k), up = iv.lift, dn = iv.lower;
		pos.copy(iv.off || _z0).setY(0); if (!iv.off) pos.z = H.z;
		pos.applyAxisAngle(_up, r.rotation.y).add(r.position);
		let y = r.position.y + H.y;
		if (up && t < up[1]) y = THREE.MathUtils.lerp(up[2], y, smooth((t - up[0]) / (up[1] - up[0])));
		if (dn && t > dn[0]) y = THREE.MathUtils.lerp(y, dn[2], smooth((t - dn[0]) / (dn[1] - dn[0])));
		pos.y = y - (H.tool ? -0.008 : b.isEmpty() ? 0 : b.min.y);
		quat.setFromAxisAngle(_up, r.rotation.y);
		if (H.tool) quat.multiply(TOOL_UP);
	}
	const _z0 = new THREE.Vector3(), TOOL_UP = new THREE.Quaternion().setFromEuler(new THREE.Euler(0.2, Math.PI, 0, "XYZ")); // its head up and a little forward, what it scoops with turned away from the face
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
	// (stage script) a thing that changes hands, is taken up, let go or set down goes from where it was to where it now
	// belongs in PASS seconds, along with whoever has it: the ends of two moves are a centimetre or two apart (every rat has
	// its own arms), and that was a jump. Further than PASS_MAX is a mistake in the script: it stays a jump, and the check sees it
	const PASS = 0.3, PASS_MAX = 0.13, _hoa = new THREE.Matrix4(), _hob = new THREE.Matrix4(), _hop = new THREE.Vector3(), _hoq = new THREE.Quaternion(), _hos = new THREE.Vector3(), ONE3 = new THREE.Vector3(1, 1, 1);
	// the tool of a clip in the frame of the rat that plays it, 30 times a second (made when the script is compiled)
	const _tp = new THREE.Vector3(), _tq = new THREE.Quaternion(), _tr = new THREE.Quaternion();
	function trackAt(id, seg, t, pos, quat) {
		const T = STAGE?.tracks[id + ":" + seg.clip]; if (!T) return false;
		const f = Math.max(0, Math.min(T.length - 1.001, (seg.tau ? seg.tau(t) : t - seg.t0) % ((T.length - 1) / 30) * 30)), i = Math.floor(f), r = ratObjects[id];
		_tr.setFromAxisAngle(_up, r.rotation.y);
		pos.copy(T[i].pos).lerp(T[i + 1].pos, f - i).applyQuaternion(_tr).add(r.position); quat.copy(T[i].quat).slerp(T[i + 1].quat, f - i).premultiply(_tr);
		return true;
	}
	const frameOf = (iv, m) => { const x = iv.mode === "held" ? ratObjects[iv.rat] : iv.mode === "in" ? objects[iv.in]?.holder : null; if (!x) return m.identity(); if (iv.mode === "held") return m.compose(x.position, x.quaternion, ONE3); x.updateMatrixWorld(true); return m.copy(x.matrixWorld); };
	function passOn(o, iv, t, seen, h) {
		const L = (o._last ||= { iv: null, t: NaN, seen: false, p: new THREE.Vector3(), q: new THREE.Quaternion() }), next = t >= L.t && t - L.t < 0.12;
		if (!next) o._pass = null;
		else if (L.iv !== iv) { o._pass = null; if (seen && L.seen && h.position.distanceTo(L.p) < PASS_MAX) { _hoa.compose(L.p, L.q, ONE3).premultiply(frameOf(iv, _hob).invert()); o._pass = { t0: L.t, m: _hoa.clone() }; } }
		if (o._pass) { const u = smooth((t - o._pass.t0) / PASS); if (u >= 1) o._pass = null; else { _hoa.multiplyMatrices(frameOf(iv, _hob), o._pass.m).decompose(_hop, _hoq, _hos); h.position.lerp(_hop, 1 - u); h.quaternion.slerp(_hoq, 1 - u); } }
		L.iv = iv; L.t = t; L.seen = seen; L.p.copy(h.position); L.q.copy(h.quaternion);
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
	const _g0 = new THREE.Quaternion(), MOUTH_ACROSS = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI / 2).multiply(LAY_FLAT);
	const LADLE_LEVEL = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI / 2); // its cup opens upward on the way (it was carried on its side)
	function heldPose(o, iv, seg, t, pos, quat) {
		const rig = rigs[iv.rat];
		const tm = meta[seg.clip]?.tool;
		// the clip's exported tool frame drives the object only when it is authored for this
		// object type (any hand, two-handed vessels included); a foreign clip's frame is ignored
		const own = tm && (iv.wield || tm.name === o.type || (!tm.name && tm.side === iv.hand));
		const nose = QUAD && (STRICT ? o.mouth || (postureOf(seg.clip) === "fours" && seg.clip !== "settle") : seg.kind === "walk" || seg.kind === "hop" || postureOf(seg.clip) === "fours") ? rig.bone("nose") || rig.bone("head") : null;
		if (nose && !own) { // on all fours a rat carries small things in its mouth
			nose.getWorldPosition(pos);
			pos.y -= 0.006 * ratObjects[iv.rat].scale.y;
			quat.setFromAxisAngle(_up, ratObjects[iv.rat].rotation.y);
			if (STRICT) { if (PROP_AXES[o.type]) quat.multiply(MOUTH_ACROSS); else quat.multiply(_g0.setFromAxisAngle(_up, Math.PI / 2)); } // crosswise, like a dog with a stick
			else if (carryTilt(o, "mouth")) quat.multiply(CARRY_TILT.mouth);
			if (o.type === "ladle") quat.multiply(LADLE_LEVEL);
			return "mouth";
		} else if (own || iv.hand === "R" || iv.hand === "L") {
			const side = own ? tm.side || "R" : iv.hand;
			_pm.multiplyMatrices(rig.bone(`prop.${side}`).matrixWorld, propCorr[iv.rat][side]);
			if (own) _pm.multiply(sampleTool(tm, seg.tau ? seg.tau(t) : t - seg.t0, 30, meta[seg.clip].loop !== false));
			_pm.decompose(pos, quat, _hs);
			return own ? "own" : "hand";
		} else {
			rig.bone("prop.L").getWorldPosition(tmpA);
			rig.bone("prop.R").getWorldPosition(tmpB);
			pos.copy(tmpA).add(tmpB).multiplyScalar(0.5);
			pos.y -= 0.012;
			quat.setFromAxisAngle(_up, ratObjects[iv.rat].rotation.y);
			if (carryTilt(o, "both")) quat.multiply(CARRY_TILT.both);
			return "both";
		}
	}
	// held body clearance: a thing carried in the mouth or between both paws sits ahead of its holder's head
	// and chest, never inside them. The mouth socket is the nose, so a tomato's back half was 24 mm into the
	// snout; a dish held up in both paws went 28 mm into the chin (tools/check_cycle.mjs held_vs_holder).
	// Body = spheres along the head bone's snout axis plus the spine, in bone units (fitted to the rig's
	// dominant vertices); the object is slid forward along the holder's heading until its back face clears.
	const BODY = [["head", 0, 0.021], ["head", 0.013, 0.019], ["head", 0.025, 0.015], ["head", 0.034, 0.009], ["neck", 0, 0.022], ["chest", 0, 0.027], ["spine_02", 0, 0.028], ["spine_01", 0.012, 0.027]];
	const _bc = new THREE.Vector3(), _byaw = new THREE.Quaternion();
	function heldBodyClear(o, h, rat, bite, vis, mode) {
		if (!o._lb || o._lb.vis !== vis) { // the object's own box, at identity (its frame = the holder's heading)
			const p = h.position.clone(), q = h.quaternion.clone();
			h.position.set(0, 0, 0); h.quaternion.identity();
			o._lb = { vis, box: solidBox(h, new THREE.Box3()) };
			h.position.copy(p); h.quaternion.copy(q); h.updateMatrixWorld(true);
		}
		const L = o._lb.box;
		if (L.isEmpty()) return 0;
		if (carryTilt(o, mode)) { // a long tool: held near its butt, so the end behind the grip is not in the carrier's throat or chest
			h.position.add(_bc.set(0, Math.max(0, -L.min.y) + (mode === "both" ? 0.022 : 0.002), 0).applyQuaternion(h.quaternion));
			return 0;
		}
		const rig = rigs[rat], yaw = ratObjects[rat].rotation.y;
		_byaw.setFromAxisAngle(_up, -yaw);
		let s = 0;
		for (const [bn, off, r0] of BODY) {
			const b = rig.bone(bn);
			if (!b) continue;
			b.updateWorldMatrix(true, false);
			_bc.set(0, off, 0).applyMatrix4(b.matrixWorld);
			const r = r0 * ratObjects[rat].scale.y;
			_bc.sub(h.position).applyQuaternion(_byaw); // into the object's (heading) frame: +z is forward
			const dx = Math.max(L.min.x - _bc.x, 0, _bc.x - L.max.x), dy = Math.max(L.min.y - _bc.y, 0, _bc.y - L.max.y);
			const dxy = Math.hypot(dx, dy);
			if (dxy >= r || _bc.z - r > L.max.z) continue;
			s = Math.max(s, _bc.z + Math.sqrt(r * r - dxy * dxy) - L.min.z - bite);
		}
		s = Math.min(Math.max(0, s), 0.05);
		if (s > 0) { h.position.x += Math.sin(yaw) * s; h.position.z += Math.cos(yaw) * s; }
		return s;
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
	// A thing changes hands by switching frames (rest place -> paws -> tool frame -> rest place), and the frames can be
	// 10-40 cm apart: it teleported. Whatever is left over at a switch is eased out over a fraction of a second.
	// Runs on the played-through sequence of frames (setTime warms up through evaluate(), so a seek ends the same way)
	const _gq = new THREE.Quaternion(), _g1 = new THREE.Quaternion();
	let gliding = true;
	function glide(o, h, iv, t, how) {
		if (cfg.glide === false) return;
		const g = (o.glide ||= { t: -1e9, p: new THREE.Vector3(), q: new THREE.Quaternion(), rp: new THREE.Vector3(), rq: new THREE.Quaternion(), dp: new THREE.Vector3(), dq: new THREE.Quaternion(), t0: -1, dur: 0, iv: null, si: -1, left: 0 });
		const dt = t - g.t, si = iv.rat ? segAt(iv.rat, t) : -1;
		if (dt < -1e-9 || dt > 0.15) { g.dur = 0; g.left = 0; } // a seek
		else if (dt > 1e-9) {
			// only at a switch: within one act the fast moves are the act's own (a chop)
			const edge = iv !== g.iv || si !== g.si || how !== g.how, d = h.position.distanceTo(g.rp), a = h.quaternion.angleTo(g.rq);
			if (edge && g.shown && d < 1.2 && (iv.mode !== "path" || iv !== g.iv) && (d > 0.012 + 0.6 * dt || a > 0.25 + 6 * dt)) {
				g.dp.copy(g.p).sub(h.position); g.dq.copy(g.q).multiply(_g1.copy(h.quaternion).invert());
				g.t0 = g.t; g.dur = THREE.MathUtils.clamp(0.2 + g.dp.length(), 0.24, 0.6);
			}
		}
		g.t = t; g.iv = iv; g.si = si; g.how = how; g.rp.copy(h.position); g.rq.copy(h.quaternion);
		if (g.dur > 0 && t - g.t0 < g.dur) {
			const u = (t - g.t0) / g.dur, k = 1 - smooth(u); g.left = k;
			h.position.addScaledVector(g.dp, k); h.position.y += Math.sin(Math.PI * u) * Math.min(0.03, 0.15 * g.dp.length());
			h.quaternion.premultiply(_gq.identity().slerp(g.dq, k));
		} else { g.dur = 0; g.left = 0; }
		g.p.copy(h.position); g.q.copy(h.quaternion);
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
			let how = null; // held: in the mouth, between the paws, by the clip's own tool frame
			if (iv.mode !== "held" && o.partNodes) for (const pn of Object.values(o.partNodes)) pn.visible = false;
			if (iv.mode === "at") {
				h.position.copy(iv.p);
				if (PROP_AXES[o.type] && !o.restUpright) { // a tool at rest lies on its side, tip along the place yaw...
					restPick(id, iv);
					h.quaternion.setFromAxisAngle(_up, iv._restYaw).multiply(layFlat(o)); if (o.layRoll) h.quaternion.multiply(layRollQ(o)); h.position.y += (o.restLift ?? 0.0006) - (iv._restSeat || 0); // lowest point on the support
				}
				else {
					h.rotation.set(0, iv.yaw || 0, 0);
					const lean = iv.rot || o.restRot; // restRot (deg, per object): the way it always rests, e.g. a skimmer leaning on the tea tin
					if (lean) h.quaternion.multiply(_qd.setFromEuler(new THREE.Euler(...lean.map((d) => THREE.MathUtils.degToRad(d)), "YXZ"))); // e.g. a jar laid on its side
					// seat it on the surface by its lowest point (props food has its origin at the centre
					// of mass; stand-ins at the bottom). Cached per object and state.
					if ((!o.adopted || o.seat === true) && o.seat !== false) { // adopted props nodes opt in with seat: true (the salt cellar floated 44 mm)
						const key = (st || "_") + (lean ? lean.join(",") : "");
						o.seatY ||= {};
						if (o.seatY[key] === undefined) {
							h.updateMatrixWorld(true);
							const bx = lean && !iv.rot ? new THREE.Box3().setFromObject(h, true) : solidBox(vis.isObject3D ? vis : h); // (tilted: by its points, a box's corner is lower)
							o.seatY[key] = bx.isEmpty() ? 0 : bx.min.y - h.position.y;
						}
						h.position.y -= o.seatY[key];
						if (iv._lift === undefined) { // §24c: on the highest support under its footprint (a tomato on the range deck sank 3 cm)
							h.updateMatrixWorld(true);
							const bx = solidBox(vis.isObject3D ? vis : h), y0 = bx.min.y;
							const m = Math.min(0.01, (bx.max.x - bx.min.x) / 4);
							const top = bx.isEmpty() ? y0 : Math.max(...[[bx.min.x + m, bx.min.z + m], [bx.max.x - m, bx.min.z + m], [bx.min.x + m, bx.max.z - m], [bx.max.x - m, bx.max.z - m], [(bx.min.x + bx.max.x) / 2, (bx.min.z + bx.max.z) / 2]].map(([x, z]) => ground(x, z, y0 + 0.04, 0.05)));
							// an adopted props node is in the height grid itself at its home: it would stack on its own top (salt +44 mm)
							iv._lift = !o.adopted && !o.restRot && top > y0 + 0.002 && top < y0 + 0.07 ? top - y0 : 0; // up to 7 cm: a bowl on the dish rack's wire
						}
						h.position.y += iv._lift;
					}
				}
			}
			else if (iv.mode === "in") { placeOne(iv.in); const c = objects[iv.in]?.holder; if (c) { h.position.copy(V3(iv.slot)).applyMatrix4(c.matrixWorld); h.quaternion.copy(c.quaternion); if (iv.rot) h.quaternion.multiply(iv.rot); } }
			else if (iv.mode === "held") {
				const L = SEG[iv.rat], si = segAt(iv.rat, t);
				if (STRICT && !iv.wield && !o.mouth) { how = "hold"; holdPose(id, iv, t, h.position, h.quaternion); h.scale.set(1, 1, 1); applyParts(o, iv, L[si], t); }
				else {
				const hm = (how = heldPose(o, iv, L[si], t, h.position, h.quaternion));
				// crossfading into/out of a clip with its own tool frame: blend the held transform too
				const w = FADE > 0 && si > 0 ? smooth((t - L[si].t0) / FADE) : 1;
				if (STRICT && hm === "own") { // along the clip's own track, not on the wrist: that one is between two poses in a crossfade, or drawn to the tool itself
					if (trackAt(iv.rat, L[si], t, _tp, _tq)) { h.position.copy(_tp); h.quaternion.copy(_tq); if (w < 1 && L[si].t0 > iv.t0 + 1e-6 && trackAt(iv.rat, L[si - 1], t, _hp, _hq)) { h.position.lerp(_hp, 1 - w); h.quaternion.slerp(_hq, 1 - w); } }
				} else if (w < 1 && !STRICT) {
					heldPose(o, iv, L[si - 1], t, _hp, _hq);
					h.position.lerp(_hp, 1 - w);
					h.quaternion.slerp(_hq, 1 - w);
				}
				h.scale.set(1, 1, 1);
				if (cfg.heldBodyClear !== false && (hm === "mouth" || hm === "both")) heldBodyClear(o, h, iv.rat, hm === "mouth" ? 0.005 : 0, vis, hm);
				// §24c held clearance: carried along (walk/hop/idle beats), a held thing never dips into the surface under
				// it (the spider's basket dragged 20-35 mm through the counter and the range ledge); authored tool clips
				// (scoop, dip, cut) keep their own frames
				const sg = L[si];
				if (sg && !STRICT && (cfg.heldClearAll !== false || (!iv.wield && (sg.kind !== "act" || CARRY_BEATS.test(sg.clip))))) { // §24c: wielded tools too (the scoop, authored for the 3.5 cm higher range deck, put the basket 48 mm into the counter); pots and woks are objects, not the height grid, so a dip into them is untouched
					const bx = solidBox(h);
					if (!bx.isEmpty()) {
						const m = 0.006, y0 = bx.min.y;
						const gy = Math.max(...[[bx.min.x + m, bx.min.z + m], [bx.max.x - m, bx.min.z + m], [bx.min.x + m, bx.max.z - m], [bx.max.x - m, bx.max.z - m], [(bx.min.x + bx.max.x) / 2, (bx.min.z + bx.max.z) / 2]].map(([x, z]) => ground(x, z, y0 + 0.05, 0.09)));
						if (gy > 0 && y0 < gy + 0.0006) h.position.y += Math.min(0.05, gy + 0.0006 - y0);
					}
				}
				// parts (meta extras.parts): e.g. the egg's bottom shell rides prop.L between 'split' and 'nest'
				applyParts(o, iv, L[si], t);
				}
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
				// ...and never through what lies under it (a plate, a board, the crate's corner)
				if (o.carryR === undefined) { const bx = solidBox(h); o.carryR = bx.isEmpty() ? 0 : 0.3 * (bx.max.x - bx.min.x + bx.max.z - bx.min.z) / 2; }
				let under = 0; for (const [u, v] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) under = Math.max(under, ground(h.position.x + u * o.carryR, h.position.z + v * o.carryR, floor + 0.04, 0));
				h.position.y = Math.max(under + 0.004 - o.carryMinY, floor + iv.pawH * sc - (iv.A.y + iv.B.y) / 2, floor + 0.004 - o.carryMinY);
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
			if (STRICT && !curBreak) passOn(o, iv, t, vis.visible, h);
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
						spot.q = new THREE.Quaternion().setFromAxisAngle(_up, spot.yaw + dy); if (flat) spot.q.multiply(layFlat(o));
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
			if (gliding) glide(o, h, iv, t, how);
			if (o.glide) o.glide.shown = st !== "gone";
			h.updateMatrixWorld(true);
		};
		for (const id of Object.keys(objects)) placeOne(id);
		for (const w of INWOK) if ((w.m.visible = t >= w.t0 - 0.7 && t < w.t1)) { const k = smooth(Math.min(1, (t - w.t0 + 0.7) / 1.6)); w.m.scale.set(0.15 + 0.85 * k, 0.4 + 0.6 * k, 0.15 + 0.85 * k); } // spreads as it is poured
		if (LOAD) {
			const w = LOAD.runs.find(([a, b]) => t >= a && t < b + 0.35);
			LOAD.g.visible = !!w;
			if (w) { const k = Math.min(smooth((t - w[0]) / 0.15), 1 - smooth((t - w[1]) / 0.35)); LOAD.g.scale.setScalar(Math.max(0.01, k)); LOAD.g.position.y = LOAD.y + (1 - k) * 0.02; } // slides out over the lip
		}
	}
	// what lies in the wok between being tipped in and the next state (the egg was gone for 16 seconds, the scallion whites for 10)
	const INWOK = (() => {
		const at = (id, st, after = 0) => (OST[id] || []).filter((e) => e.state === st && e.t > after).sort((x, y) => x.t - y.t)[0]?.t;
		if (!objects.wok) return [];
		return [["wok_raw_egg", at("egg_bowl", "empty"), "scramble", 0.0095], ["wok_whites", at("dish_whites", "empty"), "saucy", 0.0065]].map(([model, t0, next, y]) => {
			const t1 = t0 && at("wok", next, t0), m = t1 && dishModel(model);
			if (!m) return null;
			m.name = "fx_" + model; m.traverse((c) => { if (c.isMesh) { c.name = "fx_" + model; c.castShadow = false; c.userData.noBatch = true; } }); m.visible = false; m.position.set(0, y, 0);
			objects.wok.holder.add(m);
			return { m, t0, t1 };
		}).filter(Boolean);
	})();
	// a portion in the ladle from the scoop to the pour (it went back and forth empty and the noodles dressed themselves)
	const LOAD = (() => {
		const o = objects.ladle, m = o && dishModel("ladle_load");
		if (!m) return null;
		const at = (clip, name) => ids.flatMap((id) => SEG[id]).filter((g) => g.clip === clip).flatMap((g) => (meta[clip]?.events || []).filter((e) => e.name === name).map((e) => g.t0 + e.t - (g.tau ? g.tau(g.t0) : 0))).sort((a, b) => a - b);
		const pours = at("ladle_pour_lead", "pour"), runs = at("ladle_lead", "scoop").map((a) => [a, pours.find((b) => b > a)]).filter((r) => r[1]);
		m.name = "fx_ladle_load"; m.visible = false; m.traverse((c) => { c.userData.noBatch = true; }); // (alone in a batch of three the vertex ranges got mixed)
		 m.position.set(0, 0.198, -0.061);
		o.holder.add(m);
		return { g: m, y: 0.198, runs };
	})();

	// every state model an object goes through in the cycle, built now (hidden): made on first use, a served bowl appeared
	// after the engine's material, batching and shadow passes had run, so it kept its own look and cast no contact shadow
	for (const id of Object.keys(objects)) if (!objects[id].adopted) for (const e of [...(OST[id] || [])].reverse()) {
		const v = visualFor(objects[id], e.state);
		if (v?.isObject3D) v.visible = false;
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
		COLLIDE?.reset();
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
	// the pot's burner is lit while the pot stands on it, and the water comes to the boil and goes off it over some seconds
	// (it steamed cold beside the sink, and carried its flame about with it)
	let potOn = null, wokOn = null;
	function heatPot(t) {
		if (!opts.propsApi?.setBoil || !OBJ.pot || !cfg.places?.burner_pot) return;
		const at = place("burner_pot").p;
		potOn ||= OBJ.pot.filter((iv) => iv.mode === "at" && iv.p && Math.hypot(iv.p.x - at.x, iv.p.z - at.z) < 0.15).map((iv) => [iv.t0, iv.t1 ?? Infinity]);
		let boil = 0, lit = 0;
		for (const [a, b] of potOn) {
			if (t >= a && t < b) { lit = 1; boil = Math.max(boil, 0.05 + 0.95 * smooth((t - a) / 28)); }
			else if (t >= b) boil = Math.max(boil, 1 - smooth((t - b) / 30));
		}
		opts.propsApi.setBoil(boil);
		const low = onLow ? 0.2 : 1; // turned to low while everyone dances
		opts.propsApi.setBurner?.("prop_pot", lit * low);
		// the wok's is lit from the oil going in until the food is dished up, else a low flame: its glow is baked into the room
		wokOn ||= (() => { const L = OST.wok || [], on = L.find((x) => x.state !== "dry"), off = L.find((x) => x.state === "low"); return [on?.t ?? 0, off?.t ?? Infinity]; })();
		opts.propsApi.setBurner?.("prop_wok", (t >= wokOn[0] && t < wokOn[1] ? 1 : 0.35) * low);
	}
	let onLow = false;
	function enterDance(beatClock) {
		const open = breaks.find((b) => b.end === Infinity && !b.scripted);
		if (open) { open.liveClock = beatClock || open.liveClock; return; }
		breaks.push({ start: time, end: Infinity, liveClock: beatClock || null });
		onLow = true;
	}
	function exitDance() {
		const open = breaks.find((b) => b.end === Infinity && !b.scripted);
		if (!open) return;
		open.end = time;
		onLow = false;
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
			return planKey();
		}
		const mix = (v) => { h ^= Math.round(v * 1e3) | 0; h = Math.imul(h, 16777619) >>> 0; };
		mix(CYCLE);
		for (const id of ids) { for (const c of id) mix(c.charCodeAt(0)); for (const g of SEG[id]) { mix(g.t0); mix(g.t1); const q = g.p || g.from; if (q) { mix(q.x); mix(q.y); mix(q.z); } } }
		return h.toString(16);
	})();
	// the compiled plan in brief (per rat: segment count, and each walk's start time and end x/z): the bake
	// stores it, and a plan that moved past the tolerance makes the bake stale. The fingerprint hashes only the
	// plan's inputs, so a planner change in this file used to leave the old table shifting the re-planned rats
	// by offsets meant for other paths. A tolerance, not a hash: the full and lean render paths compile plans
	// up to 1 cm / 10 ms apart (the plan reads object meshes), and the bake samples on the full path.
	function planDigest() {
		const out = {};
		for (const id of ids) { const w = []; for (const g of SEG[id]) { const q = g.path?.[g.path.length - 1]; if (g.kind === "walk" && q) w.push(+g.t0.toFixed(3), +q.x.toFixed(3), +q.z.toFixed(3)); } out[id] = [SEG[id].length, w]; }
		return out;
	}
	function planDrift(plan, dt = 0.06, dp = 0.03) {
		const now = planDigest();
		for (const id of ids) {
			const a = plan[id], b = now[id];
			if (!a) return `${id}: not in the bake`;
			// (the number of segments alone does not matter: a wait cut in two is still the same place at the same time)
			if (a[1].length !== b[1].length) return `${id}: ${a[1].length / 3} -> ${b[1].length / 3} walks`;
			for (let i = 0; i < a[1].length; i += 3) {
				if (Math.abs(a[1][i] - b[1][i]) > dt || Math.abs(a[1][i + 1] - b[1][i + 1]) > dp || Math.abs(a[1][i + 2] - b[1][i + 2]) > dp) return `${id}: walk at ${b[1][i].toFixed(1)} s`;
			}
		}
		return null;
	}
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
				const drift = b.head.plan ? planDrift(b.head.plan) : null;
				if (b.head.fingerprint !== fingerprint || b.head.cycle !== CYCLE) console.info(`[director:bake] stale bake (${b.head.fingerprint} != ${fingerprint}); runtime passes on. Re-run node tools/bake_cycle.mjs`);
				else if (drift) console.info(`[director:bake] stale bake: the compiled plan moved (${drift}); runtime passes on. Re-run node tools/bake_cycle.mjs`);
				else BAKE = b;
			} catch (e) { console.info("[director:bake] no baked cycle, runtime passes on:", e.message); }
		}
	}
	// offline: sample the runtime passes' root corrections at cycle time t (BAKE must be off)
	function bakeSample(t) {
		evaluate(t, 0, false);
		return ids.map((id) => { const a = ratObjects[id].position, b = poseP[id]; return [a.x - b.x, a.y - b.y, a.z - b.z, b.x, b.y, b.z]; }); // correction, planned root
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
	// runtime collision response (game-style, after the bake and touch-ups): ?collide=0 or cfg.collide === false turns it off;
	// the bake's own sampling page (?resolve=1) never runs it
	const COLLIDE = await (async () => {
		const flag = typeof location !== "undefined" ? new URLSearchParams(location.search).get("collide") : null;
		if (STRICT || RESOLVE || flag === "0" || cfg.collide === false || opts.collide === false) return null;
		const contain = (k, t) => { const out = new Set(); let iv = ivAt(k, t), g = 0; while (iv && iv.mode === "in" && iv.in && g++ < 6) { out.add(iv.in); iv = ivAt(iv.in, t); } for (const j in OBJ) { let jv = ivAt(j, t), h = 0, x = j; while (jv && jv.mode === "in" && jv.in && h++ < 6) { if (jv.in === k) { out.add(j); break; } x = jv.in; jv = ivAt(x, t); } } return out; };
		const _bb = new THREE.Box3();
		return await createCollide({
			scene, ids, ratObjects, rigs, objects, ivAt, cfg, mode: typeof location !== "undefined" ? new URLSearchParams(location.search).get("collidemode") : null, maxv: typeof location !== "undefined" ? new URLSearchParams(location.search).get("maxv") : null, db: typeof location !== "undefined" ? new URLSearchParams(location.search).get("db") : null, rrm: typeof location !== "undefined" ? new URLSearchParams(location.search).get("rrm") : null, pmax: typeof location !== "undefined" ? new URLSearchParams(location.search).get("pmax") : null, ret: typeof location !== "undefined" ? new URLSearchParams(location.search).get("ret") : null,
			segOf: (id, t) => SEG[id][segAt(id, t)],
			mobility, onLevel, pinned: (id) => !!R_[id].pinned,
			tucked: (id, t) => { const s = SEG[id][segAt(id, t)]; return s.kind === "idle" && !!place(R_[id].home || id).inside; },
			handover: (a, b, t) => /^(give|take)/.test(SEG[a][segAt(a, t)]?.clip || "") && /^(give|take)/.test(SEG[b][segAt(b, t)]?.clip || ""),
			smallObj: (k) => !footOf(k),
			boxOf: (k) => (objects[k]?.holder ? solidBox(objects[k].holder, _bb).clone() : null),
			flatBroad: (k) => { const b = solidBox(objects[k].holder, _bb); return Math.min(b.max.x - b.min.x, b.max.z - b.min.z) >= 0.1 && b.max.y - b.min.y < 0.045; },
			related: contain,
			stateKey: (k, t) => objStateAt(k, t),
			restingAt: (k, t) => ivAt(k, t)?.mode === "at",
			ground,
			stands,
		});
	})();
	// load perf (engine boot): with opts.yield (async fn), the initial seek is setTime's exact steps with
	// `await opts.yield()` between warm-up steps, so its 2.5 s warm-up (~0.5 s of CPU) does not freeze the page.
	if (typeof opts.yield === "function") {
		const t = opts.t ?? 0;
		if (Math.abs(t - time) > 0.5) for (const k in LASTC) delete LASTC[k];
		COLLIDE?.reset();
		time = t;
		const dt = 1 / 60;
		for (const id of ids) rigs[id].reset();
		for (let s = t - 2.5; s < t - 1e-6; s += dt) { evaluate(s, dt, true, true); await opts.yield(); }
		evaluate(t, dt, true);
	} else setTime(opts.t ?? 0);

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
		objectState: (id, t = time) => (OST[id] ? objStateAt(id, t) : null), // an object's state at cycle time t (fx: the wok steams only with food in it)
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
		schedule: { segments: SEG, objects: OBJ, states: OST, tasks: STAGE?.ends || taskEnd, cues: STAGE?.cues, asides, outings, crew: CREW },
		stage: STAGE,
		dispose() { // takes its objects out of the scene again (tools swap the script in a running page: ctx.replan)
			for (const o of Object.values(objects)) {
				if (o.adopted) { o.was.parent.add(o.adopted); o.adopted.position.copy(o.was.p); o.adopted.quaternion.copy(o.was.q); o.adopted.scale.copy(o.was.s); o.adopted.visible = true; }
				for (const n of Object.values(o.partNodes || {})) n.removeFromParent();
				o.holder.removeFromParent();
			}
		},
		// world-space XZ boxes of the props at cycle time t (for dance paths, the engine, debugging)
		obstacles: (t = 0) => obstacles.map((o) => { const c = o.obj ? objPosAt(o.obj, t) : o.anchor; return { name: o.name, obj: o.obj, min: c.clone().add(o.min), max: c.clone().add(o.max) }; }),
		events: { tasks: taskEnd },
		ground,
		place,
		config: cfg,
		_resolveProbe(id, t) { evaluate(t, 0, false); buildSettleCache(t); const o = ratObjects[id], b = new THREE.Box3(o.position.clone().addScalar(-0.13), o.position.clone().addScalar(0.13)); return (resolveBoxes = null, settleCache.targets.filter((n) => { n.updateWorldMatrix(true, false); if (!n.geometry.boundingBox) n.geometry.computeBoundingBox(); return n.geometry.boundingBox.clone().applyMatrix4(n.matrixWorld).intersectsBox(b); }).map((n) => [n.name, !!n.geometry.boundsTree, settleCache.owner.get(n) || null])); },
		setTouchups(list) { TOUCH = Array.isArray(list) ? anchorTouch(list) : []; },
		get touchups() { return TOUCH.slice(); },
		collide: COLLIDE,
		bake: { fingerprint, collisionFp: COLL?.head.fp ?? null, get active() { return !!BAKE; }, sample: bakeSample, planDigest, collisionData: () => ({
			hf: HF && { x0: HF.x0, z0: HF.z0, cell: HF.cell, nx: HF.nx, nz: HF.nz, L: HF_L, levels: Array.from(HF.levels) },
			surfaces: surfaces.map((x) => ({ ...x })),
			obstacles: obstacles.map((o) => ({ name: o.name, obj: o.obj || null, anchor: o.anchor.toArray(), min: o.min.toArray(), max: o.max.toArray() })),
			places: Object.fromEntries(Object.keys(cfg.places || {}).map((k) => { const r = place(k); return [k, { p: r.p.toArray(), yaw: r.yaw, src: r.src }]; })),
			sizes: Object.fromEntries(Object.keys(objects).map((k) => [k, objects[k].holder ? measure(k) : null]).filter(([, b]) => b && !b.isEmpty()).map(([k, b]) => [k, { min: b.min.toArray().map((v) => +v.toFixed(4)), max: b.max.toArray().map((v) => +v.toFixed(4)) }])),
			asides: COLL ? { plan: planKey(), list: saved || found, outings: [...outings] } : null,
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
