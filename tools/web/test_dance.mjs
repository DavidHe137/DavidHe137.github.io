// Dance-break interaction test (engine dance-wiring unit). YouTube can't play headless, so a fake
// window.YT (the IFrame API surface music.js uses) is injected before load; everything else is real:
// click the record player -> music "playing" -> director.enterDance -> rats on dance clips; click again ->
// stop -> exitDance -> the recipe resumes from where it paused.
// Usage: node tools/web/test_dance.mjs [outdir] [--rats 8] [--quality low] [--bundle 1 (the files of dist/, as on the live page)]
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const argv = process.argv.slice(2);
const flag = (k, d) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };
const out = argv[0] && !argv[0].startsWith("--") ? argv[0] : path.join(root, ".shots/engine-dance");
const rats = flag("--rats", "8"), quality = flag("--quality", "low"), cam = flag("--cam", "wide");
fs.mkdirSync(out, { recursive: true });
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary", ".hdr": "application/octet-stream", ".ktx2": "image/ktx2", ".wasm": "application/wasm", ".svg": "image/svg+xml" };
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
page.on("console", (m) => { if (m.type() === "error") errors.push(m.text().slice(0, 300)); });
// block the real API, provide a fake one (music.js uses window.YT when YT.Player exists)
await page.route(/youtube(-nocookie)?\.com/, (r) => r.abort());
await page.addInitScript(() => {
	class Player {
		constructor(el, opts) { this.opts = opts; this.media = 0; this.t0 = 0; this.playing = false; window.__fakePlayer = this; setTimeout(() => opts.events.onReady(), 30); }
		getIframe() { return null; }
		unMute() {} setVolume() {}
		playVideo() { setTimeout(() => { this.t0 = performance.now() / 1000 - this.media; this.playing = true; this.opts.events.onStateChange({ data: 1 }); }, 150); }
		pauseVideo() { if (this.playing) this.media = this.getCurrentTime(); this.playing = false; this.opts.events.onStateChange({ data: 2 }); }
		seekTo(s) { this.media = s; if (this.playing) this.t0 = performance.now() / 1000 - s; }
		getCurrentTime() { return this.playing ? performance.now() / 1000 - this.t0 : this.media; }
	}
	window.YT = { Player, PlayerState: { ENDED: 0, PLAYING: 1, PAUSED: 2, BUFFERING: 3 } };
});
const t0 = Date.now();
await page.goto(base + `/kitchen.html?${flag("--bundle", "0") === "1" ? "bundle=1&" : ""}quality=${quality}&rats=${rats}&cam=${cam}&nointro=1&dynres=0`, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true && window.__dance, null, { timeout: 900000, polling: 500 });
// the director only exists once the brigade streamed in
await page.waitForFunction(() => window.__engine?.director && window.__frames > 3, null, { timeout: 900000, polling: 500 });
const probe = () => page.evaluate(() => {
	const e = window.__engine, d = e.director;
	const id = d?.rats?.[0];
	return { dance: { ...window.__dance }, dancing: d?.dancing ?? null, recipeTime: d?.recipeTime ?? null, time: d?.time ?? null, clip: id ? d.rigs[id] && (d.rigs[id].current ?? null) : null };
});
// screen position of the record player
const pt = await page.evaluate(() => {
	const e = window.__engine, THREE = e.THREE;
	const rp = e.scene.getObjectByName("record_player");
	if (!rp) return null;
	const box = new THREE.Box3().setFromObject(rp), c = box.getCenter(new THREE.Vector3());
	const v = c.project(e.camera);
	return { x: (v.x * 0.5 + 0.5) * innerWidth, y: (-v.y * 0.5 + 0.5) * innerHeight };
});
const cdp = await page.context().newCDPSession(page);
const snap = async (f) => { const r = await cdp.send("Page.captureScreenshot", { format: "png" }); fs.writeFileSync(path.join(out, f), Buffer.from(r.data, "base64")); };
const before = await probe();
await snap("click_0_before.png");
const results = { pt, before, loadMs: Date.now() - t0 };
if (pt) {
	await page.mouse.move(pt.x, pt.y);
	await page.waitForTimeout(600);
	results.cursor = await page.evaluate(() => document.querySelector("canvas").style.cursor);
	await page.mouse.click(pt.x, pt.y);
	try { await page.waitForFunction(() => window.__dance.dancing === true, null, { timeout: 60000, polling: 200 }); } catch {}
	results.afterClick = await probe();
	await page.waitForTimeout(8000); // SwiftShader: a few frames
	results.dancing = await probe();
	await snap("click_1_dancing.png");
	await page.mouse.click(pt.x, pt.y);
	try { await page.waitForFunction(() => window.__dance.dancing === false, null, { timeout: 60000, polling: 200 }); } catch {}
	results.afterSecondClick = await probe();
	await page.waitForTimeout(8000);
	results.resumed = await probe();
	await snap("click_2_resumed.png");
}
const ok = !!pt && results.afterClick?.dance.dancing && results.dancing?.dancing && results.afterSecondClick?.dance.dancing === false
	&& results.resumed?.recipeTime > results.afterSecondClick?.recipeTime - 1e-3 && Math.abs(results.dancing.recipeTime - results.afterClick.recipeTime) < 0.25;
console.log(JSON.stringify({ ok, ...results, errors: errors.slice(0, 20) }, null, 1));
await browser.close();
server.close();
process.exit(ok ? 0 : 1);
