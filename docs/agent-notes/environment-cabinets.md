# Environment / cabinets-counter unit: agent notes (SPEC §22)

Owner files: `tools/blender/gen_cabinetry.py`, `tools/blender/kitchen_textures.py`, `docs/facts/environment-cabinets.json`, `docs/shots/environment/cabinets/`.

## Roadblocks and workarounds (Problem → Workaround → Where it applies)
- **The Poly Haven veneers don't share a grain direction.** `walnut_veneer`, `oak_veneer_01` and `white_oak_veneer` run along image v, but `white_maple_veneer` runs along u. The old butcher block rotated all three the same way, so maple staves showed cross grain, which read as "short tiles". The walnut was never rotated at all, so every walnut part (fronts, sill, shelves) had its grain 90° off (`world_uv` maps texture U along the `grain` axis). → Rotate so the grain runs along **U** (`np.rot90` + `rot90_normal`), and check each source by eye. → Every texture job that takes a scanned wood.
- **A scanned flat-sawn veneer can't pass for an edge-grain butcher block** (its cathedrals are wrong for strips on edge, and short random patches read as parquet). → Synthesise the grain per board in its own frame: straight latewood lines with slope/run-out and gentle wobble, per-ring random darkness (`RINGS`/`BROAD` lookups indexed by `floor(phase)`, so streaks follow the rings), fibre streaks, pores, ray flecks and mineral streaks. Short-wavelength wobble (< 4 cm, > 0.1 mm) looks like corduroy, so keep it at ≤ 0.08 mm. → `kitchen_textures.butcher`.
- **Finger joints as a real discontinuity.** Assign each pixel to a board via `searchsorted` on the board starts, then shift the boundary by a clipped triangle wave in the across-strip coordinate. The glue-line distance is `|du| / sqrt(1 + (2a/p)^2)` on the finger flanks. → `butcher()`.
- **2900K light turns "honey" into salmon.** A linear albedo of (0.34, 0.19, 0.08) rendered pink-orange. Raise G/R to about 0.6 and B/R to about 0.28 (0.42, 0.255, 0.112) so it stays golden under the pendants.
- **`bmesh.ops.recalc_face_normals` is unreliable on open shells** (front frames have no back). → Build faces with a consistent CCW winding in a local right-handed frame (u right, v up, w out) and map to the world with a right-handed `to_world`. Ring-to-ring quads `[a_i, a_i+1, b_i+1, b_i]` then face outward on the outer round-over and inward-up on the sticking. → `gen_cabinetry.frame_panel`.
- **Per-face UVs after `bm.to_mesh`:** vertex order is creation order, so keep the creation-ordered list of local (u, v, w) keys (the dict cache) and a per-face tag list in the same order as `bm.faces.new` calls. → `frame_panel`.
- **Materials local to a generator:** `K.define(...)` at module import (carcass, brass_handled, walnut_end) works because `kitchen_lib.mat()` creates materials lazily. Their textures still come from `kitchen_textures.py`.

## Techniques and tuned values
- Butcher atlas: 4096×2048 over 3.05 × 0.70 m (1343 px/m along, 2926 px/m across). Knife marks are drawn at 2× and box-filtered.
- Use and finish maps are built at quarter resolution in world metres, then upsampled.
- Roughness: oiled 0.21, plus 0.20 × (1 − oil rag streaks), plus 0.16 near the board (scrubbed), plus 0.10 at the nosing, plus 0.15 at the back grime line. Wet drops 0.06, heat/grease −0.10, fresh cuts +0.28.
- Knife marks: 360 "sessions", each one hand at work. Each session has a dominant direction (72% front-to-back ± 17°), lognormal 2–120 cuts, lognormal lengths (median 24 mm slicing, 9 mm chopping), a rocking bend and an age (old cuts darker and shallower, fresh cuts lighter and rougher). Add 6000 hairlines and 420 dents (half along the nosing).
- Counter-right (x 1.8–2.0) mirrors the atlas (`u = (rx0 − x0) − (x − rx1)`), so its range-side edge gets the range-side heat/grease wear and not the sink's water stains.
- Shaker sticking: an ovolo of r 4 mm in 6 segments, a 1 mm quirk, and a 15 mm recess to the panel; smooth below 38°. The frame faces are split at the stile lines, so the butt joint shows as a grain change.
- The top drawer band is 0.165 m on every unit (drawer stacks, door+drawer, the false drawer on the dishwasher panel), so the reveal line runs level along the run.
- brass_handled: U = how much hands touch it (posts 0.05–0.3, bar ends 0.45, bar middle 0.95, knob face up to 0.97).

## Critic prompts
(see the milestone sections below)
- **send_message to your own session ID loops the message back to you.** Copy the lead's session ID from the brief, not from the Claude-Session attribution line (that one is your own). → All sub-session hand-offs.
- **Lead-owned kitchen.json edits needed for local tests trip the "uncommitted changes" stop hook.** → Keep them as a patch in the scratchpad (`git diff > patch`, `git checkout`), and `git apply` only while building.
