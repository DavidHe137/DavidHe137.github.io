# Environment / fridge unit: agent notes (§22)

Generator: `tools/blender/gen_fridge.py` (tunables in `T` at the top), textures: `tools/blender/tex_fridge.py`.
Facts: `docs/facts/environment-fridge.json`. Shots: `docs/shots/environment/fridge/`.

## Problem → Workaround → Where it applies
- **Interior liner walls rendered pitch black.** The case side/top boxes' inner faces were coplanar with the liner
  walls (steel facing into the cavity, z-fighting the liner and reflecting nothing). → cull the inner faces of the case
  boxes (`cull="-z,+x"` etc.). → Any hollow appliance/cabinet built from a solid shell box + an inner liner.
- **A liner needs inward-facing, coved surfaces; `box()` only builds outward boxes.** → `open_box()` in gen_fridge:
  `box_bm` → delete the open face → `reverse_faces` → `bmesh.ops.bevel` on the 2-face edges only (boundary edges
  excluded) → smooth by angle. Gives moulded HIPS-looking coves in ~1k tris. → Liners, sinks, drawer tubs.
- **`tube()` radius callables get t = index/(n-1), not arc length.** With stations crowded near the ends (for round
  end caps) a t→coordinate formula is wrong. → precompute per-station radii and return `rs[round(t*(n-1))]`
  (`_end_radii`). → Any capsule/rounded bar made with `tube`.
- **Sockets that ride moving nodes.** `kitchen_build.main()` re-parents every socket to `kitchen`. → sockets carry an
  extra `parent_node="fridge_door_l"`; the (proposed) lead patch parents them to `groups["node:"+parent_node]` keeping
  the world matrix (`matrix_parent_inverse.identity(); matrix_world = mw`). Setting only `matrix_parent_inverse =
  parent.matrix_world.inverted()` after re-parenting from another parent LOSES the old parent's transform.
- **Props' fridge magnets are static** (`prop_fridge_dressing`, props track): once the doors are nodes, the magnets
  must be parented to `fridge_door_l/_r` (by x < door split) or they float when a door opens. The test harness does
  this re-parenting for renders.
- **The generic `steel_brushed` grain reads as wood grain at fridge-door scale** (coarse 7 mm bands, high contrast).
  → `fridge_steel`: finer octaves (0.3-5 mm at a 0.6 m tile), ±1 % albedo, roughness 0.19 ± 0.03, sparse long
  scratches, fingerprint smudges. Vertical grain on doors, horizontal on the freezer drawer.

## Door swing (collision-checked by hand; keep when changing layout)
- Pivot = outer vertical edge on the front plane. A point (dx, dz) in door space goes to
  x' = dx cosθ + dz sinθ, z' = −dx sinθ + dz cosθ (left door, θ < 0).
- The meeting edge needs the liner inset 12 mm (vs 7 mm elsewhere) and the skin depth limited to 36 mm so the door's
  back corner radius from the pivot (0.449) stays under the distance to the neighbour door's edge (0.452).
- Door bins must lie inside the cavity opening (x0+wall … x1−wall) and end 60 mm before the meeting edge.
- Left door: the end panel (16 mm off the door edge, proud to z = 0.12) limits it to ~105°. Right door: the handle
  hits the room's side wall (x 3.05) past ~90°.

## Tuned values
- light_fridge: Cycles AREA 0.42 × 0.05 m, 7 W, 4500 K, at the ceiling LED panel, emitting down. EMIT_fridge strength 6.
  At 7 W the shelves read bright but not blown at AgX exposure 0; spill onto the floor is visible with a door open.
- Steel roughness 0.23 looked dull/greyish in the dark corner; 0.19 gives a soft vertical highlight.

## Perf
- Fridge unit ≈ 29k tris (doors 9.4k + 9.2k, interior 6.8k, case/cabinet ~3.6k in `room`). Textures: 2K steel set + 1K liner.
- Cycles 1200×750 @ 96 spp ≈ 2.5 min per shot on 4 cores.
