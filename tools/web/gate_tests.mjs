// DONE-gate part (d): runs the interaction/dance tests and the busy table of a checkout and checks the brigade
// stays busy. Usage: node tools/web/gate_tests.mjs --root <checkout> [--out docs/shots/qa/<label>]
// Pass: every test exits 0; busy_table shows >= 3 rats moving at all times and no still stretch > 15 s.
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
const a = process.argv.slice(2), opt = { root: ".", out: "", minMoving: 3, maxStill: 15 };
for (let i = 0; i < a.length; i += 2) opt[a[i].replace(/^--/, "")] = a[i + 1];
const root = path.resolve(opt.root), out = path.resolve(opt.out || path.join(root, "qa_gate_tests"));
fs.mkdirSync(out, { recursive: true });
const run = (name, args) => {
	const t0 = Date.now();
	const r = spawnSync("node", args, { cwd: root, encoding: "utf8", timeout: 1500000, maxBuffer: 64e6 });
	const tail = ((r.stdout || "") + (r.stderr || "")).trim().split("\n").slice(-6).join("\n");
	return { name, ok: r.status === 0, code: r.status, s: Math.round((Date.now() - t0) / 1000), tail };
};
const res = [];
res.push(run("test_explore", ["tools/web/test_explore.mjs", path.join(out, "explore")]));
res.push(run("test_posters", ["tools/web/test_posters.mjs", path.join(out, "posters")]));
res.push(run("test_dance", ["tools/web/test_dance.mjs", path.join(out, "dance"), "--rats", "16"]));
res.push(run("test_dance_edges", ["tools/web/test_dance_edges.mjs", path.join(out, "dance_edges"), "--rats", "16"]));
const bj = path.join(out, "busy.json");
const b = run("busy_table", ["tools/web/busy_table.mjs", "--out", bj, "--md", path.join(out, "busy.md")]);
let busy = null;
try {
	const j = JSON.parse(fs.readFileSync(bj, "utf8"));
	const per10 = j.busyPer10s || j.busy_per_10s || j.perWindow || [];
	const moving = per10.map((x) => (typeof x === "number" ? x : x.moving ?? x.busy ?? x.n));
	const still = Object.values(j.rats || j.perRat || {}).map((r) => r.longestStatic ?? r.longestStill ?? r.longest_static ?? 0);
	busy = { minMoving: moving.length ? Math.min(...moving) : null, longestStill: still.length ? Math.max(...still) : null, keys: Object.keys(j) };
	b.ok = b.ok && busy.minMoving != null && busy.minMoving >= Number(opt.minMoving) && busy.longestStill != null && busy.longestStill <= Number(opt.maxStill);
} catch (e) { busy = { error: e.message }; b.ok = false; }
b.busy = busy;
res.push(b);
const pass = res.every((r) => r.ok);
fs.writeFileSync(path.join(out, "gate_tests.json"), JSON.stringify({ pass, res }, null, 1));
console.log(JSON.stringify({ pass, res: res.map(({ tail, ...r }) => r) }, null, 1));
for (const r of res) if (!r.ok) console.log(`--- ${r.name} (exit ${r.code})\n${r.tail}`);
process.exit(pass ? 0 : 1);
