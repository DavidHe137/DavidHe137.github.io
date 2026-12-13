// Performance harness. Measures fps / frame time / draw calls / triangles per quality tier and bookmark.
// SwiftShader numbers are meaningless; run this on a machine with a real GPU:
//   node tools/perf.mjs [--gpu 1] [--secs 8] [--w 1600 --h 1000] [--cams default,wide,chef] [--tiers high,medium,low]
// --gpu 1 launches headful-GPU flags (ANGLE default backend); without it, SwiftShader (correctness only).
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { gpu: 0, secs: 8, w: 1600, h: 1000, cams: "default,wide,chef", tiers: "high,medium,low" };
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i += 2) { const k = a[i].replace(/^--/, ""); opt[k] = isNaN(Number(a[i + 1])) ? a[i + 1] : Number(a[i + 1]); }
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary" };
const server = http.createServer((req, res) => {
	let f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname));
	if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, "index.html");
	if (!f.startsWith(root) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const base = `http://127.0.0.1:${server.address().port}`;
const args = opt.gpu ? ["--ignore-gpu-blocklist", "--enable-gpu-rasterization", "--disable-frame-rate-limit", "--disable-gpu-vsync"] : ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"];
const browser = await chromium.launch({ headless: !opt.gpu, args });
const rows = [];
for (const tier of opt.tiers.split(",")) for (const cam of opt.cams.split(",")) {
	const page = await browser.newPage({ viewport: { width: opt.w, height: opt.h } });
	const tl = Date.now();
	await page.goto(`${base}/?quality=${tier}&cam=${cam}&nointro=1&dynres=0`, { waitUntil: "load" });
	await page.waitForFunction(() => window.__ready === true, null, { timeout: 600000 });
	const load = (Date.now() - tl) / 1000;
	const r = await page.evaluate((secs) => new Promise((res) => {
		const ts = []; let last = performance.now(); const end = last + secs * 1000;
		const f = () => { const n = performance.now(); ts.push(n - last); last = n; if (n < end) requestAnimationFrame(f); else res(ts); };
		requestAnimationFrame(f);
	}), opt.secs);
	r.sort((x, y) => x - y);
	const st = await page.evaluate(() => window.__stats);
	const mean = r.reduce((s, x) => s + x, 0) / r.length;
	rows.push({ tier, cam, gpu: st.gpu, load_s: +load.toFixed(1), fps: +(1000 / mean).toFixed(1), p50_ms: +r[Math.floor(r.length * 0.5)].toFixed(1), p95_ms: +r[Math.floor(r.length * 0.95)].toFixed(1), calls: st.calls, tris: st.tris, textures: st.textures, internal: st.internal });
	console.log(JSON.stringify(rows.at(-1)));
	await page.close();
}
await browser.close();
server.close();
fs.mkdirSync(path.join(root, ".shots"), { recursive: true });
fs.writeFileSync(path.join(root, ".shots/perf.json"), JSON.stringify(rows, null, 1));
