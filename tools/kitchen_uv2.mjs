// Add the repacked lightmap UV (tools/blender/uv_repack.py -> assets/build/look3/uv2_<g>_{tri,uv}.npy) to the shipped kitchen.glb
// as TEXCOORD_2, splitting vertices whose triangle corners disagree (bow-tie vertices between islands). Assets track.
//   node tools/kitchen_uv2.mjs [--in assets/models/kitchen.glb] [--out assets/build/kitchen_uv2.glb]
// Blender drops degenerate triangles on import, so triangles are matched by their vertex triple (global index =
// primitive vertex offset + local index, primitives in order), not by position in the list.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(new URL("./package.json", import.meta.url).pathname);
const { NodeIO } = require("@gltf-transform/core");
const { ALL_EXTENSIONS } = require("@gltf-transform/extensions");
const { dequantize, unweld } = require("@gltf-transform/functions");
const { MeshoptDecoder } = require("meshoptimizer");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { in: "assets/models/kitchen.glb", out: "assets/build/kitchen_uv2.glb", groups: "room,wall,counter,cabinets" };
const a = process.argv.slice(2); for (let i = 0; i < a.length; i += 2) opt[a[i].replace(/^--/, "")] = a[i + 1];

// minimal .npy reader (little-endian <i4 / <f4, C order)
function readNpy(file) {
	const d = fs.readFileSync(file), hl = d.readUInt16LE(8), header = d.subarray(10, 10 + hl).toString();
	const body = d.subarray(10 + hl), ab = body.buffer.slice(body.byteOffset, body.byteOffset + body.byteLength);
	return { data: /<i4/.test(header) ? new Int32Array(ab) : new Float32Array(ab) };
}

await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder });
const doc = await io.read(path.resolve(root, opt.in));
await doc.transform(dequantize());
const R = doc.getRoot(), buf = R.listBuffers()[0];
for (const g of opt.groups.split(",")) {
	const tri = readNpy(path.resolve(root, `assets/build/look3/uv2_${g}_tri.npy`)).data, uv = readNpy(path.resolve(root, `assets/build/look3/uv2_${g}_uv.npy`)).data, nt = tri.length / 3;
	const byTri = new Map();
	for (let t = 0; t < nt; t++) {
		const v = [tri[3 * t], tri[3 * t + 1], tri[3 * t + 2]];
		const key = [...v].sort((x, y) => x - y).join(",");
		byTri.set(key, v.map((vi, k) => [vi, uv[6 * t + 2 * k], uv[6 * t + 2 * k + 1]]));
	}
	const mesh = R.listNodes().find((n) => n.getName() === `kitchen_${g}`).getMesh();
	let offset = 0, split = 0, missing = 0;
	for (const p of mesh.listPrimitives()) {
		const pos = p.getAttribute("POSITION"), n0 = pos.getCount(), ix = p.getIndices();
		const sems = p.listSemantics(); const arrays = Object.fromEntries(sems.map((s) => [s, Array.from(p.getAttribute(s).getArray())]));
		const sizes = Object.fromEntries(sems.map((s) => [s, p.getAttribute(s).getElementSize()]));
		const uv2 = new Array(n0).fill(null), idx = Array.from(ix.getArray());
		const dupOf = new Map(); // `${v}|${u},${v}` -> new vertex index
		for (let i = 0; i < idx.length; i += 3) {
			const loc = [idx[i], idx[i + 1], idx[i + 2]], glob = loc.map((x) => x + offset);
			const hit = byTri.get([...glob].sort((x, y) => x - y).join(","));
			for (let k = 0; k < 3; k++) {
				let want = [0, 0];
				if (hit) { const c = hit.find((h) => h[0] === glob[k]); want = [c[1], c[2]]; } else missing++;
				const v = loc[k];
				if (uv2[v] === null) { uv2[v] = want; continue; }
				if (Math.abs(uv2[v][0] - want[0]) < 1e-6 && Math.abs(uv2[v][1] - want[1]) < 1e-6) continue;
				const dk = `${v}|${want[0]},${want[1]}`;
				let nv = dupOf.get(dk);
				if (nv === undefined) {
					nv = uv2.length; uv2.push(want); dupOf.set(dk, nv); split++;
					for (const s of sems) for (let c = 0; c < sizes[s]; c++) arrays[s].push(arrays[s][v * sizes[s] + c]);
				}
				idx[i + k] = nv;
			}
		}
		for (const s of sems) { const src = p.getAttribute(s); p.setAttribute(s, doc.createAccessor().setType(src.getType()).setArray(new (src.getArray().constructor)(arrays[s])).setNormalized(src.getNormalized()).setBuffer(buf)); }
		p.setAttribute("TEXCOORD_2", doc.createAccessor().setType("VEC2").setArray(new Float32Array(uv2.flatMap((u) => u || [0, 0]))).setBuffer(buf));
		p.setIndices(doc.createAccessor().setType("SCALAR").setArray(uv2.length > 65535 ? new Uint32Array(idx) : new Uint16Array(idx)).setBuffer(buf));
		offset += n0;
	}
	console.log(`kitchen_${g}: +TEXCOORD_2, ${split} split vertices, ${missing / 3} degenerate tris (uv 0)`);
}
for (const e of R.listExtensionsUsed()) if (/meshopt|quantization/.test(e.extensionName)) e.dispose(); // plain intermediate
await io.write(path.resolve(root, opt.out), doc);
console.log("wrote", opt.out, fs.statSync(path.resolve(root, opt.out)).size);
