"""Shared data + geometry helpers for the DUMBO near field (owner: skyline near-field unit).

Pure Python (no bpy), so it can be imported by the gen_* generators and tested outside Blender.

Data sources, in order of preference:
  1. assets/data/skyline/footprints.json + tools/skyline/geo.json (data unit, when committed)
  2. assets/src/skyline_near/osm_a.json, osm_b.json: OpenStreetMap extracts (ODbL), fetched by
     `python3 tools/blender/gen_dumbo_common.py --fetch` (or `gen_dumbo_blocks.py -- --fetch`).

World frame (docs/skyline/BRIEF.md): metres, +Y up, the window looks toward -Z, which is the compass bearing
`bearing` from geo.json. The anchor (window) is the world origin in x/z. The street is at y = street_y.
"""
import json, math, os, random, sys, urllib.request, urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# ---------------------------------------------------------------- near-field type ids (50-69), shared with src/world/skyline_near.js
N_BRICK, N_TAR, N_SHEET, N_CEDAR, N_IRON, N_STONE, N_LIT, N_ASPHALT, N_COBBLE, N_SIDEWALK = 50, 51, 52, 53, 54, 55, 56, 57, 58, 59
N_LAWN, N_PAVING, N_CONCRETE, N_MODERN, N_DECK, N_FOLIAGE, N_PAVILION, N_BULKHEAD, N_LAMP, N_DOOR = 60, 61, 62, 63, 64, 65, 66, 67, 68, 69

# facade window styles (packed into the seed attribute as (style + r) / 8, see skyline_near.js)
WS_ARCHED, WS_SASH, WS_STEEL, WS_MODERN, WS_SHED = 0, 1, 2, 3, 4

# The near unit's recommended anchor (Empire Stores, NW corner of the north facade, 4th floor); see docs/facts/skyline_near.json.
DEFAULT_GEO = {"lat": 40.70386, "lon": -73.99238, "bearing": 315.0, "street_y": -12.9, "river_y": -14.6}

def _find(d, keys, path=""):
    """Find the first numeric value in a nested dict whose key path contains every word in `keys`."""
    if isinstance(d, dict):
        for k, v in d.items():
            p = (path + "." + k).lower()
            if isinstance(v, (int, float)) and all(w in p for w in keys): return float(v)
            r = _find(v, keys, p)
            if r is not None: return r
    return None

def load_geo(override=None):
    g = dict(DEFAULT_GEO)
    p = os.path.join(ROOT, "tools/skyline/geo.json")
    if os.path.exists(p):
        d = json.load(open(p))
        a = d.get("anchor", {})
        g.update({"lat": a.get("lat", g["lat"]), "lon": a.get("lon", g["lon"]), "bearing": d.get("bearing_neg_z_deg", g["bearing"]),
                  "street_y": d.get("street_y", g["street_y"]), "river_y": d.get("river", {}).get("y", g["river_y"])})
        pr = d.get("projection", {})
        if "m_per_deg_lat" in pr: g["m_lat"], g["m_lon"] = pr["m_per_deg_lat"], pr["m_per_deg_lon"]
        g["source"] = "tools/skyline/geo.json"
    else:
        g["source"] = "near-unit default (geo.json not yet committed)"
    if override: g.update({k: v for k, v in override.items() if v is not None})
    return g

class Proj:
    def __init__(s, geo):
        s.lat0, s.lon0 = geo["lat"], geo["lon"]
        b = math.radians(geo["bearing"])
        s.fx, s.fy = math.sin(b), math.cos(b)        # forward (east, north)
        s.rx, s.ry = math.cos(b), -math.sin(b)       # right
        s.k = geo.get("m_lon", math.cos(math.radians(s.lat0)) * 111320.0)
        s.kl = geo.get("m_lat", 110574.0)
    def __call__(s, lat, lon):
        e = (lon - s.lon0) * s.k; n = (lat - s.lat0) * s.kl
        return (e * s.rx + n * s.ry, -(e * s.fx + n * s.fy))

# ---------------------------------------------------------------- OSM fetch
OVERPASS = ["https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass.private.coffee/api/interpreter", "https://overpass-api.de/api/interpreter"]
BBOX = "40.6975,-74.0010,40.7095,-73.9820"
QA = ('[out:json][timeout:90];(way["building"]({b});relation["building"]({b});way["highway"]({b});way["leisure"="park"]({b});'
      'way["man_made"="pier"]({b});node["highway"="street_lamp"]({b}););out body;>;out skel qt;')
QB = ('[out:json][timeout:90];(way["natural"="coastline"](40.695,-74.006,40.712,-73.978);node["natural"="tree"]({b});way["landuse"="grass"]({b});'
      'way["leisure"]({b});way["man_made"]({b});way["barrier"]({b});way["railway"]({b});way["natural"="water"]({b});node["amenity"="bench"]({b}););out body;>;out skel qt;')

NEAR_OSM = os.path.join(ROOT, "assets/data/skyline/near_osm.json")
KEEP_KEYS = ("building", "building:levels", "height", "min_height", "name", "addr:housenumber", "addr:street", "start_date", "highway", "surface", "width",
             "footway", "bridge", "tunnel", "layer", "natural", "railway", "barrier", "leisure", "landuse", "man_made", "amenity", "type", "bridge:structure")

QC = ('[out:json][timeout:90];(relation["leisure"]({b});relation["landuse"]({b});way["landuse"]({b});way["natural"~"scrub|wood|sand|beach|wetland|grassland"]({b});'
      'way["amenity"="parking"]({b}););out body;>;out skel qt;')

def compact():
    """Reduce the raw Overpass extracts to the committed offline file (only the features and tags the near field uses)."""
    els = []
    for name in ("osm_a.json", "osm_b.json", "osm_c.json"):
        f = os.path.join(ROOT, "assets/src/skyline_near", name)
        if os.path.exists(f): els += json.load(open(f))["elements"]
    ways, rels, pts, need = {}, {}, {}, set()
    def tags(e): return {k: v for k, v in (e.get("tags") or {}).items() if k in KEEP_KEYS}
    for e in els:
        t = tags(e)
        if e["type"] == "relation" and t:
            rels[e["id"]] = {"type": "relation", "id": e["id"], "tags": t, "members": [{"type": m["type"], "ref": m["ref"], "role": m["role"]} for m in e["members"] if m["type"] == "way"]}
    for r in rels.values():
        for m in r["members"]: need.add(m["ref"])
    for e in els:
        if e["type"] == "way":
            t = tags(e)
            if (t or e["id"] in need) and e.get("nodes"):
                w = ways.setdefault(e["id"], {"type": "way", "id": e["id"], "nodes": e["nodes"], "tags": {}})
                if t: w["tags"] = t
        elif e["type"] == "node" and tags(e):
            pts[e["id"]] = {"type": "node", "id": e["id"], "lat": round(e["lat"], 7), "lon": round(e["lon"], 7), "tags": tags(e)}
    used = {n for w in ways.values() for n in w["nodes"]}
    nodes = {e["id"]: {"type": "node", "id": e["id"], "lat": round(e["lat"], 7), "lon": round(e["lon"], 7)} for e in els if e["type"] == "node" and "lat" in e and e["id"] in used and e["id"] not in pts}
    out = {"_doc": "Compact OpenStreetMap extract for the DUMBO near field (c) OpenStreetMap contributors, ODbL 1.0. Built by gen_dumbo_common.py --fetch/--compact from Overpass; read by gen_dumbo_common.Data.",
           "elements": list(nodes.values()) + list(pts.values()) + list(ways.values()) + list(rels.values())}
    os.makedirs(os.path.dirname(NEAR_OSM), exist_ok=True)
    json.dump(out, open(NEAR_OSM, "w"), separators=(",", ":"))
    print("wrote", NEAR_OSM, os.path.getsize(NEAR_OSM), "bytes,", len(out["elements"]), "elements")

def fetch(force=False):
    d = os.path.join(ROOT, "assets/src/skyline_near"); os.makedirs(d, exist_ok=True)
    for name, q in (("osm_a.json", QA), ("osm_b.json", QB), ("osm_c.json", QC)):
        f = os.path.join(d, name)
        if os.path.exists(f) and not force: continue
        body = urllib.parse.urlencode({"data": q.format(b=BBOX)}).encode()
        for url in OVERPASS:
            try:
                data = urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=180).read()
                if data[:1] == b"{" and len(data) > 10000:
                    open(f, "wb").write(data); print("fetched", name, len(data), "from", url); break
            except Exception as ex:
                print("overpass", url, ex)
        else:
            raise SystemExit("could not fetch " + name)

# ---------------------------------------------------------------- polygon helpers
def area(poly):
    a = 0.0
    for i in range(len(poly)):
        x0, z0 = poly[i]; x1, z1 = poly[(i + 1) % len(poly)]
        a += x0 * z1 - x1 * z0
    return a / 2

def ccw(poly):
    """Counter-clockwise in (x, z) maths orientation (positive signed area)."""
    return poly if area(poly) > 0 else poly[::-1]

def dedupe(poly, eps=0.25):
    out = []
    for p in poly:
        if not out or math.dist(p, out[-1]) > eps: out.append(p)
    if len(out) > 2 and math.dist(out[0], out[-1]) < eps: out.pop()
    # drop near-collinear points
    changed = True
    while changed and len(out) > 3:
        changed = False
        for i in range(len(out)):
            a, b, c = out[i - 1], out[i], out[(i + 1) % len(out)]
            cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if abs(cr) < 0.02 * max(math.dist(a, b), 0.01) * max(math.dist(b, c), 0.01) ** 0 and abs(cr) < 0.05:
                out.pop(i); changed = True; break
    return out

def inside(p, poly):
    x, y = p; c = False
    for i in range(len(poly)):
        x0, y0 = poly[i]; x1, y1 = poly[i - 1]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: c = not c
    return c

def offset(poly, d):
    """Offset a CCW polygon outward by d (negative = inward), mitred, with a miter limit."""
    poly = ccw(poly); n = len(poly); out = []
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        def nrm(a, b):
            dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz) or 1.0
            return (dz / L, -dx / L)          # outward for CCW
        n0, n1 = nrm(p0, p1), nrm(p1, p2)
        mx, mz = n0[0] + n1[0], n0[1] + n1[1]; ml = math.hypot(mx, mz)
        if ml < 1e-6: mx, mz, ml = n1[0], n1[1], 1.0
        mx, mz = mx / ml, mz / ml
        cosh = max(mx * n1[0] + mz * n1[1], 0.35)
        out.append((p1[0] + mx * d / cosh, p1[1] + mz * d / cosh))
    return out

def triangulate(poly):
    """Ear clipping for a simple polygon. Returns index triples into poly (CCW in x/z)."""
    pts = list(poly); n = len(pts)
    if n < 3: return []
    idx = list(range(n))
    if area(pts) < 0: idx.reverse()
    tris = []
    def is_ear(i0, i1, i2):
        a, b, c = pts[i0], pts[i1], pts[i2]
        if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) <= 1e-9: return False
        for j in idx:
            if j in (i0, i1, i2): continue
            p = pts[j]
            d1 = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
            d2 = (c[0] - b[0]) * (p[1] - b[1]) - (c[1] - b[1]) * (p[0] - b[0])
            d3 = (a[0] - c[0]) * (p[1] - c[1]) - (a[1] - c[1]) * (p[0] - c[0])
            if d1 >= 0 and d2 >= 0 and d3 >= 0: return False
        return True
    guard = 0
    while len(idx) > 3 and guard < 20000:
        guard += 1
        m = len(idx)
        for k in range(m):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]
            if is_ear(i0, i1, i2):
                tris.append((i0, i1, i2)); idx.pop(k); break
        else:
            # degenerate: fall back to a fan
            for k in range(1, len(idx) - 1): tris.append((idx[0], idx[k], idx[k + 1]))
            return tris
    tris.append(tuple(idx))
    return tris

def clip_poly(poly, x0, x1, z0, z1):
    """Sutherland-Hodgman clip of a polygon to an axis-aligned rectangle."""
    def clip(pts, inside_f, inter):
        out = []
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            ia, ib = inside_f(a), inside_f(b)
            if ib:
                if not ia: out.append(inter(a, b))
                out.append(b)
            elif ia: out.append(inter(a, b))
        return out
    def ix(xc):
        return lambda a, b: (xc, a[1] + (b[1] - a[1]) * (xc - a[0]) / ((b[0] - a[0]) or 1e-9))
    def iz(zc):
        return lambda a, b: (a[0] + (b[0] - a[0]) * (zc - a[1]) / ((b[1] - a[1]) or 1e-9), zc)
    p = poly
    for f, it in ((lambda q: q[0] >= x0, ix(x0)), (lambda q: q[0] <= x1, ix(x1)), (lambda q: q[1] >= z0, iz(z0)), (lambda q: q[1] <= z1, iz(z1))):
        if not p: break
        p = clip(p, f, it)
    return p

def seg_dist(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz
    t = 0.0 if L2 < 1e-9 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / L2))
    return math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t)

# ---------------------------------------------------------------- geometry emitters (write into a skyline_lib.Tris layer)
def wall(L, poly, y0, y1, inf, inward=False, u0=0.0, ytop=None):
    """Vertical faces along a closed polygon. Outward-facing unless inward=True. u = metres along the wall,
    v = y - ground (inf[2]). ytop: optional per-vertex top heights. Returns the end u."""
    bid, ty, g, top, crown, s2 = inf
    p = ccw(poly)
    yt = ytop if ytop is not None else [y1] * len(p)
    if ytop is not None and area(poly) < 0: yt = yt[::-1]
    if not inward: p = p[::-1]; yt = yt[::-1]
    u = u0
    n = len(p)
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        el = math.dist(a, b)
        if el < 1e-3: continue
        ya, yb = yt[i], yt[(i + 1) % n]
        L.poly([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], yb, b[1]), (a[0], ya, a[1])],
               [(u, y0 - g), (u + el, y0 - g), (u + el, yb - g), (u, ya - g)], (bid, float(ty), g), (top, crown, s2))
        u += el
    return u

def cap(L, poly, y, inf, down=False):
    """Horizontal polygon (ear-clipped). Up-facing unless down=True. uv = world (x, z)."""
    bid, ty, g, top, crown, s2 = inf
    p = ccw(poly)
    for (i, j, k) in triangulate(p):
        tri = [p[i], p[k], p[j]] if not down else [p[i], p[j], p[k]]
        L.poly([(q[0], y, q[1]) for q in tri], [(q[0], q[1]) for q in tri], (bid, float(ty), g), (top, crown, s2))

def ring_cap(L, outer, inner, y, inf):
    """Up-facing band between two polygons with matching vertex counts (e.g. parapet coping)."""
    bid, ty, g, top, crown, s2 = inf
    o = ccw(outer); i_ = ccw(inner); n = len(o)
    for k in range(n):
        a, b, c, d = o[k], o[(k + 1) % n], i_[(k + 1) % n], i_[k]
        L.poly([(a[0], y, a[1]), (d[0], y, d[1]), (c[0], y, c[1]), (b[0], y, b[1])], [(a[0], a[1]), (d[0], d[1]), (c[0], c[1]), (b[0], b[1])], (bid, float(ty), g), (top, crown, s2))

def rect_pts(cx, cz, w, d, rot=0.0):
    c, s_ = math.cos(rot), math.sin(rot)
    return [(cx + x * c - z * s_, cz + x * s_ + z * c) for x, z in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]

def box(L, cx, cz, w, d, y0, y1, inf, rot=0.0, top=True, bottom=False, top_inf=None):
    pts = rect_pts(cx, cz, w, d, rot)
    wall(L, pts, y0, y1, inf)
    if top: cap(L, pts, y1, top_inf or inf)
    if bottom: cap(L, pts, y0, inf, down=True)
    return pts

# ---------------------------------------------------------------- OSM -> projected features
ROAD_W = {"motorway": 11, "trunk": 10, "primary": 11, "secondary": 10, "tertiary": 9.5, "residential": 8.5, "unclassified": 8, "service": 5,
          "living_street": 6, "pedestrian": 6, "footway": 2.2, "cycleway": 2.4, "path": 2.0, "steps": 2.0}
SKIP_BUILDINGS = {317352033, 317352708}   # Brooklyn / Manhattan Bridge tower footprints tagged as buildings: the bridges unit owns them

def num(v, default=None):
    if v is None: return default
    try: return float(str(v).split()[0].replace(",", "."))
    except (ValueError, IndexError): return default

class Data:
    def __init__(s, geo, radius=480.0, cone=82.0):
        s.geo = geo; s.P = Proj(geo); s.R = radius; s.cone = cone
        if os.path.exists(NEAR_OSM):          # committed offline extract (default)
            els = json.load(open(NEAR_OSM))["elements"]
        else:
            fetch(); compact()
            els = json.load(open(NEAR_OSM))["elements"]
        s.nodes = {e["id"]: (e["lat"], e["lon"]) for e in els if e["type"] == "node" and "lat" in e}
        s.ways = {}
        for e in els:
            if e["type"] == "way":
                w = s.ways.setdefault(e["id"], {"id": e["id"], "nodes": e.get("nodes", []), "tags": {}})
                if e.get("tags"): w["tags"] = e["tags"]
                if e.get("nodes"): w["nodes"] = e["nodes"]
        s.rels = [e for e in els if e["type"] == "relation"]
        s.point_tags = [e for e in els if e["type"] == "node" and e.get("tags")]
        s._parse()

    def xy(s, nid):
        return s.P(*s.nodes[nid])

    def keep(s, pts, pad=0.0):
        """Any point within radius and inside the forward cone (or within 60 m of the anchor)."""
        for (x, z) in pts:
            r = math.hypot(x, z)
            if r < 60 + pad: return True
            if r < s.R + pad and abs(math.degrees(math.atan2(x, -z))) < s.cone: return True
        return False

    def _parse(s):
        s.buildings = []; s.roads = []; s.areas = []; s.coast = []; s.rails = []; s.barriers = []
        seen = set()
        def add_building(wid, tags, nodes, holes=()):
            pts = dedupe([s.xy(n) for n in nodes if n in s.nodes])
            if len(pts) < 3 or not s.keep(pts, 20): return
            h = num(tags.get("height")); lv = num(tags.get("building:levels"))
            if h is None: h = (lv or 3) * 3.7
            s.buildings.append({"id": wid, "poly": ccw(pts), "h": h, "levels": lv, "min_h": num(tags.get("min_height"), 0.0),
                                "name": tags.get("name", ""), "tags": tags, "holes": holes})
        for r in s.rels:
            t = r.get("tags", {})
            if "building" in t:
                for m in r["members"]:
                    if m["role"] == "outer" and m["ref"] in s.ways:
                        seen.add(m["ref"]); add_building(r["id"], t, s.ways[m["ref"]]["nodes"])
                    elif m["role"] == "inner": seen.add(m["ref"])
        for w in s.ways.values():
            t = w["tags"]
            if not t: continue
            if "building" in t and w["id"] not in seen and w["id"] not in SKIP_BUILDINGS and t.get("building") not in ("bridge", "roof"):
                if t.get("man_made") == "bridge" or t.get("bridge:structure"): continue
                add_building(w["id"], t, w["nodes"]); continue
            pts = [s.xy(n) for n in w["nodes"] if n in s.nodes]
            if len(pts) < 2: continue
            if "highway" in t:
                hw = t["highway"]
                if hw in ("motorway", "motorway_link", "trunk_link") or t.get("bridge") == "yes" or t.get("tunnel") == "yes" or num(t.get("layer"), 0) != 0: continue
                if hw not in ROAD_W and not hw.endswith("_link"): continue
                if not s.keep(pts, 30): continue
                wd = num(t.get("width"), ROAD_W.get(hw.replace("_link", ""), 7))
                if hw == "footway" and t.get("footway") == "sidewalk": wd = 3.0
                s.roads.append({"id": w["id"], "pts": pts, "hw": hw, "w": wd, "surface": t.get("surface", "asphalt"), "name": t.get("name", ""),
                                "sidewalk": t.get("footway") == "sidewalk" or hw in ("footway",) and t.get("footway") in ("sidewalk", "crossing")})
            elif t.get("natural") == "coastline":
                s.coast.append(pts)
            elif t.get("railway") in ("abandoned", "disused", "rail") and t.get("tunnel") != "yes":
                if s.keep(pts, 30): s.rails.append(pts)
            elif t.get("barrier") in ("fence", "wall", "retaining_wall") and s.keep(pts, 30):
                s.barriers.append({"pts": pts, "kind": t["barrier"]})
            elif (t.get("leisure") in ("park", "garden", "playground", "pitch", "dog_park") or t.get("landuse") == "grass" or t.get("man_made") == "pier") and pts[0] == pts[-1]:
                poly = dedupe(pts)
                if len(poly) >= 3 and s.keep(poly, 200):
                    kind = "pier" if t.get("man_made") == "pier" else ("grass" if t.get("landuse") == "grass" or t.get("leisure") in ("garden", "dog_park") else t.get("leisure"))
                    s.areas.append({"id": w["id"], "poly": ccw(poly), "kind": kind, "name": t.get("name", ""), "surface": t.get("surface", "")})
        s.trees = []; s.lamps = []; s.benches = []
        for e in s.point_tags:
            t = e["tags"]; p = s.P(e["lat"], e["lon"])
            if not s.keep([p]): continue
            if t.get("natural") == "tree": s.trees.append({"p": p, "tags": t})
            elif t.get("highway") == "street_lamp": s.lamps.append({"p": p, "tags": t})
            elif t.get("amenity") == "bench": s.benches.append({"p": p})
        s._footprints()
        s.host = None
        for b in s.buildings:
            if inside((0.0, -1.5), b["poly"]) or inside((0.0, 2.0), b["poly"]) or min(seg_dist((0, 0), b["poly"][i - 1], b["poly"][i]) for i in range(len(b["poly"]))) < 2.5:
                s.host = b
        if s.host: s.buildings = [b for b in s.buildings if b["id"] != s.host["id"]]

    def _footprints(s):
        """Prefer the data unit's NYC footprints (heights, ground y, era, material, PLUTO class) for building masses;
        keep OSM buildings that no footprint covers (e.g. park pavilions), and carry OSM names over."""
        f = os.path.join(ROOT, "assets/data/skyline/footprints.json")
        s.footprint_source = "osm"
        if not os.path.exists(f) or s.geo.get("source") != "tools/skyline/geo.json": return
        d = json.load(open(f))
        fb = []
        for b in d.get("buildings", []):
            if b.get("side") != "bk" or b.get("d", 1e9) > s.R + 40: continue
            poly = dedupe([tuple(p) for p in b["poly"]])
            if len(poly) < 3 or not s.keep(poly, 20): continue
            # accept footprints.json v1 (h, gy, floors, mat, yb) and v2 (height, ground_y, levels, material, yearbuilt)
            h = b.get("h", b.get("height"))
            if h is None: continue
            tags = {"building": "yes", "addr": b.get("addr", ""), "era": b.get("era"), "mat": b.get("mat", b.get("material")), "cls": b.get("cls") or "",
                    "hist": b.get("hist") or "", "yb": b.get("yb", b.get("yearbuilt"))}
            fb.append({"id": int(b["id"]) if str(b["id"]).isdigit() else hash(b["id"]) & 0xffffff, "poly": ccw(poly), "h": h, "levels": b.get("floors", b.get("levels")),
                       "min_h": 0.0, "gy": b.get("gy", b.get("ground_y")), "name": b.get("name") or "", "tags": tags, "holes": ()})
        for o in s.buildings:   # OSM names onto the footprints; OSM-only structures kept
            cx = sum(p[0] for p in o["poly"]) / len(o["poly"]); cz = sum(p[1] for p in o["poly"]) / len(o["poly"])
            hit = [b for b in fb if inside((cx, cz), b["poly"])]
            if hit:
                if o["name"] and not hit[0]["name"]: hit[0]["name"] = o["name"]
            else:
                fb.append(o)
        s.buildings = fb
        s.footprint_source = "footprints.json"

    def land_polygon(s, R=None):
        """Land as a polygon: the coastline chain (land on its left) clipped to a box, closed behind the camera."""
        R = R or s.R + 150
        chains = [list(c) for c in s.coast]
        # join chains end-to-start
        joined = True
        while joined and len(chains) > 1:
            joined = False
            for i in range(len(chains)):
                for j in range(len(chains)):
                    if i != j and math.dist(chains[i][-1], chains[j][0]) < 1.0:
                        chains[i] = chains[i] + chains[j][1:]; chains.pop(j); joined = True; break
                if joined: break
        chain = max(chains, key=len) if chains else []
        if not chain: return None
        # sample the chain within the box; land is to the LEFT of the OSM direction, i.e. away from the river
        return chain

    def road_near(s, p, maxd=9.0, cars_only=True):
        best = None
        for r in s.roads:
            if cars_only and r["hw"] in ("footway", "cycleway", "path", "steps", "pedestrian"): continue
            for i in range(len(r["pts"]) - 1):
                d = seg_dist(p, r["pts"][i], r["pts"][i + 1]) - r["w"] / 2
                if d < maxd and (best is None or d < best[0]): best = (d, r)
        return best

    def in_area(p, s=None):
        return None

# ---------------------------------------------------------------- lamps: glow sprites (skyline_lib.lights) + shading list for skyline_near.js
LAMPS = []   # dicts: p (x,y,z), c (linear rgb), i (intensity: irradiance = i / d^2), r (range m), k (kind)
def lamp(p, col, inten, size, shade=None, rng_range=40.0, kind=0, sprite=True, mode=0):
    """Register a light: `inten` drives the sprite (skyline_lib.light), `shade` the surface irradiance (default 2 x inten)."""
    import skyline_lib
    if sprite: skyline_lib.light(p, col, inten, size, mode=mode)
    LAMPS.append({"p": p, "c": col, "i": inten * 2.0 if shade is None else shade, "r": rng_range, "k": kind})

# colour temperatures (linear rgb, normalised to max 1), see docs/facts/skyline_near.json
K2000 = (1.0, 0.42, 0.12)   # HPS
K2200 = (1.0, 0.50, 0.20)   # string lights / candle-ish
K2700 = (1.0, 0.60, 0.32)   # incandescent / warm LED
K3000 = (1.0, 0.76, 0.56)   # NYC DOT LED (reads cool-white against 2700 K interiors)
K4000 = (1.0, 0.84, 0.68)

def area_at(data, p, kinds=("park", "grass", "pier", "playground", "pitch")):
    for a in data.areas:
        if a["kind"] in kinds and inside(p, a["poly"]): return a
    return None

if __name__ == "__main__":
    if "--fetch" in sys.argv: fetch(force="--force" in sys.argv); compact()
    if "--compact" in sys.argv: compact()
    d = Data(load_geo())
    print("geo", d.geo)
    print("host", d.host and (d.host["name"], d.host["h"]))
    print("buildings", len(d.buildings), "roads", len(d.roads), "areas", len(d.areas), "coast", len(d.coast), "trees", len(d.trees), "lamps", len(d.lamps), "rails", len(d.rails), "barriers", len(d.barriers))
    for b in sorted(d.buildings, key=lambda b: math.hypot(*b["poly"][0]))[:25]:
        cx = sum(p[0] for p in b["poly"]) / len(b["poly"]); cz = sum(p[1] for p in b["poly"]) / len(b["poly"])
        print(f"  {b['name'][:28]:28s} h={b['h']:5.1f} x={cx:7.1f} z={cz:7.1f} n={len(b['poly'])}")
