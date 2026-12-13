"""Eggs unit (SPEC §18): egg (whole / cracked states), shell halves, 12-cell pulp carton,
egg bowl (raw / beaten states with a `level` morph), table + cooking chopsticks, scrambled egg.

Sizes come from docs/facts/props_eggs.json; notes in docs/agent-notes/props-eggs.md.
Everything is modelled in Blender Z-up; W() converts SPEC world coords. dyn_* at the origin.
Debug: env EGGS_ONLY_STATE=<name> builds a state group with only that state (lab screenshots only).
"""
import math
import os
import random
import numpy as np
import bmesh
import bpy
from mathutils import Vector, Matrix
import props_lib as L
import props_tex as T
from props_lib import W

# ------------------------------------------------------------------ data (edit here, rebuild)
PLACE = {
    "egg_carton": dict(pos=(2.30, 1.10, -0.25), yaw_deg=0.0, lid_open_deg=105.0,
                       eggs=[(0, 0), (0, 1), (1, 0), (1, 1), (2, 1), (3, 0)]),  # (column 0..5, row 0 front/1 back)
    "egg_bowl": dict(pos=(0.42, 0.92, -0.25), yaw_deg=0.0),
}
EGG = dict(L=0.057, B=0.044, w=0.0026, mass=0.058, shell=0.00032)
EGG_TINTS = {"a": "#c27a45", "b": "#cf9560", "c": "#b56d3c"}   # shell base colours (sRGB)
CARTON = dict(pitch=0.048, cols=6, rows=2, z_top=0.034, flange=0.006, lid_h=0.036, mass=0.065)
BOWL = dict(rim_r=0.078, height=0.068, fill_ml=200.0)
SPAN = 0.17           # planar uv span (m) of bowl contents textures
CHOP = dict(table=dict(L=0.230, top=0.0065, tip=0.0024, grip=0.075),
            cooking=dict(L=0.360, top=0.0080, tip=0.0030, grip=0.110))
WOK_R = 0.168          # sphere radius of a 28 cm wok bowl (facts)
SCRAMBLE = dict(across=0.12, mass=0.19, seed=11, count=20)

TOOL_AXIS = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))  # Blender +X -> glTF +Z
_mc = {}
ONLY_STATE = os.environ.get("EGGS_ONLY_STATE")


def _keep_state(name):
    return ONLY_STATE is None or ONLY_STATE == name


def lathe(name, prof, seg=48, parent=None, radial_fn=None):
    """Exact-resolution lathe (props_lib.lathe now decimates profiles < 4 mm apart and scales seg by
    SEG_K; egg-scale food needs every profile point). Same UV layout: u = angle, v = arc fraction."""
    prof = [(max(r, 1e-5), z) for r, z in prof]
    n = len(prof)
    lens = [0.0]
    for a, b in zip(prof, prof[1:]):
        lens.append(lens[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    Lt = lens[-1]
    verts, uvs, faces = [], [], []
    for j in range(seg + 1):
        th = 2 * math.pi * j / seg
        c, s = math.cos(th), math.sin(th)
        for i, (r, z) in enumerate(prof):
            t = lens[i] / Lt
            dr = dz = 0.0
            if radial_fn:
                dr, dz = radial_fn(th, t, r, z)
            verts.append(((r + dr) * c, (r + dr) * s, z + dz))
            uvs.append((j / seg, t))
    for j in range(seg):
        for i in range(n - 1):
            a = j * n + i
            b = (j + 1) * n + i
            faces.append((a, b, b + 1, a + 1))
    ob = L.mesh_obj(name, verts, faces, uvs, parent)
    L.weld_seam(ob)
    return ob, dict(L=Lt, lens=lens)


# ------------------------------------------------------------------ small numpy helpers
def _hash3(ix, iy, iz, seed):
    h = (ix * 73856093) ^ (iy * 19349663) ^ (iz * 83492791) ^ (seed * 2654435761)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFFFF).astype(np.float32) / float(0xFFFFFF)


def vnoise3(P, freq, seed=0):
    """Value noise in 3D (P: (...,3) metres, freq: cycles per metre). ~[-1,1]."""
    X = P * freq
    i0 = np.floor(X).astype(np.int64)
    f = X - i0
    f = f * f * (3 - 2 * f)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
                out = out + w * _hash3(i0[..., 0] + dx, i0[..., 1] + dy, i0[..., 2] + dz, seed)
    return out * 2 - 1


def fbm3(P, freq, octaves=4, seed=0, gain=0.5):
    s, a, tot = 0, 1.0, 0
    for o in range(octaves):
        s = s + a * vnoise3(P, freq * 2.03 ** o, seed + 31 * o)
        tot += a
        a *= gain
    return s / tot


def normal_from_height(h, mu, mv):
    """mu may be an (H,1) array (metres per texel varies per row on a lathe). u wraps."""
    dhdu = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * mu)
    dhdv = np.gradient(h, axis=0) / mv
    n = np.stack([-dhdu, -dhdv, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def seg_dist(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    t = np.clip(((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy + 1e-18), 0, 1)
    return np.hypot(px - ax - t * vx, py - ay - t * vy)


# ======================================================================== EGG geometry
def egg_profile(n=28, L_=None, B_=None, w_=None):
    """Hugelschaffer egg, pointed end down (-z), blunt end up. Returns [(r,z)], z shifted so the
    solid's centre of mass is at z=0, plus the COM shift."""
    L_ = L_ or EGG["L"]
    B_ = B_ or EGG["B"]
    w_ = EGG["w"] if w_ is None else w_

    def r_of(x):
        return B_ / 2 * math.sqrt(max(0.0, (L_ * L_ - 4 * x * x) / (L_ * L_ + 8 * w_ * x + 4 * w_ * w_)))
    # centre of mass of the solid (x along the long axis, +x = pointed end)
    xs = np.linspace(-L_ / 2, L_ / 2, 2001)
    rs = np.array([r_of(x) for x in xs])
    zc = -float(np.sum(rs ** 2 * xs) / np.sum(rs ** 2))   # z = -x
    prof = []
    for i in range(n + 1):
        a = math.pi * i / n
        x = L_ / 2 * math.cos(a)        # i=0 -> pointed end (bottom)
        prof.append((r_of(x), -x - zc))
    return prof, zc


def egg_eval_factory(prof):
    """Returns f(t, theta, inset) -> Vector on the egg surface; t = arc-length fraction from the
    bottom pole, inset = inward offset along the normal (metres)."""
    P = np.array(prof)
    seg = np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1]))
    acc = np.concatenate([[0], np.cumsum(seg)])
    acc /= acc[-1]

    def rz(t):
        return float(np.interp(t, acc, P[:, 0])), float(np.interp(t, acc, P[:, 1]))

    def f(t, th, inset=0.0):
        t = min(max(t, 0.0), 1.0)
        r, z = rz(t)
        e = 1e-3
        r1, z1 = rz(max(0, t - e))
        r2, z2 = rz(min(1, t + e))
        dr, dz = r2 - r1, z2 - z1
        ln = math.hypot(dr, dz) or 1
        nr, nz = dz / ln, -dr / ln          # outward normal in (r,z)
        rr = max(r - nr * inset, 0.0)
        zz = z - nz * inset
        return Vector((rr * math.cos(th), rr * math.sin(th), zz))
    return f, acc


def _egg_tex(tint, seed, crack=None):
    """Shell textures on the lathe UV (u = angle, v = arc fraction from the bottom pole).
    Colour from 3D noise sampled on the actual surface (no pole pinching). crack: dict(u0, v0)."""
    prof, _ = egg_profile(120)
    Wt, Ht = L.res(1024), L.res(512)
    u, v = T.grid(Wt, Ht)
    P = np.array(prof)
    seg = np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1]))
    acc = np.concatenate([[0], np.cumsum(seg)])
    Larc = acc[-1]
    acc /= Larc
    r = np.interp(v, acc, P[:, 0])
    z = np.interp(v, acc, P[:, 1])
    th = u * 2 * np.pi
    X = np.stack([r * np.cos(th), r * np.sin(th), z], -1)
    base = T.srgb(tint)
    mott = fbm3(X, 70, 4, seed)                       # broad mottling ~1.5 cm
    fine = fbm3(X, 900, 3, seed + 5)                  # ~1 mm grain
    spk = vnoise3(X, 1500, seed + 9)                  # speckle field
    spk2 = vnoise3(X, 2600, seed + 13)
    lum = 1.0 + 0.11 * mott + 0.035 * fine
    col = base[None, None, :] * lum[..., None]
    # warmer, slightly darker belt; paler blunt pole (air-cell end) and pointed tip
    pole = T.smoothstep(0.80, 1.0, v) * 0.5 + T.smoothstep(0.12, 0.0, v) * 0.3
    col = T.lerp(col, np.minimum(base * 1.18 + 0.03, 1), pole * 0.5)
    dark = T.smoothstep(0.62, 0.8, spk) * (mott > -0.2)
    col = T.lerp(col, base * 0.72, dark * 0.35)
    light = T.smoothstep(0.7, 0.9, spk2)
    col = T.lerp(col, np.minimum(base * 1.2 + 0.04, 1), light * 0.3)
    # pores: tiny pits (height in metres), plus very gentle waviness
    pores = T.smoothstep(0.55, 0.85, vnoise3(X, 5200, seed + 21))
    hgt = -pores * 4e-6 + fine * 2.5e-6 + mott * 6e-6
    rough = np.clip(0.42 + 0.08 * mott + 0.10 * pores - 0.06 * light, 0.25, 0.75)
    ao = np.ones_like(v)
    if crack is not None:
        rng = random.Random(seed + 77)
        r_eq = float(np.max(P[:, 0]))
        mu_c = 2 * math.pi * r_eq
        cx, cy = crack["u0"] * mu_c, crack["v0"] * Larc         # metric centre (u wraps; keep away from seam)
        px, py = u * mu_c, v * Larc
        lines = []
        # main hairline around the equator, ~110 degrees of arc, random walk
        n = 34
        pts = []
        yy = cy
        for k in range(n + 1):
            xx = cx + (k / n - 0.5) * mu_c * 0.31
            yy += rng.uniform(-0.0009, 0.0009) - (yy - cy) * 0.15
            pts.append((xx, yy))
        lines.append((pts, 1.0))
        # star cracks out of the dent
        for b in range(6):
            a = b / 6 * 2 * math.pi + rng.uniform(-0.3, 0.3)
            ln = rng.uniform(0.0025, 0.0055)
            q = [(cx, cy)]
            for k in range(1, 5):
                s = ln * k / 4
                q.append((cx + s * math.cos(a) + rng.uniform(-3e-4, 3e-4), cy + s * math.sin(a) + rng.uniform(-3e-4, 3e-4)))
            lines.append((q, 0.7))
        d = np.full(u.shape, 1.0, np.float32)
        for pts, wgt in lines:
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                d = np.minimum(d, seg_dist(px, py, ax, ay, bx, by) / wgt)
        core = T.smoothstep(0.00011, 0.00002, d)
        halo = T.smoothstep(0.00055, 0.00012, d) - core
        dent_r = np.hypot(px - cx, py - cy)
        dent = T.smoothstep(0.0055, 0.0, dent_r)
        col = T.lerp(col, np.minimum(base * 1.3 + 0.12, 1), np.clip(halo, 0, 1) * 0.6)     # chipped white edges
        col = T.lerp(col, base * 0.4, core * 0.65)
        col = T.lerp(col, base * 0.85, dent * 0.4)
        # crushed facets inside the dent: cellular height
        cell = vnoise3(np.stack([px * 1, py * 1, np.zeros_like(px)], -1), 2200, seed + 3)
        hgt = hgt - core * 6e-5 - halo * 1.2e-5 - dent * (np.abs(cell) * 3e-5)
        rough = np.where(core > 0.5, 0.85, rough)
        ao = 1 - core * 0.7 - dent * 0.15
    mu = np.maximum(2 * np.pi * r / Wt, 2e-5)[:, :1]
    nrm = normal_from_height(hgt, mu, Larc / Ht)
    return col, rough, ao, nrm


def egg_mat(key="a", crack=False):
    k = ("egg", key, crack)
    if k in _mc:
        return _mc[k]
    seed = {"a": 3, "b": 7, "c": 13}.get(key, 3)
    col, rough, ao, nrm = _egg_tex(EGG_TINTS[key], seed, crack=dict(u0=0.84, v0=0.53) if crack else None)
    m = L.pbr(f"FOOD_eggshell_{key}{'_cracked' if crack else ''}", base=col, rough=rough, ao=ao if crack else None,
              normal=nrm, normal_strength=1.0, spec=0.5, sheen=0.12, sheen_tint=(1.0, 0.92, 0.85), sheen_rough=0.45,
              extras=dict(sss=list(T.srgb("#e8a070")), sss_strength=0.22))
    _mc[k] = m
    return m


def egg_mesh(name, parent, seg=48, rows=28, dent=False):
    prof, _ = egg_profile(rows)
    if not dent:
        ob, meta = lathe(name, prof, seg=seg, parent=parent)
        return ob
    th0, t0 = 0.84 * 2 * math.pi, 0.53
    r_eq = max(p[0] for p in prof)

    def fn(th, t, r, z):
        dth = (th - th0 + math.pi) % (2 * math.pi) - math.pi
        dx = dth * r_eq
        dy = (t - t0) * 0.075
        g = math.exp(-(dx * dx + dy * dy) / (0.0042 ** 2))
        return (-0.0011 * g, 0)
    ob, _ = lathe(name, prof, seg=seg, parent=parent, radial_fn=fn)
    return ob


def build_egg():
    root = L.empty("dyn_egg", (0, 0, 0))
    if _keep_state("whole"):
        sw = L.state_group(root, "whole")
        L.set_mat(egg_mesh("egg_whole", sw, 48, 28), egg_mat("a"))
    if _keep_state("cracked"):
        sc = L.state_group(root, "cracked")
        L.set_mat(egg_mesh("egg_cracked", sc, 52, 30, dent=True), egg_mat("a", crack=True))
    prof, zc = egg_profile(28)
    L.collider(root, "capsule", (EGG["B"] / 2, EGG["L"] - EGG["B"]), offset=(0, 0, 0), mass=EGG["mass"])
    root["grip"] = "centre of mass at origin; long axis +Y, blunt (air-cell) end up; crack/dent faces glTF +X+Z (theta 0.84 turn)"
    root["dims"] = [EGG["B"], EGG["L"], EGG["B"]]
    return root


# ======================================================================== SHELL HALVES
def _break_line(seed, seg):
    """t_edge(theta) for the fracture: jagged zigzag around the equator."""
    rng = random.Random(seed)
    nT = 15
    knots = []
    for k in range(nT):
        knots.append(0.53 + (0.035 if k % 2 else -0.03) * rng.uniform(0.4, 1.0) + rng.uniform(-0.01, 0.01))
    # a bigger notch where the shell was struck
    knots[3] -= 0.05
    out = []
    for j in range(seg + 1):
        x = j / seg * nT
        i0 = int(math.floor(x)) % nT
        i1 = (i0 + 1) % nT
        f = x - math.floor(x)
        out.append(knots[i0] * (1 - f) + knots[i1] * f)
    return out


def shell_half(name, parent, which, seg=60, rows=10):
    """which 'a' = blunt top part (t from edge to 1), 'b' = pointed bottom part (0 to edge).
    Outer surface + 0.4 mm rim + inner membrane surface, closed. Returns object (Blender coords,
    still in egg frame)."""
    prof, _ = egg_profile(60)
    f, _acc = egg_eval_factory(prof)
    te = _break_line(17, seg)
    th_ = EGG["shell"]
    verts, faces, uvs, mats = [], [], [], []
    cols = seg + 1

    def tval(j, i):
        s = i / rows
        if which == "a":
            return 1.0 - s * (1.0 - te[j])
        return s * te[j]

    def grid(inset, flip, mat, uvmode):
        base = len(verts)
        for i in range(rows + 1):
            for j in range(cols):
                th = 2 * math.pi * j / seg
                t = tval(j, i)
                verts.append(f(t, th, inset))
                uvs.append((j / seg, t) if uvmode == "egg" else (j / seg * 3, t * 3))
        for i in range(rows):
            for j in range(seg):
                a = base + i * cols + j
                b = a + 1
                c = a + cols + 1
                d = a + cols
                faces.append((a, d, c, b) if flip else (a, b, c, d))
                mats.append(mat)
        return base
    ob_ = grid(0.0, which == "b", 0, "egg")
    ib = grid(th_, which != "b", 1, "inner")
    # rim strip (outer edge -> slightly rounded mid -> inner edge): reuse edge rows
    rb = len(verts)
    for j in range(cols):
        th = 2 * math.pi * j / seg
        t = te[j]
        o = f(t, th, 0.0)
        ii = f(t, th, th_)
        mid = f(t + (0.0012 if which == "b" else -0.0012), th, th_ * 0.5)
        verts.append(mid)
        uvs.append((j / seg * 3, 0.0))
    eo = ob_ + rows * cols
    ei = ib + rows * cols
    for j in range(seg):
        a, b = eo + j, eo + j + 1
        m0, m1 = rb + j, rb + j + 1
        c, d = ei + j, ei + j + 1
        if which == "b":
            faces.append((a, b, m1, m0))
            faces.append((m0, m1, d, c))
        else:
            faces.append((a, m0, m1, b))
            faces.append((m0, c, d, m1))
        mats.extend([2, 2])
    ob = L.mesh_obj(name, verts, faces, uvs, parent)
    mem, rim = membrane_mat()
    for m in (egg_mat("a"), mem, rim):
        ob.data.materials.append(m)
    for p, mi in zip(ob.data.polygons, mats):
        p.material_index = mi
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.shade_smooth()
    ob.data.set_sharp_from_angle(angle=math.radians(55))
    return ob, f, te


def membrane_mat():
    if "membrane" in _mc:
        return _mc["membrane"]
    Wt = L.res(256)
    u, v = T.grid(Wt, Wt)
    n = T.fbm(u, v, 6, 6, 4, seed=51)
    col = T.ramp(0.5 + 0.4 * n, [(0, "#f1ece2"), (1, "#fbf8f2")])
    hgt = n * 1.2e-5 + T.fbm(u, v, 40, 40, 3, seed=52) * 4e-6       # papery, fibrous
    m = L.pbr("FOOD_egg_membrane", base=col, rough=np.clip(0.80 + 0.08 * n, 0.6, 0.95), normal=T.height_to_normal(hgt, 0.03 / Wt, 0.03 / Wt),
              spec=0.3, sheen=0.4, sheen_tint=(1, 1, 1), sheen_rough=0.5, extras=dict(sss=list(T.srgb("#fff2dc")), sss_strength=0.6))
    rim = L.pbr("FOOD_eggshell_edge", base=T.srgb("#e9dccb"), rough=0.8, spec=0.35,
                extras=dict(sss=list(T.srgb("#ffe8cc")), sss_strength=0.3))
    _mc["membrane"] = (m, rim)
    return m, rim


def albumen_mat(name="FOOD_albumen", alpha=0.12):
    if name in _mc:
        return _mc[name]
    m = L.pbr(name, base=T.srgb("#efe8c4"), rough=0.03, alpha=alpha, coat=1.0, coat_rough=0.03, spec=0.6, ior=1.36,
              double_sided=False, extras=dict(sss=list(T.srgb("#fff6d8")), sss_strength=0.6))
    _mc[name] = m
    return m


def _albumen_film(name, parent, f, which, te, seg=30):
    """Glossy albumen clinging inside a shell cup: a lens of thickness up to 1.4 mm near the cup
    bottom plus a sagging tongue running to the rim on one side."""
    rows = 7
    verts, faces = [], []
    cols = seg + 1
    th0 = 1.1
    for i in range(rows + 1):
        s = i / rows
        for j in range(cols):
            th = 2 * math.pi * j / seg
            dth = (th - th0 + math.pi) % (2 * math.pi) - math.pi
            tongue = math.exp(-(dth / 0.55) ** 2)
            reach = 0.22 + 0.55 * tongue          # fraction of the way to the rim (a trace, mostly one side)
            tt = s * reach
            edge_t = te[int(round(j / seg * (len(te) - 1)))]
            t = 1 - tt * (1 - edge_t) if which == "a" else tt * edge_t
            thick = EGG["shell"] + 0.00005 + 0.0007 * (1 - s) ** 1.2 * (0.5 + 0.5 * tongue) * (1 - s ** 3)
            verts.append(f(t, th, thick))
    for i in range(rows):
        for j in range(seg):
            a = i * cols + j
            q = (a, a + 1, a + cols + 1, a + cols)
            faces.append(q if which == "a" else q[::-1])
    ob = L.mesh_obj(name, verts, faces, None, parent)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.shade_smooth()
    return ob


def _orient_cup_up(objs, which):
    """Put the shell half cup-up (opening +Z Blender / +Y glTF) and its centre of mass at the origin."""
    R = Matrix.Rotation(math.pi, 4, "X") if which == "a" else Matrix.Identity(4)
    for o in objs:
        o.data.transform(R)
    sh = objs[0]
    co = np.array([v.co for v in sh.data.vertices])
    c = Vector(co.mean(0))
    for o in objs:
        o.data.transform(Matrix.Translation(-c))
    return c


def build_shell(which):
    name = f"dyn_egg_shell_{which}"
    root = L.empty(name, (0, 0, 0))
    ob, f, te = shell_half(f"egg_shell_{which}", root, which)
    alb = _albumen_film(f"egg_shell_{which}_albumen", root, f, which, te)
    L.set_mat(alb, albumen_mat())
    # a small drip hanging over the rim at the tongue (theta ~1.1)
    th = 1.1
    j = int(round(th / (2 * math.pi) * (len(te) - 1)))
    t = te[j]
    dr = 1.0 if which == "a" else -1.0          # direction of increasing t toward this cup's pole
    p_in = f(t + dr * 0.010, th, EGG["shell"] + 0.0004)
    p_in2 = f(t + dr * 0.004, th, EGG["shell"] + 0.0006)
    p_rim = f(t - dr * 0.0004, th, EGG["shell"] * 0.5)
    p_o1 = f(t + dr * 0.003, th, -0.0007)
    p_o2 = f(t + dr * 0.007, th, -0.0009)
    path = [p_in, p_in2, p_rim, p_o1, p_o2]
    path = [p.lerp(q, s_) for p, q in zip(path, path[1:]) for s_ in (0, 0.5)] + [path[-1]]
    drip, _ = L.sweep(f"egg_shell_{which}_drip", path, lambda s: (0.0011 * (1 - 0.35 * s) + 0.0007 * math.exp(-((s - 0.95) / 0.06) ** 2), 0.0003 + 0.0005 * math.exp(-((s - 0.95) / 0.07) ** 2)), seg=10)
    drip.parent = root
    L.set_mat(drip, albumen_mat())
    _orient_cup_up([ob, alb, drip], which)
    m = EGG["mass"] * 0.10 * (0.55 if which == "a" else 0.45)
    L.collider(root, "hull", (), mass=round(m, 4))
    root["grip"] = "centre of mass at origin; cup opening +Y (blunt half 'a' is flipped); jagged edge at the top"
    return root


def build_shell_a():
    return build_shell("a")


def build_shell_b():
    return build_shell("b")


# ======================================================================== CARTON
def pulp_mat():
    if "pulp" in _mc:
        return _mc["pulp"]
    Wt = L.res(1024)
    u, v = T.grid(Wt, Wt)
    span = 0.30                                    # texture covers 30 cm (uv = metres / span)
    n = T.fbm(u, v, 12, 12, 5, seed=61)
    fib = T.fbm(u * 1.0, v, 160, 40, 3, seed=62) * 0.5 + T.fbm(u, v * 1.0, 40, 160, 3, seed=63) * 0.5
    f1 = T.worley(u, v, 90, 90, seed=64)
    flecks = T.smoothstep(0.14, 0.05, f1[0])
    fleck_col = np.where((f1[2] > 0.5)[..., None], T.srgb("#5a5048")[None, None], T.srgb("#d8d2c4")[None, None])
    col = T.ramp(0.5 + 0.45 * n + 0.25 * fib, [(0, "#857b6a"), (0.5, "#9c917e"), (1, "#b0a691")])
    col = T.lerp(col, fleck_col, flecks * (f1[2] % 0.25 < 0.08) * 0.8)
    hgt = (fib * 6e-5 + n * 1.2e-4 + flecks * 2e-5)
    nrm = T.height_to_normal(hgt, span / Wt, span / Wt)
    m = L.pbr("PULP_egg_carton", base=col, rough=np.clip(0.88 + 0.06 * fib, 0.7, 1.0), normal=nrm,
              sheen=0.5, sheen_tint=(0.95, 0.92, 0.85), sheen_rough=0.7, spec=0.3, double_sided=True)
    _mc["pulp"] = m
    return m


def _cup_profile():
    """(rho, z) of one carton cell, bottom centre -> top ring (radial, before squaring)."""
    zt = CARTON["z_top"]
    pts = [(0.0, 0.0018), (0.0075, 0.0018), (0.0115, 0.0034), (0.0160, 0.0120), (0.0195, 0.0230),
           (0.0218, 0.0300), (0.0232, zt - 0.0015), (0.0240, zt)]
    return pts


def cup_height(rho):
    p = _cup_profile()
    return float(np.interp(rho, [a for a, _ in p], [b for _, b in p]))


def carton_cells():
    P, nc, nr = CARTON["pitch"], CARTON["cols"], CARTON["rows"]
    out = []
    for ci in range(nc):
        for rj in range(nr):
            out.append((ci, rj, (ci - (nc - 1) / 2) * P, (rj - (nr - 1) / 2) * P))
    return out


def carton_tray(parent):
    P = CARTON["pitch"]
    h = P / 2
    zt = CARTON["z_top"]
    nc, nr = CARTON["cols"], CARTON["rows"]
    prof = _cup_profile()
    seg = 24
    verts, faces, uvs = [], [], []
    span = 0.30
    for ci, rj, cx, cy in carton_cells():
        base = len(verts)
        K = len(prof)
        for k, (rho, z) in enumerate(prof):
            b = T.smoothstep(0.55, 1.0, k / (K - 1)) ** 1.3
            for j in range(seg + 1):
                ph = 2 * math.pi * j / seg
                c, s = math.cos(ph), math.sin(ph)
                sq = min(h / max(abs(c), 1e-9), h / max(abs(s), 1e-9))
                rr = rho * (1 - b) + sq * b
                x, y = cx + rr * c, cy + rr * s
                zz = z
                if k == K - 1:      # ridge dip along internal edges (consistent from both sides)
                    f = 0.0
                    if abs(abs(c) * sq - h) < 1e-7:
                        side_internal = (c > 0 and ci < nc - 1) or (c < 0 and ci > 0)
                        if side_internal:
                            f = math.sin(math.pi * (s * sq + h) / (2 * h))
                    if abs(abs(s) * sq - h) < 1e-7:
                        side_internal = (s > 0 and rj < nr - 1) or (s < 0 and rj > 0)
                        if side_internal:
                            f = max(f, math.sin(math.pi * (c * sq + h) / (2 * h)))
                    zz = zt - 0.0075 * f
                elif k == K - 2:
                    zz = z - 0.004 * 0  # keep
                verts.append((x, y, zz))
                uvs.append((x / span + 0.5, y / span + 0.5))
        for k in range(K - 1):
            for j in range(seg):
                a = base + k * (seg + 1) + j
                faces.append((a, a + 1, a + seg + 2, a + seg + 1))
    ob = L.mesh_obj("carton_tray", verts, faces, uvs, parent)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.shade_smooth()
    # posts at the internal corners on the centre line (support the closed lid)
    parts = [ob]
    for ci in range(1, nc):
        x = (ci - nc / 2) * P
        pp = [(0.0095, zt - 0.008), (0.0078, zt + 0.006), (0.0060, zt + 0.018), (0.0048, zt + 0.0215), (0.0025, zt + 0.0228), (0.0, zt + 0.023)]
        po, _ = lathe(f"carton_post{ci}", L.fillet(pp, 0.002, 2), seg=12)
        po.location = (x, 0, 0)
        L.bake_transform(po)
        parts.append(po)
    # flange + downturned lip around the perimeter
    Xo, Yo = nc * h, nr * h
    fl = CARTON["flange"]

    def rect(ox, oy, rad, n=72, z=0.0):
        pts = []
        per = 2 * (ox + oy) * 2
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            c, s = math.cos(a), math.sin(a)
            # superellipse-ish rounded rectangle with radius rad
            sx, sy = ox - rad, oy - rad
            px = max(-sx, min(sx, (ox + oy) * c * 3))
            py = max(-sy, min(sy, (ox + oy) * s * 3))
            dx, dy = (ox + oy) * c * 3 - px, (ox + oy) * s * 3 - py
            ln = math.hypot(dx, dy) or 1
            pts.append((px + dx / ln * rad, py + dy / ln * rad, z))
        return pts
    rings = [rect(Xo, Yo, 0.0015, z=zt), rect(Xo + fl * 0.8, Yo + fl * 0.8, 0.004, z=zt + 0.0006),
             rect(Xo + fl, Yo + fl, 0.0045, z=zt - 0.0008), rect(Xo + fl + 0.0004, Yo + fl + 0.0004, 0.0048, z=zt - 0.0042)]
    flo, _ = L.loft("carton_flange", rings)
    L.box_uv(flo, span)
    parts.append(flo)
    for p in parts[1:]:
        p.parent = parent
    tray = L.join(parts, "carton_tray")
    tray.parent = parent
    L.set_mat(tray, pulp_mat())
    return tray, (Xo + fl, Yo + fl)


def carton_lid(parent, outer, open_deg):
    """Lid modelled closed (rim on the flange), then rotated about the back hinge."""
    zt = CARTON["z_top"]
    Xo, Yo = outer
    H = CARTON["lid_h"]
    span = 0.30

    def rr(ox, oy, rad, z, n=72, bulge=0.0):
        pts = []
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            c, s = math.cos(a), math.sin(a)
            sx, sy = ox - rad, oy - rad
            px = max(-sx, min(sx, 10 * c))
            py = max(-sy, min(sy, 10 * s))
            dx, dy = 10 * c - px, 10 * s - py
            ln = math.hypot(dx, dy) or 1
            pts.append((px + dx / ln * rad, py + dy / ln * rad, z))
        return pts
    rings = [rr(Xo + 0.0006, Yo + 0.0006, 0.005, zt - 0.0042),
             rr(Xo + 0.0006, Yo + 0.0006, 0.005, zt + 0.001),
             rr(Xo - 0.0010, Yo - 0.0010, 0.006, zt + 0.004),
             rr(Xo - 0.0045, Yo - 0.0045, 0.008, zt + H * 0.55),
             rr(Xo - 0.0065, Yo - 0.0065, 0.009, zt + H - 0.004),
             rr(Xo - 0.0105, Yo - 0.0105, 0.010, zt + H),
             ]
    # top panel: inner rings toward the centre with a slight crown and 6x2 shallow domes
    for k, sc in enumerate((0.85, 0.65, 0.45, 0.25, 0.08)):
        rings.append(rr((Xo - 0.0105) * sc + 0.002, (Yo - 0.0105) * sc + 0.001, 0.010 * sc + 0.001, zt + H + 0.0015 * (1 - sc)))
    lid, _ = L.loft("carton_lid", rings, cap_end=True)
    # shallow domes over each cell + embossed ribs on the side walls
    P = CARTON["pitch"]
    for v in lid.data.vertices:
        x, y, z = v.co
        if z > zt + H - 0.0005:
            fx = math.cos(math.pi * x / (P / 2) * 0.5 * 2) ** 2
            fy = math.cos(math.pi * y / (P / 2) * 0.5 * 2) ** 2
            v.co.z += 0.0018 * fx * fy * T.smoothstep(Xo - 0.008, Xo - 0.02, abs(x)) * T.smoothstep(Yo - 0.008, Yo - 0.02, abs(y))
    L.box_uv(lid, span)
    # front closure flap hanging from the lid front rim (closed pose: tucks over the tray front)
    fw = Xo * 2 - 0.03
    flap_r = []
    for k, (dy, dz) in enumerate(((0.0004, -0.0042), (0.0030, -0.0080), (0.0042, -0.0160), (0.0040, -0.0200))):
        ring = []
        for i in range(25):
            x = -fw / 2 + fw * i / 24
            ring.append((x * (1 - 0.06 * k), -(Yo + dy), zt + dz))
        flap_r.append(ring)
    flap, _ = L.loft("carton_flap", flap_r, closed=False)
    L.box_uv(flap, span)
    lid = L.join([lid, flap], "carton_lid")
    L.set_mat(lid, pulp_mat())
    # pivot at the back hinge
    hinge = Vector((0, Yo + 0.0006, zt - 0.0015))
    lid.data.transform(Matrix.Translation(-hinge))
    lid.parent = parent
    lid.location = hinge
    lid.rotation_euler = (-math.radians(open_deg), 0, 0)
    return lid


def carton_egg_mesh():
    if "cegg" in _mc:
        return _mc["cegg"]
    ob = egg_mesh("carton_egg_src", None, 24, 14)
    _mc["cegg"] = ob
    return ob


def build_egg_carton():
    cfg = PLACE["egg_carton"]
    pos = (0.3, 0.92, -0.3) if os.environ.get("EGGS_CARTON_AT") == "counter" else cfg["pos"]   # lab shots only
    root = L.empty("prop_egg_carton", W(*pos))
    root.rotation_euler = (0, 0, math.radians(cfg["yaw_deg"]))
    tray, outer = carton_tray(root)
    carton_lid(root, outer, cfg["lid_open_deg"])
    src = carton_egg_mesh()
    if not src.data.materials:
        src.data.materials.append(egg_mat("a"))
    rng = random.Random(5)
    tints = ["a", "b", "c", "a", "b", "c"]
    for k, (ci, rj) in enumerate(cfg["eggs"]):
        cx = (ci - (CARTON["cols"] - 1) / 2) * CARTON["pitch"]
        cy = (rj - (CARTON["rows"] - 1) / 2) * CARTON["pitch"]
        tilt = (rng.uniform(-0.09, 0.09), rng.uniform(-0.09, 0.09), rng.uniform(0, 6.28))
        Rm = Matrix.Rotation(tilt[2], 4, "Z") @ Matrix.Rotation(tilt[0], 4, "X") @ Matrix.Rotation(tilt[1], 4, "Y")
        lift = -1e9
        for v in src.data.vertices:
            p = Rm @ v.co
            rho = math.hypot(p.x, p.y)
            if rho < 0.0236:
                lift = max(lift, cup_height(rho) - p.z)
        e = L.instance_copy(src, f"carton_egg_{ci}_{rj}", root)
        e.data = src.data
        e.matrix_basis = Matrix.Translation((cx, cy, lift + 0.0003)) @ Rm
        e.material_slots[0].link = "OBJECT"
        e.material_slots[0].material = egg_mat(tints[k])
    L.collider(root, "box", (0.312, 0.07, 0.12), offset=(0, 0.035, 0), mass=CARTON["mass"] + len(cfg["eggs"]) * EGG["mass"])
    root["note"] = "origin = base centre; long axis glTF X; lid hinged at the back (-Z), node carton_lid rotates about its local X (0 = closed). Eggs named carton_egg_<col>_<row>."
    return root


# ======================================================================== BOWL
def _bowl_profiles():
    R, Hh = BOWL["rim_r"], BOWL["height"]
    outer = [(0.0, 0.0045), (0.0255, 0.0045), (0.0272, 0.0002), (0.0335, 0.0), (0.0350, 0.0032), (0.0395, 0.0060),
             (0.0520, 0.0150), (0.0620, 0.0290), (0.0680, 0.0450), (R + 0.0005, Hh - 0.0030)]
    inner = [(R - 0.0042, Hh - 0.0040), (0.0640, 0.0430), (0.0580, 0.0300), (0.0480, 0.0190), (0.0340, 0.0115),
             (0.0180, 0.0088), (0.0, 0.0082)]
    kr, kz = R / 0.070, Hh / 0.062                  # profiles authored for a 14 cm bowl; scale to BOWL
    outer = [(r * kr, z * kz) for r, z in outer[:-1]] + [outer[-1]]
    inner = [inner[0]] + [(r * kr, z * kz) for r, z in inner[1:]]
    return outer, inner


def bowl_floor():
    return _bowl_profiles()[1][-1][1]


def bowl_inner_r(z):
    _, inner = _bowl_profiles()
    inn = L.resample(L.fillet(inner, 0.01, 6), 0.001)
    zs = [p[1] for p in inn][::-1]
    rs = [p[0] for p in inn][::-1]
    return float(np.interp(z, zs, rs))


def bowl_fill_height(ml):
    z0 = bowl_floor()
    zs = np.linspace(z0, BOWL["height"] - 0.005, 400)
    rs = np.array([bowl_inner_r(z) for z in zs])
    vol = np.concatenate([[0], np.cumsum(np.pi * ((rs[1:] + rs[:-1]) / 2) ** 2 * np.diff(zs))])
    return float(np.interp(ml * 1e-6, vol, zs))


def bowl_mat(v_foot, v_rim):
    if "bowl" in _mc:
        return _mc["bowl"]
    Wt, Ht = L.res(1024), L.res(1024)
    u, v = T.grid(Wt, Ht)
    n = T.fbm(u, v, 8, 8, 4, seed=71)
    glaze = T.ramp(0.5 + 0.4 * n, [(0, "#d6c9b2"), (1, "#e9dfcb")])
    sp = T.worley(u, v, 300, 300, seed=72)
    spk = T.smoothstep(0.13, 0.04, sp[0]) * (sp[2] > 0.5)
    sp2 = T.worley(u, v, 120, 120, seed=74)
    spk2 = T.smoothstep(0.08, 0.02, sp2[0]) * (sp2[2] > 0.7)
    glaze = T.lerp(glaze, T.srgb("#5e3f28"), np.clip(spk * 0.8 + spk2 * 0.9, 0, 1))
    # glaze breaks to iron-brown on the rim; raw clay below an irregular glaze line near the foot
    gl = v_foot + 0.035 + 0.012 * T.fbm(u, v * 0.01, 14, 1, 3, seed=75)
    foot = T.smoothstep(gl + 0.004, gl - 0.004, v)
    rimb = np.exp(-((v - v_rim) / 0.010) ** 2)
    clay = T.ramp(0.5 + 0.4 * T.fbm(u, v, 40, 40, 3, seed=76), [(0, "#a07f60"), (1, "#bb9c7c")])
    col = T.lerp(glaze, T.srgb("#8a5a36"), rimb * 0.75)
    col = T.lerp(col, clay, foot)
    rough = np.clip(0.09 + 0.03 * n + foot * 0.72 + spk * 0.05, 0.05, 0.95)
    throw = np.sin(v * 2 * np.pi * 70 + n * 2) * (1 - foot)     # wheel-throwing ridges
    hgt = n * 4e-6 * (1 - foot) + throw * 2.5e-6 + T.fbm(u, v, 64, 64, 3, seed=73) * 1.5e-5 * foot - spk * 3e-6
    nrm = T.height_to_normal(hgt, 0.44 / Wt, 0.20 / Ht)
    m = L.pbr("CER_egg_bowl", base=col, rough=rough, normal=nrm, coat=0.6, coat_rough=0.05, spec=0.5)
    _mc["bowl"] = m
    return m


def raw_mats():
    if "raw" in _mc:
        return _mc["raw"]
    Wt = L.res(512)
    u, v = T.grid(Wt, Wt)
    n = T.fbm(u, v, 6, 6, 4, seed=81)
    # yolk uv: planar over the yolk (0.05 m); centre (0.5,0.5) = the top of the dome
    rr = np.hypot(u - 0.5, v - 0.5) / 0.31
    col = T.ramp(0.5 + 0.3 * n - 0.35 * rr, [(0, "#d27a00"), (0.5, "#e69200"), (1, "#f0a810")])
    yolk = L.pbr("FOOD_yolk", base=col, rough=np.clip(0.10 + 0.04 * n, 0.05, 0.25), coat=0.4, coat_rough=0.05, spec=0.4,
                 normal=T.height_to_normal(n * 3e-6, 0.05 / Wt, 0.05 / Wt),
                 extras=dict(sss=list(T.srgb("#ffb000")), sss_strength=1.0))
    # thick albumen (cloudy, yellow-tinted) ringing each yolk, thin albumen (clear) elsewhere. Planar uv, 0.14 m.
    X, Y = (u - 0.5) * SPAN, (v - 0.5) * SPAN
    thick = np.zeros_like(u)
    for yx, yy, _ in YOLKS:
        d = np.hypot(X - yx, Y - yy)
        thick = np.maximum(thick, np.exp(-((d - 0.019) / 0.008) ** 2) + np.exp(-(d / 0.03) ** 2) * 0.4)
    over = np.zeros_like(u)
    for yx, yy, _ in YOLKS:
        over = np.maximum(over, T.smoothstep(0.0165, 0.012, np.hypot(X - yx, Y - yy)))
    thick = thick * (1 - over)
    cl = T.fbm(u, v, 7, 7, 4, seed=82)
    alpha = np.clip((0.07 + 0.30 * thick + 0.05 * cl) * (1 - 0.9 * over), 0.02, 0.45)   # raw white is clear; only the thick ring clouds
    base = T.lerp(np.dstack([np.full_like(u, c) for c in T.srgb("#f4f0de")]), T.srgb("#e6dc9c"), thick * 0.7)
    white = L.pbr("FOOD_egg_white", base=base, alpha=alpha, rough=0.025,
                  coat=1.0, coat_rough=0.02, spec=0.8, ior=1.36,
                  normal=T.height_to_normal(cl * 1.0e-5, SPAN / Wt, SPAN / Wt),
                  extras=dict(sss=list(T.srgb("#fff4d0")), sss_strength=0.5))
    _mc["raw"] = (yolk, white)
    return _mc["raw"]


def beaten_mat(rb=0.05):
    m = _alive("beaten")
    if m:
        return m
    Wt = L.res(1024)
    u, v = T.grid(Wt, Wt)
    X, Y = (u - 0.5) * SPAN, (v - 0.5) * SPAN            # metres, planar over the bowl
    rr = np.hypot(X, Y)
    ang = np.arctan2(Y, X)
    n = T.fbm(u, v, 6, 6, 4, seed=91)
    swirl = np.sin(ang * 3 + rr * 260 + n * 3) * 0.5 + 0.5
    col = T.ramp(0.5 + 0.3 * n + 0.15 * swirl, [(0, "#e89418"), (0.5, "#f0a830"), (1, "#f4b840")])
    # one or two streaks of unmixed white: thin spiral ribbons, translucent-pale and glossier
    streak = np.zeros_like(u)
    for k, (ph, w0, r0) in enumerate(((0.6, 0.0024, 0.012), (3.4, 0.0016, 0.022))):
        spiral = r0 + (ang + ph) % (2 * np.pi) / (2 * np.pi) * 0.05
        d = np.abs(rr - spiral - 0.002 * T.fbm(u, v, 9, 9, 2, seed=96 + k))
        t = ((ang + ph) % (2 * np.pi)) / (2 * np.pi)
        span = T.smoothstep(0.0, 0.08, t) * T.smoothstep(0.42, 0.25, t)       # ~120 degree arc, tapered
        wv = w0 * (0.5 + 0.8 * np.clip(T.fbm(u, v, 12, 12, 2, seed=98 + k) + 0.5, 0, 1.2))
        streak = np.maximum(streak, T.smoothstep(wv, wv * 0.3, d) * span)
    col = T.lerp(col, T.srgb("#f6e2b0"), np.clip(streak, 0, 1) * 0.75)
    # fine froth near the wall (the geometric bubble ring sits on top of this)
    rim = T.smoothstep(rb - 0.010, rb - 0.002, rr)
    hgt = np.zeros_like(u)
    bub = np.zeros_like(u)
    for fq, sd in ((260, 93), (150, 94)):
        f1, f2, cid, _, _ = T.worley(u, v, fq, fq, seed=sd)
        rad = 0.30 + 0.15 * ((cid * 7.31) % 1.0)
        inside = T.smoothstep(rad, rad * 0.85, f1) * (cid < rim * 0.9 + 0.02)
        hgt += inside * 2.5e-5 * np.sqrt(np.clip(1 - (f1 / rad) ** 2, 0, 1))
        bub = np.maximum(bub, T.smoothstep(rad * 0.6, rad * 0.92, f1) * inside)
    col = T.lerp(col, T.srgb("#f8d890"), np.clip(rim * 0.35 + bub * 0.6, 0, 1))
    rough = np.clip(0.10 + 0.05 * n + 0.12 * rim - 0.05 * streak, 0.05, 0.4)
    m = L.pbr("FOOD_beaten_egg", base=col, rough=rough, normal=T.height_to_normal(hgt + n * 3e-6 + streak * 6e-6, SPAN / Wt, SPAN / Wt),
              coat=0.5, coat_rough=0.05, spec=0.5, extras=dict(sss=list(T.srgb("#ffa828")), sss_strength=1.0))
    _mc["beaten"] = m
    return m


def foam_ring(name, parent, rb, zb, z0, n=110, seed=97):
    """Small glossy bubbles crowding the wall of the beaten egg (ring 0-7 mm wide), plus one drifting
    cluster. Morph `level`: basis = collapsed under the bowl floor."""
    rng = random.Random(seed)
    verts, faces, full = [], [], []
    seg, rings = 7, 2
    spots = []
    for k in range(n):
        a = rng.uniform(0, 2 * math.pi)
        d = abs(rng.gauss(0, 0.0028))
        r = rng.uniform(0.0006, 0.0018) * (1.25 if d < 0.0015 else 0.85)
        spots.append((a, rb - r * 0.7 - d, r))
    ca = rng.uniform(0, 6.28)
    for k in range(14):                                   # a drifting cluster
        spots.append((ca + rng.gauss(0, 0.12), rb * 0.55 + rng.gauss(0, 0.004), rng.uniform(0.0005, 0.0013)))
    for a, rr, r in spots:
        cx, cy = rr * math.cos(a), rr * math.sin(a)
        base = len(full)
        full.append(Vector((cx, cy, zb + r * 0.85)))
        for i in range(1, rings + 1):
            el = math.pi / 2 * (1 - i / rings) + 0.05
            for j in range(seg):
                t = 2 * math.pi * j / seg
                full.append(Vector((cx + r * math.cos(el) * math.cos(t), cy + r * math.cos(el) * math.sin(t), zb - r * 0.15 + r * math.sin(el))))
        for j in range(seg):
            faces.append((base, base + 1 + j, base + 1 + (j + 1) % seg))
        for i in range(rings - 1):
            for j in range(seg):
                a0 = base + 1 + i * seg + j
                b0 = base + 1 + i * seg + (j + 1) % seg
                faces.append((a0, a0 + seg, b0 + seg, b0))
    for p in full:
        verts.append(Vector((p.x * 0.2, p.y * 0.2, z0 - 0.0006)))
    ob = L.mesh_obj(name, verts, faces, None, parent)
    idx = {"i": 0}
    L.level_shape(ob, lambda co, _f=full, _i=idx: _next(_f, _i))
    m = _alive("foam")
    if not m:
        m = L.pbr("FOOD_egg_foam", base=T.srgb("#f9dc96"), rough=0.06, coat=1.0, coat_rough=0.03, spec=0.6,
                  extras=dict(sss=list(T.srgb("#ffd070")), sss_strength=0.8))
        _mc["foam"] = m
    L.set_mat(ob, m)
    return ob


def _disc(name, parent, R_full, z_full, R0, z0, rings=18, seg=64, surf=None):
    """Polar-grid liquid surface. Basis = the low state (radius R0 at z0, hidden under the bowl
    floor); shape key `level` = full (radius R_full at z_full + surf(x,y))."""
    verts, faces, uvs = [], [], []
    verts.append((0, 0, z0))
    uvs.append((0.5, 0.5))
    for k in range(1, rings + 1):
        s = k / rings
        for j in range(seg):
            a = 2 * math.pi * j / seg
            verts.append((R0 * s * math.cos(a), R0 * s * math.sin(a), z0))
    for j in range(seg):
        faces.append((0, 1 + j, 1 + (j + 1) % seg))
    for k in range(1, rings):
        for j in range(seg):
            a = 1 + (k - 1) * seg + j
            b = 1 + (k - 1) * seg + (j + 1) % seg
            faces.append((a, a + seg, b + seg, b))
    ob = L.mesh_obj(name, verts, faces, None, parent)
    # planar UVs from the full-state positions
    full = [Vector((0, 0, z_full))]
    for k in range(1, rings + 1):
        s = k / rings
        for j in range(seg):
            a = 2 * math.pi * j / seg
            full.append(Vector((R_full * s * math.cos(a), R_full * s * math.sin(a), z_full)))
    for p in full:
        p.z += surf(p.x, p.y, math.hypot(p.x, p.y) / R_full) if surf else 0
    me = ob.data
    uvl = me.uv_layers.new(name="UVMap")
    for li, lp in enumerate(me.loops):
        p = full[lp.vertex_index]
        uvl.data[li].uv = (p.x / SPAN + 0.5, p.y / SPAN + 0.5)
    idx = {"i": 0}
    L.level_shape(ob, lambda co, _f=full, _i=idx: _next(_f, _i))
    return ob


def _next(full, idx):
    v = full[idx["i"]].copy()
    idx["i"] += 1
    return v


YOLKS = [(-0.011, 0.019, 0.2), (0.021, 0.009, 1.3), (0.004, -0.016, 2.6), (-0.027, -0.009, 4.0)]


def build_egg_bowl():
    cfg = PLACE["egg_bowl"]
    root = L.empty("prop_egg_bowl", W(*cfg["pos"]))
    root.rotation_euler = (0, 0, math.radians(cfg["yaw_deg"]))
    outer, inner = _bowl_profiles()
    prof = L.fillet(outer, [0, 0.001, 0.0008, 0.0008, 0.0015, 0.004, 0.01, 0.01, 0.01, 0], 4)
    rim = [(BOWL["rim_r"] + 0.0005, BOWL["height"] - 0.0030), (BOWL["rim_r"] + 0.0002, BOWL["height"] - 0.0006),
           (BOWL["rim_r"] - 0.0018, BOWL["height"]), (BOWL["rim_r"] - 0.0038, BOWL["height"] - 0.0010)]
    inn = L.fillet(inner, 0.01, 5)
    full = prof + rim[1:] + inn
    full = L.decimate_profile(L.resample(full, 0.002)) if hasattr(L, "decimate_profile") else L.resample(full, 0.005)
    bowl, meta = lathe("egg_bowl", full, seg=48, parent=root)
    vv = np.array(meta["lens"]) / meta["L"]
    i_rim = int(np.argmax([p[1] for p in full]))
    i_foot = next(i for i, p in enumerate(full) if p[0] >= 0.0352 * BOWL["rim_r"] / 0.070 and p[1] > 0.0025)
    L.set_mat(bowl, bowl_mat(float(vv[i_foot]), float(vv[i_rim])))
    zf = bowl_fill_height(BOWL["fill_ml"])
    rf = bowl_inner_r(zf) - 0.0003
    z0 = bowl_floor() - 0.0012  # under the inner floor: hidden when level = 0
    r0 = bowl_inner_r(bowl_floor() + 0.0004) * 0.9
    root["fill_height"] = zf
    yolk_m, white_m = raw_mats()
    if _keep_state("raw"):
        sr = L.state_group(root, "raw")

        def white_surf(x, y, s):
            h = 0.0012 * T.smoothstep(0.86, 1.0, s)              # meniscus
            for yx, yy, _ in YOLKS:                               # thick albumen mounds around each yolk
                d = math.hypot(x - yx, y - yy)
                h += 0.0022 * math.exp(-((d - 0.017) / 0.009) ** 2)
            return float(h)
        wh = _disc("egg_white", sr, rf, zf, r0, z0, rings=14, seg=56, surf=white_surf)
        L.set_mat(wh, white_m)
        for k, (yx, yy, rot) in enumerate(YOLKS):
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=11, radius=1.0)
            me = bpy.data.meshes.new(f"yolk_{k}")
            bm.to_mesh(me)
            bm.free()
            yo = bpy.data.objects.new(f"yolk_{k}", me)
            L.link(yo, sr)
            me.shade_smooth()
            rx = 0.0155 + 0.0008 * math.sin(k * 2.1)
            rz = 0.0080
            cz = zf + 0.0024 * 0.9 - 0.0026
            fulls = []
            for v in me.vertices:
                c = v.co.copy()
                sag = 1.0 + 0.08 * max(0.0, -c.z)                 # wider at the bottom (sags)
                p = Vector((c.x * rx * sag * (1 + 0.04 * math.cos(rot)), c.y * rx * sag, c.z * rz))
                if p.z < -rz * 0.5:
                    p.z = -rz * 0.5 + (p.z + rz * 0.5) * 0.4
                fulls.append(p + Vector((yx, yy, cz)))
                v.co = Vector((c.x * 0.002, c.y * 0.002, c.z * 0.002)) + Vector((yx * 0.3, yy * 0.3, z0 - 0.0012))
            uvl = me.uv_layers.new(name="UVMap")
            for li, lp in enumerate(me.loops):
                p = fulls[lp.vertex_index]
                uvl.data[li].uv = ((p.x - yx) / 0.05 + 0.5, (p.y - yy) / 0.05 + 0.5) if p.z > cz else (0.5 + 0.15 * math.cos(li), 0.5 + 0.15)
            idx = {"i": 0}
            L.level_shape(yo, lambda co, _f=fulls, _i=idx: _next(_f, _i))
            L.set_mat(yo, yolk_m)
    if _keep_state("beaten"):
        sb = L.state_group(root, "beaten")
        zb = bowl_fill_height(BOWL["fill_ml"] * 1.08)               # froth adds a little volume
        rb = bowl_inner_r(zb) - 0.0003

        def beat_surf(x, y, s):
            a = math.atan2(y, x)
            return float(0.0016 * T.smoothstep(0.82, 1.0, s) + 0.0004 * math.sin(3 * a + s * 9) * s)
        be = _disc("beaten_egg", sb, rb, zb, r0, z0, rings=10, seg=48, surf=beat_surf)
        L.set_mat(be, beaten_mat(rb))
        foam_ring("beaten_foam", sb, rb - 0.0004, zb + 0.0012, z0)
    root["note"] = "origin = base centre; contents: state_raw (egg_white + yolk_0..3) / state_beaten (beaten_egg + beaten_foam); each mesh has morph `level` (0 empty .. 1 = 4 eggs, 200 ml)"
    return root


# ======================================================================== CHOPSTICKS
def chop_mats(kind):
    k = ("chop", kind)
    if k in _mc:
        return _mc[k]
    Wt, Ht = L.res(256), L.res(1024)
    u, v = T.grid(Wt, Ht)         # u around, v = metres along (texture covers 1 m)
    if kind == "table":
        streak = T.fbm(u, v, 6, 220, 4, seed=101)
        n = T.fbm(u, v, 4, 30, 3, seed=102)
        col = T.ramp(0.5 + 0.35 * streak + 0.2 * n, [(0, "#3a1c12"), (0.5, "#5a2c1a"), (1, "#74402a")])
        tipz = T.smoothstep(0.155, 0.16, v)                  # lacquer colour change toward the tips: lighter bare tips
        col = T.lerp(col, T.srgb("#8a5a3a"), tipz * 0.3)
        band = (np.abs(v - 0.045) < 0.0012) | (np.abs(v - 0.049) < 0.0006)
        col = np.where(band[..., None], T.srgb("#b08a4a")[None, None], col)
        m = L.pbr("WOOD_chopsticks", base=col, rough=np.clip(0.24 + 0.05 * streak, 0.1, 0.5),
                  normal=T.height_to_normal(streak * 3e-6, 0.02 / Wt, 1.0 / Ht), coat=0.9, coat_rough=0.12, spec=0.5)
    else:
        streak = T.fbm(u, v, 8, 300, 4, seed=111)
        fib = T.fbm(u, v, 40, 900, 2, seed=112)
        col = T.ramp(0.5 + 0.3 * streak + 0.2 * fib, [(0, "#c49a5c"), (0.5, "#d8b47a"), (1, "#e6c690")])
        # oil-darkened, slightly scorched cooking ends
        tip = T.smoothstep(0.25, 0.345, v)
        col = T.lerp(col, T.srgb("#7a5228"), tip * (0.65 + 0.2 * streak))
        # a node ring of the bamboo
        node = np.exp(-((v - 0.13) / 0.0015) ** 2)
        col = T.lerp(col, T.srgb("#9a7444"), node * 0.6)
        m = L.pbr("WOOD_bamboo_chopsticks", base=col, rough=np.clip(0.55 + 0.1 * fib - 0.2 * tip, 0.2, 0.8),
                  normal=T.height_to_normal((fib + streak) * 4e-6 - node * 2e-5, 0.025 / Wt, 1.0 / Ht), sheen=0.2, spec=0.45)
    _mc[k] = m
    return m


def chop_stick(name, Ls, top, tip, parent=None, n_around=14):
    """One stick along Blender +X from the top end (x=0) to the tip (x=Ls). Rounded-square at the
    top, round at the tip, both ends rounded."""
    rings = []
    xs = [0.0, 0.0004, 0.0012, 0.0025] + list(np.linspace(0.006, Ls - 0.006, 22)) + [Ls - 0.003, Ls - 0.0012, Ls - 0.0003, Ls]
    for x in xs:
        s = x / Ls
        a = (top + (tip - top) * T.smoothstep(0.0, 1.0, s) ** 0.9) / 2
        p = 4.5 - 2.5 * T.smoothstep(0.25, 0.8, s)           # squarish -> round
        if x < 0.003:
            a *= 0.75 + 0.25 * math.sqrt(max(0, 1 - ((0.003 - x) / 0.003) ** 2)) if x > 0 else 0.6
        if x > Ls - 0.0035:
            k = (x - (Ls - 0.0035)) / 0.0035
            a *= math.sqrt(max(1 - k * k, 0.0)) * 0.9 + 0.1 * (1 - k)
        ring = []
        for j in range(n_around):
            th = 2 * math.pi * j / n_around + math.pi / 4
            c, sn = math.cos(th), math.sin(th)
            rr = a / (abs(c) ** p + abs(sn) ** p) ** (1 / p)
            ring.append((x, rr * c, rr * sn))
        rings.append(ring)
    ob, _ = L.loft(name, rings, parent=parent, cap_start=True, cap_end=True)
    # loft v = metres along: matches the 1 m texture
    return ob


def _build_chopsticks(node, cfg, kind):
    root = L.empty(node, (0, 0, 0))
    Ls = cfg["L"]
    sticks = []
    for k, (y0, y1, z0, z1) in enumerate(((0.0048, 0.0030, 0.0, 0.0), (-0.0048, -0.0030, 0.0018, 0.0))):
        st = chop_stick(f"{node}_{'ab'[k]}", Ls, cfg["top"], cfg["tip"])
        # slight convergence toward the tips
        for v in st.data.vertices:
            s = v.co.x / Ls
            v.co.y += y0 + (y1 - y0) * s
            v.co.z += z0 + (z1 - z0) * s
        sticks.append(st)
    if kind == "cooking":
        # cotton string through holes near the top, tying the pair
        path = []
        for i in range(25):
            a = 2 * math.pi * i / 24
            path.append((0.006 + 0.008 * (1 - math.cos(a)) * 0.5 - 0.009 * math.sin(a / 2) ** 2,
                         0.0048 * math.cos(a) * 1.15, 0.0005 + 0.0045 * math.sin(a) - 0.002 * math.sin(a / 2) ** 2))
        # the loop hangs below and behind the top end
        path = [(x - 0.014 * math.sin(math.pi * i / 24) ** 2, y, z - 0.012 * math.sin(math.pi * i / 24) ** 2) for i, (x, y, z) in enumerate(path)]
        sg, _ = L.sweep(f"{node}_string", path, 0.0006, seg=6)
        L.set_mat(sg, L.pbr("FAB_chopstick_string", base=T.srgb("#e8e0d0"), rough=0.9, sheen=0.8, sheen_tint=(1, 1, 1)))
        sticks.append(sg)
    mat = chop_mats(kind)
    for s in sticks[:2]:
        L.set_mat(s, mat)
    grip = Vector((cfg["grip"], 0, 0))
    for o in sticks:
        o.parent = root
        o.matrix_basis = TOOL_AXIS @ Matrix.Translation(-grip)
        L.bake_transform(o)
    L.empty("socket_hand_L", W(0, 0, 0.065 if kind == "table" else 0.10), root)
    L.empty("socket_tip", W(0, 0, Ls - cfg["grip"]), root)
    L.collider(root, "box", (0.014, 0.010, Ls), offset=(0, 0, Ls / 2 - cfg["grip"]),
               mass=0.010 if kind == "table" else 0.022)
    root["grip"] = (f"right hand at origin ({cfg['grip'] * 100:.1f} cm from the top end); +Z toward the tips; pair side by side along X; "
                    "socket_hand_L for a two-handed beat; socket_tip between the tips")
    return root


def build_chopsticks():
    return _build_chopsticks("dyn_chopsticks", CHOP["table"], "table")


def build_chopsticks_long():
    return _build_chopsticks("dyn_chopsticks_long", CHOP["cooking"], "cooking")


# ======================================================================== SCRAMBLED EGG
def _alive(key):
    """Cached datablock still valid? (other modules call curd_material after their own reset)."""
    m = _mc.get(key)
    if m is None:
        return None
    try:
        for x in (m if isinstance(m, tuple) else (m,)):
            x.name
        return m
    except ReferenceError:
        _mc.pop(key, None)
        return None


def curd_material(sauced=False):
    """FOOD_scrambled_egg[_sauced]. Curd uv: u = around the sheet outline (periodic; each curd gets a
    random u offset), v = latitude (0 top pole, 0.5 = sheet edge, 1 bottom pole)."""
    key = ("curd", sauced)
    m = _alive(key)
    if m:
        return m
    Wt = L.res(1024)
    Ht = L.res(512)
    u, v = T.grid(Wt, Ht)
    n = T.fbm(u, v, 8, 4, 5, seed=121)
    f1 = T.worley(u, v, 48, 24, seed=122)
    lumps = T.smoothstep(0.6, 0.0, f1[0]) * 0.6 + T.fbm(u, v, 32, 16, 3, seed=123) * 0.4
    col = T.ramp(0.5 + 0.32 * n + 0.18 * lumps, [(0, "#f0bc28"), (0.55, "#f4c836"), (1, "#f8d65e")])
    # pale near-white streaks of barely-mixed white (thin warped bands, mostly on the faces)
    w = T.fbm(u, v, 6, 3, 3, seed=125)
    band = np.abs(np.sin((u * 3 + v * 1.3 + w * 0.6) * 2 * np.pi * 2))
    streak = T.smoothstep(0.06, 0.0, 1 - band) * T.smoothstep(0.2, 0.5, T.fbm(u, v, 5, 3, 3, seed=126))
    col = T.lerp(col, T.srgb("#fbf2d4"), np.clip(streak, 0, 1) * 0.85)
    edge = np.exp(-((v - 0.5) / 0.09) ** 2)
    col = T.lerp(col, T.srgb("#f9df86"), edge * 0.45)                          # softer, paler rims
    # slight browning on a few edges (u-periodic patches; random per-curd u offset varies it)
    brown = edge * T.smoothstep(0.35, 0.65, T.fbm(u, v, 4, 2, 3, seed=127)) * T.smoothstep(0.2, 0.6, T.fbm(u, v, 24, 12, 3, seed=128) + 0.4)
    col = T.lerp(col, T.srgb("#c78a34"), np.clip(brown, 0, 1) * 0.55)
    rough = np.clip(0.38 + 0.12 * n - 0.1 * lumps + 0.2 * brown, 0.2, 0.75)
    hgt = lumps * 1.2e-5 + n * 1.0e-5 + streak * 3e-6
    if sauced:
        sm = T.smoothstep(0.0, 0.35, T.fbm(u, v, 5, 3, 4, seed=131) + 0.12 * (v - 0.4))
        sauce = T.ramp(0.5 + 0.4 * T.fbm(u, v, 20, 10, 3, seed=132), [(0, "#a8280e"), (0.5, "#c23a14"), (1, "#d8561c")])
        col = T.lerp(col, sauce, sm * 0.9)
        rough = np.clip(rough * (1 - sm) + 0.12 * sm, 0.08, 0.7)
        hgt = hgt * (1 - sm) + sm * T.fbm(u, v, 40, 20, 2, seed=133) * 4e-6
    m = L.pbr("FOOD_scrambled_egg_sauced" if sauced else "FOOD_scrambled_egg", base=col, rough=rough,
              normal=T.height_to_normal(hgt, 0.07 / Wt, 0.035 / Ht), coat=0.12 if not sauced else 0.45,
              coat_rough=0.12, spec=0.45,
              extras=dict(sss=list(T.srgb("#ffb428" if not sauced else "#ff7a30")), sss_strength=1.1))
    _mc[key] = m
    return m


def scramble_mats():
    m = _alive("scr")
    if m:
        return m
    runny = L.pbr("FOOD_egg_runny", base=T.srgb("#f0b020"), rough=0.12, coat=0.6, coat_rough=0.03, spec=0.6,
                  extras=dict(sss=list(T.srgb("#ffa020")), sss_strength=0.8))
    _mc["scr"] = (curd_material(False), runny)
    return _mc["scr"]


def wok_z(rho):
    return WOK_R - math.sqrt(max(WOK_R * WOK_R - rho * rho, 0.0))


def curd(rng, a, b, th, nl=12, nm=32):
    """A soft curd: thick rounded sheet / ribbon with a soft outline, rolled or folded over itself.
    Returns verts, faces, per-vertex edge factor, uvs (u offset random per curd)."""
    ph = [rng.uniform(0, 6.28) for _ in range(6)]
    amp = [rng.uniform(0.05, 0.12), rng.uniform(0.04, 0.09), rng.uniform(0.02, 0.05), 0, 0, 0]
    uoff = rng.random()
    verts, edge, uvs = [], [], []
    for i in range(nl + 1):
        t = math.pi * i / nl
        st, ct = math.sin(t), math.cos(t)
        for j in range(nm):
            p = 2 * math.pi * j / nm
            f = 1 + sum(am * math.sin((k + 2) * p + q) for k, (am, q) in enumerate(zip(amp, ph))) * 0.9
            x = a * f * st * math.cos(p)
            y = b * f * st * math.sin(p)
            z = th / 2 * math.copysign(abs(ct) ** 0.45, ct) * (1 - 0.25 * st ** 2)
            z += 0.0009 * st ** 4 * math.sin(4 * p + ph[0]) + 0.0005 * st ** 4 * math.sin(7 * p + ph[1])
            verts.append(Vector((x, y, z)))
            edge.append(st ** 8)
            uvs.append((j / nm + uoff, i / nl))
    faces = []
    for i in range(nl):
        for j in range(nm):
            a0 = i * nm + j
            b0 = i * nm + (j + 1) % nm
            faces.append((a0, b0, b0 + nm, a0 + nm))
    if rng.random() < 0.8:                    # folded over itself in a soft roll
        x0 = rng.uniform(0.0, 0.3) * a
        A = rng.uniform(2.5, 3.0)
    else:                                     # a lifted, curling end
        x0 = rng.uniform(-0.2, 0.1) * a
        A = rng.uniform(1.6, 2.2)
    Rb = th * 0.75 + rng.uniform(0.0025, 0.0045)
    out = []
    for v in verts:
        x, y, z = v.x, v.y, v.z
        s_ = x - x0
        if s_ > 0:
            rho = Rb - z
            al = s_ / Rb
            if al <= A:
                x, z = x0 + rho * math.sin(al), Rb - rho * math.cos(al)
            else:
                rest = s_ - A * Rb
                x = x0 + rho * math.sin(A) + rest * math.cos(A)
                z = Rb - rho * math.cos(A) + rest * math.sin(A)
        z += 0.003 * (y / max(b, 1e-6)) ** 2 + 0.0006 * math.sin(x * 110 + ph[2]) * math.cos(y * 90 + ph[3])
        out.append(Vector((x, y, z)))
    P = np.array([tuple(v) for v in out])
    sd = rng.randint(0, 10000)
    disp = np.stack([fbm3(P, 120, 3, sd + k * 7) for k in range(3)], -1) * 0.0011
    disp[:, 2] *= 1.4
    out = [Vector(tuple(p + d)) for p, d in zip(P, disp)]
    return out, faces, edge, uvs


def _curd_specs(rng, count, radius):
    """Mixed sizes 2-5 cm: ~1/3 ribbons (long, narrow), the rest torn sheets. Big ones first (bottom)."""
    specs = []
    for k in range(count):
        L_ = rng.uniform(0.020, 0.050)
        if rng.random() < 0.35:
            a, b = L_ / 2, L_ / 2 * rng.uniform(0.32, 0.45)
        else:
            a, b = L_ / 2, L_ / 2 * rng.uniform(0.6, 0.85)
        th = rng.uniform(0.0045, 0.0075) * (0.75 + 0.25 * L_ / 0.05)
        specs.append([a, b, th])
    specs.sort(key=lambda q: -q[0])
    out = []
    for k, (a, b, th) in enumerate(specs):
        big = k < count * 0.55
        rr = radius * (math.sqrt(rng.uniform(0.25, 1.0)) if big else math.sqrt(rng.random()) * 0.75)
        rr = max(0.0, min(rr, radius - a * 0.6))
        ang = rng.uniform(0, 2 * math.pi)
        out.append((rr * math.cos(ang), rr * math.sin(ang), a, b, th))
    return out


def _curd_pile(rng, specs, base_fn, half):
    """Drop curds one by one onto base_fn(rho) and each other. Each curd is lowered to rest, then
    DRAPED: wherever its underside would sink into the pile it is lifted (top/bottom vertex pairs move
    together, correction smoothed), so nothing pokes through. Returns list of (verts, faces, uvs)."""
    cell = 0.0015
    G = int(2 * (half + 0.03) / cell)
    gx = (np.arange(G) - G / 2 + 0.5) * cell
    GX, GY = np.meshgrid(gx, gx, indexing="ij")
    base = np.vectorize(base_fn)(np.hypot(GX, GY))
    pile = base.copy()
    out = []
    nl, nm = 12, 32
    for (cx, cy, a, b, th) in specs:
        pile_s = pile.copy()                                # spatially smoothed copy for the drape test
        for _ in range(2):
            pile_s = (np.roll(pile_s, 1, 0) + np.roll(pile_s, -1, 0) + np.roll(pile_s, 1, 1) + np.roll(pile_s, -1, 1) + pile_s * 4) / 8
        pile_s = np.maximum(pile_s, pile - 0.0008)
        vs, fs, ed, uv = curd(rng, a, b, th, nl, nm)
        Rm = Matrix.Rotation(rng.uniform(0, 6.28), 3, "Z") @ Matrix.Rotation(rng.uniform(-0.15, 0.15), 3, "X")
        P = np.array([tuple(Rm @ v) for v in vs]) + np.array([cx, cy, 0.0])
        ix = np.clip((P[:, 0] / cell + G / 2).astype(int), 0, G - 1)
        iy = np.clip((P[:, 1] / cell + G / 2).astype(int), 0, G - 1)
        # rest on the pile at a low percentile (settles into hollows), then drape
        P[:, 2] += float(np.percentile(pile[ix, iy] - P[:, 2], 60))
        need = pile_s[ix, iy] + 0.0004 - P[:, 2]
        lift = np.zeros(len(P))
        for i in range(nl + 1):
            for j in range(nm):
                k1, k2 = i * nm + j, (nl - i) * nm + j
                c = max(need[k1], need[k2], 0.0)
                lift[k1] = max(lift[k1], c)
                lift[k2] = max(lift[k2], c)
        req = lift.reshape(nl + 1, nm)
        L2 = req.copy()
        for _ in range(10):                                 # smooth in both directions, never below the need
            pad = np.vstack([L2[:1], L2, L2[-1:]])
            sm = (np.roll(L2, 1, 1) + np.roll(L2, -1, 1) + pad[:-2] + pad[2:] + L2 * 2) / 6
            L2 = np.maximum(sm, req)
        for _ in range(4):                                  # final relax (tiny residual overlap allowed)
            pad = np.vstack([L2[:1], L2, L2[-1:]])
            L2 = (np.roll(L2, 1, 1) + np.roll(L2, -1, 1) + pad[:-2] + pad[2:] + L2 * 4) / 8
        P[:, 2] += L2.ravel()
        # also lift above the base (wok / counter) everywhere
        bz = np.vectorize(base_fn)(np.hypot(P[:, 0], P[:, 1]))
        P[:, 2] += max(0.0, float(np.max(bz + 0.0002 - P[:, 2])))
        # update the pile with the curd's top surface (dilated one cell)
        ix = np.clip((P[:, 0] / cell + G / 2).astype(int), 0, G - 1)
        iy = np.clip((P[:, 1] / cell + G / 2).astype(int), 0, G - 1)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                np.maximum.at(pile, (np.clip(ix + dx, 0, G - 1), np.clip(iy + dy, 0, G - 1)), P[:, 2])
        out.append(([Vector(tuple(p)) for p in P], fs, uv))
    return out


def _curd_mesh(name, verts, faces, uvs, parent=None):
    ob = L.mesh_obj(name, verts, faces, None, parent)
    me = ob.data
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:                      # per-loop uv, unwrapping the u seam
        us = [uvs[me.loops[li].vertex_index] for li in poly.loop_indices]
        lo = min(u_ for u_, _ in us)
        for li, (u_, v_) in zip(poly.loop_indices, us):
            uvl.data[li].uv = (u_ + 1.0 if u_ - lo > 0.5 else u_, v_)
    me.shade_smooth()
    return ob


def curd_pieces(rnd, count, radius, sauced=False):
    """Public API (wok scramble / final states): `count` curds of mixed size (2-5 cm), scattered at
    random spots within `radius` of the origin, resting on z=0 and draped over each other (no
    interpenetration). Returns unparented Blender mesh objects; each object's location is its spot
    (x, y, 0) and its mesh is relative to that. Blender Z-up. Material: curd_material(sauced)."""
    specs = _curd_specs(rnd, count, radius)
    pile = _curd_pile(rnd, specs, lambda r: 0.0, radius + 0.03)
    mat = curd_material(sauced)
    obs = []
    for k, ((vs, fs, uv), sp) in enumerate(zip(pile, specs)):
        c = Vector((sp[0], sp[1], 0.0))
        ob = _curd_mesh(f"curd_{k}", [v - c for v in vs], fs, uv)
        ob.location = c
        L.set_mat(ob, mat)
        obs.append(ob)
    return obs


def build_scrambled_egg():
    rng = random.Random(SCRAMBLE["seed"])
    root = L.empty("dyn_scrambled_egg", (0, 0, 0))
    M, runny = scramble_mats()
    half = SCRAMBLE["across"] / 2
    specs = _curd_specs(rng, SCRAMBLE.get("count", 20), half - 0.012)
    pile = _curd_pile(rng, specs, wok_z, half)
    allv, allf, allu = [], [], []
    for vs, fs, uv in pile:
        base = len(allv)
        allv += vs
        allf += [tuple(i + base for i in f) for f in fs]
        allu += uv
    ob = _curd_mesh("scrambled_egg", allv, allf, allu, root)
    me = ob.data
    L.set_mat(ob, M)
    # thin glossy film of just-set egg under and between the curds, following the wok curve
    seg, rings = 48, 8
    fv, ff = [(0, 0, wok_z(0) + 0.0007)], []
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    for k in range(1, rings + 1):
        s = k / rings
        for j in range(seg):
            a = 2 * math.pi * j / seg
            rr = (half - 0.020) * s * (1 + 0.12 * math.sin(3 * a + ph[0]) + 0.07 * math.sin(5 * a + ph[1]))
            fv.append((rr * math.cos(a), rr * math.sin(a), wok_z(rr) + 0.0007 + 0.0006 * (1 - s)))
    for j in range(seg):
        ff.append((0, 1 + j, 1 + (j + 1) % seg))
    for k in range(1, rings):
        for j in range(seg):
            a0 = 1 + (k - 1) * seg + j
            b0 = 1 + (k - 1) * seg + (j + 1) % seg
            ff.append((a0, a0 + seg, b0 + seg, b0))
    film = L.mesh_obj("scrambled_egg_film", fv, ff, None, root)
    L.set_mat(film, runny)
    # centre of mass at the origin (vertex mean of the curds is a fair proxy for thin sheets)
    co = np.array([v.co for v in me.vertices])
    c = Vector(co.mean(0))
    for o in (ob, film):
        o.data.transform(Matrix.Translation(-c))
    root["wok_contact_y"] = float(-c.z)       # glTF y of the pile's lowest point (wok bottom centre)
    L.collider(root, "box", (SCRAMBLE["across"], float(np.max(co[:, 2]) - float(co[:, 2].min())), SCRAMBLE["across"] * 0.9),
               offset=(0, float((co[:, 2].max() + co[:, 2].min()) / 2 - c.z), 0), mass=SCRAMBLE["mass"])
    root["grip"] = "centre of mass at origin, +Y up; underside follows a 28 cm wok (sphere R 0.168); wok_contact_y = offset to the wok bottom"
    return root


def _fresh(fn):
    """props_build resets the blend file between builders; drop cached materials/meshes too."""
    def run():
        _mc.clear()
        return fn()
    run.__name__ = fn.__name__
    return run


BUILDERS = {
    "egg": _fresh(build_egg),
    "egg_shell_a": _fresh(build_shell_a),
    "egg_shell_b": _fresh(build_shell_b),
    "egg_carton": _fresh(build_egg_carton),
    "egg_bowl": _fresh(build_egg_bowl),
    "chopsticks": _fresh(build_chopsticks),
    "chopsticks_long": _fresh(build_chopsticks_long),
    "scrambled_egg": _fresh(build_scrambled_egg),
}
