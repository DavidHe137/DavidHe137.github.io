# Character track: agent notes

## Roadblocks → workarounds
- **QuadriFlow fails on small (metre-scale) meshes.** Its manifold check rejects any edge shorter than 1e-4. Workaround: scale the mesh ×100, voxel remesh, `remove_doubles(0.0003)`, run QuadriFlow, scale back. Never use `use_mesh_symmetry`, because it bisects and then fails the same check. Applies to `rat_build.build_body`.
- **QuadriFlow mangles thin tubes** such as the tail tip, because its edge length is uniform. Workaround: remesh the body with only a stub tail, bisect at the root, and bridge on a parametric ring tube.
- **Bone-heat weights need ×100 scale** too, for the same absolute-epsilon reason. Compute them on scaled temporary copies and copy the groups back.
- **The glTF exporter only exports custom attributes whose names start with `_`.** three lowercases them (`_FLOW` becomes `_flow`), and `rat.js` strips the underscore.
- **Data in PNG alpha is destroyed** when browsers premultiply on canvas readback. Keep data textures RGB only.
- **meshopt `gltf-transform meshopt` quantizes positions and morphs into normalized ints.** Baking morphs from the raw `.array` then produces garbage (streaks). It also breaks metric bind-space fur. Pack with the custom transform in `rat_build.py` instead (quantize only NORMAL, TEXCOORD, JOINTS and WEIGHTS, then meshopt), and decode with `getComponent` before doing maths.
- **`gltf-transform prune()` drops UVs from materials that have no textures.** Use `prune({keepAttributes:true})`.
- **`material.defines = {...}` wipes MeshPhysicalMaterial's `STANDARD`/`PHYSICAL` defines.** The material then silently renders nothing. Always spread the existing defines.
- **The iq ellipsoid SDF approximation is not a bound.** Culling primitives per block with tight margins creates step seams. Cull with `bound*1.25 + k + 1 cm`.
- **Unrolled light loops** (`#pragma unroll_loop_start`) paste the loop body inline, so wrap it in an extra `{ }` to avoid redeclaration errors.
- **GLTFLoader sanitizes node names** (it drops `.`), so look up bones through `PropertyBinding.sanitizeNodeName`.

## Techniques that worked
- **The fur strand and clump pattern lives in 3D bind space** (jittered points in a slab around the surface), not in UV space, so there are no UV seams. Clumps are elongated along the bind-space comb direction so they read as tufts rather than round scales.
- **Comb direction is a per-vertex bind-space attribute** (`flow`), skinned like the normal. A tangent-space flow map flipped across UV islands and left parting lines.
- **Fur needs temporal AA.** The preview uses `accum=N` (Halton-jittered accumulation) as a stand-in for converged TAA.
- **An art-directed catchlight in the eye or bead shader** (a view-space reflection lobe) keeps the eyes alive under any lighting.

## Critic prompts that worked
- Give the critic only the screenshots plus SPEC §1–4. Ask for a 1–10 score on "would pass as a frame from a feature-animation film" and the 8 most important concrete flaws, each with a location and a fix. Both v1 critics converged on the same problems: eyes and lids, the mouth, a felt-like coat, and same-pose silhouettes.

## v2 / low-poly learnings (SPEC §20b)
- **Low-poly facets.** QuadriFlow at low face counts gives even quads but **drops thin limbs**, because its edge length is uniform; the forelegs vanished. Use adaptive COLLAPSE decimation of the skinned hi mesh instead (`build_lowpoly`). It keeps vertex groups, uv and point attributes, and it uses X symmetry.
- **Clean coat edges on facets.** Per-face colour gives stair-stepped "pixel" edges. Store smooth per-vertex masks on each split corner and threshold them per pixel (`smoothstep(0.5±0.04)`), which yields bold clean marking shapes across the facets.
- **Designed planes.** Per-facet value jitter reads as crumpled paper. Remove it, blend flat with smooth normals (uFlat 0.5), and posterize the direct diffuse to 5 tonal steps (a 55% mix). Neighbouring facets then merge into planes.
- **The bead eye reads as an iris** when a clearcoat picks up warm environment light. Use near-black, envMapIntensity 0.15, no clearcoat, and one view-space catchlight.
- **`update(dt, t)` signature trap.** The preview passed the camera as the second argument, so `uTime` became an object and every shell vertex went NaN, with no error printed. Type-check time arguments.
- **Debugging shaders that silently draw nothing:** swap in a `MeshBasicMaterial` (does geometry draw?), then add `FUR_DEBUG` levels: output the inputs, skip displacement. Include the defines in `customProgramCacheKey`, otherwise define toggles don't recompile.
- **Critic rounds on the §20b rubric** ("cute, simple, appealing, not uncanny"): v2 looks round, matte 6 / fur 5 / low-poly 4–5.5; low-poly v2.1 round 6/6/5. Recurring asks: bigger designed planes, clean marking shapes, poses that read (a visible prop in the paws, a nap seen from above with the face visible, a diagonal walk gait), and ears that match the facet style.

## v0.5 arm reach (skeleton freeze)
- **Roadblock:** reared paws could not leave the chest. The shoulder joint sat inside the chest ellipsoid and the arm was ~0.031 m long, so every reared arm angle buried the paw in the body.
- **Fix:** moved `upper_arm` out (x 0.0168) and forward (z 0.032), lengthened the forearm, and slimmed the upper chest and neck so the arms can cross in front of the body.
- **Learning:** finding the pose angles by hand was slow because the axes are rest-world axes applied in local frames, and the Y sign flips per side. An in-page grid search over (upper_arm X, upper_arm Y, forearm X) that scores `prop.L` against targets (midline, at the mouth, forward) found good hold, mouth and reach poses in one pass.

## One draw call per rat (v0.5.1)
- **Technique:** the parts are merged at runtime in `rat.js` (`mergeLowpoly`), not in Blender, so the glb and the other looks stay unchanged (§21). Every part already shared one bone order and had identity node transforms, so the merge is plain concatenation: remap nothing, union the morph names, zero-fill missing attributes.
- **Gotcha:** the ears and mouth bag needed `DoubleSide`. One shared material can't be double-sided only for some parts, so the merge duplicates those triangles with reversed winding and flipped normals (ears 144 → 288 triangles).
- **Gotcha:** the flat-shaded parts (ear, nose) use a derivative normal, `cross(dFdx(vViewPosition), dFdy(vViewPosition))`. It is computed unconditionally and blended by part mask, because derivatives inside divergent branches are undefined.
- **Gotcha:** merged whiskers scratch shadow lines across the muzzle. Fix: a custom depth material that discards `part 5`.
- **Gotcha:** LOD uses the index order body, eyes, nose, ears | whiskers | mouth, so a LOD is just `setDrawRange`.
- **Perf, 10 rats:** 161 → 21 draw calls (main + shadow), 21 → 9 programs.

## v2.8: custom attributes are exported in Blender axes
- **Problem:** the glTF exporter converts `position` and `normal` to glTF axes (x, z, −y) but writes custom `_*` attributes raw. The low-poly smooth normal `_sn` was used as if it were glTF, so the head softening blended toward wrong normals. That gave the "uneven, accidental" facets critics kept flagging.
- **Fix:** `rat.js` converts `sn` once at load: (x, y, z) → (x, z, −y).
- **Check:** the mean dot product with the real normals went from 0.35 to 0.87.
- **Applies to:** any custom vector attribute baked in Blender. `_flow` (fur look) is still in Blender axes, and the fur shader is tuned for that.

## Per-pixel coat masks
- The marking masks (back/hood/stripe/light) are now evaluated per pixel in the shader from bind-space position and the (fixed) smooth normal, using the same rules as `rat_build.coat_masks`. Edges are clean curves instead of stair-steps along the facets.
- Only skin and the eye ring still use the vertex masks.
- **Gotcha:** GLSL `smoothstep(a, b, x)` with a > b is undefined, so the port uses `ssr()`, a reversed-safe smoothstep.
- **Stretching legs were the mesh, not the animation.** `build_lowpoly` decimated body and legs as one surface, so single triangles ran from knee to elbow and from foot to shin and were pulled to 4x their length in a stride. `tools/rat_limbs.mjs` (needs `pip install bpy numpy`) rebuilds legs, paws and tail as closed shells that overlap at the joints, one bone each. Run it after `rat_diet.mjs`. A leg reads its coat colour at one point (`COAT_AT`), stored in `_COATA`.

- **Tail**: the verlet chain has a bending limit (`BEND` in rig.js) and hangs over drops under 16 cm. Without the limit a reared rat's tail folded back on itself by up to 180 degrees; without the drop rule the chef's tail wound into a coil on the crate.
