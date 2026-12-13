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
