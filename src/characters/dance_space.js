// Space helpers for the choreography engine: support surfaces, obstacle clearance, grid A* with
// string pulling, and polyline sampling. Pure functions, metres, world XZ (y = surface top).

const bandOf = (s) => (/sill/.test(s.id) ? "sill" : /shelf/.test(s.id) ? "shelf" : "counter");

export function createSpace(surfaces, obstacles) {
	const S = surfaces.map((s) => ({ ...s, band: s.band || bandOf(s) }));
	// obstacles with a height range (director {name,min,max}) block every surface whose top they rise
	// above; legacy ones use a band name ("counter" | "sill" | "shelf")
	const O = obstacles.map((o) => ({ ...o, band: o.y ? null : o.band || o.surface || "counter" }));
	const blocks = (o, s) => (o.y ? o.y[0] <= s.top + 0.03 && o.y[1] >= s.top + 0.006 : o.band === s.band);

	function inBox(b, x, z) { return x >= b.x[0] && x <= b.x[1] && z >= b.z[0] && z <= b.z[1]; }
	/** distance from (x,z) to the outside of box b (positive inside) */
	function insideDist(b, x, z) { return Math.min(x - b.x[0], b.x[1] - x, z - b.z[0], b.z[1] - z); }
	function boxDist(b, x, z) {
		const dx = Math.max(b.x[0] - x, 0, x - b.x[1]), dz = Math.max(b.z[0] - z, 0, z - b.z[1]);
		if (dx === 0 && dz === 0) return -insideDist(b, x, z);
		return Math.hypot(dx, dz);
	}
	function obstacleDist(o, x, z) { return o.kind === "circle" ? Math.hypot(x - o.c[0], z - o.c[1]) - o.r : boxDist(o, x, z); }

	/** The support surface under (x,z) whose top is nearest yHint (null if none). */
	function surfaceAt(x, z, yHint = 0.92) {
		let best = null, bd = 1e9;
		for (const s of S) {
			if (!inBox(s, x, z)) continue;
			if ((s.holes || []).some((h) => inBox(h, x, z))) continue;
			const d = Math.abs(s.top - yHint);
			if (d < bd) { bd = d; best = s; }
		}
		return best;
	}
	const byId = (id) => S.find((s) => s.id === id);

	/** Distance to the edge of the support (positive = inside), honouring holes. */
	function edgeDist(s, x, z) {
		let d = insideDist(s, x, z);
		for (const h of s.holes || []) d = Math.min(d, boxDist(h, x, z));
		return d;
	}
	/** Clearance from props on this surface's band (perch stands are ignored by their own perchers). */
	function propDist(s, x, z) {
		let d = 1e9;
		for (const o of O) {
			if (!blocks(o, s)) continue;
			if (o.perchOnly && o.perchOnly === s.id) continue;
			if (s.kind === "perch" && o.perchOnly && inBox(byId(o.perchOnly) || { x: [0, 0], z: [0, 0] }, x, z)) continue;
			d = Math.min(d, obstacleDist(o, x, z));
		}
		return d;
	}
	/** Overall clearance on surface s at (x,z): min(edge, props). */
	function clearance(s, x, z) { return Math.min(edgeDist(s, x, z), propDist(s, x, z)); }

	/** Push (x,z) to the nearest point with clearance ≥ r on surface s (small local search). */
	function settle(s, x, z, r, avoid = []) {
		const ok = (px, pz) => clearance(s, px, pz) >= r && avoid.every(([ax, az, ar]) => Math.hypot(px - ax, pz - az) >= ar);
		if (ok(x, z)) return [x, z];
		for (let ring = 1; ring <= 40; ring++) {
			const rad = ring * 0.006;
			let best = null, bd = 1e9;
			const n = 12 + ring * 2;
			for (let k = 0; k < n; k++) {
				const a = (k / n) * Math.PI * 2, px = x + Math.cos(a) * rad, pz = z + Math.sin(a) * rad;
				if (!inBox(s, px, pz) || !ok(px, pz)) continue;
				const sc = clearance(s, px, pz);
				if (-sc < bd) { bd = -sc; best = [px, pz]; }
			}
			if (best) return best;
		}
		return [x, z];
	}

	// ---- grid A* on one floor surface ----
	const grids = new Map();
	const bases = new Map();
	function baseGrid(s, h) {
		if (bases.has(s.id)) return bases.get(s.id);
		const nx = Math.ceil((s.x[1] - s.x[0]) / h) + 1, nz = Math.ceil((s.z[1] - s.z[0]) / h) + 1;
		const clr = new Float32Array(nx * nz);
		for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) clr[j * nx + i] = clearance(s, s.x[0] + i * h, s.z[0] + j * h);
		const g = { nx, nz, clr };
		bases.set(s.id, g);
		return g;
	}
	function grid(s, r, h = 0.01, avoid = null) {
		const key = s.id + ":" + r.toFixed(3);
		if (!avoid && grids.has(key)) return grids.get(key);
		const B = baseGrid(s, h), { nx, nz } = B;
		const free = new Uint8Array(nx * nz), clr = Float32Array.from(B.clr);
		if (avoid) for (const [ax, az, ar] of avoid) {
			// only touch cells within reach of this circle
			const i0 = Math.max(0, Math.floor((ax - ar - 0.05 - s.x[0]) / h)), i1 = Math.min(nx - 1, Math.ceil((ax + ar + 0.05 - s.x[0]) / h));
			const j0 = Math.max(0, Math.floor((az - ar - 0.05 - s.z[0]) / h)), j1 = Math.min(nz - 1, Math.ceil((az + ar + 0.05 - s.z[0]) / h));
			for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const k = j * nx + i; const c = Math.hypot(s.x[0] + i * h - ax, s.z[0] + j * h - az) - ar + r; if (c < clr[k]) clr[k] = c; }
		}
		for (let k = 0; k < nx * nz; k++) free[k] = clr[k] >= r ? 1 : 0;
		const g = { s, r, h, nx, nz, free, clr };
		if (!avoid) grids.set(key, g);
		return g;
	}
	function lineFree(s, r, a, b, avoid = null) {
		const L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(L / 0.005));
		for (let k = 0; k <= n; k++) {
			const f = k / n, px = a[0] + (b[0] - a[0]) * f, pz = a[1] + (b[1] - a[1]) * f;
			if (clearance(s, px, pz) < r - 1e-4) return false;
			if (avoid) for (const [ax, az, ar] of avoid) if (Math.hypot(px - ax, pz - az) < ar - 1e-4) return false;
		}
		return true;
	}
	/** Shortest obstacle-free polyline from a to b on surface s for a rat of radius r ([[x,z],…]). */
	function findPath(s, a, b, r, avoid = null) {
		if (lineFree(s, r, a, b, avoid)) return [a.slice(), b.slice()];
		const g = grid(s, r, 0.01, avoid);
		const { h, nx, nz, free, clr } = g;
		const cell = (p) => [Math.max(0, Math.min(nx - 1, Math.round((p[0] - s.x[0]) / h))), Math.max(0, Math.min(nz - 1, Math.round((p[1] - s.z[0]) / h)))];
		const nearestFree = ([i, j]) => {
			if (free[j * nx + i]) return [i, j];
			for (let R = 1; R < 30; R++) for (let dj = -R; dj <= R; dj++) for (let di = -R; di <= R; di++) {
				const ii = i + di, jj = j + dj;
				if (ii >= 0 && jj >= 0 && ii < nx && jj < nz && free[jj * nx + ii]) return [ii, jj];
			}
			return [i, j];
		};
		const [si, sj] = nearestFree(cell(a)), [ti, tj] = nearestFree(cell(b));
		const N = nx * nz, gS = new Float32Array(N).fill(Infinity), came = new Int32Array(N).fill(-1), closed = new Uint8Array(N);
		const heap = []; // binary heap of [f, idx]
		const push = (f, i) => { heap.push([f, i]); let k = heap.length - 1; while (k > 0) { const p = (k - 1) >> 1; if (heap[p][0] <= heap[k][0]) break; [heap[p], heap[k]] = [heap[k], heap[p]]; k = p; } };
		const pop = () => { const top = heap[0], last = heap.pop(); if (heap.length) { heap[0] = last; let k = 0; for (;;) { const l = 2 * k + 1, rr = l + 1; let m = k; if (l < heap.length && heap[l][0] < heap[m][0]) m = l; if (rr < heap.length && heap[rr][0] < heap[m][0]) m = rr; if (m === k) break; [heap[m], heap[k]] = [heap[k], heap[m]]; k = m; } } return top; };
		const start = sj * nx + si, goal = tj * nx + ti;
		gS[start] = 0; push(0, start);
		const D = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, Math.SQRT2], [1, -1, Math.SQRT2], [-1, 1, Math.SQRT2], [-1, -1, Math.SQRT2]];
		while (heap.length) {
			const [, cur] = pop();
			if (closed[cur]) continue;
			closed[cur] = 1;
			if (cur === goal) break;
			const ci = cur % nx, cj = (cur / nx) | 0;
			for (const [di, dj, w] of D) {
				const ii = ci + di, jj = cj + dj;
				if (ii < 0 || jj < 0 || ii >= nx || jj >= nz) continue;
				const ni = jj * nx + ii;
				if (!free[ni] || closed[ni]) continue;
				const cost = gS[cur] + w * (1 + 0.6 * Math.max(0, 1 - (clr[ni] - r) / 0.03)); // prefer wider berths
				if (cost < gS[ni]) { gS[ni] = cost; came[ni] = cur; push(cost + Math.hypot(ii - ti, jj - tj), ni); }
			}
		}
		if (came[goal] < 0 && goal !== start) return null;
		const cells = [];
		for (let k = goal; k >= 0; k = came[k]) { cells.push([s.x[0] + (k % nx) * h, s.z[0] + ((k / nx) | 0) * h]); if (k === start) break; }
		cells.reverse();
		cells[0] = a.slice(); cells[cells.length - 1] = b.slice();
		// string pulling
		const out = [cells[0]];
		let i = 0;
		while (i < cells.length - 1) {
			let j = cells.length - 1;
			while (j > i + 1 && !lineFree(s, r, cells[i], cells[j], avoid)) j--;
			out.push(cells[j]);
			i = j;
		}
		return out;
	}

	return { surfaces: S, obstacles: O, surfaceAt, byId, clearance, edgeDist, propDist, settle, findPath, lineFree };
}

// ---- polylines ----
export function polyline(pts) {
	const cum = [0];
	for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
	return { pts, cum, length: cum[cum.length - 1] };
}
/** Point and heading (yaw, 0 = +Z) at arc length s along a polyline. */
export function along(pl, s) {
	const { pts, cum } = pl;
	if (pts.length === 1) return [pts[0][0], pts[0][1], 0];
	s = Math.max(0, Math.min(pl.length, s));
	let i = 1;
	while (i < cum.length - 1 && cum[i] < s) i++;
	const a = pts[i - 1], b = pts[i], seg = cum[i] - cum[i - 1] || 1e-9, f = (s - cum[i - 1]) / seg;
	return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, Math.atan2(b[0] - a[0], b[1] - a[1])];
}
/** Round the corners of a polyline with short quadratic fillets (keeps endpoints). */
export function rounded(pts, rad = 0.04, steps = 5) {
	if (pts.length < 3) return pts;
	const out = [pts[0]];
	for (let i = 1; i < pts.length - 1; i++) {
		const p = pts[i - 1], q = pts[i], n = pts[i + 1];
		const l1 = Math.hypot(q[0] - p[0], q[1] - p[1]), l2 = Math.hypot(n[0] - q[0], n[1] - q[1]);
		const r1 = Math.min(rad, l1 * 0.45), r2 = Math.min(rad, l2 * 0.45);
		const A = [q[0] + (p[0] - q[0]) * (r1 / l1), q[1] + (p[1] - q[1]) * (r1 / l1)], B = [q[0] + (n[0] - q[0]) * (r2 / l2), q[1] + (n[1] - q[1]) * (r2 / l2)];
		for (let k = 0; k <= steps; k++) { const t = k / steps, u = 1 - t; out.push([u * u * A[0] + 2 * u * t * q[0] + t * t * B[0], u * u * A[1] + 2 * u * t * q[1] + t * t * B[1]]); }
	}
	out.push(pts[pts.length - 1]);
	return out;
}
