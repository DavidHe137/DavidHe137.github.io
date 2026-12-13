// Manhattan Bridge + Brooklyn Bridge shading (owner: skyline bridges unit). Rain-wet steel and granite, types 70-89.
// Geometry: tools/blender/gen_bridge_{common,manhattan,brooklyn}.py. Facts: docs/facts/skyline_bridges.json.
//
// Exports
//   BRIDGE_GLSL      GLSL functions; needs ${COMMON} and FACADE's pulse() before it. Entry point:
//                      vec3 bridgeShade(int ty, vec2 uv, vec3 info, vec3 info2, vec3 N, vec3 V, vec3 W)
//                    uv must be the generator's (u, v): pass vec2(vUv.x, 1.0 - vUv.y), since the glTF exporter flips v.
//                    may `discard` (truss lattice). Wire into CITY_FS as:  else if (ty >= 70 && ty < 90) col = bridgeShade(...);
//   BRIDGE_FS        a complete fragment shader for the "bridge" mesh (same varyings as SURF_VS): mk(SURF_VS, BRIDGE_FS)
//   BRIDGE_LINE_GLSL vec3 bridgeLineColor(int kind, float lit) for line kinds 3 (Manhattan Bridge rope) and 4 (Brooklyn
//                    Bridge rope); lit = _LW.z, the per-vertex lamp exposure baked by the generator (0..1).
//   createTrains({ src, uniforms }) -> THREE.Mesh | null: the subway trains on the Manhattan Bridge (see below). It also calls
//   installBridgeUniforms(uniforms), which adds uBrLampP/uBrLampC (hero lamps from the generated skyline_bridge_lamps.js) that
//   BRIDGE_FS uses for GGX wet glints; call it yourself before the first render if you don't use createTrains.
//
// Attribute meaning for types 70-89 (generator side): _INFO = (bid, type, deck y at that point),
//   _INFO2 = (p1, p2, seed): trusses p1 = web depth (m), p2 = panel length (m); everything else p1 = top y, p2 = ref y.
import * as THREE from "three";
import { COMMON, REMAP } from "./skyline_common.js";
import { FACADE } from "./skyline_facade.js";
import { BRIDGE_LAMPS } from "./skyline_bridge_lamps.js";
const N_LAMPS = 24;

export const BRIDGE_GLSL = /* glsl */ `
// light colours (linear), see the facts file for the chosen colour temperatures
const vec3 BR_LAMP = vec3(1.0, 0.60, 0.33);      // 3000 K LED cobra heads / BB tower floods
const vec3 BR_LOW = vec3(1.0, 0.45, 0.17);       // 2200 K lower-level and walkway fixtures, DUMBO street light
const vec3 BR_CITY = vec3(0.55, 0.36, 0.22);     // the orange-grey cloud base lit by the city
const vec3 MB_PAINT = vec3(0.30, 0.42, 0.52);    // pale blue-grey (OSM #8eb4d2, weathered, darkened by rain)
const vec3 BB_PAINT = vec3(0.36, 0.29, 0.19);    // "Brooklyn Bridge Tan", wet
const vec3 BB_GRANITE = vec3(0.56, 0.49, 0.41);  // light grey-pink granite (cleaned 2020-23), wet
const vec3 MB_GRANITE = vec3(0.46, 0.43, 0.39);

// ambient irradiance on a rainy night: overcast cloud base lit orange from below by the city, street glow from beneath
vec3 brAmbient(vec3 N, vec3 W) {
	float up = N.y * 0.5 + 0.5;
	vec3 sky = mix(BR_CITY * 0.006, BR_CITY * 0.016, up) + skyColor(normalize(vec3(N.x, max(N.y, 0.05) + 0.25, N.z))) * 0.35;
	float low = exp(-max(W.y - WATER_Y, 0.0) / 22.0);
	vec3 street = BR_LOW * 0.030 * low * (0.35 + 0.65 * max(-N.y, 0.0));
	vec3 city = BR_CITY * 0.010 * max(-N.z, 0.0);      // Manhattan's glow from the north-west (-Z)
	return sky + street + city;
}
// light from the roadway lamps along a deck at height dy (above which lamps hang at ~lampH), pooled every ~30 m
float brDeckLight(vec3 W, float deckY, float lampH, float spread) {
	float h = W.y - (deckY + lampH);
	float vert = exp(-h * h / (2.0 * spread * spread));
	float pool = 0.55 + 0.45 * smoothstep(0.25, 0.75, vnoise(W.xz * 0.034 + 3.1));
	return vert * pool;
}
// wet-surface reflection: dim sky / cloud + sparse lamp glints, fresnel weighted
vec3 brWetSpec(vec3 N, vec3 V, vec3 W, float rough, float lampAmt) {
	vec3 R = reflect(V, N);
	float fres = 0.03 + 0.97 * pow(1.0 - clamp(dot(-V, N), 0.0, 1.0), 5.0);
	vec3 env = skyColor(normalize(vec3(R.x, abs(R.y) + 0.02, R.z))) * 0.9 + BR_CITY * 0.012 * max(R.y, 0.0);
	float glint = pow(max(R.y, 0.0), 2.0) * lampAmt;
	return (env + BR_LAMP * 0.25 * glint) * fres * (1.0 - 0.6 * rough);
}
// rain runs on vertical faces: darker, glossier streaks
float brStreaks(vec2 uv, float seed) {
	float n = vnoise(vec2(uv.x * 2.7 + seed * 13.0, uv.y * 0.09 - uTime * 0.01));
	return smoothstep(0.55, 0.85, n);
}
// wet glint from the nearest roadway lamp: lamps are taken on a ~30 m world grid at lampH above the local deck, which is close
// enough to the real 30.5 m spacing to put a believable streaky highlight on wet steel, cables and stone without a light list.
vec3 brLampGlint(vec3 N, vec3 V, vec3 W, float deckY, float lampH, float shin, vec3 lampCol) {
	vec2 cell = floor(W.xz / 30.0 + 0.5) * 30.0;
	vec3 Lp = vec3(cell.x, deckY + lampH, cell.y);
	vec3 Ld = Lp - W;
	float d = length(Ld);
	vec3 L = Ld / max(d, 1e-3);
	vec3 H = normalize(L - V);
	float spec = pow(max(dot(N, H), 0.0), shin) * (shin + 2.0) / 8.0;
	float att = 1.0 / (1.0 + d * d / 60.0);
	return lampCol * spec * att * max(dot(N, L), 0.0);
}
// GGX wet glints from the real hero lamps around the MB Brooklyn tower (uBrLampP: xyz + intensity, uBrLampC: rgb).
// Streaky: the roughness is lower along the vertical rain runs (str), wider elsewhere.
uniform vec4 uBrLampP[${N_LAMPS}];
uniform vec4 uBrLampC[${N_LAMPS}];
vec3 brHeroGlints(vec3 N, vec3 V, vec3 W, float rough, float runs) {
	vec3 acc = vec3(0.0);
	float a = rough * rough, a2 = a * a;
	float NoV = max(dot(N, -V), 0.05);
	for (int i = 0; i < ${N_LAMPS}; i++) {
		vec4 P = uBrLampP[i];
		if (P.w <= 0.0) continue;
		vec3 Ld = P.xyz - W;
		float d2 = dot(Ld, Ld);
		if (d2 > 90000.0) continue;
		vec3 L = Ld * inversesqrt(d2);
		float NoL = dot(N, L);
		if (NoL <= 0.0) continue;
		vec3 H = normalize(L - V);
		float NoH = max(dot(N, H), 0.0);
		float dd = NoH * NoH * (a2 - 1.0) + 1.0;
		float D = a2 / (3.14159 * dd * dd);
		float F = 0.03 + 0.97 * pow(1.0 - max(dot(H, -V), 0.0), 5.0);
		acc += uBrLampC[i].rgb * P.w * D * F * NoL / (4.0 * NoV) / (1.0 + d2);
	}
	return acc * (0.6 + 0.8 * runs);
}
// truss web: verticals at the panel points and an X in every panel; returns coverage 0..1
float brLattice(vec2 uv, float depth, float panel, float wv, float wd) {
	float x = uv.x / panel, y = uv.y / max(depth, 0.1);
	float fx = fract(x);
	vec2 fwm = max(fwidth(uv), vec2(1e-4));
	float dv = min(fx, 1.0 - fx) * panel;                       // metres to the nearest vertical
	float cv = clamp((wv * 0.5 - dv) / fwm.x + 0.5, 0.0, 1.0);
	// diagonals: lines y = fx and y = 1 - fx in panel-normalised space -> metric distance
	float k = depth / panel;
	float d1 = abs(y - fx) * depth / sqrt(1.0 + k * k);
	float d2 = abs(y - (1.0 - fx)) * depth / sqrt(1.0 + k * k);
	float fwd = max(length(fwm), 1e-4);
	float cd = clamp((wd * 0.5 - min(d1, d2)) / fwd + 0.5, 0.0, 1.0);
	// gusset plates at the panel points (top and bottom)
	float gus = step(dv, 0.7) * (step(y, 0.12) + step(0.88, y));
	float cov = max(max(cv, cd), gus);
	// when the members get thinner than ~1.2 px, fade to the mean coverage and dither (no alpha in the opaque pass)
	float meanCov = clamp((wv + 2.0 * wd * 1.2) / panel, 0.0, 1.0);
	float far = smoothstep(0.25, 0.6, fwd / wd);
	return mix(cov, meanCov, far);
}
float brBayer(vec2 p) {
	vec2 q = mod(floor(p), 4.0);
	float i = q.x + q.y * 4.0;
	// 4x4 ordered dither
	float m = mod(i * 7.0 + floor(i / 4.0) * 3.0, 16.0);
	return (m + 0.5) / 16.0;
}

vec3 bridgeShade(int ty, vec2 uv, vec3 info, vec3 info2, vec3 N, vec3 V, vec3 W) {
	float bid = info.x, deckY = info.z, seed = info2.z;
	vec3 amb = brAmbient(N, W);
	vec3 col = vec3(0.0);
	float trussDim = 1.0;
	if (ty == 72 && info2.x < -0.5) { ty = 70; trussDim = 0.45; }   // real truss members (generator sets p1 = -1)
	if (ty == 72 || ty == 84) {          // truss webs (lattice cut out)
		float cov = brLattice(uv, info2.x, info2.y, ty == 72 ? 0.55 : 0.42, ty == 72 ? 0.42 : 0.30);
		if (cov < brBayer(gl_FragCoord.xy) * 0.9 + 0.05) discard;
		ty = ty == 72 ? 70 : 81;
		deckY = W.y - uv.y + 1.2;
	}
	if (ty == 70 || ty == 71 || ty == 73) {        // Manhattan Bridge painted steel
		float lampU = brDeckLight(W, deckY, 13.5, 9.0) * 1.2 + brDeckLight(W, deckY, 4.0, 3.0) * 0.6;
		float face = 0.35 + 0.65 * clamp(0.5 - 0.5 * N.y + 0.3, 0.0, 1.0);
		vec3 alb = MB_PAINT * (0.8 + 0.35 * vnoise(uv * vec2(0.6, 0.15) + bid));
		float str = brStreaks(uv, seed);
		alb *= 1.0 - 0.35 * str;
		// riveted plate seams on the members (tower columns, struts): faint horizontal joints every ~1.8 m
		if (ty != 73) alb *= 1.0 - 0.18 * pulse(W.y / 1.83, 0.06, fwidth(W.y / 1.83));
		if (ty == 71) {
			// portal ornament: raised panel borders + a lamp-lit underside of the arch
			float pan = pulse(uv.x / 2.4, 0.12, fwidth(uv.x / 2.4)) + pulse(W.y / 3.1, 0.1, fwidth(W.y / 3.1));
			alb *= 1.0 - 0.25 * clamp(pan, 0.0, 1.0);
		}
		vec3 lit = BR_LAMP * 0.014 * lampU * face + BR_LOW * 0.006 * exp(-max(W.y - WATER_Y, 0.0) / 14.0)
		         + BR_LOW * 0.025 * brDeckLight(W, deckY, 4.5, 2.6) * (0.4 + 0.6 * max(N.y, 0.0));         // the lower level's fixtures light the truss from inside
		         + BR_LOW * 0.035 * exp(-max(W.y - WATER_Y - 6.0, 0.0) / 28.0) * (0.6 + 0.4 * max(-N.y, 0.0));   // park and street lamps below wash the tower legs
		// the tower top catches the city glow on its Manhattan face, the cornice a little light from the aviation lamps
		if (ty == 71) lit += BR_CITY * 0.006 * max(-N.z, 0.0) + vec3(1.0, 0.1, 0.05) * 0.004 * smoothstep(info2.x - 8.0, info2.x, W.y);
		lit += BR_CITY * 0.004 * (0.5 + 0.5 * max(-N.z, 0.0));            // the city's orange cloud glow on the paint
		col = alb * (amb + lit * trussDim);
		col += trussDim * brWetSpec(N, V, W, 0.45 - 0.25 * str, lampU * 0.5) * (0.45 + 0.4 * str) * smoothstep(-0.6, 0.2, N.y);   // undersides stay dry and dark
		// wet paint: streaky highlights from the nearest roadway lamps (above the upper deck) and the lower-level fixtures
		float wetRun = 0.55 + 0.45 * str;
		col += brHeroGlints(N, V, W, mix(0.32, 0.16, str), str) * 6.0 * trussDim;
		col += (brLampGlint(N, V, W, deckY, 13.5, 40.0, BR_LAMP) * 0.22 + brLampGlint(N, V, W, deckY, 5.0, 30.0, BR_LOW) * 0.10) * wetRun * trussDim;
		if (ty == 73) {   // cables: a specular line along the crown from the necklace and the lamps below
			float crown = smoothstep(0.4, 1.0, N.y);
			col += vec3(0.9, 0.92, 1.0) * 0.010 * crown + BR_LAMP * 0.03 * lampU * smoothstep(0.2, -0.8, N.y);
		}
	} else if (ty == 74 || ty == 83) {   // wet asphalt roadways / walkway tops
		float lampU = brDeckLight(W, deckY, 0.0, 6.0);
		float puddle = smoothstep(0.45, 0.75, vnoise(W.xz * 0.35 + bid));
		vec3 alb = vec3(0.022, 0.021, 0.02) * (1.0 - 0.5 * puddle);
		col = alb * (amb + BR_LAMP * 0.05 * lampU);
		col += brWetSpec(N, V, W, mix(0.5, 0.05, puddle), lampU * 3.0) * mix(0.5, 1.2, puddle);
		col += brLampGlint(N, V, W, deckY, 7.0, mix(30.0, 200.0, puddle), BR_LAMP) * mix(0.15, 0.6, puddle);   // lamp streaks on the wet road
		col += brHeroGlints(N, V, W, mix(0.25, 0.06, puddle), puddle) * 6.0;
		if (N.y < 0.2) col = MB_PAINT * 0.25 * (amb + BR_LAMP * 0.02 * lampU);   // slab edges
		if (N.y < -0.5) {   // soffit of the upper roadway: lit from the lower level's fixtures just below it
			float pool = 0.6 + 0.4 * smoothstep(0.3, 0.7, vnoise(W.xz * 0.06 + 1.7));
			col = vec3(0.05, 0.048, 0.045) * (amb + BR_LOW * 0.12 * pool * step(WATER_Y + 25.0, W.y));
		}
	} else if (ty == 77) {               // undersides, track beds, girder webs in shadow
		float under = smoothstep(0.2, -0.6, N.y);
		float lamp = brDeckLight(W, deckY, 5.0, 2.2);
		vec3 alb = vec3(0.03, 0.034, 0.038);
		col = alb * (amb * 0.6 + BR_LOW * (0.010 + 0.04 * lamp * under) + BR_LAMP * 0.012 * lamp);
		col += BR_LOW * 0.0015 * exp(-max(W.y - WATER_Y, 0.0) / 12.0) * under;
		float pool = smoothstep(0.55, 0.95, 1.0 - abs(fract(dot(W.xz, vec2(0.0234, 0.0234))) - 0.5) * 2.0);
		col += alb * BR_LOW * 0.12 * pool * under;                                 // spill pools under the lamps above
		col += alb * vec3(0.10, 0.11, 0.13) * 0.03 * under;                        // river bounce
	} else if (ty == 75 || ty == 80) {   // granite: rusticated ashlar (MB piers/anchorages) and the BB towers
		bool bb = ty == 80;
		float course = bb ? 0.86 : 1.65;
		float cy = W.y / course;
		float row = floor(cy);
		float bx = uv.x / (bb ? 1.9 : 3.4) + 0.5 * mod(row, 2.0) + h11(row * 1.37 + bid) * 0.3;
		float fwy = fwidth(cy), fwx = fwidth(bx);
		float joint = 1.0 - pulse(cy, 0.93, fwy) * pulse(bx, 0.96, fwx);
		float stone = h21(vec2(floor(bx), row) + bid * 7.0);
		vec3 alb = (bb ? BB_GRANITE : MB_GRANITE) * mix(0.82, 1.12, stone) * (0.85 + 0.25 * vnoise(W.xz * 0.2 + W.y * 0.1));
		float filt = smoothstep(0.35, 1.0, max(fwx, fwy));
		alb *= 1.0 - 0.35 * joint * (1.0 - filt);
		// rain darkens the stone in wavy runs below the cornices and in the courses' bottoms
		float wet = 0.6 + 0.4 * brStreaks(vec2(uv.x * 0.5, W.y), seed);
		alb *= mix(1.0, bb ? 0.8 : 0.66, wet);
		float ref = info2.y;          // roadway height at the tower (BB) / deck height (MB)
		vec3 lit;
		if (bb) {
			// 2024 LED tower lighting: fixtures at the roadway wash up the faces and into the arches; the top stays brighter
			float above = W.y - ref;
			float flood = 1.0 * exp(-max(above, 0.0) / 24.0) * step(-2.0, above)
			            + 0.35 * exp(-max(info2.x - W.y, 0.0) / 9.0)
			            + 0.25 * exp(-max(W.y - WATER_Y, 0.0) / 8.0) + 0.07;
			float face = 0.55 + 0.45 * abs(dot(N.xz, normalize(V.xz)));
			float pools = 0.7 + 0.3 * pow(abs(sin(uv.x * 0.42 + 0.6)), 1.5);
			lit = mix(BR_LAMP, vec3(1.0, 0.78, 0.55), 0.4) * 2.2 * flood * face * pools;
			if (seed > 0.9) lit *= 0.04;           // arch reveals: the fixtures wash the faces, not the insides
			else if (seed > 0.5) lit *= 0.7;       // outer side faces
			lit *= mix(1.0, 0.55, smoothstep(0.6, 0.95, N.y));     // tops of ledges get less of the uplight
		} else {
			lit = BR_LOW * 0.035 * exp(-max(W.y - (info.z + 2.0), 0.0) / 10.0) * (0.5 + 0.5 * max(-N.y, 0.0) + 0.4 * (1.0 - abs(N.y)))
			    + BR_LAMP * 0.015 * brDeckLight(W, ref, 6.0, 5.0);
		}
		col = alb * (amb + lit);
		col += brWetSpec(N, V, W, 0.45, 0.6) * 0.9 * wet;
		col += brHeroGlints(N, V, W, 0.3, wet) * 4.0;
		if (bb) col += brLampGlint(N, V, W, ref, 1.0, 20.0, BR_LAMP) * 0.08 * wet;   // floodlight fixtures glinting on wet granite
		// tidal wet band and algae from low to high water (+0.3 m), darker and glossier
		float band = 1.0 - smoothstep(WATER_Y + 1.2, WATER_Y + 1.6, W.y);
		col = mix(col, col * vec3(0.32, 0.36, 0.30) + brWetSpec(N, V, W, 0.15, 0.3), band);
	} else if (ty == 81) {               // Brooklyn Bridge steel (tan)
		float lampU = brDeckLight(W, deckY, 6.0, 5.0);
		vec3 alb = BB_PAINT * (0.8 + 0.3 * vnoise(uv * 0.3 + bid));
		float str = brStreaks(uv, seed);
		alb *= 1.0 - 0.3 * str;
		col = alb * (amb + BR_LAMP * 0.035 * lampU) + brWetSpec(N, V, W, 0.5, lampU) * 0.6
		    + brLampGlint(N, V, W, deckY, 6.0, 40.0, BR_LAMP) * 0.10 * (0.6 + 0.4 * str);
	} else if (ty == 82) {               // promenade planks (wet timber) under the lamp posts
		float plank = pulse(uv.y / 0.16, 0.9, fwidth(uv.y / 0.16));
		float lampU = brDeckLight(W, deckY, 0.0, 4.0);
		vec3 alb = vec3(0.09, 0.065, 0.045) * (0.7 + 0.3 * plank);
		col = alb * (amb + BR_LAMP * 0.06 * lampU) + brWetSpec(N, V, W, 0.3, lampU * 2.0);
	} else {                             // 78: portals / voids
		col = vec3(0.002, 0.0018, 0.0016) + amb * 0.01;
	}
	return col;
}
`;

export const BRIDGE_FS = /* glsl */ `
${COMMON}
${FACADE}
${BRIDGE_GLSL}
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
	int ty = int(vInfo.y + 0.5);
	vec3 N = normalize(vN);
	vec3 V = normalize(vW - cameraPosition);
	if (!gl_FrontFacing) N = -N;
	vec3 col = bridgeShade(ty, vec2(vUv.x, 1.0 - vUv.y), vInfo, vInfo2, N, V, vW);   // un-flip glTF's v
	float hz = hazeAmount(vDist, vW.y);
	col = col * (1.0 - hz) + hazeColor(V) * hz;
	gl_FragColor = vec4(finish(col), 1.0);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;

// line kinds 3 / 4: painted wire ropes (suspenders, stays, fences). lit = generator-baked lamp exposure (0..1)
export const BRIDGE_LINE_GLSL = /* glsl */ `
vec3 bridgeLineColor(int kind, float lit) {
	vec3 paint = kind == 3 ? vec3(0.20, 0.30, 0.38) : vec3(0.36, 0.29, 0.19);
	return paint * (vec3(0.010, 0.008, 0.007) + vec3(1.0, 0.60, 0.33) * 0.03 * lit) + vec3(1.0, 0.6, 0.33) * 0.004 * lit * lit;
}
`;

// ------------------------------------------------------------------------------------------------ trains
// Data (from gen_bridge_common.py):
//   "train_tracks": GL lines, one strip per track resampled every _LW.y metres; _LW = (track id, step, track length).
//   "trains": triangles in track space: x = metres from the train head (<= 0), y = above the rail, z = lateral (+ right);
//             _INFO = (train id, 88, track id), _INFO2 = (speed m/s, head offset m at t = 0, car seed | end code),
//             TEXCOORD_0 = (u from the car's front in m, v above the car floor; v < -5 end faces, v < -15 underframe).
// The head runs d = mod(offset + t * speed, length + 900) - 300 along its track; vertices are clamped to the track ends
// (portals), so trains enter and leave inside the tunnel boxes.
const TRAIN_VS = /* glsl */ `
${COMMON}
${REMAP}
uniform sampler2D uTrk;
uniform float uTrkStep;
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
vec4 trk(int i, int row) { return texelFetch(uTrk, ivec2(i, row), 0); }
void main() {
	int row = int(_info.z + 0.5);
	vec4 t0 = trk(0, row);
	float len = t0.w;
	int nmax = int(len / uTrkStep);
	float dh = mod(_info2.y + uTime * _info2.x, len + 900.0) - 300.0;
	float d = clamp(dh + position.x, 0.0, len - 0.01);
	float fi = d / uTrkStep;
	int i0 = min(int(floor(fi)), nmax - 1);
	float f = fi - float(i0);
	vec3 a = trk(i0, row).xyz, b = trk(i0 + 1, row).xyz;
	vec3 p = mix(a, b, f);
	vec3 T = normalize(b - a);
	vec3 Lr = normalize(cross(T, vec3(0.0, 1.0, 0.0)));
	vec3 U = cross(Lr, T);
	vec3 wp = p + Lr * position.z + U * position.y;
	vW = wp;
	vN = normalize(T * normal.x + U * normal.y + Lr * normal.z);
	vUv = uv;
	vInfo = _info;
	vInfo2 = _info2;
	float td;
	vec3 rp = skyRemap(wp, td);
	vDist = td;
	gl_Position = projectionMatrix * viewMatrix * vec4(rp, 1.0);
	#include <logdepthbuf_vertex>
}
`;
const TRAIN_FS = /* glsl */ `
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
	vec3 N = normalize(vN);
	vec3 V = normalize(vW - cameraPosition);
	float tid = vInfo.x;
	float code = vInfo2.z;
	vec2 uv = vec2(vUv.x, 1.0 - vUv.y);       // glTF export flips v (v' = 1 - v)
	vec3 interior = vec3(0.84, 0.95, 0.92);               // ~4000 K fluorescent / LED car lighting, slightly green
	vec3 R = reflect(V, N);
	float fres = 0.04 + 0.96 * pow(1.0 - clamp(dot(-V, N), 0.0, 1.0), 5.0);
	vec3 steel = vec3(0.05, 0.05, 0.055) * (0.5 + skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * 8.0) + vec3(0.02, 0.012, 0.007) * fres;
	vec3 col = steel;
	if (uv.y < -15.0) {                                   // underframe, with the odd third-rail arc
		col = vec3(0.004);
		float k = floor(uTime * 9.0);
		float arc = step(0.9965, h21(vec2(k, tid * 3.7 + floor(uv.x))));
		col += vec3(0.55, 0.75, 1.0) * 40.0 * arc;
	} else if (uv.y < -5.0) {                             // end faces
		float h = uv.y + 10.0;
		bool lead = code > 2.5 && code < 3.5, tail = code > 4.5;
		col = vec3(0.01);
		float win = pulse(uv.x / 1.1, 0.55, fwidth(uv.x / 1.1)) * step(1.5, h) * step(h, 2.5);
		col += interior * 0.6 * win;
		if (lead) {   // headlights low on the front, a lit route sign above the window
			float hl = exp(-pow(length(vec2(abs(uv.x) - 0.75, h - 0.95)) / 0.16, 2.0));
			col += vec3(1.0, 0.95, 0.85) * 60.0 * hl;
			col += vec3(1.0, 0.85, 0.5) * 1.5 * step(abs(uv.x), 0.6) * step(2.65, h) * step(h, 2.95);
		}
		if (tail) {   // red markers on the last car
			float tl = exp(-pow(length(vec2(abs(uv.x) - 1.1, h - 2.75)) / 0.12, 2.0));
			col += vec3(1.0, 0.04, 0.02) * 30.0 * tl;
		}
	} else if (uv.y > 8.0) {                              // roof: dark, faint wet sheen
		col = vec3(0.006) + skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * 0.4 * fres;
	} else {                                              // sides: doors and window band
		float lit = 1.0 - 0.25 * step(0.93, code) * (0.5 + 0.5 * sin(uTime * 37.0 + tid));    // the odd flickering car
		// window band 0.95 .. 1.85 m above the floor, mullions every ~1.3 m, doors at four positions
		float band = smoothstep(0.92, 0.97, uv.y) * smoothstep(1.88, 1.83, uv.y);
		float mull = 1.0 - 0.92 * pulse(uv.x / 1.32, 0.3, fwidth(uv.x / 1.32));
		float dx = abs(fract((uv.x - 2.3) / 4.6 + 0.5) - 0.5) * 4.6;
		float doors = step(dx, 0.64) * step(0.1, uv.y) * step(uv.y, 1.95) * step(0.8, uv.x);
		float doorWin = step(1.05, uv.y) * step(uv.y, 1.85);
		float glass = clamp(band * mull + doors * doorWin, 0.0, 1.0);
		col = mix(steel, interior * 1.0 * lit, glass);
		col *= 1.0 - 0.6 * clamp(doors * (1.0 - doorWin), 0.0, 1.0) * 0.5;   // door panels read a little darker
		// interior light spilling down the side below the windows (from passengers' windows onto the body)
		col += interior * 0.03 * smoothstep(0.9, 0.3, uv.y) * step(0.0, uv.y);
	}
	float hz = hazeAmount(vDist, vW.y);
	col = col * (1.0 - hz) + hazeColor(V) * hz;
	gl_FragColor = vec4(finish(col), 1.0);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;

/** Adds the hero-lamp uniforms (uBrLampP, uBrLampC) to the shared skyline uniforms. Called by createTrains; call it yourself
 *  if trains are not used. Must run before the bridge material's first render. */
export function installBridgeUniforms(uniforms) {
	if (uniforms.uBrLampP) return;
	const P = [], C = [];
	for (let i = 0; i < N_LAMPS; i++) {
		const r = BRIDGE_LAMPS[i];
		P.push(r ? new THREE.Vector4(r[0], r[1], r[2], r[6]) : new THREE.Vector4(0, -1e4, 0, 0));
		C.push(r ? new THREE.Vector4(r[3], r[4], r[5], 1) : new THREE.Vector4());
	}
	uniforms.uBrLampP = { value: P };
	uniforms.uBrLampC = { value: C };
}

export function createTrains({ src, uniforms }) {
	installBridgeUniforms(uniforms);
	const tr = src.getObjectByName("trains"), tk = src.getObjectByName("train_tracks");
	if (!tr || !tk || !tr.geometry) return null;
	// tracks -> RGBA32F texture: row = track id, texel i = point i (xyz, w = track length)
	const pos = tk.geometry.attributes.position, lw = tk.geometry.attributes._lw;
	tk.updateWorldMatrix(true, false);
	const rows = new Map();
	const v = new THREE.Vector3();
	let step = 6;
	for (let i = 0; i < pos.count; i++) {
		const id = Math.round(lw.getX(i));
		step = lw.getY(i);
		if (!rows.has(id)) rows.set(id, { len: lw.getZ(i), pts: [] });
		v.fromBufferAttribute(pos, i).applyMatrix4(tk.matrixWorld);
		rows.get(id).pts.push(v.x, v.y, v.z);
	}
	const nRows = Math.max(...rows.keys()) + 1;
	const width = Math.max(...[...rows.values()].map((r) => r.pts.length / 3)) + 1;
	const data = new Float32Array(width * nRows * 4);
	for (const [id, r] of rows) {
		const n = r.pts.length / 3;
		for (let i = 0; i < width; i++) {
			const k = Math.min(i, n - 1);
			data.set([r.pts[k * 3], r.pts[k * 3 + 1], r.pts[k * 3 + 2], r.len], (id * width + i) * 4);
		}
	}
	const tex = new THREE.DataTexture(data, width, nRows, THREE.RGBAFormat, THREE.FloatType);
	tex.minFilter = tex.magFilter = THREE.NearestFilter;
	tex.needsUpdate = true;
	const mat = new THREE.ShaderMaterial({
		uniforms: { ...uniforms, uTrk: { value: tex }, uTrkStep: { value: step } },
		vertexShader: TRAIN_VS, fragmentShader: TRAIN_FS, fog: false,
	});
	const m = new THREE.Mesh(tr.geometry, mat);
	m.name = "trains";
	m.frustumCulled = false;
	m.renderOrder = 100;
	m.geometry.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
	m.userData.dispose = () => { tex.dispose(); mat.dispose(); };
	return m;
}
