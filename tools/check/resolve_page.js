// In-page half of tools/resolve_cycle.mjs: for one clash episode, find a small root correction for one rat
// (move / lift / turn, eased in and out like every touch-up) that clearly reduces the rat's penetration and
// creates no new clash, measured by the fast checker (check_page.js, only-mode: this rat, its props, its rat
// pairs, what it holds, its support).
//   screen: rigid offsets applied to the posed rat (and the objects it holds) on top of the current pose;
//           cheap, approximate (feet IK and the support pass don't react)
//   verify: the best candidates for real: director.setTouchups(base + entry), re-simulate the window
import * as THREE from "three";
import * as C from "/tools/check/check_page.js";

const E = window.__engine, D = E.director;
const smooth = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
const tuW = (e, t) => { const r = e.ease ?? 0.3; if (t < e.t0 - r || t > e.t1 + r) return 0; return Math.min(smooth((t - (e.t0 - r)) / r), smooth((e.t1 + r - t) / r)); };
const recipeT = (t) => { const c = D.duration; return ((t % c) + c) % c; };
function ivAt(id, t) { const L = D.schedule?.objects?.[id]; if (!L) return null; let iv = L[0]; for (const x of L) if (x.t0 <= t) iv = x; return iv; }
function heldBy(rat, t) { const rt = recipeT(t), out = []; for (const id of Object.keys(D.objects || {})) { const iv = ivAt(id, rt); if (iv && (iv.rat === rat || (iv.rats || []).includes(rat))) out.push(id); } return out; }

// penalty of the rat's issues at the current pose: sum of depth beyond 6 mm; keys of clashes over tol
function measure(rat, t, tol) {
	const iss = C.sample(t, { only: rat }).filter((x) => !x.allowed && x.kind !== "rig_nan");
	let pen = 0; const keys = {};
	for (const x of iss) { pen += Math.max(0, x.depth - 0.006); if (x.depth > tol) keys[x.kind + "|" + x.a + "|" + x.b] = Math.max(keys[x.kind + "|" + x.a + "|" + x.b] || 0, x.depth); }
	return { pen, keys };
}
const _q = new THREE.Quaternion(), _up = new THREE.Vector3(0, 1, 0), _v = new THREE.Vector3();
// rigid offset of the rat root (and the objects it holds) by weight w of candidate c; returns undo
function offset(rat, t, c, w) {
	const o = D.ratObjects[rat], root = o.position.clone();
	const saved = [[o, o.position.clone(), o.quaternion.clone()]];
	const yaw = THREE.MathUtils.degToRad(c.dyaw || 0) * w;
	const d = new THREE.Vector3(c.dpos[0] * w, (c.dpos[1] + (c.lift || 0)) * w, c.dpos[2] * w);
	o.position.add(d); if (yaw) o.rotateOnWorldAxis(_up, yaw);
	o.updateMatrixWorld(true);
	for (const id of heldBy(rat, t)) {
		const h = D.objects[id].holder; saved.push([h, h.position.clone(), h.quaternion.clone()]);
		_q.setFromAxisAngle(_up, yaw);
		h.position.sub(root).applyQuaternion(_q).add(root).add(d);
		if (yaw) h.quaternion.premultiply(_q);
		h.updateMatrixWorld(true);
	}
	return () => { for (const [n, p, q] of saved) { n.position.copy(p); n.quaternion.copy(q); n.updateMatrixWorld(true); } };
}
function candidates(ep, rat) {
	const o = D.ratObjects[rat].position, out = [];
	const away = new THREE.Vector3();
	if (ep.at) away.set(o.x - ep.at[0], 0, o.z - ep.at[2]);
	if (ep.kind === "rat_rat" && ep.otherPos) away.set(o.x - ep.otherPos[0], 0, o.z - ep.otherPos[2]);
	const base = away.lengthSq() > 1e-8 ? Math.atan2(away.z, away.x) : 0;
	const dirs = [0, 0.5, -0.5, 1, -1, 1.6, -1.6, Math.PI].map((a) => base + a);
	const mags = ep.kind === "rat_rat" ? [0.015, 0.03, 0.045] : [0.012, 0.025, 0.04];
	if ((ep.depth || 0) > 0.03) mags.push(+Math.min(0.08, ep.depth * 1.4).toFixed(3)); // deep clashes (a bowl 5 cm into a walker) need more than 4 cm
	for (const a of dirs) for (const m of mags) out.push({ dpos: [+(Math.cos(a) * m).toFixed(4), 0, +(Math.sin(a) * m).toFixed(4)], dyaw: 0, lift: 0 });
	for (const y of [-20, -10, 10, 20]) out.push({ dpos: [0, 0, 0], dyaw: y, lift: 0 });
	if (ep.kind === "rat_edge") for (const m of [ep.depth + 0.004, ep.depth + 0.02, ep.depth + 0.04]) for (const x of [0, 0.03, -0.03]) out.push({ dpos: [x, 0, -+m.toFixed(4)], dyaw: 0, lift: 0 });
	if (ep.kind === "rat_sunk") for (const l of [ep.depth + 0.003, ep.depth * 0.6]) out.push({ dpos: [0, 0, 0], dyaw: 0, lift: +l.toFixed(4) });
	if (ep.kind === "rat_float") for (const l of [-(ep.depth + 0.002), -ep.depth * 0.6]) out.push({ dpos: [0, 0, 0], dyaw: 0, lift: +l.toFixed(4) });
	if (ep.kind === "rat_prop" || ep.kind === "held_vs_surface") for (const l of [0.008, 0.015]) out.push({ dpos: [0, 0, 0], dyaw: 0, lift: l });
	return out;
}
const cost = (c) => Math.hypot(...c.dpos) + Math.abs(c.lift || 0) + Math.abs(c.dyaw || 0) * 0.0008; // ~ metres

// window samples: [t0 - ease, t1 + ease] every `dt`, stepping the director from a seek
function walkWindow(w0, w1, dt, fn) {
	D.setTime(w0);
	const n = Math.round((w1 - w0) / 0.1);
	for (let k = 0; k <= n; k++) { if (k) D.update(0.1); const t = w0 + k * 0.1; if (k % Math.round(dt / 0.1) === 0) fn(t); }
}
// the span around t in which the rat stays put (or, walking or hopping, the span in which it does not): [t0, t1, still]
export function spanAt(rat, t) {
	const rt = recipeT(t), L = D.schedule.segments[rat], moving = (g) => g.kind === "walk" || g.kind === "hop";
	let i = L.findIndex((g) => g.t0 <= rt && rt < g.t1); if (i < 0) i = L.length - 1;
	const p = (g) => g.p || g.path?.[0], far = (a, b) => { const u = p(a), v = p(b); return u && v && Math.hypot(u.x - v.x, u.z - v.z) > 0.002; };
	const same = (a, b) => moving(a) === moving(b) && (moving(a) || !far(a, b));
	let a = i, b = i;
	while (a > 0 && same(L[a - 1], L[i])) a--;
	while (b < L.length - 1 && same(L[b + 1], L[i])) b++;
	return [L[a].t0, L[b].t1, !moving(L[i]), a > 0 && moving(L[a - 1]) ? L[a - 1].t1 - L[a - 1].t0 : 0, b < L.length - 1 && moving(L[b + 1]) ? L[b + 1].t1 - L[b + 1].t0 : 0];
}
export function resolve(ep, rat, base, opt) {
	const tol = opt.tol ?? 0.010;
	// a rat that stays put is nudged for its whole stay, and slips into the nudge during the walks before and after; a
	// walking one is nudged within the walk. (A one-second nudge of a standing rat was a 4 cm slide there and back.)
	const [s0, s1, still, wa, wb] = spanAt(rat, ep.tWorst ?? ep.t0);
	let t0 = ep.t0 - opt.pad, t1 = ep.t1 + opt.pad, ease = 0.3;
	if (still) { t0 = s0; t1 = s1; ease = Math.max(0.1, Math.min(0.5, (wa || 0.5) * 0.9, (wb || 0.5) * 0.9)); }
	else { ease = Math.max(0.1, Math.min(0.3, (s1 - s0) / 3)); t0 = Math.max(t0, s0 + ease); t1 = Math.max(t0, Math.min(t1, s1 - ease)); }
	t0 = +t0.toFixed(2); t1 = +t1.toFixed(2);
	const entry = (c) => ({ rat, t0, t1, ease: +ease.toFixed(2), ...c });
	const w0 = Math.max(0, t0 - ease), w1 = Math.min(D.duration, t1 + ease), long = w1 - w0;
	const ds = Math.max(0.3, Math.round(long / 24 * 10) / 10), dv = Math.max(0.2, Math.round(long / 60 * 10) / 10);
	// screen
	const cands = candidates(ep, rat);
	const S = cands.map(() => ({ pen: 0, keys: {} }));
	let B0 = { pen: 0, keys: {} };
	walkWindow(w0, w1, ds, (t) => {
		const b = measure(rat, t, tol); B0.pen += b.pen; for (const k in b.keys) B0.keys[k] = Math.max(B0.keys[k] || 0, b.keys[k]);
		cands.forEach((c, i) => {
			const w = tuW(entry(c), t); if (w <= 0) { S[i].pen += b.pen; return; }
			const undo = offset(rat, t, c, w);
			const m = measure(rat, t, tol); undo();
			S[i].pen += m.pen; for (const k in m.keys) S[i].keys[k] = Math.max(S[i].keys[k] || 0, m.keys[k]);
		});
	});
	if (B0.pen < 1e-4) return { status: "clean", base: B0.pen };
	const newKey = (K) => Object.keys(K).some((k) => !(k in B0.keys) && K[k] > tol + 0.002);
	const ranked = cands.map((c, i) => ({ c, pen: S[i].pen, bad: newKey(S[i].keys), score: S[i].pen + cost(c) * 0.05 * B0.pen }))
		.filter((x) => !x.bad && x.pen < 0.6 * B0.pen).sort((a, b) => a.score - b.score);
	if (!ranked.length) return { status: "none", base: B0.pen, best: Math.min(...S.map((s) => s.pen)) };
	// verify the best few for real (the director re-simulates with the entry: IK, support pass, ramps)
	const verifyOne = (list) => {
		D.setTouchups(list);
		const R = { pen: 0, keys: {} };
		walkWindow(w0, w1, dv, (t) => { const m = measure(rat, t, tol); R.pen += m.pen; for (const k in m.keys) R.keys[k] = Math.max(R.keys[k] || 0, m.keys[k]); });
		return R;
	};
	const V0 = verifyOne(base);
	if (V0.pen < 1e-4) return { status: "clean", base: V0.pen };
	for (const x of ranked.slice(0, opt.verify ?? 3)) {
		const e = entry(x.c);
		const V = verifyOne(base.concat([e]));
		const bad = Object.keys(V.keys).some((k) => !(k in V0.keys) && V.keys[k] > tol + 0.002);
		if (!bad && V.pen < 0.6 * V0.pen) { D.setTouchups(base); return { status: "fixed", entry: e, base: V0.pen, after: V.pen }; }
	}
	D.setTouchups(base);
	return { status: "unverified", base: V0.pen, screened: ranked[0].pen };
}
// the step a rat is in at t (for the entry's anchor): first segment of that src
export function anchorOf(rat, t) {
	const rt = recipeT(t), L = D.schedule?.segments?.[rat] || [];
	const s = L.find((g) => g.t0 <= rt && rt < g.t1);
	if (!s?.src) return null;
	const first = L.find((g) => g.src === s.src && !g.fill);
	return first ? { src: s.src, t: +first.t0.toFixed(4) } : null;
}
export function ratPos(rat) { return D.ratObjects[rat].position.toArray(); }
