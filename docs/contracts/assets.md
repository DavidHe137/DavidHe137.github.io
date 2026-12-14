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

## Before / after (bytes on the wire, gzip as GitHub Pages serves; tools/budget.mjs, 2026-12-14)
Whole page, current render path: **16.33 MB** (raw 33.5 MB). Whole page with every lean file swapped in
(`--swap`, see below): **6.70 MB**, of which 1.47 MB is skyline.glb + 1.19 MB lightmaps that `?render=lean` does not
load → **≈ 4.04 MB lean**, JS + CDN + fonts (≈ 1.07 MB) included. Target ≤ 5 MB.

| Asset | Before | After | File(s) |
|---|---|---|---|
| skyline | 1.467 MB (5.66 raw) | 0.318 MB | assets/backdrop/* (6 WebP layers + masks + json) |
| kitchen + lightmaps | 4.598 + 1.187 MB | 0.857 MB | kitchen_lean.glb (BAKED_ look @2048, 95k tris, 15 materials) |
| props | 2.559 MB | 0.727 MB | props_lean.glb (48 materials, 127k tris) |
| rat_anims + rat_dances | 3.360 + 1.069 MB | 0.442 + 0.259 MB | in place (86 + 28 clips) |
| rat | 1.145 MB | 0.101 MB | in place (lowpoly only; rat_full.glb has the fur/matte meshes) |
| record player | 0.357 MB | 0.027 MB | record_player_lean.glb |
| HDR probes | 2.545 MB | 0.082 MB | assets/env/* (+ SH9 in env.json) |
| posters | 1.552 MB | 0.112 MB | assets/papers/*.webp |
| **assets total** | **≈ 19.8 MB** | **≈ 2.93 MB** | |

Reproduce: `node tools/budget.mjs /kitchen.html --swap "/assets/models/kitchen.glb=/assets/models/kitchen_lean.glb,/assets/models/props.glb=/assets/models/props_lean.glb,/assets/models/record_player.glb=/assets/models/record_player_lean.glb,/assets/hdri/kitchen_probe.hdr=/assets/env/kitchen_probe_128.hdr,/assets/hdri/kitchen_window_reflection.hdr=/assets/env/kitchen_window_reflection_192.hdr,/assets/papers/cdgs.png=/assets/papers/cdgs.webp,/assets/papers/acs.png=/assets/papers/acs.webp,/src/world/skyline.js=/tools/web/backdrop_shim.js"`

## Kitchen bake: the engine-side bake is the shipped one
`kitchen_lean.glb` is baked FROM THE ENGINE (tools/look_bake_three.mjs: the real three.js materials — albedo, normal
maps, lightmap, realtime pendants + shadows, IBL; specular as seen from the `default` camera — rasterised in UV2).
A Cycles look bake (tools/blender/bake_look.py, kept) disagreed with the engine's lightmap + realtime + IBL mix (brick
read orange instead of cream). UV2 = UV1 re-packed with texel density following on-screen size over the bookmark
cameras (tools/blender/uv_repack.py → tools/kitchen_uv2.mjs). Rebuild:
```
blender -b -P tools/blender/uv_repack.py && node tools/kitchen_uv2.mjs && node tools/look_bake_three.mjs && node tools/kitchen_diet.mjs
```
radiance_scale = 3.0. Known differences (docs/shots/assets/kitchen_*.jpg): the posters close-up brick is a bit softer;
view-dependent glints are frozen at the default view (pendant shade from `wide`); faint baked shadows in lm_wall
(already in today's look) stay.

## Engine to-dos found on the way (sent to the engine track)
- main.js prefetch fetches skyline.glb, lm_*.webp and HDRs even when lean won't use them; rat_anims.glb and ~12 modules
  are fetched twice.
- rig.js retargetClips samples only at track 0's times; LoopOnce for the end key; createRat merge:false needs rat_full.glb.
- props.js low-tier flatten turns atlas materials white (no extras.avg_color): skip when `material.userData.lean`.
- lighting.js applyLightmaps attaches lightmaps to kitchen_<g> by node name: skip BAKED_ materials.
- content/papers.json should point at the .webp posters.
