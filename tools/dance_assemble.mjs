// Merge the dance units' clip parts into assets/models/rat_dances.glb (dance track, SPEC §19).
//
//   node tools/dance_assemble.mjs [--out assets/models/rat_dances.glb] [--no-compress] \
//        [parts...  default: assets/models/dance_parts/moves.glb assets/models/dance_parts/mocap.glb]
//
// - The first part supplies the skeleton (no meshes kept). Animations from every part are copied
//   and their channels rebound to the first part's nodes by name. Rest poses are checked to match.
// - `dance_meta` (a JSON string or object in any node's extras) is merged; clip names must be unique
//   and every animation must have a meta entry (warns otherwise).
// - Output: root node named `rat_dances`, armature extras `dance_meta` (JSON string), resampled,
//   meshopt-compressed (three.js: GLTFLoader.setMeshoptDecoder).
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { resample, prune, meshopt, dedup } from "@gltf-transform/functions";
import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const argv = process.argv.slice(2);
const opt = (k, d) => { const i = argv.indexOf(k); if (i < 0) return d; const v = argv[i + 1]; argv.splice(i, 2); return v; };
const flag = (k) => { const i = argv.indexOf(k); if (i < 0) return false; argv.splice(i, 1); return true; };
const OUT = path.resolve(ROOT, opt("--out", "assets/models/rat_dances.glb"));
const noCompress = flag("--no-compress");
const parts = (argv.length ? argv : ["assets/models/dance_parts/moves.glb", "assets/models/dance_parts/mocap.glb"]).map((p) => path.resolve(ROOT, p));

await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const fs = await import("node:fs");

const readMeta = (doc) => {
	let meta = {};
	for (const n of doc.getRoot().listNodes()) {
		const m = n.getExtras()?.dance_meta;
		if (m) Object.assign(meta, typeof m === "string" ? JSON.parse(m) : m);
	}
	return meta;
};

const present = parts.filter((p) => fs.existsSync(p));
for (const p of parts) if (!fs.existsSync(p)) console.warn("missing part (skipped):", path.relative(ROOT, p));
if (!present.length) { console.error("no parts found"); process.exit(1); }

const doc = await io.read(present[0]);
const root = doc.getRoot();
const buffer = root.listBuffers()[0] || doc.createBuffer();
const nodeByName = new Map(root.listNodes().map((n) => [n.getName(), n]));
const meta = readMeta(doc);
const names = new Set(root.listAnimations().map((a) => a.getName()));
const sources = { [path.basename(present[0])]: [...names] };

const close = (a, b, eps) => a.every((v, i) => Math.abs(v - b[i]) < eps);
for (const p of present.slice(1)) {
	const src = await io.read(p);
	const srcMeta = readMeta(src);
	// rest-pose check
	let mism = 0;
	for (const n of src.getRoot().listNodes()) {
		const d = nodeByName.get(n.getName());
		if (!d) continue;
		if (!close(n.getTranslation(), d.getTranslation(), 1e-4) || !close(n.getRotation(), d.getRotation(), 1e-3)) mism++;
	}
	if (mism) console.warn(`${path.basename(p)}: ${mism} nodes have a different rest transform than ${path.basename(present[0])} (clips may need retargetClips at runtime)`);
	const list = [];
	for (const a of src.getRoot().listAnimations()) {
		let name = a.getName();
		if (names.has(name)) { console.warn(`duplicate clip ${name} in ${path.basename(p)} — skipped`); continue; }
		names.add(name); list.push(name);
		const na = doc.createAnimation(name);
		const sMap = new Map();
		for (const s of a.listSamplers()) {
			const cp = (acc) => doc.createAccessor().setType(acc.getType()).setArray(acc.getArray().slice()).setBuffer(buffer).setNormalized(acc.getNormalized());
			const ns = doc.createAnimationSampler().setInput(cp(s.getInput())).setOutput(cp(s.getOutput())).setInterpolation(s.getInterpolation());
			na.addSampler(ns); sMap.set(s, ns);
		}
		for (const c of a.listChannels()) {
			const tn = c.getTargetNode()?.getName();
			const d = nodeByName.get(tn);
			if (!d) { console.warn(`${name}: no target node ${tn}`); continue; }
			na.addChannel(doc.createAnimationChannel().setTargetNode(d).setTargetPath(c.getTargetPath()).setSampler(sMap.get(c.getSampler())));
		}
		if (srcMeta[name]) meta[name] = srcMeta[name];
	}
	sources[path.basename(p)] = list;
}

// strip meshes/skins/materials: actions + skeleton only (like rat_anims.glb)
for (const n of root.listNodes()) { if (n.getMesh()) n.setMesh(null); if (n.getSkin()) n.setSkin(null); }
for (const s of root.listSkins()) s.dispose();

for (const n of [...names]) if (!meta[n]) console.warn(`clip ${n} has no dance_meta entry`);
for (const k of Object.keys(meta)) if (!names.has(k)) { console.warn(`dance_meta entry ${k} has no clip — dropped`); delete meta[k]; }

// put meta on the armature (parent of `root` bone) and name the scene root after the file
const boneRoot = nodeByName.get("root");
const scene = root.listScenes()[0];
let top = scene.listChildren()[0];
if (scene.listChildren().length !== 1) {
	top = doc.createNode("rat_dances");
	for (const c of scene.listChildren()) { scene.removeChild(c); top.addChild(c); }
	scene.addChild(top);
}
top.setName("rat_dances");
const armature = (boneRoot && root.listNodes().find((n) => n.listChildren().includes(boneRoot))) || top;
armature.setExtras({ ...armature.getExtras(), dance_meta: JSON.stringify(meta) });
top.setExtras({ ...top.getExtras(), dance_sources: sources });

await doc.transform(prune({ keepLeaves: true, keepAttributes: false, keepExtras: true }), resample({ tolerance: 1e-4 }), dedup());
if (!noCompress) await doc.transform(meshopt({ encoder: MeshoptEncoder, level: "medium" }));
await io.write(OUT, doc);
const anims = root.listAnimations();
console.log(`wrote ${path.relative(ROOT, OUT)}: ${anims.length} clips, ${(fs.statSync(OUT).size / 1024).toFixed(0)} KB`);
for (const a of anims) {
	const m = meta[a.getName()] || {};
	const dur = Math.max(...a.listSamplers().map((s) => s.getInput().getMax([0])[0]));
	const want = m.beats ? (m.beats * 60) / 123 : null;
	console.log(`  ${a.getName().padEnd(26)} ${dur.toFixed(3)}s ${m.beats ?? "?"} beats ${m.kind ?? "?"} ${m.energy ?? "?"}${want && Math.abs(want - dur) > 0.04 ? `  !! expected ${want.toFixed(3)}s at 123 BPM` : ""}`);
}
