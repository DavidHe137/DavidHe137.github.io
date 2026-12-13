# Skyline near field: agent notes (owner: near unit)

Format: Problem → Workaround → Where it applies.

## Contract (summary; full header in tools/blender/gen_dumbo_blocks.py and src/world/skyline_near.js)
- `gen_dumbo_blocks.build(rng, data=None, geo=None, streets=True, rooftops=True, lamps=True)` composes the whole near field into
  `skyline_lib.near / lines / lights` and rewrites the GENERATED lamp table in `src/world/skyline_near.js`.
  `gen_rooftop_clutter.build(rng)` is a no-op (clutter is scattered per roof from gen_dumbo_blocks via `scatter()`).
  `gen_water_tower` has no `build(rng)`; its `build(rng, L, lines, cx, cy, cz, gallons=...)` is a part generator.
- Inputs: `tools/skyline/geo.json` (anchor, bearing, street/river y, projection constants), `assets/data/skyline/footprints.json`
  (v1 or v2 keys), `assets/data/skyline/near_osm.json` (committed compact OSM: streets, park areas, lamps, trees, rails, coast).
  Refresh: `python3 tools/blender/gen_dumbo_common.py --fetch` (Overpass mirror) then `--compact`.
- Types 50–69 (see gen_dumbo_common.py). NEAR_FS needs COMMON (+ ATMO's `skyAmbient`) and the generated `NL/LP/LC` constants.
- Budget at r5: ~135k tris, glb 16 MB raw / 3.6 MB meshopt; 128 shading lamps; ~520 light sprites.

## Notes
- **Provisional anchor faced a wall.** The Water/Washington anchor in the brief stared at the 80.9 m Clocktower 55 m away.
  → Ray-cast OSM heights at eye height over ±29° along every Water St frontage before building anything (scratch script:
  project, step each ray 3 m, block if building top > eye − d·tan 2°). Only Empire Stores was clear; the data unit's
  25 Washington NW corner (one block north) is the canonical choice. → Any unit placing a camera from real data.
- **Overpass bans.** overpass-api.de answers "permanently banned" from this IP. → Use maps.mail.ru/osm/tools/overpass/api/interpreter
  (retry on 504), and commit a compacted extract so builds are offline. → Any OSM fetch.
- **Lamps for per-fragment lighting without new uniforms.** The lead's ShaderMaterial owns the uniforms. → The generator writes
  `const vec4 LP[NL]/LC[NL]` GLSL arrays between BEGIN/END GENERATED markers in skyline_near.js (top of file, before NEAR_FS is
  evaluated — a block at the end hits the template-literal TDZ). Keep the 128 most important lamps (intensity·range/(d+15)², ×0.25 behind the camera).
- **Bright "arcs" on the wet ground** were three different bugs, found one by one with a debug mode that colours each pixel by
  the index of the lamp contributing most specular (uDebug=4):
  1. hard light-range cutoff clipping GGX lobes → separate smooth spec window (1.1–2.6 × range);
  2. low-frequency normal-tilt noise → highlight contour lines; flat ground gets no macro normal tilt;
  3. isotropic GGX from low lamps far to the side makes horizontal bands. → On horizontal wet surfaces use an explicit
     streak lobe: Gaussian in azimuth difference (σ ≈ 0.01–0.06 rad) × Gaussian in elevation difference (σ ≈ 0.03–0.4),
     sharp core weight 0.005 and a broad glow lobe weight 0.07. Reads as photo-like vertical smears under each lamp.
  Also: capping GGX D (min(D,60)) makes every puddle in the lobe glow uniformly; don't cap below the lamp's own peak.
- **One NaN pixel blacks the whole frame** through UnrealBloom. → `if (any(isnan(col))||any(isinf(col))) col = 0` and clamp to 64
  at the end of the fragment shader; guard interior-mapping ray divisions. → Every far-scene shader.
- **Trees.** Leaf-card blobs with alpha-test read as "noisy sprites" to every critic and cost 220k tris. → Bare November trees:
  tapered 3-sided bark limbs (3 levels within 180 m, line ribbons beyond), a few 10-quad leaf clusters on half the trees with a
  dithered discard edge, size 0.6–1.5×. ~28k tris for ~300 trees.
- **Footprints v2 schema** renamed h/gy/floors/mat/yb → height/ground_y/levels/material/yearbuilt. → Loader accepts both.
- **pts_object crashes on an empty point layer** (skyline_lib). → Add an inert point at y = −5000 before export.
- **Preview near plane 0.02 m** z-fights 5–20 cm ground layers beyond ~80 m. Engine (near 5 m) is fine; don't chase it in shaders.
- **Critic brief matters.** "DUMBO rooftops and streets" made critics penalise the real geography (the window faces the Main
  Street lawn). Give critics the true place: "…looking NW over Plymouth St and the Main Street lawn of Brooklyn Bridge Park to
  the East River; DUMBO lofts and parked streets to the left", and say which layers belong to other units.

- **Streak lobe, final form.** Measuring the azimuth match at the surface point (R vs L) still produced arcs in some views.
  → Measure at the CAMERA: mirror the lamp in the plane y = P.y, take the camera's direction to that mirror image, and apply a
  Gaussian narrow in camera azimuth (σ ≈ 0.0015 + 0.012·rough rad) and long only DOWNWARD in elevation (σ ≈ 0.012 + 0.22·rough;
  upward σ = 1.5·σ_az). Guarantees vertical streaks under each lamp on screen; ripples/film widen it. Debug by A/B: zero one
  specular term per render.

## Critic log
r2 3.5 · r3 4/3.5 · r4 4.5 (left facade 6) · r5 4 (ground "reads as frost": grazing sky mirror too strong on rough ground → only glossy film mirrors the sky) · r6 4 ("diagonal scratches" → camera-space streak lobe; puddles smaller) · r7 4.5 (window/out 5, left 6). Open at wrap-up: cloned bare-tree silhouettes (needs 4–6 variants or CC0 plane trees), pale trunk-base caps, toy cars, repeated interior cards. Recurring asks: wet ground pools, tree quality, car quality, colour split.
