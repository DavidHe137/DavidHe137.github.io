"""Room-shell generators (environment track, SPEC §13): floor, ceiling, walls, baseboards, timber beams,
the thick painted-brick back wall with its window opening, and the tiled backsplash."""
import kitchen_lib as K
from kitchen_lib import box, tube


def shell(r, wall_z, wall_back, G="room"):
    x0, x1, z1, c = r["x0"], r["x1"], r["z1"], r["ceiling"]
    box("floor", x0, x1, -0.05, 0.0, wall_z, z1, "oak_floor", G, bevel=0, uv=dict(size=1.7, grain="z"), cull="-y,-x,+x,-z,+z")
    box("ceiling", x0, x1, c, c + 0.05, wall_z, z1, "plaster", G, bevel=0, uv=dict(size=2.0), cull="+y,-x,+x,-z,+z")
    box("wall_left", x0 - 0.1, x0, 0, c, wall_back, z1, "plaster", G, bevel=0, uv=dict(size=2.0), cull="-x,+y,-y,-z,+z")
    box("wall_right", x1, x1 + 0.1, 0, c, wall_z, z1, "plaster", G, bevel=0, uv=dict(size=2.0), cull="+x,+y,-y,-z,+z")
    box("wall_front", x0, x1, 0, c, z1, z1 + 0.1, "plaster", G, bevel=0, uv=dict(size=2.0), cull="+z,+y,-y,-x,+x")
    return dict(x0=x0, x1=x1, z1=z1, c=c)


def baseboards(r, z_right_start, G="room"):
    x0, x1, z1 = r["x0"], r["x1"], r["z1"]
    for nm, a in (("bb_left", (x0, x0 + 0.016, 0, 0.13, -0.66, z1)), ("bb_right", (x1 - 0.016, x1, 0, 0.13, z_right_start, z1)),
                  ("bb_front", (x0, x1, 0, 0.13, z1 - 0.016, z1))):
        box(nm, *a, "paint_trim", G, bevel=0.003)
        box(nm + "_cap", a[0] - (0.004 if nm != "bb_right" else 0), a[1] + (0.004 if nm == "bb_right" else 0), 0.13, 0.145,
            a[4] - (0.004 if nm == "bb_front" else 0), a[5], "paint_trim", G, bevel=0.004, segs=3)


def beams(r, G="room"):
    c = r["ceiling"]
    for i, z in enumerate(r["beams_z"]):
        box(f"beam_{i}", r["x0"], r["x1"], c - r["beam_h"], c, z - r["beam_w"] / 2, z + r["beam_w"] / 2, "beam_wood", G, bevel=0.01, segs=3,
            uv=dict(size=1.83, grain="x"), cull="+y,-x,+x")


def back_wall(r, bw, w, G="wall"):
    t, back = bw["z"], bw["z"] - bw["thickness"]
    pieces = [("bw_left", r["x0"], w["x0"], 0, r["ceiling"]), ("bw_below", w["x0"], w["x1"], 0, w["y0"]),
              ("bw_above", w["x0"], w["x1"], w["y1"], r["ceiling"]), ("bw_right", w["x1"], r["x1"], 0, r["ceiling"])]
    for nm, x0, x1, y0, y1 in pieces:
        o = box(nm, x0, x1, y0, y1, back, t, bw["material"], G, bevel=0, uv=dict(size=1.3, offset=(0.13, 0.37)), cull="-z")
        o.data.materials.append(K.mat("plaster"))
        for p in o.data.polygons:
            c = p.center
            if not (p.normal.y < -0.9 and abs(-c.y - t) < 1e-4):
                p.material_index = 1  # reveal returns are plaster
        K.world_uv(o, size=1.3, offset=(0.13, 0.37))
    for nm, pts in (("bead_l", [(w["x0"], w["y0"], t), (w["x0"], w["y1"], t)]), ("bead_r", [(w["x1"], w["y0"], t), (w["x1"], w["y1"], t)]),
                    ("bead_t", [(w["x0"], w["y1"], t), (w["x1"], w["y1"], t)])):
        tube(nm, pts, 0.008, "plaster", G, segs=12, caps=True)


def backsplash(spec, counter_y, wall_z, G="counter"):
    zt = wall_z + 0.008
    for i, (x0, x1, ytop) in enumerate(spec["bands"]):
        box(f"tile_{i}", x0, x1, counter_y, ytop, wall_z, zt, spec["material"], G, bevel=0.0,
            uv=dict(size=1.27, grain="x", offset=(0.31, 0.0)), cull="-z,-y")
