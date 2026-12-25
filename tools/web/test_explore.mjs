// §24e explorable-camera smoke test (engine track): drag / right-drag / wheel / touch pinch move the camera inside
// its limits, a drag that starts on a poster does not open it, a click still does, double-click and the home button
// go back, and exploring leaves the draw batches alone.
// Usage: node tools/web/test_explore.mjs [outdir]     (exit code 1 on any failed check)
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
const page = await browser.newPage({ viewport: { width: 1000, height: 640 }, hasTouch: true });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
await page.goto(base + "/kitchen.html?quality=low&cam=posters&nointro=1", { waitUntil: "load" });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 400000 });
const checks = [];
const ok = (name, pass, info) => { checks.push({ name, pass: !!pass, info }); console.log(pass ? "PASS" : "FAIL", name, info !== undefined ? JSON.stringify(info) : ""); };
const frames = (n) => page.evaluate((n) => new Promise((res) => { const t = window.__frames + n; const c = () => (window.__frames >= t ? res() : requestAnimationFrame(c)); c(); }), n);
const state = () => page.evaluate(() => { const r = window.__engine.camera, o = window.__orbit; return { pos: r.position.toArray().map((v) => +v.toFixed(3)), active: o.active, dist: +(o.dist ?? 0).toFixed(3), target: o.rig.target.toArray().map((v) => +v.toFixed(3)), focus: +o.rig.focus.toFixed(3), focusTarget: o.rig.focusTarget, card: document.querySelector(".paper-card")?.classList.contains("open"), home: document.querySelector(".home-view")?.classList.contains("show") }; });
const posterPt = () => page.evaluate(() => {
	const e = window.__engine; const THREE = e.THREE;
	const p = e.scene.getObjectByName("posters").children[0];
	const v = new THREE.Vector3().setFromMatrixPosition(p.matrixWorld).project(e.camera);
	return { x: (v.x * 0.5 + 0.5) * innerWidth, y: (-v.y * 0.5 + 0.5) * innerHeight };
});
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const home0 = await state();

// 1) drag that starts on a poster: orbits, does not open it
let pt = await posterPt();
await page.mouse.move(pt.x, pt.y);
await page.mouse.down();
for (let i = 1; i <= 8; i++) { await page.mouse.move(pt.x - i * 15, pt.y + i * 4); await frames(1); }
await page.mouse.up();
await frames(20);
let s = await state();
ok("drag orbits the camera", s.active && dist(s.pos, home0.pos) > 0.05, { moved: +dist(s.pos, home0.pos).toFixed(3) });
ok("drag on a poster does not open it", !s.card);
ok("home button shows while exploring", s.home);
await page.screenshot({ path: path.join(out, "explore_drag.png") });

// 2) wheel zoom in
const d0 = s.dist;
await page.mouse.move(500, 320);
for (let i = 0; i < 4; i++) { await page.mouse.wheel(0, -200); await frames(2); }
await frames(30);
s = await state();
ok("wheel zooms in", s.dist < d0 - 0.05, { from: d0, to: s.dist });

// 3) right-drag pans (target moves)
const t0 = s.target;
await page.mouse.move(500, 320);
await page.mouse.down({ button: "right" });
for (let i = 1; i <= 6; i++) { await page.mouse.move(500 + i * 20, 320); await frames(1); }
await page.mouse.up({ button: "right" });
await frames(10);
s = await state();
ok("right-drag pans", dist(s.target, t0) > 0.01, { moved: +dist(s.target, t0).toFixed(3) });

// 4) DoF follows the screen centre
await frames(40);
s = await state();
// (the lens blur that a focus was for is only in the full path. Its search trees re-sorted the batches' triangles: none here)
ok("nothing re-sorts a batch", ...(await page.evaluate(() => { let n = 0, bad = 0; window.__engine.scene.traverse((x) => { if (!x.userData.gpuBatch) return; n++; if (x.geometry.boundsTree || !!x.geometry.index !== (x._multiDrawBytesPerElement > 1) && x._multiDrawCount) bad++; }); return [n > 0 && !bad, { batches: n, bad }]; })));

// 5) limits: a long drag can't leave the camera box
await page.mouse.move(500, 320);
await page.mouse.down();
for (let i = 1; i <= 20; i++) { await page.mouse.move(500 + i * 60, 320 - i * 40); await frames(1); }
await page.mouse.up();
await frames(30);
s = await state();
ok("camera stays in its box", s.pos[2] >= 0.1 && s.pos[1] >= 0.95 && s.pos[1] <= 2.4 && s.pos[0] >= -1.9 && s.pos[0] <= 2.65, s.pos);
await page.screenshot({ path: path.join(out, "explore_limit.png") });

// 6) double-click on empty space goes home
await page.mouse.dblclick(80, 600);
await frames(90);
s = await state();
ok("double-click goes home", !s.active && dist(s.pos, home0.pos) < 0.02, { off: +dist(s.pos, home0.pos).toFixed(3) });

// 7) a plain click on the poster still opens it; Esc closes
pt = await posterPt();
await page.mouse.click(pt.x, pt.y);
await frames(30);
s = await state();
ok("click opens the poster", s.card);
await page.keyboard.press("Escape");
await frames(60);

// 8) touch: one finger orbits, two fingers pinch (CDP touch events -> pointer events)
const cdp = await page.context().newCDPSession(page);
const touch = (type, pts) => cdp.send("Input.dispatchTouchEvent", { type, touchPoints: pts.map(([x, y], id) => ({ x, y, id })) });
s = await state();
const p0 = s.pos;
await touch("touchStart", [[500, 320]]);
for (let i = 1; i <= 8; i++) { await touch("touchMove", [[500 + i * 14, 320]]); await frames(1); }
await touch("touchEnd", []);
await frames(20);
s = await state();
ok("one-finger drag orbits", s.active && dist(s.pos, p0) > 0.03, { moved: +dist(s.pos, p0).toFixed(3) });
const dd = s.dist;
await touch("touchStart", [[450, 320], [550, 320]]);
for (let i = 1; i <= 8; i++) { await touch("touchMove", [[450 - i * 12, 320], [550 + i * 12, 320]]); await frames(1); }
await touch("touchEnd", []);
await frames(20);
s = await state();
ok("pinch out zooms in", s.dist < dd - 0.03, { from: dd, to: s.dist });

// 9) rats (§25f): hover shows the pointer, a click pokes (director.poke when it exists; stats.lastPoke either way),
// a drag that starts on a rat does not poke
await page.click(".home-view");
await frames(90);
const ratPt = () => page.evaluate(() => {
	const e = window.__engine, T = e.THREE, b = new T.Box3(), c = new T.Vector3();
	const roots = []; e.scene.traverse((o) => { if (/^rat_/.test(o.name) && o.parent && !/^rat_/.test(o.parent.name) && o.visible) roots.push(o); });
	for (const o of roots) { b.setFromObject(o); b.getCenter(c); const v = c.clone().project(e.camera); if (Math.abs(v.x) < 0.8 && Math.abs(v.y) < 0.8 && v.z < 1) return { x: (v.x * 0.5 + 0.5) * innerWidth, y: (-v.y * 0.5 + 0.5) * innerHeight, id: o.name }; }
	return null;
});
const rp = await ratPt();
if (rp) {
	await page.mouse.move(rp.x, rp.y); await frames(3);
	const hov = await page.evaluate(() => ({ hover: window.__stats.hover, cursor: document.querySelector("canvas").style.cursor }));
	ok("hovering a rat shows the pointer", /^rat:/.test(hov.hover || "") && hov.cursor === "pointer", hov);
	const before = await page.evaluate(() => { const p = window.__stats.lastPoke; window.__stats.lastPoke = null; return p; }); // (the taps and clicks above may have met a rat)
	await page.mouse.down(); for (let i = 1; i <= 6; i++) { await page.mouse.move(rp.x + i * 12, rp.y); await frames(1); } await page.mouse.up(); await frames(5);
	ok("a drag that starts on a rat does not poke", !(await page.evaluate(() => window.__stats.lastPoke)), { before });
	await page.click(".home-view"); await frames(90);
	const rp2 = await ratPt();
	await page.mouse.click(rp2.x, rp2.y); await frames(3);
	const pk = await page.evaluate(() => window.__stats.lastPoke);
	ok("clicking a rat pokes it", pk && /^rat_/.test("rat_" + pk.id), pk);
} else ok("a rat is on screen for the poke test", false);

// 10) the home button (drag first: it only shows while exploring)
await page.mouse.move(500, 320); await page.mouse.down();
for (let i = 1; i <= 6; i++) { await page.mouse.move(500 + i * 15, 320); await frames(1); }
await page.mouse.up(); await frames(20);
await page.click(".home-view");
await frames(90);
s = await state();
ok("home button goes home", !s.active && dist(s.pos, home0.pos) < 0.02);
ok("no page errors", errors.length === 0, errors);
await browser.close();
server.close();
const failed = checks.filter((c) => !c.pass);
console.log(failed.length ? `${failed.length} FAILED` : "all passed");
process.exit(failed.length ? 1 : 0);
