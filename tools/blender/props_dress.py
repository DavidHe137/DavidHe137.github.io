"""Lived-in dressing (SPEC §1 ref 11): kettle, oil, salt, pepper mill, garlic, onions, crock, towel,
bread, wine, cookbooks, shelf dressing, fridge magnets/photos, pothos, crumbs & flour dust."""
import math
import random
import numpy as np
import bpy
from mathutils import Vector, Matrix, Euler
import props_lib as L
import props_tex as T
from props_lib import W
from props_hero import COUNTER_Y, GRATE_Y, BOARD, _mcache, wood_mat
from props_misc import load_png, resize_nn, glass_mat

# ------------------------------------------------------------------ layout (SPEC §3 rev. 3d76637 + environment)
KETTLE_XZ = (1.62, -0.47)            # back-right burner
OVEN_HANDLE = dict(y=0.71, z=0.07, x0=1.105, x1=1.745, r=0.011)
SHELF_Y, SHELF_Z0, SHELF_Z1 = 1.72, -0.66, -0.40
SHELVES = [  # (x0, x1, y top surface, z front)
    (0.21, 1.0, SHELF_Y, SHELF_Z1),
    (1.86, 2.00, SHELF_Y, SHELF_Z1),
]
FRIDGE = dict(x0=2.05, x1=2.95, z=0.08, y0=0.9, y1=1.78)
SPOTS = dict(
    oil=(0.075, -0.575), crock=(0.17, -0.565), wine=(-0.06, -0.585), salt=(1.93, -0.24), pepper=(1.885, -0.34),
    garlic=(-0.10, -0.22), onions=(-0.86, -0.13), bread=(-1.25, -0.26), books=(1.905, -0.52), mug=(0.13, -0.33),
    candle=(0.33, -0.585), hooks=(-2.3, -0.655),
)


def glaze(name, color, rough=0.25, speck=0.4, pool=None, seed=0, size=256, extra=None):
    key = ("glaze", name)
    if key in _mcache:
        return _mcache[key]
    u, v = T.grid(L.res(size), L.res(size))
    n = T.fbm(u, v, 6, 6, 4, seed=seed)
    sp = T.worley(u, v, 70, 70, seed=seed + 1)
    dots = T.smoothstep(0.12, 0.04, sp[0]) * (sp[2] > 0.7)
    c = T.srgb(color)
    col = c * (0.92 + 0.12 * n)[..., None]
    col = T.lerp(col, col * 0.35, dots * speck)
    if pool is not None:
        col = T.lerp(col, T.srgb(pool), T.smoothstep(0.2, 0.8, n) * 0.35)
    h = n * 0.00002 + dots * 0.000006
    m = L.pbr(name, base=col, rough=np.clip(rough + 0.05 * n, 0.05, 1), normal=T.height_to_normal(h, 0.2 / u.shape[1], 0.2 / u.shape[0]), coat=0.7, coat_rough=0.08, **(extra or {}))
    _mcache[key] = m
    return m


def simple(name, color, rough=0.5, metal=0.0, **kw):
    key = ("simple", name)
    if key not in _mcache:
        _mcache[key] = L.pbr(name, base=T.srgb(color), rough=rough, metal=metal, **kw)
    return _mcache[key]


def lathe_m(name, prof, mat, parent, loc=(0, 0, 0), seg=64, step=None, fn=None, rot=None):
    if step:
        prof = L.resample(prof, step)
    ob, meta = L.lathe(name, prof, seg=seg, parent=parent, radial_fn=fn)
    ob.location = loc
    if rot:
        ob.rotation_euler = rot
    if mat is not None:
        L.set_mat(ob, mat)
    return ob, meta


# ================================================================== KETTLE
def build_kettle():
    root = L.empty("prop_kettle", W(KETTLE_XZ[0], GRATE_Y, KETTLE_XZ[1]))
    root.rotation_euler = (0, 0, math.radians(-35))
    outer = L.fillet([(0.0, 0.001), (0.085, 0.0), (0.103, 0.012), (0.104, 0.03), (0.092, 0.1), (0.066, 0.145), (0.050, 0.158), (0.050, 0.162)], [0, 0.01, 0.012, 0.03, 0.04, 0.02, 0.003, 0], 8)
    inner = [(0.047, 0.162), (0.047, 0.150), (0.0, 0.150)]
    prof = L.resample(outer + inner, 0.003)
    lens = [0.0]
    for a, b in zip(prof, prof[1:]):
        lens.append(lens[-1] + math.dist(a, b))
    body, _ = L.lathe("kettle_body", prof, seg=96, parent=root)
    # enamel texture: orange with a darker "flame" gradient toward the base, chips on the base rim, slight orange-peel
    Wt, Ht = L.res(1024), L.res(512)
    u, v = T.grid(Wt, Ht)
    zz = np.interp(v * lens[-1], lens, [p[1] for p in prof])
    n = T.fbm(u, v, 10, 6, 4, seed=1301)
    col = T.ramp(np.clip(zz / 0.16 + 0.03 * n, 0, 1), [(0, "#8a2406"), (0.18, "#c2420c"), (0.45, "#e2621a"), (1, "#ee7a28")])
    chips = T.worley(u, v, 50, 20, seed=1302)
    chip = (T.smoothstep(0.22, 0.12, chips[0]) * (chips[2] > 0.82) * (T.smoothstep(0.015, 0.0, zz) + T.smoothstep(0.155, 0.162, zz)))
    col = T.lerp(col, T.srgb("#141210"), np.clip(chip, 0, 1))
    soot = T.smoothstep(0.02, 0.0, zz) * np.clip(0.5 + 0.6 * T.fbm(u, v, 20, 6, 4, seed=1303), 0, 1)
    col = T.lerp(col, T.srgb("#2a1408"), soot * 0.6)
    peel = T.fbm(u, v, 300, 90, 2, seed=1304)
    h = peel * 0.000004 - chip * 0.00008
    rough = np.clip(0.12 + 0.05 * n + 0.4 * chip + 0.3 * soot, 0.05, 1)
    m = L.pbr("ENAMEL_kettle", base=col, rough=rough, metal=np.clip(chip * 0.8, 0, 1), normal=T.height_to_normal(h, 0.6 / Wt, lens[-1] / Ht), coat=0.9, coat_rough=0.06)
    L.set_mat(body, m)
    # lid with knob
    lid, _ = lathe_m("kettle_lid", L.fillet([(0.0, 0.178), (0.03, 0.172), (0.052, 0.162), (0.053, 0.159), (0.046, 0.158), (0.046, 0.150)], [0, 0.02, 0.004, 0.001, 0, 0], 6), m, root, step=0.002)
    knob_m = simple("PLASTIC_kettle_knob", "#111111", 0.35, coat=0.3)
    lathe_m("kettle_knob", L.fillet([(0.0, 0.198), (0.011, 0.196), (0.013, 0.188), (0.007, 0.182), (0.008, 0.176), (0.0, 0.176)], [0, 0.004, 0.003, 0.002, 0, 0], 4), knob_m, root, step=0.0015)
    # spout: tapered tube from the lower body angled up and out (+x local)
    sp = []
    for k in range(21):
        t = k / 20
        x = 0.085 + 0.075 * t
        z = 0.04 + 0.1 * t + 0.03 * t * t
        sp.append((x - 0.015 * t * t, 0, z))
    spout, _ = L.sweep("kettle_spout", sp, lambda t: 0.017 * (1 - t) + 0.0085 * t, seg=24, parent=root, cap=False)
    L.solidify(spout, 0.0015, -1)
    L.set_mat(spout, m)
    # whistle cap on the spout tip (black)
    tip = Vector(sp[-1])
    wc, _ = L.lathe("kettle_whistle", L.fillet([(0.0, 0.012), (0.011, 0.011), (0.012, 0.0), (0.0105, -0.004)], [0, 0.003, 0.002, 0], 4), seg=24, parent=root)
    d = (Vector(sp[-1]) - Vector(sp[-3])).normalized()
    wc.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    wc.location = tip
    L.set_mat(wc, knob_m)
    # handle: arched black handle over the top, chrome posts
    hp = []
    for k in range(31):
        t = k / 30
        a = math.pi * t
        hp.append((-0.06 * math.cos(a), 0, 0.168 + 0.085 * math.sin(a)))
    hd, _ = L.sweep("kettle_handle", hp, lambda t: (0.0075, 0.011), seg=20, parent=root)
    L.set_mat(hd, knob_m)
    chrome = simple("MET_kettle_chrome", "#d8d8d8", 0.12, 1.0)
    for sx in (-1, 1):
        post, _ = L.sweep("kettle_post", [(sx * 0.06, 0, 0.152), (sx * 0.06, 0, 0.172)], 0.006, seg=16, parent=root)
        L.set_mat(post, chrome)
    for o in list(root.children):
        if o.name.startswith(("kettle_post",)):
            pass
    s = L.empty("socket_kettle_spout", tip + d * 0.012, root)
    return root


# ================================================================== OLIVE OIL, SALT, PEPPER
def build_oil():
    root = L.empty("prop_oil", W(SPOTS["oil"][0], COUNTER_Y, SPOTS["oil"][1]))
    R, Hh = 0.032, 0.245
    outer = L.fillet([(0.0, 0.0), (R - 0.004, 0.0), (R, 0.004), (R, 0.17), (0.013, 0.215), (0.0125, Hh - 0.004), (0.0145, Hh - 0.002), (0.0145, Hh), (0.010, Hh)], [0, 0.003, 0, 0.03, 0.02, 0, 0.001, 0, 0], 8)
    inner = [(0.0085, Hh), (0.0085, 0.215), (R - 0.003, 0.17), (R - 0.003, 0.007), (0.0, 0.006)]
    gm = L.pbr("GLASS_oil_bottle", base=(0.55, 0.7, 0.4), rough=0.05, transmission=1.0, ior=1.5,
               extras=dict(thickness=0.004, attenuation_color=[0.45, 0.62, 0.25], attenuation_distance=0.03))
    body, _ = lathe_m("oil_glass", outer + inner, gm, root, step=0.003, seg=64)
    # oil (opaque, glossy, golden-green) filling to 0.15
    oilm = L.pbr("LIQUID_olive_oil", base=T.srgb("#6a6a10"), rough=0.05, coat=1.0, coat_rough=0.02, extras=dict(sss=list(T.srgb("#c8b020")), sss_strength=0.8))
    lathe_m("oil_liquid", [(0.0, 0.0065), (R - 0.0035, 0.0072), (R - 0.0035, 0.15), (R - 0.0045, 0.1515), (0.0, 0.152)], oilm, root, step=0.004, seg=48)
    # pour spout (steel) + cork collar
    steel = simple("MET_spout", "#c0c0c0", 0.2, 1.0)
    lathe_m("oil_collar", L.fillet([(0.0, Hh + 0.012), (0.0115, Hh + 0.012), (0.0115, Hh - 0.012), (0.0, Hh - 0.012)], [0, 0.002, 0.001, 0], 3), simple("RUBBER_spout", "#2a2a2a", 0.7), root, step=0.002, seg=32)
    sp = [(0, 0, Hh + 0.012), (0, 0, Hh + 0.03), (0.004, 0, Hh + 0.045), (0.02, 0, Hh + 0.058)]
    tube, _ = L.sweep("oil_spout", L.resample(sp, 0.003), lambda t: 0.0045 - 0.0015 * t, seg=16, parent=root)
    L.set_mat(tube, steel)
    # label
    lab = load_png("oil_label.png")
    if lab is not None:
        add_wrap_label(root, "oil_label", lab, R + 0.0004, 0.045, 0.14, 0.9, "PAPER_oil_label")
    return root


def add_wrap_label(parent, name, img_arr, R, z0, z1, span, mname, centre=-math.pi / 2, curl=0.0):
    col = img_arr[..., :3] ** 2.2
    u, v = T.grid(img_arr.shape[1], img_arr.shape[0])
    col = col * (0.93 + 0.08 * T.fbm(u, v, 20, 20, 4, seed=hash(name) % 1000))[..., None]
    seg = 32
    verts, uvs, faces = [], [], []
    for j in range(seg + 1):
        a = centre - span / 2 + span * j / seg
        for zz, vv in ((z0, 0.0), (z1, 1.0)):
            verts.append((R * math.cos(a), R * math.sin(a), zz))
            uvs.append((j / seg, vv))
    for j in range(seg):
        faces.append((2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1))
    ob = L.mesh_obj(name, verts, faces, uvs, parent)
    L.set_mat(ob, L.pbr(mname, base=col, rough=0.75))
    return ob


def build_salt():
    root = L.empty("prop_salt", W(SPOTS["salt"][0], COUNTER_Y, SPOTS["salt"][1]))
    cm = glaze("CERAMIC_salt_white", "#ece6da", 0.3, speck=0.5, seed=1401)
    lathe_m("salt_bowl", L.fillet([(0.0, 0.0), (0.024, 0.0), (0.03, 0.006), (0.04, 0.036), (0.0415, 0.04), (0.0395, 0.041), (0.035, 0.012), (0.03, 0.0065), (0.0, 0.0065)], [0, 0.003, 0.004, 0.003, 0.001, 0.001, 0.004, 0.002, 0], 5), cm, root, step=0.002)
    # coarse salt: mound + crystals
    sm = L.pbr("FOOD_salt", base=T.srgb("#f4f2ee"), rough=0.3, transmission=0.0, spec=0.7, extras=dict(sss=[1, 1, 1], sss_strength=0.5))
    lathe_m("salt_mound", [(0.0, 0.026), (0.02, 0.023), (0.033, 0.02), (0.035, 0.012), (0.0, 0.012)], sm, root, step=0.002, fn=lambda th, t, r, z: (0, 0.0015 * math.sin(th * 5 + r * 200)))
    rnd = random.Random(14)
    cr = []
    for k in range(90):
        a = rnd.random() * 6.28
        r = 0.031 * math.sqrt(rnd.random())
        z = 0.026 - 0.006 * (r / 0.033) ** 2 + 0.0005
        c = L.box("xtal", rnd.uniform(0.0015, 0.003), rnd.uniform(0.0015, 0.003), rnd.uniform(0.001, 0.002), bevel=0.0002, segs=1, loc=(r * math.cos(a), r * math.sin(a), z))
        c.rotation_euler = (rnd.random() * 6, rnd.random() * 6, rnd.random() * 6)
        L.bake_transform(c)
        cr.append(c)
    x = L.join(cr, "salt_crystals")
    x.parent = root
    L.set_mat(x, sm)
    # little olive-wood spoon resting in the salt
    sp_m = wood_mat("WOOD_salt_spoon", L.res(128), L.res(256), 0.02, 0.08, ("#c89a64", "#8a6038"), 1411, ring=0.001, rough=(0.4, 0.55), along="u")
    path = [(0.0, 0.0, 0.0), (0.06, 0.0, 0.018)]
    sh, _ = L.sweep("salt_spoon", L.resample(path, 0.004), lambda t: (0.0028 - 0.0008 * t, 0.0016), seg=10, parent=root)
    sh.location = (-0.005, 0.004, 0.025)
    sh.rotation_euler = (0, 0, math.radians(30))
    L.set_mat(sh, sp_m)
    return root


def build_pepper():
    root = L.empty("prop_pepper", W(SPOTS["pepper"][0], COUNTER_Y, SPOTS["pepper"][1]))
    prof = L.fillet([(0.0, 0.0), (0.024, 0.0), (0.026, 0.004), (0.026, 0.012), (0.019, 0.04), (0.017, 0.085), (0.02, 0.11), (0.028, 0.125), (0.0285, 0.132), (0.027, 0.134), (0.024, 0.136),
                     (0.026, 0.145), (0.024, 0.162), (0.012, 0.174), (0.0, 0.176)], [0, 0.002, 0.002, 0.005, 0.04, 0.03, 0.02, 0.005, 0.001, 0.001, 0.002, 0.008, 0.01, 0.004, 0], 6)
    wm = wood_mat("WOOD_pepper_mill", L.res(512), L.res(512), 0.17, 0.19, ("#5a3420", "#2e1a10"), 1501, ring=0.0016, rough=(0.25, 0.4), along="u", coat=0.4)
    lathe_m("pepper_mill", prof, wm, root, step=0.0025)
    steel = simple("MET_mill_nut", "#bdbdbd", 0.25, 1.0)
    lathe_m("pepper_nut", L.fillet([(0.0, 0.184), (0.0055, 0.183), (0.0065, 0.178), (0.003, 0.176), (0.003, 0.17), (0.0, 0.17)], [0, 0.0015, 0.001, 0, 0, 0], 3), steel, root, step=0.001, seg=6)
    # a few cracked peppercorns at the foot
    pm = simple("FOOD_peppercorn", "#1a1410", 0.6)
    rnd = random.Random(15)
    for k in range(5):
        p, _ = L.lathe("corn", [(0.0, -0.0022), (0.0022, 0.0), (0.0, 0.0022)], seg=10, parent=root, radial_fn=lambda th, t, r, z: (r * 0.15 * math.sin(th * 7 + t * 9), 0))
        p.location = (0.035 + rnd.uniform(0, 0.03), rnd.uniform(-0.02, 0.02), 0.0021)
        L.set_mat(p, pm)
    return root


# ================================================================== GARLIC & ONIONS
def garlic(name, parent, R=0.026, seed=0):
    rnd = random.Random(seed)
    n = 40
    prof = []
    for i in range(n + 1):
        t = i / n
        a = math.pi * t
        r = R * math.sin(a) ** 0.8 * (1 - 0.35 * T.smoothstep(0.55, 1.0, t))
        z = -R * 0.75 * math.cos(a) + R * 0.15
        prof.append((r, z))
    prof[-1] = (0.0015, prof[-1][1] + R * 0.25)
    nc = rnd.choice((8, 9, 10))

    def cloves(th, t, r, z):
        k = abs(math.cos(nc / 2 * th + 0.3))
        return (r * (0.08 * (k ** 0.5 - 0.6)) * math.sin(math.pi * t), 0)
    ob, _ = L.lathe(name, prof, seg=80, parent=parent, radial_fn=cloves)
    u, v = T.grid(L.res(512), L.res(256))
    stri = T.fbm(u, v, 80, 3, 3, seed=1600 + seed)
    pur = T.smoothstep(0.1, 0.7, T.fbm(u, v, 18, 4, 4, seed=1601 + seed) + 0.25) * T.smoothstep(0.2, 0.6, v)
    col = T.lerp(T.srgb("#efe6d8"), T.srgb("#b07a8a"), pur * 0.5) * (0.92 + 0.08 * stri)[..., None]
    col = T.lerp(col, T.srgb("#c0a080"), T.smoothstep(0.15, 0.0, v) * 0.7)
    m = L.pbr(f"FOOD_garlic_skin_{seed}", base=col, rough=0.55, sheen=0.5, sheen_tint=(1, 0.95, 0.9), normal=T.height_to_normal(stri * 0.00003, 0.15 / u.shape[1], 0.06 / u.shape[0]), extras=dict(sss=[0.95, 0.9, 0.85], sss_strength=0.5))
    L.set_mat(ob, m)
    # roots tuft
    roots = []
    for k in range(14):
        a = rnd.random() * 6.28
        r0 = 0.004 * rnd.random()
        path = [(r0 * math.cos(a), r0 * math.sin(a), -R * 0.6 + 0.002), ((r0 + 0.004) * math.cos(a), (r0 + 0.004) * math.sin(a), -R * 0.6 - 0.002 - rnd.random() * 0.002)]
        rt, _ = L.sweep("root", path, 0.0005, seg=4)
        roots.append(rt)
    rj = L.join(roots, name + "_roots")
    rj.parent = parent
    L.set_mat(rj, simple("FOOD_garlic_root", "#8a7050", 0.8))
    return ob


def build_garlic():
    root = L.empty("prop_garlic", W(SPOTS["garlic"][0], COUNTER_Y, SPOTS["garlic"][1]))
    g1 = garlic("garlic_a", root, 0.027, 1)
    g1.location = (0, 0, 0.027 * 0.6)
    g1.rotation_euler = (0.1, 0.05, 0)
    g2 = garlic("garlic_b", root, 0.023, 2)
    g2.location = (0.045, 0.02, 0.016)
    g2.rotation_euler = (1.3, 0.2, 0.8)
    for o in list(root.children):
        if o.name.endswith("_roots"):
            src = g1 if o.name.startswith("garlic_a") else g2
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.location, o.rotation_euler = src.location.copy(), src.rotation_euler.copy()
    # a loose clove
    cl, _ = L.lathe("garlic_clove", [(0.0, -0.011), (0.006, -0.008), (0.0075, 0.0), (0.005, 0.008), (0.0, 0.014)], seg=24, parent=root, radial_fn=lambda th, t, r, z: (r * 0.35 * max(0, math.cos(th)), 0))
    cl.rotation_euler = (math.radians(80), 0, 0.6)
    cl.location = (-0.035, 0.03, 0.006)
    L.set_mat(cl, simple("FOOD_garlic_clove", "#e8dcc4", 0.45, extras=dict(sss=[0.95, 0.9, 0.8], sss_strength=0.5)))
    return root


def onion(name, parent, R=0.036, seed=0, red=False):
    rnd = random.Random(seed)
    n = 40
    prof = []
    for i in range(n + 1):
        t = i / n
        a = math.pi * t
        r = R * math.sin(a) ** 0.75 * (1 - 0.25 * T.smoothstep(0.6, 1.0, t))
        z = -R * 0.8 * math.cos(a)
        if t > 0.85:
            r = max(r, 0.004)
        prof.append((r, z))
    prof.append((0.0035, R * 0.8 + 0.012))
    prof.append((0.002, R * 0.8 + 0.02))
    prof.append((0.0, R * 0.8 + 0.021))
    ob, _ = L.lathe(name, prof, seg=72, parent=parent, radial_fn=lambda th, t, r, z: (r * 0.03 * math.sin(3 * th + seed), 0))
    u, v = T.grid(L.res(512), L.res(512))
    stri = T.fbm(u, v, 120, 3, 3, seed=1700 + seed)
    blot = T.fbm(u, v, 8, 6, 5, seed=1701 + seed)
    if red:
        col = T.ramp(np.clip(0.5 + 0.4 * blot + 0.1 * stri, 0, 1), [(0, "#4a1428"), (0.5, "#7a2440"), (1, "#a04a5a")])
    else:
        col = T.ramp(np.clip(0.5 + 0.4 * blot + 0.12 * stri, 0, 1), [(0, "#8a4a18"), (0.5, "#b8742a"), (1, "#d8a050")])
    flake = T.smoothstep(0.55, 0.8, T.fbm(u, v, 14, 8, 4, seed=1702 + seed))
    col = T.lerp(col, T.srgb("#e8c890") if not red else T.srgb("#d8a0b0"), flake * 0.45)
    col = T.lerp(col, T.srgb("#5a3a1a"), T.smoothstep(0.9, 1.0, v) * 0.6 + T.smoothstep(0.08, 0.0, v) * 0.6)
    m = L.pbr(f"FOOD_onion_skin_{seed}", base=col, rough=np.clip(0.4 + 0.2 * flake, 0, 1), sheen=0.4, sheen_tint=(1.0, 0.85, 0.6),
              normal=T.height_to_normal(stri * 0.00004 + flake * 0.00003, 0.22 / u.shape[1], 0.1 / u.shape[0]), extras=dict(sss=list(T.srgb("#f0a040")), sss_strength=0.4))
    L.set_mat(ob, m)
    return ob


def build_onions():
    root = L.empty("prop_onion_bowl", W(SPOTS["onions"][0], COUNTER_Y, SPOTS["onions"][1]))
    bm = glaze("CERAMIC_bowl_blue", "#2a5a9a", 0.22, speck=0.6, pool="#173a6a", seed=1801)
    prof = L.fillet([(0.0, 0.0), (0.045, 0.0), (0.05, 0.006), (0.105, 0.052), (0.108, 0.056), (0.104, 0.057), (0.098, 0.052), (0.045, 0.012), (0.0, 0.011)], [0, 0.003, 0.004, 0.006, 0.0015, 0.0015, 0.006, 0.01, 0], 6)
    bowl, _ = lathe_m("onion_bowl", prof, bm, root, step=0.003, seg=80)
    # unglazed foot ring: separate material on faces with z < 0.004
    raw = simple("CERAMIC_raw", "#b8a890", 0.8)
    L.mat_by_faces(bowl, [bm, raw], lambda i, c, n: 1 if c.z < 0.004 and n.z < 0.5 else 0)
    o1 = onion("onion_a", root, 0.038, 1)
    o1.location = (-0.03, 0.012, 0.011 + 0.038 * 0.8 - 0.002)
    o1.rotation_euler = (0.25, 0.1, 0.3)
    o2 = onion("onion_b", root, 0.034, 2)
    o2.location = (0.038, -0.01, 0.011 + 0.034 * 0.8 + 0.006)
    o2.rotation_euler = (-0.4, 0.5, 1.1)
    o3 = onion("onion_c", root, 0.032, 3, red=True)
    o3.location = (0.004, 0.045, 0.014 + 0.032 * 0.8 + 0.012)
    o3.rotation_euler = (0.9, -0.2, 0.5)
    return root


# ================================================================== UTENSIL CROCK
def build_crock():
    root = L.empty("prop_crock", W(SPOTS["crock"][0], COUNTER_Y, SPOTS["crock"][1]))
    cm = glaze("CERAMIC_crock_cream", "#e6dcc6", 0.3, speck=0.7, pool="#c8b890", seed=1901)
    prof = L.fillet([(0.0, 0.0), (0.05, 0.0), (0.054, 0.005), (0.055, 0.15), (0.058, 0.158), (0.056, 0.16), (0.051, 0.158), (0.05, 0.01), (0.0, 0.009)], [0, 0.003, 0.003, 0.004, 0.002, 0.002, 0.003, 0.004, 0], 5)
    crock, _ = lathe_m("crock", prof, cm, root, step=0.003, seg=72)
    # blue band
    band = glaze("CERAMIC_crock_band", "#2a5a9a", 0.22, speck=0.3, seed=1902)
    L.mat_by_faces(crock, [cm, band], lambda i, c, n: 1 if 0.115 < c.z < 0.128 and math.hypot(c.x, c.y) > 0.053 else 0)
    wood_a = wood_mat("WOOD_utensils", L.res(256), L.res(1024), 0.04, 0.32, ("#d2a874", "#a87c4c"), 1911, ring=0.0012, rough=(0.45, 0.6), along="u")
    wood_b = wood_mat("WOOD_utensils_dark", L.res(256), L.res(1024), 0.04, 0.32, ("#7a5034", "#4a2e1c"), 1912, ring=0.0012, rough=(0.35, 0.5), along="u")
    rnd = random.Random(19)
    # wooden spoons & spatula leaning in different directions
    for k, (ang, tilt, kind) in enumerate([(0.3, 0.18, "spoon"), (2.2, 0.22, "spatula"), (4.1, 0.15, "spoon"), (5.2, 0.25, "spoon")]):
        import props_hero as H
        if kind == "spoon":
            ob, meta = H.spoon_surface(f"crock_spoon_{k}", root, length=0.30, bowl_len=0.07, bowl_w=0.05, ns=60, nt=20)
        else:
            ob, meta = H.spoon_surface(f"crock_spatula_{k}", root, length=0.30, bowl_len=0.08, bowl_w=0.055, dish=0.0008, th=0.004, ns=60, nt=20)
        # spoon modelled along +X from the handle end; stand it bowl up
        ob.matrix_basis = Matrix.Translation((0.012 * math.cos(ang), 0.012 * math.sin(ang), 0.012)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Rotation(-math.pi / 2 + tilt, 4, "Y")
        L.bake_transform(ob)
        L.set_mat(ob, wood_a if k % 2 == 0 else wood_b)
    # whisk
    steel = simple("MET_whisk", "#cfcfcf", 0.2, 1.0)
    wires = []
    hx = Matrix.Rotation(1.0, 4, "Z") @ Matrix.Rotation(-0.2, 4, "Y")
    for k in range(8):
        a = k / 8 * math.pi
        pts = []
        for phi in np.linspace(0, 2 * math.pi, 48):
            x = 0.026 * math.sin(phi) * ((1 - math.cos(phi)) / 2) ** 0.3
            z = 0.2 + 0.13 * (1 - math.cos(phi)) / 2
            pts.append(hx @ Vector((x * math.cos(a), x * math.sin(a), z)))
        w_, _ = L.sweep(f"whisk_wire{k}", pts, 0.0009, seg=6, cap=False)
        wires.append(w_)
    hnd, _ = L.sweep("whisk_handle", [hx @ Vector((0, 0, 0.03)), hx @ Vector((0, 0, 0.2))], lambda t: 0.0085 - 0.002 * t, seg=20)
    wires.append(hnd)
    wj = L.join(wires, "crock_whisk")
    wj.parent = root
    L.set_mat(wj, steel)
    return root


# ================================================================== TOWEL over the oven handle
def build_towel():
    cx = (OVEN_HANDLE["x0"] + OVEN_HANDLE["x1"]) / 2 - 0.12
    root = L.empty("prop_towel", W(cx, OVEN_HANDLE["y"], OVEN_HANDLE["z"]))
    wdt, front_len, back_len = 0.20, 0.30, 0.26
    nu, nv = 28, 64
    hr = OVEN_HANDLE["r"]  # handle radius
    verts, uvs, faces = [], [], []
    rnd = random.Random(23)
    folds = [(rnd.uniform(0.6, 1.2), rnd.uniform(0, 6.28), rnd.uniform(0.004, 0.009)) for _ in range(3)]
    total = back_len + math.pi * (hr + 0.002) + front_len
    for i in range(nu + 1):
        s = i / nu
        x = (s - 0.5) * wdt
        for j in range(nv + 1):
            t = j / nv
            d = t * total
            # path: back panel hangs down at -y (behind handle, toward the oven), wraps over the top, front panel down at +y... (Blender: -y = room)
            if d < back_len:
                yy, zz = 0.0, -(back_len - d)
                yy = hr + 0.002 + 0.006 * (1 - d / back_len)
            elif d < back_len + math.pi * (hr + 0.002):
                a = (d - back_len) / (hr + 0.002)
                yy, zz = (hr + 0.002) * math.cos(a), (hr + 0.002) * math.sin(a)
            else:
                dd = d - back_len - math.pi * (hr + 0.002)
                yy, zz = -(hr + 0.002) - 0.012 * (dd / front_len) ** 1.5, -dd
            hang = T.smoothstep(0.0, 0.08, abs(zz)) if zz < 0 else 0.0
            ripple = sum(a_ * math.sin(2 * math.pi * f * (x / wdt) * 3 + ph + 3 * t) for f, ph, a_ in folds) * hang
            yy += ripple * (1 if yy < 0 else -1) * 0.8
            xx = x * (1 + 0.06 * hang * (abs(zz) / 0.3))
            verts.append((xx, yy, zz))
            uvs.append((s * wdt / 0.2, d / 0.2))
    for i in range(nu):
        for j in range(nv):
            a = i * (nv + 1) + j
            b = a + nv + 1
            faces.append((a, b, b + 1, a + 1))
    ob = L.mesh_obj("towel", verts, faces, uvs, root)
    L.solidify(ob, 0.0025, 0)
    # waffle linen with a red/cream stripe
    S = L.res(1024)
    u, v = T.grid(S, int(S * 3.5))
    X, Y = u * 0.2, v * 0.7
    waffle = (np.abs(np.sin(X / 0.0024 * np.pi)) * np.abs(np.sin(Y / 0.0024 * np.pi))) ** 0.5
    stripe = ((Y % 0.35) > 0.04) & ((Y % 0.35) < 0.07) | (((Y % 0.35) > 0.08) & ((Y % 0.35) < 0.088))
    base = T.lerp(T.srgb("#efe8da"), T.srgb("#e2d8c4"), T.fbm(u, v, 8, 24, 4, seed=2301) * 0.5 + 0.5)
    col = np.where(stripe[..., None], T.srgb("#b8342a"), base)
    edge = (X < 0.004) | (X > 0.196)
    col = np.where(edge[..., None], col * 0.92, col)
    stain = T.smoothstep(0.65, 0.9, T.fbm(u, v, 5, 14, 5, seed=2302))
    col = T.lerp(col, col * T.srgb("#c8a070") * 1.1, stain * 0.4)
    h = waffle * 0.0003
    m = L.pbr("FABRIC_towel", base=col, rough=0.9, sheen=0.6, sheen_rough=0.6, sheen_tint=(1, 0.95, 0.9), normal=T.height_to_normal(h, 0.2 / S, 0.7 / u.shape[0], wrap_u=False), double_sided=True)
    L.set_mat(ob, m)
    return root


# ================================================================== BREAD
def build_bread():
    root = L.empty("prop_bread", W(SPOTS["bread"][0], COUNTER_Y, SPOTS["bread"][1]))
    root.rotation_euler = (0, 0, math.radians(24))
    # linen napkin under the bread
    nap = L.box("bread_linen", 0.26, 0.2, 0.002, bevel=0.0008, segs=1, loc=(0.0, 0.0, 0.001), parent=root)
    L.set_mat(nap, simple("FABRIC_napkin", "#d8cdb4", 0.9, sheen=0.5))
    Lb, rb = 0.30, 0.031
    rings = []
    rnd = random.Random(31)
    ns, nt = 80, 40
    vs = []
    for i in range(ns + 1):
        s = i / ns
        x = (s - 0.5) * Lb
        # rounded tip at +x, flat cut at -x
        tipk = math.sqrt(max(0.0, 1 - ((s - 0.82) / 0.18) ** 2)) if s > 0.82 else 1.0
        r = rb * (0.94 + 0.06 * math.sin(s * 9.0 + 1)) * tipk
        r = max(r, 0.0006)
        ring = []
        for j in range(nt):
            a = 2 * math.pi * j / nt
            # flatter bottom, oval section
            yy = r * 1.15 * math.cos(a)
            zz = r * 0.82 * math.sin(a)
            if zz < -r * 0.55:
                zz = -r * 0.55 - (zz + r * 0.55) * 0.15
            # grigne: raised ridges along diagonal score lines on top
            if math.sin(a) > 0.1:
                ph = (x / 0.05 + yy / 0.03 * 0.6) % 1.0
                ridge = math.exp(-((ph - 0.5) / 0.08) ** 2)
                zz += 0.003 * ridge * math.sin(a) * tipk
            ring.append((x, yy, zz + r * 0.55))
        rings.append(ring)
        vs.append(x + Lb / 2)
    ob, _ = L.loft("bread", rings, root, uv_v=vs)
    # crust texture
    Wt, Ht = L.res(512), L.res(1024)
    u, v = T.grid(Wt, Ht)
    X = v * Lb
    top = np.clip(np.sin(u * 2 * np.pi), 0, 1)
    ph = (X / 0.05 + (np.cos(u * 2 * np.pi) * 1.15 * rb) / 0.03 * 0.6) % 1.0
    score = np.exp(-((ph - 0.5) / 0.06) ** 2) * top
    n = T.fbm(u, v, 12, 30, 5, seed=3101)
    blist = T.worley(u, v, 60, 180, seed=3102)
    bub = T.smoothstep(0.35, 0.0, blist[0]) * (blist[2] > 0.6)
    col = T.ramp(np.clip(0.45 + 0.3 * n + 0.35 * top - 0.5 * score + 0.2 * bub, 0, 1), [(0, "#e8c890"), (0.3, "#c88a40"), (0.6, "#a8601e"), (0.85, "#7a3c12"), (1, "#5a2a0c")])
    flour = T.smoothstep(0.55, 0.8, T.fbm(u, v, 10, 20, 4, seed=3103)) * top
    col = T.lerp(col, T.srgb("#efe6d8"), flour * 0.6 + score * 0.25)
    h = n * 0.00025 + bub * 0.0003 - score * 0.0006
    crust = L.pbr("FOOD_bread_crust", base=col, rough=np.clip(0.55 + 0.25 * flour - 0.15 * bub, 0, 1), normal=T.height_to_normal(h, 0.2 / Wt, Lb / Ht), extras=dict(sss=list(T.srgb("#d08040")), sss_strength=0.2))
    L.set_mat(ob, crust)
    # cut face with open crumb at -x
    cut = []
    seg, rr = 40, 12
    verts, uvs, faces = [], [], []
    ring0 = rings[0]
    cx = ring0[0][0]
    c = sum((Vector(p) for p in ring0), Vector()) / len(ring0)
    for i in range(rr + 1):
        k = i / rr
        for j in range(seg):
            p = Vector(ring0[int(j * len(ring0) / seg)])
            q = c.lerp(p, k)
            verts.append((cx - 0.0005, q.y, q.z))
            uvs.append((0.5 + (q.y - c.y) / 0.08, 0.5 + (q.z - c.z) / 0.08))
    for i in range(rr):
        for j in range(seg):
            a = i * seg + j
            b = i * seg + (j + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    cf = L.mesh_obj("bread_cut", verts, faces, uvs, root)
    u2, v2 = T.grid(L.res(512), L.res(512))
    holes = T.worley(u2, v2, 40, 40, seed=3104)
    holes2 = T.worley(u2, v2, 110, 110, seed=3105)
    cav = np.maximum(T.smoothstep(0.35, 0.18, holes[0]) * (holes[2] > 0.5), T.smoothstep(0.3, 0.15, holes2[0]) * (holes2[2] > 0.4))
    dist = np.sqrt((u2 - 0.5) ** 2 + (v2 - 0.5) ** 2)
    crumb = T.lerp(T.srgb("#f2e4c4"), T.srgb("#cfa86c"), cav * 0.8)
    crumb = T.lerp(crumb, T.srgb("#8a4a18"), T.smoothstep(0.33, 0.39, dist))
    hc = -cav * 0.001
    L.set_mat(cf, L.pbr("FOOD_bread_crumb", base=crumb, rough=0.85, normal=T.height_to_normal(hc, 0.08 / u2.shape[1], 0.08 / u2.shape[0], wrap_u=False), extras=dict(sss=list(T.srgb("#f0d090")), sss_strength=0.6)))
    root["note"] = "half baguette on a linen napkin"
    # crumbs
    crumbs(root, 18, 0.12, 0.0, seed=33, spread=(0.14, 0.11))
    return root


def crumbs(parent, n, cx, cy, seed=0, spread=(0.08, 0.06)):
    rnd = random.Random(seed)
    cm = simple("FOOD_crumb", "#c08a48", 0.8)
    parts = []
    for k in range(n):
        s = rnd.uniform(0.0012, 0.004)
        c = L.box("crumb", s, s * rnd.uniform(0.6, 1.2), s * rnd.uniform(0.4, 0.8), bevel=s * 0.25, segs=1,
                  loc=(cx + rnd.gauss(0, spread[0] / 2), cy + rnd.gauss(0, spread[1] / 2), s * 0.3))
        c.rotation_euler = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.random() * 6.28)
        L.bake_transform(c)
        parts.append(c)
    j = L.join(parts, "crumbs")
    j.parent = parent
    L.set_mat(j, cm)
    return j


# ================================================================== WINE
def build_wine():
    root = L.empty("prop_wine", W(SPOTS["wine"][0], COUNTER_Y, SPOTS["wine"][1]))
    bg = L.pbr("GLASS_wine_bottle", base=(0.3, 0.45, 0.25), rough=0.05, transmission=1.0, ior=1.5, extras=dict(thickness=0.004, attenuation_color=[0.15, 0.3, 0.12], attenuation_distance=0.01))
    R, Hh = 0.037, 0.30
    outer = L.fillet([(0.0, 0.012), (0.02, 0.004), (R - 0.004, 0.0), (R, 0.006), (R, 0.19), (0.016, 0.245), (0.0145, Hh - 0.012), (0.0155, Hh - 0.01), (0.0155, Hh), (0.0, Hh)], [0, 0.01, 0.003, 0, 0.04, 0.03, 0, 0.001, 0, 0], 8)
    lathe_m("wine_bottle", outer, bg, root, step=0.003, seg=64)
    wine = L.pbr("LIQUID_wine", base=T.srgb("#1a0206"), rough=0.04, coat=1.0, coat_rough=0.01, extras=dict(sss=list(T.srgb("#6a0612")), sss_strength=0.6))
    lathe_m("wine_inside", [(0.0, 0.016), (R - 0.004, 0.008), (R - 0.004, 0.18), (R - 0.0045, 0.182), (0.0, 0.183)], wine, root, step=0.004, seg=48)
    foil = L.pbr("MET_wine_foil", base=T.srgb("#5a0e18"), rough=0.3, metal=0.8)
    lathe_m("wine_foil", L.fillet([(0.0, Hh + 0.001), (0.0158, Hh + 0.001), (0.0158, Hh - 0.045), (0.0153, Hh - 0.047)], [0, 0.002, 0, 0], 3), foil, root, step=0.002, seg=48)
    lab = load_png("wine_label.png")
    if lab is not None:
        add_wrap_label(root, "wine_label", lab, R + 0.0005, 0.06, 0.15, 1.6, "PAPER_wine_label", centre=-math.pi / 2 + 0.3)
    # glass with wine, in front-right of the bottle
    gl = L.empty("wine_glass", (0.085, -0.07, 0), root)
    gp = L.fillet([(0.0, 0.0), (0.036, 0.0), (0.037, 0.002), (0.034, 0.003), (0.006, 0.008), (0.0035, 0.02), (0.0035, 0.08), (0.008, 0.09), (0.036, 0.12), (0.04, 0.15), (0.036, 0.19), (0.0355, 0.192),
                   (0.0345, 0.19), (0.0385, 0.15), (0.0345, 0.122), (0.007, 0.093), (0.0, 0.093)], [0, 0.001, 0.0008, 0.004, 0.006, 0.003, 0.012, 0.03, 0.03, 0.04, 0.0006, 0.0006, 0.04, 0.03, 0.02, 0], 6)
    lathe_m("wine_glass_glass", gp, L.pbr("GLASS_wine_glass", base=(0.97, 0.98, 0.98), rough=0.02, transmission=1.0, ior=1.5, extras=dict(thickness=0.0015)), gl, step=0.002, seg=72)
    lathe_m("wine_glass_wine", [(0.0, 0.0935), (0.007, 0.0935), (0.034, 0.122), (0.0375, 0.135), (0.0365, 0.1365), (0.0, 0.137)], wine, gl, step=0.002, seg=64)
    return root


# ================================================================== COOKBOOKS
def book(name, parent, w, h, d, spine_row, cover="#7a2a22", seed=0):
    """Hardback: covers + page block. Spine faces Blender -y (room). Lies in local coords: x = height, y = depth, z = thickness."""
    g = L.empty(name, (0, 0, 0), parent)
    ct = 0.0025
    sp = load_png("book_spines.png")
    covm = simple(f"PAPER_cover_{seed}", cover, 0.55, sheen=0.2)
    pages = L.box(name + "_pages", h - 0.006, w - 0.004, d - 2 * ct, bevel=0.0006, segs=1, loc=(0, 0.002, d / 2), parent=g)
    u, v = T.grid(64, 256)
    pc = T.lerp(T.srgb("#efe6d0"), T.srgb("#d8ccb0"), (0.5 + 0.5 * np.sin(v * 900)) * 0.4)
    L.set_mat(pages, simple("PAPER_pages", "#ece2cc", 0.9))
    for zc in (ct / 2, d - ct / 2):
        c = L.box(name + "_cover", h, w, ct, bevel=0.0008, segs=2, loc=(0, 0, zc), parent=g)
        L.set_mat(c, covm)
    spine = L.box(name + "_spine", h, ct, d, bevel=0.001, segs=2, loc=(0, -w / 2 + ct / 2 - 0.0005, d / 2), parent=g)
    if sp is not None:
        row = sp[1024 - (spine_row + 1) * 128:1024 - spine_row * 128]
        me = spine.data
        uvl = me.uv_layers[0]
        for p in me.polygons:
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                uvl.data[li].uv = ((co.x + h / 2) / h, (co.z - 0.0) / d)
        col = row[..., :3] ** 2.2
        L.set_mat(spine, L.pbr(f"PAPER_spine_{name}", base=col, rough=0.55))
    else:
        L.set_mat(spine, covm)
    return g


def build_books():
    root = L.empty("prop_cookbooks", W(SPOTS["books"][0], COUNTER_Y, SPOTS["books"][1]))
    root.rotation_euler = (0, 0, math.radians(-92))
    specs = [(0.165, 0.235, 0.03, 0, "#7a2a22"), (0.155, 0.225, 0.026, 3, "#3e5a36"), (0.145, 0.21, 0.022, 4, "#c8642a")]
    z = 0.0
    rnd = random.Random(41)
    for i, (w, h, d, row, colr) in enumerate(specs):
        b = book(f"cookbook_{i}", root, w, h, d, row, colr, seed=i)
        b.location = (rnd.uniform(-0.01, 0.01), rnd.uniform(-0.008, 0.008), z)
        b.rotation_euler = (0, 0, math.radians(90 + rnd.uniform(-6, 6)))
        z += d
    return root


# ================================================================== SHELF DRESSING (gallery wall)
def shelf_root(i, name):
    x0, x1, y, zf = SHELVES[i]
    return L.empty(name, W((x0 + x1) / 2, y, zf - 0.1))


def bowl_stack(parent, loc, n=3, seed=0):
    bm = glaze("CERAMIC_bowl_blue", "#2a5a9a", 0.22, speck=0.6, pool="#173a6a", seed=1801)
    g = L.empty("bowls", loc, parent)
    for k in range(n):
        s = 1 - 0.06 * k
        prof = L.fillet([(0.0, 0.0), (0.03 * s, 0.0), (0.034 * s, 0.004), (0.072 * s, 0.045), (0.074 * s, 0.048), (0.071 * s, 0.049), (0.067 * s, 0.045), (0.03 * s, 0.009), (0.0, 0.008)], [0, 0.002, 0.003, 0.004, 0.001, 0.001, 0.004, 0.006, 0], 5)
        b, _ = lathe_m(f"bowl_{k}", prof, bm, g, step=0.003, seg=64)
        b.location = (0, 0, k * 0.012)
    return g


def small_plant(parent, loc, seed=0, kind="succulent"):
    g = L.empty(f"plant_{seed}", loc, parent)
    pm = glaze(f"CERAMIC_planter_{seed}", ["#e8e2d6", "#c86a3a", "#2e2e2e"][seed % 3], 0.4, speck=0.5, seed=2400 + seed)
    lathe_m("planter", L.fillet([(0.0, 0.0), (0.04, 0.0), (0.045, 0.005), (0.048, 0.075), (0.044, 0.078), (0.042, 0.07), (0.0, 0.068)], [0, 0.003, 0.003, 0.002, 0.001, 0.003, 0], 4), pm, g, step=0.003, seg=48)
    lathe_m("soil", [(0.0, 0.07), (0.043, 0.068), (0.043, 0.06), (0.0, 0.06)], simple("MAT_soil_dark", "#2a1c12", 0.95), g, seg=32)
    rnd = random.Random(seed)
    leaves = []
    if kind == "succulent":
        for k in range(26):
            a = k * 2.4
            ring = k / 26
            ln = 0.035 * (1.1 - ring * 0.7)
            path = [(0, 0, 0.07)]
            el = 0.2 + 1.1 * ring
            for s in np.linspace(0.1, 1, 8):
                path.append((math.cos(a) * ln * s * math.cos(el * 0.6), math.sin(a) * ln * s * math.cos(el * 0.6), 0.07 + ln * s * math.sin(el)))
            lf, _ = L.sweep("succ", path, lambda t: (0.008 * math.sin(math.pi * min(1, t * 1.2 + 0.1)) + 0.0005, 0.004 * (1 - t) + 0.0006), seg=10)
            leaves.append(lf)
        lm = L.pbr(f"FOOD_succulent_{seed}", base=T.srgb("#6a8a6a"), rough=0.45, sheen=0.3, extras=dict(sss=list(T.srgb("#9aba8a")), sss_strength=0.4))
    else:
        import props_misc as PM
        for k in range(30):
            a = rnd.random() * 6.28
            el = rnd.uniform(0.3, 1.2)
            ln = rnd.uniform(0.04, 0.09)
            stem = [(0, 0, 0.07), (math.cos(a) * ln * 0.5 * math.cos(el), math.sin(a) * ln * 0.5 * math.cos(el), 0.07 + ln * 0.5 * math.sin(el)),
                    (math.cos(a) * ln * math.cos(el), math.sin(a) * ln * math.cos(el), 0.07 + ln * math.sin(el) - 0.01)]
            st, _ = L.sweep("stem", L.resample(stem, 0.008), 0.0012, seg=5)
            leaves.append(st)
            lf = PM.leaf_geo("lf", None, length=0.03, width=0.02, cup=0.003, curl=0.004, seed=rnd.randint(0, 999))
            lf.rotation_euler = (rnd.uniform(-0.3, 0.3), -el * 0.4, a)
            lf.location = stem[-1]
            L.bake_transform(lf)
            leaves.append(lf)
        lm = L.pbr(f"FOOD_shelf_plant_{seed}", base=T.srgb("#2f5a1e"), rough=0.4, double_sided=True, extras=dict(sss=list(T.srgb("#6a9a3a")), sss_strength=0.8, translucent=1))
    lj = L.join(leaves, f"plant_{seed}_leaves")
    lj.parent = g
    L.set_mat(lj, lm)
    return g


def spice_jars(parent, loc, seed=0):
    g = L.empty("spice_jars", loc, parent)
    fills = ["#b8401a", "#d8a020", "#6a7a2a", "#3a2418", "#e0d0b0"]
    rnd = random.Random(seed)
    for k in range(4):
        x = k * 0.05
        jg = L.empty(f"spice_{k}", (x, rnd.uniform(-0.01, 0.01), 0), g)
        lathe_m("glass", L.fillet([(0.0, 0.0), (0.02, 0.0), (0.021, 0.003), (0.021, 0.075), (0.0, 0.075)], [0, 0.002, 0.0, 0], 3), glass_mat(), jg, step=0.003, seg=40)
        fm = L.pbr(f"FOOD_spice_{k}", base=T.srgb(fills[k]), rough=0.9, extras=dict(sss=list(T.srgb(fills[k])), sss_strength=0.2))
        lathe_m("fill", [(0.0, 0.003), (0.0195, 0.003), (0.0195, 0.03 + 0.03 * rnd.random()), (0.0, 0.035 + 0.025 * rnd.random())], fm, jg, seg=32)
        lathe_m("cap", L.fillet([(0.0, 0.086), (0.022, 0.086), (0.022, 0.072), (0.0, 0.072)], [0, 0.002, 0.001, 0], 3), simple("MET_spice_cap", "#b8b0a0", 0.35, 1.0), jg, step=0.002, seg=40)
    return g


def photo_frame(parent, loc, rot_z=0.0, w=0.13, h=0.18, tile=0):
    g = L.empty("photo_frame", loc, parent)
    g.rotation_euler = (math.radians(-12), 0, rot_z)  # lean back toward the wall
    fw = 0.014
    parts = []
    for (sx, sz, cx, cz) in ((w, fw, 0, h - fw / 2), (w, fw, 0, fw / 2), (fw, h - 2 * fw, -w / 2 + fw / 2, h / 2), (fw, h - 2 * fw, w / 2 - fw / 2, h / 2)):
        parts.append(L.box("fr", sx, 0.012, sz, bevel=0.0015, segs=2, loc=(cx, 0, cz)))
    fr = L.join(parts, "frame")
    fr.parent = g
    L.set_mat(fr, simple("PAINT_frame_black", "#151413", 0.4))
    ph = load_png("photos.png")
    iw, ih = w - 2 * fw - 0.012, h - 2 * fw - 0.012
    pl = L.mesh_obj("photo", [(-iw / 2, -0.002, fw + 0.006), (iw / 2, -0.002, fw + 0.006), (iw / 2, -0.002, h - fw - 0.006), (-iw / 2, -0.002, h - fw - 0.006)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], g)
    mat_w = L.mesh_obj("mat", [(-(w / 2 - fw), -0.0015, fw), ((w / 2 - fw), -0.0015, fw), ((w / 2 - fw), -0.0015, h - fw), (-(w / 2 - fw), -0.0015, h - fw)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], g)
    L.set_mat(mat_w, simple("PAPER_mat", "#efeae0", 0.85))
    if ph is not None:
        tx, ty = tile % 2, tile // 2
        reg = ph[1024 - (ty + 1) * 512:1024 - ty * 512, tx * 512:(tx + 1) * 512]
        L.set_mat(pl, L.pbr(f"PAPER_photo_{tile}", base=reg[..., :3] ** 2.2, rough=0.25, coat=0.3))
    # leg stand at the back
    # +0.0075: with the frame's -12 deg lean the 25 deg leg's foot sat 7 mm inside the shelf (QA static_prop_prop)
    leg = L.box("leg", 0.02, 0.004, h * 0.6, bevel=0.0008, segs=1, loc=(0, 0.035, h * 0.3 + 0.0075), parent=g)
    leg.rotation_euler = (math.radians(25), 0, 0)
    L.set_mat(leg, simple("PAINT_frame_black", "#151413", 0.4))
    return g


def guitar(parent, loc, rot_z=0.0):
    """Tiny acoustic guitar figurine (about 12 cm) on a little stand."""
    g = L.empty("guitar_figurine", loc, parent)
    g.rotation_euler = (math.radians(-14), 0, rot_z)
    # body outline: figure-eight via two circles blended, extruded with rounded edges
    n = 96
    outline = []
    for k in range(n):
        a = 2 * math.pi * k / n
        # polar radius of a guitar-ish shape centred on the waist
        y = math.sin(a)
        r_low, r_up, waist = 0.026, 0.020, 0.017
        cy = math.cos(a)
        # map angle to x (width) and z (length): lower bout centre z=-0.012, upper bout z=0.022
        z = 0.034 * cy * 1.0
        zz = z
        half = (r_low if zz < 0 else r_up) * math.sqrt(max(0.0, 1 - (abs(zz) / 0.036 if zz >= 0 else abs(zz) / 0.034) ** 2)) * 1.0
        wz = 1 - 0.32 * math.exp(-((zz - 0.008) / 0.009) ** 2)
        outline.append((y * 0.0 + (1 if 0 <= a < math.pi else -1) * half * wz, zz))
    outline = [(x, z) for x, z in outline]
    rings = []
    th = 0.011
    for k, (dz, sc) in enumerate(((-th / 2, 0.96), (-th / 2 + 0.002, 1.0), (th / 2 - 0.002, 1.0), (th / 2, 0.96))):
        rings.append([(x * sc, dz, z * sc + 0.034) for x, z in outline])
    body, _ = L.loft("guitar_body", rings, g, cap_start=True, cap_end=True)
    top_m = wood_mat("WOOD_guitar_top", L.res(256), L.res(256), 0.07, 0.07, ("#e0b070", "#c89050"), 2501, ring=0.0009, rough=(0.2, 0.3), along="v", coat=0.8)
    side_m = simple("WOOD_guitar_side", "#5a2e16", 0.3, coat=0.8)
    L.mat_by_faces(body, [top_m, side_m], lambda i, c, nn: 0 if nn.y < -0.7 else 1)
    # sound hole + rosette
    hole, _ = L.lathe("guitar_hole", [(0.0, 0.0), (0.0065, 0.0), (0.0075, 0.0001)], seg=40, parent=g)
    hole.rotation_euler = (math.pi / 2, 0, 0)
    hole.location = (0, -th / 2 - 0.0003, 0.034 + 0.016)
    L.set_mat(hole, simple("MAT_guitar_hole", "#0a0806", 0.9))
    ros, _ = L.lathe("guitar_rosette", [(0.0078, 0.0), (0.0092, 0.0)], seg=40, parent=g)
    ros.rotation_euler = (math.pi / 2, 0, 0)
    ros.location = (0, -th / 2 - 0.0002, 0.034 + 0.016)
    L.set_mat(ros, simple("MAT_guitar_rosette", "#2a1a10", 0.5))
    neck = L.box("guitar_neck", 0.0075, 0.006, 0.058, bevel=0.0012, segs=2, loc=(0, 0.0, 0.034 + 0.034 + 0.026), parent=g)
    L.set_mat(neck, simple("WOOD_guitar_neck", "#3a2010", 0.4, coat=0.5))
    head = L.box("guitar_head", 0.0105, 0.004, 0.02, bevel=0.0012, segs=2, loc=(0, 0.0005, 0.034 + 0.034 + 0.058 + 0.008), parent=g)
    L.set_mat(head, simple("WOOD_guitar_neck", "#3a2010", 0.4, coat=0.5))
    bridge = L.box("guitar_bridge", 0.016, 0.0018, 0.0035, bevel=0.0005, segs=1, loc=(0, -th / 2 - 0.0009, 0.034 - 0.014), parent=g)
    L.set_mat(bridge, simple("WOOD_guitar_bridge", "#1a0e08", 0.4))
    strings = []
    for s in range(6):
        x = (s - 2.5) * 0.0011
        st, _ = L.sweep("str", [(x, -th / 2 - 0.0022, 0.034 - 0.014), (x * 0.8, -0.0038, 0.034 + 0.034 + 0.054)], 0.00013, seg=4, cap=False)
        strings.append(st)
    sj = L.join(strings, "guitar_strings")
    sj.parent = g
    L.set_mat(sj, simple("MET_guitar_strings", "#d0c8b0", 0.2, 1.0))
    # stand: small wire A-frame
    stand = []
    for sx in (-1, 1):
        foot_z = (0.0012 + 0.02 * math.sin(math.radians(14))) / math.cos(math.radians(14))  # feet on the shelf after the -14 deg tilt (was -0.001: 7 mm sunk)
        st, _ = L.sweep("stand", [(sx * 0.018, 0.02, foot_z), (sx * 0.014, -0.004, 0.012), (sx * 0.012, -0.008, 0.014)], 0.0012, seg=6)
        stand.append(st)
    st, _ = L.sweep("stand", [(-0.016, -0.007, 0.013), (0.016, -0.007, 0.013)], 0.0012, seg=6)
    stand.append(st)
    sj2 = L.join(stand, "guitar_stand")
    sj2.parent = g
    L.set_mat(sj2, simple("MET_stand", "#1a1a1a", 0.4, 0.8))
    return g


def pothos(parent, loc, seed=7, n_vines=5, drop=0.55, edge=0.13, clear=0.03):
    g = L.empty("pothos", loc, parent)
    pm = glaze("CERAMIC_pothos_pot", "#d8d2c6", 0.35, speck=0.4, seed=2601)
    lathe_m("pothos_pot", L.fillet([(0.0, 0.0), (0.05, 0.0), (0.056, 0.005), (0.062, 0.085), (0.058, 0.088), (0.055, 0.08), (0.0, 0.078)], [0, 0.003, 0.003, 0.002, 0.001, 0.003, 0], 4), pm, g, step=0.003, seg=48)
    lathe_m("pothos_soil", [(0.0, 0.08), (0.056, 0.078), (0.056, 0.07), (0.0, 0.07)], simple("MAT_soil_dark", "#2a1c12", 0.95), g, seg=32)
    rnd = random.Random(seed)
    import props_misc as PM
    stems, leaves = [], []
    for v in range(n_vines):
        a = (v / n_vines) * math.pi * 1.2 - math.pi * 0.1 + rnd.uniform(-0.2, 0.2)  # mostly toward the room (-y)
        dirv = Vector((math.cos(a) * 0.4, -abs(math.sin(a)) - 0.2, 0)).normalized()
        if abs(dirv.y) < 0.75:  # mostly toward the room, so the reach to the shelf edge stays short (no sideways arms)
            dirv = Vector((math.copysign(math.sqrt(1 - 0.75 ** 2), dirv.x), -0.75, 0))
        start = Vector((0, 0, 0.082))
        pts = [start]
        ln = rnd.uniform(0.6, 1.0) * drop
        # over the pot lip and the shelf edge, then hang. The reach is measured ALONG dirv: a slanted vine needs
        # edge / |dirv.y| to clear the shelf front, plus `clear` so hanging leaves (~5 cm) stay off the board
        # (QA zero-defect gate: a fixed 0.13 m reach dropped slanted vines 18 mm through the shelf).
        reach = (edge + clear) / max(0.35, abs(dirv.y))
        p = start.copy()
        for k in range(60):
            t = k / 59
            if t < 0.15:
                p = start + dirv * (reach * t / 0.15) + Vector((0, 0, 0.01 * math.sin(t / 0.15 * math.pi)))
            else:
                hang = (t - 0.15) / 0.85
                p = start + dirv * (reach + 0.03 * hang) + Vector((0.02 * math.sin(hang * 5 + v), 0, -ln * hang ** 1.2))
            pts.append(p.copy())
        st, _ = L.sweep(f"vine{v}", pts, 0.0016, seg=6)
        stems.append(st)
        for k in range(6, len(pts) - 1, 5):
            q = pts[k]
            if k < 14:  # still on top of the shelf: no leaf that could tip through the board
                continue
            size = rnd.uniform(0.75, 1.15) * (1.0 - 0.3 * k / len(pts))
            lf = PM.leaf_geo("pl", None, length=0.05 * size, width=0.04 * size, cup=0.004, curl=0.006, seed=rnd.randint(0, 9999), nu=10, nv=8)
            side = 1 if (k // 5) % 2 else -1
            lf.rotation_euler = Euler((rnd.uniform(-0.3, 0.3), rnd.uniform(0.6, 1.2), math.atan2(dirv.y, dirv.x) + side * 1.4 + rnd.uniform(-0.3, 0.3)), "XYZ")
            lf.location = q
            L.bake_transform(lf)
            leaves.append(lf)
    # a crown of leaves in the pot
    for k in range(10):
        a = rnd.random() * 6.28
        lf = PM.leaf_geo("pl", None, length=0.055, width=0.045, cup=0.005, curl=0.008, seed=rnd.randint(0, 9999), nu=10, nv=8)
        lf.rotation_euler = Euler((0, -rnd.uniform(0.2, 0.8), a), "XYZ")
        lf.location = (0.01 * math.cos(a), 0.01 * math.sin(a), 0.085)
        L.bake_transform(lf)
        leaves.append(lf)
    sj = L.join(stems, "pothos_vines")
    sj.parent = g
    L.set_mat(sj, simple("FOOD_pothos_stem", "#4a6a2a", 0.5, extras=dict(sss=[0.5, 0.7, 0.3], sss_strength=0.5)))
    lj = L.join(leaves, "pothos_leaves")
    lj.parent = g
    # variegated pothos leaf texture
    u, v = T.grid(L.res(256), L.res(256))
    var = T.smoothstep(0.35, 0.75, T.fbm(u * 3, v, 30, 4, 4, seed=2611) + 0.5 * (np.abs(v - 0.5) < 0.04))
    col = T.lerp(T.srgb("#2a5a1a"), T.srgb("#c8d070"), var * 0.55)
    lm = L.pbr("FOOD_pothos_leaf", base=col, rough=0.3, coat=0.3, double_sided=True, extras=dict(sss=list(T.srgb("#7aaa3a")), sss_strength=0.9, translucent=1))
    L.set_mat(lj, lm)
    return g


def build_shelf_dressing():
    root = L.empty("prop_shelf_dressing", (0, 0, 0))
    x0, x1, y, zf = SHELVES[0]
    zc = (SHELF_Z0 + SHELF_Z1) / 2
    pothos(root, W(0.28, y, zc), seed=7, n_vines=5, drop=0.32)
    bowl_stack(root, W(x0 + 0.24, y, zc + 0.01), 3)
    photo_frame(root, W(x0 + 0.40, y, zc - 0.03), rot_z=math.radians(-6), tile=0)
    guitar(root, W(x0 + 0.52, y, zc - 0.02), rot_z=math.radians(8))
    spice_jars(root, W(x0 + 0.58, y, zc - 0.02), seed=3)
    x0, x1, y, zf = SHELVES[1]
    small_plant(root, W((x0 + x1) / 2, y, zc), seed=2, kind="leafy")
    return root


# ================================================================== FRIDGE MAGNETS, PHOTOS, POSTCARDS
def build_fridge():
    root = L.empty("prop_fridge_dressing", W(FRIDGE["x0"], 0, FRIDGE["z"] + 0.0004))
    rnd = random.Random(51)
    ph = load_png("photos.png")
    pc = load_png("postcards.png")
    items = []
    # postcards (150x100 mm) and photos (100x100, 89x127)
    cards = [("post", 0, 0.24, 1.55, 0.15, 0.1, -4), ("post", 1, 0.52, 1.36, 0.15, 0.1, 6), ("photo", 0, 0.15, 1.30, 0.09, 0.09, 3), ("photo", 1, 0.42, 1.62, 0.09, 0.09, -7),
             ("photo", 2, 0.66, 1.58, 0.09, 0.09, 2), ("photo", 3, 0.30, 1.13, 0.09, 0.09, -2), ("list", 0, 0.62, 1.12, 0.1, 0.16, 3)]
    for kind, idx, x, y, w, h, rot in cards:
        if kind == "post" and pc is not None:
            reg = pc[512 - 336:512 - 8, idx * 512 + 8:(idx + 1) * 512 - 8]
        elif kind == "photo" and ph is not None:
            tx, ty = idx % 2, idx // 2
            reg = ph[1024 - (ty + 1) * 512:1024 - ty * 512, tx * 512:(tx + 1) * 512]
            # white border
            reg = reg.copy()
            b = 26
            reg[:b] = 1; reg[-b:] = 1; reg[:, :b] = 1; reg[:, -b:] = 1
        else:
            u, v = T.grid(256, 400)
            reg = np.ones((400, 256, 4), np.float32)
            lines = (np.abs(((v * 0.16) % 0.008) - 0.004) < 0.0003)
            reg[..., :3] = np.where(lines[..., None], [0.6, 0.7, 0.85], [0.97, 0.96, 0.9])
            for k in range(7):
                yy = 1 - (0.12 + k * 0.1)
                m = (np.abs(v - yy) < 0.012) & (u > 0.1) & (u < 0.25 + 0.6 * ((k * 37) % 10) / 10)
                reg[m, :3] = [0.15, 0.18, 0.35]
        g = L.empty(f"fridge_{kind}_{idx}", (x, -0.0, y), root)
        g.rotation_euler = (0, math.radians(rot), 0)
        curl = rnd.uniform(0.002, 0.006)
        nu, nv = 8, 8
        verts, uvs, faces = [], [], []
        for i in range(nu + 1):
            for j in range(nv + 1):
                s, t = i / nu, j / nv
                verts.append(((s - 0.5) * w, -0.0008 - curl * (t ** 3) - 0.001 * (s - 0.5) ** 2, (t - 0.5) * h))
                uvs.append((s, t))
        for i in range(nu):
            for j in range(nv):
                a = i * (nv + 1) + j
                faces.append((a, a + nv + 1, a + nv + 2, a + 1))
        pl = L.mesh_obj("card", verts, faces, uvs, g)
        L.set_mat(pl, L.pbr(f"PAPER_fridge_{kind}_{idx}", base=reg[..., :3] ** 2.2, rough=0.35 if kind == "photo" else 0.8, coat=0.4 if kind == "photo" else 0.0, double_sided=True))
        # magnet holding it at the top
        mcol = ["#d83a2a", "#2a6ad8", "#f0c020", "#2aa050", "#f08ab0"][rnd.randint(0, 4)]
        mg, _ = L.lathe("magnet", L.fillet([(0.0, 0.007), (0.009, 0.006), (0.011, 0.002), (0.011, 0.0)], [0, 0.004, 0.0015, 0], 4), seg=32, parent=g)
        mg.rotation_euler = (math.pi / 2, 0, 0)
        mg.location = (rnd.uniform(-0.2, 0.2) * w, -0.001, h / 2 - 0.012)
        L.set_mat(mg, simple(f"PLASTIC_magnet_{mcol}", mcol, 0.3, coat=0.6))
    # a few fruit & letter magnets
    shapes = [("#d83a2a", 0.10, 0.98), ("#f0c020", 0.78, 1.25), ("#2aa050", 0.47, 1.05), ("#2a6ad8", 0.05, 1.7), ("#f08ab0", 0.74, 1.76)]
    for col, x, y in shapes:
        mg, _ = L.lathe("fruit_magnet", L.fillet([(0.0, 0.012), (0.013, 0.01), (0.017, 0.004), (0.017, 0.0)], [0, 0.006, 0.003, 0], 5), seg=32, parent=root,
                        radial_fn=lambda th, t, r, z: (r * 0.08 * math.cos(2 * th), 0))
        mg.rotation_euler = (math.pi / 2, 0, rnd.random())
        mg.location = (x, -0.001, y)
        L.set_mat(mg, simple(f"PLASTIC_magnet_{col}", col, 0.3, coat=0.6))
    # ride the hinged doors (env fridge unit): split by world x (< 2.50 -> left door); the director parents
    # nodes tagged extras.rides_on to that door node at load, keeping their world transform
    bpy.context.view_layer.update()
    groups = {}
    for side, door in (("l", "fridge_door_l"), ("r", "fridge_door_r")):
        g = L.empty(f"fridge_dressing_door_{side}", (0, 0, 0), root)
        g["rides_on"] = door
        groups[side] = g
    for ch in [c for c in root.children if not c.name.startswith("fridge_dressing_door_")]:
        mw = ch.matrix_world.copy()
        ch.parent = groups["l" if mw.translation.x < 2.50 else "r"]
        ch.matrix_world = mw
    root["note"] = "children grouped per fridge door: fridge_dressing_door_l / _r carry extras.rides_on"
    return root


# ================================================================== FLOUR DUST & CRUMBS near the board
def build_board_mess():
    root = L.empty("prop_board_mess", W(BOARD["x"], COUNTER_Y, BOARD["z"]))
    root.rotation_euler = (0, 0, math.radians(BOARD["rot"]))
    S = L.res(512)
    u, v = T.grid(S, S)
    n = T.fbm(u, v, 6, 6, 5, seed=2701)
    n2 = T.fbm(u, v, 40, 40, 3, seed=2702)
    blobs = T.smoothstep(0.2, 0.7, n + 0.25)
    dx, dy = u - 0.5, v - 0.5
    fall = T.smoothstep(0.5, 0.15, np.sqrt(dx * dx + dy * dy))
    alpha = np.clip(blobs * fall * (0.5 + 0.5 * n2) * 0.65, 0, 1)
    # one mesh per dust patch, lying flat on the counter (alpha blended)
    fm = L.pbr("PAINT_flour_dust", base=np.full((S, S, 3), 0.85, np.float32), alpha=alpha, rough=0.95)
    for k, (x, y, s) in enumerate(((0.235, -0.02, 0.16), (-0.215, 0.09, 0.12))):
        pl = L.mesh_obj(f"flour_dust_{k}", [(x - s / 2, y - s / 2, 0.0004), (x + s / 2, y - s / 2, 0.0004), (x + s / 2, y + s / 2, 0.0004), (x - s / 2, y + s / 2, 0.0004)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], root)
        L.set_mat(pl, fm)
    crumbs(root, 14, 0.2, 0.0, seed=71, spread=(0.08, 0.1))
    # zucchini trimmings: the cut-off blossom end
    import props_station as PS
    M = PS.zucchini_mats()
    end, _ = L.lathe("zucchini_end", [(0.0, 0.0), (0.019, 0.0), (0.02, 0.006), (0.012, 0.016), (0.003, 0.019), (0.0, 0.0195)], seg=40, parent=root)
    end.rotation_euler = (0, math.radians(95), math.radians(20))
    end.location = (0.12, 0.075, PS.BT + 0.004 + 0.019)
    L.mat_by_faces(end, [M["flesh"], M["skin"]], lambda i, c, nn: 0 if nn.z < -0.8 else 1)
    return root


# ================================================================== COZY: tea mug, candle, umbrella + rain jacket
def build_mug():
    root = L.empty("prop_mug", W(SPOTS["mug"][0], COUNTER_Y, SPOTS["mug"][1]))
    root.rotation_euler = (0, 0, math.radians(-120))
    mm = glaze("CERAMIC_mug", "#d9c7a0", 0.3, speck=0.8, pool="#b89a6a", seed=2801)
    prof = L.fillet([(0.0, 0.0), (0.033, 0.0), (0.037, 0.004), (0.041, 0.09), (0.0415, 0.094), (0.0395, 0.0945), (0.037, 0.09), (0.034, 0.008), (0.0, 0.007)], [0, 0.002, 0.004, 0.003, 0.001, 0.001, 0.004, 0.004, 0], 5)
    body, _ = lathe_m("mug", prof, mm, root, step=0.0025, seg=72)
    rim = glaze("CERAMIC_mug_rim", "#6a3a22", 0.3, speck=0.2, seed=2802)
    L.mat_by_faces(body, [mm, rim, simple("CERAMIC_raw", "#b8a890", 0.8)], lambda i, c, n: 1 if c.z > 0.086 else (2 if c.z < 0.003 and n.z < -0.5 else 0))
    hp = [(0.04, 0, 0.075)]
    for k in range(1, 20):
        a = math.pi * k / 19
        hp.append((0.04 + 0.024 * math.sin(a), 0, 0.075 - 0.05 * (1 - math.cos(a)) / 2))
    hd, _ = L.sweep("mug_handle", hp, lambda t: (0.0045, 0.006), seg=16, parent=root)
    L.set_mat(hd, mm)
    tea = L.pbr("LIQUID_tea", base=T.srgb("#3a1a06"), rough=0.03, coat=1.0, coat_rough=0.01, extras=dict(sss=list(T.srgb("#a05010")), sss_strength=0.5))
    lathe_m("mug_tea", [(0.0, 0.079), (0.0378, 0.079), (0.0384, 0.0805), (0.0383, 0.075), (0.0, 0.075)], tea, root, seg=64)
    # tea bag string and tag over the rim
    st, _ = L.sweep("teabag_string", [(0.0, 0.01, 0.079), (0.0, 0.03, 0.093), (0.0, 0.0392, 0.096), (0.0, 0.0425, 0.085), (0.0, 0.043, 0.06)], 0.0003, seg=4)
    st.parent = root
    L.set_mat(st, simple("FABRIC_string", "#e8e0d0", 0.9))
    tag = L.box("teabag_tag", 0.016, 0.0004, 0.02, bevel=0.0001, segs=1, loc=(0.0, 0.0435, 0.05), parent=root)
    L.set_mat(tag, simple("PAPER_tag", "#c8402a", 0.8))
    L.empty("socket_mug_steam", (0, 0, 0.082), root)
    return root


def build_candle():
    root = L.empty("prop_candle", W(SPOTS["candle"][0], COUNTER_Y, SPOTS["candle"][1]))
    # amber glass votive holder + ivory pillar inside
    holder = L.pbr("GLASS_votive", base=(0.95, 0.75, 0.45), rough=0.08, transmission=1.0, ior=1.5, extras=dict(thickness=0.003, attenuation_color=[0.9, 0.55, 0.2], attenuation_distance=0.02))
    prof = L.fillet([(0.0, 0.0), (0.036, 0.0), (0.038, 0.003), (0.04, 0.09), (0.037, 0.09), (0.035, 0.007), (0.0, 0.006)], [0, 0.002, 0.002, 0.001, 0.001, 0.003, 0], 4)
    lathe_m("votive", prof, holder, root, step=0.003, seg=64)
    u, v = T.grid(16, 256)
    glow = T.srgb("#ffa040") * (T.smoothstep(0.55, 0.05, v) ** 1.5)[..., None]
    wax = L.pbr("FOOD_candle_wax", base=T.srgb("#efe4cc"), rough=0.45, emissive=glow, emissive_strength=0.6, extras=dict(sss=list(T.srgb("#ffd890")), sss_strength=0.6))
    lathe_m("candle_wax", L.fillet([(0.0, 0.054), (0.012, 0.0545), (0.027, 0.06), (0.0305, 0.059), (0.031, 0.006), (0.0, 0.006)], [0, 0.006, 0.002, 0.001, 0, 0], 4), wax, root, step=0.002, seg=48,
            fn=lambda th, t, r, z: (0.0004 * math.sin(th * 5), 0))
    wick, _ = L.sweep("candle_wick", [(0, 0, 0.053), (0.0004, 0, 0.061), (0.0012, 0, 0.066)], 0.0006, seg=6)
    wick.parent = root
    L.set_mat(wick, simple("MAT_wick", "#121010", 0.9))
    L.empty("socket_candle_flame", (0.0012, 0, 0.0665), root)
    return root


def build_rainwear():
    root = L.empty("prop_rainwear", W(SPOTS["hooks"][0], 0, SPOTS["hooks"][1]))
    # wall hook rail (walnut) with three brass hooks
    rail = L.box("hook_rail", 0.42, 0.02, 0.07, bevel=0.003, segs=2, loc=(0, -0.01, 1.66), parent=root)
    L.set_mat(rail, wood_mat("WOOD_hook_rail", L.res(256), L.res(256), 0.45, 0.45, ("#5a3a26", "#3a2416"), 2901, ring=0.003, rough=(0.4, 0.55), along="u"))
    brass = simple("MET_hook_brass", "#c89a50", 0.3, 1.0)
    hooks = []
    for k, x in enumerate((-0.14, 0.0, 0.14)):
        hp = [(x, -0.02, 1.665), (x, -0.06, 1.66), (x, -0.075, 1.635), (x, -0.07, 1.615), (x, -0.058, 1.612)]
        hk, _ = L.sweep(f"hook{k}", L.resample(hp, 0.004), 0.0035, seg=10)
        hooks.append(hk)
    hj = L.join(hooks, "hooks")
    hj.parent = root
    L.set_mat(hj, brass)
    # yellow rain jacket hanging from the left hook by its collar loop: body + sleeves + hood
    hx, hz0 = -0.14, 1.612
    rings, vs = [], []
    for i in range(31):
        t = i / 30
        z = hz0 - 0.03 - t * 0.74
        sh = T.smoothstep(0.0, 0.14, t)
        hw = 0.045 + 0.13 * sh + 0.03 * t
        dep = 0.035 + 0.055 * sh
        ring = []
        for j in range(28):
            a = 2 * math.pi * j / 28
            fold = (0.01 * math.sin(a * 6 + t * 7) + 0.006 * math.sin(a * 11 - t * 13)) * T.smoothstep(0.15, 1.0, t)
            x = (hw + fold) * math.cos(a)
            y = (dep + fold * 0.6) * math.sin(a)
            ring.append((hx + x, -0.085 + y - 0.02 * sh, z))
        rings.append(ring)
        vs.append(t * 0.74)
    jk, _ = L.loft("rain_jacket", rings, None, uv_v=vs, cap_start=True)
    parts = [jk]
    for sx in (-1, 1):
        path = [(hx + sx * 0.15, -0.1, hz0 - 0.10), (hx + sx * 0.185, -0.11, hz0 - 0.2), (hx + sx * 0.19, -0.12, hz0 - 0.38), (hx + sx * 0.18, -0.125, hz0 - 0.56)]
        sl, _ = L.sweep("sleeve", L.resample(path, 0.01), lambda t: (0.045 - 0.008 * t, 0.04 - 0.006 * t), seg=20, shape=lambda th, t: 1 + 0.06 * math.sin(th * 5 + t * 12))
        parts.append(sl)
    # hood: a soft cowl draped behind the collar, over the hook
    hood_r = []
    for i in range(17):
        t = i / 16
        z = hz0 + 0.02 - t * 0.17
        r = 0.035 + 0.07 * math.sin(math.pi * min(1.0, t * 0.9 + 0.1)) ** 0.8
        ring = []
        for j in range(28):
            a = math.pi * 0.15 + math.pi * 0.7 * j / 27
            ring.append((hx + r * math.cos(a) * 1.25, -0.05 - r * math.sin(a) * 0.55 * (0.3 + 0.7 * t) + 0.04, z))
        hood_r.append(ring)
    hood, _ = L.loft("hood", hood_r, None, closed=False)
    L.solidify(hood, 0.004, 0)
    parts.append(hood)
    jk = L.join(parts, "rain_jacket")
    jk.parent = root
    u, v = T.grid(L.res(256), L.res(512))
    wet = T.smoothstep(0.4, 0.8, T.fbm(u, v, 10, 30, 4, seed=2911))
    col = T.lerp(T.srgb("#e8b418"), T.srgb("#c89008"), wet * 0.4)
    drops = T.worley(u, v, 40, 90, seed=2912)
    beads = T.smoothstep(0.18, 0.08, drops[0]) * (drops[2] > 0.55)
    h = beads * 0.0003 + T.fbm(u, v, 30, 60, 3, seed=2913) * 0.00004
    L.set_mat(jk, L.pbr("FABRIC_rain_jacket", base=col, rough=np.clip(0.35 - 0.3 * beads - 0.1 * wet, 0.04, 1), coat=0.6, coat_rough=0.1, double_sided=True, normal=T.height_to_normal(h, 0.8 / u.shape[1], 0.8 / u.shape[0])))
    # closed umbrella leaning against the wall below the hooks, tip in a small puddle
    um = L.empty("umbrella", (0.15, -0.12, 0.0), root)
    um.rotation_euler = (math.radians(-5.5), math.radians(-6), 0)  # -9 deg put the handle 12 mm into the wall (QA static_prop_prop)
    canopy = []
    for i in range(31):
        t = i / 30
        z = 0.06 + t * 0.62
        r = 0.006 + 0.035 * math.sin(math.pi * min(1, t * 1.05)) ** 0.8 * (1 - 0.2 * t)
        ring = []
        for j in range(32):
            a = 2 * math.pi * j / 32
            pleat = 1 + 0.22 * abs(math.sin(a * 4)) * math.sin(math.pi * t)
            ring.append((r * pleat * math.cos(a + t * 0.6), r * pleat * math.sin(a + t * 0.6), z))
        canopy.append(ring)
    cp, _ = L.loft("umbrella_canopy", canopy, um, cap_start=True, cap_end=True)
    u, v = T.grid(L.res(256), L.res(256))
    drops = T.worley(u, v, 30, 50, seed=2921)
    beads = T.smoothstep(0.2, 0.08, drops[0]) * (drops[2] > 0.5)
    L.set_mat(cp, L.pbr("FABRIC_umbrella", base=T.lerp(T.srgb("#1e2a48"), T.srgb("#2a3a60"), T.fbm(u, v, 8, 8, 3, seed=2922) * 0.5 + 0.5), rough=np.clip(0.5 - 0.42 * beads, 0.05, 1),
                        coat=0.5, coat_rough=0.15, normal=T.height_to_normal(beads * 0.0004, 0.3 / u.shape[1], 0.7 / u.shape[0])))
    shaft, _ = L.sweep("umbrella_shaft", [(0, 0, 0.0), (0, 0, 0.06)], 0.0035, seg=10)
    shaft.parent = um
    L.set_mat(shaft, simple("MET_umbrella_tip", "#c8c8c8", 0.25, 1.0))
    hp = [(0, 0, 0.68), (0, 0, 0.8)] + [(0.03 - 0.03 * math.cos(a), 0, 0.8 + 0.03 * math.sin(a)) for a in np.linspace(0.2, math.pi * 1.05, 12)]
    hd, _ = L.sweep("umbrella_handle", L.resample(hp, 0.006), 0.007, seg=12)
    hd.parent = um
    L.set_mat(hd, wood_mat("WOOD_umbrella_handle", L.res(128), L.res(256), 0.05, 0.2, ("#6a3a1e", "#3a1e0e"), 2931, ring=0.001, rough=(0.25, 0.35), along="u", coat=0.6))
    # puddle on the floor (wet patch)
    S = L.res(256)
    u, v = T.grid(S, S)
    d = np.sqrt((u - 0.5) ** 2 + (v - 0.5) ** 2) + 0.12 * T.fbm(u, v, 4, 4, 4, seed=2941)
    alpha = T.smoothstep(0.42, 0.3, d)
    pd = L.mesh_obj("puddle", [(-0.12, -0.12, 0.0006), (0.12, -0.12, 0.0006), (0.12, 0.12, 0.0006), (-0.12, 0.12, 0.0006)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], root)
    pd.location = (0.16, -0.14, 0)
    L.set_mat(pd, L.pbr("LIQUID_puddle", base=np.full((S, S, 3), 0.02, np.float32), alpha=alpha * 0.7, rough=0.02, spec=1.0))
    return root


BUILDERS = {
    "kettle": build_kettle,
    "oil": build_oil,
    "salt": build_salt,
    "pepper": build_pepper,
    "garlic": build_garlic,
    "onions": build_onions,
    "crock": build_crock,
    "towel": build_towel,
    "bread": build_bread,
    "wine": build_wine,
    "books": build_books,
    "shelves": build_shelf_dressing,
    "fridge": build_fridge,
    "board_mess": build_board_mess,
    "mug": build_mug,
    "candle": build_candle,
    "rainwear": build_rainwear,
}
