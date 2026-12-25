// The player: sixteen rats and everything they touch, from the stage script (SPEC §18, §21).
//
// API (stable; old fields kept as aliases)
//   import { createDirector, install } from "./characters/director.js";
//   const d = await createDirector({
//     scene,                      // THREE.Scene; the director adds object stand-ins / props to it
//     anims,                      // the clips: clips_file.js {animations, meta, propCorr} (fitted to rat.glb), or a loaded rat_anims.glb
//     rats,                       // optional { id: Object3D } already created (rat.js createRat().object)
//     ratFactory,                 // optional async (id, rosterEntry) => Object3D for missing roster ids
//     props, stands,              // props.js api: props.dyn (dyn_* nodes) / props.stands (stand_* nodes)
//     config, configUrl,          // the stage script: object or URL (default /content/scene/stage.json)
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
//   content/scene/stage.json (+ one file per station in content/scene/stage/) says who does what, where and when
//   (docs/contracts/stage.md). stage.js compiles it into, per rat, time segments (walk, act, hop, idle) and, per
//   object, intervals of where it is (lying, held, inside another object, on its way) with a state timeline. What
//   cannot be is a problem there (d.stage.problems), never something this file puts right afterwards: it draws
//   exactly what was compiled. Everything is a pure function of the round's time, so ?t= shots are exact; only
//   rig.js secondary motion is simulated (warm-up on setTime). Checked by tools/check_stage.mjs.
import { dishModel } from "../world/dishes.js";
import { settle } from "../engine/matrices.js";
import * as THREE from "three";
import { createRig, readAnimMeta, retargetClips, rng, propCorrection } from "./rig.js";
import { compileStage, holdOf } from "./stage.js";
import { planTails } from "./tails.js";
import { makeBites } from "./bites.js";

const V3 = (a) => new THREE.Vector3(a?.[0] ?? 0, a?.[1] ?? 0, a?.[2] ?? 0);
const smooth = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
const warned = new Set();
const warn = (msg) => { if (!warned.has(msg)) { warned.add(msg); console.warn("[director]", msg); } };
// bounds of an object's solid geometry: engine FX (fx_*, steam, haze), col_* proxies, helpers and
// depth-less transparent sheets are skipped (an FX quad under the pot is 2 m wide)
const FX_RE = /^(fx_|col_)|steam|haze|helper|^GLASS/i;
const _bxTmp = new THREE.Box3(); const _bxP = new THREE.Vector3(); let measured = 0; // (how often something was: placeOne)
export function solidBox(root, out = new THREE.Box3(), exact = false) { // exact: every corner of what is there, not the boxes round its parts (those of a turned part are too big)
	out.makeEmpty(); measured++;
	root.updateWorldMatrix(true, true);
	root.traverse((m) => {
		if (!m.isMesh || !m.visible) return;
		for (let n = m; n && n !== root.parent; n = n.parent) if (FX_RE.test(n.name) || n.visible === false) return;
		if (m.material?.transparent && m.material?.depthWrite === false) return;
		if (!m.geometry.boundingBox) m.geometry.computeBoundingBox();
		if (exact) { const P = m.geometry.attributes.position; for (let i = 0; i < P.count; i++) out.expandByPoint(_bxP.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld)); return; }
		out.union(_bxTmp.copy(m.geometry.boundingBox).applyMatrix4(m.matrixWorld));
	});
	return out;
}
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
		case "carton": { // a 2 x 2 pulp egg carton; in front, between the cells, stands the stick_post
			const pulp = mat("#cdbfa3", { roughness: 1, side: 2 }), W = 0.08, D = 0.11, top = 0.022, cells = [[-0.022, -0.033], [0.022, -0.033], [-0.022, 0.033], [0.022, 0.033]];
			const deck = new THREE.Shape(); deck.moveTo(-W / 2, -D / 2); deck.lineTo(W / 2, -D / 2); deck.lineTo(W / 2, D / 2); deck.lineTo(-W / 2, D / 2); deck.closePath();
			for (const [x, z] of cells) { const h = new THREE.Path(); h.absarc(x, -z, 0.0175, 0, Math.PI * 2, true); deck.holes.push(h); }
			add(new THREE.ExtrudeGeometry(deck, { depth: 0.002, bevelEnabled: false, curveSegments: 20 }).rotateX(-Math.PI / 2), pulp, [0, top - 0.002, 0]);
			const cup = new THREE.LatheGeometry([[0.0001, 0.001], [0.009, 0.0012], [0.0135, 0.006], [0.0165, 0.014], [0.0175, top]].map(([r, y]) => new THREE.Vector2(r, y)), 20);
			for (const [x, z] of cells) add(cup, pulp, [x, 0, z]);
			add(new THREE.BoxGeometry(W, top - 0.004, 0.002), pulp, [0, (top - 0.004) / 2, -D / 2 + 0.001]); add(new THREE.BoxGeometry(W, top - 0.004, 0.002), pulp, [0, (top - 0.004) / 2, D / 2 - 0.001]); // end walls
			add(new THREE.BoxGeometry(0.002, top - 0.004, D), pulp, [-W / 2 + 0.001, (top - 0.004) / 2, 0]); add(new THREE.BoxGeometry(0.002, top - 0.004, D), pulp, [W / 2 - 0.001, (top - 0.004) / 2, 0]); // side walls
			break;
		}
		case "stick_post": // the carton's hollow post, wide enough for a pair of chopsticks (cfg.rims has its opening)
			add(new THREE.LatheGeometry([[0.0001, 0], [0.0112, 0], [0.0114, 0.032], [0.0098, 0.032], [0.0098, 0.0012], [0.0001, 0.0012]].map(([r, y]) => new THREE.Vector2(r, y)), 18), mat("#cdbfa3", { roughness: 1, side: 2 }));
			break;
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
// config loading (stage.json + its stations)
// ---------------------------------------------------------------------------------
async function loadConfig(opts) {
	let cfg = opts.config;
	const url = opts.configUrl || "/content/scene/stage.json";
	if (!cfg) {
		try { cfg = await (await fetch(url)).json(); } catch (e) { warn(`no ${url} (${e.message}); running with an empty recipe`); cfg = { roster: [], places: {}, objects: [], tasks: [] }; }
	}
	cfg = structuredClone(cfg);
	const base = url.replace(/[^/]*$/, "");
	for (const f of cfg.fragments || []) {
		try {
			const frag = await (await fetch(base + f)).json();
			// a place, a thing or a task belongs to one station: a second one of the same name sent the first one's rats to the
			// other's side of the counter. compileStage reports what is found here
			for (const k in frag.places || {}) { if (cfg.places?.[k]) (cfg.clashes ||= []).push(`place ${k} (again in ${f})`); (cfg.places ||= {})[k] = frag.places[k]; }
			for (const k of ["ropes", "obstacles", "surfaces"]) if (frag[k]) (cfg[k] ||= []).push(...frag[k]);
			for (const k of ["roster", "objects", "tasks"]) for (const x of frag[k] || []) {
				if ((cfg[k] ||= []).some((y) => y.id === x.id)) (cfg.clashes ||= []).push(`${k}: ${x.id} (again in ${f})`); else cfg[k].push(x);
			}
		} catch (e) { warn(`fragment ${f} failed: ${e.message}`); }
	}
	return cfg;
}

// ---------------------------------------------------------------------------------
// content/scene/stage.collision.bin (tools/stage_collision.mjs): "RCL1", u32 header length, JSON header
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
	const meta = anims.meta ? { ...anims.meta } : readAnimMeta(anims); // (clips_file.js, or a glb as it was exported)
	const clipLen = (n) => meta[n]?.length || 1;
	const hasClip = (n) => !!meta[n];
	const CYCLE = cfg.cycle || 660;
	const FADE = cfg.fade ?? 0.3;
	const counter = cfg.counterY ?? 0.92;
	// §25d: the plan's collision data (height grid, surfaces, static obstacle boxes, resolved places) is baked
	// from the full-render scene by tools/stage_collision.mjs, so the plan does not depend on which render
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

	// the ways that were found when it was last checked: see stage.js, `kept`. ?ways=0: look for them again
	let WAYS = null, LANES = null; // (and the lanes of the tails: tails.js)
	if (Array.isArray(cfg.ways)) WAYS = cfg.ways; // handed over by another page that has just looked for them (tools/check_stage.mjs)
	else if (cfg.ways && opts.ways !== null && !(typeof location !== "undefined" && new URLSearchParams(location.search).get("ways") === "0")) {
		try { const j = await (await fetch(cfg.ways)).json(); if (j.collision === COLL?.head.fp) { WAYS = j.ways; LANES = j.tails; } else console.info("[director] the kept ways are from another room"); } catch (e) { console.info("[director] no kept ways:", e.message); }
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
	let HN = null, HNof = null; const levelsIn = (c) => { // how many levels of a cell there are to look at (most have two or three)
		if (HNof !== HF) { HN = new Uint8Array(HF.nx * HF.nz); HNof = HF; } if (HN[c]) return HN[c] - 1;
		let n = HF_L; while (n > 0 && !(HF.levels[c * HF_L + n - 1] > 0)) n--; HN[c] = n + 1; return n;
	};
	function ground(x, z, y = Infinity, reach = 0.05) {
		if (HF) {
			const i = Math.floor((x - HF.x0) / HF.cell), j = Math.floor((z - HF.z0) / HF.cell);
			if (i >= 0 && j >= 0 && i < HF.nx && j < HF.nz) {
				const c = j * HF.nx + i, o = c * HF_L, L = HF.levels, top = y + reach; let best = 0;
				for (let k = 0, n = levelsIn(c); k < n; k++) { const v = L[o + k]; if (v > best && v <= top) best = v; }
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
	// the worktop's front edge: a root this close to it leaves the hips, or a whole sprawl, in the air
	const EDGE_Z = cfg.edgeClear ?? -0.05;
	const nearEdge = (x, y, z, m = EDGE_Z) => z > m && z < 0.1 && x > -2.04 && x < 1.05 && Math.abs(y - 0.92) < 0.015;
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
		propCorr[id] = anims.propCorr || { L: propCorrection(anims.scene, root, "L"), R: propCorrection(anims.scene, root, "R") };
		const clips = anims.propCorr ? anims.animations : retargetClips(anims.animations, anims.scene, root);
		const tierQ = ids.indexOf(id) < tierCount ? quality : "low";
		rigs[id] = createRig(root, { clips, meta, quality: tierQ, seed: ids.indexOf(id) + seed * 31, ground, solid: solidAbove, disable: opts.disable });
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
		if (obj.size) { v.scale.multiplyScalar(obj.size[0]); v.position.y += obj.size[1] * (1 - obj.size[0]); } // size: [how big, about which point of the shaft]: a tool made for the one who holds it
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
		return S.posture === "reared" ? (hasClip("reared_idle") ? "reared_idle" : "idle") : hasClip("fours_idle") ? "fours_idle" : "idle";
	};
	for (const id of ids) {
		const home = place(R_[id].home || id);
		rs[id] = { t: 0, p: home.p.clone(), yaw: home.yaw + THREE.MathUtils.degToRad(R_[id].faceYaw || 0), holding: null, lastAct: null, posture: R_[id].posture || (R_[id].idle && meta[R_[id].idle]?.posture) || "fours" };
		SEG[id] = [];
	}
	for (const o of Object.values(objects)) {
		const later = !o.in && ((!o.at && !o.node) || o.at === "auto" || o.at === "hand" || typeof o.at === "object"); // the stage compiler finds out where it is
		const at = o.in ? null : later ? { p: new THREE.Vector3(0, -2, 0), yaw: 0 } : o.at && o.at !== "auto" ? place(o.at) : o.anchor ? { p: o.anchor, yaw: 0 } : place("nowhere");
		OBJ[o.id] = [{ t0: 0, mode: o.in ? "in" : "at", in: o.in, slot: o.slot, rot: o.in && o.slotRot ? new THREE.Quaternion().setFromEuler(new THREE.Euler(...o.slotRot.map((v) => (v * Math.PI) / 180))) : null, p: at ? at.p.clone().add(V3(o.slot)) : null, yaw: o.yaw != null ? THREE.MathUtils.degToRad(o.yaw) : at?.yaw || 0 }]; // slotRot (deg): how it sits in its container (eggs upright in the carton cups)
		OST[o.id] = [{ t: 0, state: o.state }];
	}
	// evaluate() asks for the same things at the same moment over and over: the answer is kept until the next one (nowN counts them)
	let nowT = NaN, nowN = 0;
	const objStateAt = (id, t) => { const L = OST[id]; if (t === nowT && L.n === nowN) return L.now; let s = L[0].state; for (const e of L) if (e.t <= t) s = e.state; if (t === nowT) { L.n = nowN; L.now = s; } return s; };
	function objPush(id, iv) {
		const L = OBJ[id];
		if (!L) { warn(`unknown object '${id}'`); return; }
		L[L.length - 1].t1 = iv.t0;
		L.push(iv);
	}
	function ivAt(id, t) {
		const L = OBJ[id]; if (t === nowT && L.n === nowN) return L.now;
		let iv = L[0];
		for (const x of L) if (x.t0 <= t) iv = x;
		if (t === nowT) { L.n = nowN; L.now = iv; }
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
	let SRC = null; // provenance: "<task>#<step index>" of the step being compiled
	function addSeg(id, seg) {
		const S = rs[id];
		if (SRC && !seg.src) seg.src = SRC;
		// fill any gap since the last segment (S.t can be bumped to a step's start with no segment)
		const L = SEG[id], tEnd = L.length ? L[L.length - 1].t1 : 0;
		if (seg.t0 > tEnd + 1e-6) L.push({ t0: tEnd, t1: seg.t0, kind: "idle", clip: idleClip(id), p: S.p.clone(), yaw: S.yaw, src: SRC });
		SEG[id].push(seg);
		S.t = seg.t1;
	}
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
	const seenAs = (k) => (OST[k] || []).map((e) => e.state).concat(objects[k].state).find((x) => x && x !== "gone"); // the first state in which there is something to see
	const measure = (k, exact = false) => {
		const h = objects[k].holder, q = h.quaternion.clone(), pp = h.position.clone();
		h.quaternion.identity(); h.position.set(0, 0, 0);
		let own = null; h.traverse((m) => { if (m.userData.inside) own = m; }); // (a bowl is as big as it is, whatever lies in it)
		let bx = solidBox(own || h, undefined, exact);
		if (bx.isEmpty() && seenAs(k)) { const v = visualFor(objects[k], seenAs(k)), was = v.visible; v.visible = true; bx = solidBox(h, undefined, exact); v.visible = was; } // not there yet when the round begins: as it looks when it comes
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

	let STAGE = null;
	{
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
	// ---------- a long wait is spent somewhere with room ----------
	// a tool at rest lies on its side, tip along the place's yaw, turned by 90° steps until its whole footprint lies on the
	// support, and seated on its lowest point (§24c: tools are not centred on their grip, a skimmer is all basket at one end)
	const _rh = new THREE.Matrix4(), _rq = new THREE.Quaternion(), _rb = new THREE.Box3(), _yAxis = new THREE.Vector3(0, 1, 0);
	const VERTS = {}; // every point of a thing as it looks now, in its own frame (boxes of turned parts are too big: a bunch lay 12 mm above its board)
	// a half of something that two rats have pulled apart goes where the paws of the one that has it are
	const _pa = new THREE.Vector3(), _pb = new THREE.Vector3(), _pv = new THREE.Vector3(), _pc = new THREE.Vector3();
	function toPaws(k, st, rat, h, w) {
		const pts = outerOf(k, st), u = smooth(Math.max(0, Math.min(1, w))); if (!pts.length || !u) return;
		rigs[rat].bone("prop.L").getWorldPosition(_pa); rigs[rat].bone("prop.R").getWorldPosition(_pb);
		_pc.set(0, 0, 0); for (const p of pts) _pc.add(p); _pc.divideScalar(pts.length).applyQuaternion(h.quaternion); // its middle, from its origin
		const x = h.position.x, y = h.position.y, z = h.position.z;
		for (let i = 0; i < 5; i++) {
			let gap = Infinity; for (const p of pts) { _pv.copy(p).applyQuaternion(h.quaternion).add(h.position); gap = Math.min(gap, _pv.distanceTo(_pa), _pv.distanceTo(_pb)); }
			gap -= PAW_R; if (gap < 5e-4) break;
			_pv.copy(_pa).add(_pb).multiplyScalar(0.5).sub(h.position).sub(_pc); const l = _pv.length(); if (l < 1e-4) break; h.position.addScaledVector(_pv, Math.min(1, gap / l));
		}
		h.position.set(x + (h.position.x - x) * u, y + (h.position.y - y) * u, z + (h.position.z - z) * u);
	}
	const PAW_R = 0.007;
	const vertsOf = (k, at0 = objStateAt(k, 0)) => {
		const h = objects[k].holder, st = at0 === "gone" ? seenAs(k) : at0, key = k + ":" + st; if (VERTS[key]) return VERTS[key];
		h.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(h.matrixWorld).invert(), m4 = new THREE.Matrix4(), out = [];
		const own = visualFor(objects[k], st), vis = own.isObject3D ? own : h;
		vis.traverse((m) => { if (!m.isMesh || (m.material?.transparent && m.material?.depthWrite === false)) return; for (let n = m; n && n !== vis; n = n.parent) if (FX_RE.test(n.name) || n.visible === false) return; m4.multiplyMatrices(inv, m.matrixWorld); const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i++) out.push(new THREE.Vector3().fromBufferAttribute(p, i).applyMatrix4(m4)); });
		return out.length ? (VERTS[key] = out) : out; // (its model may still be on its way)
	};
	// the points of a thing that stick out furthest on every side: the lowest of them is where it touches what it stands or lies on
	const OUTER = {}, OUT_DIRS = Array.from({ length: 160 }, (_, i) => { const y = 1 - (2 * i + 1) / 160, f = i * 2.39996, w = Math.sqrt(1 - y * y); return new THREE.Vector3(Math.cos(f) * w, y, Math.sin(f) * w); });
	const outerOf = (k, st) => { const key = k + ":" + st; if (OUTER[key]) return OUTER[key]; const all = vertsOf(k, st), out = [...new Set(OUT_DIRS.map((d) => { let b = null, m = -Infinity; for (const p of all) { const e = p.dot(d); if (e > m) { m = e; b = p; } } return b; }).filter(Boolean))]; return all.length ? (OUTER[key] = out) : out; };
	// a tool that is at work in a vessel stays inside it: over the rim, off the walls and the floor. How far it has to come up for that.
	// cfg.rims: {vessel: [radius, height above its foot]}
	const SHAFTS = {}, _rp = Array.from({ length: 9 }, () => new THREE.Vector3());
	const shaftOf = (k) => (SHAFTS[k] ||= (() => { // its middle line, from end to end
		const all = vertsOf(k, objStateAt(k, 0)), b = new THREE.Box3().setFromPoints(all), s = b.getSize(new THREE.Vector3()), x = s.x > s.y && s.x > s.z ? "x" : s.y > s.z ? "y" : "z", out = [];
		for (let i = 0; i < 9 && all.length; i++) { const lo = b.min[x] + s[x] * i / 9, q = all.filter((p) => p[x] >= lo - 1e-6 && p[x] <= lo + s[x] / 9 + 1e-6); if (q.length) out.push(new THREE.Box3().setFromPoints(q).getCenter(new THREE.Vector3())); }
		return out;
	})());
	// the inside of a vessel: how high its floor or wall is at each distance from its middle, out to the rim (what is in it does not count)
	const BORES = {}, BORE_N = 14, boreOf = (v) => (BORES[v] ||= (() => {
		const h = objects[v].holder, [R, H] = cfg.rims[v], own = [], all = new THREE.Box3(), s = new THREE.Vector3(), rc = new THREE.Raycaster(), o = new THREE.Vector3(), dn = new THREE.Vector3(), out = [];
		h.updateMatrixWorld(true); h.traverseVisible((m) => { if (m.isMesh && !(m.material?.transparent && m.material?.depthWrite === false) && !FX_RE.test(m.name)) { m.geometry.boundingBox || m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld); own.push([m, b]); all.union(b); } });
		all.getSize(s); const w = Math.max(s.x, s.z), y = s.y, walls = own.filter(([, b]) => { b.getSize(s); return Math.max(s.x, s.z) >= 0.6 * w && s.y >= 0.5 * y; }).map(([m]) => m);
		dn.set(0, -1, 0).transformDirection(h.matrixWorld);
		for (let i = 0; i <= BORE_N; i++) { let top = 0; for (let a = 0; a < 8; a++) { rc.set(o.set(Math.cos(a * 0.785 + 0.2) * R * i / BORE_N, H + 0.1, Math.sin(a * 0.785 + 0.2) * R * i / BORE_N).applyMatrix4(h.matrixWorld), dn); const g = rc.intersectObjects(walls, false)[0]; if (g) top = Math.max(top, h.worldToLocal(g.point).y); } out.push(Math.min(H, top)); }
		out[BORE_N] = H; return walls.length ? out : null;
	})());
	function overRim(k, pos, quat, st, carried = false) { // carried: upright, on its way; whoever has it lifts it over the rim as they come up to it
		let up = 0;
		for (const v in cfg.rims || {}) {
			const c = objects[v]?.holder.position, [R, H] = cfg.rims[v]; if (!c || v === k || Math.abs(c.x - pos.x) > 0.4 || Math.abs(c.z - pos.z) > 0.4) continue;
			const vq = objects[v].holder.quaternion; if (1 - 2 * (vq.x * vq.x + vq.z * vq.z) < 0.98) continue; // (being poured)
			const L = shaftOf(k), y = c.y + H + 0.006; let nearest = Infinity; for (let i = 0; i < L.length; i++) { _rp[i].copy(L[i]).applyQuaternion(quat).add(pos); nearest = Math.min(nearest, Math.hypot(_rp[i].x - c.x, _rp[i].z - c.z)); }
			for (let i = 0; i + 1 < L.length; i++) {
				const a = _rp[i], b = _rp[i + 1], ra = Math.hypot(a.x - c.x, a.z - c.z), rb = Math.hypot(b.x - c.x, b.z - c.z); if (ra < R === rb < R) continue;
				const u = (R - ra) / (rb - ra), at = a.y + (b.y - a.y) * u; if (at < y && at > c.y - 0.01) up = Math.max(up, y - at);
			}
			if (carried) for (const e of outerOf(k, st)) { const p = _rw.copy(e).applyQuaternion(quat).add(pos), r = Math.hypot(p.x - c.x, p.z - c.z); if (p.y < y && r >= R && r < R + 0.03) up = Math.max(up, (y - p.y) * smooth((R + 0.03 - r) / 0.024)); }
			if (nearest > (carried ? 1 : 0.6) * R) continue; // (beside it)
			const B = boreOf(v); if (!B) continue;
			for (const e of outerOf(k, st)) { const p = _rw.copy(e).applyQuaternion(quat).add(pos), r = Math.hypot(p.x - c.x, p.z - c.z) / R * BORE_N; if (r >= BORE_N || p.y < c.y - 0.03) continue; const n = Math.floor(r), f = c.y + B[n] + (B[n + 1] - B[n]) * (r - n) + 0.002; if (p.y < f) up = Math.max(up, f - p.y); }
		}
		return Math.min(up, 0.08);
	}
	// a loose thing that falls into a vessel, or is tipped out of it, does not go through its side: up along the vessel's own axis until all of it is inside
	const _rx = new THREE.Vector3(), _rm = new THREE.Matrix4();
	function insideOf(v, k, st, h) { // -> how far
		const B = cfg.rims?.[v] && boreOf(v); if (!B) return 0; const vh = objects[v].holder, [R, H] = cfg.rims[v]; vh.updateMatrixWorld(true); _rm.copy(vh.matrixWorld).invert(); let up = 0, within = false;
		for (const e of outerOf(k, st)) { const p = _rx.copy(e).applyQuaternion(h.quaternion).add(h.position).applyMatrix4(_rm), r = Math.hypot(p.x, p.z) / R * BORE_N; if (r >= BORE_N || p.y > H || p.y < -0.02) continue; const n = Math.floor(r), f = B[n] + (B[n + 1] - B[n]) * (r - n) + 0.001; if (r < 0.75 * BORE_N) within = true; if (p.y < f) up = Math.max(up, f - p.y); }
		_rx.set(0, 1, 0).applyQuaternion(vh.quaternion); return within ? Math.min(up, 0.05) : 0;
	}
	const _rw = new THREE.Vector3();
	// a vessel that is poured out is tilted further than in the clip (k times), about the middle of its rim
	const _to = new THREE.Vector3(), _tc = new THREE.Vector3(), _tq2 = new THREE.Quaternion();
	function tipOver(v, k, h) {
		const [R, H] = cfg.rims[v], up = _to.set(0, 1, 0).applyQuaternion(h.quaternion), a = Math.acos(Math.min(1, up.y)); if (a < 0.02) return;
		_tc.set(0, H, 0).applyQuaternion(h.quaternion).add(h.position); const x = a * (k - 1), l = Math.hypot(up.x, up.z); _tc.y -= R * Math.sin(x) * 0.2;
		_tq2.setFromAxisAngle(_to.set(up.z / l, 0, -up.x / l), x); h.quaternion.premultiply(_tq2); h.position.copy(_tc).sub(_to.set(0, H, 0).applyQuaternion(h.quaternion));
	}
	function rimShift(k, r, out) { // how far the piece of its rim that the rat holds is from where the clip has it
		const [R, H] = cfg.rims[k], T = objects[k].track, h = objects[k].holder; _tc.set(0, H, 0).applyQuaternion(T.q).add(T.p); const dx = r.x - _tc.x, dz = r.z - _tc.z, l = Math.hypot(dx, dz) || 1;
		_tc.x += dx / l * R; _tc.z += dz / l * R; return out.copy(_tc).sub(T.p).applyQuaternion(_tq2.copy(T.q).invert()).applyQuaternion(h.quaternion).add(h.position).sub(_tc);
	}
	// what is liquid in a vessel: its surface stays level when that is tilted, and as large as the walls let it be; it runs to the lip as the vessel tips,
	// and while it is poured out (o._level: 1 .. 0) what is left of it hangs on to the lip until the last of it is over
	const _lvn = new THREE.Vector3(), _lvm = new THREE.Vector3(), _lvd = new THREE.Vector3(), _lvp = new THREE.Vector3(), _lve = new THREE.Vector3(), _lvf = new THREE.Vector3(), _lvq = new THREE.Vector3(), _lvw = new THREE.Vector3();
	function liquidIn(o) { // the still surface that was modelled, and one that is made anew for every tilt
		const n = o.adopted.getObjectByName("state_beaten"); let wall = null; const old = []; o.adopted.traverse((m) => { wall ||= m.userData.inside; if (m.name === "beaten_tilted") old.push(m); }); for (const m of old) { m.removeFromParent(); m.geometry.dispose(); } if (!n || !wall) return false;
		const flat = n.children.filter((m) => m.isMesh), egg = flat.find((m) => /egg/.test(m.name)); if (!egg?.geometry.morphAttributes.position) return false;
		const P = egg.geometry.attributes.position, Q = egg.geometry.morphAttributes.position[0], UV = egg.geometry.attributes.uv, pts = []; egg.updateMatrix(); n.updateMatrix();
		for (let i = 0; i < P.count; i++) pts.push([_lvp.set(P.getX(i) + Q.getX(i), P.getY(i) + Q.getY(i), P.getZ(i) + Q.getZ(i)).applyMatrix4(egg.matrix).applyMatrix4(n.matrix).clone(), UV?.getX(i) ?? 0, UV?.getY(i) ?? 0]);
		const at = (f) => pts.reduce((a, b) => (f(b[0]) > f(a[0]) ? b : a)), mid = at((q) => -q.x * q.x - q.z * q.z), ex = at((q) => q.x), ez = at((q) => q.z), K = 44; // (how the picture lies on it)
		const high = (r) => { for (let i = 1; i < wall.length; i++) if (r <= wall[i][0]) { const [a, b] = [wall[i - 1], wall[i]]; return a[1] + (b[1] - a[1]) * (r - a[0]) / (b[0] - a[0] || 1); } return Infinity; };
		const top = wall.at(-1)[1], cols = [], g = new THREE.BufferGeometry(), ix = []; for (let x = -0.066; x < 0.067; x += 0.006) for (let z = -0.066; z < 0.067; z += 0.006) { const y = high(Math.hypot(x, z)); if (y < top) cols.push([x, y, z]); }
		g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(3 * (K + 1)), 3)); g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(3 * (K + 1)), 3)); g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(2 * (K + 1)), 2));
		for (let i = 0; i < K; i++) ix.push(0, 1 + (i + 1) % K, 1 + i); g.setIndex(ix); const m = new THREE.Mesh(g, egg.material); m.name = "beaten_tilted"; m.castShadow = m.receiveShadow = true; m.frustumCulled = false; n.parent.add(m);
		const vol = (h, u) => { let s = 0; for (const [x, y, z] of cols) s += Math.max(0, Math.min(top, (h - u.x * x - u.z * z) / u.y) - y); return s; };
		return { n, m, flat, wall, high, top, K, vol, full: vol(mid[0].y, _lvp.set(0, 1, 0)), uv: (x, z) => { const l = Math.min(1, 0.045 / (Math.hypot(x, z) || 1)); return [mid[1] + (ex[1] - mid[1]) * x * l / ex[0].x + (ez[1] - mid[1]) * z * l / ez[0].z, mid[2] + (ex[2] - mid[2]) * x * l / ex[0].x + (ez[2] - mid[2]) * z * l / ez[0].z]; } };
	}
	function levelIt(o, h) {
		const L = (o._liquid ??= liquidIn(o)); if (!L) return; const v = o._level ?? 1;
		_lvn.set(0, 1, 0).applyQuaternion(_tq2.copy(h.quaternion).invert()); const tilt = Math.hypot(_lvn.x, _lvn.z), on = L.n.visible && (tilt > 0.03 || v < 0.999), inn = (q) => q.y <= L.top + 1e-5 && q.y >= L.high(Math.hypot(q.x, q.z));
		for (const m of L.flat) m.visible = !on; L.m.visible = false; if (!on || tilt < 1e-3 || v < 0.004) return;
		_lvd.set(-_lvn.x / tilt, 0, -_lvn.z / tilt); const R = L.wall.at(-1)[0]; _lvp.copy(_lvd).multiplyScalar(R).setY(L.top); const lip = _lvn.dot(_lvp); // the lowest point of the rim, and how high that is
		let a = -0.06, b = lip; if (L.vol(b, _lvn) > L.full) for (let i = 0; i < 14; i++) { const c = (a + b) / 2; if (L.vol(c, _lvn) < L.full) a = c; else b = c; }
		const [r1, y1] = L.wall.at(-2), sl = Math.hypot(R - r1, L.top - y1); _lvw.copy(_lvd).multiplyScalar(-(L.top - y1) / sl).setY((R - r1) / sl); // (straight away from the wall there)
		_lvm.copy(_lvn).lerp(_lvw, 1 - v).normalize(); _lvp.addScaledVector(_lvn, (b - lip) * smooth((v - 0.8) / 0.2)); _lve.copy(_lvd).addScaledVector(_lvm, -_lvm.dot(_lvd)).normalize(); _lvf.crossVectors(_lve, _lvm);
		let s0 = null, s1 = 0; for (let s = -0.03; s < 0.14; s += 0.002) if (inn(_lvq.copy(_lvp).addScaledVector(_lve, -s))) { s0 ??= s; s1 = s; } if (s0 == null) return;
		const P = L.m.geometry.attributes.position, N = L.m.geometry.attributes.normal, U = L.m.geometry.attributes.uv; _lvp.addScaledVector(_lve, -(s0 + s1) / 2);
		for (let i = 0; i <= L.K; i++) {
			let s = 0; const w = (i - 1) / L.K * 2 * Math.PI, c = Math.cos(w), d = Math.sin(w);
			if (i) { let q = 0.14; for (let k = 0; k < 15; k++) { const e = (s + q) / 2; if (inn(_lvq.copy(_lvp).addScaledVector(_lve, c * e).addScaledVector(_lvf, d * e))) s = e; else q = e; } s += 0.0006; } // (just into the wall)
			_lvq.copy(_lvp).addScaledVector(_lve, c * s).addScaledVector(_lvf, d * s); P.setXYZ(i, _lvq.x, _lvq.y, _lvq.z); N.setXYZ(i, _lvm.x, _lvm.y, _lvm.z); U.setXY(i, ...L.uv(_lvq.x, _lvq.z));
		}
		P.needsUpdate = N.needsUpdate = U.needsUpdate = true; L.m.visible = true;
	}
	// out of a tilted vessel: down its wall to the lowest point of the rim, then it falls. u: 0..1
	const _oe = new THREE.Vector3(), _ol = new THREE.Vector3();
	function overLip(iv, u, p1, out) {
		const v = iv.over.v, h = objects[v].holder, [R, H] = cfg.rims[v]; h.updateMatrixWorld(true);
		lipOf(v, _oe); h.worldToLocal(_oe); const l = Math.hypot(_oe.x, _oe.z) || 1, dx = _oe.x / l, dz = _oe.z / l, s = iv.over.slot, side = s[0] * -dz + s[2] * dx;
		_oe.set(dx * R * 0.97 - dz * side * 0.5, H + 0.008, dz * R * 0.97 + dx * side * 0.5); const q = Math.min(1, u / 0.7);
		_ol.fromArray(s).lerp(_oe, q * q); h.localToWorld(_ol); if (u <= 0.7) return out.copy(_ol);
		const w = (u - 0.7) / 0.3; return out.set(_ol.x + (p1.x - _ol.x) * w, _ol.y + (p1.y - _ol.y) * w * w, _ol.z + (p1.z - _ol.z) * w);
	}
	function rimUp(o, k, t, h, iv) { // up at once is a jump: 0.8 m a second at most, and slowly down again
		const L = (o._rim ||= { y: 0, t: -9 }), dt = t - L.t, want = overRim(k, h.position, h.quaternion, objStateAt(k, t), !!o.staff && iv?.mode === "held" && (!iv.wield || !!o._pass)) * ((o._pass && t < o._pass.from) || (iv?.lift && t < iv.lift[1]) || (iv?.lower && t > iv.lower[0]) || iv?.mode === "at" ? 0 : 1); // (still where it lay, or tipped down to where it will lie: that is clear of every rim)
		L.y = dt >= 0 && dt < 0.12 ? L.y + Math.max(-0.2 * dt, Math.min(0.8 * dt, want - L.y)) : want; L.t = t; return L.y;
	}
	// an egg knocked against a rim stops there: the rim pushes it back by as much as it would go in (once it is open, the rim is in the crack)
	const _re = new THREE.Vector3();
	function offRim(o, k, t, h) {
		const st = objStateAt(k, t), L = (o._off ||= { v: new THREE.Vector3(), t: -9 }), dt = t - L.t; L.t = t;
		if (st !== "whole") { if (dt < 0 || dt > 0.12) L.v.set(0, 0, 0); else L.v.multiplyScalar(Math.exp(-14 * dt)); h.position.add(L.v); return; }
		L.v.set(0, 0, 0); middleOf(k, st, h, _re);
		for (const b in cfg.rims) {
			const q = objects[b]?.holder.position; if (!q || b === k) continue; const [R, H] = cfg.rims[b], dx = _re.x - q.x, dz = _re.z - q.z, l = Math.hypot(dx, dz); if (l < 1e-4 || Math.abs(l - R) > 0.03 || Math.abs(_re.y - q.y - H) > 0.03) continue;
			const y = _re.y - q.y - H, out = Math.sqrt(Math.max(0, 0.0215 ** 2 - y * y)) - (l - R); if (out <= 0) continue; const o1 = Math.min(out, 0.012), h1 = l - R + o1; L.v.x += dx / l * o1; L.v.z += dz / l * o1; L.v.y += Math.max(0, Math.sqrt(Math.max(0, 0.0215 ** 2 - h1 * h1)) - y); // (outwards, as far as there is room for it before the paws; the rest upwards)
		}
		h.position.add(L.v);
	}
	// a long thing turned end over end goes round across the front of whoever holds it, not through its belly. q: to, q0: from
	const _ea = new THREE.Vector3(), _em = new THREE.Vector3(), _eq = new THREE.Quaternion();
	function endOver(q, q0, u, yaw) {
		_ea.set(0, 1, 0).applyQuaternion(q0); const side = _ea.x * Math.cos(yaw) - _ea.z * Math.sin(yaw) < -0.05 ? -1 : 1;
		_em.set(Math.cos(yaw) * side + Math.sin(yaw) * 0.3, 0, -Math.sin(yaw) * side + Math.cos(yaw) * 0.3).normalize(); _eq.setFromUnitVectors(_ea, _em).multiply(q0);
		if (u < 0.5) q.copy(q0).slerp(_eq, 2 * u); else _eq.slerp(q, 2 * u - 1), q.copy(_eq);
	}
	const middleOf = (k, st, h, out) => { const L = outerOf(k, st), b = OUTER[k + ":" + st + ":mid"] ||= new THREE.Box3().setFromPoints(L).getCenter(new THREE.Vector3()); return out.copy(b).applyQuaternion(h.quaternion).add(h.position); };
	const lowOf = (k, st, h) => { let y = Infinity; for (const p of outerOf(k, st)) y = Math.min(y, _ro.copy(p).applyQuaternion(h.quaternion).y); return h.position.y + y; }, _ro = new THREE.Vector3();
	// a tool that is laid down: flat, rolled as it lies best, and tipped until both ends rest: a ladle on its cup and the end of its handle, not on the
	// cup alone. The line it lies on is the edge of its lower outline (seen from the side) below its middle
	function layOn(q, k) {
		const o = objects[k]; q.multiply(layFlat(o)); if (o.layRoll) q.multiply(layRollQ(o));
		if (o._layTip === undefined) {
			o._layTip = null; const b = layFlat(o).clone(); if (o.layRoll) b.multiply(layRollQ(o));
			const up = new THREE.Vector3(0, 1, 0).applyQuaternion(b.invert()), V = o.type === "scallion" || Math.abs(up.y) > 0.5 ? [] : vertsOf(k), P = V.map((v) => [v.y, v.dot(up)]).sort((m, n) => m[0] - n[0] || m[1] - n[1]), H = [];
			for (const c of P) { while (H.length > 1 && (H.at(-1)[0] - H.at(-2)[0]) * (c[1] - H.at(-2)[1]) - (H.at(-1)[1] - H.at(-2)[1]) * (c[0] - H.at(-2)[0]) <= 0) H.pop(); H.push(c); }
			if (H.length > 1) { const mid = (P[0][0] + P.at(-1)[0]) / 2, i = Math.max(1, H.findIndex((c) => c[0] >= mid)), a = Math.atan2(H[i][1] - H[i - 1][1], H[i][0] - H[i - 1][0]); if (Math.abs(a) > 0.03) o._layTip = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0).cross(up).normalize(), -a); }
		}
		return o._layTip ? q.multiply(o._layTip) : q;
	}
	function restPick(k, iv) {
		if (iv._restYaw !== undefined) return iv._restYaw;
		const o = objects[k], c = iv.p, y0 = iv.yaw || 0, g0 = ground(c.x, c.z, c.y + 0.02, 0.03) || c.y;
		let pick = null;
		if (!sizeOf(k).isEmpty()) for (const d of [0, Math.PI / 2, -Math.PI / 2, Math.PI]) {
			layOn(_rq.setFromAxisAngle(_yAxis, y0 + d), k);
			const bx = _rb.copy(sizeOf(k)).applyMatrix4(_rh.makeRotationFromQuaternion(_rq).setPosition(c)), m = 0.004;
			const foot = [[bx.min.x + m, bx.min.z + m], [bx.max.x - m, bx.min.z + m], [bx.min.x + m, bx.max.z - m], [bx.max.x - m, bx.max.z - m], [(bx.min.x + bx.max.x) / 2, (bx.min.z + bx.max.z) / 2]];
			const gs = foot.map(([x, z]) => ground(x, z, c.y, 0.045)).filter((g) => g > 0), top = gs.length ? Math.max(...gs) : c.y; // the real support (a board 8 mm under the place height: the knife floated)
			const seat = bx.min.y - top;
			if (foot.every(([x, z]) => Math.abs(ground(x, z, c.y + 0.02, 0.03) - g0) < 0.012)) { pick = { yaw: y0 + d, seat }; break; }
			pick ??= { yaw: y0 + d, seat };
		}
		iv._restSeat = pick?.seat ?? 0;
		if (pick) { // down until its first point touches what is under that point
			layOn(_rq.setFromAxisAngle(_yAxis, pick.yaw), k);
			let low = Infinity; const q = new THREE.Vector3(); for (const p of vertsOf(k)) { q.copy(p).applyQuaternion(_rq); low = Math.min(low, q.y + c.y - (ground(q.x + c.x, q.z + c.z, c.y + 0.02, 0.05) || -9)); }
			if (isFinite(low)) iv._restSeat = low;
		}
		return (iv._restYaw = pick?.yaw ?? y0);
	}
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
			// no sitting up beneath a shelf
			const low = !!first.p && [-0.02, 0, 0.02].some((d) => { const w = yawAt(first, a0); return solidAbove(first.p.x + Math.sin(w) * d, first.p.z + Math.cos(w) * d, first.p.y + 0.075, first.p.y + 0.15); });
			const nx = L[j + 1], onHaunches = !low && first.p && (postureOf(first.clip) || "fours") === "fours" && b - a0 > 1.3 && [a0 + 0.02, (a0 + b) / 2, b - 0.02].some((q) => {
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
			const close = (q) => STAGE.nearby(q, p.y).some((o) => STAGE.capToThing({ p, yaw }, o) < 0.012) || ids.some((o) => o !== id && STAGE.gapRats({ p, yaw }, STAGE.poseAt(o, q)) < -0.004);
			const choose = (list, r) => { // weighted, that fits, not the one just done
				const near = close(t) || close(t + 3);
				const c = list.filter(([n]) => n !== lastAct && (n !== "look_around" && (!near || !/^(stretch|scratch)/.test(n))) && (n !== "stretch" || roomAhead(t, t + 4)) && (n === "look_around" ? 2.2 : clipLen(n)) <= r);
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
				const calm = up && (low || R() < 0.34) ? choose(FOUR_ACTS, dur) : null; // stays on its feet
				if (calm) { beat(calm, clipLen(calm), false); lastAct = calm; lastWatch = false; return; }
				if (low && up) { beat(restClip, Math.min(dur, 3), true); lastWatch = false; return; }
				// (no sniff beats: that clip puts the shoulders 6 mm over the counter)
				let left = dur - (up ? riseLen : 0);
				const body = choose(REAR_ACTS, left) || "reared_idle";
				if (up) beat("rear_up", meta.rear_up?.length || 0.5, false);
				beat(body, body === "look_around" || body === "reared_idle" ? Math.min(left, 2.2 + R() * 2.4) : clipLen(body), false);
				lastAct = body;
				if (up) beat("settle", meta.settle?.length || 0.5, false);
				lastWatch = false;
			};
			while (b - t > 0.05) {
				const r = b - t, rest = lo + R() * (hi - lo);
				if (paws) { // something in its paws: watch; a reared rat alternates a sniff so a long hold never reads as frozen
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
	const DANCE_ROOM = {};
	let curBreak = null, curW = 0;
	const tmpA = new THREE.Vector3(), tmpB = new THREE.Vector3();
	const GIRTH = {}, girthOf = (k) => { // a round thing: how wide it is at each height, from its foot up
		const st = objStateAt(k, 0); if (GIRTH[k]) return GIRTH[k]; const V = vertsOf(k, st); if (!V.length) return null; const L = {}; for (const v of V) { const y = Math.round(v.y / 0.003); L[y] = Math.max(L[y] || 0, Math.hypot(v.x, v.z)); }
		const out = []; let w = 0; for (const y of Object.keys(L).map(Number).sort((a, b) => a - b)) { w = Math.max(w, L[y]); out.push([y * 0.003, w]); } return (GIRTH[k] = out.length > 1 ? out : null);
	};
	// where a paw of rat r lies on the outside of a round vessel: at the point nearest to where the paw is anyway (sg: 1 left, -1 right; y: how high
	// above its feet), whichever way the vessel is tilted and wherever along it the rat stands. Two at one bowl have four places on it, not one
	// what is poured out of rests on what it is poured into: the tipped vessel is let down until its side lies on the rim or the wall of
	// the other one, which then carries it. w: 0..1, how far it is let down
	const BED = {}, bedOf = (k, t) => { // how high the inside of an open round thing is at each distance from its middle, up to its rim, with the food that is in it by then
		const st = objStateAt(k, t), key = k + ":" + st; if (BED[key]) return BED[key]; const [R, H] = cfg.rims[k], L = {}; for (const v of vertsOf(k, st)) { const q = Math.hypot(v.x, v.z); if (q > R + 0.002 || v.y > H + 0.004) continue; const i = Math.round(q / 0.004); if (!(L[i]?.[1] > v.y)) L[i] = [q, v.y]; }
		return (BED[key] = Object.keys(L).map(Number).sort((a, b) => a - b).map((i) => L[i]));
	};
	function restIn(k, on, h, w, t) {
		if (w <= 0) return; const P = girthOf(k), B = bedOf(on, t), c = objects[on].holder.position, end = B.at(-1)[0]; if (!P) return; let gap = 0.045;
		for (const [y, q] of P) for (let i = 0; i < 40; i++) {
			const a = i * Math.PI / 20; _to.set(Math.sin(a) * q, y, Math.cos(a) * q).applyQuaternion(h.quaternion).add(h.position); const d = Math.hypot(_to.x - c.x, _to.z - c.z); if (d > end + 0.003) continue;
			let j = 1; while (j < B.length - 1 && B[j][0] < d) j++; const [d0, y0] = B[j - 1], [d1, y1] = B[j]; gap = Math.min(gap, _to.y - c.y - y0 - (y1 - y0) * Math.max(0, Math.min(1, (d - d0) / (d1 - d0 || 1))));
		}
		h.position.y -= (gap - 0.004) * w;
	}
	const _oa = new THREE.Vector3(), _ob = new THREE.Vector3();
	function onShell(k, h, r, sg, y, out, off = 0, wide = false) { // wide: the arm on the outside of two rats at one bowl, round it as far as it goes
		const P = girthOf(k), rim = cfg.rims?.[k]?.[1] ?? P.at(-1)[0]; (wide ? _oa.set(0.028 * sg, y, 0.036) : _oa.set(0.021 * sg, y, 0.034)).applyAxisAngle(_up, r.rotation.y).add(r.position); h.worldToLocal(_oa); const R = Math.hypot(_oa.x, _oa.z) || 1e-6; let best = Infinity, br = 0, by = 0;
		for (let i = 1; i < P.length; i++) { const [y0, r0] = P[i - 1], [y1, r1] = P[i], dy = y1 - y0, dr = r1 - r0, u = Math.max(0, Math.min(1, ((_oa.y - y0) * dy + (R - r0) * dr) / (dy * dy + dr * dr || 1))), ny = Math.min(rim - 0.004, y0 + dy * u), nr = r0 + dr * u, d = (ny - _oa.y) ** 2 + (nr - R) ** 2; if (d < best) { best = d; br = nr; by = ny; } }
		return h.localToWorld(out.set(_oa.x / R * (br + off), by, _oa.z / R * (br + off)));
	}
	const onEgg = (r, sg, c, dy, out) => { _oa.set(0.021 * sg, 0, 0.024).applyAxisAngle(_up, r.rotation.y).add(r.position); const dx = _oa.x - c.x, dz = _oa.z - c.z, l = Math.hypot(dx, dz) || 1; return out.set(c.x + dx / l * 0.02, c.y + dy, c.z + dz / l * 0.02); }; // (the side of it that this paw comes from)
	const FACING = Object.keys(objects).filter((k) => objects[k].type === "pot"); const NOSE_IN = /^(eat|sniff|wok_sniff|peel|taste|pinch|dig_in|nose)/, ROUND = Object.keys(objects).filter((k) => /^(egg|egg_shell|egg_bowl|tomato|serving_bowl|compost|salt_cellar|dish)$/.test(objects[k].type) && !objects[k].mouth || objects[k].level), BLOCKS = Object.keys(objects).filter((k) => /^(carton|colander|kettle|recipe_card)$/.test(objects[k].type));
	FACING.unshift(...ROUND); // what its head stays out of
	// what a tail could run into from t0 to t1: everything that stands about during that time, and the wok and the pot
	const TAILS = STAGE && planTails({ kept: STAGE.kept ? LANES : null, ids, SEG, segAt, poseOf: ratPose, scaleOf: (id) => ratObjects[id].scale.x, postureOf, ground, solidAbove, standing(t0, t1) {
		const out = [];
		for (const k in OBJ) {
			if (objects[k].mouth) continue; const b = sizeOf(k); if (!b || b.isEmpty()) continue; const seen = [];
			for (const iv of OBJ[k]) {
				if (iv.t0 >= t1 || iv.t1 <= t0 || iv.mode !== "at" || objStateAt(k, Math.max(t0, iv.t0)) === "gone" || seen.some((p) => p.distanceTo(iv.p) < 0.004)) continue; seen.push(iv.p);
				const p = iv.p, a = iv.yaw || 0, P = girthOf(k), tool = holdFrame(k).tool, sc = objects[k].type === "scallion", s = Math.sin(a), c = Math.cos(a);
				if (P && !tool && !sc && (ROUND.includes(k) || cfg.rims?.[k] || cfg.vessels?.[k])) { out.push({ id: k, x: p.x, z: p.z, y0: p.y, y1: p.y + P.at(-1)[0], radiusAt: (h) => { let w = 0; for (const [y, r] of P) { w = r; if (y >= h) break; } return w; } }); continue; }
				const [a0, a1, c0, c1, h] = sc ? [b.min.x, b.max.x, b.min.y, b.max.y, b.max.z - b.min.z] : tool ? [b.min.y, b.max.y, b.min.z, b.max.z, b.max.x - b.min.x] : [b.min.z, b.max.z, b.min.x, b.max.x, b.max.y - b.min.y], u = (c0 + c1) / 2, v = (a0 + a1) / 2;
				out.push({ id: k, x: p.x + u * c + v * s, z: p.z - u * s + v * c, y0: p.y, y1: p.y + h, s, c, hx: (c1 - c0) / 2, hz: (a1 - a0) / 2, flat: tool });
			}
		}
		return out;
	} });
	// the finished bowls, and how high the food stands in them by now
	const _bb = new THREE.Box3(), BITES = STAGE && makeBites({ ids, rigs, ratObjects, parent: scene, bowls: () => Object.keys(objects).filter((k) => objects[k].type === "serving_bowl" && /^(garnished|served|half)$/.test(objStateAt(k, now))).map((k) => {
		const h = objects[k].holder; let top = h.position.y + 0.03; h.traverseVisible((x) => { if (x.name === "fill") top = _bb.setFromObject(x).max.y - 0.006; });
		return { x: h.position.x, y: h.position.y, z: h.position.z, r: cfg.rims?.[k]?.[0] || 0.06, top };
	}) }); let now = 0;
	const STAFFS = Object.keys(objects).filter((k) => objects[k].staff || /chopsticks/.test(objects[k].type));
	let ttWas = 0;
	// Rats that nobody sees move at 15 frames a second: every fourth frame, by turns, and then by all the time that has passed, so that
	// their springs and tails are where they should be. Nobody sees a rat if neither the 35 cm round it nor what it has in its paws or
	// works with is in the picture (seen(p, r): is any of that ball?): it is back at full rate before the first whisker shows.
	const BLIND = 1 / 15, waited = {}, stepOf = {};
	let turnNo = 0;
	function awake(tt, dt, seen) { // -> the rats that move in this frame, and by how much (stepOf)
		const n = Math.max(1, Math.min(8, Math.round(BLIND / Math.max(dt, 1e-3)))), busy = new Set(); turnNo++;
		const with_ = (k, id) => { if (id && !busy.has(id) && seen(objects[k].holder.position, 0.2)) busy.add(id); };
		for (const k in OBJ) { const iv = ivAt(k, tt); if (iv.mode === "at" || iv.mode === "in") continue; with_(k, iv.rat); with_(k, iv.by); with_(k, iv.fromHeld?.rat); for (const id of iv.rats || iv.helpers || []) with_(k, id); }
		for (const c of CREW) if (tt >= c.t0 - 0.3 && tt < c.t1 + 0.3 && objects[c.tool]) with_(c.tool, c.rat);
		return ids.filter((id, i) => {
			const w = (waited[id] || 0) + dt, go = busy.has(id) || (turnNo + i) % n === 0 || seen(ratObjects[id].position, 0.35);
			waited[id] = go ? 0 : w; stepOf[id] = Math.min(w, 0.1); return go;
		});
	}
	function evaluate(m, dt, secondary, warm = false, seen = null) {
		const t = recipeTime(m);
		const tt = ((t % CYCLE) + CYCLE) % CYCLE; nowT = tt; nowN++;
		let who = null; // the rats that are moved now
		if (secondary) { if (tt < ttWas - CYCLE / 2) { for (const id of ids) rigs[id].reset(); who = ids; } ttWas = tt; } // (in the dark between two rounds everybody is somewhere else at once)
		if (seen && !who) { who = awake(tt, dt, seen); for (const id of ids) if (!who.includes(id)) ratObjects[id].settled = true; } else { who = ids; for (const id of ids) { stepOf[id] = dt; waited[id] = 0; } }
		const brk = breakAt(m), dw = danceWeight(m, brk), clock = brk ? danceClockAt(m, brk) : null;
		curBreak = brk; curW = dw;
		for (const id of who) {
			const L = SEG[id];
			const i = segAt(id, tt);
			const s = L[i];
			const list = [{ name: s.clip, time: s.tau ? s.tau(tt) : tt - s.t0, weight: 1 }];
			const w = FADE > 0 && i > 0 ? smooth((tt - s.t0) / FADE) : 1;
			if (w < 1) {
				const p = L[i - 1];
				if (p.clip !== s.clip) { list[0].weight = w; list.push({ name: p.clip, time: p.tau ? p.tau(tt) : tt - p.t0, weight: 1 - w }); }
			}
			if (s.kind === "hop") { // it crouches to jump and gives way as it lands, but its chest does not go through the floor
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
		for (const l of LOOK) if (tt >= l.t0 && tt < l.t1 && rigs[l.id]) rigs[l.id].lookAt(l.at());
		for (const id in LOOK_DANCE) rigs[id]?.lookAt(LOOK_DANCE[id]);
		applyPointerLooks(tt);
		for (const id in REACT) { const rx = REACT[id]; if (rx.look && m >= rx.t0 && m - rx.t0 < rx.dur - 0.2) rigs[id]?.lookAt(typeof rx.look === "function" ? rx.look() : rx.look); }
		if (userLook && rigs[LOOK_RAT]) rigs[LOOK_RAT].lookAt(userLook);
		for (const id of who) rigs[id].poseOnly(); // (update() below starts from this pose)
		heatPot(tt);
		const crewNow = CREW.filter((c) => tt >= c.t0 - 0.3 && tt < c.t1 + 0.3);
		const inUse = Object.keys(OBJ).filter((k) => { const iv = ivAt(k, tt); return iv.mode === "held" && iv.wield; });
		const laying = Object.keys(OBJ).filter((k) => { const iv = ivAt(k, tt), o = objects[k]; if ((iv.mode !== "at" && iv.mode !== "in") || tt - iv.t0 > 0.9 || o.mouth || o.type === "egg" || !holdFrame(k).tool) return false; const was = OBJ[k][OBJ[k].indexOf(iv) - 1]; return was?.mode === "held" && !was.tip; }); // tools on their way from the paws to where they lie
		if (crewNow.length || inUse.length || laying.length) placeObjects(tt); // tools first, so partner paws can land on them
		for (const id of who) { rigs[id].setHandTarget("L", null); rigs[id].setHandTarget("R", null); rigs[id].setHandShift(null); rigs[id].setGrasp("L"); rigs[id].setGrasp("R"); }
		for (const k in OBJ) { // both paws stay where they are on the tool, wherever it goes and however it turns; from one grip to the next they slide along it
			const iv = ivAt(k, tt); if (iv.mode === "path" && iv.lift && objects[k]._last?.gL) { const o = objects[k], w = 1 - smooth(((tt - iv.t0) / iv.dur - 0.93) / 0.07); const Y = _gpa.set(0, 1, 0).applyQuaternion(o.holder.quaternion), slip = -Math.min(0.03, Math.max(0, o.holder.position.y - (iv._p0 || o.holder.position).y) * 0.55) / (Math.abs(Y.y) > 0.5 ? Y.y : 1); const over = cfg.rims?.[iv.inTo] ? objects[iv.inTo].holder.getWorldPosition(_gpb).y + cfg.rims[iv.inTo][1] + 0.014 : -Infinity; for (const hs of ["L", "R"]) { tmpA.copy(o._last["g" + hs]).applyQuaternion(o.holder.quaternion).add(o.holder.position).addScaledVector(Y, slip); if (tmpA.y < over && Math.abs(Y.y) > 0.5) tmpA.addScaledVector(Y, (over - tmpA.y) / Y.y); rigs[iv.by].setHandTarget(hs, tmpA, w, 0.85); } continue; } // (the paws go up half as far as it does, and stay above the rim it goes down into: it slides through them)
			if (iv.mode !== "held") continue; const o = objects[k], R = rigs[iv.rat]; if (holdFrame(k).tool && !o.mouth && o.type !== "egg") for (const hs of ["L", "R"]) R.setGrasp(hs, reachedFor(k, iv, tt), o.level ? null : _gpa.set(0, 1, 0).applyQuaternion(o.holder.quaternion), o.level ? 0.25 : 1);
			if (iv.tip) { if (o.track?.t === tt) R.setHandShift(rimShift(k, ratObjects[iv.rat].position, tmpA)); continue; }
			const G = o.mouth || !holdFrame(k).tool || o.type === "egg" ? null : gripsAt(k, iv, tt);
			if (G) { (o._last.g ||= new THREE.Vector3()).copy(G.L).add(G.R).multiplyScalar(0.5); o._last.gt = tt; (o._last.gL ||= new THREE.Vector3()).copy(G.L); (o._last.gR ||= new THREE.Vector3()).copy(G.R); if (G.moved || reachedFor(k, iv, tt) < 1 || o.holder.position.distanceToSquared(G.p) > 1e-7 || Math.abs(o.holder.quaternion.dot(G.q)) < 0.99999) { const w = reachedFor(k, iv, tt); for (const hs of ["L", "R"]) R.setHandTarget(hs, tmpA.copy(G[hs]).applyQuaternion(o.holder.quaternion).add(o.holder.position).setY(tmpA.y + (iv._took?.over ? 0.09 * (1 - w) : 0)), w, G.moved ? 0.6 : 0.3); } continue; }
			if (iv.wield && o.track?.t === tt) R.setHandGrip(o.track.p, o.track.q, o.holder.position, o.holder.quaternion);
		}
		for (const k of laying) { const o = objects[k], l = o._laid; if (l && o._last?.gL && tt >= l.t0 && tt < l.t1 + 0.2) for (const hs of ["L", "R"]) rigs[l.rat].setHandTarget(hs, tmpA.copy(o._last["g" + hs]).applyQuaternion(o.holder.quaternion).add(o.holder.position), 1 - smooth((tt - l.t1) / 0.2), 0.7); } // (the paws let go when it lies there, not before)
		const laidOut = Object.keys(OBJ).filter((k) => ivAt(k, tt).mode === "at" && holdFrame(k).tool && !objects[k].level);
		for (const id of who) { // its head stays out of the round things it holds or stands at (unless it eats, smells or peels)
			const r = ratObjects[id].position, s = SEG[id][segAt(id, tt)], near = [];
			if (!brk && !NOSE_IN.test(s.clip)) for (const k of FACING) {
				const h = objects[k].holder, p = h.position; if (!h.visible || Math.abs(p.x - r.x) > 0.2 || Math.abs(p.z - r.z) > 0.2 || Math.abs(p.y - r.y) > 0.14 || ivAt(k, tt).mode === "in") continue;
				const b = sizeOf(k), R = Math.min(b.max.x - b.min.x, b.max.z - b.min.z) / 2;
				if (/^egg(_shell)?$/.test(objects[k].type) && ivAt(k, tt).mode === "held") { const c = middleOf(k, objStateAt(k, tt), h, tmpA); near.push({ x: c.x, z: c.z, r: R, y0: c.y - R, y1: c.y + R }); continue; } // (it may lie on its side)
				if (objects[k].level) near.push({ x: p.x, z: p.z, r: Math.min(b.max.x - b.min.x, b.max.y - b.min.y) / 2, y0: p.y + b.min.z, y1: p.y + b.max.z }); // (laid down: its z is up)
				else near.push({ x: p.x, z: p.z, r: R, y0: p.y + b.min.y, y1: p.y + b.max.y });
			}
			for (const k of STAFFS) { // and out of the sticks that stand in a pot, or go back into it
				const h = objects[k].holder, p = h.position, iv = ivAt(k, tt); if (!h.visible || iv.mode === "held" && !(iv.t1 - tt < 0.4) || p.distanceToSquared(r) > 0.04) continue;
				const b = sizeOf(k), Y = tmpA.set(0, 1, 0).applyQuaternion(h.quaternion);
				for (let i = 0; i <= 10; i++) { const y = b.min.y + (b.max.y - b.min.y) * i / 10, c = p.y + Y.y * y; if (c > r.y + 0.05) near.push({ x: p.x + Y.x * y, z: p.z + Y.z * y, r: 0.011, y0: c - 0.014, y1: c + 0.014 }); }
			}
			rigs[id].setClear(near);
			// its tail lies beside whoever is behind it, and beside the bowls, not in them
			const beside = [];
			for (const q of ids) if (q !== id) { const o = ratObjects[q].position; if (Math.abs(o.x - r.x) > 0.34 || Math.abs(o.z - r.z) > 0.34 || Math.abs(o.y - r.y) > 0.09) continue; const a = ratObjects[q].rotation.y, up = postureOf(SEG[q][segAt(q, tt)].clip) === "reared", b = up ? -0.045 : -0.06, f = up ? 0.02 : 0.06; beside.push({ ax: o.x + Math.sin(a) * b, az: o.z + Math.cos(a) * b, dx: Math.sin(a) * (f - b), dz: Math.cos(a) * (f - b), r: 0.032 }); }
			for (const k of ROUND) { // (as wide as they are at the height of the tail)
				const h = objects[k].holder, p = h.position; if (!h.visible || Math.abs(p.x - r.x) > 0.36 || Math.abs(p.z - r.z) > 0.36 || Math.abs(p.y - r.y) > 0.09) continue; const q = h.quaternion; if (objects[k].level || 1 - 2 * (q.x * q.x + q.z * q.z) < 0.97) continue;
				const P = girthOf(k); if (P) beside.push({ ax: p.x, az: p.z, dx: 0, dz: 0, y0: p.y, prof: P });
			}
			for (const k of BLOCKS) { // what stands there with corners
				const h = objects[k].holder, p = h.position; if (!h.visible || Math.abs(p.x - r.x) > 0.3 || Math.abs(p.z - r.z) > 0.3 || Math.abs(p.y - r.y) > 0.06) continue;
				const b = sizeOf(k), X = (b.max.x - b.min.x) / 2, Z = (b.max.z - b.min.z) / 2, a = h.rotation.y, cx = (b.max.x + b.min.x) / 2, cz = (b.max.z + b.min.z) / 2, S = Math.sin(a), K = Math.cos(a);
				if (girthOf(k) && objects[k].type === "colander") beside.push({ ax: p.x, az: p.z, dx: 0, dz: 0, y0: p.y, prof: girthOf(k) }); else beside.push({ ax: p.x + cx * K + cz * S, az: p.z - cx * S + cz * K, dx: 0, dz: 0, s: S, c: K, hx: X + 0.003, hz: Z + 0.003 });
			}
			rigs[id].setOthers(beside);
			const lying = []; // knives, spoons, sticks that lie on the counter or a board: its tail goes over them
			for (const k of laidOut) {
				const h = objects[k].holder, p = h.position; if (!h.visible || Math.abs(p.x - r.x) > 0.36 || Math.abs(p.z - r.z) > 0.36 || Math.abs(p.y - r.y) > 0.06) continue;
				const b = sizeOf(k), ax = (i) => new THREE.Vector3().setComponent(i, 1).applyQuaternion(h.quaternion), Y = ax(1); if (Math.abs(Y.y) > 0.5) continue;
				const X = ax(0), Z = ax(2), hx = Math.min(0.02, (b.max.x - b.min.x) / 2), hz = Math.min(0.02, (b.max.z - b.min.z) / 2), a0 = Y.clone().multiplyScalar(b.min.y).add(p), l = b.max.y - b.min.y, up = Math.abs(X.y) * hx + Math.abs(Z.y) * hz;
				lying.push({ ax: a0.x, ay: a0.y, az: a0.z, dx: Y.x * l, dy: Y.y * l, dz: Y.z * l, w: Math.hypot(X.x, X.z) * hx + Math.hypot(Z.x, Z.z) * hz, h: Math.min(up, 0.012) });
			}
			for (const o of ids) { // of two tails that meet, the later one lies over the other
				if (o === id) break; const q = ratObjects[o].position; if (Math.abs(q.y - r.y) > 0.03 || Math.hypot(q.x - r.x, q.z - r.z) > 0.36) continue;
				const T = rigs[o].tailLine(); for (let i = 1; i < T.length; i++) { const a = T[i - 1], b = T[i]; if (Math.abs(a.y - r.y) < 0.02 && Math.abs(b.y - r.y) < 0.02) lying.push({ ax: a.x, ay: a.y, az: a.z, dx: b.x - a.x, dy: b.y - a.y, dz: b.z - a.z, w: 0.001, h: 0.004 * (1 - i / T.length) + 0.0012 }); }
			}
			rigs[id].setLying(lying);
			const stay = curBreak ? null : TAILS?.at(id, tt); // where it stays, there is a lane for its tail
			if (stay) { const a = ratObjects[id].rotation.y - stay.yaw; rigs[id].setTailWay(stay.line, Math.max(0, 1 - Math.hypot(r.x - stay.p.x, r.z - stay.p.z) / 0.035) * Math.max(0, 1 - Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) / 0.45), tt); } else rigs[id].setTailWay(null);
		}
		const aim = {}, paw = (id, hs, p, w, lean = true) => { if (w < 1e-3) return; const a = (aim[id + hs] ||= { id, hs, p: new THREE.Vector3(), w: 0, lean: 0 }); if (w >= a.w) a.lean = lean; a.p.addScaledVector(p, w); a.w += w; }; // (from one thing to the next: both count, by their weight)
		for (const c of crewNow) {
			const o = objects[c.tool], rig = rigs[c.rat];
			if (!o || !rig) continue;
			if (c.sides) { // both paws on whatever it holds, also while it is lifted, handed over and set down: on the rim nearest to the rat
				const H = holdFrame(c.tool), r = ratObjects[c.rat], bx = sizeOf(c.tool), w2 = Math.min(smooth((tt - (c.t0 - 0.3)) / 0.25), 1 - smooth((tt - c.t1) / 0.25)), hp = o.holder.position;
				if (H.tool && (ivAt(c.tool, tt).mode === "held" && ivAt(c.tool, tt).rat === c.rat || ivAt(c.tool, tt).lift && ivAt(c.tool, tt).mode === "path")) continue; if (H.tool) { for (const [hs, sg] of [["L", 1], ["R", -1]]) paw(c.rat, hs, tmpA.set(0.006 * sg, 0.004 * sg, 0).applyAxisAngle(_up, r.rotation.y).add(hp), w2); continue; }
				const an = Math.atan2(r.position.x - hp.x, r.position.z - hp.z), ball = o.type === "tomato", ph = ball ? 1.14 : Math.asin(Math.min(0.85, 0.023 / H.r)) /* (a ball: round its sides) */, y = hp.y + bx.min.y + (H.rim ? H.h - 0.004 : H.h * (ball ? 0.4 : 0.5)), R = H.r * (H.rim ? 0.97 : ball ? 1.02 /* (hugged round its sides, a little below the middle) */ : o.type === "egg" ? 0.72 : o.type === "scallion" ? 0.8 : 0.95);
				if (o.type === "noodles") { // a bundle across its paws: they are under it, on the rat's side
					middleOf(c.tool, objStateAt(c.tool, tt), o.holder, tmpB); for (const [hs, sg] of [["L", 1], ["R", -1]]) paw(c.rat, hs, tmpA.set(0.017 * sg, -0.009, -0.011).applyAxisAngle(_up, r.rotation.y).add(tmpB), w2 * (ivAt(c.tool, tt).mode === "path" ? 0 : 1)); continue;
				}
				if (H.rim && girthOf(c.tool) && crewNow.some((q) => q !== c && q.sides && q.tool === c.tool)) { o.holder.updateMatrixWorld(true); const up = Math.min(0.1, Math.max(0.03, y - r.position.y)); const lat = (r.position.x - hp.x) * Math.cos(r.rotation.y) - (r.position.z - hp.z) * Math.sin(r.rotation.y); for (const [hs, sg] of [["L", 1], ["R", -1]]) paw(c.rat, hs, onShell(c.tool, o.holder, r, sg, up, tmpA, 0, lat * sg > 0.01), w2, 0.5); continue; }
				for (const [hs, sg] of [["L", -1], ["R", 1]]) paw(c.rat, hs, tmpA.set(hp.x + Math.sin(an + sg * ph) * R, y, hp.z + Math.cos(an + sg * ph) * R), w2, H.rim ? 0.3 + 0.75 * smooth((r.position.y + 0.05 - y) / 0.05) : true); // (bent further over a bowl, its head would be in it)
				continue;
			}
			const w = Math.min(smooth((tt - (c.t0 - 0.3)) / 0.3), 1 - smooth((tt - c.t1) / 0.3)) * (1 - (o.glide?.left || 0)); // a tool still on its way is not reached for
			if (ivAt(c.tool, tt).tip) { o.holder.updateMatrixWorld(true); for (const [hs, sg] of [["L", 1], ["R", -1]]) paw(c.rat, hs, onShell(c.tool, o.holder, ratObjects[c.rat], sg, 0.085, tmpA, 0.005), w, 0.5); continue; }
			if (c.paws) { paw(c.rat, "L", tmpA.copy(c.paws[0]).applyMatrix4(o.holder.matrixWorld), w); paw(c.rat, "R", tmpA.copy(c.paws[1]).applyMatrix4(o.holder.matrixWorld), w); continue; }
			if (o.type === "egg") { // its own side of the egg, however the egg is turned
				const r = ratObjects[c.rat].position; middleOf(c.tool, objStateAt(c.tool, tt), o.holder, tmpB);
				for (const [hs, sg] of [["L", 1], ["R", -1]]) paw(c.rat, hs, onEgg(ratObjects[c.rat], sg, tmpB, -0.006, tmpA), w, 0.85); continue;
			}
			const g = gripLocal(o.type, c.grip, o);
			if (c.rim) { // the paw next to the tool takes it, the other one rests on the rim of what they work in
				const r = ratObjects[c.rat], h = objects[c.rim.on].holder, [R, H] = cfg.rims[c.rim.on]; (c.rim.grip ? tmpA.fromArray(c.rim.grip) : tmpA.copy(g)).applyMatrix4(o.holder.matrixWorld);
				const near = (tmpA.x - r.position.x) * Math.cos(r.rotation.y) - (tmpA.z - r.position.z) * Math.sin(r.rotation.y) > 0 ? "L" : "R"; paw(c.rat, near, tmpA, w);
				h.updateMatrixWorld(true); const an = Math.atan2(r.position.x - h.position.x, r.position.z - h.position.z) + (near === "L" ? 1 : -1) * Math.asin(0.02 / R);
				paw(c.rat, near === "L" ? "R" : "L", tmpA.set(h.position.x + Math.sin(an) * R, h.position.y + H, h.position.z + Math.cos(an) * R), w); continue;
			}
			for (const [hs, dx] of [["L", -0.007], ["R", 0.007]]) paw(c.rat, hs, tmpA.set(g.x + dx, g.y, g.z).applyMatrix4(o.holder.matrixWorld), w); // both paws together
		}
		for (const k in OBJ) { // whoever stands below when two carry a big bowl past puts its paws up under it, as long as it is in reach
			const iv = ivAt(k, tt), o = objects[k]; if (!iv?.helpers || !o) continue; if (!crewNow.length && !inUse.length) placeObjects(tt); o.holder.updateMatrixWorld(true);
			for (const id of iv.helpers) {
				const r = ratObjects[id], sg0 = SEG[id][segAt(id, tt)]; if (!/^(reared_idle|sniff_air|carry_pair)$/.test(sg0.clip)) continue;
				for (const [hs, sg] of [["L", 1], ["R", -1]]) { const p = onShell(k, o.holder, r, sg, o.holder.position.y - r.position.y + 0.012, tmpA, 0.003), d = tmpB.set(0.017 * sg, 0.09, 0.012).applyAxisAngle(_up, r.rotation.y).add(r.position).distanceTo(p); paw(id, hs, p, smooth((0.062 - d) / 0.016), 0.4); }
			}
		}
		for (const k of inUse) if (objects[k].type === "egg") { // whoever cracks it has its paws on its own side, too
			const id = ivAt(k, tt).rat; middleOf(k, objStateAt(k, tt), objects[k].holder, tmpB); const w = smooth((tt - SEG[id][segAt(id, tt)].t0) / 0.3);
			for (const [hs, sg] of [["L", 1], ["R", -1]]) paw(id, hs, onEgg(ratObjects[id], sg, tmpB, -0.012, tmpA), w, 0.6 + 0.3 * (1 - smooth((tt - SEG[id][segAt(id, tt)].t0 - 0.3) / 0.35))); // (from below: its elbows are down there)
		}
		for (const k of inUse) { // whoever tips a vessel keeps both paws on the rim, wherever that goes
			const iv = ivAt(k, tt); if (!iv.tip) continue; const id = iv.rat, h = objects[k].holder, w = Math.min(smooth((tt - iv.t0) / 0.25), 1 - smooth((tt - iv.t1 + 0.25) / 0.25));
			h.updateMatrixWorld(true); for (const [hs, sg] of [["L", 1], ["R", -1]]) paw(id, hs, onShell(k, h, ratObjects[id], sg, 0.085, tmpA, 0.005), w, 0.5);
		}
		now = tt; if (BITES && !curBreak) for (const id of ids) BITES.reach(id, SEG[id][segAt(id, tt)], tt, paw);
		for (const k in aim) { const a = aim[k]; rigs[a.id].setHandTarget(a.hs, a.p.divideScalar(a.w), Math.min(1, a.w), a.lean); }
		if (secondary && !opts.noSecondary) for (const id of who) rigs[id].update(stepOf[id], stepOf[id] > dt * 1.5);
		placeObjects(tt);
		if (BITES) { if (curBreak) BITES.clear(); else BITES.show(); }
		noteEffects(tt, dt);
		if (DRIVES.length) applyDrives(tt);
		if (ropes.length) updateRopes(tt);
		nowT = NaN;
	}
	// ---------- environment drives + ropes ----------
	// a thing in both paws (stage script): in its hold frame; rises from where it lay, sinks to where it is put
	function holdPose(k, iv, t, pos, quat) {
		const H = holdFrame(k), r = ratObjects[iv.rat], b = sizeOf(k), up = iv.lift, dn = iv.lower;
		pos.copy(iv.off || _z0).setY(0); if (!iv.off) pos.z = H.z - (objects[k].level ? 0.012 : 0);
		pos.applyAxisAngle(_up, r.rotation.y).add(r.position);
		let y = r.position.y + H.y;
		if (iv.rest) y = THREE.MathUtils.lerp(r.position.y + 0.012, y, smooth((pos.x - iv.rest[0]) / (iv.rest[1] - iv.rest[0]))); // no higher than it has to be to come up there
		if (up && t < up[1]) y = THREE.MathUtils.lerp(up[2], y, smooth((t - up[0]) / (up[1] - up[0])));
		if (dn && t > dn[0]) y = THREE.MathUtils.lerp(y, dn[2], smooth((t - dn[0]) / (dn[1] - dn[0])));
		pos.y = y - (H.tool ? -0.008 : b.isEmpty() ? 0 : b.min.y);
		if (iv.rest && !(up && t < up[1]) && !(dn && t > dn[0])) { const [x0, x1, z0, z1] = iv.rest; pos.y = THREE.MathUtils.lerp(pos.y, r.position.y - b.min.y + 0.0008, smooth(Math.min(pos.x - x0, x1 - pos.x) / 0.04) * smooth(Math.min(pos.z - z0, z1 - pos.z) / 0.026)); } // it stands on the floor they walk on and is slid along, wherever that is under it
		iv._sy = pos.y;
		if (objects[k].staff && iv._on === undefined) { const v = OBJ[k][OBJ[k].indexOf(iv) - 1]; iv._on = v?.mode === "held" && v.rat === iv.rat && !v.wield; } // (it had it already)
		if (objects[k].staff) { // too long and heavy to hang in two paws: it stands on its lower end at their feet, and is lifted a little for each walk
			const L = SEG[iv.rat], i = segAt(iv.rat, t), g = L[i], go = (s) => s && (s.kind === "walk" || s.kind === "hop") ? 1 : 0, foot = ground(pos.x, pos.z, r.position.y + 0.02); let here = Math.abs(foot - r.position.y) < 0.02 ? foot : r.position.y;
			const fx = Math.sin(r.rotation.y), fz = Math.cos(r.rotation.y); for (let i = 0; i < 6; i++) { const e = ground(pos.x + fx * 0.006 * i, pos.z + fz * 0.006 * i, r.position.y + 0.09); if (e > here + 0.02 && e < r.position.y + 0.09) { here = THREE.MathUtils.lerp(here, e, smooth(1.2 - i / 5)); break; } } // (up to the edge of a crate: its lower end goes over it, not into it)
			const w = go(g) * (go(L[i - 1]) ? 1 : smooth((t - g.t0) / 0.2)) * (go(L[i + 1]) ? 1 : smooth((g.t1 - t) / 0.2)), stand = here + (Math.cos(objects[k].tilt ?? 0.2) < 0 ? b.max.y * -Math.cos(objects[k].tilt) : -b.min.y) + 0.0015 + 0.014 * w, u = Math.min(up ? smooth((t - up[1]) / 0.35) : iv.t0 > 0 && !iv._on ? smooth((t - iv.t0) / 0.35) : 1, dn && dn[2] < r.position.y + 0.03 ? 1 - smooth((t - dn[0] + 0.35) / 0.35) : 1);
			pos.y = THREE.MathUtils.lerp(pos.y, stand, u);
		}
		if (objects[k].type === "noodles" && iv._half === undefined) { // a bundle is the same either way round: whoever is given it does not turn it end for end
			const v = OBJ[k][OBJ[k].indexOf(iv) - 1], yaw = (id, x) => ratPose(SEG[id][segAt(id, x)], x).yaw; iv._half = v?.mode === "held" && v.rat !== iv.rat && Math.cos(yaw(iv.rat, iv.t0) - yaw(v.rat, iv.t0) - (v._half || 0)) < 0 ? Math.PI : 0;
		}
		quat.setFromAxisAngle(_up, r.rotation.y + (iv._half || 0));
		if (H.tool) quat.multiply(objects[k].level ? layFlat(objects[k]) : objects[k].tilt != null ? _tilt.setFromEuler(_te.set(objects[k].tilt, Math.PI, 0, "XYZ")) : TOOL_UP); // `level`: it is not stood on end (a heap of cut leaves)
	}
	const _tilt = new THREE.Quaternion(), _te = new THREE.Euler(), _z0 = new THREE.Vector3(), TOOL_UP = new THREE.Quaternion().setFromEuler(new THREE.Euler(0.2, Math.PI, 0, "XYZ")); // its head up and a little forward, what it scoops with turned away from the face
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
	// a long tool is raised from where it lies, and laid down, by whoever holds it, all the while it bends and comes up again (not in the wink of an eye)
	const _lp = new THREE.Vector3(), _lg = new THREE.Vector3(), _lq = new THREE.Quaternion(), _v3lay = new THREE.Vector3();
	const _lsa = new THREE.Vector3(), _lsb = new THREE.Vector3(), _lsc = new THREE.Vector3(), _lsd = new THREE.Vector3();
	const laysBy = (k) => objects[k].staff || (!!holdFrame(k).tool && !objects[k].level && !objects[k].mouth && objects[k].type !== "scallion");
	function layBy(k, iv, t, h) {
		const L = OBJ[k], i = L.indexOf(iv), o = objects[k], up = iv.lift && L[i - 1]?.mode === "at" && L[i - 1], dn = iv.lower && L[i + 1]?.mode === "at" && L[i + 1];
		const lie = (v, u, q) => { // (q: it is flat before it is down, and still flat when it comes up: upright, it would stand in the way of the head that bows over it)
			restPick(k, v); _lp.copy(v.p); _lp.y += (o.restLift ?? 0.0006) - (v._restSeat || 0); layOn(_lq.setFromAxisAngle(_up, v._restYaw), k);
			const r = ratObjects[iv.rat].position, d = _lsd.set(0, 1, 0).applyQuaternion(_lq), side = v.p.z < -0.45 ? Math.sign(d.z * (r.x - v.p.x) - d.x * (r.z - v.p.z)) || 1 : 0; // (at the back wall its far end comes round on the rat's side, clear of the wall and the shelf)
			const g = _lg.copy(iv._lg || _z0); _lp.add(_v3lay.copy(g).applyQuaternion(_lq)); h.position.add(_v3lay.copy(g).applyQuaternion(h.quaternion)).lerp(_lp, u); h.quaternion.slerp(_lq, q); // it turns about the paws that have it
			if (side && q > 0 && q < 1) { // which way its far end points on the way: from where it lies round to whoever has it, and up; never over towards the wall
				const a = _lsa.set(0, 1, 0).applyQuaternion(h.quaternion), e = (Math.PI / 2) * (1 - q), w = smooth((1 - q) / 0.15) * smooth(q / 0.15), y = _lsc.set(r.x - v.p.x, 0, r.z - v.p.z).normalize(), k = 0.52 * Math.sin(Math.PI * Math.min(1, q + 0.15));
				_lsb.set(_lsd.x, 0, _lsd.z).normalize().multiplyScalar(1 - k).addScaledVector(y, k).normalize().multiplyScalar(Math.cos(e)).setY(Math.sin(e));
				_lsc.copy(a).lerp(_lsb, w).normalize(); h.quaternion.premultiply(_lq.setFromUnitVectors(a, _lsc));
			} h.position.sub(_v3lay.copy(g).applyQuaternion(h.quaternion)); };
		if (!iv._lg) { const a = (up && t < iv.lift[1]) || (dn && t > iv.lower[0]); if (a) { const G = holdGrip(k, iv, up && t < iv.lift[1] ? iv.lift[0] : iv.lower[1]); iv._lg = G.L.add(G.R).multiplyScalar(0.5); holdPose(k, iv, t, h.position, h.quaternion); } }
		if (up && t < iv.lift[1]) { const x = (t - iv.lift[0]) / (iv.lift[1] - iv.lift[0]), w = (t - iv.lift[0]) / ((iv.lift[3] ?? iv.lift[1]) - iv.lift[0]); const high = iv.lift[2] > ratObjects[iv.rat].position.y + 0.03; lie(up, 1 - smooth(high ? w / 0.6 : (w - 0.15) / 0.85), 1 - smooth(high ? (x - 0.55) / 0.45 : (x - 0.35) / 0.65)); } // (off a crate: away from its edge first, then on end)
		if (dn && t > iv.lower[0]) { const x = (t - iv.lower[0]) / (iv.lower[1] - iv.lower[0]); const high = iv.lower[2] > ratObjects[iv.rat].position.y + 0.03; lie(dn, smooth(high ? (x - 0.4) / 0.6 : x), smooth(x / (high ? 0.45 : 0.65))); }
	}
	// where both paws are on a tool (in its own frame) at a time, and the pose p, q the tool has when they are just as the clip has them
	const _gpp = new THREE.Vector3(), _gqq = new THREE.Quaternion(), clipGrip = (id, seg, t) => { const T = STAGE?.tracks[id + ":" + seg.clip]; if (!T) return null; const f = Math.max(0, Math.min(T.length - 1.001, (seg.tau ? seg.tau(t) : t - seg.t0) % ((T.length - 1) / 30) * 30)), i = Math.floor(f); return { held: T[i].held || T[i + 1].held, L: T[i].L.clone().lerp(T[i + 1].L, f - i), R: T[i].R.clone().lerp(T[i + 1].R, f - i) }; };
	function holdGrip(k, iv, t) { // (a staff is held where the paws are, wherever that is along it)
		holdPose(k, iv, t, _gpp, _gqq); const Y = _gpa.set(0, 1, 0).applyQuaternion(_gqq), R = objects[k]._rim, staff = objects[k].staff ? iv._sy - _gpp.y - (R && t - R.t >= 0 && t - R.t < 0.12 ? R.y : 0) : 0, yaw = ratObjects[iv.rat].rotation.y; Y.multiplyScalar(Math.abs(Y.y) > 0.3 ? staff / Y.y : 0); _gqq.invert();
		const at = (sg) => (objects[k].level ? new THREE.Vector3(0.008 * sg, -0.0095, 0.0032) : new THREE.Vector3(0.006 * sg, 0.004 * sg * (staff ? 2 : 1), 0)).applyAxisAngle(_up, yaw).add(Y).applyQuaternion(_gqq); return { L: at(1), R: at(-1) };
	}
	function gripsAt(k, iv, t) {
		const L = SEG[iv.rat], si = segAt(iv.rat, t), mine = (v) => v && v.mode === "held" && v.rat === iv.rat, was = OBJ[k][OBJ[k].indexOf(iv) - 1];
		let G, from = null, u = 1;
		if (!iv.wield) { G = holdGrip(k, iv, t); G.moved = true; if (mine(was) && was.wield) { u = smooth((t - iv.t0) / 0.35); if (u < 1) from = clipGrip(iv.rat, L[segAt(iv.rat, iv.t0 - 1e-3)], iv.t0 - 1e-3); } }
		else {
			G = clipGrip(iv.rat, L[si], t); if (!G) return null; if (objects[k].spread) { G.L.y += objects[k].spread * 0.8; G.R.y -= objects[k].spread * 0.2; } // (one paw before the other, as on a shovel)
			const s0 = L[si].t0, turn = si > 0 && s0 > iv.t0 + 1e-3; u = smooth((t - Math.max(iv.t0, s0)) / 0.35);
			if (u < 1) from = turn ? clipGrip(iv.rat, L[si - 1], s0 - 1e-3) : mine(was) ? was.wield ? clipGrip(iv.rat, L[segAt(iv.rat, iv.t0 - 1e-3)], iv.t0 - 1e-3) : holdGrip(k, was, t) : null;
			G.moved = !!from || !!G.held || !!objects[k].spread;
		}
		if (from) { G.L.lerp(from.L, 1 - u); G.R.lerp(from.R, 1 - u); }
		const P = objects[k]._pass; if (P?.take) { const d = _gpb.copy(G.L).add(G.R).multiplyScalar(-0.5).add(P.grip).multiplyScalar(1 - P.u); G.L.add(d); G.R.add(d); G.moved = true; } // (taken hold of where it is nearest)
		G.p = objects[k].track?.p || _z0; G.q = objects[k].track?.q || objects[k].holder.quaternion; if (iv.wield && objects[k].track?.t !== t) G.moved = true;
		return G;
	}
	function layYaw(k, iv) { // a round thing is not turned while it is put down: it lies the way it was held (until it is cut, which nobody can tell)
		if (iv._turn == null) { const was = OBJ[k][OBJ[k].indexOf(iv) - 1]; iv._turn = iv.yaw || 0; if (was?.mode === "held") { holdPose(k, was, iv.t0 - 1e-3, _gpp, _gqq); const z = _gpa.set(0, 0, 1).applyQuaternion(_gqq); if (Math.hypot(z.x, z.z) > 0.5) iv._turn = Math.atan2(z.x, z.z); } }
		return iv._turn;
	}
	const frameOf = (iv, m) => { const x = iv.mode === "held" ? ratObjects[iv.rat] : iv.mode === "in" ? objects[iv.in]?.holder : null; if (!x) return m.identity(); if (iv.mode === "held") return m.compose(x.position, x.quaternion, ONE3); x.updateMatrixWorld(true); return m.copy(x.matrixWorld); };
	const REACH = 0.28, _gpa = new THREE.Vector3(), _gpb = new THREE.Vector3(), gripTo = (k, iv, t) => (iv.wield ? clipGrip(iv.rat, SEG[iv.rat][segAt(iv.rat, t)], t) : holdGrip(k, iv, t));
	// paws first, then the thing: whoever takes a tool from where it lies reaches for it, and it stays there until they have it (0..1)
	function reachedFor(k, iv, t) {
		if (!iv._took) { const L = OBJ[k]; let i = L.indexOf(iv); while (L[i - 1]?.mode === "held" && L[i - 1].rat === iv.rat) i--; iv._took = L[i].lift || i === 0 || L[i - 1].mode === "held" ? { t: -9 } : { t: L[i].t0, over: L[i - 1].mode === "in" && !!cfg.rims?.[L[i - 1].in] }; }
		return smooth((t - iv._took.t) / (REACH * 0.9));
	}
	function passOn(o, iv, t, seen, h) { // (_pass.base: the height of what it lay on, or is laid on)
		const L = (o._last ||= { iv: null, t: NaN, seen: false, p: new THREE.Vector3(), q: new THREE.Quaternion() }), next = t >= L.t && t - L.t < 0.12;
		if (iv.apart && L.iv !== iv && next && seen) { const w = objects[iv.apart]._last; L.p.copy(w.p); L.q.copy(w.q); L.seen = true; } // (half of something begins where the whole was)
		const tool = iv.mode === "held" && !o.mouth && o.type !== "egg" && holdFrame(o.id).tool;
		if (!next) o._pass = null;
		else if (L.iv !== iv) {
			const old = o._pass; o._pass = null;
			const laid = laysBy(o.id) && ((iv.lift && L.iv?.mode === "at") || (iv.mode === "at" && L.iv?.lower)); // (it is where it was already)
			if (seen && L.seen && !laid && h.position.distanceTo(L.p) < (tool || (L.iv?.mode === "held" && holdFrame(o.id).tool) ? 2.5 : 1) * PASS_MAX) {
				_hoa.compose(L.p, L.q, ONE3).premultiply(frameOf(iv, _hob).invert());
				const same = L.iv?.mode === "held" && L.iv.rat === iv.rat, low = iv.wield && L.iv?.mode === "at" && o.type === "egg";
				o._pass = { m: _hoa.clone(), base: L.iv?.mode === "at" ? L.iv.p.y : iv.mode === "at" ? iv.p.y : null, flip: iv.mode === "held" && L.iv?.rat === iv.rat && !iv.wield !== !L.iv.wield && holdFrame(o.id).tool ? 0.038 * Math.max(0, Math.min(1, L.q.angleTo(h.quaternion) - 1.4)) : 0,
					from: low ? L.t + 0.25 : tool && !same && L.iv?.mode !== "held" && !iv.lift ? L.t + REACH : Math.max(L.t, old && same ? old.from : 0), u: 0, dur: low ? 0.4 : iv.apart ? 0.34 : tool ? 0.36 + 0.14 * Math.min(1, L.q.angleTo(h.quaternion)) : iv.wield && L.iv?.mode === "in" ? 0.5 : PASS, grip: null };
				if (L.iv?.mode === "held" && iv.mode !== "held" && holdFrame(o.id).tool) { o._pass.dur = PASS + 0.3 * Math.min(1, L.q.angleTo(h.quaternion)); o._laid = { rat: L.iv.rat, t0: iv.t0, t1: o._pass.from + o._pass.dur }; }
				if (tool) { const g = same ? L.iv.wield ? clipGrip(iv.rat, SEG[iv.rat][segAt(iv.rat, iv.t0 - 1e-3)], iv.t0 - 1e-3) : holdGrip(o.id, L.iv, t) : gripTo(o.id, iv, t); if (g) o._pass.grip = same && L.gt === L.t ? L.g.clone() : g.L.clone().add(g.R).multiplyScalar(0.5); // (just where the paws have it)
					if (g && !same && L.iv?.mode !== "held" && !iv.lift) { const r = ratObjects[iv.rat], b = sizeOf(o.id), Y = _gpa.set(0, 1, 0).applyQuaternion(L.q), C = _gpb.set(0, 0.07, 0.03).applyAxisAngle(_up, r.rotation.y).add(r.position).sub(L.p), rim = L.iv?.mode === "in" && cfg.rims?.[L.iv.in], over = rim && Math.abs(Y.y) > 0.3 ? (objects[L.iv.in].holder.position.y + rim[1] + 0.014 - L.p.y) / Y.y : null, most = /chopsticks/.test(o.type) ? 0.12 : 0.02; let at = C.dot(Y); if (over != null) at = Y.y > 0 ? Math.max(at, over) : Math.min(at, over); /* (above the rim of what it stands in) */ o._pass.grip.y += Math.max(-most, Math.min(most, Math.max(b.min.y + 0.02, Math.min(b.max.y - 0.02, at)) - o._pass.grip.y)); o._pass.take = true; } }
			}
		}
		if (o._pass) {
			const P = o._pass, u = (P.u = smooth((t - P.from) / P.dur));
			if (u >= 1) o._pass = null;
			else {
				_hoa.multiplyMatrices(frameOf(iv, _hob), P.m).decompose(_hop, _hoq, _hos); const to = P.grip && gripTo(o.id, iv, t), G = to && gripsAt(o.id, iv, t), yaw = iv.mode === "held" ? ratObjects[iv.rat].rotation.y : 0;
				if (G) { // it turns about the paws that hold it, not about its own end: they go straight from where they had it to where they will
					const a = _gpa.copy(P.grip).applyQuaternion(_hoq).add(_hop), b = _gpb.copy(to.L).add(to.R).multiplyScalar(0.5).applyQuaternion(h.quaternion).add(h.position); a.lerp(b, u);
					if (P.flip > 0.005) endOver(h.quaternion, _hoq, u, yaw); else h.quaternion.slerp(_hoq, 1 - u);
					h.position.copy(a).sub(_gpb.copy(G.L).add(G.R).multiplyScalar(0.5).applyQuaternion(h.quaternion));
				} else { h.position.lerp(_hop, 1 - u); if (P.flip > 0.005) endOver(h.quaternion, _hoq, u, yaw); else h.quaternion.slerp(_hoq, 1 - u); }
				if (P.flip) { const w = P.flip * Math.sin(Math.PI * u); h.position.x += Math.sin(yaw) * w; h.position.z += Math.cos(yaw) * w; }
			}
		} // (flip: a long thing turned end over end goes round in front of the belly, at arm's length)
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
		const nose = QUAD && (o.mouth || (postureOf(seg.clip) === "fours" && seg.clip !== "settle")) ? rig.bone("nose") || rig.bone("head") : null;
		if (nose && !own) { // on all fours a rat carries small things in its mouth
			nose.getWorldPosition(pos);
			pos.y -= 0.006 * ratObjects[iv.rat].scale.y;
			quat.setFromAxisAngle(_up, ratObjects[iv.rat].rotation.y);
			if (PROP_AXES[o.type]) quat.multiply(MOUTH_ACROSS); else quat.multiply(_g0.setFromAxisAngle(_up, Math.PI / 2));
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
	// snout; a dish held up in both paws went 28 mm into the chin.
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
			const o = objects[id], before = measured;
			const st = objStateAt(id, t);
			if (!o.adopted) for (const v of Object.values(o.states)) v.visible = false;
			const vis = visualFor(o, st);
			vis.visible = st !== "gone";
			const fl = FILLS[id];
			if (fl) { // level = the latest fill animation started (held at its end value)
				let v = fl.first ??= fl.reduce((a, b) => (b.t0 < a.t0 ? b : a)).from; // (before the first of them: as full as that one starts, also in the next round)
				for (const f of fl) if (t >= f.t0) v = f.from + (f.to - f.from) * smooth((t - f.t0) / (f.t1 - f.t0));
				setLevel(o.adopted || vis, v);
				o._level = v;
			}
			const L = OBJ[id], iv = ivAt(id, t);
			const h = o.holder;
			let how = null; // held: in the mouth, between the paws, by the clip's own tool frame
			if (iv.mode !== "held" && o.partNodes) for (const pn of Object.values(o.partNodes)) pn.visible = false;
			if (iv.mode === "at") {
				h.position.copy(iv.p);
				if (PROP_AXES[o.type] && !o.restUpright) { // a tool at rest lies on its side, tip along the place yaw...
					restPick(id, iv);
					layOn(h.quaternion.setFromAxisAngle(_up, iv._restYaw), id); h.position.y += (o.restLift ?? 0.0006) - (iv._restSeat || 0); // lowest point on the support
				}
				else {
					h.rotation.set(0, o.type === "tomato" && /^(whole|peeled|_)$/.test(st || "_") ? layYaw(id, iv) : iv.yaw || 0, 0);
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
				if (!iv.wield && !o.mouth) { how = "hold"; holdPose(id, iv, t, h.position, h.quaternion); if (laysBy(id)) layBy(id, iv, t, h); h.scale.set(1, 1, 1); applyParts(o, iv, L[si], t); }
				else {
				const hm = (how = heldPose(o, iv, L[si], t, h.position, h.quaternion));
				// crossfading into/out of a clip with its own tool frame: blend the held transform too
				const w = FADE > 0 && si > 0 ? smooth((t - L[si].t0) / FADE) : 1;
				if (hm === "own") { // along the clip's own track, not on the wrist: that one is between two poses in a crossfade, or drawn to the tool itself
					if (trackAt(iv.rat, L[si], t, _tp, _tq)) { h.position.copy(_tp); h.quaternion.copy(_tq); if (w < 1 && L[si].t0 > iv.t0 + 1e-6 && trackAt(iv.rat, L[si - 1], t, _hp, _hq)) { h.position.lerp(_hp, 1 - w); h.quaternion.slerp(_hq, 1 - w); } o.track ||= { p: new THREE.Vector3(), q: new THREE.Quaternion() }; o.track.t = t; o.track.p.copy(h.position); o.track.q.copy(h.quaternion); }
				}
				if (iv.tip) { tipOver(id, iv.tip, h); if (iv.onto) restIn(id, iv.onto, h, Math.min(smooth((t - iv.t0) / 0.7), 1 - smooth((t - iv.t1 + 0.7) / 0.7)), iv.t0); }
				h.scale.set(1, 1, 1);
				if (cfg.heldBodyClear !== false && (hm === "mouth" || hm === "both")) heldBodyClear(o, h, iv.rat, hm === "mouth" ? 0.005 : 0, vis, hm);
				// §24c held clearance: carried along (walk/hop/idle beats), a held thing never dips into the surface under
				// it (the spider's basket dragged 20-35 mm through the counter and the range ledge); authored tool clips
				// (scoop, dip, cut) keep their own frames
				const sg = L[si], half = meta[sg.clip]?.parts;
				if (iv.wield && half?.split != null && half.lead?.place && (sg.tau ? sg.tau(t) : t - sg.t0) >= half.split) { h.position.add(tmpA.fromArray(half.lead.place).applyQuaternion(h.quaternion)); toPaws(id, st, iv.rat, h, ((sg.tau ? sg.tau(t) : t - sg.t0) - half.split) / 0.25); }
				// parts (meta extras.parts): e.g. the egg's bottom shell rides prop.L between 'split' and 'nest'
				applyParts(o, iv, L[si], t);
				}
			} else if (iv.mode === "frames") { // a part riding the lead's per-frame track (lead root space)
				const fr = meta[iv.seg.clip].parts[iv.key].frames;
				const f = Math.max(0, Math.min(fr.length - 1, Math.round((iv.seg.tau ? iv.seg.tau(t) : t - iv.seg.t0) * 30)));
				_pm.copy(ratObjects[iv.rat].matrixWorld).multiply(toolTuple(fr[f]));
				_pm.decompose(h.position, h.quaternion, h.scale);
				const pl = meta[iv.seg.clip].parts[iv.key].place; if (pl) h.position.add(tmpA.fromArray(pl).applyQuaternion(h.quaternion)); // (each half of an egg lies to its own side of the middle)
				h.scale.set(1, 1, 1);
				if (iv.to) toPaws(id, st, iv.to, h, (t - iv.t0) / 0.25);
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
				if (iv.over) placeOne(iv.over.v), overLip(iv, (t - iv.t0) / iv.dur, p1, h.position);
				else if (iv.lift) { // put there, not let go: straight up over what stands round it, across, and down
					if (o._last && o._last.iv !== iv && o._last.iv?.mode === "held" && t - o._last.t < 0.12) { iv._p0 = o._last.p.clone(); iv._q0 = o._last.q.clone(); } p0 = iv._p0 || p0; // (from where it is, not from the paws: a staff is long)
					const v = (t - iv.t0) / iv.dur, top = Math.max(p0.y, p1.y) + iv.lift; h.position.copy(p0).lerp(p1, smooth((v - 0.3) / 0.4)); h.position.y = v < 0.55 ? THREE.MathUtils.lerp(p0.y, top, smooth(v / 0.4)) : THREE.MathUtils.lerp(top, p1.y, smooth((v - 0.6) / 0.28));
					if (iv._q0 && iv.rot) h.quaternion.copy(iv._q0).slerp(_lq.copy(objects[iv.inTo].holder.getWorldQuaternion(_hoq)).multiply(iv.rot), smooth((v - 0.3) / 0.5));
				} else { h.position.copy(p0).lerp(p1, u); h.position.y += Math.sin(Math.PI * u) * (iv.arc ?? 0.03); }
			}
			if (!curBreak) passOn(o, iv, t, vis.visible, h);
			if (o.level) { const up = L.find((x) => x.mode === "held"), u = up ? smooth((t - up.t0) / 0.35) : 0; h.scale.set(1 - 0.5 * u, 1 - 0.5 * u, 1 - 0.05 * u); } // loose leaves, spread out on the board: taken up they are a handful
			if (cfg.rims?.[id] && o.adopted && id === "egg_bowl") levelIt(o, h);
			if (!curBreak && cfg.rims && holdFrame(id).tool && (o._pass || iv.mode === "held" || iv.mode === "path")) h.position.y += rimUp(o, id, t, h, iv);
			if (!curBreak && iv.wield && o.type === "egg" && cfg.rims) offRim(o, id, t, h);
			if (!curBreak && iv.mode === "path" && !holdFrame(id).tool && vis.visible && st !== "gone") { const b4 = OBJ[id][OBJ[id].indexOf(iv) - 1]; const u = (t - iv.t0) / iv.dur, from = b4?.mode === "in" && b4.in !== iv.inTo ? b4.in : null; if (from) placeOne(from); const a = from ? insideOf(from, id, st, h) : 0, b = !a && iv.inTo ? insideOf(iv.inTo, id, st, h) : 0, L = (o._rim ||= { y: 0, t: -9 }), dt = t - L.t, want = (a || b) * (1 - smooth((u - 0.7) / 0.3)); L.y = dt >= 0 && dt < 0.12 ? L.y + Math.max(-0.7 * dt, Math.min(0.9 * dt, want - L.y)) : t - iv.t0 < 0.1 ? 0 : want; L.t = t; if (L.y) h.position.y += L.y; }
			// on its way from where it lies to the paws, or back, it turns, and its end would go through what it lay on
			const base = !vis.visible || iv.mode === "in" || objStateAt(id, t) === "gone" ? null : iv.mode === "path" ? null : iv.mode === "held" && iv.lift && t < iv.lift[1] + 0.3 ? iv.lift[2] : iv.mode === "held" && iv.lower && t > iv.lower[0] ? iv.lower[2] : o._pass?.base ?? null;
			if (base != null) { const e = base + 0.0004 - lowOf(id, st, h); if (e > 0 && e < 0.04) h.position.y += e; }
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
			if (measured === before) settle(h); else h.updateMatrixWorld(true); // (it was somewhere else for a moment, to be measured: all of it anew)
		};
		for (const id in objects) placeOne(id);
		for (const w of INWOK) if ((w.m.visible = t >= w.t0 - 0.7 && t < w.t1)) { const k = smooth(Math.min(1, (t - w.t0 + 0.7) / 1.6)); w.m.scale.set(0.15 + 0.85 * k, 0.4 + 0.6 * k, 0.15 + 0.85 * k); if (w.from) { objects.wok.holder.worldToLocal(lipOf(w.from, _ro)); w.m.position.set(k < 1 ? _ro.x * (1 - k) : 0, w.y, k < 1 ? _ro.z * (1 - k) : 0); } } // spreads from where it is poured
		if (LOAD) {
			const w = LOAD.runs.find(([a, b]) => t >= a && t < b + 0.35);
			LOAD.g.visible = !!w;
			if (w) { const k = Math.min(smooth((t - w[0]) / 0.15), 1 - smooth((t - w[1]) / 0.35)); LOAD.g.scale.setScalar(LOAD.k * Math.max(0.01, k)); LOAD.g.position.y = LOAD.y + (1 - k) * 0.02 * LOAD.k; } // slides out over the lip
		}
	}
	// what lies in the wok between being tipped in and the next state (the egg was gone for 16 seconds, the scallion whites for 10)
	const INWOK = (() => {
		const at = (id, st, after = 0) => (OST[id] || []).filter((e) => e.state === st && e.t > after).sort((x, y) => x.t - y.t)[0]?.t;
		if (!objects.wok) return [];
		return [["wok_raw_egg", at("egg_bowl", "empty") - 0.45, "scramble", 0.0095], ["wok_whites", at("dish_whites", "empty"), "saucy", 0.0065]].map(([model, t0, next, y]) => {
			const t1 = t0 && at("wok", next, t0), m = t1 && dishModel(model);
			if (!m) return null;
			m.name = "fx_" + model; m.traverse((c) => { if (c.isMesh) { c.name = "fx_" + model; c.castShadow = false; c.userData.noBatch = true; } }); m.visible = false; m.position.set(0, y, 0);
			objects.wok.holder.add(m);
			if (model === "wok_raw_egg") m.traverse((c) => { if (c.isMesh) { c.material = c.material.clone(); c.material.color.set("#ffc864"); } }); // (as yellow as what is poured)
			return { m, t0, t1, y, from: { wok_raw_egg: "egg_bowl" }[model] };
		}).filter(Boolean);
	})();
	// a portion in the ladle from the scoop to the pour (it went back and forth empty and the noodles dressed themselves)
	const LOAD = (() => {
		const o = objects.ladle, m = o && dishModel("ladle_load");
		if (!m) return null;
		const at = (clip, name) => ids.flatMap((id) => SEG[id]).filter((g) => g.clip === clip).flatMap((g) => (meta[clip]?.events || []).filter((e) => e.name === name).map((e) => g.t0 + e.t - (g.tau ? g.tau(g.t0) : 0)).filter((t, i) => t < g.t1 && (!g.tau || Math.abs(g.tau(t) - (meta[clip].events.filter((e) => e.name === name)[i].t)) < 0.06))).sort((a, b) => a - b);
		const pours = at("ladle_pour_lead", "pour"), runs = at("ladle_lead", "scoop").map((a) => [a, pours.find((b) => b > a)]).filter((r) => r[1]);
		m.name = "fx_ladle_load"; m.visible = false; m.traverse((c) => { c.userData.noBatch = true; }); // (alone in a batch of three the vertex ranges got mixed)
		const [k, y0] = o.size || [1, 0], y = y0 + (0.198 - y0) * k; m.position.set(0, y, -0.061 * k);
		o.holder.add(m);
		return { g: m, y, k, runs };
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
			if (sg.tau && Math.abs(((sg.tau(te) - e.t) % L + 1.5 * L) % L - 0.5 * L) > 0.06) continue; // (it holds a pose of the clip and does not play it: nothing happens)
			if (te >= sg.t0) CLIP_EVENTS.push({ t: te, rat: id, clip: sg.clip, name: e.name, data: e });
		}
	}
	CLIP_EVENTS.sort((a, b) => a.t - b.t);
	// Where the effect of an event is: at the lip of what is poured, at the working end of the tool, in the paws, and what lies
	// straight below that. Noted as the moment passes (a seek passes through the last 2.5 s as well), so that fx.js takes its
	// place from the things themselves and does not guess it from where the rat stands (the sauce poured out of the air).
	function lipOf(k, out) { // the lowest point of its rim
		const v = cfg.rims?.[k], l = cfg.lips?.[k]; if (!v && !l) return null; // cfg.lips: {tool: [x, y, z of the middle of its bowl's rim, radius]}, open towards its z
		const h = objects[k].holder, up = _fu.set(0, v ? 1 : 0, v ? 0 : 1).applyQuaternion(h.quaternion), R = v ? v[0] : l[3];
		if (v) out.set(0, v[1], 0); else out.set(l[0], l[1], l[2]); out.applyQuaternion(h.quaternion).add(h.position);
		_fd.set(0, -1, 0).addScaledVector(up, up.y); return _fd.lengthSq() > 1e-6 ? out.addScaledVector(_fd.normalize(), R) : out;
	}
	const _fu = new THREE.Vector3(), _fd = new THREE.Vector3();
	function below(p, not) { // what something let go of there falls into or onto: {in, y}
		let into = null, y = -Infinity;
		for (const v in cfg.rims || {}) { const h = objects[v]?.holder; if (!h || v === not || !h.visible) continue; const c = h.position, [R, H] = cfg.rims[v], r = Math.hypot(p.x - c.x, p.z - c.z); if (r > R + 0.02 || p.y < c.y - 0.01 || c.y < y) continue;
			if (r > 0.75 * R) p.set(c.x + (p.x - c.x) * 0.75 * R / r, p.y, c.z + (p.z - c.z) * 0.75 * R / r); // (on its rim: inwards)
			const B = boreOf(v), f = B ? B[Math.floor(Math.min(1, r / R) * 0.75 * (BORE_N - 1))] : 0; into = v; y = c.y + f + 0.3 * (H - f); }
		return into ? { in: into, y } : { in: null, y: ground(p.x, p.z, p.y, 0.3) || p.y - 0.05 };
	}
	function noteEffects(tt, dt) {
		for (const e of CLIP_EVENTS) { // (in order of time)
			if (e.t > tt) break; if (e.t <= tt - dt - 1e-6 || !rigs[e.rat]) continue;
			const k = Object.keys(OBJ).find((q) => { const iv = ivAt(q, tt); return iv.mode === "held" && iv.rat === e.rat && iv.wield; }), o = k && objects[k], n = (e.at = { tool: k || null, tip: null, lip: null, paws: null, fell: null, under: {}, state: k ? objStateAt(k, tt) : null });
			if (o) {
				const h = o.holder, st = objStateAt(k, tt); if (o.type === "egg") n.tip = middleOf(k, st, h, new THREE.Vector3());
				else { let b = null, y = Infinity; for (const p of outerOf(k, st)) { _fu.copy(p).applyQuaternion(h.quaternion); if (_fu.y < y) { y = _fu.y; b = p; } } n.tip = b && new THREE.Vector3().copy(b).applyQuaternion(h.quaternion).add(h.position); }
				n.lip = lipOf(k, new THREE.Vector3());
			}
			n.paws = rigs[e.rat].bone("prop.L").getWorldPosition(new THREE.Vector3()).add(rigs[e.rat].bone("prop.R").getWorldPosition(_fu)).multiplyScalar(0.5);
			const fell = Object.keys(OBJ).find((q) => { const iv = ivAt(q, tt), L = OBJ[q], b = L[L.indexOf(iv) - 1]; return (iv.mode === "path" || iv.mode === "in") && b?.mode === "held" && b.rat === e.rat && tt - iv.t0 < 1.2; }); // what it has just let go of
			if (fell) n.fell = middleOf(fell, objStateAt(fell, tt), objects[fell].holder, new THREE.Vector3());
			for (const w of ["tip", "lip", "paws", "fell"]) if (n[w]) n.under[w] = below(n[w], k);
		}
	}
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
	function* warmUp(t, secs = 2.5, dt = 1 / 60) { // everything that swings, settled as if it had been running
		time = t;
		for (const id of ids) rigs[id].reset();
		for (let s = t - secs; s < t - 1e-6; s += dt) yield evaluate(s, dt, true, true);
		evaluate(t, dt, true);
	}
	function setTime(t, secs, dt) { for (const _ of warmUp(t, secs, dt)); }
	function update(dt, seen = null) { // seen(p, r): is any of that ball in the picture? Without it every rat is moved in every frame
		dt = Math.min(dt, 0.1);
		const r0 = recipeTime(time);
		time += dt;
		evaluate(time, dt, true, false, seen);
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
	// load perf (engine boot): with opts.yield (async fn), the initial seek awaits it between warm-up steps, so it does not
	// freeze the page. opts.warm = [seconds, step]: a live page needs half a second (2 mm from the full 2.5 s at t = 0).
	if (typeof opts.yield === "function") {
		for (const _ of warmUp(opts.t ?? 0, ...(opts.warm || []))) await opts.yield();
	} else setTime(opts.t ?? 0);

	return {
		update, setTime,
		setLookTarget(p) { userLook = p ? p.clone() : null; },
		enterDance, exitDance, danceData,
		addClips(list, more) { for (const n in more) meta[n] ||= more[n]; for (const id in rigs) rigs[id].addClips(list); },
		poke: (id, arg) => !!poke(id, arg)?.reacted, pokeInfo: poke, ratOf, hover, lookAt: cursorLook,
		pickables: () => ids.map((id) => ({ id, object: ratObjects[id], radius: 0.07 })),
		get reacting() { return Object.keys(REACT); },
		onEvent(fn) { listeners.push(fn); return () => listeners.splice(listeners.indexOf(fn), 1); },
		lipOf: (k, out) => lipOf(k, out),
		eventsBetween: (a, b) => CLIP_EVENTS.filter((e) => e.t > a && e.t <= b),
		get dancing() { return curW > 0; },
		objectState: (id, t = time) => (OST[id] ? objStateAt(id, t) : null), // an object's state at cycle time t (fx: the wok steams only with food in it)
		// what a rat is doing at cycle time t (checks exempt airborne hops and deliberate tuck-ins)
		stateOf(id, t = time) {
			if (!SEG[id]) return null;
			const tt = ((recipeTime(t) % CYCLE) + CYCLE) % CYCLE, s = SEG[id][segAt(id, tt)];
			return { kind: s.kind, clip: s.clip, t0: s.t0, airborne: s.kind === "hop", inside: s.kind === "idle" && !!place(R_[id].home || id).inside };
		},
		get recipeTime() { return recipeTime(time); },
		get time() { return time; },
		duration: CYCLE,
		count: ids.length,
		rats: ids,
		ratObjects,
		rigs,
		objects,
		schedule: { segments: SEG, objects: OBJ, states: OST, tasks: STAGE.ends, cues: STAGE.cues, crew: CREW },
		stage: STAGE, tails: TAILS,
		dispose() { // takes its objects out of the scene again (tools swap the script in a running page: ctx.replan)
			for (const o of Object.values(objects)) {
				if (o.adopted) { o.was.parent.add(o.adopted); o.adopted.position.copy(o.was.p); o.adopted.quaternion.copy(o.was.q); o.adopted.scale.copy(o.was.s); o.adopted.visible = true; }
				for (const n of Object.values(o.partNodes || {})) n.removeFromParent();
				o.holder.removeFromParent();
			}
		},
		// world-space XZ boxes of the props at cycle time t (for dance paths, the engine, debugging)
		obstacles: (t = 0) => obstacles.map((o) => { const c = o.obj ? objPosAt(o.obj, t) : o.anchor; return { name: o.name, obj: o.obj, min: c.clone().add(o.min), max: c.clone().add(o.max) }; }),
		ground,
		place,
		config: cfg,
		bake: { collisionFp: COLL?.head.fp ?? null, collisionData: () => ({
			hf: HF && { x0: HF.x0, z0: HF.z0, cell: HF.cell, nx: HF.nx, nz: HF.nz, L: HF_L, levels: Array.from(HF.levels) },
			surfaces: surfaces.map((x) => ({ ...x })),
			obstacles: obstacles.map((o) => ({ name: o.name, obj: o.obj || null, anchor: o.anchor.toArray(), min: o.min.toArray(), max: o.max.toArray() })),
			places: Object.fromEntries(Object.keys(cfg.places || {}).map((k) => { const r = place(k); return [k, { p: r.p.toArray(), yaw: r.yaw, src: r.src }]; })),
			sizes: Object.fromEntries(Object.keys(objects).map((k) => [k, objects[k].holder ? measure(k, true) : null]).filter(([, b]) => b && !b.isEmpty()).map(([k, b]) => [k, { min: b.min.toArray().map((v) => +v.toFixed(4)), max: b.max.toArray().map((v) => +v.toFixed(4)) }])),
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
