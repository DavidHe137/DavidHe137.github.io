"""Prewar masonry: brick walk-ups and tenements, cast-iron/masonry lofts, and prewar office blocks (owner: facades unit).

Massing rules (see docs/facts/skyline_facades.json): flat roofs behind a parapet or a projecting cornice; walk-ups and
lofts carry a stair/elevator bulkhead and, above six storeys, often a wooden water tank on a steel stand. Prewar offices
taller than ~60 m built after the 1916 Zoning Resolution step back above a street wall.
"""
from gen_facade_util import *

def build(ctx, b, cls, seed):
    rng = ctx.rng
    poly, g, h = b["poly"], b["ground_y"], b["height"]
    ty = FACADE_TYPES[cls]
    bid = ctx.bid()
    top = g + h
    yr = b.get("yearbuilt") or 1910
    tiers = [(poly, g, top)]
    if cls == "prewar_office" and h > 60 and yr >= 1916 and rng.random() < 0.8:
        # street wall, then one or two setbacks
        yb = g + min(h * rng.uniform(0.55, 0.8), rng.uniform(38, 75))
        tiers = [(poly, g, yb)]
        p = poly; y = yb
        n = 1 if h < 90 else 2
        for k in range(n):
            p = inset(p, rng.uniform(2.5, 5.0))
            y1 = top if k == n - 1 else y + (top - y) * rng.uniform(0.45, 0.7)
            tiers.append((p, y, y1)); y = y1
    for p, y0, y1 in tiers:
        ctx.tier(p, y0, y1, g, bid, ty, top, top, seed)
        # parapet / cornice on every roof edge
        if cls in ("walkup", "loft") and rng.random() < 0.7:
            parapet(ctx.L, p, y1 - 0.9, 0.9, g, bid, F_CORNICE, top, seed, out=rng.uniform(0.35, 0.7))
        else:
            parapet(ctx.L, p, y1, rng.uniform(0.8, 1.3), g, bid, F_CORNICE, top, seed)
    roof = tiers[-1][0]
    ctx.bulkhead(roof, top, g, bid, seed)
    a = abs(area(roof))
    if 18 < h < 140 and a > 120 and rng.random() < (0.6 if cls != "prewar_office" else 0.45):
        ctx.tank(roof, top, g)
        if a > 900 and rng.random() < 0.3: ctx.tank(roof, top, g)
    if h > 150:
        cx, cz = centroid(roof); ctx.aviation(cx, top + 1.5, cz)
