// GPU-cost proxy bench (SwiftShader: CPU-rasterized, so frame time scales with pixel/vertex work).
//   node tools/render_bench.mjs [--cams default,wide,counter,chef] [--q "extra=1"] [--w 960 --h 600] [--n 12] [--eval probe.js]
// Per bookmark: median of n rAF frame deltas, 2.5 s after ready, at ?nointro=1&dynres=0&quality=high.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { cams: "default,wide,counter,chef", q: "", w: 960, h: 600, n: 12, reps: 1 };
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i += 2) opt[a[i].replace(/^--/, "")] = a[i + 1];
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary", ".ktx2": "image/ktx2", ".wasm": "application/wasm", ".svg": "image/svg+xml", ".hdr": "application/octet-stream", ".mp3": "audio/mpeg", ".ogg": "audio/ogg" };
const server = http.createServer((req, res) => {
	let f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname));
	if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, "index.html");
	if (!f.startsWith(root) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const out = {};
for (const cam of opt.cams.split(",")) {
	const ms = [];
	let info = null;
	for (let r = 0; r < +opt.reps; r++) {
		const page = await browser.newPage({ viewport: { width: +opt.w, height: +opt.h } });
		await page.goto(`${base}/kitchen.html?cam=${cam}&nointro=1&dynres=0&quality=high${opt.q ? "&" + opt.q : ""}`);
		await page.waitForFunction(() => window.__ready === true, null, { timeout: 600000, polling: 500 });
		await page.waitForTimeout(2500);
		const res = await page.evaluate((n) => new Promise((resolve) => {
			const d = []; let last = 0;
			const f = (t) => { if (last) d.push(t - last); last = t; if (d.length < n) requestAnimationFrame(f); else {
				const E = window.__engine, R = E.renderer;
				resolve({ d, programs: R.info.programs?.length, calls: R.info.render.calls, tris: R.info.render.triangles, internal: [E.post.width, E.post.height] });
			} };
			requestAnimationFrame(f);
		}), +opt.n);
		if (opt.eval) res.eval = await page.evaluate(fs.readFileSync(path.resolve(opt.eval), "utf8"));
		res.d.sort((x, y) => x - y);
		ms.push(res.d[res.d.length >> 1]);
		info = res;
		await page.close();
	}
	ms.sort((x, y) => x - y);
	out[cam] = { ms: +ms[ms.length >> 1].toFixed(1), programs: info.programs, calls: info.calls, tris: info.tris, internal: info.internal, ...(info.eval ? { eval: info.eval } : {}) };
	console.log(cam, JSON.stringify(out[cam]));
}
await browser.close(); server.close();
