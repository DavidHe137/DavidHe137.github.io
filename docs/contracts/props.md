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

## §18 object ids, states and sockets (v2, stable; add-only from here)
World positions are in `content/scene/props.json` (static props) — read them from the glb at runtime, don't copy them.

| Object id (node) | Kind | States (`state_*`) / morphs | Sockets & notes |
|---|---|---|---|
| `prop_pot` | copper pot, back-right burner (1.62, 0.955, −0.47) | child `prop_water`: morph `level` (0 = 3 cm, 1 = 12.5 cm); boil via `api.setBoil(0..1)` | `socket_pot_stir`, `socket_pot_rim`, `socket_flame`; steam auto |
| `prop_wok` | carbon-steel wok, front-left burner (1.23, 0.955, −0.17) | `wok_contents/state_empty` (oil), `state_scramble`, `state_saucy`, `state_final` | `socket_wok_center`, `socket_wok_rim`, `socket_flame`, `socket_steam`; `api.setWokSteam(v)` |
| `stand_chef` | crate at (0.985, −0.17), top y 0.987 (wok rim 1.032 − 0.045), fully on the counter | — | `socket_stand_top_chef` |
| `stand_reader` | matchbox (0.52, −0.42) | — | `socket_stand_top_reader` |
| `dyn_recipe_card` | card | — | `socket_hand_L`, `socket_hand_R` |
| `dyn_knife` | paring knife (props.js also exposes it as `dyn.paring_knife`) | — | handle z −0.048..0, edge y −0.018; `socket_hand_L`, `socket_tip`, `socket_edge` |
| `dyn_spoon` | tasting/stirring spoon 0.17 m | — | `socket_bowl` (z 0.11), `socket_hand_L` (z −0.04) |
| `dyn_spider` | spider strainer, basket r 0.05, 28 mm deep | — | `socket_basket` (basket floor), `socket_hand_L` |
| `dyn_ladle` | ladle | — | `socket_cup`, `socket_hand_L` |
| `dyn_chopsticks`, `dyn_chopsticks_long` | pair (each stick a child) | — | `socket_hand_L` |
| `dyn_egg` | hen egg | `state_whole`, `state_cracked` | — |
| `dyn_egg_shell_a`, `dyn_egg_shell_b` | shell halves after cracking | — | → compost |
| `prop_egg_carton` | 12-cell carton, 6 eggs, in the fridge | eggs are children `carton_egg_*` (hide as taken) | `socket_egg_<i>` |
| `prop_egg_bowl` | mixing bowl (0.66, −0.20) | contents `state_raw`, `state_beaten`; each with morph `level` | `socket_egg_bowl` |
| `dyn_scrambled_egg` | curds | — | goes into the wok / onto a plate |
| `dyn_tomato` | tomato | `state_whole`, `state_scored`, `state_blanched`, `state_peeling`, `state_peeled`, `state_halved`, `state_quartered` | `socket_grip_0/1` (flanks) |
| `dyn_tomato_wedge` | one of 8 wedges | — | clone 8× |
| `dyn_tomato_skin` | peel strip | — | → compost |
| `prop_fruit_bowl` | 5 tomatoes (−0.70, −0.48) | — | `socket_fruit_<i>` |
| `dyn_scallion_bunch` | 6 green onions | `state_whole`, `state_rinsed` | — |
| `dyn_scallion_whites`, `dyn_scallion_greens` | sliced piles | — | — |
| `prop_scallion_dishes` | two little dishes (−0.62, −0.12) | morph `level` on each pile | — |
| `dyn_noodle_bundle` | dried bundle (in the pantry jar group) | — | — |
| `dyn_noodles_cooked` | cooked tangle | — | clone per bowl / pot / colander |
| `prop_ice_bath` | bowl + water + ice (0.80, −0.46) | — | `socket_ice_bath` |
| `prop_colander` | in the sink (−1.58, 0.71, −0.31) | — | `socket_colander` |
| `prop_bowls` | 4 serving bowls `bowl_0..3` (movable, extras.movable) | — | `socket_bowl_contents` each |
| `prop_compost` | compost bowl (0.06, −0.50) | contents morph `level` | `socket_compost_drop` |
| `prop_sugar_jar` | on the 1.72 shelf (0.42, −0.49) under the environment's `socket_rope_anchor` (0.36, 1.72, −0.42), movable | contents morph `level` | `socket_jar_twine` (twine loop on the lid) |
| `prop_salt` | salt cellar (0.92, −0.55) | — | — |
| `prop_tool_rests` | — | — | `socket_rest_spider`, `socket_rest_ladle`, `socket_rest_chopsticks_long`, `socket_rest_knife`, `socket_rest_spoon` |

Runtime API: `api.setState(nodeOrName, state)`, `api.setLevel(nodeOrName, 0..1)`, `api.setBurner("prop_wok"|"prop_pot", 0..1)`, `api.setBoil(0..1)`, `api.setWokSteam(0..1)`, `api.burstSteam(_, seconds)`. Defaults: `state_whole` / `state_empty` / `state_raw` visible.
Collision: every prop/dyn root has a `col_*` child (`extras.shape`, `extras.dims`) and `extras.mass` (kg).

## Multi-rat grips (SPEC §20b, add-only)
Big tools carry `socket_grip_0..3` (child empties, extras.order 0..3) evenly spaced along the handle on its centre line, ordered from the butt (0) toward the working end (3):
`dyn_knife` (handle z −0.044…−0.004, plus `socket_brace_spine` at z 0.03 on the spine for the rocking partner), `dyn_spoon` (z −0.03…0.065), `dyn_ladle`, `dyn_spider`, `dyn_chopsticks`, `dyn_chopsticks_long` (butt end → 55% of length). Single-grip small items keep only the origin grip. Tool sizes stay at real-world scale (§16); crate height is frozen until character publishes reared height/paw reach.

## Extra stands (animation request, add-only)
| Stand | What | Where (origin, glTF) | Top |
|---|---|---|---|
| `stand_blancher` | upturned green tin can, r 0.042 | (1.756, 0.955, −0.392) — on the line from the pot centre through the requested spot, 3 mm clear of the pot wall (pot outer R 0.112) | y 1.062 |
| `stand_noodle_cook` | upturned red tin can, r 0.038 | (1.62, 0.955, −0.315), in front of the pot, ~5 mm clear | y 1.040 |
| `stand_porter_a` | kitchen sponge 9 × 6 × 4 cm | (−1.192, 0.92, −0.11) | y 0.96 |
| `stand_porter_b` | wooden block 9 × 6 × 4 cm | (−1.192, 0.92, −0.51) | y 0.96 |
All have `socket_stand_top`; `api.stands` finds stands at any depth (porters sit under `stand_porters_group`).
Two-rat food grips: `socket_grip_0/1` on `dyn_egg`, `dyn_tomato`, `dyn_tomato_wedge`, `dyn_egg_shell_a/b` at the flanks on the equator (±X, measured on the default state); long items (`dyn_scallion_bunch`, `dyn_noodle_bundle`) get them at ±30% along the long axis on top.

## Household dyn props (animation request)
| Node | What | Grip frame | Sockets |
|---|---|---|---|
| `dyn_sponge` | 9 × 6 × 3 cm sponge, green scrub side +Y | centre | `socket_grip_0/1` (±X) |
| `dyn_pastry_brush` | wooden pastry brush | origin at the handle end, +Z to the bristle tip (z 0.175) | `socket_grip_0..3` along the handle, `socket_bristle_tip` |
| `dyn_tea_towel_wad` | bunched blue-striped tea towel, corner trailing +X and down | bunch centre | `socket_grip_0/1`, `socket_corner` |
| `dyn_fridge_cord` | twine pull cord with a wooden bead | origin = knot on the handle, hangs −Y 0.28 m; parent it to the environment's fridge door at `socket_fridge_handle_low_l` | `socket_grip_0/1` (0.20 and 0.28 down) |
The compost bin below the counter is the environment's planned `compost_bin` (+ `socket_bin`), so props does not build a second one.

## Unique stand sockets (v3)
Every stand's top socket is now `socket_stand_top_<stand id>` (`_chef`, `_reader`, `_blancher`, `_noodle_cook`, `_porter_a`, `_porter_b`) so names survive the merge without GLTFLoader suffixes. `api.stands.<id>.userData.top` still resolves it (prefix match).

## Service props (animation / environment requests, add-only)
| node | what / where | sockets |
|---|---|---|
| `prop_serving_plate` | 24 cm plate the eggs slide onto, (0.88, 0.92, −0.12) | `socket_plate_center`, `socket_grip_0/1` (rim ±X) |
| `prop_scallion_board` | 20×13 cm bamboo board, (−0.85, 0.92, −0.20) | `socket_small_board` (top centre) |
| `prop_dish_rack` | wire rack on drip tray at env `socket_dish_rack` (−1.08, 0.92, −0.30), 2 plates + bowl drying | `socket_dish_rack` (slot in the tines) |
| `prop_napper_towel` | folded gingham towel at env `socket_napper_towel` (−1.80, 1.00, −0.74) | `socket_napper_bed` (hollow on top) |
| `prop_egg_bowl` | (adds) rim grips | `socket_grip_0/1` (rim ±X) |
| `dyn_egg` | (adds) end caps | `socket_grip_2` = `socket_end_pointed`, `socket_grip_3` = `socket_end_blunt` (long axis) |
| `prop_towel` | oven-handle towel on env `socket_oven_handle` axis | now has `col_box` + mass 0.06 |

## Stands v4 (animation r3/r4) and rest poses
| node | what / where | top |
|---|---|---|
| `stand_blancher` | two-rat tea tin 10 × 7 cm resting on the grate at (1.756, 0.955, −0.392), yaw 60 (long side faces the pot) | y 1.06 |
| `stand_ladle` | two-rat tea tin 10 × 7 cm on the front grate bar at (1.345, 0.955, −0.008) | y 1.001 |
| `stand_noodle_cook` | tin can on the grate (bar z −0.32 × finger x 1.62) at (1.62, 0.955, −0.315) | y 1.04 |
| `stand_porter_a/_b` | 7 cm steps (block + sponge / two blocks) at (−1.192, 0.92, −0.11 / −0.51) | y 0.99 |

The range top is a drip deck at y 0.920 with grate bars and fingers at 0.955, so stands rest on the bars.

`socket_rest_<tool>` (under `prop_tool_rests`) is a full rest transform: parent `dyn_<tool>` to it with identity local. The tool lies along the counter on its two lowest points (computed pitch/roll):
- spider (0.40, −0.07)
- spoon (0.18, −0.07)
- long chopsticks (0.26, −0.16)
- ladle (1.975, −0.40), pointing to the back
- knife on the board (−0.27, −0.36), on its side

`prop_sugar_jar` lid: `state_closed` (default) / `state_open` (lid upside down beside the jar).

## Colliders and the sloppiness check (SPEC §23a)
- Every static `prop_`/`stand_` gets one `col_box` = default-state visible AABB + 2 mm (no margin below), generated by props_build.
- dyn props keep authored non-box proxies (capsule/cylinder/hull) and get regenerated boxes otherwise.
- `node tools/blender/props_check.mjs` (needs `assets/build/env/kitchen.glb`, a copy of the environment's kitchen.glb) fails on:
  - a prop resting more than 2 mm off the kitchen surface under its contact cells (floating or sunk)
  - shared surface between static props (1 cm cells)
  - a col box that misses its visual by more than 6 mm or exceeds it by more than 12 mm
  - a tool rest pose that floats, sinks, hangs off an edge or overlaps a prop
- The current pack passes with 0 failures.

## Runtime additions (props.js)
- `api.getBurner(vessel)`, `api.onBurner(fn)`: fx.js ties wok steam to `setBurner("prop_wok", v)`.
- `api.burstSteam(where, seconds, t0)`: deterministic in t.
- `api.mergeStats`: load-time static merging.
  - Original nodes, sockets and col boxes stay, with their meshes hidden.
  - On low: textures are flattened to vertex colour, non-moving props become one mesh, and glass becomes one transparent mesh.
  - Movable props keep their own merged mesh: wok, pot, sugar jar, bowls, egg bowl, serving plate, colander, compost, boards, ice bath, scallion dishes.
- FOOD_* material extras:
  - `sss` / `sss_strength`: wrap-SSS
  - `food_sat`: lit-colour saturation, default 1.35
  - `food_gain`: per-channel lit-colour gain
- `socket_rest_<place>` carry extras.tool. The FX contract is docs/contracts/fx.md.
