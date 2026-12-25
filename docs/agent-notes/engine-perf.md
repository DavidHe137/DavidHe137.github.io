# Engine perf unit notes (SPEC §22)

Owner files: `src/engine/lod.js`, `src/engine/quality.js`, `src/engine/post.js`, `src/engine/assets.js`, `tools/perf.mjs`, `tools/optimize.mjs`.

## How to measure
- `node tools/perf.mjs --tiers high,low --cams default --secs 0 --probe 1 --q "t=30"` runs on SwiftShader (the default). It gives exact calls and tris, broken down per pass (sky / main / shadow / glass / post) and per scene group (rats, kitchen "Scene", props, static_batches, obj_* director objects...). A tier takes about 5 minutes to load.
- `--eval file.js` evaluates an expression in the page after `__ready` (ad-hoc probes; examples are in the history of this file's commits).
- `--gpu 1` launches headful Chromium with vsync and the frame-rate limit off (Metal through ANGLE on macOS). It is the only mode whose fps means anything. Use `--secs 8 --w 1600 --h 1000`.
- The probe's pass totals cover **2 frames** (n=2 for main): it wraps two rAF intervals. Halve them. `__stats.calls` is per frame.
- `?batch=0` and `?shadowcache=0` give A/B comparisons.

## Before / after (SwiftShader, 1600×1000, `?cam=default&t=30`, per frame)

| Build | Tier | Calls | Tris | Main calls | Shadow calls | Sky calls | Post calls |
|---|---|---|---|---|---|---|---|
| engine HEAD (old furry rats, 9 sub-meshes each) | high | 1032 | 2.20M | 779 | 211 | 20 | 27 |
| engine HEAD (old furry rats) | low | 679 | 1.68M | 534 | 113 | 16 | 20 |
| + character branch low-poly rats (1 mesh each), no perf work | high | 732 | 2.29M | 429 | 261 | 20 | 27 |
| + perf milestone 1 (rat culling/LOD, batchStatic, shadow cache) | high | 512 | 1.83M | 353 | 117 | 20 | 27 |
| + perf milestone 1 | low | 396 | 1.46M | 326 | 38 | 16 (+3 water mirror) | 20 |
| + milestone 2 (rigid batching, record player, 3D chunks 1.0 m, combine skip) | high | 459 | 1.82M | 319 | 98 | 20 | 27 |
| + milestone 2 | low | 332 | 1.50M | 270 | 31 | 16 | 19 |
| (experiment, rejected) low + texture collapse 0.3 m, 2D chunks | low | 282 | 1.54M | 216 | 35 | 16 | 19 |

Visual check (1200×750, `t=30`, vs. the character-branch "before"): high has mean abs diff 0.14/255 (TAA noise). Low has 0.26/255 without texture collapse, and 3.7/255 with the 1024 texture cap (slightly softer wood). Texture collapse (any radius) **blanks labels**: rejected, `batchCollapse: 0`.

**Texture memory** (sum of referenced image textures, RGBA8 + mips): **1147 MB** on every tier before; **584 MB** on low with `texMax: 1024` (32 kitchen/props textures capped, about 505 MB saved). Most of what's left is 107 textures at 1024².

### Why low is still above 250 calls (what's left, per frame)
main 270 = kitchen 46 (43 lightmapped meshes, one unique material + lightmap each) + props leftovers 77 (27 textured unique materials, 13 Physical with extras, 12 transparent, 5 state_*, 3 alpha-tested, 2 morph) + static batches 35 + director objects about 60 (after rigid merge) + posters 10 + rats 10 + record player 8 + letterboard 2. shadow 31, sky 16, post 19.
Getting to ≤250 needs **asset-side** merging, routed to the owners:
- environment: atlas the kitchen lightmaps and join meshes per base material (46 → about 12).
- props: atlas textures per prop group and join by (prop, material): shelf dressing, cookbooks, jars, fridge dressing, fruit bowl.
- props / animation: pots, woks and so on as fewer meshes per object.

That's about −60 to −80 calls.

The brief's "16M tris / 2,400 calls on high" predates the fur LOD and the merged rat. The numbers above are current.

**Where low's triangles go (1.46M):** the skyline is about 1M of it. That's 0.70M in the sky pass plus 0.28M in skyline.js's own water-mirror pass, which shows up in the "post" bucket as the "Scene/Mesh|Mesh|Points" render. The interior is about 0.45M. The skyline is frozen (§23). If the low tier needs headroom, the lever is skyline `QUALITY.low.refl` or a reduced mirror scene.

## What was done, and why

### Rat culling + LOD (lod.js, `FurLOD`)
- **Problem:** the character track sets `frustumCulled=false` on rats, because skinned bind-pose bounds are wrong once a rat animates. So every rat is drawn in the main pass **and in every shadow map**, wherever it is.
- **Workaround:** each frame, give every rat mesh a hand-made `mesh.boundingSphere` (r = 0.17 m × scale, centred 5 cm above the root bone, converted into the mesh's local space) and turn `frustumCulled` back on. three's `Frustum.intersectsObject` uses `object.boundingSphere` when it is defined (SkinnedMesh), so culling then works per pass: the main camera and each shadow camera. Centre it on the root bone, not `rat.object`, because rope/climb rigs move the root bone.
- `rat.setLOD(0|1|2)` (character API: a draw range; mid drops the mouth interior, far also drops the whiskers) is picked from projected height. The height is 0.11 m × scale, between all-fours and reared. Thresholds are `ratLodPx` per tier, with 15% hysteresis. The low tier never uses hero (`ratMaxLod: 1`).
- On-screen rats smaller than `ratShadowPx` stop casting shadows. Off-screen rats keep casting, since their shadows can fall into view.

### Static batching (assets.js `batchStatic`)
- Props are about 282 meshes with 178 unique materials, and gltf dedup already merged the identical ones. So "merge by material" alone gains little.
- **Plain** materials (Standard/Physical with no textures, no physical extras, default envMapIntensity, no onBeforeCompile) collapse into **one** material per (side, flatShading, castShadow, receiveShadow) key. Colour goes into the `color` vertex attribute; roughness/metalness go into a `pbrRM` attribute, and emissive into `pbrE`. A small onBeforeCompile replaces `roughnessmap_fragment` / `metalnessmap_fragment` and sets `totalEmissiveRadiance`. The look is the same: the pixel diff vs before is mean 0.14/255, which is TAA jitter.
- Textured materials merge only with meshes that share the exact material. On the low tier, `batchCollapse` (m) lets small textured props join the plain batch with the average colour of their map, read from an 8×8 canvas downsample.
- **Originals are hidden, not removed.** `Box3.setFromObject`, `getObjectByName` and sockets keep working, because `expandByObject` ignores visibility.
- **Self-healing:** every 15 frames each source is checked. If it was re-shown, an ancestor got hidden, or its matrixWorld changed, the whole batch dissolves and the originals come back. Unmerged static leftovers are watched the same way. Either way, `scene.userData.staticVersion` bumps.
- **Skipped:** `dyn_*`, `stand_*`, `state_*`, `holder_*`, `socket_*`, `col_*` subtrees; skinned, instanced, morphing and multi-material meshes; transparent or alpha-tested materials; meshes with renderOrder, non-default layers, a custom onBeforeRender, or `userData.noBatch`.
- **Gotcha:** meshopt-quantised attributes are normalised ints, and some are interleaved. Read them through `getComponent` into Float32 before calling `applyMatrix4`. A negative-determinant world matrix means swapping the index winding.
- **`dyn_*` templates** (props.dyn) sit visible at the world origin. They were frustum-culled in the default view (no measured gain), but they are wasted work for any camera looking at the floor. They are hidden now. An instance-level `clone()` re-shows each copy, so director/props consumers see the old behaviour.

### Cached static shadow maps (post.js `ShadowCache`)
- The pendants don't move, and the kitchen plus the batched props don't either. Their depth is rendered once per light into a cache target. Each shadow update then blits the cache into the light's shadow map with `renderer.copyTextureToTexture(depthTex, depthTex)`, which r187 does as a DEPTH_BUFFER_BIT blitFramebuffer. Only dynamic casters (rats, director objects) are drawn on top, with `renderer.clear` stubbed out for that call.
- Static = `userData.staticShadow`, set by batchStatic. Without it everything counts as dynamic, which is correct but gains nothing.
- The cache rebuilds when `staticVersion` bumps or a light's matrix, target, cone, near/far or map size changes. `stats.shadowCache.rebuilds` should stay at 2 (one before batching, one after).
- **Gotchas:**
  - `WebGLShadowMap.render` sets `needsUpdate = false`, so set it back to true before the second internal call.
  - Respect `autoUpdate=false && needsUpdate=false` in the wrapper. Otherwise you blit the static map over a shadow map that wasn't going to be redrawn, and the rats' shadows vanish on skipped frames (shadowEvery).
  - Shadow cameras use the main camera's layers unless `shadow.camera.layers` has a bit other than 0 set (r187 WebGLShadowMap). That allows per-light caster layers if ever needed.
- Result on high: shadow calls went from 261 to 117 per frame. The remainder is director objects plus rats, × 2 lights.

### Post (post.js) and tiers (quality.js)
- On the low tier (AO, haze and contact shadows all off) the combine pass is an identity, so it is skipped. TAA reads sceneRT directly. That is one less full-res HDR pass.
- GTAO runs at half res whenever the internal frame exceeds `aoFullMaxPx` (high: 2.4 MP).
- The high tier's `maxDpr` went from 2 to 1.5. On an M1 laptop at 1600×1000 CSS that is 3.6 MP internal instead of 6.4 MP. TAA plus the sharpen pass already resolve finer than the display, so 2× mostly paid for GTAO, DoF and volumetric fill. This is GPU reasoning, not a measurement. Confirm with `perf.mjs --gpu 1`.

## Expected real-GPU numbers (to confirm with `node tools/perf.mjs --gpu 1`)
Not measured here: the container has no GPU. These are the targets and the reasoning behind them:
- M1-class at 1600×1000 high (dpr 1.5, 3.6 MP): about 350 main calls plus about 120 shadow calls is CPU-light, under 2 ms of WebGL submission. GPU cost is dominated by the post chain at 3.6 MP plus 2 × 2048² shadow maps. Expect 55–60 fps, with dynres (`minScale 0.6`) as the safety net.
- If it misses: first lower `dofSamples` (80 → 48), then `shadowSize` (2048 → 1536), then `volumetrics` steps (14 → 10).

## Verification of self-healing batching (milestone 2)
- **Seek test:** one page seeks `t` = 30 → 70 → 110 → 150 → 190 (32 frames each) with batching. It was compared against a fresh `?t=190&batch=0` page. Result: 0 static or rigid dissolves, no errors, nothing missing. The diff is film grain (different frame index) plus one rat's pose, which differs because of director spring warm-up after a seek; that is unrelated to batching. Calls: 354 vs 544.
- **Dance break** (`?t=30&song=40`, low): 549 → 354 calls, nothing missing, no errors.
- **Live mode** (director playing, no freeze): 19 SwiftShader frames, no dissolves, no errors. That is too few frames to say more. On a real GPU, watch `__stats.batch.dissolved` and `__stats.rigid.dissolved`. A batch that keeps dissolving means a source moves: mark that node `userData.noBatch = true`, or let its owner name it `dyn_*`.
- Raycasts ignore `visible` (r187 `Raycaster.intersect` only tests layers), so the hidden originals stay pickable. That covers poster hits and record-player hits.

## Gotchas found on the way
- **Don't change files in a worktree while a perf or shoot page is loading there.** ES modules load lazily (track modules via `tryImport`), so a run can mix old and new code.
- The probe's "post" bucket includes **skyline.js's own reflection render** ("Scene/Mesh|Mesh|Points", from `water.onBeforeRender`). It isn't post-processing.
- `perf.mjs` with `?t=` freezes time. In that mode main.js forces `shadowMap.needsUpdate` every frame, so calls are the **peak** frame. Live, low re-renders shadows every 3rd frame (`shadowEvery`), so the average is about 20 lower.

## Wrap-up (§23b/§23c): half-res sky, no `near`, NaN guard, film look trimmed
- **Half-res far city:** `TIERS.*.skyScale = 0.5`. post.js renders skyScene into `skyRT` (half the internal res, with its own depth). It then bilinearly copies that into the freshly cleared sceneRT (`_pass(copy)` while autoClear is off) before the interior draws. skyline.js's `setView` reads the bound RT size, so pixel-sized lights and points stay the same apparent size. The water-mirror RT is sized from the drawing buffer and is unaffected.
- **`near` dropped:** `createSkyline({ near = false })` no longer adds the park trees/lamps group (about 420k tris in 10 calls, most of the far pass's fragment cost). `near: true` restores it. The glb still contains `near`. Dropping it from the skyline export would also shrink the download: that's a generator change, not done (§23c stop).
- **NaN/Inf guard:** `safe(c)` in the post HEADER returns 0 for NaN/Inf and clamps to [0, 64]. It's applied at the COMBINE input and output, to every TAA current/history read (`tm()` and the Catmull-Rom history), and in FINAL. One bad pixel used to become a black DoF/bloom disc, and TAA history kept it forever. **The source material was not found** (time budget). To hunt it, render `?post=0` and read pixels back for NaN around the shelf jars.
- **Film look:** `filmLook: false` on medium and low sets CA, grain and sharpen to 0. FINAL now skips the 2 CA taps and 4 sharpen taps when they're 0 (uniform branches). Sharpening also rang on flat facets. Medium also loses volumetrics. Low drops to 3 bloom mips.
- **Measured** (tools/profile_areas.mjs, low, t=30, 1280×800, SwiftShader): frame went from 5742 ms to **2191 ms (−62%)**, calls 293 → 291, tris 1.357M → 1.220M. The window shot holds: see `engine-perf-window-before-after.jpg` (top before, bottom after). Calls are still above 250. Per §23c that's a target, not a blocker; the rest is asset-side (kitchen lightmap atlas, props atlas/join, director objects).

## Dec 22: phones and dynamic resolution

- Phones start at 1.75 px per point (they were at 1: 390 x 664 on a 1170 x 1992 screen), tablets at 1.25. Floors 0.35 / 0.4 (Dec 25: 0.55 / 0.5).
- The steps moved to `src/engine/dynres.js`. It can go back up on a 60 Hz screen, and it notices when a step down changes
  nothing (an iPhone in low power mode shows 30 fps whatever is drawn) and goes back to full sharpness.
- `setViewOffset(w, h, ...)` also sets `camera.aspect = w / h`. Pass a frame of the camera's own shape.
- The soft focus in lean.js uses 8 fixed taps. Four taps turned by noise made a flickering comb of strong edges.

## Dec 25: what a phone's GPU pays for

- A phone draws in tiles on the chip. What costs is not calls or triangles but memory traffic: each time a pass ends, every
  sample of the frame goes out, and comes back in if the pass goes on. **Any texture upload in the middle of a pass ends it
  in Safari** (up to 17 always; from 18 if the texture was already drawn with in this frame). Buffer uploads do not.
  So `LeanPost.upload()` sends bones and batch matrices before the first pass. Something new that changes a data texture
  every frame belongs there too. Same reason: leave `perObjectFrustumCulled` and `sortObjects` of the batches off (each
  pass then sends its own list of what to draw).
- `scene_target.js`: our own multisampled framebuffer, packed floats (`?scenefmt=half`: as it was), depth thrown away.
- `contact.js`: one texture for all tops, three passes. `cs.add(area)` for another top; its cost is its rectangle plus
  what stands near it, and nothing while it is out of the picture.
- `rain.js`: the pane is drawn at the far plane in lean (no `gl_FragDepth`, one side). Drops no longer lie over the outer
  part of the window frame.
- `dynres.js`: floors 0.55 (phones) and 0.5 (tablets). Below 0.7 two samples per pixel.
