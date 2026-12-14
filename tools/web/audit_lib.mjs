// Shared harness for the QA audit (tools/web/audit.mjs) and probes: static server over a repo root,
// SwiftShader Chromium, kitchen page load. Usage: const h = await openKitchen({root, query, w, h});
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

export const repoRoot = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".glb": "model/gltf-binary", ".hdr": "application/octet-stream", ".exr": "application/octet-stream", ".ktx2": "image/ktx2", ".wasm": "application/wasm" };

// /__qa/<file> is always served from THIS checkout's tools/web (so the audit runs on another branch's worktree)
const qaDir = path.join(repoRoot, "tools/web");
export async function serve(root = repoRoot) {
	const server = http.createServer((req, res) => {
		const pn = decodeURIComponent(new URL(req.url, "http://x").pathname);
		let f = pn.startsWith("/__qa/") ? path.join(qaDir, pn.slice(6)) : path.join(root, pn);
		if (pn.startsWith("/__qa/") && f.startsWith(qaDir) && fs.existsSync(f)) { res.writeHead(200, { "content-type": "text/javascript" }); return fs.createReadStream(f).pipe(res); }
		if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, "index.html");
		if (!f.startsWith(root) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
		res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
		fs.createReadStream(f).pipe(res);
	});
	await new Promise((r) => server.listen(0, r));
	return { server, base: `http://127.0.0.1:${server.address().port}` };
}

export async function openKitchen({ root = repoRoot, query = "", w = 800, h = 500, timeout = 900000 } = {}) {
	const { server, base } = await serve(root);
	const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
	const page = await browser.newPage({ viewport: { width: w, height: h } });
	const log = { warnings: [], errors: [], load: null };
	page.on("console", (m) => {
		const t = m.text();
		if (/\[director\]/.test(t)) log.warnings.push(t.slice(0, 300));
		else if (/^\[load\]/.test(t)) log.load = t.slice(0, 400);
		else if (m.type() === "error" && !/Failed to load resource/.test(t)) log.errors.push(t.slice(0, 300));
	});
	page.on("pageerror", (e) => log.errors.push("pageerror: " + e.message));
	// bytes over the wire (SPEC §25a budget): every response body, by URL
	const net = { bytes: 0, byUrl: {}, repeats: {} };
	const cdp = await page.context().newCDPSession(page);
	await cdp.send("Network.enable");
	const urls = {};
	cdp.on("Network.responseReceived", (e) => { urls[e.requestId] = e.response.url; });
	cdp.on("Network.loadingFinished", (e) => { const u = (urls[e.requestId] || "?").replace(/^https?:\/\/127\.0\.0\.1:\d+/, ""); if (net.byUrl[u] != null) { net.repeats[u] = (net.repeats[u] || 1) + 1; net.byUrl[u] = Math.max(net.byUrl[u], e.encodedDataLength); } else net.byUrl[u] = e.encodedDataLength; net.bytes = Object.values(net.byUrl).reduce((a, b) => a + b, 0); });
	const t0 = Date.now();
	await page.goto(`${base}/kitchen.html?${query}`, { waitUntil: "load" });
	let ready = true;
	try { await page.waitForFunction(() => window.__ready === true, null, { timeout, polling: 500 }); } catch { ready = false; }
	const shot = async (fmt = "png", quality = 85) => Buffer.from((await cdp.send("Page.captureScreenshot", { format: fmt, ...(fmt === "jpeg" ? { quality } : {}) })).data, "base64");
	return { server, base, browser, page, log, net, cdp, ready, loadMs: Date.now() - t0, shot, async close() { await browser.close(); server.close(); } };
}
