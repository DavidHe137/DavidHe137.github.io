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
	vec3 col = skyColor(d);
	float el = d.y;
	if (el > 0.0) {
		// low, lumpy stratus deck lit from below. Ray hits the (lumpy) base; its texture is the city light it sees,
		// modulated by thickness: thick lumps hang lower and glow more, thin breaks are darker.
		float cy = WATER_Y + abs(cameraPosition.y - WATER_Y);
		float h = max(CLOUD_B0 + 40.0 - cy, 30.0);
		float dist = h / max(el, 0.012);
		vec2 p = cameraPosition.xz + d.xz * dist;
		vec2 wind = vec2(4.2, 1.6) * uTime;                          // ~4.5 m/s drift (toward +x: right)
		vec2 cp = (p - wind) / 900.0;
		vec2 w = vec2(fbm(cp * 0.7 + 3.1), fbm(cp * 0.7 - 7.3));
		float n = fbm(cp + w * 1.3);
		float fine = fbm((p - wind * 1.3) / 160.0 + w);
		float mid = fbm((p - wind * 1.15) / 330.0 + w * 0.8 + 4.7);
		float lump = smoothstep(0.30, 0.70, n * 0.6 + mid * 0.4);
		float bright = mix(0.55, 1.28, lump) * mix(0.86, 1.14, fine);
		// darker breaks: thin, higher patches that catch less of the city light
		float brk = smoothstep(0.40, 0.25, n) * smoothstep(0.08, 0.3, el);
		bright *= 1.0 - 0.45 * brk;
		// scud: darker ragged fragments hanging below the deck, silhouetted against the lit base
		float scud = smoothstep(0.62, 0.78, fbm((p - wind * 1.8) / 260.0 + 11.0)) * (1.0 - smoothstep(0.05, 0.4, el));
		bright *= 1.0 - 0.25 * scud;
		// texture contrast dies with distance through the rain (and the deck merges into the horizon glow)
		float fade = exp(-dist / 4500.0);
		col *= mix(1.0, bright, fade);
		// slow luminance waves of the falling rain curtains between us and the deck
		col *= 1.0 + 0.05 * (vnoise(vec2(d.x / max(el, 0.05) * 3.0 + uTime * 0.25, el * 4.0)) - 0.5);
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
#define REFL_GAIN 2.0
varying vec3 vRP;
#include <common>
#include <logdepthbuf_pars_fragment>
float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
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
	float rough = mix(1.0, 0.45, slick);
	// chop (wind waves, crests along x) + rain rings; rings fade out once they are sub-pixel
	float n1 = vnoise(vec2(wp.x * 0.05, wp.y * 0.22 + tt * 0.8));
	float n2 = vnoise(vec2(wp.x * 0.13 - tt * 0.2, wp.y * 0.9 - tt * 1.3));
	vec2 slope = vec2((n1 - 0.5) * 0.25 + (n2 - 0.5) * 0.2, (n2 - 0.5) * 0.3);
	float ringVis = 1.0 - smoothstep(0.04, 0.12, pxm);
	if (ringVis > 0.0) slope += rings(wp, tt, 0.5) * 0.35 * ringVis + rings(wp + 7.0, tt * 1.13 + 0.4, 0.31) * 0.25 * ringVis;
	slope *= rough;
	vec3 N = normalize(vec3(slope.x * 0.6, 1.0, slope.y * 0.6));
	vec3 R = reflect(V, N);
	// rough water at grazing incidence: reflectance of the overcast deck is high, but less than a mirror's
	float cosR = max(dot(-V, N), 0.0);
	float fres = 0.02 + 0.98 * pow(1.0 - cosR, 5.0);
	fres = min(fres, 0.55);
	vec3 refl;
	// statistical sparkle: each pixel-sized patch flickers as drops hit it and as chop facets turn
	vec2 sc = wp / vec2(max(pxm * 1.5, 0.08), max(pxm * 1.5 / cosI, 0.08) * 0.6);
	float spark = h21(floor(sc) + floor(tt * 8.0 + h21(floor(sc) + 3.1) * 8.0));
	if (uHasRefl > 0.5) {
		vec4 c = uReflMat * vec4(P, 1.0);
		vec2 uv = c.xy / c.w;
		// Rain-roughened river: each light smears into a long, soft vertical column (normal tilts in the view plane
		// spread the reflected elevation; tilts across it barely move the reflected azimuth at grazing incidence).
		// The kernel is long and wide, jittered per pixel so that the taps never show as repeated dots.
		float sigY = mix(0.03, 0.075, rough) * (0.6 + 0.4 * smoothstep(80.0, 600.0, dist));
		float sigX = mix(0.0015, 0.0035, rough);
		float band = wp.y * 0.18 + tt * 0.5;
		float jx = (vnoise(vec2(wp.x * 0.01, band)) - 0.5) * 0.008 + slope.x * 0.01;
		float jit = ign(gl_FragCoord.xy + fract(tt * 7.0) * 61.0);
		vec3 acc = vec3(0.0); float wsum = 0.0;
		for (int i = 0; i < ${q.streak}; i++) {
			float u = (float(i) + jit) / float(${q.streak});
			float k = (u * 2.0 - 1.0);
			float ky = sign(k) * k * k;                 // denser taps near the centre: soft, peaked column
			float kx = (fract(u * 7.31 + jit * 0.7) - 0.5) * 2.0;
			vec2 o = vec2(jx + kx * sigX, ky * sigY);
			acc += texture(tRefl, uv + o).rgb;
			wsum += 1.0;
		}
		refl = acc / wsum;
		refl *= smoothstep(0.0, 0.08, max(refl.r, max(refl.g, refl.b))) * 0.6 + 0.4;   // dark water between the columns stays dark
		// a little of the sharp image survives on the slicks
		refl = mix(refl, texture(tRefl, uv + vec2(jx * 0.5, 0.0)).rgb, slick * 0.35);
		refl *= 0.85 + 0.35 * spark * spark;
	} else {
		refl = skyColor(normalize(vec3(R.x, abs(R.y), R.z)));
	}
	// overcast deck reflected diffusely + the reflection columns
	vec3 deck = skyColor(normalize(vec3(R.x, max(abs(R.y), 0.08), R.z)));
	vec3 deep = vec3(0.006, 0.0045, 0.0035);
	vec3 col = deep + deck * fres * 0.10 + refl * fres * REFL_GAIN;
	// rain-pocked surface scatters a little of the city glow even off-specular (foam-free, just micro facets)
	col += GLOW * 0.0025 * (0.6 + 0.8 * spark) * (1.0 - slick * 0.5);
	float hz = hazeAmount(P);
	col = col * (1.0 - hz) + hazeColor(V) * hz;
	gl_FragColor = vec4(finish(col), 1.0);
	if (uDebug > 4.5) { vec4 c = uReflMat * vec4(P, 1.0); vec2 uv = c.xy / c.w; gl_FragColor = vec4(texture(tRefl, uv).rgb * 3.0, 1.0); if (uDebug > 5.5) gl_FragColor = vec4(fract(uv * 4.0), 0.0, 1.0); }
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;
