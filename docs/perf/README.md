# Render-cost profiles

`node tools/profile_areas.mjs "/index.html?t=30&quality=low" out.json` hides each top-level scene/skyScene object
(and the children of heavy ones) and records the draw calls, triangles and frame time it saves.

Caveats: this container renders with SwiftShader (CPU), so absolute ms are ~100x a real GPU and per-object timings
are noisy (+-500 ms). Trust draw calls / triangles exactly; trust only large ms deltas. Sub-group rows after the
skyline group in `profile_low_865b44a.json` are corrupted (visibility drift) and should be ignored.

## 2026-12-13, integration ~c899cf3, quality=low, t=30, 1280x800 (pre props 5408d4d trim)
Frame 5.56 s total, 437 calls, 1.18M tris.
| area | calls | tris | frame time saved by hiding |
|---|---|---|---|
| skyline (skyScene, behind the window) | 10 | 422k | **3.75 s (~67%)**, mostly the `near` group (park trees/lamps) |
| kitchen room (kitchen.glb) | 82 | 285k | 0.72 s |
| obj_ice_bath | 198 | 373k | 0.51 s |
| other props | 144 | 197k | 0.2 s (fruit bowl 42 calls, crock 14, wine 10) |
| record player | 45 | 33k | ~0.27 s |
| 10 rats | 20 | 94k | noise-level |
| post passes (TAA, DoF, bloom, grade) | - | - | ~0.4 s (total minus scene minus skyline) |

## 2026-12-13, engine-perf wrap-up (§23b): half-res skyScene + `near` dropped + film look trimmed, quality=low, t=30, 1280x800
| | frame (SwiftShader) | calls | tris |
|---|---|---|---|
| before (claude/kitchen-engine @58ffc67, merged into perf as 189755d) | 5742 ms | 293 | 1.357M |
| after (claude/kitchen-engine-perf, this commit) | **2191 ms (−62%)** | 291 | 1.220M |
The plain-scene time was unchanged (1691 vs 1666 ms), so the saving is the far pass (half res, no park trees/lamps) plus the trimmed final pass. Window before/after (high, `cam=window`): `docs/agent-notes/engine-perf-window-before-after.jpg`. Drops, bridge and city lights still read; the city is slightly softer.
