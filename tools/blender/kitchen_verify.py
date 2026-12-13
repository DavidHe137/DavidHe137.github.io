"""Socket / walkable-surface verification (SPEC §23a: nothing floats or sinks).

    blender -b assets/build/kitchen.blend -P tools/blender/kitchen_verify.py

Every socket that sits ON something (counter, sill, ledge, shelf, grate, bowl floor, fridge shelf) is ray-cast
against the built geometry: a ray from 5 cm above straight down must hit within TOL of the socket's height. Wall
sockets (posters, overflow prints) are checked with a ray from in front of them toward -Z (or the socket's -local Z).
Prints a table and exits non-zero when anything is off, so it can gate a build.
"""
import sys

import bpy
from mathutils import Vector

TOL = 0.003
DOWN = ("socket_burner_", "socket_board_center", "socket_window_sill", "socket_record_player", "socket_rope_anchor",
        "socket_napper_towel", "socket_sink_rim", "socket_dish_rack", "socket_range_ledge", "socket_sink_basin",
        "socket_fridge_shelf_", "socket_egg_carton", "socket_letterboard")
FACE = ("socket_poster_4", "socket_poster_5", "socket_fridge_overflow_")
# sockets that are deliberately in the air (handles, stream, light, lean frames on the ledge, bin opening)
SKIP = ("socket_tap_stream", "socket_faucet_lever_tip", "light_fridge", "socket_fridge_handle_low_", "socket_oven_handle",
        "socket_bin", "socket_poster_0", "socket_poster_1", "socket_poster_2", "socket_poster_3", "socket_drain")


def main():
    dg = bpy.context.evaluated_depsgraph_get()
    scene = bpy.context.scene
    # glass and emissive geometry are not surfaces anything rests on
    for o in bpy.data.objects:
        if o.name in ("kitchen_glass", "kitchen_emissive"):
            o.hide_set(True)
            o.hide_viewport = True
    dg.update()
    bad, rows = [], []
    for e in sorted((o for o in bpy.data.objects if o.type == "EMPTY" and (o.name.startswith("socket_") or o.name.startswith("light_"))), key=lambda o: o.name):
        p = e.matrix_world.translation.copy()
        n = e.name
        if n.startswith(SKIP):
            continue
        if n.startswith(DOWN):
            q = p + Vector((0.075, 0, 0)) if n.startswith("socket_burner_") else p   # grate finger, not the open burner centre
            hit, loc, *_ = scene.ray_cast(dg, q + Vector((0, 0, 0.05)), Vector((0, 0, -1)), distance=0.2)
            err = (loc.z - p.z) if hit else None
            what = "down"
        elif n.startswith(FACE):
            d = (e.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()  # glTF -Z (into the surface) = Blender +Y
            hit, loc, *_ = scene.ray_cast(dg, p - d * 0.05, d, distance=0.2)
            err = ((loc - p).dot(d)) if hit else None
            what = "into"
        else:
            continue
        ok = err is not None and abs(err) <= TOL
        rows.append(f"{'OK ' if ok else 'BAD'} {n:32s} {what:5s} {('%+.4f m' % err) if err is not None else 'no hit'}")
        if not ok:
            bad.append(n)
    print("\n".join(rows))
    print(f"\n{len(rows) - len(bad)}/{len(rows)} sockets within {TOL * 1000:.0f} mm of their surface")
    if bad:
        print("OFF:", ", ".join(bad))
        sys.exit(1)


main()
