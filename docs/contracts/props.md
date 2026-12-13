# Props track contract (v2, SPEC §16, §18, §21)

Owner: props track (`claude/kitchen-props`). Consumers: engine, animation/director, dance.

## Files
- `assets/models/props.glb`: one glb, root node `props`. Built by `tools/blender/props_build.py` (one GLB per builder into `assets/build/props/`) and merged by `tools/blender/props_pack.mjs`.
- `src/world/props.js`: `install(root, ctx)` → `{ api, update(dt, t), dispose() }`; `createProps()` for standalone use. API documented in the file header.
- `content/scene/props.json`: placement manifest (every static prop: builder id, world position, yaw, params). `tools/blender/props_layout.py` reads it, so moving a prop is a JSON edit plus a rebuild.
- `docs/facts/props.json`: real-world sizes with sources (SPEC §13).

## Node naming
| Pattern | Meaning |
|---|---|
| `prop_<name>` | static prop, exported in world placement |
| `dyn_<name>` | movable prop at the origin; origin = primary right-hand grip (tools) or centre of mass (food) |
| `stand_<rat id>` | rat stand; child `socket_stand_top` |
| `socket_<name>` | attach/target empties. GLTFLoader suffixes duplicates (`_1`, `_2`); look sockets up from their prop node |
| `state_<name>` | one visual state of a food item; exactly one sibling visible. `api.setState(node, name)` |
| morph target `level` | liquid/fill level, 0 = empty/low, 1 = full. `api.setLevel(node, v)` |
| `col_<box\|sphere\|capsule\|hull>` | collision proxy empty; extras `shape`, `dims` (box: full x,y,z; sphere: r; capsule: r, h along Y). Mass in the parent's extras `mass` (kg) |

## Grip convention (SPEC §16)
Origin = right-hand grip. Long axis = local **+Z**, working end toward +Z. Tool top (spine, concave face) = **+Y**. `socket_hand_L` = second hand. Food: origin at centre of mass, +Y up.

## Materials (prefix → runtime treatment in props.js)
`FOOD_*` wrapped-diffuse SSS from extras `sss` [r,g,b] + `sss_strength`; `LIQUID_*` animated where known (`LIQUID_water` boil, `LIQUID_stew`); `GLASS_*` transmission/volume from extras; `HELPER_*` hidden; `PAINT_*`/decals no shadows.

## Units and frames
Metres, glTF Y-up, camera looks −Z, origin on the floor below the counter front-centre.
