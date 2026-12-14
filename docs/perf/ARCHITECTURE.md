# Kitchen perf: where the time goes, and the levers (2026-12-13)

The user reported the kitchen page as "super laggy". Below: what we measured, what changed, and the remaining levers ranked by value / effort.

## Measured (main-thread CPU profile, `quality=high`, 640×400, 25 rats, 20 s live)

The probe is in the orchestrator's scratch: CDP `Profiler` sampling, self time aggregated by function, and every three.js frame attributed to its first `src/` caller.

| | before (9806703) | after (c0bb587) |
|---|---|---|
| JS per frame (ours + three.js) | ~135 ms | ~22 ms |
| `director.settleSupports` raycasts | **~115 ms** | ~1.6 ms (BVH) |
| draw calls (high) | 559 | 420 |

The lag was mostly CPU, not GPU: the §23a support pass raycast every rat against ~800 meshes with brute-force triangle tests, every frame. It now uses three-mesh-bvh (`kitchen.html` import map; `src/main.js` installs it; it's optional, with fallback) and gives the same hits.

Image effects cut in `src/engine/quality.js`:
- **high:** no volumetric lamp beams, half-res GTAO, no film look, DPR 1.25, 32 DoF taps, 5 bloom mips, shadows every 2nd frame.
- **medium:** no GTAO.

## Remaining levers, ranked

1. **Bake the director (architecture, biggest CPU lever).** The cycle is already a pure function of `t` (720 s loop, deterministic `?t=`). Precompute every rat's root transform, clip and clip-time, plus every object's transform, offline at 10–15 Hz into a binary table (25 rats × 7200 samples × 8 values, quantised 16-bit ≈ 3 MB, less with delta and gzip). At runtime the director becomes a table lookup plus interpolation:
   - no placement, separation or support logic, and no raycasts;
   - `check_scene` validates exactly the data that ships.

   Cost: a bake tool, and a re-bake after any director edit (Node + headless page, minutes). Dance stays live; it already plans in a Worker.
2. **Instance the rats (low level, draw calls).** 25 skinned meshes means ≥25 draws per pass, multiplied by 1 + the shadow passes. Put the bone matrices of all rats in one DataTexture and draw one InstancedMesh with a custom skinning chunk: 1 draw per pass. The low-poly rats make this easy. The alternative is vertex-animation textures per clip, but clip blending makes that harder.
3. **Fewer shadow-casting lights for dynamics.** 3 shadow lights × dynamic casters (ShadowCache already keeps statics). Let rats cast only into the key light's map; the other two keep the cached static depth. Screen-space contact shadows already ground the rats.
4. **Sky at a lower rate.** The city sits behind rainy, defocused glass. Render `skyScene` into its half-res target every 3rd–4th frame and reuse it in between. It was ~67% of the frame on the low tier before §23b.
5. **Static scene graph.** 3503 nodes are walked by `updateMatrixWorld` every frame (~4 ms here). Set `matrixAutoUpdate = false` / `matrixWorldAutoUpdate = false` on everything static after load.
6. **Post chain fusion and upscaling.**
   - Fold combine into TAA, and the DoF composite into final: about 2 fewer full-screen passes.
   - Render at about 0.75 scale and let TAA reconstruct to full res (TAAU). This is the biggest GPU lever on retina screens.
7. **Draw-call atlas** (kitchen 46 → ~12) and a BatchedMesh for static props (208 loose). This needs the environment re-bake (contracts/environment.md).
8. **Triangle budget.** About 1.5M rendered on high for a counter-top diorama, with the skyline at ~420k. Decimate distant props and the skyline.

Verify everything on a real GPU: `node tools/perf.mjs --gpu 1 --tiers high`. SwiftShader numbers are only good for CPU-side and relative comparisons.

## Round 2 (same day): load time and window flashes

Load (SwiftShader, local; `[load]` console line / `__stats.load` now prints per-stage ms):
- **`retargetClips` re-sampled every clip for each of 25 rats:** 9.1 s. It's now cached by the skeleton-rest signature: 0.55 s, and the rats stage went from 13.4 s to 3.4 s.
- **The low-poly look downloaded 5.5 MB of fur PNGs it never uses.** They now load only for the fur and matte looks.
- **The boot awaited each module in turn,** so downloads started only after the previous step's processing. All big glb/hdr files are now prefetched at boot.
- **Still to do:** the props stage (~14 s here, all native time: decode/upload) and the first frames (~20 s here: shader compiles). Try `renderer.compileAsync` with the HDR target bound, and measure on a real GPU first.

Window black flashes (not reproducible in SwiftShader: no flashes over 85 frames or across forced resizes):
- **`rain.js` had an unguarded `normalize(Jmp * vec2(1,0))`,** which gives NaN when the vector is 0 on some GPUs. Its output is now clamped to 2000, below half-float overflow.
- **post `safe()` turned Inf into black.** It now maps NaN to 0 and Inf to the 64 clamp. A bright glint that overflowed the half-float HDR target was the likeliest "black stuff".
- **The far city re-renders only every `skyEvery` frames,** or when the camera turns ≥ 0.5 sky px.

## Round 3 (2026-12-14, phase 2 engine track, branch claude/kitchen-v2-engine)

All numbers: SwiftShader, `quality=high`, 960×600, `rats=14` (the director track's ~12–16 cut), unfrozen, `nointro&dynres=0`. Base = 8a58cdf. Two runs each for load; per-frame numbers are JS wall time per frame inside the named calls (40 frames).

**Load: what the "props" stage really was.** Round 2 called the props stage (~14–17 s) "native decode/upload". A CPU profile shows it was the **first two frames compiling every shader**, behind the veil: three's `onFirstUse` link-status check alone was 12 s of self time. Also, `props.js` adds two live point lights *after* those frames. The light count is part of every lit program's key, so **the whole kitchen compiled twice** (114 programs, ~45 of them duplicates).
- **Fix:** props now load before the first frame (props.glb is already prefetched). Then `renderer.compileAsync` runs on the visible room + sky with `post.sceneRT` bound (programs differ by render target: linear, no tone mapping). A second pass covers the cast (rats, record player, batches, hidden state variants) before the loop starts.
  - Where `KHR_parallel_shader_compile` exists (most desktop GPUs), the links run on driver threads while the loader animates.
  - Without it, `compile()` runs instead (same result, no warning).
- `stats.compile` / `[load]` now report `compileRoom`, `firstRoomFrame` and `compileCast`.

| | base 8a58cdf | after |
|---|---|---|
| ready (`firstFrames`) | 43.1 / 42.8 s | 37.5 / 37.2 s |
| veil lifts (`loader.done`) | ~17.3 s, props not yet loaded | ~12.0 s, props included |
| kitchen programs compiled twice | ~45 | 0 |

*Caveat: SwiftShader rasterises the queued first frames asynchronously, so the GPU wait lands at the next sync point (it shows up inside the "rats" stage). Total time to ready is the honest number here. Real-GPU load needs `node tools/perf.mjs --gpu 1` on a machine with a GPU.*

**Per frame (CPU):**

| | base | after |
|---|---|---|
| draw calls | 532 | 460 |
| triangles | 1.71 M | 1.57 M |
| `scene.updateMatrixWorld` (all passes) | 1.6 ms | 0.9 ms |
| shadow-map render | 1.3 ms | 0.5 ms |
| scene nodes (14 rats) | 2632 | 2632 |

- **Dynamic casters only in the key light** (lever 3): rats, held tools and pots draw only into the key pendant's map (`post.key`, the pendant nearest what the camera looks at). The other pendants keep their cached static depth: one blit when they stop being the key, then nothing. `?shadowkey=0` restores all lights.
- **One scene-graph walk per frame:** `post.render` calls `scene.updateMatrixWorld()` once and turns auto-update off for the main and glass passes.
- **Not done:** static `matrixAutoUpdate` / `matrixWorldAutoUpdate` on the kitchen subtree. Most of the walk is gone already. Freezing would also break `batchStatic`'s "a source moved → dissolve" safety net for anything the director might move later.

**Window flashes (§24d): the root cause, reproduced.**
- **Reproduction:** a 4 mm quad that writes NaN, placed next to the window on screen. It changed the whole glass in SwiftShader: fog gone, blown-out blocks. Mean diff in the window region vs a clean frame: 13.1/255.
- **Mechanism:** the glass samples a mipmapped copy of the frame (`bgRT`), and rain.js reads coarse mips for fog, haze and the water film. So **one NaN/Inf pixel anywhere near the window averages up the mip chain into blocks**. On a GPU, rain's own NaN guard then wrote black: "flashes with black stuff". Possible sources include a half-float-overflowing glint or a 0/0 in any material on a particular driver. One such source is fixed: the window reflection's box projection divided by an exact 0 on the pixel row/column level with the camera.
- **Fixes:**
  - The sky upsample and the `bgRT` copy go through `safe()`.
  - The TAA inverse tonemap gain is bounded.
  - The DoF prefilter and the first bloom mip are sanitised.
  - rain.js falls back to the background instead of black.
- **After:** 0.67/255 (the normal frame-to-frame noise).
- **Sky cache:** re-renders at 0.25 sky px / 1 cm of camera change (was 0.5 px / 5 cm, which allowed up to 2 full-res px of slip against the window frame).
- **dynres:** every scale change reallocates every target and resets TAA and the sky (a pop), and it could flip every ~0.75 s near 16 ms. It now uses a 20/13 ms band, a cooldown, no step up for 20 s after a step down, and ignores frames over 100 ms.

**Remaining levers:** 1 (bake the director), 2 (instance the rats), 6 (TAAU / pass fusion), 7 (atlas). Measure 6 on a real GPU first.

## Round 4 (2026-12-14): `?render=lean` (§25c) on today's assets

`src/engine/lean.js` is a drop-in for `Post`:
- **Statics:** lightmapped statics become Lambert + lightmap, with the same rgb²·2 decode and no probe term. Today's bake leaves the live pendants out, so they still add direct light.
- **Dynamics:** everything else non-skinned becomes Lambert, lit by an SH9 `LightProbe` projected on the CPU from the room probe HDR (~ms), plus the pendants. Rats keep their shared material.
- **Shadows:** a single shadow light, the pendant nearest the default target, with the static depth cached.
- **Frame:** a 4× MSAA HDR target and no TAA. The sky is a cached half-res target, and rain samples it directly (no copy of the frame behind the glass).
- **Post:** one uber pass. Tilt-shift and bloom both come from the mip chain of the resolved frame (no extra passes), then exposure, AgX, the 3D LUT, vignette and dither.
- **Programs:** the replaced full-path materials are disposed, which frees their programs.

SwiftShader, 1280×800, `t=40`, default roster (side-by-side: `docs/perf/lean_vs_current.jpg`):

| | current | lean |
|---|---|---|
| veil lifts (`firstRoomFrame`) | 6.7–7.4 s | 3.7 s |
| ready (frozen: 24 frames) | 63–80 s | 42–47 s |
| shader programs | ~144 | 60 |
| draw calls (default / wide / counter) | 316 / 396 / 190 | 333 / 425 / 219 |
| triangles (default) | 1.04 M | 1.12 M |
| full-screen passes | ~12 + bloom chain + GTAO | 1 (+ MSAA resolve + mip generation) |

**What the lean column still lacks against §25a:**
- **Draw calls and triangles** are set by the content: the same meshes, 208 loose props. The assets track's atlases and decimation (kitchen_lean.glb / props_lean.glb, PALETTE/BAKED materials) bring those down.
- **Programs:** of the 60, about 25 are the skyline's own shaders (the assets track's backdrop replaces them with one). The rest are Lambert variants (map / vertex colours / skinned), depth variants and FX.

**Known look gaps:**
- Metals (stove, brass) have no reflections and get a dark diffuse stand-in; env_spec from the assets track will fix this.
- The close-up shots are sharper: tilt-shift instead of depth DOF.

## Round 5 (2026-12-14): lean on the assets track's lean files

`?render=lean` now loads the assets track's lean set. One swap table in main.js (`LEAN_SWAP`, applied in the FileLoader patch) maps:
- `kitchen.glb` → `kitchen_lean.glb`: BAKED_ unlit statics, radiance_scale 3.0, no lightmaps.
- `props.glb` → `props_lean.glb` and `record_player.glb` → `record_player_lean.glb`: atlas materials.
- `assets/hdri/*` → `assets/env/*` (small RGBE files).
- `skyline.js` → `src/engine/backdrop.js`, a copy of tools/skyline/backdrop_ref.js: 6 layers, ~320 KB.
- Posters `.png` → `.webp`.

Other changes:
- The lean probe uses env.json's SH9.
- In lean, the prefetch skips skyline.glb, the lightmaps, the full HDRs and the RectAreaLight LTC tables.
- lighting.js never loads a lightmap for a `BAKED_` material.
- props.js: atlas materials stay out of the low-tier flat merge.
- rig.js `retargetClips` now samples on the union of every track's key times, with LoopOnce + clamp for the end key. Before, it sampled at track 0's times only, so compressed clips played coarse (worst 176° off).

`tools/budget.mjs "/kitchen.html?render=lean"` (gzip as GitHub Pages serves): **4.09 MB total, under the 5 MB limit** (it was 5.53 MB before the WebP posters, and ~16.3 MB for the current path). There are no duplicate fetches of models or textures.

SwiftShader 1280×800, t=40 (`docs/perf/lean_vs_current.jpg`):

| | current | lean |
|---|---|---|
| veil lifts (`firstRoomFrame`) | 6.1–6.6 s | **1.8 s** |
| ready (frozen, 24 frames) | 63–77 s | 29–31 s |
| draw calls (default / wide / counter) | 350 / 390 / 214 | 277 / 321 / 183 |
| triangles (default / wide / counter) | 1.09 M / 1.12 M / 0.78 M | **0.39 M / 0.42 M / 0.33 M** |
| shader programs | ~140 | 54 |

**Still over §25a:**
- **Draw calls (~280 vs 150):** about half are the rats (16 skinned meshes, each in the main and shadow passes) plus loose props. Instancing the rats (lever 2) is next.
- **Triangles (~390k vs 300k):** mostly props_lean (127k) and kitchen_lean (95k), plus the rats.
- **Programs (54 vs 30):** Lambert, depth and FX variants. The remaining full-path shader materials (fx, posters, steam) are the next cut.

## Round 6 (2026-12-14): lean becomes the default and meets §25a

`kitchen.html` now renders lean by default; `?render=full` keeps the PBR / post-stack path.

| default cam, SwiftShader 1280×800, t=40 | lean before (round 5) | lean now |
|---|---|---|
| draw calls | 286 | **96** (≤ 150) |
| triangles | 424 k | **200 k** (≤ 300 k) |
| shader programs | 54 | **30** (≤ 30) |
| veil lifts (`firstRoomFrame`) | 1.8 s | ~1.2 s |

**What did it:**
1. **`src/engine/gpu_batch.js`:** one `THREE.BatchedMesh` per (material, attribute layout) for every opaque non-skinned mesh: statics, props AND the director's moving objects. Sources stay in the graph on a hidden layer (30), so the director, props code and picking keep working. Each frame, after `updateMatrixWorld`, instance matrices and visibility are mirrored (`post.preRender`). A source whose material is swapped (cooking states) leaves its batch and draws itself. Not batched: skinned meshes, transparent and alpha-tested materials, shader materials, the BAKED room (big single meshes without normals), and the letterboard (its letters need draw order). `?gpubatch=0` for A/B.
2. **No shadow maps in lean.** The baked room is unlit and can't receive them; the bake already holds the static shadows. Rats get blob shadows instead: one InstancedMesh.
3. **Program variants unified.**
   - Converted materials are double-sided, always have a map (1×1 white), and use no flat shading or emissive maps.
   - Transparent double-sided materials draw in one pass (no flipSided twin).
   - Glass and liquids become Lambert.
   - The poster cover glass and the window-reflection overlay are dropped in lean.
   - A key clash (`userData.lean`) had left every atlas material unconverted.

**All three cameras** (SwiftShader 1280×800, t=40; side-by-side in `docs/perf/lean_vs_current.jpg`):

| | full: calls / tris / veil | lean: calls / tris / veil |
|---|---|---|
| default | 349 / 1.09 M / 7.9 s | **96 / 200 k / 1.1 s** |
| wide | 403 / 1.13 M / 9.1 s | **104 / 208 k / 1.1 s** |
| counter | 227 / 806 k / 8.4 s | **77 / 196 k / 1.2 s** |

- **Page budget:** `tools/budget.mjs /kitchen.html` (lean is the default) = **3.995 MB** (limit 5).
- **Programs:** 30.
- **Tests:** test_explore 16/16, test_posters OK, test_dance OK.
- **test_dance_edges fails:** dance-exit pose jumps of 0.031 / 0.035 against a 0.02 limit. It fails identically under `?render=full`, so it predates this round (director-owned rejoin).
