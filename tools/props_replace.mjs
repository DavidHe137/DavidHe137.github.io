// Replace a few props' subtrees in assets/models/props.glb with freshly built ones (assets track).
// Rebuilding every prop to move three of them would also re-roll everything else that is not bit-deterministic;
// this swaps only the named roots.
//   blender -b -P tools/blender/props_build.py -- --only basil,shelves,rainwear --out assets/build/props3
//   node tools/blender/props_pack.mjs --in assets/build/props3 --out assets/build/props3_packed.glb
//   node tools/props_replace.mjs [--from assets/build/props3_packed.glb] [--into assets/models/props.glb]
// Every top-level prop root found in --from (children of its "props" node) replaces the node of the same name under
// "props" in --into (removed with its whole subtree; meshes/materials/textures then pruned). Output is re-encoded with
// EXT_meshopt_compression like props_pack.mjs. Node names, sockets, col_ boxes and extras come from the builder.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(new URL("./package.json", import.meta.url).pathname);
const { NodeIO } = require("@gltf-transform/core");
const { ALL_EXTENSIONS } = require("@gltf-transform/extensions");
const { copyToDocument, prune, dedup, meshopt } = require("@gltf-transform/functions");
const { MeshoptEncoder, MeshoptDecoder } = require("meshoptimizer");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { from: "assets/build/props3_packed.glb", into: "assets/models/props.glb", out: "" };
const a = process.argv.slice(2); for (let i = 0; i < a.length; i += 2) opt[a[i].replace(/^--/, "")] = a[i + 1];
opt.out ||= opt.into;
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder });
const dst = await io.read(path.resolve(root, opt.into)), src = await io.read(path.resolve(root, opt.from));
const propsNode = (d) => d.getRoot().listNodes().find((n) => n.getName() === "props");
const D = propsNode(dst), Sn = propsNode(src);
if (!D || !Sn) throw new Error("no 'props' root node");
const disposeTree = (n) => { for (const c of n.listChildren()) disposeTree(c); n.dispose(); };
const replaced = [];
for (const s of Sn.listChildren()) {
	const old = D.listChildren().find((n) => n.getName() === s.getName());
	if (!old) { console.warn("not in target, adding:", s.getName()); }
	const map = copyToDocument(dst, src, [s]);
	const copy = map.get(s);
	if (old) { const idx = D.listChildren().indexOf(old); disposeTree(old); }
	D.addChild(copy);
	replaced.push(s.getName());
}
// one buffer only (GLB)
const buf = dst.getRoot().listBuffers()[0];
for (const acc of dst.getRoot().listAccessors()) acc.setBuffer(buf);
for (const b of dst.getRoot().listBuffers()) if (b !== buf) b.dispose();
await dst.transform(dedup(), prune({ keepExtras: true, keepLeaves: true }), meshopt({ encoder: MeshoptEncoder, level: "high", quantizePosition: 12, quantizeNormal: 8, quantizeTexcoord: 12 }));
await io.write(path.resolve(root, opt.out), dst);
console.log(JSON.stringify({ replaced, out: opt.out, bytes: fs.statSync(path.resolve(root, opt.out)).size }));
