// "Bake the look" FROM THE ENGINE ITSELF (assets track, SPEC §25b): render each kitchen lightmap group with its real
// three.js materials (albedo maps, normal maps, lightmap, realtime pendants + shadows, IBL; specular as seen from the
// default camera) rasterised in UV2 space (assets/build/kitchen_uv2.glb from tools/kitchen_uv2.mjs), read it back,
// dilate and encode it. This matches the CURRENT look exactly (a Cycles look bake disagreed with the engine's
// lightmap + realtime + IBL mix: brick read orange instead of cream).
//   node tools/look_bake_three.mjs [--size 2048] [--scale 3.0] [--cam default] [--t 30] [--q 80] [--ss 1]
// Output: assets/build/look/web/look_<g>.webp (sRGB(radiance/scale), dilated), look_web.json {radiance_scale, groups,
// uv: "TEXCOORD_2"}. Then: node tools/kitchen_diet.mjs --in assets/build/kitchen_uv2.glb --uv TEXCOORD_2
// Not in the bake (screen-space, engine adds or drops them): GTAO, contact shadows, DOF, bloom, rats, dyn_* props.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(new URL("./package.json", import.meta.url).pathname);
const { chromium } = require("playwright");
const sharp = require("sharp");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { size: 2048, scale: 3.0, cam: "default", t: 30, q: 80, ss: 1, groups: "room,wall,counter,cabinets", timeout: 400000 };
const a = process.argv.slice(2); for (let i = 0; i < a.length; i += 2) { const k = a[i].replace(/^--/, ""); opt[k] = typeof opt[k] === "number" ? Number(a[i + 1]) : a[i + 1]; }
const OUT = path.join(root, "assets/build/look/web"); fs.mkdirSync(OUT, { recursive: true });

const swaps = { "/assets/models/kitchen.glb": "/assets/build/kitchen_uv2.glb" };
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".webp": "image/webp", ".glb": "model/gltf-binary", ".hdr": "application/octet-stream" };
const server = http.createServer((req, res) => {
	let p = decodeURIComponent(new URL(req.url, "http://x").pathname); p = swaps[p] || p;
	const f = path.join(root, p);
	if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
page.on("pageerror", (e) => console.error("pageerror", e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/kitchen.html?cam=${opt.cam}&t=${opt.t}&quality=high&batch=0&render=full`, { timeout: opt.timeout });
await page.waitForFunction(() => window.__ready === true, null, { timeout: opt.timeout, polling: 500 });
await page.evaluate((t) => window.__seek?.(t, 8), opt.t);

const prevReport = (() => { try { return JSON.parse(fs.readFileSync(path.join(OUT, "look_web.json"), "utf8")); } catch { return null; } })();
const report = { radiance_scale: opt.scale, encoding: "sRGB(radiance / radiance_scale)", uv: "TEXCOORD_2", source: "three.js engine materials rendered in UV space", groups: {} };
for (const g of opt.groups.split(",")) {
	const S = opt.size * opt.ss;
	const res = await page.evaluate(({ g, S, scale }) => {
		const { THREE, scene, renderer, camera } = window.__engine;
		const mesh = scene.getObjectByName(`kitchen_${g}`);
		if (!mesh) return { error: "no mesh" };
		const meshes = []; mesh.traverse((o) => { if (o.isMesh) meshes.push(o); });
		// hide rats + moving props for the shadow maps; bake layer 7 = only this group (+ all lights)
		const hidden = [];
		scene.traverse((o) => { if ((o.isSkinnedMesh || /^dyn_|^obj_|^rat|^fx_|steam|kettle/i.test(o.name)) && o.visible) { o.visible = false; hidden.push(o); } });
		const L = 7, lights = [];
		scene.traverse((o) => { if (o.isLight) { o.layers.enable(L); lights.push(o); } });
		const saved = [];
		for (const m of meshes) {
			const geo = m.geometry;
			if (!geo.attributes.uv2) return { error: "no uv2 on " + m.name };
			geo.setAttribute("bakeUV", geo.attributes.uv2);
			const mats = Array.isArray(m.material) ? m.material : [m.material];
			const baked = mats.map((src) => {
				const b = src.clone();
				const prev = src.onBeforeCompile, prevKey = src.customProgramCacheKey?.bind(src);
				b.onBeforeCompile = (sh, r) => {
					if (prev && prev !== THREE.Material.prototype.onBeforeCompile) prev.call(b, sh, r);
					sh.vertexShader = "attribute vec2 bakeUV;\n" + sh.vertexShader.replace(/}\s*$/, "\tgl_Position = vec4(bakeUV.x * 2.0 - 1.0, 1.0 - bakeUV.y * 2.0, 0.0, 1.0);\n}");
					sh.fragmentShader = sh.fragmentShader.replace(/}\s*$/, "\tgl_FragColor.a = 1.0;\n}");
				};
				b.customProgramCacheKey = () => "uvbake|" + (prevKey ? prevKey() : "");
				b.side = THREE.DoubleSide; b.depthTest = false; b.depthWrite = false; b.transparent = false; b.blending = THREE.NoBlending;
				return b;
			});
			saved.push([m, m.material, m.frustumCulled]);
			m.material = Array.isArray(m.material) ? baked : baked[0];
			m.frustumCulled = false; m.layers.enable(L);
		}
		const rt = new THREE.WebGLRenderTarget(S, S, { type: THREE.FloatType, depthBuffer: false });
		const prevLayers = camera.layers.mask, prevRT = renderer.getRenderTarget(), prevClear = renderer.getClearColor(new THREE.Color()), prevAlpha = renderer.getClearAlpha();
		const prevAuto = renderer.shadowMap.autoUpdate;
		const sc = window.__engine.post?.shadowCache, scOn = sc?.enabled; if (sc) sc.enabled = false; // its cached map held rat shadows
		camera.layers.set(L);
		renderer.shadowMap.autoUpdate = true; renderer.shadowMap.needsUpdate = true;
		for (const l of lights) if (l.shadow) l.shadow.needsUpdate = true; // per-light autoUpdate is off in the engine
		renderer.setRenderTarget(rt); renderer.setClearColor(0x000000, 0); renderer.clear();
		renderer.render(scene, camera);
		const px = new Float32Array(S * S * 4);
		renderer.readRenderTargetPixels(rt, 0, 0, S, S, px);
		// restore
		renderer.setRenderTarget(prevRT); renderer.setClearColor(prevClear, prevAlpha); camera.layers.mask = prevLayers; renderer.shadowMap.autoUpdate = prevAuto; if (sc) sc.enabled = scOn;
		for (const [m, mat, fc] of saved) { m.material = mat; m.frustumCulled = fc; m.layers.disable(L); }
		for (const l of lights) l.layers.disable(L);
		for (const o of hidden) o.visible = true;
		rt.dispose();
		// encode: sRGB(rad/scale) 8-bit + coverage alpha, rows flipped to top-down (v = 0 at the top)
		const u8 = new Uint8Array(S * S * 4); let nan = 0, cov = 0, clip = 0;
		const enc = (x) => { x = Math.min(1, Math.max(0, x / scale)); return Math.round(255 * (x <= 0.0031308 ? x * 12.92 : 1.055 * Math.pow(x, 1 / 2.4) - 0.055)); };
		for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
			const i = ((S - 1 - y) * S + x) * 4, o = (y * S + x) * 4;
			if (px[i + 3] < 0.5) continue;
			let r = px[i], gg = px[i + 1], b = px[i + 2];
			if (!(r >= 0 && gg >= 0 && b >= 0 && r < 1e4 && gg < 1e4 && b < 1e4)) { nan++; continue; }
			if (Math.max(r, gg, b) > scale) clip++;
			u8[o] = enc(r); u8[o + 1] = enc(gg); u8[o + 2] = enc(b); u8[o + 3] = 255; cov++;
		}
		let s = ""; const CH = 0x8000; for (let i = 0; i < u8.length; i += CH) s += String.fromCharCode.apply(null, u8.subarray(i, i + CH));
		return { b64: btoa(s), nan, coverage: cov / (S * S), clipped: clip / Math.max(1, cov) };
	}, { g, S, scale: opt.scale });
	if (res.error) { console.error(g, res.error); continue; }
	let img = Buffer.from(res.b64, "base64");
	// dilate covered texels outward (bilinear / mip safety), 24 rounds, 8-neighbour average
	const W = S, cov = new Uint8Array(W * W); for (let i = 0; i < W * W; i++) cov[i] = img[i * 4 + 3] > 0 ? 1 : 0;
	for (let it = 0; it < 24; it++) {
		const grow = [];
		for (let y = 0; y < W; y++) for (let x = 0; x < W; x++) {
			const i = y * W + x; if (cov[i]) continue;
			let r = 0, gg = 0, b = 0, n = 0;
			for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const yy = y + dy, xx = x + dx; if (yy < 0 || xx < 0 || yy >= W || xx >= W) continue; const j = yy * W + xx; if (cov[j]) { r += img[j * 4]; gg += img[j * 4 + 1]; b += img[j * 4 + 2]; n++; } }
			if (n) grow.push([i, r / n, gg / n, b / n]);
		}
		if (!grow.length) break;
		for (const [i, r, gg, b] of grow) { img[i * 4] = r; img[i * 4 + 1] = gg; img[i * 4 + 2] = b; cov[i] = 1; }
	}
	let sh = sharp(img, { raw: { width: S, height: S, channels: 4 } }).removeAlpha();
	if (opt.ss > 1) sh = sh.resize(opt.size, opt.size, { kernel: "lanczos3" });
	const out = path.join(OUT, `look_${g}.webp`);
	await sh.webp({ quality: opt.q, effort: 6, smartSubsample: true }).toFile(out);
	await sharp(img, { raw: { width: S, height: S, channels: 4 } }).removeAlpha().png().toFile(path.join(root, "assets/build/look", `three_${g}.png`));
	report.groups[g] = { size: opt.size, bytes: fs.statSync(out).size, coverage: +res.coverage.toFixed(3), clipped: +res.clipped.toFixed(5), nan: res.nan };
	console.log(g, JSON.stringify(report.groups[g]));
}
// a partial re-bake (--groups) keeps the other groups' entries (same scale + uv only)
if (prevReport && prevReport.radiance_scale === report.radiance_scale && prevReport.uv === report.uv) report.groups = { ...prevReport.groups, ...report.groups };
fs.writeFileSync(path.join(OUT, "look_web.json"), JSON.stringify(report, null, 1));
await browser.close(); server.close();
