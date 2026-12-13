"""DUMBO streets, park and waterfront from OSM data (owner: skyline near-field unit).

build(rng, data) writes into skyline_lib.near / lines / lights:
  - land base (asphalt, the roadway level) from the OSM coastline, with a granite/timber bulkhead and riprap at the water
  - Belgian-block (sett) carriageways where OSM says surface=sett, with rails where OSM has railway=abandoned
  - concrete sidewalks along every car road, raised 15 cm behind granite kerbs, trimmed at intersections
  - park paving, lawns with granite edging, piers on piles, benches, fences
  - trees (November canopies) and lamp posts with real fixtures: Bishop's Crook + Teardrop on the streets, pole-top lanterns
    in the park; OSM lamp nodes plus infill where OSM has gaps
Type ids: see gen_dumbo_common.py (50-69).
"""
import math, os, sys, random, json
sys.path.insert(0, os.path.dirname(__file__))
from gen_dumbo_common import *
import gen_water_tower
from skyline_lib import nid

CAR = ("primary", "secondary", "tertiary", "residential", "unclassified", "service", "living_street", "primary_link", "secondary_link", "tertiary_link")

def strip(L, pts, w, y, inf, uoff=0.0, side=None):
    """Flat strip of width w along a polyline at height y (uv: u along, v across in metres). side=+1/-1: one-sided."""
    bid, ty, g, top, crown, s2 = inf
    u = uoff
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        L_ = math.dist(a, b)
        if L_ < 1e-3: continue
        dx, dz = (b[0] - a[0]) / L_, (b[1] - a[1]) / L_
        nx, nz = -dz, dx
        o0, o1 = (-w / 2, w / 2) if side is None else ((0, w) if side > 0 else (-w, 0))
        A0 = (a[0] + nx * o0, y, a[1] + nz * o0); A1 = (a[0] + nx * o1, y, a[1] + nz * o1)
        B0 = (b[0] + nx * o0, y, b[1] + nz * o0); B1 = (b[0] + nx * o1, y, b[1] + nz * o1)
        # up-facing: CW in (x,z) maths
        L.poly([A0, A1, B1, B0], [(u, o0), (u, o1), (u + L_, o1), (u + L_, o0)], (bid, float(ty), g), (top, crown, s2))
        u += L_
    return u

def resample(pts, step):
    out = [pts[0]]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]; L_ = math.dist(a, b); n = max(1, int(L_ / step))
        for k in range(1, n + 1):
            t = k / n; out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out

# ---------------------------------------------------------------- geometry pieces
def blob(L, c, r, inf, rng, n_lat=4, n_lon=7):
    """Irregular ellipsoid (tree canopy lobe)."""
    bid, ty, g, top, crown, s2 = inf
    cx, cy, cz = c; rx, ry, rz = r
    rows = []
    for i in range(n_lat + 1):
        th = math.pi * i / n_lat
        row = []
        for j in range(n_lon):
            ph = 2 * math.pi * j / n_lon + (0.5 * i)
            k = 1.0 + rng.uniform(-0.18, 0.18) if 0 < i < n_lat else 1.0
            row.append((cx + rx * k * math.sin(th) * math.cos(ph), cy + ry * k * math.cos(th), cz + rz * k * math.sin(th) * math.sin(ph)))
        rows.append(row)
    for i in range(n_lat):
        for j in range(n_lon):
            a, b = rows[i][j], rows[i][(j + 1) % n_lon]
            c_, d = rows[i + 1][(j + 1) % n_lon], rows[i + 1][j]
            uv = [(p[0] + p[2], p[1] - g) for p in (a, b, c_, d)]
            L.poly([a, b, c_, d], uv, (bid, float(ty), g), (top, crown, s2))

def limb(L, a, b, r0, r1, inf, n=4):
    """Tapered n-sided branch from a to b (bark), so branches are shaded geometry, not lines."""
    ax, ay, az = a; bx, by, bz = b
    dx, dy, dz = bx - ax, by - ay, bz - az
    ln = math.sqrt(dx * dx + dy * dy + dz * dz) or 1e-6
    ux, uy, uz = dx / ln, dy / ln, dz / ln
    # two perpendicular vectors
    px, py, pz = (-uz, 0.0, ux) if abs(uy) < 0.9 else (1.0, 0.0, 0.0)
    pl = math.sqrt(px * px + py * py + pz * pz); px, py, pz = px / pl, py / pl, pz / pl
    qx, qy, qz = uy * pz - uz * py, uz * px - ux * pz, ux * py - uy * px
    bid, ty, g, top, crown, s2 = inf
    ring = lambda c, r, k: (c[0] + (px * math.cos(k) + qx * math.sin(k)) * r, c[1] + (py * math.cos(k) + qy * math.sin(k)) * r, c[2] + (pz * math.cos(k) + qz * math.sin(k)) * r)
    for i in range(n):
        k0, k1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        A0, A1, B1, B0 = ring(a, r0, k0), ring(a, r0, k1), ring(b, r1, k1), ring(b, r1, k0)
        L.poly([A0, A1, B1, B0], [(0, 0), (1, 0), (1, ln), (0, ln)], (bid, float(ty), g), (top, crown, s2))

def tree(rng, L, lines, x, z, gy, bid, kind=None, detail=1.0):
    """Park tree in mid-November, mostly bare: tapered bark geometry for trunk, limbs and branches, line-ribbon twigs,
    and only a few small clusters of leftover leaves on the planes (no leaf cards). Size varies 0.6-1.5x."""
    sc = rng.uniform(0.6, 1.5) if kind != "small" else rng.uniform(0.5, 0.8)
    h = 8.2 * sc
    cw = h * rng.uniform(0.38, 0.5)
    trunk_h = h * rng.uniform(0.28, 0.38)
    s2 = rng.random()
    bark = (bid, N_FOLIAGE, gy, gy + h, gy, 2.0 + s2)        # seed >= 2: bark
    gen_water_tower._band(L, x, z, 0.16 * sc + 0.06, 0.11 * sc + 0.05, gy, gy + trunk_h, 5, bark)
    la = rng.uniform(0, 6.28); ln_ = rng.uniform(0.0, 0.08) * trunk_h
    top_ = (x + math.cos(la) * ln_, gy + trunk_h, z + math.sin(la) * ln_)
    nl = rng.randint(3, 4) if detail >= 1.0 else 2
    plane = s2 >= 0.5                                         # planes keep a thin brown canopy; locusts are bare
    for k in range(nl):
        a = 2 * math.pi * k / nl + rng.uniform(-0.4, 0.4)
        el = rng.uniform(0.9, 1.25)                           # limb elevation (rad)
        L1 = (h - trunk_h) * rng.uniform(0.45, 0.6)
        p1 = (x + math.cos(a) * math.cos(el) * L1 * 0.8, gy + trunk_h + math.sin(el) * L1, z + math.sin(a) * math.cos(el) * L1 * 0.8)
        limb(L, top_, p1, 0.075 * sc + 0.025, 0.035 * sc + 0.015, bark, n=3)
        nb = 4 if detail >= 1.0 else 2
        for m in range(nb):
            b2 = a + rng.uniform(-0.9, 0.9); up = rng.uniform(0.3, 1.1)
            L2 = cw * rng.uniform(0.35, 0.55)
            p2 = (p1[0] + math.cos(b2) * L2 * math.cos(up), p1[1] + math.sin(up) * L2, p1[2] + math.sin(b2) * L2 * math.cos(up))
            if detail >= 1.0: limb(L, p1, p2, 0.028 * sc + 0.008, 0.012, bark, n=3)
            else: lines.strip([p1, p2], (0.05 * sc, 0.0, 0.0))
            for q in range(3):                                # twigs: thin bark geometry near, line ribbons far
                b3 = b2 + rng.uniform(-0.9, 0.9); L3 = cw * rng.uniform(0.18, 0.32)
                p3 = (p2[0] + math.cos(b3) * L3, p2[1] + L3 * rng.uniform(0.2, 0.9), p2[2] + math.sin(b3) * L3)
                if detail >= 1.0: limb(L, p2, p3, 0.012, 0.004, bark, n=3)
                else: lines.strip([p2, p3], (0.018, 0.0, 0.0))
            if plane and m == 0 and rng.random() < 0.6:       # a small cluster of leftover leaves
                blob(L, p2, (cw * 0.14, cw * 0.1, cw * 0.14), (bid, N_FOLIAGE, gy, gy + h, gy + trunk_h, s2), rng, n_lat=2, n_lon=5)

def bishops_crook(rng, L, lines, x, z, gy, bid, toward, col=K3000):
    """NYC DOT Bishop's Crook pole with a Teardrop luminaire (docs/facts/skyline_near.json)."""
    iron = (bid, N_IRON, gy, gy + 8.0, gy, 0.45)
    gen_water_tower._band(L, x, z, 0.26, 0.2, gy, gy + 0.25, 6, iron)          # base plinth
    gen_water_tower._band(L, x, z, 0.2, 0.13, gy + 0.25, gy + 1.3, 6, iron)    # fluted base
    gen_water_tower._band(L, x, z, 0.16, 0.16, gy + 1.3, gy + 1.42, 6, iron)   # collar
    gen_water_tower._band(L, x, z, 0.09, 0.065, gy + 1.42, gy + 7.3, 5, iron)  # shaft
    from skyline_lib import beam
    # the crook: an arc out toward the road and down
    dx, dz = toward
    pts = []
    for k in range(6):
        a = math.pi * k / 5          # 0..pi
        rr = 0.62
        pts.append((x + dx * (rr - rr * math.cos(a)), gy + 7.3 + rr * math.sin(a) * 0.9, z + dz * (rr - rr * math.cos(a))))
    for k in range(5):
        beam(L, pts[k], pts[k + 1], 0.07, 0.07, iron)
    # decorative scroll under the arm (line)
    lines.strip([(x, gy + 6.9, z), (x + dx * 0.45, gy + 7.15, z + dz * 0.45), (x + dx * 0.75, gy + 7.4, z + dz * 0.75)], (0.025, 0.0, 0.0))
    tip = pts[-1]
    # teardrop luminaire: cap, finial ring and the glass drop below
    lx, ly, lz = tip[0], tip[1] - 0.12, tip[2]
    gen_water_tower._band(L, lx, lz, 0.05, 0.26, ly, ly - 0.16, 10, iron)
    gen_water_tower._disc(L, lx, lz, 0.26, ly - 0.16, 10, iron, down=True)
    glass = (bid, N_LAMP, ly - 0.75, ly - 0.16, ly - 0.45, 1.0)
    gen_water_tower._band(L, lx, lz, 0.24, 0.2, ly - 0.16, ly - 0.5, 10, glass)
    gen_water_tower._band(L, lx, lz, 0.2, 0.04, ly - 0.5, ly - 0.75, 10, glass)
    lamp((lx, ly - 0.42, lz), col, 6.0, 0.28, shade=52.0, rng_range=40.0, kind=0)
    return (lx, ly - 0.42, lz)

def park_lantern(rng, L, lines, x, z, gy, bid, col=K3000):
    iron = (bid, N_IRON, gy, gy + 4.6, gy, 0.5)
    gen_water_tower._band(L, x, z, 0.14, 0.1, gy, gy + 0.6, 8, iron)
    gen_water_tower._band(L, x, z, 0.065, 0.055, gy + 0.6, gy + 4.0, 8, iron)
    glass = (bid, N_LAMP, gy + 4.0, gy + 4.55, gy + 4.25, 1.0)
    gen_water_tower._band(L, x, z, 0.14, 0.2, gy + 4.0, gy + 4.5, 8, glass)
    gen_water_tower._band(L, x, z, 0.26, 0.26, gy + 4.5, gy + 4.56, 8, iron)
    gen_water_tower._band(L, x, z, 0.26, 0.05, gy + 4.56, gy + 4.75, 8, iron)
    gen_water_tower._disc(L, x, z, 0.26, gy + 4.5, 8, iron, down=True)
    lamp((x, gy + 4.25, z), K2700, 3.2, 0.2, shade=30.0, rng_range=22.0, kind=0)

def bench(rng, L, x, z, gy, rot, bid):
    inf = (bid, N_DECK, gy, gy + 0.9, gy, 0.6)
    box(L, x, z, 1.8, 0.45, gy + 0.42, gy + 0.47, inf, rot)
    c, s_ = math.cos(rot), math.sin(rot)
    bx, bz = x + 0.22 * -s_, z + 0.22 * c
    box(L, bx, bz, 1.8, 0.05, gy + 0.5, gy + 0.85, inf, rot)
    for e in (-0.8, 0.8):
        box(L, x + e * c, z + e * s_, 0.06, 0.45, gy, gy + 0.42, (bid, N_IRON, gy, gy + 0.9, gy, 0.4), rot)

CAR_COUNT = [0]
def in_view(p, R=260.0, cone=72.0):
    """Roughly inside what the window, wide and side cams can see (budget: skip what nobody sees)."""
    d = math.hypot(p[0], p[1])
    return d < 30 or (d < R and abs(math.degrees(math.atan2(p[0], -p[1]))) < cone)

def frustum_sides(L, p0, p1, y0, y1, inf):
    """Sloped sides between two CCW polygons with equal vertex counts (p0 at y0, p1 at y1), outward facing."""
    bid, ty, g, top, crown, s2 = inf
    n = len(p0)
    for i in range(n):
        a0, b0, a1, b1 = p0[i], p0[(i + 1) % n], p1[i], p1[(i + 1) % n]
        L.poly([(b0[0], y0, b0[1]), (a0[0], y0, a0[1]), (a1[0], y1, a1[1]), (b1[0], y1, b1[1])], [(0, 0), (1, 0), (1, 1), (0, 1)], (bid, float(ty), g), (top, crown, s2))

def parked_car(rng, L, x, z, gy, ang, bid):
    CAR_COUNT[0] += 1
    """Parked car: chamfered body, sloped shoulders, a glass cabin; paint (N_SHEET seed 8.x = colour) and glass (seed 9.x)."""
    ln = rng.uniform(4.2, 5.0); w = rng.uniform(1.75, 1.9); van = rng.random() > 0.8
    paint = (bid, N_SHEET, gy, gy + 1.5, gy, 8.0 + rng.random() * 0.999)
    glass = (bid, N_SHEET, gy, gy + 1.5, gy, 9.0 + rng.random() * 0.5)
    c, s_ = math.cos(ang), math.sin(ang)
    def poly(l, ww, ch, off=0.0):
        loc = [(-l / 2 + ch, -ww / 2), (l / 2 - ch, -ww / 2), (l / 2, -ww / 2 + ch), (l / 2, ww / 2 - ch), (l / 2 - ch, ww / 2), (-l / 2 + ch, ww / 2), (-l / 2, ww / 2 - ch), (-l / 2, -ww / 2 + ch)]
        return ccw([(x + (u + off) * c - v * s_, z + (u + off) * s_ + v * c) for u, v in loc])
    y0 = gy + 0.3
    wall(L, poly(ln - 0.5, w - 0.12, 0.2), gy, y0, (bid, N_IRON, gy, gy + 1, gy, 0.3))            # tyres / shadow band
    lower = poly(ln, w, 0.35)
    bh = 1.25 if van else 0.48
    wall(L, lower, y0, y0 + bh, paint)
    shoulder = poly(ln - 0.25, w - 0.12, 0.45)
    frustum_sides(L, lower, shoulder, y0 + bh, y0 + bh + 0.14, paint)
    yb = y0 + bh + 0.14
    # wheels: four dark tyres with a lighter rim, peeking below the body
    for (u, v) in ((-ln * 0.33, -w / 2 + 0.05), (ln * 0.33, -w / 2 + 0.05), (-ln * 0.33, w / 2 - 0.05), (ln * 0.33, w / 2 - 0.05)):
        wx, wz = x + u * c - v * s_, z + u * s_ + v * c
        gen_water_tower._band(L, wx, wz, 0.33, 0.33, gy, gy + 0.62, 5, (bid, N_IRON, gy, gy + 0.7, gy, 0.3))
    # tail lights (dim red, parked) and a chrome-ish bumper line via the lamp-glass type
    for v in (-w / 2 + 0.2, w / 2 - 0.35):
        tx, tz = x + (-ln / 2 - 0.01) * c - v * s_, z + (-ln / 2 - 0.01) * s_ + v * c
        ux, uz = x + (-ln / 2 - 0.01) * c - (v + 0.15) * s_, z + (-ln / 2 - 0.01) * s_ + (v + 0.15) * c
        L.poly([(ux, y0 + bh - 0.22, uz), (tx, y0 + bh - 0.22, tz), (tx, y0 + bh - 0.08, tz), (ux, y0 + bh - 0.08, uz)], [(0, 0), (1, 0), (1, 1), (0, 1)], (bid, float(N_LAMP), y0), (y0 + 1, y0, 0.08 + 0.2 * (rng.random() < 0.08)))
        L.poly([(tx, y0 + bh - 0.22, tz), (ux, y0 + bh - 0.22, uz), (ux, y0 + bh - 0.08, uz), (tx, y0 + bh - 0.08, tz)], [(0, 0), (1, 0), (1, 1), (0, 1)], (bid, float(N_LAMP), y0), (y0 + 1, y0, 0.08))
    if van:
        cap(L, shoulder, yb, paint); return
    cap(L, shoulder, yb, paint)
    cl = ln * rng.uniform(0.44, 0.52); off = rng.uniform(-0.35, -0.1)
    cab0 = poly(cl, w - 0.2, 0.15, off); cab1 = poly(cl - 0.9, w - 0.45, 0.12, off - 0.1)
    frustum_sides(L, cab0, cab1, yb, yb + 0.5, glass)
    cap(L, cab1, yb + 0.5, paint)

# ---------------------------------------------------------------- main
def build(rng, data, sy=None, water_floor=None):
    import skyline_lib
    L, lines = skyline_lib.near, skyline_lib.lines
    geo = data.geo
    sy = geo["street_y"] if sy is None else sy
    wy = min(geo["river_y"], -20.0) - 1.5 if water_floor is None else water_floor
    base_y = sy - 0.15
    BX0, BX1, BZ0, BZ1 = -data.R - 120, data.R + 120, -data.R - 160, 260.0
    bid = nid()
    # ---- land: the Brooklyn coastline chain (land on the left), closed behind the camera, clipped to the box
    chains = [list(c) for c in data.coast]
    joined = True
    while joined and len(chains) > 1:
        joined = False
        for i in range(len(chains)):
            for j in range(len(chains)):
                if i != j and math.dist(chains[i][-1], chains[j][0]) < 1.0:
                    chains[i] = chains[i] + chains[j][1:]; chains.pop(j); joined = True; break
            if joined: break
    coast = min(chains, key=lambda c: min(math.hypot(*p) for p in c)) if chains else None
    land = None
    if coast:
        land = coast + [(coast[-1][0], 4000.0), (coast[0][0], 4000.0)]
        land = clip_poly(land, BX0, BX1, BZ0, BZ1)
        land = dedupe(land, 0.5)
        cap(L, land, base_y, (bid, N_ASPHALT, base_y, base_y, base_y, 0.5))
        # bulkhead + riprap along the coast within the box (outward = toward the water)
        cpts = [p for p in resample(coast, 6.0) if BX0 < p[0] < BX1 and BZ0 < p[1] < BZ1]
        if len(cpts) > 2:
            u = 0.0
            for i in range(len(cpts) - 1):
                a, b = cpts[i], cpts[i + 1]
                el = math.dist(a, b)
                if el < 1e-3: continue
                dx, dz = (b[0] - a[0]) / el, (b[1] - a[1]) / el
                nx, nz = dz, -dx
                m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                if inside((m[0] + nx * 3, m[1] + nz * 3), land): nx, nz = -nx, -nz      # (nx, nz) points to the water
                # order the edge so the vertical face's normal (-(b-a).z, (b-a).x) points to the water
                if -(b[1] - a[1]) * nx + (b[0] - a[0]) * nz < 0: a, b = b, a
                # vertical face: CW order seen from the water
                top = base_y + 0.1
                L.poly([(a[0], wy, a[1]), (b[0], wy, b[1]), (b[0], top, b[1]), (a[0], top, a[1])],
                       [(u, wy - base_y), (u + el, wy - base_y), (u + el, 0.1), (u, 0.1)], (bid, float(N_BULKHEAD), base_y), (top, base_y, 0.3))
                # riprap apron sloping into the water, 4 m out
                ro = 4.0
                A1 = (a[0] + nx * ro, geo["river_y"] - 0.8, a[1] + nz * ro); B1 = (b[0] + nx * ro, geo["river_y"] - 0.8, b[1] + nz * ro)
                q = [(a[0], base_y - 1.0, a[1]), (b[0], base_y - 1.0, b[1]), B1, A1]
                up = ((b[0] - a[0]) * (A1[2] - a[1]) - (b[1] - a[1]) * (A1[0] - a[0])) < 0     # CW in (x,z) = up-facing
                L.poly(q if up else q[::-1], [(u, 0), (u + el, 0), (u + el, ro), (u, ro)] if up else [(u, ro), (u + el, ro), (u + el, 0), (u, 0)],
                       (bid, float(N_STONE), base_y), (base_y, base_y, 1.5))   # seed > 1: riprap boulders
                # granite coping along the edge
                cap(L, [a, b, (b[0] - nx * 0.6, b[1] - nz * 0.6), (a[0] - nx * 0.6, a[1] - nz * 0.6)], top, (bid, N_STONE, base_y, top, base_y, 0.2))
                u += el
            # waterfront railing (lines) along the edge
            rail = [(p[0], base_y + 1.1, p[1]) for p in cpts]
            for k in range(0, len(cpts) - 1, 1):
                lines.strip([rail[k], rail[k + 1]], (0.04, 0.0, 0.0))
                lines.strip([(cpts[k][0], base_y + 0.1, cpts[k][1]), rail[k]], (0.035, 0.0, 0.0))
    # the Manhattan Bridge's Brooklyn tower stands on land at Main Street Park (the OSM coastline wraps around its pier):
    # a paved pad with a granite bulkhead, aligned to the bridge axis, from geo.json's tower positions
    pads = []
    try:
        gj = json.load(open(os.path.join(ROOT, "tools/skyline/geo.json")))
        lw = gj.get("landmark_world_xz", {})
        t0, t1 = lw.get("manhattan_bridge_brooklyn_tower"), lw.get("manhattan_bridge_manhattan_tower")
        if t0 and t1:
            ax = math.atan2(t1[1] - t0[1], t1[0] - t0[0])
            pad = ccw(rect_pts(t0[0] - math.cos(ax) * 10, t0[1] - math.sin(ax) * 10, 70.0, 46.0, ax))
            cap(L, pad, base_y + 0.08, (bid, N_PAVING, base_y, base_y + 0.08, base_y, 0.4))
            wall(L, pad, wy, base_y + 0.08, (bid, N_BULKHEAD, base_y, base_y + 0.08, base_y, 0.3))
            pads.append(pad)
    except (OSError, ValueError):
        pass
    def on_land(p):
        return land is None or inside(p, land) or any(inside(p, q) for q in pads)
    parks = [a for a in data.areas if a["kind"] in ("park", "playground", "pitch")]
    lawns = [a for a in data.areas if a["kind"] == "grass"]
    piers = [a for a in data.areas if a["kind"] == "pier"]
    def in_park(p):
        return any(inside(p, a["poly"]) for a in parks)
    car = [r for r in data.roads if r["hw"] in CAR]
    def in_car(p, skip=None, pad=0.0):
        for r in car:
            if r is skip: continue
            for i in range(len(r["pts"]) - 1):
                if seg_dist(p, r["pts"][i], r["pts"][i + 1]) < r["w"] / 2 + pad: return True
        return False
    # ---- carriageways: setts drawn over the asphalt base; asphalt roads get a subtle patched overlay strip
    for r in car:
        sett = r["surface"] in ("sett", "cobblestone", "unhewn_cobblestone", "paving_stones")
        ty = N_COBBLE if sett else N_ASPHALT
        strip(L, r["pts"], r["w"], base_y + (0.05 if sett else 0.03), (bid, ty, base_y, base_y, base_y, rng.random()))
    # rails embedded in the setts (Jay Street Connecting Railroad)
    for rl in data.rails:
        for off in (-0.72, 0.72):
            pts = rl
            q = []
            for i in range(len(pts)):
                a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]
                dl = math.dist(a, b) or 1.0
                q.append((pts[i][0] - (b[1] - a[1]) / dl * off, pts[i][1] + (b[0] - a[0]) / dl * off))
            strip(L, q, 0.07, base_y + 0.06, (bid, N_IRON, base_y, base_y, base_y, 2.5))   # seed > 2: polished rail head
    # ---- sidewalks: 3.6 m strips both sides of car roads, raised 15 cm, trimmed at crossings and park edges
    sw_w = 3.6
    for r in car:
        if r["hw"] == "service": continue
        pts = resample(r["pts"], 6.0)
        for side in (1, -1):
            for i in range(len(pts) - 1):
                a, b = pts[i], pts[i + 1]
                el = math.dist(a, b)
                if el < 0.2: continue
                dx, dz = (b[0] - a[0]) / el, (b[1] - a[1]) / el
                nx, nz = -dz * side, dx * side
                off0 = r["w"] / 2
                mid = ((a[0] + b[0]) / 2 + nx * (off0 + sw_w / 2), (a[1] + b[1]) / 2 + nz * (off0 + sw_w / 2))
                if in_car(mid, skip=r, pad=0.5) or not on_land(mid) or in_park(mid): continue
                A0 = (a[0] + nx * off0, a[1] + nz * off0); B0 = (b[0] + nx * off0, b[1] + nz * off0)
                A1 = (a[0] + nx * (off0 + sw_w), a[1] + nz * (off0 + sw_w)); B1 = (b[0] + nx * (off0 + sw_w), b[1] + nz * (off0 + sw_w))
                poly = [A0, B0, B1, A1]
                inf = (bid, N_SIDEWALK, base_y, sy, sy, 0.3)
                cap(L, poly, sy, inf)
                # kerb face toward the road (granite), from the road surface up to the sidewalk
                kp = [A0, B0] if side < 0 else [B0, A0]
                ka, kb = kp
                L.poly([(ka[0], base_y, ka[1]), (kb[0], base_y, kb[1]), (kb[0], sy, kb[1]), (ka[0], sy, ka[1])],
                       [(0, 0), (el, 0), (el, 0.15), (0, 0.15)], (bid, float(N_STONE), base_y), (sy, base_y, 0.1))
                # granite kerb top: 18 cm band along the road edge
                kt = [A0, B0, (B0[0] + nx * 0.18, B0[1] + nz * 0.18), (A0[0] + nx * 0.18, A0[1] + nz * 0.18)]
                cap(L, kt, sy + 0.005, (bid, N_STONE, base_y, sy, sy, 0.1))
    # ---- parks, lawns, piers
    for a in parks:
        poly = clip_poly(a["poly"], BX0, BX1, BZ0, BZ1)
        if len(poly) < 3: continue
        cap(L, poly, base_y + 0.08, (bid, N_PAVING, base_y, base_y + 0.08, base_y, 0.4 if a["kind"] == "park" else 0.8))
    for a in lawns:
        poly = clip_poly(a["poly"], BX0, BX1, BZ0, BZ1)
        if len(poly) < 3 or abs(area(poly)) < 4: continue
        gy = base_y + 0.22
        cap(L, poly, gy, (bid, N_LAWN, base_y, gy, base_y, rng.random()))
        wall(L, poly, base_y, gy, (bid, N_STONE, base_y, gy, base_y, 0.15))
    for a in piers:
        poly = clip_poly(a["poly"], BX0, BX1, BZ0, BZ1)
        if len(poly) < 3: continue
        py = base_y + 0.1
        cap(L, poly, py, (bid, N_DECK, py - 0.4, py, py, 0.75))
        wall(L, poly, py - 0.5, py, (bid, N_DECK, py - 0.5, py, py, 0.75))
        # piles under the deck edge
        for p in resample(poly + [poly[0]], 3.0):
            if not on_land(p): lines.strip([(p[0], wy, p[1]), (p[0], py - 0.5, p[1])], (0.3, 0.0, 0.0))
    # park paths (footways inside the park), slightly above the park paving, lighter
    for r in data.roads:
        if r["hw"] in ("footway", "path", "cycleway", "pedestrian") and not r["sidewalk"]:
            mid = r["pts"][len(r["pts"]) // 2]
            if in_park(mid):
                strip(L, r["pts"], max(r["w"], 2.4), base_y + 0.12, (bid, N_PAVING, base_y, base_y + 0.12, base_y, 0.15 if r["surface"] != "wood" else 0.95))
    # fences and walls
    for b in data.barriers:
        pts = resample(b["pts"], 2.4)
        if b["kind"] == "fence":
            for k in range(len(pts) - 1):
                lines.strip([(pts[k][0], base_y + 0.15, pts[k][1]), (pts[k][0], base_y + 1.2, pts[k][1])], (0.03, 0.0, 0.0))
                lines.strip([(pts[k][0], base_y + 1.15, pts[k][1]), (pts[k + 1][0], base_y + 1.15, pts[k + 1][1])], (0.025, 0.0, 0.0))
        else:
            for k in range(len(pts) - 1):
                a, b_ = pts[k], pts[k + 1]
                el = math.dist(a, b_)
                if el < 0.1: continue
                dx, dz = (b_[0] - a[0]) / el * 0.2, (b_[1] - a[1]) / el * 0.2
                poly = [(a[0] - dz, a[1] + dx), (b_[0] - dz, b_[1] + dx), (b_[0] + dz, b_[1] - dx), (a[0] + dz, a[1] - dx)]
                h = 0.9 if b["kind"] == "wall" else 0.6
                wall(L, poly, base_y, base_y + h, (bid, N_STONE, base_y, base_y + h, base_y, 0.6))
                cap(L, poly, base_y + h, (bid, N_STONE, base_y, base_y + h, base_y, 0.6))
    # ---- trees
    for t in data.trees:
        x, z = t["p"]
        if not on_land((x, z)) or math.hypot(x, z) < 12 or not in_view((x, z), 480.0, 80.0): continue
        if coast and min(seg_dist((x, z), coast[i], coast[i + 1]) for i in range(len(coast) - 1)) < 4.0: continue
        tree(rng, L, lines, x, z, base_y + 0.2, nid(), detail=1.0 if math.hypot(x, z) < 180 else 0.5)
    # ---- lamps: OSM nodes (park lanterns inside the park, Bishop's Crooks on streets) + infill along car roads
    placed = []
    def toward_road(p):
        best = None
        for r in car:
            for i in range(len(r["pts"]) - 1):
                a, b = r["pts"][i], r["pts"][i + 1]
                d = seg_dist(p, a, b)
                if best is None or d < best[0]:
                    dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz or 1
                    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / L2))
                    q = (a[0] + dx * t, a[1] + dz * t)
                    best = (d, q)
        if not best or best[0] < 0.1: return (0.0, -1.0), 99
        d, q = best
        return ((q[0] - p[0]) / d, (q[1] - p[1]) / d), d
    for lp in data.lamps:
        x, z = lp["p"]
        if not on_land((x, z)) or math.hypot(x, z) < 6 or not in_view((x, z), 420.0, 80.0): continue
        dirv, d = toward_road((x, z))
        if in_park((x, z)) and d > 6:
            park_lantern(rng, L, lines, x, z, base_y + 0.08, bid)
        else:
            bishops_crook(rng, L, lines, x, z, sy, bid, dirv)
        placed.append((x, z))
    for r in car:
        if r["hw"] == "service": continue
        pts = resample(r["pts"], 1.0)
        acc = rng.uniform(0, 20); side = 1
        for i in range(len(pts) - 1):
            acc += math.dist(pts[i], pts[i + 1])
            if acc < 31: continue
            acc = 0; side = -side
            a, b = pts[i], pts[i + 1]
            el = math.dist(a, b) or 1
            nx, nz = -(b[1] - a[1]) / el * side, (b[0] - a[0]) / el * side
            p = (a[0] + nx * (r["w"] / 2 + 0.6), a[1] + nz * (r["w"] / 2 + 0.6))
            if not in_view(p, 380.0, 80.0) or math.hypot(*p) < 8 or not on_land(p) or in_park(p) or in_car(p, pad=0.3): continue
            if any(math.dist(p, q) < 14 for q in placed): continue
            if any(inside(p, bb["poly"]) for bb in data.buildings): continue
            bishops_crook(rng, L, lines, p[0], p[1], sy, bid, (-nx, -nz), col=K3000 if rng.random() < 0.85 else K2000)
            placed.append(p)
    # ---- parked cars on both kerbs of the DUMBO streets (gaps at hydrants, driveways and corners)
    for r in car:
        if r["hw"] == "service" or r["w"] < 7.5: continue
        pts = resample(r["pts"], 0.5)
        for side in (1, -1):
            acc = rng.uniform(0, 6)
            for i in range(len(pts) - 1):
                acc += math.dist(pts[i], pts[i + 1])
                if acc < 5.6: continue
                acc = 0.0
                if rng.random() < 0.22: acc = -rng.uniform(2, 9); continue
                a, b = pts[i], pts[i + 1]
                el = math.dist(a, b) or 1
                nx, nz = -(b[1] - a[1]) / el * side, (b[0] - a[0]) / el * side
                p = (a[0] + nx * (r["w"] / 2 - 1.15), a[1] + nz * (r["w"] / 2 - 1.15))
                if not in_view(p, 230.0) or math.hypot(*p) < 6 or not on_land(p) or in_park(p) or in_car(p, skip=r, pad=4.0): continue
                parked_car(rng, L, p[0], p[1], base_y + 0.03, math.atan2(b[1] - a[1], b[0] - a[0]), bid)
    # ---- benches in the park near the camera
    for bn in data.benches:
        x, z = bn["p"]
        if False and math.hypot(x, z) < 220 and on_land((x, z)):
            bench(rng, L, x, z, base_y + 0.1, rng.uniform(0, 6.28), bid)
    print('NEAR cars', CAR_COUNT[0], 'lamps placed', len(placed))
    return {"land": land, "parks": parks, "in_park": in_park}
