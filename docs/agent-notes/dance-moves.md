# Dance moves unit: agent notes (Problem → Workaround → Where it applies)

- **Importing rat.glb into Blender with `bone_heuristic="TEMPERANCE"` re-orients bones** (root, hips, head, spine_01, tail_01, thighs, ear_01, eyes, whiskers), so the exported clip glb has different rest node rotations than rat.glb and its absolute-rotation tracks do NOT bind 1:1 (rig.js has to retarget). → Import with `bone_heuristic="BLENDER"` (bone Y = glTF node Y): the re-exported skeleton then matches rat.glb node-for-node (max TRS diff 1e-6), and the D-space solver in anim_lib is roll-independent so authoring is unaffected. → any track baking clips on rat.glb.
- **N-beat clips at 123 BPM are not a whole number of 30 fps frames** (1 beat = 14.634 frames). → Keys are baked at fractional Blender frames, 15 samples per beat (30.75 Hz). With `export_force_sampling=False` the glTF exporter keeps them exactly: an 8-beat clip has 121 keys ending at exactly 3.902439 s, and every beat / half-beat accent sits on a key. → dance_moves.py, any beat-locked clip.
- **Blender's glTF importer reads EXT_meshopt_compression** (rat.glb is meshopt-compressed), no need to decompress first. → any track.
- **The lead's tip says Blender can't import meshopt glbs, but Blender 5.3.1 can** (verified: rat.glb imports, 24k verts, all bones). → No gltf-transform decompress step needed with 5.3.1. Older Blender versions may still need it. → any track.
- **anim_lib `Clip.poses()` replaces a channel's curve on every call**, so a second `poses()` touching `face.brow_up` silently wipes the first. → `DanceClip` overrides `poses()` to *merge* keys (the later key wins on the same beat) and `key()` to replace. Duplicate-frame keys would otherwise divide by zero in the Hermite segment. → dance_moves_lib.py.
- **A lasso spiral built from "azimuth − k·s" plus a per-segment time lag cancels out for clockwise spins**, and the tail renders as a straight stick. → Use only the time lag (`tail_seg_lag`), which always trails in the direction of motion. → dance_moves_feature.py lasso_dir.
- **A 0.2 m tail can't loop over a 0.16 m-tall rat from the hips**: half its length is spent getting up there. → Rodeo grip: FABRIK the first 7 segments to the raised paw (`tail_reach`), then spin the remaining half on a cone around vertical above the head. It reads instantly. → tail_twirl, and any tail-in-hand gag.
- **Rat arms are short (reach 0.0385 m from the shoulder at z 0.095)**: the paws can't reach the muzzle, the knees, a partner's paw over the head, or a conga partner's shoulders at normal spacing. → Glasses push: wrist at max reach in front of the eye, with the fingertips (+0.016 m) doing the touch and the head bowing to meet them. Hand jive pats the thighs. Partner twirl releases at beat 2.5 and re-catches at 4.5 (meta.hands), partners 0.085 m apart. Conga: arms straight, 0.058 m spacing, head turned aside so the muzzle clears the rat ahead. → all paw-contact moves.
- **Partner spacing 0.068 m looked overlapped once fur was on.** → 0.085 m. → partner_spin.
- **The groove sheets render with the character track's createRat (fur, shape keys)** when `src/characters/{rat,fur}.js`, `assets/textures/rat/` and a fresh `rat_build.py` output are present (copied locally and git-excluded, not committed). The build takes about 2 min. → review shots only.

## Techniques and tuned values (§22)

- **Beat-domain authoring**: all keys are in beats. Weight comes from the anim_lib Hermite modes: `hit` on the beat (arrive fast, leave from rest), `ease` on the off-beat float, and `fast` for whips and take-offs. The groove pump drops *onto* each beat; there is never a sine bob. Values: down = CROUCH − 6.2 mm (−1.6 mm extra on half-time accents), up = CROUCH − 1 mm, rising over 0.55 beat.
- **Overlap via lags (in beats)**: chest 0.04–0.06, neck 0.06–0.1, head 0.08–0.16, arms 0.05–0.12, ears 0.05–0.18. Larger lags read as lazy or sleepy; under 0.04 reads robotic.
- **Baked springs**: ears ω = 2π·2.4 Hz, ζ = 0.32; whiskers 4.5 Hz, ζ = 0.28; tail tip (bones 6–14) 2.0 Hz, ζ = 0.55. 4 substeps per sample, plus base-motion inertia ×0.6. Loops are pre-rolled for 2 cycles so the seam is clean. When the tail is driven by FABRIK, turn tail springs down to 0.3 or they fight the grip.
- **Tail shape**: the default direction field droops 24° at the base and arcs up 24° along the length (`TAIL_ARC`). A straight back-pointing tail reads stiff and dead, and the J-curve reads relaxed.
- **Spins**: `apply_spin` adds yaw to the hips and carries the keyed feet around the hips axis (0, 0.006). Hop or step during a turn so planted feet never twist. Ease both ends; the head lag gives a free hint of spotting.
- **Jumps** (`jump_keys`): crouch at t0 − 0.1, launch `fast`, apex `ease` at about +0.24 beat (+16–19 mm), land `hit` 0.5 beat after take-off, with feet tucked 11–12 mm and roll 28° at take-off.
- **Rig-relative bake**: authored against rat v0 (shoulder z 0.095, hip joint z 0.046). `set_rig()` reads the rig, wrists map as `s_arm·(p) − hand_rest`, and hips/feet scale by `s_leg`. Meta distances are scaled too, and `rig_scale` is recorded. Re-running on a re-proportioned rat.glb is all that's needed.
- **Perf**: a full bake of 18 clips takes about 6 s in Blender, mostly spring simulation. moves.glb is about 2.6 MB uncompressed (the lead's assembler compresses). A filmstrip shot with fur under SwiftShader takes 20–60 s.

## Critic prompt that worked
A general-purpose subagent gets only the JPEG sheet paths plus SPEC §1/§2/§20b, with "judge only what you see, do not read code/git/notes". It must explain how to read the sheet (rows are views, columns are beats, a highlighted dot is an accent) and use the rubric "cute rat behaviour on the beat, animal-first, not a human in a rat suit". It returns, per clip, a score /10, one line on what works and up to three fixes in posing terms. Split the clips across two critics (reared-paw vs all-fours) so each sees no more than about 15 sheets. Different critic instances drift by ±1, so compare relative scores within a round.

## Quadruped pivot (SPEC §20b): learnings

- **There was no quadruped rig yet.** → `tools/blender/dance_moves_proxy.py` builds a proxy with §9 names in about 4 s. Rest pose: all fours, facing +Z in three.js, legs straight down, tail on the floor. Dimensions live in `PARAMS`. Authoring is rest-relative D-space plus IK targets measured from rig landmarks (`set_rig()` runs before clips are built), so a rebake on the character track's quadruped only needs a re-run, provided their rest pose is also all fours.
- **Blender metaball resolution is relative to element size, and an ellipsoid's extent is radius × size.** Scaling both by K gives K² and a giant mesh, and the camera ends up inside it (all-black render). → Polygonise at 10× scale with `radius=1` and size×K (capsules take radius×K), then `mesh.transform(1/K)`; `resolution=0.012` gives about 14k vertices.
- **The glTF importer adds an "Icosphere" bone-shape object** (BLENDER heuristic). It's invisible in exports but engulfs the camera in a Cycles review render. → Delete objects named `Icosphere*` before rendering.
- **EEVEE aborts headless (no GPU).** → Use Cycles on the CPU at 24 samples (about 3 s per 900×450 frame) for proxy turnarounds.
- **Distance-based auto-skinning tears the chest when a front leg rears up.** Leg bones grab chest and throat vertices, and the neck counter-rotation shears them. → Front legs and shins are separate skinned tubes. Body skin uses spine bones plus limbs only inside their own 8.5 mm cylinder and never inside the body core (< 21.5 mm from the spine chain), with 1/(d+3mm)³ falloff. Rear tilt is −66° (hips −56, spines −10), with neck +20 and head +30 to keep the face level; a counter-bend of 66° or more across the 1 cm neck shears any skin.
- **Front legs need two spaces**: planted on the floor (root space) on all fours, and held in front of the chest when reared. → `solve_front_legs()` blends a ground target `paw.<s>` (x,y,z,yaw,roll) with a chest target `pawc.<s>` (upright-chest axes = chest frame · R(REAR_TILT)⁻¹, so the offsets read naturally when reared) using `pawr.<s>`. anim_lib's arm IK is disabled (`arm_mode="fk"`).
- **Tail field in hips space dives into the floor when the hips pitch −56° to rear.** → `tail_follow` (default 0.4) slerps how much of the hips rotation the tail field inherits. A reared tail lies on the floor and curls to the side.
- **Spinning the hips about the rump swings the body round the rump.** → `apply_spin` adds a hips.loc correction so the body centre stays put, and carries all four limb targets round the centre.
- **Nose boop geometry**: on all fours the nose is about 7 cm ahead of the root; reared, only about 2 cm. Rats spaced so their noses meet when reared would interpenetrate on all fours. → Space them 0.147 m apart (measured from the solved reared pose by `meta_fn` and written to `partner_offset`), and hop each rat 26 mm in for the boop and back out on the drop.
- **Gait generator** (`gait()` in dance_moves_quad_social.py): planted limbs slide back at exactly the travel speed v (m/beat). Swing is lift 85% → apex → reach 102% with paw roll 26°→8°→−6°. Trot pairs are LF+RH and RF+LH. Scurry uses a 0.5-beat cycle, 0.55 duty, v = 0.05 m/beat. Conga uses a 2-beat cycle, 0.62 duty, v = 0.028 m/beat, with an additive hop curve on the 4.
- **Belly squash** is a scale track on spine_01 with the inverse on spine_02, driven by a 3 Hz, ζ 0.3 spring on hips vertical acceleration (gain 60, clamped to ±1). It reads as weight on landings; wild clips use belly 0.5.

## Real-rig rounds 3–7 (character v0.2 → v0.5): learnings

- **Arm reach was the blocker for every reared-paw clip.** The v2.x rig's upper arm + forearm reached only 0.031 m, so paws held at the chest sank into the belly (evidence: `docs/shots/dance/moves/rig_issue_paw_reach.jpg`). → Reported to the character lead with a shot, not worked around in the clip. v0.5 reaches 0.041 m with the shoulders moved out. Lesson: when a pose fails for geometric reasons, measure the rig first (`rest.head()` distances) before re-keying.
- **Measured meta must not be rig-scaled twice.** `build_meta` scales `travel`/`space` by s_leg, but `partner_offset` and `line_spacing` are measured from the solved pose by `meta_fn`, so they are already on-rig. Scaling them again made boop partners clip. → Measured fields are exempt. v0.5 values: boop 0.176 m, conga line 0.171 m.
- **`--only` without `--out` overwrites moves.glb with a subset.** → Always pass `--out assets/build/t.glb` for single-clip tests and preview them with `dance_sheet.html?...&moves=/assets/build/t.glb`.
- **A backward elbow pole folds a raised arm behind the head** (huge skin flap, paws invisible). → `solve_front_legs` now blends the keyed pole (ground default: back) toward a held pole by `pawr`: out/down-back for paws at the chest, swinging out and down-forward as `pawc.z` rises from 10 to 24 mm (smoothstep). Raised paws must also be well forward (y ≈ −0.044) and outboard (x ≈ 0.022), or they cover the eyes. `PAWC_UP = (0.022, −0.044, 0.026)`.
- **Framing**: at zoom 1.45 the reared clips lose the head. → The sheet script frames reared clips at zoom 1.2, cy 0.06, and all-fours clips at 1.45 / 0.045. Critics scored "small amplitude" lower when the rat filled less of the cell.
- **Secondary**: critics repeatedly called the tail a "stiff rod". → Spring chain from tail_03 (not tail_06), 1.6 Hz / ζ 0.35, full base inertia, per-segment lag 0.05 beat; ears 1.9 Hz / ζ 0.22. Ground clamp at 5.5 mm keeps the floppier tail off the floor.
- **Read proportions from the rig, not from character.json copies**: `set_rig(L.Rest(arm))` derives s_arm/s_leg from shoulder/thigh heights, so a rebake on a new character tip is one command.

## Rounds 8–10: learnings

- **Spring chains compose.** Each tail segment's dynamic deviation is applied on top of its parent's, so 12 segments × 10° = a 120° "vertical rod" on every landing. Every critic flagged it. → Per-chain clamp per segment (tail 4.5°, ears 35°, whiskers 20°) and per-chain base inertia (tail 0.55). `SPRING_CHAINS` entries are now `(chains, ω, ζ, max_deg, inertia)`.
- **Never build a whole-turn spin as a looping curve.** A loop drops the end key, so −360 at beat 2 unwound back to 0 by beat 4 and the rat faced backward on the beat-4 accent (critics saw it; I didn't). → `apply_spin` uses a non-looping curve; −360 ≡ 0 at the loop seam.
- **Stepping turns**: `apply_spin(..., steps={limb: [(lift, land), ...]})` holds each limb's yaw while planted and catches it up during its swing, so nothing skates.
- **The yaw sign for "rump swings, head still" is +sd with hips.loc x +sd on this rig.** Rotating the hips about the rump by a big yaw moves the HEAD, not the rump. Use a lateral hips slide plus only the small compensating yaw (atan(slide / 0.07 m)).
- **Elbow pole blends with `pawr` whatever the key.** `rear()` inherits quad's backward elbow key, so a "use auto only if unkeyed" rule never fired.
- **Arm reach clamps silently.** Targets past 0.041 m from the shoulder all solve to the same pose (bow V-pose: no visible change from x 0.028 → 0.038). Check reach before nudging targets.
- **Sheet framing decides the score.** ear_flop's ear_01 swings 142° in the bake, yet critics scored "ears hardly move" from a 220 px cell. In `qf.sh` the URL's first `zoom=` wins, so a later `&zoom=` override in the extras is ignored; set Z/CY per row instead. Sample the extremes (ear peak at b+0.4, not b+0.5).
- **Critic plateau.** With 10 small frames per clip, fresh critics converge at 5–7 and start asking for things already present between samples (recoil, look-back, gait bob). Diminishing returns: verify a complaint against the baked data (`node` glb reader: rotation/translation ranges) before re-keying.
- **Accent lists must match the hits.** "Every beat is an accent, but only two hit" cost points, and it misleads the choreographer. hop_bounce is now [0,2,4,6] and tail_twirl [3,7].

## §23a "nothing sloppy": automated check + onion skin (learnings)

- **`tools/blender/dance_moves_check.py`** checks the EXPORTED tracks (moves.glb on the rig) in about 6 s for all 25 clips. Body = one inner-core capsule per torso bone (0.9 × nearest rest-mesh distance to the vertices the bone dominates). It reports:
  - paws, toes and tail joints inside a core;
  - tail joints (minus their radius), toes, fingertips and core bottoms below z = 0;
  - contact-point slide over 2.5 mm or float over 3 mm inside the meta contact ranges (travel compensated);
  - partner core overlap over 3 mm.
  Run it after every bake. It writes per-hit JSON with `--json`.
- **The check found a 3-month-old bug at once.** `apply_tail` used the tail_follow-blended hips rotation as the FK parent of tail_01, so every reared clip's tail pointed about 40° into the floor (tip −49 mm). That's why critics kept saying "tail barely visible" on reared clips. Lesson: measure, don't eyeball.
- **Generic guards in the solver** (better than per-clip nudges):
  - held paws are pushed out of the head/neck/chest cores (margin 7.5 mm, because the fingertips reach past the wrist);
  - planted paws are pushed out sideways only, never lifted;
  - the wrist never goes below its rest height;
  - near the floor, the paw keeps its flat ground orientation (a half-blended paw digs its fingers in);
  - the tail is re-clamped to the floor after the springs.
- **Slides are usually authoring glides.** A foot keyed at beat 13 and next at beat 16 glides for 3 beats: hold it, then hop it. A paw at the edge of arm reach gets dragged by breathing: move the target inside reach.
- **Onion-skin sheets** (`dance_sheet.html?mode=onion&beats=…&span=…`) are what let critics judge timing: ghosted sub-frames, arcs with spacing dots, and a timing chart with real ranges. They exposed timing faults the 10-still sheets hid: hop accents one beat off the landings, a rear-up hit lower than its settle, a two-bump scurry bob, and a sawtooth shake tail.

## §23a round 2: mesh-level check, floor lift, pops (learnings)

- **Bone cores under-report.** Critics saw paws in cheeks and bellies through the floor while the core check said 0. `dance_moves_check.py --mesh 1` deforms the REAL skinned body (plus the separate `mouth`/`nose` objects, joined) and tests paw, toe and tail vertices against a torso shell by 5-ray parity majority. Nearest-face normals are unreliable near the mouth and eye cavities, and the shell is open at the limb roots. It also tests every vertex against z = 0, and partner heads/paws against the other rat's shell. About 35 s for 25 clips.
- **Body proxy in the solver:** per-bone AABB ellipsoids of the rest-mesh vertices each bone dominates (rigid with the bone).
  - Paws are pushed out of the head/jaw/neck/chest/belly ellipsoids; planted paws slide sideways only.
  - A floor lift raises the hips when the torso or upper-limb ellipsoids would sink. Two pitfalls:
    1. The rule must be RELATIVE to the rest pose. An absolute rule lifted 100% of frames and ate every bounce.
    2. Distal limbs (forearm, shin) must be excluded: their tilted ellipsoid "bottom" dips below the planted paw.
  - The lift is computed for all samples first, then dilated and blurred over time. A per-frame lift popped.
- **A reared base that needs a constant lift is a base that sits too low.** The fix was to raise `rear()` itself by 5.5 mm, after which reared bounces read again.
- **A spin plus partial tail_follow = a one-frame tail pop.** Slerping a yaw over 180° from identity flips the short way. Apply the spin yaw in full, then blend only the remaining pitch/roll.
- **Pop detector:** an isolated second-difference spike over 8 mm and over 2.5× its neighbours, on the nose, paws and tail tip, using in-place positions (travel offsets wrap at the loop seam). Authored hip "hit" keys are not pops.
- **Stale side files lie.** The checker read an old `moves_meta.json`, so partner spacing looked wrong. Read the meta baked into the glb, and always bake with `--meta`.

## FINAL (wrap-up, SPEC §23c): what worked, where it plateaued, open items

**Method that worked**
- **Onion-skin sheets** (`tools/web/dance_sheet.html?mode=onion&beats=…&span=…`): seven ghosted sub-frames per panel with the end pose solid; arcs with one dot per sub-frame (hips, nose, paw, tail tip); a timing chart of hips height and tail-tip elevation with real ranges, accent ticks and shaded panels. Unlike ten small stills, these let blind critics judge spacing, arcs, overlap and accent timing. Render the hero set with a script equivalent to the scratchpad `qonion.sh` (cells 480×400, `travel=1` for travel clips, `partner=1` for the boop).
- **Automated checks after every bake** (`tools/blender/dance_moves_check.py`):
  - **bone mode**: core-capsule clipping, floor, contact slide/float, partner overlap, isolated pops, accent audit;
  - **`--mesh 1`**: the real skinned surface plus the separate muzzle/nose meshes. Ray-parity torso shell for paw/toe/tail penetration; floor relative to rest soles (−1.0 mm); paw-to-head clearance (4 mm); forearm clearance (1.5 mm); partner shells.
  - Final state: bone 25/25 clean. Mesh: no penetration and no near-head paws in nose_boop, watch_cheer, spin, rear_up_hit, conga_scurry and wake_up_join; hop_bounce has forearm touches only.
- **Solver guards** (dance_moves_lib.py), all derived from the rig's rest mesh:
  - per-bone AABB ellipsoids for paw push-out (held paws: head/jaw/neck/chest/belly, 11 mm; planted paws: sideways only);
  - iterated floor lift, relative to the rest pose and smoothed over time, plus an elbow-height guard;
  - planted out-of-reach targets pulled in horizontally (at 95% reach, outside the IK soft zone);
  - wrists never below rest height, and no finger roll into the floor;
  - tail floor clamp after the springs;
  - spin yaw inherited in full by the tail field.
  Keep reared hip keys RELATIVE to `rear()` (the base was raised 5.5 mm so the shins rest on the floor).

**Critic plateau and why.** Over seven fresh blind onion rounds the hero set went from 4–7 to 5–7 (last: nose_boop 7, rear_up_hit 7, conga/scurry/shake/solo/wake/cheer 6, spin 5, hop 5–7). None reached 8. Once the sloppiness was measured to zero, the notes moved to staging and character: accents without a body hit, tail glitches, hop "not leaving the floor" at this camera, and upright poses reading human (fixed for rear_up_hit and cheer with rump-low, bent-haunch sit-ups). Scores also drift ±1 between critic instances, so compare within a round.

**The arm-reach limit is real.** The rig's front leg reaches 0.041 m. Paw-held clips (rear_paw_roll, sig_chop, groom, stir, wave, scrub) cannot hold paws ≥4 mm off the face AND in front of it. They keep near-head contact and some penetration (paw_roll 33 frames inside, chop 20). The fix is either a longer forearm on the character side, or re-authoring those clips with paws low at the belly.

**Open items for a future pass**
1. scurry: the paw sole goes −1.8 mm under the floor at touchdown in 4 sampled frames. The wrist lands about 2 mm under its target even within reach; suspect the anim_lib IK soft zone or a hand-orientation offset. Measure `hand.L` z against the target at beats 0.0 and 2.0.
2. solo_spotlight: 3 spin-step frames with a paw in the body (beats 4.67 and 20.5–20.8), a stepped planted paw under the turning chest; 1 near-head frame at the beat-13 chin paddle.
3. Accent hits: give every listed tick a body hit. The critic named conga 1–3/5–7, rear_up 4 (squash landing; a head nod is in), shake 1, spin 3/4, solo 8–21.5 and wake 2–5.
4. Tails: spin 2.2–2.5 sawtooth (now lifted off the floor; verify); solo pops at 5.8 / 18–19.5 / 21.5 (lasso blends are now slerps; verify); shake 1.5–2.2 spikes (tail carried higher; verify); scurry tail-base kink; wake's curled tail standing up like a "kickstand".
5. hop_bounce: give it unmistakable airborne frames. A higher hop (h 0.047) caused paw-sole floor hits on landing, so pair it with an earlier paw reach. Vary the off-beat hops.
6. sig_chop: 16 on-beat paw snaps are still flagged by the pop detector, even after easing.
