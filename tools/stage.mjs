// Work on the stage script (docs/contracts/stage.md) from the command line. A kitchen page stays open in the background, so
// a change is planned in seconds and looked at without a reload.
//   node tools/stage.mjs up                                   open the page (about a minute). STAGE_PORT=8821 (or --port 8821) for a second one
//   node tools/stage.mjs plan [--until 120] [--trace eggs#5]  plan the script again; says what cannot be done
//   node tools/stage.mjs check 40 80 [--station wok] [--step 0.5]       what is wrong between 40 s and 80 s, with real meshes
//                                  (--focus chef,ladle: only what concerns them, quicker; --only "regex": hide other lines)
//   node tools/stage.mjs shot out.jpg --t 40,44.5,50 --cam wok,wok_left   one picture with all of them; or --pos x,y,z --at x,y,z --fov 34
//   node tools/stage.mjs map out.png 44 [--x0 -1 --x1 0.4]    the floor from above: things, rats and where there is room to walk
//   node tools/stage.mjs busy                                 who works how long, and who waits longest
//   node tools/stage.mjs moments dir [--every 12 --from 3]     pictures of the whole round for a review, four views each
//   node tools/stage.mjs does chef 40 80                      the clips a rat goes through, and which step each comes from
//   node tools/stage.mjs reload | down
import { spawn } from "node:child_process"; import fs from "node:fs"; import path from "node:path";
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), ".."), port = +(process.argv[process.argv.indexOf("--port") + 1 || 1e9] || process.env.STAGE_PORT || 8810), url = `http://localhost:${port}/`;
const [cmd, ...rest] = process.argv.slice(2), o = {}, a = []; for (let i = 0; i < rest.length; i++) if (rest[i].startsWith("--")) o[rest[i].slice(2)] = rest[++i]; else a.push(rest[i]);
export const CAMS = { // [where it stands, what it looks at, field of view]
	home: null, wide: [[0.1, 1.55, 1.25], [0.1, 0.95, -0.25], 46],
	eggs: [[0.85, 1.3, 0.35], [0.85, 0.97, -0.25], 34], eggs_left: [[0.35, 1.2, 0.1], [0.85, 0.96, -0.28], 34], eggs_top: [[0.85, 1.55, -0.1], [0.85, 0.95, -0.28], 34],
	tomatoes: [[0.42, 1.3, 0.35], [0.45, 0.97, -0.28], 38], tomatoes_left: [[0.0, 1.2, 0.05], [0.42, 0.97, -0.3], 38], tomatoes_top: [[0.45, 1.6, -0.05], [0.45, 0.95, -0.28], 38],
	wok: [[1.05, 1.35, 0.4], [1.08, 1.02, -0.2], 34], wok_left: [[0.62, 1.25, 0.1], [1.08, 1.03, -0.2], 34], wok_right: [[1.5, 1.4, 0.2], [1.05, 1.03, -0.22], 36],
	noodles: [[-0.2, 1.3, 0.3], [-0.25, 0.97, -0.36], 36], noodles_right: [[0.2, 1.2, 0.05], [-0.25, 0.98, -0.38], 36], pot: [[1.75, 1.45, 0.25], [1.65, 1.08, -0.4], 32],
	scallions: [[-0.6, 1.25, 0.2], [-0.65, 0.97, -0.36], 32], scallions_right: [[-0.25, 1.15, -0.05], [-0.64, 0.97, -0.38], 32],
	table: [[-0.2, 1.4, 0.55], [-0.2, 0.95, -0.12], 48], table_left: [[-0.95, 1.2, 0.3], [-0.4, 0.95, -0.12], 40], table_right: [[0.6, 1.2, 0.3], [0.0, 0.95, -0.12], 40], lane: [[0.45, 1.3, 0.25], [0.45, 0.95, -0.42], 40],
};
// who and what belongs to a station (check --station)
export const STATIONS = {
	eggs: "cracker_1,cracker_2,seasoner,egg_1,egg_1b,egg_2,egg_3,egg_2b,egg_3b,chopsticks,egg_bowl,salt,carton",
	tomatoes: "peeler_1,peeler_2,chopper,scorer,tomato_1,tomato_2,tomato_3,skins_1,skins_2,skins_3,knife,compost,recipe_card",
	wok: "chef,taster,wok,wok_spoon,ladle,egg_bowl",
	noodles: "noodle_cook,blancher,plater,pot,noodles,colander,plating_spider,noodle_clump_1,noodle_clump_2,noodle_clump_3",
	scallions: "scallion_cut,scallion_wash,scallions,scallion_knife,dish_greens",
	table: "porter_a,porter_b,bowl_1,bowl_2,bowl_3",
};
const REVIEW = { left: [[-0.5, 1.33, 0.35], [-0.5, 0.95, -0.28], 42], middle: [[0.35, 1.33, 0.35], [0.35, 0.96, -0.28], 42], right: [[1.15, 1.5, 0.45], [1.2, 1.02, -0.25], 42], above_left: [[-0.45, 1.75, -0.2], [-0.45, 0.92, -0.27], 50], above_right: [[0.95, 1.95, -0.2], [0.95, 0.92, -0.27], 50] };
const say = async (q, body) => { let r; try { r = await fetch(url + q, body === undefined ? {} : { method: "POST", body }); } catch { console.log(`no page on port ${port}: node tools/stage.mjs up`); process.exit(2); } return r.text(); };
if (cmd === "up") {
	const log = path.join(process.env.TMPDIR || "/tmp", `stage-${port}.log`), fd = fs.openSync(log, "w"), c = spawn("node", [path.join(root, "tools/stage_daemon.mjs"), "--port", port, "--plan", o.plan || "/content/scene/stage.json"], { detached: true, stdio: ["ignore", fd, fd] }); c.unref();
	for (let i = 0; i < 240 && !/^ready|Error/m.test(fs.readFileSync(log, "utf8")); i++) await new Promise((r) => setTimeout(r, 1000));
	console.log(fs.readFileSync(log, "utf8").slice(0, 3000), `(page of ${root} on port ${port})`);
} else if (cmd === "plan") {
	const c = JSON.parse(fs.readFileSync(path.join(root, "content/scene/stage.json"), "utf8")); if (o.until) c.until = +o.until; if (o.trace) c.trace = o.trace;
	const t = await say("plan", JSON.stringify(c)); if (t.startsWith("ERR")) { console.log(t); process.exit(1); }
	const j = JSON.parse(t.split("\n")[0]); console.log(`ends at ${j.last.toFixed(1)} s of ${j.cycle}. Tasks end: ` + Object.entries(j.ends).map(([k, v]) => `${k} ${v.toFixed(0)}`).join(", ")); console.log("Cues: " + Object.entries(j.cues || {}).map(([k, v]) => `${k} ${v.toFixed(0)}`).join(", "));
	console.log(j.problems.length ? j.problems.map((x) => "PROBLEM " + x).join("\n") : "no problems"); if (o.slow) console.log(`planned in ${(j.compileMs / 1000).toFixed(0)} s, longest: ${j.slow?.join(", ")}`); if (j.trace?.length) console.log(j.trace.slice(0, 40).join("\n")); console.log(t.split("\n").slice(1).join("\n").trim());
} else if (cmd === "check") {
	const L = JSON.parse((await say(`check?json=1&t0=${a[0] || 0}&t1=${a[1] || 30}&step=${o.step || 0.5}${o.station || o.focus ? "&focus=" + (STATIONS[o.station] || o.focus) : ""}`)).split("\n")[0]), re = o.only && new RegExp(o.only), S = L.filter((x) => !re || re.test([x.kind, x.a, x.b, x.doing].join(" "))).sort((p, q) => p.t0 - q.t0);
	for (const x of S) console.log(`${x.t0.toFixed(1)}-${x.t1.toFixed(1)} s  ${x.kind}  ${x.a} x ${x.b || ""}  ${(x.depth * 1000).toFixed(0)} mm (worst at ${x.tw.toFixed(1)} s, at ${(x.at || []).map((v) => v.toFixed(2)).join(", ")})${x.doing ? "  doing " + x.doing : ""}${x.bone ? "  " + x.bone : ""}${x.note ? "  " + x.note : ""}`);
	console.log(`${S.length} faults${re ? ` of ${L.length}` : ""}`);
} else if (cmd === "shot") {
	const T = String(o.t || 0).split(",").map(Number), J = [], cams = (o.pos ? ["here"] : (o.cam || "wide").split(","));
	for (const t of T) for (const c of cams) { const k = c === "home" ? [] : c === "here" ? [o.pos.split(",").map(Number), o.at.split(",").map(Number), +(o.fov || 36)] : CAMS[c] || CAMS.wide; J.push({ name: `${t}s ${c}`, t, pos: k[0], at: k[1], fov: k[2] }); }
	J.sort((p, q) => p.t - q.t); console.log((await say(`shot?sheet=${encodeURIComponent(path.resolve(a[0]))}&cols=${o.cols || (cams.length > 1 ? cams.length : Math.min(4, T.length))}`, JSON.stringify(J))).trim(), a[0]);
} else if (cmd === "moments") { // pictures for a review (.claude/workflows/kitchen-review.js): every so many seconds the view a visitor has, and the whole counter in three close-ups
	const dir = path.resolve(a[0]), every = +(o.every || 12), from = +(o.from || 3), L = +(await say("eval", "(d)=>d.stage.last")); fs.mkdirSync(dir, { recursive: true });
	for (let t = from; t < L; t += every) { const J = ["home", "left", "middle", "right", "above_left", "above_right"].map((c) => { const k = REVIEW[c]; return { name: `${t}s ${c}`, t, ...(k ? { pos: k[0], at: k[1], fov: k[2] } : {}) }; }); const f = path.join(dir, `t${String(Math.round(t)).padStart(3, "0")}.jpg`); await say(`shot?sheet=${encodeURIComponent(f)}&cols=2&w=900`, JSON.stringify(J)); console.log(f); }
}
else if (cmd === "busy") console.log(await say("eval", `(d)=>{const rows=d.rats.map((id)=>{let work=0,run=0,at=0,worst=0,where=0;const by={};for(const g of d.schedule.segments[id]){if(g.t0>=d.stage.last)break;const n=Math.min(g.t1,d.stage.last)-g.t0,idle=g.fill||g.kind==="idle"||/^(reared_idle|fours_idle)$/.test(g.clip);if(idle){if(!run)at=g.t0;run+=n;if(run>worst){worst=run;where=at}}else{run=0;work+=n;if(g.kind==="act")by[g.clip]=(by[g.clip]||0)+n}}return {id,work,worst,where,by}});return rows.sort((a,b)=>a.work-b.work).map((r)=>r.id.padEnd(14)+(r.work.toFixed(0)+" s busy").padStart(11)+", longest wait "+r.worst.toFixed(0)+" s from "+r.where.toFixed(0)+" s: "+Object.entries(r.by).sort((a,b)=>b[1]-a[1]).slice(0,7).map(([c,n])=>c+" "+n.toFixed(0)).join(", ")).join("\\n")}`));
else if (cmd === "map") console.log(await say(`map?t=${a[1]}&out=${encodeURIComponent(path.resolve(a[0]))}${o.x0 ? "&x0=" + o.x0 : ""}${o.x1 ? "&x1=" + o.x1 : ""}`));
else if (cmd === "does") console.log(await say("eval", `(d,e)=>d.schedule.segments[${JSON.stringify(a[0])}].filter(s=>s.t1>${+a[1] || 0}&&s.t0<${+a[2] || 1e9}).map(s=>{const q=d.stage.poseAt(${JSON.stringify(a[0])},s.t0+1e-3);return s.t0.toFixed(1)+"-"+s.t1.toFixed(1)+" "+s.kind+" "+s.clip+" at "+q.p.x.toFixed(3)+", "+q.p.z.toFixed(3)+" y "+q.p.y.toFixed(3)+" facing "+(q.yaw*57.3).toFixed(0)+(s.fill?" (waits)":"")+" from "+(s.src||"")}).join("\\n")`));
else if (cmd === "eval") console.log(await say("eval", fs.existsSync(a[0]) ? fs.readFileSync(a[0], "utf8") : a[0]));
else if (cmd === "reload") console.log(await say("reload"));
else if (cmd === "down") console.log(await say("quit"));
else console.log("up | plan | check t0 t1 | moments dir | busy | shot out.jpg --t --cam | map out.png t | does rat t0 t1 | eval | reload | down\ncameras: " + Object.keys(CAMS).join(", "));
