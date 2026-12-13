# Props track, produce unit: tomatoes, green onions, noodles

Generator: `tools/blender/props_produce.py` (module `BUILDERS`, loaded by `props_build.py`).
Facts: `docs/facts/props_produce.json`. Tunables are the `TOM`, `BOWL`, `DISHES`, `SCAL` and `NOOD` dicts at the top of the generator (SPEC §21).

```
blender -b --factory-startup -P tools/blender/props_build.py -- --only tomato_states,tomato_wedge,tomato_skin,fruit_bowl,scallion_bunch,scallion_whites,scallion_greens,scallion_dishes,noodle_bundle,noodles_cooked
```

## What it exposes
| builder | root node | contents |
|---|---|---|
| `tomato_states` | `dyn_tomato` | `state_whole`, `state_scored`, `state_blanched`, `state_peeling`, `state_peeled`. Extras `states`, `state` (default `whole`), `mass` 0.13, `col_sphere` r 0.0325. Stem up (+Y), X cut on the bottom. |
| `tomato_wedge` | `dyn_tomato_wedge` | 1/8 of a peeled tomato, tomato frame (axis +Y). Origin at the volume centroid. 16 g. |
| `tomato_skin` | `dyn_tomato_skin` | curled peel petal for the compost bowl, 2 g. |
| `fruit_bowl` | `prop_fruit_bowl` | turned walnut bowl (26 cm) at world (-0.70, 0.92, -0.48) (taken from `content/scene/props.json` if an entry exists) + 5 whole tomatoes; `socket_fruit_0..4` at each tomato centre (4 is the top one). |
| `scallion_bunch` | `dyn_scallion_bunch` | 6 scallions + blue rubber band; `state_whole`, `state_rinsed` (wet stalks + ~80 droplets). It lies along +X with the roots toward -X. 110 g. |
| `scallion_whites` / `scallion_greens` | `dyn_scallion_whites` / `dyn_scallion_greens` | flat-bottomed heaps of 80 / 82 rings, about 6 cm across. |
| `scallion_dishes` | `prop_scallion_dishes` | two 7.6 cm dishes, `scallion_dish_white` (x-) and `scallion_dish_green` (x+). The pile meshes `scallion_dish_whites` and `scallion_dish_greens` carry morph `level` (0 = empty, the default; 1 = heaped). `socket_dish_<kind>` sits at the floor centre. |
| `noodle_bundle` | `dyn_noodle_bundle` | 24 x 2.5 cm, long axis +X, paper band at x=0, `socket_carry_a/b` at x=±0.08. 100 g. |
| `noodles_cooked` | `dyn_noodles_cooked` | glossy nest 12 cm x 3.3 cm, 200 g, flat-ish bottom, with 4 loose strands. |

Triangles (file / rendered): tomato_states 14.4k (one state is visible at a time, about 2.7-4k), wedge 1.6k, skin 0.35k, fruit_bowl 9.5k / 17.4k (two tomato meshes instanced five times), scallion_bunch 11.0k (rinsed shares the leaf, root and band meshes), whites 2.6k, greens 3.9k, dishes 9.0k (white rings have 9 sides), bundle 3.0k, cooked 12.8k. **Total about 68k in the files, about 81k rendered.** That is a little over the 60k brief, and the scallion roots (1.4k) and nest strands are the next things to trim.
Textures are 1024x512 (tomato skin, flesh, cut), 1024 (bowl wood), 512x256 (rings), 128x512 (scallion), 64x512 (noodles).

## Problems → workarounds
- **The props_lab framing is off for small dyn props.** `tools/web/props_lab.html` shifts the isolated dyn node up (`position.y += 0.92 - b.min.y`) but frames the camera without calling `updateMatrixWorld`, so a 6 cm prop is framed about 3 cm low and appears cut off. → I used a patched copy in the git-ignored folder `assets/build/produce_dbg/lab.html`, which adds `isolate.updateMatrixWorld(true)` after the shift and imports `/src/world/props.js` absolutely. Where it applies: every small dyn prop. The lab owner should apply the one-line fix.
- **The lab shows every state at once.** It makes all meshes under the isolated node visible. → A debug driver exported each state alone (or the states lined up along X) into `assets/build/produce_dbg/`. It is not committed; recreate it by importing `props_produce`, deleting the other `state_*` children and calling `L.export_glb`.
- **Material caches dangle across builders.** `props_build.py` resets the blend between builders and only clears `props_hero._mcache`. A module-level cache then raises `ReferenceError: StructRNA of type Material has been removed`. → Each builder is wrapped in `_fresh()`, which clears `_mc` first. This applies to any new props_* module with its own cache.
- **Shared meshes and in-place transforms.** When states share mesh data (the rinsed scallions reuse the whole state's leaves), `data.transform()` must run once per mesh, not once per object. → The code tracks `done` mesh names. glTF reuses the mesh and the file triangles stay put.
- **montage made the screenshots look posterised.** ImageMagick `montage` writing PNG quantised the contact sheets, which looked like texture banding. → Write sheets as `.jpg`. The renders themselves were clean.
- **The `col_*` offset frame.** `L.collider(offset=...)` takes glTF coords: (bx, bz, -by) of a Blender offset.
- **props_build adds `col_box` and mass to static props automatically** (lead's change). The fruit bowl and dishes got one without any code here.
- **`L.lathe` now decimates profiles** (`PROF_MIN` 4 mm, `SEG_K` 0.6, lead's change). The tomato, wedge and petals use their own grid (`grid_obj`), so they are unaffected. The bowl, dish, core and band lathes do pass through it; their rim fillets survive because of the turn-angle rule.

## Techniques that worked
- **The tomato is one parametric surface** (`TomShape.pts(th, t)`: an oblate profile, stem dimple, flatter blossom end, 4-6 shoulder lobes, slight tilt). The skin is 4 strips between the X arms, joined by welding. The whole and scored states weld into one closed surface. The blanched and peeling states keep the strips separate where they are cut or torn (the `tear` logic: an edge stays open while `t < max(arm, t_h of both neighbours)`). All states share one UV layout (u = angle, v = profile fraction), so the X slit, wrinkles and shoulder streaks are painted in UV with metric distances (`dp = r(t)·sin(dθ)`).
- **Peeling = fold + mirror.** A free petal makes a semicircular fold of radius `rf` (1.4 mm) at its hinge latitude, then mirrors the skin above the hinge, standing off by `2·rf` plus a `tipc·q²` tip curl. My first two tries were curvature integration (petals looped into blobs or handles) and a pure outward curl (petals hung below the fruit); both looked wrong.
- **Blanched = lift.** The corners at the X lift by up to 1.6 mm with `(1-t/t_h)^1.6`, the slit opens to 2.2 mm, and a flesh cap sits 0.4 mm under the skin. The skin is glossier (rough 0.17-0.22) and has wrinkles parallel to the cut edges in the normal map.
- **Tomato skin values:** base #7c120a..#a82a16 (sRGB), with shoulders lerped toward #5e1e0c at 55%. AgX plus the warm pendants still render it as a believable vine-ripe red. Roughness is 0.34 + 0.05·noise + 0.05·shoulder (about 0.3-0.45), with no clearcoat; the coat is what made the first pass look plastic. Pale specks stay at 12% or less (at 28% the fruit looked like a strawberry). SSS is #ff3a18 at 0.55. Flesh: #7e1206..#9c2410, rough 0.13, SSS 0.75. Brighter flesh read as salmon pink under the warm light.
- **Calyx:** 5-6 sepals, each a 6-sided flat sweep (width 3.4-4.2 mm, thickness about 0.3 mm, length 10-15 mm) laid on the surface along its normal, with the tip curling `s³`. The colour is a dark olive #2e3816..#4c5824 that browns toward the tip. Long thin sepals (2 cm, 2.5 mm wide) looked like grass.
- **The wedge cut face is one texture function in (s, t)** (s from axis to skin, t from bottom to top), `_cut_fields()`. The same function displaces the cut-face vertices (a gel bulge of 0.6 mm) and paints the texture. Seeds sit only near the placenta (within 9 mm of the columella axis); seeds spread over the whole locule looked like a pickle.
- **Settling the fruit bowl:** each tomato is dropped onto the analytic inner surface, `z = max(z_in(ρ_v) - v_z)` over its vertices. The bottom four shrink their ring radius until the first overlap with a neighbour, tested against an inflated ellipsoid (R·1.02). The fifth is binary-searched down onto the four. There are no intersections, and the sockets are exact.
- **Height-field stacking (`HField`)** handles everything that lies on other things: leaves on leaves, rings in a heap, noodles on the nest. Smooth each strand's z along its length *while clamping to the height field* (`z = max(req, smooth(z))`). Without the smoothing, leaves zig-zag. With too much (30+ iterations), noodles bridge in straight lines over the core instead of hugging it; about 14 iterations is the sweet spot for noodles and 40 for leaves.
- **Ring heap shape:** cap new rings under a soft cone envelope (`heap_h` 14-15 mm) and re-sample their spot. A plain Gaussian scatter on a height field builds towers.
- **The `level` morph for the piles:** the basis sinks each ring to just under the floor (`floor - r - 0.6 mm`), and the full key is the heaped pose. Partial levels read as a lower heap. Rings at level 0 are hidden inside the dish foot or counter.
- **The cooked noodle nest** is 38+4 swept strands (5 sides, about 11 mm steps) over a hidden dome core. The core texture is coiled strands running around it (stripes along u with a round height profile and a normal map), so the gaps read as more noodles. With a plain or speckled core, the gaps showed as a brown blob.

## Open issues / ideas
- `dyn_tomato` is also produced by `props_station.tomato_dyn` (the first-pass tomato, builder `tomato_dyn`). Drop that builder (or rename one) before packing, or the pack will hold two `dyn_tomato` nodes.
- The scallion leaves are closed tubes with no visible hollow at a cut end; the rings show the hollow. The rubber band does not dent the stalks.
- The noodle strands still kink in places; a spline resample after the height-field pass would fix it. The nest is generic and is not conformed to the colander or bowl shapes.
- Droplets use `GLASS_water_droplet` (transmission). If the transmission pass is too costly, switch them to an opaque glossy material.

## Round 2 (blind food critic, 5/10) → changes
- **Wedge:** `wedge_mesh()` is solid. Its materials are assigned per part *before* the join, because remove_doubles can reorder faces. The cut faces now show a lighter pink-red wall (#de6048→#e8806a), red-orange jelly chambers with yellow-green seeds (#d8d06a, dark rim, greenish halo) and a pale core line (x < 1.3 mm). The flesh is matte-wet (rough 0.32-0.4, spec 0.45). The old flesh at rough 0.13 read as mirror plastic.
- **Peeling:** the `mode="curl"` petals (`_peel_curl`) leave the hinge toward the pole, curl outward at κ 140-175/m up to φ 2.6-3.1 rad, and carry a two-frequency crumple. They are 55% narrower than a quarter (torn edges). Gotcha: the blossom end is flattened, so near the pole d points *inward*. Hinges below t≈0.3 therefore make "legs" that stand on the counter. Keep t_h at 0.30-0.40. The skin is single-sided, and `inner_skin_layer()` adds a flipped, inset copy in matte pale `FOOD_tomato_skin_inner`. This removed the fold "seam" ring from the old fold model.
- **Scallions:** more saturated greens. The leaves taper (1-0.85t^1.5) and arch (4-11 mm) before resting. `SCAL["wilted"]` leaves (2) kink sideways, flatten and use `FOOD_scallion_leaf_wilted` (yellow-brown tip). The white shank is 7-10.5 cm, varies 0.8-1.12 in radius, and has a larger bulb swell.
- **Rings:** whites are 2-3.8 mm thick, pale green-white with SSS 0.9 and concentric cap rings, 10 sides. 30% of rings get a bias-cut slant (a shear of z by tan(20-37°)·x). Greens: 140 per pile, brighter #33861a..#4ea42a, with a lighter inner face. `heap_h` is 18-20 mm.
- **Noodle bundle:** 26 x 2.0 cm, cream #EDE3C8-ish straight strands, splay 3-7%. The band carries "手工挂面" plus "精制小麦面条", rasterised by `text_raster()`: a Blender FONT curve using `datafiles/fonts/Noto Sans CJK Regular.woff2` (FreeType loads woff2 fine) → to_mesh → loop triangles → 2x supersampled numpy fill. Gotcha: on the rotated band lathe, the canvas needs `[::-1, :]` (a u-flip only) before transposing, or the text renders upside down or mirrored. Check it with a front view.
- **Helpers for the wok builder:** `cooked_wedge(rnd, name, parent)` → a mesh object of about 330 tris (smoothed, slumped 0.78-0.86 in height, 12% wider at the base, wobble, origin at the centre of mass), with one material `cooked_wedge_material()` (an atlas: cut faces in u<0.5, saucy back in u>0.5). `scallion_ring(green=True)` → a hollow 8-sided tube (r 3 mm, h 2.6 mm, wall 26%, lighter inner face); `green=False` gives a 10-sided white slice.
- Triangles are now about 75k in the files (about 89k rendered). The extra green rings cost 2.8k x2. The nest strands and scallion roots are the places to trim.

## Round 3
- `dyn_tomato` adds `state_halved` (2 halves cut through the stem axis, on their backs, cut faces up, 1 cm apart) and `state_quartered` (4 quarters in a 2x2, skin down, cut faces in a V). `wedge_mesh(th0, span)` is now general. Each piece rotates so its radial bisector points down and the tomato axis lies along x; the state group is centred on the mean piece centroid. States: whole, scored, blanched, peeling, peeled, halved, quartered (tomato_states is about 23k tris in the file, only one state visible at a time).
- The peeled flesh is matte, roughness 0.48-0.6 (clamped 0.4-0.65), with faint septum lines (16%).
- The peel strip `dyn_tomato_skin` is 0.15 mm thick (single-sided `FOOD_tomato_peel_strip` #E04A2A-based, SSS 1.5, ridged wrinkles in the normal map, plus a matte inner layer). The grid is 32x12; wrinkle displacement above about 1/3 of the row frequency faceted the surface.
- Scallion whites are 6-8 mm across and 2-3 mm thick, greener-white, with tight concentric layers (9 per radius), a green heart and an outer skin ring, SSS 1.3.
