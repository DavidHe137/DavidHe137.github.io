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
