/**
 * skyline.js: the view out of the kitchen window (skyline track, SPEC §3).
 *
 * Manhattan across the East River from Brooklyn at blue hour: a dense far-field city with
 * procedural lit windows, floodlit crowns and aviation lights; a suspension bridge with
 * necklace lights and traffic; the river with streaked, shimmering reflections and boats;
 * Brooklyn rooftops (water towers, string lights, fire escapes) in the near field; a blue-hour
 * sky with clouds, a couple of stars and a plane.
 *
 * API (also: export async function install(root, ctx) per SPEC §11; adds to ctx.scene, the far scene)
 *   import { createSkyline } from "./world/skyline.js";
 *   const sky = await createSkyline({ quality: "high", url, loader, exposure: 1 });
 *   scene.add(sky.object);
 *   // every frame, before rendering (t = seconds; deterministic, so ?t= freezes it):
 *   sky.update(t);
 *   sky.setExposure(x);  // one scalar on every skyline emission/radiance, to balance against the interior
 *   sky.dispose();
 *
 * Options: quality "high" | "medium" | "low" (reflection resolution, sample counts, cloud detail; "low" uses a
 *   tiny mirror pass and drops the far rain field and the MB trains, for weak hardware);
 *   url (default "/assets/models/skyline.glb"); loader (a GLTFLoader with MeshoptDecoder set; one is
 *   made if omitted); exposure (default 1); reflections (default true).
 *
 * Engine notes
 *   - Coordinates are world metres (SPEC §2). Nothing needs to be positioned: the root sits at the origin.
 *   - Depth: true distances run to ~8 km, so every skyline vertex is remapped along its view ray
 *     (direction-exact, so parallax is exactly right) into [R0, Rmax] with Rmax = 0.9 * camera.far.
 *     Works with any camera.far >= ~60 m; no logarithmic depth buffer needed. Near-field rooftops
 *     within R0 (<= 220 m) stay at true distance, so depth-based DOF sees everything as "far".
 *   - Materials are custom ShaderMaterials (unlit, self-lit for blue hour). They output linear HDR
 *     radiance with the standard tonemapping/colorspace chunks, so they work rendering straight
 *     to screen or into a HalfFloat target for post. They ignore scene lights and scene.fog.
 *   - Opaque skyline meshes use renderOrder 100 (after the kitchen, for early-z), the sky 101,
 *     additive lights 102+. Nothing casts or receives shadows.
 *   - The water renders a mirrored, low-res pass of the skyline in its onBeforeRender (once per
 *     frame, guarded by renderer.info.render.frame). ~10 extra draw calls in that pass.
 *   - Draw calls: ~16 main + ~9 reflection.
 */
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

import { WATER_Y, COMMON, REMAP } from "./skyline_common.js";
import { FACADE, CITY_FS } from "./skyline_facade.js";
import { NEAR_FS } from "./skyline_near.js";
import { SKY_VS, SKY_FS, WATER_VS, WATER_FS } from "./skyline_water.js";
import { createRainfall } from "./skyline_rainfall.js";
import { weatherUniforms, applyWeather } from "./skyline_atmo.js";
import { BRIDGE_FS, BRIDGE_LINE_GLSL, createTrains, installBridgeUniforms } from "./skyline_bridge.js";
export { WATER_Y };
const QUALITY = {
	high: { refl: 0.5, streak: 14, clouds: 5 },
	medium: { refl: 0.35, streak: 10, clouds: 4 },
	low: { refl: 0.12, streak: 6, clouds: 3, rain: false, trains: false },   // weak hardware: tiny mirror pass (the river reads pale without it), no rain field, no trains
};

// ------------------------------------------------------------------------------------- GLSL

// remap a world position along its view ray: identity up to uR0, then 1/r-linear compression into uRmax

const SURF_VS = /* glsl */ `
${COMMON}
${REMAP}
attribute vec3 _info;
attribute vec3 _info2;
varying vec2 vUv;
flat varying vec3 vInfo;
flat varying vec3 vInfo2;
varying vec3 vN;
varying vec3 vW;
varying float vDist;
#include <common>
#include <logdepthbuf_pars_vertex>
void main() {
	vec4 wp = modelMatrix * vec4(position, 1.0);
	vW = wp.xyz;
	vN = normalize(mat3(modelMatrix) * normal);
	vUv = uv;
	vInfo = _info;
	vInfo2 = _info2;
	float td;
	vec3 rp = skyRemap(wp.xyz, td);
	vDist = td;
	gl_Position = projectionMatrix * viewMatrix * vec4(rp, 1.0);
	#include <logdepthbuf_vertex>
}
`;

// shared window / facade machinery



// ----- point lights (static lamps, aviation, necklace bulbs, string lights)
const LIGHTS_VS = /* glsl */ `
${COMMON}
${REMAP}
attribute vec3 _lc;
attribute vec3 _lp;
attribute vec3 _lq;
varying vec3 vCol;
varying vec3 vHalo;
varying float vPx;
varying float vSz;
varying float vSpread;
#include <common>
#include <logdepthbuf_pars_vertex>
void main() {
	vec4 wp = modelMatrix * vec4(position, 1.0);
	float td;
	vec3 rp = skyRemap(wp.xyz, td);
	vec4 cp = projectionMatrix * viewMatrix * vec4(rp, 1.0);
	// keep the sprite's screen position but pull its depth toward the camera, so the light's own roof doesn't clip the halo
	float tdz;
	vec3 rpz = skyRemap(wp.xyz - normalize(wp.xyz - cameraPosition) * min(60.0, td * 0.08), tdz);
	vec4 cz = projectionMatrix * viewMatrix * vec4(rpz, 1.0);
	cp.z = cz.z / cz.w * cp.w;
	gl_Position = cp;
	float px = _lp.y / td * uPxScale;
	float pxd = max(px, 1.6);
	float inten = 1.6 * _lp.x * (px * px) / (pxd * pxd);
	int mode = int(_lp.z + 0.5);
	float s = fract(uTime / _lq.y + _lq.x);
	float b = 1.0;
	if (mode == 1) b = smoothstep(0.0, 0.12, s) * (1.0 - smoothstep(0.42, 0.56, s)) * 0.97 + 0.03;   // red obstruction beacon
	else if (mode == 2) b = step(s, 0.04) + 0.5 * step(0.12, s) * step(s, 0.15);                  // white strobe double flash
	else if (mode == 3) b = 0.65 + 0.35 * vnoise(vec2(uTime * 2.3, _lq.x * 91.0));               // shimmer through warm air
	else if (mode == 4) b = 0.4 + 0.6 * smoothstep(0.0, 0.3, abs(s - 0.5) * 2.0);                // slow flashing amber (barge)
	float hz = hazeAmount(td, wp.y);
	vCol = _lc * inten * b * (1.0 - hz);
	vHalo = haloTint(_lc, td, wp.y) * inten * b * 0.8 * pxd * pxd * haloAmount(td, wp.y);   // rain/mist halo (skyline_atmo.js)
	if (uReflect > 0.5 && wp.y < WATER_Y) { vCol = vec3(0.0); vHalo = vec3(0.0); }
	vPx = pxd;
	vSpread = min(haloSpread(td, wp.y), 2.5);
	vHalo /= vSpread * vSpread;          // a wider in-cloud glow spreads the same energy: dimmer, never a moon-sized disc
	vSz = max(pxd * 4.0, HALO_ANGLE * uPxScale * 16.0 * vSpread);
	gl_PointSize = vSz;
	#include <logdepthbuf_vertex>
}
`;
const LIGHTS_FS = /* glsl */ `
${COMMON}
varying vec3 vCol;
varying vec3 vHalo;
varying float vPx;
varying float vSz;
varying float vSpread;
#include <common>
#include <logdepthbuf_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	float r = length(gl_PointCoord - 0.5) * vSz;           // distance from centre in px
	float core = exp(-pow(r / (0.55 * vPx), 2.0));
	float halo = 0.045 * exp(-r / (0.9 * vPx));
	vec3 c = vCol * (core + halo) + vHalo * haloProfile(r, uPxScale, vSpread) * smoothstep(0.5, 0.4, r / vSz);
	if (max(c.r, max(c.g, c.b)) < 5e-4) discard;
	gl_FragColor = vec4(finish(c), 1.0);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;

// ----- traffic: each point is a car, drawn as a pair of lamps oriented along the screen-space lateral
const TRAFFIC_VS = /* glsl */ `
${COMMON}
${REMAP}
attribute vec3 _tdir;
attribute vec3 _tp;
varying vec3 vCol;
varying float vPx;
varying vec2 vLat;
#include <common>
#include <logdepthbuf_pars_vertex>
void main() {
	float len = length(_tdir);
	float f = fract(_tp.y + uTime * _tp.x / len);
	vec4 wp = modelMatrix * vec4(position, 1.0) + vec4(_tdir * f, 0.0);   // _tdir is in world metres
	vec3 fwd = normalize(_tdir);
	vec3 toCam = normalize(cameraPosition - wp.xyz);
	float facing = dot(fwd, toCam);     // >0: driving toward us, we see headlights
	float td;
	vec3 rp = skyRemap(wp.xyz, td);
	vec4 cp = projectionMatrix * viewMatrix * vec4(rp, 1.0);
	vec3 lat = normalize(cross(fwd, vec3(0, 1, 0)));
	float td2;
	vec4 cp2 = projectionMatrix * viewMatrix * vec4(skyRemap(wp.xyz + lat * 0.8, td2), 1.0);
	vec2 s1 = cp.xy / cp.w * 0.5 * uViewport, s2 = cp2.xy / cp2.w * 0.5 * uViewport;
	vLat = s2 - s1;                      // half lamp separation in px
	gl_Position = cp;
	float px = 0.35 / td * uPxScale;
	float pxd = max(px, 1.3);
	float sep = length(vLat);
	float inten = (px * px) / (pxd * pxd);
	vec3 head = vec3(1.0, 0.90, 0.74) * (80.0 * pow(max(facing, 0.0), 3.0) + 4.0);
	vec3 tail = vec3(1.0, 0.04, 0.015) * (30.0 * smoothstep(0.0, -0.6, facing) + 2.0);
	vCol = (facing > 0.0 ? head : tail) * inten * (1.0 - hazeAmount(td, wp.y));
	// a few cars brake
	if (facing <= 0.0 && fract(_tp.y * 13.7 + floor(uTime * 0.2 + _tp.y * 5.0) * 0.37) < 0.15) vCol *= 2.2;
	if (uReflect > 0.5 && wp.y < WATER_Y) vCol = vec3(0.0);
	vPx = pxd;
	gl_PointSize = (sep + pxd) * 2.0 + 4.0;
	#include <logdepthbuf_vertex>
}
`;
const TRAFFIC_FS = /* glsl */ `
${COMMON}
varying vec3 vCol;
varying float vPx;
varying vec2 vLat;
#include <common>
#include <logdepthbuf_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	float size = (length(vLat) + vPx) * 2.0 + 4.0;
	vec2 q = (gl_PointCoord - 0.5) * size;
	q.y = -q.y;
	float a = 0.0;
	if (length(vLat) < 0.6) a = exp(-pow(length(q) / (0.6 * vPx + 0.5), 2.0)) * 2.0;
	else a = exp(-pow(length(q - vLat) / (0.55 * vPx), 2.0)) + exp(-pow(length(q + vLat) / (0.55 * vPx), 2.0));
	if (a < 0.003) discard;
	gl_FragColor = vec4(finish(vCol * a), 1.0);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;

// ----- thin lines (cables, suspenders, rails, antennas): screen-space ribbons, never thinner than 1px
const LINES_VS = /* glsl */ `
${COMMON}
${REMAP}
attribute vec3 aOther;
attribute float aSide;
attribute vec3 aLW;
varying float vAlpha;
varying float vSide;
varying vec3 vW;
varying vec3 vLW;
varying float vDist;
#include <common>
#include <logdepthbuf_pars_vertex>
void main() {
	vec4 wp = modelMatrix * vec4(position, 1.0);
	vec4 wo = modelMatrix * vec4(aOther, 1.0);
	vW = wp.xyz;
	float td, to;
	vec4 c0 = projectionMatrix * viewMatrix * vec4(skyRemap(wp.xyz, td), 1.0);
	vec4 c1 = projectionMatrix * viewMatrix * vec4(skyRemap(wo.xyz, to), 1.0);
	vec2 s0 = c0.xy / c0.w * uViewport * 0.5, s1 = c1.xy / c1.w * uViewport * 0.5;
	vec2 dir = normalize(s1 - s0 + 1e-6);
	vec2 nrm = vec2(-dir.y, dir.x);
	float px = aLW.x / td * uPxScale;
	float w = max(px, 1.0) + 1.0;          // + 1px for analytic AA
	vAlpha = clamp(px, 0.22, 1.0);   // sub-pixel cables still read faintly (glints along their length)
	vSide = aSide * w * 0.5;
	vLW = vec3(aLW.y, aLW.z, w);
	vDist = td;
	c0.xy += nrm * aSide * w * 0.5 / (uViewport * 0.5) * c0.w;
	gl_Position = c0;
	#include <logdepthbuf_vertex>
}
`;
const LINES_FS = /* glsl */ `
${COMMON}
${BRIDGE_LINE_GLSL}
varying float vAlpha;
varying float vSide;
varying vec3 vW;
varying vec3 vLW;
varying float vDist;
#include <common>
#include <logdepthbuf_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	if (uReflect > 0.5 && vW.y < WATER_Y) discard;
	float w = vLW.z;
	float edge = clamp(w * 0.5 - abs(vSide) + 0.5, 0.0, 1.0);
	float a = vAlpha * edge;
	if (a < 0.01) discard;
	int kind = int(vLW.x + 0.5);
	vec3 col;
	if (kind == 1) col = vec3(0.30, 0.24, 0.18) * 0.55 + vec3(1.0, 0.75, 0.5) * 0.25;     // main cable, lit by its necklace
	else if (kind >= 3) col = bridgeLineColor(kind, vLW.y);
	else if (kind == 2) col = vec3(1.0, 0.68, 0.40) * (0.04 + 0.5 * exp(-max(vW.y - 21.0, 0.0) / 14.0)); // suspenders, lamp-lit near the deck
	else col = vec3(0.012, 0.012, 0.014);
	vec3 V = normalize(vW - cameraPosition);
	float hz = hazeAmount(vDist, vW.y);
	col = col * (1.0 - hz) + hazeColor(V) * hz;
	gl_FragColor = vec4(finish(col), a);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;

// ----- sky dome

// ----- water

// ------------------------------------------------------------------------------------- build
function ribbonGeometry(lineGeo) {
	const pos = lineGeo.attributes.position, lw = lineGeo.attributes._lw;
	const idx = lineGeo.index ? lineGeo.index.array : [...Array(pos.count).keys()];
	const nSeg = idx.length / 2;
	const P = new Float32Array(nSeg * 4 * 3), O = new Float32Array(nSeg * 4 * 3), S = new Float32Array(nSeg * 4), W = new Float32Array(nSeg * 4 * 3);
	const I = new Uint32Array(nSeg * 6);
	for (let s = 0; s < nSeg; s++) {
		const a = idx[2 * s], b = idx[2 * s + 1];
		const ends = [[a, b, -1], [a, b, 1], [b, a, 1], [b, a, -1]];
		ends.forEach(([p, o, side], k) => {
			const v = s * 4 + k;
			P.set([pos.getX(p), pos.getY(p), pos.getZ(p)], v * 3);
			O.set([pos.getX(o), pos.getY(o), pos.getZ(o)], v * 3);
			// side sign must be consistent across the segment: flip for the far end (its "other" points back)
			S[v] = k < 2 ? side : -side;
			W.set([lw.getX(p), lw.getY(p), lw.getZ(p)], v * 3);
		});
		I.set([s * 4, s * 4 + 1, s * 4 + 2, s * 4, s * 4 + 2, s * 4 + 3], s * 6);
	}
	const g = new THREE.BufferGeometry();
	g.setAttribute("position", new THREE.BufferAttribute(P, 3));
	g.setAttribute("aOther", new THREE.BufferAttribute(O, 3));
	g.setAttribute("aSide", new THREE.BufferAttribute(S, 1));
	g.setAttribute("aLW", new THREE.BufferAttribute(W, 3));
	g.setIndex(new THREE.BufferAttribute(I, 1));
	g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
	return g;
}

/** SPEC §11 contract: root = loaded skyline.glb scene; adds the skyline to ctx.scene (the engine's far scene). */
export async function install(root, ctx) {
	const sky = await createSkyline({ quality: ctx.quality || "high", root });
	ctx.scene.add(sky.object);
	return { update: (dt, t) => sky.update(t), dispose: () => { sky.object.removeFromParent(); sky.dispose(); }, skyline: sky };
}

export async function createSkyline({ quality = "high", url = "/assets/models/skyline.glb", loader, exposure = 1, reflections = true, root = null, weather = null, weatherUrl = "/content/scene/skyline_weather.json", near = false } = {}) {
	const q = QUALITY[quality] || QUALITY.high;
	reflections = reflections && q.reflections !== false;
	if (!root) {
		loader = loader || new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
		root = (await loader.loadAsync(url)).scene;
	}
	const src = root.getObjectByName("skyline") || root;

	const uniforms = {
		uTime: { value: 0 },
		uExposure: { value: exposure },
		uR0: { value: 200 },
		uRmax: { value: 900 },
		uReflect: { value: 0 },
		uPxScale: { value: 1000 },
		uViewport: { value: new THREE.Vector2(1600, 1000) },
		uDebug: { value: 0 },
		uWet: { value: 1 },        // 0 dry .. 1 soaked (weather, content/scene/skyline_weather.json)
		uRain: { value: 1 },       // rain intensity 0..2
	};
	// weather is data (SPEC §21): content/scene/skyline_weather.json, or opts.weather; defaults if missing
	if (!weather) {
		try { weather = (await (await fetch(weatherUrl)).json()).weather; }
		catch (e) { console.warn("[skyline] weather json missing, using defaults", e?.message); weather = {}; }
	}
	Object.assign(uniforms, weatherUniforms(THREE, weather || {}));
	if (weather && weather.wet !== undefined) uniforms.uWet.value = weather.wet;
	if (weather && weather.rain !== undefined) uniforms.uRain.value = weather.rain;
	const mk = (vs, fs, extra = {}) => new THREE.ShaderMaterial({ uniforms, vertexShader: vs, fragmentShader: fs, fog: false, ...extra });
	const matCity = mk(SURF_VS, CITY_FS);
	const matNear = mk(SURF_VS, NEAR_FS);
	const matLights = mk(LIGHTS_VS, LIGHTS_FS, { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
	const matTraffic = mk(TRAFFIC_VS, TRAFFIC_FS, { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
	const matLines = mk(LINES_VS, LINES_FS, { transparent: true, depthWrite: false, side: THREE.DoubleSide });
	const matSky = mk(SKY_VS, SKY_FS(q), { depthWrite: false, side: THREE.BackSide });

	const object = new THREE.Group();
	object.name = "skyline";
	const reflScene = new THREE.Scene();
	const reflPairs = [];   // [original, proxy] for animated objects
	const addRefl = (o) => {
		const p = o.isPoints ? new THREE.Points(o.geometry, o.material) : new THREE.Mesh(o.geometry, o.material);
		p.matrixAutoUpdate = false;
		p.matrixWorldAutoUpdate = false;   // world matrix is copied from the original every reflection pass
		p.frustumCulled = false;
		p.renderOrder = o.renderOrder;
		reflScene.add(p);
		reflPairs.push([o, p]);
	};

	const big = new THREE.Sphere(new THREE.Vector3(), 1e5);
	const take = (name, mat, order, refl = true) => {
		const o = src.getObjectByName(name);
		if (!o) return null;
		const m = o.isPoints ? new THREE.Points(o.geometry, mat) : new THREE.Mesh(o.geometry, mat);
		m.name = name;
		m.position.copy(o.position); m.quaternion.copy(o.quaternion); m.scale.copy(o.scale);
		m.renderOrder = order;
		m.frustumCulled = false;   // vertices are remapped in the shader; bounds are meaningless
		m.geometry.boundingSphere = big;
		object.add(m);
		if (refl) addRefl(m);
		return m;
	};
	take("city", matCity, 100);
	// bridges: the bridges unit's shader handles types 70-89; the legacy bridge (types 7/9) stays on the city shader
	{
		const b = src.getObjectByName("bridge");
		const inf = b?.geometry?.attributes?._info;
		let real = false;
		if (inf) for (let i = 0; i < inf.count; i += 97) if (inf.getY(i) >= 70) { real = true; break; }
		take("bridge", real ? mk(SURF_VS, BRIDGE_FS) : matCity, 100);
	}
	// §23b (user decision): the near group (park trees / lamps under the window) is dropped: it was ~420k tris in
	// 10 calls and most of the far pass's fragment cost, behind blurred rainy glass. createSkyline({ near: true }) restores it.
	if (near) take("near", matNear, 100, false);
	const lightsObj = take("lights", matLights, 102);
	take("traffic", matTraffic, 103);
	const linesSrc = src.getObjectByName("lines");
	if (linesSrc && linesSrc.geometry?.attributes?._lw) {
		const m = new THREE.Mesh(ribbonGeometry(linesSrc.geometry), matLines);
		m.position.copy(linesSrc.position); m.quaternion.copy(linesSrc.quaternion); m.scale.copy(linesSrc.scale);
		m.name = "lines"; m.renderOrder = 101.5; m.frustumCulled = false;
		object.add(m); addRefl(m);
	}
	// boats: cloned subtrees (hull mesh + child light points), materials swapped; moved in update()
	const boats = [];
	for (const [name, path] of [["boat_ferry", { z: -515, x0: -1400, x1: 1400, v: 6.5, ph: 0.42 }], ["boat_tug", { z: -690, x0: 1300, x1: -1300, v: 2.6, ph: 0.55 }], ["boat_barge", { z: -690, x0: 1300, x1: -1300, v: 2.6, ph: 0.55, off: 48 }]]) {
		const o = src.getObjectByName(name);
		if (!o) continue;
		const g = new THREE.Group(); g.name = name;
		const c = o.clone(true);
		c.traverse((n) => {
			if (n.isPoints) { n.material = matLights; n.renderOrder = 102; }
			else if (n.isMesh) { n.material = matNear; n.renderOrder = 100; }
			if (n.geometry) { n.frustumCulled = false; n.geometry.boundingSphere = big; }
		});
		g.add(c);
		object.add(g);
		c.traverse((n) => { if (n.isMesh || n.isPoints) addRefl(n); });
		boats.push({ g, ...path });
	}
	// subway trains on the Manhattan Bridge (bridges unit)
	const trains = q.trains === false ? (installBridgeUniforms(uniforms), null) : createTrains({ src, uniforms });
	if (trains) { trains.renderOrder = 100; trains.frustumCulled = false; object.add(trains); addRefl(trains); }

	// rain streaks in the far scene (skyline_rainfall.js)
	const rain = q.rain === false ? null : createRainfall({ THREE, uniforms, lights: lightsObj, quality });
	if (rain) object.add(rain.object);

	// sky dome
	const sky = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 32), matSky);
	sky.name = "sky"; sky.renderOrder = 101; sky.frustumCulled = false;
	object.add(sky); addRefl(sky);
	// a plane on approach: nav lights + strobe + landing light (points), moved in update()
	const planeGeo = new THREE.BufferGeometry();
	const pl = [[0, 0, 0, 1, 0.95, 0.85, 45, 1.2, 0, 0, 1, 0], [-15, 0, 0, 1, 0.05, 0.03, 40, 0.7, 0, 0, 2, 0], [15, 0, 0, 0.05, 1, 0.2, 40, 0.7, 0, 0, 2, 0], [0, -1.5, 0, 1, 0.1, 0.05, 90, 0.8, 1, 0.3, 1.1, 0], [0, 0.5, -18, 1, 1, 1, 120, 0.5, 2, 0.6, 1.3, 0]];
	planeGeo.setAttribute("position", new THREE.Float32BufferAttribute(pl.flatMap((r) => r.slice(0, 3)), 3));
	planeGeo.setAttribute("_lc", new THREE.Float32BufferAttribute(pl.flatMap((r) => r.slice(3, 6)), 3));
	planeGeo.setAttribute("_lp", new THREE.Float32BufferAttribute(pl.flatMap((r) => [r[6], r[7], r[8]]), 3));
	planeGeo.setAttribute("_lq", new THREE.Float32BufferAttribute(pl.flatMap((r) => [r[9], r[10], r[11]]), 3));
	const plane = new THREE.Points(planeGeo, matLights);
	plane.name = "plane"; plane.renderOrder = 102; plane.frustumCulled = false;
	object.add(plane);

	// per-render setup: viewport, pixel scale and depth-remap range come from the actual render
	// (screen, post target, or the reflection target), so callers never have to pass them.
	const viewSize = new THREE.Vector2();
	function setView(renderer, camera) {
		const rt = renderer.getRenderTarget();
		if (rt) viewSize.set(rt.width, rt.height); else renderer.getDrawingBufferSize(viewSize);
		if (camera.view && camera.view.enabled) viewSize.set(camera.view.fullWidth, camera.view.fullHeight);
		uniforms.uViewport.value.copy(viewSize);
		const fov = camera.isPerspectiveCamera ? camera.getEffectiveFOV() : 30;
		uniforms.uPxScale.value = viewSize.y / (2 * Math.tan(THREE.MathUtils.degToRad(fov) / 2));
		uniforms.uRmax.value = camera.far * 0.9;
		uniforms.uR0.value = Math.min(220, camera.far * 0.3);
	}
	const preGeo = new THREE.BufferGeometry();
	preGeo.setAttribute("position", new THREE.Float32BufferAttribute([0, 0, 0, 0, 0, 0, 0, 0, 0], 3));
	const pre = new THREE.Mesh(preGeo, new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, depthTest: false }));
	pre.name = "skyline_pre"; pre.frustumCulled = false; pre.renderOrder = -1e6;
	pre.onBeforeRender = (renderer, scene, camera) => setView(renderer, camera);
	object.add(pre);

	// water
	const W = 16000;
	const wg = new THREE.PlaneGeometry(W, W, 64, 64).rotateX(-Math.PI / 2);
	wg.translate(0, WATER_Y, -W / 2 - 20);   // starts near the window; Brooklyn ground occludes the land part
	const reflRT = new THREE.WebGLRenderTarget(16, 16, { type: THREE.HalfFloatType, depthBuffer: true, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
	const waterUniforms = { ...uniforms, tRefl: { value: reflRT.texture }, uReflMat: { value: new THREE.Matrix4() }, uHasRefl: { value: reflections ? 1 : 0 } };
	const matWater = new THREE.ShaderMaterial({ uniforms: waterUniforms, vertexShader: WATER_VS, fragmentShader: WATER_FS(q), fog: false });
	const water = new THREE.Mesh(wg, matWater);
	water.name = "water"; water.renderOrder = 100; water.frustumCulled = false;
	object.add(water);

	// mirrored camera pass (once per frame)
	const reflCam = new THREE.PerspectiveCamera();
	const bias = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
	let lastFrame = -1, reflDirty = true, updated = false;
	const size = new THREE.Vector2();
	water.onBeforeRender = (renderer, scene, camera) => {
		if (!reflections) return;
		// once per update() (i.e. per frame, even if the engine renders the scene several times);
		// falls back to once per render() call if update() is never called
		if (uniforms.uReflect.value > 0.5) return;
		const frame = renderer.info.render.frame;
		if (updated ? !reflDirty : frame === lastFrame) return;
		lastFrame = frame; reflDirty = false;
		renderer.getDrawingBufferSize(size);
		const w = Math.max(64, Math.round(size.x * q.refl)), h = Math.max(64, Math.round(size.y * q.refl));
		if (reflRT.width !== w || reflRT.height !== h) reflRT.setSize(w, h);
		// mirror the camera in the plane y = WATER_Y
		camera.updateMatrixWorld();
		reflCam.copy(camera);
		const m = new THREE.Matrix4().makeScale(1, -1, 1);
		const t1 = new THREE.Matrix4().makeTranslation(0, WATER_Y, 0), t2 = new THREE.Matrix4().makeTranslation(0, -WATER_Y, 0);
		const mirror = t1.multiply(m).multiply(t2);
		// mirrored camera; flip its local x so the basis stays right-handed (front faces stay front faces).
		// renderer.render() re-derives matrixWorld from .matrix for parentless cameras, so set both.
		const M = mirror.multiply(camera.matrixWorld).multiply(new THREE.Matrix4().makeScale(-1, 1, 1));
		reflCam.matrixAutoUpdate = false;
		reflCam.matrix.copy(M);
		reflCam.matrixWorld.copy(M);
		reflCam.matrixWorldInverse.copy(M).invert();
		M.decompose(reflCam.position, reflCam.quaternion, reflCam.scale);
		reflCam.projectionMatrix.copy(camera.projectionMatrix);
		reflCam.projectionMatrixInverse.copy(camera.projectionMatrixInverse);
		waterUniforms.uReflMat.value.copy(bias).multiply(reflCam.projectionMatrix).multiply(reflCam.matrixWorldInverse);
		for (const [o, p] of reflPairs) { o.updateWorldMatrix(true, false); p.matrix.copy(o.matrixWorld); p.matrixWorld.copy(o.matrixWorld); }
		const prevRT = renderer.getRenderTarget(), prevXR = renderer.xr.enabled, prevAuto = renderer.autoClear;
		const prevTM = renderer.toneMapping;
		renderer.xr.enabled = false;
		renderer.autoClear = true;
		uniforms.uReflect.value = 1;
		renderer.setRenderTarget(reflRT);
		renderer.clear();
		setView(renderer, reflCam);
		renderer.render(reflScene, reflCam);
		uniforms.uReflect.value = 0;
		renderer.setRenderTarget(prevRT);
		setView(renderer, camera);
		renderer.xr.enabled = prevXR;
		renderer.autoClear = prevAuto;
		renderer.toneMapping = prevTM;
	};
	// the reflection pass must not tonemap: the RT is linear (three disables tonemapping for RTs)

	function update(t) {
		uniforms.uTime.value = t;
		reflDirty = true; updated = true;
		for (const b of boats) {
			const L = Math.abs(b.x1 - b.x0);
			const dir = Math.sign(b.x1 - b.x0);
			const s = ((b.ph * L + t * b.v) % L + L) % L;
			b.g.position.set(b.x0 + dir * s + (b.off || 0) * dir, WATER_Y, b.z);
			b.g.rotation.y = dir > 0 ? 0 : Math.PI;
			b.g.position.y = WATER_Y + 0.15 * Math.sin(t * 0.9 + b.z);
		}
		// plane: a slow descending pass from left to right, ~6 km out, repeating every 140 s
		const ps = (((t + 40) % 140) + 140) % 140 / 140;
		const ang = THREE.MathUtils.lerp(-1.1, 0.75, ps);
		plane.position.set(Math.sin(ang) * 6500, 900 - ps * 380, -Math.cos(ang) * 6500);
		plane.lookAt(Math.sin(ang + 0.1) * 6500, plane.position.y - 30, -Math.cos(ang + 0.1) * 6500);
	}

	return {
		object,
		update,
		setExposure(x) { uniforms.uExposure.value = x; },
		setWeather(w) { applyWeather(uniforms, w); if (w.wet !== undefined) uniforms.uWet.value = w.wet; if (w.rain !== undefined) uniforms.uRain.value = w.rain; },
		uniforms,
		weather,          // the loaded weather object (content/scene/skyline_weather.json); rain.js takes it as ctx.weather
		_debug: { reflRT, reflCam, reflScene },
		dispose() {
			reflRT.dispose();
			rain?.dispose();
			object.traverse((o) => { o.geometry?.dispose(); });
			[matCity, matNear, matLights, matTraffic, matLines, matSky, matWater].forEach((m) => m.dispose());
		},
	};
}
