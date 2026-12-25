// Work out the rats' clips once, here, instead of on every visitor's phone: rat_anims.glb + rat_dances.glb + the clips made in
// code (src/characters/idle_clips.js), corrected, with the ankles fitted to the feet of rat.glb, on the skeleton of rat.glb.
//   node tools/bake_clips.mjs [--rot 0.15] [--pos 4e-5] [--report 1]     writes assets/models/rat_clips.bin, rat_dance_clips.bin
// Run it after a change to rat.glb, rat_anims.glb, rat_dances.glb, idle_clips.js, or when a script asks for another clip:
// only the clips that some script names are in the file. tools/build.mjs --check says when it is out of date.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import zlib from "node:zlib";
import { registerHooks } from "node:module";
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
registerHooks({ resolve: (s, c, next) => (s === "three" ? next(s, { ...c, parentURL: import.meta.url }) : next(s, c)) }); // (src/ has no node_modules of its own)
export const INPUTS = ["assets/models/rat.glb", "assets/models/rat_anims.glb", "assets/models/rat_dances.glb", "src/characters/idle_clips.js", "src/characters/clips_file.js", "tools/bake_clips.mjs"];
const USERS = ["src/characters/director.js", "src/characters/stage.js", "src/characters/bites.js", "src/characters/tails.js", "src/characters/rig.js", "src/engine/dance_bridge.js", "content/scene/stage.json", "content/scene/fx.json", ...fs.readdirSync(path.join(root, "content/scene/stage")).sort().map((f) => "content/scene/stage/" + f)];
const read = (f) => fs.readFileSync(path.join(root, f)), OUT = ["assets/models/rat_clips.bin", "assets/models/rat_dance_clips.bin"];
const headOf = (f) => { const b = read(f); return JSON.parse(b.subarray(8, 8 + b.readUInt32LE(4)).toString("utf8")); };
const users = USERS.map((f) => read(f).toString("utf8")).join("\n"), named = (n) => new RegExp(`["'\`]${n}["'\`]|\\b${n}:`).test(users);
// what is wrong with the files as they are (nothing: up to date)
export function staleClips() {
	if (OUT.some((f) => !fs.existsSync(path.join(root, f)))) return "the baked clips are missing";
	const h = headOf(OUT[0]), key = crypto.createHash("sha256"); for (const f of INPUTS) key.update(read(f)); if (h.key !== key.digest("hex").slice(0, 16)) return "the baked clips are older than what they are made from";
	const has = new Set(h.clips.map((c) => c[0])), no = h.others.filter((n) => !has.has(n) && named(n)); return no.length ? `a script names clips that are not in the file: ${no.join(", ")}` : null;
}
if (process.argv[1] && path.resolve(process.argv[1]) === path.join(root, "tools/bake_clips.mjs")) await bake();

async function bake() {
	const opt = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; }, ROT = +opt("rot", 0.15), POS = +opt("pos", 4e-5);
	globalThis.self = globalThis;
	const THREE = await import("three"), { GLTFLoader } = await import("three/addons/loaders/GLTFLoader.js"), { MeshoptDecoder } = await import("three/addons/libs/meshopt_decoder.module.js");
	const rig = await import("../src/characters/rig.js"), idle = await import("../src/characters/idle_clips.js"), { writeClips } = await import("../src/characters/clips_file.js");
	await MeshoptDecoder.ready; const L = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), warn = console.warn; console.warn = (...a) => { if (!/load texture|Unknown extension/.test(String(a[0]))) warn(...a); };
	const load = (f) => { const b = read(f); return L.parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), ""); };
	const [rat, anims, dances] = await Promise.all(INPUTS.slice(0, 3).map(load)), raw = anims.animations.map((c) => c.name).concat(dances.animations.map((c) => c.name));
	// 1. the kitchen work, put right and with the clips for the time between
	const tucked = idle.tuckFeet(anims).length, planted = idle.plantPaws(anims), feet = [idle.fitFeet(anims, rat.scene), idle.fitFeet(dances, rat.scene)], made = idle.addIdleClips(anims).length;
	console.log(`${tucked} clips with the feet back under the rat, ${planted} let down to the floor, ${made} made; feet fitted: ${JSON.stringify(feet)}`);
	// 2. onto the skeleton of the model
	const meta = [rig.readAnimMeta(anims), rig.readAnimMeta(dances)], prop = (g) => ({ L: rig.propCorrection(g.scene, rat.scene, "L").toArray(), R: rig.propCorrection(g.scene, rat.scene, "R").toArray() }), corr = prop(anims);
	const fitted = [rig.retargetClips(anims.animations, anims.scene, rat.scene), rig.retargetClips(dances.animations, dances.scene, rat.scene)];
	// 3. only the keys that are needed
	const rest = {}; rat.scene.traverse((o) => { rest[o.name] ||= o; });
	const ang = (a, b) => (2 * Math.acos(Math.min(1, Math.abs(a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]))) * 180) / Math.PI, far = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), qa = new THREE.Quaternion(), qb = new THREE.Quaternion();
	const mid = (a, b, u) => (a.length === 4 ? qa.fromArray(a).slerp(qb.fromArray(b), u).toArray() : a.map((x, i) => x + (b[i] - x) * u));
	let keysIn = 0, keysOut = 0;
	const slim = (c) => {
		const frames = Math.max(1, Math.round(c.duration * (c.name === "nap" ? 15 : 30))), tracks = [];
		for (const t of c.tracks) {
			if (!/quaternion$|^hips.position$/.test(t.name)) continue; // (turns, and where the hips are: all that the rig takes)
			const bone = t.name.split(".")[0], turn = /quaternion$/.test(t.name), I = t.createInterpolant(), V = []; keysIn += t.times.length;
			for (let f = 0; f <= frames; f++) { const v = Array.from(I.evaluate(Math.min((c.duration * f) / frames, t.times.at(-1)))); if (turn && f && v.reduce((s, x, i) => s + x * V[f - 1][i], 0) < 0) for (let i = 0; i < 4; i++) v[i] = -v[i]; V.push(v); }
			const off = turn ? ang : far, tol = turn ? ROT * (/^(tail|ear|finger)/.test(bone) ? 2 : 1) : POS;
			if (V.every((v) => off(v, V[0]) <= tol)) { const r = rest[bone]; if (r && turn && V.every((v) => off(v, r.quaternion.toArray()) < 0.01)) { tracks.push({ bone, keys: [0], values: [r.quaternion.toArray()] }); keysOut++; continue; } tracks.push({ bone, keys: [0], values: [V[0]] }); keysOut++; continue; }
			const keys = [0]; let a = 0;
			while (a < frames) { // as far as a straight line still does
				let b = a + 1; for (let e = a + 2; e <= frames; e++) { let ok = true; for (let j = a + 1; j < e && ok; j++) ok = off(mid(V[a], V[e], (j - a) / (e - a)), V[j]) <= tol; if (!ok) break; b = e; }
				keys.push(b); a = b;
			}
			tracks.push({ bone, keys, values: keys.map((k) => V[k]) }); keysOut += keys.length;
		}
		return { name: c.name, duration: c.duration, frames, tracks };
	};
	const to = (d) => (k, v) => (typeof v === "number" && !Number.isInteger(v) ? Math.round(v * d) / d : v), again = (v, d) => JSON.parse(JSON.stringify(v), to(d));
	const pick = (m, names) => Object.fromEntries(Object.entries(m).filter(([n]) => names.has(n)).map(([n, x]) => { const y = again(x, 1e5); if (y.face) y.face = again(y.face, 1e3); for (const f of y.tool?.frames || []) for (let i = 3; i < 7; i++) f[i] = Math.round(f[i] * 1e4) / 1e4; return [n, y]; }));
	const all = [...fitted[0], ...fitted[1]], metaAll = { ...meta[1], ...meta[0] }, work = new Set(all.filter((c) => named(c.name) || !raw.includes(c.name)).map((c) => c.name));
	for (const n of work) for (const m of JSON.stringify(metaAll[n]?.crew || {}).match(/"[a-z_]+"/g) || []) if (all.some((c) => c.name === m.slice(1, -1))) work.add(m.slice(1, -1)); // (who works with whom)
	const dance = new Set(fitted[1].map((c) => c.name).filter((n) => !work.has(n))), key = crypto.createHash("sha256"); for (const f of INPUTS) key.update(read(f));
	for (const [i, names] of [work, dance].entries()) {
		const file = writeClips(all.filter((c) => names.has(c.name)).map(slim), { meta: pick(metaAll, names), ...(i ? {} : { propCorr: corr, key: key.digest("hex").slice(0, 16), others: raw.filter((n) => !names.has(n)) }) });
		fs.writeFileSync(path.join(root, OUT[i]), file); console.log(`${OUT[i]}: ${names.size} clips, ${(file.length / 1024).toFixed(0)} KB, ${(zlib.gzipSync(file, { level: 9 }).length / 1024).toFixed(0)} KB packed`);
	}
	console.log(`keys: ${keysIn} -> ${keysOut}`);
}
