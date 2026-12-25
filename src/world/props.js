// Props track runtime (SPEC §5, §10, §11). Owner: props track.
//
// Engine contract (§11):
//   import { install } from "./world/props.js";
//   const hooks = await install(root, ctx);   // root = loaded props.glb scene, ctx = { THREE, scene, renderer, camera, quality, ... }
//   hooks.update(dt, t);  hooks.dispose();
//   hooks.api -> the object below (dyn, stands, sockets, makeDust, ...)
//
// Stand-alone factory (loads the glb itself):
//   const props = await createProps({ quality: "high" | "medium" | "low", url?, effects?: true });
//   scene.add(props.object);              // root "props"; static props already in world placement
//   props.dyn.knife / .spoon / .zucchini / .slice / .cheese / .tomato / .basil_leaf / .recipe_card
//                                         // dyn_* nodes keyed without the prefix (at the origin, grip at the origin)
//   props.stands.chef / .reader           // stand_* nodes; .userData.top = their socket_stand_top empty
//   props.sockets[name]                   // socket_* empties by name (GLTFLoader suffixes duplicates: _1, _2 ...;
//                                         //  for per-prop sockets prefer props.dyn.knife.getObjectByName("socket_hand_L"))
//   props.update(t, camera)               // t = seconds from the deterministic clock
//   props.setLighting({ keyDir, keyColor, ambient })  // world-space direction TOWARD the key light, THREE.Color, THREE.Color
//   props.makeDust({ box, count, size, color, beam }) -> THREE.Points (add it yourself; animated by props.update)
//   props.makeShaft({ from, to, radius0, radius1, color, intensity }) -> THREE.Mesh  (soft additive light shaft)
//   props.setState(node, "scored")        // show sibling state_<name> under node (food/wok state chains, §18)
//   props.setLevel(node, 0..1)            // drive every `level` morph under node (water, beaten egg, compost, sugar...)
//   props.setBurner("prop_wok" | "prop_pot", 0..1)   // flame size/light for the burner under that vessel (notifies onBurner listeners)
//   props.getBurner(vessel) / props.onBurner((vessel, level) => ...)  // e.g. fx.js ties wok steam to the wok burner
//   props.setBoil(0..1)                   // copper-pot water: 0 still, 0.3 simmer, 1 rolling boil (+ steam)
//   props.burstSteam(nodeOrPosition, s, t0) // one-shot steam burst (draining the pot into the colander), s seconds from t0 (event time; default: last update t)
//   props.spawnSlice() -> clone of dyn_slice if present (legacy)
//   props.pluckBasil(i) -> { leaf: clone of dyn_basil_leaf at plant leaf i (world transform), hidden: the plant leaf }
//   props.dispose()
//
// Grip convention for held props: origin = right-hand grip, long axis = local +Z with the working end
// (spoon bowl, knife tip) toward +Z, the tool's top (spoon concave face, knife spine) toward +Y.
// socket_hand_L marks the second hand. Food dyn props: origin at the centre of mass, +Y up.
//
// Material prefixes handled here: FOOD_* (wrapped-diffuse subsurface + back-light translucency from the
// material extras `sss` [r,g,b] and `sss_strength`), LIQUID_stew (animated surface with bubbles),
// GLASS_* (transmission/volume from extras), HELPER_* (hidden). Effects: pot steam (noise-advected lit
// billboards), blue gas flames + flicker light, simmer bubbles, bobbing stew chunks, tea-mug and kettle
// wisps, candle flame + flicker light. Everything animates only from the t passed in (deterministic).
import { BOWL, compostBowl, compostHeap, eggBowl, eggHeap, servingPlate, skimmerBasket, standLabel, wokFood, crateLid } from "./dishes.js";
import { settleProps } from "./settle.js";
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

const DEFAULT_URL = new URL("../../assets/models/props.glb", import.meta.url).href;
const TIERS = { high: { steam: 56, flames: 22, bubbles: 9, dust: 1, lights: true }, medium: { steam: 34, flames: 16, bubbles: 6, dust: 0.6, lights: true }, low: { steam: 16, flames: 12, bubbles: 3, dust: 0.3, lights: false } };

export async function install(root, ctx = {}) {
	const api = setupProps(root, { quality: ctx.quality || "high", effects: ctx.viewer ? ctx.effects !== false : true });
	return { api, update: (dt, t) => api.update(t, ctx.camera), dispose: () => api.dispose() };
}
export const applyMaterials = install;

export async function createProps({ quality = "high", url = DEFAULT_URL, effects = true } = {}) {
	const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(url);
	const api = setupProps(gltf.scene, { quality, effects });
	api.object.removeFromParent();
	return api;
}

function setupProps(root, { quality = "high", effects = true } = {}) {
	const tier = TIERS[quality] || TIERS.high;
	let object = root;
	root.traverse((o) => { if (o !== root && o.name === "props" && object === root) object = o; });
	const dyn = {}, stands = {}, sockets = {};
	const updaters = [];
	const shared = {
		time: { value: 0 },
		keyDir: { value: new THREE.Vector3(0.3, 1, 0.4).normalize() },
		keyColor: { value: new THREE.Color("#ffd2a0").multiplyScalar(1.6) },
		ambient: { value: new THREE.Color("#4a4f66").multiplyScalar(0.55) },
		boil: 1, burst: 0, burstEnd: -1, burstStart: 0, lastT: 0, wokSteam: 0, burners: {}, uBoil: { value: 1 },
	};
	// two dishes of scallions already cut, standing where the rats cut them; the dishes they fill are the director's
	object.getObjectByName("prop_scallion_dishes")?.removeFromParent();
	// the wok's food: modelled in code (dishes.js); the atlas versions read as slabs of tomato and black egg
	{
		const wok = object.getObjectByName("prop_wok");
		const box = wok?.getObjectByName("wok_contents");
		if (box && !box.getObjectByName("state_low")) { const g = new THREE.Group(); g.name = "state_low"; box.add(g); } // mostly ladled out
		for (const st of ["low", "scramble", "saucy", "final"]) {
			const g = wok?.getObjectByName("state_" + st), food = g && wokFood(st);
			if (!food) continue;
			for (const c of [...g.children]) if (c.isMesh && !/oil/.test(c.name)) g.remove(c);
			g.add(food);
		}
		for (const [name, make] of [["spider_basket", skimmerBasket], ["scrambled_egg", eggHeap], ["prop_serving_plate_merged_MAT_atlas_2", servingPlate], ["egg_bowl", eggBowl], ["compost_bowl", compostBowl], ["compost_contents", compostHeap]]) {
			const old = object.getObjectByName(name);
			if (!old?.isMesh) continue;
			const m = make(); m.name = name; // built in the parent's frame (the old mesh's own transform only undoes its quantization)
			old.parent.add(m); old.removeFromParent();
		}
		for (const c of object.getObjectByName("prop_egg_bowl")?.children || []) { c.position.x *= BOWL; c.position.z *= BOWL; if (c.name.startsWith("state_")) { c.scale.x *= BOWL; c.scale.z *= BOWL; } } // (what is in it, as wide as the bowl is now: dishes.js)
		object.updateMatrixWorld(true);
		for (const [name, kind] of [["stand_ladle", "matchbox"], ["stand_blancher", "tea"]]) {
			const stand = object.getObjectByName(name), box = new THREE.Box3(), inv = stand?.matrixWorld.clone().invert();
			stand?.traverse((o) => { if (o.isMesh) box.union(new THREE.Box3().setFromBufferAttribute(o.geometry.attributes.position).applyMatrix4(inv.clone().multiply(o.matrixWorld))); });
			if (stand && !box.isEmpty()) stand.add(standLabel(kind, box));
		}
	}
	// the roots of the spring onions stuck out below the stalks: the whole bunch stood on their tips, 8 mm above the board
	object.traverse((o) => { if (/^scal_.*_roots$/.test(o.name) && o.isMesh) { o.scale.multiply(new THREE.Vector3(0.6, 0.7, 0.62)); o.position.x += 0.0014; o.position.y += 0.0044; o.position.z *= 0.3; } });
	settleProps(object); // single pieces that hung in the air (settle.js)
	// the floor plan of the stage script (docs/contracts/stage.md): offsets on the authored places
	for (const [name, d] of Object.entries(MOVED)) { const o = object.getObjectByName(name); if (!o) continue; o.position.add(new THREE.Vector3(d[0], d[1], d[2])); if (d[3]) o.scale.multiply(new THREE.Vector3(...[d[3]].flat(), ...(d[3].length ? [] : [d[3], d[3]]))); }
	// the cooks' crate: both of them stand on it with their toes over the hob's edge, so it is wider than it was made, under a lid
	const crate = object.getObjectByName("stand_chef");
	if (crate) { crate.position.x = 0.99; crate.position.z = -0.1775; crate.scale.multiply(new THREE.Vector3(1.055, 0.824, 1.41)); const lid = crateLid(); lid.name = "stand_chef_lid"; lid.position.set(1.0101, 0.976, -0.1775); lid.scale.x = 0.93; /* (clear of the egg bowl's rim) */ object.add(lid); }
	object.traverse((o) => {
		if (o.name.startsWith("socket_")) sockets[o.name] ??= o;
		if (o.name.startsWith("state_")) o.visible = /^state_(whole|empty|raw|closed)(_\d+)?$/.test(o.name) || !o.parent.children.some((c) => /^state_(whole|empty|raw|closed)(_\d+)?$/.test(c.name));
		if (o.isMesh) {
			o.castShadow = true;
			o.receiveShadow = true;
			patchMaterial(o, shared);
		}
	});
	for (const c of [...object.children]) if (c.name.startsWith("dyn_")) dyn[c.name.slice(4)] = c;
	if (dyn.knife && !dyn.paring_knife) dyn.paring_knife = dyn.knife; // dyn_knife IS the paring knife (animation asks for it by that name)
	object.traverse((c) => {
		const m = /^stand_([a-z0-9_]+?)(_\d+)?$/.exec(c.name);
		if (m && !c.name.endsWith("_group") && !stands[m[1]]) { stands[m[1]] = c; c.userData.top = c.children.find((k) => k.name.startsWith("socket_stand_top")); }
	});
	object.updateMatrixWorld(true);
	const mergeStats = mergeStatic(object, quality);

	const disposables = [];
	const burnerListeners = new Set();
	if (effects) {
		const pot = object.getObjectByName("prop_pot");
		const stew = object.getObjectByName("prop_stew");
		const water = object.getObjectByName("prop_water");
		if (pot && stew) {
			updaters.push(makeStew(stew, tier, shared, disposables));
			updaters.push(makeSteam(stew, tier, shared, disposables, { count: tier.steam, rise: 0.36, radius: 0.075, size: [0.045, 0.19], opacity: 0.75 }));
		}
		if (pot && water) {
			const w = makeWater(water, tier, shared, disposables);
			updaters.push(w.update);
			const steam = { count: tier.steam, rise: 0.36, radius: 0.08, size: [0.045, 0.19], opacity: 0.75, intensity: () => shared.boil * shared.boil, origin: w.surfacePoint };
			updaters.push(makeSteam(water, tier, shared, disposables, steam));
			updaters.push(makeSteam(water, tier, shared, disposables, { ...steam, count: Math.round(tier.steam * 0.6), life: 1.6, rise: 0.25, opacity: 1.0, intensity: () => shared.burst }));
		}
		for (const v of ["prop_pot", "prop_wok"]) {
			const n = object.getObjectByName(v);
			if (n && flameSocket(n)) {
				shared.burners[v] = { level: v === "prop_pot" ? 1 : 0.6 };
				updaters.push(makeFlames(n, tier, shared, disposables, shared.burners[v]));
			}
		}
		const wok = object.getObjectByName("prop_wok");
		const wokSteam = wok?.getObjectByName("socket_steam");
		if (wokSteam) updaters.push(makeSteam(wokSteam, tier, shared, disposables, { count: Math.round(tier.steam * 0.4), rise: 0.2, radius: 0.05, size: [0.03, 0.11], opacity: 0.4, life: 2.8, intensity: () => shared.wokSteam }));
		const spout = object.getObjectByName("socket_kettle_spout");
		if (spout) updaters.push(makeSteam(spout, tier, shared, disposables, { count: Math.round(tier.steam * 0.25), rise: 0.14, radius: 0.004, size: [0.012, 0.06], opacity: 0.18, life: 2.4, lean: new THREE.Vector3(0.5, 1, 0.2) }));
		const mug = object.getObjectByName("socket_mug_steam");
		if (mug) updaters.push(makeSteam(mug, tier, shared, disposables, { count: Math.round(tier.steam * 0.35), rise: 0.16, radius: 0.022, size: [0.02, 0.085], opacity: 0.3, life: 3.4, lean: new THREE.Vector3(0.05, 1, 0.02) }));
		const wick = object.getObjectByName("socket_candle_flame");
		if (wick) updaters.push(makeCandle(wick, tier, shared, disposables));
	}
	object.traverse((o) => { if (o.isMesh && o.material?.name?.startsWith("HELPER_")) o.visible = false; });
	return {
		object, dyn, stands, sockets, quality,
		update(t, camera) {
			shared.time.value = t;
			shared.uBoil.value = shared.boil;
			shared.lastT = t;
			// burst is a pure function of (t - burstStart): seeking backwards/forwards gives the same frame
			if (shared.burstEnd >= 0) { const k = (t - shared.burstStart) / Math.max(0.01, shared.burstEnd); shared.burst = k >= 0 && k < 1 ? Math.sin(Math.PI * Math.min(1, k * 2.5)) * (1 - k) + (1 - k) * 0.3 : 0; }
			for (const u of updaters) u(t, camera);
		},
		setLighting({ keyDir, keyColor, ambient } = {}) {
			if (keyDir) shared.keyDir.value.copy(keyDir).normalize();
			if (keyColor) shared.keyColor.value.copy(keyColor);
			if (ambient) shared.ambient.value.copy(ambient);
		},
		makeDust: (opts) => { const p = makeDust(opts, tier, shared); disposables.push(p); return p; },
		makeShaft: (opts) => { const m = makeShaft(opts, shared); disposables.push(m); return m; },
		spawnSlice() { if (!dyn.slice) return null; const s = dyn.slice.clone(); s.name = "slice_spawn"; return s; },
		setState(node, name) {
			node = typeof node === "string" ? object.getObjectByName(node) : node;
			if (!node) return false;
			const re = new RegExp(`^state_${name}(_\\d+)?$`);
			let found = false;
			node.traverse((o) => { if (o.name.startsWith("state_") && o.parent && [...o.parent.children].some((c) => re.test(c.name))) { o.visible = re.test(o.name); found ||= o.visible; } });
			if (!found) console.warn(`[props] setState: no state_${name} under ${node.name}`);
			return found;
		},
		setLevel(node, v) {
			node = typeof node === "string" ? object.getObjectByName(node) : node;
			node?.traverse((o) => { const i = o.morphTargetDictionary?.level; if (i !== undefined) o.morphTargetInfluences[i] = THREE.MathUtils.clamp(v, 0, 1); });
		},
		setBurner(vessel, v) { const b = shared.burners[vessel]; const lv = THREE.MathUtils.clamp(v, 0, 1); if (b) b.level = lv; for (const fn of burnerListeners) fn(vessel, lv); },
		getBurner(vessel) { return shared.burners[vessel]?.level ?? 0; },
		onBurner(fn) { burnerListeners.add(fn); return () => burnerListeners.delete(fn); }, // fx.js: wok heat follows the wok burner
		setBoil(v) { shared.boil = THREE.MathUtils.clamp(v, 0, 1); },
		setWokSteam(v) { shared.wokSteam = THREE.MathUtils.clamp(v, 0, 1); },
		burstSteam(_where, seconds = 3, t0) { shared.burstEnd = seconds; shared.burstStart = t0 ?? shared.lastT ?? 0; }, // pass t0 (event time) for exact determinism
		pluckBasil(i) {
			const src = object.getObjectByName(`basil_pluck_${i}`);
			if (!src || !dyn.basil_leaf) return null;
			const leaf = dyn.basil_leaf.clone();
			src.updateWorldMatrix(true, false);
			src.matrixWorld.decompose(leaf.position, leaf.quaternion, leaf.scale);
			src.visible = false;
			return { leaf, hidden: src };
		},
		mergeStats,
		dispose() { for (const d of disposables) { d.geometry?.dispose(); d.material?.dispose(); d.removeFromParent?.(); } },
	};
}

// ------------------------------------------------------------------------------------------ materials
const SSS_PARS = `
uniform vec3 sssColor;
uniform float sssStrength;
uniform float sssWrap;
uniform float sssBack;
`;
const SSS_TERM = `
	#ifdef FOOD_SSS
	{
		float nlS = dot( geometryNormal, directLight.direction );
		float wrapD = saturate( ( nlS + sssWrap ) / ( 1.0 + sssWrap ) ) - saturate( nlS );
		float backS = pow( saturate( dot( geometryViewDir, - directLight.direction ) ), 3.0 ) * sssBack;
		reflectedLight.directDiffuse += directLight.color * sssColor * sssStrength * ( wrapD * 0.8 + backS ) * RECIPROCAL_PI;
	}
	#endif
`;
const ANCHOR = "reflectedLight.directDiffuse += irradiance * diffuseBRDF * ( 1.0 - F );";

function patchMaterial(mesh, shared) {
	const m = mesh.material;
	if (!m || m.userData.__patched) return;
	m.userData.__patched = true;
	const ex = m.userData || {};
	const name = m.name || "";
	if (name.startsWith("GLASS_")) {
		m.transparent = false;
		m.transmission = m.transmission || 1;
		m.thickness = ex.thickness ?? 0.003;
		if (ex.attenuation_color) m.attenuationColor = new THREE.Color().fromArray(ex.attenuation_color);
		m.attenuationDistance = ex.attenuation_distance ?? Infinity;
		m.roughness = Math.max(m.roughness, 0.03);
		m.envMapIntensity = 1.2;
		mesh.castShadow = false;
		return;
	}
	if (name.startsWith("PAINT_") || name.startsWith("PAPER_jar_label")) mesh.castShadow = false;
	if (name.startsWith("FOOD_") && (m.isMeshPhysicalMaterial || m.isMeshStandardMaterial)) {
		// Food look (SPEC §23, appetising + stylised): wrapped-diffuse SSS where extras.sss is set, and a
		// saturation lift on the lit colour (extras.food_sat, default 1.35) so yolk-yellow and tomato-red survive
		// the AgX grade, which otherwise pulls bright warm albedos toward beige/peach.
		const sss = !!ex.sss && THREE.ShaderChunk.lights_physical_pars_fragment.includes(ANCHOR);
		const col = new THREE.Color().fromArray(ex.sss || [0, 0, 0]);
		const strength = ex.sss_strength ?? 0.5;
		const translucent = ex.translucent ? 1.2 : 0.5;
		const sat = ex.food_sat ?? 1.35;
		const gain = new THREE.Vector3().fromArray(ex.food_gain || [1, 1, 1]); // per-channel lit-colour gain (egg: keep yolk yellow under the warm kitchen light)
		m.defines = { ...(m.defines || {}), ...(sss ? { FOOD_SSS: "" } : {}) };
		m.onBeforeCompile = (sh) => {
			sh.uniforms.sssColor = { value: col };
			sh.uniforms.sssStrength = { value: strength };
			sh.uniforms.sssWrap = { value: 0.6 };
			sh.uniforms.sssBack = { value: translucent };
			sh.uniforms.foodSat = { value: sat };
			sh.uniforms.foodGain = { value: gain };
			let fs = SSS_PARS + "uniform float foodSat;\nuniform vec3 foodGain;\n" + sh.fragmentShader;
			if (sss) fs = fs.replace("#include <lights_physical_pars_fragment>", THREE.ShaderChunk.lights_physical_pars_fragment.replace(ANCHOR, ANCHOR + SSS_TERM));
			fs = fs.replace("#include <opaque_fragment>", "outgoingLight *= foodGain;\noutgoingLight = max( mix( vec3( dot( outgoingLight, vec3( 0.2126, 0.7152, 0.0722 ) ) ), outgoingLight, foodSat ), 0.0 );\n#include <opaque_fragment>");
			sh.fragmentShader = fs;
		};
		m.customProgramCacheKey = () => (sss ? "food_sss" : "food");
	}
}

// ------------------------------------------------------------------------------------------ noise GLSL
const NOISE = `
vec3 hash33(vec3 p){ p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx) * 2.0 - 1.0; }
float gnoise(vec3 p){
	vec3 i = floor(p), f = fract(p); vec3 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	return mix(mix(mix(dot(hash33(i), f), dot(hash33(i + vec3(1,0,0)), f - vec3(1,0,0)), u.x),
	               mix(dot(hash33(i + vec3(0,1,0)), f - vec3(0,1,0)), dot(hash33(i + vec3(1,1,0)), f - vec3(1,1,0)), u.x), u.y),
	           mix(mix(dot(hash33(i + vec3(0,0,1)), f - vec3(0,0,1)), dot(hash33(i + vec3(1,0,1)), f - vec3(1,0,1)), u.x),
	               mix(dot(hash33(i + vec3(0,1,1)), f - vec3(0,1,1)), dot(hash33(i + vec3(1,1,1)), f - vec3(1,1,1)), u.x), u.y), u.z);
}
float fbm3(vec3 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 5; i++) { s += a * gnoise(p); p = p * 2.03 + vec3(1.7, -2.3, 0.9); a *= 0.5; } return s; }
`;

function hash(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }

// ------------------------------------------------------------------------------------------ stew
function stewHeight(x, z, t, bub) {
	let h = 0.0009 * Math.sin(x * 58 + t * 1.1) * Math.sin(z * 51 - t * 0.9) + 0.0006 * Math.sin((x + z) * 95 + t * 1.9) + 0.0004 * Math.sin((x - z) * 140 - t * 2.6);
	for (const b of bub) {
		const d = Math.hypot(x - b.x, z - b.z);
		h += b.swell * 0.0018 * Math.exp(-(d * d) / 0.00006);
		if (b.age > 0) h += 0.0006 * Math.exp(-b.age * 2.5) * Math.sin(d * 900 - b.age * 30) * Math.exp(-d * 40);
	}
	return h;
}

function makeStew(stew, tier, shared, disposables) {
	const surf = stew.getObjectByName("stew_surface");
	const R = stew.userData.radius || 0.105;
	const NB = 6;
	const bubU = { value: Array.from({ length: NB }, () => new THREE.Vector4(0, 0, -10, 0)) };
	if (surf) {
		const m = surf.material;
		m.onBeforeCompile = (sh) => {
			sh.uniforms.uTime = shared.time;
			sh.uniforms.uBub = bubU;
			sh.vertexShader = `uniform float uTime; uniform vec4 uBub[${NB}];
float stewH(vec2 p){
	float h = 0.0009 * sin(p.x * 58.0 + uTime * 1.1) * sin(p.y * 51.0 - uTime * 0.9) + 0.0006 * sin((p.x + p.y) * 95.0 + uTime * 1.9) + 0.0004 * sin((p.x - p.y) * 140.0 - uTime * 2.6);
	for (int i = 0; i < ${NB}; i++) {
		vec4 b = uBub[i]; float d = length(p - b.xy);
		h += b.w * 0.0018 * exp(-(d * d) / 0.00006);
		float age = uTime - b.z;
		if (age > 0.0 && age < 3.0) h += 0.0006 * exp(-age * 2.5) * sin(d * 900.0 - age * 30.0) * exp(-d * 40.0);
	}
	return h * smoothstep(${R.toFixed(4)}, ${(R * 0.82).toFixed(4)}, length(p));
}
` + sh.vertexShader
				.replace("#include <beginnormal_vertex>", `
	vec2 sp = position.xz; float e = 0.0012;
	float h0 = stewH(sp), hx = stewH(sp + vec2(e, 0.0)), hz = stewH(sp + vec2(0.0, e));
	vec3 objectNormal = normalize(vec3(-(hx - h0) / e, 1.0, -(hz - h0) / e));
	#ifdef USE_TANGENT
		vec3 objectTangent = vec3( tangent.xyz );
	#endif`)
				.replace("#include <begin_vertex>", "vec3 transformed = vec3(position.x, position.y + h0, position.z);");
		};
		m.customProgramCacheKey = () => "stew_surface";
	}
	// bubbles: small glossy domes that swell and pop (ripple handled in the surface shader)
	const bubbleMat = new THREE.MeshPhysicalMaterial({ color: "#7a1e08", roughness: 0.08, clearcoat: 1, clearcoatRoughness: 0.03, transparent: true, opacity: 0.92 });
	const bubbleGeo = new THREE.SphereGeometry(1, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2);
	const bubbles = new THREE.InstancedMesh(bubbleGeo, bubbleMat, tier.bubbles);
	bubbles.name = "stew_bubbles";
	bubbles.frustumCulled = false;
	stew.add(bubbles);
	disposables.push(bubbles);
	const chunks = stew.children.filter((c) => c.name.startsWith("chunk_"));
	for (const c of chunks) c.userData.base = { p: c.position.clone(), q: c.quaternion.clone(), s: hash(c.id) * 10 };
	const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sv = new THREE.Vector3(), pv = new THREE.Vector3();
	const eul = new THREE.Euler();
	return (t) => {
		const bub = [];
		for (let i = 0; i < tier.bubbles; i++) {
			const period = 2.2 + hash(i * 3.1) * 2.6;
			const cyc = Math.floor((t + hash(i) * period) / period);
			const ph = ((t + hash(i) * period) % period) / period;
			const a = hash(cyc * 7.7 + i) * Math.PI * 2, r = Math.sqrt(hash(cyc * 3.3 + i * 1.7)) * R * 0.78;
			const x = Math.cos(a) * r, z = Math.sin(a) * r;
			const grow = ph < 0.55 ? Math.pow(ph / 0.55, 1.6) : ph < 0.62 ? 1 : 0;
			const rad = (0.0035 + 0.004 * hash(cyc + i * 9.1)) * grow;
			const popT = t - (ph - 0.62) * period;
			const b = { x, z, swell: grow, age: ph >= 0.62 ? (ph - 0.62) * period : -1 };
			bub.push(b);
			if (i < NB) bubU.value[i].set(x, z, ph >= 0.62 ? popT : -10, grow);
			const y = stewHeight(x, z, t, []) - rad * 0.25;
			m4.compose(pv.set(x, y, z), q.identity(), sv.set(rad, rad * 0.85, rad));
			bubbles.setMatrixAt(i, rad > 1e-4 ? m4 : m4.makeScale(0, 0, 0));
		}
		bubbles.instanceMatrix.needsUpdate = true;
		for (const c of chunks) {
			const b = c.userData.base;
			const h = stewHeight(b.p.x, b.p.z, t, bub);
			c.position.set(b.p.x + 0.0012 * Math.sin(t * 0.35 + b.s), b.p.y + h + 0.0006 * Math.sin(t * 1.3 + b.s * 2), b.p.z + 0.0012 * Math.cos(t * 0.3 + b.s));
			eul.set(0.06 * Math.sin(t * 0.9 + b.s), 0.15 * Math.sin(t * 0.21 + b.s), 0.06 * Math.cos(t * 0.8 + b.s * 1.3));
			c.quaternion.copy(b.q).multiply(q.setFromEuler(eul));
		}
	};
}

// ------------------------------------------------------------------------------------------ boiling water
function makeWater(water, tier, shared, disposables) {
	const surf = water.getObjectByName("water_surface");
	const R = water.userData.radius || 0.105, z0 = water.userData.z_low ?? 0.03, z1 = water.userData.z_full ?? 0.125;
	if (surf) {
		const m = surf.material;
		m.transmission = 0.92; m.thickness = 0.02; m.ior = 1.33; m.roughness = 0.03; m.color.set("#f2f6f6"); m.envMapIntensity = 1.6; m.specularIntensity = 1;
		m.attenuationColor = new THREE.Color(0.9, 0.95, 0.94); m.attenuationDistance = 1.5;
		m.onBeforeCompile = (sh) => {
			sh.uniforms.uTime = shared.time;
			sh.uniforms.uBoil = shared.uBoil;
			sh.vertexShader = "uniform float uTime; uniform float uBoil; varying vec3 vObjP;\n" + sh.vertexShader.replace("#include <begin_vertex>", `#include <begin_vertex>
	vObjP = position;
	float edge = smoothstep(${R.toFixed(4)}, ${(R * 0.8).toFixed(4)}, length(position.xz));
	transformed.y += edge * uBoil * (0.0012 * sin(position.x * 140.0 + uTime * 9.0) * sin(position.z * 120.0 - uTime * 8.0) + 0.0008 * sin((position.x + position.z) * 260.0 + uTime * 17.0));`);
			sh.fragmentShader = "uniform float uTime; uniform float uBoil; varying vec3 vObjP;\n" + NOISE + sh.fragmentShader.replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
	{
		vec3 q = vec3(vObjP.xz * 22.0, uTime * (1.0 + 2.5 * uBoil));
		float e = 0.05;
		float n0 = fbm3(q), nx = fbm3(q + vec3(e, 0.0, 0.0)), nz = fbm3(q + vec3(0.0, e, 0.0));
		vec3 bump = vec3(nx - n0, 0.0, nz - n0) / e * (0.02 + 0.12 * uBoil);
		normal = normalize(normal - (viewMatrix * vec4(bump.x, 0.0, bump.z, 0.0)).xyz);
	}`);
		};
		m.customProgramCacheKey = () => "boil_water";
	}
	// boil bubbles: small bright domes that pop quickly
	const nb = tier.bubbles * 5;
	const geo = new THREE.SphereGeometry(1, 12, 6, 0, Math.PI * 2, 0, Math.PI / 2);
	const mat = new THREE.MeshPhysicalMaterial({ color: "#f4f8f8", roughness: 0.03, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.02, transparent: true, opacity: 0.55, envMapIntensity: 2.0 });
	const bubbles = new THREE.InstancedMesh(geo, mat, nb);
	bubbles.name = "fx_boil_bubbles";
	bubbles.frustumCulled = false;
	water.add(bubbles);
	disposables.push(bubbles);
	const m4 = new THREE.Matrix4(), p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
	const level = () => { const i = surf?.morphTargetDictionary?.level; return i === undefined ? 1 : surf.morphTargetInfluences[i]; };
	const surfacePoint = (out) => { water.updateWorldMatrix(true, false); return out.set(0, z0 + (z1 - z0) * level() + 0.004, 0).applyMatrix4(water.matrixWorld); };
	return {
		surfacePoint,
		update(t) {
			const y = z0 + (z1 - z0) * level();
			const boil = shared.boil;
			for (let i = 0; i < nb; i++) {
				const period = 0.5 + hash(i * 1.7) * 0.9;
				const cyc = Math.floor((t + hash(i) * period) / period);
				const ph = ((t + hash(i) * period) % period) / period;
				const a = hash(cyc * 5.1 + i) * Math.PI * 2, r = Math.sqrt(hash(cyc * 2.9 + i * 1.3)) * R * 0.85;
				const on = hash(i * 9.7) < boil;
				const rad = on ? (0.002 + 0.0035 * hash(cyc + i)) * Math.sin(Math.PI * Math.min(1, ph * 1.2)) : 0;
				m4.compose(p.set(Math.cos(a) * r, y - rad * 0.3, Math.sin(a) * r), q, sc.set(rad, rad * 0.8, rad));
				bubbles.setMatrixAt(i, m4);
			}
			bubbles.instanceMatrix.needsUpdate = true;
		},
	};
}

// ------------------------------------------------------------------------------------------ steam
// 2026-12-16 (render perf): the steam's two 5-octave procedural fbm3 per fragment (~80 hashes) were the single biggest
// cost at the close framings (308 ms of the window bookmark's scene pass in SwiftShader). They are now read from one
// small periodic 3D texture (64^3 R8, 256 KB): R = octaves 1..4 of the same gradient noise (amplitudes .5 .. .0625,
// frequency x2 per octave, period 4 noise units = 16 texels per unit), one fetch per fbm. Octave 5 (amplitude .03) is
// dropped. Built once on the CPU and shared by every steam emitter.
const STEAM_NOISE = { P: 4, N: 64 };
let _steamNoise = null;
function steamNoiseTexture() {
	if (_steamNoise) return _steamNoise;
	const { P, N } = STEAM_NOISE;
	const fr = (x) => x - Math.floor(x);
	// gradients on the integer lattice, periodic in each axis (period = P * f lattice cells for octave frequency f)
	const grads = (per) => {
		const g = new Float32Array(per * per * per * 3);
		for (let z = 0; z < per; z++) for (let y = 0; y < per; y++) for (let x = 0; x < per; x++) {
			// hash33 as in the shader (vec3 -> [-1, 1]^3)
			let px = fr(x * 0.1031), py = fr(y * 0.103), pz = fr(z * 0.0973);
			const d = px * (py + 33.33) + py * (px + 33.33) + pz * (pz + 33.33); // dot(p, p.yxz + 33.33)
			px += d; py += d; pz += d;
			const i = ((z * per + y) * per + x) * 3;
			g[i] = fr((px + py) * pz) * 2 - 1; g[i + 1] = fr((px + px) * py) * 2 - 1; g[i + 2] = fr((py + px) * px) * 2 - 1;
		}
		return g;
	};
	const q5 = (t) => t * t * t * (t * (t * 6 - 15) + 10);
	const data = new Uint8Array(N * N * N), sum = new Float64Array(N * N * N);
	const k = P / N;
	for (let j = 0, f = 1, a = 0.5; j < 4; j++, f *= 2, a *= 0.5) {
		const per = P * f, g = grads(per), axis = (off) => { const A = { a: new Int32Array(N), b: new Int32Array(N), f: new Float64Array(N), u: new Float64Array(N) }; for (let i = 0; i < N; i++) { const x = i * k * f + off * j, l = Math.floor(x); A.a[i] = l % per; A.b[i] = (l + 1) % per; A.f[i] = x - l; A.u[i] = q5(x - l); } return A; };
		const X = axis(0.37), Y = axis(0.71), Z = axis(0.13), Xa = X.a, Xb = X.b, Xf = X.f, Xu = X.u;
		for (let z = 0; z < N; z++) for (let y = 0; y < N; y++) for (let c = 0; c < 4; c++) { // four edges along x, each with its share
			const up = c & 1, on = c >> 1, dy = Y.f[y] - up, dz = Z.f[z] - on, w = a * (up ? Y.u[y] : 1 - Y.u[y]) * (on ? Z.u[z] : 1 - Z.u[z]), r = ((on ? Z.b[z] : Z.a[z]) * per + (up ? Y.b[y] : Y.a[y])) * per;
			for (let x = 0, o = (z * N + y) * N; x < N; x++, o++) {
				const i = (r + Xa[x]) * 3, e = (r + Xb[x]) * 3, fx = Xf[x], h = g[i] * fx + g[i + 1] * dy + g[i + 2] * dz;
				sum[o] += w * (h + (g[e] * (fx - 1) + g[e + 1] * dy + g[e + 2] * dz - h) * Xu[x]);
			}
		}
	}
	for (let o = 0; o < data.length; o++) data[o] = Math.max(0, Math.min(255, Math.round((sum[o] + 0.5) * 255))); // |v| < 0.45: [-0.5, 0.5] in 8 bits
	const tex = new THREE.Data3DTexture(data, N, N, N);
	tex.format = THREE.RedFormat; tex.type = THREE.UnsignedByteType;
	tex.minFilter = tex.magFilter = THREE.LinearFilter;
	tex.wrapS = tex.wrapT = tex.wrapR = THREE.RepeatWrapping;
	tex.unpackAlignment = 1; tex.generateMipmaps = false; tex.needsUpdate = true;
	return (_steamNoise = tex);
}
const STEAM_FBM = `
uniform highp sampler3D tNoise;
float snz(vec3 p){ return texture(tNoise, p * ${(1 / STEAM_NOISE.P).toFixed(6)}).r - 0.5; }
// (octaves at 1, 2, 4, 8 baked in; the procedural fbm3 used 2.03 per octave and a 5th octave of amplitude .03)
#define sfbm snz
`;
function makeSteam(anchor, tier, shared, disposables, o) {
	const count = Math.max(4, o.count);
	const life = o.life || 4.2;
	const geo = new THREE.InstancedBufferGeometry();
	// an octagon around the unit disc (the shader discards r > 1): 17% fewer fragments than the square
	const oct = [], R8 = 1 / Math.cos(Math.PI / 8);
	for (let i = 0; i < 8; i++) { const a = ((i + 0.5) / 8) * Math.PI * 2; oct.push(Math.cos(a) * R8, Math.sin(a) * R8, 0); }
	geo.setAttribute("position", new THREE.Float32BufferAttribute(oct, 3));
	geo.setIndex([0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5, 0, 5, 6, 0, 6, 7]);
	const seeds = new Float32Array(count);
	for (let i = 0; i < count; i++) seeds[i] = (i + hash(i * 1.37) * 0.8) / count;
	geo.setAttribute("seed", new THREE.InstancedBufferAttribute(seeds, 1));
	geo.instanceCount = count;
	const mat = new THREE.ShaderMaterial({
		transparent: true, depthWrite: false, blending: THREE.NormalBlending, premultipliedAlpha: true,
		uniforms: {
			uTime: shared.time, keyDir: shared.keyDir, keyColor: shared.keyColor, ambient: shared.ambient,
			uOrigin: { value: new THREE.Vector3() }, uLife: { value: life }, uRise: { value: o.rise }, uRad: { value: o.radius },
			uSize: { value: new THREE.Vector2(...o.size) }, uOpacity: { value: o.opacity }, uLean: { value: (o.lean || new THREE.Vector3(0.15, 1, 0.05)).clone().normalize() },
			tNoise: { value: steamNoiseTexture() },
		},
		vertexShader: `
			attribute float seed; uniform float uTime, uLife, uRise, uRad, uOpacity; uniform vec2 uSize; uniform vec3 uOrigin, uLean;
			varying vec2 vUv; varying float vA; varying float vSeed; varying vec3 vWorld;
			float h1(float n){ return fract(sin(n * 127.1) * 43758.5453); }
			void main(){
				float age = fract(uTime / uLife + seed);
				float cyc = floor(uTime / uLife + seed);
				float s2 = seed * 17.0 + cyc * 3.7;
				float a = h1(s2) * 6.2832, r = sqrt(h1(s2 + 1.3)) * uRad;
				vec3 base = uOrigin + vec3(cos(a) * r, 0.0, sin(a) * r);
				float rise = uRise * (1.0 - pow(1.0 - age, 1.7));
				vec3 p = base + uLean * rise;
				p.x += (sin(uTime * 0.7 + s2 * 5.0 + rise * 14.0) * 0.6 + sin(uTime * 1.3 + s2 * 2.0 + rise * 31.0) * 0.3) * 0.035 * age;
				p.z += (cos(uTime * 0.6 + s2 * 4.0 + rise * 12.0) * 0.6 + sin(uTime * 1.1 + s2 + rise * 27.0) * 0.3) * 0.035 * age;
				float size = mix(uSize.x, uSize.y, pow(age, 0.8)) * (0.8 + 0.4 * h1(s2 + 2.0));
				float rot = h1(s2 + 3.0) * 6.28 + uTime * (h1(s2 + 4.0) - 0.5) * 0.6;
				vec2 c = position.xy; c = mat2(cos(rot), -sin(rot), sin(rot), cos(rot)) * c;
				vec3 right = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]);
				vec3 up = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
				vec3 wp = p + (right * c.x + up * c.y) * size;
				vWorld = wp;
				vUv = position.xy;
				vSeed = s2;
				vA = smoothstep(0.08, 0.3, age) * (1.0 - smoothstep(0.5, 1.0, age)) * uOpacity;
				gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
				if (vA < 0.004) gl_Position = vec4(2.0, 2.0, 2.0, 1.0); // a (nearly) faded puff: off-screen, no fragments
			}`,
		fragmentShader: STEAM_FBM + `
			uniform float uTime; uniform vec3 keyDir, keyColor, ambient;
			varying vec2 vUv; varying float vA; varying float vSeed; varying vec3 vWorld;
			void main(){
				float r = length(vUv);
				if (r > 1.0) discard;
				float n = sfbm(vec3(vUv * 1.4 + vSeed, uTime * 0.25 + vSeed * 0.37));
				if (r + n * 0.7 >= 1.0) discard; // d below is 0 there
				float n2 = sfbm(vec3(vUv * 3.1 - vSeed, uTime * 0.4));
				float d = smoothstep(1.0, 0.1, r + n * 0.7) * smoothstep(-0.1, 0.5, n2 + 0.12);
				d = pow(d, 1.8);
				vec3 V = normalize(cameraPosition - vWorld);
				float fwd = pow(max(dot(-V, keyDir), 0.0), 4.0);
				vec3 col = ambient * 1.4 + keyColor * (0.45 + 1.8 * fwd) + vec3(0.05, 0.04, 0.03);
				float a = d * vA;
				gl_FragColor = vec4(col * a, a);
			}`,
	});
	const mesh = new THREE.Mesh(geo, mat);
	mesh.name = "fx_steam";
	mesh.frustumCulled = false;
	mesh.renderOrder = 10;
	anchor.add(mesh); // the shader works in world space (uOrigin); the mesh transform is unused
	disposables.push(mesh);
	const base = o.opacity;
	return () => {
		if (o.origin) o.origin(mat.uniforms.uOrigin.value); else anchor.getWorldPosition(mat.uniforms.uOrigin.value);
		const k = o.intensity ? o.intensity() : 1;
		mat.uniforms.uOpacity.value = base * k;
		mesh.visible = k > 0.002;
	};
}

// ------------------------------------------------------------------------------------------ flames
// (GLTFLoader renames the second node of a name: the wok's is "socket_flame_1", so the wok never had a flame)
function flameSocket(root) { let f = null; root.traverse((o) => { if (!f && /^socket_flame(_\d+)?$/.test(o.name)) f = o; }); return f; }
function makeFlames(pot, tier, shared, disposables, burner = { level: 1 }) {
	const sock = flameSocket(pot);
	const anchor = sock || pot;
	const ringR = anchor.userData.ring_radius ?? 0.038;
	const n = tier.flames;
	const geo = new THREE.InstancedBufferGeometry();
	geo.setAttribute("position", new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3));
	geo.setIndex([0, 1, 2, 0, 2, 3]);
	const ang = new Float32Array(n);
	for (let i = 0; i < n; i++) ang[i] = (i / n) * Math.PI * 2;
	geo.setAttribute("ang", new THREE.InstancedBufferAttribute(ang, 1));
	geo.instanceCount = n;
	const mat = new THREE.ShaderMaterial({
		transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
		uniforms: { uTime: shared.time, uR: { value: ringR }, uLen: { value: 0.02 }, uW: { value: 0.0045 }, uLevel: { value: 1 } },
		vertexShader: `
			attribute float ang; uniform float uTime, uR, uLen, uW, uLevel; varying vec2 vUv; varying float vF;
			float h1(float n){ return fract(sin(n * 127.1) * 43758.5453); }
			void main(){
				vec3 out_ = vec3(cos(ang), 0.0, sin(ang));
				vec3 base = out_ * uR;
				float fl = 0.82 + 0.18 * sin(uTime * 23.0 + ang * 7.0) * sin(uTime * 13.7 + ang * 3.0) + 0.08 * sin(uTime * 41.0 + ang * 11.0);
				vF = fl;
				vec3 dir = normalize(out_ * 0.85 + vec3(0.0, 1.0, 0.0) * 0.55);
				// flames flatten outward under the pot bottom
				float L = uLen * fl * (0.25 + 0.75 * uLevel) * step(0.01, uLevel);
				vec3 wBase = (modelMatrix * vec4(base, 1.0)).xyz;
				vec3 wDir = normalize(mat3(modelMatrix) * dir);
				vec3 V = normalize(cameraPosition - wBase);
				vec3 side = normalize(cross(wDir, V));
				float y = position.y;
				float bend = y * y * 0.35;
				vec3 wp = wBase + wDir * y * L + vec3(0.0, -1.0, 0.0) * 0.0 + normalize(mat3(modelMatrix) * out_) * bend * L * 0.4 + side * position.x * uW;
				vUv = vec2(position.x, y);
				gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
			}`,
		fragmentShader: `
			varying vec2 vUv; varying float vF;
			void main(){
				float y = vUv.y;
				float w = sin(3.1416 * pow(y, 0.55)) * (1.0 - y * 0.35);
				float x = abs(vUv.x) / max(w, 0.02);
				if (x > 1.0) discard;
				float body = (1.0 - x * x) * smoothstep(1.0, 0.55, y);
				float core = (1.0 - smoothstep(0.0, 0.55, x)) * smoothstep(0.75, 0.05, y) * smoothstep(0.0, 0.08, y);
				vec3 c = vec3(0.10, 0.22, 1.0) * body * 1.3 + vec3(0.35, 0.75, 1.0) * core * 2.2;
				c += vec3(0.5, 0.1, 0.6) * smoothstep(0.6, 1.0, y) * body * 0.4;
				gl_FragColor = vec4(c * vF, 1.0);
			}`,
	});
	const mesh = new THREE.Mesh(geo, mat);
	mesh.name = "fx_flames";
	mesh.frustumCulled = false;
	mesh.renderOrder = 11;
	if (!sock) mesh.position.set(0, -0.012, 0);
	anchor.add(mesh);
	disposables.push(mesh);
	const light = new THREE.PointLight("#3b6bff", 0.05, 0.06, 2); // short reach: lights the grate/cooktop, not the vessel interior
	light.name = "fx_flame_light";
	light.position.set(0, 0.004, 0);
	anchor.add(light);
	return (t) => {
		mat.uniforms.uLevel.value = burner.level;
		mesh.visible = burner.level > 0.01;
		light.intensity = (0.045 + 0.012 * Math.sin(t * 17) * Math.sin(t * 7.3)) * burner.level;
	};
}

// ------------------------------------------------------------------------------------------ candle
function makeCandle(wick, tier, shared, disposables) {
	const geo = new THREE.PlaneGeometry(1, 1, 1, 8).translate(0, 0.5, 0);
	const mat = new THREE.ShaderMaterial({
		transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
		uniforms: { uTime: shared.time, uH: { value: 0.026 }, uW: { value: 0.0085 } },
		vertexShader: `
			uniform float uTime, uH, uW; varying vec2 vUv;
			void main(){
				float fl = 1.0 + 0.08 * sin(uTime * 11.0) * sin(uTime * 7.3) + 0.05 * sin(uTime * 23.0);
				float y = position.y;
				vec3 base = (modelMatrix * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
				vec3 right = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]);
				vec3 sway = vec3(sin(uTime * 1.7) * 0.7 + sin(uTime * 4.1) * 0.3, 0.0, cos(uTime * 1.3)) * 0.0012 * y * y;
				vec3 wp = base + vec3(0.0, y * uH * fl, 0.0) + right * position.x * uW + sway;
				vUv = vec2(position.x * 2.0, y);
				gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
			}`,
		fragmentShader: `
			varying vec2 vUv;
			void main(){
				float y = vUv.y;
				float w = pow(sin(3.1416 * pow(y, 0.65)), 0.9) * (1.0 - 0.25 * y);
				float x = abs(vUv.x) / max(w, 0.01);
				float body = smoothstep(1.0, 0.2, x) * smoothstep(1.0, 0.75, y);
				float core = smoothstep(0.5, 0.0, x) * smoothstep(0.55, 0.15, y) * smoothstep(0.0, 0.12, y);
				float blue = smoothstep(0.25, 0.0, y) * smoothstep(1.0, 0.3, x);
				vec3 c = vec3(1.0, 0.55, 0.16) * body * 1.6 + vec3(1.0, 0.92, 0.7) * core * 2.2 + vec3(0.15, 0.25, 0.9) * blue * 0.6;
				gl_FragColor = vec4(c, 1.0);
			}`,
	});
	const flame = new THREE.Mesh(geo, mat);
	flame.name = "fx_candle_flame";
	flame.frustumCulled = false;
	flame.renderOrder = 13;
	wick.add(flame);
	disposables.push(flame);
	// soft glow halo
	const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture(), color: "#ffb060", transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.35 }));
	halo.scale.set(0.06, 0.06, 1);
	halo.position.y = 0.012;
	halo.name = "fx_candle_glow";
	wick.add(halo);
	disposables.push(halo);
	let light = null;
	if (tier.lights) {
		light = new THREE.PointLight("#ffa04a", 0.15, 1.2, 2);
		light.name = "fx_candle_light";
		light.position.set(0, 0.04, 0.01); // above the votive rim so the wax is not blown out
		wick.add(light);
	}
	return (t) => {
		const f = 1 + 0.12 * Math.sin(t * 11) * Math.sin(t * 7.3) + 0.06 * Math.sin(t * 23 + 1.3);
		if (light) light.intensity = 0.15 * f;
		halo.material.opacity = 0.14 * f;
	};
}

let _glow = null;
function glowTexture() {
	if (_glow) return _glow;
	const c = document.createElement("canvas");
	c.width = c.height = 64;
	const g = c.getContext("2d");
	const r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
	r.addColorStop(0, "rgba(255,255,255,1)");
	r.addColorStop(0.25, "rgba(255,255,255,0.35)");
	r.addColorStop(1, "rgba(255,255,255,0)");
	g.fillStyle = r;
	g.fillRect(0, 0, 64, 64);
	_glow = new THREE.CanvasTexture(c);
	return _glow;
}

// ------------------------------------------------------------------------------------------ dust & shafts
function makeDust({ box = new THREE.Box3(new THREE.Vector3(-1.5, 0.95, -0.65), new THREE.Vector3(1.5, 2.6, 0.6)), count = 600, size = 0.0016, color = "#ffe6c4", beam = null } = {}, tier, shared) {
	count = Math.round(count * tier.dust);
	const geo = new THREE.BufferGeometry();
	const pos = new Float32Array(count * 3), seed = new Float32Array(count);
	const sz = box.getSize(new THREE.Vector3());
	for (let i = 0; i < count; i++) {
		pos[i * 3] = box.min.x + hash(i * 1.1) * sz.x;
		pos[i * 3 + 1] = box.min.y + hash(i * 2.3 + 4) * sz.y;
		pos[i * 3 + 2] = box.min.z + hash(i * 3.7 + 9) * sz.z;
		seed[i] = hash(i * 7.9);
	}
	geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
	geo.setAttribute("seed", new THREE.BufferAttribute(seed, 1));
	const mat = new THREE.ShaderMaterial({
		transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
		uniforms: {
			uTime: shared.time, uColor: { value: new THREE.Color(color) }, uSize: { value: size }, uScale: { value: 800 },
			uBoxMin: { value: box.min.clone() }, uBoxSize: { value: sz },
			uBeamO: { value: beam ? beam.origin.clone() : new THREE.Vector3() }, uBeamD: { value: beam ? beam.dir.clone().normalize() : new THREE.Vector3(0, -1, 0) }, uBeamR: { value: beam ? beam.radius : -1 },
		},
		vertexShader: `
			attribute float seed; uniform float uTime, uSize, uScale, uBeamR; uniform vec3 uBoxMin, uBoxSize, uBeamO, uBeamD; varying float vB;
			void main(){
				vec3 p = position;
				p += vec3(sin(uTime * 0.11 + seed * 40.0), sin(uTime * 0.07 + seed * 13.0) * 0.6 + uTime * 0.004, cos(uTime * 0.09 + seed * 27.0)) * 0.06;
				p = uBoxMin + mod(p - uBoxMin, uBoxSize);
				vec4 mv = viewMatrix * vec4(p, 1.0);
				float tw = 0.55 + 0.45 * sin(uTime * (0.8 + seed * 2.0) + seed * 50.0);
				float inBeam = 1.0;
				if (uBeamR > 0.0) { vec3 d = p - uBeamO; float t = dot(d, uBeamD); float r = length(d - uBeamD * t); inBeam = 0.12 + smoothstep(uBeamR, uBeamR * 0.4, r) * step(0.0, t); }
				vB = tw * inBeam;
				gl_PointSize = max(1.0, uSize * uScale / -mv.z * (0.6 + seed));
				gl_Position = projectionMatrix * mv;
			}`,
		fragmentShader: `
			uniform vec3 uColor; varying float vB;
			void main(){ float r = length(gl_PointCoord - 0.5) * 2.0; float a = smoothstep(1.0, 0.0, r); gl_FragColor = vec4(uColor * a * vB * 0.5, 1.0); }`,
	});
	const pts = new THREE.Points(geo, mat);
	pts.name = "fx_dust";
	pts.frustumCulled = false;
	pts.onBeforeRender = (r) => { mat.uniforms.uScale.value = r.getSize(new THREE.Vector2()).y * 0.9; };
	return pts;
}

function makeShaft({ from, to, radius0 = 0.15, radius1 = 0.6, color = "#ffd8a8", intensity = 0.08 } = {}, shared) {
	const dir = new THREE.Vector3().subVectors(to, from);
	const len = dir.length();
	const geo = new THREE.CylinderGeometry(radius0, radius1, len, 48, 16, true);
	geo.translate(0, -len / 2, 0);
	const mat = new THREE.ShaderMaterial({
		transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
		uniforms: { uTime: shared.time, uColor: { value: new THREE.Color(color) }, uI: { value: intensity }, uLen: { value: len } },
		vertexShader: `varying vec3 vN; varying vec3 vW; varying float vY; uniform float uLen;
			void main(){ vY = -position.y / uLen; vN = normalize(mat3(modelMatrix) * normal); vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
		fragmentShader: NOISE + `uniform float uTime, uI; uniform vec3 uColor; varying vec3 vN; varying vec3 vW; varying float vY;
			void main(){
				vec3 V = normalize(cameraPosition - vW);
				float edge = pow(abs(dot(normalize(vN), V)), 1.5);
				float n = 0.75 + 0.25 * fbm3(vW * 3.0 + vec3(0.0, uTime * 0.05, uTime * 0.03));
				float a = edge * smoothstep(0.0, 0.15, vY) * (1.0 - smoothstep(0.55, 1.0, vY)) * n * uI;
				gl_FragColor = vec4(uColor * a, 1.0);
			}`,
	});
	const m = new THREE.Mesh(geo, mat);
	m.name = "fx_shaft";
	m.position.copy(from);
	m.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), dir.normalize());
	m.renderOrder = 12;
	return m;
}

// ------------------------------------------------------------------------------------------ draw-call merging
// Static props are merged at load (perf budget: props <= 60 draws on low). Never merged: dyn_* (the director moves
// them), state_* subtrees (toggled), meshes with morphs, children-bearing meshes (sockets ride them), lids/doors/
// flaps (animated), GLASS_/LIQUID_/HELPER_/emissive/transparent materials, and anything under a node with
// userData.rides_on (fridge doors). high/medium: one mesh per material per prop. low: textures are flattened to
// vertex colour (material.color x extras.avg_color); pure dressing merges into ONE mesh, other props into one each.
export const MOVED = {
	prop_oil: [0.935, 0, 0],
	prop_pot: [0, 0.0072, 0.02], // it stood 8 mm in the backguard, and 7 mm in the bars it stands on
	prop_board: [0.925, 0, 0.135, [1, 1, 1.08]], // (wide enough for the rumps of those who work on it) the tomato board, beside the cooks' crate
	stand_reader: [-0.053, 0, -0.168], // with the recipe card, against the back wall
	prop_ice_bath: [-0.76, 0, -0.01], // beside the rats who peel what was in it
	prop_candle: [-0.548, 0.0795, -0.12], // on the window sill
	prop_crock: [0.002, 0, 0.0125], // off the counter's upstand
	prop_wok: [0, -0.002, 0], // down on its bars
	stand_noodle_cook: [0, 0, 0.0185, [1.25, 1.17, 1.25]], // (wide enough for the rump of who stands on it) // it stood 6 mm in the pot; so high that the one who stirs has its wrists over the rim
	prop_jars: [0, 0, 0.0085, 0.78], // off the counter's upstand (a fourth number: its size)
	wine_bottle: [0, 0, 0.0095], wine_inside: [0, 0, 0.0095], prop_wine_merged_MAT_atlas_2: [0, 0, 0.0095], // the bottle too; not its glass
	wine_foil: [0, 0, 0.0095], wine_label: [0, 0, 0.0095], plant_2: [-1.2, 0.46, 0], bowls: [0.016, 0, -0.045], umbrella: [0, 0, -0.0315], // (the same things in props.glb; empty nodes in props_lean.glb)
	prop_shelf_dressing_merged_FOOD_atlas_ds_21: [-1.2, 0.46, 0], // the leaves of the small plant that hung beside the hood (its pot: settle.js)
	crate_stencil: [0, 0, -0.0007], // printed on the crate, not in front of it
	prop_rainwear: [0, 0, -0.0055], // the rail with the hooks was not on the wall
	prop_rainwear_merged_MAT_atlas_ds: [0.035, 0, 0, [0.82, 1, 1]], // the jacket's sleeve was in the side wall
	prop_sugar_jar: [0, 0, 0.045], // off the bowls behind it
	stand_ladle: [-1.789, -0.036, -0.391, [1, 1, 1.24]], // the matchbox: the step of whoever fills the bowls with noodles
	prop_scallion_board: [0.17, 0, -0.175],
	prop_fruit_bowl: [-0.33, 0, 0.353],
	prop_dish_rack: [0.02, 0, -0.04],
	prop_garlic: [1.99, 0, -0.233],
	prop_mug: [1.776, 0.058, 0.217], // on the cookbooks
	prop_serving_plate: [0, -3, 0], // (not used)
	stand_porters_group: [0, -3, 0],
};
const DRESSING = /^(prop_shelf_dressing|prop_rainwear|prop_cookbooks|prop_jars|prop_wine|prop_crock|prop_pepper|prop_garlic|prop_mug|prop_letterboard|prop_dish_rack|prop_napper_towel|prop_towel|prop_basil|prop_oil|prop_candle|prop_scallion_board)$/;
// props the director moves as a whole (kept as their own merged mesh on low); every other static prop joins the
// single low-tier mesh
// prop_kettle: the director re-places it on the fridge top (its home on the back-left burner overlapped the blanch station); director track, 2026-12-14
const MOVABLE = /^(prop_kettle|prop_salt|prop_wok|prop_pot|prop_sugar_jar|prop_bowls|prop_egg_bowl|prop_serving_plate|prop_colander|prop_compost|prop_board|prop_scallion_board|prop_ice_bath|prop_scallion_dishes)$/;
const NO_MERGE_NAME = /lid|door|flap|cork|hinge|socket_|state_|col_|fx_/i;
function mergeable(o, low = false, rootName = "") {
	// on low, static non-movable dressing may also merge its lids and opaque liquids (nothing animates them)
	const relaxed = low && !MOVABLE.test(rootName) && !/^(dyn_|prop_egg_carton)/.test(rootName);
	if (!o.isMesh || o.children.length || o.morphTargetInfluences?.length) return false;
	if (NO_MERGE_NAME.test(o.name) && !(relaxed && /lid|cork/i.test(o.name) && !/socket_|state_|col_|fx_/.test(o.name))) return false;
	const m = o.material;
	if (!m || Array.isArray(m) || m.transparent || m.transmission > 0 || m.alphaTest > 0) return false;
	// §25 lean atlas materials (props_lean.glb) have no extras.avg_color, so the low-tier flat colour would turn them
	// white; props_lean is already merged offline, so leave them alone
	if (low && m.userData?.lean) return false;
	if (/^(GLASS_|HELPER_)/.test(m.name || "") || (/^LIQUID_/.test(m.name || "") && !relaxed)) return false;
	if (m.emissive && m.emissive.getHex() !== 0 && (m.emissiveIntensity ?? 1) > 0) return false;
	for (let p = o.parent; p; p = p.parent) { if (/^state_/.test(p.name)) return false; if (/^(prop_|stand_|dyn_)/.test(p.name) || p.userData?.rides_on) break; }
	return true;
}
// low tier: transmissive glass becomes a cheap transparent tint (also skips three's transmission pre-pass)
function glassLike(o) {
	if (!o.isMesh || o.children.length || o.morphTargetInfluences?.length) return false;
	const m = o.material;
	if (!m || Array.isArray(m) || !(m.transmission > 0 || /^GLASS_/.test(m.name || ""))) return false;
	for (let p = o.parent; p; p = p.parent) { if (/^state_|^dyn_/.test(p.name)) return false; if (/^(prop_|stand_)/.test(p.name)) break; }
	return true;
}
function floatAttr(a) {
	const n = a.count, k = a.itemSize, out = new Float32Array(n * k);
	for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) out[i * k + j] = a.getComponent(i, j);
	return new THREE.BufferAttribute(out, k);
}
function bake(o, frameInv, flat) {
	// geometry in the frame's local space, float attributes, optional flat vertex colour
	const g = new THREE.BufferGeometry();
	const src = o.geometry;
	g.setAttribute("position", floatAttr(src.attributes.position));
	if (src.attributes.normal) g.setAttribute("normal", floatAttr(src.attributes.normal));
	if (!flat && src.attributes.uv) g.setAttribute("uv", floatAttr(src.attributes.uv));
	g.setIndex(src.index ? Array.from(src.index.array) : [...Array(src.attributes.position.count).keys()]);
	g.applyMatrix4(new THREE.Matrix4().multiplyMatrices(frameInv, o.matrixWorld));
	if (flat) {
		const m = o.material, c = m.color.clone();
		const avg = m.userData?.avg_color;
		if (m.map && avg) c.multiply(new THREE.Color(avg[0], avg[1], avg[2]));
		const col = new Float32Array(g.attributes.position.count * 3);
		const vc = m.vertexColors && src.attributes.color; // painted per vertex already (dishes.js): keep it
		for (let i = 0; i < col.length; i += 3) { const k = i / 3; col[i] = c.r * (vc ? vc.getX(k) : 1); col[i + 1] = c.g * (vc ? vc.getY(k) : 1); col[i + 2] = c.b * (vc ? vc.getZ(k) : 1); }
		g.setAttribute("color", new THREE.BufferAttribute(col, 3));
	}
	return g;
}
function mergeStatic(object, quality) {
	const low = quality === "low";
	const roots = [];
	// merge roots: top-level prop_/stand_ (and stands inside *_group), rigid dyn_ tools (not chopsticks: their sticks
	// move separately), and rides_on groups (fridge-door dressing re-parented by the director)
	object.traverse((o) => {
		const pn = o.parent?.name || "";
		if (o.userData?.rides_on) roots.push(o);
		else if (/^(prop_|stand_)/.test(o.name) && !/_group$/.test(o.name) && (!/^(prop_|stand_)/.test(pn) || /_group$/.test(pn))) roots.push(o);
		else if (/^dyn_/.test(o.name) && !/chopstick/.test(o.name) && o.parent === object) roots.push(o);
	});
	let before = 0, after = 0;
	const flatMat = low ? new THREE.MeshStandardMaterial({ name: "PROPS_flat_low", vertexColors: true, roughness: 0.6, metalness: 0.05 }) : null;
	const dressingGeoms = [];
	for (const r of roots) {
		const meshes = [];
		r.traverse((o) => { if (o !== r && mergeable(o, low, r.name)) meshes.push(o); });
		if (r.userData?.rides_on === undefined) for (let i = meshes.length - 1; i >= 0; i--) { let q = meshes[i].parent; while (q && q !== r) { if (q.userData?.rides_on) { meshes.splice(i, 1); break; } q = q.parent; } }
		if (meshes.length < 2 && !(low && meshes.length && !MOVABLE.test(r.name) && !/^dyn_/.test(r.name))) continue;
		before += meshes.length;
		const inv = new THREE.Matrix4().copy(r.matrixWorld).invert();
		if (low) {
			const toObj = !r.userData?.rides_on && !/^dyn_/.test(r.name) && (DRESSING.test(r.name) || !MOVABLE.test(r.name));
			const geoms = meshes.map((o) => bake(o, toObj ? new THREE.Matrix4().copy(object.matrixWorld).invert() : inv, true));
			if (toObj) dressingGeoms.push(...geoms);
			else { const g = mergeGeometries(geoms, false); if (g) { const mm = new THREE.Mesh(g, flatMat); mm.name = r.name + "_merged"; mm.userData.mergeOf = meshes.length; mm.castShadow = mm.receiveShadow = true; r.add(mm); after++; } }
		} else {
			const byMat = new Map();
			for (const o of meshes) { const key = o.material.uuid + (o.geometry.attributes.uv ? "u" : "") + (o.geometry.attributes.normal ? "n" : ""); if (!byMat.has(key)) byMat.set(key, []); byMat.get(key).push(o); }
			for (const list of byMat.values()) {
				if (list.length < 2) { after++; continue; }
				const g = mergeGeometries(list.map((o) => bake(o, inv, false)), false);
				if (!g) { after += list.length; continue; }
				const mm = new THREE.Mesh(g, list[0].material); mm.name = r.name + "_merged_" + (list[0].material.name || "mat"); mm.castShadow = mm.receiveShadow = true; r.add(mm); after++;
				for (const o of list) o.visible = false;
			}
			continue;
		}
		for (const o of meshes) { o.visible = false; o.userData.merged = true; } // (tools/check/room.js looks at the parts)
	}
	if (low) {  // all static glass -> one cheap transparent mesh
		const glass = [];
		object.traverse((o) => { if (glassLike(o)) glass.push(o); });
		if (glass.length) {
			const g = mergeGeometries(glass.map((o) => bake(o, new THREE.Matrix4().copy(object.matrixWorld).invert(), true)), false);
			if (g) {
				const mm = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ name: "PROPS_glass_low", vertexColors: true, roughness: 0.08, metalness: 0, transparent: true, opacity: 0.28, depthWrite: false }));
				mm.name = "props_glass_merged"; mm.userData.mergeOf = glass.length; mm.renderOrder = 2; object.add(mm); after++; before += glass.length;
				for (const o of glass) { o.visible = false; o.userData.merged = true; }
			}
		}
	}
	if (low && dressingGeoms.length) {
		const g = mergeGeometries(dressingGeoms, false);
		if (g) { const mm = new THREE.Mesh(g, flatMat); mm.name = "props_dressing_merged"; mm.userData.mergeOf = dressingGeoms.length; mm.castShadow = false; mm.receiveShadow = true; object.add(mm); after++; }
	}
	return { before, after };
}
