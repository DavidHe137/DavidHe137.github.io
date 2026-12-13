# Mocap unit: roadblocks and workarounds (Problem → Workaround → Where it applies)

- **Blender Workbench/Eevee render fails headless: "Couldn't open libEGL.so.1".** → `apt-get install -y libegl1 libgl1-mesa-dri libegl-mesa0` (Mesa software EGL); Workbench then renders fine in `blender -b`. → Any track rendering verification shots with Workbench/Eevee in the container.
- **AIST++ `storage.googleapis.com` answers 403 through the proxy.** → The same SMPL motions are a GitHub *release asset*: `https://github.com/google/aistplusplus_dataset/releases/download/v1.0/motions.zip` (302 → release-assets.githubusercontent.com, 79 MB, 1408→411 sequences incl. all `sBM` basic moves). → mocap unit; anyone needing AIST++.
- **AIST++ motions are Python pickles (untrusted code).** → Read them with a restricted `pickle.Unpickler` whose `find_class` only allows numpy's `_reconstruct`/`ndarray`/`dtype`/`scalar` (`tools/blender/dance_mocap_io.py`). → Any pickle from the internet.
- **AIST++ music tempo is in the file name.** `m<GENRE><i>`: i = 0..5 → 80,90,100,110,120,130 BPM (house: 110..135 step 5). Index 4 (house 2) is 120 BPM, so warping to 123 BPM is only 2.5%. Confirmed by comb-fitting hips/foot onsets (119–123 BPM). → Picking dance material near the target tempo.
- **GitHub API listings of public repos 403 here (session scope), raw.githubusercontent.com works.** → `add_repo` answers "read available": `git clone --depth 1 --filter=blob:none --no-checkout <url>` then `git ls-tree -r --name-only HEAD` lists the Bandai Namco dataset without downloading blobs. → Listing any public dataset repo.
- **Converting Y-up rotations to Blender axes:** points map with `A`, but rotation matrices need `A @ G @ A.T`, not `A @ G` (the latter made every heading spin ~700°/clip). → Any retarget math moving between axis conventions.
- **Blender's glTF exporter writes T/R/S channels for every bone of every clip** (213 channels/clip, 1.5 MB for 13 clips) even with `export_force_sampling=False` in NLA mode. → `dance_mocap_lib.prune_glb()` rewrites the glb dropping channels that never leave the rest pose (→ ~41 channels/clip, 1.0 MB), keeping the skin and armature.
- **`tools/optimize.mjs` on a skeleton-only glb keeps the animations (0.36 MB) but prunes the skin** (no meshes reference it), so Blender re-imports the bones as loose empties. → Ship the skeleton-only part un-meshopted so the lead's Blender `dance_assemble.py` can merge it; optimise the final merged `rat_dances.glb` instead. → mocap/moves parts.
- **Contact detection on the ankle alone misses ball-of-foot pivots** (Charleston swivel, twist): the ankle moves ~1 m/s while the ball is planted. → Use the min speed of ankle and toe-ball points. → Any foot-plant detection on dance mocap.
- **Some AIST++ `sBM` sequences are upper-body only** (street jazz, some pop/lock/waack: feet planted for all 8 beats → "dead legs"). → Survey every `sBM` file's best 8-beat loop for contact changes + hips bounce and pick lively ones (scratch survey in the notes of this unit; e.g. gPO d12 ch02, gKR d30 ch01, gWA d27 ch01).

## Learnings (techniques, tuned values, critic loop) — milestone 55ba97d

**Pipeline that works.** Canonical human motion in rat armature axes (CANON joints = §9 names),
D-space deltas `D = G · RT⁻¹` where `RT` = source rest swung onto the rat's rest bone direction
(hips: no swing). Beat grid = comb fit of an onset signal (hips vertical acceleration peaks +
foot decelerations near the floor + hand decelerations) with a tempo prior, each beat nudged
halfway to the local onset centroid; segment = N-beat window with the best start/end pose match
(`loop_score`); piecewise-linear warp so source beat k lands on k·60/123 s; 1-beat cosine
cross-fade into the motion *preceding* the start (so frame N == frame 0 exactly).

**What moved the critics (r1 4.3 → r2 4.0 → r3 ?):** incremental fixes on copied joint angles
did nothing. What changed the read:
1. *Arms by intent, not angles*: source wrist position in the source chest frame ÷ source arm
   length → × rat arm length from the rat shoulder, clamped to 0.93 reach (elbows never lock),
   2-bone IK with an elbow pole 55% source / 45% "out-back-down" (`(±0.5, 0.35, -1)` chest-local).
   Then push hand/forearm points out of fitted sphere proxies (head 3 spheres along the muzzle,
   body 3 spheres, +11 mm face margin) and the elbow pole away from them. Human hand-to-face
   poses must be pushed out: the rat muzzle is where a human's hands go.
2. *Head led by the body*: only 35% of the captured head-vs-chest rotation, soft-clamped to
   0.35 rad (tanh), 2-frame lag + spring; head rides a 3-frame-lagged chest (drag) and nods
   0.16 rad two frames after each beat. Copying human head rotation onto a 40%-of-height head
   reads as a broken neck.
3. *Beat-locked weight*: pelvis dip 7.5 mm (≈15% hip height) on every beat (even beats ×1,
   odd ×0.7, cos-shaped over 0.55 beat, small anticipation rise before), +3 mm crouch, plus
   1.5× the source bounce scaled by rat-leg/human-leg (≈0.05). Chest bows 0.12 rad on the dip.
4. *Pose-to-pose accents*: `snap` retime (hold 12% of the beat, then ease-in power 1.7 into the
   next beat; 0.8 for pop/lock/waack/krump, 0.35 otherwise) and an accent pulse that pushes the
   hand targets 45% further from their mean, deepens the dip and settles with a small rebound.
5. *Rat anatomy*: tail = base S-curve (+14°…−3° per bone), sway counter to hips x/roll/yaw
   with 1.9 frames delay per bone, always-on 2-beat S-wave (2°→7° per bone toward the tip),
   flick up on dips; ears = spring on head angular velocity/vertical accel + droop outward
   0.3 rad, 2.5 frames after each beat.
6. *Source choice beats cleverness*: AIST++ `sBM` at music index 4 (120 BPM) only needs 2.5%
   warp. CMU salsa (183 BPM) / Charleston (100) warped to 123 read sluggish or dead → dropped.
   Reject sources > ~15% off tempo, and survey sBM files for steps/bounce (many are upper-body
   only).

**Critic prompt that worked:** give the critic only SPEC §1–4, §19 and the sheets; say what the
timeline marks mean, that mesh/face are out of scope, the rat's size, that each clip is one
move in a larger number; ask for a 1–10 per clip with beat numbers, one fix each, an average
and top-5 systemic issues, < 700 words. Critics converge on the same systemic issues — fix
those, not per-clip nits.

**Perf:** full rebuild (11 clips, numpy solve, bake, export, prune) ≈ 25 s; Workbench renders
of 16 half-beats × 2 views × 11 clips ≈ 90 s; glb 0.96 MB (≈41 channels × 148 keys per clip).
- **Blender's glTF exporter converts frames → seconds with the scene fps (factory default 24).** Clips baked at 30 fps came out 4.875 s instead of 3.902 s (8 beats @ 123). → Set `scene.render.fps = 30; fps_base = 1` before export, and assert every exported clip's duration == beats·60/123 (±1 frame) by reading the glb accessors (`glb_durations`). (Caught by the dance lead's assembler.) → Any Blender clip export.
- **Critics report "hands through the face/chest" when hands merely overlap the torso silhouette.** Ground truth (`tools/blender/dance_mocap_check.py`: BVH of the deformed head/torso surface vs forearm/hand/finger vertices, inside test by nearest-normal sign) showed only a few real intersections. → Keep hands *out of the silhouette* for appeal: body proxy margin 10 mm, face margin 11 mm, reach clamp 0.88 (≈56° elbow bend). Use upper-arm-free vertex sets for the check (armpit verts touch the body by design) and a small search radius (15 mm) or the open shoulder boundary produces false positives.

## Status at a36c9f5 (final hand-off of this session)

Blind-critic averages: r1 4.3, r2 4.0, r3 4.3, r4 4.6, r5 4.9, r6 4.3, r7 4.8. Critic noise is about ±0.5, so
the curve has **plateaued below the 8/10 target**. Best clips: krump_stomp (6), toprock, la_groove,
hiphop_bounce, bounce_step (5). Weakest: freestyle_bop, pop_hit, waack_arms (4).
What the critics still flag, and what would actually move it (not done here):
- *Hands at the muzzle from overhead/face-framing passes.* The real-mesh check finds almost no
  intersections, but the long muzzle sits where a human's hands go. The character track's redesign
  (shorter muzzle, SPEC §20) helps directly. Otherwise, add an explicit "frame the face"
  pose library that replaces hand-to-face intents with cheek/ear targets.
- *Hit vs in-between contrast.* Retiming with snap+hold isn't enough on smooth mocap. You need
  authored key poses on accents (pose library + blend to mocap in between), i.e. a layer from the
  moves unit on top of these clips.
- *Tail/ears read as passive in stills.* They animate (spring + wave + counter-sway), but on a
  0.17 m rat at 200 px they don't read in a contact sheet. A turntable/video critic, or larger
  amplitudes on hero rats in dance.js, would judge them fairly.
- *Mushy beat 7–7.5 at loop seams.* Author a pickup accent on 7.5 (e.g. force a pulse there).
Stills critics can't see timing. Re-judge in the live page (choreo unit) before more tuning.

## SPEC §20b pivot: quadruped rats, REARED upper-body grooves only

**Decision (user, via the lead):** the rats are now chubby quadrupeds that rear onto their haunches, so
human full-body dancing is out. Mocap now drives only the reared upper body:
- `lib.solve_rear(clip, rest, opt, base)`: hips and hind legs are held at a reared base pose.
  - The source pelvis yaw/roll goes into `spine_01` as body sway, with pitch ×0.3.
  - Spine-chain deviations from their clip mean are added at ×0.55 (chubby, short torso), plus the beat bob.
  - The head takes ×0.25 of the source, soft-clamped to 0.22 rad, lagged 2.5 frames, nods on the beat, and is levelled to face the audience.
  - Front paws keep the base pose's paw spot in front of the chest and add the captured hand's pumping relative to its mean. That is scaled to 0.55 of rat arm length, x pulled to the midline ×0.45, then solved by IK with elbows down.
  - The tail is driven by the chest side-bend/twist (the hips no longer move). Ears drag on the head.
- **Base pose:** `lib.rear_base_proxy(rest)` builds a reared sit on whatever rig is loaded:
  - hips lowered 45% and rolled back
  - legs folded by IK with flat feet
  - paws together under the chest
  This is a placeholder until the moves unit publishes its reared pose / quadruped proxy. `base_from_pose()` already accepts pose-basis data.
- **Clips (4, all AIST++ CC BY 4.0):** rear_sway_hiphop (gMH d23), rear_sway_la (gLH d17), rear_pump_waack (gWA d27), rear_pop (gPO d12). The 10 full-body clips are dropped. The full-body solver `solve_rat` stays in the lib for reference (`mode: "full"`).
- **What carried over unchanged:** fetcher, readers, beat fit + time-warp + loop, hit-hold-release retime + pickup, the tail/ear modules, the bake/export/prune with the duration assert, the 3-view 400 px sheets with trails, and the mesh intersection check.
- **v2 `rat.glb` (character af232c7) is meshopt-compressed and Blender can't import it.** → Decompress with gltf-transform first: `NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder': MeshoptDecoder})`, read, dispose `EXT_meshopt_compression`, write → `assets/build/rat_quad_raw.glb`, then `--rat assets/build/rat_quad_raw.glb`.
- **The quadruped rig's spine runs forward along the body (Blender −Y) and its legs rest pointing down**, so the D-space conjugation of human torso deltas onto rat-rest axes would turn a side-bend into a twist. → For reared grooves, take the source deviations in **world axes** (`G_child·G_parentᵀ` of the upright human, minus the clip mean) and left-multiply them onto the reared base totals (`total = exp(dev_cum) · B_total`). A reared rat is near-upright, so world axes are the right frame, and this works for any rest convention. The limb IK rest frames use `rest_perp()`: down for T-pose limbs, back for vertical limbs.
- **Reared base until `dance_rear_base` lands:** `rear_base_quad()` builds it from the contract:
  - hips pitched up 62° (`Rx(−62°)`), chest +10°, neck halfway back, head level
  - hind feet IK'd to their rest spots, flat
  - paws together at (±0.007, chest − 0.028, 0.085), drooped 40°
  - tail_01 lifted +62° to counter the hip pitch
  The paws are capped 12 mm below the chin, soft (tanh): human waack arms would otherwise put the paws over the face.

## Reared set on the v2 rig: status at a2c5539

- Baked on the character rig af232c7, with the torso from the moves unit's `dance_rear_base` (9932079).
  `hips_loc` z is ignored because it sank this rig's rump through the floor.
  The `--base assets/build/moves.glb` flag reads `dance_meta.dance_rear_base.rear_base`.
- Motion-only critics (3 views, 400 px, trails): r1 4.25 → r2 5.25 → r3 5.25 → r4 5.25. Best clips: rear_pump and
  rear_sway_2 (6); rear_sway 5; rear_pump_2 4.
- What moved the score:
  - the half-time lean must **peak on the beat ticks** (`cos(π·beat)`, not `sin`)
  - the head tilts against the lean (2.5-frame lag)
  - paws ~4 cm in front of the chest, capped below the chin
  - hits spread over both bars
- What plateaus it: critics now ask for mirrored, paired paw strokes and an even left/right sway, i.e. removing the
  human-mocap asymmetry. Past this point the right tool is authored/procedural moves (moves unit). Mocap's value is
  the organic asymmetry and timing texture; use these as variants mixed with authored rear moves, not as hero moves.
- Rerun: `node` decompress rat.glb (see above) → `blender -b -P tools/blender/dance_mocap.py -- --rat assets/build/rat_quad_raw.glb --base assets/build/moves.glb`.
  Then `dance_mocap_render.py` + `dance_mocap_sheet.py`.
- **Rest drift between parts:** `dance_assemble.mjs` flags nodes whose rest TRS differs between parts. → Always bake against the same `rat.glb` SHA as the moves part. A quick check is to compare the glTF node translation/rotation/scale by name between the two glbs (python, 10 lines). At 73c5183→this bake, mocap is on character bce4940 (v0.5, frozen skeleton). moves.glb acdd0af was still on v2.4 arm rests, which accounts for 20 arm-chain mismatches on their side.
- **Final v0.5 rebake:** character bce4940 (frozen skeleton) plus the moves unit's c1fc6f5 `dance_rear_base` (the "eating" sit, head bowed to the paws at the chin). The driver samples the base clip's paw positions straight from `moves.glb` (`sample_base_paws`), so the texture grooves pump around exactly the moves unit's paw spot. The rest TRS matches moves.glb on every node (0 mismatches).
  On a head-bowed base, the pump clip's hit crunch buried the head in the paws. The fix was per-clip `spine=0.55, hit_push=0.5, head_lift=0.22, nod=0.06`.
