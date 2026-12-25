// What one frame costs the main thread, and whether a change to the per-frame code changed anything.
// The real frame loop of the page, driven by hand at 60 frames a second of its own time, without the picture: the draw
// calls go nowhere, so the software renderer of a test machine does not drown the script.
//   node tools/bench_frame.mjs [--at 5,60,120,...] [--secs 2] [--rounds 2] [--profile out.cpuprofile] [--w 390 --h 844]   ms per frame, by part
//   node tools/bench_frame.mjs --record a.bin [--points 40] [--secs 3] [--view all|home]   everything that is drawn, 5 times from each starting point
//   node tools/bench_frame.mjs --compare a.bin,b.bin [--tol 1e-6]                 the largest differences between two recordings
// --eval file.js: run (H, E) => ... in the page instead (H.go(t), H.live(frames)); --draw 1: and do draw
// --src <dir>: take /src/ from another copy of it (before and after on the same machine, one after the other)
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
const o = { at: "5,50,100,150,200,250,300,340", secs: 0, rounds: 2, profile: "", w: 390, h: 844, record: "", points: 40, view: "all", compare: "", tol: 1e-6, src: "", q: "", limit: 25, eval: "", draw: 0 };
const A = process.argv.slice(2); for (let i = 0; i < A.length; i += 2) { const k = A[i].slice(2); o[k] = typeof o[k] === "number" ? +A[i + 1] : A[i + 1]; }
if (o.compare) { compare(...o.compare.split(",")); process.exit(0); }
const { chromium } = createRequire(import.meta.url)("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), ".."), nm = path.join(root, "tools/node_modules");
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json", ".css": "text/css", ".wasm": "application/wasm" };
const srv = http.createServer((q, r) => { const p = decodeURIComponent(new URL(q.url, "http://x").pathname), f = o.src && p.startsWith("/src/") ? path.join(o.src, p.slice(5)) : path.join(root, p); fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" }); r.end(b); }); }).listen(0);
await new Promise((r) => srv.once("listening", r));
const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const p = await (await b.newContext({ viewport: { width: o.w, height: o.h } })).newPage(), errors = [];
p.on("pageerror", (e) => errors.push("page error: " + e.message)); p.on("console", (m) => { if (m.type() === "error" && !/Failed to load resource/.test(m.text())) errors.push(m.text().slice(0, 300)); });
await p.route("https://fonts.g*/**", (r) => r.abort()); await p.route("https://cdn.jsdelivr.net/**", (r) => r.fulfill({ contentType: "text/javascript", headers: { "access-control-allow-origin": "*" }, body: fs.readFileSync(path.join(nm, new URL(r.request().url()).pathname.replace(/^\/npm\//, "").replace(/@[\d.]+/, ""))) }));
await p.addInitScript(() => { // frames come when they are asked for, on a clock of their own; until the page is ready, as usual
	const raf = window.requestAnimationFrame.bind(window), now = performance.now.bind(performance), H = (window.__hand = { on: false, q: [], t: 1e6, now, frame() { const q = H.q; H.q = []; for (const f of q) f(performance.now()); } });
	window.requestAnimationFrame = (f) => { H.q.push(f); if (!H.on && H.q.length === 1) raf(() => { if (H.on) return; H.frame(); if (window.__ready) H.on = true; }); return 1; };
	performance.now = () => (H.on ? H.t : now());
	let s = 12345; Math.random = () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return ((s >>> 0) % 1e9) / 1e9; };
});
const quiet = (E) => { const G = E.renderer.getContext(), none = () => {}; for (const k of ["drawElements", "drawArrays", "drawElementsInstanced", "drawArraysInstanced", "clear", "blitFramebuffer", "generateMipmap", "invalidateFramebuffer"]) G[k] = none; const m = G.getExtension("WEBGL_multi_draw"); if (m) for (const k of ["multiDrawElementsWEBGL", "multiDrawArraysWEBGL"]) m[k] = none; };
await p.goto(`http://localhost:${srv.address().port}/kitchen.html?dev=1&nointro=1&dynres=0&t=1${o.q}`, { waitUntil: "commit" });
await p.waitForFunction(() => window.__ready === true && window.__hand.on, null, { timeout: 110000, polling: 100 });
if (!o.draw) await p.evaluate(`(${quiet})(window.__engine)`);
await p.evaluate(() => { const H = window.__hand, E = window.__engine; E.time._last = H.t; H.live = (n) => { E.time.frozen = null; for (let i = 0; i < n; i++) { H.t += 1000 / 60; H.frame(); } }; H.go = (t) => { E.time.frozen = E.time.t = t; H.t += 1000 / 60; H.frame(); }; }); // (go: a frozen moment, everything worked out in full)
if (o.eval) console.log(JSON.stringify(await p.evaluate(`(${fs.readFileSync(o.eval, "utf8")})(window.__hand, window.__engine)`), null, 1)); else if (o.record) await record(); else await bench();
await b.close(); srv.close(); for (const e of new Set(errors)) console.log(e);
process.exit(errors.length ? 1 : 0);

async function bench() {
	const cpu = await p.context().newCDPSession(p); await cpu.send("Performance.enable"); // the main thread's own time: what other programs on the machine take does not count
	const spent = async () => (await cpu.send("Performance.getMetrics")).metrics.find((m) => m.name === "ThreadTime").value * 1000;
	const cdp = o.profile && (await p.context().newCDPSession(p)); if (cdp) { await cdp.send("Profiler.enable"); await cdp.send("Profiler.setSamplingInterval", { interval: 250 }); }
	await p.evaluate(() => { // who takes how long, nested ones taken out of the outer one
		const H = window.__hand, E = window.__engine, T = (H.sum = { frame: 0, director: 0, mirror: 0, matrices: 0, three: 0 }), open = [];
		H.wrap = (o, k, name) => { const f = o[k]; o[k] = function (...a) { const t = H.now(); open.push(0); try { return f.apply(this, a); } finally { const d = H.now() - t, inner = open.pop(); T[name] += d - inner; if (open.length) open[open.length - 1] += d; } }; };
		H.wrap(E.director, "update", "director"); H.wrap(E.post, "preRender", "mirror"); { const f = E.post.render; let t = 0; E.post.render = function () { t = H.now(); f.call(this); }; const g = E.post.preRender; E.post.preRender = () => { const d = H.now() - t; T.matrices += d; T.frame -= d; g(); }; } H.wrap(E.renderer, "render", "three"); H.wrap(H, "frame", "frame");
	});
	const at = String(o.at).split(",").map(Number), n = Math.round((o.secs || 2) * 60), rows = [];
	for (let r = 0; r <= o.rounds; r++) { // (the first round warms the page up)
		const sum = {}; let own = 0; if (cdp && r === 1) await cdp.send("Profiler.start");
		for (const t of at) { await p.evaluate((t) => window.__hand.go(t), t); const c0 = await spent(), S = await p.evaluate(([t, n]) => { const H = window.__hand; for (const k in H.sum) H.sum[k] = 0; H.live(n); return { ...H.sum }; }, [t, n]); own += ((await spent()) - c0) / n / at.length; for (const k in S) sum[k] = (sum[k] || 0) + S[k] / n / at.length; }
		if (r) { rows.push(sum); const all = Object.values(sum).reduce((a, x) => a + x, 0); console.log(`round ${r}: ${own.toFixed(2)} ms of processor time a frame; by the clock ${all.toFixed(2)}: director ${sum.director.toFixed(2)}, batches + shades ${sum.mirror.toFixed(2)}, matrices ${sum.matrices.toFixed(2)}, three.js ${sum.three.toFixed(2)}, the rest ${sum.frame.toFixed(2)}`); }
	}
	if (cdp) { const { profile } = await cdp.send("Profiler.stop"); fs.writeFileSync(o.profile, JSON.stringify(profile)); console.log(`${o.profile}: ${n * at.length * o.rounds} frames (and ${at.length * o.rounds} seeks of 150 steps)`); }
}

async function record() {
	const secs = o.secs || 3, out = fs.createWriteStream(o.record), len = await p.evaluate(() => window.__engine.director.duration);
	const names = await p.evaluate((view) => {
		const H = window.__hand, E = window.__engine, D = E.director; E.renderer.render = () => {};
		const cam = E.camera, over = E.post.render.bind(E.post); if (view === "all") E.post.render = () => { cam.position.set(0, 1.9, 6); cam.fov = 50; cam.lookAt(0, 1, -0.3); cam.updateProjectionMatrix(); over(); }; // (everybody in the picture)
		const N = [], own = new Set(); E.scene.traverse((x) => N.push(x)); for (const r of Object.values(D.ratObjects)) r.traverse((x) => own.add(x));
		const batches = N.filter((x) => x.userData.gpuBatch), blobs = N.find((x) => x.name === "lean_blob_shadows");
		H.look = () => { // [node: seen, layers, matrix] [morphs] [batch: matrices, shown] [discs]
			const F = []; for (const x of N) { let v = 1; for (let q = x; q; q = q.parent) if (!q.visible) { v = 0; break; } F.push(v, x.layers.mask, ...x.matrixWorld.elements); }
			for (const x of N) if (x.morphTargetInfluences) F.push(...x.morphTargetInfluences);
			for (const x of batches) for (const [, id] of x.userData.inst) { const v = x.getVisibleAt(id) ? 1 : 0; F.push(v, ...(v ? x.getMatrixAt(id, new E.THREE.Matrix4()).elements : new Array(16).fill(0))); }
			F.push(blobs?.count || 0, ...(blobs ? blobs.instanceMatrix.array.slice(0, blobs.count * 16) : [])); for (let i = (blobs?.count || 0); i < 96; i++) F.push(...new Array(16).fill(0));
			for (const id of D.rats) for (const q of D.rigs[id].tailLine()) F.push(q.x, q.y, q.z);
			const u = new Uint8Array(new Float64Array(F).buffer); let s = ""; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(s);
		};
		return { nodes: N.map((x) => { let s = x.name || x.type; for (let q = x.parent, i = 0; q && i < 9; q = q.parent, i++) s = (q.name || q.type) + "/" + s; return s; }), rat: N.map((x) => (own.has(x) ? 1 : 0)), morphs: N.filter((x) => x.morphTargetInfluences).flatMap((x) => x.morphTargetInfluences.map((_, i) => `${x.parent?.name}/${x.name} morph ${i}`)), inst: batches.flatMap((x) => x.userData.inst.map((i) => x.name + "/" + i[0].name)), rats: D.rats };
	}, o.view);
	const head = Buffer.from(JSON.stringify(names)); const l = Buffer.alloc(8); l.writeDoubleLE(head.length); out.write(l); out.write(head);
	const put = async (t, live) => { const s = await p.evaluate(() => window.__hand.look()), d = Buffer.from(s, "base64"), h = Buffer.alloc(24); h.writeDoubleLE(t); h.writeDoubleLE(live, 8); h.writeDoubleLE(d.length, 16); out.write(h); out.write(d); };
	let n = 0; const t0 = Date.now(), five = Math.round((secs * 60) / 5);
	for (let i = 0; i < o.points; i++) {
		const t = 0.4 + (i * len) / o.points; await p.evaluate((t) => window.__hand.go(t), t); await put(t, 0); // (0.4 s in: it steps over the end of the round, too)
		if (i % 8 === 3) await p.evaluate((i) => { const D = window.__engine.director, id = D.rats[i % D.rats.length], q = D.ratObjects[id].position; D.poke(id, { x: q.x + 0.1, y: q.y + 0.2, z: q.z + 0.4 }); }, i); // somebody is poked,
		if (i % 8 === 5) await p.evaluate(() => window.__engine.director.enterDance()); // or everybody dances,
		for (let k = 1; k <= 5; k++) { await p.evaluate((n) => window.__hand.live(n), five); n++; await put(t + (k * five) / 60, 1); if (i % 8 === 5 && k === 3) await p.evaluate(() => window.__engine.director.exitDance()); }
	}
	await new Promise((r) => out.end(r)); console.log(`${o.record}: ${n} live moments and ${o.points} frozen ones, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
}

function compare(fa, fb) {
	const rd = (f) => { const h = fs.openSync(f, "r"), get = (n) => { const d = Buffer.alloc(n); return fs.readSync(h, d, 0, n) === n ? d : null; }; const l = get(8).readDoubleLE(), names = JSON.parse(get(l).toString()); return { names, next() { const x = get(24); if (!x) return null; const d = get(x.readDoubleLE(16)); return { t: x.readDoubleLE(0), live: x.readDoubleLE(8), F: new Float64Array(d.buffer, d.byteOffset, d.length / 8) }; } }; };
	const a = rd(fa), b = rd(fb), N = a.names; if (JSON.stringify(N) !== JSON.stringify(b.names)) { console.log("the two scenes are not the same"); process.exit(1); }
	const worst = new Map(), note = (kind, name, t, d) => { const k = kind + " " + name, w = worst.get(k); if (!w || d > w.d) worst.set(k, { d, t, n: (w?.n || 0) + 1 }); else w.n++; }, max = {}; let S = 0, exact = 0, bad = false;
	for (;;) {
		const x = a.next(), y = b.next(); if (!x || !y) { if (!!x !== !!y) { console.log("one recording is longer"); bad = true; } break; } S++; if (x.F.length !== y.F.length || x.t !== y.t) { console.log(`${x.t}: not the same shape`); bad = true; continue; }
		let i = 0, same = true; const cmp = (kind, name, n, from = 0) => { let d = 0; for (let k = from; k < n; k++) { const e = x.F[i + k] - y.F[i + k]; if (!(Math.abs(e) <= d)) d = Number.isNaN(e) ? Infinity : Math.abs(e); } i += n; max[kind] = Math.max(max[kind] || 0, d); if (d) { same &&= /^hidden|unseen$/.test(kind); note(kind, name, x.t, d); } };
		const gone = []; for (let k = 0, at = 0, out = false; k < N.nodes.length; k++) { if (/^Scene\/rat_[a-z_0-9]+$/.test(N.nodes[k])) { at = k; out = false; } if (N.rat[k] && /lowpoly/.test(N.nodes[k]) && !x.F[k * 18] && !y.F[k * 18]) for (let j = at; j < N.nodes.length && N.rat[j] && (j === at || !/^Scene\/rat_[a-z_0-9]+$/.test(N.nodes[j])); j++) gone[j] = true; } // rats that are not in the picture
		for (let k = 0; k < N.nodes.length; k++) { const v = x.F[i], w = y.F[i]; if (N.rat[k] && !/^(rat|Scene)/.test(N.nodes[k].split("/").pop())) i++; else cmp("shown", N.nodes[k], 1); /* (bones are never drawn) */ for (const r of [x, y]) r.F[i] = r.F[i] & ~(3 << 29); /* (29 and 30: the contact passes' own mark on what they draw) */ cmp("layers", N.nodes[k], 1); cmp(N.rat[k] ? (gone[k] ? "rat unseen" : "rat") : v || w ? "object" : "hidden", N.nodes[k], 16); }
		for (const m of N.morphs) cmp("morph", m, 1); for (const m of N.inst) { cmp("batch shown", m, 1); cmp("batch", m, 16); }
		cmp("discs", "count", 1); cmp("discs", "matrices", 96 * 16); cmp("tails", "points", x.F.length - i); if (same) exact++;
	}
	console.log(`${S} moments, ${exact} the same to the bit`); for (const [k, d] of Object.entries(max)) console.log(`  ${k.padEnd(12)} largest difference ${d === 0 ? "0" : d.toExponential(2)}`);
	for (const [k, w] of [...worst].filter(([k]) => !/^(hidden|rat unseen)/.test(k)).sort((p, q) => q[1].d - p[1].d).slice(0, o.limit)) console.log(`${w.d.toExponential(2)} at ${w.t.toFixed(2)} s, ${w.n} moments: ${k}`);
	bad ||= Object.entries(max).some(([k, d]) => !/^hidden|unseen$/.test(k) && !(d <= o.tol)); console.log(bad ? "DIFFERENT" : "the same"); process.exit(bad ? 1 : 0);
}
