// What a rat at a finished bowl eats. The clips `eat` and `eat_b` only hold the paws before the mouth; this reaches into the bowl
// for a noodle, a lump of egg or a piece of tomato, takes it to the mouth in both paws, and has it nibbled away. One bite after
// the other, as many as fit into the clip.
//
//   const B = makeBites({ids, rigs, ratObjects, parent, bowls: () => [{x, y, z, top}], sizeOf...});
//   B.reach(id, seg, t, paw)  before the rigs move: where the paws go   B.show(t)  after that: what they hold
import * as THREE from "three";
import { dishModel } from "../world/dishes.js";

const EATS = /^eat(_b)?$/, BITE = 4.2; // about how long one bite takes, s
const IN = 0.55, TAKE = 0.95, UP = 1.6, REST = 0.45; // over the rim; the food is in the paws; at the mouth; and, before the next one: paws down
const FOOD = ["noodle", "egg", "noodle", "tomato"];
const smooth = (x) => { const u = Math.max(0, Math.min(1, x)); return u * u * (3 - 2 * u); };
const at = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), m = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), side = new THREE.Vector3();

export function makeBites({ ids, rigs, ratObjects, parent, bowls }) {
	const has = {}, seen = {}; // rat -> {food: mesh} ; what it is at now
	function biteOf(id, seg, t) { // -> {u: seconds into this bite, dur, n} or null
		if (!EATS.test(seg.clip || "")) return null;
		const D = seg.t1 - seg.t0, many = Math.max(1, Math.round(D / BITE)), dur = D / many, n = Math.min(many - 1, Math.floor((t - seg.t0) / dur));
		return dur < 2.6 ? null : { u: t - seg.t0 - n * dur, dur, n: n + Math.round(seg.t0) };
	}
	return {
		reach(id, seg, t, paw) {
			seen[id] = null; const B = biteOf(id, seg, t); if (!B) return;
			const r = ratObjects[id], yaw = r.rotation.y, s = Math.sin(yaw), c = Math.cos(yaw), k = r.scale.x;
			let bowl = null, best = 0.12; for (const q of bowls()) { const d = Math.hypot(q.x - r.position.x, q.z - r.position.z), ahead = (q.x - r.position.x) * s + (q.z - r.position.z) * c; if (ahead > 0.02 && d < best && Math.abs(q.y - r.position.y) < 0.03) { best = d; bowl = q; } }
			if (!bowl) return; seen[id] = B;
			const nose = rigs[id].bone("nose") || rigs[id].bone("head"); nose.getWorldPosition(m);
			// at the mouth: under the nose and a little before it
			m.addScaledVector(up, -0.011 * k); m.x -= s * 0.002; m.z -= c * 0.002;
			// in the bowl: on the food, a third of the way in from the rat's side, a little to the left or the right by turns
			const an = Math.atan2(r.position.x - bowl.x, r.position.z - bowl.z) + 0.35 * ((B.n % 3) - 1), R = bowl.r * 0.62;
			at.set(bowl.x + Math.sin(an) * R, bowl.top + 0.004, bowl.z + Math.cos(an) * R);
			const dx = at.x - r.position.x, dz = at.z - r.position.z, far = Math.hypot(dx, dz), can = 0.051 * k; if (far > can) { at.x = r.position.x + dx * can / far; at.z = r.position.z + dz * can / far; at.y += Math.min(0.006, (far - can) * 0.5); } // (a small one takes what lies nearest to it)
			const over = Math.sin(Math.PI * Math.min(1, Math.max(0, B.u < TAKE ? B.u / IN : (B.u - TAKE) / (UP - TAKE)))) * 0.014, w = B.u < TAKE ? smooth(B.u / IN) : 1 - smooth((B.u - TAKE) / (UP - TAKE)); // w: 1 in the bowl
			const on = Math.min(smooth(B.u / 0.3), 1 - smooth((B.u - B.dur + REST) / REST));
			side.set(c, 0, -s); a.copy(m).lerp(at, w); a.y += over;
			const apart = 0.0065 * k * (1 - 0.35 * w);
			for (const [hs, sg] of [["L", 1], ["R", -1]]) paw(id, hs, b.copy(a).addScaledVector(side, sg * apart), on, 0.3 + 0.55 * w);
			B.eaten = smooth((B.u - UP - 0.25) / (B.dur - REST - UP - 0.35)); B.held = B.u > TAKE - 0.12 && B.eaten < 0.985; B.w = w;
		},
		show() {
			for (const id of ids) {
				const B = seen[id], M = (has[id] ||= {}), kind = B?.held ? FOOD[(ids.indexOf(id) + B.n) % FOOD.length] : null;
				for (const q in M) M[q].visible = q === kind; if (!kind) continue;
				const g = (M[kind] ||= (() => { const g = dishModel("morsel", kind); g.name = `bite_${id}_${kind}`; g.traverse((x) => { if (x.isMesh) { x.castShadow = true; x.frustumCulled = false; } }); parent.add(g); return g; })());
				const bone = (hs) => rigs[id].bone(`prop.${hs}`) || rigs[id].bone(`hand.${hs}`), r = ratObjects[id];
				bone("L").getWorldPosition(a); bone("R").getWorldPosition(b); g.position.copy(a).add(b).multiplyScalar(0.5);
				g.position.x += Math.sin(r.rotation.y) * 0.002; g.position.z += Math.cos(r.rotation.y) * 0.002;
				g.rotation.set(0, r.rotation.y + 0.3 * ((B.n % 3) - 1), 0); const k = r.scale.x * (1 - 0.72 * B.eaten);
				g.scale.set(kind === "noodle" ? r.scale.x : k, k, kind === "noodle" ? r.scale.x : k); g.visible = true; g.updateMatrixWorld(true);
			}
		},
		clear() { for (const id in has) for (const q in has[id]) has[id][q].visible = false; },
	};
}
