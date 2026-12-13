"""DUMBO near field: warehouse and loft masses from real footprints, plus the composer for near.glb (owner: near unit).

    blender -b -P tools/blender/gen_dumbo_blocks.py -- --out assets/build/near.glb [--seed 5] [--fetch]
        [--lat 40.70386 --lon -73.99238 --bearing 315]      (overrides; default: tools/skyline/geo.json, else the near-unit anchor)

build(rng, data) extrudes every OSM building within ~480 m of the anchor in the forward cone (the host building, the bridge
towers and anything behind the camera are skipped), and adds facade geometry:
  - brick parapets with stone coping, corbelled brick or sheet-metal cornices (warehouses), roof membrane
  - steel loading-dock canopies and gooseneck wall lamps on street facades, fire escapes on residential street facades
  - rooftop clutter (gen_rooftop_clutter) and water tanks (gen_water_tower)
  - Jane's Carousel: the lit glass pavilion with the carousel and its bulbs inside
Facade windows, interiors, wetness and lamp light are shaded in src/world/skyline_near.js. The lamp table that the shader
uses for lighting is written by write_lamps() into the GENERATED block of skyline_near.js.
"""
import math, os, sys, random, json
sys.path.insert(0, os.path.dirname(__file__))
import skyline_lib
from skyline_lib import nid, beam
from gen_dumbo_common import *
import gen_rooftop_clutter, gen_water_tower, gen_dumbo_streets

MODERN_NAMES = ("pierhouse", "1 hotel", "olympia", "j condos", "bridgeview", "60 water", "one john")
CONCRETE_NAMES = ("clocktower", "gair", "sweeney")

def classify(b):
    """(wall type, window style, floor height, ground-floor height, residential?)"""
    n = (b["name"] or "").lower(); t = b["tags"]; h = b["h"]
    start = num((str(t.get("start_date") or t.get("yb") or ""))[:4], None)
    mat = t.get("mat") or ""; era = t.get("era") or ""; cls = t.get("cls") or ""
    res = t.get("building") in ("apartments", "residential", "house") or "condo" in n or cls[:1] in ("D", "R", "S", "C") or (not cls and rng_bool(b, 0.55))
    if mat:   # data unit hints (footprints.json)
        if "glass" in mat or "metal_panel" in mat or era == "contemporary":
            return N_MODERN, WS_MODERN, 3.2, 4.5, res
        if "concrete" in mat and h > 20:
            return N_CONCRETE, WS_STEEL, 3.9, 4.6, res
        if h < 6.5:
            return N_BRICK, WS_SHED, max(h - 0.6, 3.0), max(h - 0.6, 3.0), False
        if era == "pre1900" or "warehouse" in mat:
            return N_BRICK, WS_ARCHED if (rng_bool(b, 0.7, 7) or "warehouse" in mat) else WS_SASH, 3.7, 4.3, res
        return N_BRICK, WS_SASH, 3.5, 4.2, res
    if any(k in n for k in MODERN_NAMES) or (start and start > 1990):
        return N_MODERN, WS_MODERN, 3.2, 4.5, True
    if any(k in n for k in CONCRETE_NAMES) or (h > 28 and h < 70 and "warehouse" not in n):
        return N_CONCRETE, WS_STEEL, 3.9, 4.6, res
    if h < 6.5:
        return N_BRICK, WS_SHED, max(h - 0.6, 3.0), max(h - 0.6, 3.0), False
    style = WS_ARCHED if (h < 24 or "warehouse" in n or "store" in n) and rng_bool(b, 0.6, 7) else WS_SASH
    return N_BRICK, style, 3.6 if style == WS_ARCHED else 3.5, 4.2, res

def rng_bool(b, p, salt=0):
    return random.Random(hash((b["id"], salt)) & 0xffffffff).random() < p

def street_edges(data, poly, maxd=10.0):
    """For each wall edge: (a, b, outward normal, distance to the nearest car road or None)."""
    out = []
    p = ccw(poly)
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        el = math.dist(a, b)
        if el < 1e-3: continue
        nx, nz = (b[1] - a[1]) / el, -(b[0] - a[0]) / el
        m = ((a[0] + b[0]) / 2 + nx * 3, (a[1] + b[1]) / 2 + nz * 3)
        best = data.road_near(m, maxd)
        out.append((a, b, (nx, nz), best[0] if best else None, el))
    return out

def cornice(L, poly, y0, y1, bid, g, s2, kind):
    """Corbelled brick (3 stepped courses) or a pressed-metal box cornice with a soffit."""
    if kind == "brick":
        steps = [(0.06, y0, y0 + (y1 - y0) * 0.35), (0.13, y0 + (y1 - y0) * 0.35, y0 + (y1 - y0) * 0.7), (0.2, y0 + (y1 - y0) * 0.7, y1)]
        for (o, ya, yb) in steps:
            op = offset(poly, o)
            wall(L, op, ya, yb, (bid, N_BRICK, g, yb, ya, (WS_SHED + s2) / 8))
            # soffit (down-facing) between this step and the wall
            o_in = offset(poly, max(o - 0.08, 0.0))
            for k in range(len(op)):
                a, b_ = ccw(op)[k], ccw(op)[(k + 1) % len(op)]
                c, d = ccw(o_in)[(k + 1) % len(op)], ccw(o_in)[k]
                L.poly([(a[0], ya, a[1]), (b_[0], ya, b_[1]), (c[0], ya, c[1]), (d[0], ya, d[1])], [(a[0], a[1]), (b_[0], b_[1]), (c[0], c[1]), (d[0], d[1])],
                       (bid, float(N_BRICK), g), (yb, ya, (WS_SHED + s2) / 8))
        ring_cap(L, offset(poly, 0.2), poly, y1, (bid, N_STONE, g, y1, y1, 0.3))
    else:
        op = offset(poly, 0.55)
        wall(L, op, y0 + (y1 - y0) * 0.3, y1, (bid, N_SHEET, g, y1, y0, s2 + 1.0))       # seed > 1: cornice mouldings
        ring_cap(L, op, poly, y1, (bid, N_SHEET, g, y1, y1, s2))
        # soffit with brackets
        o = ccw(op); pi = ccw(poly)
        ys = y0 + (y1 - y0) * 0.3
        for k in range(len(o)):
            a, b_ = o[k], o[(k + 1) % len(o)]; c, d = pi[(k + 1) % len(o)], pi[k]
            L.poly([(a[0], ys, a[1]), (b_[0], ys, b_[1]), (c[0], ys, c[1]), (d[0], ys, d[1])], [(0, 0), (1, 0), (1, 1), (0, 1)], (bid, float(N_SHEET), g), (y1, y0, s2))
            el = math.dist(a, b_); nb = int(el / 1.2)
            for j in range(nb):
                t = (j + 0.5) / nb
                pa = (d[0] + (c[0] - d[0]) * t, d[1] + (c[1] - d[1]) * t); pb = (a[0] + (b_[0] - a[0]) * t, a[1] + (b_[1] - a[1]) * t)
                beam(L, (pa[0], y0 + 0.1, pa[1]), (pb[0] * 0.8 + pa[0] * 0.2, ys - 0.02, pb[1] * 0.8 + pa[1] * 0.2), 0.14, 0.14, (bid, N_SHEET, g, y1, y0, s2))

def fire_escape(L, lines, a, b, n, y0, y1, fh, bid, gfh):
    """Black iron fire escape on the facade segment a-b (outward normal n), from the 2nd floor to the top floor."""
    el = math.dist(a, b)
    w = min(el - 1.0, 7.5)
    if w < 3: return
    t = ((b[0] - a[0]) / el, (b[1] - a[1]) / el)
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    P = lambda u, d: (m[0] + t[0] * u + n[0] * d, m[1] + t[1] * u + n[1] * d)
    inf = (bid, N_IRON, y0, y1, y0, 0.4)
    y = y0 + gfh + 0.1
    k = 0
    while y < y1 - 1.5:
        q = [P(-w / 2, 0.05), P(w / 2, 0.05), P(w / 2, 1.15), P(-w / 2, 1.15)]
        wall(L, q, y - 0.08, y, inf); cap(L, q, y, inf); cap(L, q, y - 0.08, inf, down=True)
        r0, r1 = P(-w / 2, 1.15), P(w / 2, 1.15)
        for hh, wd in ((0.95, 0.035), (0.5, 0.018)):
            lines.strip([(P(-w / 2, 0.05)[0], y + hh, P(-w / 2, 0.05)[1]), (r0[0], y + hh, r0[1]), (r1[0], y + hh, r1[1]), (P(w / 2, 0.05)[0], y + hh, P(w / 2, 0.05)[1])], (wd, 0.0, 0.0))
        nb = int(w / 0.12)
        for j in range(0, nb + 1, 1):
            q0 = P(-w / 2 + w * j / nb, 1.15)
            lines.strip([(q0[0], y, q0[1]), (q0[0], y + 0.95, q0[1])], (0.012, 0.0, 0.0))
        if y + fh < y1 - 1.5:
            s0, s1 = (P(-w / 2 + 0.4, 0.6), P(w / 2 - 1.0, 0.6)) if k % 2 == 0 else (P(w / 2 - 0.4, 0.6), P(-w / 2 + 1.0, 0.6))
            beam(L, (s0[0], y, s0[1]), (s1[0], y + fh, s1[1]), 0.6, 0.06, inf)
            sr0, sr1 = (P(-w / 2 + 0.4, 0.9), P(w / 2 - 1.0, 0.9)) if k % 2 == 0 else (P(w / 2 - 0.4, 0.9), P(-w / 2 + 1.0, 0.9))
            lines.strip([(sr0[0], y + 0.9, sr0[1]), (sr1[0], y + fh + 0.9, sr1[1])], (0.03, 0.0, 0.0))
        # brackets under the platform
        for u in (-w / 2 + 0.3, w / 2 - 0.3):
            pa, pb = P(u, 0.02), P(u, 1.1)
            lines.strip([(pa[0], y - 0.7, pa[1]), (pb[0], y - 0.05, pb[1])], (0.03, 0.0, 0.0))
        y += fh; k += 1
    # drop ladder
    for u in (w / 2 - 0.85, w / 2 - 0.45):
        q = P(u, 1.1)
        lines.strip([(q[0], y0 + gfh + 0.1, q[1]), (q[0], y0 + gfh - 2.4, q[1])], (0.025, 0.0, 0.0))

def canopy(L, lines, a, b, n, y, depth, bid, g):
    """Steel loading-dock canopy hung on rods, with a lamp under it."""
    q = [a, b, (b[0] + n[0] * depth, b[1] + n[1] * depth), (a[0] + n[0] * depth, a[1] + n[1] * depth)]
    inf = (bid, N_SHEET, g, y + 0.25, y, 0.55)
    wall(L, q, y, y + 0.22, (bid, N_IRON, g, y + 0.25, y, 0.4)); cap(L, q, y + 0.22, inf); cap(L, q, y, (bid, N_IRON, g, y, y, 0.4), down=True)
    for t in (0.1, 0.9):
        p0 = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        p1 = (p0[0] + n[0] * depth * 0.95, p0[1] + n[1] * depth * 0.95)
        lines.strip([(p0[0], y + 1.6, p0[1]), (p1[0], y + 0.22, p1[1])], (0.03, 0.0, 0.0))

def wall_lamp(L, lines, p, n, y, bid, col):
    """Gooseneck barn light on the facade (DUMBO shopfronts and loading bays)."""
    arm = [(p[0], y + 0.25, p[1]), (p[0] + n[0] * 0.3, y + 0.45, p[1] + n[1] * 0.3), (p[0] + n[0] * 0.5, y + 0.3, p[1] + n[1] * 0.5)]
    lines.strip(arm, (0.03, 0.0, 0.0))
    s = (p[0] + n[0] * 0.5, p[1] + n[1] * 0.5)
    gen_water_tower._band(L, s[0], s[1], 0.05, 0.22, y + 0.3, y + 0.12, 8, (bid, N_IRON, y, y + 0.3, y, 0.35))
    gen_water_tower._disc(L, s[0], s[1], 0.2, y + 0.13, 8, (bid, N_LAMP, y, y + 0.3, y, 1.0), down=True)
    lamp((s[0], y + 0.05, s[1]), col, 7.0, 0.16, shade=9.0, rng_range=12.0, kind=1)

def carousel(rng, L, lines, b, sy):
    """Jane's Carousel in its Jean Nouvel acrylic box: glass walls (N_PAVILION), dark roof, the lit carousel inside."""
    bid = nid()
    poly = b["poly"]
    cx = sum(p[0] for p in poly) / len(poly); cz = sum(p[1] for p in poly) / len(poly)
    g = sy - 0.07; h = b["h"] or 7.0
    wall(L, poly, g, g + h, (bid, N_PAVILION, g, g + h, g, 0.5))
    cap(L, poly, g + h, (bid, N_SHEET, g, g + h, g, 0.2))
    wall(L, offset(poly, 0.15), g + h - 0.4, g + h + 0.05, (bid, N_IRON, g, g + h, g, 0.3))
    cap(L, offset(poly, 0.15), g + h + 0.05, (bid, N_SHEET, g, g + h, g, 0.2))
    # the carousel: platform, centre column, canopy cone with a crown of bulbs, horses suggested as dark posts
    R = 7.0
    gen_water_tower._band(L, cx, cz, R, R, g + 0.1, g + 0.7, 24, (bid, N_PAVILION, g, g + h, g, 2.5))      # seed > 2: carousel body (bright)
    gen_water_tower._disc(L, cx, cz, R, g + 0.7, 24, (bid, N_PAVILION, g, g + h, g, 2.6))
    gen_water_tower._band(L, cx, cz, R * 1.02, R * 1.02, g + 3.6, g + 4.4, 24, (bid, N_PAVILION, g, g + h, g, 2.9))  # rounding board
    gen_water_tower._band(L, cx, cz, R * 1.02, 0.6, g + 4.4, g + 6.0, 24, (bid, N_PAVILION, g, g + h, g, 2.7))
    gen_water_tower._band(L, cx, cz, 1.0, 1.0, g + 0.7, g + 3.6, 12, (bid, N_PAVILION, g, g + h, g, 2.8))
    for k in range(36):
        a = 2 * math.pi * k / 36
        for rr in (R * 0.82, R * 0.62):
            x, z = cx + math.cos(a + rr) * rr, cz + math.sin(a + rr) * rr
            lines.strip([(x, g + 0.7, z), (x, g + 3.6, z)], (0.035, 1.0, 1.4))   # brass poles (lit cable kind)
    for k in range(48):
        a = 2 * math.pi * k / 48
        lamp((cx + math.cos(a) * R * 1.03, g + 4.0, cz + math.sin(a) * R * 1.03), K2700, 3.0, 0.07, shade=0.0, sprite=True)
        if k % 2 == 0: lamp((cx + math.cos(a) * R * 0.6, g + 5.0, cz + math.sin(a) * R * 0.6), K2700, 2.2, 0.06, shade=0.0, sprite=True)
    lamp((cx, g + 3.0, cz), K2700, 0.0, 0.0, shade=140.0, rng_range=26.0, kind=2, sprite=False)

def building(rng, data, b, sy, roofs):
    L, lines = skyline_lib.near, skyline_lib.lines
    bid = nid()
    poly = b["poly"]
    g = (b.get("gy") if b.get("gy") is not None else sy) - 0.02 + b["min_h"]
    h = max(b["h"], 3.0)
    ty, style, fh, gfh, res = classify(b)
    if b["levels"]: fh = max(2.9, min(4.6, (h - gfh) / max(b["levels"] - 1, 1))) if b["levels"] > 1 else fh
    top = g + h
    s2 = (style + rng.random() * 0.999) / 8
    flat = style != WS_SHED or h > 5
    ph = 0.0 if ty == N_MODERN else (rng.uniform(0.7, 1.2) if style != WS_SHED else 0.4)
    # walls up to the parapet top; crown slot carries the ground-floor (storefront) line
    wall(L, poly, g, top + ph, (bid, ty, g, top, g + gfh, s2))
    inner = offset(poly, -0.35)
    if ph > 0:
        wall(L, inner, top, top + ph, (bid, ty, g, top, g + gfh, s2), inward=True)
        ring_cap(L, offset(poly, 0.05), offset(inner, -0.05), top + ph + 0.12, (bid, N_STONE, g, top + ph, top, 0.3))
        wall(L, offset(poly, 0.05), top + ph - 0.02, top + ph + 0.12, (bid, N_STONE, g, top + ph + 0.12, top, 0.3))
        wall(L, offset(inner, -0.05), top + ph - 0.02, top + ph + 0.12, (bid, N_STONE, g, top + ph + 0.12, top, 0.3), inward=True)
    cap(L, inner if ph > 0 else poly, top, (bid, N_TAR if ty != N_MODERN else N_TAR, g, top, top, rng.random()))
    # cornice on warehouses and lofts
    if ty == N_BRICK and style in (WS_ARCHED, WS_SASH):
        cornice(L, poly, top - 1.1, top - 0.45, bid, g, rng.random(), "brick" if style == WS_ARCHED or rng.random() < 0.5 else "metal")
    # street facades: canopies, wall lamps, fire escapes
    edges = street_edges(data, poly)
    lamps_here = 0
    for (a, bb, n, d, el) in edges:
        if d is None or el < 5: continue
        if ty in (N_BRICK, N_CONCRETE) and style != WS_SHED and rng.random() < 0.45 and el > 8:
            u0 = rng.uniform(0.1, 0.5); u1 = min(1.0, u0 + rng.uniform(6, 14) / el)
            pa = (a[0] + (bb[0] - a[0]) * u0, a[1] + (bb[1] - a[1]) * u0); pb = (a[0] + (bb[0] - a[0]) * u1, a[1] + (bb[1] - a[1]) * u1)
            canopy(L, lines, pa, pb, n, g + gfh - 0.5, 1.6, bid, g)
            mid = ((pa[0] + pb[0]) / 2 + n[0] * 0.8, (pa[1] + pb[1]) / 2 + n[1] * 0.8)
            lamp((mid[0], g + gfh - 0.7, mid[1]), K2700 if rng.random() < 0.6 else K3000, 6.0, 0.12, shade=10.0, rng_range=12.0, kind=1)
        k = rng.uniform(3, 7)
        while k < el - 2 and lamps_here < 4:
            if rng.random() < 0.55:
                t = k / el
                p = (a[0] + (bb[0] - a[0]) * t, a[1] + (bb[1] - a[1]) * t)
                wall_lamp(L, lines, p, n, g + min(gfh - 0.9, 3.6), bid, K2700 if rng.random() < 0.7 else K3000)
                lamps_here += 1
            k += rng.uniform(7, 14)
        if ty == N_BRICK and h > 11 and rng.random() < (0.65 if res else 0.35):
            fire_escape(L, lines, a, bb, n, g, top, fh, bid, gfh)
    roofs.append((b, inner if ph > 0 else offset(poly, -0.2), top, g, bid, ty, style, res))
    return bid

# ---------------------------------------------------------------- lamp table -> GLSL (GENERATED block in skyline_near.js)
JS = os.path.join(ROOT, "src/world/skyline_near.js")
def write_lamps(maxn=128, cam=(-0.75, 1.42, 0.35)):
    """Keep the lamps that matter most to the window view and write them as GLSL constants."""
    ls = [l for l in LAMPS if l["i"] > 0]
    def imp(l):
        d = math.dist(l["p"], cam)
        behind = 0.25 if l["p"][2] > 8.0 else 1.0
        return behind * l["i"] * l["r"] / (d + 15.0) ** 2
    ls = sorted(ls, key=imp, reverse=True)[:maxn]
    lines_ = ["// BEGIN GENERATED LAMPS (gen_dumbo_blocks.write_lamps; do not edit by hand)",
              f"export const NEAR_LAMP_COUNT = {len(ls)};",
              "export const NEAR_LAMPS = /* glsl */ `"]
    if ls:
        lines_.append(f"const int NL = {len(ls)};")
        lines_.append("const vec4 LP[NL] = vec4[NL](" + ",".join(f"vec4({l['p'][0]:.2f},{l['p'][1]:.2f},{l['p'][2]:.2f},{l['r']:.1f})" for l in ls) + ");")
        lines_.append("const vec4 LC[NL] = vec4[NL](" + ",".join(f"vec4({l['c'][0] * l['i']:.3f},{l['c'][1] * l['i']:.3f},{l['c'][2] * l['i']:.3f},{float(l['k']):.0f})" for l in ls) + ");")
    else:
        lines_.append("const int NL = 1;\nconst vec4 LP[1] = vec4[1](vec4(0.,-1000.,0.,1.));\nconst vec4 LC[1] = vec4[1](vec4(0.));")
    lines_.append("`;")
    lines_.append("// END GENERATED LAMPS")
    block = "\n".join(lines_)
    src = open(JS).read()
    a = src.find("// BEGIN GENERATED LAMPS"); b = src.find("// END GENERATED LAMPS")
    if a >= 0 and b >= 0:
        src = src[:a] + block + src[b + len("// END GENERATED LAMPS"):]
    else:
        raise SystemExit("skyline_near.js has no GENERATED LAMPS markers")
    open(JS, "w").write(src)
    print(f"near lamps: {len(LAMPS)} registered, {len(ls)} written to skyline_near.js")

# ---------------------------------------------------------------- compose the whole near field
def build(rng, data=None, geo=None, streets=True, rooftops=True, lamps=True, **kw):
    """Compose the whole near field into skyline_lib (the lead's skyline_build.py calls build(rng))."""
    data = data or Data(geo or load_geo())
    sy = data.geo["street_y"]
    roofs = []
    for b in sorted(data.buildings, key=lambda b: b["id"]):
        if "carousel" in (b["name"] or "").lower():
            carousel(rng, skyline_lib.near, skyline_lib.lines, b, sy); continue
        building(rng, data, b, sy, roofs)
    if rooftops:
        for (b, roof, top, g, bid, ty, style, res) in roofs:
            if top - g < 4.5: continue
            dist = math.hypot(*roof[0])
            tank = None
            if ty in (N_BRICK, N_CONCRETE) and top - g > 12 and rng.random() < (0.45 if ty == N_BRICK else 0.3): tank = True
            gen_rooftop_clutter.scatter(rng, skyline_lib.near, skyline_lib.lines, offset(roof, -0.4), top, g, bid,
                                      density=2.2 if dist < 60 else (1.0 if dist < 140 else 0.3), water_tank=tank, deck_p=0.45 if res else 0.1, residential=res)
    st = gen_dumbo_streets.build(rng, data) if streets else None
    if lamps: write_lamps()
    return data

def export(out):
    # skyline_lib.pts_object cannot write an empty point layer: park one inert point far below the scene
    if not skyline_lib.traffic.P: skyline_lib.traffic.add((0.0, -5000.0, 0.0), _TDIR=(0.0, 0.0, 0.0), _TP=(0.0, 0.0, 0.0))
    if not skyline_lib.lights.P: skyline_lib.light((0.0, -5000.0, 0.0), (0, 0, 0), 0.0, 0.0)
    skyline_lib.export_all(out)

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    def arg(k, d=None): return argv[argv.index(k) + 1] if k in argv else d
    if "--fetch" in argv: fetch(force=True)
    over = {"lat": num(arg("--lat")), "lon": num(arg("--lon")), "bearing": num(arg("--bearing")), "street_y": num(arg("--street-y"))}
    geo = load_geo(over)
    rng = random.Random(int(arg("--seed", "5")))
    skyline_lib.R = random.Random(int(arg("--seed", "5")) + 1)
    data = build(rng, geo=geo)
    out = os.path.join(ROOT, arg("--out", "assets/build/near.glb"))
    if arg("--dump"):   # debug: triangles as (type, x0,z0, x1,z1, x2,z2, ymax) for a top-down map
        T = skyline_lib.near
        rows = []
        for f in T.F:
            pts = [T.P[i] for i in f]
            rows.append([int(T.I1[f[0]][1])] + [round(c, 2) for p in pts[:4] for c in (p[0], p[2])] + [round(max(p[1] for p in pts), 2)])
        json.dump({"tris": rows, "lamps": [l["p"] for l in LAMPS]}, open(arg("--dump"), "w"))
    export(out)
    nt = sum(len(f) - 2 for f in skyline_lib.near.F)
    print(f"NEAR geo={geo} host={data.host and data.host['name']} buildings={len(data.buildings)} tris={nt} lines={len(skyline_lib.lines.E)} lights={len(skyline_lib.lights.P)} -> {out}")
