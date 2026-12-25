// Where the time goes, by function: a CPU profile of the page with readable names (src/, not the bundle).
//   node tools/profile_page.mjs [--secs 8] [--settle 3] [--w 640 --h 400] [--url "/kitchen.html?dev=1&nointro=1"]   ms per frame, running
//   node tools/profile_page.mjs --boot 1 [--out boot.json]                                                         ms in all, from the click to ready
//   node tools/profile_tree.mjs boot.json [least ms] [depth]                                                       the same as a call tree
// "(program)" is the browser itself: here mostly the software renderer. Everything else is our script and three.js.
import http from "node:http"; import zlib from "node:zlib"; import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
const require = createRequire(import.meta.url); const { chromium } = require("playwright");
const o = { url: "/kitchen.html?dev=1&nointro=1", secs: 8, w: 640, h: 400, boot: 0, top: 45, out: "", root: path.resolve(path.dirname(new URL(import.meta.url).pathname), ".."), settle: 3, tree: 0 };
const a = process.argv.slice(2); for (let i = 0; i < a.length; i += 2) { const k = a[i].slice(2); o[k] = typeof o[k] === "number" ? +a[i + 1] : a[i + 1]; }
const root = o.root; const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".webp": "image/webp" };
const server = http.createServer((q, r) => { let p = decodeURIComponent(new URL(q.url, "http://x").pathname); const f = path.join(root, p); fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream", "cache-control": "max-age=600" }); r.end(b); }); }).listen(0);
await new Promise((r) => server.once("listening", r)); const port = server.address().port;
const b = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist", "--enable-unsafe-swiftshader"] });
const pg = await (await b.newContext({ viewport: { width: o.w, height: o.h } })).newPage();
const nm = path.join(path.dirname(new URL(import.meta.url).pathname), "node_modules/");
await pg.route("https://cdn.jsdelivr.net/**", (rt) => { const u = new URL(rt.request().url()).pathname; const f = nm + u.replace(/^\/npm\//, "").replace(/@[\d.]+/, ""); rt.fulfill({ status: 200, headers: { "access-control-allow-origin": "*" }, contentType: "text/javascript", body: fs.readFileSync(f) }); });
await pg.route("https://fonts.g*/**", (rt) => rt.abort());
pg.on("pageerror", (e) => console.log("PE", e.message));
const c = await pg.context().newCDPSession(pg); await c.send("Profiler.enable"); await c.send("Profiler.setSamplingInterval", { interval: 500 });
if (o.boot) await c.send("Profiler.start");
const t0 = Date.now(); await pg.goto(`http://localhost:${port}${o.url}`, { waitUntil: "commit" }); await pg.waitForFunction(() => window.__ready, null, { timeout: 110000, polling: 50 }); const ready = Date.now() - t0;
const st = await pg.evaluate(() => ({ load: __stats.load, boot: __stats.boot, compile: __stats.compile, calls: __stats.calls, tris: __stats.tris, quality: __stats.quality, internal: __stats.internal, gb: __stats.gpuBatch }));
console.log("ready", ready, JSON.stringify(st));
let frames = 0, dt = 0;
if (!o.boot) { await pg.waitForTimeout(o.settle * 1000); await c.send("Profiler.start"); const f0 = await pg.evaluate(() => [__frames, performance.now()]); await pg.waitForTimeout(o.secs * 1000); const f1 = await pg.evaluate(() => [__frames, performance.now()]); frames = f1[0] - f0[0]; dt = f1[1] - f0[1]; }
const { profile } = await c.send("Profiler.stop"); if (o.out) fs.writeFileSync(o.out, JSON.stringify(profile));
await b.close(); server.close();
const self = new Map(), N = new Map(profile.nodes.map((n) => [n.id, n])), par = new Map(); for (const n of profile.nodes) for (const ch of n.children || []) par.set(ch, n.id);
const key = (n) => `${n.callFrame.functionName || "(anon)"} ${n.callFrame.url.split("/").slice(-1)[0]}:${n.callFrame.lineNumber + 1}`;
const st0 = new Map(), tot = new Map(); profile.samples.forEach((id, i) => { const d = profile.timeDeltas[i] / 1000; const n = N.get(id); st0.set(key(n), (st0.get(key(n)) || 0) + d); const seen = new Set(); for (let x = id; x; x = par.get(x)) { const k = key(N.get(x)); if (!seen.has(k)) { seen.add(k); tot.set(k, (tot.get(k) || 0) + d); } } });
const div = frames || 1; if (frames) console.log(`frames ${frames} in ${dt.toFixed(0)} ms = ${(dt / frames).toFixed(1)} ms/frame`);
const show = (m, t) => { console.log("== " + t); [...m].sort((x, y) => y[1] - x[1]).slice(0, o.top).forEach(([k, v]) => console.log((v / div).toFixed(2).padStart(9), k)); };
show(st0, "self ms" + (frames ? "/frame" : "")); show(tot, "total ms" + (frames ? "/frame" : ""));
