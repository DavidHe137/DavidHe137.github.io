# Animation track contract (§21)

## What the page loads: baked clips

`assets/models/rat_clips.bin` (kitchen, 64 clips) and `rat_dance_clips.bin` (dances, 27) are what a visitor gets; `rat_anims.glb` and `rat_dances.glb` are only the source.
`node tools/bake_clips.mjs` (5 s) corrects them, makes the clips that come from code, fits the ankles to the feet of `rat.glb` and keeps the keys that matter (0.15°, 0.04 mm).
Only clips that some script names are in the files. Run it after a change to `rat.glb`, the two glbs or `idle_clips.js`, and when a script starts to use another clip;
`node tools/build.mjs --check` fails when they are out of date. Format and reader: `src/characters/clips_file.js`.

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
- `stateOf(id, t?)` returns `{kind, clip, airborne, inside}`. Checks should exempt `airborne` rats (mid-hop) from float/stacked, and `inside` rats (a deliberate tuck-in such as the napper under its blanket) from sunk.
- `poke(id, point)` (§25f): the rat reacts in place over the cycle: root untouched, crossfade (`reactions.fade`, 0.3 s) into a reaction clip and back, look at `point`, face. Pokes within `reactions.memory` (8 s) escalate through `reactions.levels` (startle `chef_react` → `look_around` → `sniff` grumpy → face turned away, cheeks puffed); up to 3 neighbours within 0.4 m glance over (head only). If the paws hold something, or a crew job, walk or hop needs the body, only head and face react. Engine form: `poke(id, {point, camera, kind, t})` (or `poke(id, point)`) → `true` if it reacted; `pokeInfo(id, arg)` → `{id, level, glancers}`. `hover(id|null, point)`: the hovered rat glances at the pointer. `lookAt(point|null)`: rats that are only watching (fill beats) within 0.45 m glance at the cursor (expires 2 s after the last call). `pickables()` → `[{id, object, radius: 0.07}]`. `ratOf(object3d)` maps a picked mesh to a rat id; `reacting` lists ids mid-reaction. Live only (not in `?t=` shots).
- `stage`: the compiled script (`problems`, `cues`, `ends`, `last`, and the measures its lints use).
- `solidBox(obj)` (export): the bounds of an object's solid geometry, skipping engine FX (`fx_*`, steam, haze), `col_*` proxies and depth-less transparent sheets. Use it instead of `Box3.setFromObject`, because an FX quad parented under the pot is 2 m wide.

`install(root, ctx)` follows §11. The engine must set `renderer.localClippingEnabled = true`.

### What the rats do
`docs/contracts/stage.md`: the script (`content/scene/stage.json` and its stations), its steps, and the tools that write and check it.
The room it is planned on is `content/scene/stage.collision.bin` (cfg `collision`: height grid, surfaces, static boxes, resolved places; cells
2 cm, up to 16 levels), written by `node tools/stage_collision.mjs` from the full render scene. Run it after a change to the kitchen or the static props.

### Held objects and parts
- A held object follows its clip's tool frame when `meta.tool.name === object.type` (any hand). When a clip with its own tool frame crossfades in or out, the held transform is blended across the fade.
- `move` from a held object starts at the releasing hand. It takes an optional `arc` (default 0.03 m).
- Objects may give `show: {state: childStateName}` to alias adopted `state_*` children (e.g. raw1..raw4 → state_raw, plus `levels`). Non-adopted dyn clones with `state_*` children also toggle them.
- Clip `extras.parts = {name: {node, bone, from, to, local:[x,y,z,qx,qy,qz,qw], offset:[...]}}`: between the `from` and `to` events the part rides `bone` at `local`; otherwise it follows the object at `offset`.
- A tool at rest (`at` a place) lies flat: tip along the place yaw, spine sideways, its lowest point on the support plus `restLift` (0.6 mm). The yaw is turned in 90° steps until the whole laid-flat footprint is on the support. A `put` at a place that declares a `yaw` uses it (not the rat's facing), so the rest pose matches the object's start pose across the cycle wrap. Objects with `restUpright: true` (a utensil in a crock) stay upright.
- A release event may carry `at: [x, y, z]`, the object's position in rat-local axes (x left, y up, z forward). The following `move` starts exactly there.
- PROP_AXES also covers egg, egg_shell and salt_cellar (dyn +Z tip / +Y top → clip +Y / +Z).

### Clip events → FX
- Every act's meta events (looping clips repeat them) are laid out on the cycle. `director.onEvent(fn)` or `opts.onEvent` receives `{t, rat, clip, name, data, pos}` as recipe time passes them in `update()`; `setTime` warm-up does not fire them. `director.eventsBetween(a, b)` lists them.
- Names in use: splash, steam, pour, scoop, contact, crack, split, drop, release, sprinkle, chop, lift. Engine/props can key FX (splash, steam puffs, streams, falling greens) off them.

### Two rats at one thing (§20b)
- The lead clip carries the tool frame and says where the partner stands (`meta[clip].crew.partnerAt`) and holds (`crew.gripLocal`); partner clips are body rhythm only, since their paws are drawn to the tool.
- Without `gripLocal`, the paws go to `socket_grip_<g>` (or `socket_<name>`) of the moving tool.
- `meta.parts[key].frames`: per-frame tuples for a part that comes off (half an egg shell).

### Dance breaks (§19)
- `enterDance(clock)` / `exitDance()` add a live break window in master time. `opts.dance` or `cfg.dance` = `{start, end}` adds a scripted break (deterministic `?t=`), and `opts.danceClockAt(songT)` supplies its beat clock.
- During a break, recipe time pauses and `recipeTime` reports the paused value. Objects that are held or carried are parked on the support 5 cm in front of their rat, then picked back up on exit.
- `opts.danceDriver(id, clock)` returns either a layers array or `{layers:[{clip|name,time,weight}], root:{x,y,z,yaw}, look:[x,y,z], face:{...}, feet:{L,R}}`, crossfaded over `danceFade` (1 s). Without a driver, the rats idle_breathe.
- `danceData()` returns `{layout, surfaces, obstacles, rats, places}` as plain arrays. `rig.setFace(values, w)` blends an external face; unknown keys are ignored. `readAnimMeta` also merges `dance_meta`.
- On enter, `propsApi.setBurner(prop_wok|prop_pot, 0.2)`; on exit it is restored to 1.

## Consumed
- **rat.glb (character):** the §9 skeleton and shape-key names. The prop.L/R grip bones may rest in any orientation, since tool frames are absolute.
- **props.glb (props):** `col_*` collision proxies under `prop_*` nodes, used for walk routing; `dyn_<type>` and `dyn_<type>_<state>` nodes (stand-ins are used when missing), `stand_<rat>` with `socket_stand_top`, and the sockets named in the places of `stage.json` (`socket_burner_*`, `socket_board_center`, `socket_fruit_bowl`, ...).
- **kitchen.glb (environment):** `socket_burner_0..3`, `socket_window_sill`, `socket_board_center`, the fridge door hinge, and the faucet lever.
- **Engine:** calls `createDirector`, passes `ratFactory` from rat.js `createRat`, and calls `update`/`setTime`.

## Previews
- `tools/web/anim_sheet.html?clip=<name>&rig=1&propsglb=...&model=...&ratjs=...` renders a contact sheet with arcs.
- `node tools/stage.mjs shot` and `moments`: the finished scene.
