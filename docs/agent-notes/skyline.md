# Skyline lead: roadblocks and workarounds (Problem → Workaround → Where it applies)

- **Per-building hashes in shaders came out as horizontal-streak noise.** Interpolating a constant float id across a triangle isn't exact, and the hash amplifies the error. → Declare id attributes as `flat varying` and use `floor(id + 0.5)`. → Any shader that hashes ids from vertex attributes.
- **gltf-transform `meshopt` quantises POSITION and moves the dequantisation scale and offset onto the node transform.** A `new Mesh(gltfNode.geometry, mat)` without the node transform renders tiny and invisible at the origin. → Copy the node's position, quaternion and scale (or clone the node), and use `matrixWorld` for proxies. Custom `_*` attributes stay float. Direction vectors in custom attributes must not go through `modelMatrix` scale. → Any loaded and optimised glb whose geometry you reuse.
- **A mirrored reflection camera's `matrixWorld` gets overwritten by `renderer.render()`,** because parentless cameras re-derive `matrixWorld` from `.matrix`. → Set `.matrix` and `.matrixWorld` together, with `matrixAutoUpdate = false`. → Planar reflections, any manually posed camera.
- **Thin geometry (cables, rails) disappears or aliases at a distance.** → Turn LINES into screen-space ribbons in the vertex shader, at least 1 px wide, with alpha equal to coverage (floor about 0.2), and `side: DoubleSide`. → Cables, suspenders, antennas.
- **Distances up to about 8 km exceed the camera far plane and depth precision.** → In every vertex shader, remap positions along the view ray (direction-exact, so parallax stays correct), with 1/r-linear compression beyond R0 into 0.9·far. → All far-scene skyline shaders (`skyline_common.js` REMAP).
- **Without TAA, per-pixel random sampling in the water (interleaved gradient noise jitter) reads as speckle in SwiftShader shots.** → Use deterministic, evenly spaced taps with a Gaussian weight. → Any multi-tap blur in a shader judged from single frames.
- **Blender's glTF exporter in 5.3 has no `export_loose_points` or `export_loose_edges`.** → Use `use_mesh_vertices=True, use_mesh_edges=True`, plus `export_attributes=True` for `_*` attributes. A FLOAT_COLOR attribute also emits COLOR_0, so use FLOAT_VECTOR instead. → Points and lines layers.
- **`renderer.info.render.frame` increments on every `render()` call,** so it can't serve as a "once per frame" guard in multi-pass engines. → Gate on your own flag set in `update(t)`. → The water reflection pass.

## Headless capture timeouts (swiftshader)
With the full composed view, rain and post, Playwright `page.screenshot` timed out ("waiting for fonts") because the continuous `setAnimationLoop` keeps the software GPU saturated. Workaround: `skyline_preview.html?still=1&t=<sec>` stops the loop after the ready frame (frame 3), so the canvas holds its last image and screenshots return immediately.

## Integration: footprint schema drift (resolved)
When data moved footprints.json to the long v2 keys (height/ground_y/levels), gen_dumbo_common.py still read the v1 keys and threw KeyError 'h', and skyline_build.unit() silently dropped the whole near field (near~0). For several rounds the lead built with a local, uncommitted sed shim (b.get("h", b.get("height")) etc.); near fixed it in b5dd8c6. Lesson: loaders should accept both schema versions, and the composed build log line `near~N` is the canary. Check it on every rebuild.

## Final state (wrap-up, per user direction: the skyline is background)
- Final rubric (backdrop for a low-poly diorama): blind critic 7/10 overall (glass-focus 8, window 7, wide 7). The earlier photoreal
  rubric plateaued at 4–5 across c13–c19. Lesson: set the critic rubric from the product's art direction early, or critics chase photorealism forever.
- Perf: skyline.glb 9.5 → 5.68 MB. The cause was ~6 MB of unreferenced accessors left by the Blender glTF export, so `gltf-transform prune`
  now runs before meshopt in `--final`. Simplify did nothing (per-face attributes block merges), and rounding UV/_INFO floats saved only ~4% more.
- quality 'low': a 0.12-resolution mirror pass (without it the river reads as pale ice), no far rain field, no trains → 18 draw calls, about 700k tris.
- Preview: `still=1` for headless capture, `cam=glass` (focus on the drops, city as bokeh: the best-scoring framing), and `dropcoc=` passed to
  rain.js on city-focused cams (5 px window, 4 px wide).
- Open items for a future pass (from the final critic): foreground park trees are the highest-contrast element (thin them, haze them
  blue-grey); the bottom-left park lamp blooms hot where the diorama sits; One Manhattan Square at the right edge is geographically right
  but crowds the MB silhouette in the window cam; Lower Manhattan lacks a strong anchor silhouette at window distance.

## Integration bug: frosted window in the engine (rain.js plane frame)
Symptom: in the engine (m9) the whole pane was a grey-white haze with no drops, while skyline_preview (a zero-thickness plane) looked
fine. Cause: rain.js `bind()` took the glass normal from the first vertex normal. The engine's `kitchen_glass` is a 6 mm slab whose
vertex 0 sits on an edge face, so the derived U axis ran through the glass: `uPaneSize` = [0.006, 1.76] m. Drops became sub-pixel and
the side/corner condensation mask covered everything. Fix: the normal is now the bbox's thinnest axis when the mesh is clearly flat.
Diagnosis trick: read the live uniforms via `renderer.properties.get(material).uniforms` (onBeforeCompile shaders keep them there),
and hide the glass mesh to split rain from atmosphere.
