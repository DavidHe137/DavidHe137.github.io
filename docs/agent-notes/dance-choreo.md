# Dance track — choreography unit: agent notes

Format: **Problem → Workaround → Where it applies.**

- **`git fetch origin a b c` with one missing ref fails the whole fetch (no other refs are updated).** → Fetch each branch on its own: `git fetch origin claude/kitchen-x:refs/remotes/origin/claude/kitchen-x`. → Any unit that reads other tracks' branches.
- **props.glb positions are `KHR_mesh_quantization` normalized shorts, so accessor min/max look like ±32767.** → Divide min/max by the component range (32767 for SHORT, etc.) before applying node transforms. See `tools/dance_choreo_obstacles.mjs`. → Anyone deriving collision footprints straight from glTF JSON without three.js.
- **props.glb still carries the §4 zucchini-era dressing (eggplant, zucchini board mess, garlic), which walls the sink crew off from the hero zone.** → `SUPERSEDED_PROPS` in `src/characters/dance_layout.js` drops them from the default obstacles. Regenerate `dance_obstacles_data.js` with `node tools/dance_choreo_obstacles.mjs <props.glb>` when props ship the §18 set. The director should pass the real obstacles. → choreo, director.
- **SPEC §18 says "Roster (26)", but its table lists 25 ids.** → The engine takes any `ids` list; the defaults use the 25 listed. → All dance units, director.
- **Group travel (formations, conga line-up) gives constant near-misses when everyone walks at once.** Two fixes:
  - A greedy departure scheduler with a cost over sampled positions (`plan2` in `dance_plan.js`). Gathers run as "dispersal in reversed time", so one scheduler covers both directions.
  - A fill order (ord) for formation slots, so paths only avoid slots that are already filled.
  
  → Any multi-agent travel on a crowded counter.
- **Even with scheduling, a walker sometimes has to brush past a dancer.** → A final "make way" pass (end of `buildPlan`): the rat that is not travelling tucks in with a compact clip (`dance_make_way`, space 0.03) for those beats. Roots never change, so the pass is safe to run last. → choreo; the moves unit should author `dance_make_way` (arms and tail tucked, small bounce).
- **A rat's home spot in the front strip blocks every formation and conga.** → Home dance spots sit behind `FRONT = 0.185 m` from the counter edge. Rats step back when the music starts, which keeps the front strip free as the stage. → choreo.
- **Root-track samples with no covering segment fell back to the home spot (teleport) after the last scheduled hold.** → The default is now the previous sample's position. → `dance_plan.js` bake.
- **A rat hopping between perch heights (crate, matchbox, sill) is off-support for a moment, which a node test treats as falling.** → Hop segments land at 80% of their duration. The test allows airborne poses while a `dance_hop` layer is active. → choreo test, director foot IK (both feet are off during the hop).
- **`tools/shoot.mjs` worked for the choreo page with no changes** (three.js r187 from jsDelivr through the proxy). → Debug pages under `tools/web/`.

## Milestone 3 learnings (choreo.json, quadrupeds, director data) — §22

**Techniques**
- **Rules as data.** `content/music/<song>.choreo.json` holds:
  - `slots` → clip lists (the first clip present in the loaded `dance_meta` wins, real before placeholder)
  - `jobs` → signature slot
  - `personalities`, `groups`, `pairs`, `features`, `rivalry`
  - `spacing`/`footprint`
  - per-section `events`, keyed by the beat map's `sections[].label`
  
  Event times are expressions: `N`, `phrase:N`, `end-N`, `next+N`, `prev-N`, `accent:drop|fill|stab[:i]`. Devices are implemented in `dance_plan.js` (hit, unison, ripple, domino, partners, feature, call_response, formation, solo, solo_downstage, rivalry, canon, freeze, napper_relapse, roll_call, ritardando, finale, conga). A new song or roster is a data swap.
- **Graceful substitution.** `addMove` swaps any clip too big for where the rat stands (home `free` radius, formation budget, line) for the first clip of the same slot that fits (`V.fit`). Labels show the clip actually used.
- **Director input.** `normalizeDanceInputs` accepts `danceData()` as is:
  - `{name,min,max}` boxes become height-ranged obstacles that block every surface they rise above.
  - The largest support is the one floor; everything else is a perch.
  - Raised perches inside the floor (crate, matchbox) become floor obstacles that their own perchers ignore.
  - A rat standing on an unlisted support gets a synthetic 8 cm perch.
- **Fixture capture.** Run the animation branch's own `tools/web/anim_director.html` from a scratch `git worktree`, with the props branch's `props.glb` copied in (not committed). Then use `page.evaluate(() => __director.danceData())` at several cycle times, and save the result as `tools/dance_test_fixture.mjs`.

**Tuned values (and why)**
- `spacing.home_sep = 0.15`. At 0.13 a walker (0.034) plus a tucked dancer (0.03) needs a 0.128 gap, so a lattice of homes at 0.13 has no passages and A* falls back to ignoring rats. 0.15 leaves real lanes.
- `spacing.front_strip = 0.27`. Home spots stay behind the conga's back lane (z1 − 2·space) plus a home groove, so the stage strip is free.
- `spacing.max_space = 0.07`. The interim mocap meta reports 0.17–0.21 m spaces (hip-height units). Clamped and noted for the mocap unit.
- `conga_gap = 0.17`. Quadruped nose to tail is body length 0.14 plus a 3 cm gap; on a 1.9–2.9 m racetrack that fits 9–14 rats.
- `conga_speed = 0.05` m/beat and `conga_lap_beats = 64`. The v0.1 `conga_step` barely travels (0.006 m/beat); the planner never trusts a clip slower than a scurry.
- Formation budget `formation_space = 0.05`, with slots at 2·0.05 + 0.012. The +0.012 margin keeps the make-way pass from tucking neighbours in the line.

**Gotchas**
- The refined beat map's `section_names` are generic ("verse"), while `sections[].label` is specific ("verse A"). Key choreo by label, fall back to name.
- `downbeat_phase` is now 0, so section boundaries snap to multiples of 4.
- Per-rat timing looseness (±30 ms) shifts poses by up to 0.06 beats relative to plan time. Safety passes need about 1.5-beat margins around the beats they flag.
- A hop must go out first, then down (or up first, then out), or the arc dips below the edge it leaves.

**Critic prompt that works:** tell critics explicitly not to judge the stand-ins or the camera. Name the four axes (staging, variety/arc, musicality, personality) and ask for ranked, shot-referenced changes. Without this they score the capsule models.

**Perf:** plan build is about 3.5–5 s in node for 25 rats over 680 beats plus padding (A* grids with avoid circles dominate). pose() is O(moves) and trivial.

**Known residuals:**
- Fixture t=120 passes except 2 frames.
- Fixtures t=30 and t=300 still show some walker-walker brushes (0.06 vs 0.068 m) during the conga line-up and peel-off. The greedy scheduler gives up there.
- Next fix: runtime yield (pause the lower-priority walker), like the director does.
- **Live end-to-end works.** `tools/web/dance_choreo_live.html` runs the director, `rat.glb`, `rat_dances.glb`, `props.glb` and `dance.js`, with a scripted window (`dance:{start,end}`, `danceClockAt = clockAt(beatMap, songT)`, `danceDriver = dance.driver`). The dance is planned from `director.danceData()` at the needle drop. It needs `src/characters/director.js` on the served tree, so shoot it from an integration checkout or a scratch worktree of the animation branch with the dance files copied in. The first live frames showed a downstage soloist's body hanging past the counter lip.
  - Fix: front rows, the stage spot and the conga lanes sit `max(space, half body length)` from the edge. Home spots clamp to half a body length from the back edge, and perch spots to the perch's centre band.
  - The test checks that nose and rump (oriented along yaw, shorter when reared) stay on a support.
  - Separation is still circle-based.
- **Critics judge clip names.** With only the v0.1 biped clips in `rat_dances.glb`, real-first slot resolution shows hand_jive and krump_stomp in the labels, and critics score that as "human dance". `?vocab=v02` on the debug page plans with the canonical quadruped names (stand-ins) for review shots. The live page always uses the real clips.

## Milestone 4 (real quadruped clips, capsules, yielding)
- **Real v0.2 `rat_dances.glb` (dance @ b8831d9).**
  - Slots now list only canonical quadruped clips.
  - Mocap `role:"texture"` grooves (rear_sway, rear_sway_2, rear_pump) go only to non-hero rats (`personalities.<id>.hero`).
  - Their meta space (0.17 m) is clamped to `spacing.max_space`.
- **Face:** `pose().face` = `{blink_L, blink_R, nose_twitch, sniff, mouth_open}`, sampled from `meta.face` at the warped clip time (`samples_per_beat`) and blended by layer weight. A procedural blink and mouth fill in only where a clip carries no curve.
- **Oriented capsule footprint:** rump → nose along yaw. The test uses nose 0.093 / rump 0.068 / half-width 0.03 from `choreo.footprint`, reared ±0.03. Radius = body half-width, plus limb reach (`space`) when dancing in place, none when travelling. Nose-boop partners may touch, and conga noses ride rumps.
  - **Gotcha:** with circles, two rats facing the camera 0.15 m apart front-to-back looked fine. As capsules their bodies overlap.
  - Home spots therefore use an ellipse metric: 0.15 m side to side, nose+rump+0.05 ≈ 0.21 m front to back.
  - The make-way pass measures capsules too.
- **Walker yielding.** Two walkers about to brush: the one that started later gets a re-timed walk. Path progress holds for about 2 beats, then catches up, so `b0`/`b1` (and every later plan) are unchanged. It is cheap: bake per rat, re-bake only the yielder.
- **A scheduler cost on capsules made things worse** (more conflicts, because the slot and home yaws it assumed were wrong). Reverted. Next: feed the real per-state yaws in.
- **Live page with the real §20b rats:** `ratjs=/src/characters/rat.js&model=/assets/models/rat.glb` from character @ 990f2e2, copied into a scratch animation worktree. Live poses equal `pose()` exactly; I checked root by root through `page.evaluate`.
- **Live mismatches come from inputs:**
  - WIP props.glb collision boxes don't match the visible props (the bread's `col_box_3` sits off the counter).
  - The live `danceData()` at the scripted start differs from the fixture (different parked items).
  - The racetrack now prefers the run nearest the camera's x that still holds the whole lap.

## Milestone 5 (in-frame conga, capsule statics, live framing)
- **Problem:** conga slots are `conga_gap` 0.185 m apart along a lane and on all fours a body is 0.15 m long, so a filled lane is a wall: no walker fits through. Line-up and peel walkers kept cutting through other rats.
  **Workaround:** fill the lanes in order. The front lane goes in first; the back lane fills from upstage.
  **Applies to:** any racetrack or line whose slot gap is smaller than body length plus a walker's width.
- **Problem:** a rat on the front lane that turns in place to leave swings its rump (or its nose on arrival) past the counter lip.
  **Workaround:** front-lane rats sidestep upstage into the empty back lane with their yaw held (a walk seg with `face:{mode:"yaw"}`), then turn (`pushWalk`).
- **Problem:** on a U-turn the nose leads along the tangent and reaches `sqrt(r² + nose²)` from the turn centre, about 8 mm past the lip with r = 0.034.
  **Workaround:** the front lane sits `max(cs+0.006, sqrt(r²+nose²) − r + 0.002)` from the edge.
- **Problem:** there isn't room for two turn-safe lanes plus prop clearance in front of the board (0.169 m deep; 0.203 m needed).
  **Workaround:** the lanes pass body to body (gap `2·half_width + conga_lane_clear` = 0.066 m). Because every compact clip has space ≥ 0.041, two standing rats in facing lanes always clash. So the back lane peels home the moment the line stops (`conga_back_peel_beats` 6), and only the front lane (nearest the camera) dances the rear-up ripple, the spin canon and the hit. The front lane peels last, across the empty back lane. The back peel treats front-lane capsules as statics.
- **Problem:** conga riders were chosen by distance to the loop's corner points only, so rats beside the middle of a lane stayed home and got brushed.
  **Workaround:** measure against the loop sampled every 2 cm.
- **Scheduler statics are capsules now:** 5 circles along each standing rat's home yaw (centre at full radius, the rest reduced by `spacing.capsule_static_shrink` 0.03). Line-up versus canon failures dropped by about 2×.
- **Peel window:** the apex formation used to gather 12 beats after the line broke up. Peak B events moved 4 beats later (formation at 120, gather_from 104, leave 142; unison 120; hit 136). `conga_peel_beats` is 28 and `conga_lap_beats` is 56 (12 rats, 2.72 m route, x −0.56…0.89).
- **Path clearance** is 0.042 (`spacing.path_clearance`). 0.040 gave 1 mm prop misses; 0.045 forced more A* fallbacks.
- **Tests (fd97708):** fixture 120 / 30 / 300 = 963 / 1091 / 1221 failing samples (was 3336 / 1453 / 1907). The rest is a long tail: formation entries past "makes way" rats, walkers 0.04 m from a prop, reader solo walks.
- **Live page:**
  - `?cams=dance_wide,dance_mid,dance_close` gives one row per time.
  - mid/close aim at the active plan mark's rats (`timeline[].who`). Close picks the smallest solo/partner/feature group; mid picks the biggest formation/unison/conga group.
  - `?kitchen=` loads kitchen.glb plus the engine's `setupEnvironment`/`setupLights`/`applyLightmaps` (read-only import; `&engine=0` skips it).
  - Collision boxes that miss their prop's visible mesh AABB are swapped for the visible AABB and logged (`window.__colFixed`).

## Milestone 6 (SPEC §23a: zero clipping, no teleports; engine danceData) — final
- **Primary fixture:** `tools/dance_test_fixture_engine.json`, the engine's real `director.danceData()` at the drop (claude/kitchen-engine-dance @ 5a09fdf). It is the default for `node tools/dance_test.mjs`; `--fixture=120|30|300` runs the older snapshots and `--staging` asserts the formation minimums.
- **Final state (this commit):**

  | Fixture | Sloppiness | Conga | Peak A front line | Apex |
  |---|---|---|---|---|
  | engine | ALL OK | 5 | 8 | 7 |
  | 120 | ALL OK | 7 | 11 | 13 |
  | 30 | ALL OK | 7 | 6 | 8 |
  | 300 | 44 failing samples (tucked rats at home next to neighbours winding down; one step-in) | — | — | — |

  On the engine fixture the raw plan (before clean-up) has a conga of 11, a front line of 14, an apex of 14 and a final formation of 13. Plan build plus clean-up takes about 30–35 s in node; the clean-up dominates.
- **Shared checks:** `src/characters/dance_check.js` holds `checkFrame`, `checkMotion` (root speed ≤ 0.6 m/s, yaw rate ≤ 9 rad/s, hops exempt) and `checkEnds` (the rat stands on its layout pose wherever `joined` leaves or returns to 0). The test and the planner's clean-up use the same rules, so they cannot disagree.
- **Final clean-up pass (dance.js):**
  - It samples the finished plan at 15 Hz with a 4 mm margin on rat-rat checks (props and edges are exact), and confirms at 30 Hz.
  - In order it tries: tuck a rat standing still; re-time one walk of a walker pair (`shiftWalk`: a walk home leaves later, a walk out leaves earlier, into free time only); re-path a walk around the rats' real baked positions (`replanWalk`); stall an open-ended walk home or to the station; cancel the rat's trip so it grooves at home with a compact clip.
  - The hand-back ramp waits for the last arrival (`settleHandback`).
  - It outputs `dance.resolveLog` (per pass: violations, a histogram, actions), `dance.cancelWhy` and `dance.inputWarnings`.
- **No teleports by construction:**
  - bake caps root speed (`spacing.max_root_speed` 0.5 m/s);
  - an older segment that still covers past a later walk or hop start is truncated (no snap-back);
  - a hold at a walk's destination that starts mid-walk waits for the walk to end;
  - `isFree()` stops two devices claiming the same rat (partners vs downstage solo vs formations vs conga);
  - yields only happen when the catch-up stays under the cap.
- **Input damage:**
  - **Problem:** `prop_pot/col_hull_4` (2.0 × 2.0 m) and `prop_wok/col_hull_5` (1.73 × 1.0 m) in the engine's danceData cover the whole counter except about 0.55 m, so every formation collapsed.
  - **Workaround:** obstacles wider than `spacing.max_obstacle_extent` (0.7 m) are ignored and listed in `inputWarnings`.
  - **Applies to:** any exported container hull. Reported to the lead; the engine/props tracks should fix the export.
- **Packed layouts (about 14 rats in 0.6 × 0.3 m by the stations):**
  - *A filled row is a wall* (slots 0.112 m apart): fill outside-in (`spacing.formation_fill`) and assign slots order-preserving by x, so no two walks cross.
  - *Circles vs capsules:* the scheduler cost and the avoid radii use oriented capsules (walker = body half width; a rat at home counts with its tuck reach). Circle costs made rats walking nose-to-tail look clean in the plan and overlap in the test.
  - *Endpoint inside avoid circles:* circles that swallow a path's own start or end shrink; every accepted path is re-validated for prop clearance (some fallbacks returned segments 4–6 mm too close).
  - *The stage spot in front of the row* pushed the whole row 16 cm upstage into the props: the featured rat now takes the centre slot of the front row.
  - *Partners* meet only within `spacing.partner_reach` (0.24 m); the walk back is labelled as a partner walk, because the pair start nose to nose.
  - *Front lane / back lane:* the back lane leads out along the lane before stepping upstage when a prop is right behind it (`pushLead`). The lanes pass body to body, so the back lane peels at the stop.
  - *Perch body check:* a rat on a stand smaller than its body may overhang it; the hang check only covers the counter and big perches.
- **Tried and reverted (opt-in only):**
  - `spacing.home_layout: "grid"`: staggered home cells behind the front strip. Only 8 cells fit inside the stage window on the engine counter (it is full of props), so rats spread far or stayed crowded.
  - `"front"`: homes in the open front strip. It broke the conga (0 riders).
  - Formation event `hold_to_finale`: the apex line stays up until the finale. Worse: one violation anywhere in the long trip cancels the whole participation.
  - The station-walk "delay" heuristic cascaded; only the narrow last-resort stall stayed.
- **Open items (for whoever continues):**
  1. Formation counts on the engine layout are below the lead's targets (conga ≥10, front line ≥12, apex ≥16). Cancels mostly come from gather and disperse walks passing within a few mm of tucked neighbours in the packed cluster. The next step is de-packing homes with a reachability-aware layout, or time-aware (space-time) A* for group travel instead of static avoid circles plus departure scheduling.
  2. Fixture 300 still has 44 failing samples at the end (tucked rats at home vs neighbours) and one intro step-in.
  3. The live page (`tools/web/dance_choreo_live.html`) has the dance_wide/mid/close bookmarks, kitchen.glb plus engine lighting, and the visible-AABB collision fallback, but the kitchen-lit render timed out (15 min) on SwiftShader. Use `?engine=0` or a smaller `cell` to shoot.
  4. No critic round was run after the §23a pivot. Sloppiness clause for the critic prompt: "flag any interpenetration, foot sliding, floating, teleporting or awkward turns; any instance caps at 5".
- **Fixture refresh (last change):** `tools/dance_test_fixture_engine.json` is now claude/kitchen-engine-dance @ a71627a (`danceData_engine_rats25_props_f713484.json`): props f713484, where every collider is a visible-AABB box, 14 surfaces and 36 obstacles.
  - On the real dish layout the pot (x −0.70…−0.39, z to +0.04), the egg bowl (x 0.52…0.68, z −0.28…−0.12) and the serving plate (x 0.71…0.92, z −0.22…−0.01) sit on the front strip. That leaves an open front lane of about 0.9 m (x −0.39…0.52, 7 slots), and the best racetrack run is 0.63 m (the board limits it on the left).
  - The racetrack minimum straight is now `spacing.conga_min_front` (0.3). Before, the 0.6 m minimum meant no conga at all.
  - Result: sloppiness ALL OK. Kept counts: conga 3 (5 planned, 1.17 m route), front line 3, apex 3.
  - Next lever: a second formation row (the `zB` row in `formationSlots` is still disabled), and the lead's de-pack spread-out phase in the intro.
