// Beat-grid helpers for the choreography engine (dance track, choreo unit).
// Pure functions over the beat map (content/music/worlds_end_rhapsody.beats.json); no DOM, no time.
//
// Beat index convention: integer k = beats[k]; continuous beat β = k + phase. Outside the map we
// extrapolate with the edge beat period so pose() stays defined for any t.

export const CLIP_BPM = 123; // dance clips are authored at exactly this tempo (dance.md §2)
export const CLIP_BEAT = 60 / CLIP_BPM; // seconds per clip beat

const DEFAULT_NAMES = ["intro", "verse", "verse", "chorus", "break", "build", "peak", "outro"];

/** Prepare a beat map for fast lookup. Adds `bars`, `sections` (beat ranges + names). Idempotent. */
export function prepareBeatMap(map) {
	if (map.__dance) return map.__dance;
	const beats = map.beats;
	const n = beats.length;
	const dbPhase = map.downbeat_phase ?? 0;
	// sections: [{ name, t0, t1, b0, b1 }] in beat indices (b1 exclusive); drop empty ones
	const starts = (map.section_starts || [0]).slice();
	const names = map.sections?.map?.((s) => s.label || s.name) || map.section_names || null;
	const raw = [];
	for (let i = 0; i < starts.length; i++) {
		const t0 = starts[i], t1 = i + 1 < starts.length ? starts[i + 1] : Infinity;
		const b0 = firstBeatAtOrAfter(beats, t0 - 0.06), b1 = firstBeatAtOrAfter(beats, t1 - 0.06);
		if (b1 - b0 < 4) continue; // pickups / tails
		raw.push({ t0, t1, b0, b1, given: names?.[i] });
	}
	if (raw.length) { raw[0].b0 = 0; raw[raw.length - 1].b1 = n; }
	for (let i = 1; i < raw.length; i++) raw[i].b0 = raw[i - 1].b1;
	// snap section boundaries to the nearest downbeat so phrases stay bar aligned
	for (let i = 1; i < raw.length; i++) {
		const b = raw[i].b0;
		const snapped = dbPhase + Math.round((b - dbPhase) / 4) * 4;
		raw[i].b0 = raw[i - 1].b1 = Math.max(raw[i - 1].b0 + 4, snapped);
	}
	const sections = raw.map((s, i) => ({
		index: i, b0: s.b0, b1: s.b1, t0: beats[s.b0], label: s.given || DEFAULT_NAMES[Math.min(i, DEFAULT_NAMES.length - 1)], name: (s.given || DEFAULT_NAMES[Math.min(i, DEFAULT_NAMES.length - 1)]).split(" ")[0],
		energy: mean(map.beat_energy, s.b0, s.b1),
	}));
	if (!names) sections[sections.length - 1].name = "outro";
	const prep = { beats, n, dbPhase, sections, energy: map.beat_energy || new Array(n).fill(0.5), period0: beats[1] - beats[0], period1: beats[n - 1] - beats[n - 2] };
	Object.defineProperty(map, "__dance", { value: prep, enumerable: false });
	return prep;
}

function mean(a, i0, i1) { if (!a) return 0.5; let s = 0; for (let i = i0; i < i1; i++) s += a[i]; return s / Math.max(1, i1 - i0); }
function firstBeatAtOrAfter(beats, t) { let lo = 0, hi = beats.length; while (lo < hi) { const m = (lo + hi) >> 1; if (beats[m] < t) lo = m + 1; else hi = m; } return lo; }

/** Continuous beat index at song time t (piecewise linear between real beat times). */
export function beatAt(prep, t) {
	const B = prep.beats, n = prep.n;
	if (t <= B[0]) return (t - B[0]) / prep.period0;
	if (t >= B[n - 1]) return n - 1 + (t - B[n - 1]) / prep.period1;
	let lo = 0, hi = n - 1;
	while (hi - lo > 1) { const m = (lo + hi) >> 1; if (B[m] <= t) lo = m; else hi = m; }
	return lo + (t - B[lo]) / (B[hi] - B[lo]);
}

/** Song time of continuous beat β (inverse of beatAt). */
export function timeAtBeat(prep, b) {
	const B = prep.beats, n = prep.n;
	if (b <= 0) return B[0] + b * prep.period0;
	if (b >= n - 1) return B[n - 1] + (b - n + 1) * prep.period1;
	const i = Math.floor(b);
	return B[i] + (b - i) * (B[i + 1] - B[i]);
}

/** Local beat period (s) around continuous beat β. */
export function periodAt(prep, b) {
	const i = Math.max(0, Math.min(prep.n - 2, Math.floor(b)));
	return prep.beats[i + 1] - prep.beats[i];
}

/** Beat index of downbeat of bar `bar` (bar 0 = first downbeat). */
export const barBeat = (prep, bar) => prep.dbPhase + bar * 4;
/** Continuous bar for a beat. */
export const barOf = (prep, b) => (b - prep.dbPhase) / 4;

export function sectionAtBeat(prep, b) {
	const S = prep.sections;
	for (let i = S.length - 1; i >= 0; i--) if (b >= S[i].b0) return S[i];
	return S[0];
}

/** Energy at a beat (linear interpolation). */
export function energyAt(prep, b) {
	const e = prep.energy, i = Math.max(0, Math.min(prep.n - 1, Math.floor(b)));
	const j = Math.min(prep.n - 1, i + 1), f = Math.max(0, Math.min(1, b - i));
	return e[i] + (e[j] - e[i]) * f;
}
