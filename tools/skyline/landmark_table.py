#!/usr/bin/env python3
"""Refresh docs/facts/skyline.json 'landmark_table' from assets/data/skyline/footprints.json + the cited heights below."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
G = json.load(open(os.path.join(HERE, "geo.json")))
FACTS = os.path.join(ROOT, "docs/facts/skyline.json")
CITED = [  # name, cited roof m, cited top m, source
    ("One World Trade Center", 417.0, 541.3, "CTBUH Skyscraper Center: roof 417 m, architectural top (spire) 541.3 m (1,776 ft); Wikipedia 'One World Trade Center'"),
    ("3 World Trade Center", 329.0, None, "CTBUH: 3 WTC 329 m (1,079 ft) roof"),
    ("4 World Trade Center", 297.7, None, "CTBUH: 4 WTC 297.7 m (977 ft)"),
    ("7 World Trade Center", 228.0, None, "CTBUH: 7 WTC 228 m (741 ft)"),
    ("Woolworth Building", 241.4, 241.4, "Wikipedia 'Woolworth Building': 792 ft (241 m) to the top of the crown; 1913, terracotta-clad neo-Gothic"),
    ("8 Spruce Street", 265.0, None, "CTBUH: 265 m (870 ft); rippled stainless-steel facade, 2011"),
    ("Municipal Building", 177.0, 177.0, "Wikipedia 'David N. Dinkins Municipal Building': 580 ft (177 m) including the 'Civic Fame' statue; 1914"),
    ("70 Pine Street", None, 290.0, "Wikipedia '70 Pine Street': 952 ft (290 m) to the spire tip, 1932 Art Deco; data roof is the main roof"),
    ("40 Wall Street", None, 283.0, "Wikipedia '40 Wall Street': 927 ft (283 m) to the spire tip, 1930; pyramidal copper roof with spire"),
    ("30 Park Place", 285.0, None, "CTBUH: 30 Park Place 285 m (937 ft), 2016, limestone-clad"),
    ("125 Greenwich Street", 278.0, None, "CTBUH: 125 Greenwich 278 m (912 ft), 2021"),
    ("130 William Street", 244.0, None, "CTBUH: 130 William 244 m (800 ft) architectural; data roof 228.6 m"),
    ("28 Liberty Street", 248.0, None, "Wikipedia '28 Liberty Street': 813 ft (248 m), 1961, aluminium and glass"),
    ("One Seaport", 204.0, None, "CTBUH: One Seaport (161 Maiden Lane) about 204 m (670 ft), 2022"),
    ("One Manhattan Square", None, None, "Extell, 252 South St, completed 2019; about 250 m (823 ft) per Wikipedia (data roof 243.8 m); glass curtain wall"),
    ("Southbridge Towers", None, None, "NYC data only (1971 Mitchell-Lama brick slabs)"),
    ("Alfred E. Smith Houses", None, None, "NYCHA 1953 brick slabs (17 storeys); NYC data heights"),
    ("30 Hudson Yards", 387.0, None, "CTBUH: 30 Hudson Yards 387 m (1,268 ft) with the Edge deck; 5.6 km away, behind the Manhattan Bridge"),
    ("35 Hudson Yards", None, None, "CTBUH ~308 m (1,009 ft); data roof used"),
    ("50 Hudson Yards", None, None, "CTBUH ~308 m (1,011 ft); data roof used"),
    ("15 Hudson Yards", None, None, "CTBUH ~279 m (914 ft) with the crown; data roof used"),
    ("Madison Square Park Tower", None, None, "45 E 22nd St, ~237 m (777 ft); data roof used"),
    ("Empire State Building", 381.0, 443.2, "Wikipedia: roof 381 m, antenna tip 443.2 m; at azimuth +45.7 it sits at or just past the right jamb"),
    ("Clocktower Building (1 Main Street)", None, None, "1914-15 Gair warehouse, 16 storeys with clock tower, converted 1998; NYC data"),
    ("Empire Stores", None, None, "1869-1885 warehouses, converted 2017; NYC data; hidden behind 96 Plymouth St from the vantage"),
    ("Olympia Dumbo", None, None, "2023 tower (33 Front St), behind the vantage, not visible"),
]
D = json.load(open(os.path.join(ROOT, "assets/data/skyline/footprints.json")))
by = {b["name"]: b for b in D["buildings"] if b.get("name")}
rows = []
for nm, roof, top, src in CITED:
    b = by.get(nm)
    if not b: continue
    xs = [p[0] for p in b["poly"]]; zs = [p[1] for p in b["poly"]]
    rows.append(dict(name=nm, bin=b["id"], bearing_deg=round((G["bearing_neg_z_deg"] + b["az"]) % 360, 1), azimuth_deg=b["az"], distance_m=b["d"],
                     world_xz=[round(sum(xs) / len(xs)), round(sum(zs) / len(zs))], ground_y=b["ground_y"], data_roof_m=b["height"], roof_y=b["top"],
                     spire_y=round(b["ground_y"] + b["spire"], 1) if b.get("spire") else None, cited_roof_m=roof, cited_top_m=top, year=b["yearbuilt"], visible_deg2=b["vis"], source=src,
                     confidence="high" if (roof or top) else "medium"))
rows.sort(key=lambda r: r["azimuth_deg"])
F = json.load(open(FACTS))
F["landmark_table"] = rows
F["landmark_table_note"] = ("Sorted left to right. Bearing / azimuth (+ = right of -Z) / distance from the window centre (world -0.875, -0.87); world_xz = "
    "footprint vertex mean; data_roof_m = NYC height_roof (ft->m); roof_y / spire_y in world y; visible_deg2 = visible solid angle through the "
    "window (0 = hidden by the near field). Not in view: One Vanderbilt and the Chrysler Building (past the right jamb), the Watchtower / "
    "Brooklyn Heights (behind the vantage). 56 Leonard St and the Jersey City towers matched footprints whose data heights disagree with the "
    "cited heights by >25%, so they are left unnamed.")
json.dump(F, open(FACTS, "w"), indent=1)
print(len(rows), "landmark rows")
