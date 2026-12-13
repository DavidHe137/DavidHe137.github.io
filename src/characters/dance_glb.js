// Read named collision boxes and sockets from a prop glTF at runtime (SPEC §21: no hard-coded prop
// coordinates). Two inputs, same result: raw .glb bytes (node test, no three) or a loaded three.js
// object tree (live page). Boxes are world AABBs {name, min, max}; sockets are world points.

const local = (n) => {
	if (n.matrix) return n.matrix;
	const [tx, ty, tz] = n.translation || [0, 0, 0], [x, y, z, w] = n.rotation || [0, 0, 0, 1], [sx, sy, sz] = n.scale || [1, 1, 1];
	const xx = x * x, yy = y * y, zz = z * z, xy = x * y, xz = x * z, yz = y * z, wx = w * x, wy = w * y, wz = w * z;
	return [(1 - 2 * (yy + zz)) * sx, 2 * (xy + wz) * sx, 2 * (xz - wy) * sx, 0, 2 * (xy - wz) * sy, (1 - 2 * (xx + zz)) * sy, 2 * (yz + wx) * sy, 0, 2 * (xz + wy) * sz, 2 * (yz - wx) * sz, (1 - 2 * (xx + yy)) * sz, 0, tx, ty, tz, 1];
};
const mul = (a, b) => { const o = new Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; };
const xf = (m, p) => [m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]];
const I = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
const boxOf = (m, lo, hi) => {
	const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
	for (let k = 0; k < 8; k++) { const p = xf(m, [k & 1 ? hi[0] : lo[0], k & 2 ? hi[1] : lo[1], k & 4 ? hi[2] : lo[2]]); for (let a = 0; a < 3; a++) { min[a] = Math.min(min[a], p[a]); max[a] = Math.max(max[a], p[a]); } }
	return { min, max };
};
// accessor min/max of a normalized quantized POSITION are in integer units
const NORM = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };

export function propNodesFromGlb(bytes, { box = /^col_/, socket = /^socket_/ } = {}) {
	const u8 = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
	const dv = new DataView(u8.buffer, u8.byteOffset, u8.byteLength);
	const jl = dv.getUint32(12, true);
	const j = JSON.parse(new TextDecoder().decode(u8.subarray(20, 20 + jl)));
	const boxes = [], sockets = {};
	const walk = (ni, parent) => {
		const n = j.nodes[ni], m = mul(parent, local(n)), nm = n.name || "";
		if (n.mesh !== undefined && box.test(nm)) {
			const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
			for (const pr of j.meshes[n.mesh].primitives) {
				const a = j.accessors[pr.attributes.POSITION]; if (!a?.min) continue;
				const s = a.normalized ? 1 / (NORM[a.componentType] || 1) : 1;
				for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], a.min[k] * s); hi[k] = Math.max(hi[k], a.max[k] * s); }
			}
			if (lo[0] < Infinity) boxes.push({ name: nm, ...boxOf(m, lo, hi) });
		}
		if (socket.test(nm)) sockets[nm] = xf(m, [0, 0, 0]);
		for (const c of n.children || []) walk(c, m);
	};
	for (const r of j.scenes[j.scene || 0].nodes) walk(r, I);
	return { boxes, sockets };
}

// three.js object tree (duck-typed: no three import). Call after the object is placed in the scene.
export function propNodesFromObject(root, { box = /^col_/, socket = /^socket_/ } = {}) {
	const boxes = [], sockets = {};
	root.updateMatrixWorld?.(true);
	root.traverse((o) => {
		if (o.isMesh && box.test(o.name)) {
			const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox();
			const b = g.boundingBox;
			boxes.push({ name: o.name, ...boxOf(o.matrixWorld.elements, [b.min.x, b.min.y, b.min.z], [b.max.x, b.max.y, b.max.z]) });
		}
		if (socket.test(o.name)) sockets[o.name] = xf(o.matrixWorld.elements, [0, 0, 0]);
	});
	return { boxes, sockets };
}

// (the legacy box in dance_layout.js stays only as a fallback when no glb is loaded)
// the record player: its collision box (an obstacle) and the record centre (the "record" landmark)
export function recordPlayerFrom(nodes) {
	if (!nodes) return null;
	const b = nodes.boxes.find((x) => /record_player/.test(x.name));
	if (!b) return null;
	const c = nodes.sockets.socket_record_center;
	return { obstacle: { name: "col_record_player", min: b.min, max: b.max }, record: c || [(b.min[0] + b.max[0]) / 2, b.max[1], (b.min[2] + b.max[2]) / 2], stage: nodes.sockets.socket_rat_stage || null };
}
