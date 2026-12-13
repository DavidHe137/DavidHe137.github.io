"""1900s-1930s setback and deco towers with their crowns (owner: facades unit).

The 1916 Zoning Resolution let a tower rise without limit over a quarter of the lot once the mass had stepped back
behind a sky-exposure plane, which produced the "wedding cake": a street wall, a run of setbacks, a slim shaft and a
crown. Crowns here: stepped ziggurat, pyramid (copper or stone), glazed lantern, or a flat parapet. Crown surfaces use
F_CROWN (floodlit stone; _INFO2.y = the base of the lit tier so the shader can light it from its ledge),
F_METALCROWN (copper/steel roofs) and F_LANTERN (glazed, lit from inside).
"""
import math
from gen_facade_util import *

def setback_stack(ctx, poly, g, y0, y1, frac_top, n, bid, ty, top, ref, seed, step=(2.5, 5.0)):
    """Step the plan inward n times between y0 and y1, ending near frac_top of the start area. Returns the last plan."""
    a0 = abs(area(poly))
    p = poly; y = y0
    for k in range(n):
        f = (k + 1) / n
        ya = y + (y1 - y) / (n - k) * ctx.rng.uniform(0.75, 1.15) if k < n - 1 else y1
        ctx.tier(p, y, ya, g, bid, ty, top, ref, seed)
        parapet(ctx.L, p, ya, 1.1, g, bid, F_CORNICE, top, seed)
        y = ya
        target = a0 * (1.0 - (1.0 - frac_top) * f)
        q = shrink_to_area(poly, target / a0)
        p = q if abs(area(q)) < abs(area(p)) * 0.97 else inset(p, ctx.rng.uniform(*step))
    return p, y

def crown(ctx, p, y, top, g, bid, seed, style, col):
    """Crown on plan p from y to top. col = 0..1 light colour/style selector (stored in _INFO2.z of crown tris)."""
    rng = ctx.rng
    L = ctx.L
    cx, cz, ang, W, D = obb(p)
    H = top - y
    import skyline_lib as SL
    from gen_facade_util import glow_lights
    # same bands as crownLight() in skyline_facade.js
    lc = (1.0, 0.66, 0.32) if col < 0.08 else (1.0, 0.75, 0.48) if col < 0.45 else (1.0, 0.86, 0.70) if col < 0.7 else (0.85, 0.9, 1.0) if col < 0.9 else (0.45, 0.85, 1.0)
    # floodlight fixtures on the crown's ledges (their halos are what reads through the rain)
    glow_lights(None, p[:: max(1, len(p) // 4)], y + 0.6, lc, 9.0, 0.7)
    if style == "steps":
        n = rng.choice([3, 4, 5])
        q = p; yy = y
        for k in range(n):
            y1 = y + H * (k + 1) / (n + 0.6)
            block(L, q, yy, y1, g, bid, F_CROWN, top, yy, col, F_ROOF)
            yy = y1; q = inset(q, min(W, D) * 0.07 + 0.8)
        block(L, q, yy, top, g, bid, F_CROWN, top, yy, col, F_ROOF, top=scale_about(q, 0.15))
    elif style == "pyramid":
        block(L, p, y, y + 3.0, g, bid, F_CROWN, top, y, col, F_ROOF)
        block(L, p, y + 3.0, top, g, bid, F_METALCROWN, top, y + 3.0, col, F_ROOF, top=scale_about(p, 0.06))
    elif style == "lantern":
        q = inset(p, min(W, D) * 0.12)
        block(L, p, y, y + H * 0.25, g, bid, F_CROWN, top, y, col, F_ROOF)
        block(L, q, y + H * 0.25, y + H * 0.8, g, bid, F_LANTERN, top, y + H * 0.25, col, F_ROOF)
        block(L, inset(q, -0.6), y + H * 0.8, top, g, bid, F_CROWN, top, y + H * 0.8, col, F_ROOF, top=scale_about(q, 0.55))
    else:   # flat: a tall parapet band, floodlit from the roof
        block(L, p, y, top, g, bid, F_CROWN, top, y, col, F_ROOF)
        parapet(L, p, top, 1.4, g, bid, F_CROWN, top, col)

def build(ctx, b, cls, seed, style=None):
    rng = ctx.rng
    poly, g, h = b["poly"], b["ground_y"], b["height"]
    bid = ctx.bid()
    ty = F_GOTHIC if cls == "gothic" else F_DECO
    top = g + h
    a = abs(area(poly))
    # street wall: 1916 rules give ~1.5-2.5x street width; Lower Manhattan streets are narrow
    yb = g + min(h * rng.uniform(0.18, 0.4), rng.uniform(35, 90))
    ctx.tier(poly, g, yb, g, bid, ty, top, top, seed)
    parapet(ctx.L, poly, yb, 1.2, g, bid, F_CORNICE, top, seed)
    style = style or rng.choices(["steps", "pyramid", "lantern", "flat"], [0.3, 0.2, 0.15, 0.35])[0]
    crown_h = max(8.0, min(h * rng.uniform(0.06, 0.12), 34.0)) if style != "flat" else rng.uniform(6, 12)
    ycrown = top - crown_h
    # setbacks up to the tower (a quarter to ~40% of the lot), then the shaft
    frac = rng.uniform(0.35, 0.55) if a > 900 else rng.uniform(0.55, 0.75)
    n = rng.choice([1, 2, 3]) if h < 160 else rng.choice([2, 3, 4])
    y_shaft = yb + (ycrown - yb) * rng.uniform(0.18, 0.45)
    p, y = setback_stack(ctx, poly, g, yb, y_shaft, frac, n, bid, ty, top, ycrown, seed)
    # shaft, sometimes with a last pair of setbacks just under the crown
    if rng.random() < 0.6 and ycrown - y > 40:
        y2 = ycrown - rng.uniform(12, 28)
        ctx.tier(p, y, y2, g, bid, ty, top, ycrown, seed)
        p = inset(p, rng.uniform(2.0, 3.5)); y = y2
    ctx.tier(p, y, ycrown, g, bid, ty, top, ycrown, seed)
    col = rng.random()
    crown(ctx, p, ycrown, top, g, bid, seed, style, col)
    if h > 120:
        cx, cz = centroid(p); ctx.aviation(cx, top + 1.0, cz)
    # water tank on a lower setback roof
    if h < 200 and rng.random() < 0.35:
        ctx.tank(poly if n == 0 else inset(poly, 1.0), yb + 1.2, g)
