// Stand-in "clips" for the choreography test page: a procedural pose per clip name/meta so the
// plan can be judged before the moves / mocap units deliver real rat_dances.glb clips.
// standinPose(meta, layers, extra) → { bounce, sway, lean, twist, crouch, armL:{lift,fwd,spread}, armR, kickL, kickR, head:{nod,tilt}, tail }
// Values are small rotations (radians) / offsets (metres); the page applies them to a capsule rat.
import { CLIP_BEAT } from "./dance_beats.js";

const TAU = Math.PI * 2;
const pulse = (cb, accents, N, w = 0.16) => {
	let v = 0;
	for (const a of accents) { let d = Math.abs(cb - a); d = Math.min(d, N - d); v = Math.max(v, Math.exp(-(d * d) / (2 * w * w))); }
	return v;
};
// eased "hit" after each accent: fast rise, slow settle (anticipation is the dip before it)
const hit = (cb, accents, N) => {
	let v = 0;
	for (const a of accents) { let d = cb - a; if (d < -N / 2) d += N; if (d > N / 2) d -= N; v = Math.max(v, d >= 0 ? Math.exp(-d * 3) : -0.35 * Math.exp(-((d + 0.18) ** 2) / 0.006)); }
	return v;
};

function single(name, m, cb) {
	const N = m.beats || 4, amp = m.amp ?? 0.5, acc = m.accents?.length ? m.accents : [0];
	const ph = (cb / N) * TAU, beat = cb % 1;
	const P = { bounce: 0, sway: 0, lean: 0, twist: 0, crouch: 0, armL: { lift: 0.25, fwd: 0.2, spread: 0.15 }, armR: { lift: 0.25, fwd: 0.2, spread: 0.15 }, kickL: 0, kickR: 0, head: { nod: 0, tilt: 0 }, tail: 0 };
	const h = hit(cb, acc, N), p = pulse(cb, acc, N);
	// generic groove: knee bounce on every beat, sway across the bar
	P.bounce = -0.006 * amp * (1 - Math.cos(beat * TAU)) * 0.5 + 0.004 * amp * h;
	P.crouch = 0.08 * amp * (0.5 - 0.5 * Math.cos(beat * TAU));
	P.sway = 0.12 * amp * Math.sin(ph * (N >= 8 ? 2 : 1));
	P.head.nod = 0.18 * amp * Math.sin(beat * TAU - 0.6);
	P.tail = Math.sin(ph * 2) * (0.4 + amp * 0.6);
	const role = m.role || "", kind = m.kind || "groove";
	if (/head_nod|sleepy/.test(name)) { P.head.nod = 0.35 * Math.sin(beat * TAU - 0.5); P.sway *= 0.6; }
	if (/snap|clap/.test(name) || role === "watch") { const c = pulse(cb, [0, 1, 2, 3, 4, 5, 6, 7].filter((x) => x < N), N, 0.1); P.armL = { lift: 0.9 + 0.2 * c, fwd: 0.9, spread: 0.35 - 0.35 * c }; P.armR = { ...P.armL }; }
	if (role === "watch" && /cheer/.test(name)) { P.armL = { lift: 2.4 + 0.3 * h, fwd: 0.2, spread: 0.5 }; P.armR = { lift: 2.4 + 0.3 * pulse(cb, [1, 3], N), fwd: 0.2, spread: 0.5 }; P.bounce += 0.004 * h; }
	if (/shoulder/.test(name)) { const s = Math.sin(beat * TAU); P.armL.lift = 0.5 + 0.3 * s; P.armR.lift = 0.5 - 0.3 * s; P.twist = 0.15 * s; }
	if (/two_step|side_step|heel_toe|box_step/.test(name)) { P.kickL = 0.25 * Math.max(0, Math.sin(ph * N / 2)); P.kickR = 0.25 * Math.max(0, -Math.sin(ph * N / 2)); P.sway *= 1.4; P.armL = { lift: 0.6, fwd: 0.5, spread: 0.3 }; P.armR = { lift: 0.6, fwd: 0.5, spread: 0.3 }; }
	if (/bounce_rock|bob_hop/.test(name)) { P.bounce = 0.01 * amp * Math.abs(Math.sin(beat * Math.PI)); P.armL = { lift: 1.2, fwd: 0.6, spread: 0.6 }; P.armR = { lift: 1.2, fwd: 0.6, spread: 0.6 }; P.lean = 0.12 * Math.sin(ph * 2); }
	if (/tail_twirl/.test(name)) { P.tail = Math.sin(ph * 4) * 1.6; P.twist = 0.25 * Math.sin(ph); }
	if (/whisker_wave/.test(name)) { const w = Math.sin(Math.min(1, cb / N) * Math.PI); P.armL = { lift: 2.6 * w, fwd: 0.1, spread: 0.5 }; P.armR = { lift: 2.6 * w, fwd: 0.1, spread: 0.5 }; P.sway = 0.25 * Math.sin(cb * Math.PI) * w; P.bounce += 0.006 * w; }
	if (/window_glance/.test(name)) { P.head.tilt = 0.3 * Math.sin(ph); }
	if (role === "call" || /point/.test(name)) { P.armR = { lift: 2.2 + 0.4 * h, fwd: 0.9, spread: 0.1 }; P.armL = { lift: 0.5, fwd: 0.2, spread: 0.6 }; P.lean = 0.15 * h; }
	if (role === "response") { P.armL = { lift: 2.5 * (0.5 + 0.5 * h), fwd: 0.4, spread: 0.6 }; P.armR = { ...P.armL }; P.bounce += 0.008 * h; P.lean = -0.1 * h; }
	if (role === "hit" || /jump/.test(name)) { P.armL = { lift: 2.7 * Math.max(0, h), fwd: 0.3, spread: 0.9 }; P.armR = { ...P.armL }; P.bounce = 0.02 * Math.max(0, h) - 0.006 * Math.max(0, -h); P.crouch = 0.3 * Math.max(0, -h) + 0.15; }
	if (/shimmy/.test(name)) { const s = Math.sin(cb * TAU * 2); P.twist = 0.3 * s; P.armL = { lift: 1.0, fwd: 0.4, spread: 1.0 }; P.armR = { ...P.armL }; P.lean = 0.12; }
	if (/spin/.test(name)) { P.armL = { lift: 1.6, fwd: 0.0, spread: 1.3 }; P.armR = { lift: 2.6 * Math.max(0, h), fwd: 0.6, spread: 0.2 }; P.tail = 1.4; }
	if (kind === "solo" && /glide/.test(name)) { P.lean = -0.1; P.sway = 0.35 * Math.sin(ph); P.armL = { lift: 1.0, fwd: 0.9, spread: 0.6 }; P.armR = { lift: 0.4, fwd: 0.4, spread: 0.2 }; P.head.tilt = 0.25 * Math.sin(ph); }
	if (/partner_twirl_a/.test(name)) { P.armR = { lift: 2.4, fwd: 0.9, spread: 0 }; }
	if (/partner_twirl_b/.test(name)) { P.armL = { lift: 2.4, fwd: 0.9, spread: 0 }; P.tail = 1.5; }
	if (/highfive/.test(name)) { const f = pulse(cb, acc, N, 0.2); P.armR = { lift: 1.3 + 1.2 * f, fwd: 1.2, spread: 0 }; P.lean = 0.2 * f; }
	if (role === "walk" || role === "conga") { const st = Math.sin(cb * Math.PI); P.kickL = 0.35 * Math.max(0, st); P.kickR = 0.35 * Math.max(0, -st); P.bounce = 0.004 * Math.abs(st); P.crouch = 0.1; }
	if (role === "conga") { P.armL = { lift: 1.2, fwd: 1.4, spread: -0.1 }; P.armR = { ...P.armL }; P.twist = 0.2 * Math.sin(ph); P.kickR = cb % 4 > 3 ? 0.9 * Math.sin((cb % 1) * Math.PI) : P.kickR; P.tail = Math.sin(ph * 2) * 1.2; }
	if (role === "line") { P.armL = { lift: 1.2, fwd: 1.4, spread: -0.1 }; P.armR = { ...P.armL }; P.kickL = 0.2 * Math.max(0, Math.sin(cb * Math.PI)); }
	if (role === "kick") { const side = Math.floor(cb) % 2; const k = Math.sin((cb % 1) * Math.PI); P.kickL = side ? 0 : 1.1 * k; P.kickR = side ? 1.1 * k : 0; P.armL = { lift: 1.5, fwd: 0, spread: 1.4 }; P.armR = { ...P.armL }; }
	if (kind === "wake") { const f = Math.min(1, cb / N); const st = Math.sin(Math.min(1, cb / 4) * Math.PI); P.armL = { lift: 2.8 * st, fwd: 0.2, spread: 0.4 }; P.armR = { ...P.armL }; P.lean = -0.2 * st; P.crouch = 0.4 * (1 - f); P.head.nod = -0.3 * st; }
	if (/bow/.test(name)) { const b = Math.sin(Math.min(1, cb / 3) * Math.PI); P.lean = 0.8 * b; P.armR = { lift: 0.6, fwd: 1.2 * b, spread: -0.3 }; }
	if (kind === "solo" && /tail_spin/.test(name)) { P.tail = Math.sin(cb * TAU) * 2.2; P.armL = { lift: 2.0, fwd: 0.2, spread: 1.0 }; P.armR = { lift: 2.0 + 0.6 * h, fwd: 0.2, spread: 1.0 }; P.bounce = 0.012 * Math.max(0, h); P.crouch = 0.2; }
	const b2 = Math.sin(beat * TAU);
	if (/sig_chop/.test(name)) { const c = pulse(cb, acc, N, 0.12); P.armL = { lift: 2.2 - 1.6 * c, fwd: 1.0, spread: 0 }; P.armR = { ...P.armL }; P.lean = 0.15 * c; }
	if (/sig_stir|stir_off/.test(name)) { P.armR = { lift: 1.2 + 0.4 * Math.sin(ph * 2), fwd: 1.0 + 0.4 * Math.cos(ph * 2), spread: 0.2 }; P.armL = { lift: 0.9, fwd: 0.9, spread: 0.1 }; P.twist = 0.3 * Math.sin(ph * 2); P.sway = 0.2 * Math.cos(ph * 2); if (/stir_off/.test(name) && cb > 7) { P.armL = { lift: 2.6, fwd: 0.2, spread: 1.0 }; P.armR = { ...P.armL }; } }
	if (/sig_whisk|eggbeater/.test(name)) { const v = Math.sin(cb * TAU * 2); P.armL = { lift: 1.0, fwd: 1.2, spread: 0.1 * v }; P.armR = { lift: 1.0, fwd: 1.2, spread: -0.1 * v }; P.twist = 0.25 * v; P.bounce = 0.004 * Math.abs(v); if (/eggbeater/.test(name)) P.twist = (cb / N) * TAU * 0.25; }
	if (/sig_scrub|suds/.test(name)) { P.armR = { lift: 1.3 + 0.4 * Math.sin(beat * TAU), fwd: 1.1, spread: 0.3 * Math.cos(beat * TAU) }; P.armL = { lift: 1.3 - 0.4 * Math.sin(beat * TAU), fwd: 1.1, spread: -0.3 * Math.cos(beat * TAU) }; }
	if (/sig_heave/.test(name)) { const u = Math.sin(Math.min(1, (cb % 2) / 1.2) * Math.PI); P.crouch = 0.5 * (1 - u); P.armL = { lift: 2.6 * u, fwd: 0.2, spread: 0.6 }; P.armR = { ...P.armL }; }
	if (/stumble/.test(name)) { const f = cb > 3 && cb < 5 ? Math.sin(((cb - 3) / 2) * Math.PI) : 0; P.lean = 0.7 * f; P.armL = { lift: 2.4 * f + 0.4, fwd: 0.8, spread: 1.0 * f }; P.armR = { ...P.armL }; if (cb >= 5) { P.armL = { lift: 2.6, fwd: 0.2, spread: 1.0 }; P.armR = { ...P.armL }; } }
	if (/sig_sprinkle/.test(name)) { const c = pulse(cb, [1, 3], N, 0.15); P.armR = { lift: 1.8 + 0.8 * c, fwd: 0.4, spread: 0.6 }; P.head.tilt = 0.2 * c; }
	if (/sig_peel/.test(name)) { P.armL = { lift: 1.2 + 1.2 * Math.max(0, Math.sin(ph)), fwd: 0.4, spread: 0.6 }; P.armR = { lift: 1.2 + 1.2 * Math.max(0, -Math.sin(ph)), fwd: 0.4, spread: 0.6 }; P.twist = 0.3 * Math.sin(ph); }
	if (/sig_conduct/.test(name)) { P.armR = { lift: 1.6 + 0.4 * b2, fwd: 0.9, spread: 0.2 * Math.cos(beat * TAU) }; P.head.nod = 0.2 * b2; }
	if (/sig_haul|rope_swing/.test(name)) { const v = Math.sin(beat * TAU); P.armL = { lift: 2.0 + 0.6 * v, fwd: 0.6, spread: 0 }; P.armR = { lift: 2.0 - 0.6 * v, fwd: 0.6, spread: 0 }; P.lean = -0.15; if (/rope_swing/.test(name)) { P.armL = { lift: 1.0, fwd: 0.4, spread: 1.0 + 0.8 * Math.sin(ph * 2) }; P.armR = { ...P.armL }; P.bounce = 0.01 * Math.abs(Math.sin(cb * Math.PI)); } }
	if (/sig_sweep/.test(name)) { P.sway = 0.35 * Math.sin(ph); P.tail = 2.0 * Math.sin(ph); P.armL = { lift: 0.8, fwd: 1.1, spread: 0.4 * Math.sin(ph) }; P.armR = { ...P.armL }; }
	if (/line_spin/.test(name)) { P.armL = { lift: 1.5, fwd: 0, spread: 1.2 }; P.armR = { ...P.armL }; P.tail = 1.6; }
	if (/tableau/.test(name)) { P.armL = { lift: 2.7, fwd: 0.3, spread: 1.1 }; P.armR = { lift: 2.0, fwd: 0.8, spread: 0.6 }; P.lean = -0.1; P.bounce = 0; P.crouch = 0.1; P.head.nod = -0.15; }
	if (/shake_off/.test(name)) { const v = Math.sin(cb * TAU * 3); P.twist = 0.4 * v; P.armL = { lift: 0.5, fwd: 0.2, spread: 0.4 * v }; P.armR = { ...P.armL }; P.tail = 2 * v; }
	if (/drop_in/.test(name)) { P.lean = 0.1 * Math.sin(cb * Math.PI); }
	return P;
}

const lerp = (a, b, w) => a + (b - a) * w;
function mix(A, B, w) {
	const out = {};
	for (const k of Object.keys(A)) out[k] = typeof A[k] === "number" ? lerp(A[k], B[k], w) : mix(A[k], B[k], w);
	return out;
}

/** Blend stand-in poses for a dance.pose() result's layers. */
export function standinPose(meta, layers, style = {}) {
	let P = null, acc = 0;
	for (const l of layers) {
		const m = meta[l.clip] || {};
		const Q = single(l.clip, m, l.time / CLIP_BEAT);
		if (!P) { P = Q; acc = l.weight; }
		else { acc += l.weight; P = mix(P, Q, l.weight / Math.max(1e-6, acc)); }
	}
	if (!P) P = single("idle", { beats: 4, amp: 0.1 }, 0);
	const s = style.amp ?? 1;
	P.bounce *= s; P.sway *= s; P.crouch *= 0.5 + 0.5 * s;
	return P;
}
