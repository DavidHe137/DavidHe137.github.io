# Animation track contract (§21)

## Exposed

### `assets/models/rat_anims.glb`
- Armature-only glb (root node `rat_anims`) baked on `assets/models/rat.glb`'s skeleton (§9 names). Every clip keys every bone's rotation, plus `hips` translation. There is no root motion: the director moves the rat object.
- Clip metadata sits in the armature node's glTF extras as `anim_meta` (a JSON string). Read it with `rig.readAnimMeta(gltf)`. Per clip:
  - `length`, `frames`, `loop`, `fps`
  - `events: [{t, name, ...}]`: contact, grab, release, pull, takeoff, land, crack and so on
  - `face: {smile, mouth_open, brow_*, sniff, cheek_puff, blink_L/R: [per-frame 0..1]}`
  - `noBlink: [[t0, t1]]`
  - `rootSpeed` (m/s), or `rootSpeedCurve` (per frame) for in-place locomotion
  - `tool: {side, name, frames: [[px,py,pz,qx,qy,qz,qw]...]}`: the tool frame relative to `prop.<side>`. Tool-frame axes are +Y toward the tip and +Z spine; `director.PROP_AXES` maps the §16 dyn_* convention onto them.
  - `hop: {takeoff, land, up, fwd}`, `noPlant`, `seated`, `grip`, `hold` (the root-space point between the hands)
- Clip names: the §9 set, plus `pick_up`, `put_down`, `hold`, `give`, `take`, `carry_front`, `push`, `haul`, `sit`, `hop_up`, `hop_down` and `work` (the fallback for station actions that aren't authored yet). Units add more names. A clip name is never reused for a different action.

### `src/characters/rig.js`
`readAnimMeta(gltf)`, `retargetClips(clips, srcScene, dstRoot)` (armature-space deltas, roll-independent), `propCorrection(animScene, modelRoot, side)`, and `createRig(root, {clips, meta, quality, seed, ground(x,z), disable})`. The rig object has:
- `setClips([{name,time,weight}])`: a deterministic drive
- `play`, `setLayer`, `lookAt(v|null)`, `setHandTarget(side, v|null, w)`, `setPlanting(bool)`, `update(dt)`, `reset()`, `bone(name)`

### `src/characters/director.js`
`createDirector({scene, anims, rats?, ratFactory?, props:{dyn, object}, stands, config?, configUrl?, quality, seed})` returns:
- `update(dt)`, `setTime(t)`, `setLookTarget(v|null)`
- `enterDance(beatClock)` and `exitDance()`
- `duration`, `count`, `rats` (ids), `ratObjects`, `rigs`, `objects`, `schedule`, `place(name)`, `ground(x,z)`, `config`
- `stateOf(id, t?)` returns `{kind, clip, airborne, inside}`. Checks (check_scene, anim_audit) should exempt `airborne` rats (mid-hop) from float/stacked, and `inside` rats (a deliberate tuck-in such as the napper under its blanket) from sunk.
- `poke(id, point)` (§25f): the rat reacts in place over the cycle: root untouched, crossfade (`reactions.fade`, 0.3 s) into a reaction clip and back, look at `point`, face. Pokes within `reactions.memory` (8 s) escalate through `reactions.levels` (startle `chef_react` → `look_around` → `sniff` grumpy → face turned away, cheeks puffed); up to 3 neighbours within 0.4 m glance over (head only). If the paws hold something, or a crew job, walk or hop needs the body, only head and face react. Engine form: `poke(id, {point, camera, kind, t})` (or `poke(id, point)`) → `true` if it reacted; `pokeInfo(id, arg)` → `{id, level, glancers}`. `hover(id|null, point)`: the hovered rat glances at the pointer. `lookAt(point|null)`: rats that are only watching (fill beats) within 0.45 m glance at the cursor (expires 2 s after the last call). `pickables()` → `[{id, object, radius: 0.07}]`. `ratOf(object3d)` maps a picked mesh to a rat id; `reacting` lists ids mid-reaction. Live only (not in `?t=` shots).
- `bake`: `{fingerprint, active, sample(t)}` (§25d, see below).
- `solidBox(obj)` (export): the bounds of an object's solid geometry, skipping engine FX (`fx_*`, steam, haze), `col_*` proxies and depth-less transparent sheets. Use it instead of `Box3.setFromObject`, because an FX quad parented under the pot is 2 m wide.

`install(root, ctx)` follows §11. The engine must set `renderer.localClippingEnabled = true`.

### Baked cycle (§25d, stage 1)
- `content/scene/animation.bake.bin` (cfg `bake`), written by `node tools/bake_cycle.mjs` (~75 s, headless). It holds per rat the root correction the runtime passes (separation + support settle) would apply, at 10 Hz, rate-limited to 0.25 m/s (no teleports), sparse int16 runs. Format: `RBK1`, u32 header length, JSON `{v, hz, cycle, fingerprint, q, rats, runs:[[ratIdx, f0, count, offset]]}`, pad to 4, Int16 (dx, dy, dz) × q m.
- **Collision data** `content/scene/animation.collision.bin` (cfg `collision`, ~130 KB), also written by the bake from the FULL render scene: the height grid, surfaces, static obstacle boxes, every object's solid box in its own frame (`sizes`) and every resolved place. With it the director plans without scanning render meshes, so `?render=lean` (kitchen_lean/props_lean) compiles the identical plan (≤ 10 ms timing rounding, 0 mm) and the same bake applies. `?collision=0` scans the scene as before. Format: `RCL1`, u32 header length, JSON `{v, fp, hf:{x0,z0,cell,nx,nz,L,q}, surfaces, obstacles, sizes, places}`, pad 4, Uint8 level count per cell, pad 2, Int16 levels × q.
- With collision data the bake `fingerprint` hashes the plan's inputs (animation.json + fragments + the collision file's fp), not render geometry. The header also stores `plan`, the compiled plan in brief (per rat: segment count, and each walk's start and end x/z). A page whose plan differs by more than 60 ms or 3 cm treats the bake as stale (`[director:bake] stale bake: the compiled plan moved (...)`), so a planner change in director.js stales the bake too. Before, the old table kept shifting re-planned rats by offsets meant for other paths. It is a tolerance, not a hash, because the full and lean paths compile plans up to 10 ms / 1 mm apart (the plan reads object meshes). The bake samples on the full path; sampling the support passes on the lean scene doubled the clashes.
- When it loads and its `fingerprint` matches, the director adds it to the compiled pose and **skips separation and the support raycasts** every frame. A stale bake is ignored with a `[director:bake]` info line and the runtime passes run. `?bake=0` forces the runtime path. **Re-bake (`node tools/bake_cycle.mjs`, ~2.5 min) after any change to animation.json, the FULL props/kitchen geometry or the director's compile.** Lean assets must keep the full layout (same sockets/stands within mm).
- Report: `docs/shots/director/bake_report.json` (bytes, corrected-frame %, smoothed spikes, rat-rat overlaps at 2 Hz).

### Fast cycle check (tools/check_cycle.mjs)
- `node tools/check_cycle.mjs` steps the whole cycle headless (no rendering) and reports rat/prop clipping, rat float/sink and non-finite rig bones (`rig_nan`) in about 1-2 min cold and about 65 s warm, versus about 16 min for bake + QA audit. Use `--t0/--t1` to check one window in seconds. It runs automatically at the end of `tools/bake_cycle.mjs`.
- Proxies: per-bone capsules fitted to each rat's own vertices find candidate pairs. The rat is then CPU-skinned into a refitted BVH, and depth is measured both ways against the real prop meshes; surfaces must cross. The kinds and rules (paws on held objects, food in its vessel, the allowlist `tools/check/allow.json`) follow the QA audit. Against audit n18 (3 s samples) it finds 95 % of its clashes of 10 mm or more, and the audit confirms 86 % of what it reports. The default 1 s step also catches transients the 3 s audit misses.
- **Every episode names the task step behind each rat in it.** Compiled segments carry `src: "<task>#<step index>"` (idle beats carry the step they wait after), and the report prints the step's JSON.
- Report: `docs/shots/director/check_report.json`, one episode per line. `--baseline <report>` prints NEW and fixed episodes. The bake compares with the committed report (`git show HEAD:`), so a bake says what the change made worse. `--fail new|visible|none` sets the exit code, and the bake's `--strict 1` fails on new episodes.
- Cache: `.cache/check_cycle.json` (gitignored), keyed by the exact bone matrices of each rat plus nearby objects' matrices and held state. After an edit, only poses that changed are recomputed. It is invalidated when the checker code, options or static scene change.

### Auto-resolver (tools/resolve_cycle.mjs, tools/prune_touchups.mjs)
- `node tools/resolve_cycle.mjs [--report <check_report.json>] [--tmin s --tmax s] [--out new.json] [--dry 1]` takes each visible rat episode of a check report, screens rigid offsets of the rat (and what it holds) in the episode's window (8 directions around "away from the contact" × 3 sizes, yaw ±10/±20°, lift for sunk/float), then verifies the 3 best by re-simulating the window with the candidate touch-up installed (`director.setTouchups`). It accepts one that cuts the window's penalty below 0.6× without a new clash over tol + 2 mm. Without `--report` it runs the checker first. Split the cycle over workers with `--tmin/--tmax --out`, then merge the `entries`.
- Its entries carry `anchor: {src, t}`, the task step the rat was in and that step's start. The director shifts an anchored entry by the step's current start minus `anchor.t` and drops it if the step is gone, so a schedule change no longer leaves the fix at the wrong second.
- A resolver entry is verified against the schedule and bake of its run. After a re-plan or re-bake, run the checker against the previous report and `node tools/prune_touchups.mjs --report <new> --baseline <old>`: it drops the resolver entries (never hand-made ones) on the rat or object of each NEW episode in an overlapping window. Then re-run the resolver.
- Loop: edit → bake (if the plan changed) → `check_cycle --baseline` → prune → resolve → check → commit the report.

### Plan-time gap fill (§24b)
- After compile, every run of static segments (idle gaps, waits, syncs, end-of-cycle rest) longer than `cfg.fill.min` (6 s) becomes in-place beats: watch (idle + look-at at the nearest busy rat), rear_up → reared_idle/sniff → settle, look_around. Same spot, yaw and posture at both ends; paws busy → watch only. Fill segments have `fill: true` in `schedule.segments`. `cfg.fill = {min, beat:[lo, hi]}`; `min: 0` disables. Waits also use the built-in grooming, sniffing, stretching and napping clips (`src/characters/idle_clips.js`; at most `fill.asleep`, default 3, asleep at once; `?idleclips=0` leaves them out).
- Measure with `node tools/web/busy_table.mjs --md docs/shots/director/busy.md`.

### Long waits (stepAside)
- Before the fill, a wait of `cfg.aside.min` (9 s) or more with a thing, an edge or another rat's path in it moves up to `cfg.aside.reach` (0.34 m) to the nearest clear spot, or only turns. The rat walks back, facing as before, in time for its next step. The schedule does not move. `min: 0` disables it. `director.schedule.asides` lists what it did.

### Held objects and parts
- **Body clearance (`cfg.heldBodyClear`, default on).** A thing held in the mouth or between both paws (no authored tool frame) is slid forward along the holder's heading until its own box clears spheres along the head's snout axis, the neck, chest and spine (bone units, fitted to the rig's dominant vertices). The mouth keeps a 5 mm bite. Before, a mouth-carried tomato sat 24 mm into the snout and a dish held up in both paws 28 mm into the chin.
- A held object follows its clip's tool frame when `meta.tool.name === object.type` (any hand). When a clip with its own tool frame crossfades in or out, the held transform is blended across the fade.
- `move` from a held object starts at the releasing hand. It takes an optional `arc` (default 0.03 m).
- Objects may give `show: {state: childStateName}` to alias adopted `state_*` children (e.g. raw1..raw4 → state_raw, plus `levels`). Non-adopted dyn clones with `state_*` children also toggle them.
- Clip `extras.parts = {name: {node, bone, from, to, local:[x,y,z,qx,qy,qz,qw], offset:[...]}}`: between the `from` and `to` events the part rides `bone` at `local`; otherwise it follows the object at `offset`.
- A tool at rest (`at` a place) lies flat: tip along the place yaw, spine sideways, its lowest point on the support plus `restLift` (0.6 mm). The yaw is turned in 90° steps until the whole laid-flat footprint is on the support. A `put` at a place that declares a `yaw` uses it (not the rat's facing), so the rest pose matches the object's start pose across the cycle wrap. Objects with `restUpright: true` (a utensil in a crock) stay upright.
- `{carry: obj, rats: [a, b], to: place}`: two reared rats either side of the load, facing it, single file on trips over 45 cm. Object fields: `carryAt: [[x,y,z],[x,y,z]]` (paw points in object space; default `socket_carry_a/b`, else the flanks 5 cm up) and `carryReach` (metres from rat root to that point, default 0.045).
- `{state, ..., delay: seconds}` shifts a state flip. `cfg.followGround: false` turns off ground-following walks; `cfg.routeRadius` (0.045) and `cfg.edgeClear` (-0.05, z of the front limit) set how far walks keep from things and from the edge.
- A release event may carry `at: [x, y, z]`, the object's position in rat-local axes (x left, y up, z forward). The following `move` starts exactly there.
- PROP_AXES also covers egg, egg_shell and salt_cellar (dyn +Z tip / +Y top → clip +Y / +Z).

### Clip events → FX
- Every act's meta events (looping clips repeat them) are laid out on the cycle. `director.onEvent(fn)` or `opts.onEvent` receives `{t, rat, clip, name, data, pos}` as recipe time passes them in `update()`; `setTime` warm-up does not fire them. `director.eventsBetween(a, b)` lists them.
- Names in use: splash, steam, pour, scoop, contact, crack, split, drop, release, sprinkle, chop, lift. Engine/props can key FX (splash, steam puffs, streams, falling greens) off them.

### Cooperative jobs (§20b)
- Step: `{crew: [lead, ...partners], do: {lead: clip, partner: clip} | {<rat>: clip}, tool: obj, grips: [g0, g1, ...], for?|loops?, at?, to?, dist?}`.
- The lead walks to the tool, and its clip drives the tool through the clip's tool frame (`wield`). Partners line up along the tool on alternating sides and act in sync, offset by 0.11 s each. Both of a partner's paws are IK'd onto `socket_grip_<g>` (or `socket_<name>`, e.g. `brace_spine`) of the moving tool, blended in and out over 0.3 s.
- `meta[leadClip].crew.gripLocal`: one entry per partner, `[x,y,z]` (both paws) or `[[L],[R]]` in tool-local coordinates. It overrides the grip sockets, so partner contact is placed by construction.
- Partners stand at `meta[leadClip].crew.partnerAt` ([x, y] in the lead's Blender root axes, or one per partner) when the lead clip gives it; `face` on the step applies to the whole crew.
- `{split: obj, part: partObj, to: partner, on: 'split', key: 'partner'}`: from the event, the part follows `meta.parts[key].frames` (per-frame tool tuples in the lead's root space), then the partner holds it.
- `{push, rats, to, clip, dist, roll: radius}` rolls the pushed object (an egg).
- Grip sockets are read from `dyn_<type>` (props @ 0668d7d and later), in the holder frame. Without them, grips are spaced along the tool's +Y.
- Clip authoring: the LEAD clip carries the tool frame; PARTNER clips are body rhythm only, since their paws are overridden.
- Preview: `anim_director.html?config=<test json>` loads any recipe file.

### Dance breaks (§19)
- `enterDance(clock)` / `exitDance()` add a live break window in master time. `opts.dance` or `cfg.dance` = `{start, end}` adds a scripted break (deterministic `?t=`), and `opts.danceClockAt(songT)` supplies its beat clock.
- During a break, recipe time pauses and `recipeTime` reports the paused value. Objects that are held or carried are parked on the support 5 cm in front of their rat, then picked back up on exit.
- `opts.danceDriver(id, clock)` returns either a layers array or `{layers:[{clip|name,time,weight}], root:{x,y,z,yaw}, look:[x,y,z], face:{...}, feet:{L,R}}`, crossfaded over `danceFade` (1 s). Without a driver, the rats idle_breathe.
- `danceData()` returns `{layout, surfaces, obstacles, rats, places}` as plain arrays. `rig.setFace(values, w)` blends an external face; unknown keys are ignored. `readAnimMeta` also merges `dance_meta`.
- On enter, `propsApi.setBurner(prop_wok|prop_pot, 0.2)`; on exit it is restored to 1.

### `content/scene/animation.json` (+ `content/scene/animation/<unit>.json` fragments)
- **places:** `{socket|stand|node|ref, at (fallback), offset, yaw, y, inside, pending}`. `pending: "<who ships it>"` marks a known missing socket or stand. It logs `[director:pending]` at info level, not a `[director]` warning. A missing `stand` falls back to the real support under `at`, never to the riser's height in mid-air.
- **Support pass (§23a, runtime):** after separation, every rat's root is kept on what is really there:
  - never below the static height grid;
  - standing on a broad resting object (board, towel, at least 10 cm a side) that is under it;
  - stepped out of a small one (a tomato, the mug, the salt bowl);
  - moved back onto footing when it is over an edge.
  Hops and inside tuck-ins are skipped.
- **Footing (plan time):** walk targets and homes meant for the static surface move to the nearest spot within 20 cm that is cleanly on it: off the raised lip beside the range, back from an edge. A spot hanging in the air (more than 15 cm above whatever is below it, such as the fridge handle's height past the counter) drops to the nearest support up to 12 cm lower. Spots on dynamic stands are left alone.
- **Height grid:** 2 cm cells, up to 16 levels each, either winding, with thin lips caught by walking the triangle edges. `ground(x, z, y, reach)` returns the highest level at or below `y + reach`.
- **Pick and put below the support:** when the object is lower than the rat's support (the colander in the sink), or the spot has no footing at all (the carton on a fridge shelf), the rat reaches from the rim. That is the last point toward the object with its centre and flanks still on its own level.
- **roster:** `{id, home, idle}`. **16 cooks (§24a)**: chef, taster, seasoner, cracker_1/2, scorer, blancher, peeler_1/2, chopper, scallion_wash, scallion_cut, noodle_cook, porter_a/b, plater. A new rat is one roster line plus a task; the director uses whatever the roster holds. `userLookRat` (default: first rat) follows the hovered poster.
- **cycle:** 600 s (recipe ends ~515 s; three prep tracks start at t = 0). `fill`, `reactions`, `bake` as above.
- **objects:** `{id, type, state, at|in, slot}`
- **tasks:** `{id, after, at, steps}`. The step vocabulary is in the director.js header.
- **surfaces:** support boxes, used for feet, tails and drops
- **cycle** (s)
- **obstacles:** optional extra blockers `{name, at|place, size:[w,h,d]}`; `obstacleIgnore: [prop_*]`; `ratRadius` (default 0.028). Walks route around every `prop_*` node that has `col_*` proxies (the props v2 contract). The box of an adopted object follows it, and boxes are skipped while the object is held or carried. A step can pass `straight: true` to skip routing. Loose resting objects are circles of their baked size. A tighter way is taken when the roomy one is a real detour (`routeTight: false` turns that off). `hopFirst` (default on): going down to a far spot, hop off at the edge first, then walk.
- **Rat separation:** walking rats yield to one another and to standing rats at runtime. It is a pure function of t, so `setTime` stays deterministic.

## Consumed
- **rat.glb (character):** the §9 skeleton and shape-key names. The prop.L/R grip bones may rest in any orientation, since tool frames are absolute.
- **props.glb (props):** `col_*` collision proxies under `prop_*` nodes, used for walk routing; `dyn_<type>` and `dyn_<type>_<state>` nodes (stand-ins are used when missing), `stand_<rat>` with `socket_stand_top`, and the sockets named in `animation.json` places (`socket_burner_*`, `socket_board_center`, `socket_fruit_bowl`, ...).
- **kitchen.glb (environment):** `socket_burner_0..3`, `socket_window_sill`, `socket_board_center`, the fridge door hinge, and the faucet lever.
- **Engine:** calls `createDirector`, passes `ratFactory` from rat.js `createRat`, and calls `update`/`setTime`.

## Previews
- `tools/web/anim_sheet.html?clip=<name>&rig=1&propsglb=...&model=...&ratjs=...` renders a contact sheet with arcs.
- `tools/web/anim_director.html?t=5,60,...&cam=diorama&kitchen=...&propsglb=...&model=...` renders director timelines.

### Authored station poses (QA allowlist by schedule segment, not by time)
Contacts inside these are the job itself. Match them with `director.stateOf(rat, t).clip` (and the object), so the entries survive any retime:
| rat | clip(s) | object(s) | why |
|---|---|---|---|
| plater | `portion_lead`, `ladle_lead`, `ladle_pour_lead` | `bowl_1..3`, `colander`, `plating_spider`, `ladle` | scooping/ladling into the bowls |
| scallion_cut | `sprinkle` | `bowl_1..3` | greens sprinkled over the bowls |
| noodle_cook, porter_a, porter_b | `noodle_stir_lead`, `drop_in`, `tip_pot_a`, `tip_pot_b` | `pot`, `colander` | stirring / draining the pot |
| chef × taster (rat_rat, on the crate) | `wok_stir`/`wok_stir_partner`, `wok_fold`/`wok_fold_partner`, `slide_out`/`slide_out_partner`, `taste_lead`/`taste_partner` | each other, `wok`, `wok_spoon` | the two-rat wok crew |
| any rat | `eat`, `eat_b`, `eat_c` | `bowl_1..3` | head over its bowl while eating |
