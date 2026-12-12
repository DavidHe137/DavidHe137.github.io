// Window grids and far-city facade shading (owner: skyline facades unit). Fragment shaders take ${COMMON}.
import { COMMON } from "./skyline_common.js";

export const FACADE = /* glsl */ `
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

export const CITY_FS = /* glsl */ `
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
