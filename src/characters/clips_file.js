// The rats' clips as the page loads them: one small file with every clip already fitted to rat.glb (tools/bake_clips.mjs
// writes it from rat_anims.glb and rat_dances.glb). Reading it takes a few ms; working the clips out took 1.2 s of every visit.
//
//   const lib = readClips(arrayBuffer)   -> {animations: [AnimationClip], meta, propCorr: {L, R} (Matrix4)}
//   await loadClips(url)                 the same, fetched
//   writeClips(clips, extra)             -> Uint8Array (tools only)
//
// The file: "RATC", length of the header, header (JSON), then the numbers, low bytes first and high bytes after them (that
// packs better). Of each track only the key times that are needed are kept, as steps of the clip's own frame time, and
// each value as the difference from the one before. Of a turn's four numbers three are kept: the fourth follows from them.
import * as THREE from "three";

const Q = 4095; // steps per unit of a quaternion's numbers (0.02 degrees)
const M = 1e5; // and per metre

export function readClips(buf) {
	const dv = new DataView(buf); if (dv.getUint32(0, true) !== 0x43544152) throw new Error("not a clips file");
	const len = dv.getUint32(4, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, len))), b = new Uint8Array(buf, 8 + len), n = b.length / 2;
	let at = 0; const next = () => { const v = b[at] | (b[at + n] << 8); at++; return v > 32767 ? v - 65536 : v; };
	const animations = head.clips.map(([name, duration, frames, tracks]) => new THREE.AnimationClip(name, duration, tracks.map(([bone, keys, left]) => { // (left: which number of a turn is left out, and its sign; 0: none)
		const pos = bone < 0, k = pos ? 3 : 4, gone = Math.abs(left || 0) - 1, times = new Float32Array(keys), v = new Float32Array(keys * k), is = pos ? M : Q; bone = head.bones[pos ? -1 - bone : bone];
		for (let i = 0, f = 0; i < keys; i++) { f += next(); times[i] = (f / frames) * duration; }
		for (let c = 0; c < k; c++) if (c !== gone) for (let i = 0, x = 0; i < keys; i++) { x += next(); v[i * k + c] = x / is; }
		if (pos) return new THREE.VectorKeyframeTrack(bone + ".position", times, v);
		if (gone >= 0) for (let i = 0; i < v.length; i += 4) v[i + gone] = Math.sign(left) * Math.sqrt(Math.max(0, 1 - v[i] ** 2 - v[i + 1] ** 2 - v[i + 2] ** 2 - v[i + 3] ** 2));
		for (let i = 0; i < v.length; i += 4) { const l = 1 / Math.hypot(v[i], v[i + 1], v[i + 2], v[i + 3]); v[i] *= l; v[i + 1] *= l; v[i + 2] *= l; v[i + 3] *= l; }
		return new THREE.QuaternionKeyframeTrack(bone + ".quaternion", times, v);
	})));
	const propCorr = head.propCorr && { L: new THREE.Matrix4().fromArray(head.propCorr.L), R: new THREE.Matrix4().fromArray(head.propCorr.R) };
	return { animations, meta: head.meta, propCorr };
}

export async function loadClips(url) {
	const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`);
	return readClips(await r.arrayBuffer());
}

// clips: [{name, duration, frames, tracks: [{bone, keys: [frame..], values: [[..]..] (4: a turn, 3: a place)}]}]
export function writeClips(clips, extra = {}) {
	const bones = [], nums = [], id = (b) => { let i = bones.indexOf(b); if (i < 0) i = bones.push(b) - 1; return i; };
	const list = clips.map((c) => [c.name, c.duration, c.frames, c.tracks.map((t) => {
		const pos = t.values[0].length === 3, i = id(t.bone); let f = 0; for (const k of t.keys) { nums.push(k - f); f = k; }
		let left = 0, sure = 0.45; if (!pos) for (let k = 0; k < 4; k++) { const v = t.values.map((x) => x[k]), a = Math.min(...v), z = Math.max(...v), m = a > 0 ? a : z < 0 ? -z : 0; if (m > sure) { sure = m; left = a > 0 ? k + 1 : -k - 1; } }
		for (let k = 0; k < t.values[0].length; k++) if (k !== Math.abs(left) - 1) { let x = 0; for (const v of t.values) { const y = Math.round(v[k] * (pos ? M : Q)); nums.push(y - x); x = y; } }
		return [pos ? -1 - i : i, t.keys.length, ...(left ? [left] : [])];
	})]);
	if (nums.some((x) => x < -32768 || x > 32767)) throw new Error("a step too large for the file");
	const head = new TextEncoder().encode(JSON.stringify({ bones, clips: list, ...extra })), out = new Uint8Array(8 + head.length + nums.length * 2), dv = new DataView(out.buffer);
	dv.setUint32(0, 0x43544152, true); dv.setUint32(4, head.length, true); out.set(head, 8);
	nums.forEach((x, i) => { out[8 + head.length + i] = x & 255; out[8 + head.length + nums.length + i] = (x >> 8) & 255; });
	return out;
}
