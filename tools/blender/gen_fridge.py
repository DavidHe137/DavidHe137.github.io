"""French-door fridge generator (environment track, unit: fridge). §18: hinged fridge_door node, interior, light_fridge."""
import math
import random

import bmesh
from mathutils import Matrix

import kitchen_lib as K
from gen_cabinetry import knob, place, rot_x_to_z, shaker_front
from kitchen_lib import B, box, lathe, tube


def french_door_fridge(fr, wall_z, counter_x1, G="room"):
    x0, x1, h, zf = fr["x0"], fr["x1"], fr["height"], fr["front_z"]
    zb = wall_z + 0.02
    st = dict(size=0.9, grain="y")
    box("fridge_body", x0, x1, 0.04, h, zb, zf - 0.03, "steel_brushed", G, bevel=0.012, segs=4, uv=st, cull="-z,-y")
    gap, ym, xm = 0.004, 0.74, (x0 + x1) / 2
    box("fridge_door_l", x0 + 0.003, xm - gap / 2, ym + gap, h - 0.003, zf - 0.03, zf, "steel_brushed", G, bevel=0.006, segs=4, uv=st)
    box("fridge_door_r", xm + gap / 2, x1 - 0.003, ym + gap, h - 0.003, zf - 0.03, zf, "steel_brushed", G, bevel=0.006, segs=4, uv=dict(st, offset=(0.4, 0.1)))
    box("freezer_drawer", x0 + 0.003, x1 - 0.003, 0.05, ym - gap, zf - 0.03, zf, "steel_brushed", G, bevel=0.006, segs=4, uv=dict(size=0.9, grain="x"))
    box("fridge_gasket", x0 + 0.01, x1 - 0.01, 0.05, h - 0.01, zf - 0.034, zf - 0.03, "rubber", G, bevel=0)
    box("fridge_kick", x0 + 0.02, x1 - 0.02, 0.0, 0.05, zb + 0.05, zf - 0.06, "toe_kick", G, bevel=0.002)
    for s, hx in ((-1, xm - 0.045), (1, xm + 0.045)):
        tube(f"fridge_handle_{s}", [(hx, 0.95, zf), (hx, 0.95, zf + 0.05), (hx, 0.97, zf + 0.055), (hx, 1.55, zf + 0.055), (hx, 1.57, zf + 0.05), (hx, 1.57, zf)],
             0.011, "steel_brushed", G, segs=24)
    tube("freezer_handle", [(x0 + 0.15, 0.66, zf), (x0 + 0.15, 0.66, zf + 0.05), (x0 + 0.17, 0.66, zf + 0.055), (x1 - 0.17, 0.66, zf + 0.055),
                            (x1 - 0.15, 0.66, zf + 0.05), (x1 - 0.15, 0.66, zf)], 0.011, "steel_brushed", G, segs=24)
    # walnut cabinet over the fridge + finished panel between counter and fridge
    zfc = zf + 0.04
    box("over_fridge_box", x0 - 0.02, x1 + 0.02, h + 0.04, 2.47, zb, zfc - 0.02, "walnut", G, bevel=0.003, uv=dict(size=1.8, grain="y"), cull="-z")
    shaker_front("over_fridge_l", x0 - 0.02, xm - gap / 2, h + 0.06, 2.45, G, "door", "knob", zf=zfc, hinge="l")
    shaker_front("over_fridge_r", xm + gap / 2, x1 + 0.02, h + 0.06, 2.45, G, "door", "knob", zf=zfc, hinge="r")
    box("fridge_panel", counter_x1 + 0.003, x0 - 0.01, 0.0, 2.47, zb, zfc, "walnut", G, bevel=0.003, uv=dict(size=1.8, grain="y"), cull="-z,-y")
