// "Bake the look" diet for props-like glbs (SPEC §25b). Generator, never hand-edit the output.
//   node tools/props_diet.mjs [in=assets/models/props.glb] [out=assets/models/props_lean.glb]
//        [--error 0.0006 (m, absolute)] [--qpos 12] [--atlas 2048] [--q 80] [--tile 128] [--label 256] [--report out.json]
// What it does (node names, sockets, extras, state_/dyn_/stand_ hierarchy are untouched):
//  1. Materials collapse into a few "atlas" materials sharing ONE baseColor atlas and ONE ORM atlas
//     (R=1, G=roughness, B=metalness). Per source material a tile: textured & detailed -> downscaled texture
//     (--tile px; PAPER_/labels/letterboard -> --label px), flat or tiling-UV -> a 16 px solid swatch.
//     baseColorFactor, occlusion (AO multiplied into albedo) and the normal map (cavity term multiplied into
//     albedo: "baked normal detail") are folded into the tile. Normal maps, sheen, clearcoat, specular, ior are dropped.
//  2. Name classes that props.js / director read are kept apart, so their behaviour survives:
//     GLASS_*, LIQUID_*, ICE_*, HELPER_* keep their own (untextured) material; FOOD_* group by extras
//     (sss/food_sat/...), PAPER_jar_label*, PAINT_* (no shadows) and emissive materials stay separate keys.
//     Output names: <CLASS>_atlas[_<n>] (e.g. MAT_atlas, MAT_atlas_ds, FOOD_atlas_2, PAPER_jar_label_atlas).
//  3. Primitives of a mesh that now share a material are joined; then weld + meshopt simplify (error is a
//     fraction of each mesh's radius) + quantise + EXT_meshopt_compression.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { compactGLB } from "./glb_compact.mjs";
const require = createRequire(new URL("./package.json", import.meta.url).pathname);
const { NodeIO } = require("@gltf-transform/core");
const { ALL_EXTENSIONS, EXTTextureWebP } = require("@gltf-transform/extensions");
const { dedup, prune, weld, simplifyPrimitive, joinPrimitives, meshopt, quantize, unpartition, dequantize, transformPrimitive } = require("@gltf-transform/functions");
const mat4 = { // column-major 4x4 (glTF), just what we need
	create: () => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
	multiply(o, a, b) { const r = []; for (let c = 0; c < 4; c++) for (let rI = 0; rI < 4; rI++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + rI] * b[c * 4 + k]; r[c * 4 + rI] = s; } for (let i = 0; i < 16; i++) o[i] = r[i]; return o; },
	invert(o, m) {
		const inv = [], [a0, a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11, a12, a13, a14, a15] = m;
		inv[0] = a5 * a10 * a15 - a5 * a11 * a14 - a9 * a6 * a15 + a9 * a7 * a14 + a13 * a6 * a11 - a13 * a7 * a10;
		inv[4] = -a4 * a10 * a15 + a4 * a11 * a14 + a8 * a6 * a15 - a8 * a7 * a14 - a12 * a6 * a11 + a12 * a7 * a10;
		inv[8] = a4 * a9 * a15 - a4 * a11 * a13 - a8 * a5 * a15 + a8 * a7 * a13 + a12 * a5 * a11 - a12 * a7 * a9;
		inv[12] = -a4 * a9 * a14 + a4 * a10 * a13 + a8 * a5 * a14 - a8 * a6 * a13 - a12 * a5 * a10 + a12 * a6 * a9;
		inv[1] = -a1 * a10 * a15 + a1 * a11 * a14 + a9 * a2 * a15 - a9 * a3 * a14 - a13 * a2 * a11 + a13 * a3 * a10;
		inv[5] = a0 * a10 * a15 - a0 * a11 * a14 - a8 * a2 * a15 + a8 * a3 * a14 + a12 * a2 * a11 - a12 * a3 * a10;
		inv[9] = -a0 * a9 * a15 + a0 * a11 * a13 + a8 * a1 * a15 - a8 * a3 * a13 - a12 * a1 * a11 + a12 * a3 * a9;
		inv[13] = a0 * a9 * a14 - a0 * a10 * a13 - a8 * a1 * a14 + a8 * a2 * a13 + a12 * a1 * a10 - a12 * a2 * a9;
		inv[2] = a1 * a6 * a15 - a1 * a7 * a14 - a5 * a2 * a15 + a5 * a3 * a14 + a13 * a2 * a7 - a13 * a3 * a6;
		inv[6] = -a0 * a6 * a15 + a0 * a7 * a14 + a4 * a2 * a15 - a4 * a3 * a14 - a12 * a2 * a7 + a12 * a3 * a6;
		inv[10] = a0 * a5 * a15 - a0 * a7 * a13 - a4 * a1 * a15 + a4 * a3 * a13 + a12 * a1 * a7 - a12 * a3 * a5;
		inv[14] = -a0 * a5 * a14 + a0 * a6 * a13 + a4 * a1 * a14 - a4 * a2 * a13 - a12 * a1 * a6 + a12 * a2 * a5;
		inv[3] = -a1 * a6 * a11 + a1 * a7 * a10 + a5 * a2 * a11 - a5 * a3 * a10 - a9 * a2 * a7 + a9 * a3 * a6;
		inv[7] = a0 * a6 * a11 - a0 * a7 * a10 - a4 * a2 * a11 + a4 * a3 * a10 + a8 * a2 * a7 - a8 * a3 * a6;
		inv[11] = -a0 * a5 * a11 + a0 * a7 * a9 + a4 * a1 * a11 - a4 * a3 * a9 - a8 * a1 * a7 + a8 * a3 * a5;
		inv[15] = a0 * a5 * a10 - a0 * a6 * a9 - a4 * a1 * a10 + a4 * a2 * a9 + a8 * a1 * a6 - a8 * a2 * a5;
		const det = a0 * inv[0] + a1 * inv[4] + a2 * inv[8] + a3 * inv[12];
		for (let i = 0; i < 16; i++) o[i] = inv[i] / det; return o;
	},
};
const { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } = require("meshoptimizer");
const sharp = require("sharp");

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const pos = [], opt = { qpos: 12, error: 0.0006, thin: "spider|strainer|whisk|wire|rack|grate|grille|lattice|spoke|chopstick|whisker|colander|mesh_|string|twine|tonearm|recipe_card|jar_label",  atlas: 2048, q: 80, tile: 128, label: 256, report: "" };
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i++) { if (a[i].startsWith("--")) { const k = a[i].slice(2); opt[k] = isNaN(Number(a[i + 1])) ? a[i + 1] : Number(a[i + 1]); i++; } else pos.push(a[i]); }
const IN = path.resolve(root, pos[0] || "assets/models/props.glb"), OUT = path.resolve(root, pos[1] || "assets/models/props_lean.glb");

await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder });
const doc = await io.read(IN);
const R = doc.getRoot();
const bytesIn = fs.statSync(IN).size;

// ---------- helpers ----------
const s2l = (c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
const l2s = (c) => (c <= 0.0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - 0.055);
async function raw(tex, w, h) {
	if (!tex) return null;
	const img = sharp(Buffer.from(tex.getImage())).ensureAlpha();
	return (await img.resize(w, h, { fit: "fill", kernel: "lanczos3" }).raw().toBuffer());
}
async function detail(tex) { // luminance std of a 32 px thumbnail: is the texture worth texels?
	if (!tex) return 0;
	const b = await raw(tex, 32, 32); let s = 0, s2 = 0;
	for (let i = 0; i < b.length; i += 4) { const y = (0.2126 * b[i] + 0.7152 * b[i + 1] + 0.0722 * b[i + 2]) / 255; s += y; s2 += y * y; }
	const n = b.length / 4; return Math.sqrt(Math.max(0, s2 / n - (s / n) ** 2));
}
function uvSpan(prim) {
	const uv = prim.getAttribute("TEXCOORD_0"); if (!uv) return null;
	const e = [], lo = [1e9, 1e9], hi = [-1e9, -1e9];
	for (let i = 0; i < uv.getCount(); i++) { uv.getElement(i, e); lo[0] = Math.min(lo[0], e[0]); lo[1] = Math.min(lo[1], e[1]); hi[0] = Math.max(hi[0], e[0]); hi[1] = Math.max(hi[1], e[1]); }
	return { lo, hi };
}
const KEEP = /^(BAKED_|GLASS_|LIQUID_|ICE_|HELPER_|LAMP_|EMIT_|VINYL_|MAT_acrylic)/; // read by name in src/** -> own material
const LABEL = /^(PAPER_|.*letter|.*label|.*card|.*book|.*poster)/i;

// FOOD_ look params (props.js patchMaterial) are uniforms per material: bucket them so materials merge.
// sss colour -> hue bucket (its average is written back), strength -> quarters; food_sat/food_gain/translucent exact.
const foodGroups = new Map();
function foodKey(ex) {
	if (!ex.sss) return JSON.stringify({ g: ex.food_gain, s: ex.food_sat });
	const [r, g, b] = ex.sss, mx = Math.max(r, g, b), mn = Math.min(r, g, b);
	const hue = mx - mn < 0.15 ? "w" : g >= r ? "g" : g / r > 0.75 ? "y" : g / r > 0.35 ? "o" : "r";
	const k = JSON.stringify({ hue, st: Math.round((ex.sss_strength ?? 0.5) * 4) / 4, t: ex.translucent ? 1 : 0, s: ex.food_sat, g: ex.food_gain });
	if (!foodGroups.has(k)) foodGroups.set(k, []); foodGroups.get(k).push(ex.sss);
	return k;
}
function foodExtras(k) {
	const o = JSON.parse(k), list = foodGroups.get(k), e = {};
	if (list) { e.sss = [0, 1, 2].map((c) => +(list.reduce((s, v) => s + v[c], 0) / list.length).toFixed(4)); e.sss_strength = o.st; if (o.t) e.translucent = 1; }
	if (o.s !== undefined) e.food_sat = o.s; if (o.g !== undefined) e.food_gain = o.g;
	return e;
}

// ---------- 1. classify materials and the prims using them ----------
const usage = new Map(); // material -> [prims]
for (const mesh of R.listMeshes()) for (const p of mesh.listPrimitives()) { const m = p.getMaterial(); if (m) { if (!usage.has(m)) usage.set(m, []); usage.get(m).push(p); } }
const srcMats = R.listMaterials();
const info = new Map();
for (const m of srcMats) {
	const name = m.getName() || "mat";
	const prims = usage.get(m) || [];
	const tiling = prims.some((p) => { const s = uvSpan(p); return s && (s.hi[0] - s.lo[0] > 1.05 || s.hi[1] - s.lo[1] > 1.05 || s.lo[0] < -0.05 || s.lo[1] < -0.05 || s.hi[0] > 1.05 || s.hi[1] > 1.05); });
	const em = m.getEmissiveFactor(); const emissive = em.some((v) => v > 0.001) || !!m.getEmissiveTexture();
	const extras = m.getExtras() || {};
	const cls = (name.match(/^[A-Z]+_/) || ["MAT_"])[0];
	let key;
	if (KEEP.test(name) || m.getExtension("KHR_materials_transmission") || emissive) key = null; // kept as is (textures dropped below unless emissive)
	else {
		const base = name.startsWith("PAPER_jar_label") ? "PAPER_jar_label" : cls === "FOOD_" ? "FOOD_" + foodKey(extras) : cls === "PAINT_" ? "PAINT_" : "MAT_";
		key = `${base}|${m.getAlphaMode()}|${m.getDoubleSided()}|${m.getAlphaMode() === "MASK" ? m.getAlphaCutoff() : ""}`;
	}
	const bt = m.getBaseColorTexture();
	const d = await detail(bt);
	const label = LABEL.test(name);
	const tile = !bt || tiling ? 16 : label ? opt.label : d > 0.06 ? opt.tile : d > 0.025 ? Math.max(32, opt.tile / 2) : 16;
	info.set(m, { name, key, tile, solid: !bt || tiling, label, detail: d, extras, cls });
}

// ---------- 2. build tiles ----------
const tiles = [];
for (const [m, inf] of info) {
	if (!inf.key) continue;
	const T = inf.tile;
	const f = m.getBaseColorFactor();
	const bt = m.getBaseColorTexture(), mr = m.getMetallicRoughnessTexture(), oc = m.getOcclusionTexture(), nm = m.getNormalTexture();
	const N = inf.solid ? 8 : T; // sample res
	const [B, M, O, Nn] = await Promise.all([raw(bt, N, N), raw(mr, N, N), raw(oc, N, N), inf.solid ? null : raw(nm, N, N)]);
	const ocStr = m.getOcclusionStrength?.() ?? 1, rough = m.getRoughnessFactor(), metal = m.getMetallicFactor();
	const base = Buffer.alloc(T * T * 4), orm = Buffer.alloc(T * T * 4);
	// average for solids
	const avg = [0, 0, 0, 0, 0, 0, 0];
	const px = (i) => {
		let r = B ? s2l(B[i] / 255) : 1, g = B ? s2l(B[i + 1] / 255) : 1, b = B ? s2l(B[i + 2] / 255) : 1, al = B ? B[i + 3] / 255 : 1;
		r *= f[0]; g *= f[1]; b *= f[2]; al *= f[3];
		let ao = O ? 1 + ocStr * (O[i] / 255 - 1) : M && mr === oc ? 1 : 1;
		if (Nn) { const nz = (Nn[i + 2] / 255) * 2 - 1; ao *= 1 - 0.55 * (1 - Math.max(0, Math.min(1, nz))); } // cavity from the normal map
		const ro = (M ? M[i + 1] / 255 : 1) * rough, me = (M ? M[i + 2] / 255 : 1) * metal;
		return [r * ao, g * ao, b * ao, al, ro, me];
	};
	if (inf.solid) {
		for (let i = 0; i < N * N * 4; i += 4) { const v = px(i); for (let k = 0; k < 6; k++) avg[k] += v[k] / (N * N); }
		for (let i = 0; i < T * T * 4; i += 4) { base[i] = Math.round(l2s(Math.min(1, avg[0])) * 255); base[i + 1] = Math.round(l2s(Math.min(1, avg[1])) * 255); base[i + 2] = Math.round(l2s(Math.min(1, avg[2])) * 255); base[i + 3] = Math.round(avg[3] * 255); orm[i] = 255; orm[i + 1] = Math.round(avg[4] * 255); orm[i + 2] = Math.round(avg[5] * 255); orm[i + 3] = 255; }
	} else {
		for (let i = 0; i < T * T * 4; i += 4) { const v = px(i); base[i] = Math.round(l2s(Math.min(1, v[0])) * 255); base[i + 1] = Math.round(l2s(Math.min(1, v[1])) * 255); base[i + 2] = Math.round(l2s(Math.min(1, v[2])) * 255); base[i + 3] = Math.round(v[3] * 255); orm[i] = 255; orm[i + 1] = Math.round(v[4] * 255); orm[i + 2] = Math.round(v[5] * 255); orm[i + 3] = 255; }
	}
	tiles.push({ m, inf, T, base, orm });
}
// shelf pack, padding 2 px for textured tiles (edge-extended), sorted by size
const PAD = 2, W = opt.atlas;
tiles.sort((x, y) => y.T - x.T);
let x = 0, y = 0, rowH = 0;
for (const t of tiles) {
	const s = t.T + (t.inf.solid ? 0 : 2 * PAD);
	if (x + s > W) { x = 0; y += rowH; rowH = 0; }
	t.x = x + (t.inf.solid ? 0 : PAD); t.y = y + (t.inf.solid ? 0 : PAD); x += s; rowH = Math.max(rowH, s);
}
let H = 1; while (H < y + rowH) H *= 2;
const atlasB = Buffer.alloc(W * H * 4), atlasO = Buffer.alloc(W * H * 4);
for (let i = 0; i < W * H * 4; i += 4) { atlasO[i] = 255; atlasO[i + 1] = 200; atlasB[i + 3] = 255; atlasO[i + 3] = 255; }
for (const t of tiles) {
	const p = t.inf.solid ? 0 : PAD;
	for (let j = -p; j < t.T + p; j++) for (let i = -p; i < t.T + p; i++) {
		const si = (Math.min(t.T - 1, Math.max(0, j)) * t.T + Math.min(t.T - 1, Math.max(0, i))) * 4;
		const di = ((t.y + j) * W + (t.x + i)) * 4;
		for (let k = 0; k < 4; k++) { atlasB[di + k] = t.base[si + k]; atlasO[di + k] = t.orm[si + k]; }
	}
}
const anyAlpha = tiles.some((t) => t.m.getAlphaMode() !== "OPAQUE");
const encB = await sharp(atlasB, { raw: { width: W, height: H, channels: 4 } }).webp({ quality: opt.q, alphaQuality: 90, effort: 6, smartSubsample: true }).toBuffer();
const encO = await sharp(atlasO, { raw: { width: W, height: H, channels: 4 } }).removeAlpha().webp({ quality: Math.min(95, opt.q + 5), effort: 6 }).toBuffer();
const texB = doc.createTexture("atlas_base").setImage(new Uint8Array(encB)).setMimeType("image/webp");
const texO = doc.createTexture("atlas_orm").setImage(new Uint8Array(encO)).setMimeType("image/webp");
fs.mkdirSync(path.join(root, "assets/build"), { recursive: true });
await sharp(atlasB, { raw: { width: W, height: H, channels: 4 } }).png().toFile(path.join(root, "assets/build", path.basename(OUT, ".glb") + "_atlas.png"));

// ---------- 3. new materials + UV remap ----------
const outMats = new Map(); const keyCount = {};
function matFor(t) {
	if (outMats.has(t.inf.key)) return outMats.get(t.inf.key);
	const [base, mode, ds, cut] = t.inf.key.split("|");
	const cls = base.startsWith("FOOD_") ? "FOOD" : base;
	const n = (keyCount[cls] = (keyCount[cls] || 0) + 1);
	const name = `${cls.replace(/_$/, "")}_atlas${ds === "true" ? "_ds" : ""}${mode !== "OPAQUE" ? "_" + mode.toLowerCase() : ""}${n > 1 ? "_" + n : ""}`;
	const m = doc.createMaterial(name).setBaseColorTexture(texB).setMetallicRoughnessTexture(texO).setRoughnessFactor(1).setMetallicFactor(1)
		.setAlphaMode(mode).setDoubleSided(ds === "true");
	if (mode === "MASK") m.setAlphaCutoff(Number(cut));
	m.setExtras({ ...(base.startsWith("FOOD_") ? foodExtras(base.slice(5)) : {}), lean: { kind: "atlas" } });
	outMats.set(t.inf.key, m); return m;
}
const remapped = new Set();
for (const t of tiles) {
	const nm = matFor(t);
	const u0 = (t.x + 0.5) / W, v0 = (t.y + 0.5) / H, su = (t.T - 1) / W, sv = (t.T - 1) / H;
	for (const p of usage.get(t.m) || []) {
		let uv = p.getAttribute("TEXCOORD_0");
		const n = p.getAttribute("POSITION").getCount();
		if (!uv || t.inf.solid || remapped.has(uv)) {
			// solid: every vertex points at the swatch centre (zero UV derivatives -> mip 0, no bleed)
		}
		const out = new Float32Array(n * 2), e = [0, 0];
		for (let i = 0; i < n; i++) {
			if (uv && !t.inf.solid) uv.getElement(i, e); else { e[0] = 0.5; e[1] = 0.5; }
			const uu = Math.min(1, Math.max(0, e[0])), vv = Math.min(1, Math.max(0, e[1]));
			out[2 * i] = u0 + uu * su; out[2 * i + 1] = v0 + vv * sv;
		}
		const acc = doc.createAccessor().setType("VEC2").setArray(out).setBuffer(R.listBuffers()[0]);
		p.setAttribute("TEXCOORD_0", acc);
		for (const k of ["TEXCOORD_1", "TANGENT"]) if (p.getAttribute(k)) p.setAttribute(k, null);
		p.setMaterial(nm);
	}
}
// kept materials: drop all textures except emissive; drop exotic extensions
for (const [m, inf] of info) {
	if (inf.key || /^BAKED_/.test(inf.name)) continue; // BAKED_* (kitchen_diet.mjs) pass through untouched
	m.setNormalTexture(null); m.setOcclusionTexture(null); m.setMetallicRoughnessTexture(null);
	if (m.getBaseColorTexture()) { // fold the texture's average (linear) into the factor
		const b = await raw(m.getBaseColorTexture(), 8, 8), f = m.getBaseColorFactor(), avg = [0, 0, 0];
		for (let i = 0; i < b.length; i += 4) for (let c = 0; c < 3; c++) avg[c] += s2l(b[i + c] / 255) / 64;
		m.setBaseColorTexture(null); m.setBaseColorFactor([f[0] * avg[0], f[1] * avg[1], f[2] * avg[2], f[3]]);
	}
	for (const e of m.listExtensions()) if (!/transmission|emissive_strength|volume|ior/.test(e.extensionName)) m.setExtension(e.extensionName, null);
	m.setExtras({ ...(m.getExtras() || {}), lean: { kind: /^GLASS_|transmission/.test(inf.name) || m.getExtension("KHR_materials_transmission") ? "glass" : "kept" } });
	for (const p of usage.get(m) || []) for (const k of ["TEXCOORD_1", "TANGENT"]) if (p.getAttribute(k)) p.setAttribute(k, null);
}
for (const m of srcMats) if (info.get(m).key) m.dispose();

// ---------- 4. offline static merge (same rules as props.js mergeStatic, high tier) ----------
// For each merge root, its mergeable descendant meshes are joined per material into "<root>_merged_<mat>" (a child
// of the root, in root space). Source nodes stay as EMPTY nodes with their names and transforms (name lookups and
// sockets keep working); props.js mergeStatic then finds nothing left to merge.
await doc.transform(dequantize());
const NO_MERGE_NAME = /lid|door|flap|cork|hinge|socket_|state_|col_|fx_/i;
const propsRoot = R.listNodes().find((n) => n.getName() === "props") || R.listScenes()[0];
const parentOf = new Map(); for (const n of R.listNodes()) for (const c of n.listChildren()) parentOf.set(c, n);
const roots = [];
for (const o of R.listNodes()) {
	const pn = parentOf.get(o)?.getName() || "", n = o.getName();
	if (o.getExtras()?.rides_on !== undefined) roots.push(o);
	else if (/^(prop_|stand_)/.test(n) && !/_group$/.test(n) && (!/^(prop_|stand_)/.test(pn) || /_group$/.test(pn))) roots.push(o);
	else if (/^dyn_/.test(n) && !/chopstick/.test(n) && parentOf.get(o) === propsRoot) roots.push(o);
}
function mergeableNode(o) {
	const mesh = o.getMesh(); if (!mesh || o.listChildren().length) return false;
	if (mesh.listPrimitives().some((p) => p.listTargets().length)) return false;
	if (NO_MERGE_NAME.test(o.getName())) return false;
	for (const p of mesh.listPrimitives()) {
		const m = p.getMaterial(); if (!m) return false;
		if (m.getAlphaMode() !== "OPAQUE" || m.getExtension("KHR_materials_transmission")) return false;
		if (/^(GLASS_|HELPER_|LIQUID_)/.test(m.getName())) return false;
		if (m.getEmissiveFactor().some((v) => v > 0)) return false;
		if (p.getMode() !== 4) return false;
	}
	for (let q = parentOf.get(o); q; q = parentOf.get(q)) { if (/^state_/.test(q.getName())) return false; if (/^(prop_|stand_|dyn_)/.test(q.getName()) || q.getExtras()?.rides_on !== undefined) break; }
	return true;
}
let mergedNodes = 0, mergedInto = 0;
for (const r of roots) {
	const list = [];
	const walk = (n) => { for (const c of n.listChildren()) { if (c.getExtras()?.rides_on !== undefined && r.getExtras()?.rides_on === undefined) continue; if (mergeableNode(c)) list.push(c); walk(c); } };
	walk(r);
	if (list.length < 2) continue;
	const inv = mat4.invert(mat4.create(), r.getWorldMatrix());
	const by = new Map();
	for (const o of list) for (const p of o.getMesh().listPrimitives()) {
		const k = p.getMaterial().getName() + "|" + p.listSemantics().sort().join(",");
		if (!by.has(k)) by.set(k, []);
		by.get(k).push({ o, p });
	}
	for (const [k, items] of by) {
		const m4 = (o) => mat4.multiply(mat4.create(), inv, o.getWorldMatrix());
		const prims = items.map(({ o, p }) => { const c = p.clone(); for (const sem of c.listSemantics()) c.setAttribute(sem, c.getAttribute(sem).clone()); if (c.getIndices()) c.setIndices(c.getIndices().clone()); transformPrimitive(c, m4(o)); return c; });
		const j = prims.length > 1 ? joinPrimitives(prims) : prims[0];
		if (prims.length > 1) for (const p of prims) p.dispose();
		const mesh = doc.createMesh(r.getName() + "_merged_" + k.split("|")[0]).addPrimitive(j);
		r.addChild(doc.createNode(r.getName() + "_merged_" + k.split("|")[0]).setMesh(mesh));
		mergedInto++;
	}
	for (const o of list) { o.setMesh(null); mergedNodes++; }
}
console.error(`static merge: ${mergedNodes} mesh nodes -> ${mergedInto} merged meshes over ${roots.length} roots`);

// ---------- 5. geometry ----------
let trisIn = 0; for (const me of R.listMeshes()) for (const p of me.listPrimitives()) trisIn += (p.getIndices()?.getCount() ?? 0) / 3;
await doc.transform(
	dedup(), prune({ keepExtras: true, keepLeaves: true }),
	joinPrimitives ? (d) => { for (const me of d.getRoot().listMeshes()) { const by = new Map(); for (const p of me.listPrimitives()) { const k = p.getMaterial()?.getName() + "|" + p.getMode() + "|" + p.listAttributes().length + "|" + p.listTargets().length; if (!by.has(k)) by.set(k, []); by.get(k).push(p); } for (const list of by.values()) if (list.length > 1 && !list[0].listTargets().length) { const j = joinPrimitives(list); me.addPrimitive(j); for (const p of list) { me.removePrimitive(p); p.dispose(); } } } } : (d) => d,
	weld(),
	(d) => { // per primitive: --error is ABSOLUTE world metres (0.6 mm ~ 1/3 px at 2 m, 1280 px, 50° fov); thin meshes skipped
		const thin = new RegExp(opt.thin, "i");
		for (const me of d.getRoot().listMeshes()) {
			const nodes = me.listParents().filter((p) => p.propertyType === "Node");
			if (nodes.some((n) => thin.test(n.getName())) || thin.test(me.getName())) continue;
			const sc = Math.max(1e-9, ...nodes.map((n) => { const w = n.getWorldMatrix(); return Math.max(Math.hypot(w[0], w[1], w[2]), Math.hypot(w[4], w[5], w[6]), Math.hypot(w[8], w[9], w[10])); }));
			for (const p of me.listPrimitives()) {
				if (p.getMode() !== 4 || p.listTargets().length) continue;
				const pa = p.getAttribute("POSITION"), mn = pa.getMin([]), mx = pa.getMax([]);
				const radius = Math.hypot(mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]) / 2 * sc;
				if (radius < 1e-6) continue;
				const before = p.getIndices()?.getCount() ?? 0;
				const backup = p.clone(); for (const sem of backup.listSemantics()) backup.setAttribute(sem, p.getAttribute(sem).clone()); if (p.getIndices()) backup.setIndices(p.getIndices().clone());
				simplifyPrimitive(p, { simplifier: MeshoptSimplifier, ratio: 0, error: Math.min(0.05, opt.error / radius), lockBorder: false });
				const after = p.getIndices()?.getCount() ?? 0;
				if (after < 3) { console.error(`simplify: ${me.getName()} would collapse (${before / 3} -> ${after / 3} tris): kept`); me.removePrimitive(p); me.addPrimitive(backup); p.dispose(); }
				else backup.dispose();
			}
		}
	},
	unpartition(),
	quantize({ quantizePosition: opt.qpos, quantizeNormal: 8, quantizeTexcoord: 12 }),
	meshopt({ encoder: MeshoptEncoder, level: "high" }),
	prune({ keepExtras: true, keepLeaves: true }),
);
let trisOut = 0; for (const me of R.listMeshes()) for (const p of me.listPrimitives()) trisOut += (p.getIndices()?.getCount() ?? 0) / 3;
doc.createExtension(EXTTextureWebP).setRequired(true);
await io.write(OUT, doc);
compactGLB(OUT);
const rep = { in: path.relative(root, IN), out: path.relative(root, OUT), bytesIn, bytesOut: fs.statSync(OUT).size, materialsIn: srcMats.length, materialsOut: R.listMaterials().length,
	textures: R.listTextures().length, atlas: [W, H], atlasBytes: [encB.length, encO.length], tiles: tiles.length, trisIn, trisOut,
	materials: R.listMaterials().map((m) => m.getName()) };
console.log(JSON.stringify(rep, null, 1));
if (opt.report) fs.writeFileSync(path.resolve(root, opt.report), JSON.stringify(rep, null, 1));
