// §25c LEAN render path (?render=lean): baked look, cheap lighting, one uber post pass.
//
//   statics   BAKED: unlit. Today: albedo × lightmap (MeshBasicMaterial). With the assets track's kitchen_lean.glb:
//             KHR_materials_unlit baked exit radiance × extras.lean.radiance_scale.
//   dynamics  Lambert (rats, props, held objects), lit by one SH9 LightProbe + the pendants; ONE shadow light (key).
//   window    rain.js samples the cached sky (backdrop) texture directly: no copy of the frame behind the glass.
//   frame     4× MSAA HDR target (no TAA), mipmapped after resolve; the sky is a cached half-res target.
//   post      one uber pass: tilt-shift (miniature blur from the mip chain, no depth), bloom from coarse mips
//             (quarter res and below, no extra passes), exposure, AgX, 3D LUT grade, vignette, dither.
//
// Interface: drop-in for Post as main.js uses it (render, setSize, setScale, params, key, background, glassLayer,
// bgRT, onRebuild, applyData, frame, scale, width, height, shadowCache).
import * as THREE from "three";
import { FullScreenQuad } from "three/addons/postprocessing/Pass.js";
import { makeGradeLUT } from "./grade.js";
import { settle } from "./matrices.js";
import { HEADER, AGX_GLSL, ShadowCache } from "./post.js";
import { SceneTarget } from "./scene_target.js";

const VERT = /* glsl */ `out vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;
const mat = (frag, uniforms) => new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false, glslVersion: THREE.GLSL3 });

const SKY_COPY = HEADER + /* glsl */ `uniform sampler2D tSrc; void main(){ outColor = vec4(safe(texture(tSrc, vUv).rgb), 1.0); }`;

// bloom source, once at quarter res (the size of mip 2): the four coarse-mip taps the uber pass used to take per
// full-res pixel. Sampled at its texel centres, mip 2 is exact and mips 3..5 are bilinear (smooth) as before; the uber
// pass then reads this with one bilinear tap and applies the threshold (the threshold is after the sum, so it stays exact).
const BLOOM = HEADER + /* glsl */ `
uniform sampler2D tColor;
uniform float maxLod;
vec3 at(vec2 uv, float lod){ return safe(textureLod(tColor, uv, lod).rgb); }
void main(){ outColor = vec4(at(vUv, 2.0) * 0.4 + at(vUv, 3.0) * 0.3 + at(vUv, 4.0) * 0.2 + at(vUv, min(5.0, maxLod)) * 0.1, 1.0); }`;

const UBER = HEADER + /* glsl */ `
uniform sampler2D tColor, tBloom;
uniform highp sampler3D tLut;
uniform vec3 wb;
uniform float exposure, bloom, vignette, frame, lutSize, lutMix, tiltY, tiltBand, tiltMax, maxLod;
uniform vec2 texel, aspect;
${AGX_GLSL}
vec3 at(vec2 uv, float lod){ return safe(textureLod(tColor, uv, lod).rgb); }
void main(){
	vec2 p = vUv - 0.5;
	// tilt-shift: sharp band around tiltY, blur grows above and below (a miniature lens, no depth needed)
	float b = smoothstep(tiltBand, tiltBand + 0.35, abs(vUv.y - tiltY)) * tiltMax;
	vec3 c;
	if (b < 0.05) c = at(vUv, 0.0);
	else {
		// 8 fixed taps in two rings, one lod finer than the blur. (Four taps turned by per-pixel noise made a flickering
		// comb of every strong edge in the blurred part: the window frames, the poster frames.)
		float lod = max(b - 1.0, 0.0);
		vec2 r = texel * exp2(b) * 0.72, e = r * vec2(0.924, 0.383), g = r * vec2(0.383, 0.924), h = r * 0.42;
		// one NaN/Inf guard on the average instead of one per tap (differs only where the frame already holds NaN/Inf)
		c = (textureLod(tColor, vUv + e, lod).rgb + textureLod(tColor, vUv - e, lod).rgb + textureLod(tColor, vUv + vec2(-g.x, g.y), lod).rgb + textureLod(tColor, vUv + vec2(g.x, -g.y), lod).rgb) * 0.125;
		c += (textureLod(tColor, vUv + vec2(h.x, h.y), lod).rgb + textureLod(tColor, vUv - vec2(h.x, h.y), lod).rgb + textureLod(tColor, vUv + vec2(-h.x, h.y), lod).rgb + textureLod(tColor, vUv + vec2(h.x, -h.y), lod).rgb) * 0.125;
		c = safe(c);
	}
	// bloom from the coarse mips (1/4, 1/8, 1/16, 1/32 res), summed once at quarter res (BLOOM)
	if (bloom > 0.0) c += max(texture(tBloom, vUv).rgb - 0.6, 0.0) * bloom;
	c *= exposure * wb;
	c = agx(c);
	vec3 enc = srgbEncode(c);
	vec3 lc = enc * ((lutSize - 1.0) / lutSize) + 0.5 / lutSize;
	enc = mix(enc, texture(tLut, lc).rgb, lutMix);
	float r2 = dot(p * aspect, p * aspect);
	enc *= 1.0 - vignette * smoothstep(0.1, 0.95, r2 * 1.6);
	enc += (ign(gl_FragCoord.xy + 31.0, frame) - 0.5) / 255.0;
	outColor = vec4(enc, 1.0);
}`;

// Bones: three works them out and sends them again for every pass that draws a rat, each time in the middle of that pass
// (see LeanPost.upload). While `once` is set, the first call in a frame does it and the others are no work.
const once = { frame: 0, on: false, live: new Set() }, boneUpdate = THREE.Skeleton.prototype.update;
THREE.Skeleton.prototype.update = function () {
	if (!once.on) return boneUpdate.call(this);
	this.asked = true; // (somebody draws with it; rig.js says so too, and passes this by while its bones have not moved)
	if (this.sentAt === once.frame) return;
	if (!once.live.has(this)) this.drawnAt = once.frame;
	this.sentAt = once.frame; once.live.add(this);
	boneUpdate.call(this);
};

export class LeanPost {
	constructor(renderer, scene, camera, quality) {
		this.renderer = renderer; this.scene = scene; this.camera = camera; this.q = quality;
		this.lean = true;
		this.params = {
			exposure: 1.0, bloom: 0.35, vignette: 0.42, lutMix: 1.0,
			tiltY: 0.46, tiltBand: 0.16, tiltMax: 2.6,
			// read by main.js (rain lod, rig focus) even though there is no depth DOF here
			focus: 1, fStop: 4, sensorHeight: 0.024, maxCocFrac: 0.028,
			enabled: { dof: false, taa: false, ao: false, bloom: true, haze: false, contact: false },
		};
		this.spots = []; this.points = []; this.key = null;
		this.frame = 0; this.resetHistory = true;
		this.scale = quality.scale; this.width = this.height = 1;
		this.batches = []; this.sent = new WeakMap(); // (gpu_batch.js's meshes; the version of each texture last sent)
		this.quad = new FullScreenQuad(null);
		const qp = new URLSearchParams(location.search);
		this.skyCopy = qp.get("skycopy") === "1";
		// look checks: pin the dither / tilt-shift tap rotation (else it depends on how many frames ran before a capture)
		if (qp.has("noiseframe")) this.noiseFrame = +qp.get("noiseframe") % 64;
		this.m = {
			sky: mat(SKY_COPY, { tSrc: { value: null } }),
			bloom: mat(BLOOM, { tColor: { value: null }, maxLod: { value: 6 } }),
			uber: mat(UBER, { tColor: { value: null }, tBloom: { value: null }, tLut: { value: makeGradeLUT(32) }, wb: { value: new THREE.Vector3(1, 1, 1) }, lutSize: { value: 32 }, lutMix: { value: 1 }, exposure: { value: 1 }, bloom: { value: 0.3 }, vignette: { value: 0.4 }, frame: { value: 0 }, tiltY: { value: 0.46 }, tiltBand: { value: 0.16 }, tiltMax: { value: 2.6 }, maxLod: { value: 6 }, texel: { value: new THREE.Vector2() }, aspect: { value: new THREE.Vector2(1, 1) } }),
		};
		this.format = qp.get("scenefmt") || ""; // "half": half floats, to compare
		this._build(2, 2);
		renderer.domElement.addEventListener("webglcontextrestored", () => { this.target = this.skyRT = this.bloomRT = null; this._build(this.width, this.height); }); // (three does not make the frame's framebuffer again; the old ones went with the old context)
		const sc = new URLSearchParams(location.search).get("shadowcache");
		this.shadowCache = sc !== "0" && renderer.capabilities.isWebGL2 ? new ShadowCache(renderer, scene) : null;
		if (this.shadowCache) this.shadowCache.keyOnly = false; // lean has only one shadow light anyway
	}
	_build(w, h) {
		this.dispose(true);
		this.width = w; this.height = h;
		this.target = new SceneTarget(this.renderer, w, h, this.q.msaa ?? (this.scale < 0.7 ? 2 : 4), this.format);
		this.sceneRT = this.target.rt;
		const ss = this.q.skyScale ?? 0.5;
		this.skyRT = new THREE.WebGLRenderTarget(Math.max(2, Math.round(w * ss)), Math.max(2, Math.round(h * ss)), { type: THREE.HalfFloatType, depthBuffer: true, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });
		// quarter res = mip 2 of sceneRT exactly (WebGL mip sizes floor), so its texel centres land on mip 2's
		this.bloomRT = new THREE.WebGLRenderTarget(Math.max(1, w >> 2), Math.max(1, h >> 2), { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
		this.bgRT = this.skyRT; // rain.js samples the backdrop directly (main.js hands it post.bgRT.texture)
		this.onRebuild?.(this.bgRT.texture);
		this.resetHistory = true;
		this._sky = null;
	}
	setSize(cssW, cssH, dpr) { this.cssW = cssW; this.cssH = cssH; this.dpr = dpr; this._apply(); }
	setScale(s) {
		const ns = Math.round(Math.min(1, Math.max(this.q.minScale, s)) * 20) / 20;
		if (ns === this.scale) return;
		this.scale = ns; this._apply();
	}
	_apply() {
		const w = Math.max(2, Math.round(this.cssW * this.dpr * this.scale)), h = Math.max(2, Math.round(this.cssH * this.dpr * this.scale));
		if (w !== this.width || h !== this.height) this._build(w, h);
	}
	applyData(data) {
		if (!data) return;
		for (const [k, val] of Object.entries(data.post || {})) {
			if (k === "whiteBalance") this.m.uber.uniforms.wb.value.set(...val);
			else if (k in this.params && typeof val === "number") this.params[k] = val;
		}
		for (const [k, val] of Object.entries(data.lean || {})) if (k in this.params && typeof val === "number") this.params[k] = val;
		if (data.grade) { this.m.uber.uniforms.tLut.value.dispose(); this.m.uber.uniforms.tLut.value = makeGradeLUT(32, data.grade); }
	}
	// Everything that changes from frame to frame goes to the GPU here, before the first pass that reads it. three sends a
	// texture when it first draws with it, so in the middle of a pass. On an iPhone that ends the pass: all samples of the
	// frame so far are written to memory and read back (some 75 MB at phone size, once for every rat in the picture).
	upload() {
		const { renderer } = this, send = (t) => { if (t && this.sent.get(t) !== t.version) { renderer.initTexture(t); this.sent.set(t, t.version); } };
		once.frame++;
		for (const s of once.live) {
			if (s.asked) { s.asked = false; s.drawnAt = once.frame; }
			if (once.frame - s.drawnAt > 30 || !s.boneTexture) { once.live.delete(s); continue; } // (gone, or out of sight)
			s.update(); s.asked = false;
			send(s.boneTexture);
		}
		for (const b of this.batches) {
			if (b._visibilityChanged) b.onBeforeRender(renderer, this.scene, this.camera, b.geometry, b.material); // (its list of what to draw)
			send(b._matricesTexture); send(b._indirectTexture);
		}
	}
	_pass(material, target) { this.quad.material = material; this.renderer.setRenderTarget(target); this.quad.render(this.renderer); }
	render() {
		const { renderer, scene, camera, params: P, m } = this;
		this.frame++;
		const f = this.frame;
		camera.updateMatrixWorld();
		camera.updateProjectionMatrix();
		settle(scene);
		once.on = true;
		this.preRender?.(); // gpu_batch: mirror source matrices / visibility into the batches, after this frame's matrices
		const mwau = scene.matrixWorldAutoUpdate;
		scene.matrixWorldAutoUpdate = false;
		if (this.shadowCache) this.shadowCache.key = this.key || null;
		const ac = renderer.autoClear;
		renderer.autoClear = false;
		renderer.setClearColor(0x000000, 1);
		// --- sky / backdrop: cached; re-rendered when the camera changes, else every skyEvery frames (water, rain)
		if (this.background) {
			const bc = this.background.camera;
			const sk = (this._sky ||= { f: -1e9, q: new THREE.Quaternion(), p: new THREE.Vector3(), fov: 0 });
			const every = this.q.skyEvery ?? 3;
			const moved = sk.fov !== camera.fov || sk.p.distanceToSquared(camera.position) > 1e-6 || Math.abs(sk.q.dot(camera.quaternion)) < 0.9999999;
			if (moved || f - sk.f >= every) {
				const n = bc.near, fa = bc.far;
				bc.projectionMatrix.copy(camera.projectionMatrix);
				const be = bc.projectionMatrix.elements;
				be[10] = -(fa + n) / (fa - n); be[14] = (-2 * fa * n) / (fa - n);
				bc.projectionMatrixInverse.copy(bc.projectionMatrix).invert();
				renderer.setRenderTarget(this.skyRT);
				renderer.clear();
				renderer.render(this.background.scene, bc);
				sk.f = f; sk.q.copy(camera.quaternion); sk.p.copy(camera.position); sk.fov = camera.fov;
			}
		}
		// --- the room, MSAA, glass included (the glass layer draws with everything else; rain sorts last)
		renderer.setRenderTarget(this.sceneRT);
		renderer.clear();
		// The far city is only ever seen through the window glass, and rain.js samples skyRT itself and writes the final,
		// opaque colour there: a full-screen copy of the sky into the frame behind it is never visible (pixel-identical
		// without it, all bookmarks). Kept only when there is no rain glass (rain.js failed) or with ?skycopy=1.
		if (this.background && (!this.glassLayer || this.skyCopy)) { m.sky.uniforms.tSrc.value = this.skyRT.texture; this.quad.material = m.sky; this.quad.render(renderer); renderer.clearDepth(); }
		const mask = camera.layers.mask;
		if (this.glassLayer) camera.layers.enable(this.glassLayer);
		renderer.render(scene, camera);
		this.target.finish(); // resolve + mip chain
		once.on = false;
		camera.layers.mask = mask;
		renderer.autoClear = ac;
		scene.matrixWorldAutoUpdate = mwau;
		// --- uber pass to the screen
		const u = m.uber.uniforms;
		u.tColor.value = this.sceneRT.texture;
		u.exposure.value = P.exposure; u.bloom.value = P.enabled.bloom ? P.bloom : 0; u.vignette.value = P.vignette; u.lutMix.value = P.lutMix;
		// tilt-shift strength follows the rig's f-stop (wide bookmarks: miniature; close-ups: shallow focus band)
		u.tiltY.value = P.tiltY; u.tiltBand.value = P.tiltBand; u.tiltMax.value = P.tiltMax * THREE.MathUtils.clamp(2.8 / Math.max(P.fStop, 1), 0.35, 1.4);
		u.frame.value = this.noiseFrame ?? f % 64;
		u.maxLod.value = Math.floor(Math.log2(Math.max(this.width, this.height)));
		if (u.bloom.value > 0) {
			m.bloom.uniforms.tColor.value = this.sceneRT.texture; m.bloom.uniforms.maxLod.value = u.maxLod.value;
			this._pass(m.bloom, this.bloomRT);
		}
		u.tBloom.value = this.bloomRT.texture;
		u.texel.value.set(1 / this.width, 1 / this.height);
		const a = this.cssW / this.cssH;
		u.aspect.value.set(a > 1 ? a : 1, a > 1 ? 1 : 1 / a);
		this._pass(m.uber, null);
		this.resetHistory = false;
	}
	dispose(keepMaterials) {
		this.target?.dispose(); this.skyRT?.dispose(); this.bloomRT?.dispose();
		if (!keepMaterials) Object.values(this.m).forEach((x) => x.dispose());
	}
}

// ---------------------------------------------------------------------------------------------------------------
// Materials. Converted once per source material (cache by uuid) so shared materials stay shared: few programs.
const _cache = new Map();
// (not userData.lean: the assets track's atlas materials carry extras.lean there)
const isLean = (m) => m?.userData?.leanConv;
function copyCommon(dst, m) {
	for (const k of ["name", "side", "transparent", "opacity", "alphaTest", "vertexColors", "depthWrite", "depthTest", "visible", "blending", "polygonOffset", "polygonOffsetFactor", "polygonOffsetUnits", "alphaToCoverage"]) if (k in m) dst[k] = m[k];
	dst.userData = { ...m.userData, leanConv: true, leanFrom: m.uuid };
	return dst;
}
function convert(m, opts) {
	if (!m || isLean(m)) return m;
	if (_cache.has(m.uuid)) return _cache.get(m.uuid);
	let out = m;
	// kept as-is: shader materials, glass (rain), FX, liquids, additive blends, and anything flagged userData.leanKeep.
	// Everything else is converted, which also drops its onBeforeCompile tweaks (lightmap specular, food shading):
	// in lean those looks come from the bake (assets track), not from per-material shader patches.
	const keep = m.isShaderMaterial || m.isRawShaderMaterial || /^(GLASS_window|FX_)/.test(m.name || "") || m.blending === THREE.AdditiveBlending || m.userData?.leanKeep;
	if (!keep && (m.isMeshStandardMaterial || m.isMeshPhongMaterial || m.isMeshLambertMaterial || m.isMeshToonMaterial)) {
		const emissive = m.emissive && (m.emissive.r + m.emissive.g + m.emissive.b) * (m.emissiveIntensity ?? 1) > 0.02;
		if (/^EMIT_/.test(m.name || "") || (emissive && !m.lightMap && !m.map)) {
			// emitters: flat emissive colour (unlit)
			out = copyCommon(new THREE.MeshBasicMaterial({ color: m.emissive.clone().multiplyScalar(m.emissiveIntensity ?? 1), map: m.emissiveMap || null }), m);
		} else if (m.lightMap) {
			// BAKED (today's assets): albedo × lightmap (decoded like the full path: 8-bit sqrt-encoded → rgb²·2) plus the
			// live pendants, which today's bake leaves out. No SH probe here: the lightmap already holds the bounce.
			// With the assets track's kitchen_lean.glb (KHR_materials_unlit, direct light baked in) these become unlit.
			const sqrt = /sqrt/.test(m.customProgramCacheKey?.() || "");
			out = copyCommon(new THREE.MeshLambertMaterial({ color: m.color, map: m.map, lightMap: m.lightMap, lightMapIntensity: m.lightMapIntensity ?? 1, emissive: m.emissive || new THREE.Color(0), emissiveMap: m.emissiveMap || null, emissiveIntensity: m.emissiveIntensity ?? 1 }), m);
			bakedPatch(out, sqrt);
			if ((m.metalness ?? 0) > 0.5 && m.name !== "BATCH_plain" && !m.metalnessMap) out.color = m.color.clone().multiplyScalar(0.22 + 0.25 * (m.roughness ?? 0.5)); // metals: no diffuse in PBR
		} else if (m.userData?.gltfExtensions?.KHR_materials_unlit || m.isMeshBasicMaterial) {
			out = m;
		} else {
			// dynamic: Lambert lit by the SH probe + pendants
			// (BATCH_plain: metalness is per vertex; atlas materials: metalness is in atlas_orm, the factor is 1)
			const metal = (m.metalness ?? 0) > 0.5 && m.name !== "BATCH_plain" && !m.metalnessMap;
			out = copyCommon(new THREE.MeshLambertMaterial({ color: m.color, map: m.map, emissive: m.emissive || new THREE.Color(0), emissiveMap: m.emissiveMap || null, emissiveIntensity: m.emissiveIntensity ?? 1, flatShading: !!m.flatShading }), m);
			// metals: their look is mostly reflection, which Lambert has none of (assets' env_spec later): a dark diffuse
			// stand-in instead of a white one
			if (metal) out.color = m.color.clone().multiplyScalar(0.22 + 0.25 * (m.roughness ?? 0.5));
			if (m.name === "LIQUID_wine") out.color = new THREE.Color("#4a0815"); // near black in the file (light through it did the rest): grey under plain pale glass
		}
	}
	if (out !== m) unify(out, m);
	_cache.set(m.uuid, out);
	return out;
}
// §25a programs: every converted material uses the same few shader variants. Double-sided everywhere, always a map
// (a 1×1 white sRGB texture when there is none), no flat shading, no emissive map. Liquids (transmission) become plain
// transparent Lambert.
let _white = null;
function whiteTex() {
	if (_white) return _white;
	_white = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1);
	_white.colorSpace = THREE.SRGBColorSpace;
	_white.needsUpdate = true;
	return _white;
}
function unify(out, src) {
	if (out.onBeforeCompile !== THREE.Material.prototype.onBeforeCompile) return; // the lightmap-patched (today's bake) variant
	out.side = THREE.DoubleSide;
	if (!out.map) out.map = whiteTex();
	if ("flatShading" in out) out.flatShading = false;
	if ("emissiveMap" in out) out.emissiveMap = null;
	if ((src.transmission ?? 0) > 0 || /^GLASS/.test(src.name || "")) { out.transparent = true; out.opacity = Math.min(out.opacity ?? 1, 0.45); out.depthWrite = false; }
}
const LM_SQRT = THREE.ShaderChunk.lights_fragment_maps.replace("lightMapTexel.rgb * lightMapIntensity", "lightMapTexel.rgb * lightMapTexel.rgb * 2.0 * lightMapIntensity");
const NO_PROBE = THREE.ShaderChunk.lights_fragment_begin.replace("irradiance += getLightProbeIrradiance( lightProbe, geometryNormal );", "");
function bakedPatch(m, sqrt) {
	m.onBeforeCompile = (sh) => {
		sh.fragmentShader = sh.fragmentShader.replace("#include <lights_fragment_begin>", NO_PROBE);
		if (sqrt) sh.fragmentShader = sh.fragmentShader.replace("#include <lights_fragment_maps>", LM_SQRT);
	};
	const key = `lean-baked-${sqrt ? "sqrt" : "lin"}`;
	m.customProgramCacheKey = () => key;
}
export function leanify(root, opts = {}) {
	let n = 0;
	const replaced = new Set();
	root?.traverse((o) => {
		if (!o.material) return;
		// BAKED_* (kitchen_lean.glb, KHR_materials_unlit): radiance = srgbToLinear(tex) × extras.lean.radiance_scale
		for (const m of [].concat(o.material)) if (/^BAKED_/.test(m?.name || "") && !m.userData.leanScaled) {
			m.color.setScalar(m.userData.lean?.radiance_scale ?? opts.radianceScale ?? 3.0);
			m.userData.leanScaled = true; m.userData.lean = { ...(m.userData.lean || {}), kind: "baked" };
			m.side = THREE.DoubleSide; m.flatShading = false; // (glTF sets flatShading without normals: unlit ignores it, but it splits a program)
		}
		// the poster cover glass (a Physical reflection layer) is dropped in lean: one program less, the print reads cleaner
		if (/^GLASS_poster/.test(o.material.name || "")) { o.visible = false; o.userData.leanDrop = true; return; }
		// rats (skinned) keep their own material: one shared program carries their per-variant colours
		if (o.isSkinnedMesh) return;
		if (Array.isArray(o.material)) o.material = o.material.map((m) => { const c = convert(m, opts); if (c !== m) { n++; replaced.add(m); } return c; });
		else { const c = convert(o.material, opts); if (c !== o.material) { replaced.add(o.material); o.material = c; n++; } }
		// MeshDepthMaterial etc. stay three's own; custom depth materials survive the swap
	});
	// transparent double-sided materials draw in ONE pass (three's two-pass back/front split compiles a second,
	// flipSided program per material: 5+ programs for the glass, liquids and blends)
	root?.traverse((o) => { for (const m of [].concat(o.material || [])) if (m?.transparent && m.side === THREE.DoubleSide) m.forceSinglePass = true; });
	// dropped meshes leave the graph (a hidden mesh would still be compiled by the precompile pass)
	const drop = [];
	root?.traverse((o) => { if (o.userData.leanDrop) drop.push(o); });
	for (const o of drop) o.removeFromParent();
	// release the full-path programs (textures are shared with the lean copies and stay)
	for (const m of replaced) m.dispose();
	return n;
}

// Lights: keep the pendants (spots) + live points; ONE shadow light (the key pendant), no rect-area lights (and no
// LTC table); add an SH9 probe captured from the room as it renders today (later: assets/env/env.json sh9).
export function leanLights(scene, lights, keyTarget = new THREE.Vector3(0.22, 0.98, -0.4)) {
	let key = null, best = Infinity;
	for (const l of lights.spots) { const d = l.position.distanceToSquared(keyTarget); if (d < best) { best = d; key = l; } }
	// no shadow maps in lean (blobShadows instead: the unlit bake can't receive them); the key still drives look-dev
	for (const l of lights.spots) l.castShadow = false;
	scene.traverse((o) => { if (o.isRectAreaLight || o.isHemisphereLight) o.visible = false; });
	return key;
}
// SH9 from an equirect HDR DataTexture (the room probe), projected on the CPU in a few ms. No cube render: that
// compiled every full-path material a second time just for the capture.
export function shFromEquirect(tex, intensity = 1) {
	const sh = new THREE.SphericalHarmonics3();
	const img = tex?.image;
	if (!img?.data) return null;
	const { width: W, height: H, data } = img;
	const ch = data.length / (W * H);
	const half = tex.type === THREE.HalfFloatType || data instanceof Uint16Array;
	const rd = (i) => (half ? THREE.DataUtils.fromHalfFloat(data[i]) : data[i]);
	const step = Math.max(1, Math.floor(W / 128));
	const dir = new THREE.Vector3(), col = new THREE.Color(), basis = new Array(9);
	let wsum = 0;
	for (let y = 0; y < H; y += step) {
		const v = (y + 0.5) / H, th = v * Math.PI, st = Math.sin(th);
		for (let x = 0; x < W; x += step) {
			const u = (x + 0.5) / W, ph = u * 2 * Math.PI;
			// three's equirect convention (equirectUv): u = atan(dir.z, dir.x) / 2π + 0.5, v = asin(dir.y) / π + 0.5, flipY
			const phi = ph - Math.PI;
			dir.set(Math.cos(phi) * st, Math.cos(th), Math.sin(phi) * st);
			if (tex.flipY === false) dir.y = -dir.y;
			const i = (y * W + x) * ch;
			col.setRGB(rd(i), rd(i + 1), rd(i + 2));
			THREE.SphericalHarmonics3.getBasisAt(dir, basis);
			for (let k = 0; k < 9; k++) { sh.coefficients[k].x += basis[k] * col.r * st; sh.coefficients[k].y += basis[k] * col.g * st; sh.coefficients[k].z += basis[k] * col.b * st; }
			wsum += st;
		}
	}
	const norm = (4 * Math.PI) / wsum * intensity;
	for (const c of sh.coefficients) c.multiplyScalar(norm);
	return sh;
}
export function addProbe(scene, { sh9 = null, intensity = 1 } = {}) {
	const probe = new THREE.LightProbe();
	probe.name = "lean_probe";
	if (sh9?.length) probe.sh.fromArray(sh9.flat());
	else { const sh = shFromEquirect(scene.userData.envEquirect, scene.environmentIntensity ?? 1); if (sh) probe.sh.copy(sh); else probe.sh.coefficients[0].set(0.25, 0.2, 0.16); }
	probe.intensity = intensity;
	scene.add(probe);
	return probe;
}

// §25c blob shadows (lean): one soft dark disc under each rat, ONE instanced draw for all of them. The baked room is
// unlit, so a shadow map would never land on it; the bake already holds the static shadows.
// getRoots() -> Object3D[]; ground(x, z, yFrom) -> support height or null (optional): the blob sits on the support under
// the object and shrinks as the object rises off it (gone above `lift`), so a held or tossed object leaves no disc in mid-air.
export function blobShadows(scene, getRoots, { max = 32, opacity = 0.7, ground = null, lift = 0.06, skip = null } = {}) {
	const cv = document.createElement("canvas");
	cv.width = cv.height = 64;
	const g = cv.getContext("2d");
	const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
	gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.45, "rgba(255,255,255,0.6)"); gr.addColorStop(1, "rgba(255,255,255,0)");
	g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
	const tex = new THREE.CanvasTexture(cv);
	const mat = new THREE.MeshBasicMaterial({ name: "lean_blob", map: tex, color: 0x000000, transparent: true, opacity, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
	mat.userData.leanConv = true;
	const geo = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2);
	const im = new THREE.InstancedMesh(geo, mat, max);
	im.name = "lean_blob_shadows";
	im.frustumCulled = false;
	im.renderOrder = 1;
	im.count = 0;
	scene.add(im);
	const box = new THREE.Box3(), bb = new THREE.Box3(), size = new THREE.Vector3(), m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), sc = new THREE.Vector3();
	// visible meshes only: director holders also carry their hidden state variants
	const visBox = (o) => { box.makeEmpty(); const walk = (n) => { if (!n.visible) return; if (n.isMesh && n.geometry && n.material !== mat) { if (!n.geometry.boundingBox) n.geometry.computeBoundingBox(); bb.copy(n.geometry.boundingBox).applyMatrix4(n.matrixWorld); box.union(bb); } for (const c of n.children) walk(c); }; walk(o); return box; };
	return {
		mesh: im,
		update() {
			let n = 0;
			for (const o of getRoots()) {
				if (n >= max || !o?.visible || !o.parent) continue;
				visBox(o);
				if (box.isEmpty()) continue;
				box.getSize(size);
				if (Math.max(size.x, size.z) < 0.006) continue; // shrunk to nothing (eggs not cooked yet): it left a smudge on its empty plate
				if (size.y < 0.012 && Math.max(size.x, size.z) > 0.08) continue; // a flat plate: the disc, 8 mm up, lay on top of it like a stain
				let r = Math.max(size.x, size.z) * 0.62 + 0.02, y = box.min.y;
				const cx = (box.min.x + box.max.x) / 2, cz = (box.min.z + box.max.z) / 2;
				if (ground) {
					const g = ground(cx, cz, box.min.y + 0.01);
					if (g != null && skip?.(cx, cz, g)) continue;
					if (g != null && g > -1) { const gap = Math.max(0, box.min.y - g); if (gap > lift) continue; r *= 1 - 0.6 * (gap / lift); y = Math.min(y, g); }
				}
				p.set(cx, y + 0.008, cz); // 8 mm: the drawn counter top sits a few mm above the collision surface, which buried the disc
				m.compose(p, q, sc.set(r, 1, r));
				im.setMatrixAt(n++, m);
			}
			im.count = n;
			im.instanceMatrix.needsUpdate = true;
		},
	};
}
