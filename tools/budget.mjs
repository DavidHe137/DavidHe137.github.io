// Transfer budget audit (SPEC §25a: <= 5 MB for the whole kitchen page, JS included).
// Usage:
//   node tools/budget.mjs ["/kitchen.html?render=lean"] [--swap /assets/a.glb=/assets/b.glb,...] [--wait 8000] [--timeout 240000] [--top 25] [--json out.json] [--limit 5]
// Serves the repo root (gzip for text types, like GitHub Pages), loads the page in headless Chromium, waits for
// window.__ready (+ --wait ms so lazy loads land), then sums every response the page received via CDP
// Network.loadingFinished.encodedDataLength (bytes on the wire, headers included; CDN requests counted too).
// Headers: cache-control max-age=600 (as GitHub Pages), so the engine's prefetch + loader reuse the cache; duplicates are flagged.
// Exit code 1 if the total exceeds --limit MB (default 5). Also prints per-type and per-origin subtotals.
import http from "node:http";
import zlib from "node:zlib";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const args = process.argv.slice(2);
const urlPath = args[0] && !args[0].startsWith("--") ? args.shift() : "/kitchen.html";
const opt = { wait: 8000, timeout: 240000, top: 25, limit: 5, json: "", swap: "", w: 1280, h: 800 };
for (let i = 0; i < args.length; i += 2) { const k = args[i].replace(/^--/, ""); opt[k] = ["json", "swap"].includes(k) ? args[i + 1] : Number(args[i + 1]); }
const swaps = Object.fromEntries(opt.swap.split(",").filter(Boolean).map((s) => s.split("=")));

const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".avif": "image/avif", ".glb": "model/gltf-binary", ".bin": "application/octet-stream", ".hdr": "application/octet-stream", ".ktx2": "image/ktx2", ".wasm": "application/wasm", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".mp3": "audio/mpeg", ".txt": "text/plain" };
// GitHub Pages gzips these (checked 2026-12-14 with curl: .glb and .hdr come back content-encoding: gzip; .webp/.png do not).
const gz = new Set([".html", ".js", ".mjs", ".json", ".css", ".svg", ".txt", ".glb", ".hdr", ".bin", ".wasm"]);
const server = http.createServer((req, res) => {
	let p = decodeURIComponent(new URL(req.url, "http://x").pathname);
	p = swaps[p] || p;
	let f = path.join(root, p);
	if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, "index.html");
	if (!f.startsWith(root) || !fs.existsSync(f)) { res.writeHead(404); return res.end("404"); }
	const ext = path.extname(f);
	const h = { "content-type": types[ext] || "application/octet-stream", "cache-control": "max-age=600" };
	if (gz.has(ext) && /gzip/.test(req.headers["accept-encoding"] || "")) {
		res.writeHead(200, { ...h, "content-encoding": "gzip" });
		return res.end(zlib.gzipSync(fs.readFileSync(f), { level: 6 }));
	}
	res.writeHead(200, h);
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const base = `http://127.0.0.1:${server.address().port}`;

const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const page = await browser.newPage({ viewport: { width: opt.w, height: opt.h } });
const cdp = await page.context().newCDPSession(page);
await cdp.send("Network.enable");
const reqs = new Map();
cdp.on("Network.requestWillBeSent", (e) => reqs.set(e.requestId, { url: e.request.url, type: e.type }));
cdp.on("Network.responseReceived", (e) => { const r = reqs.get(e.requestId); if (r) { r.status = e.response.status; r.mime = e.response.mimeType; } });
cdp.on("Network.loadingFinished", (e) => { const r = reqs.get(e.requestId); if (r) r.bytes = e.encodedDataLength; });
cdp.on("Network.loadingFailed", (e) => { const r = reqs.get(e.requestId); if (r) r.failed = e.errorText; });
const t0 = Date.now();
await page.goto(base + urlPath, { waitUntil: "load", timeout: opt.timeout });
let ready = false;
try { await page.waitForFunction(() => window.__ready === true, null, { timeout: opt.timeout, polling: 250 }); ready = true; } catch {}
const readyMs = Date.now() - t0;
await page.waitForTimeout(opt.wait);
await browser.close();
server.close();

const rows = [...reqs.values()].filter((r) => r.bytes > 0 && !r.url.startsWith("data:")).map((r) => {
	const u = new URL(r.url);
	const name = u.origin === base ? u.pathname : u.host + u.pathname;
	const ext = (path.extname(u.pathname) || "(none)").toLowerCase();
	return { name, ext, bytes: r.bytes, status: r.status, local: u.origin === base };
});
rows.sort((a, b) => b.bytes - a.bytes);
const total = rows.reduce((s, r) => s + r.bytes, 0);
const by = (key) => Object.entries(rows.reduce((m, r) => ((m[key(r)] = (m[key(r)] || 0) + r.bytes), m), {})).sort((a, b) => b[1] - a[1]);
const uniq = new Map(); for (const r of rows) uniq.set(r.name, Math.max(uniq.get(r.name) || 0, r.bytes));
const uniqueTotal = [...uniq.values()].reduce((s, b) => s + b, 0);
const dups = rows.length - uniq.size;
const MB = (b) => (b / 1e6).toFixed(3).padStart(7) + " MB";
console.log(`page ${urlPath}  ready=${ready} in ${readyMs} ms  requests=${rows.length}`);
console.log(`TOTAL ${MB(total)}  (limit ${opt.limit} MB) ${total <= opt.limit * 1e6 ? "OK" : "OVER"}`);
console.log(`unique URLs ${MB(uniqueTotal)}${dups ? `  (${dups} duplicate fetches: a prefetch not hitting cache?)` : ""}`);
console.log("\nby type:"); for (const [k, v] of by((r) => r.ext)) console.log(`  ${k.padEnd(8)} ${MB(v)}`);
console.log("by origin:"); for (const [k, v] of by((r) => (r.local ? "local" : r.name.split("/")[0]))) console.log(`  ${k.padEnd(24)} ${MB(v)}`);
console.log(`\ntop ${opt.top}:`); for (const r of rows.slice(0, opt.top)) console.log(`  ${MB(r.bytes)}  ${r.name}${r.status && r.status !== 200 ? ` [${r.status}]` : ""}`);
const failed = [...reqs.values()].filter((r) => r.failed || (r.status && r.status >= 400));
if (failed.length) { console.log("\nfailed / 4xx:"); for (const r of failed) console.log(`  ${r.status || ""} ${r.failed || ""} ${r.url}`); }
if (opt.json) fs.writeFileSync(opt.json, JSON.stringify({ page: urlPath, ready, readyMs, total, uniqueTotal, rows }, null, 1));
process.exit(total <= opt.limit * 1e6 ? 0 : 1);
