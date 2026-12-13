"""Footprint input for the facade generators (owner: skyline facades unit).

Schema (agreed with the data unit through the lead; see assets/data/skyline/footprints.json once it lands):
  { "version": 1, "geo": {...}, "buildings": [ {
      "id": str, "name": str|null, "landmark": str|null,
      "poly": [[x, z], ...]      outer ring, world metres (three.js x, z), no repeated first point
      "ground_y": float           world y of the building's ground
      "height": float             roof height above ground, metres (excluding spire)
      "spire": float              optional extra mast/spire metres
      "yearbuilt": int|null, "levels": int|null,
      "era": "prewar|deco|postwar|modern|supertall"|null,
      "class": "walkup|loft|prewar_office|setback|gothic|slab|curtain|resi_tower|supertall|project|stone_tower"|null,
      "material": str|null,
      "parts": [ {"poly": [...], "min_h": float, "h": float} ]   optional; replaces the setback rules when present
  } ] }

Source order for load():
  1. assets/data/skyline/footprints.json (the data unit's file)
  2. assets/src/facades_dev_nyc.json: a DEV-ONLY stand-in, a raw NYC Open Data building-footprint extract
     (dataset 5zhs-2jue, fetched with --fetch below; gitignored, never shipped)
  3. a small hand-made sample (landmarks + filler), so the generator always runs.
"""
import json, math, os, random, subprocess, sys, urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GEO_DEFAULT = {"lat": 40.70380605, "lon": -73.98942794, "bearing_neg_z": 318.0, "street_y": -12.9, "river_y": -16.14, "y_offset": -15.64, "manhattan_ground_y": -12.85}

def geo():
    """The shared geo frame from tools/skyline/geo.json (data unit), with provisional values as a fallback."""
    g = dict(GEO_DEFAULT)
    p = os.path.join(ROOT, "tools", "skyline", "geo.json")
    if not os.path.exists(p):
        print("FACADE warning: tools/skyline/geo.json missing, using provisional geo values")
        return g
    try:
        d = json.load(open(p))
        a = d.get("anchor", {})
        g["lat"] = float(a.get("lat", g["lat"])); g["lon"] = float(a.get("lon", g["lon"]))
        g["bearing_neg_z"] = float(d.get("bearing_neg_z_deg", g["bearing_neg_z"]))
        pr = d.get("projection", {})
        if "m_per_deg_lat" in pr: g["m_per_deg_lat"] = float(pr["m_per_deg_lat"]); g["m_per_deg_lon"] = float(pr["m_per_deg_lon"])
        g["street_y"] = float(d.get("street_y", g["street_y"]))
        g["river_y"] = float(d.get("river", {}).get("y", g["river_y"]))
        g["y_offset"] = float(d.get("vertical", {}).get("y_offset", g["river_y"]))
        g["manhattan_ground_y"] = float(d.get("manhattan_ground_y", g["street_y"]))
    except Exception as e:
        print("FACADE warning: geo.json unreadable, using provisional values:", e)
    return g

def projector(g=None):
    g = g or geo()
    lat0, lon0 = g["lat"], g["lon"]
    la = math.radians(lat0)
    mlat = g.get("m_per_deg_lat") or 111132.92 - 559.82 * math.cos(2 * la) + 1.175 * math.cos(4 * la)
    mlon = g.get("m_per_deg_lon") or 111412.84 * math.cos(la) - 93.5 * math.cos(3 * la)
    b = math.radians(g["bearing_neg_z"]); cb, sb = math.cos(b), math.sin(b)
    def P(lat, lon):
        e = (lon - lon0) * mlon; n = (lat - lat0) * mlat
        return (e * cb - n * sb, -(e * sb + n * cb))
    return P

# landmark tags: (id, name, lat, lon, approx roof height m). Matched to the nearest footprint of similar height.
LANDMARKS = [
    ("one_wtc", "One World Trade Center", 40.71300, -74.01320, 417),
    ("three_wtc", "3 World Trade Center", 40.71100, -74.01170, 329),
    ("four_wtc", "4 World Trade Center", 40.70990, -74.01200, 298),
    ("seven_wtc", "7 World Trade Center", 40.71330, -74.01210, 226),
    ("woolworth", "Woolworth Building", 40.71240, -74.00830, 241),
    ("40_wall", "40 Wall Street", 40.70690, -74.00920, 283),
    ("70_pine", "70 Pine Street", 40.70650, -74.00770, 290),
    ("municipal", "Manhattan Municipal Building", 40.71300, -74.00400, 177),
    ("8_spruce", "8 Spruce Street", 40.71110, -74.00560, 265),
    ("30_park", "30 Park Place", 40.71330, -74.00890, 282),
    ("1_chase", "28 Liberty Street", 40.70830, -74.00870, 248),
    ("20_exchange", "20 Exchange Place", 40.70620, -74.00930, 226),
    ("1_wall", "1 Wall Street", 40.70710, -74.01190, 199),
    ("56_leonard", "56 Leonard Street", 40.71800, -74.00620, 250),
    ("125_greenwich", "125 Greenwich Street", 40.70870, -74.01270, 273),
    ("one_manhattan_sq", "One Manhattan Square", 40.71043, -73.99147, 247),
    ("liberty_plaza", "One Liberty Plaza", 40.70950, -74.01100, 226),
]

def tag_landmarks(bs, P):
    for lid, name, lat, lon, h in LANDMARKS:
        x, z = P(lat, lon)
        best, bd = None, 1e9
        for b in bs:
            cx = sum(p[0] for p in b["poly"]) / len(b["poly"]); cz = sum(p[1] for p in b["poly"]) / len(b["poly"])
            d = math.hypot(cx - x, cz - z)
            if d < 170 and abs(b["height"] - h) < 0.3 * h and d + abs(b["height"] - h) < bd:
                best, bd = b, d + abs(b["height"] - h)
        if any(b.get("landmark") == lid for b in bs): continue
        if best is not None and not best.get("landmark"):
            best["landmark"] = lid; best["name"] = name

def from_nyc(path, g=None):
    g = g or geo(); P = projector(g)
    raw = json.load(open(path))
    out = []
    for r in raw:
        bin_ = str(r.get("bin", ""))
        if not bin_.startswith("1"): continue          # Manhattan only (Brooklyn near field belongs to the near unit)
        h = float(r.get("height_roof") or 0) * 0.3048
        if h < 6: continue
        geom = r.get("the_geom", {})
        rings = []
        for poly in geom.get("coordinates", []):
            if poly: rings.append(poly[0])
        if not rings: continue
        ring = max(rings, key=lambda rg: len(rg))
        pts = [P(lat, lon) for lon, lat in ring]
        if len(pts) > 1 and pts[0] == pts[-1]: pts = pts[:-1]
        if len(pts) < 3: continue
        yr = int(float(r.get("construction_year") or r.get("cnstrct_yr") or 0)) or None
        ge = float(r.get("ground_elevation") or 10) * 0.3048   # feet NAVD88
        out.append({"id": bin_, "name": None, "landmark": None, "poly": pts, "ground_y": g["y_offset"] + ge, "height": h,
                    "yearbuilt": yr, "levels": None, "era": None, "class": None, "material": None})
    tag_landmarks(out, P)
    return out

def handmade(g=None):
    """Tiny stand-in sample: the landmarks as plain boxes plus a seeded filler grid of mid-rises."""
    g = g or geo(); P = projector(g)
    R = random.Random(3)
    out = []
    for lid, name, lat, lon, h in LANDMARKS:
        x, z = P(lat, lon)
        w = 30 + h * 0.08
        out.append({"id": lid, "name": name, "landmark": lid, "poly": [(x - w / 2, z - w / 2), (x + w / 2, z - w / 2), (x + w / 2, z + w / 2), (x - w / 2, z + w / 2)],
                    "ground_y": g["street_y"] + 1.0, "height": h, "yearbuilt": None})
    for i in range(160):
        lat = R.uniform(40.703, 40.716); lon = R.uniform(-74.014, -73.995)
        x, z = P(lat, lon)
        if any(math.hypot(x - b["poly"][0][0], z - b["poly"][0][1]) < 40 for b in out): continue
        w, d = R.uniform(15, 40), R.uniform(15, 30)
        h = R.choice([18, 22, 26, 30, 45, 60, 90, 120, 160])
        yr = R.choice([1890, 1905, 1925, 1930, 1960, 1970, 1988, 2008, 2016])
        out.append({"id": f"s{i}", "name": None, "landmark": None, "poly": [(x, z), (x + w, z), (x + w, z + d), (x, z + d)],
                    "ground_y": g["street_y"] + 1.0, "height": h, "yearbuilt": yr})
    return out

# names in the data unit's footprints.json -> landmark builder ids
NAME_TO_LANDMARK = {
    "one world trade center": "one_wtc", "3 world trade center": "three_wtc", "4 world trade center": "four_wtc",
    "7 world trade center": "seven_wtc", "woolworth building": "woolworth", "40 wall street": "40_wall",
    "70 pine street": "70_pine", "municipal building": "municipal", "manhattan municipal building": "municipal",
    "8 spruce street": "8_spruce", "30 park place": "30_park", "28 liberty street": "1_chase", "20 exchange place": "20_exchange",
    "1 wall street": "1_wall", "56 leonard street": "56_leonard", "125 greenwich street": "125_greenwich",
    "one manhattan square": "one_manhattan_sq", "one liberty plaza": "liberty_plaza", "empire state building": "empire_state",
}
# the data unit's landmark ids -> the builder ids in gen_facade_landmarks
LANDMARK_ALIASES = {"28_liberty": "1_chase", "30_park_place": "30_park", "4_wtc": "four_wtc", "3_wtc": "three_wtc",
                    "7_wtc": "seven_wtc", "one_manhattan_square": "one_manhattan_sq", "1_liberty_plaza": "liberty_plaza"}
ERA_YEAR = {"pre1900": 1885, "prewar": 1915, "postwar": 1960, "late20c": 1985, "contemporary": 2010}
MAT_CLASS_HINT = {"terracotta": "gothic", "stainless_steel": "resi_tower"}

def normalize(b, g):
    """Accept both the long schema (height, ground_y, ...) and the data unit's compact one
    (h, gy, top, yb, era, hc, mat, tiers [y0, y1, poly], spire_top, name, near, side). Returns None to skip."""
    if b.get("near"): return None                          # < 400 m: the near-field unit builds these
    if "height" in b and "ground_y" in b and "h" not in b:
        b = dict(b)
        b["landmark"] = LANDMARK_ALIASES.get(b.get("landmark"), b.get("landmark"))
        sp = b.get("spire")
        if sp and float(sp) > float(b["height"]): b["spire"] = float(sp) - float(b["height"])   # data gives the tip height
        if b.get("class") not in (None, "walkup", "loft", "prewar_office", "setback", "gothic", "slab", "curtain", "resi_tower", "supertall", "project", "stone_tower"):
            b["class"] = None
        return b
    gy = float(b.get("gy", b.get("ground_y", g["street_y"])))
    h = float(b.get("h", b.get("height", 0.0)) or 0.0)
    if h < 3.0 or not b.get("poly") or len(b["poly"]) < 3: return None
    yb = b.get("yb", b.get("yearbuilt"))
    try: yb = int(yb) if yb else None
    except (TypeError, ValueError): yb = None
    era = b.get("era")
    if not yb and era in ERA_YEAR: yb = ERA_YEAR[era]
    name = b.get("name")
    out = {"id": str(b.get("id", "")), "name": name, "landmark": b.get("landmark") or NAME_TO_LANDMARK.get((name or "").strip().lower()),
           "poly": [tuple(p) for p in b["poly"]], "ground_y": gy, "height": h, "yearbuilt": yb, "material": b.get("mat"),
           "era": {"pre1900": "prewar", "prewar": "prewar", "postwar": "postwar", "late20c": "modern", "contemporary": "modern"}.get(era),
           "hc": b.get("hc"), "side": b.get("side")}
    if b.get("spire_top"):
        out["spire"] = max(0.0, float(b["spire_top"]) - (gy + h))
    if b.get("class"): out["class"] = b["class"]
    elif b.get("mat") in MAT_CLASS_HINT and not out["landmark"]: out["class"] = MAT_CLASS_HINT[b["mat"]]
    tiers = b.get("tiers") or b.get("parts")
    if tiers and not out["landmark"]:
        parts = []
        for t in tiers:
            if isinstance(t, dict) and "y0" in t:
                parts.append({"poly": [tuple(p) for p in t["poly"]], "min_h": float(t["y0"]) - gy, "h": float(t["y1"]) - gy})
            elif isinstance(t, dict) and "h" in t:
                parts.append(t)
            elif isinstance(t, (list, tuple)) and len(t) == 3:
                parts.append({"poly": [tuple(p) for p in t[2]], "min_h": float(t[0]) - gy, "h": float(t[1]) - gy})
        parts = [p for p in parts if len(p["poly"]) >= 3 and p["h"] > p["min_h"] + 0.5]
        if parts: out["parts"] = parts
    return out

def load(path=None):
    """Returns (buildings, geo, extras). extras holds the data file's other layers (shoreline, ...) when present."""
    g = geo()
    cands = [path] if path else [os.path.join(ROOT, "assets", "data", "skyline", "footprints.json"), os.path.join(ROOT, "assets", "src", "facades_dev_nyc.json")]
    for p in cands:
        if p and os.path.exists(p):
            try:
                d = json.load(open(p))
            except Exception as e:
                print("FACADE warning: cannot read", p, e); continue
            if isinstance(d, dict) and "buildings" in d:
                bs = [n for n in (normalize(b, g) for b in d["buildings"]) if n]
                print("FACADE footprints:", p, len(d["buildings"]), "->", len(bs), "far-field buildings")
                tag_landmarks(bs, projector(g))       # fills in landmarks the data left unnamed
                extras = {k: v for k, v in d.items() if k != "buildings"}
                extras["culled"] = any("vis" in b for b in d["buildings"])
                return bs, g, extras
            if isinstance(d, list):
                bs = from_nyc(p, g)
                print("FACADE footprints (dev NYC extract):", p, len(bs))
                return bs, g, {}
    print("FACADE warning: no footprints found, using the hand-made sample")
    return handmade(g), g, {}
def fetch(out=os.path.join(ROOT, "assets", "src", "facades_dev_nyc.json"), box=(40.722, -74.022, 40.699, -73.975)):
    """DEV ONLY: NYC Open Data building footprints (5zhs-2jue) inside a lat/lon box, heights > 15 ft."""
    q = urllib.parse.urlencode({"$limit": "50000", "$where": f"within_box(the_geom, {box[0]}, {box[1]}, {box[2]}, {box[3]}) AND height_roof > 15"})
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.check_call(["curl", "-s", "-m", "180", "-o", out, "https://data.cityofnewyork.us/resource/5zhs-2jue.json?" + q])
    print("fetched", out)

if __name__ == "__main__":
    if "--fetch" in sys.argv: fetch()
    bs, g, ex = load()
    print(len(bs), "buildings;", sum(1 for b in bs if b.get("landmark")), "landmarks:", [b["landmark"] for b in bs if b.get("landmark")])
