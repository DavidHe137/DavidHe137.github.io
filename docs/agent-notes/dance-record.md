# Dance track, record unit: roadblocks and workarounds

Format: **Problem → Workaround → Where it applies.**

- **Blender's glTF exporter writes `Sheen Tint` straight into `KHR_materials_sheen.sheenColorFactor` and ignores `Sheen Weight`.** A weight of 0.2 with a white tint exports as full-white sheen, so leather and cloth turn cream in three.js. → Set Weight = 1 and pre-multiply the tint by the intended weight (`music_lib_tex.pbr`). → Any Blender-authored material that uses sheen.
- **An EXACT boolean against a primitive made with `bpy.ops.mesh.primitive_*_add(location=…)` comes out empty when the target mesh is parented under an offset root.** The primitive's location is in world space, while the target's verts sit under the root (the prop is exported already in world placement). → Parent the cutter to the same parent before applying (`cutter.parent = parent`). → Every builder that exports in world placement and uses booleans.
- **`tools/optimize.mjs` lives on the engine branch, not on the dance branches.** → `git show origin/claude/kitchen-engine:tools/optimize.mjs > tools/optimize.mjs` and add it to `.git/info/exclude` (read-only use; don't commit it from a unit branch). → All dance units.
- **Blender's bundled Python has no Pillow, so it can't rasterise text for labels or deck printing.** → Draw flat artwork with the system `python3` + PIL in `tools/blender/music_lib_art.py`. The builder calls it as a subprocess and loads the PNGs. → Any Blender builder that needs typography in a texture.
- **The window sill is only 0.20 m deep (z −0.63 … −0.83, top y = 1.00).** The window's bottom rail face sits at z = −0.83 up to y = 1.055, the glass at z = −0.867, and the mullions at x ≈ −0.88 and −0.36 protrude to z = −0.795. A lid hinged up behind has to clear the glass. → The case is 0.20 deep at z −0.81 … −0.61 (2 cm front overhang, feet on the sill), and the lid opens to 92° with its hinge axis 2.5 mm proud. Found by ray-casting `kitchen.glb` in Blender. → Anything placed on the sill.
- **Mesh-per-part export cost about 206 draw calls for one prop.** → `merge_by_material()` re-parents meshes to their nearest empty, keeping world transforms, then joins by (empty, material). That brings it down to about 31 primitives. Animated sub-assemblies stay separate because they hang off their own empties. → Any multi-part hero prop.

## Learnings (SPEC §22), milestone r2

**Techniques that worked**
- **Unique (non-tiling) wall textures via lofts.** Loft every rounded-rect wall from a 2D profile with u = perimeter metres and v = profile metres. Then edge wear, corner rub, stitch rows and grime can be computed in numpy from known u/v positions (edges = fillet midpoints, corners = arc midpoints). No baking needed, and stitches sit exactly on the edge.
- **Corner caps** = an outset shell loft of the corner (profile offset 0.9 mm) → `orient_outward` → solidify 0.8 mm → EXACT boolean INTERSECT with a sphere at the corner point. That gives a cap that wraps the fillet perfectly. Keep the flat extent small (7.5 mm inset): a large flat patch on the lid top read as a dull blotch.
- **Tonearm angles are solved, not hand-tuned.** Bisect the yaw where |pivot + L·dir(yaw) − spindle| = r for the lead-in (84.1 mm) and run-out (54 mm) radii. The headshell offset comes from the groove tangent at mid-radius (24° for L = 135 mm, pivot 165/58 mm from the spindle). A top-down state shot proves it to critics who misread perspective.
- **Deterministic state machine.** Each `setState(s, t)` snapshots the current pose (yaw, lift, platter angle, angular velocity) and every state is closed-form in τ = t − t0. Platter angle = w1·τ + (w0 − w1)·k·(1 − e^(−τ/k)), which gives spin-up and coast-down for free with no integration. Any `?t=` shot is exact.
- **Anisotropic vinyl at runtime.** Upgrade `VINYL_*` to MeshPhysicalMaterial with `anisotropy` 0.75 and a generated tangential `anisotropyMap` (RG = direction (−v, u) in UV space, B = strength in the groove band). The radial "record shine" streak appears. `specularIntensity`/`envMapIntensity` at 0.55 keep the warm probe from turning it bronze.
- **Story details critics responded to:** a shop price sticker, a red 45 spider adapter, a stitched and edge-painted leather handle with riveted keepers, and a printed deck plate with knob scales.

**Tuned values (and why)**
- Case 320 × 200 × 88 mm, lid 34 mm, open −92°, hinge axis 2.5 mm proud. The sill is 0.20 m deep and the lid must clear the glass at z −0.867.
- `LIFT` −0.10 rad (13 mm at the stylus): −0.065 was invisible at 0.45 s. The skip hop is 0.36·LIFT (≈ 5 mm) with a pop / gravity fall / rebound every 0.8 s.
- Platter r 83.5 mm so the polished rim shows under the 87.3 mm record. The rubber mat is mostly hidden, so it gets 48 segments and 12 ribs.
- Groove pitch drawn at 0.45 mm on a 1024² normal map (the real pitch is 0.1 mm, which aliases into mush).
- Tolex grain cell 1.3 mm at 2048 px/m (it reads as grain at 1 m; at 30 cm it reads as mottle, a budget compromise).

**Gotchas**
- The kitchen probe `kitchen_probe.hdr` is extremely warm (mean RGB 0.38 / 0.13 / 0.05). Every metal and the vinyl read as copper or brown under it, and critic round 1 hammered this. → The lab uses a neutral RoomEnvironment (envi 0.22); context shots use the probe. Engine/environment may want a less saturated probe.
- Blender sheen export (see above). The handle keepers rendered white because the box UVs (metres, ~0.01 range) sampled the stitch/edge region of the strap's unique texture. → `uv_transform` them into the plain middle region.
- `optimize.mjs --simplify 0.5` (meshopt, error 0.0005 of each mesh's extent ≈ 0.1 mm here) halves the triangles (67.6k → 36.9k) with no visible change: lathes and lofts have lots of coplanar rings.
- `kitchen.glb` (env c69bbe0) exports no KHR_lights_punctual and has `socket_window_sill` at (−0.3, 1.0, −0.75). The runtime snaps the player's y to that socket when it's present (§21) and warns otherwise.

**Perf** (r2): 36.9k tris, 32 primitives / 18 materials, 1.44 MB glb (textures ≈ 1 MB, 1K except the label and tolex strips at 2048 wide). The lab page draws 69 calls including the shadow pass.

**Critic prompts that gave useful feedback.** Give two personas (an art-department critic and a look-dev supervisor), only the shots plus the spec excerpt, a forced score, a ranked defect list with locations and fixes, and a §2 violation list. Both independently found the warm-probe copper problem and the missing hardware (hinge, stay, feet), which made those notes high-confidence.

## Learnings, milestones r3–r6

- **The tiled-detail trick: unique maps on UV0 plus a tiled normal via `KHR_texture_transform`.** Put a Mapping node (POINT, scale) between a UV Map node and only the normal-map Image Texture. Blender exports it as `KHR_texture_transform` on `normalTexture`, and both gltf-transform and three.js honour it. Base colour and ORM stay unique (wear, stitches, fades, stains), while the 0.8 mm tolex grain and the grille weave tile at full resolution. This single change took the tolex from "smooth painted plastic" to reading as leatherette in close-ups. Used for the tolex walls (tile 30 mm) and the grille (14 mm weave, with an untiled base for the sun fade and a soft tide mark).
- **Critics and perspective.** A front-right camera put the spindle→lead-in vector almost along the view ray, so three critics in a row said "needle sits on the label". The geometry was right: measured r = 83.7 mm via sockets in Playwright. → Shoot the hero from the front, the states from front-left, and add a top view. Always measure before re-modelling.
- **Arm swing.** The rest yaw first sat at +0.06, a 46° swing, which critics flagged; it's now −0.25 (29°). Parking uses `easeInOut` with no overshoot, since the fork would stop it, while the cue swing keeps a back-out ease of 0.9. The swing starts only once the lift completes (0.36·dur), because the lifted tube clears the rest prongs by just a few mm; prong tops sit at Z_ARM + 2.5 mm.
- **Vinyl.** Square-wave groove normals alias into "crumpled foil" spikes. → Use low-amplitude cosine grooves (12 µm), silent bands at r = 74.5 / 65.5 / 59.5 mm, roughness 0.28–0.34 in the band and 0.14 on lands, and runtime anisotropy 0.3 (0.75 read as a CD).
- **Warm probe vs chrome:** see r2. The chrome base is #e4e6e9 with roughness 0.12 + 0.2 breakup, so it reads as chrome in neutral light and simply warm in the kitchen.
- **Wear tone.** The pink wear (#9a5c48 on oxblood) read as "dirty texture". Dark brown (#4a2018) read as "factory new". What landed: desaturated #5a3a30–#7a5e50 rub, fabric backing #8c7c68 only at the corners, and hand-oil darkening where hands hold the handle and latches.
- **Simplify trade-off.** `--simplify 0.5` made the tonearm turret and pivot rings look lumpy in close-up reflections. 0.65 keeps them smooth: 48k tris, 1.31 MB.
- **Critic score plateau.** Six rounds of two fresh blind critics went 6 → 6 → 7 → 7 → 7 → (r6 pending). Later rounds repeat generic asks ("more wear", "grille is flat") even after fixes, and some contradict each other (wear too pink vs too clean). Only consensus notes, or notes backed by a concrete defect, were worth acting on.

## Final (r8): numbers and state

- **Asset:** 48.8k tris, 35 primitives / 18 materials, 1.31 MB. Textures are 1K, except the label and tolex strips (2048 wide). `--simplify 0.65`.
- **Cycles AO bake:** `bake_ao()` bakes into the ORM R channel of the deck plate (1024×580, AO distance 12 mm) and the tolex walls (2032 wide, 20 mm). It needs a world (it creates `bake_world`) and hides the moving arm, cue lever, collider and contact decal from render during the bake. About 25 s on CPU at 48 samples. `--no-ao` skips it for fast iterations. three.js applies it as `aoMap`, which only darkens indirect light: subtle but grounding.
- **Measured motion:** at the hop peak (t = 2.69 with skipping@0) the stylus rises 7.0 mm. Cue lift is 11 mm. Lead-in r = 83.7 mm (socket), skipping position r = 79.8 mm.
- **Critic trajectory (2 fresh blind critics per round, shots + spec excerpt only):** r1 6/6 → r2 6/7 → r3 7/7 → r4 7/7 → r5 7/7 → r6 7/7 → r7 7/7 → r8 7/7. It did not reach 8. From r5 on, the notes mostly re-asked for things already present (lid corner caps, badge, bezel, 78 rpm, fork pad) or contradicted each other (wear too pink vs too clean, grille too regular vs too flat). The remaining consensus is "surface realism / brass and tolex patina at close range", which is limited by budget (1K textures, no per-piece AO on brass).
- **If someone continues:** (1) bake per-piece AO for the brass hardware into a small atlas (needs unique UVs per cap and latch); (2) model a ceramic flip-cartridge with a turnover knob for period accuracy (critic D); (3) judge again in the real engine with its post chain (bloom on the pilot lamp, TAA, grade). The lab has no post, which flattens everything.
