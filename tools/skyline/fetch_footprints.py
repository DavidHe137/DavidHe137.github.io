#!/usr/bin/env python3
"""Fetch + process the real DUMBO window view (SPEC §13): building footprints with heights, shorelines,
piers, the river polygon and the FDR Drive, projected into the skyline world frame (tools/skyline/geo.json).

    python3 tools/skyline/fetch_footprints.py            # download (cached) + process
    python3 tools/skyline/fetch_footprints.py --refresh  # re-download everything
    python3 tools/skyline/fetch_footprints.py --offline  # process cached downloads only

Raw downloads -> assets/src/skyline/ (gitignored).  Output -> assets/data/skyline/footprints.json (committed).
Requires: shapely, numpy (pip install shapely numpy).

Sources
  NYC Building Footprints (5zhs-2jue): polygon, height_roof (ft above ground), ground_elevation (ft NAVD88), construction_year
  NYC MapPLUTO (64uk-42ks): address, numfloors, bldgclass, yearbuilt (joined on mappluto_bbl / base_bbl)
  NYC Planimetric Shoreline (59xk-wagz), Hydrography (pjs3-c3z5), Hydrography Structures (6hbv-tek4: piers, 2800)
  NYC LION / CSCL Centerline (inkn-q76z): FDR Drive
  OpenStreetMap (ODbL): building:part setback tiers for landmarks, New Jersey buildings, missing heights
"""
import argparse, json, math, os, sys, time, urllib.error, urllib.parse, urllib.request
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, LineString, MultiLineString, Point, shape, box
from shapely.ops import unary_union
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from geo import GEO, to_world, from_world, navd_to_y, en_to_world, FT  # noqa: E402

SRC = os.path.join(ROOT, "assets", "src", "skyline")
OUT = os.path.join(ROOT, "assets", "data", "skyline", "footprints.json")
SODA = "https://data.cityofnewyork.us/resource/"
OVERPASS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
            "https://overpass.private.coffee/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
OSMAPI = "https://api.openstreetmap.org/api/0.6/map?bbox="
UA = {"User-Agent": "skyline-data-fetch/1.0 (diorama research script)"}

# ------------------------------------------------------------------ view frustum (world frame)
WIN = GEO["window"]
CAMS = [(x, y, z) for x in WIN["camera_box"]["x"] for y in WIN["camera_box"]["y"] for z in WIN["camera_box"]["z"]]
EYES = [(-0.8, 1.45, 0.35), (-0.3, 1.45, 0.5), (0.3, 1.1, 0.62), (-0.8, 1.6, 0.66), (0.05, 1.06, 0.62)]
MARGIN_DEG = 6.0
R_FAR = 6000.0
R_NEAR = 400.0


def frustum_angles():
    """Azimuth (deg, + = right of -Z) and elevation limits of rays through the window opening from the camera box."""
    gz = WIN["glass_z"]; az = []; el = []
    for cx, cy, cz in CAMS:
        d = cz - gz
        for wx in WIN["opening_x"]:
            az.append(math.degrees(math.atan2(wx - cx, d)))
        for wy in WIN["opening_y"]:
            el.append(math.degrees(math.atan2(wy - cy, d)))
    return min(az) - MARGIN_DEG, max(az) + MARGIN_DEG, min(el) - 2, max(el) + 2


AZ0, AZ1, EL0, EL1 = frustum_angles()
WC = (-0.875, WIN["glass_z"])  # window centre, apex of the wedge


def wedge_world(r=R_FAR, n=48):
    pts = [WC]
    for i in range(n + 1):
        a = math.radians(AZ0 + (AZ1 - AZ0) * i / n)
        pts.append((WC[0] + r * math.sin(a), WC[1] - r * math.cos(a)))
    return Polygon(pts)


def world_poly_to_wkt(p):
    ll = [from_world(x, z) for x, z in p.exterior.coords]
    return "MULTIPOLYGON (((" + ", ".join(f"{lon:.6f} {lat:.6f}" for lat, lon in ll) + ")))"


def world_bbox_ll(p):
    ll = [from_world(x, z) for x, z in p.exterior.coords]
    la = [a for a, _ in ll]; lo = [b for _, b in ll]
    return min(la), min(lo), max(la), max(lo)


# ------------------------------------------------------------------ download helpers (cached)
def get(url, path, refresh=False, offline=False, data=None, timeout=180, tries=3):
    if os.path.exists(path) and not refresh:
        return open(path, "rb").read()
    if offline:
        raise FileNotFoundError(path)
    last = None
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=UA)
            b = urllib.request.urlopen(req, timeout=timeout).read()
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "wb").write(b)
            return b
        except urllib.error.HTTPError as e:
            print("  HTTP", e.code, e.read()[:300]); last = e
            if e.code == 400: break
        except Exception as e:  # noqa: BLE001
            last = e; time.sleep(2 + 3 * k)
    raise last


def soda_paged(ds, where, tag, args, select=None, page=20000):
    rows = []; off = 0; i = 0
    while True:
        q = {"$where": where, "$limit": page, "$offset": off, "$order": ":id"}
        if select: q["$select"] = select
        url = SODA + ds + ".json?" + urllib.parse.urlencode(q)
        b = get(url, os.path.join(SRC, f"{tag}_{i:03d}.json"), args.refresh, args.offline)
        r = json.loads(b); rows += r; i += 1; off += page
        print(f"  {tag} page {i}: {len(r)} rows", flush=True)
        if len(r) < page:
            return rows


def overpass(query, path, args):
    if os.path.exists(path) and not args.refresh:
        return json.load(open(path))
    if args.offline:
        return None
    for u in OVERPASS:
        try:
            b = get(u, path, True, False, data=urllib.parse.urlencode({"data": query}).encode(), timeout=200, tries=1)
            j = json.loads(b); print("  overpass ok:", u); return j
        except Exception as e:  # noqa: BLE001
            print("  overpass failed:", u, str(e)[:80])
            if os.path.exists(path): os.remove(path)
    return None


def osm_api_tile(s, w, n, e, args):
    """OSM API 0.6 /map for a small bbox (fallback when Overpass is down). Returns (nodes, ways, relations)."""
    import xml.etree.ElementTree as ET
    path = os.path.join(SRC, "osm", f"map_{s:.4f}_{w:.4f}_{n:.4f}_{e:.4f}.xml")
    try:
        b = get(OSMAPI + f"{w},{s},{e},{n}", path, args.refresh, args.offline, timeout=120)
        time.sleep(0 if os.path.exists(path) else 1)
    except Exception as ex:  # noqa: BLE001
        print("  osm tile failed", s, w, str(ex)[:80]); return {}, [], []
    try:
        r = ET.fromstring(b)
    except ET.ParseError:
        return {}, [], []
    nodes = {n_.get("id"): (float(n_.get("lat")), float(n_.get("lon"))) for n_ in r.iter("node")}
    ways = []
    for w_ in r.iter("way"):
        t = {x.get("k"): x.get("v") for x in w_.iter("tag")}
        ways.append((w_.get("id"), [nd.get("ref") for nd in w_.iter("nd")], t))
    rels = []
    for r_ in r.iter("relation"):
        t = {x.get("k"): x.get("v") for x in r_.iter("tag")}
        mem = [(m.get("type"), m.get("ref"), m.get("role")) for m in r_.iter("member")]
        rels.append((r_.get("id"), mem, t))
    return nodes, ways, rels


# ------------------------------------------------------------------ landmarks (names + sourced facts live in docs/facts/skyline.json)
LANDMARKS = [
    # name, lat, lon, material override, roof_m (structural/roof, for checks), spire tip m or None
    ("One World Trade Center", 40.71274, -74.01338, "glass_curtain", 417.0, 541.3),
    ("3 World Trade Center", 40.71095, -74.01170, "glass_curtain", 329.0, None),
    ("4 World Trade Center", 40.71030, -74.01200, "glass_curtain", 297.7, None),
    ("7 World Trade Center", 40.71330, -74.01210, "glass_curtain", 228.0, None),
    ("Woolworth Building", 40.71240, -74.00820, "terracotta", 241.4, None),
    ("8 Spruce Street", 40.71070, -74.00550, "stainless_steel", 265.0, None),
    ("Municipal Building", 40.71310, -74.00405, "granite_limestone", 177.0, None),
    ("70 Pine Street", 40.70640, -74.00780, "brick_limestone", None, 290.0),
    ("40 Wall Street", 40.70710, -74.00960, "limestone_brick", None, 283.0),
    ("30 Park Place", 40.71360, -74.00890, "limestone_precast", 285.0, None),
    ("56 Leonard Street", 40.71760, -74.00590, "glass_curtain", 250.0, None),
    ("125 Greenwich Street", 40.70910, -74.01270, "glass_curtain", 278.0, None),
    ("130 William Street", 40.70880, -74.00680, "precast_concrete", 244.0, None),
    ("28 Liberty Street", 40.70770, -74.00890, "glass_aluminium", 248.0, None),
    ("One Manhattan Square", 40.71043, -73.99147, "glass_curtain", None, None),
    ("Two Bridges (247 Cherry Street)", 40.71000, -73.98650, "glass_curtain", None, None),
    ("One Seaport", 40.70580, -74.00470, "glass_curtain", 204.0, None),
    ("Southbridge Towers", 40.70940, -74.00200, "brick", None, None),
    ("Alfred E. Smith Houses", 40.71100, -73.99820, "brick", None, None),
    ("30 Hudson Yards", 40.75360, -74.00100, "glass_curtain", 387.0, None),
    ("35 Hudson Yards", 40.75464, -74.00226, "limestone_glass", None, None),
    ("50 Hudson Yards", 40.75453, -74.00011, "glass_curtain", None, None),
    ("15 Hudson Yards", 40.75340, -74.00292, "glass_curtain", None, None),
    ("Madison Square Park Tower", 40.73997, -73.98742, "glass_curtain", None, None),
    ("Empire State Building", 40.74844, -73.98566, "limestone", 381.0, 443.2),
    ("Clocktower Building (1 Main Street)", 40.70362, -73.99010, "brick_concrete", None, None),
    ("One John Street", 40.70470, -73.98760, "brick_glass", None, None),
    ("Empire Stores", 40.70366, -73.99185, "brick", None, None),
    ("Olympia Dumbo", 40.70200, -73.99060, "glass_curtain", None, None),
    ("Jersey City 99 Hudson", 40.71730, -74.03640, "glass_curtain", 270.0, None),
    ("Goldman Sachs Tower Jersey City", 40.71450, -74.03270, "glass_curtain", 238.0, None),
]

# ------------------------------------------------------------------ classification
def era_of(y):
    if not y or y < 1700: return "unknown"
    if y < 1900: return "pre1900"
    if y < 1940: return "prewar"
    if y < 1980: return "postwar"
    if y < 2000: return "late20c"
    return "contemporary"


def hclass_of(h):
    return "low" if h < 20 else "mid" if h < 60 else "high" if h < 150 else "super" if h < 300 else "supertall"


def material_of(era, hc, bclass, near):
    b = (bclass or " ")[0]
    if era in ("pre1900", "prewar"):
        if hc in ("high", "super"): return "masonry_limestone_brick"
        if b in "EF": return "brick_warehouse"
        return "brick"
    if era == "postwar":
        if hc in ("super", "supertall"): return "glass_aluminium"
        if b in "D" and hc in ("mid", "high"): return "brick_postwar"  # NYCHA / co-op slabs
        if b in "O" : return "glass_aluminium" if hc != "low" else "brick"
        return "brick_postwar" if hc != "low" else "brick"
    if era == "late20c":
        return "glass_curtain" if hc in ("high", "super", "supertall") and b in "OH" else "brick_precast"
    if era == "contemporary":
        return "glass_curtain" if hc in ("high", "super", "supertall") else "glass_metal_panel" if b in "OHR" else "brick_metal_panel"
    return "brick"


# shared schema vocabularies (facades unit proposal, adopted by the lead)
def slug(name):
    import re
    s_ = name.lower().replace("one world trade center", "one_wtc").replace("world trade center", "wtc")
    s_ = re.sub(r"\(.*?\)", "", s_).replace(" street", "").replace(" building", "")
    return re.sub(r"[^a-z0-9]+", "_", s_).strip("_")


def era_shared(yb, h, levels):
    """prewar | deco | postwar | modern | supertall | None"""
    if h >= 300: return "supertall"
    if not yb or yb < 1700: return None
    if 1925 <= yb < 1940 and h >= 60: return "deco"
    if yb < 1940: return "prewar"
    if yb < 1980: return "postwar"
    return "modern"


def class_shared(era_d, era_s, hc, bclass, h, levels, dumbo, tiers):
    """walkup | loft | prewar_office | setback | slab | curtain | resi_tower | supertall | None"""
    b = (bclass or " ")[0]
    if era_s == "supertall": return "supertall"
    if era_s in ("prewar", "deco"):
        if era_s == "deco" or (tiers and h > 100): return "setback"
        if b in "EF" or dumbo or (b in "DRK" and h > 20 and h < 70 and era_d == "pre1900"): return "loft"
        if b in "O" or h >= 60: return "prewar_office"
        return "walkup" if h < 25 else "loft"
    if era_s == "postwar":
        if b in "O" and h >= 40: return "curtain"
        return "slab" if h >= 25 else "walkup"
    if era_s == "modern":
        if b in "O" or (h >= 60 and b not in "DRCS"): return "curtain"
        return "resi_tower" if h >= 50 else "loft" if dumbo else "slab"
    return None


def material_shared(mat):
    """brick | stone | glass | metal | concrete"""
    if mat.startswith("glass"): return "glass"
    if mat in ("stainless_steel",): return "metal"
    if mat.startswith(("terracotta", "granite", "limestone", "masonry")) or mat == "limestone": return "stone"
    if mat in ("precast_concrete", "limestone_precast"): return "concrete"
    return "brick"


# ------------------------------------------------------------------ geometry helpers
def ll_ring_to_world(ring):
    return [to_world(lat, lon) for lon, lat in ring]


def geojson_to_world(g):
    """GeoJSON (lon/lat) -> shapely geometry in world xz."""
    s = shape(g)
    def tw(geom):
        if geom.geom_type == "Polygon":
            return Polygon(ll_ring_to_world(geom.exterior.coords), [ll_ring_to_world(i.coords) for i in geom.interiors])
        if geom.geom_type == "MultiPolygon":
            return MultiPolygon([tw(p) for p in geom.geoms])
        if geom.geom_type == "LineString":
            return LineString(ll_ring_to_world(geom.coords))
        if geom.geom_type == "MultiLineString":
            return MultiLineString([tw(p) for p in geom.geoms])
        raise ValueError(geom.geom_type)
    return tw(s)


def rnd(coords, k=1):
    return [[round(x, k), round(z, k)] for x, z in coords]


def poly_out(p, k=1):
    p = p if p.geom_type == "Polygon" else max(p.geoms, key=lambda g: g.area)
    ext = rnd(list(p.exterior.coords)[:-1], k)
    holes = [rnd(list(i.coords)[:-1], k) for i in p.interiors if Polygon(i).area > 4]
    return ext, holes


def bearing_rel(x, z):
    """Azimuth relative to -Z (deg, + right) and distance from the window centre."""
    dx, dz = x - WC[0], z - WC[1]
    return math.degrees(math.atan2(dx, -dz)), math.hypot(dx, dz)


# ------------------------------------------------------------------ occlusion (horizon buffer per eye)
AZ_STEP = 0.04


def visibility(bldgs, eyes=EYES):
    """bldgs: list of dicts with 'P' (world polygon), 'y0' ground y, 'y1' top y.
    Returns per building (max over eyes): visible solid angle (deg^2) and visible fraction of its silhouette.
    Method: for each eye, per azimuth bin (AZ_STEP deg) find each building's nearest hit distance along the ray, then sweep
    buildings near -> far keeping the running horizon (max elevation angle of roofs so far, starting at the window sill line);
    the part of a building's [base, roof] angular interval above the running horizon and inside the window's elevation range is
    visible.  Bridges and terrain are not occluders (see notes)."""
    nb = len(bldgs)
    vis_sa = np.zeros(nb); tot_sa = np.zeros(nb)
    # pre-extract edges
    edges = []
    for b in bldgs:
        c = np.asarray(b["P"].exterior.coords)
        edges.append((c[:-1], c[1:]))
    for (ex, ey, ez) in eyes:
        nbins = int((AZ1 - AZ0) / AZ_STEP) + 1
        hits = [[] for _ in range(nbins)]  # (dist, idx)
        for i, b in enumerate(bldgs):
            a0, a1 = edges[i]
            ang = np.degrees(np.arctan2(a0[:, 0] - ex, -(a0[:, 1] - ez)))
            lo, hi = ang.min(), ang.max()
            if hi - lo > 180:  # eye inside or wrapping (shouldn't happen in the frontal wedge)
                continue
            k0 = max(0, int(math.floor((lo - AZ0) / AZ_STEP))); k1 = min(nbins - 1, int(math.ceil((hi - AZ0) / AZ_STEP)))
            if k1 < k0: continue
            th = np.radians(AZ0 + AZ_STEP * (np.arange(k0, k1 + 1) + 0.5))
            dxr, dzr = np.sin(th), -np.cos(th)  # ray dirs (n,)
            # ray-segment intersection, vectorised: p + t*d = a + s*(b-a)
            ax = a0[:, 0] - ex; az = a0[:, 1] - ez; bx = a1[:, 0] - a0[:, 0]; bz = a1[:, 1] - a0[:, 1]
            den = dxr[:, None] * bz[None, :] - dzr[:, None] * bx[None, :]
            with np.errstate(divide="ignore", invalid="ignore"):
                t = (ax[None, :] * bz[None, :] - az[None, :] * bx[None, :]) / den
                s = (ax[None, :] * dzr[:, None] - az[None, :] * dxr[:, None]) / den
            ok = (t > 0.3) & (s >= 0) & (s <= 1) & np.isfinite(t)
            t = np.where(ok, t, np.inf)
            dn = t.min(axis=1)
            for j, d in enumerate(dn):
                if np.isfinite(d):
                    hits[k0 + j].append((d, i))
        for k in range(nbins):
            hs = hits[k]
            if not hs: continue
            hs.sort()
            horizon = EL0
            for d, i in hs:
                b = bldgs[i]
                lo = math.degrees(math.atan2(b["y0"] - ey, d)); hi = math.degrees(math.atan2(b["y1"] - ey, d))
                lo_c = max(lo, EL0); hi_c = min(hi, EL1)
                if hi_c > lo_c:
                    tot_sa[i] = max(tot_sa[i], 0)  # placeholder
                full = max(0.0, hi_c - lo_c) * AZ_STEP
                v = max(0.0, hi_c - max(lo_c, horizon)) * AZ_STEP
                b.setdefault("_tot", {}); b["_tot"][(ex, ey, ez)] = b["_tot"].get((ex, ey, ez), 0) + full
                b.setdefault("_vis", {}); b["_vis"][(ex, ey, ez)] = b["_vis"].get((ex, ey, ez), 0) + v
                if hi > horizon: horizon = hi
                if horizon >= EL1: break
    for i, b in enumerate(bldgs):
        vs = b.pop("_vis", {}); ts = b.pop("_tot", {})
        if vs:
            key = max(vs, key=vs.get)
            vis_sa[i] = vs[key]; tot_sa[i] = ts.get(key, 0)
    return vis_sa, tot_sa


# ------------------------------------------------------------------ shoreline side classification
RIVER_AXIS_LL = [(40.6900, -74.0230), (40.6990, -74.0110), (40.7030, -74.0045), (40.7057, -73.9963), (40.7080, -73.9895),
                 (40.7105, -73.9780), (40.7200, -73.9700), (40.7350, -73.9680), (40.7480, -73.9640), (40.7600, -73.9540)]


def side_of_river(x, z, axis):
    """+1 = Manhattan side (left of the axis heading upstream/north), -1 = Brooklyn side."""
    p = Point(x, z); best = None
    for (ax, az), (bx, bz) in zip(axis[:-1], axis[1:]):
        seg = LineString([(ax, az), (bx, bz)]); dd = seg.distance(p)
        if best is None or dd < best[0]:
            cr = (bx - ax) * (z - az) - (bz - az) * (x - ax)
            best = (dd, cr)
    # world: x right, z toward camera; heading north (≈ -z), "left" (west) is -x. cross>0 => left in this handedness
    return 1 if best[1] < 0 else -1


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--min-vis", type=float, default=2e-4, help="min visible solid angle (deg^2) to keep a far building")
    args = ap.parse_args()
    os.makedirs(SRC, exist_ok=True)
    print(f"frustum az {AZ0:.1f}..{AZ1:.1f} deg rel -Z (bearing {(GEO['bearing_neg_z_deg']+AZ0)%360:.1f}..{(GEO['bearing_neg_z_deg']+AZ1)%360:.1f}), el {EL0:.1f}..{EL1:.1f}")
    W = wedge_world()
    NEAR = Point(0, 0).buffer(R_NEAR, 64)
    AREA = W.union(NEAR)
    wkt = world_poly_to_wkt(Polygon(AREA.exterior).simplify(5))
    s_, w_, n_, e_ = world_bbox_ll(Polygon(AREA.exterior))
    print(f"area bbox lat {s_:.4f}..{n_:.4f} lon {w_:.4f}..{e_:.4f}")

    # ---- NYC building footprints
    sel = "bin,doitt_id,base_bbl,mappluto_bbl,construction_year,feature_code,ground_elevation,height_roof,the_geom"
    rows = soda_paged("5zhs-2jue", f"intersects(the_geom,'{wkt}')", "nyc_bldg", args, select=sel)
    print("footprints:", len(rows))
    # ---- PLUTO (attributes)
    pl = soda_paged("64uk-42ks", f"latitude between {s_} and {n_} and longitude between {w_} and {e_}", "pluto", args,
                    select="bbl,address,numfloors,bldgclass,landuse,yearbuilt,yearalter1,histdist,borough")
    pluto = {}
    for r in pl:
        try: pluto[str(int(float(r["bbl"])))] = r
        except (KeyError, ValueError): pass
    print("pluto lots:", len(pluto))

    # ---- OSM: names / heights / tiers (Overpass if alive, else API tiles around landmarks + New Jersey)
    osm_parts = []   # (world polygon, min_h, h, tags)
    osm_bldg = []    # (world polygon, h or None, levels, tags) for NJ + names
    def collect(nodes, ways, rels):
        for wid, refs, t in ways:
            if not ("building" in t or "building:part" in t): continue
            pts = [nodes[r] for r in refs if r in nodes]
            if len(pts) < 4 or refs[0] != refs[-1]: continue
            P = Polygon([to_world(a, b) for a, b in pts]).buffer(0)
            if P.is_empty or P.area < 4: continue
            def num(k):
                v = t.get(k)
                try: return float(str(v).split()[0].replace("m", "")) if v else None
                except ValueError: return None
            h = num("height"); mh = num("min_height") or 0.0; lv = num("building:levels")
            if h is None and lv: h = lv * 3.4
            if "building:part" in t:
                osm_parts.append((P, mh, h, t, wid))
            else:
                osm_bldg.append((P, h, lv, t, wid))
    seen = set()
    def tile(s, w, n, e):
        key = (round(s, 4), round(w, 4))
        if key in seen: return
        seen.add(key); collect(*osm_api_tile(s, w, n, e, args))
    for nm, la, lo, *_ in LANDMARKS:
        tile(la - 0.0012, lo - 0.0016, la + 0.0012, lo + 0.0016)
    # New Jersey waterfront (outside NYC data): tile Jersey City downtown inside the wedge
    for la in np.arange(40.705, 40.735, 0.006):
        for lo in np.arange(-74.050, -74.025, 0.006):
            x, z = to_world(la + 0.003, lo + 0.003)
            if W.contains(Point(x, z)):
                tile(round(la, 4), round(lo, 4), round(la + 0.006, 4), round(lo + 0.006, 4))
    print("osm buildings", len(osm_bldg), "parts", len(osm_parts))

    # ---- assemble buildings
    from shapely.strtree import STRtree
    bl = []
    for r in rows:
        try:
            P = geojson_to_world(r["the_geom"]).buffer(0)
        except Exception:  # noqa: BLE001
            continue
        if P.is_empty or P.area < 6: continue
        if r.get("bin") == GEO["host_building"]["bin"]: continue
        h = float(r.get("height_roof") or 0) * FT
        g = r.get("ground_elevation")
        bbl = str(r.get("mappluto_bbl") or r.get("base_bbl") or "")
        p = pluto.get(bbl, {})
        yb = int(r.get("construction_year") or 0) or int(float(p.get("yearbuilt") or 0) or 0)
        fl = float(p.get("numfloors") or 0)
        src = "nyc"
        if h < 2.5:
            h = (fl * 3.4 + 1.0) if fl else 0
            src = "pluto_floors" if fl else "none"
        bl.append(dict(P=P, h=h, gft=float(g) if g not in (None, "") else None, yb=yb, bin=r.get("bin"), bbl=bbl,
                       addr=p.get("address"), fl=fl, cls=p.get("bldgclass"), hist=p.get("histdist"), hsrc=src,
                       fc=r.get("feature_code"), boro="nyc"))
    # NJ (and any OSM building outside NYC data): add those not overlapping NYC footprints
    tree = STRtree([b["P"] for b in bl])
    for P, h, lv, t, wid in osm_bldg:
        lat, lon = from_world(P.centroid.x, P.centroid.y)
        if lon > -74.020: continue  # NYC side covered by NYC data
        if not W.intersects(P): continue
        if len(tree.query(P, predicate="intersects")): continue
        bl.append(dict(P=P, h=h or 0, gft=None, yb=int(str(t.get("start_date", "0"))[:4] or 0) if str(t.get("start_date", "0"))[:4].isdigit() else 0,
                       bin=f"osm{wid}", bbl="", addr=t.get("addr:street"), fl=lv or 0, cls=None, hist=None,
                       hsrc="osm" if h else "none", fc=None, boro="nj", name=t.get("name")))
    # fill missing heights from OSM where possible, else median by class
    tree_osm = STRtree([o[0] for o in osm_bldg]) if osm_bldg else None
    for b in bl:
        if b["h"] >= 2.5: continue
        if tree_osm is not None:
            for j in tree_osm.query(b["P"], predicate="intersects"):
                o = osm_bldg[j]
                if o[1] and o[0].intersection(b["P"]).area > 0.5 * b["P"].area:
                    b["h"] = o[1]; b["hsrc"] = "osm"; break
        if b["h"] < 2.5:
            b["h"] = 9.0; b["hsrc"] = "default_9m"
    # ground
    bk_med, mn_med = 4.27, 2.79
    for b in bl:
        lat, lon = from_world(b["P"].centroid.x, b["P"].centroid.y)
        b["side"] = side_of_river(b["P"].centroid.x, b["P"].centroid.y, AXIS)
        if b["gft"] is not None and b["gft"] > -20:
            gm = b["gft"] * FT
        elif b["boro"] == "nj":
            gm = 3.0
        else:
            gm = mn_med if b["side"] > 0 else bk_med
        b["y0"] = round(navd_to_y(gm), 2); b["y1"] = round(b["y0"] + b["h"], 2)

    # landmarks: match nearest tall footprint, attach OSM tiers
    tree = STRtree([b["P"] for b in bl])
    for nm, la, lo, mat, roof, tip in LANDMARKS:
        x, z = to_world(la, lo); pt = Point(x, z)
        cand = [i for i in tree.query(pt.buffer(160)) if bl[i]["P"].distance(pt) < 160]
        if not cand: print("  landmark not found:", nm); continue
        if roof:   # height-checked match: the footprint whose roof best matches the cited height, preferring near ones
            i = min(cand, key=lambda i: abs(bl[i]["h"] - roof) + 0.15 * bl[i]["P"].distance(pt))
        else:
            near_c = [i for i in cand if bl[i]["P"].contains(pt)] or [i for i in cand if bl[i]["P"].distance(pt) < 60] or cand
            i = max(near_c, key=lambda i: bl[i]["h"] - 0.5 * bl[i]["P"].distance(pt))
        if roof and not (0.75 * roof < bl[i]["h"] < 1.3 * roof):
            print(f"  landmark height mismatch, left unnamed: {nm} data {bl[i]['h']:.0f} m vs fact {roof} m (bin {bl[i]['bin']})"); continue
        b = bl[i]; b["name"] = nm; b["mat_override"] = mat; b["fact_roof"] = roof; b["fact_tip"] = tip
        tiers = []
        for P, mh, h, t, wid in osm_parts:
            if h and P.intersects(b["P"]) and P.intersection(b["P"]).area > 0.6 * P.area:
                tiers.append((mh, h, P))
        if tiers:
            tiers.sort(key=lambda t: (t[0], -t[1]))
            b["tiers"] = [dict(y0=round(b["y0"] + mh, 2), y1=round(b["y0"] + h, 2), poly=poly_out(P.intersection(b["P"]).buffer(0))[0])
                          for mh, h, P in tiers if (P.intersection(b["P"]).area > 2)]
        print(f"  {nm:42s} h={b['h']:6.1f} m (fact {roof}) tiers={len(b.get('tiers', []))} bin={b['bin']}")

    # ---- cull to frustum region, occlusion
    keep = [b for b in bl if AREA.intersects(b["P"])]
    for b in keep:
        c = b["P"].centroid; b["az"], b["d"] = bearing_rel(c.x, c.y)
        b["near"] = b["d"] < R_NEAR
    print("in area:", len(keep))
    t0 = time.time()
    vs, ts = visibility(keep)
    print(f"occlusion {time.time()-t0:.0f}s")
    out_b = []
    for b, v, t in zip(keep, vs, ts):
        b["vis"] = float(v); b["visf"] = float(v / t) if t > 0 else 0.0
        if not (b["vis"] >= args.min_vis or (b["near"] and b["P"].bounds[1] < 0)):
            continue
        era = era_of(b["yb"]); hc = hclass_of(b["h"])
        mat = b.get("mat_override") or material_of(era, hc, b["cls"], b["near"])
        k = 2 if b["near"] else 1
        ext, holes = poly_out(b["P"].simplify(0.05 if b["near"] else 0.3), k)
        hc_ = hc; era2 = era_shared(b["yb"], b["h"], b["fl"] or None); lv = int(round(b["fl"])) if b["fl"] else None
        rec = dict(id=str(b["bin"]), name=b.get("name"), landmark=slug(b["name"]) if b.get("name") else None, poly=ext,
                   ground_y=b["y0"], height=round(b["h"], 2), top=b["y1"], yearbuilt=b["yb"] or None, levels=lv,
                   era=era2, **{"class": class_shared(era, era2, hc_, b["cls"], b["h"], lv, b["near"] and b["side"] < 0, bool(b.get("tiers")))},
                   material=material_shared(mat), mat_detail=mat, era_detail=era, hc=hc_,
                   vis=round(b["vis"], 5), visf=round(b["visf"], 3), d=round(b["d"]), az=round(b["az"], 2),
                   side="mn" if b["side"] > 0 else ("nj" if b["boro"] == "nj" else "bk"), hsrc=b["hsrc"])
        if holes: rec["holes"] = holes
        if b.get("tiers"):
            rec["parts"] = [dict(poly=t["poly"], min_h=round(t["y0"] - b["y0"], 2), h=round(t["y1"] - b["y0"], 2)) for t in b["tiers"]]
        if b.get("fact_tip"): rec["spire"] = round(b["fact_tip"], 1)
        if b["near"]:
            rec.update(near=True, addr=b["addr"], cls=b["cls"], hist=b["hist"], bbl=b["bbl"])
        elif b["cls"]:
            rec["cls"] = b["cls"]
        out_b.append(rec)
    out_b.sort(key=lambda r: r["d"])
    print("kept buildings:", len(out_b), "near:", sum(1 for r in out_b if r.get("near")))

    # ---- water: shoreline, hydrography, piers, FDR
    bb = f"within_box(the_geom,{n_},{w_},{s_},{e_})"
    shore = soda_paged("59xk-wagz", f"intersects(the_geom,'{wkt}')", "shoreline", args, select="feat_code,sub_code,the_geom")
    hydro = soda_paged("pjs3-c3z5", f"intersects(the_geom,'{wkt}')", "hydro", args, select="feat_code,sub_code,name,the_geom")
    hstr = soda_paged("6hbv-tek4", f"intersects(the_geom,'{wkt}')", "hydro_struct", args, select="feat_code,sub_code,elevation,the_geom")
    fdr = soda_paged("inkn-q76z", f"intersects(the_geom,'{wkt}') and (upper(full_street_name) like '%FDR%' or upper(full_street_name) like '%SOUTH ST%VIADUCT%')",
                     "fdr", args, select="full_street_name,stname_label,from_level_code,to_level_code,trafdir,streetwidth,number_total_lanes,the_geom")
    clipA = AREA.buffer(200)
    def lines_out(geom):
        geom = geom.intersection(clipA)
        gs = [geom] if geom.geom_type == "LineString" else list(getattr(geom, "geoms", []))
        return [rnd(g.coords) for g in gs if g.geom_type == "LineString" and g.length > 5]
    shores = {"mn": [], "bk": []}
    for r in shore:
        try: G = geojson_to_world(r["the_geom"])
        except Exception: continue  # noqa: BLE001
        for ln in lines_out(G):   # split long borough-wide lines where they change side of the river axis
            cur = []; cs = None
            for pt_ in ln:
                sd = "mn" if side_of_river(pt_[0], pt_[1], AXIS) > 0 else "bk"
                if cs is not None and sd != cs and len(cur) > 1:
                    shores[cs].append(cur); cur = [cur[-1]]
                cur.append(pt_); cs = sd
            if len(cur) > 1: shores[cs].append(cur)
    water = []
    for r in hydro:
        try: G = geojson_to_world(r["the_geom"]).buffer(0).intersection(clipA)
        except Exception: continue  # noqa: BLE001
        for g in ([G] if G.geom_type == "Polygon" else list(getattr(G, "geoms", []))):
            if g.geom_type == "Polygon" and g.area > 500:
                ext, holes = poly_out(g.simplify(1.0))
                water.append(dict(fc=r.get("feat_code"), name=r.get("name"), poly=ext, holes=holes, area=round(g.area)))
    water.sort(key=lambda w: -w["area"])
    piers = []
    for r in hstr:
        try: G = geojson_to_world(r["the_geom"]).buffer(0).intersection(clipA)
        except Exception: continue  # noqa: BLE001
        for g in ([G] if G.geom_type == "Polygon" else list(getattr(G, "geoms", []))):
            if g.geom_type == "Polygon" and g.area > 20:
                c = g.centroid
                ext, holes = poly_out(g.simplify(0.3))
                el = r.get("elevation")
                piers.append(dict(fc=r.get("feat_code"), sc=r.get("sub_code"), poly=ext, area=round(g.area),
                                  side="mn" if side_of_river(c.x, c.y, AXIS) > 0 else "bk",
                                  deck_y=PIER_DECK_Y, elev_raw=float(el) if el else None))
    fdr_out = []
    for r in fdr:
        try: G = geojson_to_world(r["the_geom"])
        except Exception: continue  # noqa: BLE001
        for ln in lines_out(G):
            fdr_out.append(dict(name=r.get("stname_label") or r.get("full_street_name"), lv=[r.get("from_level_code"), r.get("to_level_code")],
                                w_ft=r.get("streetwidth"), lanes=r.get("number_total_lanes"), dir=r.get("trafdir"), line=ln))
    print(f"shore mn {len(shores['mn'])} bk {len(shores['bk'])}  water {len(water)}  piers {len(piers)}  fdr {len(fdr_out)}")

    out = dict(
        version=2,
        geo=GEO,
        _doc="Real DUMBO window view, world metres; schema = facades-unit proposal adopted by the lead. Per building: id (NYC BIN or "
             "osm<way>), name|null, landmark slug|null, poly = outer ring [x,z] (no repeated first point), holes optional, ground_y, height "
             "(roof above ground m, excl. spire), top (= ground_y + height), spire (tip above ground m) optional, yearbuilt|null, levels|null "
             "(PLUTO numfloors / OSM building:levels), era prewar|deco|postwar|modern|supertall|null, class walkup|loft|prewar_office|setback|"
             "slab|curtain|resi_tower|supertall|null, material brick|stone|glass|metal|concrete, parts [{poly,min_h,h}] (OSM building:part "
             "tiers, heights above ground), vis = max visible solid angle through the window (deg^2, horizon-buffer occlusion from 5 eyes). "
             "Extras: visf (visible fraction), d/az (m, deg + right of -Z, from the window centre), side mn|bk|nj, hsrc (height source), "
             "mat_detail/era_detail/hc (finer data-unit guesses), cls (PLUTO class); near=true (<400 m) adds addr/PLUTO class/historic district/bbl. "
             "Bridges are NOT here (bridges unit). piers: NYC hydrography structures (fc 2800 pier, 2810 breakwater/jetty, 2820 piles/dolphins, "
             "codes unverified); deck_y is a typical value, elev_raw the undocumented source field. fdr: CSCL centerline polylines; lv = [from,to] "
             "LION level codes (13 grade, 9 below grade/underpass, 17 and 21 elevated viaduct). water: NYC hydrography polygons clipped to the "
             "view area; the river surface y is geo.river.y.",
        generated_by="tools/skyline/fetch_footprints.py",
        sources=["NYC Open Data Building Footprints 5zhs-2jue", "NYC MapPLUTO 64uk-42ks", "NYC Planimetric Shoreline 59xk-wagz",
                 "NYC Planimetric Hydrography pjs3-c3z5", "NYC Planimetric Hydrography Structures 6hbv-tek4",
                 "NYC CSCL Centerline inkn-q76z", "OpenStreetMap contributors (ODbL), API 0.6"],
        frustum=dict(az=[round(AZ0, 2), round(AZ1, 2)], el=[round(EL0, 2), round(EL1, 2)], r_far=R_FAR, r_near=R_NEAR,
                     eyes=EYES, apex=list(WC)),
        buildings=out_b,
        shoreline=shores,
        water=water[:20],
        piers=piers,
        fdr=fdr_out,
    )
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    s = json.dumps(out, separators=(",", ":"))
    open(OUT, "w").write(s)
    print(f"wrote {OUT} ({len(s)/1e6:.2f} MB)")


AXIS = [to_world(a, b) for a, b in RIVER_AXIS_LL]
# NYC pier decks sit roughly 2.4-2.7 m NAVD88 (8-9 ft; flush with the esplanades). The planimetric 'elevation' field of
# hydrography structures is undocumented (values 0.3-2 look like feet NAVD of the waterline capture), so it is kept raw only.
PIER_DECK_Y = round(navd_to_y(2.5), 2)

if __name__ == "__main__":
    main()
