// Node test for the choreography engine: determinism, support, separation, obstacle clearance,
// musical sanity. Samples the whole song at 30 Hz.   node tools/dance_test.mjs [--verbose]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createDance, normalizeDanceInputs, readDanceMetaFromGlb, propNodesFromGlb, recordPlayerFrom } from "../src/characters/dance.js";
import { createSpace } from "../src/characters/dance_space.js";
import { DANCE_DATA } from "./dance_test_fixture.mjs";

const here = path.dirname(fileURLToPath(import.meta.url));
const beatMap = JSON.parse(fs.readFileSync(path.join(here, "../content/music/worlds_end_rhapsody.beats.json"), "utf8"));
const verbose = process.argv.includes("--verbose");
const choreo = JSON.parse(fs.readFileSync(path.join(here, "../content/music/worlds_end_rhapsody.choreo.json"), "utf8"));
const glb = path.join(here, "../assets/models/rat_dances.glb");
const meta = fs.existsSync(glb) ? readDanceMetaFromGlb(fs.readFileSync(glb)) : null;
const fixT = process.argv.find((a) => a.startsWith("--fixture="))?.split("=")[1] || "120";
const danceData = DANCE_DATA[fixT];
// the record player is read from its glb (SPEC §21), the footprint from choreo.json (synced from
// docs/contracts/character.json by tools/dance_choreo_footprint.mjs)
const rpGlb = path.join(here, "../assets/models/record_player.glb");
const recordPlayer = fs.existsSync(rpGlb) ? recordPlayerFrom(propNodesFromGlb(fs.readFileSync(rpGlb))) : null;
const opts = { beatMap, seed: 7, choreo, meta, danceData, recordPlayer };
const t0 = Date.now();
const dance = createDance(opts);
const dance2 = createDance({ ...opts, beatMap: JSON.parse(JSON.stringify(beatMap)) });
const { surfaces: SURF, obstacles: OBST, layout: LAY } = normalizeDanceInputs(opts);
if (meta) console.log(`real dance_meta: ${Object.keys(meta).length} clips from rat_dances.glb`);
console.log(`plan built in ${Date.now() - t0} ms for ${dance.ids.length} rats; ${dance.timeline.length} plan events; sections: ${dance.sections.map((s) => s.name).join(" ")}`);
const space = createSpace(SURF, OBST);

let fails = 0;
const cats = new Map();
const fail = (msg) => {
	fails++;
	if (verbose && fails <= 40) console.log("FAIL", msg);
	const key = msg.replace(/@[0-9.]+/, "@").replace(/-?\d+\.\d+/g, "#");
	const c = cats.get(key) || { n: 0, first: msg };
	c.n++; cats.set(key, c);
};
const T = beatMap.duration + 30, HZ = 30; // include the walk back to the stations after the record
const worst = { sep: 1e9, edge: 1e9, prop: 1e9 };
const homeOf = {};
for (const id of dance.ids) homeOf[id] = dance.plan.rats[id];
let samples = 0;
const moveCount = {};
for (let i = 0; i <= T * HZ; i++) {
	const t = i / HZ;
	const P = {};
	for (const id of dance.ids) {
		const p = dance.pose(id, { t });
		const q = dance.pose(id, { t });
		const q2 = dance2.pose(id, { t });
		if (JSON.stringify(p) !== JSON.stringify(q) || JSON.stringify(p) !== JSON.stringify(q2)) fail(`nondeterministic pose ${id} @${t}`);
		P[id] = p;
		samples++;
		moveCount[p.info.clip] = (moveCount[p.info.clip] || 0) + 1;
		const r = homeOf[id];
		const ws = p.layers.reduce((a, l) => a + l.weight, 0);
		if (p.layers.length && Math.abs(ws - 1) > 1e-6) fail(`weights ${id} @${t} sum ${ws}`);
		for (const l of p.layers) if (!(l.time >= 0) || !dance.meta[l.clip]) fail(`bad layer ${id} ${l.clip} ${l.time}`);
		const { x, z, y } = p.root;
		const s = space.surfaceAt(x, z, y);
		if ((/hop/.test(p.info.label) || p.layers.some((l) => /hop/.test(l.clip) && l.weight > 0.01)) && y >= Math.min(...SURF.filter((q) => x >= q.x[0] && x <= q.x[1] && z >= q.z[0] && z <= q.z[1]).map((q) => q.top), 9) - 0.002 && y < 1.8) continue; // airborne during a hop
		if (!s || Math.abs(s.top - y) > 0.002) { fail(`${id} off support @${t.toFixed(2)} (${x.toFixed(3)},${y.toFixed(3)},${z.toFixed(3)}) ${p.info.label}`); continue; }
		const sp = p.info.space;
		// the director's own task pose (where the safe drop left the rat) is not ours to judge:
		// skip prop / edge checks while the rat is still within reach of it at the start
		const L0 = LAY[id].pos, nearStart = Math.hypot(x - L0[0], z - L0[2]) < 0.2 && (t < 40 || t > beatMap.duration - 4);
		if (nearStart) continue;
		const edge = space.edgeDist(s, x, z), prop = space.propDist(s, x, z);
		// floor rats keep their move's space from edges and props; perchers only stay on their perch
		// oriented capsule (§20b): nose and rump must stay on the support too
		const FP = choreo?.footprint || {}, rd = p.info.posture === "reared";
		const nose = rd ? FP.reared_nose ?? 0.03 : FP.nose ?? 0.093, rump = rd ? FP.reared_rump ?? 0.03 : FP.rump ?? 0.068;
		const sx = Math.sin(p.root.yaw), sz = Math.cos(p.root.yaw);
		for (const [qx, qz] of [[x + sx * nose, z + sz * nose], [x - sx * rump, z - sz * rump]]) if (!space.surfaceAt(qx, qz, y)) { fail(`${id} body hangs off the support @${t.toFixed(2)} ${p.info.label}`); break; }
		if (s.kind === "floor") {
			if (edge < sp - 0.004) fail(`${id} too near the edge (${edge.toFixed(3)} < ${sp}) @${t.toFixed(2)} ${p.info.label}`);
			if (prop < Math.min(sp, 0.045) - 0.004) fail(`${id} into a prop (${prop.toFixed(3)}) @${t.toFixed(2)} ${p.info.label} (${x.toFixed(3)},${z.toFixed(3)})`);
			worst.edge = Math.min(worst.edge, edge - sp);
			worst.prop = Math.min(worst.prop, prop);
		} else if (edge < 0) fail(`${id} off its perch @${t}`);
	}
	const ids = dance.ids;
	for (let a = 0; a < ids.length; a++) for (let b = a + 1; b < ids.length; b++) {
		const A = P[ids[a]], B = P[ids[b]];
		if (Math.abs(A.root.y - B.root.y) > 0.1 || A.joined < 0.01 || B.joined < 0.01) continue; // the director owns rats that are not dancing
		const La = LAY[ids[a]].pos, Lb = LAY[ids[b]].pos;
		if ((t < 40 || t > beatMap.duration - 4) && Math.hypot(A.root.x - La[0], A.root.z - La[2]) < 0.16 && Math.hypot(B.root.x - Lb[0], B.root.z - Lb[2]) < 0.16) continue; // both still in their task poses
		// oriented capsules (§20b): rump → nose along yaw; radius = body half-width, plus limb reach
		// (move space beyond the body) for rats dancing in place; travelling rats are just bodies
		const cap = (P) => { const FP = choreo?.footprint || {}, rd = P.info.posture === "reared", hw = FP.half_width ?? 0.03; const n = rd ? FP.reared_nose ?? 0.03 : FP.nose ?? 0.093, rm = rd ? FP.reared_rump ?? 0.03 : FP.rump ?? 0.068; const sx = Math.sin(P.root.yaw), sz = Math.cos(P.root.yaw); const r = /travel/.test(P.info.kind) || /scurry|walk|step in|line up|formation|back home|station|to partner|hop/.test(P.info.label) ? hw : Math.max(hw, P.info.space); const a = Math.max(0, n - hw), c = Math.max(0, rm - hw); return { p0: [P.root.x - sx * c, P.root.z - sz * c], p1: [P.root.x + sx * a, P.root.z + sz * a], r }; };
		const segDist = (a0, a1, b0, b1) => { const clamp = (v) => Math.max(0, Math.min(1, v)); const ptSeg = (p, q0, q1) => { const dx = q1[0] - q0[0], dz = q1[1] - q0[1], L = dx * dx + dz * dz; const u = L > 1e-12 ? clamp(((p[0] - q0[0]) * dx + (p[1] - q0[1]) * dz) / L) : 0; return Math.hypot(p[0] - q0[0] - u * dx, p[1] - q0[1] - u * dz); }; return Math.min(ptSeg(a0, b0, b1), ptSeg(a1, b0, b1), ptSeg(b0, a0, a1), ptSeg(b1, a0, a1)); };
		const ca = cap(A), cb = cap(B);
		const d = segDist(ca.p0, ca.p1, cb.p0, cb.p1);
		const need = ca.r + cb.r;
		if (/PARTNER|boop/i.test(A.info.label + B.info.label) || (/CONGA|line/.test(A.info.label) && /CONGA|line/.test(B.info.label) && d >= 0.004)) continue; // nose-boops touch; conga noses ride rumps
		worst.sep = Math.min(worst.sep, d - need);
		// a rat that is tucked in to let someone pass ("makes way") may be brushed within 1 cm
		const tol = /makes way/.test(A.info.label + B.info.label) ? 0.01 : 0.006;
		if (d < need - tol) fail(`overlap ${ids[a]}~${ids[b]} d=${d.toFixed(3)} need ${need.toFixed(3)} @${t.toFixed(2)} [${A.info.label} | ${B.info.label}]`);
	}
}
// musical checks: accents of unison moves land on real beats
const prep = dance.plan.prep;
let accentErr = 0;
for (const e of dance.timeline.filter((e) => e.type === "unison")) {
	const tb = prep.beats[Math.round(e.b0)];
	const p = dance.pose("chef", { t: tb - dance.plan.rats.chef.loose });
	if (p.info.kind === "unison" && Math.abs(p.layers.find((l) => l.weight > 0.5)?.time % (60 / 123)) > 1e-3) accentErr++;
}
if (accentErr) fail(`${accentErr} unison accents off-beat`);
// timeline coverage
const types = new Set(dance.timeline.map((e) => e.type));
for (const need of ["unison", "solo", "partner", "ripple", "call", "response", "conga", "wake"]) if (!types.has(need)) fail(`plan lacks ${need}`);
console.log(`samples ${samples}; worst margins: separation ${worst.sep.toFixed(3)} m, edge ${worst.edge.toFixed(3)} m, prop ${worst.prop.toFixed(3)} m`);
if (dance.plan.conga) console.log(`conga: ${dance.plan.conga.slots.length} rats, route ${dance.plan.conga.route.length.toFixed(2)} m, beats ${dance.plan.conga.start}→${dance.plan.conga.stop.toFixed(1)}`);
if (verbose) { console.log(moveCount); for (const e of dance.timeline) console.log(e.b0.toFixed(1).padStart(6), e.type.padEnd(9), e.label); }
for (const [k, c] of [...cats].sort((a, b) => b[1].n - a[1].n).slice(0, 30)) console.log(`FAIL ×${c.n}  ${c.first}`);
console.log(fails ? `${fails} FAILURES` : "ALL OK");
process.exit(fails ? 1 : 0);
