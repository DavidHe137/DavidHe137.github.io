# QA track notes (SPEC §22)

## Learnings
- **Depth, not "intersects", is the useful metric.** Every rat foot touches the counter, so a boolean `intersectsGeometry` flags everything. → *For pairs that intersect (`bvhcast` + `ExtendedTriangle.intersectsTriangle`), measure how far one mesh's vertices sit inside the other: BVH `closestPointToPoint` plus the face normal sign. Resting contacts come out under 4 mm, real clipping at 15–50 mm.* → Any clipping gate.
- **The face-normal inside test over-reports on open or merged meshes** (single planes, `props_dressing_merged`, room shells): a point behind a plane reads as "inside". → *Also require (a) the closest point to lie along the normal (|cos| > 0.7, not beside an open edge) and (b) odd ray parity on 2 of 3 axis rays. Even so, tag pairs with merged dressing/room meshes `conf: verify`.*
- **Skinned rats:** `StaticGeometryGenerator([skinnedMesh])` bakes the posed world-space geometry per sample (25 rats ~170 ms). Drop triangles skinned mostly to `whiskersL/R`: they're open strips that break the inside test. The rat's merged mesh uses `drawRange` for LOD, and the generator ignores it (fine).
- **The nearest bone to the deepest point** tells the owner what clips (tail_14 → tail secondary motion, thighL → body in a wall). Skip face bones (whiskers, eyes, brows) or "whiskersR" shows up for every head contact.
- **Close-ups need line of sight.** The issue point is often inside a wall or behind the fridge. → *Try the audience direction first, then 7 fallback directions; a raycast from the point toward the camera must miss everything except the two meshes involved. Use exempt mesh names, not entity ids: "kitchen" as an entity would exempt every wall.* Draw a magenta ring at the projected point with a DOM overlay before the CDP screenshot.
- **Pixel checks without npm deps:** wrap `post.render` and call `gl.readPixels` right after it, in the same task, so the drawing buffer is intact. Reduce to 16 px block luminance plus exact-black fraction in-page and ship only the stats. Contact sheets are composited in the page with a 2D canvas: no sharp needed.
- **Network budget with CDP:** sum `encodedDataLength` per URL once. The local static server sends no cache headers, so prefetch + loader fetch everything twice; counting twice doubles the total (64 MB vs 34 MB).
- **Background jobs:** a shell `cmd &` inside a Bash call was restarted from scratch when the session resumed (etime reset). → *Use the tool's `run_in_background` and a log file.*
- **Speed (4-core container, SwiftShader):** load ~70 s per page. A geo sample is ~1 s seek (setTime spring warm-up + 1 frame at 400x250) plus ~1–2 s of checks. Two geo pages run in parallel with the render page. 720 s cycle at 2 s: ~21 min total; 535 s: ~16 min. Render shots at 480x300 every 8 s take ~1.5 s each. Close-ups (30) take ~5 min.
- **Worker chunk boundaries:** `long_idle` runs that start at a chunk start (e.g. t=360) are partial. Teleport/jump checks skip the first sample of a chunk.

## Results log (lean, visible episodes at default/counter cams, > 4 mm)
| build | visible | ≥ 10 mm | ≥ 20 mm | notes |
|---|---|---|---|---|
| integration bcd4371 | 908 | 274 | 134 | first scored run; blancher/taster "floats" were my stand false positives |
| director 1ecd504 | 783 | 261 | 104 | stand_* support fixed; compost, salt, cracker/peeler overlaps fixed |
| integration = director 54e3f8b | 777 | 259 | 96 | step-down support pass; 4 authored station poses allowlisted (time-windowed) |
| integration 59fdaf4 (600 s) | 835 | 263 | 106 | spider in pot, two-rat bowl carries; new: needle-drop parking (knife 48 mm into counter, peeler_2 in bowl_1) |
| **integration cbcc36d (final)** | 832 | 260 | 98 | step-down floats nearly gone (1 left); needle parking moved; the time-windowed allowlist entries went stale when the cycle was retimed (noodle_cook×pot now at 310-340) |
| **integration a0b489b, default page (lean + gpu_batch)** | 759 | 262 | 91 | clip-scoped station-pose allowlist; budget.mjs 3.995 MB gzip (OK), 92 calls, 30 programs, 190k tris; live 320-420 clean |
| **integration 65066ac (kettle on fridge; last)** | 745 | 263 | 111 | budget.mjs 3.996 MB gzip OK; 92 calls / 30 programs / 188k tris; live 320-420 clean; back-left drip pan renders cream vs grey elsewhere (kettle/) |
Render on all of them: 0 black frames or blocks. One 16 px live-mode block dip at the window-rect edge (t=300), with the window mean flat at 81: motion, not a flash.

- **Visibility via the seam, not the deepest point.** The deepest point is inside a mesh by definition, so an occlusion ray to it always hits the mesh itself. The centre of the surface-crossing curve lies on both surfaces, so it is what a viewer would see.
- **gpu_batch moves batched source meshes to a hidden layer, and a default `Raycaster` (layer 0) skips them.** Support rays then fell through boards and crates: 1256 "visible" episodes, mostly fake floats. → *`raycaster.layers.enableAll()` for every audit ray.*
- **Time-windowed allowlist entries go stale whenever the director retimes the cycle.** Better: scope by schedule segment (rat + clip/task id from `director.schedule.segments`) instead of seconds.
- **Allowlist entries can be scoped** with `within` (an object's bounds) and `t: [t0, t1]` (authored windows). Never allowlist a whole pair for the whole cycle.

- **Determinism (2026-12-15).** The same commit run twice gives byte-identical raw records, for geo (535 records, visibility included) and scenarios (1517). The real swing source was the *scenario schedule*: needle drops were placed at fractions of the cycle and pokes at seeded-random times within [10, T-40] on rats[index]. Any change to the cycle length or roster moved every needle and poke, so ±20 between "near-identical" commits. → *Fixed absolute schedule: needles at 140/350/560 s, pokes at fixed times on named rats.* Remaining legitimate differences between commits come from the bake itself.

## Next time
- §25d: once the bake table ships, add a data-only pass over the table (no rendering), which is exact and much faster. Keep the live-page pass for the reactive layer.
- Treat wire racks / slatted crates as support (rays fall between the wires: blancher on the oven rack, porter on the crate).
- Dedupe tail-into-counter into one systemic row per rat.
- Orbit-camera limits check (§24e): sample random orbits and assert the camera stays inside the room box and never sees unbuilt geometry.
