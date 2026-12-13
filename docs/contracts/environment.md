# Environment contract (kitchen.glb), v2

Owner: the environment track (`claude/kitchen-environment`). Source of truth for placement: `content/scene/kitchen.json`. Facts: `docs/facts/environment.json`. Lighting and lightmaps: `assets/textures/lightmaps/README.md`.
All values are in glTF space (metres, +Y up, the camera looks −Z, and the origin is on the floor under the counter's front-centre). **Resolve everything by node name at runtime, never by hard-coded coordinates** (§21). Names marked  land with the §18 units. Until then they may be missing, so degrade gracefully.

## Nodes
| Node | What |
|---|---|
| `kitchen` | root |
| `kitchen_room`, `kitchen_wall`, `kitchen_counter`, `kitchen_cabinets` | static, lightmapped (TEXCOORD_1 + `lm_<group>.exr`) |
| `kitchen_glass` | window lites, material `GLASS_window` (rain.js target, §12) |
| `kitchen_emissive` | `EMIT_*` bulbs, LED diffusers, downlight lenses (bloom only, no light) |
| `pendant_shade_*` (meshes merged into `kitchen_room`) | pendant positions also in `lights.json → realtime` |
| `fridge_door_l`, `fridge_door_r`  | hinged nodes. The origin is on the hinge axis, and rotating about local +Y opens them (left door: negative angle; right door: positive). |
| `faucet_lever`  | pivoted node at the valve, `extras.axis` [1,0,0]. **Negative** rotation lifts the lever: 0 = off, `extras.full_flow_rad` = −0.6 = full flow. |
| `range_knob_0..4` | pivoted brass knobs. Rotating about local +Z turns them; `extras` give knob→burner mapping and angles |
| `oven_window` | tinted oven-door glass (not lightmapped) |
| `compost_bin`  | 30 L pedal bin, origin on the floor centre. Node `compost_bin_lid` pivots at the rear hinge: `extras.axis` [1,0,0], `open_rad` −1.25 (negative lifts the front). |

## Sockets (empties, local +Z out of the surface; sizes in `extras.w/h` in metres)
| Socket | Where / use |
|---|---|
| `socket_poster_0..3` | on the picture ledge (top y 1.05), leaning back 5°, centres about y 1.17–1.22 |
| `socket_poster_4..5` | second tier hung on the brick, y ≈ 1.5 |
| `socket_letterboard` | (0.02, 0.92, −0.592), bottom-centre, on the counter LEFT of the poster pier, leaning 14° on the window-sill nose, 0.22×0.17 m. It never overlaps the posters, which start at x 0.24 (checked from the default camera: its wall shadow ends at about x 0.15). |
| `socket_dish_rack` | (−1.08, 0.92, −0.30), drying-rack spot right of the sink |
| `socket_fridge_overflow_0..3` | fridge door faces (magnet prints). `extras.rides_on` names the door node. Re-parent at runtime with `door.attach(socket)` so the prints swing with the door. |
| `socket_burner_0..3` | grate top y = 0.955 at (1.23,−0.47) (1.62,−0.47) (1.23,−0.17) (1.62,−0.17). Index 2 = the wok (front-left), index 1 = the pot (back-right). |
| `socket_range_ledge` | walkable range back-guard top, y 1.01, z −0.656…−0.590 (6.6 cm); extras x0/x1/depth |
| `socket_oven_handle` | oven handle axis (the props towel drapes here) |
| `socket_napper_towel` | (−1.80, 1.00, −0.74) at the left end of the sill, the napper's dish-towel bed |
| `socket_sink_rim` | (−1.58, 0.92, −0.05), the walkable counter strip in front of the sink bowl |
| `socket_board_center` | suggested board spot (−0.35, 0.92, −0.30) |
| `socket_window_sill` | the walkable walnut sill, top y = 1.00, depth z −0.88…−0.615 (0.27 m) |
| `socket_record_player` | (−0.55, 1.00, −0.75), kept clear for the dance track |
| `socket_rope_anchor` | front edge of the open shelf (top 1.72, front z −0.40), where the rope team lowers the sugar jar |
| `socket_fridge_handle_low_l/_r`  | low grab points for two rats pulling a door |
| `socket_fridge_shelf_0..2`, `socket_egg_carton`  | interior shelf tops; the egg carton spot |
| `socket_tap_stream`  | spout tip, +Z pointing down the stream |
| `socket_sink_basin`, `socket_drain`  | bowl floor centre and drain |
| `socket_bin`  | compost/trash bin opening |

## Walkable surfaces for rats (§17)
The counter top is y 0.92 across x −2.0…1.05 and 1.8…2.0 (z −0.64…0). The window sill is y 1.00 and 0.27 m deep. The picture ledge is y 1.05, its groove is about 6 cm deep, and its lip is at z −0.575. The open shelves are at y 1.72 (0.26 m deep) and 2.18 (0.22 m deep). The range back guard top is y 1.01, about 4 cm deep (z −0.62…−0.58).

## Lights
See `lights.json`. Realtime: `pendant_0/1` (spots with shadows), `burner_glow`, and `light_fridge` *(planned; off until a door opens)*. Everything else is baked into the lightmaps. The engine must not add duplicates (README §1–§4).

## Versioning
Contract v2 (layout §14/§15). Renames keep an alias empty with the old name for one version.

## Delivery (files and graceful degradation)
| File | Use |
|---|---|
| `assets/models/kitchen.glb` | **Default.** WebP textures (768 px, 2K for the butcher block and window brick), meshopt + quantised, about 6.5 MB. Needs `EXT_texture_webp` (all WebGL2 browsers) and MeshoptDecoder. |
| `assets/models/kitchen.ktx2.glb` | **Low-VRAM tier.** KTX2/Basis ETC1S (colour, ORM and normals at high quality), meshopt + quantised, about 8.9 MB to download but about 6× less GPU memory. Needs `KTX2Loader` + transcoder (engine: `src/engine/assets.js`). If KTX2 init fails, fall back to `kitchen.glb`. Node and socket names are identical. |
| `assets/textures/lightmaps/lm_<g>.webp` | 8-bit sqrt-encoded lightmaps (default). `lm_<g>.exr` is the linear reference. See the lightmap README. |
Rebuild: `bash tools/blender/kitchen_make.sh --bake full`, then `bash tools/blender/kitchen_compress.sh`.

## Known limitation: draw calls (deferred, next version)
The model is currently **about 46 draw calls**, because the 43 lightmapped meshes each have their own material and lightmap. The engine asked for about 12 calls. That needs a few shared lightmap atlases and meshes joined per base material. It was deferred under §23c because it changes UV1 and therefore needs a full re-bake (about 45 min). Plan: extend `kitchen_build.join_groups` to merge by base material within each lightmap group. Animated and socketed nodes stay separate (fridge doors, faucet lever, bin lid, range knobs, oven window). Then pack the `node:*`/glass/emissive groups into a single "props" atlas. The node names in this contract won't change.
