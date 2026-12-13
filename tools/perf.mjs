// Performance harness. Measures fps / frame time / draw calls / triangles per quality tier and bookmark.
//   node tools/perf.mjs [--gpu 1] [--secs 8] [--w 1600 --h 1000] [--cams default,wide,chef] [--tiers high,medium,low]
//                       [--probe 1] [--q "t=30&rats=25"] [--out .shots/perf.json]
// --gpu 1   real GPU (headful Chromium, vsync and the frame-rate limit off). This is the only mode whose fps
//           means anything. On macOS it uses Metal through ANGLE; on Linux/Windows, the default ANGLE backend.
// default   SwiftShader (software). fps here is meaningless, but calls/tris are exact, so use it for budgets.
// --probe 1 also hooks one frame and reports a per-pass breakdown (sky / main / shadow / glass / post) and a
//           per-group breakdown (rats, kitchen, props, posters...) of meshes, calls and triangles.
// --eval f  evaluate the JS expression in file f in the page after ready and print the result (ad-hoc probes).
// --q       extra query string appended to every page (e.g. "t=30" freezes the clock: deterministic numbers).
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { gpu: 0, secs: 8, w: 1600, h: 1000, cams: "default,wide,chef", tiers: "high,medium,low", probe: 0, q: "", out: ".shots/perf.json", timeout: 900000 };
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i += 2) { const k = a[i].replace(/^--/, ""); opt[k] = isNaN(Number(a[i + 1])) || a[i + 1] === "" ? a[i + 1] : Number(a[i + 1]); }
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary", ".ktx2": "image/ktx2", ".wasm": "application/wasm", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".hdr": "application/octet-stream", ".exr": "application/octet-stream", ".mp3": "audio/mpeg", ".ogg": "audio/ogg" };
const server = http.createServer((req, res) => {
	let f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname));
	if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, "index.html");
	if (!f.startsWith(root) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const base = `http://127.0.0.1:${server.address().port}`;
const gpuArgs = ["--ignore-gpu-blocklist", "--enable-gpu-rasterization", "--disable-frame-rate-limit", "--disable-gpu-vsync", "--enable-zero-copy"];
if (process.platform === "darwin") gpuArgs.push("--use-angle=metal");
const args = opt.gpu ? gpuArgs : ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"];
const browser = await chromium.launch({ headless: !opt.gpu, args });

// In-page probe: wraps renderer.render and shadowMap.render for exactly one post.render() call.
const PROBE = () => new Promise((resolve) => {
	const E = window.__engine, R = E.renderer, info = R.info.render;
	const passes = [];
	const snap = () => [info.calls, info.triangles];
	const sm = R.shadowMap, smRender = sm.render, rRender = R.render;
	let shadow = [0, 0];
	sm.render = function (...args) { const s = snap(); smRender.apply(this, args); shadow[0] += info.calls - s[0]; shadow[1] += info.triangles - s[1]; };
	R.render = function (scene, cam) {
		const s = snap(), sh = [...shadow];
		rRender.call(this, scene, cam);
		const sc = shadow[0] - sh[0], st = shadow[1] - sh[1];
		const name = scene === E.scene ? (cam.layers.mask === 1 << 2 ? "glass" : "main") : scene === E.skyScene ? "sky" : "post";
		if (sc) passes.push({ pass: "shadow", calls: sc, tris: st });
		passes.push({ pass: name, calls: info.calls - s[0] - sc, tris: info.triangles - s[1] - st });
	};
	requestAnimationFrame(() => requestAnimationFrame(() => {
		sm.render = smRender; R.render = rRender;
		const sum = {};
		for (const p of passes) { const k = p.pass; sum[k] ??= { calls: 0, tris: 0, n: 0 }; sum[k].calls += p.calls; sum[k].tris += p.tris; sum[k].n++; }
		// per-group static breakdown (visible meshes)
		const groups = {};
		const keyOf = (o) => { let k = null; for (let p = o; p && p !== E.scene; p = p.parent) { if (/^rat_/.test(p.name)) return "rats"; k = p.name || p.type; } return k; };
		const visible = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
		E.scene.traverse((o) => {
			if (!o.isMesh || !visible(o)) return;
			const k = keyOf(o) || "?";
			const g = (groups[k] ??= { meshes: 0, calls: 0, tris: 0, casters: 0, culled: 0 });
			const geo = o.geometry, n = geo.index ? geo.index.count : geo.attributes.position?.count || 0;
			const dr = Math.min(n, geo.drawRange.count);
			const inst = o.isInstancedMesh ? o.count : geo.isInstancedBufferGeometry ? geo.instanceCount : 1;
			const nm = Array.isArray(o.material) ? Math.max(1, geo.groups.length) : 1;
			g.meshes++; g.calls += nm; g.tris += (dr / 3) * inst; if (o.castShadow) g.casters += nm; if (o.frustumCulled) g.culled++;
		});
		for (const g of Object.values(groups)) g.tris = Math.round(g.tris);
		const shadowLights = []; E.scene.traverse((o) => { if (o.isLight && o.castShadow && o.visible) shadowLights.push(o.name || o.type); });
		resolve({ passes: sum, groups, shadowLights, programs: R.info.programs?.length, textures: R.info.memory.textures, geometries: R.info.memory.geometries });
	}));
});

const rows = [];
for (const tier of opt.tiers.split(",")) for (const cam of opt.cams.split(",")) {
	const page = await browser.newPage({ viewport: { width: opt.w, height: opt.h }, deviceScaleFactor: 1 });
	page.on("pageerror", (e) => console.error("pageerror:", e.message));
	const tl = Date.now();
	await page.goto(`${base}/kitchen.html?quality=${tier}&cam=${cam}&nointro=1&dynres=0${opt.q ? "&" + opt.q : ""}`, { waitUntil: "load", timeout: opt.timeout });
	await page.waitForFunction(() => window.__ready === true, null, { timeout: opt.timeout, polling: 500 });
	const load = (Date.now() - tl) / 1000;
	let r = [16.7];
	if (opt.secs > 0) {
		r = await page.evaluate((secs) => new Promise((res) => {
			const ts = []; let last = performance.now(); const end = last + secs * 1000;
			const f = () => { const n = performance.now(); ts.push(n - last); last = n; if (n < end) requestAnimationFrame(f); else res(ts); };
			requestAnimationFrame(f);
		}), opt.secs);
		r.sort((x, y) => x - y);
	}
	const probe = opt.probe ? await page.evaluate(PROBE) : null;
	if (opt.eval) console.log(JSON.stringify(await page.evaluate(fs.readFileSync(path.resolve(opt.eval), "utf8")), null, 1));
	const st = await page.evaluate(() => window.__stats);
	const mean = r.reduce((s, x) => s + x, 0) / r.length;
	rows.push({ tier, cam, gpu: st.gpu, load_s: +load.toFixed(1), fps: +(1000 / mean).toFixed(1), p50_ms: +r[Math.floor(r.length * 0.5)].toFixed(1), p95_ms: +r[Math.floor(r.length * 0.95)].toFixed(1), calls: st.calls, tris: st.tris, furTris: st.furTris, rats: st.rats, ratLod: st.ratLod, textures: st.textures, internal: st.internal, probe });
	console.log(JSON.stringify(rows.at(-1), null, probe ? 1 : 0));
	await page.close();
}
await browser.close();
server.close();
fs.mkdirSync(path.dirname(path.resolve(root, opt.out)), { recursive: true });
fs.writeFileSync(path.resolve(root, opt.out), JSON.stringify(rows, null, 1));
