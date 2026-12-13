# Animation agent notes (§22)

## Roadblocks → workarounds
- **three's PropertyMixer skips writing unchanged values.** Additive secondary motion then accumulates on held poses (one rat slowly folded in half). → rig.js snapshots the clean clip pose after the mixer and restores it before the next mixer run (`restoreClean`/`saveClean`). Applies to any post-mixer bone edits.
- **Shared module-level temp quaternions corrupted world rotations.** `rotateWorld(b, _q2...)` was being called while rotateWorld itself used `_q2`. → rotateWorld uses private temps. Never pass a shared temp into a helper that uses temps itself.
- **GLTFLoader sanitises node names** (`hand.L` → `handL`). → Always look bones up with `boneKey()`/`rig.bone()`.
- **The Blender glTF importer re-orients bones** (bone_heuristic), so a re-exported skeleton's rest rolls differ from rat.glb. → Clips are authored in delta space (D-space: armature-axis deltas over rest), and rig.js retargets by armature-space deltas, so any roll works. The tool frames are absolute (`TOOL_F0`), and propCorrection maps them onto the model's prop bones.
- **Clip time offset by one frame.** Blender exports start at the scene frame_start. → Key from frame 0 and set `scene.frame_start = 0`.
- **Contact-sheet NaN.** The integrated root-speed curve was indexed past its end for looped clips, which put the camera at NaN and gave a blank sheet. → Integrate per loop.
- **Rats with short arms (reach ≈ 0.044 m, shoulders 0.096 m, muzzle 0.075 m forward).** Overhead carries and the long spoon were impossible: the spoon went through the rim or the face. → The load rides on the heads with the hands at its sides; the spoon grip→bowl must be ≤ 0.11 m; the stand height puts the rim at belly height.

## Techniques that worked
- **Key poses on a small control rig, solved per frame and baked to quaternions.** The rig has IK legs with heel/ball roll, IK arms in chest or root space, and a tool frame for two-handed grips. Breaking the tangent (`hit`) gives the chop impact: arrive fast, leave from rest.
- **Footstep generator** (`anim_common.footsteps`): planted feet drift back at v(f), so the director's root motion pins them. A variable speed curve handles the stumble.
- **Deterministic director:** segments with `tau(t)`; walking clips get their phase from distance (cadence follows speed); crossfades are weights computed from the segment start. `setTime` warms the springs over 2.5 s.
- **Tail:** verlet. Horizontal stiffness pulls toward the clip pose (the S-curve survives); vertical stiffness is weak, so the tail drapes on the counter, with ground friction.
- **Blind critics** saw contact sheets (side / three-quarter / front, arcs drawn, 1 cm grid) plus SPEC §1–4. Useful prompt elements: ask for scores per axis (weight, contact, timing, appeal) and for flaws with frame number, view and fix. Show the runtime secondary layer and the real props, or critics flag missing secondary motion and floating spoons that are only sheet artefacts. Hide the foot-slide header (it counted heel-roll pivots as sliding).

## Tuned values
- Critically damped look-at spring at 1.6 Hz, eyes at 7 Hz, saccades every 0.25–1.65 s, ±0.09 rad.
- Ears 3.2 Hz with damping 0.32; whiskers 9 Hz with damping 0.25; belly 5.5 Hz with damping 0.22.
- Tail k_h = 0.10·(1-i/n)^0.8 + 0.02, k_v = 0.05·(1-i/n)^1.5 + 0.003, drag 0.94, 4 constraint iterations.
- Crossfade 0.3 s, plus a 0.25 s turn-in at walk start.
- Walk 0.135 m/s (9 cm stride, 20 frames). carry_walk 0.075 m/s. carry_front 0.1 m/s.

## Performance
- 25 rats at ~0.6 ms each for the rig update on desktop (tail + IK). `setTime` re-simulates 150 steps, so it costs about 0.3 s for 25 rats. Quality tiers drop the tail on the "low" rats (first N by roster order keep it).

## Walk routing and separation (lead core)
- `walkLeg` routes around the XZ boxes of `col_*` proxies under each `prop_*` node, using a visibility graph over the inflated box corners and Dijkstra at compile time. The walk follows the polyline by arclength. Heading is the chord over ±3 cm, which rounds the corners without any extra pauses.
- An obstacle is skipped when its box contains the walk's start or end (for example the rat walking up to the pot), when it is flat (top < surface + 1.2 cm) or overhead, and while its object is held or carried.
- Two-rat carries walk `straight` so the pair stays together.
- Rat-vs-rat: `separate(t)` pushes walkers out to 2.1 × ratRadius, splitting the push 50/50 when both rats are walking. Standing rats never move. It is stateless, so seeking and scrubbing stay deterministic.
- Props shipped col_* proxies and many new prop_* nodes at 9206251 (egg_bowl, egg_carton, towel, tool_rests, oil, kettle, ...).
- **Gotcha:** props v2 `col_*` proxies are EMPTIES, not meshes. A box keeps its size in `extras.dims` (centred on the node); hulls have no dims, so use the bounds of the meshes under the proxy's parent. The first version looked only for `.geometry` and found 0 obstacles. Now there is one box per proxy (27 in props 9206251), and 40 of 156 walks detour.
- Separation v2: per-rat mobility (walk 1, act/idle 0.35, hop 0, roster `pinned` 0), blended over 0.5 s at segment changes; coincident rats split along a fixed per-pair direction. The check `route_test.mjs` samples every 15 s: no pairs closer than 4.5 cm.
- A 22-rat meal needs a ring radius of at least 22 × 6 cm / 2π ≈ 0.21 m, or two rows, otherwise separation squashes the ring into a pile (seen at t=600).
- `ground(x, z, y, reach=0.05)` is height-aware. Without y, a counter rat's toes under the shelf box (z ≤ −0.40, x 0.17–1.0) lifted its feet 0.8 m (reported by tomato). The rig passes rootY for feet and the root's y for the tail.
- Stand tops (stand_* + socket_stand_top) are added as surfaces automatically from the stand's XZ bounds.
- Tool stand-ins are built in the dyn convention (+Z tip) and must be wrapped with adoptProp, like real dyn nodes; otherwise they stick straight up out of the fist.
- A state/move step after a walk used the earlier act's event (in the past), so objects flew. Steps now anchor only to an act that is the latest segment.

## §20b quadruped pivot (lead)
- `anim_clips_quad.py`: quad_walk (lateral sequence, duty 0.68), quad_trot (diagonal pairs, 0.5), scurry (half-bound, 0.38, spine flex), rear_up, settle, reared_idle, fours_idle. Every length is MEASURED from the baked armature (`anim_lib.CURRENT_REST`, set by anim_build). Posture is written with absolute `aim.<bone>` channels (minimal arc from the rest direction), and the head aim uses the head → nose landmark (`AIM_REF`). So the same clips bake on a T-pose rig and on a rig resting on all fours (checked: rat.glb and the provisional `anim_proxy_quad.py`).
- Pelvis gotcha: aiming hips also swings the tail and thighs (they hang off it). The tail root is aimed explicitly; the thighs are IK'd.
- **Retarget bug** (rig.js): retargetClips returned the raw clips when every ANIMATED bone matched in armature space. An unanimated root carrying the Y-up −90° X correction on one rig but not the other then rotated the whole rat upright. The check now compares the local rest of each bone and its parent. Before this, the retarget path had probably never run: rat_anims was always baked on the identical rig.
- Director QUAD mode switches on when `quad_walk` is in the library. Gait comes from distance (`cfg.gaits`, default walk ≤ 0.25 m, trot ≤ 0.7 m, else scurry). Postures come from clip meta (acts default to reared); `rear_up`/`settle` are inserted automatically and idles follow the posture. Carried loads ride on the back (spine_02 + `cfg.backLoadY`), and small held items go to the mouth while on all fours.
- rat_anims.glb is NOT yet rebuilt with the quad clips: on the old upright-walking mesh QUAD mode looks wrong. It waits for character's §20b rig.
- **rat v2 (character af232c7) baked:** rest pose on all fours, +Z forward. The quad clips baked unchanged except for these fixes:
  - (a) aims are measured joint → child (`AIM_REF`: hips→spine_01 … head→nose, tail_i→tail_i+1), because v2's hips bone points BACKWARD;
  - (b) aims now apply after the legacy `tail` channel, so it no longer overwrites aim.tail_01 (both reported by the eggs unit);
  - (c) a `handaim.<s>` channel gives a rest-agnostic paw direction, instead of hand eulers tuned to the T-pose;
  - (d) the reared pelvis pitches 62° (the character's rear test pose), with the spine taking the rest; 78° tore the rump skin;
  - (e) reared hips at 0.58 × hind leg and feet 0.15 × leg forward of the hip. A lower 0.42 crushed the thighs into the rump (mesh flaps).
- rat v2 ships `body` AND `body_lowpoly` (createRat hides one). Raw-glb previews must hide `/lowpoly/` meshes (done in anim_sheet/anim_director).
- The legacy upright core/station clips still bake on v2 but look wrong; the units are replacing them with reared/cooperative clips.
- **Rats inside props (engine m5 report):** homes and walk targets often fell inside a prop's footprint (peeler in the ice bath, plater in the bowl stack, the sweeper on the board). `clearSpot()` now moves any walk target and every home to the nearest free spot outside all the inflated boxes on the same support. The first version, "nearest edge of the box hit", ping-ponged between neighbouring boxes; the fix tests candidates against all boxes. Places can say `inside: true` (the napper's towel). Pinned rats are exempt.
- A prop without col_* proxies now falls back to its visual bounds (≤ 0.6 m), so newly added props block walks immediately. Big dressing props go in `obstacleIgnore`.
- Check: `inside_test.mjs` samples every 10 s for rats inside unexpanded prop boxes. After the fix only intended contacts remain (napper/towel, chef/crate by the wok), plus transient straight-line carry crossings.
- rat v2.1 (character 45a407d, contract v0.3): low-poly `body_lowpoly` is the chosen look. Previews now show it by default (`look=fur|matte` shows `body`). Gotcha: a `//` comment pasted mid-line swallowed the closing `});` (Unexpected reserved word, blank sheet).
- **GLTFLoader renames duplicate node names**: props' repeated `socket_grip_0` loads as `socket_grip_0_2` (and Blender .001 copies). Use `findSocket(root, base)` (exported from director.js) for every socket lookup; findNode falls back to it. Symptom: 'socket_grip_0 missing' although the glb has it.
- Pair carries in QUAD mode walk on all fours (`carry_quad` if authored, else quad_walk), with the load on their backs. `{carry, speed}` scales the pace. The biped carry_walk is only used without quad clips.
- character v0.5 (397453e, skeleton FROZEN): only the arm chain moved, and reared reach is now ~0.046 m. IK-authored arm clips rebake unchanged. Reference poses are in rat.js POSES (rear / rear_mouth / rear_reach).
- Resting objects are seated by their visual's lowest point (props food has its origin at the centre of mass). Cached per object/state; `seat: false` opts out; adopted props are untouched. Verified: tomatoes' bbox min = board top 0.962. Preview shadows (normalBias) can make them look slightly lifted.
- §23a pair carry: in QUAD mode `carry` uses `carry_pair` (reared waddle). The rats stand either side of the load at socket_carry_a/b (else its flanks), with paws IK'd to them via CREW paw overrides, and the load is held between them (`carried2`), clamped 4 mm above the counter when its sockets sit higher than the paws reach. Back-carry is gone.
- **§23a audit** `node tools/web/anim_audit.mjs [--step 3] [--dance 200,230] [--json out]` runs the director headless over the whole 720 s and reports ratRat, inProp, boneProp (paw/foot/head/nose in a prop box; held/crew tools and containers exempt), underFloor (deepest bone below its support), floating (resting objects off their surface), longLoop (>45 s single work clip), dance continuity, and director warnings. It exits 1 on any failure. The first run found the straight-line pair carry walking through the jars, fruit bowl, crock and wok. Pair carries now route the formation centre with clearance = carry span + RAT_R, and each rat follows an offset path, so the load turns with it.
- The chef's crate in props HEAD tops out at 0.937, below the range deck (0.955); the base `chef_crate` surface (0.962) was stale and has been removed. props is asked to fix the crate (the target after the wok raise is 0.987).
- **ground() from real geometry (§23a / engine check_scene):** a height grid (2 cm cells, up to 3 levels each) is rasterized from the up-facing triangles of every static mesh (kitchen + static props; rats, object holders, col_*, fx and glass excluded) at load, in ~80 ms. A raycast per cell took ~30 s. The surfaces table is now only a fallback. Rats stand exactly on the range deck, crate and board edges, and the sink basin is a hole. `cfg.heightGrid: false` disables it; `{x, z, cell}` sets the region.
- **Clumps:** homes relax to >= homeGap (0.11 m) apart with seeded facing jitter, and walk targets go through spaceOut() (rings of candidates away from where other rats stand), so arrivals never collapse onto one point. The engine showed 4 rats in a 1-column stack at x 0.326, because every target cleared to the same box edge. ratRadius is 0.034 for the chubby v2.
- **Branch hygiene:** never commit other tracks' assets. Merge integration (claude/awesome-galileo-81b9aw) to pick them up. A stale rat.glb/rat.js on this branch regressed the engine to the T-posed v1 rat.

## §23a/§23c wrap-up: lessons (lead)

**Bounds and geometry**
- **Never `Box3.setFromObject` a prop.** The engine parents 2 m FX quads (`fx_boil_bubbles`, `fx_steam`, `fx_flames`) under the pot and wok. Use `solidBox()` (exported from director.js). This bug put the pair-carry porters 2 m apart, and it made the wok's collision box 1.7 m wide.
- **Height grid levels.** With 3 levels per cell, the hood, shelves and ceiling pushed the range top out of the grid. It now keeps 6. `solidAbove(x,z,y0,y1)` reads the grid for "a raised block here" (the strip beside the range, the hob).
- **Other tracks move surfaces.** The kitchen made the range top flush at 0.92, but every hand-typed `at` still said 0.955. Places resolved as fallback, ref or offset now snap to the real surface under them. Sockets and stands stay exact. `placeCache` is cleared when the grid is built.
- **Some props meshes are open.** The tin-can stands have no lid face, so a ray falls inside and reads "float". Props need to cap them.

**Rats on supports**
- **Runtime support pass (`settleSupports`).** It runs after `separate()` and gathers all visible solid non-rat meshes from the scene, just as check_scene does. It refreshes this list every 0.25 s and skips it during `setTime` warm-up, because a full traversal 150× per seek made the probe 3× slower.
  - A flat, broad object (at least 10 cm a side and under 4.5 cm tall) under the root is stepped onto.
  - A small object is stepped out of, along the shortest side.
  - Small static clutter (the basil pot) is stepped out of as well.
  - A rat over an edge drops onto what is really underfoot, or moves to the nearest footing.
- **walk() snaps the target height upward only.** Stand tops (sponges, cans) are dynamic, so they aren't in the static grid, and lowering the target to the grid used to drop rats inside their steps.
- **`footing()`** moves walk targets and homes that are meant for the static surface to the nearest spot within 15 cm that is on it.

**Schedule**
- **Idle gaps.** `S.t` can be bumped to a step's start with no segment behind it. `addSeg` now fills the gap from the last segment's end. Before this fix, a rat with a first segment at t=4 sat at the world origin for t<4.

**Clips**
- **Biped manipulation clips on the quad rig.** pick_up stooped forward from fours and buried its head. The quad-native versions are reared: sit up, fold down with both paws to the counter, sit back up with the object at the chest.
- **Minimal-arc aims break near 180°.** A head aimed about 170° behind its rest direction rolls upside down (sleep). Keep absolute aims under about 150°, or turn the parent chain first.

**Size**
- **`anim_resample.py`** (in the build) removes linear keys that their neighbours reproduce within 1e-4, keeps every channel's first and last key, and de-duplicates identical accessors. Keys drop to 34% and the file from 12.6 to 6.3 MB. The exporter's `optimize_animation_size` stays off because it drops constant channels.

**Probe tooling**
- `tools/web/_probe.mjs` and `_eval.mjs` were scratch copies and are not committed. The gate is the engine's `tools/web/check_scene.mjs`. Every 10 s over 720 s takes about 40 min under swiftshader.
