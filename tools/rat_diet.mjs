// Split the rat model for the page budget (SPEC §25): assets/models/rat.glb keeps only what the default
// "lowpoly" look reads; assets/models/rat_full.glb keeps everything (fur/matte `body` mesh included).
// Notes: docs/agent-notes/assets-anim.md.
//
// Usage: node tools/rat_diet.mjs [--src <raw rat.glb>] [--out <dir>] [--normal 10] [--uv 12]
//   --src   the raw character-track rat.glb (default assets/build/diet_src/rat.glb, extracted from git @ SRC_REV
//           when missing). After the character track rebuilds rat.glb, copy it there and re-run.
//
// rat_full.glb: the raw file, byte for byte (same rig, every mesh, morph and attribute). Load it with
//   createRat(id, {look: "fur" | "matte", url: "/assets/models/rat_full.glb"}).
// rat.glb:
//   - drops node+mesh `body` (18.8k verts, 6 morphs: only the fur/matte looks use it)
//   - drops attributes no lowpoly path reads: TANGENT (no normal maps), _FLOW (fur comb), _FURLEN (fur length),
//     _FC (fur.js copies it to vFc, which no fragment reads), TEXCOORD_0 except on the ears (only vEarUv reads uv)
//     (kept: POSITION NORMAL JOINTS_0 WEIGHTS_0 _COATA _COATB _SN _EAR_INNER, ear TEXCOORD_0)
//   - _SN / _COATA / _COATB (in [-1,1]) -> normalized int16 (rat.js reads them through toFloat())
//   - quantises NORMAL / TEXCOORD / JOINTS / WEIGHTS only; POSITION and every morph delta stay float
//     (rat.js bakes var_* morphs and ear scaling on the CPU in metres, AGENT_NOTES), morph targets sparse
//   - keeps every node (all 75 bones, the frozen skeleton, sockets) and every morph target name
//   - EXT_meshopt_compression (FILTER)
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { NodeIO, PropertyType } from "@gltf-transform/core";
import { ALL_EXTENSIONS, EXTMeshoptCompression } from "@gltf-transform/extensions";
import { prune, quantize, sparse, reorder, dedup } from "@gltf-transform/functions";
import { MeshoptEncoder, MeshoptDecoder } from "meshoptimizer";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const SRC_REV = "2f25861"; // last commit whose assets/models/rat.glb is the raw character-track file
const args = process.argv.slice(2);
const opt = { src: path.join(root, "assets/build/diet_src/rat.glb"), out: path.join(root, "assets/models"), normal: 10, uv: 12 };
for (let i = 0; i < args.length; i++) {
	const a = args[i];
	if (a === "--src") opt.src = path.resolve(args[++i]);
	else if (a === "--out") opt.out = path.resolve(args[++i]);
	else if (a === "--normal") opt.normal = Number(args[++i]);
	else if (a === "--uv") opt.uv = Number(args[++i]);
	else throw new Error("unknown arg " + a);
}
if (!fs.existsSync(opt.src)) {
	fs.mkdirSync(path.dirname(opt.src), { recursive: true });
	fs.writeFileSync(opt.src, execFileSync("git", ["-C", root, "show", `${SRC_REV}:assets/models/rat.glb`], { maxBuffer: 1 << 28 }));
	console.log(`extracted raw rat.glb @ ${SRC_REV} -> ${path.relative(root, opt.src)}`);
}
const FULL_ONLY_MESHES = ["body"];
const DROP_ATTR = ["TANGENT", "_FLOW", "_FURLEN", "_FC"];
const UV_MESHES = /^ear\./; // TEXCOORD_0 is read only for ears (vEarUv); the merge fills a missing uv with zeros
const SNORM16 = ["_SN", "_COATA", "_COATB"]; // CPU readers go through rat.js toFloat(); shaders get normalized attribs

await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder });
fs.mkdirSync(opt.out, { recursive: true });

// rat_full.glb
const fullDst = path.join(opt.out, "rat_full.glb");
fs.copyFileSync(opt.src, fullDst);

// rat.glb
const doc = await io.read(opt.src);
const r = doc.getRoot();
for (const n of r.listNodes()) {
	if (!FULL_ONLY_MESHES.includes(n.getName())) continue;
	if (n.listChildren().length) throw new Error(`${n.getName()} has children; refusing to drop it`);
	const m = n.getMesh();
	n.dispose();
	if (m && !m.listParents().some((p) => p.propertyType === PropertyType.NODE)) {
		// Mesh.dispose() leaves its primitives (and their accessors) alive: dispose them explicitly
		for (const p of m.listPrimitives()) { for (const t of p.listTargets()) t.dispose(); p.dispose(); }
		m.dispose();
	}
}
let dropped = 0;
for (const n of r.listNodes()) {
	const m = n.getMesh();
	if (!m) continue;
	for (const p of m.listPrimitives()) {
		for (const s of DROP_ATTR) if (p.getAttribute(s)) { p.setAttribute(s, null); dropped++; }
		if (!UV_MESHES.test(n.getName()) && p.getAttribute("TEXCOORD_0")) { p.setAttribute("TEXCOORD_0", null); dropped++; }
		for (const s of SNORM16) {
			const a = p.getAttribute(s);
			if (!a || a.getComponentType() !== 5126) continue;
			const v = a.getArray();
			if (v.some((x) => Math.abs(x) > 1)) { console.warn(`  ${n.getName()}.${s} outside [-1,1]: left float`); continue; }
			const q = new Int16Array(v.length);
			for (let i = 0; i < v.length; i++) q[i] = Math.round(v[i] * 32767);
			p.setAttribute(s, a.clone().setArray(q).setNormalized(true));
		}
	}
}
await doc.transform(
	prune({ keepLeaves: true, keepAttributes: true, keepExtras: true, propertyTypes: [PropertyType.MESH, PropertyType.MATERIAL, PropertyType.ACCESSOR, PropertyType.TEXTURE] }),
	dedup({ propertyTypes: [PropertyType.ACCESSOR] }),
	reorder({ encoder: MeshoptEncoder, target: "size" }),
	quantize({ pattern: /^(NORMAL|TEXCOORD_\d+|JOINTS_\d+|WEIGHTS_\d+)$/, patternTargets: /^$/, quantizeNormal: opt.normal, quantizeTexcoord: opt.uv, quantizeWeight: 8, normalizeWeights: true }),
	sparse({ ratio: 1 / 3 }),
);
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });
const dst = path.join(opt.out, "rat.glb");
await io.write(dst, doc);
let verts = 0, tris = 0;
for (const m of r.listMeshes()) for (const p of m.listPrimitives()) { verts += p.getAttribute("POSITION").getCount(); tris += (p.getIndices()?.getCount() ?? p.getAttribute("POSITION").getCount()) / 3; }
console.log(`rat.glb: ${fs.statSync(opt.src).size} -> ${fs.statSync(dst).size} B  meshes ${r.listMeshes().length} verts ${verts} tris ${tris} (dropped ${dropped} attributes)  rat_full.glb ${fs.statSync(fullDst).size} B`);
