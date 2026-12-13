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

`install(root, ctx)` follows §11. The engine must set `renderer.localClippingEnabled = true`.

### `content/scene/animation.json` (+ `content/scene/animation/<unit>.json` fragments)
- **places:** `{socket|stand|node|ref, at (fallback), offset, yaw, y}`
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
