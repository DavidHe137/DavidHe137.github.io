// Small tableware and food models built in code: the serving bowls (tomato-egg noodles), the little prep dishes, the egg
// plate, the dry noodle bundle and the pastry brush. Same envelopes as the primitives they replace (director standIn():
// grips, slots, nesting and the collision grid are unchanged). One vertex-coloured material, so they share a draw call.
//
//   dishModel("serving_bowl", "served") -> THREE.Group, or null for a type this file does not make
// Contents are a mesh named "fill" lying in its own XY plane (setLevel sinks and narrows it).
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

let _mat = null;
const _v = new THREE.Vector3();
const material = () => (_mat ||= new THREE.MeshStandardMaterial({ name: "dishes", vertexColors: true, roughness: 0.35, side: THREE.DoubleSide }));
const rng = (s) => () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const C = (c) => new THREE.Color(c);
// colour: a Color, or (position) -> Color
// (indexed: a corner is shaded once, not once for each of the six faces that meet in it. The colour goes by face, so that
// painted edges stay crisp: a corner between two colours is there twice)
function tint(geo, colour) {
	const p = geo.attributes.position, I = geo.index ? geo.index.array : Array.from({ length: p.count }, (_, i) => i), byFace = typeof colour === "function", v = new THREE.Vector3();
	const from = byFace ? [] : Array.from({ length: p.count }, (_, i) => i), col = [], index = byFace ? [] : I, at = new Map();
	if (!byFace) from.forEach(() => col.push(colour.r, colour.g, colour.b));
	else for (let i = 0; i < I.length; i += 3) {
		v.set(0, 0, 0); for (let k = 0; k < 3; k++) v.add(_v.fromBufferAttribute(p, I[i + k]));
		const c = colour(v.divideScalar(3));
		for (let k = 0; k < 3; k++) { const key = `${I[i + k]} ${c.r} ${c.g} ${c.b}`; let n = at.get(key); if (n === undefined) { at.set(key, (n = from.length)); from.push(I[i + k]); col.push(c.r, c.g, c.b); } index.push(n); }
	}
	const g = new THREE.BufferGeometry();
	for (const k of ["position", "normal"]) { const a = geo.attributes[k].array, b = new Float32Array(from.length * 3); from.forEach((q, i) => { b[i * 3] = a[q * 3]; b[i * 3 + 1] = a[q * 3 + 1]; b[i * 3 + 2] = a[q * 3 + 2]; }); g.setAttribute(k, new THREE.BufferAttribute(b, 3)); }
	g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
	g.setIndex(Array.from(index));
	return g;
}
const mesh = (parts) => { const m = new THREE.Mesh(mergeGeometries(parts), material()); m.castShadow = m.receiveShadow = true; return m; };
const lathe = (pts, seg = 40) => new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(Math.max(r, 1e-4), y)), seg);

// a footed bowl: outside glaze with a dashed band, cream inside, a dark line at the lip
function bowl(r, h, { out, inn, line, foot = 0.45 }) {
	const f = r * foot, wall = r * 0.05, fh = h * 0.08, O = [], I = [];
	O.push([f * 0.86, 0], [f, 0], [f * 1.02, fh]);
	for (let i = 1; i <= 14; i++) { const u = i / 14; O.push([f + (r - f) * Math.sin(u * 1.5), fh + (h - fh) * (1 - Math.cos(u * 1.5)) / (1 - Math.cos(1.5)) ** 1]); }
	const k = O[O.length - 1][0] / r; for (let i = 3; i < O.length; i++) O[i][0] = f + (O[i][0] - f) * ((r - f) / (r * k - f));
	for (let i = O.length - 1; i >= 2; i--) I.push([Math.max(O[i][0] - wall, 0), O[i][1] + (i === O.length - 1 ? 0 : wall * 0.5)]);
	I.push([0, fh + wall]);
	const band = (p) => {
		const u = p.y / h, a = Math.atan2(p.z, p.x);
		if (u > 0.95) return line;
if (u > 0.6 && u < 0.88 && Math.floor(((a + Math.PI) / (2 * Math.PI)) * 60) % 5 < 2) return inn; // a band of brush strokes
		return out;
	};
	return [tint(lathe(O, 60), band), tint(lathe([O[O.length - 1], I[0]], 60), line), tint(lathe(I, 60), (p) => (p.y / h > 0.93 ? line : inn))];
}

// strands coiled in a shallow mound: closed-ish loops of a thin three-sided tube
function strands(n, R, top, seed, cols, rad = 0.0017) {
	const r = rng(seed), out = [];
	for (let i = 0; i < n; i++) {
		const cx = (r() - 0.5) * R * 0.75, cz = (r() - 0.5) * R * 0.75, a0 = r() * 6.28, a1 = 3.2 + r() * 2.8, rr = R * (0.32 + r() * 0.36), ph = r() * 6.28, y0 = top * (0.55 + 0.45 * (i / n));
		const P = [];
		for (let k = 0; k <= 12; k++) {
			const a = a0 + (a1 * k) / 12, q = rr * (1 + 0.12 * Math.sin(3 * a + ph));
			let x = cx + Math.cos(a) * q, z = cz + Math.sin(a) * q * 0.85;
			const d = Math.hypot(x, z), m = R * 0.96; if (d > m) { x *= m / d; z *= m / d; }
			const e = Math.min(1, Math.hypot(x, z) / R);
			P.push(new THREE.Vector3(x, y0 * (1 - 0.75 * e * e) + 0.0012 * Math.sin(a * 2 + ph) + (k === 0 || k === 12 ? -0.004 : 0), z));
		}
		out.push(tint(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 26, rad, 4, false), cols[i % cols.length]));
	}
	return out;
}
const rings = (n, R, h, seed, cols) => { // chopped scallion: short hollow rounds, tumbled in a low heap
	const r = rng(seed), out = [];
	for (let i = 0; i < n; i++) {
		const a = r() * 6.28, d = R * Math.sqrt(r()), y = h * (1 - (d / R) ** 2) * (0.4 + 0.6 * r());
		const g = new THREE.CylinderGeometry(0.0026 + r() * 0.0008, 0.0026, 0.0024 + r() * 0.002, 7, 1, true);
		g.rotateX((r() - 0.5) * 1.8).rotateZ((r() - 0.5) * 1.8).translate(Math.cos(a) * d, y + 0.0016, Math.sin(a) * d);
		out.push(tint(g, cols[i % cols.length]));
	}
	return out;
};
function topping(R, y, seed, { n = 15, size = 1, tomato = 0.4, h = 0.007 } = {}) { // tomato wedges and soft egg curds in sauce
	const r = rng(seed), out = [], red = [C("#c22a14"), C("#d63a1c"), C("#b32210")], egg = [C("#f3b92e"), C("#f8cc4e"), C("#f0ad24")];
	for (let i = 0; i < n; i++) {
		const a = i * 2.4 + r() * 0.5, d = R * 0.74 * Math.sqrt((i + 0.4) / n), t = (i * 0.4142 + 0.1) % 1 < tomato;
		const g = new THREE.SphereGeometry(t ? 0.0108 : 0.0082 + r() * 0.0028, t ? 12 : 11, t ? 7 : 8), p = g.attributes.position;
		for (let k = 0; k < p.count; k++) { // a tomato piece: a rounded back and one flat cut face; an egg curd: a soft lump
			const x = p.getX(k), Y = p.getY(k), z = p.getZ(k);
			if (t) p.setXYZ(k, x * 1.05, Y * 0.85, Math.min(z, 0.0012) * 0.95);
			else { const w = 1 + 0.16 * Math.sin(x * 520 + i) * Math.cos(z * 470 + i * 2) + 0.1 * Math.sin(Y * 600 + i); p.setXYZ(k, x * w * 1.25, Y * w * 0.66, z * w); }
		}
		g.computeVertexNormals();
		if (t) g.rotateX(-0.9 - r() * 0.9).rotateZ((r() - 0.5) * 1.2);
		if (size !== 1) g.scale(size, size, size);
		g.rotateY(r() * 6.28).translate(Math.cos(a) * d, y + h * (1 - (d / R) ** 2) * (0.6 + 0.4 * ((i * 0.37) % 1)) + 0.001, Math.sin(a) * d);
		out.push(tint(g, t ? red[i % 3] : egg[i % 3]));
	}
	return out;
}
const disc = (R, y, c, seg = 32) => tint(new THREE.CircleGeometry(R, seg).rotateX(-Math.PI / 2).translate(0, y, 0), c);
// contents built y-up, turned into the XY plane of a "fill" mesh whose surface is at `fullY`
function fill(parts, fullY) {
	const m = mesh(parts);
	m.geometry.translate(0, -fullY, 0).rotateX(Math.PI / 2);
	m.name = "fill"; m.userData.fullY = fullY; m.position.y = fullY; m.rotation.x = -Math.PI / 2;
	return m;
}

const NOODLE = [C("#ecca7c"), C("#f2d792"), C("#e3bc68"), C("#f0d087")];
const GREENS = [C("#4f9a34"), C("#6bb544"), C("#8ccb62"), C("#3f8229")], WHITES = [C("#eef3dc"), C("#dfe9c0"), C("#f6f8ea")];
const cache = new Map();
export function dishModel(type, state) {
	const key = `${type}:${state || "_"}`;
	if (!cache.has(key)) cache.set(key, build(type, state));
	return cache.get(key)?.clone() ?? null;
}
function build(type, state) {
	const g = new THREE.Group();
	if (type === "serving_bowl") {
		const r = 0.06, h = 0.057;
		g.add(mesh(bowl(r, h, { out: C("#24477f"), inn: C("#efe6d2"), line: C("#17305c") })));
		if (state === "noodles") g.add(fill([disc(0.053, 0.038, C("#d9b062")), ...strands(26, 0.05, 0.018, 7, NOODLE).map((x) => x.translate(0, 0.038, 0))], 0.033));
		else if (state === "served" || state === "garnished") {
			const parts = [disc(0.055, 0.044, C("#c65a22")), ...strands(16, 0.053, 0.008, 7, NOODLE).map((x) => x.translate(0, 0.042, 0)), ...topping(0.045, 0.049, 11)];
			if (state === "garnished") parts.push(...rings(26, 0.034, 0.006, 5, GREENS).map((x) => x.translate(0, 0.0585, 0)));
			g.add(fill(parts, 0.033));
		} else if (state === "half") g.add(fill([disc(0.045, 0.024, C("#c65a22")), ...strands(12, 0.041, 0.008, 9, NOODLE).map((x) => x.translate(0, 0.023, 0)), ...topping(0.034, 0.028, 4).filter((x, i) => i % 3 !== 1), ...rings(7, 0.028, 0.003, 2, GREENS).map((x) => x.translate(0, 0.036, 0))], 0.024));
		else if (state === "eaten") g.add(fill([disc(0.04, 0.0165, C("#c65a22")), ...strands(5, 0.034, 0.004, 9, NOODLE).map((x) => x.translate(0, 0.0165, 0))], 0.0165));
		return g;
	}
	if (type === "morsel") { // what a rat takes out of a bowl: held between its paws (the origin), a noodle hangs down before them
		if (state === "noodle") {
			const P = [[-0.002, 0.007, -0.003], [0, 0.001, 0.001], [0.002, -0.009, 0.004], [-0.002, -0.02, 0.005], [0.001, -0.031, 0.003], [0.004, -0.037, 0.005]].map((p) => new THREE.Vector3(...p)), Q = P.map((p, i) => new THREE.Vector3(p.x * -1.3 + 0.0032, p.y * 0.74, p.z + 0.0018 * Math.sin(i * 1.7)));
			g.add(mesh([P, Q].map((L, i) => tint(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(L), 14, 0.0016, 6), NOODLE[i]))));
		} else {
			const t = state === "tomato", q = new THREE.SphereGeometry(t ? 0.0085 : 0.0078, 11, 8), p = q.attributes.position;
			for (let k = 0; k < p.count; k++) { const x = p.getX(k), y = p.getY(k), z = p.getZ(k), n = 1 + 0.14 * Math.sin(x * 520 + 1) * Math.cos(z * 470) + 0.1 * Math.sin(y * 600); if (t) p.setXYZ(k, x * 1.15, Math.min(y, 0.0024) * 0.95, z * 0.9); else p.setXYZ(k, x * n * 1.2, y * n * 0.75, z * n * 0.9); }
			q.computeVertexNormals(); g.add(mesh([tint(q, t ? C("#c8301a") : C("#f3b92e"))]));
		}
		return g;
	}
	if (type === "ladle_load") { // what the ladle carries from the wok to a bowl: y up here, the ladle's cup opens to +Z
		const m = mesh([disc(0.0335, 0, C("#c65a22"), 24), ...topping(0.031, 0.001, 5, { n: 9, size: 0.85 })]);
		m.geometry.rotateX(Math.PI / 2);
		m.name = "fx_ladle_load";
		g.add(m);
		return g;
	}
	if (type === "wok_raw_egg") { // the beaten egg just poured in: a ragged pool, thicker and paler where it starts to set
		const q = new THREE.RingGeometry(0.0001, 0.076, 44, 7).rotateX(-Math.PI / 2), p = q.attributes.position;
		for (let i = 0; i < p.count; i++) {
			const x = p.getX(i), z = p.getZ(i), an = Math.atan2(z, x), u = Math.hypot(x, z) / 0.076;
			const k = 1 + u * u * (0.05 * Math.sin(an * 3 + 1) + 0.04 * Math.sin(an * 7) + 0.02 * Math.sin(an * 13 + 2));
			p.setXYZ(i, x * k, 0.0012 + 0.0022 * Math.sin(u * 11 + 2 * Math.sin(an * 4)) * u + 0.005 * u ** 4, z * k);
		}
		q.computeVertexNormals();
		g.add(mesh([tint(q, (v) => C("#f4b52a").lerp(C("#fbe08a"), Math.max(0, Math.hypot(v.x, v.z) / 0.076 - 0.55) * 1.6 + Math.max(0, v.y - 0.002) * 60))]));
		return g;
	}
	if (type === "wok_whites") { g.add(mesh(rings(70, 0.058, 0.004, 9, WHITES))); return g; }
	if (type === "dish") {
		const r = 0.03, h = 0.0285;
		g.add(mesh(bowl(r, h, { out: C("#dcd3bf"), inn: C("#f2ebdc"), line: C("#5f7f8f") })));
		if (state === "whites" || state === "greens") g.add(fill([disc(0.021, 0.0125, state === "greens" ? GREENS[3] : WHITES[1], 18), ...rings(34, 0.021, 0.008, 3, state === "greens" ? GREENS : WHITES).map((x) => x.translate(0, 0.0125, 0))], 0.0165));
		else if (state === "oil") g.add(fill([disc(0.0245, 0.0165, (p) => C("#d9a01e").lerp(C("#a86f0c"), Math.min(1, Math.hypot(p.x, p.z) / 0.03)), 28)], 0.0165));
		return g;
	}
	if (type === "plate") {
		const white = C("#f1ebdf"), blue = C("#34568c");
		g.add(mesh([tint(lathe([[0.032, 0], [0.034, 0.0015], [0.05, 0.004], [0.06, 0.0075], [0.0598, 0.0085], [0.0565, 0.0077], [0.05, 0.0055], [0.038, 0.003], [0, 0.0026]], 48), (p) => { const d = Math.hypot(p.x, p.z); return d > 0.0565 ? blue : white; })]));
		return g;
	}
	if (type === "noodles" && state === "cooked") { // a nest of them, as one scoop lifts it
		g.add(fill([disc(0.03, 0.007, NOODLE[2]), ...strands(24, 0.036, 0.016, 5, NOODLE).map((x) => x.translate(0, 0.007, 0))], 0.02));
		return g;
	}
	if (type === "noodles" && state !== "gone") { // a dry bundle, tied in the middle
		const r = rng(4), parts = [];
		for (let i = 0; i < 34; i++) {
			const a = i * 2.4, d = 0.0108 * Math.sqrt((i + 0.5) / 34), j = (r() - 0.5) * 0.006;
			parts.push(tint(new THREE.CylinderGeometry(0.0011, 0.0011, 0.106, 4).rotateZ(Math.PI / 2).translate(j, 0.012 + Math.sin(a) * d, Math.cos(a) * d), NOODLE[i % 4]));
		}
		parts.push(tint(new THREE.CylinderGeometry(0.0123, 0.0123, 0.009, 20, 1, true).rotateZ(Math.PI / 2).translate(0, 0.012, 0), C("#a8352a")));
		g.add(mesh(parts));
		return g;
	}
	if (type === "pastry_brush" || type === "brush") { // grip at the origin, bristle tip at +Z 0.175
		const wood = C("#b9824a"), steel = C("#9a9894"), r = rng(8), parts = [];
		parts.push(tint(lathe([[0, 0], [0.0045, 0.002], [0.0055, 0.03], [0.004, 0.075], [0.006, 0.112], [0.0075, 0.122], [0, 0.122]], 14).scale(1, 1, 0.75).rotateX(Math.PI / 2), wood));
		parts.push(tint(new THREE.BoxGeometry(0.026, 0.0095, 0.016).translate(0, 0, 0.127), steel));
		for (let i = 0; i < 44; i++) {
			const x = ((i % 11) / 10 - 0.5) * 0.023, y = (Math.floor(i / 11) / 3 - 0.5) * 0.0065, L = 0.037 + r() * 0.005;
			parts.push(tint(new THREE.CylinderGeometry(0.0007, 0.0013, L, 4).rotateX(Math.PI / 2).rotateY(x * 5 + (r() - 0.5) * 0.05).translate(x * 1.12, y, 0.133 + L / 2), C(i % 3 ? "#ead9b4" : "#d9c08e")));
		}
		g.add(mesh(parts));
		return g;
	}
	return null;
}

// what is in the wok, by recipe state, in the wok's frame (y 0 = the inside of its base; the pool meets the wall at ~66 mm)
export function wokFood(state) {
	const sauce = (y) => disc(0.0665, y, (p) => C("#a92f12").lerp(C("#d9651f"), clamp((Math.hypot(p.x, p.z) - 0.03) / 0.04)), 40);
	const clamp = (x) => Math.min(1, Math.max(0, x));
	const at = (y) => (x) => x.translate(0, y, 0);
	const parts = {
		scramble: () => topping(0.075, 0.012, 21, { n: 30, size: 1.5, tomato: 0, h: 0.02 }),
		saucy: () => [sauce(0.014), ...topping(0.074, 0.015, 22, { n: 26, size: 1.4, tomato: 1, h: 0.012 })],
		final: () => [sauce(0.015), ...topping(0.08, 0.016, 23, { n: 40, size: 1.45, tomato: 0.42, h: 0.022 }), ...rings(26, 0.055, 0.012, 24, GREENS).map(at(0.032)), ...rings(12, 0.055, 0.012, 25, WHITES).map(at(0.032))],
		low: () => [sauce(0.011), ...topping(0.06, 0.012, 26, { n: 14, size: 1.4, tomato: 0.42, h: 0.006 }), ...rings(8, 0.045, 0.004, 27, GREENS).map(at(0.02))],
	}[state]?.();
	if (!parts) return null;
	const m = mesh(parts);
	m.name = `wok_food_${state}`;
	return m;
}

// the skimmer's basket: a shallow bowl of woven brass wire hung from the rim (centre x 0, y 0, z 0.190, radius 48 mm),
// in the frame of spider_basket. The atlas version was an alpha-masked cap that dropped out at normal viewing distance.
export function skimmerBasket() {
	const R = 0.0485, D = 0.024, wires = 9, cols = [C("#c9a764"), C("#b8944f")], parts = [];
	const sag = (x, z) => -0.002 - D * (1 - (x * x + z * z) / (R * R));
	for (let dir = 0; dir < 2; dir++) for (let i = 0; i < wires; i++) {
		const a = ((i + 1) / (wires + 1)) * 2 - 1, half = R * Math.sqrt(1 - a * a), P = [];
		for (let k = 0; k <= 8; k++) {
			const s = (k / 8) * 2 - 1, x = dir ? a * R : s * half, z = dir ? s * half : a * R;
			P.push(new THREE.Vector3(x, sag(x, z) + (dir ? 0.0006 : -0.0006), 0.19 + z));
		}
		parts.push(tint(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 12, 0.00085, 4, false), cols[dir]));
	}
	return mesh(parts);
}

// the scrambled eggs waiting on their plate: a heap of soft curds in the envelope of dyn_scrambled_egg (y -17..18 mm)
export const eggHeap = () => mesh(topping(0.047, -0.013, 31, { n: 38, size: 1.35, tomato: 0, h: 0.02 }));

// the big serving plate (envelope of prop_serving_plate: radius 106 mm, 18 mm high, well at 5.2 mm)
export function servingPlate() {
	const white = C("#f1ebdf"), blue = C("#34568c"), mm = (P) => P.map(([r, y]) => [r / 1000, y / 1000]);
	const line = (p) => { const d = Math.hypot(p.x, p.z) * 1000; return p.y > 0.014 && d > 98.5 && d < 101.5 ? blue : white; };
	const g = tint(lathe(mm([[0, 1.8], [54, 1.8], [56, 0], [61, 0], [66, 3.4], [96, 14], [106, 17.1], [105, 18.4], [102, 17.7], [98, 16.5], [93, 12.2], [86, 8.4], [78, 6.2], [68, 5.4], [0, 5.2]]), 72), line);
	return mesh([g]);
}

// the mixing bowl the eggs go in (envelope of egg_bowl: radius 79 mm, 68 mm high, here BOWL times as wide: two rats have to get their arms round it): cream stoneware, one blue line
export const BOWL = 0.82;
export function eggBowl() {
	const cream = C("#efe7d8"), blue = C("#34568c"), mm = (P) => P.map(([r, y]) => [r * BOWL / 1000, y / 1000]);
	const out = [[30, 1], [31, 0], [37, 0], [38.5, 3], [48.5, 9], [57, 15.5], [64.5, 24], [70, 33], [73, 40], [75.3, 48], [77, 57], [78, 62], [78.8, 65.5], [78.2, 67.4], [76.5, 68]];
	const inn = [[76.5, 68], [74.8, 67], [74, 62], [71.8, 50], [69.5, 42], [65, 33.5], [59.5, 26], [51, 18.5], [39, 12], [26, 8], [13, 5.8], [0, 5]];
	const g = lathe(mm([...out, ...inn.slice(1)]), 72);
	const m = mesh([tint(g, (p) => (p.y > 0.0555 && p.y < 0.0605 && Math.hypot(p.x, p.z) > 0.0755 * BOWL ? blue : cream))]);
	m.userData.inside = mm(inn.slice(1)).reverse(); // [radius, height] from the middle of the floor to the rim: what is liquid in it lies against this (director.js, levelIt)
	return m;
}

// the compost bowl (envelope of compost_bowl: radius 88 mm, 65 mm high): plain green enamel, a darker lip
export function compostBowl() {
	const green = C("#7f8a45"), lip = C("#59622d"), mm = (P) => P.map(([r, y]) => [r / 1000, y / 1000]);
	const g = lathe(mm([[0, 1], [47, 1], [48, 0], [51, 0], [52.5, 2], [55, 6], [66, 25], [77.5, 46], [87.5, 63.5], [87.4, 64.8], [86, 65.2], [84.6, 64.4], [81, 60], [70, 42], [59, 23], [53, 13], [50, 11], [0, 9]]), 64);
	return mesh([tint(g, (p) => (p.y > 0.0632 ? lip : green))]);
}

// what is in the compost bowl (envelope of compost_contents: radius 52 mm, surface at 11 mm, 55 mm when full): skins, shell, scallion ends
export function compostHeap() {
	const r = rng(41), R = 0.05, parts = [disc(0.0515, 0.0095, C("#5d4a2a"), 28)];
	const kinds = [["#c8371d", 0], ["#eadfc9", 1], ["#7fae4a", 2], ["#dd5a2e", 0], ["#d9a06f", 1], ["#e9eed2", 2], ["#a82a18", 0]].map(([c, k]) => [C(c), k]);
	for (let i = 0; i < 64; i++) {
		const [c, k] = kinds[i % kinds.length], a = i * 2.4 + r(), d = R * 0.8 * Math.sqrt((i + 0.3) / 64), y = 0.0105 + 0.0045 * (1 - (d / R) ** 2) * r();
		// a curl of skin or a piece of shell: part of a sphere; a scallion end: a short round
		const g = k === 2 ? new THREE.CylinderGeometry(0.0026, 0.003, 0.009, 7) : new THREE.SphereGeometry(k ? 0.0085 : 0.0105, 9, 4, 0, 2.2 + r() * 1.6, 0.5, 0.9 + r() * 0.5);
		if (k !== 2) g.translate(0, k ? -0.0055 : -0.0075, 0);
		g.rotateX((k === 2 ? 1.4 : 0) + (r() - 0.5) * 1.1).rotateZ((r() - 0.5) * 1.1).rotateY(r() * 6.28).translate(Math.cos(a) * d, y, Math.sin(a) * d);
		parts.push(tint(g, c));
	}
	const m = mesh(parts), p = m.geometry.attributes.position, d = new Float32Array(p.count * 3);
	// morph "level" (0 empty .. 1 full): the surface rises 44.5 mm and widens with the bowl
	for (let i = 0; i < p.count; i++) d.set([p.getX(i) * 0.43, 0.0445, p.getZ(i) * 0.43], i * 3);
	m.geometry.morphAttributes.position = [Object.assign(new THREE.BufferAttribute(d, 3), { name: "level" })];
	m.geometry.morphTargetsRelative = true;
	m.updateMorphTargets();
	return m;
}

// the lid the two cooks stand on: three boards on the crate, reaching a little over the hob's edge (origin: middle of its underside)
export function crateLid() {
	const W = 0.172, H = 0.0115, D = 0.222, parts = [tint(new THREE.BoxGeometry(W, H, D).translate(0, H / 2, 0), C("#a9743f"))];
	for (const k of [-1, 1]) parts.push(tint(new THREE.PlaneGeometry(W * 0.996, 0.0016).rotateX(-Math.PI / 2).translate(0, H + 0.0003, k * D / 6), C("#6d4524"))); // the gaps between the boards
	for (const [x, z] of [[-1, -1], [-1, 0], [-1, 1], [1, -1], [1, 0], [1, 1]]) parts.push(tint(new THREE.CircleGeometry(0.0016, 10).rotateX(-Math.PI / 2).translate(x * W * 0.44, H + 0.0004, z * D / 3), C("#4b3a2c"))); // nails
	return mesh(parts);
}

// labels for the two plain boxes the rats stand on at the range: a kitchen matchbox (red) and a tea tin (green). Thin
// plates on their faces, in the stand's own frame (box = its bounds there), so grips, footing and collision stay the box's own.
const sheet = (w, h, c, seg = 0) => tint(seg ? new THREE.CircleGeometry(w, seg) : new THREE.PlaneGeometry(w, h), c); // faces +z
export function standLabel(kind, box) {
	const c = box.getCenter(new THREE.Vector3()), s = box.getSize(new THREE.Vector3()), parts = [], e = 0.0007;
	const [inF, inL] = kind === "matchbox" ? [0.0014, 0.0015] : [0.0007, 0.0011]; // (the lid is wider than the box under it: the labels stick to the box)
	const up = (g, dx, dz, k = 1) => parts.push(g.rotateX(-Math.PI / 2).translate(c.x + dx, box.max.y + e * k, c.z + dz));
	const front = (g, dx, dy, k = 1) => parts.push(g.translate(c.x + dx, c.y + dy, box.max.z - inF + e * k));
	const left = (g, dz, dy, k = 1) => parts.push(g.rotateY(-Math.PI / 2).translate(box.min.x + inL - e * k, c.y + dy, c.z + dz));
	const cream = C("#efe2c4"), red = C("#b5301f"), gold = C("#d9a441"), dark = C("#3b2620"), green = C("#28512f");
	if (kind === "matchbox") {
		up(sheet(s.x * 0.94, s.z * 0.9, red), 0, 0, 1);
		up(sheet(s.x * 0.84, s.z * 0.76, cream), 0, 0, 2);
		up(sheet(s.z * 0.27, 0, gold, 28), 0, 0, 3);
		up(sheet(s.z * 0.2, 0, red, 28), 0, 0, 4);
		for (const [x, r] of [[-0.31, 0.5], [0.31, -0.5]]) { // a match either side of the sun
			up(sheet(0.0024, s.z * 0.44, C("#c99a5b")).rotateZ(r * 0.5), s.x * x, 0.002, 3);
			up(sheet(0.0032, 0, dark, 12), s.x * x - Math.sin(r * 0.5) * s.z * 0.22, 0.002 - Math.cos(r * 0.5) * s.z * 0.22, 4);
		}
		front(sheet(s.x * 0.96, s.y * 0.5, dark), 0, -s.y * 0.06); // the striker
		left(sheet(s.z * 0.86, s.y * 0.62, cream), 0, -s.y * 0.05); // the drawer's end
		left(sheet(s.z * 0.12, 0, red, 16), 0, -s.y * 0.05, 2);
	} else {
		front(sheet(s.x * 0.74, s.y * 0.56, gold), 0, -s.y * 0.04, 1);
		front(sheet(s.x * 0.68, s.y * 0.51, cream), 0, -s.y * 0.04, 2);
		left(sheet(s.z * 0.74, s.y * 0.56, gold), 0, -s.y * 0.04, 1);
		left(sheet(s.z * 0.68, s.y * 0.51, cream), 0, -s.y * 0.04, 2);
		const leaf = (put, w) => { for (const a of [0.7, -0.7, 0]) put(tint(new THREE.CircleGeometry(0.0085, 14).scale(0.42, 1.35, 1).translate(0, 0.011, 0).rotateZ(a), green), 0, -s.y * 0.1, 3); put(sheet(w * 0.42, 0.0022, green), 0, s.y * 0.17, 3); put(sheet(w * 0.3, 0.0016, gold), 0, s.y * 0.135, 3); };
		leaf(front, s.x); leaf(left, s.z);
	}
	const m = mesh(parts);
	m.name = `label_${kind}`; m.castShadow = false;
	return m;
}
