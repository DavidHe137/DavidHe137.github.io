"""Sink, faucet and compost bin generators (environment track, unit: sink). §18: faucet_lever is a separate pivoted node."""
import math
import random

import bmesh
from mathutils import Matrix

import kitchen_lib as K
from gen_cabinetry import knob, place, rot_x_to_z, shaker_front
from kitchen_lib import B, box, lathe, tube


def undermount_sink(s, counter_y, counter_t, G="counter"):
    yb = counter_y - counter_t
    o = box("sink_bowl", s["x0"], s["x1"], yb - s["depth"], yb + 0.002, s["z0"], s["z1"], "steel_brushed", G, bevel=0.03, segs=8, harden=False)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z > 0.9 and f.calc_center_median().z > yb], context="FACES")
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    m = o.modifiers.new("solid", "SOLIDIFY")
    m.thickness = 0.0015
    K.apply_mods(o)
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(50))
    K.world_uv(o, size=0.6)
    cx, cz = (s["x0"] + s["x1"]) / 2, (s["z0"] + s["z1"]) / 2 + 0.06
    yd = yb - s["depth"] + 0.0015
    lathe("drain", [(0.0, yd - 0.004), (0.028, yd - 0.004), (0.03, yd), (0.042, yd + 0.0015), (0.044, yd)], "steel_brushed", G, segs=40, cx=cx, cz=cz)
    for k in range(8):  # strainer slots
        a = math.pi * k / 8
        box(f"drain_slot_{k}", cx + math.cos(a) * 0.004 - 0.0012, cx + math.cos(a) * 0.022 + 0.0012, yd - 0.0035, yd - 0.003,
            cz - 0.0012, cz + 0.0012, "rubber", G, bevel=0) if k % 2 == 0 else None



def gooseneck_faucet(f, counter_y, G="counter"):
    fx, fz = f["x"], f["z"]
    cy0 = counter_y
    lathe("faucet_base", [(0.0, cy0), (0.03, cy0), (0.03, cy0 + 0.006), (0.024, cy0 + 0.012), (0.019, cy0 + 0.03), (0.0175, cy0 + 0.06), (0.0, cy0 + 0.06)],
          "brass", G, segs=40, cx=fx, cz=fz)
    pts = [(fx, cy0 + 0.05, fz), (fx, cy0 + 0.30, fz)]
    R = 0.13
    cy, cz2 = cy0 + 0.30, fz + R
    for i in range(1, 25):
        a = math.pi * i / 24
        pts.append((fx, cy + R * math.sin(a), cz2 - R * math.cos(a)))
    pts.append((fx, cy - 0.06, cz2 + R))
    tube("faucet_neck", pts, lambda t: 0.0135 if t < 0.25 else 0.0135 - 0.003 * (t - 0.25) / 0.75, "brass", G, segs=28)
    lathe("faucet_spout", [(0.0, -0.001), (0.0118, -0.001), (0.012, 0.012), (0.0, 0.012)], "brass", G, segs=28, cx=fx, cy=cy - 0.072, cz=cz2 + R)
    lathe("aerator", [(0.0, 0.0), (0.008, 0.0), (0.0, 0.0002)], "rubber", G, segs=20, cx=fx, cy=cy - 0.0725, cz=cz2 + R)
    o = lathe("faucet_valve", [(0.0, 0.0), (0.016, 0.0), (0.016, 0.03), (0.012, 0.036), (0.0, 0.036)], "brass", G, segs=32)
    o.data.transform(Matrix.Rotation(math.radians(-90), 4, "Y"))
    o.data.transform(Matrix.Translation(B(fx + 0.014, cy0 + 0.16, fz)))
    tube("faucet_lever", [(fx + 0.05, cy0 + 0.16, fz), (fx + 0.07, cy0 + 0.17, fz + 0.01), (fx + 0.10, cy0 + 0.215, fz + 0.025)], lambda t: 0.006 - 0.002 * t, "brass", G, segs=18)
