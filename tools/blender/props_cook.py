"""Cookware and vessels for the §18 dish (tomato-and-egg noodles): wok with content states, ice bath,
colander, spider, ladle, serving bowls, compost bowl, sugar jar on twine, tool-rest sockets.
Placement comes from content/scene/props.json (props_layout)."""
import math
import random
import numpy as np
import bpy
from mathutils import Vector, Matrix, Euler
import props_lib as L
import props_tex as T
import props_layout as PL
from props_lib import W
from props_hero import _mcache, wood_mat, spoon_surface
from props_dress import glaze, simple, lathe_m

TOOL_AXIS = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))  # Blender +X -> glTF +Z


def steel_mat(name="MET_steel", rough=0.22, brushed=True, seed=0):
    key = ("steel", name)
    if key in _mcache:
        return _mcache[key]
    u, v = T.grid(L.res(512), L.res(512))
    b = T.fbm(u, v, 300 if brushed else 20, 4 if brushed else 20, 3, seed=3000 + seed)
    smudge = T.fbm(u, v, 8, 8, 4, seed=3001 + seed)
    col = T.ramp(np.clip(0.5 + 0.3 * b, 0, 1), [(0, "#9a9c9e"), (1, "#c6c8ca")])
    spots = T.worley(u, v, 30, 30, seed=3002 + seed)
    ws = T.smoothstep(0.1, 0.04, spots[0]) * (spots[2] > 0.75)
    rough_ = np.clip(rough + 0.06 * b + 0.1 * np.clip(smudge, 0, 1) + 0.15 * ws, 0.05, 1)
    m = L.pbr(name, base=col, rough=rough_, metal=1.0, normal=T.height_to_normal(b * 0.0000015, 0.3 / u.shape[1], 0.3 / u.shape[0]))
    _mcache[key] = m
    return m


# ================================================================== WOK (+ content states)
def build_wok():
    root = L.empty("prop_wok", (0, 0, 0))
    PL.place(root, "prop_wok")
    D = PL.params("prop_wok").get("diameter", 0.28)
    R, depth, fb = D / 2, 0.075, 0.055  # rim radius, depth, flat-bottom radius
    t = 0.0018
    outer = []
    for k in range(41):
        s = k / 40
        r = fb + (R - fb) * s
        z = depth * (1 - math.sqrt(max(0.0, 1 - s * s))) ** 1.0 if s > 0 else 0.0
        z = depth * (s ** 1.7)
        outer.append((r, z))
    outer = [(0.0, 0.0)] + outer
    rim = [(R + 0.0012, depth + 0.0008), (R + 0.0006, depth + 0.002), (R - 0.0015, depth + 0.0012)]
    inner = [(r - t * 1.2, z + t) for r, z in reversed(outer[1:])] + [(0.0, t)]
    prof = L.resample(outer + rim + inner, 0.004)
    lens = [0.0]
    for a, b in zip(prof, prof[1:]):
        lens.append(lens[-1] + math.dist(a, b))
    body, _ = L.lathe("wok_body", prof, seg=96, parent=root)
    # seasoned carbon steel: inside glossy black-brown oil patina, outside heat colours and bronze ring
    Wt, Ht = L.res(1024), L.res(512)
    u, v = T.grid(Wt, Ht)
    rr = np.interp(v * lens[-1], lens, [p[0] for p in prof])
    i_rim = len(outer)
    inside = v * lens[-1] > lens[i_rim]
    n = T.fbm(u, v, 10, 8, 5, seed=3101)
    n2 = T.fbm(u, v, 60, 30, 3, seed=3102)
    patina_in = T.ramp(np.clip(0.4 + 0.4 * n + 0.3 * (rr / R), 0, 1), [(0, "#0c0907"), (0.5, "#181210"), (0.8, "#2a2018"), (1, "#4a4038")])
    ring = T.smoothstep(0.55, 0.75, rr / R) * T.smoothstep(0.98, 0.8, rr / R)
    patina_out = T.ramp(np.clip(0.5 + 0.35 * n, 0, 1), [(0, "#1a1614"), (0.6, "#3a3230"), (1, "#5a5048")])
    patina_out = T.lerp(patina_out, T.srgb("#6a4a2a"), ring * 0.5)
    hot = T.smoothstep(0.6, 0.0, rr / R)
    patina_out = T.lerp(patina_out, T.srgb("#2a3448"), hot * 0.4 * np.clip(0.5 + n, 0, 1))
    col = np.where(inside[..., None], patina_in, patina_out)
    rust = T.smoothstep(0.08, 0.03, T.worley(u, v, 90, 40, seed=3103)[0]) * (~inside) * (T.fbm(u, v, 6, 6, 3, seed=3104) > 0.3)
    col = T.lerp(col, T.srgb("#6a3418"), rust * 0.6)
    rough = np.where(inside, 0.32 + 0.15 * np.clip(n2 + 0.3, 0, 1), 0.42 + 0.15 * n)
    metal = np.where(inside, 0.35, 0.7) * (1 - rust)
    h = n2 * 0.000004 + (~inside) * T.worley(u, v, 140, 70, seed=3105)[0] ** 2 * 0.00002
    L.set_mat(body, L.pbr("MET_wok_carbon_steel", base=col, rough=np.clip(rough, 0.05, 1), metal=np.clip(metal, 0, 1), normal=T.height_to_normal(h, 2 * math.pi * R / Wt, lens[-1] / Ht), coat=0.4, coat_rough=0.15))
    # long wooden handle on a steel socket (+x local), helper loop handle on the opposite side
    steel = steel_mat("MET_wok_fittings", 0.3, seed=1)
    sock, _ = L.sweep("wok_socket", [(R - 0.004, 0, depth - 0.008), (R + 0.045, 0, depth + 0.004)], lambda s: 0.0085 - 0.002 * s, seg=16, parent=root)
    L.set_mat(sock, steel)
    hp = L.resample([(R + 0.045, 0, depth + 0.004), (R + 0.16, 0, depth + 0.03), (R + 0.2, 0, depth + 0.036)], 0.006)
    hd, _ = L.sweep("wok_handle", hp, lambda s: 0.0115 - 0.001 * s + 0.002 * math.sin(math.pi * s), seg=20, parent=root)
    L.set_mat(hd, wood_mat("WOOD_wok_handle", L.res(256), L.res(512), 0.08, 0.2, ("#b88450", "#8a5a30"), 3111, ring=0.0012, rough=(0.45, 0.6), along="u"))
    loop = [(-R + 0.004, 0.02 * math.sin(a), depth - 0.004 + 0.012 * math.sin(a * 0.5)) for a in np.linspace(-math.pi / 2, math.pi / 2, 3)]
    loop = [(-R + 0.002, -0.022, depth - 0.006)] + [(-R - 0.03 * math.cos(a), 0.022 * math.sin(a), depth - 0.004) for a in np.linspace(-math.pi / 2, math.pi / 2, 14)] + [(-R + 0.002, 0.022, depth - 0.006)]
    lp, _ = L.sweep("wok_helper", loop, 0.0035, seg=10, parent=root)
    L.set_mat(lp, steel)
    # contents
    cont = L.empty("wok_contents", (0, 0, 0), root)
    oil = L.pbr("LIQUID_oil_film", base=T.srgb("#2a1804"), rough=0.04, coat=1.0, coat_rough=0.01, alpha=0.55)
    s_empty = L.state_group(cont, "empty")
    disc_prof = [(0.0, 0.0024), (fb * 1.25, 0.0025 + depth * (0.25 ** 1.7) * 0.0)]
    film, _ = L.lathe("wok_oil", [(0.0, t + 0.0004), (fb + 0.012, t + depth * (0.012 / (R - fb)) ** 1.7 + 0.0004)], seg=48, parent=s_empty)
    L.set_mat(film, oil)
    sauce_m = sauce_mat()
    zw2 = lambda r_: t + depth * (max(0.0, r_ - fb) / (R - fb)) ** 1.7

    def drape(o, cx, cy, lift=0.0):
        """Conform a baked piece to the wok's curved floor: each vertex rides the floor height under it
        (relative to the piece centre), so nothing pokes through the steel or floats off the wall."""
        for v_ in o.data.vertices:
            v_.co.z += zw2(math.hypot(v_.co.x, v_.co.y)) + lift

    # Portion as one centred mound (critic r4): pieces layer up a dome hm(r); in the saucy/final states a glossy
    # sauce dome (glaze) rises through the pile so the egg reads coated and partly buried, not sitting on a disc.
    STATES = {  # n_tom, n_egg, greens, mound height H, mound radius Rm, glaze height (fraction of H), egg scale
        "scramble": (0, 12, 0, 0.012, 0.062, 0.0, 1.22),
        "saucy": (15, 0, 0, 0.012, 0.066, 0.45, 1.0),
        "final": (13, 13, 40, 0.02, 0.068, 0.7, 1.1),
    }
    for st_name, (n_tom, n_egg, greens, H, Rm, glaze, es) in STATES.items():
        g = L.state_group(cont, st_name)
        f2, _ = L.lathe(f"wok_oil_{st_name}", [(0.0, t + 0.0004), (fb + 0.016, t + depth * (0.016 / (R - fb)) ** 1.7 + 0.0005)], seg=48, parent=g)
        L.set_mat(f2, oil)
        rnd = random.Random(sum(map(ord, st_name)))
        hm = lambda r_, H=H, Rm=Rm: H * max(0.0, 1 - (r_ / Rm) ** 2) ** 0.8
        if glaze:
            ph = [rnd.random() * 6 for _ in range(3)]
            Rg = Rm * (1.02 if st_name == "final" else 1.0)
            edge = lambda th: Rg * (1 + 0.08 * math.sin(3 * th + ph[0]) + 0.04 * math.sin(5 * th + ph[1]) + 0.02 * math.sin(11 * th + ph[2]))
            Hg = H * glaze
            prof = [(1.0, t + 0.0012), (0.95, t + 0.0036)] + [(rho, t + 0.0042 + Hg * (1 - (rho / 0.95) ** 2) ** 0.8) for rho in (0.85, 0.7, 0.55, 0.4, 0.25, 0.1, 0.0)]
            sp, _ = L.lathe(f"wok_sauce_{st_name}", prof, seg=160, parent=g, radial_fn=lambda th, tt, r, z: (r * (edge(th) - 1.0), 0.0))
            L.set_mat(sp, sauce_m)
        parts_t, parts_e, parts_g, parts_w = [], [], [], []

        def place(o, r, a, lift):
            o.location = (r * math.cos(a), r * math.sin(a), 0)
            L.bake_transform(o)
            drape(o, r * math.cos(a), r * math.sin(a), lift=lift)

        for k in range(n_egg):
            a = rnd.random() * 6.28
            r = Rm * 0.92 * math.sqrt(rnd.random())
            e = curd_fluffy(rnd)
            e.scale = (es, es, es * 0.95)
            e.rotation_euler = (rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), a)
            place(e, r, a, hm(r) * (rnd.uniform(0.35, 1.0) if st_name == "scramble" else rnd.uniform(0.2, 0.8)) + (0.0003 if st_name == "scramble" else 0.0))
            parts_e.append(e)
        for k in range(n_tom):
            a = rnd.random() * 6.28
            r = Rm * 0.9 * math.sqrt(rnd.random())
            w = tomato_chunk_soft(rnd)
            sc = rnd.uniform(0.7, 1.25)
            w.scale = (sc, sc * rnd.uniform(0.85, 1.1), sc * rnd.uniform(0.7, 1.0))
            w.rotation_euler = (rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), a + rnd.uniform(-1, 1))
            place(w, r, a, hm(r) * rnd.uniform(0.75, 1.25) + 0.001)
            parts_t.append(w)
        for k in range(greens):
            a = rnd.random() * 6.28
            r = Rm * 0.85 * math.sqrt(rnd.random())
            ringp = scallion_ring_thin(rnd)
            ringp.rotation_euler = (rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), a)
            place(ringp, r, a, hm(r) + 0.0095 + rnd.uniform(-0.002, 0.003))
            (parts_w if k % 4 == 0 else parts_g).append(ringp)
        for parts, nm, mk in ((parts_t, "tomato", lambda: cooked_tomato_mat()),
                              (parts_e, "egg", lambda: egg_curd_mat("FOOD_wok_egg_sauced" if st_name == "final" else "FOOD_wok_egg")),
                              (parts_g, "greens", lambda: simple("FOOD_scallion_green_ring", "#4ea030", 0.4, double_sided=True, extras=dict(sss=list(T.srgb("#6aba3a")), sss_strength=0.6))),
                              (parts_w, "whites", lambda: simple("FOOD_scallion_white_ring", "#e4ecc0", 0.35, double_sided=True, extras=dict(sss=list(T.srgb("#e0f0b0")), sss_strength=0.6)))):
            if not parts:
                continue
            j = L.join(parts, f"wok_{nm}_{st_name}")
            j.parent = g
            j.data.materials.clear()
            L.set_mat(j, mk())
    root["states"] = "wok_contents: state_empty (oil film), state_scramble, state_saucy, state_final"
    L.empty("socket_wok_center", (0, 0, t + 0.01), root)
    L.empty("socket_wok_rim", (-R - 0.003, 0, depth + 0.002), root)
    fl = L.empty("socket_flame", (0, 0, -0.011), root)
    fl["ring_radius"] = 0.038
    L.empty("socket_steam", (0, 0, t + 0.02), root)
    L.collider(root, "hull", (), mass=1.6)
    return root


def curd_piece(rnd):
    """A soft, puffy scrambled-egg clump: 2-3 noise-displaced blobs with folds (1.5-3 cm)."""
    blobs = []
    nb = rnd.choice((2, 3, 3))
    for k in range(nb):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=10, radius=1.0)
        o = bpy.context.active_object
        sx, sy, sz = rnd.uniform(0.008, 0.013), rnd.uniform(0.007, 0.011), rnd.uniform(0.0045, 0.007)
        ph = [rnd.random() * 10 for _ in range(4)]
        for v in o.data.vertices:
            c = v.co.copy()
            d = 1 + 0.18 * math.sin(c.x * 3.1 + ph[0]) * math.sin(c.y * 2.7 + ph[1]) + 0.1 * math.sin(c.z * 5 + c.x * 4 + ph[2])
            fold = 0.12 * max(0.0, math.sin(c.x * 6 + c.y * 3 + ph[3])) ** 3
            c = c * (d - fold)
            v.co = (c.x * sx, c.y * sy, c.z * sz)
        o.location = (rnd.uniform(-0.007, 0.007) * k, rnd.uniform(-0.006, 0.006) * k, sz * 0.6 + 0.002 * k)
        L.bake_transform(o)
        blobs.append(o)
    ob = L.join(blobs, "curd")
    ob.data.shade_smooth()
    return ob


def tomato_wedge_soft(rnd):
    """A peeled tomato wedge cooked down: a closed orange-segment shape, slumped and rounded."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=1.0)
    ob = bpy.context.active_object
    R = rnd.uniform(0.024, 0.03)
    ang = math.radians(rnd.uniform(40, 55))
    ph = rnd.random() * 6
    for v in ob.data.vertices:
        x, y, z = v.co
        phi = math.atan2(y, x)
        rxy = math.hypot(x, y)
        phi2 = phi * ang / (2 * math.pi)
        rr = R * rxy * (1 + 0.06 * math.sin(phi * 3 + ph))
        zz = z * R * 0.8
        zz *= 0.55 if zz > 0 else 0.45  # slumped
        v.co = (rr * math.cos(phi2) - R * 0.5, rr * math.sin(phi2) * 1.6, zz + R * 0.22)
    ob.data.shade_smooth()
    return ob


def curd_thick(rnd):
    """Thick, pillowy scrambled-egg curd (closed mesh): 3-5 cm across, 1-1.4 cm thick, soft folds,
    flat-ish browned underside, lacy frilled edge."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=14, radius=1.0)
    o = bpy.context.active_object
    sx, sy = rnd.uniform(0.016, 0.026), rnd.uniform(0.013, 0.02)
    sz = rnd.uniform(0.0075, 0.0095)
    ph = [rnd.random() * 10 for _ in range(6)]
    for v in o.data.vertices:
        c = v.co.copy()
        ang = math.atan2(c.y, c.x)
        lob = 1 + 0.16 * math.sin(3 * ang + ph[0]) + 0.08 * math.sin(7 * ang + ph[1])
        frill = 0.018 * math.sin(13 * ang + ph[2]) * (1 - abs(c.z)) ** 4
        fold = 0.35 * max(0.0, math.sin(c.x * 4 + c.y * 2.5 + ph[3])) ** 6 * max(0.0, c.z)
        z = c.z
        if z < 0:
            z *= 0.45  # flatter underside resting on the wok
        z = z * (1 - fold) + 0.12 * math.sin(c.x * 3 + ph[4]) * math.cos(c.y * 2.6 + ph[5])
        r = lob + frill
        v.co = (c.x * r * sx, c.y * r * sy, (z + 0.45) * sz)
    o.data.shade_smooth()
    return o


def egg_curd_mat(name):
    """Stylised scrambled egg: saturated yolk yellow kept darker than it looks (the AgX grade lifts and
    desaturates bright yellows toward cream), browned frilly underside, matte-fluffy (no clearcoat)."""
    key = ("curd", name)
    if key not in _mcache:
        u, v = T.grid(L.res(256), L.res(256))
        n = T.fbm(u, v, 10, 10, 4, seed=3121)
        base = T.ramp(np.clip(0.55 + 0.3 * n, 0, 1), [(0, "#f4ca00"), (0.55, "#fcd810"), (1, "#ffe240")])
        base = T.lerp(base, T.srgb("#ffe860"), T.smoothstep(0.75, 0.98, v) * 0.35)
        base = T.lerp(base, T.srgb("#c8801c"), T.smoothstep(0.36, 0.2, v) * np.clip(0.4 + 0.8 * n, 0, 1) * 0.6)
        if "sauced" in name:
            stain = T.smoothstep(0.45, 0.2, v) * np.clip(0.6 + 0.6 * T.fbm(u, v, 4, 4, 3, seed=3122), 0, 1)
            base = T.lerp(base, T.srgb("#e07a28"), stain * 0.55)  # tomato-stained lower edges
        h = T.fbm(u, v, 24, 24, 4, seed=3123)
        _mcache[key] = L.pbr(name, base=base, rough=0.58, normal=T.height_to_normal(h * 0.00012, 0.05 / u.shape[1], 0.05 / u.shape[0]),
                             extras=dict(sss=list(T.srgb("#ffc000")), sss_strength=0.35))
    return _mcache[key]


def cooked_tomato_mat():
    key = ("ctom",)
    if key not in _mcache:
        u, v = T.grid(L.res(256), L.res(256))
        n = T.fbm(u, v, 8, 8, 4, seed=3141)
        col = T.ramp(np.clip(0.5 + 0.4 * n, 0, 1), [(0, "#a8180a"), (0.5, "#c8280e"), (1, "#d84418")])
        pulp = T.smoothstep(0.05, 0.35, T.fbm(u, v, 3, 3, 3, seed=3143))  # skinless flesh patches
        col = T.lerp(col, T.srgb("#e0502c"), pulp * 0.6)
        gel = T.smoothstep(0.16, 0.05, T.worley(u, v, 6, 6, seed=3142)[0]) * pulp  # seed gel in the flesh
        col = T.lerp(col, T.srgb("#f0a030"), gel * 0.7)
        _mcache[key] = L.pbr("FOOD_wok_tomato_cooked", base=col, rough=0.34, coat=0.25, coat_rough=0.2,
                             normal=T.height_to_normal(n * 0.0001, 0.04 / u.shape[1], 0.04 / u.shape[0]),
                             extras=dict(sss=list(T.srgb("#ff3818")), sss_strength=1.0))
    return _mcache[key]


def tomato_chunk_soft(rnd):
    """Stewed tomato piece: a soft, slumped, tapered wedge-lump (no hard facets), 1.6-2.4 cm long."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=22, ring_count=11, radius=1.0)
    o = bpy.context.active_object
    lx, ly, lz = rnd.uniform(0.028, 0.036) / 2, rnd.uniform(0.018, 0.024) / 2, rnd.uniform(0.011, 0.014) / 2
    ph = [rnd.random() * 10 for _ in range(4)]
    for v in o.data.vertices:
        x, y, z = v.co
        taper = 1.0 - 0.22 * (x + 1) / 2  # wedge: one end thinner
        d = 1 + 0.16 * math.sin(x * 4 + ph[0]) * math.sin(y * 3.5 + ph[1]) + 0.09 * math.sin(z * 6 + x * 5 + ph[2]) + 0.05 * math.sin(x * 11 + y * 9 + ph[3])
        z2 = z * (0.5 if z < 0 else 1.0) - 0.12 * x * x  # slumped: flat bottom, sagging ends
        sag = 0.25 * max(0.0, math.sin(y * 2.2 + ph[3])) * max(0.0, z)  # soft dent where it collapsed
        v.co = (x * lx * d, y * ly * d * taper, ((z2 - sag) * taper + 0.55) * lz * d)
    o.data.shade_smooth()
    return o


def curd_fluffy(rnd):
    """Puffy, ragged scrambled-egg curd (gently stylised to sit with the low-poly rats): a flat folded
    base sheet plus 2-4 overlapping puffs, high-frequency lumpy displacement and a frilled edge."""
    blobs = []
    base = curd_thick(rnd)
    blobs.append(base)
    sx = max(v.co.x for v in base.data.vertices)
    for k in range(rnd.choice((2, 3, 3, 4))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1.0)
        o = bpy.context.active_object
        rr = rnd.uniform(0.007, 0.012)
        ph = [rnd.random() * 10 for _ in range(4)]
        for v in o.data.vertices:
            c = v.co.copy()
            d = 1 + 0.14 * math.sin(c.x * 5 + ph[0]) * math.sin(c.y * 4.3 + ph[1]) + 0.08 * math.sin(c.z * 7 + c.x * 6 + ph[2])
            v.co = (c.x * rr * d * 1.25, c.y * rr * d, max(c.z, -0.3) * rr * d * 0.75)
        o.location = (rnd.uniform(-0.6, 0.6) * sx, rnd.uniform(-0.5, 0.5) * sx * 0.7, 0.0055 + rnd.uniform(0, 0.003))
        o.rotation_euler = (0, 0, rnd.random() * 6.28)
        L.bake_transform(o)
        blobs.append(o)
    ob = L.join(blobs, "curd")
    ob.data.shade_smooth()
    return ob


def scallion_ring_thin(rnd):
    """A 2.5 mm slice of scallion green: thin hollow ring, slightly oval."""
    ro = rnd.uniform(0.0032, 0.0042)
    ri = ro - 0.0005
    hh = 0.0009
    ring, _ = L.lathe("scal", [(ri, -hh), (ro, -hh), (ro, hh), (ri, hh), (ri, -hh)], seg=24, smooth=True)
    for v in ring.data.vertices:
        v.co.x *= 1.15
    return ring


def sauce_mat():
    key = ("sauce",)
    if key not in _mcache:
        u, v = T.grid(L.res(512), L.res(512))
        n = T.fbm(u, v, 8, 8, 5, seed=3131) * 0.5
        oil = T.smoothstep(0.35, 0.6, T.fbm(u, v, 12, 12, 4, seed=3132))
        col = T.ramp(np.clip(0.5 + 0.45 * n, 0, 1), [(0, "#a8240e"), (0.5, "#c0341a"), (1, "#d04422")])
        col = T.lerp(col, T.srgb("#e07030"), oil * 0.2)
        seeds = T.worley(u, v, 60, 60, seed=3133)
        sd = T.smoothstep(0.12, 0.05, seeds[0]) * (seeds[2] > 0.7)
        col = T.lerp(col, T.srgb("#c87a40"), sd * 0.25)
        _mcache[key] = L.pbr("FOOD_tomato_sauce", base=col, rough=np.clip(0.16 - 0.1 * oil, 0.04, 1), coat=0.8, coat_rough=0.05, normal=T.height_to_normal(n * 0.0003, 0.2 / u.shape[1], 0.2 / u.shape[0], wrap_u=False),
                             extras=dict(sss=list(T.srgb("#e03010")), sss_strength=0.7))
    return _mcache[key]


# ================================================================== ICE BATH
def build_ice_bath():
    root = L.empty("prop_ice_bath", (0, 0, 0))
    PL.place(root, "prop_ice_bath")
    st = steel_mat("MET_bowl_steel", 0.18, brushed=False, seed=2)
    R, H = 0.1, 0.075
    prof = L.fillet([(0.0, 0.0), (0.06, 0.0), (0.085, 0.012), (R, H - 0.004), (R + 0.004, H), (R + 0.0025, H + 0.0015), (R - 0.0015, H - 0.002), (0.083, 0.0135), (0.058, 0.0012), (0.0, 0.0012)],
                    [0, 0.02, 0.03, 0.004, 0.001, 0.001, 0.004, 0.03, 0.02, 0], 6)
    lathe_m("ice_bowl", prof, st, root, step=0.003, seg=72)
    water = L.pbr("LIQUID_water", base=(0.9, 0.95, 1.0), rough=0.03, transmission=1.0, ior=1.33, extras=dict(thickness=0.03, attenuation_color=[0.8, 0.92, 0.95], attenuation_distance=0.3))
    lathe_m("ice_water", [(0.0, 0.0015), (0.058, 0.0016), (0.083, 0.0137), (0.094, 0.05), (0.0, 0.05)], water, root, step=0.004, seg=64)
    ui, vi = T.grid(L.res(128), L.res(128))
    cloud = T.fbm(ui, vi, 6, 6, 4, seed=3401)
    ice = L.pbr("ICE_cubes", base=T.lerp(T.srgb("#9fb4be"), T.srgb("#e8f2f6"), np.clip(0.5 + 0.6 * cloud, 0, 1)), rough=0.08, coat=1.0, coat_rough=0.02, alpha=0.85,
                normal=T.height_to_normal(cloud * 0.0002, 0.03 / 128, 0.03 / 128))
    rnd = random.Random(41)
    cubes = []
    for k in range(9):
        a = rnd.random() * 6.28
        r = 0.065 * math.sqrt(rnd.random())
        s = rnd.uniform(0.018, 0.024)
        c = L.box("ice", s, s * rnd.uniform(0.85, 1.0), s * rnd.uniform(0.8, 1.0), bevel=0.004, segs=3, loc=(r * math.cos(a), r * math.sin(a), 0.05 - s * 0.3))
        c.rotation_euler = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), a)
        L.bake_transform(c)
        cubes.append(c)
    cj = L.join(cubes, "ice_cubes")
    cj.parent = root
    L.set_mat(cj, ice)
    L.empty("socket_ice_bath", (0, 0, 0.045), root)
    return root


# ================================================================== COLANDER
def build_colander():
    root = L.empty("prop_colander", (0, 0, 0))
    PL.place(root, "prop_colander")
    R, H = 0.11, 0.085
    prof = L.fillet([(0.0, 0.012), (0.07, 0.014), (0.1, 0.045), (R, H - 0.003), (R + 0.006, H), (R + 0.004, H + 0.0015), (R - 0.001, H - 0.002), (0.099, 0.046), (0.069, 0.0152), (0.0, 0.0132)],
                    [0, 0.03, 0.03, 0.004, 0.001, 0.001, 0.004, 0.03, 0.03, 0], 6)
    prof = L.resample(prof, 0.003)
    lens = [0.0]
    for a, b in zip(prof, prof[1:]):
        lens.append(lens[-1] + math.dist(a, b))
    body, _ = L.lathe("colander_body", prof, seg=96, parent=root)
    Wt, Ht = L.res(1024), L.res(512)
    u, v = T.grid(Wt, Ht)
    zz = np.interp(v * lens[-1], lens, [p[1] for p in prof])
    # perforations: a lattice of round holes over the bowl (not on the rim band)
    C = 2 * math.pi * 0.09
    f1 = T.worley(u, v, C / 0.008, lens[-1] / 0.008, seed=3201, jitter=0.0)[0]
    holes = (f1 < 0.18) & (zz < H - 0.012) & (zz > 0.016)
    alpha = np.where(holes, 0.0, 1.0).astype(np.float32)
    st = steel_mat("MET_colander", 0.2, brushed=False, seed=3)
    col = T.ramp(np.clip(0.5 + 0.3 * T.fbm(u, v, 20, 10, 3, seed=3202), 0, 1), [(0, "#a0a2a4"), (1, "#cfd1d3")])
    L.set_mat(body, L.pbr("MET_colander_perforated", base=col, alpha=alpha, alpha_clip=0.5, rough=0.2, metal=1.0, double_sided=True))
    # foot ring and two loop handles
    lathe_m("colander_foot", L.fillet([(0.05, 0.0), (0.056, 0.0), (0.06, 0.013), (0.055, 0.013), (0.05, 0.0)], 0.001, 2), st, root, seg=64)
    for sx in (1, -1):
        hp = [(sx * (R - 0.002), -0.025, H - 0.01)] + [(sx * (R + 0.02 * math.cos(a) * 0 + 0.018 * math.sin(a)), 0.025 * -math.cos(a), H - 0.006) for a in np.linspace(0, math.pi, 12)] + [(sx * (R - 0.002), 0.025, H - 0.01)]
        h, _ = L.sweep("colander_handle", hp, 0.003, seg=10, parent=root)
        L.set_mat(h, st)
    L.empty("socket_colander", (0, 0, 0.03), root)
    return root


# ================================================================== SPIDER, LADLE (dyn)
def build_spider():
    root = L.empty("dyn_spider", (0, 0, 0))
    # basket: wire dish 28 mm deep (alpha-masked mesh) radius 0.055 at +X end of a 0.26 handle; built along +X then re-axed
    Rb = 0.05
    L_h = 0.2
    prof = [(0.0, -0.028), (Rb * 0.45, -0.025), (Rb * 0.8, -0.014), (Rb, 0.0)]  # 28 mm deep (animation: 25-30 mm)
    prof = L.resample(prof, 0.002)
    bask, _ = L.lathe("spider_basket", prof, seg=64)
    bask.location = (L_h + Rb, 0, 0)
    L.bake_transform(bask)
    u, v = T.grid(L.res(512), L.res(128))
    spiral = np.abs(((v * 7 + u * 0) % 1.0) - 0.5) < 0.1
    spokes = np.abs(((u * 24) % 1.0) - 0.5) < 0.12
    alpha = np.where(spiral | spokes, 1.0, 0.0).astype(np.float32)
    brass = simple("MET_spider_wire", "#b89050", 0.35, 1.0)
    L.set_mat(bask, L.pbr("MET_spider_mesh", base=np.full(u.shape + (3,), 0.75, np.float32) * T.srgb("#c8a060"), alpha=alpha, alpha_clip=0.5, rough=0.35, metal=1.0, double_sided=True))
    rim, _ = L.lathe("spider_rim", [(Rb, -0.0008), (Rb + 0.0016, 0.0), (Rb, 0.0008), (Rb - 0.0016, 0.0), (Rb, -0.0008)], seg=48)
    rim.location = (L_h + Rb, 0, 0)
    L.bake_transform(rim)
    L.set_mat(rim, brass)
    wire, _ = L.sweep("spider_shank", [(L_h - 0.04, 0, 0.0), (L_h + 0.002, 0, 0.0)], 0.0016, seg=8)
    L.set_mat(wire, brass)
    hd, _ = L.sweep("spider_handle", [(0.0, 0, 0), (L_h - 0.035, 0, 0)], lambda s: 0.0065 - 0.0015 * s, seg=16)
    L.set_mat(hd, wood_mat("WOOD_bamboo_handle", L.res(128), L.res(512), 0.04, 0.2, ("#d8b078", "#b89058"), 3211, ring=0.0008, rough=(0.35, 0.5), along="u"))
    grip = Vector((0.06, 0, 0))
    for o in (bask, rim, wire, hd):
        o.parent = root
        o.matrix_basis = TOOL_AXIS @ Matrix.Translation(-grip)
        L.bake_transform(o)
    root["grip"] = "right hand at origin on the bamboo handle; basket at +Z; basket concave side +Y"
    L.empty("socket_hand_L", W(0, 0, -0.045), root)
    L.empty("socket_basket", W(0, -0.024, L_h + Rb - 0.06), root)  # basket floor
    L.collider(root, "capsule", (0.007, 0.26), offset=(0, 0, 0.1), mass=0.07)
    return root


def build_ladle():
    root = L.empty("dyn_ladle", (0, 0, 0))
    st = steel_mat("MET_ladle", 0.18, seed=4)
    Lh = 0.2
    cup, _ = L.lathe("ladle_cup", L.fillet([(0.0, -0.028), (0.03, -0.022), (0.038, 0.0), (0.0385, 0.001), (0.0365, 0.0), (0.0285, -0.021), (0.0, -0.0265)], [0, 0.02, 0.003, 0.0005, 0.003, 0.02, 0], 6), seg=48)
    cup.location = (Lh + 0.036, 0, 0)
    L.bake_transform(cup)
    path = [(Lh + 0.0, 0, 0.0), (Lh - 0.02, 0, 0.02), (Lh - 0.05, 0, 0.045), (0.0, 0, 0.06)]
    hd, _ = L.sweep("ladle_handle", L.resample(path, 0.006), lambda s: (0.0045 + 0.002 * s, 0.0016), seg=12)
    for o in (cup, hd):
        L.set_mat(o, st)
    grip = Vector((0.04, 0, 0.058))
    for o in (cup, hd):
        o.parent = root
        o.matrix_basis = TOOL_AXIS @ Matrix.Translation(-grip)
        L.bake_transform(o)
    root["grip"] = "right hand at origin near the handle end; cup toward +Z and below (-Y)"
    L.empty("socket_hand_L", W(0, -0.004, 0.035), root)
    L.empty("socket_cup", W(0, -0.07, 0.2), root)
    L.collider(root, "capsule", (0.02, 0.22), offset=(0, -0.03, 0.1), mass=0.12)
    return root


# ================================================================== SERVING BOWLS, COMPOST, SUGAR, TOOL RESTS
def bowl_profile(R=0.075, H=0.065):
    return L.fillet([(0.0, 0.0), (0.03, 0.0), (0.032, 0.008), (0.05, 0.012), (R, H - 0.004), (R + 0.002, H), (R - 0.0015, H + 0.0005), (R - 0.004, H - 0.004), (0.047, 0.016), (0.0, 0.014)],
                    [0, 0.0015, 0.002, 0.03, 0.006, 0.0012, 0.0012, 0.006, 0.03, 0], 6)


def build_bowls():
    root = L.empty("prop_bowls", (0, 0, 0))
    PL.place(root, "prop_bowls")
    n = PL.params("prop_bowls").get("count", 4)
    gm = glaze("CERAMIC_noodle_bowl", "#e8e0d0", 0.25, speck=0.7, pool="#c8b898", seed=3301)
    band = glaze("CERAMIC_noodle_bowl_band", "#2a4a7a", 0.25, speck=0.2, seed=3302)
    for k in range(n):
        g = L.empty(f"bowl_{k}", (0, 0, k * 0.016), root)
        b, _ = lathe_m("noodle_bowl", bowl_profile(), gm, g, step=0.003, seg=72)
        L.mat_by_faces(b, [gm, band, simple("CERAMIC_raw", "#b8a890", 0.8)], lambda i, c, nn: 1 if 0.05 < c.z < 0.056 and math.hypot(c.x, c.y) > 0.065 else (2 if c.z < 0.002 else 0))
        L.empty("socket_bowl_contents", (0, 0, 0.02), g)
        L.collider(g, "hull", (), mass=0.35)
        g["movable"] = 1
    return root


def build_compost():
    root = L.empty("prop_compost", (0, 0, 0))
    PL.place(root, "prop_compost")
    gm = glaze("CERAMIC_compost_bowl", "#5a6a4a", 0.35, speck=0.6, pool="#3a4a30", seed=3311)
    prof = L.fillet([(0.0, 0.0), (0.05, 0.0), (0.055, 0.006), (0.085, 0.06), (0.088, 0.064), (0.085, 0.065), (0.081, 0.061), (0.052, 0.01), (0.0, 0.009)], [0, 0.003, 0.004, 0.005, 0.001, 0.001, 0.005, 0.008, 0], 5)
    lathe_m("compost_bowl", prof, gm, root, step=0.003, seg=64)
    # contents mound with a `level` morph: basis = thin layer, full = heaped to the rim
    mound, _ = L.lathe("compost_contents", [(0.0, 0.011), (0.05, 0.0105), (0.052, 0.012), (0.0, 0.0125)], seg=48, parent=root)
    def full(co):
        r = math.hypot(co.x, co.y)
        z = 0.062 - 0.012 * (r / 0.08) ** 2 if co.z > 0.0115 else co.z
        rr = r * (0.08 / 0.052) if r > 1e-6 else 0
        return Vector((co.x / r * rr if r > 1e-6 else 0, co.y / r * rr if r > 1e-6 else 0, z))
    L.level_shape(mound, full)
    u, v = T.grid(L.res(512), L.res(512))
    w = T.worley(u, v, 26, 26, seed=3312)
    kind = w[2]
    col = np.where((kind < 0.45)[..., None], T.srgb("#f0e6d4"), np.where((kind < 0.8)[..., None], T.srgb("#b8301a"), T.srgb("#5a7a2a")))
    col = col * (0.75 + 0.3 * T.smoothstep(0.0, 0.5, w[1] - w[0]))[..., None]
    L.set_mat(mound, L.pbr("FOOD_compost_mix", base=col, rough=0.5, normal=T.height_to_normal((w[1] - w[0]) * 0.0006, 0.1 / u.shape[1], 0.1 / u.shape[0], wrap_u=False)))
    L.empty("socket_compost_drop", (0, 0, 0.07), root)
    L.collider(root, "hull", (), mass=0.6)
    return root


def build_sugar():
    root = L.empty("prop_sugar_jar", (0, 0, 0))
    PL.place(root, "prop_sugar_jar")
    from props_misc import glass_mat
    R, H = 0.032, 0.085
    lathe_m("sugar_glass", L.fillet([(0.0, 0.0), (R - 0.003, 0.0), (R, 0.004), (R, H), (R - 0.0025, H), (R - 0.0025, 0.006), (0.0, 0.005)], [0, 0.002, 0, 0, 0, 0.002, 0], 4), glass_mat(), root, step=0.003, seg=48)
    sm = L.pbr("FOOD_sugar", base=T.srgb("#f6f2ea"), rough=0.45, spec=0.7, extras=dict(sss=[1, 1, 1], sss_strength=0.5))
    sug, _ = L.lathe("sugar_contents", [(0.0, 0.006), (R - 0.0028, 0.006), (R - 0.0028, 0.012), (0.0, 0.0125)], seg=32, parent=root)
    L.level_shape(sug, lambda co: Vector((co.x, co.y, 0.006 + (co.z - 0.006) * 9.5 if co.z > 0.0065 else co.z)) if co.z > 0.0065 else co)
    L.set_mat(sug, sm)
    lid = wood_mat("WOOD_sugar_lid", L.res(256), L.res(256), 0.08, 0.08, ("#c89a64", "#9c7040"), 3321, ring=0.002, rough=(0.45, 0.6), along="u")
    lathe_m("sugar_lid", L.fillet([(0.0, H + 0.012), (R + 0.002, H + 0.012), (R + 0.002, H + 0.002), (R - 0.004, H + 0.002), (R - 0.004, H - 0.008), (0.0, H - 0.008)], [0, 0.002, 0.001, 0, 0, 0], 3), lid, root, step=0.002, seg=48)
    # twine: a knotted loop on the lid knob and a coil running to the shelf edge
    twine = L.pbr("FABRIC_twine", base=T.srgb("#c8a878"), rough=0.9, sheen=0.6)
    loop = [(0.012 * math.cos(a), 0.004 * math.sin(a), H + 0.015 + 0.02 * (0.5 + 0.5 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 24)]
    lp, _ = L.sweep("twine_loop", loop, 0.0012, seg=6, parent=root, cap=False)
    L.set_mat(lp, twine)
    coil = [(0.05 + 0.012 * math.cos(a), 0.02 + 0.012 * math.sin(a), 0.0015 + 0.0024 * a / 6.28) for a in np.linspace(0, 6.28 * 3, 80)]
    cl, _ = L.sweep("twine_coil", coil, 0.0012, seg=6, parent=root)
    L.set_mat(cl, twine)
    L.empty("socket_jar_twine", (0, 0, H + 0.035), root)  # the rope anchor itself is the environment's socket_rope_anchor
    L.collider(root, "capsule", (R, H), offset=(0, H / 2, 0), mass=0.35)
    root["movable"] = 1
    return root


def build_tool_rests():
    """Sockets for where loose tools rest when not held (the director reads these)."""
    root = L.empty("prop_tool_rests", (0, 0, 0))
    for k, p in PL.params("prop_tool_rests").items():
        L.empty(f"socket_rest_{k}", W(*p), root)
    return root


BUILDERS = {
    "wok": build_wok,
    "ice_bath": build_ice_bath,
    "colander": build_colander,
    "spider": build_spider,
    "ladle": build_ladle,
    "bowls": build_bowls,
    "compost": build_compost,
    "sugar": build_sugar,
    "tool_rests": build_tool_rests,
}
