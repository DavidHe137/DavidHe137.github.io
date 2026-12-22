// Shell fur for skinned meshes (character track, SPEC §7 "Fur").
//
//   const maps = await loadFurMaps();                       // baked in Blender (tools/blender/rat_build.py)
//   const base = makeFurBaseMaterial(maps, palette);        // the skin layer under the fur
//   const fur  = createFurShells(bodyMesh, maps, palette, { shells: 32 });
//   bodyMesh.parent.add(fur.mesh);                          // shares skeleton + morph influences
//   fur.update(time)                                        // wind / breathing flutter
//
// How it works
//   * The body geometry is drawn N times with InstancedBufferGeometry; gl_InstanceID is the shell index.
//     Only faces that carry fur (length > 0) are in the shell index buffer.
//   * Vertex shader: after skinning, push along the skinned normal by length(uv) * h, bent toward the
//     comb direction (tangent-space flow map, skinned via a private tangent attribute), with gravity
//     that grows with h², plus "lift" for fluffy tufts.
//   * Fragment shader: strands live on a jittered grid in UV space (uniform texel density from Blender's
//     smart-UV). Strands converge toward Voronoi clump centres as h grows, giving soft tufts.
//     Root AO, underfur darkening, agouti tips, per-strand hue jitter. Lighting is three's physical model
//     (shadows, IBL) plus a Kajiya–Kay highlight along the strand and a rim/sheen term.
//
// Maps (shared by all variants, assets/textures/rat/):
//   fur_a.png  R length  G density  B clump strength
//   fur_b.png  R dorsal(back) vs ventral  G light marking (muzzle/cheeks)  B dark marking
//   fur_flow.png  B lift (RG: tangent-space comb, kept for reference; the shader uses the per-vertex
//                 bind-space `flow` attribute, skinned like the normal, so UV seams cannot flip it)
//   fur_skin.png  R bare-skin mask  G baked AO
// (RGB only: browsers premultiply PNG alpha, which would destroy data stored under A=0.)
import * as THREE from "three";

const BASE = new URL("../../", import.meta.url).href;

export async function loadFurMaps(base = BASE + "assets/textures/rat/") {
	const loader = new THREE.TextureLoader();
	const load = async (f) => {
		const t = await loader.loadAsync(base + f);
		t.flipY = false;
		t.colorSpace = THREE.NoColorSpace;
		t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
		t.anisotropy = 4;
		t.needsUpdate = true;
		return t;
	};
	const [a, b, flow, skin] = await Promise.all([load("fur_a.png"), load("fur_b.png"), load("fur_flow.png"), load("fur_skin.png")]);
	// CPU copy of the length channel (decides which faces get shells)
	const read = (img) => {
		const cv = document.createElement("canvas");
		cv.width = 256; cv.height = 256;
		const ctx = cv.getContext("2d", { willReadFrequently: true });
		ctx.drawImage(img, 0, 0, 256, 256);
		return ctx.getImageData(0, 0, 256, 256).data;
	};
	return { a, b, flow, skin, lenData: read(a.image), skinData: read(skin.image), lenSize: 256 };
}

// ---------------------------------------------------------------------------------------------- GLSL

const COMMON = /* glsl */ `
uniform sampler2D furA, furB, furFlow, furSkin;
uniform vec3 cMain, cLight, cSkin;
uniform float uPattern, uSeed;
float h21(vec2 p) { p = fract(p * vec2(234.34, 435.345)); p += dot(p, p + 34.23); return fract(p.x * p.y); }
vec2 h22(vec2 p) { float a = h21(p); return vec2(a, h21(p + a * 17.0)); }
float h31(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float vnoise(vec3 p) {
	vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h31(i), h31(i + vec3(1, 0, 0)), f.x), mix(h31(i + vec3(0, 1, 0)), h31(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(h31(i + vec3(0, 0, 1)), h31(i + vec3(1, 0, 1)), f.x), mix(h31(i + vec3(0, 1, 1)), h31(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
// Fancy-rat coat patterns from baked region masks (+ bind-space noise for patches).
// pattern 0 self/solid, 1 berkshire, 2 hooded, 3 patched, 4 agouti
float gCoatDark; // 0 = light (white/belly) .. 1 = main colour
vec3 furBaseColor(vec2 uv, vec3 bp, out vec4 A, out vec4 B) {
	A = texture2D(furA, uv);
	B = texture2D(furB, uv);
	vec4 Sk = texture2D(furSkin, uv);
	A.a = Sk.r; B.a = Sk.g;
	float dors = B.r, light = B.g, hood = B.b, stripe = Sk.b;
	float d;
	if (uPattern < 0.5) d = mix(0.55, 1.0, smoothstep(0.1, 0.7, dors)) * (1.0 - 0.35 * light);
	else if (uPattern < 1.5) d = smoothstep(0.40, 0.60, dors) * (1.0 - 0.6 * light);
	else if (uPattern < 2.5) d = smoothstep(0.35, 0.6, max(hood, stripe * 1.2));
	else if (uPattern < 3.5) {
		float n = vnoise(bp * 55.0 + uSeed) * 0.65 + vnoise(bp * 140.0 + uSeed * 1.7) * 0.35;
		d = max(smoothstep(0.52, 0.58, n) * smoothstep(0.25, 0.55, dors), smoothstep(0.4, 0.65, hood) * 0.95);
	} else d = mix(0.45, 1.0, smoothstep(0.1, 0.7, dors)) * (1.0 - 0.4 * light);
	gCoatDark = d;
	return mix(cLight, cMain, d);
}
`;

export function coatUniforms(coat, seed = 0) {
	return { main: coat.main, light: coat.light, skin: coat.skin, pattern: coat.pattern, seed: (seed % 997) * 0.731 };
}

function paletteUniforms(maps, pal) {
	const c = (h) => new THREE.Color(h);
	return {
		furA: { value: maps.a }, furB: { value: maps.b }, furFlow: { value: maps.flow }, furSkin: { value: maps.skin },
		cMain: { value: c(pal.main) }, cLight: { value: c(pal.light) }, cSkin: { value: c(pal.skin) },
		uPattern: { value: pal.pattern ?? 0 }, uSeed: { value: pal.seed ?? 0 },
	};
}

// --------------------------------------------------------------------------------- base (skin) layer

export function makeFurBaseMaterial(maps, pal, opts = {}) {
	const m = new THREE.MeshPhysicalMaterial({ roughness: 0.75, sheen: opts.matte ? 1.0 : 0.6, sheenRoughness: 0.55, sheenColor: new THREE.Color(pal.light).lerp(new THREE.Color(pal.main), 0.3), specularIntensity: 0.4, flatShading: !!opts.flat });
	if (opts.normalMap) { m.normalMap = opts.normalMap; m.normalScale.set(1, 1); }
	const U = paletteUniforms(maps, pal);
	m.userData.uniforms = U;
	m.onBeforeCompile = (sh) => {
		Object.assign(sh.uniforms, U);
		sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec2 vFurUv; varying vec3 vBindPos;").replace("#include <uv_vertex>", "#include <uv_vertex>\nvFurUv = uv; vBindPos = position;");
		sh.fragmentShader = sh.fragmentShader
			.replace("#include <common>", "#include <common>\nvarying vec2 vFurUv; varying vec3 vBindPos;\n" + COMMON + "\nfloat gSkin; float gAO;")
			.replace("#include <map_fragment>", /* glsl */ `
				vec4 FA, FB;
				vec3 fc = furBaseColor(vFurUv, vBindPos, FA, FB);
				gSkin = smoothstep(0.15, 0.85, FA.a);
				gAO = FB.a;
				// under the shells the base reads as dense underfur (slightly darker); the matte and
				// low-poly looks show the coat colour itself
				vec3 under = fc * (FUR_UNDER);
				// skin: pink with faint mottling and a warmer tone in creases
				float mott = 0.92 + 0.08 * h21(floor(vFurUv * 900.0));
				vec3 skin = cSkin * mott * mix(vec3(0.82, 0.7, 0.7), vec3(1.0), gAO);
				diffuseColor.rgb = mix(under, skin, gSkin);
			`)
			.replace("#include <roughnessmap_fragment>", "#include <roughnessmap_fragment>\nroughnessFactor = mix(0.85, 0.42, gSkin);")
			.replace("#include <aomap_fragment>", "#include <aomap_fragment>\n{ float ao = mix(1.0, gAO, 0.85); reflectedLight.indirectDiffuse *= ao; reflectedLight.indirectSpecular *= ao; }")
			// skin wrap / transmission on lit side: soft red bleed at the terminator
			.replace("#include <lights_fragment_end>", /* glsl */ `#include <lights_fragment_end>
				#if NUM_DIR_LIGHTS > 0
				{
					vec3 sss = vec3(0.0);
					#pragma unroll_loop_start
					for (int i = 0; i < NUM_DIR_LIGHTS; i++) { {
						float nl = dot(normal, directionalLights[i].direction);
						sss += directionalLights[i].color * (smoothstep(-0.5, 0.25, nl) - max(nl, 0.0)) * 0.35;
					} }
					#pragma unroll_loop_end
					reflectedLight.directDiffuse += sss * diffuseColor.rgb * vec3(1.0, 0.45, 0.35) * gSkin;
				}
				#endif`);
		sh.fragmentShader = sh.fragmentShader.replace("uniform float sheen;", "uniform float sheen;");
	};
	m.defines = { ...m.defines, FUR_UNDER: opts.matte || opts.flat ? "1.0" : "0.78" };
	m.customProgramCacheKey = () => "ratFurBase" + (opts.matte ? "M" : "") + (opts.flat ? "F" : "");
	return m;
}

// ------------------------------------------------------------------------------------------- shells

export function makeShellMaterial(maps, pal, opts) {
	const m = new THREE.MeshPhysicalMaterial({ roughness: 0.8, sheen: 0.3, sheenRoughness: 0.5, sheenColor: new THREE.Color(pal.light), specularIntensity: 0.2, side: THREE.FrontSide });
	const U = {
		...paletteUniforms(maps, pal),
		uShells: { value: opts.shells },
		uLen: { value: opts.length ?? 0.0048 },
		uStrandSize: { value: opts.strandSpacing ?? 0.00024 },
		uClumpSize: { value: opts.clumpSpacing ?? 0.0016 },
		uClumpScale: { value: opts.clumpScale ?? 1.0 },
		uGravity: { value: opts.gravity ?? 0.35 },
		uComb: { value: opts.comb ?? 1.1 },
		uTime: { value: 0 },
		uWind: { value: opts.wind ?? 0.04 },
		uCutC: { value: Array.from({ length: 4 }, (_, i) => new THREE.Vector3(...(opts.cutters?.[i]?.slice(0, 3) ?? [0, -10, 0]))) },
		uCutR: { value: Array.from({ length: 4 }, (_, i) => new THREE.Vector3(...(opts.cutters?.[i]?.slice(3, 6) ?? [1e-3, 1e-3, 1e-3]))) },
	};
	m.userData.uniforms = U;
	m.onBeforeCompile = (sh) => {
		Object.assign(sh.uniforms, U);
		sh.vertexShader = sh.vertexShader
			.replace("#include <common>", /* glsl */ `#include <common>
				#ifndef FUR_CONST
				attribute vec3 flow;
				#endif
				#ifdef FUR_CONST
				attribute float furlen;
				#endif
				uniform sampler2D furA, furFlow, furSkin;
				uniform float uShells, uLen, uGravity, uComb, uTime, uWind;
				uniform vec3 uCutC[4], uCutR[4];
				varying vec2 vFurUv;
				varying float vH;
				varying float vLen;
				varying vec3 vStrandDir;
				varying vec3 vBindPos;
				varying vec3 vBindNrm;
				varying vec3 vBindFlow;`)
			.replace("#include <uv_vertex>", "#include <uv_vertex>\nvFurUv = uv; vBindPos = position; vBindNrm = normal;\n#ifdef FUR_CONST\nvBindFlow = vec3(0.0);\n#else\nvBindFlow = flow;\n#endif")
			.replace("#include <skinning_vertex>", /* glsl */ `#include <skinning_vertex>
				{
					float h = (float(gl_InstanceID) + 1.0) / uShells;
					vH = h;
					#ifdef FUR_CONST
					vec4 FA = vec4(furlen, 1.0, 0.6, 0.0);
					vec4 FL = vec4(0.5, 0.5, 0.1, 0.0);
					#else
					vec4 FA = textureLod(furA, uv, 0.0);
					vec4 FL = textureLod(furFlow, uv, 0.0);
					#endif
					// fur compressed under clothing: ellipsoid cutters in bind space
					float cutF = 1.0;
					for (int c = 0; c < 4; c++) {
						float dc = length((position - uCutC[c]) / uCutR[c]);
						cutF = min(cutF, mix(0.12, 1.0, smoothstep(0.8, 1.1, dc)));
					}
					float L = FA.r * uLen * cutF;
					vLen = FA.r * cutF;
					vec3 N = normalize(objectNormal);
					#ifdef FUR_CONST
					vec3 comb = vec3(0.0);
					#else
					#ifdef USE_SKINNING
					vec3 comb = (skinMatrix * vec4(flow, 0.0)).xyz;
					#else
					vec3 comb = flow;
					#endif
					comb = normalize(comb - N * dot(comb, N) + 1e-6);
					#endif
					// gravity in object space (uniform scale assumed)
					vec3 g = normalize(transpose(mat3(modelMatrix)) * vec3(0.0, -1.0, 0.0));
					float lift = FL.b;
					float wob = sin(uTime * 2.1 + position.x * 300.0 + position.y * 170.0) * uWind * h * h;
					vec3 dir = N * (0.6 + lift * 0.9) + comb * uComb * (0.3 + 0.7 * h) * (1.0 - lift * 0.6) + g * uGravity * h * h + comb * wob;
					vStrandDir = normalize(normalMatrix * normalize(dir));
					#if !defined(FUR_DEBUG) || FUR_DEBUG != 3
					transformed += normalize(dir) * L * h;
					#endif
				}`)
;
		sh.fragmentShader = sh.fragmentShader
			.replace("#include <common>", /* glsl */ `#include <common>
				varying vec2 vFurUv;
				varying float vH;
				varying float vLen;
				varying vec3 vStrandDir;
				varying vec3 vBindPos;
				varying vec3 vBindNrm;
				varying vec3 vBindFlow;
				uniform float uStrandSize, uClumpSize, uShells, uClumpScale;
				vec3 hash3(vec3 p) {
					uvec3 v = uvec3(ivec3(p) + 32768);
					v = v * 1664525u + 1013904223u;
					v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
					v ^= v >> 16u;
					v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y;
					return vec3(v) * (1.0 / float(0xffffffffu));
				}
				${COMMON}
				float gH; vec3 gStrand; float gStrandRnd; float gAO; float gClumpEdge; float gClumpRnd;`)
			.replace("#include <clipping_planes_fragment>", /* glsl */ `#include <clipping_planes_fragment>
				vec4 FA, FB;
				#ifdef FUR_CONST
				FA = vec4(vLen, 1.0, 0.55, 0.0); FB = vec4(0.0, 0.0, 0.0, 1.0);
				vec3 baseCol = cMain;
				#ifdef FUR_EAR
				baseCol = mix(cMain, cSkin, 0.35);
				#endif
				#else
				vec3 baseCol = furBaseColor(vFurUv, vBindPos, FA, FB);
				#endif
				float h = vH;
				#if defined(FUR_DEBUG) && FUR_DEBUG == 1
				gl_FragColor = vec4(FA.r, FA.a, FA.b, 1.0); return;
				#endif
				if (FA.r < 0.03 || FA.a > 0.6) discard;
				// Strands and clumps are jittered points in 3D bind space, sampled in a thin slab around the
				// surface: uniform density with no dependence on UV islands (no seams).
				vec3 P = vBindPos, Nb = normalize(vBindNrm);
				vec3 Fb = vBindFlow - Nb * dot(vBindFlow, Nb);
				Fb = dot(Fb, Fb) > 1e-6 ? normalize(Fb) : vec3(0.0);
				// clumps
				vec3 cp = P / uClumpSize;
				vec3 cc = floor(cp);
				float bd = 1e9, bd2 = 1e9; vec3 best = P; float cRnd = 0.0;
				for (int k = -1; k <= 1; k++) for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
					vec3 c = cc + vec3(i, j, k);
					vec3 r = hash3(c);
					vec3 q = (c + 0.1 + 0.8 * r) * uClumpSize;
					vec3 dq = q - P;
					float dn = dot(dq, Nb);
					if (abs(dn) > uClumpSize * 0.5) continue;
					vec3 t = dq - Nb * dn;
					// clumps are elongated along the comb direction: combed tufts, not round cells
					float al = dot(t, Fb);
					vec3 pp = t - Fb * al;
					float d = dot(pp, pp) + al * al * 0.3;
					if (d < bd) { bd2 = bd; bd = d; best = P + t; cRnd = r.z; } else if (d < bd2) bd2 = d;
				}
				float cl = FA.b * uClumpScale;
				float k = clamp(cl * 0.85 * pow(h, 0.7), 0.0, 0.88);
				vec3 root = (P - best * k) / (1.0 - k);   // invert the pull toward the clump centre
				float edge = clamp(sqrt(bd) / max(0.5 * (sqrt(bd) + sqrt(bd2)), 1e-7), 0.0, 1.0);
				// strands
				vec3 sp = root / uStrandSize;
				vec3 sc = floor(sp);
				float sd = 9.0, srnd = 0.0;
				for (int k = -1; k <= 1; k++) for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
					vec3 c = sc + vec3(i, j, k);
					vec3 r = hash3(c);
					vec3 dq = (c + 0.15 + 0.7 * r) - sp;
					float dn = dot(dq, Nb);
					if (abs(dn) > 0.5) continue;
					float d = length(dq - Nb * dn);
					if (d < sd) { sd = d; srnd = r.x; }
				}
				// tufts: strands at the clump border are shorter -> rounded clump tips, dark gaps between clumps
				float slen = mix(0.7, 1.0, fract(srnd * 7.31)) * mix(0.8, 1.0, FA.g) * mix(1.0, 0.7, edge * edge * cl) * mix(0.8, 1.1, cRnd);
				float rad = 0.78 * pow(1.0 - smoothstep(0.0, slen, h), 0.6) * mix(0.8, 1.1, FA.g);
				#if defined(FUR_DEBUG) && FUR_DEBUG == 2
				gl_FragColor = vec4(sd, rad, slen, 1.0); return;
				#endif
				if (h > slen || sd > rad) discard;
				#ifdef FUR_FUZZ
				// matte look: the coat is the base surface; shells only add a soft fuzz on the silhouette
				{ vec3 Vf = normalize(vViewPosition); float ndv = abs(dot(normalize(vStrandDir), Vf));
				  if (fract(srnd * 91.7) > smoothstep(0.42, 0.08, ndv) * 0.9) discard; }
				#endif
				gClumpEdge = edge; gClumpRnd = cRnd;
				gH = h / slen; gStrandRnd = srnd; gAO = FB.a;`)
			.replace("#include <map_fragment>", /* glsl */ `
				// colour along the strand: dark underfur root -> body colour -> agouti tip
				vec3 col = mix(baseCol * 0.62, baseCol, smoothstep(0.05, 0.6, gH));
				vec3 tipC = mix(baseCol, vec3(1.0), 0.18);
				if (uPattern > 3.5) {
					// agouti ticking: pale ochre band below a dark tip
					col = mix(col, vec3(0.78, 0.6, 0.36), smoothstep(0.5, 0.62, gH) * (1.0 - smoothstep(0.78, 0.86, gH)) * gCoatDark * 0.8);
					tipC = baseCol * 0.55;
				}
				col = mix(col, tipC, smoothstep(0.84, 1.0, gH) * 0.5);
				#ifdef FUR_FUZZ
				col = mix(baseCol, tipC, 0.3);
				#endif
				col *= (0.95 + 0.1 * fract(gStrandRnd * 13.7)) * (0.86 + 0.28 * gClumpRnd);
				// root occlusion + darker gaps between clumps (self-shadowing inside the coat)
				#ifndef FUR_FUZZ
				col *= mix(0.5, 1.0, pow(vH, 0.5)) * mix(0.55, 1.0, gAO) * mix(1.0, 0.85, gClumpEdge * gClumpEdge);
				#endif
				diffuseColor.rgb = col;`)
			.replace("#include <normal_fragment_maps>", /* glsl */ `#include <normal_fragment_maps>
				// bend the shading normal toward the strand for a softer, hair-like terminator
				vec3 sdir = normalize(vStrandDir);
				normal = normalize(mix(normal, sdir, 0.35));`)
			.replace("#include <aomap_fragment>", "#include <aomap_fragment>\n{ float ao = mix(0.3, 1.0, pow(vH, 0.6)) * mix(0.5, 1.0, gAO); reflectedLight.indirectDiffuse *= ao; reflectedLight.indirectSpecular *= ao; reflectedLight.directDiffuse *= mix(0.55, 1.0, vH); }")
			.replace("#include <lights_fragment_end>", /* glsl */ `#include <lights_fragment_end>
				{
					// Kajiya-Kay highlight along the strand + transmitted rim light
					vec3 Tt = normalize(vStrandDir);
					vec3 V = normalize(vViewPosition);
					vec3 spec = vec3(0.0), rimL = vec3(0.0);
					#if NUM_DIR_LIGHTS > 0
					#pragma unroll_loop_start
					for (int i = 0; i < NUM_DIR_LIGHTS; i++) { {
						vec3 Ld = directionalLights[i].direction;
						vec3 Hh = normalize(Ld + V);
						float th = dot(Tt, Hh);
						spec += directionalLights[i].color * pow(max(sqrt(1.0 - th * th), 0.0), 60.0) * 0.18 * smoothstep(-0.1, 0.3, dot(normal, Ld));
						float back = max(dot(-V, Ld), 0.0);
						rimL += directionalLights[i].color * pow(back, 3.0) * pow(1.0 - max(dot(normal, V), 0.0), 1.5);
					} }
					#pragma unroll_loop_end
					#endif
					#if NUM_POINT_LIGHTS > 0
					#pragma unroll_loop_start
					for (int i = 0; i < NUM_POINT_LIGHTS; i++) { {
						vec3 lv = pointLights[i].position + vViewPosition;
						float dist = length(lv);
						vec3 Ld = lv / dist;
						float att = getDistanceAttenuation(dist, pointLights[i].distance, pointLights[i].decay);
						vec3 Hh = normalize(Ld + V);
						float th = dot(Tt, Hh);
						spec += pointLights[i].color * att * pow(max(sqrt(1.0 - th * th), 0.0), 60.0) * 0.18 * smoothstep(-0.1, 0.3, dot(normal, Ld));
						rimL += pointLights[i].color * att * pow(max(dot(-V, Ld), 0.0), 3.0) * pow(1.0 - max(dot(normal, V), 0.0), 1.5);
					} }
					#pragma unroll_loop_end
					#endif
					#ifdef FUR_CONST
					spec *= 0.0; rimL *= 0.3;
					#endif
					reflectedLight.directSpecular += spec * mix(vec3(1.0), diffuseColor.rgb * 2.0, 0.4) * pow(vH, 1.5);
					reflectedLight.directDiffuse += rimL * mix(diffuseColor.rgb, cLight, 0.35) * 0.9 * vH;
				}`);
	};
	m.defines = { ...m.defines };
	if (opts.fuzz) m.defines.FUR_FUZZ = "";
	if (opts.constant) { Object.assign(m.defines, opts.ear ? { FUR_CONST: "", FUR_EAR: "" } : { FUR_CONST: "" }); m.sheen = 0; m.specularIntensity = 0.05; }
	m.customProgramCacheKey = () => "ratFurShell" + JSON.stringify(m.defines);
	return m;
}

export function createFurShells(body, maps, pal, opts = {}) {
	opts = { ...opts };
	const shells = opts.shells ?? 32;
	const src = body.geometry;
	const geo = new THREE.InstancedBufferGeometry();
	for (const [k, v] of Object.entries(src.attributes)) geo.setAttribute(k, v);
	geo.morphAttributes = src.morphAttributes;
	geo.morphTargetsRelative = src.morphTargetsRelative;
	// keep only faces with fur
	const uv = src.attributes.uv, idx = src.index.array, S = maps.lenSize;
	const fl = src.attributes.furlen;
	const len = fl ? (i) => fl.getX(i) : (i) => {
		const u = Math.min(S - 1, Math.max(0, Math.floor(uv.getX(i) * S)));
		const v = Math.min(S - 1, Math.max(0, Math.floor(uv.getY(i) * S)));
		const o = (v * S + u) * 4;
		return maps.lenData[o] / 255 * (1 - maps.skinData[o] / 255);
	};
	const keep = [];
	for (let f = 0; f < idx.length; f += 3) {
		const a = idx[f], b = idx[f + 1], c = idx[f + 2];
		if (len(a) + len(b) + len(c) > 0.04) keep.push(a, b, c);
	}
	geo.setIndex(keep);
	// uv -> metres ratio so strand / clump sizes are specified in world units
	let wa = 0, ua = 0;
	const P = src.attributes.position, A3 = new THREE.Vector3(), B3 = new THREE.Vector3(), C3 = new THREE.Vector3();
	for (let f = 0; f < keep.length; f += 3) {
		const a = keep[f], b = keep[f + 1], c = keep[f + 2];
		A3.fromBufferAttribute(P, a); B3.fromBufferAttribute(P, b); C3.fromBufferAttribute(P, c);
		wa += B3.sub(A3).cross(C3.sub(A3)).length() / 2;
		ua += Math.abs((uv.getX(b) - uv.getX(a)) * (uv.getY(c) - uv.getY(a)) - (uv.getX(c) - uv.getX(a)) * (uv.getY(b) - uv.getY(a))) / 2;
	}
	opts.mPerUv = Math.sqrt(wa / Math.max(ua, 1e-12));
	geo.instanceCount = shells;
	geo.boundingSphere = src.boundingSphere?.clone() || null;
	const mat = makeShellMaterial(maps, pal, { ...opts, shells });
	const mesh = new THREE.SkinnedMesh(geo, mat);
	mesh.name = body.name + "_fur";
	mesh.bind(body.skeleton, body.bindMatrix);
	mesh.morphTargetInfluences = body.morphTargetInfluences;
	mesh.morphTargetDictionary = body.morphTargetDictionary;
	mesh.frustumCulled = false;
	mesh.castShadow = false;
	mesh.receiveShadow = true;
	mesh.position.copy(body.position); mesh.quaternion.copy(body.quaternion); mesh.scale.copy(body.scale);
	return {
		mesh, material: mat, tris: (keep.length / 3) * shells, shells,
		update(t) { mat.userData.uniforms.uTime.value = t; },
	};
}

// ------------------------------------------------------------------------------- low-poly look (c)
// The chosen look (SPEC §20b): deliberate facets. Each facet carries its own coat masks (exported per
// face from Blender, then tools/rat_limbs.mjs: _coata = the bind point whose markings show here / 0.2; _coatb = leg, skin, eye ring; _fc = facet centre; _sn = the
// smooth normal), so coat patterns follow facet edges crisply. Shading blends the flat facet normal
// with the smooth normal ("gently flat") so the forms still read soft and round.
// Low-poly coat material. With opts.merged it also shades the face parts of the single merged rat mesh
// (per-vertex `part`: 0 body, 1 ear, 2 eye bead, 3 nose, 4 mouth, 5 whisker), so one rat = one draw call,
// and every rat shares one shader program (all per-rat values are uniforms).
export function makeLowpolyMaterial(pal, opts = {}) {
	const merged = !!opts.merged;
	const m = new THREE.MeshPhysicalMaterial({ roughness: 0.78, sheen: 0.3, sheenRoughness: 0.7, sheenColor: new THREE.Color(pal.light), specularIntensity: 0.3, clearcoat: merged ? 1 : 0, clearcoatRoughness: 0.15 });
	if (merged) m.defines = { ...m.defines, RAT_MERGED: "" };
	const c = (h) => new THREE.Color(h);
	// (white fur reflects about two thirds of the light; at the palette's paper white the pale rats burned out and lost their facets)
	const U = {
		cMain: { value: c(pal.main) }, cLight: { value: c(pal.light).multiplyScalar(0.76) }, cSkin: { value: c(pal.skin) }, uPattern: { value: pal.pattern ?? 0 }, uSeed: { value: pal.seed ?? 0 }, uFlat: { value: opts.flat ?? 0.5 },
		cEarBack: { value: c(opts.earBack || pal.main) }, cWhisker: { value: c(opts.whisker || "#e4e0d8") },
	};
	m.userData.uniforms = U;
	m.onBeforeCompile = (sh) => {
		Object.assign(sh.uniforms, U);
		sh.vertexShader = sh.vertexShader
			.replace("#include <common>", `#include <common>
				attribute vec3 coata, coatb, fc, sn; varying vec3 vCoatA, vCoatB, vFc, vBindP, vBindN; varying vec3 vSmoothN;
				#ifdef RAT_MERGED
				attribute float part, ear_inner; varying float vPart, vInner; varying vec2 vEarUv;
				#endif`)
			.replace("#include <begin_vertex>", `#include <begin_vertex>
				vCoatA = coata; vCoatB = coatb; vFc = fc; vBindP = position; vBindN = sn;
				#ifdef RAT_MERGED
				vPart = part; vInner = ear_inner; vEarUv = uv;
				#endif`)
			// smooth normal goes through the same skinning as the facet normal
			.replace("#include <defaultnormal_vertex>", `#include <defaultnormal_vertex>
				{
					vec3 snrm = sn;
					#ifdef USE_SKINNING
					snrm = (skinMatrix * vec4(snrm, 0.0)).xyz;
					#endif
					vSmoothN = normalize(normalMatrix * snrm);
				}`);
		sh.fragmentShader = sh.fragmentShader
			.replace("#include <common>", `#include <common>
				varying vec3 vCoatA, vCoatB, vFc, vBindP, vBindN; varying vec3 vSmoothN;
				uniform vec3 cMain, cLight, cSkin, cEarBack, cWhisker; uniform float uPattern, uSeed, uFlat;
				#ifdef RAT_MERGED
				varying float vPart, vInner; varying vec2 vEarUv;
				#endif
				float h31(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
				float vnoise(vec3 p) {
					vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
					return mix(mix(mix(h31(i), h31(i + vec3(1, 0, 0)), f.x), mix(h31(i + vec3(0, 1, 0)), h31(i + vec3(1, 1, 0)), f.x), f.y),
						mix(mix(h31(i + vec3(0, 0, 1)), h31(i + vec3(1, 0, 1)), f.x), mix(h31(i + vec3(0, 1, 1)), h31(i + vec3(1, 1, 1)), f.x), f.y), f.z);
				}
				float gSkinLP, pid, isBody, isEar, isEye, isNose;
				float ssr(float a, float b, float x) { return a < b ? smoothstep(a, b, x) : 1.0 - smoothstep(b, a, x); }`)
			.replace("#include <map_fragment>", `
				#ifdef RAT_MERGED
				pid = floor(vPart + 0.5);
				#else
				pid = 0.0;
				#endif
				isBody = 1.0 - step(0.5, pid); isEar = 1.0 - step(0.5, abs(pid - 1.0)); isEye = 1.0 - step(0.5, abs(pid - 2.0)); isNose = 1.0 - step(0.5, abs(pid - 3.0));
				// coat masks evaluated PER PIXEL from bind-space position + smooth normal (same rules as
				// rat_build.coat_masks), so marking edges are clean curves instead of following the big facets
				// the body reads them at its own bind position; each leg at one point on the flank (tools/rat_limbs.mjs), so
				// a leg is one colour and a marking edge never runs across a joint
				vec3 cp = vCoatA * 0.2;
				vec3 bp = vec3(cp.x, -cp.z, cp.y);
				vec3 bn = vCoatB.x > 0.5 ? vec3(sign(cp.x), 0.0, 0.15) : normalize(vec3(vBindN.x, -vBindN.z, vBindN.y));
				float axb = abs(bp.x);
				float muzzleM = ssr(0.0155, 0.006, length(bp - vec3(0.0, -0.0808, 0.0458)));
				float dorsM = clamp(0.5 + 0.9 * bn.z + 0.25 * ssr(0.030, 0.050, bp.z), 0.0, 1.0);
				float bellyM = clamp(ssr(0.1, -0.5, bn.z) + ssr(0.022, 0.012, bp.z) * 0.5, 0.0, 1.0);
				float edgeY = -0.012 + 0.010 * ssr(0.02, 0.07, bp.z) - 0.006 * bellyM;
				float chinM = ssr(0.016, 0.008, length(bp - vec3(0.0, -0.0740, 0.0382))) * ssr(0.2, -0.4, bn.z);
				float dors = clamp(dorsM * (1.0 - bellyM), 0.0, 1.0);
				float light = clamp(muzzleM * 0.8 + bellyM * 0.4 + chinM, 0.0, 1.0);
				float hood = ssr(edgeY + 0.002, edgeY - 0.004, bp.y) * max(ssr(0.018, 0.028, bp.z), ssr(0.009, 0.005, axb));
				float stripe = ssr(0.0062, 0.0032, axb) * ssr(0.2, 0.6, bn.z) * ssr(0.07, 0.055, bp.y);
				float d;
				// solid / agouti: one flat colour with a single clean lighter belly + muzzle shape (no smudges)
				if (uPattern < 0.5 || uPattern > 3.5) d = 1.0 - 0.55 * smoothstep(0.42 - 0.012, 0.42 + 0.012, max(light, 1.0 - dors));
				// markings: smooth per-vertex masks thresholded per pixel -> clean bold edges across facets
				float aa = 0.03;
				if (uPattern < 1.5 && uPattern > 0.5) d = smoothstep(0.5 - aa, 0.5 + aa, dors) * (1.0 - smoothstep(0.6 - aa, 0.6 + aa, light));
				else if (uPattern < 2.5 && uPattern > 1.5) d = smoothstep(0.5 - aa, 0.5 + aa, max(hood, stripe * 1.2));
				else if (uPattern < 3.5 && uPattern > 2.5) {
					float n = vnoise(vBindP * 38.0 + uSeed);
					d = max(smoothstep(0.55, 0.565, n) * smoothstep(0.38, 0.42, dors), smoothstep(0.49, 0.51, hood));
				}
				gSkinLP = smoothstep(0.45, 0.55, vCoatB.y);
				vec3 coat = mix(cLight, cMain, d);
				// soft lighter ring around the bead eyes so they read on dark coats
				// (stronger on dark coats so black/chocolate rats keep a readable face at gameplay distance)
				float darkC = 1.0 - smoothstep(0.02, 0.25, dot(cMain, vec3(0.2126, 0.7152, 0.0722)));
				coat = mix(coat, mix(coat, cLight, 0.16 + 0.16 * darkC) + 0.015, smoothstep(0.47, 0.53, vCoatB.z) * smoothstep(0.35, 0.7, d));
				diffuseColor.rgb = mix(coat, cSkin, gSkinLP);
				#ifdef RAT_MERGED
				if (pid > 0.5) {
					gSkinLP = 0.0;
					if (pid < 1.5) {
						// ear: pink inner cup with a slightly darker rim, fur-tinted back
						float inner = smoothstep(0.3, 0.7, vInner);
						float rr = length(vEarUv - vec2(0.25, 0.5)) * 4.0;
						diffuseColor.rgb = mix(mix(cEarBack, cSkin, 0.25), cSkin * mix(1.0, 0.82, smoothstep(0.82, 0.92, rr)), inner);
					} else if (pid < 2.5) diffuseColor.rgb = vec3(0.0015);
					else if (pid < 3.5) diffuseColor.rgb = cSkin;
					else if (pid < 4.5) diffuseColor.rgb = vec3(0.069, 0.0070, 0.0093);
					else diffuseColor.rgb = cWhisker;
				}
				#endif`)
			.replace("#include <normal_fragment_begin>", `#include <normal_fragment_begin>
				// the face reads softer: smoother normals on the head (bind z > ~0.04 is the head), facets on the body
				float headSoft = smoothstep(0.032, 0.048, vBindP.z);
				normal = normalize(mix(normalize(vSmoothN), normal, uFlat * (1.0 - 0.2 * headSoft)));
				#ifdef RAT_MERGED
				{
					// ears + nose: true flat facets, facing the viewer on both sides of the ear sheet
					vec3 fn = normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition)));
					normal = normalize(mix(normal, fn, max(isEar, isNose)));
				}
				#endif`)
			.replace("#include <roughnessmap_fragment>", `#include <roughnessmap_fragment>
				roughnessFactor = mix(0.82, 0.5, gSkinLP);
				#ifdef RAT_MERGED
				if (pid > 0.5) roughnessFactor = pid < 1.5 ? 0.6 : pid < 2.5 ? 0.35 : pid < 3.5 ? 0.3 : pid < 4.5 ? 0.5 : 0.35;
				#endif`)
			.replace("#include <lights_physical_fragment>", `#include <lights_physical_fragment>
				#ifdef RAT_MERGED
				#ifdef USE_CLEARCOAT
				material.clearcoat = 0.8 * isNose;
				#endif
				#ifdef USE_SHEEN
				material.sheenColor = mix(material.sheenColor * (isBody + isEar), vec3(1.0, 0.816, 0.784) * 0.3, isNose);
				#endif
				#endif`)
			.replace("#include <lights_fragment_maps>", `#include <lights_fragment_maps>
				#if defined(RE_IndirectSpecular) && defined(RAT_MERGED)
				radiance *= mix(1.0, 0.15, isEye);
				#endif`)
			// soft wrap so facets turning away from the key don't go muddy
			.replace("#include <lights_fragment_end>", `#include <lights_fragment_end>
				#if NUM_DIR_LIGHTS > 0
				{
					vec3 wrapL = vec3(0.0);
					vec3 earT = vec3(0.0);
					vec3 Vv0 = normalize(vViewPosition);
					#pragma unroll_loop_start
					for (int i = 0; i < NUM_DIR_LIGHTS; i++) { {
						float nl = dot(normal, directionalLights[i].direction);
						wrapL += directionalLights[i].color * (max((nl + 0.35) / 1.35, 0.0) - max(nl, 0.0)) * 0.5;
						// thin ear skin glows when backlit
						earT += directionalLights[i].color * max(-nl, 0.0) * (0.35 + 0.65 * pow(max(dot(-Vv0, directionalLights[i].direction), 0.0), 2.0));
					} }
					#pragma unroll_loop_end
					reflectedLight.directDiffuse += isBody * wrapL * diffuseColor.rgb * mix(vec3(1.0), vec3(1.0, 0.6, 0.55), gSkinLP);
					reflectedLight.directDiffuse += isEar * earT * vec3(1.0, 0.353, 0.29) * cSkin * 0.8;
				}
				#endif
				{
					// gentle tonal steps: neighbouring facets with similar orientation share one value
					vec3 dd = reflectedLight.directDiffuse;
					float lum = dot(dd, vec3(0.2126, 0.7152, 0.0722)) / max(dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722)), 1e-3);
					float q = (floor(lum * 5.0 + 0.5) / 5.0);
					reflectedLight.directDiffuse = mix(dd, dd * (q / max(lum, 1e-3)), 0.55 * isBody);
				}`)
			.replace("#include <opaque_fragment>", `#include <opaque_fragment>
				#ifdef RAT_MERGED
				{
					// bead eyes: one art-directed catchlight (a small soft card fixed in view space, upper left)
					vec3 Vv = normalize(vViewPosition);
					vec3 Rr = reflect(-Vv, normalize(normal));
					float spot = smoothstep(0.90, 0.93, dot(Rr, normalize(vec3(-0.4, 0.5, 0.78))));
					gl_FragColor.rgb = mix(gl_FragColor.rgb, mix(gl_FragColor.rgb * 0.6, vec3(1.3), spot), isEye);
				}
				#endif`);
	};
	m.customProgramCacheKey = () => (merged ? "ratLowpolyM" : "ratLowpoly");
	return m;
}
