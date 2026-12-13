"""Fixture generators (environment track, SPEC §13): enamel pendant, recessed downlight, wall plates, runner rug and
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
