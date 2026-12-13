# Environment / window-wall unit: agent notes (SPEC §22)

Owner files: `tools/blender/gen_steel_window.py`, `tools/blender/gen_room.py`, `tools/blender/tex_window.py`,
`tools/blender/bake_window_reflection.py`, `assets/hdri/kitchen_window_reflection.hdr`, `docs/facts/environment-window.json`,
`docs/shots/environment/window/`.

## Rebuild
```sh
python3 tools/fetch_assets.py && python3 tools/blender/kitchen_textures.py
python3 tools/blender/tex_window.py                    # window_brick, window_brick_ext, window_steel, window_beam (~40 s)
blender -b -P tools/blender/kitchen_build.py           # needs the lead's one-line GR.materials() call (below)
blender -b assets/build/kitchen.blend -P tools/blender/bake_window_reflection.py   # 1024x512, 256 spp, ~3 min (--quick: 20 s)
```
Lead file change needed (kitchen_build.main, right after `materials()`): `import gen_room as GR0; GR0.materials()`.
`gen_room.materials()` redefines `brick_paint` (same name so the README/COLOR_0 path is unchanged), adds `brick_exterior`,
`bluestone`, `beam_timber`, `steel_lintel`, and calls `gen_steel_window.materials()` (`steel_window`, `bronze_hw`, `glazing_putty`).

## Window reflection: README section for the engine (SPEC §12)
`assets/hdri/kitchen_window_reflection.hdr` is a 1024×512 linear-radiance equirect of the lit room (every light, emissive
bulbs visible, static props), shot from `capture` with the glass hidden. Same units as `kitchen_probe.hdr` and the
lightmaps, so it needs no exposure fudge. Its orientation is three.js equirect (`u = atan(d.z, d.x)/2π + 0.5`,
`v = asin(d.y)/π + 0.5`, HDRLoader default flipY), with +X at the image centre.
Parameters (data, §21; the script prints them as `WINDOW_REFLECTION_JSON` and reads overrides from
`content/scene/kitchen.json → window_reflection`):
```json
{"file":"kitchen_window_reflection.hdr","capture":[-0.6,1.4,1.0],"box_min":[-2.6,0.0,-0.87],"box_max":[3.05,3.0,4.0],
 "intensity":1.0,"surfaces":2,"f0":0.04}
```
Composite on `GLASS_window` as a box-projected (parallax-corrected) reflection with Schlick Fresnel, added on top of
the transmitted city. Do this before rain.js distorts it, or let rain.js offset `R` by the droplet normal:
```glsl
uniform sampler2D tWinRefl; uniform vec3 uCap, uBoxMin, uBoxMax; uniform float uReflI; // uReflI = intensity * surfaces
vec3 V = normalize(vWorldPos - cameraPosition);
vec3 N = vec3(0.0, 0.0, 1.0);                         // the lites face the room (+Z); use the droplet normal if rain.js has one
vec3 R = reflect(V, N);
vec3 tA = (uBoxMax - vWorldPos) / R, tB = (uBoxMin - vWorldPos) / R;
vec3 tF = max(tA, tB); float t = min(min(tF.x, tF.y), tF.z);
vec3 d = normalize(vWorldPos + R * t - uCap);
vec2 uv = vec2(atan(d.z, d.x) * RECIPROCAL_PI2 + 0.5, asin(clamp(d.y, -1.0, 1.0)) * RECIPROCAL_PI + 0.5);
float F = 0.04 + 0.96 * pow(1.0 - clamp(dot(-V, N), 0.0, 1.0), 5.0);
outgoing += texture2D(tWinRefl, uv).rgb * F * uReflI;  // linear, before tone mapping (AgX, exposure 2)
```
- Use the sharp top mip (the glass is smooth); blur only where rain.js fogs the condensation band.
- The box's −Z face sits on the glass plane (z −0.87), so rays starting on the glass work without special cases.
- Expected look: about 8% at normal incidence, so the pendants and the warm counter read as soft ghosts over the dark
  city, getting stronger toward the window edges as the view grazes. If it fights the skyline, lower `intensity`,
  but keep F.
- Re-bake whenever the lights or the layout change (it's cheap). The capture point is a compromise between the default
  and diorama cameras. Box projection keeps the pendants roughly in place from any viewpoint in the room.

## Learnings
- **Blender `to_track_quat("-Z", "Z")` is degenerate** (the track and up axes are the same), and it silently rolls a
  panorama camera 90°. → Use `to_track_quat("-Z", "Y")` for a camera, which puts local Y on world up. This bit
  `bake_lightmaps.bake_probe`: the committed kitchen_probe.hdr is sideways (reported to the lead). **Always check an
  equirect by projecting a known bright point** (a pendant bulb) with the target convention and reading the pixel
  (`hdrprev.py` pattern in my scratch: load with bpy.data.images, row 0 = bottom = three's v = 0).
- **world_uv box projection rotates brick 90° on reveal faces.** With the default grain "x", faces facing ±x fall into
  the "end grain" branch (u = y). → `gen_room.brick_uv` maps the reveals with `u = x_jamb ± (wall_z − z)`, so courses
  and perpends continue unbroken around the arris like real header/stretcher returns.
- **Brick must be drawn to real size, not taken from a photo.** The Poly Haven whitewashed brick tile read as giant bricks
  with an arbitrary bond. tex_window draws each brick (common bond, an exact 1.2768 m tile, joints aligned to the sill
  course via `brick_uv_offset`), so the window opening lands on whole courses.
- Painted-brick texture tuning: brick-edge wobble above about 2 px (1.2 mm) at 0.62 mm/px reads as "torn paper". Large
  paint-loss blobs read as decals and repeat visibly at a 1.28 m tile in the wide shot, so keep them rare (threshold
  0.80 on 3-cell noise) and put small flakes in clusters. Uniform flake noise looks like polka dots.
- Open grid sheets made with `bmesh.ops.recalc_face_normals` can point either way. → Flip by testing the normal
  against the intended direction (the jambs and arris in `back_wall`).
- numpy broadcasting trap: `(H,W) * mask[..., None]` silently makes an (H,W,W) array (64 GB). Parenthesise
  `(a * b)[..., None]`.
- Perf: tex_window total ≈ 40 s. The wall group is 33k tris (grid step 0.05 for COLOR_0) and beams with bolts add
  15k to room. A Cycles 1000×625 test shot at 48 spp ≈ 60 s on 4 cores.

## Rounds 2-5 (critic-driven), status at hand-off
- **Blind critic scores by round:** M1 4/4 → M2 5/5 → M3 6/5.5 → M4 6/5. They plateaued. Prompts are in the session
  transcript (persona A: "harsh feature-animation art director"; persona B: "architectural photographer who shot DUMBO
  lofts"). Scope notes that list what is NOT under review (the ceiling decking, the lighting, the city, the glass
  reflection) cut the off-target complaints a lot.
- **Critics often 'miss' details that exist:** beads, common-bond header courses, a 0.21 m reveal, the keep. At 1000 px
  and 64-96 spp, sub-centimetre detail doesn't resolve. Lesson: render review close-ups at 1600+ px. A detail that
  matters must read at 1/100 of the frame width.
- **What moved the scores:** a clear section hierarchy (frame 58 / mullion 38 / muntin 21 mm sightlines, with beads at
  8 mm). Small-lite factory division (`lites_across`, `top_muntin_y`). A proud sash (depth 54 mm) with three hinge
  knuckles. Sharp, chipped arrises instead of 14 mm rounds, which critics called "bullnose columns". A faked joint cast
  shadow in the brick colour plus AO only in the joints: mortar read as raised until then, and the normal map alone
  can't shadow. Dropping the apron: stool plus apron over the counter read as "stair treads".
- **Persistent complaint, not fully fixed:** black satin steel reads warm brown under 2900 K light. Albedo 0.011 with
  spec 0.35 helped. The rest is the light colour; the engine's grade can keep it neutral.
- Brass-coloured hardware reads "copper pipe". Oil-rubbed bronze (0.13, 0.085, 0.05) reads as hardware.
- Proposed lead data (kitchen.json): `room.beams_x = [-2.2, 0.9, 2.5]` with `beams_z = []` (beams bear into pockets
  in the brick on steel plates; critics asked for this repeatedly), and `window.sill.apron = false`. gen_room supports
  both layouts.
