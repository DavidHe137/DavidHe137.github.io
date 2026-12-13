"""Shared helpers for the bridge generators (skyline track, bridges unit).

    gen_bridge_manhattan.py   the Manhattan Bridge (1909): steel towers, 4 cables, 4 stiffening trusses, two decks, subway
    gen_bridge_brooklyn.py    the Brooklyn Bridge (1883): granite towers with twin pointed arches, cables, stays, promenade

Both write into the shared skyline_lib layers (bridge triangles, lines, lights, traffic) plus two extra layers of their own:
    trains        triangles in TRACK space (x = metres behind the train head, y = height above the rail, z = lateral, +right);
                  _INFO = (train id, 88, track id), _INFO2 = (speed m/s, head offset m at t=0, car seed). TEXCOORD_0 = (u along
                  the car in metres, v above the car floor). src/world/skyline_bridge.js moves every vertex along its track.
    train_tracks  GL lines: one strip per track, resampled at a fixed arc-length step; _LW = (track id, step m, track length m).

Run standalone (both bridges): blender -b -P tools/blender/gen_bridge_common.py -- --out assets/build/bridges.glb

World frame (docs/skyline/BRIEF.md): three.js metres, +Y up; the anchor lat/lon is the world origin, world -Z points along
`bearing` (compass degrees). Everything geographic is read from tools/skyline/geo.json when it exists (owned by the data unit),
otherwise from the provisional values in the brief. Lat/lon are projected equirectangularly about the anchor.
Tower and anchorage positions are OpenStreetMap footprint centroids (ODbL, (c) OpenStreetMap contributors), see
docs/facts/skyline_bridges.json.
"""
import bpy, math, random, os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skyline_lib as SL
from skyline_lib import Tris, Lines, Pts, prism, beam, xf, rect, circle, chamfer, signed_area, nid

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

# ---------------------------------------------------------------- type ids 70-89 (shaded by src/world/skyline_bridge.js)
T_MB_STEEL = 70      # Manhattan Bridge painted steel: tower legs, struts, floor beams, viaduct (pale blue-grey)
T_MB_ORN = 71        # Manhattan Bridge tower portal + caps (same paint, lamp-lit from the roadway, finer relief)
T_MB_TRUSS = 72      # stiffening-truss web planes: lattice cut in the shader (discard), u along the truss, v up from bottom chord
T_MB_CABLE = 73      # main cable tubes (u along, v around)
T_MB_DECK = 74       # roadway / walkway tops: wet asphalt, lamp reflections
T_MB_STONE = 75      # granite piers and anchorages (rusticated ashlar, wet)
T_MB_UNDER = 77      # deck undersides, track bed, plate-girder webs in shadow (dark, warm spill from below)
T_PORTAL = 78        # tunnel portals / void (near black)
T_BB_STONE = 80      # Brooklyn Bridge granite towers (floodlit warm), anchorages
T_BB_STEEL = 81      # Brooklyn Bridge steel (tan paint): trusses, floor, stays anchors
T_BB_PROM = 82       # promenade planks (wet wood)
T_BB_DECK = 83       # Brooklyn Bridge roadway tops (wet asphalt)
T_BB_TRUSS = 84      # Brooklyn Bridge truss web planes (lattice cut in the shader)
T_TRAIN = 88         # subway cars (trains layer only)

# line kinds (proposed to the lead: 3, 4 are new; brightness in _LW.z)
LK_DARK, LK_CABLE, LK_SUSP, LK_MB_ROPE, LK_BB_ROPE = 0.0, 1.0, 2.0, 3.0, 4.0

# light colours (linear rgb, from colour temperature, see the facts file)
def kelvin(K):
    """Approximate linear-sRGB colour of a black body at K (normalised so max = 1)."""
    t = K / 100.0
    r = 255 if t <= 66 else 329.7 * (t - 60) ** -0.1332
    g = 99.47 * math.log(t) - 161.1 if t <= 66 else 288.1 * (t - 60) ** -0.0755
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5 * math.log(t - 10) - 305.0)
    c = [max(0.0, min(255.0, v)) / 255.0 for v in (r, g, b)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    m = max(c)
    return tuple(round(v / m, 4) for v in c)

# ---------------------------------------------------------------- args + geo
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default

_GEO_PY = None
def load_geo():
    """World frame from tools/skyline/geo.json via geo.py (data unit). Falls back to the brief's provisional frame with a warning."""
    global _GEO_PY
    g = dict(lat=40.70330, lon=-73.98960, bearing=315.0, street_y=-12.9, river_y=-14.6, mn_ground_y=-12.6, source="brief (provisional)")
    gdir = os.path.join(ROOT, "tools/skyline")
    if os.path.exists(os.path.join(gdir, "geo.py")) and os.path.exists(os.path.join(gdir, "geo.json")):
        try:
            sys.path.insert(0, gdir)
            import geo as _geo
            _GEO_PY = _geo
            d = _geo.GEO
            g.update(lat=d["anchor"]["lat"], lon=d["anchor"]["lon"], bearing=d["bearing_neg_z_deg"], street_y=d["street_y"],
                     river_y=d["river"]["y"], mn_ground_y=d.get("manhattan_ground_y", g["mn_ground_y"]), source="tools/skyline/geo.json")
        except Exception as e:
            print("BRIDGES WARNING: geo.py unusable, using the provisional frame:", e)
    else:
        print("BRIDGES WARNING: tools/skyline/geo.json missing, using the brief's provisional frame")
    if arg("--water-y") is not None: g["river_y"] = float(arg("--water-y"))
    return g

GEO = load_geo()
RE = 6371008.8
def project(lat, lon):
    """lat/lon -> world (x, z), via geo.py when present (equirectangular about the anchor, world -Z along the bearing)."""
    if _GEO_PY is not None: return _GEO_PY.to_world(lat, lon)
    e = math.radians(lon - GEO["lon"]) * math.cos(math.radians(GEO["lat"])) * RE
    n = math.radians(lat - GEO["lat"]) * RE
    b = math.radians(GEO["bearing"])
    return (e * math.cos(b) - n * math.sin(b), -(e * math.sin(b) + n * math.cos(b)))

WY = GEO["river_y"]          # river surface (mean high water is close enough at this scale)

# ---------------------------------------------------------------- bridge-local frame
class Axis:
    """s: metres along the bridge from the Brooklyn tower toward the Manhattan tower; o: lateral, + = right when walking to Manhattan."""
    def __init__(s, A, B):
        s.A = A; s.B = B
        dx, dz = B[0] - A[0], B[1] - A[1]
        s.L = math.hypot(dx, dz)
        s.ax = (dx / s.L, dz / s.L)
        s.px = (-s.ax[1], s.ax[0])
        s.rot = math.atan2(s.ax[1], s.ax[0])
    def pt(s, st, o, y):
        return (s.A[0] + s.ax[0] * st + s.px[0] * o, y, s.A[1] + s.ax[1] * st + s.px[1] * o)
    def xz(s, st, o):
        p = s.pt(st, o, 0); return (p[0], p[2])
    def station(s, x, z):
        return ((x - s.A[0]) * s.ax[0] + (z - s.A[1]) * s.ax[1], (x - s.A[0]) * s.px[0] + (z - s.A[1]) * s.px[1])
    def quad(s, s0, s1, o0, o1):
        """plan rectangle (world xz) spanning stations s0..s1 and offsets o0..o1"""
        return [s.xz(s0, o0), s.xz(s1, o0), s.xz(s1, o1), s.xz(s0, o1)]

def G(info, g):
    """same info with its ground / deck-height slot replaced (the shader lights members from the deck at that height)"""
    return (info[0], info[1], g) + tuple(info[3:])

def rope(pts, w, kind, lit):
    """line strip with a per-vertex lamp exposure: lit(p) -> 0..1 (kinds 3/4 read it as _LW.z)"""
    base = len(SL.lines.P)
    for p in pts: SL.lines.P.append(p); SL.lines.W.append((w, kind, max(0.0, min(1.0, lit(p)))))
    for i in range(len(pts) - 1): SL.lines.E.append((base + i, base + i + 1))

def facts_params(prefix):
    """numeric model parameters from docs/facts/skyline_bridges.json (records with "param"/"num"), keyed without the prefix"""
    p = os.path.join(ROOT, "docs/facts/skyline_bridges.json")
    out = {}
    try:
        for r in json.load(open(p)):
            k = r.get("param", "")
            if k.startswith(prefix + "."):
                v = r["num"]
                out[k[len(prefix) + 1:]] = tuple(v) if isinstance(v, list) else v
    except Exception as e:
        print("BRIDGES WARNING: facts file unreadable, using built-in defaults:", e)
    return out

def I(bid, ty, g, top, ref=None, seed=None):
    return (bid, float(ty), g, top, top if ref is None else ref, SL.R.random() if seed is None else seed)

# ---------------------------------------------------------------- geometry helpers
def quadp(L, p0, p1, p2, p3, uv, info):
    """one quad (world points), uv = 4 (u, v) pairs"""
    bid, ty, g, tpy, cy, s2 = info
    L.poly([p0, p1, p2, p3], uv, (bid, ty, g), (tpy, cy, s2))

def box_local(L, ax, s0, s1, o0, o1, y0, y1, info, ytop=None, caps=True):
    """axis-aligned box in bridge space. ytop=(y at s0, y at s1) for sloped tops/bottoms (y0/y1 offsets follow it)."""
    if ytop is None:
        prism(L, ax.quad(s0, s1, o0, o1), y0, y1, info, cap=caps)
        if caps: _bottom(L, ax.quad(s0, s1, o0, o1), y0, info)
        return
    # sloped box: y0/y1 are offsets from a line running ya -> yb
    ya, yb = ytop
    P = lambda st, o, dy: ax.pt(st, o, (ya if st == s0 else yb) + dy)
    lo, hi = y0, y1
    bid, ty, g, tpy, cy, s2 = info
    ln = s1 - s0
    faces = [
        ([P(s0, o0, hi), P(s0, o1, hi), P(s1, o1, hi), P(s1, o0, hi)], [(0, o0), (0, o1), (ln, o1), (ln, o0)]),   # top
        ([P(s0, o0, lo), P(s1, o0, lo), P(s1, o1, lo), P(s0, o1, lo)], [(0, o0), (ln, o0), (ln, o1), (0, o1)]),   # bottom
        ([P(s0, o0, lo), P(s0, o0, hi), P(s1, o0, hi), P(s1, o0, lo)], [(0, lo), (0, hi), (ln, hi), (ln, lo)]),
        ([P(s0, o1, lo), P(s1, o1, lo), P(s1, o1, hi), P(s0, o1, hi)], [(0, lo), (ln, lo), (ln, hi), (0, hi)]),
    ]
    if caps:
        faces.append(([P(s0, o0, lo), P(s0, o1, lo), P(s0, o1, hi), P(s0, o0, hi)], [(o0, lo), (o1, lo), (o1, hi), (o0, hi)]))
        faces.append(([P(s1, o0, lo), P(s1, o0, hi), P(s1, o1, hi), P(s1, o1, lo)], [(o0, lo), (o0, hi), (o1, hi), (o1, lo)]))
    for pts, uv in faces:
        L.poly(pts, [(u, v + 0.0) for u, v in uv], (bid, ty, g), (tpy, cy, s2))

def _bottom(L, poly, y, info):
    bid, ty, g, tpy, cy, s2 = info
    pts = poly if signed_area(poly) > 0 else poly[::-1]
    L.poly([(p[0], y, p[1]) for p in pts], [(p[0], p[1]) for p in pts], (bid, ty, g), (tpy, cy, s2))

def ball(L, cx, cy, cz, r, info, n=12, rings=6):
    """sphere as stacked frusta (finials)"""
    for k in range(rings):
        a0 = -math.pi / 2 + math.pi * k / rings; a1 = a0 + math.pi / rings
        r0, r1 = max(r * math.cos(a0), 0.02), max(r * math.cos(a1), 0.02)
        prism(L, xf(circle(r0, n), cx, cz, 0), cy + r * math.sin(a0), cy + r * math.sin(a1), info, top=xf(circle(r1, n), cx, cz, 0), cap=(k == rings - 1))

def tube(L, pts, r, info, n=8, u0=0.0, caps=False):
    """tube along a 3D polyline (cables). UV = (u along in metres, v around in metres)."""
    bid, ty, g, tpy, cy, s2 = info
    rings = []
    for i, p in enumerate(pts):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, len(pts) - 1)]
        t = [b[k] - a[k] for k in range(3)]; tl = math.sqrt(sum(c * c for c in t)) or 1.0
        t = [c / tl for c in t]
        up = (0.0, 1.0, 0.0)
        sx = [t[1] * up[2] - t[2] * up[1], t[2] * up[0] - t[0] * up[2], t[0] * up[1] - t[1] * up[0]]
        sl = math.sqrt(sum(c * c for c in sx)) or 1.0
        sx = [c / sl for c in sx]
        uy = [sx[1] * t[2] - sx[2] * t[1], sx[2] * t[0] - sx[0] * t[2], sx[0] * t[1] - sx[1] * t[0]]
        ring = []
        for k in range(n):
            a_ = 2 * math.pi * k / n
            c, s_ = math.cos(a_), math.sin(a_)
            ring.append(tuple(p[j] + r * (c * sx[j] + s_ * uy[j]) for j in range(3)))
        rings.append(ring)
    u = u0
    for i in range(len(pts) - 1):
        du = math.dist(pts[i], pts[i + 1])
        for k in range(n):
            k1 = (k + 1) % n
            v0, v1 = 2 * math.pi * r * k / n, 2 * math.pi * r * (k + 1) / n
            L.poly([rings[i][k], rings[i + 1][k], rings[i + 1][k1], rings[i][k1]], [(u, v0), (u + du, v0), (u + du, v1), (u, v1)], (bid, ty, g), (tpy, cy, s2))
        u += du
    return u

def truss_members(L, ax, s_list, y_lo, y_hi, o, info_at, wv=0.45, wd=0.38, depth=0.6, xbrace=False):
    """stiffening-truss web as real members: a vertical at every panel point and a diagonal per panel
    (alternating, Warren-with-verticals; xbrace=True adds the second diagonal). info_at(s) -> info (deck height per panel)."""
    for i, sa in enumerate(s_list):
        Ii = info_at(sa)
        beam(L, ax.pt(sa, o, y_lo(sa)), ax.pt(sa, o, y_hi(sa)), depth, wv, Ii)
        if i + 1 < len(s_list):
            sb = s_list[i + 1]
            if i % 2 == 0 or xbrace: beam(L, ax.pt(sa, o, y_lo(sa)), ax.pt(sb, o, y_hi(sb)), depth * 0.8, wd, Ii)
            if i % 2 == 1 or xbrace: beam(L, ax.pt(sa, o, y_hi(sa)), ax.pt(sb, o, y_lo(sb)), depth * 0.8, wd, Ii)

def plane_strip(L, ax, s_list, y_lo, y_hi, o, info, thick=0.35):
    """vertical web plane along the axis at offset o, between per-station bottom/top heights (truss webs).
    Two faces (o -+ thick/2) so it reads from either side; u = metres along, v = metres above the bottom chord."""
    bid, ty, g, tpy, cy, s2 = info
    for side in (-1, 1):
        oo = o + side * thick / 2
        for i in range(len(s_list) - 1):
            sa, sb = s_list[i], s_list[i + 1]
            ya0, yb0, ya1, yb1 = y_lo(sa), y_lo(sb), y_hi(sa), y_hi(sb)
            ua, ub = sa, sb
            P = [ax.pt(sa, oo, ya0), ax.pt(sb, oo, yb0), ax.pt(sb, oo, yb1), ax.pt(sa, oo, ya1)]
            UV = [(ua, 0.0), (ub, 0.0), (ub, yb1 - yb0), (ua, ya1 - ya0)]
            if side > 0: P = P[::-1]; UV = UV[::-1]
            L.poly(P, UV, (bid, ty, g), (tpy, cy, s2))

def extruded_outline_plane(L, outer, holes, origin, eu, ev, ew, depth, info, uv_ground=0.0, seed_fn=None):
    """Fill a 2D outline (a, b) with holes (Blender 2D curve fill), extrude +-depth/2 along ew and place it in world space at
    origin + a*eu + b*ev + w*ew. eu, ev, ew are world unit vectors. Facade UVs: side faces (w, b), front faces (a, b)."""
    cu = bpy.data.curves.new("tmp_outline", "CURVE")
    cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = depth / 2; cu.resolution_u = 1
    for loop in [outer] + holes:
        sp = cu.splines.new("POLY")
        sp.points.add(len(loop) - 1)
        for i, (a, b) in enumerate(loop): sp.points[i].co = (a, b, 0, 1)
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new("tmp_outline", cu)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    co = [v.co.copy() for v in me.vertices]
    bid, ty, g, tpy, cy, s2 = info
    # handedness: if (eu x ev) . ew < 0 the triangles must be flipped to keep outward normals
    cr = (eu[1] * ev[2] - eu[2] * ev[1], eu[2] * ev[0] - eu[0] * ev[2], eu[0] * ev[1] - eu[1] * ev[0])
    flip = (cr[0] * ew[0] + cr[1] * ew[1] + cr[2] * ew[2]) < 0
    for tri in me.loop_triangles:
        P = []; UV = []
        n = tri.normal
        for vi in tri.vertices:
            a, b, w = co[vi]
            P.append(tuple(origin[k] + a * eu[k] + b * ev[k] + w * ew[k] for k in range(3)))
            if abs(n.z) > 0.7: UV.append((a, b - uv_ground))
            elif abs(n.y) > 0.7 and abs(n.x) < 0.3: UV.append((a, w))
            else: UV.append((w + (a if abs(n.y) > 0.5 else 0.0), b - uv_ground))
        if flip: P = P[::-1]; UV = UV[::-1]
        sd = s2 if seed_fn is None else seed_fn(n, co[tri.vertices[0]])
        L.poly(P, UV, (bid, ty, g), (tpy, cy, sd))
    ob.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)

def axis_outline(L, ax, outer, holes, st, depth, info, seed_fn=None):
    """outline in the bridge's transverse plane (o, y) at station st, extruded along the axis (towers, portals).
    seed_fn(local normal, local vertex) -> value for _INFO2.z (lets the shader tell faces from arch reveals)."""
    o = ax.pt(st, 0, 0)
    eu = (ax.px[0], 0.0, ax.px[1]); ev = (0.0, 1.0, 0.0); ew = (ax.ax[0], 0.0, ax.ax[1])
    extruded_outline_plane(L, outer, holes, (o[0], 0.0, o[2]), eu, ev, ew, depth, info, seed_fn=seed_fn)

def side_outline(L, ax, outer, holes, o, depth, info):
    """outline in the bridge's longitudinal plane (s, y) at lateral offset o, extruded across (arcades, archways, girders)."""
    p = ax.pt(0, o, 0)
    eu = (ax.ax[0], 0.0, ax.ax[1]); ev = (0.0, 1.0, 0.0); ew = (ax.px[0], 0.0, ax.px[1])
    extruded_outline_plane(L, outer, holes, (p[0], 0.0, p[2]), eu, ev, ew, depth, info)

def pointed_arch(a0, a1, y0, apex, spring_frac=0.55, n=10):
    """gothic two-centred arch opening from a0 to a1 (springing at y0 + spring_frac * rise), as a closed outline"""
    w = a1 - a0; spring = y0 + (apex - y0) * spring_frac; rise = apex - spring
    # two-centred: each side is a circular arc of radius R centred on the springing line
    Rr = (rise * rise + (w / 2) ** 2) / w if w > 0 else 1.0
    Rr = max(Rr, w / 2 + 1e-3)
    pts = [(a0, y0), (a1, y0), (a1, spring)]
    cxr = a1 - Rr          # centre of the right-hand arc
    th_end = math.asin(min(1.0, rise / Rr))
    for k in range(1, n):
        th = th_end * k / n
        pts.append((cxr + Rr * math.cos(th), spring + Rr * math.sin(th)))
    pts.append(((a0 + a1) / 2, apex))
    cxl = a0 + Rr
    for k in range(n - 1, 0, -1):
        th = th_end * k / n
        pts.append((cxl - Rr * math.cos(th), spring + Rr * math.sin(th)))
    pts.append((a0, spring))
    return pts

def round_arch(a0, a1, y0, spring, n=12):
    w = a1 - a0; r = w / 2; c = (a0 + a1) / 2
    pts = [(a0, y0), (a1, y0), (a1, spring)]
    for k in range(1, n):
        th = math.pi * k / n
        pts.append((c + r * math.cos(th), spring + r * math.sin(th)))
    pts.append((a0, spring))
    return pts

def seg_arch(a0, a1, y0, spring, rise, n=10):
    """segmental arch (opening), rise above the springing line"""
    w = a1 - a0; c = (a0 + a1) / 2
    Rr = (rise * rise + (w / 2) ** 2) / (2 * rise)
    yc = spring + rise - Rr
    th0 = math.asin((w / 2) / Rr)
    pts = [(a0, y0), (a1, y0), (a1, spring)]
    for k in range(1, n):
        th = th0 - 2 * th0 * k / n
        pts.append((c + Rr * math.sin(th), yc + Rr * math.cos(th)))
    pts.append((a0, spring))
    return pts

def parabola_cable(s0, y0, s1, y1, sag):
    """cable height function between (s0, y0) and (s1, y1) with mid-chord sag (m below the chord)"""
    def f(s):
        t = (s - s0) / (s1 - s0)
        return y0 + (y1 - y0) * t - 4 * sag * t * (1 - t)
    return f

def frange(a, b, step):
    n = max(1, int(round(abs(b - a) / step)))
    return [a + (b - a) * k / n for k in range(n + 1)]

# ---------------------------------------------------------------- lights / traffic helpers
def lamp(p, col, inten, size, mode=0, phase=None, period=2.0):
    SL.light(p, col, inten, size, mode=mode, phase=phase, period=period)

def lane(path, speed, dens, toward_manhattan, rng, kind=None):
    """cars along a 3D polyline: one traffic point per segment per car (skyline_lib traffic contract)"""
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        seg = math.dist(a, b)
        # expected seg / dens cars per segment, in clumps: whole cars plus a Bernoulli remainder (never a forced minimum)
        lam = seg / dens * rng.uniform(0.3, 1.7)
        for _ in range(int(lam) + (1 if rng.random() < lam - int(lam) else 0)):
            SL.traffic.add(a, _TDIR=(b[0] - a[0], b[1] - a[1], b[2] - a[2]), _TP=(speed * rng.uniform(0.8, 1.15), rng.random(), 1.0 if toward_manhattan else 0.0))

# ---------------------------------------------------------------- trains (subway) layer
trains = Tris("trains")
train_tracks = Lines("train_tracks")
TRACK_STEP = 6.0

def resample(path, step):
    cum = [0.0]
    for i in range(1, len(path)): cum.append(cum[-1] + math.dist(path[i - 1], path[i]))
    total = cum[-1]
    out = []; j = 0
    n = max(2, int(total / step) + 1)
    for k in range(n):
        d = min(total, k * step)
        while j < len(path) - 2 and cum[j + 1] < d: j += 1
        t = (d - cum[j]) / max(cum[j + 1] - cum[j], 1e-6)
        out.append(tuple(path[j][c] + (path[j + 1][c] - path[j][c]) * t for c in range(3)))
    return out, (n - 1) * step

def add_track(track_id, path):
    pts, length = resample(path, TRACK_STEP)
    train_tracks.strip(pts, (float(track_id), TRACK_STEP, length))
    return length

def add_train(train_id, track_id, head0, speed, cars, car_len, rng, width=3.05, height=3.66, floor=1.12, b_division=True):
    """one train in track space: head at x = 0, cars trailing toward -x. Body: sides + roof + ends (windows from the shader)."""
    gap = 0.75
    bid = float(train_id)
    for c in range(cars):
        x1 = -c * (car_len + gap); x0 = x1 - car_len
        seed = rng.random()
        info = (bid, float(T_TRAIN), float(track_id), speed, head0, seed)
        hw = width / 2
        y0, y1 = floor - 0.35, floor + height - 1.12   # body from below the floor to the roof (above rail)
        yr = y1 + 0.18
        # sides (u along the car from its front, v above the car floor); +z = right of travel
        for z, flipf in ((hw, False), (-hw, True)):
            P = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
            UV = [(car_len, y0 - floor), (0.0, y0 - floor), (0.0, y1 - floor), (car_len, y1 - floor)]
            if flipf: P = P[::-1]; UV = UV[::-1]
            trains.poly(P, UV, info[:3], info[3:])
        # roof (slightly crowned)
        P = [(x0, y1, -hw), (x0, y1, hw), (x0, yr, 0.0)]
        for (xa, xb) in ((x0, x1),):
            trains.poly([(xa, y1, hw), (xb, y1, hw), (xb, yr, 0.0), (xa, yr, 0.0)], [(car_len, 9.0), (0.0, 9.0), (0.0, 9.5), (car_len, 9.5)], info[:3], info[3:])
            trains.poly([(xa, yr, 0.0), (xb, yr, 0.0), (xb, y1, -hw), (xa, y1, -hw)], [(car_len, 9.5), (0.0, 9.5), (0.0, 9.0), (car_len, 9.0)], info[:3], info[3:])
        # ends (v < -5 marks an end face; u > 0.5 marks the leading end of the train)
        lead = 1.0 if c == 0 else 0.0
        tail = 1.0 if c == cars - 1 else 0.0
        trains.poly([(x1, y0, hw), (x1, y0, -hw), (x1, y1, -hw), (x1, y1, hw)], [(-hw, -10.0), (hw, -10.0), (hw, -10.0 + (y1 - y0)), (-hw, -10.0 + (y1 - y0))], (bid, float(T_TRAIN), float(track_id)), (speed, head0, 2.0 + lead))
        trains.poly([(x0, y0, -hw), (x0, y0, hw), (x0, y1, hw), (x0, y1, -hw)], [(-hw, -10.0), (hw, -10.0), (hw, -10.0 + (y1 - y0)), (-hw, -10.0 + (y1 - y0))], (bid, float(T_TRAIN), float(track_id)), (speed, head0, 4.0 + tail))
        # underframe (dark) and trucks: a box under the floor
        trains.poly([(x0 + 1, 0.25, hw - 0.2), (x1 - 1, 0.25, hw - 0.2), (x1 - 1, y0, hw - 0.2), (x0 + 1, y0, hw - 0.2)], [(car_len, -20.0)] * 4, info[:3], info[3:])
        trains.poly([(x0 + 1, y0, -hw + 0.2), (x1 - 1, y0, -hw + 0.2), (x1 - 1, 0.25, -hw + 0.2), (x0 + 1, 0.25, -hw + 0.2)], [(car_len, -20.0)] * 4, info[:3], info[3:])

def write_hero_lamps(lamps, path="src/world/skyline_bridge_lamps.js"):
    """Write the hero-lamp table (world position, linear colour, intensity) read by skyline_bridge.js for wet GGX glints."""
    rows = ",\n".join(f"\t[{p[0]:.2f}, {p[1]:.2f}, {p[2]:.2f}, {c[0]:.3f}, {c[1]:.3f}, {c[2]:.3f}, {i:.2f}]" for p, c, i in lamps)
    src = ("// GENERATED by tools/blender/gen_bridge_manhattan.py (bridges unit). Do not edit: rebuild the bridges instead.\n"
           "// Lamps around the Manhattan Bridge's Brooklyn tower, world metres (geo frame: " + GEO["source"] + f", bearing {GEO['bearing']}).\n"
           "// Row: x, y, z, r, g, b (linear), intensity (same scale as the lights layer _LP.x).\n"
           f"export const BRIDGE_LAMPS = [\n{rows}\n];\n")
    with open(os.path.join(ROOT, path), "w") as f: f.write(src)

# ---------------------------------------------------------------- export
def export(out, extra_tris=(), extra_lines=()):
    out = os.path.join(ROOT, out)
    SL.export_all(out, extra_tris=[(trains, "SKY_trains")] + list(extra_tris), extra_lines=[(train_tracks, "SKY_train_tracks")] + list(extra_lines))
    print(f"BRIDGES -> {out}: bridge tris~{sum(len(f) - 2 for f in SL.bridge.F)} lines {len(SL.lines.E)} lights {len(SL.lights.P)} "
          f"cars {len(SL.traffic.P)} train tris {sum(len(f) - 2 for f in trains.F)} tracks {len(train_tracks.P)} geo={GEO['source']} bearing={GEO['bearing']} river_y={WY}")

def build_both_and_export(only=None):
    """build the requested bridges (default both) and export --out (default assets/build/bridges.glb)"""
    seed = int(arg("--seed", "11"))
    SL.R = random.Random(seed)
    import gen_bridge_manhattan, gen_bridge_brooklyn
    if only in (None, "manhattan"): gen_bridge_manhattan.build(random.Random(seed))
    if only in (None, "brooklyn"): gen_bridge_brooklyn.build(random.Random(seed + 1))
    export(arg("--out", "assets/build/bridges.glb"))

if __name__ == "__main__":
    # both bridges into one glb
    import gen_bridge_common as C     # the module copy the generators import (not __main__)
    C.build_both_and_export()
