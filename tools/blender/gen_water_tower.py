"""NYC rooftop water tank: cedar staves, steel hoops, conical roof, steel stand (owner: skyline near-field unit).

    blender -b -P tools/blender/gen_water_tower.py -- --out assets/build/water_tower.glb

build(rng, L, cx, cy, cz, gallons=10000, ...) writes into the near layer (types N_CEDAR 53, N_IRON 54) and thin
members (ladder, rods) into skyline_lib.lines. Sizes follow docs/facts/skyline_near.json (Rosenwach tank tables).
"""
import math, os, sys, random
sys.path.insert(0, os.path.dirname(__file__))
from gen_dumbo_common import N_CEDAR, N_IRON, N_SHEET, N_TAR

def _ring(cx, cz, r, n, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * i / n), cz + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]

def _band(L, cx, cz, r0, r1, y0, y1, n, inf, u_scale=1.0):
    """Lateral surface from radius r0 at y0 to r1 at y1, outward facing; u = arc length (m), v = y - ground."""
    bid, ty, g, top, crown, s2 = inf
    for i in range(n):
        a0 = 2 * math.pi * i / n; a1 = 2 * math.pi * (i + 1) / n
        # CW in (x,z) maths -> outward: walk with decreasing angle
        p00 = (cx + r0 * math.cos(a1), y0, cz + r0 * math.sin(a1)); p01 = (cx + r0 * math.cos(a0), y0, cz + r0 * math.sin(a0))
        p11 = (cx + r1 * math.cos(a0), y1, cz + r1 * math.sin(a0)); p10 = (cx + r1 * math.cos(a1), y1, cz + r1 * math.sin(a1))
        u0 = (2 * math.pi - a1) * r0 * u_scale; u1 = (2 * math.pi - a0) * r0 * u_scale
        L.poly([p00, p01, p11, p10], [(u0, y0 - g), (u1, y0 - g), (u1, y1 - g), (u0, y1 - g)], (bid, float(ty), g), (top, crown, s2))

def _disc(L, cx, cz, r, y, n, inf, down=False):
    bid, ty, g, top, crown, s2 = inf
    pts = _ring(cx, cz, r, n)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        tri = [(cx, y, cz), (b[0], y, b[1]), (a[0], y, a[1])] if not down else [(cx, y, cz), (a[0], y, a[1]), (b[0], y, b[1])]
        L.poly(tri, [(cx, cz), (tri[1][0], tri[1][2]), (tri[2][0], tri[2][2])], (bid, float(ty), g), (top, crown, s2))

def _box_beam(L, a, b, w, h, inf):
    from skyline_lib import beam
    beam(L, a, b, w, h, inf)

def dims(gallons):
    """Diameter and stave height (m) for a capacity, roughly square tanks: V = pi/4 d^2 h, h ~ 0.95 d."""
    v = gallons * 0.0037854
    d = (v / (math.pi / 4 * 0.95)) ** (1 / 3)
    return d, d * 0.95

def build(rng, L, lines, cx, cy, cz, gallons=10000, leg=None, bid=1.0, ground=None, roof_kind="cone", weather=None, rot=None, lights=None):
    """cy = roof deck y. Returns the top y (finial)."""
    from skyline_lib import prism, xf, rect
    g = cy if ground is None else ground
    d, hs = dims(gallons)
    r = d / 2
    leg = rng.uniform(3.0, 4.6) if leg is None else leg
    rot = rng.uniform(0, math.pi / 2) if rot is None else rot
    s2 = rng.random() if weather is None else weather
    y_floor = cy + leg
    top = y_floor + hs + r * 0.62 + 0.5
    iron = lambda: (bid, N_IRON, cy, top, y_floor, s2)
    # dunnage: two steel beams on the roof, the stand sits on them
    c, s_ = math.cos(rot), math.sin(rot)
    R2 = lambda x, z: (cx + x * c - z * s_, cz + x * s_ + z * c)
    for zz in (-r * 0.7, r * 0.7):
        a = R2(-r * 1.15, zz); b = R2(r * 1.15, zz)
        _box_beam(L, (a[0], cy + 0.15, a[1]), (b[0], cy + 0.15, b[1]), 0.2, 0.3, iron())
    # legs (4 or 6) with cross bracing rods (lines) and a ring girder under the floor
    nl = 4 if gallons < 15000 else 6
    feet = []
    for k in range(nl):
        a = rot + math.pi / nl + 2 * math.pi * k / nl
        fx, fz = cx + math.cos(a) * r * 0.86, cz + math.sin(a) * r * 0.86
        tx, tz = cx + math.cos(a) * r * 0.74, cz + math.sin(a) * r * 0.74
        _box_beam(L, (fx, cy + 0.3, fz), (tx, y_floor - 0.25, tz), 0.2, 0.2, iron())
        feet.append(((fx, cy + 0.3, fz), (tx, y_floor - 0.25, tz)))
    for k in range(nl):
        (a0, a1), (b0, b1) = feet[k], feet[(k + 1) % nl]
        mid = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t)
        lines.strip([mid(a0, a1, 0.12), mid(b0, b1, 0.88)], (0.035, 0.0, 0.0))
        lines.strip([mid(b0, b1, 0.12), mid(a0, a1, 0.88)], (0.035, 0.0, 0.0))
        _box_beam(L, mid(a0, a1, 0.5), mid(b0, b1, 0.5), 0.1, 0.12, iron())        # horizontal strut
    # floor: steel ring girder + timber joists (seen from below as a dark slab)
    _band(L, cx, cz, r * 1.04, r * 1.04, y_floor - 0.35, y_floor, 20, iron())
    _disc(L, cx, cz, r * 1.04, y_floor - 0.35, 20, iron(), down=True)
    # staves (the shader draws staves along u and wetting/weathering along v); slight barrel taper
    n = 28
    cedar = (bid, N_CEDAR, y_floor, y_floor + hs, y_floor, s2)
    _band(L, cx, cz, r, r * 0.97, y_floor, y_floor + hs, n, cedar)
    # hoops: round steel rods, closer near the bottom where the pressure is highest
    hy = 0.12; k = 0
    while hy < hs - 0.1:
        y = y_floor + hy
        _band(L, cx, cz, r * (1.0 - 0.03 * hy / hs) + 0.018, r * (1.0 - 0.03 * hy / hs) + 0.018, y, y + 0.03, n, (bid, N_IRON, cy, top, y_floor, s2))
        hy += 0.16 + 0.34 * (hy / hs) ** 1.3 + rng.uniform(-0.02, 0.02)
        k += 1
    # roof: low cone (or flat with a lip), overhanging the staves, with a finial and a hatch
    yr = y_floor + hs
    rr = r * 1.06
    if roof_kind == "cone":
        cone_h = r * 0.62
        roofinf = (bid, N_CEDAR, yr, yr + cone_h, yr, s2 + 7.0)    # seed > 1 marks roof boards/shingles in the shader
        _band(L, cx, cz, rr, rr, yr - 0.08, yr + 0.05, n, roofinf)
        _band(L, cx, cz, rr, 0.12, yr + 0.05, yr + cone_h, n, roofinf)
        _disc(L, cx, cz, rr, yr - 0.08, n, roofinf, down=True)
        # finial
        _band(L, cx, cz, 0.12, 0.09, yr + cone_h, yr + cone_h + 0.25, 8, iron())
        _band(L, cx, cz, 0.09, 0.0, yr + cone_h + 0.25, yr + cone_h + 0.45, 8, iron())
        top = yr + cone_h + 0.45
    else:
        _band(L, cx, cz, rr, rr, yr - 0.05, yr + 0.2, n, (bid, N_SHEET, yr, yr + 0.2, yr, s2))
        _disc(L, cx, cz, rr, yr + 0.2, n, (bid, N_TAR, yr, yr + 0.2, yr, s2))
        top = yr + 0.2
    # access ladder up the stand and the tank side (lines), facing a random side
    a = rot + 0.3
    lx, lz = cx + math.cos(a) * (r + 0.32), cz + math.sin(a) * (r + 0.32)
    tx, tz = -math.sin(a) * 0.22, math.cos(a) * 0.22
    for sgn in (-1, 1):
        lines.strip([(lx + tx * sgn, cy + 0.2, lz + tz * sgn), (lx + tx * sgn, yr + 0.6, lz + tz * sgn)], (0.03, 0.0, 0.0))
    yy = cy + 0.5
    while yy < yr + 0.4:
        lines.strip([(lx - tx, yy, lz - tz), (lx + tx, yy, lz + tz)], (0.02, 0.0, 0.0)); yy += 0.35
    # overflow / supply pipe down one leg
    px, pz = cx + math.cos(rot - 0.5) * r * 0.5, cz + math.sin(rot - 0.5) * r * 0.5
    lines.strip([(px, cy, pz), (px, y_floor - 0.3, pz)], (0.09, 0.0, 0.0))
    return top

if __name__ == "__main__":
    import skyline_lib
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = argv[argv.index("--out") + 1] if "--out" in argv else "assets/build/water_tower.glb"
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    rng = random.Random(3)
    # a small demo roof with three tanks of different capacities, placed in front of the window
    for i, (gal, x) in enumerate(((5000, -14.0), (10000, -4.0), (20000, 8.0))):
        build(rng, skyline_lib.near, skyline_lib.lines, x, -10.0, -40.0, gallons=gal, bid=float(i + 1), roof_kind="cone" if i != 2 else "flat")
    skyline_lib.near.poly([(-30, -10, -30), (30, -10, -30), (30, -10, -60), (-30, -10, -60)], [(-30, -30), (30, -30), (30, -60), (-30, -60)], (9.0, float(N_TAR), -10.0), (-10.0, -10.0, 0.5))
    import gen_dumbo_blocks
    gen_dumbo_blocks.export(os.path.join(ROOT, out))
