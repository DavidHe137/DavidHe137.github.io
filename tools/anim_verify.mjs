// Verify the dieted rat glbs against the originals through the real runtime path (headless three, no browser).
// Needs three in tools/node_modules:  (cd tools && npm i --no-save three@0.187.0)
//
// Usage: node tools/anim_verify.mjs [--old <dir>] [--new <dir>] [--samples 10] [--max-deg 0.5]
//   --old  dir with the original rat.glb / rat_anims.glb / rat_dances.glb (default assets/build/diet_src, plus
//          rat.glb from git @ the diet's SRC_REV when missing there)
//   --new  dir with the new files (default assets/models)
// Asserts, per file (anims, dances):
//   - the same clip names, durations within 1 ms
//   - every track binds to a node of the NEW rat.glb (PropertyBinding.sanitizeNodeName, as GLTFLoader does)
//   - runtime path (dance_bridge + director): dances retargeted onto the anims skeleton, appended to the anims
//     clips, all retargeted onto rat.glb; each clip sampled at --samples times: every bone's local quaternion
//     within --max-deg of the original, hips position within 0.2 mm
//   - the same, raw (no retarget) on the clip's own skeleton
//   - anim_meta / dance_meta: same keys per kept clip, numbers within 1e-5
// Also checks rat.glb (old vs new): node names, bone rest TRS, morph target names, mesh names.
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const args = process.argv.slice(2);
const opt = { old: path.join(root, "assets/build/diet_src"), new: path.join(root, "assets/models"), samples: 10, maxDeg: 0.5, rev: "2f25861", json: "" };
for (let i = 0; i < args.length; i++) {
	const a = args[i];
	if (a === "--old") opt.old = path.resolve(args[++i]);
	else if (a === "--new") opt.new = path.resolve(args[++i]);
	else if (a === "--samples") opt.samples = Number(args[++i]);
	else if (a === "--max-deg") opt.maxDeg = Number(args[++i]);
	else if (a === "--json") opt.json = path.resolve(args[++i]);
	else throw new Error("unknown arg " + a);
}
for (const f of ["rat.glb", "rat_anims.glb", "rat_dances.glb"]) {
	const p = path.join(opt.old, f);
	if (!fs.existsSync(p)) { fs.mkdirSync(opt.old, { recursive: true }); fs.writeFileSync(p, execFileSync("git", ["-C", root, "show", `${opt.rev}:assets/models/${f}`], { maxBuffer: 1 << 28 })); }
}
// rig.js imports bare "three": load a copy from tools/ so it resolves to tools/node_modules/three
const rigTmp = path.join(root, "tools", ".anim_verify_rig.mjs");
fs.writeFileSync(rigTmp, fs.readFileSync(path.join(root, "src/characters/rig.js")));
const rig = await import(rigTmp).finally(() => fs.rmSync(rigTmp));

await MeshoptDecoder.ready;
const origWarn = console.warn;
console.warn = (...a) => { if (!/Couldn't load texture|Unknown extension/.test(String(a[0]))) origWarn(...a); };
async function load(p) {
	const b = fs.readFileSync(p);
	const l = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
	return await new Promise((res, rej) => l.parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength), "", res, rej));
}
const set = (dir) => Promise.all(["rat.glb", "rat_anims.glb", "rat_dances.glb"].map((f) => load(path.join(dir, f))));
const [O, N] = [await set(opt.old), await set(opt.new)];
const fails = [];
const fail = (m) => { fails.push(m); if (fails.length < 40) console.log("  FAIL " + m); };
const report = { files: {} };

// --- rat.glb
{
	const names = (g) => { const s = []; g.scene.traverse((o) => s.push(o.name)); return new Set(s); };
	const on = names(O[0]), nn = names(N[0]);
	const missing = [...on].filter((n) => !nn.has(n));
	// the fur/matte `body` mesh moved to rat_full.glb on purpose
	const allowed = new Set(["body"]);
	for (const n of missing) if (!allowed.has(n)) fail(`rat.glb: node '${n}' missing`);
	const bones = (g) => { const m = {}; g.scene.traverse((o) => { if (o.isBone) m[o.name] = o; }); return m; };
	const ob = bones(O[0]), nb = bones(N[0]);
	let maxP = 0, maxQ = 0;
	for (const [n, b] of Object.entries(ob)) {
		const c = nb[n];
		if (!c) { fail(`rat.glb: bone ${n} missing`); continue; }
		maxP = Math.max(maxP, b.position.distanceTo(c.position)); maxQ = Math.max(maxQ, b.quaternion.angleTo(c.quaternion));
	}
	const morphs = (g) => { const m = {}; g.scene.traverse((o) => { if (o.isMesh && o.morphTargetDictionary) m[o.name] = Object.keys(o.morphTargetDictionary).sort().join(","); }); return m; };
	const om = morphs(O[0]), nm = morphs(N[0]);
	for (const [k, v] of Object.entries(om)) if (!allowed.has(k) && nm[k] !== v) fail(`rat.glb: morphs of ${k}: ${nm[k]} != ${v}`);
	// POSITION and morph deltas must stay float (CPU morph bake in metres); vertex data equal for kept attributes
	const geo = (g) => { const m = {}; g.scene.traverse((o) => { if (o.isMesh) m[o.name] = o.geometry; }); return m; };
	const og = geo(O[0]), ng = geo(N[0]);
	let maxPosErr = 0;
	for (const [k, g] of Object.entries(ng)) {
		if (!(g.attributes.position.array instanceof Float32Array)) fail(`rat.glb: ${k} POSITION not float`);
		for (const a of g.morphAttributes.position || []) if (!(a.array instanceof Float32Array)) fail(`rat.glb: ${k} morph POSITION not float`);
		const o = og[k];
		if (!o || o.attributes.position.count !== g.attributes.position.count) { fail(`rat.glb: ${k} vertex count`); continue; }
		// meshopt reorder permutes vertices: compare as sorted position sets
		const key = (geom) => { const p = geom.attributes.position, s = []; for (let i = 0; i < p.count; i++) s.push([p.getX(i), p.getY(i), p.getZ(i)]); return s.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]); };
		const A = key(o), B = key(g);
		A.forEach((v, i) => { maxPosErr = Math.max(maxPosErr, Math.hypot(v[0] - B[i][0], v[1] - B[i][1], v[2] - B[i][2])); });
	}
	if (maxPosErr > 1e-7) fail(`rat.glb: positions moved by ${maxPosErr}`);
	console.log(`rat.glb: meshes ${Object.keys(ng).join(" ")}; positions/morph deltas float, max position change ${maxPosErr}`);
	report.rat = { maxPosErr, attributes: Object.fromEntries(Object.entries(ng).map(([k, g]) => [k, Object.keys(g.attributes)])), missingNodes: missing, boneRestMaxPos: maxP, boneRestMaxDeg: (maxQ * 180) / Math.PI, morphs: nm };
	console.log(`rat.glb: nodes ${on.size} -> ${nn.size} (missing: ${missing.join(", ") || "none"}), bones ${Object.keys(nb).length}, rest max ${maxP.toExponential(2)} m / ${((maxQ * 180) / Math.PI).toExponential(2)}°`);
}

// --- clips
const sameMeta = (a, b, where) => {
	if (typeof a === "number" && typeof b === "number") { if (Math.abs(a - b) > 1.01e-5) fail(`${where}: ${a} != ${b}`); return; }
	if (Array.isArray(a)) { if (!Array.isArray(b) || a.length !== b.length) return fail(`${where}: array length`); a.forEach((v, i) => sameMeta(v, b[i], `${where}[${i}]`)); return; }
	if (a && typeof a === "object") { for (const k of Object.keys(a)) sameMeta(a[k], b?.[k], `${where}.${k}`); if (b) for (const k of Object.keys(b)) if (!(k in a)) fail(`${where}: extra key ${k}`); return; }
	if (a !== b) fail(`${where}: ${JSON.stringify(a)} != ${JSON.stringify(b)}`);
};
const ratNodes = new Set(); N[0].scene.traverse((o) => ratNodes.add(o.name));
const newClipNames = new Set([...N[1].animations, ...N[2].animations].map((c) => c.name));

// rig.retargetClips samples every bone at clip.tracks[0].times only. The raw files had a sparse track 0 (hips,
// after anim_resample.py) in 99/109 + 21/28 clips, so the SHIPPED runtime clips were coarse (dance_rear_base: 2
// keys). The reference is therefore the original data with track 0 re-sampled on the clip's full key grid.
function densify(clips) {
	return clips.map((c) => {
		const T = [...new Set(c.tracks.flatMap((t) => Array.from(t.times)))].sort((a, b) => a - b);
		const t0 = c.tracks[0], it = t0.createInterpolant(), n = t0.getValueSize(), v = new Float32Array(T.length * n);
		T.forEach((t, i) => v.set(it.evaluate(t), i * n));
		const d = new t0.constructor(t0.name, T, v);
		return new THREE.AnimationClip(c.name, c.duration, [d, ...c.tracks.slice(1)]);
	});
}
function pathClips(S, fix) {
	// dance_bridge.prepareDirectorDance + director: dances -> anims skeleton, appended, all -> rat
	const [rat, an, da] = S;
	const f = fix ? densify : (x) => x;
	const d = rig.retargetClips(f(da.animations), da.scene, an.scene);
	const anC = f(an.animations);
	const have = new Set(anC.map((c) => c.name));
	const all = [...anC, ...d.filter((c) => !have.has(c.name))];
	const dst = rat.scene.clone(true);
	return { clips: rig.retargetClips(all, an.scene, dst), dst };
}
function sampler(rootObj, clips) {
	const mixer = new THREE.AnimationMixer(rootObj);
	// every node any clip animates, plus every bone
	const tracked = new Set(clips.flatMap((c) => c.tracks.map((t) => THREE.PropertyBinding.parseTrackName(t.name).nodeName)));
	const bones = []; rootObj.traverse((o) => { if (o.isBone || tracked.has(o.name)) bones.push(o); });
	const byName = Object.fromEntries(clips.map((c) => [c.name, c]));
	return (name, t) => {
		const a = mixer.clipAction(byName[name]); a.reset().play(); mixer.setTime(t);
		const out = {}; for (const b of bones) out[b.name] = [b.quaternion.clone(), b.position.clone()];
		a.stop(); mixer.uncacheAction(byName[name]);
		return out;
	};
}
function compare(label, oClips, oRoot, nClips, nRoot, only) {
	const so = sampler(oRoot, oClips), sn = sampler(nRoot, nClips);
	const nBy = Object.fromEntries(nClips.map((c) => [c.name, c]));
	let worst = { deg: 0 }, worstP = 0, n = 0;
	const perClip = {};
	for (const c of oClips) {
		if (only && !only.has(c.name)) continue;
		if (!nBy[c.name]) continue;
		let cw = 0;
		for (let k = 0; k < opt.samples; k++) {
			const t = (c.duration * k) / (opt.samples - 1) * 0.9999;
			const a = so(c.name, t), b = sn(c.name, t);
			for (const [bn, [q, p]] of Object.entries(a)) {
				// normalise first: 16-bit normalized-int quaternions are unit only to ~2e-5, and acos(|dot|) near 1
				// turns that into a fake ~0.8° (the runtime effect of the norm error is a 4e-5 scale, nothing)
				const deg = (q.clone().normalize().angleTo(b[bn][0].clone().normalize()) * 180) / Math.PI;
				cw = Math.max(cw, deg);
				if (deg > worst.deg) worst = { deg, clip: c.name, bone: bn, t };
				if (bn === "hips") worstP = Math.max(worstP, p.distanceTo(b[bn][1]));
				n++;
			}
		}
		perClip[c.name] = +cw.toFixed(4);
		if (cw > opt.maxDeg) fail(`${label}: ${c.name} max ${cw.toFixed(3)}°`);
	}
	if (worstP > 2e-4) fail(`${label}: hips position off by ${worstP}`);
	console.log(`${label}: ${n} bone samples, worst ${worst.deg.toFixed(4)}° (${worst.clip} ${worst.bone} t=${worst.t?.toFixed(3)}), hips pos worst ${(worstP * 1000).toFixed(4)} mm`);
	return { worstDeg: worst.deg, worstAt: worst, hipsPosWorstM: worstP, perClip };
}

for (const [i, label, metaKey] of [[1, "rat_anims", "anim_meta"], [2, "rat_dances", "dance_meta"]]) {
	const o = O[i], nw = N[i];
	const on = o.animations.map((c) => c.name), nn = nw.animations.map((c) => c.name);
	const dropped = on.filter((n) => !nn.includes(n)), extra = nn.filter((n) => !on.includes(n));
	if (extra.length) fail(`${label}: unexpected clips ${extra}`);
	let maxDur = 0, tracksO = 0, tracksN = 0, unbound = 0;
	for (const c of nw.animations) {
		const oc = o.animations.find((x) => x.name === c.name);
		maxDur = Math.max(maxDur, Math.abs(oc.duration - c.duration));
		if (Math.abs(oc.duration - c.duration) > 1e-3) fail(`${label}: ${c.name} duration ${c.duration} != ${oc.duration}`);
		tracksO += oc.tracks.length; tracksN += c.tracks.length;
		for (const t of c.tracks) {
			const node = THREE.PropertyBinding.parseTrackName(t.name).nodeName;
			if (!ratNodes.has(THREE.PropertyBinding.sanitizeNodeName(node))) { unbound++; fail(`${label}: ${c.name} track ${t.name} binds to no rat.glb node`); }
		}
	}
	const mo = rig.readAnimMeta(o), mn = rig.readAnimMeta(nw);
	for (const n of nn) sameMeta(mo[n], mn[n], `${metaKey}.${n}`);
	for (const n of Object.keys(mn)) if (!(n in mo)) fail(`${metaKey}: extra ${n}`);
	console.log(`${label}: clips ${on.length} -> ${nn.length} (dropped ${dropped.length}), tracks ${tracksO} -> ${tracksN}, max |dur| ${(maxDur * 1000).toFixed(4)} ms, unbound ${unbound}, meta keys ${Object.keys(mo).length} -> ${Object.keys(mn).length}`);
	const raw = compare(`${label} raw`, o.animations, o.scene, nw.animations, nw.scene);
	report.files[label] = { clips: [on.length, nn.length], dropped, tracks: [tracksO, tracksN], maxDurMs: maxDur * 1000, unbound, raw };
}
const po = pathClips(O, true), pn = pathClips(N, false);
report.runtime = compare("runtime path (retargeted onto rat.glb) vs original data", po.clips, po.dst, pn.clips, pn.dst, newClipNames);
// information only: how far the shipped (sparse track 0) runtime clips were from their own data
const ps = pathClips(O, false), nF = fails.length;
report.shippedBug = compare("info: SHIPPED old runtime vs its own data", po.clips, po.dst, ps.clips, ps.dst, newClipNames);
fails.length = nF;
if (opt.json) fs.writeFileSync(opt.json, JSON.stringify(report, null, 1));
console.log(fails.length ? `FAILED: ${fails.length} problem(s)` : "OK: all checks passed");
process.exitCode = fails.length ? 1 : 0;
