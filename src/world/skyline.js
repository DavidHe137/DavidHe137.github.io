/**
 * skyline.js: the view out of the kitchen window (skyline track, SPEC §3).
 *
 * Manhattan across the East River from Brooklyn at blue hour: a dense far-field city with
 * procedural lit windows, floodlit crowns and aviation lights; a suspension bridge with
 * necklace lights and traffic; the river with streaked, shimmering reflections and boats;
 * Brooklyn rooftops (water towers, string lights, fire escapes) in the near field; a blue-hour
 * sky with clouds, a couple of stars and a plane.
 *
 * API
 *   import { createSkyline } from "./world/skyline.js";
 *   const sky = await createSkyline({ quality: "high", url, loader, exposure: 1 });
 *   scene.add(sky.object);
 *   // every frame, before rendering (t = seconds; deterministic, so ?t= freezes it):
 *   sky.update(t);
 *   sky.setExposure(x);  // one scalar on every skyline emission/radiance, to balance against the interior
 *   sky.dispose();
 *
 * Options: quality "high" | "medium" | "low" (reflection resolution, sample counts, cloud detail);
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

export const WATER_Y = -20.0;
const QUALITY = {
	high: { refl: 0.5, streak: 14, clouds: 5 },
	medium: { refl: 0.35, streak: 10, clouds: 4 },
	low: { refl: 0.25, streak: 6, clouds: 3 },
};

// ------------------------------------------------------------------------------------- GLSL
const COMMON = /* glsl */ `
uniform float uTime;
uniform float uExposure;
uniform float uR0;
uniform float uRmax;
uniform float uReflect;
uniform float uPxScale;
uniform vec2 uViewport;
uniform float uDebug;
#define WATER_Y ${WATER_Y.toFixed(1)}
#define SUN_AZ -0.32

float h11(float p) { p = fract(p * .1031); p *= p + 33.33; p *= p + p; return fract(p); }
float h21(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float h31(vec3 p3) { p3 = fract(p3 * .1031); p3 += dot(p3, p3.zyx + 31.32); return fract((p3.x + p3.y) * p3.z); }
float vnoise(vec2 p) {
	vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3. - 2. * f);
	return mix(mix(h21(i), h21(i + vec2(1, 0)), u.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), u.x), u.y);
}

// Blue-hour sky radiance (linear, before exposure). d = normalized world direction.
vec3 skyColor(vec3 d) {
	float el = asin(clamp(d.y, -1., 1.));
	float az = atan(d.x, -d.z);
	float back = 0.55 + 0.45 * cos(az);                 // east (behind the camera) is darker
	vec3 zen = vec3(0.0015, 0.0055, 0.032);
	vec3 mid = vec3(0.004, 0.020, 0.105) * (0.75 + 0.25 * back);
	vec3 hor = vec3(0.022, 0.058, 0.165) * (0.6 + 0.4 * back);
	float e = max(el, 0.);
	vec3 c = mix(hor, mid, smoothstep(0.0, 0.25, e));
	c = mix(c, zen, smoothstep(0.2, 1.35, e));
	float da = az - SUN_AZ; da = atan(sin(da), cos(da));
	float glow = exp(-da * da / (2. * 0.75 * 0.75));
	c += vec3(0.36, 0.11, 0.022) * glow * exp(-e / 0.06);           // lingering orange band
	c += vec3(0.03, 0.06, 0.07) * exp(-pow((e - 0.13) / 0.06, 2.0)) * glow; // cyan transition above it
	c += vec3(0.040, 0.020, 0.018) * glow * exp(-e / 0.20);         // rose transition belt
	float fwd = exp(-pow(az / 0.85, 2.));
	c += vec3(0.075, 0.040, 0.018) * exp(-e / 0.025) * (0.35 + 0.65 * fwd); // city light dome
	if (el < 0.) c = mix(c, hor * 0.5, smoothstep(0., -0.06, el));
	return c;
}
// colour of the air between the camera and a distant point (looking along d)
vec3 hazeColor(vec3 d) { return skyColor(normalize(vec3(d.x, 0.045, d.z))) * vec3(0.72, 0.74, 0.9) + vec3(0.012, 0.006, 0.002); }
float hazeAmount(float dist, float y) {
	float dens = 1.0 / 4200.0 * (0.45 + 1.1 * exp(-(y - WATER_Y) / 70.0)) * smoothstep(300.0, 1600.0, dist);
	return 1.0 - exp(-dist * dens);
}
vec3 finish(vec3 c) { return c * uExposure; }
`;

// remap a world position along its view ray: identity up to uR0, then 1/r-linear compression into uRmax
const REMAP = /* glsl */ `
vec3 skyRemap(vec3 wp, out float trueDist) {
	vec3 d = wp - cameraPosition;
	float r = length(d);
	trueDist = r;
	if (r <= uR0) return wp;
	float inv = 1.0 / uRmax + (1.0 / uR0 - 1.0 / uRmax) * (uR0 / r);
	return cameraPosition + d * ((1.0 / inv) / r);
}
`;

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
const FACADE = /* glsl */ `
float pint(float x, float w) { float a = 0.5 - 0.5 * w; return floor(x) * w + clamp(fract(x) - a, 0., w); }
float pulse(float x, float w, float fw) { fw = max(fw, 1e-4); return (pint(x + 0.5 * fw, w) - pint(x - 0.5 * fw, w)) / fw; }
vec3 winPalette(float r, float warmBias) {
	// interior light colours: tungsten, warm LED, neutral, cool office, a rare blue TV
	vec3 c;
	float x = fract(r * 7.13);
	if (r < warmBias) c = x < 0.6 ? vec3(1.0, 0.56, 0.26) : vec3(1.0, 0.68, 0.40);
	else if (r < warmBias + (1. - warmBias) * 0.55) c = vec3(1.0, 0.86, 0.68);
	else if (r < 0.985) c = vec3(0.80, 0.90, 1.0);
	else c = vec3(0.45, 0.6, 1.0);
	return c;
}
// emitted radiance of a window grid; cell = metres per bay/floor; win = window fraction of the cell
// litFrac = mean lit fraction for this building; returns rgb, writes glass mask
vec3 windows(vec2 uv, float bid, vec2 cell, vec2 win, float litFrac, float warmBias, float officeness, float bright, out float glassMask) {
	vec2 c = uv / cell + vec2(h11(bid * 3.1) * 7.0, 0.0);
	vec2 fw = fwidth(c);
	vec2 id = floor(c);
	vec2 f = fract(c);
	float wm = pulse(c.x, win.x, fw.x) * pulse(c.y, win.y, fw.y);
	glassMask = wm;
	float typo = h11(bid * 13.37);
	if (typo < 0.16) litFrac *= 0.22;                         // a dark, mostly empty building
	else if (typo > 0.88) { litFrac = max(litFrac, 0.5); warmBias = 0.85; officeness = 0.0; }   // hotel / co-op: warm, dense
	float mech = floor(mix(11.0, 19.0, h11(bid * 2.9)));
	float isMech = step(mod(id.y + floor(h11(bid * 6.1) * mech), mech), 0.5);   // dark mechanical floors
	float fr = h21(vec2(bid, id.y));
	// occupancy: rooms/tenants form runs along each floor; vertical clusters of busy floors
	float run = vnoise(vec2(id.x * 0.29 + fr * 57.0, bid * 0.73));
	float cluster = vnoise(vec2(bid * 1.7, id.y * 0.17));
	float p = litFrac * 2.4 * run * run * (0.45 + 1.1 * cluster);
	// office floors: some floors mostly on (cleaners, late workers), still broken into sections
	float zone = h21(vec2(bid + floor(id.x / 14.0) * 7.1, id.y));      // tenants lease floor-zones
	float busy = step(mix(fr, zone, 0.35), litFrac * 1.1);
	float pOff = busy * (0.72 + 0.25 * run) + 0.015;
	p = clamp(mix(p, pOff, officeness), 0.0, 0.97);
	float cr = h31(vec3(bid, id));
	float lit = step(cr, p) * (1.0 - isMech);
	// slow on/off changes for a few windows
	float tg = h31(vec3(id.yx, bid + 9.17));
	if (tg < 0.04) {
		float P = 25. + 140. * h11(tg * 811.);
		lit = step(0.35, fract(uTime / P + tg * 37.));
	}
	// per-building palette bias, per-window variation, a rare bright lamp right by the glass
	float wb = clamp(warmBias + (h11(bid * 4.37) - 0.5) * 0.7, 0.0, 1.0);
	vec3 wc = winPalette(h31(vec3(id, bid * 0.37)), wb);
	vec3 meanC = mix(mix(vec3(1.0, 0.86, 0.68), vec3(0.86, 0.9, 1.0), 0.45), vec3(1.0, 0.6, 0.3), wb);
	float var = 0.35 + 0.9 * h31(vec3(id + 3.3, bid));
	var *= h31(vec3(id - 1.7, bid)) < 0.03 ? 3.0 : 1.0;
	float blind = h31(vec3(id - 5.1, bid));
	float iy = clamp(f.y, 0., 1.);
	float interior = mix(0.7, 1.25, iy) * (blind > 0.7 ? mix(0.3, 1.0, step(iy, 1.0 - (blind - 0.7) * 2.5)) : 1.0);
	float filt = smoothstep(0.55, 1.4, max(fw.x, fw.y));
	float meanLit = clamp(mix(litFrac * 1.05, litFrac * 0.8 + 0.02, officeness), 0.0, 1.0) * 0.6;
	float litM = mix(lit * var * interior, meanLit, filt);
	vec3 colM = mix(wc, meanC, filt);
	litM = mix(litM, meanLit, smoothstep(0.6, 1.6, fw.y));
	float bb = mix(0.35, 1.35, h11(bid * 7.71));       // per-building dimmer
	return colM * litM * wm * bright * bb;
}
`;

const CITY_FS = /* glsl */ `
${COMMON}
${FACADE}
varying vec2 vUv;
flat varying vec3 vInfo;
flat varying vec3 vInfo2;
varying vec3 vN;
varying vec3 vW;
varying float vDist;
#include <common>
#include <logdepthbuf_pars_fragment>

vec3 crownPalette(float s) {
	if (s < 0.2) return vec3(1.0, 0.62, 0.26);      // gold
	if (s < 0.4) return vec3(1.0, 0.78, 0.52);      // warm white
	if (s < 0.6) return vec3(0.92, 0.94, 1.0);      // cool white
	if (s < 0.8) return vec3(0.80, 0.86, 1.0);      // silver
	return vec3(1.0, 0.70, 0.40);
}

void main() {
	#include <logdepthbuf_fragment>
	if (uReflect > 0.5 && vW.y < WATER_Y) discard;
	float bid = floor(vInfo.x + 0.5);
	int ty = int(vInfo.y + 0.5);
	float g = vInfo.z;
	float topY = vInfo2.x, crownY = vInfo2.y, s2 = vInfo2.z;
	vec3 N = normalize(vN);
	vec3 V = normalize(vW - cameraPosition);
	float hb = h11(bid * 0.731 + 0.17);
	float hb2 = h11(bid * 1.913 + 0.51);
	float hgt = vW.y - g;
	// ambient light on facades: sky dome seen by the surface + warm street glow from below
	vec3 skyN = skyColor(normalize(vec3(N.x, max(N.y, 0.0) + 0.35, N.z)));
	vec3 street = vec3(1.0, 0.55, 0.24) * 0.025 * exp(-hgt / 18.0);
	vec3 amb = skyN * 0.55 + street + vec3(0.002, 0.0016, 0.0013);
	vec3 col = vec3(0.0);
	float gm = 0.0;
	if (ty <= 4) {
		vec2 cell; vec2 win; float litLo, litHi, warm, office, bright; vec3 alb;
		if (ty == 0) {          // mid-rise brick/stone
			cell = vec2(mix(1.6, 2.4, hb2), 3.1); win = vec2(0.5, 0.55); litLo = 0.06; litHi = 0.32; warm = 0.62; office = 0.0; bright = 0.9;
			alb = mix(vec3(0.21, 0.11, 0.075), vec3(0.32, 0.29, 0.25), hb);
		} else if (ty == 1) {   // office grid
			cell = vec2(mix(1.3, 2.6, hb2), mix(3.7, 4.3, hb)); win = vec2(mix(0.6, 0.9, hb2), 0.6); litLo = 0.10; litHi = 0.42; warm = 0.2; office = 0.85; bright = 0.9;
			alb = mix(vec3(0.16, 0.16, 0.17), vec3(0.30, 0.29, 0.27), hb);
		} else if (ty == 2) {   // glass curtain wall
			cell = vec2(mix(1.2, 3.0, hb2), 4.1); win = vec2(0.97, 0.8); litLo = 0.08; litHi = 0.36; warm = 0.25; office = 0.92; bright = 0.75;
			alb = vec3(0.03, 0.04, 0.05);
		} else if (ty == 3) {   // deco stone
			cell = vec2(mix(1.7, 2.1, hb2), 3.5); win = vec2(0.5, 0.62); litLo = 0.15; litHi = 0.45; warm = 0.5; office = 0.35; bright = 0.9;
			alb = mix(vec3(0.33, 0.30, 0.26), vec3(0.42, 0.37, 0.30), hb);
		} else {                // pencil supertall
			cell = vec2(2.8, 4.6); win = vec2(0.86, 0.84); litLo = 0.16; litHi = 0.36; warm = 0.7; office = 0.0; bright = 1.0;
			alb = vec3(0.05, 0.05, 0.06);
		}
		// lobbies and mechanical floors
		vec3 wc = windows(vUv, bid, cell, win, mix(litLo, litHi, hb), warm, office, bright, gm);
		if (ty == 4) {   // mechanical bands every ~14 floors: dark louvres with a thin lit reveal
			float fl = vUv.y / cell.y;
			float band = step(fract(fl / 14.0 + hb), 1.0 / 14.0);
			wc *= 1.0 - band;
		}
		if (hgt < 12.0 && abs(g - (-18.5)) < 0.2) {
			float shop = pulse(vUv.x / 7.0 + hb2 * 3.0, 0.7, fwidth(vUv.x / 7.0)) * smoothstep(5.5, 4.5, hgt) * step(0.8, hgt);
			float sh = h21(vec2(bid, floor(vUv.x / 7.0 + hb2 * 3.0)));
			wc += mix(vec3(1.0, 0.62, 0.32), vec3(0.9, 0.95, 1.0), step(0.75, sh)) * shop * (0.08 + 0.5 * sh * sh) * step(0.3, sh);
			wc += vec3(1.0, 0.55, 0.25) * 0.06 * smoothstep(12.0, 0.0, hgt);   // street-light wash
		}
		// glass reflects the sky; masonry takes ambient light
		vec3 R = reflect(V, N);
		R.y = abs(R.y);
		float fres = 0.04 + 0.96 * pow(1.0 - max(dot(-V, N), 0.0), 5.0);
		vec3 refl = skyColor(normalize(R)) * (ty == 2 || ty == 4 ? mix(0.55, 0.95, fres) : 0.12 * fres);
		if (ty == 2) {
			// curtain wall: mullions + spandrels faintly visible, sky reflection everywhere
			float mull = 1.0 - pulse(vUv.x / 1.5, 0.06, fwidth(vUv.x / 1.5)) * 0.6;
			float ceil_ = 0.55 + 0.9 * smoothstep(0.55, 0.95, fract(vUv.y / cell.y));
			col = alb * amb * 0.5 + refl * (0.7 + 0.3 * vnoise(vUv * vec2(0.02, 0.05) + bid)) * mull + wc * ceil_;
		} else if (ty == 4) {
			col = alb * amb + refl * 0.75 * mix(0.6, 1.0, gm) + wc;
		} else {
			vec3 facade = alb * amb;
			vec3 glass = vec3(0.012, 0.015, 0.02) + refl * 2.5;
			col = mix(facade, glass, gm * 0.85) + wc;
		}
		// floodlit upper tiers of deco towers
		if (ty == 3 && crownY > g) {
			float k = smoothstep(crownY - 50.0, crownY, vW.y);
			col += crownPalette(s2) * crownPalette(s2) * alb * 0.8 * k * (0.6 + 0.4 * pulse(vUv.x / 3.0, 0.5, fwidth(vUv.x / 3.0)));
		}
	} else if (ty == 5) {       // floodlit crown
		float k = clamp((vW.y - crownY) / max(topY - crownY, 1.0), 0.0, 1.0);
		float ribs = 0.55 + 0.45 * pulse(vUv.x / 2.4, 0.45, fwidth(vUv.x / 2.4));
		float slit = pulse(vUv.y / 2.2, 0.5, fwidth(vUv.y / 2.2));
		vec3 cc = crownPalette(s2);
		float up = 0.9 + 1.2 * (1.0 - fract((vW.y - crownY) / 9.0)); // each step lit from its base
		col = cc * cc * (0.35 + 0.65 * k) * ribs * mix(0.8, 1.15, slit) * up * 0.9;
		if (N.y > 0.7) col *= 0.4;
	} else if (ty == 6) {       // roofs, bulkheads
		col = vec3(0.07, 0.068, 0.065) * amb;
	} else if (ty == 7) {       // steel
		vec3 R = reflect(V, N);
		col = vec3(0.04) * amb + skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * 0.12;
		// bridge deck underside: warm spill from the roadway lamps
		col += vec3(1.0, 0.6, 0.3) * 0.08 * smoothstep(-0.2, 0.6, N.y);
	} else if (ty == 8) {       // ground
		float n = vnoise(vW.xz * 0.02) * vnoise(vW.xz * 0.11 + 3.0);
		col = vec3(0.02, 0.018, 0.016) + vec3(1.0, 0.55, 0.25) * 0.12 * n;
	} else {                    // ty 9: floodlit masonry (bridge towers, anchorages)
		vec3 stone = vec3(0.55, 0.47, 0.38);
		float course = pulse(vW.y / 1.1, 0.92, fwidth(vW.y / 1.1));
		float grime = 0.75 + 0.25 * vnoise(vec2(vUv.x * 0.15, vW.y * 0.04) + bid);
		float above = vW.y - crownY;                  // crownY = deck height for masonry
		// floodlights at deck level throw light up the faces; spots at the waterline light the piers
		float flood = 1.4 * exp(-max(above, 0.0) / 20.0) * step(-1.0, above)
		            + 0.9 * exp(-max(vW.y - WATER_Y, 0.0) / 10.0)
		            + 0.35 * exp(-max(topY - vW.y, 0.0) / 4.0) + 0.06;
		// pools: fixtures every ~9 m across the face
		float pool = 0.6 + 0.4 * pow(abs(sin(vUv.x * 0.35)), 2.0);
		float face = 0.45 + 0.55 * abs(dot(N.xz, normalize(vec2(-0.17, -0.98))));
		col = stone * (amb * 0.7 + vec3(1.0, 0.60, 0.30) * 0.085 * flood * pool * face) * mix(0.8, 1.0, course) * grime;
	}
	// atmospheric haze
	float hz = hazeAmount(vDist, vW.y);
	col = col * (1.0 - hz) + hazeColor(V) * hz;
	gl_FragColor = vec4(finish(col), 1.0);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;

const NEAR_FS = /* glsl */ `
${COMMON}
${FACADE}
varying vec2 vUv;
flat varying vec3 vInfo;
flat varying vec3 vInfo2;
varying vec3 vN;
varying vec3 vW;
varying float vDist;
#include <common>
#include <logdepthbuf_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	if (uReflect > 0.5 && vW.y < WATER_Y) discard;
	float bid = floor(vInfo.x + 0.5);
	int ty = int(vInfo.y + 0.5);
	float g = vInfo.z;
	float topY = vInfo2.x, s2 = vInfo2.z;
	vec3 N = normalize(vN);
	vec3 V = normalize(vW - cameraPosition);
	float hb = h11(bid * 0.731 + 0.17);
	float hgt = vW.y - g;
	vec3 skyN = skyColor(normalize(vec3(N.x, max(N.y, 0.0) + 0.3, N.z)));
	// irradiance: sky, sodium street light from below, the city glow from the west (-Z)
	vec3 irr = skyN * 1.8 + vec3(0.006, 0.0045, 0.003)
		+ vec3(1.0, 0.52, 0.22) * 0.10 * exp(-max(vW.y - (-17.0), 0.0) / 9.0) * (0.4 + 0.6 * max(-N.y, 0.0) + 0.3 * max(N.z, 0.0))
		+ vec3(0.30, 0.20, 0.13) * 0.10 * max(-N.z, 0.0);
	vec3 col;
	if (ty == 20 || ty == 26) {   // brick wall with windows (26: lit door / cabin glazing)
		// running-bond brick: 0.2 x 0.067 m bricks, 1 cm mortar, per-brick colour jitter, box-filtered
		vec2 bu = vec2(vUv.x / 0.205, vUv.y / 0.0675);
		float row = floor(bu.y);
		bu.x += 0.5 * mod(row, 2.0);
		vec2 bfw = fwidth(bu);
		float mortar = 1.0 - pulse(bu.x, 0.95, bfw.x) * pulse(bu.y, 0.86, bfw.y);
		float bj = h31(vec3(floor(bu), bid));
		float bfilt = smoothstep(0.3, 0.9, max(bfw.x, bfw.y));
		vec3 base = mix(vec3(0.30, 0.12, 0.075), vec3(0.34, 0.22, 0.15), hb);
		vec3 brickC = base * mix(mix(0.72, 1.22, bj), 1.0, bfilt) * mix(vec3(1.0), vec3(0.85, 0.95, 1.05), step(0.93, bj) * (1.0 - bfilt));
		vec3 alb = mix(brickC, vec3(0.34, 0.32, 0.29), mortar * 0.8);
		// weathering: soot streaks running down from the parapet and the window sills, darker near the top
		float streak = vnoise(vec2(vUv.x * 1.7, vUv.y * 0.06) + bid);
		float soot = smoothstep(4.0, 0.0, topY - vW.y) * 0.35 + (1.0 - streak) * 0.3;
		alb *= 1.0 - soot;
		alb *= 0.85 + 0.3 * vnoise(vUv * vec2(0.25, 0.1) + bid * 3.0);
		col = alb * irr;
		if (ty == 26) {
			if (N.y > 0.5) {   // skylight glazing: warm room light below, wired glass
				float wire = pulse(vUv.x / 0.15, 0.08, fwidth(vUv.x / 0.15)) + pulse(vUv.y / 0.15, 0.08, fwidth(vUv.y / 0.15));
				col = vec3(1.0, 0.6, 0.3) * 0.22 * s2 * (0.7 + 0.3 * vnoise(vUv * 2.0)) * (1.0 - 0.5 * clamp(wire, 0.0, 1.0));
			} else {           // stair door: steel frame, wired-glass upper light, dark painted lower panel
				float fr = 1.0 - pulse(vUv.x / 0.9, 0.84, fwidth(vUv.x / 0.9)) * pulse(vUv.y / 2.1, 0.94, fwidth(vUv.y / 2.1));
				float glassP = step(1.15, vUv.y) * step(vUv.y, 1.9) * step(0.18, vUv.x) * step(vUv.x, 0.72);
				vec3 panel = vec3(0.05, 0.045, 0.04) * irr * 3.0 + vec3(1.0, 0.6, 0.3) * 0.015 * s2;
				vec3 lite = vec3(1.0, 0.62, 0.32) * 0.35 * s2 * (0.75 + 0.25 * vnoise(vUv * 6.0));
				col = mix(mix(panel, lite, glassP), vec3(0.02) * irr, fr);
			}
		} else if (abs(N.y) < 0.5 && hgt > 3.0 && vW.y < topY - 1.4) {
			// punched windows: painted frame, stone sill and lintel, interior-mapped rooms
			vec2 cell = vec2(mix(1.9, 2.4, hb), 3.3);
			vec2 c = vUv / cell + vec2(h11(bid * 3.1) * 7.0, 0.0);
			vec2 id = floor(c), f = fract(c);
			vec2 fw = fwidth(c);
			vec2 ws = vec2(0.42, 0.5) ;                     // opening size as a fraction of the cell
			vec2 lo = 0.5 - ws * 0.5, hi = 0.5 + ws * 0.5;
			vec2 trimW = vec2(0.035 / cell.x * 2.4, 0.035 / cell.y * 2.4);
			float inO = pulse(c.x, ws.x, fw.x) * pulse(c.y, ws.y, fw.y);
			float inF = pulse(c.x, ws.x + trimW.x * 2.0, fw.x) * pulse(c.y, ws.y + trimW.y * 2.0, fw.y);
			float sill = pulse(c.x, ws.x + 0.08, fw.x) * pulse(c.y - (lo.y - 0.025), 0.05, fw.y);
			float lintel = pulse(c.x, ws.x + 0.05, fw.x) * pulse(c.y - (hi.y + 0.03), 0.06, fw.y);
			vec3 stone = vec3(0.40, 0.38, 0.34) * irr * (0.8 + 0.2 * vnoise(vUv * 4.0));
			col = mix(col, stone, max(sill, lintel));
			float trimDark = step(0.5, h11(bid * 9.1));
			vec3 trimC = mix(vec3(0.42, 0.41, 0.38), vec3(0.03), trimDark) * irr;
			col = mix(col, trimC, clamp(inF - inO, 0.0, 1.0));
			// interior mapping: room 3.6 m deep behind the glass
			vec3 T = normalize(cross(vec3(0.0, 1.0, 0.0), N));
			vec3 rd = vec3(dot(V, T) / cell.x, dot(V, vec3(0, 1, 0)) / cell.y, dot(V, -N) / 3.6);
			vec2 lp = (f - lo) / ws;                         // 0..1 across the opening
			vec3 ro = vec3(lp, 0.0);
			vec3 rdn = rd / vec3(ws, 1.0);
			vec3 tw = max((step(0.0, rdn) - ro) / rdn, (step(0.0, -rdn) * -1.0 + 1.0 - 1.0 - ro) / rdn);
			vec3 t1 = (vec3(1.0) - ro) / rdn, t0 = (vec3(0.0) - ro) / rdn;
			vec3 tm = max(t0, t1);
			float th = min(min(tm.x, tm.y), tm.z);
			vec3 hp = ro + rdn * th;
			float r1 = h31(vec3(id, bid)), r2 = h31(vec3(id + 7.7, bid)), r3 = h31(vec3(id - 3.1, bid));
			float occ = mix(0.12, 0.42, h11(bid * 5.3));
			float lit = step(r1, occ);
			float tg = h31(vec3(id.yx, bid + 9.17));
			if (tg < 0.06) lit = step(0.35, fract(uTime / (30.0 + 90.0 * r3) + tg * 37.0));
			vec3 wallC = mix(vec3(0.85, 0.75, 0.6), vec3(0.6, 0.7, 0.75), step(0.7, r2));
			vec3 lamp = mix(vec3(1.0, 0.62, 0.32), vec3(1.0, 0.8, 0.6), r3) * (0.9 + 1.4 * r2);
			vec3 room;
			if (th == tm.z) room = wallC * (0.55 + 0.45 * hp.y);                       // back wall, lamp-lit
			else if (th == tm.y) room = wallC * 0.9 * (1.0 - 0.6 * length(hp.xz - 0.5)); // ceiling
			else if (hp.y < 0.0 + 1e-3 || th == tm.y) room = vec3(0.3, 0.2, 0.12);
			else room = wallC * 0.6;
			if (rdn.y < 0.0 && th == tm.y) room = vec3(0.32, 0.2, 0.12) * 0.8;            // floor
			room *= lamp * 0.55;
			// curtains / blinds
			float cur = r2 > 0.45 ? smoothstep(0.32, 0.28, abs(lp.x - 0.5) - 0.18 - 0.1 * r3) : 0.0;
			vec3 curC = mix(vec3(0.9, 0.55, 0.3), vec3(0.8, 0.75, 0.65), r3) * lamp * 0.45 * (0.8 + 0.2 * sin(lp.x * 60.0));
			room = mix(room, curC, 1.0 - cur);
			if (r2 > 0.85) room = mix(room, vec3(1.0, 0.75, 0.5) * lamp * 0.35, step(1.0 - lp.y, 0.55) * 0.9); // blind half down
			vec3 R = reflect(V, N);
			vec3 refl = skyColor(normalize(vec3(R.x, abs(R.y) + 0.05, R.z)));
			float fres = 0.06 + 0.94 * pow(1.0 - abs(dot(V, N)), 5.0);
			vec3 dark = vec3(0.006, 0.006, 0.008) + mix(vec3(0.0), wallC * 0.01, r2);
			vec3 glass = mix(lit > 0.5 ? room : dark, refl * 0.5, fres * (lit > 0.5 ? 0.25 : 0.8));
			float filt = smoothstep(0.4, 1.2, max(fw.x, fw.y));
			glass = mix(glass, vec3(1.0, 0.6, 0.3) * occ * 0.25 + refl * 0.15, filt);
			col = mix(col, glass, inO);
			// light spill from lit windows onto the brick just below / around
		}
	} else if (ty == 21) {   // tar / membrane roof: seams, patches, gravel, puddles reflecting the city sky
		vec2 rp = vW.xz;
		float n = vnoise(rp * 0.7) * 0.5 + vnoise(rp * 3.1) * 0.3 + vnoise(rp * 13.0) * 0.2;
		float seam = pulse(rp.x / 0.92 + vnoise(rp * 0.1) * 0.3, 0.04, fwidth(rp.x / 0.92));
		float patchM = smoothstep(0.62, 0.66, vnoise(rp * 0.35 + bid));
		vec3 alb = mix(vec3(0.085, 0.083, 0.08), vec3(0.16, 0.15, 0.14), patchM) * (0.7 + 0.55 * n);
		alb *= 1.0 - seam * 0.35;
		float puddle = smoothstep(0.71, 0.74, vnoise(rp * 0.3 + bid * 1.7) * 0.6 + vnoise(rp * 1.7) * 0.4) * 0.85;
		vec3 R = reflect(V, vec3(0.0, 1.0, 0.0));
		vec3 refl = skyColor(normalize(vec3(R.x, abs(R.y), R.z)));
		float fres = 0.02 + 0.98 * pow(1.0 - abs(V.y), 5.0);
		col = alb * irr;
		col = mix(col, vec3(0.003) + refl * (0.08 + 0.25 * fres), puddle * 0.7);
	} else if (ty == 22) {   // painted sheet metal / HVAC / hulls
		float mould = pulse(vUv.y / 0.18, 0.5, fwidth(vUv.y / 0.18));
		col = vec3(0.075, 0.07, 0.065) * irr * (0.75 + 0.35 * vnoise(vUv * vec2(1.0, 4.0) + bid)) * mix(0.7, 1.0, mould);
		vec3 R = reflect(V, N);
		col += skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * 0.025 * mould;
	} else if (ty == 23) {   // water-tank cedar staves with steel hoops
		float ang = atan(vW.x - floor(vW.x), 1.0);
		float stave = pulse(vUv.x / 0.14, 0.86, fwidth(vUv.x / 0.14));
		float hoop = pulse(vUv.y / 0.55 + 0.5, 0.12, fwidth(vUv.y / 0.55));
		vec3 alb = vec3(0.21, 0.17, 0.13) * (0.75 + 0.4 * vnoise(vec2(vUv.x * 3.0, vUv.y * 0.4) + bid));
		alb *= mix(0.7, 1.0, stave);
		alb = mix(alb, vec3(0.06), hoop * 0.8);
		col = alb * irr;
	} else if (ty == 24) {   // black iron
		col = vec3(0.025) * irr;
		vec3 R = reflect(V, N);
		col += skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * 0.04;
	} else if (ty == 27) {   // asphalt streets / waterfront ground, sodium pools under the lamps
		float n = vnoise(vW.xz * 0.3) * 0.6 + vnoise(vW.xz * 2.3) * 0.4;
		vec2 lp = vec2(mod(vW.x + 15.5, 31.0) - 15.5, 0.0);
		float pool = exp(-dot(lp, lp) / 60.0);
		col = vec3(0.05, 0.048, 0.046) * irr * (0.7 + 0.5 * n) + vec3(1.0, 0.55, 0.24) * 0.05 * pool * (0.6 + 0.4 * n);
	} else {                 // 25 limestone coping / piers
		col = vec3(0.24, 0.23, 0.21) * irr * (0.75 + 0.35 * vnoise(vUv * 1.5)) * (N.y > 0.5 ? 0.6 : 1.0);
	}
	float hz = hazeAmount(vDist, vW.y) * 0.7;
	col = col * (1.0 - hz) + hazeColor(V) * hz;
	gl_FragColor = vec4(finish(col), 1.0);
	if (uDebug > 0.5 && uDebug < 1.5) gl_FragColor = vec4(fract(vUv * 0.5), fract(vInfo.x * 0.137), 1.0);
	if (uDebug > 1.5) { float gm; vec2 c = vUv / vec2(2.0, 3.3); vec2 fw = fwidth(c); vec2 id = floor(c);
		if (uDebug < 2.5) gl_FragColor = vec4(pulse(c.x, 0.45, fw.x) * pulse(c.y, 0.5, fw.y), fract(id.y * 0.1), h31(vec3(bid, id)), 1.0);
		else if (uDebug < 3.5) gl_FragColor = vec4(fw * 50.0, 0.0, 1.0);
		else gl_FragColor = vec4(windows(vUv, bid, vec2(2.0, 3.3), vec2(0.45, 0.5), 0.3, 0.92, 0.0, 1.0, gm), 1.0); }
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;

// ----- point lights (static lamps, aviation, necklace bulbs, string lights)
const LIGHTS_VS = /* glsl */ `
${COMMON}
${REMAP}
attribute vec3 _lc;
attribute vec3 _lp;
attribute vec3 _lq;
varying vec3 vCol;
varying float vPx;
#include <common>
#include <logdepthbuf_pars_vertex>
void main() {
	vec4 wp = modelMatrix * vec4(position, 1.0);
	float td;
	vec3 rp = skyRemap(wp.xyz, td);
	vec4 cp = projectionMatrix * viewMatrix * vec4(rp, 1.0);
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
	if (uReflect > 0.5 && wp.y < WATER_Y) vCol = vec3(0.0);
	vPx = pxd;
	gl_PointSize = pxd * 4.0;
	#include <logdepthbuf_vertex>
}
`;
const LIGHTS_FS = /* glsl */ `
${COMMON}
varying vec3 vCol;
varying float vPx;
#include <common>
#include <logdepthbuf_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	float r = length(gl_PointCoord - 0.5) * 4.0 * vPx;     // distance from centre in px
	float core = exp(-pow(r / (0.55 * vPx), 2.0));
	float halo = 0.045 * exp(-r / (0.9 * vPx));
	float a = core + halo;
	if (a < 0.002) discard;
	gl_FragColor = vec4(finish(vCol * a), 1.0);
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
const SKY_VS = /* glsl */ `
${COMMON}
varying vec3 vDir;
#include <common>
#include <logdepthbuf_pars_vertex>
void main() {
	vDir = position;
	vec3 rp = cameraPosition + normalize(position) * uRmax * 0.98;
	gl_Position = projectionMatrix * viewMatrix * vec4(rp, 1.0);
	#include <logdepthbuf_vertex>
}
`;
const SKY_FS = (q) => /* glsl */ `
${COMMON}
varying vec3 vDir;
#include <common>
#include <logdepthbuf_pars_fragment>
float fbm(vec2 p) {
	float a = 0.5, s = 0.0;
	for (int i = 0; i < ${q.clouds}; i++) { s += a * vnoise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; }
	return s;
}
void main() {
	#include <logdepthbuf_fragment>
	vec3 d = normalize(vDir);
	if (uReflect > 0.5) d.y = abs(d.y);
	vec3 col = skyColor(d);
	float el = d.y;
	if (el > 0.0) {
		// soft stratocumulus deck ~1.8 km up, lit from below by the city and the last of the dusk
		vec2 p = d.xz / max(el, 0.03) * 1.8 + vec2(uTime * 0.0009, uTime * 0.0004);
		vec2 w = vec2(fbm(p * 0.55 + 3.1), fbm(p * 0.55 - 7.3));
		float n = fbm(p * 0.9 + w * 1.6);
		float band = smoothstep(0.03, 0.12, el) * (1.0 - smoothstep(0.5, 0.95, el));
		float dens = smoothstep(0.56, 0.80, n) * band;
		float az = atan(d.x, -d.z);
		float da = az - SUN_AZ; da = atan(sin(da), cos(da));
		vec3 under = vec3(0.20, 0.10, 0.06) * (0.45 + exp(-da * da / 0.5)) * exp(-el / 0.22) + vec3(0.035, 0.03, 0.045);
		float thick = smoothstep(0.55, 0.9, n);
		vec3 cloud = mix(under * 1.15, skyColor(d) * 0.55, thick * 0.7);   // thin edges glow with city light, thick cores go dark
		col = mix(col, cloud, dens * 0.85);
		// a couple of early stars
		vec3 st1 = normalize(vec3(-0.35, 0.42, -0.83)), st2 = normalize(vec3(0.42, 0.55, -0.72));
		float tw = 0.8 + 0.2 * vnoise(vec2(uTime * 3.0, 1.0));
		col += vec3(1.0, 0.95, 0.85) * 0.5 * smoothstep(0.99998, 1.0, dot(d, st1)) * tw * (1.0 - dens);
		col += vec3(0.85, 0.9, 1.0) * 0.3 * smoothstep(0.99999, 1.0, dot(d, st2)) * (1.0 - dens);
	}
	gl_FragColor = vec4(finish(col), 1.0);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;

// ----- water
const WATER_VS = /* glsl */ `
${COMMON}
${REMAP}
varying vec3 vRP;
#include <common>
#include <logdepthbuf_pars_vertex>
void main() {
	vec4 wp = modelMatrix * vec4(position, 1.0);
	float td;
	vec3 rp = skyRemap(wp.xyz, td);
	vRP = rp;
	gl_Position = projectionMatrix * viewMatrix * vec4(rp, 1.0);
	#include <logdepthbuf_vertex>
}
`;
const WATER_FS = (q) => /* glsl */ `
${COMMON}
uniform sampler2D tRefl;
uniform mat4 uReflMat;
uniform float uHasRefl;
varying vec3 vRP;
#include <common>
#include <logdepthbuf_pars_fragment>
float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
void main() {
	#include <logdepthbuf_fragment>
	vec3 V = normalize(vRP - cameraPosition);
	if (V.y > -1e-4) discard;
	float t = (WATER_Y - cameraPosition.y) / V.y;
	vec3 P = cameraPosition + V * t;               // exact point on the river
	float dist = t;
	// wind ripples: crests run roughly along x; their slopes break reflections into shimmering dashes
	vec2 wp = P.xz;
	float tt = uTime;
	float n1 = vnoise(vec2(wp.x * 0.06, wp.y * 0.25 + tt * 0.9));
	float n2 = vnoise(vec2(wp.x * 0.11 - tt * 0.2, wp.y * 1.3 - tt * 1.4));
	float n3 = vnoise(vec2(wp.x * 0.02 + tt * 0.05, wp.y * 0.12 + tt * 0.25));
	float slope = (n1 - 0.5) * 0.9 + (n2 - 0.5) * 0.6;
	vec3 N = normalize(vec3(slope * 0.05, 1.0, (n3 - 0.5) * 0.08 + (n2 - 0.5) * 0.04));
	vec3 R = reflect(V, N);
	float cosI = max(dot(-V, vec3(0, 1, 0)), 0.0);
	float fres = 0.02 + 0.98 * pow(1.0 - cosI, 5.0);
	vec3 refl;
	if (uHasRefl > 0.5) {
		vec4 c = uReflMat * vec4(P, 1.0);
		vec2 uv = c.xy / c.w;
		// streak: lights smear vertically, more with distance (grazing); horizontal jitter from ripples
		// Glossy river: each light smears into a long vertical column (normals tilt in the view plane at grazing
		// incidence). Wave bands at increasing distance shift the column sideways and modulate it, breaking it
		// into the shimmering dashes of blue-hour river photos. Deterministic taps: stable without TAA.
		float streakLen = clamp(0.035 + 26.0 / dist, 0.035, 0.2);
		float band = wp.y * 0.32 + tt * 0.55;
		float jx = (vnoise(vec2(wp.x * 0.012, band)) - 0.5) * 0.010 + (vnoise(vec2(wp.x * 0.05, band * 2.3)) - 0.5) * 0.004;
		float dash = 0.45 + 1.1 * smoothstep(0.25, 0.75, vnoise(vec2(wp.x * 0.025, wp.y * 0.8 + tt * 0.9)));
		vec3 acc = vec3(0.0); float wsum = 0.0;
		for (int i = 0; i < ${q.streak}; i++) {
			float k = (float(i) + 0.5) / float(${q.streak}) * 2.0 - 1.0;
			float wk = exp(-k * k * 2.5);
			acc += texture2D(tRefl, uv + vec2(jx, k * streakLen)).rgb * wk;
			wsum += wk;
		}
		refl = acc / wsum * dash;
		refl = max(refl, texture2D(tRefl, uv + vec2(jx, 0.0)).rgb * 0.3);
	} else {
		refl = skyColor(normalize(vec3(R.x, abs(R.y), R.z)));
	}
	vec3 deep = vec3(0.002, 0.004, 0.008);
	vec3 col = deep * (0.5 + skyColor(vec3(0, 1, 0)) * 8.0) + refl * fres * 0.6;
	// sparkle on the ripples catching the sky
	col += skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * 0.12 * smoothstep(0.8, 0.95, n2) * fres;
	float hz = hazeAmount(dist, WATER_Y) * 0.8;
	col = col * (1.0 - hz) + hazeColor(V) * hz;
	gl_FragColor = vec4(finish(col), 1.0);
	if (uDebug > 4.5) { vec4 c = uReflMat * vec4(P, 1.0); vec2 uv = c.xy / c.w; gl_FragColor = vec4(texture2D(tRefl, uv).rgb * 3.0, 1.0); if (uDebug > 5.5) gl_FragColor = vec4(fract(uv * 4.0), 0.0, 1.0); }
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;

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

export async function createSkyline({ quality = "high", url = "/assets/models/skyline.glb", loader, exposure = 1, reflections = true } = {}) {
	const q = QUALITY[quality] || QUALITY.high;
	loader = loader || new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
	const gltf = await loader.loadAsync(url);
	const src = gltf.scene.getObjectByName("skyline") || gltf.scene;

	const uniforms = {
		uTime: { value: 0 },
		uExposure: { value: exposure },
		uR0: { value: 200 },
		uRmax: { value: 900 },
		uReflect: { value: 0 },
		uPxScale: { value: 1000 },
		uViewport: { value: new THREE.Vector2(1600, 1000) },
		uDebug: { value: 0 },
	};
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
	take("bridge", matCity, 100);
	take("near", matNear, 100, false);
	take("lights", matLights, 102);
	take("traffic", matTraffic, 103);
	const linesSrc = src.getObjectByName("lines");
	if (linesSrc) {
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
	wg.translate(0, WATER_Y, -W / 2 - 230);
	const reflRT = new THREE.WebGLRenderTarget(16, 16, { type: THREE.HalfFloatType, depthBuffer: true });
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
		uniforms,
		_debug: { reflRT, reflCam, reflScene },
		dispose() {
			reflRT.dispose();
			object.traverse((o) => { o.geometry?.dispose(); });
			[matCity, matNear, matLights, matTraffic, matLines, matSky, matWater].forEach((m) => m.dispose());
		},
	};
}
