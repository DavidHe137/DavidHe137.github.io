// Sloppiness gate (SPEC §23a): fails on any [director] warning, overlapping/stacked rats, or rats that float
// above / sink below the support surface. Samples several cycle times through window.__seek.
// Usage: node tools/web/check_scene.mjs [--times 0,15,30,60,120] [--quality low] [--extra "&song=60"] [--allow "napper:sunk"]
// Exit code 1 on any failure; prints a JSON report.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const opt = { allow: "", times: "0,15,30,60,120", quality: "low", extra: "", timeout: 900000, w: 800, h: 500, radius: 0.026, sinkTol: 0.012, floatTol: 0.02 };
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
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: opt.w, height: opt.h } });
const warnings = [], errors = [];
page.on("console", (m) => {
	const t = m.text();
	if (/\[director\]/.test(t)) warnings.push(t.slice(0, 240));
	else if (m.type() === "error" && !/Failed to load resource/.test(t)) errors.push(t.slice(0, 240));
});
page.on("pageerror", (e) => errors.push("pageerror: " + e.message));
const times = String(opt.times).split(",").map(Number);
await page.goto(`${base}/kitchen.html?t=${times[0]}&quality=${opt.quality}&nointro=1&dynres=0&post=0${opt.extra}`, { waitUntil: "load" });
let ready = true;
try { await page.waitForFunction(() => window.__ready === true, null, { timeout: opt.timeout, polling: 500 }); } catch { ready = false; }
const samples = [];
if (ready) for (const t of times) {
	await page.evaluate((t) => window.__seek(t, 2), t);
	samples.push(await page.evaluate(({ t, r, sinkTol, floatTol }) => {
		const e = window.__engine, d = e.director;
		if (!d) return { t, rats: 0, note: "no director" };
		const objs = d.ratObjects || {};
		const ids = Object.keys(objs);
		const P = {}, issues = [];
		// support check: raycast straight down from just above the rat against everything that isn't a rat
		const ratSet = new Set(ids.map((id) => objs[id]));
		const isRat = (o) => { for (let n = o; n; n = n.parent) if (ratSet.has(n)) return true; return false; };
		const targets = [];
		e.scene.traverse((o) => { if (o.isMesh && o.visible && !o.isSkinnedMesh && !isRat(o) && !/^GLASS|haze|steam|fx|helper/i.test(o.name + (o.material?.name || "")) && !(o.material?.transparent && o.material?.depthWrite === false)) targets.push(o); });
		const rc = new e.THREE.Raycaster();
		for (const id of ids) {
			const o = objs[id];
			const p = new e.THREE.Vector3();
			o.getWorldPosition(p);
			P[id] = p;
			rc.set(new e.THREE.Vector3(p.x, p.y + 0.06, p.z), new e.THREE.Vector3(0, -1, 0));
			rc.far = 0.6;
			const hit = rc.intersectObjects(targets, false)[0];
			if (!hit) { issues.push({ kind: "no_support", id, y: +p.y.toFixed(3) }); continue; }
			let gy = hit.point.y;
			// open tins (props stand_noodle_cook / stand_blancher) have no top face: the ray falls inside them, so the
			// rat standing on the rim would read as floating. Use the stand's bounding-box top as the support instead.
			for (let n = hit.object; n; n = n.parent) if (/^stand_(noodle_cook|blancher)/.test(n.name || "")) { gy = Math.max(gy, new e.THREE.Box3().setFromObject(n).max.y); break; }
			const st = d.stateOf?.(id) || {};
			if (gy > p.y + sinkTol && !st.inside) issues.push({ kind: "sunk", id, y: +p.y.toFixed(3), surface: +gy.toFixed(3), into: hit.object.name });
			else if (gy < p.y - floatTol && !st.airborne) issues.push({ kind: "float", id, y: +p.y.toFixed(3), surface: +gy.toFixed(3), over: hit.object.name });
		}
		for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) {
			if (d.stateOf?.(ids[i])?.airborne || d.stateOf?.(ids[j])?.airborne) continue; // mid-hop
			const A = P[ids[i]], B = P[ids[j]];
			const dxz = Math.hypot(A.x - B.x, A.z - B.z), dy = Math.abs(A.y - B.y);
			if (dxz < 2 * r * 0.75 && dy < 0.08) issues.push({ kind: dy > 0.02 ? "stacked" : "overlap", a: ids[i], b: ids[j], dist: +dxz.toFixed(3), dy: +dy.toFixed(3) });
		}
		return { t, rats: ids.length, issues };
	}, { t, r: opt.radius, sinkTol: opt.sinkTol, floatTol: opt.floatTol }));
}
await browser.close();
server.close();
const uniqWarnings = [...new Set(warnings)];
// intentional exceptions, e.g. the napper sinks into its soft towel: --allow "id:kind,id:kind"
const allow = new Set(String(opt.allow || "").split(",").filter(Boolean));
for (const s of samples) if (s.issues) s.issues = s.issues.filter((i) => !allow.has(`${i.id}:${i.kind}`));
const issueCount = samples.reduce((n, s) => n + (s.issues?.length || 0), 0);
const fail = !ready || uniqWarnings.length > 0 || issueCount > 0 || errors.some((e) => e.startsWith("pageerror"));
console.log(JSON.stringify({ pass: !fail, ready, directorWarnings: uniqWarnings, errors: errors.slice(0, 10), samples }, null, 1));
process.exit(fail ? 1 : 0);
