"""Parametric cabinetry generators (environment track, SPEC §13): shaker door and drawer fronts, a cabinet run,
a strip-laminated butcher-block top, open shelves and a picture ledge. glTF-space metres throughout."""
import math

import bpy
from mathutils import Matrix

import kitchen_lib as K
from kitchen_lib import B, box, lathe, tube

WALNUT = dict(size=1.8)


def rot_x_to_z():
    """Lathe axis is glTF +Y; turn it to point along glTF +Z (out of a front face)."""
    return Matrix.Rotation(math.radians(90), 4, "X")


def place(o, x, y, z, rot=None):
    if rot is not None:
        o.data.transform(rot)
    o.data.transform(Matrix.Translation(B(x, y, z)))
    return o


# ------------------------------------------------------------------------------------------ hardware
def bar_pull(name, cx, cy, zf, length, G, mat="brass"):
    """Brass bar pull: two turned posts and a 13 mm bar standing 32 mm proud."""
    for s in (-1, 1):
        o = lathe(f"{name}_post{s}", [(0.0, 0.0), (0.0065, 0.0), (0.0065, 0.002), (0.0045, 0.006), (0.0045, 0.03), (0.0, 0.031)], mat, G, segs=20)
        place(o, cx + s * length / 2, cy, zf, rot_x_to_z())
    tube(f"{name}_bar", [(cx - length / 2 - 0.022, cy, zf + 0.032), (cx + length / 2 + 0.022, cy, zf + 0.032)], 0.0065, mat, G, segs=20)
    for s in (-1, 1):  # domed ends
        o = lathe(f"{name}_end{s}", [(0.0065, 0.0), (0.0055, 0.003), (0.0, 0.0045)], mat, G, segs=20)
        place(o, cx + s * (length / 2 + 0.022), cy, zf + 0.032, Matrix.Rotation(math.radians(-90 * s), 4, "Y"))


def knob(name, cx, cy, zf, G, mat="brass"):
    prof = [(0.0, 0.0), (0.009, 0.0), (0.009, 0.002), (0.0065, 0.006), (0.006, 0.016), (0.012, 0.024), (0.0158, 0.030),
            (0.0152, 0.0355), (0.011, 0.0385), (0.0, 0.0395)]
    place(lathe(f"{name}_knob", prof, mat, G, segs=36), cx, cy, zf, rot_x_to_z())


# ------------------------------------------------------------------------------------------ fronts
def shaker_front(name, x0, x1, y0, y1, G, kind="door", pull="bar", zf=-0.02, t=0.02, hinge="l"):
    """Five-piece shaker front: stiles full height (vertical grain), rails between (horizontal grain), a recessed
    flat panel with chamfered edges, and its pull. kind: door | drawer. hinge: side the door hinges on."""
    w, h = x1 - x0, y1 - y0
    fw = min(0.062, h * 0.24, w * 0.2)
    zb = zf - t
    uvv, uvh = dict(size=1.8, grain="y"), dict(size=1.8, grain="x")
    box(f"{name}_stile_l", x0, x0 + fw, y0, y1, zb, zf, "walnut", G, bevel=0.0025, segs=2, uv=uvv, cull="-z")
    box(f"{name}_stile_r", x1 - fw, x1, y0, y1, zb, zf, "walnut", G, bevel=0.0025, segs=2, uv=uvv, cull="-z")
    box(f"{name}_rail_b", x0 + fw, x1 - fw, y0, y0 + fw, zb, zf, "walnut", G, bevel=0.0025, segs=2, uv=uvh, cull="-z")
    box(f"{name}_rail_t", x0 + fw, x1 - fw, y1 - fw, y1, zb, zf, "walnut", G, bevel=0.0025, segs=2, uv=uvh, cull="-z")
    # inner sticking profile: a small quarter-round bead where the frame meets the panel
    for nm, pts in (("bl", [(x0 + fw, y0 + fw, zf - 0.008), (x0 + fw, y1 - fw, zf - 0.008)]),
                    ("br", [(x1 - fw, y0 + fw, zf - 0.008), (x1 - fw, y1 - fw, zf - 0.008)]),
                    ("bb", [(x0 + fw, y0 + fw, zf - 0.008), (x1 - fw, y0 + fw, zf - 0.008)]),
                    ("bt", [(x0 + fw, y1 - fw, zf - 0.008), (x1 - fw, y1 - fw, zf - 0.008)])):
        tube(f"{name}_{nm}", pts, 0.004, "walnut", G, segs=8)
    box(f"{name}_panel", x0 + fw - 0.004, x1 - fw + 0.004, y0 + fw - 0.004, y1 - fw + 0.004, zb, zf - 0.009, "walnut", G,
        bevel=0.004, segs=3, uv=uvv if kind == "door" else uvh, cull="-z")
    if pull == "bar":
        L = 0.16 if w < 0.55 else 0.24
        cy = (y0 + y1) / 2 if (kind == "drawer" and h < 0.2) else y1 - fw / 2
        bar_pull(f"{name}_pull", (x0 + x1) / 2, cy, zf, L, G)
    elif pull == "knob":
        cx = x1 - fw / 2 if hinge == "l" else x0 + fw / 2
        knob(name, cx, y1 - 0.075, zf, G)
    elif pull == "vbar":
        cx = x1 - fw / 2 if hinge == "l" else x0 + fw / 2
        o_ = [(cx, y1 - 0.06, zf)]
        for s in (-1, 1):
            o = lathe(f"{name}_vpost{s}", [(0.0, 0.0), (0.0065, 0.0), (0.0065, 0.002), (0.0045, 0.006), (0.0045, 0.03), (0.0, 0.031)], "brass", G, segs=20)
            place(o, cx, y1 - 0.14 + s * 0.08, zf, rot_x_to_z())
        tube(f"{name}_vbar", [(cx, y1 - 0.24, zf + 0.032), (cx, y1 - 0.04, zf + 0.032)], 0.0065, "brass", G, segs=20)


def cabinet_run(spec, counter, G="cabinets"):
    zf = spec["face_z"]
    g = spec["reveal"]
    y_top = counter["y"] - counter["thickness"]
    y0, y1 = spec["toe"] + g, y_top - g
    wall_z = counter["z0"]
    rx0, rx1 = counter["range_gap"]
    for seg in ((counter["x0"], rx0 - 0.005), (rx1 + 0.005, counter["x1"])):
        a, b = seg
        box(f"carcass_{a:.2f}", a, b, spec["toe"], y_top, wall_z, zf - 0.02, "walnut", G, bevel=0.002, uv=dict(size=1.8, grain="y"), cull="-z,+y,-y")
        box(f"toe_{a:.2f}", a + 0.004, b - 0.004, 0.0, spec["toe"], wall_z + 0.02, zf - 0.075, "toe_kick", G, bevel=0.002, cull="-z,-y,+y")
    for i, u in enumerate(spec["units"]):
        a, b, t = u["x0"] + g / 2, u["x1"] - g / 2, u["type"]
        nm = f"cab{i}"
        if t == "doors2":
            m = (a + b) / 2
            shaker_front(f"{nm}_l", a, m - g / 2, y0, y1, G, "door", "knob", zf, hinge="l")
            shaker_front(f"{nm}_r", m + g / 2, b, y0, y1, G, "door", "knob", zf, hinge="r")
        elif t == "panel":
            shaker_front(nm, a, b, y0, y1, G, "door", "bar", zf)
        elif t == "drawers3":
            hs = [0.32, 0.26]
            yy = y0
            for k, hh in enumerate(hs):
                shaker_front(f"{nm}_d{k}", a, b, yy, yy + hh - g, G, "drawer", "bar", zf)
                yy += hh
            shaker_front(f"{nm}_d2", a, b, yy, y1, G, "drawer", "bar", zf)
        elif t == "door_drawer":
            shaker_front(f"{nm}_d", a, b, y1 - 0.16, y1, G, "drawer", "bar", zf)
            shaker_front(f"{nm}_door", a, b, y0, y1 - 0.16 - g, G, "door", "knob", zf, hinge="r")
        elif t == "pullout":
            shaker_front(nm, a, b, y0, y1, G, "door", "vbar", zf, hinge="r")
    end_panel(spec["end_panel_x"], wall_z, zf, y_top, G)


def end_panel(x, z0, z1, y1, G):
    """Finished walnut end panel with an applied shaker frame (left end of the run)."""
    box("end_panel", x - 0.02, x, 0.0, y1, z0, z1, "walnut", G, bevel=0.0025, uv=dict(size=1.8, grain="y"), cull="+x,-z,-y")
    fw = 0.065
    for nm, (ya, yb, za, zb, gr) in {"t": (y1 - fw, y1, z0 + 0.02, z1, "z"), "b": (0.10, 0.10 + fw, z0 + 0.02, z1, "z"),
                                     "f": (0.10, y1, z1 - fw, z1, "y"), "k": (0.10, y1, z0 + 0.02, z0 + 0.02 + fw, "y")}.items():
        box(f"end_frame_{nm}", x - 0.032, x - 0.02, ya, yb, za, zb, "walnut", G, bevel=0.0025, uv=dict(size=1.8, grain=gr), cull="+x")


# ------------------------------------------------------------------------------------------ counter
def butcher_block_top(c, sink=None, G="counter"):
    y0, y1 = c["y"] - c["thickness"], c["y"]
    rx0, rx1 = c["range_gap"]
    for nm, x0, x1 in (("counter_l", c["x0"], rx0 - 0.003), ("counter_r", rx1 + 0.003, c["x1"])):
        bm = K.box_bm(x0, x1, y0, y1, c["z0"], c["z1"])
        o = K.obj_from_bm(nm, bm, ["butcher_block", "butcher_end"], G)
        for p in o.data.polygons:
            p.use_smooth = True
        me = o.data
        bw = me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
        for e in me.edges:
            a, b = me.vertices[e.vertices[0]].co, me.vertices[e.vertices[1]].co
            front = abs(-a.y - c["z1"]) < 1e-5 and abs(-b.y - c["z1"]) < 1e-5
            top = abs(a.z - y1) < 1e-5 and abs(b.z - y1) < 1e-5
            bw.data[e.index].value = 1.0 if (front and top) else 0.0
        if sink and x0 < sink["x0"] < x1:
            cut = K.box("sink_cutter", sink["x0"], sink["x1"], y0 - 0.05, y1 + 0.05, sink["z0"], sink["z1"], "steel_brushed", "tmp", bevel=0.03, segs=8, harden=False)
            K.PARTS.remove(cut)
            m = o.modifiers.new("cut", "BOOLEAN")
            m.object = cut
            m.solver = "EXACT"
            K.apply_mods(o)
            bpy.data.objects.remove(cut)
        K.bevel_obj(o, c["nosing_radius"], 6, weight=True)
        K.bevel_obj(o, 0.0015, 2, angle=35)
        K.apply_mods(o)
        K.cull_faces(o, "-y,-z", (x0, x1, y0, y1, c["z0"], c["z1"]))
        counter_uv(o, c, xoff=-c["x0"] if nm == "counter_l" else -1.2)


BB_LEN, BB_DEPTH = 3.05, 0.70   # metres covered by the butcher-block atlas (kitchen_textures.py must agree)


def counter_uv(o, c, xoff):
    """u along x (BB_LEN per atlas); v follows the profile from the back edge over the rounded nosing and down the
    front face, so the front strip wraps the edge continuously. End faces get the end-grain material (index 1)."""
    me = o.data
    uvl = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    y1, r, T = c["y"], c["nosing_radius"], c["thickness"]
    depth = c["z1"] - c["z0"]
    for p in me.polygons:
        n = p.normal
        end = abs(n.x) > 0.7
        p.material_index = 1 if end else 0
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            x, y, z = co.x, co.z, -co.y
            if end:
                uvl.data[li].uv = ((z - c["z0"]) / BB_DEPTH, (y - (y1 - T)) / T)
                continue
            if z <= c["z1"] - r and n.z > 0.5:
                d = z - c["z0"]
            elif y >= y1 - r:  # on the round
                a = math.atan2(z - (c["z1"] - r), y - (y1 - r))
                d = depth - r + max(a, 0) * r
            else:
                d = depth - r + math.pi / 2 * r + (y1 - r - y)
            uvl.data[li].uv = ((x + xoff) / BB_LEN, 1.0 - d / BB_DEPTH)


# ------------------------------------------------------------------------------------------ shelves
def open_shelf(s, wall_z, i, G="cabinets"):
    t = 0.045
    box(f"shelf{i}", s["x0"], s["x1"], s["top"] - t, s["top"], wall_z, wall_z + s["depth"], "walnut", G, bevel=0.003, segs=3,
        uv=dict(size=1.8, grain="x"), cull="-z")
    if s.get("led"):
        a, b = s["x0"] + 0.02, s["x1"] - 0.02
        y = s["top"] - t
        zc = wall_z + s["depth"] - 0.04
        box(f"shelf{i}_led_chan", a, b, y - 0.009, y, zc - 0.009, zc + 0.009, "aluminium", G, bevel=0.0015)
        box(f"shelf{i}_led_diff", a + 0.002, b - 0.002, y - 0.0095, y - 0.009, zc - 0.007, zc + 0.007, "EMIT_led", "emissive", bevel=0)


def picture_ledge(L, wall_z, G="cabinets"):
    """Walnut picture ledge with a front lip, prints lean in the groove (SPEC §15)."""
    y = L["top"]
    z0, z1 = wall_z + 0.008, wall_z + L["depth"]
    box("ledge_shelf", L["x0"], L["x1"], y - 0.025, y, z0, z1, "walnut", G, bevel=0.003, segs=3, uv=dict(size=1.8, grain="x"), cull="-z")
    box("ledge_lip", L["x0"], L["x1"], y, y + 0.014, z1 - 0.012, z1, "walnut", G, bevel=0.003, segs=3, uv=dict(size=1.8, grain="x"))
    box("ledge_back", L["x0"], L["x1"], y - 0.06, y - 0.025, z0, z0 + 0.018, "walnut", G, bevel=0.002, segs=2, uv=dict(size=1.8, grain="x"), cull="-z")
