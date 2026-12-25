// Dance-break edge continuity (SPEC §23a): on a frozen page, drive a break by hand through the bridge's
// test hooks (window.__dance.test) and step the director at 30 fps across the needle drop and the lift.
// Asserts: no rat root moves > 2 cm in one frame, rats really play dance_* clips mid-break, recipe time is
// frozen during the break and advances after it, no [director] warnings or page errors during the break.
// Usage: node tools/web/test_dance_edges.mjs [outdir] [--rats 10] [--quality low] [--t 40] [--song 0] [--secs 12]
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
const rats = flag("--rats", "8"), quality = flag("--quality", "low"), cam = flag("--cam", "default"), T0 = Number(flag("--t", "40")), SONG = Number(flag("--song", "0")), SECS = Number(flag("--secs", "12"));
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

page.on("console", (m) => { if (/\[director\]/.test(m.text())) errors.push(m.text().slice(0, 240)); });
await page.goto(base + `/kitchen.html?t=${T0}&quality=${quality}&rats=${rats}&cam=${cam}&nointro=1&dynres=0&post=0`, { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true && window.__dance?.test && window.__engine?.director, null, { timeout: 900000, polling: 500 });
await page.evaluate(() => window.__dance.load()); // (a live page fetches the moves and the choreography a while after the start)
errors.length = 0; // load-time roster warnings (reduced ?rats=) are not the break's
const r = await page.evaluate(({ SONG, SECS }) => {
	const d = window.__engine.director, H = window.__dance.test, ids = d.rats, dt = 1 / 30;
	const P = () => ids.map((id) => d.ratObjects[id].position.clone());
	const phases = { before: 0, enter: 0, dance: 0, exit: 0, after: 0 };
	const worst = {};
	let prev = P(), frame = 0, w0 = 0;
	const step = (phase) => {
		d.update(dt);
		frame++;
		const cur = P();
		ids.forEach((id, i) => { const j = cur[i].distanceTo(prev[i]); if (j > phases[phase]) phases[phase] = j; if (!worst[id] || j > worst[id].j) worst[id] = { j, phase, frame, dancing: d.dancing }; });
		prev = cur;
	};
	for (let k = 0; k < 30; k++) step("before");
	const rt0 = d.recipeTime;
	if (!H.enter(SONG)) return { error: "no clock/director" };
	const nDance = Math.round(SECS / dt);
	const clips = {};
	for (let k = 0; k < nDance; k++) {
		H.step(dt);
		step(k < 45 ? "enter" : "dance");
		if (k === Math.round(nDance * 0.75)) for (const id of ids) clips[id] = d.rigs[id].current;
	}
	const rtDance = d.recipeTime;
	H.exit();
	w0 = frame;
	for (let k = 0; k < 90; k++) { H.step(dt); step("exit"); }
	for (let k = 0; k < 30; k++) step("after");
	return { ids: ids.length, exitFrame: w0, phases, worst, clips, recipe: { before: rt0, endOfDance: rtDance, after: d.recipeTime }, dancing: d.dancing, plan: window.__dance.plan };
}, { SONG, SECS });
const ok = !r.error && Object.values(r.phases).every((j) => j <= 0.02)
	&& Object.values(r.clips).filter((c) => /^dance_/.test(c)).length >= Math.ceil(r.ids * 0.8)
	&& Math.abs(r.recipe.endOfDance - r.recipe.before) < 0.05 && r.recipe.after > r.recipe.endOfDance + 2
	&& errors.length === 0;
console.log(JSON.stringify({ ok, ...r, errors: errors.slice(0, 20) }, null, 1));
await browser.close();
server.close();
process.exit(ok ? 0 : 1);
