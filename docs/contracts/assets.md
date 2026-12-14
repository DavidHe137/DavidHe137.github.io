# Assets contract (lean assets, SPEC §25), v0 — draft while phase 2 is in flight

Owner: the assets track (`claude/kitchen-v2-assets`). Owns `assets/**`, `tools/blender/**`, `tools/budget.mjs`,
the `tools/*_diet.mjs` generators. Consumers: the engine (`?render=lean`), props/director code that reads names.
Every file below is GENERATED; rebuild commands are listed per file. Never hand-edit a glb.

## Budget audit
`node tools/budget.mjs ["/kitchen.html?render=lean"] [--json out.json] [--limit 5]` serves the repo like GitHub Pages
(gzip for html/js/json/css/**glb/hdr**, not for webp/png — measured with curl on davidhe137.github.io; `max-age=600`),
loads the page in headless Chromium, sums CDP `encodedDataLength` of every response (CDN + fonts included), prints
totals by type/origin, the top files, duplicate fetches, and exits 1 over `--limit` MB.

## Files (lean set)
| File | Replaces | Contract |
|---|---|---|
| `assets/models/props_lean.glb` | props.glb | same node / socket / extras names; materials collapsed (below) |
| `assets/models/kitchen_lean.glb` | kitchen.glb + lm_*.webp | same node / socket / extras names; statics are BAKED_ (below); no lightmaps |
| `assets/models/record_player_lean.glb` | record_player.glb | same names (`col_record_player`, `VINYL_*`, `MAT_acrylic*` kept) |
| `assets/env/env.json` + `kitchen_probe_128.hdr`, `kitchen_window_reflection_192.hdr` | `assets/hdri/*.hdr` | drop-in RGBE for HDRLoader/PMREM + SH9 |
| `assets/papers/<id>.webp` | `<id>.png` | content/papers.json `image` should point at the .webp |
| `assets/backdrop/**` | skyline.glb | see the backdrop section (backdrop unit) |
| `assets/models/rat.glb`, `rat_anims.glb`, `rat_dances.glb` | in place | drop-in (anim unit); fur/matte meshes in `rat_full.glb` |

## Materials (lean): keyed by material-name prefix; `extras.lean.kind` repeats it
- **`BAKED_<group>`** (kitchen statics `kitchen_room|wall|counter|cabinets`): `KHR_materials_unlit`.
  `baseColorTexture` (TEXCOORD_0 = the old UV1 atlas, sRGB) holds the baked exit radiance:
  `radiance_linear = srgbToLinear(texel) * extras.lean.radiance_scale` — Cycles DIFFUSE (direct + indirect + colour,
  normal maps on, ALL lights incl. the pendants) = what the lightmap path rendered as `lm * albedo` + direct light.
  Feed it straight into the engine's exposure/grade; do not light it. `metallicRoughnessTexture` (¼ res) = spec map
  (G roughness, B metal) for an optional env reflection (`F_schlick * env(R, rough)`); unlit ignores it.
  No NORMAL / TANGENT attributes (compute if a shadow-receive shader wants them).
- **`<CLASS>_atlas[_ds][_mask|_blend][_n]`** (props, kitchen dynamics, record player): MeshStandard. One shared
  `atlas_base` (sRGB) + `atlas_orm` (R 1, G roughness, B metal) per file; factors are 1. AO and normal-map cavity
  are multiplied into the albedo. CLASS keeps the prefix props.js reads: `FOOD_` (extras sss / sss_strength /
  translucent / food_sat / food_gain, bucketed), `PAPER_jar_label` (no shadow), `PAINT_` (no shadow), `MAT_` otherwise.
- **Kept as authored, textures folded into factors**: `GLASS_*` (incl. `GLASS_window`, rain.js target), `LIQUID_*`, `ICE_*`,
  `HELPER_*`, `LAMP_*`, `EMIT_*`, `VINYL_*`, `MAT_acrylic*`, anything transmissive or emissive.
- Not present any more: normal maps, sheen, clearcoat, specular, ior on atlas materials; `extras.avg_color`
  (props.js low-tier flatten needs a change: atlas materials should keep their map, see engine notes).

## Geometry
- Simplified with an absolute world error (`--error`, default 0.6 mm props / 0.8 mm kitchen ≈ ⅓ px at 2 m, 1280 px),
  thin meshes (wire, whisk, rack, grille, spoke, chopstick…) are skipped. Quantised (KHR_mesh_quantization,
  position 12-bit) + EXT_meshopt_compression: needs `MeshoptDecoder` (as today).
- props: the high-tier static merge of props.js `mergeStatic` is done offline: each merge root gets
  `<root>_merged_<material>` children; the source nodes stay as EMPTY nodes (names, transforms, sockets intact).

## Rebuild
```
node tools/props_diet.mjs                                    # props.glb -> props_lean.glb
node tools/props_diet.mjs assets/models/record_player.glb assets/models/record_player_lean.glb --atlas 1024 --tile 128 --label 256
bash tools/blender/kitchen_make.sh                           # (or just its build steps) -> assets/build/kitchen.blend/.glb
blender -b assets/build/kitchen.blend -P tools/blender/bake_look.py -- --size 2048 --samples 96
python3 -I tools/blender/look_encode.py --size 1024 --q 80
node tools/kitchen_diet.mjs                                  # -> kitchen_lean.glb
python3 -I tools/env_diet.py                                 # HDR -> SH9 + small RGBE
node tools/posters_webp.mjs                                  # posters -> WebP
node tools/assets_compare.mjs --tag props --swap /assets/models/props.glb=/assets/models/props_lean.glb --query "&quality=high"
```
