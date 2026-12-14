// Shrink a GLB's JSON chunk (it is not gzipped on GitHub Pages): float noise in node TRS / extras / factors is
// rounded (TRS to 6 significant digits, ~1 µm at 1 m; extras + material factors to 5), accessor min/max are kept
// exact for integers and rounded outward for floats. Also drops "generator" and empty "extras".
//   node tools/glb_compact.mjs in.glb [out.glb]        (or: import { compactGLB } from "./glb_compact.mjs")
import fs from "node:fs";

const sig = (v, n) => (Number.isInteger(v) || !Number.isFinite(v) ? v : Number(v.toPrecision(n)));
const r5 = (v) => (typeof v === "number" ? (Number.isInteger(v) ? v : Math.round(v * 1e5) / 1e5) : Array.isArray(v) ? v.map(r5) : v && typeof v === "object" ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, r5(x)])) : v);
function outward(v, up) { if (Number.isInteger(v)) return v; const p = Number(v.toPrecision(7)); return up ? (p < v ? p + Math.abs(p) * 1e-6 + 1e-9 : p) : (p > v ? p - Math.abs(p) * 1e-6 - 1e-9 : p); }

export function compactJSON(j) {
	if (j.asset) delete j.asset.generator;
	for (const n of j.nodes || []) {
		for (const k of ["translation", "rotation", "scale"]) if (n[k]) n[k] = n[k].map((v) => sig(v, k === "rotation" ? 7 : 6));
		if (n.matrix) n.matrix = n.matrix.map((v) => sig(v, 7));
		if (n.extras) { n.extras = r5(n.extras); if (!Object.keys(n.extras).length) delete n.extras; }
		if (n.scale && n.scale.every((v) => v === 1)) delete n.scale;
		if (n.translation && n.translation.every((v) => v === 0)) delete n.translation;
		if (n.rotation && n.rotation[3] === 1 && n.rotation.slice(0, 3).every((v) => v === 0)) delete n.rotation;
	}
	for (const a of j.accessors || []) { if (a.min) a.min = a.min.map((v) => outward(v, false)); if (a.max) a.max = a.max.map((v) => outward(v, true)); }
	for (const m of j.materials || []) {
		const pbr = m.pbrMetallicRoughness; if (pbr) for (const k of Object.keys(pbr)) if (typeof pbr[k] !== "object" || Array.isArray(pbr[k])) pbr[k] = r5(pbr[k]);
		if (m.emissiveFactor) m.emissiveFactor = r5(m.emissiveFactor);
		if (m.extensions) m.extensions = r5(m.extensions);
		if (m.extras) { m.extras = r5(m.extras); if (!Object.keys(m.extras).length) delete m.extras; }
	}
	for (const k of ["meshes", "scenes", "animations", "skins"]) for (const o of j[k] || []) if (o.extras) { o.extras = r5(o.extras); if (!Object.keys(o.extras).length) delete o.extras; }
	for (const m of j.meshes || []) if (m.weights) m.weights = r5(m.weights);
	return j;
}

export function compactGLB(inPath, outPath = inPath) {
	const b = fs.readFileSync(inPath);
	const jl = b.readUInt32LE(12);
	const j = compactJSON(JSON.parse(b.subarray(20, 20 + jl).toString("utf8")));
	let js = Buffer.from(JSON.stringify(j), "utf8");
	const pad = (4 - (js.length % 4)) % 4; js = Buffer.concat([js, Buffer.alloc(pad, 0x20)]);
	const rest = b.subarray(20 + jl);
	const head = Buffer.alloc(20); head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(20 + js.length + rest.length, 8); head.writeUInt32LE(js.length, 12); head.writeUInt32LE(0x4e4f534a, 16);
	fs.writeFileSync(outPath, Buffer.concat([head, js, rest]));
	return { jsonBefore: jl, jsonAfter: js.length, bytes: 20 + js.length + rest.length };
}

if (import.meta.url === `file://${process.argv[1]}`) console.log(JSON.stringify(compactGLB(process.argv[2], process.argv[3] || process.argv[2])));
