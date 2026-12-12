// Brooklyn / DUMBO near-field shading (owner: skyline near-field unit).
import { COMMON } from "./skyline_common.js";
import { FACADE } from "./skyline_facade.js";

export const NEAR_FS = /* glsl */ `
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
