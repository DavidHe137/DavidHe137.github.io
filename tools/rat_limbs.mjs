// Rebuild the legs, paws and tail of the low-poly rat as separate closed shells that plug into the body.
// Usage: node tools/rat_limbs.mjs [--python <python with bpy + numpy>] [--src <rat.glb from rat_diet.mjs>]
//
// Why: build_lowpoly decimated body and legs as one surface. At 759 triangles nothing was left of the belly between
// the knee and the elbow, or of the gap between shin and foot: single triangles ran from one to the other and were
// pulled to 4x their length in every stride. The shells below overlap at the joints instead, so no triangle spans one.
// The head, the back and their facets stay as they were. Run it after rat_diet.mjs (default source: git @ SRC_REV).
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS, EXTMeshoptCompression } from "@gltf-transform/extensions";
import { MeshoptEncoder, MeshoptDecoder } from "meshoptimizer";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const SRC_REV = "99d969c"; // the last commit whose rat.glb has the one-piece body
const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "rat-limbs-"));
let src = arg("src");
if (!src) { src = path.join(tmp, "rat.glb"); fs.writeFileSync(src, execFileSync("git", ["-C", root, "show", `${SRC_REV}:assets/models/rat.glb`], { maxBuffer: 1 << 28 })); }

await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder });
const doc = await io.read(src);
const node = doc.getRoot().listNodes().find((n) => n.getName() === "body_lowpoly");
const prim = node.getMesh().listPrimitives()[0], skin = node.getSkin();
const read = (a) => { const o = []; for (let i = 0, e = []; i < a.getCount(); i++) o.push(...a.getElement(i, e)); return o; };
const ibm = read(skin.getInverseBindMatrices());
const body = { index: [...prim.getIndices().getArray()], joints: skin.listJoints().map((j) => j.getName()), ibm, targets: prim.listTargets().map((t) => read(t.getAttribute("POSITION"))) };
for (const s of ["POSITION", "JOINTS_0", "WEIGHTS_0", "_SN", "_COATA", "_COATB"]) body[s] = read(prim.getAttribute(s));
fs.writeFileSync(path.join(tmp, "in.json"), JSON.stringify(body));
execFileSync(arg("python", "python3"), [path.join(root, "tools/blender/rat_limbs.py"), path.join(tmp, "in.json"), path.join(tmp, "out.json")], { stdio: "inherit" });
const out = JSON.parse(fs.readFileSync(path.join(tmp, "out.json"), "utf8"));

const n = out.POSITION.length / 3;
const set = (sem, arr) => { const a = prim.getAttribute(sem); prim.setAttribute(sem, a.clone().setArray(arr)); };
const snorm = (v) => Int16Array.from(v, (x) => Math.round(Math.max(-1, Math.min(1, x)) * 32767));
const like = (sem, v) => (prim.getAttribute(sem).getComponentType() === 5126 ? Float32Array.from(v) : prim.getAttribute(sem).getComponentType() === 5120 ? Int8Array.from(v, (x) => Math.round(x * 127)) : snorm(v));
for (const s of ["_SN", "_COATA", "_COATB", "NORMAL"]) set(s, like(s, out[s]));
set("POSITION", Float32Array.from(out.POSITION));
set("JOINTS_0", Uint8Array.from(out.JOINTS_0));
const w8 = new Uint8Array(n * 4);
for (let i = 0; i < n; i++) { // sums to exactly 255
	const w = out.WEIGHTS_0.slice(i * 4, i * 4 + 4).map((x) => Math.round(x * 255));
	w[w.indexOf(Math.max(...w))] += 255 - w.reduce((a, b) => a + b, 0);
	w8.set(w, i * 4);
}
prim.setAttribute("WEIGHTS_0", prim.getAttribute("WEIGHTS_0").clone().setArray(w8).setNormalized(true));
prim.setIndices(prim.getIndices().clone().setArray(Uint16Array.from({ length: n }, (_, i) => i)));
prim.listTargets().forEach((t, k) => {
	for (const s of t.listSemantics()) {
		const a = t.getAttribute(s).clone().setSparse(true);
		t.setAttribute(s, s === "POSITION" ? a.setArray(Float32Array.from(out.targets[k])) : a.setNormalized(false).setArray(new Float32Array(n * 3)));
	}
});
const { prune, reorder } = await import("@gltf-transform/functions");
await doc.transform(prune({ keepLeaves: true, keepAttributes: true, keepExtras: true, propertyTypes: ["Accessor"] }));
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });
const dst = arg("out", path.join(root, "assets/models/rat.glb"));
await io.write(dst, doc);
fs.rmSync(tmp, { recursive: true });
console.log(`rat.glb: body ${n / 3} triangles, ${fs.statSync(dst).size} B`);
