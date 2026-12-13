"""Room-shell generators (environment track, SPEC §13): floor, ceiling, walls, baseboards, timber beams,
the thick painted-brick back wall with its window opening, and the tiled backsplash."""
import math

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


def materials():
    """Materials introduced by the window-wall unit (the lead's kitchen_build calls this after its own materials()).
    Redefines brick_paint with the real-size common-bond texture from tools/blender/tex_window.py."""
    d = K.define
    d("brick_paint", col="window_brick_col.jpg", orm="window_brick_orm.jpg", nrm="window_brick_nrm.jpg", nrm_strength=1.0, vcol=True)
    d("brick_exterior", col="window_brick_ext_col.jpg", orm="window_brick_ext_orm.jpg", nrm="window_brick_ext_nrm.jpg")
    d("bluestone", base=(0.055, 0.06, 0.066, 1), rough=0.3, orm="grunge_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.5, ao=False)
    d("steel_lintel", col="window_steel_col.jpg", orm="window_steel_orm.jpg", nrm="window_steel_nrm.jpg", nrm_strength=0.8, ao=False,
      tint=(2.4, 2.1, 1.9, 1))
    d("beam_timber", col="window_beam_col.jpg", orm="window_beam_orm.jpg", nrm="window_beam_nrm.jpg", nrm_strength=1.0)
    import gen_steel_window as GW
    GW.materials()


BRICK_UV = 1.2768        # = tex_window.BRICK_TILE (6 stretchers x 18 courses)
BEAM_UV = 1.6


def brick_uv_offset(r, w):
    """UV offset so that a bed joint lands exactly on the window sill and a perpend on the left jamb (masonry openings
    are laid to whole courses)."""
    c = 18.0
    ov = (math.ceil(w["y0"] / BRICK_UV * c) / c) - w["y0"] / BRICK_UV
    ou = (math.ceil(w["x0"] / BRICK_UV * 6) / 6) - w["x0"] / BRICK_UV + 0.5 / 6 * 0.5
    return (ou, ov)


def brick_uv(o, size, offset, wall_z, x_left, x_right):
    """UV0 for brick that wraps the window arrises like real header/stretcher returns: the room face maps (x, y), the
    reveals continue u from the arris into the wall depth, so bed joints and perpends run unbroken round the corner."""
    me = o.data
    uvl = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    ou, ov = offset
    for p in me.polygons:
        nx, ny, nz = p.normal.x, p.normal.z, -p.normal.y
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            x, y, z = co.x, co.z, -co.y
            if abs(nx) > max(abs(ny), abs(nz)):
                u = x_left + (wall_z - z) if nx > 0 else x_right - (wall_z - z)
                v = y
            elif abs(ny) > abs(nz):
                u, v = x, z
            else:
                u, v = x, y
            uvl.data[li].uv = (u / size + ou, v / size + ov)


def _rng_jitter(seed):
    import random
    return random.Random(seed)


def beams(r, G="room", wall_z=None):
    """Rough-sawn heavy-timber beams (mill construction): chamfered arrises, subdivided along the span and bowed/twisted a
    few mm (creep sag), checked faces from the texture, a bolted steel flitch-plate repair, strap hangers at the side walls.
    Layout (data, kitchen.json -> room): "beams_z" = beams running along x (parallel to the window wall), and/or
    "beams_x" = beams running along z that bear into pockets in the brick back wall on steel bearing plates."""
    c = r["ceiling"]
    for i, z in enumerate(r.get("beams_z", [])):
        _beam(r, G, f"beam_{i}", r["x0"], r["x1"], z, i, ends=("strap", "strap"))
    for i, x in enumerate(r.get("beams_x", [])):
        n0 = len(K.PARTS)
        za = (wall_z if wall_z is not None else -0.66) - 0.12          # 12 cm into the brick pocket
        _beam(r, G, f"beamx_{i}", za, r["z1"], 0.0, 10 + i, ends=("pocket", "strap"))
        _rotate_parts(K.PARTS[n0:], x)


def _rotate_parts(objs, bx):
    """glTF (x, y, z) -> (bx - z, y, x): turns a beam built along +x into one running along +z at x = bx."""
    from mathutils import Matrix
    m = Matrix(((0, 1, 0, bx), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))   # Blender space: X' = Y + bx, Y' = -X
    for o in objs:
        o.data.transform(m)


def _beam(r, G, nm, a0, a1, z, seed, ends):
    import bmesh
    import gen_steel_window as GW
    c = r["ceiling"]
    bw, bh = r["beam_w"], r["beam_h"]
    rnd = _rng_jitter(100 + seed)
    o = box(nm, a0, a1, c - bh, c, z - bw / 2, z + bw / 2, "beam_timber", G, bevel=0.02, segs=1,
            uv=dict(size=BEAM_UV, grain="x"), cull="+y,-x,+x", harden=True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    x = a0 + 0.12
    while x < a1 - 0.05:
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(x, 0, 0), plane_no=(1, 0, 0))
        x += 0.12
    span = a1 - a0
    ph = [rnd.uniform(0, 6.3) for _ in range(4)]
    for v in bm.verts:
        gx, gy, gz = v.co.x, v.co.z, -v.co.y
        t = (gx - a0) / span
        k = min(1.0, (c - gy) / 0.05)                                 # the top stays tight to the decking
        v.co.z -= 0.010 * math.sin(math.pi * t) * k                  # creep sag at mid-span
        side = (gz - z) / (bw / 2)
        v.co.z += 0.004 * math.sin(2 * math.pi * t + ph[0]) * side * k
        v.co.y -= (0.002 * math.sin(gx * 3.1 + ph[1]) + 0.0015 * math.sin(gx * 7.3 + ph[2])) * side * 0.5
    bm.to_mesh(o.data)
    bm.free()
    K.world_uv(o, size=BEAM_UV, grain="x", offset=(0.37 * seed, 0.21 * seed))
    for p in o.data.polygons:
        p.use_smooth = False
    # steel flitch plates (an old repair over a split) on both faces, through-bolted
    fx = a0 + span * (0.3 + 0.4 * rnd.random())
    fl = 0.72
    yb, yt = c - bh + 0.05, c - 0.05
    for sgn in (-1, 1):
        zf = z + sgn * (bw / 2 + 0.001)
        zo = zf + sgn * 0.008
        box(f"{nm}_flitch_{sgn}", fx - fl / 2, fx + fl / 2, yb, yt, min(zf, zo), max(zf, zo), "steel_lintel", G,
            bevel=0.003, segs=2, uv=dict(size=GW.STEEL_UV))
        for k in range(4):
            bx = fx - fl / 2 + 0.09 + k * (fl - 0.18) / 3
            for by in (yb + 0.035, yt - 0.035):
                GW.hex_bolt(f"{nm}_bolt_{sgn}_{k}_{by:.2f}", (bx, by, zo), "+z" if sgn > 0 else "-z", 0.013, "steel_lintel", G)
    for ex, sg, kind in ((a0 + 0.002, 1, ends[0]), (a1 - 0.002, -1, ends[1])):
        if kind == "pocket":
            # steel bearing plate under the beam end, proud of the brick face, with a dark mortar shim line
            pz = a0 + 0.12
            box(f"{nm}_bearing", pz - 0.004, pz + 0.05, c - bh - 0.012, c - bh, z - bw / 2 - 0.03, z + bw / 2 + 0.03, "steel_lintel", G,
                bevel=0.002, uv=dict(size=GW.STEEL_UV))
            continue
        xa, xb = sorted((ex, ex + sg * 0.07))
        box(f"{nm}_strap_b_{sg}", xa, xb, c - bh - 0.007, c - bh, z - bw / 2 - 0.007, z + bw / 2 + 0.007, "steel_window", G,
            bevel=0.002, uv=dict(size=GW.STEEL_UV))
        for s2 in (-1, 1):
            zz = z + s2 * (bw / 2 + 0.0035)
            box(f"{nm}_strap_{sg}_{s2}", xa, xb, c - bh - 0.007, c - 0.06, zz - 0.0035, zz + 0.0035, "steel_window", G,
                bevel=0.002, uv=dict(size=GW.STEEL_UV))
            GW.bolt_head(f"{nm}_strap_rv_{sg}_{s2}", ((xa + xb) / 2, c - 0.1, zz + s2 * 0.0035), "+z" if s2 > 0 else "-z",
                         0.009, 0.006, "steel_window", G)


def back_wall(r, bw, w, G="wall"):
    """The 0.30 m painted-brick back wall and its window opening.
    - room face: grid planes (COLOR_0 grime needs vertices), trimmed by the arris radius around the opening
    - reveals: painted brick inside the glass line, unpainted exterior brick outside it (seen obliquely through the glass)
    - arrises: worn quarter-rounds with lost brick corners at random courses (breaks the CG-perfect edge)
    - head: a riveted steel angle lintel (vertical leg proud of the face, horizontal leg forming the head soffit)"""
    import bmesh
    import gen_steel_window as GW
    t, back = bw["z"], bw["z"] - bw["thickness"]
    gz = w["glass_z"]
    zg = gz - 0.03                     # painted/exterior split, just behind the frame's back leg
    ar = bw.get("arris_radius", 0.0045)
    mat = bw["material"]
    uvo = brick_uv_offset(r, w)
    UV = dict(size=BRICK_UV, offset=uvo)
    x0, x1, y0, y1 = w["x0"], w["x1"], w["y0"], w["y1"]
    L = bw.get("lintel", dict(height=0.14, overhang=0.20, thick=0.012))
    yl = y1 + L["height"]
    # ---- room face
    step = bw.get("grid_step", 0.05)
    faces = [("bw_face_left", r["x0"], x0 - ar, 0, r["ceiling"]), ("bw_face_right", x1 + ar, r["x1"], 0, r["ceiling"]),
             ("bw_face_below", x0 - ar, x1 + ar, 0, y0), ("bw_face_above", x0 - ar, x1 + ar, y1, r["ceiling"])]
    for nm, a, b, c0, c1 in faces:
        brick_uv(K.grid_plane(nm, a, b, c0, c1, t, mat, G, step=step, uv=UV), BRICK_UV, uvo, t, x0, x1)
    # ---- reveals (jambs + head soffit outside the lintel) and the hidden wall-thickness faces
    def quad(nm, pts, material):
        bm = bmesh.new()
        vs = [bm.verts.new(K.B(*p)) for p in pts]
        bm.faces.new(vs)
        o = K.obj_from_bm(nm, bm, [material], G)
        brick_uv(o, BRICK_UV, uvo, t, x0, x1)
        return o

    def jamb(nm, x, sgn, za, zb, ya, yb, material, nz=6):
        """Reveal face at x, facing +sgn x, subdivided for grime."""
        bm = bmesh.new()
        ny = max(1, round((yb - ya) / step))
        vs = [[bm.verts.new(K.B(x, ya + (yb - ya) * j / ny, za + (zb - za) * k / nz)) for k in range(nz + 1)] for j in range(ny + 1)]
        for j in range(ny):
            for k in range(nz):
                f = [vs[j][k], vs[j][k + 1], vs[j + 1][k + 1], vs[j + 1][k]]
                bm.faces.new(f if sgn < 0 else f[::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        o = K.obj_from_bm(nm, bm, [material], G)
        # recalc may point inward for an open sheet: force the normal toward +sgn x
        for p in o.data.polygons:
            if p.normal.x * sgn < 0:
                p.flip()
        brick_uv(o, BRICK_UV, uvo, t, x0, x1)
        return o
    jamb("bw_jamb_l_in", x0, +1, zg, t - ar, y0 - 0.04, y1, mat)
    jamb("bw_jamb_r_in", x1, -1, zg, t - ar, y0 - 0.04, y1, mat)
    jamb("bw_jamb_l_out", x0, +1, back, zg, y0 - 0.2, y1, "brick_exterior", nz=2)
    jamb("bw_jamb_r_out", x1, -1, back, zg, y0 - 0.2, y1, "brick_exterior", nz=2)
    quad("bw_head_out", [(x0, y1, back), (x1, y1, back), (x1, y1, zg), (x0, y1, zg)], "brick_exterior")
    # exterior sill: a sloped bluestone slab outside the glass, wet
    box("ext_sill", x0 - 0.002, x1 + 0.002, y0 - 0.12, y0 - 0.06, back - 0.06, zg, "bluestone", G, bevel=0.006, segs=2,
        uv=dict(size=0.9), cull="-y")
    # ---- worn arrises (quarter-rounds) on both jambs, with lost corners at random courses
    rnd = _rng_jitter(7)
    course = BRICK_UV / 18
    for nm, xe, sgn in (("l", x0, -1), ("r", x1, +1)):
        # centre of the quarter-round sits inside the masonry: (xe + sgn*ar, t - ar)
        cx, cz = xe + sgn * ar, t - ar
        ny = int((y1 - y0 + 0.04) / 0.01)
        na = 5
        bm = bmesh.new()
        chips = {}
        for j in range(ny + 1):
            yy = y0 - 0.04 + (y1 - y0 + 0.04) * j / ny
            ci = math.floor((yy / BRICK_UV + uvo[1]) * 18)
            if ci not in chips:
                chips[ci] = rnd.random() < 0.28 and rnd.uniform(0.004, 0.011) or 0.0
        verts = []
        for j in range(ny + 1):
            yy = y0 - 0.04 + (y1 - y0 + 0.04) * j / ny
            ci = math.floor((yy / BRICK_UV + uvo[1]) * 18)
            frac = (yy / BRICK_UV + uvo[1]) * 18 - ci
            joint = min(frac, 1 - frac) * course                                   # distance to the bed joint (m)
            depth = chips[ci] * math.sin(math.pi * min(1.0, max(0.0, frac))) ** 0.6
            if joint < 0.006:                                                      # the mortar joint dips the arris
                depth = max(depth, 0.0035 * (1 - joint / 0.006))
            ring = []
            for k in range(na + 1):
                a = (math.pi / 2) * k / na                                          # 0: along the reveal, pi/2: along the face
                dx, dz = -sgn * math.cos(a), math.sin(a)
                rr = ar + rnd.uniform(-0.0004, 0.0004)
                push = depth * math.sin(math.pi * k / na) ** 0.5            # lost corner: pushed in along the bisector
                ring.append(bm.verts.new(K.B(cx + dx * rr + sgn * push * 0.707 + sgn * push * 0.0, yy, cz + dz * rr - push * 0.707)))
            verts.append(ring)
        for j in range(ny):
            for k in range(na):
                f = [verts[j][k], verts[j][k + 1], verts[j + 1][k + 1], verts[j + 1][k]]
                bm.faces.new(f if sgn > 0 else f[::-1])
        o = K.obj_from_bm(f"bw_arris_{nm}", bm, [mat], G, smooth_angle=70)
        for p in o.data.polygons:
            # outward = away from the masonry centre line
            c = p.center
            ox, oz = c.x - cx, (-c.y) - cz
            if p.normal.x * ox + (-p.normal.y) * oz < 0:
                p.flip()
        brick_uv(o, BRICK_UV, uvo, t, x0, x1)
    # ---- steel angle lintel: face leg proud of the brick, soffit leg back to the frame, rivets
    lx0, lx1 = x0 - L["overhang"], x1 + L["overhang"]
    th = L["thick"]
    GW.prism("lintel_face", [(lx0, y1 - th), (lx1, y1 - th), (lx1, yl), (lx0, yl)], "z", t - 0.001, t + th, "steel_lintel", G,
             bevel=0.002, grain="x")
    # rolled bulb toe along the bottom of the face leg (bulb angle), so the lintel has a profile, not a card edge
    GW.prism("lintel_bulb", [(y1 - th - 0.004, t + th - 0.002), (y1 - th - 0.004, t + th + 0.010), (y1 - th + 0.016, t + th + 0.010),
                             (y1 - th + 0.024, t + th - 0.002)], "x", lx0 + 0.004, lx1 - 0.004, "steel_lintel", G, bevel=0.004, segs=3, grain="x")
    GW.prism("lintel_soffit", [(x0 - 0.002, y1 - th), (x1 + 0.002, y1 - th), (x1 + 0.002, y1), (x0 - 0.002, y1)], "z",
             zg, t + th, "steel_lintel", G, bevel=0.002, grain="x")
    # the head arris above the lintel face is hidden; bearing ends sit on the brick with a little mortar bed
    n = int((lx1 - lx0) / 0.15)
    for k in range(n + 1):
        xk = lx0 + 0.04 + (lx1 - lx0 - 0.08) * k / n
        for yk in (y1 + 0.045, yl - 0.035):
            GW.bolt_head(f"lintel_rv_{k}_{yk:.2f}", (xk + rnd.uniform(-0.008, 0.008), yk, t + th), "+z", 0.0105, 0.0075, "steel_lintel", G)


def backsplash(spec, counter_y, wall_z, G="counter"):
    zt = wall_z + 0.008
    for i, (x0, x1, ytop) in enumerate(spec["bands"]):
        box(f"tile_{i}", x0, x1, counter_y, ytop, wall_z, zt, spec["material"], G, bevel=0.0,
            uv=dict(size=1.27, grain="x", offset=(0.31, 0.0)), cull="-z,-y")


GRIME = dict(base=0.95, soot=0.24, ceiling_dust=0.18, floor=0.06, corner=0.10, rust=0.10, damp=0.12, hand=0.08,
             patches=[(-2.3, 0.35, 0.5, 0.45), (0.45, 2.3, 0.6, 0.4), (2.2, 0.6, 0.5, 0.7)])   # repaint patches: x, y, w, h


def wall_grime(x, y, z, L):
    """Large-scale tone of the painted brick as an (r, g, b) multiplier <= 1 (COLOR_0): kitchen soot rising from the
    hood, dust/smoke toward the ceiling, kick marks low, darker room corners, brighter later repaint patches, rust
    bleeding from the lintel's bearing ends, damp/condensation on the lower reveals, hand grime round the brick outlet."""
    G = GRIME
    r, h, w, bw = L["room"], L["hood"], L["window"], L["back_wall"]
    c = r["ceiling"]
    g = G["base"]
    rgb = [1.0, 1.0, 1.0]
    # soot plume: rises from the hood canopy, hugging the chimney, spreading under the ceiling
    hx = (h["x0"] + h["x1"]) / 2
    if y > h["y0"]:
        spread = 0.40 + 0.35 * (y - h["y0"])
        k = math.exp(-((x - hx) / spread) ** 2) * min(1.0, (y - h["y0"]) / 0.6)
        g *= 1 - G["soot"] * k
        rgb = [1.0, 0.985, 0.95]
    g *= 1 - G["ceiling_dust"] * max(0.0, (y - (c - 0.55)) / 0.55) ** 1.4
    g *= 1 - G["floor"] * max(0.0, 1 - y / 0.3)
    dc = min(x - r["x0"], r["x1"] - x)
    g *= 1 - G["corner"] * max(0.0, 1 - dc / 0.45) ** 2
    for px, py, pw, ph in G["patches"]:
        if px <= x <= px + pw and py <= y <= py + ph:
            g = min(1.0, g * 1.05)
    # rust bleeding down the brick from the lintel's bearing ends
    lov = bw.get("lintel", {}).get("overhang", 0.2)
    for ex in (w["x0"] - lov + 0.06, w["x1"] + lov - 0.06):
        if y < w["y1"]:
            k = math.exp(-((x - ex) / 0.035) ** 2) * max(0.0, 1 - (w["y1"] - y) / 0.5)
            rgb = [1 - G["rust"] * k * 0.3, 1 - G["rust"] * k * 0.7, 1 - G["rust"] * k]
    # damp on the lower reveals near the glass (condensation runs off the steel)
    if z < bw["z"] - 0.03 and w["x0"] - 0.02 <= x <= w["x1"] + 0.02 and y < w["y0"] + 0.35:
        k = max(0.0, 1 - (y - w["y0"]) / 0.35) * min(1.0, (bw["z"] - 0.03 - z) / 0.1)
        g *= 1 - G["damp"] * k
        rgb = [rgb[0] * 0.99, rgb[1], rgb[2] * 0.985]
    if z < bw["z"] - 0.008:                          # reveal returns: older, greyer paint in the shade of the opening
        g *= 0.86
    for o in L.get("outlets", []):
        if o.get("on") == "brick":
            d = math.hypot(x - o["x"], y - o["y"])
            g *= 1 - G["hand"] * max(0.0, 1 - d / 0.14)
    g *= 1 + 0.03 * math.sin(x * 2.1 + 0.7 * math.sin(y * 1.3)) * math.sin(y * 1.7 + x * 0.4)
    return (min(1.0, g * rgb[0]), min(1.0, g * rgb[1]), min(1.0, g * rgb[2]))


def apply_wall_grime(o, ceiling=None, hood=None, brick_name="brick_paint", L=None):
    """Write COLOR_0 on the joined wall group (signature kept for kitchen_build: ceiling/hood are read from L now)."""
    if L is None:
        from kitchen_build import L
    me = o.data
    ca = me.color_attributes.get("Col") or me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    idx = [i for i, m in enumerate(me.materials) if m and m.name == brick_name]
    for p in me.polygons:
        for li in p.loop_indices:
            if p.material_index in idx:
                co = me.vertices[me.loops[li].vertex_index].co
                ca.data[li].color = (*wall_grime(co.x, co.z, -co.y, L), 1.0)
            else:
                ca.data[li].color = (1, 1, 1, 1)
