# Director v2 (phase 2, SPEC §24): notes

Branch `claude/kitchen-v2-director`. Owns `content/scene/animation.json` (+ fragments), `src/characters/director.js`, `rig.js`, `rat.js`, `docs/contracts/animation.md`.

## What changed and why
- **Roster 25 → 16 (§24a).** Cut: reader, washer, dryer, napper, sweeper, lookout, rope_1, rope_2, and whisker (merged: cracker_1 now leads the beat with the seasoner, and does the wok hand-ups the whisker did).
  - Their jobs: washing bowl_1 → scallion_wash + peeler_1; compost to bin → peeler_2 + porter_a (crumb sweeping dropped); bowl_3 restock → scallion_cut + blancher.
  - The sugar jar no longer rides the rope: the object starts at `sugar_landing` on the counter (`objects[].at`), the empty `sugar` task is kept only because `season_taste` lists it in `after`. The `sugar_twine` rope is removed; `fridge_cord` stays.
  - Hovered-poster look-at (`setLookTarget`) went to the reader; it now goes to `cfg.userLookRat` or the first roster rat.
- **Parallel mise en place (§24b).** Three tracks start at t = 0: the pot crew (noodle_cook + blancher fill and carry the pot; was the porters), the porters (fridge → eggs, scallions), the scorer + chopper (fetch their own tomatoes from the fruit bowl; was porter_b after the eggs). The tomato carries to the stage moved out of `blanch` into `stage_tomatoes` (after `score`), so the blancher starts as soon as the pot is on.
  - Effect on the critical path: plate 554 → 460 s, last task 627 → 515 s. Cycle 720 → 535 s.
- **Plan-time gap fill (director `FILL`, cfg.fill = {min, beat}).** After compile, every run of static segments (idle gaps, waits, syncs, the end-of-cycle rest) longer than `min` (6 s) is rewritten in place into beats: watch (fours/reared idle + rig look-at at the nearest busy rat, front cone first), then a move (rear_up → reared_idle look / sniff → settle, or look_around), alternating. Same position, same yaw, same posture at both ends of the run, so it cannot add clipping; a rat with something in its paws only watches. Fill segments carry `fill: true` in `schedule.segments`.
  - No runtime cost beyond more LOOK entries and segments (binary-searched).

## Measuring
- `node tools/web/busy_table.mjs --out docs/shots/director/busy.json --md docs/shots/director/busy.md` (≈1 min, SwiftShader). Static = idle segments or fours_idle/idle/reared_idle/idle_breathe. Work = authored recipe acts and walks; fill = the plan-time beats.

## Gotchas
- `runTask` warns on an `after` id that no longer exists (startOf filters unknown ids, runTask does not). Keep an empty task rather than deleting an id other fragments depend on.
- Fragments replace base tasks by id; the household fragment's `open_fridge` overrides the base one (it carries the door drive). Edit the fragment.
- `postureOf(clip)` defaults to "reared" for clips without meta posture (idle, sniff, look_around) when the library is quadruped. A fill must end in the posture the run started in, or the next authored act's rear_up/settle (inserted at compile time) is wrong.
- JSON fragments have different formatting (tomato.json is ASCII-escaped, no trailing newline). Round-trip with the same `json.dumps` options to keep diffs small.

## Bake stage 1 (SPEC §25d)
- **What is baked:** only the root *corrections* from the runtime passes (separation + support settle), not whole roots or clip ids. Clips, times, objects and look-ats are already a pure function of t from the compiled schedule, so baking them would only duplicate data (16 rats × 535 s × 10 Hz of full roots would be ~700 KB; the sparse corrections are ~125 KB).
- **Rate limit = no teleports.** Sampling the runtime passes showed 1–3 frame shoves of 10–45 cm: a walk path crossing a small object, or the edge-footing search jumping to the nearest footing. Live, those were pops. Offline we look ahead: forward and backward clamp to 0.25 m/s, so a shove becomes a small eased lean-aside. About 550 frames per cycle get smoothed; the list is in the bake report (`smoothedAt`). The real fix is routing around small objects at plan time (next time).
- **Fingerprint:** FNV over the compiled segments (t0, t1, p) + CYCLE. Props or kitchen moving a socket changes the compiled places, so the bake goes stale automatically and falls back to the runtime path; re-run the bake.
- Perf (SwiftShader, CPU): director frame 4.03 → 3.11 ms with the bake (no raycasts).
- Bake time ~75 s: `d.bake.sample(t)` evaluates without warm-up (the passes are stateless), 200 frames per `page.evaluate`.

## Tool rest poses (§24c, found by looking at shots)
- Tools lay flat at the grip point, so a spider's basket (all at one end, ~5 cm deep) sank 4.5 cm into the counter. The edge test assumed a tool centred on its grip and passed tools whose basket hung past the counter edge. Both are fixed: the director computes the laid-flat solid box per candidate yaw, seats the tool on its lowest point and checks the whole footprint against the height grid. This runs once per rest interval, so it is cheap.
- `put` used the rat's facing as the rest yaw, so the same tool rested at different angles each time and popped at the cycle wrap. Now a place with `yaw` wins.
- Socket-resolved rest places (`socket_rest_spider`, z -0.07) sat too close to the edge for a 0.29 m tool; the place now uses explicit coordinates.

## Poke layer (§25f)
- Built entirely over the playback: a reaction is just one more clip layer with a crossfade weight, plus a face override and look-at. The root is never touched, so no new clipping. Body clips are suppressed while holding, in a crew, walking or hopping (head and face only).
- The engine's picking should call `director.poke(director.ratOf(hit.object), hit.point)` on a click that wasn't a drag.

## Known / next time
- Rat-rat "overlaps" in the bake report (~35 samples at 2 Hz) are mostly authored hand-ups: a counter rat hands up to a crate rat 6 cm higher and the roots meet by design. Others are crack/whisk crew partners. Let the mesh-level audit decide.
- Work share is ~26% per rat; the rest is fill. More real work needs more recipe content (e.g. the noodle cook stirring the water while it heats, the seasoner tasting), which means new clips.
- Objects reset at the cycle wrap (eggs in the bin back into the carton). This is pre-existing and needs a restock act or a hidden reset moment.
- `check_scene.mjs` float/sunk flags on stands and on held tomatoes look partly like checker artefacts: its ray hits held objects and open-top stands. Superseded by QA's audit.mjs.

## QA rounds 1-2 (audit.mjs, geo phase, high-confidence samples)
- c0e4e48 (QA) 10089 → r1 8926 → r2 7868 (rat_prop 2816 → 1685; rat_rat 425 → 332). Re-run with `node tools/web/audit.mjs --root <checkout> --label x --phases geo` from a QA worktree (~6.5 min).
- Planning bugs found (all pre-existing, all in standoff/walk): reach-from-rim searched from the rat (carton "reached" 1.8 m, plater 3 m); the range top has grid holes between grates that read as the oven rack (0.71), and the plater hopped in, walked under the range and hopped up inside the fridge; clearSpot/spaceOut could throw a walk target > 1 m (taster from a crate hand-up into the backsplash). Fixed in standoff (approach around the object, on the rat's or counter level) and walk (keep the intended level; ignore nudges > 25 cm).
- A check worth keeping: scan `schedule.segments` for compiled roots with y < 0.88 or z < -0.6 (under the counter / in the backsplash). It finds these in a second, before any audit.
- Open: eggs/skins mingling inside the compost bowl and tomatoes in the wok (contents of one vessel; asked QA to allowlist); compost bowl 17 mm into the counter lip; long chopsticks 8 mm into the range trim; knife 8 mm above the board; some hand-up / crew-partner rat_rat proximity.

## Lean render path (§25c) and the plan
- Under `?render=lean` the rats stood elsewhere: the plan was compiled from render geometry (a height grid rasterised from the loaded meshes, obstacle boxes, socket/stand positions). The lean kitchen also has a mesh at y 3.0 over everything, so `ground(x, z)` read 3.0. With a different compile, the bake fingerprint differed, the bake was rejected, and the runtime passes ran.
- Fix: the bake writes `animation.collision.bin` (grid + surfaces + obstacles + resolved places) from the full scene, and the director plans on that file on every path. The fingerprint is now the plan's inputs. Full vs lean: identical compiled roots (≤ 10 ms timing rounding), same bake active.
- Side benefit: no height-grid rasterisation at load (it scanned every static mesh).
- Layout call (orchestrator): the plating spider stands upright in the noodle pot (an `in` object follows the vessel's rotation; slot y 0.07 so the handle rests on the bottom). It rides the pot sink → burner and is taken out for the stir, and porter_b puts it back in the pot at restock, so start and end match. Serving-bowl carries are two-rat carries (porter_b + porter_a). That delays the drain, so the cycle is now 600 s.
- Last pass (orchestrator list on 59fdaf4):
  - **Dance parking:** `dropSpot` searches 6–10 cm around the rat for a spot on its own support, clear of prop boxes, resting objects, other rats' frozen spots and other parked items. Parked tools lie flat, rotated until the footprint is on the support. Everything sits on its lowest point. Two-rat carries (`carried2`/`front`) are parked too.
  - **Plating spider:** stays in the pot until the stir, then is laid at its plating spot.
  - **Real support:** the baked support pass now raycasts the rendered scene, and a root over rendered geometry up to 16 cm lower steps down (stand tops exempt). The height grid had levels nothing renders (`kitchen_cabinets_22`'s low shelf board isn't in the lean kitchen; a phantom 1.014 level near the score station).
  - Still open: the chef's thigh passes through bowl_1 when walking home after eating (t ~514). Routing ignores serving bowls because only `col_*` props are blockers.
- Pass on cbcc36d's QA list:
  - **Routing:** walk paths go around loose resting objects (`looseBlockers`: footprint from each object's solid box; tools and food under 3 cm left out). Destinations aren't nudged by them.
  - **Dance clearance:** while dancing, head, root and tail points are pushed out of resting objects, parked items and prop boxes (`danceClear`).
  - **Spider and chopper:** the plating spider goes back in the pot right after the last scoop. The chopper's home and rest are pinned (`inside`) 5 cm off the letterboard.
  - **Hand-up area:** scallion_cut leaves it after its dish is down.
  - **Dish rack:** bowls lift onto the rack wire (≤ 7 cm).
  - **Station-pose allowlist** as schedule selectors: contracts/animation.md.
  - Remember: **places come from the collision file** when it exists, so a place edit only takes effect after `node tools/bake_cycle.mjs`. `tools/web/director_probe.mjs` evaluates a function against the live director, for quick checks.
  - Open: the blancher's scoop spot is inside the kettle's collision box (thigh into the kettle t~124–130; needs the blanch station re-authored). The salt "floats 44 mm" from t=0 at its props position (adopted props node, not seated); props/QA to check.
- **Blanch station vs the kettle** (not fixed): the stage spots and scoop spots (`stage_1..3`, `scoop_1..3`) and the spider rest (`pot_front`) all sit inside the kettle body (x 1.085–1.375, z -0.615..-0.325, back-left burner). The kettle is a baked prop, so it can't move.
  - I tried moving the station to the free front-right burner: stage on the grate at z -0.20, scoop from the front deck strip at z -0.02 facing back.
  - It needs iteration with shots. The rest-pose search still laid the spider across the kettle, the scoop reached past the deck's front edge, and the timeline slipped 24 s. Reverted.
  - Next time: re-author with `tools/web/anim_tomato_sheet.html` and check every step against the kettle box.
- **Salt cellar:** the adopted `prop_salt` has 0 of 4 meshes visible under `obj_salt`; sugar jar, egg bowl, compost and pot are visible. The salt the viewer sees is a static copy (engine batch?), so it never moves with the seasoner, and its 44 mm float is that copy's props position. `seat: true` (data) opts an adopted node into lowest-point seating, for when it renders.
- **Lean as default** (integration 21536b8):
  - `tools/bake_cycle.mjs` pins `?render=full`, because the collision must come from the full scene.
  - Cloning a prop template threw "Converting circular structure to JSON": `Object3D.clone` JSON-copies `userData`, and engine batching leaves object references there. The director clones through `safeClone`, which sets object-valued `userData` aside.
- **test_dance_edges:**
  - Run with `--rats 16`. A partial roster leaves half the jobs unstaffed (porters, plater, noodle cook), and the scurry gait (~0.8 m/s = 2.8 cm/frame at 30 fps) trips its 2 cm limit.
  - The bake fingerprint now includes the built roster, so a partial roster runs the unbaked path, which eases its corrections at 0.25 m/s.
- **Checkout gotcha:** after a container re-clone the checkout was on the integration branch, and two commits were pushed there. Always `git status -sb` before pushing.
- **Kettle moved** (orchestrator call; the station move didn't converge): `prop_kettle` is a director object placed at `kettle_home` on the fridge top (2.5, 1.84, -0.35; 63 cm clearance under the cabinet). No counter or stove spot is clear of the rats' paths for a 29 cm kettle: the front-right burner sits under the wok handle (wok mesh to x 1.596).
  - props.js (minimal edit, noted there): `prop_kettle` added to `MOVABLE` and removed from `DRESSING`, or a static copy stays merged on the burner.
  - Rebaked: the collision grid now reads the grate (0.947) at the old spot.
  - Caveat: the full path's lightmap still has the kettle's baked shadow on the back-left burner.
- Final pass (a0b489b QA top 5):
  - Dance roots snap onto the real support (the chef floated at crate height over the plate). The clearance circles are +3 cm for flanks and thighs.
  - The blancher rests on the free right deck strip (was wedged between the sugar jar and the oil).
  - The empty carton is cleared to (-0.55, -0.45) after cracking.
  - The used scallion dish stacks into the used egg bowl (it lay inside the crate footprint).
  - scallion_cut's eat seat is 15 cm from the seasoner.
  - Twice now, an inline `//` comment swallowed the rest of a one-line statement. Run `node --check` on a copy of director.js before committing.

## Gate round 3 (on 7df918f)

Self-audit: QA's tools/web/audit.mjs (worktree of claude/kitchen-v2-qa) with `--root <this checkout> --phases geo --step 3`
runs the whole 700 s cycle in ~100 s. HEAD 7df918f: 306 episode failures at step 3 -> 232 here.

- Hob: the grate pans between the bars are no support (QA's 5-ray float). Nobody stands on the hob any more except
  on real tops: `cfg.hobLane` routes every left-counter <-> right-deck walk over the left frame bar (0.955) and the
  range's back ledge (1.01, z -0.59..-0.64) to the right deck. Blanch re-laid: the spider scoops the scored tomatoes
  where they lie (score station, from the west, 1-2-3), the blancher crosses by the lane to the dip stand, hops down
  to `stand_off`, crosses back and tips each tomato into the ice bath itself; the ice runner fishes it out. No hob
  staging (stage_tomatoes now only sends the crews to their rests). Spider rest on the free right deck.
- Rats are capsules in the separation pass (root +-5 cm along the heading, r 2.9 cm), not discs; paw hand-overs
  (give/take) are exempt. rat x rat 74 -> 43.
- No `sniff` beats (fill, held fill, poke level 3): the clip puts the shoulders 6 mm over the counter, the upper arm
  17 mm through it (38 QA episodes). look_around instead.
- Held clearance: a held thing (not a wielded tool clip) is lifted so its box never dips into the support under it.
- Board: rats on a cutting-board spot stand on it (snap and settle search 4.5 cm up; the board is 3.8 cm).
- No root jumps > 2 cm per 1/30 s (test_dance_edges --rats 16): walks capped at 0.42 m/s (clip time follows the
  distance, no foot slide), hops eased with an airborne window that widens with the hop, bake corrections eased
  at 0.1 m/s, and only the hop the break froze is landed during the dance (one starting in the exit fade jumped).
  Crowded rats (no room at their frozen spot) dance `dance_rear_sway` in place instead of an idle.
- Cycle 700 s (the blancher's lane trips added ~45 s to the serial recipe).

## Round 6: generic contact resolver (bake)

`resolveContacts(t)` runs on the bake's sampling page only (`?resolve=1`, set by tools/bake_cycle.mjs), twice per
frame after the support settle, then a re-settle. Each rat is posed from its clips (`rig.poseOnly()`, no IK/sim) and
tested as 10 bone spheres (head, nose, spine_01/02, hips, thighs, upper arms, tail_01) against the BVH of every
visible solid mesh (statics + resting objects; small food/tools skipped while the rat acts), then rat x rat on the
same spheres (give/take exempt, push split by mobility). Pushes are horizontal, capped 5 cm, rejected when they leave
the rat's level (the sink), ignore the support under a sphere, and are eased by the bake (0.13 m/s). Self-audit
(geo, step 3): 212 -> 155. Blancher home moved off the new cookbooks.

## Re-bake fix + seasoner (2026-12-17)

- **Re-baking was silently broken by the touch-up layer.** `bakeSample` runs the full `evaluate`, which applied
  `touchups.json` after the runtime passes, so every re-bake since c5408df baked the touch-ups into the correction and
  playback applied them a second time. Re-baking an unchanged HEAD went 328084 -> 353852 bytes and the QA gate (geo,
  step 3) 89 -> 180. → *Touch-ups are skipped on the bake's sampling page (`?resolve=1`).* With that, re-baking HEAD
  reproduces the committed bake byte for byte (gate 89). → Any future re-bake.
- **Seasoner in the candle glass** (visible at the default camera from t=0): its home faced the camera with the
  hindquarters in `prop_candle` (x 0.29..0.37, z < -0.543), rear_up under the poster ledge (z < -0.53, 11 cm up).
  `faceYaw: 90` (along the counter, toward the egg crew). Candle samples 62 -> 23 (none before t=50); gate 89 -> 92
  (two short bowl brushes at t=108-114, one 10 mm sample at t=75). Moving the spot instead (0.39, -0.47) put it among
  the reader perch, recipe card and bowls later in the cycle (gate 108).
- **Tried and dropped: re-routing walks round stationary rats** (a post-compile pass that re-planned walk legs
  through other rats' act/idle spots, same t0/t1, speed or idle time absorbing the detour). Gate 91 off vs 93 on, and
  it did not clear the t~45 pile (both egg crackers scurry through the scoring pair while the peelers idle in the
  front lane at z -0.09): with the peelers there, the only way round is the back strip over the 4.5 cm sill lip. That
  pile needs a schedule change (crackers' timing or the peelers' waiting spot), which invalidates touch-ups.
- Doing it at plan time (inside `walkLeg`) cannot work at all: tasks compile in start order, so a walk compiled early
  does not know about the crew a later task parks across it.

## Schedule unfrozen: waiting spots out of the walkways (2026-12-18)

- **Crowd metric on the compiled plan** (`bake=0&collision=0&render=full`, every 0.5 s over the cycle; `collision=0`
  because places are read from the collision file and a place edit is invisible until a re-bake): cluster-seconds
  (3+ rats linked within 12 cm) and close pair-seconds (< 8 cm). HEAD: 230.5 / 475. After the moves below: 118 / 331,
  all 16 rats kept. Most of what remains is crews by design (crackers, peeler_2+porter_a on the compost bin, the
  wok pair).
- Moves (each was measured on its own; the scorer counts crowding seconds within 12 cm, obstacle clearance, footing,
  14 cm headroom and a front-lane penalty for z > -0.16):
  - `rest_scorer` (-0.02, -0.17) -> (-0.88, -0.36), `rest_peeler_1` (-0.42, -0.09) -> (0.14, -0.52): the t~45 pile
    (both crackers scurrying through the scoring pair while the peelers idled in the front lane) is gone. Moving
    `rest_peeler_2` too, to (0.68, -0.16), made it worse (it sat next to the taster): it stays.
  - `eat_blancher` onto the spare eat_dryer seat (0.494, -0.47).
  - `plater_home` (1.92, -0.5) -> (1.97, -0.545): it was 8 cm from the blancher's home from t=0. The right deck is
    full (bowl stack, cookbooks, the three deck rests), so the porters cannot live there.
  - cracker_1 walks to `cracker_1_wait` (-0.04, -0.5) after racking the wok spoon instead of standing at the front
    spoon rest for 106 s.
- Left alone: porter_a's 248 s wait at the egg station after the carton (the best spot found was 3 cm away).
- Touch-ups were regenerated afterwards (the old ones key on cycle time, so a schedule change moves the faults).

## Props, look and framing pass (2026-12-18)

- **Lean recipe card**: props_diet's 0.6 mm simplify collapsed the 0.3 mm solidified card (1496 -> 24 tris) so its two
  shells crossed (big triangles through the card). `recipe_card|jar_label` are on the diet's thin list now; any other
  solidified sheet thinner than `--error` needs the same.
- **Object types must match a dyn_ node**: `brush` had no model (stand-in block on a stick) while `dyn_pastry_brush`
  existed. A dyn node whose `state_*` children lack the object's state shows them all at their default visibility:
  tomato `wedges` rendered the whole tomato in the wok. → `show: {wedges: quartered}`; sugar jar `_` -> `closed`.
  Check with: every object state over the cycle vs its node's `state_*` names (only egg_bowl empty / wok dry remain,
  correctly showing nothing).
- New object fields: `layRoll` (deg about the tool axis when laid down; the brush lay on its edge), `slotRot` (deg,
  how an `in` object sits in its container; eggs upright in the carton). The carton stand-in is a 2x2 pulp carton in
  the old box footprint. Adopting the real dozen `prop_egg_carton` instead was tried: 22 cm, lid open, it buried the
  porter and the egg bowl; the fridge shelf is behind the curtain at the default camera anyway.
- `director.objectState(id, t?)` (public): fx.js scales the ambient wok steam by it (`ambient.wok.emptyHeat`, 0): no
  plume over an empty or dry wok.
- Look: white balance ~85 % of the 3600 K correction (was 70 %), orange hueVibrance 0.6 -> 0.3, saturation 1.0; the
  lean path's exposure was always overwritten by `exposure.baked` (main.js), so it has its own `exposure.leanBaked`
  (1.34). Default camera lower and flatter (wine glass in frame, a third less drawer front). The audit's "visible"
  set follows the default camera, so a framing change moves the gate a little (68 -> 70 here with the prop changes).
- Lean blob shadows (`lean.js blobShadows`) now take the director's loose objects too (not adopted props_* nodes:
  their shadow is in the bake), boxed from visible meshes only (holders carry hidden state variants), seated on
  `director.ground` below and shrunk to nothing 6 cm off it (held tools, tossed eggs). The disc must sit 8 mm over the
  collision height: the drawn counter top is a few mm above it and buried the 3 mm disc (rat shadows were mostly
  invisible before this). Opacity 0.7.
- Looked at and left: the two-handed knife carry is upright by design (carry clip tool frame); the candle sits 2 cm
  under the poster ledge (props_dress SPOTS.candle, needs a Blender re-bake to move); ~75 % of rat-time is waiting,
  already broken into watch / rear-up / look-around beats (§24b fill); sniff and idle_breathe stay out (they clip).
- **Resting objects never move by themselves.** 9 of the n4 gate failures were "teleports": object touch-ups slid a
  resting spoon / wok / recipe card 5-12 cm with nobody touching it. The director now applies an object entry only if
  the object is in someone's paws at both ramp ends (`?objtouch=all` restores the old behaviour), and touchups.json
  lost every object entry that was at rest at a ramp end or moved a held tool more than 2.5 cm out of the paw (68
  entries). `touchup_search --objs 0` searches rats only. Gate 53 (with teleports) -> 71 -> 63 after a rats-only round.
- **Seasoner trotted through cracker_1 (rats stacked, 432 s, default camera).** The salt -> wok leg runs along the
  crate's west side, the only lane, right over `wok_side` where cracker_1 waits between handing the egg plate up and
  taking it back. cracker_1 now steps to `cracker_1_aside` (0.86, -0.29) and syncs with the taster before the return
  hand-off. 0.82 cost the chain 1.5 s (every later touch-up of chef/taster/cracker_1 off); 0.86 moves it < 0.5 s.
  Closest approach 0 -> 6 cm; a targeted rats-only round (`--tmin 425 --tmax 620`) re-fit the shifted window.
- **Pair carries stay on the counter.** The noodle pot's centre route (64-105 s) hugged the back ledge, a single rat's
  lane, so the far carrier walked 18 cm inside the backsplash and the pot went half through it (very visible behind
  the poster ledge), and near the sink the front carrier walked off the counter edge. Each interior centre point now
  slides sideways, away from the side with no support (nothing within 4.5 cm below, body radius included), until both
  carriers stand on something. To keep the cycle's timing (every touch-up depends on it) the carriers walk the slid
  route at speed x new/planned length and set the load down at the planned end spots: the schedule is identical to
  the frame (checked segment by segment).
- Tomato wedges: `slide_2` moved to the front of the board (the three 11.7 cm spreads in a line overlapped). The
  plating spider rides the pot at local +z (+x faced the backsplash during the carry). FX warmed
  via `fx.json tint` (#ffd6a8, applied with `api.setTint`, which nothing called): every FX particle is unlit, so
  under the 85 % white balance pure-white steam came out blue.
- `tasting_spoon` is out (state `gone`): animation.json's season_taste, the only task using it, is replaced by
  wok.json's, so it lay all cycle with its 19 cm handle across wok_side (cracker_1 on it 369-381 s, 15 s visible).
- Touch-up rounds 8-10: rats only with `--minGain 0.3` (partial fixes kept; 0.5 had dried up): gate 55 -> 43.

- noodle_clump_3 (plating): its gone/bowl_3 state flips now fire on the scoop's release like clumps 1-2; before, they waited for the spider's put back in the pot, so the clump rode the spider and dipped 18 mm into the counter at 465 s. Touch-up round 11 (+3 entries, 379). Gate 43 (visible 20 -> 19).

## Fast cycle checker (2026-12-19)
- **Problem:** the fix loop was bake (8 min) → QA audit (8 min) → touch-up search (20-30 min), and every fix was a clock-time nudge that broke when the schedule shifted. → **Workaround:** `tools/check_cycle.mjs` (see contracts/animation.md, "Fast cycle check"). It covers the whole cycle in ~65 s warm, a window in seconds, and names the task step behind each clash. Run it after any animation JSON edit; the bake runs it too and prints NEW episodes against the committed report.
- **Calibration gotcha:** load the page as the audit does (`batch=0`, default render path), not `render=full`. Static batches duplicate meshes under `misc:static_batches` (eggs "inside" steel batches), and the full path takes 45 s to load against 8 s.
- **Capsule radius alone is 6-10 mm too fat** (the p80 radius of a bone's vertices). Capsules are only the candidate gate; depth comes from CPU-skinned vertices (`SkinnedMesh.getVertexPosition` + `skeleton.update()`) in a BVH that is refit per sample. Measure both directions: a thin knife through a head has no rat vertices inside the knife.
- **Merged meshes (room boxes, dressing) are closed shells.** An object wholly inside one has vertices "inside" with no visible seam. Require `bvh.intersectsGeometry` (surfaces cross), but run it after depth > tol, because it costs ~1 ms per rat pair.
- **Found by it: rig springs went NaN at ≤ 30 fps.** Semi-implicit Euler is unstable for ω·dt ≥ 2, and less with heavy damping. The 9.5 Hz whisker spring (ω·dt 1.99 at 1/30 s) and the 7 Hz eye spring (c·dt 2.6) diverged, so whiskers and eyes vanished on slow devices after about a minute. Fixed in rig.js with substeps (`stableSteps`: ω·h ≤ 1, c·h ≤ 1.5; one step at 60 fps, as before) and a reset on non-finite state.
- **Found by it: a pair carry glides 15 cm down through the air** (porter_a with bowl_3, 290-296 s; a 3 s audit samples either side of it). Cause: bowl_home [0.54, -0.55] sits against the hutch board's raised base, so one carrier's spot (rim + 3 cm) is on the base 11 cm up while the other stands on the counter. Tried and reverted, each measured with the checker: turning or widening the formation (no level pair of spots exists there, and turning formations that only brushed an inflated box made three other carries worse); moving the stack 13 cm forward (onto the recipe card, which is an object, not in the height grid); to [0.36, -0.40] (rat traffic: +145 bowl clips); to [0.72, -0.40] (onto the ice bath). With every object box included, the counter has one free level spot (0, -0.45), mid-counter. Fixed in the carry instead (`edgeDrop`): a carrier that starts above its next path point walks to its support's edge and steps down there. The carry walk interpolates height along each leg, so the 11 cm drop was spread over 40 cm of air.
- **Found by it: a carrier stood on air over the sink** (scallion_wash, 618-620 s, 23 cm): the pair-carry spot (rim + 3 cm) beside the wash bowl was over the basin. The formation now turns round the load by the least angle (15° steps) that puts both spots on the load's level, but only when a spot is over a drop. Turning it whenever a spot was merely higher (a ledge, a board) made three other carries worse.
- **Planner changes in director.js did not stale the bake.** The fingerprint hashed only the plan's inputs, so after a re-plan the old table kept pushing rats by offsets meant for other paths. The bake now stores a plan digest, compared with a tolerance. An exact hash of the segments failed: render=full (bake) and lean (live) plans differ by up to 10 ms. Baking on the lean path instead gave 936 visible clashes against about 330.
- **Resolver entries go stale with a re-bake.** 157 entries verified on one bake gave 297 visible issues on that bake and 332 on the next. `tools/prune_touchups.mjs` drops the ones blamed for NEW episodes; then re-resolve.
- **Mouth carries sat inside the snout.** The mouth socket is the nose bone, so the object's centre was at the nose. `heldBodyClear` slides held things (mouth or both paws) forward off spheres along the head and spine.

## Walking on what is there, waiting like a rat, eating the dish (2026-12-21)
- **Walks follow the support** (`groundProfile` in director.js): a leg between two heights used to be a straight line through the air (crate to counter, the bowl carry at 290 s). `walkLeg` samples the height grid along the path, stays level over slots < 4.5 cm, steps down where the level ends (≤ 16 cm) and up one lip (≤ 4.5 cm, never a stack). It costs **no time**: a first version hopped at every edge and the recipe grew from 720 to 812 s. Pair carries (`opt.pts`) never hop.
- **Routes** keep 4.5 cm off things (`cfg.routeRadius`) and shrink the padding of a box that holds an endpoint instead of dropping the box (rats walked through the bowl they were stationed at). Targets and homes keep 5 cm off the worktop's front edge (`cfg.edgeClear`); checker kind `rat_edge` finds what still hangs over.
- **Waiting was 78 % of all rat time, in two poses.** `src/characters/idle_clips.js` builds eleven in-place clips at load (~130 ms) from the skeleton: base pose of an existing clip + world-space bends + two-bone IK. The §24b fill picks among them (weights in `REAR_ACTS`/`FOUR_ACTS`), and rats with > 26 s to wait may nap (at most `fill.asleep` = 3 at once). Same root, so no new paths. `?idleclips=0` for A/B. Gotcha: `AnimationMixer.setTime` writes only changed values, so restoring the rest pose per frame loses the clip's pose; keep a copy of the posed skeleton instead.
- **Everyone eats together** (household.json): the four late eaters used to eat from washed, empty bowls 50 s after the rest, and bowl_1 was carried off under two rats' noses. Bowls go noodles → served → garnished → half → eaten → empty.
- **Recipe order:** chopper waited for nobody, so the tomatoes were in the wok 40 s before the eggs were cooked. It now joins the sync before the scallion whites. `{state, delay}` shifts a state flip by seconds.
- **State models are built at the end of createDirector.** Built on first use, a served bowl missed the engine's material, batching and contact-shadow passes.

## Two rats, one load (2026-12-21)
- **`pairPlan` / `pairMove`** (director.js) replace the old offset-path pair carry. The formation angle is a function of distance: hold (level, clear angle, the handles' own angle if the object has any) → single file for the trip → set-down angle. Both ends are the best of 24 angles by `stand()`; lead rat and end angle are picked by scoring the whole path. Both rats face the load and move on one shared time base (before, each walked its own path at constant speed, so the load drifted between them).
- **Why single file:** side by side a pot and its carriers are ~36 cm wide, wider than any lane on this counter. Every route went through the wok, the ice bath or the mug.
- **Standing height comes from the level under the load** (`floorAt`), never from the load's own height. The top bowl of a stack put a carrier on the poster ledge (1.07 m) and the bowl flew up with it: the 290-304 s float.
- **`route()` accepts corners at either end's level.** From the hob (0.955) no counter corner (0.92) counted, so every hob-to-counter trip fell back to a straight line. Pair routes also take a depth `band`, because a big load needs more room to the wall and to the front edge.
- **Object fields:** `carryAt: [[x,y,z],[x,y,z]]` = where the paws go, for a model without `socket_carry_a/b` (the pot's handles); `carryReach` = rat root to that point.
- **Props rest 0.6 mm above the support**, not 3 mm (`restLift`): with contact shadows the old gap read as hovering.
- **Bake from a frozen copy of the repo.** Editing the planner while the bake or the resolver runs makes the result stale without any error (runtime only warns "stale bake").

## The plan did not know how big anything was (2026-12-21)
- **Problem:** `footOf` measured objects when the plan is made, before most props have loaded: 30 of 39 were boxes of no size, so no route ever went round a bowl, a tomato or a dish. → **Workaround:** the bake writes every object's solid box (`sizes` in `animation.collision.bin`); `sizeOf(k)` reads it. Anything new that needs an object's size at plan time must use `sizeOf`, never `solidBox(holder)`.
- **Real sizes made some detours silly** (2 m round the tomatoes for 30 cm). Loose things are now circles in `routeAt`, and `route` takes a tighter way (0.8, 0.62, 0.45 of the padding, each at a small price) when the roomy one is a real detour. The gait follows the length of the way taken, not the straight line.
- **Long waits step aside** (`stepAside`, cfg `aside: { min: 9, reach: 0.34 }`). A step leaves its rat where the work was; a porter groomed for 200 s with its rump in the egg bowl. After planning, a static run ≥ `min` s that has a thing, an edge or another rat's way in it (`cost`, metres of mean depth) moves to the nearest clear spot, or only turns, and is back in time. The schedule does not move. `director.schedule.asides` lists them.
- **Crew partners stand on the lead's level** (`beside`): the taster stirred from inside the crate the chef stood on, because the height came from the partner's own level.
- **Hops** (`leap` in `walk`, cfg `hopFirst`): take-off and landing are the real edge and the first level spot past it. Between two perches of like height with lower ground between, the rat hops down, walks and hops up.
- **Clock-time touch-ups are gone.** 381 entries from `touchup_search` were pinned to seconds of an older schedule and pushed rats about at the wrong moments (the plater 8 cm off the stove). An empty file scored better than all 811. Keep only entries from `resolve_cycle.mjs`, which are anchored to a segment, and empty the file after any large re-plan.

## Waiting rats, errands, saved searches (2026-12)

- **Step aside** (`aside` in the config): a rat that waits where others pass moves to a clear spot. It is judged at the worst moment of the wait, not the average. Waits over 40 s take more room.
- **Errands** (`errands`): a rat with 18 s or more to spare goes to look at something (`errands.sights` plus whatever lies about), up to four stops, then comes back in time. Every leg is checked in space and time against things, rats and carried loads. At most five rats are out at once.
- **Both searches are saved** in `animation.collision.bin` (`asides.list`, `asides.outings`), keyed by `planKey()`. A stale key means the browser searches live, which takes a minute: always ship the collision file from the same bake.
- **Places are cached in the collision file too.** A changed place takes effect after a bake, not on reload.
- **Pair carries** never bring the load within its own radius of the wall. The pot used to pass behind the wok with its rim in the tiles.
- **Crew steps**: the lead walks to the tool unless the step has `at`. On the crate give `at`, or the lead hops down and the partner lands in the egg bowl.
- `heatPot(t)`: the pot boils and its flame burns only while it stands on its burner.
- `restPick`: the plan and the screen share one choice of how a tool lies.
- **One correction per stay** (`tools/bake_cycle.mjs`): the support and contact passes answer each sample on its own, so a rat between two things was shaken by 1-4 cm for as long as it stood there. The bake keeps one value (the medoid) per stay and smooths it over walks. Touch-ups made by `resolve_cycle.mjs` cover the whole stay for the same reason. `tools/check_limbs.mjs` measures it ("rats at rest slide").
- **Pair carry steps** (`rig.setStride`): the clip steps forwards only; the feet's stride is turned to where the body goes, because one of the two always walks backwards or sideways.

## Continuity (Dec 22)

- `tools/check_motion.mjs` plays the cycle at 20 Hz and fails on objects that jump more than 14 cm, rats that spin on the
  spot over 560 deg/s, and roots that jump. Run it with `check_limbs.mjs` after every bake: the clash checker looks at
  single moments and sees none of these.
- `glide()` eases what is left over when an object changes frames (counter to hand, hand to hand). Only at handovers, so
  the strokes of a tool in the hand stay sharp.
- `keep: true` on a crew or wield step leaves the tool in the rat's hand afterwards. Put it down with a `put` step.
- `stand: "<place>"` on a pick or put step says where the rat stands. Do not give the same one to a pair that then
  carries the thing: the hand-over to the pair starts somewhere else and the object jumps.
- `headingAt()` averages the heading over half a second either side and steps while turning on the spot.
- `give`: whoever has the shorter way leaves late, so both arrive together.
- The bake gives each stay one correction. Two stays a step apart share one when there is no time to change between them.
- Tails bend round walls and tall things (rig.js) instead of being lifted over them.
- If a rat is shoved to the wrong side of its partner, look for a prop in its place first (the compost bowl took the
  knife partner's): the passes only push, they cannot know that the plan has no room.

### Stale nudges and stale bakes (Dec 22)

- `anchorTouch` drops a nudge of more than 1 cm whose ramps no longer fall inside a walk (a re-plan moved the walk). Before,
  the rat slid that far on planted feet. Re-run `tools/resolve_cycle.mjs` after a re-plan to fill the gaps.
- The bake is stale when the walks moved, not when a wait was merely cut in two.

### Resting objects (Dec 22)

- `node tools/check_rest.mjs`: every object at rest, through the full renderer (the lean one merges fixed props). It found an egg
  carton 6 cm in the air for nine minutes, a skimmer through the tea tin and a scallion bunch standing on its leaf tips.
- `restRot` (object, with `restUpright`): the way it always leans. `LAY_LONG_X`: objects long along holder +X (scallions).
- An edit to `animation.json` makes the bake stale, even one with no effect on the plan. Put render-only tweaks in code.
- `prop_scallion_dishes` is removed at load: already-cut scallions stood where the rats cut them.
- GLTFLoader renames the second node of a name (`socket_flame_1`): look sockets up with a pattern.
