// Decode other tracks' optimised glbs (meshopt/quantised/webp) into plain glbs Blender can import for the bake.
//   node tools/blender/bake_decode.mjs assets/build/neighbours/skyline.glb [...]   (writes <name>.plain.glb)
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { dequantize } from "@gltf-transform/functions";
import { MeshoptDecoder } from "meshoptimizer";
import sharp from "sharp";
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder });
for (const f of process.argv.slice(2)) {
	const doc = await io.read(f);
	for (const e of doc.getRoot().listExtensionsUsed()) if (/meshopt|quantization/i.test(e.extensionName)) e.dispose();
	await doc.transform(dequantize());
	// Blender's importer handles WebP, but re-encode to PNG for safety
	for (const t of doc.getRoot().listTextures()) {
		if (t.getMimeType() === "image/webp") { t.setImage(new Uint8Array(await sharp(Buffer.from(t.getImage())).png().toBuffer())); t.setMimeType("image/png"); }
	}
	for (const e of doc.getRoot().listExtensionsUsed()) if (/texture_webp/i.test(e.extensionName)) e.dispose();
	const out = f.replace(/\.glb$/, ".plain.glb");
	await io.write(out, doc);
	console.log("wrote", out);
}
