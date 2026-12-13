# Engine contract (SPEC §11, §21)

## What the engine exposes

**Page hooks** (determinism, SPEC §7)
- `?t=<s>` freezes time.
- `?cam=<bookmark>` picks a camera, and `?cam=film` plays the §13 move.
- `?quality=high|medium|low`, `?debug=1`, `?post=0`, `?dynres=0`, `?nointro=1`.
- `?campos=x,y,z&camtarget=x,y,z&fov=&fstop=` sets an ad-hoc camera.
- `window.__ready` and `window.__stats` (fps, calls, tris, textures, standins, internal resolution).
- `window.__seek(t, frames)` → Promise. It freezes at `t` and renders `frames` frames; tools/film.mjs uses it.
- `window.__engine` holds the hook context below (debugging).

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
| characters | `createRat(id, {quality, fur})` → `{object, update(t, camera)}` | Falls back to `fur:false` if fur fails. |
| director | `createDirector({scene, rats:{id: rat.object}, anims, props: dyn, stands, quality, seed})` | Live: `update(dt)`. Under `?t=` or `__seek`: `setTime(t)` when t changes. |
| any module | `install(root, ctx)` → `{update(dt, t)}` | Generic fallback. |

**Sockets the engine consumes** (resolved by name, never by coordinates)
- `socket_poster_<n>`: 0- or 1-based, sorted numerically.
- `socket_fridge_overflow_<n>` (overflow) and `socket_letterboard`.
- For each socket, local +Z points out of the surface, and the size comes from `extras.w/h` or the x/y scale.

**Window glass:** the material named `GLASS_window` is replaced by reflection-only additive glass, because the city is in the far pass and transmission can't see it. When `src/world/rain.js` exists, the engine will hand it that mesh.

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
- `tools/web/viewer.html`: the asset viewer with track hooks.
