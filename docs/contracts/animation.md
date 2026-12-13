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
- `solidBox(obj)` (export): the bounds of an object's solid geometry, skipping engine FX (`fx_*`, steam, haze), `col_*` proxies and depth-less transparent sheets. Use it instead of `Box3.setFromObject`, because an FX quad parented under the pot is 2 m wide.

`install(root, ctx)` follows §11. The engine must set `renderer.localClippingEnabled = true`.

### Held objects and parts
- A held object follows its clip's tool frame when `meta.tool.name === object.type` (any hand). When a clip with its own tool frame crossfades in or out, the held transform is blended across the fade.
- `move` from a held object starts at the releasing hand. It takes an optional `arc` (default 0.03 m).
- Objects may give `show: {state: childStateName}` to alias adopted `state_*` children (e.g. raw1..raw4 → state_raw, plus `levels`). Non-adopted dyn clones with `state_*` children also toggle them.
- Clip `extras.parts = {name: {node, bone, from, to, local:[x,y,z,qx,qy,qz,qw], offset:[...]}}`: between the `from` and `to` events the part rides `bone` at `local`; otherwise it follows the object at `offset`.
- A tool at rest (`at` a place) lies flat: tip along the place yaw, spine sideways, lifted by `restLift` (3 mm). Objects with `restUpright: true` (a utensil in a crock) stay upright.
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
- **roster:** `{id, home, idle}`. It has 25 rats, which is every id in the SPEC §18 table. The §18 heading says 26, but the table lists 25. A 26th rat is one roster line plus a task, and the director uses whatever the roster holds (`count` trims it by importance).
- **objects:** `{id, type, state, at|in, slot}`
- **tasks:** `{id, after, at, steps}`. The step vocabulary is in the director.js header.
- **surfaces:** support boxes, used for feet, tails and drops
- **cycle** (s)
- **obstacles:** optional extra blockers `{name, at|place, size:[w,h,d]}`; `obstacleIgnore: [prop_*]`; `ratRadius` (default 0.028). Walks route around every `prop_*` node that has `col_*` proxies (the props v2 contract). The box of an adopted object follows it, and boxes are skipped while the object is held or carried. A step can pass `straight: true` to skip routing.
- **Rat separation:** walking rats yield to one another and to standing rats at runtime. It is a pure function of t, so `setTime` stays deterministic.

## Consumed
- **rat.glb (character):** the §9 skeleton and shape-key names. The prop.L/R grip bones may rest in any orientation, since tool frames are absolute.
- **props.glb (props):** `col_*` collision proxies under `prop_*` nodes, used for walk routing; `dyn_<type>` and `dyn_<type>_<state>` nodes (stand-ins are used when missing), `stand_<rat>` with `socket_stand_top`, and the sockets named in `animation.json` places (`socket_burner_*`, `socket_board_center`, `socket_fruit_bowl`, ...).
- **kitchen.glb (environment):** `socket_burner_0..3`, `socket_window_sill`, `socket_board_center`, the fridge door hinge, and the faucet lever.
- **Engine:** calls `createDirector`, passes `ratFactory` from rat.js `createRat`, and calls `update`/`setTime`.

## Previews
- `tools/web/anim_sheet.html?clip=<name>&rig=1&propsglb=...&model=...&ratjs=...` renders a contact sheet with arcs.
- `tools/web/anim_director.html?t=5,60,...&cam=diorama&kitchen=...&propsglb=...&model=...` renders director timelines.
