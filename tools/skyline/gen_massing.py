"""Data-unit massing check: every building of assets/data/skyline/footprints.json as a plain extrusion, written through the
lead's skyline_lib layers so it previews in tools/web/skyline_preview.html?glb=/assets/build/massing.glb.

    blender -b -P tools/skyline/gen_massing.py -- --out assets/build/massing.glb [--plain]

--plain sets every surface to T_ROOF/T_NROOF (no lit-window facades), for a grey massing read; without it the far
buildings get facade type ids from their material guess so the current facade shader can be judged on real massing.
Concave footprints get proper cap triangulation (mathutils tessellate_polygon) instead of skyline_lib's centroid fan.
"""
import json, os, sys
import bpy  # noqa: F401
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "blender"))
import skyline_lib as L  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
out = os.path.join(ROOT, argv[argv.index("--out") + 1]) if "--out" in argv else os.path.join(ROOT, "assets/build/massing.glb")
plain = "--plain" in argv
D = json.load(open(os.path.join(ROOT, "assets/data/skyline/footprints.json")))

MAT_T = {"glass_curtain": L.T_GLASS, "glass_aluminium": L.T_OFFICE, "glass_metal_panel": L.T_GLASS, "stainless_steel": L.T_GLASS,
         "terracotta": L.T_DECO, "granite_limestone": L.T_DECO, "limestone": L.T_DECO, "limestone_brick": L.T_DECO,
         "brick_limestone": L.T_DECO, "masonry_limestone_brick": L.T_DECO, "limestone_precast": L.T_OFFICE,
         "precast_concrete": L.T_OFFICE, "brick_precast": L.T_MID, "brick_postwar": L.T_MID}


def cap(layer, poly, y, inf):
    pts = [Vector((x, z, 0)) for x, z in poly]
    bid, ty, g, top, crown, s2 = inf
    for tri in tessellate_polygon([pts]):
        a, b, c = (poly[i] for i in tri)
        if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0:  # face +Y (three.js: x right, z toward camera)
            a, c = c, a
        layer.poly([(a[0], y, a[1]), (b[0], y, b[1]), (c[0], y, c[1])], [(a[0], a[1]), (b[0], b[1]), (c[0], c[1])],
                   (bid, ty, g), (top, crown, s2))


for b in D["buildings"]:
    near = bool(b.get("near")) and b["side"] == "bk"
    layer = L.near if near else L.city
    if plain:
        ty = L.T_NROOF if near else L.T_ROOF
    else:
        ty = L.T_NBRICK if near else MAT_T.get(b["mat_detail"], L.T_MID)
    rty = L.T_NROOF if near else L.T_ROOF
    bid = L.nid(); s2 = (hash(b["id"]) % 1000) / 1000.0
    gy, top = b["ground_y"], b["ground_y"] + b["height"]
    parts = [(t["poly"], gy + t["min_h"], gy + t["h"]) for t in b.get("parts", [])] or [(b["poly"], gy, top)]
    if b.get("parts"):
        lo = min(t["min_h"] for t in b["parts"])
        if lo > 1: parts.append((b["poly"], gy, gy + lo))
    for poly, y0, y1 in parts:
        if len(poly) < 3 or y1 - y0 < 0.3: continue
        inf = (bid, float(ty), gy, top, top, s2)
        L.prism(layer, [tuple(p) for p in poly], y0, y1, inf, cap=False)
        cap(layer, poly, y1, (bid, float(rty), gy, top, top, s2))
    if b.get("spire"):
        st = gy + b["spire"]
        cx = sum(p[0] for p in b["poly"]) / len(b["poly"]); cz = sum(p[1] for p in b["poly"]) / len(b["poly"])
        L.cylinder(layer, cx, cz, 1.6, top, st, (bid, float(L.T_METAL), gy, st, st, s2), n=8, r1=0.4)

# skyline_lib cannot export empty point layers: one invisible light and one parked traffic point
L.light((0.0, -2000.0, 0.0), (0.0, 0.0, 0.0), 0.0, 0.01)
L.traffic.add((0.0, -2000.0, 0.0), _TDIR=(0.0, 0.0, 1.0), _TP=(0.0, 0.0, 0.0))
L.lines.strip([(0.0, -2000.0, 0.0), (0.0, -2000.0, 1.0)], (0.0, 0.0, 0.0))
L.export_all(out)
print("massing glb ->", out, len(D["buildings"]), "buildings")
