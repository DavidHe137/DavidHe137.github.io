"""Black hot-rolled steel window generator (environment track, window-wall unit; SPEC §3/§12/§13).

    window(w, wall_z)       the fixed frame, T mullions/transom/muntins, chamfered glazing beads, the glass lites
                            (GLASS_window, group "glass": thin flat panes, rain.js target), an operable side-hung casement
                            with a cockspur handle + peg stay, and the walnut stool + apron (walkable sill top y = y0).
    materials()             materials this module introduces (the lead's kitchen_build calls it after its own).

Sections follow hot-rolled universal steel window sections (Hope's / Crittall W20 family, docs/facts/environment-window.json):
frame Z-section 32 mm sightline inside + 12 mm bead, T-bar mullions with a 10 mm web and a rounded nose, 44 mm outer
flange the glass beds against, putty/steel beads 13 x 14 mm with a chamfer. All tunables are in SECTIONS (data, §21).
Coordinates are glTF space via kitchen_lib (metres, +Y up, room toward +Z). The glass plane is w["glass_z"].
"""
import math

import bmesh
from mathutils import Vector

import kitchen_lib as K
from kitchen_lib import box, tube

STEEL_UV = 0.5   # window_steel_* tile size (m)
SECTIONS = {
    # name: (flange half-width, web half-width, nose half-width, depth into the room from the glass, nose length)
    "frame": dict(face=0.032, depth=0.036, rebate=0.045, back=0.040),
    "mullion": dict(flange=0.022, web=0.005, nose=0.0075, depth=0.058, nose_len=0.012),
    "transom": dict(flange=0.022, web=0.005, nose=0.0075, depth=0.050, nose_len=0.012),
    "muntin": dict(flange=0.016, web=0.004, nose=0.006, depth=0.032, nose_len=0.009),
    "sash": dict(face=0.030, depth=0.030, gap=0.002),
    "bead": dict(w=0.013, h=0.014, chamfer=0.009),
}


def materials():
    d = K.define
    d("steel_window", col="window_steel_col.jpg", orm="window_steel_orm.jpg", nrm="window_steel_nrm.jpg", nrm_strength=0.6, ao=False)
    d("bronze_hw", base=(0.36, 0.22, 0.11, 1), orm="brass_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.15, ao=False)
    d("glazing_putty", base=(0.035, 0.034, 0.032, 1), rough=0.75, orm="grunge_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.4, ao=False)


# ------------------------------------------------------------------------------------------ helpers
def prism(name, outline, axis, a0, a1, material, group, bevel=0.0015, segs=2, uv_size=STEEL_UV, grain=None, smooth=True):
    """Extrude a closed 2-D outline along a world axis from a0 to a1.
    axis 'y': outline in (x, z); axis 'x': outline in (y, z); axis 'z': outline in (x, y). glTF space."""
    def P(p, q, a):
        return {"y": (p, a, q), "x": (a, p, q), "z": (p, q, a)}[axis]
    bm = bmesh.new()
    r0 = [bm.verts.new(K.B(*P(p, q, a0))) for p, q in outline]
    r1 = [bm.verts.new(K.B(*P(p, q, a1))) for p, q in outline]
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
    bm.faces.new(r0[::-1])
    bm.faces.new(r1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = K.obj_from_bm(name, bm, [material], group)
    for p in o.data.polygons:
        p.use_smooth = smooth and bool(bevel)
    if bevel:
        K.bevel_obj(o, bevel, segs, angle=30)
        K.apply_mods(o)
    K.world_uv(o, size=uv_size, grain=grain or axis)
    return o


def t_outline(s, gz, centre):
    """T-bar cross-section across its run: flange on the exterior side of the glass, web + rounded nose into the room."""
    a, w, b, d, nl = s["flange"], s["web"], s["nose"], s["depth"], s["nose_len"]
    q0, q1 = gz - 0.034, gz - 0.004
    q2, q3 = gz + d - nl, gz + d
    c = centre
    return [(c - a, q0), (c + a, q0), (c + a, q1), (c + w, q1), (c + w, q2), (c + b, q2 + 0.003), (c + b, q3), (c - b, q3),
            (c - b, q2 + 0.003), (c - w, q2), (c - w, q1), (c - a, q1)]


def frame_outline(s, gz, edge, sgn):
    """Perimeter Z-section; edge = masonry-side line, sgn = +1 if the opening lies toward +p."""
    f, dpt, rb, bk = s["face"], s["depth"], s["rebate"], s["back"]
    pts = [(0, gz - bk), (rb, gz - bk), (rb, gz - 0.004), (f, gz - 0.004), (f, gz + dpt), (0, gz + dpt)]
    return [(edge + sgn * p, q) for p, q in pts]


def bead_outline(s, gz, edge, sgn):
    w, h, ch = s["w"], s["h"], s["chamfer"]
    pts = [(0, gz + 0.003), (w, gz + 0.003), (w, gz + 0.006), (w - ch, gz + 0.003 + h), (0, gz + 0.003 + h)]
    return [(edge + sgn * p, q) for p, q in pts]


def lite(name, xa, xb, ya, yb, gz, G, sash=False):
    """One pane with its four chamfered beads (mitred by overlap) and the glass slightly into the rebates."""
    S = SECTIONS["bead"]
    box(name, xa - 0.008, xb + 0.008, ya - 0.008, yb + 0.008, gz - 0.003, gz + 0.003, "GLASS_window", "glass", bevel=0)
    m = "steel_window"
    prism(name + "_bl", bead_outline(S, gz, xa, +1), "y", ya, yb, m, G, bevel=0.0012)
    prism(name + "_br", bead_outline(S, gz, xb, -1), "y", ya, yb, m, G, bevel=0.0012)
    prism(name + "_bb", bead_outline(S, gz, ya, +1), "x", xa, xb, m, G, bevel=0.0012)
    prism(name + "_bt", bead_outline(S, gz, yb, -1), "x", xa, xb, m, G, bevel=0.0012)
    # a thin bed of old glazing putty along the bottom bead, where condensation collects
    box(name + "_putty", xa + 0.012, xb - 0.012, ya + 0.0, ya + 0.004, gz + 0.003, gz + 0.008, "glazing_putty", G, bevel=0.001)


def bolt_head(name, pos, normal_axis, r, h, material, G, segs=10):
    """Domed rivet / bolt head on a face; normal_axis in {'+z','-z','+x','-x','+y','-y'} (glTF)."""
    prof = [(0.0, 0.0), (r, 0.0), (r, h * 0.3), (r * 0.82, h * 0.75), (r * 0.45, h * 0.97), (0.0, h)]
    o = K.lathe(name, prof, material, G, segs=segs, cx=0, cz=0, smooth=80)
    o.data.transform(_place(*pos, normal_axis))
    return o


def hex_bolt(name, pos, normal_axis, r, material, G):
    """Washer + hex nut + thread stub (carriage-bolt / tie-rod hardware on the beams and lintel)."""
    prof_w = [(0.0, 0.0), (r * 1.6, 0.0), (r * 1.6, 0.003), (0.0, 0.003)]
    K.lathe(name + "_washer", prof_w, material, G, segs=16, cx=0, cz=0, smooth=30).data.transform(_place(*pos, normal_axis))
    nut = K.lathe(name + "_nut", [(0.0, 0.003), (r, 0.003), (r, 0.003 + r * 0.9), (r * 0.8, 0.003 + r * 1.0), (0.0, 0.003 + r * 1.0)],
                  material, G, segs=6, cx=0, cz=0, smooth=20)
    nut.data.transform(_place(*pos, normal_axis))
    K.lathe(name + "_stub", [(0.0, 0.0), (r * 0.5, 0.0), (r * 0.5, r * 1.6), (r * 0.4, r * 1.75), (0.0, r * 1.75)], material, G,
            segs=10, cx=0, cz=0, smooth=60).data.transform(_place(*pos, normal_axis))


def _b_rot(ax):
    """Rotation (Blender space) taking Blender +Z (glTF +Y) onto the glTF axis `ax`."""
    from mathutils import Matrix
    tgt = {"+y": (0, 0, 1), "-y": (0, 0, -1), "+z": (0, -1, 0), "-z": (0, 1, 0), "+x": (1, 0, 0), "-x": (-1, 0, 0)}[ax]
    q = Vector((0, 0, 1)).rotation_difference(Vector(tgt))
    return q.to_matrix().to_4x4()


# ------------------------------------------------------------------------------------------ the window
def window(w, wall_z, G="wall"):
    x0, x1, y0, y1, gz = w["x0"], w["x1"], w["y0"], w["y1"], w["glass_z"]
    n = w["bays"]
    bays = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    F, MU, TR, MN = SECTIONS["frame"], SECTIONS["mullion"], SECTIONS["transom"], SECTIONS["muntin"]
    m = "steel_window"
    fb = F["face"] + 0.012            # bottom rail a touch taller (weathered sill section)
    # perimeter frame (Z-section), jambs run full height, head/sill rails between them
    prism("win_frame_l", frame_outline(F, gz, x0, +1), "y", y0, y1, m, G)
    prism("win_frame_r", frame_outline(F, gz, x1, -1), "y", y0, y1, m, G)
    prism("win_frame_t", frame_outline(F, gz, y1, -1), "x", x0 + F["face"] * 0.5, x1 - F["face"] * 0.5, m, G)
    fbo = frame_outline(dict(F, face=fb, rebate=fb + 0.013), gz, y0, +1)
    prism("win_frame_b", fbo, "x", x0 + F["face"] * 0.5, x1 - F["face"] * 0.5, m, G)
    # vertical T mullions between bays (full height inside the frame)
    for i, x in enumerate(bays[1:-1]):
        prism(f"win_mull_{i}", t_outline(MU, gz, x), "y", y0 + fb - 0.002, y1 - F["face"] + 0.002, m, G)
    ty, my = w["transom_y"], w["muntin_y"]
    rows = [(y0 + fb, my), (my, ty), (ty, y1 - F["face"])]
    cb = w.get("casement_bay", w["latch_bay"] - 1)
    # transom across every bay; muntins in the fixed bays (the casement carries its own)
    for bi in range(n):
        xa = bays[bi] + (F["face"] if bi == 0 else MU["web"])
        xb = bays[bi + 1] - (F["face"] if bi == n - 1 else MU["web"])
        prism(f"win_transom_{bi}", t_outline(TR, gz, ty), "x", xa, xb, m, G)
        if bi != cb:
            prism(f"win_muntin_{bi}", t_outline(MN, gz, my), "x", xa, xb, m, G)
    for bi in range(n):
        xa = bays[bi] + (F["face"] if bi == 0 else MU["web"])
        xb = bays[bi + 1] - (F["face"] if bi == n - 1 else MU["web"])
        for ri, (ya, yb) in enumerate(rows):
            ya2 = ya + (TR["web"] if ri == 2 else MN["web"] if ri == 1 else 0)
            yb2 = yb - (TR["web"] if ri == 1 else MN["web"] if ri == 0 else 0)
            if bi == cb and ri < 2:
                continue
            lite(f"glass_{bi}_{ri}", xa, xb, ya2, yb2, gz, G)
        if bi == cb:
            casement(f"sash_{bi}", xa, xb, rows[0][0], ty - TR["web"], my, gz, G)
    stool(w, wall_z)


def casement(nm, xa, xb, ya, yb, my, gz, G):
    """Side-hung outward-opening vent: its own Z-section sash inside the fixed opening, hinged on the left jamb
    (knuckles outside), a bronze cockspur handle on the right stile and a peg stay on the bottom rail."""
    S, MN = SECTIONS["sash"], SECTIONS["muntin"]
    g = S["gap"]
    xa, xb, ya, yb = xa + g, xb - g, ya + g, yb - g
    m = "steel_window"
    f = S["face"]
    out = lambda e, sg: [(e + sg * p, q) for p, q in [(0, gz - 0.006), (f + 0.012, gz - 0.006), (f + 0.012, gz - 0.004),
                                                      (f, gz - 0.004), (f, gz + S["depth"]), (0, gz + S["depth"])]]
    prism(nm + "_l", out(xa, +1), "y", ya, yb, m, G)
    prism(nm + "_r", out(xb, -1), "y", ya, yb, m, G)
    prism(nm + "_b", out(ya, +1), "x", xa + 0.004, xb - 0.004, m, G)
    prism(nm + "_t", out(yb, -1), "x", xa + 0.004, xb - 0.004, m, G)
    ia, ib, ja, jb = xa + f, xb - f, ya + f, yb - f
    prism(nm + "_muntin", t_outline(MN, gz, my), "x", ia, ib, m, G)
    lite(nm + "_glass_0", ia, ib, ja, my - MN["web"], gz, G, sash=True)
    lite(nm + "_glass_1", ia, ib, my + MN["web"], jb, gz, G, sash=True)
    zf = gz + S["depth"]
    # --- cockspur handle on the latch (right) stile, at a hand height
    hx, hy = xb - f / 2, 1.42
    box(nm + "_hplate", hx - 0.011, hx + 0.011, hy - 0.04, hy + 0.04, zf, zf + 0.004, "bronze_hw", G, bevel=0.0035, segs=3)
    K.lathe(nm + "_hboss", [(0.0, 0.0), (0.009, 0.0), (0.0085, 0.006), (0.006, 0.012), (0.0, 0.013)], "bronze_hw", G, segs=20,
            cx=0, cz=0).data.transform(_place(hx, hy, zf + 0.004, "+z"))
    # lever: from the boss, down then curling out into a "monkey tail"
    pts = [(hx, hy, zf + 0.012), (hx - 0.004, hy - 0.02, zf + 0.016), (hx - 0.010, hy - 0.05, zf + 0.022), (hx - 0.012, hy - 0.08, zf + 0.030),
           (hx - 0.008, hy - 0.10, zf + 0.040), (hx + 0.002, hy - 0.108, zf + 0.046), (hx + 0.008, hy - 0.101, zf + 0.047)]
    tube(nm + "_lever", pts, lambda t: 0.0055 - 0.0018 * t, "bronze_hw", G, segs=14)
    K.lathe(nm + "_lever_tip", [(0.0, -0.006), (0.005, -0.004), (0.006, 0.0), (0.005, 0.004), (0.0, 0.006)], "bronze_hw", G, segs=14,
            cx=hx + 0.008, cy=hy - 0.101, cz=zf + 0.047)
    # cockspur nose engaging the keep on the mullion
    box(nm + "_spur", hx + 0.004, hx + 0.03, hy - 0.006, hy + 0.006, zf + 0.004, zf + 0.012, "bronze_hw", G, bevel=0.002)
    kx = xb + 0.004
    box(nm + "_keep", kx, kx + 0.016, hy - 0.016, hy + 0.016, zf - 0.004, zf + 0.014, "bronze_hw", G, bevel=0.003)
    # --- peg stay on the bottom rail: a flat bar with holes resting on a pin on the frame
    sy = ya + f / 2
    sx0, sx1 = xa + 0.05, xa + 0.29
    box(nm + "_stay_pivot", sx0 - 0.012, sx0 + 0.012, sy - 0.012, sy + 0.012, zf, zf + 0.004, "bronze_hw", G, bevel=0.003)
    box(nm + "_stay", sx0, sx1, sy - 0.006, sy + 0.006, zf + 0.004, zf + 0.009, "bronze_hw", G, bevel=0.0018, segs=2)
    for k in range(4):
        hxk = sx0 + 0.09 + k * 0.045
        K.lathe(f"{nm}_stay_hole_{k}", [(0.0, 0.0), (0.0035, 0.0), (0.0035, 0.0006), (0.0, 0.0006)], "glazing_putty", G, segs=12,
                cx=0, cz=0).data.transform(_place(hxk, sy, zf + 0.009, "+z"))
    K.lathe(nm + "_stay_pin", [(0.0, 0.0), (0.004, 0.0), (0.004, 0.012), (0.006, 0.013), (0.006, 0.016), (0.0, 0.017)], "bronze_hw", G,
            segs=14, cx=0, cz=0).data.transform(_place(sx0 + 0.18, sy, zf - 0.003, "+z"))
    # --- hinge knuckles visible through the glass on the exterior of the left stile
    for hy2 in (ya + 0.12, yb - 0.12):
        K.lathe(f"{nm}_hinge_{hy2:.2f}", [(0.0, -0.035), (0.0065, -0.035), (0.0065, 0.035), (0.0, 0.035)], m, G, segs=16,
                cx=xa - 0.002, cy=hy2, cz=gz - 0.016)


def _place(x, y, z, ax):
    from mathutils import Matrix
    return Matrix.Translation(K.B(x, y, z)) @ _b_rot(ax)


def stool(w, wall_z):
    """Walnut window stool (one board: into the reveal up to the frame, horns past the reveal) and an apron with a cove."""
    x0, x1, y0, gz = w["x0"], w["x1"], w["y0"], w["glass_z"]
    s = w["sill"]
    zs = wall_z + s["depth_into_room"]
    horn = s.get("horn", 0.07)
    t = s["thickness"]
    zb = gz - SECTIONS["frame"]["back"]
    outline = [(x0, zb), (x1, zb), (x1, wall_z), (x1 + horn, wall_z), (x1 + horn, zs), (x0 - horn, zs), (x0 - horn, wall_z), (x0, wall_z)]
    o = prism("sill", outline, "y", y0 - t, y0, "walnut", "counter", bevel=0.005, segs=4, uv_size=1.8, grain="x")
    K.world_uv(o, size=1.8, grain="x", offset=(0.3, 0.1))
    if s.get("apron"):
        a0 = x0 - horn + 0.015
        a1 = x1 + horn - 0.015
        box("sill_apron", a0, a1, 0.92, y0 - t, wall_z, wall_z + 0.018, "walnut", "counter", bevel=0.003, segs=2,
            uv=dict(size=1.8, grain="x", offset=(0.6, 0.2)), cull="-z,-y")
        # cove moulding tucked under the stool nose
        yb = y0 - t
        cove = [(yb, wall_z + 0.018), (yb, wall_z + 0.030), (yb - 0.004, wall_z + 0.027), (yb - 0.008, wall_z + 0.022), (yb - 0.012, wall_z + 0.018)]
        prism("sill_cove", cove, "x", a0, a1, "walnut", "counter", bevel=0.0,
              uv_size=1.8, grain="x")
