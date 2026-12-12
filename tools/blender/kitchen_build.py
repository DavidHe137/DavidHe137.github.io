"""Build the kitchen architecture (environment track, SPEC §3/§5/§6).

    blender -b -P tools/blender/kitchen_build.py -- [--out assets/build/kitchen.blend] [--glb assets/build/kitchen.glb]

Builds every static architectural mesh in world placement (glTF space: metres, +Y up, camera looks -Z),
assigns PBR materials (textures from tools/blender/kitchen_textures.py), joins parts into lightmap
groups with a packed UV1 atlas each, adds the socket empties, saves a .blend for bake_*.py and
exports the glb.
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitchen_lib as K  # noqa: E402
from kitchen_lib import B, box, lathe, tube  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default):
    return argv[argv.index(name) + 1] if name in argv else default


OUT_BLEND = os.path.join(K.ROOT, arg("--out", "assets/build/kitchen.blend"))
OUT_GLB = os.path.join(K.ROOT, arg("--glb", "assets/build/kitchen.glb"))
rnd = random.Random(7)

# ===================================================================================== layout (§3)
COUNTER_Y = 0.92
COUNTER_T = 0.04
WALL_Z = -0.66
WALL_BACK = -0.96          # brick wall thickness 0.30 m
CEIL = 3.0
ROOM_X0, ROOM_X1, ROOM_Z1 = -2.6, 3.05, 4.0
WIN_X0, WIN_X1, WIN_Y0, WIN_Y1 = -2.0, 0.35, 1.00, 2.85
GLASS_Z = -0.87
RANGE_X0, RANGE_X1 = 0.75, 1.50
BURNERS = [(0.93, -0.47), (1.32, -0.47), (0.93, -0.17), (1.32, -0.17)]
SINK = (-1.86, -1.30, -0.52, -0.10)   # bowl x0, x1, z0, z1
FAUCET = (-1.58, -0.585)
SHELF_TOP = 1.72
HOOD = (0.70, 1.55, 1.52, -0.14)       # x0, x1, bottom y, front z
FRIDGE = (2.05, 2.95, 1.80, 0.08)      # x0, x1, height, front z
PENDANTS = [(-0.85, -0.30), (0.15, -0.30)]
PENDANT_Y = 1.88                      # bottom rim of the shade
DOWNLIGHTS = [(-1.6, -0.25), (-0.4, -0.25), (1.9, -0.25), (-1.3, 1.6), (0.6, 1.6), (2.3, 1.6), (-0.4, 3.2), (1.6, 3.2)]
BEAMS_Z = [0.95, 2.45]
POSTERS = [  # centre x, centre y, w, h  (salon hang over the shelf, fill order 0..5)
    (0.70, 2.17, 0.34, 0.44),
    (1.18, 2.03, 0.44, 0.33),
    (1.70, 2.13, 0.36, 0.45),
    (0.72, 2.61, 0.30, 0.30),
    (1.20, 2.47, 0.32, 0.42),
    (1.68, 2.56, 0.40, 0.30),
]


# ===================================================================================== materials
def materials():
    d = K.define
    d("oak_floor", col="floor_col.jpg", orm="floor_orm.jpg", nrm="floor_nrm.jpg")
    d("walnut", col="walnut_col.jpg", orm="walnut_orm.jpg", nrm="walnut_nrm.jpg", ao=False)
    d("butcher_block", col="butcher_col.jpg", orm="butcher_orm.jpg", nrm="butcher_nrm.jpg")
    d("butcher_end", col="butcher_end_col.jpg", orm="butcher_end_orm.jpg", nrm="butcher_end_nrm.jpg", ao=False)
    d("brick_paint", col="brick_col.jpg", orm="brick_orm.jpg", nrm="brick_nrm.jpg")
    d("plaster", col="plaster_col.jpg", orm="plaster_orm.jpg", nrm="plaster_nrm.jpg", ao=False)
    d("paint_trim", base=(0.78, 0.75, 0.69, 1), orm="grunge_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.15, ao=False)
    d("tile_cream", col="tile_col.jpg", orm="tile_orm.jpg", nrm="tile_nrm.jpg")
    d("steel_brushed", col="steel_col.jpg", orm="steel_orm.jpg", nrm="steel_nrm.jpg", nrm_strength=0.4, ao=False)
    d("steel_black", base=(0.018, 0.018, 0.017, 1), orm="black_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.25, ao=False)
    d("brass", base=(0.80, 0.56, 0.27, 1), orm="brass_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.2, ao=False)
    d("cast_iron", base=(0.025, 0.024, 0.023, 1), orm="iron_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.6, ao=False)
    d("enamel_black", base=(0.012, 0.012, 0.012, 1), rough=0.18, coat=1.0, coat_rough=0.04)
    d("enamel_white", base=(0.85, 0.84, 0.80, 1), rough=0.25)
    d("porcelain", base=(0.82, 0.80, 0.75, 1), rough=0.28)
    d("rubber", base=(0.02, 0.02, 0.02, 1), rough=0.7)
    d("aluminium", base=(0.75, 0.75, 0.75, 1), rough=0.35, metal=1.0)
    d("beam_wood", col="beam_col.jpg", orm="beam_orm.jpg", nrm="beam_nrm.jpg", ao=False)
    d("GLASS_window", base=(1, 1, 1, 1), rough=0.02, transmission=1.0, ior=1.52)
    d("GLASS_oven", base=(0.02, 0.02, 0.02, 1), rough=0.05, coat=1.0)
    d("EMIT_bulb", base=(1, 0.9, 0.75, 1), emit=(1.0, 0.72, 0.42, 1), emit_strength=40.0)
    d("EMIT_led", base=(1, 1, 1, 1), emit=(1.0, 0.76, 0.5, 1), emit_strength=12.0)
    d("EMIT_downlight", base=(1, 1, 1, 1), emit=(1.0, 0.82, 0.62, 1), emit_strength=25.0)
    d("cord", base=(0.03, 0.028, 0.026, 1), rough=0.8, sheen=0.5)
    d("toe_kick", base=(0.03, 0.025, 0.022, 1), rough=0.6)


# ===================================================================================== room shell
def room():
    G = "room"
    # floor: one slab, wide planks along z (toward camera), 1 UV = 1.7 m texture
    box("floor", ROOM_X0, ROOM_X1, -0.05, 0.0, WALL_Z, ROOM_Z1, "oak_floor", G, bevel=0, uv=dict(size=1.7, grain="z"))
    box("ceiling", ROOM_X0, ROOM_X1, CEIL, CEIL + 0.05, WALL_Z, ROOM_Z1, "plaster", G, bevel=0, uv=dict(size=2.0))
    box("wall_left", ROOM_X0 - 0.1, ROOM_X0, 0, CEIL, WALL_BACK, ROOM_Z1, "plaster", G, bevel=0, uv=dict(size=2.0))
    box("wall_right", ROOM_X1, ROOM_X1 + 0.1, 0, CEIL, WALL_Z, ROOM_Z1, "plaster", G, bevel=0, uv=dict(size=2.0))
    box("wall_front", ROOM_X0, ROOM_X1, 0, CEIL, ROOM_Z1, ROOM_Z1 + 0.1, "plaster", G, bevel=0, uv=dict(size=2.0))
    # baseboards
    for nm, a in (("bb_left", (ROOM_X0, ROOM_X0 + 0.016, 0, 0.13, -0.66, ROOM_Z1)),
                  ("bb_right", (ROOM_X1 - 0.016, ROOM_X1, 0, 0.13, FRIDGE[3] + 0.02, ROOM_Z1)),
                  ("bb_front", (ROOM_X0, ROOM_X1, 0, 0.13, ROOM_Z1 - 0.016, ROOM_Z1))):
        box(nm, *a, "paint_trim", G, bevel=0.003)
    # ceiling beams (reclaimed timber, rough-sawn) running along x
    for i, z in enumerate(BEAMS_Z):
        box(f"beam_{i}", ROOM_X0, ROOM_X1, CEIL - 0.24, CEIL, z - 0.09, z + 0.09, "beam_wood", G, bevel=0.008, segs=3,
            uv=dict(size=1.83, grain="x"))
    # recessed downlights: trim ring + baffle + emissive lens
    for i, (x, z) in enumerate(DOWNLIGHTS):
        prof = [(0.0, CEIL - 0.045), (0.035, CEIL - 0.045)]
        lathe(f"dl_lens_{i}", prof, "EMIT_downlight", "emissive", segs=32, cx=x, cz=z)
        lathe(f"dl_baffle_{i}", [(0.036, CEIL - 0.046), (0.045, CEIL - 0.01), (0.046, CEIL - 0.004)], "enamel_black", G, segs=40, cx=x, cz=z)
        lathe(f"dl_trim_{i}", [(0.046, CEIL - 0.004), (0.058, CEIL - 0.004), (0.060, CEIL - 0.001), (0.060, CEIL)], "enamel_white", G, segs=40, cx=x, cz=z)


def back_wall():
    G = "wall"
    t = WALL_Z
    pieces = [
        ("bw_left", ROOM_X0, WIN_X0, 0, CEIL),
        ("bw_below", WIN_X0, WIN_X1, 0, WIN_Y0),
        ("bw_above", WIN_X0, WIN_X1, WIN_Y1, CEIL),
        ("bw_right", WIN_X1, ROOM_X1, 0, CEIL),
    ]
    for nm, x0, x1, y0, y1 in pieces:
        o = box(nm, x0, x1, y0, y1, WALL_BACK, t, "brick_paint", G, bevel=0, uv=dict(size=1.3, offset=(0.13, 0.37)))
        # faces that are not the room-facing plane are reveal plaster
        o.data.materials.append(K.mat("plaster"))
        for p in o.data.polygons:
            c = p.center
            if not (p.normal.y < -0.9 and abs(-c.y - t) < 1e-4):
                p.material_index = 1
        K.world_uv(o, size=1.3, offset=(0.13, 0.37))
    # plaster reveal returns are rounded off with a slim bullnose bead
    for nm, pts in (("bead_l", [(WIN_X0, WIN_Y0, t), (WIN_X0, WIN_Y1, t)]), ("bead_r", [(WIN_X1, WIN_Y0, t), (WIN_X1, WIN_Y1, t)]),
                    ("bead_t", [(WIN_X0, WIN_Y1, t), (WIN_X1, WIN_Y1, t)])):
        tube(nm, pts, 0.008, "plaster", G, segs=12, caps=True)


def window():
    G = "wall"
    z0, z1 = GLASS_Z - 0.03, GLASS_Z + 0.04   # steel section depth
    bays = [WIN_X0 + (WIN_X1 - WIN_X0) * i / 4 for i in range(5)]
    fw = 0.05
    # perimeter frame
    box("win_frame_l", WIN_X0, WIN_X0 + fw, WIN_Y0, WIN_Y1, z0, z1, "steel_black", G, bevel=0.003)
    box("win_frame_r", WIN_X1 - fw, WIN_X1, WIN_Y0, WIN_Y1, z0, z1, "steel_black", G, bevel=0.003)
    box("win_frame_t", WIN_X0, WIN_X1, WIN_Y1 - fw, WIN_Y1, z0, z1, "steel_black", G, bevel=0.003)
    box("win_frame_b", WIN_X0, WIN_X1, WIN_Y0, WIN_Y0 + 0.055, z0, z1, "steel_black", G, bevel=0.003)
    # mullions (T-section: face + fin into the room)
    for i, x in enumerate(bays[1:-1]):
        box(f"win_mull_{i}", x - 0.024, x + 0.024, WIN_Y0 + 0.05, WIN_Y1 - fw, z0, z1, "steel_black", G, bevel=0.003)
        box(f"win_mull_fin_{i}", x - 0.006, x + 0.006, WIN_Y0 + 0.05, WIN_Y1 - fw, z1, z1 + 0.035, "steel_black", G, bevel=0.002)
    # transom and the lower muntin
    box("win_transom", WIN_X0 + fw, WIN_X1 - fw, 2.10 - 0.026, 2.10 + 0.026, z0, z1, "steel_black", G, bevel=0.003)
    box("win_transom_fin", WIN_X0 + fw, WIN_X1 - fw, 2.10 - 0.006, 2.10 + 0.006, z1, z1 + 0.03, "steel_black", G, bevel=0.002)
    box("win_muntin", WIN_X0 + fw, WIN_X1 - fw, 1.62 - 0.016, 1.62 + 0.016, z0 + 0.01, z1 - 0.01, "steel_black", G, bevel=0.003)
    # glazing beads on the room side + glass per lite
    rows = [(WIN_Y0 + 0.055, 1.62 - 0.016), (1.62 + 0.016, 2.10 - 0.026), (2.10 + 0.026, WIN_Y1 - fw)]
    for bi in range(4):
        xa = bays[bi] + (fw if bi == 0 else 0.024)
        xb = bays[bi + 1] - (fw if bi == 3 else 0.024)
        for ri, (ya, yb) in enumerate(rows):
            g = box(f"glass_{bi}_{ri}", xa, xb, ya, yb, GLASS_Z - 0.003, GLASS_Z + 0.003, "GLASS_window", "glass", bevel=0)
            bz = GLASS_Z + 0.003
            bw = 0.012
            for nm, a in (("l", (xa, xa + bw, ya, yb)), ("r", (xb - bw, xb, ya, yb)), ("b", (xa, xb, ya, ya + bw)), ("t", (xa, xb, yb - bw, yb))):
                box(f"bead_{bi}_{ri}_{nm}", a[0], a[1], a[2], a[3], bz, bz + 0.014, "steel_black", G, bevel=0.002, segs=2)
    # brass latch on the second bay's operable lite
    lx = bays[2] - 0.06
    box("latch_plate", lx - 0.012, lx + 0.012, 1.30, 1.38, z1, z1 + 0.006, "brass", G, bevel=0.002)
    tube("latch_lever", [(lx, 1.34, z1 + 0.006), (lx, 1.34, z1 + 0.03), (lx, 1.29, z1 + 0.04), (lx, 1.25, z1 + 0.042)], 0.006, "brass", G, segs=16)
    # deep walnut sill
    box("sill", WIN_X0, WIN_X1, WIN_Y0 - 0.035, WIN_Y0, GLASS_Z - 0.01, WALL_Z + 0.03, "walnut", "counter", bevel=0.004, segs=3,
        uv=dict(size=1.8, grain="x"))


# ===================================================================================== counter run
def shaker_front(name, x0, x1, y0, y1, G, kind="door", pull="bar"):
    """Shaker door / drawer front: frame (stiles + rails) around a recessed panel, with pull."""
    zf = -0.02          # face plane
    t = 0.02
    w, h = x1 - x0, y1 - y0
    fw = min(0.06, h * 0.24, w * 0.18)
    zb = zf - t
    # stiles run full height (grain vertical), rails between (grain horizontal)
    box(f"{name}_stile_l", x0, x0 + fw, y0, y1, zb, zf, "walnut", G, bevel=0.0025, segs=2, uv=dict(size=1.8, grain="y"))
    box(f"{name}_stile_r", x1 - fw, x1, y0, y1, zb, zf, "walnut", G, bevel=0.0025, segs=2, uv=dict(size=1.8, grain="y"))
    box(f"{name}_rail_b", x0 + fw, x1 - fw, y0, y0 + fw, zb, zf, "walnut", G, bevel=0.0025, segs=2, uv=dict(size=1.8, grain="x"))
    box(f"{name}_rail_t", x0 + fw, x1 - fw, y1 - fw, y1, zb, zf, "walnut", G, bevel=0.0025, segs=2, uv=dict(size=1.8, grain="x"))
    # recessed flat panel with a small chamfer
    box(f"{name}_panel", x0 + fw - 0.004, x1 - fw + 0.004, y0 + fw - 0.004, y1 - fw + 0.004, zb, zf - 0.007, "walnut", G,
        bevel=0.003, segs=2, uv=dict(size=1.8, grain="y" if kind == "door" else "x"))
    # pull
    zp = zf
    if pull == "bar":
        L = 0.16 if w < 0.55 else 0.24
        cx, cy = (x0 + x1) / 2, (y1 - fw / 2) if kind != "drawer" else (y0 + y1) / 2 + (0.0 if h < 0.2 else h * 0.18)
        if kind == "drawer" and h >= 0.2:
            cy = y1 - fw / 2
        for s in (-1, 1):
            lathe(f"{name}_post{s}", [(0.0045, zp - 0.0), (0.0045, zp + 0.032)] if False else [(0.0, 0.0), (0.006, 0.0), (0.0045, 0.004), (0.0045, 0.03), (0.0, 0.03)],
                  "brass", G, segs=20, cx=cx + s * L / 2, cy=0, cz=0)
            o = K.PARTS[-1]
            # lathe is about +Y; rotate to point along +Z and move into place
            o.data.transform(rot_x_to_z())
            o.data.transform(translate(cx + s * L / 2, cy, zp, cx + s * L / 2))
        tube(f"{name}_bar", [(cx - L / 2 - 0.02, cy, zp + 0.032), (cx + L / 2 + 0.02, cy, zp + 0.032)], 0.0065, "brass", G, segs=20)
    elif pull == "knob":
        cx = x1 - fw / 2 if kind == "door_l" else x0 + fw / 2
        cy = y1 - 0.07
        prof = [(0.0, 0.0), (0.008, 0.0), (0.0065, 0.006), (0.006, 0.016), (0.012, 0.024), (0.0155, 0.03), (0.0145, 0.036), (0.008, 0.039), (0.0, 0.0395)]
        lathe(f"{name}_knob", prof, "brass", G, segs=32)
        o = K.PARTS[-1]
        o.data.transform(rot_x_to_z())
        o.data.transform(translate(cx, cy, zp, 0))


def rot_x_to_z():
    from mathutils import Matrix
    # lathe axis is glTF +Y (Blender +Z); turn it to glTF +Z (Blender -Y)
    return Matrix.Rotation(math.radians(90), 4, "X")


def translate(x, y, z, _):
    from mathutils import Matrix
    return Matrix.Translation(B(x, y, z))


def cabinets():
    G = "cabinets"
    zf = -0.02
    # carcasses (hidden mostly), toe kick
    for x0, x1 in ((-2.0, RANGE_X0 - 0.005), (RANGE_X1 + 0.005, 2.0)):
        box(f"carcass_{x0:.1f}", x0, x1, 0.10, COUNTER_Y - COUNTER_T, WALL_Z + 0.02, zf - 0.02, "walnut", G, bevel=0.002, uv=dict(size=1.8, grain="y"))
        box(f"toe_{x0:.1f}", x0 + 0.004, x1 - 0.004, 0.0, 0.10, WALL_Z + 0.04, zf - 0.075, "toe_kick", G, bevel=0.002)
    g = 0.0035  # reveal between fronts
    y0, y1 = 0.10 + g, COUNTER_Y - COUNTER_T - g
    # sink base: pair of doors
    shaker_front("sinkdoor_l", -2.0 + g, -1.6 - g / 2, y0, y1, G, "door_l", "knob")
    shaker_front("sinkdoor_r", -1.6 + g / 2, -1.2 - g / 2, y0, y1, G, "door_r", "knob")
    # integrated dishwasher panel
    shaker_front("dw_panel", -1.2 + g / 2, -0.6 - g / 2, y0, y1, G, "door", "bar")
    # drawer stack
    hs = [0.32, 0.26, 0.18]
    yy = y0
    for i, h in enumerate(hs):
        top = yy + h - g if i < 2 else y1
        shaker_front(f"drw_a{i}", -0.6 + g / 2, 0.0 - g / 2, yy, top, G, "drawer", "bar")
        yy = top + g
    # door + drawer
    shaker_front("drw_b", 0.0 + g / 2, RANGE_X0 - 0.005 - g, y1 - 0.16, y1, G, "drawer", "bar")
    shaker_front("door_b", 0.0 + g / 2, RANGE_X0 - 0.005 - g, y0, y1 - 0.16 - g, G, "door_l", "knob")
    # right of range: drawers
    yy = y0
    for i, h in enumerate(hs):
        top = yy + h - g if i < 2 else y1
        shaker_front(f"drw_c{i}", RANGE_X1 + 0.005 + g, 2.0 - g, yy, top, G, "drawer", "bar")
        yy = top + g
    # finished end panels
    for x0, x1 in ((-2.0 - 0.0, -2.0 + 0.0), (2.0, 2.0)):
        pass


def counter():
    G = "counter"
    y0, y1 = COUNTER_Y - COUNTER_T, COUNTER_Y
    pieces = [("counter_l", -2.0, RANGE_X0 - 0.003), ("counter_r", RANGE_X1 + 0.003, 2.0)]
    for nm, x0, x1 in pieces:
        bm = K.box_bm(x0, x1, y0, y1, WALL_Z + 0.02, 0.0)
        o = K.obj_from_bm(nm, bm, ["butcher_block", "butcher_end"], G)
        for p in o.data.polygons:
            p.use_smooth = True
        # bevel weights: rounded front-top nosing
        me = o.data
        bw = me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
        for e in me.edges:
            a, b = me.vertices[e.vertices[0]].co, me.vertices[e.vertices[1]].co
            front = abs(-a.y - 0.0) < 1e-5 and abs(-b.y - 0.0) < 1e-5
            top = abs(a.z - y1) < 1e-5 and abs(b.z - y1) < 1e-5
            bw.data[e.index].value = 1.0 if (front and top) else 0.0
        if nm == "counter_l":
            # undermount sink cut-out (rounded rectangle)
            sx0, sx1, sz0, sz1 = SINK
            cut = K.box("sink_cutter", sx0, sx1, y0 - 0.05, y1 + 0.05, sz0, sz1, "steel_brushed", "tmp", bevel=0.03, segs=8, harden=False)
            K.PARTS.remove(cut)
            m = o.modifiers.new("cut", "BOOLEAN")
            m.object = cut
            m.solver = "EXACT"
            K.apply_mods(o)
            bpy.data.objects.remove(cut)
        b1 = K.bevel_obj(o, 0.009, 6, weight=True)
        b2 = K.bevel_obj(o, 0.0015, 2, angle=35)
        K.apply_mods(o)
        counter_uv(o)


def counter_uv(o):
    """UV0 for the butcher block: u along x (2.75 m per atlas), v follows the profile from the back edge,
    over the rounded nosing and down the front face, so the front strip wraps the edge. End faces get
    the end-grain material (index 1)."""
    me = o.data
    uvl = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    y1 = COUNTER_Y
    L, D = 2.75, 0.70
    xoff = 2.0 if o.name == "counter_l" else -1.45  # right piece reuses a quiet part of the atlas
    for p in me.polygons:
        n = p.normal
        end = abs(n.x) > 0.7
        p.material_index = 1 if end else 0
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            x, y, z = co.x, co.z, -co.y
            if end:
                # end grain atlas: u = depth from back (0.70 m), v = thickness (0.04 m)
                uvl.data[li].uv = ((z - (WALL_Z + 0.02)) / D, (y - (y1 - COUNTER_T)) / COUNTER_T)
                continue
            if n.z > 0.5 and y > y1 - 0.0095:            # top & upper nosing
                d = z - (WALL_Z + 0.02)
                if z > -0.009:                             # on the round: arc length
                    d = 0.64 - 0.009 + (math.atan2(z + 0.009, y - (y1 - 0.009)) if y > y1 - 0.009 else math.pi / 2) * 0.009
            elif n.y > 0.5 or (n.z > -0.5 and z > -0.0095):  # front face and lower part of nosing
                d = 0.64 - 0.009 + math.pi / 2 * 0.009 + (y1 - 0.009 - y)
            else:                                          # underside / back: anything
                d = z - (WALL_Z + 0.02)
            uvl.data[li].uv = ((x + xoff) / L, 1.0 - d / D)


def backsplash():
    G = "counter"
    t = 0.008
    zt = WALL_Z + t
    # under the window: short band up to the sill; gallery side: up to the shelf
    box("tile_win", WIN_X0, WIN_X1 + 0.1, COUNTER_Y, WIN_Y0 - 0.035, WALL_Z, zt, "tile_cream", G, bevel=0.0, uv=dict(size=1.27, grain="x", offset=(0.31, 0.0)))
    box("tile_gal", WIN_X1 + 0.1, 2.0, COUNTER_Y, SHELF_TOP - 0.045, WALL_Z, zt, "tile_cream", G, bevel=0.0, uv=dict(size=1.27, grain="x", offset=(0.31, 0.0)))
    box("tile_pier", WIN_X1, WIN_X1 + 0.1, WIN_Y0 - 0.035, SHELF_TOP - 0.045, WALL_Z, zt, "tile_cream", G, bevel=0.0, uv=dict(size=1.27, grain="x", offset=(0.31, 0.0)))
    # outlets & switch: porcelain plates with brass screws
    for i, (x, y, kind) in enumerate(((0.58, 1.10, "outlet"), (1.82, 1.10, "outlet"), (0.58, 1.27, "switch"))):
        box(f"plate_{i}", x - 0.035, x + 0.035, y - 0.0575, y + 0.0575, zt, zt + 0.006, "porcelain", "cabinets", bevel=0.002, segs=2)
        if kind == "outlet":
            for dy in (-0.019, 0.019):
                box(f"rec_{i}_{dy}", x - 0.017, x + 0.017, y + dy - 0.0145, y + dy + 0.0145, zt + 0.006, zt + 0.009, "porcelain", "cabinets", bevel=0.0015, segs=2)
                for dx in (-0.006, 0.006):
                    box(f"slot_{i}_{dy}_{dx}", x + dx - 0.0012, x + dx + 0.0012, y + dy - 0.003 + 0.004, y + dy + 0.0035 + 0.004, zt + 0.0085, zt + 0.0092, "rubber", "cabinets", bevel=0)
                box(f"gnd_{i}_{dy}", x - 0.0018, x + 0.0018, y + dy - 0.009, y + dy - 0.005, zt + 0.0085, zt + 0.0092, "rubber", "cabinets", bevel=0)
        else:
            for dx in (-0.012, 0.012):
                box(f"tog_{i}_{dx}", x + dx - 0.004, x + dx + 0.004, y - 0.002, y + 0.016, zt + 0.006, zt + 0.016, "brass", "cabinets", bevel=0.0018, segs=2)
        for dy in (-0.045, 0.045):
            lathe(f"screw_{i}_{dy}", [(0.0, 0.0), (0.003, 0.0), (0.0028, 0.001), (0.0, 0.0016)], "brass", "cabinets", segs=12)
            o = K.PARTS[-1]
            o.data.transform(rot_x_to_z())
            o.data.transform(translate(x, y + dy, zt + 0.006, 0))


def sink_and_faucet():
    G = "counter"
    sx0, sx1, sz0, sz1 = SINK
    yb = COUNTER_Y - COUNTER_T
    depth = 0.21
    o = K.box("sink_bowl", sx0, sx1, yb - depth, yb + 0.002, sz0, sz1, "steel_brushed", G, bevel=0.03, segs=8, harden=False)
    # open the top, give it a wall thickness
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    top = [f for f in bm.faces if f.normal.z > 0.9 and f.calc_center_median().z > yb]
    bmesh.ops.delete(bm, geom=top, context="FACES")
    bmesh.ops.reverse_faces(bm, faces=bm.faces)   # visible side is inside
    bm.to_mesh(o.data)
    bm.free()
    m = o.modifiers.new("solid", "SOLIDIFY")
    m.thickness = 0.0015
    K.apply_mods(o)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(50))
    K.world_uv(o, size=0.6)
    # drain
    cx, cz = (sx0 + sx1) / 2, (sz0 + sz1) / 2 + 0.06
    lathe("drain", [(0.0, yb - depth + 0.0015), (0.03, yb - depth + 0.0015), (0.042, yb - depth + 0.003), (0.044, yb - depth + 0.0015)], "steel_brushed", G, segs=40, cx=cx, cz=cz)
    # gooseneck faucet (unlacquered brass)
    fx, fz = FAUCET
    lathe("faucet_base", [(0.0, COUNTER_Y), (0.03, COUNTER_Y), (0.03, COUNTER_Y + 0.006), (0.024, COUNTER_Y + 0.012), (0.019, COUNTER_Y + 0.03), (0.0175, COUNTER_Y + 0.06), (0.0, COUNTER_Y + 0.06)], "brass", G, segs=40, cx=fx, cz=fz)
    pts = [(fx, COUNTER_Y + 0.05, fz), (fx, COUNTER_Y + 0.30, fz)]
    R = 0.13
    cy, cz2 = COUNTER_Y + 0.30, fz + R
    for i in range(1, 25):
        a = math.pi * i / 24
        pts.append((fx, cy + R * math.sin(a), cz2 - R * math.cos(a)))
    pts.append((fx, cy - 0.06, cz2 + R))
    tube("faucet_neck", pts, lambda t: 0.0135 if t < 0.25 else 0.0135 - 0.003 * (t - 0.25) / 0.75, "brass", G, segs=28)
    lathe("faucet_spout", [(0.0, -0.001), (0.0118, -0.001), (0.012, 0.012), (0.0, 0.012)], "brass", G, segs=28, cx=fx, cy=cy - 0.072, cz=cz2 + R)
    lathe("aerator", [(0.0, 0.0), (0.008, 0.0), (0.0, 0.0002)], "rubber", G, segs=20, cx=fx, cy=cy - 0.0725, cz=cz2 + R)
    # side lever
    lathe("faucet_valve", [(0.0, 0.0), (0.016, 0.0), (0.016, 0.03), (0.012, 0.036), (0.0, 0.036)], "brass", G, segs=32)
    o = K.PARTS[-1]
    from mathutils import Matrix
    o.data.transform(Matrix.Rotation(math.radians(-90), 4, "Y"))
    o.data.transform(Matrix.Translation(B(fx + 0.014, COUNTER_Y + 0.16, fz)))
    tube("faucet_lever", [(fx + 0.05, COUNTER_Y + 0.16, fz), (fx + 0.07, COUNTER_Y + 0.17, fz + 0.01), (fx + 0.10, COUNTER_Y + 0.215, fz + 0.025)], lambda t: 0.006 - 0.002 * t, "brass", G, segs=18)


def range_():
    G = "cabinets"
    x0, x1 = RANGE_X0 + 0.004, RANGE_X1 - 0.004
    zf = 0.02
    cx = (x0 + x1) / 2
    # body + top
    box("range_body", x0, x1, 0.12, COUNTER_Y - 0.02, WALL_Z + 0.02, zf - 0.025, "steel_brushed", G, bevel=0.004, uv=dict(size=0.8, grain="y"))
    box("range_top", x0, x1, COUNTER_Y - 0.02, COUNTER_Y, WALL_Z + 0.02, zf, "steel_brushed", G, bevel=0.004, segs=3, uv=dict(size=0.8, grain="x"))
    box("range_guard", x0, x1, COUNTER_Y, COUNTER_Y + 0.09, WALL_Z + 0.02, WALL_Z + 0.06, "steel_brushed", G, bevel=0.004, segs=3, uv=dict(size=0.8, grain="x"))
    box("range_kick", x0 + 0.01, x1 - 0.01, 0.0, 0.12, WALL_Z + 0.06, zf - 0.07, "toe_kick", G, bevel=0.002)
    # control panel band and knobs
    box("range_panel", x0, x1, 0.78, COUNTER_Y - 0.02, zf - 0.025, zf, "steel_brushed", G, bevel=0.003, uv=dict(size=0.8, grain="x"))
    knob_x = [0.83, 0.97, cx, 1.28, 1.42]
    for i, kx in enumerate(knob_x):
        r = 0.024 if i == 2 else 0.021
        lathe(f"knob_bezel_{i}", [(0.0, 0.0), (r + 0.008, 0.0), (r + 0.008, 0.002), (0.0, 0.003)], "enamel_black", G, segs=40)
        o = K.PARTS[-1]
        o.data.transform(rot_x_to_z())
        o.data.transform(translate(kx, 0.845, zf, 0))
        prof = [(0.0, 0.0), (0.008, 0.0), (0.008, 0.008), (r * 0.92, 0.009), (r, 0.013), (r, 0.03), (r * 0.94, 0.036), (0.0, 0.038)]
        lathe(f"knob_{i}", prof, "brass", G, segs=48)
        o = K.PARTS[-1]
        o.data.transform(rot_x_to_z())
        o.data.transform(translate(kx, 0.845, zf + 0.002, 0))
        box(f"knob_mark_{i}", kx - 0.0015, kx + 0.0015, 0.845 + r * 0.35, 0.845 + r * 0.9, zf + 0.039, zf + 0.0405, "enamel_black", G, bevel=0)
    # oven door: stainless frame with dark glass window and a tubular handle on brass posts
    box("oven_door", x0 + 0.004, x1 - 0.004, 0.125, 0.77, zf - 0.025, zf + 0.004, "steel_brushed", G, bevel=0.004, segs=3, uv=dict(size=0.8, grain="y"))
    box("oven_glass", x0 + 0.07, x1 - 0.07, 0.27, 0.58, zf + 0.004, zf + 0.0055, "GLASS_oven", G, bevel=0.002)
    for s in (-1, 1):
        hx = cx + s * 0.29
        tube(f"oven_post{s}", [(hx, 0.71, zf + 0.004), (hx, 0.71, zf + 0.05)], 0.008, "brass", G, segs=20)
    tube("oven_handle", [(cx - 0.32, 0.71, zf + 0.05), (cx + 0.32, 0.71, zf + 0.05)], 0.011, "steel_brushed", G, segs=28)
    # sealed burners: brass head + black enamel cap
    yt = COUNTER_Y
    for i, (bx, bz) in enumerate(BURNERS):
        big = i in (0, 3)
        r = 0.045 if big else 0.038
        lathe(f"burner_base_{i}", [(r + 0.012, yt + 0.0005), (r + 0.006, yt + 0.004), (r, yt + 0.005), (r, yt + 0.02), (r - 0.004, yt + 0.022), (0.0, yt + 0.022)], "brass", G, segs=56, cx=bx, cz=bz)
        lathe(f"burner_cap_{i}", [(0.0, yt + 0.0215), (r - 0.006, yt + 0.0215), (r - 0.004, yt + 0.025), (r - 0.01, yt + 0.029), (0.0, yt + 0.0305)], "enamel_black", G, segs=48, cx=bx, cz=bz)
    # cast-iron grates, top at 0.955 (props sit here; see socket_burner_*)
    gt = yt + 0.035
    gb = gt - 0.012
    for gi, (gx0, gx1) in enumerate(((x0 + 0.01, cx - 0.003), (cx + 0.003, x1 - 0.01))):
        gz0, gz1 = WALL_Z + 0.08, zf - 0.03
        w = 0.011
        box(f"grate{gi}_l", gx0, gx0 + w, gb, gt, gz0, gz1, "cast_iron", G, bevel=0.003, segs=2)
        box(f"grate{gi}_r", gx1 - w, gx1, gb, gt, gz0, gz1, "cast_iron", G, bevel=0.003, segs=2)
        box(f"grate{gi}_b", gx0, gx1, gb, gt, gz0, gz0 + w, "cast_iron", G, bevel=0.003, segs=2)
        box(f"grate{gi}_f", gx0, gx1, gb, gt, gz1 - w, gz1, "cast_iron", G, bevel=0.003, segs=2)
        box(f"grate{gi}_m", gx0, gx1, gb, gt, -0.32 - w / 2, -0.32 + w / 2, "cast_iron", G, bevel=0.003, segs=2)
        for (bx, bz) in BURNERS:
            if not gx0 < bx < gx1:
                continue
            # four fingers reaching toward the burner from the frame (cross pattern)
            for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if dx:
                    a, b = (bx + dx * 0.03, bx + dx * ((gx1 - bx) if dx > 0 else (bx - gx0)))
                    box(f"finger_{bx}_{bz}_{dx}", min(a, b), max(a, b), gb, gt, bz - w / 2, bz + w / 2, "cast_iron", G, bevel=0.003, segs=2)
                else:
                    lim = (gz1 if dz > 0 else gz0) if abs(bz - (-0.32)) > 0.2 else -0.32
                    far = (-0.32 if (dz > 0 and bz < -0.32) or (dz < 0 and bz > -0.32) else (gz1 if dz > 0 else gz0))
                    a, b = bz + dz * 0.03, far
                    box(f"finger_{bx}_{bz}_{dz}z", bx - w / 2, bx + w / 2, gb, gt, min(a, b), max(a, b), "cast_iron", G, bevel=0.003, segs=2)
        # feet
        for fx_ in (gx0 + 0.006, gx1 - 0.006):
            for fz_ in (gz0 + 0.006, gz1 - 0.006):
                box(f"gfoot{gi}_{fx_:.2f}_{fz_:.2f}", fx_ - 0.005, fx_ + 0.005, yt, gb, fz_ - 0.005, fz_ + 0.005, "rubber", G, bevel=0.002)
    for i, (bx, bz) in enumerate(BURNERS):
        K.socket(f"socket_burner_{i}", (bx, gt, bz))


def shelves_and_hood():
    G = "cabinets"
    t = 0.045
    d = 0.26
    # open walnut shelf the full gallery width, the hood is built into a deeper box in the middle
    box("shelf_l", WIN_X1 + 0.1, HOOD[0], SHELF_TOP - t, SHELF_TOP, WALL_Z, WALL_Z + d, "walnut", G, bevel=0.003, segs=3, uv=dict(size=1.8, grain="x"))
    box("shelf_r", HOOD[1], 2.0, SHELF_TOP - t, SHELF_TOP, WALL_Z, WALL_Z + d, "walnut", G, bevel=0.003, segs=3, uv=dict(size=1.8, grain="x"))
    hx0, hx1, hy0, hz = HOOD
    box("hood_box_top", hx0, hx1, SHELF_TOP - t, SHELF_TOP, WALL_Z, hz, "walnut", G, bevel=0.003, segs=3, uv=dict(size=1.8, grain="x"))
    box("hood_box_front", hx0, hx1, hy0, SHELF_TOP - t, hz - 0.02, hz, "walnut", G, bevel=0.003, segs=3, uv=dict(size=1.8, grain="x"))
    box("hood_box_sl", hx0, hx0 + 0.02, hy0, SHELF_TOP - t, WALL_Z, hz - 0.02, "walnut", G, bevel=0.003, segs=3, uv=dict(size=1.8, grain="z"))
    box("hood_box_sr", hx1 - 0.02, hx1, hy0, SHELF_TOP - t, WALL_Z, hz - 0.02, "walnut", G, bevel=0.003, segs=3, uv=dict(size=1.8, grain="z"))
    # stainless liner with baffle filters and two task lights
    box("hood_liner", hx0 + 0.02, hx1 - 0.02, hy0 + 0.02, hy0 + 0.03, WALL_Z, hz - 0.02, "steel_brushed", G, bevel=0.002, uv=dict(size=0.8, grain="x"))
    for i in range(3):
        fx0 = hx0 + 0.06 + i * (hx1 - hx0 - 0.12) / 3
        fx1 = fx0 + (hx1 - hx0 - 0.12) / 3 - 0.01
        for j in range(9):
            bxx = fx0 + (fx1 - fx0) * (j + 0.5) / 9
            box(f"baffle_{i}_{j}", bxx - 0.006, bxx + 0.006, hy0 + 0.012, hy0 + 0.02, WALL_Z + 0.12, hz - 0.12, "steel_brushed", G, bevel=0.002, uv=dict(size=0.8, grain="z"))
    for i, lx in enumerate((hx0 + 0.15, hx1 - 0.15)):
        lathe(f"hood_lamp_{i}", [(0.0, hy0 + 0.019), (0.028, hy0 + 0.019)], "EMIT_led", "emissive", segs=32, cx=lx, cz=hz - 0.07)
        lathe(f"hood_lamp_ring_{i}", [(0.028, hy0 + 0.019), (0.034, hy0 + 0.0195), (0.034, hy0 + 0.021)], "steel_brushed", G, segs=32, cx=lx, cz=hz - 0.07)
    # LED channels under the open shelf sections
    for nm, a, b in (("led_l", WIN_X1 + 0.12, hx0 - 0.02), ("led_r", hx1 + 0.02, 1.98)):
        y = SHELF_TOP - t
        box(f"{nm}_chan", a, b, y - 0.009, y, WALL_Z + d - 0.05, WALL_Z + d - 0.032, "aluminium", G, bevel=0.0015)
        box(f"{nm}_diff", a + 0.002, b - 0.002, y - 0.0095, y - 0.009, WALL_Z + d - 0.048, WALL_Z + d - 0.034, "EMIT_led", "emissive", bevel=0)
    K.socket("socket_letterboard", (0.62, SHELF_TOP, WALL_Z + 0.06), tilt=math.radians(8), w=0.26, h=0.20)


def fridge():
    G = "room"
    x0, x1, h, zf = FRIDGE
    zb = WALL_Z + 0.02
    box("fridge_body", x0, x1, 0.04, h, zb, zf - 0.03, "steel_brushed", G, bevel=0.012, segs=4, uv=dict(size=0.9, grain="y"))
    gap = 0.004
    ym = 0.74
    xm = (x0 + x1) / 2
    box("fridge_door_l", x0 + 0.003, xm - gap / 2, ym + gap, h - 0.003, zf - 0.03, zf, "steel_brushed", G, bevel=0.006, segs=4, uv=dict(size=0.9, grain="y"))
    box("fridge_door_r", xm + gap / 2, x1 - 0.003, ym + gap, h - 0.003, zf - 0.03, zf, "steel_brushed", G, bevel=0.006, segs=4, uv=dict(size=0.9, grain="y", offset=(0.4, 0.1)))
    box("freezer_drawer", x0 + 0.003, x1 - 0.003, 0.05, ym - gap, zf - 0.03, zf, "steel_brushed", G, bevel=0.006, segs=4, uv=dict(size=0.9, grain="x"))
    box("fridge_kick", x0 + 0.02, x1 - 0.02, 0.0, 0.05, zb + 0.05, zf - 0.06, "toe_kick", G, bevel=0.002)
    for s, hx in ((-1, xm - 0.045), (1, xm + 0.045)):
        tube(f"fridge_handle_{s}", [(hx, 0.95, zf), (hx, 0.95, zf + 0.05), (hx, 0.97, zf + 0.055), (hx, 1.55, zf + 0.055), (hx, 1.57, zf + 0.05), (hx, 1.57, zf)], 0.011, "steel_brushed", G, segs=24)
    tube("freezer_handle", [(x0 + 0.15, 0.66, zf), (x0 + 0.15, 0.66, zf + 0.05), (x0 + 0.17, 0.66, zf + 0.055), (x1 - 0.17, 0.66, zf + 0.055), (x1 - 0.15, 0.66, zf + 0.05), (x1 - 0.15, 0.66, zf)], 0.011, "steel_brushed", G, segs=24)
    # walnut cabinet over the fridge and a finished side panel between counter and fridge
    shaker_front("over_fridge_l", x0 - 0.02, xm - gap / 2, h + 0.06, 2.45, "room", "door_l", "knob")
    shaker_front("over_fridge_r", xm + gap / 2, x1 + 0.02, h + 0.06, 2.45, "room", "door_r", "knob")
    for o in K.PARTS[-20:]:
        if o.name.startswith("over_fridge"):
            o.data.transform(__import__("mathutils").Matrix.Translation(B(0, 0, zf + 0.04)))
    box("over_fridge_box", x0 - 0.02, x1 + 0.02, h + 0.04, 2.47, zb, zf + 0.02, "walnut", G, bevel=0.003, uv=dict(size=1.8, grain="y"))
    box("fridge_panel", 2.003, x0 - 0.01, 0.0, 2.47, zb, zf + 0.04, "walnut", G, bevel=0.003, uv=dict(size=1.8, grain="y"))
    # overflow print sockets on the fridge doors (magnet-held), facing +Z
    for i, (sx, sy) in enumerate(((x0 + 0.13, 1.52), (x1 - 0.14, 1.45), (x0 + 0.15, 1.18), (x1 - 0.13, 1.12))):
        K.socket(f"socket_fridge_overflow_{i}", (sx, sy, zf + 0.001), rot_y=0.0, w=0.20, h=0.26)


def pendants():
    G = "room"
    for i, (x, z) in enumerate(PENDANTS):
        y = PENDANT_Y
        # black enamel dome shade (outside), white enamel inside
        R, H = 0.17, 0.17
        prof_out, prof_in = [], []
        for k in range(17):
            a = k / 16 * math.pi / 2
            prof_out.append((R * math.sin(a) + 0.0, y + H * math.cos(a)))
        prof_out = [(0.0, y + H + 0.005)] + [(max(r, 0.035), yy) for r, yy in prof_out[2:]] + [(R + 0.004, y - 0.004)]
        lathe(f"pend_shade_{i}", [(0.035, y + H + 0.004)] + prof_out[1:], "enamel_black", G, segs=64, cx=x, cz=z)
        prof_in = [(R - 0.002, y - 0.003)] + [(max(R * math.sin(k / 16 * math.pi / 2) - 0.003, 0.03), y + (H - 0.004) * math.cos(k / 16 * math.pi / 2)) for k in range(16, 1, -1)]
        lathe(f"pend_inner_{i}", prof_in, "enamel_white", G, segs=64, cx=x, cz=z)
        lathe(f"pend_rim_{i}", [(R - 0.003, y - 0.0035), (R + 0.0045, y - 0.0045), (R + 0.0045, y - 0.001)], "brass", G, segs=64, cx=x, cz=z)
        # brass socket cup, cord, ceiling canopy
        lathe(f"pend_cup_{i}", [(0.0, y + H + 0.06), (0.022, y + H + 0.06), (0.024, y + H + 0.01), (0.03, y + H), (0.0, y + H)], "brass", G, segs=40, cx=x, cz=z)
        tube(f"pend_cord_{i}", [(x, y + H + 0.06, z), (x, CEIL - 0.03, z)], 0.0035, "cord", G, segs=12)
        lathe(f"pend_canopy_{i}", [(0.0, CEIL - 0.035), (0.01, CEIL - 0.035), (0.055, CEIL - 0.02), (0.06, CEIL - 0.004), (0.06, CEIL)], "brass", G, segs=48, cx=x, cz=z)
        # warm globe bulb
        bulb = [(0.0, y + 0.06)] + [(0.045 * math.sin(k / 12 * math.pi), y + 0.105 - 0.045 * math.cos(k / 12 * math.pi)) for k in range(1, 12)] + [(0.012, y + 0.15), (0.0, y + 0.15)]
        lathe(f"pend_bulb_{i}", bulb, "EMIT_bulb", "emissive", segs=32, cx=x, cz=z)


def posters():
    for i, (x, y, w, h) in enumerate(POSTERS):
        K.socket(f"socket_poster_{i}", (x, y, WALL_Z + 0.002), w=w, h=h)
    K.socket("socket_window_sill", (-0.25, WIN_Y0, -0.75), note="herb rat / basil pot zone on the sill")
    K.socket("socket_board_center", (-0.35, COUNTER_Y, -0.33), note="suggested cutting board centre (props own the board)")


# ===================================================================================== assemble
def join_groups():
    groups = {}
    for o in K.PARTS:
        groups.setdefault(o["lm_group"], []).append(o)
    out = {}
    for g, objs in groups.items():
        if g == "tmp":
            continue
        ctx = dict(object=objs[0], active_object=objs[0], selected_objects=objs, selected_editable_objects=objs)
        with bpy.context.temp_override(**ctx):
            bpy.ops.object.join()
        o = objs[0]
        o.name = f"kitchen_{g}"
        o.data.name = o.name
        out[g] = o
    return out


def lightmap_uv(o, margin=0.004):
    me = o.data
    if "UV1" not in me.uv_layers:
        me.uv_layers.new(name="UV1")
    me.uv_layers.active = me.uv_layers["UV1"]
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.view_layer.objects:
        x.select_set(x == o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(rotate=True, margin=margin, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    me.uv_layers.active = me.uv_layers["UVMap"]
    me.uv_layers["UVMap"].active_render = True


def main():
    K.reset()
    materials()
    room()
    back_wall()
    window()
    counter()
    backsplash()
    sink_and_faucet()
    cabinets()
    range_()
    shelves_and_hood()
    fridge()
    pendants()
    posters()
    groups = join_groups()
    root = bpy.data.objects.new("kitchen", None)
    K.collection("build").objects.link(root)
    for g, o in groups.items():
        o.parent = root
        if g not in ("glass", "emissive"):
            lightmap_uv(o)
    for e in K.collection("sockets").objects:
        e.parent = root
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    export_glb(OUT_GLB)
    for g, o in groups.items():
        print(f"group {g:10} tris {sum(len(p.vertices) - 2 for p in o.data.polygons):8d} mats {[m.name for m in o.data.materials]}")


def export_glb(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=False, export_extras=True,
                              export_texcoords=True, export_normals=True, export_tangents=False, export_lights=False,
                              export_cameras=False, export_apply=True, export_image_format="WEBP", export_image_quality=88,
                              export_materials="EXPORT", export_yup=True)


if __name__ == "__main__":
    main()
