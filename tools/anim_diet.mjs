// Shrink the rat clip glbs (rat_anims.glb, rat_dances.glb) without changing their runtime contract.
// SPEC §25 (page <= 5 MB). Notes, numbers and the reasoning: docs/agent-notes/assets-anim.md.
//
// Usage:
//   node tools/anim_diet.mjs [--keep all|<file>] [--keep-dances all|<file>] [--rot 0.2] [--pos 1e-4] [--drop 0.3] [--qbits 10]
//                            [--src <dir>] [--out <dir>]
//   --keep         clips of rat_anims.glb to keep: "all" (default) or a file (JSON array, or names separated by spaces/newlines, # comments)
//   --keep-dances  same for rat_dances.glb (default all; dance_* names)
//   --rot          key-reduction tolerance for rotations, degrees (every bone, every dropped frame)
//   --pos          key-reduction tolerance for translations, metres
//   --drop         a track whose every frame is within this many degrees (or --pos metres) of the node's rest
//                  is dropped; one within it of a constant is stored as a single key
//   --qbits        bits of the meshopt QUATERNION filter (default 10; gltf-transform alone always uses 16)
//   --src          the UNdieted glbs (default assets/build/diet_src; extracted from git @ SRC_REV when missing)
//   --out          output dir (default assets/models)
// Never feed the diet its own output: after the animation/dance track rebuilds a raw glb, put it in --src and re-run.
//
// Per clip:
//   1. every channel is sampled on the clip's key grid (the union of its key times, i.e. the 30 fps / 15-per-beat
//      frames). Tracks at rest (within --drop) are dropped; constant tracks become one key.
//   2. ONE shared, reduced time grid per clip: a frame is dropped only if every remaining track still reproduces
//      it within --rot / --pos (slerp / lerp from the kept neighbours). One input accessor per clip instead of
//      one per track — JSON (accessor + sampler + channel ~300 B per track) dominated the old files.
//      It also keeps rig.retargetClips correct: it samples EVERY bone at clip.tracks[0].times, so track 0 must
//      carry the full grid (it does: all multi-key tracks share it, and track 0 is always a multi-key one).
//   3. why dropping at-rest tracks is safe: retargetClips (active for both files, rests differ) re-densifies, i.e.
//      every retargeted clip gets a track for every bone ANY clip animates, sampled from the source mixer where
//      an untracked bone sits at its rest pose. tools/anim_verify.mjs checks the whole runtime path.
//   4. extras (anim_meta / dance_meta JSON strings): entries of dropped clips removed, non-integers rounded to 5 dp.
//   5. EXT_meshopt_compression, FILTER mode: rotations -> QUATERNION filter (--qbits), translations -> EXPONENTIAL.
//   6. the default "interpolation":"LINEAR" is stripped from the sampler JSON.
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS, EXTMeshoptCompression } from "@gltf-transform/extensions";
import { dedup } from "@gltf-transform/functions";
import { MeshoptEncoder, MeshoptDecoder } from "meshoptimizer";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const SRC_REV = "2f25861"; // last commit whose assets/models/rat_{anims,dances}.glb are the raw (undieted) files
const args = process.argv.slice(2);
const opt = { keep: "all", keepDances: "all", rot: 0.2, pos: 1e-4, drop: 0.3, qbits: 10, src: path.join(root, "assets/build/diet_src"), out: path.join(root, "assets/models") };
for (let i = 0; i < args.length; i++) {
	const a = args[i];
	if (a === "--keep") opt.keep = args[++i];
	else if (a === "--keep-dances") opt.keepDances = args[++i];
	else if (a === "--rot") opt.rot = Number(args[++i]);
	else if (a === "--pos") opt.pos = Number(args[++i]);
	else if (a === "--drop") opt.drop = Number(args[++i]);
	else if (a === "--qbits") opt.qbits = Number(args[++i]);
	else if (a === "--src") opt.src = path.resolve(args[++i]);
	else if (a === "--out") opt.out = path.resolve(args[++i]);
	else throw new Error("unknown arg " + a);
}
const readKeep = (k) => {
	if (!k || k === "all") return null;
	const txt = fs.readFileSync(k, "utf8").trim();
	const list = txt.startsWith("[") ? JSON.parse(txt) : txt.split(/\r?\n/).flatMap((l) => l.replace(/#.*/, "").trim().split(/[\s,]+/)).filter(Boolean);
	return new Set(list);
};

await MeshoptEncoder.ready; await MeshoptDecoder.ready;
// gltf-transform hard-codes 16 bits for the QUATERNION filter; --qbits overrides it (4..16)
const encoder = Object.assign(Object.create(MeshoptEncoder), { encodeFilterQuat: (a, c, s, b) => MeshoptEncoder.encodeFilterQuat(a, c, s, Math.min(b, opt.qbits)) });
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.encoder": encoder, "meshopt.decoder": MeshoptDecoder });

fs.mkdirSync(opt.src, { recursive: true });
for (const f of ["rat_anims.glb", "rat_dances.glb"]) {
	const s = path.join(opt.src, f);
	if (fs.existsSync(s)) continue;
	fs.writeFileSync(s, execFileSync("git", ["-C", root, "show", `${SRC_REV}:assets/models/${f}`], { maxBuffer: 1 << 28 }));
	console.log(`extracted raw ${f} @ ${SRC_REV} -> ${path.relative(root, s)}`);
}

const DEG = 180 / Math.PI;
const qnorm = (o) => { const n = Math.hypot(...o); return o.map((v) => v / n); };
function slerp(a, b, t) {
	let [bx, by, bz, bw] = b, d = a[0] * bx + a[1] * by + a[2] * bz + a[3] * bw;
	if (d < 0) { bx = -bx; by = -by; bz = -bz; bw = -bw; d = -d; }
	let k0 = 1 - t, k1 = t;
	if (d < 0.9995) { const th = Math.acos(d), s = Math.sin(th); k0 = Math.sin((1 - t) * th) / s; k1 = Math.sin(t * th) / s; }
	return qnorm([a[0] * k0 + bx * k1, a[1] * k0 + by * k1, a[2] * k0 + bz * k1, a[3] * k0 + bw * k1]);
}
const qang = (a, b) => 2 * Math.acos(Math.min(1, Math.abs(a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3]))) * DEG;
const vdist = (a, b) => Math.hypot(...a.map((v, k) => v - b[k]));
// sample a LINEAR (or STEP) track at time t
function sampleAt(times, vals, n, t, rot, step) {
	const last = times.length - 1, el = (i) => Array.from(vals.slice(i * n, i * n + n));
	if (t <= times[0]) return el(0);
	if (t >= times[last]) return el(last);
	let i = 0; while (times[i + 1] < t) i++;
	if (step) return el(i);
	const u = (t - times[i]) / (times[i + 1] - times[i]);
	const a = el(i), b = el(i + 1);
	return rot ? slerp(a, b, u) : a.map((v, k) => v + (b[k] - v) * u);
}
// glTF defaults gltf-transform writes anyway: sampler "interpolation":"LINEAR", accessor "normalized":false and
// "byteOffset":0 (GLTFLoader treats missing as the same). ~45 B per track raw; little after the host's gzip.
function stripDefaults(glb) {
	const dv = new DataView(glb.buffer, glb.byteOffset, glb.byteLength);
	const jlen = dv.getUint32(12, true);
	const js = JSON.parse(new TextDecoder().decode(glb.subarray(20, 20 + jlen)));
	for (const a of js.animations || []) for (const s of a.samplers) if (s.interpolation === "LINEAR") delete s.interpolation;
	for (const a of js.accessors || []) { if (a.normalized === false) delete a.normalized; if (a.byteOffset === 0) delete a.byteOffset; }
	let j = new TextEncoder().encode(JSON.stringify(js));
	const pad = (4 - (j.length % 4)) % 4;
	const jp = new Uint8Array(j.length + pad); jp.set(j); jp.fill(0x20, j.length);
	const rest = glb.subarray(20 + jlen); // BIN chunk header + data, untouched
	const out = new Uint8Array(12 + 8 + jp.length + rest.length);
	const o = new DataView(out.buffer);
	o.setUint32(0, 0x46546c67, true); o.setUint32(4, 2, true); o.setUint32(8, out.length, true);
	o.setUint32(12, jp.length, true); o.setUint32(16, 0x4e4f534a, true);
	out.set(jp, 20); out.set(rest, 20 + jp.length);
	return out;
}
const round5 = (k, v) => (typeof v === "number" && !Number.isInteger(v) ? Math.round(v * 1e5) / 1e5 : v);

fs.mkdirSync(opt.out, { recursive: true });
async function diet(file, keep, metaKeys) {
	const src = path.join(opt.src, file), dst = path.join(opt.out, file);
	const inBytes = fs.statSync(src).size;
	const doc = await io.read(src);
	const r = doc.getRoot();
	const buf = r.listBuffers()[0];
	const st = { clipsIn: 0, clipsOut: 0, tracksIn: 0, tracksOut: 0, dropRest: 0, constant: 0, framesIn: 0, framesOut: 0 };
	const allNames = new Set(r.listAnimations().map((a) => a.getName())), kept = new Set();
	const acc = (type, arr) => doc.createAccessor().setType(type).setArray(arr).setBuffer(buf);
	const unmatched = keep ? [...keep].filter((n) => !allNames.has(n)) : [];
	if (unmatched.length) console.warn(`  ! ${file}: --keep names not in the file: ${unmatched.join(", ")}`);
	for (const anim of r.listAnimations()) {
		st.clipsIn++; st.tracksIn += anim.listChannels().length;
		const old = { ch: anim.listChannels(), s: anim.listSamplers() };
		if (keep && !keep.has(anim.getName())) { old.ch.forEach((c) => c.dispose()); old.s.forEach((s) => s.dispose()); anim.dispose(); continue; }
		st.clipsOut++; kept.add(anim.getName());
		const grid = new Set();
		for (const s of old.s) for (const t of s.getInput().getArray()) grid.add(Math.round(t * 1e6));
		const T = [...grid].sort((a, b) => a - b).map((t) => t / 1e6);
		st.framesIn += T.length;
		// 1. sample + classify
		const anim_ = [], constant = [];
		for (const ch of old.ch) {
			const node = ch.getTargetNode(), p = ch.getTargetPath(), s = ch.getSampler();
			if (!["rotation", "translation", "scale"].includes(p)) throw new Error(`${anim.getName()}: unsupported path ${p}`);
			if (s.getInterpolation() === "CUBICSPLINE") throw new Error(`${anim.getName()}: CUBICSPLINE not supported`);
			const rot = p === "rotation", n = rot ? 4 : 3, step = s.getInterpolation() === "STEP";
			const ti = s.getInput().getArray(), vo = s.getOutput().getArray();
			if (s.getOutput().getNormalized()) throw new Error("normalized source output: decode first");
			const V = T.map((t) => sampleAt(ti, vo, n, t, rot, step));
			const rest = rot ? node.getRotation() : p === "translation" ? node.getTranslation() : node.getScale();
			const dist = rot ? qang : vdist, tol = rot ? opt.drop : opt.pos;
			if (!step && V.every((v) => dist(v, rest) <= tol)) { st.dropRest++; continue; }
			if (!step && V.every((v) => dist(v, V[0]) <= tol)) { constant.push({ node, p, v: V[0] }); continue; }
			anim_.push({ node, p, rot, step, V, tol: rot ? opt.rot : opt.pos, dist });
		}
		// 2. one shared reduced grid
		const N = T.length, keepF = new Uint8Array(N);
		keepF[0] = keepF[N - 1] = 1;
		// keep the last-but-one frame too: retargetClips samples its source with a LoopRepeat action, so its key at
		// t = duration wraps to the frame-0 pose; the final segment must stay one source frame long, as before
		if (N > 2) keepF[N - 2] = 1;
		const fits = (a, b) => {
			for (const tr of anim_) for (let j = a + 1; j < b; j++) {
				const u = (T[j] - T[a]) / (T[b] - T[a]);
				const est = tr.step ? tr.V[a] : tr.rot ? slerp(tr.V[a], tr.V[b], u) : tr.V[a].map((v, k) => v + (tr.V[b][k] - v) * u);
				if (tr.dist(est, tr.V[j]) > tr.tol) return false;
			}
			return true;
		};
		// a STEP track needs every change kept exactly
		for (const tr of anim_) if (tr.step) for (let j = 1; j < N; j++) if (tr.dist(tr.V[j], tr.V[j - 1]) > 0) keepF[j] = 1;
		let a = 0;
		for (let i = 1; i < N - 1; i++) {
			if (keepF[i]) { a = i; continue; }
			if (!fits(a, i + 1)) { keepF[i] = 1; a = i; }
		}
		const idx = [...keepF.keys()].filter((i) => keepF[i]);
		st.framesOut += idx.length;
		// 3. rebuild channels: multi-key tracks first (track 0 carries the clip grid for retargetClips)
		old.ch.forEach((c) => c.dispose()); old.s.forEach((s) => s.dispose());
		const input = acc("SCALAR", new Float32Array(idx.map((i) => T[i])));
		const one = acc("SCALAR", new Float32Array([0]));
		const add = (node, p, inp, vals, interp) => {
			const s = doc.createAnimationSampler().setInterpolation(interp).setInput(inp).setOutput(acc(p === "rotation" ? "VEC4" : "VEC3", new Float32Array(vals)));
			anim.addSampler(s).addChannel(doc.createAnimationChannel().setTargetNode(node).setTargetPath(p).setSampler(s));
		};
		if (!anim_.length) {
			// a clip entirely at rest / constant still needs its duration: keep a 2-key rest track
			const first = constant[0] || null;
			if (!first) throw new Error(`${anim.getName()}: every track at rest`);
			add(first.node, first.p, acc("SCALAR", new Float32Array([T[0], T[N - 1]])), [...first.v, ...first.v], "LINEAR");
			constant.shift();
		}
		anim_.sort((x, y) => (y.node.getName() === "hips" && y.p === "rotation") - (x.node.getName() === "hips" && x.p === "rotation"));
		for (const tr of anim_) add(tr.node, tr.p, input, idx.flatMap((i) => tr.V[i]), tr.step ? "STEP" : "LINEAR");
		for (const c of constant) add(c.node, c.p, one, c.v, "LINEAR");
		st.constant += constant.length;
		st.tracksOut += anim.listChannels().length;
	}
	if (!st.clipsOut) throw new Error(`${file}: the keep list matches no clip`);
	for (const a of r.listAccessors()) if (!a.listParents().some((p) => p.propertyType !== "Root")) a.dispose();
	await doc.transform(dedup({ propertyTypes: ["Accessor"] }));
	// 4. meta
	for (const node of r.listNodes()) {
		const ex = node.getExtras();
		let touched = false;
		for (const k of metaKeys) {
			if (ex[k] === undefined) continue;
			const isStr = typeof ex[k] === "string";
			const m = isStr ? JSON.parse(ex[k]) : ex[k];
			const out = {};
			for (const [name, v] of Object.entries(m)) if (!keep || kept.has(name) || !allNames.has(name)) out[name] = v; // non-clip keys stay
			const s = JSON.stringify(out, round5);
			ex[k] = isStr ? s : JSON.parse(s);
			touched = true;
		}
		if (touched) node.setExtras(ex);
	}
	// 5. compression
	doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.FILTER });
	fs.writeFileSync(dst, stripDefaults(await io.writeBinary(doc)));
	const outBytes = fs.statSync(dst).size;
	console.log(`${file}: ${inBytes} -> ${outBytes} B  clips ${st.clipsIn}->${st.clipsOut}  tracks ${st.tracksIn}->${st.tracksOut} (dropped at rest ${st.dropRest}, single-key ${st.constant})  frames ${st.framesIn}->${st.framesOut}`);
	return { file, inBytes, outBytes, ...st };
}

const res = [await diet("rat_anims.glb", readKeep(opt.keep), ["anim_meta"]), await diet("rat_dances.glb", readKeep(opt.keepDances), ["dance_meta"])];
console.log(`total ${res.reduce((a, r) => a + r.inBytes, 0)} -> ${res.reduce((a, r) => a + r.outBytes, 0)} B  (rot ${opt.rot}° pos ${opt.pos} m drop ${opt.drop}°)`);
