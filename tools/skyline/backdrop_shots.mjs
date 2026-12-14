// Before/after shots for the layered backdrop (assets track, backdrop unit).
//
//   node tools/skyline/backdrop_shots.mjs page    [cams...]   real /kitchen.html, 1600x1000 @1x. "after" = the same page with its
//        request for /src/world/skyline.js answered by tools/web/backdrop_shim.js (Playwright page.route; src/ untouched).
//        -> docs/shots/assets/backdrop_<cam>_{before,after}.jpg (JPEG <= 300 KB)
//   node tools/skyline/backdrop_shots.mjs compare [cams...]   far scene only through a flat window-wall stand-in
//        (tools/web/backdrop_compare.html) -> docs/shots/assets/backdrop_<cam>_far_{before,after}.jpg
// Default cams: default window glass. Env: T (scene time, default 30), OUT (output dir).
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require("playwright")); } catch { ({ chromium } = require("/opt/node-tools/node_modules/playwright")); }
const sharp = require("sharp");

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const [kind = "compare", ...camArgs] = process.argv.slice(2);
const cams = camArgs.length ? camArgs : ["default", "window", "glass"];
const T = Number(process.env.T ?? 30);
const outDir = process.env.OUT || path.join(root, "docs/shots/assets");
fs.mkdirSync(outDir, { recursive: true });

const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary", ".hdr": "application/octet-stream", ".ktx2": "image/ktx2", ".wasm": "application/wasm", ".svg": "image/svg+xml", ".woff2": "font/woff2" };
const server = http.createServer((req, res) => {
	let f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname));
	if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, "index.html");
	if (!f.startsWith(root) || !fs.existsSync(f)) { res.writeHead(404); return res.end("404"); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });

async function jpeg(png, file) {
	for (const q of [88, 82, 76, 70, 62, 55]) {
		const buf = await sharp(png).jpeg({ quality: q, mozjpeg: true }).toBuffer();
		if (buf.length <= 300 * 1024 || q === 55) { fs.writeFileSync(file, buf); return { file: path.relative(root, file), bytes: buf.length, q }; }
	}
}

async function shoot(url, { after = false, readyFn, timeout = 420000 }) {
	const page = await browser.newPage({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 1 });
	const errors = [];
	page.on("console", (m) => { if (["error", "warning"].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text())) errors.push(m.text().slice(0, 200)); });
	page.on("pageerror", (e) => errors.push("pageerror: " + e.message));
	if (after) await page.route("**/src/world/skyline.js", (route) => route.fulfill({ status: 200, contentType: "text/javascript", body: fs.readFileSync(path.join(root, "tools/web/backdrop_shim.js")) }));
	const t0 = Date.now();
	await page.goto(base + url, { waitUntil: "load", timeout });
	await page.waitForFunction(readyFn, null, { timeout, polling: 500 });
	await page.waitForTimeout(kind === "page" ? 3000 : 200);
	const cdp = await page.context().newCDPSession(page);
	const shot = await cdp.send("Page.captureScreenshot", { format: "png" });
	await page.close();
	return { png: Buffer.from(shot.data, "base64"), ms: Date.now() - t0, errors: errors.slice(0, 8) };
}

const report = [];
for (const cam of cams) for (const which of ["before", "after"]) {
	let r, file;
	if (kind === "page") {
		r = await shoot(`/kitchen.html?cam=${cam}&still=1&t=${T}&quality=high&nointro=1`, { after: which === "after", readyFn: () => window.__ready === true });
		file = path.join(outDir, `backdrop_${cam}_${which}.jpg`);
	} else {
		r = await shoot(`/tools/web/backdrop_compare.html?mode=${which}&cam=${cam}&t=${T}`, { readyFn: () => window.__done === true });
		file = path.join(outDir, `backdrop_${cam}_far_${which}.jpg`);
	}
	const j = await jpeg(r.png, file);
	report.push({ cam, which, ...j, ms: r.ms, errors: r.errors });
	console.log(JSON.stringify(report.at(-1)));
}
await browser.close();
server.close();
