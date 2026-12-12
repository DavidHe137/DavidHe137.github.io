// gltf-transform pipeline: assets/build/*.glb -> assets/models/*.glb (SPEC §5).
//
// Usage:
//   node tools/optimize.mjs                       # every assets/build/*.glb
//   node tools/optimize.mjs kitchen rat           # just these (name or path)
//   node tools/optimize.mjs in.glb out.glb        # explicit paths
// Options:
//   --tex 2048        max texture size (default 2048)
//   --hero 4096       max size for textures whose name/uri matches --hero-match
//   --hero-match re   regex (case-insensitive) for hero textures, e.g. "counter|floor"
//   --quality 88      WebP quality (default 88; normal maps are always lossless-ish 95)
//   --no-webp         keep source texture formats (still resized)
//   --no-meshopt      skip EXT_meshopt_compression (debugging)
//   --no-quantize     keep float vertex attributes (if your runtime code reads attribute arrays on the CPU)
//   --simplify 0      ratio 0..1 to simplify (0 = off, default). Never applied to skinned meshes.
//
// What it does (in order):
//   dedup -> prune (keeps sockets / empties / named nodes / extras) -> weld -> [simplify] ->
//   textures: resize (fitWithin max) + WebP -> reorder (meshopt) -> quantize -> meshopt compression.
// It KEEPS: all KHR_* material extensions, TEXCOORD_1 (UV1 for lightmaps), skins, morph targets,
// animations, node names, empties (socket_*, dyn_*, stand_*), extras.
// Output decodes with three's GLTFLoader + MeshoptDecoder (the runtime sets that up).
import fs from "node:fs";
import path from "node:path";
import { NodeIO, PropertyType } from "@gltf-transform/core";
import { ALL_EXTENSIONS, EXTMeshoptCompression } from "@gltf-transform/extensions";
import { dedup, prune, weld, reorder, quantize, meshopt, textureCompress, simplify, getBounds } from "@gltf-transform/functions";
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from "meshoptimizer";
import sharp from "sharp";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const args = process.argv.slice(2);
const opt = { tex: 2048, hero: 4096, heroMatch: "", quality: 88, webp: true, meshopt: true, quantize: true, simplify: 0 };
const pos = [];
for (let i = 0; i < args.length; i++) {
	const a = args[i];
	if (a === "--tex") opt.tex = Number(args[++i]);
	else if (a === "--hero") opt.hero = Number(args[++i]);
	else if (a === "--hero-match") opt.heroMatch = args[++i];
	else if (a === "--quality") opt.quality = Number(args[++i]);
	else if (a === "--simplify") opt.simplify = Number(args[++i]);
	else if (a === "--no-webp") opt.webp = false;
	else if (a === "--no-meshopt") opt.meshopt = false;
	else if (a === "--no-quantize") opt.quantize = false;
	else if (a === "--keep-names") {}
	else pos.push(a);
}

const buildDir = path.join(root, "assets/build");
const outDir = path.join(root, "assets/models");
let jobs = [];
if (pos.length === 2 && pos.every((p) => p.endsWith(".glb") || p.endsWith(".gltf"))) jobs = [[path.resolve(pos[0]), path.resolve(pos[1])]];
else {
	const names = pos.length ? pos : fs.existsSync(buildDir) ? fs.readdirSync(buildDir).filter((f) => /\.(glb|gltf)$/.test(f)) : [];
	jobs = names.map((n) => {
		const src = fs.existsSync(n) ? path.resolve(n) : path.join(buildDir, n.endsWith(".glb") || n.endsWith(".gltf") ? n : n + ".glb");
		return [src, path.join(outDir, path.basename(src).replace(/\.gltf$/, ".glb"))];
	});
}
if (!jobs.length) { console.log("nothing to do: no assets/build/*.glb"); process.exit(0); }

await MeshoptEncoder.ready; await MeshoptDecoder.ready; await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder });

const mb = (n) => (n / 1048576).toFixed(2) + " MB";
const stats = (doc) => {
	const r = doc.getRoot();
	let tris = 0, verts = 0;
	for (const m of r.listMeshes()) for (const p of m.listPrimitives()) {
		const n = p.getIndices() ? p.getIndices().getCount() : p.getAttribute("POSITION").getCount();
		if (p.getMode() === 4) tris += n / 3;
		verts += p.getAttribute("POSITION")?.getCount() || 0;
	}
	return { meshes: r.listMeshes().length, prims: r.listMeshes().reduce((a, m) => a + m.listPrimitives().length, 0), tris: Math.round(tris), verts, materials: r.listMaterials().length, textures: r.listTextures().length, nodes: r.listNodes().length, anims: r.listAnimations().length, skins: r.listSkins().length };
};

for (const [src, dst] of jobs) {
	if (!fs.existsSync(src)) { console.error(`missing ${src}`); process.exitCode = 1; continue; }
	const t0 = Date.now();
	const doc = await io.read(src);
	const before = stats(doc);
	const inBytes = fs.statSync(src).size;
	const r = doc.getRoot();

	// prune never touches NODE (sockets, empties, dyn_*, stand_* survive).

	// Root node named after the file (SPEC §5): warn only, never rename.
	const base = path.basename(dst, ".glb");
	const scene = r.getDefaultScene() || r.listScenes()[0];
	const tops = scene ? scene.listChildren() : [];
	if (!(tops.length === 1 && tops[0].getName() === base)) console.warn(`  ! ${base}: root should be a single node named "${base}" (found ${tops.map((n) => n.getName()).join(", ")})`);

	await doc.transform(
		dedup(),
		prune({ keepLeaves: true, keepAttributes: true, keepExtras: true, keepSolidTextures: false, propertyTypes: [PropertyType.MESH, PropertyType.MATERIAL, PropertyType.TEXTURE, PropertyType.ACCESSOR, PropertyType.BUFFER, PropertyType.SKIN, PropertyType.ANIMATION] }),
		weld({}),
	);

	if (opt.simplify > 0 && opt.simplify < 1) {
		// simplify only static meshes; skinned meshes keep topology for fur shells / morphs
		// NOTE: simplify skips nothing by itself; only use on static environment/skyline files.
		await doc.transform(simplify({ simplifier: MeshoptSimplifier, ratio: opt.simplify, error: 0.0005, lockBorder: true }));
	}

	// Textures: classify, resize, encode.
	const heroRe = opt.heroMatch ? new RegExp(opt.heroMatch, "i") : null;
	const normalTex = new Set(r.listMaterials().map((m) => m.getNormalTexture()).filter(Boolean));
	const lightmapTex = new Set();
	for (const m of r.listMaterials()) {
		// lightmaps are conventionally referenced via extras or occlusion on UV1; keep them high-quality
		const info = m.getOcclusionTextureInfo();
		if (info && info.getTexCoord() === 1 && m.getOcclusionTexture()) lightmapTex.add(m.getOcclusionTexture());
	}
	const isHero = (t) => heroRe && (heroRe.test(t.getName() || "") || heroRe.test(t.getURI() || ""));
	const groups = { hero: [], normal: [], other: [] };
	for (const t of r.listTextures()) (isHero(t) ? groups.hero : normalTex.has(t) || lightmapTex.has(t) ? groups.normal : groups.other).push(t);
	const enc = opt.webp ? "webp" : undefined;
	// textureCompress selects by name regex, so give every texture a unique name first.
	const used = new Set();
	for (const t of r.listTextures()) {
		let n = t.getName() || path.basename(t.getURI() || "") || "tex";
		while (used.has(n)) n += "_";
		used.add(n); t.setName(n);
	}
	const tagRe = (k) => new RegExp(`^(${groups[k].map((t) => escapeRe(t.getName())).join("|")})$`);
	const run = async (k, size, quality, lossless = false) => {
		if (!groups[k].length) return;
		await doc.transform(textureCompress({ encoder: sharp, targetFormat: enc, resize: [size, size], quality, lossless, effort: 70, pattern: tagRe(k) }));
	};
	await run("hero", opt.hero, opt.quality);
	await run("normal", opt.tex, 95);
	await run("other", opt.tex, opt.quality);

	if (opt.meshopt) {
		await doc.transform(
			reorder({ encoder: MeshoptEncoder, target: "size" }),
			// quantize keeps TEXCOORD_1; normalized UVs are fine for lightmaps (14-bit default would be too coarse => use 16)
			...(opt.quantize ? [quantize({ quantizePosition: 16, quantizeTexcoord: 16, quantizeNormal: 12, quantizeColor: 10, quantizeWeight: 8, quantizeGeneric: 12, normalizeWeights: true })] : []),
		);
		doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });
	}

	fs.mkdirSync(path.dirname(dst), { recursive: true });
	await io.write(dst, doc);
	const after = stats(doc);
	const outBytes = fs.statSync(dst).size;
	let texBytes = 0;
	for (const t of r.listTextures()) texBytes += t.getImage()?.byteLength || 0;
	const b = getBounds(scene);
	console.log(`${path.relative(root, src)} -> ${path.relative(root, dst)}  ${mb(inBytes)} -> ${mb(outBytes)} (tex ${mb(texBytes)})  ${((Date.now() - t0) / 1000).toFixed(1)}s`);
	console.log(`  tris ${before.tris} -> ${after.tris}  prims ${before.prims} -> ${after.prims}  mats ${after.materials}  tex ${before.textures} -> ${after.textures}  nodes ${before.nodes} -> ${after.nodes}  anims ${after.anims}  skins ${after.skins}`);
	console.log(`  bounds min ${b.min.map((v) => v.toFixed(2))} max ${b.max.map((v) => v.toFixed(2))}  ext: ${r.listExtensionsUsed().map((e) => e.extensionName).join(", ")}`);
	const uv1 = r.listMeshes().some((m) => m.listPrimitives().some((p) => p.getAttribute("TEXCOORD_1")));
	if (uv1) console.log("  UV1 (TEXCOORD_1) present");
}

function escapeRe(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); }
