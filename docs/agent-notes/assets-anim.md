# Assets track, ANIM unit: rat clip + model diet (SPEC §25, page ≤ 5 MB transferred)

Scripts (all regenerate from the raw files; never hand-edit the glbs):
- `tools/anim_diet.mjs`: rat_anims.glb + rat_dances.glb. Run `node tools/anim_diet.mjs --keep tools/anim_keep.txt`.
- `tools/rat_diet.mjs`: rat.glb (lowpoly only) + rat_full.glb (everything). Run `node tools/rat_diet.mjs`.
- `tools/anim_verify.mjs`: old vs new in headless three through the real runtime path. Needs
  `(cd tools && npm i --no-save three@0.187.0)`. Run `node tools/anim_verify.mjs [--json out.json]`.
- `tools/anim_keep.txt`: the rat_anims clip keep-list (director + orchestrator, 2026-12-14).
- Raw inputs live in `assets/build/diet_src/` (gitignored). When missing, the scripts extract them from git @ `2f25861`
  (the last commit with the raw files). **After the animation / dance / character track rebuilds a raw glb, copy it to
  `assets/build/diet_src/` and re-run. Never feed a diet script its own output.**

## Sizes

"Transferred" = what GitHub Pages sends. It **gzips .glb** (checked with
`curl -sI -H 'Accept-Encoding: gzip' https://davidhe137.github.io/assets/models/rat_anims.glb`: `content-encoding: gzip`,
3 379 475 B for the 6.6 MB file). The glTF JSON part therefore costs little on the wire; the meshopt binary does not shrink
much further under gzip.

| file | before raw | before gzip -9 | after raw | after gzip -9 |
|---|---|---|---|---|
| rat_anims.glb (109 → 86 clips) | 6 607 444 | 3 360 239 | 1 449 304 | 441 982 |
| rat_dances.glb (28 clips, all kept) | 1 946 720 | 1 068 760 | 688 876 | 258 991 |
| rat.glb (lowpoly only) | 1 404 508 | 1 145 211 | 173 724 | 100 567 |
| **page total of these three** | 9 958 672 | **5 574 210** | 2 311 904 | **801 540** |
| rat_full.glb (NOT loaded by the page) | n/a | n/a | 1 404 508 | 1 145 211 |

With all 109 clips: anims 2 445 KB raw. The JSON per track is the size floor (accessor + sampler + channel, ~200 B
raw per track), so the clip count matters more than any encoder setting.

## Params (and why)

anim_diet.mjs defaults: `--rot 0.2` (deg, key-reduction tolerance), `--pos 1e-4` (m), `--drop 0.3` (deg: track at rest →
dropped, constant → 1 key), `--qbits 10` (meshopt QUATERNION filter bits). Measured end-to-end (verify): worst bone
0.30° at runtime vs the original data. qbits 16→12→10 saved 3.4→2.9→2.5 MB (all clips); 8 bits would be ~0.6°.
rat_diet.mjs: NORMAL 10 bit, TEXCOORD 12 bit, WEIGHTS 8 bit, JOINTS as is; POSITION and every morph delta stay float;
morphs sparse; `_SN`/`_COATA`/`_COATB` → normalized int16.

## Contract facts (for docs/contracts/assets.md, the lead's file)

- rat_anims.glb: same root `rat_anims`, same 76 nodes + skin, `anim_meta` (JSON string) with entries for the 86 kept clips
  only (every field kept; non-integers rounded to 5 dp). Now `EXT_meshopt_compression` (required): loaders need
  MeshoptDecoder (the engine's tryGLTF already sets it; rat.glb / rat_dances.glb were already meshopt).
- rat_dances.glb: all 28 clips, `dance_meta` + `dance_sources` intact (rounded to 5 dp).
- Tracks: the contract line "every clip keys every bone's rotation" is no longer literally true in the FILE. Tracks equal
  to the rest pose are gone, constant ones are 1 key. It is still true AFTER `rig.retargetClips` (see below), which is what
  every consumer uses. All multi-key tracks of a clip share one time accessor; track 0 is `hips.quaternion`.
- Dropped clips (23): carry_stumble carry_walk chop dip_partner ice_lead ice_partner ladle_partner ladle_pour_partner
  lookout noodle_stir_partner portion_partner push read_point rope_haul rope_haul_b rope_lower rope_lower_b scoop_partner
  sit sleep stir sweep wake. Every listed keep name exists. Reaction regex (startle|look|wave|squeak|grumpy|hide)
  matches only look_around (kept) and lookout (on the explicit drop list → dropped).
- rat.glb: every node of the old file except `body` (86 nodes, 75 bones, rest TRS identical), every morph target name,
  meshes body_lowpoly, ear.L/R, eye.L/R, mouth, nose, whiskers.L/R. Attributes: POSITION (float), NORMAL, JOINTS_0,
  WEIGHTS_0, `_COATA`, `_COATB`, `_SN`, ears also TEXCOORD_0 + `_EAR_INNER`. Gone: TANGENT, `_FLOW`, `_FURLEN`, `_FC`, non-ear
  TEXCOORD_0. ~3.5k tris, 3.8k verts.
- rat_full.glb: the raw character-track rat.glb byte for byte (fur/matte `body` mesh, all attributes, same rig).

## Problems → workarounds → where it applies

- **rig.retargetClips samples every bone at `clip.tracks[0].times` only (PRE-EXISTING BUG, now worked around in the data).**
  After `anim_resample.py` each track had its own keys, and track 0 (hips) was sparse in 99/109 anim clips and 21/28 dance
  clips (dance_rear_base: 2 keys). The rats on the shipped page played coarse versions of their clips: 76 of the 114
  kept clips were more than 1° off their own data, the worst 176° (dance_watch_cheer tail_14; eat_b 138°, toss 100°).
  *Workaround:* anim_diet writes one shared time grid per clip, so track 0 carries every key. **The page now plays the
  clips as authored, a visible change (a fix).** *Engine fix (rig.js, not mine):* sample at the union of all tracks' times.
  *Where:* any key-reduction pass on clips that go through retargetClips.
- **retargetClips's key at t = duration is the frame-0 pose.** It samples with a LoopRepeat action, and `setTime(duration)`
  wraps to 0. Non-looping clips (clamped at `d - 1e-4` by setClips) therefore blend toward frame 0 over their last
  segment. *Workaround:* the diet always keeps the last-but-one frame, so that segment stays one source frame long, as
  before. *Engine fix:* sample with LoopOnce + clampWhenFinished (or `min(t, d - 1e-6)`). *Where:* any reduction of the
  final keys.
- **Retargeting is never a no-op here.** anims → rat and dances → anims both take the slow path (rests differ). Good
  side effect: a missing (at-rest) track cannot let a previous clip's pose persist. The retargeted clip has a track for
  every bone any clip animates, sampled where untracked bones sit at rest. If the rests are ever unified (no-op path),
  re-check this: then a missing track WOULD hold the previous clip's value. Run the diet with `--drop 0` in that case.
- **Measuring quaternion error: normalise first.** 16-bit (and 10-bit filtered) normalized-int quaternions are unit
  only to ~2e-5. `angleTo` = 2·acos(|dot|) turns that into a fake 0.8°. The runtime effect is a ~4e-5 scale, i.e. nothing.
- **gltf-transform hard-codes 16 bits for the meshopt QUATERNION filter.** *Workaround:* pass a wrapped encoder whose
  `encodeFilterQuat` clamps `bits` (anim_diet.mjs `--qbits`).
- **The JSON dominates clip glbs** (one accessor + sampler + channel per track). gltf-transform `resample()` per track
  barely helps (the keys left after anim_resample.py are real curvature), and a per-track input accessor costs more JSON
  than it saves. One shared grid per clip gives ~1 input accessor per clip.
- **Mesh.dispose() in gltf-transform leaves the primitives (and their accessors) alive.** Dropping `body` did nothing
  until its primitives and targets were disposed explicitly (1.29 MB → 0.17 MB). *Where:* any "drop a mesh" step.
- **Which rat attributes the lowpoly look reads** (fur.js makeLowpolyMaterial + rat.js mergeLowpoly): coata, coatb, sn,
  position, normal, skin*, part, ear_inner, uv (ears only, via vEarUv). `fc` is copied to vFc but no fragment reads it.
  rat.js reads every attribute on the CPU through `toFloat()`, so normalized ints are safe there.
- GLTFLoader names meshes `eyeL_1` etc. (node `eye.L` → sanitised `eyeL`, plus a suffix for the mesh child). Unchanged.

## Verification (tools/anim_verify.mjs, 2026-12-14)

- Clip names: anims 109 → 86 (exactly the keep-list), dances 28 → 28. Durations: max |Δ| 0.0005 ms.
- Binding: 0 of 5 676 tracks fail to bind to a rat.glb node (PropertyBinding.sanitizeNodeName).
- Raw (own skeleton, 10 samples per clip, every animated node): anims worst 0.28°, dances worst 0.19°, hips ≤ 0.08 mm.
- Runtime path (dances → anims skeleton → appended → rat.glb, as dance_bridge + director do), 85 500 bone samples:
  worst 0.30°, hips ≤ 0.08 mm, against the original data with track 0 re-sampled densely (the reference).
- Meta: same keys for every kept clip, numbers within 1e-5. rat.glb: all nodes except `body`, bone rest identical,
  morph names identical, POSITION + morph deltas Float32, vertex positions unchanged (as sets; meshopt reorders).

## Page shots

`docs/shots/assets/anim_*`: before/after at `default`, `chef`, `noodle_cook` (t=30) and a dance (`chef&t=40&song=20`),
1600×1000, deviceScaleFactor 1, SwiftShader. Console results are under "Page check" below.

### Page check (2026-12-14, SwiftShader, `node tools/shoot.mjs "/kitchen.html?cam=<c>&t=30&still=1"`)

- `anim_default.jpg`, `anim_chef.jpg`, `anim_noodle_cook.jpg` (that bookmark looks into a dark cabinet in BOTH runs; this
  is the camera's own issue, not the assets), and `anim_dance_chef.jpg` (`cam=chef&t=40&song=20`, dance break).
  The rat model reads identically. Poses differ a little where the old runtime was playing coarse clips (the
  retarget bug above).
- Before: no console errors or warnings. After: no errors. New warnings, all from the clip keep-list:
  `[director] clip 'X' missing; using 'work'` for lookout, rope_lower, rope_lower_b, rope_haul, rope_haul_b, wake.
  The director config on this branch (content/scene/animation*.json) still schedules them. The director track's
  config must stop using them, or they go back in `tools/anim_keep.txt`. (sleep, read_point, sweep, chop and stir also
  appear in animation.json, but did not warn at these times.)
- One run failed once with `Failed to resolve module specifier "three"` (the CDN import map on a slow load). A re-run was
  clean, so it is unrelated to the assets.
