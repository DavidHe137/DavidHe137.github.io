"""Ground-truth self-intersection check on the deformed rat mesh (arms vs head/torso).

    blender -b assets/build/mocap.blend -P tools/blender/dance_mocap_check.py -- [--only a,b]

For every half beat of every clip: evaluates the skinned mesh, splits vertices into ARM (mostly
weighted to shoulder/upper_arm/forearm/hand/finger*) and BODY (head, neck, spine, chest, hips),
builds a BVH of the BODY surface and reports how many ARM vertices are inside it and how deep.
"""
import json
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

BPM, FPS = 123.0, 30
ARM_P = ("forearm", "hand", "finger", "prop")  # upper arm/armpit verts touch the body by design
BODY_P = ("head", "neck", "chest", "spine", "hips", "jaw", "nose", "ear", "eye", "lid", "brow", "whisk")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else set()
    meta = json.load(open("assets/build/mocap_meta.json"))
    sc = bpy.context.scene
    body = bpy.data.objects["body"]
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    vg = {g.index: g.name for g in body.vertex_groups}
    cls = []
    for v in body.data.vertices:
        ws = sorted(((g.weight, vg[g.group]) for g in v.groups), reverse=True)
        top = ws[0][1] if ws else ""
        a = sum(w for w, n in ws if n.startswith(ARM_P))
        cls.append("A" if a > 0.9 else "B" if top.startswith(BODY_P) and a < 0.05 else "-")
    cls = np.array(cls)
    for tr in arm.animation_data.nla_tracks:
        tr.mute = True
    res = {}
    for name, m in meta.items():
        if only and name not in only:
            continue
        act = bpy.data.actions[name]
        arm.animation_data.action = act
        arm.animation_data.action_slot = act.slots[0]
        worst = []
        for k in range(m["beats"] * 2):
            f = k * 0.5 * 60 / BPM * FPS
            sc.frame_set(int(f), subframe=f - int(f))
            dg = bpy.context.evaluated_depsgraph_get()
            ev = body.evaluated_get(dg)
            me = ev.to_mesh()
            co = np.array([v.co[:] for v in me.vertices])
            faces = [p.vertices[:] for p in me.polygons if all(cls[i] == "B" for i in p.vertices)]
            bvh = BVHTree.FromPolygons([tuple(c) for c in co], faces)
            inside, depth = 0, 0.0
            for i in np.nonzero(cls == "A")[0]:
                p = co[i]
                loc, nrm, _, dist = bvh.find_nearest(p.tolist(), 0.015)
                if loc is not None and dist > 0.001 and (np.array(p) - np.array(loc)) @ np.array(nrm) < 0:
                    inside += 1
                    depth = max(depth, dist)
            ev.to_mesh_clear()
            worst.append((round(k * 0.5, 1), inside, round(depth * 1000, 1)))
        bad = [w for w in worst if w[1] > 5]
        res[name] = bad
        print(f"{name}: {len(bad)}/{len(worst)} half-beats intersect; worst {sorted(worst, key=lambda w: -w[2])[:3]}")
    json.dump(res, open("assets/build/mocap_check.json", "w"))


main()
