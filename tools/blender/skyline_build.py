"""Skyline generator: Manhattan-from-Brooklyn at blue hour (SPEC §3, skyline track).

    blender -b -P tools/blender/skyline_build.py -- [--out assets/build/skyline.glb] [--final] [--seed 7]

--final also runs gltf-transform (meshopt) into assets/models/skyline.glb.

Everything is generated procedurally from a seeded RNG, in three.js world coordinates
(metres, +Y up, camera looks toward -Z). The kitchen floor is y = 0; the East River surface
is y = WATER_Y. The scene is purely geometry + vertex attributes; all shading (lit windows,
floodlit crowns, haze, water, sky, blinking) happens in src/world/skyline.js.

Exported nodes under root "skyline":
  city        triangles, attrs: TEXCOORD_0 = facade metres (u along wall, v above ground),
              _INFO (bid, type, ground_y), _INFO2 (top_y, crown_y, seed2)
  near        Brooklyn rooftops 10-200 m, same attribute layout (types 20+)
  bridge      suspension bridge masonry / steel, same layout (types 9, 7)
  lines       GL lines (cables, suspenders, rails): _LW (width m, kind, brightness)
  lights      GL points: _LC (r,g,b) linear colour, _LP (intensity, size m, mode), _LQ (phase, period, flags)
  traffic     GL points: position = lane start, _TDIR = lane end - start, _TP (speed m/s, phase, kind)
  boat_ferry, boat_tug, boat_barge   local-space hulls (type 22) + their lights as child points
"""
import bpy, math, random, sys, os, subprocess

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, arg("--out", "assets/build/skyline.glb"))
FINAL = "--final" in argv
R = random.Random(int(arg("--seed", "7")))

WATER_Y = -20.0
BK_STREET_Y = -17.0      # Brooklyn street level just outside the apartment
MN_GROUND_Y = -18.5      # Manhattan ground
# building type ids (shared with skyline.js)
T_MID, T_OFFICE, T_GLASS, T_DECO, T_PENCIL, T_CROWN, T_ROOF, T_METAL, T_GROUND, T_MASONRY = 0, 1, 2, 3, 4, 5, 6, 7, 8, 9
T_NBRICK, T_NROOF, T_NMETAL, T_NWOOD, T_NIRON, T_NSTONE, T_NWIN, T_NGROUND = 20, 21, 22, 23, 24, 25, 26, 27

def shore_m(x):   # Manhattan bulkhead line (z) as a function of x
    return -905.0 + 0.10 * x - 0.00004 * x * x
def shore_b(x):   # Brooklyn waterfront
    return -250.0 + 0.06 * x

# ---------------------------------------------------------------- geometry containers
class Tris:
    def __init__(s, name):
        s.name = name; s.P = []; s.UV = []; s.I1 = []; s.I2 = []; s.F = []
    def poly(s, pts, uvs, i1, i2):
        base = len(s.P)
        for p, uv in zip(pts, uvs):
            s.P.append(p); s.UV.append(uv); s.I1.append(i1); s.I2.append(i2)
        s.F.append(tuple(range(base, base + len(pts))))

class Pts:
    def __init__(s, name, attrs):
        s.name = name; s.P = []; s.A = {a: [] for a in attrs}
    def add(s, p, **kw):
        s.P.append(p)
        for k in s.A: s.A[k].append(kw[k])

class Lines:
    def __init__(s, name):
        s.name = name; s.P = []; s.E = []; s.W = []
    def strip(s, pts, w):
        base = len(s.P)
        for p in pts: s.P.append(p); s.W.append(w)
        for i in range(len(pts) - 1): s.E.append((base + i, base + i + 1))

def signed_area(poly):
    a = 0.0
    for i in range(len(poly)):
        x0, z0 = poly[i]; x1, z1 = poly[(i + 1) % len(poly)]
        a += x0 * z1 - x1 * z0
    return a

def xf(poly, cx, cz, rot, sx=1.0, sz=None):
    sz = sx if sz is None else sz
    c, s_ = math.cos(rot), math.sin(rot)
    return [(cx + (x * sx) * c - (z * sz) * s_, cz + (x * sx) * s_ + (z * sz) * c) for x, z in poly]

def rect(w, d): return [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
def chamfer(w, d, c):
    w2, d2 = w / 2, d / 2
    return [(-w2 + c, -d2), (w2 - c, -d2), (w2, -d2 + c), (w2, d2 - c), (w2 - c, d2), (-w2 + c, d2), (-w2, d2 - c), (-w2, -d2 + c)]
def circle(r, n=16, rz=None):
    rz = r if rz is None else rz
    return [(r * math.cos(2 * math.pi * i / n), rz * math.sin(2 * math.pi * i / n)) for i in range(n)]
def rounded(w, d, r, n=4):
    out = []
    for cx, cz, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return out
def notched(w, d, n):
    w2, d2 = w / 2, d / 2
    return [(-w2 + n, -d2), (w2 - n, -d2), (w2 - n, -d2 + n), (w2, -d2 + n), (w2, d2 - n), (w2 - n, d2 - n), (w2 - n, d2), (-w2 + n, d2), (-w2 + n, d2 - n), (-w2, d2 - n), (-w2, -d2 + n), (-w2 + n, -d2 + n)]

def prism(L, bot, y0, y1, info, top=None, cap=True, u0=0.0, ytop=None, vscale=1.0):
    """Extrude polygon bot (world xz) from y0 to y1. top: optional polygon at y1 (taper).
    ytop: optional per-vertex top heights. info = (bid, type, ground, topy, crowny, seed2)."""
    top = top or bot
    if signed_area(bot) > 0:
        bot = bot[::-1]; top = top[::-1]
        if ytop: ytop = ytop[::-1]
    n = len(bot)
    yt = ytop or [y1] * n
    bid, ty, g, tpy, cy, s2 = info
    i1, i2 = (bid, ty, g), (tpy, cy, s2)
    u = u0
    for i in range(n):
        j = (i + 1) % n
        a0, b0 = bot[i], bot[j]
        a1, b1 = top[i], top[j]
        el = math.hypot(b0[0] - a0[0], b0[1] - a0[1])
        if el < 1e-4: continue
        P = [(a0[0], y0, a0[1]), (b0[0], y0, b0[1]), (b1[0], yt[j], b1[1]), (a1[0], yt[i], a1[1])]
        UV = [(u, (y0 - g) * vscale), (u + el, (y0 - g) * vscale), (u + el, (yt[j] - g) * vscale), (u, (yt[i] - g) * vscale)]
        if math.hypot(b1[0] - a1[0], b1[1] - a1[1]) < 1e-4:
            L.poly([P[0], P[1], P[2]], [UV[0], UV[1], ((UV[2][0] + UV[3][0]) / 2, UV[2][1])], i1, i2)
        else:
            L.poly(P, UV, i1, i2)
        u += el
    if cap:
        cx = sum(p[0] for p in top) / n; cz = sum(p[1] for p in top) / n
        area = abs(signed_area(top))
        if area > 1e-3:
            ycen = sum(yt) / n
            for i in range(n):
                j = (i + 1) % n
                L.poly([(cx, ycen, cz), (top[i][0], yt[i], top[i][1]), (top[j][0], yt[j], top[j][1])],
                       [(cx, cz), (top[i][0], top[i][1]), (top[j][0], top[j][1])], (bid, T_ROOF if ty not in (T_CROWN, T_MASONRY, T_NROOF, T_NSTONE, T_NMETAL, T_NWOOD) else ty, g), i2)
    return u

def cylinder(L, cx, cz, r, y0, y1, info, n=12, r1=None, cap=True):
    r1 = r if r1 is None else r1
    prism(L, xf(circle(r, n), cx, cz, 0), y0, y1, info, top=xf(circle(r1, n), cx, cz, 0) if r1 != r else None, cap=cap)

def beam(L, a, b, w, h, info):
    """Box beam between points a and b (3D), cross-section w (horizontal) x h (vertical)."""
    ax, ay, az = a; bx, by, bz = b
    dx, dy, dz = bx - ax, by - ay, bz - az
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1e-5: return
    ux, uy, uz = dx / ln, dy / ln, dz / ln
    # side vector: horizontal perpendicular (or x if vertical)
    sx, sz = -uz, ux
    sl = math.hypot(sx, sz)
    if sl < 1e-4: sx, sy, sz = 1.0, 0.0, 0.0
    else: sx, sy, sz = sx / sl, 0.0, sz / sl
    # up = u x s
    tx, ty, tz = uy * sz - uz * sy, uz * sx - ux * sz, ux * sy - uy * sx
    hw, hh = w / 2, h / 2
    corners = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
    def P(c, end):
        ox, oy, oz = (ax, ay, az) if end == 0 else (bx, by, bz)
        return (ox + sx * c[0] + tx * c[1], oy + sy * c[0] + ty * c[1], oz + sz * c[0] + tz * c[1])
    bid, typ, g, tpy, cy, s2 = info
    for i in range(4):
        j = (i + 1) % 4
        L.poly([P(corners[i], 0), P(corners[j], 0), P(corners[j], 1), P(corners[i], 1)],
               [(0, 0), (w, 0), (w, ln), (0, ln)], (bid, typ, g), (tpy, cy, s2))
    for end, order in ((0, [3, 2, 1, 0]), (1, [0, 1, 2, 3])):
        L.poly([P(corners[k], end) for k in order], [(0, 0)] * 4, (bid, typ, g), (tpy, cy, s2))

# ---------------------------------------------------------------- layers
city = Tris("city"); near = Tris("near"); bridge = Tris("bridge")
lines = Lines("lines")
lights = Pts("lights", ["_LC", "_LP", "_LQ"])
traffic = Pts("traffic", ["_TDIR", "_TP"])
BID = [0]
def nid():
    BID[0] += 1
    return float(BID[0])

AVI_RED = (1.0, 0.06, 0.02)
def light(p, col, inten, size, mode=0, phase=None, period=2.0, flags=0.0):
    lights.add(p, _LC=col, _LP=(inten, size, float(mode)), _LQ=(R.random() if phase is None else phase, period, flags))

def aviation(x, y, z, strobe=False):
    light((x, y, z), AVI_RED, 60.0, 0.9, mode=1, phase=R.random(), period=R.uniform(1.6, 2.4))
    if strobe: light((x, y + 2, z), (1.0, 0.95, 0.9), 120.0, 0.5, mode=2, phase=R.random(), period=R.uniform(1.4, 1.8))

# ---------------------------------------------------------------- far field: hero towers
def info(bid, ty, g, top, crown=None, s2=None):
    return (bid, float(ty), g, top, crown if crown is not None else top, R.random() if s2 is None else s2)

def mast(cx, cz, y0, h, r=1.2, lights_n=3, white=False):
    bid = nid()
    cylinder(city, cx, cz, r, y0, y0 + h * 0.65, info(bid, T_METAL, MN_GROUND_Y, y0 + h), n=8, r1=r * 0.6)
    cylinder(city, cx, cz, r * 0.45, y0 + h * 0.65, y0 + h, info(bid, T_METAL, MN_GROUND_Y, y0 + h), n=6, r1=0.15)
    lines.strip([(cx, y0, cz), (cx, y0 + h, cz)], (0.35, 1.0, 0.0))
    for k in range(lights_n):
        aviation(cx, y0 + h * (k + 1) / lights_n, cz, strobe=(k == lights_n - 1 and white))

def tower_spire(cx, cz, rot, w, h, spire):
    """Tallest tower: chamfered square plan tapering to a narrower top, glass, slim spire."""
    bid = nid(); g = MN_GROUND_Y
    # podium
    prism(city, xf(rect(w * 1.05, w * 1.05), cx, cz, rot), g, g + 55, info(bid, T_OFFICE, g, g + h))
    segs = 8
    for k in range(segs):
        f0, f1 = k / segs, (k + 1) / segs
        s0, s1 = 1.0 - 0.42 * f0, 1.0 - 0.42 * f1
        c0, c1 = 0.12 + 0.25 * f0, 0.12 + 0.25 * f1
        prism(city, xf(chamfer(w, w, w * c0), cx, cz, rot, s0), g + 55 + (h - 55) * f0, g + 55 + (h - 55) * f1,
              info(bid, T_GLASS, g, g + h), top=xf(chamfer(w, w, w * c1), cx, cz, rot, s1), cap=(k == segs - 1))
    # crown ring + parapet (lit)
    s = 0.58
    prism(city, xf(chamfer(w * s * 1.02, w * s * 1.02, w * s * 0.37), cx, cz, rot), g + h, g + h + 9, info(bid, T_CROWN, g, g + h + 9, g + h, 0.92))
    prism(city, xf(circle(w * 0.16, 12), cx, cz, rot), g + h + 9, g + h + 16, info(bid, T_METAL, g, g + h + 16))
    mast(cx, cz, g + h + 16, spire, r=1.6, lights_n=4, white=True)
    for (px, pz) in xf(chamfer(w * s, w * s, w * s * 0.37), cx, cz, rot)[::2]:
        aviation(px, g + h + 9.5, pz)
    return bid

def tower_deco(cx, cz, rot, w, d, h, crown_style, crown_col, mast_h=0.0):
    """Art-deco setback tower: podium, shaft, 3-4 setbacks, a floodlit crown."""
    bid = nid(); g = MN_GROUND_Y
    tiers = [(1.0, 0.0, 0.22), (0.82, 0.22, 0.66), (0.66, 0.66, 0.78), (0.52, 0.78, 0.86)]
    ch = R.uniform(0.0, 0.12)
    for sc, f0, f1 in tiers:
        poly = chamfer(w * sc, d * sc, min(w, d) * sc * ch) if ch > 0.04 else rect(w * sc, d * sc)
        prism(city, xf(poly, cx, cz, rot), g + h * f0, g + h * f1, info(bid, T_DECO, g, g + h, g + h * 0.86))
    y = g + h * 0.86
    if crown_style == "steps":
        steps = 5
        for k in range(steps):
            sc = 0.46 - k * 0.075
            prism(city, xf(rect(w * sc, d * sc), cx, cz, rot), y + k * h * 0.024, y + (k + 1) * h * 0.024, info(bid, T_CROWN, g, g + h, g + h * 0.86, crown_col))
            for (px, pz) in xf(rect(w * sc * 1.01, d * sc * 1.01), cx, cz, rot):
                light((px, y + (k + 1) * h * 0.024 + 0.3, pz), (1.0, 0.8, 0.55), 22.0, 0.5)
        y += steps * h * 0.024
        top = g + h
        prism(city, xf(rect(w * 0.1, d * 0.1), cx, cz, rot), y, top, info(bid, T_CROWN, g, top, g + h * 0.86, crown_col), top=xf(rect(w * 0.02, d * 0.02), cx, cz, rot))
        tip = top
    elif crown_style == "pyramid":
        top = g + h
        prism(city, xf(rect(w * 0.5, d * 0.5), cx, cz, rot), y, y + 4, info(bid, T_DECO, g, g + h, y))
        prism(city, xf(rect(w * 0.5, d * 0.5), cx, cz, rot), y + 4, top, info(bid, T_CROWN, g, top, y + 4, crown_col), top=xf(rect(1, 1), cx, cz, rot))
        tip = top
    elif crown_style == "arches":
        # tiered drum with arched lit bands: stack of shrinking octagons, each lit band
        n = 4
        for k in range(n):
            sc0 = 0.48 - k * 0.09; sc1 = sc0 - 0.03
            y0 = y + k * h * 0.03; y1 = y0 + h * 0.03
            for (px, pz) in xf(chamfer(w * sc0, d * sc0, w * sc0 * 0.3), cx, cz, rot)[::2]:
                light((px, y0 + 0.3, pz), (0.9, 0.93, 1.0), 20.0, 0.45)
            prism(city, xf(chamfer(w * sc0, d * sc0, w * sc0 * 0.3), cx, cz, rot), y0, y1, info(bid, T_CROWN, g, g + h, y, crown_col),
                  top=xf(chamfer(w * sc1, d * sc1, w * sc1 * 0.3), cx, cz, rot))
        y += n * h * 0.03
        top = g + h
        prism(city, xf(chamfer(w * 0.1, d * 0.1, w * 0.03), cx, cz, rot), y, top, info(bid, T_CROWN, g, top, y, crown_col), top=xf(chamfer(0.6, 0.6, 0.15), cx, cz, rot))
        tip = top
    else:  # "lantern": glazed lantern box + cornice
        top = g + h
        prism(city, xf(rect(w * 0.4, d * 0.4), cx, cz, rot), y, top - 6, info(bid, T_CROWN, g, top, y, crown_col))
        prism(city, xf(rect(w * 0.44, d * 0.44), cx, cz, rot), top - 6, top, info(bid, T_DECO, g, top, y))
        tip = top
    if mast_h > 0: mast(cx, cz, tip, mast_h, r=2.0, lights_n=3, white=True)
    else: aviation(cx, tip + 0.5, cz)
    return bid

def tower_glass(cx, cz, rot, w, d, h, style):
    bid = nid(); g = MN_GROUND_Y
    if style == "round":
        poly = rounded(w, d, min(w, d) * 0.3)
    elif style == "chamfer":
        poly = chamfer(w, d, min(w, d) * 0.2)
    else:
        poly = rect(w, d)
    P = xf(poly, cx, cz, rot)
    if style == "slant":
        # sloped roof: heights vary along local x
        loc = poly
        yt = [g + h - (lx / w + 0.5) * h * 0.12 for lx, lz in loc]
        prism(city, P, g, g + h, info(bid, T_GLASS, g, g + h), ytop=yt)
    else:
        prism(city, P, g, g + h, info(bid, T_GLASS, g, g + h))
        # mechanical screen
        prism(city, xf(rect(w * 0.7, d * 0.7), cx, cz, rot), g + h, g + h + 6, info(bid, T_ROOF, g, g + h + 6))
    for (px, pz) in P[:: max(1, len(P) // 4)]:
        if h > 200 and R.random() < 0.5: aviation(px, g + h + 0.5, pz)
    return bid

def tower_pencil(cx, cz, rot, w, d, h):
    bid = nid(); g = MN_GROUND_Y
    poly = notched(w, d, min(w, d) * 0.18)
    prism(city, xf(poly, cx, cz, rot), g, g + h, info(bid, T_PENCIL, g, g + h))
    # crown: slight step + lit top band
    prism(city, xf(notched(w * 0.9, d * 0.9, min(w, d) * 0.16), cx, cz, rot), g + h, g + h + 8, info(bid, T_CROWN, g, g + h + 8, g + h, 0.55))
    for (px, pz) in xf(rect(w * 0.8, d * 0.8), cx, cz, rot)[::2]:
        aviation(px, g + h + 8.5, pz)
    return bid

def tower_office(cx, cz, rot, w, d, h, ty=T_OFFICE):
    bid = nid(); g = MN_GROUND_Y
    prism(city, xf(rect(w, d), cx, cz, rot), g, g + h, info(bid, ty, g, g + h))
    if R.random() < 0.7:
        prism(city, xf(rect(w * R.uniform(0.3, 0.6), d * R.uniform(0.3, 0.6)), cx + R.uniform(-3, 3), cz + R.uniform(-3, 3), rot), g + h, g + h + R.uniform(4, 9), info(bid, T_ROOF, g, g + h + 9))
    if h > 190:
        aviation(cx, g + h + 9.5, cz)
    return bid

def water_tower(L, cx, cy, cz, s, ty_wood, ty_iron, g):
    """Classic NYC wooden rooftop water tank on a steel stand. s = scale (1 = 4.2 m tank)."""
    bid = nid()
    r = 2.1 * s; leg = 4.2 * s; th = 4.8 * s
    for a in range(4):
        ang = math.pi / 4 + a * math.pi / 2
        lx, lz = cx + math.cos(ang) * r * 0.75, cz + math.sin(ang) * r * 0.75
        beam(L, (lx, cy, lz), (cx + math.cos(ang) * r * 0.62, cy + leg, cz + math.sin(ang) * r * 0.62), 0.22 * s, 0.22 * s, info(bid, ty_iron, g, cy + leg))
    beam(L, (cx - r * 0.55, cy + leg * 0.5, cz - r * 0.55), (cx + r * 0.55, cy + leg * 0.5, cz + r * 0.55), 0.1 * s, 0.1 * s, info(bid, ty_iron, g, cy + leg))
    beam(L, (cx + r * 0.55, cy + leg * 0.5, cz - r * 0.55), (cx - r * 0.55, cy + leg * 0.5, cz + r * 0.55), 0.1 * s, 0.1 * s, info(bid, ty_iron, g, cy + leg))
    prism(L, xf(circle(r * 1.05, 16), cx, cz, 0), cy + leg - 0.25 * s, cy + leg, info(bid, ty_iron, g, cy + leg))
    prism(L, xf(circle(r, 20), cx, cz, 0), cy + leg, cy + leg + th, info(bid, ty_wood, cy + leg, cy + leg + th), cap=False, top=xf(circle(r * 0.96, 20), cx, cz, 0))
    prism(L, xf(circle(r * 1.02, 20), cx, cz, 0), cy + leg + th, cy + leg + th + 1.7 * s, info(bid, ty_iron if L is near else T_ROOF, g, cy + leg + th + 1.7 * s), top=xf(circle(0.12 * s, 20), cx, cz, 0))
    return cy + leg + th + 1.7 * s

# ---------------------------------------------------------------- far field: layout
HERO = []
def add_hero(fn, *a):
    HERO.append((a[0], a[1]))
    return fn(*a)

ROT_DT = math.radians(14)   # downtown street grid rotation
ROT_MT = math.radians(-8)   # midtown grid rotation
# Downtown cluster (heading ~ -25..+2 deg, 1050-1650 m)
add_hero(tower_spire, -175, -1310, ROT_DT, 60, 418, 128)
add_hero(tower_deco, -330, -1185, ROT_DT, 46, 40, 292, "steps", 0.12, 0)
add_hero(tower_deco, -15, -1215, ROT_DT, 40, 40, 252, "pyramid", 0.47, 0)
add_hero(tower_deco, -470, -1395, ROT_DT, 44, 36, 268, "lantern", 0.3, 0)
add_hero(tower_glass, -95, -1155, ROT_DT, 42, 30, 232, "chamfer")
add_hero(tower_glass, -410, -1290, ROT_DT, 48, 34, 262, "slant")
add_hero(tower_glass, 85, -1385, ROT_DT, 46, 38, 205, "box")
add_hero(tower_glass, -260, -1480, ROT_DT, 52, 40, 298, "round")
add_hero(tower_glass, -610, -1250, ROT_DT, 40, 40, 215, "box")
add_hero(tower_glass, 140, -1190, ROT_DT, 34, 34, 178, "round")
add_hero(tower_pencil, -45, -1430, ROT_DT, 26, 30, 330)
add_hero(tower_office, -235, -1120, ROT_DT, 50, 38, 168)
add_hero(tower_office, -540, -1135, ROT_DT, 46, 40, 150)
add_hero(tower_office, 30, -1110, ROT_DT, 52, 34, 140)
add_hero(tower_office, -380, -1520, ROT_DT, 60, 44, 210)
add_hero(tower_office, -150, -1560, ROT_DT, 54, 40, 236, T_DECO)
add_hero(tower_office, 230, -1290, ROT_DT, 42, 42, 160)
add_hero(tower_office, -700, -1380, ROT_DT, 50, 50, 175)
# Midtown cluster (heading ~ +2..+30 deg, 2100-2600 m)
add_hero(tower_deco, 470, -2380, ROT_MT, 60, 46, 381, "steps", 0.66, 62)
add_hero(tower_deco, 700, -2260, ROT_MT, 48, 44, 318, "arches", 0.92, 0)
add_hero(tower_pencil, 980, -2460, ROT_MT, 24, 30, 436)
add_hero(tower_pencil, 1130, -2390, ROT_MT, 30, 30, 352)
add_hero(tower_pencil, 820, -2560, ROT_MT, 20, 26, 472)
add_hero(tower_glass, 260, -2500, ROT_MT, 34, 30, 300, "round")
add_hero(tower_glass, 600, -2180, ROT_MT, 50, 40, 265, "box")
add_hero(tower_glass, 360, -2240, ROT_MT, 44, 44, 240, "chamfer")
add_hero(tower_glass, 1300, -2280, ROT_MT, 60, 34, 285, "slant")
add_hero(tower_glass, 900, -2150, ROT_MT, 40, 40, 230, "round")
add_hero(tower_deco, 1460, -2420, ROT_MT, 42, 40, 300, "lantern", 0.55, 0)
add_hero(tower_deco, 160, -2300, ROT_MT, 40, 36, 262, "lantern", 0.25, 0)
add_hero(tower_office, 540, -2100, ROT_MT, 58, 44, 210)
add_hero(tower_office, 1050, -2250, ROT_MT, 56, 40, 236)
add_hero(tower_office, 1180, -2120, ROT_MT, 50, 50, 196)
add_hero(tower_office, 760, -2420, ROT_MT, 56, 44, 250, T_DECO)
add_hero(tower_office, 50, -2200, ROT_MT, 60, 50, 205)
add_hero(tower_office, 1600, -2300, ROT_MT, 50, 50, 220)
add_hero(tower_glass, 1750, -2200, ROT_MT, 44, 30, 190, "chamfer")
add_hero(tower_office, -80, -2420, ROT_MT, 50, 40, 230, T_DECO)

def near_hero(x, z, r):
    return any((x - hx) ** 2 + (z - hz) ** 2 < r * r for hx, hz in HERO)

def height_field(x, z):
    d1 = math.hypot((x + 230) / 1.0, (z + 1310) / 1.3)
    d2 = math.hypot((x - 760) / 1.2, (z + 2330) / 1.0)
    h = 22 + 14 * R.random()
    h += 150 * math.exp(-(d1 / 300) ** 2) + 170 * math.exp(-(d2 / 420) ** 2)
    h += 45 * math.exp(-((z + 1900) / 500) ** 2)   # the in-between (Village / Chelsea-like) mid-rise belt
    # lower near the bulkhead
    sd = shore_m(x) - z
    h *= min(1.0, 0.35 + sd / 160.0)
    if R.random() < 0.06: h *= R.uniform(1.6, 2.6)
    return h

MIDS = []
def mid_building(cx, cz, rot, w, d, h):
    MIDS.append((cx, cz, rot, w, d, h))

def emit_mid(cx, cz, rot, w, d, h):
    bid = nid(); g = MN_GROUND_Y
    ty = T_MID
    r = R.random()
    if h > 90 and r < 0.55: ty = T_OFFICE
    elif h > 70 and r < 0.75: ty = T_GLASS if R.random() < 0.4 else T_OFFICE
    if h > 60 and R.random() < 0.5:   # wedding-cake setback
        f = R.uniform(0.55, 0.8)
        prism(city, xf(rect(w, d), cx, cz, rot), g, g + h * f, info(bid, ty, g, g + h))
        prism(city, xf(rect(w * 0.75, d * 0.75), cx, cz, rot), g + h * f, g + h, info(bid, ty, g, g + h))
    else:
        prism(city, xf(rect(w, d), cx, cz, rot), g, g + h, info(bid, ty, g, g + h))
    # rooftop: bulkhead or water tower
    rr = R.random()
    if h < 70 and rr < 0.35:
        ox, oz = R.uniform(-w / 4, w / 4), R.uniform(-d / 4, d / 4)
        water_tower(city, cx + ox, g + h, cz + oz, R.uniform(0.9, 1.25), T_ROOF, T_ROOF, g)
    elif rr < 0.8:
        prism(city, xf(rect(w * R.uniform(0.2, 0.4), d * R.uniform(0.2, 0.4)), cx + R.uniform(-w / 5, w / 5), cz + R.uniform(-d / 5, d / 5), rot), g + h, g + h + R.uniform(2.5, 5), info(bid, T_ROOF, g, g + h + 5))
    if h > 170: aviation(cx, g + h + 0.5, cz)

def lay_grid(x0, x1, z0, z1, rot, bw, bd, street):
    c, s_ = math.cos(rot), math.sin(rot)
    # iterate over grid in rotated space
    span = max(x1 - x0, z1 - z0) * 1.5
    cx0, cz0 = (x0 + x1) / 2, (z0 + z1) / 2
    nx = int(span / (bw + street)); nz = int(span / (bd + street))
    for i in range(-nx // 2, nx // 2):
        for j in range(-nz // 2, nz // 2):
            lx = i * (bw + street); lz = j * (bd + street)
            bx = cx0 + lx * c - lz * s_; bz = cz0 + lx * s_ + lz * c
            if not (x0 <= bx <= x1 and z0 <= bz <= z1): continue
            if bz > shore_m(bx) - 45: continue
            dist = math.hypot(bx, bz)
            # subdivide block into lots along its long side
            nl = R.choice([1, 2, 2, 3, 3, 4])
            lot = bw / nl
            for k in range(nl):
                ox = -bw / 2 + lot * (k + 0.5)
                for side in (-1, 1) if bd > 45 else (0,):
                    oz = side * bd / 4
                    px = bx + ox * c - oz * s_; pz = bz + ox * s_ + oz * c
                    if near_hero(px, pz, 42): continue
                    h = height_field(px, pz)
                    # behind the front rows only taller buildings are visible: thin out
                    if dist > 1500 and h < 40 and R.random() < 0.6: continue
                    if dist > 2000 and h < 70 and R.random() < 0.6: continue
                    ww = lot * R.uniform(0.82, 0.97); dd = (bd / (2 if side else 1)) * R.uniform(0.8, 0.95)
                    mid_building(px, pz, rot, ww, dd, h)

lay_grid(-1500, 300, -2000, -930, ROT_DT, 70, 52, 16)
lay_grid(300, 2600, -2900, -940, ROT_MT, 80, 60, 18)
lay_grid(-400, 300, -2900, -2000, ROT_MT, 80, 60, 18)

# occlusion cull: from a conservative eye (slightly above any kitchen camera) the skyline is a 1D horizon
# per azimuth; a mid-rise is kept only if it pokes above the horizon of everything nearer.
EYE = (-0.8, 4.0, 0.0)
BIN = math.radians(0.08)
horizon = {}
def ang_span(cx, cz, w, d):
    r = math.hypot(w, d) / 2 * 0.75
    dist = math.hypot(cx - EYE[0], cz - EYE[2])
    a = math.atan2(cx - EYE[0], -(cz - EYE[2]))
    half = math.atan2(r, dist)
    return a - half, a + half, dist
cands = [(math.hypot(c[0], c[1]), c, False) for c in MIDS] + [(math.hypot(hx, hz), (hx, hz, 0, 40, 40, 200), True) for hx, hz in HERO]
cands.sort(key=lambda t: t[0])
kept = 0
for dist, c, hero in cands:
    cx, cz, rot, w, d, h = c
    a0, a1, dd = ang_span(cx, cz, w, d)
    e = math.atan2(MN_GROUND_Y + h + 6 - EYE[1], dd)
    b0, b1 = int(math.floor(a0 / BIN)), int(math.floor(a1 / BIN))
    vis = hero or any(horizon.get(k, -9) < e + math.radians(0.15) for k in range(b0, b1 + 1))
    if not vis: continue
    if not hero:
        emit_mid(*c); kept += 1
    # only the solid core of the building occludes
    ecore = math.atan2(MN_GROUND_Y + h - EYE[1], dd)
    for k in range(b0 + 1, b1):
        if horizon.get(k, -9) < ecore: horizon[k] = ecore
print("SKYLINE mid-rises kept", kept, "of", len(MIDS))

# Manhattan ground + FDR-style elevated drive along the bulkhead
g = MN_GROUND_Y
bid = nid()
gx = [x for x in range(-1600, 2801, 200)]
for i in range(len(gx) - 1):
    xa, xb = gx[i], gx[i + 1]
    city.poly([(xa, g, shore_m(xa)), (xb, g, shore_m(xb)), (xb, g, -3200), (xa, g, -3200)],
              [(xa, shore_m(xa)), (xb, shore_m(xb)), (xb, -3200), (xa, -3200)], (bid, float(T_GROUND), g), (g, g, 0.5))
    # bulkhead face down to the water
    city.poly([(xb, WATER_Y - 1, shore_m(xb)), (xa, WATER_Y - 1, shore_m(xa)), (xa, g, shore_m(xa)), (xb, g, shore_m(xb))],
              [(0, 0)] * 4, (bid, float(T_ROOF), g), (g, g, 0.5))
# elevated drive deck (with lamps + traffic)
fdr = []
bid = nid()
for i in range(len(gx) - 1):
    xa, xb = gx[i], gx[i + 1]
    za, zb = shore_m(xa) - 14, shore_m(xb) - 14
    beam(city, (xa, g + 7, za), (xb, g + 7, zb), 22, 1.6, info(bid, T_METAL, g, g + 8))
    for k in range(4):
        t = k / 4
        x = xa + (xb - xa) * t; z = za + (zb - za) * t
        beam(city, (x, g, z), (x, g + 6.2, z), 1.2, 1.2, info(bid, T_METAL, g, g + 8))
x = -1500.0
while x < 2700:
    z = shore_m(x) - 14
    if R.random() < 0.82:
        led = R.random() < 0.3
        col = (0.85, 0.9, 1.0) if led else (1.0, R.uniform(0.5, 0.6), 0.2)
        light((x, g + R.uniform(11.5, 13.0), z + R.choice((9, -9))), col, R.uniform(10, 26), 0.55, mode=0)
    x += R.uniform(22, 48)
# piers / low pavilions along the bulkhead
for x in range(-1300, 2400, 230):
    if R.random() < 0.55:
        z0 = shore_m(x)
        bidp = nid()
        L = R.uniform(60, 130)
        prism(city, [(x - 12, z0 + L), (x + 12, z0 + L), (x + 12, z0), (x - 12, z0)], WATER_Y + 0.5, WATER_Y + 3.0, info(bidp, T_ROOF, WATER_Y, WATER_Y + 3))
        if R.random() < 0.6:
            prism(city, [(x - 10, z0 + L - 5), (x + 10, z0 + L - 5), (x + 10, z0 + 5), (x - 10, z0 + 5)], WATER_Y + 3, WATER_Y + 3 + R.uniform(6, 12), info(bidp, T_ROOF, WATER_Y + 3, WATER_Y + 12))
        pc = R.choice([(1.0, 0.82, 0.6), (1.0, 0.6, 0.28), (0.85, 0.9, 1.0)])
        for k in range(int(L // 26)):
            for xo in (x - 11, x + 11):
                if R.random() < 0.8:
                    light((xo, WATER_Y + 6.5, z0 + 9 + k * 26), pc, R.uniform(8, 16), 0.4)

# traffic on the elevated drive: two directions
for lane in range(3):
    for dirn in (1, -1):
        z_off = (-4 - lane * 3.2) if dirn > 0 else (4 + lane * 3.2)
        pts = [(x, g + 8.2, shore_m(x) - 14 + z_off) for x in range(-1500, 2700, 300)]
        for i in range(len(pts) - 1):
            a, b = (pts[i], pts[i + 1]) if dirn > 0 else (pts[i + 1], pts[i])
            seglen = math.dist(a, b)
            ncars = int(seglen / R.uniform(22, 60))
            for c_ in range(ncars):
                traffic.add(a, _TDIR=(b[0] - a[0], b[1] - a[1], b[2] - a[2]), _TP=(R.uniform(13, 22), R.random(), 1.0 if dirn > 0 else 0.0))

# far Jersey / harbor shoreline lights to the far left (open water beyond downtown tip)
for k in range(260):
    ang = math.radians(R.uniform(-80, -48)); dist = R.uniform(3500, 5200)
    x, z = math.sin(ang) * dist, -math.cos(ang) * dist
    if R.random() < 0.15:
        h = R.uniform(40, 180)
        bidj = nid()
        prism(city, xf(rect(R.uniform(25, 45), R.uniform(25, 45)), x, z, R.uniform(0, 1)), g, g + h, info(bidj, R.choice([T_OFFICE, T_GLASS, T_MID]), g, g + h))
    else:
        light((x, g + R.uniform(2, 25), z), R.choice([(1.0, 0.6, 0.3), (1.0, 0.8, 0.6), (0.8, 0.9, 1.0)]), 30.0, 0.8, mode=3)
# Manhattan street lamps (seen through gaps) and lobby glows at the waterfront blocks
for k in range(900):
    x = R.uniform(-1300, 2500); z = R.uniform(shore_m(x) - 400, shore_m(x) - 40)
    light((x, g + 6, z), (1.0, 0.6, 0.28), 16.0, 0.5, mode=0)

# ---------------------------------------------------------------- the bridge
BR_B = (-205.0, -300.0)     # Brooklyn tower (x, z)
BR_M = (-292.0, -800.0)     # Manhattan tower
TOWER_TOP = 72.0            # y of tower top (92 m above water)
DECK_Y = 21.0               # roadway y (41 m above water)
SADDLE_Y = 66.0
SAG_Y = 25.5
bx_, bz_ = BR_M[0] - BR_B[0], BR_M[1] - BR_B[1]
SPAN = math.hypot(bx_, bz_)
AX = (bx_ / SPAN, bz_ / SPAN)           # bridge axis (B -> M)
PX = (-AX[1], AX[0])                    # perpendicular (horizontal)
BR_ROT = math.atan2(AX[1], AX[0])
def bpt(s, o, y):
    """Bridge-local (s along axis from Brooklyn tower, o lateral, y) -> world."""
    return (BR_B[0] + AX[0] * s + PX[0] * o, y, BR_B[1] + AX[1] * s + PX[1] * o)
SIDE = 200.0          # side span length (tower to anchorage)
WIDTH = 26.0
CABLE_O = 12.5

def extruded_outline(L, outer, holes, s, depth, info_, ground):
    """Fill a 2D outline (o, y) with holes using a Blender 2D curve, extrude +-depth/2 along the
    bridge axis around station s, and append the triangles to layer L (world coords, facade UVs)."""
    cu = bpy.data.curves.new("tmp_outline", "CURVE")
    cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = depth / 2; cu.resolution_u = 1
    for loop in [outer] + holes:
        sp = cu.splines.new("POLY")
        sp.points.add(len(loop) - 1)
        for i, (o, y) in enumerate(loop): sp.points[i].co = (o, y, 0, 1)
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new("tmp_outline", cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    co = [v.co.copy() for v in me.vertices]
    bid, ty, g, tpy, cy, s2 = info_
    for tri in me.loop_triangles:
        P = []; UV = []
        n = tri.normal
        for vi in tri.vertices:
            o, y, z = co[vi]
            P.append(bpt(s + z, o, y))
            UV.append((z if abs(n.x) > 0.5 else o, y - ground) if abs(n.y) < 0.7 else (o, z))
        L.poly(P, UV, (bid, ty, g), (tpy, cy, s2))
    ob.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)

def pointed_arch(o0, o1, y0, apex, n=10):
    """Gothic two-centred arch opening (o0..o1, springing at y0 + 0.55 of the rise)."""
    w = o1 - o0; spring = y0 + (apex - y0) * 0.55; rise = apex - spring
    pts = [(o0, y0), (o1, y0), (o1, spring)]
    for k in range(1, n):          # right half from springing to apex
        t = k / n
        pts.append((o1 - w / 2 * (1 - math.cos(t * math.pi / 2)) ** 0.85, spring + rise * math.sin(t * math.pi / 2)))
    pts.append(((o0 + o1) / 2, apex))
    for k in range(n - 1, 0, -1):
        t = k / n
        pts.append((o0 + w / 2 * (1 - math.cos(t * math.pi / 2)) ** 0.85, spring + rise * math.sin(t * math.pi / 2)))
    pts.append((o0, spring))
    return pts

def masonry_tower(s):
    bid = nid()
    gy = WATER_Y - 1
    I = (bid, float(T_MASONRY), gy, TOWER_TOP, DECK_Y, 0.5)
    hw = WIDTH / 2 + 6.0
    # battered shaft outline (wider at the waterline), stepped cornice at the top
    outer = [(-hw - 1.2, gy), (hw + 1.2, gy), (hw, DECK_Y + 30), (hw, TOWER_TOP - 6), (hw + 0.9, TOWER_TOP - 5), (hw + 0.9, TOWER_TOP - 3.6),
             (hw + 0.4, TOWER_TOP - 3.6), (hw + 0.4, TOWER_TOP), (-hw - 0.4, TOWER_TOP), (-hw - 0.4, TOWER_TOP - 3.6), (-hw - 0.9, TOWER_TOP - 3.6),
             (-hw - 0.9, TOWER_TOP - 5), (-hw, TOWER_TOP - 6), (-hw, DECK_Y + 30)]
    holes = [pointed_arch(-WIDTH / 2 + 0.5, -3.2, DECK_Y - 3.5, DECK_Y + 33), pointed_arch(3.2, WIDTH / 2 - 0.5, DECK_Y - 3.5, DECK_Y + 33)]
    extruded_outline(bridge, outer, holes, s, 15.0, I, gy)
    # pilaster strips on the faces (shallow, catch the floodlight) and the caisson
    for o in (-hw + 2.2, -1.2, hw - 4.6):
        for side in (-1, 1):
            a0, a1 = (7.5, 8.3) if side > 0 else (-8.3, -7.5)
            poly = [(p[0], p[2]) for p in (bpt(s + a0, o, 0), bpt(s + a1, o, 0), bpt(s + a1, o + 2.4, 0), bpt(s + a0, o + 2.4, 0))]
            prism(bridge, poly, WATER_Y + 4, TOWER_TOP - 6, I)
    poly = [(p[0], p[2]) for p in (bpt(s - 13, -hw - 3, 0), bpt(s + 13, -hw - 3, 0), bpt(s + 13, hw + 3, 0), bpt(s - 13, hw + 3, 0))]
    prism(bridge, poly, gy, WATER_Y + 4, I)
    for o in (-CABLE_O, CABLE_O):
        p = bpt(s, o, 0)
        prism(bridge, xf(rect(3, 5), p[0], p[2], BR_ROT), TOWER_TOP, TOWER_TOP + 2.2, info(bid, T_METAL, gy, TOWER_TOP + 2.2))
    for o in (-hw + 1, hw - 1):
        p = bpt(s, o, TOWER_TOP + 0.6)
        aviation(p[0], p[1], p[2])
    # floodlight fixtures at deck level shining up the faces
    for o in (-hw + 3, 0.0, hw - 3):
        for side in (-1, 1):
            light(bpt(s + side * 9.5, o, DECK_Y + 0.8), (1.0, 0.78, 0.5), 25.0, 0.35)

masonry_tower(0.0)
masonry_tower(SPAN)

def cable_y(s):
    if 0 <= s <= SPAN:
        t = s / SPAN
        return SADDLE_Y + 2 + (SAG_Y - SADDLE_Y - 2) * (1 - (2 * t - 1) ** 2)
    # side spans: from saddle down to anchorage (slightly sagging)
    d = -s if s < 0 else s - SPAN
    t = d / SIDE
    return (SADDLE_Y + 2) + (DECK_Y + 4 - SADDLE_Y - 2) * t - 10 * t * (1 - t)

# deck (stiffening truss box) from anchorage to anchorage, then approaches dropping to land
bid = nid()
S0, S1 = -SIDE - 40, SPAN + SIDE + 40
nseg = 40
for k in range(nseg):
    s0 = S0 + (S1 - S0) * k / nseg; s1 = S0 + (S1 - S0) * (k + 1) / nseg
    def dy(s):
        # gentle camber over the main span
        if 0 <= s <= SPAN: return DECK_Y + 3.0 * math.sin(math.pi * s / SPAN)
        return DECK_Y
    a = bpt(s0, 0, dy(s0) - 2.2); b = bpt(s1, 0, dy(s1) - 2.2)
    beam(bridge, a, b, WIDTH, 4.4, info(bid, T_METAL, WATER_Y, DECK_Y))
    # truss chords along both edges (rails)
    for o in (-WIDTH / 2, WIDTH / 2):
        lines.strip([bpt(s0, o, dy(s0) + 1.3), bpt(s1, o, dy(s1) + 1.3)], (0.25, 0.0, 0.0))
        lines.strip([bpt(s0, o, dy(s0) - 4.4), bpt(s1, o, dy(s1) - 4.4)], (0.25, 0.0, 0.0))
# anchorages
for s in (-SIDE - 20, SPAN + SIDE + 20):
    bida = nid()
    p = bpt(s, 0, 0)
    gy = BK_STREET_Y if s < 0 else MN_GROUND_Y
    prism(bridge, xf(rect(46, 58), p[0], p[2], BR_ROT), gy, DECK_Y + 8, info(bida, T_MASONRY, gy, DECK_Y + 8, DECK_Y))
    prism(bridge, xf(rect(42, 54), p[0], p[2], BR_ROT), DECK_Y + 8, DECK_Y + 10, info(bida, T_MASONRY, gy, DECK_Y + 10, DECK_Y))
# approach ramps down to land on both sides
for sgn in (-1, 1):
    s_start = (-SIDE - 40) if sgn < 0 else (SPAN + SIDE + 40)
    gy = BK_STREET_Y if sgn < 0 else MN_GROUND_Y
    bidr = nid()
    Lr = 260.0
    n = 12
    for k in range(n):
        sa = s_start + sgn * Lr * k / n; sb = s_start + sgn * Lr * (k + 1) / n
        ya = DECK_Y + (gy + 1 - DECK_Y) * (k / n) ** 1.2; yb = DECK_Y + (gy + 1 - DECK_Y) * ((k + 1) / n) ** 1.2
        beam(bridge, bpt(sa, 0, ya - 1.5), bpt(sb, 0, yb - 1.5), WIDTH - 2, 3.0, info(bidr, T_MASONRY, gy, DECK_Y))
        # arches/piers under the approach
        pm = bpt(sa, 0, 0)
        if ya - gy > 6:
            prism(bridge, xf(rect(6, WIDTH - 2), pm[0], pm[2], BR_ROT), gy, ya - 3, info(bidr, T_MASONRY, gy, DECK_Y))
        for o in (-WIDTH / 2 + 1.5, WIDTH / 2 - 1.5):
            pl = bpt(sa, o, ya + 5)
            light(pl, (1.0, 0.62, 0.3), 30.0, 0.5)

# main cables, suspenders, necklace lights, deck lamps
for o in (-CABLE_O, -CABLE_O + 1.4, CABLE_O - 1.4, CABLE_O):
    pts = []
    s = -SIDE
    while s <= SPAN + SIDE + 0.1:
        pts.append(bpt(s, o, cable_y(s)))
        s += 10.0
    lines.strip(pts, (0.55, 1.0, 0.0))
for o in (-CABLE_O, CABLE_O):
    s = -SIDE + 6
    while s < SPAN + SIDE - 5:
        if abs(s) > 6 and abs(s - SPAN) > 6:
            cy = cable_y(s)
            dy_ = DECK_Y + (3.0 * math.sin(math.pi * s / SPAN) if 0 <= s <= SPAN else 0)
            lines.strip([bpt(s, o, cy), bpt(s, o, dy_ + 1.0)], (0.09, 2.0, 0.0))
        s += 7.5
    # necklace bulbs, a little denser on the main span
    s = -SIDE + 4
    while s < SPAN + SIDE - 3:
        light(bpt(s, o * 1.04, cable_y(s) + 0.5), (1.0, 0.88, 0.7), 12.0, 0.35, mode=0)
        s += 9.0
# diagonal stays fanning from the tower tops (signature look of 19th-century hybrids)
for st in (0.0, SPAN):
    for sgn in (-1, 1):
        for o in (-CABLE_O, CABLE_O):
            for k in range(1, 9):
                se = st + sgn * k * 12.5
                if not (-SIDE < se < SPAN + SIDE): continue
                lines.strip([bpt(st, o, TOWER_TOP - 2), bpt(se, o, DECK_Y + 1.2)], (0.08, 2.0, 0.0))
s = -SIDE - 30
while s < SPAN + SIDE + 30:
    for o in (-WIDTH / 2 + 0.8, WIDTH / 2 - 0.8):
        dy_ = DECK_Y + (3.0 * math.sin(math.pi * s / SPAN) if 0 <= s <= SPAN else 0)
        light(bpt(s, o, dy_ + 7.5), (1.0, 0.6, 0.28), 36.0, 0.5, mode=0)
        lines.strip([bpt(s, o, dy_ + 0.5), bpt(s, o, dy_ + 7.4)], (0.18, 0.0, 0.0))
    s += 32.0
# bridge traffic (head lights toward Brooklyn = toward camera, tail lights away)
for lane in range(3):
    for dirn in (1, -1):   # +1 Brooklyn -> Manhattan (tail lights seen), -1 toward us (head lights)
        o = (2.0 + lane * 3.3) * (1 if dirn > 0 else -1)
        sa, sb = (-SIDE - 280, SPAN + SIDE + 280)
        nn = 24
        path = []
        for k in range(nn + 1):
            s = sa + (sb - sa) * k / nn
            if s < -SIDE - 40:
                f = min(1, (-SIDE - 40 - s) / 260); y = DECK_Y + (BK_STREET_Y + 1 - DECK_Y) * f ** 1.2
            elif s > SPAN + SIDE + 40:
                f = min(1, (s - SPAN - SIDE - 40) / 260); y = DECK_Y + (MN_GROUND_Y + 1 - DECK_Y) * f ** 1.2
            else:
                y = DECK_Y + (3.0 * math.sin(math.pi * s / SPAN) if 0 <= s <= SPAN else 0)
            path.append(bpt(s, o, y + 0.8))
        if dirn < 0: path = path[::-1]
        for i in range(len(path) - 1):
            a, b = path[i], path[i + 1]
            seglen = math.dist(a, b)
            for c_ in range(max(1, int(seglen / R.uniform(16, 34)))):
                traffic.add(a, _TDIR=(b[0] - a[0], b[1] - a[1], b[2] - a[2]), _TP=(R.uniform(11, 17), R.random(), 1.0 if dirn > 0 else 0.0))

# ---------------------------------------------------------------- near field: Brooklyn rooftops
NB = []
PENDING = []
WT_PENDING = []
def roof_at(x, z):
    for (x0, x1, z0, z1, r) in NB:
        if x0 <= x <= x1 and z1 <= z <= z0: return r
    return None

def nb_building(x0, x1, z0, z1, roof_y, ground=BK_STREET_Y, win=True, parapet=True, detail=1.0, ty=T_NBRICK, cornice=True):
    """Brick walk-up/loft: walls (with procedural windows in the shader), parapet, coping,
    cornice, roof clutter. x0<x1, z0>z1 (z0 is the street front, nearer the camera)."""
    bid = nid()
    NB.append((x0, x1, z0, z1, roof_y))
    poly = [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
    prism(near, poly, ground, roof_y, info(bid, ty, ground, roof_y, roof_y, R.random()), cap=False)
    # roof deck (tar)
    near.poly([(x0, roof_y, z0), (x1, roof_y, z0), (x1, roof_y, z1), (x0, roof_y, z1)],
              [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], (bid, float(T_NROOF), ground), (roof_y, roof_y, R.random()))
    if parapet:
        ph = R.uniform(0.8, 1.3); t = 0.35
        for (a, b, c, d) in (((x0, z0 - t), (x1, z0 - t), (x1, z0), (x0, z0)), ((x0, z1), (x1, z1), (x1, z1 + t), (x0, z1 + t)),
                             ((x0, z1), (x0 + t, z1), (x0 + t, z0), (x0, z0)), ((x1 - t, z1), (x1, z1), (x1, z0), (x1 - t, z0))):
            prism(near, [a, b, c, d], roof_y, roof_y + ph, info(bid, T_NBRICK, ground, roof_y + ph, roof_y, R.random()))
            # stone coping slightly proud
            prism(near, [(a[0] - 0.06, a[1] - 0.06), (b[0] + 0.06, b[1] - 0.06), (c[0] + 0.06, c[1] + 0.06), (d[0] - 0.06, d[1] + 0.06)],
                  roof_y + ph, roof_y + ph + 0.12, info(bid, T_NSTONE, ground, roof_y + ph + 0.12, roof_y))
        if cornice:   # projecting sheet-metal cornice on the street front
            prism(near, [(x0 - 0.1, z0), (x1 + 0.1, z0), (x1 + 0.1, z0 + 0.7), (x0 - 0.1, z0 + 0.7)], roof_y - 1.1, roof_y - 0.2, info(bid, T_NMETAL, ground, roof_y, roof_y))
            for k in range(int((x1 - x0) / 1.6)):
                bx = x0 + 0.8 + k * 1.6
                prism(near, [(bx - 0.12, z0 + 0.7), (bx + 0.12, z0 + 0.7), (bx + 0.12, z0 + 0.0), (bx - 0.12, z0)], roof_y - 1.5, roof_y - 1.1, info(bid, T_NMETAL, ground, roof_y, roof_y))
    # stair bulkhead (most walk-ups have one) and, on taller ones, a water tank
    if (x1 - x0) > 6 and R.random() < 0.7 and ground == BK_STREET_Y:
        PENDING.append((R.uniform(x0 + 2, x1 - 2), R.uniform(z1 + 3, z0 - 3), roof_y, R.random() < 0.25))
    if (x1 - x0) > 9 and roof_y - ground > 13 and R.random() < 0.22:
        WT_PENDING.append((R.uniform(x0 + 3, x1 - 3), R.uniform(z1 + 3, z0 - 3), roof_y))
    # roof clutter
    n = int(detail * (x1 - x0) * (z0 - z1) / 45) + 2
    for k in range(n):
        cx = R.uniform(x0 + 2, x1 - 2); cz = R.uniform(z1 + 2, z0 - 2)
        r = R.random()
        if r < 0.3:  # HVAC box
            w, d, h = R.uniform(1.2, 2.5), R.uniform(1.0, 2.0), R.uniform(0.9, 1.6)
            prism(near, [(cx - w / 2, cz - d / 2), (cx + w / 2, cz - d / 2), (cx + w / 2, cz + d / 2), (cx - w / 2, cz + d / 2)], roof_y, roof_y + h, info(bid, T_NMETAL, ground, roof_y + h, roof_y))
        elif r < 0.5:  # chimney
            w = R.uniform(0.6, 1.1)
            h = R.uniform(1.2, 2.8)
            prism(near, [(cx - w / 2, cz - w / 2), (cx + w / 2, cz - w / 2), (cx + w / 2, cz + w / 2), (cx - w / 2, cz + w / 2)], roof_y, roof_y + h, info(bid, T_NBRICK, ground, roof_y + h, roof_y, R.random()))
            cylinder(near, cx, cz, w * 0.25, roof_y + h, roof_y + h + 0.5, info(bid, T_NMETAL, ground, roof_y + h + 0.5, roof_y), n=8)
        elif r < 0.62:  # vent pipes
            cylinder(near, cx, cz, 0.12, roof_y, roof_y + R.uniform(0.8, 1.6), info(bid, T_NMETAL, ground, roof_y + 2, roof_y), n=8)
        elif r < 0.75:  # skylight (some lit from the apartment below)
            w, d = R.uniform(1.2, 2.2), R.uniform(1.2, 2.2)
            if R.random() < 0.45:
                near.poly([(cx - w / 2 + 0.2, roof_y + 0.62, cz + d / 2 - 0.2), (cx + w / 2 - 0.2, roof_y + 0.62, cz + d / 2 - 0.2), (cx + w / 2 - 0.2, roof_y + 0.62, cz - d / 2 + 0.2), (cx - w / 2 + 0.2, roof_y + 0.62, cz - d / 2 + 0.2)],
                          [(0, 0), (w, 0), (w, d), (0, d)], (bid, float(T_NWIN), roof_y), (roof_y + 1, roof_y, R.uniform(0.25, 0.6)))
            prism(near, [(cx - w / 2, cz - d / 2), (cx + w / 2, cz - d / 2), (cx + w / 2, cz + d / 2), (cx - w / 2, cz + d / 2)], roof_y, roof_y + 0.6, info(bid, T_NMETAL, ground, roof_y + 0.6, roof_y),
                  top=[(cx - w / 2 + 0.2, cz - d / 2 + 0.2), (cx + w / 2 - 0.2, cz - d / 2 + 0.2), (cx + w / 2 - 0.2, cz + d / 2 - 0.2), (cx - w / 2 + 0.2, cz + d / 2 - 0.2)])
        elif r < 0.8:   # satellite dish on a short post, tilted toward the southern sky
            cylinder(near, cx, cz, 0.04, roof_y, roof_y + 0.9, info(bid, T_NMETAL, ground, roof_y + 1, roof_y), n=6)
            prism(near, xf(circle(0.38, 12), cx, cz, 0), roof_y + 0.75, roof_y + 1.35, info(bid, T_NSTONE, ground, roof_y + 1.4, roof_y),
                  top=xf(circle(0.4, 12), cx, cz + 0.18, 0), cap=True)
        elif r < 0.85:  # TV antenna / satellite mast
            lines.strip([(cx, roof_y, cz), (cx, roof_y + R.uniform(2.5, 4.5), cz)], (0.05, 0.0, 0.0))
    return bid

def bulkhead(x, z, roof_y, w=3.2, d=4.2, h=3.0, lit=False):
    bid = nid()
    prism(near, [(x - w / 2, z - d / 2), (x + w / 2, z - d / 2), (x + w / 2, z + d / 2), (x - w / 2, z + d / 2)], roof_y, roof_y + h, info(bid, T_NBRICK, roof_y - 10, roof_y + h, roof_y, R.random()))
    prism(near, [(x - w / 2 - 0.1, z - d / 2 - 0.1), (x + w / 2 + 0.1, z - d / 2 - 0.1), (x + w / 2 + 0.1, z + d / 2 + 0.1), (x - w / 2 - 0.1, z + d / 2 + 0.1)], roof_y + h, roof_y + h + 0.15, info(bid, T_NSTONE, roof_y - 10, roof_y + h + 0.15, roof_y))
    # door on the front, with a little lamp above it
    near.poly([(x - 0.45, roof_y, z + d / 2 + 0.02), (x + 0.45, roof_y, z + d / 2 + 0.02), (x + 0.45, roof_y + 2.1, z + d / 2 + 0.02), (x - 0.45, roof_y + 2.1, z + d / 2 + 0.02)],
              [(0, 0), (0.9, 0), (0.9, 2.1), (0, 2.1)], (bid, float(T_NWIN if lit else T_NMETAL), roof_y), (roof_y + 2.1, roof_y, 0.9 if lit else 0.1))
    if lit:
        light((x, roof_y + 2.45, z + d / 2 + 0.25), (1.0, 0.68, 0.38), 6.0, 0.08)

def fire_escape(x0, x1, zf, y0, y1, floor_h=3.1):
    """Front-facade fire escape: balconies with railings and zig-zag stairs, black iron."""
    bid = nid()
    y = y0 + floor_h
    k = 0
    while y < y1 - 1.0:
        # platform
        prism(near, [(x0, zf), (x1, zf), (x1, zf + 1.1), (x0, zf + 1.1)], y - 0.06, y, info(bid, T_NIRON, y0, y1))
        # railings (top rail + posts)
        rail_y = y + 0.95
        lines.strip([(x0, rail_y, zf + 1.1), (x1, rail_y, zf + 1.1)], (0.035, 0.0, 0.0))
        lines.strip([(x0, rail_y, zf), (x0, rail_y, zf + 1.1)], (0.035, 0.0, 0.0))
        lines.strip([(x1, rail_y, zf), (x1, rail_y, zf + 1.1)], (0.035, 0.0, 0.0))
        lines.strip([(x0, y + 0.45, zf + 1.1), (x1, y + 0.45, zf + 1.1)], (0.02, 0.0, 0.0))
        xs = x0
        while xs <= x1 + 0.01:
            lines.strip([(xs, y, zf + 1.1), (xs, rail_y, zf + 1.1)], (0.018, 0.0, 0.0))
            xs += 0.12 if R.random() < 0.0 else 0.6
        # stairs to next level
        if y + floor_h < y1 - 1.0:
            sx0, sx1 = (x0 + 0.3, x1 - 0.9) if k % 2 == 0 else (x1 - 0.3, x0 + 0.9)
            beam(near, (sx0, y, zf + 0.55), (sx1, y + floor_h, zf + 0.55), 0.6, 0.08, info(bid, T_NIRON, y0, y1))
            lines.strip([(sx0, y + 0.9, zf + 0.9), (sx1, y + floor_h + 0.9, zf + 0.9)], (0.03, 0.0, 0.0))
        y += floor_h
        k += 1
    # drop ladder
    lines.strip([(x1 - 0.4, y0 + floor_h, zf + 1.05), (x1 - 0.4, y0 + floor_h - 2.5, zf + 1.05)], (0.03, 0.0, 0.0))
    lines.strip([(x1 - 0.8, y0 + floor_h, zf + 1.05), (x1 - 0.8, y0 + floor_h - 2.5, zf + 1.05)], (0.03, 0.0, 0.0))

def string_lights(poles, sag=0.45, spacing=0.95, col=(1.0, 0.58, 0.26), inten=2.2):
    for i in range(len(poles) - 1):
        a, b = poles[i], poles[i + 1]
        n = max(2, int(math.dist(a, b) / spacing))
        pts = []
        for k in range(n + 1):
            t = k / n
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t)
            pts.append(p)
            if 0 < k < n or i == 0:
                light((p[0], p[1] - 0.06, p[2]), (col[0], col[1] * R.uniform(0.95, 1.05), col[2]), inten * R.uniform(0.75, 1.2), 0.07, mode=3 if R.random() < 0.04 else 0)
        lines.strip(pts, (0.012, 0.0, 0.0))

# street directly outside: z from ~-1 to -18. Row 1 across the street (fronts at z=-18)
x = -75.0
row1 = []
while x < 60:
    w = R.choice([6.2, 7.5, 7.6, 9.0, 12.0])
    stories = R.choice([4, 4, 5, 5, 6, 3])
    roof = BK_STREET_Y + stories * 3.3 + R.uniform(0, 1.0)
    if -64 < x < -40: roof = BK_STREET_Y + 8 * 3.3 + 1.2   # a taller loft on the left
    elif -40 <= x < 14: roof = min(roof, BK_STREET_Y + 4 * 3.3 + 0.4)   # keep the bridge + river view open
    row1.append((x, x + w, roof))
    nb_building(x, x + w, -18.0, -18.0 - R.uniform(16, 20), roof, detail=1.0)
    if roof - BK_STREET_Y > 12 and R.random() < 0.5:
        fire_escape(x + 1.2, x + w - 1.2, -18.0, BK_STREET_Y, roof)
    x += w
# Brooklyn Heights sits on a bluff: rows 1-2 on top (street y = -17), the bluff drops at z ~ -84 to the
# waterfront level (y = -19.4) where low warehouses, a park and piers sit. Rows 2-3 stay low in the window's
# view cone so the river stays visible from the window bookmark (eye ~1.5 m, sightline to water at ~-4 deg).
LOW_Y = WATER_Y + 0.6
def row_limit(x, zf, ground):
    """Max roof height so that the row does not block the river as seen from (x~-0.8, y~1.5, z~0)."""
    d = abs(zf) + 30.0
    cone = -0.62 * d < x < 0.55 * d          # roughly the window's horizontal view cone
    return (1.5 - math.tan(math.radians(4.3)) * d) if cone else 99.0
for (zf, zb, xs, xe, smin, smax, gnd) in ((-40.0, -72.0, -110, 80, 3, 5, BK_STREET_Y), (-98.0, -140.0, -190, 140, 1, 3, LOW_Y), (-158.0, -205.0, -260, 180, 1, 3, LOW_Y)):
    x = xs
    while x < xe:
        w = R.choice([7.5, 9.0, 12.0, 16.0, 22.0, 30.0 if gnd == LOW_Y else 12.0])
        stories = R.randint(smin, smax)
        roof = gnd + stories * 3.4 + R.uniform(0, 0.8)
        lim = min(row_limit(x, zf, gnd), row_limit(x + w, zf, gnd))
        if roof > lim: roof = max(gnd + 3.6, lim - R.uniform(0.3, 1.5))
        nb_building(x, x + w, zf, zb + R.uniform(-2, 2), roof, ground=gnd, detail=0.6, cornice=R.random() < 0.6)
        if zf == -40.0 and roof - gnd > 12 and R.random() < 0.4:
            fire_escape(x + 1.2, x + w - 1.2, zf, gnd, roof)
        x += w + (R.choice([0, 0, 0, 6, 9, 14]) if zf < -60 else 0)

# ground: bluff-top streets, the bluff/retaining wall, the waterfront level and its bulkhead
bidg = nid()
for (x0, x1) in [(-900 + 150 * k, -900 + 150 * (k + 1)) for k in range(12)]:
    near.poly([(x0, BK_STREET_Y, -0.5), (x1, BK_STREET_Y, -0.5), (x1, BK_STREET_Y, -84), (x0, BK_STREET_Y, -84)],
              [(x0, -0.5), (x1, -0.5), (x1, -84), (x0, -84)], (bidg, float(T_NGROUND), BK_STREET_Y), (BK_STREET_Y, BK_STREET_Y, 0.3))
    near.poly([(x1, BK_STREET_Y, -84), (x0, BK_STREET_Y, -84), (x0, LOW_Y, -86), (x1, LOW_Y, -86)],
              [(x1, 0), (x0, 0), (x0, 2), (x1, 2)], (bidg, float(T_NSTONE), LOW_Y), (BK_STREET_Y, BK_STREET_Y, 0.3))
    for (za, zb_) in ((-86, -150), (-150, -215)):
        near.poly([(x0, LOW_Y, za), (x1, LOW_Y, za), (x1, LOW_Y, max(zb_, shore_b(x1))), (x0, LOW_Y, max(zb_, shore_b(x0)))],
                  [(x0, za), (x1, za), (x1, zb_), (x0, zb_)], (bidg, float(T_NGROUND), LOW_Y), (LOW_Y, LOW_Y, 0.6))
    za = -215
    near.poly([(x0, LOW_Y, za), (x1, LOW_Y, za), (x1, LOW_Y, shore_b(x1)), (x0, LOW_Y, shore_b(x0))],
              [(x0, za), (x1, za), (x1, shore_b(x1)), (x0, shore_b(x0))], (bidg, float(T_NGROUND), LOW_Y), (LOW_Y, LOW_Y, 0.9))
    near.poly([(x1, WATER_Y - 1.0, shore_b(x1)), (x0, WATER_Y - 1.0, shore_b(x0)), (x0, LOW_Y, shore_b(x0)), (x1, LOW_Y, shore_b(x1))],
              [(x1, 0), (x0, 0), (x0, 2), (x1, 2)], (bidg, float(T_NSTONE), WATER_Y - 1), (LOW_Y, LOW_Y, 0.3))
# street lamps on the bluff streets and the waterfront (cobra heads, sodium-warm)
for xx in range(-300, 260, 31):
    for (zz, gy) in ((-3.0, BK_STREET_Y), (-36.5, BK_STREET_Y), (-90.0, LOW_Y)):
        if R.random() < (0.6 if gy == BK_STREET_Y else 0.3):
            light((xx + R.uniform(-3, 3), gy + 8.2, zz), (1.0, 0.56, 0.24), 22.0, 0.45)

# hero rooftop items in the window view
# 1) a water tower silhouetted against the river, row 2, right of centre
wt_top = water_tower(near, 9.0, roof_at(9.0, -62.0) + 0.3, -62.0, 1.15, T_NWOOD, T_NIRON, BK_STREET_Y)
# 2) another, further and to the left
water_tower(near, -64.0, (roof_at(-64.0, -118.0) or LOW_Y + 6) + 0.3, -118.0, 1.0, T_NWOOD, T_NIRON, LOW_Y)
water_tower(near, -58.0, BK_STREET_Y + 8 * 3.3 + 1.2, -30.0, 1.05, T_NWOOD, T_NIRON, BK_STREET_Y)
# 3) a roof deck with string lights, row 2 left-centre
deck_y = max(roof_at(-12.0, -56.0), roof_at(-20.0, -47.0), roof_at(-4.0, -64.0)) + 0.6
bidd = nid()
prism(near, [(-21, -66), (-3, -66), (-3, -46), (-21, -46)], deck_y - 0.4, deck_y, info(bidd, T_NWOOD, deck_y - 0.4, deck_y))
poles = [(-20.5, deck_y + 3.0, -46.5), (-3.5, deck_y + 3.0, -46.5), (-3.5, deck_y + 3.0, -65.5), (-20.5, deck_y + 3.0, -65.5), (-20.5, deck_y + 3.0, -46.5)]
for p in poles[:-1]:
    lines.strip([(p[0], deck_y, p[2]), p], (0.08, 0.0, 0.0))
string_lights(poles, sag=0.6)
string_lights([(-20.5, deck_y + 3.0, -56.0), (-3.5, deck_y + 3.0, -56.0)], sag=0.9)
for k in range(3):   # planters / furniture blocks
    bx = R.uniform(-19, -6); bz = R.uniform(-64, -48)
    prism(near, [(bx - 0.6, bz - 0.4), (bx + 0.6, bz - 0.4), (bx + 0.6, bz + 0.4), (bx - 0.6, bz + 0.4)], deck_y, deck_y + 0.5, info(bidd, T_NMETAL, deck_y, deck_y + 0.5))
# 4) stair bulkheads with lit doors
bulkhead(-8.0, -26.0, row1[[i for i, r in enumerate(row1) if r[0] <= -8 < r[1]][0]][2], lit=True)
bulkhead(24.0, -55.0, roof_at(24.0, -55.0), lit=False)


for (bx, bz, ry, lit) in PENDING:
    bulkhead(bx, bz, ry, w=R.uniform(2.6, 3.6), d=R.uniform(3.2, 4.6), h=R.uniform(2.6, 3.4), lit=lit)
for (wx, wz, ry) in WT_PENDING:
    water_tower(near, wx, ry + 0.3, wz, R.uniform(0.85, 1.1), T_NWOOD, T_NIRON, BK_STREET_Y)

# Brooklyn waterfront promenade: lamps along the shore and on piers
for xx in range(-700, 500, 57):
    zz = shore_b(xx) + 6
    light((xx, LOW_Y + 4.5, zz), (1.0, 0.72, 0.45), 18.0, 0.35)
    lines.strip([(xx, LOW_Y, zz), (xx, LOW_Y + 4.4, zz)], (0.12, 0.0, 0.0))
for px in (-520, -120, 200):
    z0 = shore_b(px)
    bidp = nid()
    prism(near, [(px - 30, z0), (px + 30, z0), (px + 30, z0 - 160), (px - 30, z0 - 160)], WATER_Y + 0.3, WATER_Y + 2.2, info(bidp, T_NSTONE, WATER_Y, WATER_Y + 2.2))
    for k in range(3):
        for xo in (px - 28, px + 28):
            light((xo, WATER_Y + 6, z0 - 10 - k * 34), (1.0, 0.74, 0.48), 16.0 * R.uniform(0.7, 1.1), 0.35)
            lines.strip([(xo, WATER_Y + 2.2, z0 - 10 - k * 34), (xo, WATER_Y + 5.9, z0 - 10 - k * 34)], (0.12, 0.0, 0.0))

# ---------------------------------------------------------------- boats (local space, animated in JS)
boats = {}
def boat(name, length, beam_, deck_h, cabin):
    L = Tris(name); P = Pts(name + "_lights", ["_LC", "_LP", "_LQ"])
    bid = nid()
    hull = [(-length / 2, 0), (length / 2 - beam_ * 0.6, -beam_ / 2), (length / 2, 0), (length / 2 - beam_ * 0.6, beam_ / 2)]
    hull = [(-length / 2, -beam_ / 2), (length / 2 - beam_ * 0.7, -beam_ / 2), (length / 2, 0), (length / 2 - beam_ * 0.7, beam_ / 2), (-length / 2, beam_ / 2)]
    prism(L, hull, -0.8, deck_h, (bid, float(T_NMETAL), -1, deck_h, deck_h, 0.2))
    y = deck_h
    for (cl, cw, ch, off) in cabin:
        prism(L, [(off - cl / 2, -cw / 2), (off + cl / 2, -cw / 2), (off + cl / 2, cw / 2), (off - cl / 2, cw / 2)], y, y + ch, (bid, float(T_NWIN), y, y + ch, y, 0.8))
        # window row lights (also drawn as points so they reflect/bokeh)
        n = int(cl / 1.6)
        for k in range(n):
            xk = off - cl / 2 + 0.8 + k * 1.6
            for sz in (-cw / 2 - 0.05, cw / 2 + 0.05):
                P.add((xk, y + ch * 0.55, sz), _LC=(1.0, 0.82, 0.6), _LP=(10.0, 0.5, 0.0), _LQ=(R.random(), 2.0, 0.0))
        y += ch
    # nav lights: port red, starboard green, masthead white, stern white
    P.add((length * 0.1, y + 3.0, 0), _LC=(1.0, 0.95, 0.85), _LP=(60.0, 0.4, 0.0), _LQ=(0, 2, 0))
    P.add((length * 0.2, y + 0.3, -beam_ / 2), _LC=(1.0, 0.05, 0.03), _LP=(45.0, 0.35, 0.0), _LQ=(0, 2, 0))
    P.add((length * 0.2, y + 0.3, beam_ / 2), _LC=(0.05, 1.0, 0.25), _LP=(45.0, 0.35, 0.0), _LQ=(0, 2, 0))
    P.add((-length / 2, deck_h + 1.5, 0), _LC=(1.0, 0.95, 0.85), _LP=(30.0, 0.35, 0.0), _LQ=(0, 2, 0))
    lines.strip  # (masts are tiny; skip)
    boats[name] = (L, P)
boat("boat_ferry", 42, 11, 2.2, [(28, 9, 2.6, -2), (16, 8, 2.4, 0)])
boat("boat_tug", 18, 7, 1.8, [(6, 5, 2.4, 1.5), (3.5, 3.5, 2.0, 2.0)])
bl, bp = Tris("boat_barge"), Pts("boat_barge_lights", ["_LC", "_LP", "_LQ"])
bidb = nid()
prism(bl, rect(70, 16), -1.5, 2.0, (bidb, float(T_NMETAL), -1.5, 2, 2, 0.3))
for k in range(4):
    prism(bl, xf(rect(14, 12), -24 + k * 16, 0, 0), 2.0, 5.5, (bidb, float(T_NROOF), 2, 5.5, 5.5, 0.3), top=xf(rect(11, 9), -24 + k * 16, 0, 0))
bp.add((34, 3.5, 0), _LC=(1.0, 0.75, 0.3), _LP=(30.0, 0.35, 4.0), _LQ=(0.3, 1.2, 0))
bp.add((-34, 3.5, 0), _LC=(1.0, 0.75, 0.3), _LP=(30.0, 0.35, 4.0), _LQ=(0.8, 1.2, 0))
boats["boat_barge"] = (bl, bp)

# ---------------------------------------------------------------- write to Blender + export
def bl_co(p): return (p[0], -p[2], p[1])

def mk_material(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    return m

def tris_object(T, mat, parent):
    me = bpy.data.meshes.new(T.name)
    me.from_pydata([bl_co(p) for p in T.P], [], T.F)
    me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uvl.data[li].uv = T.UV[vi]
    a1 = me.attributes.new("_INFO", "FLOAT_VECTOR", "POINT")
    a2 = me.attributes.new("_INFO2", "FLOAT_VECTOR", "POINT")
    a1.data.foreach_set("vector", [c for v in T.I1 for c in v])
    a2.data.foreach_set("vector", [c for v in T.I2 for c in v])
    for p in me.polygons: p.use_smooth = False
    me.materials.append(mk_material(mat))
    ob = bpy.data.objects.new(T.name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    return ob

def pts_object(Pp, mat, parent):
    me = bpy.data.meshes.new(Pp.name)
    me.from_pydata([bl_co(p) for p in Pp.P], [], [])
    for k, vals in Pp.A.items():
        n = len(vals[0])
        # custom attributes are exported verbatim (no axis conversion): they are already in three.js space
        a = me.attributes.new(k, "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", [c for v in vals for c in v])
    me.materials.append(mk_material(mat))
    ob = bpy.data.objects.new(Pp.name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    return ob

def lines_object(Ln, mat, parent):
    me = bpy.data.meshes.new(Ln.name)
    me.from_pydata([bl_co(p) for p in Ln.P], Ln.E, [])
    a = me.attributes.new("_LW", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", [c for v in Ln.W for c in v])
    me.materials.append(mk_material(mat))
    ob = bpy.data.objects.new(Ln.name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    return ob

bpy.ops.wm.read_factory_settings(use_empty=True)
root = bpy.data.objects.new("skyline", None)
bpy.context.scene.collection.objects.link(root)
tris_object(city, "SKY_city", root)
tris_object(near, "SKY_near", root)
tris_object(bridge, "SKY_bridge", root)
lines_object(lines, "SKY_lines", root)
pts_object(lights, "SKY_lights", root)
pts_object(traffic, "SKY_traffic", root)
for name, (L, P) in boats.items():
    ob = tris_object(L, "SKY_near", root)
    pob = pts_object(P, "SKY_lights", ob)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=OUT, export_format="GLB", export_attributes=True, use_mesh_edges=True, use_mesh_vertices=True,
                          export_yup=True, export_apply=False, export_materials="PLACEHOLDER" if False else "EXPORT",
                          export_normals=True, export_tangents=False)
print(f"SKYLINE city tris~{sum(len(f) - 2 for f in city.F)} near~{sum(len(f) - 2 for f in near.F)} bridge~{sum(len(f) - 2 for f in bridge.F)} "
      f"lines {len(lines.E)} lights {len(lights.P)} cars {len(traffic.P)} buildings {int(BID[0])}")
if FINAL:
    dst = os.path.join(ROOT, "assets/models/skyline.glb")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    cli = os.path.join(ROOT, "tools/node_modules/.bin/gltf-transform")
    subprocess.check_call([cli, "meshopt", OUT, dst, "--level", "medium"])
    print("wrote", dst, os.path.getsize(dst))
