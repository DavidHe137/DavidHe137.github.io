"""Interior reflection for the night window glass (environment track, window-wall unit; SPEC §12).

    blender -b assets/build/kitchen.blend -P tools/blender/bake_window_reflection.py -- [--quick] [--size 1024] [--samples 256]

Renders the lit interior (all lights, emissive bulbs visible, static props if assets/build/neighbours/props.plain.glb
exists) as an equirect HDR from a capture point in the room, with the window glass hidden, and writes
assets/hdri/kitchen_window_reflection.hdr (linear radiance, the same units as kitchen_probe.hdr and the lightmaps).

The engine composites it on GLASS_window as a BOX-PROJECTED reflection with Schlick Fresnel (see the README section in
docs/agent-notes/environment-window.md): for a glass fragment p, R = reflect(viewDir, +Z); intersect the ray p + tR with
the parallax box; sample the HDR in direction (hit - capture). Parameters (data, §21) come from content/scene/kitchen.json
-> "window_reflection" when present, else DEFAULTS below; the script prints the block to paste into the engine config.

Orientation: three.js equirect convention, like kitchen_probe.hdr: u = atan(dir.z, dir.x) / 2pi + 0.5,
v = asin(dir.y) / pi + 0.5 (THREE.HDRLoader / RGBELoader texture, default flipY), i.e. +X at the image centre.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake_common as C  # noqa: E402
import kitchen_lib as K  # noqa: E402
from kitchen_lib import B  # noqa: E402

DEFAULTS = dict(
    file="kitchen_window_reflection.hdr",
    capture=[-0.6, 1.40, 1.00],          # where a viewer stands looking at the window (between the default/diorama cams)
    box_min=[-2.60, 0.00, -0.87],        # parallax box = the room AABB, its -Z face pulled back to the glass plane
    box_max=[3.05, 3.00, 4.00],
    intensity=1.0,                       # multiplies Schlick F (F0 = 0.04 per surface)
    surfaces=2,                          # single glazing: front + back surface reflections
    f0=0.04,
)


def params():
    p = dict(DEFAULTS)
    try:
        from kitchen_build import L
        p.update(L.get("window_reflection", {}))
    except Exception as e:  # noqa: BLE001
        print("window_reflection: using defaults", e)
    return p


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    quick = "--quick" in argv
    size = int(argv[argv.index("--size") + 1]) if "--size" in argv else (512 if quick else 1024)
    spp = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else (64 if quick else 256)
    P = params()
    C.cycles(samples=spp, denoise=True)
    C.import_neighbours()
    C.prepare_objects(bake=False)
    C.build_world()
    C.build_lights(C.rig())
    C.window_portal()
    s = bpy.context.scene
    for ob in bpy.data.objects:
        if ob.name == "kitchen_glass":
            ob.hide_render = True                  # the reflection is of the room, never of the glass itself
        if ob.name == "kitchen_emissive":
            ob.visible_camera = True               # bulbs/LED diffusers are what the eye finds in a night window
    # skyline glbs (if imported) sit behind the capture point's view of the window: hide them, the reflection should
    # show the wall/window frame dark, not the city twice
    sky = bpy.data.collections.get("skyline")
    if sky:
        sky.hide_render = True
    cd = bpy.data.cameras.new("reflection")
    cd.type = "PANO"
    cd.panorama_type = "EQUIRECTANGULAR"
    cd.clip_start = 0.01
    o = bpy.data.objects.new("reflection", cd)
    o.location = B(*P["capture"])
    o.rotation_euler = Vector((1, 0, 0)).to_track_quat("-Z", "Y").to_euler()   # centre = +X (three.js), camera up = world up
    # (NB: to_track_quat("-Z", "Z") as in bake_lightmaps.bake_probe is degenerate and rolls the panorama 90 degrees)
    s.collection.objects.link(o)
    s.camera = o
    s.render.resolution_x, s.render.resolution_y = size, size // 2
    s.render.resolution_percentage = 100
    s.render.use_compositing = False
    s.view_settings.view_transform = "Standard"
    s.view_settings.exposure = 0
    s.render.image_settings.file_format = "HDR"
    out = os.path.join(C.HDRI_DIR, P["file"])
    os.makedirs(C.HDRI_DIR, exist_ok=True)
    s.render.filepath = out
    bpy.ops.render.render(write_still=True)
    meta = {k: P[k] for k in ("file", "capture", "box_min", "box_max", "intensity", "surfaces", "f0")}
    meta["size"] = [size, size // 2]
    print("window reflection ->", out)
    print("WINDOW_REFLECTION_JSON", json.dumps(meta))


if __name__ == "__main__":
    main()
