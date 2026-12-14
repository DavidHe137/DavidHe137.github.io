// Post stack (SPEC §7). WebGL2, all passes in HDR until the final display transform.
//   scene (HDR + depth, TAA-jittered)
//   -> GTAO (depth-reconstructed normals) + atmosphere (raymarched lamp cones and haze, analytic halos)
//   -> TAA (reprojection + YCoCg variance clip)
//   -> DoF (physical CoC, half-res single-pass scatter-as-gather bokeh with cat's-eye vignetting)
//   -> bloom (13-tap Karis mip chain, tent upsample)
//   -> final: chromatic aberration, exposure, AgX, 3D LUT grade, vignette, sharpen, grain, dither
import * as THREE from "three";
import { FullScreenQuad } from "three/addons/postprocessing/Pass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { makeGradeLUT } from "./grade.js";

const VERT = /* glsl */ `out vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;
const mat = (frag, uniforms, defines = {}) => new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: frag, uniforms, defines, depthTest: false, depthWrite: false, glslVersion: THREE.GLSL3 });
export const HEADER = /* glsl */ `
precision highp float;
in vec2 vUv;
layout(location = 0) out vec4 outColor;
float luma(vec3 c){ return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
float ign(vec2 p, float f){ p += 5.588238 * f; return fract(52.9829189 * fract(0.06711056 * p.x + 0.00583715 * p.y)); }
// NaN/Inf guard: one bad pixel from any material otherwise becomes a black DoF/bloom disc, and TAA keeps it forever
// Inf (half-float overflow from a bright glint) maps to the clamp, not black: min(Inf, 64) = 64
vec3 safe(vec3 c){ return any(isnan(c)) ? vec3(0.0) : min(max(c, vec3(0.0)), vec3(64.0)); }
`;
const rt = (w, h, opts = {}) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, generateMipmaps: false, ...opts });

// ---------------------------------------------------------------------------------------------
const COMBINE = HEADER + /* glsl */ `
#include <packing>
uniform sampler2D tColor, tDepth, tAO;
uniform float aoIntensity, useAO, frame, near, far, hazeDensity, hazeMaxDist;
uniform mat4 projInv, camWorld;
uniform vec3 camPos, hazeColor;
#define MAXL 4
uniform int nSpots, nPoints;
uniform vec3 spotPos[MAXL], spotDir[MAXL], spotCol[MAXL];
uniform vec2 spotCone[MAXL]; // cos outer, cos inner
uniform vec3 pointPos[MAXL], pointCol[MAXL];
uniform float steps;
uniform vec3 keyPos; uniform float contact, contactLen;
uniform mat4 proj, view;
float ldepth(vec2 uv){ return perspectiveDepthToViewZ(texture(tDepth, uv).r, near, far); }
// screen-space contact shadow toward the key light (tiny objects, feet, held props)
float contactShadow(vec3 vp){
	vec3 lv = (view * vec4(keyPos, 1.0)).xyz;
	vec3 dir = normalize(lv - vp);
	float jit = ign(gl_FragCoord.xy, frame + 3.0);
	float occ = 0.0;
	for (int i = 0; i < 12; i++) {
		float t = (float(i) + jit) / 12.0 * contactLen;
		vec3 q = vp + dir * t;
		vec4 c = proj * vec4(q, 1.0);
		vec2 uv = c.xy / c.w * 0.5 + 0.5;
		if (any(lessThan(uv, vec2(0.0))) || any(greaterThan(uv, vec2(1.0)))) break;
		float dz = ldepth(uv) - q.z; // >0: scene surface is in front of the ray point
		float thick = 0.012 + t * 0.5;
		if (dz > 0.0006 && dz < thick) { occ = 1.0 - float(i) / 12.0 * 0.5; break; }
	}
	return 1.0 - occ * contact;
}
vec3 worldPos(vec2 uv, float d){
	vec4 v = projInv * vec4(uv * 2.0 - 1.0, d * 2.0 - 1.0, 1.0);
	v /= v.w;
	return (camWorld * v).xyz;
}
void main(){
	vec3 c = safe(texture(tColor, vUv).rgb);
	float d = texture(tDepth, vUv).r;
	if (useAO > 0.5) { float ao = texture(tAO, vUv).r; c *= mix(1.0, ao, aoIntensity); }
	if (contact > 0.0 && d < 0.9999) {
		vec4 v = projInv * vec4(vUv * 2.0 - 1.0, d * 2.0 - 1.0, 1.0); v /= v.w;
		if (-v.z < 3.0) c *= contactShadow(v.xyz);
	}
	vec3 wp = worldPos(vUv, min(d, 0.99999));
	vec3 rd = normalize(wp - camPos);
	float L = min(length(wp - camPos), hazeMaxDist);
	vec3 inscat = vec3(0.0);
	// analytic point-light halos (integral of 1/r^2 along the ray)
	for (int i = 0; i < MAXL; i++) {
		if (i >= nPoints) break;
		vec3 q = camPos - pointPos[i];
		float b = dot(rd, q);
		float h2 = max(dot(q, q) - b * b, 1e-5);
		float s = inversesqrt(h2);
		inscat += pointCol[i] * s * (atan((L + b) * s) - atan(b * s));
	}
	// raymarched spot cones (soft light shafts under the pendants)
	if (nSpots > 0) {
		float jit = ign(gl_FragCoord.xy, frame);
		float dl = L / steps;
		for (float k = 0.0; k < 32.0; k += 1.0) {
			if (k >= steps) break;
			vec3 p = camPos + rd * (k + jit) * dl;
			for (int i = 0; i < MAXL; i++) {
				if (i >= nSpots) break;
				vec3 v = p - spotPos[i];
				float r2 = dot(v, v);
				float cosA = dot(v * inversesqrt(r2), spotDir[i]);
				float cone = smoothstep(spotCone[i].x, spotCone[i].y, cosA);
				inscat += spotCol[i] * cone / (r2 + 0.05) * dl;
			}
		}
	}
	c += inscat * hazeDensity;
	c = mix(c, hazeColor, 1.0 - exp(-L * hazeDensity * 0.6));
	outColor = vec4(safe(c), 1.0);
}`;

const TAA = HEADER + /* glsl */ `
uniform sampler2D tCurrent, tHistory, tDepth;
uniform mat4 reproj; // prevViewProj * inverse(curViewProj), both unjittered
uniform float blend, reset;
uniform vec2 texel;
vec3 toYCoCg(vec3 c){ return vec3(dot(c, vec3(0.25, 0.5, 0.25)), dot(c, vec3(0.5, 0.0, -0.5)), dot(c, vec3(-0.25, 0.5, -0.25))); }
vec3 fromYCoCg(vec3 c){ return vec3(c.x + c.y - c.z, c.x + c.z, c.x - c.y - c.z); }
vec3 tm(vec3 c){ c = safe(c); return c / (1.0 + luma(c)); }
vec3 itm(vec3 c){ c = max(c, vec3(0.0)); return safe(c / max(1.0 - luma(c), 1.0 / 65.0)); }
// 5-tap Catmull-Rom history fetch (sharper than bilinear)
vec3 historyCR(vec2 uv){
	vec2 size = 1.0 / texel;
	vec2 pos = uv * size, c = floor(pos - 0.5) + 0.5, f = pos - c;
	vec2 w0 = f * (-0.5 + f * (1.0 - 0.5 * f)), w1 = 1.0 + f * f * (-2.5 + 1.5 * f), w2 = f * (0.5 + f * (2.0 - 1.5 * f)), w3 = f * f * (-0.5 + 0.5 * f);
	vec2 w12 = w1 + w2, tc12 = (c + w2 / w12) * texel, tc0 = (c - 1.0) * texel, tc3 = (c + 2.0) * texel;
	vec3 r = texture(tHistory, vec2(tc12.x, tc0.y)).rgb * (w12.x * w0.y)
		+ texture(tHistory, vec2(tc0.x, tc12.y)).rgb * (w0.x * w12.y)
		+ texture(tHistory, tc12).rgb * (w12.x * w12.y)
		+ texture(tHistory, vec2(tc3.x, tc12.y)).rgb * (w3.x * w12.y)
		+ texture(tHistory, vec2(tc12.x, tc3.y)).rgb * (w12.x * w3.y);
	float ws = w12.x * w0.y + w0.x * w12.y + w12.x * w12.y + w3.x * w12.y + w12.x * w3.y;
	return safe(r / ws);
}
void main(){
	vec3 cur = tm(texture(tCurrent, vUv).rgb);
	if (reset > 0.5) { outColor = vec4(itm(cur), 1.0); return; }
	vec3 m1 = vec3(0.0), m2 = vec3(0.0);
	// closest depth in 3x3 for reprojection (keeps edges of foreground objects)
	float dmin = 1.0; vec2 duv = vUv;
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		vec2 o = vec2(x, y) * texel;
		vec3 s = toYCoCg(tm(texture(tCurrent, vUv + o).rgb));
		m1 += s; m2 += s * s;
		float d = texture(tDepth, vUv + o).r;
		if (d < dmin) { dmin = d; duv = vUv + o; }
	}
	m1 /= 9.0; m2 /= 9.0;
	vec3 sigma = sqrt(max(m2 - m1 * m1, 0.0));
	vec4 ndc = vec4(vUv * 2.0 - 1.0, dmin * 2.0 - 1.0, 1.0);
	vec4 prev = reproj * ndc; prev /= prev.w;
	vec2 puv = prev.xy * 0.5 + 0.5;
	vec2 vel = puv - vUv;
	if (any(lessThan(puv, vec2(0.0))) || any(greaterThan(puv, vec2(1.0)))) { outColor = vec4(itm(cur), 1.0); return; }
	vec3 hist = toYCoCg(tm(historyCR(puv)));
	float g = 1.25;
	vec3 lo = m1 - g * sigma, hi = m1 + g * sigma;
	// clip toward the mean (variance clipping)
	vec3 cdir = hist - m1; vec3 ext = max(hi - m1, 1e-5);
	vec3 a = abs(cdir / ext); float ma = max(a.x, max(a.y, a.z));
	if (ma > 1.0) hist = m1 + cdir / ma;
	float motion = clamp(length(vel / texel) * 0.15, 0.0, 1.0);
	float b = mix(blend, 0.35, motion);
	vec3 res = mix(fromYCoCg(hist), cur, b);
	outColor = vec4(itm(res), 1.0);
}`;

// DoF -----------------------------------------------------------------------------------------
// CoC in pixels (of the half-res target), signed: +far, -near.
const DOF_PREFILTER = HEADER + /* glsl */ `
#include <packing>
uniform sampler2D tColor, tDepth;
uniform vec2 texel; // full-res texel
uniform float near, far, focus, cocScale, maxCoc;
float coc(float d){
	float z = -perspectiveDepthToViewZ(d, near, far);
	return clamp(cocScale * (z - focus) / z, -maxCoc, maxCoc);
}
void main(){
	// 4 taps, weight by brightness-tamed average to avoid flicker
	vec2 o = texel * 0.5;
	vec3 c0 = texture(tColor, vUv + vec2(-o.x, -o.y)).rgb, c1 = texture(tColor, vUv + vec2(o.x, -o.y)).rgb;
	vec3 c2 = texture(tColor, vUv + vec2(-o.x, o.y)).rgb, c3 = texture(tColor, vUv + vec2(o.x, o.y)).rgb;
	float k0 = coc(texture(tDepth, vUv + vec2(-o.x, -o.y)).r), k1 = coc(texture(tDepth, vUv + vec2(o.x, -o.y)).r);
	float k2 = coc(texture(tDepth, vUv + vec2(-o.x, o.y)).r), k3 = coc(texture(tDepth, vUv + vec2(o.x, o.y)).r);
	float kmin = min(min(k0, k1), min(k2, k3)), kmax = max(max(k0, k1), max(k2, k3));
	float k = kmax >= -kmin ? kmax : kmin;
	// weight taps by CoC similarity so in-focus edges don't bleed into the blur layer
	float w0 = 1.0 / (0.5 + abs(k0 - k)), w1 = 1.0 / (0.5 + abs(k1 - k)), w2 = 1.0 / (0.5 + abs(k2 - k)), w3 = 1.0 / (0.5 + abs(k3 - k));
	vec3 c = (c0 * w0 + c1 * w1 + c2 * w2 + c3 * w3) / (w0 + w1 + w2 + w3);
	outColor = vec4(safe(c), k);
}`;

const DOF_GATHER = HEADER + /* glsl */ `
uniform sampler2D tPre;
uniform vec2 texel; // half-res texel
uniform float maxCoc, frame, catEye, bladeRot;
uniform float samples;
const float GA = 2.39996323;
void main(){
	vec4 center = texture(tPre, vUv);
	float cc = abs(center.a);
	vec3 acc = center.rgb; float tot = 1.0; float nearSpread = 0.0;
	float rot = ign(gl_FragCoord.xy, frame) * 6.2831853;
	vec2 sp = vUv * 2.0 - 1.0;
	float n = samples;
	for (float i = 0.5; i < 128.0; i += 1.0) {
		if (i > n) break;
		float r = sqrt(i / n);
		float th = i * GA + rot;
		vec2 dir = vec2(cos(th), sin(th));
		// cat's-eye: the aperture is clipped by the lens barrel toward the frame edges
		vec2 off = dir * r;
		if (length(off + sp * catEye) > 1.0 + catEye * 0.15) continue;
		float rad = r * maxCoc;
		vec4 s = texture(tPre, vUv + off * maxCoc * texel);
		float sc = abs(s.a);
		// background samples can't bleed over a sharper in-focus center
		if (s.a > center.a) sc = clamp(sc, 0.0, cc * 2.0);
		float m = smoothstep(rad - 1.0, rad + 1.0, sc);
		// near-field blur spreads over sharper backgrounds: remember how far it reaches
		if (s.a < 0.0) nearSpread = max(nearSpread, abs(s.a) * smoothstep(rad - 1.0, rad + 1.0, abs(s.a)));
		// highlight boost makes bokeh balls read
		float hb = 1.0 + 0.6 * smoothstep(1.0, 6.0, luma(s.rgb)) * smoothstep(2.0, 6.0, sc);
		acc += mix(acc / tot, s.rgb * hb, m);
		tot += 1.0;
	}
	float a = center.a;
	if (nearSpread > abs(a)) a = -nearSpread;
	outColor = vec4(acc / tot, a);
}`;

const DOF_COMPOSITE = HEADER + /* glsl */ `
#include <packing>
uniform sampler2D tColor, tBlur, tDepth;
uniform vec2 halfTexel0;
uniform float near, far, focus, cocScale, maxCoc;
void main(){
	vec3 sharp = texture(tColor, vUv).rgb;
	// 9-tap tent upsample of the half-res bokeh
	// fill: widen the tent with the CoC so sparse gather samples merge into smooth discs
	vec2 halfTexel = halfTexel0 * (1.0 + clamp(abs(texture(tBlur, vUv).a) / 6.0, 0.0, 1.5));
	vec4 b = vec4(0.0);
	b += texture(tBlur, vUv) * 4.0;
	b += texture(tBlur, vUv + vec2(halfTexel.x, 0.0)) * 2.0 + texture(tBlur, vUv - vec2(halfTexel.x, 0.0)) * 2.0;
	b += texture(tBlur, vUv + vec2(0.0, halfTexel.y)) * 2.0 + texture(tBlur, vUv - vec2(0.0, halfTexel.y)) * 2.0;
	b += texture(tBlur, vUv + halfTexel) + texture(tBlur, vUv - halfTexel) + texture(tBlur, vUv + vec2(halfTexel.x, -halfTexel.y)) + texture(tBlur, vUv + vec2(-halfTexel.x, halfTexel.y));
	b /= 16.0;
	// far field from the full-res CoC (crisp silhouettes), near field from the spread half-res CoC
	float z = -perspectiveDepthToViewZ(texture(tDepth, vUv).r, near, far);
	float cf = clamp(cocScale * (z - focus) / z, -maxCoc, maxCoc);
	float k = max(smoothstep(0.6, 1.8, abs(cf)), smoothstep(0.6, 1.8, -b.a));
	outColor = vec4(mix(sharp, b.rgb, k), 1.0);
}`;

// Bloom ---------------------------------------------------------------------------------------
const BLOOM_DOWN = HEADER + /* glsl */ `
uniform sampler2D tSrc; uniform vec2 texel; uniform float karis;
vec3 s(vec2 o){ return texture(tSrc, vUv + o * texel).rgb; }
vec3 kw(vec3 c){ return c / (1.0 + luma(c)); }
void main(){
	vec3 a = s(vec2(-2, 2)), b = s(vec2(0, 2)), c = s(vec2(2, 2));
	vec3 d = s(vec2(-2, 0)), e = s(vec2(0, 0)), f = s(vec2(2, 0));
	vec3 g = s(vec2(-2, -2)), h = s(vec2(0, -2)), i = s(vec2(2, -2));
	vec3 j = s(vec2(-1, 1)), k = s(vec2(1, 1)), l = s(vec2(-1, -1)), m = s(vec2(1, -1));
	vec3 r;
	if (karis > 0.5) {
		vec3 g0 = (a + b + d + e) * 0.25, g1 = (b + c + e + f) * 0.25, g2 = (d + e + g + h) * 0.25, g3 = (e + f + h + i) * 0.25, g4 = (j + k + l + m) * 0.25;
		float w0 = 1.0 / (1.0 + luma(g0)), w1 = 1.0 / (1.0 + luma(g1)), w2 = 1.0 / (1.0 + luma(g2)), w3 = 1.0 / (1.0 + luma(g3)), w4 = 1.0 / (1.0 + luma(g4));
		r = (g0 * w0 * 0.125 + g1 * w1 * 0.125 + g2 * w2 * 0.125 + g3 * w3 * 0.125 + g4 * w4 * 0.5) / (w0 * 0.125 + w1 * 0.125 + w2 * 0.125 + w3 * 0.125 + w4 * 0.5);
	} else {
		r = e * 0.125 + (a + c + g + i) * 0.03125 + (b + d + f + h) * 0.0625 + (j + k + l + m) * 0.125;
	}
	outColor = vec4(safe(r), 1.0);
}`;
const BLOOM_UP = HEADER + /* glsl */ `
uniform sampler2D tSrc, tBase; uniform vec2 texel; uniform float radius, baseWeight;
void main(){
	vec2 o = texel * radius;
	vec3 r = texture(tSrc, vUv).rgb * 4.0;
	r += (texture(tSrc, vUv + vec2(o.x, 0)).rgb + texture(tSrc, vUv - vec2(o.x, 0)).rgb + texture(tSrc, vUv + vec2(0, o.y)).rgb + texture(tSrc, vUv - vec2(0, o.y)).rgb) * 2.0;
	r += texture(tSrc, vUv + o).rgb + texture(tSrc, vUv - o).rgb + texture(tSrc, vUv + vec2(o.x, -o.y)).rgb + texture(tSrc, vUv + vec2(-o.x, o.y)).rgb;
	r /= 16.0;
	outColor = vec4(r + texture(tBase, vUv).rgb * baseWeight, 1.0);
}`;

// Final ---------------------------------------------------------------------------------------
// AgX display transform + sRGB encode (shared with the lean uber pass, lean.js)
export const AGX_GLSL = /* glsl */ `
// AgX (Troy Sobotka), Filament matrices, with a mild "punchy" look
const mat3 AgXIn = mat3(0.856627153315983, 0.137318972929847, 0.11189821299995, 0.0951212405381588, 0.761241990602591, 0.0767994186031903, 0.0482516061458583, 0.101439036467562, 0.811302368396859);
const mat3 AgXOut = mat3(1.1271005818144368, -0.1413297634984383, -0.14132976349843826, -0.11060664309660323, 1.157823702216272, -0.11060664309660294, -0.016493938717834573, -0.016493938717834257, 1.2519364065950405);
vec3 agxCurve(vec3 x){ vec3 x2 = x * x, x4 = x2 * x2; return 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + 0.4298 * x2 + 0.1191 * x - 0.00232; }
vec3 agx(vec3 c){
	const mat3 srgbToRec2020 = mat3(0.6274, 0.0691, 0.0164, 0.3293, 0.9195, 0.0880, 0.0433, 0.0113, 0.8956);
	const mat3 rec2020ToSrgb = mat3(1.6605, -0.1246, -0.0182, -0.5876, 1.1329, -0.1006, -0.0728, -0.0083, 1.1187);
	c = srgbToRec2020 * c;
	c = AgXIn * c;
	c = clamp(log2(max(c, 1e-10)), -12.47393, 4.026069);
	c = (c + 12.47393) / 16.49999;
	c = agxCurve(c);
	// look: slight punch
	float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
	c = pow(max(c, 0.0), vec3(1.08));
	c = l + 1.12 * (c - l);
	c = AgXOut * c;
	c = pow(max(c, 0.0), vec3(2.2));
	c = rec2020ToSrgb * c;
	return clamp(c, 0.0, 1.0);
}
vec3 srgbEncode(vec3 c){ return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)); }
`;
const FINAL = HEADER + /* glsl */ `
uniform sampler2D tColor, tBloom;
uniform highp sampler3D tLut;
uniform vec3 wb;
uniform float exposure, bloomStrength, ca, vignette, grain, frame, sharpen, lutSize, lutMix;
uniform vec2 texel, aspect;
${AGX_GLSL}
vec3 hdr(vec2 uv){ return texture(tColor, uv).rgb + texture(tBloom, uv).rgb * bloomStrength; }
void main(){
	vec2 p = vUv - 0.5;
	float r2 = dot(p * aspect, p * aspect);
	// chromatic aberration: radial, grows toward the edges
	vec3 c;
	if (ca > 0.0) { vec2 dir = p * ca * r2; c = vec3(hdr(vUv - dir).r, hdr(vUv).g, hdr(vUv + dir).b); }
	else c = hdr(vUv);
	// light sharpen to recover TAA softness (off on medium/low: it costs 4 taps and rings on flat facets)
	if (sharpen > 0.0) {
		vec3 n = hdr(vUv + vec2(texel.x, 0)) + hdr(vUv - vec2(texel.x, 0)) + hdr(vUv + vec2(0, texel.y)) + hdr(vUv - vec2(0, texel.y));
		float hp = luma(c) - luma(n) * 0.25;
		float lumc = max(luma(c), 1e-4);
		c *= clamp(1.0 + sharpen * hp / (lumc + 0.05), 0.85, 1.15);
	}
	c = safe(c);
	c *= exposure * wb;
	c = agx(c);
	vec3 enc = srgbEncode(c);
	// 3D LUT grade (display-referred)
	vec3 lc = enc * ((lutSize - 1.0) / lutSize) + 0.5 / lutSize;
	enc = mix(enc, texture(tLut, lc).rgb, lutMix);
	// vignette (optical-ish, applied in display space)
	float v = 1.0 - vignette * smoothstep(0.1, 0.95, r2 * 1.6);
	enc *= v;
	// film grain: luminance-weighted, stronger in mids
	if (grain > 0.0) {
		float L = luma(enc);
		float gn = ign(gl_FragCoord.xy, frame) + ign(gl_FragCoord.yx + 17.0, frame * 1.7) - 1.0;
		enc += gn * grain * (0.35 + 0.65 * 4.0 * L * (1.0 - L));
	}
	// dither
	enc += (ign(gl_FragCoord.xy + 31.0, frame) - 0.5) / 255.0;
	outColor = vec4(enc, 1.0);
}`;

const COPY = HEADER + `uniform sampler2D tSrc; void main(){ outColor = texture(tSrc, vUv); }`;
// §24d: copies that feed the sky upsample and the mipmapped behind-glass texture are sanitised. One NaN/Inf pixel
// anywhere in the frame (a glint that overflows half-float, a 0/0 in any material on some GPU) otherwise averages up
// the bgRT mip chain, and rain.js samples coarse mips for its fog/haze/film: the whole window turned into black
// blocks (rain's own NaN guard writes black). Reproduced in SwiftShader by injecting a 1 px NaN quad.
const SAFE_COPY = HEADER + `uniform sampler2D tSrc; void main(){ vec4 c = texture(tSrc, vUv); outColor = vec4(safe(c.rgb), isnan(c.a) ? 1.0 : clamp(c.a, 0.0, 1.0)); }`;

const HALTON = (() => {
	const h = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
	return Array.from({ length: 16 }, (_, i) => [h(i + 1, 2) - 0.5, h(i + 1, 3) - 0.5]);
})();

// Cached static shadow maps (engine perf unit). The pendants don't move and most casters (the kitchen, the
// static props merged by assets.js batchStatic) don't either, so their depth is rendered once per light into
// a cache target. Each frame that the shadow map updates, the cache is blitted into the light's shadow map
// (a depth-only blitFramebuffer via copyTextureToTexture) and only dynamic casters (rats, held tools, pots)
// are drawn on top, without a clear. Static = mesh.userData.staticShadow (set by batchStatic). Without that
// flag everything counts as dynamic, so this degrades to plain three.js shadows. The cache rebuilds when
// scene.userData.staticVersion bumps, or when a light moves, re-aims, changes cone or map size.
export class ShadowCache {
	constructor(renderer, scene) {
		this.r = renderer; this.scene = scene;
		this.cache = new Map(); // light -> { rt, snap }
		this.dirty = new Set(); // lights whose map holds dynamic casters on top of the static cache
		this.key = null; this.keyOnly = new URLSearchParams(location.search).get("shadowkey") !== "0";
		this.version = -1; this.statics = [];
		this.stats = { rebuilds: 0, staticCasters: 0 };
		const sm = renderer.shadowMap, orig = sm.render, self = this;
		this.orig = orig;
		sm.render = function (lights, scn, camera) {
			if (!self.enabled || scn !== self.scene || !sm.enabled || (sm.autoUpdate === false && sm.needsUpdate === false) || !lights.length) return orig.call(this, lights, scn, camera);
			self._frame(lights, scn, camera);
		};
		this.enabled = true;
	}
	_snap(l) {
		const s = l.shadow;
		return [...l.matrixWorld.elements, ...(l.target?.matrixWorld.elements || []), l.angle ?? 0, l.distance ?? 0, s.camera.near, s.camera.far, s.mapSize.x, s.mapSize.y, s.focus ?? 1].join(",");
	}
	_valid(lights) {
		if (this.scene.userData.staticVersion !== this.version) return false;
		for (const l of lights) {
			const c = this.cache.get(l);
			if (!c || !l.shadow.map || c.map !== l.shadow.map || c.snap !== this._snap(l)) return false;
		}
		return true;
	}
	_run(lights, scn, camera, hide, noClear) {
		for (const o of hide) o.castShadow = false;
		const sm = this.r.shadowMap, clr = this.r.clear;
		sm.needsUpdate = true;
		if (noClear) this.r.clear = () => {};
		try { this.orig.call(sm, lights, scn, camera); }
		finally { this.r.clear = clr; for (const o of hide) o.castShadow = true; }
	}
	_frame(lights, scn, camera) {
		if (!this._valid(lights)) {
			// 1) statics only, with clear; save each light's depth
			const statics = [], dyn = [];
			scn.traverse((o) => { if (o.castShadow && (o.isMesh || o.isLine || o.isPoints)) (o.userData.staticShadow ? statics : dyn).push(o); });
			this.statics = statics;
			this._run(lights, scn, camera, dyn, false);
			for (const l of lights) {
				const map = l.shadow.map;
				if (!map?.depthTexture) continue;
				let c = this.cache.get(l);
				if (!c || c.rt.width !== map.width || c.rt.height !== map.height) {
					c?.rt.dispose();
					const dt = new THREE.DepthTexture(map.width, map.height, map.depthTexture.type);
					dt.format = map.depthTexture.format;
					c = { rt: new THREE.WebGLRenderTarget(map.width, map.height, { depthTexture: dt, depthBuffer: true }) };
					this.r.initRenderTarget(c.rt);
					this.cache.set(l, c);
				}
				this.r.copyTextureToTexture(map.depthTexture, c.rt.depthTexture);
				c.map = map; c.snap = this._snap(l);
			}
			this.version = this.scene.userData.staticVersion;
			this.stats.rebuilds++; this.stats.staticCasters = statics.length;
			// 2) dynamic casters on top
			this._run(lights, scn, camera, statics, true);
			for (const l of lights) this.dirty.add(l);
			return;
		}
		// §24f: dynamic casters (rats, held tools, pots) draw only into the key light's map (the pendant nearest what
		// the camera looks at, post.key). The other lights keep their cached static depth: one blit when they stop
		// being the key, then nothing. Screen-space contact shadows still ground every rat. ?shadowkey=0 = all lights.
		const dynLights = this.keyOnly && this.key && lights.includes(this.key) ? [this.key] : lights;
		for (const l of lights) {
			const dyn = dynLights.includes(l);
			if (!dyn && !this.dirty.has(l)) continue; // static-only map, already clean
			const c = this.cache.get(l);
			this.r.copyTextureToTexture(c.rt.depthTexture, l.shadow.map.depthTexture);
			if (dyn) this.dirty.add(l); else this.dirty.delete(l);
		}
		this._run(dynLights, scn, camera, this.statics, true);
	}
	dispose() { for (const c of this.cache.values()) c.rt.dispose(); this.cache.clear(); }
}

export class Post {
	constructor(renderer, scene, camera, quality) {
		this.renderer = renderer;
		this.scene = scene;
		this.camera = camera;
		this.q = quality;
		this.params = {
			exposure: 1.0,
			bloom: 0.055,
			bloomRadius: 1.0,
			fStop: 2.0,
			focus: 0.85,
			sensorHeight: 0.024,
			maxCocFrac: 0.028, // of internal height
			ca: 0.0022,
			vignette: 0.42,
			grain: 0.018,
			sharpen: 0.15,
			aoIntensity: 0.85,
			aoRadius: 0.12,
			contact: 0.6,
			contactLen: 0.05,
			haze: 0.04,
			hazeColor: new THREE.Color("#2a2230"),
			hazeMaxDist: 4.0,
			taaBlend: 0.1,
			lutMix: 1.0,
			catEye: 0.35,
			enabled: { contact: quality.contactShadows, ao: quality.ao, taa: quality.taa, dof: quality.dof, bloom: true, haze: quality.volumetrics, final: true },
		};
		this.spots = []; // THREE.SpotLight list for volumetric cones
		this.points = []; // THREE.PointLight list for halos
		this.frame = 0;
		this.resetHistory = true;
		this.quad = new FullScreenQuad(null);
		const T = () => ({ value: null });
		this.m = {
			combine: mat(COMBINE, { tColor: T(), tDepth: T(), tAO: T(), aoIntensity: { value: 1 }, useAO: { value: 1 }, frame: { value: 0 }, near: { value: 0.01 }, far: { value: 100 }, hazeDensity: { value: 0 }, hazeMaxDist: { value: 4 }, projInv: { value: new THREE.Matrix4() }, camWorld: { value: new THREE.Matrix4() }, camPos: { value: new THREE.Vector3() }, hazeColor: { value: new THREE.Color() }, nSpots: { value: 0 }, nPoints: { value: 0 }, spotPos: { value: Array.from({ length: 4 }, () => new THREE.Vector3()) }, spotDir: { value: Array.from({ length: 4 }, () => new THREE.Vector3()) }, spotCol: { value: Array.from({ length: 4 }, () => new THREE.Vector3()) }, spotCone: { value: Array.from({ length: 4 }, () => new THREE.Vector2()) }, pointPos: { value: Array.from({ length: 4 }, () => new THREE.Vector3()) }, pointCol: { value: Array.from({ length: 4 }, () => new THREE.Vector3()) }, steps: { value: 12 }, keyPos: { value: new THREE.Vector3() }, contact: { value: 0 }, contactLen: { value: 0.04 }, proj: { value: new THREE.Matrix4() }, view: { value: new THREE.Matrix4() } }),
			taa: mat(TAA, { tCurrent: T(), tHistory: T(), tDepth: T(), reproj: { value: new THREE.Matrix4() }, blend: { value: 0.1 }, reset: { value: 1 }, texel: { value: new THREE.Vector2() } }),
			pre: mat(DOF_PREFILTER, { tColor: T(), tDepth: T(), texel: { value: new THREE.Vector2() }, near: { value: 0.01 }, far: { value: 100 }, focus: { value: 1 }, cocScale: { value: 1 }, maxCoc: { value: 16 } }),
			gather: mat(DOF_GATHER, { tPre: T(), texel: { value: new THREE.Vector2() }, maxCoc: { value: 16 }, frame: { value: 0 }, catEye: { value: 0.3 }, bladeRot: { value: 0 }, samples: { value: 48 } }),
			dofc: mat(DOF_COMPOSITE, { tColor: T(), tBlur: T(), tDepth: T(), halfTexel0: { value: new THREE.Vector2() }, near: { value: 0.01 }, far: { value: 100 }, focus: { value: 1 }, cocScale: { value: 1 }, maxCoc: { value: 16 } }),
			down: mat(BLOOM_DOWN, { tSrc: T(), texel: { value: new THREE.Vector2() }, karis: { value: 0 } }),
			up: mat(BLOOM_UP, { tSrc: T(), tBase: T(), texel: { value: new THREE.Vector2() }, radius: { value: 1 }, baseWeight: { value: 1 } }),
			final: mat(FINAL, { wb: { value: new THREE.Vector3(1, 1, 1) }, tColor: T(), tBloom: T(), tLut: { value: makeGradeLUT(32) }, lutSize: { value: 32 }, lutMix: { value: 1 }, exposure: { value: 1 }, bloomStrength: { value: 0.05 }, ca: { value: 0.003 }, vignette: { value: 0.4 }, grain: { value: 0.03 }, frame: { value: 0 }, sharpen: { value: 0.3 }, texel: { value: new THREE.Vector2() }, aspect: { value: new THREE.Vector2(1, 1) } }),
			copy: mat(COPY, { tSrc: T() }),
			safeCopy: mat(SAFE_COPY, { tSrc: T() }),
		};
		this.scale = quality.scale;
		this.width = this.height = 1;
		this._prevVP = new THREE.Matrix4();
		this._curVP = new THREE.Matrix4();
		this._build(2, 2);
		// cached static shadows (quality.shadowCache !== false; ?shadowcache=0 disables for A/B)
		const sc = new URLSearchParams(location.search).get("shadowcache");
		this.shadowCache = quality.shadowCache !== false && sc !== "0" && renderer.capabilities.isWebGL2 ? new ShadowCache(renderer, scene) : null;
	}

	_build(w, h) {
		this.dispose(true);
		this.width = w; this.height = h;
		const depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType);
		this.sceneRT = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: true, depthTexture, samples: 0 });
		this.combineRT = rt(w, h);
		// screen-space copy of everything behind the window glass (for rain.js refraction), mipmapped
		this.bgRT = rt(w, h, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
		this.onRebuild?.(this.bgRT.texture);
		this.taaRT = [rt(w, h), rt(w, h)];
		// §23b: the far city renders at skyScale of the internal res (it sits behind rainy glass and DoF), then is
		// bilinearly upsampled into sceneRT before the interior draws on top
		const ss = this.q.skyScale ?? 1;
		this.skyRT = ss < 1 ? rt(Math.max(2, Math.round(w * ss)), Math.max(2, Math.round(h * ss)), { depthBuffer: true }) : null;
		this.hw = Math.max(1, w >> 1); this.hh = Math.max(1, h >> 1);
		this.preRT = rt(this.hw, this.hh);
		this.gatherRT = rt(this.hw, this.hh);
		this.dofRT = rt(w, h);
		this.bloomRT = [];
		let bw = this.hw, bh = this.hh;
		for (let i = 0; i < this.q.bloomMips; i++) { this.bloomRT.push(rt(Math.max(1, bw), Math.max(1, bh))); bw >>= 1; bh >>= 1; }
		this.bloomUpRT = this.bloomRT.map((r) => rt(r.width, r.height));
		// GTAO at half res on aoHalf tiers, and on any tier once the internal frame exceeds aoFullMaxPx
		// (an M1 at 1600x1000 css x dpr 2 is 6.4 MP: full-res GTAO + its denoise alone would eat the budget)
		this.aoHalf = this.q.aoHalf || w * h > (this.q.aoFullMaxPx ?? Infinity);
		const aw = this.aoHalf ? this.hw : w, ah = this.aoHalf ? this.hh : h;
		if (!this.gtao) {
			this.gtao = new GTAOPass(this.scene, this.camera, aw, ah, { depthTexture });
			this.gtao.output = GTAOPass.OUTPUT.Off;
		} else {
			this.gtao.setGBuffer(depthTexture);
			this.gtao.setSize(aw, ah);
		}
		this.gtao.updateGtaoMaterial({ radius: this.params.aoRadius, distanceExponent: 1.6, thickness: 0.06, scale: 1.1, samples: this.aoHalf ? 12 : 16, distanceFallOff: 1.0, screenSpaceRadius: false });
		this.gtao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 12 });
		this.resetHistory = true;
	}

	setSize(cssW, cssH, dpr) {
		this.cssW = cssW; this.cssH = cssH; this.dpr = dpr;
		this._apply();
	}
	setScale(s) {
		const ns = Math.round(Math.min(1, Math.max(this.q.minScale, s)) * 20) / 20;
		if (ns === this.scale) return;
		this.scale = ns;
		this._apply();
	}
	_apply() {
		const w = Math.max(2, Math.round(this.cssW * this.dpr * this.scale)), h = Math.max(2, Math.round(this.cssH * this.dpr * this.scale));
		if (w !== this.width || h !== this.height) this._build(w, h);
	}

	_pass(material, target) {
		this.quad.material = material;
		this.renderer.setRenderTarget(target);
		this.quad.render(this.renderer);
	}

	applyData(data) {
		if (!data) return;
		for (const [k, val] of Object.entries(data.post || {})) {
			if (k === "hazeColor") this.params.hazeColor.set(val);
			else if (k === "whiteBalance") this.m.final.uniforms.wb.value.set(...val);
			else if (k in this.params && typeof val === "number") this.params[k] = val;
		}
		if (data.grade) { this.m.final.uniforms.tLut.value.dispose(); this.m.final.uniforms.tLut.value = makeGradeLUT(32, data.grade); }
	}

	render() {
		const { renderer, scene, camera, params: P, m } = this;
		const w = this.width, h = this.height;
		this.frame++;
		const f = this.frame;

		// --- jittered scene render
		camera.updateMatrixWorld();
		camera.updateProjectionMatrix();
		this._curVP.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
		const jit = P.enabled.taa ? HALTON[f % 16] : [0, 0];
		const pe = camera.projectionMatrix.elements;
		pe[8] += (jit[0] * 2) / w; pe[9] += (jit[1] * 2) / h;
		camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();

		if (this.shadowCache) this.shadowCache.key = this.key || null;
		// §24f: walk the scene graph once per frame (each renderer.render(scene) would walk it again: main + glass)
		scene.updateMatrixWorld();
		const mwau = scene.matrixWorldAutoUpdate;
		scene.matrixWorldAutoUpdate = false;

		renderer.setRenderTarget(this.sceneRT);
		renderer.setClearColor(0x000000, 1);
		const ac = renderer.autoClear;
		renderer.autoClear = false;
		renderer.clear();
		if (this.background) {
			const bc = this.background.camera;
			const n = bc.near, fa = bc.far;
			bc.projectionMatrix.copy(camera.projectionMatrix);
			const be = bc.projectionMatrix.elements;
			be[10] = -(fa + n) / (fa - n); be[14] = (-2 * fa * n) / (fa - n);
			bc.projectionMatrixInverse.copy(bc.projectionMatrix).invert();
			if (this.skyRT) {
				// perf: the city behind rainy, defocused glass is re-rendered only every skyEvery frames, or sooner
				// when the camera turned enough to move it by >= 0.5 sky px (the reused frame keeps its jitter: TAA-safe)
				const every = this.q.skyEvery ?? 1, sk = (this._sky ||= { f: -1e9, q: new THREE.Quaternion(), p: new THREE.Vector3(), fov: 0 });
				const pxPerRad = this.skyRT.height / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov) * 0.5));
				const turned = 2 * Math.acos(Math.min(1, Math.abs(sk.q.dot(camera.quaternion)))) * pxPerRad;
				// §24d: 0.25 sky px / 1 cm (was 0.5 px / 5 cm: up to 2 full-res px of slip between the window frame and the
				// near facades during slow drift, read as judder). Costs nothing while the camera is still.
				const stale = this.resetHistory || f - sk.f >= every || turned >= 0.25 || sk.fov !== camera.fov || sk.p.distanceToSquared(camera.position) > 1e-4 || sk.w !== this.skyRT.width;
				if (stale) {
					renderer.setRenderTarget(this.skyRT);
					renderer.clear();
					renderer.render(this.background.scene, bc);
					sk.f = f; sk.q.copy(camera.quaternion); sk.p.copy(camera.position); sk.fov = camera.fov; sk.w = this.skyRT.width;
				}
				this.m.safeCopy.uniforms.tSrc.value = this.skyRT.texture;
				this._pass(this.m.safeCopy, this.sceneRT); // autoClear is off: the upsampled sky lands in the cleared sceneRT
			} else renderer.render(this.background.scene, bc);
			renderer.clearDepth();
		}
		if (this.glassLayer) {
			// opaque + everything but the glass, then copy as the glass background, then the glass on top
			camera.layers.disable(this.glassLayer);
			renderer.render(scene, camera);
			camera.layers.enable(this.glassLayer);
			const bg = scene.background; scene.background = null;
			this.m.safeCopy.uniforms.tSrc.value = this.sceneRT.texture;
			this._pass(this.m.safeCopy, this.bgRT);
			renderer.setRenderTarget(this.sceneRT);
			const mask = camera.layers.mask;
			camera.layers.set(this.glassLayer);
			const ov = scene.overrideMaterial;
			renderer.render(scene, camera);
			camera.layers.mask = mask;
			scene.background = bg;
		} else renderer.render(scene, camera);
		renderer.autoClear = ac;
		scene.matrixWorldAutoUpdate = mwau;

		if (P.enabled.ao) {
			this.gtao.updateGtaoMaterial({ radius: P.aoRadius });
			this.gtao.render(renderer, null, this.sceneRT);
		}
		camera.updateProjectionMatrix(); // un-jitter

		// --- combine: AO + atmosphere
		const c = m.combine.uniforms;
		c.tColor.value = this.sceneRT.texture;
		c.tDepth.value = this.sceneRT.depthTexture;
		c.tAO.value = this.gtao.pdRenderTarget.texture;
		c.useAO.value = P.enabled.ao ? 1 : 0;
		c.aoIntensity.value = P.aoIntensity;
		c.frame.value = f % 64;
		c.near.value = camera.near; c.far.value = camera.far;
		c.projInv.value.copy(camera.projectionMatrixInverse);
		c.camWorld.value.copy(camera.matrixWorld);
		c.camPos.value.setFromMatrixPosition(camera.matrixWorld);
		c.hazeDensity.value = P.enabled.haze ? P.haze : 0;
		c.hazeMaxDist.value = P.hazeMaxDist;
		c.hazeColor.value.copy(P.hazeColor);
		c.steps.value = this.q.name === "high" ? 14 : 8;
		c.proj.value.copy(camera.projectionMatrix);
		c.view.value.copy(camera.matrixWorldInverse);
		c.contact.value = P.enabled.contact && this.key ? P.contact : 0;
		c.contactLen.value = P.contactLen;
		if (this.key) c.keyPos.value.setFromMatrixPosition(this.key.matrixWorld);
		let ns = 0;
		if (P.enabled.haze) for (const s of this.spots) {
			if (ns >= 4 || !s.visible) continue;
			s.updateMatrixWorld();
			c.spotPos.value[ns].setFromMatrixPosition(s.matrixWorld);
			c.spotDir.value[ns].setFromMatrixPosition(s.target.matrixWorld).sub(c.spotPos.value[ns]).normalize();
			const k = s.intensity * (s.userData.hazeScale ?? 1) * 0.0025;
			c.spotCol.value[ns].set(s.color.r * k, s.color.g * k, s.color.b * k);
			c.spotCone.value[ns].set(Math.cos(s.angle), Math.cos(s.angle * (1 - s.penumbra)));
			ns++;
		}
		c.nSpots.value = ns;
		let np = 0;
		if (P.enabled.haze) for (const p of this.points) {
			if (np >= 4 || !p.visible) continue;
			p.updateMatrixWorld();
			c.pointPos.value[np].setFromMatrixPosition(p.matrixWorld);
			const k = p.intensity * (p.userData.hazeScale ?? 1) * 0.002;
			c.pointCol.value[np].set(p.color.r * k, p.color.g * k, p.color.b * k);
			np++;
		}
		c.nPoints.value = np;
		// the combine pass is an identity when AO, haze and contact shadows are all off (low tier): skip it
		const combineIdentity = !P.enabled.ao && !(P.enabled.haze && P.haze > 0) && !(c.contact.value > 0);
		if (!combineIdentity) this._pass(m.combine, this.combineRT);

		// --- TAA
		let current = combineIdentity ? this.sceneRT : this.combineRT;
		if (P.enabled.taa) {
			const t = m.taa.uniforms;
			const read = this.taaRT[f % 2], write = this.taaRT[(f + 1) % 2];
			t.tCurrent.value = current.texture;
			t.tHistory.value = read.texture;
			t.tDepth.value = this.sceneRT.depthTexture;
			t.reproj.value.copy(this._prevVP).multiply(new THREE.Matrix4().copy(this._curVP).invert());
			t.blend.value = P.taaBlend;
			t.reset.value = this.resetHistory ? 1 : 0;
			t.texel.value.set(1 / w, 1 / h);
			this._pass(m.taa, write);
			current = write;
		}
		this.resetHistory = false;
		this._prevVP.copy(this._curVP);

		// --- DoF
		if (P.enabled.dof) {
			const fl = (P.sensorHeight * 0.5) / Math.tan(THREE.MathUtils.degToRad(camera.getEffectiveFOV()) * 0.5);
			const A = fl / P.fStop;
			// CoC diameter on the sensor = A * fl * (z - s) / (z * (s - fl)); convert to half-res pixel radius
			const cocScale = ((A * fl) / (P.focus - fl)) / P.sensorHeight * this.hh * 0.5;
			const maxCoc = Math.max(2, P.maxCocFrac * this.hh);
			const pu = m.pre.uniforms;
			pu.tColor.value = current.texture; pu.tDepth.value = this.sceneRT.depthTexture;
			pu.texel.value.set(1 / w, 1 / h); pu.near.value = camera.near; pu.far.value = camera.far;
			pu.focus.value = P.focus; pu.cocScale.value = cocScale; pu.maxCoc.value = maxCoc;
			this._pass(m.pre, this.preRT);
			const gu = m.gather.uniforms;
			gu.tPre.value = this.preRT.texture; gu.texel.value.set(1 / this.hw, 1 / this.hh);
			gu.maxCoc.value = maxCoc; gu.frame.value = f % 64; gu.catEye.value = P.catEye; gu.samples.value = this.q.dofSamples;
			this._pass(m.gather, this.gatherRT);
			const du = m.dofc.uniforms;
			du.tColor.value = current.texture; du.tBlur.value = this.gatherRT.texture; du.halfTexel0.value.set(1 / this.hw, 1 / this.hh);
			du.tDepth.value = this.sceneRT.depthTexture; du.near.value = camera.near; du.far.value = camera.far; du.focus.value = P.focus; du.cocScale.value = cocScale; du.maxCoc.value = maxCoc;
			this._pass(m.dofc, this.dofRT);
			current = this.dofRT;
		}

		// --- bloom
		let bloomTex = null;
		if (P.enabled.bloom && this.bloomRT.length) {
			let src = current;
			this.bloomRT.forEach((r, i) => {
				const u = m.down.uniforms;
				u.tSrc.value = src.texture; u.texel.value.set(1 / src.width, 1 / src.height); u.karis.value = i === 0 ? 1 : 0;
				this._pass(m.down, r);
				src = r;
			});
			let up = this.bloomRT[this.bloomRT.length - 1];
			for (let i = this.bloomRT.length - 2; i >= 0; i--) {
				const u = m.up.uniforms;
				u.tSrc.value = up.texture; u.tBase.value = this.bloomRT[i].texture; u.texel.value.set(1 / up.width, 1 / up.height); u.radius.value = P.bloomRadius; u.baseWeight.value = 1;
				this._pass(m.up, this.bloomUpRT[i]);
				up = this.bloomUpRT[i];
			}
			bloomTex = up.texture;
		}

		// --- final
		const fu = m.final.uniforms;
		fu.tColor.value = current.texture;
		fu.tBloom.value = bloomTex || current.texture;
		fu.bloomStrength.value = bloomTex ? P.bloom / this.bloomRT.length : 0;
		fu.exposure.value = P.exposure;
		const film = this.q.filmLook !== false; // §23b: CA, grain and sharpen are dropped on medium/low
		fu.ca.value = film ? P.ca : 0; fu.vignette.value = P.vignette; fu.grain.value = film ? P.grain : 0; fu.sharpen.value = film && P.enabled.taa ? P.sharpen : 0;
		fu.frame.value = f % 64; fu.lutMix.value = P.lutMix;
		fu.texel.value.set(1 / w, 1 / h);
		const a = this.cssW / this.cssH;
		fu.aspect.value.set(a > 1 ? a : 1, a > 1 ? 1 : 1 / a);
		this._pass(m.final, null);
	}

	dispose(keepMaterials) {
		for (const k of ["sceneRT", "bgRT", "combineRT", "preRT", "gatherRT", "dofRT", "skyRT"]) this[k]?.dispose();
		this.sceneRT?.depthTexture?.dispose();
		this.taaRT?.forEach((r) => r.dispose());
		this.bloomRT?.forEach((r) => r.dispose());
		this.bloomUpRT?.forEach((r) => r.dispose());
		if (!keepMaterials) { Object.values(this.m).forEach((x) => x.dispose()); this.gtao?.dispose(); }
	}
}
