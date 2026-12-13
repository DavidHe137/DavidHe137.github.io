// Falling rain in the far scene (owner: skyline water/sky unit).
//
//   import { createRainfall } from "./skyline_rainfall.js";
//   const rain = createRainfall({ THREE, uniforms, lights, quality });   // uniforms: the shared skyline uniforms object
//   farScene.add(rain.object);   rain.update(t);                        // deterministic in t
//
// ctx: THREE (module), uniforms (skyline's shared uniforms: uTime, uExposure, uPxScale, uViewport, uReflect, uR0, uRmax...),
//      lights (optional: the skyline "lights" THREE.Points; the brightest lamps within ~220 m light the drops),
//      quality "high"|"medium"|"low", anchor (optional THREE.Vector3, default the kitchen window (-0.8, 1.5, -1)).
//
// What it draws: one instanced quad per streak (motion-blurred drop, ~1/20 s shutter, varied) in a world-fixed wedge outside the
// window, 5-200 m out, log-distributed in distance so every depth octave gets the same share. Brightness is forward-
// scattered light: the lit backdrop behind each drop (rainBackdrop(), the city band) plus up to 24 nearby lamps with a
// Henyey-Greenstein lobe. Against the dark sky the streaks vanish; in front of lamps, lit windows and the river glow they
// read. Additive, no depth write, depth-tested against the far scene. renderOrder 104 (after the lights).
import { COMMON } from "./skyline_common.js";
import { NEAR_LAMPS, NEAR_LAMP_COUNT } from "./skyline_near.js";   // the near unit's generated DUMBO lamp table (LP/LC, read-only)

const COUNT = { high: 44000, medium: 26000, low: 12000 };
const NL = 24;

const RAIN_VS = /* glsl */ `
${COMMON}
${NEAR_LAMPS.replace(/\bNL\b/g, 'NEAR_NL')}
#define NL ${NL}
attribute vec4 aSeed;            // 4 uniform randoms per drop
#ifdef LAMP_RAIN
attribute float aLamp;           // index into the near lamp table
#endif
uniform vec3 uAnchor;
uniform vec4 uLampP[NL];         // xyz world position, w = intensity scale
uniform vec3 uLampC[NL];
uniform float uRainOn;            // local multiplier (setIntensity); the weather's W_RAIN drives count and brightness
uniform float uBackK;
uniform float uLampK;
uniform float uNearK;
varying vec3 vCol;
varying vec2 vQ;                 // x: across the streak (-1..1), y: along (0..1)
varying float vW;                // streak half width in px (for AA)
#include <common>
#include <logdepthbuf_pars_vertex>
void main() {
	float speed = 5.2 + 2.6 * aSeed.z + 1.2 * clamp(W_RAIN - 1.0, 0.0, 2.0);   // m/s; bigger drops in heavier rain
	vec3 wind = vec3(W_WIND.x + (fract(aSeed.w * 71.3) - 0.5) * 1.4, 0.0, W_WIND.y);   // m/s, slant, +-5 deg gusting
#ifdef LAMP_RAIN
	// ---- a dense little column of drops around one near-field lamp: the cone of lit rain under a street lamp
	vec4 lpL = LP[int(aLamp + 0.5)];
	bool lampOk = LC[int(aLamp + 0.5)].w < 1.5;
	float rr = 4.5 * sqrt(aSeed.x), ang = aSeed.y * 6.2831853;
	float yTop = lpL.y + 2.5;
	float H = 8.5;
	float ph = fract(aSeed.w * 13.37 - uTime * speed / H);
	float fall = (1.0 - ph) * H;
	vec3 p = vec3(lpL.x + cos(ang) * rr, yTop - fall, lpL.z + sin(ang) * rr) + wind * (fall / speed - 0.5 * H / speed);
	float r = length(p.xz - uAnchor.xz);
#else
	bool lampOk = true;
	// ---- where is this drop (world-fixed wedge in front of the window, toward -Z)
	float r = 5.0 * pow(40.0, aSeed.x);                     // 5..200 m, log-uniform
	float az = (aSeed.y - 0.5) * 2.0 * 1.25;                // +-72 deg about -Z
	// vertical extent: from just above the river/streets (the lamps and lanterns are down there) up into the view cone
	float yTop = uAnchor.y + 8.0 + 0.32 * r;
	float H = yTop - (WATER_Y + 1.0);
	float ph = fract(aSeed.w * 13.37 - uTime * speed / H);  // 1 -> 0 as it falls
	vec3 base = uAnchor + vec3(sin(az) * r, 0.0, -cos(az) * r);
	float fall = (1.0 - ph) * H;                            // metres fallen this cycle
	vec3 p = vec3(base.x, yTop - fall, base.z) + wind * (fall / speed);
#endif
	// motion blur over the shutter: the streak runs from p to p - v * shutter
	vec3 vel = vec3(wind.x, -speed, wind.z);
	float shutter = (1.0 / 20.0) * (0.6 + 0.8 * fract(aSeed.z * 53.7 + aSeed.y * 7.1));   // length varies +-40%
#ifdef LAMP_RAIN
	shutter *= 2.5;   // lamp-lit drops read as long bright strokes (a longer effective exposure), not dotty 'snow'
#endif
	vec3 p0 = p, p1 = p - vel * shutter;
	// ---- screen-space ribbon
	vec4 c0 = projectionMatrix * viewMatrix * vec4(p0, 1.0);
	vec4 c1 = projectionMatrix * viewMatrix * vec4(p1, 1.0);
	float dist = length(p - cameraPosition);
	vec2 s0 = c0.xy / c0.w * uViewport * 0.5, s1 = c1.xy / c1.w * uViewport * 0.5;
	vec2 dir = s1 - s0; float len = length(dir); dir = len > 1e-4 ? dir / len : vec2(0.0, -1.0);
	vec2 nrm = vec2(-dir.y, dir.x);
	float wTrue = 0.0011 * uPxScale / dist;                 // a ~1 mm drop, in px
	// near drops are out of focus (the lens focuses on the city): a soft, wide, faint streak; energy is conserved below
	float defocus = 0.0035 * uPxScale / dist * smoothstep(40.0, 8.0, dist);
	float w = max(max(wTrue, 0.85), defocus);
	float cover = min(max(wTrue, 0.85 * min(wTrue * 3.0, 1.0)) / w, 1.0);
	// a streak shorter than ~2 px becomes a dot whose energy is spread: keep total energy ~ length * width
	float lenPx = max(len, 1.5);
	vec2 q = position.xy;                                   // x in [-1, 1] across, y in [0, 1] along
	vec4 cp = mix(c0, c1, q.y);
	cp.xy += (nrm * q.x * (w + 1.0) + dir * (q.y - 0.5) * (lenPx - len)) / (uViewport * 0.5) * cp.w;
	gl_Position = c0.w > 0.0 && c1.w > 0.0 && dist > 4.0 && lampOk ? cp : vec4(2.0, 2.0, 2.0, 1.0);
	vQ = vec2(q.x * (w + 1.0), q.y);
	vW = w;
	// ---- forward-scattered light on the drop
	vec3 V = normalize(p - cameraPosition);
	// light coming from the backdrop behind the drop (forward lobe ~ the backdrop itself)
	vec3 L = rainBackdrop(V) * uBackK;
	// nearby lamps: irradiance * Henyey-Greenstein phase (g = 0.75) toward the camera
	for (int i = 0; i < NL; i++) {
		vec4 lp = uLampP[i];
		if (lp.w <= 0.0) continue;
		vec3 dl = p - lp.xyz;
		float d2 = dot(dl, dl) + 1.0;
		float cosT = -dot(dl, V) * inversesqrt(d2);           // cos of the angle between light->drop and drop->camera
		const float g = 0.75;
		float hg = (1.0 - g * g) / pow(1.0 + g * g - 2.0 * g * cosT, 1.5) * 0.0796;
		// street lamps throw their light down and out: drops above the lamp head see little of it
		float down = 0.12 + 0.88 * smoothstep(-0.3, 0.4, -dl.y * inversesqrt(d2));
		L += uLampC[i] * lp.w * uLampK * hg * down / d2 * smoothstep(28.0, 8.0, sqrt(d2));
	}
	// the DUMBO near-field lamps (street luminaires, wall lamps, park lanterns): same forward-scatter model, with each
	// lamp's own emission shape; LP.w is the lamp's reach (m)
	for (int i = 0; i < NEAR_NL; i++) {
		vec4 lp = LP[i]; vec4 lc = LC[i];
		if (lc.w > 1.5) continue;                              // interior/skylight glows don't light the rain outside
		vec3 dl = p - lp.xyz;
		float d2 = dot(dl, dl) + 0.5;
		float rng = min(lp.w * 0.4, 14.0);
		if (d2 > rng * rng) continue;
		float inv = inversesqrt(d2);
		float cosT = -dot(dl, V) * inv;
		const float g = 0.75;
		float hg = (1.0 - g * g) / pow(1.0 + g * g - 2.0 * g * cosT, 1.5) * 0.0796;
		float ly = -dl.y * inv;                                // >0: drop is below the lamp
		float shape = lc.w < 0.5 ? 0.08 + 0.92 * smoothstep(-0.1, 0.6, ly) : 0.3 + 0.7 * smoothstep(-0.3, 0.5, ly);
#ifdef LAMP_RAIN
		float kNear = uNearK;
#else
		float kNear = uNearK * 0.2;   // the sparse wide field: lamp light only as a hint (full cones come from rainfall_lamps)
#endif
		L += lc.rgb * kNear * hg * shape / d2 * (1.0 - smoothstep(rng * 0.5, rng, sqrt(d2)));
	}
	// a drop covers a tiny solid angle: radiance of the streak relative to its backdrop. Faint at distance (sub-pixel
	// coverage, haze) and fading in the last metres so near drops don't pop at the camera.
	float hz = hazeAmount(dist, p.y);
	// per-drop variety (drop size, how squarely it catches the light) and near drops fade: they're bokeh-soft at 5-15 m
	float var = 0.25 + 0.75 * fract(aSeed.w * 37.1 + aSeed.x * 11.3);
	float amp = 0.05 * var * sqrt(cover) * (1.0 - hz) * smoothstep(5.0, 12.0, dist) * (1.0 - smoothstep(110.0, 200.0, r)) * (1.0 - 0.85 * smoothstep(45.0, 150.0, dist));   // distant rain is haze (rainCurtain), not lines
	// shorter-than-blur streaks: energy spread over lenPx
	amp *= min(len / lenPx + 0.25, 1.0);
	// weather: light rain shows a fraction of the drops; heavier rain shows all of them, brighter
	float shown = step(fract(aSeed.w * 91.7 + aSeed.y * 3.1), W_RAIN);
	vCol = L * amp * uRainOn * shown * sqrt(max(W_RAIN, 1.0));
	if (uReflect > 0.5) vCol = vec3(0.0);
	#include <logdepthbuf_vertex>
}
`;
const RAIN_FS = /* glsl */ `
${COMMON}
varying vec3 vCol;
varying vec2 vQ;
varying float vW;
#include <common>
#include <logdepthbuf_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	// soft gaussian profile across (normalized to the same energy as a hard w-px line), long soft ends along
	float x = vQ.x / max(vW * 0.6, 0.5);
	float a = exp(-x * x) * 0.94 * vW / max(vW * 0.6, 0.5) / 1.7725 * 1.0;
	a *= smoothstep(0.0, 0.35, vQ.y) * smoothstep(1.0, 0.65, vQ.y);
	if (a < 0.003) discard;
	gl_FragColor = vec4(finish(vCol * a), 1.0);
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}
`;

export function createRainfall(ctx) {
	const { THREE, uniforms } = ctx;
	const quality = ctx.quality || "high";
	const n = COUNT[quality] || COUNT.high;
	const anchor = ctx.anchor ? ctx.anchor.clone() : new THREE.Vector3(-0.8, 1.5, -1.0);

	// quad: x in [-1, 1], y in [0, 1]
	const g = new THREE.InstancedBufferGeometry();
	g.setAttribute("position", new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3));
	g.setIndex([0, 1, 2, 0, 2, 3]);
	// seeded (deterministic) per-drop randoms
	let s = 0x9e3779b9 >>> 0;
	const rnd = () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
	const seeds = new Float32Array(n * 4);
	for (let i = 0; i < n * 4; i++) seeds[i] = rnd();
	g.setAttribute("aSeed", new THREE.InstancedBufferAttribute(seeds, 4));
	g.instanceCount = n;
	g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);

	// nearby lamps from the skyline light points
	const lampP = Array.from({ length: NL }, () => new THREE.Vector4(0, 0, 0, 0));
	const lampC = Array.from({ length: NL }, () => new THREE.Vector3());
	if (ctx.lights && ctx.lights.geometry) {
		const L = ctx.lights;
		L.updateWorldMatrix(true, false);
		const pos = L.geometry.attributes.position, lc = L.geometry.attributes._lc, lp = L.geometry.attributes._lp;
		const v = new THREE.Vector3();
		const cand = [];
		for (let i = 0; i < pos.count; i++) {
			v.fromBufferAttribute(pos, i).applyMatrix4(L.matrixWorld);
			const d = v.distanceTo(anchor);
			if (d > 230 || d < 3 || v.z > anchor.z) continue;      // in front of the window only
			const mode = lp ? Math.round(lp.getZ(i)) : 0;
			if (mode === 1 || mode === 2) continue;               // beacons / strobes
			const I = lp ? lp.getX(i) : 1;
			cand.push({ p: v.clone(), c: lc ? [lc.getX(i), lc.getY(i), lc.getZ(i)] : [1, 0.8, 0.6], I, score: I / (d * d) });
		}
		cand.sort((a, b) => b.score - a.score);
		cand.slice(0, NL).forEach((c, k) => {
			lampP[k].set(c.p.x, c.p.y, c.p.z, c.I * 0.6);
			lampC[k].set(...c.c);
		});
	}

	const mat = new THREE.ShaderMaterial({
		uniforms: {
			...uniforms,
			uAnchor: { value: anchor },
			uLampP: { value: lampP },
			uLampC: { value: lampC },
			uRainOn: { value: 1 },
			uBackK: { value: 12 },
			uLampK: { value: 10 },
			uNearK: { value: 1500 },
		},
		vertexShader: RAIN_VS,
		fragmentShader: RAIN_FS,
		transparent: true,
		depthWrite: false,
		depthTest: true,
		side: THREE.DoubleSide,
		blending: THREE.AdditiveBlending,
		fog: false,
	});
	const wide = new THREE.Mesh(g, mat);
	wide.name = "rainfall_wide";
	wide.frustumCulled = false;
	wide.renderOrder = 104;
	// lamp columns: PER_LAMP drops around each near-field lamp (street and wall lamps; others are culled in the shader)
	const PER_LAMP = { high: 170, medium: 110, low: 60 }[quality] || 170;
	const nl = NEAR_LAMP_COUNT * PER_LAMP;
	const g2 = new THREE.InstancedBufferGeometry();
	g2.setAttribute("position", g.attributes.position);
	g2.setIndex(g.index);
	const seeds2 = new Float32Array(nl * 4), lampIdx = new Float32Array(nl);
	for (let i = 0; i < nl * 4; i++) seeds2[i] = rnd();
	for (let i = 0; i < nl; i++) lampIdx[i] = Math.floor(i / PER_LAMP);
	g2.setAttribute("aSeed", new THREE.InstancedBufferAttribute(seeds2, 4));
	g2.setAttribute("aLamp", new THREE.InstancedBufferAttribute(lampIdx, 1));
	g2.instanceCount = nl;
	g2.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
	const mat2 = new THREE.ShaderMaterial({ uniforms: mat.uniforms, defines: { LAMP_RAIN: 1 }, vertexShader: RAIN_VS, fragmentShader: RAIN_FS,
		transparent: true, depthWrite: false, depthTest: true, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, fog: false });
	const lampRain = new THREE.Mesh(g2, mat2);
	lampRain.name = "rainfall_lamps";
	lampRain.frustumCulled = false;
	lampRain.renderOrder = 104;
	const object = new THREE.Group();
	object.name = "rainfall";
	object.add(wide, lampRain);

	return {
		object,
		material: mat,
		update(t) { if (!uniforms.uTime) mat.uniforms.uTime.value = t; },
		setIntensity(x) { mat.uniforms.uRainOn.value = x; },
		dispose() { g.dispose(); mat.dispose(); g2.dispose(); mat2.dispose(); },
	};
}
