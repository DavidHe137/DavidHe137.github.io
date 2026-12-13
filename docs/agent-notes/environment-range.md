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
