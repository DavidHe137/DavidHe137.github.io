// kitchen.glb -> kitchen_lean.glb: "bake the look" (SPEC §25b). Assets track. Generator; never hand-edit the output.
//   1. blender -b assets/build/kitchen.blend -P tools/blender/bake_look.py -- [--size 2048 --samples 96]
//   2. python3 -I tools/blender/look_encode.py [--size 1024 --q 80]
//   (or the engine bake: blender uv_repack.py -> node tools/kitchen_uv2.mjs -> node tools/look_bake_three.mjs)
//   3. node tools/kitchen_diet.mjs [--in <auto from look_web.json uv>] [--uv TEXCOORD_1|TEXCOORD_2] [--out assets/models/kitchen_lean.glb] [--error 0.0008]
// The lightmap-group meshes kitchen_<g> (room, wall, counter, cabinets) get ONE material each:
//   BAKED_<g>: KHR_materials_unlit, baseColorTexture = look_<g>.webp on TEXCOORD_0 (= the old UV1 atlas),
//   metallicRoughnessTexture = spec_<g>.webp (G roughness, B metal; for an optional env reflection, ignored by unlit),
//   extras.lean = { kind: "baked", radiance_scale } -> scene-linear radiance = srgbToLinear(texel) * radiance_scale.
//   Their primitives are joined (1 draw call per group), NORMAL/TANGENT/old UV0 dropped.
// Everything else (fridge doors, knobs, lever, bin, glass, emissive, oven window) goes through props_diet.mjs
// (shared atlas, GLASS_/EMIT_ kept, simplify, quantise, meshopt). Node names, sockets and extras are untouched.
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";
const require = createRequire(new URL("./package.json", import.meta.url).pathname);
const { NodeIO } = require("@gltf-transform/core");
const { ALL_EXTENSIONS, KHRMaterialsUnlit } = require("@gltf-transform/extensions");
const { joinPrimitives, dequantize } = require("@gltf-transform/functions");
const { MeshoptDecoder, MeshoptEncoder } = require("meshoptimizer");

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { uv: "", in: "",  out: "assets/models/kitchen_lean.glb", look: "assets/build/look/web", error: 0.0008, atlas: 1024, tile: 64, label: 128 };
const a = process.argv.slice(2); for (let i = 0; i < a.length; i += 2) opt[a[i].replace(/^--/, "")] = isNaN(Number(a[i + 1])) ? a[i + 1] : Number(a[i + 1]);
// bake source: look_web.json says which UV the look was baked in (three bake: TEXCOORD_2 of kitchen_uv2.glb; Cycles
// bake_look.py: TEXCOORD_1 of kitchen_look.glb)
const webPre = JSON.parse(fs.readFileSync(path.resolve(root, opt.look, "look_web.json"), "utf8"));
opt.uv ||= webPre.uv || "TEXCOORD_1";
opt.in ||= opt.uv === "TEXCOORD_2" ? "assets/build/kitchen_uv2.glb" : "assets/build/kitchen_look.glb";
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const doc = await io.read(path.resolve(root, opt.in));
const R = doc.getRoot();
await doc.transform(dequantize());
const web = JSON.parse(fs.readFileSync(path.resolve(root, opt.look, "look_web.json"), "utf8"));
const unlit = doc.createExtension(KHRMaterialsUnlit);
const buf = R.listBuffers()[0];
for (const g of Object.keys(web.groups)) {
	const node = R.listNodes().find((n) => n.getName() === `kitchen_${g}`);
	const mesh = node?.getMesh();
	if (!mesh) { console.warn("no mesh kitchen_" + g); continue; }
	const img = fs.readFileSync(path.resolve(root, opt.look, `look_${g}.webp`));
	const tex = doc.createTexture(`look_${g}`).setImage(new Uint8Array(img)).setMimeType("image/webp");
	const specP = path.resolve(root, opt.look, `spec_${g}.webp`);
	const mat = doc.createMaterial(`BAKED_${g}`).setBaseColorTexture(tex).setExtension("KHR_materials_unlit", unlit.createUnlit())
		.setRoughnessFactor(1).setMetallicFactor(0)
		.setExtras({ lean: { kind: "baked", radiance_scale: web.radiance_scale, exposure_ref: JSON.parse(fs.readFileSync(path.resolve(root, "assets/textures/lightmaps/lightmaps.json"), "utf8")).exposure, encoding: "sRGB(radiance / radiance_scale)" } });
	if (fs.existsSync(specP)) mat.setMetallicRoughnessTexture(doc.createTexture(`spec_${g}`).setImage(new Uint8Array(fs.readFileSync(specP))).setMimeType("image/webp"));
	const prims = mesh.listPrimitives().filter((p) => p.getMode() === 4);
	for (const p of prims) {
		const uv1 = p.getAttribute(opt.uv);
		if (!uv1) throw new Error(`kitchen_${g}: primitive without ${opt.uv}`);
		p.setAttribute("TEXCOORD_0", uv1);
		for (const k of ["TEXCOORD_1", "TEXCOORD_2", "NORMAL", "TANGENT", "COLOR_0"]) p.setAttribute(k, null);
		p.setMaterial(mat);
	}
	const j = joinPrimitives(prims);
	for (const p of prims) { mesh.removePrimitive(p); p.dispose(); }
	mesh.addPrimitive(j);
}
// root extras for the engine: radiance scale + the exposure the bake was graded at (lightmaps.json "exposure")
const lmj = JSON.parse(fs.readFileSync(path.resolve(root, "assets/textures/lightmaps/lightmaps.json"), "utf8"));
const kroot = R.listNodes().find((n) => n.getName() === "kitchen");
if (kroot) kroot.setExtras({ ...(kroot.getExtras() || {}), lean: { version: 1, radiance_scale: web.radiance_scale, exposure_ref: lmj.exposure, env: "assets/env/env.json" } });
for (const m of R.listMaterials()) if (!m.listParents().some((p) => p.propertyType === "Primitive")) m.dispose();
const tmp = path.resolve(root, "assets/build/kitchen_baked_tmp.glb");
await io.write(tmp, doc);
const out = execFileSync("node", [path.join(root, "tools/props_diet.mjs"), tmp, opt.out, "--error", String(opt.error), "--atlas", String(opt.atlas), "--tile", String(opt.tile), "--label", String(opt.label)], { encoding: "utf8", stdio: ["ignore", "pipe", "inherit"] });
const rep = JSON.parse(out.slice(out.indexOf("{")));
// root extras for the engine
const b = fs.readFileSync(path.resolve(root, opt.out)); const jl = b.readUInt32LE(12); const J = JSON.parse(b.subarray(20, 20 + jl));
console.log(JSON.stringify({ ...rep, radiance_scale: web.radiance_scale, look: web.groups, materials: J.materials.map((m) => m.name) }, null, 1));
