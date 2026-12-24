// Keeps the ways of the stage script: compiles it from scratch and writes which way everybody goes, and when, and
// where their tails lie while they stay somewhere (src/characters/tails.js), to content/scene/stage.ways.json, so that the page only has to replay them (src/characters/stage.js, `kept`). Run it after the
// script is changed and checked.
//   node tools/stage_ways.mjs [--plan /content/scene/stage.json]     refuses while the plan has problems
//   (--anyway 1: write it all the same)
//   node tools/stage_ways.mjs --check 1                              exit 1 if the kept file is not what the script gives now
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { createRequire } from "node:module";
const { chromium } = createRequire("/opt/x.js")("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), ".."), opt = { plan: "/content/scene/stage.json", out: "content/scene/stage.ways.json" }, a = process.argv.slice(2); for (let i = 0; i < a.length; i += 2) opt[a[i].slice(2)] = a[i + 1];
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".css": "text/css", ".wasm": "application/wasm" };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(new URL(q.url, "http://x").pathname)); if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "content-type": types[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); });
await new Promise((r) => srv.listen(0, r));
const b = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }), p = await b.newPage({ viewport: { width: 320, height: 200 } });
p.on("pageerror", (e) => console.error("pageerror: " + e.message));
const url = (ways) => `http://127.0.0.1:${srv.address().port}/kitchen.html?t=0&still=1&quality=low&nointro=1&dynres=0&post=0${ways ? "" : "&ways=0"}&plan=${encodeURIComponent(opt.plan)}`;
const get = async (ways) => { await p.goto(url(ways), { waitUntil: "load" }); await p.waitForFunction(() => window.__ready === true, null, { timeout: 280000, polling: 300 }); return p.evaluate(() => { const d = window.__engine.director, S = d.stage; let h = 2166136261; for (const id of d.rats) for (const s of d.schedule.segments[id]) for (const v of [s.t0, s.t1, s.p?.x ?? 0, s.p?.z ?? 0]) { h ^= Math.round(v * 500); h = Math.imul(h, 16777619) >>> 0; } return { problems: S.problems, tails: d.tails.keep(), ways: S.ways, kept: S.kept, ms: S.ms, collision: d.bake.collisionFp, hash: h }; }); };
let code = 0; const fresh = await get(false);
if (fresh.problems.length && !opt.anyway) { console.log("the plan has problems:\n" + fresh.problems.join("\n")); code = 1; }
else {
	const s = `{"collision":${JSON.stringify(fresh.collision)},"ways":[\n${fresh.ways.map((w) => JSON.stringify(w)).join(",\n")}\n],"tails":{\n${Object.entries(fresh.tails).map(([k, v]) => `${JSON.stringify(k)}:${JSON.stringify(v)}`).join(",\n")}\n}}\n`, f = path.resolve(root, opt.out), old = fs.existsSync(f) ? fs.readFileSync(f, "utf8") : "";
	if (opt.check) { if (old !== s) { console.log(`${opt.out} is not what the script gives now: node tools/stage_ways.mjs`); code = 1; } }
	else fs.writeFileSync(f, s);
	if (!code) { const kept = await get(true), ok = kept.kept && kept.hash === fresh.hash; console.log(`${fresh.ways.length} ways, ${(s.length / 1024).toFixed(0)} KB. Planning takes ${fresh.ms.toFixed(0)} ms without them, ${kept.ms.toFixed(0)} with them${ok ? "" : ". THE ROUND IS NOT THE SAME WITH THEM"}`); if (!ok) code = 1; }
}
await b.close(); srv.close(); process.exit(code);
