// The picture that is there at once while the kitchen loads: the live scene at its very first frame, where the camera's flight
// begins, once for upright and once for wide windows. Run it when that view changes: node tools/preview.mjs
//   writes assets/preview/{portrait,landscape}.webp (kitchen.html, stylesheet.css #loader). Needs python3 with Pillow.
import http from "node:http"; import fs from "node:fs"; import os from "node:os"; import path from "node:path"; import { createRequire } from "node:module"; import { execFileSync } from "node:child_process";
const { chromium } = createRequire("/opt/x.js")("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), ".."), out = path.join(root, "assets/preview"), tmp = fs.mkdtempSync(path.join(os.tmpdir(), "preview-"));
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".css": "text/css" };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(new URL(q.url, "http://x").pathname)); if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); });
await new Promise((r) => srv.listen(0, r)); fs.mkdirSync(out, { recursive: true });
// as narrow as the narrowest phone (a wider one sees the same from left to right and less above and below), as wide as the widest window (a narrower one sees less at the sides)
const SIZES = { portrait: { width: 390, height: 860, scale: 2, to: [780, 1720], q: 46 }, landscape: { width: 1600, height: 740, scale: 1, to: [1600, 740], q: 52 } };
const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
for (const [name, s] of Object.entries(SIZES)) {
	const p = await b.newPage({ viewport: { width: s.width, height: s.height }, deviceScaleFactor: s.scale }); p.on("pageerror", (e) => console.error("pageerror: " + e.message));
	await p.goto(`http://127.0.0.1:${srv.address().port}/kitchen.html?t=0&nointro=1&dynres=0`, { waitUntil: "load" });
	await p.waitForFunction(() => window.__ready === true, null, { timeout: 280000, polling: 300 });
	await p.addStyleTag({ content: "body > *:not(.stage):not(canvas) { visibility: hidden !important }" });
	await p.evaluate(async () => { const rig = (await import("/src/engine/camera.js")).CameraRig.active; rig.intro(rig.last, 4.2); await window.__seek(0, 6); });
	const png = path.join(tmp, name + ".png"); await p.screenshot({ path: png, timeout: 120000 }); await p.close();
	execFileSync("python3", ["-c", "import sys;from PIL import Image;im=Image.open(sys.argv[1]).convert('RGB').resize((int(sys.argv[3]),int(sys.argv[4])),Image.LANCZOS);im.save(sys.argv[2],'WEBP',quality=int(sys.argv[5]),method=6)", png, path.join(out, name + ".webp"), String(s.to[0]), String(s.to[1]), String(s.q)]);
	console.log(`${name}.webp ${s.to.join("x")} ${(fs.statSync(path.join(out, name + ".webp")).size / 1024).toFixed(0)} KB`);
}
await b.close(); srv.close(); fs.rmSync(tmp, { recursive: true });
