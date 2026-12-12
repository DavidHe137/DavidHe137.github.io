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
    sh.color_type = "SINGLE"
    sh.single_color = (0.62, 0.6, 0.64)
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.show_shadows = True
    sh.shadow_intensity = 0.35
    sh.show_object_outline = True
    sh.object_outline_color = (0.08, 0.08, 0.1)
    scene.display.render_aa = "8"
    scene.render.resolution_x = 220
    scene.render.resolution_y = 260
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
    cams = {}
    for name, loc in (("front", (0.17, -0.44, 0.15)), ("side", (0.50, 0.03, 0.13))):
        cd = bpy.data.cameras.new(name)
        cd.lens = 82
        co = bpy.data.objects.new(name, cd)
        scene.collection.objects.link(co)
        co.location = loc
        d = Vector((0, 0.03, 0.085)) - Vector(loc)
        co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        cams[name] = co
    return cams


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
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name != "body":
            o.hide_render = True
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    cams = setup(scene)
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name not in ("body", "floor"):
            o.hide_render = True
    only = set(x for x in a.only.split(",") if x)
    for tr in arm.animation_data.nla_tracks:
        tr.mute = True
    for name, m in meta.items():
        if only and name not in only:
            continue
        act = bpy.data.actions[name]
        arm.animation_data.action = act
        arm.animation_data.action_slot = act.slots[0]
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
        print("rendered", name)


if __name__ == "__main__":
    main()
