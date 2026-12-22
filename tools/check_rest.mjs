// Resting-object checker: every object that lies still for more than a second, at the middle of each rest.
//   floats    nothing within --gap mm under its lowest part (it hung 6 cm over the counter for nine minutes and no checker saw it)
//   cuts      still inside a neighbour after being lifted by --cut mm (the hob's grate came up through the egg bowl for six minutes)
//   order     an object goes through its states out of recipe order (the bowls were garnished before the sauce was ladled in, the compost came back full)
//   balances  a contact patch narrower than 4 mm under something more than twice as high as the patch is long (a spoon on its edge)
// Usage: node tools/check_rest.mjs [--gap 6] [--cut 10] [--all 1]      Exit code 1 when something floats, cuts or is out of order. 1-3 minutes.
// Objects in a closed cupboard or the fridge are skipped (nothing visible under them). MEANT lists those that rest on a point by
// nature: the skimmer leans on the wall, the ladle hangs over the bowls, the scallions lie on their leaf tips.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const opt = { gap: 6, cut: 10, all: 0 };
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
const MEANT = /^(spider|ladle|scallions|salt)$/;
// what an object may turn into, in order (states may be left out, never swapped)
const ORDER = {
	bowl: "empty noodles served garnished half eaten empty", egg_bowl: "empty raw1 raw2 raw3 raw4 salted beaten empty", compost: "empty scraps full empty",
	tomato: "whole scored blanched peeling peeled halved quartered wedges gone", egg: "whole cracked shells", wok: "dry empty scramble empty saucy final low empty",
	pot: "empty full low empty", noodles: "dry cooked gone", dish_whites: "empty whites empty", dish_greens: "empty greens empty", skins: "gone curl gone", scallions: "bunch rinsed gone", oil_dish: "oil empty",
};
// looked at and right: things in a bowl, bin or stack (they rise into their neighbours), the lip of the counter behind the compost bowl
const NESTED = /^(tomato_\d 0-|noodles 0-|scallions |egg_\d (6[0-9]\d)-7|skins_|compost )/;
let bad = 0;
try {
	const page = await browser.newPage({ viewport: { width: 320, height: 200 } });
	await page.goto(`http://127.0.0.1:${server.address().port}/kitchen.html?t=0&batch=0&still=1&quality=low&nointro=1&dynres=0&post=0&render=full`, { waitUntil: "load" });
	await page.waitForFunction(() => window.__ready === true, null, { timeout: 300000, polling: 250 });
	const rows = await page.evaluate((lift) => {
		window.requestAnimationFrame = () => 0;
		const e = window.__engine, d = e.director, T = e.THREE, O = d.objects, sched = d.schedule.objects, rats = new Set(Object.values(d.ratObjects)), holders = new Map(Object.entries(O).map(([k, o]) => [o.holder, k]));
		const meshes = () => {
			const L = [], walk = (n, k) => {
				if (n.visible === false || rats.has(n) || /fx|steam|shadow|decal|glow|contact/i.test(n.name)) return;
				if (holders.has(n)) k = holders.get(n);
				if (n.isMesh && !n.isSkinnedMesh && n.geometry) L.push([n, k]);
				for (const c of n.children) walk(c, k);
			};
			walk(e.scene, null); return L;
		};
		const rests = [];
		for (const k in sched) for (const g of sched[k]) { const t1 = Math.min(g.t1 ?? 720, 720); if (g.mode === "at" && t1 - g.t0 > 1) rests.push([k, (g.t0 + t1) / 2, g.t0, t1]); }
		rests.sort((a, b) => a[1] - b[1]);
		const rc = new T.Raycaster(), down = new T.Vector3(0, -1, 0), v = new T.Vector3(), B = new T.Box3(), out = [];
		rc.firstHitOnly = true;
		for (const [k, t, t0, t1] of rests) {
			d.setTime(t); e.scene.updateMatrixWorld(true);
			const all = meshes(), pts = [];
			for (const [m, o] of all) if (o === k) { const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i++) pts.push(v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld).toArray()); }
			if (!pts.length) continue;
			pts.sort((a, b) => a[1] - b[1]);
			const lo = pts[0][1], hi = pts[pts.length - 1][1], foot = pts.filter((p) => p[1] < lo + 0.004), c = pts.reduce((s, p) => [s[0] + p[0] / pts.length, s[1] + p[2] / pts.length], [0, 0]);
			// the patch it stands on: its extent along its longest direction and across it
			let long = 0, thin = 1e9;
			for (let a = 0; a < Math.PI; a += Math.PI / 12) { let lo2 = 1e9, hi2 = -1e9; for (const p of foot) { const q = p[0] * Math.cos(a) + p[2] * Math.sin(a); lo2 = Math.min(lo2, q); hi2 = Math.max(hi2, q); } long = Math.max(long, hi2 - lo2); thin = Math.min(thin, hi2 - lo2); }
			const near = all.filter(([m, o]) => { if (o === k) return false; if (!m.geometry.boundingBox) m.geometry.computeBoundingBox(); B.copy(m.geometry.boundingBox).applyMatrix4(m.matrixWorld); return B.min.y < hi && B.max.y > lo - 0.2 && B.min.x < c[0] + 0.25 && B.max.x > c[0] - 0.25 && B.min.z < c[1] + 0.25 && B.max.z > c[1] - 0.25; }).map(([m]) => { m.geometry.computeBoundsTree?.(); return m; });
			let gap = Infinity;
			const step = Math.max(1, Math.floor(pts.length / 200));
			for (let i = 0; i < pts.length && gap > 0.001; i += i < 60 ? 1 : step) { rc.set(v.set(pts[i][0], pts[i][1] + 0.012, pts[i][2]), down); rc.far = 0.25; const h = rc.intersectObjects(near, false)[0]; if (h) gap = Math.min(gap, h.distance - 0.012); }
			// lifted a little, does it still run through anything? (parts of the same nest, and things in someone's paws, aside)
			const cuts = new Map(), up = new T.Matrix4(), B2 = new T.Box3(), M = new T.Matrix4();
			for (const [m, o] of all) {
				if (o !== k) continue;
				B.copy(m.geometry.boundingBox || (m.geometry.computeBoundingBox(), m.geometry.boundingBox)).applyMatrix4(m.matrixWorld).translate(v.set(0, lift, 0));
				for (const [n, o2] of all) {
					if (o2 === k || (o2 && sched[o2]?.find((g) => g.t0 <= t && (g.t1 ?? 1e9) > t)?.mode !== "at") || !n.geometry.boundsTree || n.material?.transparent) continue;
					if (!B2.copy(n.geometry.boundingBox).applyMatrix4(n.matrixWorld).intersectsBox(B)) continue;
					const hits = (dy) => n.geometry.boundsTree.intersectsGeometry(m.geometry, M.copy(n.matrixWorld).invert().multiply(up.makeTranslation(0, dy, 0)).multiply(m.matrixWorld));
					if (!hits(lift)) continue;
					let dy = lift; while (dy < 0.1 && hits(dy)) dy += 0.005;
					cuts.set(o2 || n.name || n.parent.name, Math.round(dy * 1000));
				}
			}
			out.push({ cuts: [...cuts].map(([n, d]) => `${n} (${d >= 100 ? "never clear" : d + " mm"})`), k, t0, t1, gap: gap * 1000, h: hi - lo, long, thin, at: O[k].holder.position.toArray().map((x) => +x.toFixed(2)) });
		}
		return out;
	}, opt.cut / 1000);
	for (const r of rows) {
		const floats = isFinite(r.gap) && r.gap > opt.gap, balances = !MEANT.test(r.k) && r.thin < 0.004 && r.h > 0.02 && r.h > 0.5 * r.long && r.h > 6 * r.thin;
		const cuts = r.cuts.length > 0 && !NESTED.test(`${r.k} ${r.t0.toFixed(0)}-${r.t1.toFixed(0)}`);
		if (floats || cuts) bad++;
		if (cuts) console.log(`CUTS     ${r.k} ${r.t0.toFixed(0)}-${r.t1.toFixed(0)} s at ${r.at.join(", ")}: into ${r.cuts.join(", ")}`);
		if (floats || balances || opt.all) console.log(`${floats ? "FLOATS  " : balances ? "balances" : "ok      "} ${r.k} ${r.t0.toFixed(0)}-${r.t1.toFixed(0)} s at ${r.at.join(", ")}: ${isFinite(r.gap) ? r.gap.toFixed(0) + " mm over its support" : "nothing under it (stored away)"}, ${(r.h * 100).toFixed(1)} cm high on ${(r.long * 100).toFixed(1)} x ${(r.thin * 100).toFixed(1)} cm`);
	}
	const states = await page.evaluate(() => Object.fromEntries(Object.entries(window.__engine.director.schedule.states).map(([k, L]) => [k, [...L].sort((a, b) => a.t - b.t).map((e) => [e.t, e.state])])));
	for (const [k, L] of Object.entries(states)) {
		const rule = (ORDER[k] || ORDER[k.replace(/_\d+$/, "")])?.split(" ");
		if (!rule) continue;
		let at = 0;
		for (const [t, st] of L) { if (rule[at] === st) continue; const i = rule.indexOf(st, at + 1); if (i < 0) { bad++; console.log(`ORDER    ${k}: ${st} at ${t.toFixed(0)} s comes after ${rule[at]}`); break; } at = i; }
	}
	console.log(`${rows.length} rests checked, ${bad} floating, cutting or out of order${bad ? "" : " ok"}`);
} finally { await browser.close(); server.close(); }
process.exit(bad ? 1 : 0);
