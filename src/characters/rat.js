// Rat characters, design revision 2 (SPEC §20b): simple, chubby, bead-eyed quadrupeds.
//
// API
//   import { createRat, ratParams, COATS, applyPose, getBone, install } from "./src/characters/rat.js";
//   const rat = await createRat("chef", { quality, look, coat, chub, head, size, fur });
//     id        any string; every unspecified parameter is seeded from it (so 25 ids = 25 unique rats)
//     look      "lowpoly" (faceted, the chosen look, default) | "matte" (soft-matte + rim fuzz) | "fur" (short shell fur)
//     coat      one of COATS keys (hooded_black, berkshire_cinnamon, grey, agouti, cream, black, silver, patched, ...)
//     chub      -0.7 (slim) .. 1 (very round);  head 0..1 (bigger head, shorter snout);  size ~0.82..1.12;  ear ~0.88..1.14
//   rat.object    THREE.Group: add to the scene, move / rotate it (or the `root` bone). Size lives in its scale.
//   rat.skeleton  shared THREE.Skeleton (§9 names, see docs/contracts/character.md). three drops "." from
//                 node names ("upper_arm.L" -> "upper_armL"): look bones up with getBone(skeleton, name).
//   rat.morphs    { names, set(name, v), get(name) }: blink_L, blink_R, nose_twitch, sniff, mouth_open
//   rat.sockets   { hand_L, hand_R (prop bones in the front paws), head }
//   rat.setLOD(0|1|2 or "hero"|"mid"|"far")  low-poly look only: drop the mouth interior, then whiskers
//                 (the low-poly rat is ONE SkinnedMesh + ONE material; opts.merge:false keeps separate parts)
//   rat.update(dt, t)   per-frame (fur wind); t is the deterministic engine time (SPEC §11)
//   rat.params    the resolved parameters (coat, chub, ...)
//   install(root, ctx)  SPEC §11 module hook for the asset viewer
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";
import { loadFurMaps, makeFurBaseMaterial, createFurShells, coatUniforms, makeLowpolyMaterial } from "./fur.js";

const BASE = new URL("../../", import.meta.url).href;
const MODEL_URL = BASE + "assets/models/rat.glb";

// Fancy-rat coats (original palettes). pattern: 0 solid/self, 1 berkshire (dark top, white belly),
// 2 hooded (white with dark hood + dorsal stripe), 3 patched/variegated, 4 agouti (ticked brown)
export const COATS = {
	hooded_black: { pattern: 2, main: "#2b2724", light: "#f1ece4", skin: "#eea7a4" },
	hooded_fawn: { pattern: 2, main: "#bd7a45", light: "#f3ede4", skin: "#f0aaa6" },
	berkshire_black: { pattern: 1, main: "#2e2a28", light: "#efe9df", skin: "#eaa3a0" },
	berkshire_cinnamon: { pattern: 1, main: "#683d27", light: "#f1e9dc", skin: "#eda8a2" },
	grey: { pattern: 0, main: "#6f6d6b", light: "#bdb9b4", skin: "#eaa5a3" },
	agouti: { pattern: 4, main: "#654631", light: "#bfa588", skin: "#e8a09a" },
	cream: { pattern: 0, main: "#dcb788", light: "#f3e6cf", skin: "#f2aca8" },
	black: { pattern: 0, main: "#262321", light: "#4a4441", skin: "#d99894" },
	silver: { pattern: 0, main: "#a9abb0", light: "#e6e6e6", skin: "#efaaa8" },
	patched: { pattern: 3, main: "#3d3530", light: "#f2ede6", skin: "#eea8a5" },
	patched_grey: { pattern: 3, main: "#55565b", light: "#f4f2ee", skin: "#eea8a5" },
	patched_ginger: { pattern: 3, main: "#b26b3a", light: "#f4ece2", skin: "#f0aaa4" },
};

// the hero ids keep a fixed look; everyone else is seeded from the id
const PRESETS = {
	chef: { coat: "hooded_black", chub: 0.05, size: 1.0, head: 0.3, ear: 1.0 },
	chopper: { coat: "berkshire_cinnamon", chub: 0.3, size: 1.04, head: 0.2 },
	porter_a: { coat: "black", chub: -0.3, size: 1.05, head: 0.0 },
	porter_b: { coat: "cream", chub: 0.95, size: 0.98, head: 0.3 },
	herb: { coat: "silver", chub: -0.1, size: 0.78, head: 0.9, ear: 1.15 },
	reader: { coat: "agouti", chub: 0.7, size: 1.03, head: 0.1 },
};

function hash(str) { let h = 2166136261; for (const c of str) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }
function rng(seed) { let s = seed || 1; return () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

export function ratParams(id, opts = {}) {
	const r = rng(hash(id));
	const coats = Object.keys(COATS);
	// average rat is "softly plump"; only ~1 in 9 is truly chubby (user direction)
	const big = r() < 0.11;
	const seeded = { coat: coats[Math.floor(r() * coats.length)], chub: big ? 0.75 + r() * 0.25 : r() * 0.6 - 0.3, head: 0.2 + r() * 0.6, size: 0.82 + r() * 0.3, seed: Math.floor(r() * 1000), ear: 0.88 + r() * 0.26 };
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
const UNIT = { Int8Array: 127, Int16Array: 32767, Uint8Array: 255, Uint16Array: 65535 };
function toFloat(attr) {
	if (!attr || attr.array instanceof Float32Array) return attr;
	let f = FLOATS.get(attr); if (!f) FLOATS.set(attr, (f = decode(attr))); return f; // (once: all rats are made from one model. Clone it before you change it)
}
const FLOATS = new WeakMap();
function decode(attr) {
	const n = attr.count, k = attr.itemSize, out = new Float32Array(n * k), by = attr.normalized && !attr.isInterleavedBufferAttribute && UNIT[attr.array.constructor.name];
	if (by) { const a = attr.array; for (let i = 0; i < out.length; i++) out[i] = Math.max(a[i] / by, -1); return new THREE.BufferAttribute(out, k); }
	for (let i = 0; i < n; i++) for (let c = 0; c < k; c++) out[i * k + c] = attr.getComponent(i, c);
	return new THREE.BufferAttribute(out, k);
}

const AROUND = new THREE.Sphere(new THREE.Vector3(0, 0.05, 0), 0.35); // the rat at rest, tail and all

// Bake the per-rat blend of var_* morphs into the base geometry, keep only expression targets.
function bakeVariantMorphs(mesh, weights) {
	const dict = mesh.morphTargetDictionary;
	if (!dict) return;
	const was = mesh.geometry, g = new THREE.BufferGeometry(); // (its own places and normals; the rest is the model's)
	g.index = was.index; Object.assign(g.attributes, was.attributes); for (const a in was.morphAttributes) g.morphAttributes[a] = was.morphAttributes[a];
	g.morphTargetsRelative = was.morphTargetsRelative; g.userData = was.userData; // (one for all rats, as clone() does: see snRaw)
	mesh.geometry = g;
	for (const a of ["position", "normal"]) if (g.attributes[a]) g.setAttribute(a, toFloat(g.attributes[a]).clone());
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
	const n = g.attributes.normal?.array;
	if (n) for (let k = 0; k < n.length; k += 3) { const l = 1 / (Math.hypot(n[k], n[k + 1], n[k + 2]) || 1); n[k] *= l; n[k + 1] *= l; n[k + 2] *= l; }
	g.boundingSphere = AROUND; // (rats are never culled by it, and with morph targets it takes a while to work out)
}

let _maps = null;
const QUALITY = { high: { shells: 24, strandSpacing: 0.0002 }, medium: { shells: 14, strandSpacing: 0.00026 }, low: { shells: 8, strandSpacing: 0.00034 } };

function beadMaterial() {
	// glossy black bead + one art-directed catchlight (a small soft card fixed in view space, upper left)
	const m = new THREE.MeshPhysicalMaterial({ color: col("#050505"), roughness: 0.35, specularIntensity: 0.25, envMapIntensity: 0.15 });
	m.onBeforeCompile = (sh) => {
		sh.fragmentShader = sh.fragmentShader.replace("#include <opaque_fragment>", `#include <opaque_fragment>
			{
				vec3 Vv = normalize(vViewPosition);
				vec3 R = reflect(-Vv, normalize(normal));
				float spot = smoothstep(0.90, 0.93, dot(R, normalize(vec3(-0.4, 0.5, 0.78))));
				gl_FragColor.rgb = mix(gl_FragColor.rgb * 0.6, vec3(1.3), spot);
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
				vec3 innerC = cSkin * mix(1.0, 0.82, smoothstep(0.82, 0.92, rr));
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
					reflectedLight.directDiffuse += tr * cGlow * cSkin * 0.8;
				}
				#endif`);
	};
	m.customProgramCacheKey = () => "ratEar" + (flat ? "F" : "");
	return m;
}

function skinWet(c, r = 0.35, cc = 0.6, flat = false) {
	return new THREE.MeshPhysicalMaterial({ color: col(c), roughness: r, clearcoat: cc, clearcoatRoughness: 0.15, sheen: 0.3, sheenColor: col("#ffd0c8"), flatShading: flat });
}

// ------------------------------------------------------------------ one mesh, one material per rat
// Low-poly look: body + ears + eyes + nose + mouth + whiskers are merged into ONE SkinnedMesh with one
// material (engine draw-call budget). Index order = LOD order, so a LOD is just a draw range:
//   0 hero: everything   1 mid: no mouth interior   2 far: no mouth interior, no whiskers (~1.9k tris)
const PART_ID = { body_lowpoly: 0, ear: 1, eye: 2, nose: 3, mouth: 4, whiskers: 5 };
const MERGE_ORDER = [0, 2, 3, 1, 5, 4];
export const LODS = { hero: 0, mid: 1, far: 2 };

// shadow-map material for the merged rat: whiskers (part 5) cast no shadow (they scratch the muzzle otherwise)
let _depthMat = null;
function shadowDepthMaterial() {
	if (_depthMat) return _depthMat;
	const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
	m.onBeforeCompile = (sh) => {
		sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nattribute float part; varying float vPart;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvPart = part;");
		sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nvarying float vPart;").replace("void main() {", "void main() {\n\tif (vPart > 4.5) discard;");
	};
	m.customProgramCacheKey = () => "ratDepthM";
	return (_depthMat = m);
}

// What differs from rat to rat is where the corners are and how they face; all else is worked out for the first and shared.
const _shared = {}; // (two sets: see snRaw)
function mergeLowpoly(list, skelMesh) {
	const parts = list.map((mesh) => ({ mesh, pid: PART_ID[mesh.name.replace(/_\d+$/, "").replace(/[LR]$/, "")] })).filter((p) => p.pid !== undefined);
	parts.sort((a, b) => MERGE_ORDER.indexOf(a.pid) - MERGE_ORDER.indexOf(b.pid));
	// the mouth bag is a single sheet: give it real back faces instead of a DoubleSide material (ears are closed shells)
	const copies = (p) => (p.pid === 4 ? 2 : 1), key = parts.map((p) => p.mesh.name + p.mesh.geometry.attributes.position.count + (p.mesh.geometry.userData.snRaw ? "r" : "")).join("|");
	const all = (_shared[key] ||= mergeShared(parts, copies));
	const position = new Float32Array(all.nv * 3), normal = new Float32Array(all.nv * 3); let v0 = 0;
	for (const p of parts) {
		const a = p.mesh.geometry.attributes, P = toFloat(a.position).array, N = toFloat(a.normal).array;
		for (let c = 0; c < copies(p); c++) { position.set(P, v0 * 3); normal.set(N, v0 * 3); if (c) for (let j = v0 * 3; j < v0 * 3 + N.length; j++) normal[j] = -normal[j]; v0 += a.position.count; }
	}
	const geo = new THREE.BufferGeometry();
	geo.setAttribute("position", new THREE.BufferAttribute(position, 3)); geo.setAttribute("normal", new THREE.BufferAttribute(normal, 3));
	for (const k in all.attributes) geo.setAttribute(k, all.attributes[k]);
	geo.setIndex(all.index);
	if (all.morphs) { geo.morphAttributes.position = all.morphs.position; geo.morphAttributes.normal = all.morphs.normal; geo.morphTargetsRelative = true; }
	geo.boundingSphere = AROUND;
	const mesh = new THREE.SkinnedMesh(geo);
	mesh.name = "rat_lowpoly";
	mesh.bind(skelMesh.skeleton, skelMesh.bindMatrix);
	mesh.updateMorphTargets();
	return { mesh, lodEnds: all.lodEnds };
}
function mergeShared(parts, copies) {
	const names = [...new Set(parts.flatMap((p) => Object.keys(p.mesh.morphTargetDictionary || {})))];
	let nv = 0, ni = 0;
	for (const p of parts) { const g = p.mesh.geometry; nv += g.attributes.position.count * copies(p); ni += (g.index ? g.index.count : g.attributes.position.count) * copies(p); }
	const F = (k) => new Float32Array(nv * k);
	const A = { sn: F(3), coata: F(3), coatb: F(3), uv: F(2), ear_inner: F(1), part: F(1), skinWeight: F(4) };
	const skinIndex = new Uint16Array(nv * 4);
	const mp = names.map(() => F(3)), mn = names.map(() => F(3));
	const index = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni);
	const ends = {};
	let v0 = 0, i0 = 0;
	for (const p of parts) {
		const g = p.mesh.geometry, n = g.attributes.position.count;
		const get = (k) => toFloat(g.attributes[k]);
		const src = { sn: get("sn") || get("normal"), coata: get("coata"), coatb: get("coatb"), uv: get("uv"), ear_inner: get("ear_inner"), skinWeight: get("skinWeight") };
		const si = g.attributes.skinIndex, idx = g.index ? g.index.array : null, nIdx = idx ? idx.length : n;
		const dict = p.mesh.morphTargetDictionary || {};
		for (let c = 0; c < copies(p); c++) {
			const flip = c === 1 ? -1 : 1;
			for (const [k, arr] of Object.entries(A)) {
				const s2 = src[k], it = arr.length / nv;
				if (k === "part") { arr.fill(p.pid, v0, v0 + n); continue; }
				if (!s2) continue;
				const f = flip < 0 && k === "sn" ? -1 : 1;
				for (let j = 0; j < n * it; j++) arr[v0 * it + j] = s2.array[j] * f;
			}
			for (let j = 0; j < n * 4; j++) skinIndex[v0 * 4 + j] = si.array[j];
			names.forEach((nm, t) => {
				const ti = dict[nm];
				if (ti === undefined) return;
				const dp = toFloat(g.morphAttributes.position?.[ti]), dn = toFloat(g.morphAttributes.normal?.[ti]);
				if (dp) mp[t].set(dp.array, v0 * 3);
				if (dn) for (let j = 0; j < n * 3; j++) mn[t][v0 * 3 + j] = dn.array[j] * flip;
			});
			for (let j = 0; j < nIdx; j += 3) {
				const a = idx ? idx[j] : j, b = idx ? idx[j + 1] : j + 1, d = idx ? idx[j + 2] : j + 2;
				index[i0++] = v0 + a; index[i0++] = v0 + (flip < 0 ? d : b); index[i0++] = v0 + (flip < 0 ? b : d);
			}
			v0 += n;
		}
		ends[p.pid] = i0;
	}
	const attributes = Object.fromEntries(Object.entries(A).map(([k, arr]) => [k, new THREE.BufferAttribute(arr, arr.length / nv)]));
	attributes.skinIndex = new THREE.BufferAttribute(skinIndex, 4);
	const target = (list) => list.map((a, t) => Object.assign(new THREE.BufferAttribute(a, 3), { name: names[t] }));
	return { nv, attributes, index: new THREE.BufferAttribute(index, 1), morphs: names.length ? { position: target(mp), normal: target(mn) } : null, lodEnds: [i0, ends[5] ?? ends[1], ends[1] ?? i0] };
}

const PART_MAT = { eye: "eye", nose: "nose", ear: "ear", mouth: "mouth", whiskers: "whisker" };

export async function createRat(id = "chef", opts = {}) {
	const P = ratParams(id, opts);
	const coat = COATS[P.coat] || COATS.grey;
	const look = opts.look || "lowpoly";
	const pal = { ...coat, earBack: coat.pattern === 3 ? coat.light : coat.main, nose: coat.skin };
	const gltf = await loadAsset(opts.url ? new URL(opts.url, location.href).href : MODEL_URL);
	const object = new THREE.Group();
	object.name = "rat_" + id;
	const scene = SkeletonUtils.clone(gltf.scene);
	object.add(scene);
	object.scale.setScalar(P.size);
	const q = QUALITY[opts.quality || "high"] || QUALITY.high;
	const flat = look === "lowpoly";
	// the low-poly look uses no fur maps (5.5 MB of PNGs): load them only for the fur / matte looks
	const maps = flat ? null : await (_maps ||= loadFurMaps());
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
		if (/^ear[LR]/.test(o.name) && P.ear && P.ear !== 1) {
			// per-rat ear size, scaled about the ear mesh root in bind space (5 mm forward / 2 mm up of ear_01)
			o.geometry = o.geometry.clone();
			const pos = o.geometry.attributes.position = toFloat(o.geometry.attributes.position);
			const bx = o.name.startsWith("earL") ? 0.0148 : -0.0148, by = 0.0688, bz = 0.050;
			for (let i = 0; i < pos.count; i++) pos.setXYZ(i, bx + (pos.getX(i) - bx) * P.ear, by + (pos.getY(i) - by) * P.ear, bz + (pos.getZ(i) - bz) * P.ear);
			o.geometry.computeBoundingSphere();
		}
		for (const k of Object.keys(o.geometry.attributes)) if (k.startsWith("_")) o.geometry.setAttribute(k.slice(1), o.geometry.attributes[k]);
		// the glTF exporter writes custom attributes raw (Blender axes); the smooth normal must be in glTF axes
		// (it is turned for the first rat only, the head chef; the others keep the exporter's axes, and the coat
		// lays its pale patches by this normal: these are the markings the brigade is known by)
		if (o.geometry.attributes.sn && o.geometry.userData.snGltf) o.geometry.userData.snRaw = true;
		if (o.geometry.attributes.sn && !o.geometry.userData.snGltf) {
			const a = toFloat(o.geometry.attributes.sn).clone();
			for (let i = 0; i < a.count; i++) { const y = a.getY(i), z = a.getZ(i); a.setY(i, z); a.setZ(i, -y); }
			o.geometry.setAttribute("sn", a);
			o.geometry.userData.snGltf = true;
		}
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
	let merged = null;
	if (look === "lowpoly" && opts.merge !== false) {
		// one mesh + one material per rat; the separate meshes leave the scene
		const parts = meshes.filter((m) => m !== body);
		merged = mergeLowpoly(parts, lowpoly);
		merged.mesh.material = makeLowpolyMaterial(cu, { merged: true, earBack: pal.earBack, whisker: /black/.test(P.coat) ? "#4a4542" : "#e4e0d8" });
		merged.mesh.castShadow = merged.mesh.receiveShadow = true;
		merged.mesh.customDepthMaterial = shadowDepthMaterial();
		merged.mesh.frustumCulled = false;
		lowpoly.parent.add(merged.mesh);
		for (const m of meshes) m.removeFromParent();
		meshes.length = 0;
		meshes.push(merged.mesh);
	} else if (look === "lowpoly") {
		body.visible = false;
		lowpoly.material = makeLowpolyMaterial(cu);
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
		lod: 0,
		// LOD for the merged low-poly rat: 0|"hero" all parts, 1|"mid" no mouth interior, 2|"far" also no whiskers
		setLOD(level) {
			const l = level in LODS ? LODS[level] : Math.max(0, Math.min(2, Number(level) | 0));
			rat.lod = l;
			if (merged) { merged.mesh.geometry.setDrawRange(0, merged.lodEnds[l]); rat.stats.tris = merged.lodEnds[l] / 3; }
		},
		// per-rat shading values (all uniforms: every merged rat shares one shader program)
		coat: { ...pal, seed: cu.seed },
	};
	if (opts.lod !== undefined) rat.setLOD(opts.lod);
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
		[L("upper_arm"), [1, 0, 0], -32], [L("forearm"), [1, 0, 0], 26], [L("hand"), [1, 0, 0], -10], [R("upper_arm"), [1, 0, 0], 26], [R("forearm"), [1, 0, 0], -14],
		[L("thigh"), [1, 0, 0], 30], [L("shin"), [1, 0, 0], -16], [L("foot"), [1, 0, 0], -8], [R("thigh"), [1, 0, 0], -30], [R("shin"), [1, 0, 0], 30], [R("foot"), [1, 0, 0], 20],
		["hips", [0, 1, 0], -5], ["spine_01", [0, 1, 0], 6], ["chest", [0, 1, 0], -7], ["head", [1, 0, 0], -4], ["head", [0, 1, 0], 8],
		["tail_02", [1, 0, 0], -14], ["tail_03", [0, 1, 0], 12], ["tail_05", [0, 1, 0], -16], ["tail_08", [0, 1, 0], 18], ["tail_11", [0, 1, 0], -12]],
	// reared up on the haunches, both front paws together under the chin holding food, head tipped to it
	// reared on the haunches, both paws together in front of the chest holding food (angles found by a reach search)
	rear: [["hips", [1, 0, 0], -62], [L("thigh"), [1, 0, 0], 40], [R("thigh"), [1, 0, 0], 40], [L("thigh"), [0, 0, 1], -10], [R("thigh"), [0, 0, 1], 10], [L("shin"), [1, 0, 0], 26], [R("shin"), [1, 0, 0], 26], [L("foot"), [1, 0, 0], -4], [R("foot"), [1, 0, 0], -4], ["tail_01", [1, 0, 0], 90], ["tail_04", [0, 1, 0], 14], ["tail_07", [0, 1, 0], 18], ["tail_10", [0, 1, 0], 16], ["neck", [1, 0, 0], 16], ["head", [1, 0, 0], 26], [L("upper_arm"), [1, 0, 0], 10], [R("upper_arm"), [1, 0, 0], 10], [L("upper_arm"), [0, 1, 0], -40], [R("upper_arm"), [0, 1, 0], 40], [L("forearm"), [1, 0, 0], -60], [R("forearm"), [1, 0, 0], -60], [L("hand"), [1, 0, 0], -20], [R("hand"), [1, 0, 0], -20], ["@morph", "nose_twitch", 0.6]],
	// reared, paws up at the mouth (nibbling)
	rear_mouth: [["hips", [1, 0, 0], -62], [L("thigh"), [1, 0, 0], 40], [R("thigh"), [1, 0, 0], 40], [L("thigh"), [0, 0, 1], -10], [R("thigh"), [0, 0, 1], 10], [L("shin"), [1, 0, 0], 26], [R("shin"), [1, 0, 0], 26], [L("foot"), [1, 0, 0], -4], [R("foot"), [1, 0, 0], -4], ["tail_01", [1, 0, 0], 90], ["tail_04", [0, 1, 0], 14], ["tail_07", [0, 1, 0], 18], ["tail_10", [0, 1, 0], 16], ["neck", [1, 0, 0], 16], ["head", [1, 0, 0], 24], [L("upper_arm"), [1, 0, 0], -120], [R("upper_arm"), [1, 0, 0], -120], [L("upper_arm"), [0, 1, 0], 40], [R("upper_arm"), [0, 1, 0], -40], [L("forearm"), [1, 0, 0], 100], [R("forearm"), [1, 0, 0], 100], [L("hand"), [1, 0, 0], -10], [R("hand"), [1, 0, 0], -10]],
	// reared, both arms reaching out in front (reach test: paws ~0.055 m ahead of the chest centre line)
	rear_reach: [["hips", [1, 0, 0], -62], [L("thigh"), [1, 0, 0], 40], [R("thigh"), [1, 0, 0], 40], [L("thigh"), [0, 0, 1], -10], [R("thigh"), [0, 0, 1], 10], [L("shin"), [1, 0, 0], 26], [R("shin"), [1, 0, 0], 26], [L("foot"), [1, 0, 0], -4], [R("foot"), [1, 0, 0], -4], ["tail_01", [1, 0, 0], 90], ["tail_04", [0, 1, 0], 14], ["tail_07", [0, 1, 0], 18], ["tail_10", [0, 1, 0], 16], ["neck", [1, 0, 0], 16], ["head", [1, 0, 0], 20], [L("upper_arm"), [1, 0, 0], -60], [R("upper_arm"), [1, 0, 0], -60], [L("upper_arm"), [0, 1, 0], 40], [R("upper_arm"), [0, 1, 0], -40], [L("forearm"), [1, 0, 0], 100], [R("forearm"), [1, 0, 0], 100], [L("hand"), [1, 0, 0], 0], [R("hand"), [1, 0, 0], 0]],
	// curled up asleep in a loose C: spine bends round, chin resting low with the face still visible, tail wrapped, eyes shut
	nap: [["hips", [0, 1, 0], -22], ["spine_01", [0, 1, 0], -30], ["spine_02", [0, 1, 0], -30], ["chest", [0, 1, 0], -28], ["neck", [0, 1, 0], -18], ["head", [0, 1, 0], -12], ["head", [1, 0, 0], 14], ["head", [0, 0, 1], 18],
		["chest", [1, 0, 0], 12], ["hips", [1, 0, 0], 6], [L("upper_arm"), [1, 0, 0], -45], [R("upper_arm"), [1, 0, 0], -45], [L("forearm"), [1, 0, 0], -80], [R("forearm"), [1, 0, 0], -80],
		[L("thigh"), [1, 0, 0], -40], [R("thigh"), [1, 0, 0], -40], [L("shin"), [1, 0, 0], 50], [R("shin"), [1, 0, 0], 50], ["ear_01.L", [1, 0, 0], 30], ["ear_01.R", [1, 0, 0], 30],
		["tail_01", [0, 1, 0], -30], ...tailCurl(-22, 2, 12), ["@morph", "blink_L", 1], ["@morph", "blink_R", 1]],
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
		if (bn === "@morph") { rat.morphs.set(axis, deg); continue; }
		const b = getBone(rat.skeleton, bn);
		if (!b) continue;
		_ax.set(...axis).normalize().applyQuaternion(rq.get(b).clone().invert());
		_q.setFromAxisAngle(_ax, THREE.MathUtils.degToRad(deg));
		b.quaternion.multiply(_q);
	}
	rat.object.updateMatrixWorld(true);
}
