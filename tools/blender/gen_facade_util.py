"""Polygon and extrusion helpers for the facade generators (owner: skyline facades unit).

Pure Python (no bpy), so the generators can be unit-tested outside Blender. Polygons are lists of (x, z) in
three.js world metres. Everything writes into a skyline_lib.Tris layer through Tris.poly, honouring the
geometry contract: TEXCOORD_0 = (u along the wall perimeter in metres, v = height above the building's ground),
_INFO = (building id, type id, ground y), _INFO2 = (top y, crown or reference y, seed 0..1).
"""
import math

# ------------------------------------------------------------------ basic polygon maths
def area(poly):
    a = 0.0
    for i in range(len(poly)):
        x0, z0 = poly[i]; x1, z1 = poly[(i + 1) % len(poly)]
        a += x0 * z1 - x1 * z0
    return 0.5 * a

def centroid(poly):
    a = area(poly)
    if abs(a) < 1e-6:
        n = len(poly)
        return (sum(p[0] for p in poly) / n, sum(p[1] for p in poly) / n)
    cx = cz = 0.0
    for i in range(len(poly)):
        x0, z0 = poly[i]; x1, z1 = poly[(i + 1) % len(poly)]
        c = x0 * z1 - x1 * z0
        cx += (x0 + x1) * c; cz += (z0 + z1) * c
    return (cx / (6 * a), cz / (6 * a))

def perimeter(poly):
    return sum(math.hypot(poly[(i + 1) % len(poly)][0] - poly[i][0], poly[(i + 1) % len(poly)][1] - poly[i][1]) for i in range(len(poly)))

def ccw(poly):
    """Counter-clockwise in (x, z) maths orientation."""
    return poly if area(poly) > 0 else poly[::-1]

def dedupe(poly, eps=0.05):
    out = []
    for p in poly:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > eps:
            out.append(p)
    if len(out) > 1 and math.hypot(out[0][0] - out[-1][0], out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out

def _dp(pts, tol):
    if len(pts) < 3: return pts
    (x0, z0), (x1, z1) = pts[0], pts[-1]
    dx, dz = x1 - x0, z1 - z0
    L = math.hypot(dx, dz) or 1e-9
    best, bi = -1.0, 0
    for i in range(1, len(pts) - 1):
        d = abs((pts[i][0] - x0) * dz - (pts[i][1] - z0) * dx) / L
        if d > best: best, bi = d, i
    if best <= tol: return [pts[0], pts[-1]]
    return _dp(pts[:bi + 1], tol)[:-1] + _dp(pts[bi:], tol)

def simplify(poly, tol=0.6):
    """Douglas-Peucker on a closed ring, also dropping near-collinear vertices."""
    poly = dedupe(poly)
    if len(poly) <= 4: return poly
    # split the ring at its two most distant vertices
    i0 = 0
    i1 = max(range(len(poly)), key=lambda i: (poly[i][0] - poly[0][0]) ** 2 + (poly[i][1] - poly[0][1]) ** 2)
    a = _dp(poly[i0:i1 + 1], tol)
    b = _dp(poly[i1:] + [poly[0]], tol)
    out = dedupe(a[:-1] + b[:-1])
    return out if len(out) >= 3 and abs(area(out)) > 0.5 * abs(area(poly)) else poly

def obb(poly):
    """Minimum-area oriented bounding box: (cx, cz, angle, w, d) with w along angle."""
    best = None
    for i in range(len(poly)):
        x0, z0 = poly[i]; x1, z1 = poly[(i + 1) % len(poly)]
        ang = math.atan2(z1 - z0, x1 - x0)
        c, s = math.cos(ang), math.sin(ang)
        us = [p[0] * c + p[1] * s for p in poly]; vs = [-p[0] * s + p[1] * c for p in poly]
        w, d = max(us) - min(us), max(vs) - min(vs)
        if best is None or w * d < best[0]:
            uc, vc = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
            best = (w * d, uc * c - vc * s, uc * s + vc * c, ang, w, d)
    _, cx, cz, ang, w, d = best
    return cx, cz, ang, w, d

def rect_poly(cx, cz, ang, w, d):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    return [(cx + x * c - z * s, cz + x * s + z * c) for x, z in pts]

def chamfer_poly(cx, cz, ang, w, d, ch):
    c, s = math.cos(ang), math.sin(ang)
    w2, d2 = w / 2, d / 2
    ch = min(ch, w2 * 0.99, d2 * 0.99)
    pts = [(-w2 + ch, -d2), (w2 - ch, -d2), (w2, -d2 + ch), (w2, d2 - ch), (w2 - ch, d2), (-w2 + ch, d2), (-w2, d2 - ch), (-w2, -d2 + ch)]
    return [(cx + x * c - z * s, cz + x * s + z * c) for x, z in pts]

def scale_about(poly, s, c=None):
    cx, cz = c or centroid(poly)
    return [(cx + (x - cx) * s, cz + (z - cz) * s) for x, z in poly]

def _seg_intersect(a, b, c, d):
    def orient(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    o1, o2, o3, o4 = orient(a, b, c), orient(a, b, d), orient(c, d, a), orient(c, d, b)
    return (o1 * o2 < 0) and (o3 * o4 < 0)

def is_simple(poly):
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        for j in range(i + 2, n):
            if i == 0 and j == n - 1: continue
            if _seg_intersect(a, b, poly[j], poly[(j + 1) % n]): return False
    return True

def inset(poly, d):
    """Mitred inward offset by d metres (outward if d < 0). Falls back to scaling about the centroid when the
    mitred offset self-intersects or collapses (deep insets of very irregular lots)."""
    P = ccw(poly)
    n = len(P)
    out = []
    for i in range(n):
        p0, p1, p2 = P[i - 1], P[i], P[(i + 1) % n]
        e0 = (p1[0] - p0[0], p1[1] - p0[1]); e1 = (p2[0] - p1[0], p2[1] - p1[1])
        l0 = math.hypot(*e0) or 1e-9; l1 = math.hypot(*e1) or 1e-9
        n0 = (-e0[1] / l0, e0[0] / l0); n1 = (-e1[1] / l1, e1[0] / l1)   # inward normals for a CCW ring
        bx, bz = n0[0] + n1[0], n0[1] + n1[1]
        bl = math.hypot(bx, bz)
        if bl < 1e-6: bx, bz, bl = n1[0], n1[1], 1.0
        bx, bz = bx / bl, bz / bl
        cosh = bx * n1[0] + bz * n1[1]
        m = d / max(cosh, 0.35)
        out.append((p1[0] + bx * m, p1[1] + bz * m))
    a0 = area(P)
    ok = area(out) > 0 and is_simple(out) and (d < 0 or area(out) < a0)
    if ok: return out
    # fallback: scale to the area the offset would have had
    target = max(a0 - d * perimeter(P), a0 * 0.04)
    return scale_about(P, math.sqrt(target / a0))

def shrink_to_area(poly, frac):
    """Inset until the area is about frac of the original (binary search on the offset distance)."""
    a0 = abs(area(poly))
    lo, hi = 0.0, math.sqrt(a0) * 0.5
    best = poly
    for _ in range(18):
        mid = (lo + hi) / 2
        q = inset(poly, mid)
        if abs(area(q)) > frac * a0: lo, best = mid, q
        else: hi = mid
    return best

def tri_ear(poly):
    """Ear-clipping triangulation of a simple polygon; returns index triples into ccw(poly)."""
    P = ccw(poly)
    idx = list(range(len(P)))
    tris = []
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    def inside(p, a, b, c):
        return cross(a, b, p) >= 0 and cross(b, c, p) >= 0 and cross(c, a, p) >= 0
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        found = False
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = P[i0], P[i1], P[i2]
            if cross(a, b, c) <= 1e-9: continue
            if any(inside(P[j], a, b, c) for j in idx if j not in (i0, i1, i2)): continue
            tris.append((i0, i1, i2)); idx.pop(k); found = True
            break
        if not found:   # degenerate: fan the rest
            for k in range(1, len(idx) - 1): tris.append((idx[0], idx[k], idx[k + 1]))
            return P, tris
    if len(idx) == 3: tris.append(tuple(idx))
    return P, tris

# ------------------------------------------------------------------ emitters
def walls(L, poly, y0, y1, g, i1, i2, top=None, ytop=None, u0=0.0, inward=False):
    """Vertical (or tapered, with top) walls of a ring. Faces point outward (inward=True flips them, for parapets).
    Returns the u after the last wall, so stacked tiers can continue their perimeter coordinate."""
    P = ccw(poly)
    T = ccw(top) if top else P
    if top and len(T) != len(P): T = P
    Y = ytop if ytop else [y1] * len(P)
    if ytop and area(poly) < 0: Y = Y[::-1]
    # three.js world (x, z) with +Y up: a CCW (x, z) ring has its outward faces when emitted clockwise as seen
    # from above, i.e. walk the ring in reverse (matches skyline_lib.prism, which reverses positive-area rings).
    P, T, Y = P[::-1], T[::-1], Y[::-1]
    if inward: P, T, Y = P[::-1], T[::-1], Y[::-1]
    n = len(P)
    u = u0
    for i in range(n):
        j = (i + 1) % n
        a0, b0, a1, b1 = P[i], P[j], T[i], T[j]
        el = math.hypot(b0[0] - a0[0], b0[1] - a0[1])
        if el < 1e-3: continue
        q = [(a0[0], y0, a0[1]), (b0[0], y0, b0[1]), (b1[0], Y[j], b1[1]), (a1[0], Y[i], a1[1])]
        uv = [(u, y0 - g), (u + el, y0 - g), (u + el, Y[j] - g), (u, Y[i] - g)]
        if math.hypot(b1[0] - a1[0], b1[1] - a1[1]) < 1e-3:
            L.poly(q[:3], [uv[0], uv[1], ((uv[2][0] + uv[3][0]) / 2, uv[2][1])], i1, i2)
        else:
            L.poly(q, uv, i1, i2)
        u += el
    return u

def cap(L, poly, y, i1, i2, down=False):
    P, tris = tri_ear(poly)
    for a, b, c in tris:
        # +Y facing: (x, z) CCW ring seen from above (+Y) with z toward the viewer is clockwise, so reverse
        pts = [P[a], P[c], P[b]] if not down else [P[a], P[b], P[c]]
        L.poly([(p[0], y, p[1]) for p in pts], [(p[0], p[1]) for p in pts], i1, i2)

def block(L, poly, y0, y1, g, bid, ty, top_y, ref_y, seed, roof_ty, u0=0.0, top=None, roof=True):
    i2 = (top_y, ref_y, seed)
    u = walls(L, poly, y0, y1, g, (bid, float(ty), g), i2, top=top, u0=u0)
    if roof: cap(L, top or poly, y1, (bid, float(roof_ty), g), i2)
    return u

def parapet(L, poly, y, h, g, bid, ty, top_y, seed, out=0.0, inner=False):
    """Parapet or cornice band (out > 0 overhangs, for cornices). Only the outer face by default: the far city is
    seen from below, so inner faces and the top lip would never show."""
    i1, i2 = (bid, float(ty), g), (top_y, y, seed)
    outer = inset(poly, -out) if out else poly
    walls(L, outer, y, y + h, g, i1, i2)
    if out: cap(L, outer, y, i1, i2, down=True)     # soffit of a projecting cornice
    if inner: walls(L, inset(poly, 0.35), y, y + h, g, i1, i2, inward=True)

# ------------------------------------------------------------------ facade type ids (range 30-49, shared with src/world/skyline_facade.js)
F_WALKUP, F_LOFT, F_PREWAR, F_DECO, F_GOTHIC = 30, 31, 32, 33, 34      # masonry: brick walk-up, loft, prewar office, deco shaft, gothic terra cotta
F_SLAB, F_CURTAIN, F_SUPER, F_RESI, F_PROJECT = 35, 36, 37, 38, 39      # postwar ribbon slab, glass curtain wall, glass supertall, modern residential, postwar brick housing
F_CROWN, F_LANTERN, F_SPIRE, F_ROOF, F_MECH = 40, 41, 42, 43, 44         # floodlit masonry crown, lit glass lantern/crown, metal spire/mast, roof, rooftop mechanical
F_TANK, F_CORNICE, F_STONE, F_GROUND, F_METALCROWN = 45, 46, 47, 48, 49  # wooden water tank, cornice/parapet, postmodern stone-and-glass, ground, metal/copper crown
FACADE_TYPES = {
    "walkup": F_WALKUP, "loft": F_LOFT, "prewar_office": F_PREWAR, "setback": F_DECO, "gothic": F_GOTHIC,
    "slab": F_SLAB, "curtain": F_CURTAIN, "supertall": F_SUPER, "resi_tower": F_RESI, "project": F_PROJECT, "stone_tower": F_STONE,
}
# old skyline_lib ids 0..9 -> nearest facade class (the shader also maps them at runtime)
OLD_TO_NEW = {0: F_WALKUP, 1: F_SLAB, 2: F_CURTAIN, 3: F_DECO, 4: F_SUPER, 5: F_CROWN, 6: F_ROOF}

def glow_lights(L_unused, pts, y, col, inten, size=1.2):
    """Steady point lights (crown floodlight fixtures, LED rings); the shared light shader gives them rain halos."""
    import skyline_lib as SL
    for (x, z) in pts:
        SL.light((x, y, z), col, inten, size, mode=0)
