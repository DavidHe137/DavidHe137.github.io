// Cooking FX (props track; SPEC §5, §7, §11, §18 Rule 0). Contract: docs/contracts/fx.md
//
// Engine contract (§11):
//   import { install } from "./world/fx.js";
//   const hooks = await install(scene, { ...ctx, director, propsApi, camera, quality });
//   hooks.update(dt, t);  hooks.dispose();  hooks.api -> the object below
//
// Splashes, steam puffs, pour/tap streams, drop puffs, falling scallion bits, egg-crack shell bits and
// yolk drips, chop bits, and the ambient wok steam over the front-left burner. Stylised, not photoreal.
//
// Determinism (§7): nothing is simulated. Every frame the module asks the director for the clip events
// of the last few seconds (director.eventsBetween) and evaluates each effect in closed form from
// (time - event.t) and a seed hashed from the event, so ?t= seeking and scrubbing are exact. There is
// no Math.random and no state accumulated across frames (manual emits are stored with their t0).
//
// Budget: 2 draw calls. Every particle is one instance of a single camera-facing quad, in one of two
// instanced meshes ("bits": alpha-cut, depth-written; "soft": premultiplied, depth-sorted), textured
// from one 256x256 atlas drawn into a canvas at install. Pools are sized per quality tier.
//
// api:
//   api.emit(name, { pos, dir, t0, target, floor, scale, seed }) -> id   preset or event name; t0 in the
//                                       t passed to update() (default: now). pos/target: Vector3|[x,y,z]
//   api.cancel(id) / api.clear()
//   api.setWokHeat(0..1)  api.wokHeat   ambient wok steam (default from fx.json ambient.wok.heat or ctx.wokHeat;
//                                       follows props.setBurner("prop_wok", v) automatically via propsApi.onBurner)
//   api.setWokAnchor(Vector3|Object3D|[x,y,z])  override where the wok steam rises from
//   api.setDirector(director)          attach/replace the director after install
//   api.setTint(color)                 multiply all FX colours (match the scene's light)
//   api.resolve(name, data, clip)      -> preset name a director event maps to (or null)
//   api.presets, api.config, api.object, api.stats() -> { bits, soft, effects, drawCalls }
import * as THREE from "three";

const CFG_URL = new URL("../../content/scene/fx.json", import.meta.url).href;
const TIERS = { high: { k: 1, bits: 1600, soft: 480 }, medium: { k: 0.6, bits: 1000, soft: 300 }, low: { k: 0.35, bits: 480, soft: 150 } };
const CELLS = ["puff", "cloud", "bead", "drop", "dot", "ring", "sliver", "shell", "yolk", "chunk", "star"];
const GRID = 4, CELL_PX = 64;
const warned = new Set();
const warn = (m) => { if (!warned.has(m)) { warned.add(m); console.warn("[fx]", m); } };

// ---------------------------------------------------------------------------------------- hashing
const hashU = (x) => { x |= 0; x = Math.imul(x ^ (x >>> 16), 0x7feb352d); x = Math.imul(x ^ (x >>> 15), 0x846ca68b); return (x ^ (x >>> 16)) >>> 0; };
const rnd = (s, k) => hashU(s + Math.imul(k + 1, 0x9e3779b9)) / 4294967296;
const strHash = (s) => { let h = 2166136261; s = String(s ?? ""); for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; };
const lerp = (a, b, u) => a + (b - a) * u;
const range = (v, u) => (Array.isArray(v) ? lerp(v[0], v[1], u) : v ?? 0);
const smooth = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
const toV3 = (v, out = new THREE.Vector3()) => (v?.isVector3 ? out.copy(v) : Array.isArray(v) ? out.set(v[0], v[1], v[2]) : v?.isObject3D ? v.getWorldPosition(out) : null);

export async function install(root, ctx = {}) {
	const fx = await createFX({ ...ctx, parent: root?.isObject3D ? root : ctx.scene });
	return { api: fx.api, update: (dt, t) => fx.update(dt, t), dispose: () => fx.dispose() };
}

export async function createFX(ctx = {}) {
	const tier = TIERS[ctx.quality] || TIERS.high;
	const cfg = ctx.fxConfig || (await loadConfig(ctx.fxConfigUrl || CFG_URL));
	const presets = cfg.presets || {};
	const evMap = cfg.events || {};
	const propsApi = ctx.propsApi || (ctx.props?.dyn ? ctx.props : null);
	const parent = ctx.parent || ctx.scene;
	let director = ctx.director || null;
	let camera = ctx.camera || null;

	// ------------------------------------------------------------------ anchors (sockets / named nodes)
	const index = new Map(); // base name -> [Object3D]
	const addIdx = (name, o) => { const base = name.replace(/(\.\d+|_\d+)$/, ""); for (const k of new Set([name, base])) { if (!index.has(k)) index.set(k, []); index.get(k).push(o); } };
	propsApi?.object?.traverse((o) => { if (o.name) addIdx(o.name, o); });
	for (const [k, o] of Object.entries(ctx.sockets || {})) if (o?.isObject3D) addIdx(k, o);
	const anchorCache = new Map();
	function anchorsOf(name) {
		if (anchorCache.has(name)) return anchorCache.get(name);
		let nodes = index.get(name);
		if (!nodes && parent?.getObjectByName) { const o = parent.getObjectByName(name); if (o) nodes = [o]; }
		const fixed = Array.isArray(cfg.anchors?.[name]) ? new THREE.Vector3(...cfg.anchors[name]) : null;
		const list = nodes?.length ? nodes.map((node) => ({ name, node })) : fixed ? [{ name, fixed }] : [];
		anchorCache.set(name, list);
		return list;
	}
	const _ap = new THREE.Vector3();
	// nearest anchor (XZ distance) to p among names, within snap; writes its world position into out
	function nearest(names, p, snap, out) {
		if (!names?.length) return null;
		let best = null, bd = (snap ?? 0.3) ** 2;
		for (const n of names) for (const a of anchorsOf(n)) {
			if (a.node) a.node.getWorldPosition(_ap); else _ap.copy(a.fixed);
			const d = (_ap.x - p.x) ** 2 + (_ap.z - p.z) ** 2;
			if (d <= bd) { bd = d; best = a.name; out.copy(_ap); }
		}
		return best;
	}

	// ------------------------------------------------------------------ preset helpers
	const merged = new Map();
	function presetFor(name, anchor) {
		const p = presets[name];
		if (!p) return null;
		if (!anchor || !p.byAnchor?.[anchor]) return p;
		const key = name + "@" + anchor;
		if (!merged.has(key)) merged.set(key, { ...p, ...p.byAnchor[anchor] });
		return merged.get(key);
	}
	const spanCache = new Map();
	function span(name, depth = 0) { // how long after t0 a preset (and its children) can still show something
		if (spanCache.has(name)) return spanCache.get(name);
		const p = presets[name];
		if (!p || depth > 6) return 0;
		let s = (p.delay || 0) + (p.duration || 0) + (p.life || 0) + (p.type === "stream" ? 1.5 : 0);
		for (const w of p.with || []) s = Math.max(s, (w.repeat ? Math.max(w.until ?? 0, w.delay || 0) : w.delay || 0) + span(w.preset, depth + 1));
		spanCache.set(name, s);
		return s;
	}
	function resolve(name, data, clip) {
		const what = data?.what ?? data?.into;
		for (const k of [clip && `${clip}:${name}`, what != null && `${name}:${what}`, name]) if (k && k in evMap) return evMap[k];
		return presets[name] ? name : null;
	}
	let maxSpan = 0;
	for (const v of Object.values(evMap)) if (v) maxSpan = Math.max(maxSpan, span(v));

	// ------------------------------------------------------------------ GPU side
	const shared = { atlas: makeAtlas(), tint: { value: new THREE.Color(1, 1, 1) } };
	const bits = makeLayer(tier.bits, false, shared);
	const soft = makeLayer(tier.soft, true, shared);
	const group = new THREE.Group();
	group.name = "fx_cooking";
	group.add(bits.mesh, soft.mesh);
	parent?.add(group);

	// ------------------------------------------------------------------ ambient wok steam
	const amb = cfg.ambient?.wok || {};
	let wokHeat = typeof ctx.wokHeat === "number" ? ctx.wokHeat : amb.heat ?? 1;
	let wokAnchor = null;
	const wokPos = new THREE.Vector3();
	function wokOrigin(out) {
		if (wokAnchor) return toV3(wokAnchor, out);
		const a = anchorsOf(amb.anchor || "socket_steam").find((x) => x.node?.parent?.name === "prop_wok" || x.node?.parent?.parent?.name === "prop_wok") || anchorsOf(amb.anchor || "socket_steam")[0];
		if (a?.node) return a.node.getWorldPosition(out);
		if (a?.fixed) return out.copy(a.fixed);
		return out.set(1.23, 0.98, -0.17);
	}

	// ------------------------------------------------------------------ manual emits
	const manual = [];
	let manualId = 1, now = 0;

	// ------------------------------------------------------------------ effect evaluation
	const UP = new THREE.Vector3(0, 1, 0);
	const tmp = { o: new THREE.Vector3(), f: new THREE.Vector3(), r: new THREE.Vector3(), tgt: new THREE.Vector3(), hand: new THREE.Vector3(), a: new THREE.Vector3(), b: new THREE.Vector3() };
	const colorCache = new Map();
	const col = (hex, k = 1) => { const key = hex + "*" + k; if (!colorCache.has(key)) colorCache.set(key, new THREE.Color(hex).multiplyScalar(k)); return colorCache.get(key); };
	const cellOf = (name) => Math.max(0, CELLS.indexOf(name));
	const countOf = (p, scale) => Math.max(1, Math.round((p.count || 1) * tier.k * (scale ?? 1)));
	let effects = 0;

	// a "base" is where an effect lives: origin o, frame (f forward, r right), floor y, optional target
	function makeBase(o, f, floorY, anchor, target, seed, scale) {
		return { o: o.clone(), f: f.clone(), r: new THREE.Vector3().crossVectors(f, UP).normalize(), floor: floorY, anchor, target: target ? target.clone() : null, seed, scale: scale ?? 1 };
	}
	// base for an event at a rat standing at P facing yaw (ground = P.y)
	// real: where the director saw it happen ({tip, lip, paws, under, tool}: director.js, noteEffects); at.real says which of them
	function baseFromPose(pname, P, yaw, seed, scale, real) {
		const p0 = presets[pname];
		if (!p0) return null;
		const at = p0.at || {};
		const f = tmp.f.set(Math.sin(yaw), 0, Math.cos(yaw));
		if (real?.[at.real]) {
			const w = at.real, o = tmp.o.copy(real[w]), u = real.under[w];
			if (at.level) o.y = Math.max(o.y, u.y); // (at the top of what is in there)
			if (w === "lip") { director.lipOf?.(real.tool, o); o.y -= 0.004; } // (it is still being poured, and moves)
			const p = presetFor(pname, u.in === "wok" ? "socket_wok_center" : null);
			return { p, base: makeBase(o, f, p.floor === "none" ? -Infinity : u.y, null, p.type === "stream" ? tmp.tgt.set(o.x + f.x * 0.004, u.y, o.z + f.z * 0.004) : null, seed, scale) };
		}
		const hand = tmp.hand.copy(P).addScaledVector(f, at.reach ?? 0.08).addScaledVector(UP, at.height ?? 0.06);
		const anchor = nearest(at.anchors, hand, at.snap, tmp.a);
		const top = anchor ? 0 : director?.ground?.(hand.x, hand.z, P.y + 0.06, 0) || 0, on = top > P.y && top < P.y + 0.06 ? top : P.y; // it stands on the counter and cuts on the board before it
		hand.y += on - P.y;
		const o = tmp.o.copy(anchor ? tmp.a : hand);
		if (anchor) { o.y += at.anchorLift || 0; if (at.offset) o.add(tmp.b.fromArray(at.offset)); }
		const p = presetFor(pname, anchor);
		const floorY = p.floor === "none" ? -Infinity : p.floor === "ground" ? on : anchor ? tmp.a.y : on;
		const target = p.type === "stream" ? streamTarget(p, o, f) : null;
		return { p, base: makeBase(o, f, floorY, anchor, target, seed, scale) };
	}
	function streamTarget(p, o, f) {
		const to = p.to || {};
		const probe = tmp.b.copy(o).addScaledVector(f, to.reach ?? 0.03);
		const hit = nearest(to.anchors, probe, to.snap, tmp.tgt);
		if (hit) { tmp.tgt.y += to.lift || 0; return tmp.tgt; }
		return tmp.tgt.copy(probe).addScaledVector(UP, -(to.drop ?? 0.08));
	}

	function run(p, base, age, depth = 0) {
		if (!p || (age -= p.delay || 0) < 0) return;
		effects++;
		const own = (p.duration || 0) + (p.life || 0) + (p.type === "stream" ? 2 : 0);
		if (age <= own) {
			if (p.type === "burst") burst(p, base, age);
			else if (p.type === "steam") steam(p, base, age);
			else if (p.type === "stream") stream(p, base, age);
		}
		if (depth > 5 || !p.with) return;
		p.with.forEach((w, wi) => {
			const cp = presets[w.preset];
			if (!cp) return warn(`unknown child preset '${w.preset}'`);
			const cs = span(w.preset);
			for (let k = 0; k < 400; k++) {
				const d = (w.delay || 0) + k * (w.repeat || 0);
				if (k > 0 && (!w.repeat || d > (w.until ?? 0))) break;
				const a = age - d;
				if (a < 0) break;
				if (a > cs) continue;
				const cb = Object.create(base);
				cb.seed = hashU(base.seed ^ Math.imul(wi + 1, 0x27d4eb2d) ^ Math.imul(k + 1, 0x165667b1));
				if (w.at === "end" && base.target) { cb.o = base.target; cb.floor = base.target.y; cb.target = null; }
				else if (w.at === "floor" && isFinite(base.floor)) { cb.o = new THREE.Vector3(base.o.x, base.floor, base.o.z); }
				run(presetFor(w.preset, base.anchor), cb, a, depth + 1);
			}
		});
	}

	const _d = new THREE.Vector3(), _t1 = new THREE.Vector3(), _t2 = new THREE.Vector3(), _p = new THREE.Vector3(), _v = new THREE.Vector3();
	// local dir [x right, y up, z forward] -> world, then a random direction inside a cone of `spread` deg
	function coneDir(p, base, u1, u2, out) {
		const d = p.dir || [0, 1, 0];
		_d.set(0, 0, 0).addScaledVector(base.r, d[0]).addScaledVector(UP, d[1]).addScaledVector(base.f, d[2]).normalize();
		const th = THREE.MathUtils.degToRad(p.spread ?? 30) * Math.sqrt(u1), ph = u2 * Math.PI * 2;
		_t1.copy(Math.abs(_d.y) < 0.9 ? UP : base.f).cross(_d).normalize();
		_t2.crossVectors(_d, _t1);
		return out.copy(_d).multiplyScalar(Math.cos(th)).addScaledVector(_t1, Math.sin(th) * Math.cos(ph)).addScaledVector(_t2, Math.sin(th) * Math.sin(ph));
	}
	// closed-form ballistic with linear drag k and gravity g (down)
	function ballistic(p0, v, g, k, a, outP, outV) {
		if (k > 1e-4) {
			const ek = Math.exp(-k * a), e = (1 - ek) / k;
			outP.set(p0.x + v.x * e, p0.y + (v.y + g / k) * e - (g * a) / k, p0.z + v.z * e);
			if (outV) outV.set(v.x * ek, (v.y + g / k) * ek - g / k, v.z * ek);
		} else {
			outP.set(p0.x + v.x * a, p0.y + v.y * a - 0.5 * g * a * a, p0.z + v.z * a);
			if (outV) outV.set(v.x, v.y - g * a, v.z);
		}
	}
	const _p0 = new THREE.Vector3(), _v0 = new THREE.Vector3(), _pc = new THREE.Vector3(), _vc = new THREE.Vector3();
	function burst(p, base, age) {
		const n = countOf(p, base.scale), s = base.seed;
		const layer = p.layer === "soft" ? soft : bits;
		const g = p.gravity ?? 9.8, k = p.drag || 0, life = p.life || 1, scale = base.scale;
		const cells = p.cells || ["dot"], cols = p.colors || ["#ffffff"];
		for (let i = 0; i < n; i++) {
			const R = (j) => rnd(s, i * 17 + j);
			const birth = R(0) * (p.duration || 0), a = age - birth, li = life * (0.7 + 0.3 * R(1));
			if (a < 0 || a > li) continue;
			coneDir(p, base, R(2), R(3), _v0).multiplyScalar(range(p.speed, R(4)));
			const rr = (p.radius || 0) * Math.sqrt(R(5)), ra = R(6) * Math.PI * 2;
			_p0.copy(base.o).addScaledVector(base.r, Math.cos(ra) * rr).addScaledVector(base.f, Math.sin(ra) * rr);
			ballistic(_p0, _v0, g, k, a, _p, _v);
			let rest = false, tSpin = a;
			const floor = base.floor;
			if (g > 0 && isFinite(floor) && _p.y < floor && _p0.y >= floor) {
				let lo = 0, hi = a; // first downward crossing of the floor
				for (let it = 0; it < 14; it++) { const m = (lo + hi) / 2; ballistic(_p0, _v0, g, k, m, _pc); if (_pc.y > floor) lo = m; else hi = m; }
				const tc = hi;
				if (p.splat) continue; // droplets vanish on contact (the child splash carries the impact)
				ballistic(_p0, _v0, g, k, tc, _pc, _vc);
				const vy2 = -_vc.y * (p.bounce || 0), hop = (2 * vy2) / g, tb = a - tc;
				const slide = 0.4;
				if (tb < hop) _p.set(_pc.x + _vc.x * slide * tb, floor + vy2 * tb - 0.5 * g * tb * tb, _pc.z + _vc.z * slide * tb);
				else { _p.set(_pc.x + _vc.x * slide * hop, floor, _pc.z + _vc.z * slide * hop); rest = true; tSpin = tc + hop; }
				_p.y += 0.0015;
				_v.set(_vc.x, vy2 - g * tb, _vc.z);
			}
			const u = a / li;
			let size = range(p.size, R(7)) * (1 + ((p.grow ?? 1) - 1) * u) * Math.sqrt(scale);
			let alpha = p.alpha ?? 1;
			if (layer === bits) size *= 1 - smooth(0.78, 1, u) * 0.9; // bits shrink away
			else alpha *= fadeEnv(u, p.fade);
			if (size <= 1e-5) continue;
			const rot = R(8) * Math.PI * 2 + (p.spin || 0) * (R(9) - 0.5) * 2 * tSpin;
			const c = col(cols[Math.floor(R(10) * cols.length) % cols.length], p.brightness);
			const st = rest ? 0 : p.stretch || 0;
			if (!layer.push(_p, size, st, rot, cellOf(cells[Math.floor(R(11) * cells.length) % cells.length]), c, alpha, _v)) return;
		}
	}
	function steamPuff(p, base, i, a, li, s, heat) {
		const R = (j) => rnd(s, i * 13 + j);
		const u = a / li;
		const rr = (p.radius || 0.04) * Math.sqrt(R(1)), ra = R(2) * Math.PI * 2;
		const rise = (p.rise ?? 0.15) * (1 - Math.pow(1 - u, 1.7)) * (heat == null ? 1 : 0.55 + 0.45 * heat);
		const dr = (p.drift ?? 0.03) * u, ph = R(3) * 6.283;
		_p.copy(base.o);
		_p.x += Math.cos(ra) * rr + Math.sin(ph + u * 4.0) * dr + 0.25 * rise * Math.sin(ph * 2.0);
		_p.z += Math.sin(ra) * rr + Math.cos(ph * 1.3 + u * 3.3) * dr;
		_p.y += rise;
		const size = range(p.size, R(4)) * (1 + ((p.grow ?? 2) - 1) * Math.pow(u, 0.8)) * Math.sqrt(base.scale);
		let alpha = (p.alpha ?? 0.5) * fadeEnv(u, p.fade);
		if (heat != null) alpha *= Math.min(1, 0.25 + heat);
		const cells = p.cells || ["puff"], cols = p.colors || ["#ffffff"];
		const rot = R(5) * 6.283 + (R(6) - 0.5) * 1.2 * u;
		return soft.push(_p, size, 0, rot, cellOf(cells[Math.floor(R(7) * cells.length) % cells.length]), col(cols[Math.floor(R(8) * cols.length) % cols.length], p.brightness), alpha, null);
	}
	function steam(p, base, age) {
		const n = countOf(p, base.scale), life = p.life || 1.5;
		for (let i = 0; i < n; i++) {
			const birth = rnd(base.seed, i * 13) * (p.duration || 0), a = age - birth, li = life * (0.75 + 0.25 * rnd(base.seed, i * 13 + 9));
			if (a < 0 || a > li) continue;
			if (!steamPuff(p, base, i, a, li, base.seed, null)) return;
		}
	}
	function ambient(p, base, t, heat) {
		if (heat <= 0.001) return;
		const n = countOf(p, 1), life = p.life || 2.5;
		for (let i = 0; i < n; i++) {
			const ph = t / life + (i + rnd(base.seed, i) * 0.6) / n;
			const cyc = Math.floor(ph), u = ph - cyc;
			const s = hashU(base.seed ^ Math.imul(cyc + 7, 0x2c1b3c6d) ^ Math.imul(i + 1, 0x297a2d39));
			if (rnd(s, 99) > heat * 1.15) continue; // fewer puffs at low heat
			if (!steamPuff(p, base, i, u * life, life, s, heat)) return;
		}
	}
	function stream(p, base, age) {
		if (!base.target) return;
		const A = base.o, B = base.target, s = base.seed;
		const n = countOf(p, base.scale), speed = p.speed || 1;
		const len = Math.max(0.01, A.distanceTo(B)), travel = len / speed, rate = n / travel;
		const dur = p.duration || 1;
		const j1 = Math.floor(Math.min(age, dur) * rate), j0 = Math.max(0, Math.ceil((age - travel) * rate));
		const cols = p.colors || ["#ffffff"], cell = cellOf((p.cells || ["drop"])[0]);
		const arc = p.arc || 0, jit = p.jitter || 0;
		const at = (u, out) => {
			const h = 1 - (1 - u) * (1 - u); // leaves the lip fast horizontally, then falls
			out.set(lerp(A.x, B.x, h), lerp(A.y, B.y, Math.pow(u, 1.5)) + arc * 4 * u * (1 - u), lerp(A.z, B.z, h));
			return out;
		};
		for (let j = j0; j <= j1; j++) {
			const a = age - j / rate;
			if (a < 0) continue;
			const u = Math.min(1, (a * speed) / len);
			at(u, _p);
			at(Math.min(1, u + 0.02), _v).sub(_p);
			const sl = _v.length();
			if (sl > 1e-6) _v.multiplyScalar(speed / sl);
			const R = (q) => rnd(s, j * 7 + q);
			_p.addScaledVector(base.r, (R(1) - 0.5) * jit * (0.4 + u)).addScaledVector(base.f, (R(2) - 0.5) * jit * (0.4 + u));
			// the head of a fresh stream and the tail of a finished one taper
			const head = smooth(0, 0.1, (Math.min(age, dur) - j / rate) * speed / len + 0.02);
			const tail = age > dur ? smooth(0, 0.15, 1 - (age - dur) / travel) : 1;
			const size = range(p.size, 0.5 + 0.5 * Math.sin(j * 0.45 + (s % 97))) * (1 - (p.taper ?? 0.25) * u) * (0.5 + 0.5 * head) * (0.6 + 0.4 * tail) * Math.sqrt(base.scale);
			if (!(p.layer === "soft" ? soft : bits).push(_p, size, p.stretch || 0, 0, cell, col(cols[Math.floor(R(4) * cols.length) % cols.length], p.brightness), p.alpha ?? 1, _v)) return;
		}
	}

	// ------------------------------------------------------------------ director events -> effects
	const poseMemo = new WeakMap();
	const _P = new THREE.Vector3();
	function poseOf(e) { // rat position and yaw at the event time (pure: from the director's schedule)
		if (poseMemo.has(e)) return poseMemo.get(e);
		let P = null, yaw = 0;
		const segs = director?.schedule?.segments?.[e.rat];
		if (segs?.length) {
			let sg = segs[segs.length - 1];
			for (const x of segs) if (e.t >= x.t0 && e.t < x.t1) { sg = x; break; }
			P = (sg.pos ? sg.pos(e.t) : sg.p)?.clone?.() || null;
			yaw = typeof sg.yaw === "function" ? sg.yaw(e.t) : sg.yaw ?? 0;
		}
		if (!P && e.pos) P = toV3(e.pos);
		if (e.yaw != null) yaw = e.yaw;
		if (!P) { const ro = director?.ratObjects?.[e.rat]; if (ro) { P = ro.position.clone(); yaw = ro.rotation.y; } } // not pure; last resort
		const r = P ? { P, yaw } : null;
		if (typeof e === "object") poseMemo.set(e, r);
		return r;
	}
	const liveEvents = []; // only when the director has onEvent but no eventsBetween (not seek-safe)
	let unsub = null;
	function attach(d) {
		unsub?.();
		unsub = null;
		director = d;
		liveEvents.length = 0;
		if (d && !d.eventsBetween && d.onEvent) {
			warn("director has no eventsBetween(); falling back to onEvent (effects will not survive seeking)");
			const u = d.onEvent((e) => { liveEvents.push(e); if (liveEvents.length > 256) liveEvents.shift(); });
			unsub = typeof u === "function" ? u : null;
		}
	}
	attach(director);
	function directorEvents(rt) {
		if (!director) return [];
		if (!director.eventsBetween) return liveEvents.filter((e) => e.t <= rt && e.t > rt - maxSpan).map((e) => ({ e, shift: 0 }));
		const T = director.duration || Infinity;
		const out = director.eventsBetween(rt - maxSpan, rt).map((e) => ({ e, shift: 0 }));
		if (isFinite(T) && rt - maxSpan < 0) for (const e of director.eventsBetween(rt - maxSpan + T, T)) out.push({ e, shift: -T });
		return out;
	}

	// ------------------------------------------------------------------ frame
	const _wok = new THREE.Vector3();
	const wokBaseSeed = strHash("wok_steam");
	const _cam = new THREE.Vector3(), _camDir = new THREE.Vector3();
	function update(dt, t) {
		now = t ?? now + (dt || 0);
		bits.begin();
		soft.begin();
		effects = 0;
		// ambient wok steam (engine time)
		const wp = presets[amb.preset || "wok_steam"];
		// an empty (dry or oiled) wok only shimmers: the full plume is for food in it (amb.emptyHeat x the burner heat, default none)
		const wst = director?.objectState?.(amb.object || "wok");
		const heat = wokHeat * (wst == null || !/^(empty|dry|_)$/.test(wst) ? 1 : amb.emptyHeat ?? 0);
		// props.js draws it with the pot's soft noise steam when it can; the sprite puffs read as grey balls over the dark wok
		if (propsApi?.setWokSteam) propsApi.setWokSteam(heat);
		else if (wp && heat > 0.01) { wokOrigin(_wok); ambient(wp, makeBase(_wok, new THREE.Vector3(0, 0, 1), -Infinity, null, null, wokBaseSeed, 1), now, heat); }
		// director clip events (recipe time, wrapped on the cycle)
		if (director && !director.dancing) {
			const T = director.duration || Infinity;
			let rt = director.recipeTime ?? director.time ?? now;
			if (isFinite(T)) rt = ((rt % T) + T) % T;
			for (const { e, shift } of directorEvents(rt)) {
				const pname = resolve(e.name, e.data, e.clip);
				if (!pname || !presets[pname]) continue;
				const et = e.t + shift, age = rt - et;
				if (age < 0 || age > span(pname)) continue;
				if (presets[pname].when && !(e.at && new RegExp(presets[pname].when).test(e.at.state))) continue; // (only while that is in the vessel)
				const pose = poseOf(e);
				if (!pose) continue;
				const seed = hashU(strHash(e.rat) ^ Math.imul(Math.round(e.t * 1000), 0x9e3779b1) ^ strHash(e.name));
				const r = baseFromPose(pname, pose.P, pose.yaw, seed, e.data?.fxScale, e.at);
				if (r) run(r.p, r.base, age);
			}
		}
		// manual emits (engine time)
		for (let i = manual.length - 1; i >= 0; i--) {
			const m = manual[i];
			const age = now - m.t0;
			if (age > m.span + 1) { if (age > m.span + 30) manual.splice(i, 1); continue; }
			if (age >= 0) run(m.p, m.base, age);
		}
		camera = ctx.camera || camera;
		if (camera) { camera.getWorldPosition(_cam); camera.getWorldDirection(_camDir); }
		bits.end();
		soft.end(camera ? _cam : null, _camDir);
	}

	function emit(name, o = {}) {
		const pname = presets[name] ? name : resolve(name, o.data, o.clip);
		const p0 = presets[pname];
		if (!p0) { warn(`emit: no preset for '${name}'`); return 0; }
		const seed = o.seed != null ? hashU(o.seed) : hashU(strHash(name) ^ Math.imul(manualId, 0x85ebca6b));
		const f = new THREE.Vector3(0, 0, 1);
		if (o.dir) { toV3(o.dir, f); f.y = 0; if (f.lengthSq() < 1e-8) f.set(0, 0, 1); f.normalize(); }
		const at = p0.at || {};
		const pos = toV3(o.pos);
		let base, p = p0;
		if (pos) {
			// keep the given origin; borrow the nearest anchor only for the floor and colour variant
			const anchor = nearest(at.anchors, pos, at.snap, tmp.a);
			p = presetFor(pname, anchor);
			const floorY = o.floor ?? (p.floor === "none" ? -Infinity : anchor && p.floor !== "ground" ? tmp.a.y : pos.y - (p.fall ?? 0.06));
			const target = o.target ? toV3(o.target) : p.type === "stream" ? streamTarget(p, pos, f) : null;
			base = makeBase(pos, f, floorY, anchor, target, seed, o.scale);
		} else {
			const a = (at.anchors || []).map((n) => anchorsOf(n)[0]).find(Boolean);
			if (!a) { warn(`emit: '${name}' needs pos (no anchor found)`); return 0; }
			const P = a.node ? a.node.getWorldPosition(new THREE.Vector3()) : a.fixed.clone();
			P.addScaledVector(f, -(at.reach ?? 0.08)).y -= at.height ?? 0.06;
			const r = baseFromPose(pname, P, Math.atan2(f.x, f.z), seed, o.scale);
			p = r.p;
			base = r.base;
			if (o.target) base.target = toV3(o.target);
			if (o.floor != null) base.floor = o.floor;
		}
		const id = manualId++;
		manual.push({ id, p, base, t0: o.t0 ?? now, span: span(pname) });
		return id;
	}

	const api = {
		object: group,
		presets, config: cfg,
		emit,
		cancel(id) { const i = manual.findIndex((m) => m.id === id); if (i >= 0) manual.splice(i, 1); },
		clear() { manual.length = 0; },
		setWokHeat(v) { wokHeat = THREE.MathUtils.clamp(Number(v) || 0, 0, 1); },
		get wokHeat() { return wokHeat; },
		setWokAnchor(v) { wokAnchor = v?.isObject3D ? v : v ? toV3(v) : null; },
		setDirector: attach,
		setCamera(c) { camera = c; },
		setTint(c) { shared.tint.value.set(c); },
		resolve,
		list: () => director.eventsBetween(0, director.duration).flatMap((e) => { const n = resolve(e.name, e.data, e.clip), q = presets[n] && poseOf(e), r = q && baseFromPose(n, q.P, q.yaw, 1); return r ? [{ t: e.t, rat: e.rat, clip: e.clip, event: e.name, preset: n, at: r.base.o.toArray(), floor: r.base.floor }] : []; }), // everything the round sets off (tools)
		stats: () => ({ bits: bits.count, soft: soft.count, effects, drawCalls: (bits.count ? 1 : 0) + (soft.count ? 1 : 0) }),
		update,
	};
	function dispose() {
		unsub?.();
		group.removeFromParent();
		for (const l of [bits, soft]) { l.mesh.geometry.dispose(); l.mesh.material.dispose(); }
		shared.atlas.dispose();
		manual.length = 0;
	}
	// wok steam follows the wok burner: props.setBurner("prop_wok", v) is called by the director
	const offBurner = propsApi?.onBurner?.((vessel, v) => { if (vessel === "prop_wok") api.setWokHeat(v); });
	const disposeAll = () => { offBurner?.(); dispose(); };
	if (cfg.tint) api.setTint(cfg.tint); // unlit FX under the warm room light (fx.json tint): pure white turned blue after the grade's white balance
	return { api, update, dispose: disposeAll };
}

function fadeEnv(u, f) {
	const [fi, fo] = f || [0.1, 0.6];
	return smooth(0, Math.max(1e-3, fi), u) * (1 - smooth(fo, 1, u));
}

async function loadConfig(url) {
	try {
		const r = await fetch(url);
		if (!r.ok) throw new Error(r.status);
		return await r.json();
	} catch (e) {
		warn(`could not load ${url} (${e.message}); using a minimal steam-only fallback`);
		return { events: { steam: "steam_burst" }, presets: { steam_burst: { type: "steam", layer: "soft", count: 10, duration: 0.8, life: 1.6, size: [0.02, 0.03], grow: 2.5, rise: 0.18, alpha: 0.5, at: { reach: 0.08, height: 0.06 } }, wok_steam: { type: "ambient", layer: "soft", count: 12, life: 2.6, size: [0.018, 0.028], grow: 2.5, rise: 0.2, alpha: 0.45, radius: 0.06 } }, ambient: { wok: { preset: "wok_steam", anchor: "socket_steam", heat: 1 } } };
	}
}

// ------------------------------------------------------------------------------------------ layers
function makeLayer(max, isSoft, shared) {
	const geo = new THREE.InstancedBufferGeometry();
	geo.setAttribute("position", new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
	geo.setIndex([0, 1, 2, 0, 2, 3]);
	const attr = (name, size) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(max * size), size); a.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(name, a); return a; };
	const aPos = attr("iPos", 3), aVel = attr("iVel", 3), aCol = attr("iColor", 4), aMisc = attr("iMisc", 4);
	geo.instanceCount = 0;
	// staging (soft instances are depth-sorted before upload)
	const sPos = new Float32Array(max * 3), sVel = new Float32Array(max * 3), sCol = new Float32Array(max * 4), sMisc = new Float32Array(max * 4);
	const depth = new Float32Array(max);
	const order = [];
	const mat = new THREE.ShaderMaterial({
		uniforms: { uAtlas: { value: shared.atlas }, uTint: shared.tint },
		transparent: isSoft, depthWrite: !isSoft, premultipliedAlpha: isSoft, blending: THREE.NormalBlending,
		vertexShader: /* glsl */ `
			attribute vec3 iPos, iVel; attribute vec4 iColor, iMisc;
			varying vec2 vUv; varying vec4 vCol;
			void main(){
				vec4 vp = viewMatrix * vec4(iPos, 1.0);
				vec2 c = position.xy;
				float size = iMisc.x, st = iMisc.y, rot = iMisc.z, cell = iMisc.w;
				vec2 ax = vec2(cos(rot), sin(rot)), ay = vec2(-ax.y, ax.x);
				float k = 1.0;
				if (st > 0.0) {
					vec2 d = (viewMatrix * vec4(iVel, 0.0)).xy;
					float L = length(d);
					if (L > 1e-4) { ay = d / L; ax = vec2(ay.y, -ay.x); k = 1.0 + st * L; }
				}
				vp.xy += (ax * c.x + ay * c.y * k) * size;
				gl_Position = projectionMatrix * vp;
				vec2 cxy = vec2(mod(cell, ${GRID}.0), floor(cell / ${GRID}.0));
				vec2 q = c * 0.5 + 0.5;
				vUv = vec2((cxy.x + q.x) / ${GRID}.0, 1.0 - (cxy.y + 1.0 - q.y) / ${GRID}.0);
				vCol = iColor;
			}`,
		fragmentShader: /* glsl */ `
			uniform sampler2D uAtlas; uniform vec3 uTint;
			varying vec2 vUv; varying vec4 vCol;
			void main(){
				vec4 tx = texture2D(uAtlas, vUv); // premultiplied on upload: no dark fringes from filtering
				${isSoft ? "float a = tx.a * vCol.a; if (a < 0.003) discard; gl_FragColor = vec4(tx.rgb * vCol.rgb * uTint * vCol.a, a);" : "if (tx.a * vCol.a < 0.5) discard; gl_FragColor = vec4(tx.rgb / max(tx.a, 1e-3) * vCol.rgb * uTint, 1.0);"}
				#include <tonemapping_fragment>
				#include <colorspace_fragment>
			}`,
	});
	const mesh = new THREE.Mesh(geo, mat);
	mesh.name = isSoft ? "fx_soft" : "fx_bits";
	mesh.frustumCulled = false; // positions are world-space in the attributes
	mesh.matrixAutoUpdate = false;
	mesh.renderOrder = isSoft ? 12 : 0;
	const L = {
		mesh, count: 0,
		begin() { L.count = 0; },
		push(p, size, st, rot, cell, c, alpha, v) {
			if (L.count >= max) return false;
			const i = L.count++;
			sPos[i * 3] = p.x; sPos[i * 3 + 1] = p.y; sPos[i * 3 + 2] = p.z;
			sVel[i * 3] = v ? v.x : 0; sVel[i * 3 + 1] = v ? v.y : 0; sVel[i * 3 + 2] = v ? v.z : 0;
			sCol[i * 4] = c.r; sCol[i * 4 + 1] = c.g; sCol[i * 4 + 2] = c.b; sCol[i * 4 + 3] = alpha;
			sMisc[i * 4] = size; sMisc[i * 4 + 1] = st; sMisc[i * 4 + 2] = rot; sMisc[i * 4 + 3] = cell;
			return true;
		},
		end(cam, camDir) {
			const n = L.count;
			order.length = n;
			for (let i = 0; i < n; i++) order[i] = i;
			if (isSoft && cam) {
				for (let i = 0; i < n; i++) depth[i] = (sPos[i * 3] - cam.x) * camDir.x + (sPos[i * 3 + 1] - cam.y) * camDir.y + (sPos[i * 3 + 2] - cam.z) * camDir.z;
				order.sort((a, b) => depth[b] - depth[a] || a - b);
			}
			for (let k = 0; k < n; k++) {
				const i = order[k];
				for (let c = 0; c < 3; c++) { aPos.array[k * 3 + c] = sPos[i * 3 + c]; aVel.array[k * 3 + c] = sVel[i * 3 + c]; }
				for (let c = 0; c < 4; c++) { aCol.array[k * 4 + c] = sCol[i * 4 + c]; aMisc.array[k * 4 + c] = sMisc[i * 4 + c]; }
			}
			for (const a of [aPos, aVel, aCol, aMisc]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; }
			geo.instanceCount = n;
			mesh.visible = n > 0;
		},
	};
	return L;
}

// ------------------------------------------------------------------------------------------ atlas
// 4x4 cells of 64 px, drawn once. Tintable cells are white/grey; instance colours multiply them.
function makeAtlas() {
	const S = GRID * CELL_PX;
	const cv = document.createElement("canvas");
	cv.width = cv.height = S;
	const g = cv.getContext("2d");
	const cell = (name, fn) => { const i = CELLS.indexOf(name); g.save(); g.translate((i % GRID) * CELL_PX + CELL_PX / 2, Math.floor(i / GRID) * CELL_PX + CELL_PX / 2); fn(); g.restore(); };
	const R = CELL_PX / 2 - 3;
	const circle = (x, y, r) => { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); };
	const radial = (x, y, r, stops) => { const gr = g.createRadialGradient(x, y, 0, x, y, r); for (const [o, c] of stops) gr.addColorStop(o, c); return gr; };
	// soft fluffy puff: a cluster of small gaussian-ish lobes around a denser core
	cell("puff", () => {
		for (const [x, y, r, a] of [[0, 3, R * 0.8, 0.3], [-11, -2, R * 0.5, 0.26], [11, 0, R * 0.48, 0.22], [-4, -12, R * 0.46, 0.28], [7, -10, R * 0.42, 0.2], [-8, 10, R * 0.4, 0.22], [9, 11, R * 0.38, 0.18]]) {
			g.fillStyle = radial(x, y, r, [[0, `rgba(255,255,255,${a})`], [0.5, `rgba(255,255,255,${a * 0.55})`], [1, "rgba(255,255,255,0)"]]);
			circle(x, y, r); g.fill();
		}
	});
	// a wisp: many faint lobes along a loose curl, no solid middle (a cartoon cloud of three bumps read as a white blob)
	cell("cloud", () => {
		for (let i = 0; i < 26; i++) {
			const u = i / 25, a = u * 5.2 + 0.6, d = R * (0.12 + 0.5 * u), r = R * (0.2 + 0.16 * ((i * 0.618) % 1));
			const x = Math.cos(a) * d + ((i * 7) % 5) - 2, y = Math.sin(a) * d * 0.8 + ((i * 5) % 7) - 3;
			g.fillStyle = radial(x, y, r, [[0, "rgba(255,255,255,0.2)"], [0.5, "rgba(255,255,255,0.1)"], [1, "rgba(255,255,255,0)"]]);
			circle(x, y, r); g.fill();
		}
	});
	// liquid bead: a cylinder-shaded disc (shading varies across x only), so beads stretched along the
	// velocity overlap into one continuous glossy ribbon
	cell("bead", () => {
		const lg = g.createLinearGradient(-R * 0.8, 0, R * 0.8, 0);
		for (const [o, c] of [[0, "#c9d2dc"], [0.22, "#ffffff"], [0.42, "#f2f5f8"], [0.8, "#dde3ea"], [1, "#bcc6d2"]]) lg.addColorStop(o, c);
		g.beginPath(); g.roundRect(-R * 0.8, -R, R * 1.6, R * 2, R * 0.35); g.fillStyle = lg; g.fill(); // full-height: no end caps inside a ribbon
	});
	// droplet: round leading end at the top of the cell (+y in the shader = along the velocity), tail below
	cell("drop", () => {
		g.beginPath();
		g.moveTo(0, 27);
		g.bezierCurveTo(5, 16, 17, 2, 17, -9);
		g.arc(0, -9, 17, 0, Math.PI, true);
		g.bezierCurveTo(-17, 2, -5, 16, 0, 27);
		g.fillStyle = radial(-5, -13, 30, [[0, "#ffffff"], [0.6, "#e8eef4"], [1, "#b8c4d0"]]);
		g.fill();
		g.lineWidth = 2.5; g.strokeStyle = "rgba(150,165,180,0.9)"; g.stroke();
		g.fillStyle = "#ffffff"; g.beginPath(); g.ellipse(-6, -14, 4, 6, -0.5, 0, Math.PI * 2); g.fill();
	});
	cell("dot", () => {
		circle(0, 0, R * 0.8);
		g.fillStyle = radial(-7, -8, R * 1.3, [[0, "#ffffff"], [0.5, "#e6e6e6"], [1, "#a8a8a8"]]);
		g.fill();
		g.lineWidth = 2.5; g.strokeStyle = "rgba(140,140,140,0.9)"; g.stroke();
		g.fillStyle = "#ffffff"; circle(-8, -9, 5); g.fill();
	});
	// scallion ring: thick annulus, pale core, darker rim (tinted green by the instance colour)
	cell("ring", () => {
		circle(0, 0, R * 0.9); g.fillStyle = "#9a9a9a"; g.fill();
		circle(0, 0, R * 0.78); g.fillStyle = "#e2e2e2"; g.fill();
		circle(0, 0, R * 0.55); g.fillStyle = "#ffffff"; g.fill();
		circle(0, 0, R * 0.3); g.fillStyle = "#cfcfcf"; g.fill();
		circle(2, 2, R * 0.14); g.fillStyle = "#f7f7f7"; g.fill();
	});
	// sliver: a small curved leaf piece of scallion green
	cell("sliver", () => {
		g.beginPath();
		g.moveTo(-24, 6); g.quadraticCurveTo(-4, -18, 24, -6); g.quadraticCurveTo(2, 4, -24, 6);
		g.fillStyle = "#e8e8e8"; g.fill();
		g.lineWidth = 3; g.strokeStyle = "#8e8e8e"; g.stroke();
		g.beginPath(); g.moveTo(-16, 2); g.quadraticCurveTo(0, -9, 18, -4); g.lineWidth = 2; g.strokeStyle = "#ffffff"; g.stroke();
	});
	// egg shell chip: irregular polygon, white membrane edge
	cell("shell", () => {
		g.beginPath();
		const pts = [[-20, -8], [-6, -22], [12, -17], [22, -2], [14, 16], [-4, 20], [-18, 10]];
		g.moveTo(...pts[0]); for (const p of pts.slice(1)) g.lineTo(...p); g.closePath();
		g.fillStyle = radial(-6, -8, 34, [[0, "#ffffff"], [1, "#ececec"]]); g.fill();
		g.lineWidth = 3; g.strokeStyle = "#c4c0b8"; g.stroke();
		g.lineWidth = 1.5; g.strokeStyle = "#ffffff"; g.beginPath(); g.moveTo(-14, -6); g.lineTo(-4, -16); g.lineTo(10, -12); g.stroke();
	});
	// yolk blob with a glossy highlight
	cell("yolk", () => {
		circle(0, 2, R * 0.85);
		g.fillStyle = radial(-6, -6, R * 1.4, [[0, "#ffffff"], [0.5, "#fafafa"], [1, "#d6d6d6"]]); g.fill();
		g.lineWidth = 2.5; g.strokeStyle = "rgba(200,190,170,0.9)"; g.stroke();
		g.fillStyle = "#ffffff"; g.beginPath(); g.ellipse(-8, -8, 7, 4.5, -0.6, 0, Math.PI * 2); g.fill();
	});
	// food chunk: rounded square with a lit top-left
	cell("chunk", () => {
		g.beginPath(); g.roundRect(-18, -16, 36, 32, 9);
		g.fillStyle = radial(-8, -8, 34, [[0, "#ffffff"], [1, "#b4b4b4"]]); g.fill();
		g.lineWidth = 2.5; g.strokeStyle = "#8c8c8c"; g.stroke();
	});
	// four-point sparkle
	cell("star", () => {
		g.fillStyle = radial(0, 0, R, [[0, "rgba(255,255,255,1)"], [0.35, "rgba(255,255,255,0.6)"], [1, "rgba(255,255,255,0)"]]);
		g.beginPath();
		for (let k = 0; k < 8; k++) { const a = (k * Math.PI) / 4, r = k % 2 ? 6 : R; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); }
		g.closePath(); g.fill();
	});
	const tex = new THREE.CanvasTexture(cv);
	tex.colorSpace = THREE.SRGBColorSpace;
	tex.premultiplyAlpha = true;
	tex.generateMipmaps = true;
	tex.minFilter = THREE.LinearMipmapLinearFilter;
	tex.anisotropy = 1;
	tex.name = "fx_atlas";
	return tex;
}
