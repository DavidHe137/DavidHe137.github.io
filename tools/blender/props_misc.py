"""Pantry jars, basil plant + leaf, matchbox stand, recipe card, letterboard."""
import math
import random
import os
import numpy as np
import bpy
from mathutils import Vector, Matrix, Euler
import props_lib as L
import props_tex as T
import props_layout as PL
from props_lib import W
from props_hero import COUNTER_Y, JARS_XZ, SILL, BASIL_X, MATCHBOX, LETTERBOARD, _mcache, wood_mat

HERE = os.path.dirname(os.path.abspath(__file__))
TEXT_DIR = os.path.join(HERE, "..", "..", "assets", "build", "props_text")


def load_png(name):
    """Load a PNG rendered by props_text.mjs as a float array (H,W,4), row 0 = bottom."""
    p = os.path.join(TEXT_DIR, name)
    if not os.path.exists(p):
        return None
    im = bpy.data.images.load(p)
    im.colorspace_settings.name = "Non-Color"
    a = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4)
    bpy.data.images.remove(im)
    return a


def resize_nn(a, h, w):
    ys = (np.arange(h) * a.shape[0] / h).astype(int)
    xs = (np.arange(w) * a.shape[1] / w).astype(int)
    return a[ys][:, xs]


# ======================================================================== GLASS JARS
def glass_mat():
    if "glass" not in _mcache:
        _mcache["glass"] = L.pbr("GLASS_jar", base=(0.96, 0.98, 0.97), rough=0.04, transmission=1.0, ior=1.5, spec=0.5,
                                 extras=dict(thickness=0.003, attenuation_color=[0.85, 0.95, 0.9], attenuation_distance=0.12))
    return _mcache["glass"]


def jar(name, parent, R, Hh, lid="wood", seed=0):
    g = L.empty(name, (0, 0, 0), parent)
    t = 0.0028
    outer = L.fillet([(0.0, 0.0), (R - 0.006, 0.0), (R, 0.006), (R, Hh - 0.02), (R - 0.006, Hh - 0.010), (R - 0.008, Hh - 0.008), (R - 0.008, Hh)], [0, 0.004, 0.0, 0.012, 0.004, 0.0, 0], 6)
    lip = [(R - 0.0075, Hh + 0.0012), (R - 0.0095, Hh + 0.0012)]
    inner = L.fillet([(R - 0.008 - t, Hh), (R - 0.008 - t, Hh - 0.010), (R - t, Hh - 0.021), (R - t, 0.008), (R - t - 0.006, 0.006), (0.0, 0.006)], [0, 0.002, 0.012, 0.005, 0, 0], 6)
    prof = L.resample(outer + lip + inner, 0.003)
    body, _ = L.lathe(name + "_glass", prof, seg=72, parent=g)
    L.set_mat(body, glass_mat())
    # lid
    if lid == "wood":
        lp = L.fillet([(0.0, Hh + 0.018), (R - 0.004, Hh + 0.018), (R - 0.004, Hh + 0.004), (R - 0.0085, Hh + 0.004), (R - 0.0085, Hh - 0.006), (0.0, Hh - 0.006)], [0, 0.003, 0.0015, 0, 0, 0], 4)
        lob, _ = L.lathe(name + "_lid", L.resample(lp, 0.002), seg=64, parent=g)
        L.set_mat(lob, lid_mat())
        # silicone seal
        sp = L.fillet([(R - 0.0085, Hh + 0.0045), (R - 0.0074, Hh + 0.0045), (R - 0.0074, Hh + 0.0005), (R - 0.0085, Hh + 0.0005)], 0.0004, 2)
        sob, _ = L.lathe(name + "_seal", sp, seg=64, parent=g)
        L.set_mat(sob, L.pbr("RUBBER_seal", base=T.srgb("#d8d2c4"), rough=0.6))
    else:
        cp = L.fillet([(0.0, Hh + 0.012), (R - 0.009, Hh + 0.012), (R - 0.0095, Hh - 0.012), (0.0, Hh - 0.012)], [0, 0.0015, 0.001, 0], 3)
        cob, _ = L.lathe(name + "_cork", L.resample(cp, 0.002), seg=48, parent=g)
        L.set_mat(cob, cork_mat())
    return g, R - t - 0.0003


def lid_mat():
    if "lid" not in _mcache:
        _mcache["lid"] = wood_mat("WOOD_jar_lid", L.res(512), L.res(512), 0.12, 0.12, ("#c89a64", "#9c7040"), 701, ring=0.0025, rough=(0.45, 0.6), along="u")
    return _mcache["lid"]


def cork_mat():
    if "cork" not in _mcache:
        u, v = T.grid(L.res(256), L.res(256))
        w = T.worley(u, v, 50, 30, seed=711)
        n = T.fbm(u, v, 16, 10, 4, seed=712)
        col = T.ramp(np.clip(0.5 + 0.4 * n - 0.6 * T.smoothstep(0.2, 0.0, w[0]) * (w[2] > 0.5), 0, 1), [(0, "#5a3a20"), (0.5, "#a77a4a"), (1, "#c9a070")])
        h = n * 0.0002 - T.smoothstep(0.2, 0.0, w[0]) * 0.0002
        _mcache["cork"] = L.pbr("MAT_cork", base=col, rough=0.85, normal=T.height_to_normal(h, 0.1 / L.res(256), 0.05 / L.res(256)))
    return _mcache["cork"]


def build_jars():
    root = L.empty("prop_jars", W(JARS_XZ[0], COUNTER_Y, JARS_XZ[1]))
    rnd = random.Random(5)
    # pasta (penne) jar
    g1, ri1 = jar("jar_pasta", root, 0.048, 0.215, "wood", 1)
    g1.location = (0.0, 0.0, 0.0)
    fill_pasta(g1, ri1, 0.15, rnd)
    # beans jar
    g2, ri2 = jar("jar_beans", root, 0.042, 0.155, "cork", 2)
    g2.location = (0.105, -0.03, 0)
    fill_beans(g2, ri2, 0.11, rnd)
    # flour jar
    g3, ri3 = jar("jar_flour", root, 0.05, 0.18, "wood", 3)
    g3.location = (-0.03, 0.105, 0)
    fill_flour(g3, ri3, 0.115)
    labels = load_png("jar_labels.png")
    if labels is not None:
        for i, (g, R, z0, z1) in enumerate(((g1, 0.048, 0.06, 0.105), (g2, 0.042, 0.045, 0.085), (g3, 0.05, 0.07, 0.112))):
            x0 = 20 + i * 335
            reg = labels[512 - 340:512 - 120, x0:x0 + 310]
            col = reg[..., :3] ** 2.2
            u, v = T.grid(reg.shape[1], reg.shape[0])
            col = col * (0.92 + 0.1 * T.fbm(u, v, 20, 14, 4, seed=760 + i))[..., None]
            span = 0.75 * 0.045 / R
            seg = 24
            verts, uvs, faces = [], [], []
            for j in range(seg + 1):
                a = -math.pi / 2 - span / 2 + span * j / seg
                for zz, vv in ((z0, 0.0), (z1, 1.0)):
                    verts.append(((R + 0.0005) * math.cos(a), (R + 0.0005) * math.sin(a), zz))
                    uvs.append((j / seg, vv))
            for j in range(seg):
                faces.append((2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1))
            lab = L.mesh_obj(f"jar_label_{i}", verts, faces, uvs, g)
            L.set_mat(lab, L.pbr(f"PAPER_jar_label_{i}", base=col, alpha=reg[..., 3], rough=0.8, alpha_clip=0.5))
    L.empty("socket_porters_start", (0.13, -0.10, 0), root)
    return root


def fill_pasta(g, ri, fill, rnd):
    mat = L.pbr("FOOD_penne", base=T.srgb("#e6c27a"), rough=0.55, extras=dict(sss=list(T.srgb("#f0c060")), sss_strength=0.6))
    # one penne mesh: ridged tube with diagonal cut ends
    n, seg = 10, 16
    ln, rad = 0.032, 0.0046  # mezze penne: fits the 96 mm jar without poking through
    verts, faces = [], []
    for i in range(n + 1):
        s = i / n
        for j in range(seg):
            a = 2 * math.pi * j / seg
            for rr, inner in ((rad * (1 + 0.04 * math.cos(a * 8)), 0), (rad - 0.0009, 1)):
                pass
    # build as solidified ridged tube via lathe then shear ends
    prof = [(rad - 0.0009, -ln / 2), (rad, -ln / 2), (rad, -ln / 6), (rad, ln / 6), (rad, ln / 2), (rad - 0.0009, ln / 2), (rad - 0.0009, -ln / 2 + 0.0001)]
    proto, _ = L.lathe("penne_proto", prof, seg=12, radial_fn=lambda th, t, r, z: (0.00025 * math.cos(th * 6) * (r >= rad - 1e-5), 0))
    # diagonal cut: shear z by x
    for v in proto.data.vertices:
        v.co.z += v.co.x * 0.7
    L.set_mat(proto, mat)
    pieces = []
    for k in range(210):
        shell = k < 170
        r = (ri - 0.0058) if shell else (ri - 0.012) * math.sqrt(rnd.random())
        a = rnd.random() * 2 * math.pi
        z = 0.012 + rnd.random() * (fill - 0.02)
        # shell pieces lie tangent to the glass (long axis in the tangent plane), like real packed pasta
        tilt = rnd.uniform(-1.2, 1.2)
        if shell:
            m = Matrix.Translation((r * math.cos(a), r * math.sin(a), z)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.pi / 2 + tilt, 4, "X") @ Matrix.Rotation(rnd.uniform(0, 6.28), 4, "Z")
            p = L.instance_copy(proto, f"penne_{k}", None, share=False)
            p.matrix_basis = m
        else:
            p = L.instance_copy(proto, f"penne_{k}", None, loc=(r * math.cos(a), r * math.sin(a), z),
                                rot=(rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)), share=False)
        L.bake_transform(p)
        if any(math.hypot(v.co.x, v.co.y) > ri - 0.0002 or v.co.z < 0.0068 for v in p.data.vertices):
            bpy.data.objects.remove(p)  # would poke through the glass: reject
            continue
        pieces.append(p)
    bpy.data.objects.remove(proto)
    pm = L.join(pieces, "jar_pasta_penne")
    pm.parent = g
    core, _ = L.lathe("jar_pasta_core", [(0.0, 0.007), (ri - 0.013, 0.007), (ri - 0.013, fill - 0.012), (0.0, fill - 0.006)], seg=24, parent=g)
    L.set_mat(core, L.pbr("FOOD_penne_shadow", base=T.srgb("#b8924c"), rough=0.9))


def fill_beans(g, ri, fill, rnd):
    mats = [L.pbr("FOOD_bean_borlotti", base=bean_tex(1), rough=0.35, coat=0.3, extras=dict(sss=[0.6, 0.4, 0.3], sss_strength=0.3)),
            L.pbr("FOOD_bean_white", base=T.srgb("#e8e0cc"), rough=0.35, coat=0.3, extras=dict(sss=[0.9, 0.85, 0.7], sss_strength=0.4)),
            L.pbr("FOOD_bean_black", base=T.srgb("#141010"), rough=0.25, coat=0.5)]
    protos = []
    for k in range(3):
        b, _ = L.lathe(f"bean_proto{k}", [(0.0, -0.0042), (0.0032, -0.0032), (0.0042, 0.0), (0.0032, 0.0032), (0.0, 0.0042)], seg=10)
        b.scale = (1.0, 0.75, 1.55 if k == 0 else 1.35)
        b.data.transform(Matrix.Diagonal((1.0, 0.75, 1.5, 1)))
        uvl = b.data.uv_layers[0]
        L.set_mat(b, mats[k])
        protos.append(b)
    pieces = []
    for k in range(115):
        shell = k < 190
        a = rnd.random() * 2 * math.pi
        r = ri - 0.0068 if shell else (ri - 0.008) * math.sqrt(rnd.random())
        z = 0.011 + rnd.random() * (fill - 0.014) if shell else fill - 0.004 - rnd.random() * 0.006
        kind = rnd.choices((0, 1, 2), (0.5, 0.3, 0.2))[0]
        p = L.instance_copy(protos[kind], f"bean_{k}", None, loc=(r * math.cos(a), r * math.sin(a), z), rot=(rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)), scale=1.0, share=False)
        L.bake_transform(p)
        if any(math.hypot(v.co.x, v.co.y) > ri - 0.0008 for v in p.data.vertices):
            bpy.data.objects.remove(p)
            continue
        pieces.append(p)
    for b in protos:
        bpy.data.objects.remove(b)
    bm = L.join(pieces, "jar_beans_beans")
    bm.parent = g
    core, _ = L.lathe("jar_beans_core", [(0.0, 0.007), (ri - 0.008, 0.007), (ri - 0.008, fill - 0.006), (0.0, fill - 0.004)], seg=24, parent=g)
    L.set_mat(core, L.pbr("FOOD_bean_shadow", base=T.srgb("#8a6650"), rough=0.9))


def bean_tex(seed):
    u, v = T.grid(L.res(256), L.res(256))
    n = T.fbm(u, v, 6, 12, 5, seed=720 + seed)
    sp = T.smoothstep(0.1, 0.4, T.fbm(u, v, 14, 24, 4, seed=730 + seed))
    return T.lerp(T.srgb("#e6d2b8"), T.srgb("#8a2a2a"), np.clip(sp + 0.1 * n, 0, 1))


def fill_flour(g, ri, fill):
    n = 48
    rr = ri - 0.0004
    prof = [(0.0, 0.0065), (rr - 0.004, 0.0065), (rr, 0.0085), (rr, fill)]
    # top: scooped surface (a crater offset to one side)
    for i in range(1, 25):
        t = i / 24
        r = rr * (1 - t)
        prof.append((max(r, 1e-4), fill + 0.004 * t))
    def crater(th, t, r, z):
        if z < fill - 1e-4:
            return (0, 0)
        x, y = r * math.cos(th), r * math.sin(th)
        d = math.hypot(x - 0.012, y + 0.008)
        dz = -0.012 * math.exp(-(d / 0.02) ** 2) + 0.0015 * math.sin(th * 7 + r * 400) * (r / rr)
        return (0, dz)
    ob, _ = L.lathe("jar_flour_flour", prof, seg=72, parent=g, radial_fn=crater)
    u, v = T.grid(L.res(256), L.res(256))
    nn = T.fbm(u, v, 20, 20, 4, seed=740)
    L.set_mat(ob, L.pbr("FOOD_flour", base=T.lerp(T.srgb("#efe9dc"), T.srgb("#e2d8c4"), np.clip(0.5 + 0.5 * nn, 0, 1)), rough=0.95, sheen=0.5, sheen_rough=0.8,
                        normal=T.height_to_normal(nn * 0.0002, 0.3 / L.res(256), 0.1 / L.res(256))))


# ======================================================================== BASIL
def leaf_geo(name, parent=None, length=0.045, width=0.026, cup=0.006, curl=0.004, seed=0, nu=6, nv=4):
    """Basil leaf along +X from petiole (origin) to tip, upper face +Z. UV: u along, v across."""
    rnd = random.Random(seed)
    verts, uvs, faces = [], [], []
    pet = 0.008
    for i in range(nu + 1):
        s = i / nu
        x = pet + s * length
        wdt = width * 0.5 * (math.sin(math.pi * min(1.0, s ** 0.75)) ** 0.9) * (1 - 0.15 * s)
        if s == 1.0:
            wdt = 0.0002
        for j in range(nv + 1):
            q = j / nv * 2 - 1
            y = q * wdt
            z = cup * (q * q) * math.sin(math.pi * min(1, s * 1.1)) - curl * s * s + 0.0016 * (1 - abs(q)) ** 3 * -1 + rnd.uniform(-0.0002, 0.0002)
            z += 0.0008 * math.sin(q * 9 + s * 7)
            verts.append((x, y, z))
            uvs.append((s, (q + 1) / 2))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            b = a + nv + 1
            faces.append((a, b, b + 1, a + 1))
    ob = L.mesh_obj(name, verts, faces, uvs, parent)
    return ob


def leaf_mat():
    if "leaf" in _mcache:
        return _mcache["leaf"]
    Wt, Ht = L.res(512), L.res(256)
    u, v = T.grid(Wt, Ht)
    q = (v - 0.5) * 2
    mid = T.smoothstep(0.035, 0.0, np.abs(q))
    # lateral veins: curves leaving the midrib toward the tip
    phase = u * 9 - np.abs(q) * 2.2
    lat = T.smoothstep(0.06, 0.0, np.abs(((phase + 0.5) % 1) - 0.5) * (0.4 + np.abs(q))) * (np.abs(q) < 0.9) * (u > 0.06)
    n = T.fbm(u, v, 8, 6, 4, seed=801)
    colr = T.ramp(np.clip(0.5 + 0.35 * n, 0, 1), [(0, "#174210"), (0.5, "#255e14"), (1, "#35741c")])
    colr = T.lerp(colr, T.srgb("#5a8e30"), np.maximum(mid, lat * 0.6) * 0.6)
    edge = T.smoothstep(0.85, 1.0, np.abs(q))
    colr = T.lerp(colr, T.srgb("#2a5414"), edge * 0.3)
    hgt = -(mid * 0.00008 + lat * 0.00005) + n * 0.00001
    # blister bumps between veins (basil is quilted)
    hgt += (1 - np.maximum(mid, lat)) * T.fbm(u, v, 16, 10, 2, seed=802) * 0.00003
    nrm = T.height_to_normal(hgt, 0.05 / Wt, 0.03 / Ht, wrap_u=False)
    m = L.pbr("FOOD_basil_leaf", base=colr, rough=np.clip(0.38 - 0.1 * mid + 0.05 * n, 0.1, 1), normal=nrm, double_sided=True, sheen=0.2, sheen_tint=(0.8, 1.0, 0.7),
              extras=dict(sss=list(T.srgb("#7ac040")), sss_strength=1.0, translucent=1))
    _mcache["leaf"] = m
    return m


def build_basil():
    root = L.empty("prop_basil", W(BASIL_X, SILL["y"], SILL["z"]))
    # terracotta pot
    Hp, Rt, Rb = 0.105, 0.062, 0.046
    rim_h = 0.024
    outer = L.fillet([(0.0, 0.0), (Rb - 0.004, 0.0), (Rb, 0.003), (Rt - 0.006, Hp - rim_h - 0.002), (Rt + 0.001, Hp - rim_h), (Rt + 0.002, Hp - 0.002), (Rt, Hp)], [0, 0.002, 0.002, 0.002, 0.0015, 0.0015, 0], 4)
    inner = L.fillet([(Rt - 0.007, Hp), (Rt - 0.008, Hp - 0.02), (Rb - 0.006, 0.008), (0.0, 0.008)], [0, 0.003, 0.003, 0], 4)
    prof = L.resample(outer + inner, 0.0025)
    pot, meta = L.lathe("basil_pot", prof, seg=80, parent=root)
    lens = [0.0]
    for a, b in zip(prof, prof[1:]):
        lens.append(lens[-1] + math.dist(a, b))
    Wt, Ht = L.res(1024), L.res(512)
    u, v = T.grid(Wt, Ht)
    zz = np.interp(v * lens[-1], lens, [p[1] for p in prof])
    n = T.fbm(u, v, 16, 10, 5, seed=901)
    eff = T.smoothstep(0.35, 0.8, T.fbm(u, v, 6, 5, 5, seed=902) + 0.25 * (zz > Hp - rim_h - 0.003))  # white mineral bloom
    colr = T.ramp(np.clip(0.5 + 0.35 * n, 0, 1), [(0, "#8a3e1e"), (0.5, "#b0562e"), (1, "#c8704a")])
    colr = T.lerp(colr, T.srgb("#cdb9a0"), eff * 0.3)
    wet = T.smoothstep(0.03, 0.0, zz) * (v < 0.5)
    colr = T.lerp(colr, colr * 0.6, wet)
    pores = T.worley(u, v, 2 * math.pi * Rt / 0.0012, lens[-1] / 0.0012, seed=903)[0]
    hgt = n * 0.00006 - T.smoothstep(0.2, 0.0, pores) * 0.00004
    pm = L.pbr("MAT_terracotta", base=colr, rough=np.clip(0.85 - 0.1 * eff, 0.4, 1), normal=T.height_to_normal(hgt, 2 * math.pi * Rt / Wt, lens[-1] / Ht))
    L.set_mat(pot, pm)
    # soil
    sr = Rt - 0.0072
    sz = Hp - 0.012
    soil, _ = L.lathe("basil_soil", [(0.0, sz + 0.003), (sr * 0.6, sz + 0.002), (sr, sz + 0.004), (sr - 0.0004, sz - 0.004)], seg=48, parent=root,
                      radial_fn=lambda th, t, r, z: (0, 0.0012 * math.sin(th * 5 + r * 300) * (r / sr)))
    us, vs = T.grid(L.res(256), L.res(256))
    sn = T.fbm(us, vs, 24, 24, 5, seed=911)
    bits = T.worley(us, vs, 40, 40, seed=912)
    scol = T.ramp(np.clip(0.5 + 0.4 * sn, 0, 1), [(0, "#1a110a"), (1, "#3a2818")])
    scol = T.lerp(scol, T.srgb("#d8d4c8"), T.smoothstep(0.18, 0.1, bits[0]) * (bits[2] > 0.9))
    L.set_mat(soil, L.pbr("MAT_soil", base=scol, rough=0.95, normal=T.height_to_normal(sn * 0.0005 - T.smoothstep(0.3, 0.0, bits[0]) * 0.0003, 0.12 / L.res(256), 0.12 / L.res(256))))
    # stems and leaves
    lm = leaf_mat()
    stem_m = L.pbr("FOOD_basil_stem", base=T.srgb("#5c7a2a"), rough=0.5, extras=dict(sss=list(T.srgb("#8ac040")), sss_strength=0.8))
    rnd = random.Random(21)
    leaves, stems = [], []
    pluck = []
    nst = 10
    for s in range(nst):
        a0 = s / nst * 2 * math.pi + rnd.uniform(-0.3, 0.3)
        r0 = 0.012 + 0.02 * rnd.random()
        base = Vector((r0 * math.cos(a0), r0 * math.sin(a0), sz + 0.002))
        hgt = rnd.uniform(0.06, 0.11)
        lean = Vector((math.cos(a0), math.sin(a0), 0)) * rnd.uniform(0.25, 0.55)
        path = []
        for k in range(16):
            t = k / 15
            p = base + Vector((0, 0, hgt * t)) + lean * hgt * t * t
            path.append(tuple(p))
        st, _ = L.sweep(f"stem{s}", path, lambda t: 0.0024 * (1 - 0.55 * t), seg=8)
        stems.append(st)
        nodes = 5
        rot0 = rnd.random() * math.pi
        for k in range(nodes):
            t = 0.22 + 0.78 * k / (nodes - 1)
            p = base + Vector((0, 0, hgt * t)) + lean * hgt * t * t
            size = 1.35 - 0.5 * t + rnd.uniform(-0.08, 0.08)
            for side in (0, 1):
                ang = rot0 + k * math.pi / 2 + side * math.pi
                lf = leaf_geo("leaf", None, length=0.046 * size, width=0.028 * size, cup=0.006 * size, curl=0.005 * size, seed=rnd.randint(0, 9999))
                droop = rnd.uniform(0.15, 0.55) - 0.2 * t
                lf.rotation_euler = Euler((rnd.uniform(-0.2, 0.2), droop, ang), "XYZ")
                lf.location = p
                facing = math.cos(ang - math.radians(-70))  # herb rat comes from world +x side / front
                name = "leaf"
                if len(pluck) < 8 and 0.4 < t < 0.95 and facing > 0.55 and s % 2 == 0:
                    name = f"basil_pluck_{len(pluck)}"
                    lf.name = name
                    pluck.append(lf)
                else:
                    leaves.append(lf)
                L.set_mat(lf, lm)
        # crown: small top leaves
        top = Vector(path[-1])
        for c in range(4):
            lf = leaf_geo("leaf", None, length=0.018, width=0.012, cup=0.004, curl=0.003, seed=rnd.randint(0, 9999))
            lf.rotation_euler = Euler((0, -0.9 + 0.2 * rnd.random(), c * math.pi / 2 + rnd.random()), "XYZ")
            lf.location = top
            L.set_mat(lf, lm)
            leaves.append(lf)
    for o in leaves + stems:
        L.bake_transform(o)
    lj = L.join(leaves, "basil_leaves")
    lj.parent = root
    sj = L.join(stems, "basil_stems")
    sj.parent = root
    L.set_mat(sj, stem_m)
    for p in pluck:
        p.parent = root
    L.empty("socket_basil_herb", (0.09, 0.05, 0.0), root)
    return root


def build_basil_leaf():
    root = L.empty("dyn_basil_leaf", (0, 0, 0))
    lf = leaf_geo("basil_leaf", root, seed=77)
    L.set_mat(lf, leaf_mat())
    lf.data.transform(Matrix.Translation((-0.0, 0, 0)))
    root["grip"] = "petiole end at origin, leaf along glTF +X, upper face +Y"
    return root


# ======================================================================== MATCHBOX (stand_reader)
def build_matchbox():
    root = L.empty("stand_reader", W(MATCHBOX["x"], COUNTER_Y, MATCHBOX["z"]))
    root.rotation_euler = (0, 0, math.radians(MATCHBOX["rot"]))
    bx, by, bz = 0.112, 0.062, 0.034  # length (x), width (y), height
    t = 0.0012
    # sleeve: four walls as one bevelled tube (open ends)
    prof = L.fillet([(-bx / 2, 0)], 0)
    verts, faces = [], []
    rect = [(-by / 2, 0), (by / 2, 0), (by / 2, bz), (-by / 2, bz)]
    ring_o = L.fillet(rect + [rect[0], rect[1]], 0.0015, 3)[1:-1]
    ring_o = ring_o[:]
    def inset(pts, d):
        out = []
        for y, z in pts:
            out.append((y - math.copysign(d, y), z + (d if z < bz / 2 else -d)))
        return out
    ring_i = inset(ring_o, t)
    rings = []
    for xs in (-bx / 2, bx / 2):
        rings.append([(xs, y, z) for y, z in ring_o])
    sleeve, _ = L.loft("matchbox_sleeve", rings, root)
    rings_i = [[(xs, y, z) for y, z in reversed(ring_i)] for xs in (-bx / 2, bx / 2)]
    sleeve_i, _ = L.loft("matchbox_sleeve_in", rings_i, root)
    # end rims
    rims = []
    for xs in (-bx / 2, bx / 2):
        vs = [(xs, y, z) for y, z in ring_o] + [(xs, y, z) for y, z in ring_i]
        m = len(ring_o)
        fs = []
        for k in range(m):
            a, b = k, (k + 1) % m
            fs.append((a, b, m + b, m + a) if xs > 0 else (a, m + a, m + b, b))
        rims.append(L.mesh_obj("rim", vs, fs, [(0, 0)] * len(vs), root))
    sl = L.join([sleeve, sleeve_i] + rims, "matchbox_sleeve")
    sl.data.uv_layers.remove(sl.data.uv_layers[0])
    L.box_uv(sl, 1.0)
    # UV remap: top face -> label region (x,y over box), sides -> striker
    me = sl.data
    uvl = me.uv_layers[0]
    for p in me.polygons:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if p.normal.z > 0.6:
                uvl.data[li].uv = ((co.x + bx / 2) / bx * 0.5, (co.y + by / 2) / by * 0.5 + 0.5)
            elif p.normal.z < -0.6:
                uvl.data[li].uv = ((co.x + bx / 2) / bx * 0.5 + 0.5, (co.y + by / 2) / by * 0.5 + 0.5)
            elif abs(p.normal.y) > 0.6:
                uvl.data[li].uv = ((co.x + bx / 2) / bx * 0.5 + (0.5 if p.normal.y > 0 else 0.0), co.z / bz * 0.25 + 0.25)
            else:
                uvl.data[li].uv = ((co.y + by / 2) / by * 0.25, co.z / bz * 0.25)
    L.set_mat(sl, matchbox_mat(bx, by, bz))
    # drawer pulled out 18 mm toward +x
    dx = 0.018
    dr = L.box("matchbox_drawer_base", bx - 0.004, by - 2 * t - 0.0006, 0.0012, bevel=0.0003, segs=1, loc=(dx, 0, t + 0.0009), parent=root)
    walls = [dr]
    for sy in (1, -1):
        walls.append(L.box("dw", bx - 0.004, 0.0011, bz - 2 * t - 0.002, bevel=0.0003, segs=1, loc=(dx, sy * (by / 2 - t - 0.0009), (bz - 2 * t) / 2 + t), parent=root))
    for sx in (1, -1):
        walls.append(L.box("dw", 0.0011, by - 2 * t - 0.0006, bz - 2 * t - 0.002, bevel=0.0003, segs=1, loc=(dx + sx * (bx / 2 - 0.0025), 0, (bz - 2 * t) / 2 + t), parent=root))
    for w_ in walls:
        L.bake_transform(w_)
    drw = L.join(walls, "matchbox_drawer")
    L.set_mat(drw, L.pbr("PAPER_matchbox_drawer", base=T.srgb("#d8c8a8"), rough=0.85))
    # matches visible in the pulled-out part
    rnd = random.Random(3)
    sticks = []
    for k in range(26):
        y = -by / 2 + 0.006 + (k % 13) * 0.0039 + rnd.uniform(-0.0005, 0.0005)
        z = t + 0.003 + (k // 13) * 0.0028
        st = L.box("stick", 0.095, 0.0022, 0.0022, bevel=0.0003, segs=1, loc=(dx - 0.002 + rnd.uniform(-0.002, 0.002), y, z))
        st.rotation_euler = (rnd.uniform(-0.6, 0.6), 0, rnd.uniform(-0.02, 0.02))
        L.bake_transform(st)
        sticks.append(st)
    heads = []
    for k, st in enumerate(sticks):
        c = sum((v.co for v in st.data.vertices), Vector()) / len(st.data.vertices)
        hd, _ = L.lathe("head", [(0.0, -0.0036), (0.0018, -0.0028), (0.0021, 0.0), (0.0016, 0.0028), (0.0, 0.0035)], seg=10)
        hd.rotation_euler = (0, math.pi / 2, 0)
        hd.location = (c.x + 0.0475 * (1 if k % 2 == 0 else -1) * 1.0, c.y, c.z) if False else (c.x + 0.0475, c.y, c.z)
        L.bake_transform(hd)
        heads.append(hd)
    stj = L.join(sticks, "matchbox_sticks")
    stj.parent = root
    L.set_mat(stj, L.pbr("WOOD_match", base=T.srgb("#e0c898"), rough=0.8))
    hdj = L.join(heads, "matchbox_heads")
    hdj.parent = root
    L.set_mat(hdj, L.pbr("MAT_match_head", base=T.srgb("#8a1410"), rough=0.6))
    L.empty("socket_stand_top", (0, 0, bz), root)
    return root


def matchbox_mat(bx, by, bz):
    S = L.res(1024)
    u, v = T.grid(S, S)
    colr = np.zeros(u.shape + (3,), np.float32)
    # quadrants: top label (0-0.5, 0.5-1), bottom (0.5-1, 0.5-1), sides y (0-1, 0.25-0.5), ends (0-0.25, 0-0.25)
    paper = T.fbm(u, v, 60, 60, 3, seed=1001)
    colr[:] = T.srgb("#e8dcc0")
    top = (u < 0.5) & (v >= 0.5)
    lu, lv = u / 0.5, (v - 0.5) / 0.5
    label = load_png("matchbox_label.png")
    if label is not None:
        lab = resize_nn(label, S // 2, S // 2)
        sub = colr[S // 2:, : S // 2]
        a = lab[..., 3:4]
        colr[S // 2:, : S // 2] = sub * (1 - a) + T.srgb_arr(lab[..., :3]) * a if hasattr(T, "srgb_arr") else sub * (1 - a) + (lab[..., :3] ** 2.2) * a
    else:
        border = (np.minimum(np.minimum(lu, 1 - lu), np.minimum(lv, 1 - lv)) < 0.06)
        colr = np.where((top & border)[..., None], T.srgb("#2a4a7a"), colr)
        colr = np.where((top & ~border & (np.abs(lv - 0.5) < 0.18))[..., None], T.srgb("#c03020"), colr)
    side = (v >= 0.25) & (v < 0.5)
    sv = (v - 0.25) / 0.25
    strike = side & (sv > 0.18) & (sv < 0.82)
    grit = T.worley(u, v, 400, 400, seed=1002)[0]
    stc = T.lerp(T.srgb("#5a3424"), T.srgb("#2a1a14"), T.smoothstep(0.3, 0.0, grit))
    # burn marks on the striker
    burn = T.smoothstep(0.55, 0.9, T.fbm(u, v, 30, 6, 4, seed=1003))
    stc = T.lerp(stc, T.srgb("#141010"), burn * 0.6)
    colr = np.where(strike[..., None], stc, colr)
    colr = np.where((side & ~strike)[..., None], T.srgb("#2a4a7a"), colr)
    colr *= (0.95 + 0.06 * paper)[..., None]
    wear = T.smoothstep(0.6, 0.95, T.fbm(u, v, 20, 20, 4, seed=1004))
    colr = T.lerp(colr, T.srgb("#d8cdb4"), wear * 0.3 * top)
    hgt = paper * 0.000004 + strike * (1 - T.smoothstep(0.0, 0.3, grit)) * 0.00004
    rough = np.where(strike, 0.95, 0.6 - 0.1 * top)
    return L.pbr("PAPER_matchbox", base=colr, rough=rough, normal=T.height_to_normal(hgt, bx / S * 2, bx / S * 2, wrap_u=False))


# ======================================================================== RECIPE CARD
def build_card():
    root = L.empty("dyn_recipe_card", (0, 0, 0))
    cw, ch = 0.127, 0.076
    nu, nv = 24, 14
    verts, uvs, faces = [], [], []
    for i in range(nu + 1):
        for j in range(nv + 1):
            s, t = i / nu, j / nv
            x = (s - 0.5) * cw
            y = t * ch
            z = 0.006 * (2 * s - 1) ** 2 - 0.0015 * math.sin(math.pi * t) + 0.002 * max(0, t - 0.8) * (s - 0.5)
            verts.append((x, z, y))
            uvs.append((s, t))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            b = a + nv + 1
            faces.append((a, b, b + 1, a + 1))
    ob = L.mesh_obj("recipe_card", verts, faces, uvs, root)
    L.solidify(ob, 0.0003, 0)
    S = L.res(1024)
    Hs = int(S * ch / cw)
    u, v = T.grid(S, Hs)
    paper = T.fbm(u, v, 40, 24, 4, seed=1101)
    colr = T.lerp(T.srgb("#f1e8d2"), T.srgb("#e4d6b4"), np.clip(0.5 + 0.5 * paper, 0, 1))
    # ruled lines
    yy = v * ch
    lines = (np.abs(((yy - 0.004) % 0.0064) - 0.0032) > 0.0031) & (yy < ch - 0.014)
    colr = np.where(lines[..., None], T.lerp(colr, T.srgb("#7a9ac8"), 0.55), colr)
    head = np.abs(yy - (ch - 0.0135)) < 0.0004
    colr = np.where(head[..., None], T.srgb("#c84a4a"), colr)
    ink = load_png("recipe_card.png")
    if ink is not None:
        a = resize_nn(ink, Hs, S)[..., 3]
        colr = T.lerp(colr, T.srgb("#24305a"), a * 0.92)
    stain = T.smoothstep(0.08, 0.0, np.abs(np.sqrt((u - 0.82) ** 2 + ((v - 0.25) * 0.6) ** 2) - 0.09) + 0.02 * paper)
    colr = T.lerp(colr, T.srgb("#b8883a"), stain * 0.35)
    corner = T.smoothstep(0.85, 1.0, np.maximum(u, 1 - v)) * T.smoothstep(0.6, 1.0, T.fbm(u, v, 10, 6, 3, seed=1102) + 0.5)
    colr = T.lerp(colr, colr * 0.85, corner)
    m = L.pbr("PAPER_recipe_card", base=colr, rough=0.85, normal=T.height_to_normal(paper * 0.000004, cw / S, ch / Hs, wrap_u=False), double_sided=True)
    L.set_mat(ob, m)
    root["grip"] = "bottom edge centre at origin; card stands up along +Y, faces +Z (text toward +Z)"
    L.empty("socket_hand_L", W(-0.045, 0.01, 0), root)
    L.empty("socket_hand_R", W(0.045, 0.01, 0), root)
    return root


# ======================================================================== LETTERBOARD
def build_letterboard():
    root = L.empty("prop_letterboard", W(LETTERBOARD["x"], LETTERBOARD["y"], LETTERBOARD["z"]))
    prm = PL.params("prop_letterboard") if "prop_letterboard" in PL.PROPS else {}
    fw, fh, fd = prm.get("width", 0.22), prm.get("height", 0.17), 0.018  # env socket_letterboard w 0.22 h 0.17
    lean = math.radians(prm.get("lean_deg", LETTERBOARD["lean"]))
    g = L.empty("letterboard_tilt", (0, 0, fd / 2 * math.sin(lean) + 0.0003), root)  # front-bottom edge kisses the counter
    g.rotation_euler = (-lean, 0, 0)  # top leans back against the backsplash (+Blender y = -world z)
    border = 0.016
    parts = []
    for (sx, sy, cx, cz) in ((fw, border, 0, fh - border / 2), (fw, border, 0, border / 2), (border, fh - 2 * border, -fw / 2 + border / 2, fh / 2), (border, fh - 2 * border, fw / 2 - border / 2, fh / 2)):
        p = L.box("frame", sx, fd, sy, bevel=0.002, segs=3, loc=(cx, 0, cz))
        parts.append(p)
    for p in parts:
        L.bake_transform(p)
    fr = L.join(parts, "letterboard_frame")
    fr.parent = g
    L.set_mat(fr, wood_mat("WOOD_letterboard_oak", L.res(512), L.res(512), 0.32, 0.32, ("#c9a06a", "#a88050"), 1201, ring=0.0011, rough=(0.45, 0.6), along="u"))
    iw, ih = fw - 2 * border, fh - 2 * border
    felt = L.box("letterboard_felt", iw + 0.001, 0.004, ih + 0.001, bevel=0.0, segs=1, loc=(0, 0.002, fh / 2), parent=g)
    L.bake_transform(felt)
    me = felt.data
    uvl = me.uv_layers[0]
    for p in me.polygons:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = ((co.x + iw / 2) / iw, (co.z - border) / ih)
    S = L.res(1024)
    Hs = int(S * ih / iw)
    u, v = T.grid(S, Hs)
    yy = v * ih
    pitch = 0.0062
    gr = np.abs(((yy % pitch) / pitch) - 0.5) * 2  # 0 at groove centre
    groove = T.smoothstep(0.25, 0.0, gr - 0.0)
    fib = T.fbm(u, v, 300, 200, 3, seed=1211)
    colr = T.lerp(T.srgb("#1a1a1c"), T.srgb("#0a0a0b"), groove) * (1 + 0.15 * fib)[..., None]
    hgt = -groove * 0.0006 + fib * 0.00002
    fm = L.pbr("FABRIC_letterboard_felt", base=colr, rough=0.95, sheen=1.0, sheen_rough=0.6, sheen_tint=(0.35, 0.35, 0.38), normal=T.height_to_normal(hgt, iw / S, ih / Hs, wrap_u=False))
    L.set_mat(felt, fm)
    # text socket plane, 1 mm in front of the felt (Blender -y is toward the room)
    pl = L.mesh_obj("socket_letterboard_text", [(-iw / 2, 0, -ih / 2), (iw / 2, 0, -ih / 2), (iw / 2, 0, ih / 2), (-iw / 2, 0, ih / 2)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], g)
    pl.location = (0, -0.0012, fh / 2)
    L.set_mat(pl, L.pbr("HELPER_letterboard_text", base=(1, 1, 1), alpha=0.0))
    pl["width"] = iw
    pl["height"] = ih
    pl["groove_pitch"] = pitch
    pl["rows"] = int(ih / pitch)
    root["note"] = "socket_letterboard_text: local XY plane of the felt (x right, y up), +Z toward the room; letters sit in grooves every groove_pitch metres from the bottom"
    return root


BUILDERS = {
    "jars": build_jars,
    "basil": build_basil,
    "basil_leaf": build_basil_leaf,
    "matchbox": build_matchbox,
    "card": build_card,
    "letterboard": build_letterboard,
}
