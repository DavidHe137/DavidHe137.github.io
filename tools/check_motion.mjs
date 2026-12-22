// Motion checker: plays the cycle through once and looks for things a still picture does not show:
//   (1) objects that jump: more than --jump cm in 0.05 s (a tool or a tomato switching from the counter to a paw)
//   (2) rats that spin: more than --turn degrees per second while on the spot
//   (3) rats that jump: more than --root m/s outside a hop
// Needs a fresh bake (tools/bake_cycle.mjs). About a minute.
//
// Usage: node tools/check_motion.mjs [--jump 14] [--turn 560] [--root 1.1] [--port <running server>]
// Exit code 1 when anything is over a limit. Thrown things (a path of their own) and what is out of sight are left out.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { jump: 14, turn: 560, root: 1.1, port: 0 };
for (let a = process.argv.slice(2), i = 0; i < a.length; i += 2) opt[a[i].replace(/^--/, "")] = Number(a[i + 1]);
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".wasm": "application/wasm" };
const server = http.createServer((req, res) => {
	const f = path.join(root, decodeURIComponent(new URL(req.url, "http://x").pathname));
	if (!f.startsWith(root + path.sep) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
let bad = 0;
try {
	const page = await browser.newPage({ viewport: { width: 320, height: 200 } });
	await page.goto(`http://127.0.0.1:${opt.port || server.address().port}/kitchen.html?t=0&batch=0&still=1&quality=low&nointro=1&dynres=0&post=0`, { waitUntil: "load" });
	await page.waitForFunction(() => window.__ready === true, null, { timeout: 300000, polling: 250 });
	if (!(await page.evaluate(() => window.__engine.director.bake.active))) console.error("note: the bake is stale for this plan; bake first.");
	const r = await page.evaluate((opt) => {
		window.requestAnimationFrame = () => 0;
		const e = window.__engine, d = e.director, V = e.THREE.Vector3, dt = 0.05, P = {}, Y = {}, O = {}, seen = {}, out = { jump: [], turn: [], root: [] }, open = {};
		const segAt = (id, t) => d.schedule.segments[id].find((g) => t >= g.t0 && t < g.t1);
		const ivAt = (k, t) => { let v = null; for (const x of d.schedule.objects[k] || []) if (x.t0 <= t) v = x; return v; };
		const note = (kind, id, t, v, text) => { // the worst moment of one spell
			const k = kind + id, o = open[k];
			if (o && t - o.t1 < 0.3) { o.t1 = t; if (v > o.v) { o.v = v; o.t = t; } return; }
			out[kind].push((open[k] = { id, t, t1: t, v, text }));
		};
		const shows = (n) => { let any = false; n.traverseVisible((c) => { if (c.isMesh && !c.material?.isShadowMaterial) any = true; }); return any && n.visible; };
		d.setTime(0);
		for (let f = 1, t; (t = f * dt) < d.duration - dt; f++) {
			d.update(dt);
			for (const id in d.ratObjects) {
				const o = d.ratObjects[id], g = segAt(id, t), p0 = P[id], y0 = Y[id];
				P[id] = o.position.clone(); Y[id] = o.rotation.y;
				if (!p0 || !g || g.kind === "hop" || segAt(id, t - dt)?.kind === "hop") continue;
				const v = o.position.distanceTo(p0) / dt, w = (Math.abs(Math.atan2(Math.sin(o.rotation.y - y0), Math.cos(o.rotation.y - y0))) / dt) * 57.3;
				if (v > opt.root) note("root", id, t, v, `${g.clip}, ${g.src}`);
				if (w > opt.turn && g.kind !== "walk") note("turn", id, t, w, `${g.clip}, ${g.src}`);
			}
			for (const k in d.objects) {
				const h = d.objects[k].holder;
				if (!h) continue;
				const q = h.getWorldPosition(new V()), q0 = O[k], was = seen[k], now = shows(h), iv = ivAt(k, t);
				O[k] = q; seen[k] = now;
				if (!q0 || !was || !now || !iv || iv.mode === "path" || iv.mode === "in") continue; // (a thing in another goes where that goes)
				const m = q.distanceTo(q0) * 100;
				if (m > opt.jump) note("jump", k, t, m, `${ivAt(k, t - dt)?.mode} > ${iv.mode}${iv.rat ? " " + iv.rat : ""}`);
			}
		}
		return out;
	}, opt);
	for (const [k, title, unit, lim] of [["jump", "objects that jump", "cm in 0.05 s", opt.jump], ["turn", "rats that spin on the spot", "deg/s", opt.turn], ["root", "rats that jump", "m/s", opt.root]]) {
		const L = r[k].sort((a, b) => b.v - a.v);
		console.log(`${title} (over ${lim} ${unit}): ${L.length}${L.length ? "" : " ok"}`);
		for (const o of L.slice(0, 12)) console.log(`  ${o.id} at ${o.t.toFixed(2)} s: ${o.v.toFixed(k === "root" ? 2 : 0)} ${unit} (${o.text})`);
		bad += L.length;
	}
	// the picture keeps the window's shape, on a phone held upright too (it was stretched to 1:1 for months)
	for (const [w, h] of [[390, 664], [768, 1024], [844, 390]]) {
		await page.setViewportSize({ width: w, height: h });
		await page.waitForFunction((w) => innerWidth === w, w);
		await page.waitForTimeout(700); // the resize event
		const got = await page.evaluate(async () => { const c = window.__engine.camera, { CameraRig } = await import("/src/engine/camera.js"); for (let i = 0; i < 3; i++) CameraRig.active.update(0.016); const e = c.projectionMatrix.elements; return e[5] / e[0]; });
		const off = Math.abs(got / (w / h) - 1) > 0.01;
		console.log(`picture at ${w}x${h}: ${got.toFixed(3)} wide per high, window ${(w / h).toFixed(3)}${off ? " STRETCHED" : " ok"}`);
		if (off) bad++;
	}
} finally { await browser.close(); server.close(); }
process.exit(bad ? 1 : 0);
