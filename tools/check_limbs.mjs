// Limb checker: samples every rat through the cycle and measures (1) skin edges that stretch, (2) tails that
// fold and (3) rats at rest that move: feet planted, body sliding, legs dragged along.
// The rat is skinned in the page, so this sees what the viewer sees: a triangle that joins two limbs shows up as an
// edge many times its rest length. Run it after a change to rat.glb, the clips or rig.js. About 3 minutes on an idle machine.
//
// Usage: node tools/check_limbs.mjs [--step 12] [--stretch 1.5] [--mm 20] [--fold 120] [--drift 4] [--out <report.json>]
// Exit code 1 when an edge grows by more than --mm millimetres AND more than --stretch times its rest length,
// or when the rats at rest slide more than --drift metres in all over the cycle.
// Folded tails are reported, not failed: a tail between a rat and a wall may turn sharply.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { step: 12, stretch: 1.5, mm: 20, fold: 120, drift: 4, out: "" };
for (let a = process.argv.slice(2), i = 0; i < a.length; i += 2) { const k = a[i].replace(/^--/, ""); opt[k] = k === "out" ? a[i + 1] : Number(a[i + 1]); }
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".wasm": "application/wasm" };
const server = http.createServer((req, res) => {
	const f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname));
	if (!f.startsWith(root + path.sep) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
let bad = 0;
try {
	const page = await browser.newPage({ viewport: { width: 320, height: 200 } });
	await page.goto(`http://127.0.0.1:${server.address().port}/kitchen.html?t=0&batch=0&still=1&quality=low&nointro=1&dynres=0&post=0`, { waitUntil: "load" });
	await page.waitForFunction(() => window.__ready === true, null, { timeout: 300000, polling: 250 });
	if (!(await page.evaluate(() => window.__engine.director.bake.active))) console.error("note: the bake is stale for this plan; the page plans live, which is many times slower. Bake first.");
	page.on("console", (m) => { if (m.text().startsWith("[limbs]")) console.error(m.text()); });
	const r = await page.evaluate(async (opt) => {
		const e = window.__engine, d = e.director, V = e.THREE.Vector3, a = new V(), b = new V(), skins = {}, tails = {}, folds = {};
		window.requestAnimationFrame = () => 0;
		const rats = Object.entries(d.ratObjects).map(([id, o]) => {
			let m; const tail = [];
			o.traverse((n) => { if (n.isSkinnedMesh && (!m || n.geometry.attributes.position.count > m.geometry.attributes.position.count)) m = n; if (/^tail_\d+$/.test(n.name)) tail.push(n); });
			const g = m.geometry, I = g.index, P = g.attributes.position, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, E = new Map();
			const bone = (i) => { let k = 0; for (let j = 1; j < 4; j++) if (sw.getComponent(i, j) > sw.getComponent(i, k)) k = j; return m.skeleton.bones[si.getComponent(i, k)].name; };
			for (let k = 0; k < I.count; k += 3) for (const [x, y] of [[0, 1], [1, 2], [2, 0]]) {
				const i = I.getX(k + x), j = I.getX(k + y), key = Math.min(i, j) * 65536 + Math.max(i, j);
				if (!E.has(key)) { a.fromBufferAttribute(P, i); b.fromBufferAttribute(P, j); E.set(key, [i, j, a.distanceTo(b), [bone(i), bone(j)].sort().join(" ~ ")]); }
			}
			return { id, o, m, tail, E: [...E.values()], S: Array.from({ length: P.count }, () => new V()) };
		});
		let n = 0;
		const dt = 0.1, last = {}, slides = [], open = {}, segAt = (id, t) => d.schedule.segments[id].find((g) => t >= g.t0 && t < g.t1), still = (g) => g && g.kind !== "walk" && g.kind !== "hop";
		const rest = (t) => { for (const { id, o } of rats) {
			const p = last[id], q = o.position, g = segAt(id, t); last[id] = q.clone();
			const v = p ? Math.hypot(q.x - p.x, q.z - p.z) / dt : 0;
			if (v < 0.02 || !still(g) || segAt(id, t - dt) !== g) { if (open[id] && t - open[id].t1 > 0.35) open[id] = null; continue; }
			const e = (open[id] ||= (slides.push({ rat: id, t0: +(t - dt).toFixed(1), clip: g.clip, src: g.src, m: 0 }), slides[slides.length - 1])); e.t1 = +t.toFixed(1); e.m += v * dt;
		} };
		d.setTime(0);
		for (let f = 1, t; (t = f * dt) < d.duration - dt; f++) {
			d.update(dt); rest(t);
			if (f % Math.round(opt.step / dt)) continue;
			if (n % 320 === 0) console.log(`[limbs] ${t.toFixed(0)} / ${d.duration.toFixed(0)} s`);
			for (const R of rats) {
				if (!R.m.visible) continue; // out of the camera's view: not drawn, not posed
				R.o.updateMatrixWorld(true); R.m.skeleton.update(); n++;
				const P = R.m.geometry.attributes.position;
				for (let i = 0; i < P.count; i++) R.m.applyBoneTransform(i, R.S[i].fromBufferAttribute(P, i));
				for (const [i, j, rest, key] of R.E) {
					const u = R.S[i].distanceTo(R.S[j]), mm = (u - rest) * 1000;
					if (mm < 4 || u / rest < opt.stretch) continue;
					const x = (skins[key] ||= { bones: key, edges: new Set(), mm: 0 });
					x.edges.add(i * 65536 + j);
					if (mm > x.mm) Object.assign(x, { mm: +mm.toFixed(1), ratio: +(u / rest).toFixed(1), rat: R.id, t: +t.toFixed(2) });
				}
				const Q = R.tail.map((x) => x.getWorldPosition(new V()));
				let deg = 0;
				for (let i = 1; i < Q.length - 1; i++) deg = Math.max(deg, a.subVectors(Q[i], Q[i - 1]).angleTo(b.subVectors(Q[i + 1], Q[i])) * 57.2958);
				const T = (tails[R.id] ||= { max: 0, sum: 0, n: 0 }); T.max = Math.max(T.max, deg); T.sum += deg; T.n++;
				if (deg > opt.fold) (folds[R.id] ||= []).push([+t.toFixed(1), Math.round(deg)]);
			}
		}
		return { samples: n, slides: slides.sort((p, q) => q.m - p.m), skins: Object.values(skins).map((x) => ({ ...x, edges: x.edges.size })).sort((p, q) => q.mm - p.mm), folds, tails: Object.fromEntries(Object.entries(tails).map(([k, v]) => [k, { worst: Math.round(v.max), mean: Math.round(v.sum / v.n) }])) };
	}, opt);
	const fails = r.skins.filter((x) => x.mm > opt.mm); bad = fails.length;
	console.log(`${r.samples} poses; ${r.skins.length} joints with stretched skin, ${bad} beyond ${opt.mm} mm`);
	for (const x of r.skins.slice(0, 15)) console.log(`  ${x.mm > opt.mm ? "FAIL" : "ok  "} ${x.bones}: +${x.mm} mm (x${x.ratio}), ${x.edges} edges, worst ${x.rat} at ${x.t} s`);
	console.log(`tails folded past ${opt.fold} degrees: ${Object.values(r.folds).reduce((s, x) => s + x.length, 0)} of ${r.samples}`);
	for (const [id, x] of Object.entries(r.folds)) console.log(`  ${id}: ${x.map(([t, k]) => `${t} s (${k})`).join(", ")}`);
	const drift = r.slides.reduce((q, x) => q + x.m, 0);
	console.log(`rats at rest slide ${drift.toFixed(2)} m in all, ${r.slides.filter((x) => x.m > 0.02).length} times by more than 2 cm ${drift > opt.drift ? "FAIL" : "ok"}`);
	for (const x of r.slides.slice(0, 12)) console.log(`  ${x.rat} ${x.t0}-${x.t1} s ${(x.m * 100).toFixed(1)} cm (${x.clip}, ${x.src})`);
	if (drift > opt.drift) bad++;
	if (opt.out) fs.writeFileSync(path.resolve(root, opt.out), JSON.stringify(r, null, 1) + "\n");
} finally { await browser.close(); server.close(); }
process.exit(bad ? 1 : 0);
