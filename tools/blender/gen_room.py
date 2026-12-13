"""Room-shell generators (environment track, SPEC §13): floor, ceiling, walls, baseboards, timber beams,
the thick painted-brick back wall with its window opening, and the tiled backsplash."""
import kitchen_lib as K
from kitchen_lib import box, tube


def shell(r, wall_z, wall_back, G="room"):
    x0, x1, z1, c = r["x0"], r["x1"], r["z1"], r["ceiling"]
    box("floor", x0, x1, -0.05, 0.0, wall_z, z1, "oak_floor", G, bevel=0, uv=dict(size=1.7, grain="z"), cull="-y,-x,+x,-z,+z")
    # timber plank decking between the beams (original warehouse floor above), boards running along z
    box("ceiling", x0, x1, c, c + 0.05, wall_z, z1, r.get("ceiling_material", "plaster"), G, bevel=0, uv=dict(size=1.7, grain="z"), cull="+y,-x,+x,-z,+z")
    dw = r.get("doorway")
    if dw:
        # left wall with a doorway into a dim hallway (depth beyond the frame edge)
        za, zb, hh = dw["z0"], dw["z1"], dw["height"]
        for nm, a in (("wall_left_a", (wall_back, za)), ("wall_left_b", (zb, z1))):
            box(nm, x0 - 0.12, x0, 0, c, a[0], a[1], "plaster", G, bevel=0, uv=dict(size=2.0), cull="-x,+y,-y")
        box("wall_left_head", x0 - 0.12, x0, hh, c, za, zb, "plaster", G, bevel=0, uv=dict(size=2.0), cull="-x,+y")
        # painted casing around the opening
        t = 0.018
        box("casing_l", x0, x0 + t, 0, hh + 0.09, za - 0.09, za, "paint_trim", G, bevel=0.004, segs=3)
        box("casing_r", x0, x0 + t, 0, hh + 0.09, zb, zb + 0.09, "paint_trim", G, bevel=0.004, segs=3)
        box("casing_t", x0, x0 + t + 0.004, hh, hh + 0.11, za - 0.1, zb + 0.1, "paint_trim", G, bevel=0.004, segs=3)
        box("jamb_l", x0 - 0.12, x0, 0, hh, za, za + 0.012, "paint_trim", G, bevel=0.002)
        box("jamb_r", x0 - 0.12, x0, 0, hh, zb - 0.012, zb, "paint_trim", G, bevel=0.002)
        box("jamb_t", x0 - 0.12, x0, hh - 0.012, hh, za, zb, "paint_trim", G, bevel=0.002)
        # the hallway: continuing floor, side walls, a far wall, low ceiling
        hx = x0 - 0.12
        box("hall_floor", hx - 1.6, hx, -0.05, 0.0, za - 0.6, zb + 0.6, "oak_floor", G, bevel=0, uv=dict(size=1.7, grain="x"), cull="-y")
        box("hall_wall_n", hx - 1.6, hx, 0, hh + 0.4, za - 0.62, za - 0.6, "plaster", G, bevel=0, uv=dict(size=2.0))
        box("hall_wall_s", hx - 1.6, hx, 0, hh + 0.4, zb + 0.6, zb + 0.62, "plaster", G, bevel=0, uv=dict(size=2.0))
        box("hall_wall_w", hx - 1.62, hx - 1.6, 0, hh + 0.4, za - 0.6, zb + 0.6, "plaster", G, bevel=0, uv=dict(size=2.0))
        box("hall_ceiling", hx - 1.6, hx, hh + 0.4, hh + 0.45, za - 0.6, zb + 0.6, "plaster", G, bevel=0, uv=dict(size=2.0))
    else:
        box("wall_left", x0 - 0.1, x0, 0, c, wall_back, z1, "plaster", G, bevel=0, uv=dict(size=2.0), cull="-x,+y,-y,-z,+z")
    box("wall_right", x1, x1 + 0.1, 0, c, wall_z, z1, "plaster", G, bevel=0, uv=dict(size=2.0), cull="+x,+y,-y,-z,+z")
    box("wall_front", x0, x1, 0, c, z1, z1 + 0.1, "plaster", G, bevel=0, uv=dict(size=2.0), cull="+z,+y,-y,-x,+x")
    return dict(x0=x0, x1=x1, z1=z1, c=c)


def baseboards(r, z_right_start, G="room"):
    x0, x1, z1 = r["x0"], r["x1"], r["z1"]
    dw = r.get("doorway")
    left = [("bb_left", (x0, x0 + 0.016, 0, 0.13, -0.66, dw["z0"] - 0.09)), ("bb_left2", (x0, x0 + 0.016, 0, 0.13, dw["z1"] + 0.09, z1))] if dw else \
        [("bb_left", (x0, x0 + 0.016, 0, 0.13, -0.66, z1))]
    for nm, a in left + [ ("bb_right", (x1 - 0.016, x1, 0, 0.13, z_right_start, z1)),
                  ("bb_front", (x0, x1, 0, 0.13, z1 - 0.016, z1))]:
        box(nm, *a, "paint_trim", G, bevel=0.003)
        box(nm + "_cap", a[0], a[1] + 0.005 if nm != "bb_right" else a[1], 0.13, 0.145, a[4], a[5] + (0.0 if nm != "bb_front" else 0),
            "paint_trim", G, bevel=0.004, segs=3)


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
        o = box(nm, x0, x1, y0, y1, back, t, bw["material"], G, bevel=0, uv=dict(size=1.3, offset=(0.13, 0.37)), cull="-z,+z")
        K.grid_plane(nm + "_face", x0, x1, y0, y1, t, bw["material"], G, step=0.06, uv=dict(size=1.3, offset=(0.13, 0.37)))
        o.data.materials.append(K.mat("plaster"))
        for p in o.data.polygons:
            c = p.center
            # reveal returns are brick too (warehouse openings), only the far/hidden faces get plaster
            if p.normal.y > 0.9:
                p.material_index = 1
        K.world_uv(o, size=1.3, offset=(0.13, 0.37))
    for nm, pts in (("bead_l", [(w["x0"], w["y0"], t), (w["x0"], w["y1"], t)]), ("bead_r", [(w["x1"], w["y0"], t), (w["x1"], w["y1"], t)]),
                    ("bead_t", [(w["x0"], w["y1"], t), (w["x1"], w["y1"], t)])):
        tube(nm, pts, 0.008, "plaster", G, segs=12, caps=True)


def backsplash(spec, counter_y, wall_z, G="counter"):
    zt = wall_z + 0.008
    for i, (x0, x1, ytop) in enumerate(spec["bands"]):
        box(f"tile_{i}", x0, x1, counter_y, ytop, wall_z, zt, spec["material"], G, bevel=0.0,
            uv=dict(size=1.27, grain="x", offset=(0.31, 0.0)), cull="-z,-y")


def wall_grime(x, y, ceiling, hood):
    """Multiplier for the painted brick: soot plume above the range, dust toward the ceiling, gentle mottling."""
    import math
    g = 1.0
    hx = (hood["x0"] + hood["x1"]) / 2
    if y > hood["y0"]:
        k = math.exp(-((x - hx) / (0.45 + 0.25 * (y - hood["y0"]))) ** 2) * min(1.0, (y - hood["y0"]) / 0.5)
        g *= 1 - 0.22 * k
    g *= 1 - 0.14 * max(0.0, (y - (ceiling - 0.6)) / 0.6) ** 1.5
    g *= 1 - 0.05 * max(0.0, 1 - y / 0.35)
    g *= 1 + 0.035 * math.sin(x * 2.1 + 0.7 * math.sin(y * 1.3)) * math.sin(y * 1.7 + x * 0.4)
    return g


def apply_wall_grime(o, ceiling, hood, brick_name="brick_paint"):
    me = o.data
    ca = me.color_attributes.get("Col") or me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    idx = [i for i, m in enumerate(me.materials) if m and m.name == brick_name]
    for p in me.polygons:
        for li in p.loop_indices:
            if p.material_index in idx:
                co = me.vertices[me.loops[li].vertex_index].co
                g = wall_grime(co.x, co.z, ceiling, hood)
                ca.data[li].color = (g, g * 0.985, g * 0.96, 1.0)
            else:
                ca.data[li].color = (1, 1, 1, 1)
