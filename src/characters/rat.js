// Rat characters, design revision 2 (SPEC §20b): simple, chubby, bead-eyed quadrupeds.
//
// API
//   import { createRat, ratParams, COATS, applyPose, getBone, install } from "./src/characters/rat.js";
//   const rat = await createRat("chef", { quality, look, coat, chub, head, size, fur });
//     id        any string; every unspecified parameter is seeded from it (so 25 ids = 25 unique rats)
//     look      "fur" (short shell fur, default) | "matte" (soft-matte + rim fuzz) | "lowpoly" (faceted)
//     coat      one of COATS keys (hooded_black, berkshire_cinnamon, grey, agouti, cream, black, silver, patched, ...)
//     chub      -0.7 (slim) .. 1 (very round);  head 0..1 (bigger head, shorter snout);  size ~0.85..1.1
//   rat.object    THREE.Group: add to the scene, move / rotate it (or the `root` bone). Size lives in its scale.
//   rat.skeleton  shared THREE.Skeleton (§9 names, see docs/contracts/character.md). three drops "." from
//                 node names ("upper_arm.L" -> "upper_armL"): look bones up with getBone(skeleton, name).
//   rat.morphs    { names, set(name, v), get(name) }: blink_L, blink_R, nose_twitch, sniff, mouth_open
//   rat.sockets   { hand_L, hand_R (prop bones in the front paws), head }
//   rat.update(dt, t)   per-frame (fur wind); t is the deterministic engine time (SPEC §11)
//   rat.params    the resolved parameters (coat, chub, ...)
//   install(root, ctx)  SPEC §11 module hook for the asset viewer
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";
import { loadFurMaps, makeFurBaseMaterial, createFurShells, coatUniforms } from "./fur.js";

const BASE = new URL("../../", import.meta.url).href;
const MODEL_URL = BASE + "assets/models/rat.glb";

// Fancy-rat coats (original palettes). pattern: 0 solid/self, 1 berkshire (dark top, white belly),
// 2 hooded (white with dark hood + dorsal stripe), 3 patched/variegated, 4 agouti (ticked brown)
export const COATS = {
	hooded_black: { pattern: 2, main: "#2b2724", light: "#f1ece4", skin: "#eea7a4" },
	hooded_fawn: { pattern: 2, main: "#a8714a", light: "#f3ede4", skin: "#f0aaa6" },
	berkshire_black: { pattern: 1, main: "#2e2a28", light: "#efe9df", skin: "#eaa3a0" },
	berkshire_cinnamon: { pattern: 1, main: "#8c5a3c", light: "#f1e9dc", skin: "#eda8a2" },
	grey: { pattern: 0, main: "#8a8a8c", light: "#c9c6c2", skin: "#eaa5a3" },
	agouti: { pattern: 4, main: "#7a5a3e", light: "#c9b49a", skin: "#e8a09a" },
	cream: { pattern: 0, main: "#e3cfae", light: "#f4ead8", skin: "#f2aca8" },
	black: { pattern: 0, main: "#262321", light: "#4a4441", skin: "#d99894" },
	silver: { pattern: 0, main: "#b4b6ba", light: "#e2e2e2", skin: "#efaaa8" },
	patched: { pattern: 3, main: "#3d3530", light: "#f2ede6", skin: "#eea8a5" },
	patched_ginger: { pattern: 3, main: "#b26b3a", light: "#f4ece2", skin: "#f0aaa4" },
};

// the hero ids keep a fixed look; everyone else is seeded from the id
const PRESETS = {
	chef: { coat: "hooded_black", chub: 0.25, size: 1.0, head: 0.3 },
	chopper: { coat: "berkshire_cinnamon", chub: 0.7, size: 1.04, head: 0.2 },
	porter_a: { coat: "black", chub: -0.4, size: 1.05, head: 0.0 },
	porter_b: { coat: "cream", chub: 1.0, size: 0.98, head: 0.3 },
	herb: { coat: "silver", chub: 0.1, size: 0.82, head: 0.9 },
	reader: { coat: "agouti", chub: 0.85, size: 1.03, head: 0.1 },
};

function hash(str) { let h = 2166136261; for (const c of str) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }
function rng(seed) { let s = seed || 1; return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

export function ratParams(id, opts = {}) {
	const r = rng(hash(id));
	const coats = Object.keys(COATS);
	const seeded = { coat: coats[Math.floor(r() * coats.length)], chub: r() * 1.4 - 0.4, head: r() * 0.6, size: 0.88 + r() * 0.2, seed: Math.floor(r() * 1000) };
	return { ...seeded, ...(PRESETS[id] || {}), ...Object.fromEntries(Object.entries(opts).filter(([k, v]) => v !== undefined && k in seeded)) };
}

let _asset = null;
async function loadAsset(url = MODEL_URL) {
	if (_asset && _asset.url === url) return _asset.gltf;
	const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(url);
	_asset = { url, gltf };
	return gltf;
}

const col = (h) => new THREE.Color(h);
export const boneName = (n) => THREE.PropertyBinding.sanitizeNodeName(n);
export const getBone = (skeleton, n) => skeleton.getBoneByName(boneName(n));

// meshopt/KHR_mesh_quantization stores some attributes as normalized integers: decode to float first.
function toFloat(attr) {
	if (!attr || attr.array instanceof Float32Array) return attr;
	const n = attr.count, k = attr.itemSize, out = new Float32Array(n * k);
	for (let i = 0; i < n; i++) for (let c = 0; c < k; c++) out[i * k + c] = attr.getComponent(i, c);
	return new THREE.BufferAttribute(out, k);
}

// Bake the per-rat blend of var_* morphs into the base geometry, keep only expression targets.
function bakeVariantMorphs(mesh, weights) {
	const dict = mesh.morphTargetDictionary;
	if (!dict) return;
	const g = mesh.geometry.clone();
	mesh.geometry = g;
	for (const a of ["position", "normal"]) if (g.attributes[a]) g.setAttribute(a, toFloat(g.attributes[a]));
	for (const a of Object.keys(g.morphAttributes)) g.morphAttributes[a] = g.morphAttributes[a].map(toFloat);
	for (const [name, w] of Object.entries(weights)) {
		const i = dict["var_" + name];
		if (i === undefined || !w) continue;
		for (const a of ["position", "normal"]) {
			const base = g.attributes[a], d = g.morphAttributes[a]?.[i];
			if (!base || !d) continue;
			for (let k = 0; k < base.array.length; k++) base.array[k] += d.array[k] * w;
		}
	}
	const keep = Object.entries(dict).filter(([n]) => !n.startsWith("var_")).sort((a, b) => a[1] - b[1]);
	if (keep.length === 0) {
		g.morphAttributes = {};
		delete mesh.morphTargetDictionary;
		delete mesh.morphTargetInfluences;
	} else {
		for (const a of Object.keys(g.morphAttributes)) g.morphAttributes[a] = keep.map(([, i]) => g.morphAttributes[a][i]);
		mesh.morphTargetDictionary = Object.fromEntries(keep.map(([n], j) => [n, j]));
		mesh.morphTargetInfluences = keep.map(() => 0);
	}
	const n = g.attributes.normal, v = new THREE.Vector3();
	if (n) for (let k = 0; k < n.count; k++) { v.fromBufferAttribute(n, k).normalize(); n.setXYZ(k, v.x, v.y, v.z); }
	g.computeBoundingSphere();
}

let _maps = null;
const QUALITY = { high: { shells: 24, strandSpacing: 0.0002 }, medium: { shells: 14, strandSpacing: 0.00026 }, low: { shells: 8, strandSpacing: 0.00034 } };

function beadMaterial() {
	// glossy black bead + one art-directed catchlight (a small soft card fixed in view space, upper left)
	const m = new THREE.MeshPhysicalMaterial({ color: col("#0b0a0b"), roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.04, specularIntensity: 0.8 });
	m.onBeforeCompile = (sh) => {
		sh.fragmentShader = sh.fragmentShader.replace("#include <opaque_fragment>", `#include <opaque_fragment>
			{
				vec3 Vv = normalize(vViewPosition);
				vec3 R = reflect(-Vv, normalize(normal));
				float spot = smoothstep(0.955, 0.975, dot(R, normalize(vec3(-0.4, 0.5, 0.78))));
				gl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(1.25), spot);
			}`);
	};
	m.customProgramCacheKey = () => "ratBead";
	return m;
}

function earMaterial(pal, flat) {
	// thin skin, fur-tinted back, translucent glow when backlit
	const m = new THREE.MeshPhysicalMaterial({ roughness: 0.6, sheen: 0.5, sheenColor: col(pal.light), side: THREE.DoubleSide, flatShading: !!flat });
	const U = { cSkin: { value: col(pal.skin) }, cBack: { value: col(pal.earBack) }, cGlow: { value: new THREE.Color("#ff5a4a") } };
	m.onBeforeCompile = (sh) => {
		Object.assign(sh.uniforms, U);
		sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nattribute float ear_inner; varying float vInner; varying vec2 vEarUv;").replace("#include <uv_vertex>", "#include <uv_vertex>\nvInner = ear_inner; vEarUv = uv;");
		sh.fragmentShader = sh.fragmentShader
			.replace("#include <common>", "#include <common>\nvarying float vInner; varying vec2 vEarUv; uniform vec3 cSkin, cBack, cGlow; float rr;")
			.replace("#include <map_fragment>", `
				float inner = smoothstep(0.3, 0.7, vInner);
				vec2 q = vEarUv - vec2(0.25, 0.5);
				rr = length(q) * 4.0;
				vec3 innerC = cSkin * mix(vec3(0.78, 0.62, 0.62), vec3(1.05), smoothstep(0.1, 0.85, rr));
				diffuseColor.rgb = mix(mix(cBack, cSkin, 0.25), innerC, inner);`)
			.replace("#include <lights_fragment_end>", `#include <lights_fragment_end>
				#if NUM_DIR_LIGHTS > 0
				{
					vec3 tr = vec3(0.0);
					vec3 Vv = normalize(vViewPosition);
					#pragma unroll_loop_start
					for (int i = 0; i < NUM_DIR_LIGHTS; i++) { {
						float bl = max(dot(-normal, directionalLights[i].direction), 0.0);
						tr += directionalLights[i].color * bl * (0.35 + 0.65 * pow(max(dot(-Vv, directionalLights[i].direction), 0.0), 2.0));
					} }
					#pragma unroll_loop_end
					reflectedLight.directDiffuse += tr * cGlow * cSkin * (0.6 + 1.0 * smoothstep(0.4, 1.0, rr));
				}
				#endif`);
	};
	m.customProgramCacheKey = () => "ratEar" + (flat ? "F" : "");
	return m;
}

function skinWet(c, r = 0.35, cc = 0.6, flat = false) {
	return new THREE.MeshPhysicalMaterial({ color: col(c), roughness: r, clearcoat: cc, clearcoatRoughness: 0.15, sheen: 0.3, sheenColor: col("#ffd0c8"), flatShading: flat });
}

const PART_MAT = { eye: "eye", nose: "nose", ear: "ear", mouth: "mouth", whiskers: "whisker" };

export async function createRat(id = "chef", opts = {}) {
	const P = ratParams(id, opts);
	const coat = COATS[P.coat] || COATS.grey;
	const look = opts.look || "fur";
	const pal = { ...coat, earBack: coat.pattern === 3 ? coat.light : coat.main, nose: coat.skin };
	const gltf = await loadAsset(opts.url ? new URL(opts.url, location.href).href : MODEL_URL);
	const object = new THREE.Group();
	object.name = "rat_" + id;
	const scene = SkeletonUtils.clone(gltf.scene);
	object.add(scene);
	object.scale.setScalar(P.size);
	const q = QUALITY[opts.quality || "high"] || QUALITY.high;
	if (!_maps) _maps = loadFurMaps();
	const maps = await _maps;
	const flat = look === "lowpoly";
	const mats = {
		eye: beadMaterial(),
		nose: skinWet(pal.nose, 0.3, 0.8, flat),
		ear: earMaterial(pal, flat),
		mouth: new THREE.MeshStandardMaterial({ color: col("#4a1418"), roughness: 0.5, side: THREE.DoubleSide }),
		whisker: new THREE.MeshStandardMaterial({ color: col(/black/.test(P.coat) ? "#4a4542" : "#e4e0d8"), roughness: 0.35, transparent: true, opacity: 0.75 }),
	};
	const morphW = { chubby: Math.max(0, P.chub), slim: Math.max(0, -P.chub) / 0.7, bighead: P.head || 0 };
	let skeleton = null, body = null, lowpoly = null;
	const meshes = [];
	scene.traverse((o) => {
		if (!o.isMesh) return;
		if (o.morphTargetDictionary) bakeVariantMorphs(o, morphW);
		for (const k of Object.keys(o.geometry.attributes)) if (k.startsWith("_")) o.geometry.setAttribute(k.slice(1), o.geometry.attributes[k]);
		if (o.isSkinnedMesh) skeleton = o.skeleton;
		o.castShadow = o.receiveShadow = !/whisker/.test(o.name);
		o.frustumCulled = false;
		if (o.name === "body") body = o;
		else if (o.name === "body_lowpoly") lowpoly = o;
		else {
			const key = PART_MAT[o.name.replace(/_\d+$/, "").replace(/[LR]$/, "")];
			if (key) o.material = mats[key];
		}
		meshes.push(o);
	});
	const cu = coatUniforms(coat, P.seed ?? hash(id) % 1000);
	let fur = null;
	const looks = { fur: { shells: q.shells, length: 0.0032, clump: 0.45 }, matte: { shells: Math.min(6, q.shells), length: 0.0007, fuzz: true, clump: 0 } };
	if (look === "lowpoly") {
		body.visible = false;
		lowpoly.material = makeFurBaseMaterial(maps, cu, { flat: true });
	} else {
		if (lowpoly) lowpoly.visible = false;
		body.material = makeFurBaseMaterial(maps, cu, { matte: look === "matte" });
		if (opts.fur !== false) {
			const Lk = looks[look] || looks.fur;
			fur = createFurShells(body, maps, cu, { shells: Lk.shells, length: Lk.length, strandSpacing: q.strandSpacing, fuzz: Lk.fuzz, clumpScale: Lk.clump });
			body.parent.add(fur.mesh);
		}
	}
	const vis = meshes.filter((m) => m.visible);
	let tris = 0;
	for (const m of vis) tris += (m.geometry.index ? m.geometry.index.count : m.geometry.attributes.position.count) / 3;
	const morphs = {
		names: [...new Set(vis.flatMap((m) => Object.keys(m.morphTargetDictionary || {})))],
		set(name, v) { for (const m of vis) { const i = m.morphTargetDictionary?.[name]; if (i !== undefined) m.morphTargetInfluences[i] = v; } },
		get(name) { for (const m of vis) { const i = m.morphTargetDictionary?.[name]; if (i !== undefined) return m.morphTargetInfluences[i]; } return 0; },
	};
	const rat = {
		id, params: P, look, object, skeleton, root: getBone(skeleton, "root"), morphs, meshes: vis,
		sockets: { hand_L: getBone(skeleton, "prop.L"), hand_R: getBone(skeleton, "prop.R"), head: getBone(skeleton, "head") },
		mixer: new THREE.AnimationMixer(object),
		stats: { tris: Math.round(tris), shells: fur ? fur.shells : 0, furTris: fur ? fur.tris : 0 },
		_restQ: null,
	};
	restQuats(rat);
	rat.update = (dt, t) => { fur?.update(typeof t === "number" ? t : typeof dt === "number" ? dt : 0); };
	rat.dispose = () => { for (const m of meshes) m.geometry.dispose(); fur?.mesh.geometry.dispose(); };
	return rat;
}

// SPEC §11 module hook: the asset viewer passes the loaded rat.glb scene; show the default rat instead.
export async function install(root, ctx = {}) {
	const rat = await createRat("chef", { quality: ctx.quality });
	root.visible = false;
	root.parent?.add(rat.object);
	return { update: (dt, t) => rat.update(dt, t), dispose: () => rat.dispose() };
}
export const applyMaterials = install;

// ---------------------------------------------------------------------------------- test poses
// [bone, axis in REST-pose world space (glTF: +Y up, rat faces +Z, +X = rat's left), degrees];
// rotations are applied in the bone's local frame (carried along by the parent).
const L = (b) => b + ".L", R = (b) => b + ".R";
const tailCurl = (deg, from = 2, to = 14) => Array.from({ length: to - from + 1 }, (_, i) => [`tail_${String(from + i).padStart(2, "0")}`, [0, 1, 0], deg]);
export const POSES = {
	t: [],
	stand: [["head", [1, 0, 0], -8], ["head", [0, 0, 1], 6], ...tailCurl(4, 4, 10)],
	walk: [
		[L("upper_arm"), [1, 0, 0], -22], [L("forearm"), [1, 0, 0], 18], [R("upper_arm"), [1, 0, 0], 18], [R("forearm"), [1, 0, 0], -10],
		[L("thigh"), [1, 0, 0], 20], [L("shin"), [1, 0, 0], -10], [R("thigh"), [1, 0, 0], -22], [R("shin"), [1, 0, 0], 22], [R("foot"), [1, 0, 0], 14],
		["spine_01", [0, 1, 0], 4], ["chest", [0, 1, 0], -5], ["head", [1, 0, 0], -6], ["head", [0, 1, 0], 6], ...tailCurl(-3, 3, 12)],
	// reared up on the haunches, holding something in both front paws in front of the chest
	rear: [["hips", [1, 0, 0], -62], [L("thigh"), [1, 0, 0], 37], [R("thigh"), [1, 0, 0], 37], [L("shin"), [1, 0, 0], 20], [R("shin"), [1, 0, 0], 20], [L("foot"), [1, 0, 0], 5], [R("foot"), [1, 0, 0], 5],
		["spine_02", [1, 0, 0], -8], ["chest", [1, 0, 0], 6], ["neck", [1, 0, 0], 22], ["head", [1, 0, 0], 22],
		[L("upper_arm"), [1, 0, 0], -55], [R("upper_arm"), [1, 0, 0], -55], [L("upper_arm"), [0, 1, 0], 18], [R("upper_arm"), [0, 1, 0], -18], [L("forearm"), [1, 0, 0], -70], [R("forearm"), [1, 0, 0], -70], [L("hand"), [1, 0, 0], -30], [R("hand"), [1, 0, 0], -30],
		["tail_01", [1, 0, 0], 62], ...tailCurl(5, 3, 12)],
	// curled up asleep: spine bends sideways into a ball, head tucked toward the tail
	nap: [["hips", [0, 1, 0], 14], ["spine_01", [0, 1, 0], 16], ["spine_02", [0, 1, 0], 18], ["chest", [0, 1, 0], 18], ["neck", [0, 1, 0], 22], ["head", [0, 1, 0], 26], ["head", [1, 0, 0], 22], ["head", [0, 0, 1], -12],
		["hips", [1, 0, 0], 4], ["chest", [1, 0, 0], 10], [L("upper_arm"), [1, 0, 0], -40], [R("upper_arm"), [1, 0, 0], -40], [L("forearm"), [1, 0, 0], -70], [R("forearm"), [1, 0, 0], -70],
		[L("thigh"), [1, 0, 0], -30], [R("thigh"), [1, 0, 0], -30], [L("shin"), [1, 0, 0], 40], [R("shin"), [1, 0, 0], 40], ...tailCurl(16, 1, 12)],
};

const _q = new THREE.Quaternion(), _ax = new THREE.Vector3();
function restQuats(rat) {
	if (rat._restQ) return rat._restQ;
	const m = new Map();
	rat.object.updateMatrixWorld(true);
	for (const b of rat.skeleton.bones) m.set(b, b.getWorldQuaternion(new THREE.Quaternion()));
	return (rat._restQ = m);
}
export function applyPose(rat, name) {
	const list = typeof name === "string" ? POSES[name] || [] : name;
	const rq = restQuats(rat);
	for (const [bn, axis, deg] of list) {
		const b = getBone(rat.skeleton, bn);
		if (!b) continue;
		_ax.set(...axis).normalize().applyQuaternion(rq.get(b).clone().invert());
		_q.setFromAxisAngle(_ax, THREE.MathUtils.degToRad(deg));
		b.quaternion.multiply(_q);
	}
	rat.object.updateMatrixWorld(true);
}
