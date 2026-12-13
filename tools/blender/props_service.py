"""Service props requested by animation / environment (SPEC §16, §20b):
prop_scallion_board (socket_small_board), prop_dish_rack (socket_dish_rack, at the env's socket of the same name),
prop_serving_plate (the plate the eggs slide onto; rim grips), prop_napper_towel (folded dish-towel bed on the sill,
at the env's socket_napper_towel). Placement comes from content/scene/props.json; builders work at the origin
in Blender coordinates (z up)."""
import math
import numpy as np
import bpy
import props_lib as L
import props_tex as T
from props_dress import simple
from props_hero import wood_mat


def ceramic(name="CER_plate_white"):
    return simple(name, "#f2efe8", 0.14, coat=0.6, coat_rough=0.08)


def plate_mesh(name, R, parent, rim_line=True):
    """Shallow ceramic plate, radius R, foot ring underneath; thin blue line on the rim slope."""
    k = R / 0.12
    prof = [(0.0, 0.006), (0.075, 0.006), (0.105, 0.016), (0.12, 0.021), (0.1215, 0.0195), (0.106, 0.0125),
            (0.078, 0.0025), (0.07, 0.0), (0.064, 0.0), (0.062, 0.002), (0.0, 0.002)]
    prof = [(r * k, z * max(k, 0.7)) for r, z in prof]
    ob, _ = L.lathe(name, L.resample(prof, 0.004), seg=72, parent=parent)
    L.set_mat(ob, ceramic())
    if rim_line:
        z0 = lambda r: (0.016 + (r / k - 0.105) / 0.015 * 0.005) * max(k, 0.7)
        ln, _ = L.lathe(name + "_line", [(0.1095 * k, z0(0.1095 * k) + 0.0003), (0.1125 * k, z0(0.1125 * k) + 0.0003)], seg=72, parent=parent)
        L.set_mat(ln, simple("CER_plate_blue_line", "#2c4a8a", 0.2, coat=0.6, coat_rough=0.08))
    return ob


def build_serving_plate():
    root = L.empty("prop_serving_plate", (0, 0, 0))
    plate_mesh("serving_plate", 0.105, root)
    L.empty("socket_plate_center", (0, 0, 0.0065), root)
    for i, sx in enumerate((-1, 1)):  # two-rat carry points on the rim (±X)
        e = L.empty(f"socket_grip_{i}", (sx * 0.105, 0, 0.0185), root, size=0.006)
        e["order"] = i
    L.collider(root, "cylinder", (0.107, 0.019), offset=(0, 0.0095, 0), mass=0.45)
    root["note"] = "plate the eggs slide onto, then the noodles; socket_plate_center = food landing spot"
    return root


def build_scallion_board():
    """Small bamboo board for the scallion station (20 x 13 x 1.2 cm)."""
    root = L.empty("prop_scallion_board", (0, 0, 0))
    b = L.box("scallion_board", 0.2, 0.13, 0.012, bevel=0.003, segs=3, loc=(0, 0, 0.006), parent=root, uv_scale=0.25)
    L.set_mat(b, wood_mat("WOOD_bamboo_board", L.res(512), L.res(512), 0.25, 0.25, ("#d9b47c", "#c09060"), 6101, ring=0.0015, rough=(0.45, 0.6), along="u"))
    L.empty("socket_small_board", (0, 0, 0.012), root)
    L.collider(root, "box", (0.2, 0.012, 0.13), offset=(0, 0.006, 0), mass=0.18)
    return root


def build_dish_rack():
    """Chrome wire drying rack on a drip tray (24 x 16 cm): tines for plates on the left, open basket right,
    two washed plates and a bowl already drying."""
    root = L.empty("prop_dish_rack", (0, 0, 0))
    tray = L.box("rack_tray", 0.25, 0.17, 0.012, bevel=0.004, segs=3, loc=(0, 0, 0.006), parent=root, uv_scale=0.3)
    L.set_mat(tray, simple("PLASTIC_rack_tray", "#d8dcd8", 0.35))
    chrome = simple("MET_rack_chrome", "#d0d0d0", 0.18, 1.0)
    wires = []
    H, X0, X1, Y0, Y1 = 0.085, -0.11, 0.11, -0.07, 0.07
    zb = 0.022
    for y in (Y0, Y1):  # base rails
        w, _ = L.sweep("rw", [(X0, y, zb), (X1, y, zb)], 0.0016, seg=8)
        wires.append(w)
    for x in np.linspace(X0, X1, 5):  # cross bars
        w, _ = L.sweep("rw", [(x, Y0, zb), (x, Y1, zb)], 0.0014, seg=8)
        wires.append(w)
    for y in (Y0, Y1):  # top rails
        w, _ = L.sweep("rw", [(X0, y, H), (X1, y, H)], 0.0016, seg=8)
        wires.append(w)
    for x in (X0, X1):
        for y in (Y0, Y1):
            w, _ = L.sweep("rw", [(x, y, zb), (x, y, H)], 0.0016, seg=8)
            wires.append(w)
    for x in np.linspace(X0 + 0.015, 0.02, 7):  # plate tines (U shapes across the rack)
        pts = [(x, -0.045, zb), (x, -0.045, 0.06), (x, -0.04, 0.066)] + [(x, 0.04, 0.066), (x, 0.045, 0.06), (x, 0.045, zb)]
        w, _ = L.sweep("rw", L.resample(pts, 0.004), 0.0012, seg=6, cap=False)
        wires.append(w)
    for w in wires:
        w.parent = root
    wr = L.join(wires, "rack_wire")
    wr.parent = root
    L.set_mat(wr, chrome)
    for i, x in enumerate((-0.07, -0.035)):  # two plates standing in the tines
        p = plate_mesh(f"rack_plate_{i}", 0.085, root)
        p.rotation_euler = (0, math.radians(90 - 6 * i), 0)
        p.location = (x, 0.0, 0.085 + zb)
        L.bake_transform(p)
    bw, _ = L.lathe("rack_bowl", L.fillet([(0.0, 0.0), (0.03, 0.0), (0.055, 0.04), (0.058, 0.042), (0.055, 0.043), (0.052, 0.041), (0.028, 0.004), (0.0, 0.004)],
                                         [0, 0.01, 0.003, 0.001, 0.001, 0.003, 0.01, 0], 5), seg=56, parent=root)
    bw.rotation_euler = (math.radians(180 - 20), 0, 0)
    bw.location = (0.065, 0.0, 0.07)
    L.bake_transform(bw)
    L.set_mat(bw, ceramic())
    L.empty("socket_dish_rack", (-0.02, 0, zb + 0.004), root)  # the next washed dish goes into the tines here
    L.collider(root, "box", (0.25, 0.1, 0.17), offset=(0, 0.05, 0), mass=1.2)
    root["note"] = "socket_dish_rack: slot between the tines for the next washed dish (stand it upright, face -X)"
    return root


def gingham(name, a="#f4f0e8", b="#3c6aa8", checks=8, res=512):
    key = ("ging", name)
    from props_dress import _mcache
    if key not in _mcache:
        u, v = T.grid(L.res(res), L.res(res))
        cu = (np.floor(u * checks * 2) % 2)
        cv = (np.floor(v * checks * 2) % 2)
        m = (cu + cv) / 2.0  # 0 white, 0.5 single stripe, 1 crossing
        col = T.lerp(T.srgb(a), T.srgb(b), (m * 0.85)[..., None] if m.ndim == 2 else m)
        weave = T.fbm(u, v, 120, 120, 2, seed=6201)
        col = col * (0.94 + 0.06 * weave)[..., None]
        _mcache[key] = L.pbr(name, base=col.astype(np.float32), rough=0.92, sheen=0.6, sheen_rough=0.6, sheen_tint=(1, 0.95, 0.9),
                             normal=T.height_to_normal(weave * 0.00003, 0.3 / u.shape[1], 0.3 / u.shape[0]))
    return _mcache[key]


def build_napper_towel():
    """Folded dish towel on the window sill: the napper rat's bed (three soft layers, a slight hollow on top)."""
    root = L.empty("prop_napper_towel", (0, 0, 0))
    m = gingham("FABRIC_napper_towel")
    z = 0.0
    for i, (sx, sy, th) in enumerate(((0.17, 0.12, 0.009), (0.165, 0.118, 0.008), (0.16, 0.115, 0.008))):
        lay = L.box(f"napper_layer_{i}", sx, sy, th, bevel=th * 0.45, segs=3, loc=(0.002 * i, -0.0015 * i, z + th / 2), parent=root, uv_scale=0.3)
        for v in lay.data.vertices:
            r = math.hypot(v.co.x / (sx / 2), v.co.y / (sy / 2))
            if v.co.z > z + th / 2 and i == 2:
                v.co.z -= 0.006 * max(0.0, 1 - r) ** 1.5  # hollow where the napper curls up
            v.co.z += 0.0012 * math.sin(v.co.x * 90 + i) * math.sin(v.co.y * 70)
        L.set_mat(lay, m)
        z += th * 0.92
    L.empty("socket_napper_bed", (0, 0, z - 0.004), root)
    L.collider(root, "box", (0.17, z, 0.12), offset=(0, z / 2, 0), mass=0.08)
    root["note"] = "sits on the env socket_napper_towel; socket_napper_bed = where the napper lies"
    return root


BUILDERS = {
    "serving_plate": build_serving_plate,
    "scallion_board": build_scallion_board,
    "dish_rack": build_dish_rack,
    "napper_towel": build_napper_towel,
}
