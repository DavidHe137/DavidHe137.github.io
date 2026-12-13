"""Mid-century modern plinth turntable (STYLE = "mcm" in music_record_player.py).

User direction (2026-12-13): "simpler, more mid-century modern". A low walnut-veneer plinth on four
brushed-aluminium feet, a brushed aluminium band across the front holding a bronze diamond-lattice
grille that is backlit warm amber from inside (LAMP_pilot: brighter while playing), a flat walnut
deck with a silver platter (machined ring edge), black vinyl with a plain label, a slim black
tonearm with headshell and counterweight, two small black knurled knobs, and a smoked-acrylic dust
cover hinged open at the back. No text, logos or stickers anywhere.

Node / socket / material contract is identical to the suitcase build (see the builder header).
B is the builder module (music_record_player): params, helpers, materials, bake_ao, merge.
"""
import json
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector


def _walnut(B, name, Um, Vm, px_per_m=2048, seed=201, along="u"):
    """Unique walnut-veneer texture covering Um x Vm metres; grain runs along u (or v)."""
    T = B.T
    Wd = T.res(max(64, int(Um * px_per_m)))
    Hd = T.res(max(64, int(Vm * px_per_m)))
    u, v = T.grid(Wd, Hd)
    if along == "v":
        u, v = v, u
        Um, Vm = Vm, Um
    x, y = u * Um, v * Vm
    warp = T.fbm(u, v, max(1, Um / 0.25), max(1, Vm / 0.05), 4, seed)
    lines = np.sin(2 * np.pi * (y / 0.0011 + 2.2 * warp))
    # cathedral figure: nested arches along the board
    arch = 0.5 * np.abs(np.sin(np.pi * (x / 0.42 + 0.2 * warp)))
    figure = np.sin(2 * np.pi * (y / 0.03 + arch + 0.9 * warp))
    pores = T.smoothstep(0.62, 0.9, T.vnoise(u, v, max(2, Um / 0.004), max(2, Vm / 0.0004), seed + 1) * 0.5 + 0.5)
    mott = T.fbm(u, v, max(1, Um / 0.06), max(1, Vm / 0.06), 4, seed + 2)
    t = np.clip(0.5 + 0.12 * lines + 0.11 * figure + 0.16 * mott, 0, 1)
    W = B.MCM["walnut"]
    base = T.ramp(t, [(0.0, W[0]), (0.35, W[1]), (0.7, W[2]), (1.0, W[3])])
    base = base * (1 - 0.22 * pores[..., None])
    rough = np.clip(0.36 + 0.12 * pores + 0.05 * mott, 0.2, 0.8).astype(np.float32)
    h = (-pores * 0.000012 + lines * 0.0000015).astype(np.float32)
    if along == "v":
        base = np.transpose(base, (1, 0, 2)).copy()
        rough = rough.T.copy()
        h = h.T.copy()
        Um, Vm = Vm, Um
        Wd, Hd = Hd, Wd
    nrm = T.height_to_normal(h, Um / Wd, Vm / Hd, wrap=False)
    return T.pbr(name, base=base, rough=rough, normal=nrm, coat=0.35, coat_rough=0.3)


def _lattice(B, name, cell):
    """Bronze diamond-lattice grille tile (2x2 diamonds per tile) with cut-out holes (alpha MASK)."""
    T = B.T
    N = T.res(256)
    u, v = T.grid(N, N)
    a = (u + v) * 2.0
    b = (u - v) * 2.0
    fa, fb = a - np.floor(a), b - np.floor(b)
    da = np.minimum(fa, 1 - fa)
    db = np.minimum(fb, 1 - fb)
    d = np.minimum(da, db)                      # distance to the nearest bar centreline (cell units)
    bar = T.smoothstep(0.19, 0.15, d)           # bar half-width ~ 17 % of the cell
    prof = np.sqrt(np.clip(1 - (d / 0.19) ** 2, 0, 1))
    f = T.fbm(u, v, 4, 4, 3, 211)
    base = T.ramp(np.clip(0.5 + 0.4 * f + 0.25 * prof, 0, 1), [(0, "#2a1a0e"), (0.6, "#4e361e"), (1, "#7a5a36")])
    rough = np.clip(0.42 - 0.12 * prof + 0.06 * f, 0.2, 0.8).astype(np.float32)
    nrm = T.height_to_normal((prof * 0.0002).astype(np.float32), 2 * cell / N, 2 * cell / N)
    return T.pbr(name, base=base, alpha=bar.astype(np.float32), rough=rough, metal=0.85, normal=nrm, alpha_clip=True)


def _glow(B, name):
    """Backlight card behind the grille: warm amber, brightest in the middle (LAMP_* -> runtime drives it)."""
    T = B.T
    Wd, Hd = T.res(256), T.res(96)
    u, v = T.grid(Wd, Hd)
    vig = np.exp(-(((u - 0.5) / 0.30) ** 2 + ((v - 0.5) / 0.45) ** 2))
    em = T.srgb(B.MCM["glow"])[None, None, :] * (0.08 + 0.92 * vig)[..., None]
    return T.pbr(name, base=(0.04, 0.02, 0.01), rough=0.9, emissive=em.astype(np.float32), emissive_strength=1.0,
                 extras={"on_strength": B.MCM["glow_on"], "idle_level": B.MCM["glow_idle"] / B.MCM["glow_on"]})


def _plain_label(B, name, R):
    """Plain paper label: one colour, paper fibre, a faint spindle-wear ring. No text, no marks."""
    T = B.T
    N = T.res(512)
    u, v = T.grid(N, N)
    r = np.sqrt((u - 0.5) ** 2 + (v - 0.5) ** 2) * 2 * R
    fib = T.fbm(u, v, 40, 40, 4, 221)
    base = np.broadcast_to(T.srgb(B.MCM["label"]), (N, N, 3)) * (0.92 + 0.08 * fib[..., None])
    ring = np.exp(-((r - B.HOLE_R - 0.004) / 0.002) ** 2) * (0.5 + 0.5 * T.vnoise(u, v, 60, 60, 222))
    base = T.lerp(base, base * 0.75, ring * 0.5)
    edge = np.exp(-((r - (R - 0.0015)) / 0.0004) ** 2) + np.exp(-((r - 0.0165) / 0.0004) ** 2)   # pressed rings, uninked
    halo = np.exp(-((r - B.HOLE_R) / 0.0025) ** 2)
    base = T.lerp(base, base * 0.6, halo * 0.6)
    h = (fib * 0.000004 - edge * 0.00001).astype(np.float32)
    return T.pbr(name, base=base, rough=np.clip(0.7 + 0.08 * fib, 0.5, 0.9).astype(np.float32),
                 normal=T.height_to_normal(h, 2 * R / N, 2 * R / N))


def _brushed_alu(B, name, tile_m=0.1):
    """Clean brushed aluminium: fine linear brushing along u, no scratch decals."""
    T = B.T
    N = T.res(512)
    u, v = T.grid(N, N)
    b = T.vnoise(u, v, 2, 700, 231) * 0.6 + T.vnoise(u, v, 3, 1800, 232) * 0.4
    soft = T.fbm(u, v, 3, 3, 3, 233)
    base = np.broadcast_to(T.srgb("#cfd1d3"), (N, N, 3)) * (0.96 + 0.04 * b[..., None])
    rough = np.clip(0.24 + 0.06 * b + 0.03 * soft, 0.12, 0.5).astype(np.float32)
    nrm = T.height_to_normal((b * 0.0000015).astype(np.float32), tile_m / N, tile_m / N)
    return T.pbr(name, base=base, rough=rough, metal=1.0, normal=nrm)


def _satin_black(B, name):
    """Neutral satin black (anodised / lacquer), no warm cast."""
    T = B.T
    N = T.res(256)
    u, v = T.grid(N, N)
    f = T.fbm(u, v, 4, 4, 4, 241)
    base = np.broadcast_to(T.srgb("#0b0b0c"), (N, N, 3)).copy()
    return T.pbr(name, base=base, rough=np.clip(0.42 + 0.06 * f, 0.3, 0.6).astype(np.float32), spec=0.5)


def build_mcm(B):
    G, T = B.G, B.T
    G.reset()
    M = {}
    CW, CD, RC, ZB, ZT, ZD = B.CW, B.CD, B.RC, B.ZB, B.ZT, B.ZD
    FD = B.MCM["frame_depth"]
    root = G.empty("record_player", G.W(*B.WORLD), size=0.05)

    # ---------------- materials
    M["alu"] = _brushed_alu(B, "MAT_alu_brushed")
    M["chrome"] = B.metal_tile("MAT_chrome", "#e4e6e9", 0.10, 0.16, 21)
    M["black"] = _satin_black(B, "MAT_black")
    M["rubber"] = M["black"]
    M["vinyl"] = B.vinyl_material()
    M["label"] = _plain_label(B, "PAPER_label", B.LABEL_R)
    M["lattice"] = _lattice(B, "MAT_grille_lattice", B.MCM["grille_cell"])
    M["lamp"] = _glow(B, "LAMP_pilot")
    M["acrylic"] = T.pbr("MAT_acrylic_smoke", base=B.MCM["cover_tint"], rough=0.03, alpha=B.MCM["cover_alpha"],
                         alpha_blend=True, spec=0.7, double_sided=True, extras={"acrylic": True})

    # ---------------- feet: brushed aluminium pucks with a rubber pad
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (1, -1), (-1, -1))):
        rf = B.MCM["foot_r"]
        # tapered leg: wide at the plinth, narrow at the foot, with a small collar
        f = G.lathe(f"foot_{i}", G.fillet([(0, ZB), (rf, ZB), (rf, ZB - 0.002), (rf - 0.0008, ZB - 0.0026), (rf * 0.62, 0.0022), (rf * 0.62 - 0.0008, 0.0012), (0, 0.0012)],
                                          [0, 0.0004, 0.0004, 0, 0.0006, 0, 0], 3), seg=28, parent=root)
        pad = G.lathe(f"foot_pad_{i}", [(0, 0.0012), (rf * 0.62 - 0.0009, 0.0012), (rf * 0.62 - 0.0011, 0.0), (0, 0.0)], seg=20, parent=root)
        for o in (f, pad):
            o.location = (sx * (CW / 2 - B.MCM["foot_inset"][0]), sy * (CD / 2 - B.MCM["foot_inset"][1]), 0)
        G.set_mat(f, M["alu"])
        G.set_mat(pad, M["rubber"])

    # ---------------- walnut plinth body (behind the aluminium front band)
    BD = CD - FD                              # body depth
    yb = FD / 2                               # body centre offset (toward the back)
    rr = G.RRect(CW, BD, RC, corner_seg=6, step=0.02)
    prof = G.fillet([(0.004, ZB), (0.0, ZB), (0.0, ZT), (0.004, ZT)], [0, 0.0015, 0.0022, 0], 4)
    shell, Ut, Vt = G.loft_rrect("plinth_shell", rr, prof, parent=root)
    G.orient_outward(shell, Vector((0, 0, (ZB + ZT) / 2)))
    shell.data.transform(Matrix.Translation((0, yb, 0)))
    G.uv_transform(shell, 1 / Ut, 1 / Vt)
    G.set_mat(shell, _walnut(B, "MAT_walnut_sides", Ut, Vt, px_per_m=1400, seed=201))
    top = G.rrect_cap("plinth_top", rr, 0.004, ZT, parent=root, up=True,
                      uv_fn=lambda x, y: (x / CW + 0.5, (y + yb) / CD + 0.5))
    top.data.transform(Matrix.Translation((0, yb, 0)))
    G.set_mat(top, _walnut(B, "MAT_walnut_top", CW, CD, px_per_m=2400, seed=202))
    bot = G.rrect_cap("plinth_bottom", rr, 0.004, ZB, parent=root, up=False)
    bot.data.transform(Matrix.Translation((0, yb, 0)))
    G.set_mat(bot, M["black"])

    # ---------------- front: walnut fascia above and below a slim brushed-aluminium band that holds
    # the bronze lattice grille, backlit amber from a glow card in the band's pocket
    H = ZT - ZB
    b0, bh = B.MCM["band"]
    zb0, zb1 = ZB + b0, ZB + b0 + bh
    wal_side = shell.data.materials[0]
    for nm, z0_, z1_ in (("front_fascia_low", ZB, zb0), ("front_fascia_high", zb1, ZT)):
        fs_ = G.rbox(nm, CW, FD, z1_ - z0_, bevel=0.0015, segs=2, parent=root, loc=(0, -CD / 2 + FD / 2, (z0_ + z1_) / 2))
        G.planar_uv(fs_, 1.0, axes=(0, 2))
        G.uv_transform(fs_, 1 / Ut, 1 / Vt, 0.5, 0.0)
        G.set_mat(fs_, wal_side)
    band = G.rbox("front_band", CW + 0.002, FD + 0.002, bh, bevel=0.0018, segs=3, parent=root, loc=(0, -CD / 2 + FD / 2 - 0.001, (zb0 + zb1) / 2))
    mg = B.MCM["frame_margin"]
    ww, wh = CW - 2 * mg, bh - 2 * mg
    cut = G.rbox("front_band_cut", ww, FD * 2, wh, bevel=0.0012, segs=2, parent=root, loc=(0, -CD / 2 - FD + 0.008, (zb0 + zb1) / 2))
    G.boolean(band, cut)
    G.smooth_by_angle(band, 35)
    G.planar_uv(band, 1 / 0.1, axes=(0, 2))
    G.set_mat(band, M["alu"])
    gy = -CD / 2 + 0.0030
    ov = 0.003                                     # grille tucked 3 mm behind the band lip on every side
    gx0, gx1, gz0, gz1 = -ww / 2 - ov, ww / 2 + ov, zb0 + mg - ov, zb0 + mg + wh + ov
    cell2 = 2 * B.MCM["grille_cell"]
    grille = G.mesh_obj("front_grille", [(gx0, gy, gz0), (gx1, gy, gz0), (gx1, gy, gz1), (gx0, gy, gz1)],
                        [(0, 1, 2, 3)], uvs=[(gx0 / cell2, (gz0 - zb0) / cell2), (gx1 / cell2, (gz0 - zb0) / cell2), (gx1 / cell2, (gz1 - zb0) / cell2), (gx0 / cell2, (gz1 - zb0) / cell2)],
                        parent=root, smooth=False)
    if sum(p.normal.y for p in grille.data.polygons) > 0:
        G.flip(grille)
    G.set_mat(grille, M["lattice"])
    glow_y = -CD / 2 + 0.0077   # just in front of the pocket back (no z-fight)
    glow = G.mesh_obj("pilot_jewel", [(gx0, glow_y, gz0), (gx1, glow_y, gz0), (gx1, glow_y, gz1), (gx0, glow_y, gz1)],
                      [(0, 1, 2, 3)], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], parent=root, smooth=False)
    if sum(p.normal.y for p in glow.data.polygons) > 0:
        G.flip(glow)
    G.set_mat(glow, M["lamp"])

    # ---------------- platter (silver, machined ring edge), mat, record, plain label, spindle
    C, ZM = B.C, B.Z_MAT
    rp_platter = G.empty("rp_platter", (C.x, C.y, ZD), parent=root)
    boss = G.lathe("platter_boss", G.fillet([(0, 0.003), (0.018, 0.003), (0.020, 0.0), (0, 0)], [0, 0.001, 0, 0], 3), seg=32, parent=root)
    boss.location = (C.x, C.y, ZD)
    G.set_mat(boss, M["black"])
    pr = [(0.0, 0.0035), (0.079, 0.0035), (0.0838, 0.0060), (0.0838, 0.0136), (0.0826, 0.0145), (0.0, 0.0145)]
    plat = G.lathe("platter", G.fillet(pr, [0, 0, 0.0015, 0.0006, 0, 0], 3), seg=B.SEG["platter"], parent=rp_platter,
                   radial_fn=lambda th, r, z: r - (0.00012 if (r > 0.0837 and 0.0065 < z < 0.0132 and int(z / 0.0006) % 2) else 0))  # fine machined rings
    M["platter"] = B.metal_tile("MAT_alu_platter", "#c9cbcd", 0.26, 0.06, 62, brushed=True)
    G.uv_transform(plat, 1.0, 1 / 0.03)
    G.set_mat(plat, M["platter"])
    mprof = [(0.006, 0.0145), (0.0795, 0.0145), (0.0800, ZM - 0.0003), (0.0060, ZM), (0.006, 0.0145)]
    G.set_mat(G.lathe("platter_mat", mprof, seg=48, parent=rp_platter), M["rubber"])
    rprof = G.fillet([
        (B.HOLE_R, ZM + 0.0003), (B.HOLE_R, ZM + B.Z_LABEL - 0.0002), (B.HOLE_R + 0.0004, ZM + B.Z_LABEL),
        (0.0480, ZM + B.Z_LABEL), (0.0496, ZM + B.Z_GROOVE), (0.0842, ZM + B.Z_GROOVE + 0.00005),
        (0.0856, ZM + 0.0017), (B.REC_R, ZM + 0.0011), (B.REC_R, ZM + 0.0005), (0.0856, ZM),
        (0.0842, ZM + 0.0002), (0.0496, ZM + 0.0003), (0.0480, ZM), (B.HOLE_R + 0.0004, ZM), (B.HOLE_R, ZM + 0.0003)],
        [0, 0, 0.0002, 0, 0.0004, 0, 0.0006, 0.0004, 0.0004, 0.0006, 0, 0.0004, 0, 0.0002, 0], 2)
    rec = G.lathe("record", rprof, seg=B.SEG["record"], parent=rp_platter, uv="planar")
    G.uv_transform(rec, 1 / (2 * B.REC_R), 1 / (2 * B.REC_R), 0.5, 0.5)
    G.set_mat(rec, M["vinyl"])
    lab = G.lathe("record_label", [(B.LABEL_R, ZM + B.Z_LABEL + 0.00004), (B.HOLE_R + 0.0005, ZM + B.Z_LABEL + 0.00004)], seg=72, parent=rp_platter, uv="planar")
    G.uv_transform(lab, 1 / (2 * B.LABEL_R), 1 / (2 * B.LABEL_R), 0.5, 0.5)
    lab.data.update()
    if sum(p.normal.z for p in lab.data.polygons) < 0:
        G.flip(lab)
    G.set_mat(lab, M["label"])
    sp = G.lathe("platter_spindle", G.fillet([(0, ZM + 0.0080), (0.0022, ZM + 0.0074), (0.0034, ZM + 0.0055), (0.0035, ZM - 0.002), (0, ZM - 0.002)],
                                             [0, 0.0018, 0.0006, 0, 0], 4), seg=20, parent=rp_platter)
    G.set_mat(sp, M["chrome"])

    # ---------------- slim black tonearm (straight), silver counterweight
    P, L = B.P, B.ARM_L
    base = G.lathe("tonearm_base", G.fillet([(0, B.Z_TURRET), (0.0125, B.Z_TURRET), (0.0140, B.Z_TURRET - 0.0015), (0.0140, ZD + 0.0035), (0.0165, ZD + 0.0018), (0.0168, ZD), (0, ZD)],
                                            [0, 0.0012, 0.0006, 0.001, 0.0006, 0, 0], 3), seg=40, parent=root)
    base.location = (P.x, P.y, 0)
    G.set_mat(base, M["black"])
    ring = G.lathe("tonearm_base_ring", [(0.0141, ZD + 0.0042), (0.0143, ZD + 0.0042), (0.0143, ZD + 0.0030), (0.0141, ZD + 0.0030), (0.0141, ZD + 0.0042)], seg=40, parent=root)
    ring.location = (P.x, P.y, 0)
    G.set_mat(ring, M["chrome"])
    rp_tonearm = G.empty("rp_tonearm", (P.x, P.y, B.Z_TURRET), parent=root)
    rp_tonearm.rotation_euler = (0, 0, B.REST_YAW)
    zl = B.Z_ARM - B.Z_TURRET
    yoke = G.lathe("tonearm_yoke", G.fillet([(0, 0.004), (0.008, 0.004), (0.009, 0.0), (0, 0)], [0, 0.0008, 0, 0], 3), seg=24, parent=rp_tonearm)
    G.set_mat(yoke, M["black"])
    for sx in (-1, 1):
        ch = G.rbox(f"tonearm_fork_{'L' if sx < 0 else 'R'}", 0.0018, 0.0075, zl + 0.003, bevel=0.0007, parent=rp_tonearm, loc=(sx * 0.0045, 0, (zl + 0.003) / 2 + 0.0015))
        G.set_mat(ch, M["black"])
        bc = G.lathe(f"tonearm_bearing_{'L' if sx < 0 else 'R'}", G.fillet([(0, 0.0013), (0.0016, 0.0011), (0.0018, 0.0), (0, 0)], [0, 0.0006, 0, 0], 3), seg=16, parent=rp_tonearm)
        bc.data.transform(Matrix.Rotation(sx * math.pi / 2, 4, "Y"))
        bc.location = (sx * 0.0054, 0, zl)
        G.set_mat(bc, M["chrome"])
    rp_lift = G.empty("rp_tonearm_lift", (0, 0, zl), parent=rp_tonearm)
    # headshell offset (groove tangent at mid-record), as in the suitcase build
    psi = B.YAW_MID
    nw = B.needle_at(psi)
    radial = (nw - C).normalized()
    tang = Vector((-radial.y, radial.x))
    cs, sn = math.cos(-psi), math.sin(-psi)
    tl = Vector((tang.x * cs - tang.y * sn, tang.x * sn + tang.y * cs))
    if tl.y < 0:
        tl = -tl
    off = math.atan2(-tl.x, tl.y)
    tip = Vector((0.0, -L, B.Z_TIP - B.Z_ARM))
    rot_h = Matrix.Rotation(off, 4, "Z")
    Hs = lambda x, y, z: tip + (rot_h @ Vector((x, y, z)))  # noqa: E731
    rear = Hs(0, 0.024, 0.0112)
    tube = G.sweep("tonearm_tube", [Vector((0, 0.028, 0)), Vector((0, -0.04, 0)), Vector((0, -0.08, -0.0003)), rear + (Vector((0, 0.0, 0)) if True else 0)],
                   G.circle2d(0.0027, 14), parent=rp_lift)
    G.set_mat(tube, M["black"])
    hs_shape = [(-0.0052, 0.027), (0.0052, 0.027), (0.0060, 0.004), (0.0042, -0.005), (-0.0042, -0.005), (-0.0060, 0.004)]
    vs, fs = [], []
    for z in (0.0095, 0.0118):
        for (x, y) in hs_shape:
            vs.append(Hs(x, y, z))
    n = len(hs_shape)
    fs.append(list(range(n))[::-1])
    fs.append([n + i for i in range(n)])
    for i in range(n):
        j = (i + 1) % n
        fs.append([i, j, n + j, n + i])
    hs = G.mesh_obj("tonearm_headshell", vs, fs, parent=rp_lift, smooth=False)
    bv = hs.modifiers.new("b", "BEVEL")
    bv.width = 0.0007
    bv.segments = 2
    G.apply_mods(hs)
    G.recalc(hs)
    G.smooth_by_angle(hs, 40)
    G.planar_uv(hs, 1 / 0.02)
    G.set_mat(hs, M["black"])
    fl = G.sweep("tonearm_finger_lift", [Hs(0.006, 0.004, 0.0108), Hs(0.0095, 0.003, 0.0116), Hs(0.0125, 0.002, 0.0132), Hs(0.0138, 0.0015, 0.0152)],
                 G.rrect2d(0.0030, 0.0008, 0.0003, 2), parent=rp_lift)
    G.set_mat(fl, M["chrome"])
    cart = G.rbox("tonearm_cartridge", 0.0090, 0.0165, 0.0078, bevel=0.0009, parent=rp_lift, loc=Hs(0, 0.0055, 0.0055))
    cart.rotation_euler = (0, 0, off)
    G.set_mat(cart, M["black"])
    for k, x in enumerate((-0.0024, 0.0024)):
        sc = G.lathe(f"tonearm_cart_screw_{k}", G.fillet([(0, 0.0006), (0.001, 0.0006), (0.0011, 0), (0, 0)], [0, 0.0004, 0, 0], 3), seg=10, parent=rp_lift)
        sc.location = Hs(x, 0.006, 0.0118)
        G.set_mat(sc, M["chrome"])
    cant = G.sweep("tonearm_cantilever", [Hs(0, 0.0015, 0.0018), Hs(0, 0.0, 0.0002)], G.circle2d(0.00026, 6), parent=rp_lift)
    G.set_mat(cant, M["chrome"])
    G.empty("socket_needle", tip, parent=rp_lift, size=0.003)
    cw = G.lathe("tonearm_counterweight", G.fillet([(0, 0), (0.0068, 0), (0.0076, 0.001), (0.0076, 0.017), (0.0068, 0.018), (0, 0.018)], [0, 0.0005, 0.0006, 0.0006, 0.0005, 0], 3),
                 seg=40, parent=rp_lift, radial_fn=lambda th, r, z: r + (0.00028 * abs(math.sin(th * 20)) if 0.004 < z < 0.014 and r > 0.0075 else 0))
    cw.data.transform(Matrix.Translation((0, 0.012, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    G.set_mat(cw, M["chrome"])

    # arm rest: slim black post with a fork that cradles the tube (prongs below the lifted arm)
    rest_pt = P + 0.098 * Vector((math.sin(B.REST_YAW), -math.cos(B.REST_YAW)))
    ptop = B.Z_ARM - 0.0027 - 0.0022
    post = G.lathe("arm_rest_post", G.fillet([(0, ptop), (0.0034, ptop), (0.0030, ZD + 0.006), (0.0050, ZD + 0.0025), (0.0062, ZD), (0, ZD)],
                                              [0, 0.0006, 0.002, 0.001, 0, 0], 3), seg=24, parent=root)
    post.location = (rest_pt.x, rest_pt.y, 0)
    G.set_mat(post, M["black"])
    rg = G.empty("arm_rest_frame", (rest_pt.x, rest_pt.y, 0), parent=root, rot=(0, 0, B.REST_YAW))
    for sx in (-1, 1):
        top_ = B.Z_ARM + 0.002
        pr_ = G.rbox(f"arm_rest_prong_{'L' if sx < 0 else 'R'}", 0.0016, 0.005, top_ - ptop, bevel=0.0006, segs=2, parent=rg, loc=(sx * 0.0040, 0, (top_ + ptop) / 2))
        G.set_mat(pr_, M["black"])
    pad = G.rbox("arm_rest_pad", 0.0062, 0.0052, 0.0012, bevel=0.0004, segs=2, parent=rg, loc=(0, 0, B.Z_ARM - 0.0027 - 0.0006))
    G.set_mat(pad, M["chrome"])

    # cue lever: tiny black paddle on a chrome stem
    cx, cy = B.MCM["cue"]
    cb = G.lathe("cue_base", G.fillet([(0, ZD + 0.006), (0.0035, ZD + 0.0055), (0.0040, ZD), (0, ZD)], [0, 0.001, 0, 0], 3), seg=16, parent=root)
    cb.location = (cx, cy, 0)
    G.set_mat(cb, M["chrome"])
    rp_cue = G.empty("rp_cue_lever", (cx, cy, ZD + 0.0055), parent=root)
    pad2 = G.rbox("cue_lever_paddle", 0.0036, 0.016, 0.0022, bevel=0.0008, segs=2, parent=rp_cue, loc=(0, -0.008, 0.0004))
    G.set_mat(pad2, M["black"])

    # two small black knurled knobs, front right, with a silver dot
    for i, (kx, ky) in enumerate(B.MCM["knobs"]):
        r = B.MCM["knob_r"]
        kn = G.lathe(f"knob_{i}", G.fillet([(0, 0.0095), (r - 0.0006, 0.0095), (r, 0.0085), (r, 0.0008), (r + 0.0006, 0.0), (0, 0)], [0, 0.0008, 0.0003, 0.0003, 0, 0], 3),
                     seg=48, parent=root, radial_fn=lambda th, rr, z: rr + (0.0003 * abs(math.cos(th * 20)) if 0.0015 < z < 0.0082 and rr > r - 1e-4 else 0))
        kn.location = (kx, ky, ZD)
        kn.rotation_euler = (0, 0, 0.6 * i - 0.3)
        G.set_mat(kn, M["black"])
        dot = G.lathe(f"knob_dot_{i}", [(0, 0.0003), (0.0008, 0.0003), (0.0008, 0), (0, 0)], seg=10, parent=kn)
        dot.location = (0, r - 0.0022, 0.0095)
        G.set_mat(dot, M["chrome"])

    # ---------------- smoked acrylic dust cover, hinged open at the back on two black hinges
    HG = 0.003                                  # hinge axis this far above the deck (open cover clears it)
    hy = CD / 2 - 0.002
    rp_lid = G.empty("rp_lid", (0, hy, ZT + HG), parent=root)
    lid = G.empty("lid_body", (0, -hy, -HG), parent=rp_lid)
    t = B.MCM["cover_t"]
    outer = G.rbox("lid_cover", CW, CD, B.LH, bevel=0.004, segs=3, parent=lid, loc=(0, 0, B.LH / 2))
    inner = G.rbox("lid_cover_cut", CW - 2 * t, CD - 2 * t, B.LH, bevel=0.0025, segs=3, parent=lid, loc=(0, 0, B.LH / 2 - t))
    G.boolean(outer, inner)
    G.smooth_by_angle(outer, 35)
    G.set_mat(outer, M["acrylic"])
    # polished edges: the bevel faces get a brighter, more opaque acrylic so the cover reads as a sheet
    rim = T.pbr("MAT_acrylic_edge", base="#b8b0a6", rough=0.05, alpha=0.55, alpha_blend=True, spec=0.8, double_sided=True, extras={"acrylic": True})
    outer.data.materials.append(rim)
    for pz in outer.data.polygons:
        if max(abs(pz.normal.x), abs(pz.normal.y), abs(pz.normal.z)) < 0.97:
            pz.material_index = 1
    for i, sx in enumerate((-1, 1)):
        x = sx * B.MCM["hinge_x"]
        lp = G.rbox(f"hinge_plinth_{i}", 0.020, 0.0016, 0.016, bevel=0.0005, segs=2, parent=root, loc=(x, CD / 2 + 0.0008, ZT - 0.007))
        G.set_mat(lp, M["black"])
        br = G.lathe(f"hinge_barrel_{i}", G.fillet([(0, 0.020), (0.0024, 0.020), (0.0024, 0.0), (0, 0)], [0, 0.0006, 0.0006, 0], 3), seg=16, parent=root)
        br.data.transform(Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -0.010)))
        br.location = (x, hy + 0.0025, ZT + HG)
        G.set_mat(br, M["black"])
        cp = G.rbox(f"hinge_cover_{i}", 0.020, 0.0016, 0.014, bevel=0.0005, segs=2, parent=lid, loc=(x, CD / 2 + 0.0008, 0.010))
        G.set_mat(cp, M["black"])
    rp_lid.rotation_euler = (B.LID_OPEN, 0, 0)
    bpy.context.view_layer.update()

    # ---------------- contact shadow decal (stops at the sill nosing), collider, sockets
    Nn = T.res(128)
    uu, vv = T.grid(Nn, Nn)
    ex, ey = CW / 2 + 0.03, CD / 2 + 0.03
    y0s = max(B.SILL_FRONT_LOCAL_Y, -ey)
    xx = (uu - 0.5) * 2 * ex
    yy = y0s + vv * (ey - y0s)
    dx = np.maximum(np.abs(xx) - (CW / 2 - RC), 0)
    dy = np.maximum(np.abs(yy) - (CD / 2 - RC), 0)
    sd = np.sqrt(dx * dx + dy * dy) - RC
    al = np.clip(0.8 * np.exp(-np.maximum(sd, 0) / 0.008) - 0.02, 0, 0.8)
    shm = T.pbr("SHADOW_contact", base=np.zeros((Nn, Nn, 3), np.float32), alpha=al.astype(np.float32), rough=1.0, alpha_blend=True, spec=0.0)
    cs_ = G.mesh_obj("rp_contact_shadow", [(-ex, y0s, 0.0004), (ex, y0s, 0.0004), (ex, ey, 0.0004), (-ex, ey, 0.0004)], [(0, 1, 2, 3)],
                     uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], parent=root, smooth=False)
    G.set_mat(cs_, shm)
    col = G.rbox("col_record_player", CW + 0.004, CD + 0.004, 0.110, bevel=0.0, parent=root, loc=(0, 0, 0.055))
    col.display_type = "BOUNDS"
    G.empty("socket_record_center", (C.x, C.y, ZD + ZM + B.Z_LABEL), parent=root, size=0.005)
    for nm, yaw in (("rest", B.REST_YAW), ("lead_in", B.YAW_LEAD), ("run_out", B.YAW_RUNOUT)):
        q = B.needle_at(yaw)
        G.empty(f"socket_tonearm_{nm}", (q.x, q.y, B.Z_TIP), parent=root, size=0.004)
    sw = G.W(*B.STAGE_WORLD) - G.W(*B.WORLD)
    stage = G.empty("socket_rat_stage", (sw.x, sw.y, 0.0), parent=root, size=0.02)
    stage.rotation_euler = (0, 0, math.radians(B.STAGE_YAW))
    stage["yaw"] = math.radians(B.STAGE_YAW)

    meta = {
        "style": "mcm", "rpm": B.RPM, "platter_dir": -1,
        "yaw": {"rest": B.REST_YAW, "lead_in": B.YAW_LEAD, "run_out": B.YAW_RUNOUT, "mid": B.YAW_MID},
        "lift_rad": B.LIFT, "cue_up_rad": B.CUE_UP, "cue_down_rad": 0.0, "lid_open_rad": B.LID_OPEN,
        "arm_length": L, "headshell_offset_rad": off,
        "groove_r": {"lead_in": B.GROOVE_OUT, "run_out": B.GROOVE_IN}, "record_r": B.REC_R, "label_r": B.LABEL_R,
        "pivot_local": [P.x, B.Z_TURRET, -P.y], "record_center_local": [C.x, ZD + ZM + B.Z_LABEL, -C.y],
        "case": {"w": CW, "d": CD, "h": ZT, "lid_h": B.LH},
        "glow": {"material": "LAMP_pilot", "on_strength": B.MCM["glow_on"], "idle": B.MCM["glow_idle"]},
        "notes": "rotations are glTF local radians: rp_platter.rotation.y = platter_dir*omega*t; rp_tonearm.rotation.y = yaw; "
                 "rp_tonearm_lift.rotation.x = lift (negative lifts the stylus); rp_cue_lever.rotation.x (negative = up).",
    }
    root["rp_meta"] = json.dumps(meta)
    return root, meta
