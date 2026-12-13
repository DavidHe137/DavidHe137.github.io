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
