"""Rooftop clutter for DUMBO loft and warehouse roofs (owner: skyline near-field unit).

    blender -b -P tools/blender/gen_rooftop_clutter.py -- --out assets/build/rooftop.glb

build(rng, L, lines, roof, roof_y, ground, bid, ...) scatters, without overlaps, inside the roof polygon `roof`
(already inset from the parapet): stair bulkheads with recessed lit doors and caged lamps, packaged HVAC units with
fan grilles and ducts, mushroom and gooseneck vents, wired-glass skylights (some lit from below), satellite dishes,
chimneys, timber roof decks with planters, railings, and string lights hung in catenaries from visible posts.
Optionally a water tank (gen_water_tower). Types: 50 brick, 51 tar, 52 sheet metal, 54 iron, 55 stone, 56 lit glass,
64 deck, 65 foliage, 68 lamp, 69 door.
"""
import math, os, sys, random
sys.path.insert(0, os.path.dirname(__file__))
from gen_dumbo_common import *
import gen_water_tower

def _free(p, r, taken, poly, edge):
    if not inside(p, poly): return False
    for i in range(len(poly)):
        if seg_dist(p, poly[i - 1], poly[i]) < r + edge: return False
    for (q, rq) in taken:
        if math.dist(p, q) < r + rq + 0.6: return False
    return True

def _place(rng, poly, r, taken, edge=0.6, tries=40):
    xs = [p[0] for p in poly]; zs = [p[1] for p in poly]
    for _ in range(tries):
        p = (rng.uniform(min(xs), max(xs)), rng.uniform(min(zs), max(zs)))
        if _free(p, r, taken, poly, edge):
            taken.append((p, r)); return p
    return None

def _edge_dir(poly):
    """Angle of the longest edge, so clutter aligns with the building."""
    best = max(range(len(poly)), key=lambda i: math.dist(poly[i - 1], poly[i]))
    a, b = poly[best - 1], poly[best]
    return math.atan2(b[1] - a[1], b[0] - a[0])

def bulkhead(rng, L, lines, cx, cz, y, rot, bid, ground, lit=True, w=None, d=None, h=None, facing=None):
    """Brick stair bulkhead with a stone coping, a recessed steel door with a wired-glass lite, and a caged lamp."""
    w = w or rng.uniform(2.6, 3.4); d = d or rng.uniform(3.6, 4.6); h = h or rng.uniform(2.7, 3.2)
    s2 = rng.random()
    brick = (bid, N_BRICK, y, y + h, y + h, (WS_SHED + s2) / 8)
    pts = box(L, cx, cz, w, d, y, y + h, brick, rot, top=False)
    cap(L, offset(pts, 0.08), y + h + 0.14, (bid, N_TAR, y, y + h, y, s2))
    wall(L, offset(pts, 0.08), y + h - 0.02, y + h + 0.14, (bid, N_STONE, y, y + h + 0.14, y, s2))
    # the door on the short side that faces the camera most (toward +z), recessed 0.12 m in a steel frame
    c, s_ = math.cos(rot), math.sin(rot)
    # local +z side centre -> world; pick the side facing the camera (origin)
    sides = [((0, d / 2), (0, 1)), ((0, -d / 2), (0, -1)), ((w / 2, 0), (1, 0)), ((-w / 2, 0), (-1, 0))]
    def wpt(x, z): return (cx + x * c - z * s_, cz + x * s_ + z * c)
    def score(sd):
        (ox, oz), (nx, nz) = sd
        p = wpt(ox, oz); n = (nx * c - nz * s_, nx * s_ + nz * c)
        return -(p[0] * n[0] + p[1] * n[1]) / (math.hypot(*p) + 1e-6) if facing is None else (n[0] * facing[0] + n[1] * facing[1])
    (ox, oz), (nx, nz) = max(sides[:2], key=score)
    n = (nx * c - nz * s_, nx * s_ + nz * c); t = (-n[1], n[0])
    p0 = wpt(ox, oz)
    dw, dh, rec = 0.95, 2.15, 0.12
    def at(u, depth): return (p0[0] + t[0] * u + n[0] * depth, p0[1] + t[1] * u + n[1] * depth)
    # door panel (recessed), uv in door metres; s2 = lit-lite brightness (0 = dark)
    a, b = at(-dw / 2, -rec), at(dw / 2, -rec)
    bright = (rng.uniform(0.5, 1.0) if lit else 0.0)
    L.poly([(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + dh, b[1]), (a[0], y + dh, a[1])], [(0, 0), (dw, 0), (dw, dh), (0, dh)],
           (bid, float(N_DOOR), y), (y + dh, y, bright))
    # reveals (jambs + head) in steel, and a projecting frame
    for (u0, u1) in ((-dw / 2 - 0.08, -dw / 2), (dw / 2, dw / 2 + 0.08)):
        q0, q1, q2, q3 = at(u0, 0.04), at(u1, 0.04), at(u1, -rec), at(u0, -rec)
        box_pts = [q0, q1, q2, q3]
        wall(L, box_pts, y, y + dh + 0.08, (bid, N_IRON, y, y + dh, y, 0.3))
    hb = [at(-dw / 2 - 0.08, 0.04), at(dw / 2 + 0.08, 0.04), at(dw / 2 + 0.08, -rec), at(-dw / 2 - 0.08, -rec)]
    wall(L, hb, y + dh, y + dh + 0.08, (bid, N_IRON, y, y + dh, y, 0.3)); cap(L, hb, y + dh, (bid, N_IRON, y, y + dh, y, 0.3), down=True)
    cap(L, hb, y + dh + 0.08, (bid, N_IRON, y, y + dh, y, 0.3))
    # threshold step
    st = [at(-dw / 2 - 0.15, 0.35), at(dw / 2 + 0.15, 0.35), at(dw / 2 + 0.15, 0.0), at(-dw / 2 - 0.15, 0.0)]
    box_inf = (bid, N_STONE, y, y + 0.15, y, 0.5)
    wall(L, st, y, y + 0.15, box_inf); cap(L, st, y + 0.15, box_inf)
    # caged bulkhead light above the door: a small glass dome on a back plate (N_LAMP) + the light
    lp = at(0.0, 0.14)
    ly = y + dh + 0.32
    box(L, lp[0] - n[0] * 0.07, lp[1] - n[1] * 0.07, 0.16, 0.16, ly - 0.12, ly + 0.12, (bid, N_IRON, y, y + h, y, 0.3), rot=math.atan2(n[1], n[0]))
    box(L, lp[0], lp[1], 0.13, 0.13, ly - 0.09, ly + 0.07, (bid, N_LAMP, ly - 0.09, ly + 0.07, ly, 1.0), rot=math.atan2(n[1], n[0]))
    for k in range(3):   # cage wires
        lines.strip([(lp[0] + t[0] * (k - 1) * 0.06 + n[0] * 0.08, ly - 0.1, lp[1] + t[1] * (k - 1) * 0.06 + n[1] * 0.08),
                     (lp[0] + t[0] * (k - 1) * 0.06 + n[0] * 0.08, ly + 0.08, lp[1] + t[1] * (k - 1) * 0.06 + n[1] * 0.08)], (0.008, 0.0, 0.0))
    if lit or rng.random() < 0.7:
        col = K2700 if rng.random() < 0.7 else K4000
        lamp((lp[0], ly, lp[1]), col, 5.0, 0.12, shade=7.0, rng_range=9.0, kind=1)
    return pts

def hvac(rng, L, lines, cx, cz, y, rot, bid):
    w, d, h = rng.uniform(1.4, 2.6), rng.uniform(1.1, 1.8), rng.uniform(1.0, 1.5)
    s2 = rng.random()
    curb = (bid, N_SHEET, y, y + 0.25, y, s2)
    box(L, cx, cz, w + 0.2, d + 0.2, y, y + 0.25, curb, rot)
    unit = (bid, N_SHEET, y + 0.25, y + 0.25 + h, y + 0.25, s2 + 3.0)   # seed > 3: louvred cabinet
    box(L, cx, cz, w, d, y + 0.25, y + 0.25 + h, unit, rot, top=False)
    cap(L, rect_pts(cx, cz, w, d, rot), y + 0.25 + h, (bid, N_SHEET, y, y + h, y, s2 + 5.0))   # seed > 5: fan grilles on top
    # a duct running to the roof edge or a neighbour, on short legs
    if rng.random() < 0.6:
        a = rot + (math.pi / 2 if rng.random() < 0.5 else 0)
        Ld = rng.uniform(2.5, 6.0)
        p0 = (cx + math.cos(a) * w * 0.5, cz + math.sin(a) * w * 0.5)
        p1 = (p0[0] + math.cos(a) * Ld, p0[1] + math.sin(a) * Ld)
        from skyline_lib import beam
        yy = y + 0.25 + h * 0.5
        beam(L, (p0[0], yy, p0[1]), (p1[0], yy, p1[1]), 0.45, 0.4, (bid, N_SHEET, y, yy + 0.2, y, s2))
        for tt in (0.3, 0.8):
            q = (p0[0] + (p1[0] - p0[0]) * tt, p0[1] + (p1[1] - p0[1]) * tt)
            lines.strip([(q[0], y, q[1]), (q[0], yy - 0.2, q[1])], (0.04, 0.0, 0.0))
    return (cx, cz)

def vent(rng, L, lines, cx, cz, y, bid):
    from skyline_lib import cylinder
    k = rng.random()
    s2 = rng.random()
    if k < 0.5:     # mushroom vent
        h = rng.uniform(0.6, 1.1); r = rng.uniform(0.15, 0.3)
        gen_water_tower._band(L, cx, cz, r, r, y, y + h, 10, (bid, N_SHEET, y, y + h, y, s2))
        gen_water_tower._band(L, cx, cz, r * 1.9, r * 2.0, y + h, y + h + 0.08, 10, (bid, N_SHEET, y, y + h, y, s2))
        gen_water_tower._band(L, cx, cz, r * 2.0, 0.05, y + h + 0.08, y + h + 0.3, 10, (bid, N_SHEET, y, y + h, y, s2))
        gen_water_tower._disc(L, cx, cz, r * 1.9, y + h, 10, (bid, N_SHEET, y, y + h, y, s2), down=True)
    elif k < 0.8:   # gooseneck / plumbing vent stack
        h = rng.uniform(0.9, 1.6); a = rng.uniform(0, 6.28)
        lines.strip([(cx, y, cz), (cx, y + h, cz), (cx + math.cos(a) * 0.25, y + h + 0.15, cz + math.sin(a) * 0.25), (cx + math.cos(a) * 0.45, y + h - 0.1, cz + math.sin(a) * 0.45)], (0.1, 0.0, 0.0))
    else:           # turbine ventilator
        h = rng.uniform(0.5, 0.8)
        gen_water_tower._band(L, cx, cz, 0.18, 0.18, y, y + h, 8, (bid, N_SHEET, y, y + h, y, s2))
        gen_water_tower._band(L, cx, cz, 0.32, 0.36, y + h, y + h + 0.35, 12, (bid, N_SHEET, y, y + h, y, s2 + 3.0))
        gen_water_tower._band(L, cx, cz, 0.36, 0.08, y + h + 0.35, y + h + 0.5, 12, (bid, N_SHEET, y, y + h, y, s2))

def skylight(rng, L, lines, cx, cz, y, rot, bid):
    """Hipped wired-glass skylight on a curb; some lit from the loft below (s2 = brightness on N_LIT)."""
    w, d = rng.uniform(1.4, 3.2), rng.uniform(1.2, 2.2)
    curb = (bid, N_SHEET, y, y + 0.45, y, rng.random())
    pts = box(L, cx, cz, w, d, y, y + 0.45, curb, rot, top=False)
    bright = rng.uniform(0.35, 1.0) if rng.random() < 0.5 else rng.uniform(0.0, 0.05)
    lit = (bid, N_LIT, y, y + 1.0, y, bright)
    c, s_ = math.cos(rot), math.sin(rot)
    def W(x, z, yy): return (cx + x * c - z * s_, yy, cz + x * s_ + z * c)
    rh = min(w, d) * 0.3
    a0, a1, a2, a3 = W(-w / 2, -d / 2, y + 0.45), W(w / 2, -d / 2, y + 0.45), W(w / 2, d / 2, y + 0.45), W(-w / 2, d / 2, y + 0.45)
    r0, r1 = W(-w / 2 + d / 2 * 0.6, 0, y + 0.45 + rh), W(w / 2 - d / 2 * 0.6, 0, y + 0.45 + rh)
    for tri in ((a0, r0, r1, a1), (a2, r1, r0, a3)):
        L.poly(list(tri), [(t[0], t[2]) for t in tri], (bid, float(N_LIT), y), (y + 1, y, bright))
    for tri in ((a1, r1, a2), (a3, r0, a0)):
        L.poly(list(tri), [(t[0], t[2]) for t in tri], (bid, float(N_LIT), y), (y + 1, y, bright))
    # glazing bars (lines)
    nb = int(w / 0.6)
    for k in range(1, nb):
        f = k / nb
        x = -w / 2 + w * f
        xr = max(min(x, w / 2 - d / 2 * 0.6), -w / 2 + d / 2 * 0.6)
        lines.strip([W(x, -d / 2, y + 0.46), W(xr, 0, y + 0.46 + rh), W(x, d / 2, y + 0.46)], (0.025, 0.0, 0.0))
    if bright > 0.3:
        lamp((cx, y + 1.2, cz), K2700, 0.0, 0.0, shade=6.0 * bright, rng_range=6.0, kind=2, sprite=False)

def dish(rng, L, lines, cx, cz, y, bid):
    h = rng.uniform(0.7, 1.2); r = rng.uniform(0.3, 0.45)
    a = math.radians(180 + rng.uniform(-30, 30))       # satellites sit in the southern sky: dishes face roughly south
    lines.strip([(cx, y, cz), (cx, y + h, cz)], (0.06, 0.0, 0.0))
    # dish: a shallow cone tilted toward the south-west, as a disc + rim band
    tx, tz = math.cos(a), math.sin(a)
    pts = []
    for i in range(12):
        t = 2 * math.pi * i / 12
        # circle in a plane tilted 50 deg up from horizontal, facing (tx, tz)
        u, v = math.cos(t) * r, math.sin(t) * r
        px = cx + (-tz) * u + tx * v * 0.64; pz = cz + tx * u + tz * v * 0.64; py = y + h + 0.25 + v * 0.77
        pts.append((px, py, pz))
    c = (cx + tx * 0.08, y + h + 0.25, cz + tz * 0.08)
    for i in range(12):
        L.poly([c, pts[i], pts[(i + 1) % 12]], [(0, 0), (1, 0), (1, 1)], (bid, float(N_SHEET), y), (y + h, y, 0.85))
        L.poly([c, pts[(i + 1) % 12], pts[i]], [(0, 0), (1, 0), (1, 1)], (bid, float(N_SHEET), y), (y + h, y, 0.85))
    lines.strip([c, (c[0] + tx * 0.55, c[1] + 0.25, c[2] + tz * 0.55)], (0.02, 0.0, 0.0))

def chimney(rng, L, cx, cz, y, bid):
    w = rng.uniform(0.6, 1.0); h = rng.uniform(1.2, 2.6)
    s2 = rng.random()
    box(L, cx, cz, w, w, y, y + h, (bid, N_BRICK, y, y + h, y + h, (WS_SHED + s2) / 8), top=False)
    box(L, cx, cz, w + 0.1, w + 0.1, y + h, y + h + 0.1, (bid, N_STONE, y, y + h, y, s2))
    gen_water_tower._band(L, cx, cz, w * 0.22, w * 0.22, y + h + 0.1, y + h + 0.55, 8, (bid, N_SHEET, y, y + h, y, s2))

def string_lights(rng, lines, posts, sag=0.45, spacing=0.55, col=K2200, inten=1.6):
    """Bulbs on a catenary between consecutive post tops (post = (x, y_top, z))."""
    for i in range(len(posts) - 1):
        a, b = posts[i], posts[i + 1]
        n = max(3, int(math.dist(a, b) / spacing))
        pts = []
        for k in range(n + 1):
            t = k / n
            # catenary-ish: cosh profile normalised to `sag` at mid-span
            cz_ = (math.cosh((t - 0.5) * 2.2) - math.cosh(1.1)) / (1 - math.cosh(1.1))
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * cz_, a[2] + (b[2] - a[2]) * t)
            pts.append(p)
            if 0 < k < n:
                c = (col[0], col[1] * rng.uniform(0.93, 1.06), col[2] * rng.uniform(0.9, 1.1))
                lamp((p[0], p[1] - 0.07, p[2]), c, inten * rng.uniform(0.8, 1.15), 0.05, shade=0.0, sprite=True, mode=3 if rng.random() < 0.05 else 0)
        lines.strip(pts, (0.01, 0.0, 0.0))
        # one aggregate shading light per span (warm glow on the deck below)
        m = pts[len(pts) // 2]
        lamp((m[0], m[1] - 0.2, m[2]), col, 0.0, 0.0, shade=1.2 * math.dist(a, b), rng_range=8.0, kind=3, sprite=False)

def deck(rng, L, lines, poly, y, bid, lights=True):
    """Timber roof deck on pedestals, planters with shrubs, railing, string lights on posts."""
    s2 = rng.random()
    dy = 0.3
    pts = poly
    wall(L, pts, y, y + dy, (bid, N_DECK, y, y + dy, y, s2))
    cap(L, pts, y + dy, (bid, N_DECK, y, y + dy, y, s2))
    yd = y + dy
    # planters along one or two edges
    n = len(pts)
    for i in range(n):
        a, b = pts[i - 1], pts[i]
        el = math.dist(a, b)
        if el < 2.5 or rng.random() < 0.4: continue
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        nx, nz = math.sin(ang), -math.cos(ang)        # inward normal for CCW
        k = 0.0
        while k + 1.6 < el:
            t = (k + 0.8) / el
            px, pz = a[0] + (b[0] - a[0]) * t - nx * 0.45, a[1] + (b[1] - a[1]) * t - nz * 0.45
            px, pz = a[0] + (b[0] - a[0]) * t + nx * 0.45, a[1] + (b[1] - a[1]) * t + nz * 0.45
            box(L, px, pz, 1.2, 0.6, yd, yd + 0.55, (bid, N_DECK, yd, yd + 0.55, yd, s2 + 1.0), rot=ang, top=False)
            hh = rng.uniform(0.4, 1.3)
            box(L, px, pz, 1.1, 0.5, yd + 0.5, yd + 0.55 + hh, (bid, N_FOLIAGE, yd + 0.5, yd + 0.55 + hh, yd, rng.random()), rot=ang + rng.uniform(-0.2, 0.2))
            k += 1.6 + rng.uniform(0, 1.5)
    # posts at the corners + string lights between them (and one diagonal), tops 2.6-3 m above the deck
    if lights:
        posts = []
        for p in pts:
            ht = rng.uniform(2.6, 3.0)
            q = offset(pts, -0.25)[pts.index(p)]
            from skyline_lib import beam
            beam(L, (q[0], yd, q[1]), (q[0], yd + ht, q[1]), 0.09, 0.09, (bid, N_DECK, yd, yd + ht, yd, s2 + 1.0))
            posts.append((q[0], yd + ht, q[1]))
        string_lights(rng, lines, posts + [posts[0]], sag=rng.uniform(0.35, 0.6))
        if len(posts) >= 4 and rng.random() < 0.7:
            string_lights(rng, lines, [posts[0], posts[2]], sag=0.7)
    # furniture: a table and a couple of chairs as low dark boxes, an umbrella folded
    cxp = sum(p[0] for p in pts) / n; czp = sum(p[1] for p in pts) / n
    box(L, cxp, czp, 0.9, 0.9, yd + 0.7, yd + 0.75, (bid, N_IRON, yd, yd + 0.75, yd, 0.3))
    lines.strip([(cxp, yd, czp), (cxp, yd + 0.72, czp)], (0.05, 0.0, 0.0))
    lines.strip([(cxp, yd + 0.75, czp), (cxp, yd + 2.4, czp)], (0.03, 0.0, 0.0))
    gen_water_tower._band(L, cxp, czp, 0.12, 0.02, yd + 1.2, yd + 2.3, 8, (bid, N_SHEET, yd, yd + 2.3, yd, 0.9))
    for k in range(3):
        a = rng.uniform(0, 6.28)
        box(L, cxp + math.cos(a) * 0.8, czp + math.sin(a) * 0.8, 0.45, 0.45, yd + 0.42, yd + 0.46, (bid, N_IRON, yd, yd + 0.46, yd, 0.3), rot=a)
    # railing: posts and two rails along the deck outline (lines)
    rail = offset(pts, -0.05)
    for i in range(len(rail)):
        a, b = rail[i - 1], rail[i]
        lines.strip([(a[0], yd + 1.07, a[1]), (b[0], yd + 1.07, b[1])], (0.04, 0.0, 0.0))
        lines.strip([(a[0], yd + 0.55, a[1]), (b[0], yd + 0.55, b[1])], (0.02, 0.0, 0.0))
        el = math.dist(a, b); m = max(1, int(el / 1.5))
        for k in range(m):
            t = k / m
            lines.strip([(a[0] + (b[0] - a[0]) * t, yd, a[1] + (b[1] - a[1]) * t), (a[0] + (b[0] - a[0]) * t, yd + 1.07, a[1] + (b[1] - a[1]) * t)], (0.035, 0.0, 0.0))

def build(rng=None, **kw):
    """No-op for the lead's composer: rooftop clutter is scattered per roof by gen_dumbo_blocks.build (via scatter())."""
    return []

def scatter(rng, L, lines, roof, roof_y, ground, bid, density=1.0, water_tank=None, deck_p=0.3, lit_door_p=0.55, residential=True):
    """Scatter clutter on one roof. roof = CCW polygon (inside the parapet). Returns list of placed (kind, x, z)."""
    A = abs(area(roof))
    if A < 12: return []
    taken = []; placed = []
    rot = _edge_dir(roof)
    # 1) water tank on old walk-ups and warehouses (placed first: it is big)
    if water_tank:
        gal = water_tank if isinstance(water_tank, (int, float)) and water_tank > 1 else rng.choice([5000, 8000, 10000, 10000, 15000, 20000])
        d, _ = gen_water_tower.dims(gal)
        p = _place(rng, roof, d * 0.75, taken, edge=0.8)
        if p:
            gen_water_tower.build(rng, L, lines, p[0], roof_y, p[1], gallons=gal, bid=bid, rot=rot)
            placed.append(("tank", p[0], p[1]))
    # 2) stair bulkhead (almost every roof over ~60 m2)
    if A > 60:
        p = _place(rng, roof, 2.6, taken, edge=1.2)
        if p:
            bulkhead(rng, L, lines, p[0], p[1], roof_y, rot, bid, ground, lit=rng.random() < lit_door_p)
            placed.append(("bulkhead", p[0], p[1]))
            if A > 900 and rng.random() < 0.6:   # elevator machine room next to it
                p2 = _place(rng, roof, 2.2, taken, edge=1.2)
                if p2:
                    box(L, p2[0], p2[1], 3.0, 3.0, roof_y, roof_y + 3.8, (bid, N_BRICK, roof_y, roof_y + 3.8, roof_y + 3.8, (WS_SHED + rng.random()) / 8), rot, top=False)
                    cap(L, rect_pts(p2[0], p2[1], 3.0, 3.0, rot), roof_y + 3.8, (bid, N_TAR, roof_y, roof_y + 3.8, roof_y, 0.5))
    # 3) a roof deck with string lights on residential roofs
    if residential and A > 80 and rng.random() < deck_p:
        w, d = min(rng.uniform(5, 9), math.sqrt(A) * 0.5), min(rng.uniform(4, 7), math.sqrt(A) * 0.45)
        p = _place(rng, roof, math.hypot(w, d) / 2, taken, edge=0.9)
        if p:
            deck(rng, L, lines, ccw(rect_pts(p[0], p[1], w, d, rot)), roof_y, bid)
            placed.append(("deck", p[0], p[1]))
    # 4) scatter: HVAC, vents, skylights, dishes, chimneys
    n = int(density * A / 55) + 1
    for _ in range(n):
        r = rng.random()
        if r < 0.28:
            p = _place(rng, roof, 1.4, taken)
            if p: hvac(rng, L, lines, p[0], p[1], roof_y, rot, bid); placed.append(("hvac", *p))
        elif r < 0.55:
            p = _place(rng, roof, 0.5, taken, edge=0.3)
            if p: vent(rng, L, lines, p[0], p[1], roof_y, bid); placed.append(("vent", *p))
        elif r < 0.72:
            p = _place(rng, roof, 1.6, taken)
            if p: skylight(rng, L, lines, p[0], p[1], roof_y, rot, bid); placed.append(("skylight", *p))
        elif r < 0.82:
            p = _place(rng, roof, 0.6, taken)
            if p: dish(rng, L, lines, p[0], p[1], roof_y, bid); placed.append(("dish", *p))
        elif r < 0.92:
            p = _place(rng, roof, 0.7, taken, edge=0.2)
            if p: chimney(rng, L, p[0], p[1], roof_y, bid); placed.append(("chimney", *p))
        else:   # antenna mast
            p = _place(rng, roof, 0.3, taken)
            if p:
                h = rng.uniform(2.0, 4.0)
                lines.strip([(p[0], roof_y, p[1]), (p[0], roof_y + h, p[1])], (0.04, 0.0, 0.0))
                lines.strip([(p[0] - 0.5, roof_y + h * 0.8, p[1]), (p[0] + 0.5, roof_y + h * 0.8, p[1])], (0.015, 0.0, 0.0))
    return placed

if __name__ == "__main__":
    import skyline_lib
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = argv[argv.index("--out") + 1] if "--out" in argv else "assets/build/rooftop.glb"
    ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    rng = random.Random(11)
    # demo: three roofs below and in front of the window
    for i, (x0, x1, z0, z1, y) in enumerate(((-30, -8, -20, -42, -8.0), (-6, 14, -24, -46, -9.5), (16, 40, -18, -40, -7.0))):
        poly = ccw([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
        bid = float(i + 1)
        wall(skyline_lib.near, poly, y - 14, y + 1.0, (bid, N_BRICK, y - 14, y + 1.0, y + 1.0, (WS_SASH + 0.5) / 8))
        cap(skyline_lib.near, offset(poly, -0.35), y, (bid, N_TAR, y - 14, y, y, rng.random()))
        scatter(rng, skyline_lib.near, skyline_lib.lines, offset(poly, -0.5), y, y - 14, bid, water_tank=(i == 1), deck_p=1.0 if i == 0 else 0.0, lit_door_p=1.0)
    import gen_dumbo_blocks
    gen_dumbo_blocks.write_lamps()
    import gen_dumbo_blocks
    gen_dumbo_blocks.export(os.path.join(ROOT, out))
