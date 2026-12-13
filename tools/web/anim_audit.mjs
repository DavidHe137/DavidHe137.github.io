// §23a behaviour + contact audit over the whole director timeline (animation track; review tool).
//
//   node tools/web/anim_audit.mjs [--step 2] [--dance 200,230] [--json out.json]
//        [--model /assets/build/ext/rat_v2.glb] [--kitchen ...] [--props ...]
//
// Loads tools/web/anim_director.html headless and checks, every --step seconds of the cycle:
//   warnings   director console warnings (must be zero)
//   ratRat     two rats on the same level closer than 0.8 x the separation radius (stacked/overlapping)
//   inProp     a rat root inside a prop's col_* box (not flagged for pinned rats or `inside: true` places)
//   boneProp   a paw, foot, head or nose bone inside a prop box (the rat's own held tool and crew tool,
//              and the box it is allowed inside, are exempt)
//   underFloor any bone below the support under it by > 5 mm (paws/feet/tail through the counter)
//   floating   an object resting `at` a place whose lowest point is > 8 mm above the support below
//   longLoop   one non-idle work clip running > 45 s in a single segment (stuck rat)
//   dance      (with --dance) parked items must rest on a surface, rat roots continuous across the fade
// Prints a summary per check and per rat, and exits 1 when anything fails.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "../..");
const require = createRequire(path.join(ROOT, "tools/package.json"));
const { chromium } = require("playwright");
const argv = process.argv.slice(2);
const arg = (k, d) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };
const STEP = +arg("--step", 2);
const model = arg("--model", "/assets/build/ext/rat_v2.glb");
const kitchen = arg("--kitchen", "/assets/build/ext/kitchen.glb");
const propsglb = arg("--props", "/assets/build/ext/props.glb");
const dance = arg("--dance", null);

const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".json": "application/json" };
const server = http.createServer((req, res) => {
	const f = path.join(ROOT, decodeURIComponent(new URL(req.url, "http://x").pathname));
	if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
	res.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" });
	fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const browser = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] });
const page = await browser.newPage();
const warnings = new Set();
page.on("console", (m) => { const t = m.text(); if (t.startsWith("[director]")) warnings.add(t); });
page.on("pageerror", (e) => warnings.add("PAGEERROR " + e.message));
const q = `t=0&cell=160x90&kitchen=${kitchen}&propsglb=${propsglb}&model=${model}` + (dance ? `&dance=${dance}` : "");
await page.goto(`http://127.0.0.1:${server.address().port}/tools/web/anim_director.html?${q}`);
await page.waitForFunction(() => window.__ready === true, null, { timeout: 600000 });

const report = await page.evaluate(({ STEP, dance }) => {
	const D = window.__director;
	const Box3 = window.THREE_Box3;
	const out = { ratRat: [], inProp: [], boneProp: [], underFloor: [], floating: [], longLoop: [], dance: [] };
	const cfg = D.config;
	const R_ = Object.fromEntries((cfg.roster || []).map((r) => [r.id, r]));
	const segAt = (id, t) => D.schedule.segments[id].find((s, i, L) => s.t0 <= t && (L[i + 1]?.t0 ?? 1e9) > t);
	const OBJ = D.schedule.objects;
	const ivAt = (id, t) => { let iv = OBJ[id][0]; for (const x of OBJ[id]) if (x.t0 <= t) iv = x; return iv; };
	const BONES = ["handL", "handR", "footL", "footR", "toeL", "toeR", "head", "nose"];
	const IDLE = /idle|sleep|lookout|hold|fours_idle|reared_idle|eat/;
	// long loops (static, from the schedule)
	for (const id of D.rats) for (const s of D.schedule.segments[id]) if (s.kind === "act" && s.t1 - s.t0 > 45 && !IDLE.test(s.clip)) out.longLoop.push([id, s.clip, +s.t0.toFixed(1), +(s.t1 - s.t0).toFixed(1)]);
	const V = (o) => o.getWorldPosition(new o.position.constructor());
	const pushOnce = (arr, key, row, seen) => { if (!seen.has(key)) { seen.add(key); arr.push(row); } };
	const seen = new Set();
	for (let t = 1; t < D.duration; t += STEP) {
		D.setTime(t);
		const obs = D.obstacles(t);
		const P = D.rats.map((id) => D.ratObjects[id].position.clone());
		// rat-rat
		for (let i = 0; i < P.length; i++) for (let j = i + 1; j < P.length; j++) {
			const a = P[i], b = P[j];
			if (Math.abs(a.y - b.y) > 0.03) continue;
			const d = Math.hypot(a.x - b.x, a.z - b.z);
			if (d < 0.8 * 0.0588) pushOnce(out.ratRat, `${D.rats[i]}/${D.rats[j]}@${Math.round(t / 10)}`, [D.rats[i], D.rats[j], t, +d.toFixed(3)], seen);
		}
		for (const id of D.rats) {
			const o = D.ratObjects[id], p = o.position, seg = segAt(id, t);
			// own tools are exempt from bone checks
			const own = new Set();
			for (const [oid] of Object.entries(OBJ)) { const iv = ivAt(oid, t); if ((iv.mode === "held" && iv.rat === id) || ((iv.mode === "carried" || iv.mode === "carried2" || iv.mode === "front") && iv.rats.includes(id))) own.add(oid); }
			// pinned rats and rats resting at an `inside: true` place (the napper's towel) may overlap
			const home = cfg.places?.[R_[id]?.home];
			const insideOK = R_[id]?.pinned || (home?.inside && Math.hypot(p.x - D.place(R_[id].home).p.x, p.z - D.place(R_[id].home).p.z) < 0.06);
			for (const b of obs) {
				if (b.obj && own.has(b.obj)) continue;
				const container = /wok|pot|bowl|bath|colander|compost|towel|board/.test(b.name); // hollow or meant to be worked on/in: roots only
				const inBox = (q, e = 0.004) => q.x > b.min.x + e && q.x < b.max.x - e && q.z > b.min.z + e && q.z < b.max.z - e && q.y > b.min.y + e && q.y < b.max.y - e;
				if (!insideOK && inBox(new p.constructor(p.x, p.y + 0.01, p.z))) pushOnce(out.inProp, `${id}|${b.name}|${Math.round(t / 20)}`, [id, b.name, t, seg?.clip], seen);
				if (!container && !insideOK) for (const bn of BONES) {
					const bone = o.getObjectByName(bn);
					if (!bone) continue;
					const q = V(bone);
					if (inBox(q, 0.006)) pushOnce(out.boneProp, `${id}|${bn}|${b.name}|${Math.round(t / 20)}`, [id, bn, b.name, t, seg?.clip], seen);
				}
			}
			// under the floor: the deepest bone below its support (one row per rat per 20 s window)
			let worst = null;
			o.traverse((bone) => {
				if (!bone.isBone || /^ik_/.test(bone.name)) return;
				const q = V(bone);
				const g = D.ground(q.x, q.z, p.y + 0.02);
				if (g > 0 && q.y < g - 0.005 && (!worst || g - q.y > worst[1])) worst = [bone.name, g - q.y];
			});
			if (worst) pushOnce(out.underFloor, `${id}|${Math.round(t / 20)}`, [id, worst[0], t, +worst[1].toFixed(3), seg?.clip], seen);
		}
		// floating objects
		for (const [oid, ob] of Object.entries(D.objects)) {
			const iv = ivAt(oid, t);
			if (iv.mode !== "at" || ob.adopted) continue;
			const vis = ob.holder.children.find((c) => c.visible);
			if (!vis) continue;
			const bb = new Box3().setFromObject(vis);
			if (bb.isEmpty()) continue;
			const cx = (bb.min.x + bb.max.x) / 2, cz = (bb.min.z + bb.max.z) / 2;
			const g = D.ground(cx, cz, bb.min.y + 0.01);
			const supported = obs.some((b) => b.obj !== oid && cx > b.min.x && cx < b.max.x && cz > b.min.z && cz < b.max.z && Math.abs(b.max.y - bb.min.y) < 0.02);
			if (g <= 0) continue; // off the modelled surfaces (fridge shelf, rack): not judged here
			if (!supported && bb.min.y - g > 0.008) pushOnce(out.floating, `${oid}|${Math.round(t / 20)}`, [oid, t, +(bb.min.y - g).toFixed(3)], seen);
		}
	}
	// dance continuity
	if (dance) {
		const [s0, s1] = dance.split(",").map(Number);
		const roots = {};
		for (let t = s0 - 0.5; t < s1 + 1.6; t += 1 / 30) {
			D.setTime(t);
			for (const id of D.rats) {
				const p = D.ratObjects[id].position;
				if (roots[id] && roots[id].distanceTo(p) > 0.02) out.dance.push(["rootJump", id, +t.toFixed(2), +roots[id].distanceTo(p).toFixed(3)]);
				roots[id] = p.clone();
			}
			if (t > s0 + 1.0 && t < s1) for (const [oid, ob] of Object.entries(D.objects)) {
				const iv = ivAt(oid, D.recipeTime % D.duration);
				if (iv.mode !== "held" && iv.mode !== "carried" && iv.mode !== "carried2") continue;
				const bb = new Box3().setFromObject(ob.holder);
				const g = D.ground((bb.min.x + bb.max.x) / 2, (bb.min.z + bb.max.z) / 2, bb.min.y + 0.01);
				if (Math.abs(bb.min.y - g) > 0.01) out.dance.push(["parkedNotOnSurface", oid, +t.toFixed(2), +(bb.min.y - g).toFixed(3)]);
			}
		}
	}
	return out;
}, { STEP, dance });
report.warnings = [...warnings];
await browser.close();
server.close();
const jsonOut = arg("--json", null);
if (jsonOut) fs.writeFileSync(jsonOut, JSON.stringify(report, null, 1));
let fail = 0;
for (const [k, v] of Object.entries(report)) {
	console.log(`${k.padEnd(11)} ${String(v.length).padStart(4)}`);
	for (const row of v.slice(0, 12)) console.log("    ", JSON.stringify(row));
	if (v.length > 12) console.log(`     … ${v.length - 12} more`);
	fail += v.length;
}
process.exit(fail ? 1 : 0);
