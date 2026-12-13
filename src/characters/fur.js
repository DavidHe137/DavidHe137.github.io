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
uniform vec3 cBack, cBelly, cTip, cUnder, cSkin, cLight, cDark;
uniform float uMarkLight, uMarkDark;
vec3 furBaseColor(vec2 uv, out vec4 A, out vec4 B) {
	A = texture2D(furA, uv);
	B = texture2D(furB, uv);
	vec4 Sk = texture2D(furSkin, uv);
	A.a = Sk.r; B.a = Sk.g;
	vec3 c = mix(cBelly, cBack, smoothstep(0.0, 1.0, B.r));
	c = mix(c, cLight, B.g * uMarkLight);
	c = mix(c, cDark, B.b * uMarkDark);
	return c;
}
float h21(vec2 p) { p = fract(p * vec2(234.34, 435.345)); p += dot(p, p + 34.23); return fract(p.x * p.y); }
vec2 h22(vec2 p) { float a = h21(p); return vec2(a, h21(p + a * 17.0)); }
`;

function paletteUniforms(maps, pal) {
	const c = (h) => new THREE.Color(h);
	return {
		furA: { value: maps.a }, furB: { value: maps.b }, furFlow: { value: maps.flow }, furSkin: { value: maps.skin },
		cBack: { value: c(pal.back) }, cBelly: { value: c(pal.belly) }, cTip: { value: c(pal.tip) }, cUnder: { value: c(pal.under) },
		cSkin: { value: c(pal.skin) }, cLight: { value: c(pal.light || pal.belly) }, cDark: { value: c(pal.dark || pal.under) },
		uMarkLight: { value: pal.markLight ?? 0.6 }, uMarkDark: { value: pal.markDark ?? 0.5 },
	};
}

// --------------------------------------------------------------------------------- base (skin) layer

export function makeFurBaseMaterial(maps, pal, opts = {}) {
	const m = new THREE.MeshPhysicalMaterial({ roughness: 0.75, sheen: 0.6, sheenRoughness: 0.6, sheenColor: new THREE.Color(pal.tip), specularIntensity: 0.4 });
	if (opts.normalMap) { m.normalMap = opts.normalMap; m.normalScale.set(1, 1); }
	const U = paletteUniforms(maps, pal);
	m.userData.uniforms = U;
	m.onBeforeCompile = (sh) => {
		Object.assign(sh.uniforms, U);
		sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec2 vFurUv;").replace("#include <uv_vertex>", "#include <uv_vertex>\nvFurUv = uv;");
		sh.fragmentShader = sh.fragmentShader
			.replace("#include <common>", "#include <common>\nvarying vec2 vFurUv;\n" + COMMON + "\nfloat gSkin; float gAO;")
			.replace("#include <map_fragment>", /* glsl */ `
				vec4 FA, FB;
				vec3 fc = furBaseColor(vFurUv, FA, FB);
				gSkin = smoothstep(0.15, 0.85, FA.a);
				gAO = FB.a;
				// under the fur the base reads as dense underfur: darker, desaturated
				vec3 under = mix(cUnder, fc, 0.6) * mix(0.6, 0.85, FA.g);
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
	m.customProgramCacheKey = () => "ratFurBase";
	return m;
}

// ------------------------------------------------------------------------------------------- shells

export function makeShellMaterial(maps, pal, opts) {
	const m = new THREE.MeshPhysicalMaterial({ roughness: 0.8, sheen: 0.3, sheenRoughness: 0.5, sheenColor: new THREE.Color(pal.tip), specularIntensity: 0.2, side: THREE.FrontSide });
	const U = {
		...paletteUniforms(maps, pal),
		uShells: { value: opts.shells },
		uLen: { value: opts.length ?? 0.0048 },
		uStrandSize: { value: opts.strandSpacing ?? 0.00024 },
		uClumpSize: { value: opts.clumpSpacing ?? 0.0016 },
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
				varying vec3 vBindNrm;`)
			.replace("#include <uv_vertex>", "#include <uv_vertex>\nvFurUv = uv; vBindPos = position; vBindNrm = normal;")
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
					transformed += normalize(dir) * L * h;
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
				uniform float uStrandSize, uClumpSize, uShells;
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
				vec3 baseCol = mix(cBack, cUnder, 0.15);
				#ifdef FUR_EAR
				baseCol = mix(cBack, cSkin, 0.35);
				#endif
				#else
				vec3 baseCol = furBaseColor(vFurUv, FA, FB);
				#endif
				float h = vH;
				if (FA.r < 0.03 || FA.a > 0.6) discard;
				// Strands and clumps are jittered points in 3D bind space, sampled in a thin slab around the
				// surface: uniform density with no dependence on UV islands (no seams).
				vec3 P = vBindPos, Nb = normalize(vBindNrm);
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
					float d = dot(t, t);
					if (d < bd) { bd2 = bd; bd = d; best = P + t; cRnd = r.z; } else if (d < bd2) bd2 = d;
				}
				float cl = FA.b;
				float k = clamp(cl * 0.9 * pow(h, 0.7), 0.0, 0.9);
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
				float slen = mix(0.7, 1.0, fract(srnd * 7.31)) * mix(0.8, 1.0, FA.g) * mix(1.0, 0.55, edge * edge * cl) * mix(0.85, 1.08, cRnd);
				float rad = 0.62 * pow(1.0 - smoothstep(0.0, slen, h), 0.7) * mix(0.75, 1.1, FA.g);
				if (h > slen || sd > rad) discard;
				gClumpEdge = edge; gClumpRnd = cRnd;
				gH = h / slen; gStrandRnd = srnd; gAO = FB.a;`)
			.replace("#include <map_fragment>", /* glsl */ `
				// colour along the strand: dark underfur root -> body colour -> agouti tip
				vec3 col = mix(cUnder, baseCol, smoothstep(0.05, 0.6, gH));
				col = mix(col, cTip, smoothstep(0.8, 1.0, gH) * 0.32 * (0.4 + 0.6 * FB.r));
				col *= (0.88 + 0.24 * fract(gStrandRnd * 13.7)) * (0.9 + 0.2 * gClumpRnd);
				// root occlusion + darker gaps between clumps (self-shadowing inside the coat)
				col *= mix(0.25, 1.0, pow(vH, 0.55)) * mix(0.55, 1.0, gAO) * mix(1.0, 0.72, gClumpEdge * (1.0 - vH));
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
					reflectedLight.directDiffuse += rimL * mix(diffuseColor.rgb, cTip, 0.5) * 0.9 * vH;
				}`);
	};
	if (opts.constant) { m.defines = opts.ear ? { FUR_CONST: "", FUR_EAR: "" } : { FUR_CONST: "" }; m.sheen = 0; m.specularIntensity = 0.05; }
	m.customProgramCacheKey = () => "ratFurShell" + (opts.constant ? "C" : "") + (opts.ear ? "E" : "");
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
		mesh, material: mat, tris: (keep.length / 3) * shells,
		update(t) { mat.userData.uniforms.uTime.value = t; },
	};
}
