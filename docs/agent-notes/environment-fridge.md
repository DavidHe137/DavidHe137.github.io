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
- Door bins must lie inside the cavity opening (x0+wall … x1−wall) and end 60 mm before the meeting edge ON BOTH
  DOORS. (The right door's bins first started 22 mm from the edge: their back corner radius from the hinge was 0.46 m
  > 0.452 and they clipped the closed left door at 15–20°. Found by the automated swing check below, not by eye.)
- **Automated swing check** (do this after any door/bin change): load kitchen.blend, take each door node's world
  vertices, rotate them about the pivot in 5° steps (left 0…−105, right 0…+90) and count vertices inside the end
  panel (x < 2.034, z < 0.12), past the side wall (x > 3.05) or inside the other (closed) door's bounding box.
  `gen_fridge.swing_check()` (command in its docstring); it reports "SWING CHECK clear" at the final SHA.
- Left door: the end panel (16 mm off the door edge, proud to z = 0.12) limits it to ~105°. Right door: the handle
  hits the room's side wall (x 3.05) past ~90°.

## Gasket / case-front stack (z, glTF)
door front 0.080 → skin back 0.044 → liner back 0.018 → gasket bulb tip 0.002 = case flange front (`gasket_crush` 0.016).
Three tubes (bulb r 8 mm, outer bellows r 5.5 mm, dart r 3.5 mm) on rounded-rect paths: cheap and legible. A pale
gasket vanished against the white liner and a black one read as shadow; mid-grey 0.16 reads in close-ups.

## Critic loop (Blind critics, 6 rounds, scores 4 → 6)
- Consistent asks that paid off: grain out of the albedo (only roughness/normal), brighter + cooler liner, clear bins,
  frosted crisper cover, a legible gasket, bigger handles with escutcheons.
- Blind critics repeatedly claim modelled parts are "missing" when they are small/low-contrast at render scale
  (mullion, dyke, toe grille, hinge caps, crisper sliders). Tell them "only claim missing if sure", and fix legibility
  (contrast, size) rather than adding duplicate geometry.
- Thin clear plastic (transmission 1, rough < 0.1) reads as CHROME in Cycles. Rough 0.2+ or a solidified tub with
  rounded corners reads as plastic. Flat wedge-shaped bin sides read as folded sheet metal: use straight-sided tubs.
- Stopped at 6/10 on user direction (SPEC §23a: overall read, cuteness and no clipping matter more than photorealism).

## Tuned values
- light_fridge: Cycles AREA 0.42 × 0.05 m, 18 W, 5000 K, at the ceiling LED panel (2.50, 1.738, −0.21), emitting down.
  EMIT_fridge strength 14. In the engine (lead, d952a01): spot aimed (2.50, 0.75, 0.55), castShadow, off until a door
  passes 3°. 7 W read dim and grey next to the room; 18 W gives the cool-inside / warm-room contrast. The optional
  light_fridge_spill (22 W area at the opening) was not adopted (budget).
- Steel roughness 0.23 looked dull/greyish in the dark corner; 0.19 gives a soft vertical highlight.

## Perf
- Fridge unit ≈ 32k tris (doors 11.0k + 10.8k, interior 6.9k, case/cabinet ~3.8k in `room`). Textures: 2K steel set + 1K liner.
- Cycles 1200×750 @ 96 spp ≈ 2.5 min per shot on 4 cores.
