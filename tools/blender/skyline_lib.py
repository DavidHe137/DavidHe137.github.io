"""Shared skyline geometry library (skyline lead owns this file).

Every generator (tools/blender/gen_*.py) builds into these layers. Coordinates are three.js world metres
(+Y up, the camera looks toward -Z). See docs/skyline/BRIEF.md for the attribute and type-id contract.
"""
import bpy, math, random, os

# building / surface type ids, shared with the shaders in src/world/skyline*.js
T_MID, T_OFFICE, T_GLASS, T_DECO, T_PENCIL, T_CROWN, T_ROOF, T_METAL, T_GROUND, T_MASONRY = 0, 1, 2, 3, 4, 5, 6, 7, 8, 9
T_NBRICK, T_NROOF, T_NMETAL, T_NWOOD, T_NIRON, T_NSTONE, T_NWIN, T_NGROUND = 20, 21, 22, 23, 24, 25, 26, 27
# facades unit (30-49): 30 walkup, 31 loft, 32 prewar office, 33 deco shaft, 34 gothic terra cotta, 35 postwar slab, 36 curtain wall,
#   37 glass supertall, 38 modern residential, 39 postwar brick housing, 40 floodlit masonry crown (_INFO2.y = lit-tier base, .z = light
#   colour), 41 lit glass lantern, 42 spire/mast (.z = LED level), 43 roof, 44 rooftop mechanical, 45 water tank, 46 cornice/parapet,
#   47 postmodern stone, 48 ground, 49 copper/metal crown (.z < 0.2 gilt, < 0.7 verdigris, else steel)
# near-field unit: 50-69; bridges unit: 70-89 (see their generators)
# NOTE: Blender's glTF exporter flips TEXCOORD_0.v (v' = 1 - v); shaders should take facade height from world y - _INFO.z.
R = random.Random(7)          # generators should make their own random.Random(seed) for stability

# ---------------------------------------------------------------- geometry containers
class Tris:
    def __init__(s, name):
        s.name = name; s.P = []; s.UV = []; s.I1 = []; s.I2 = []; s.F = []
    def poly(s, pts, uvs, i1, i2):
        base = len(s.P)
        for p, uv in zip(pts, uvs):
            s.P.append(p); s.UV.append(uv); s.I1.append(i1); s.I2.append(i2)
        s.F.append(tuple(range(base, base + len(pts))))

class Pts:
    def __init__(s, name, attrs):
        s.name = name; s.P = []; s.A = {a: [] for a in attrs}
    def add(s, p, **kw):
        s.P.append(p)
        for k in s.A: s.A[k].append(kw[k])

class Lines:
    def __init__(s, name):
        s.name = name; s.P = []; s.E = []; s.W = []
    def strip(s, pts, w):
        base = len(s.P)
        for p in pts: s.P.append(p); s.W.append(w)
        for i in range(len(pts) - 1): s.E.append((base + i, base + i + 1))

def signed_area(poly):
    a = 0.0
    for i in range(len(poly)):
        x0, z0 = poly[i]; x1, z1 = poly[(i + 1) % len(poly)]
        a += x0 * z1 - x1 * z0
    return a

def xf(poly, cx, cz, rot, sx=1.0, sz=None):
    sz = sx if sz is None else sz
    c, s_ = math.cos(rot), math.sin(rot)
    return [(cx + (x * sx) * c - (z * sz) * s_, cz + (x * sx) * s_ + (z * sz) * c) for x, z in poly]

def rect(w, d): return [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
def chamfer(w, d, c):
    w2, d2 = w / 2, d / 2
    return [(-w2 + c, -d2), (w2 - c, -d2), (w2, -d2 + c), (w2, d2 - c), (w2 - c, d2), (-w2 + c, d2), (-w2, d2 - c), (-w2, -d2 + c)]
def circle(r, n=16, rz=None):
    rz = r if rz is None else rz
    return [(r * math.cos(2 * math.pi * i / n), rz * math.sin(2 * math.pi * i / n)) for i in range(n)]
def rounded(w, d, r, n=4):
    out = []
    for cx, cz, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return out
def notched(w, d, n):
    w2, d2 = w / 2, d / 2
    return [(-w2 + n, -d2), (w2 - n, -d2), (w2 - n, -d2 + n), (w2, -d2 + n), (w2, d2 - n), (w2 - n, d2 - n), (w2 - n, d2), (-w2 + n, d2), (-w2 + n, d2 - n), (-w2, d2 - n), (-w2, -d2 + n), (-w2 + n, -d2 + n)]

def prism(L, bot, y0, y1, info, top=None, cap=True, u0=0.0, ytop=None, vscale=1.0):
    """Extrude polygon bot (world xz) from y0 to y1. top: optional polygon at y1 (taper).
    ytop: optional per-vertex top heights. info = (bid, type, ground, topy, crowny, seed2)."""
    top = top or bot
    if signed_area(bot) > 0:
        bot = bot[::-1]; top = top[::-1]
        if ytop: ytop = ytop[::-1]
    n = len(bot)
    yt = ytop or [y1] * n
    bid, ty, g, tpy, cy, s2 = info
    i1, i2 = (bid, ty, g), (tpy, cy, s2)
    u = u0
    for i in range(n):
        j = (i + 1) % n
        a0, b0 = bot[i], bot[j]
        a1, b1 = top[i], top[j]
        el = math.hypot(b0[0] - a0[0], b0[1] - a0[1])
        if el < 1e-4: continue
        P = [(a0[0], y0, a0[1]), (b0[0], y0, b0[1]), (b1[0], yt[j], b1[1]), (a1[0], yt[i], a1[1])]
        UV = [(u, (y0 - g) * vscale), (u + el, (y0 - g) * vscale), (u + el, (yt[j] - g) * vscale), (u, (yt[i] - g) * vscale)]
        if math.hypot(b1[0] - a1[0], b1[1] - a1[1]) < 1e-4:
            L.poly([P[0], P[1], P[2]], [UV[0], UV[1], ((UV[2][0] + UV[3][0]) / 2, UV[2][1])], i1, i2)
        else:
            L.poly(P, UV, i1, i2)
        u += el
    if cap:
        cx = sum(p[0] for p in top) / n; cz = sum(p[1] for p in top) / n
        area = abs(signed_area(top))
        if area > 1e-3:
            ycen = sum(yt) / n
            for i in range(n):
                j = (i + 1) % n
                L.poly([(cx, ycen, cz), (top[i][0], yt[i], top[i][1]), (top[j][0], yt[j], top[j][1])],
                       [(cx, cz), (top[i][0], top[i][1]), (top[j][0], top[j][1])], (bid, T_ROOF if ty not in (T_CROWN, T_MASONRY, T_NROOF, T_NSTONE, T_NMETAL, T_NWOOD) else ty, g), i2)
    return u

def cylinder(L, cx, cz, r, y0, y1, info, n=12, r1=None, cap=True):
    r1 = r if r1 is None else r1
    prism(L, xf(circle(r, n), cx, cz, 0), y0, y1, info, top=xf(circle(r1, n), cx, cz, 0) if r1 != r else None, cap=cap)

def beam(L, a, b, w, h, info):
    """Box beam between points a and b (3D), cross-section w (horizontal) x h (vertical)."""
    ax, ay, az = a; bx, by, bz = b
    dx, dy, dz = bx - ax, by - ay, bz - az
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    if ln < 1e-5: return
    ux, uy, uz = dx / ln, dy / ln, dz / ln
    # side vector: horizontal perpendicular (or x if vertical)
    sx, sz = -uz, ux
    sl = math.hypot(sx, sz)
    if sl < 1e-4: sx, sy, sz = 1.0, 0.0, 0.0
    else: sx, sy, sz = sx / sl, 0.0, sz / sl
    # up = u x s
    tx, ty, tz = uy * sz - uz * sy, uz * sx - ux * sz, ux * sy - uy * sx
    hw, hh = w / 2, h / 2
    corners = [(-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh)]
    def P(c, end):
        ox, oy, oz = (ax, ay, az) if end == 0 else (bx, by, bz)
        return (ox + sx * c[0] + tx * c[1], oy + sy * c[0] + ty * c[1], oz + sz * c[0] + tz * c[1])
    bid, typ, g, tpy, cy, s2 = info
    for i in range(4):
        j = (i + 1) % 4
        L.poly([P(corners[i], 0), P(corners[j], 0), P(corners[j], 1), P(corners[i], 1)],
               [(0, 0), (w, 0), (w, ln), (0, ln)], (bid, typ, g), (tpy, cy, s2))
    for end, order in ((0, [3, 2, 1, 0]), (1, [0, 1, 2, 3])):
        L.poly([P(corners[k], end) for k in order], [(0, 0)] * 4, (bid, typ, g), (tpy, cy, s2))

# ---------------------------------------------------------------- layers
city = Tris("city"); near = Tris("near"); bridge = Tris("bridge")
lines = Lines("lines")
lights = Pts("lights", ["_LC", "_LP", "_LQ"])
traffic = Pts("traffic", ["_TDIR", "_TP"])
BID = [0]
def nid():
    BID[0] += 1
    return float(BID[0])

AVI_RED = (1.0, 0.06, 0.02)
def light(p, col, inten, size, mode=0, phase=None, period=2.0, flags=0.0):
    lights.add(p, _LC=col, _LP=(inten, size, float(mode)), _LQ=(R.random() if phase is None else phase, period, flags))

def aviation(x, y, z, strobe=False):
    light((x, y, z), AVI_RED, 18.0, 0.9, mode=1, phase=R.random(), period=R.uniform(1.6, 2.4))
    if strobe: light((x, y + 2, z), (1.0, 0.95, 0.9), 120.0, 0.5, mode=2, phase=R.random(), period=R.uniform(1.4, 1.8))

def info(bid, ty, g, top, crown=None, s2=None):
    return (bid, float(ty), g, top, crown if crown is not None else top, R.random() if s2 is None else s2)

def water_tower(L, cx, cy, cz, s, ty_wood, ty_iron, g):
    """Classic NYC wooden rooftop water tank on a steel stand. s = scale (1 = 4.2 m tank)."""
    bid = nid()
    r = 2.1 * s; leg = 4.2 * s; th = 4.8 * s
    for a in range(4):
        ang = math.pi / 4 + a * math.pi / 2
        lx, lz = cx + math.cos(ang) * r * 0.75, cz + math.sin(ang) * r * 0.75
        beam(L, (lx, cy, lz), (cx + math.cos(ang) * r * 0.62, cy + leg, cz + math.sin(ang) * r * 0.62), 0.22 * s, 0.22 * s, info(bid, ty_iron, g, cy + leg))
    beam(L, (cx - r * 0.55, cy + leg * 0.5, cz - r * 0.55), (cx + r * 0.55, cy + leg * 0.5, cz + r * 0.55), 0.1 * s, 0.1 * s, info(bid, ty_iron, g, cy + leg))
    beam(L, (cx + r * 0.55, cy + leg * 0.5, cz - r * 0.55), (cx - r * 0.55, cy + leg * 0.5, cz + r * 0.55), 0.1 * s, 0.1 * s, info(bid, ty_iron, g, cy + leg))
    prism(L, xf(circle(r * 1.05, 16), cx, cz, 0), cy + leg - 0.25 * s, cy + leg, info(bid, ty_iron, g, cy + leg))
    prism(L, xf(circle(r, 20), cx, cz, 0), cy + leg, cy + leg + th, info(bid, ty_wood, cy + leg, cy + leg + th), cap=False, top=xf(circle(r * 0.96, 20), cx, cz, 0))
    prism(L, xf(circle(r * 1.02, 20), cx, cz, 0), cy + leg + th, cy + leg + th + 1.7 * s, info(bid, ty_iron if L is near else T_ROOF, g, cy + leg + th + 1.7 * s), top=xf(circle(0.12 * s, 20), cx, cz, 0))
    return cy + leg + th + 1.7 * s

# ---------------------------------------------------------------- write to Blender + export
def bl_co(p): return (p[0], -p[2], p[1])

def mk_material(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    return m

def tris_object(T, mat, parent):
    if not T.F:
        return None
    me = bpy.data.meshes.new(T.name)
    me.from_pydata([bl_co(p) for p in T.P], [], T.F)
    me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uvl.data[li].uv = T.UV[vi]
    a1 = me.attributes.new("_INFO", "FLOAT_VECTOR", "POINT")
    a2 = me.attributes.new("_INFO2", "FLOAT_VECTOR", "POINT")
    a1.data.foreach_set("vector", [c for v in T.I1 for c in v])
    a2.data.foreach_set("vector", [c for v in T.I2 for c in v])
    for p in me.polygons: p.use_smooth = False
    me.materials.append(mk_material(mat))
    ob = bpy.data.objects.new(T.name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    return ob

def pts_object(Pp, mat, parent):
    if not Pp.P:
        return None   # an empty point layer would crash attribute creation; just omit it
    me = bpy.data.meshes.new(Pp.name)
    me.from_pydata([bl_co(p) for p in Pp.P], [], [])
    for k, vals in Pp.A.items():
        n = len(vals[0])
        # custom attributes are exported verbatim (no axis conversion): they are already in three.js space
        a = me.attributes.new(k, "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", [c for v in vals for c in v])
    me.materials.append(mk_material(mat))
    ob = bpy.data.objects.new(Pp.name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    return ob

def lines_object(Ln, mat, parent):
    if not Ln.E:
        return None
    me = bpy.data.meshes.new(Ln.name)
    me.from_pydata([bl_co(p) for p in Ln.P], Ln.E, [])
    a = me.attributes.new("_LW", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", [c for v in Ln.W for c in v])
    me.materials.append(mk_material(mat))
    ob = bpy.data.objects.new(Ln.name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    return ob


def export_all(out, extra_tris=(), extra_pts=(), extra_lines=(), boats=None):
    """Write every layer under a root empty named "skyline" and export a GLB to `out`."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root = bpy.data.objects.new("skyline", None)
    bpy.context.scene.collection.objects.link(root)
    tris_object(city, "SKY_city", root)
    tris_object(near, "SKY_near", root)
    tris_object(bridge, "SKY_bridge", root)
    lines_object(lines, "SKY_lines", root)
    pts_object(lights, "SKY_lights", root)
    pts_object(traffic, "SKY_traffic", root)
    for T, mat in extra_tris: tris_object(T, mat, root)
    for P, mat in extra_pts: pts_object(P, mat, root)
    for Ln, mat in extra_lines: lines_object(Ln, mat, root)
    for name, (L, P) in (boats or {}).items():
        ob = tris_object(L, "SKY_near", root)
        if ob: pts_object(P, "SKY_lights", ob)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_attributes=True, use_mesh_edges=True, use_mesh_vertices=True,
                              export_yup=True, export_apply=False, export_materials="EXPORT", export_normals=True, export_tangents=False)
