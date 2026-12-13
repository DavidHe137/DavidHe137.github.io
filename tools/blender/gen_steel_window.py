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
    "frame": dict(face=0.050, depth=0.044, rebate=0.062, back=0.040),
    "mullion": dict(flange=0.028, web=0.011, nose=0.013, depth=0.072, nose_len=0.016),
    "transom": dict(flange=0.024, web=0.006, nose=0.009, depth=0.058, nose_len=0.013),
    "muntin": dict(flange=0.012, web=0.0025, nose=0.0042, depth=0.026, nose_len=0.007),
    "sash": dict(face=0.032, depth=0.054, gap=0.0025),
    "bead": dict(w=0.008, h=0.011, chamfer=0.006),
}


def materials():
    d = K.define
    d("steel_window", col="window_steel_col.jpg", orm="window_steel_orm.jpg", nrm="window_steel_nrm.jpg", nrm_strength=0.6, ao=False, spec=0.35)
    d("bronze_hw", base=(0.13, 0.085, 0.05, 1),   # oil-rubbed bronze: dark, polished only where gripped
      orm="brass_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.15, ao=False)
    d("iron_hw", base=(0.028, 0.026, 0.024, 1), orm="black_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.5, ao=False)
    d("iron_worn", base=(0.30, 0.29, 0.27, 1), rough=0.28, metal=1.0, orm=None, nrm="grunge_nrm.jpg", nrm_strength=0.3, ao=False)
    d("putty_ext", base=(0.36, 0.35, 0.32, 1), rough=0.85, orm="grunge_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.8, ao=False)
    d("walnut_stool", col="walnut_col.jpg", orm="walnut_orm.jpg", nrm="walnut_nrm.jpg", ao=False, tint=(0.60, 0.64, 0.72, 1))
    d("glazing_putty", base=(0.035, 0.034, 0.032, 1), rough=0.75, orm="grunge_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.4, ao=False)


# ------------------------------------------------------------------------------------------ helpers
def prism(name, outline, axis, a0, a1, material, group, bevel=0.0008, segs=1, uv_size=STEEL_UV, grain=None, smooth=True):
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
    # exterior face putty: a 45-degree fillet of old linseed putty bedding each lite on the outside (seen through the glass)
    pz = gz - 0.003
    def fil(e, sg):
        return [(e, pz), (e + sg * 0.011, pz), (e, pz - 0.011)]
    prism(name + "_px_l", [(p_, q) for p_, q in fil(xa, +1)], "y", ya, yb, "putty_ext", G, bevel=0.0)
    prism(name + "_px_r", [(p_, q) for p_, q in fil(xb, -1)], "y", ya, yb, "putty_ext", G, bevel=0.0)
    prism(name + "_px_b", [(p_, q) for p_, q in fil(ya, +1)], "x", xa, xb, "putty_ext", G, bevel=0.0)
    prism(name + "_px_t", [(p_, q) for p_, q in fil(yb, -1)], "x", xa, xb, "putty_ext", G, bevel=0.0)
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
    tmy = w.get("top_muntin_y", (ty + y1) / 2)
    across = w.get("lites_across", 2)            # factory sash: each ~0.5 m bay divided into small lites
    rows = [(y0 + fb, my), (my, ty), (ty, tmy), (tmy, y1 - F["face"])]
    bars = ["muntin", "transom", "muntin"]        # bar kind between consecutive rows
    cb = w.get("casement_bay", w["latch_bay"] - 1)
    for bi in range(n):
        xa = bays[bi] + (F["face"] if bi == 0 else MU["web"])
        xb = bays[bi + 1] - (F["face"] if bi == n - 1 else MU["web"])
        cas = bi == cb
        for k, kind in enumerate(bars):
            if cas and k == 0:
                continue                          # the casement carries its own muntin
            yk = rows[k][1]
            prism(f"win_bar_{bi}_{k}", t_outline(SECTIONS[kind], gz, yk), "x", xa, xb, m, G)
        cols = [xa + (xb - xa) * j / across for j in range(across + 1)]
        ylo = ty if cas else y0 + fb
        for j, xm in enumerate(cols[1:-1]):
            prism(f"win_vmuntin_{bi}_{j}", t_outline(MN, gz, xm), "y", ylo - 0.002, y1 - F["face"] + 0.002, m, G)
        for ri, (ya, yb) in enumerate(rows):
            if cas and ri < 2:
                continue
            ya2 = ya + (SECTIONS[bars[ri - 1]]["web"] if ri > 0 else 0)
            yb2 = yb - (SECTIONS[bars[ri]]["web"] if ri < len(bars) else 0)
            for j in range(across):
                xa2 = cols[j] + (MN["web"] if j > 0 else 0)
                xb2 = cols[j + 1] - (MN["web"] if j < across - 1 else 0)
                lite(f"glass_{bi}_{ri}_{j}", xa2, xb2, ya2, yb2, gz, G)
        if cas:
            casement(f"sash_{bi}", xa, xb, rows[0][0], ty - TR["web"], my, gz, G, across)
    # perimeter sealant/pointing bead where the steel frame meets the brick reveal (dark, slightly glossy, uneven)
    zc = gz + F["depth"]
    for nm2, pts in (("l", [(x0 + 0.004, y0 + 0.004, zc), (x0 + 0.004, y1 - 0.004, zc)]), ("r", [(x1 - 0.004, y0 + 0.004, zc), (x1 - 0.004, y1 - 0.004, zc)]),
                     ("t", [(x0 + 0.004, y1 - 0.004, zc), (x1 - 0.004, y1 - 0.004, zc)])):
        tube(f"win_seal_{nm2}", pts, 0.0055, "glazing_putty", G, segs=10, caps=True)
    stool(w, wall_z)


def casement(nm, xa, xb, ya, yb, my, gz, G, across=2):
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
    cols = [ia + (ib - ia) * j / across for j in range(across + 1)]
    for j, xm in enumerate(cols[1:-1]):
        prism(f"{nm}_vmuntin_{j}", t_outline(MN, gz, xm), "y", ja, jb, m, G)
    for j in range(across):
        xa2 = cols[j] + (MN["web"] if j > 0 else 0)
        xb2 = cols[j + 1] - (MN["web"] if j < across - 1 else 0)
        lite(f"{nm}_glass_0_{j}", xa2, xb2, ja, my - MN["web"], gz, G, sash=True)
        lite(f"{nm}_glass_1_{j}", xa2, xb2, my + MN["web"], jb, gz, G, sash=True)
    zf = gz + S["depth"]
    # --- cast-iron cam latch on the latch (right) stile: backplate, boss, a lever angled down with a worn ball end,
    # the cam nose engaging a keep on the mullion. Same black as the frame; rubbed to bare iron where hands go.
    hx, hy = xb - f / 2, 1.42
    hw = "iron_hw"
    box(nm + "_hplate", hx - 0.012, hx + 0.012, hy - 0.045, hy + 0.035, zf, zf + 0.005, hw, G, bevel=0.003, segs=3)
    for dy in (-0.032, 0.024):
        bolt_head(f"{nm}_hscrew_{dy}", (hx, hy + dy, zf + 0.005), "+z", 0.0035, 0.0018, hw, G, segs=8)
    K.lathe(nm + "_hboss", [(0.0, 0.0), (0.010, 0.0), (0.0095, 0.007), (0.007, 0.014), (0.0, 0.015)], "bronze_hw", G, segs=20,
            cx=0, cz=0).data.transform(_place(hx, hy, zf + 0.005, "+z"))
    pts = [(hx, hy, zf + 0.016), (hx - 0.012, hy - 0.012, zf + 0.020), (hx - 0.045, hy - 0.04, zf + 0.026), (hx - 0.075, hy - 0.062, zf + 0.030)]
    tube(nm + "_lever", pts, lambda t: 0.0062 - 0.0022 * t, "bronze_hw", G, segs=14)
    K.lathe(nm + "_lever_tip", [(0.0, -0.0085), (0.006, -0.006), (0.0085, 0.0), (0.006, 0.006), (0.0, 0.0085)], "bronze_hw", G, segs=16,
            cx=hx - 0.078, cy=hy - 0.064, cz=zf + 0.031)
    box(nm + "_spur", hx + 0.004, hx + 0.03, hy - 0.007, hy + 0.007, zf + 0.004, zf + 0.013, hw, G, bevel=0.002)
    kx = xb + 0.004
    # keep: a cast lug screwed to the mullion nose, hooked to take the cam
    box(nm + "_keep", kx, kx + 0.012, hy - 0.022, hy + 0.022, zf - 0.006, zf + 0.004, hw, G, bevel=0.0025, segs=2)
    box(nm + "_keep_hook", kx, kx + 0.012, hy + 0.007, hy + 0.016, zf + 0.004, zf + 0.016, hw, G, bevel=0.002, segs=2)
    for dy in (-0.015, 0.0):
        bolt_head(f"{nm}_kscrew_{dy}", (kx + 0.006, hy + dy - 0.002, zf + 0.004), "+z", 0.003, 0.0015, hw, G, segs=8)
    # --- peg stay on the bottom rail: a flat bar with holes resting on a pin on the frame
    sy = ya + f / 2
    sx0, sx1 = xa + 0.05, xa + 0.29
    box(nm + "_stay_pivot", sx0 - 0.012, sx0 + 0.012, sy - 0.012, sy + 0.012, zf, zf + 0.004, "iron_hw", G, bevel=0.003)
    box(nm + "_stay", sx0, sx1, sy - 0.006, sy + 0.006, zf + 0.004, zf + 0.009, "iron_hw", G, bevel=0.0018, segs=2)
    for k in range(4):
        hxk = sx0 + 0.09 + k * 0.045
        K.lathe(f"{nm}_stay_hole_{k}", [(0.0, 0.0), (0.0035, 0.0), (0.0035, 0.0006), (0.0, 0.0006)], "glazing_putty", G, segs=12,
                cx=0, cz=0).data.transform(_place(hxk, sy, zf + 0.009, "+z"))
    K.lathe(nm + "_stay_pin", [(0.0, 0.0), (0.004, 0.0), (0.004, 0.012), (0.006, 0.013), (0.006, 0.016), (0.0, 0.017)], "iron_worn", G,
            segs=14, cx=0, cz=0).data.transform(_place(sx0 + 0.18, sy, zf - 0.003, "+z"))
    # --- hinge knuckles visible through the glass on the exterior of the left stile
    for hy2 in (ya + 0.10, (ya + yb) / 2, yb - 0.10):
        # three butt-hinge knuckles proud of the hinge stile (inside face), with pin caps
        K.lathe(f"{nm}_hinge_{hy2:.2f}", [(0.0, -0.045), (0.0055, -0.045), (0.0085, -0.04), (0.0085, 0.04), (0.0055, 0.045), (0.0, 0.045)],
                m, G, segs=16, cx=xa - 0.003, cy=hy2, cz=gz + S["depth"] + 0.004)
        box(f"{nm}_hleaf_{hy2:.2f}", xa - 0.003, xa + 0.022, hy2 - 0.04, hy2 + 0.04, gz + S["depth"] - 0.001, gz + S["depth"] + 0.003, m, G,
            bevel=0.0012)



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
    o = prism("sill", outline, "y", y0 - t, y0, "walnut_stool", "counter", bevel=0.010, segs=5, uv_size=1.8, grain="x")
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
