// Far-city facades: window lighting, glass, wet masonry, crowns (owner: skyline facades unit).
// Fragment shaders take ${COMMON}. Type ids 30-49 come from tools/blender/gen_facade_util.py; the old ids 0-9 still
// work (0-4 are mapped to facade classes, 5-9 keep their earlier shading).
//
// Model, per building (all seeded from the building id, deterministic in uTime):
//  - floors (class floor-to-floor height) above a lobby/podium; bays (class window module) along the perimeter u.
//  - offices: tenants lease stacks of 1-6 floors split into zones along the perimeter; a stack is lit or dark as a unit,
//    lit stacks have a few dark zones and dark offices, dark stacks keep egress lights and the odd cleaning crew.
//    Mechanical floors every ~20 floors and under the roof are dark louvres. Colour per tenant zone: 4000 K LED,
//    3500 K, cool-green fluorescent, rare teal LED.
//  - homes: apartments of 2-3 windows lit or dark together, 2700 K mostly, some 4000 K, blue TV flicker, curtains.
//  - glass reflects the wet, city-lit overcast sky with per-panel waviness, mullions and spandrels; lit floors show
//    through as luminous ceilings. Rain: wet masonry darkens and gets streaky sheen, water films run down the glass,
//    window light is softened and spills a little onto the wet wall.
//  - lobbies glow, storefronts line the walk-ups, masonry podiums are uplit; crowns are floodlit from their ledges.
//  - anti-aliasing: windows box-filtered; as bays drop under a pixel the shader switches to the expected lit fraction
//    per tenant zone (banding survives), and under a pixel per floor it averages 4 floor taps.
import { COMMON } from "./skyline_common.js";

// Tunable statistics and gains (SPEC §21: data over code). Lit fractions follow docs/facts/skyline_facades.json
// (offices ~0.30-0.45 at 19:40 on a weekday, homes ~0.5-0.7 of flats with some light on); the per-class ranges in
// bparams() are scaled by these. Gains are linear radiance multipliers calibrated against the water/sky unit's haze.
// Override before the skyline is created: import { FACADE_PARAMS } and assign, e.g. FACADE_PARAMS.officeLit = 0.8.
export const FACADE_PARAMS = {
	darkFrac: 0.07,      // share of buildings fully dark (vacant, refit)
	sparseFrac: 0.09,    // share of buildings at 40 % of their class's lit fraction
	officeLit: 0.85,     // scales office lit fractions (time of night: ~1.0 at 19:40, ~0.5 by 23:00)
	homeLit: 0.75,       // scales residential lit fractions
	emitGain: 2.35,      // all interior light (lit interiors are hundreds of times brighter than the night sky)
	officeGain: 0.72,    // office ceilings relative to emitGain
	homeGain: 0.6,       // homes: lamps behind shades
	glassGain: 1.6,      // curtain-wall reflectance multiplier (coated glass)
	crownGain: 1.5,      // floodlit masonry crowns
	spireGain: 4.0,      // LED-lit spires and masts
};
const fpDefines = () => Object.entries({ FP_DARK_FRAC: "darkFrac", FP_SPARSE_FRAC: "sparseFrac", FP_OFFICE_LIT: "officeLit", FP_HOME_LIT: "homeLit",
	FP_EMIT_GAIN: "emitGain", FP_OFFICE_GAIN: "officeGain", FP_HOME_GAIN: "homeGain", FP_GLASS_GAIN: "glassGain", FP_CROWN_GAIN: "crownGain", FP_SPIRE_GAIN: "spireGain" })
	.map(([d, k]) => `#define ${d} ${Number(FACADE_PARAMS[k]).toFixed(4)}`).join("\n");

export const FACADE = /* glsl */ `
${fpDefines()}
// rain wetness comes from the shared weather uniforms (skyline_common.js): uWet 0..1, uRain 0..2
#define FACADE_WET uWet
float pint(float x, float w) { float a = 0.5 - 0.5 * w; return floor(x) * w + clamp(fract(x) - a, 0., w); }
// coverage of a centred bar of width w (cell units) over a box filter of width fw
float pulse(float x, float w, float fw) { fw = max(fw, 1e-4); return (pint(x + 0.5 * fw, w) - pint(x - 0.5 * fw, w)) / fw; }
float sat(float x) { return clamp(x, 0., 1.); }

// approximate linear-rgb colour of a light source of colour temperature K (normalised to max 1)
vec3 kelvin(float K) {
	float x = clamp((K - 2700.) / 3800., 0., 1.);
	return mix(mix(vec3(1.0, 0.56, 0.27), vec3(1.0, 0.86, 0.70), smoothstep(0., 0.35, x)), vec3(0.82, 0.90, 1.0), smoothstep(0.35, 1., x));
}

// ---------------------------------------------------------------- per-building parameters
struct BP {
	float floorH, bayW, winW, winH, sill, lobbyH;
	float lit, office, glass, R0;
	float mechN, zoneLen, stackN, dark;
	vec3 alb; float kOff;
};
BP bparams(int ty, float bid) {
	BP p;
	float a = h11(bid * 0.731 + 0.17), b = h11(bid * 1.913 + 0.51), c = h11(bid * 3.37 + 0.29), d = h11(bid * 5.11 + 0.83);
	p.sill = 0.22; p.glass = 0.0; p.R0 = 0.06; p.office = 0.0; p.lit = 0.5; p.lobbyH = 4.2;
	p.mechN = floor(mix(16., 26., c)); p.zoneLen = mix(3.5, 8.0, d);   // office-sized segments: 2-5 bays p.stackN = floor(mix(1., 6.99, b));
	// masonry palettes: red/brown brick, buff brick, limestone, brownstone, painted
	vec3 brick = mix(vec3(0.20, 0.085, 0.055), vec3(0.27, 0.15, 0.10), b);
	vec3 buff = mix(vec3(0.34, 0.27, 0.19), vec3(0.42, 0.36, 0.28), b);
	vec3 lime = mix(vec3(0.40, 0.37, 0.32), vec3(0.50, 0.47, 0.41), b);
	if (ty == 30) {              // walk-up / tenement
		p.floorH = mix(3.0, 3.25, a); p.bayW = mix(1.9, 2.6, b); p.winW = 0.42; p.winH = 0.56; p.sill = 0.25; p.lobbyH = mix(3.8, 4.6, c);
		p.lit = mix(0.42, 0.68, d); p.alb = c < 0.65 ? brick : (c < 0.85 ? buff : lime * 0.8);
	} else if (ty == 31) {       // loft
		p.floorH = mix(3.7, 4.4, a); p.bayW = mix(2.4, 3.3, b); p.winW = 0.62; p.winH = 0.64; p.lobbyH = mix(4.2, 5.2, c);
		p.lit = mix(0.35, 0.6, d); p.office = step(0.6, c) * 0.7; p.alb = c < 0.5 ? brick : (c < 0.8 ? buff : lime * 0.9);
	} else if (ty == 32) {       // prewar office (much of it now apartments)
		p.floorH = mix(3.6, 3.95, a); p.bayW = mix(1.6, 2.1, b); p.winW = 0.5; p.winH = 0.58; p.lobbyH = mix(5.5, 7.5, c);
		p.lit = mix(0.3, 0.5, d); p.office = c < 0.55 ? 0.8 : 0.0; p.alb = c < 0.4 ? buff : (c < 0.8 ? lime : brick);
	} else if (ty == 33 || ty == 34) {   // deco setback / gothic terra cotta
		p.floorH = mix(3.55, 3.85, a); p.bayW = mix(1.55, 1.9, b); p.winW = 0.46; p.winH = 0.6; p.lobbyH = mix(7., 10., c);
		p.lit = mix(0.28, 0.48, d); p.office = c < 0.75 ? 0.85 : 0.0;
		p.alb = ty == 34 ? vec3(0.50, 0.46, 0.38) : (c < 0.5 ? buff : lime);
	} else if (ty == 35) {       // postwar ribbon-window slab
		p.floorH = mix(3.8, 4.0, a); p.bayW = 1.52; p.winW = 0.94; p.winH = mix(0.45, 0.6, b); p.sill = 0.3; p.lobbyH = mix(6., 9., c);
		p.lit = mix(0.28, 0.5, d); p.office = 1.0; p.glass = 0.45; p.R0 = 0.09;
		p.alb = b < 0.5 ? vec3(0.07, 0.075, 0.08) : vec3(0.30, 0.30, 0.29);
	} else if (ty == 36) {       // glass curtain wall
		p.floorH = mix(4.1, 4.5, a); p.bayW = 1.52; p.winW = 0.95; p.winH = mix(0.66, 0.78, b); p.sill = 0.12; p.lobbyH = mix(8., 13., c);
		p.lit = mix(0.3, 0.5, d); p.office = 1.0; p.glass = 1.0; p.R0 = mix(0.14, 0.38, b);
		p.alb = vec3(0.02, 0.025, 0.03);
	} else if (ty == 37) {       // glass supertall (office or condo)
		p.floorH = mix(4.2, 4.6, a); p.bayW = 1.52; p.winW = 0.96; p.winH = 0.76; p.sill = 0.1; p.lobbyH = mix(12., 18., c);
		p.lit = mix(0.3, 0.45, d); p.office = 1.0; p.glass = 1.0; p.R0 = mix(0.18, 0.40, b);
		p.alb = vec3(0.02, 0.025, 0.03);
	} else if (ty == 38) {       // modern residential tower
		p.floorH = mix(3.0, 3.4, a); p.bayW = mix(1.5, 2.2, b); p.winW = c < 0.65 ? 0.95 : mix(0.6, 0.85, c); p.winH = mix(0.78, 0.88, a); p.sill = 0.08; p.lobbyH = mix(5., 8., c);
		p.lit = mix(0.22, 0.38, d); p.glass = c < 0.65 ? 0.9 : 0.45; p.R0 = mix(0.07, 0.16, b);
		p.alb = c < 0.5 ? vec3(0.05, 0.05, 0.055) : vec3(0.36, 0.36, 0.35);
	} else if (ty == 39) {       // postwar brick housing
		p.floorH = mix(2.7, 2.85, a); p.bayW = mix(2.4, 3.0, b); p.winW = 0.4; p.winH = 0.5; p.sill = 0.3; p.lobbyH = 3.2;
		p.lit = mix(0.5, 0.72, d); p.alb = brick * mix(0.8, 1.1, c);
	} else {                     // 47: postmodern stone and glass
		p.floorH = mix(3.9, 4.2, a); p.bayW = mix(1.5, 3.0, b); p.winW = mix(0.5, 0.75, c); p.winH = 0.62; p.lobbyH = mix(8., 12., c);
		p.lit = mix(0.3, 0.5, d); p.office = 1.0; p.glass = 0.35; p.R0 = 0.12;
		p.alb = c < 0.5 ? mix(vec3(0.30, 0.17, 0.12), vec3(0.38, 0.30, 0.24), b) : lime;
	}
	// building-level occupancy: a few dark (vacant, under refit) and a few blazing buildings
	float e = h11(bid * 7.77 + 0.61);
	p.dark = e < FP_DARK_FRAC ? 1.0 : 0.0;
	if (e < FP_DARK_FRAC + FP_SPARSE_FRAC && e >= FP_DARK_FRAC) p.lit *= 0.4;
	p.lit *= p.office > 0.5 ? FP_OFFICE_LIT : FP_HOME_LIT;
	if (e > 0.93) p.lit = min(0.85, p.lit * 1.6);
	// office light source: 4000 K LED, 3500 K LED, cool fluorescent (green), warm 3000 K
	float k = h11(bid * 2.23 + 0.4);
	p.kOff = k < 0.35 ? 0.0 : (k < 0.6 ? 1.0 : (k < 0.85 ? 2.0 : 3.0));
	return p;
}
vec3 officeColour(float kind, float r) {
	// tenant fit-outs vary: mostly the building's own type, some others
	if (r > 0.7) kind = floor(fract(r * 13.1) * 4.0);    // tenants' fit-outs: 3000 K, 3500 K, 4000 K, cool fluorescent
	vec3 c = kind < 0.5 ? kelvin(4000.) : kind < 1.5 ? kelvin(3500.) : kind < 2.5 ? kelvin(4100.) * vec3(0.8, 1.06, 0.9) : kelvin(3000.);
	if (fract(r * 71.3) < 0.02) c = vec3(0.45, 0.95, 0.85);        // the odd teal-green LED fit-out
	return c;
}
vec3 homeColour(float r, float t, float id) {
	if (r < 0.72) return mix(kelvin(2600.), kelvin(3000.), fract(r * 9.1));
	if (r < 0.88) return kelvin(3300.) * vec3(1.0, 0.9, 0.8);    // shade-filtered lamp
	if (r < 0.993) return kelvin(3800.);
	return vec3(0.55, 0.68, 1.0) * (0.45 + 0.55 * vnoise(vec2(t * 2.7, id * 17.)));  // TV
}

// ---------------------------------------------------------------- lighting state
// Office: expected lit level of the tenant zone at floor fi (0..1), its colour; window-level detail is applied later
float officeFloor(BP p, float bid, float fi, float zx, float floors, out vec3 col) {
	float stack = floor((fi + h11(bid * 4.1) * 7.) / p.stackN);
	float sl = h21(vec2(bid * 0.37, stack));
	float on = step(sl, p.lit);
	float fr = h21(vec2(bid, fi + 0.5));
	float zr = h31(vec3(bid, fi, zx));
	float zone;
	if (on > 0.5) zone = (fr < 0.1 ? 0.12 : 1.0) * step(fr < 0.3 ? 0.5 : 0.27, zr) * mix(0.3, 1.4, pow(fract(zr * 7.3), 2.2));   // most offices dim, a few bright
	else {
		// dark stack: egress lights, and a cleaning crew working one zone at a time
		float crew = step(fract(zr * 3.7), 0.10) * step(mod(zx + floor(uTime / 140. + zr * 6.), 5.), 0.5);
		zone = 0.025 + crew * 0.9;
	}
	// mechanical floors: double-height louvre bands every ~20 floors, and the top floors
	float m = mod(fi + floor(h11(bid * 6.1) * p.mechN), p.mechN);
	if (floors > 22.0 && m < 1.5 && fi > 3.) zone = 0.0;
	if (fi > floors - 1.5) zone *= 0.15;
	col = officeColour(p.kOff, h31(vec3(bid * 0.5, stack, zx)));
	return zone * (1.0 - p.dark * 0.97);
}
float homeWindow(BP p, float bid, vec2 id, float aptW, out vec3 col) {
	// the plan repeats on every floor: rooms (1-3 bays, keyed on the bay column only) inside apartments
	float x = id.x + floor(h11(bid) * 5.);
	float pair = floor(x / 2.0);
	float room = h11(pair * 1.37 + bid * 0.31) < (p.glass > 0.5 ? 0.7 : 0.25) ? pair * 2.0 : x;
	float apt = floor(x / aptW);
	float fo = h21(vec2(bid * 1.3, id.y));
	float floorOcc = fo < 0.18 ? 0.15 : 0.5 + 0.9 * fo;          // some floors nearly dark, some busy
	// the same household lives in the same column: lit flats stack in short vertical runs
	float ar = mix(h31(vec3(bid, apt, floor(id.y / 3.0) + 0.5)), h31(vec3(bid, apt, id.y)), 0.35);
	float aptOn = step(ar, p.lit * floorOcc * 1.15);
	float rr = h31(vec3(room, id.y, bid + 3.1));
	float on = aptOn > 0.5 ? step(rr, 0.9) : step(rr, 0.03);
	col = homeColour(h31(vec3(room, id.y, bid * 0.7)), uTime, ar);
	// lamps behind curtains, a bright overhead, a dim hallway light: a wide spread of brightness per room
	float lvl = fract(rr * 31.7);
	lvl = mix(0.08, 1.3, lvl * lvl * lvl);
	return on * lvl * (1.0 - p.dark * 0.9);
}

float isWinFrac(BP p) { return p.winW * p.winH; }
// ---------------------------------------------------------------- main facade shading
// uv = (u along wall, v above ground) m; hgtTop = building top above ground; refH = crown/reference height above ground
vec3 facadeShade(int ty, float bid, vec2 uv, vec3 W, vec3 N, vec3 V, float hgtTop, float refH, vec3 amb, float s2) {
	BP p = bparams(ty, bid);
	if (ty == 38 && abs(s2 - 0.87) < 0.005) { p.alb = vec3(0.015, 0.016, 0.018); p.glass = 0.95; p.winW = 0.95; p.R0 = 0.22; p.lit = 0.28; }   // dark-glass condo (One Manhattan Square)
	if (s2 > 1.0) { p.lit = 0.38; p.kOff = 0.0; p.dark = 0.0; p.stackN = 3.0; p.zoneLen = 12.0; p.R0 = 0.35; }   // hero-lit landmark (One WTC)
	float v = uv.y;
	float wet = FACADE_WET;
	vec3 up = vec3(0, 1, 0);
	vec3 T = normalize(cross(up, N) + 1e-5);
	// ---- grid coordinates
	vec2 c = vec2(uv.x / p.bayW + h11(bid * 3.1) * 7.0, (v - p.lobbyH) / p.floorH);
	vec2 fw = max(fwidth(c), vec2(1e-4));
	vec2 id = floor(c), f = fract(c);
	float floors = max(1.0, floor((refH - p.lobbyH) / p.floorH));
	float zx = floor((uv.x + h11(bid * 9.3) * 40.) / p.zoneLen);
	float lobby = step(v, p.lobbyH);
	float mechM = mod(id.y + floor(h11(bid * 6.1) * p.mechN), p.mechN);
	float isMech = (p.office > 0.5 && floors > 22.0 && mechM < 1.5 && id.y > 3.) ? 1.0 - smoothstep(0.35, 1.1, fw.y) * 0.7 : 0.0;
	// ---- window coverage (box filtered; rain on the glass softens the edges)
	float soft = 0.04 * wet;
	float wmx = pulse(c.x, p.winW, fw.x + soft), wmy = pulse(c.y - p.sill + 0.5 - p.winH * 0.5, p.winH, fw.y + soft);
	float wm = wmx * wmy * (1.0 - lobby);
	float wmCore = pulse(c.x, p.winW * 0.8, fw.x + soft) * pulse(c.y - p.sill + 0.5 - p.winH * 0.5, p.winH * 0.82, fw.y + soft);
	wm = mix(wm * 0.35, wm, wmCore);   // frames and blinds dim the cell edges
	float lodX = smoothstep(0.2, 0.67, fw.x);   // bays under ~1.5 px
	float lodY = smoothstep(0.25, 0.8, fw.y);   // floors under ~1.5 px
	// ---- emitted interior light
	vec3 emit = vec3(0.0);
	float occ = 0.0;   // how lit the interior behind this glass is (for the glass transmission split)
	float officeMix = p.office > 0.5 ? 1.0 : 0.0;
	if (officeMix > 0.5) {
		vec3 zc;
		float z = officeFloor(p, bid, id.y, zx, floors, zc);
		// window detail: ceilings seen from below are the brightest part; dark offices; blinds
		float wr = h31(vec3(id, bid));
		float wl = (wr < 0.06 ? 0.08 : 1.0) * mix(0.8, 1.15, fract(wr * 17.)) * (fract(wr * 5.3) < 0.12 ? 0.55 : 1.0);
		float fy = sat((f.y - p.sill) / max(p.winH, 0.1));
		float ceilingGlow = mix(0.75, 1.45, smoothstep(0.35, 1.0, fy));
		float troffer = 1.0 + 0.6 * pulse(c.x * 2.0, 0.35, fw.x * 2.0 + soft) * smoothstep(0.75, 0.95, fy) * (1.0 - lodX);
		float near = z * wl * ceilingGlow * troffer;
		// offices along a lit floor are not uniform: partitions, empty rooms, desk lamps, blinds (3-8 m scale)
		float rooms = vnoise(vec2(uv.x / 4.5 + id.y * 7.31, bid)) ;
		float zoneMean = z * mix(0.6, 1.25, rooms);   // long lit runs with gentle variation (hard gaps read as a checkerboard)
		float lev = mix(near, zoneMean, lodX) * FP_OFFICE_GAIN;
		// floors under a pixel: average four floor taps across the footprint
		if (lodY > 0.0) {
			float acc = 0.0; vec3 cacc = vec3(0.0);
			for (int i = 0; i < 4; i++) {
				float fi = floor(c.y + (float(i) - 1.5) * 0.28 * fw.y);
				vec3 cc; float zz = officeFloor(p, bid, fi, zx, floors, cc);
				acc += zz; cacc += cc * zz;
			}
			zc = mix(zc, cacc / max(acc, 1e-3), lodY);
			lev = mix(lev, acc * 0.25 * FP_OFFICE_GAIN, lodY);
		}
		float cover = mix(wm, mix(wmy * p.winW, p.winW * p.winH, lodY) * (1.0 - lobby) * 0.62, max(lodX, lodY));   // far: mullions, frames and dim cell edges
		emit = zc * lev * cover;
		occ = lev;
	} else {
		vec3 hc;
		float aptW = p.glass > 0.5 ? floor(mix(3.0, 6.99, h11(bid * 8.8))) : floor(mix(2.0, 3.99, h11(bid * 8.8)));
		float near = homeWindow(p, bid, id, aptW, hc);
		float fy = sat((f.y - p.sill) / max(p.winH, 0.1));
		// curtains and lamps: brighter low pools, a curtain edge
		float cur = h31(vec3(id - 7.3, bid));
		float lamp = cur < 0.35 ? mix(0.55, 1.0, sat(1.0 - abs(f.x - 0.5 - (cur - 0.17)) * 2.0)) : (cur > 0.8 ? 0.55 : 1.0);
		vec3 curtainTint = cur > 0.8 ? mix(vec3(1.0, 0.75, 0.5), vec3(0.9, 0.55, 0.45), fract(cur * 9.)) : vec3(1.0);
		float lev = near * lamp * mix(1.1, 0.85, fy);
		// zone mean: expected lit fraction along this floor (apartments average out), still per floor
		float mean = p.lit * 0.85 * (1.0 - p.dark * 0.9) * (0.8 + 0.4 * h21(vec2(bid, id.y)));
		vec3 meanC = mix(kelvin(2800.), kelvin(3600.), 0.3);
		lev = mix(lev, mean, lodX);
		hc = mix(hc * curtainTint, meanC, lodX);
		if (lodY > 0.0) {
			float acc = 0.0;
			for (int i = 0; i < 4; i++) acc += 0.8 + 0.4 * h21(vec2(bid, floor(c.y + (float(i) - 1.5) * 0.28 * fw.y)));
			lev = mix(lev, p.lit * 0.85 * (1.0 - p.dark * 0.9) * acc * 0.25, lodY);
		}
		float cover = mix(wm, mix(wmy * p.winW, p.winW * p.winH, lodY) * (1.0 - lobby) * 0.62, max(lodX, lodY));
		emit = hc * lev * cover * FP_HOME_GAIN;   // homes: mostly lamps behind shades, dimmer than office ceilings
		occ = lev;
	}
	// slow on/off changes for a few windows (somebody comes home, a meeting ends)
	float tg = h31(vec3(id.yx, bid + 9.17));
	if (tg < 0.03 && lodX < 1.0) {
		float P = 40. + 200. * h11(tg * 811.);
		emit *= mix(step(0.4, fract(uTime / P + tg * 37.)), 1.0, lodX);
	}
	float bright = mix(0.7, 1.5, h11(bid * 7.71));     // per-building dimmer / glass tint
	emit *= bright * FP_EMIT_GAIN;
	if (s2 > 1.0) emit *= 1.35 * (0.3 + 0.7 * pow(abs(sin(atan(N.z, N.x) * 2.0 + 0.4)), 2.0));   // One WTC: bright, toned per facet
	// distant facades: lit floors under ~1.5 px soften and bleed a little into the wall around them (rain on glass, lens)
	float far_ = max(lodX, lodY);
	emit = mix(emit, emit * 0.78 + emit / max(isWinFrac(p), 0.05) * 0.05, far_);   // lit interiors are hundreds of times brighter than the night sky: let them clip and bloom

	// ---- glass: reflection of the wet, city-lit overcast sky
	float g = p.glass;
	float isWin = mix(wm, p.winW * p.winH, max(lodX, lodY));
	float glassFrac = g > 0.0 ? g : isWin;     // punched windows reflect too
	float panel = h21(id + bid * 0.13);
	float panel2 = h21(id.yx + bid * 0.71);
	float filtP = max(lodX, lodY);
	vec3 Np = normalize(N + T * (panel - 0.5) * 0.035 * (1.0 - filtP) + up * (panel2 - 0.5) * 0.03 * (1.0 - filtP));
	// water film running down the glass bends the reflection into vertical streaks
	float rivF = fwidth(uv.x * 4.0);
	float riv = vnoise(vec2(uv.x * 4.0 + bid, uv.y * 0.35 + uTime * 0.25));
	riv = mix(riv, 0.5, smoothstep(0.3, 1.0, rivF)) * wet;
	Np = normalize(Np + T * (riv - 0.5) * 0.04);
	vec3 R = reflect(V, Np);
	float cosv = max(dot(-V, Np), 0.0);
	float F = p.R0 + (1.0 - p.R0) * pow(1.0 - cosv, 5.0);
	vec3 Rs = normalize(vec3(R.x, abs(R.y) + 0.02, R.z));
	vec3 sky = skyColor(Rs);
	// reflected neighbours: soft warm glow of the lit city low in the reflection
	sky += vec3(1.0, 0.62, 0.34) * 0.03 * exp(-max(R.y, 0.0) * 6.0) * (0.4 + 0.6 * vnoise(vec2(uv.x * 0.03 + bid, uv.y * 0.02)));
	float Fe = g > 0.5 ? max(F, p.R0) * FP_GLASS_GAIN : F;
	// sheets of water: long vertical streaks a few metres wide brighten and break up the reflection
	float sheet = vnoise(vec2(uv.x * 0.42 + bid * 1.7, v * 0.011 - uTime * 0.01)) * vnoise(vec2(uv.x * 1.1 + bid, v * 0.03));
	sheet = mix(sheet, 0.3, smoothstep(0.5, 1.5, fwidth(uv.x * 1.1)));
	Fe *= mix(1.0, 0.55 + 2.0 * sheet, wet);
	vec3 refl = sky * Fe * (0.8 + 0.4 * panel * (1.0 - filtP)) * (0.9 + 0.25 * riv);
	// One WTC: the eight triangular facets catch the lit deck differently, which is what makes the taper read at night
	// facet tone: each triangle faces a different part of the lit deck (strong, flat-shaded per facet)
	float facetK = s2 > 1.0 ? 0.15 + 4.0 * pow(abs(sin(atan(N.z, N.x) * 2.0 + 0.4)), 3.0) : 1.0;
	refl *= facetK;
	// neighbouring lit windows and street lights mirrored in the glass: sparse warm/cool smears, stretched by the water film
	{
		vec2 rc = vec2(uv.x / 9.0 + R.x * 30.0, v / 14.0 + R.y * 20.0);
		vec2 ri = floor(rc), rf = fract(rc);
		float rh = h31(vec3(ri, bid * 0.37));
		float spot = step(0.9, rh) * exp(-pow((rf.x - 0.5) / 0.22, 2.0)) * exp(-pow((rf.y - 0.5) / 0.3, 2.0));
		vec3 rcol = fract(rh * 17.0) < 0.6 ? kelvin(2900.) : kelvin(4200.);
		float rfw = max(fwidth(rc.x), fwidth(rc.y));
		spot = mix(spot, 0.1 * 0.13, smoothstep(0.3, 1.0, rfw));
		refl += rcol * spot * Fe * 2.0 * (g > 0.5 ? 1.0 : 0.0);
	}

	// ---- masonry: wet darkening and streaky sheen
	float streak = vnoise(vec2(uv.x * 1.3 + bid * 3.1, uv.y * 0.045)) * vnoise(vec2(uv.x * 3.7, uv.y * 0.12 + bid));
	streak = mix(streak, 0.25, smoothstep(0.4, 1.2, fwidth(uv.x * 3.7)));
	vec3 alb = p.alb * mix(1.0, 0.62 - 0.14 * streak, wet) * 0.8;
	float Fw = 0.02 + 0.98 * pow(1.0 - max(dot(-V, N), 0.0), 5.0);
	vec3 sheen = skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * (0.25 + 1.6 * streak + 2.5 * sheet) * max(Fw, 0.05) * wet * 0.9;
	// soot / weathering below sills and cornices
	float grime = 0.8 + 0.2 * vnoise(vec2(uv.x * 0.2 + bid, v * 0.05));

	vec3 col;
	// interior seen through glass: a dark room plus the emitted light (transmission ~0.6, minus the reflected part)
	vec3 interior = vec3(0.004, 0.0035, 0.003) + emit / max(isWin, 1e-3) * isWin;
	if (g > 0.5) {
		// curtain wall: vision glass, spandrels at the slabs, mullions
		float spand = 1.0 - wmy;
		float mull = pulse(c.x + 0.5, 0.05, fw.x) * (1.0 - lodX);
		float slab = pulse(c.y + 0.5, p.office > 0.5 ? 0.04 : 0.09, fw.y) * (1.0 - lodY);
		vec3 spandrel = vec3(0.012, 0.013, 0.015) + refl * 1.15;
		vec3 vision = emit * (1.0 - F) * 1.1 + refl + vec3(0.003);
		col = mix(vision, spandrel, spand * (1.0 - lodY * 0.6));
		if (lodY > 0.0) col = mix(col, emit * (1.0 - F) * 1.1 + refl * 1.05, lodY * 0.5);
		vec3 mc = alb * amb * 0.6 + refl * 0.45;
		col = mix(col, mc, sat(mull * 0.8 + slab * 0.5));
		// mechanical floors: matte louvre bands instead of vision glass
		float lou = 0.7 + 0.3 * pulse(v / 0.4, 0.5, fwidth(v / 0.4));
		col = mix(col, vec3(0.018, 0.018, 0.02) * lou + amb * 0.08 + refl * 0.25, isMech);
		if (g < 0.95) col = mix(col, alb * amb + sheen + emit, 0.0);
	} else {
		// piers catch the street glow, recessed spandrels sit in shadow: faint vertical structure even where it's dark
		float pier = 1.0 - pulse(c.x, p.winW + 0.1, fw.x);
		float spandrel = (1.0 - pulse(c.y - p.sill + 0.5 - p.winH * 0.5, p.winH + 0.15, fw.y)) * (1.0 - pier);
		float relief = mix(1.0, mix(0.8, 1.25, pier) * mix(1.0, 0.85, spandrel), 1.0 - max(lodX, lodY));
		vec3 wall = alb * (amb + kelvin(2900.) * 0.05 * exp(-v / 35.0)) * grime * relief + sheen;
		// 8 Spruce: rippled stainless steel skin, bands of mirrored sky that wander across the facade
		if (ty == 38 && abs(s2 - 0.93) < 0.005) {
			float rip = 0.5 + 0.5 * sin(uv.x * 1.6 + sin(v * 0.045 + uv.x * 0.07) * 3.0);
			wall = skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * mix(0.25, 0.9, rip) + alb * amb * 0.5;
		}   // street light glows up the lower floors
		vec3 win = refl * 0.45 + emit * (1.0 - F);   // punched windows: blinds, grime and deep reveals cut the sky reflection
		col = wall * (1.0 - isWin * (1.0 - g * 0.5)) + win;
		// rain on the glass: lit windows spill a soft glow onto the wet wall around them
		col += emit / max(isWin, 0.05) * 0.0 + (lodX < 1.0 ? (1.0 - wm) * occ * 0.04 * wet * (officeMix > 0.5 ? kelvin(3800.) : kelvin(2800.)) * (1.0 - lodX) : vec3(0.0));
	}
	// ---- podium: lobbies, storefronts, uplights, street wash
	if (v < 14.0) {
		float shopW = mix(5.0, 8.0, h11(bid * 2.6));
		float sx = uv.x / shopW + h11(bid * 4.2) * 3.0;
		float sid = floor(sx);
		float sh = h21(vec2(bid, sid));
		float fwS = fwidth(sx);
		float glazed = pulse(sx, 0.8, fwS) * smoothstep(p.lobbyH - 0.3, p.lobbyH - 0.9, v) * step(0.3, v);
		vec3 shopC;
		if (ty == 30 || ty == 31 || ty == 39) {
			shopC = sh < 0.3 ? vec3(0.0) : (sh < 0.55 ? kelvin(3000.) : (sh < 0.85 ? kelvin(4500.) : vec3(0.95, 0.5, 0.35)));
			shopC *= (sh < 0.3 ? 0.0 : 0.6 + 1.2 * fract(sh * 7.)) * (ty == 39 ? 0.3 : 1.0);
			col = mix(col, shopC * glazed + refl * 0.5, lobby);
		} else {
			// office / tower lobby: tall glass, a bright ceiling, columns and mullions, people-height glow; a few dim
			shopC = kelvin(mix(2900., 4200., h11(bid * 1.4))) * mix(0.15, 1.1, pow(h11(bid * 2.2), 1.5)) * (p.dark > 0.5 ? 0.3 : 1.0);
			float colm = pulse(uv.x / 9.0, 0.86, fwidth(uv.x / 9.0));
			float mul = 1.0 - 0.5 * pulse(uv.x / 1.8, 0.08, fwidth(uv.x / 1.8));
			float ceil_ = 0.35 + 0.9 * smoothstep(p.lobbyH * 0.6, p.lobbyH * 0.92, v) * step(v, p.lobbyH * 0.95);
			float var = 0.6 + 0.6 * vnoise(vec2(uv.x * 0.15 + bid, 1.0));
			col = mix(col, shopC * colm * mul * ceil_ * var * smoothstep(p.lobbyH, p.lobbyH - 0.6, v) + refl, lobby);
			// masonry podiums are uplit by fixtures at the base, in scallops
			if (g < 0.5) {
				float scal = pow(0.5 + 0.5 * cos(6.2832 * (uv.x / 4.5)), 3.0);
				scal = mix(scal, 0.31, smoothstep(0.3, 1.0, fwidth(uv.x / 4.5)));
				col += alb * kelvin(3000.) * 1.3 * exp(-v / 5.0) * (0.3 + scal) * (1.0 - lobby * 0.5);
			}
		}
		// street lights (LED) wash the lowest floors
		col += alb * kelvin(3600.) * 0.35 * exp(-v / 7.0);
	}
	// upper floors under a crown are often floodlit too
	if ((ty == 33 || ty == 34 || ty == 47) && h11(bid * 5.9) < 0.55) {
		float k = smoothstep(refH - 30.0, refH, v) * step(v, refH + 0.5);
		col += alb * kelvin(3200.) * 0.7 * k * (0.5 + 0.5 * pulse(uv.x / 2.0, 0.5, fwidth(uv.x / 2.0)));
	}
	return col;
}

// ---------------------------------------------------------------- legacy API (used by skyline_near.js): the old window grid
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

// light colour of a floodlit crown, from the seed in _INFO2.z
vec3 crownLight(float s) {
	if (s < 0.08) return vec3(1.0, 0.66, 0.32);        // gold (high-pressure sodium look), rare
	if (s < 0.45) return kelvin(3000.);               // warm white
	if (s < 0.7) return kelvin(4000.);                // neutral white
	if (s < 0.9) return kelvin(5600.);                // cool LED white
	return vec3(0.45, 0.85, 1.0);                     // the odd coloured LED wash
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
	if (s < 0.2) return vec3(1.0, 0.62, 0.26);
	if (s < 0.4) return vec3(1.0, 0.78, 0.52);
	if (s < 0.6) return vec3(0.92, 0.94, 1.0);
	if (s < 0.8) return vec3(0.80, 0.86, 1.0);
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
	float hgt = vW.y - g;
	// ambient light on facades: sky dome seen by the surface + warm street glow from below
	vec3 skyN = skyColor(normalize(vec3(N.x, max(N.y, 0.0) + 0.35, N.z)));
	vec3 street = vec3(1.0, 0.55, 0.24) * 0.03 * exp(-hgt / 18.0);
	// cool overcast + warm city glow for this normal (water/sky unit), plus warm street light that fades up the building
	vec3 amb = skyAmbient(N) * 1.4 + street * 1.3 + vec3(0.0012, 0.001, 0.0008);
	vec3 col = vec3(0.0);
	// glTF export flips TEXCOORD_0.v (v' = 1 - v); facade height is taken from the world position instead
	vec2 fuv = vec2(vUv.x, hgt);
	// old type ids 0-4 -> facade classes
	if (ty <= 4) ty = ty == 0 ? 30 : ty == 1 ? 35 : ty == 2 ? 36 : ty == 3 ? 33 : 37;
	if ((ty >= 30 && ty <= 39) || ty == 47) {
		col = facadeShade(ty, bid, vec2(vUv.x, hgt), vW, N, V, topY - g, crownY - g, amb, s2);
	} else if (ty == 40) {      // floodlit masonry crown: lit from the ledge at crownY, piers and dark slit windows
		vec3 lc = crownLight(s2);
		float above = max(vW.y - crownY, 0.0);
		float tierH = max(topY - crownY, 6.0);
		float flood = 0.12 + 2.2 * exp(-above / max(tierH * 0.3, 3.0));
		float pier = pulse(vUv.x / 2.2, 0.42, fwidth(vUv.x / 2.2));
		float slit = pulse(fuv.y / 3.6, 0.55, fwidth(fuv.y / 3.6)) * (1.0 - pier);
		float cornerGlow = 0.7 + 0.3 * pow(abs(dot(N.xz, normalize(V.xz))), 0.5);
		vec3 stone = vec3(0.52, 0.50, 0.46);   // limestone / cream terra cotta: the light colour should dominate, not the stone
		col = stone * lc * flood * mix(0.55, 1.0, pier) * mix(1.0, 0.35, slit) * cornerGlow * FP_CROWN_GAIN;
		// a few lit windows behind the crown's openings
		col += kelvin(3000.) * slit * 0.4 * step(h31(vec3(floor(fuv / vec2(2.2, 3.6)), bid)), 0.12);
		if (N.y > 0.7) col *= 0.35;
		col += amb * stone * 0.3;
	} else if (ty == 41) {      // glazed lantern lit from inside
		vec3 lc = crownLight(s2);
		float mull = pulse(vUv.x / 1.6, 0.1, fwidth(vUv.x / 1.6));
		float tr = pulse(fuv.y / 2.8, 0.08, fwidth(fuv.y / 2.8));
		float k = clamp((vW.y - crownY) / max(topY - crownY, 1.0), 0.0, 1.0);
		float fin = 0.55 + 0.45 * pow(abs(sin(vUv.x * 1.9635)), 0.6);           // vertical fins catching the LED wash
		col = mix(lc, kelvin(3500.), 0.4) * mix(0.9, 0.35, k) * fin * (1.0 - 0.75 * max(mull, tr));
		if (N.y > 0.7) col *= 0.2;
	} else if (ty == 42) {      // metal spire / mast; s2 = LED floodlight level
		vec3 R = reflect(V, N);
		vec3 lc = kelvin(5200.);
		float band = 0.6 + 0.4 * pulse(vW.y / 6.0, 0.5, fwidth(vW.y / 6.0));
		col = vec3(0.05) * amb + skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * 0.2 + lc * s2 * FP_SPIRE_GAIN * band;
	} else if (ty == 43) {      // roof
		col = vec3(0.06, 0.058, 0.055) * amb + skyColor(vec3(0, 1, 0)) * 0.05;
	} else if (ty == 44) {      // rooftop mechanical: dark louvres, a little city glow
		float lou = pulse(fuv.y / 0.35, 0.5, fwidth(fuv.y / 0.35));
		col = vec3(0.05, 0.05, 0.052) * amb * mix(0.6, 1.2, lou) + vec3(1.0, 0.6, 0.3) * 0.002;
	} else if (ty == 45) {      // wooden water tank
		float stave = pulse(vUv.x / 0.14, 0.85, fwidth(vUv.x / 0.14));
		float hoop = pulse(fuv.y / 0.6, 0.1, fwidth(fuv.y / 0.6));
		col = vec3(0.16, 0.10, 0.06) * amb * mix(0.7, 1.0, stave) * (1.0 - 0.4 * hoop) * 1.3;
	} else if (ty == 46) {      // cornice / parapet: the building's masonry, wet, catching street glow
		vec3 a = mix(vec3(0.30, 0.25, 0.19), vec3(0.45, 0.41, 0.35), h11(bid * 0.731 + 0.17)) * 0.7;
		vec3 R = reflect(V, N);
		col = a * amb * 1.2 + skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * 0.06;
	} else if (ty == 48) {      // ground: wet asphalt and pavement, lamp pools, storefront glow, the esplanade edge
		vec3 R = reflect(V, N);
		float n1 = vnoise(vW.xz * 0.05), n2 = vnoise(vW.xz * 0.23 + 3.0);
		// street lamps every ~30 m along the streets and the esplanade: pools of light, smeared toward the viewer on wet ground
		vec2 lq = vW.xz / vec2(28.0, 30.0);
		vec2 lc = fract(lq) - 0.5;
		float lh = h21(floor(lq));
		float pool = exp(-dot(lc * vec2(1.0, 0.35), lc * vec2(1.0, 0.35)) * 18.0) * step(0.35, lh);
		pool = mix(pool, 0.12, smoothstep(0.3, 1.0, fwidth(lq.x)));
		vec3 lampC = lh > 0.8 ? vec3(1.0, 0.55, 0.22) : kelvin(3600.);
		float puddle = smoothstep(0.55, 0.75, n1 * 0.6 + n2 * 0.4) * uWet;
		vec3 asphalt = vec3(0.003, 0.0029, 0.0028) * (0.7 + 0.6 * n2);
		col = asphalt + lampC * pool * (0.05 + 0.25 * puddle)
		    + skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * (0.012 + 0.16 * puddle) * uWet
		    + kelvin(3000.) * 0.012 * (0.5 + n1);       // glow spilling from storefronts and lobbies
		if (N.y < 0.5) {                                 // bulkhead face: wet stone, dark algae band near the water
			float wl = smoothstep(WATER_Y + 1.3, WATER_Y + 0.2, vW.y);
			col = mix(vec3(0.006, 0.0058, 0.0055), vec3(0.003, 0.004, 0.003), wl) * (0.8 + 0.4 * n2) + amb * 0.03;
			// a thin wet specular line where the coping catches the lit deck
			col += skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * 0.25 * smoothstep(-0.3, 0.0, vW.y - g) * uWet;
		}
	} else if (ty == 49) {      // copper / gilded / steel roof, floodlit from its base
		vec3 metal = s2 < 0.2 ? vec3(0.75, 0.55, 0.25) : (s2 < 0.7 ? vec3(0.22, 0.38, 0.30) : vec3(0.35, 0.36, 0.38));
		float above = max(vW.y - crownY, 0.0);
		float H = max(topY - crownY, 4.0);
		float flood = s2 >= 0.2 && s2 < 0.7 ? 0.05 + 0.35 * exp(-above / (H * 0.25)) : 0.15 + 1.1 * exp(-above / (H * 0.5));   // copper roofs stay dark above the lit crown
		float seam = pulse(vUv.x / 1.2, 0.15, fwidth(vUv.x / 1.2));
		float dormer = pulse(vUv.x / 5.0, 0.18, fwidth(vUv.x / 5.0)) * pulse(fuv.y / 9.0, 0.2, fwidth(fuv.y / 9.0));
		vec3 R = reflect(V, N);
		col = metal * kelvin(3200.) * flood * 1.0 * (1.0 - 0.3 * seam) + skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * 0.12;
		col += kelvin(3000.) * dormer * 0.5 * step(0.5, s2);
	} else if (ty == 5) {       // old floodlit crown
		float k = clamp((vW.y - crownY) / max(topY - crownY, 1.0), 0.0, 1.0);
		float ribs = 0.55 + 0.45 * pulse(vUv.x / 2.4, 0.45, fwidth(vUv.x / 2.4));
		float slit = pulse(vUv.y / 2.2, 0.5, fwidth(vUv.y / 2.2));
		vec3 cc = crownPalette(s2);
		float up = 0.9 + 1.2 * (1.0 - fract((vW.y - crownY) / 9.0));
		col = cc * cc * (0.35 + 0.65 * k) * ribs * mix(0.8, 1.15, slit) * up * 0.9;
		if (N.y > 0.7) col *= 0.4;
	} else if (ty == 6) {       // roofs, bulkheads
		col = vec3(0.07, 0.068, 0.065) * amb;
	} else if (ty == 7) {       // steel
		vec3 R = reflect(V, N);
		col = vec3(0.04) * amb + skyColor(normalize(vec3(R.x, abs(R.y), R.z))) * 0.12;
		col += vec3(1.0, 0.6, 0.3) * 0.08 * smoothstep(-0.2, 0.6, N.y);
	} else if (ty == 8) {       // ground
		float n = vnoise(vW.xz * 0.02) * vnoise(vW.xz * 0.11 + 3.0);
		col = vec3(0.02, 0.018, 0.016) + vec3(1.0, 0.55, 0.25) * 0.12 * n;
	} else {                    // ty 9: floodlit masonry (bridge towers, anchorages)
		vec3 stone = vec3(0.55, 0.47, 0.38);
		float course = pulse(vW.y / 1.1, 0.92, fwidth(vW.y / 1.1));
		float grime = 0.75 + 0.25 * vnoise(vec2(vUv.x * 0.15, vW.y * 0.04) + bid);
		float above = vW.y - crownY;
		float flood = 1.4 * exp(-max(above, 0.0) / 20.0) * step(-1.0, above)
		            + 0.9 * exp(-max(vW.y - WATER_Y, 0.0) / 10.0)
		            + 0.35 * exp(-max(topY - vW.y, 0.0) / 4.0) + 0.06;
		float pool = 0.6 + 0.4 * pow(abs(sin(vUv.x * 0.35)), 2.0);
		float face = 0.45 + 0.55 * abs(dot(N.xz, normalize(vec2(-0.17, -0.98))));
		col = stone * (amb * 0.7 + vec3(1.0, 0.60, 0.30) * 0.085 * flood * pool * face) * mix(0.8, 1.0, course) * grime;
	}
	// atmospheric haze
	float hz = hazeAmount(vDist, vW.y);
	if (ty >= 30) col *= 1.0 - 0.35 * hz;
	// ground and bulkhead sit on the river plane: use the water shader's haze scaling so the shore doesn't read as a fog band
	if (ty == 48) hz *= mix(0.6, 0.35, smoothstep(400.0, 1100.0, vDist));      // scattering takes light out of the line of sight before the veil adds its own
	col = col * (1.0 - hz) + hazeColor(V) * hz;
	gl_FragColor = vec4(finish(col), 1.0);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;
