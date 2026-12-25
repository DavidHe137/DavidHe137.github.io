// Does everything in the room that never moves stand on, hang from or stick to something, does nothing stand in anything else,
// and does nothing flicker? About half a minute (tools/check/room.js says what is looked for and what is allowed to stay).
//   node tools/check_room.mjs [--port 8821] [--all 1]      --port: a stage daemon that is already up; --all: also what is allowed
// Exit code 1 if anything is wrong.
import { spawn } from "node:child_process"; import path from "node:path";
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), ".."), opt = {}, A = process.argv.slice(2), T = Date.now(); for (let i = 0; i < A.length; i += 2) opt[A[i].replace(/^--/, "")] = +A[i + 1];
const port = opt.port || 8868; let mine = null;
if (!opt.port) await new Promise((ok, no) => {
	mine = spawn("node", [path.join(root, "tools/stage_daemon.mjs"), "--port", port, "--plan", "/content/scene/stage.json", "--quick", 1], { stdio: ["ignore", "pipe", "inherit"] });
	mine.stdout.on("data", (d) => /ready/.test(d) && ok()); mine.on("exit", () => no(new Error("the page did not start")));
});
let R; try {
	if (mine) await (await fetch(`http://localhost:${port}/plan`, { method: "POST" })).text(); // (a quick page answers nothing before its first plan)
	const r = await (await fetch(`http://localhost:${port}/eval`, { method: "POST", body: `async (d, e) => JSON.stringify((await import("/tools/check/room.js?" + Date.now())).audit(e))` })).text(); if (!r.startsWith("{") && !r.startsWith('"')) throw new Error(r); R = JSON.parse(r); if (typeof R === "string") R = JSON.parse(R);
} finally { if (mine) { mine.removeAllListeners("exit"); mine.kill(); } }
for (const x of R.faults) console.log(x); if (opt.all) for (const x of R.allowed) console.log("may stay: " + x);
console.log(`${R.faults.length} faults, ${R.allowed.length} that may stay, in ${R.pieces} pieces of ${R.meshes} meshes; took ${((Date.now() - T) / 1000).toFixed(0)} s`);
process.exit(R.faults.length ? 1 : 0);
