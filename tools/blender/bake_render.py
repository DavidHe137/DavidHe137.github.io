"""Cycles renders of the kitchen: lookdev tests and the "ground truth" target for the engine (SPEC §3 camera).

    blender -b assets/build/kitchen.blend -P tools/blender/bake_render.py -- \
        --cam default --w 1600 --h 1000 --samples 256 --out docs/shots/environment/groundtruth_default.png [--dof]
        [--pos x,y,z --target x,y,z --fov 40]   (free camera instead of a bookmark)

Camera bookmarks match tools/web/kitchen_preview.html. Exposure is the same value the engine should use
with AgX (renderer.toneMappingExposure = 2 ** EXPOSURE).
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake_common as C  # noqa: E402
import kitchen_lib as K  # noqa: E402
from kitchen_lib import B  # noqa: E402

EXPOSURE = 0.0
CAMS = {
    "default": ((0.3, 1.06, 0.66), (0.3, 1.08, -0.35), 30),
    "posters": ((0.6, 1.3, 0.9), (0.6, 1.3, -0.66), 40),
    "diorama": ((0.2, 1.38, 1.25), (0.0, 1.0, -0.4), 40),
    "wide": ((0.2, 1.55, 3.3), (0.0, 1.35, -0.6), 50),
    "counter": ((-0.25, 1.02, 0.25), (-0.4, 0.93, -0.35), 35),
    "window": ((-0.9, 1.25, 0.9), (-0.9, 1.5, -0.8), 50),
    "gallery": ((1.2, 1.9, 1.6), (1.2, 2.05, -0.66), 45),
    "range": ((1.12, 1.35, 0.55), (1.12, 0.9, -0.3), 45),
    "sink": ((-1.55, 1.3, 0.5), (-1.58, 0.95, -0.4), 45),
    "fridge": ((1.9, 1.3, 1.9), (2.5, 1.1, 0.0), 50),
    "cabinets": ((-0.3, 0.55, 1.1), (-0.3, 0.5, 0.0), 50),
}


def camera(name, w, h, dof=False, custom=None):
    pos, tgt, fov = custom or CAMS[name]
    cd = bpy.data.cameras.new("cam")
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 24.0
    cd.angle_y = math.radians(fov)
    cd.clip_start = 0.02
    cd.clip_end = 5000
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_distance = 0.85
        cd.dof.aperture_fstop = 2.0
    o = bpy.data.objects.new("cam", cd)
    o.location = B(*pos)
    o.rotation_euler = (Vector(B(*tgt)) - o.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    s = bpy.context.scene
    s.camera = o
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.resolution_percentage = 100


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = {argv[i].lstrip("-"): (argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith("--") else "1") for i in range(len(argv)) if argv[i].startswith("--")}
    C.cycles(samples=int(a.get("samples", 64)))
    s = bpy.context.scene
    s.view_settings.exposure = float(a.get("exposure", EXPOSURE))
    C.import_neighbours()
    C.prepare_objects(bake=False)
    C.build_world()
    C.build_lights(C.rig() + C.neighbour_lights())
    C.window_portal()
    custom = None
    if "pos" in a:  # free camera: --pos x,y,z --target x,y,z [--fov deg]
        custom = (tuple(map(float, a["pos"].split(","))), tuple(map(float, a["target"].split(","))), float(a.get("fov", 40)))
    camera(a.get("cam", "default"), int(a.get("w", 800)), int(a.get("h", 500)), dof="dof" in a, custom=custom)
    out = os.path.join(K.ROOT, a.get("out", f".shots/environment/cycles_{a.get('cam', 'default')}.png"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    s.render.filepath = out
    s.render.image_settings.file_format = "PNG"
    bpy.ops.render.render(write_still=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
