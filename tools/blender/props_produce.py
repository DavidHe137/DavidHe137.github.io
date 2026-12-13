"""Produce unit (props track): tomatoes, green onions, noodles. SPEC §18 (dish, object permanence).

Builders (BUILDERS dict, run via props_build.py --only <key>):
  tomato_states   -> dyn_tomato            states whole / scored / blanched / peeling / peeled
  tomato_wedge    -> dyn_tomato_wedge      1 of 8 wedges of a peeled tomato (gel + seeds in the locule)
  tomato_skin     -> dyn_tomato_skin       curled peel strip (goes to the compost bowl)
  fruit_bowl      -> prop_fruit_bowl       wooden bowl + 5 whole tomatoes, socket_fruit_<i>
  scallion_bunch  -> dyn_scallion_bunch    6 green onions + rubber band; states whole / rinsed
  scallion_whites -> dyn_scallion_whites   pile of white rings (fills one little dish)
  scallion_greens -> dyn_scallion_greens   pile of green rings
  scallion_dishes -> prop_scallion_dishes  two little dishes, each with a `level` morph pile
  noodle_bundle   -> dyn_noodle_bundle     dried wheat noodles, paper band
  noodles_cooked  -> dyn_noodles_cooked    glossy nest of cooked noodles

Conventions: modelled in Blender Z-up (W() converts world coords). dyn_* at the origin, food origin at the
centre of mass, +Y (glTF) up. Sizes/masses: docs/facts/props_produce.json. Notes: docs/agent-notes/props-produce.md.
Tunables are the UPPERCASE dicts below (SPEC §21: parameters at the top).
"""
import math
import random
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler
import props_lib as L
import props_tex as T
from props_lib import W

try:
    import props_layout as _LAY
except Exception:  # manifest missing -> defaults below
    _LAY = None

# ------------------------------------------------------------------ parameters
TOM = dict(R=0.0325, c=0.0285, cols=40, rows=26, arm=0.013, mass=0.13)  # R: equator radius, c: half height
BOWL = dict(pos=(-0.70, 0.92, -0.48), R=0.13, H=0.062, wall=0.007)
DISHES = dict(pos=(-0.62, 0.92, -0.12), R=0.038, H=0.02, gap=0.086, white_rings=80, green_rings=140)
SCAL = dict(n=6, length=0.30, white=0.06, d=0.0085, band_x=0.042, wilted=2)
NOOD = dict(bundle_len=0.26, bundle_d=0.02, band_w=0.04, band_text=("手工挂面", "精制小麦面条"), strand_d=0.0012, cooked_d=0.0015, nest_R=0.06, nest_H=0.036, strands=38)

_mc = {}


def _pos(name, default):
    if _LAY is not None and name in _LAY.PROPS:
        return W(*_LAY.PROPS[name]["pos"])
    return W(*default)


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def grid_obj(name, P, U, parent=None, weld=True, smooth_=True):
    """P: (nv, nu, 3) points, U: (nv, nu, 2) uvs. Quad grid, rows i, cols j."""
    nv, nu = P.shape[:2]
    verts = P.reshape(-1, 3)
    faces = []
    for i in range(nv - 1):
        for j in range(nu - 1):
            a = i * nu + j
            faces.append((a, a + 1, a + 1 + nu, a + nu))
    ob = L.mesh_obj(name, verts, faces, U.reshape(-1, 2), parent, smooth_)
    if weld:
        L.weld_seam(ob, 1e-7)
    return ob


def renorm_v(ob, Lv):
    """Sweep UV v is metres along the path; rescale to 0..1."""
    uvl = ob.data.uv_layers[0]
    a = np.zeros(len(uvl.data) * 2, np.float32)
    uvl.data.foreach_get("uv", a)
    a[1::2] /= max(Lv, 1e-6)
    uvl.data.foreach_set("uv", a)


def tri_count(root):
    n = 0
    st = [root]
    while st:
        o = st.pop()
        st.extend(o.children)
        if o.type == "MESH":
            n += sum(len(p.vertices) - 2 for p in o.data.polygons)
    return n


# ====================================================================== TOMATO SHAPE
class TomShape:
    """Vine-ripe tomato surface. th: angle, t: 0 bottom (blossom end) .. 1 top (stem). Blender coords, centre ~ origin."""

    def __init__(self, R=TOM["R"], c=TOM["c"], seed=0):
        self.R, self.c = R, c
        r = random.Random(seed)
        self.ph = [r.uniform(0, 6.283) for _ in range(5)]
        self.nl = r.choice([5, 5, 6, 4])
        self.amp = r.uniform(0.022, 0.034)
        ts = np.linspace(0, 1, 400)
        rr, zz = self.prof(ts)
        self.Lp = float(np.sum(np.hypot(np.diff(rr), np.diff(zz))))
        self.ztop = float(self.prof(np.array([1.0]))[1][0])
        self.zbot = float(self.prof(np.array([0.0]))[1][0])

    def prof(self, t):
        R, c = self.R, self.c
        a = np.pi * t
        r = R * np.sin(a)
        z = -c * np.cos(a)
        z = z + c * 0.07 * T.smoothstep(0.32, 0.0, t)          # flatter blossom end
        z = z - R * 0.20 * T.smoothstep(0.80, 1.0, t) ** 1.2      # stem dimple
        r = r * (1 + 0.03 * T.smoothstep(0.5, 0.75, t) * T.smoothstep(0.98, 0.8, t))  # fuller shoulders
        return r, z

    def pts(self, th, t):
        th = np.asarray(th, np.float64)
        t = np.asarray(t, np.float64)
        r, z = self.prof(t)
        k = np.sin(np.pi * t) ** 0.6
        top = T.smoothstep(0.3, 0.97, t)
        p = self.ph
        dr = r * (self.amp * np.cos(self.nl * th + p[0]) * (0.25 + top) + 0.010 * np.cos(3 * th + p[1]) + 0.016 * np.cos(th + p[2])) * k
        z = z + self.R * 0.018 * np.cos(th + p[3]) * np.sin(np.pi * t)
        rr = r + dr
        return np.stack([rr * np.cos(th), rr * np.sin(th), z], -1)

    def frame(self, th, t, e=1e-4):
        P = self.pts(th, t)
        Pt = (self.pts(th, np.minimum(t + e, 1)) - self.pts(th, np.maximum(t - e, 0)))
        Pa = (self.pts(th + e, t) - self.pts(th - e, t))
        n = np.cross(Pa, Pt)
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        Pt /= np.linalg.norm(Pt, axis=-1, keepdims=True) + 1e-12
        return P, Pt, n


def _peel_fold(S, thp, th_, s, rf, tipc, f):
    """Peeled petal: a semicircular fold of radius rf at the hinge latitude th_, then the petal mirrors the
    skin above the hinge, standing off by 2 rf plus an outward tip curl."""
    H, d, n = S.frame(np.array(thp), np.array(th_))
    d = -d
    sa = math.pi * rf
    if s <= sa:
        return H + d * rf * math.sin(s / rf) + n * rf * (1 - math.cos(s / rf))
    s2 = s - sa
    tm = min(0.97, th_ + s2 / S.Lp)
    Pm, _, nm = S.frame(np.array(thp), np.array(tm))
    q = s2 / max(1e-6, th_ * S.Lp - sa)
    wav = 0.0007 * math.sin(11 * f + 7 * q + 3 * th_) * q
    return Pm + nm * (2 * rf + tipc * q ** 2.0 + 0.0025 * f * f * q + wav)


def _peel_curl(S, thp, th_, s, kap, phimax, f, seed):
    """Peeled petal lifting off from the base: leaves the hinge toward the pole, curls outward with curvature kap
    (1/m) up to phimax rad, then runs straight; crumpled by a small two-frequency ripple."""
    H, d, n = S.frame(np.array(thp), np.array(th_))
    d = -d
    s0 = phimax / kap
    if s <= s0:
        q = H + d * math.sin(kap * s) / kap + n * (1 - math.cos(kap * s)) / kap
        ph = kap * s
    else:
        q = H + d * math.sin(phimax) / kap + n * (1 - math.cos(phimax)) / kap
        q = q + (s - s0) * (math.cos(phimax) * d + math.sin(phimax) * n)
        ph = phimax
    nl = -math.sin(ph) * d + math.cos(ph) * n
    crum = 0.0008 * math.sin(310 * s + 7 * f + seed) * math.sin(170 * s - 4.3 * f + 2 * seed) + 0.0006 * math.sin(9 * f + seed) * f
    return q + nl * crum * min(1.0, s / 0.004)


def tomato_skin_surface(name, S, parent, kind="whole", t_h=None, gap=0.0, cols=None, rows=None, seed=0, mode="lift", lift=None, rf=0.0016, tipc=None,
                        kap=None, phimax=None, narrow=0.0):
    """Skin as 4 strips between the X-cut arms (arms at 45/135/225/315 deg). Attached parts weld into one surface.
    t_h[k]: strip k is free for t < t_h[k]; mode 'lift' (blanched corners lift by lift[k]) or 'fold' (peeled back).
    gap: full slit width (m) at the X (0 for whole/scored)."""
    cols = cols or TOM["cols"]
    rows = rows or TOM["rows"]
    nper = cols // 4
    t_h = t_h or [0, 0, 0, 0]
    lift = lift or [0.0012] * 4
    tipc = tipc or [0.006] * 4
    t_arm = TOM["arm"] / S.Lp
    rnd = random.Random(seed)
    # rows: denser near the bottom (where the cut and peel happen)
    ts = np.array([(i / rows) ** 1.25 for i in range(rows + 1)])
    obs = []
    for k in range(4):
        thc = k * np.pi / 2
        tear = [max(t_arm, t_h[k], t_h[(k - 1) % 4]), max(t_arm, t_h[k], t_h[(k + 1) % 4])]  # left, right edges
        P = np.zeros((rows + 1, nper + 1, 3))
        U = np.zeros((rows + 1, nper + 1, 2))
        for i, t in enumerate(ts):
            rh = max(S.R * math.sin(math.pi * t), 1e-6)
            for j in range(nper + 1):
                f = -1 + 2 * j / nper  # -1 left edge .. +1 right edge
                side = 0 if f < 0 else 1
                g = 0.0
                if gap > 0 and t < tear[side]:
                    w = gap * 0.5 * (1 - smooth(0.6 * tear[side], tear[side], t)) + 0.00012
                    g = min(math.pi / 4, math.asin(min(1.0, w / rh)))
                thp = thc + f * (math.pi / 4 - g)
                if mode == "curl" and t < t_h[k]:  # free petals are narrower than the quarter (torn edges)
                    s_n = (t_h[k] - t) * S.Lp
                    thp = thc + (thp - thc) * (1 - narrow * smooth(0, 0.008, s_n))
                U[i, j] = (thp / (2 * math.pi), t)
                if t < t_h[k] - 1e-9:
                    s_ = (t_h[k] - t) * S.Lp
                    if mode == "lift":  # blanched: corners at the X lift off the flesh
                        Pp, _, n = S.frame(np.array(thp), np.array(t))
                        P[i, j] = Pp + n * (lift[k] * (1 - t / t_h[k]) ** 1.6 * (0.6 + 0.4 * abs(f)))
                    elif mode == "curl":  # peeling: petals lift off from the base and curl outward
                        P[i, j] = _peel_curl(S, thp, t_h[k], s_, kap[k], phimax[k], f, k * 1.7 + seed)
                    else:  # fold back over the hinge (kept for reference)
                        P[i, j] = _peel_fold(S, thp, t_h[k], s_, rf, tipc[k], f)
                else:
                    P[i, j] = S.pts(np.array(thp), np.array(t))
        obs.append(grid_obj(f"{name}_s{k}", P, U, parent, weld=False))
    ob = L.join(obs, name)
    L.weld_seam(ob, 2e-6)
    return ob


def _skin_inner_mat():
    if "skin_in" not in _mc:
        u, v = T.grid(L.res(256), L.res(256))
        n = T.fbm(u, v, 8, 8, 4, seed=419)
        col = T.ramp(np.clip(0.5 + 0.5 * n, 0, 1), [(0, "#c8503a"), (1, "#e07a5c")])
        _mc["skin_in"] = L.pbr("FOOD_tomato_skin_inner", base=col, rough=np.clip(0.62 + 0.1 * n, 0, 1).astype(np.float32),
                               extras=dict(sss=list(T.srgb("#ff5a30")), sss_strength=1.0))
    return _mc["skin_in"]


def inner_skin_layer(sk, parent, name, off=0.00012):
    """Matte pale underside of the skin: a flipped copy pushed inward (single-sided skin + this = two-sided petal)."""
    ob = L.instance_copy(sk, name, parent, share=False)
    me = ob.data
    for v in me.vertices:
        v.co = v.co - v.normal * off
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    L.set_mat(ob, _skin_inner_mat())
    return ob


def tomato_flesh_surface(name, S, parent, t_max=1.0, inset=0.0004, cols=None, rows=None):
    cols = cols or TOM["cols"]
    rows = rows or TOM["rows"]
    nr = max(4, int(round(rows * t_max ** 0.8)))
    ts = np.array([t_max * (i / nr) ** 1.25 for i in range(nr + 1)])
    th = np.linspace(0, 2 * np.pi, cols + 1)
    TH, TT = np.meshgrid(th, ts)
    P, _, n = S.frame(TH, TT)
    P = P - n * inset
    U = np.stack([TH / (2 * np.pi), TT], -1)
    return grid_obj(name, P, U, parent)


# ---------------------------------------------------------------- tomato textures
def _skin_tex(S, kind):
    """kind: whole | scored | blanched. Returns material."""
    key = ("skin", kind)
    if key in _mc:
        return _mc[key]
    Wt, Ht = L.res(1024), L.res(512)
    u, v = T.grid(Wt, Ht)
    th = 2 * np.pi * u
    n1 = T.fbm(u, v, 6, 3, 5, seed=411)
    n2 = T.fbm(u, v, 24, 10, 4, seed=412)
    streak = T.fbm(u, v, 40, 3, 3, seed=413)  # meridional streaks on the shoulders
    shoulder = T.smoothstep(0.55, 0.93, v)
    # body: vine-ripe red, kept a touch below max saturation (AgX pushes it anyway)
    col = T.ramp(np.clip(0.5 + 0.32 * n1 + 0.12 * n2, 0, 1), [(0, "#7c120a"), (0.5, "#961c10"), (1, "#a82a16")])
    # darker, slightly brown/orange shoulders with fine radial streaks
    sh = shoulder * (0.55 + 0.45 * np.clip(0.5 + streak, 0, 1))
    col = T.lerp(col, T.srgb("#5e1e0c"), sh * 0.55)
    col = T.lerp(col, T.srgb("#8a4a18"), T.smoothstep(0.88, 0.985, v) * 0.35 * np.clip(0.6 + n2, 0, 1))
    # stem scar ring (hidden mostly by the calyx) and blossom-end star
    col = T.lerp(col, T.srgb("#6a5a28"), T.smoothstep(0.985, 0.998, v) * 0.8)
    bl = T.smoothstep(0.03, 0.0, v)
    col = T.lerp(col, T.srgb("#b07a4a"), bl * 0.7)
    # sparse pale specks
    fl = T.worley(u, v, 190, 90, seed=414)
    speck = T.smoothstep(0.13, 0.04, fl[0]) * (fl[2] > 0.72) * T.smoothstep(0.98, 0.9, v)
    col = T.lerp(col, T.srgb("#c87048"), speck * 0.12)
    # low-frequency brightness mottling
    col = col * (0.94 + 0.10 * T.fbm(u, v, 3, 2, 3, seed=415))[..., None]
    rough = 0.34 + 0.05 * n2 + 0.05 * shoulder + 0.10 * speck + 0.1 * bl
    # micro relief: tiny pores + faint waviness
    pores = T.worley(u, v, 260, 120, seed=416)
    hgt = 0.000006 * n2 + 0.0000035 * T.smoothstep(0.25, 0.0, pores[0]) + 0.000004 * speck
    Lp = S.Lp
    rh = np.maximum(S.R * np.sin(np.pi * v), 0.002)
    t_arm = TOM["arm"] / Lp
    if kind in ("scored", "blanched", "peel"):
        phi = np.mod(th - np.pi / 4, np.pi / 2)
        da = np.minimum(phi, np.pi / 2 - phi)
        rh2 = S.R * np.sin(np.pi * v)
        dp = rh2 * np.sin(da)  # metres from the nearest arm line
        rho = v * Lp
        armlen = TOM["arm"] * (1 + 0.06 * T.fbm(u, v, 8, 4, 2, seed=417))
        inarm = T.smoothstep(armlen, armlen - 0.0015, rho)
    if kind == "scored":
        w = 0.00034 * (0.4 + 0.6 * inarm)
        slit = T.smoothstep(w, w * 0.45, dp) * inarm
        lip = T.smoothstep(w * 3.0, w, dp) * inarm * (1 - slit)
        col = T.lerp(col, T.srgb("#d8603e"), slit)
        col = T.lerp(col, col * 1.25, lip * 0.4)
        rough = rough * (1 - slit * 0.6)
        hgt = hgt - 0.00025 * slit + 0.00003 * lip
    if kind in ("blanched", "peel"):
        # looser, glossier, darker skin; wrinkles parallel to the cut edges near the X, fading outward
        col = col * np.array([0.9, 0.82, 0.8], np.float32)
        near = np.exp(-dp / 0.0028) * T.smoothstep(armlen + 0.006, armlen - 0.002, rho)
        wav = np.sin(2 * np.pi * dp / 0.0009 + 3 * n2) * near
        loose = T.ridged(u, v, 30, 18, 3, seed=418) * T.smoothstep(0.45, 0.0, v)
        hgt = hgt + 0.00004 * wav + 0.00002 * loose
        rough = 0.17 + 0.04 * n2 + 0.05 * shoulder
        col = T.lerp(col, T.srgb("#c86040"), near * 0.18)
        if kind == "peel":
            rough = rough + 0.12 + 0.08 * T.smoothstep(0.45, 0.0, v)
            col = T.lerp(col, T.srgb("#c8402a"), T.smoothstep(0.45, 0.0, v) * 0.35)  # thin peeled skin glows lighter

    C = 2 * np.pi * S.R
    nrm = T.height_to_normal(hgt, C / Wt * np.maximum(np.sin(np.pi * v), 0.05), Lp / Ht)
    m = L.pbr(f"FOOD_tomato_skin_{kind}", base=col, rough=np.clip(rough, 0.08, 0.9).astype(np.float32), normal=nrm,
              double_sided=(kind == "blanched"),
              extras=dict(sss=list(T.srgb("#ff3a18")), sss_strength={"blanched": 0.7, "peel": 1.1}.get(kind, 0.55)))
    _mc[key] = m
    return m


def _flesh_mat(S):
    if "flesh" in _mc:
        return _mc["flesh"]
    Wt, Ht = L.res(1024), L.res(512)
    u, v = T.grid(Wt, Ht)
    th = 2 * np.pi * u
    n1 = T.fbm(u, v, 5, 3, 5, seed=431)
    n2 = T.fbm(u, v, 30, 12, 3, seed=432)
    col = T.ramp(np.clip(0.5 + 0.35 * n1, 0, 1), [(0, "#7e1206"), (0.5, "#8e1a0a"), (1, "#9c2410")])
    # septa / vascular bundles show through as paler meridian lines (4-5 locules) plus a fine network
    sep = np.zeros_like(u)
    for k in range(5):
        a = k * 2 * np.pi / 5 + 0.3 + 0.12 * T.fbm(u, v, 3, 6, 2, seed=433 + k)
        d = np.abs(np.angle(np.exp(1j * (th - a))))
        sep = np.maximum(sep, np.exp(-(d * np.maximum(np.sin(np.pi * v), 0.02) / 0.045) ** 2))
    vein = T.smoothstep(0.82, 1.0, T.ridged(u, v, 34, 8, 3, seed=434)) * 0.6
    col = T.lerp(col, T.srgb("#c0482c"), np.clip(sep * 0.16 + vein * 0.1, 0, 1))
    col = T.lerp(col, T.srgb("#c89050"), T.smoothstep(0.965, 0.995, v) * 0.7)  # stem scar / core
    col = T.lerp(col, T.srgb("#e8a070"), T.smoothstep(0.025, 0.0, v) * 0.8)
    rough = 0.48 + 0.06 * n2 + 0.08 * T.smoothstep(0.93, 0.99, v)
    pits = T.worley(u, v, 220, 100, seed=436)
    hgt = 0.000014 * n2 + 0.000004 * vein + 0.000004 * T.smoothstep(0.3, 0.0, pits[0])
    C = 2 * np.pi * S.R
    nrm = T.height_to_normal(hgt, C / Wt * np.maximum(np.sin(np.pi * v), 0.05), S.Lp / Ht)
    m = L.pbr("FOOD_tomato_flesh", base=col, rough=np.clip(rough, 0.4, 0.65).astype(np.float32), normal=nrm, spec=0.45,
              extras=dict(sss=list(T.srgb("#ff3a18")), sss_strength=0.75))
    _mc["flesh"] = m
    return m


def _calyx_mat():
    if "calyx" in _mc:
        return _mc["calyx"]
    u, v = T.grid(L.res(128), L.res(256))
    n = T.fbm(u, v, 4, 8, 4, seed=441)
    rib = np.exp(-((np.abs(np.angle(np.exp(1j * 2 * np.pi * (u - 0.25)))) / 0.35) ** 2))  # dark mid rib (top face)
    col = T.ramp(np.clip(0.5 + 0.4 * n, 0, 1), [(0, "#2e3816"), (0.6, "#3c4a1c"), (1, "#4c5824")])
    col = T.lerp(col, T.srgb("#2c3814"), rib * 0.5)
    dry = T.smoothstep(0.55, 1.0, v) * np.clip(0.6 + 0.6 * n, 0, 1)
    col = T.lerp(col, T.srgb("#4e4224"), dry * 0.8)
    m = L.pbr("FOOD_tomato_calyx", base=col, rough=np.clip(0.62 + 0.1 * n, 0, 1).astype(np.float32), sheen=0.5, sheen_tint=(0.75, 0.85, 0.6),
              sheen_rough=0.4, double_sided=True, extras=dict(sss=list(T.srgb("#6a8a2a")), sss_strength=0.35))
    _mc["calyx"] = m
    return m


def _stem_mat():
    if "stem" not in _mc:
        _mc["stem"] = L.pbr("FOOD_tomato_stem", base=T.srgb("#56662a"), rough=0.6, sheen=0.5, sheen_tint=(0.8, 0.9, 0.6),
                            extras=dict(sss=list(T.srgb("#7a9a30")), sss_strength=0.3))
        _mc["stem_cut"] = L.pbr("FOOD_tomato_stem_cut", base=T.srgb("#a8a060"), rough=0.7)
    return _mc["stem"], _mc["stem_cut"]


def tomato_calyx(name, S, parent, seed=0, wilt=0.0):
    """Dried star calyx: 5-6 thin sepals following the shoulder, tips curling up and twisting, plus a cut stem stub."""
    rnd = random.Random(seed + 7)
    ns = rnd.choice([5, 5, 6])
    parts = []
    a0 = rnd.uniform(0, 6.28)
    for k in range(ns):
        a = a0 + k / ns * 2 * math.pi + rnd.uniform(-0.25, 0.25)
        ln = rnd.uniform(0.010, 0.0155)
        curl = rnd.uniform(0.0015, 0.004) * (1 - 0.6 * wilt)
        bend = rnd.uniform(-0.35, 0.35)
        path = []
        for s in np.linspace(0, 1, 9):
            arc = 0.0015 + ln * s
            t = 1 - arc / S.Lp
            aa = a + bend * s * s
            P, _, n = S.frame(np.array(aa), np.array(t))
            lift = 0.0006 + curl * s ** 3 + 0.0006 * math.sin(math.pi * s) * rnd.uniform(0.3, 1)
            path.append(tuple(P + n * lift))
        w0 = rnd.uniform(0.0034, 0.0042)
        sep, meta = L.sweep(f"{name}_sep{k}", path, lambda t, w0=w0: (w0 * (1 - t ** 1.15) * (0.75 + 0.25 * math.sin(math.pi * min(1, t * 2.5))) + 0.0002, 0.00022 + 0.00018 * (1 - t)), seg=6)
        renorm_v(sep, meta["L"])
        parts.append(sep)
    cal = L.join(parts, name + "_calyx")
    cal.parent = parent
    L.set_mat(cal, _calyx_mat())
    # stem stub: short, slightly bent, cut end disc
    zt = S.ztop
    bx, by = rnd.uniform(-1, 1) * 0.0012, rnd.uniform(-1, 1) * 0.0012
    path = [(0, 0, zt - 0.0015), (0, 0, zt + 0.002), (bx * 0.5, by * 0.5, zt + 0.0055), (bx, by, zt + 0.008)]
    st, meta = L.sweep(name + "_stem", path, lambda t: 0.0017 - 0.00035 * t + 0.0005 * (1 - min(1, t * 4)), seg=8)
    renorm_v(st, meta["L"])
    sm, sc = _stem_mat()
    L.mat_by_faces(st, [sm, sc], lambda i, c, n: 1 if c.z > zt + 0.0075 and n.z > 0.7 else 0)
    st.parent = parent
    return cal, st


# ---------------------------------------------------------------- tomato states
def tomato_whole(name, parent, S, seed=0, kind="whole"):
    g = L.empty(name, (0, 0, 0), parent, size=0.005)
    sk = tomato_skin_surface(name + "_skin", S, g, seed=seed)
    L.set_mat(sk, _skin_tex(S, kind))
    tomato_calyx(name, S, g, seed=seed)
    return g


def build_tomato_states():
    root = L.empty("dyn_tomato", (0, 0, 0))
    S = TomShape(seed=3)
    # whole
    g = L.state_group(root, "whole")
    tomato_whole("tom_whole", g, S, seed=3)
    # scored: X slit on the bottom (texture + normal), same geometry
    g = L.state_group(root, "scored")
    tomato_whole("tom_scored", g, S, seed=3, kind="scored")
    # blanched: skin flaps at the X lift and part, flesh shows; glossier wrinkled skin
    g = L.state_group(root, "blanched")
    ta = TOM["arm"] / S.Lp
    sk = tomato_skin_surface("tom_blanched_skin", S, g, t_h=[ta * 0.85, ta * 0.95, ta * 0.8, ta * 0.9], gap=0.0022,
                             mode="lift", lift=[0.0012, 0.0016, 0.0009, 0.0014])
    L.set_mat(sk, _skin_tex(S, "blanched"))
    fl = tomato_flesh_surface("tom_blanched_flesh", S, g, t_max=ta * 1.4)
    L.set_mat(fl, _flesh_mat(S))
    tomato_calyx("tom_blanched", S, g, seed=3, wilt=0.5)
    # peeling: 4 petals peeled back to different heights, curling outward
    g = L.state_group(root, "peeling")
    th_ = [0.40, 0.34, 0.30, 0.37]
    sk = tomato_skin_surface("tom_peeling_skin", S, g, t_h=th_, gap=0.003, mode="curl", kap=[150, 175, 140, 160], phimax=[2.9, 3.1, 2.6, 3.0],
                             narrow=0.55, seed=3)
    L.set_mat(sk, _skin_tex(S, "peel"))
    inner_skin_layer(sk, g, "tom_peeling_skin_inner")
    fl = tomato_flesh_surface("tom_peeling_flesh", S, g, t_max=min(1.0, max(th_) + 0.08))
    L.set_mat(fl, _flesh_mat(S))
    tomato_calyx("tom_peeling", S, g, seed=3, wilt=0.5)
    # peeled: wet translucent flesh, no calyx (stem scar shows)
    g = L.state_group(root, "peeled")
    fl = tomato_flesh_surface("tom_peeled_flesh", S, g, t_max=1.0, inset=0.0003)
    L.set_mat(fl, _flesh_mat(S))
    # halved / quartered: the peeled tomato cut through the stem axis, pieces lying on their backs, cut faces up
    for st, n_ in (("halved", 2), ("quartered", 4)):
        g = L.state_group(root, st)
        pieces = []
        for k in range(n_):
            span = 2 * math.pi / n_
            th0 = k * span
            ob = wedge_mesh(f"tom_{st}_{k}", S, g, rows=20, ncol=12 if n_ == 2 else 8, ns=8, th0=th0, span=span)
            thm = th0 + span / 2
            # radial bisector -> straight down (skin on the board), tomato axis -> along x
            M = Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(-thm, 4, "Z")
            ob.data.transform(M)
            zs = np.array([v.co.z for v in ob.data.vertices])
            if n_ == 2:
                off = Vector((0.0, (k - 0.5) * 2 * (S.R + 0.005), -zs.min()))
                ob.data.transform(Matrix.Rotation(0.12 * (k - 0.5), 4, "Z"))
            else:
                off = Vector((((k % 2) - 0.5) * 0.064, ((k // 2) - 0.5) * 0.05, -zs.min()))
                ob.data.transform(Matrix.Rotation(0.15 * (k - 1.5), 4, "Z"))
            ob.data.transform(Matrix.Translation(off))
            pieces.append(ob)
        allv = np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in pieces])
        cen = Vector((float(allv[:, 0].mean()), float(allv[:, 1].mean()), float(np.mean([mesh_centroid(o).z for o in pieces]))))
        for o in pieces:
            o.data.transform(Matrix.Translation(-cen))
    root["states"] = ["whole", "scored", "blanched", "peeling", "peeled", "halved", "quartered"]
    root["state"] = "whole"
    root["grip"] = "centre of mass at origin, +Y up (stem up, X cut on the bottom)"
    L.collider(root, "sphere", (TOM["R"],), mass=TOM["mass"])
    return root



# ---------------------------------------------------------------- wedge + skin strip
def mesh_centroid(ob):
    """Volume centroid of a (roughly closed) mesh in its local coords (signed tetrahedra)."""
    me = ob.data
    me.calc_loop_triangles()
    V = np.array([v.co[:] for v in me.vertices])
    tris = np.array([t.vertices[:] for t in me.loop_triangles])
    a, b, c = V[tris[:, 0]], V[tris[:, 1]], V[tris[:, 2]]
    vol = np.einsum("ij,ij->i", a, np.cross(b, c)) / 6
    if abs(vol.sum()) < 1e-12:
        return Vector(V.mean(0))
    cen = ((a + b + c) / 4 * vol[:, None]).sum(0) / vol.sum()
    return Vector(cen)


def _cut_fields(s, t, face, S, shp=None, cooked=False):
    """Meridional cut through a peeled tomato. s: 0 axis .. 1 skin, t: 0 bottom .. 1 top. face 0: through a locule,
    face 1: closer to a septum. Returns colour (...,3), roughness, height (m). cooked: softer, darker, saucier."""
    r, z = S.prof(t)
    r = np.maximum(r, 1e-4)
    x = s * r                       # metres from the axis
    dskin = (1 - s) * r             # metres from the outer surface
    per = 0.0062 + 0.0008 * T.fbm(s, t, 2, 3, 2, seed=451 + face) if np.ndim(s) else 0.0062
    cr = 0.0048 + 0.0012 * np.sin(np.pi * t)
    if face == 0:
        t0, t1, x0, x1 = 0.12, 0.87, cr, r - per
    else:
        t0, t1, x0, x1 = 0.2, 0.78, cr + 0.0025, r - per - 0.001
    edge = np.minimum.reduce([x - x0, x1 - x, (t - t0) * S.Lp * 0.8, (t1 - t) * S.Lp * 0.8])
    loc = T.smoothstep(-0.0002, 0.0012, edge)
    C = (lambda a, b: T.srgb(b if cooked else a))
    # outer wall: deep red at the surface grading to a lighter pink-red toward the chamber
    col = T.lerp(C("#b8301c", "#a8280e"), C("#de6048", "#c4401c"), T.smoothstep(0.0, per, dskin))
    col = T.lerp(col, C("#e8806a", "#cc5028"), T.smoothstep(per * 0.8, per, dskin) * 0.7)
    colu = T.smoothstep(cr + 0.001, cr - 0.001, x)
    col = T.lerp(col, C("#e2785e", "#c84c26"), colu * 0.85)                                       # columella / septa
    core = T.smoothstep(0.0013, 0.0004, x) * T.smoothstep(0.08, 0.2, t)
    col = T.lerp(col, C("#f2c4a4", "#d88a58"), core * 0.85)                                      # pale core line
    col = T.lerp(col, C("#ecb488", "#d49060"), colu * T.smoothstep(0.82, 0.96, t) * 0.8)         # core under the stem scar
    col = T.lerp(col, C("#a82410", "#9c200c"), T.smoothstep(0.0010, 0.0, dskin) * 0.6)          # peeled outer face
    gel = T.lerp(C("#b8401c", "#b4421a"), C("#d0682c", "#c4642a"), T.smoothstep(0.0, 0.005, edge))
    col = T.lerp(col, gel, loc)
    h = loc * 0.0006 * T.smoothstep(0.0, 0.004, edge) ** 0.5
    rough = (0.36 if not cooked else 0.3) - (0.24 if not cooked else 0.12) * loc
    if np.ndim(s) and shp is not None:
        # seeds: worley cells in metric (x, z) space; yellow-green teardrops in a greenish jelly halo
        fx = 1.0 / 0.0031
        f1, f2, cid, dx, dy = T.worley(x * fx / 64, (z - S.zbot) * fx / 64, 64, 64, seed=455 + face, jitter=0.8)
        ang = cid * 6.283
        ex = (dx * np.cos(ang) + dy * np.sin(ang)) / 0.42
        ey = (-dx * np.sin(ang) + dy * np.cos(ang)) / 0.28
        sd = np.sqrt(ex * ex + ey * ey)
        near_pl = T.smoothstep(cr + 0.013, cr + 0.002, x)
        keep = (cid > 1 - 0.95 * near_pl - 0.15) * T.smoothstep(0.0006, 0.002, edge)
        seed_m = T.smoothstep(1.0, 0.72, sd) * loc * keep
        halo = T.smoothstep(2.1, 1.0, sd) * loc * keep * (1 - seed_m)
        col = T.lerp(col, C("#b8a040", "#b07a2a"), halo * 0.55)
        col = T.lerp(col, C("#d8d06a", "#c8a85a"), seed_m * 0.95)
        col = T.lerp(col, C("#8a8a30", "#8a6a28"), seed_m * T.smoothstep(0.6, 1.0, sd) * 0.6)
        h = h + seed_m * 0.00025 * np.sqrt(np.clip(1 - sd * sd, 0, 1))
        rough = rough + 0.2 * seed_m
    return col, rough, h


def _cut_tex(S, cooked=False):
    """(colour, rough, height) for the two cut faces side by side: u 0..0.5 face 0, 0.5..1 face 1."""
    Wt, Ht = L.res(1024), L.res(512)
    u, v = T.grid(Wt, Ht)
    out_c = np.zeros((Ht, Wt, 3), np.float32)
    out_r = np.zeros((Ht, Wt), np.float32)
    out_h = np.zeros((Ht, Wt), np.float32)
    for f in (0, 1):
        sub = slice(0, Wt // 2) if f == 0 else slice(Wt // 2, Wt)
        c, r, h = _cut_fields(u[:, sub] * 2 - f, v[:, sub], f, S, shp=True, cooked=cooked)
        out_c[:, sub], out_r[:, sub], out_h[:, sub] = c, r, h
    n = T.fbm(u, v, 12, 12, 3, seed=459)
    out_c *= (0.95 + 0.08 * n)[..., None]
    return out_c, np.clip(out_r + 0.03 * n, 0.06, 0.8).astype(np.float32), out_h


def _cut_mat(S):
    if "cut" in _mc:
        return _mc["cut"]
    c, r, h = _cut_tex(S)
    Wt, Ht = c.shape[1], c.shape[0]
    nrm = T.height_to_normal(h, S.R / (Wt / 2), (S.ztop - S.zbot) / Ht, wrap_u=False)
    m = L.pbr("FOOD_tomato_cut", base=c, rough=r, normal=nrm, spec=0.5, extras=dict(sss=list(T.srgb("#ff5a28")), sss_strength=1.0))
    _mc["cut"] = m
    return m


def wedge_mesh(name, S, parent=None, rows=None, ncol=8, ns=12, atlas=False, th0=0.0, span=math.pi / 4):
    """Solid 1/8 wedge of a peeled tomato (tomato frame, axis +Z Blender). Rounded back = the flesh surface,
    two flat cut faces through the axis. atlas=False: 2 material slots (flesh outer, cut faces).
    atlas=True: one UV atlas (cut faces in u 0..0.5, outer back in u 0.5..1) for single-material use."""
    rows = rows or TOM["rows"]
    th1 = th0 + span
    ts = np.array([(i / rows) for i in range(rows + 1)])
    th = np.linspace(th0, th1, ncol + 1)
    TH, TT = np.meshgrid(th, ts)
    P, _, n = S.frame(TH, TT)
    P = P - n * 0.0003
    Uo = np.stack([TH / (2 * np.pi), TT], -1) if not atlas else np.stack([0.5 + 0.5 * (TH - th0) / span, TT], -1)
    outer = grid_obj(name + "_outer", P, Uo, parent, weld=False)
    zax = 0.5 * (P[:, 0, 2] + P[:, -1, 2])
    faces = []
    for f, j, nrm in ((0, 0, np.array([math.sin(th0), -math.cos(th0), 0.0])), (1, ncol, np.array([-math.sin(th1), math.cos(th1), 0.0]))):
        ss = np.linspace(0, 1, ns + 1)
        G = np.zeros((rows + 1, ns + 1, 3))
        U = np.zeros((rows + 1, ns + 1, 2))
        for i in range(rows + 1):
            ax = np.array([0.0, 0.0, zax[i]])
            for k, sv in enumerate(ss):
                q = ax + sv * (P[i, j] - ax)
                _, _, hh = _cut_fields(np.array(sv), np.array(ts[i]), f if not atlas else 0, S)
                G[i, k] = q + nrm * float(hh)
                U[i, k] = (sv * 0.5 + (0.5 * f if not atlas else 0.0), ts[i])
        if f == 1:
            G, U = G[:, ::-1], U[:, ::-1]  # winding so the face points outward
        faces.append(grid_obj(f"{name}_cut{f}", G, U, parent, weld=False))
    if not atlas:
        for o, idx in [(outer, 0)] + [(fo, 1) for fo in faces]:
            o.data.materials.clear()
            o.data.materials.append(_flesh_mat(S))
            o.data.materials.append(_cut_mat(S))
            for p_ in o.data.polygons:
                p_.material_index = idx
    body = L.join([outer] + faces, name)
    L.weld_seam(body, 2e-6)
    body.data.set_sharp_from_angle(angle=math.radians(40))
    cen = mesh_centroid(body)
    body.data.transform(Matrix.Translation(-cen))
    return body


def build_tomato_wedge():
    """One of 8 wedges of a peeled tomato. Tomato frame (axis vertical), origin at the centre of mass."""
    root = L.empty("dyn_tomato_wedge", (0, 0, 0))
    S = TomShape(seed=3)
    wedge_mesh("tomato_wedge", S, root)
    root["grip"] = "centre of mass at origin; tomato axis along +Y (stem end up), rounded back faces +X/-Z diagonal, cut faces in the planes z=0 and x=-z"
    L.collider(root, "box", (0.022, 0.056, 0.022), mass=TOM["mass"] / 8)
    return root


# ---------------------------------------------------------------- helpers for other builders (wok, plating)
def cooked_wedge_material():
    """Single material for cooked_wedge(): saucy deep red-orange back + softened cut faces with seed cavities."""
    if "cooked_wedge" in _mc:
        return _mc["cooked_wedge"]
    S = TomShape(seed=3)
    c, r, h = _cut_tex(S, cooked=True)
    Ht, Wt = r.shape
    half = Wt // 2
    u, v = T.grid(Wt - half, Ht)
    n = T.fbm(u, v, 6, 8, 4, seed=561)
    back = T.ramp(np.clip(0.5 + 0.5 * n, 0, 1), [(0, "#8c1a08"), (0.6, "#a82a10"), (1, "#c04418")])
    back = T.lerp(back, T.srgb("#c86a2a"), T.smoothstep(0.6, 1.0, T.fbm(u, v, 14, 14, 3, seed=562)) * 0.3)  # sauce sheen spots
    c[:, half:] = back
    r[:, half:] = np.clip(0.24 + 0.08 * n, 0.1, 0.6)
    h[:, half:] = 0.00002 * T.fbm(u, v, 20, 20, 3, seed=563)
    nrm = T.height_to_normal(h, S.R / half, (S.ztop - S.zbot) / Ht, wrap_u=False)
    m = L.pbr("FOOD_tomato_cooked_wedge", base=c, rough=r, normal=nrm, spec=0.55, extras=dict(sss=list(T.srgb("#ff4a20")), sss_strength=0.9))
    _mc["cooked_wedge"] = m
    return m


def cooked_wedge(rnd=None, name="cooked_wedge", parent=None):
    """A soft, slightly slumped cooked tomato wedge at the origin (solid, seed cavities on the cut faces).
    Low-poly (~0.6k tris) for many copies in the wok. rnd: random.Random for per-copy variation.
    Returns the Blender mesh object (material cooked_wedge_material(), origin at its centre of mass, lying on
    one cut face: the face's plane is local z=0 side down... use as is and rotate freely)."""
    rnd = rnd or random.Random(0)
    S = TomShape(R=TOM["R"] * rnd.uniform(0.9, 1.05), c=TOM["c"] * rnd.uniform(0.9, 1.05), seed=rnd.randint(0, 999))
    ob = wedge_mesh(name, S, parent, rows=12, ncol=4, ns=5, atlas=True)
    me = ob.data
    # soften: a few smoothing passes round the cut edges; then slump (lower, wider toward the bottom) and wobble
    bm = bmesh.new()
    bm.from_mesh(me)
    for _ in range(2):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.45, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me)
    bm.free()
    zs = np.array([v.co.z for v in me.vertices])
    z0, z1 = zs.min(), zs.max()
    ph = rnd.uniform(0, 6.28)
    for v in me.vertices:
        q = (v.co.z - z0) / max(1e-6, z1 - z0)
        sp = 1.0 + 0.12 * (1 - q)
        v.co.x *= sp
        v.co.y *= sp
        v.co.z = z0 + (v.co.z - z0) * rnd.uniform(0.78, 0.86)
        v.co += Vector((0.0006 * math.sin(140 * v.co.y + ph), 0.0006 * math.sin(120 * v.co.z + ph), 0.0005 * math.sin(150 * v.co.x + ph)))
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(55))
    cen = mesh_centroid(ob)
    me.transform(Matrix.Translation(-cen))
    L.set_mat(ob, cooked_wedge_material())
    return ob


def _peel_strip_mat():
    """Thin translucent peeled skin, #E04A2A, wrinkled; single-sided (the matte underside is a separate layer)."""
    if "peel_strip" in _mc:
        return _mc["peel_strip"]
    u, v = T.grid(L.res(512), L.res(512))
    n = T.fbm(u, v, 6, 6, 4, seed=571)
    wr = T.ridged(u, v, 18, 40, 3, seed=572)
    col = T.lerp(T.srgb("#c8361c"), T.srgb("#e8603a"), np.clip(0.55 + 0.4 * n, 0, 1))
    col = T.lerp(col, T.srgb("#E04A2A"), 0.5)
    col = col * (0.9 + 0.15 * wr)[..., None]
    m = L.pbr("FOOD_tomato_peel_strip", base=col, rough=np.clip(0.34 + 0.12 * wr, 0, 1).astype(np.float32),
              normal=T.height_to_normal(0.00003 * wr + 0.00001 * n, 0.03 / u.shape[1], 0.03 / u.shape[0], wrap_u=False),
              extras=dict(sss=list(T.srgb("#ff6a3a")), sss_strength=1.5))
    _mc["peel_strip"] = m
    return m


def build_tomato_skin():
    """A curled strip of blanched tomato skin (one peel petal), for the compost bowl."""
    root = L.empty("dyn_tomato_skin", (0, 0, 0))
    S = TomShape(seed=3)
    Ls, W0 = 0.042, 0.02
    ns, nw = 32, 12
    rnd = random.Random(21)
    P = np.zeros((ns + 1, nw + 1, 3))
    U = np.zeros((ns + 1, nw + 1, 2))
    d, nn, lat = np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, 1.0, 0])
    pos = np.zeros(3)
    ph = 0.0
    prev = 0.0
    for i in range(ns + 1):
        sv = Ls * i / ns
        if i:
            ds = sv - prev
            ph += (40 + 110 * (sv / Ls) ** 1.5) * ds
            pos = pos + (math.cos(ph) * d + math.sin(ph) * nn) * ds
        prev = sv
        tang = math.cos(ph) * d + math.sin(ph) * nn
        nrm = -math.sin(ph) * d + math.cos(ph) * nn
        q = sv / Ls
        w = W0 * 0.5 * (math.sin(math.pi * min(1, (1 - q) * 0.9 + 0.1)) ** 0.7) * (0.85 + 0.15 * math.cos(9 * q))
        twist = 0.6 * q * q
        for j in range(nw + 1):
            f = -1 + 2 * j / nw
            rag = 0.0015 * math.sin(17 * f + 3) * (1 - q) ** 6  # torn base edge
            ll = lat * math.cos(twist) + nrm * math.sin(twist)
            wr = (0.0007 * math.sin(23 * q + 5 * f) * math.sin(math.pi * (f + 1) / 2 * 3 + q * 4)
                  + 0.0003 * math.sin(33 * q + 9 * f + 1.3) + 0.0002 * math.sin(17 * f - 21 * q))
            P[i, j] = pos + ll * f * w + nrm * (0.0035 * f * f + wr) + tang * rag
            U[i, j] = (f * 0.125, 0.45 * (1 - q))
    ob = grid_obj("tomato_skin_strip", P, U, root, weld=False)
    cen = Vector(P.reshape(-1, 3).mean(0))
    ob.data.transform(Matrix.Translation(-cen))
    L.set_mat(ob, _peel_strip_mat())
    inner = inner_skin_layer(ob, root, "tomato_skin_strip_inner", off=0.00015)  # total thickness 0.15 mm
    root["grip"] = "centroid at origin; outer (red) skin faces mostly +Y"
    L.collider(root, "box", (0.03, 0.02, 0.025), mass=0.002)
    return root



# ====================================================================== FRUIT BOWL
def _bowl_inner_z(rho):
    B = BOWL
    ri = B["R"] - B["wall"]
    x = np.clip(np.asarray(rho) / ri, 0, 1)
    return 0.011 + (B["H"] - 0.011) * x ** 2.3


def _wood_mat():
    if "wood" in _mc:
        return _mc["wood"]
    n = L.res(1024)
    u, v = T.grid(n, n)
    span = 0.3
    big = T.fbm(u, v, 3, 3, 4, seed=471)
    x = u * span / 0.0075 + 2.2 * big + 0.25 * T.fbm(u, v, 5, 2, 3, seed=473)
    st = 0.5 + 0.5 * np.sin(2 * np.pi * x)
    late = T.smoothstep(0.6, 0.98, st) ** 1.4
    fine = T.fbm(u, v, 160, 6, 3, seed=474)  # pores / fine streaks along the grain (v)
    col = T.lerp(T.srgb("#7c5030"), T.srgb("#55331c"), np.clip(late * 0.75 + 0.12 * fine, 0, 1))
    col = col * (1 + 0.1 * T.fbm(u, v, 4, 4, 3, seed=475))[..., None]
    h = late * 0.00003 + fine * 0.00001
    ray = T.smoothstep(0.75, 1.0, T.fbm(u, v, 90, 6, 3, seed=472))  # medullary flecks
    col = T.lerp(col, col * 1.15, ray * 0.3)
    rough = 0.42 + 0.12 * late - 0.06 * ray
    m = L.pbr("WOOD_fruit_bowl", base=col, rough=np.clip(rough, 0.2, 0.8).astype(np.float32), normal=T.height_to_normal(h, span / n, span / n),
              coat=0.25, coat_rough=0.35)
    _mc["wood"] = m
    return m


def _planar_uv(ob, span=0.3):
    me = ob.data
    uvl = me.uv_layers[0]
    for li, lp in enumerate(me.loops):
        co = me.vertices[lp.vertex_index].co
        uvl.data[li].uv = (co.x / span + 0.5, co.y / span + 0.5 + co.z * 0.6 / span)


def _ellipsoid_inside(pts, M, R, c):
    """pts (N,3) world; M: 4x4 world matrix of a tomato. True where inside its (slightly inflated) ellipsoid."""
    Mi = np.array(M.inverted())
    q = pts @ Mi[:3, :3].T + Mi[:3, 3]
    return (q[:, 0] ** 2 + q[:, 1] ** 2) / (R * R) + (q[:, 2] / c) ** 2 < 1.0


def build_fruit_bowl():
    root = L.empty("prop_fruit_bowl", _pos("prop_fruit_bowl", BOWL["pos"]))
    B = BOWL
    ri = B["R"] - B["wall"]
    outer = [(0.0, 0.0035), (0.052, 0.0035), (0.055, 0.0), (0.066, 0.0), (0.07, 0.004)]
    for k in range(1, 13):
        x = k / 12
        rr = 0.07 + (B["R"] - 0.07) * x
        outer.append((rr, 0.004 + (B["H"] - 0.006) * x ** 1.6))
    rim = [(B["R"] + 0.0004, B["H"] - 0.0005), (B["R"] - 0.0015, B["H"] + 0.0012), (B["R"] - B["wall"] * 0.5, B["H"] + 0.0016),
           (ri + 0.001, B["H"] + 0.0008), (ri, B["H"] - 0.0006)]
    inner = [(ri * (1 - k / 16), float(_bowl_inner_z(ri * (1 - k / 16)))) for k in range(1, 17)]
    prof = outer + rim + inner
    bowl, _ = L.lathe("fruit_bowl", prof, seg=96, parent=root)
    _planar_uv(bowl)
    L.set_mat(bowl, _wood_mat())
    # ---- tomatoes: 3 shape variants, 5 instances settled into the bowl
    variants = []
    for vi, (R, c, sd) in enumerate(((0.0325, 0.0285, 11), (0.0336, 0.0291, 13))):
        S = TomShape(R=R, c=c, seed=sd)
        g = tomato_whole(f"fb_tomato_v{vi}", None, S, seed=sd)
        meshes = [o for o in g.children if o.type == "MESH"]
        V = np.concatenate([np.array([(o.matrix_basis @ v.co)[:] for v in o.data.vertices]) for o in meshes])
        Vb = np.array([v.co[:] for v in meshes[0].data.vertices])
        variants.append((g, S, V, Vb))
    rots = [(0.12, 0.05, 0.4), (0.55, -0.2, 2.1), (-0.25, 0.35, 3.9), (1.25, 0.1, 5.0), (0.7, -0.4, 1.3)]
    use = [0, 1, 0, 1, 0]
    mats = []
    placed = []

    def drop(vi, rot, xy, others):
        g, S, V, Vb = variants[vi]
        Rm = Euler(rot).to_matrix()
        Q = V @ np.array(Rm).T
        rho = np.hypot(Q[:, 0] + xy[0], Q[:, 1] + xy[1])
        z = float(np.max(_bowl_inner_z(rho) - Q[:, 2])) + 0.0004
        if np.any(rho > ri):
            z += 0.02  # outside the floor: push up (avoided by layout)

        def hit(zz):
            M = Matrix.Translation((xy[0], xy[1], zz)) @ Rm.to_4x4()
            P = Q + np.array([xy[0], xy[1], zz])
            for (M2, S2, P2) in others:
                if _ellipsoid_inside(P, M2, S2.R * 1.02, S2.c * 1.0).any() or _ellipsoid_inside(P2, M, S.R * 1.02, S.c).any():
                    return True
            return False
        if hit(z):
            lo, hi = z, z + 0.08
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                lo, hi = (mid, hi) if hit(mid) else (lo, mid)
            z = hi + 0.0003
        M = Matrix.Translation((xy[0], xy[1], z)) @ Rm.to_4x4()
        return M, Q + np.array([xy[0], xy[1], z])

    # bottom ring of 4: shrink the ring until neighbours touch
    angs = [0.35 + k * math.pi / 2 + j for k, j in enumerate((0.0, 0.12, -0.08, 0.05))]
    for k in range(4):
        vi = use[k]
        best = None
        for d in np.linspace(0.028, 0.08, 40):
            xy = (d * math.cos(angs[k]), d * math.sin(angs[k]))
            M, P = drop(vi, rots[k], xy, [])
            if not any(_ellipsoid_inside(P, M2, S2.R * 1.02, S2.c).any() for (M2, S2, P2) in placed):
                best = (M, P)
                break
        placed.append((best[0], variants[vi][1], best[1]))
    # top one sits in the hollow between the four
    cx = sum(p[0].translation.x for p in placed) / 4 + 0.006
    cy = sum(p[0].translation.y for p in placed) / 4 - 0.004
    M, P = drop(use[4], rots[4], (cx, cy), placed)
    placed.append((M, variants[use[4]][1], P))
    for i, (M, S, P) in enumerate(placed):
        g = variants[use[i]][0]
        inst = L.empty(f"fruit_tomato_{i}", (0, 0, 0), root, size=0.005)
        inst.matrix_basis = M
        for o in g.children:
            L.instance_copy(o, f"fruit_tomato_{i}_{o.name.split('_')[-1]}", inst)
        L.empty(f"socket_fruit_{i}", M.translation, root, size=0.01)
    for g, S, V, Vb in variants:
        for o in list(g.children):
            bpy.data.objects.remove(o)
        bpy.data.objects.remove(g)
    root["note"] = "socket_fruit_<i>: centre of each resting tomato (whole state), i = 0..4; 4 is on top"
    return root



# ====================================================================== SCALLIONS
class HField:
    """2D height field (Blender XY, metres) for stacking things that lie on each other (leaves, rings)."""

    def __init__(self, x0, x1, y0, y1, cell=0.0007, base=0.0):
        self.x0, self.y0, self.c = x0, y0, cell
        self.h = np.full((int((y1 - y0) / cell) + 1, int((x1 - x0) / cell) + 1), base, np.float32)

    def _win(self, x, y, r):
        c = self.c
        i0, i1 = int((y - r - self.y0) / c), int((y + r - self.y0) / c) + 1
        j0, j1 = int((x - r - self.x0) / c), int((x + r - self.x0) / c) + 1
        i0, j0 = max(0, i0), max(0, j0)
        i1, j1 = min(self.h.shape[0], i1), min(self.h.shape[1], j1)
        if i1 <= i0 or j1 <= j0:
            return None
        Y, X = np.mgrid[i0:i1, j0:j1]
        d = np.hypot(self.x0 + X * c - x, self.y0 + Y * c - y)
        return (slice(i0, i1), slice(j0, j1)), d

    def sample(self, x, y, r):
        w = self._win(x, y, r)
        if w is None:
            return 0.0
        sl, d = w
        m = d <= r
        return float(self.h[sl][m].max()) if m.any() else 0.0

    def stamp(self, x, y, r, top):
        w = self._win(x, y, r)
        if w is None:
            return
        sl, d = w
        val = top - r + np.sqrt(np.clip(r * r - d * d, 0, None))
        self.h[sl] = np.where(d <= r, np.maximum(self.h[sl], val), self.h[sl])


def _scal_mats(wet=False):
    key = ("scal", wet)
    if key in _mc:
        return _mc[key]
    u, v = T.grid(L.res(128), L.res(512))
    stri = T.fbm(u, v, 40, 2, 3, seed=481)
    n = T.fbm(u, v, 4, 6, 4, seed=482)
    # stalk: root plate (v~0) tan, white shank, pale green transition, green top
    stalk = T.ramp(v, [(0.0, "#a89068"), (0.03, "#e6e4cc"), (0.06, "#f0f0e0"), (0.4, "#eaf0d4"), (0.55, "#cce0a0"), (0.75, "#7cb848"), (1.0, "#4c9a26")])
    stalk = stalk * (0.94 + 0.08 * stri + 0.04 * n)[..., None]
    leaf = T.ramp(v, [(0.0, "#8cc84a"), (0.12, "#4c9e26"), (0.5, "#2f821a"), (0.92, "#2c7c18"), (0.97, "#6a8a2c"), (1.0, "#9a8a48")])
    leaf = leaf * (0.92 + 0.1 * stri + 0.06 * n)[..., None]
    wilt = T.ramp(v, [(0.0, "#8cc84a"), (0.12, "#4c9e26"), (0.5, "#30821a"), (0.7, "#4a8a22"), (0.8, "#9aa040"), (0.9, "#b8a050"), (1.0, "#8a7040")])
    wilt = wilt * (0.92 + 0.1 * stri + 0.06 * n)[..., None]
    if wet:
        stalk, leaf = stalk * 0.92, leaf * 0.88
    hs = 0.00002 * stri
    r0 = 0.17 if wet else 0.36
    ms = L.pbr(f"FOOD_scallion_stalk{'_wet' if wet else ''}", base=stalk, rough=np.clip(r0 + 0.05 * n, 0.05, 1).astype(np.float32),
               normal=T.height_to_normal(hs, 0.03 / u.shape[1], 0.12 / u.shape[0]), coat=0.4 if wet else 0.0, coat_rough=0.1,
               extras=dict(sss=list(T.srgb("#e8f0b0")), sss_strength=0.6))
    ml = L.pbr(f"FOOD_scallion_leaf{'_wet' if wet else ''}", base=leaf, rough=np.clip(r0 + 0.06 * n, 0.05, 1).astype(np.float32),
               normal=T.height_to_normal(hs, 0.02 / u.shape[1], 0.2 / u.shape[0]), coat=0.4 if wet else 0.0, coat_rough=0.1,
               extras=dict(sss=list(T.srgb("#7ab030")), sss_strength=0.55))
    mw = L.pbr(f"FOOD_scallion_leaf_wilted{'_wet' if wet else ''}", base=wilt, rough=np.clip(r0 + 0.12 + 0.06 * n, 0.05, 1).astype(np.float32),
               normal=T.height_to_normal(hs * 2, 0.02 / u.shape[1], 0.2 / u.shape[0]), extras=dict(sss=list(T.srgb("#9ab030")), sss_strength=0.5))
    _mc[("scal_wilt", wet)] = mw
    mr = L.pbr("FOOD_scallion_root", base=T.srgb("#d8ccb0"), rough=0.7, sheen=0.4, sheen_tint=(1, 0.95, 0.85),
               extras=dict(sss=list(T.srgb("#f0e0c0")), sss_strength=0.4))
    _mc[key] = (ms, ml, mr)
    return _mc[key]


def scallion_bunch_geo(parent, prefix, seed=31):
    """Returns (objs by kind, info). Bunch lies along +X on the ground plane z=0 (roots at x~0)."""
    rnd = random.Random(seed)
    n = SCAL["n"]
    r0 = SCAL["d"] / 2
    d = SCAL["d"] * 1.02
    cl = [(-d, r0), (0, r0), (d, r0), (-d / 2, r0 + 0.87 * d), (d / 2, r0 + 0.87 * d), (0, r0 + 1.74 * d)][:n]
    hf = HField(-0.06, 0.40, -0.12, 0.12, cell=0.0008)
    stalks, leaves, roots = [], [], []
    leaf_paths = []
    info = []
    for k, (cy, cz) in enumerate(cl):
        rs = r0 * rnd.uniform(0.8, 1.12)
        x0 = rnd.uniform(-0.008, 0.008)
        Lw = rnd.uniform(0.072, 0.105)
        path = []
        for t in np.linspace(0, 1, 15):
            x = x0 + Lw * t
            spl = 1 + 0.25 * t * t + 0.12 * (1 - t) ** 3  # splay slightly away from the band at both ends
            path.append((x, cy * spl, cz * (1 + 0.1 * t * t)))

        def rad(t, rs=rs):
            return rs * (1.0 + 0.2 * math.sin(math.pi * min(1, t / 0.25)) * (t < 0.25) - 0.14 * t)
        st, meta = L.sweep(f"{prefix}_stalk{k}", path, rad, seg=8, parent=parent)
        renorm_v(st, meta["L"])
        stalks.append(st)
        info.append(dict(path=path, r=rs, Lw=Lw))
        # roots: fine fibres from the root plate, drooping to the ground
        for j in range(10):
            a = rnd.uniform(0, 6.283)
            rr = rnd.uniform(0.2, 0.85) * rs
            pp = Vector((x0 - 0.001, cy + rr * math.cos(a), cz + rr * math.sin(a)))
            dirv = Vector((-1, math.cos(a) * rnd.uniform(0.3, 1.2), math.sin(a) * rnd.uniform(0.3, 1.2))).normalized()
            ln = rnd.uniform(0.012, 0.03)
            pts = []
            for t in np.linspace(0, 1, 5):
                q = pp + dirv * ln * t + Vector((0, 0.003 * math.sin(7 * t + a), 0))
                q.z = max(0.0003, q.z - 0.6 * ln * t * t)
                pts.append(tuple(q))
            ro, _ = L.sweep(f"{prefix}_root{k}_{j}", pts, lambda t: 0.00032 * (1 - 0.6 * t), seg=3, parent=parent, cap=False)
            roots.append(ro)
        # leaves start where the stalk ends
        nl = rnd.choice([2, 3, 3])
        for j in range(nl):
            leaf_paths.append(dict(k=k, start=Vector(path[-1]), r=rs * rnd.uniform(0.6, 0.74), L=rnd.uniform(0.15, 0.21),
                                   ang=0, z0=path[-1][2], wilt=False))
    for li in rnd.sample(range(len(leaf_paths)), SCAL["wilted"]):
        leaf_paths[li]["wilt"] = True
    # fan angles: spread all leaves; lower stalks first so upper leaves stack on top
    order = sorted(range(len(leaf_paths)), key=lambda i: leaf_paths[i]["z0"])
    angs = np.linspace(-0.26, 0.26, len(leaf_paths))
    rnd.shuffle(angs := list(angs))
    for oi, li in enumerate(order):
        lp = leaf_paths[li]
        a = angs[oi] + 0.25 * lp["start"].y / 0.02
        pts = []
        Ls = lp["L"]
        ns = 18
        bend = rnd.uniform(-0.35, 0.35)
        arch = rnd.uniform(0.004, 0.011)
        wl = lp["wilt"]
        ksgn = rnd.choice([-1, 1])
        tt = np.linspace(0, 1, ns)
        req = []
        x, y = lp["start"].x - 0.004, lp["start"].y
        for i_, t in enumerate(tt):
            aa = a * smooth(0, 0.35, t) + bend * t * t + (ksgn * 1.1 * smooth(0.72, 0.9, t) if wl else 0.0)
            if i_:
                ds = Ls / (ns - 1)
                x += ds * math.cos(aa * 0.8)
                y += ds * math.sin(aa)
            rr = lp["r"] * (1 - 0.85 * t ** 1.5)
            zt = lp["z0"] + (rr * 0.85 - lp["z0"]) * smooth(0.0, 0.6, t) + arch * math.sin(math.pi * min(1.0, t / 0.55))
            zs = hf.sample(x, y, rr * 0.9) + rr * 0.85 if t > 0.08 else 0.0
            pts.append([x, y, zt])
            req.append(max(zs, rr * 0.85))
        z = np.array([p_[2] for p_ in pts])
        req = np.array(req)
        for _ in range(40):  # smooth the resting curve while staying on top of what is below
            z = np.maximum(req, z)
            z[1:-1] = 0.25 * z[:-2] + 0.5 * z[1:-1] + 0.25 * z[2:]
        z = np.maximum(req, z)
        for p_, zz in zip(pts, z):
            p_[2] = float(zz)
        for q, t in zip(pts, tt):
            rr = lp["r"] * (1 - 0.85 * t ** 1.5)
            hf.stamp(q[0], q[1], rr * 1.05, q[2] + rr * 0.85)
        lf, meta = L.sweep(f"{prefix}_leaf{li}", [tuple(p) for p in pts],
                           lambda t, r=lp["r"], wl=wl: (r * (1 - 0.88 * t ** 1.5) * (1.12 + (0.3 * smooth(0.75, 0.9, t) if wl else 0)),
                                                        r * (1 - 0.88 * t ** 1.5) * (0.86 - (0.55 * smooth(0.75, 0.9, t) if wl else 0))), seg=6, parent=parent)
        renorm_v(lf, meta["L"])
        lf["wilt"] = wl
        leaves.append(lf)
        lp["pts"] = pts
    # rubber band around the stalk cluster at band_x
    bx = SCAL["band_x"]
    pts2 = []
    for inf in info:
        p = inf["path"]
        t = (bx - p[0][0]) / (p[-1][0] - p[0][0])
        idx = min(len(p) - 1, max(0, int(round(t * (len(p) - 1)))))
        cy, cz = p[idx][1], p[idx][2]
        rr = inf["r"] * (1 - 0.12 * t)
        for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):
            pts2.append((cy + rr * math.cos(a), cz + rr * math.sin(a)))
    hull = _hull2d(pts2)
    loop = _resample_loop(hull, 40, inflate=0.0005)
    band_path = [(bx, y, z) for y, z in loop] + [(bx, loop[0][0], loop[0][1])]
    band, _ = L.sweep(f"{prefix}_band", band_path, (0.0019, 0.0005), seg=6, parent=parent, cap=False)
    return dict(stalks=stalks, leaves=leaves, roots=roots, band=band), dict(leaf_paths=leaf_paths, stalks=info)


def _hull2d(pts):
    pts = sorted(set(pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _resample_loop(poly, n, inflate=0.0):
    P = np.array(poly + [poly[0]])
    seg = np.hypot(*np.diff(P, axis=0).T)
    acc = np.concatenate([[0], np.cumsum(seg)])
    cen = P[:-1].mean(0)
    out = []
    for k in range(n):
        s_ = acc[-1] * k / n
        i = min(len(seg) - 1, np.searchsorted(acc, s_, side="right") - 1)
        f = (s_ - acc[i]) / max(seg[i], 1e-9)
        q = P[i] * (1 - f) + P[i + 1] * f
        dvec = q - cen
        q = q + dvec / (np.linalg.norm(dvec) + 1e-9) * inflate
        out.append((float(q[0]), float(q[1])))
    return out


def _droplet_mesh(name, parent):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=3, radius=1.0)
    for v in list(bm.verts):
        if v.co.z < -0.05:
            v.co.z = -0.05
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    return L.link(ob, parent)


def build_scallion_bunch():
    root = L.empty("dyn_scallion_bunch", (0, 0, 0))
    states = {}
    gw = L.state_group(root, "whole")
    objs, info = scallion_bunch_geo(gw, "scal_whole", seed=31)
    ms, ml, mr = _scal_mats(wet=False)
    stalk = L.join(objs["stalks"], "scal_whole_stalks")
    L.set_mat(stalk, ms)
    wl = [o for o in objs["leaves"] if o.get("wilt")]
    leaf = L.join([o for o in objs["leaves"] if not o.get("wilt")], "scal_whole_leaves")
    L.set_mat(leaf, ml)
    wleaf = L.join(wl, "scal_whole_leaves_wilted")
    L.set_mat(wleaf, _mc[("scal_wilt", False)])
    rootm = L.join(objs["roots"], "scal_whole_roots")
    L.set_mat(rootm, mr)
    L.set_mat(objs["band"], L.pbr("RUBBER_band_blue", base=T.srgb("#2c4c9c"), rough=0.55, spec=0.4))
    states["whole"] = gw
    # rinsed: leaves/roots/band are shared meshes (no extra triangles); wet stalks + water droplets
    gr = L.state_group(root, "rinsed")
    for o in (leaf, wleaf, rootm, objs["band"]):
        L.instance_copy(o, o.name.replace("whole", "rinsed"), gr)
    wst = L.instance_copy(stalk, "scal_rinsed_stalks", gr, share=False)
    L.set_mat(wst, _scal_mats(wet=True)[0])
    rnd = random.Random(77)
    drops = []
    src = _droplet_mesh("drop_src", None)
    for lp in info["leaf_paths"] + [dict(path=s_["path"], r=s_["r"]) for s_ in info["stalks"]]:
        isleaf = "pts" in lp
        pts = lp["pts"] if isleaf else lp["path"]
        for _ in range(rnd.randint(3, 5) if isleaf else rnd.randint(5, 8)):
            t = rnd.uniform(0.05, 0.8)
            q = pts[int(t * (len(pts) - 1))]
            rr = lp["r"] * (1 - 0.85 * t ** 1.5) if isleaf else lp["r"]
            a = rnd.uniform(-1.1, 1.1)  # on the upper side
            rd = rnd.uniform(0.0008, 0.0021) * (0.7 if isleaf else 1.0)
            o = L.instance_copy(src, "drop", gr, loc=(q[0] + rnd.uniform(-0.002, 0.002), q[1] + rr * math.sin(a) * 0.95, q[2] + rr * math.cos(a) * 0.9),
                                rot=(-a * 0.9, 0, 0), scale=(rd * rnd.uniform(0.9, 1.6), rd, rd * 0.55), share=False)
            L.bake_transform(o)
            drops.append(o)
    bpy.data.objects.remove(src)
    dm = L.join(drops, "scal_rinsed_droplets")
    L.set_mat(dm, L.pbr("GLASS_water_droplet", base=(0.95, 0.97, 1.0), rough=0.03, transmission=1.0, ior=1.33,
                        extras=dict(thickness=0.0012)))
    states["rinsed"] = gr
    # origin at the centre of mass (approx: weighted by stalk + leaf volume, mostly the stalks)
    g = states["whole"]
    pts = []
    for o in g.children:
        if o.type == "MESH" and ("stalks" in o.name or "leaves" in o.name):
            pts += [v.co[:] for v in o.data.vertices] * (3 if "stalks" in o.name else 1)
    cen = Vector(np.array(pts).mean(0))
    done = set()
    for g in states.values():
        for o in g.children:
            if o.type == "MESH" and o.data.name not in done:
                done.add(o.data.name)
                o.data.transform(Matrix.Translation(-cen))
    root["states"] = ["whole", "rinsed"]
    root["state"] = "whole"
    root["grip"] = "centre of mass at origin; bunch lies along +X (roots toward -X), +Y up; band at x=band_x"
    L.collider(root, "box", (0.34, 0.03, 0.07), offset=(0.17 - cen.x, 0.015 - cen.z, cen.y), mass=0.11)
    return root



# ---------------------------------------------------------------- scallion rings, piles, dishes
def _ring_mat(kind):
    key = ("ringmat", kind)
    if key in _mc:
        return _mc[key]
    Wt, Ht = L.res(512), L.res(256)
    u, v = T.grid(Wt, Ht)
    n = T.fbm(u, v, 8, 4, 3, seed=491)
    col = np.zeros((Ht, Wt, 3), np.float32)
    if kind == "white":
        side = T.ramp(np.clip(0.5 + 0.5 * n, 0, 1), [(0, "#c4d8a0"), (1, "#dce8bc")])
        cu, cv = (u - 0.75) / 0.25, (v - 0.5) / 0.5
        rr = np.sqrt(cu * cu + cv * cv)
        layers = T.smoothstep(0.55, 0.95, 0.5 + 0.5 * np.cos(rr * 2 * np.pi * 9.0 + 0.4 * n))  # tight concentric leaf layers
        cap = T.lerp(T.srgb("#e4ecc8"), T.srgb("#8ca858"), layers * 0.85 * T.smoothstep(1.02, 0.1, rr))
        cap = T.lerp(cap, T.srgb("#c8dc98"), T.smoothstep(0.98, 0.9, rr) * 0.6)                   # greener outer skin ring
        cap = T.lerp(cap, T.srgb("#8aa858"), T.smoothstep(0.14, 0.0, rr) * 0.8)                   # green heart
        col = np.where((u < 0.5)[..., None], side, cap)
        rough = np.where(u < 0.5, 0.28, 0.12 + 0.05 * n)
        sss, st = "#d8f0a0", 1.3
    else:
        outer = T.ramp(np.clip(0.5 + 0.5 * n, 0, 1), [(0, "#33861a"), (1, "#4ea42a")])
        inner = T.ramp(np.clip(0.5 + 0.5 * n, 0, 1), [(0, "#bcdc8c"), (1, "#d8ecb0")])
        cap = T.ramp(np.clip(0.5 + 0.5 * n, 0, 1), [(0, "#78b440"), (1, "#a4d064")])
        col = np.where((u < 0.34)[..., None], outer, np.where((u < 0.67)[..., None], inner, cap))
        rough = np.where(u < 0.34, 0.32, np.where(u < 0.67, 0.25, 0.18)) + 0.04 * n
        sss, st = "#80b830", 0.6
    m = L.pbr(f"FOOD_scallion_ring_{kind}", base=col, rough=np.clip(rough, 0.05, 1).astype(np.float32), double_sided=False,
              extras=dict(sss=list(T.srgb(sss)), sss_strength=st))
    _mc[key] = m
    return m


def _ring_template(kind, sides=None, ri=0.88):
    """Unit ring slice along local Z (height 1, outer radius 1). Returns (verts, faces, uvs-per-face-corner)."""
    V, F, U = [], [], []
    hz = 0.5
    sides = sides or (9 if kind == "white" else 6)
    if kind == "white":
        for z in (-hz, hz):
            for j in range(sides):
                a = 2 * math.pi * j / sides
                V.append((math.cos(a), math.sin(a), z))
        for j in range(sides):
            a, b = j, (j + 1) % sides
            F.append((a, b, b + sides, a + sides))
            U.append([(0.5 * j / sides, 0), (0.5 * (j + 1) / sides, 0), (0.5 * (j + 1) / sides, 1), (0.5 * j / sides, 1)])
        top = tuple(range(sides, 2 * sides))
        bot = tuple(reversed(range(sides)))
        F.append(top)
        U.append([(0.75 + 0.25 * math.cos(2 * math.pi * j / sides), 0.5 + 0.5 * math.sin(2 * math.pi * j / sides)) for j in range(sides)])
        F.append(bot)
        U.append([(0.75 + 0.25 * math.cos(2 * math.pi * j / sides), 0.5 + 0.5 * math.sin(2 * math.pi * j / sides)) for j in reversed(range(sides))])
    else:
        for z in (-hz, hz):
            for rr in (1.0, ri):
                for j in range(sides):
                    a = 2 * math.pi * j / sides
                    V.append((rr * math.cos(a), rr * math.sin(a), z))
        o0, i0, o1, i1 = 0, sides, 2 * sides, 3 * sides
        for j in range(sides):
            a, b = j, (j + 1) % sides
            f0, f1 = j / sides, (j + 1) / sides
            F.append((o0 + a, o0 + b, o1 + b, o1 + a)); U.append([(0.33 * f0, 0), (0.33 * f1, 0), (0.33 * f1, 1), (0.33 * f0, 1)])
            F.append((i0 + b, i0 + a, i1 + a, i1 + b)); U.append([(0.34 + 0.32 * f1, 0), (0.34 + 0.32 * f0, 0), (0.34 + 0.32 * f0, 1), (0.34 + 0.32 * f1, 1)])
            F.append((o1 + a, o1 + b, i1 + b, i1 + a)); U.append([(0.68 + 0.3 * f0, 0), (0.68 + 0.3 * f1, 0), (0.68 + 0.3 * f1, 1), (0.68 + 0.3 * f0, 1)])
            F.append((o0 + b, o0 + a, i0 + a, i0 + b)); U.append([(0.68 + 0.3 * f1, 0), (0.68 + 0.3 * f0, 0), (0.68 + 0.3 * f0, 1), (0.68 + 0.3 * f1, 1)])
    return V, F, U


def ring_pile(name, kind, parent, count, spread, base_fn, rmax, seed, morph_floor=None, heap_h=0.014):
    """Deposit `count` ring slices onto a height field (base_fn(rho) = floor height). Returns the joined mesh.
    morph_floor: if given, adds a `level` shape key; the basis sinks every ring just below the floor (empty)."""
    rnd = random.Random(seed)
    V0, F0, U0 = _ring_template(kind)
    hf = HField(-rmax - 0.01, rmax + 0.01, -rmax - 0.01, rmax + 0.01, cell=0.0006)
    Y, X = np.mgrid[0:hf.h.shape[0], 0:hf.h.shape[1]]
    hf.h[:] = base_fn(np.hypot(hf.x0 + X * hf.c, hf.y0 + Y * hf.c)).astype(np.float32)
    verts, faces, uvs, verts_low = [], [], [], []
    for k in range(count):
        sl = math.tan(rnd.uniform(0.35, 0.65)) if rnd.random() < 0.3 else 0.0  # some slanted (bias) cuts
        if kind == "white":
            r = rnd.uniform(0.003, 0.004)
            h = rnd.uniform(0.002, 0.003)
            sq = rnd.uniform(0.88, 1.0)
        else:
            r = rnd.uniform(0.0021, 0.0032)
            h = rnd.uniform(0.0016, 0.0026)
            sq = rnd.uniform(0.55, 1.0) if rnd.random() < 0.5 else 1.0
        tilt = abs(rnd.gauss(0, 0.32))
        if rnd.random() < 0.05:
            tilt = rnd.uniform(0.9, 1.3)  # a few lean on their edge
        yaw = rnd.uniform(0, 6.283)
        heff = h * math.cos(tilt) + 2 * r * math.sin(tilt)
        foot = r * (0.6 + 0.4 * math.cos(tilt))
        for _try in range(40):  # heap envelope: reject spots that would pile above a soft cone
            x, y = rnd.gauss(0, spread), rnd.gauss(0, spread)
            rho_ = math.hypot(x, y)
            if rho_ > rmax - r:
                continue
            zb = hf.sample(x, y, foot * 0.8)
            env = float(base_fn(np.array(rho_))) + heap_h * max(0.0, 1 - (rho_ / (rmax * 0.95)) ** 1.5) + 0.002
            if zb + heff < env:
                break
        zc = zb + heff * 0.5 - min(0.0008, heff * 0.15)
        hf.stamp(x, y, foot, zb + heff * 0.8)
        Mr = Euler((tilt, 0, yaw), "ZXY").to_matrix() if False else (Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(tilt, 3, "X") @ Matrix.Rotation(rnd.uniform(0, 6.283), 3, "Z"))
        base = len(verts)
        floor = float(base_fn(np.array(math.hypot(x, y))))
        for vx, vy, vz in V0:
            q = Mr @ Vector((vx * r, vy * r * sq, vz * h + sl * vx * r))
            verts.append((x + q.x, y + q.y, zc + q.z))
            verts_low.append((x + q.x, y + q.y, floor - r - 0.0006 + q.z))
        for f, uv in zip(F0, U0):
            faces.append(tuple(base + i for i in f))
            uvs.extend(uv)
    use_low = morph_floor is not None
    ob = L.mesh_obj(name, verts_low if use_low else verts, faces, uvs, parent, smooth=True)
    ob.data.set_sharp_from_angle(angle=math.radians(75))
    L.set_mat(ob, _ring_mat(kind))
    if use_low:
        hi = [Vector(v) for v in verts]
        L.level_shape(ob, lambda co, _it=iter(hi): next(_it))
    return ob, hf


def scallion_ring(green=True, name=None, parent=None):
    """One sliced scallion ring as a mesh object at the origin (axis local +Z, Blender). green=True: a short
    thick-walled hollow tube (r 3 mm, h 2.6 mm) with a lighter inner face; green=False: a white slice with
    concentric layers on the cut faces (r 4 mm). Material is shared per kind."""
    kind = "green" if green else "white"
    V0, F0, U0 = _ring_template(kind, sides=8 if green else 10, ri=0.74)
    r, h = (0.003, 0.0026) if green else (0.0035, 0.0025)
    verts = [(vx * r, vy * r, vz * h) for vx, vy, vz in V0]
    uvs = [uv for f in U0 for uv in f]
    ob = L.mesh_obj(name or f"scallion_ring_{kind}", verts, F0, uvs, parent, smooth=True)
    ob.data.set_sharp_from_angle(angle=math.radians(60))
    L.set_mat(ob, _ring_mat(kind))
    return ob


def _flat0(rho):
    return np.zeros_like(np.asarray(rho, np.float64))


def build_scallion_pile(kind):
    root = L.empty(f"dyn_scallion_{kind}s", (0, 0, 0))
    cnt = DISHES[f"{kind}_rings"]
    ob, hf = ring_pile(f"scallion_{kind}_pile", kind, root, cnt, 0.011, _flat0, 0.03, seed=501 if kind == "white" else 502, heap_h=0.015 if kind == "white" else 0.02)
    cen = Vector(np.array([v.co[:] for v in ob.data.vertices]).mean(0))
    ob.data.transform(Matrix.Translation(-cen))
    top = float(hf.h.max())
    root["grip"] = "centre of mass at origin, +Y up; pile of sliced rings (fills one little dish)"
    L.collider(root, "box", (0.055, top, 0.055), offset=(0, top / 2 - cen.z, 0), mass=0.012 if kind == "white" else 0.015)
    return root


def build_scallion_whites():
    return build_scallion_pile("white")


def build_scallion_greens():
    return build_scallion_pile("green")


_DISH_IN = [(0.0, 0.0054), (0.011, 0.0056), (0.021, 0.0066), (0.0285, 0.0098), (0.0335, 0.0148)]


def _dish_profile():
    R, H = DISHES["R"], DISHES["H"]
    outer = [(0.0, 0.0026), (0.019, 0.0026), (0.0203, 0.0), (0.0238, 0.0), (0.025, 0.0028), (0.031, 0.0085), (0.0355, 0.0145), (R, H - 0.001)]
    rim = [(R + 0.0006, H), (R - 0.0012, H + 0.0011), (R - 0.003, H - 0.0002)]
    inner = list(reversed(_DISH_IN))
    return outer + rim + inner


def _dish_floor(rho):
    """Inner surface height of the little dish (m) as a function of radius."""
    rr = np.asarray(rho, np.float64)
    pts = _DISH_IN + [(DISHES["R"] - 0.003, DISHES["H"] - 0.0002)]
    return np.interp(rr, [p[0] for p in pts], [p[1] for p in pts])


def build_scallion_dishes():
    root = L.empty("prop_scallion_dishes", _pos("prop_scallion_dishes", DISHES["pos"]))
    from props_dress import glaze
    gm = [glaze("CERAMIC_dish_celadon", "#a8bca4", 0.22, speck=0.5, pool="#86a084", seed=5101),
          glaze("CERAMIC_dish_cream", "#e6dcc8", 0.25, speck=0.6, pool="#c8b898", seed=5102)]
    raw = L.pbr("CERAMIC_raw_foot", base=T.srgb("#b8a890"), rough=0.8)
    for i, kind in enumerate(("white", "green")):
        g = L.empty(f"scallion_dish_{kind}", ((i - 0.5) * DISHES["gap"], 0, 0), root, size=0.01)
        dish, _ = L.lathe(f"scallion_dish_{i}", _dish_profile(), seg=64, parent=g)
        L.mat_by_faces(dish, [gm[i], raw], lambda j, c, n: 1 if c.z < 0.0012 and n.z < -0.5 else 0)
        cnt = DISHES[f"{kind}_rings"]
        pile, hf = ring_pile(f"scallion_dish_{kind}s", kind, g, cnt, 0.012, _dish_floor, DISHES["R"] - 0.005, seed=511 + i, morph_floor=True, heap_h=0.014 if kind == "white" else 0.018)
        L.empty(f"socket_dish_{kind}", (0, 0, float(_dish_floor(0.0))), g, size=0.01)
    root["note"] = "two little dishes: scallion_dish_white (x-) and scallion_dish_green (x+); each pile has morph `level` (0 empty, 1 full); socket_dish_<kind> at the dish floor centre"
    return root



# ====================================================================== NOODLES
def text_raster(canvas, text, cx, cy, height, max_w=None, font="Noto Sans CJK Regular.woff2"):
    """Rasterise `text` (any script the font has) into canvas (rows = y, cols = x, row 0 at the bottom) as an
    anti-aliased coverage mask, centred at (cx, cy) px with glyph height `height` px. Uses a Blender text curve
    (FreeType) -> triangles -> 2x supersampled numpy fill. Returns canvas (max-blended)."""
    import os
    fp = os.path.join(bpy.utils.system_resource("DATAFILES", path="fonts"), font)
    fnt = bpy.data.fonts.get(font) or bpy.data.fonts.load(fp)
    cu = bpy.data.curves.new("txt_tmp", "FONT")
    cu.body = text
    cu.font = fnt
    ob = bpy.data.objects.new("txt_tmp", cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    V = np.array([v.co[:2] for v in me.vertices], np.float64)
    tris = np.array([t.vertices[:] for t in me.loop_triangles], np.int64)
    ob.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    if len(tris) == 0:
        return canvas
    lo, hi = V.min(0), V.max(0)
    sc = height / max(hi[1] - lo[1], 1e-6)
    if max_w is not None:
        sc = min(sc, max_w / max(hi[0] - lo[0], 1e-6))
    ss = 2
    P = (V - (lo + hi) / 2) * sc * ss + np.array([cx, cy]) * ss
    H, Wd = canvas.shape
    hi_res = np.zeros((H * ss, Wd * ss), np.float32)
    for a, b, c in tris:
        A, B, C = P[a], P[b], P[c]
        x0, x1 = int(max(0, np.floor(min(A[0], B[0], C[0])))), int(min(Wd * ss - 1, np.ceil(max(A[0], B[0], C[0]))))
        y0, y1 = int(max(0, np.floor(min(A[1], B[1], C[1])))), int(min(H * ss - 1, np.ceil(max(A[1], B[1], C[1]))))
        if x1 < x0 or y1 < y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        d = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
        if abs(d) < 1e-12:
            continue
        l1 = ((B[1] - C[1]) * (X - C[0]) + (C[0] - B[0]) * (Y - C[1])) / d
        l2 = ((C[1] - A[1]) * (X - C[0]) + (A[0] - C[0]) * (Y - C[1])) / d
        inside = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
        hi_res[y0:y1 + 1, x0:x1 + 1] = np.maximum(hi_res[y0:y1 + 1, x0:x1 + 1], inside.astype(np.float32))
    cov = hi_res.reshape(H, ss, Wd, ss).mean((1, 3))
    np.maximum(canvas, cov, out=canvas)
    return canvas


def _noodle_dry_mats():
    if "ndry" in _mc:
        return _mc["ndry"]
    u, v = T.grid(L.res(64), L.res(256))
    n = T.fbm(u, v, 2, 16, 3, seed=521)
    col = T.ramp(np.clip(0.5 + 0.5 * n, 0, 1), [(0, "#e4d8b8"), (1, "#f2ead4")])
    side = L.pbr("FOOD_noodle_dry", base=col, rough=np.clip(0.42 + 0.06 * n, 0, 1).astype(np.float32), spec=0.45,
                 extras=dict(sss=list(T.srgb("#f0d080")), sss_strength=0.45))
    # end face of the bundle: hex-packed strand ends
    Wt = L.res(256)
    u, v = T.grid(Wt, Wt)
    x, y = (u - 0.5) * 2 * NOOD["bundle_d"] / 2, (v - 0.5) * 2 * NOOD["bundle_d"] / 2
    p = NOOD["strand_d"] * 1.02
    q = y / (p * 0.866)
    row = np.floor(q + 0.5)
    xx = x / p - 0.5 * (row % 2)
    dx = (xx - np.floor(xx + 0.5)) * p
    dy = (q - row) * p * 0.866
    d = np.hypot(dx, dy) / (p / 2)
    jit = T.fbm(u, v, 30, 30, 2, seed=522)
    end = T.lerp(T.srgb("#5a4626"), T.srgb("#e2c88a"), T.smoothstep(1.05, 0.8, d + 0.15 * jit))
    endm = L.pbr("FOOD_noodle_dry_ends", base=end, rough=0.6, extras=dict(sss=list(T.srgb("#f0d080")), sss_strength=0.3))
    # paper band: off-white paper, red borders, red Chinese title + small blue line (generic, no brand).
    # u = around the bundle (circumference), v = along the bundle axis. Characters stand upright along u and
    # read along v, so they read left-to-right when the bundle lies horizontally.
    Hu, Wv = L.res(1024), L.res(640)
    circ = 2 * math.pi * (NOOD["bundle_d"] / 2)
    u, v = T.grid(Hu, Wv)
    pap = T.ramp(np.clip(0.5 + 0.4 * T.fbm(u, v, 30, 8, 4, seed=523), 0, 1), [(0, "#e8e0cc"), (1, "#f4eedc")])
    bord = ((np.abs(v - 0.06) < 0.025) | (np.abs(v - 0.94) < 0.025)).astype(np.float32)
    thin = ((np.abs(v - 0.12) < 0.006) | (np.abs(v - 0.88) < 0.006)).astype(np.float32)
    pap = T.lerp(pap, T.srgb("#b8281e"), np.clip(bord + thin, 0, 1))
    pxm = Hu / circ  # pixels per metre along u (v has the same density by construction below)
    title, sub = NOOD["band_text"]
    canvas_t = np.zeros((Hu, Wv), np.float32)  # rows = u, cols = v (text x -> v, text y -> u)
    canvas_s = np.zeros((Hu, Wv), np.float32)
    for c0 in (0.25, 0.75):
        text_raster(canvas_t, title, cx=Wv / 2, cy=c0 * Hu + 0.0012 * pxm, height=0.0068 * pxm, max_w=Wv * 0.72)
        text_raster(canvas_s, sub, cx=Wv / 2, cy=c0 * Hu - 0.0052 * pxm, height=0.0026 * pxm, max_w=Wv * 0.6)
    pap = T.lerp(pap, T.srgb("#c0201a"), canvas_t[::-1, :].T)  # u flipped: upright and left-to-right when the bundle lies along +X
    pap = T.lerp(pap, T.srgb("#24427a"), canvas_s[::-1, :].T)
    band = L.pbr("PAPER_noodle_band", base=pap, rough=0.75, normal=T.height_to_normal(0.000006 * T.fbm(u, v, 60, 16, 3, seed=524), circ / u.shape[1], NOOD["band_w"] / u.shape[0]))
    _mc["ndry"] = (side, endm, band)
    return _mc["ndry"]


def build_noodle_bundle():
    """Dried wheat-noodle bundle lying along +X (glTF +X), paper band at the middle."""
    root = L.empty("dyn_noodle_bundle", (0, 0, 0))
    side, endm, bandm = _noodle_dry_mats()
    Ln, R, d = NOOD["bundle_len"], NOOD["bundle_d"] / 2, NOOD["strand_d"]
    bw = NOOD["band_w"]
    rnd = random.Random(531)
    rb = R - 0.0005  # squeezed under the band
    strands = []
    for layer, rr0 in ((0, rb - d / 2),):
        nst = int(2 * math.pi * rr0 / (d * 1.04))
        for k in range(nst):
            a = 2 * math.pi * (k + 0.5 * layer) / nst + rnd.uniform(-0.01, 0.01)
            e0, e1 = rnd.uniform(0, 0.0025), rnd.uniform(0, 0.0025)
            spl0, spl1 = 1 + rnd.uniform(0.03, 0.07), 1 + rnd.uniform(0.03, 0.07)
            xs = [-Ln / 2 + e0, -bw / 2 - 0.01, 0, bw / 2 + 0.01, Ln / 2 - e1]
            sc = [spl0, 1.0, 1.0, 1.0, spl1]
            path = [(x, rr0 * f * math.cos(a), rr0 * f * math.sin(a)) for x, f in zip(xs, sc)]
            st, meta = L.sweep(f"nb_strand_{layer}_{k}", path, d * 0.56, seg=5, parent=root)
            renorm_v(st, meta["L"])
            strands.append(st)
    sm = L.join(strands, "noodle_bundle_strands")
    L.set_mat(sm, side)
    # core (hidden body) with packed-end caps
    core_r = rb - 1.1 * d
    prof = [(0.0, -Ln / 2 + 0.003), (core_r, -Ln / 2 + 0.003), (core_r, Ln / 2 - 0.003), (0.0, Ln / 2 - 0.003)]
    core, _ = L.lathe("noodle_bundle_core", prof, seg=16, parent=root)
    core.rotation_euler = (0, math.pi / 2, 0)
    L.bake_transform(core)
    uvl = core.data.uv_layers[0]
    for li, lp in enumerate(core.data.loops):
        co = core.data.vertices[lp.vertex_index].co
        uvl.data[li].uv = (0.5 + co.y / NOOD["bundle_d"], 0.5 + co.z / NOOD["bundle_d"])
    L.mat_by_faces(core, [side, endm], lambda i, c, n: 1 if abs(n.x) > 0.7 else 0)
    # paper band (slightly larger than the squeezed bundle)
    rp = rb + 0.0003
    bprof = [(rp, -bw / 2), (rp + 0.0002, -bw / 2 + 0.002), (rp + 0.0002, bw / 2 - 0.002), (rp, bw / 2)]
    band, _ = L.lathe("noodle_bundle_band", bprof, seg=40, parent=root)
    uvl = band.data.uv_layers[0]
    for li, lp in enumerate(band.data.loops):
        co = band.data.vertices[lp.vertex_index].co
        uvl.data[li].uv = (math.atan2(co.y, co.x) / (2 * math.pi) % 1.0, (co.z + bw / 2) / bw)
    band.rotation_euler = (0, math.pi / 2, 0)
    L.bake_transform(band)
    L.set_mat(band, bandm)
    root["grip"] = "centre at origin; bundle long axis along +X; paper band at x=0 (good two-rat carry points at x=+-0.08)"
    L.empty("socket_carry_a", (-0.08, 0, 0), root, size=0.01)
    L.empty("socket_carry_b", (0.08, 0, 0), root, size=0.01)
    L.collider(root, "box", (Ln, NOOD["bundle_d"], NOOD["bundle_d"]), mass=0.1)
    return root


def _noodle_cooked_mat():
    if "ncook" in _mc:
        return _mc["ncook"]
    u, v = T.grid(L.res(64), L.res(512))
    n = T.fbm(u, v, 2, 24, 3, seed=541)
    col = T.ramp(np.clip(0.5 + 0.5 * n, 0, 1), [(0, "#d8b45a"), (1, "#e8cc80")])
    m = L.pbr("FOOD_noodle_cooked", base=col, rough=np.clip(0.2 + 0.05 * n, 0, 1).astype(np.float32), coat=0.45, coat_rough=0.1, spec=0.55,
              extras=dict(sss=list(T.srgb("#f4d898")), sss_strength=0.85))
    # under-layer: the hidden body of the nest, painted as coiled strands running around it (u = around, v = up the dome)
    Wt, Ht = L.res(1024), L.res(256)
    u, v = T.grid(Wt, Ht)
    warp = 3.0 * T.fbm(u, v, 6, 2, 3, seed=545) + 1.5 * T.fbm(u, v, 24, 4, 2, seed=546)
    ph = v * 46 + warp
    fr = ph - np.floor(ph)
    prof = np.sqrt(np.clip(1 - ((fr - 0.5) / 0.5) ** 2, 0, 1))  # round strand cross-section
    hgt = prof * 0.0006
    col2 = T.lerp(T.srgb("#7a6030"), T.srgb("#e2c47c"), prof ** 0.6)
    col2 = col2 * (0.9 + 0.15 * T.fbm(u, v, 12, 4, 3, seed=547))[..., None]
    m2 = L.pbr("FOOD_noodle_cooked_core", base=col2, rough=np.clip(0.3 - 0.1 * prof, 0, 1).astype(np.float32),
               normal=T.height_to_normal(hgt, 0.34 / Wt, 0.08 / Ht), extras=dict(sss=list(T.srgb("#f4d898")), sss_strength=0.4))
    _mc["ncook"] = (m, m2)
    return _mc["ncook"]


def build_noodles_cooked():
    """A glossy nest of cooked wheat noodles (portion for one bowl) draped over a hidden tangle core."""
    root = L.empty("dyn_noodles_cooked", (0, 0, 0))
    m, mcore = _noodle_cooked_mat()
    Rn, Hn, d = NOOD["nest_R"], NOOD["nest_H"], NOOD["cooked_d"]
    r = d / 2
    rnd = random.Random(551)

    def core_z(rho):
        x = np.clip(np.asarray(rho) / (Rn * 0.9), 0, 1)
        return 0.0015 + (Hn * 0.66) * (1 - x ** 2) ** 0.6

    hf = HField(-Rn - 0.03, Rn + 0.03, -Rn - 0.03, Rn + 0.03, cell=0.0009)
    Y, X = np.mgrid[0:hf.h.shape[0], 0:hf.h.shape[1]]
    rho = np.hypot(hf.x0 + X * hf.c, hf.y0 + Y * hf.c)
    hf.h[:] = np.where(rho < Rn * 0.9, core_z(rho), 0.0).astype(np.float32)
    # core lathe (hidden mostly): a dome a little under the strands
    prof = [(0.0, 0.0008), (Rn * 0.85, 0.0008)] + [(Rn * 0.9 * k / 12, float(core_z(Rn * 0.9 * k / 12)) - 0.0014) for k in range(12, -1, -1)]
    core, _ = L.lathe("noodle_nest_core", prof, seg=24, parent=root)
    L.set_mat(core, mcore)
    strands = []
    N = NOOD["strands"]
    step = 0.0108
    for k in range(N + 4):
        loose = k >= N
        rho0 = (rnd.uniform(0.012, Rn * 0.8) if k % 3 else rnd.uniform(Rn * 0.78, Rn * 0.95)) if not loose else Rn * 0.75
        a = rnd.uniform(0, 6.283)
        dirn = 1 if rnd.random() < 0.7 else -1
        Ls = rnd.uniform(0.28, 0.42) if not loose else rnd.uniform(0.07, 0.11)
        ns = int(Ls / step)
        ph = [rnd.uniform(0, 6.28) for _ in range(3)]
        pts, req = [], []
        rr = rho0
        for i in range(ns):
            s_ = i * step
            if loose:
                rr = rho0 + s_ * 0.55
                a += dirn * step / max(rr, 0.01) * (0.5 + 1.6 * math.sin(s_ * 40 + ph[0]))
            else:
                rr = np.clip(rho0 + 0.012 * math.sin(s_ * 18 + ph[0]) + 0.006 * math.sin(s_ * 47 + ph[1]), 0.006, Rn * 0.97)
                a += dirn * step / max(rr, 0.012) * (0.85 + 0.3 * math.sin(s_ * 9 + ph[2]))
            x, y = rr * math.cos(a), rr * math.sin(a)
            pts.append([x, y, 0.0])
            req.append(hf.sample(x, y, r * 1.2) + r * 0.9)
        z = np.array(req) + 0.0008 * rnd.random()
        for _ in range(14):
            z = np.maximum(np.array(req), z)
            z[1:-1] = 0.25 * z[:-2] + 0.5 * z[1:-1] + 0.25 * z[2:]
        z = np.maximum(np.array(req), z)
        for p_, zz in zip(pts, z):
            p_[2] = float(zz)
            hf.stamp(p_[0], p_[1], r * 1.15, p_[2] + r * 0.9)
        st, meta = L.sweep(f"noodle_{k}", [tuple(p_) for p_ in pts], r * rnd.uniform(0.95, 1.05), seg=5, parent=root)
        renorm_v(st, meta["L"])
        strands.append(st)
    nm = L.join(strands, "noodle_strands")
    L.set_mat(nm, m)
    allv = np.array([v.co[:] for v in nm.data.vertices])
    cen = Vector((0.0, 0.0, float(allv[:, 2].mean()) * 0.8))
    for o in (nm, core):
        o.data.transform(Matrix.Translation(-cen))
    top = float(allv[:, 2].max())
    root["grip"] = "centre of mass at origin, +Y up; nest bottom is ~flat with a slight rise toward the rim, fits a 16-18 cm bowl or the colander"
    L.collider(root, "box", (2 * Rn, top, 2 * Rn), offset=(0, top / 2 - cen.z, 0), mass=0.2)
    return root


def _fresh(fn):
    """props_build resets the blend between builders; drop cached materials so none dangle."""
    def run():
        _mc.clear()
        return fn()
    run.__name__ = fn.__name__
    return run


BUILDERS = {k: _fresh(v) for k, v in {
    "tomato_states": build_tomato_states,
    "tomato_wedge": build_tomato_wedge,
    "tomato_skin": build_tomato_skin,
    "fruit_bowl": build_fruit_bowl,
    "scallion_bunch": build_scallion_bunch,
    "scallion_whites": build_scallion_whites,
    "scallion_greens": build_scallion_greens,
    "scallion_dishes": build_scallion_dishes,
    "noodle_bundle": build_noodle_bundle,
    "noodles_cooked": build_noodles_cooked,
}.items()}
