"""French-door fridge generator (environment track, unit: fridge; SPEC §3/§14/§18).

A 36" counter-depth stainless French-door fridge with a bottom freezer drawer, built in glTF space (metres, +Y up).
Placement comes from content/scene/kitchen.json -> "fridge" (x0, x1, height, front_z); everything else is the
tunable table T below (§21). Sizes are cited in docs/facts/environment-fridge.json.

Groups (kitchen_build.join_groups):
  G (lead passes "room")      case, freezer drawer, toe grille, hinge caps, walnut over-cabinet + end panel (lightmapped)
  node:fridge_door_l / _r     the two fresh-food doors, each with its skin, liner, gasket, bins and handle. The origin
                              (obj["pivot"]) is on the hinge axis: outer vertical edge, front plane. Rotating about local
                              +Y opens them: left door negative angle, right door positive.
  node:fridge_interior        liner, glass shelves, crisper drawers, LED panel (EMIT_fridge). Not lightmapped (it is
                              dark behind closed doors); lit live by light_fridge + the probe once a door opens.
Sockets / empties: socket_fridge_handle_low_l/_r, socket_fridge_shelf_0..2, socket_egg_carton, light_fridge.
Door swing limits (collision-checked against the end panel / side wall): see T["swing_max_deg"].
"""
import math

import bpy

import bmesh
from mathutils import Matrix, Vector

import kitchen_lib as K
from gen_cabinetry import place, rot_x_to_z, shaker_front
from kitchen_lib import B, box, lathe, tube

# ===================================================================================== tunables (§21)
T = dict(
    door_t=0.062,          # fresh-food door thickness, skin front to liner back (2.4")
    skin_t=0.036,          # stainless skin + foam part (wraps the door edges)
    edge_inset=0.003,      # door edge to case side
    gap_mid=0.004,         # gap between the French doors
    gap_h=0.005,           # gap between doors and freezer drawer
    gasket_crush=0.016,    # gasket depth between liner and case front (bulb 16 mm proud of the liner)
    split_y=0.745,         # centre of the door / drawer gap
    toe_h=0.088,           # toe grille height
    toe_recess=0.06,       # toe grille set back from the drawer front
    wall=0.045,            # insulated case wall seen at the opening
    back=0.065,            # case back wall + evaporator cover
    cav_y0=0.795,          # cavity floor (top of the fridge/freezer divider)
    cav_top=0.05,          # case top thickness (cavity ceiling = height - cav_top)
    liner_r=0.035,         # coved liner corner radius
    shelves=[1.005, 1.245, 1.485],   # shelf TOP heights; 0 is the crisper cover
    shelf_front=-0.105,    # glass shelf front edge z (clears the door bins)
    handle=dict(y0=0.875, y1=1.645, r=0.014, standoff=0.05, inset=0.052, low=1.0),
    drawer_handle=dict(y=0.672, inset=0.115),
    bins_y=[0.835, 1.125, 1.415],    # door bin floors
    bin_depth=0.092,
    led=dict(w=0.42, d=0.05, z=-0.21, kelvin=5000, watts=18.0),
    spill=dict(watts=22.0, kelvin=5000),   # optional second realtime light: area at the cavity mouth, facing out
    swing_max_deg=dict(l=105, r=90),
    simple_interior=True,  # SPEC §23b (user): simple cozy lit interior; drop bins, crispers, duct, controls, ledges
    panel_gap=0.016,       # end panel to door edge (lets the left door swing past 100 deg)
)

STEEL_V = dict(size=0.6, grain="y")   # tile matches tex_fridge T["steel_tile"]
STEEL_H = dict(size=0.6, grain="x")


def materials():
    d = K.define
    d("fridge_steel", col="fridge_steel_col.jpg", orm="fridge_steel_orm.jpg", nrm="fridge_steel_nrm.jpg", nrm_strength=0.12, ao=False, aniso=0.7)
    d("fridge_liner", base=(0.78, 0.795, 0.81, 1), orm="fridge_liner_orm.jpg", nrm="fridge_liner_nrm.jpg", nrm_strength=0.15, ao=False)
    d("fridge_frost", base=(0.90, 0.92, 0.94, 1), rough=0.35, transmission=0.9, ior=1.49)
    d("fridge_glass", base=(0.80, 0.93, 0.88, 1), rough=0.03, transmission=1.0, ior=1.5)
    d("fridge_frit", base=(0.70, 0.71, 0.70, 1), rough=0.6)
    d("fridge_bin", base=(0.90, 0.93, 0.95, 1), rough=0.22, transmission=1.0, ior=1.49)
    d("fridge_bin_milk", base=(0.92, 0.95, 0.97, 1), rough=0.1, transmission=1.0, ior=1.49)
    d("fridge_rail", base=(0.30, 0.31, 0.32, 1), rough=0.35)
    d("fridge_trim", base=(0.62, 0.63, 0.64, 1), rough=0.32, metal=1.0, orm="grunge_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.1, ao=False)
    d("fridge_plastic_grey", base=(0.55, 0.56, 0.57, 1), rough=0.42)
    d("fridge_gasket", base=(0.16, 0.165, 0.17, 1), rough=0.55, sheen=0.4)
    d("fridge_black", base=(0.012, 0.012, 0.013, 1), rough=0.48, orm="black_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.2, ao=False)
    d("EMIT_fridge", base=(1, 1, 1, 1), emit=(1.0, 0.90, 0.82, 1), emit_strength=14.0)  # ~5000K


# ===================================================================================== helpers
def rrect(x0, x1, y0, y1, z, r, n=6):
    """Closed rounded-rectangle polyline in the XY plane at depth z (glTF), counter-clockwise, first point repeated."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    pts.append(pts[0])
    return pts


def open_box(name, x0, x1, y0, y1, z0, z1, mat, G, r=0.02, segs=4, uv=None, open_side="+z"):
    """Inward-facing box with one open side and coved (bevelled) inner corners: a moulded liner."""
    bm = K.box_bm(x0, x1, y0, y1, z0, z1)
    ax, val = {"+z": (2, z1), "-z": (2, z0), "+y": (1, y1)}[open_side]
    dead = [f for f in bm.faces if all(abs((v.co.x, v.co.z, -v.co.y)[ax] - val) < 1e-6 for v in f.verts)]
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    edges = [e for e in bm.edges if len(e.link_faces) == 2]
    bmesh.ops.bevel(bm, geom=edges, offset=r, segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
    o = K.obj_from_bm(name, bm, [mat], G, smooth_angle=35)
    K.world_uv(o, **(uv or dict(size=0.8)))
    return o


def _rounded_axis(a, b, r, n=10, m=24):
    """Stations along a bar a..b, dense near the ends so the hemispherical end caps stay round."""
    return [a + r * (1 - math.cos(math.pi / 2 * k / n)) for k in range(n)] + [a + r + (b - a - 2 * r) * k / m for k in range(m + 1)] + \
           [b - r + r * math.sin(math.pi / 2 * (k + 1) / n) for k in range(n)]


def _end_radii(st, a, b, r):
    rs = []
    for v in st:
        e = max(0.0, a + r - v, v - (b - r)) / r
        rs.append(max(2e-4, r * math.sqrt(max(0.0, 1 - e * e))))
    return lambda t: rs[round(t * (len(rs) - 1))]


def standoff(name, x, y, zf, L, mat, G, r=0.0105, esc=0.016):
    """Turned standoff on a round escutcheon (esc = escutcheon radius) flush to the door."""
    prof = [(0.0, 0.0), (esc, 0.0), (esc, 0.0012), (esc - 0.0015, 0.0032), (r + 0.002, 0.0045), (r + 0.0005, 0.007), (r - 0.0008, 0.013),
            (r - 0.0015, L - 0.004), (r - 0.0005, L), (0.0, L + 0.0005)]
    place(lathe(name, prof, mat, G, segs=32), x, y, zf, rot_x_to_z())


def tube_handle(name, x, y0, y1, zf, H, mat, G):
    """Commercial-style round bar on two turned standoffs, rounded ends (vertical)."""
    r, so = H["r"], H["standoff"]
    zc = zf + so + r * 0.6
    for i, y in enumerate((y0 + 0.045, y1 - 0.045)):
        standoff(f"{name}_so{i}", x, y, zf, so + r * 0.3, mat, G)
    ys = _rounded_axis(y0, y1, r)
    o = tube(f"{name}_bar", [(x, y, zc) for y in ys], _end_radii(ys, y0, y1, r), mat, G, segs=32, caps=False)
    K.world_uv(o, **STEEL_V)
    return zc


def hbar_handle(name, x0, x1, y, zf, H, mat, G):
    r, so = H["r"], H["standoff"]
    zc = zf + so + r * 0.6
    for i, x in enumerate((x0 + 0.045, x1 - 0.045)):
        standoff(f"{name}_so{i}", x, y, zf, so + r * 0.3, mat, G)
    xs = _rounded_axis(x0, x1, r)
    o = tube(f"{name}_bar", [(xx, y, zc) for xx in xs], _end_radii(xs, x0, x1, r), mat, G, segs=32, caps=False)
    K.world_uv(o, **STEEL_H)


# ===================================================================================== parts
def door(side, fr, P):
    """One fresh-food door. side 'l' hinges at x0, 'r' at x1. P: shared derived numbers."""
    G = f"node:fridge_door_{side}"
    zf, t = P["zf"], T["door_t"]
    if side == "l":
        xa, xb, xh = P["x0"] + T["edge_inset"], P["xm"] - T["gap_mid"] / 2, P["x0"]
    else:
        xa, xb, xh = P["xm"] + T["gap_mid"] / 2, P["x1"] - T["edge_inset"], P["x1"]
    s_out = -1 if side == "l" else 1         # direction of the hinge (outer) edge
    ya, yb = P["split"] + T["gap_h"] / 2, P["h"] - 0.003
    zs = zf - T["skin_t"]
    # stainless skin (wraps the edges), radiused front edges
    sk = box(f"fridge_door_{side}_skin", xa, xb, ya, yb, zs, zf, "fridge_steel", G, bevel=0.0075, segs=5,
             uv=dict(STEEL_V, offset=(0.13 if side == "l" else 0.61, 0.27)))
    sk["pivot"] = (xh, (ya + yb) / 2, zf)
    # plastic door liner, inset more on the meeting edge so the door clears its neighbour when swinging
    ins_mid, ins = 0.012, 0.007
    la = xa + (ins if side == "l" else ins_mid)
    lb = xb - (ins_mid if side == "l" else ins)
    zl = zf - t
    box(f"fridge_door_{side}_liner", la, lb, ya + ins, yb - ins, zl, zs + 0.002, "fridge_liner", G, bevel=0.006, segs=3, uv=dict(size=0.8))
    # moulded dyke (raised rim) on the liner where the bins hang
    ga, gb, gy0, gy1 = la + 0.022, lb - 0.022, ya + ins + 0.022, yb - ins - 0.022
    for nm, a0, a1, b0, b1 in (("dl", ga, ga + 0.028, gy0, gy1), ("dr", gb - 0.028, gb, gy0, gy1)):
        box(f"fridge_door_{side}_{nm}", a0, a1, b0, b1, zl - 0.02, zl + 0.001, "fridge_liner", G, bevel=0.009, segs=4, uv=dict(size=0.8))
    for nm, b0, b1 in (("db", gy0, gy0 + 0.028), ("dt", gy1 - 0.028, gy1)):
        box(f"fridge_door_{side}_{nm}", ga + 0.014, gb - 0.014, b0, b1, zl - 0.02, zl + 0.001, "fridge_liner", G, bevel=0.005, segs=3, uv=dict(size=0.8))
    # magnetic gasket: a soft bellows loop pressed onto the case front
    # bulb (seals on the case flange), an outer bellows fold, and the dart flange keyed into the liner
    for k, (ins, dz, rr) in enumerate(((0.013, 0.008, 0.008), (0.006, 0.0045, 0.0055), (0.021, 0.0015, 0.0035))):
        tube(f"fridge_door_{side}_gasket{k}", rrect(xa + ins, xb - ins, ya + ins, yb - ins, zl - dz, 0.02 - ins * 0.5), rr,
             "fridge_gasket", G, segs=14, caps=False, smooth=80)
    # flip mullion (left door, meeting edge): grey strip with a black seal face
    if side == "l":
        mx1 = xb - 0.027  # inboard of the gasket
        box("fridge_mullion", mx1 - 0.032, mx1, ya + 0.05, yb - 0.05, zl - 0.022, zl, "fridge_plastic_grey", G, bevel=0.004, segs=3, uv=dict(size=0.8))
        box("fridge_mullion_face", mx1 - 0.027, mx1 - 0.005, ya + 0.06, yb - 0.06, zl - 0.0235, zl - 0.021, "fridge_black", G, bevel=0.001, segs=1)
    # door bins: frosted sides + floor, clear front with a satin trim, kept inside the opening and clear of the mullion
    if side == "l":
        ba, bb = P["x0"] + T["wall"] + 0.018, xb - 0.06
    else:
        ba, bb = xa + 0.06, P["x1"] - T["wall"] - 0.018   # 60 mm off the meeting edge (swing clearance, like the left door)
    bd = T["bin_depth"]
    zbk = zl - 0.02
    for i, by in enumerate(T["bins_y"]):
        n = f"fridge_door_{side}_bin{i}"
        hb = 0.105 if i < 2 else 0.095
        hf = hb * 0.72
        zfr = zbk - bd
        tub(n, ba, bb, by, by + hf, zfr, zbk, G)
        box(f"{n}_trim", ba - 0.002, bb + 0.002, by + hf - 0.014, by + hf + 0.003, zfr - 0.004, zfr + 0.007, "fridge_rail", G, bevel=0.003, segs=3, uv=dict(size=0.5, grain="x"))
        for sx in (ba - 0.004, bb - 0.004):   # end lugs hooked over the dyke rib
            box(f"{n}_lug{sx:.3f}", sx, sx + 0.008, by + hf - 0.03, by + hf + 0.006, zbk - 0.012, zbk + 0.008, "fridge_rail", G, bevel=0.0025, segs=2)
    # dairy compartment with a frosted flip lid at the top of the door
    dy0 = T["bins_y"][-1] + 0.2
    if dy0 + 0.1 < yb - 0.05:
        n = f"fridge_door_{side}_dairy"
        box(f"{n}_floor", ba, bb, dy0, dy0 + 0.006, zbk - 0.07, zbk, "fridge_bin", G, bevel=0.002, segs=2, uv=dict(size=0.5))
        box(f"{n}_lid", ba - 0.002, bb + 0.002, dy0 + 0.006, dy0 + 0.088, zbk - 0.074, zbk - 0.068, "fridge_bin", G, bevel=0.003, segs=2, uv=dict(size=0.5))
        box(f"{n}_lidtrim", ba + 0.03, bb - 0.03, dy0 + 0.07, dy0 + 0.086, zbk - 0.08, zbk - 0.072, "fridge_trim", G, bevel=0.002, segs=2, uv=dict(size=0.5, grain="x"))
        for sx in (ba, bb - 0.005):
            box(f"{n}_side{sx:.3f}", sx, sx + 0.005, dy0, dy0 + 0.09, zbk - 0.07, zbk, "fridge_bin", G, bevel=0.0015, segs=2, uv=dict(size=0.5))
    # handle near the meeting edge
    H = T["handle"]
    hx = xb - H["inset"] if side == "l" else xa + H["inset"]
    zc = tube_handle(f"fridge_door_{side}_handle", hx, H["y0"], H["y1"], zf, H, "fridge_steel", G)
    K.socket(f"socket_fridge_handle_low_{side}", (hx, H["low"], zc), parent_node=f"fridge_door_{side}", r=H["r"],
             note="low grab point on the door handle bar (rides the door node)")
    return (xa, xb, ya, yb)


def tub(name, x0, x1, y0, y1, z0, z1, G, wall=0.003, r=0.006):
    """Open-top door bin: a rounded rectangular shell (solidified inward), straight sides, clear plastic."""
    bm = K.box_bm(x0, x1, y0, y1, z0, z1)
    dead = [f for f in bm.faces if all(abs(v.co.z - y1) < 1e-6 for v in f.verts)]   # Blender z = glTF y: top face
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    o = K.obj_from_bm(name, bm, ["fridge_bin"], G)
    m = o.modifiers.new("solid", "SOLIDIFY")
    m.thickness = wall
    m.offset = -1
    m.use_even_offset = True
    K.bevel_obj(o, r, 3, angle=40, harden=False)
    K.apply_mods(o)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(50))
    K.world_uv(o, size=0.5)
    return o


def side_profile(name, x0, x1, y0, yfront, yback, zfront, zback, G):
    """Bin side wall: a slanted-top plate (low at the front, high at the back) extruded along x."""
    bm = bmesh.new()
    prof = [(zfront, y0), (zback, y0), (zback, yback), (zfront + 0.012, yfront + 0.003), (zfront, yfront)]
    vs = [[bm.verts.new(B(x, y, z)) for (z, y) in prof] for x in (x0, x1)]
    n = len(prof)
    bm.faces.new(vs[0][::-1])
    bm.faces.new(vs[1])
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([vs[0][i], vs[0][j], vs[1][j], vs[1][i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = K.obj_from_bm(name, bm, ["fridge_bin_milk"], G)
    K.bevel_obj(o, 0.002, 3)
    K.apply_mods(o)
    for p in o.data.polygons:
        p.use_smooth = True
    K.world_uv(o, size=0.5)
    return o


def interior(P):
    G = "node:fridge_interior"
    x0i, x1i = P["x0"] + T["wall"], P["x1"] - T["wall"]
    y0i, y1i = T["cav_y0"], P["h"] - T["cav_top"]
    zbi, zfi = P["zb"] + T["back"], P["zcf"]
    open_box("fridge_liner", x0i, x1i, y0i, y1i, zbi, zfi + 0.0005, "fridge_liner", G, r=T["liner_r"], segs=4)
    # evaporator cover / air duct on the back wall: a raised panel with louvre slots
    xm = P["xm"]
    box("fridge_duct", xm - 0.09, xm + 0.09, T["shelves"][-1] + 0.02, y1i - 0.03, zbi - 0.001, zbi + 0.022, "fridge_liner", G, bevel=0.008, segs=3, uv=dict(size=0.8))
    for k in range(6):
        yy = y1i - 0.07 - k * 0.022
        box(f"fridge_duct_slot{k}", xm - 0.06, xm + 0.06, yy, yy + 0.008, zbi + 0.0215, zbi + 0.023, "fridge_plastic_grey", G, bevel=0.002, segs=2)
    # shelf ledges moulded into the side walls (one pair per shelf, plus a spare position)
    sh = T["shelves"]
    for i, ys in enumerate(sh[1:] + [sh[-1] + 0.12]):
        for sx, nm in ((x0i, "l"), (x1i, "r")):
            a, b = (sx - 0.002, sx + 0.012) if nm == "l" else (sx - 0.012, sx + 0.002)
            box(f"fridge_ledge_{i}{nm}", a, b, ys - 0.03, ys - 0.012, zbi + 0.03, T["shelf_front"] - 0.004, "fridge_liner", G, bevel=0.004, segs=3, uv=dict(size=0.8))
    # glass shelves with a satin front trim and grey side rails
    for i, ys in enumerate(sh):
        xa, xb = x0i + 0.004, x1i - 0.004
        za, zb = zbi + 0.03, T["shelf_front"]
        box(f"fridge_shelf_{i}_glass", xa + 0.008, xb - 0.008, ys - 0.006, ys, za + 0.006, zb - 0.004, "fridge_frost" if i == 0 else "fridge_glass", G, bevel=0.0012, segs=1, uv=dict(size=0.5))
        # silkscreened frit border on the underside of the glass (reads as the glass edge, hides the rails)
        fw_ = 0.012
        for nm, a, b, c, dd in (("fl", xa + 0.008, xa + 0.008 + fw_, za + 0.006, zb - 0.004), ("fr", xb - 0.008 - fw_, xb - 0.008, za + 0.006, zb - 0.004),
                                ("fb", xa + 0.008 + fw_, xb - 0.008 - fw_, za + 0.006, za + 0.006 + fw_)):
            box(f"fridge_shelf_{i}_{nm}", a, b, ys - 0.0068, ys - 0.006, c, dd, "fridge_frit", G, bevel=0, uv=dict(size=0.5))
        box(f"fridge_shelf_{i}_front", xa, xb, ys - 0.026, ys + 0.002, zb - 0.012, zb, "fridge_trim", G, bevel=0.003, segs=3, uv=dict(size=0.6, grain="x"))
        box(f"fridge_shelf_{i}_back", xa, xb, ys - 0.016, ys + 0.002, za, za + 0.01, "fridge_plastic_grey", G, bevel=0.003, segs=2)
        for nm, a, b in (("l", xa, xa + 0.012), ("r", xb - 0.012, xb)):
            box(f"fridge_shelf_{i}_rail{nm}", a, b, ys - 0.018, ys + 0.001, za, zb - 0.01, "fridge_plastic_grey", G, bevel=0.003, segs=2)
        K.socket(f"socket_fridge_shelf_{i}", ((xa + xb) / 2, ys, (za + zb) / 2), w=round(xb - xa - 0.024, 3), d=round(zb - za - 0.01, 3),
                 note="glass shelf top (centre); w along x, d along z" + (" - crisper cover" if i == 0 else ""))
    # crisper drawers under shelf 0: frosted tubs with a clear-ish front and a satin pull lip
    yc0, yc1 = y0i + 0.008, sh[0] - 0.012
    zcb, zcf = zbi + 0.035, T["shelf_front"] + 0.002
    xs = [x0i + 0.008, xm - 0.004, xm + 0.004, x1i - 0.008]
    box("fridge_crisper_divider", xm - 0.004, xm + 0.004, y0i, yc1, zcb - 0.01, zcf - 0.02, "fridge_plastic_grey", G, bevel=0.002, segs=2)
    for k in range(2):
        a, b = xs[2 * k], xs[2 * k + 1]
        n = f"fridge_crisper_{k}"
        box(f"{n}_floor", a, b, yc0, yc0 + 0.006, zcb, zcf, "fridge_bin", G, bevel=0.003, segs=2, uv=dict(size=0.5))
        box(f"{n}_back", a, b, yc0, yc1 - 0.01, zcb, zcb + 0.005, "fridge_bin", G, bevel=0.002, segs=2, uv=dict(size=0.5))
        for sx in (a, b - 0.005):
            box(f"{n}_side{sx:.3f}", sx, sx + 0.005, yc0, yc1 - 0.01, zcb, zcf, "fridge_bin", G, bevel=0.002, segs=2, uv=dict(size=0.5))
        box(f"{n}_front", a, b, yc0, yc1, zcf - 0.012, zcf, "fridge_frost", G, bevel=0.004, segs=3, uv=dict(size=0.5))
        box(f"{n}_pull", a + 0.04, b - 0.04, yc1 - 0.028, yc1 - 0.004, zcf - 0.004, zcf + 0.006, "fridge_trim", G, bevel=0.003, segs=3, uv=dict(size=0.6, grain="x"))
        # humidity slider
        box(f"{n}_slider", a + 0.03, a + 0.09, yc1 - 0.006, yc1, zcf - 0.06, zcf - 0.02, "fridge_plastic_grey", G, bevel=0.002, segs=2)
    # LED panel in the ceiling: a recessed housing with a frosted diffuser, plus slim vertical light towers at the front
    L = T["led"]
    box("fridge_led_housing", xm - L["w"] / 2 - 0.012, xm + L["w"] / 2 + 0.012, y1i - 0.006, y1i + 0.001, L["z"] - L["d"] / 2 - 0.012,
        L["z"] + L["d"] / 2 + 0.012, "fridge_plastic_grey", G, bevel=0.003, segs=2)
    box("fridge_led_panel", xm - L["w"] / 2, xm + L["w"] / 2, y1i - 0.009, y1i - 0.005, L["z"] - L["d"] / 2, L["z"] + L["d"] / 2,
        "EMIT_fridge", G, bevel=0.002, segs=2)
    for sx, nm in ((x0i, "l"), (x1i, "r")):
        a, b = (sx - 0.001, sx + 0.008) if nm == "l" else (sx - 0.008, sx + 0.001)
        box(f"fridge_led_tower_{nm}", a, b, sh[0] + 0.06, y1i - 0.06, T["shelf_front"] + 0.012, T["shelf_front"] + 0.03, "EMIT_fridge", G, bevel=0.002, segs=2)
    # control strip at the ceiling front (temperature buttons)
    box("fridge_controls", xm - 0.11, xm + 0.11, y1i - 0.016, y1i + 0.001, zfi - 0.07, zfi - 0.03, "fridge_plastic_grey", G, bevel=0.004, segs=3)
    for k in range(4):
        cx = xm - 0.06 + k * 0.04
        box(f"fridge_btn{k}", cx - 0.008, cx + 0.008, y1i - 0.018, y1i - 0.015, zfi - 0.058, zfi - 0.042, "fridge_black", G, bevel=0.0015, segs=2)
    # the realtime light (lead adds it to lights.json; off until a door opens)
    e = K.socket("light_fridge", (xm, y1i - 0.012, L["z"]), type="area", size_x=L["w"], size_y=L["d"], kelvin=L["kelvin"], watts=L["watts"],
                 aim="down (-Y)", note="LED panel centre; realtime light, off until a door opens")
    e.rotation_euler = (0, 0, 0)
    S = T["spill"]
    K.socket("light_fridge_spill", (xm, (y0i + y1i) / 2, zfi - 0.03), type="area", size_x=round(x1i - x0i, 3), size_y=round(y1i - y0i, 3),
             kelvin=S["kelvin"], watts=S["watts"], aim="+Z (out of the cavity)",
             note="optional: stands in for the interior's bounce spilling out of the opening; off until a door opens")
    # egg carton spot: shelf 0 (crisper cover), front-left, nearest the counter side
    ys = sh[0]
    K.socket("socket_egg_carton", (x0i + 0.2, ys, T["shelf_front"] - 0.1), w=0.30, d=0.11,
             note="12-egg carton footprint centre on the crisper-cover shelf, long axis along x, reachable through the left door")


def case(P, G):
    x0, x1, h, zb, zcf, zf = P["x0"], P["x1"], P["h"], P["zb"], P["zcf"], P["zf"]
    w = T["wall"]
    # sides / top / back of the insulated case (painted grey steel; only the right side and the top lip are ever seen)
    for nm, a, b in (("l", x0, x0 + w), ("r", x1 - w, x1)):
        box(f"fridge_case_{nm}", a, b, T["toe_h"], h, zb, zcf - 0.002, "fridge_steel", G, bevel=0.003, segs=2, uv=STEEL_V, cull="-z," + ("+x" if nm == "l" else "-x"))
    box("fridge_case_top", x0 + w, x1 - w, h - T["cav_top"], h, zb, zcf - 0.002, "fridge_steel", G, bevel=0.002, segs=2, uv=STEEL_H, cull="-z,-y")
    # freezer body + divider (solid: the drawer hides it) and the black face flange the gaskets seal on
    box("fridge_freezer_body", x0 + w, x1 - w, T["toe_h"], T["cav_y0"], zb, zcf - 0.002, "fridge_black", G, bevel=0.002, segs=1, cull="-z,+y")
    xm = P["xm"]
    flange = [("l", x0 + 0.001, x0 + w, T["toe_h"], h - 0.001), ("r", x1 - w, x1 - 0.001, T["toe_h"], h - 0.001),
              ("t", x0 + w - 0.004, x1 - w + 0.004, h - T["cav_top"], h - 0.001, "fridge_plastic_grey"), ("m", x0 + w - 0.004, x1 - w + 0.004, P["split"] - 0.03, T["cav_y0"], "fridge_plastic_grey")]
    for nm, a, b, ya, yb, *mt in flange:
        box(f"fridge_flange_{nm}", a, b, ya, yb, zcf - 0.004, zcf, (mt or ["fridge_black"])[0], G, bevel=0.0015, segs=1, cull="-z")
    # hinge caps on top of the case over each outer corner
    for nm, xc in (("l", x0 + 0.04), ("r", x1 - 0.04)):
        box(f"fridge_hinge_cap_{nm}", xc - 0.03, xc + 0.03, h, h + 0.024, zf - 0.075, zf - 0.006, "fridge_steel", G, bevel=0.006, segs=3, uv=STEEL_H, cull="-y")
    # freezer drawer: skin + liner back, horizontal handle
    ya, yb = T["toe_h"] + 0.003, P["split"] - T["gap_h"] / 2
    box("freezer_drawer", x0 + T["edge_inset"], x1 - T["edge_inset"], ya, yb, zf - T["skin_t"], zf, "fridge_steel", G, bevel=0.0075, segs=5,
        uv=dict(STEEL_H, offset=(0.37, 0.71)))
    box("freezer_drawer_back", x0 + 0.01, x1 - 0.01, ya + 0.008, yb - 0.008, zcf + 0.001, zf - T["skin_t"] + 0.002, "fridge_black", G, bevel=0.004, segs=2, cull="-z")
    D = T["drawer_handle"]
    hbar_handle("freezer_handle", x0 + D["inset"], x1 - D["inset"], D["y"], zf, T["handle"], "fridge_steel", G)
    # toe grille: black louvres, recessed under the drawer
    zg = zf - T["toe_recess"]
    box("fridge_toe_back", x0 + 0.01, x1 - 0.01, 0.0, T["toe_h"], zb + 0.05, zg - 0.012, "fridge_black", G, bevel=0.002, segs=1, cull="-y")
    box("fridge_toe_frame", x0 + 0.012, x1 - 0.012, 0.004, T["toe_h"] - 0.002, zg - 0.012, zg, "fridge_black", G, bevel=0.003, segs=2, cull="-y")
    n = 5
    for k in range(n):
        yy = 0.016 + k * (T["toe_h"] - 0.03) / (n - 1)
        box(f"fridge_toe_slot{k}", x0 + 0.05, x1 - 0.05, yy, yy + 0.007, zg - 0.001, zg + 0.0004, "rubber", G, bevel=0.0012, segs=1)
    for k in range(9):
        xx = x0 + 0.05 + k * (x1 - x0 - 0.1) / 8
        box(f"fridge_toe_rib{k}", xx - 0.003, xx + 0.003, 0.012, T["toe_h"] - 0.012, zg - 0.0005, zg + 0.002, "fridge_black", G, bevel=0.0015, segs=1)


def french_door_fridge(fr, wall_z, counter_x1, G="room"):
    x0, x1, h, zf = fr["x0"], fr["x1"], fr["height"], fr["front_z"]
    zb = wall_z + 0.02
    P = dict(x0=x0, x1=x1, h=h, zf=zf, zb=zb, xm=(x0 + x1) / 2, split=T["split_y"],
             zcf=zf - T["door_t"] - T["gasket_crush"])
    case(P, G)
    for side in ("l", "r"):
        door(side, fr, P)
    interior(P)
    # walnut cabinet over the fridge + finished end panel between counter and fridge (flush with the cabinet face)
    gap = T["gap_mid"]
    zfc = zf + 0.04
    px1 = x0 - T["panel_gap"]
    box("over_fridge_box", px1, x1 + 0.02, h + 0.04, 2.47, zb, zfc - 0.02, "walnut", G, bevel=0.003, uv=dict(size=1.8, grain="y"), cull="-z")
    shaker_front("over_fridge_l", px1 + 0.003, P["xm"] - gap / 2, h + 0.06, 2.45, G, "door", "knob", zf=zfc, hinge="l")
    shaker_front("over_fridge_r", P["xm"] + gap / 2, x1 + 0.02, h + 0.06, 2.45, G, "door", "knob", zf=zfc, hinge="r")
    box("fridge_panel", counter_x1 + 0.003, px1, 0.0, 2.47, zb, zfc, "walnut", G, bevel=0.003, uv=dict(size=1.8, grain="y"), cull="-z,-y")
    # dark scribe filler where the over-cabinet's underside meets the fridge top
    box("over_fridge_filler", px1, x1 + 0.02, h + 0.024, h + 0.04, zb, zfc - 0.025, "toe_kick", G, bevel=0.0015, segs=1, cull="-z")
    if T["simple_interior"]:
        simplify_interior()


# ===================================================================================== QA
def swing_check(step=5):
    """Collision check of both door nodes through their swing (run on a built blend):
        blender -b assets/build/kitchen.blend --python-expr "import sys; sys.path.insert(0,'tools/blender'); import gen_fridge; gen_fridge.swing_check()"
    Counts door vertices inside the end panel, past the side wall, or inside the other (closed) door's bounds."""
    import bpy
    g = lambda v: (v.x, v.z, -v.y)
    ok = True
    for nm, lim, other in (("fridge_door_l", -T["swing_max_deg"]["l"], "fridge_door_r"), ("fridge_door_r", T["swing_max_deg"]["r"], "fridge_door_l")):
        o, ob = bpy.data.objects[nm], bpy.data.objects[other]
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        piv = o.matrix_world.translation
        ovs = [g(ob.matrix_world @ v.co) for v in ob.data.vertices]
        ox0, ox1, oz0 = min(p[0] for p in ovs), max(p[0] for p in ovs), min(p[2] for p in ovs)
        px1 = 2.05 - T["panel_gap"]
        for a in range(0, int(lim) + (1 if lim > 0 else -1), step if lim > 0 else -step):
            R = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Translation(-piv)
            hits = 0
            for v in vs:
                x, y, z = g(R @ v)
                hits += (x < px1 and -0.64 < z < 0.12) or x > 3.05 or (a != 0 and ox0 < x < ox1 and oz0 < z < 0.08 and 0.74 < y < 1.8)
            if hits:
                ok = False
                print(f"SWING {nm} {a:+4d} deg: {hits} verts collide")
    print("SWING CHECK", "clear" if ok else "FAILED")
    return ok



SIMPLE_DROP = ("fridge_duct", "fridge_ledge_", "fridge_crisper", "fridge_led_tower_", "fridge_controls", "fridge_btn",
               )  # toe grille stays: it is in the lightmapped room atlas


def simplify_interior():
    """§23b: keep liner, 3 shelves, LED, gasket/doors; remove contents that don't help the read (and their tris)."""
    import re
    dead = [o for o in K.PARTS if o.name.startswith(SIMPLE_DROP) or re.match(r"fridge_door_[lr]_(bin\d|dairy)", o.name)
            or re.match(r"fridge_shelf_\d_rail", o.name)]
    for o in dead:
        K.PARTS.remove(o)
        bpy.data.objects.remove(o)
