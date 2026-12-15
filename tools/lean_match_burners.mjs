// Make the four burners' range-top metals read the same in the lean bake (assets track).
// The engine-side look bake (tools/look_bake_three.mjs) freezes view-dependent specular and the lightmap's per-burner
// occlusion (pot / wok / kettle footprints from the environment bake), so identical drip pans came out cream on one
// burner and grey on another. Here each burner's texels of the listed materials (grown by --grow px: these islands are
// small, so bilinear/mip bleed around them shows as a ring) are scaled per channel so their mean equals the reference
// burner's (front-right, unobstructed: the look the orchestrator called correct); each pan keeps its own radial detail.
//   node tools/lean_match_burners.mjs [--materials steel_plain,brass_heat,porcelain,aluminium] [--ref 3] [--grow 3]
// Inputs: assets/build/kitchen_uv2.glb (TEXCOORD_2 = bake UV), assets/build/look/three_cabinets.png (raw bake, sRGB/scale
// encoded) -> writes assets/build/look/web/look_cabinets.webp (q80); then run tools/kitchen_diet.mjs.
// Burner centres come from socket_burner_0..3 in the glb (environment contract), never hard-coded.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(new URL("./package.json", import.meta.url).pathname);
const { NodeIO } = require("@gltf-transform/core");
const { ALL_EXTENSIONS } = require("@gltf-transform/extensions");
const sharp = require("sharp");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { materials: "steel_plain,brass_heat,porcelain,aluminium", ref: 3, q: 80, grow: 3, r0: 0.03, r1: 0.13 };
const a = process.argv.slice(2); for (let i = 0; i < a.length; i += 2) { const k = a[i].replace(/^--/, ""); opt[k] = typeof opt[k] === "number" ? Number(a[i + 1]) : a[i + 1]; }
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS);
const doc = await io.read(path.join(root, "assets/build/kitchen_uv2.glb"));
const R = doc.getRoot();
const B = [0, 1, 2, 3].map((i) => { const n = R.listNodes().find((x) => x.getName() === `socket_burner_${i}`); const w = n.getWorldMatrix(); return [w[12], w[13], w[14]]; });
const node = R.listNodes().find((n) => n.getName() === "kitchen_cabinets"), W = node.getWorldMatrix();
const xf = (p) => [0, 1, 2].map((i) => W[i] * p[0] + W[4 + i] * p[1] + W[8 + i] * p[2] + W[12 + i]);
const src = path.join(root, "assets/build/look/three_cabinets.png");
const { data, info } = await sharp(src).raw().toBuffer({ resolveWithObject: true });
const S = info.width, C = info.channels;
const mats = new Set(opt.materials.split(","));
const sets = new Map();
const add = (key, idx) => { if (!sets.has(key)) sets.set(key, new Set()); sets.get(key).add(idx); };
for (const p of node.getMesh().listPrimitives()) {
	const mn = p.getMaterial()?.getName(); if (!mats.has(mn)) continue;
	const pos = p.getAttribute("POSITION"), uv = p.getAttribute("TEXCOORD_2"), ix = p.getIndices(); const e = [], u = [];
	for (let i = 0; i < ix.getCount(); i += 3) {
		const w = [], t = [];
		for (let k = 0; k < 3; k++) { const v = ix.getScalar(i + k); pos.getElement(v, e); w.push(xf(e)); uv.getElement(v, u); t.push([u[0] * S, u[1] * S]); }
		const c = [0, 1, 2].map((j) => (w[0][j] + w[1][j] + w[2][j]) / 3);
		const b = B.findIndex((bb) => { const d = Math.hypot(c[0] - bb[0], c[2] - bb[2]); return d > opt.r0 && d < opt.r1 && Math.abs(c[1] - bb[1]) < 0.06; });
		if (b < 0) continue;
		const area = (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[2][0] - t[0][0]) * (t[1][1] - t[0][1]); if (Math.abs(area) < 1e-9) continue;
		const x0 = Math.max(0, Math.floor(Math.min(t[0][0], t[1][0], t[2][0]))), x1 = Math.min(S - 1, Math.ceil(Math.max(t[0][0], t[1][0], t[2][0])));
		const y0 = Math.max(0, Math.floor(Math.min(t[0][1], t[1][1], t[2][1]))), y1 = Math.min(S - 1, Math.ceil(Math.max(t[0][1], t[1][1], t[2][1])));
		for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
			const px = x + 0.5, py = y + 0.5;
			const w0 = ((t[1][0] - px) * (t[2][1] - py) - (t[2][0] - px) * (t[1][1] - py)) / area, w1 = ((t[2][0] - px) * (t[0][1] - py) - (t[0][0] - px) * (t[2][1] - py)) / area;
			if (w0 >= -0.05 && w1 >= -0.05 && 1 - w0 - w1 >= -0.05) add(`${mn}|${b}`, y * S + x);
		}
	}
}
for (const set of sets.values()) for (let it = 0; it < opt.grow; it++) { const more = []; for (const i of set) for (const d of [1, -1, S, -S]) { const j = i + d; if (j >= 0 && j < S * S && !set.has(j)) more.push(j); } for (const j of more) set.add(j); }
const mean = (set) => { const m = [0, 0, 0]; for (const i of set) for (let c = 0; c < 3; c++) m[c] += data[i * C + c]; return m.map((v) => v / Math.max(1, set.size)); };
const report = {};
for (const mn of mats) {
	const ref = sets.get(`${mn}|${opt.ref}`); if (!ref) { report[mn] = "no reference texels"; continue; }
	const rm = mean(ref);
	report[mn] = { ref: rm.map((v) => +v.toFixed(1)) };
	for (let b = 0; b < 4; b++) {
		if (b === opt.ref) continue;
		const set = sets.get(`${mn}|${b}`); if (!set) continue;
		const m = mean(set), g = m.map((v, c) => (v > 1 ? rm[c] / v : 1));
		for (const i of set) for (let c = 0; c < 3; c++) data[i * C + c] = Math.min(255, Math.round(data[i * C + c] * g[c]));
		report[mn][`b${b}`] = { before: m.map((v) => +v.toFixed(1)), gain: g.map((v) => +v.toFixed(2)), texels: set.size };
	}
}
const out = path.join(root, "assets/build/look/web/look_cabinets.webp");
await sharp(data, { raw: { width: S, height: S, channels: C } }).removeAlpha().webp({ quality: opt.q, effort: 6, smartSubsample: true }).toFile(out);
console.log(JSON.stringify({ burners: B.map((b) => b.map((v) => +v.toFixed(3))), report, bytes: fs.statSync(out).size }));
