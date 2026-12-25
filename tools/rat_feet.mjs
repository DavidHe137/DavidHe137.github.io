// Shorten the rat's hind feet: everything from the ankle forwards, sole and toes, along the foot.
//   node tools/rat_feet.mjs [--k 0.72] [--src <rat.glb>] [--out assets/models/rat.glb]
// Reads the model as it was with the long feet (git @ SRC_REV), so running it twice does not shorten them twice.
// The clips are fitted to the new feet by tools/bake_clips.mjs: run that afterwards.
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS, EXTMeshoptCompression } from "@gltf-transform/extensions";
import { MeshoptEncoder, MeshoptDecoder } from "meshoptimizer";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const SRC_REV = "3c5fab2"; // the last commit with the long feet (39 mm)
const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const K = +arg("k", 0.72), ANKLE = -0.04; // metres along the foot (+z is forwards), where the ankle is at rest
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder });
const src = arg("src"), doc = await io.readBinary(new Uint8Array(src ? fs.readFileSync(src) : execFileSync("git", ["-C", root, "show", `${SRC_REV}:assets/models/rat.glb`], { maxBuffer: 1 << 28 })));
const R = doc.getRoot(), node = R.listNodes().find((n) => n.getName() === "body_lowpoly"), prim = node.getMesh().listPrimitives()[0], skin = node.getSkin(), joints = skin.listJoints(), names = joints.map((j) => j.getName());

// which vertices are the foot's, and how much of each
const P = prim.getAttribute("POSITION"), J = prim.getAttribute("JOINTS_0"), W = prim.getAttribute("WEIGHTS_0"), N = prim.getAttribute("NORMAL"), SN = prim.getAttribute("_SN");
const isFoot = names.map((n) => /^(foot|toe)\./.test(n)), z = (v) => ANKLE + (v - ANKLE) * K, mine = [];
for (let i = 0; i < P.getCount(); i++) { const j = J.getElement(i, []), w = W.getElement(i, []); let s = 0; w.forEach((x, k) => { if (isFoot[j[k]]) s += x; }); mine.push(s > 0.5); }
const unit = (v) => { const l = Math.hypot(...v) || 1; return v.map((x) => x / l); };
let n = 0;
for (let i = 0; i < P.getCount(); i++) {
	if (!mine[i]) continue; n++;
	const p = P.getElement(i, []); P.setElement(i, [p[0], p[1], z(p[2])]);
	const a = SN.getElement(i, []); SN.setElement(i, unit([a[0], a[1] / K, a[2]])); // (the smooth normal is stored with Blender's axes: y is backwards)
	for (const t of prim.listTargets()) { const d = t.getAttribute("POSITION"), e = d.getElement(i, []); if (e[2]) d.setElement(i, [e[0], e[1], e[2] * K]); }
}
const I = prim.getIndices().getArray();
for (let k = 0; k < I.length; k += 3) { // flat faces: one normal each
	const v = [I[k], I[k + 1], I[k + 2]]; if (!mine[v[0]]) continue;
	const [a, b, c] = v.map((i) => P.getElement(i, [])), u = b.map((x, q) => x - a[q]), w = c.map((x, q) => x - a[q]), f = unit([u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]);
	for (const i of v) N.setElement(i, f);
}
// the toe joints move back with the toes: their place under the foot bone, and where the skin finds them at rest
const inv = (m) => { const o = [m[0], m[4], m[8], m[1], m[5], m[9], m[2], m[6], m[10]], t = [m[12], m[13], m[14]]; return (p) => { const d = p.map((x, k) => x - t[k]); return [0, 1, 2].map((r) => o[r * 3] * d[0] + o[r * 3 + 1] * d[1] + o[r * 3 + 2] * d[2]); }; };
const ibm = skin.getInverseBindMatrices(), out = {};
for (const s of ["L", "R"]) {
	const toe = joints[names.indexOf("toe." + s)], foot = joints[names.indexOf("foot." + s)], at = toe.getWorldTranslation(), to = [at[0], at[1], z(at[2])], d = to[2] - at[2];
	toe.setTranslation(inv(foot.getWorldMatrix())(to));
	const i = names.indexOf("toe." + s), m = ibm.getElement(i, []); for (let r = 0; r < 3; r++) m[12 + r] -= m[8 + r] * d; ibm.setElement(i, m); // the inverse of (moved by d, then as it was)
	out[s] = toe.getWorldTranslation().map((x) => +(x * 1000).toFixed(2));
}
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });
const dst = arg("out", path.join(root, "assets/models/rat.glb")); await io.write(dst, doc);
console.log(`rat.glb: ${n} vertices of the feet, toe joints now at ${JSON.stringify(out)} mm, ${fs.statSync(dst).size} B`);
