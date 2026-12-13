// Merge the per-prop GLBs written by props_build.py into assets/models/props.glb.
//   node tools/blender/props_pack.mjs [--in assets/build/props] [--out assets/models/props.glb] [--max 2048] [--q 88] [--raw]
// Root node "props"; textures re-encoded to WebP (normal maps lossless-ish q95); meshopt geometry.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(path.resolve("tools/package.json"));
const { NodeIO } = require("@gltf-transform/core");
const { ALL_EXTENSIONS } = require("@gltf-transform/extensions");
const { mergeDocuments, dedup, prune, meshopt, textureCompress, weld } = require("@gltf-transform/functions");
const { MeshoptEncoder, MeshoptDecoder } = require("meshoptimizer");
const sharp = require("sharp");

const args = process.argv.slice(2);
const opt = { in: "assets/build/props", out: "assets/models/props.glb", max: 2048, q: 88, raw: false };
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
if (!opt.raw) {
	// normal maps: higher quality; colour: q; ORM: q
	const isNormal = (t) => /_nrm/.test(t.getName() || t.getURI() || "");
	await doc.transform(
		textureCompress({ encoder: sharp, targetFormat: "webp", resize: [opt.max, opt.max], quality: 95, slots: /normalTexture/ }),
		textureCompress({ encoder: sharp, targetFormat: "webp", resize: [opt.max, opt.max], quality: opt.q }),
		meshopt({ encoder: MeshoptEncoder, level: "medium" }),
	);
}
await io.write(opt.out, doc);
const stat = fs.statSync(opt.out);
let tris = 0;
for (const m of root.listMeshes()) for (const p of m.listPrimitives()) tris += (p.getIndices()?.getCount() ?? p.getAttribute("POSITION").getCount()) / 3;
console.log(JSON.stringify({ out: opt.out, files: files.length, MB: +(stat.size / 1e6).toFixed(2), tris: Math.round(tris), textures: root.listTextures().length, materials: root.listMaterials().length, nodes: top.listChildren().map((n) => n.getName()) }));
