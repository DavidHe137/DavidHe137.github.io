# Props track: agent notes (SPEC §22)

## Pipeline
- Blender 5.3 headless + numpy textures (`props_tex.py`, row 0 = v 0). Per-prop GLBs in `assets/build/props/`, merged by `props_pack.mjs` (gltf-transform: mergeDocuments → single buffer → dedup → WebP per size tier → meshopt "high").
- Placement is data: `content/scene/props.json`; `props_build.py` applies the manifest to every root it knows after building.

## Problem → Workaround → Where it applies
- **mergeDocuments leaves one buffer per source** → GLB write fails ("GLB must have 0–1 buffers") → move every accessor to buffer 0 and dispose the rest before writing. (props_pack.mjs)
- **Scene named like the root node**: `root.getObjectByName("props")` returns the glTF scene itself → find the first *descendant* named `props`; pack names the scene `props_scene`. (props.js)
- **GLTFLoader suffixes duplicate node names** (`socket_hand_L_1`, `state_whole_2`) → look sockets up from their prop node; state matching uses `^state_<name>(_\d+)?$`.
- **Blender `img()` reusing an image name** silently dropped the first material's texture → never delete images by name; let Blender suffix them.
- **Join keeps world positions**: parts created without a parent get offset when joined into a parented object → create all parts unparented, join, then parent. (rain jacket bug)
- **Shared mesh data + bake_transform** moves geometry twice (copied rivets floated above the pot) → `instance_copy(..., share=False)` before baking transforms.
- **Lathe profile direction sets the normal side**: a disc profile running centre → rim faces down; run rim → centre for upward surfaces (wok sauce).
- **Transmission objects can't see each other** (three.js renders transmission against the opaque pass only): ice inside water vanished → make the inner object opaque/alpha (ICE_cubes), keep only the outer liquid transmissive. Same for liquids inside glass bottles (opaque LIQUID_ inside GLASS_).
- **Point light under a vessel lights its interior** (no shadows): flame light distance 0.06 m so it only reaches the grate.
- **Lab stand-in geometry casts confusing shadows** (a straight shadow edge read as a "seam" by critics) → stand-ins don't cast.
- **meshopt skips TEXCOORD outside [0,1]** → shift by whole tiles where the span fits (repeat sampling is unchanged); wide metric UVs still stay float.

## Tuned values
- Steam: 56 sprites (high), life 4.2 s, rise 0.36 m, size 0.045→0.19 m, fade-in at age 0.08–0.3 so it starts above the liquid; forward-scatter pow 4 toward the key light.
- Gas flames: ring radius 0.038 (front-left small burner), tongue length 0.02 m, width 4.5 mm, flicker 0.82 ± 0.18.
- FOOD SSS: wrap 0.6, back-light pow 3, strength from material extras.
- Budget: lathe SEG_K 0.6, profile decimation 4 mm / 14°; texture tiers 2048 (pot copper, board top, wok) / 1024 / 512 small dressing; WebP q82, normals q90.

## Critic prompts that worked
- "Blind art-direction critic … score 1–10 'would these props pass in a frame from a feature-animation film', list concrete flaws + fixes, overall + ranked top 8, be harsh, under 900 words" with SPEC §1–4 and a note that walls/counter/window are placeholders. Round 1 (old dish): 3/10 and 4/10. Biggest flags: contact/floating, procedural wood aliasing, plastic food, steam source ambiguity.

## Food look, rounds 3-6 (SPEC §23)
- **AgX eats bright warm albedo.** Even a flat #f2a800 rendered as tan (208,160,99), and the engine's punchy AgX (src/engine/post.js) only helps a little. Two fixes, both needed:
  - Push yolk albedo toward lemon (#f4ca00..#ffe240), because AgX shifts the hue toward orange.
  - Use the FOOD_ shader saturation lift in props.js (extras.food_sat, default 1.35).
  Bright yellows are very sensitive: #f2c000 already reads tan again.
- **The lab now defaults to the engine's AgX look** (`?tm=agx` gives three's stock AgX). Judge colour there, not in Blender.
- **Wok contents are one mound** (`STATES` table in build_wok): pieces stack on hm(r), and a glossy sauce dome (glaze) rises through them so the egg reads coated. `drape()` conforms every piece to the curved wok floor, which fixed curds clipping through the steel.
- **Shapes that failed with critics:**
  - uv-sphere lumps: "rocky, dough"
  - folded sheets: "tortilla chips"
  - pointed ellipsoid wedges: "chillies / jelly beans"
- **What works: metaballs** (`meta_blob`, built at 100x because metaballs misbehave at mm scale). They give soft unions of flattened ellipsoids, with UV v = height fraction so v-ramps brown the bottom (egg) or split skin/pulp (tomato). Keep the egg flat (z 0.42-0.52 of r) and the tomato matte (rough 0.45), or they read as nuggets or jelly beans.

## Sloppiness pass (SPEC §23a)
- **Matrix gotcha:** read `root.matrix_world` only after `bpy.context.view_layer.update()`. The old auto_collider inverted a stale identity matrix, so every auto col box landed in world coordinates, about 0.9 m low.
- **Range geometry (env f1b6170):** drip deck at y 0.920, grate bars at 0.955, plus diagonal fingers toward the burners and burner caps at about 0.945. Stands and pots rest on the bars.
  - The counter is at 0.920, its flat top ends at z ≈ −0.015 (bullnose), and the right counter ends at x ≈ 2.02.
  - Use `node tools/blender/props_check.mjs --probe "x,z;x,z"` (`--ytop` to look under shelves) to read support heights before placing anything.
- **props_check.mjs:**
  - Use contact cells (1 cm cells within 3 mm of the prop's bottom) for REST, not footprint AABBs, because rotated props and props with handles give false hits.
  - Use the shared-surface cell test for OVERLAP; AABBs false-positive on handles and round props.
  - Compare COL in the root's local frame.
- **Tool rests** need full poses (yaw + pitch/roll), or tools point +z off the counter edge. Compute pitch from the meshes as the lowest centre of mass over the lowest support. The knife lies on its side.
- **Budget levers, in order of value:**
  1. texture tiers 1024/512/256, ORM at half size, normals at q74
  2. weld before meshopt, 12-bit positions
  3. SEG_K 0.38
  4. the DECIMATE table in props_build: collapse dense dressing to 0.5–0.75; meshes with shape keys are skipped; instanced data is copied first

## Wrap-up state (SPEC §23c)
- **Wok food (props_wokfood.py) is v7 + r8 tweaks.** Last blind critic (readability at distance): close-up 7, medium final 5, saucy 6, scramble 4. Tomato reads well. The egg is the weak link: critics read it as dumplings or ginger, and it looks peach or butter under the warm grade.
- **Egg yellow is capped by AgX.** An unlit swatch can't get the blue channel below about 90 on screen at useful brightness. The engine grade unit is A/B testing a yellow/orange vibrance. The FOOD_ patch in props.js has `food_sat` and `food_gain` hooks; gain is neutral now because a red/blue pull reads green in shadow.
- **Egg shape language tried:**

  | Shape | Critic read |
  |---|---|
  | uv blobs | rocky dough |
  | thin folded sheets | chips |
  | metaballs | gnocchi |
  | crumpled sheets (v7) | dumplings / wonton |
  | thick (r7) | potato |

  Untried next step: many small torn curds (1–2 cm) in a loose heap, with ragged silhouettes, instead of a few large pieces.
- **Default camera:** the wok is at the frame edge, so the food only reads in close and medium views. The framing is engine's call.
- **Draw calls:** props.js merges at load; lab low = 75 props meshes.
  - Engine reported about 50 textured static meshes on low. Check whether that count includes shadow-pass calls and whether engine has pulled ≥03a749d.
  - The next real lever is an atlas + join of static dressing by material in the generator. Not done (§23c: only if cheap).

## Tableware and wok food in code (2026-12-21)
- `src/world/dishes.js`: serving bowls (empty/noodles/served/garnished/half/eaten), prep dishes, egg plate, dry noodles, pastry brush and `wokFood(state)`. One vertex-coloured material. Same envelopes as the old stand-ins, so grips, nesting and the collision grid did not move. Colours are per face (`tint`), or a 60-segment lathe blurs painted bands.
- The atlas wok food rendered as black egg in the lean path and the cut tomatoes stayed in the wok as sliced loaves: `props.js` swaps in `wokFood`, and tomato_1..3 go `gone` when the sauce appears.
- Two sequences with the golden ratio (angle and "is it tomato") correlate: all the tomato landed on one side. Use another irrational for the second.
- `standLabel` in `dishes.js` prints the matchbox and the tea tin (stands the rats stand on). `skimmerBasket`, `eggHeap` and `servingPlate` replace placeholder parts. Build a replacement in the parent's frame: copying a quantized mesh's scale made them a few millimetres big.
- `mergeStatic` keeps vertex colours when the material uses them. It used to bake them to flat white.
- Lean blob shadows skip flat plates (< 12 mm high): the disc is drawn 8 mm up and lay on the plate like a stain.

## Corrections at load time (2026-12)

- `MOVED` in `props.js`: offsets on the authored places (dish rack off the soup pot, scallion board, oil bottle out of the pot's way).
- `dishes.js` replaces meshes that were simplified too far with turned ones in the same envelope: serving plate, egg bowl, compost bowl and its scraps (morph `level`), wok food, skimmer basket.
