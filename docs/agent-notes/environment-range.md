# Environment / range-hood unit: agent notes (Problem → Workaround → Where it applies)

- **Per-vertex random jitter after a bevel makes cast iron look lumpy/foamy** (each bevel segment moves on its own). → Displace with a smooth, cm-wavelength sine field (`gen_range.jitter`), amplitude ~0.6 mm. → Any "hand-made / cast / uneven" look on bevelled geometry.
- **PIL `save(..., optimize=True)` fails with "Suspension not allowed here / broken data stream" on high-entropy JPEGs** (stipple normal maps). → `ImageFile.MAXBLOCK = 1 << 25` before saving. → tex_range.py, any noisy map through kitchen_textures.save.
- **Lead ORM maps carry metalness**: iron_orm B=0 (dielectric, rough ~0.73), steel/brass B=1. A material that takes an orm inherits its metalness. → Check `orm` channel means before reusing one for a different kind of surface.
- **`burner_glow` (realtime point light, 1700 K) sits 3 mm above the wok burner cap** and floods close-ups of the left grate orange. → Judge cast iron/enamel colour on the right burners; the wok covers the left one in the real scene.
- **Flame ports**: a lathe with segs = ports×6 and the verts at 2,3 of each 6 pulled inward 3 mm gives crisp narrow slots under the cap; ×4 with (1,2) reads as a gear.
- **Dark tinted oven glass**: two tinted transmissive panes (0.2) went pitch black. One tinted (0.42) outer pane + one clear inner pane + a lightish blue-black enamel cavity (0.035) shows a faint interior.
- **Coplanar trim over a slot hides the slot**: a vent frame whose face is proud of the slot boxes covered them (looked like a solid black band). Slots must be the frontmost layer.
- **Text in Blender headless**: `bpy.data.curves.new(type="FONT")` + `meshes.new_from_object(evaluated)` works with the built-in font; text lies in Blender XY facing +Z, so the same `rot_x_to_z()` used for knobs stands it up facing glTF +Z.
- **Perf**: 8 Cycles shots at 1200×750×64 spp with props ≈ 10–12 min on 4 cores; 6 shots at 800×500×32 ≈ 2 min.
- **Critics read any visible albedo/roughness streak on stainless as "wood grain"** (2 rounds, 4 critics). Close-up appliance steel: constant base + rough ~0.3, anisotropy 0.5, a very weak brush normal (0.05), no streaky ORM. Keep the streaky room-scale `steel_brushed` for far surfaces only.
- **Notched flame ports read as lit brass crenellation, not ports**, until a near-black core cylinder sits just inside the notch depth (`burner_core_*`, material `port_shadow`). Geometry alone isn't enough: the slot needs a dark back.
- **A 5-piece stile/rail oven door reads "Shaker cabinet"** to an appliance photographer. Use a one-piece skin with a rectangular opening (`frame_slab`: two bridged loops, bevelled as one solid) and set the glass nearly flush.
- **Big lathe UV swirl (cyl_uv) + anisotropy = "vinyl record"** on the spill bosses. Use an isotropic plain satin metal there.
- **A merged base can add textures your build doesn't make** (window_beam_col, sink_wall_col). Run every `tools/blender/tex_*.py` (the lead's kitchen_make.sh does) after each merge, or the build fails and renders silently come from the stale .blend.
- **Critic scores**: round 1: 5, 5; round 2: 5, 5 (same complaints: steel streaks, puck burner caps, soft grates, black oven window).
