# Engine track, phase 2 (2026-12-14): agent notes

Format: **Problem → Workaround → Where it applies.**

- **The user's black window flashes didn't reproduce in SwiftShader.** → *Inject the fault instead of waiting for it: a 4 mm `ShaderMaterial` quad that writes `vec3(NaN)` (a NaN uniform from JS works) placed on screen next to the window. It showed at once that a single bad pixel poisons the mipmapped behind-glass copy. Diff the window region against a clean frame (13/255 broken vs 0.7 fixed).* → Any "can't reproduce on SwiftShader" glitch: inject NaN, Inf or overflow and see what spreads.
- **Mipmapped or blurred copies amplify bad pixels.** A mip chain (or any blur or bloom) averages one NaN/Inf into a block, and a downstream `isnan → black` guard turns it into a black block. → *Sanitise (`safe()`) at the copy that feeds the mips, not only at the consumers. Guards should fall back to a plausible colour, never black.* → bgRT, bloom, DoF, any pyramid.
- **The "props" load stage was really shader compilation:** the first two frames behind the veil compiled every program synchronously. Lights that a later module adds (props.js) change every lit program's key, so the whole kitchen compiled twice. → *Load everything that adds lights before the first frame. Run `renderer.compileAsync(scene, camera)` with the HDR render target bound (programs differ by target colour space and tone mapping). Hide invisible subtrees from `compile()` for the first pass: it compiles hidden objects too.* → Any three.js boot sequence.
- **In SwiftShader the GPU wait lands at the next sync point,** so a stage timer after `renderFrame` can show seconds that belong to an earlier stage (the rats stage looked 17 s slower while `loadBrigade` itself took 3 s). → *Compare total time to ready, or instrument inside the function.* → Every load-stage measurement.
- **`compileAsync` without `KHR_parallel_shader_compile` logs a warning** (which QA scripts may count). → *Check `renderer.extensions.has(...)` and call `compile()` instead.*
- **The explorable camera needs keep-out boxes, not just a camera box.** The camera box alone let the camera into the fridge (front at z 0.15) and the hood column. → *Clamp to the box, then push out of each avoid box toward +Z (the open side of the set). Check every corner of the allowed volume with `__orbit.setOrbit({yaw, pitch, dist, target})` screenshots (see `tools/web/test_explore.mjs` for the interaction checks).*
- **A drag must not count as a click:** browsers fire `click` after a mouse drag that ends on the same element. → *OrbitInput sets `dragged` past 6 px; the click handler calls `orbit.consumeDrag()` first.*
- **Pointer parallax fights a user-driven camera.** → *Bake the current parallax offset into the pose when the user grabs the camera, and disable parallax while exploring.*

- **Converting materials at runtime silently dropped their shader patches.** The kitchen lightmaps are sqrt-encoded and decoded in an `onBeforeCompile` patch; without it the counter went flat and olive. → *When you swap a material, read the source's `customProgramCacheKey()` to recover the patches you need, and compare side by side before trusting it.* → lean.js, any material swap.
- **A PBR metal has no diffuse.** Converted to Lambert, its bright base colour reads as white (the stove). → *Use a dark diffuse stand-in until there is an env reflection.* **`BATCH_plain` has `metalness: 1` as a placeholder** (real values are per vertex): exclude it.
- **`batchStatic` only accepted `MeshStandardMaterial`,** so every lean object went unbatched (+60 draw calls). → *Batching now accepts Lambert too.*
- **SH9 from an equirect HDR on the CPU takes a few ms.** A `CubeCamera` capture instead compiled every full-path material a second time (+70 programs, +13 s in SwiftShader).
- **Concurrent prefetch + loader requests both hit the network,** because the HTTP cache only helps once the first response completes. → *A `FileLoader.prototype.load` patch hands loaders the prefetch promise (main.js).*

- **Swapping to a parallel asset set:** one URL table applied inside the `FileLoader.prototype.load` patch catches every loader (GLTF, HDR) without touching the track modules. Only `<img>`-loaded files (posters) and the module imports need their own switch.
- **Retargeting must sample on the union of all tracks' key times.** Track 0 alone was sparse for resampled clips. Play the action LoopOnce + `clampWhenFinished`, or the key at t = duration wraps to frame 0.

- **`1 << 31` is negative in JS, while three stores layer masks unsigned** (`(1 << n | 0) >>> 0`). A `mask === 1 << 31` test never matches, so use layer ≤ 30 for "hidden" layers.
- **De-interleaving a normalised attribute through `getComponent` returns −1..1 floats.** Written into an Int16Array they truncate to 0, and the batched mesh collapses to a point (invisible pot, bowls, wok). → *Copy the raw stored values (`data.array[i * stride + offset + c]`).*
- **The assets' atlas materials carry `extras.lean` → `material.userData.lean`.** Using the same key as an "already converted" marker silently skipped every atlas material. → *Use a private key (`leanConv`).*
- **Transparent + DoubleSide makes three draw in two passes (back, then front)** with a second, flipSided program per material. → *Set `forceSinglePass` on transparent double-sided materials (lean: −5 programs).*
- **An unlit baked room can't receive shadow maps.** In lean, shadow maps cost passes and programs and showed nowhere but on props. → *Use blob shadows under the rats: one InstancedMesh.*
- **Count programs by their cache key:** `renderer.info.programs[i].cacheKey`. The two bitmasks near the end are three's parameter layers: batching, vertexColors, alphaTest, doubleSided, flipSided, opaque… Diffing them shows why two "identical" materials compile twice.

## Contact shadows on the worktop (2026-12-21)
`src/engine/contact.js`: one ortho render looking up from the counter plane (1536 px over 4.08 m, casters = meshes inside a 12 cm slab) gives the height of the lowest surface above the counter; two blurred falloffs multiply the `BAKED_counter` material. `blobShadows` now only serves supports that are not the worktop (boards, crate, stove). `?contact=0` turns it off. Weak tiers refresh it every 2nd frame.
The rat window rim had its fresnel sign flipped (`dot(n, -v)`): it was a full-strength blue fill on every visible facet and turned black coats bright blue. Fixed in `lighting.js`.

## Light and contact touches on the lean path (2026-12)

- **Window rim** (`lighting.js`, RIM_DEFAULTS): scaled by the coat's own colour. With a fixed 40% of plain light the black rats came out bright blue.
- **Cooker hood lamps** (`hood.js`): reuse the fridge spot, so the light count and the shaders stay the same. `?hood=0` turns them off.
- **Contact shade** (`contact.js`): leans away from the window (`SLANT`), so it reads as a shadow and not as a halo.
