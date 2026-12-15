// Validate the body model (SPEC §25b) against QA's audit: at each audit sample time, every rat's body spheres
// (content/scene/animation.body.json, by its segment's clip + phase, at its runtime root) are tested against
// the real geometry (BVH of every solid non-rat mesh; objects only while resting) and against each other.
// Then QA's failing rat_prop / rat_rat rows are matched (same rat, same entity -- an object by id, anything
// else as "static" -- within +-2 s) to report recall per depth threshold, plus how many predicted contacts
// QA did not fail (allowlisted or below 10 mm there).
// Usage: node tools/web/body_validate.mjs --audit <dir with audit.json> [--step 2] [--out file.json]
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url); const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const opt = { step: 2, audit: null, out: null, mode: "runtime" };
for (let i = 2; i < process.argv.length; i += 2) opt[process.argv[i].replace(/^--/, "")] = isNaN(+process.argv[i + 1]) ? process.argv[i + 1] : +process.argv[i + 1];
const server = http.createServer((req, res) => { let f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname)); if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); } res.writeHead(200, { "content-type": { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".wasm": "application/wasm" }[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(res); });
await new Promise((r) => server.listen(0, r));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 320, height: 200 } });
page.on("pageerror", (e) => console.error("PAGEERROR", e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/kitchen.html?t=0&quality=low&nointro=1&dynres=0&post=0`, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 900000, polling: 500 });
const pred = await page.evaluate(async ({ step, mode, FLOOR }) => {
	const E = window.__engine, D = E.director, T = E.THREE;
	const BODY = await (await fetch("/content/scene/animation.body.json")).json();
	const ids = Object.keys(D.ratObjects), SEG = D.schedule.segments, OBJ = D.schedule.objects;
	const ratRoots = new Set(Object.values(D.ratObjects));
	const holderOf = new Map(); for (const k in D.objects) if (D.objects[k].holder) holderOf.set(D.objects[k].holder, k);
	const targets = [];
	const walk = (n, k) => {
		if (n.visible === false || ratRoots.has(n)) return;
		if (holderOf.has(n)) k = holderOf.get(n);
		// as QA's audit sees the scene: no instanced/batched meshes (the batched sources are what it tests), no
		// FX overlays (transparent, no depth write)
		if (n.isMesh && !n.isSkinnedMesh && !n.isInstancedMesh && !n.isBatchedMesh && n.geometry?.attributes?.position && !(n.material?.transparent && n.material?.depthWrite === false)) targets.push({ n, k });
		for (const c of n.children) walk(c, k);
	};
	walk(E.scene, null);
	for (const { n } of targets) { const g = n.geometry; if (!g.boundsTree && g.computeBoundsTree) g.computeBoundsTree(); if (!g.boundingBox) g.computeBoundingBox(); }
	const segAt = (id, t) => { const L = SEG[id]; let lo = 0, hi = L.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (L[m].t0 <= t) lo = m; else hi = m - 1; } return L[lo]; };
	const ivAt = (k, t) => { let iv = OBJ[k][0]; for (const x of OBJ[k]) if (x.t0 <= t) iv = x; return iv; };
	const frameOf = (clip, tau) => {
		const C = BODY.clips[clip];
		if (!C) return null;
		let u = C.loop ? ((tau % C.dur) + C.dur) % C.dur : Math.min(Math.max(tau, 0), C.dur);
		let best = C.frames[0], bd = Infinity;
		for (const f of C.frames) { const d = Math.abs(f[0] - u); if (d < bd) { bd = d; best = f; } }
		return best[1];
	};
	const tri = new T.Triangle(), va = new T.Vector3(), vb = new T.Vector3(), vc = new T.Vector3(), nrm = new T.Vector3(), dl = new T.Vector3();
	const out = [], c = new T.Vector3(), lc = new T.Vector3(), inv = new T.Matrix4(), hit = { point: new T.Vector3(), distance: 0, faceIndex: 0 }, bb = new T.Box3();
	const DUR = typeof D.duration === "function" ? D.duration() : D.duration || 720;
	for (let t = 0; t < DUR - 1e-6; t += step) {
		await window.__seek(t, 1);
		const rt = typeof D.recipeTime === "function" ? D.recipeTime() : (D.recipeTime ?? t);
		E.scene.updateMatrixWorld(true);
		const live = targets.filter(({ n, k }) => { if (!k) return true; const m = ivAt(k, rt).mode; return m === "at" || m === "in"; });
		for (const x of live) { x.wb = x.n.geometry.boundingBox.clone().applyMatrix4(x.n.matrixWorld); const sz = x.wb.getSize(c); x.small = Math.max(sz.x, sz.y, sz.z) < 0.5; }
		const W = {};
		for (const id of ids) {
			const s = segAt(id, rt), R = D.ratObjects[id];
			const tau = typeof s.tau === "function" ? s.tau(rt) : rt - s.t0;
			const sp = frameOf(s.clip, tau);
			if (!sp) continue;
			const sc = R.scale.x, list = [];
			// mode "plan": the compiled root (what the planner knows), else the runtime root (baked + resolved)
			let M = R.matrixWorld, rootY = R.position.y;
			if (mode === "plan") { const pp = D.planPoseAt(id, rt); M = new T.Matrix4().compose(pp.p, new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 1, 0), pp.yaw), new T.Vector3(sc, sc, sc)); rootY = pp.p.y; }
			for (let i = 0; i < sp.length; i += 5) { c.set(sp[i] / 1000, sp[i + 1] / 1000, sp[i + 2] / 1000).applyMatrix4(M); list.push([c.x, c.y, c.z, (sp[i + 3] / 1000) * sc, BODY.groups[sp[i + 4]]]); }
			W[id] = list; W[id].rootY = rootY;
			for (const x of live) {
				if (Math.abs(x.wb.min.x + x.wb.max.x - 2 * R.position.x) / 2 > 0.4 + (x.wb.max.x - x.wb.min.x) / 2) continue;
				let deep = 0, grp = null;
				for (const S of list) {
					bb.min.set(S[0] - S[3], S[1] - S[3], S[2] - S[3]); bb.max.set(S[0] + S[3], S[1] + S[3], S[2] + S[3]);
					if (!bb.intersectsBox(x.wb)) continue;
					inv.copy(x.n.matrixWorld).invert();
					lc.set(S[0], S[1], S[2]).applyMatrix4(inv);
					const bvh = x.n.geometry.boundsTree;
					if (!bvh) continue;
					bvh.closestPointToPoint(lc, hit);
					// signed: a centre (or skin point) inside the prop counts its whole depth
					const g = x.n.geometry, ia = g.index ? g.index.array : null, P = g.attributes.position, f = hit.faceIndex;
					const i0 = ia ? ia[f * 3] : f * 3, i1 = ia ? ia[f * 3 + 1] : f * 3 + 1, i2 = ia ? ia[f * 3 + 2] : f * 3 + 2;
					tri.set(va.fromBufferAttribute(P, i0), vb.fromBufferAttribute(P, i1), vc.fromBufferAttribute(P, i2)); tri.getNormal(nrm);
					// (only small props are closed solids: a room, a wall, a cabinet run is a shell)
					const inside = x.small && nrm.dot(dl.copy(lc).sub(hit.point)) < 0 && hit.distance < 0.05 / x.n.matrixWorld.getMaxScaleOnAxis();
					const hp = hit.point.applyMatrix4(x.n.matrixWorld);
					if (hp.y < W[id].rootY + FLOOR) { // the surface it stands on: only the body going through it counts
						if (/^(tail|hand|foot|forearm)/.test(S[4])) continue; // the runtime plants feet and keeps paws and tail on top (rig IK / clamps)
						const h = Math.hypot(hp.x - S[0], hp.z - S[2]);
						if (h < 0.004 + S[3] * 0.5) { const pen = hp.y - (S[1] - S[3]); if (pen > deep) { deep = pen; grp = S[4]; } }
						continue;
					}
					const d = hp.distanceTo(c.set(S[0], S[1], S[2])) * (inside ? -1 : 1);
					if (S[3] - d > deep) { deep = S[3] - d; grp = S[4]; }
				}
				if (deep > 0.002) out.push({ t, rat: id, ent: x.k ? "obj:" + x.k : "static", mesh: x.n.name, depth: +deep.toFixed(4), grp, clip: segAt(id, rt).clip });
			}
		}
		for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
			const A = W[ids[i]], B = W[ids[j]];
			if (!A || !B) continue;
			const pa = D.ratObjects[ids[i]].position, pb = D.ratObjects[ids[j]].position;
			if (pa.distanceTo(pb) > 0.45) continue;
			let deep = 0;
			for (const a of A) for (const b of B) { const dd = a[3] + b[3] - Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); if (dd > deep) deep = dd; }
			if (deep > 0.002) out.push({ t, rat: ids[i], ent: "rat:" + ids[j], depth: +deep.toFixed(4) });
		}
	}
	return out;
}, { ...opt, FLOOR: +(opt.floor ?? 0.006) });
await browser.close(); server.close();
if (opt.out) fs.writeFileSync(opt.out, JSON.stringify(pred));
// ---- match against the audit ----
const A = JSON.parse(fs.readFileSync(path.join(opt.audit, "audit.json"), "utf8"));
const rows = (A.episodes?.list || []).filter((e) => e.why && /^(rat_prop|rat_rat)$/.test(e.kind));
const entOf = (x) => (x.startsWith("obj:") ? x : x.startsWith("rat:") ? x : "static");
const res = {};
for (const th of [0.003, 0.006, 0.01, 0.015, 0.02, 0.03]) {
	const P = pred.filter((p) => p.depth >= th);
	let hitN = 0; const miss = [];
	for (const e of rows) {
		const ra = e.a.startsWith("rat:") ? e.a.slice(4) : e.b.slice(4), other = e.a.startsWith("rat:") && e.kind === "rat_prop" ? e.b : e.a === "rat:" + ra ? e.b : e.a;
		const ok = P.some((p) => p.t >= e.t0 - 2 && p.t <= e.t1 + 2 && ((p.rat === ra && entOf(p.ent) === entOf(other)) || (e.kind === "rat_rat" && ((p.rat === e.a.slice(4) && p.ent === e.b) || (p.rat === e.b.slice(4) && p.ent === e.a)))));
		if (ok) hitN++; else miss.push(`${e.kind} ${e.a} ${e.b} ${e.t0}-${e.t1} ${e.depth}`);
	}
	const keys = new Set(P.map((p) => `${p.rat}|${entOf(p.ent)}|${Math.round(p.t / 6)}`));
	res[th] = { recall: +(hitN / rows.length).toFixed(3), hit: hitN, rows: rows.length, predictedGroups: keys.size, missSample: miss.slice(0, 8) };
}
console.log(JSON.stringify(res, null, 1));
