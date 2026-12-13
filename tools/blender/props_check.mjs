// Props sloppiness check (SPEC §23a: "nothing clipping, floating or sloppy").
//   node tools/blender/props_check.mjs [--props assets/models/props.glb] [--kitchen assets/build/env/kitchen.glb] [--json out.json]
// For every top-level prop_/stand_ node in props.glb (default-visible state only):
//   REST   ray-casts down onto the environment's kitchen.glb from the prop's footprint (centre + 4 inset corners)
//          and reports the gap between the prop's lowest point and the highest support under it: |gap| > 2 mm fails.
//   OVERLAP pairwise footprint overlap between static props whose height ranges intersect (> 3 mm each way fails).
//   COL     each col_* proxy's world AABB vs the visual AABB: must contain it within 6 mm and not exceed it by > 12 mm.
//   DYN     socket_rest_* (tool rests): the tool's rest pose must not hang past the counter or float.
// Exit code 1 when anything fails (so it can gate the pack step).
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { MeshoptDecoder } from "meshoptimizer";
import fs from "node:fs";

const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => (v.startsWith("--") ? a.concat([[v.slice(2), arr[i + 1]]]) : a), []));
const PROPS = args.props || "assets/models/props.glb";
const KITCHEN = args.kitchen || "assets/build/env/kitchen.glb";
const REST_TOL = 0.002, OVL_TOL = 0.003;
// props that legitimately do not rest on a kitchen.glb surface (hang, lean, dressing containers; egg carton: the fridge
// interior shelves are not in kitchen.glb yet, it sits on env socket_egg_carton)
const REST_SKIP = /^(prop_egg_carton|prop_towel|prop_rainwear|prop_fridge_dressing|prop_shelf_dressing|prop_tool_rests|prop_letterboard|stand_porters_group)$/;
const DEFAULT_STATE = /^state_(whole|empty|raw|closed|default)/;

await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder });

function mul(a, b) { const o = new Array(16).fill(0); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) o[j * 4 + i] += a[k * 4 + i] * b[j * 4 + k]; return o; }
function xf(m, p) { return [m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]]; }
const box = () => ({ min: [Infinity, Infinity, Infinity], max: [-Infinity, -Infinity, -Infinity] });
const grow = (b, p) => { for (let i = 0; i < 3; i++) { b.min[i] = Math.min(b.min[i], p[i]); b.max[i] = Math.max(b.max[i], p[i]); } };
const valid = (b) => b.min[0] <= b.max[0];

// world-space triangles of a node subtree (skipping hidden states / helpers / fx)
function walk(node, parentM, cb, hidden = false) {
	const m = mul(parentM, node.getMatrix());
	const nm = node.getName();
	if (/^state_/.test(nm) && !DEFAULT_STATE.test(nm)) hidden = true;
	if (/^(fx_|HELPER|col_|socket_)/.test(nm)) hidden = true;
	const mesh = node.getMesh();
	if (mesh && !hidden) for (const prim of mesh.listPrimitives()) {
		const mat = prim.getMaterial();
		if (mat && /^HELPER/.test(mat.getName())) continue;
		cb(prim, m, node);
	}
	for (const c of node.listChildren()) walk(c, m, cb, hidden);
}
const I = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
function worldOf(node) { const chain = []; for (let n = node; n; n = n.getParentNode()) chain.unshift(n); return chain.reduce((m, n) => mul(m, n.getMatrix()), I); }
function primTris(prim, m, out) {
	const pos = prim.getAttribute("POSITION"); const idx = prim.getIndices();
	const P = []; for (let i = 0; i < pos.getCount(); i++) P.push(xf(m, pos.getElement(i, [])));
	const n = idx ? idx.getCount() : pos.getCount();
	for (let i = 0; i < n; i += 3) { const a = idx ? idx.getScalar(i) : i, b = idx ? idx.getScalar(i + 1) : i + 1, c = idx ? idx.getScalar(i + 2) : i + 2; out.push(P[a], P[b], P[c]); }
	return P;
}

// ---- kitchen support surfaces: triangles bucketed on a 5 cm XZ grid for downward rays
const kdoc = await io.read(KITCHEN);
const kt = [];
for (const sc of kdoc.getRoot().listScenes()) for (const n of sc.listChildren()) walk(n, I, (prim, m) => primTris(prim, m, kt));
const G = 0.05, grid = new Map();
for (let i = 0; i < kt.length; i += 3) {
	const a = kt[i], b = kt[i + 1], c = kt[i + 2];
	const x0 = Math.floor(Math.min(a[0], b[0], c[0]) / G), x1 = Math.floor(Math.max(a[0], b[0], c[0]) / G);
	const z0 = Math.floor(Math.min(a[2], b[2], c[2]) / G), z1 = Math.floor(Math.max(a[2], b[2], c[2]) / G);
	if ((x1 - x0 + 1) * (z1 - z0 + 1) > 4000) continue;
	for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) { const k = x + "," + z; if (!grid.has(k)) grid.set(k, []); grid.get(k).push(i); }
}
// highest kitchen surface at (x, z) that lies below yTop (vertical ray)
function supportY(x, z, yTop, tris = kt, g = grid) {
	let best = -Infinity;
	for (const i of g.get(Math.floor(x / G) + "," + Math.floor(z / G)) || []) {
		const a = tris[i], b = tris[i + 1], c = tris[i + 2];
		const d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2]);
		if (Math.abs(d) < 1e-12) continue;
		const l1 = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d;
		const l2 = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d;
		const l3 = 1 - l1 - l2;
		if (l1 < -1e-6 || l2 < -1e-6 || l3 < -1e-6) continue;
		const y = l1 * a[1] + l2 * b[1] + l3 * c[1];
		if (y <= yTop && y > best) best = y;
	}
	return best;
}

if (args.probe) { for (const xz of args.probe.split(";")) { const [x, z] = xz.split(",").map(Number); console.log(`probe ${x},${z}: support y ${supportY(x, z, Number(args.ytop || 1.2)).toFixed(4)}`); } process.exit(0); }
// ---- props
const pdoc = await io.read(PROPS);
let top = pdoc.getRoot().listNodes().find((n) => n.getName() === "props");
const roots = [];
const collect = (n) => { for (const c of n.listChildren()) { const nm = c.getName(); if (/^stand_porters_group$/.test(nm)) collect(c); if (/^(prop_|stand_|dyn_)/.test(nm)) roots.push(c); } };
collect(top);
const info = [];
for (const r of roots) {
	const nm = r.getName();
	const b = box(); const tris = []; const lb = box();
	walk(r, worldOf(r.getParentNode()), (prim, m) => { for (const p of primTris(prim, m, tris)) grow(b, p); });
	for (const c of r.listChildren()) walk(c, I, (prim, m) => { for (const p of primTris(prim, m, [])) grow(lb, p); });
	// 1 cm XZ occupancy with per-cell height range, from triangles sampled every <= 5 mm
	const occ = new Map();
	for (let i = 0; i < tris.length; i += 3) {
		const A = tris[i], B = tris[i + 1], C = tris[i + 2];
		const e = Math.max(Math.hypot(A[0] - B[0], A[2] - B[2]), Math.hypot(B[0] - C[0], B[2] - C[2]), Math.hypot(A[0] - C[0], A[2] - C[2]));
		const n = Math.min(40, Math.max(1, Math.ceil(e / 0.005)));
		for (let u = 0; u <= n; u++) for (let v = 0; v <= n - u; v++) {
			const w = n - u - v, q = [0, 1, 2].map((k) => (A[k] * u + B[k] * v + C[k] * w) / n);
			const key = Math.floor(q[0] / 0.01) + "," + Math.floor(q[2] / 0.01);
			const o = occ.get(key); if (o) { o[0] = Math.min(o[0], q[1]); o[1] = Math.max(o[1], q[1]); } else occ.set(key, [q[1], q[1]]);
		}
	}
	const cols = [];
	const scan = (n) => { for (const c of n.listChildren()) { if (/^col_/.test(c.getName())) cols.push(c); scan(c); } };
	scan(r);
	info.push({ nm, b, lb, occ, cols, node: r, dyn: nm.startsWith("dyn_") });
}

const fails = [], warns = [];
const f3 = (v) => v.toFixed(3);
// REST
for (const p of info) {
	if (p.dyn || REST_SKIP.test(p.nm) || !valid(p.b)) continue;
	const { min, max } = p.b;
	const pts = [];  // contact cells: 1 cm cells whose lowest surface is within 3 mm of the prop's bottom
	for (const [k, o] of p.occ) if (o[0] < min[1] + 0.003) { const [cx, cz] = k.split(",").map(Number); pts.push([(cx + 0.5) * 0.01, (cz + 0.5) * 0.01]); }
	let sup = -Infinity;
	let at = null;
	for (const [x, z] of pts) { const y = supportY(x, z, min[1] + 0.03); if (y > sup) { sup = y; at = [x, z]; } }
	if (sup === -Infinity) { warns.push(`REST ${p.nm}: no kitchen surface under footprint (${f3(min[0])}..${f3(max[0])}, ${f3(min[2])}..${f3(max[2])})`); continue; }
	const gap = min[1] - sup;
	if (Math.abs(gap) > REST_TOL) fails.push(`REST ${p.nm}: bottom y ${f3(min[1])} vs support ${f3(sup)} -> ${gap > 0 ? "floats" : "sinks"} ${(Math.abs(gap) * 1000).toFixed(1)} mm${gap < 0 && at ? ` (highest support at ${at[0].toFixed(3)}, ${at[1].toFixed(3)})` : ""}`);
}
// OVERLAP (static props only; footprint AABB, ignoring props nested on others by design)
const NEST_OK = [["prop_sugar_jar", "prop_shelf_dressing"], ["prop_basil", "prop_shelf_dressing"]];
const stat = info.filter((p) => !p.dyn && valid(p.b) && !/^(prop_shelf_dressing|prop_fridge_dressing|prop_tool_rests|prop_rainwear|stand_porters_group)$/.test(p.nm));
for (let i = 0; i < stat.length; i++) for (let j = i + 1; j < stat.length; j++) {
	const a = stat[i].b, c = stat[j].b;
	const ox = Math.min(a.max[0], c.max[0]) - Math.max(a.min[0], c.min[0]);
	const oz = Math.min(a.max[2], c.max[2]) - Math.max(a.min[2], c.min[2]);
	const oy = Math.min(a.max[1], c.max[1]) - Math.max(a.min[1], c.min[1]);
	if (!(ox > OVL_TOL && oz > OVL_TOL && oy > OVL_TOL) || NEST_OK.some(([u, v]) => (u === stat[i].nm && v === stat[j].nm) || (v === stat[i].nm && u === stat[j].nm))) continue;
	// shells only (surfaces): a cell counts when both props have surface there within overlapping heights
	let hit = 0, ymax = 0;
	const [P, Q] = stat[i].occ.size < stat[j].occ.size ? [stat[i], stat[j]] : [stat[j], stat[i]];
	for (const [k, ya] of P.occ) { const yb = Q.occ.get(k); if (yb && Math.min(ya[1], yb[1]) - Math.max(ya[0], yb[0]) > OVL_TOL) { hit++; ymax = Math.max(ymax, Math.min(ya[1], yb[1])); } }
	if (hit >= 3) fails.push(`OVERLAP ${stat[i].nm} x ${stat[j].nm}: ${hit} cm² of shared surface cells (up to y ${ymax.toFixed(3)})`);
}
// COL
for (const p of info) {
	if (!valid(p.b)) continue;
	for (const c of p.cols) {
		if (c.getParentNode() !== p.node) continue;  // proxies of nested stands are checked on their own root
		const ex = c.getExtras() || {};
		const shape = ex.shape || c.getName().replace(/^col_/, "").replace(/[._]\d+$/, "");
		const d = ex.dims || [];
		// local AABB of the proxy: box (x,y,z); sphere (r); capsule/cylinder (r, h) along Y; hull is not allowed
		let ext;
		if (shape === "box" && d.length === 3) ext = d;
		else if (shape === "sphere" && d.length >= 1) ext = [2 * d[0], 2 * d[0], 2 * d[0]];
		else if (shape === "capsule" && d.length >= 2) ext = [2 * d[0], d[1] + 2 * d[0], 2 * d[0]];
		else if (shape === "cylinder" && d.length >= 2) ext = [2 * d[0], d[1], 2 * d[0]];
		else { fails.push(`COL ${p.nm}/${c.getName()}: shape "${shape}" with dims ${JSON.stringify(d)} has no checkable extent (use col_box)`); continue; }
		const m = c.getMatrix();
		const cb = box();
		for (const sx of [-0.5, 0.5]) for (const sy of [-0.5, 0.5]) for (const sz of [-0.5, 0.5]) grow(cb, xf(m, [sx * ext[0], sy * ext[1], sz * ext[2]]));
		let inside = 0, over = 0, ratio = 0, disjoint = false;
		for (let k = 0; k < 3; k++) {
			inside = Math.max(inside, cb.min[k] - p.lb.min[k], p.lb.max[k] - cb.max[k]);
			over = Math.max(over, p.lb.min[k] - cb.min[k], cb.max[k] - p.lb.max[k]);
			ratio = Math.max(ratio, (cb.max[k] - cb.min[k]) / Math.max(0.004, p.lb.max[k] - p.lb.min[k]));
			if (cb.max[k] < p.lb.min[k] || cb.min[k] > p.lb.max[k]) disjoint = true;
		}
		if (disjoint) fails.push(`COL ${p.nm}/${c.getName()}: does not overlap its visual`);
		else if (ratio > 1.5 && over > 0.006) fails.push(`COL ${p.nm}/${c.getName()}: ${ratio.toFixed(2)}x its visual extent`);
		else if (inside > 0.006) fails.push(`COL ${p.nm}/${c.getName()}: misses the visual by ${(inside * 1000).toFixed(0)} mm`);
		else if (over > 0.012) fails.push(`COL ${p.nm}/${c.getName()}: exceeds the visual by ${(over * 1000).toFixed(0)} mm`);
	}
	if (!p.cols.length && !REST_SKIP.test(p.nm)) warns.push(`COL ${p.nm}: no col_* proxy`);
}

// DYN rest poses: place dyn_<k> at socket_rest_<k> and test support + overlap with statics
const byName = Object.fromEntries(info.map((p) => [p.nm, p]));
for (const sock of pdoc.getRoot().listNodes().filter((n) => /^socket_rest_/.test(n.getName()))) {
	const k = sock.getName().slice("socket_rest_".length);
	const tool = byName["dyn_" + k];
	if (!tool) { warns.push(`DYN ${sock.getName()}: no dyn_${k}`); continue; }
	const M = worldOf(sock);
	const occ = new Map(); let ymin = Infinity;
	for (const c of tool.node.listChildren()) walk(c, M, (prim, m) => { for (const q of primTris(prim, m, [])) { ymin = Math.min(ymin, q[1]); const key = Math.floor(q[0] / 0.01) + "," + Math.floor(q[2] / 0.01); const o = occ.get(key); if (o) { o[0] = Math.min(o[0], q[1]); o[1] = Math.max(o[1], q[1]); } else occ.set(key, [q[1], q[1]]); } });
	let sup = -Infinity, missing = 0, cells = 0;
	for (const [key, o] of occ) if (o[0] < ymin + 0.004) { cells++; const [cx, cz] = key.split(",").map(Number); let y = supportY((cx + 0.5) * 0.01, (cz + 0.5) * 0.01, ymin + 0.03); for (const st of stat) { const o2 = st.occ.get(key); if (o2 && o2[1] <= ymin + 0.03) y = Math.max(y, o2[1]); } if (y === -Infinity || y < ymin - 0.05) missing++; sup = Math.max(sup, y); }
	if (missing) fails.push(`DYN ${k}: ${missing}/${cells} contact cells have no counter under them (hangs off an edge)`);
	const gap = ymin - sup;
	if (Math.abs(gap) > REST_TOL) fails.push(`DYN ${k}: rest pose ${gap > 0 ? "floats" : "sinks"} ${(Math.abs(gap) * 1000).toFixed(1)} mm`);
	for (const st of stat) { let hit = 0; for (const [key, ya] of occ) { const yb = st.occ.get(key); if (yb && Math.min(ya[1], yb[1]) - Math.max(ya[0], yb[0]) > OVL_TOL) hit++; } if (hit >= 2) fails.push(`DYN ${k}: rest pose overlaps ${st.nm} (${hit} cells)`); }
}
for (const w of warns) console.log("warn ", w);
for (const f of fails) console.log("FAIL ", f);
console.log(`props_check: ${info.length} roots, ${fails.length} fail, ${warns.length} warn`);
if (args.json) fs.writeFileSync(args.json, JSON.stringify({ fails, warns, aabb: Object.fromEntries(info.map((p) => [p.nm, p.b])) }, null, 1));
process.exit(fails.length ? 1 : 0);
