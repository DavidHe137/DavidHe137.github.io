/**
 * backdrop_ref.js: reference runtime for the layered skyline backdrop (assets track, backdrop unit; SPEC §25b, §25c).
 * Self-contained (no imports): the engine copies it into src/ and wires it behind ?render=lean.
 *
 *   import { createBackdrop } from "./backdrop_ref.js";
 *   const json = await (await fetch("/assets/backdrop/backdrop.json")).json();
 *   const bd = createBackdrop({ json, THREE, baseUrl: "/assets/backdrop/" });   // loader: omit (an ImageBitmapLoader with
 *                                     // premultiplyAlpha "none" is made; a TextureLoader also works)
 *   skyScene.add(bd.object);          // the engine's FAR scene (near 5, far 9000), drawn before the interior
 *   await bd.ready;                   // optional: resolves when every texture is loaded (layers stay hidden until then)
 *   bd.update(t);                     // per frame; t in seconds; everything is closed-form in t (?t= shots are exact)
 *   bd.setExposure(x);                // scalar on all radiance, like skyline.setExposure
 *   bd.dispose();
 *
 * Returns { object, update(t), setExposure(x), uniforms, ready, dispose() }.
 *   uniforms (shared by every layer): uTime, uExposure (1), uTint (vec3, 1,1,1), uTwinkle (fraction of emissive cells that
 *   flicker, 0.04), uShimmer (water ripple strength, 1), uRain (0..1: how much the additive rain veil is broken
 *   into falling streaks; 0 = static veil).
 *
 * Input textures: STRAIGHT alpha, linear = srgbToLinear(texel) * radiance_scale (decoded here; load as NoColorSpace).
 * Output: linear HDR radiance (premultiplied in the shader, blend ONE / ONE_MINUS_SRC_ALPHA), same units as the 3D skyline (src/world/skyline.js) before the engine's
 * exposure and grade; no tonemapping or colour-space chunk. Each layer is a static mesh (sphere section at depth_m around the
 * bake origin, or the river plane), drawn back to front by renderOrder (sky 90, then 91..) with depthTest/depthWrite off, so it
 * never fights the interior (which the engine renders after clearDepth()). 6 draw calls (sky, far+sky, water, mid,
 * near, additive rain veil), 7 textures, ~5k triangles.
 * Parallax is real (each layer sits at its true median distance) for any camera near the origin.
 * NaN guard: decode clamps texels to [0,1] (no division anywhere) and every output is min()'d to 6e4 (half-float max), so no Inf/NaN can reach bloom/TAA.
 * Data contract: assets/backdrop/backdrop.json (written by tools/skyline/backdrop_bake.mjs); notes: docs/agent-notes/assets-backdrop.md.
 */
const D2R = Math.PI / 180;

const VS = /* glsl */ `
varying vec2 vUv;
void main() {
	vUv = uv;
	gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}
`;

const FS = /* glsl */ `
precision highp float;
uniform sampler2D tColor;
uniform sampler2D tMask;
uniform vec4 uMaskSel;      // which mask channel this layer reads (all zero: none)
uniform float uK;           // radiance_scale (backdrop.json, top level)
uniform float uKind;        // 0 sky, 1 content, 2 water, 4 additive veil
uniform float uOpaque;
uniform vec2 uSize;         // colour texture size (px)
uniform float uTime, uExposure, uTwinkle, uShimmer, uRain;
uniform vec3 uTint;
varying vec2 vUv;

float h21(vec2 p) { vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
// thin slanted rain streaks in layer pixel space (shared by every content layer and the veil: same (az, el) grid)
float rainStreak(vec2 p, float t, float keep) {
	p.x += p.y * 0.2;                                   // wind slant
	float ci = floor(p.x / 3.0);
	float hc = h21(vec2(ci, 3.1)), hd = h21(vec2(ci, 8.7));
	float fx = abs(fract(p.x / 3.0) - 0.5 - (hd - 0.5) * 0.6) * 3.0;      // px from the streak axis
	float len = 14.0 + 22.0 * hd;
	float seg = mod(p.y + t * (260.0 + 160.0 * hc) + hc * 977.0, 70.0 + 160.0 * hd);
	return (1.0 - smoothstep(0.25, 0.9, fx)) * smoothstep(0.0, 5.0, seg) * (1.0 - smoothstep(len - 8.0, len, seg)) * step(1.0 - keep, hc);
}
vec3 dec(vec3 b) {   // backdrop.json encoding: linear = srgbToLinear(texel) * radiance_scale
	b = clamp(b, 0.0, 1.0);
	vec3 lo = b / 12.92, hi = pow((b + 0.055) / 1.055, vec3(2.4));
	return mix(lo, hi, step(vec3(0.04045), b)) * uK;
}

void main() {
	vec2 uv = vUv;
	float t = uTime;
	float wmask = 0.0;
	if (uKind > 1.5 && uKind < 2.5) {
		// water: reflections wobble sideways (rows ripple at different phases) and streaks flicker, weighted by the shimmer mask
		wmask = dot(texture2D(tMask, uv), uMaskSel);
		float row = uv.y * uSize.y;
		float wob = sin(row * 0.73 + t * 1.9 + 3.0 * sin(uv.x * 37.0 + t * 0.31)) + 0.6 * sin(row * 1.91 - t * 2.7 + uv.x * 91.0);
		uv.x += uShimmer * wmask * wob * 0.9 / uSize.x;
	}
	vec4 c = texture2D(tColor, uv);
	vec3 L = dec(c.rgb);
	float a = uOpaque > 0.5 ? 1.0 : c.a;
	if (uKind > 3.5) {
		// additive veil (time-averaged far rain field): re-break it into falling streaks so lamp rain cones sparkle
		vec2 p = vUv * uSize * 4.0;                       // the veil is stored at 1/4 of the content density
		float s = max(rainStreak(p, t, 0.55), rainStreak(p + vec2(1.5, 37.0), t * 1.13, 0.55));
		L *= mix(1.0, 0.25 + 2.6 * s, clamp(uRain, 0.0, 1.0));
		gl_FragColor = vec4(min(L * uTint * uExposure, vec3(6e4)), 0.0);
		return;
	}
	if (uKind > 1.5 && uKind < 2.5) {
		float n = h21(vec2(floor(uv.x * uSize.x * 0.5), floor(uv.y * uSize.y) + floor(t * 6.0)));
		L *= 1.0 + uShimmer * wmask * (n - 0.5) * 0.5;
	} else if (uKind > 0.5) {
		// twinkle: a few % of emissive mask cells (2x2 px) switch slowly on/off or flicker like a TV; deterministic in t
		float e = dot(texture2D(tMask, vUv), uMaskSel);
		if (e > 0.02) {
			vec2 cell = floor(vUv * uSize * 0.5);
			float h = h21(cell), h2 = h21(cell + 17.3);
			if (h < uTwinkle) {
				float f;
				if (h2 < 0.7) f = step(0.35, fract(t / (14.0 + 40.0 * h2) + h * 9.1));            // lights going off and on
				else f = 0.75 + 0.25 * sin(t * (7.0 + 9.0 * h2) + 13.0 * h) * sin(t * 2.3 + h * 50.0); // TV flicker
				L *= mix(1.0, f, e);
			}
		}
	}
	L = min(L * uTint * uExposure, vec3(6e4));
	gl_FragColor = vec4(L * a, a);   // straight alpha in the texture; premultiplied here (blend ONE, ONE_MINUS_SRC_ALPHA)
}
`;

function buildGeometry(THREE, json, layer, origin, segs) {
	const sf = layer.surface, F = json.projection.frame, r4 = layer.uvRect;
	const az0 = F.az_deg[0] + (F.az_deg[1] - F.az_deg[0]) * r4[0], az1 = F.az_deg[0] + (F.az_deg[1] - F.az_deg[0]) * r4[2];
	const el0 = F.el_deg[0] + (F.el_deg[1] - F.el_deg[0]) * r4[1], el1 = F.el_deg[0] + (F.el_deg[1] - F.el_deg[0]) * r4[3];
	const nx = Math.max(4, Math.ceil(((az1 - az0) / 360) * segs)), ny = Math.max(4, Math.ceil(((el1 - el0) / 180) * segs * 0.5));
	const pos = [], uv = [], idx = [];
	for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
		const u = i / nx, v = j / ny;
		const az = (az0 + (az1 - az0) * u) * D2R, el = (el0 + (el1 - el0) * v) * D2R;
		const d = [Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)];
		let r;
		if (sf.type === "plane_y") {
			const dy = sf.y_m - origin[1];
			r = d[1] < -1e-4 ? Math.min(dy / d[1], sf.max_dist_m) : sf.max_dist_m;
		} else r = sf.radius_m;
		pos.push(origin[0] + d[0] * r, origin[1] + d[1] * r, origin[2] + d[2] * r);
		uv.push(u, v);
	}
	for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
		const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, e = c + 1;
		idx.push(a, c, b, b, c, e);
	}
	const g = new THREE.BufferGeometry();
	g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
	g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
	g.setIndex(idx);
	g.computeBoundingSphere();
	return g;
}

export function createBackdrop({ json, THREE, loader = null, baseUrl = "/assets/backdrop/", exposure = 1, segments = 160 } = {}) {
	// ImageBitmapLoader with premultiplyAlpha "none": keeps straight colour exact at low alpha (an <img> upload is decoded
	// premultiplied, then un-premultiplied by WebGL). flipY happens at decode (ImageBitmap ignores tex.flipY).
	if (!loader) {
		if (typeof createImageBitmap === "function" && THREE.ImageBitmapLoader) loader = new THREE.ImageBitmapLoader().setOptions({ imageOrientation: "flipY", premultiplyAlpha: "none", colorSpaceConversion: "none" });
		else loader = new THREE.TextureLoader();
	}
	const isBitmap = !!loader.setOptions;
	const uniforms = {
		uTime: { value: 0 }, uExposure: { value: exposure }, uTint: { value: new THREE.Vector3(1, 1, 1) },
		uTwinkle: { value: 0.04 }, uShimmer: { value: 1 }, uRain: { value: 1 },
	};
	const object = new THREE.Group();
	object.name = "backdrop";
	const origin = json.projection.origin_m;
	const textures = new Map();
	const load = (file) => {
		if (!textures.has(file)) textures.set(file, new Promise((res) => {
			loader.load(baseUrl + file, (img) => {
				const tex = isBitmap ? new THREE.Texture(img) : img;
				if (isBitmap) tex.flipY = false;
				tex.colorSpace = THREE.NoColorSpace;   // decoded in the shader (backdrop.json "encoding")
				tex.generateMipmaps = true;
				tex.minFilter = THREE.LinearMipmapLinearFilter;
				tex.magFilter = THREE.LinearFilter;
				tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
				tex.premultiplyAlpha = false;
				tex.needsUpdate = true;
				res(tex);
			}, undefined, (e) => { console.warn("[backdrop] missing", file, e?.message || e); res(null); });
		}));
		return textures.get(file);
	};
	const dummy = new THREE.DataTexture(new Uint8Array(4), 1, 1);
	dummy.needsUpdate = true;
	const order = json.draw_order || json.layers.map((l) => l.name);
	const mats = [], waits = [];
	order.forEach((name, i) => {
		const layer = json.layers.find((l) => l.name === name);
		if (!layer) return;
		const kind = name === "sky" ? 0 : layer.blend === "additive" ? 4 : layer.animated === "water" ? 2 : 1;
		const sel = new THREE.Vector4();
		const ch = layer.masks?.channel;
		if (ch) sel.setComponent("rgba".indexOf(ch), 1);
		const mat = new THREE.ShaderMaterial({
			uniforms: {
				...uniforms,
				tColor: { value: dummy }, tMask: { value: dummy }, uMaskSel: { value: sel }, uK: { value: layer.radiance_scale ?? json.radiance_scale }, uOpaque: { value: layer.blend === "opaque" ? 1 : 0 },
				uKind: { value: kind }, uSize: { value: new THREE.Vector2(...layer.size) },
			},
			vertexShader: VS, fragmentShader: FS,
			transparent: true, depthTest: false, depthWrite: false, side: THREE.DoubleSide,
			// straight alpha "over"; the additive veil outputs alpha 0 with src factor ONE via premultiplying in the shader
			blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
			blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor,
			fog: false, toneMapped: false,
		});
		mats.push(mat);
		const mesh = new THREE.Mesh(buildGeometry(THREE, json, layer, origin, segments), mat);
		mesh.name = `backdrop_${name}`;
		mesh.renderOrder = 90 + i;
		mesh.frustumCulled = false;
		mesh.visible = false;
		object.add(mesh);
		waits.push(Promise.all([load(layer.file), ch ? load(layer.masks.file) : null]).then(([c, m]) => {
			if (!c) return;
			mat.uniforms.tColor.value = c;
			if (m) mat.uniforms.tMask.value = m;
			mesh.visible = true;
		}));
	});
	const ready = Promise.all(waits);
	return {
		object,
		uniforms,
		ready,
		update(t) { uniforms.uTime.value = Number.isFinite(t) ? t : 0; },
		setExposure(x) { uniforms.uExposure.value = x; },
		dispose() {
			object.traverse((o) => o.geometry?.dispose());
			mats.forEach((m) => m.dispose());
			dummy.dispose();
			for (const p of textures.values()) p.then((t) => { t?.image?.close?.(); t?.dispose(); });
		},
	};
}

// ---------------------------------------------------------------------------------------------------------------
// Engine surface (§25c lean path): same shape as src/world/skyline.js createSkyline(), so main.js can swap it in.
// Copied from tools/skyline/backdrop_ref.js (assets track, reference runtime); re-copy when that changes.
export async function createSkyline({ THREE, exposure = 1, url = "/assets/backdrop/backdrop.json" } = {}) {
	const json = await (await fetch(url)).json();
	const bd = createBackdrop({ json, THREE, baseUrl: url.replace(/[^/]*$/, ""), exposure });
	await bd.ready;
	return { ...bd, backdrop: true, update: (t) => bd.update(t) };
}
