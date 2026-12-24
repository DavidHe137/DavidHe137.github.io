// Is everything in the stage script (content/scene/stage.json) physically right, for the whole cycle? About a minute.
//   node tools/check_stage.mjs [--t0 0] [--t1 end] [--step 0.5] [--workers 4] [--only eggs|rat:chef|...] [--out faults.json]
//   --ports 8811,8812   use stage daemons that are already up instead of starting its own
// It plans the cycle (a step that cannot be done is an error by itself), cuts it into short windows and hands those to
// several kitchen pages at once; each looks at real meshes (tools/check/stage_page.js). Exit code 1 if anything is wrong.
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path";
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), ".."), opt = { t0: 0, t1: 0, step: 0.5, workers: 4, plan: "/content/scene/stage.json", window: 12, base: 8870 };
const A = process.argv.slice(2); for (let i = 0; i < A.length; i += 2) opt[A[i].replace(/^--/, "")] = isNaN(+A[i + 1]) ? A[i + 1] : +A[i + 1];
const mine = [], ports = opt.ports ? String(opt.ports).split(",").map(Number) : [], T = Date.now();
if (!ports.length) await Promise.all(Array.from({ length: opt.workers }, (_, i) => new Promise((ok, no) => {
	const port = opt.base + i, c = spawn("node", [path.join(root, "tools/stage_daemon.mjs"), "--port", port, "--plan", opt.plan], { stdio: ["ignore", "pipe", "inherit"] }); mine.push(c); ports.push(port);
	c.stdout.on("data", (d) => /ready/.test(d) && ok()); c.on("exit", () => no(new Error("the page did not start")));
})));
const get = async (port, q) => { const r = await (await fetch(`http://localhost:${port}/${q}`, { method: q.startsWith("plan") ? "POST" : "GET" })).text(); if (r.startsWith("ERR")) throw new Error(r); return JSON.parse(r.split("\n")[0]); };
// one page looks for everybody's way, the others are told
const ask = async (p, body) => { const r = await (await fetch(`http://localhost:${p}/plan?ways=1`, { method: "POST", body })).text(); if (r.startsWith("ERR")) throw new Error(r); return JSON.parse(r.split("\n")[0]); };
const text = fs.readFileSync(path.join(root, String(opt.plan)), "utf8"), plan = await ask(ports[0], text);
await Promise.all(ports.slice(1).map((p) => ask(p, JSON.stringify({ ...JSON.parse(text), ways: plan.ways }))));
const end = Math.min(opt.t1 || plan.last, plan.cycle || 1e9), // the script starts over with a cut: what is where at that moment does not matter
	jobs = [], raw = [];
for (let t = opt.t0; t < end - 0.01; t += opt.window) jobs.push([t, Math.min(end, t + opt.window)]);
await Promise.all(ports.map(async (p) => { for (let j; (j = jobs.shift());) raw.push(...(await get(p, `check?json=1&t0=${j[0]}&t1=${j[1]}&step=${opt.step}&first=${j[0] === opt.t0 ? 1 : 0}`))); }));
for (const c of mine) { c.removeAllListeners("exit"); c.kill(); }
// one line per fault, also when it goes on from one window into the next
const by = new Map(), out = [];
for (const x of raw.sort((a, b) => a.t0 - b.t0)) {
	const k = [x.kind, x.a, x.b, x.kind === "handoff" ? x.t0 : ""].join("|"), g = by.get(k);
	if (g && x.t0 - g.t1 <= (/^(self|tail)$/.test(x.kind) ? 3 : opt.step * 2.2)) { g.t1 = Math.max(g.t1, x.t1); if (x.depth > g.depth) Object.assign(g, { depth: x.depth, tw: x.tw, at: x.at, bone: x.bone, note: x.note, aMesh: x.aMesh, bMesh: x.bMesh, doing: x.doing }); } else { const q = { ...x }; by.set(k, q); out.push(q); }
}
const re = opt.only && new RegExp(opt.only), L = out.filter((x) => !re || re.test([x.kind, x.a, x.b].join(" ")));
for (const x of plan.problems) console.log("PLAN  " + (typeof x === "string" ? x : `${x.at || x.step || ""}: ${x.msg || x.why || JSON.stringify(x)}`));
for (const x of L) console.log(`${x.t0.toFixed(1)}-${x.t1.toFixed(1)} s  ${x.kind}  ${x.a} x ${x.b || ""}  ${(x.depth * 1000).toFixed(0)} mm at ${x.tw.toFixed(1)} s (${(x.at || []).map((v) => v.toFixed(2)).join(", ")})${x.doing ? "  doing " + x.doing : ""}${x.bone ? "  " + x.bone : ""}${x.aMesh || x.bMesh ? `  [${x.aMesh || ""}|${x.bMesh || ""}]` : ""}${x.note ? "  " + x.note : ""}`);
if (opt.out) fs.writeFileSync(opt.out, JSON.stringify({ problems: plan.problems, faults: L }, null, 1));
console.log(`${plan.problems.length} steps that cannot be done, ${L.length} faults in ${(end - opt.t0).toFixed(0)} s of kitchen; took ${((Date.now() - T) / 1000).toFixed(0)} s`);
process.exit(plan.problems.length + L.length ? 1 : 0);
