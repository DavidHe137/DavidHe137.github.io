// Placeholder dance_meta for the canonical QUADRUPED vocabulary v0.2 (docs/contracts/dance.md),
// used only where the loaded rat_dances.glb has no clip for a slot (every entry carries
// placeholder: true, so the planner always prefers a real clip). Schema: dance.md §2, plus:
//   posture: "fours" | "reared"   → oriented capsule footprint (long on all fours, short reared)
//   amp:     0..1 how big the move reads (energy cap)
const C = (beats, o) => ({ beats, loop: true, accents: [], downbeat: [0], energy: "mid", kind: "groove", travel: [0, 0], turn: 0, contacts: { L: [[0, beats]], R: [[0, beats]] }, space: 0.045, posture: "fours", personality: [], source: "rat", credit: "placeholder (choreo unit)", placeholder: true, ...o });

export const PLACEHOLDER_META = {
	// grooves
	dance_hop_bounce: C(4, { energy: "mid", accents: [0, 1, 2, 3], personality: ["wild", "bold"], amp: 0.6 }),
	dance_tail_swish: C(4, { energy: "mid", accents: [0, 2], personality: ["polite", "shy", "bold"], amp: 0.4, space: 0.04 }),
	dance_rear_paw_roll: C(4, { energy: "mid", accents: [0, 2], personality: ["polite", "bold"], amp: 0.5, posture: "reared" }),
	dance_groom_shimmy: C(4, { energy: "low", accents: [0, 1, 2, 3], personality: ["shy", "sleepy", "polite"], amp: 0.3, space: 0.03, posture: "reared", role: "tuck" }),
	dance_ear_flop: C(4, { energy: "low", accents: [0, 2], personality: ["shy", "sleepy", "polite"], amp: 0.25, space: 0.035 }),
	dance_butt_wiggle: C(4, { energy: "mid", accents: [1, 3], personality: ["wild", "hefty"], amp: 0.55 }),
	dance_rear_sway: C(8, { energy: "low", accents: [0, 4], downbeat: [0, 4], personality: ["polite", "sleepy"], amp: 0.35, posture: "reared" }),
	dance_rear_pump: C(8, { energy: "high", accents: [0, 2, 4, 6], downbeat: [0, 4], personality: ["bold", "wild", "hefty"], amp: 0.75, posture: "reared" }),
	// accents / unison
	dance_rear_up_hit: C(2, { energy: "high", kind: "unison", role: "hit", accents: [0], amp: 0.8, space: 0.04, posture: "reared", contacts: { L: [[0, 2]], R: [[0, 2]] } }),
	dance_rear_paw_wave: C(8, { energy: "high", kind: "unison", accents: [0, 2, 4, 6], downbeat: [0, 4], amp: 0.7, space: 0.042, posture: "reared" }),
	dance_tail_twirl: C(8, { energy: "mid", kind: "unison", accents: [0, 4], downbeat: [0, 4], personality: ["wild", "bold"], amp: 0.6, space: 0.042 }),
	dance_spin: C(4, { energy: "high", kind: "unison", accents: [0, 3], downbeat: [0], turn: Math.PI * 2, amp: 0.8, space: 0.042 }),
	// partners
	dance_nose_boop_a: C(4, { energy: "mid", kind: "partner_a", partner: "dance_nose_boop_b", accents: [0, 2], amp: 0.5, space: 0.04 }),
	dance_nose_boop_b: C(4, { energy: "mid", kind: "partner_b", partner: "dance_nose_boop_a", accents: [0, 2], amp: 0.5, space: 0.04 }),
	// travel
	dance_scurry: C(2, { energy: "mid", kind: "travel", role: "walk", accents: [0, 1], travel: [0, 0.07], amp: 0.4, space: 0.034, contacts: { L: [[0, 0.5], [1, 1.5]], R: [[0.5, 1], [1.5, 2]] } }),
	dance_conga_scurry: C(4, { energy: "high", kind: "travel", role: "conga", accents: [0, 1, 2, 3], downbeat: [0], travel: [0, 0.2], amp: 0.6, space: 0.034, line_spacing: 0.17 }),
	// solo / social
	dance_solo_spotlight: C(8, { energy: "high", kind: "solo", accents: [0, 4, 6, 7], downbeat: [0, 4], turn: Math.PI * 2, personality: ["bold", "wild", "polite"], amp: 1, space: 0.06, posture: "reared" }),
	dance_watch_cheer: C(2, { energy: "mid", role: "watch", accents: [0, 1], amp: 0.4, space: 0.04, posture: "reared" }),
	// job signatures (reared pantomime)
	dance_sig_stir: C(4, { energy: "mid", role: "signature", accents: [0, 2], amp: 0.5, space: 0.042, posture: "reared" }),
	dance_sig_chop: C(4, { energy: "mid", role: "signature", accents: [0, 1, 2, 3], amp: 0.55, space: 0.042, posture: "reared" }),
	dance_sig_scrub: C(4, { energy: "mid", role: "signature", accents: [0, 1, 2, 3], amp: 0.5, space: 0.042, posture: "reared" }),
	// special
	dance_wake_up_join: C(8, { energy: "low", kind: "wake", loop: false, accents: [4, 6], downbeat: [4], amp: 0.5, joined_at: 4 }),
	dance_shake_off: C(4, { energy: "low", kind: "transition", loop: false, accents: [0, 1], amp: 0.4, space: 0.04 }),
	dance_bow_tableau: C(4, { energy: "low", kind: "transition", loop: false, accents: [0, 2], downbeat: [0], amp: 0.5, space: 0.042, posture: "reared" }),
	dance_drop_to_groove: C(2, { energy: "low", kind: "transition", loop: false, accents: [1], amp: 0.3 }),
	dance_groove_to_idle: C(2, { energy: "low", kind: "transition", loop: false, accents: [1], amp: 0.3 }),
};
