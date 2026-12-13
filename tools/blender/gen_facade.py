"""Facade generator: real footprints -> era-appropriate building masses (owner: skyline facades unit).

    blender -b -P tools/blender/gen_facade.py -- --out assets/build/facades.glb [--seed 11] [--max 0] [--no-ground] [--fetch]

As a module (skyline_build.py):  import gen_facade; gen_facade.build(rng, footprints=None, ground=False)
Writes triangles into skyline_lib.city (type ids 30-49, see gen_facade_util) and aviation lights into skyline_lib.lights.

Each record is classified (from its class/era fields, or from yearbuilt, height and footprint area) and handed to an
era module:  gen_facade_prewar (walk-ups, lofts, prewar offices), gen_facade_deco (1916-zoning setback towers and their
crowns), gen_facade_postwar (ribbon-window slabs, brick housing towers), gen_facade_modern (curtain walls, residential
towers, supertalls) and gen_facade_landmarks (hand-checked massing for named towers; no logos, no signage).
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_facade_util as U
from gen_facade_util import *
import gen_facade_sample as S

class Ctx:
    """Shared per-build state handed to the era modules."""
    def __init__(s, rng, L, base_y):
        import skyline_lib as SL
        s.rng = rng; s.L = L; s.SL = SL; s.base_y = base_y

    def bid(s): return s.SL.nid()

    def aviation(s, x, y, z, strobe=False):
        s.SL.aviation(x, y, z, strobe=strobe)

    def tier(s, poly, y0, y1, g, bid, ty, top_y, ref_y, seed, roof=True, top=None, roof_ty=F_ROOF):
        """One extruded tier. Walls start at the skirt base for tiers that touch the ground."""
        yb = min(y0, s.base_y) if abs(y0 - g) < 1e-3 else y0
        return block(s.L, poly, yb, y1, g, bid, ty, top_y, ref_y, seed, roof_ty, top=top, roof=roof)

    def inside(s, poly, x, z):
        c = False
        n = len(poly)
        for i in range(n):
            x0, z0 = poly[i]; x1, z1 = poly[(i + 1) % n]
            if (z0 > z) != (z1 > z) and x < (x1 - x0) * (z - z0) / (z1 - z0 + 1e-12) + x0: c = not c
        return c

    def roof_point(s, poly, margin=3.0):
        """A random point on the roof at least ~margin from the edge (falls back to the centroid)."""
        inner = inset(poly, margin)
        cx, cz = centroid(inner)
        xs = [p[0] for p in inner]; zs = [p[1] for p in inner]
        for _ in range(12):
            x, z = s.rng.uniform(min(xs), max(xs)), s.rng.uniform(min(zs), max(zs))
            if s.inside(inner, x, z): return x, z
        return cx, cz

    def bulkhead(s, poly, y, g, bid, seed, w=None, d=None, h=None):
        cx, cz, ang, W, D = obb(poly)
        x, z = s.roof_point(poly, 4.0)
        w = w or min(W * 0.5, s.rng.uniform(4, 8)); d = d or min(D * 0.5, s.rng.uniform(4, 7)); h = h or s.rng.uniform(2.8, 4.5)
        block(s.L, rect_poly(x, z, ang, w, d), y, y + h, g, bid, F_MECH, y + h, y, seed, F_ROOF)

    def tank(s, poly, y, g, scale=None):
        x, z = s.roof_point(poly, 3.5)
        s.SL.water_tower(s.L, x, y, z, scale or s.rng.uniform(0.8, 1.15), F_TANK, F_MECH, g)

def guess_year(b, h):
    yr = b.get("yearbuilt")
    if yr and yr > 1700: return yr
    return 1985 if h > 150 else 1915

def classify(b, rng):
    if b.get("class") in FACADE_TYPES: return b["class"]
    h = b["height"]; a = abs(area(b["poly"]))
    yr = guess_year(b, h)
    era = b.get("era")
    r = rng.random()
    if era == "supertall" or (h > 240 and yr >= 2000): return "supertall" if r < 0.5 else "resi_tower"
    if yr < 1900:
        if a > 650 and h < 50: return "loft"
        return "walkup" if h < 32 else "prewar_office"
    if yr < 1935:
        if h > 95: return "setback"
        if h < 30 and a < 450: return "walkup"
        if a > 700 and h < 60: return "loft"
        return "prewar_office"
    if yr < 1946: return "setback" if h > 80 else "prewar_office"
    if yr < 1976:
        if h > 50: return "slab" if (a > 900 or r < 0.65) else "project"
        return "project" if r < 0.5 else "walkup"
    if yr < 2000:
        if h > 60: return "stone_tower" if r < 0.45 else "curtain"
        return "prewar_office" if r < 0.6 else "walkup"
    if h > 60: return "curtain" if r < 0.5 else "resi_tower"
    return "resi_tower" if r < 0.6 else "walkup"

def build(rng=None, footprints=None, ground=True, max_buildings=0, view_cull=True, verbose=True):
    import skyline_lib as SL
    import gen_facade_prewar, gen_facade_deco, gen_facade_postwar, gen_facade_modern, gen_facade_landmarks
    rng = rng or random.Random(11)
    SL.R = rng
    extras = {}
    if footprints is None:
        footprints, g, extras = S.load()
    else:
        g = S.geo()
        footprints = [n for n in (S.normalize(b, g) for b in footprints) if n]
    if extras.get("culled"): view_cull = False      # the data unit already culled to the window frustum and occlusion
    base_y = g.get("manhattan_ground_y", g["river_y"] + 3.0) - 0.5
    ctx = Ctx(rng, SL.city, base_y)
    mods = {"walkup": gen_facade_prewar, "loft": gen_facade_prewar, "prewar_office": gen_facade_prewar,
            "setback": gen_facade_deco, "gothic": gen_facade_deco,
            "slab": gen_facade_postwar, "project": gen_facade_postwar,
            "curtain": gen_facade_modern, "resi_tower": gen_facade_modern, "supertall": gen_facade_modern, "stone_tower": gen_facade_modern}
    bs = sorted(footprints, key=lambda b: -b["height"])
    if max_buildings: bs = bs[:max_buildings]
    if view_cull: bs = occlusion_cull(bs)
    counts = {}
    hull_pts = []
    for b in bs:
        poly = simplify([tuple(p) for p in b["poly"]], 0.5)
        if len(poly) < 3 or abs(area(poly)) < 12: continue
        cx, cz = centroid(poly)
        if view_cull:
            ang = math.degrees(math.atan2(cx, -cz))
            if cz > -200 or abs(ang) > 55: continue
        b = dict(b, poly=poly)
        b["ground_y"] = float(b.get("ground_y", g["street_y"]))
        if b["height"] < 3.0: continue
        seed = rng.random()
        if b.get("landmark") and gen_facade_landmarks.has(b["landmark"]):
            gen_facade_landmarks.build(ctx, b, seed)
            cls = "landmark"
        elif b.get("parts"):
            cls = classify(b, rng)
            bid = ctx.bid(); ty = FACADE_TYPES[cls]
            top = b["ground_y"] + max(p["h"] for p in b["parts"])
            for p in b["parts"]:
                ctx.tier(simplify([tuple(q) for q in p["poly"]], 0.5), b["ground_y"] + p.get("min_h", 0), b["ground_y"] + p["h"], b["ground_y"], bid, ty, top, top, seed)
            # rooftop massing on the highest part: a mechanical penthouse, or a lit crown on modern towers
            hp = max(b["parts"], key=lambda q: q["h"])
            hpoly = simplify([tuple(q) for q in hp["poly"]], 0.5)
            if top - b["ground_y"] > 60 and abs(area(hpoly)) > 150:
                ph = min(rng.uniform(5.0, 10.0), (top - b["ground_y"]) * 0.06)
                if cls in ("curtain", "supertall", "resi_tower") and rng.random() < 0.4:
                    ctx.tier(hpoly, top, top + ph, b["ground_y"], bid, F_LANTERN, top + ph, top, rng.random())
                else:
                    ctx.tier(inset(hpoly, rng.uniform(1.5, 4.0)), top, top + ph, b["ground_y"], bid, F_MECH, top + ph, top, seed)
                if top - b["ground_y"] > 150:
                    cx, cz = centroid(hpoly); ctx.aviation(cx, top + ph + 0.8, cz)
        else:
            cls = classify(b, rng)
            mods[cls].build(ctx, b, cls, seed)
        counts[cls] = counts.get(cls, 0) + 1
        hull_pts += poly
    if ground and hull_pts: ground_plate(ctx, hull_pts, g, extras.get("shoreline"))
    if verbose: print("FACADE built", sum(counts.values()), counts, "tris", len(SL.city.F))
    return counts

def occlusion_cull(bs, eye=(-0.8, 4.0, 0.0), bin_deg=0.06, margin_deg=0.12):
    """From a conservative eye just above any kitchen camera the far city is a 1D horizon per azimuth: keep a
    building only if its roof (plus margin) clears the horizon of everything nearer."""
    BIN = math.radians(bin_deg)
    items = []
    for b in bs:
        P = b["poly"]
        az = [math.atan2(x - eye[0], -(z - eye[2])) for x, z in P]
        dist = min(math.hypot(x - eye[0], z - eye[2]) for x, z in P)
        dmean = sum(math.hypot(x - eye[0], z - eye[2]) for x, z in P) / len(P)
        items.append((dist, min(az), max(az), dmean, b))
    items.sort(key=lambda t: t[0])
    horizon = {}
    keep = []
    for dist, a0, a1, dmean, b in items:
        top = float(b.get("ground_y", -12)) + b["height"] + float(b.get("spire", 0) or 0) + (60 if b.get("landmark") else 0)
        e = math.atan2(top - eye[1], max(dist, 1.0))
        k0, k1 = int(math.floor(a0 / BIN)), int(math.floor(a1 / BIN))
        if not any(horizon.get(k, -9) < e + math.radians(margin_deg) for k in range(k0, k1 + 1)): continue
        keep.append(b)
        ecore = math.atan2(float(b.get("ground_y", -12)) + b["height"] * 0.97 - eye[1], dmean)
        for k in range(k0 + 1, k1):
            if horizon.get(k, -9) < ecore: horizon[k] = ecore
    print("FACADE occlusion cull kept", len(keep), "of", len(bs))
    return keep

def convex_hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3: return pts
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]

def shore_ground(ctx, lines, g):
    """Manhattan ground from the data unit's shoreline polylines: each long line is closed far inland, capped at
    Manhattan ground level, with a bulkhead face down to the river along the shore. Returns True on success."""
    import gen_facade_util as GU
    done = False
    for ln in lines or []:
        if len(ln) < 20: continue
        pts = GU._dp([tuple(p) for p in ln], 2.0)
        if len(pts) < 3: continue
        closed = math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 5.0
        if closed: poly = pts[:-1]
        else:
            far = -6500.0
            poly = pts + [(pts[-1][0], far), (pts[0][0], far)]
        poly = dedupe(poly)
        if len(poly) < 3 or not is_simple(poly): continue
        bid = ctx.bid(); y = g.get("manhattan_ground_y", ctx.base_y)
        i1, i2 = (bid, float(F_GROUND), y), (y, y, 0.5)
        cap(ctx.L, poly, y, i1, i2)
        # bulkhead faces along the shore segments only
        for k in range(len(pts) - 1):
            a, b = pts[k], pts[k + 1]
            for q in ((a, b), (b, a)):    # both windings: the shore may run either way
                ctx.L.poly([(q[0][0], g["river_y"] - 1.0, q[0][1]), (q[1][0], g["river_y"] - 1.0, q[1][1]), (q[1][0], y, q[1][1]), (q[0][0], y, q[0][1])],
                           [(0, -1), (1, -1), (1, 1), (0, 1)], i1, i2)
        done = True
    return done

def ground_plate(ctx, pts, g, shoreline=None):
    """Ground under the far city: the real Manhattan shoreline when footprints.json carries it, else the district's
    hull at street level with a bulkhead skirt down to the water (standalone preview)."""
    import skyline_lib as SL
    if shoreline and shore_ground(ctx, shoreline.get("mn") if isinstance(shoreline, dict) else shoreline, g): return
    hull = inset(convex_hull(pts), -25.0)
    bid = ctx.bid(); y = ctx.base_y
    i2 = (y, y, 0.5)
    cap(ctx.L, hull, y, (bid, float(F_GROUND), y), i2)
    walls(ctx.L, hull, g["river_y"] - 1.0, y, y, (bid, float(F_GROUND), y), i2)

if __name__ == "__main__":
    import skyline_lib as SL
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    def arg(n, d=None): return argv[argv.index(n) + 1] if n in argv else d
    if "--fetch" in argv: S.fetch()
    rng = random.Random(int(arg("--seed", "11")))
    build(rng, ground="--no-ground" not in argv, max_buildings=int(arg("--max", "0")))
    out = os.path.join(S.ROOT, arg("--out", "assets/build/facades.glb"))
    # skyline_lib.pts_object cannot write an empty point layer: park one idle car far under the river
    if not SL.traffic.P: SL.traffic.add((0.0, -500.0, 0.0), _TDIR=(0.0, 0.0, 1.0), _TP=(0.0, 0.0, 0.0))
    if not SL.lines.P: SL.lines.strip([(0.0, -500.0, 0.0), (0.0, -501.0, 0.0)], (0.01, 0.0, 0.0))
    for T in (SL.near, SL.bridge):
        if not T.F: T.poly([(0, -500, 0), (1, -500, 0), (0, -500, 1)], [(0, 0)] * 3, (0.0, 43.0, -500.0), (-500.0, -500.0, 0.0))
    SL.export_all(out)
    print("FACADE wrote", out)
