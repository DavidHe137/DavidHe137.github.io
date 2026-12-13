# Environment track, unit: sink — agent notes (Problem → Workaround → Where it applies)

Owner files: `tools/blender/gen_sink.py`, `tools/blender/tex_sink.py`, `docs/facts/environment-sink.json`, `docs/shots/environment/sink/`.
Run order: `python3 tools/blender/tex_sink.py` (after kitchen_textures.py) → `blender -b -P tools/blender/kitchen_build.py`.

## What the unit builds
- **Bowl** (`undermount_sink`): one bmesh of rounded-rect rings with a FIXED vertex count per ring (`rr_ring`), so the flange,
  rim bend, drafted wall, cove and pitched floor all bridge without twisting. The floor is made by lerping every floor-edge
  vertex toward a circle round the rear drain (same count), which gives a real pitched floor + drain dimple for free.
  Then SOLIDIFY 1.2 mm (18 ga), offset −1 (thickness goes behind the visible face).
- **Counter cut-out** (`counter_cutter`, called by gen_cabinetry): the bowl rim grown by `reveal` (3 mm positive reveal) with
  corner radius `corner + reveal` (concentric with the bowl). The thin rim bend (R2.5) catching light under the wood edge is
  what reads as a "crisp" undermount. `tint_cut_faces` gives the cut walls an oil-darkened `butcher_cut` material.
- **Faucet**: escutcheon, turned body with beads, valve boss on +X, a single swept gooseneck tube (riser → half-circle → drop),
  polished nozzle + recessed aerator. Lever is node `faucet_lever`.
- **Compost bin**: nodes `compost_bin` (origin floor centre) and `compost_bin_lid` (origin on rear hinge axis).

## Problems → workarounds
- **The old cut-out was a 30 mm-radius bevelled box → fat, plastic "lip".** → Cut with a concentric rounded prism (R19 = R16 bowl
  corner + 3 mm reveal) and show the steel rim bend 3 mm below the wood edge. → Any undermount/inset fixture in a solid top.
- **`kitchen_lib.cyl_uv` stretches u about 20× on thin turned parts** (u = angle·0.5/scale independent of radius) → brass patina
  became horizontal streaks, the bin looked like wood grain. → `gen_sink.cyl_uv`: u = angle·r/S, v = y/S, seam unwrapped per face.
  → Any lathe part with a non-uniform texture (brass, brushed steel, ceramics).
- **Rotation sense of pivoted nodes**: a forward-pointing side lever that is "lifted" rotates NEGATIVE about +X (Rx(θ) takes +Z
  toward −Y). Same for a rear-hinged lid. → Put the axis and signed angle in node extras (`axis`, `full_flow_rad`, `open_rad`)
  instead of hard-coding a sign in the contract (like the fridge doors' signed angles). → All `node:*` parts.
- **Extras on a `node:` part survive the join only if they sit on the FIRST registered object of that group** (join keeps the
  active object's custom props). → Register the pivot-carrying part first and put `pivot`/`axis`/angles on it.
- **Sockets that should move with a node** (`socket_faucet_lever_tip`): add `parent_node="<name>"`; the build (lead diff)
  parents it under the node with `matrix_parent_inverse`, so it keeps its world rest pose and follows the rotation.
- **Lathe / open cups and backface culling**: a lathe of an open profile has ambiguous normals → SOLIDIFY a fraction of a mm
  (bin shell, liner, lid) so it's closed and recalc'd normals are right.
- **Water spots stamped with 3θ wobble read as hearts/clovers.** → 2θ/5θ/9θ wobble at 2–5 % amplitude, sizes skewed tiny
  (`r = a + b·rand³`), ring amplitude ≤ 0.45. NYC water is soft, keep it faint.
- **Brass "camo"**: big low-frequency patina blobs with strong normals look like crumpled gold leaf/rust. → 14-cell base noise at
  S = 0.12 m/tile, soft coverage (~55 %), patina colour (0.50, 0.33, 0.15) not near-black, normal strength ≤ 1.
- **Props hide the drain in renders.** → `tools/blender/_sink_render.py` (local copy of bake_render with `--noprops` and
  `--pose node=rad,...`; not committed) for checking pivots and the drain.
- Blender's bundled python ignores `PYTHONDONTWRITEBYTECODE`, and `tools/blender/__pycache__/*.pyc` are TRACKED in git → always
  `git checkout -- tools/blender/__pycache__` before committing.

- **Critics read warm-lit stainless as bronze/copper** whenever the albedo carries streaks or a warm tint. → Streaks only in
  roughness (±0.035) and a faint normal, albedo flat and slightly cool (×(1.0, 1.02, 1.06)), Cycles anisotropy 0.5 via a UV
  Tangent node (`_aniso`). Floor: concentric "orbital" polish about the drain instead of linear grain.
- **Spots read as dust/bokeh** when they are filled discs spread evenly. → Ring-edged (rim 0.09, fill ≤ 0.06), 2–8 mm on walls,
  3–15 mm on the floor, 85 % in the lower third + a dried waterline band at ~v 0.82, half the drip runs under the faucet,
  deposits mostly roughness (+0.42) with a small albedo lift (35 %).
- **Uniform procedural brass patina breaks rule 4 ("noise").** → Use-driven zones by geometry (`_brass_zones`): darker
  `brass_tarnish` in the lowest 30 mm (escutcheon / foot / splash zone), `brass_polished` on the lever, nozzle, pump head and the
  front of the collar band; patina roughness ~0.3 so the window still streaks in it; no normal map on brass.
- **Wet-wood overlay bands round the cut-out** (opaque rings 0.3 mm above the top, same texture + counter UVs, stepped tints)
  → a hairline shadow outline in Cycles, z-fight risk in WebGL. Kept behind `sink.wet_bands` (default off). A real fix needs a
  counter-top mask (vertex colour on the counter mesh, lead-owned) — don't add COLOR_0 to only some parts of a joined group
  (the join fills the others with black).
- **Thin tubes with a streaked texture look lumpy/noisy** (grid wires). → Plain `steel_wire` material, 10–12 segments.
- **Under the 2900 K rig (no white balance in Cycles/three), steel and brass render the SAME copper hue** — every critic in
  R3 flagged it. → `STEEL_LOOKDEV_TINT = (0.94, 0.99, 1.08)` on all sink steels (texture + plain materials) and brass shifted
  yellow-olive (bright (0.80, 0.63, 0.33), patina (0.42, 0.33, 0.15)). It's a documented lookdev compensation, i.e. what a
  photographer's white balance does; set the tint to (1, 1, 1) if the engine grade white-balances.
- **Dried-ring stamps with one break pattern read as repeated "C" crescents.** → Random break harmonics per ring
  (k1 ∈ 1..3, k2 ∈ 3..6, random base 0.3–1).
- **Water beads (transmissive, IOR 1.33) on a dark steel floor read as dark holes** when domed (h/r 0.5–0.7). → Flat beads
  (h/r 0.28–0.42), only ~16, own node `sink_water` (LIQUID_*), so the engine can fade them.
- **Lever clusters read as a "blob"** if the cap, hub and arm all have similar radii. → Stack clear steps: valve boss Ø32,
  chamfered cap Ø32 × 6, hub Ø17 × 10, straight blade 6 × 9→6.5 mm, a turned knob Ø12.
- **Smooth-shading lathes across 45° chamfers melts machined parts.** → `_lathe_x(..., smooth=22)` for valve/cap/hub.
- **Circular "orbital" floor polish**: one critic asked for it, the next two called it a tangent artefact — pressed sinks are brushed linearly. Keep linear.
- After merging the lead rig (c3358b6) the bowl went near-black at the sink cam → STEEL 0.63, roughness 0.34 (gathers the pendants).
- Critic round scores: R1 4/4 → R2 5/5 → R3 5/5 → R4 5/5 → R5 (see shots).

## Tuned values
- Bowl: gauge 1.2 mm, reveal 3 mm, corner R16 + cove R16, rim bend R2.5, flange 20 mm, draft 1.5°, floor pitch 6 mm + 3 mm dimple,
  drain rear-centre 110 mm from the back. Strainer flange Ø117, basket Ø76×47.
- Grid: rail Ø6 mm 16 mm off the walls (plus cove), wires Ø3.5 at 24 mm pitch, cross rails touch the wires from below,
  top 19 mm above the floor (= socket_sink_basin y).
- Faucet: height 0.415, reach 0.23 (aerator over z −0.355), tube Ø22, aerator 0.226 above the deck, valve at deck +0.135,
  lever 80 mm resting 0.42 rad below horizontal, full flow −0.6 rad (≈ +10° above horizontal).
- Bin: Ø293 × 0.63 m body + 34 mm dome lid, open −1.25 rad.
- Textures: wall atlas 2048×512 over 2.0 m perimeter × 0.27 m profile (non-tiling, custom UVs); floor 1024×768 planar.

## Perf
- Unit tris: counter-group sink parts ≈ 17.6k, lever 1.1k, bin 3.9k + lid 2.0k (well under 150k).
- Cycles 1000×625 @ 40 spp ≈ 60 s; @ 96 spp ≈ 2 min (4 cores).

## Wrap-up (SPEC §23a: correctness over photorealism)
- **socket_sink_basin floated 23.5 mm** in kitchen_verify: the default bottom grid exists, but the socket's x fell between
  wires so the down-ray hit the pitched floor. → Snap the socket x to the nearest grid wire and use the wire-top height; with
  `grid: false` it ray-casts the built bowl mesh (`_floor_y`, BVHTree). Run `tools/blender/kitchen_verify.py` after every build.
- Checked numerically (not just by eye): tap stream 1.5 mm from the aerator, +Z down; lever tip 0.4 mm from the lever
  (`rides_on=faucet_lever`); bin socket at the opening centre, +Z up; lid swept 0 → −1.25 rad stays in x −2.451…−2.149,
  z ≥ −0.456 (end panel −2.0, left wall −2.6, back wall −0.66); lever 0 → −0.6 rad stays above the sill (y ≥ 1.013).
- Textures: brass sets trimmed to 512² (≈0.25 mm/px at 0.12 m/tile); wall 2048×512, floor 1024×768, strainer 512².
