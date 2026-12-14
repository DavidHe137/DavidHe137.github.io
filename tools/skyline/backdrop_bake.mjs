// Backdrop bake (assets track, backdrop unit; SPEC §25b). Deterministic: same repo state -> same images.
//
//   node tools/skyline/backdrop_bake.mjs [--quick] [--reuse] [--png]
//     ~3 min in SwiftShader (4 cores). --quick = low density smoke test; --reuse = re-encode the last bake (os.tmpdir cache)
//     without re-rendering; --png = also write *.debug.png next to the webps (do not commit them).
//
// Renders the REAL 3D skyline (src/world/skyline.js createSkyline, tier high, weather content/scene/skyline_weather.json =
// rain-night, t = 30 s) in headless Chromium (tools/web/backdrop_bake.html) from the default bookmark's position into
// equirectangular (azimuth, elevation) layers, each split by TRUE distance from the origin (shader patch, see the html):
//   sky    opaque, 4 px/deg, the whole angular frame
//   far    >= 950 m + the sky dome, opaque (the live render veils the farthest towers with the sky)
//   water  the river plane with its mirror pass, cut where the far city covers it
//   mid    300-950 m (bridge spans, ferries, piers)
//   near   < 300 m (Manhattan Bridge Brooklyn tower, DUMBO lamps and fire-escape lines)
//   veil   the far rain field (skyline_rainfall.js) averaged over 16 times and blurred: additive
// plus masks.webp (R/G/B = emissive far/mid/near, A = water shimmer). Writes assets/backdrop/*.webp + backdrop.json.
// Encoding (engine contract): STRAIGHT alpha, linear = srgbToLinear(texel) * radiance_scale.
// Contract and gotchas: docs/agent-notes/assets-backdrop.md. Runtime: tools/skyline/backdrop_ref.js.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require("playwright")); } catch { ({ chromium } = require("/opt/node-tools/node_modules/playwright")); }
const sharp = require("sharp");

// ------------------------------------------------------------------ parameters (SPEC §21: edit here, re-run)
const T0 = Date.now();
const QUICK = process.argv.includes("--quick");
const P = {
	t: 30,                         // skyline time (s): frozen frame for traffic/boats/trains
	quality: "high",
	bookmark: "default",           // bake origin = this bookmark's position (content/scene/engine.json)
	orbitMarginDeg: 15,            // added around the union of window-opening angles over all bookmarks
	contentPpd: QUICK ? 5 : 14,    // px per degree of the content layers (the live far pass on high is ~11-14 px/deg: skyScale 0.5)
	skyPpd: QUICK ? 2 : 4,
	stripDeg: 18,                  // azimuth width of each perspective strip before resampling
	contentElTop: 40,              // content layers are rendered up to this elevation, then cropped to what has coverage
	cropMarginDeg: 1.5,
	bands: [                       // true distance from the origin (m)
		{ name: "near", band: [0, 300] },
		{ name: "mid", band: [300, 950] },
		{ name: "far", band: [950, 1e9], withSky: true },   // opaque: sky + far city (see backdrop_bake.html)
	],
	// linear = srgbToLinear(texel) * radianceScale (engine contract). The city sits around 0.01-0.3; lamp cores above it clip.
	radianceScale: 2.0,
	emissive: { radius: 3, over: 1.6, knee: 0.15, min: 0.06 },
	water: { radius: 10, base: 0.2, gain: 1.5 },   // shimmer mask: base + gain * (L / local mean - 1)
	webp: { quality: 82, alphaQuality: 100, effort: 6, smartSubsample: true },
	maskWebp: { lossless: true, effort: 6 },
	rainVeil: { samples: QUICK ? 4 : 16, gain: 1, blur: 4, scale: 0.25, radius_m: 60 },   // time-averaged far rain field: additive layer
	maskScale: 0.5,                // masks at half the content resolution (one mask texel = one 2x2 twinkle cell)
};

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const outDir = path.join(root, "assets/backdrop");
const engine = JSON.parse(fs.readFileSync(path.join(root, "content/scene/engine.json"), "utf8"));
const geo = JSON.parse(fs.readFileSync(path.join(root, "tools/skyline/geo.json"), "utf8"));
const origin = engine.bookmarks[P.bookmark].pos;
const win = geo.window;
const WATER_Y = geo.river?.y ?? -16.14;

// angular window: every bookmark's view through the opening, from the origin's frame, plus the orbit margin
function extents() {
	let az0 = 1e9, az1 = -1e9, el0 = 1e9, el1 = -1e9;
	for (const [k, b] of Object.entries(engine.bookmarks)) {
		if (!Array.isArray(b?.pos)) continue;
		const [cx, cy, cz] = b.pos;
		if (cz <= win.glass_z + 0.05) continue;
		for (let i = 0; i <= 8; i++) for (let j = 0; j <= 8; j++) {
			const x = win.opening_x[0] + (win.opening_x[1] - win.opening_x[0]) * i / 8, y = win.opening_y[0] + (win.opening_y[1] - win.opening_y[0]) * j / 8;
			const dx = x - cx, dy = y - cy, dz = win.glass_z - cz;
			const az = Math.atan2(dx, -dz) * 180 / Math.PI, el = Math.atan2(dy, Math.hypot(dx, dz)) * 180 / Math.PI;
			az0 = Math.min(az0, az); az1 = Math.max(az1, az); el0 = Math.min(el0, el); el1 = Math.max(el1, el);
		}
	}
	const m = P.orbitMarginDeg, r = (v) => Math.round(v);
	return { az: [r(az0 - m), r(az1 + m)], el: [r(el0 - m), r(Math.min(85, el1 + m))] };
}

const ext = extents();
const cfg = {
	t: P.t, quality: P.quality, origin, waterY: WATER_Y, cropMargin: P.cropMarginDeg,
	content: { az: ext.az, el: [ext.el[0], P.contentElTop], ppd: P.contentPpd, strip: P.stripDeg },
	sky: { az: ext.az, el: ext.el, ppd: P.skyPpd, strip: P.stripDeg },
	bands: P.bands, S: P.radianceScale, rainVeil: P.rainVeil, emissive: P.emissive, water: P.water,
};
console.log("extents", JSON.stringify(ext), "origin", origin);

// ------------------------------------------------------------------ server + headless Chromium (as tools/shoot.mjs)
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".glb": "model/gltf-binary", ".webp": "image/webp", ".png": "image/png" };
const server = http.createServer((req, res) => {
	const p = decodeURIComponent(new URL(req.url, "http://x").pathname);
	const f = path.join(root, p);
	if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end("404"); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const base = `http://127.0.0.1:${server.address().port}`;
const cacheFile = path.join(os.tmpdir(), "backdrop_bake_cache.json");   // --reuse: re-encode the last bake without re-rendering
let res;
if (process.argv.includes("--reuse") && fs.existsSync(cacheFile)) res = JSON.parse(fs.readFileSync(cacheFile, "utf8"));
else {
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: 800, height: 600 }, deviceScaleFactor: 1 });
page.on("console", (m) => { if (["error", "warning"].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text())) console.log(`[page ${m.type()}]`, m.text().slice(0, 400)); });
page.on("pageerror", (e) => console.log("[pageerror]", e.message));
await page.goto(base + "/tools/web/backdrop_bake.html", { waitUntil: "load" });
await page.waitForFunction(() => window.__bakeReady === true, null, { timeout: 120000 });
res = await page.evaluate((c) => window.__bake(c), cfg);
console.log(res.log.join("\n"));
console.log(`bake ${res.ms} ms`);
await browser.close();
fs.writeFileSync(cacheFile, JSON.stringify(res));
}
server.close();

// ------------------------------------------------------------------ encode
fs.mkdirSync(outDir, { recursive: true });
const sizes = {};
async function write(name, L, opts) {
	const buf = Buffer.from(L.rgba, "base64");
	const file = `${name}.webp`;
	let img = sharp(buf, { raw: { width: L.w, height: L.h, channels: 4 } });
	if (opts.dropAlpha) img = img.removeAlpha();
	if (opts.scale) {
		L.w = Math.round(L.w * opts.scale); L.h = Math.round(L.h * opts.scale);
		const { data, info } = await img.resize(L.w, L.h, { kernel: "mitchell" }).raw().toBuffer({ resolveWithObject: true });
		img = sharp(data, { raw: { width: info.width, height: info.height, channels: info.channels } });
	}
	await img.webp(opts.webp).toFile(path.join(outDir, file));
	sizes[file] = fs.statSync(path.join(outDir, file)).size;
	if (process.argv.includes("--png")) await sharp(buf, { raw: { width: L.w, height: L.h, channels: 4 } }).png().toFile(path.join(outDir, `${name}.debug.png`));
	return file;
}
const C = res.content, D2 = (v) => +v.toFixed(4);
// one global angular frame (the sky layer's): every layer's uvRect is [u0, v0, u1, v1] inside it, u from az min (left),
// v from el min (bottom; image row 0 is the TOP, i.e. v = 1 at row 0, as a flipY texture)
const F = { az: cfg.sky.az, el: cfg.sky.el };
const uvRect = (az, el) => [D2((az[0] - F.az[0]) / (F.az[1] - F.az[0])), D2((el[0] - F.el[0]) / (F.el[1] - F.el[0])), D2((az[1] - F.az[0]) / (F.az[1] - F.az[0])), D2((el[1] - F.el[0]) / (F.el[1] - F.el[0]))];
const contentAz = cfg.content.az, contentEl = [cfg.content.el[0], +C.elTop.toFixed(3)];
const farName = P.bands[2].name;
const maskOf = { [farName]: "r", [P.bands[1].name]: "g", [P.bands[0].name]: "b", water: "a" };
const layers = [];
layers.push({
	name: "sky", file: await write("sky", res.layers.sky, { webp: { ...P.webp, quality: 70 }, dropAlpha: true }), size: [res.layers.sky.w, res.layers.sky.h],
	uvRect: uvRect(F.az, F.el), depth_m: 8500, surface: { type: "sphere", radius_m: 8500 }, blend: "opaque", masks: null, animated: null,
});
const order = [farName, "water", P.bands[1].name, P.bands[0].name];
const waterDepth = Math.round((origin[1] - WATER_Y) / Math.tan(2 * Math.PI / 180));   // ray distance to the river 2 deg below the horizon
for (const name of order) {
	const lay = res.layers[name];
	const band = P.bands.find((b) => b.name === name);
	const isWater = name === "water";
	const depth = isWater ? waterDepth : Math.round(lay.depth_median_m || (band.band[0] + Math.min(band.band[1], 3000)) / 2);
	layers.push({
		name, file: await write(name, lay, { webp: P.webp }), size: [lay.w, lay.h],
		uvRect: uvRect(contentAz, contentEl),
		depth_m: depth,
		surface: isWater ? { type: "plane_y", y_m: WATER_Y, max_dist_m: 8000 } : { type: "sphere", radius_m: depth },
		depth_band_m: band?.band ?? null,
		blend: band?.withSky ? "opaque" : "over",
		masks: { file: "masks.webp", channel: maskOf[name], meaning: isWater ? "water shimmer weight (base ripple + bright reflection streaks)" : "emissive: lit windows, lamps, bridge necklace and signal lights (0..1)" },
		animated: isWater ? "water" : "lights",
		coverage: +lay.coverage.toFixed(3),
		...(band?.withSky ? { note: "sky + far city in one opaque layer: the live render veils the most distant towers with the sky dome" } : {}),
	});
}
if (res.layers.veil) {
	const v = res.layers.veil;
	layers.push({
		name: "veil", file: await write("veil", v, { webp: { ...P.webp, quality: 75 }, dropAlpha: true, scale: P.rainVeil.scale }), size: [v.w, v.h],
		uvRect: uvRect(contentAz, contentEl), depth_m: P.rainVeil.radius_m, surface: { type: "sphere", radius_m: P.rainVeil.radius_m },
		blend: "additive", masks: null, animated: "rain",
		note: "time-averaged far rain field (skyline_rainfall.js), blurred: ADD it (out = linear + dst); the reference shader breaks it into falling streaks",
	});
}
const masksFile = await write("masks", res.masks, { webp: P.maskWebp, scale: P.maskScale });

const center = [(F.az[0] + F.az[1]) / 2, (F.el[0] + F.el[1]) / 2], D2R = Math.PI / 180;
const json = {
	_doc: "Layered skyline backdrop (SPEC §25b). Generated by tools/skyline/backdrop_bake.mjs; never hand-edit. Contract: docs/agent-notes/assets-backdrop.md. Reference runtime: tools/skyline/backdrop_ref.js.",
	version: 2,
	radiance_scale: P.radianceScale,
	encoding: "STRAIGHT (non-premultiplied) alpha. linear radiance = srgbToLinear(texel.rgb) * radiance_scale (the 3D skyline's own linear HDR units, no pre-exposure; the engine applies exposure + AgX). Load with colorSpace NoColorSpace and decode in the shader, or SRGBColorSpace and multiply by radiance_scale. Radiance above radiance_scale clips (lamp cores only). Masks are linear 0..1 (NoColorSpace), lossless.",
	projection: {
		type: "equirect",
		origin_m: origin,
		origin_from: `content/scene/engine.json bookmarks.${P.bookmark}.pos`,
		frame: { az_deg: F.az, el_deg: F.el, size_px_at_sky: [res.layers.sky.w, res.layers.sky.h] },
		look_dir: [+(Math.sin(center[0] * D2R) * Math.cos(center[1] * D2R)).toFixed(4), +Math.sin(center[1] * D2R).toFixed(4), +(-Math.cos(center[0] * D2R) * Math.cos(center[1] * D2R)).toFixed(4)],
		fov_deg: [F.az[1] - F.az[0], F.el[1] - F.el[0]],
		content_px_per_deg: P.contentPpd,
		mapping: "For a world direction d (normalised) seen from origin_m: az = atan2(d.x, -d.z), el = asin(d.y) (degrees); frame uv = ((az - az0) / (az1 - az0), (el - el0) / (el1 - el0)); layer uv = (frameUv - uvRect.xy) / (uvRect.zw - uvRect.xy). az 0 = world -Z, positive toward +X; el positive up. dir(az, el) = (sin az cos el, sin el, -cos az cos el). Linear in angle: not a pinhole image.",
		glsl: "vec2 backdropUV(vec3 d, vec4 rect, vec2 az, vec2 el) { d = normalize(d); vec2 ae = degrees(vec2(atan(d.x, -d.z), asin(clamp(d.y, -1.0, 1.0)))); vec2 f = (ae - vec2(az.x, el.x)) / vec2(az.y - az.x, el.y - el.x); return (f - rect.xy) / (rect.zw - rect.xy); }",
		screen_space_note: "For a screen-space lookup (rain.js): d = normalize(worldPosOfFragment - origin_m) for the layer you want (or the view ray for the far layers: parallax from the room is < 1 px for far/water, ~1-10 px for near at the extreme bookmarks).",
		covers: `window opening ${JSON.stringify(win.opening_x)} x ${JSON.stringify(win.opening_y)} at z ${win.glass_z} from every bookmark in front of the glass, plus ${P.orbitMarginDeg} deg orbit margin`,
	},
	source: { skyline: "assets/models/skyline.glb via src/world/skyline.js createSkyline", quality: P.quality, weather: "content/scene/skyline_weather.json (rain-night)", t: P.t, exposure: 1 },
	draw_order: layers.map((l) => l.name),
	layers,
	masks: { file: masksFile, size: [res.masks.w, res.masks.h], uvRect: uvRect(contentAz, contentEl), channels: { r: `emissive ${farName}`, g: `emissive ${P.bands[1].name}`, b: `emissive ${P.bands[0].name}`, a: "water shimmer" }, encoding: "linear 0..1, lossless, NoColorSpace" },
	params: { ...P, webp: undefined, maskWebp: undefined },
	bytes: sizes,
	total_bytes: Object.values(sizes).reduce((a, b) => a + b, 0),
};
fs.writeFileSync(path.join(outDir, "backdrop.json"), JSON.stringify(json, null, "\t") + "\n");
console.log(JSON.stringify({ sizes, total: json.total_bytes, layers: layers.map((l) => [l.name, l.size, l.depth_m, l.uvRect, l.coverage]), sky_miss: res.layers.sky.miss }, null, 0));
console.log(`total ${Date.now() - T0} ms`);
