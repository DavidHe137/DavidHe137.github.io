# Engine contract (SPEC §11, §21)

## What the engine exposes

**Page hooks** (determinism, SPEC §7)
- `?lofi=1` forces the text version. It is used automatically when there's no WebGL2 or the boot throws before `__ready`.
- `?rats=N` and `?ratlook=lowpoly|matte|fur` (brigade).
- `?song=<s>` gives a deterministic dance-break shot (dance bridge); `?track=<id>` picks the song.
- `?winrefl=0` (window reflection), `?batch=0` and `?shadowcache=0` (perf), and `?fx=0` and `?rim=0` (lighting FX) are for A/B checks.
- `?t=<s>` freezes time.
- `?cam=<bookmark>` picks a camera, and `?cam=film` plays the §13 move.
- `?quality=high|medium|low`, `?debug=1`, `?post=0`, `?dynres=0`, `?nointro=1`.
- `?campos=x,y,z&camtarget=x,y,z&fov=&fstop=` sets an ad-hoc camera.
- `window.__ready` and `window.__stats` (fps, calls, tris, textures, standins, internal resolution).
- `window.__seek(t, frames)` → Promise. It freezes at `t` and renders `frames` frames; tools/film.mjs uses it.
- `window.__engine` holds the hook context below (debugging).
- `window.__orbit` is the explorable camera (§24e, `src/engine/orbit.js`). `__orbit.setOrbit({yaw, pitch, dist, target:[x,y,z]})` puts the camera at an orbit clamped exactly like user input, and returns `{pos, yaw, pitch, dist, target}`. `__orbit.active` is true while the user has the camera. Audit and shot tools can use it for extra viewpoints.
- `?shadowkey=0` lets dynamic casters draw into every shadow light (A/B; default: key light only).
- `__stats.load` per-stage ms: `kitchen, environment, sky+rain+reflection, posters, props, firstRoomFrame, compileRoom, rats, fx, dance, batch, gpuBatch, compileCast, textures, firstFrames` (`firstRoomFrame` now marks the end of the room boot: no room frames are drawn before the loop). `__stats.compile.{room,cast} = {ms, programs}`. `__stats.boot = {slices, maxSliceMs}`: the character boot runs in ~40 ms slices behind the veil; the veil lifts at `__ready` (docs/agent-notes/boot.md).

**Hook context** passed to track modules:
`ctx = { THREE, scene, skyScene, renderer, camera, quality, tier, time, post, sockets, props, propsApi, skyline, director }`
- `scene` is the interior: near 0.02, far 40.
- `skyScene` is the far city: near 5, far 9000. It renders first, then depth is cleared.

**How each track is called**
| Track | Call | Notes |
|---|---|---|
| kitchen | `assets/models/kitchen.glb`, plus `assets/textures/lightmaps/lightmaps.json` and `lights.json` | Lightmaps on UV1, linear EXR, intensity π. IBL diffuse is stripped from lightmapped materials. Only `lights.json → realtime` lights are drawn live. Exposure comes from `content/scene/engine.json → exposure.baked`. |
| skyline | `createSkyline({quality, loader})` | Its object goes in `skyScene`; `update(t)` runs each frame. |
| props | `createProps({quality, renderer})` | Its object goes in `scene`; `update(t, camera)` runs each frame. `dyn` and `stands` are passed to the director. |
| characters + director | `src/engine/brigade.js`: `createDirector({...danceOpts, scene, anims, ratFactory, props, propsApi, stands, config, quality, seed})`, where ratFactory calls `createRat(id, {quality, look, lod})` | Every roster rat is built on every tier (25). brigade owns screen-size `rat.setLOD` and sets `rat.lodOwner`. Shadows go only to the `shadowMax` largest rats. A support guard hides rats with no director surface under them. Tunables live in `content/scene/engine.json → rats`. Live: `update(dt)`; frozen: `setTime(t)`. |
| dance | `src/engine/dance_bridge.js`: `prepareDirectorDance()` adds the dance clips and a late-bound danceDriver to the director. `setupDance(env)` → `{hits, toggle(), update()}` | Record-player click → `music.toggle()` inside the gesture. createDance runs before `enterDance(clock)`; `exitDance()` follows. Uses `music.loadSong(playlist.json)`. |
| fx | `src/engine/fx.js` → props' `src/world/fx.js` `install(scene, ctx)` | Also installs the lighting FX: a cool rim on the rats plus candle/burner flicker. |
| window | `rain.js install(scene, ctx)` with `backgroundTexture` (the mipmapped behind-glass copy); then `installWindowReflection(scene)` | The glass draws in layer 2 after the opaques. `uGlassBackLod` is driven from the DoF CoC at infinity. Rain's `glassRefl` is 0 when the env reflection is present. |
| perf | `assets.js` `capTextures` / `batchStatic` / `batchRigid`; `post.js` ShadowCache; `lod.js` culling | `quality.texMax` and `batchCollapse` are set per tier. |
| any module | `install(root, ctx)` → `{update(dt, t)}` | Generic fallback. |

**Sockets the engine consumes** (resolved by name, never by coordinates)
- `socket_poster_<n>`: 0- or 1-based, sorted numerically.
- `socket_fridge_overflow_<n>` (overflow) and `socket_letterboard`.
- For each socket, local +Z points out of the surface, and the size comes from `extras.w/h` or the x/y scale.

**Window glass:** the material named `GLASS_window` is replaced by reflection-only additive glass, because the city is in the far pass and transmission can't see it. When `src/world/rain.js` exists, the engine will hand it that mesh.

**Explorable camera (§24e).**
- **Input:** left-drag / one finger orbits. Right, middle or shift-drag, or two fingers, pans. Wheel or pinch zooms. Releases carry inertia.
- **Going home:** double-click on empty space, the "view" button (bottom-left, shown while exploring), or H / Home all ease back to the start bookmark. Arrow keys orbit.
- **Clicks:** a press that moves 6 px or more is a drag, never a click (posters, record player).
- **Posters:** opening a poster from an explored pose returns to that pose on close.
- **Limits:** `content/scene/engine.json → explore` overrides `orbit.js DEFAULTS`: yaw / pitch / dist ranges, target box, camera box, and keep-out boxes (fridge, hood).
- **Focus:** while exploring, DoF focus eases to a BVH raycast at the screen centre (static set + props; nothing hit = 600 m, the city).
- **Bookmarks and film:** `?cam=` and the intro are unchanged. `?cam=film` disables input.

**Lean render path (§25c): the DEFAULT since round 6 (`?render=full` = the PBR path).** `src/engine/lean.js` (`LeanPost`, `leanify`, `leanLights`, `addProbe`); `__stats.render` is `"lean"` or `"full"`.
- **Rules (today's assets):**
  - Lightmapped statics become Lambert + lightmap (sqrt decode, no probe).
  - Other non-skinned materials become Lambert + SH9 probe + pendants.
  - Materials are kept when they are shader materials, `GLASS*`, `FX_*`, `LIQUID*`, additive, `userData.leanKeep`, or skinned (rats).
  - One shadow light. 4× MSAA, no TAA.
  - One uber pass: tilt-shift + mip bloom + AgX + LUT + vignette.
  - Rain samples the cached sky RT (`post.bgRT` is the sky in lean).
- **Data:** `engine.json → lean { bloom, tiltY, tiltBand, tiltMax, vignette }`.
- **Files:** lean loads the assets track's lean files through `LEAN_SWAP` in main.js: kitchen/props/record_player `_lean.glb`, `assets/env/*.hdr` + env.json SH9, `src/engine/backdrop.js` (the backdrop; re-copy from `tools/skyline/backdrop_ref.js` when it changes), and WebP posters.
- **Budget:** `tools/budget.mjs` measures lean at ~4.0 MB.
- **Batching:** `src/engine/gpu_batch.js` (`?gpubatch=0` off). Batched sources live on layer 30. Raycasts that must hit props or the record player need `raycaster.layers.enableAll()` (main.js's picking does this). Shadows in lean are blob shadows only (`renderer.shadowMap.enabled = false`).
- **Assets contract v0 (with the assets track):**
  - kitchen_lean.glb / props_lean.glb keep every node, socket and extras name.
  - Materials by prefix: `BAKED_*` (KHR_materials_unlit, radiance = srgbToLinear(tex) × `extras.lean.radiance_scale`, not pre-exposed), `PALETTE`, `METAL`, `GLASS_window`, `GLASS`, `EMIT_*`, `LABELS`.
  - `assets/env/env.json`: `sh9` + `key` light + env_spec.webp.
  - `assets/backdrop/backdrop.json`: layers + the camera they were rendered from.
  - Lean uses no lightmaps, HDRs or RectAreaLights once those files exist.

**Input (§24e + §25f).**
- **One pick for every clickable:** posters, the record player, and rats. Each rat is a sphere from its world bounds, never a skinned raycast. The nearest hit wins.
- **Click vs drag:** a click is a press that moved under 6 px, for mouse and touch alike.
- **Calls into the director** (each only if the method exists):
  - `director.poke(id, point)` → `{ id, level, glancers }` or null, inside the user gesture (docs/contracts/animation.md);
  - `director.hover(id | null, point)` when the hovered rat changes;
  - `director.lookAt(point | null)`: the pointer ray on the counter plane, at most once per frame;
  - `director.pickables()` → `[{ id, object, radius? }]` (fallback: the `rat_*` roots).
- `__stats.hover` / `__stats.lastPoke` let tests check the input side.

**Background stability (§24d):** every copy that feeds the sky upsample or the mipmapped behind-glass texture is sanitised (NaN → 0, Inf → 64). Modules that sample `backgroundTexture` can rely on finite values.

**Boot order (§24f):** kitchen → environment → sky / rain / reflection → posters → **props** → compile (visible room, HDR target bound) → first frame → veil lifts → rats → fx → dance → batching → compile (cast) → loop. A module that adds lights must load before the first frame, or every lit program recompiles.

## Loading

- What a visitor sees first is a picture of the scene's own first frame (`assets/preview/`, in `#loader`); the live scene fades in over it. `node tools/preview.mjs` takes it again: run it when the opening view changes.
- Nothing comes from another server: the fonts are in `assets/fonts` (Latin only).
- `dist/dance.js` (choreography and music player), the dance clips and the beat maps are fetched 7 s after the scene is up, or on the first touch of the record player.
- The page draws its meshes in batches (`gpu_batch.js`). Nothing may re-sort or replace the index of a batched geometry afterwards (a ray-lookup tree does, unless it is built with `indirect: true`): whole objects vanish. `node tools/check_batches.mjs` compares pictures with and without batches; `--without WEBGL_multi_draw,EXT_color_buffer_float` does so as on a phone that lacks these.
- `node tools/profile_page.mjs` and `tools/profile_tree.mjs` say where the time goes, `node tools/budget.mjs` what is downloaded.

## Per frame

- World matrices are made by `settle()` (`matrices.js`), which leaves alone whatever has not moved. Whoever changes a node changes its position, quaternion or scale, or sets `matrixWorldNeedsUpdate`: writing into `matrixWorld` alone is not seen.
- Everything that goes to the GPU for a frame (bones, batch matrices) is sent before the first pass: `lean.js` `upload()`. A texture sent in the middle of a pass makes a phone write the whole picture out and read it back.
- Rats that are not in the picture, nor anything they hold, move at 15 frames a second (`director.update(dt, seen)`). Frozen pages (`?t=`) and the checks move every rat every time.
- `node tools/bench_frame.mjs` gives the script time of a frame by part; `--record` and `--compare` say whether a change to this code moved anything.

## Data (edit these, not code)
- `content/scene/engine.json`: exposure, post parameters (white balance, bloom, CA, grain, DoF cat's-eye, haze, AO, contact shadows), the colour grade (baked into a 32³ LUT), camera bookmarks, bookmarks that follow live objects (`bookmarkTargets`), and the film keyframes.
- `content/papers.json` and `content/site.json`: posters, letterboard and the SEO block.
- Quality tiers are in `src/engine/quality.js`, as `TIERS`.

## Tools
- `node tools/optimize.mjs`: the glb pipeline (see SPEC §11).
- `node tools/shoot.mjs`: one screenshot.
- `node tools/film.mjs`: renders docs/film/kitchen.mp4.
- `node tools/perf.mjs --gpu 1`: tier and bookmark frame timings on a real GPU.
- `node tools/web/test_posters.mjs`: the poster interaction smoke test.
- `node tools/web/test_explore.mjs`: the explorable-camera test. 13 checks: drag, wheel, pan, touch pinch, limits, drag-is-not-a-click, double-click and button home, autofocus.
- `node tools/web/test_dance.mjs` and `node tools/web/test_dance_edges.mjs`: record player and dance-break tests.
- `node tools/web/check_scene.mjs [--times ..] [--extra "&song=60"]`: the §23a sloppiness gate. It fails on director warnings, stacked or overlapping rats, and floating, sunk or unsupported rats.
- `tools/web/viewer.html`: the asset viewer with track hooks.
