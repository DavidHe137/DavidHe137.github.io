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
import { loadFurMaps, makeFurBaseMaterial, createFurShells } from "./fur.js";

const BASE = new URL("../../", import.meta.url).href;
const MODEL_URL = BASE + "assets/models/rat.glb";

// Palette per variant (linear-ish sRGB hex). back = dorsal fur, belly = ventral fur,
// tip = agouti tips / guard hairs, skin = hands, feet, tail, ears, nose.
export const VARIANTS = {
	chef: { scale: 1.0, back: "#4f5a66", belly: "#a9adb3", tip: "#b8c2cc", under: "#2a3038", skin: "#e8a0a0", nose: "#e88a86", iris: "#6a4022", accessories: ["neckerchief"] },
	chopper: { scale: 1.02, back: "#6b4a30", belly: "#c49a72", tip: "#d8b48a", under: "#3e2a1c", skin: "#e39a92", nose: "#de807a", iris: "#4a2c16", accessories: ["bandana"] },
	porter_a: { scale: 1.06, back: "#2a2c30", belly: "#6a6a6e", tip: "#7e848c", under: "#141518", skin: "#d99a98", nose: "#d27e7c", iris: "#5a3a20", accessories: [] },
	porter_b: { scale: 0.94, back: "#a8865a", belly: "#e4ccaa", tip: "#f0dcb8", under: "#6a5236", skin: "#eaa49c", nose: "#e48c84", iris: "#5c3818", accessories: [] },
	herb: { scale: 0.82, back: "#8d9298", belly: "#d8dadc", tip: "#e2e6ea", under: "#5c6268", skin: "#f0aaa8", nose: "#ec948e", iris: "#7a4a24", accessories: [] },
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

// meshopt/KHR_mesh_quantization stores attributes as normalized integers: decode to float before maths.
function toFloat(attr) {
	if (!attr || attr.array instanceof Float32Array) return attr;
	const n = attr.count, k = attr.itemSize, out = new Float32Array(n * k);
	for (let i = 0; i < n; i++) for (let c = 0; c < k; c++) out[i * k + c] = attr.getComponent(i, c);
	return new THREE.BufferAttribute(out, k);
}

function bakeVariantMorph(mesh, variant) {
	// Bake var_<id> proportions into the base positions/normals, then drop all var_* targets.
	const dict = mesh.morphTargetDictionary;
	if (!dict) return;
	const g = mesh.geometry.clone();
	mesh.geometry = g;
	for (const a of ["position", "normal"]) if (g.attributes[a]) g.setAttribute(a, toFloat(g.attributes[a]));
	for (const a of Object.keys(g.morphAttributes)) g.morphAttributes[a] = g.morphAttributes[a].map(toFloat);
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
	if (keep.length === 0) {
		g.morphAttributes = {};
		delete mesh.morphTargetDictionary;
		delete mesh.morphTargetInfluences;
	} else {
		mesh.morphTargetDictionary = Object.fromEntries(keep.map(([n], j) => [n, j]));
		mesh.morphTargetInfluences = keep.map(() => 0);
	}
	if (g.attributes.normal) {
		const n = g.attributes.normal;
		const v = new THREE.Vector3();
		for (let k = 0; k < n.count; k++) { v.fromBufferAttribute(n, k).normalize(); n.setXYZ(k, v.x, v.y, v.z); }
	}
	g.computeBoundingSphere();
}

let _maps = null, _eyeMask = null;
async function sharedMaps() {
	if (!_maps) _maps = loadFurMaps();
	if (!_eyeMask) _eyeMask = new THREE.TextureLoader().loadAsync(BASE + "assets/textures/rat/eye_mask.png").then((t) => { t.flipY = false; t.colorSpace = THREE.NoColorSpace; return t; });
	return { maps: await _maps, eyeMask: await _eyeMask };
}

const QUALITY = { high: { shells: 32, strandSpacing: 0.00022 }, medium: { shells: 20, strandSpacing: 0.00028 }, low: { shells: 10, strandSpacing: 0.00036 } };

function eyeMaterial(mask, pal) {
	const m = new THREE.MeshPhysicalMaterial({ roughness: 0.32, clearcoat: 1.0, clearcoatRoughness: 0.03, specularIntensity: 0.6 });
	const U = { eyeMask: { value: mask }, cIris: { value: col(pal.iris) }, cIris2: { value: col(pal.iris2 || pal.iris).multiplyScalar(1.7) } };
	m.onBeforeCompile = (sh) => {
		Object.assign(sh.uniforms, U);
		sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec2 vEyeUv;").replace("#include <uv_vertex>", "#include <uv_vertex>\nvEyeUv = uv;");
		sh.fragmentShader = sh.fragmentShader
			.replace("#include <common>", "#include <common>\nvarying vec2 vEyeUv; uniform sampler2D eyeMask; uniform vec3 cIris, cIris2; float gIris;")
			.replace("#include <map_fragment>", `
				vec4 E = texture2D(eyeMask, vEyeUv);
				float rr = length(vEyeUv - 0.5) * 2.0;
				vec3 scl = vec3(0.94, 0.92, 0.89) * mix(1.0, 0.78, smoothstep(0.55, 1.0, rr)) ;
				scl = mix(scl, vec3(0.85, 0.45, 0.42), E.a * 0.35);
				vec3 iris = mix(cIris * 0.55, cIris2, E.r) * (0.55 + 0.6 * E.r);
				// sunburst brightening opposite the key light reads as light refracted through the cornea
				vec3 c = mix(scl, iris, E.g);
				c = mix(c, vec3(0.008), E.b);
				gIris = E.g;
				diffuseColor.rgb = c;`)
			.replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor = mix(0.35, 0.5, gIris);");
	};
	m.customProgramCacheKey = () => "ratEye";
	return m;
}

function earMaterial(pal) {
	// thin skin with fur on the back: pink inner sheet, translucent glow when backlit
	const m = new THREE.MeshPhysicalMaterial({ roughness: 0.6, sheen: 0.5, sheenColor: col(pal.tip), side: THREE.DoubleSide });
	const U = { cSkin: { value: col(pal.skin) }, cBack: { value: col(pal.back) }, cGlow: { value: new THREE.Color("#ff5a4a") } };
	m.onBeforeCompile = (sh) => {
		Object.assign(sh.uniforms, U);
		sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nattribute float ear_inner; varying float vInner; varying vec2 vEarUv;").replace("#include <uv_vertex>", "#include <uv_vertex>\nvInner = ear_inner; vEarUv = uv;");
		sh.fragmentShader = sh.fragmentShader
			.replace("#include <common>", "#include <common>\nvarying float vInner; varying vec2 vEarUv; uniform vec3 cSkin, cBack, cGlow;")
			.replace("#include <map_fragment>", `
				float inner = smoothstep(0.3, 0.7, vInner);
				vec2 q = vEarUv - vec2(0.25, 0.5);
				float rr = length(q) * 4.0;
				// faint veins on the inner sheet
				float vein = smoothstep(0.035, 0.0, abs(sin(atan(q.y, q.x) * 5.0 + rr * 3.0)) * rr) * smoothstep(0.95, 0.4, rr);
				vec3 innerC = cSkin * mix(1.08, 0.82, smoothstep(0.2, 1.0, rr)) * (1.0 - 0.18 * vein);
				vec3 backC = mix(cBack, cSkin, 0.3) * (0.9 + 0.1 * fract(sin(dot(floor(vEarUv * 400.0), vec2(12.9898, 78.233))) * 43758.5453));
				diffuseColor.rgb = mix(backC, innerC, inner);`)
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
					reflectedLight.directDiffuse += tr * cGlow * cSkin * 0.9;
				}
				#endif`);
	};
	m.customProgramCacheKey = () => "ratEar";
	return m;
}

function clothMaterial(kind, a, b, sheenC) {
	// woven cloth: fine weave normal + colour pattern from uv (linen slub / bandana dots)
	const m = new THREE.MeshPhysicalMaterial({ color: col(a), roughness: 0.92, sheen: 1, sheenRoughness: 0.7, sheenColor: col(sheenC), side: THREE.DoubleSide });
	const U = { cA: { value: col(a) }, cB: { value: col(b) } };
	m.onBeforeCompile = (sh) => {
		Object.assign(sh.uniforms, U);
		sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec2 vCUv;").replace("#include <uv_vertex>", "#include <uv_vertex>\nvCUv = uv;");
		sh.fragmentShader = sh.fragmentShader
			.replace("#include <common>", "#include <common>\nvarying vec2 vCUv; uniform vec3 cA, cB; float gW;")
			.replace("#include <map_fragment>", kind === "linen" ? `
				vec2 w = vCUv * vec2(260.0, 260.0);
				float warp = 0.5 + 0.5 * sin(w.x * 6.2832), weft = 0.5 + 0.5 * sin(w.y * 6.2832);
				gW = mix(warp, weft, step(0.5, fract(floor(w.x) * 0.5 + floor(w.y) * 0.5)));
				float slub = 0.5 + 0.5 * sin(vCUv.y * 97.0 + sin(vCUv.x * 13.0) * 3.0);
				vec3 c = mix(cA, cB, 0.25 * slub);
				// darker hem near the edges
				c *= mix(0.82, 1.0, smoothstep(0.0, 0.06, min(vCUv.y, 0.35 - vCUv.y) + 0.06));
				diffuseColor.rgb = c * (0.88 + 0.12 * gW);` : `
				vec2 g = vCUv * vec2(5.0, 5.0);
				vec2 cell = fract(g) - 0.5;
				float dots = smoothstep(0.13, 0.1, length(cell));
				vec2 g2 = fract(g + 0.5) - 0.5;
				float ring = smoothstep(0.035, 0.015, abs(length(g2) - 0.22)) * 0.0;
				vec2 w = vCUv * 300.0; gW = 0.5 + 0.25 * (sin(w.x * 6.28) + sin(w.y * 6.28));
				diffuseColor.rgb = mix(cA, cB, max(dots * 0.9, ring * 0.7)) * (0.9 + 0.1 * gW);`)
			.replace("#include <normal_fragment_maps>", "#include <normal_fragment_maps>\nnormal = normalize(normal + 0.12 * vec3(dFdx(gW), dFdy(gW), 0.0) * 40.0);");
	};
	m.customProgramCacheKey = () => "ratCloth" + kind;
	return m;
}

function makeMaterials(pal, eyeMask) {
	const skinWet = (c, r = 0.35, cc = 0.6) => new THREE.MeshPhysicalMaterial({ color: col(c), roughness: r, clearcoat: cc, clearcoatRoughness: 0.15, sheen: 0.3, sheenColor: col("#ffd0c8") });
	return {
		eye: eyeMaterial(eyeMask, pal),
		cornea: new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.0, transparent: true, opacity: 0.02, specularIntensity: 1.0, ior: 1.38, depthWrite: false }),
		lid: new THREE.MeshPhysicalMaterial({ color: col(pal.back).lerp(col(pal.under), 0.35), roughness: 0.85, sheen: 0.6, sheenColor: col(pal.tip), sheenRoughness: 0.6 }),
		nose: skinWet(pal.nose, 0.28, 0.8),
		ear: earMaterial(pal),
		teeth: new THREE.MeshPhysicalMaterial({ color: col("#efe2c2"), roughness: 0.25, clearcoat: 0.6, sheen: 0.2 }),
		mouth: new THREE.MeshStandardMaterial({ color: col("#4a1418"), roughness: 0.5, side: THREE.DoubleSide }),
		tongue: skinWet("#c4585c", 0.35, 0.5),
		whisker: new THREE.MeshStandardMaterial({ color: col(pal.whisker || "#d8d4cc"), roughness: 0.35 }),
		nail: skinWet("#e8d8c8", 0.3, 0.5),
		linen: clothMaterial("linen", "#e9e1d0", "#b9ab90", "#fff4e0"),
		bandana: clothMaterial("bandana", "#a3140f", "#f4ece0", "#5a0806"),
		wire: new THREE.MeshPhysicalMaterial({ color: col("#c9a46a"), metalness: 1, roughness: 0.28 }),
		lens: new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.02, transparent: true, opacity: 0.08, specularIntensity: 1, depthWrite: false, side: THREE.DoubleSide }),
	};
}

export async function createRat(variant = "chef", opts = {}) {
	const pal = VARIANTS[variant] || VARIANTS.chef;
	const gltf = await loadAsset(opts.url ? new URL(opts.url, location.href).href : MODEL_URL);
	const object = new THREE.Group();
	object.name = "rat_" + variant;
	const scene = SkeletonUtils.clone(gltf.scene);
	object.add(scene);
	object.scale.setScalar(pal.scale);
	const q = QUALITY[opts.quality || "high"] || QUALITY.high;
	const { maps, eyeMask } = await sharedMaps();
	const mats = makeMaterials(pal, eyeMask);
	let skeleton = null, body = null;
	const cutters = [];
	const meshes = [];
	let tris = 0;
	scene.traverse((o) => {
		if (!o.isMesh) return;
		o.castShadow = o.receiveShadow = !/whisker|cornea/.test(o.name);
		if (o.morphTargetDictionary) bakeVariantMorph(o, variant);
		for (const k of Object.keys(o.geometry.attributes)) if (k.startsWith("_")) o.geometry.setAttribute(k.slice(1), o.geometry.attributes[k]);
		if (o.isSkinnedMesh) skeleton = o.skeleton;
		const n = o.name.replace(/[LR]$/, "");
		const key = { eye: "eye", cornea: "cornea", lid_upper: "lid", lid_lower: "lid", nose: "nose", ear: "ear", teeth_upper: "teeth", teeth_lower: "teeth", mouth: "mouth", tongue: "tongue", whiskers: "whisker", nails: "nail" }[n];
		if (o.name.startsWith("acc_")) {
			const own = o.userData.variant || o.name.split("_")[1];
			if (own !== variant) { o.visible = false; return; }
			o.material = mats[o.name.includes("neckerchief") ? "linen" : o.name.includes("bandana") ? "bandana" : o.name.includes("lenses") ? "lens" : "wire"];
			if (o.userData.fur_cutters) cutters.push(...JSON.parse(o.userData.fur_cutters));
			if (o.name.includes("lenses")) o.renderOrder = 3;
		}
		if (o.name === "body") body = o;
		else if (key) o.material = mats[key];
		if (o.name.startsWith("acc_")) o.castShadow = true;
		if (key === "cornea") o.renderOrder = 2;
		o.frustumCulled = false;
		meshes.push(o);
		tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3;
	});
	let fur = null;
	if (body) {
		body.material = makeFurBaseMaterial(maps, pal);
		if (opts.fur !== false) {
			fur = createFurShells(body, maps, pal, { shells: q.shells, strandSpacing: q.strandSpacing, cutters });
			body.parent.add(fur.mesh);
		}
	}
	// short constant-length fur on eyelids and ear backs
	const extraFur = [];
	if (opts.fur !== false) for (const m of meshes) {
		if (!m.geometry.attributes.furlen) continue;
		const f = createFurShells(m, maps, pal, { constant: true, shells: Math.max(8, q.shells >> 1), ear: /ear/.test(m.name), length: /ear/.test(m.name) ? 0.0007 : 0.0009, comb: 0, gravity: 0.2, strandSpacing: q.strandSpacing * 0.8, clumpSpacing: 0.0008 });
		m.parent.add(f.mesh);
		extraFur.push(f);
	}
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
	const rat = { _restQ: null, variant, object, skeleton, root, morphs, sockets, meshes, mixer: new THREE.AnimationMixer(object), stats: { tris: Math.round(tris), shells: fur ? q.shells : 0, furTris: fur ? fur.tris : 0 }, fur };
	restQuats(rat);
	rat.update = (t) => { fur?.update(t); for (const f of extraFur) f.update(t); };
	rat.dispose = () => { for (const m of meshes) m.geometry.dispose(); };
	return rat;
}

// ---------------------------------------------------------------------------------- test poses
// Each entry: [bone, worldAxis(x,y,z) in rest-pose world space (glTF: +Y up, rat faces +Z, +X = rat's left), degrees]
const L = (b) => b + ".L", R = (b) => b + ".R";
// Axes are expressed in REST-pose world space and carried along by the bone (i.e. local rotations).
const arms = (deg, fwd = 0, elbow = 0) => [
	[L("upper_arm"), [0, 0, 1], -deg], [R("upper_arm"), [0, 0, 1], deg],
	[L("upper_arm"), [0, 1, 0], -fwd], [R("upper_arm"), [0, 1, 0], fwd],
	[L("forearm"), [0, 1, 0], -elbow], [R("forearm"), [0, 1, 0], elbow],
];
const curl = (deg, side) => [1, 2, 3, 4].flatMap((i) => [
	[`finger_${i}_01${side}`, [0, 0, 1], side === ".L" ? -deg : deg],
	[`finger_${i}_02${side}`, [0, 0, 1], side === ".L" ? -deg * 1.1 : deg * 1.1],
]);
const legs = (hip, knee, ankle) => [[L("thigh"), [1, 0, 0], hip], [R("thigh"), [1, 0, 0], hip], [L("shin"), [1, 0, 0], knee], [R("shin"), [1, 0, 0], knee], [L("foot"), [1, 0, 0], ankle], [R("foot"), [1, 0, 0], ankle]];
export const POSES = {
	t: [],
	stand: [...arms(70, 25, 65), ["spine_02", [1, 0, 0], -3], ["neck", [1, 0, 0], 8], ["head", [1, 0, 0], -6], ["head", [0, 0, 1], 4], ...curl(28, ".L"), ...curl(28, ".R"), ["tail_02", [0, 1, 0], 10], ["tail_05", [0, 1, 0], -12], ["tail_09", [0, 1, 0], 14]],
	crouch: [["hips", [1, 0, 0], 28], ["spine_02", [1, 0, 0], 10], ["chest", [1, 0, 0], 8], ["neck", [1, 0, 0], -24], ["head", [1, 0, 0], -18], ...legs(-70, 100, -45), ...arms(65, 40, 70)],
	reach: [[L("upper_arm"), [0, 1, 0], -70], [L("upper_arm"), [0, 0, 1], 25], [R("upper_arm"), [0, 0, 1], 72], [R("forearm"), [0, 1, 0], 50], ["spine_02", [0, 1, 0], 12], ["chest", [0, 1, 0], 14], ["head", [1, 0, 0], -12], ...curl(10, ".L"), ...curl(40, ".R")],
	twist: [["spine_01", [0, 1, 0], 18], ["spine_02", [0, 1, 0], 18], ["chest", [0, 1, 0], 18], ["neck", [0, 1, 0], 15], ["head", [0, 1, 0], 15], ...arms(65, 20, 50)],
	raise: [...arms(-65, 10, 30), ["head", [1, 0, 0], -15], ...curl(15, ".L"), ...curl(15, ".R")],
	fist: [...arms(70, 30, 100), ...curl(85, ".L"), ...curl(85, ".R"), [L("finger_1_01"), [0, 1, 0], -25], [R("finger_1_01"), [0, 1, 0], 25]],
	mouth: [...arms(70, 25, 65), ["jaw", [1, 0, 0], 22], ["head", [1, 0, 0], -10], ...curl(28, ".L"), ...curl(28, ".R")],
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
		// axis from rest-world into the bone's rest-local frame, then post-multiply
		_ax.set(...axis).normalize().applyQuaternion(rq.get(b).clone().invert());
		_q.setFromAxisAngle(_ax, THREE.MathUtils.degToRad(deg));
		b.quaternion.multiply(_q);
	}
	rat.object.updateMatrixWorld(true);
}
