"""Chopping station: end-grain board, knife, zucchini + slice, tomato, eggplant, cheese."""
import math
import random
import numpy as np
import bpy
from mathutils import Vector, Matrix, Euler
import props_lib as L
import props_tex as T
from props_lib import W
from props_hero import COUNTER_Y, BOARD, _mcache, wood_grain

TOOL_AXIS = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))  # Blender +X -> glTF +Z


# ======================================================================== BOARD
BW, BD, BT = 0.32, 0.23, 0.038  # x, z (depth), thickness


def endgrain_top(w, h, seed=5):
    """Top texture covering the whole board (u: x 0..BW, v: z 0..BD)."""
    u, v = T.grid(w, h)
    X, Z = u * BW, v * BD
    bw, bh = 0.040, 0.032
    row = np.floor(Z / bh)
    xo = (row % 2) * bw * 0.5
    col = np.floor((X + xo) / bw)
    lx = (X + xo) - col * bw - bw / 2
    lz = Z - row * bh - bh / 2
    rid = (col * 7.31 + row * 13.17) % 1.0
    rng = np.random.default_rng(seed)
    table = rng.uniform(0, 1, (64, 4))
    ci, rj = col.astype(np.int64) + 50, row.astype(np.int64) + 50
    idx = ((ci * 73856093) ^ (rj * 19349663)) % 64
    rnd = table[idx]
    pattern = np.array([0, 0, 0, 2, 0, 0, 1, 0, 0, 2, 0, 0])
    species = (pattern[(col.astype(int) * 5 + row.astype(int) * 7) % 12] + 0.5) / 3.0 * 0.999
    # ring centre per block, off-block
    ang = rnd[..., 1] * 2 * np.pi
    dist = 0.03 + 0.07 * rnd[..., 2]
    cx, cz = np.cos(ang) * dist, np.sin(ang) * dist
    warp = T.fbm(u, v, 16, 12, 4, seed=seed + 1) * 0.0012
    d = np.sqrt((lx - cx) ** 2 + (lz - cz) ** 2) + warp
    spacing = 0.0022 + 0.0022 * rnd[..., 3]
    ph = d / spacing
    ringv = 0.5 + 0.5 * np.sin(2 * np.pi * ph)
    late = T.smoothstep(0.55, 0.98, ringv) ** 0.7
    # palette per species: maple, walnut, cherry
    maple = (T.srgb("#d4b386"), T.srgb("#9c7a50"))
    walnut = (T.srgb("#7a5a40"), T.srgb("#3e2a1c"))
    cherry = (T.srgb("#b07a54"), T.srgb("#7a4c34"))
    sp = np.floor(species * 3).astype(int)
    lo = np.select([sp == 0, sp == 1, sp == 2], [maple[0], walnut[0], cherry[0]]) if False else None
    base0 = np.zeros(u.shape + (3,), np.float32)
    base1 = np.zeros(u.shape + (3,), np.float32)
    for k, (a, b) in enumerate((maple, walnut, cherry)):
        m = (sp == k)[..., None]
        base0 = np.where(m, a, base0)
        base1 = np.where(m, b, base1)
    tone = 0.88 + 0.22 * rnd[..., 1:2]
    # heartwood/sapwood gradient inside each block
    tone = tone * (1.0 - 0.12 * np.clip(d / 0.09, 0, 1))[..., None]
    colr = T.lerp(base0, base1, late) * tone
    # rays: thin radial streaks
    theta = np.arctan2(lz - cz, lx - cx)
    rays = T.smoothstep(0.92, 1.0, 0.5 + 0.5 * np.sin(theta * 160 + 8 * T.fbm(u, v, 20, 20, 2, seed=seed + 2)))
    colr *= (1 - 0.12 * rays)[..., None]
    # pores
    pores = T.worley(u, v, BW / 0.0007, BD / 0.0007, seed=seed + 3)[0]
    pm = T.smoothstep(0.22, 0.0, pores) * (0.4 + 0.6 * late)
    colr *= (1 - 0.35 * pm)[..., None]
    # glue lines between blocks
    gx = np.minimum(np.abs(lx - bw / 2), np.abs(lx + bw / 2))
    gz = np.minimum(np.abs(lz - bh / 2), np.abs(lz + bh / 2))
    glue = T.smoothstep(0.0005, 0.0, np.minimum(gx, gz))
    colr = T.lerp(colr, colr * 0.55, glue)
    # knife marks: many short scratches, denser near the chopping zone (centre-left)
    scr = np.zeros_like(u)
    r2 = random.Random(seed)
    cxk, czk = 0.13, 0.12
    Hh, Ww = u.shape
    for i in range(900):
        px = r2.gauss(cxk, 0.06)
        pz = r2.gauss(czk, 0.045)
        a = r2.gauss(math.radians(95), 0.35)
        ln = r2.uniform(0.006, 0.03)
        dx, dz = math.cos(a), math.sin(a)
        i0, i1 = int((px - ln) / BW * Ww), int((px + ln) / BW * Ww) + 2
        j0, j1 = int((pz - ln) / BD * Hh), int((pz + ln) / BD * Hh) + 2
        i0, j0 = max(i0, 0), max(j0, 0)
        i1, j1 = min(i1, Ww), min(j1, Hh)
        if i1 <= i0 or j1 <= j0:
            continue
        qx, qz = X[j0:j1, i0:i1] - px, Z[j0:j1, i0:i1] - pz
        t = np.clip(qx * dx + qz * dz, -ln / 2, ln / 2)
        dd = np.sqrt((qx - t * dx) ** 2 + (qz - t * dz) ** 2)
        wdt = r2.uniform(0.00012, 0.00028)
        scr[j0:j1, i0:i1] = np.maximum(scr[j0:j1, i0:i1], T.smoothstep(wdt, 0.0, dd) * r2.uniform(0.4, 1.0))
    wear = np.exp(-(((X - cxk) / 0.09) ** 2 + ((Z - czk) / 0.07) ** 2))
    colr = T.lerp(colr, colr * 1.12 + 0.02, scr * 0.5)
    # juice stain / wetness near the zucchini
    wet = T.smoothstep(0.25, 0.7, wear + 0.25 * T.fbm(u, v, 6, 5, 4, seed=seed + 4))
    colr = T.lerp(colr, colr * T.srgb("#a7b070") * 0.9, wet * 0.25)
    h = late * 0.000025 - pm * 0.00003 - glue * 0.00004 - scr * 0.00009
    rough = 0.58 + 0.12 * late - 0.18 * wet + 0.12 * scr
    return colr, h, rough


def endgrain_side(w, h, seed=9):
    """Board side: columns of long-grain sticks, grain vertical. u horiz metres / 0.3, v vertical / 0.3."""
    from props_hero import wood_grain
    S = 0.30
    u, v = T.grid(w, h)
    U, V = u * S, v * S
    colw = 0.032
    col = np.floor(U / colw)
    pattern = np.array([0, 0, 0, 2, 0, 0, 1, 0, 0, 2])
    sp = pattern[col.astype(int) % 10]
    pal = [("#d0b080", "#a07e54"), ("#76563e", "#3e2a1c"), ("#ad7752", "#7a4c34")]
    colr = np.zeros(u.shape + (3,), np.float32)
    hgt = np.zeros(u.shape, np.float32)
    lateA = np.zeros(u.shape, np.float32)
    for k, tone in enumerate(pal):
        c, hh, late = wood_grain(U + k * 0.37, V, S, S, seed=seed + k, ring_m=0.0032 + 0.0008 * k, tone=tone, warp=0.7, along="v")
        m = sp == k
        colr = np.where(m[..., None], c, colr)
        hgt = np.where(m, hh, hgt)
        lateA = np.where(m, late, lateA)
    lu = U - col * colw
    glue = T.smoothstep(0.0005, 0.0, np.minimum(lu, colw - lu))
    colr = T.lerp(colr, colr * 0.6, glue)
    colr *= (0.92 + 0.16 * ((col * 0.618) % 1.0))[..., None]
    hgt = hgt - glue * 0.00004
    rough = 0.55 + 0.1 * lateA
    return colr, hgt, rough


def build_board():
    root = L.empty("prop_board", W(BOARD["x"], COUNTER_Y, BOARD["z"]))
    root.rotation_euler = (0, 0, math.radians(BOARD["rot"]))
    ob = L.box("board", BW, BD, BT, bevel=0.0035, segs=4, loc=(0, 0, BT / 2), parent=root)
    L.bake_transform(ob)
    me = ob.data
    uvl = me.uv_layers[0]
    for p in me.polygons:
        n = p.normal
        top = n.z > 0.6 or n.z < -0.6
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if top:
                # top: unique map over the board footprint (Blender y = -world z)
                uvl.data[li].uv = ((co.x + BW / 2) / BW, (-co.y + BD / 2) / BD)
            else:
                ax = 0 if abs(n.x) > abs(n.y) else 1
                hcoord = co.y if ax == 0 else co.x
                uvl.data[li].uv = ((hcoord + 0.2) / 0.30, co.z / 0.30)
    w = L.res(2048)
    ct, ht, rt = endgrain_top(w, int(w * BD / BW))
    mt = L.pbr("WOOD_board_top", base=ct, rough=np.clip(rt, 0.1, 1), normal=T.height_to_normal(ht, BW / w, BD / int(w * BD / BW), wrap_u=False))
    cs, hs, rs = endgrain_side(L.res(512), L.res(512))
    ms = L.pbr("WOOD_board_side", base=cs, rough=rs, normal=T.height_to_normal(hs, 0.3 / L.res(512), 0.3 / L.res(512)))
    L.mat_by_faces(ob, [mt, ms], lambda i, c, n: 0 if abs(n.z) > 0.6 else 1)
    # rubber feet under the corners
    feet = []
    for sx in (1, -1):
        for sy in (1, -1):
            f, _ = L.lathe("foot", L.fillet([(0.0, -0.004), (0.009, -0.004), (0.011, -0.0025), (0.011, 0.0005)], [0, 0.002, 0.001, 0], 4), seg=24, parent=root)
            f.location = (sx * (BW / 2 - 0.025), sy * (BD / 2 - 0.025), 0.004)
            L.bake_transform(f)
            feet.append(f)
    # lift board onto its feet
    ob.location.z = 0.004
    L.bake_transform(ob)
    fe = L.join(feet, "board_feet")
    L.set_mat(fe, L.pbr("RUBBER_feet", base=T.srgb("#1b1a19"), rough=0.8))
    for o in (fe,):
        o.data.transform(Matrix.Translation((0, 0, 0.004)))
    L.empty("socket_board_center", (0, 0, BT + 0.004), root)
    L.empty("socket_zucchini_rest", (0.02, 0.01, BT + 0.004 + 0.021), root)
    L.empty("socket_slices", (-0.075, 0.035, BT + 0.004), root)
    L.empty("socket_knife_rest", (0.02, -0.075, BT + 0.004), root)
    # flour dust and crumbs around the board are dressing (props_dress)
    return root


# ======================================================================== KNIFE
def build_knife():
    root = L.empty("dyn_knife", (0, 0, 0))
    bl, hh = 0.13, 0.040  # blade length, heel height (pre-scale; whole knife is scaled by KS)
    KS = 0.62  # paring-knife scale: blade 81 mm, handle 48 mm, edge 18 mm below the grip axis
    nu = 90
    rings, vs = [], []
    side_n = 10
    for i in range(nu + 1):
        s = i / nu
        x = 0.0 + s * bl
        belly = T.smoothstep(0.45, 1.0, s)
        ye = hh * 0.0 + 0.019 * belly ** 1.7  # edge rises toward tip
        ys = hh - 0.009 * T.smoothstep(0.55, 1.0, s) ** 1.4
        if s > 0.985:
            k = (1 - s) / 0.015
            mid = (ye + ys) / 2
            ye = mid - (mid - ye) * k
            ys = mid + (ys - mid) * k
        spine_t = 0.0021 * (1 - 0.6 * s) + 0.0002
        hgt = max(ys - ye, 1e-5)
        ring = []
        for k in range(side_n + 1):
            e = k / side_n
            y = ye + hgt * e
            t = 0.00008 + spine_t * 0.5 * (e ** 0.75)
            if e < 0.06:  # micro bevel
                t = 0.00008 + (0.00008 + spine_t * 0.5 * 0.06 ** 0.75) * e / 0.06
            ring.append((x, t, y))
        for a in np.linspace(0.3, math.pi - 0.3, 4):
            ring.append((x, math.cos(a) * spine_t * 0.5, ys + math.sin(a) * spine_t * 0.25))
        for k in range(side_n, -1, -1):
            e = k / side_n
            y = ye + hgt * e
            t = 0.00008 + spine_t * 0.5 * (e ** 0.75)
            if e < 0.06:
                t = 0.00008 + (0.00008 + spine_t * 0.5 * 0.06 ** 0.75) * e / 0.06
            ring.append((x, -t, y))
        ring = ring[:-1]
        rings.append(ring)
        vs.append(x)
    blade, _ = L.loft("knife_blade", rings, root, uv_v=vs, cap_start=True)
    # bolster
    bol, _ = L.lathe("bolster", L.fillet([(0.0, -0.006), (0.0075, -0.006), (0.0085, 0.0), (0.0075, 0.006), (0.0, 0.006)], [0, 0.003, 0.004, 0.003, 0], 5), seg=32, parent=root)
    bol.rotation_euler = (0, math.pi / 2, 0)
    bol.scale = (1.0, 0.95, 1.0)
    bol.location = (-0.004, 0, hh - 0.0095)
    bol.scale = (1.55, 0.55, 1.0)
    L.bake_transform(bol)
    # handle: loft of rounded-rect sections
    hl = 0.078
    hr = []
    hv = []
    for i in range(41):
        s = i / 40
        x = -0.008 - s * hl
        hgt = 0.0215 + 0.003 * math.sin(math.pi * s) - 0.0015 * s
        wid = 0.0135 + 0.002 * math.sin(math.pi * s * 0.9)
        cap = math.sqrt(max(0.0, 1 - ((s - 0.93) / 0.07) ** 2)) if s > 0.93 else 1.0
        hgt *= 0.4 + 0.6 * cap
        wid *= 0.35 + 0.65 * cap
        zc = hh - 0.0105 - 0.0015 * s - 0.002 * math.sin(math.pi * s)
        ring = []
        for k in range(32):
            a = 2 * math.pi * k / 32
            c, sn = math.cos(a), math.sin(a)
            # superellipse
            pw = 0.6
            cy = math.copysign(abs(c) ** pw, c)
            cz = math.copysign(abs(sn) ** pw, sn)
            ring.append((x, wid / 2 * cy, zc + hgt / 2 * cz))
        hr.append(ring)
        hv.append(-x)
    handle, _ = L.loft("knife_handle", hr, root, uv_v=hv, cap_end=True)
    # rivets (both sides)
    rivs = []
    for xr in (-0.022, -0.045, -0.068):
        for side in (1, -1):
            rv, _ = L.lathe("rivet", L.fillet([(0.0, 0.0003), (0.0022, 0.0002), (0.0024, -0.0006)], [0, 0.0004, 0], 3), seg=20)
            rv.rotation_euler = (-side * math.pi / 2, 0, 0)
            zc = hh - 0.0105 - 0.0015 * (-(xr + 0.008) / hl) - 0.002 * math.sin(math.pi * (-(xr + 0.008) / hl))
            rv.location = (xr, side * (0.0135 + 0.002 * math.sin(math.pi * (-(xr + 0.008) / hl) * 0.9)) / 2 * 0.985, zc)
            L.bake_transform(rv)
            rivs.append(rv)
    rv = L.join(rivs, "knife_rivets")
    rv.parent = root
    # materials
    blade_m = knife_steel_mat(bl)
    L.set_mat(blade, blade_m)
    L.set_mat(bol, L.pbr("MET_knife_bolster", base=T.srgb("#c9c9c6"), rough=0.22, metal=1.0))
    L.set_mat(rv, L.pbr("MET_knife_rivet", base=T.srgb("#d0b070"), rough=0.3, metal=1.0))
    hm = handle_wood_mat()
    L.set_mat(handle, hm)
    # orient: Blender +X (tip) -> glTF +Z; grip at the handle middle
    grip = Vector((-0.008, 0, hh - 0.0105))
    for o in (blade, bol, handle, rv):
        o.parent = root
        o.matrix_basis = TOOL_AXIS @ Matrix.Scale(KS, 4) @ Matrix.Translation(-grip)
        L.bake_transform(o)
    root["grip"] = "right hand at origin (front of the handle, at the bolster); handle runs to z=-0.048; +Z toward tip; spine +Y; edge at y=-0.018; second hand at socket_hand_L"
    L.empty("socket_hand_L", W(0, 0, -0.032), root)
    L.empty("socket_tip", W(0, (0.019 - (hh - 0.0105)) * KS, (bl + 0.008) * KS), root)
    L.empty("socket_edge", W(0, -(hh - 0.0105) * KS, 0.03), root)
    L.collider(root, "box", (0.012, 0.03, 0.13), offset=(0, -0.006, 0.017), mass=0.045)
    return root


def knife_steel_mat(bl):
    Wt, Ht = L.res(256), L.res(1024)
    u, v = T.grid(Wt, Ht)
    # u around the section, v along the blade (0..bl metres mapped to 0..1 of bl+?)
    brush = T.fbm(u, v, 220, 3, 3, seed=201) * 0.6 + T.fbm(u, v, 600, 6, 2, seed=202) * 0.4
    edge_zone = np.minimum(T.smoothstep(0.08, 0.0, u), 1) + T.smoothstep(0.92, 1.0, u)
    spots = T.worley(u, v, 12, 40, seed=203)
    wsp = T.smoothstep(0.08, 0.04, spots[0]) * (spots[2] > 0.7)
    col = T.ramp(np.clip(0.5 + 0.4 * brush, 0, 1), [(0, "#9a9b9c"), (1, "#c8c9ca")])
    col = T.lerp(col, T.srgb("#e0e0e0"), edge_zone * 0.5)
    col = T.lerp(col, T.srgb("#8a8678"), wsp * 0.4)
    rough = 0.22 + 0.1 * brush - 0.1 * edge_zone + 0.15 * wsp
    h = brush * 0.000002
    nrm = T.height_to_normal(h, 0.06 / Wt, bl / Ht, wrap_u=True)
    return L.pbr("MET_knife_blade", base=col, rough=np.clip(rough, 0.05, 1), metal=1.0, normal=nrm)


def handle_wood_mat():
    from props_hero import wood_mat
    return wood_mat("WOOD_knife_handle", L.res(256), L.res(1024), 0.06, 0.1, ("#6e4630", "#4a2c1c"), 211, ring=0.0016, rough=(0.3, 0.42), along="u", coat=0.3)


# ======================================================================== ZUCCHINI + SLICE
ZR = 0.0225
ZLEN = 0.195


def zucchini_flesh_tex(w, h, R=None):
    """Polar flesh texture: u = angle 0..1, v = radius fraction 0..1 (centre..skin)."""
    u, v = T.grid(w, h)
    r = v
    th = u * 2 * np.pi
    n = T.fbm(u, v, 12, 6, 4, seed=301)
    radial = T.fbm(u, v, 90, 3, 3, seed=305)  # fibrous radial streaks
    lobes = 0.5 + 0.5 * np.cos(3 * th + 0.4)
    core_r = 0.47 + 0.05 * lobes + 0.02 * n
    core = T.smoothstep(core_r + 0.05, core_r - 0.05, r)
    colr = T.ramp(r + 0.015 * n, [(0, "#cfcf98"), (0.45, "#d8d7a4"), (0.55, "#e4e4bc"), (0.86, "#e2e4b6"), (0.92, "#c6d894"), (0.955, "#78a646"), (0.975, "#2c5016"), (1.0, "#15300a")])
    colr = T.lerp(colr, T.srgb("#cfd09a"), core * 0.35)
    colr *= (1 + 0.025 * radial)[..., None]
    # three placental lines from the centre
    pl = T.smoothstep(0.06, 0.0, np.abs(np.sin(1.5 * (th - 0.4)))) * core
    colr = T.lerp(colr, T.srgb("#f0eed0"), pl * 0.35)
    seeds = np.zeros_like(u)
    rim = np.zeros_like(u)
    px, py = r * np.cos(th), r * np.sin(th)
    rng = np.random.default_rng(3)
    for arm in range(3):
        base_a = arm * 2 * np.pi / 3 + 0.4 + np.pi / 3
        for k in range(5):
            a = base_a + (k - 2) * 0.32 + rng.uniform(-0.05, 0.05)
            rr = 0.34 + 0.06 * np.cos((k - 2) * 0.9) + rng.uniform(-0.02, 0.02)
            sx, sy = rr * np.cos(a), rr * np.sin(a)
            dx, dy = px - sx, py - sy
            along = dx * np.cos(a) + dy * np.sin(a)
            across = -dx * np.sin(a) + dy * np.cos(a)
            e = (along / 0.07) ** 2 + (across / 0.032) ** 2
            seeds = np.maximum(seeds, T.smoothstep(1.0, 0.6, e))
            rim = np.maximum(rim, T.smoothstep(1.6, 1.0, e) * (e > 0.9))
    colr = T.lerp(colr, T.srgb("#c8c890"), rim * 0.2)
    colr = T.lerp(colr, T.srgb("#efedcc"), seeds * 0.3)
    hgt = seeds * 0.00004 + n * 0.000015 - core * 0.00002 + radial * 0.000006
    rough = 0.3 + 0.08 * core - 0.12 * seeds
    return colr, hgt, rough, seeds


def zucchini_mats():
    if "zuc" in _mcache:
        return _mcache["zuc"]
    # skin: u around, v along length (0..1 => ZLEN)
    Wt, Ht = L.res(512), L.res(1024)
    u, v = T.grid(Wt, Ht)
    C = 2 * math.pi * ZR
    speck = T.worley(u, v, C / 0.0016, ZLEN / 0.0042, seed=311)
    dots = T.smoothstep(0.3, 0.1, speck[0]) * (speck[2] > 0.45) * np.clip(0.4 + 0.8 * T.fbm(u, v, 6, 10, 3, seed=315), 0, 1)
    stripes = T.smoothstep(0.2, 0.8, T.fbm(u, v, 9, 2, 4, seed=312) * 0.8 + 0.5)
    n = T.fbm(u, v, 20, 40, 4, seed=313)
    colr = T.ramp(np.clip(0.45 + 0.25 * n + 0.12 * stripes, 0, 1), [(0, "#0d2006"), (0.5, "#18350c"), (1, "#2c5220")])
    colr = T.lerp(colr, T.srgb("#6f9450"), dots * 0.45)
    ends = T.smoothstep(0.08, 0.0, v)  # stem end paler
    colr = T.lerp(colr, T.srgb("#5c7a36"), ends * 0.5)
    scr = T.smoothstep(0.75, 0.95, T.ridged(u, v, 6, 3, 3, seed=314))
    colr = T.lerp(colr, T.srgb("#3a5a26"), scr * 0.15)
    hgt = dots * 0.00002 + n * 0.00001 - scr * 0.00002
    skin = L.pbr("FOOD_zucchini_skin", base=colr, rough=np.clip(0.32 + 0.12 * n + 0.2 * scr - 0.1 * dots, 0.1, 1), normal=T.height_to_normal(hgt, C / Wt, ZLEN / Ht), coat=0.25, coat_rough=0.3,
                 extras=dict(sss=list(T.srgb("#5a8a2a")), sss_strength=0.5))
    fc, fh, fr, _ = zucchini_flesh_tex(L.res(512), L.res(256))
    flesh = L.pbr("FOOD_zucchini_flesh", base=fc, rough=np.clip(fr, 0.05, 1), normal=T.height_to_normal(fh, C / L.res(512), ZR / L.res(256)), spec=0.6,
                  extras=dict(sss=list(T.srgb("#e8f0b0")), sss_strength=0.9))
    stem = L.pbr("FOOD_zucchini_stem", base=T.srgb("#7d8a52"), rough=0.7, extras=dict(sss=list(T.srgb("#8a9a5a")), sss_strength=0.2))
    _mcache["zuc"] = dict(skin=skin, flesh=flesh, stem=stem)
    return _mcache["zuc"]


def build_zucchini():
    root = L.empty("dyn_zucchini", (0, 0, 0))
    M = zucchini_mats()
    n = 60
    prof = []
    for i in range(n + 1):
        t = i / n  # 0 = cut end (blossom side), 1 = stem end
        z = t * ZLEN
        r = ZR * (1.0 - 0.10 * t ** 2.2) * (1 + 0.025 * math.sin(math.pi * t))
        if t > 0.93:
            k = (t - 0.93) / 0.07
            r *= math.sqrt(max(0.0, 1 - k ** 2)) * 0.75 + 0.25 * (1 - k)
        prof.append((r, z))
    prof[-1] = (0.0028, ZLEN + 0.001)
    # body (open at the cut end)
    def ridge(th, t, r, z):
        return (r * (0.018 * math.cos(5 * th) * (0.4 + 0.6 * t)), 0.0)
    body, meta = L.lathe("zucchini_skin", prof, seg=64, parent=root, radial_fn=ridge)
    # remap v to metric length fraction already (t uniform-ish); set mats
    L.set_mat(body, M["skin"])
    # cut face disc: rings of radius, uv = (angle, r) polar to match flesh_tex
    seg, rings = 64, 10
    verts, uvs, faces = [], [], []
    for i in range(rings + 1):
        rr = i / rings
        for j in range(seg + 1):
            a = 2 * math.pi * j / seg
            rad = ZR * rr * (1 + 0.018 * math.cos(5 * a) * 0.4)
            verts.append((rad * math.cos(a), rad * math.sin(a), 0.0 - 0.0003 * (1 - rr * rr)))
            uvs.append((j / seg, max(rr, 0.001)))
    for i in range(rings):
        for j in range(seg):
            a = i * (seg + 1) + j
            b = a + seg + 1
            faces.append((a, b, b + 1, a + 1))
    cut = L.mesh_obj("zucchini_cut", verts, faces, uvs, root)
    L.weld_seam(cut)
    L.set_mat(cut, M["flesh"])
    # stem
    sp = [(0, 0, ZLEN - 0.002), (0.0005, 0, ZLEN + 0.006), (0.0015, 0, ZLEN + 0.013), (0.003, 0, ZLEN + 0.017)]
    stem, _ = L.sweep("zucchini_stem", L.resample(sp, 0.001), lambda t: 0.0042 * (1 - 0.35 * t) + 0.002 * (1 - t) ** 4, seg=10, parent=root, shape=lambda th, t: 1 + 0.12 * math.cos(5 * th))
    L.set_mat(stem, M["stem"])
    # lie along glTF X, slight curve already none; centre at origin
    for o in (body, cut, stem):
        o.matrix_basis = Matrix.Rotation(math.radians(90), 4, "Y") @ Matrix.Translation((0, 0, -ZLEN / 2))
        L.bake_transform(o)
    root["grip"] = "centre of mass at origin; long axis glTF +X, cut (blossom) end at -X, stem at +X; resting radius 0.0205"
    L.empty("socket_cut", (-ZLEN / 2, 0, 0), root)
    return root


def build_slice():
    root = L.empty("dyn_slice", (0, 0, 0))
    M = zucchini_mats()
    th = 0.0055
    # lathe profile from bottom centre -> skin edge -> top centre; v remapped later to radius
    prof = [(0.0, -th / 2), (ZR * 0.6, -th / 2), (ZR * 0.97, -th / 2), (ZR, -th / 2 + 0.0008), (ZR * 1.005, 0), (ZR, th / 2 - 0.0008), (ZR * 0.97, th / 2), (ZR * 0.6, th / 2), (0.0, th / 2)]
    prof = L.resample(prof, 0.0012)
    def wob(a, t, r, z):
        return (r * 0.018 * math.cos(5 * a) * 0.4 + (0.0002 * math.sin(3 * a) if r > ZR * 0.9 else 0), 0.00015 * math.sin(2 * a) * (r / ZR))
    ob, meta = L.lathe("slice", prof, seg=64, parent=root, radial_fn=wob)
    # uv: u angle, v = radius fraction (faces) ; rim gets v=1
    me = ob.data
    uvl = me.uv_layers[0]
    for li, loop in enumerate(me.loops):
        co = me.vertices[loop.vertex_index].co
        rr = min(1.0, math.hypot(co.x, co.y) / ZR)
        uvl.data[li].uv = (uvl.data[li].uv[0], max(rr, 0.002))
    L.mat_by_faces(ob, [M["flesh"], M["skin"]], lambda i, c, n: 1 if abs(n.z) < 0.5 else 0)
    # skin faces need skin UVs: keep (u, v) - skin texture is fine at any v
    root["grip"] = "centre at origin, faces +/-Y, radius 0.0205, thickness 0.0055"
    for o in (ob,):
        L.bake_transform(o)
    return root


# ======================================================================== TOMATO / EGGPLANT
def tomato_mesh(name, parent, R=0.034, seed=0):
    rnd = random.Random(seed)
    prof = []
    n = 40
    for i in range(n + 1):
        t = i / n
        a = math.pi * t  # 0 bottom pole .. pi top pole
        r = R * math.sin(a) * (1.02 if t < 0.5 else 1.0)
        z = -R * 0.86 * math.cos(a)
        if t > 0.85:  # stem dimple
            z -= R * 0.18 * T.smoothstep(0.85, 1.0, t)
        prof.append((r, z))
    phase = rnd.random() * 6.28

    def lobes(th, t, r, z):
        k = math.sin(math.pi * t) ** 0.6
        top = T.smoothstep(0.3, 0.95, t)
        return (r * (0.035 * math.cos(5 * th + phase) * (0.4 + top) + 0.01 * math.cos(3 * th + 1)) * k, 0)
    ob, meta = L.lathe(name, prof, seg=72, parent=parent, radial_fn=lobes)
    return ob, meta


def tomato_mats():
    if "tom" in _mcache:
        return _mcache["tom"]
    Wt, Ht = L.res(1024), L.res(512)
    u, v = T.grid(Wt, Ht)
    n = T.fbm(u, v, 8, 4, 5, seed=401)
    shoulder = T.smoothstep(0.6, 0.95, v)
    colr = T.ramp(np.clip(0.5 + 0.35 * n, 0, 1), [(0, "#8e0c04"), (0.5, "#b8180a"), (1, "#d0300e")])
    colr = T.lerp(colr, T.srgb("#c46a10"), shoulder * 0.35 * np.clip(0.5 + n, 0, 1))
    star = T.smoothstep(0.975, 1.0, v)
    colr = T.lerp(colr, T.srgb("#6a7a1c"), star * 0.6)
    fleck = T.worley(u, v, 140, 60, seed=402)
    pt = T.smoothstep(0.15, 0.05, fleck[0]) * (fleck[2] > 0.6)
    colr = T.lerp(colr, T.srgb("#e8a060"), pt * 0.25)
    hgt = n * 0.00002 + pt * 0.000008
    C = 2 * math.pi * 0.034
    skin = L.pbr("FOOD_tomato_skin", base=colr, rough=np.clip(0.14 + 0.06 * n, 0.05, 1), normal=T.height_to_normal(hgt, C / Wt, 0.1 / Ht), coat=0.8, coat_rough=0.08,
                 extras=dict(sss=list(T.srgb("#ff3010")), sss_strength=0.8))
    calyx = L.pbr("FOOD_tomato_calyx", base=T.srgb("#3f5a1a"), rough=0.6, sheen=0.4, sheen_tint=(0.7, 0.9, 0.6), double_sided=True,
                  extras=dict(sss=list(T.srgb("#6a9a2a")), sss_strength=0.6))
    _mcache["tom"] = dict(skin=skin, calyx=calyx)
    return _mcache["tom"]


def tomato(name, parent, R=0.034, seed=0):
    M = tomato_mats()
    grp = L.empty(name, (0, 0, 0), parent)
    body, _ = tomato_mesh(name + "_body", grp, R, seed)
    L.set_mat(body, M["skin"])
    top = R * 0.86 - R * 0.18
    rnd = random.Random(seed + 5)
    parts = []
    for k in range(6):
        a = k / 6 * 2 * math.pi + rnd.uniform(-0.2, 0.2)
        ln = R * rnd.uniform(0.5, 0.75)
        path = []
        for s in np.linspace(0, 1, 10):
            rr = 0.003 + ln * s
            zc = top + 0.0035 * math.sin(math.pi * s * 0.8) - 0.004 * s * s + 0.004 * max(0, s - 0.7) * rnd.uniform(0.5, 3)
            path.append((rr * math.cos(a + 0.2 * s * s), rr * math.sin(a + 0.2 * s * s), zc))
        sep, _ = L.sweep(f"{name}_sepal{k}", path, lambda t: (0.0022 * (1 - t) + 0.0003, 0.0005), seg=6)
        parts.append(sep)
    st, _ = L.sweep(f"{name}_stem", [(0, 0, top - 0.002), (0.0003, 0, top + 0.006), (0.0015, 0.0005, top + 0.011)], lambda t: 0.0021 - 0.0004 * t, seg=8)
    parts.append(st)
    cal = L.join(parts, name + "_calyx")
    cal.parent = grp
    L.set_mat(cal, M["calyx"])
    return grp, R * 0.86


def build_tomato_dyn():
    root = L.empty("dyn_tomato", (0, 0, 0))
    g, h = tomato("tomato_d", root, 0.033, seed=3)
    root["grip"] = "centre at origin, +Y up (calyx up)"
    return root


def build_tomatoes():
    root = L.empty("prop_tomatoes", W(BOARD["x"] + 0.21, COUNTER_Y, BOARD["z"] - 0.12))
    g1, h1 = tomato("tomato_a", root, 0.034, seed=1)
    g1.location = (0, 0, h1 * 1.0 - 0.0035)
    g1.rotation_euler = (0.08, -0.05, 0.4)
    g2, h2 = tomato("tomato_b", root, 0.03, seed=2)
    g2.location = (0.062, 0.02, h2 - 0.0035)
    g2.rotation_euler = (0.25, 0.4, 1.2)
    return root


def build_eggplant():
    root = L.empty("prop_eggplant", W(BOARD["x"] - 0.26, COUNTER_Y, BOARD["z"] + 0.03))
    root.rotation_euler = (0, 0, math.radians(28))
    Lg = 0.2
    prof = []
    for i in range(61):
        t = i / 60
        z = t * Lg
        # fat bottom, narrowing neck
        r = 0.038 * math.sin(math.pi * min(1, t * 1.0 + 0.02)) ** 0.55 * (1 - 0.45 * T.smoothstep(0.35, 0.95, t))
        if t < 0.05:
            r = 0.038 * math.sqrt(max(0.0, t / 0.05)) * 0.9 + 0.0005
        prof.append((r, z))
    prof[-1] = (0.006, Lg)
    body, _ = L.lathe("eggplant_body", prof, seg=64, parent=root, radial_fn=lambda th, t, r, z: (r * 0.025 * math.cos(2 * th) * (1 - t), 0))
    Wt, Ht = L.res(512), L.res(1024)
    u, v = T.grid(Wt, Ht)
    n = T.fbm(u, v, 8, 10, 5, seed=501)
    colr = T.ramp(np.clip(0.5 + 0.4 * n, 0, 1), [(0, "#120612"), (0.6, "#24092a"), (1, "#3a1240")])
    colr = T.lerp(colr, T.srgb("#5a3a5a"), T.smoothstep(0.85, 1.0, v) * 0.6)
    skin = L.pbr("FOOD_eggplant_skin", base=colr, rough=np.clip(0.1 + 0.05 * n, 0.04, 1), normal=T.height_to_normal(n * 0.00001, 0.24 / Wt, Lg / Ht), coat=1.0, coat_rough=0.05,
                 extras=dict(sss=list(T.srgb("#3a0a40")), sss_strength=0.3))
    L.set_mat(body, skin)
    # calyx: lobed cap draping over the top + stem
    # calyx: five pointed sepals conforming to the body near the stem end
    zs = [p[1] for p in prof]
    rs = [p[0] for p in prof]
    top_i = len(prof) - 1

    def z_on_body(rho):
        for i in range(top_i, 0, -1):
            if rs[i - 1] >= rho >= rs[i] or rs[i - 1] <= rho <= rs[i]:
                a_, b_ = rs[i], rs[i - 1]
                f = 0 if abs(b_ - a_) < 1e-9 else (rho - a_) / (b_ - a_)
                return zs[i] + (zs[i - 1] - zs[i]) * f
        return zs[0]
    nr, ns = 14, 120
    zs_arr = np.array(zs)
    rs_arr = np.array(rs)

    def r_at(z):
        return float(np.interp(z, zs_arr, rs_arr))
    verts, uvs, faces = [], [], []
    for i in range(nr + 1):
        t = i / nr
        for j in range(ns):
            th = 2 * math.pi * j / ns
            lob = (0.5 + 0.5 * math.cos(5 * th)) ** 2.0
            Ls = 0.008 + 0.034 * lob
            z = Lg - 0.002 - Ls * t
            curl = 0.0025 * T.smoothstep(0.7, 1.0, t) * lob
            rho = max(r_at(z), 0.0062) + 0.0007 + curl
            verts.append((rho * math.cos(th), rho * math.sin(th), z))
            uvs.append((j / ns, t))
    for i in range(nr):
        for j in range(ns):
            a_ = i * ns + j
            b_ = i * ns + (j + 1) % ns
            faces.append((a_, b_, b_ + ns, a_ + ns))
    cap = L.mesh_obj("eggplant_cap", verts, faces, uvs, root)
    L.solidify(cap, 0.0010, 1)
    sp_ = [(0, 0, Lg - 0.004), (0.0008, 0, Lg + 0.012), (0.003, 0, Lg + 0.026), (0.008, 0, Lg + 0.036)]
    stem, _ = L.sweep("eggplant_stem", L.resample(sp_, 0.0015), lambda t: 0.0062 - 0.0022 * t + 0.0025 * (1 - t) ** 6, seg=12, parent=root, shape=lambda th, t: 1 + 0.08 * math.cos(6 * th))
    u, v = T.grid(L.res(256), L.res(128))
    n = T.fbm(u, v, 30, 8, 4, seed=511)
    ccol = T.ramp(np.clip(0.5 + 0.4 * n + 0.25 * v, 0, 1), [(0, "#3e4a1e"), (0.5, "#5a6a2c"), (1, "#8a8a4a")])
    cm = L.pbr("FOOD_eggplant_calyx", base=ccol, rough=0.8, sheen=0.7, sheen_rough=0.4, sheen_tint=(0.8, 0.9, 0.7), double_sided=True,
               normal=T.height_to_normal(n * 0.00006, 0.2 / u.shape[1], 0.04 / u.shape[0]), extras=dict(sss=list(T.srgb("#7a8a3a")), sss_strength=0.4))
    L.set_mat(cap, cm)
    L.set_mat(stem, cm)
    # lie on its side: long axis horizontal, resting on the counter
    for o in (body, cap, stem):
        o.matrix_basis = Matrix.Translation((0, 0, 0.036)) @ Matrix.Rotation(math.radians(-84), 4, "Y") @ Matrix.Translation((0, 0, -Lg * 0.4))
        L.bake_transform(o)
    return root


# ======================================================================== CHEESE
def build_cheese():
    root = L.empty("dyn_cheese", (0, 0, 0))
    R, H, A = 0.115, 0.062, math.radians(40)
    r0 = 0.002
    prof = L.fillet([(r0, 0.0), (R, 0.0), (R, H), (r0, H)], [0, 0.004, 0.004, 0], 5)
    prof = L.resample(prof, 0.0025)
    prof = prof + [(r0, H * (1 - k / 8)) for k in range(1, 9)]
    seg = 40
    verts, faces = [], []
    n = len(prof)
    for j in range(seg + 1):
        a = -A / 2 + A * j / seg
        for (r, z) in prof:
            bulge = 0.0015 * math.sin(math.pi * z / H) if r > R * 0.9 else 0
            verts.append(((r + bulge) * math.cos(a), (r + bulge) * math.sin(a), z))
    for j in range(seg):
        for i in range(n - 1):
            a_ = j * n + i
            b_ = (j + 1) * n + i
            faces.append((a_, b_, b_ + 1, a_ + 1))
    # cut faces: grid between the axis edge and the profile -> use fan from inner point
    for j, flip in ((0, True), (seg, False)):
        c = len(verts)
        a = -A / 2 + A * j / seg
        verts.append((R * 0.45 * math.cos(a), R * 0.45 * math.sin(a), H / 2))
        for i in range(n - 1):
            f = (c, j * n + i + 1, j * n + i) if not flip else (c, j * n + i, j * n + i + 1)
            faces.append(f)
    # close the apex edge
    ob = L.mesh_obj("cheese", verts, faces, None, root, smooth=False)
    # subdivide the cut faces for booleans to look clean: triangulate + remesh-free approach
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    # eyes: spheres subtracted
    rnd = random.Random(42)
    eyes = []
    for k in range(26):
        for _ in range(100):
            rad = rnd.uniform(0.0035, 0.0105)
            rr = rnd.uniform(0.02, R - 0.012)
            side = rnd.choice((-1, 1))
            a = side * (A / 2) + -side * rnd.uniform(-0.01, 0.06)
            z = rnd.uniform(0.008 + rad * 0.5, H - 0.008 - rad * 0.5)
            p = Vector((rr * math.cos(a), rr * math.sin(a), z))
            if all((p - q).length > rad + qr + 0.003 for q, qr in eyes):
                eyes.append((p, rad))
                break
    bpy.ops.object.select_all(action="DESELECT")
    cutters = []
    for i, (p, rad) in enumerate(eyes):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=rad, location=p)
        s = bpy.context.active_object
        s.scale = (1.0, 1.0, 0.8)
        cutters.append(s)
    cut = L.join(cutters, "cutters")
    md = ob.modifiers.new("bool", "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.object = cut
    md.solver = "EXACT"
    L.apply_mods(ob)
    bpy.data.objects.remove(cut)
    ob.data.shade_smooth()
    ob.data.set_sharp_from_angle(angle=math.radians(38))
    for p in ob.data.polygons:
        nn = p.normal
        for a in (-A / 2, A / 2):
            pn = Vector((-math.sin(a), math.cos(a), 0))
            if abs(nn.dot(pn)) > 0.995:
                p.use_smooth = False
    # UVs: paste uses (radial distance s, z); rind uses (arc, z) or (x, y) on top/bottom
    me = ob.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.materials.clear()
    paste, rind = cheese_mats(R, H)
    me.materials.append(paste)
    me.materials.append(rind)
    me.materials.append(L.pbr("FOOD_cheese_eye", base=T.srgb("#e8c470"), rough=0.22, spec=0.6, extras=dict(sss=list(T.srgb("#ffc040")), sss_strength=1.0)))
    uvl = me.uv_layers.new(name="UVMap")
    rind_faces = set()
    for p in me.polygons:
        c, nn = p.center, p.normal
        rad = math.hypot(c.x, c.y)
        radial = Vector((c.x, c.y, 0)).normalized() if rad > 1e-6 else Vector((1, 0, 0))
        is_side = rad > R - 0.006 and nn.dot(radial) > 0.5
        is_cap = abs(nn.z) > 0.85 and (c.z < 0.002 or c.z > H - 0.002)
        is_rind = is_side or is_cap
        in_eye = any((c - q).length < qr * 1.02 and (c - q).length > qr * 0.6 for q, qr in eyes)
        p.material_index = 1 if is_rind else (2 if in_eye else 0)
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if is_rind:
                if is_cap:
                    uvl.data[li].uv = (co.x / 0.15, co.y / 0.15)
                else:
                    uvl.data[li].uv = ((math.atan2(co.y, co.x) * R + 0.1) / 0.15, co.z / 0.15)
            else:
                uvl.data[li].uv = (math.hypot(co.x, co.y) / (R + 0.003), co.z / H)
    # centre: origin at centre of mass, bottom flat
    ob.data.transform(Matrix.Translation((-R * 0.62, 0, -H / 2)))
    ob.data.transform(Matrix.Rotation(math.radians(90), 4, "Z"))
    root["grip"] = "origin at centre of mass; flat bottom at y=-0.031; point toward glTF +Z... rind arc toward -Z"
    L.empty("socket_carry_front", W(0, H / 2, 0.035), root)
    L.empty("socket_carry_back", W(0, H / 2, -0.035), root)
    return root


def cheese_mats(R, H):
    Wt, Ht = L.res(1024), L.res(512)
    u, v = T.grid(Wt, Ht)
    s, z = u * (R + 0.003), v * H
    n = T.fbm(u, v, 10, 6, 5, seed=601)
    colr = T.ramp(np.clip(0.55 + 0.25 * n, 0, 1), [(0, "#e6c478"), (1, "#f6dea0")])
    band = np.maximum(np.maximum(T.smoothstep(R - 0.0045, R - 0.0015, s), T.smoothstep(0.0035, 0.0012, z)), T.smoothstep(H - 0.0035, H - 0.0012, z))
    colr = T.lerp(colr, T.srgb("#d49a2a"), T.smoothstep(R - 0.009, R - 0.0045, s) * 0.4)
    colr = T.lerp(colr, T.srgb("#c8601c"), band)
    # tiny crystals and slits
    cr = T.worley(u, v, R / 0.002, H / 0.002, seed=602)
    crystals = T.smoothstep(0.12, 0.04, cr[0]) * (cr[2] > 0.85)
    colr = T.lerp(colr, T.srgb("#fff0c0"), crystals * 0.5)
    hgt = n * 0.00004 + crystals * 0.00002 + T.fbm(u, v, 60, 30, 3, seed=603) * 0.00001
    paste = L.pbr("FOOD_cheese_paste", base=colr, rough=np.clip(0.5 - 0.15 * band + 0.08 * n, 0.1, 1), normal=T.height_to_normal(hgt, R / Wt, H / Ht, wrap_u=False), spec=0.5,
                  sheen=0.15, sheen_tint=(1.0, 0.9, 0.6), extras=dict(sss=list(T.srgb("#ffc040")), sss_strength=1.0))
    u2, v2 = T.grid(L.res(512), L.res(512))
    n2 = T.fbm(u2, v2, 8, 8, 5, seed=611)
    dim = T.worley(u2, v2, 40, 40, seed=612)[0]
    colr2 = T.ramp(np.clip(0.5 + 0.35 * n2, 0, 1), [(0, "#b8420e"), (1, "#d8641a")])
    hg2 = n2 * 0.00005 - T.smoothstep(0.3, 0.0, dim) * 0.00003
    rind = L.pbr("FOOD_cheese_rind", base=colr2, rough=np.clip(0.32 + 0.1 * n2, 0.1, 1), normal=T.height_to_normal(hg2, 0.15 / L.res(512), 0.15 / L.res(512)), coat=0.5, coat_rough=0.25,
                 extras=dict(sss=list(T.srgb("#ff8030")), sss_strength=0.5))
    return paste, rind


BUILDERS = {
    "board": build_board,
    "knife": build_knife,
    "zucchini": build_zucchini,
    "slice": build_slice,
    "tomato_dyn": build_tomato_dyn,
    "tomatoes": build_tomatoes,
    "eggplant": build_eggplant,
    "cheese": build_cheese,
}
