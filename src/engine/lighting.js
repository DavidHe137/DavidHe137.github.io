// Lighting integration: IBL probe (environment track's HDR or a procedural stand-in), real-time key
// lights matched to the bake, lightmaps on UV1, and shadow setup.
//
// Contract with the environment track (proposed):
//   * kitchen.glb static meshes carry TEXCOORD_1. Each lightmapped material (or mesh) has
//     extras.lightmap = "<file>" (relative to /assets/textures/lightmaps/) and optional
//     extras.lightmapIntensity (default 1) and extras.lightmapEncoding = "hdr" | "sqrt" | "srgb" | "linear".
//     "sqrt" = 8-bit WebP/PNG storing sqrt(E/2) (decode rgb^2*2), "hdr" = .hdr/.exr linear.
//   * Lightmaps hold INDIRECT light (+ baked AO). Direct light from the lamps is real-time, so characters
//     and props cast matching shadows onto lightmapped surfaces.
//   * Lights: KHR_lights_punctual in kitchen.glb, named light_pendant_*, light_down_*, light_strip_*,
//     light_window. If absent the engine uses its own rig below (same positions as SPEC §3).
//   * Interior probe: /assets/hdri/kitchen_probe.hdr (equirect, captured at ~(0, 1.1, -0.2)).
import * as THREE from "three";
// RectAreaLight LTC tables (75 KB): loaded on demand, not by the lean path (§25), which hides rect lights
let _rectInit = null;
export function initRectAreaLights() {
	return (_rectInit ||= import("three/addons/lights/RectAreaLightUniformsLib.js").then((m) => m.RectAreaLightUniformsLib.init()).catch((e) => console.warn("[lights] RectAreaLight tables", e)));
}
import { tryHDR, tryTexture, head } from "./assets.js";
import { EXRLoader } from "three/addons/loaders/EXRLoader.js";
import { HDRLoader } from "three/addons/loaders/HDRLoader.js";

// Temporal shadow-filter noise: three's PCF rotates a Vogel disk by IGN(gl_FragCoord), which is static.
// We smuggle a per-frame index through the fractional part of shadowRadius so TAA integrates the
// rotations into smooth penumbrae (radius base values are multiples of 0.1).
THREE.ShaderChunk.shadowmap_pars_fragment = THREE.ShaderChunk.shadowmap_pars_fragment.replaceAll(
	"interleavedGradientNoise( gl_FragCoord.xy )",
	"interleavedGradientNoise( gl_FragCoord.xy + 7.0 * floor( fract( shadowRadius * 10.0 ) * 100.0 + 0.5 ) )",
);
export function tickShadowNoise(lights, frame) {
	const k = (frame % 16) * 0.001;
	for (const l of lights) if (l.castShadow && l.shadow) {
		l.userData.baseRadius ??= Math.round(l.shadow.radius * 10) / 10;
		l.shadow.radius = l.userData.baseRadius + k;
	}
}

export const WARM = new THREE.Color().setRGB(1.0, 0.72, 0.45); // ~2700K
export const WARM_SOFT = new THREE.Color().setRGB(1.0, 0.8, 0.58);
export const BLUE_HOUR = new THREE.Color().setRGB(0.42, 0.55, 0.9);

export async function setupEnvironment(renderer, scene, manifest = null) {
	const pmrem = new THREE.PMREMGenerator(renderer);
	const probe = manifest?.probe?.file ? `/assets/hdri/${manifest.probe.file}` : "/assets/hdri/kitchen_probe.hdr";
	const hdr = await tryHDR(probe);
	let env;
	if (hdr) env = pmrem.fromEquirectangular(hdr).texture;
	else env = pmrem.fromScene(proceduralProbeScene(), 0.02, 0.05, 30).texture;
	pmrem.dispose();
	scene.environment = env;
	scene.environmentIntensity = hdr ? manifest?.probe?.intensity ?? 1 : 0.55;
	scene.userData.envEquirect = hdr || null; // lean.js projects it to SH9 (CPU)
	return env;
}

// A cheap room for the stand-in IBL: warm plaster walls, dark wood, a blue-hour window, warm lamps.
function proceduralProbeScene() {
	const s = new THREE.Scene();
	const box = new THREE.Mesh(new THREE.BoxGeometry(5, 3, 3.5), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.11, 0.075, 0.05), side: THREE.BackSide }));
	box.position.set(0, 1.5, 0.9);
	s.add(box);
	const wall = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 2.6), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.32, 0.25, 0.19) }));
	wall.position.set(1.2, 1.6, -0.84);
	s.add(wall);
	const win = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 1.85), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.18, 0.26, 0.52) }));
	win.position.set(-0.83, 1.92, -0.84);
	s.add(win);
	const cityGlow = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 0.4), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.9, 0.6, 0.35) }));
	cityGlow.position.set(-0.83, 1.15, -0.83);
	s.add(cityGlow);
	const floor = new THREE.Mesh(new THREE.PlaneGeometry(5, 3.5), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.16, 0.1, 0.06) }));
	floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0.01, 0.9);
	s.add(floor);
	for (const x of [-0.75, 0.05, 0.85]) {
		const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.09), new THREE.MeshBasicMaterial({ color: new THREE.Color(14, 9, 5) }));
		lamp.position.set(x, 1.85, -0.3);
		s.add(lamp);
	}
	const counter = new THREE.Mesh(new THREE.PlaneGeometry(4, 0.64), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.5, 0.3, 0.16) }));
	counter.rotation.x = -Math.PI / 2; counter.position.set(0, 0.92, -0.32);
	s.add(counter);
	return s;
}

// Real-time rig. Returns { lights, spots, points, update(t) }.
export function setupLights(scene, quality, gltfLights = [], { pendantPositions = null, manifest = null } = {}) {
	// rect lights need `await initRectAreaLights()` before the first render (main.js does it for the full path)
	const group = new THREE.Group();
	group.name = "engine_lights";
	scene.add(group);
	const spots = [], points = [], lights = [];
	const fromManifest = lightsFromManifest(manifest);
	for (const l of fromManifest) { group.add(l); if (l.target) group.add(l.target); }
	gltfLights = [...gltfLights, ...fromManifest];
	const byName = (re) => gltfLights.filter((l) => re.test(l.name));
	// manifest lights without our naming: classify spots with shadows as pendants
	if (fromManifest.length && !byName(/pendant/i).length) fromManifest.forEach((l, i) => { if (l.isSpotLight && l.castShadow) l.name = `light_pendant_${i}`; });

	// --- pendants: the warm key light for the characters
	let pendants = byName(/pendant/i);
	const pendantPos = pendantPositions?.length ? pendantPositions : [-0.72, 0.1, 0.92].map((x) => new THREE.Vector3(x, 1.82, -0.3));
	if (!pendants.length) pendants = pendantPos.map((p, i) => {
		const l = new THREE.SpotLight(WARM, 9.0, 4, THREE.MathUtils.degToRad(58), 0.85, 2);
		l.name = `light_pendant_${i}`;
		l.position.copy(p);
		l.target.position.set(p.x, 0.9, p.z);
		group.add(l, l.target);
		return l;
	});
	pendants.forEach((l, i) => {
		if (!l.isSpotLight) return;
		l.castShadow = i < (quality.name === "low" ? 1 : 3);
		l.shadow.mapSize.set(quality.shadowSize, quality.shadowSize);
		l.shadow.radius = quality.shadowRadius;
		l.shadow.bias = -0.00015;
		l.shadow.normalBias = 0.006;
		l.shadow.camera.near = 0.2;
		l.shadow.camera.far = 3.5;
		l.shadow.focus = 1;
		l.userData.hazeScale = 1;
		spots.push(l);
		lights.push(l);
		// a small point inside the shade for the bulb glow halo + upward spill on the ceiling
		const bulb = new THREE.PointLight(WARM, 0.25, 2.5, 2);
		bulb.position.copy(l.position).add(new THREE.Vector3(0, 0.03, 0));
		bulb.userData.hazeScale = 2.5;
		points.push(bulb);
	});

	const baked = !!manifest?.realtime;
	// bulb halos are virtual (haze only): never added to the scene, so they add no light
	if (baked) return { group, lights, spots, points, pendants, baked };

	// --- under-shelf strips over the gallery-wall counter
	let strips = byName(/strip/i);
	if (!strips.length) {
		const r = new THREE.RectAreaLight(WARM_SOFT, 6, 1.4, 0.03);
		r.name = "light_strip_0";
		r.position.set(1.22, 1.52, -0.52);
		r.lookAt(1.22, 0.9, -0.52);
		group.add(r);
		strips = [r];
	}
	lights.push(...strips);

	// --- blue-hour window fill (soft, cool, from the window wall)
	let win = byName(/window/i)[0];
	if (!win) {
		win = new THREE.RectAreaLight(BLUE_HOUR, 2.2, 2.35, 1.85);
		win.name = "light_window";
		win.position.set(-0.83, 1.92, -0.62);
		win.lookAt(-0.83, 1.6, 1.0);
		group.add(win);
	}
	lights.push(win);

	// --- recessed downlights (soft fill, no shadows)
	let downs = byName(/down/i);
	if (!downs.length) downs = [-1.4, 1.6].map((x, i) => {
		const l = new THREE.SpotLight(WARM_SOFT, 3, 4, THREE.MathUtils.degToRad(40), 1, 2);
		l.name = `light_down_${i}`;
		l.position.set(x, 2.95, 0.15);
		l.target.position.set(x, 0, -0.3);
		group.add(l, l.target);
		return l;
	});
	lights.push(...downs);

	return { group, lights, spots, points, pendants };
}

// Apply environment-track lightmaps on UV1 (see contract above).
const lmCache = new Map();
export async function applyLightmaps(root) {
	const jobs = [];
	root.traverse((o) => {
		if (!o.isMesh) return;
		const mats = Array.isArray(o.material) ? o.material : [o.material];
		for (const m of mats) {
			const ex = { ...(o.userData || {}), ...(m.userData || {}) };
			if (!ex.lightmap || !o.geometry.attributes.uv1 || /^BAKED_/.test(m.name || "")) continue;
			const url = ex.lightmap.startsWith("/") ? ex.lightmap : `/assets/textures/lightmaps/${ex.lightmap}`;
			const enc = ex.lightmapEncoding || (/\.(hdr|exr)$/.test(url) ? "hdr" : "sqrt");
			if (!lmCache.has(url)) lmCache.set(url, tryTexture(url, { srgb: enc === "srgb", flipY: false, channel: 1 }));
			jobs.push(lmCache.get(url).then((t) => {
				if (!t) return;
				t.channel = 1;
				m.lightMap = t;
				m.lightMapIntensity = ex.lightmapIntensity ?? 1;
				patchLightmapped(m, { sqrt: enc === "sqrt" }); // baked materials: no IBL diffuse (bake holds the bounce)
				m.needsUpdate = true;
			}));
		}
	});
	await Promise.all(jobs);
	return jobs.length;
}

// One chunk patch for every lightmapped material (environment README "How the engine combines them"):
//   * no IBL diffuse (the bake already holds the bounce; the probe stays for specular)      -> no double counting
//   * optional rgb^2*2 decode for 8-bit sqrt-encoded lightmaps (Afterlight trick: HDR-ish range in WebP)
//   * specular occlusion: IBL specular scaled by the local baked irradiance (lightmaps.json specularOcclusion.reference),
//     so grazing cabinet bevels in dark corners stop mirroring the bright room
export function patchLightmapped(m, { sqrt = false, specRef = 0 } = {}) {
	let chunk = THREE.ShaderChunk.lights_fragment_maps.replace("iblIrradiance += getIBLIrradiance( geometryNormal );", "");
	if (sqrt) chunk = chunk.replace("lightMapTexel.rgb * lightMapIntensity", "lightMapTexel.rgb * lightMapTexel.rgb * 2.0 * lightMapIntensity");
	if (specRef > 0) chunk += `
#if defined( USE_LIGHTMAP ) && defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	float lmSpecOcc = clamp( dot( lightMapIrradiance, vec3( 0.2126, 0.7152, 0.0722 ) ) / ${specRef.toFixed(4)}, 0.0, 1.0 );
	lmSpecOcc = mix( lmSpecOcc, 1.0, metalnessFactor ); // env README: metals keep full reflections (stainless range/hood)
	radiance *= lmSpecOcc;
	#ifdef USE_CLEARCOAT
		clearcoatRadiance *= lmSpecOcc;
	#endif
#endif
`;
	const prev = m.onBeforeCompile;
	m.onBeforeCompile = (sh, r) => {
		prev?.call(m, sh, r);
		sh.fragmentShader = sh.fragmentShader.replace("#include <lights_fragment_maps>", chunk);
	};
	const key = `lm-${sqrt ? "sqrt" : "lin"}-${specRef.toFixed(3)}`;
	m.customProgramCacheKey = () => key;
}

// Environment-track manifest: /assets/textures/lightmaps/lightmaps.json
//   { lightMapIntensity, lightmaps: { <node name>: { file, ... } }, probe: { file, intensity } }
const LM = "/assets/textures/lightmaps/";
export async function applyLightmapManifest(root) {
	if (!(await head(LM + "lightmaps.json"))) return null;
	let manifest;
	try { manifest = await (await fetch(LM + "lightmaps.json")).json(); } catch { return null; }
	const maps = {};
	// §25 lean: BAKED_* materials (kitchen_lean.glb, KHR_materials_unlit) already hold the light. Load only the maps
	// some non-baked mesh under that node will use (kitchen_lean: none, so no lm_*.webp download at all).
	const isBaked = (mat) => /^BAKED_/.test(mat?.name || "");
	const wanted = new Set();
	root.traverse((o) => { if (!o.isMesh || isBaked(o.material)) return; for (let n = o; n; n = n.parent) wanted.add(n.name); });
	await Promise.all(Object.entries(manifest.lightmaps || {}).filter(([node]) => wanted.has(node)).map(async ([node, m]) => {
		const url = LM + m.file;
		let t = null;
		try {
			if (/\.exr$/.test(url)) t = await new EXRLoader().setDataType(THREE.HalfFloatType).loadAsync(url);
			else if (/\.hdr$/.test(url)) t = await new HDRLoader().setDataType(THREE.HalfFloatType).loadAsync(url);
			else t = await tryTexture(url, { srgb: m.encoding === "srgb" });
		} catch (e) { console.warn("[lightmaps]", url, e); }
		if (!t) return;
		t.channel = 1; t.flipY = false;
		if (!/\.(png|webp|jpg)$/.test(url)) t.colorSpace = THREE.LinearSRGBColorSpace;
		t.minFilter = THREE.LinearFilter; t.generateMipmaps = false;
		maps[node] = [t, m];
	}));
	root.traverse((o) => {
		if (!o.isMesh || isBaked(o.material)) return;
		let n = o; while (n && !maps[n.name]) n = n.parent;
		if (!n) return;
		const [t, m] = maps[n.name];
		o.material = o.material.clone();
		o.material.lightMap = t;
		o.material.lightMapIntensity = m.intensity ?? manifest.lightMapIntensity ?? 1;
		o.material.aoMapIntensity = 0.5;
		const sqrt = (m.encoding || manifest.encodingDefault) === "sqrt" || /\.(webp|png)$/.test(m.file) && m.encoding !== "srgb";
		patchLightmapped(o.material, { sqrt, specRef: manifest.specularOcclusion?.reference ?? 0 });
		o.material.needsUpdate = true;
	});
	return manifest;
}
// /assets/textures/lightmaps/lights.json: { realtime: [{ type, name?, color:[r,g,b], intensity, position, target?, angle?, penumbra?, distance?, castShadow? }] }
export async function loadLightsManifest() {
	if (!(await head(LM + "lights.json"))) return null;
	try { return await (await fetch(LM + "lights.json")).json(); } catch { return null; }
}
export function lightsFromManifest(m) {
	const out = [];
	for (const [i, L] of (m?.realtime || []).entries()) {
		const c = new THREE.Color().setRGB(...L.color, THREE.LinearSRGBColorSpace);
		let l;
		if (L.type === "spot") { l = new THREE.SpotLight(c, L.intensity, L.distance || 0, L.angle ?? 1, L.penumbra ?? 0.6, 2); l.target.position.set(...(L.target || [L.position[0], 0, L.position[2]])); }
		else if (L.type === "point") l = new THREE.PointLight(c, L.intensity, L.distance || 0, 2);
		else if (L.type === "rect") { l = new THREE.RectAreaLight(c, L.intensity, L.width || 1, L.height || 0.05); if (L.target) l.lookAt(...L.target); }
		else continue;
		l.name = L.name ? (L.name.startsWith("light_") ? L.name : `light_${L.name}`) : `light_${L.type}_${i}`;
		l.position.set(...L.position);
		if (L.type === "rect" && L.target) l.lookAt(...L.target);
		l.castShadow = !!L.castShadow && l.type !== "RectAreaLight";
		out.push(l);
	}
	return out;
}

// §12 night-glass interior reflection (environment track: lightmaps.json -> windowReflection, README "Night-glass
// interior reflection"). An additive overlay on every GLASS_window mesh, drawn right after the glass in the same
// layer: box-projected (parallax-correct) lookup into kitchen_window_reflection.hdr with Schlick Fresnel, linear HDR
// before AgX. Same units as the lightmaps, so no exposure fudge. When the glass is NOT rain.js's (no rain module),
// the stand-in glass's own probe reflection is switched off so the room isn't mirrored twice.
export async function installWindowReflection(scene, opts = {}) {
	let cfg = opts.config;
	if (!cfg) { try { cfg = (await (await fetch(LM + "lightmaps.json")).json()).windowReflection; } catch { cfg = null; } }
	if (!cfg?.file) return null;
	const tex = await tryHDR(`/assets/hdri/${cfg.file}`);
	if (!tex) return null;
	tex.mapping = THREE.UVMapping; tex.minFilter = THREE.LinearFilter; tex.magFilter = THREE.LinearFilter; tex.generateMipmaps = false;
	tex.needsUpdate = true;
	const uniforms = {
		tWinRefl: { value: tex },
		uCap: { value: new THREE.Vector3(...cfg.capture) },
		uBoxMin: { value: new THREE.Vector3(...cfg.box_min) },
		uBoxMax: { value: new THREE.Vector3(...cfg.box_max) },
		uReflI: { value: (cfg.intensity ?? 1) * (cfg.surfaces ?? 1) * (opts.gain ?? 1) },
		uF0: { value: cfg.f0 ?? 0.04 },
	};
	const mat = new THREE.ShaderMaterial({
		name: "FX_window_reflection", uniforms, transparent: true, depthWrite: false, side: THREE.DoubleSide,
		blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
		polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4, // rain.js writes gl_FragDepth = the glass depth under drops
		vertexShader: /* glsl */ `varying vec3 vW; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
		fragmentShader: /* glsl */ `
			#include <common>
			uniform sampler2D tWinRefl; uniform vec3 uCap, uBoxMin, uBoxMax; uniform float uReflI, uF0;
			varying vec3 vW;
			void main(){
				vec3 V = normalize(vW - cameraPosition);
				vec3 N = vec3(0.0, 0.0, 1.0);                     // the lites face the room (+Z)
				vec3 R = reflect(V, N);
				// §24d: R.x / R.y are exactly 0 on the pixel row/column level with the camera; x/0 is undefined in GLSL ES
				// (NaN on some GPUs: a black line crawling over the glass as the camera moves)
				vec3 Rs = vec3(R.x < 0.0 ? -1.0 : 1.0, R.y < 0.0 ? -1.0 : 1.0, R.z < 0.0 ? -1.0 : 1.0) * max(abs(R), vec3(1e-5));
				vec3 tA = (uBoxMax - vW) / Rs, tB = (uBoxMin - vW) / Rs;
				vec3 tF = max(tA, tB); float t = min(min(tF.x, tF.y), tF.z);
				vec3 d = normalize(vW + R * t - uCap);
				vec2 uv = vec2(atan(d.z, d.x) * RECIPROCAL_PI2 + 0.5, asin(clamp(d.y, -1.0, 1.0)) * RECIPROCAL_PI + 0.5);
				float F = uF0 + (1.0 - uF0) * pow(1.0 - clamp(dot(-V, N), 0.0, 1.0), 5.0);
				vec3 c = texture2D(tWinRefl, uv).rgb * F * uReflI;
				gl_FragColor = vec4(any(isnan(c)) ? vec3(0.0) : clamp(c, 0.0, 64.0), 1.0);
			}`,
	});
	const added = [];
	scene.traverse((o) => {
		if (!o.isMesh || o.userData.winReflOverlay) return;
		const mats = Array.isArray(o.material) ? o.material : [o.material];
		if (!mats.some((m) => /^GLASS_window/.test(m.name || ""))) return;
		const isRain = mats.some((m) => /^rain/.test(m.customProgramCacheKey?.() || ""));
		if (!isRain) for (const m of mats) if ("envMapIntensity" in m) m.envMapIntensity = 0;
		added.push(o);
	});
	for (const o of added) {
		const ov = new THREE.Mesh(o.geometry, mat);
		ov.name = o.name + "_reflection";
		ov.userData.winReflOverlay = true;
		ov.layers.mask = o.layers.mask;
		ov.renderOrder = (o.renderOrder || 0) + 1;
		ov.frustumCulled = o.frustumCulled;
		o.add(ov);
	}
	return added.length ? { material: mat, uniforms, meshes: added } : null;
}

// ---------------------------------------------------------------------------------------------------------------
// Live lighting touches (SPEC §12, §23a), installed once the brigade exists:
//   * a cool window RIM on the rats only (an onBeforeCompile term on rat_* materials, so the lightmapped statics
//     don't get the window twice): fresnel x facing-the-window, tinted with lights.json window_fill's colour. Cheap
//     (no extra light, no shadow), stylised and consistent, and it separates pale coats from the butcher block.
//   * candle and burner_glow flicker (lights.json realtime), deterministic in t.
// createLightingFX(scene, camera, opts) -> { update(dt, t), rim: { color, strength } }
export const RIM_DEFAULTS = { color: [0.66, 0.74, 0.92], strength: 1.1, power: 2.2, toward: [-0.45, 0.55, -1.0], ratPrefix: "rat_" };
export function createLightingFX(scene, camera, opts = {}) {
	const R = { ...RIM_DEFAULTS, ...(opts.rim || {}) };
	const towardW = new THREE.Vector3(...R.toward).normalize();
	const shared = { uRimCol: { value: new THREE.Color().setRGB(...R.color).multiplyScalar(R.strength) }, uRimDir: { value: new THREE.Vector3() }, uRimPow: { value: R.power } };
	const patched = new Set();
	const patch = (m) => {
		if (!m || patched.has(m) || m.userData?.noRim || !(m.isMeshStandardMaterial || m.isMeshPhysicalMaterial || m.isMeshLambertMaterial)) return;
		patched.add(m);
		const prev = m.onBeforeCompile, prevKey = m.customProgramCacheKey?.bind(m);
		m.onBeforeCompile = (sh, r) => {
			prev?.call(m, sh, r);
			Object.assign(sh.uniforms, shared);
			sh.fragmentShader = sh.fragmentShader
				.replace("#include <common>", "#include <common>\nuniform vec3 uRimCol, uRimDir; uniform float uRimPow;")
				.replace("#include <lights_fragment_end>", `#include <lights_fragment_end>
	{
		vec3 rV = normalize(vViewPosition);
		float rimF = pow(1.0 - clamp(dot(normal, rV), 0.0, 1.0), uRimPow);
		float toward = clamp(dot(normal, uRimDir) * 0.75 + 0.25, 0.0, 1.0);
		// mostly the coat's own colour: with 40% plain light the black rats came out bright blue
		reflectedLight.directDiffuse += uRimCol * rimF * toward * (diffuseColor.rgb * 0.9 + 0.045);
	}`);
		};
		m.customProgramCacheKey = () => (prevKey ? prevKey() : "") + "|rim";
		m.needsUpdate = true;
	};
	const scan = () => { for (const c of scene.children) if (c.name.startsWith(R.ratPrefix) || c.name === "rats") c.traverse((o) => { if (o.isMesh) (Array.isArray(o.material) ? o.material : [o.material]).forEach(patch); }); scene.traverse((o) => { if (o.name.startsWith(R.ratPrefix) && o.isObject3D) o.traverse((k) => { if (k.isMesh) (Array.isArray(k.material) ? k.material : [k.material]).forEach(patch); }); }); };
	scan();
	let candle = null, burner = null;
	scene.traverse((l) => { if (!l.isLight) return; if (/candle/i.test(l.name)) candle = l; if (/burner/i.test(l.name)) burner = l; });
	const base = { candle: candle?.intensity ?? 0, burner: burner?.intensity ?? 0 };
	const flick = (t, a, s) => 1 + a * (Math.sin(t * 13.1 + s) * 0.45 + Math.sin(t * 27.7 + 1.3 * s) * 0.35 + Math.sin(t * 51.3 + 0.4 + s) * 0.2);
	let frames = 0;
	return {
		rim: shared,
		update(dt, t) {
			shared.uRimDir.value.copy(towardW).transformDirection(camera.matrixWorldInverse);
			if (++frames % 60 === 0) scan(); // rats stream in / dance swaps
			if (candle) candle.intensity = base.candle * flick(t, opts.candleFlicker ?? 0.2, 0.0);
			if (burner) burner.intensity = base.burner * flick(t, opts.burnerFlicker ?? 0.25, 2.1);
		},
	};
}
