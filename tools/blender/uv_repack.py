"""Repack the lightmap UV1 of the shipped kitchen.glb into a tighter UV2 for the three.js look bake. Assets track.
    blender -b -P tools/blender/uv_repack.py -- [--in assets/models/kitchen.glb] [--margin 0.002] [--groups room,wall,counter,cabinets]
Imports the glb (no vertex merge: Blender vertex order == concatenated glTF primitive order), copies UV1 ("UVMap.001")
to a new layer, pack_islands(rotate, CONCAVE, margin) on it, and writes assets/build/look3/uv2_<group>_{tri,uv}.npy:
tri int32 [ntri,3] (glTF vertex indices), uv float32 [ntri,3,2] (glTF convention, v down). Blender drops degenerate
triangles on import, so match triangles by vertex triple, not by order. kitchen_build packed UV1 with 0.004 margins around thousands of
smart-project islands: cabinets used 12% of the atlas, wall 25%.
"""
import os, sys
import bpy
import numpy as np
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
arg = lambda k, d: type(d)(argv[argv.index(k) + 1]) if k in argv else d
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
IN = os.path.join(ROOT, arg("--in", "assets/models/kitchen.glb"))
MARGIN = arg("--margin", 0.002)
CAMS = arg("--cams", "default,wide,posters,counter,window").split(",")
# extra cameras "px,py,pz>tx,ty,tz@fov;..." (the explorable camera reaches views no bookmark has: top-down over the range,
# where the drip pans got ~14x14 texels and read cream/lavender by bilinear bleed)
EXTRA = arg("--extra-cams", "1.43,2.05,0.15>1.43,0.94,-0.33@38;-0.6,2.0,0.2>-0.6,0.92,-0.33@45")
IMPORTANCE = arg("--importance", 1.0)   # 0 = uniform texel density; 1 = density follows on-screen size (sqrt of the
                                       # screen-area / 3D-area ratio over the bookmark cameras), clamped to [1/8, 8]
GROUPS = arg("--groups", "room,wall,counter,cabinets").split(",")
OUT = os.path.join(ROOT, "assets", "build", "look3")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=IN, bone_heuristic="BLENDER", merge_vertices=False)
import json, math, bmesh
from mathutils import Vector
from bpy_extras import bmesh_utils

def load_cams():
    eng = json.load(open(os.path.join(ROOT, "content/scene/engine.json")))["bookmarks"]
    out = []
    for k in CAMS:
        b = eng.get(k)
        if not b: continue
        pos, tgt = Vector(b["pos"]), Vector(b["target"])
        f = (tgt - pos).normalized(); r = f.cross(Vector((0, 1, 0))).normalized(); u = r.cross(f)
        out.append((pos, f, r, u, math.tan(math.radians(b.get("fov", 45)) / 2)))
    for spec in filter(None, EXTRA.split(";")):
        pt, fov = spec.split("@"); p0, p1 = pt.split(">")
        pos, tgt = Vector(map(float, p0.split(","))), Vector(map(float, p1.split(",")))
        f = (tgt - pos).normalized(); r = f.cross(Vector((0, 1, 0))).normalized(); u = r.cross(f)
        out.append((pos, f, r, u, math.tan(math.radians(float(fov)) / 2)))
    return out

CAM = load_cams()

def screen_area(tri_gltf):
    """max over bookmark cameras of the projected (NDC^2) area of a triangle given in glTF space (front-facing, in frustum)."""
    best = 0.0
    for pos, f, r, u, t in CAM:
        pts = []
        for p in tri_gltf:
            d = p - pos; z = d.dot(f)
            if z < 0.05: break
            pts.append((d.dot(r) / (z * t), d.dot(u) / (z * t)))
        else:
            if all(abs(x) > 1.3 or abs(y) > 1.3 for x, y in pts): continue
            n = (tri_gltf[1] - tri_gltf[0]).cross(tri_gltf[2] - tri_gltf[0])
            if n.dot(tri_gltf[0] - pos) > 0: continue  # back-facing to this camera
            a = abs((pts[1][0] - pts[0][0]) * (pts[2][1] - pts[0][1]) - (pts[2][0] - pts[0][0]) * (pts[1][1] - pts[0][1])) / 2
            best = max(best, a)
    return best

def weight_islands(o, uvname):
    """Uniform texel density first, then scale each UV island by sqrt(screen/world area ratio) relative to the median."""
    for x in bpy.context.view_layer.objects: x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bm = bmesh.from_edit_mesh(o.data); bm.faces.ensure_lookup_table()
    lay = bm.loops.layers.uv[uvname]
    mw = o.matrix_world
    g = lambda v: (lambda w: Vector((w.x, w.z, -w.y)))(mw @ v.co)  # Blender Z-up -> glTF Y-up
    islands = bmesh_utils.bmesh_linked_uv_islands(bm, lay)
    dens = []
    for isl in islands:
        sa = wa = 0.0
        for fc in isl:
            vs = [g(l.vert) for l in fc.loops]
            for i in range(1, len(vs) - 1):
                tri = (vs[0], vs[i], vs[i + 1])
                wa += ((tri[1] - tri[0]).cross(tri[2] - tri[0])).length / 2
                sa += screen_area(tri)
        dens.append(sa / wa if wa > 1e-12 else 0.0)
    vis = sorted(d for d in dens if d > 0)
    med = vis[len(vis) // 2] if vis else 1.0
    for isl, d in zip(islands, dens):
        k = max(1 / 8, min(8.0, math.sqrt(d / med) if d > 0 else 1 / 8)) ** IMPORTANCE
        uvs = [l[lay].uv for fc in isl for l in fc.loops]
        c = sum((Vector(u) for u in uvs), Vector((0, 0))) / len(uvs)
        for fc in isl:
            for l in fc.loops: l[lay].uv = c + (l[lay].uv - c) * k
    bmesh.update_edit_mesh(o.data)
    bpy.ops.object.mode_set(mode="OBJECT")
    print(f"  {o.name}: {len(islands)} islands, visible {len(vis)}, median density {med:.3g}", flush=True)

for g in GROUPS:
    o = bpy.data.objects.get(f"kitchen_{g}")
    me = o.data
    src = me.uv_layers["UVMap.001"]
    uv2 = me.uv_layers.new(name="UV2")
    a = np.empty(len(me.loops) * 2, np.float32); src.data.foreach_get("uv", a); uv2.data.foreach_set("uv", a)
    me.uv_layers.active = uv2
    if IMPORTANCE > 0:
        weight_islands(o, "UV2")
    for x in bpy.context.view_layer.objects: x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin=MARGIN, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["UV2"].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    uv[:, 1] = 1.0 - uv[:, 1]
    vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi)
    assert all(len(p.loop_indices) == 3 for p in me.polygons)
    li = np.array([p.loop_indices[:] for p in me.polygons], np.int64)
    # per triangle corner: vertex index + UV2 (a vertex shared by two islands only at a corner gets two UVs: split in node)
    np.save(os.path.join(OUT, f"uv2_{g}_tri.npy"), vi[li].astype(np.int32))
    np.save(os.path.join(OUT, f"uv2_{g}_uv.npy"), uv[li].astype(np.float32))
    area = np.abs(np.cross(uv[li][:, 1] - uv[li][:, 0], uv[li][:, 2] - uv[li][:, 0])).sum() / 2
    print(f"UV2 {g}: verts {len(me.vertices)} tris {len(li)} coverage {area:.3f}", flush=True)
