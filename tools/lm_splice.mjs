// Splice a re-baked lightmap into the shipped one ONLY inside a world-space box (assets track).
// A full swap would also change texels nowhere near the edit (importer materials + sample noise: ±15–20% per texel);
// the splice keeps the shipped look everywhere else. The mask = UV1 footprint of the triangles of kitchen_<group>
// whose centroid lies inside --box, dilated by --grow px and feathered by --feather px; inside it the new bake is used
// with a gain that matches its median to the shipped lightmap on a ring just outside the box (no level step).
//   node tools/lm_splice.mjs --group cabinets --box x0,y0,z0,x1,y1,z1 [--grow 6] [--feather 10] [--ring 0.12]
// Inputs: assets/models/kitchen.glb (TEXCOORD_1), assets/textures/lightmaps/lm_<g>.webp (sqrt-encoded, shipped),
// assets/build/lightmaps/lm_<g>.npy (tools/blender/rebake_lightmaps.py, linear float16, top-down).
// Output: overwrites assets/textures/lightmaps/lm_<g>.webp (q92, sqrt encoding) + a mask preview in assets/build.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(new URL("./package.json", import.meta.url).pathname);
const { NodeIO } = require("@gltf-transform/core");
const { ALL_EXTENSIONS } = require("@gltf-transform/extensions");
const { MeshoptDecoder } = require("meshoptimizer");
const sharp = require("sharp");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { group: "cabinets", box: "", grow: 6, feather: 10, ring: 0.12 };
const a = process.argv.slice(2); for (let i = 0; i < a.length; i += 2) { const k = a[i].replace(/^--/, ""); opt[k] = typeof opt[k] === "number" ? Number(a[i + 1]) : a[i + 1]; }
const box = opt.box.split(",").map(Number);
const inBox = (p, m = 0) => p[0] > box[0] - m && p[1] > box[1] - m && p[2] > box[2] - m && p[0] < box[3] + m && p[1] < box[4] + m && p[2] < box[5] + m;

function readNpyF16(file) {
	const d = fs.readFileSync(file), hl = d.readUInt16LE(8), header = d.subarray(10, 10 + hl).toString();
	const shape = header.match(/'shape': \(([^)]*)\)/)[1].split(",").filter((s) => s.trim()).map(Number);
	const body = d.subarray(10 + hl), out = new Float32Array(body.length / 2);
	for (let i = 0; i < out.length; i++) {
		const h = body.readUInt16LE(i * 2), s = h >> 15 ? -1 : 1, e = (h >> 10) & 31, f = h & 1023;
		out[i] = e === 0 ? s * f * 2 ** -24 : e === 31 ? (f ? NaN : s * Infinity) : s * (1 + f / 1024) * 2 ** (e - 15);
	}
	return { shape, data: out };
}

await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder });
const doc = await io.read(path.join(root, "assets/models/kitchen.glb"));
const node = doc.getRoot().listNodes().find((n) => n.getName() === `kitchen_${opt.group}`), W = node.getWorldMatrix();
const xf = (p) => [0, 1, 2].map((i) => W[i] * p[0] + W[4 + i] * p[1] + W[8 + i] * p[2] + W[12 + i]);
const lmPath = path.join(root, `assets/textures/lightmaps/lm_${opt.group}.webp`);
const old = await sharp(lmPath).removeAlpha().raw().toBuffer({ resolveWithObject: true });
const S = old.info.width;
const nb = readNpyF16(path.join(root, `assets/build/lightmaps/lm_${opt.group}.npy`));
if (nb.shape[0] !== S) throw new Error(`size mismatch ${nb.shape} vs ${S}`);
const mask = new Float32Array(S * S), ring = new Uint8Array(S * S);
function raster(t, buf, val) {
	const P = t.map(([u, v]) => [u * S, v * S]);
	const x0 = Math.max(0, Math.floor(Math.min(...P.map((p) => p[0])))), x1 = Math.min(S - 1, Math.ceil(Math.max(...P.map((p) => p[0]))));
	const y0 = Math.max(0, Math.floor(Math.min(...P.map((p) => p[1])))), y1 = Math.min(S - 1, Math.ceil(Math.max(...P.map((p) => p[1]))));
	const area = (P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[2][0] - P[0][0]) * (P[1][1] - P[0][1]);
	if (Math.abs(area) < 1e-9) return;
	for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
		const px = x + 0.5, py = y + 0.5;
		const w0 = ((P[1][0] - px) * (P[2][1] - py) - (P[2][0] - px) * (P[1][1] - py)) / area;
		const w1 = ((P[2][0] - px) * (P[0][1] - py) - (P[0][0] - px) * (P[2][1] - py)) / area;
		if (w0 >= -0.02 && w1 >= -0.02 && 1 - w0 - w1 >= -0.02) buf[y * S + x] = val;
	}
}
let nIn = 0, nRing = 0;
for (const p of node.getMesh().listPrimitives()) {
	const pos = p.getAttribute("POSITION"), uv = p.getAttribute("TEXCOORD_1"), ix = p.getIndices(); if (!uv) continue;
	const e = [], u = [];
	for (let i = 0; i < ix.getCount(); i += 3) {
		const w = [], t = [];
		for (let k = 0; k < 3; k++) { const v = ix.getScalar(i + k); pos.getElement(v, e); w.push(xf(e)); uv.getElement(v, u); t.push([...u]); }
		const c = [0, 1, 2].map((j) => (w[0][j] + w[1][j] + w[2][j]) / 3);
		if (inBox(c)) { raster(t, mask, 1); nIn++; } else if (inBox(c, opt.ring)) { raster(t, ring, 1); nRing++; }
	}
}
let m = mask;
for (let it = 0; it < opt.grow; it++) { const n = new Float32Array(m); for (let y = 1; y < S - 1; y++) for (let x = 1; x < S - 1; x++) { const i = y * S + x; if (!m[i] && (m[i - 1] || m[i + 1] || m[i - S] || m[i + S])) n[i] = 1; } m = n; }
const blur = (src, r) => { const t = new Float32Array(S * S), o = new Float32Array(S * S);
	for (let y = 0; y < S; y++) { let acc = 0; for (let x = -r; x < S + r; x++) { if (x + r < S && x + r >= 0) acc += src[y * S + Math.min(S - 1, x + r)]; if (x - r - 1 >= 0) acc -= src[y * S + x - r - 1]; if (x >= 0 && x < S) t[y * S + x] = acc / (2 * r + 1); } }
	for (let x = 0; x < S; x++) { let acc = 0; for (let y = -r; y < S + r; y++) { if (y + r < S && y + r >= 0) acc += t[Math.min(S - 1, y + r) * S + x]; if (y - r - 1 >= 0) acc -= t[(y - r - 1) * S + x]; if (y >= 0 && y < S) o[y * S + x] = acc / (2 * r + 1); } } return o; };
if (opt.feather > 0) m = blur(blur(m, Math.ceil(opt.feather / 2)), Math.ceil(opt.feather / 2));
const ratios = [];
for (let i = 0; i < S * S; i++) if (ring[i] && !mask[i]) {
	const o = old.data[i * 3] / 255, n = nb.data[i * 3];
	const ol = 2 * o * o; if (n > 0.01 && ol > 0.01) ratios.push(ol / n);
}
ratios.sort((x, y) => x - y);
const gain = ratios.length > 50 ? ratios[ratios.length >> 1] : 1;
const out = Buffer.alloc(S * S * 3);
let changed = 0;
for (let i = 0; i < S * S; i++) for (let c = 0; c < 3; c++) {
	const o = old.data[i * 3 + c] / 255, ol = 2 * o * o, n = Math.max(0, nb.data[i * 3 + c] * gain), k = m[i];
	out[i * 3 + c] = Math.round(255 * Math.min(1, Math.sqrt((ol * (1 - k) + n * k) / 2)));
	if (c === 0 && k > 0.01) changed++;
}
await sharp(out, { raw: { width: S, height: S, channels: 3 } }).webp({ quality: 92, effort: 6 }).toFile(lmPath + ".tmp.webp");
fs.renameSync(lmPath + ".tmp.webp", lmPath);
fs.mkdirSync(path.join(root, "assets/build"), { recursive: true });
await sharp(Buffer.from(m.map((v) => v * 255)), { raw: { width: S, height: S, channels: 1 } }).png().toFile(path.join(root, `assets/build/lm_${opt.group}_splice_mask.png`));
console.log(JSON.stringify({ group: opt.group, box, trisIn: nIn, ringTris: nRing, ringSamples: ratios.length, gain: +gain.toFixed(3), texelsChanged: changed, bytes: fs.statSync(lmPath).size }));
