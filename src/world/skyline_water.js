// Sky dome, clouds and the river surface (owner: skyline water/sky unit).
import { COMMON, REMAP } from "./skyline_common.js";

export const SKY_VS = /* glsl */ `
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

export const SKY_FS = (q) => /* glsl */ `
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
	float el = d.y;
	vec3 col = el > 0.0 ? deckColor(d) : skyColor(d);
	if (el > 0.0) {
		// low, lumpy stratus deck lit from below (deckLump, shared with hazeColor so fogged tower tops match it)
		float n; vec2 w;
		float bright = deckLump(d, n, w);              // already in deckColor; recomputed here for its n, w
		float dist; vec2 p = deckHit(d, dist);
		float fade = exp(-dist / 4500.0) * W_COVER;
		float fine = fbm((p - deckWind() * 1.3) / 160.0 + w);
		// scud: darker ragged fragments hanging below the deck, silhouetted against the lit base
		float scud = smoothstep(0.62, 0.78, fbm((p - deckWind() * 1.8) / 260.0 + 11.0)) * (1.0 - smoothstep(0.05, 0.4, el));
		col *= mix(1.0, mix(0.94, 1.06, fine) * (1.0 - 0.15 * scud), fade);
	}
	gl_FragColor = vec4(finish(col), 1.0);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;

export const WATER_VS = /* glsl */ `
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

export const WATER_FS = (q) => /* glsl */ `
${COMMON}
uniform sampler2D tRefl;
uniform mat4 uReflMat;
uniform float uHasRefl;
#define REFL_GAIN 1.6
varying vec3 vRP;
#include <common>
#include <logdepthbuf_pars_fragment>
// rain impacts: one drop per cell at a random time each period; returns the radial slope of the expanding ring (xz)
vec2 rings(vec2 p, float t, float cell) {
	vec2 g = floor(p / cell);
	vec2 acc = vec2(0.0);
	for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
		vec2 c = g + vec2(i, j);
		float r1 = h21(c), r2 = h21(c + 17.3), r3 = h21(c + 41.7);
		vec2 ctr = (c + vec2(r1, r2)) * cell;
		float age = fract(t * 0.9 + r3);                 // 0..1 over ~1.1 s
		vec2 dv = p - ctr;
		float r = length(dv);
		float R = age * cell * 1.1;
		float x = (r - R) / (cell * 0.12);
		float a = (1.0 - age) * (1.0 - age);
		float s = -x * exp(-x * x) * a;                  // derivative of a gaussian ring
		acc += s * dv / max(r, 1e-3);
	}
	return acc;
}
void main() {
	#include <logdepthbuf_fragment>
	vec3 V = normalize(vRP - cameraPosition);
	if (V.y > -1e-4) discard;
	float t = (WATER_Y - cameraPosition.y) / V.y;
	vec3 P = cameraPosition + V * t;               // exact point on the river
	float dist = t;
	vec2 wp = P.xz;
	float tt = uTime;
	// size of a pixel on the water: across (x) and along the view (stretched by grazing)
	float cosI = max(-V.y, 1e-3);
	float pxm = dist / uPxScale;
	// current lines: long bands along the flow (x), slicks are smoother (less roughness, darker / sharper)
	float cur = vnoise(vec2(wp.x * 0.0022 + tt * 0.012, wp.y * 0.034));
	cur += 0.5 * vnoise(vec2(wp.x * 0.006 - tt * 0.02, wp.y * 0.09 + 3.0));
	float slick = smoothstep(0.85, 1.05, cur) * (1.0 - smoothstep(1.15, 1.3, cur));
	float rough = mix(1.0, 0.7, slick) * mix(0.35, 1.0, clamp(W_RAIN, 0.0, 1.0));
	// chop (wind waves, crests along x) + rain rings; rings fade out once they are sub-pixel
	float n1 = vnoise(vec2(wp.x * 0.05, wp.y * 0.22 + tt * 0.8));
	float n2 = vnoise(vec2(wp.x * 0.13 - tt * 0.2, wp.y * 0.9 - tt * 1.3));
	// footprint filtering: a pixel spans pxm across and pxm / cosI along the view; noise finer than that aliases into
	// scanlines, so fade each octave out (its slope variance is what the reflection blur already represents)
	float pz = pxm / cosI;
	float f1 = 1.0 - smoothstep(0.25, 0.8, pz * 0.22), f2 = 1.0 - smoothstep(0.25, 0.8, pz * 0.9);
	vec2 slope = vec2((n1 - 0.5) * 0.25 * f1 + (n2 - 0.5) * 0.2 * f2, (n2 - 0.5) * 0.3 * f2);
	float ringVis = 1.0 - smoothstep(0.04, 0.12, pxm);
	ringVis *= min(W_RAIN, 2.0);
	if (ringVis > 0.0) slope += rings(wp, tt, 0.5) * 0.35 * ringVis + rings(wp + 7.0, tt * 1.13 + 0.4, 0.31) * 0.25 * ringVis;
	slope *= rough;
	vec3 N = normalize(vec3(slope.x * 0.6, 1.0, slope.y * 0.6));
	vec3 R = reflect(V, N);
	// rough water at grazing incidence: reflectance of the overcast deck is high, but less than a mirror's
	float cosR = max(dot(-V, N), 0.0);
	float fres = 0.02 + 0.98 * pow(1.0 - cosR, 5.0);
	fres = min(fres, 0.55);
	vec3 refl;
	if (uHasRefl > 0.5) {
		vec4 c = uReflMat * vec4(P, 1.0);
		vec2 uv = c.xy / c.w;
		// Rain-roughened river: each light smears into a long, soft vertical column (normal tilts in the view plane
		// spread the reflected elevation; tilts across it barely move the reflected azimuth at grazing incidence).
		// The kernel is long and wide, jittered per pixel so that the taps never show as repeated dots.
		float sigY = mix(0.065, 0.18, rough) * (0.6 + 0.4 * smoothstep(80.0, 600.0, dist));
		float sigX = mix(0.0015, 0.004, rough);
		float band = wp.y * 0.18 + tt * 0.5;
		// sideways wobble of the column from the chop, coherent along the column (no per-pixel noise: no TAA here)
		// column wobble varies along x and in time only: any variation along the view direction (z) is compressed by the
		// grazing angle into a few pixels per cycle and slices the columns into venetian blinds
		float jx = (vnoise(vec2(wp.x * 0.006 + tt * 0.03, tt * 0.15)) - 0.5) * 0.004;
		// deterministic, evenly spaced taps with a Gaussian weight: long, soft, continuous vertical columns
		vec3 acc = vec3(0.0); float wsum = 0.0;
		// mipmapped reflRT: each tap reads a pre-blurred level whose footprint matches the tap spacing, so the taps
		// overlap into one long continuous column (no stepping). Mostly vertical spread: lod covers the spacing.
		vec2 rs = vec2(textureSize(tRefl, 0));
		// lod from the un-slicked spread: lod must not jump across current-line slicks (it showed as hard horizontal cuts)
		float stepPx = 2.0 * mix(0.065, 0.18, mix(0.35, 1.0, clamp(W_RAIN, 0.0, 1.0))) * (0.6 + 0.4 * smoothstep(80.0, 600.0, dist)) / float(${q.streak}) * rs.y;
		// two interleaved tap sets half a step apart, each tap reading a mip whose footprint ~ the half-step: continuous
		// columns with no comb teeth; lod capped so the low mips' blocky texels never show
		float lod = clamp(log2(max(stepPx * 0.5, 1.0)), 0.0, 3.0);
		float wall = 0.0;
		for (int i = 0; i < ${q.streak} * 2; i++) {
			float k = (float(i) + 0.5) / float(${q.streak} * 2) * 2.0 - 1.0;
			float wk = exp(-k * k * 2.2);
			vec2 tuv = uv + vec2(jx, k * sigY);
			// taps outside the reflection image would clamp to its edge row (ghost copies): drop them instead
			float inside = smoothstep(0.0, 0.03, tuv.y) * (1.0 - smoothstep(0.97, 1.0, tuv.y)) * smoothstep(0.0, 0.02, tuv.x) * (1.0 - smoothstep(0.98, 1.0, tuv.x));
			acc += textureLod(tRefl, tuv, lod).rgb * wk * inside;
			wsum += wk * inside; wall += wk;
		}
		refl = acc / max(wsum, 1e-4) * smoothstep(0.15, 0.6, wsum / wall);   // fade where the image has no data
		// near the camera the column is seen at a steeper angle through rougher water: shorter, broken, fading
		refl *= mix(0.6, 1.0, smoothstep(100.0, 500.0, dist)) * mix(0.45, 1.0, smoothstep(70.0, 220.0, dist));
		float rl = max(refl.r, max(refl.g, refl.b));
		refl *= smoothstep(0.03, 0.2, rl);                 // only the lights survive: dark water between the columns stays dark
		// a little of the sharp image survives on the slicks; ripple bands break the column gently
		refl = mix(refl, texture(tRefl, uv + vec2(jx * 0.5, 0.0)).rgb, slick * 0.12);
		// broken columns: patches (not full-width bands) where wind chop scatters the column away
		// broken columns: rain-pocked patches scatter the column away (x-dominant so they never read as bands)
		refl *= 0.3 + 1.0 * smoothstep(0.3, 0.7, vnoise(vec2(wp.x * 0.12 + tt * 0.2, wp.y * 0.08 / max(pz * 0.25, 1.0) + tt * 0.6))) * (0.6 + 0.6 * vnoise(vec2(wp.x * 0.45 - tt * 0.3, tt * 0.9)));
	} else {
		refl = skyColor(normalize(vec3(R.x, abs(R.y), R.z)));
	}
	// overcast deck reflected diffusely + the reflection columns
	vec3 deck = skyColor(normalize(vec3(R.x, max(abs(R.y), 0.08), R.z)));
	vec3 deep = vec3(0.0035, 0.0050, 0.0072);   // blue-slate: the warm light columns pop against it   // cool: the warm light columns pop against it
	// faint sheen of the lit deck on the near, steeper-viewed water (rough water scatters it over all angles)
	vec3 sheen = skyColor(normalize(vec3(V.x, 0.35, V.z))) * COOL * 0.06;
	vec3 col = deep + sheen + deck * fres * 0.08 * mix(1.0, 0.55, smoothstep(500.0, 1100.0, dist)) + refl * fres * REFL_GAIN;
	// rain-pocked surface scatters a little of the city glow even off-specular (foam-free, just micro facets)
	col += GLOW * 0.0008 * (1.0 - slick * 0.5);
	// the veil over the far water must not end up brighter than the near water (it read as a pale slab with a hard edge)
	float hz = hazeAmount(P) * mix(0.6, 0.35, smoothstep(400.0, 1100.0, dist));
	col = col * (1.0 - hz) + hazeColor(V) * hz;
	gl_FragColor = vec4(finish(col), 1.0);
	if (uDebug > 4.5) { vec4 c = uReflMat * vec4(P, 1.0); vec2 uv = c.xy / c.w; gl_FragColor = vec4(texture(tRefl, uv).rgb * 3.0, 1.0); if (uDebug > 5.5) gl_FragColor = vec4(fract(uv * 4.0), 0.0, 1.0); }
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;
