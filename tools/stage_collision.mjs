// The room as the stage script plans on it: writes content/scene/stage.collision.bin (height grid, surfaces, obstacles, the
// sizes of things), scanned from the full-render scene. Run it after a prop is moved, added or remodelled.
//   node tools/stage_collision.mjs [--plan /content/scene/stage.json] [--out content/scene/stage.collision.bin]
// Format "RCL1": u32 header length, JSON header {v, fp, hf, surfaces, obstacles, sizes, places}, pad to 4, Uint8 level count
// per cell, pad to 2, Int16 levels (highest first) * hf.q metres. Read by parseCollision (src/characters/director.js).
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { plan: "/content/scene/stage.json", out: "content/scene/stage.collision.bin" };
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i += 2) opt[a[i].replace(/^--/, "")] = a[i + 1];
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary", ".wasm": "application/wasm", ".bin": "application/octet-stream" };
const server = http.createServer((req, res) => {
	let f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname));
	if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 320, height: 200 } });
page.on("pageerror", (e) => console.error("pageerror: " + e.message));
page.on("console", (m) => { if (/props failed|characters failed/.test(m.text())) { console.error(m.text()); process.exit(1); } }); // (not of a room without its props)
await page.goto(`http://127.0.0.1:${server.address().port}/kitchen.html?t=0&render=full&still=1&quality=low&nointro=1&dynres=0&post=0&collision=0&plan=${encodeURIComponent(opt.plan)}`, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 280000, polling: 300 });
const C = await page.evaluate(() => window.__engine.director.bake.collisionData());
const { x0, z0, cell, nx, nz, L, levels } = C.hf, q = 0.0002;
const counts = new Uint8Array(nx * nz), vals = [];
for (let c = 0; c < nx * nz; c++) { let k = 0; while (k < L && levels[c * L + k] > 0) { vals.push(Math.round(levels[c * L + k] / q)); k++; } counts[c] = k; }
const fp = (() => { let h = 2166136261; const mix = (v) => { h ^= v | 0; h = Math.imul(h, 16777619) >>> 0; }; for (const v of vals) mix(v); for (const c of counts) mix(c); const str = JSON.stringify([C.surfaces, C.obstacles, C.places, C.sizes]); for (let i = 0; i < str.length; i++) mix(str.charCodeAt(i)); return h.toString(16); })();
const head = Buffer.from(JSON.stringify({ v: 1, fp, hf: { x0, z0, cell, nx, nz, L, q }, surfaces: C.surfaces, obstacles: C.obstacles, sizes: C.sizes, places: C.places }));
let off = 8 + head.length; const pad1 = (4 - (off % 4)) % 4; off += pad1;
const cOff = off; off += counts.length; const pad2 = off % 2; off += pad2;
const buf = Buffer.alloc(off + vals.length * 2);
buf.write("RCL1", 0, "ascii"); buf.writeUInt32LE(head.length, 4); head.copy(buf, 8);
Buffer.from(counts.buffer).copy(buf, cOff);
Buffer.from(new Int16Array(vals).buffer).copy(buf, off);
fs.writeFileSync(path.resolve(root, opt.out), buf);
console.log(`${opt.out}: ${(buf.length / 1024).toFixed(0)} KB, ${vals.length} levels, fp ${fp}`);
await browser.close(); server.close();
