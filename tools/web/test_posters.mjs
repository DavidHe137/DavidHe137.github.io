// Interaction smoke test: hover + click a poster, check the overlay and links, Esc back.
// Usage: node tools/web/test_posters.mjs [outdir]
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const out = process.argv[2] || path.join(root, ".shots/engine");
fs.mkdirSync(out, { recursive: true });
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
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 1200, height: 750 } });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
await page.goto(base + "/kitchen.html?quality=low&cam=posters&nointro=1", { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 240000 });
// find a poster's screen position by projecting its anchor
const pt = await page.evaluate(() => {
	const e = window.__engine; const THREE = e.THREE;
	const p = e.scene.getObjectByName("posters").children[0];
	const v = new THREE.Vector3().setFromMatrixPosition(p.matrixWorld).project(e.camera);
	return { x: (v.x * 0.5 + 0.5) * innerWidth, y: (-v.y * 0.5 + 0.5) * innerHeight };
});
await page.mouse.move(pt.x, pt.y);
await page.waitForTimeout(800);
const cursor = await page.evaluate(() => document.querySelector("canvas").style.cursor);
await page.mouse.click(pt.x, pt.y);
await page.waitForTimeout(4000);
const card = await page.evaluate(() => { const c = document.querySelector(".paper-card"); return { open: c.classList.contains("open"), title: c.querySelector("h2")?.textContent, links: [...c.querySelectorAll("a")].map((a) => a.href), bold: c.querySelector("strong")?.textContent }; });
await page.screenshot({ path: path.join(out, "poster_open.png") });
await page.keyboard.press("Escape");
await page.waitForTimeout(3000);
const closed = await page.evaluate(() => !document.querySelector(".paper-card").classList.contains("open"));
await page.screenshot({ path: path.join(out, "poster_closed.png") });
console.log(JSON.stringify({ pt, cursor, card, closed, errors }, null, 1));
await browser.close();
server.close();
