"""Wok contents (SPEC §18/§23/§23a): states scramble / saucy / final as one stylised, appetising mound.
Called from props_cook.build_wok. Cute-stylised food, not photoreal (§23a):
  egg     = crumpled soft omelette sheets (puffy middle, thin ruffled rim, one big fold), vertex-coloured
            lemon-yolk with pale streaks, browned undersides/rims and (final) an orange sauce stain low down;
  tomato  = rounded wedge chunks from a sphere sector (skin arc + cut faces textured with wall/gel/seeds),
            slumped, lying on a cut face so the pulp reads; a few curled skin shreds;
  sauce   = a polar mesh draped over a pile height map, so it fills the gaps and climbs the pieces' edges,
            with an orange oil rim creeping up the wall;
  scallion= short hollow tubes (pale cut faces, dark bore) seated on the pile via the same height map.
Every piece is draped onto the wok floor (conform) and then dropped onto the pile height map, so nothing
pokes through the steel or floats."""
import math
import random
import numpy as np
import bpy
import props_lib as L
import props_tex as T
from props_hero import _mcache

C = T.srgb


# ---------------------------------------------------------------- mesh helpers
def mk_mesh(name, V, F, uv=None, col=None, smooth=True):
    V = np.asarray(V, np.float32)
    ob = L.mesh_obj(name, V, F, uvs=(np.asarray(uv, np.float32) if uv is not None else np.c_[V[:, 0] * 20, V[:, 1] * 20]), smooth=smooth)
    if col is not None:
        set_col(ob, col)
    return ob


def set_col(ob, col):
    me = ob.data
    attr = me.color_attributes.get("Col") or me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    col = np.asarray(col, np.float32)
    c4 = np.concatenate([col, np.ones((len(col), 1), np.float32)], 1)
    attr.data.foreach_set("color", c4.ravel())
    me.color_attributes.active_color = attr


def get_col(ob):
    a = np.zeros(len(ob.data.vertices) * 4, np.float32)
    ob.data.color_attributes["Col"].data.foreach_get("color", a)
    return a.reshape(-1, 4)[:, :3]


def getV(ob):
    a = np.zeros(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def setV(ob, V):
    ob.data.vertices.foreach_set("co", np.asarray(V, np.float32).ravel())
    ob.data.update()


def getN(ob):
    ob.data.update()
    a = np.zeros(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("normal", a)
    return a.reshape(-1, 3)


class Wob:
    """Cheap smooth 2D/3D noise: a few random plane waves, ~[-1, 1]."""

    def __init__(self, rnd, n=4, f=(1.0, 3.0)):
        self.w = []
        for _ in range(n):
            th, ph = rnd.random() * 6.283, rnd.random() * 1.2 - 0.6
            self.w.append((rnd.uniform(*f), math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph), math.sin(ph), rnd.random() * 6.283))
        self.k = 1.0 / math.sqrt(n * 0.5)

    def __call__(self, x, y, z=0.0):
        s = 0.0
        for f, a, b, c, p in self.w:
            s = s + np.sin(f * (a * x + b * y + c * z) + p)
        return s * self.k * 0.7


def rot_xyz(V, rx, ry, rz):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return V @ (Rz @ Ry @ Rx).T


def polar_faces(nring, ns, poles=(True, True)):
    """Faces for [pole_top] + nring rings of ns verts + [pole_bottom]."""
    F = []
    o = 1 if poles[0] else 0
    if poles[0]:
        F += [(0, o + j, o + (j + 1) % ns) for j in range(ns)]
    for i in range(nring - 1):
        a, b = o + i * ns, o + (i + 1) * ns
        F += [(a + j, b + j, b + (j + 1) % ns, a + (j + 1) % ns) for j in range(ns)]
    if poles[1]:
        pb = o + nring * ns
        a = o + (nring - 1) * ns
        F += [(pb, a + (j + 1) % ns, a + j) for j in range(ns)]
    return F


# ---------------------------------------------------------------- pile height map
class Pile:
    """Height map of the wok floor + everything placed so far (2 mm cells)."""

    def __init__(self, floor, half=0.11, cell=0.002):
        self.cell, self.half = cell, half
        n = int(2 * half / cell)
        xs = (np.arange(n) + 0.5) * cell - half
        X, Y = np.meshgrid(xs, xs, indexing="ij")
        self.floor = np.vectorize(floor)(np.hypot(X, Y))
        self.h = self.floor.copy()
        self.n = n

    def idx(self, x, y):
        i = np.clip(((np.asarray(x) + self.half) / self.cell).astype(int), 0, self.n - 1)
        j = np.clip(((np.asarray(y) + self.half) / self.cell).astype(int), 0, self.n - 1)
        return i, j

    def at(self, x, y):
        i, j = self.idx(x, y)
        return self.h[i, j]

    def add(self, V, dilate=1):
        i, j = self.idx(V[:, 0], V[:, 1])
        m = np.full_like(self.h, -1.0)
        np.maximum.at(m, (i, j), V[:, 2])
        for _ in range(dilate):
            p = np.pad(m, 1, constant_values=-1.0)
            m = np.max([p[1 + a:self.n + 1 + a, 1 + b:self.n + 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], axis=0)
        self.h = np.maximum(self.h, m)


# ---------------------------------------------------------------- egg: crumpled soft omelette sheet
EGG_PROF = [(0.0, 1.0), (0.35, 1.0), (0.65, 0.93), (0.85, 0.75), (0.96, 0.42), (1.0, 0.0),
            (0.95, -0.5), (0.75, -0.9), (0.4, -1.0), (0.0, -1.0)]


def curd_sheet(rnd, size, th0=0.0065, fold=True, ns=32):
    """Soft scrambled-egg curd as a crumpled omelette fragment: torn lobed outline, puffy middle tapering to a
    thin lacy rim, and (optionally) one big soft fold laid back over the top. The fold is done on the flat
    sheet; puffiness/crumple are then added as a function of the FINAL xy so the flap and the layer under it
    bulge together (no self-intersection). Returns (obj, attrs): per-vertex rho (0 centre..1 rim), side
    (+1 top / -1 underside, flipped on the folded flap) for colouring."""
    ex = rnd.uniform(1.05, 1.4)
    ph = [rnd.random() * 6.283 for _ in range(8)]
    k_r = rnd.choice((4, 5, 6))
    ruff = size * rnd.uniform(0.09, 0.14)
    dome = th0 * rnd.uniform(0.6, 1.0)
    crum = Wob(rnd, 3, (2.2 / size, 3.6 / size))
    crum2 = Wob(rnd, 3, (4.5 / size, 6.5 / size))
    V, rho, side, rf = [], [], [], []
    for p, zf in EGG_PROF:
        ring = [0.0] if p == 0.0 else [2 * math.pi * j / ns for j in range(ns)]
        for th in ring:
            Rt = size * (1 + 0.1 * math.sin(2 * th + ph[0]) + 0.08 * math.sin(3 * th + ph[1]) + 0.04 * math.sin(5 * th + ph[2]) + 0.015 * math.sin(9 * th + ph[5]))
            x, y = p * Rt * math.cos(th) * ex, p * Rt * math.sin(th)
            thick = th0 * (1 - 0.55 * p * p)
            V.append([x, y, 0.5 * zf * thick])
            rho.append(p)
            side.append(zf)
            rf.append(ruff * p ** 4 * math.sin(k_r * th + ph[3]))
    V = np.array(V)
    side = np.array(side)
    rf = np.array(rf)
    F = polar_faces(len(EGG_PROF) - 2, ns)
    if fold:  # roll a flap up and back over the top around a soft hinge of radius rb
        a = rnd.random() * 6.283
        d = np.array([math.cos(a), math.sin(a)])
        s = V[:, :2] @ d
        s0 = np.percentile(s, rnd.uniform(45, 62))
        al = rnd.uniform(2.4, 3.0)
        rb = th0 * rnd.uniform(0.6, 0.75)
        k = s - s0
        z = V[:, 2]
        sel = k > 0
        th_ = np.minimum(k / rb, al)
        e = np.maximum(k - rb * al, 0.0)
        ns_ = s0 + (rb - z) * np.sin(th_) + e * math.cos(al)
        nz = rb - (rb - z) * np.cos(th_) + e * math.sin(al)
        V[sel, 0] += (ns_[sel] - s[sel]) * d[0]
        V[sel, 1] += (ns_[sel] - s[sel]) * d[1]
        V[sel, 2] = nz[sel]
        flip = sel & (th_ > math.pi / 2)
        side = np.where(flip, -side, side)
        rf = np.where(sel, np.abs(rf), rf)
    rr = np.hypot(V[:, 0] / ex, V[:, 1]) / size
    V[:, 2] += dome * np.clip(1 - rr * rr, 0, 1) ** 0.7 + rf + size * (0.07 * crum(V[:, 0], V[:, 1]) + 0.03 * crum2(V[:, 0], V[:, 1])) * np.clip(rr + 0.3, 0, 1)
    V[:, 2] -= V[:, 2].min()
    ob = mk_mesh("curd", V, F)
    return ob, dict(rho=np.array(rho), side=side)


def egg_colours(rnd, V, N, rho, side, cool=False):
    """Lemon-yolk base (AgX + the FOOD_ saturation lift push it to warm yolk) varying golden..lemon, bright
    tops, a few pale set-white streaks, browned undersides and toasty rim spots (lacy edge)."""
    n1 = Wob(rnd, 5, (150, 380))
    n2 = Wob(rnd, 3, (120, 260))
    n3 = Wob(rnd, 6, (450, 900))
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    t = np.clip(0.5 + 0.7 * n1(x, y, z), 0, 1)[:, None]
    col = C(EGG["y0"]) * (1 - t) + C(EGG["y1"]) * t
    top = (np.clip(N[:, 2], 0, 1) ** 2)[:, None] * (side > 0)[:, None]
    col = col * (1 - 0.22 * top) + C(EGG["hi"]) * 0.22 * top
    streak = np.clip(1 - np.abs(n2(x, y, z)) / 0.12, 0, 1)[:, None] * (side > -0.3)[:, None]
    col = col * (1 - 0.6 * streak) + C(EGG["white"]) * 0.6 * streak
    spot = np.clip(0.4 + 1.0 * n3(x, y, z), 0, 1)
    brown = (np.clip(-side, 0, 1) * 0.7 * (0.3 + 0.7 * spot) + np.clip((rho - 0.82) / 0.15, 0, 1) * 0.6 * spot)[:, None]
    col = col * (1 - brown) + C(EGG["brown"]) * brown
    return col


EGG = dict(y0="#e2d000", y1="#f2e200", hi="#fff890", white="#fffbe8", brown="#d08a10", stain="#e85c08")


# ---------------------------------------------------------------- tomato: rounded slumped wedge chunk
def cube_grid(n):
    """Subdivided cube surface: welded verts on [-1,1]^3 (n x n quads per face), outward quads."""
    idx, V, F = {}, [], []

    def vid(p):
        k = tuple(int(round(c * n)) for c in p)
        if k not in idx:
            idx[k] = len(V)
            V.append([c / n for c in k])
        return idx[k]
    for ax in range(3):
        for sgn in (-1, 1):
            u_ax, v_ax = [a for a in range(3) if a != ax]
            if sgn < 0:
                u_ax, v_ax = v_ax, u_ax
            for i in range(n):
                for j in range(n):
                    q = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        p = [0.0, 0.0, 0.0]
                        p[ax] = sgn
                        p[u_ax] = -1 + 2 * (i + di) / n
                        p[v_ax] = -1 + 2 * (j + dj) / n
                        q.append(vid(p))
                    F.append(tuple(q) if (ax != 1) else tuple(q[::-1]))
    return np.array(V, np.float64), F


TOM = dict(skin="#9a120c", wall="#dc3a28", gel="#f47a52", gel2="#ff9a6a", core="#f08a68", end="#e65038")


def tomato_wedge(rnd, size, slump=0.75):
    """Chunk of a tomato wedge: a rounded subdivided box mapped into a sphere sector, so the skin arc, the two
    cut faces and the core edge are distinct faces; vertex colours put a deep glossy skin on the arc and a
    lighter wall/gel/core gradient on the cut faces. Lies on a cut face so the pulp reads, then slumps."""
    P, F = cube_grid(5)
    # cube_grid winding check: make faces outward
    Rt = size
    w = math.radians(rnd.uniform(62, 80))
    th0 = rnd.uniform(0.5, 0.72)
    m = 3.6
    nrm = (np.abs(P) ** m).sum(1) ** (1 / m)
    Q = P / nrm[:, None] * (np.abs(P).max(1))[:, None]
    a, b, c = Q[:, 0], Q[:, 1], Q[:, 2]
    ph = [rnd.random() * 6.283 for _ in range(3)]
    th = math.pi / 2 - a * th0
    phi = b * w / 2
    r = Rt * (0.16 + 0.84 * (c + 1) / 2) * (1 + 0.05 * np.sin(3 * a + ph[0]) * np.sin(2 * b + ph[1]))
    V = np.c_[r * np.cos(th) * 1.25, r * np.sin(th) * np.sin(phi), r * np.sin(th) * np.cos(phi)]
    # uv = (along, depth) shows the cut-face texture on the two cut faces; ends/core take the flesh band
    # (u clamped inward), the skin arc samples the skin row. Vertex colour = a gentle per-piece tint.
    us, uo, vs = rnd.uniform(0.6, 1.0), rnd.uniform(-0.12, 0.12), rnd.uniform(0.85, 1.1)  # vary the seed pocket per piece
    UV = np.c_[0.5 + uo + us * 0.42 * a, np.where(c > 0.85, 0.97, np.clip(0.5 + vs * c / 2, 0.02, 0.88))]
    end = np.abs(a) > 0.86
    UV[end & (c <= 0.85), 0] = 0.06
    nz = Wob(rnd, 4, (2, 5))
    tint = np.array([1.0, rnd.uniform(0.88, 1.0), rnd.uniform(0.88, 1.0)])
    col = np.tile(tint, (len(V), 1)) * (0.92 + 0.1 * nz(a * 2, b, c * 2))[:, None]
    V = V * (1 + 0.05 * nz(V[:, 0] * 200, V[:, 1] * 200, V[:, 2] * 200))[:, None]
    # lie on a cut face (roll about the long axis) or skin up, then gravity slump
    # rest on one cut face + skin edge with the OTHER cut face (seed pocket) turned up toward the viewer
    q = rnd.random()
    roll = rnd.choice((-1, 1)) * (math.pi / 2 + w / 2 - (rnd.uniform(0.0, 0.3) if q < 0.65 else rnd.uniform(0.5, 0.9))) if q < 0.88 else rnd.uniform(-0.3, 0.3)
    V = rot_xyz(V, roll, rnd.uniform(-0.15, 0.15), 0)
    V[:, 2] -= V[:, 2].min()
    zn = V[:, 2] / V[:, 2].max()
    V[:, 2] = V[:, 2] * slump * (1 - 0.15 * zn)
    cxy = V[:, :2].mean(0)
    V[:, :2] = (V[:, :2] - cxy) * (1 + 0.15 * (1 - zn) ** 2)[:, None]
    V[:, 2] -= V[:, 2].min()
    ob = mk_mesh("tom", V, F, uv=UV, col=col)
    return ob


def tomato_mat():
    """Cut-face texture in the wedge's box coords (u = along the wedge, v = core..skin): pale core, a jelly
    seed pocket with seeds, a red wall band and the deep-red skin row at the top (v > 0.9)."""
    key = ("wf_tom",)
    if key in _mcache:
        return _mcache[key]
    W = L.res(128)
    u, v = T.grid(W, W)
    n = T.fbm(u, v, 4, 4, 3, seed=5101)
    col = T.ramp(np.clip(0.5 + 0.6 * n, 0, 1), [(0, "#d63a28"), (1, "#e44a32")])
    ell = ((u - 0.5) / 0.36) ** 2 + ((v - 0.44) / 0.22) ** 2 + 0.25 * n
    pocket = T.smoothstep(1.0, 0.8, ell)
    gel = T.ramp(np.clip(ell, 0, 1), [(0, "#ffa070"), (0.7, "#fb8656"), (1, "#f06a44")])
    col = T.lerp(col, gel, pocket)
    rnd = np.random.default_rng(5104)
    seeds = np.zeros_like(u)
    for k in range(9):
        cu, cv = 0.5 + 0.27 * (k / 8 - 0.5) * 2, 0.44 + (0.07 if k % 2 else -0.06) + rnd.uniform(-0.02, 0.02)
        d = ((u - cu) / 0.028) ** 2 + ((v - cv) / 0.045) ** 2
        seeds = np.maximum(seeds, T.smoothstep(1.0, 0.5, d))
    col = T.lerp(col, T.srgb("#ffe0a0"), seeds * 0.9)
    core = T.smoothstep(0.2, 0.06, v)
    col = T.lerp(col, T.srgb("#f2967a"), core * 0.8)
    wall = T.smoothstep(0.7, 0.8, v)
    col = T.lerp(col, T.srgb("#d0301f"), wall)
    sk = T.smoothstep(0.9, 0.95, v)
    col = T.lerp(col, T.srgb("#9a120c"), sk)
    m = L.pbr("FOOD_wok_tomato_cooked", base=col, rough=0.26, coat=0.55, coat_rough=0.1, vertex_color=True,
              extras=dict(sss=list(T.srgb("#ff4a26")), sss_strength=0.9, translucent=1, food_sat=1.3))
    _mcache[key] = m
    return m


def skin_curl(rnd):
    """A curled shred of tomato skin: thin strip rolled ~1.3 turns (double-sided)."""
    n, m = 12, 3
    Lk = rnd.uniform(0.011, 0.016)
    wd = rnd.uniform(0.0045, 0.006)
    turns = rnd.uniform(0.9, 1.5) * math.pi
    rc = rnd.uniform(0.0022, 0.003)
    V, UV = [], []
    for i in range(n):
        s = i / (n - 1)
        a = s * turns
        r = rc * (1 - 0.35 * s)
        x0, z0 = r * math.sin(a) + s * Lk * 0.35, r * (1 - math.cos(a))
        for j in range(m):
            t = j / (m - 1) - 0.5
            V.append([x0, t * wd * (1 - 0.3 * s), z0 + 0.0003 * math.sin(t * 6)])
            UV.append([s, 1.0])
    F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)]
    V = np.array(V)
    V = rot_xyz(V, rnd.uniform(-0.3, 0.3), rnd.uniform(-0.4, 0.4), rnd.random() * 6.28)
    V[:, 2] -= V[:, 2].min()
    return mk_mesh("skin", V, F, uv=UV)


# ---------------------------------------------------------------- scallion: short hollow tube
def scallion_tube(rnd, pale=False):
    ns = 10
    ro = rnd.uniform(0.003, 0.0046)
    wall = min(0.0011, ro * 0.3)
    ri = ro - wall
    hh = rnd.uniform(0.0024, 0.0034)
    ov = rnd.uniform(1.0, 1.25)
    if pale:
        c_out, c_cut, c_in = C("#e6f0c8"), C("#f6fae4"), C("#c4d8a0")
    else:
        g = rnd.uniform(0.0, 1.0)
        c_out = C("#5fae3a") * (1 - g * 0.3) + C("#7cc24a") * g * 0.3
        c_cut, c_in = C("#a8dc78"), C("#3c8424")
    # faces: outer wall, inner wall, top cut, bottom cut (separate verts for crisp colours)
    loops = [((ro, -hh / 2), (ro, hh / 2), c_out, 1), ((ri, hh / 2), (ri, -hh / 2), c_in, 1),
             ((ro, hh / 2), (ri, hh / 2), c_cut, 1), ((ri, -hh / 2), (ro, -hh / 2), c_cut, 1)]
    V, F, CO = [], [], []
    for (r0, z0), (r1, z1), cc, _ in loops:
        b = len(V)
        for j in range(ns):
            a = 2 * math.pi * j / ns
            ca, sa = math.cos(a) * ov, math.sin(a) / ov
            V.append([r0 * ca, r0 * sa, z0])
            V.append([r1 * ca, r1 * sa, z1])
            CO += [cc, cc]
        F += [(b + 2 * j, b + 2 * ((j + 1) % ns), b + 2 * ((j + 1) % ns) + 1, b + 2 * j + 1) for j in range(ns)]
    V = np.array(V)
    return mk_mesh("scal", V, F, col=np.array(CO)), hh


# ---------------------------------------------------------------- sauce: draped polar mesh
def sauce_mesh(rnd, pile, floor, Rs, base, dome, cling, nr=16, ns=48, oil_rim=True):
    ph = [rnd.random() * 6.283 for _ in range(4)]
    edge = lambda th: Rs * (1 + 0.07 * math.sin(3 * th + ph[0]) + 0.05 * math.sin(5 * th + ph[1]) + 0.025 * math.sin(9 * th + ph[2]))
    V, CO, ZB = [], [], []
    rhos = [0.0] + [((i + 1) / nr) ** 0.8 for i in range(nr)]
    for i, p in enumerate(rhos):
        ring = [0.0] if p == 0 else [2 * math.pi * j / ns for j in range(ns)]
        for th in ring:
            r = p * edge(th)
            x, y = r * math.cos(th), r * math.sin(th)
            prof = min(1.0, (1 - p) / 0.12) ** 0.6  # rounded meniscus edge
            zb = floor(r) + 0.0003 + (base * prof + dome * max(0.0, 1 - p * p) ** 1.2) * prof
            zp = float(pile.at(x, y)) - 0.0012
            z = max(zb, min(zp, zb + cling * prof))
            V.append([x, y, z])
            ZB.append(zb)
            rim = max(0.0, (p - 0.88) / 0.12)
            CO.append(rim)
    V = np.array(V)
    F = polar_faces(nr, ns, poles=(True, False))
    # smooth heights a little (inner rings only), never below the bare sauce layer
    ZB = np.array(ZB)
    for _ in range(2):
        Z = V[:, 2].copy()
        for i in range(1, nr):
            o = 1 + (i - 1) * ns
            ring = Z[o:o + ns]
            inner = Z[o - ns:o] if i > 1 else Z[0]
            nb = (np.roll(ring, 1) + np.roll(ring, -1) + inner + Z[o + ns:o + 2 * ns]) / 4
            V[o:o + ns, 2] = np.maximum(0.5 * ring + 0.5 * nb, ZB[o:o + ns])
    rim = np.array(CO)[:, None]
    n = Wob(rnd, 5, (120, 260))
    t = np.clip(0.5 + 0.6 * n(V[:, 0], V[:, 1]), 0, 1)[:, None]
    col = C("#b82a16") * (1 - t) + C("#cc3a1e") * t
    if oil_rim:
        col = col * (1 - rim * 0.85) + C("#e8703a") * rim * 0.85
    return mk_mesh("sauce", V, F, col=col)


def vc_mat(name, rough, coat=0.0, coat_rough=0.1, sss=None, sss_strength=0.5, sat=None, double_sided=False, translucent=False):
    key = ("wf_vc", name)
    if key not in _mcache:
        ex = {}
        if sss:
            ex.update(sss=list(T.srgb(sss)), sss_strength=sss_strength)
        if sat:
            ex["food_sat"] = sat
        if translucent:
            ex["translucent"] = 1
        _mcache[key] = L.pbr(name, base=(1, 1, 1), rough=rough, coat=coat, coat_rough=coat_rough, vertex_color=True,
                             double_sided=double_sided, extras=ex or None)
    return _mcache[key]


def egg_mat(name):
    key = ("wf_egg", name)
    if key not in _mcache:
        W = L.res(128)
        u, v = T.grid(W, W)
        h = T.fbm(u, v, 7, 7, 4, seed=5201) + 0.4 * T.fbm(u, v, 16, 16, 3, seed=5202)
        _mcache[key] = L.pbr(name, base=(1, 1, 1), rough=0.32, coat=0.45, coat_rough=0.08, vertex_color=True,
                             normal=T.height_to_normal(h * 0.0005, 0.05 / W, 0.05 / W),
                             emissive=T.srgb("#ffd000"), emissive_strength=0.06,
                             extras=dict(sss=list(T.srgb("#ffd000")), sss_strength=0.35, food_sat=EGG_SAT))
    return _mcache[key]


# ---------------------------------------------------------------- build
def build_contents(cont, oil, t, depth, R, fb):
    floor = lambda r_: t + depth * (max(0.0, r_ - fb) / (R - fb)) ** 1.7

    # per state: (#egg, egg size range, #tomato, tomato size, tomato slump, sauce (Rs, base, dome, cling) or None,
    #             #scallion (+ on wall), #skin curls, mound radius)
    STATES = {
        "scramble": dict(egg=12, es=(0.0085, 0.024), tom=0, sauce=None, scal=0, wall=0, curls=0, Rm=0.058),
        "saucy": dict(egg=0, tom=13, ts=(0.017, 0.027), slump=0.66, sauce=(0.066, 0.0012, 0.0012, 0.0022), scal=0, wall=0, curls=5, Rm=0.045),
        "final": dict(egg=9, es=(0.0085, 0.024), late=5, tom=8, ts=(0.021, 0.026), slump=0.66, sauce=(0.064, 0.0010, 0.0012, 0.0022), scal=11, wall=3, curls=2, Rm=0.06),
    }
    for st, P in STATES.items():
        g = L.state_group(cont, st)
        f2, _ = L.lathe(f"wok_oil_{st}", [(0.0, t + 0.0004), (fb + 0.016, floor(fb + 0.016) + 0.0005)], seg=48, parent=g)
        L.set_mat(f2, oil)
        rnd = random.Random(sum(map(ord, st)) * 7 + 3)
        if st == "scramble" and __import__("os").environ.get("WF_CALIB"):
            _calib(g, t)
            continue
        pile = Pile(floor)
        Rm = P["Rm"]
        # spots: outer ring first, then inward so the pile mounds in the centre
        late = P.get("late", 0)  # tomatoes dropped last, onto the egg pile, so they read on top
        items = [("egg", k) for k in range(P["egg"])] + [("tom", k) for k in range(P["tom"] - late)]
        rnd.shuffle(items)
        n_it = len(items)
        spots = []
        for k in range(n_it):
            a = k * 2.39996 + rnd.uniform(-0.3, 0.3)
            r = Rm * math.sqrt((k + 0.5) / n_it) * rnd.uniform(0.85, 1.0)
            spots.append((r, a))
        spots.sort(key=lambda s: -s[0])
        eggs, toms, egg_attr = [], [], []
        pairs = list(zip(items, spots)) + [(("tom", k), (Rm * rnd.uniform(0.15, 0.7), rnd.random() * 6.283)) for k in range(late)]
        for (kind, k), (r, a) in pairs:
            if kind == "egg":
                lo, hi = P["es"]
                size = lo * (hi / lo) ** (rnd.random() ** 0.6)
                ob, at = curd_sheet(rnd, size, th0=min(0.009, 0.0045 + 0.2 * size) * rnd.uniform(0.9, 1.1), fold=(size > 0.012 and rnd.random() < 0.65))
            else:
                lo, hi = P["ts"]
                ob = tomato_wedge(rnd, rnd.uniform(lo, hi), slump=P["slump"] * rnd.uniform(0.9, 1.1))
            V = getV(ob)
            tl = 0.35 if kind == "egg" else 0.12
            V = rot_xyz(V, rnd.uniform(-tl, tl), rnd.uniform(-tl, tl), rnd.random() * 6.283)
            V[:, 2] -= V[:, 2].min()
            cx, cy = r * math.cos(a), r * math.sin(a)
            V[:, 0] += cx
            V[:, 1] += cy
            # keep the piece on the floor/wall: conform (drape) to the floor under each vertex
            V[:, 2] += np.vectorize(floor)(np.hypot(V[:, 0], V[:, 1]))
            need = pile.at(V[:, 0], V[:, 1]) - V[:, 2]
            lift = max(0.0, float(np.percentile(need, 88))) * rnd.uniform(0.6, 0.8)
            V[:, 2] += lift
            setV(ob, V)
            pile.add(V)
            (eggs if kind == "egg" else toms).append(ob)
            if kind == "egg":
                egg_attr.append(at)
        # colours
        for ob, at in zip(eggs, egg_attr):
            V, N = getV(ob), getN(ob)
            set_col(ob, egg_colours(rnd, V, N, at["rho"], at["side"]))
        for ob in eggs + toms:  # cheap occlusion: darken surfaces tucked under another piece / a fold
            V = getV(ob)
            occ = np.clip((pile.at(V[:, 0], V[:, 1]) - V[:, 2] - 0.0015) / 0.006, 0, 1)[:, None]
            cl = get_col(ob)  # tint toward warm brown, not black (darkened yellow reads olive)
            set_col(ob, cl * (1 - 0.45 * occ) + cl * C("#e09000") * 0.25 * occ)
        sauce = None
        if P["sauce"]:
            Rs, base, dome, cling = P["sauce"]
            sauce = sauce_mesh(rnd, pile, floor, Rs, base, dome, cling)
            sV = getV(sauce)
            # sauce surface height lookup (for egg stains + scallion seating)
            spile = Pile(floor)
            spile.add(sV, dilate=1)
            if st == "final":  # orange sauce stain where the egg meets the sauce
                from mathutils import kdtree
                tv = np.concatenate([getV(o) for o in toms]) if toms else np.zeros((1, 3))
                kd = kdtree.KDTree(len(tv))
                for i_, v_ in enumerate(tv):
                    kd.insert(v_, i_)
                kd.balance()
                for ob in eggs:  # low edges dipped in sauce + smears where tomato touches the egg
                    V = getV(ob)
                    cl = get_col(ob)
                    sz = spile.at(V[:, 0], V[:, 1])
                    w_ = np.clip(1 - (V[:, 2] - sz) / 0.009, 0, 1) ** 1.1
                    dt = np.array([kd.find(v_)[2] for v_ in V])
                    bl = Wob(rnd, 4, (250, 500))
                    w2 = np.clip(1 - dt / 0.011, 0, 1) * np.clip(0.7 + 0.8 * bl(V[:, 0], V[:, 1], V[:, 2]), 0, 1)
                    w_ = np.maximum(w_, 0.85 * w2)[:, None]
                    set_col(ob, cl * (1 - 0.8 * w_) + C(EGG["stain"]) * 0.8 * w_)
            pile.add(sV, dilate=0)
            sauce.name = f"wok_sauce_{st}"
            sauce.data.name = sauce.name
            sauce.parent = g
            L.set_mat(sauce, vc_mat("FOOD_tomato_sauce", 0.1, coat=1.0, coat_rough=0.04, sss="#e8401a", sss_strength=0.8, sat=1.25))
        # tomato skin curls on the sauce/pile
        curls = []
        for k in range(P["curls"]):
            a = rnd.random() * 6.283
            r = Rm * rnd.uniform(0.3, 0.95)
            ob = skin_curl(rnd)
            V = getV(ob)
            V[:, 0] += r * math.cos(a)
            V[:, 1] += r * math.sin(a)
            V[:, 2] += float(np.median(pile.at(V[:, 0], V[:, 1]))) - 0.0008
            setV(ob, V)
            curls.append(ob)
        # scallion: seated in the pile/sauce; a few stuck to the wok wall
        sc_g, sc_w = [], []
        for k in range(P["scal"] + P["wall"]):
            on_wall = k >= P["scal"]
            pale = (k % 4 == 1) and not on_wall
            ob, hh = scallion_tube(rnd, pale)
            a = rnd.random() * 6.283
            if on_wall:
                r = rnd.uniform(P["sauce"][0] + 0.004, P["sauce"][0] + 0.012)
                dz = 0.004
                slope = math.atan((floor(r + dz) - floor(r)) / dz)
                tilt = (0.0, slope, a)
            else:
                r = Rm * 0.9 * math.sqrt(rnd.random())
                tilt = (rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), rnd.random() * 6.283)
            V = getV(ob)
            if on_wall:
                V = rot_xyz(V, 0, -slope, 0)
                V = rot_xyz(V, 0, 0, a)
            else:
                V = rot_xyz(V, *tilt)
            cx, cy = r * math.cos(a), r * math.sin(a)
            V[:, 0] += cx
            V[:, 1] += cy
            if on_wall:
                V[:, 2] += floor(r) + hh * 0.3
            else:
                V[:, 2] += float(np.percentile(pile.at(V[:, 0], V[:, 1]), 60)) + hh * 0.05
            setV(ob, V)
            (sc_w if pale else sc_g).append(ob)
        groups = ((toms, "tomato", tomato_mat),
                  (eggs, "egg", lambda: egg_mat("FOOD_wok_egg_sauced" if st == "final" else "FOOD_wok_egg")),
                  (curls, "skin", lambda: vc_mat("FOOD_tomato_skin_curl", 0.2, coat=0.6, coat_rough=0.08, sss="#ff3018", sss_strength=0.8, double_sided=True)),
                  (sc_g, "greens", lambda: vc_mat("FOOD_scallion_ring", 0.32, coat=0.3, coat_rough=0.1, sss="#7ac040", sss_strength=0.6)),
                  (sc_w, "whites", lambda: vc_mat("FOOD_scallion_ring", 0.32, coat=0.3, coat_rough=0.1, sss="#7ac040", sss_strength=0.6)))
        for parts, nm, mk in groups:
            if not parts:
                continue
            if nm == "skin":
                for ob in parts:
                    set_col(ob, np.tile(C("#b8221a"), (len(ob.data.vertices), 1)))
            j = L.join(parts, f"wok_{nm}_{st}")
            j.parent = g
            j.data.materials.clear()
            L.set_mat(j, mk())


EGG_SAT = 2.0


def _calib(g, t):  # TEMP colour calibration swatches
    import os
    if not os.environ.get("WF_CALIB"):
        return
    R = dict(rough=0.34, coat=0.3, coat_rough=0.1)
    E = lambda c, k: dict(R, emissive=C(c), emissive_strength=k)
    sw = [("#e0dc00", 2.0, R, True), ("#e0dc00", 2.0, E("#ffd000", 0.08), True), ("#e0dc00", 2.0, E("#ffd000", 0.2), True), ("#c8c400", 2.4, E("#ffc800", 0.15), True),
          ("#f0d800", 1.6, E("#ffd000", 0.12), True), ("#d8d000", 2.0, E("#ffe000", 0.3), False), ("#b0a800", 2.6, E("#ffc800", 0.25), False), ("#eee000", 1.8, E("#ffcc00", 0.15), True)]
    for k, (hx, sat, kw, sss) in enumerate(sw):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.009)
        o = bpy.context.active_object
        o.scale = (1, 1, 0.45)
        o.location = (-0.03 + 0.02 * (k % 4), -0.012 + 0.024 * (k // 4), t + 0.004)
        L.bake_transform(o)
        o.data.shade_smooth()
        o.name = f"calib{k}"
        o.parent = g
        ex = dict(food_sat=sat)
        if sss:
            ex.update(sss=list(C("#ffb800")), sss_strength=0.45)
        L.set_mat(o, L.pbr(f"FOOD_calib{k}", base=C(hx), extras=ex, **kw))
