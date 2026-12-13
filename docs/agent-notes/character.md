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
