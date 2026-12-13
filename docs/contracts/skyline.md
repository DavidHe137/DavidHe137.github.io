# Skyline track: contract (SPEC §21)

Version 2 (FINAL, track wrapped up). Owner: the skyline lead (`claude/kitchen-skyline`). Changes are additive; old names stay as aliases for one milestone.

## Exposes
### `src/world/skyline.js`
- `export async function install(root, ctx)` (SPEC §11). `root` is the loaded `skyline.glb` scene. The function adds the skyline to
  `ctx.scene` (the engine's **far scene**) and returns `{ update(dt, t), dispose(), skyline }`.
- `export async function createSkyline({ quality, url = "/assets/models/skyline.glb", loader, exposure = 1, reflections = true, root })`
  returns `{ object, update(t), setExposure(x), uniforms, dispose() }`. The engine currently uses this one; both stay supported.
- `export const WATER_Y`: the river surface in world y (from `tools/skyline/geo.json`).
- **Output:** linear HDR radiance. The tonemapping and colorspace chunks are no-ops when rendering into a target. Materials are unlit
  ShaderMaterials; they ignore scene lights and fog. renderOrder: opaque 100, lines 101.5, sky 101, additive lights 102–103.
- **Depth:** every vertex is remapped along its view ray into `[min(220, 0.3·far), 0.9·far]`. This is direction-exact, so parallax is
  correct for any camera. Works for any `far` of at least about 60 m (the engine's far scene uses near 5 and far 9000).
- **Water reflection:** a mirrored low-res pass of the skyline inside `water.onBeforeRender`, run once per `update(t)` (about 13 draw calls).
- **Determinism:** animation depends only on `t`.

- **Quality tiers** (`quality` option / `ctx.quality`): `high` and `medium` differ in reflection resolution, streak samples and cloud
  octaves. `low` uses a 0.12-resolution mirror pass (without it the river reads pale) and drops the far rain field and the MB trains. `reflections: false` drops just the mirror pass.
- **Budget (final):** `skyline.glb` is 5.68 MB (meshopt medium, after `gltf-transform prune`), with 22 (high) / 18 (low) skyline draw calls per frame, mirror pass included.

### `src/world/rain.js` (rain on glass, the hero effect; rain unit, final d1ec107)
- `install(root, ctx{ backgroundTexture, glassBackLod, dropCoc, weather, quality })` applies the effect to meshes whose material name
  starts with `GLASS_window` (`userData.panes = [cols, rows]` for equal cells), and returns `{ update(dt, t), setBackground(tex, { glassBackLod, dropCoc }), setWeather, dispose }`.
- `dropCoc` (px) defocuses the drops in-shader for a pipeline whose DOF ignores the glass depth. For a city-focused view use about 5 px at
  900 px height; for focus on the glass use 0 with real DOF. `lampRefl` is 0 by default (the environment owns the room reflection), and
  pendant glints use root nodes named `light_pendant_*`. `quality: 'low'` skips the pinpoint gather and the small-bead layer.
- Also exports `applyRain(material, { renderer, camera, quality })` and `createRainPane(opts)`.
- **Consumes** `ctx.backgroundTexture`: the far scene plus interior opaques, mipmapped HalfFloat, captured before the glass pass and
  provided by the engine. It falls back to a procedural bokeh texture.

### `assets/models/skyline.glb`
- The root node is `skyline`. Children: `city`, `near`, `bridge`, `trains` (triangles), `lines`, `train_tracks` (lines), `lights`, `traffic` (points).
- The attribute layout is in `docs/skyline/BRIEF.md` (geometry contract). The file is regenerated with
  `blender -b -P tools/blender/skyline_build.py -- --final`. Never edit the glb by hand.

### Unit generators (composed by `tools/blender/skyline_build.py`; each is optional)
- `gen_facade.build(rng, footprints=None, ground=True, max_buildings=0, view_cull=True)` (facades unit, final d69f9d5) reads footprints.json
  (long or compact schema; `near:true` is skipped; landmark ids aliased via `LANDMARK_ALIASES`; `spire` = tip height) and geo.json.
  Records with `parts` are extruded as given; named landmarks (One WTC, 8 Spruce, Woolworth, One Manhattan Square, …) use `gen_facade_landmarks`. It writes `skyline_lib.city` types 30–49 plus aviation and crown/spire
  glow lights. `ground=True` adds Manhattan ground from shoreline.mn plus the bulkhead. In `_INFO2.z`: type 37 > 1.0 means hero-lit;
  type 38 0.87 = dark-glass condo, 0.93 = rippled stainless; for 40/41 it is the light colour band; for 42 the LED level; for 49 the metal (< 0.2 gilt, < 0.7 verdigris, otherwise steel). Facade height = world y − `_INFO.z` (glTF flips TEXCOORD_0.v).
- `skyline_facade.js` exports `FACADE`, `CITY_FS` and `FACADE_PARAMS` (`darkFrac, sparseFrac, officeLit, homeLit, emitGain, officeGain, homeGain, glassGain, crownGain, spireGain`, injected as #defines; set them before
  `createSkyline`). It uses the shared `uWet` and the atmo's `skyColor`, `skyAmbient`, `hazeAmount` and `hazeColor`.
- `gen_waterfront.build(rng)` (lead): FDR viaduct, lamps and traffic, esplanade railing and lamps, piers.
- `gen_bridge_manhattan.build(rng)` and `gen_bridge_brooklyn.build(rng)` (bridges unit): dimensions come from `docs/facts/skyline_bridges.json`
  (records with param/num) and positions from lat/lon facts via geo.py. They emit types 70–89, line kinds 3–4, and the extra layers
  `trains` (track-space triangles) and `train_tracks` (lines, _LW = track id, step, length). Shading is `skyline_bridge.js`
  (`BRIDGE_FS`, `BRIDGE_LINE_GLSL`, `createTrains`). Without geo.json they fall back to the provisional frame with a warning.
  - `BRIDGE_GLSL` (`bridgeShade` takes the un-flipped uv `vec2(vUv.x, 1 - vUv.y)`), `BRIDGE_FS`, `BRIDGE_LINE_GLSL` (line kinds 3/4, lit = `_LW.z`).
  - `createTrains({src, uniforms})`, and `installBridgeUniforms(uniforms)`, which adds `uBrLampP[24]`/`uBrLampC[24]` (GGX wet glints from real lamp positions). Call it before the first render; `createTrains` calls it.
  - `src/world/skyline_bridge_lamps.js` is GENERATED by `gen_bridge_manhattan.py` on every build. Never edit it by hand.
  - Type 72 with `_INFO2.x = -1` marks real MB truss members (dimmed lamp light). Type 72/84 with a positive `_INFO2.x` uses the legacy shader lattice.
- `ATMO` (water unit) exports `vec3 skyAmbient(vec3 n)`: cool overcast plus warm city-glow irradiance for a normal. Near and facades should use it for shadowed and wet surfaces so the warm/cool split carries through. The engine grade must not warm-balance this split away.
- `gen_dumbo_blocks.build(rng)` (near unit, final c194901) composes DUMBO blocks, streets, Main Street Park, parked cars and lamps into
  near/lines/lights (types 50–69) and rewrites the GENERATED lamp table (`LP`/`LC`, 96+ lamps) in `skyline_near.js`; merge conflicts there
  resolve by rebuilding. Inputs: geo.json, footprints.json (v1 or v2 keys) and the offline OSM extract `assets/data/skyline/near_osm.json`
  (ODbL; refresh with `gen_dumbo_common.py --fetch` then `--compact`). `gen_rooftop_clutter.build` is a no-op. `NEAR_FS` needs COMMON with `skyAmbient`.
  `skyline_rainfall.js` (water unit) reads the near lamp table read-only to light rain cones under lanterns.

## Consumes
- **`tools/skyline/geo.json`** (data unit) is the single source for the anchor lat/lon, `bearing_neg_z_deg`, `projection` (to and from
  world), `vertical.y_offset` (world_y = NAVD88 + offset), `street_y`, `moment` (local date and time, tide station), `river.y`,
  `manhattan_ground_y`, the window/camera box, and the landmark tower xz. Python helpers are in `tools/skyline/geo.py`
  (`to_world`, `from_world`, `navd_to_y`, `bearing_of`). JS consumers read the JSON and never copy the numbers.
  `python3 tools/skyline/tide.py [--at "YYYY-MM-DD HH:MM"]` re-derives the river level from NOAA.
  To switch vantage: edit anchor/bearing, then run fetch_footprints.py, make_manifest.py, landmark_table.py and shots.sh,
  then rebuild skyline.glb.
- **`assets/data/skyline/footprints.json`** (data unit, v2) has a `geo` copy plus, per building: id, name, landmark slug, poly, holes,
  ground_y, height, spire, yearbuilt, levels, era, class, material, parts[{poly,min_h,h}], vis and extras. It also carries shoreline,
  water, piers and fdr. Regenerate with `tools/skyline/fetch_footprints.py [--offline|--refresh]`.
- **`content/scene/skyline.json`** (data unit) is the placement manifest: {id, ref → footprint id, gen, layer, params}. Units may
  rewrite gen/params for their own layer but must keep ref.
- **`tools/skyline/geo.json`** (data unit): the anchor lat/lon (25 Washington St, DUMBO), the bearing of world −Z (318°), the y of the
  street, river and Manhattan ground, and the projection. Change the vantage here and regenerate.
- **`assets/data/skyline/footprints.json`** (data unit): the buildings in the window frustum.
- **`content/scene/skyline.json`**: the placement manifest. Each building carries its generator id and params.
- **From the environment:** the `GLASS_window` material name, and the window opening x ∈ [−1.9, 0.15], y ∈ [1.0, 2.85], glass at z −0.87.
  These are used only by rain.js and the preview mock. The skyline itself is placed in world coordinates and needs no sockets.
- **From the engine:** the far scene (near 5 m, far 9000 m) and `ctx.backgroundTexture` for rain.js.

## Weather is data (SPEC §21)
- `content/scene/skyline_weather.json` (lead-owned) holds `{ weather: { preset, rain, cloudBase, cloudFull, cover, glow, skyLevel, visibility,
  mist, halo, blueHour, wind, wet } }`. Presets: `rain-night` (the default), `heavy-rain`, `drizzle-fog`, `dry-overcast`, `blue-hour`.
  The defaults and presets live in `src/world/skyline_atmo.js` (`WEATHER_DEFAULTS`, `WEATHER_PRESETS`).
- `createSkyline({ weather })` or the JSON file sets the weather at load; `skyline.setWeather({ preset | fields })` hot-swaps it.
  The uniforms are `uWRain, uWCover, uWSky, uWVis, uWMist, uWHalo, uWBlue, uWCloud, uWWind, uWGlow, uWet, uRain`.
- The preview takes `?weather=<preset>`. The tide stays in geo.json. `content/scene/skyline.json` is the data unit's building manifest. For now they are constants in `skyline_atmo.js` and `skyline_water.js`.

## Degradation
- If the skyline glb is missing, the engine shows its own stand-in.
- `reflections: false` skips the mirrored pass; `quality: 'low'` drops the rain field and trains.
- `skyline_build.py` composes units with `try/except`: a missing or failing generator is skipped with a warning. Watch the `near~N` /
  `city tris~N` counts in the build log; a 0 means a unit dropped out.
- rain.js falls back to procedural bokeh without `ctx.backgroundTexture`.
