// Merge the per-prop GLBs written by props_build.py into assets/models/props.glb.
//   node tools/blender/props_pack.mjs [--in assets/build/props] [--out assets/models/props.glb] [--max 2048] [--q 88] [--raw]
// Root node "props"; textures re-encoded to WebP (normal maps lossless-ish q95); meshopt geometry.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(path.resolve("tools/package.json"));
const { NodeIO } = require("@gltf-transform/core");
const { ALL_EXTENSIONS, EXTTextureWebP } = require("@gltf-transform/extensions");
const { mergeDocuments, dedup, prune, meshopt, textureCompress, weld } = require("@gltf-transform/functions");
const { MeshoptEncoder, MeshoptDecoder } = require("meshoptimizer");
const sharp = require("sharp");

const args = process.argv.slice(2);
const opt = { in: "assets/build/props", out: "assets/models/props.glb", max: 2048, q: 76, raw: false };
for (let i = 0; i < args.length; i++) {
	const k = args[i].replace(/^--/, "");
	if (k === "raw") opt.raw = true;
	else opt[k] = isNaN(Number(args[i + 1])) ? args[i + 1] : Number(args[i + 1]), i++;
}
await MeshoptEncoder.ready;
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder });

const files = fs.readdirSync(opt.in).filter((f) => f.endsWith(".glb")).sort();
const doc = await io.read(path.join(opt.in, files[0]));
for (const f of files.slice(1)) mergeDocuments(doc, await io.read(path.join(opt.in, f)));
const root = doc.getRoot();
const scenes = root.listScenes();
const main = scenes[0];
const top = doc.createNode("props");
for (const s of scenes) {
	for (const n of s.listChildren()) { s.removeChild(n); top.addChild(n); }
	if (s !== main) s.dispose();
}
main.addChild(top);
const buf = root.listBuffers()[0];
for (const a of root.listAccessors()) a.setBuffer(buf);
for (const b of root.listBuffers()) if (b !== buf) b.dispose();
main.setName("props_scene");
root.setDefaultScene(main);

await doc.transform(dedup(), prune({ keepLeaves: true, keepAttributes: true }));
// Metric/tiled UVs often sit outside [0,1], which stops meshopt from quantising them. Textures repeat,
// so shift each UV set by whole tiles into [0,1] where its span allows (exact for REPEAT sampling).
let shifted = 0, tooWide = 0;
const seen = new Set();
for (const mesh of root.listMeshes()) for (const prim of mesh.listPrimitives()) for (const sem of prim.listSemantics().filter((x) => x.startsWith("TEXCOORD"))) {
	const acc = prim.getAttribute(sem);
	if (seen.has(acc)) continue;
	seen.add(acc);
	const min = acc.getMin([]), max = acc.getMax([]);
	const off = min.map((m) => -Math.floor(m));
	if (off.every((o) => o === 0) && max.every((m) => m <= 1)) continue;
	if (max.some((m, i) => m + off[i] > 1)) { tooWide++; continue; }
	const a = acc.getArray().slice();
	for (let i = 0; i < a.length; i += 2) { a[i] += off[0]; a[i + 1] += off[1]; }
	acc.setArray(a);
	shifted++;
}
console.error("uv sets shifted into [0,1]:", shifted, "too wide:", tooWide);
if (!opt.raw) {
	// normal maps: higher quality; colour: q; ORM: q
	const isNormal = (t) => /_nrm/.test(t.getName() || t.getURI() || "");
	// per-texture size tiers: hero surfaces 1024, small dressing 256, everything else 512
	const HERO = /MET_pot_copper|WOOD_board_top|MET_wok/;
	const SMALL = /magnet|fridge|spice|bean|corn|crumb|salt|candle|cork|lid|tag|wick|twine|stand|rivet|nail|PAPER_photo|PAPER_spine|cover|pages|ICE|knob|hook|umbrella|puddle|jacket|garlic|onion|pepper|soil|succulent|shelf_plant|pothos|guitar|frame|match|mug|crock|bowl|oil|wine|sugar|compost|ladle|spider|chopstick|carton|shell|egg_bowl|towel/i;
	const tierOf = (tex) => {
		const mats = tex.listParents().filter((p) => p.propertyType === "Material").map((m) => m.getName()).join(" ");
		const nm = mats + " " + (tex.getName() || "");
		return HERO.test(nm) ? 1024 : SMALL.test(nm) ? 256 : 512;  // §23a: stylised look, budget <= 4 MB
	};
	const sharpLib = sharp;
	// average base colour per textured material (linear RGB) -> extras.avg_color: props.js flattens materials on low
	const lin = (c) => (c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));
	for (const mat of root.listMaterials()) {
		const bt = mat.getBaseColorTexture();
		if (!bt || !bt.getImage()) continue;
		try {
			const st = await sharp(bt.getImage()).stats();
			const avg = st.channels.slice(0, 3).map((ch) => lin(ch.mean / 255));
			mat.setExtras({ ...(mat.getExtras() || {}), avg_color: avg.map((v) => +v.toFixed(4)) });
		} catch (e) { /* unreadable image: skip */ }
	}
	for (const tex of root.listTextures()) {
		const size = tex.getSize();
		if (!size) continue;
		let max = Math.min(opt.max, tierOf(tex));
		const isNormal = tex.listParents().some((p) => p.propertyType === "Material" && p.getNormalTexture() === tex);
		const isOrm = tex.listParents().some((p) => p.propertyType === "Material" && (p.getMetallicRoughnessTexture() === tex || p.getOcclusionTexture() === tex));
		// budget (≈4 MB target): roughness/AO detail reads at half the colour resolution; normals cap at 1024
		if (isOrm) max = Math.max(256, max / 2);
		if (isNormal) max = Math.min(max, 1024);
		let img = sharpLib(tex.getImage());
		if (Math.max(...size) > max) img = img.resize({ width: size[0] >= size[1] ? max : null, height: size[1] > size[0] ? max : null, fit: "inside" });
		const buf = await img.webp({ quality: isNormal ? 74 : opt.q, effort: 6 }).toBuffer();
		tex.setImage(new Uint8Array(buf)).setMimeType("image/webp");
		if (tex.getURI()) tex.setURI(tex.getURI().replace(/\.(png|jpe?g)$/i, ".webp"));
	}
	doc.createExtension(EXTTextureWebP).setRequired(true);
	// weld first (Blender splits verts at every UV seam / sharp edge), then meshopt with props-scale quantisation:
	// 12-bit positions per mesh bounds (~0.1 mm on a 30 cm prop), 8-bit normals, 12-bit UVs
	await doc.transform(weld(), meshopt({ encoder: MeshoptEncoder, level: "high", quantizePosition: 12, quantizeNormal: 8, quantizeTexcoord: 12 }));
}
await io.write(opt.out, doc);
const stat = fs.statSync(opt.out);
let tris = 0;
for (const m of root.listMeshes()) for (const p of m.listPrimitives()) tris += (p.getIndices()?.getCount() ?? p.getAttribute("POSITION").getCount()) / 3;
console.log(JSON.stringify({ out: opt.out, files: files.length, MB: +(stat.size / 1e6).toFixed(2), tris: Math.round(tris), textures: root.listTextures().length, materials: root.listMaterials().length, nodes: top.listChildren().map((n) => n.getName()) }));
