"""Postwar (1946-1975): ribbon-window office slabs and brick housing towers (owner: facades unit).

Slabs under the 1961 Zoning Resolution are plain prisms ("tower in the plaza") with a recessed, louvred mechanical
penthouse; housing-authority towers are red-brick slabs with punched windows, a small roof bulkhead and no crown.
"""
from gen_facade_util import *

def build(ctx, b, cls, seed):
    rng = ctx.rng
    poly, g, h = b["poly"], b["ground_y"], b["height"]
    bid = ctx.bid()
    ty = FACADE_TYPES[cls]
    top = g + h
    if cls == "slab":
        mech = min(rng.uniform(5.0, 9.0), h * 0.12)
        body_top = top - mech
        y0 = g
        # some slabs sit on a wider podium / plaza base
        if h > 90 and rng.random() < 0.35:
            yp = g + rng.uniform(8, 20)
            ctx.tier(poly, g, yp, g, bid, ty, top, body_top, seed)
            poly = shrink_to_area(poly, rng.uniform(0.55, 0.8)); y0 = yp
        ctx.tier(poly, y0, body_top, g, bid, ty, top, body_top, seed)
        mp = inset(poly, rng.uniform(1.5, 4.0))
        ctx.tier(mp, body_top, top, g, bid, F_MECH, top, body_top, seed)
        parapet(ctx.L, poly, body_top, 1.0, g, bid, F_CORNICE, top, seed)
        if h > 150:
            cx, cz = centroid(mp); ctx.aviation(cx, top + 1.0, cz)
    else:
        ctx.tier(poly, g, top, g, bid, ty, top, top, seed)
        parapet(ctx.L, poly, top, 1.0, g, bid, F_CORNICE, top, seed)
        ctx.bulkhead(poly, top, g, bid, seed)
        if rng.random() < 0.25 and h < 90: ctx.tank(poly, top, g)
