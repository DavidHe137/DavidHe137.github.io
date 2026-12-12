// Rain on the kitchen window glass (SPEC §12). Owner: skyline track, rain unit.
//
// Integration API
// ---------------
//   export async function install(root, ctx) -> { update(dt, t), dispose(), setBackground(tex, opts?), handles, uniforms }
//       Finds every mesh whose material name starts with "GLASS_window" and turns its glass into rainy glass.
//       ctx = { THREE, scene, renderer, camera, quality, t, backgroundTexture?, bgCoc? } (SPEC §11).
//   export function applyRain(material, { renderer, camera, quality, background, panes, seed, time }) -> handle
//       Mutates `material` in place (onBeforeCompile replaces its shaders; works on MeshPhysical/Standard/Basic).
//       handle = { material, uniforms, setBackground(tex), bind(mesh), dispose() }. Call handle.bind(mesh) once.
//   export function createRainPane({ width, height, quality, background, panes, seed }) -> { mesh, handle, update(dt, t) }
//       A stand-alone glass plane (XY plane, normal +Z = the viewer's side) for previews.
//
// Background contract (agreed with the engine): the drops refract a SCREEN-SPACE copy of the frame behind the glass
// (far scene + interior opaques, linear HDR, mipmapped: LinearMipmapLinear), passed as ctx.backgroundTexture or via
// setBackground(). With it, the glass writes the final colour (opacity 1, it replaces what is behind). It writes
// gl_FragDepth = the glass depth only under drops, and the far plane elsewhere, so the
// engine's depth-based DOF blurs the city behind clear glass as distant and the drops as on the glass (1.5 m away
// at the default camera). Optional: uniforms.uBgCoc (px) adds the shader's own defocus to the background, for a
// pipeline whose DOF cannot see that depth (setBackground(tex, { coc }), depthCut: 0). Without a background
// texture it falls back to a procedural, blurred city-bokeh plate and alpha-blends (drops, fog and haze only).
//
// Everything is deterministic in t. Units: metres in the glass plane (x right, y up, seen from inside).
import * as THREE from "three";

const MAX_LIGHTS = 3;

const VERT = /* glsl */ `
uniform vec3 uOrigin, uAxisU, uAxisV;
varying vec3 vWorld;
varying vec2 vP;
#include <common>
#include <logdepthbuf_pars_vertex>
void main() {
	vec4 w = modelMatrix * vec4(position, 1.0);
	vWorld = w.xyz;
	vec3 d = w.xyz - uOrigin;
	vP = vec2(dot(d, uAxisU), dot(d, uAxisV));
	vec4 mvPosition = viewMatrix * w;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
}`;

const FRAG = /* glsl */ `
#include <common>
#include <logdepthbuf_pars_fragment>
uniform float uTime, uSeed;
uniform vec3 uOrigin, uAxisU, uAxisV, uNormal;
uniform vec2 uPaneSize, uPaneDiv;
uniform sampler2D uBg;
uniform float uHasBg, uBgCoc, uDepthCut, uFarDepth;
uniform vec2 uBgSize, uRes;
uniform float uFovY;
uniform float uLens, uDensity, uRivulets, uFog, uSpec, uGlassRefl, uBgGain, uDropGain;
uniform vec3 uLightPos[${MAX_LIGHTS}];
uniform vec3 uLightCol[${MAX_LIGHTS}];
uniform vec3 uRoom;
varying vec3 vWorld;
varying vec2 vP;

struct Drop { vec2 c; vec2 q; float r; float m; };

float gPx;          // metres per pixel on the glass
vec2 gWH;           // this pane's size (m)
float gSeed;

float hash12(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
vec2 hash22(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.xx + p3.yz) * p3.zy); }
vec3 hash32(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); p3 += dot(p3, p3.yxz + 33.33); return fract((p3.xxy + p3.yzz) * p3.zyx); }
vec4 hash42(vec2 p) { vec4 p4 = fract(vec4(p.xyxy) * vec4(.1031, .1030, .0973, .1099)); p4 += dot(p4, p4.wzxy + 33.33); return fract((p4.xxyz + p4.yzzw) * p4.zywx); }
float vnoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
	return mix(mix(hash12(i), hash12(i + vec2(1, 0)), f.x), mix(hash12(i + vec2(0, 1)), hash12(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = .5, s = 0.; for (int i = 0; i < 4; i++) { s += a * vnoise(p); p = p * 2.03 + 17.1; a *= .5; } return s / .9375; }

// A drop at c with radius r; stretch = (above, below) elongation; wob = outline irregularity.
void consider(inout Drop best, vec2 p, vec2 c, float r, vec2 stretch, float wob, float ph) {
	if (r <= 0.) return;
	vec2 d = p - c;
	if (abs(d.x) > r * 1.3 || abs(d.y) > r * 2.) return;
	float sy = d.y > 0. ? stretch.x : stretch.y;
	vec2 q = vec2(d.x, d.y / sy) / r;
	float l = length(q);
	if (l > 1.3) return;
	float th = atan(q.y, q.x);
	l *= 1. + wob * (sin(th * 2. + ph * 6.2831) * .6 + sin(th * 3. + ph * 17.) * .4);
	float aa = gPx / r;
	float m = 1. - smoothstep(1. - aa, 1. + aa * .5, l);
	m *= smoothstep(.25, .9, r / gPx);          // sub-pixel drops fade into the haze term instead
	if (m > best.m) { best.c = c; best.q = q * (l / max(length(q), 1e-4)); best.r = r; best.m = m; }
}

float stopGo(float u, float n) { return u - sin(6.2831853 * n * u) / (6.2831853 * n) * .93; }

// Rivulet channel: water follows the same wet path every time, so the wiggle is fixed per column.
float pathX(float y, vec4 s, float colW) {
	float n = vnoise(vec2(y * 16., s.x * 91.)) + .45 * vnoise(vec2(y * 48., s.y * 37.));
	return colW * (.5 + .1 * sin(y * mix(7., 13., s.x) + s.y * 6.28) + .4 * (n / 1.45 - .5));
}

// full: also draw the head and the trail beads (false = only the clearing mask, used at static-drop centres).
void rivulets(inout Drop best, vec2 p, float colW, float lseed, bool full, inout float clear, inout vec2 wet) {
	float cx = p.x / colW;
	float id = floor(cx);
	vec4 s = hash42(vec2(id + 0.37, lseed));
	if (s.x > uRivulets) return;
	float P = mix(28., 80., s.y);
	float cyc = uTime / P + s.z * 9.;
	float k = floor(cyc), u = fract(cyc);
	vec4 h = hash42(vec2(id * 1.7 + k * .618, lseed + k * 1.31));
	float H = gWH.y;
	float y0 = H * mix(.45, 1.02, h.x);
	float L = y0 * mix(.3, 1.15, h.y);
	float runFrac = mix(.3, .7, h.z);
	float ur = clamp(u / runFrac, 0., 1.);
	float dist = L * stopGo(ur * ur * (3. - 2. * ur) * .35 + ur * .65, floor(mix(2., 6.99, h.w)));
	float yh = y0 - dist;
	float R = mix(.0021, .0038, fract(h.x * 7.3 + h.w * 3.1));
	float life = 1. - smoothstep(.95, 1., u);
	float x0 = id * colW;
	vec4 ps = hash42(vec2(id, lseed + 5.));
	if (p.y < yh - R * 2. || p.y > y0 + R) return;
	if (full) consider(best, p, vec2(x0 + pathX(yh, ps, colW), yh), R * life * mix(.85, 1., ur), vec2(1.55, .95), .03, h.w);
	if (p.y > yh) {
		float dx = p.x - x0 - pathX(p.y, ps, colW);
		float age = (p.y - yh) * runFrac * P / max(L, 1e-3) + max(u - runFrac, 0.) * P;
		float fresh = exp(-age / 18.);
		float band = 1. - smoothstep(R * 1.1, R * 2.2, abs(dx));
		clear = max(clear, band * (1. - smoothstep(25., 140., age)) * life);
		if (!full) return;
		float w = R * mix(.3, .8, fresh) * life;
		float film = 1. - smoothstep(w * .5, w, abs(dx));
		if (film * fresh > wet.x) wet = vec2(film * mix(.35, 1., fresh), dx / max(w, 1e-5));
		// beads left behind along the trail (fixed in glass space)
		float seg = R * 2.6;
		float j = floor(p.y / seg);
		vec3 hb = hash32(vec2(id * 3.1 + j * .173, k + lseed));
		float by = (j + .5 + (hb.y - .5) * .45) * seg;
		if (hb.x < .8 && by > yh + R * 1.6 && by < y0) {
			float bage = (by - yh) * runFrac * P / max(L, 1e-3) + max(u - runFrac, 0.) * P;
			float br = R * mix(.16, .44, hb.z * hb.z) * mix(.6, 1., exp(-bage / 60.)) * life;
			consider(best, p, vec2(x0 + pathX(by, ps, colW) + (hb.y - .5) * R * .5, by), br, vec2(1.15, .95), .06, hb.z);
		}
	}
}

float clearAt(vec2 c) {
	Drop dummy; dummy.m = 2.; float cl = 0.; vec2 wt = vec2(0.);
	rivulets(dummy, c, .034, gSeed + 1., false, cl, wt);
	rivulets(dummy, c, .052, gSeed + 2., false, cl, wt);
	return cl;
}

// Beaded drops: one per cell, born by an impact, living for a while, wiped by passing rivulets.
void beads(inout Drop best, vec2 p, float cell, float rMin, float rMax, float dens, float period, float lseed, bool useClear, float clearPx) {
	vec2 off = vec2(31.7, 17.3) * lseed;
	vec2 g = p / cell + off;
	vec2 base = floor(g - .5);                 // the 2x2 block of cells whose drops can reach p (r < cell / 2)
	for (int j = 0; j < 4; j++) {
#if RAIN_Q == 0
		if (j > 0) break;
		vec2 id = floor(g);
#else
		vec2 id = base + vec2(float(j & 1), float(j >> 1));
#endif
		vec2 h0 = hash22(id + lseed);
		float cyc = uTime / period + h0.x * 7.;
		float k = floor(cyc), u = fract(cyc);
		vec4 h = hash42(id + k * vec2(7.13, 3.71) + lseed);
		vec2 c = (id + .5 + (h.zw - .5) * (1. - 2.2 * rMax / cell)) * cell - off * cell;
#if RAIN_Q > 0
		c = (id + h.zw) * cell - off * cell;
#endif
		if (length(p - c) > rMax * 1.5) continue;
		float cluster = smoothstep(.3, .7, vnoise(c * 6. + lseed) * .65 + vnoise(c * 17. - lseed) * .35);
		if (h.x > dens * uDensity * mix(.3, 1.45, cluster)) continue;
		float r = mix(rMin, rMax, pow(h.y, 2.6 - cluster * 1.2));
		float cl = useClear ? clearAt(c) : clearPx;
		if (h0.y < cl * 1.05) continue;
		float born = u * period;
		r *= smoothstep(0., .12, born) * (1. - step(.985, u));
		r *= 1. + .25 * exp(-born * 6.);                     // impact: flattens out, then settles
		consider(best, p, c, r, vec2(.9, 1.05), .015 + .05 * smoothstep(.0015, .005, r), h0.y);
	}
}

vec3 bgLod(vec2 uv, float lod) { return textureLod(uBg, clamp(uv, vec2(.001), vec2(.999)), lod).rgb * uBgGain; }

// Background through clear glass, with the defocus the engine's DOF will not add (it sees the glass depth).
vec3 bgDof(vec2 uv, float coc, float lodBase) {
	if (coc < 1.5) return bgLod(uv, max(lodBase, 0.));
	const int N = __TAPS__;
	float rad = coc * .5;
	float lod = clamp(log2(rad * 2.4 / sqrt(float(N))) + lodBase, 0., 9.);
	float rot = hash12(gl_FragCoord.xy) * 6.2831;
	vec3 acc = vec3(0.); float ws = 0.;
	for (int i = 0; i < N; i++) {
		float fi = float(i) + .5;
		float rr = sqrt(fi / float(N)) * rad, a = fi * 2.39996323 + rot;
		vec3 s = bgLod(uv + vec2(cos(a), sin(a)) * rr / uRes, lod);
		float w = 1. + .6 * min(dot(s, vec3(.3, .6, .1)), 8.);
		acc += s * w; ws += w;
	}
	return acc / ws;
}

float fogMask(vec2 p) {
	float n = fbm(p * vec2(4.5, 6.5) + vec2(uTime * .002, uTime * .004));
	float n2 = fbm(p * 23. + 3.1);
	float bottom = clamp((.07 + .09 * n + .03 * n2 - p.y) / .12, 0., 1.);
	vec2 e = min(p, gWH - p);
	float corner = clamp(length(max(vec2(.2 + .1 * n) - e, vec2(0.))) / .24, 0., 1.);
	float side = smoothstep(.03 + .03 * n, 0., min(e.x, e.y));
	float f = max(max(bottom * bottom * (3. - 2. * bottom), corner * corner * .85), side * .5);
	return clamp(f * (.55 + .9 * n2 * n2), 0., 1.) * uFog;
}

void main() {
	#include <logdepthbuf_fragment>
	vec2 cellSz = uPaneSize / uPaneDiv;
	vec2 pc = clamp(floor(vP / cellSz), vec2(0.), uPaneDiv - 1.);
	vec2 p = vP - pc * cellSz;
	gWH = cellSz;
	gSeed = uSeed + dot(pc, vec2(3.17, 7.31));
	vec2 dpx = dFdx(vP), dpy = dFdy(vP);
	gPx = max(max(length(dpx), length(dpy)), 1e-6);
	mat2 Mpm = mat2(dpx, dpy);
	float det = Mpm[0][0] * Mpm[1][1] - Mpm[1][0] * Mpm[0][1];
	mat2 Jmp = abs(det) > 1e-14 ? inverse(Mpm) : mat2(1. / gPx);

	Drop best; best.c = vec2(0.); best.q = vec2(0.); best.r = 1.; best.m = 0.;
	float clear = 0.; vec2 wet = vec2(0.);
	rivulets(best, p, .034, gSeed + 1., true, clear, wet);
	rivulets(best, p, .052, gSeed + 2., true, clear, wet);
	beads(best, p, .021, .0018, .0055, .42, 320., gSeed + 7., true, 0.);
	beads(best, p, .0105, .0008, .0034, .72, 260., gSeed + 3., true, 0.);
	beads(best, p, .0058, .0004, .0018, .8, 180., gSeed + 4., true, 0.);
#if RAIN_Q > 1
	if (gPx < .0009) beads(best, p, .0027, .00015, .00065, .7, 140., gSeed + 5., false, clear);
	if (gPx < .00035) beads(best, p, .0011, .00006, .00022, .55, 90., gSeed + 6., false, clear);
#endif
	// sub-pixel droplets: an area-weighted haze that softens and dims what is behind
	float haze = .02 + (1. - smoothstep(.25, .9, .00095 / gPx)) * .07 + (1. - smoothstep(.25, .9, .0004 / gPx)) * .07;
	haze = clamp(haze * (1. - clear * .85) * uDensity, 0., .35);

	vec2 frag = gl_FragCoord.xy;
	vec2 uv = frag / uRes;
	float lodBase = log2(max(uBgSize.y / uRes.y, 1e-3));
	float pixPerRad = uRes.y / (2. * tan(uFovY * .5));
	vec3 V = normalize(cameraPosition - vWorld);

	vec3 back = bgDof(uv, uBgCoc, lodBase);
	vec3 hazeCol = bgLod(uv, clamp(lodBase + 3. + .5 * log2(max(uBgCoc, 1.)), 0., 9.));
	vec3 col = mix(back, hazeCol * .82 + uRoom * .02, haze);

	// thin wet film of a fresh trail: a narrow lens, slightly brighter at its crest
	if (wet.x > .001) {
		vec2 dirPix = normalize(Jmp * vec2(1., 0.));
		vec3 film = bgLod(uv - dirPix * wet.y * 3. / uRes, max(lodBase, 0.) + 1.);
		col = mix(col, film * 1.05, wet.x * .8);
	}

	if (best.m > .001) {
		float lq = min(length(best.q), .999);
		float hgt = sqrt(1. - lq * lq);
		float theta = asin(lq) * 1.25;                       // contact angle ~ 70-110 deg: steeper than a hemisphere at the rim
		float dev = .34 * theta * uLens;                      // (n - 1) * surface tilt
		vec2 dirPix = Jmp * best.q;
		dirPix = dot(dirPix, dirPix) > 1e-12 ? normalize(dirPix) : vec2(0.);
		vec2 uvS = uv - dirPix * dev * pixPerRad / uRes;      // convex lens: sees the opposite side -> flipped image
		float rPix = best.r / gPx;
		float field = .45 * pixPerRad * uLens;
		float lod = clamp(log2(max(field / max(rPix, .5), 1.)) + lodBase + mix(-.3, -2.2, smoothstep(3., 25., rPix)), 0., 7.);
		vec3 refr = bgLod(uvS, lod);
		vec3 dropCol = refr * vec3(.93, .96, 1.) * uDropGain;
		// refracting rim: grazing rays see the dark room/frame, a thin dark ring
		float rim = smoothstep(.74, .99, lq);
		dropCol = mix(dropCol * (1. + .25 * smoothstep(.75, .2, lq)), dropCol * .15 + uRoom * .03, rim * .85);
		vec3 N3 = normalize(uNormal * hgt + (uAxisU * best.q.x + uAxisV * best.q.y) * 1.1);
		float fres = .02 + .98 * pow(1. - max(dot(N3, V), 0.), 5.);
		vec3 spec = vec3(0.), caus = vec3(0.);
		for (int i = 0; i < ${MAX_LIGHTS}; i++) {
			vec3 Ld = uLightPos[i] - vWorld; float d2 = dot(Ld, Ld); vec3 L = Ld * inversesqrt(d2);
			vec3 Hh = normalize(L + V);
			float nh = max(dot(N3, Hh), 0.);
			spec += uLightCol[i] * (smoothstep(.9990, .9998, nh) * 2.5 + pow(nh, 300.) * .06) / max(d2, .3);
			// light focused through the drop: a soft crescent on the far side from the lamp
			vec2 lq2 = vec2(dot(L, uAxisU), dot(L, uAxisV));
			float cr = smoothstep(.35, .85, dot(best.q, -normalize(lq2 + 1e-5))) * smoothstep(1., .75, lq);
			caus += uLightCol[i] * cr * .004 / max(d2, .3);
		}
		dropCol += (spec * uSpec + caus) * (.4 + .6 * fres) + uRoom * fres * mix(.7, .25, smoothstep(3., 20., rPix));
		col = mix(col, dropCol, best.m);
	}

	// flat-glass reflection of the lamps (soft, 4 %) and a faint room sheen
	vec3 Rv = reflect(-V, uNormal);
	vec3 refl = uRoom * .01;
	for (int i = 0; i < ${MAX_LIGHTS}; i++) {
		vec3 L = normalize(uLightPos[i] - vWorld);
		float c = dot(Rv, L);
		refl += uLightCol[i] * smoothstep(.9975, .9995, c) * .06;
	}
	col += refl * uGlassRefl;

	// condensation fog on the inside: blurs, dims, and catches the warm interior light
	float fog = fogMask(p);
	if (fog > .001) {
		vec3 fogCol = bgLod(uv, clamp(lodBase + 5.5, 0., 9.)) * .55;
		for (int i = 0; i < ${MAX_LIGHTS}; i++) {
			vec3 Ld = uLightPos[i] - vWorld; float d2 = dot(Ld, Ld);
			fogCol += uLightCol[i] * .0035 / max(d2, .3);
		}
		fogCol += uRoom * .05;
		float fine = gPx < .0004 ? .85 + .3 * hash12(floor(p / .00025)) : 1.;
		col = mix(col, fogCol * fine, fog * .9);
	}

	float a = 1.;
	if (uHasBg < .5) a = clamp(best.m * .92 + fog * .85 + haze * .6 + wet.x * .35 + dot(refl, vec3(.3)) , 0., 1.);
	gl_FragColor = vec4(col, a);
	// depth: the glass's own depth only under drops and fresh film, so the engine's DOF blurs the city behind
	// the clear glass as far away, and the drops as being on the glass.
	float zGlass = gl_FragCoord.z;
	#ifdef USE_LOGDEPTHBUF
	zGlass = gl_FragDepth;
	#endif
	gl_FragDepth = (uDepthCut < .5 || best.m > .5) ? zGlass : uFarDepth;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`;

// ---------------------------------------------------------------------------------------------
// Procedural fallback: a blurred, rainy city-bokeh plate (deterministic).
let _fallback = null;
function fallbackTexture() {
	if (_fallback) return _fallback;
	const W = 1024, H = 512;
	const cv = typeof OffscreenCanvas !== "undefined" ? new OffscreenCanvas(W, H) : Object.assign(document.createElement("canvas"), { width: W, height: H });
	const g = cv.getContext("2d");
	let s = 1234567;
	const rnd = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
	const sky = g.createLinearGradient(0, 0, 0, H);
	sky.addColorStop(0, "#0d1220"); sky.addColorStop(0.42, "#2a2633"); sky.addColorStop(0.56, "#3b3036"); sky.addColorStop(0.62, "#141318"); sky.addColorStop(1, "#07080b");
	g.fillStyle = sky; g.fillRect(0, 0, W, H);
	for (let i = 0; i < 70; i++) { // towers
		const x = rnd() * W, w = 15 + rnd() * 45, top = H * (0.18 + rnd() * 0.4);
		g.fillStyle = `rgba(${12 + rnd() * 10},${13 + rnd() * 10},${20 + rnd() * 12},0.9)`; g.fillRect(x, top, w, H * 0.62 - top);
	}
	const blob = (x, y, r, c, a) => { const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(${c},${a})`); gr.addColorStop(0.7, `rgba(${c},${a * 0.6})`); gr.addColorStop(1, `rgba(${c},0)`); g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); };
	const pal = ["255,196,120", "255,226,170", "255,240,220", "180,210,255", "255,150,90", "255,90,70"];
	g.globalCompositeOperation = "lighter";
	for (let i = 0; i < 900; i++) { const y = H * (0.2 + 0.42 * Math.pow(rnd(), 0.6)); blob(rnd() * W, y, 2 + rnd() * 9, pal[(rnd() * (rnd() < 0.9 ? 4 : 6)) | 0], 0.25 + rnd() * 0.5); }
	for (let i = 0; i < 140; i++) { const x = rnd() * W, y = H * (0.64 + rnd() * 0.34); g.fillStyle = `rgba(${pal[(rnd() * 3) | 0]},${0.05 + rnd() * 0.12})`; g.fillRect(x, y, 2 + rnd() * 4, 6 + rnd() * 40); } // river streaks
	g.globalCompositeOperation = "source-over";
	const tex = new THREE.CanvasTexture(cv);
	tex.colorSpace = THREE.SRGBColorSpace;
	tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter;
	tex.userData.size = [W, H];
	return (_fallback = tex);
}

// ---------------------------------------------------------------------------------------------
const DEFAULT_LIGHTS = [
	{ pos: [-0.55, 1.80, -0.30], col: [1.0, 0.62, 0.30], power: 3.0 },   // pendant over board/window (SPEC §15)
	{ pos: [0.55, 1.80, -0.30], col: [1.0, 0.62, 0.30], power: 3.0 },    // pendant over poster pier
	{ pos: [0, -100, 0], col: [0, 0, 0], power: 0 },
];
const QN = { low: 0, medium: 1, high: 2 };

export function applyRain(material, opts = {}) {
	const quality = opts.quality || "high";
	const q = QN[quality] ?? 2;
	const lights = (opts.lights || DEFAULT_LIGHTS).slice(0, MAX_LIGHTS);
	while (lights.length < MAX_LIGHTS) lights.push(DEFAULT_LIGHTS[2]);
	const uniforms = {
		uTime: opts.time || { value: 0 },
		uSeed: { value: opts.seed ?? 0 },
		uOrigin: { value: new THREE.Vector3() }, uAxisU: { value: new THREE.Vector3(1, 0, 0) }, uAxisV: { value: new THREE.Vector3(0, 1, 0) }, uNormal: { value: new THREE.Vector3(0, 0, 1) },
		uPaneSize: { value: new THREE.Vector2(1, 1) }, uPaneDiv: { value: new THREE.Vector2(...(opts.panes || [1, 1])) },
		uBg: { value: null }, uHasBg: { value: 0 }, uBgCoc: { value: opts.coc ?? 0 }, uDepthCut: { value: opts.depthCut ?? 1 }, uFarDepth: { value: 1 }, uBgSize: { value: new THREE.Vector2(1024, 512) },
		uRes: { value: new THREE.Vector2(1600, 1000) }, uFovY: { value: 0.6 },
		uLens: { value: opts.lens ?? 0.55 }, uDensity: { value: opts.density ?? 1 }, uRivulets: { value: opts.rivulets ?? 0.42 },
		uFog: { value: opts.fog ?? 0.75 }, uSpec: { value: opts.spec ?? 1 }, uGlassRefl: { value: opts.glassRefl ?? 1 },
		uBgGain: { value: 1 }, uDropGain: { value: opts.dropGain ?? 1 },
		uLightPos: { value: lights.map((l) => new THREE.Vector3(...l.pos)) },
		uLightCol: { value: lights.map((l) => new THREE.Vector3(...l.col).multiplyScalar(l.power)) },
		uRoom: { value: new THREE.Vector3(...(opts.room || [0.55, 0.36, 0.22])) },
	};
	const taps = q >= 2 ? 40 : q === 1 ? 20 : 10;
	material.onBeforeCompile = (shader) => {
		Object.assign(shader.uniforms, uniforms);
		shader.vertexShader = VERT;
		shader.fragmentShader = FRAG.replace("__TAPS__", String(taps));
	};
	material.customProgramCacheKey = () => `rain-glass-v1-${q}`;
	material.defines = { ...(material.defines || {}), RAIN_Q: q };
	if ("transmission" in material) material.transmission = 0;
	material.side = THREE.DoubleSide;
	material.transparent = true;
	material.needsUpdate = true;

	const tmp = { box: new THREE.Box3(), v: new THREE.Vector3(), n: new THREE.Vector3(), c: new THREE.Vector3(), size: new THREE.Vector2() };
	const handle = {
		material, uniforms,
		setBackground(tex, o = {}) {
			uniforms.uBg.value = tex || fallbackTexture();
			uniforms.uHasBg.value = tex ? 1 : 0;
			const img = tex && (tex.image || {});
			const sz = tex ? [img.width || 0, img.height || 0] : fallbackTexture().userData.size;
			if (sz[0]) uniforms.uBgSize.value.set(sz[0], sz[1]);
			if (o.width) uniforms.uBgSize.value.set(o.width, o.height);
			if (o.coc !== undefined) uniforms.uBgCoc.value = o.coc;
			material.depthWrite = !!tex;
			material.blending = THREE.NormalBlending;
		},
		// Derive the glass frame from the mesh: plane normal toward the viewer, U horizontal (right), V up.
		bind(mesh) {
			const geo = mesh.geometry;
			if (!geo.boundingBox) geo.computeBoundingBox();
			const localN = new THREE.Vector3();
			const na = geo.attributes.normal;
			if (na) localN.fromBufferAttribute(na, 0); else { const s = geo.boundingBox.getSize(new THREE.Vector3()); localN.set(s.x < s.y && s.x < s.z ? 1 : 0, s.y <= s.x && s.y < s.z ? 1 : 0, s.z <= s.x && s.z <= s.y ? 1 : 0); }
			const prev = mesh.onBeforeRender;
			mesh.onBeforeRender = function (renderer, scene, camera, geometry, mat, group) {
				if (prev) prev.apply(this, arguments);
				mesh.updateWorldMatrix(true, false);
				const N = tmp.n.copy(localN).transformDirection(mesh.matrixWorld);
				const center = geo.boundingBox.getCenter(tmp.c).applyMatrix4(mesh.matrixWorld);
				if (N.dot(tmp.v.copy(camera.position).sub(center)) < 0) N.negate();
				const U = uniforms.uAxisU.value, Vv = uniforms.uAxisV.value;
				if (Math.abs(N.y) < 0.95) U.set(0, 1, 0).cross(N).normalize(); else U.set(1, 0, 0);
				Vv.copy(N).cross(U).normalize();
				uniforms.uNormal.value.copy(N);
				let u0 = Infinity, u1 = -Infinity, v0 = Infinity, v1 = -Infinity;
				const bb = geo.boundingBox;
				for (let i = 0; i < 8; i++) {
					tmp.v.set(i & 1 ? bb.max.x : bb.min.x, i & 2 ? bb.max.y : bb.min.y, i & 4 ? bb.max.z : bb.min.z).applyMatrix4(mesh.matrixWorld);
					const a = tmp.v.dot(U), b = tmp.v.dot(Vv);
					u0 = Math.min(u0, a); u1 = Math.max(u1, a); v0 = Math.min(v0, b); v1 = Math.max(v1, b);
				}
				uniforms.uOrigin.value.copy(U).multiplyScalar(u0).addScaledVector(Vv, v0).addScaledVector(N, center.dot(N));
				uniforms.uPaneSize.value.set(u1 - u0, v1 - v0);
				const rt = renderer.getRenderTarget();
				if (rt) uniforms.uRes.value.set(rt.width, rt.height); else renderer.getDrawingBufferSize(uniforms.uRes.value);
				uniforms.uFovY.value = camera.isPerspectiveCamera ? THREE.MathUtils.degToRad(camera.getEffectiveFOV()) : 0.6;
				uniforms.uFarDepth.value = renderer.capabilities.reverseDepthBuffer ? 0 : 1;
				if (mat) mat.uniformsNeedUpdate = true;
			};
			return handle;
		},
		dispose() { material.onBeforeCompile = () => {}; },
	};
	handle.setBackground(opts.background || null, { coc: opts.coc });
	return handle;
}

export function createRainPane(opts = {}) {
	const { width = 1, height = 1 } = opts;
	const mat = new THREE.MeshBasicMaterial({ name: "GLASS_window_rainpane" });
	const mesh = new THREE.Mesh(new THREE.PlaneGeometry(width, height), mat);
	mesh.name = "rain_pane";
	mesh.renderOrder = 10;
	const handle = applyRain(mat, opts).bind(mesh);
	return { mesh, handle, update(dt, t) { handle.uniforms.uTime.value = t; } };
}

export async function install(root, ctx = {}) {
	const time = { value: ctx.t || 0 };
	const lights = [];
	root.traverse((o) => { if (/^light_pendant/i.test(o.name || "") && lights.length < MAX_LIGHTS) { const p = new THREE.Vector3(); o.getWorldPosition(p); lights.push({ pos: [p.x, p.y, p.z], col: [1.0, 0.62, 0.30], power: 3.0 }); } });
	const handles = [];
	let n = 0;
	root.traverse((o) => {
		if (!o.isMesh) return;
		const mats = Array.isArray(o.material) ? o.material : [o.material];
		const hit = mats.some((m) => m && /^GLASS_window/.test(m.name || ""));
		if (!hit) return;
		const swapped = mats.map((m) => {
			if (!m || !/^GLASS_window/.test(m.name || "")) return m;
			const c = m.clone(); c.name = m.name;
			handles.push(applyRain(c, { quality: ctx.quality, time, seed: n++ * 7.31, lights: lights.length ? lights : undefined, background: ctx.backgroundTexture, coc: ctx.bgCoc, panes: o.userData?.panes }));
			return c;
		});
		o.material = Array.isArray(o.material) ? swapped : swapped[0];
		handles[handles.length - 1].bind(o);
		o.renderOrder = Math.max(o.renderOrder, 10);
	});
	return {
		handles,
		uniforms: handles.map((h) => h.uniforms),
		setBackground(tex, o) { for (const h of handles) h.setBackground(tex, o); },
		update(dt, t) {
			time.value = t;
			if (ctx.backgroundTexture && handles[0] && handles[0].uniforms.uBg.value !== ctx.backgroundTexture) for (const h of handles) h.setBackground(ctx.backgroundTexture, { coc: ctx.bgCoc });
		},
		dispose() { for (const h of handles) h.dispose(); },
	};
}
export const applyMaterials = install;
