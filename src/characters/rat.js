// Rat characters (character track). See docs/SPEC.md §4 and §9.
//
// API
//   import { createRat, VARIANTS, applyPose } from "./src/characters/rat.js";
//   const rat = await createRat("chef", { quality: "high" | "medium" | "low", fur: true, url });
//   rat.object    THREE.Group to add to the scene. Its scale carries the variant size, so move
//                 rat.object (or the `root` bone) to place the character; never rescale `root`.
//   rat.skeleton  THREE.Skeleton shared by every skinned mesh of this rat (§9 bone names).
//   rat.root      the `root` bone (director moves this one).
//   rat.morphs    { names: [...], set(name, value), get(name) } drives the §9 shape keys
//                 (blink_L, blink_R, smile, mouth_open, brow_up, brow_down, brow_angry, sniff,
//                 cheek_puff) on every mesh that has them.
//   rat.sockets   { hand_L, hand_R, head, stand } Object3Ds to parent props to (prop.L / prop.R bones).
//   rat.mixer     THREE.AnimationMixer bound to rat.object (clips from rat_anims.glb play on it).
//   rat.update(t, camera)  call once per frame (fur wind / time uniforms). Cheap.
//   rat.dispose()
//
// Every rat is a clone of one base asset (assets/models/rat.glb): the skeleton is identical for
// all variants, proportions are baked from `var_<id>` morph targets at load time, colours come
// from the palette below, and accessories are toggled per variant.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";

const BASE = new URL("../../", import.meta.url).href;
const MODEL_URL = BASE + "assets/models/rat.glb";

// Palette per variant (linear-ish sRGB hex). back = dorsal fur, belly = ventral fur,
// tip = agouti tips / guard hairs, skin = hands, feet, tail, ears, nose.
export const VARIANTS = {
	chef: { scale: 1.0, back: "#5d6670", belly: "#b9bcc0", tip: "#c9d0d8", under: "#3b4148", skin: "#e8a0a0", nose: "#e88a86", iris: "#6a4022", accessories: ["neckerchief"] },
	chopper: { scale: 1.02, back: "#6b4a30", belly: "#c49a72", tip: "#d8b48a", under: "#3e2a1c", skin: "#e39a92", nose: "#de807a", iris: "#4a2c16", accessories: ["bandana"] },
	porter_a: { scale: 1.04, back: "#3a3c40", belly: "#8a8a8c", tip: "#9aa0a8", under: "#222428", skin: "#d99a98", nose: "#d27e7c", iris: "#5a3a20", accessories: [] },
	porter_b: { scale: 0.97, back: "#a8865a", belly: "#e4ccaa", tip: "#f0dcb8", under: "#6a5236", skin: "#eaa49c", nose: "#e48c84", iris: "#5c3818", accessories: [] },
	herb: { scale: 0.86, back: "#8d9298", belly: "#d8dadc", tip: "#e2e6ea", under: "#5c6268", skin: "#f0aaa8", nose: "#ec948e", iris: "#7a4a24", accessories: [] },
	reader: { scale: 1.0, back: "#4a3426", belly: "#9c8270", tip: "#b8a898", under: "#2c1e16", skin: "#d4968e", nose: "#c87a72", iris: "#3e2614", accessories: ["glasses"] },
};

let _asset = null;
async function loadAsset(url = MODEL_URL) {
	if (_asset && _asset.url === url) return _asset.gltf;
	const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
	const gltf = await loader.loadAsync(url);
	_asset = { url, gltf };
	return gltf;
}

const col = (h) => new THREE.Color(h);
// GLTFLoader sanitises node names (PropertyBinding.sanitizeNodeName drops "."), so the §9 name
// "upper_arm.L" becomes "upper_armL" in three.js. Always look bones up through this helper.
export const boneName = (n) => THREE.PropertyBinding.sanitizeNodeName(n);
export const getBone = (skeleton, n) => skeleton.getBoneByName(boneName(n));

function bakeVariantMorph(mesh, variant) {
	// Bake var_<id> proportions into the base positions/normals, then drop all var_* targets.
	const dict = mesh.morphTargetDictionary;
	if (!dict) return;
	const g = mesh.geometry.clone();
	mesh.geometry = g;
	const key = "var_" + variant;
	const pos = g.attributes.position;
	const nrm = g.attributes.normal;
	if (key in dict) {
		const i = dict[key];
		const dp = g.morphAttributes.position[i];
		for (let k = 0; k < pos.array.length; k++) pos.array[k] += dp.array[k];
		if (g.morphAttributes.normal) {
			const dn = g.morphAttributes.normal[i];
			for (let k = 0; k < nrm.array.length; k++) nrm.array[k] += dn.array[k];
		}
	}
	// keep only expression targets
	const keep = Object.entries(dict).filter(([n]) => !n.startsWith("var_")).sort((a, b) => a[1] - b[1]);
	for (const attr of Object.keys(g.morphAttributes)) g.morphAttributes[attr] = keep.map(([, i]) => g.morphAttributes[attr][i]);
	mesh.morphTargetDictionary = Object.fromEntries(keep.map(([n], j) => [n, j]));
	mesh.morphTargetInfluences = keep.map(() => 0);
	if (g.attributes.normal) {
		const n = g.attributes.normal;
		const v = new THREE.Vector3();
		for (let k = 0; k < n.count; k++) { v.fromBufferAttribute(n, k).normalize(); n.setXYZ(k, v.x, v.y, v.z); }
	}
	g.computeBoundingSphere();
}

function makeMaterials(pal) {
	const body = new THREE.MeshPhysicalMaterial({ color: col(pal.back), roughness: 0.8, sheen: 1, sheenColor: col(pal.tip), sheenRoughness: 0.5 });
	return { body };
}

export async function createRat(variant = "chef", opts = {}) {
	const pal = VARIANTS[variant] || VARIANTS.chef;
	const gltf = await loadAsset(opts.url ? new URL(opts.url, location.href).href : MODEL_URL);
	const object = new THREE.Group();
	object.name = "rat_" + variant;
	const scene = SkeletonUtils.clone(gltf.scene);
	object.add(scene);
	object.scale.setScalar(pal.scale);
	const mats = makeMaterials(pal);
	let skeleton = null;
	const meshes = [];
	let tris = 0;
	scene.traverse((o) => {
		if (o.isMesh) {
			o.castShadow = o.receiveShadow = true;
			if (o.morphTargetDictionary) bakeVariantMorph(o, variant);
			if (o.isSkinnedMesh) skeleton = o.skeleton;
			const n = o.material?.name || "";
			if (n.startsWith("FUR_") || o.name === "body") o.material = mats.body;
			o.frustumCulled = false;
			meshes.push(o);
			tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3;
		}
	});
	const root = skeleton.getBoneByName("root");
	const morphs = {
		names: [...new Set(meshes.flatMap((m) => Object.keys(m.morphTargetDictionary || {})))],
		set(name, v) { for (const m of meshes) { const i = m.morphTargetDictionary?.[name]; if (i !== undefined) m.morphTargetInfluences[i] = v; } },
		get(name) { for (const m of meshes) { const i = m.morphTargetDictionary?.[name]; if (i !== undefined) return m.morphTargetInfluences[i]; } return 0; },
	};
	const sockets = {
		hand_L: getBone(skeleton, "prop.L"),
		hand_R: getBone(skeleton, "prop.R"),
		head: skeleton.getBoneByName("head"),
	};
	const rat = { variant, object, skeleton, root, morphs, sockets, meshes, mixer: new THREE.AnimationMixer(object), stats: { tris: Math.round(tris), shells: 0 } };
	rat.update = (t) => {};
	rat.dispose = () => { for (const m of meshes) m.geometry.dispose(); };
	return rat;
}

// ---------------------------------------------------------------------------------- test poses
// Each entry: [bone, worldAxis(x,y,z) in rest-pose world space (glTF: +Y up, rat faces +Z, +X = rat's left), degrees]
const L = (b) => b + ".L", R = (b) => b + ".R";
const arms = (deg, fwd = 0, elbow = 0) => [
	[L("upper_arm"), [0, 0, 1], -deg], [R("upper_arm"), [0, 0, 1], deg],
	[L("upper_arm"), [0, 1, 0], -fwd], [R("upper_arm"), [0, 1, 0], fwd],
	[L("forearm"), [1, 0, 0], -elbow], [R("forearm"), [1, 0, 0], -elbow],
];
const curl = (deg, side) => [1, 2, 3, 4].flatMap((i) => [
	[`finger_${i}_01${side}`, [0, 0, 1], side === ".L" ? -deg : deg],
	[`finger_${i}_02${side}`, [0, 0, 1], side === ".L" ? -deg * 1.1 : deg * 1.1],
]);
export const POSES = {
	t: [],
	stand: [...arms(72, 18, 55), ["neck", [1, 0, 0], 6], ["head", [1, 0, 0], -4], ...curl(25, ".L"), ...curl(25, ".R"), ["tail_03", [0, 1, 0], 12], ["tail_06", [0, 1, 0], -10]],
	crouch: [["hips", [1, 0, 0], 30], ["spine_02", [1, 0, 0], 12], ["chest", [1, 0, 0], 10], ["neck", [1, 0, 0], -30], ["head", [1, 0, 0], -16],
		[L("thigh"), [1, 0, 0], -75], [R("thigh"), [1, 0, 0], -75], [L("shin"), [1, 0, 0], 95], [R("shin"), [1, 0, 0], 95], [L("foot"), [1, 0, 0], -50], [R("foot"), [1, 0, 0], -50], ...arms(60, 30, 40)],
	reach: [[L("upper_arm"), [0, 1, 0], -75], [L("upper_arm"), [1, 0, 0], -35], [R("upper_arm"), [0, 0, 1], 70], ["spine_02", [0, 1, 0], 12], ["chest", [0, 1, 0], 14], ["head", [1, 0, 0], -12], ...curl(10, ".L")],
	twist: [["spine_01", [0, 1, 0], 18], ["spine_02", [0, 1, 0], 18], ["chest", [0, 1, 0], 18], ["neck", [0, 1, 0], 15], ["head", [0, 1, 0], 15], ...arms(65, 20, 40)],
	raise: [...arms(-70, 0, 0), [L("forearm"), [0, 0, 1], 25], [R("forearm"), [0, 0, 1], -25], ["head", [1, 0, 0], -15]],
	fist: [...arms(72, 25, 80), ...curl(80, ".L"), ...curl(80, ".R"), [L("finger_1_01"), [1, 0, 0], -30], [R("finger_1_01"), [1, 0, 0], -30]],
	mouth: [...arms(72, 18, 55), ["jaw", [1, 0, 0], 24], ["head", [1, 0, 0], -10]],
};

const _q = new THREE.Quaternion(), _pw = new THREE.Quaternion(), _ax = new THREE.Vector3();
export function applyPose(rat, name) {
	const list = typeof name === "string" ? POSES[name] || [] : name;
	rat.object.updateMatrixWorld(true);
	for (const [bn, axis, deg] of list) {
		const b = getBone(rat.skeleton, bn);
		if (!b) continue;
		b.parent.updateWorldMatrix(true, false);
		b.parent.getWorldQuaternion(_pw);
		_ax.set(...axis).normalize();
		_q.setFromAxisAngle(_ax, THREE.MathUtils.degToRad(deg));
		// L' = Wp^-1 * R * Wp * L
		const r = _pw.clone().invert().multiply(_q).multiply(_pw);
		b.quaternion.premultiply(r);
		b.updateMatrixWorld(true);
	}
	rat.object.updateMatrixWorld(true);
}
