"""Hero station props (SPEC §1, §3, §4). Each builder returns its root object.

Grip convention for dyn_* props (documented in src/world/props.js too):
  origin = grip point of the right hand; long axis = local +Z (glTF), working end
  (bowl, blade tip) toward +Z; the tool's "up" side (spoon's concave face, knife spine)
  faces +Y. Food dyn props (zucchini, slice, cheese, tomato, leaf, card) have their origin
  at their centre of mass / natural pinch point, resting orientation with +Y up.
"""
import math
import random
import numpy as np
import bpy
from mathutils import Vector, Matrix, Euler
import props_lib as L
import props_tex as T
from props_lib import W

# ------------------------------------------------------------ layout (SPEC §3 rev. 3d76637 + environment kitchen_build.py)
COUNTER_Y = 0.92
GRATE_Y = 0.955          # top of the cast-iron grates (environment: yt + 0.035)
WALL_TILE_Z = -0.652     # backsplash tile face
POT_XZ = (1.23, -0.17)   # front-left burner
CRATE = dict(x=0.985, z=-0.17, rot=0.0)
BOARD = dict(x=-0.35, z=-0.30, rot=-6.0)
JARS_XZ = (-0.98, -0.50)
SILL = dict(y=1.00, z=-0.76)
BASIL_X = -0.30
MATCHBOX = dict(x=0.52, z=-0.42, rot=15.0)
LETTERBOARD = dict(x=0.60, y=0.92, z=-0.612, lean=8.0)


def wood_grain(u, v, mu, mv, seed=0, ring_m=0.0022, tone=("#c9a174", "#a27748"), warp=1.0, along="v"):
    """Long-grain wood: stripes across `along`. u,v metres. Returns (colour, height, rough)."""
    a, b = (u, v) if along == "v" else (v, u)
    H, Wd = u.shape
    n1 = T.fbm(u / mu, v / mv, 3, 3, 4, seed=seed)  # big warp
    w = T.fbm(u / mu, v / mv, 7, 40, 4, seed=seed + 5)
    x = a / ring_m + warp * (2.5 * n1 + 0.8 * w)
    s = 0.5 + 0.5 * np.sin(2 * np.pi * x)
    late = T.smoothstep(0.55, 0.95, s) ** 1.5
    fine = T.fbm(u / mu, v / mv, 300 if along == "v" else 12, 12 if along == "v" else 300, 3, seed=seed + 9)
    col = T.lerp(T.srgb(tone[0]), T.srgb(tone[1]), np.clip(late * 0.8 + 0.15 * fine, 0, 1))
    blot = T.fbm(u / mu, v / mv, 5, 5, 4, seed=seed + 13)
    col *= (1 + 0.12 * blot)[..., None]
    h = (late * 0.00004 + fine * 0.000015)
    return col, h, late


# ======================================================================== POT
def build_pot():
    root = L.empty("prop_pot", W(POT_XZ[0], GRATE_Y, POT_XZ[1]))
    R, Hh, tw = 0.108, 0.165, 0.0025
    ri = R - tw
    outer = L.fillet([(0.0, 0.0012), (0.09, 0.0), (R, 0.0), (R, Hh - 0.012), (R + 0.0012, Hh - 0.002)], [0, 0, 0.014, 0.01, 0], 8)
    bead = [(R + 0.0035, Hh + 0.0005), (R + 0.0042, Hh + 0.0028), (R + 0.0032, Hh + 0.0050), (R + 0.0008, Hh + 0.0055),
            (ri + 0.0004, Hh + 0.0035), (ri, Hh + 0.0005)]
    inner = L.fillet([(ri, Hh - 0.004), (ri, 0.006 + 0.01), (ri - 0.012, 0.0045), (0.0, 0.0045)], [0, 0.011, 0, 0], 8)
    prof = outer + bead + inner
    prof = L.resample(prof, 0.0034)
    rim_t = None
    lens = [0.0]
    for a, b in zip(prof, prof[1:]):
        lens.append(lens[-1] + math.dist(a, b))
    Ltot = lens[-1]
    i_rimtop = min(range(len(prof)), key=lambda i: abs(prof[i][0] - (R + 0.0008)) + abs(prof[i][1] - (Hh + 0.0055)))
    rim_t = lens[i_rimtop] / Ltot
    # deform: very slight out-of-round from hammering
    def deform(th, t, r, z):
        if t > rim_t:
            return (0.00025 * math.sin(3 * th + 1.0) * min(1, z / 0.05) - 0.0 * r, 0)
        return (0.00025 * math.sin(3 * th + 1.0) * min(1, z / 0.05), 0)
    body, meta = L.lathe("pot_body", prof, seg=128, parent=root, radial_fn=deform)

    # -------- texture
    Wt, Ht = L.res(2048), L.res(1024)
    u, v = T.grid(Wt, Ht)
    C = 2 * math.pi * R
    mu, mv = C / Wt, Ltot / Ht
    zz = np.interp(v * Ltot, lens, [p[1] for p in prof])
    rr = np.interp(v * Ltot, lens, [p[0] for p in prof])
    inside = v > rim_t
    outside_wall = (~inside) & (zz > 0.004)
    # hammer dents (facets): parabolic bowls on a jittered grid, ~9 mm
    f1, f2, cid, dx, dy = T.worley(u, v, C / 0.0072, Ltot / 0.0072, seed=3, jitter=0.85)
    dents = (f1 ** 2) * 0.00022 + (f1 ** 2) * 0.00008 * (cid - 0.5)
    f1b, _, _, _, _ = T.worley(u, v, C / 0.004, Ltot / 0.004, seed=8)
    dents += (f1b ** 2) * 0.00005
    dent_mask = T.smoothstep(0.006, 0.02, zz) * (~inside)
    polish = T.fbm(u, v, 1400, 6, 3, seed=21) * 0.000002  # fine circumferential polishing lines
    h = dents * dent_mask + polish
    # tin lining wipe marks
    wipe = T.fbm(u, v, 6, 90, 4, seed=31)
    h += inside * wipe * 0.000004
    nrm = T.height_to_normal(h, mu, mv)

    copper = T.srgb("#e8916a")
    copper_dark = T.srgb("#9c4a2c")
    tarn = T.fbm(u, v, 12, 10, 5, seed=41)
    smudge = T.fbm(u, v, 30, 25, 4, seed=42)
    # heat tint: purple / brown / bluish bands near the base
    hz = np.clip(1 - zz / 0.05, 0, 1)
    heat = T.ramp(np.clip(hz + 0.15 * tarn, 0, 1), [(0, "#e8916a"), (0.35, "#b86a48"), (0.6, "#7d4a58"), (0.8, "#4b4460"), (1, "#3a2a22")])
    col = T.lerp(copper, copper_dark, np.clip(0.35 + 0.35 * tarn, 0, 1) * 0.55)
    # dent valleys stay brighter (polished peaks are the rims... in practice cavities collect tarnish)
    cav = T.smoothstep(0.15, 0.55, f1)
    col = col * (1 - 0.18 * (1 - cav) * dent_mask)[..., None]
    col = T.lerp(col, heat, np.clip(hz * 1.2, 0, 1) * (~inside))
    tin = T.ramp(np.clip(0.5 + 0.5 * wipe, 0, 1), [(0, "#9b9993"), (1, "#c9c6bf")])
    # stew residue ring just above the stew line inside and a few drips outside
    stew_z = 0.118
    ring = T.smoothstep(stew_z + 0.016, stew_z + 0.002, zz) * T.smoothstep(stew_z - 0.004, stew_z + 0.001, zz)
    ring *= np.clip(0.55 + 0.6 * T.fbm(u, v, 40, 8, 4, seed=51), 0, 1)
    below = T.smoothstep(stew_z + 0.003, stew_z - 0.002, zz)
    tin = T.lerp(tin, T.srgb("#d8d2c4"), ring * 0.35)  # faint limescale line
    below = below * 0.0
    col = np.where(inside[..., None], tin, col)
    # drips on the outside under the rim (two)
    drip = np.zeros_like(u)
    for du, ln in ():
        d = np.abs(((u - du + 0.5) % 1) - 0.5) * C
        top = Hh - 0.002
        wdt = 0.0025 * T.smoothstep(top - ln, top, zz) + 0.0008
        drip = np.maximum(drip, T.smoothstep(wdt, wdt * 0.4, d) * T.smoothstep(top - ln - 0.002, top - ln + 0.004, zz) * (zz < top + 0.001))
    drip *= (~inside)
    col = T.lerp(col, T.srgb("#6b2410"), drip * 0.9)
    metal = np.where(inside, 1.0, 1.0) * (1 - np.maximum(drip, ring * inside) * 0.9) * (1 - below * inside)
    rough = 0.16 + 0.10 * np.clip(smudge, 0, 1) + 0.12 * (1 - cav) * dent_mask * 0.4 + 0.08 * hz
    rough = np.where(inside, 0.32 + 0.12 * wipe, rough)
    rough = np.where(drip > 0.3, 0.2, rough)
    rough = np.where(inside & (ring > 0.2), 0.5, rough)
    rough = np.where(inside & (below > 0.5), 0.3, rough)
    # dark crevice ao around the base and bead
    ao = np.clip(1 - 0.5 * T.smoothstep(0.01, 0.0, zz) * (~inside), 0, 1)
    m = L.pbr("MET_pot_copper", base=col, rough=np.clip(rough, 0.05, 1), metal=np.clip(metal, 0, 1), normal=nrm, ao=ao)
    L.set_mat(body, m)

    # -------- handles (cast brass loops) at +-x
    brass = handle_brass_mat()
    for side in (1, -1):
        hz0, hz1 = Hh - 0.018, Hh - 0.058
        path = []
        for k in range(41):
            s = k / 40
            ang = math.pi * s
            x = R + 0.002 + 0.032 * math.sin(ang) * (1 + 0.15 * math.sin(ang))
            z = hz0 + (hz1 - hz0) * (0.5 - 0.5 * math.cos(ang)) + 0.006 * math.sin(ang)
            path.append((side * x, 0, z))
        hob, _ = L.sweep(f"pot_handle_{'R' if side > 0 else 'L'}", path, lambda t: (0.0055 + 0.002 * (abs(t - 0.5) * 2) ** 3, 0.0042 + 0.0025 * (abs(t - 0.5) * 2) ** 3), seg=20, parent=root)
        L.set_mat(hob, brass)
        for zc in (hz0, hz1):
            pad, _ = L.lathe("pad", L.fillet([(0.0, 0.0028), (0.009, 0.0023), (0.0115, 0.0), (0.0115, -0.001)], [0, 0.004, 0.001, 0], 5), seg=40, parent=root)
            pad.rotation_euler = (0, side * math.pi / 2, 0)
            pad.scale = (1.0, 0.75, 1)
            pad.location = (side * (R - 0.0005), 0, zc)
            L.set_mat(pad, brass)
            for ry in (-0.0055, 0.0055):
                riv, _ = L.lathe("rivet", L.fillet([(0.0, 0.0016), (0.0017, 0.0012), (0.0022, 0.0)], [0, 0.0012, 0], 4), seg=20, parent=root)
                riv.rotation_euler = (0, side * math.pi / 2, 0)
                riv.location = (side * (R + 0.0021), ry, zc)
                L.set_mat(riv, brass)
                riv2 = L.instance_copy(riv, "rivet_in", root, loc=(side * (ri + 0.0002), ry, zc), rot=(0, -side * math.pi / 2, 0), share=False)
                L.set_mat(riv2, tin_mat())
    for o in list(root.children):
        if o.name.startswith(("pad", "rivet")):
            L.bake_transform(o)
    L.join([o for o in root.children if o.name.startswith(("pot_handle", "pad", "rivet"))], "pot_handles")

    build_water(root, ri)
    L.empty("socket_pot_stir", (0, 0, 0.12), root)
    L.collider(root, "hull", (), mass=3.2)
    L.empty("socket_pot_rim", (-(R + 0.003), 0, Hh + 0.005), root)
    fl = L.empty("socket_flame", (0, 0, -0.011), root)
    fl["ring_radius"] = 0.042
    return root


_mcache = {}


def handle_brass_mat():
    if "brass" in _mcache:
        return _mcache["brass"]
    Wt, Ht = L.res(512), L.res(512)
    u, v = T.grid(Wt, Ht)
    n = T.fbm(u, v, 6, 6, 5, seed=61)
    pits = T.worley(u, v, 60, 60, seed=62)[0]
    col = T.ramp(np.clip(0.5 + 0.6 * n, 0, 1), [(0, "#6e5a30"), (0.5, "#b89a5a"), (1, "#d8bf7e")])
    rough = 0.28 + 0.18 * np.clip(n, -1, 1)
    h = (1 - T.smoothstep(0.0, 0.25, pits)) * -0.00002 + n * 0.00001
    nrm = T.height_to_normal(h, 0.06 / Wt, 0.06 / Ht)
    m = L.pbr("MET_pot_brass", base=col, rough=np.clip(rough, 0.1, 1), metal=1.0, normal=nrm)
    _mcache["brass"] = m
    return m


def tin_mat():
    if "tin" not in _mcache:
        _mcache["tin"] = L.pbr("MET_pot_tin", base=T.srgb("#b4b1aa"), rough=0.35, metal=1.0)
    return _mcache["tin"]


# ======================================================================== WATER (SPEC §18: the copper pot boils water)
def build_water(pot_root, ri, z_low=0.03, z_full=0.125):
    """Water surface + body with a `level` morph (0 = z_low, 1 = z_full). props.js animates the boil
    (LIQUID_water) and drives steam from api.setBoil(0..1)."""
    w = L.empty("prop_water", (0, 0, 0), pot_root)
    w["radius"] = ri
    w["z_low"] = z_low
    w["z_full"] = z_full
    rings, seg = 24, 96
    verts, uvs, faces = [(0, 0, z_low)], [(0.5, 0.5)], []
    for i in range(1, rings + 1):
        t = i / rings
        r = (ri - 0.0003) * (t ** 0.8)
        lift = 0.0018 * T.smoothstep(0.92, 1.0, t)
        for j in range(seg):
            a = 2 * math.pi * j / seg
            verts.append((r * math.cos(a), r * math.sin(a), z_low + lift))
            uvs.append((0.5 + 0.5 * r / ri * math.cos(a), 0.5 + 0.5 * r / ri * math.sin(a)))
    for j in range(seg):
        faces.append((0, 1 + j, 1 + (j + 1) % seg))
    for i in range(rings - 1):
        for j in range(seg):
            a = 1 + i * seg + j
            b = 1 + i * seg + (j + 1) % seg
            faces.append((a, a + seg, b + seg, b))
    surf = L.mesh_obj("water_surface", verts, faces, uvs, w)
    L.level_shape(surf, lambda co: Vector((co.x, co.y, co.z + (z_full - z_low))))
    m = L.pbr("LIQUID_water", base=(0.88, 0.93, 0.95), rough=0.02, transmission=1.0, ior=1.33,
              extras=dict(thickness=0.05, attenuation_color=[0.78, 0.86, 0.84], attenuation_distance=0.25, boil=1))
    L.set_mat(surf, m)
    return w


# ======================================================================== STEW (superseded by SPEC §18; kept for reference)
def build_stew(pot_root, ri, z):
    """Stew surface (LIQUID_stew, animated in props.js) + floating vegetable chunks."""
    stew = L.empty("prop_stew", (0, 0, z), pot_root)
    stew["radius"] = ri
    rings, seg = 36, 128
    verts, uvs, faces = [(0, 0, 0)], [(0.5, 0.5)], []
    for i in range(1, rings + 1):
        t = i / rings
        r = ri * (t ** 0.85) - 0.00015
        lift = 0.0028 * T.smoothstep(0.9, 1.0, t)  # meniscus climbing the wall
        for j in range(seg):
            a = 2 * math.pi * j / seg
            verts.append((r * math.cos(a), r * math.sin(a), lift))
            uvs.append((0.5 + 0.5 * r / ri * math.cos(a), 0.5 + 0.5 * r / ri * math.sin(a)))
    for j in range(seg):
        faces.append((0, 1 + j, 1 + (j + 1) % seg))
    for i in range(rings - 1):
        for j in range(seg):
            a = 1 + i * seg + j
            b = 1 + i * seg + (j + 1) % seg
            faces.append((a, a + seg, b + seg, b))
    surf = L.mesh_obj("stew_surface", verts, faces, uvs, stew)
    Wt = L.res(1024)
    u, v = T.grid(Wt, Wt)
    x, y = (u - 0.5) * 2 * ri, (v - 0.5) * 2 * ri
    rr = np.sqrt(x * x + y * y) / ri
    n1 = T.fbm(u, v, 6, 6, 5, seed=71)
    n2 = T.fbm(u, v, 30, 30, 4, seed=72)
    # sauce colour: deep tomato with olive-oil pools catching light
    col = T.ramp(np.clip(0.5 + 0.5 * n1, 0, 1), [(0, "#3a0a03"), (0.45, "#5e1606"), (0.75, "#7a240a"), (1, "#8e3810")])
    oil = T.smoothstep(0.35, 0.6, T.fbm(u, v, 9, 9, 4, seed=73) + 0.15 * n2)
    col = T.lerp(col, T.srgb("#9a4a0e"), oil * 0.45)
    # herb flecks and pepper
    fl = T.worley(u, v, 140, 140, seed=74)
    flecks = (fl[0] < 0.12) & (fl[2] > 0.82)
    col = np.where(flecks[..., None], T.srgb("#2f3a12"), col)
    pep = (fl[0] < 0.07) & (fl[2] < 0.06)
    col = np.where(pep[..., None], T.srgb("#140c08"), col)
    col = T.lerp(col, T.srgb("#4a1004"), T.smoothstep(0.85, 1.0, rr) * 0.6)
    h = n2 * 0.00012 + n1 * 0.0005
    nrm = T.height_to_normal(h, 2 * ri / Wt, 2 * ri / Wt, wrap_u=False)
    rough = np.clip(0.3 - 0.16 * oil + 0.1 * (flecks), 0.06, 1)
    m = L.pbr("LIQUID_stew", base=col, rough=rough, normal=nrm, spec=0.6,
              extras=dict(sss=[0.7, 0.12, 0.03], sss_strength=0.6))
    L.set_mat(surf, m)
    build_chunks(stew, ri)
    return stew


def veg_mats():
    if "veg" in _mcache:
        return _mcache["veg"]
    mk = lambda n, c, r, sss, **kw: L.pbr(n, base=T.srgb(c), rough=r, coat=0.6, coat_rough=0.2, extras=dict(sss=list(T.srgb(sss)), sss_strength=0.7), **kw)
    d = dict(
        zskin=mk("FOOD_chunk_zucchini_skin", "#1a3008", 0.25, "#3d6a1c"),
        zflesh=mk("FOOD_chunk_zucchini_flesh", "#8c6a2e", 0.18, "#b08040"),
        egg_skin=mk("FOOD_chunk_eggplant_skin", "#170814", 0.15, "#3b1238"),
        egg_flesh=mk("FOOD_chunk_eggplant_flesh", "#5e3418", 0.22, "#8a5028"),
        red=mk("FOOD_chunk_pepper_red", "#7a0e04", 0.15, "#c02008"),
        yellow=mk("FOOD_chunk_pepper_yellow", "#b06a06", 0.15, "#e09020"),
        onion=mk("FOOD_chunk_onion", "#9a6a3a", 0.2, "#d0a070"),
        tomato=mk("FOOD_chunk_tomato", "#6e1004", 0.2, "#c02008"),
        basil=mk("FOOD_chunk_basil", "#22400c", 0.3, "#4a7a1c"),
    )
    _mcache["veg"] = d
    return d


def build_chunks(stew, ri):
    """Dense ratatouille: irregular diced vegetables, mostly submerged, coated in sauce."""
    rnd = random.Random(7)
    M = veg_mats()
    placed = []
    kinds = [("zuc", 0.3), ("egg", 0.25), ("red", 0.15), ("yellow", 0.1), ("tom", 0.1), ("onion", 0.1)]
    k = 0
    tries = 0
    while k < 110 and tries < 6000:
        tries += 1
        kind = rnd.choices([a_ for a_, _ in kinds], [w for _, w in kinds])[0]
        sz = rnd.uniform(0.0095, 0.0145)
        r = (ri - 0.008) * math.sqrt(rnd.random())
        a = rnd.random() * 2 * math.pi
        p = (r * math.cos(a), r * math.sin(a))
        if any(math.dist(p, q) < (sz + qs) * 0.42 for q, qs in placed):
            continue
        placed.append((p, sz))
        if kind in ("red", "yellow", "onion"):
            ob = L.box(f"chunk_{k}", sz * rnd.uniform(1.1, 1.8), sz * rnd.uniform(0.7, 1.0), 0.0028 if kind != "onion" else 0.0022, bevel=0.0009, segs=2, parent=stew)
            bend = rnd.uniform(-60, 60)
            for v_ in ob.data.vertices:
                v_.co.z += bend * v_.co.x * v_.co.x
        else:
            ob = L.box(f"chunk_{k}", sz, sz * rnd.uniform(0.8, 1.0), sz * rnd.uniform(0.65, 0.9), bevel=0.0024, segs=3, parent=stew)
        ph = rnd.random() * 10
        for v_ in ob.data.vertices:
            c = v_.co
            v_.co = c * (1 + 0.1 * math.sin(c.x * 600 + ph) * math.cos(c.y * 500 + ph) + 0.07 * math.sin(c.z * 700 + ph * 2))
        if kind == "zuc":
            L.mat_by_faces(ob, [M["zflesh"], M["zskin"]], lambda i_, c, n: 1 if n.x > 0.6 else 0)
        elif kind == "egg":
            L.mat_by_faces(ob, [M["egg_flesh"], M["egg_skin"]], lambda i_, c, n: 1 if n.x > 0.6 else 0)
        else:
            L.set_mat(ob, M[{"red": "red", "yellow": "yellow", "tom": "tomato", "onion": "onion"}[kind]])
        ob.rotation_euler = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.random() * 6.28)
        depth = sz * rnd.uniform(0.15, 0.45) if kind not in ("red", "yellow", "onion") else rnd.uniform(-0.0005, 0.0015)
        ob.location = (p[0], p[1], -depth)
        k += 1
    # basil chiffonade and thyme leaves on top
    for i in range(10):
        r = (ri - 0.015) * math.sqrt(rnd.random())
        a = rnd.random() * 2 * math.pi
        path = [(0.012 * (t - 0.5), 0.002 * math.sin(t * 6), 0.0006 * math.sin(t * 9)) for t in np.linspace(0, 1, 12)]
        ob, _ = L.sweep(f"chunk_{k}", path, lambda t: (0.0022, 0.0004), seg=6, parent=stew)
        L.set_mat(ob, M["basil"])
        ob.rotation_euler = (0, 0, rnd.random() * 6.28)
        ob.location = (r * math.cos(a), r * math.sin(a), 0.0035)
        k += 1


# ======================================================================== SPOON
def spoon_surface(name, parent, length=0.27, bowl_len=0.066, bowl_w=0.046, hw=0.0072, ht=0.0058, dish=0.0075, th=0.0042, ns=120, nt=32):
    """Parametric wooden spoon along +X from handle end (x=0) to bowl tip (x=length). Returns obj, meta."""
    rings = []
    vs = []
    for i in range(ns + 1):
        s = i / ns
        x = s * length
        # end cap rounding at the handle end
        e = math.sqrt(max(0.0, 1 - (max(0, 0.012 - x) / 0.012) ** 2))
        bs = (x - (length - bowl_len)) / bowl_len  # 0..1 over bowl
        bowl_t = T.smoothstep(-0.35, 0.15, bs)
        # handle widens slightly toward the end (paddle), narrows at the neck
        neck = 1 - 0.32 * math.exp(-((bs + 0.12) / 0.16) ** 2)
        hwx = hw * (1.0 + 0.25 * (1 - s) ** 2) * neck
        bb = max(0.0, min(1.0, bs))
        bowl_shape = math.sqrt(max(0.0, 1 - ((bb - 0.48) / 0.52) ** 2)) if bs > -0.0 else 0
        wx = hwx * (1 - bowl_t) + (bowl_w / 2) * bowl_shape * bowl_t
        if bs >= 1:
            wx = 0
        wx = max(wx * e, 1e-5)
        tx = (ht * (1 - bowl_t) + th * bowl_t) * e
        tx = max(tx * (1 if bs < 0.97 else math.sqrt(max(0, (1 - bs) / 0.03))), 1e-5)
        d = dish * bowl_shape * bowl_t
        # gentle lengthwise bend: bowl drops below handle line
        zc = -0.006 * T.smoothstep(-0.6, 0.2, bs) + 0.003 * math.sin(math.pi * s)
        ring = []
        for j in range(nt):
            a = 2 * math.pi * j / nt
            c, sn = math.cos(a), math.sin(a)
            yy = wx * c
            q = (yy / wx) if wx > 1e-6 else 0
            centre = -d * (1 - q * q) + d * 0.35
            zz = zc + centre + 0.5 * tx * sn
            ring.append((x, yy, zz))
        rings.append(ring)
        vs.append(x)
    ob, meta = L.loft(name, rings, parent, uv_v=vs)
    return ob, dict(length=length, bowl_len=bowl_len)


def wood_mat(name, w, h, size_u, size_v, tone, seed, stain=None, ring=0.0018, rough=(0.45, 0.65), along="v", coat=0.0, extras=None):
    """Generic long-grain wood material on a (size_u x size_v metre) UV rectangle."""
    u, v = T.grid(w, h)
    U, V = u * size_u, v * size_v
    col, hgt, late = wood_grain(U, V, size_u, size_v, seed=seed, ring_m=ring, tone=tone, along=along)
    pores = T.worley(u, v, size_u / 0.0006 if along == "v" else size_u / 0.004, size_v / 0.004 if along == "v" else size_v / 0.0006, seed=seed + 3)[0]
    hgt -= T.smoothstep(0.25, 0.0, pores) * 0.00001
    rgh = rough[0] + (rough[1] - rough[0]) * np.clip(late + 0.3 * T.fbm(u, v, 8, 8, 3, seed=seed + 4), 0, 1)
    if stain is not None:
        col, rgh, hgt = stain(u, v, col, rgh, hgt)
    nrm = T.height_to_normal(hgt, size_u / w, size_v / h, wrap_u=False)
    return L.pbr(name, base=col, rough=np.clip(rgh, 0.05, 1), normal=nrm, coat=coat, extras=extras)


def build_spoon():
    root = L.empty("dyn_spoon", (0, 0, 0))
    length = 0.17
    ob, meta = spoon_surface("spoon", root, length=length, bowl_len=0.048, bowl_w=0.034, hw=0.0055, ht=0.0048, dish=0.0055, th=0.0036)
    # UV v is metric x along spoon (0..length); u around (0..1). Stain the bowl with tomato.
    bowl0 = length - meta["bowl_len"]

    def stain(u, v, col, rgh, hgt):
        x = v * length
        s = T.smoothstep(bowl0 - 0.02, bowl0 + 0.025, x + 0.008 * T.fbm(u, v, 8, 30, 4, seed=91))
        wet = T.smoothstep(bowl0 + 0.005, bowl0 + 0.03, x)
        col = T.lerp(col, col * T.srgb("#e0784a") * 1.3, s * 0.8)
        col = T.lerp(col, T.srgb("#7a2410"), wet * 0.55 * np.clip(0.6 + 0.5 * T.fbm(u, v, 10, 40, 4, seed=92), 0, 1))
        grime = T.smoothstep(0.08, 0.2, x) * T.smoothstep(0.2, 0.12, x) * 0.0
        rgh = rgh * (1 - 0.65 * wet) + 0.0
        hgt = hgt * (1 - 0.7 * wet)
        return col, rgh, hgt

    # u spans the cross-section perimeter (~2.2 cm), v the length
    m = wood_mat("WOOD_spoon_beech", L.res(256), L.res(1024), 0.024, length, ("#d6b08a", "#c49a70"), 101, stain=stain, ring=0.0007, rough=(0.5, 0.65), along="u")
    L.set_mat(ob, m)
    # grip at 0.07 m from the handle end; +Z toward the bowl; concave face +Y.
    g = length - 0.024 - 0.11  # grip so that grip -> bowl centre = 0.11 m
    ob.matrix_basis = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Translation((-g, 0, 0))
    L.bake_transform(ob)
    root["grip"] = "right hand at origin; +Z toward bowl (centre at z=0.11); concave face +Y; second hand at z=-0.04"
    L.empty("socket_hand_L", W(0, 0, -0.04), root)
    L.empty("socket_bowl", W(0, -0.004, 0.11), root)
    L.collider(root, "capsule", (0.012, 0.17), offset=(0, 0, 0.04), mass=0.02)
    return root


# ======================================================================== CRATE (stand_chef)
def build_crate():
    import props_layout as PL
    pr = PL.params("stand_chef")
    # top = wok rim - (reared paw height + a little): character v0.1 reared paw height 0.085 (+0.010)
    hy = round(pr.get("wok_rim_y", 1.032) - pr.get("paw_over_rim", 0.095) - COUNTER_Y, 4)
    sx, sz = 0.11, 0.15
    root = L.empty("stand_chef", W(CRATE["x"], COUNTER_Y, CRATE["z"]))
    root.rotation_euler = (0, 0, math.radians(CRATE["rot"]))
    parts = []
    rnd = random.Random(11)
    end_t, slat_t = 0.009, 0.004
    # Blender local: x = world x, y = -world z, z = up
    # end panels (solid) at +-y (world z ends)
    for sgn in (1, -1):
        p = L.box("end", sx, end_t, hy, bevel=0.0012, segs=2, loc=(0, sgn * (sz / 2 - end_t / 2), hy / 2))
        parts.append(("end", p))
    # side slats along y at +-x : two slats with a gap
    sh = 0.036
    for sgn in (1, -1):
        for k, zc in enumerate((hy * 0.3, hy * 0.72)):
            p = L.box("side", slat_t, sz - 2 * end_t + 0.002, min(0.014, hy * 0.38), bevel=0.0008, segs=2, loc=(sgn * (sx / 2 - slat_t / 2), 0, zc))
            parts.append(("side", p))
    # top slats (crate bottom, now top) along y, three with gaps
    tw = 0.03
    for k, xc in enumerate((-0.037, 0.0, 0.037)):
        p = L.box("top", tw, sz + 0.0, slat_t, bevel=0.0008, segs=2, loc=(xc, 0, hy - slat_t / 2 + 0.0))
        parts.append(("top", p))
    # corner posts inside
    for sx_ in (1, -1):
        for sy_ in (1, -1):
            p = L.box("post", 0.012, 0.012, hy - slat_t - 0.001, bevel=0.0008, segs=1, loc=(sx_ * (sx / 2 - slat_t - 0.006), sy_ * (sz / 2 - end_t - 0.006), (hy - slat_t) / 2))
            parts.append(("post", p))
    objs = []
    for i, (kind, p) in enumerate(parts):
        p.parent = root
        p.rotation_euler = (rnd.uniform(-0.004, 0.004), rnd.uniform(-0.004, 0.004), rnd.uniform(-0.006, 0.006))
        L.bake_transform(p)
        # grain along each part's long axis; per-part random UV offset so grain differs
        dims = [max(v.co[k] for v in p.data.vertices) - min(v.co[k] for v in p.data.vertices) for k in range(3)]
        L.box_uv(p, 1.0, long_axis=max(range(3), key=lambda k: dims[k]))
        uvl = p.data.uv_layers[0]
        ou, ov = rnd.random(), rnd.random()
        for d in uvl.data:
            d.uv = (d.uv[0] * 1.0 + ou, d.uv[1] + ov)
        objs.append(p)
    # nails: small dark heads on the end panels
    nails = []
    for sgn in (1, -1):
        for xc in (-0.037, 0.0, 0.037):
            n, _ = L.lathe("nail", [(0.0, 0.0006), (0.0012, 0.0004), (0.0013, 0.0)], seg=12)
            n.location = (xc, sgn * (sz / 2 - 0.002), hy + 0.0)
            nails.append(n)
        for zc in (hy * 0.3, hy * 0.72):
            for xs in (1, -1):
                n, _ = L.lathe("nail", [(0.0, 0.0006), (0.0012, 0.0004), (0.0013, 0.0)], seg=12)
                n.rotation_euler = (sgn * math.pi / 2 * -1, 0, 0)
                n.location = (xs * (sx / 2 - 0.004), sgn * (sz / 2), zc)
                nails.append(n)
    for n in nails:
        n.parent = root
        L.bake_transform(n)
    crate = L.join(objs, "crate")
    m = crate_mat()
    L.set_mat(crate, m)
    nail = L.join(nails, "crate_nails")
    L.set_mat(nail, L.pbr("MET_nail", base=T.srgb("#3a3430"), rough=0.6, metal=0.8))
    # stencil band on the visible end panel is in the wood material via UV-free mask (vertex colour later)
    # faded stencil on the end panel facing the room (Blender -y)
    import props_misc as PM
    st = PM.load_png("crate_stencil.png")
    if st is not None:
        dw, dh = 0.07, min(0.035, hy * 0.75)
        dec = L.mesh_obj("crate_stencil", [(-dw / 2, -sz / 2 - 0.0004, 0.004), (dw / 2, -sz / 2 - 0.0004, 0.004), (dw / 2, -sz / 2 - 0.0004, 0.004 + dh), (-dw / 2, -sz / 2 - 0.0004, 0.004 + dh)],
                         [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], root)
        a = PM.resize_nn(st, 256, 512)
        u, v = T.grid(512, 256)
        wear = T.smoothstep(0.15, 0.6, T.fbm(u, v, 12, 6, 5, seed=131) + 0.35) * T.smoothstep(0.0, 0.3, T.worley(u, v, 90, 45, seed=132)[0])
        alpha = a[..., 3] * wear * 0.85
        col = a[..., :3] ** 2.2
        L.set_mat(dec, L.pbr("PAINT_crate_stencil", base=col, alpha=alpha, rough=0.8))
    L.empty("socket_stand_top", (0.0, 0.0, hy), root)
    return root


def crate_mat():
    w = h = L.res(1024)
    size = 0.25

    def stain(u, v, col, rgh, hgt):
        dirt = T.fbm(u, v, 10, 10, 5, seed=121)
        col = col * (0.85 + 0.2 * dirt)[..., None]
        grey = T.smoothstep(0.1, 0.8, T.fbm(u, v, 4, 14, 4, seed=123))
        col = T.lerp(col, T.srgb("#9a8c78"), grey * 0.35)
        col = T.lerp(col, T.srgb("#5e4630"), T.smoothstep(0.45, 0.95, dirt) * 0.35)
        # saw marks: faint bands across grain
        saw = 0.5 + 0.5 * np.sin(v * size / 0.0035 * 2 * np.pi + 3 * T.fbm(u, v, 4, 4, 3, seed=122))
        hgt = hgt + saw * 0.000012
        rgh = rgh + 0.15
        return col, rgh, hgt

    return wood_mat("WOOD_crate_pine", w, h, size, size, ("#d2b384", "#b48d5c"), 111, stain=stain, ring=0.0024, rough=(0.6, 0.85), along="u")


# ======================================================================== registry
BUILDERS = {
    "pot": build_pot,
    "spoon": build_spoon,
    "crate": build_crate,
}
