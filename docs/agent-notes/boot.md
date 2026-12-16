# Smooth boot (load perf, after the bundle work in bundle.md)

Problem: the veil lifted at the first room frame (~1.3 s), then the page froze for ~4 s in long tasks while the
characters loaded (no frames drawn at all: the loop only started at the end): 527, 217, 772, 614, 107, 1077 ms...

Measured with `node tools/web/load_trace.mjs "/kitchen.html?bundle=1"` (1280x800, SwiftShader, 2-3 runs each;
PerformanceObserver longtask from navigation to ready + 12 s, a mouse drag at ready + 3 s):

| | main (b11bea9) | this branch |
|---|---|---|
| veil lifts | 0.9-1.1 s | = ready |
| `window.__ready` (from navigation) | 6.50-6.56 s | 4.92-5.20 s |
| `firstFrames` mark (from kitchen start) | 5.55-5.68 s | 4.21-4.28 s |
| JS long tasks after the veil, before ready | 453, 1955, 171, 651, 501, 86, 966, 573 | none |
| longest boot slice (characters phase) | (unsliced, up to ~2 s tasks) | ~40-50 ms typ., max ~0.2 s (createDirector's plan + rigs: one sync step) |
| first drag: focus BVH build in one frame | ~210 ms | ~0-110 ms (prebuilt after ready in idle time) |

After ready only render frames remain (~470 ms each at 1280x800 in SwiftShader, CPU-rendered; ~150 ms at 640x400
`?quality=low`). The first two frames after the lift cost ~2x a steady frame here: that is the veil's 1.8 s
opacity + blur fade (stylesheet.css `#loader.done`) composited by SwiftShader, no JS. The ~2 s `(program)` stall in
the loop's first frames is SwiftShader JIT-compiling the 30 programs at first draw (it was there before too, split
between the room frames and the first loop frames); on a real GPU those programs link in `precompile`.

What changed:
- **Veil until live** (src/main.js): the veil lifts, and the camera intro starts, once the loop has drawn its first
  frames (`window.__ready`). Progress is honest: downloads 10-60 %, then rats, retarget, warm-up, dance/batches,
  compile, textures.
- **Slices** (src/main.js `slice()`, `env.slice`): boot work ends a slice every ~40 ms (`scheduler.yield()`, else a
  MessageChannel task), so input and the loader bar stay live. brigade.js yields per rat; dance_bridge.js and
  brigade.js retarget through `rig.retargetClipsAsync` (yields per clip); the director's initial seek yields per
  warm-up step (`opts.yield`, below); main.js yields between fx / dance / batching / gpu batch / compile / textures.
- **Retarget** (src/characters/rig.js): `retargetClips` is now a generator core (`retargetSteps`) with a sync and an
  async (`retargetClipsAsync(clips, src, dst, yieldFn)`) driver; same cache. The inner loop reuses its temporaries
  and writes Float32Arrays directly (same operations in the same order: output checked bit-identical to the old
  code for both the 28 dance clips and the 114 director clips). brigade.js prewarms the director's retarget on the
  first rat (added to the scene and `updateMatrixWorld(true)` exactly as createDirector does), so createDirector's
  own 26 calls are cache hits.
- **director.js (minimal, createDirector setup only)**: the final `setTime(opts.t ?? 0)` became
  `if (typeof opts.yield === "function") { ...setTime's exact body, with await opts.yield() after each warm-up step... }
  else setTime(opts.t ?? 0);`. Nothing else in director.js changed.
- **No hidden room frames**: the two `renderFrame(0)` calls before the characters are gone (the veil hides them;
  their uploads and first-draw shader work happen once either way, in the loop's first frames). Ready -1 s here.
- **Room compile not awaited** until the cast pass: with KHR_parallel_shader_compile the room's programs link while
  the characters build (no difference on SwiftShader, which has no parallel compile).
- **Texture pre-upload**: every scene texture goes through `renderer.initTexture` in slices behind the veil, so the
  intro camera / first drag do not hitch on uploads of things the first frames did not draw.
- **Focus BVHs** (first drag): built after ready, small meshes first, in idle callbacks (~8 ms per callback when the
  page is busy). Live pages only; `?t=` tools keep the exact old raycast state.

Determinism: frozen state (every rat bone's position/quaternion/scale + every director object's matrixWorld) hashes
bit-identically to main at `?t=37`, `?t=212.5&cam=counter`, `?song=24&t=300`. Screenshots differ from main only by
the same rain / dither / DoF noise main shows against itself (the lean post dithers by frame index and the shots wait
a wall-clock time).

Tools: `tools/web/load_trace.mjs` (long tasks, veil, ready, drag, boot stats; writes .shots/load_trace.json) and
`tools/web/load_profile.mjs` (V8 CPU profile: top self / inclusive, `--tree fn` children, `--from/--to` windows,
`--rel 1` relative to ready).

Not done (ideas): an offline bake of the retargeted clips is ~11 MB of float32 (the budget has ~0.85 MB left), so it
stays a runtime step; the director's plan (`runTask`, ~140 ms SwiftShader) and its warm-up (~0.6 s, now sliced) are
director internals; posters/letterboard canvases (~0.15 s, before characters) live in posters.js (not this unit).
