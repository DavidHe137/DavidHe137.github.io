// Per-area render cost breakdown. Usage:
//   node tools/profile_areas.mjs "/index.html?t=30&quality=low" [out.json]
// Loads the page, waits for window.__ready, then for each top-level object in scene + skyScene measures
// draw calls / triangles (renderer.info) and the frame-time saved by hiding it (wall time of post.render()
// forced to finish with a 1px readPixels; SwiftShader here, so absolute ms are CPU-raster, ratios matter).
// Also times post-processing (post.render vs a plain renderer.render) and lists asset download sizes.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const [, , urlPath = "/index.html?t=30&quality=low", out = ".shots/profile.json"] = process.argv;
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary", ".wasm": "application/wasm", ".svg": "image/svg+xml" };
const sizes = {};
const server = http.createServer((req, res) => {
	const p = decodeURIComponent(new URL(req.url, "http://x").pathname);
	let f = path.join(root, p);
	if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, "index.html");
	if (!f.startsWith(root) || !fs.existsSync(f)) { res.writeHead(404); return res.end("404"); }
	sizes[p] = fs.statSync(f).size;
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 });
const t0 = Date.now();
await page.goto(`http://127.0.0.1:${server.address().port}${urlPath}`, { waitUntil: "load", timeout: 600000 });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 600000, polling: 500 });
const loadMs = Date.now() - t0;

const result = await page.evaluate(async () => {
	const e = window.__engine, { renderer, scene, skyScene, post, camera } = e;
	const gl = renderer.getContext(), px = new Uint8Array(4);
	const N = 5;
	const time = (fn) => { const a = []; for (let i = 0; i < N; i++) { const s = performance.now(); fn(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); a.push(performance.now() - s); } a.sort((x, y) => x - y); return a[N >> 1]; };
	const full = () => post.render();
	const measure = () => { renderer.info.reset(); const ms = time(full); renderer.info.reset(); post.render(); return { ms, calls: renderer.info.render.calls, tris: renderer.info.render.triangles }; };
	const count = (o) => { let meshes = 0, tris = 0, mats = new Set(); o.traverse((c) => { if (c.isMesh || c.isPoints || c.isLine) { meshes++; const g = c.geometry; const n = g.index ? g.index.count : g.attributes.position?.count || 0; tris += (n / 3) * (c.isInstancedMesh ? c.count : 1); [].concat(c.material).forEach((m) => mats.add(m)); } }); return { meshes, tris: Math.round(tris), materials: mats.size }; };
	// stop the page's own loop from interfering: freeze rAF
	window.requestAnimationFrame = () => 0;
	await new Promise((r) => setTimeout(r, 500));
	const base = measure();
	const areas = [];
	const groups = [...scene.children.map((o) => ["scene", o]), ...(skyScene ? skyScene.children.map((o) => ["sky", o]) : [])];
	for (const [where, o] of groups) {
		if (!o.visible) continue;
		const c = count(o);
		if (!c.meshes) continue;
		o.visible = false;
		const m = measure();
		o.visible = true;
		areas.push({ where, name: o.name || o.type, children: o.children.length, ...c, savedMs: +(base.ms - m.ms).toFixed(1), savedCalls: base.calls - m.calls, savedTris: base.tris - m.tris });
	}
	// subdivide the heaviest groups one level
	const sub = [];
	for (const a of [...areas].sort((x, y) => y.savedMs - x.savedMs).slice(0, 4)) {
		const o = groups.find(([, g]) => (g.name || g.type) === a.name)?.[1];
		if (!o || o.children.length < 2) continue;
		const kids = o.children.map((k) => ({ k, c: count(k) })).filter((x) => x.c.meshes).sort((x, y) => y.c.tris - x.c.tris).slice(0, 12);
		for (const { k, c } of kids) { k.visible = false; const m = measure(); k.visible = true; sub.push({ parent: a.name, name: k.name || k.type, ...c, savedMs: +(base.ms - m.ms).toFixed(1), savedCalls: base.calls - m.calls }); }
	}
	// post-processing cost
	const plain = time(() => renderer.render(scene, camera));
	return { base, plainSceneMs: +plain.toFixed(1), postMs: +(base.ms - plain).toFixed(1), areas, sub, stats: window.__stats };
});
result.loadMs = loadMs;
result.downloads = Object.entries(sizes).sort((a, b) => b[1] - a[1]).slice(0, 25).map(([p, s]) => [p, +(s / 1e6).toFixed(2)]);
result.downloadTotalMB = +(Object.values(sizes).reduce((a, b) => a + b, 0) / 1e6).toFixed(1);
fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
fs.writeFileSync(out, JSON.stringify(result, null, 1));
console.log(JSON.stringify(result, null, 1));
await browser.close();
server.close();
