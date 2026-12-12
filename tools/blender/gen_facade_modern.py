"""Modern towers (1976-): glass curtain-wall offices, postmodern stone-and-glass, residential towers and supertalls
(owner: facades unit). Podium plus tower, a few terraces near the top, and a mechanical screen or lit crown.
"""
from gen_facade_util import *

def build(ctx, b, cls, seed):
    rng = ctx.rng
    poly, g, h = b["poly"], b["ground_y"], b["height"]
    bid = ctx.bid()
    ty = FACADE_TYPES[cls]
    top = g + h
    a = abs(area(poly))
    y = g
    p = poly
    screen = min(rng.uniform(6.0, 12.0), h * 0.08) if h > 50 else 0.0
    body_top = top - screen
    # podium
    if h > 70 and a > 800 and rng.random() < 0.65:
        yp = g + rng.uniform(10, 32)
        ctx.tier(p, g, yp, g, bid, F_STONE if cls == "stone_tower" or rng.random() < 0.4 else ty, top, body_top, seed)
        parapet(ctx.L, p, yp, 1.1, g, bid, F_CORNICE, top, seed)
        p = shrink_to_area(p, rng.uniform(0.5, 0.8)); y = yp
    # terraces / setbacks near the top (residential and postmodern towers)
    nset = 0
    if cls in ("resi_tower", "stone_tower", "supertall") and h > 80: nset = rng.choice([0, 1, 2, 2, 3])
    elif rng.random() < 0.25: nset = 1
    if nset:
        y_s = y + (body_top - y) * rng.uniform(0.6, 0.85)
        ctx.tier(p, y, y_s, g, bid, ty, top, body_top, seed)
        for k in range(nset):
            p2 = inset(p, rng.uniform(2.0, 4.5))
            y2 = y_s + (body_top - y_s) * (k + 1) / (nset + 0.5) if k < nset - 1 else body_top
            ctx.tier(p2, y_s, y2, g, bid, ty, top, body_top, seed)
            p, y_s = p2, y2
        y = y_s
    else:
        ctx.tier(p, y, body_top, g, bid, ty, top, body_top, seed)
        y = body_top
    if screen > 0:
        r = rng.random()
        if r < 0.5 and h > 110:      # lit glass crown (LED-lit screen wall)
            ctx.tier(p, body_top, top, g, bid, F_LANTERN, top, body_top, rng.random())
        elif r < 0.75:               # glass screen continuing the facade around the mechanical floors
            ctx.tier(p, body_top, top, g, bid, ty, top, body_top, seed)
        else:                        # recessed louvred box
            ctx.tier(inset(p, rng.uniform(1.5, 3.5)), body_top, top, g, bid, F_MECH, top, body_top, seed)
            parapet(ctx.L, p, body_top, 1.1, g, bid, F_CORNICE, top, seed)
    else:
        parapet(ctx.L, p, top, 1.0, g, bid, F_CORNICE, top, seed)
        ctx.bulkhead(p, top, g, bid, seed)
    if h > 150:
        cx, cz = centroid(p); ctx.aviation(cx, top + 1.0, cz)
