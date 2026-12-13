"""Landmark massing for named Lower Manhattan towers (owner: facades unit).

Only the MASSING is modelled (proportions, setbacks, tapers, crowns, spires); there are no logos, lettering or signage.
Dimensions come from docs/facts/skyline_facades.json; the footprint record supplies the position, orientation and
ground height, so the landmarks follow the data when it changes.
"""
import math
from gen_facade_util import *
import gen_facade_deco as deco
import gen_facade_modern as modern
import gen_facade_postwar as postwar

def bdir(bearing):
    """World (x, z) unit vector for a compass bearing (world -Z = 315 deg; see gen_facade_sample.projector)."""
    t = math.radians(bearing)
    return (math.sin(t + math.pi / 4), math.sin(t - math.pi / 4))

def front_side(poly, bearing):
    """(cx, cz, ang, W, D) of the obb rotated so its +local-z side faces the given bearing."""
    cx, cz, ang, W, D = obb(poly)
    fx, fz = bdir(bearing)
    best = None
    for k in range(4):
        a = ang + k * math.pi / 2
        nx, nz = -math.sin(a), math.cos(a)        # local +z in world
        dd = nx * fx + nz * fz
        w, d = (W, D) if k % 2 == 0 else (D, W)
        if best is None or dd > best[0]: best = (dd, a, w, d)
    return cx, cz, best[1], best[2], best[3]

def local(cx, cz, ang, x, z):
    c, s = math.cos(ang), math.sin(ang)
    return (cx + x * c - z * s, cz + x * s + z * c)

def pinnacles(ctx, poly, y, h, g, bid, top, col, w=1.4):
    for (x, z) in poly:
        cx, cz = centroid(poly)
        dx, dz = x - cx, z - cz; L = math.hypot(dx, dz) or 1
        px, pz = x - dx / L * 0.8, z - dz / L * 0.8
        sq = rect_poly(px, pz, 0.0, w, w)
        block(ctx.L, sq, y, y + h, g, bid, F_CROWN, top, y, col, F_CROWN, top=scale_about(sq, 0.25))

def spire(ctx, cx, cz, y0, h, g, bid, r=1.5, lit=0.5, lights=2):
    import skyline_lib as SL
    n = 10
    ring = [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    block(ctx.L, ring, y0, y0 + h, g, bid, F_SPIRE, y0 + h, y0, lit, F_SPIRE, top=scale_about(ring, 0.18))
    if lit > 0.3:      # LED-lit spire: a column of white lights so it glows through the cloud deck
        n = max(2, int(h / 9.0))
        for k in range(n):
            SL.light((cx, y0 + h * (k + 0.5) / n, cz), (0.85, 0.9, 1.0), 6.0 * lit, r * 1.6, mode=0)
    for k in range(lights):
        ctx.aviation(cx, y0 + h * (k + 1) / lights + 0.5, cz, strobe=(k == lights - 1 and h > 60))

# ------------------------------------------------------------------ individual landmarks
def one_wtc(ctx, b, seed):
    """Square 61 m base, 56 m podium; eight isosceles-triangle facets taper to a 45-degree-rotated square at the
    417 m roof; glass parapet; 124 m spire on a ring base, lit white."""
    g = b["ground_y"]; bid = ctx.bid()
    cx, cz, ang, W, D = obb(b["poly"])
    s = 61.0 / 2; roof = g + 417.0; pod = g + 56.0
    base = [local(cx, cz, ang, x, z) for x, z in ((-s, -s), (s, -s), (s, s), (-s, s))]
    ctx.tier(base, g, pod, g, bid, F_CURTAIN, roof, pod, seed, roof=False)
    rt = s * 0.985
    topsq = [local(cx, cz, ang, x, z) for x, z in ((0, -rt), (rt, 0), (0, rt), (-rt, 0))]
    L = ctx.L
    i1 = (bid, float(F_SUPER), g); i2 = (roof, roof, 1.5)   # seed > 1: hero-lit (evenly lit cool-white office floors)
    # facets (outward winding: walk the base clockwise as seen from above == reverse of the ccw ring)
    B = ccw(base)[::-1]; T = ccw(topsq)[::-1]
    # match each base edge with the top vertex over its midpoint
    def nearest(p, pts): return min(pts, key=lambda q: (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)
    u = 0.0; e = 2 * s
    for k in range(4):
        a, c = B[k], B[(k + 1) % 4]
        m = ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2)
        tv = nearest(m, T)
        L.poly([(a[0], pod, a[1]), (c[0], pod, c[1]), (tv[0], roof, tv[1])], [(u, pod - g), (u + e, pod - g), (u + e / 2, roof - g)], i1, i2)
        # the downward facet between this top vertex and the next, hanging from base corner c
        tn = nearest(((c[0] + B[(k + 2) % 4][0]) / 2, (c[1] + B[(k + 2) % 4][1]) / 2), T)
        L.poly([(c[0], pod, c[1]), (tn[0], roof, tn[1]), (tv[0], roof, tv[1])], [(u + e, pod - g), (u + e + 21, roof - g), (u + e - 21, roof - g)], i1, i2)
        u += e
    cap(L, topsq, roof, (bid, float(F_ROOF), g), i2)
    # glass parapet ring (lit) and the spire base
    block(L, topsq, roof, roof + 9.0, g, bid, F_LANTERN, roof + 9.0, roof, 0.55, F_ROOF)
    ring = [(cx + 9 * math.cos(2 * math.pi * i / 12), cz + 9 * math.sin(2 * math.pi * i / 12)) for i in range(12)]
    block(L, ring, roof + 9.0, roof + 16.0, g, bid, F_SPIRE, roof + 16, roof + 9, 0.9, F_SPIRE, top=scale_about(ring, 0.6))
    spire(ctx, cx, cz, roof + 16.0, 108.0, g, bid, r=2.6, lit=0.95, lights=4)
    for (x, z) in topsq: ctx.aviation(x, roof + 9.5, z)
    ring_pts = []
    for k in range(4):
        a0, a1 = topsq[k], topsq[(k + 1) % 4]
        for t in (0.17, 0.5, 0.83): ring_pts.append((a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t))
    glow_lights(None, ring_pts, roof + 7.0, (0.85, 0.9, 1.0), 11.0, 2.5)

def woolworth(ctx, b, seed):
    """U-shaped 30-storey base on the full lot; a 26 m square gothic tower on the Broadway front; two crown tiers
    with corner pinnacles; a steep copper pyramid; a lantern and finial (241 m)."""
    g = b["ground_y"]; bid = ctx.bid()
    H = 241.0; top = g + H
    yb = g + 0.42 * H
    ctx.tier(b["poly"], g, yb, g, bid, F_GOTHIC, top, g + 0.74 * H, seed)
    parapet(ctx.L, b["poly"], yb, 1.6, g, bid, F_CROWN, top, 0.25)
    cx, cz, ang, W, D = front_side(b["poly"], 120.0)
    t = 26.0
    tx, tz = local(cx, cz, ang, 0.0, D / 2 - t / 2)
    tw = rect_poly(tx, tz, ang, t, t)
    y1 = g + 0.74 * H
    ctx.tier(tw, yb, y1, g, bid, F_GOTHIC, top, y1, seed)
    col = 0.5    # neutral-white floodlight (the crown reads cream terra cotta, not gold)
    c1 = inset(tw, 2.2); y2 = g + 0.81 * H
    block(ctx.L, tw, y1, y1 + 2.0, g, bid, F_CROWN, top, y1, col, F_ROOF)
    block(ctx.L, c1, y1 + 2.0, y2, g, bid, F_CROWN, top, y1, col, F_ROOF)
    pinnacles(ctx, tw, y1 + 2.0, 9.0, g, bid, top, col)
    c2 = inset(c1, 2.6); y3 = g + 0.865 * H
    block(ctx.L, c2, y2, y3, g, bid, F_CROWN, top, y2, col, F_ROOF)
    pinnacles(ctx, c1, y2, 8.0, g, bid, top, col, 1.1)
    y4 = g + 0.955 * H
    block(ctx.L, c2, y3, y4, g, bid, F_METALCROWN, top, y3, 0.5, F_ROOF, top=scale_about(c2, 0.32))
    pinnacles(ctx, c2, y3, 7.0, g, bid, top, col, 0.9)
    lan = scale_about(c2, 0.3)
    block(ctx.L, lan, y4, y4 + 4.5, g, bid, F_LANTERN, top, y4, 0.2, F_ROOF)
    block(ctx.L, lan, y4 + 4.5, top - 2.0, g, bid, F_METALCROWN, top, y4, 0.5, F_ROOF, top=scale_about(lan, 0.1))
    spire(ctx, tx, tz, top - 2.0, 4.0, g, bid, r=0.4, lights=1)

def wall_40(ctx, b, seed):
    """Setback base to a slim shaft, a steep pyramid with dormers (green copper) and a spire (283 m tip)."""
    g = b["ground_y"]; bid = ctx.bid()
    H = 260.0; top = g + H
    yb = g + 0.14 * H
    ctx.tier(b["poly"], g, yb, g, bid, F_DECO, top, g + 0.8 * H, seed)
    p, y = deco.setback_stack(ctx, b["poly"], g, yb, g + 0.36 * H, 0.45, 3, bid, F_DECO, top, g + 0.8 * H, seed)
    cx, cz, ang, W, D = obb(p)
    s = min(W, D) * 0.96
    sh = rect_poly(cx, cz, ang, s, s)
    ctx.tier(sh, y, g + 0.8 * H, g, bid, F_DECO, top, g + 0.8 * H, seed)
    block(ctx.L, sh, g + 0.8 * H, g + 0.82 * H, g, bid, F_CROWN, top, g + 0.8 * H, 0.3, F_ROOF)
    block(ctx.L, inset(sh, 1.0), g + 0.82 * H, top, g, bid, F_METALCROWN, top, g + 0.82 * H, 0.62, F_ROOF, top=scale_about(sh, 0.08))
    spire(ctx, cx, cz, top, 23.0, g, bid, r=0.7, lights=2)

def pine_70(ctx, b, seed):
    """Slender deco setback tower, stepped crown with a glazed lantern and spire (290 m tip)."""
    g = b["ground_y"]; bid = ctx.bid()
    H = 262.0; top = g + H
    yb = g + 0.12 * H
    ctx.tier(b["poly"], g, yb, g, bid, F_DECO, top, g + 0.86 * H, seed)
    p, y = deco.setback_stack(ctx, b["poly"], g, yb, g + 0.5 * H, 0.45, 4, bid, F_DECO, top, g + 0.86 * H, seed)
    ctx.tier(p, y, g + 0.78 * H, g, bid, F_DECO, top, g + 0.86 * H, seed)
    p2 = inset(p, 2.5)
    ctx.tier(p2, g + 0.78 * H, g + 0.86 * H, g, bid, F_DECO, top, g + 0.86 * H, seed)
    deco.crown(ctx, inset(p2, 2.0), g + 0.86 * H, top, g, bid, seed, "lantern", 0.08)
    cx, cz = centroid(p2)
    spire(ctx, cx, cz, top, 28.0, g, bid, r=0.8, lights=2)

def municipal(ctx, b, seed):
    """Wedding-cake civic crown: the real C-shaped slab, then a colonnaded square tier, four corner turrets around
    a stack of drums, and the gilded statue (177 m)."""
    g = b["ground_y"]; bid = ctx.bid()
    H = 177.0; top = g + H
    yb = g + 0.6 * H
    ctx.tier(b["poly"], g, yb, g, bid, F_PREWAR, top, yb, seed)
    parapet(ctx.L, b["poly"], yb, 2.0, g, bid, F_CROWN, top, 0.3)
    cx, cz, ang, W, D = front_side(b["poly"], 135.0)
    tx, tz = local(cx, cz, ang, 0, D * 0.05)
    col = 0.28
    s1 = rect_poly(tx, tz, ang, 30, 30)
    y1 = g + 0.7 * H
    block(ctx.L, s1, yb, y1, g, bid, F_CROWN, top, yb, col, F_ROOF)
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        px, pz = local(tx, tz, ang, sx * 11, sz * 11)
        tur = [(px + 3.2 * math.cos(2 * math.pi * i / 8), pz + 3.2 * math.sin(2 * math.pi * i / 8)) for i in range(8)]
        block(ctx.L, tur, y1, y1 + 14, g, bid, F_CROWN, top, y1, col, F_ROOF)
        block(ctx.L, tur, y1 + 14, y1 + 19, g, bid, F_METALCROWN, top, y1 + 14, 0.1, F_ROOF, top=scale_about(tur, 0.1))
    ys = [y1, y1 + 0.08 * H, y1 + 0.15 * H, y1 + 0.2 * H]
    rs = [10.5, 8.0, 5.5]
    for k in range(3):
        n = 16
        dr = [(tx + rs[k] * math.cos(2 * math.pi * i / n), tz + rs[k] * math.sin(2 * math.pi * i / n)) for i in range(n)]
        block(ctx.L, dr, ys[k], ys[k + 1], g, bid, F_CROWN, top, ys[k], col, F_ROOF)
    lan = [(tx + 3 * math.cos(2 * math.pi * i / 8), tz + 3 * math.sin(2 * math.pi * i / 8)) for i in range(8)]
    block(ctx.L, lan, ys[3], top - 8, g, bid, F_METALCROWN, top, ys[3], 0.1, F_ROOF, top=scale_about(lan, 0.4))
    block(ctx.L, scale_about(lan, 0.3), top - 8, top, g, bid, F_METALCROWN, top, top - 8, 0.05, F_ROOF, top=scale_about(lan, 0.12))

def spruce_8(ctx, b, seed):
    """Brick school podium; rippled stainless-steel tower whose flanks step back in a cascade toward the top."""
    g = b["ground_y"]; bid = ctx.bid()
    H = b["height"]; top = g + H
    yp = g + 26.0
    ctx.tier(b["poly"], g, yp, g, bid, F_WALKUP, top, yp, seed)
    cx, cz, ang, W, D = obb(b["poly"])
    w, d = min(W * 0.62, 42), min(D * 0.85, 60)
    steps = [(yp, g + 0.55 * H, 1.0), (g + 0.55 * H, g + 0.72 * H, 0.86), (g + 0.72 * H, g + 0.86 * H, 0.7), (g + 0.86 * H, top, 0.55)]
    for y0, y1, f in steps:
        ctx.tier(rect_poly(cx, cz, ang, w * f, d), y0, y1, g, bid, F_RESI, top, top, 0.93)
    ctx.aviation(cx, top + 1, cz)

def jenga_56(ctx, b, seed):
    """Stacked, cantilevered glass boxes that shift a few metres every 3-5 floors."""
    g = b["ground_y"]; bid = ctx.bid()
    H = b["height"]; top = g + H
    cx, cz, ang, W, D = obb(b["poly"])
    y = g; k = 0
    while y < top - 1:
        hh = ctx.rng.uniform(10, 17) if y > g + 30 else 30
        y1 = min(top, y + hh)
        ox, oz = (ctx.rng.uniform(-3.5, 3.5), ctx.rng.uniform(-3.5, 3.5)) if y > g + 30 else (0, 0)
        sh = 1.0 - 0.35 * max(0, (y - g) / H - 0.7) / 0.3
        px, pz = local(cx, cz, ang, ox, oz)
        ctx.tier(rect_poly(px, pz, ang, W * 0.8 * sh, D * 0.8 * sh), y, y1, g, bid, F_RESI, top, top, seed)
        y = y1; k += 1
    ctx.aviation(cx, top + 1, cz)

def generic(kind, **kw):
    def f(ctx, b, seed):
        b = dict(b, **{k: v for k, v in kw.items() if k in ("height",)})
        if kind == "deco": deco.build(ctx, b, "setback", seed, style=kw.get("style"))
        elif kind == "slab": postwar.build(ctx, b, "slab", seed)
        else: modern.build(ctx, b, kind, seed)
    return f

def empire_state(ctx, b, seed):
    """Five-storey base on the full lot, a setback tower, stepped crown with LED-floodlit tiers, mooring mast."""
    g = b["ground_y"]; bid = ctx.bid()
    H = b["height"]; top = g + H
    yb = g + 25.0
    ctx.tier(b["poly"], g, yb, g, bid, F_DECO, top, g + 0.85 * H, seed)
    p, y = deco.setback_stack(ctx, b["poly"], g, yb, g + 0.2 * H, 0.35, 2, bid, F_DECO, top, g + 0.85 * H, seed)
    ctx.tier(p, y, g + 0.85 * H, g, bid, F_DECO, top, g + 0.85 * H, seed)
    deco.crown(ctx, inset(p, 2.0), g + 0.85 * H, top, g, bid, seed, "steps", 0.62)
    cx, cz = centroid(p)
    spire(ctx, cx, cz, top, max(20.0, b.get("spire", 60.0)), g, bid, r=2.5, lit=0.8, lights=3)

def one_manhattan_sq(ctx, b, seed):
    """Two Bridges condo tower: a podium on the full lot, then one dark-glass shaft with a flat top behind a glass screen.
    No crown, no spire; red obstruction lights at the roof corners."""
    g = b["ground_y"]; bid = ctx.bid()
    H = b["height"]; top = g + H
    yp = g + 28.0
    ctx.tier(b["poly"], g, yp, g, bid, F_RESI, top, top, 0.87)
    sh = shrink_to_area(b["poly"], 0.62)
    ctx.tier(sh, yp, top, g, bid, F_RESI, top, top, 0.87)
    for (x, z) in sh[:: max(1, len(sh) // 4)]: ctx.aviation(x, top + 0.8, z)

BUILDERS = {
    "one_manhattan_sq": one_manhattan_sq,
    "empire_state": empire_state,
    "one_wtc": one_wtc, "woolworth": woolworth, "40_wall": wall_40, "70_pine": pine_70, "municipal": municipal,
    "8_spruce": spruce_8, "56_leonard": jenga_56,
    "20_exchange": generic("deco", style="steps"), "1_wall": generic("deco", style="flat"),
    "30_park": generic("stone_tower"), "1_chase": generic("slab"), "liberty_plaza": generic("slab"),
    "three_wtc": generic("supertall"), "four_wtc": generic("curtain"), "seven_wtc": generic("curtain"),
    "125_greenwich": generic("resi_tower"),
}

def has(lid): return lid in BUILDERS

def build(ctx, b, seed):
    BUILDERS[b["landmark"]](ctx, b, seed)
