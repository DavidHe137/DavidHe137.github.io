# Animation · household unit — agent notes (§22)

Clips in `tools/blender/anim_clips_household.py`; data in `content/scene/animation/household.json`;
review pages `tools/web/anim_household_sheet.html` (contact sheet that draws the clip's
`meta.station`) and `tools/web/anim_household_map.html` (top-down/front ortho map of kitchen+props
with labelled places; `?x=a,b&z=c,d&propsglb=...`).

## Roadblocks → workarounds
- **`tools/web/anim_sheet.html` is stale**: it calls `D.makeStandIns()`, which director.js no longer
  exports → the page never sets `__ready`. → The household sheet uses `D.standIn(type)` via a Proxy.
- **`rat.js` fur crashes on this branch's rat.glb** (`createFurShells`: no `uv`/`furlen` attribute) →
  review on the bare mesh (`model=` without `ratjs=`).
- **Tiny arms vs. a big head.** Shoulder (0.0165, 0.002, 0.095), wrist reach 0.038 + ~0.008 to the prop
  bone. Anything a rat works on must sit at ~0.05–0.10 m height within ~0.045 m in front of the body,
  i.e. right under the muzzle. Deep leans to reach lower drive the snout into the prop (first scrub put
  the head in the bowl). → Work zone ≤ rim height only where reachable; keep the head pitched up
  (neck −8, head −16) and let the eyes look down. Constants at the top of the module.
- **Two-handed grabs in front of the face collide with the snout** (door edge). → door_pull became a
  tandem heave on a pull-cord tied to the fridge handle (also cuter world-building).
- **Head-carry can't be hand-supported**: hands top out at ~0.133 m, head top ~0.17. tip_bin is a
  near-rim lift that rotates the bowl about the counter edge (reachable to ~40° tilt), not a head tip.
- **Plan-view curl on a pitched trunk:** with hips pitched forward ~68° (lying), a z-turn on the spine is
  a roll about the trunk axis (head looked sideways); use the side-bend (+y). The hips pitch also lifts
  the tail; cancel it in the tail base pitch (`SLEEP_TAIL[0] = −58`).
- **Fragment-only tasks compile after all base tasks** (they're appended), so a fragment task with
  `at: 0` for a rat that also has later base tasks runs after them (the nap ran at 1172 s). → put such
  behaviour in the roster idle (lead request) or in a replaced base task.
- **The recipe overruns the cycle**: base clean ended 695 s > 660; with the household tasks restock ends
  ~722 s. Lead asked to re-budget the cycle (~780 s).
- **Counter clutter vs. the meal ring:** prop_mug (0.13,−0.33) and prop_egg_bowl (0.42,−0.25) sit inside
  the ring around `eat_center` (0.30,−0.21); bread blocks base `sink_edge`; base `towel_bed` fallback is
  inside prop_compost → napper bed moved to `hh_towel_bed` (−0.25,−0.56).

## Techniques that worked
- Station geometry written to clip meta (`station: {kind: bowl|rope|glass|towel|cord|crumbs|load}`) so
  the sheet draws the right scenery with no per-clip page code.
- Analytic channels (`c.fn`) driven by an eased *phase* curve for circles (scrub) — speed varies without
  the corner hesitations of keyed circles.
- Tool frames for non-tools (compost bowl) via `tool_from_dir(o, up, fwd)`: holder +Y = up, +Z = fwd.
- Mirrored pair variants via a parameter (`tip_clip(name, s)`, `door_clip(name, back)`).

## Tuned values (current)
WASH_D 0.103 (near rim 4 cm ahead clears the belly); EAT_D 0.11, EAT_B_D 0.125; ROPE_EDGE 0.15;
GLASS 0.069; TIP: R 0.087, H 0.065, GAP 0.08, IN 0.02, NEAR 0.026, MAX 38°; DOOR_CORD 0.30 / H 0.11.

## Critic prompt (round 1, useful)
Blind, sheets only + SPEC §1–4/§18 + one-line intent per clip; scores W/C/T/A; flaws with frame, view,
fix; "be strict, no praise"; list of interpenetration/floating/dead-hold/symmetry checks. Round 1 (3
critics) scored everything 2–6. Consistent notes: arms-only acting (lock-still trunk), cord drawn
through bodies (sheet routing of the slack), `_b` partners are clones (need own timing/mechanics), no
visible counter-lean on loads, sleep reads as a face-down crawl, eat variants share one sit pose,
hands not on the tip_bin rim, snout through glass on lookout.

## Round 2 changes (after critics round 1)
- Rope/door: the "lean" was there in the data (~20° hips→head) but the forward-flexed big head hid it.
  → trunk as a straight board at 40° (+6 anchor, +4 haul), neck/head only +4..+10, feet far forward;
  measured hips→head lean ≈ 32° with `/tmp`-style check (solve_frame + print P[bone]) — do that
  numeric check before rendering, it is 10× faster than a sheet.
- Sheet rope/cord slack now leaves the rear fist past the right hip to the floor (critics read the
  old straight-back slack as "the cord goes through the body"). The anchor's twine is drawn level
  from the front rat's fists (ROPE_H_B).
- Sleep is side-lying (hips roll +78°, spine flex = C-curl in the ground plane), IK feet tucked.
  Known gap: the runtime verlet tail drapes straight regardless of the clip's curl.
- `_b` partners get their own mechanics: door_pull_b plops on its rump at the pop; tip_bin_b reacts 3
  frames late and squats deeper; rope anchor has a level waist-height twine and deeper lean.
- eat variants now differ in the sit: eat = haunches (knees up), eat_b = side-saddle, eat_c = legs
  out, leaning back on one paw for the belly pat; no clip puts the face in the bowl.

## §20b pivot (rats are quadrupeds) — household rewrite
- All upright clips were replaced. The module now builds every clip as a per-frame pose function
  (`drive(c, fn)`, memoised per frame) on top of the lead's `anim_clips_quad.reared_keys` /
  `fours_keys` / `reared_aims` / `fours_aims`, with absolute `aim.<bone>` posture and
  `handaim.<s>` paw directions. All geometry comes from `L.CURRENT_REST` (rig v2: shoulder 0.033,
  hip 0.040, eye 0.056, reared paws ~0.085 high about 3 cm in front of the chest).
- Bake with `--rig assets/build/ext/rat_v2.glb --units quad,household` (my clips import
  anim_clips_quad, so the quad unit must be in the build). 18 clips bake in ~45 s.
- Reared: eat, eat_b, eat_c, dry, lookout, rope_lower/haul(+_b). Fours: scrub (inside the bowl,
  sponge under the front paws), sweep and tip_bin (shove gaits with rootSpeed, for the director's
  `push` step), door_pull(+_b)/door_hold(+_b) (cord in the teeth, scrabbling back; meta.doorOpen is
  [[t, rad]] for the `drive` step), sleep (C-curl via yawed spine aims in the ground plane), wake.
- The sheet page reads `[[t, rad]]` doorOpen, draws `tub` (washer in the bowl), `pushload`, and puts
  the cord end at the jaw for the mouth-pull clips.
- Fragment v2: ropes (sugar twine from the jar's socket_rope_anchor over hh_rope_edge, and the fridge
  cord from socket_fridge_handle_low_l), push steps (brush, compost), drive on fridge_door_l, move
  {arc:0} for the jar, staggered gather (wait 0.35·(i mod 8) s), 22 seats around eat_center (8 inner
  at 0.105 from the nearest bowl, 14 outer on an ellipse rx 0.37 rz 0.20, the front-edge seats
  dropped), and wash/clean/restock as parallel tasks after eat. Loop ends ~475 s (cycle 720).
- Front-row tails hung over the counter edge with eat_center at z −0.20 → moved to z −0.27.

## Quad round 1 critics → fixes (rig v2.1)
- Measure before staging (geo check: solve_frame + posed_points). v2.1 reared: chest ~1.5 cm BEHIND the
  root, paws ~1 cm ahead at z 0.083, nose 2.2 cm ahead at z 0.105. Fours: nose 7.3 cm ahead, z 0.044.
  → lookout GLASS 0.03 (was 0.05: paws never reached), tip_bin bowl placed from the measured nose at
  the shove frame (meta.pushDist), scrub restaged reared over the rim (the rat is longer than the bowl).
- **rig.js foot planting broke the reared tiptoe lookout** (feet lock on contact, then the body pulled
  apart from f180): `off=feet` in the sheet proved it. → `noPlant` on every reared station clip (the
  feet never step). Reported to the lead.
- Negative `dz` on fours clips laid the belly on the counter (legs buried) → keep dz ≥ 0 on fours.
- Rope "teddy-bear sit": hips dropped and the reared_aims lean summed to ~vertical → hips up, lean0 −28/−32.
- Ears turned edge-on read as fins → ear turn clamped to ±5°.
- Sheet: pushload station is in Blender coords (y negative = ahead), like the other stations.

## Timing pass (720 s cycle)
- Meal is 25 s. Crew rats (washer, dryer, sweeper, porters, chopper, whisker, blancher) eat 5–12 s inside their own cleanup tasks (after: gather), so cleanup overlaps the meal tail.
- Wash and dry run 1 loop each. Director run: gather 529, eat 554, restock 565, restock_b 563, clean 572, wash 596.
- Wash is held up by two-rat carry_walk at ~0.1 m/s: plates (x 1.77) → sink (x −1.28) is 18 s, and the return is 31 s. A `speed` option on carry steps (not in director.js yet; requested from the lead) would bring it to ~575.
- Debug trick: copy tools/shoot.mjs to a temp file with `page.evaluate(process.env.EVAL)` and dump `__director.schedule.segments[rat]` / `.objects[obj]` to see per-step times.
