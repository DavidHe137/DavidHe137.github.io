# Wok food look (番茄炒蛋): what worked (round 7)

The code is in `tools/blender/props_wokfood.py` and is self-contained. It no longer uses the props_cook curd/tomato/scallion helpers, which are now unused. Scene budget: about 20.5k tris across the three states, with one 128 px normal map and one 128 px tomato texture.

## Colour (AgX)
- **AgX caps yellow saturation.** Calibration swatches in the wok, shot in the lab, all landed at about `#e0b060`..`#e8c67c` on screen, whatever the albedo or `food_sat` (1.0 to 3.5). Blue never dropped below about 0x50. `#F5C842` is not reachable in this light. Measured side effects:
  - A higher `food_sat` moves the hue toward orange or peach and makes it lighter.
  - Darker albedo turns mustard.
  - Lemon or green-yellow albedo turns olive in shadow.
- **The egg setting that reads best is butter-yellow.** Vertex colour `#e2d000..#f2e200`, `food_sat` 2.0, plus:
  - a small yellow emissive (0.06), which keeps shadows from going olive;
  - wrap-SSS `#ffd000` at 0.35;
  - roughness 0.32 with coat 0.45 at coat roughness 0.08, for the wet sheen.
- **Do not darken yellow by multiplying toward black**, because it turns olive. Occlusion tints toward warm brown instead.

## Shapes
- **Egg = crumpled omelette sheet** (`curd_sheet`): a polar grid, 32 segments, with a capsule-like cross-section.
  - Puffy middle; thickness tapers to about 45% at the rim. Lobed and torn outline, with a rim ruffle (k 5..7).
  - On about 65% of pieces larger than 1.2 cm, one big soft fold is laid back over the top. The fold is done on the FLAT sheet. Dome and crumple are then added as a function of the final xy, so the flap and the layer under it bulge together without self-intersection. The flap's underside colouring flips, so its browned side shows.
  - **Thickness scales with size** (`0.0045 + 0.2*size`, capped at 9 mm). Thin sheets read as chips. Thick small pieces read as nuggets, potato or dumplings.
- **Tomato = rounded box mapped into a sphere sector** (`tomato_wedge`, `cube_grid(5)`, superellipse m 3.6). The skin arc, the two cut faces and the core are distinct faces.
  - UV = (along, depth) puts a cut-face texture on the cut faces: pale core, jelly seed pocket with seeds, red wall, deep-red skin row.
  - **What made it read as tomato:** roll each wedge so one cut face is horizontal on top (`pi/2 + w/2`) and the seed pocket faces the camera. Skin-up wedges read as red candy or strawberries. Seeds on the skin read as strawberry.
- **Sauce = polar mesh** (16x48). Height is floor + thin base + low dome. It climbs to `pile - 1.2 mm` (capped) wherever there are pieces, so it fills the gaps and rises up their edges. The orange oil rim covers the outer 12%.
- **Scallion = short thick tube** with separate faces: green wall, pale cut faces, dark bore. Each is seated on the flattest of 6 candidate spots, tilted to the pile gradient and sunk by 30% of its height. A few sit on the steel just outside the sauce.

## Placement
- **`Pile` height map** (2 mm cells) holds the floor plus everything placed so far.
- **Each piece:** random yaw and tilt, drape onto the floor (conform), then lift by the 88th percentile of (pile - z) × 0.6..0.8, so soft pieces nest a little. Spots run from the outside inward, so the pile mounds in the middle.
- **Final state:** 5 tomatoes are dropped last, so they sit on top of the egg.
- **Final state, egg staining:** the egg is stained orange within 9 mm above the sauce surface and within about 1 cm of tomato vertices (KD tree).
- **Skin curls:** they read as red confetti or shards in the final state, so they appear only in saucy, flattened.
