// Lead check for the async path: createDance(...).toData() → structuredClone → danceFromPlan must give
// identical poses (what crosses the Worker boundary), and the plan must keep everyone home until the
// intro hold (so createDanceAsync's in-place groove → plan switch is continuous).
//   node tools/dance_test_async.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const R = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const D = await import(R + "/src/characters/dance.js");
const music = await import(R + "/src/world/music.js");
const map = music.prepareMap(JSON.parse(fs.readFileSync(R + "/content/music/worlds_end_rhapsody.beats.json")));
const choreo = JSON.parse(fs.readFileSync(R + "/content/music/worlds_end_rhapsody.choreo.json"));
const meta = D.readDanceMetaFromGlb(fs.readFileSync(R + "/assets/models/rat_dances.glb"));
const fx = JSON.parse(fs.readFileSync(R + "/tools/dance_test_fixture_engine.json"));
const danceData = fx.danceData || fx;
const t0 = Date.now();
const a = D.createDance({ danceData, beatMap: map, choreo, meta, debug: false });
const buildMs = Date.now() - t0;
const data = structuredClone(a.toData());
const bytes = JSON.stringify(data).length;
const b = D.danceFromPlan(data, meta);
let maxErr = 0, n = 0, firstMove = Infinity;
const hold = choreo.spacing?.intro_hold_s ?? 0;
for (let t = 0; t < 352; t += 1 / 15) for (const id of a.ids) {
	const p = a.pose(id, t), q = b.pose(id, t);
	if (!p && !q) continue;
	maxErr = Math.max(maxErr, Math.abs(p.root.x - q.root.x), Math.abs(p.root.z - q.root.z), Math.abs(p.root.yaw - q.root.yaw));
	if (p.layers.map((l) => l.clip + l.weight.toFixed(4)).join() !== q.layers.map((l) => l.clip + l.weight.toFixed(4)).join()) maxErr = Math.max(maxErr, 1);
	n++;
	const L = danceData.layout[id];
	if (L && Math.hypot(p.root.x - L.pos[0], p.root.z - L.pos[2]) > 0.01) firstMove = Math.min(firstMove, t);
}
console.log({ buildMs, planKB: Math.round(bytes / 1024), samples: n, maxErr, introHold: hold, firstMoveS: +firstMove.toFixed(2) });
const ok = maxErr < 1e-9 && firstMove >= hold - 1e-6;
console.log(ok ? "ASYNC OK" : "ASYNC FAIL");
process.exit(ok ? 0 : 1);
