// Default world data for the choreography engine: support surfaces, the 26-rat needle-drop layout
// (SPEC §18 stations), personalities and groupings. The director passes the real layout at
// needle drop; these defaults keep the test page, node tests and shots self-contained.
import { PROP_OBSTACLES } from "./dance_obstacles_data.js";

export const COUNTER_Y = 0.92;

// Support surfaces (SPEC §3/§15, content/scene/kitchen.json @ environment). Boxes in world XZ with a
// top height; `holes` are XZ boxes removed from the surface (the sink). `kind` tells the planner
// whether rats may travel there ("floor") or only dance in place ("perch").
export const DEFAULT_SURFACES = [
	{ id: "counter_main", kind: "floor", x: [-2.0, 1.05], z: [-0.64, 0.0], top: COUNTER_Y, holes: [{ x: [-1.86, -1.3], z: [-0.52, -0.1] }] },
	{ id: "counter_right", kind: "perch", x: [1.8, 2.0], z: [-0.64, 0.0], top: COUNTER_Y },
	{ id: "range_ledge", kind: "perch", x: [1.06, 1.79], z: [-0.655, -0.6], top: 0.955 },
	{ id: "sill", kind: "perch", x: [-1.9, 0.15], z: [-0.86, -0.64], top: 1.0 },
	{ id: "shelf", kind: "perch", x: [0.17, 1.0], z: [-0.66, -0.4], top: 1.72 },
	{ id: "stand_chef", kind: "perch", x: [0.935, 1.035], z: [-0.25, -0.09], top: COUNTER_Y + 0.028 },
	{ id: "stand_reader", kind: "perch", x: [0.465, 0.59], z: [-0.46, -0.383], top: COUNTER_Y + 0.015 },
];

// Obstacles: props.glb footprints minus the stands (rats stand ON those) plus §18 hero props that
// the props track has not exported yet (rough, conservative circles). Override via createDance.
// props.glb still carries the §4 zucchini-era dressing; SPEC §18 supersedes the zucchini, eggplant and
// garlic (the dish is tomato-and-egg noodles), so they are not obstacles in the default scene.
export const SUPERSEDED_PROPS = ["prop_board_mess", "prop_eggplant", "prop_garlic"];
export const DEFAULT_OBSTACLES = [
	...PROP_OBSTACLES.filter((o) => !/^stand_/.test(o.id) && !SUPERSEDED_PROPS.includes(o.id)).map((o) => ({ ...o, surface: o.band })),
	{ id: "stand_chef", kind: "box", x: [0.922, 1.048], z: [-0.263, -0.077], surface: "counter", perchOnly: "stand_chef" },
	{ id: "stand_reader", kind: "box", x: [0.458, 0.597], z: [-0.467, -0.376], surface: "counter", perchOnly: "stand_reader" },
	// fallback only: the live box is read from record_player.glb (col_record_player, dance_glb.js)
	{ id: "record_player", kind: "box", x: [-0.73, -0.37], z: [-0.86, -0.64], surface: "sill" },
	{ id: "egg_bowl", kind: "circle", c: [0.22, -0.3], r: 0.055, surface: "counter" },
	{ id: "compost_bowl", kind: "circle", c: [-0.62, -0.52], r: 0.05, surface: "counter" },
];

// Where each rat is when the needle drops (task positions; the director supplies the real ones).
// yaw: radians about +Y, 0 = facing +Z (toward the camera).
const C = COUNTER_Y;
export const DEFAULT_LAYOUT = {
	reader: { pos: [0.527, C + 0.015, -0.42], yaw: -0.5 },
	chef: { pos: [0.985, C + 0.028, -0.17], yaw: Math.PI / 2 },
	taster: { pos: [0.86, C, -0.07], yaw: 1.2 },
	seasoner: { pos: [1.42, 0.955, -0.627], yaw: 0.1 },
	cracker_1: { pos: [0.05, C, -0.13], yaw: 0.3 },
	cracker_2: { pos: [0.17, C, -0.13], yaw: -0.3 },
	whisker: { pos: [0.31, C, -0.25], yaw: -0.8 },
	scorer: { pos: [-0.58, C, -0.42], yaw: 0.4 },
	blancher: { pos: [0.85, C, -0.48], yaw: 1.4 },
	peeler_1: { pos: [-0.45, C, -0.11], yaw: 0.2 },
	peeler_2: { pos: [-0.31, C, -0.1], yaw: -0.2 },
	chopper: { pos: [-0.35, C, -0.5], yaw: 0.1 },
	scallion_wash: { pos: [-1.23, C, -0.43], yaw: -1.2 },
	scallion_cut: { pos: [-1.0, C, -0.3], yaw: 0.3 },
	noodle_cook: { pos: [0.85, C, -0.32], yaw: 1.5 },
	porter_a: { pos: [-0.79, C, -0.585], yaw: 1.5 },
	porter_b: { pos: [-0.7, C, -0.4], yaw: 1.5 },
	plater: { pos: [0.4, C, -0.12], yaw: 0.0 },
	washer: { pos: [-1.25, C, -0.06], yaw: -1.0 },
	dryer: { pos: [-1.13, C, -0.07], yaw: -0.8 },
	rope_1: { pos: [0.27, 1.72, -0.43], yaw: 0.0 },
	rope_2: { pos: [0.66, 1.72, -0.47], yaw: 0.0 },
	lookout: { pos: [-1.18, 1.0, -0.79], yaw: Math.PI },
	napper: { pos: [0.33, C, -0.43], yaw: 0.7 },
	sweeper: { pos: [-0.12, C, -0.06], yaw: 0.0 },
};
// NOTE: SPEC §18 says "Roster (26)" but its table lists 25 ids; the engine takes any `ids` list.
export const ROSTER = ["reader", "chef", "taster", "seasoner", "cracker_1", "cracker_2", "whisker", "scorer", "blancher", "peeler_1", "peeler_2", "chopper", "scallion_wash", "scallion_cut", "noodle_cook", "porter_a", "porter_b", "plater", "washer", "dryer", "rope_1", "rope_2", "lookout", "napper", "sweeper"];

// Personality per rat. tags pick move vocabulary; amp scales bounce; cap limits move energy;
// loose = max timing looseness in seconds (deterministic per rat, |offset| ≤ loose ≤ 0.03).
// size: "small" | "mid" | "hefty"; age: "young" | "adult" | "old".
export const DEFAULT_PERSONALITIES = {
	reader: { signature: "dance_sig_conduct", tags: ["polite"], amp: 0.55, cap: 0.6, loose: 0.006, age: "old", size: "mid", note: "old head chef: polite bops, one surprise solo" },
	chef: { signature: "dance_sig_stir", tags: ["bold"], amp: 0.95, cap: 1, loose: 0.008, age: "adult", size: "mid", note: "leader; first solo spotlight on the crate" },
	taster: { signature: "dance_sig_sprinkle", tags: ["shy", "polite"], amp: 0.6, cap: 0.75, loose: 0.02, age: "young", size: "small" },
	seasoner: { signature: "dance_sig_sprinkle", tags: ["bold", "polite"], amp: 0.7, cap: 0.8, loose: 0.012, age: "adult", size: "mid" },
	cracker_1: { signature: "dance_sig_whisk", tags: ["wild"], amp: 1.0, cap: 1, loose: 0.025, age: "young", size: "small" },
	cracker_2: { signature: "dance_sig_whisk", tags: ["wild", "bold"], amp: 1.0, cap: 1, loose: 0.022, age: "young", size: "small" },
	whisker: { signature: "dance_sig_whisk", tags: ["wild"], amp: 1.0, cap: 1, loose: 0.028, age: "young", size: "small" },
	scorer: { signature: "dance_sig_chop", tags: ["polite", "shy"], amp: 0.6, cap: 0.7, loose: 0.01, age: "adult", size: "mid" },
	blancher: { signature: "dance_sig_stir", tags: ["bold"], amp: 0.8, cap: 0.9, loose: 0.012, age: "adult", size: "mid" },
	peeler_1: { signature: "dance_sig_peel", tags: ["shy"], amp: 0.6, cap: 0.7, loose: 0.018, age: "adult", size: "mid" },
	peeler_2: { signature: "dance_sig_peel", tags: ["polite", "shy"], amp: 0.65, cap: 0.75, loose: 0.015, age: "adult", size: "mid" },
	chopper: { signature: "dance_sig_chop", tags: ["bold", "hefty"], amp: 0.85, cap: 0.9, loose: 0.01, age: "adult", size: "hefty" },
	scallion_wash: { signature: "dance_sig_scrub", tags: ["shy"], amp: 0.55, cap: 0.65, loose: 0.02, age: "adult", size: "mid" },
	scallion_cut: { signature: "dance_sig_chop", tags: ["wild", "bold"], amp: 0.9, cap: 1, loose: 0.024, age: "young", size: "small" },
	noodle_cook: { signature: "dance_sig_stir", tags: ["bold"], amp: 0.8, cap: 0.9, loose: 0.01, age: "adult", size: "mid" },
	porter_a: { signature: "dance_sig_heave", tags: ["hefty", "bold"], amp: 0.75, cap: 0.85, loose: 0.014, age: "adult", size: "hefty", note: "lean charcoal porter" },
	porter_b: { signature: "dance_sig_heave", tags: ["hefty"], amp: 0.8, cap: 0.85, loose: 0.016, age: "adult", size: "hefty", note: "chubby sandy porter: big belly bounce" },
	plater: { signature: "dance_sig_sprinkle", tags: ["polite"], amp: 0.65, cap: 0.75, loose: 0.008, age: "adult", size: "mid" },
	washer: { signature: "dance_sig_scrub", tags: ["polite", "hefty"], amp: 0.7, cap: 0.8, loose: 0.012, age: "adult", size: "hefty" },
	dryer: { signature: "dance_sig_scrub", tags: ["shy", "polite"], amp: 0.6, cap: 0.7, loose: 0.016, age: "adult", size: "mid" },
	rope_1: { signature: "dance_sig_haul", tags: ["wild"], amp: 0.95, cap: 1, loose: 0.026, age: "young", size: "small" },
	rope_2: { signature: "dance_sig_haul", tags: ["wild", "bold"], amp: 0.9, cap: 1, loose: 0.022, age: "young", size: "small" },
	lookout: { signature: "dance_sig_peel", tags: ["shy"], amp: 0.5, cap: 0.6, loose: 0.02, age: "adult", size: "mid", glance: true, note: "keeps glancing at the rain" },
	napper: { signature: "dance_sig_sweep", tags: ["sleepy"], amp: 0.5, cap: 0.65, loose: 0.03, age: "adult", size: "mid", sleepy: true, note: "wakes a few bars in" },
	sweeper: { signature: "dance_sig_sweep", tags: ["wild", "polite"], amp: 0.85, cap: 0.95, loose: 0.02, age: "young", size: "small" },
};

// Groups for call-and-response (by station, not by current position).
export const DEFAULT_GROUPS = {
	sink: ["washer", "dryer", "scallion_wash", "scallion_cut", "porter_a", "porter_b", "scorer", "peeler_1", "chopper", "lookout"],
	range: ["chef", "taster", "seasoner", "blancher", "noodle_cook", "reader", "plater", "napper", "rope_2"],
	middle: ["cracker_1", "cracker_2", "whisker", "peeler_2", "sweeper", "rope_1"],
};

// Partner pairs (facing each other in partner phrases).
export const DEFAULT_PAIRS = [["porter_a", "porter_b"], ["cracker_1", "cracker_2"], ["peeler_1", "peeler_2"], ["washer", "dryer"], ["rope_1", "rope_2"], ["blancher", "noodle_cook"], ["plater", "whisker"], ["scallion_cut", "scallion_wash"], ["sweeper", "chopper"]];

// Landmarks the planner looks at / stages around.
export const LANDMARKS = {
	record: [-0.55, 1.06, -0.75], // turntable on the sill (SPEC §19)
	rain: [-1.0, 1.35, -0.87], // the window glass
	camera: [0.3, 1.35, 1.2],
};
