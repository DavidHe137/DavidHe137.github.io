# Character contract (rat v2.5, SPEC §20b, low-poly look): v0.5 (skeleton frozen)

Owner: character track (`claude/kitchen-character`). Consumers: animation, dance, director, engine, props.

## Files
- `assets/models/rat.glb`: base mesh, rig, morphs and materials. No animation. The root node is `rat`, an armature object.
  - Meshes: `body` (skinned, used by the shell-fur and matte looks), `body_lowpoly` (faceted look; hidden by `createRat` unless `look:"lowpoly"`), `eye.L/R` (black beads), `ear.L/R`, `nose`, `whiskers.L/R`, `mouth`.
- `assets/textures/rat/*`: fur and coat masks.
- `src/characters/rat.js`: `createRat(id, {look, coat, chub, head, size, quality})` and the `install(root, ctx)` hook (§11). `src/characters/fur.js` holds the shaders.

## Units, axes and rest pose
- Metres. glTF +Y is up and the rat faces **+Z**. The rat's left is +X.
- **Rest pose: standing on all fours**, with paws and feet on y = 0. The variant size is `rat.object.scale` (about 0.82–1.06). **Never scale `root`.**

## Measurements (rest pose, size 1.0)
Machine-readable copy: `docs/contracts/character.json` (same version; read it instead of copying numbers).

| what | value |
|---|---|
| back height on all fours (top of the rump) | 0.075 m |
| shoulder joint (`upper_arm.L`) height | 0.0315 m, at z = 0.032, x = ±0.0168 (v0.5: out and forward of the chest) |
| hip joint height | 0.040 m |
| eye height | 0.056 m |
| ear top height | ~0.089 m |
| body length, nose tip to rump (no tail) | ~0.150 m (nose tip z ≈ +0.084, rump z ≈ −0.066) |
| tail length (along the curve) | 0.138 m: about body length, a gentle S-curve with the tip lifted |
| reared (`POSES.rear` in rat.js: hips pitched up 62°): top of head/ears | 0.136 m (hip joint stays at 0.040) |
| reared eye height | 0.124 m |
| reared paws, `POSES.rear` (hold) | `prop.L/R` at (±0.011, 0.094, 0.015): in front of the chest, 0.022 m apart, a prop fits between them |
| reared paws, `POSES.rear_mouth` | `prop.L/R` at (±0.001, 0.123, 0.025): paws meet at the mouth (nose at y 0.116, z 0.023) |
| reared paws, `POSES.rear_reach` | `prop.L/R` at (0, 0.090, 0.044): paws meet on the midline 0.037 m in front of the shoulder joint, about one body-width (chest is 0.034 m wide) |
| reared arm reach, shoulder joint to grip point | ~0.041 m: upper arm 0.018 + forearm 0.018 + paw to grip 0.005 (v0.4 was ~0.031 m to the wrist) |
| reared nose tip | y ≈ 0.116, z ≈ +0.023 (head pitched 24–26°) |

## Skeleton (§9 names, 1 joint = 1 node)
Joint head positions are given in glTF coordinates (x, y, z):
- `root` (0,0,0). It is non-deform; the director moves it.
- `hips` (0, 0.040, −0.030) → `spine_01` (0, 0.044, −0.012) → `spine_02` (0, 0.046, 0.006) → `chest` (0, 0.046, 0.022) → `neck` (0, 0.047, 0.036) → `head` (0, 0.050, 0.046). **The spine chain points forward (+Z)**; the head bone runs along the skull to the snout.
- Children of `head`:
  - `jaw` (0, 0.0395, 0.060), with the jaw tip at z 0.074
  - `nose` (0, 0.0462, 0.0698); this is the nose-twitch bone. The nose tip sits at z = 0.0808; the muzzle was shortened in v2.4
  - `eye.L/R` (±0.0128, 0.056, 0.0655)
  - `ear_01.L/R` (±0.0148, 0.0668, 0.045) → `ear_02.L/R`; these are the ear bones, so animate them for expression. In v2.1 the ears sit further back and higher
  - `whiskers.L/R`
  - `lid_upper.*`, `lid_lower.*` and `brow.*` are **non-deform aliases kept for one milestone**. There are no lids or brows in v2.
- **Front legs:** `chest` → `shoulder.L` (0.006, 0.040, 0.024) → `upper_arm.L` (0.0168, 0.0315, 0.032) → `forearm.L` (0.019, 0.016, 0.0225) → `hand.L` (0.0172, 0.0055, 0.0365), paw tip at z 0.0465. Here `hand.L` is the paw.
  - `finger_1..4_01.L` → `finger_1..4_02.L` are the 4 small toes of the paw.
  - `prop.L` is the non-deform grip point in the paw, at (0.0172, 0.0026, 0.041). When reared, both paws hold one prop together.
  - `.R` mirrors all of these in X.
- **Hind legs:** `hips` → `thigh.L` (0.016, 0.033, −0.030) → `shin.L` (0.0205, 0.020, −0.017) → `foot.L` (heel, 0.0195, 0.006, −0.040) → `toe.L` (0.0195, 0.003, −0.022). The foot is plantigrade and 28 mm long, claws included (it was 39: too long to look at). `fitFeet` (`idle_clips.js`) lowers the hips by up to 6 mm where a clip would otherwise pull the leg straight.
- **Tail:** `hips` → `tail_01` … `tail_14`. The base sits at (0, 0.040, −0.062); the tail curves down to the floor and runs back along it with an S-curve.
- **IK targets** are non-deform children of `root`, placed at the rest contacts:
  - `ik_hand.L/R` at (±0.0172, 0.0005, 0.0365)
  - `ik_foot.L/R` at (±0.0195, 0.0005, −0.040)
- Bone rolls: limb bones keep their local Z close to world up or forward, as in v1. Rotate them in local space.
- three.js drops the `.` from names (`upper_arm.L` becomes `upper_armL`). Use `getBone(skeleton, "upper_arm.L")` from `rat.js`.

## Morph targets
- Expression keys:
  - `blink_L`, `blink_R`: the bead eye squashes vertically
  - `nose_twitch`, `sniff`
  - `mouth_open`: small
  - Expression otherwise comes from posture: the ears, tail, head tilt and whiskers.
- Body-shape keys `var_chubby`, `var_slim` and `var_bighead` are baked per rat at load time by `createRat`. They are **not** for animation.

## Looks and coats
- **The default and chosen look is `"lowpoly"`** (mesh `body_lowpoly`, about 680 facets, ~8k triangles for the whole rat). The other two looks are switches only.
- `look`: `"fur"` (short shell fur), `"matte"` (soft matte with rim fuzz) or `"lowpoly"` (faceted). The user is picking one.
- `coat` is one of `COATS` in `rat.js`: hooded, berkshire, grey, agouti, cream, black, silver or patched.
- Every parameter you don't specify is seeded from the rat's id.

## Draw calls and LOD (low-poly look)
- **One mesh, one material per rat.** The low-poly rat is a single `SkinnedMesh` named `rat_lowpoly`. It merges body, ears, eyes, nose, mouth interior and whiskers at load time, and a per-vertex `part` attribute shades each part. That is 1 draw call per rat, plus 1 in each shadow pass. All rats share one shader program: per-rat coat values are uniforms (`rat.coat` lists them). Measured on 10 rats, main and shadow passes together: 161 → 21 draw calls, and 21 → 9 programs.
- **LOD** is a draw range on the same mesh, so switching costs nothing.

  | `rat.setLOD()` | what is drawn | triangles |
  |---|---|---|
  | 0 / `"hero"` | everything | ~5.1k |
  | 1 / `"mid"` | no mouth interior | ~2.7k |
  | 2 / `"far"` | no mouth interior, no whiskers | ~1.9k, still faceted |

  `createRat(id, {lod})` sets the starting level.
- Morphs (`blink_L/R`, `nose_twitch`, `sniff`, `mouth_open`) live on that one mesh. Use `rat.morphs.set()` as before.
- Whiskers cast no shadow (custom depth material).
- `createRat(id, {merge:false})` keeps the old separate meshes as a fallback.
- Not done: GPU instancing. three.js `InstancedMesh` cannot skin, so instanced background rats would need baked vertex-animation textures. All the coat inputs are already uniforms, so they can become per-instance attributes then.

## Changelog
- v0.5.4 (shading only, bones unchanged): coat markings evaluated per pixel (clean edges); the smooth-normal axis bug is fixed.
- v0.5.3 (mesh and shading only, bones unchanged): the ear MESH sits 5 mm forward and 2 mm up of `ear_01` so the ears frame the skull from the high gameplay camera (the bone did not move; ear rotations pivot ~5 mm behind the ear root, fine for twitches). Stronger eye ring on dark coats, browns spread apart, new coat `patched_grey`.
- v0.5.2 (mesh and shading only, bones unchanged): 1.4x eye beads, thicker tail, ears tilted out and back (0.92x, 9 sides), pale coats spread apart in value, seeded heads a little bigger.
- v0.5.1 (rendering only, bones unchanged): the low-poly rat is one merged mesh and one material, with `rat.setLOD()`. See "Draw calls and LOD".
- **v0.5 (arm reach; skeleton now frozen):** the front legs were too short and the shoulder was buried in the chest, so reared paws could only reach about 0.031 m. Changes:
  - the shoulder joint (`upper_arm.L`) moved out and forward to (0.0168, 0.0315, 0.032), clear of the chest;
  - the upper arm is ~0.018 m and the forearm ~0.018 m (both longer); the paw rests ~6 mm further forward;
  - `shoulder.L`, `forearm.L`, `hand.L`, the finger bones, `prop.L` and `ik_hand.L` moved to match (values above);
  - the upper chest and neck are slimmer so the arms can cross in front of it.
  Every other bone, all morph names and all pose names are unchanged. New reference poses `rear_mouth` and `rear_reach` join `rear`. Reach test: `docs/shots/character/v05_reach_test.jpg`. Retarget any baked arm clips; the leg, spine, head and tail clips carry over. No more bone changes after this one.
- v0.4 (v2.4 sculpt): shorter, rounder head; the nose, jaw tip and whisker bones moved back about 4 mm; a domed back with a lower belly. The skeleton is otherwise unchanged.
- v0.3 (v2.1 sculpt): body ~17% slimmer and slightly longer, muzzle shorter and blunter, ears moved back and up (ear_01 moved), shorter S-curve tail (tail bones moved), nose smaller. Hips, spine, legs, paws, prop bones and IK targets are **unchanged**. The low-poly look is the default.
