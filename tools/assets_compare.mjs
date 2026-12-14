// Before/after shots for the asset diet (SPEC §25): the SAME page shot twice, the second time with asset URLs
// swapped by request routing (no src change needed). Writes <out>/<tag>_<cam>_{before,after}.jpg and a
// side-by-side <tag>_<cam>.jpg (before left, after right).
//   node tools/assets_compare.mjs --tag props --swap /assets/models/props.glb=/assets/models/props_lean.glb[,a=b...]
//        [--pre "js expr" (run before the shot, then re-seek)] [--lean 1 (after: BAKED_ radiance_scale applied in the current engine)] [--eval "js expr" (printed per phase; window.__engine is the engine ctx)]
//        [--cams default,wide,posters] [--t 30] [--query "&quality=high"] [--out docs/shots/assets] [--w 1280 --h 800] [--q 82]
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(new URL("./package.json", import.meta.url).pathname);
const { chromium } = require("playwright");
const sharp = require("sharp");

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { tag: "diet", swap: "", cams: "default,wide,posters", t: 30, query: "", out: "docs/shots/assets", w: 1280, h: 800, q: 82, wait: 3000, timeout: 300000, only: "", eval: "", pre: "", lean: 1 };
const a = process.argv.slice(2); for (let i = 0; i < a.length; i += 2) { const k = a[i].replace(/^--/, ""); opt[k] = typeof opt[k] === "number" ? Number(a[i + 1]) : a[i + 1]; }
const swaps = Object.fromEntries(opt.swap.split(",").filter(Boolean).map((s) => s.split("=")));
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".avif": "image/avif", ".glb": "model/gltf-binary", ".hdr": "application/octet-stream", ".wasm": "application/wasm" };
let swapOn = false;
const server = http.createServer((req, res) => {
	let p = decodeURIComponent(new URL(req.url, "http://x").pathname);
	if (swapOn && swaps[p]) p = swaps[p];
	let f = path.join(root, p);
	if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, "index.html");
	if (!f.startsWith(root) || !fs.existsSync(f)) { res.writeHead(404); return res.end("404"); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream", "cache-control": "no-store" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const base = `http://127.0.0.1:${server.address().port}`;
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
fs.mkdirSync(path.resolve(root, opt.out), { recursive: true });
const report = {};
for (const cam of opt.cams.split(",")) {
	const files = [];
	for (const phase of opt.only ? [opt.only] : ["before", "after"]) {
		swapOn = phase === "after";
		const page = await browser.newPage({ viewport: { width: opt.w, height: opt.h }, deviceScaleFactor: 1 });
		const errors = [];
		page.on("console", (m) => { if (["error", "warning"].includes(m.type()) && !/GPU stall|GL Driver|swiftshader/i.test(m.text())) errors.push(m.text().slice(0, 200)); });
		page.on("pageerror", (e) => errors.push("pageerror: " + e.message));
		await page.goto(`${base}/kitchen.html?cam=${cam}&t=${opt.t}&still=1${opt.query}`, { waitUntil: "load", timeout: opt.timeout });
		try { await page.waitForFunction(() => window.__ready === true, null, { timeout: opt.timeout, polling: 250 }); } catch { errors.push("not ready"); }
		await page.waitForTimeout(opt.wait);
		// lean preview in the CURRENT engine (until ?render=lean exists): BAKED_ materials get their radiance_scale
		if (phase === "after" && opt.lean) await page.evaluate(async (t) => {
			const sc = window.__engine?.scene; if (!sc) return;
			sc.traverse((o) => { const m = o.material; if (m && m.userData?.lean?.kind === "baked" && !m.userData.__scaled) { m.color.setScalar(m.userData.lean.radiance_scale); m.toneMapped = true; m.lightMap = null; m.aoMap = null; m.needsUpdate = true; m.userData.__scaled = 1; } }); // lightMap: the current engine attaches lightmaps by node name
			if (window.__seek) await window.__seek(t, 8);
		}, opt.t).catch(() => {});
		if (opt.pre) { console.log(phase, "pre", JSON.stringify(await page.evaluate(opt.pre).catch((e) => "pre error " + e.message))); await page.evaluate((t) => window.__seek?.(t, 8), opt.t).catch(() => {}); }
		const cdp = await page.context().newCDPSession(page);
		const shot = Buffer.from((await cdp.send("Page.captureScreenshot", { format: "png" })).data, "base64");
		const stats = await page.evaluate(() => { const s = window.__stats || {}; return { calls: s.calls ?? s.drawCalls, tris: s.triangles ?? s.tris, programs: s.programs }; }).catch(() => ({}));
		if (opt.eval) console.log(phase, JSON.stringify(await page.evaluate(opt.eval).catch((e) => "eval error " + e.message)));
		const f = path.resolve(root, opt.out, `${opt.tag}_${cam}_${phase}.jpg`);
		await sharp(shot).jpeg({ quality: opt.q, mozjpeg: true }).toFile(f);
		files.push(shot);
		report[`${cam}_${phase}`] = { stats, errors: errors.slice(0, 8) };
		await page.close();
	}
	if (files.length === 2) await sharp({ create: { width: opt.w * 2 + 8, height: opt.h, channels: 3, background: "#fff" } })
		.composite([{ input: files[0], left: 0, top: 0 }, { input: files[1], left: opt.w + 8, top: 0 }]).jpeg({ quality: opt.q, mozjpeg: true })
		.toFile(path.resolve(root, opt.out, `${opt.tag}_${cam}.jpg`));
	console.log(cam, JSON.stringify({ before: report[`${cam}_before`], after: report[`${cam}_after`] }));
}
await browser.close();
server.close();
