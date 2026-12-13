"""Fixture and appliance generators (environment track, SPEC §13): pro range, slim hood, undermount sink,
gooseneck faucet, French-door fridge, enamel pendant, recessed downlight, wall plates, runner rug and
cast-iron column radiator. glTF-space metres; sizes from docs/facts/environment.json."""
import math
import random

import bmesh
from mathutils import Matrix

import kitchen_lib as K
from gen_cabinetry import knob, place, rot_x_to_z, shaker_front
from kitchen_lib import B, box, lathe, tube

rnd = random.Random(7)


# ------------------------------------------------------------------------------------------ range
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


# ------------------------------------------------------------------------------------------ sink / faucet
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


# ------------------------------------------------------------------------------------------ fridge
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


# ------------------------------------------------------------------------------------------ lighting fixtures
def enamel_pendant(i, x, z, rim_y, R, ceiling, G="room"):
    H = R
    y = rim_y
    prof = [(0.035, y + H + 0.004)] + [(max(R * math.sin(k / 16 * math.pi / 2), 0.035), y + H * math.cos(k / 16 * math.pi / 2)) for k in range(2, 17)] + [(R + 0.004, y - 0.004)]
    lathe(f"pendant_shade_{i}", prof, "enamel_black", G, segs=64, cx=x, cz=z)
    inner = [(R - 0.002, y - 0.003)] + [(max(R * math.sin(k / 16 * math.pi / 2) - 0.003, 0.03), y + (H - 0.004) * math.cos(k / 16 * math.pi / 2)) for k in range(16, 1, -1)]
    lathe(f"pendant_inner_{i}", inner, "enamel_white", G, segs=64, cx=x, cz=z)
    lathe(f"pendant_rim_{i}", [(R - 0.003, y - 0.0035), (R + 0.0045, y - 0.0045), (R + 0.0045, y - 0.001)], "brass", G, segs=64, cx=x, cz=z)
    lathe(f"pendant_cup_{i}", [(0.0, y + H + 0.06), (0.022, y + H + 0.06), (0.024, y + H + 0.01), (0.03, y + H), (0.0, y + H)], "brass", G, segs=40, cx=x, cz=z)
    tube(f"pendant_cord_{i}", [(x, y + H + 0.06, z), (x, ceiling - 0.03, z)], 0.0035, "cord", G, segs=12)
    lathe(f"pendant_canopy_{i}", [(0.0, ceiling - 0.035), (0.01, ceiling - 0.035), (0.055, ceiling - 0.02), (0.06, ceiling - 0.004), (0.06, ceiling)], "brass", G, segs=48, cx=x, cz=z)
    bulb = [(0.0, y + 0.06)] + [(0.045 * math.sin(k / 12 * math.pi), y + 0.105 - 0.045 * math.cos(k / 12 * math.pi)) for k in range(1, 12)] + [(0.012, y + 0.15), (0.0, y + 0.15)]
    lathe(f"pendant_bulb_{i}", bulb, "EMIT_bulb", "emissive", segs=32, cx=x, cz=z)


def recessed_downlight(i, x, z, ceiling, G="room"):
    lathe(f"dl_lens_{i}", [(0.0, ceiling - 0.045), (0.035, ceiling - 0.045)], "EMIT_downlight", "emissive", segs=32, cx=x, cz=z)
    lathe(f"dl_baffle_{i}", [(0.036, ceiling - 0.046), (0.045, ceiling - 0.01), (0.046, ceiling - 0.004)], "enamel_black", G, segs=40, cx=x, cz=z)
    lathe(f"dl_trim_{i}", [(0.046, ceiling - 0.004), (0.058, ceiling - 0.004), (0.060, ceiling - 0.001), (0.060, ceiling)], "enamel_white", G, segs=40, cx=x, cz=z)


def wall_plate(i, p, wall_z, G="cabinets"):
    x, y, kind = p["x"], p["y"], p["kind"]
    zt = wall_z + (0.008 if p.get("on", "tile") == "tile" else 0.0)
    box(f"plate_{i}", x - 0.035, x + 0.035, y - 0.0575, y + 0.0575, zt, zt + 0.006, "porcelain", G, bevel=0.002, segs=2)
    if kind == "outlet":
        for dy in (-0.019, 0.019):
            box(f"rec_{i}_{dy}", x - 0.017, x + 0.017, y + dy - 0.0145, y + dy + 0.0145, zt + 0.006, zt + 0.009, "porcelain", G, bevel=0.0015, segs=2)
            for dx in (-0.006, 0.006):
                box(f"slot_{i}_{dy}_{dx}", x + dx - 0.0012, x + dx + 0.0012, y + dy + 0.001, y + dy + 0.0075, zt + 0.0085, zt + 0.0092, "rubber", G, bevel=0)
            box(f"gnd_{i}_{dy}", x - 0.0018, x + 0.0018, y + dy - 0.009, y + dy - 0.005, zt + 0.0085, zt + 0.0092, "rubber", G, bevel=0)
    else:
        for dx in (-0.012, 0.012):
            box(f"tog_{i}_{dx}", x + dx - 0.004, x + dx + 0.004, y - 0.002, y + 0.016, zt + 0.006, zt + 0.016, "brass", G, bevel=0.0018, segs=2)
    for dy in (-0.045, 0.045):
        place(lathe(f"screw_{i}_{dy}", [(0.0, 0.0), (0.003, 0.0), (0.0028, 0.001), (0.0, 0.0016)], "brass", G, segs=12), x, y + dy, zt + 0.006, rot_x_to_z())


# ------------------------------------------------------------------------------------------ dressing
def runner_rug(rg, G="room"):
    rx0, rx1, rz0, rz1 = rg["x0"], rg["x1"], rg["z0"], rg["z1"]
    o = box("rug", rx0, rx1, 0.0, 0.008, rz0, rz1, "rug_runner", G, bevel=0.003, segs=2, cull="-y")
    me = o.data
    uvl = me.uv_layers["UVMap"]
    for p in me.polygons:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = ((co.x - rx0) / (rx1 - rx0), 1 - ((-co.y) - rz0) / (rz1 - rz0))
    for x in (rx0, rx1):
        s = -1 if x == rx0 else 1
        n = 26
        for k in range(n):
            z = rz0 + 0.02 + (rz1 - rz0 - 0.04) * (k + 0.5) / n
            j = (rnd.random() - 0.5) * 0.012
            tube(f"fringe_{s}_{k}", [(x, 0.004, z), (x + s * 0.025, 0.002, z + j * 0.5), (x + s * (0.05 + rnd.random() * 0.012), 0.0015, z + j)],
                 0.0022, "rug_runner", G, segs=6, caps=True)


def column_radiator(rd, G="room"):
    x0, z0, secs = rd["x"], rd["z0"], rd["sections"]
    pitch = 0.064
    for k in range(secs):
        zc = z0 + k * pitch
        for dx in (-0.035, 0.035):
            box(f"rad_col_{k}_{dx}", x0 + 0.09 + dx - 0.016, x0 + 0.09 + dx + 0.016, 0.16, 0.80, zc - 0.026, zc + 0.026, "radiator_paint", G, bevel=0.012, segs=4)
        box(f"rad_web_{k}", x0 + 0.06, x0 + 0.12, 0.20, 0.76, zc - 0.012, zc + 0.012, "radiator_paint", G, bevel=0.004, segs=2)
        for y in (0.18, 0.78):
            box(f"rad_hub_{k}_{y}", x0 + 0.03, x0 + 0.15, y - 0.028, y + 0.028, zc - 0.033, zc + 0.033, "radiator_paint", G, bevel=0.012, segs=3)
        for fy in (0.0,):
            if k in (0, secs - 1):
                box(f"rad_foot_{k}", x0 + 0.05, x0 + 0.13, 0.0, 0.16, zc - 0.02, zc + 0.02, "radiator_paint", G, bevel=0.008, segs=2)
    zl = z0 + (secs - 1) * pitch
    tube("rad_pipe", [(x0 + 0.09, 0.0, z0 - 0.09), (x0 + 0.09, 0.15, z0 - 0.09), (x0 + 0.09, 0.18, z0 - 0.06), (x0 + 0.09, 0.18, z0 - 0.03)], 0.016, "radiator_paint", G, segs=20)
    tube("rad_valve_stem", [(x0 + 0.09, 0.78, zl + 0.03), (x0 + 0.09, 0.78, zl + 0.06), (x0 + 0.09, 0.83, zl + 0.06)], 0.011, "radiator_paint", G, segs=16)
    lathe("rad_valve", [(0.0, 0.83), (0.012, 0.83), (0.012, 0.86), (0.03, 0.865), (0.03, 0.88), (0.0, 0.885)], "brass", G, segs=24, cx=x0 + 0.09, cz=zl + 0.06)


def coat_rail(cr, G="room"):
    """Walnut peg rail with brass hooks on the left wall (rain jacket / umbrella live here, props track)."""
    x, z0, z1, y = cr["x"], cr["z0"], cr["z1"], cr["y"]
    box("coat_rail", x, x + 0.022, y - 0.045, y + 0.045, z0, z1, "walnut", G, bevel=0.004, segs=3, uv=dict(size=1.8, grain="z"), cull="-x")
    n = 4
    for k in range(n):
        z = z0 + 0.09 + (z1 - z0 - 0.18) * k / (n - 1)
        tube(f"coat_hook_{k}", [(x + 0.022, y, z), (x + 0.06, y - 0.004, z), (x + 0.085, y + 0.01, z), (x + 0.09, y + 0.035, z)], 0.0045, "brass", G, segs=12)
        lathe(f"coat_hook_ball_{k}", [(0.0, -0.007), (0.007, -0.004), (0.007, 0.004), (0.0, 0.007)], "brass", G, segs=16, cx=x + 0.09, cy=y + 0.04, cz=z)
