# Character contract (rat v2, SPEC §20b): v0.1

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
| what | value |
|---|---|
| back height on all fours (top of the rump) | 0.078 m |
| shoulder joint height | 0.033 m |
| hip joint height | 0.040 m |
| eye height | 0.056 m |
| ear top height | ~0.089 m |
| body length, nose tip to rump (no tail) | 0.162 m (nose z = +0.093, rump z = −0.068) |
| tail length (along the curve) | ~0.17 m |
| reared height (the `rear` test pose: hips pitched up 62°), head top / ear top | ~0.15 / 0.17 m |
| reared front-paw (prop bone) height | ~0.085 m, held about 0.03 m in front of the chest. Approximate; to be refined in v0.2 |

## Skeleton (§9 names, 1 joint = 1 node)
Joint head positions are given in glTF coordinates (x, y, z):
- `root` (0,0,0). It is non-deform; the director moves it.
- `hips` (0, 0.040, −0.030) → `spine_01` (0, 0.044, −0.012) → `spine_02` (0, 0.046, 0.006) → `chest` (0, 0.046, 0.022) → `neck` (0, 0.047, 0.036) → `head` (0, 0.050, 0.046). **The spine chain points forward (+Z)**; the head bone runs along the skull to the snout.
- Children of `head`:
  - `jaw` (0, 0.0395, 0.060)
  - `nose` (0, 0.0455, 0.078); this is the nose-twitch bone
  - `eye.L/R` (±0.0128, 0.056, 0.0655)
  - `ear_01.L/R` (±0.014, 0.0655, 0.050) → `ear_02.L/R`; these are the ear bones, so animate them for expression
  - `whiskers.L/R`
  - `lid_upper.*`, `lid_lower.*` and `brow.*` are **non-deform aliases kept for one milestone**. There are no lids or brows in v2.
- **Front legs:** `chest` → `shoulder.L` (0.006, 0.040, 0.022) → `upper_arm.L` (0.015, 0.033, 0.028) → `forearm.L` (0.017, 0.0175, 0.0215) → `hand.L` (0.016, 0.0065, 0.030). Here `hand.L` is the paw.
  - `finger_1..4_01.L` → `finger_1..4_02.L` are the 4 small toes of the paw.
  - `prop.L` is the non-deform grip point in the paw, at (0.016, 0.0028, 0.0345). When reared, both paws hold one prop together.
  - `.R` mirrors all of these in X.
- **Hind legs:** `hips` → `thigh.L` (0.016, 0.033, −0.030) → `shin.L` (0.0205, 0.020, −0.017) → `foot.L` (heel, 0.0195, 0.006, −0.040) → `toe.L` (0.0195, 0.003, −0.015). The foot is plantigrade.
- **Tail:** `hips` → `tail_01` … `tail_14`. The base sits at (0, 0.040, −0.058); the tail curves down to the floor and runs back along it.
- **IK targets** are non-deform children of `root`, placed at the rest contacts:
  - `ik_hand.L/R` at (±0.016, 0.0005, 0.030)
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
- `look`: `"fur"` (short shell fur), `"matte"` (soft matte with rim fuzz) or `"lowpoly"` (faceted). The user is picking one.
- `coat` is one of `COATS` in `rat.js`: hooded, berkshire, grey, agouti, cream, black, silver or patched.
- Every parameter you don't specify is seeded from the rat's id.
