"""Render frame strips of every mocap clip on the real rat mesh (verification shots).

    blender -b assets/build/mocap.blend -P tools/blender/dance_mocap_render.py -- \
        --meta assets/build/mocap_meta.json --out assets/build/mocap_frames [--only a,b] [--step 0.5]

Writes <out>/<clip>/<view>_<k>.png for every half beat k (views: front 3/4, side), then
tools/blender/dance_mocap_sheet.py composes the contact sheets with beat ticks.
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Vector

BPM = 123.0
BEAT = 60.0 / BPM
FPS = 30


def setup(scene):
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light = "STUDIO"
    sh.color_type = "OBJECT"
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.show_shadows = True
    sh.shadow_intensity = 0.35
    sh.show_object_outline = True
    sh.object_outline_color = (0.08, 0.08, 0.1)
    scene.display.render_aa = "8"
    scene.render.resolution_x = 240
    scene.render.resolution_y = 480
    scene.render.film_transparent = False
    scene.world = scene.world or bpy.data.worlds.new("w")
    scene.render.image_settings.file_format = "PNG"
    # floor
    bpy.ops.mesh.primitive_plane_add(size=0.6, location=(0, 0, 0))
    fl = bpy.context.active_object
    fl.name = "floor"
    mat = bpy.data.materials.new("floor")
    mat.diffuse_color = (0.85, 0.8, 0.72, 1)
    fl.data.materials.append(mat)
    fl.color = (0.80, 0.76, 0.70, 1)
    cams = {}
    for name, loc in (("front", (0.0, -0.62, 0.12)), ("threeq", (0.36, -0.48, 0.16)), ("side", (0.62, 0.03, 0.12))):
        cd = bpy.data.cameras.new(name)
        cd.lens = 52
        cd.sensor_fit = "VERTICAL"
        co = bpy.data.objects.new(name, cd)
        scene.collection.objects.link(co)
        co.location = loc
        d = Vector((0, 0.03, 0.09)) - Vector(loc)
        co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        cams[name] = co
    return cams


TRAILS = (("hips", (0.95, 0.75, 0.1)), ("hand.L", (0.9, 0.2, 0.2)), ("hand.R", (0.2, 0.35, 0.95)))


def make_trails(scene, arm, nf, beats):
    """polyline of each tracked bone over the whole loop + a dot on every beat (bigger on 0 and 4)"""
    pts = {n: [] for n, _ in TRAILS}
    for f in range(nf + 1):
        scene.frame_set(f)
        for n, _ in TRAILS:
            pb = arm.pose.bones[n]
            pts[n].append(arm.matrix_world @ (pb.tail if n.startswith("hand") else pb.head))
    objs = []
    for n, col in TRAILS:
        cu = bpy.data.curves.new("trail_" + n, "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.0007
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts[n]) - 1)
        for i, p in enumerate(pts[n]):
            sp.points[i].co = (p.x, p.y, p.z, 1)
        ob = bpy.data.objects.new("trail_" + n, cu)
        ob.color = (*col, 1)
        scene.collection.objects.link(ob)
        objs.append(ob)
        for b in range(beats):
            f = int(round(b * BEAT * FPS))
            r = 0.0022 if b % 4 == 0 else 0.0014
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=pts[n][f], segments=10, ring_count=6)
            dot = bpy.context.active_object
            dot.color = (col[0] * 0.5, col[1] * 0.5, col[2] * 0.5, 1)
            objs.append(dot)
    return objs


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", default="assets/build/mocap_meta.json")
    ap.add_argument("--out", default="assets/build/mocap_frames")
    ap.add_argument("--only", default="")
    ap.add_argument("--step", type=float, default=0.5)
    a = ap.parse_args(argv)
    meta = json.load(open(a.meta))
    scene = bpy.context.scene
    HIDE = ("Icosphere", "body_lowpoly")
    for o in bpy.data.objects:
        if o.type == "MESH" and (o.name.startswith(HIDE) or o.parent is None):
            o.hide_render = True
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    cams = setup(scene)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name != "floor" and (o.name.startswith(HIDE) or o.parent is None):
            o.hide_render = True
        elif o.type == "MESH" and o.name != "floor":
            o.color = (0.12, 0.12, 0.12, 1) if o.name.startswith(("eye", "nose")) else (0.62, 0.6, 0.64, 1)
    only = set(x for x in a.only.split(",") if x)
    for tr in arm.animation_data.nla_tracks:
        tr.mute = True
    for name, m in meta.items():
        if only and name not in only:
            continue
        act = bpy.data.actions[name]
        arm.animation_data.action = act
        arm.animation_data.action_slot = act.slots[0]
        nfr = int(round(m["beats"] * BEAT * FPS))
        trails = make_trails(scene, arm, nfr, m["beats"])
        n = int(round(m["beats"] / a.step))
        od = os.path.join(a.out, name)
        os.makedirs(od, exist_ok=True)
        for view, cam in cams.items():
            scene.camera = cam
            for k in range(n):
                f = k * a.step * BEAT * FPS
                scene.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
                scene.render.filepath = os.path.join(od, f"{view}_{k:03d}.png")
                bpy.ops.render.render(write_still=True)
        for ob in trails:
            bpy.data.objects.remove(ob, do_unlink=True)
        print("rendered", name)


if __name__ == "__main__":
    main()
