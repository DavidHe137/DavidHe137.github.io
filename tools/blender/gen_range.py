"""Pro range + slim hood generators (environment track, unit: range-hood). Owner: see docs/contracts/environment.md."""
import math
import random

import bmesh
from mathutils import Matrix

import kitchen_lib as K
from gen_cabinetry import knob, place, rot_x_to_z, shaker_front
from kitchen_lib import B, box, lathe, tube


def pro_range(r, counter_y, wall_z, G="cabinets"):
    x0, x1 = r["x0"] + 0.004, r["x1"] - 0.004
    zf = 0.02
    cx = (x0 + x1) / 2
    st = dict(size=0.8)
    box("range_body", x0, x1, 0.12, counter_y - 0.02, wall_z + 0.02, zf - 0.025, "steel_brushed", G, bevel=0.004, uv=dict(st, grain="y"), cull="-z,-y")
    box("range_top", x0, x1, counter_y - 0.02, counter_y, wall_z + 0.02, zf, "steel_brushed", G, bevel=0.004, segs=3, uv=dict(st, grain="x"), cull="-z")
    box("range_guard", x0, x1, counter_y, counter_y + 0.09, wall_z + 0.02, wall_z + 0.06, "steel_brushed", G, bevel=0.004, segs=3, uv=dict(st, grain="x"), cull="-z")
    box("range_kick", x0 + 0.01, x1 - 0.01, 0.0, 0.12, wall_z + 0.06, zf - 0.07, "toe_kick", G, bevel=0.002, cull="-z,-y")
    box("range_panel", x0, x1, 0.78, counter_y - 0.02, zf - 0.025, zf, "steel_brushed", G, bevel=0.003, uv=dict(st, grain="x"))
    kxs = [x0 + 0.08, x0 + 0.22, cx, x1 - 0.22, x1 - 0.08]
    for i, kx in enumerate(kxs):
        rr = 0.024 if i == 2 else 0.021
        place(lathe(f"knob_bezel_{i}", [(0.0, 0.0), (rr + 0.008, 0.0), (rr + 0.008, 0.002), (0.0, 0.003)], "enamel_black", G, segs=40), kx, 0.845, zf, rot_x_to_z())
        # knurled brass knob: 24 shallow flutes on the grip
        prof = [(0.0, 0.0), (0.008, 0.0), (0.008, 0.008), (rr * 0.92, 0.009), (rr, 0.013), (rr, 0.03), (rr * 0.94, 0.036), (0.0, 0.038)]
        o = lathe(f"knob_{i}", prof, "brass", G, segs=72)
        me = o.data
        for v in me.vertices:
            rad = math.hypot(v.co.x, v.co.y)
            if rad > rr * 0.97 and 0.0135 < v.co.z < 0.0295:
                a = math.atan2(v.co.y, v.co.x)
                f = 1 - 0.06 * (0.5 + 0.5 * math.cos(a * 24))
                v.co.x *= f
                v.co.y *= f
        place(o, kx, 0.845, zf + 0.002, rot_x_to_z())
        box(f"knob_mark_{i}", kx - 0.0015, kx + 0.0015, 0.845 + rr * 0.35, 0.845 + rr * 0.9, zf + 0.039, zf + 0.0405, "enamel_black", G, bevel=0)
    box("range_badge", cx - 0.03, cx + 0.03, 0.795, 0.803, zf, zf + 0.0015, "brass", G, bevel=0.0007)
    box("oven_door", x0 + 0.004, x1 - 0.004, 0.125, 0.77, zf - 0.025, zf + 0.004, "steel_brushed", G, bevel=0.004, segs=3, uv=dict(st, grain="y"))
    box("oven_glass", x0 + 0.07, x1 - 0.07, 0.27, 0.58, zf + 0.004, zf + 0.0055, "oven_glass", G, bevel=0.002)
    for s in (-1, 1):
        hx = cx + s * 0.29
        tube(f"oven_post{s}", [(hx, 0.71, zf + 0.004), (hx, 0.71, zf + 0.05)], 0.008, "brass", G, segs=20)
    tube("oven_handle", [(cx - 0.32, 0.71, zf + 0.05), (cx + 0.32, 0.71, zf + 0.05)], 0.011, "steel_brushed", G, segs=28)
    yt = counter_y
    for i, (bx, bz) in enumerate(r["burners"]):
        rr = 0.045 if i in (0, 3) else 0.038
        lathe(f"burner_base_{i}", [(rr + 0.012, yt + 0.0005), (rr + 0.006, yt + 0.004), (rr, yt + 0.005), (rr, yt + 0.02), (rr - 0.004, yt + 0.022), (0.0, yt + 0.022)],
              "brass", G, segs=56, cx=bx, cz=bz)
        lathe(f"burner_cap_{i}", [(0.0, yt + 0.0215), (rr - 0.006, yt + 0.0215), (rr - 0.004, yt + 0.025), (rr - 0.01, yt + 0.029), (0.0, yt + 0.0305)],
              "enamel_black", G, segs=48, cx=bx, cz=bz)
        # flame ports: small notches around the brass head read as a ring of dark dots
        for k in range(16):
            a = 2 * math.pi * k / 16
            px, pz = bx + math.cos(a) * rr, bz + math.sin(a) * rr
            box(f"port_{i}_{k}", px - 0.0015, px + 0.0015, yt + 0.012, yt + 0.016, pz - 0.0015, pz + 0.0015, "rubber", G, bevel=0)
    gt = r["grate_top"]
    gb = gt - 0.018
    zmid = (r["burners"][0][1] + r["burners"][2][1]) / 2
    for gi, (gx0, gx1) in enumerate(((x0 + 0.01, cx - 0.003), (cx + 0.003, x1 - 0.01))):
        gz0, gz1 = wall_z + 0.08, zf - 0.03
        w = 0.016
        cb = dict(bevel=0.0045, segs=3)
        box(f"grate{gi}_l", gx0, gx0 + w, gb, gt, gz0, gz1, "cast_iron", G, **cb)
        box(f"grate{gi}_r", gx1 - w, gx1, gb, gt, gz0, gz1, "cast_iron", G, **cb)
        box(f"grate{gi}_b", gx0, gx1, gb, gt, gz0, gz0 + w, "cast_iron", G, **cb)
        box(f"grate{gi}_f", gx0, gx1, gb, gt, gz1 - w, gz1, "cast_iron", G, **cb)
        box(f"grate{gi}_m", gx0, gx1, gb, gt, zmid - w / 2, zmid + w / 2, "cast_iron", G, **cb)
        for (bx, bz) in r["burners"]:
            if not gx0 < bx < gx1:
                continue
            for dx in (1, -1):
                a, b = bx + dx * 0.03, (gx1 if dx > 0 else gx0)
                box(f"finger_{bx}_{bz}_{dx}", min(a, b), max(a, b), gb, gt, bz - w / 2, bz + w / 2, "cast_iron", G, **cb)
            for dz in (1, -1):
                far = zmid if (dz > 0) == (bz < zmid) else (gz1 if dz > 0 else gz0)
                a = bz + dz * 0.03
                box(f"finger_{bx}_{bz}_{dz}z", bx - w / 2, bx + w / 2, gb, gt, min(a, far), max(a, far), "cast_iron", G, **cb)
        for fx in (gx0 + 0.006, gx1 - 0.006):
            for fz in (gz0 + 0.006, gz1 - 0.006):
                box(f"gfoot{gi}_{fx:.3f}_{fz:.3f}", fx - 0.005, fx + 0.005, yt, gb, fz - 0.005, fz + 0.005, "rubber", G, bevel=0.002)
    for i, (bx, bz) in enumerate(r["burners"]):
        K.socket(f"socket_burner_{i}", (bx, gt, bz))



def slim_hood(h, wall_z, ceiling, G="cabinets"):
    """Low-profile stainless canopy (underside y0) with baffle filters, two task lights and a chimney cover."""
    x0, x1, y0, d = h["x0"], h["x1"], h["y0"], h["depth"]
    zf = wall_z + d
    st = dict(size=0.8, grain="x")
    box("hood_canopy", x0, x1, y0, y0 + 0.07, wall_z, zf, "steel_brushed", G, bevel=0.005, segs=3, uv=st, cull="-z")
    box("hood_lip", x0 + 0.004, x1 - 0.004, y0 - 0.004, y0, zf - 0.03, zf - 0.004, "steel_brushed", G, bevel=0.002, uv=st)
    c0, c1 = h["chimney"]
    box("hood_chimney", c0, c1, y0 + 0.07, ceiling, wall_z, wall_z + 0.26, "steel_brushed", G, bevel=0.004, segs=3, uv=dict(size=0.8, grain="y"), cull="-z,+y")
    nf = 3
    for i in range(nf):
        fx0 = x0 + 0.05 + i * (x1 - x0 - 0.10) / nf
        fx1 = fx0 + (x1 - x0 - 0.10) / nf - 0.012
        box(f"filter_frame_{i}", fx0, fx1, y0 - 0.002, y0 + 0.002, wall_z + 0.07, zf - 0.12, "steel_brushed", G, bevel=0.001, uv=st)
        for j in range(10):
            bx = fx0 + (fx1 - fx0) * (j + 0.5) / 10
            box(f"baffle_{i}_{j}", bx - 0.006, bx + 0.006, y0 - 0.01, y0 - 0.002, wall_z + 0.08, zf - 0.13, "steel_brushed", G, bevel=0.002, uv=dict(size=0.8, grain="z"))
    for i, lx in enumerate((x0 + 0.12, x1 - 0.12)):
        lathe(f"hood_lamp_{i}", [(0.0, y0 - 0.003), (0.026, y0 - 0.003)], "EMIT_led", "emissive", segs=32, cx=lx, cz=zf - 0.07)
        lathe(f"hood_lamp_ring_{i}", [(0.026, y0 - 0.0025), (0.033, y0 - 0.003), (0.033, y0 + 0.001)], "steel_brushed", G, segs=32, cx=lx, cz=zf - 0.07)
