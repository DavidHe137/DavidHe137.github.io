# Skyline bridges unit: notes (Problem → Workaround → Where it applies), learnings

## Workarounds
- **overpass-api.de refuses this container** (ban message; other mirrors return an empty DB error) → fetch raw OSM with
  `https://api.openstreetmap.org/api/0.6/map?bbox=W,S,E,N` (small bboxes, ~5 MB each) and parse the XML with ElementTree.
  Applies to any unit that needs OSM ways (bridge:support=pylon/abutment gave both bridges' tower and anchorage footprints).
- **geo.json lives on the data branch** → `git show origin/claude/kitchen-skyline-data:tools/skyline/geo.{json,py} > tools/skyline/...`
  and add `tools/skyline/` to `.git/info/exclude` so it is never committed from this branch. gen_bridge_common.py imports geo.py when
  present and falls back to the brief's provisional frame with a printed warning.
- **frange() with b < a** silently produced one segment (n = round(negative) → max(1, ..)), so every reversed traffic lane became one
  1.8 km `_TDIR` and cars flew through the river. Use abs(b - a). Symptom: headlight pairs "floating" at water level far away.
  Debug: parse the glb (JSON chunk + accessors) and look for `|_TDIR| > segment length`.
- **Previewing my shader without touching the lead's files** → a local, uncommitted patch to skyline.js (import BRIDGE_FS,
  BRIDGE_LINE_GLSL, createTrains), skyline_common.js (WATER_Y to geo's river y), and skyline_preview.html (extra cams, `hide=name,..`
  to hide objects by name, `cam=bdbg&px..&tx..&fov` free camera). Only commit with explicit paths.

## Techniques
- Bridge-local frame (s along the axis from the Brooklyn tower, o lateral, + = right walking to Manhattan) built from the two OSM
  tower centroids; every member is placed with `ax.pt(s, o, y)`. Changing geo.json's bearing/anchor costs nothing.
- Dimensions live in docs/facts/skyline_bridges.json records carrying `param`/`num` (e.g. `mb.o_out` 14.6 m); `facts_params("mb")`
  overrides the in-code fallbacks.
- Towers: transverse outlines with holes (arches) filled by a Blender 2D curve and extruded along the axis (`axis_outline`).
  A `seed_fn` tags faces (front 0.2 / sides 0.6 / arch reveals 0.95) in `_INFO2.z` so the BB floodlight skips the arch insides.
- Trusses: a shader-cut lattice on planes aliased into a halftone "dot" moiré at 300+ m (both critics flagged it). Real beams
  (vertical + diagonal per panel, ~50k tris for both bridges) read far better with MSAA.
- Deck lighting without light lists: `_INFO.z` carries the local deck height per triangle; the shader adds lamp light as a Gaussian
  in height above the deck times a ~30 m noise pool.
- Lines: per-vertex lamp exposure baked into `_LW.z` (`rope()` helper) so suspenders glow near the deck and fade upward.
- Trains: track polylines resampled every 6 m → RGBA32F texture (row = track); a vertex shader moves every vertex of a train
  (track-space mesh) along its track with texelFetch, clamped into the portals.

## Tuned values (why)
- BB granite albedo (0.56, 0.49, 0.41) with a 3000 K + warm-white flood at 0.95 × falloff: lower values read as "muddy brown"
  to the critics; the 2024 LED tower lighting makes the towers glow honey-beige.
- MB paint (0.30, 0.42, 0.52) linear, from OSM colour #8eb4d2 darkened by rain; charcoal values were called wrong by both critics.
- Aviation beacons 16-18 intensity, 0.3 m: at 55/0.55 they read as "Christmas lights".

## Critic prompts that worked
- Two blind critics, the JPEGs plus "Manhattan Bridge and Brooklyn Bridge seen from DUMBO on a rainy night", told to judge only the
  bridges (sky/water/city are placeholders of other units), score per image and overall, ranked flaws with concrete fixes, < 500 words.
  Scores: r2 4/4 (blue-hour placeholder sky, bridges only), r5 4/4, r7 5/4 (composed rainy build), r8 5/5.5 (window 6/6.5),
  r9 5/5 (window 6/5), r10 5 (window 6). Plateau around 5: the window views (the real use) hold at 6; close-ups fail on wet
  material response, under-deck detail and train bodies.
- Recurring critic themes and what fixed them:
  - "Halftone dots / moiré on the deck": the shader lattice dither. Fixed with real members.
  - "White zig-zag decal": truss diagonals catching wet env reflection and lamp light. Fixed by reducing lamp gain (0.03 to 0.014) and
    damping specular on downward faces (smoothstep(-0.6, 0.2, N.y)).
  - "Floating orbs": lamps whose posts were 1 px lines. Fixed by building the posts as beams.
  - "Neon tube" trains: v flipped (see gotchas), then too bright. Interior 1.0 × (0.84, 0.95, 0.92) with 30 % mullions.
  - "BB towers are brown blobs / slabs": needed more flood (0.95 × warm white) and darker arch reveals (0.08), not more geometry.
- Tell critics which elements are other units' placeholders (sky, water, city, shoreline). Otherwise they spend half the budget on them.

## Perf
- r8: bridge ~166k tris (lead's budget: don't grow; detail goes into shaders except on the MB Brooklyn tower at 145 m).
- r4: bridge ~160k tris, 4.7k line segments, 868 lights, 867 cars, 12 trains (1.7k tris); glb 20 MB before meshopt. Build 3 s.

## More gotchas
- **glTF export flips TEXCOORD_0.v (v' = 1 - v)**, also noted by the facades unit. The subway trains rendered as a thin line at
  floor height because the window band, roof and end-face codes all live in v. Un-flip in the fragment shader:
  `vec2 uv = vec2(vUv.x, 1.0 - vUv.y)`. BRIDGE_FS does the same before calling bridgeShade().
- **From the apartment you look UP at the MB deck (about 9° at 150 m)**, so the trains on the lower level are only seen through the
  outer truss, under the upper deck. Keep the walkway deck thin and the fence as lines, or the trains vanish.

- **BB arch openings must reach below the roadway** (truss_d + 1 m), or the stiffening trusses run into solid masonry at the towers.
- **Traffic density**: never force at least one car per path segment (`max(1, ...)`); 24 m segments then gave a continuous red band.
  Use a Bernoulli remainder on seg/dens.
- **Composed build vs window**: the BB Brooklyn tower (bearing 274.5) is outside cam=window; judge BB legibility on its
  Manhattan tower at 845 m, where haze is strong, so the flood needs about 2.2x more gain than looks right up close.

## Milestone summary (final, r13)
- **Wet lighting, two layers.**
  1. A cheap "nearest lamp on a 30 m world grid" Blinn glint everywhere (`brLampGlint`).
  2. True GGX glints from the 24 real lamps nearest the MB Brooklyn tower (`brHeroGlints`, uniforms uBrLampP/uBrLampC). The lamps
     are chosen by station |s| < 140 m in gen_bridge_manhattan.py and written to the generated `src/world/skyline_bridge_lamps.js`
     (regenerate when geo.json changes). `installBridgeUniforms(uniforms)` adds the uniforms to the shared skyline set. createTrains
     calls it, so no extra wiring is needed. Rain halo: each hero lamp also gets a large faint point (size 1.8 m, 3.5 % intensity).
- **Roughness in the rain:** 0.32 on painted steel, 0.16 in the vertical rain runs, 0.06 in road puddles. Fresnel F0 = 0.03 (water film).
- **Critic trajectory (overall / window):** r2 4, r5 4, r7 4.5, r8 5.3 / 6.3, r9 5 / 5.5, r10 5 / 6, r12 5 / 6.
  The window views (the product) settled at 6. The remaining critic asks are mostly close-range: train car shells, MB deck depth
  in side view, under-deck connections, and the MB pier (land from the near unit will hide most of it).
- **Budget:** bridge ~166k tris, 24-lamp GGX loop only on bridge fragments (loop skips lamps > 300 m away).
- **Known gaps / ideas for a next round:** the BB Brooklyn tower is outside cam=window, so the BB reads only via its Manhattan
  tower at 845 m through heavy haze. A per-car shell for the trains (gaps, end doors) is the biggest close-up win. MB anchorage
  archway detail could be revisited once the near unit's DUMBO streets exist under it.
