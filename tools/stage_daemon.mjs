// A kitchen page that stays open, for writing and checking the stage script (content/scene/stage.json).
//   node tools/stage_daemon.mjs --port 8810 [--plan /content/scene/stage.json]      "ready" when up (~1 min)
//   POST /plan            body: a script (JSON), or empty: read the plan file again. Swapped in without a reload; answers its problems
//   POST /shot?out=<dir>|sheet=<file.jpg>  body: [{name, t, pos, at, fov}]: the page's own renderer, camera and shadows
//   GET  /check?t0=&t1=   everything that is wrong between two times (tools/check/stage_page.js), one line each
//   GET  /map?t=&y=0.92&out=<file.png>   the floor plan at a time: where there is room to walk, things, rats, places
//   POST /eval            body: "(d, e) => ..." with the director and the engine
//   GET  /reload          after a change to other code (stage.js, director.js and rig.js are read again by /plan). ?quick=1: when a /plan follows anyway
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
const { chromium } = createRequire("/opt/x.js")("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { port: 8810, plan: "/content/scene/stage.json", w: 1100, h: 700, q: "" };
const A = process.argv.slice(2); for (let i = 0; i < A.length; i += 2) opt[A[i].replace(/^--/, "")] = isNaN(+A[i + 1]) ? A[i + 1] : +A[i + 1];
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".wasm": "application/wasm" };
const srv = http.createServer((req, res) => {
	const url = new URL(req.url, "http://x"), f = path.join(root, decodeURIComponent(url.pathname)), v = url.searchParams.get("v");
	if (url.pathname === "/quick.json") { const j = JSON.parse(fs.readFileSync(path.join(root, opt.plan), "utf8")), all = [j, ...(j.fragments || []).map((n) => JSON.parse(fs.readFileSync(path.join(root, path.dirname(opt.plan), n), "utf8")))]; res.writeHead(200, { "content-type": "application/json", "cache-control": "no-store" }); return res.end(JSON.stringify({ ...j, fragments: [], tasks: [], ways: null, places: Object.assign({}, ...all.map((x) => x.places)), objects: all.flatMap((x) => x.objects || []) })); }
	if (v && f.startsWith(root) && fs.existsSync(f)) { res.writeHead(200, { "content-type": "text/javascript", "cache-control": "no-store" }); return res.end(fs.readFileSync(f, "utf8").replace(/from "(\.\/(?:stage|director|rig)[^"]*\.js)"/g, `from "$1?v=${v}"`)); } // fresh code of the director, also in what it imports
	 if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); } res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream", "cache-control": "no-store" }); fs.createReadStream(f).pipe(res); });
await new Promise((r) => srv.listen(0, r));
const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const p = await b.newPage({ viewport: { width: opt.w, height: opt.h } }), cdp = await p.context().newCDPSession(p);
let logs = []; p.on("console", (m) => logs.push(m.type() + ": " + m.text().slice(0, 600))); p.on("pageerror", (e) => logs.push("PAGEERROR " + e.message));
const notes = () => [...new Set(logs.filter((l) => /\[stage\]|\[director\]|PAGEERROR|^error/.test(l)))].slice(0, 80).join("\n");
let idle = false; // a quick page has nobody at work until its first /plan: whatever it was asked before that would be about another scene
async function load(quick = false) { // quick: with nobody at work yet, when a /plan follows anyway
	logs = []; idle = quick;
	await p.goto(`http://127.0.0.1:${srv.address().port}/kitchen.html?t=1&still=1&quality=low&nointro=1&dynres=0&batch=0&gpubatch=0&ways=0&plan=${encodeURIComponent(quick ? "/quick.json" : opt.plan)}${opt.q}`, { waitUntil: "load" });
	await p.waitForFunction(() => window.__ready === true, null, { timeout: 280000, polling: 200 });
	const broken = logs.find((l) => /props failed|characters failed/.test(l)); if (broken) throw new Error("the room did not load: " + broken.slice(0, 300)); // (without its props every answer would be about another room)
	await p.evaluate(async () => {
		document.getElementById("loader")?.remove(); for (const x of document.querySelectorAll("button,.hint,.home-view,header,nav")) x.style.display = "none";
		window.__cam = (await import("/src/engine/camera.js")).CameraRig;
		window.__idle = true; const P = window.__engine.post, o = P.render.bind(P); P.render = (...a) => { if (!window.__idle) o(...a); }; // it only draws when asked
	});
}
const codeV = () => Math.max(...["stage.js", "director.js", "rig.js"].map((n) => Math.floor(fs.statSync(path.join(root, "src/characters", n)).mtimeMs))); // same code: same module
await load(!!opt.quick); console.log("ready"); console.log(notes());
let busy = Promise.resolve();
http.createServer(async (req, res) => {
	const u = new URL(req.url, "http://x"); let body = ""; for await (const c of req) body += c;
	const before = busy; let done; busy = new Promise((r) => (done = r)); await before; // one thing at a time: there is one page, with one camera and one clock
	try {
		if (u.pathname === "/reload") { if (u.searchParams.get("plan")) opt.plan = u.searchParams.get("plan"); await load(!!u.searchParams.get("quick")); return res.end("reloaded\n" + notes() + "\n"); }
		if (idle && u.pathname !== "/plan") { res.writeHead(409); return res.end("no plan yet: this page was loaded with quick=1 and its kitchen stands idle. POST /plan first\n"); }
		if (u.pathname === "/quit") { res.end("closed\n"); await b.close().catch(() => {}); process.exit(0); }
		if (u.pathname === "/logs") return res.end(logs.join("\n") + "\n");
		if (u.pathname === "/check") { // ?t0=&t1=&step=0.5&tol=0.006&mesh=1
			const q = Object.fromEntries(u.searchParams), t0 = Date.now(), allow = JSON.parse(fs.readFileSync(path.join(root, "tools/check/allow.json"), "utf8"));
			const L = await p.evaluate(async ([q, allow]) => {
				const M = (window.__SP ||= await import("/tools/check/stage_page.js")), d = window.__engine.director;
				if (window.__SPd !== d) { await M.setup({ allow, cap: 0.025, tol: +(q.tol ?? 0.006), objTol: +(q.tol ?? 0.006), pawTol: 0.014, ratTol: +(q.rattol ?? 0.005) }); window.__SPd = d; }
				const step = +(q.step ?? 0.5), t0 = +(q.t0 ?? 0);
				return M.merge(await M.run({ t0, t1: +(q.t1 ?? d.stage?.last ?? d.duration), step, first: q.first !== "0", mesh: q.mesh !== "0", focus: q.focus ? q.focus.split(",") : null }), step);
			}, [q, allow]);
			const line = (x) => `${x.t0.toFixed(1)}-${x.t1.toFixed(1)} s ${x.kind} ${x.a} x ${x.b ?? ""}${x.aMesh || x.bMesh ? ` [${x.aMesh || ""}|${x.bMesh || ""}]` : ""} ${(x.depth * 1000).toFixed(0)} mm ${x.doing ? "doing " + x.doing + " " : ""}(worst ${x.tw.toFixed(1)} s at ${x.at?.map((v) => v.toFixed(2)).join(", ")})${x.bone ? " " + x.bone : ""}${x.note ? ": " + x.note : ""}`;
			return res.end(q.json ? JSON.stringify(L) + "\n" : L.sort((a, b) => a.t0 - b.t0).map(line).join("\n") + `\n${L.length} faults, ${((Date.now() - t0) / 1000).toFixed(0)} s\n`);
		}
		if (u.pathname === "/map") { // ?t=&y=0.92&x0=&x1=&out=
			const q = Object.fromEntries(u.searchParams);
			const png = await p.evaluate(async (q) => {
				const d = window.__engine.director, S = d.stage, t = +(q.t || 0), y = +(q.y || 0.92), x0 = +(q.x0 ?? -1.3), x1 = +(q.x1 ?? 1.85), k = +(q.k || Math.min(1100, 1500 / (x1 - x0))), z0 = -0.66, z1 = 0.04;
				const c = document.createElement("canvas"); c.width = (x1 - x0) * k; c.height = (z1 - z0) * k + 18; const g = c.getContext("2d"), X = (x) => (x - x0) * k, Z = (z) => (z - z0) * k;
				g.fillStyle = "#fff"; g.fillRect(0, 0, c.width, c.height);
				const B = S.floorAt(y), NX = 408; for (let j = 0; j < 63; j++) for (let i = 0; i < NX; i++) if (B[j * NX + i]) { g.fillStyle = "#c9c2b8"; g.fillRect(X(-2.02 + i * 0.01 - 0.005), Z(-0.64 + j * 0.01 - 0.005), 0.0101 * k, 0.0101 * k); }
				g.lineWidth = 1; g.strokeStyle = "#ddd"; g.fillStyle = "#888"; g.font = "11px sans-serif"; for (let x = Math.ceil(x0 * 10) / 10; x < x1; x += 0.1) { g.beginPath(); g.moveTo(X(x), 0); g.lineTo(X(x), Z(z1)); g.stroke(); g.fillText(x.toFixed(1), X(x) + 2, Z(z1) + 14); } for (let z = -0.6; z < 0.03; z += 0.1) { g.beginPath(); g.moveTo(0, Z(z)); g.lineTo(c.width, Z(z)); g.stroke(); g.fillText(z.toFixed(1), 2, Z(z) - 2); }
				for (const o of S.things(t, y)) { g.save(); g.translate(X(o.x), Z(o.z)); g.rotate(-o.yaw); g.fillStyle = "rgba(220,120,40,.45)"; g.strokeStyle = "#a50"; g.beginPath(); if (o.r) g.arc(0, 0, o.r * k, 0, 7); else g.rect(-o.hx * k, -o.hz * k, 2 * o.hx * k, 2 * o.hz * k); g.fill(); g.stroke(); g.restore(); g.fillStyle = "#730"; g.fillText(o.id, X(o.x) - 12, Z(o.z) + 3); }
				for (const id of d.rats) { const q = S.poseAt(id, t); if (Math.abs(q.p.y - y) > 0.2) continue; const s = Math.sin(q.yaw), e = Math.cos(q.yaw); g.strokeStyle = Math.abs(q.p.y - y) < 0.02 ? "rgba(40,90,220,.55)" : "rgba(120,40,200,.4)"; g.lineCap = "round"; g.lineWidth = 0.068 * k; g.beginPath(); g.moveTo(X(q.p.x - s * 0.036), Z(q.p.z - e * 0.036)); g.lineTo(X(q.p.x + s * 0.028), Z(q.p.z + e * 0.028)); g.stroke(); g.lineWidth = 1; g.fillStyle = "#fff"; g.beginPath(); g.arc(X(q.p.x + s * 0.045), Z(q.p.z + e * 0.045), 3, 0, 7); g.fill(); g.fillStyle = "#013"; g.fillText(id, X(q.p.x) - 22, Z(q.p.z) + 4); }
				return c.toDataURL("image/png");
			}, q);
			fs.writeFileSync(q.out, Buffer.from(png.split(",")[1], "base64")); return res.end(q.out + "\n");
		}
		if (u.pathname === "/profile") { // what a swap spends its time on
			await cdp.send("Profiler.enable"); await cdp.send("Profiler.start");
const what = body.trim() || null;
			if (what) await p.evaluate(new Function("return (async()=>{const e=window.__engine,d=e.director;return await (" + what + ")(d,e)})()"));
			else await p.evaluate(async ([s, v]) => { await window.__engine.replan(JSON.parse(s), await import("/src/characters/director.js?v=" + v)); }, [fs.readFileSync(path.join(root, opt.plan), "utf8"), codeV()]);
			const { profile: P } = await cdp.send("Profiler.stop"), self = {}, by = new Map(P.nodes.map((n) => [n.id, n])), par = new Map(); for (const n of P.nodes) for (const c of n.children || []) par.set(c, n.id);
			const tot = {}; P.samples.forEach((id, i) => { const dt = P.timeDeltas[i] / 1000; const nm = (n) => n.callFrame.functionName + ":" + n.callFrame.url.split("/").pop().split("?")[0] + ":" + n.callFrame.lineNumber; self[nm(by.get(id))] = (self[nm(by.get(id))] || 0) + dt; const seen = new Set(); for (let q = id; q; q = par.get(q)) { const k = nm(by.get(q)); if (!seen.has(k)) { seen.add(k); tot[k] = (tot[k] || 0) + dt; } } });
			const top = (o) => Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, 22).map(([k, v]) => v.toFixed(0) + " " + k).join("\n");
			return res.end("self\n" + top(self) + "\n\ntotal\n" + top(tot) + "\n");
		}
		if (u.pathname === "/plan") {
			const f = u.searchParams.get("file"); if (!body.trim()) body = fs.readFileSync(f || path.join(root, opt.plan), "utf8");
			logs = []; const t0 = Date.now();
			const r = await p.evaluate(async ([s, v]) => { const plan = JSON.parse(s), d = await window.__engine.replan(plan, await import("/src/characters/director.js?v=" + v)); return { problems: d.stage?.problems || [], trace: d.stage?.trace, last: d.stage?.last, cycle: d.duration, cues: d.stage?.cues, compileMs: d.stage?.ms, ends: d.stage?.ends, slow: Object.entries(d.stage?.slow || {}).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, v]) => `${k} ${(v / 1000).toFixed(1)} s`), ways: d.stage?.ways }; }, [body, codeV()]);
			idle = false; if (!u.searchParams.get("ways")) delete r.ways;
			return res.end(JSON.stringify({ ms: Date.now() - t0, ...r }) + "\n" + notes().split("\n").filter((l) => !/\[stage\]/.test(l)).join("\n") + "\n");
		}
		if (u.pathname === "/shot") {
			const out = u.searchParams.get("out"), sheet = u.searchParams.get("sheet"), J = JSON.parse(body), t0 = Date.now(), pics = []; if (out) fs.mkdirSync(out, { recursive: true });
			for (const j of J) {
				await p.evaluate(async (j) => { const T = window.__engine.THREE, rig = window.__cam.active; if (j.pos) rig.set({ pos: new T.Vector3(...j.pos), target: new T.Vector3(...j.at), fov: j.fov || 40, fStop: 16 }); else rig.set((await import("/src/engine/camera.js")).BOOKMARKS.default); await window.__seek(j.t, 3); window.__idle = false; await window.__seek(j.t, 3); window.__idle = true; }, j);
				const r = await cdp.send("Page.captureScreenshot", { format: "jpeg", quality: 88 }); if (out) fs.writeFileSync(path.join(out, j.name + ".jpg"), Buffer.from(r.data, "base64")); if (sheet) pics.push(r.data);
			}
			if (sheet) { // all of them on one picture, each with its name
				const r = await p.evaluate(async ([pics, names, cols, w]) => {
					const I = await Promise.all(pics.map((d) => new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.src = "data:image/jpeg;base64," + d; }))), h = Math.round((w * I[0].height) / I[0].width);
					const c = document.createElement("canvas"); c.width = cols * w; c.height = Math.ceil(I.length / cols) * h; const g = c.getContext("2d"); g.font = "bold 15px sans-serif";
					I.forEach((im, i) => { const x = (i % cols) * w, y = Math.floor(i / cols) * h; g.drawImage(im, x, y, w, h); g.fillStyle = "#000"; g.fillRect(x, y, g.measureText(names[i]).width + 10, 21); g.fillStyle = "#fff"; g.fillText(names[i], x + 5, y + 16); });
					return c.toDataURL("image/jpeg", 0.88).split(",")[1];
				}, [pics, J.map((j) => j.name), Math.min(J.length, +(u.searchParams.get("cols") || 4)), +(u.searchParams.get("w") || (J.length === 1 ? 1100 : J.length < 5 ? 760 : 560))]);
				fs.writeFileSync(sheet, Buffer.from(r, "base64"));
			}
			return res.end(`${J.length} shots ${((Date.now() - t0) / 1000).toFixed(1)} s\n`);
		}
		const r = await p.evaluate(new Function("return (async()=>{const e=window.__engine,d=e.director;return await (" + body + ")(d,e)})()")); res.end((typeof r === "string" ? r : JSON.stringify(r)) + "\n");
	} catch (err) { res.end("ERR " + err.message + "\n"); } finally { done(); }
}).listen(opt.port);
process.on("SIGTERM", async () => { await b.close().catch(() => {}); process.exit(0); });
