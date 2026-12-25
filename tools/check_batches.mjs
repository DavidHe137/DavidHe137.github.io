// Is what the batches draw what is there? The page draws most things through src/engine/gpu_batch.js; every other check
// (tools/stage_daemon.mjs) runs with it switched off, so a fault in the batching was nobody's to find: one day the egg bowl
// was drawn as a heap of noodles (a search tree had re-sorted the triangles of a shared index, 1.5 s after the start).
//   node tools/check_batches.mjs [--bundle 1] [--times 2,45,84,...] [--live 6] [--out dir] [--without WEBGL_multi_draw,EXT_color_buffer_float (as on a phone that lacks them)]
// Loads the page as a visitor gets it, lets it live for a while, then at each time draws every view twice, once
// through the batches and once every object by itself, and compares the two pictures. Fails on a difference, a GL
// error or a page error. Several pages side by side (--pages 3).
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), ".."), o = { bundle: 1, times: "3,30,52,84,110,140,186,226,262,300,330,346", live: 6, out: "", pages: 3, plant: "", script: "", without: "" }; // (script: another bundle to load in place of dist/kitchen.js)
const A = process.argv.slice(2); for (let i = 0; i < A.length; i += 2) { const k = A[i].slice(2); o[k] = typeof o[k] === "number" ? +A[i + 1] : A[i + 1]; }
const VIEWS = [[[0, 1.62, 0.95], [0, 0.95, -0.3], 50], [[0.9, 1.25, 0.35], [0.85, 0.95, -0.35], 42], [[-0.6, 1.25, 0.35], [-0.6, 0.95, -0.3], 42]];
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".css": "text/css" };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(new URL(q.url, "http://x").pathname)); fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" }); r.end(b); }); }).listen(0);
await new Promise((r) => srv.once("listening", r));
const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const nm = path.join(root, "tools/node_modules"), faults = [], all = String(o.times).split(",").map(Number); let shots = 0;
await Promise.all([...Array(o.pages)].map(async (_, n) => {
	const times = all.filter((_, i) => i % o.pages === n); if (!times.length) return;
	const p = await (await b.newContext({ viewport: { width: 480, height: 300 } })).newPage(), gl = new Set(); if (o.without) await p.addInitScript((names) => { const get = WebGL2RenderingContext.prototype.getExtension, all = WebGL2RenderingContext.prototype.getSupportedExtensions; WebGL2RenderingContext.prototype.getExtension = function (n) { return names.includes(n) ? null : get.call(this, n); }; WebGL2RenderingContext.prototype.getSupportedExtensions = function () { return all.call(this).filter((n) => !names.includes(n)); }; }, o.without.split(","));
	p.on("console", (m) => { if (/GL_INVALID|GL_OUT/.test(m.text())) gl.add(m.text().replace(/^.*?GL_/, "GL_")); }); p.on("pageerror", (e) => gl.add("page error: " + e.message));
	await p.route("https://fonts.g*/**", (r) => r.abort()); await p.route("https://cdn.jsdelivr.net/**", (r) => r.fulfill({ contentType: "text/javascript", headers: { "access-control-allow-origin": "*" }, body: fs.readFileSync(path.join(nm, new URL(r.request().url()).pathname.replace(/^\/npm\//, "").replace(/@[\d.]+/, ""))) }));
	if (o.script) await p.route("**/dist/kitchen.js", (r) => r.fulfill({ contentType: "text/javascript", body: fs.readFileSync(o.script) }));
	await p.goto(`http://localhost:${srv.address().port}/kitchen.html?nointro=1&dynres=0&noiseframe=1&${o.bundle ? "bundle=1" : "dev=1"}`, { waitUntil: "commit" });
	await p.waitForFunction(() => window.__ready === true, null, { timeout: 110000, polling: 100 });
	if (o.plant === "sort") await p.evaluate(() => { __engine.scene.traverse((x) => { const g = x.userData.gpuBatch && x.geometry; if (!g || !/dishes/.test(x.name) || !g.index) return; const a = g.index.array, k = 30000; const c = a.slice(0, k); a.copyWithin(0, k, a.length); a.set(c, a.length - k); g.index.needsUpdate = true; }); }); // (a planted fault: the check must find it)
	await p.waitForTimeout(o.live * 1000);
	for (const t of times) {
		const R = await p.evaluate(async ([t, VIEWS]) => {
			const E = window.__engine, S = E.scene, P = E.post, G = E.renderer.getContext(), cam = E.camera; await window.__seek(t, 1);
			const B = []; S.traverse((x) => { if (x.userData.gpuBatch) B.push(x); });
			const src = B.flatMap((x) => x.userData.inst).filter((i) => !i[4]).map((i) => i[0]), pic = () => { P.frame = 0; P.render(); P.frame = 0; P.render(); const w = G.drawingBufferWidth, h = G.drawingBufferHeight, a = new Uint8Array(w * h * 4); G.readPixels(0, 0, w, h, G.RGBA, G.UNSIGNED_BYTE, a); return { a, w, h }; }, out = [];
			const pre = P.preRender; P.preRender = null; // (batches and contact shade as the last frame left them: the shade is drawn from the batches)
			const keep = [cam.position.clone(), cam.quaternion.clone(), cam.fov];
			for (const [k, [pos, at, fov]] of VIEWS.entries()) {
				cam.position.set(...pos); cam.fov = fov; cam.updateProjectionMatrix(); cam.lookAt(...at); cam.updateMatrixWorld(true);
				const one = pic(); for (const x of src) x.layers.set(0); const two = pic(); for (const x of src) x.layers.set(30); // (HIDDEN_LAYER)
				let n = 0, sx = 0, sy = 0; const { w, h } = one;
				for (let i = 0; i < w * h; i++) { const d = Math.max(Math.abs(one.a[i * 4] - two.a[i * 4]), Math.abs(one.a[i * 4 + 1] - two.a[i * 4 + 1]), Math.abs(one.a[i * 4 + 2] - two.a[i * 4 + 2])); if (d > 40) { n++; sx += i % w; sy += h - 1 - Math.floor(i / w); } }
				const png = (x) => { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"), im = g.createImageData(w, h); for (let y = 0; y < h; y++) im.data.set(x.a.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4); for (let i = 3; i < im.data.length; i += 4) im.data[i] = 255; g.putImageData(im, 0, 0); return c.toDataURL("image/jpeg", 0.85); };
				out.push({ view: k, n, at: n ? [Math.round(sx / n), Math.round(sy / n)] : null, a: n > 60 ? png(one) : null, b: n > 60 ? png(two) : null });
			}
			cam.position.copy(keep[0]); cam.quaternion.copy(keep[1]); cam.fov = keep[2]; cam.updateProjectionMatrix(); P.preRender = pre;
			return out;
		}, [t, VIEWS]);
		for (const r of R) { shots++; if (r.n > 60) { faults.push(`${t} s, view ${r.view}: ${r.n} pixels differ about (${r.at})`); if (o.out) for (const s of "ab") fs.writeFileSync(path.join(o.out, `batch_${t}_${r.view}_${s}.jpg`), Buffer.from(r[s].split(",")[1], "base64")); } }
	}
	for (const g of gl) faults.push(g);
}));
await b.close(); srv.close();
console.log(faults.length ? [...new Set(faults)].join("\n") : `the batches draw what is there: ${shots} pictures compared, no GL errors`); process.exit(faults.length ? 1 : 0);
