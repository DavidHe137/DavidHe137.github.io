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
