// Cooking FX layer (SPEC §12, §18 Rule 0). Owner: engine "framing+fx" unit.
//
//   setupFX(env) -> { update(dt, t), dispose(), api } | null      (main.js calls it once, after the brigade)
//
// What it draws, all GLSL, all instanced, all a PURE FUNCTION of the director's recipe time (seeded hashes, no
// state carried between frames), so ?t= shots and tools/film.mjs seeks are exact:
//   * splashes      water droplets (ballistic, velocity-stretched, pendant-lit) on clip events (splash, pour, lower, drip)
//   * steam bursts  lit puffs on `steam` events (noodles into the pot, the pot tipped into the colander)
//   * tap stream    the faucet's water column at socket_tap_stream: head falls on turn-on, tail detaches on
//                   turn-off, thins as it accelerates, splashes where it lands (pot water or the basin)
//   * greens        scallion rings popping off the blade on slice `chop`s and falling from the plater's
//                   `sprinkle`; salt grains from the seasoner's `pinch`. They land and STAY (Rule 0) until the
//                   end of the cycle, when the sweeper has done its rounds.
//   * sizzle        hot sparkle + oil spatter over the wok while it fries (wok state), bursts on stir contacts
//   * continuous steam (pot boil, wok) is the props track's (props.js setBoil / setWokSteam / setLighting); this
//     layer only DRIVES it from the recipe (pot on a burner -> boil ramps up; wok state -> steam), turns the
//     burner flames down when the vessel isn't on its burner, and flickers lights.json's burner_glow.
//
// Inputs (resolved through the scene, §21): ctx.director (onEvent schedule: eventsBetween, schedule.segments,
// schedule.states, objects, recipeTime, duration), ctx.propsApi, ctx.sockets (socket_tap_stream, socket_sink_basin,
// socket_faucet_lever_tip, socket_board_center), the pendant spot lights (scene "engine_lights").
// Tunables: FX_DEFAULTS below, overridable by content/scene/engine.json -> fx (same shape, deep-merged).
import * as THREE from "three";
import { installWindowReflection } from "./lighting.js";

export const FX_DEFAULTS = {
	enabled: true,
	pool: { high: { drops: 640, puffs: 128, flecks: 360 }, medium: { drops: 384, puffs: 80, flecks: 220 }, low: { drops: 160, puffs: 40, flecks: 120 } },
	window: 6.0, // s of recipe time scanned back for live effects (longest effect life)
	// event -> effect rules. clip is a regex on the clip name; anchor: vessel (nearest pot/wok/sink/colander to the
	// event's hands) | hand | tap (the stream's landing point) | wok | pot
	rules: [
		{ on: "splash", clip: "rinse", fx: "splash", anchor: "tap", n: 26, speed: 0.75, spread: 0.9 },
		{ on: "splash", clip: "drop_in|noodle_stir", fx: "splash", anchor: "pot", n: 34, speed: 0.85, spread: 0.7 },
		{ on: "steam", clip: "drop_in", fx: "steam", anchor: "pot", n: 14, life: 3.2, rise: 0.3, size: 0.07 },
		{ on: "steam", clip: "tip_pot", fx: "steam", anchor: "sink", n: 34, life: 4.5, rise: 0.5, size: 0.13 },
		{ on: "pour", clip: "tip_pot", fx: "splash", anchor: "sink", n: 48, speed: 0.9, spread: 1.0, repeat: 6, every: 0.14 },
		{ on: "lower", clip: "dip_lead", fx: "splash", anchor: "pot", n: 14, speed: 0.5, spread: 0.6 },
		{ on: "drip", fx: "drip", anchor: "hand", n: 3 },
		{ on: "chop", clip: "slice_lead", fx: "greens", anchor: "board", n: 3, speed: 0.22 },
		{ on: "pour", clip: "slice_scrape", fx: "greens", anchor: "hand", n: 10, speed: 0.08 },
		{ on: "contact", clip: "^sprinkle$", fx: "greens", anchor: "hand", n: 9, speed: 0.05, fall: true },
		{ on: "sprinkle", clip: "pinch", fx: "salt", anchor: "hand", n: 24, speed: 0.05, fall: true },
		{ on: "release", clip: "wok_pinch", fx: "salt", anchor: "wok", n: 20, speed: 0.05, fall: true },
		{ on: "contact", clip: "wok_stir|wok_fold|wok_oil|wok_tip", fx: "spatter", anchor: "wok", n: 22 },
	],
	vessels: { pot: "pot", wok: "wok", colander: "colander" },
	// pot boil (props.setBoil) ramps with time on a burner while the pot holds water
	boil: { states: { full: 1, low: 0.6 }, rampIn: [4, 40], burnerRadius: 0.12 },
	// wok steam + sizzle strength by wok state (anything else: 0)
	wok: { states: { oil: 0.35, scramble: 0.9, egg: 0.9, saucy: 1, sauce: 1, final: 0.6, done: 0.6 }, sparks: 70 },
	// the tap: on from the `pull` of a lever clip near the faucet, until the sink-zone work chained to it ends
	tap: { lever: "socket_faucet_lever_tip", clips: "faucet_ride|haul", leverRadius: 0.2, sinkRadius: 0.22, chainGap: 3.5, tail: 0.8, radius: 0.0034, flow: 1.0 },
	burnerFlicker: 0.25,
};

const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const smooth = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
function merge(a, b) { if (!b || typeof b !== "object" || Array.isArray(b)) return b ?? a; const o = { ...a }; for (const k of Object.keys(b)) o[k] = a && typeof a[k] === "object" && !Array.isArray(a[k]) ? merge(a[k], b[k]) : b[k]; return o; }

export async function setupFX(env) {
	const { ctx, scene, json } = env;
	// §12 night-glass reflection (lighting.js). Installed here so it needs no main.js hook; idempotent.
	if (env.params?.get("winrefl") !== "0") try { ctx.windowReflection ??= await installWindowReflection(scene); } catch (e) { console.warn("[fx] window reflection failed", e); }
	const director = ctx.director;
	const data = await json("/content/scene/engine.json").catch(() => ({}));
	const C = merge(FX_DEFAULTS, data?.fx || {});
	if (!C.enabled || env.params?.get("fx") === "0") return null;
	if (!director?.eventsBetween) { console.warn("[fx] no director event schedule; cooking FX off"); return null; }
	const tierName = env.quality?.name || "high";
	const pool = C.pool[tierName] || C.pool.high;
	const props = ctx.propsApi || null;
	const sockets = ctx.sockets || {};
	const sock = (n) => { const o = sockets[n] || scene.getObjectByName(n); return o ? o.getWorldPosition(new THREE.Vector3()) : null; };

	// ---------------------------------------------------------------- lights (pendants catch the steam/drops)
	const pendants = [];
	scene.getObjectByName("engine_lights")?.traverse((l) => { if (l.isSpotLight && /pendant/i.test(l.name)) pendants.push(l); });
	const L = { pos: [new THREE.Vector3(-0.55, 1.98, -0.3), new THREE.Vector3(0.55, 1.98, -0.3)], col: [new THREE.Vector3(), new THREE.Vector3()] };
	pendants.slice(0, 2).forEach((l, i) => { L.pos[i].copy(l.position); L.col[i].set(l.color.r, l.color.g, l.color.b).multiplyScalar(l.intensity); });
	if (pendants.length === 1) L.col[1].set(0, 0, 0);
	if (!pendants.length) { L.col[0].set(13.5, 5.4, 1.55); L.col[1].copy(L.col[0]); }
	let burnerGlow = null;
	scene.getObjectByName("engine_lights")?.traverse((l) => { if (l.isPointLight && /burner/i.test(l.name)) burnerGlow = l; });
	const burnerBase = burnerGlow?.intensity ?? 0;

	const shared = {
		uLightPos: { value: L.pos }, uLightCol: { value: L.col },
		uAmbient: { value: new THREE.Vector3(0.05, 0.055, 0.07) },
		uGravity: { value: -9.81 }, uTime: { value: 0 },
	};

	// ---------------------------------------------------------------- places
	const tapTop = sock("socket_tap_stream") || new THREE.Vector3(-1.58, 1.1475, -0.325);
	const basin = sock("socket_sink_basin") || new THREE.Vector3(tapTop.x, 0.6715, tapTop.z);
	const leverP = sock(C.tap.lever) || new THREE.Vector3(-1.48, 1.135, -0.56);
	const boardP = sock("socket_board_center") || new THREE.Vector3(-0.35, 0.92, -0.3);
	const burnerPs = [0, 1, 2, 3].map((i) => sock(`socket_burner_${i}`)).filter(Boolean);
	const obj = (id) => director.objects?.[id]?.holder || null;
	const _box = new THREE.Box3();
	const vesselTop = (id, out) => { const h = obj(id); if (!h) return null; _box.setFromObject(h); if (_box.isEmpty()) return null; _box.getCenter(out); out.y = _box.max.y - 0.012; return out; };
	const xzDist = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
	// surfaces flecks land on: wok/pot/bowl interiors aren't modelled here, so land on what's below (counter 0.92,
	// board top, else the vessel's top); director.ground(x,z) knows the support surfaces
	const groundAt = (x, z, fallback) => { try { const g = director.ground?.(x, z); if (Number.isFinite(g)) return g; } catch {} return fallback; };

	// ---------------------------------------------------------------- schedule helpers (pure functions of cycle time)
	const CYCLE = director.duration || 600;
	const SEG = director.schedule?.segments || {};
	const OST = director.schedule?.states || {};
	const OBJ = director.schedule?.objects || {};
	const segAt = (rat, t) => { const L = SEG[rat] || []; for (const s of L) if (s.t0 <= t && t < s.t1) return s; return null; };
	const stateAt = (id, t) => { const L = OST[id]; if (!L?.length) return null; let s = L[0].state; for (const e of L) if (e.t <= t) s = e.state ?? s; return s; };
	const ivAt = (id, t) => { const L = OBJ[id]; if (!L?.length) return null; let iv = L[0]; for (const x of L) if (x.t0 <= t) iv = x; return iv; };
	const yawOf = (s, t) => (typeof s.yaw === "function" ? s.yaw(t) : s.yaw ?? 0);
	function eventPose(e) {
		const s = segAt(e.rat, e.t);
		const p = s?.p ? s.p.clone() : director.ratObjects?.[e.rat]?.position.clone() || new THREE.Vector3();
		const yaw = s ? yawOf(s, e.t) : director.ratObjects?.[e.rat]?.rotation.y || 0;
		return { p, fwd: new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw)) };
	}
	// tap-on intervals (cycle time), computed once from the schedule
	const tapOn = [];
	{
		const re = new RegExp(C.tap.clips);
		const all = director.eventsBetween(-1, CYCLE + 1);
		for (const [rat, list] of Object.entries(SEG)) for (const s of list) {
			if (s.kind !== "act" || !re.test(s.clip) || !s.p || xzDist(s.p, leverP) > C.tap.leverRadius) continue;
			const pull = all.find((e) => e.rat === rat && e.t >= s.t0 && e.t < s.t1 && /pull/.test(e.name));
			const on = pull ? pull.t : s.t0 + 0.5;
			let off = s.t1;
			// chain: sink-zone acts (any rat) that start before the tap would close keep it running
			let grew = true;
			while (grew) {
				grew = false;
				for (const L2 of Object.values(SEG)) for (const s2 of L2) if (s2.kind === "act" && s2.p && s2.t0 > on && s2.t0 < off + C.tap.chainGap && s2.t1 > off && xzDist(s2.p, tapTop) < C.tap.sinkRadius && !/idle|look|wait/.test(s2.clip)) { off = s2.t1; grew = true; }
			}
			tapOn.push([on, off]);
		}
		tapOn.sort((a, b) => a[0] - b[0]);
	}

	// ---------------------------------------------------------------- GPU layers
	const disposables = [];
	const group = new THREE.Group();
	group.name = "fx_cooking";
	scene.add(group);
	function quadGeo(n, attrs) {
		const g = new THREE.InstancedBufferGeometry();
		g.setAttribute("position", new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
		g.setIndex([0, 1, 2, 0, 2, 3]);
		const out = {};
		for (const [k, sz] of Object.entries(attrs)) { const a = new THREE.InstancedBufferAttribute(new Float32Array(n * sz), sz); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); out[k] = a; }
		g.instanceCount = 0;
		return { g, a: out, n };
	}
	const LIGHT_GLSL = /* glsl */ `
		uniform vec3 uLightPos[2]; uniform vec3 uLightCol[2]; uniform vec3 uAmbient;
		// pendant irradiance at p (spot cone pointing down, soft edge) and the phase-weighted part toward the eye
		vec3 pendantLight(vec3 p, vec3 V, float g, out vec3 scatter){
			vec3 E = vec3(0.0); scatter = vec3(0.0);
			for (int i = 0; i < 2; i++){
				vec3 d = uLightPos[i] - p; float r2 = max(dot(d, d), 0.04); vec3 l = d * inversesqrt(r2);
				float cone = smoothstep(0.62, 0.86, l.y);
				vec3 e = uLightCol[i] * cone / r2;
				float c = dot(-V, l);
				float hg = (1.0 - g * g) / pow(max(1.0 + g * g - 2.0 * g * c, 1e-3), 1.5) * 0.0796;
				E += e; scatter += e * hg;
			}
			return E;
		}`;

	// --- drops: water, oil spatter, hot sparks (kind 0 water, 1 spark, 2 oil). Ballistic in the vertex shader.
	const D = quadGeo(pool.drops, { aOrigin: 3, aVel: 3, aAge: 4 /* age, life, kind, size */, aSeed: 1 });
	const dropMat = new THREE.ShaderMaterial({
		transparent: true, depthWrite: false, premultipliedAlpha: true, blending: THREE.CustomBlending,
		blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
		uniforms: shared,
		vertexShader: /* glsl */ `
			attribute vec3 aOrigin, aVel; attribute vec4 aAge; attribute float aSeed;
			uniform float uGravity;
			varying vec2 vUv; varying vec3 vCol; varying float vA; varying float vKind; varying float vL;
			${LIGHT_GLSL}
			void main(){
				float age = aAge.x, life = aAge.y, kind = aAge.z, size = aAge.w;
				float drag = kind > 0.5 ? 2.5 : 0.6;
				float k = (1.0 - exp(-drag * age)) / drag;
				vec3 p = aOrigin + aVel * k + vec3(0.0, 0.5 * uGravity * (kind > 1.5 ? 0.7 : (kind > 0.5 ? 0.25 : 1.0)) * age * age, 0.0);
				vec3 v = aVel * exp(-drag * age) + vec3(0.0, uGravity * age, 0.0);
				vec3 Vw = normalize(p - cameraPosition);
				// stretch along the screen-projected velocity (motion blur at 1/60 s), billboard otherwise
				vec3 vv = v - Vw * dot(v, Vw);
				float sp = length(vv);
				vec3 ax = sp > 1e-4 ? vv / sp : vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]);
				vec3 ay = normalize(cross(ax, Vw));
				float len = size + sp * 0.016;
				vec3 wp = p + ax * position.x * len + ay * position.y * size;
				vL = len / size;
				vUv = vec2(position.x * vL, position.y);
				vKind = kind;
				float fade = smoothstep(0.0, 0.03, age) * (1.0 - smoothstep(life * 0.7, life, age));
				vec3 sc; vec3 E = pendantLight(p, Vw, 0.55, sc);
				if (kind < 0.5) vCol = uAmbient * 0.6 + E * 0.05 + sc * 2.2;               // water: dim body, strong forward glint
				else if (kind < 1.5) vCol = vec3(6.0, 3.0, 0.9) * (1.0 - smoothstep(0.0, life, age) * 0.7); // spark: self-lit, cooling
				else vCol = E * 0.09 + sc * 1.5 + vec3(0.05, 0.035, 0.01);                // oil: amber glint
				vA = fade * (kind > 0.5 && kind < 1.5 ? 1.0 : 0.85);
				gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
			}`,
		fragmentShader: /* glsl */ `
			varying vec2 vUv; varying vec3 vCol; varying float vA; varying float vKind; varying float vL;
			void main(){
				// capsule: vUv.x spans [-vL, vL] (stretched by the motion), vUv.y [-1, 1]
				float dx = max(abs(vUv.x) - (vL - 1.0), 0.0);
				float r = length(vec2(dx, vUv.y));
				if (r >= 1.0) discard;
				float d = 1.0 - smoothstep(0.35, 1.0, r);
				float core = 1.0 - smoothstep(0.0, 0.6, r);
				vec3 col = vCol * (0.6 + 1.4 * core) / sqrt(vL);
				float a = d * vA;
				// sparks are additive (alpha 0), water/oil are premultiplied over
				gl_FragColor = vKind > 0.5 && vKind < 1.5 ? vec4(col * a, 0.0) : vec4(col * a, a * 0.55);
			}`,
	});
	const drops = new THREE.Mesh(D.g, dropMat);
	drops.name = "fx_drops"; drops.frustumCulled = false; drops.renderOrder = 12;
	group.add(drops); disposables.push(drops);

	// --- puffs: steam bursts, lit by the pendants (forward scattering toward the camera = "catching the light")
	const P = quadGeo(pool.puffs, { aOrigin: 3, aAge: 4 /* age, life, rise, size */, aSeed: 1 });
	const puffMat = new THREE.ShaderMaterial({
		transparent: true, depthWrite: false, premultipliedAlpha: true, blending: THREE.CustomBlending,
		blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
		uniforms: shared,
		vertexShader: /* glsl */ `
			attribute vec3 aOrigin; attribute vec4 aAge; attribute float aSeed;
			varying vec2 vUv; varying vec3 vCol; varying float vA; varying float vSeed;
			uniform float uTime;
			${LIGHT_GLSL}
			float h1(float n){ return fract(sin(n * 127.1) * 43758.5453); }
			void main(){
				float age = aAge.x, life = aAge.y, rise = aAge.z, size = aAge.w;
				float u = clamp(age / life, 0.0, 1.0);
				float up = rise * (1.0 - pow(1.0 - u, 1.8));
				vec3 p = aOrigin + vec3(0.0, up, 0.0);
				float s = aSeed * 13.7;
				p.x += (sin(age * 1.3 + s * 5.0) * 0.6 + sin(age * 2.9 + s) * 0.3) * 0.05 * u + (h1(s) - 0.5) * 0.05 * u;
				p.z += (cos(age * 1.1 + s * 3.0) * 0.6) * 0.04 * u + (h1(s + 1.0) - 0.5) * 0.05 * u;
				float sz = size * (0.35 + 0.9 * pow(u, 0.6)) * (0.75 + 0.5 * h1(s + 2.0));
				float rot = h1(s + 3.0) * 6.28 + age * (h1(s + 4.0) - 0.5);
				vec2 c = mat2(cos(rot), -sin(rot), sin(rot), cos(rot)) * position.xy;
				vec3 right = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]);
				vec3 upv = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
				vec3 wp = p + (right * c.x + upv * c.y) * sz;
				vec3 V = normalize(p - cameraPosition);
				vec3 sc; vec3 E = pendantLight(p, V, 0.6, sc);
				vCol = uAmbient * 1.6 + E * 0.035 + sc * 1.1;
				vUv = position.xy; vSeed = s;
				vA = smoothstep(0.0, 0.12, u) * (1.0 - smoothstep(0.35, 1.0, u)) * 0.55;
				gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
			}`,
		fragmentShader: /* glsl */ `
			varying vec2 vUv; varying vec3 vCol; varying float vA; varying float vSeed;
			float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
			float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
				return mix(mix(hh(i), hh(i + vec2(1, 0)), f.x), mix(hh(i + vec2(0, 1)), hh(i + vec2(1, 1)), f.x), f.y); }
			void main(){
				float r = length(vUv);
				if (r > 1.0) discard;
				float n = vn(vUv * 2.3 + vSeed) * 0.6 + vn(vUv * 5.1 - vSeed) * 0.4;
				float d = smoothstep(1.0, 0.15, r + (n - 0.5) * 0.8);
				d *= d;
				float a = d * vA;
				gl_FragColor = vec4(vCol * a, a);
			}`,
	});
	const puffs = new THREE.Mesh(P.g, puffMat);
	puffs.name = "fx_steam_bursts"; puffs.frustumCulled = false; puffs.renderOrder = 11;
	group.add(puffs); disposables.push(puffs);

	// --- flecks: scallion rings (kind 0) and salt grains (kind 1). Tumble while falling, lie flat once landed.
	const F = quadGeo(pool.flecks, { aOrigin: 3, aVel: 3, aAge: 4 /* age, landY, kind, size */, aSeed: 1 });
	const fleckMat = new THREE.ShaderMaterial({
		transparent: false, depthWrite: true, side: THREE.DoubleSide,
		uniforms: shared,
		vertexShader: /* glsl */ `
			attribute vec3 aOrigin, aVel; attribute vec4 aAge; attribute float aSeed;
			uniform float uGravity;
			varying vec2 vUv; varying vec3 vCol; varying float vKind; varying float vSeed;
			${LIGHT_GLSL}
			float h1(float n){ return fract(sin(n * 127.1) * 43758.5453); }
			mat3 rotAxis(vec3 a, float t){ float c = cos(t), s = sin(t), k = 1.0 - c;
				return mat3(c + a.x*a.x*k, a.y*a.x*k + a.z*s, a.z*a.x*k - a.y*s, a.x*a.y*k - a.z*s, c + a.y*a.y*k, a.z*a.y*k + a.x*s, a.x*a.z*k + a.y*s, a.y*a.z*k - a.x*s, c + a.z*a.z*k); }
			void main(){
				float age = aAge.x, landY = aAge.y, kind = aAge.z, size = aAge.w;
				float s = aSeed * 31.7;
				// light things fall with air drag; solve the landing time in closed form (drag-free, close enough)
				float g = uGravity * 0.85;
				float vy = aVel.y, dy = landY - aOrigin.y;
				float tl = (-vy - sqrt(max(vy * vy + 2.0 * g * dy, 0.0))) / g; // g < 0, dy <= 0
				float ta = min(age, tl);
				vec3 p = aOrigin + aVel * ta + vec3(0.0, 0.5 * g * ta * ta, 0.0);
				float landed = step(tl, age);
				// small bounce/slide after landing
				p.xz += aVel.xz * 0.06 * (1.0 - exp(-8.0 * max(age - tl, 0.0))) * landed;
				p.y = mix(p.y, landY + 0.0008 + size * 0.15, landed);
				vec3 ax = normalize(vec3(h1(s) - 0.5, h1(s + 1.0) - 0.5, h1(s + 2.0) - 0.5) + 1e-3);
				mat3 R = rotAxis(ax, (h1(s + 3.0) * 6.28) + ta * (14.0 + 10.0 * h1(s + 4.0)));
				// landed: lie flat (ring face up) with a random yaw
				float yaw = h1(s + 5.0) * 6.28;
				mat3 flat = mat3(cos(yaw), 0.0, -sin(yaw), sin(yaw), 0.0, cos(yaw), 0.0, 1.0, 0.0);
				mat3 M = landed > 0.5 ? flat : R;
				vec3 local = vec3(position.xy * size, 0.0);
				vec3 wp = p + M * local;
				vec3 N = M * vec3(0.0, 0.0, 1.0);
				vec3 V = normalize(wp - cameraPosition);
				if (dot(N, V) > 0.0) N = -N;
				vec3 sc; vec3 E = pendantLight(wp, V, 0.3, sc);
				vec3 diff = vec3(0.0);
				for (int i = 0; i < 2; i++){ vec3 l = normalize(uLightPos[i] - wp); diff += max(dot(N, l), 0.0) * 0.6 + 0.4; }
				vKind = kind; vSeed = s;
				vec3 base = kind < 0.5 ? mix(vec3(0.10, 0.36, 0.05), vec3(0.32, 0.62, 0.16), h1(s + 6.0)) : vec3(0.9, 0.9, 0.88);
				vCol = base * (uAmbient * 2.5 + E * 0.16 * diff * 0.5) + sc * 0.08;
				vUv = position.xy;
				gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
			}`,
		fragmentShader: /* glsl */ `
			varying vec2 vUv; varying vec3 vCol; varying float vKind; varying float vSeed;
			void main(){
				float r = length(vUv);
				if (vKind < 0.5) {
					// a scallion green slice: a hollow ring with a darker skin rim and a pale inner membrane
					if (r > 1.0 || r < 0.42) discard;
					float rim = smoothstep(0.78, 0.98, r);
					vec3 c = vCol * mix(1.15, 0.55, rim) * mix(1.0, 1.3, smoothstep(0.55, 0.42, r));
					gl_FragColor = vec4(c, 1.0);
				} else {
					// salt: a tiny faceted cube-ish grain
					if (max(abs(vUv.x), abs(vUv.y)) > 0.8) discard;
					gl_FragColor = vec4(vCol * (0.8 + 0.4 * step(0.0, vUv.x * vUv.y)), 1.0);
				}
			}`,
	});
	const flecks = new THREE.Mesh(F.g, fleckMat);
	flecks.name = "fx_flecks"; flecks.frustumCulled = false; flecks.castShadow = false; flecks.receiveShadow = false;
	group.add(flecks); disposables.push(flecks);

	// --- the tap stream: a camera-facing ribbon from the aerator to where it lands
	const SEGS = 32;
	const sg = new THREE.BufferGeometry();
	{
		const pos = [], idx = [];
		for (let i = 0; i <= SEGS; i++) for (const side of [-1, 1]) pos.push(side, i / SEGS, 0);
		for (let i = 0; i < SEGS; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
		sg.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
		sg.setIndex(idx);
	}
	const streamU = { ...shared, uTop: { value: tapTop.clone() }, uBottomY: { value: basin.y }, uHead: { value: 0 }, uTail: { value: 0 }, uR0: { value: C.tap.radius }, uV0: { value: 0.35 }, uFlow: { value: 0 } };
	const streamMat = new THREE.ShaderMaterial({
		transparent: true, depthWrite: false, premultipliedAlpha: true, blending: THREE.CustomBlending,
		blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
		uniforms: streamU,
		vertexShader: /* glsl */ `
			uniform vec3 uTop; uniform float uBottomY, uHead, uTail, uR0, uV0, uTime, uGravity;
			varying vec2 vUv; varying float vY; varying vec3 vCol; varying float vVis;
			${LIGHT_GLSL}
			void main(){
				// drop distances: tail (where the column starts below the aerator) .. head (its leading front)
				float total = uTop.y - uBottomY;
				float y0 = min(uTail, total), y1 = min(uHead, total);
				float d = mix(y0, y1, position.y);
				vVis = step(1e-4, y1 - y0);
				// speed at this drop height -> radius by continuity (v r^2 = const), slight necking wobble
				float v = sqrt(uV0 * uV0 + 2.0 * 9.81 * d);
				float r = uR0 * sqrt(uV0 / v);
				vec3 p = uTop - vec3(0.0, d, 0.0);
				float w = d * d * 0.03;
				p.x += sin(d * 37.0 - uTime * 9.0) * w + sin(d * 61.0 - uTime * 13.0) * w * 0.4;
				p.z += cos(d * 29.0 - uTime * 7.0) * w;
				vec3 V = normalize(p - cameraPosition);
				vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), V));
				vec3 wp = p + side * position.x * r * (1.0 + 0.12 * sin(d * 90.0 - uTime * 24.0));
				vUv = vec2(position.x, d);
				vY = d;
				vec3 sc; vec3 E = pendantLight(p, V, 0.4, sc);
				vCol = uAmbient * 0.5 + E * 0.035 + sc * 0.6;
				gl_Position = projectionMatrix * viewMatrix * vec4(wp, 1.0);
			}`,
		fragmentShader: /* glsl */ `
			uniform float uTime, uFlow;
			varying vec2 vUv; varying float vY; varying vec3 vCol; varying float vVis;
			float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
			float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
				return mix(mix(hh(i), hh(i + vec2(1, 0)), f.x), mix(hh(i + vec2(0, 1)), hh(i + vec2(1, 1)), f.x), f.y); }
			void main(){
				if (vVis < 0.5) discard;
				float x = vUv.x;
				// a clear cylinder: dark-ish core, bright refracting edges (Fresnel), two specular lines
				float edge = pow(abs(x), 3.0);
				float spec = exp(-pow((x - 0.38) * 9.0, 2.0)) + 0.5 * exp(-pow((x + 0.55) * 12.0, 2.0));
				// streaks scrolling down with the flow (surface ripples)
				float st = vn(vec2(x * 3.0, vY * 70.0 - uTime * 40.0)) * 0.6 + vn(vec2(x * 7.0, vY * 150.0 - uTime * 75.0)) * 0.4;
				float body = 0.18 + 0.55 * edge + 0.9 * spec * (0.6 + 0.6 * st);
				float a = clamp(0.22 + 0.6 * edge + 0.5 * spec, 0.0, 1.0) * (1.0 - smoothstep(0.92, 1.0, abs(x)));
				gl_FragColor = vec4(vCol * body * a * 3.0, a * 0.5);
			}`,
	});
	const stream = new THREE.Mesh(sg, streamMat);
	stream.name = "fx_tap_stream"; stream.frustumCulled = false; stream.renderOrder = 12;
	group.add(stream); disposables.push(stream);

	// ---------------------------------------------------------------- per-frame fill (CPU picks particles; GLSL moves them)
	const rules = C.rules.map((r) => ({ ...r, re: r.clip ? new RegExp(r.clip) : null }));
	const tmp = new THREE.Vector3(), tmp2 = new THREE.Vector3();
	const potTop = new THREE.Vector3(), wokTop = new THREE.Vector3(), colTop = new THREE.Vector3();
	const sweepT = (() => { const e = director.eventsBetween(-1, CYCLE + 1).filter((x) => /sweep|tip_bin/.test(x.clip)); return e.length ? e[e.length - 1].t : CYCLE; })();

	function anchorFor(rule, e, pose, out) {
		const hand = tmp2.copy(pose.p).addScaledVector(pose.fwd, 0.055); hand.y += 0.085;
		const pot = vesselTop(C.vessels.pot, potTop), wok = vesselTop(C.vessels.wok, wokTop), col = vesselTop(C.vessels.colander, colTop);
		switch (rule.anchor) {
			case "pot": return out.copy(pot || hand);
			case "wok": return out.copy(wok || hand);
			case "tap": return out.set(tapTop.x, basin.y + 0.05, tapTop.z); // rinsing happens in the stream
			case "sink": return col && xzDist(col, tapTop) < 0.3 ? out.copy(col) : out.set(basin.x, basin.y + 0.06, basin.z);
			case "board": { out.copy(pose.p).addScaledVector(pose.fwd, 0.07); out.y = groundAt(out.x, out.z, boardP.y) + 0.012; return out; }
			case "vessel": {
				let best = null, bd = 0.3;
				for (const v of [pot, wok, col]) if (v && xzDist(v, hand) < bd) { bd = xzDist(v, hand); best = v; }
				return out.copy(best || hand);
			}
			default: return out.copy(hand);
		}
	}

	const W = C.window;
	let nD = 0, nP = 0, nF = 0;
	const putDrop = (o, v, age, life, kind, size, seed) => {
		if (nD >= D.n || age < 0 || age > life) return;
		D.a.aOrigin.setXYZ(nD, o.x, o.y, o.z); D.a.aVel.setXYZ(nD, v.x, v.y, v.z); D.a.aAge.setXYZW(nD, age, life, kind, size); D.a.aSeed.setX(nD, seed); nD++;
	};
	const putPuff = (o, age, life, rise, size, seed) => {
		if (nP >= P.n || age < 0 || age > life) return;
		P.a.aOrigin.setXYZ(nP, o.x, o.y, o.z); P.a.aAge.setXYZW(nP, age, life, rise, size); P.a.aSeed.setX(nP, seed); nP++;
	};
	const putFleck = (o, v, age, landY, kind, size, seed) => {
		if (nF >= F.n || age < 0) return;
		F.a.aOrigin.setXYZ(nF, o.x, o.y, o.z); F.a.aVel.setXYZ(nF, v.x, v.y, v.z); F.a.aAge.setXYZW(nF, age, landY, kind, size); F.a.aSeed.setX(nF, seed); nF++;
	};
	const vel = new THREE.Vector3(), org = new THREE.Vector3();
	function splash(o, age, n, speed, spread, seed, kind = 0, sizeR = [0.0011, 0.0022]) {
		for (let i = 0; i < n; i++) {
			const s = seed + i * 7.13;
			const a = hash(s) * 6.2832, up = 0.45 + 0.55 * hash(s + 1);
			const sp = speed * (0.35 + 0.65 * hash(s + 2));
			vel.set(Math.cos(a) * spread * (1 - up * 0.6), up, Math.sin(a) * spread * (1 - up * 0.6)).normalize().multiplyScalar(sp);
			org.set(o.x + Math.cos(a) * 0.012 * hash(s + 3), o.y, o.z + Math.sin(a) * 0.012 * hash(s + 3));
			putDrop(org, vel, age - hash(s + 4) * 0.05, 0.35 + 0.35 * hash(s + 5), kind, sizeR[0] + (sizeR[1] - sizeR[0]) * hash(s + 6), s);
		}
	}

	function update(dt, tMaster) {
		const dancing = !!director.dancing;
		const rt = ((director.recipeTime % CYCLE) + CYCLE) % CYCLE;
		shared.uTime.value = rt;
		nD = nP = nF = 0;
		// ---- events in the window (wrap the cycle)
		const evs = director.eventsBetween(rt - W, rt);
		if (rt - W < 0) for (const e of director.eventsBetween(CYCLE + rt - W, CYCLE)) evs.push({ ...e, t: e.t - CYCLE });
		for (const e of evs) {
			const age = rt - e.t;
			for (const r of rules) {
				if (r.on !== e.name || (r.re && !r.re.test(e.clip))) continue;
				const pose = eventPose(e.t < 0 ? { ...e, t: e.t + CYCLE } : e);
				const o = anchorFor(r, e, pose, tmp);
				const seed = Math.floor(((e.t + CYCLE) % CYCLE) * 1000) * 0.0173 + e.rat.length * 3.1;
				if (r.fx === "splash") for (let k = 0; k < (r.repeat || 1); k++) splash(o, age - k * (r.every || 0), Math.round(r.n / (r.repeat || 1)), r.speed, r.spread, seed + k * 91.7);
				else if (r.fx === "drip") for (let i = 0; i < r.n; i++) { vel.set(0, -0.05, 0); putDrop(o, vel, age - i * 0.11, 0.5, 0, 0.0016, seed + i); }
				else if (r.fx === "steam") for (let i = 0; i < r.n; i++) { const s = seed + i * 3.7; org.set(o.x + (hash(s) - 0.5) * 0.08, o.y + hash(s + 1) * 0.02, o.z + (hash(s + 2) - 0.5) * 0.08); putPuff(org, age - hash(s + 3) * 0.9, r.life * (0.7 + 0.5 * hash(s + 4)), r.rise * (0.7 + 0.6 * hash(s + 5)), r.size, s); }
				else if (r.fx === "spatter") {
					const lvl = C.wok.states[stateAt(C.vessels.wok, rt)] ?? 0;
					if (lvl > 0) { splash(o, age, Math.round(r.n * lvl), 0.6, 1.1, seed, 2, [0.0007, 0.0014]); splash(o, age, Math.round(r.n * 0.6 * lvl), 0.5, 1.2, seed + 5.5, 1, [0.0005, 0.001]); }
				}
				else if (r.fx === "greens" || r.fx === "salt") {
					// they stay where they land until the sweeper's last pass of the cycle (Rule 0: swept, not vanished)
					if (e.t > sweepT || rt > sweepT) continue;
					const kind = r.fx === "salt" ? 1 : 0;
					for (let i = 0; i < r.n; i++) {
						const s = seed + i * 5.31;
						const a = hash(s) * 6.2832;
						const sp = r.speed * (0.4 + 0.6 * hash(s + 1));
						vel.set(Math.cos(a) * sp, r.fall ? -0.02 : sp * 1.2 * (0.5 + hash(s + 2)), Math.sin(a) * sp);
						org.set(o.x + (hash(s + 3) - 0.5) * (r.fall ? 0.025 : 0.01), o.y + (r.fall ? 0.01 : 0.004), o.z + (hash(s + 4) - 0.5) * (r.fall ? 0.025 : 0.01));
						const landY = groundAt(org.x + vel.x * 0.15, org.z + vel.z * 0.15, o.y - 0.03);
						putFleck(org, vel, age - i * (r.fall ? 0.04 : 0.0), Math.min(landY, org.y - 0.001), kind, kind ? 0.0009 : 0.0032 + 0.0012 * hash(s + 5), s);
					}
				}
			}
		}
		// greens/salt are long-lived: also scan the cycle so far (not just the window) for landed ones
		for (const e of director.eventsBetween(-1, Math.min(rt - W, sweepT))) {
			for (const r of rules) {
				if ((r.fx !== "greens" && r.fx !== "salt") || r.on !== e.name || (r.re && !r.re.test(e.clip))) continue;
				const pose = eventPose(e), o = anchorFor(r, e, pose, tmp);
				const seed = Math.floor(e.t * 1000) * 0.0173 + e.rat.length * 3.1;
				const kind = r.fx === "salt" ? 1 : 0;
				for (let i = 0; i < r.n; i++) {
					const s = seed + i * 5.31, a = hash(s) * 6.2832, sp = r.speed * (0.4 + 0.6 * hash(s + 1));
					vel.set(Math.cos(a) * sp, r.fall ? -0.02 : sp * 1.2 * (0.5 + hash(s + 2)), Math.sin(a) * sp);
					org.set(o.x + (hash(s + 3) - 0.5) * (r.fall ? 0.025 : 0.01), o.y + (r.fall ? 0.01 : 0.004), o.z + (hash(s + 4) - 0.5) * (r.fall ? 0.025 : 0.01));
					const landY = groundAt(org.x + vel.x * 0.15, org.z + vel.z * 0.15, o.y - 0.03);
					putFleck(org, vel, rt - e.t, Math.min(landY, org.y - 0.001), kind, kind ? 0.0009 : 0.0032 + 0.0012 * hash(s + 5), s);
				}
			}
		}
		// ---- the wok: sizzle sparkle + spatter while frying; drives props wok steam
		const wokState = stateAt(C.vessels.wok, rt);
		const wokOnBurner = (() => { const w = vesselTop(C.vessels.wok, wokTop); return w && burnerPs.some((b) => xzDist(b, w) < C.boil.burnerRadius) ? w : null; })();
		const wokLvl = (C.wok.states[wokState] ?? 0) * (wokOnBurner ? 1 : 0) * (dancing ? 0.2 : 1);
		if (wokLvl > 0 && wokOnBurner) {
			const n = Math.round(C.wok.sparks * wokLvl);
			for (let i = 0; i < n; i++) {
				const life = 0.18 + 0.3 * hash(i * 1.7);
				const ph = rt / life + hash(i * 3.1);
				const cyc = Math.floor(ph), age = (ph - cyc) * life;
				const s = i * 17.3 + cyc * 3.77;
				if (hash(s + 9) > 0.55) continue; // intermittent pops
				const a = hash(s) * 6.2832, r = Math.sqrt(hash(s + 1)) * 0.045;
				org.set(wokOnBurner.x + Math.cos(a) * r, wokOnBurner.y - 0.012, wokOnBurner.z + Math.sin(a) * r);
				vel.set(Math.cos(a) * 0.08 * hash(s + 2), 0.25 + 0.45 * hash(s + 3), Math.sin(a) * 0.08 * hash(s + 2));
				putDrop(org, vel, age, life, hash(s + 4) < 0.6 ? 1 : 2, 0.0005 + 0.0006 * hash(s + 5), s);
			}
		}
		props?.setWokSteam?.(wokLvl);
		// ---- the pot: boil ramps with time on a burner while it holds water; burners follow their vessels
		const potState = stateAt(C.vessels.pot, rt);
		const potIv = ivAt(C.vessels.pot, rt);
		const potP = vesselTop(C.vessels.pot, potTop);
		const potOnBurner = !!potP && burnerPs.some((b) => xzDist(b, potP) < C.boil.burnerRadius);
		let boil = 0;
		if (potOnBurner) {
			const since = potIv && potIv.mode === "at" ? rt - potIv.t0 : 30;
			boil = (C.boil.states[potState] ?? 0) * smooth(C.boil.rampIn[0], C.boil.rampIn[1], since);
		}
		props?.setBoil?.(boil * (dancing ? 0.35 : 1));
		const wokP = vesselTop(C.vessels.wok, wokTop);
		props?.setBurner?.("prop_pot", (potOnBurner ? 1 : 0) * (dancing ? 0.2 : 1));
		props?.setBurner?.("prop_wok", (wokOnBurner ? (wokLvl > 0 || wokState !== "dry" ? 0.75 : 0.45) : 0) * (dancing ? 0.2 : 1));
		if (burnerGlow) {
			const f = 1 + C.burnerFlicker * (Math.sin(rt * 13.1) * 0.5 + Math.sin(rt * 27.7 + 1.3) * 0.3 + Math.sin(rt * 51.3 + 0.4) * 0.2);
			burnerGlow.intensity = burnerBase * f * (wokOnBurner || potOnBurner ? 1 : 0.15);
		}
		// ---- the tap stream
		let head = 0, tail = 0, cur = null;
		const v0 = streamU.uV0.value;
		const fall = (a) => (a <= 0 ? 0 : v0 * a + 4.905 * a * a);
		for (const [on, off] of tapOn) {
			if (rt < on || rt > off + C.tap.tail + 1) continue;
			head = fall(rt - on);
			tail = rt > off ? fall(rt - off) : 0;
			cur = [on, off];
			break;
		}
		const potUnderTap = potP && xzDist(potP, tapTop) < 0.09 ? potP : null;
		const bottomY = potUnderTap ? potUnderTap.y - 0.02 : basin.y;
		streamU.uBottomY.value = bottomY;
		streamU.uHead.value = head; streamU.uTail.value = tail;
		stream.visible = head > tail + 1e-4 && tail < tapTop.y - bottomY;
		if (stream.visible && head >= tapTop.y - bottomY) {
			// continuous splash where the column lands (40 drops/s cycled through a fixed seed ring)
			org.set(tapTop.x, bottomY + 0.002, tapTop.z);
			for (let i = 0; i < 24; i++) {
				const life = 0.32 + 0.2 * hash(i * 2.3);
				const ph = rt / life + hash(i * 5.1);
				const cyc = Math.floor(ph), age = (ph - cyc) * life, s = i * 13.1 + cyc * 1.91;
				// only drops born while the column reached the bottom: [on + fall time, off + fall time]
				const born = rt - age, tb = Math.sqrt((tapTop.y - bottomY) / 4.905);
				if (!cur || born < cur[0] + tb || born > cur[1] + tb) continue;
				const a = hash(s) * 6.2832, sp = 0.25 + 0.4 * hash(s + 1);
				vel.set(Math.cos(a) * sp * 0.6, sp, Math.sin(a) * sp * 0.6);
				putDrop(org, vel, age, life, 0, 0.0008 + 0.0008 * hash(s + 2), s);
			}
		}
		D.g.instanceCount = nD; P.g.instanceCount = nP; F.g.instanceCount = nF;
		for (const a of Object.values(D.a)) { a.needsUpdate = true; a.clearUpdateRanges?.(); a.addUpdateRange?.(0, nD * a.itemSize); }
		for (const a of Object.values(P.a)) { a.needsUpdate = true; a.clearUpdateRanges?.(); a.addUpdateRange?.(0, nP * a.itemSize); }
		for (const a of Object.values(F.a)) { a.needsUpdate = true; a.clearUpdateRanges?.(); a.addUpdateRange?.(0, nF * a.itemSize); }
		drops.visible = nD > 0; puffs.visible = nP > 0; flecks.visible = nF > 0;
		if (env.stats) env.stats.fx = { drops: nD, puffs: nP, flecks: nF, tap: stream.visible ? 1 : 0, boil: +boil.toFixed(2), wok: wokState };
	}

	// props steam picks its light from setLighting: point it at the pendant over the range side (§12 "steam catching
	// the pendant light"); the pot sits right of pendant_1, so light comes from up-left and the camera sees it forward-lit
	if (props?.setLighting && pendants.length) {
		const p = vesselTop(C.vessels.pot, potTop) || new THREE.Vector3(1.4, 1.0, -0.3);
		let best = pendants[0];
		for (const l of pendants) if (l.position.distanceTo(p) < best.position.distanceTo(p)) best = l;
		props.setLighting({ keyDir: best.position.clone().sub(p).normalize(), keyColor: new THREE.Color(1.0, 0.78, 0.55).multiplyScalar(1.5) });
	}
	update(0, env.time?.t ?? 0);
	return {
		update, api: { tapOn, config: C },
		dispose() { for (const d of disposables) { d.geometry?.dispose(); d.material?.dispose(); } group.removeFromParent(); },
	};
}
