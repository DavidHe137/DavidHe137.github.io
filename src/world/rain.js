// Rain on the kitchen window glass (SPEC §12). Owner: skyline track, rain unit.
//
// Integration API
// ---------------
//   export async function install(root, ctx) -> { update(dt, t), dispose(), setBackground(tex, opts?), setWeather(w), handles, uniforms }
//       Finds every mesh whose material name starts with "GLASS_window" and turns its glass into rainy glass.
//       ctx = { THREE, scene, renderer, camera, quality, t, backgroundTexture?, bgCoc?, glassBackLod?, weather? } (SPEC §11).
//       ctx.weather (or opts.weather) is the skyline weather object (content/scene/skyline_weather.json, SPEC §21):
//       { rain: 0 dry .. 1 steady .. 3 downpour, glass?: { density, rivulets, fog, lens, spec, glassRefl } }.
//       rain drives drop density and the number of running rivulets; glass.* override any uniform directly.
//   export function weatherToGlass(weather) -> { density, rivulets, fog, ... }  (the mapping, exported for tools)
//   export function applyRain(material, { renderer, camera, quality, background, panes, seed, time, weather,
//                                         density, rivulets, fog, lens, spec, glassRefl, glassBackLod, dropCoc, lampRefl }) -> handle
//       dropCoc (px): defocus the drops in-shader, for a pipeline whose DOF ignores the glass depth (setBackground({dropCoc})).
//       lampRefl: 0 (default) | 1 = mirrored pendant openings on the pane (off: the environment provides the reflection).
//       Mutates `material` in place (onBeforeCompile replaces its shaders; works on MeshPhysical/Standard/Basic).
//       handle = { material, uniforms, setBackground(tex), bind(mesh), dispose() }. Call handle.bind(mesh) once.
//   quality: 'high' (all layers, 10 light-pinpoint taps, 40 bokeh taps) | 'medium' (6 taps, no fine mist) |
//            'low' (one cell per layer, no small-bead layer, no pinpoint gather, no per-drop lane test: cheap).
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
	#ifdef RAIN_FLAT
	gl_Position.z = gl_Position.w; // the far plane: the outer half of the frame shows through the pane
	#endif
	#include <logdepthbuf_vertex>
}`;

const FRAG = /* glsl */ `
#include <common>
#include <logdepthbuf_pars_fragment>
uniform float uTime, uSeed;
uniform vec3 uOrigin, uAxisU, uAxisV, uNormal;
uniform vec2 uPaneSize, uPaneDiv;
uniform sampler2D uBg;
uniform float uHasBg, uBgCoc, uDepthCut, uFarDepth, uDebug, uGlassBackLod, uDropCoc, uLampRefl;
uniform vec2 uBgSize, uRes;
uniform float uFovY;
uniform float uLens, uDensity, uRivulets, uFog, uSpec, uGlassRefl, uBgGain, uDropGain;
uniform vec3 uLightPos[${MAX_LIGHTS}];
uniform vec3 uLightCol[${MAX_LIGHTS}];
uniform vec3 uRoom, uBelow;
varying vec3 vWorld;
varying vec2 vP;

struct Drop { vec2 c; vec2 q; float r; float m; };

float gPx;          // metres per pixel on the glass
vec2 gWH;           // this pane's size (m)
float gSeed;
float gPaneDens;    // per-pane density variation
float gWetW;        // width (m) of the wet film under the pixel

float hash12(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
vec2 hash22(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.xx + p3.yz) * p3.zy); }
vec3 hash32(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); p3 += dot(p3, p3.yxz + 33.33); return fract((p3.xxy + p3.yzz) * p3.zyx); }
vec4 hash42(vec2 p) { vec4 p4 = fract(vec4(p.xyxy) * vec4(.1031, .1030, .0973, .1099)); p4 += dot(p4, p4.wzxy + 33.33); return fract((p4.xxyz + p4.yzzw) * p4.zywx); }
float vnoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
	return mix(mix(hash12(i), hash12(i + vec2(1, 0)), f.x), mix(hash12(i + vec2(0, 1)), hash12(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = .5, s = 0.; for (int i = 0; i < 4; i++) { s += a * vnoise(p); p = p * 2.03 + 17.1; a *= .5; } return s / .9375; }

// A drop at c with radius r; stretch = (above, below) sag; wob = outline irregularity; lobe = a merged neighbour
// (offset in units of r, radius scale) so big drops read as coalesced blobs, not circles.
void consider(inout Drop best, vec2 p, vec2 c, float r, vec2 stretch, float wob, float ph, vec3 lobe) {
	if (r <= 0.) return;
	vec2 d = p - c;
	float blurR = uDropCoc * .5 * gPx;                 // optional self-defocus (pipelines whose DOF can't see the glass)
	if (abs(d.x) > r * 2.2 + blurR || abs(d.y) > r * 2.4 + blurR) return;
	float sy = mix(stretch.y, stretch.x, smoothstep(-r * .4, r * .4, d.y));   // smooth sag (a hard switch made notched 'hearts')
	vec2 q = vec2(d.x, d.y / sy) / r;
	float l = length(q);
	if (lobe.z > 0.) {
		vec2 q2 = (q - lobe.xy) / lobe.z;
		float l2 = length(q2);
		float k = .35;                                      // smooth union of the two contact lines
		float hh = clamp(.5 + .5 * (l2 - l) / k, 0., 1.);
		float lu = mix(l2, l, hh) - k * hh * (1. - hh);
		q = mix(q2, q, hh);
		l = max(lu, 0.);
	}
	if (l > 1.3 + blurR / r) return;
	float th = atan(q.y, q.x);
	l *= 1. + wob * (sin(th * 2. + ph * 6.2831) * .55 + sin(th * 3. + ph * 17.) * .4 + sin(th * 5. + ph * 41.) * .2);
	float aa = (gPx + blurR) / r;
	float m = 1. - smoothstep(1. - aa, 1. + aa * .5, l);
	m *= r * r / ((r + blurR * .6) * (r + blurR * .6));   // a defocused drop spreads its contrast
	m *= smoothstep(1., 1.8, r / gPx);           // drops under ~1 px fade into the haze term instead
	if (m > best.m) { best.c = c; best.q = q * (l / max(length(q), 1e-4)); best.r = r; best.m = m; }
}

float stopGo(float u, float n) { return u - sin(6.2831853 * n * u) / (6.2831853 * n) * .95; }

// Rivulet channel: water follows the same wet path every time, so the wiggle is fixed per column.
float pathX(float y, vec4 s, float colW) {
	float n = vnoise(vec2(y * 16., s.x * 91.)) + .45 * vnoise(vec2(y * 48., s.y * 37.));
	float n3 = vnoise(vec2(y * 5., s.z * 13.));
	return colW * (.5 + .44 * ((n * .7 + n3 * 1.) / 1.7 - .5) * 1.4);
}

// full: also draw the head and the trail beads (false = only the clearing mask, used at static-drop centres).
void rivulets(inout Drop best, vec2 p, float colW, float lseed, bool full, inout float clear, inout vec2 wet) {
	float cx = p.x / colW;
	float id = floor(cx);
	vec4 s = hash42(vec2(id + 0.37, lseed));
	if (s.x > uRivulets) return;
	float P = mix(30., 75., s.y);
	float cyc = uTime / P + s.z * 9.;
	float k = floor(cyc), u = fract(cyc);
	vec4 h = hash42(vec2(id * 1.7 + k * .618, lseed + k * 1.31));
	float H = gWH.y;
	float y0 = H * mix(.35, .95, h.x);
	float L = y0 * mix(.35, 1.1, h.y);
	float runFrac = mix(.35, .75, h.z);
	float ur = clamp(u / runFrac, 0., 1.);
	float dist = L * stopGo(ur * ur * (3. - 2. * ur) * .35 + ur * .65, floor(mix(2., 5.99, h.w)));
	float yh = y0 - dist;
	float R = mix(.0036, .0062, fract(h.x * 7.3 + h.w * 3.1));
	float life = 1. - smoothstep(.94, 1., u);
	float x0 = id * colW;
	vec4 ps = hash42(vec2(id, lseed + 5.));
	if (p.y < yh - R * 2. || p.y > y0 + R) return;
	if (full) {
		float rh = R * life * mix(.8, 1., ur);
		consider(best, p, vec2(x0 + pathX(yh, ps, colW), yh), rh, vec2(1.25, .92), .04, h.w, vec3(0., .85, .62));
		// what is left where it started: a smaller drop at the top of the trail
		if (ur > .05) consider(best, p, vec2(x0 + pathX(y0, ps, colW), y0 + R * .3), R * .62 * life, vec2(.85, 1.1), .06, h.y, vec3(0.));
	}
	if (p.y > yh) {
		float dx = p.x - x0 - pathX(p.y, ps, colW);
		float age = (p.y - yh) * runFrac * P / max(L, 1e-3) + max(u - runFrac, 0.) * P;
		float fresh = exp(-age / 25.);
		float band = 1. - smoothstep(R * 1.6, R * 3.4, abs(dx));
		clear = max(clear, band * (1. - smoothstep(40., 200., age)) * life);
		if (!full) return;
		float w = R * mix(.55, 1., fresh) * life * (.3 + 1.4 * vnoise(vec2(p.y * 18., id)));
		w *= 1. - .55 * smoothstep(y0 - R * 4., y0, p.y);
		dx += R * .25 * (vnoise(vec2(p.y * 140., id + 9.)) - .5);
		float film = 1. - smoothstep(w * .75, w, abs(dx));
		film *= smoothstep(-.05, .1, mix(.15, 1.2, fresh) - vnoise(vec2(p.y * 38., id * 1.3 + k)));   // old film breaks up
		float wa = film * mix(.6, 1., fresh);
		if (wa > wet.x) { wet = vec2(wa, dx / max(w, 1e-5)); gWetW = w; }
		// beads left behind along the trail (fixed in glass space)
		float seg = R * 2.3;
		float j = floor(p.y / seg);
		vec3 hb = hash32(vec2(id * 3.1 + j * .173, k + lseed));
		float by = (j + .5 + (hb.y - .5) * .45) * seg;
		if (hb.x < .92 && by > yh + R * 1.8 && by < y0) {
			float bage = (by - yh) * runFrac * P / max(L, 1e-3) + max(u - runFrac, 0.) * P;
			float br = R * mix(.3, .7, hb.z * hb.z) * mix(.65, 1., exp(-bage / 80.)) * life;
			consider(best, p, vec2(x0 + pathX(by, ps, colW) + (hb.y - .5) * R * 1.7, by), br, vec2(.9, 1.12), .06, hb.z, vec3(0.));
		}
	}
}

float clearAt(vec2 c) {
	Drop dummy; dummy.m = 2.; float cl = 0.; vec2 wt = vec2(0.);
	rivulets(dummy, c, .034, gSeed + 1., false, cl, wt);
	rivulets(dummy, c, .052, gSeed + 2., false, cl, wt);
	return cl;
}

// Big drops (rare, heavy, often merged blobs). Their cell layout is shared so smaller drops can avoid them.
const float BIG = .026;
// p, reach: the caller only uses a drop with length(p - centre) <= r * reach, so farther ones are returned dead early
// minR: drops this small are returned dead (consider() fades drops under 1 px to nothing: bigBeads passes gPx)
vec4 bigDrop(vec2 id, vec2 p, float reach, float minR, out vec3 lobe, out float ph) {     // -> (centre, radius, alive)
	vec2 h0 = hash22(id + gSeed * 1.7);
	float period = 380.;
	float cyc = uTime / period + h0.x * 7.;
	float k = floor(cyc), u = fract(cyc);
	vec4 h = hash42(id + k * vec2(5.13, 2.71) + gSeed);
	vec2 c = (id + .5 + (h.zw - .5) * .38) * BIG;
	ph = h0.y; lobe = vec3(0.);
	if (h.x > .62 * uDensity * gPaneDens * 1.7 * 1.15) return vec4(c, 0., 0.);   // exact: dead whatever the cluster
	float r = mix(.0026, .0062, pow(h.y, 1.6));
	r *= smoothstep(0., .12, u * period) * (1. - step(.985, u));
	if (r <= minR || length(p - c) > r * reach) return vec4(c, r, 0.);                              // exact: out of the caller's reach
	float cluster = smoothstep(.28, .72, vnoise(c * 2.6 + gSeed) * .6 + vnoise(c * 9. + gSeed) * .4);
	float alive = step(h.x, .62 * uDensity * gPaneDens * mix(.15, 1.7, cluster) * mix(1.15, .85, clamp(c.y / gWH.y, 0., 1.)));
	vec4 h2 = hash42(id * 1.31 + k + gSeed);
	float a = h2.x * 6.2831;
	lobe = h2.y < .55 ? vec3(vec2(cos(a), sin(a) * .7 - .25) * mix(.55, .85, h2.z), mix(.5, .8, h2.w)) : vec3(0.);
	ph = h0.y;
	return vec4(c, r, alive);
}

void bigBeads(inout Drop best, vec2 p) {
	if (.0062 <= gPx) return;   // exact: every big drop is under 1 px (consider() would give it m = 0)
	vec2 g = p / BIG;
	vec2 base = floor(g - .5);
	for (int j = 0; j < 4; j++) {
		vec2 id = base + vec2(float(j & 1), float(j >> 1));
		vec3 lobe; float ph;
		vec4 b = bigDrop(id, p, 2.4, gPx, lobe, ph);
		if (b.w < .5 || length(p - b.xy) > b.z * 2.4) continue;
		vec2 eb = min(b.xy, gWH - b.xy);
		if (min(eb.x, eb.y) < b.z * 1.6) continue;
#if RAIN_Q > 0
		if (hash12(id + 3.3) < clearAt(b.xy) * 1.05) continue;
#endif
		consider(best, p, b.xy, b.z, vec2(.9, 1.2), .05, ph, lobe);
	}
}
bool nearBig(vec2 c) {
	vec3 lobe; float ph;
	vec4 b = bigDrop(floor(c / BIG), c, 1.9, 0., lobe, ph);
	return b.w > .5 && length(c - b.xy) < b.z * 1.9;
}

// Beaded drops: one per cell, born by an impact, living for a while, wiped by passing rivulets.
void beads(inout Drop best, vec2 p, float cell, float rMin, float rMax, float dens, float period, float lseed, bool useClear, float clearPx) {
	// r below is at most mix(rMin, rMax, pow(h.y, 1.8)) * 1.1 * 1.25; consider() ignores drops under 1 px and, for a
	// bead (sag .94..1.12, no lobe), pixels farther than 1.3 * 1.12 * r + 1.12 * blur. Both bounds are exact.
	if (rMax * 1.375 <= gPx) return;
	float blurR = uDropCoc * .5 * gPx;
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
		float rUb = mix(rMin, rMax, pow(h.y, 1.8)) * 1.375;
		if (rUb <= gPx || length(p - c) > rUb * 1.456 + blurR * 1.12) continue;
		if (h.x > dens * uDensity * gPaneDens * 2.) continue;   // exact: the test below can only be stricter
		float cluster = smoothstep(.28, .72, vnoise(c * 2.6 + gSeed) * .6 + vnoise(c * 9. - lseed) * .4);
		if (h.x > dens * uDensity * gPaneDens * mix(.0, 2., cluster) * mix(.65, 1., smoothstep(.1, .5, c.y / gWH.y))) continue;
		float r = mix(rMin, rMax, pow(h.y, 3. - cluster * 1.2)) * mix(1.1, .92, clamp(c.y / gWH.y, 0., 1.));
		vec2 e = min(c, gWH - c);
		if (min(e.x, e.y) < r * 1.2) continue;     // keep off the frame
#if RAIN_Q == 0
		float cl = clearPx;                        // low: rivulets clear drops only where the pixel itself is in a lane
#else
		float cl = useClear ? clearAt(c) : clearPx;
#endif
		if (h0.y < cl * 1.05) continue;
		if (useClear && nearBig(c)) continue;      // big drops have swallowed their neighbours
		float born = u * period;
		r *= smoothstep(0., .12, born) * (1. - step(.985, u));
		r *= 1. + .25 * exp(-born * 6.);                     // impact: flattens out, then settles
		consider(best, p, c, r, vec2(.94, 1.12), .015 + .035 * smoothstep(.0012, .004, r), h0.y, vec3(0.));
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
	vec2 e0 = min(p, gWH - p);
	if (p.y > .116 && min(e0.x, e0.y) > .181) return 0.;   // exact: no term reaches the interior (skips 8 noise lookups)
	float n = fbm(p * vec2(3.5, 5.) + vec2(uTime * .002, uTime * .003));
	float n2 = fbm(p * 11. + 3.1);
	float bottom = clamp((.035 + .06 * n + .02 * n2 - p.y) / .07, 0., 1.);
	vec2 e = min(p, gWH - p);
	float corner = clamp(length(max(vec2(.11 + .07 * n) - e, vec2(0.))) / (.14 + .07 * n), 0., 1.);
	float side = smoothstep(.02 + .025 * n, 0., min(e.x, e.y));
	float f = max(max(bottom * bottom * (3. - 2. * bottom), corner * corner), side * .2);
	return clamp(f * (.8 + .4 * n2), 0., 1.) * uFog;
}

void main() {
	#include <logdepthbuf_fragment>
	vec2 cellSz = uPaneSize / uPaneDiv;
	vec2 pc = clamp(floor(vP / cellSz), vec2(0.), uPaneDiv - 1.);
	vec2 p = vP - pc * cellSz;
	gWH = cellSz;
	gSeed = uSeed + dot(pc, vec2(3.17, 7.31));
	gPaneDens = mix(.7, 1.3, hash12(vec2(gSeed, 4.7)));
	vec2 dpx = dFdx(vP), dpy = dFdy(vP);
	gPx = max(max(length(dpx), length(dpy)), 1e-6);
	mat2 Mpm = mat2(dpx, dpy);
	float det = Mpm[0][0] * Mpm[1][1] - Mpm[1][0] * Mpm[0][1];
	mat2 Jmp = abs(det) > 1e-14 ? inverse(Mpm) : mat2(1. / gPx);

	Drop best; best.c = vec2(0.); best.q = vec2(0.); best.r = 1.; best.m = 0.;
	float clear = 0.; vec2 wet = vec2(0.); gWetW = 0.;
	rivulets(best, p, .034, gSeed + 1., true, clear, wet);
	rivulets(best, p, .052, gSeed + 2., true, clear, wet);
	bigBeads(best, p);
	beads(best, p, .0105, .0008, .0036, .3, 260., gSeed + 3., true, clear);
#if RAIN_Q > 0
	beads(best, p, .0058, .00035, .0016, .4, 180., gSeed + 4., true, clear);
#endif
#if RAIN_Q > 1
	if (gPx < .0009) beads(best, p, .0027, .00015, .00065, .25, 140., gSeed + 5., false, clear);
	if (gPx < .00035) { float fm = fogMask(p); beads(best, p, .0011, .00006, .00024, .3 + .6 * fm, 90., gSeed + 6., false, clear); }
#endif
	// water collected along the bottom rail: a thin horizontal lens (meniscus)
	float wl = .0016 + .0016 * vnoise(vec2(p.x * 35., gSeed)) + .001 * vnoise(vec2(p.x * 140., gSeed + 4.));
	if (p.y < wl * 1.2) {
		float qy = (p.y - wl * .5) / (wl * .5);
		float m = (1. - smoothstep(1. - gPx / wl * 2., 1., abs(qy))) * .95;
		if (m > best.m) { best.c = vec2(p.x, wl * .5); best.q = vec2(0., qy); best.r = wl * .5; best.m = m; }
	}
	// sub-pixel droplets: an area-weighted haze that softens and dims what is behind
	float haze = .005 + (1. - smoothstep(1., 1.8, .0009 / gPx)) * .06 + (1. - smoothstep(1., 1.8, .00035 / gPx)) * .06 + (1. - smoothstep(1., 1.8, .002 / gPx)) * .05;
	haze = clamp(haze * (1. - clear * .85) * uDensity, 0., .35);

	vec2 frag = gl_FragCoord.xy;
	vec2 uv = frag / uRes;
	float lodBase = log2(max(uBgSize.y / uRes.y, 1e-3));
	float pixPerRad = uRes.y / (2. * tan(uFovY * .5));
	vec3 V = normalize(cameraPosition - vWorld);

	vec3 back = bgDof(uv, uBgCoc, lodBase);
	// pixels that will carry the glass depth (drops, rivulet film) are not defocused by the engine's DOF as
	// background, so the background showing around/through them must arrive pre-blurred (uGlassBackLod ~ log2 CoC)
	float rPix = best.r / gPx;
	bool atGlass = uDepthCut > .5 && ((best.m > .5 && rPix > 1.6) || (wet.x > .4 && uDropCoc < 2.));
	if (atGlass) back = bgLod(uv, clamp(lodBase + uGlassBackLod, 0., 9.));
	vec3 hazeCol = bgLod(uv, clamp(lodBase + 3. + .5 * log2(max(uBgCoc, 1.)), 0., 9.));
	vec3 col = mix(back, hazeCol * .95, haze);
	// rain-washed glass: faint vertical smears of water film soften the view in streaks
	float smear = smoothstep(.55, .85, vnoise(vec2(p.x * 45., p.y * 3.5 + gSeed))) * smoothstep(.3, .7, vnoise(vec2(p.x * 9., p.y * 1.3 - gSeed)));
	col = mix(col, bgLod(uv + vec2(0., 2.) / uRes, clamp(lodBase + (atGlass ? uGlassBackLod : 2.), 0., 9.)) * 1.03, smear * .2 * min(uDensity, 1.));

	// wet film of a trail: a long, shallow cylindrical lens. Its middle shows the background (blurred like the
	// rest by the engine's DOF); its two edges are dark menisci and a lamp glint runs along it as a thin line.
	float filmMark = 0.;
	if (wet.x > .001) {
		float sl = wet.y, as = abs(sl);
		float edge = smoothstep(.5, .85, as) * (1. - smoothstep(.92, 1.02, as));
		vec3 Nf = normalize(uNormal * sqrt(max(1. - .55 * sl * sl, .05)) + uAxisU * sl * .74);
		float g = 0.; vec3 gl = vec3(0.);
		for (int i = 0; i < ${MAX_LIGHTS}; i++) {
			vec3 Ld = uLightPos[i] - vWorld; float d2 = dot(Ld, Ld); vec3 L = Ld * inversesqrt(d2);
			float nh = max(dot(Nf, normalize(L + V)), 0.);
			float gi = smoothstep(.9965, .9993, nh) * smoothstep(.6, .82, vnoise(vec2(p.y * 60., sl > 0. ? 1. : 2.)));
			gl += uLightCol[i] * gi * .3 / max(d2, .3); g = max(g, gi);
		}
		vec3 bgB = bgLod(uv, clamp(lodBase + 3.5, 0., 9.));
		// inside: a horizontally flipped, magnified, defocused strip of the background (it is a lens)
		vec2 dirPix = Jmp * vec2(1., 0.); dirPix = dot(dirPix, dirPix) > 1e-12 ? normalize(dirPix) : vec2(1., 0.); // normalize(0) is NaN on some GPUs
		vec3 inner = bgLod(uv - dirPix * sl * max(gWetW / gPx, 1.) * .8 / uRes, clamp(lodBase + 5., 0., 9.)) * 1.18 + uRoom * .02;
		float fsoft = 1. / (1. + uDropCoc * .25);              // defocused film: edges and glint spread out
		col = mix(col, inner, smoothstep(.0, .4, wet.x) * (1. - edge) * mix(.3, 1., fsoft));
		col = mix(col, bgB * .45 + uRoom * .01, edge * wet.x * .45 * smoothstep(3., 10., gWetW / gPx) * fsoft);
		col += gl * wet.x * uSpec * fsoft;
		filmMark = wet.x;
	}

	if (best.m > .001) {
		float lq = min(length(best.q), .999);
		float theta = asin(lq * .94);                          // sessile cap, contact angle ~ 70 deg
		float dev = .34 * theta * 1.6 * uLens;                 // (n - 1) * surface tilt, both faces
		vec2 dirPix = Jmp * best.q;
		dirPix = dot(dirPix, dirPix) > 1e-12 ? normalize(dirPix) : vec2(0.);
		// convex lens: sees the opposite side -> flipped image. Tiny drops keep their deviation small: their wide view
		// would pick up the lit interior below the window from the frame copy (orange dot grids at wide framings).
		vec2 uvS = uv - dirPix * dev * pixPerRad * mix(.15, 1., smoothstep(2.5, 8., rPix)) / uRes;
		float field = .5 * pixPerRad * uLens;
		float lod = clamp(log2(max(field / max(rPix, .5), 1.)) + lodBase + mix(-.2, -1.9, smoothstep(3., 25., rPix)) + log2(1. + uDropCoc / max(rPix, 1.)), 0., 7.);
		vec3 refr = bgLod(uvS, lod);
		// the upper half of a drop looks down past the sill at the wet street, which the frame copy cannot see:
		// fill it with the street glow instead of the dark interior below the window
		float down = smoothstep(.05, .7, best.q.y) * smoothstep(.08, .35, dev) * smoothstep(2.5, 7., rPix);   // tiny drops: no warm fill (it made orange dot grids)
		// inverted street lamps: a few hot specks in that lower view
		vec2 sp = best.q * 3.2 + hash22(best.c * 517.) * 9.;
		float speck = smoothstep(.16, .04, length(fract(sp) - .5)) * step(.72, hash12(floor(sp) + best.c * 37.));
		refr = mix(refr, uBelow * (.5 + .8 * hash12(best.c * 911.)) + refr * .3 + vec3(1., .7, .4) * speck * .5, down * .85);
		vec3 dropCol = refr * vec3(.96, .98, 1.) * 1.08 * uDropGain * mix(1.35, 1., smoothstep(3., 12., rPix));
		// point lights in the drop's (inverted) field of view, drawn as crisp pinpoints: a mip-averaged lens would
		// smear them to grey. Taps are fixed per drop (from its centre's screen position), rotated per drop.
		if (rPix > 3.) {   // (every tap below is scaled by smoothstep(3., 8., rPix): zero under 3 px)
			vec2 uvC = uv - (Jmp * (p - best.c)) / uRes;
			vec3 avgF = bgLod(uvC, 6.5);
			float la = dot(avgF, vec3(.3, .6, .1));
			float rot = hash12(best.c * 313.) * 6.2831;
			float pr = mix(.16, .08, smoothstep(4., 30., rPix));
			for (int i = 0; i < __PTAPS__; i++) {
				float fi = float(i) + .5;
				float rr = sqrt(fi / float(__PTAPS__)) * .82, a = fi * 2.39996 + rot;
				vec2 qi = vec2(cos(a), sin(a)) * rr;
				float dql = length(best.q - qi);
				if (dql >= pr) continue;   // exact: dotm below is 0 past pr (most taps: skips their fetch)
				vec2 dq = Jmp * qi; dq = dot(dq, dq) > 1e-12 ? normalize(dq) : vec2(0.);
				float devi = .34 * asin(rr * .94) * 1.6 * uLens;
				vec3 si = bgLod(uvC - dq * devi * pixPerRad / uRes, clamp(lodBase + 3.5, 0., 6.));   // a light's energy, gathered
				float ex = max(dot(si, vec3(.3, .6, .1)) - la * 1.05 - .003, 0.);
				float dotm = smoothstep(pr, pr * .3, dql);
				dropCol += si / max(dot(si, vec3(.3, .6, .1)), 1e-3) * min(ex * 40., 3.) * mix(1., .45, step(0., qi.y)) * dotm * smoothstep(3., 8., rPix) / (1. + uDropCoc * .15);   // ...re-concentrated into a pinpoint
			}
		}
		// refracting rim: grazing rays see the dark room/frame, a dark ring (wider on the shadowed underside)
		float rimIn = mix(.72, .92, smoothstep(-.7, .4, best.q.y));      // dark refracting edge: widest at the bottom
		float rim = smoothstep(rimIn, .99, lq) * mix(.55, .85, smoothstep(2.5, 9., rPix));
		dropCol = mix(dropCol, dropCol * .15 + uRoom * .025 * smoothstep(3., 8., rPix), rim);
		vec3 tang = (uAxisU * best.q.x + uAxisV * best.q.y) * .94;
		vec3 N3 = normalize(uNormal * sqrt(max(1. - dot(tang, tang), .01)) + tang);
		float fres = .02 + .98 * pow(1. - max(dot(N3, V), 0.), 5.);
		vec3 spec = vec3(0.);
		for (int i = 0; i < ${MAX_LIGHTS}; i++) {
			vec3 Ld = uLightPos[i] - vWorld; float d2 = dot(Ld, Ld); vec3 L = Ld * inversesqrt(d2);
			float nh = max(dot(N3, normalize(L + V)), 0.);
			spec += uLightCol[i] * smoothstep(.9992, .9998, nh) * .6 / max(d2, .3);
		}
		// the lamp's own small hot reflection near the top, and its light focused into a soft crescent below
		vec3 L0 = normalize(uLightPos[0] - vWorld);
		vec2 lp = vec2(dot(L0, uAxisU), dot(L0, uAxisV));
		lp = dot(lp, lp) > 1e-6 ? normalize(lp) : vec2(0., 1.);
		float hr = hash12(best.c * 1731.);
		float hs = mix(.13, .08, smoothstep(3., 25., rPix));
		float hot = smoothstep(hs, hs * .3, length(best.q - lp * mix(.4, .58, hr) - vec2(hr - .5, 0.) * .2));
		float cres = smoothstep(.2, .8, dot(best.q, -lp)) * smoothstep(.95, .72, lq);
		vec3 lampC = uLightCol[0] / max(dot(uLightPos[0] - vWorld, uLightPos[0] - vWorld), .3);
		dropCol += refr * .35 * smoothstep(.25, .85, -best.q.y) * smoothstep(.97, .7, lq) * smoothstep(2.5, 7., rPix);   // the bright sky, flipped to the bottom
		dropCol += lampC * (hot * mix(.18, .3, smoothstep(3., 14., rPix)) * smoothstep(2.5, 6., rPix) / (1. + uDropCoc * .15) * mix(step(.55, hr), 1., smoothstep(4., 12., rPix)) * (.4 + .6 * hr) + cres * .09) * uSpec;
		dropCol += spec * uSpec * mix(.2, 1., smoothstep(2., 12., rPix)) * smoothstep(2.5, 6., rPix) + uRoom * fres * .1 * smoothstep(3., 8., rPix);
		col = mix(col, dropCol, best.m);
	}

	// flat-glass reflection of the lamps (soft, 4 %) and a faint room sheen
	vec3 Rv = reflect(-V, uNormal);
	vec3 refl = uRoom * mix(.006, .02, smoothstep(.2, 1., p.y / gWH.y)) * (.8 + .4 * vnoise(p * 3.));
	for (int i = 0; i < ${MAX_LIGHTS}; i++) {
		// the lamp mirrored in the pane: a small, warm, slightly stretched shade opening (bright below, shade above),
		// only noticeable against dark parts of the view
		vec3 L = normalize(uLightPos[i] - vWorld);
		vec3 dl = Rv - L;
		vec2 e = vec2(dot(dl, uAxisU), dot(dl, uAxisV)) / .032;
		e.y *= .55;                                             // glass ripple stretches it vertically
		float disc = smoothstep(1., .55, length(e)) * mix(1., .25, smoothstep(-.2, .5, e.y));
		refl += uLightCol[i] * disc * .005 * uLampRefl;
	}
	col += refl * uGlassRefl * mix(1., .1, smoothstep(.01, .08, dot(back, vec3(.3, .6, .1))));

	// condensation on the inside: milky, lifts and blurs what is behind, catches the warm interior light;
	// thinner where water has run down the outside (the cold film), and beside the bigger drops.
	float fog = fogMask(p) * (1. - clear * .75) * (1. - .85 * best.m);
	if (fog > .001) {
		vec3 fogCol = bgLod(uv, clamp(lodBase + 5.5, 0., 9.)) * .9 + uRoom * .09 + vec3(.016, .018, .022);
		for (int i = 0; i < ${MAX_LIGHTS}; i++) {
			vec3 Ld = uLightPos[i] - vWorld; float d2 = dot(Ld, Ld);
			fogCol += uLightCol[i] * .004 / max(d2, .3);
		}
		// up close the fog resolves into micro-droplets
		float fd = smoothstep(.0009, .0003, gPx);
		float mic = mix(1., .55 + .9 * smoothstep(.45, .8, vnoise(p * 2600.)) * vnoise(p * 900. + 3.), fd);
		col = mix(col, fogCol * mix(1., 1.15, fd), clamp(fog * .9 * mic, 0., 1.));
	}

	float a = 1.;
	if (uHasBg < .5) a = clamp(best.m * .92 + fog * .85 + haze * .6 + wet.x * .35 + dot(refl, vec3(.3)) , 0., 1.);
	// glints can exceed half-float range (65504 -> Inf in the HDR target, which the post NaN guard used to turn black)
	// a NaN anywhere above falls back to the plain (engine-sanitised) background, never to black (§24d)
	col = (any(isnan(col)) ? bgLod(uv, max(lodBase, 0.)) : min(max(col, vec3(0.)), vec3(2000.)));
	gl_FragColor = vec4(col, (isnan(a) ? 0. : clamp(a, 0., 1.)));
	if (uDebug > .5) gl_FragColor = vec4(wet.x, clear, best.m, 1.);
	// depth: the glass's own depth only under drops and fresh film, so the engine's DOF blurs the city behind
	// the clear glass as far away, and the drops as being on the glass.
	#ifndef RAIN_FLAT
	float zGlass = gl_FragCoord.z;
	#ifdef USE_LOGDEPTHBUF
	zGlass = gl_FragDepth;
	#endif
	gl_FragDepth = (uDepthCut < .5 || atGlass) ? zGlass : uFarDepth;
	#endif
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

// Weather as data (SPEC §21): rain 1 = the tuned look; 0 leaves a few old beads and no runners; 3 = downpour.
export const GLASS_DEFAULTS = { density: 1, rivulets: 0.24, fog: 1, lens: 0.8, spec: 1, glassRefl: 1 };
export function weatherToGlass(weather = {}) {
	const rain = weather.rain ?? 1;
	const g = {
		density: Math.min(0.25 + 0.75 * rain, 1.9),
		rivulets: GLASS_DEFAULTS.rivulets * Math.min(rain, 3),
	};
	return { ...GLASS_DEFAULTS, ...g, ...(weather.glass || {}) };
}

export function applyRain(material, opts = {}) {
	opts = { ...weatherToGlass(opts.weather), ...Object.fromEntries(Object.entries(opts).filter(([, v]) => v !== undefined)) };
	const quality = opts.quality || "high";
	const q = QN[quality] ?? 2;
	const lights = (opts.lights || DEFAULT_LIGHTS).slice(0, MAX_LIGHTS);
	while (lights.length < MAX_LIGHTS) lights.push(DEFAULT_LIGHTS[2]);
	const uniforms = {
		uTime: opts.time || { value: 0 },
		uSeed: { value: opts.seed ?? 0 },
		uOrigin: { value: new THREE.Vector3() }, uAxisU: { value: new THREE.Vector3(1, 0, 0) }, uAxisV: { value: new THREE.Vector3(0, 1, 0) }, uNormal: { value: new THREE.Vector3(0, 0, 1) },
		uPaneSize: { value: new THREE.Vector2(1, 1) }, uPaneDiv: { value: new THREE.Vector2(...(opts.panes || [1, 1])) },
		uBg: { value: null }, uHasBg: { value: 0 }, uBgCoc: { value: opts.coc ?? 0 }, uDepthCut: { value: opts.depthCut ?? 1 }, uDebug: { value: opts.debug ?? 0 }, uGlassBackLod: { value: opts.glassBackLod ?? 4.5 }, uDropCoc: { value: opts.dropCoc ?? 0 }, uLampRefl: { value: opts.lampRefl ?? 0 }, uFarDepth: { value: 1 }, uBgSize: { value: new THREE.Vector2(1024, 512) },
		uRes: { value: new THREE.Vector2(1600, 1000) }, uFovY: { value: 0.6 },
		uLens: { value: opts.lens ?? 0.8 }, uDensity: { value: opts.density ?? 1 }, uRivulets: { value: opts.rivulets ?? 0.24 },
		uFog: { value: opts.fog ?? 1 }, uSpec: { value: opts.spec ?? 1 }, uGlassRefl: { value: opts.glassRefl ?? 1 },
		uBgGain: { value: 1 }, uDropGain: { value: opts.dropGain ?? 1 },
		uLightPos: { value: lights.map((l) => new THREE.Vector3(...l.pos)) },
		uLightCol: { value: lights.map((l) => new THREE.Vector3(...l.col).multiplyScalar(l.power)) },
		uRoom: { value: new THREE.Vector3(...(opts.room || [0.55, 0.36, 0.22])) },
		uBelow: { value: new THREE.Vector3(...(opts.below || [0.04, 0.03, 0.022])) },   // street glow below the window (linear HDR)
	};
	const taps = q >= 2 ? 40 : q === 1 ? 20 : 10;
	const ptaps = q >= 2 ? 10 : q === 1 ? 6 : 0;   // low: no light-pinpoint gather
	material.onBeforeCompile = (shader) => {
		Object.assign(shader.uniforms, uniforms);
		shader.vertexShader = VERT;
		shader.fragmentShader = FRAG.replace("__TAPS__", String(taps)).replace(/__PTAPS__/g, String(ptaps));
	};
	material.customProgramCacheKey = () => `rain-glass-v1-${q}${opts.flat ? "-flat" : ""}`;
	material.defines = { ...(material.defines || {}), RAIN_Q: q };
	// flat: nothing reads the depth of the picture (no DOF), so the pane lies at the far plane, drops and all. A shader that
	// writes its depth has to run behind the rats and the frame too, and both sides of the pane (a thin box) were drawn
	if (opts.flat) material.defines.RAIN_FLAT = 1;
	if ("transmission" in material) material.transmission = 0;
	material.side = opts.flat ? THREE.FrontSide : THREE.DoubleSide;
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
			if (o.glassBackLod !== undefined) uniforms.uGlassBackLod.value = o.glassBackLod;
			if (o.dropCoc !== undefined) uniforms.uDropCoc.value = o.dropCoc;
			material.depthWrite = true;   // gl_FragDepth: glass depth under drops, far plane elsewhere (LessEqual passes at the cleared far plane)
			material.blending = THREE.NormalBlending;
		},
		// Derive the glass frame from the mesh: plane normal toward the viewer, U horizontal (right), V up.
		bind(mesh) {
			const geo = mesh.geometry;
			if (!geo.boundingBox) geo.computeBoundingBox();
			const localN = new THREE.Vector3();
			const na = geo.attributes.normal;
			// Plane normal = the bbox's thinnest axis when the glass is a slab (a thick pane's vertex 0 can sit on an edge face,
			// which turned the 6 mm thickness into the pane width: sub-pixel drops and edge fog over the whole pane).
			// Fall back to the first vertex normal only for a mesh that is not clearly flat (e.g. tilted in its local frame).
			const s = geo.boundingBox.getSize(new THREE.Vector3());
			const dims = [s.x, s.y, s.z], k = dims.indexOf(Math.min(...dims)), rest = dims.filter((_, i) => i !== k);
			if (dims[k] < 0.2 * Math.min(...rest) || !na) localN.set(k === 0 ? 1 : 0, k === 1 ? 1 : 0, k === 2 ? 1 : 0);
			else localN.fromBufferAttribute(na, 0);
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
		setWeather(w) {
			const g = weatherToGlass(w);
			uniforms.uDensity.value = g.density; uniforms.uRivulets.value = g.rivulets; uniforms.uFog.value = g.fog;
			uniforms.uLens.value = g.lens; uniforms.uSpec.value = g.spec; uniforms.uGlassRefl.value = g.glassRefl;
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
			handles.push(applyRain(c, { quality: ctx.quality, time, seed: n++ * 7.31, lights: lights.length ? lights : undefined, background: ctx.backgroundTexture, coc: ctx.bgCoc, glassBackLod: ctx.glassBackLod, panes: o.userData?.panes, weather: ctx.weather, flat: ctx.lean }));
			return c;
		});
		o.material = Array.isArray(o.material) ? swapped : swapped[0];
		handles[handles.length - 1].bind(o);
		o.renderOrder ||= 1.5;
	});
	return {
		handles,
		uniforms: handles.map((h) => h.uniforms),
		setBackground(tex, o) { for (const h of handles) h.setBackground(tex, o); },
		setWeather(w) { for (const h of handles) h.setWeather(w); },
		update(dt, t) {
			time.value = t;
			if (ctx.backgroundTexture && handles[0] && handles[0].uniforms.uBg.value !== ctx.backgroundTexture) for (const h of handles) h.setBackground(ctx.backgroundTexture, { coc: ctx.bgCoc });
		},
		dispose() { for (const h of handles) h.dispose(); },
	};
}
export const applyMaterials = install;
