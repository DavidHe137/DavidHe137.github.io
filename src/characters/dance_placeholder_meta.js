// Placeholder dance_meta (dance.md §2 schema) used until the moves / mocap units deliver
// rat_dances.glb. Same clip names the planner expects; when the real meta arrives, pass it to
// createDance({ meta }) and the planner picks from whatever exists (missing roles fall back).
//
// Extra optional fields the planner understands (all safe to omit):
//   role:  "watch" (clap / cheer toward a soloist), "call", "response", "ripple", "walk", "conga", "hit"
//   amp:   0..1 how big the move reads (used to respect a rat's energy cap)

const C = (beats, o) => ({ beats, loop: true, accents: [], downbeat: [0], energy: "mid", kind: "groove", travel: [0, 0], turn: 0, contacts: { L: [[0, beats]], R: [[0, beats]] }, space: 0.05, personality: [], source: "rat", credit: "placeholder (choreo unit)", ...o });
// alternating step contacts: foot lifts on its off-beats
const steps = (beats, liftL, liftR) => ({ L: invert(beats, liftL), R: invert(beats, liftR) });
function invert(beats, lifts) {
	const out = []; let t = 0;
	for (const [a, b] of lifts) { if (a > t) out.push([t, a]); t = b; }
	if (t < beats) out.push([t, beats]);
	return out;
}

export const PLACEHOLDER_META = {
	// ---------- grooves (calm sections) ----------
	dance_head_nod: C(4, { energy: "low", accents: [0, 1, 2, 3], personality: ["polite", "shy", "sleepy"], amp: 0.2, space: 0.04 }),
	dance_snap_sway: C(4, { energy: "low", accents: [1, 3], personality: ["polite", "shy"], amp: 0.3, space: 0.045, contacts: steps(4, [[0.6, 1.0]], [[2.6, 3.0]]) }),
	dance_side_step: C(4, { energy: "low", accents: [0, 2], personality: ["polite", "shy", "bold"], amp: 0.35, space: 0.05, contacts: steps(4, [[0.2, 0.8]], [[2.2, 2.8]]) }),
	dance_shoulder_bop: C(4, { energy: "mid", accents: [0, 1, 2, 3], personality: ["bold", "wild", "polite", "hefty"], amp: 0.45, space: 0.045 }),
	dance_two_step: C(4, { energy: "mid", accents: [0, 2], personality: ["bold", "polite", "hefty"], amp: 0.5, space: 0.055, contacts: steps(4, [[0.1, 0.7]], [[1.1, 1.7], [3.1, 3.7]]) }),
	dance_bounce_rock: C(4, { energy: "mid", accents: [0, 1, 2, 3], personality: ["wild", "hefty", "bold"], amp: 0.55, space: 0.05 }),
	dance_heel_toe: C(4, { energy: "mid", accents: [0, 1, 2, 3], personality: ["bold", "wild"], amp: 0.6, space: 0.055, contacts: steps(4, [[0.3, 0.7], [2.3, 2.7]], [[1.3, 1.7], [3.3, 3.7]]) }),
	dance_tail_twirl: C(8, { energy: "mid", accents: [0, 2, 4, 6], downbeat: [0, 4], personality: ["wild", "bold", "shy"], amp: 0.55, space: 0.06 }),
	dance_bob_hop: C(2, { energy: "high", accents: [0, 1], personality: ["wild"], amp: 0.8, space: 0.055, contacts: { L: [[0, 0.3], [0.8, 1.3], [1.8, 2]], R: [[0, 0.3], [0.8, 1.3], [1.8, 2]] } }),
	dance_whisker_wave: C(4, { energy: "mid", accents: [0], personality: [], role: "ripple", amp: 0.5, space: 0.05 }),
	dance_sleepy_sway: C(8, { energy: "low", accents: [0, 4], downbeat: [0, 4], personality: ["sleepy", "polite"], amp: 0.2, space: 0.045 }),
	dance_window_glance: C(8, { energy: "low", accents: [0, 4], downbeat: [0, 4], personality: ["shy"], role: "glance", amp: 0.25, space: 0.045 }),
	// ---------- accents / call & response ----------
	dance_arm_pump: C(2, { energy: "high", kind: "accent", accents: [0, 1], personality: ["bold", "wild", "hefty"], role: "call", amp: 0.75, space: 0.055 }),
	dance_point_call: C(4, { energy: "high", kind: "accent", accents: [0, 1.5, 2], personality: ["bold", "wild"], role: "call", amp: 0.7, space: 0.055 }),
	dance_hey_response: C(4, { energy: "high", kind: "accent", accents: [0, 2], personality: ["bold", "wild", "polite", "shy", "hefty"], role: "response", amp: 0.7, space: 0.055 }),
	dance_jump_hit: C(2, { energy: "high", kind: "accent", accents: [0], personality: ["wild", "bold"], role: "hit", amp: 0.9, space: 0.045, contacts: { L: [[0, 0.4], [1.0, 2]], R: [[0, 0.4], [1.0, 2]] } }),
	// ---------- unison ----------
	dance_unison_clap_hit: C(4, { energy: "high", kind: "unison", accents: [0, 1, 2, 3], downbeat: [0], role: "hit", amp: 0.7, space: 0.045 }),
	dance_unison_box_step: C(8, { energy: "mid", kind: "unison", accents: [0, 2, 4, 6], downbeat: [0, 4], amp: 0.6, space: 0.045, contacts: steps(8, [[0.2, 0.8], [4.2, 4.8]], [[2.2, 2.8], [6.2, 6.8]]) }),
	dance_unison_spin_point: C(4, { energy: "high", kind: "unison", accents: [0, 3], downbeat: [0], turn: Math.PI * 2, amp: 0.85, space: 0.045, contacts: { L: [[0, 4]], R: [[0, 0.5], [2.5, 4]] } }),
	dance_unison_shimmy: C(8, { energy: "high", kind: "unison", accents: [0, 1, 2, 3, 4, 5, 6, 7], downbeat: [0, 4], amp: 0.8, space: 0.045 }),
	// ---------- solos ----------
	dance_solo_tail_spin: C(8, { energy: "high", kind: "solo", accents: [0, 4, 6, 7], downbeat: [0, 4], turn: Math.PI * 2, personality: ["bold", "wild"], amp: 1, space: 0.07 }),
	dance_solo_smooth_glide: C(8, { energy: "mid", kind: "solo", accents: [0, 3, 4, 7], downbeat: [0, 4], personality: ["polite", "sleepy"], amp: 0.7, space: 0.06 }),
	dance_clap_watch: C(2, { energy: "mid", accents: [0, 1], personality: [], role: "watch", amp: 0.35, space: 0.045 }),
	dance_cheer_watch: C(4, { energy: "high", accents: [0, 2], personality: ["wild", "bold"], role: "watch", amp: 0.6, space: 0.045 }),
	// ---------- partners ----------
	dance_partner_twirl_a: C(8, { energy: "mid", kind: "partner_a", partner: "dance_partner_twirl_b", accents: [0, 4], downbeat: [0, 4], amp: 0.6, space: 0.05 }),
	dance_partner_twirl_b: C(8, { energy: "mid", kind: "partner_b", partner: "dance_partner_twirl_a", accents: [0, 4], downbeat: [0, 4], turn: Math.PI * 2, amp: 0.6, space: 0.05 }),
	dance_partner_highfive_a: C(4, { energy: "high", kind: "partner_a", partner: "dance_partner_highfive_b", accents: [0, 2], amp: 0.7, space: 0.05 }),
	dance_partner_highfive_b: C(4, { energy: "high", kind: "partner_b", partner: "dance_partner_highfive_a", accents: [0, 2], amp: 0.7, space: 0.05 }),
	// ---------- travel ----------
	dance_groove_walk: C(2, { energy: "mid", kind: "travel", role: "walk", accents: [0, 1], travel: [0, 0.07], amp: 0.4, space: 0.035, contacts: steps(2, [[0.05, 0.5]], [[1.05, 1.5]]) }),
	dance_conga_step: C(4, { energy: "high", kind: "travel", role: "conga", accents: [0, 1, 2, 3], downbeat: [0], travel: [0, 0.15], amp: 0.6, space: 0.035, contacts: steps(4, [[0.05, 0.5], [2.05, 2.5]], [[1.05, 1.5], [3.05, 3.6]]) }),
	dance_conga_wait: C(4, { energy: "mid", kind: "groove", role: "line", accents: [0, 1, 2, 3], personality: [], amp: 0.45, space: 0.036, contacts: steps(4, [[0.1, 0.5]], [[2.1, 2.5]]) }),
	dance_kick_line: C(4, { energy: "high", kind: "unison", role: "kick", accents: [0, 1, 2, 3], downbeat: [0], amp: 0.75, space: 0.038, contacts: { L: [[0, 4]], R: [[0, 0.3], [0.8, 2.3], [2.8, 4]] } }),
	// ---------- signatures: each rat's job turned into a dance move (personality → move) ----------
	dance_sig_chop: C(4, { energy: "mid", accents: [0, 1, 2, 3], personality: [], role: "signature", amp: 0.55, space: 0.045, job: "two-hand karate chops on every beat" }),
	dance_sig_stir: C(4, { energy: "mid", accents: [0, 2], personality: [], role: "signature", amp: 0.5, space: 0.045, job: "big hip-circle stir with an invisible spoon" }),
	dance_sig_whisk: C(2, { energy: "high", accents: [0, 0.5, 1, 1.5], personality: [], role: "signature", amp: 0.7, space: 0.045, job: "double-time egg whisk, whole body vibrates" }),
	dance_sig_scrub: C(4, { energy: "mid", accents: [0, 1, 2, 3], personality: [], role: "signature", amp: 0.5, space: 0.045, job: "wax-on wax-off scrub circles" }),
	dance_sig_heave: C(4, { energy: "mid", accents: [0, 2], downbeat: [0], personality: [], role: "signature", amp: 0.55, space: 0.05, job: "heave-ho: squat, lift, strongman pose" }),
	dance_sig_sprinkle: C(4, { energy: "mid", accents: [1, 3], personality: [], role: "signature", amp: 0.45, space: 0.045, job: "salt-pinch sprinkles over the shoulder on 2 and 4" }),
	dance_sig_peel: C(4, { energy: "mid", accents: [0, 2], personality: [], role: "signature", amp: 0.45, space: 0.045, job: "unpeeling spiral: arms unwind overhead" }),
	dance_sig_conduct: C(4, { energy: "low", accents: [0, 1, 2, 3], personality: [], role: "signature", amp: 0.35, space: 0.045, job: "conducts the beat with the recipe card" }),
	dance_sig_haul: C(4, { energy: "mid", accents: [0, 2], personality: [], role: "signature", amp: 0.55, space: 0.045, job: "hand-over-hand rope haul in rhythm" }),
	dance_sig_sweep: C(4, { energy: "mid", accents: [0, 2], personality: [], role: "signature", amp: 0.55, space: 0.045, job: "broom-sweep slide, tail as broom" }),
	// ---------- sub-group features ----------
	dance_feature_stumble: C(8, { energy: "mid", accents: [0, 3, 3.5, 4, 6], downbeat: [0, 4], role: "feature", amp: 0.6, space: 0.05, job: "porters: one trips on 4, the other catches him on the and, both pose on 5" }),
	dance_feature_eggbeater: C(8, { energy: "high", accents: [0, 1, 2, 3, 4, 5, 6, 7], downbeat: [0, 4], role: "feature", amp: 0.8, space: 0.05, job: "trio spins like beaters, arms linked" }),
	dance_feature_rope_swing: C(8, { energy: "mid", accents: [0, 4], downbeat: [0, 4], role: "feature", amp: 0.6, space: 0.045, job: "shelf duo swing an invisible rope like a jump-rope" }),
	dance_feature_suds: C(8, { energy: "mid", accents: [0, 2, 4, 6], downbeat: [0, 4], role: "feature", amp: 0.5, space: 0.045, job: "sink trio blow suds bubbles on the 2 and 4" }),
	dance_feature_stir_off: C(8, { energy: "high", accents: [0, 2, 4, 6, 7], downbeat: [0, 4], role: "feature", amp: 0.7, space: 0.045, job: "range crew stir-off: escalating stirs, ends in a ta-da" }),
	// ---------- ending ----------
	dance_tableau: C(4, { energy: "low", kind: "transition", loop: false, accents: [0], downbeat: [0], role: "tableau", amp: 0.5, space: 0.045, job: "final pose, held" }),
	dance_shake_off: C(4, { energy: "low", kind: "transition", loop: false, accents: [0, 1], role: "shake", amp: 0.4, space: 0.045, job: "shake it off, back to work" }),
	dance_line_spin: C(4, { energy: "high", kind: "unison", role: "line_spin", accents: [0, 3], downbeat: [0], turn: Math.PI * 2, amp: 0.7, space: 0.038, contacts: { L: [[0, 4]], R: [[0, 0.5], [2.5, 4]] } }),
	dance_hop: C(2, { energy: "mid", kind: "transition", loop: false, role: "hop", accents: [1], amp: 0.5, space: 0.036, contacts: { L: [[0, 0.4], [1.6, 2]], R: [[0, 0.4], [1.6, 2]] }, job: "two-footed hop down / up a step" }),
	dance_make_way: C(2, { energy: "low", kind: "groove", role: "tuck", accents: [0, 1], amp: 0.2, space: 0.03, job: "tucks arms and tail in, small bounce, lets someone pass" }),
	// ---------- transitions / late joiners ----------
	dance_wake_stretch: C(8, { energy: "low", kind: "wake", loop: false, accents: [4, 6], downbeat: [4], personality: ["sleepy"], amp: 0.5, space: 0.05 }),
	dance_drop_in: C(2, { energy: "mid", kind: "transition", loop: false, accents: [1], amp: 0.4, space: 0.05 }),
	dance_bow: C(4, { energy: "low", kind: "transition", loop: false, accents: [0, 2], downbeat: [0], amp: 0.4, space: 0.05 }),
};
