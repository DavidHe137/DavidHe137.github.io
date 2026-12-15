# Agent notes: assets track (phase 2, SPEC §25 diet)

Format: **Problem → Workaround → Where it applies**, plus learnings and numbers. Sub-unit notes:
`docs/agent-notes/assets-anim.md` (rat + clips), `docs/agent-notes/assets-backdrop.md` (skyline → backdrop).

## Measuring
- **"Transferred" must model the host.** GitHub Pages gzips `.glb` and `.hdr` (checked with `curl -D - -H 'Accept-Encoding: gzip'`
  on davidhe137.github.io: `content-encoding: gzip`), but NOT `.webp`/`.png`. → `tools/budget.mjs` serves glb/hdr/js/json
  gzipped and images raw. So the glTF JSON chunk and meshopt buffers cost ~⅓–⅔ of their raw size on the wire; WebP
  textures cost full size. Spend bytes on geometry/JSON before textures, not the other way round. → every size estimate.
- **Cache headers matter for the audit.** With `no-store` every prefetch-then-load doubled (40 MB "transferred").
  With `max-age=600` (GH Pages default) the real duplicates show: rat_anims.glb, lm_*.webp, ~12 JS modules (engine fixing). →
  budget.mjs prints duplicate fetches.
- Baseline @ 2bf2d22: 33.5 MB unique raw (40.1 MB with duplicate fetches); JS + fonts + CDN ≈ 1.2 MB of that.

## Props / kitchen "bake the look"
- **Atlas collapse beats per-material textures.** 217 materials → 48 with one 2048×1024 base atlas (101 KB WebP) + ORM
  atlas (17 KB). Detail per tile from a 32 px luminance-std probe: flat → 16 px swatch, detailed → 128 px, labels → 256 px.
  Solid swatches: put every vertex at the swatch CENTRE → zero UV derivatives → mip 0 → no bleed even on a tightly
  packed atlas. → any palette/atlas build (`tools/props_diet.mjs`).
- **AO + normal-map cavity folded into albedo** (`albedo *= 1 − 0.55·(1 − n.z)`) keeps the "grain" of normal-mapped
  surfaces at zero runtime cost. → props, kitchen dynamics.
- **props.js reads materials by NAME** (GLASS_, FOOD_ + extras sss/food_sat/food_gain, PAINT_, PAPER_jar_label,
  LIQUID_, HELPER_, LAMP_; record_player.js: VINYL_, MAT_acrylic). → atlas material names keep the class prefix;
  FOOD_ extras are bucketed (sss hue bucket + strength quarters) so they can merge (63 → ~27 FOOD materials).
- **The runtime props.js `mergeStatic` (high tier) can be done offline** with the same rules → `<root>_merged_<mat>`
  children; keep the source nodes as EMPTY nodes so names/sockets survive. 214 mesh nodes → 70 meshes.
- **Low-tier flatten in props.js turns atlas props white**: it colours with `material.color × extras.avg_color`;
  atlas materials have no avg_color. → engine: skip flattening for `material.userData.lean`. Shots therefore use
  `&quality=high` (SwiftShader auto-picks low).
- **Simplify with an ABSOLUTE world error, not gltf-transform's relative one.** `simplifyPrimitive` per primitive with
  `error = absErr / worldRadius` (world scale from the node matrices: meshopt quantisation moved scale onto nodes).
  0.6 mm props / 0.8 mm kitchen ≈ ⅓ px at 2 m, 1280 px, 50° fov. Thin meshes (wire, whisk, rack, grille, spoke,
  chopstick, tonearm…) are skipped by name — relative error collapsed the spider strainers to nothing.
  A collapse to 0 tris restores the backup primitive. → any decimation.
- **meshopt encoder "Assertion failed"** = a primitive simplified to 0 indices. → drop/restore empty prims before `meshopt()`.
- **JSON chunk float noise** (translation `0.043200002051889896`): `tools/glb_compact.mjs` rounds TRS/extras/factors
  (−10% JSON). Minor once gzip is counted.
- **Kitchen look bake** (`tools/blender/bake_look.py`): Cycles DIFFUSE (direct+indirect+colour) with ALL lights on
  (pendants included), normal maps ON, metals neutralised to dielectric (Cycles' diffuse pass is ~0 on metal),
  OIDN with albedo+normal guides, dilate 24, into the existing UV1 atlases. 2048², 64 spp: room 499 s, wall 214 s,
  counter 475 s, cabinets 124 s on 4 CPU threads (22 min total). Values are the same units the lightmap path rendered
  (`lm × albedo`), so an unlit material shows them directly under the engine's exposure (toneMappingExposure 2.0).
  WebP q80 @2048: cabinets 154 KB, counter 118, room 102, wall 72; @1024 they are ~45% of that.
- **libEGL missing** made Blender abort (exit 134) right after "Unable to initialize a Vulkan 1.1 instance". The
  AGENT_NOTES apt line needs `apt-get update` first in a fresh container.
- **bake_lightmaps.py parses sys.argv at import**: strip everything after `--` from sys.argv before importing it.
- **The current engine attaches lightmaps by NODE NAME** (lightmaps.json → kitchen_<g>), even onto the BAKED unlit
  materials. → the lean path must skip applyLightmaps; assets_compare's `--lean` prep clears `lightMap`.

## Env / posters
- HDR probes → SH9 (three.js SphericalHarmonics3 order, radiance projection, three's equirect convention
  u = atan(z,x)/2π+0.5) + box-filtered RGBE at 128×64 / 192×96 (28 + 60 KB) as drop-ins for HDRLoader → PMREM.
  Writing RGBE RLE by hand: runs ≥3 as `128+n, byte`, literals ≤128. Equirect must stay exactly 2:1 (use PIL "F"
  BOX resize per channel, not integer block means).
- Posters: drawn into ≤1400 px canvases, figure < 80% of it → 1100 px WebP q82: cdgs 1.5 MB → 92 KB.

## Numbers (raw / gzip as served)
See docs/contracts/assets.md "Before / after".

## Kitchen: bake FROM the engine, not from Cycles (later the same day)
- **Problem:** the Cycles look bake (DIFFUSE colour+direct+indirect, physically consistent with the lightmap units:
  counter hotspot matched three's spot analytically) still read orange on the brick where the engine renders cream.
  Turning the pendants off in the current engine barely changed the brick, so the gap was the engine's mix
  (lightmap × albedo, IBL spec scaled by lightmap luminance, its own albedo textures). → **Workaround:** render the
  engine's own materials in UV space (`tools/look_bake_three.mjs`): clone each material, chain its onBeforeCompile,
  and override `gl_Position = vec4(uv*2-1, 0, 1)` at the end of main (lighting still uses the real mvPosition, so spec
  is from the bookmark camera), DoubleSide, no depth, FloatType target, camera.layers isolate the mesh (lights must
  also be on that layer or they are not collected). → any "freeze the current look" bake in three.
- **Shadows in a UV bake:** the engine's ShadowCache and per-light `shadow.autoUpdate=false` keep stale maps →
  disable the cache and set `light.shadow.needsUpdate` for the bake; hide rats, dyn_*, obj_* (director objects).
- **Texel density:** kitchen_build's smart-project UV1 (0.004 margin, thousands of islands) left cabinets at 10% and
  the brick at ~4% of the wall atlas (window muntins took the rest). `uv_repack.py` average-scales islands, then
  scales each by sqrt(screen area / world area) over the bookmark cameras (clamped ×1/8..×8), then packs → brick ~20%.
  Blender bow-tie vertices (islands touching at one corner) get two UVs after packing → export UVs per triangle corner
  and split those vertices in node (`kitchen_uv2.mjs`; Blender also drops degenerate tris on import, so match triangles
  by vertex triple). `np.savez` → zip64 headers; write plain .npy for node.
- **Metal in Cycles bakes:** a LINKED Metallic socket is usually an ORM texture on a dielectric (41/82 materials) —
  treating it as metal darkened the whole room 5×.

## QA zero-defect gate, 2026-12-15 (integration 65066ac → claude/kitchen-v2-assets)
### Kettle footprint / burners
- **Three causes**, not one:
  1. The environment's Cycles lightmaps baked the kettle as a neighbour, leaving its occlusion on the deck, back guard and wall.
  2. The lean bake freezes view-dependent specular from the default camera, so the back pans mirrored the bright wall.
  3. The drip pans had ~185 texels each in UV2, because no bookmark looks down on the range, so bilinear bleed coloured them.
- **Fixes:**
  - `tools/blender/rebake_lightmaps.py` re-bakes chosen groups against the SHIPPED kitchen.glb. UV1 stays exact: kitchen_build's UV1 cache is gitignored, so a fresh build would not match the shipped lightmaps.
  - The kettle is dropped from the bake neighbours (`bake_common.MOVABLE_PROPS`).
  - `tools/lm_splice.mjs` splices the re-bake in only inside a world box around the old kettle spot: feathered, gain matched on a ring outside (0.959 cabinets, 1.014 wall). A whole-group swap moved texels everywhere by ±15–20%.
  - `uv_repack.py --extra-cams` adds top-down importance cameras (range, counter): ~3800 texels per pan.
  - `tools/lean_match_burners.mjs` scales each burner's steel_plain / brass_heat / porcelain / aluminium texels (+3 px) to the front-right burner's mean.
- **Failed attempt:** a top-down specular pass (`look_bake_three --top`) did NOT equalise the pans (back-left went white). It is off by default.
### Static props inside furniture (QA `static_prop_prop`)
- **Contacts:** the first guesses were wrong; read the gate's `at` point and walk the builder. The real contacts were:
  - the photo frame's easel leg and the guitar figurine's stand: the parent groups' −12°/−14° lean sank the feet ~7 mm;
  - the umbrella: a −9° lean put the handle 12 mm into the wall;
  - the basil, 14.6 mm into the window reveal;
  - the pothos vines, which reached a fixed 0.13 m along a slanted direction, so they dropped through the shelf.
- **Fixes:**
  - The feet compensate for the tilt, the umbrella leans −5.5°, the basil sits at z −0.728 (props.json), and the vines reach edge/|dir.y| + 3 cm with the direction capped at |y| ≥ 0.75.
  - `tools/props_replace.mjs` swaps only the rebuilt roots into props.glb (no global re-roll).
  - Verified with QA's own gate (`tools/web/audit.mjs` from claude/kitchen-v2-qa, `--root <this checkout> --phases geo`): 0 static_prop_prop.
### Process
- **A container restart dropped unpushed commits,** and `git push` after `checkout -B` had no upstream, so the error went unnoticed. → `git branch --set-upstream-to`, check `git ls-remote` after every push, and never report a hash before it is on the remote.
- Budget after: 4.047 MB.
- **Cookbooks z-fight (QA zfight_hint kitchen_room × prop_cookbooks):** the 25 cm stack ran through the 31 mm walnut
  fridge-surround panel (x 2.003–2.034) because the counter segment it sits on is only 20 cm (x 1.803–2.003). Shifting
  it made it hit the range; rotating it would collide with the salt cellar's spot. Fix: props.json `params.scale 0.75`,
  centred (x 1.808–1.996). Shot: docs/shots/assets/cookbooks_zfight.jpg. QA gate: 0 static_prop_prop, 0 zfight_hint.
- **Silent regression in prop rebuilds:** printed artwork (book spines, photos, jar labels) is rendered by
  `tools/blender/props_text.mjs` into assets/build/props_text; without it the builders silently SKIP those materials
  (a fresh container dropped PAPER_photo_0 and three PAPER_spine_* in 9a6db4c). → Run props_text.mjs before any
  props_build, and diff each rebuilt root's material set against the previous glb.
