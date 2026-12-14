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
GROUPS = arg("--groups", "room,wall,counter,cabinets").split(",")
OUT = os.path.join(ROOT, "assets", "build", "look3")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=IN, bone_heuristic="BLENDER", merge_vertices=False)
for g in GROUPS:
    o = bpy.data.objects.get(f"kitchen_{g}")
    me = o.data
    src = me.uv_layers["UVMap.001"]
    uv2 = me.uv_layers.new(name="UV2")
    a = np.empty(len(me.loops) * 2, np.float32); src.data.foreach_get("uv", a); uv2.data.foreach_set("uv", a)
    me.uv_layers.active = uv2
    for x in bpy.context.view_layer.objects: x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, margin=MARGIN, shape_method="CONCAVE")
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
