// §13 film: deterministic 10 s camera move at 24 fps through ?cam=film, encoded with ffmpeg.
// Usage: node tools/film.mjs [--w 1280 --h 720 --fps 24 --dur 10 --quality high --settle 6 --out docs/film/kitchen.mp4]
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { w: 1280, h: 720, fps: 24, dur: 10, quality: "high", settle: 6, out: "docs/film/kitchen.mp4", start: 0, frames: 0, keep: 0 };
const a = process.argv.slice(2);
for (let i = 0; i < a.length; i += 2) { const k = a[i].replace(/^--/, ""); opt[k] = isNaN(Number(a[i + 1])) ? a[i + 1] : Number(a[i + 1]); }
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary", ".hdr": "application/octet-stream", ".exr": "application/octet-stream" };
const server = http.createServer((req, res) => {
	let f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname));
	if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, "index.html");
	if (!f.startsWith(root) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const base = `http://127.0.0.1:${server.address().port}`;
const tmp = path.join(root, ".shots/film");
fs.rmSync(tmp, { recursive: true, force: true });
fs.mkdirSync(tmp, { recursive: true });

const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: opt.w, height: opt.h }, deviceScaleFactor: 1 });
page.on("pageerror", (e) => console.error("pageerror", e.message));
await page.goto(`${base}/kitchen.html?cam=film&t=${opt.start}&quality=${opt.quality}&nointro=1&dynres=0`, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 600000, polling: 500 });
await page.evaluate(() => document.getElementById("loader")?.remove());
const cdp = await page.context().newCDPSession(page);
const n = opt.frames || Math.round(opt.dur * opt.fps);
const t0 = Date.now();
for (let i = 0; i < n; i++) {
	const t = opt.start + i / opt.fps;
	await page.evaluate(([t, s]) => window.__seek(t, s), [t, opt.settle]);
	const shot = await cdp.send("Page.captureScreenshot", { format: "png" });
	fs.writeFileSync(path.join(tmp, `f${String(i).padStart(4, "0")}.png`), Buffer.from(shot.data, "base64"));
	if (i % 12 === 0) console.log(`frame ${i}/${n}  t=${t.toFixed(2)}  ${((Date.now() - t0) / 1000 / (i + 1)).toFixed(1)} s/frame`);
}
await browser.close();
server.close();
const out = path.resolve(root, opt.out);
fs.mkdirSync(path.dirname(out), { recursive: true });
execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(opt.fps), "-i", path.join(tmp, "f%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow", "-movflags", "+faststart", out]);
console.log(`wrote ${path.relative(root, out)} (${(fs.statSync(out).size / 1e6).toFixed(1)} MB)`);
