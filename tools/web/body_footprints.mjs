// Body footprints (SPEC §25b): the rat's real skinned mesh, sampled per clip and phase, as covering spheres
// in the rat's root frame (x left/right, y up, z forward; scale 1). The planner reserves space with these
// (rat x rat, rat x prop) instead of a capsule, so what it predicts tracks QA's mesh audit.
// Each bone group's skinned vertices (whiskers dropped) are split along their longest axis into chunks no
// longer than ~2.4x their thickness; each chunk is one sphere (AABB centre, radius = farthest vertex).
// Output: content/scene/animation.body.json {v, unit: "mm", groups, clips: {name: {dur, loop, frames:
// [[t, [x,y,z,r, ...]], ...]}}} (frames at (k+0.5)/F of the clip, F = clamp(dur/0.2, 2, 12)).
// Usage: node tools/web/body_footprints.mjs [--out content/scene/animation.body.json] [--rat chef]
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url); const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const opt = { out: "content/scene/animation.body.json", rat: "chef" };
for (let i = 2; i < process.argv.length; i += 2) opt[process.argv[i].replace(/^--/, "")] = process.argv[i + 1];
const server = http.createServer((req, res) => { let f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname)); if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); } res.writeHead(200, { "content-type": { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".wasm": "application/wasm" }[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(res); });
await new Promise((r) => server.listen(0, r));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 320, height: 200 } });
page.on("pageerror", (e) => console.error("PAGEERROR", e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/kitchen.html?t=1&quality=low&nointro=1&dynres=0&post=0&body=0`, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 900000, polling: 500 });
const out = await page.evaluate(({ ratId, STEP, TOL, COVER, MING, MAXS, MAXF, SKIN }) => {
	const E = window.__engine, D = E.director, T = E.THREE;
	const R = D.ratObjects[ratId], rig = D.rigs[ratId];
	let mesh = null; R.traverse((x) => { if (x.isSkinnedMesh && !mesh) mesh = x; });
	const bones = mesh.skeleton.bones, g = mesh.geometry, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, N = g.attributes.position.count;
	// bone -> group: fingers into the hand, face bits into the head, toes into the foot, the tail in thirds
	const groupOf = (n) => {
		if (/whisker/i.test(n)) return null;
		let m;
		if ((m = n.match(/^(finger|thumb|hand|prop)\w*?([LR])$/))) return "hand" + m[2];
		if ((m = n.match(/^(foot|toe)\w*?([LR])$/))) return "foot" + m[2];
		if ((m = n.match(/^ear_\d+([LR])$/))) return "ear" + m[1];
		if (/^(head|nose|jaw|eye|brow|lid|cheek|lip|mouth|teeth|tongue)/.test(n)) return "head";
		if ((m = n.match(/^tail_(\d+)/))) return "tail" + Math.min(3, Math.ceil(+m[1] / 3.4));
		return n;
	};
	const vg = new Array(N);
	for (let i = 0; i < N; i++) {
		let bi = 0, bw = -1;
		for (let k = 0; k < 4; k++) { const w = sw.getComponent(i, k); if (w > bw) { bw = w; bi = si.getComponent(i, k); } }
		vg[i] = groupOf(bones[bi]?.name || "");
	}
	const groups = [...new Set(vg.filter(Boolean))].sort();
	// triangles with any whisker vertex are dropped (as QA does); the rest of the rat is closed
	const src = g.index.array, keepIdx = [], keepSet = new Set();
	for (let f = 0; f < src.length; f += 3) { if (vg[src[f]] == null || vg[src[f + 1]] == null || vg[src[f + 2]] == null) continue; keepIdx.push(src[f], src[f + 1], src[f + 2]); keepSet.add(src[f]); keepSet.add(src[f + 1]); keepSet.add(src[f + 2]); }
	const keepVerts = [...keepSet];
	const stat = { cover: 0, n: 0, pts: 0 };
	const gi = Object.fromEntries(groups.map((x, i) => [x, i]));
	// a neutral root: origin, no yaw, scale 1 (restored after)
	const saved = { p: R.position.clone(), q: R.quaternion.clone(), s: R.scale.clone() };
	R.position.set(0, 0, 0); R.quaternion.identity(); R.scale.set(1, 1, 1);
	const names = Object.keys(rig.meta).filter((x) => rig.has(x));
	const v = new T.Vector3(), inv = new T.Matrix4();
	const clips = {};
	for (const name of names) {
		rig.mixer.stopAllAction();
		rig.play(name, { fade: 0 });
		const a = rig.action(name);
		const dur = a.getClip().duration;
		const F = Math.max(2, Math.min(MAXF, Math.round(dur / 0.2)));
		const frames = [];
		for (let k = 0; k < F; k++) {
			const t = ((k + 0.5) / F) * dur;
			a.time = t; a.setEffectiveWeight(1); a.enabled = true;
			rig.poseOnly();
			R.updateMatrixWorld(true);
			inv.copy(R.matrixWorld).invert();
			// the posed surface (whisker triangles dropped) as a mesh with a BVH, in the root frame, mm
			const pos = new Float32Array(N * 3);
			for (let i = 0; i < N; i++) { mesh.getVertexPosition(i, v); v.applyMatrix4(mesh.matrixWorld).applyMatrix4(inv); pos[i * 3] = v.x * 1000; pos[i * 3 + 1] = v.y * 1000; pos[i * 3 + 2] = v.z * 1000; }
			const pg = new T.BufferGeometry();
			pg.setAttribute("position", new T.BufferAttribute(pos, 3));
			pg.setIndex(keepIdx);
			pg.computeBoundsTree();
			const bvh = pg.boundsTree;
			pg.computeBoundingBox();
			const ray = new T.Ray(), DIRS = [new T.Vector3(1, 0.013, 0.007).normalize(), new T.Vector3(0.011, 1, 0.017).normalize(), new T.Vector3(0.009, 0.014, -1).normalize()];
			const bb = pg.boundingBox, hit = { point: new T.Vector3(), distance: 0, faceIndex: 0 }, q = new T.Vector3(), nrm = new T.Vector3(), tri = new T.Triangle(), ia = pg.index.array;
			// interior grid points with their distance to the skin (= the largest sphere there inside the body)
			const cand = [];
			for (let x = bb.min.x + STEP / 2; x < bb.max.x; x += STEP) for (let y = bb.min.y + STEP / 2; y < bb.max.y; y += STEP) for (let z = bb.min.z + STEP / 2; z < bb.max.z; z += STEP) {
				q.set(x, y, z);
				// inside by ray parity (3 axes, majority): the nearest-face normal misreads near edges and corners
				let ins = 0;
				for (const dir of DIRS) { ray.origin.copy(q); ray.direction.copy(dir); if (bvh.raycast(ray, T.DoubleSide).length % 2 === 1) ins++; }
				if (ins < 2) continue;
				bvh.closestPointToPoint(q, hit);
				if (hit.distance < 1.5) continue;
				cand.push([x, y, z, hit.distance]);
			}
			// surface coverage targets: every kept vertex (whiskers out)
			const sv = []; for (const i of keepVerts) sv.push(i);
			const covered = new Uint8Array(N);
			const need = sv.length;
			let have = 0;
			cand.sort((a, b) => b[3] - a[3]);
			const sph = [];
			const gain = (c) => { let n = 0; const r = c[3] + TOL; for (const i of sv) { if (covered[i]) continue; const dx = pos[i * 3] - c[0], dy = pos[i * 3 + 1] - c[1], dz = pos[i * 3 + 2] - c[2]; if (dx * dx + dy * dy + dz * dz <= r * r) n++; } return n; };
			// greedy: the candidate covering most still-uncovered skin, among the biggest first (lazy re-evaluation)
			const heap = cand.map((c) => ({ c, g: Infinity }));
			while (have < need * COVER && heap.length && sph.length < MAXS * 5) {
				let bi = -1, bg = 0;
				for (let k = 0; k < heap.length; k++) { if (heap[k].g <= bg) continue; heap[k].g = gain(heap[k].c); if (heap[k].g > bg) { bg = heap[k].g; bi = k; } }
				if (bi < 0 || bg < MING) break;
				const c = heap[bi].c; heap.splice(bi, 1);
				const r = c[3] + TOL;
				for (const i of sv) { if (covered[i]) continue; const dx = pos[i * 3] - c[0], dy = pos[i * 3 + 1] - c[1], dz = pos[i * 3 + 2] - c[2]; if (dx * dx + dy * dy + dz * dz <= r * r) { covered[i] = 1; have++; } }
				// group: the bone group of the nearest covered vertex
				let gk = 0, gd = Infinity; for (const i of sv) { const dx = pos[i * 3] - c[0], dy = pos[i * 3 + 1] - c[1], dz = pos[i * 3 + 2] - c[2], d2 = dx * dx + dy * dy + dz * dz; if (d2 < gd) { gd = d2; gk = gi[vg[i]]; } }
				sph.push(Math.round(c[0]), Math.round(c[1]), Math.round(c[2]), Math.max(1, Math.round(c[3])), gk);
			}
			// what the spheres leave (thin ears, tail, fingers): skin points (r = 0), one per 6 mm cell
			const cells = new Map();
			for (const i of sv) { if (covered[i]) continue; const key = Math.floor(pos[i * 3] / SKIN) + "," + Math.floor(pos[i * 3 + 1] / SKIN) + "," + Math.floor(pos[i * 3 + 2] / SKIN); if (!cells.has(key)) cells.set(key, i); }
			for (const i of cells.values()) sph.push(Math.round(pos[i * 3]), Math.round(pos[i * 3 + 1]), Math.round(pos[i * 3 + 2]), 0, gi[vg[i]]);
			stat.pts += cells.size;
			pg.disposeBoundsTree?.(); pg.dispose();
			stat.cover += have / need; stat.n++;
			frames.push([+t.toFixed(3), sph]);
		}
		clips[name] = { dur: +dur.toFixed(3), loop: rig.meta[name]?.loop !== false, frames };
	}
	R.position.copy(saved.p); R.quaternion.copy(saved.q); R.scale.copy(saved.s); R.updateMatrixWorld(true);
	return { v: 2, kind: "inscribed", meanCover: +(stat.cover / stat.n).toFixed(3), meanSkinPts: +(stat.pts / stat.n).toFixed(1), unit: "mm", rat: ratId, groups, sphereFields: ["x", "y", "z", "r", "group"], clips };
}, { ratId: opt.rat, STEP: +(opt.step || 6), TOL: +(opt.tol || 2.5), COVER: +(opt.cover || 0.97), MING: +(opt.ming || 3), MAXS: +(opt.maxs || 150), MAXF: +(opt.maxf || 12), SKIN: +(opt.skin || 6) });
fs.writeFileSync(path.join(root, opt.out), JSON.stringify(out));
const nS = Object.values(out.clips).reduce((s, c) => s + c.frames.reduce((a, f) => a + f[1].length / 5, 0), 0), nF = Object.values(out.clips).reduce((s, c) => s + c.frames.length, 0);
console.log(`${Object.keys(out.clips).length} clips, ${nF} frames, ${(nS / nF).toFixed(1)} spheres/frame, ${out.groups.length} groups -> ${opt.out} (${(fs.statSync(path.join(root, opt.out)).size / 1024).toFixed(0)} KB)`);
await browser.close(); server.close();
