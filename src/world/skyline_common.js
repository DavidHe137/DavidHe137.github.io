// Shared GLSL for every skyline shader (owner: skyline lead): uniforms, hashes, noise, the view-ray depth remap.
import { ATMO } from "./skyline_atmo.js";
export const WATER_Y = -16.14;   // river surface at 19:40, 18 Nov (tools/skyline/geo.json)
export const COMMON = /* glsl */ `
uniform float uTime;
uniform float uExposure;
uniform float uR0;
uniform float uRmax;
uniform float uReflect;
uniform float uPxScale;
uniform vec2 uViewport;
uniform float uDebug;
uniform float uWet;
uniform float uRain;
#define WATER_Y ${WATER_Y.toFixed(1)}
#define SUN_AZ -0.32

float h11(float p) { p = fract(p * .1031); p *= p + 33.33; p *= p + p; return fract(p); }
float h21(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
float h31(vec3 p3) { p3 = fract(p3 * .1031); p3 += dot(p3, p3.zyx + 31.32); return fract((p3.x + p3.y) * p3.z); }
float vnoise(vec2 p) {
	vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3. - 2. * f);
	return mix(mix(h21(i), h21(i + vec2(1, 0)), u.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), u.x), u.y);
}

${ATMO}
vec3 finish(vec3 c) { return c * uExposure; }
`;
export const REMAP = /* glsl */ `
vec3 skyRemap(vec3 wp, out float trueDist) {
	vec3 d = wp - cameraPosition;
	float r = length(d);
	trueDist = r;
	if (r <= uR0) return wp;
	float inv = 1.0 / uRmax + (1.0 / uR0 - 1.0 / uRmax) * (uR0 / r);
	return cameraPosition + d * ((1.0 / inv) / r);
}
`;
