"""Pro range + slim hood generators (environment track, unit: range-hood). Owner: see docs/contracts/environment.md.

A 30 in pro-style gas range (Wolf GR304 / BlueStar RNB304 class, docs/facts/environment-range.json) and a slim
stainless canopy hood. Everything is parametric: placement comes from content/scene/kitchen.json ("range", "hood");
look/detail tunables live in RANGE / HOOD below and can be overridden per key from the same JSON blocks.

Moving parts (§18/§19: the chef turns a burner down for the dance break):
  range_knob_<i>   pivoted glTF node per knob; origin on the knob axis at the panel face, rotate about local +Z
                   (positive = counter-clockwise seen from the front = towards HI). extras: burner, angle (current).
Static sockets: socket_burner_0..3 (grate top), socket_range_ledge (walkable back-guard top), socket_oven_handle.
Non-lightmapped node: oven_window (tinted transmissive glass; the dim cavity behind it is lightmapped).
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

import kitchen_lib as K
from gen_cabinetry import place, rot_x_to_z
from kitchen_lib import B, box, lathe, tube

# ------------------------------------------------------------------------------------------ tunables (data, §21)
RANGE = dict(
    burner_r=[0.038, 0.046, 0.046, 0.038],   # sealed-burner head radius per burner (index 2 = wok, 1 = pot: the big ones)
    burner_ports=[26, 32, 32, 26],
    knob_burner=[2, 0, None, 1, 3],          # knob -> burner it controls (None = oven thermostat), left to right
    knob_angle_deg=[95, 0, 0, 140, 0],       # current knob setting: 0 = OFF (12 o'clock), +ccw toward HI (90) and LO (~300)
    lamp_on=[True, False],                   # panel indicator lamps: [burner on (amber), oven heating (red)]
    badge="DUMBO WORKS",
    panel=(0.775, 0.905),                    # control panel y range
    door=(0.125, 0.765),                     # oven door y range
    window=dict(inset_x=0.11, y0=0.30, y1=0.57, frit=0.026),
    handle=dict(y=0.71, z=0.07, r=0.011, half=0.32, post_dx=0.29),   # props' towel hangs here (prop_towel @ 1.305, 0.71, 0.07)
    ledge_depth=0.066,                       # back-guard walkable top depth (z) at y = 1.01 (the seasoner stands here)
    ledge_y=1.01,
    ledge_socket_x=1.47,
    grate_bar=0.019, grate_h=0.024, grate_jitter=0.0006,
)
HOOD = dict(
    shell_h=0.07, front_band=0.11, side_band=0.032, back_band=0.03, recess=0.03,
    filters=3, baffle_pitch=0.0185,
    lamp_dx=0.12, lamp_dz=0.07,              # must match bake_common.rig() hood_lamp_* (x0+0.12 / x1-0.12, front-0.07)
    chimney_depth=0.26, chimney_split=2.42,
    rivet_pitch=0.095,
)


def materials():
    d = K.define
    d("enamel_matte", base=(0.016, 0.016, 0.017, 1), orm="iron_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.25, ao=False, metal=0.0, coat=0.25, coat_rough=0.35)
    d("brass_burner", base=(0.62, 0.42, 0.22, 1), orm="brass_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.5, ao=False)
    d("enamel_oven", base=(0.11, 0.115, 0.14, 1), rough=0.32, coat=0.6, coat_rough=0.12, nrm="grunge_nrm.jpg", nrm_strength=0.15)
    d("oven_window", base=(0.62, 0.58, 0.54, 1), rough=0.02, transmission=1.0, ior=1.5)
    d("oven_window_clear", base=(0.95, 0.95, 0.95, 1), rough=0.02, transmission=1.0, ior=1.5)
    d("castiron_grate", col="castiron_col.jpg", orm="castiron_orm.jpg", nrm="castiron_nrm.jpg", nrm_strength=0.2, coat=0.25, coat_rough=0.45)
    d("chrome", base=(0.86, 0.86, 0.86, 1), rough=0.12, metal=1.0)
    d("print_white", base=(0.80, 0.79, 0.75, 1), rough=0.45)
    d("lens_red", base=(0.25, 0.015, 0.01, 1), rough=0.08, coat=1.0, coat_rough=0.03)
    d("steel_dark", base=(0.10, 0.10, 0.10, 1), orm="steel_orm.jpg", nrm="steel_nrm.jpg", nrm_strength=0.3, ao=False)
    # satin #4 stainless without the long albedo streaks of the room-scale steel: brushing lives in the normal/roughness only
    d("steel_satin", base=(0.70, 0.70, 0.69, 1), orm="steel_fine_orm.jpg", nrm="steel_fine_nrm.jpg", nrm_strength=0.4, ao=False, aniso=0.6)
    d("steel_plain", base=(0.66, 0.66, 0.65, 1), rough=0.32, metal=1.0, nrm="grunge_nrm.jpg", nrm_strength=0.04)
    d("brass_satin", base=(0.80, 0.58, 0.30, 1), rough=0.26, metal=1.0, nrm="grunge_nrm.jpg", nrm_strength=0.05)
    d("brass_heat", base=(0.55, 0.34, 0.18, 1), rough=0.42, metal=1.0, nrm="grunge_nrm.jpg", nrm_strength=0.3)
    d("enamel_cap", base=(0.018, 0.018, 0.019, 1), rough=0.38, coat=0.5, coat_rough=0.22, nrm="grunge_nrm.jpg", nrm_strength=0.08)
    d("port_shadow", base=(0.008, 0.007, 0.006, 1), rough=0.9)
    d("EMIT_amber", base=(1, 0.6, 0.2, 1), emit=(1.0, 0.45, 0.08, 1), emit_strength=8.0)


def _cfg(base, over):
    c = dict(base)
    c.update({k: v for k, v in (over or {}).items() if k in base})
    return c


# ------------------------------------------------------------------------------------------ local helpers
def _finish(o, bevel=0.0, segs=2, smooth=None, uv=None, harden=True, angle=40):
    for p in o.data.polygons:
        p.use_smooth = bool(bevel) or smooth is not None
    if bevel:
        K.bevel_obj(o, bevel, segs, angle=angle, harden=harden)
        K.apply_mods(o)
    elif smooth is not None:
        o.data.set_sharp_from_angle(angle=math.radians(smooth))
    K.world_uv(o, **(uv or {}))
    return o


def prism(name, prof, axis, t0, t1, mat, G, bevel=0.0, segs=2, uv=None, caps=True, angle=40):
    """Extrude a closed 2D profile along a glTF axis. axis 'x': prof is [(z, y)]; 'z': prof is [(x, y)]; 'y': [(x, z)]."""
    def P(a, b, t):
        if axis == "x":
            return B(t, b, a)
        if axis == "z":
            return B(a, b, t)
        return B(a, t, b)
    bm = bmesh.new()
    r0 = [bm.verts.new(P(a, b, t0)) for a, b in prof]
    r1 = [bm.verts.new(P(a, b, t1)) for a, b in prof]
    n = len(prof)
    for i in range(n):
        bm.faces.new([r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]])
    if caps:
        bm.faces.new(r0[::-1])
        bm.faces.new(r1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = K.obj_from_bm(name, bm, [mat], G)
    return _finish(o, bevel, segs, uv=uv, angle=angle)


def rbox(name, w, h, d, mat, G, M, bevel=0.0, segs=2, uv=None):
    """Box of size (w, h, d) centred at the glTF origin, then transformed by M (a Blender-space matrix)."""
    o = K.obj_from_bm(name, K.box_bm(-w / 2, w / 2, -h / 2, h / 2, -d / 2, d / 2), [mat], G)
    if bevel:
        for p in o.data.polygons:
            p.use_smooth = True
        K.bevel_obj(o, bevel, segs)
        K.apply_mods(o)
    o.data.transform(M)
    K.world_uv(o, **(uv or {}))
    return o


def front_M(x, y, z, ang=0.0):
    """Blender matrix: place something built facing glTF +Y (lathe axis) so it faces glTF +Z, spun ccw by ang (rad)
    as seen from the front, at glTF (x, y, z)."""
    return Matrix.Translation(B(x, y, z)) @ Matrix.Rotation(-ang, 4, "Y") @ rot_x_to_z()


def at_front(x, y, z, ang=0.0):
    """Blender matrix for a flat item built in the glTF XY plane (facing +Z): spin ccw by ang then move to (x, y, z)."""
    return Matrix.Translation(B(x, y, z)) @ Matrix.Rotation(-ang, 4, "Y")


def text(name, body, size, M, mat, G, depth=0.0003, align="CENTER"):
    """Flat 'printed' lettering: a Blender text object -> mesh, built in the glTF XY plane facing +Z, transformed by M."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.resolution_u = 2
    cu.extrude = depth / 2
    cu.fill_mode = "BOTH"
    tmp = bpy.data.objects.new(name + "_tmp", cu)
    bpy.context.scene.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    # Blender text lies in Blender XY facing +Z (= glTF up); stand it up to face glTF +Z, centre its depth on z=0
    me.transform(Matrix.Translation((0, 0, depth / 2)))
    me.transform(M @ rot_x_to_z())
    me.materials.clear()
    me.materials.append(K.mat(mat))
    o = bpy.data.objects.new(name, me)
    K.link(o, G)
    K.world_uv(o)
    return o


def disc(name, r, y, mat, G, M, segs=32, r_in=0.0, h=0.0012):
    """Flat ring/disc (lathe) lying in a plane, built facing glTF +Y then transformed by M."""
    prof = [(r_in, 0.0), (r, 0.0), (r, h * 0.6), (r - h * 0.4, h), (r_in + h * 0.4 if r_in else 0.0, h)]
    if r_in:
        prof += [(r_in, h * 0.6), (r_in, 0.0)]
    o = lathe(name, [(a, b + y) for a, b in prof], mat, G, segs=segs)
    o.data.transform(M)
    return o


def frame_slab(name, outer, inner, z0, z1, mat, G, bevel=0.004, ibevel=0.002, uv=None):
    """One-piece sheet (glTF XY, thickness z0..z1) with a rectangular opening: a pressed door skin, not a 5-piece frame.
    Outer edges get `bevel`, the opening's return gets the (smaller) bevel too via an angle-limited bevel."""
    ox0, ox1, oy0, oy1 = outer
    ix0, ix1, iy0, iy1 = inner
    bm = bmesh.new()
    def loop(x0, x1, y0, y1, z):
        return [bm.verts.new(B(x, y, z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    of, ofb = loop(ox0, ox1, oy0, oy1, z1), loop(ox0, ox1, oy0, oy1, z0)
    inf, infb = loop(ix0, ix1, iy0, iy1, z1), loop(ix0, ix1, iy0, iy1, z0)
    for k in range(4):
        n = (k + 1) % 4
        bm.faces.new([of[k], of[n], inf[n], inf[k]])          # front
        bm.faces.new([ofb[k], infb[k], infb[n], ofb[n]])      # back
        bm.faces.new([of[k], ofb[k], ofb[n], of[n]])          # outer sides
        bm.faces.new([inf[k], inf[n], infb[n], infb[k]])      # opening return
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = K.obj_from_bm(name, bm, [mat], G)
    return _finish(o, bevel, 4, uv=uv, angle=30)


def jitter(o, amt, seed):
    """Gentle cast unevenness: a smooth low-frequency displacement field (cm-scale wavelengths), so bevels stay clean."""
    rnd = random.Random(seed)
    ph = [rnd.uniform(0, 6.283) for _ in range(9)]
    k = [rnd.uniform(40, 90) for _ in range(9)]
    for v in o.data.vertices:
        x, y, z = v.co
        v.co += Vector(tuple(amt * math.sin(x * k[3 * i] + ph[3 * i]) * math.sin(y * k[3 * i + 1] + ph[3 * i + 1]) * math.sin(z * k[3 * i + 2] + ph[3 * i + 2])
                             for i in range(3)))


def tbar(name, p0, p1, w0, w1, y0, y1, mat, G, draft=0.22, bevel=0.0024, segs=3, foot=None):
    """Cast bar in plan from p0 to p1 (glTF x,z), width tapering w0 -> w1, sides drafted (top narrower by `draft`),
    rounded by a bevel. Built as a solid with 8 verts."""
    (ax, az), (bx, bz) = p0, p1
    dx, dz = bx - ax, bz - az
    L = math.hypot(dx, dz)
    ux, uz = dx / L, dz / L
    nx, nz = -uz, ux
    bm = bmesh.new()
    vs = []
    for (px, pz, w) in ((ax, az, w0), (bx, bz, w1)):
        for (yy, ww) in ((y0, w), (y1, w * (1 - draft))):
            for s in (-1, 1):
                vs.append(bm.verts.new(B(px + nx * s * ww / 2, yy, pz + nz * s * ww / 2)))
    # index: end e (0/1), level l (0 bottom / 1 top), side s (0/1) -> e*4 + l*2 + s
    def v(e, l, s):
        return vs[e * 4 + l * 2 + s]
    faces = [
        [v(0, 0, 0), v(0, 0, 1), v(0, 1, 1), v(0, 1, 0)],
        [v(1, 0, 0), v(1, 1, 0), v(1, 1, 1), v(1, 0, 1)],
        [v(0, 1, 0), v(0, 1, 1), v(1, 1, 1), v(1, 1, 0)],
        [v(0, 0, 0), v(1, 0, 0), v(1, 0, 1), v(0, 0, 1)],
        [v(0, 0, 0), v(0, 1, 0), v(1, 1, 0), v(1, 0, 0)],
        [v(0, 0, 1), v(1, 0, 1), v(1, 1, 1), v(0, 1, 1)],
    ]
    for f in faces:
        bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = K.obj_from_bm(name, bm, [mat], G)
    return _finish(o, bevel, segs, uv=dict(size=0.25), angle=30)


def notch_ring(o, cx, cz, r, ylo, yhi, nports, depth, per=4, cut=(1, 2)):
    """Cut flame-port slots into a lathe made with segs = nports*4: verts in the port band at quarter 1,2 of each port
    move inward by `depth` (a square-wave crenellation -> crisp dark slots under the cap)."""
    for v in o.data.vertices:
        gx, gy, gz = v.co.x, v.co.z, -v.co.y
        rad = math.hypot(gx - cx, gz - cz)
        if rad < r - 1e-4 or not (ylo - 1e-5 <= gy <= yhi + 1e-5):
            continue
        a = math.atan2(gz - cz, gx - cx) % (2 * math.pi)
        k = int(round(a / (2 * math.pi) * nports * per)) % per
        if k in cut:
            f = (rad - depth) / rad
            v.co.x = cx + (gx - cx) * f
            v.co.y = -(cz + (gz - cz) * f)


# ------------------------------------------------------------------------------------------ range
def pro_range(r, counter_y, wall_z, G="cabinets"):
    P = _cfg(RANGE, r)
    x0, x1 = r["x0"] + 0.004, r["x1"] - 0.004
    zf = 0.02                       # front plane of the panel / door back
    zb = wall_z + 0.02
    cx = (x0 + x1) / 2
    st = dict(size=0.25)
    py0, py1 = P["panel"]
    dy0, dy1 = P["door"]
    # ---- carcass: open front (the door/panel/kick close it), dark filler behind the door gaps
    box("range_body", x0, x1, 0.0, counter_y - 0.02, zb, zf - 0.03, "steel_satin", G, bevel=0.003, uv=dict(st, grain="y"), cull="-z,-y,+z")
    win = P["window"]
    wx0, wx1, wy0, wy1 = x0 + win["inset_x"], x1 - win["inset_x"], win["y0"], win["y1"]
    cav = (x0 + 0.05, x1 - 0.05, 0.17, 0.705, wall_z + 0.17, zf - 0.03)     # oven cavity (x0,x1,y0,y1,z0,z1)
    fz = zf - 0.031
    for nm, a in (("l", (x0 + 0.002, cav[0], 0.0, py1)), ("r", (cav[1], x1 - 0.002, 0.0, py1)),
                  ("b", (cav[0], cav[1], 0.0, cav[2])), ("t", (cav[0], cav[1], cav[3], py1))):
        box(f"range_filler_{nm}", a[0], a[1], a[2], a[3], fz - 0.004, fz, "toe_kick", G, bevel=0, cull="-z")
    # ---- cooktop: brushed pan, rolled front lip, spill bosses
    box("range_top", x0, x1, counter_y - 0.02, counter_y, zb, zf - 0.02, "steel_satin", G, bevel=0.003, segs=2, uv=dict(st, grain="x"), cull="-z,-y")
    lip = [(zf - 0.03, counter_y - 0.022), (zf - 0.006, counter_y - 0.022), (zf + 0.002, counter_y - 0.014), (zf + 0.002, counter_y - 0.004),
           (zf - 0.006, counter_y + 0.0035), (zf - 0.03, counter_y + 0.0035)]
    prism("range_lip", lip, "x", x0, x1, "steel_satin", G, bevel=0.003, segs=3, uv=dict(st, grain="x"))
    _back_guard(P, x0, x1, counter_y, wall_z, G)
    _burners(P, r, counter_y, G)
    _grates(P, r, x0, x1, cx, counter_y, wall_z, zf, G)
    _panel(P, x0, x1, cx, zf, G)
    _door(P, x0, x1, cx, zf, wx0, wx1, wy0, wy1, G)
    _cavity(cav, G)
    _kick(x0, x1, zf, dy0, G)
    for i, (bx, bz) in enumerate(r["burners"]):
        K.socket(f"socket_burner_{i}", (bx, r["grate_top"], bz))


def _back_guard(P, x0, x1, cy, wall_z, G):
    """Low back guard with a flat, walkable top (rats: the seasoner stands here) and a slotted flue vent on its face."""
    yt, d = P["ledge_y"], P["ledge_depth"]
    zb, zfr = wall_z + 0.004, wall_z + 0.004 + d
    prof = [(zb, cy - 0.002), (zfr, cy - 0.002), (zfr, yt - 0.006), (zfr - 0.003, yt - 0.0005), (zfr - 0.008, yt), (zb, yt)]
    prism("range_guard", prof, "x", x0, x1, "steel_satin", G, bevel=0.0025, segs=3, uv=dict(size=0.25, grain="x"))
    # end caps (cast trim) give the ledge a finished, solid look
    for s, ex in ((-1, x0), (1, x1)):
        box(f"range_guard_cap{s}", ex - 0.003 if s < 0 else ex - 0.006, ex + 0.006 if s < 0 else ex + 0.003, cy - 0.002, yt + 0.002,
            zb, zfr + 0.002, "steel_dark", G, bevel=0.002, segs=2)
    # flue vent: three staggered rows of punched, rounded horizontal slots in a slightly recessed field
    vx0, vx1 = x0 + 0.10, x1 - 0.10
    box("guard_vent_field", vx0 - 0.008, vx1 + 0.008, cy + 0.026, cy + 0.070, zfr - 0.0012, zfr + 0.0002, "steel_satin", G, bevel=0.0008, uv=dict(size=0.25, grain="x"))
    k = 0
    for row in range(3):
        ry = cy + 0.034 + row * 0.014
        n = 11 if row % 2 == 0 else 10
        sl = 0.034
        span = (vx1 - vx0 - sl) / 10
        for j in range(n):
            sx = vx0 + sl / 2 + j * span + (span / 2 if row % 2 else 0)
            box(f"guard_slot_{k}", sx - sl / 2, sx + sl / 2, ry - 0.0022, ry + 0.0022, zfr - 0.0006, zfr + 0.0006, "toe_kick", G, bevel=0.0018, segs=3)
            k += 1
    for sg, ex in ((-1, vx0 - 0.03), (1, vx1 + 0.03)):     # pan-head screws holding the vent panel
        lathe(f"guard_screw_{sg}", [(0.0, 0.0), (0.0028, 0.0), (0.0028, 0.0006), (0.002, 0.0014), (0.0, 0.0016)], "steel_satin", G, segs=16).data.transform(
            front_M(ex, cy + 0.048, zfr))
    K.socket("socket_range_ledge", (P["ledge_socket_x"], yt, (zb + zfr) / 2), x0=x0 + 0.01, x1=x1 - 0.01, depth=d,
             note="walkable back-guard top of the range (stainless, flat); the seasoner stands here")


def _burners(P, r, cy, G):
    yt = cy
    for i, (bx, bz) in enumerate(r["burners"]):
        rr = P["burner_r"][i]
        npt = P["burner_ports"][i]
        # pressed spill boss in the cooktop (a shallow raised dish around the head)
        lathe(f"burner_boss_{i}", [(rr + 0.040, yt + 0.0001), (rr + 0.034, yt + 0.0003), (rr + 0.0315, yt + 0.0020), (rr + 0.0300, yt + 0.0032),
                                   (rr + 0.0280, yt + 0.0036), (rr + 0.0260, yt + 0.0031), (rr + 0.0230, yt + 0.0016), (rr + 0.0160, yt + 0.0011),
                                   (rr + 0.0110, yt + 0.0016), (rr + 0.0092, yt + 0.0036), (0.0, yt + 0.0036)], "steel_plain", G, segs=72, cx=bx, cz=bz, smooth=28)
        # brass burner head: flared base, port band (crenellated), top flange
        prof = [(rr + 0.009, yt + 0.0036), (rr + 0.007, yt + 0.0062), (rr + 0.002, yt + 0.0078), (rr, yt + 0.0092),
                (rr, yt + 0.0115), (rr, yt + 0.0175), (rr - 0.0015, yt + 0.0190), (rr - 0.006, yt + 0.0192), (0.0, yt + 0.0192)]
        o = lathe(f"burner_head_{i}", prof, "brass_heat", G, segs=npt * 8, cx=bx, cz=bz, smooth=30)
        notch_ring(o, bx, bz, rr, yt + 0.0108, yt + 0.0180, npt, 0.003, per=8, cut=(3, 4))
        # dark core behind the port band: slots read as deep black ports instead of lit brass notches
        lathe(f"burner_core_{i}", [(rr - 0.0022, yt + 0.0100), (rr - 0.0022, yt + 0.0186), (0.0, yt + 0.0186)], "port_shadow", G, segs=48, cx=bx, cz=bz)
        if rr > 0.042:   # dual-stacked: a lower simmer ring of small ports on the flange
            o2 = lathe(f"burner_simmer_{i}", [(rr + 0.0085, yt + 0.0062), (rr + 0.0085, yt + 0.0085), (rr + 0.004, yt + 0.0092), (rr + 0.002, yt + 0.0092)],
                       "brass_heat", G, segs=npt * 2 * 6, cx=bx, cz=bz, smooth=35)
            notch_ring(o2, bx, bz, rr + 0.0085, yt + 0.0062, yt + 0.0085, npt * 2, 0.0014, per=6, cut=(2, 3))
        # porcelain-enamel cap, overhanging the ports
        lathe(f"burner_cap_{i}", [(0.0, yt + 0.0190), (rr - 0.0005, yt + 0.0190), (rr + 0.0004, yt + 0.0199), (rr + 0.0002, yt + 0.0215),
                                  (rr - 0.0012, yt + 0.0222), (rr - 0.0040, yt + 0.0224), (rr - 0.0052, yt + 0.0236), (rr * 0.72, yt + 0.0254),
                                  (rr * 0.42, yt + 0.0268), (rr * 0.18, yt + 0.0273), (0.0, yt + 0.0274)], "enamel_cap", G, segs=72, cx=bx, cz=bz, smooth=32)
        # spark igniter: white ceramic post with a steel electrode, front-right of the head
        a = math.radians(-35)
        ix, iz = bx + math.cos(a) * (rr + 0.006), bz - math.sin(a) * (rr + 0.006)
        lathe(f"igniter_{i}", [(0.0032, yt + 0.0036), (0.0032, yt + 0.011), (0.0024, yt + 0.0125), (0.0, yt + 0.0128)], "porcelain", G, segs=16, cx=ix, cz=iz)
        tube(f"igniter_tip_{i}", [(ix, yt + 0.012, iz), (ix, yt + 0.0155, iz), (ix - math.cos(a) * 0.0035, yt + 0.0158, iz + math.sin(a) * 0.0035)],
             0.0006, "aluminium", G, segs=6)


def _grates(P, r, x0, x1, cx, cy, wall_z, zf, G):
    """Two continuous cast-iron grates: drafted, rounded bars, integral feet, eight fingers per burner reaching in."""
    gt = r["grate_top"]
    w, h = P["grate_bar"], P["grate_h"]
    gb = gt - h
    zmid = (r["burners"][0][1] + r["burners"][2][1]) / 2
    jit = P["grate_jitter"]
    n = 0
    for gi, (gx0, gx1) in enumerate(((x0 + 0.008, cx - 0.0025), (cx + 0.0025, x1 - 0.008))):
        gz0, gz1 = wall_z + 0.082, zf - 0.03
        parts = []
        hw = w / 2
        parts.append(tbar(f"grate{gi}_l", (gx0 + hw, gz0), (gx0 + hw, gz1), w, w, gb, gt, "castiron_grate", G))
        parts.append(tbar(f"grate{gi}_r", (gx1 - hw, gz0), (gx1 - hw, gz1), w, w, gb, gt, "castiron_grate", G))
        parts.append(tbar(f"grate{gi}_b", (gx0, gz0 + hw), (gx1, gz0 + hw), w, w, gb, gt, "castiron_grate", G))
        parts.append(tbar(f"grate{gi}_f", (gx0, gz1 - hw), (gx1, gz1 - hw), w, w, gb, gt, "castiron_grate", G))
        parts.append(tbar(f"grate{gi}_m", (gx0, zmid), (gx1, zmid), w * 1.1, w * 1.1, gb, gt, "castiron_grate", G))
        for (bx, bz), rr in zip(r["burners"], P["burner_r"]):
            if not gx0 < bx < gx1:
                continue
            tip = rr + 0.017
            front = bz > zmid
            ze = gz1 - hw if front else gz0 + hw
            zo = zmid
            for ang in range(0, 360, 45):
                a = math.radians(ang)
                ux, uz = math.cos(a), math.sin(a)
                # walk out from the tip until we hit the cell frame
                tx = [((gx1 - hw) - bx) / ux if ux > 1e-6 else ((gx0 + hw) - bx) / ux if ux < -1e-6 else 9]
                if uz > 1e-6:
                    tx.append(((ze if front else zo) - bz) / uz)
                elif uz < -1e-6:
                    tx.append(((zo if front else ze) - bz) / uz)
                L = min(t for t in tx if t > 0)
                diag = ang % 90 != 0
                p0 = (bx + ux * tip, bz + uz * tip)
                p1 = (bx + ux * (L + 0.004), bz + uz * (L + 0.004))
                parts.append(tbar(f"gfinger_{gi}_{n}", p0, p1, w * (0.62 if diag else 0.78), w * (0.9 if diag else 1.0), gb + (0.004 if diag else 0.0), gt - 0.0035,
                                  "castiron_grate", G, bevel=0.0022))
                # raised pot-rest pad at the finger tip: the only part that reaches the grate top (pans sit at gt)
                pe = (p0[0] + ux * 0.024, p0[1] + uz * 0.024)
                parts.append(tbar(f"gpad_top_{gi}_{n}", p0, pe, w * (0.66 if diag else 0.82), w * (0.66 if diag else 0.82), gt - 0.012, gt,
                                  "castiron_grate", G, bevel=0.003, draft=0.3))
                n += 1
        # integral cast feet at the corners and mid-span, standing on the cooktop
        for fx in (gx0 + 0.012, gx1 - 0.012):
            for fz in (gz0 + 0.012, zmid, gz1 - 0.012):
                parts.append(tbar(f"gfoot_{gi}_{fx:.3f}_{fz:.3f}", (fx - 0.007, fz), (fx + 0.007, fz), 0.016, 0.016, cy + 0.0045, gb + 0.004, "castiron_grate", G,
                                  draft=-0.15, bevel=0.003))
                lathe(f"gpad_{gi}_{fx:.3f}_{fz:.3f}", [(0.0, cy + 0.0002), (0.0065, cy + 0.0002), (0.0065, cy + 0.003), (0.006, cy + 0.0045), (0.0, cy + 0.0045)],
                      "rubber", G, segs=12, cx=fx, cz=fz)
        for k, o in enumerate(parts):
            jitter(o, jit, gi * 1000 + k)


def _knob(i, kx, ky, zf, ang, big, G):
    """Pro-style brass knob as its own pivoted node: flared skirt with a pointer notch, knurled grip, dished face
    with an enamel-filled indicator line."""
    g = f"node:range_knob_{i}"
    rs = 0.0262 if big else 0.0245
    rg = rs - 0.0045
    prof = [(0.0, 0.0), (rs, 0.0), (rs, 0.0022), (rs - 0.0006, 0.0042), (rg + 0.0008, 0.0058), (rg, 0.0068), (rg, 0.0285),
            (rg - 0.0012, 0.0312), (rg - 0.0032, 0.0322), (rg * 0.55, 0.0318), (0.0, 0.0312)]
    o = lathe(f"knob_{i}", prof, "brass_satin", g, segs=96, smooth=42)
    for v in o.data.vertices:      # knurl: 48 crisp flutes on the grip band
        rad = math.hypot(v.co.x, v.co.y)
        gy = v.co.z
        if rad > rg - 1e-4 and 0.0082 < gy < 0.0272:
            a = math.atan2(v.co.y, v.co.x)
            k = int(round(a / (2 * math.pi) * 96)) % 2
            if k:
                f = (rad - 0.0012) / rad
                v.co.x *= f
                v.co.y *= f
    parts = [o]
    # indicator line on the face (pointing glTF -Z in lathe space = up after front_M), and a skirt pointer dot
    parts.append(K.obj_from_bm(f"knob_line_{i}", K.box_bm(-0.0011, 0.0011, 0.0306, 0.0326, -rg + 0.0035, -0.0035), ["enamel_black"], g))
    parts.append(K.obj_from_bm(f"knob_dot_{i}", K.box_bm(-0.0012, 0.0012, 0.0024, 0.0050, -rs + 0.0005, -rs + 0.0030), ["enamel_black"], g))
    M = front_M(kx, ky, zf, ang)
    for p in parts:
        p.data.transform(M)
        p["pivot"] = (kx, ky, zf)
    K.world_uv(parts[1])
    K.world_uv(parts[2])


def _dial(i, kx, ky, zf, big, oven, G):
    """Black enamel dial ring behind each knob with white printed ticks + labels, and a chrome escutcheon."""
    rin, rout = (0.0285, 0.0445) if big else (0.0268, 0.0420)
    disc(f"dial_{i}", rout, 0.0, "enamel_black", G, front_M(kx, ky, zf), segs=64, h=0.0012)
    disc(f"escutcheon_{i}", rin, 0.0, "chrome", G, front_M(kx, ky, zf), segs=48, r_in=rin - 0.0022, h=0.0024)
    zp = zf + 0.0012
    if oven:
        ticks = [90 + k * 20 for k in range(14)]
        labels = [("OFF", 90), ("250", 150), ("350", 210), ("450", 270), ("BROIL", 345)]
    else:
        ticks = [90] + [180 + k * 15 for k in range(10)]
        labels = [("OFF", 90), ("HI", 180), ("LO", 315)]
    for k, a in enumerate(ticks):
        t = math.radians(a)
        major = a in [l[1] for l in labels]
        r0 = rin + 0.0012
        r1 = r0 + (0.0042 if major else 0.0026)
        rm = (r0 + r1) / 2
        rbox(f"dial_tick_{i}_{k}", r1 - r0, 0.0009 if major else 0.0006, 0.0003, "print_white", G,
             at_front(kx + math.cos(t) * rm, ky + math.sin(t) * rm, zp + 0.00015, t))
    for lbl, a in labels:
        t = math.radians(a)
        rl = rout - 0.0052
        size = 0.0042 if len(lbl) <= 3 else 0.0034
        text(f"dial_lbl_{i}_{lbl}", lbl, size, at_front(kx + math.cos(t) * rl, ky + math.sin(t) * rl, zp), "print_white", G)


def _panel(P, x0, x1, cx, zf, G):
    py0, py1 = P["panel"]
    ky = (py0 + py1) / 2 - 0.004
    st = dict(size=0.25, grain="x")
    # slightly proud panel with folded top + bottom returns
    prof = [(zf - 0.03, py0), (zf - 0.004, py0), (zf, py0 + 0.004), (zf, py1 - 0.006), (zf - 0.006, py1), (zf - 0.03, py1)]
    prism("range_panel", prof, "x", x0, x1, "steel_satin", G, bevel=0.003, segs=3, uv=st)
    kxs = [x0 + 0.075, x0 + 0.205, cx, x1 - 0.205, x1 - 0.075]
    for i, kx in enumerate(kxs):
        burner = P["knob_burner"][i]
        big = burner is None
        _dial(i, kx, ky, zf, big, burner is None, G)
        _knob(i, kx, ky, zf + 0.0012, math.radians(P["knob_angle_deg"][i]), big, G)
        if False and burner is not None:   # (removed after critics: read as floating stickers) burner-position map above the knob: 2x2 dots, the one it drives filled
            for b in range(4):
                col, row = b % 2, b // 2          # burners: 0 back-left, 1 back-right, 2 front-left, 3 front-right
                dx, dy = (col - 0.5) * 0.0074, (0.5 - row) * 0.0074
                on = b == burner
                M = front_M(kx + dx, py1 - 0.0135 + dy, zf)
                if on:
                    disc(f"map_{i}_{b}", 0.0029, 0.0, "print_white", G, M, segs=14, h=0.0003)
                else:
                    disc(f"map_{i}_{b}", 0.0026, 0.0, "print_white", G, M, segs=16, r_in=0.0017, h=0.0003)
    # indicator lamps flanking the oven knob: chrome bezel + domed lens
    for j, (lx, lit) in enumerate(((cx - 0.072, P["lamp_on"][0]), (cx + 0.072, P["lamp_on"][1]))):
        disc(f"lamp_bezel_{j}", 0.0062, 0.0, "chrome", G, front_M(lx, ky, zf), segs=32, r_in=0.0038, h=0.0022)
        lens = lathe(f"lamp_lens_{j}", [(0.0, 0.0), (0.0039, 0.0), (0.0039, 0.0012), (0.0028, 0.0028), (0.0, 0.0033)],
                     "EMIT_amber" if lit else "lens_red", "emissive" if lit else G, segs=24)
        lens.data.transform(front_M(lx, ky, zf))
        text(f"lamp_lbl_{j}", ("BURNER" if j == 0 else "OVEN"), 0.0046, at_front(lx, ky - 0.0135, zf + 0.0002), "print_white", G)


def _door(P, x0, x1, cx, zf, wx0, wx1, wy0, wy1, G):
    dy0, dy1 = P["door"]
    dz0, dz1 = zf - 0.028, zf + 0.004
    sty = dict(size=0.25, grain="y")
    stx = dict(size=0.25, grain="x")
    e = 0.004
    # framed slab: stiles + rails around the window, then a raised picture-frame moulding at the window edge
    frame_slab("door_skin", (x0 + e, x1 - e, dy0, dy1), (wx0, wx1, wy0, wy1), dz0, dz1, "steel_satin", G, bevel=0.006, ibevel=0.003, uv=sty)
    # window: black frit border (opaque) around a tinted, transmissive pane; inner reveal dark
    f = P["window"]["frit"]
    gz = dz1 - 0.0035
    for nm, a in (("l", (wx0, wx0 + f, wy0, wy1)), ("r", (wx1 - f, wx1, wy0, wy1)), ("b", (wx0 + f, wx1 - f, wy0, wy0 + f)),
                  ("t", (wx0 + f, wx1 - f, wy1 - f, wy1))):
        box(f"door_frit_{nm}", a[0], a[1], a[2], a[3], gz - 0.0015, gz, "oven_glass", G, bevel=0)
    # frit dot-fade along the inner edge of the border (two rows of shrinking printed squares)
    k = 0
    for row, (inset, sz) in enumerate(((f + 0.0035, 0.0028), (f + 0.0085, 0.0018))):
        ex0, ex1, ey0, ey1 = wx0 + inset, wx1 - inset, wy0 + inset, wy1 - inset
        pitch = 0.0062
        pts = [(ex0 + i * pitch, ey) for i in range(int((ex1 - ex0) / pitch) + 1) for ey in (ey0, ey1)]
        pts += [(ex, ey0 + i * pitch) for i in range(1, int((ey1 - ey0) / pitch)) for ex in (ex0, ex1)]
        for (px, py) in pts:
            box(f"frit_dot_{k}", px - sz / 2, px + sz / 2, py - sz / 2, py + sz / 2, gz - 0.0012, gz, "oven_glass", G, bevel=0)
            k += 1
    for nm, a in (("l", (wx0, wx0 + 0.002, wy0, wy1)), ("r", (wx1 - 0.002, wx1, wy0, wy1)), ("b", (wx0, wx1, wy0, wy0 + 0.002)), ("t", (wx0, wx1, wy1 - 0.002, wy1))):
        box(f"door_reveal_{nm}", a[0], a[1], a[2], a[3], dz0, gz - 0.0015, "toe_kick", G, bevel=0)
    gl = box("oven_window", wx0 + 0.001, wx1 - 0.001, wy0 + 0.001, wy1 - 0.001, gz, gz + 0.004, "oven_window", "node:oven_window", bevel=0)
    gl["pivot"] = (cx, (wy0 + wy1) / 2, gz)
    # inner pane (heat glass) a little deeper: a second faint reflection layer that gives the window depth
    gl2 = box("oven_window_inner", wx0 + f * 0.5, wx1 - f * 0.5, wy0 + f * 0.5, wy1 - f * 0.5, dz0 + 0.002, dz0 + 0.005, "oven_window_clear", "node:oven_window", bevel=0)
    gl2["pivot"] = gl["pivot"]
    # tubular handle on turned brass standoffs (stays exactly where props' towel hangs)
    hd = P["handle"]
    hy, hz, hr, hh = hd["y"], hd["z"], hd["r"], hd["half"]
    for s in (-1, 1):
        hx = cx + s * hd["post_dx"]
        post = lathe(f"handle_post{s}", [(0.0, 0.0), (0.0125, 0.0), (0.0125, 0.0025), (0.0105, 0.0045), (0.0072, 0.0075), (0.0066, 0.030),
                                         (0.0082, hz - dz1 - hr * 0.5), (0.0, hz - dz1 - hr * 0.5)], "brass_satin", G, segs=32)
        post.data.transform(front_M(hx, hy, dz1))
        collar = lathe(f"handle_collar{s}", [(hr + 0.0005, -0.009), (hr + 0.0035, -0.007), (hr + 0.004, 0.0), (hr + 0.0035, 0.007), (hr + 0.0005, 0.009)],
                       "brass_satin", G, segs=32, cap=False)
        collar.data.transform(Matrix.Translation(B(hx, hy, hz)) @ Matrix.Rotation(math.radians(90), 4, "Y"))
    tube("oven_handle", [(cx - hh, hy, hz), (cx + hh, hy, hz)], hr, "steel_satin", G, segs=32)
    for s in (-1, 1):
        cap = lathe(f"handle_cap{s}", [(0.0, 0.0), (hr + 0.0008, 0.0), (hr + 0.0008, 0.004), (hr * 0.7, 0.008), (0.0, 0.0095)], "brass_satin", G, segs=32)
        cap.data.transform(Matrix.Translation(B(cx + s * hh, hy, hz)) @ Matrix.Rotation(math.radians(90 * s), 4, "Y"))
    K.socket("socket_oven_handle", (cx, hy, hz), w=2 * hh, r=hr, note="tubular oven handle axis (props' towel drapes here)")
    # maker's plate on the top rail
    by = (hy + hr + dy1) / 2 + 0.002
    box("door_badge", cx - 0.042, cx + 0.042, by - 0.0085, by + 0.0085, dz1, dz1 + 0.0018, "brass_satin", G, bevel=0.0012, segs=2)
    text("door_badge_txt", P["badge"], 0.0085, at_front(cx, by - 0.0003, dz1 + 0.0018), "enamel_black", G, depth=0.0004)


def _cavity(cav, G):
    """Dim oven interior seen through the tinted window: blue-black speckled enamel, embossed rack runners, two
    chrome racks, convection fan cover and broil burner."""
    cx0, cx1, cy0, cy1, cz0, cz1 = cav
    bm = K.box_bm(cx0, cx1, cy0, cy1, cz0, cz1)
    o = K.obj_from_bm("oven_cavity", bm, ["enamel_oven"], G)
    K.cull_faces(o, "+z", (cx0, cx1, cy0, cy1, cz0, cz1))
    o.data.flip_normals()
    K.world_uv(o, size=0.5)
    levels = [cy0 + 0.07 + k * 0.085 for k in range(5)]
    for k, ly in enumerate(levels):
        for s, sx in ((-1, cx0), (1, cx1)):
            prism(f"cav_runner_{k}_{s}", [(sx, ly - 0.006), (sx - s * 0.006, ly - 0.003), (sx - s * 0.006, ly + 0.003), (sx, ly + 0.006)], "z",
                  cz0 + 0.03, cz1 - 0.01, "enamel_oven", G, bevel=0.0015)
    for k in (1, 3):
        ry = levels[k] + 0.007
        rx0, rx1, rz0, rz1 = cx0 + 0.006, cx1 - 0.006, cz0 + 0.04, cz1 - 0.02
        tube(f"rack_frame_{k}", [(rx0, ry, rz0), (rx1, ry, rz0), (rx1, ry, rz1), (rx0, ry, rz1), (rx0, ry, rz0)], 0.0028, "chrome", G, segs=8, caps=False)
        n = 22
        for j in range(n):
            wx = rx0 + (rx1 - rx0) * (j + 0.5) / n
            tube(f"rack_wire_{k}_{j}", [(wx, ry + 0.0035, rz0), (wx, ry + 0.0035, rz1)], 0.0016, "chrome", G, segs=6)
        for rz in (rz0 + 0.12, rz1 - 0.12):
            tube(f"rack_cross_{k}_{rz:.2f}", [(rx0, ry, rz), (rx1, ry, rz)], 0.0022, "chrome", G, segs=6)
    lm = Matrix.Translation(B(cx0, cy1 - 0.07, cz0 + 0.12)) @ Matrix.Rotation(math.radians(90), 4, "Z") @ rot_x_to_z()
    lamp = lathe("oven_lamp_lens", [(0.0, 0.0), (0.019, 0.0), (0.019, 0.003), (0.016, 0.008), (0.009, 0.012), (0.0, 0.013)], "porcelain", G, segs=32)
    lamp.data.transform(lm)
    ring = lathe("oven_lamp_ring", [(0.0185, 0.0), (0.024, 0.0), (0.024, 0.0015), (0.0185, 0.0030)], "chrome", G, segs=32)
    ring.data.transform(lm)
    fx, fy = (cx0 + cx1) / 2, (cy0 + cy1) / 2
    fan = lathe("cav_fan_cover", [(0.10, 0.0), (0.098, 0.006), (0.085, 0.009), (0.03, 0.011), (0.0, 0.011)], "enamel_oven", G, segs=48)
    fan.data.transform(front_M(fx, fy, cz0))
    for j in range(16):
        t = 2 * math.pi * j / 16
        rbox(f"cav_fan_slot_{j}", 0.03, 0.004, 0.002, "toe_kick", G, at_front(fx + math.cos(t) * 0.058, fy + math.sin(t) * 0.058, cz0 + 0.0105, t))
    bx0, bx1 = cx0 + 0.07, cx1 - 0.07
    pts = []
    for j in range(5):
        zz = cz0 + 0.06 + j * (cz1 - cz0 - 0.12) / 4
        pts += [(bx0, cy1 - 0.02, zz), (bx1, cy1 - 0.02, zz)] if j % 2 == 0 else [(bx1, cy1 - 0.02, zz), (bx0, cy1 - 0.02, zz)]
    tube("cav_broil", pts, 0.0045, "steel_dark", G, segs=10)


def _kick(x0, x1, zf, dy0, G):
    """Recessed stainless kick plate with two rows of louvred intake slots."""
    kz = zf - 0.055
    box("range_kick", x0 + 0.008, x1 - 0.008, 0.0, dy0 - 0.008, kz - 0.004, kz, "steel_satin", G, bevel=0.002, uv=dict(size=0.25, grain="x"), cull="-z")
    n = 9
    for row, ry in enumerate((0.04, 0.078)):
        for k in range(n):
            sx = x0 + 0.06 + (x1 - x0 - 0.12) * (k + 0.5) / n
            box(f"kick_slot_{row}_{k}", sx - 0.028, sx + 0.028, ry - 0.0055, ry + 0.0055, kz - 0.001, kz + 0.0004, "toe_kick", G, bevel=0.0015, segs=2)
            # louvre lip: a pressed hood over each slot catches the light
            prism(f"kick_louvre_{row}_{k}", [(kz, ry + 0.0065), (kz + 0.0035, ry + 0.0058), (kz + 0.0035, ry + 0.0048), (kz, ry + 0.0035)], "x",
                  sx - 0.029, sx + 0.029, "steel_satin", G, bevel=0.0006, uv=dict(size=0.25, grain="x"))


# ------------------------------------------------------------------------------------------ hood
def slim_hood(h, wall_z, ceiling, G="cabinets"):
    """Low-profile stainless canopy (underside y0): folded front with a chamfer and hemmed edge, recessed baffle filters,
    two task lights, a button strip, a riveted chimney collar and a two-piece telescoping chimney cover."""
    H = _cfg(HOOD, h)
    x0, x1, y0, d = h["x0"], h["x1"], h["y0"], h["depth"]
    wz, zf = wall_z, wall_z + d
    sh, fb, sb, bb, rc = H["shell_h"], H["front_band"], H["side_band"], H["back_band"], H["recess"]
    st = dict(size=0.25, grain="x", offset=(0.13, 0.41))
    # main shell: L-profile (front band down to y0, recess ceiling at y0+rc), chamfered front-top fold
    prof = [(wz, y0 + rc), (zf - fb, y0 + rc), (zf - fb, y0), (zf, y0), (zf, y0 + sh - 0.016), (zf - 0.016, y0 + sh), (wz, y0 + sh)]
    prism("hood_shell", prof, "x", x0, x1, "steel_satin", G, bevel=0.0018, segs=2, uv=st)
    # hem: a rolled lower front edge (a slightly proud 6 mm return)
    prism("hood_hem", [(zf - 0.002, y0 - 0.0005), (zf + 0.0025, y0 - 0.0005), (zf + 0.0035, y0 + 0.003), (zf + 0.0025, y0 + 0.0065), (zf - 0.002, y0 + 0.0065)],
          "x", x0 + 0.001, x1 - 0.001, "steel_satin", G, bevel=0.001, uv=st)
    # side and back bands framing the filter recess
    for s, (a0, a1) in ((-1, (x0, x0 + sb)), (1, (x1 - sb, x1))):
        box(f"hood_sideband{s}", a0, a1, y0, y0 + rc, wz + bb, zf - fb, "steel_satin", G, bevel=0.0015, uv=dict(st, grain="z"))
    box("hood_backband", x0, x1, y0, y0 + rc, wz, wz + bb, "steel_satin", G, bevel=0.0015, uv=st, cull="-z")
    box("hood_plenum", x0 + sb, x1 - sb, y0 + rc - 0.002, y0 + rc, wz + bb, zf - fb, "steel_dark", G, bevel=0)
    # baffle filters
    nf = H["filters"]
    fx0, fx1 = x0 + sb + 0.004, x1 - sb - 0.004
    fz0, fz1 = wz + bb + 0.004, zf - fb - 0.004
    fw = (fx1 - fx0) / nf
    for i in range(nf):
        a0, a1 = fx0 + i * fw + 0.002, fx0 + (i + 1) * fw - 0.002
        yb = y0 + 0.004
        fr = 0.011
        for nm, b in (("l", (a0, a0 + fr, fz0, fz1)), ("r", (a1 - fr, a1, fz0, fz1)), ("b", (a0, a1, fz0, fz0 + fr)), ("f", (a0, a1, fz1 - fr, fz1))):
            box(f"filter_{i}_{nm}", b[0], b[1], yb, yb + 0.022, b[2], b[3], "steel_satin", G, bevel=0.0018, segs=2,
                uv=dict(st, grain="z" if nm in "lr" else "x"))
        pitch = H["baffle_pitch"]
        nb = int((a1 - a0 - 2 * fr) / pitch)
        off = (a1 - a0 - 2 * fr - nb * pitch) / 2
        for j in range(nb):
            bx = a0 + fr + off + (j + 0.5) * pitch
            hw = pitch * 0.62
            t = 0.0011
            if j % 2 == 0:      # lower channel, opening up (V)
                pr = [(bx - hw, yb + 0.013), (bx, yb + 0.001), (bx + hw, yb + 0.013), (bx + hw - t, yb + 0.0138), (bx, yb + 0.0025), (bx - hw + t, yb + 0.0138)]
            else:               # upper channel, opening down (Λ)
                pr = [(bx - hw, yb + 0.008), (bx - hw + t, yb + 0.0072), (bx, yb + 0.0195), (bx + hw - t, yb + 0.0072), (bx + hw, yb + 0.008), (bx, yb + 0.021)]
            prism(f"baffle_{i}_{j}", pr, "z", fz0 + fr - 0.001, fz1 - fr + 0.001, "steel_satin", G, bevel=0.0004, uv=dict(size=0.25, grain="z"))
        # pull tab
        tube(f"filter_tab_{i}", [((a0 + a1) / 2 - 0.02, yb, fz1 - 0.004), ((a0 + a1) / 2 - 0.02, yb - 0.006, fz1 - 0.008),
                                 ((a0 + a1) / 2 + 0.02, yb - 0.006, fz1 - 0.008), ((a0 + a1) / 2 + 0.02, yb, fz1 - 0.004)], 0.0016, "steel_satin", G, segs=8)
    # task lights in the front band
    lz = zf - H["lamp_dz"]
    for i, lx in enumerate((x0 + H["lamp_dx"], x1 - H["lamp_dx"])):
        lathe(f"hood_lamp_{i}", [(0.0, y0 - 0.0028), (0.022, y0 - 0.0028), (0.0235, y0 - 0.002)], "EMIT_led", "emissive", segs=40, cx=lx, cz=lz)
        lathe(f"hood_lamp_ring_{i}", [(0.0225, y0 - 0.0018), (0.0235, y0 - 0.0034), (0.031, y0 - 0.0034), (0.0335, y0 - 0.0018), (0.0335, y0 + 0.0005)],
              "steel_satin", G, segs=40, cx=lx, cz=lz)
    # rivets along the front band underside
    n = int((x1 - x0 - 0.06) / H["rivet_pitch"])
    for k in range(n + 1):
        rx = x0 + 0.03 + k * (x1 - x0 - 0.06) / n
        if any(abs(rx - lx) < 0.045 for lx in (x0 + H["lamp_dx"], x1 - H["lamp_dx"])):
            continue
        for rz in (zf - fb + 0.012,):
            lathe(f"hood_rivet_{k}", [(0.0, y0 - 0.0012), (0.0016, y0 - 0.0008), (0.0026, y0), (0.0026, y0 + 0.0003)], "steel_satin", G, segs=12, cx=rx, cz=rz)
    # button strip on the front face, right side: four push buttons + a tiny status light
    by = y0 + 0.024
    for k in range(4):
        bxk = x1 - 0.20 + k * 0.032
        b = lathe(f"hood_btn_{k}", [(0.0, 0.0), (0.0075, 0.0), (0.0075, 0.0015), (0.0068, 0.0028), (0.0, 0.0031)], "chrome", G, segs=32)
        b.data.transform(front_M(bxk, by, zf))
        disc(f"hood_btn_ring_{k}", 0.0092, 0.0, "steel_dark", G, front_M(bxk, by, zf - 0.0004), segs=32, r_in=0.0076, h=0.0006)
    lathe("hood_status", [(0.0, 0.0), (0.0018, 0.0), (0.0016, 0.0009), (0.0, 0.0012)], "EMIT_led", "emissive", segs=12).data.transform(front_M(x1 - 0.225, by, zf))
    # chimney cover: lower sleeve + narrower upper sleeve, collar with rivets where it meets the canopy
    c0, c1 = h["chimney"]
    cd = H["chimney_depth"]
    ys = H["chimney_split"]
    sty = dict(size=0.25, grain="y", offset=(0.31, 0.07))
    box("hood_chimney", c0, c1, y0 + sh, ys + 0.06, wz, wz + cd, "steel_satin", G, bevel=0.003, segs=2, uv=sty, cull="-z,+y,-y")
    box("hood_chimney_up", c0 + 0.006, c1 - 0.006, ys, ceiling, wz, wz + cd - 0.006, "steel_satin", G, bevel=0.003, segs=2, uv=dict(sty, offset=(0.7, 0.2)), cull="-z,+y,-y")
    box("hood_collar", c0 - 0.012, c1 + 0.012, y0 + sh, y0 + sh + 0.022, wz, wz + cd + 0.012, "steel_satin", G, bevel=0.002, segs=2, uv=st, cull="-z,-y")
    for k in range(5):
        rx = c0 + (c1 - c0) * k / 4
        lathe(f"collar_rivet_{k}", [(0.0, 0.0), (0.0018, 0.0), (0.0018, 0.0006), (0.0012, 0.0013), (0.0, 0.0015)], "steel_satin", G, segs=12).data.transform(
            front_M(rx, y0 + sh + 0.011, wz + cd + 0.012))
    for s, sx in ((-1, c0 + 0.006), (1, c1 - 0.006)):    # recirc vent slots near the top of the upper sleeve, on the sides
        for k in range(7):
            vy = ceiling - 0.16 - k * 0.022
            box(f"chim_vent_{s}_{k}", sx - 0.0004 if s > 0 else sx - 0.0006, sx + 0.0006 if s > 0 else sx + 0.0004, vy - 0.004, vy + 0.004,
                wz + 0.05, wz + cd - 0.05, "toe_kick", G, bevel=0.0015)
