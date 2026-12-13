# Animation, wok unit: agent notes (§22)

> **§20b pivot (01:10):** the rats are now chubby quadrupeds that rear up to work (rig v2, character af232c7). The upright v1 clips and their audit/vessel findings below are kept for history, but the numbers (4.4 cm reach, muzzle over the chest) are from the OLD rig. The v2 rough pass is in `anim_clips_wok.py`: reared clips plus crews.
> v2 measurements: reared paws z 0.085 at f +0.016 from the root, arm reach ~3 cm, nose z ~0.10, toes f 0.035, chest f −0.028. The wok rim (crate + 0.070) sits just under the reared paws, so rats rest their paws on the rim and lean in.
> The v2 module imports `Body/paws/ears/twitch/setup/Q_tool` from anim_clips_eggs; I asked the lead to hoist them into anim_common.

Owner: `claude/kitchen-animation-wok` (a sub-session of the animation track). Files: `tools/blender/anim_clips_wok.py`, `content/scene/animation/wok.json`, `tools/web/anim_wok_sheet.html`, `docs/shots/animation/wok/`.

## Station geometry (measured from props.glb on claude/kitchen-props @ 9206251)
- Wok `prop_wok`: origin on the grate at y 0.955, R 0.14, depth 0.075, flat-bottom radius 0.055, wall z = depth·s^1.7 (props_cook.build_wok), rim at y 1.031. The long handle points away from the chef and toward the camera; the helper loop is out of the chef's reach.
- Crate `stand_chef`: top y 0.962 (`socket_stand_top`), x 0.975..1.085, z −0.246..−0.094. The base place fallback `wok_crate.at` y 1.02 is wrong. The crate's front edge is 5 mm from the wok rim.
- Chef root (place `wok_crate` = stand + [0.01, 0, 0.025]): wok centre 0.19 ahead, rim 0.05 ahead at 0.069 above the feet, wok origin 0.007 below the feet. The rim is chest-high, so the chef leans over it.
- Taster on the crate's back half (`crate_taster`): wok 0.21 ahead. Rats are 0.058 wide, so two fit side by side on the 0.152-long crate with ~7 cm between centres.
- rat.glb rest (Blender axes): upper_arm head (±0.0165, 0.002, 0.095); upper arm 0.0195 and forearm 0.0185 give 0.038 to the wrist plus 0.0055 to the prop bone, about 0.044 of reach. Body front: belly 0.0235 at z 0.05, chest 0.02 at z 0.07; muzzle front 0.076 at z 0.12. The head bone sits at z 0.114 and drops about 1 cm with a 20° lean.

## Roadblocks and workarounds
- **Grip offsets live in the tool's `tq` frame, not the object frame.** The object frame is `tq @ TOOL_F0`, a half turn about Z, so object-local (x, y, z) is tq-local (−x, −y, z). My first vessel clips put both hands on the wrong sides (66 mm grip errors). → `vgrip()` converts from object-local and root azimuth. Applies to any tool or vessel grip.
- **What `tool_from_dir`/`tool_q(d, hint)` gives:** the exported object frame has +Y = d and +Z ≈ hint, and three.js holder axes equal those (verified numerically against the director's sampleTool composition). For a vessel stand-in (+Y up), pass d = the vessel's up and hint = its front.
- **`Quaternion((1,0,0), +θ)` tips +Z toward −Y (forward).** I had the sign backwards once.
- **The muzzle sits over anything held at the chest.** With 4.4 cm arms, a vessel can't be held in front of the muzzle, and tipping it forward raises its back rim into the skull. → Vessels pour off their front-LEFT lip (`POUR_YAW` 40°), so the high side rises beside the right cheek, with a chin-up head. The ramekin is tipped one-handed from beside the right cheek, with the left hand braced on the rim.
- **Feasible vessel sizes for this rig:** ramekin r ≈ 0.022, pouring bowl r ≈ 0.027 at most. The prop egg bowl (r 0.07) can't be poured by one rat; reported to the lead. Plates (r 0.06) are held by the near edge, cantilevered.
- **A spoon held one-handed at the right side:** a steep spoon puts its handle end (3.6 cm behind the grip) at eye level, which reads as poking the eye in profile. A low grip makes the shaft cut through the rim. → grip ≈ (f 0.04–0.06, l −0.034..−0.044, z 0.08–0.09), with the bowl working the near slope (12–15 cm ahead).
- **rat.js `createRat` crashes in fur.js with the committed rat.glb** (the body has no uv/furlen). → The sheet passes `fur:false` (`&fur=1` turns it on).
- **anim_sheet.html calls `D.makeStandIns()`**, which director.js doesn't export. → Use `tools/web/anim_wok_sheet.html`.
- **Base data:** `sugar_landing` lies inside the ice bath (prop_ice_bath at (0.8, −0.4), R 0.1). The seasoner takes from `sugar_take` (landing + 7 cm in z).
- **Director limits I asked the lead about:** tool frames for 'both'-held objects; nested `state_*` nodes; `give` across a height step; fragment `surfaces`; dish/egg_bowl stand-in sizes; a `move` `arc` height (tomatoes and eggs must clear the 11 cm rim).

## Techniques that worked
- **Audit inside the clip module** (`blender -b -P tools/blender/anim_clips_wok.py -- --audit [--only a,b]`): per clip it reports the max grip error (hand vs tool grip), IK misses on root-space arms, spoon-bowl height over the wok surface (contact = BOWL_CLEAR), spoon-shaft and vessel clearance from the wok wall and rim, held-object clearance from body spheres (skull, muzzle, nose, chest, belly), and belly vs rim. It was much faster than render-and-look for reach and penetration. The sphere letter in `body=…@<frame><h|m|n|c|o>` names the collider.
- **Key the vessel's front lip plus tilt, not its base.** A vessel tips about its lip, so the lip is what has to clear the rim.
- **Spoon = bowl path on the real wok surface plus a hand guide.** `wok_z()` gives the inner-surface height, the bowl hugs it (contact) on pushes and lifts on returns, and the tool origin is the bowl minus 0.11 along (bowl − guide).
- **The station sheet** stages the rat at a wok.json place with the whole props.glb transformed into its root space, so the wok, crate and neighbours are the real geometry. `&held=type:state&heldscale=s` previews stand-in sizes.

## Tuned values
- Stir: 44 frames, two strokes fanning left then right. Push 11 f (ease, contact), lift 3 f, return 8 f (fast). The hips lead by ~3 f; lags: spine 1–1.5, chest 2.5, neck 3.5, head 4.5.
- Fold: 60 f. The roll of the spoon's concave face goes 0 → 150° through the turn-over.
- Pour: tilt to 64° max with two shakes. Ramekin 46–52°. Flick upright in 4 frames, overshoot −8°.
- Taste: 132 f, shared beat constants `TASTE_IN` 62 and `TASTE_VERDICT` 92 with chef_react. The hand slides 4.5 cm up the handle (`grip.R`) so the bowl can reach the mouth.
- The slide_out release is at frame 58 (`SLIDE_RELEASE`). wok_plate_catch lands it at +15 (a 0.5 s arc).

## Critic prompts
Three blind critics (subagents) each get only `spec_1-4_18.md` (SPEC §1–4 + §18), a one-line-per-clip intent list, and the 14 sheets (8 frames × side / high front-left / front, 1600 px wide). The prompt asks for W/C/T/A 1–10 per clip (8 = ship), the 2–4 worst flaws with frame, view and fix, under ~1200 words, "be strict". They should be told what is a stand-in and that tail/ears/breathing are runtime. The intent list matters: without it the pours were judged as "drinking".

## Review log
- **Round 1 (sheets r2, fd97ca4 + fixes): scores 2–5 everywhere.** All three critics found the same problems:
  1. The head drooped over the wok, muzzle below the rim. → Lean from the hips with the head up (neck −12, head −20 on the spoon clips), plus a `snout` audit check.
  2. Bodies were static while the arms worked. → Bigger hip-led strokes, and a fold press that sinks 7 mm and holds 6 f.
  3. Vessels at the chin read as drinking. Partly unavoidable with this rig: see the vessel notes.
  4. Sheet artefacts read as object-permanence bugs: the egg sat on the plate from frame 0, the stand-in fill discs tilted with their vessels, and the seasoner stood in the ice bath (the base `sugar_landing`). → The sheet's `rider=` follows the clip events. Vessels are shown empty, there is a jar proxy, and per-clip cameras avoid the kettle and the washboard.

## v2 (quadruped) — what worked
- **Contact by construction** (`Rig` + `Work` in anim_clips_wok.py): per frame, solve the body pose (a temp clip through `solve_frame`, cached), clamp each paw's wanted palm contact to `REACH_K` (0.95) × the measured front leg from its shoulder, and build the tool from the clamped paws. The paw-to-tool error is then 0 by definition. The audit's `short` (how far the wish was out of reach) becomes a staging metric, not a visual bug. The v2 blind round before this flagged floating props on nearly every clip.
- **Spoon from paws** (`spoon_from_paws`): the line goes from the paw midpoint toward a desired bowl target, re-pitched iteratively so the bowl sits `BOWL_CLEAR` above the wok surface. Stage it diagonally: paws at the rat's right (l −0.016), aim across (+0.055), lean ~18, head up +16..22, head turned left ~30. The butt end then passes beside the right cheek instead of under the chin.
- **On v2 the head sits over the paws.** At a 34° lean the skull is at paw height, so any tool held at the paws passes the face unless the lean stays ~18–24 and the head pitches up.
- **The v1 crate height rule (rim = crate + 0.07, the upright chest) is wrong for v2.** The reared paws are at ~0.085, so a rim only 1.5 cm below them leaves no room for a spoon to dip in without crossing the rim or the face. Requested: crate top = rim − 0.045 (`CRATE_RAISE` = 0.025). The sheet previews it with `&raise=0.025`.
- **Big vessels:** a 14 cm egg bowl can't be lifted by rats with ~3 cm reach. Its foot rests on the near rim (`bowl_on_rim`) and the crew tips it about that contact, paws on its near wall at the height closest to a comfortable paw spot. Mind the lateral sign: `bowl_wall` lat + = the rat's right.
- **Small dishes and plates** are held by the NEAR rim between the paws and tip forward about it (`vessel_frame`). If the paws are low, cap the tilt (`DISH_TILT_K`) so the far lip doesn't cut the wok wall.
- **Tuned values:** STIR_LEAN/HEAD/HYAW = 18/22/36 → final 18/22(16 base)/30; DISH 16/18/24, tilt ×0.65; reared feet tucked +8 mm (`FEET_BACK`). Critics called the default reared feet "seal-like".
- **Review traps:** partner sheets show no tool (the paws are IK'd at runtime), so tell critics. Cameras: the kettle blocks the seasoner's side view, so use `other`; behind the wok, use side/other/top. Copy blocks of absolute pose values carefully when you change a base pose: the sniff pulses were absolute head angles and broke when the base pitch moved.

## v2.2 (character v0.5): round-2 critics and fixes
- **Round 2 (v2.1 sheets, pre-v0.5 rig): 3–7, no clip at 8.** Shared notes: paws float short of the wok rim (hold, sniff); head in the egg bowl (pour); the seasoner stands in the ice bath (jar); torsos still while the arms work; landings collapse into a rump-sit; wok_tip is a copy of wok_oil; chef_react is flat; contents never drain.
- **Measure the actual gap first, from the browser.** `anim_wok_sheet.html?probe=1` prints hand.L in root space per frame (mm). It matched the Blender audit exactly. The floating paws were a *staging* error: at lean 40 the shoulder sits (fwd 0.012, z 0.071) and the rim (0.048, 0.044) is 4.5 cm away, beyond the 3.4 cm reach. Fix: **WOK 0.188 → 0.176** (both crate spots 1.2 cm toward the wok; the crate front edge still has ~3 cm spare). The `short` on hold/stir/fold dropped from 5–19 mm to 0–3 mm.
- **Crate raise on v0.5, re-measured: still 25 mm.** At 0/10/20 mm the vessel-over-wok clips cut the wok by 20/10/1.5 mm. The binding factor is shoulder height against the rim, not reach.
- **The sheet must show the real props.** There is no `dyn_egg_bowl`, so the sheet drew the 4.5 cm `standIn`, while the game adopts `prop_egg_bowl` (r 0.0705, h 0.062, origin at the base centre, +Y up). The sheet now falls back to `prop_<type>` (with its state child) before the stand-in. Check `dyn_`/`prop_` names whenever a held object looks off by a constant.
- **Pour v2.2:** the bowl is held low between the two rats (near rim at fwd 0.038, z 0.078, lat ±0.035). It tips about the rim's cross axis (`POUR_PIV = (H, 0)`), so the near rim lifts as the far lip drops, to 17° max. Paws sit on the near rim at x = 0.004/0.020 (toward the bowl centre), and the bowl follows the clamped paws. The pivot search (`dbg_pivot.py`) showed that tipping about the near rim swings the bowl's foot back through the wok rim; any pivot puts the near rim beyond reach past ~20°.
- **Base staging bugs found:** `sugar_landing` sits inside `prop_ice_bath` (x 0.696..0.904, z −0.504..−0.296), so wok.json overrides it to (1.0, 0.92, −0.42) and adds `sugar_take` (1.0, 0.92, −0.345). The jar is 0.121 tall: upright it can't be reached, so pinch_take_jar is authored for the jar on its side, mouth toward the rat. That needs the lead (orientation and lid). `season_spot` puts the seasoner into the ice bath, so the fragment uses its own `salt_take` (0.945, 0.92, −0.478).
- **Acting passes:** stir pushes from the haunches (pelvis down 8 mm and forward 10 mm, head 2 f late, tail braced) with a larger stroke (near 0.096 → far 0.162, fan 0.026). The dish clips sit back against the load. wok_tip gets four raps with body jolts, its own head side and a roll. chef_react is a squash → toe-rise take with paws flung open, a bounce, a wiggle and a nod (96 f). wok_pinch has a short hop (~9 f air) and lands with the trunk pitched forward and the haunches folded. taste_lead chokes up the handle 2.4 cm behind the bowl and brings the bowl to the lips; the audit `head` check flags this sip by design.
- **Still for the director/props:** draining fills on `drained`, and the sugar jar lying on its side.
- **Round 3 (v7): 3–7, still no 8s.** New: the spoon butt clips the neck and cheek (stir, fold); the plate held at wok_side cuts into the wok body; the taste spoon goes into the muzzle; the sugar jar lid overlaps the rat; partner sheets show chin paws.
- **Fixes (210b0ba+):**
  - `gripLocal` on every crew lead clip (`crew_grips`). For vessels, the lead's paws are mirrored across the partner gap and projected onto the rim; for the spoon, the mean handle parameter nearest the mirrored paws. Holder-local = `(E(t6) @ TOOL_F0)^-1 (w − pos)`.
  - The audit gained `body` (hand/forearm/chest/spine/neck proxies vs the wok rim and surface) and `spoon_body` (spoon vs neck/chest/shoulders) checks.
  - `STIR_PAW` (−0.028, 0.020): the sweep showed this is the only setting where stir, fold and slide all clear the neck and shoulders.
  - `wok_side` offset is now (−0.06, 0, −0.12): the held plate was cutting the wok's outer wall.
  - Rim paws +3.5 mm.
- **Sheet gotcha:** `held=prop_X` adopts the real props node. Plain type names stay standIns, as in the game for objects without `node`. The pour sheet uses `held=prop_egg_bowl:beaten`.
