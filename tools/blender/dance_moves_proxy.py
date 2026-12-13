"""Quadruped proxy rat (SPEC §20b) for authoring the dance moves before the character
track's new rig lands. §9 bone names, chubby bead-eyed body, rest = standing on all fours.

    blender -b --factory-startup -P tools/blender/dance_moves_proxy.py -- [--out assets/build/rat_quad_proxy.glb]

Rest convention (Blender axes; the rat faces -Y, its left is +X, up is +Z; three.js: faces +Z):
  spine horizontal from the rump (hips) forward to the head; front legs (shoulder > upper_arm >
  forearm > hand) and hind legs (thigh > shin > foot > toe) point down to the floor with the
  paws flat; the tail lies back along the floor.
Proportions follow §20b: body length (nose to rump) ~ 2.2 x shoulder height, round rump.
All dimensions are in PARAMS so a re-proportioned proxy is a one-line edit.
"""

import sys, os, math
import bpy, bmesh
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
args = dict(zip(argv[::2], argv[1::2]))
OUT = args.get("--out", "assets/build/rat_quad_proxy.glb")

PARAMS = dict(
    shoulder_h=0.046,   # shoulder joint height on all fours
    back_h=0.062,       # top of the back over the rump
    hip_h=0.044,        # hip joint height
    body_len=0.105,     # rump to nose tip
    head_len=0.040,
    tail_len=0.130,
    fur="#8a7158", belly="#e8dccb", skin="#eba3a0", eye="#0b0807",
)
P = PARAMS


def _sk():
    S = []
    add = lambda n, p, h, t: S.append((n, p, Vector(h), Vector(t)))
    rump_y = 0.034
    nose_y = rump_y - P["body_len"]
    add("root", None, (0, 0, 0), (0, -0.03, 0))
    add("hips", "root", (0, rump_y, P["hip_h"]), (0, 0.018, P["hip_h"] + 0.004))
    add("spine_01", "hips", (0, 0.018, P["hip_h"] + 0.004), (0, 0.002, P["hip_h"] + 0.006))
    add("spine_02", "spine_01", (0, 0.002, P["hip_h"] + 0.006), (0, -0.014, P["shoulder_h"] + 0.006))
    add("chest", "spine_02", (0, -0.014, P["shoulder_h"] + 0.006), (0, -0.028, P["shoulder_h"] + 0.007))
    add("neck", "chest", (0, -0.028, P["shoulder_h"] + 0.007), (0, -0.038, P["shoulder_h"] + 0.011))
    hy0 = -0.038
    add("head", "neck", (0, hy0, P["shoulder_h"] + 0.011), (0, nose_y + 0.004, P["shoulder_h"] + 0.004))
    hz = P["shoulder_h"] + 0.011
    add("jaw", "head", (0, hy0 - 0.010, hz - 0.006), (0, nose_y + 0.010, hz - 0.012))
    add("nose", "head", (0, nose_y + 0.004, hz - 0.006), (0, nose_y - 0.002, hz - 0.007))
    for s, x in (("L", 1), ("R", -1)):
        ey = hy0 - 0.017
        add(f"eye.{s}", "head", (0.0105 * x, ey, hz + 0.004), (0.0105 * x, ey - 0.004, hz + 0.004))
        add(f"lid_upper.{s}", "head", (0.0105 * x, ey, hz + 0.004), (0.0105 * x, ey - 0.003, hz + 0.006))
        add(f"lid_lower.{s}", "head", (0.0105 * x, ey, hz + 0.004), (0.0105 * x, ey - 0.003, hz + 0.002))
        add(f"brow.{s}", "head", (0.0105 * x, ey, hz + 0.008), (0.0105 * x, ey - 0.003, hz + 0.009))
        add(f"ear_01.{s}", "head", (0.011 * x, hy0 - 0.004, hz + 0.011), (0.017 * x, hy0 - 0.003, hz + 0.019))
        add(f"ear_02.{s}", f"ear_01.{s}", (0.017 * x, hy0 - 0.003, hz + 0.019), (0.022 * x, hy0 - 0.002, hz + 0.027))
        add(f"whiskers.{s}", "head", (0.004 * x, nose_y + 0.008, hz - 0.006), (0.018 * x, nose_y + 0.010, hz - 0.006))
        # front leg: shoulder joint near the chest side, straight down to a flat paw
        sx = 0.0125 * x
        sy = -0.026
        add(f"shoulder.{s}", "chest", (0.004 * x, -0.020, P["shoulder_h"] + 0.004), (sx, sy, P["shoulder_h"]))
        add(f"upper_arm.{s}", f"shoulder.{s}", (sx, sy, P["shoulder_h"]), (sx, sy - 0.002, 0.024))
        add(f"forearm.{s}", f"upper_arm.{s}", (sx, sy - 0.002, 0.024), (sx, sy - 0.003, 0.0045))
        add(f"hand.{s}", f"forearm.{s}", (sx, sy - 0.003, 0.0045), (sx, sy - 0.011, 0.0015))
        for i, off in enumerate((-0.003, -0.001, 0.001, 0.003)):
            fx = sx + off * x
            add(f"finger_{i+1}_01.{s}", f"hand.{s}", (fx, sy - 0.011, 0.0015), (fx, sy - 0.014, 0.0012))
            add(f"finger_{i+1}_02.{s}", f"finger_{i+1}_01.{s}", (fx, sy - 0.014, 0.0012), (fx, sy - 0.016, 0.0010))
        add(f"prop.{s}", f"hand.{s}", (sx, sy - 0.008, 0.003), (sx, sy - 0.014, 0.003))
        # hind leg: thigh forward-down, shin back-down, long plantigrade foot forward
        tx = 0.016 * x
        add(f"thigh.{s}", "hips", (tx, rump_y - 0.004, P["hip_h"] - 0.004), (tx, rump_y - 0.016, 0.022))
        add(f"shin.{s}", f"thigh.{s}", (tx, rump_y - 0.016, 0.022), (tx, rump_y - 0.002, 0.0055))
        add(f"foot.{s}", f"shin.{s}", (tx, rump_y - 0.002, 0.0055), (tx, rump_y - 0.022, 0.0016))
        add(f"toe.{s}", f"foot.{s}", (tx, rump_y - 0.022, 0.0016), (tx, rump_y - 0.030, 0.0010))
    # tail: base under the rump, drooping to the floor then running back
    pts = [Vector((0, rump_y + 0.010, P["hip_h"] - 0.010))]
    seg = P["tail_len"] / 14
    d = Vector((0, 0.7, -0.7)).normalized()
    prev = "hips"
    for i in range(14):
        a = pts[-1]
        if a.z < 0.006:
            d = Vector((0, 1, 0))
        else:
            d = d.lerp(Vector((0, 1, -0.05)), 0.25).normalized()
        b = a + d * seg
        b.z = max(b.z, 0.0025)
        pts.append(b)
        add(f"tail_{i+1:02d}", prev, tuple(a), tuple(b))
        prev = f"tail_{i+1:02d}"
    return S


SKELETON = _sk()
NON_DEFORM = ("root", "prop.", "lid_", "brow.", "eye.", "jaw")


def build_armature():
    arm = bpy.data.armatures.new("rat")
    obj = bpy.data.objects.new("rat", arm)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    ebs = {}
    for n, p, h, t in SKELETON:
        eb = arm.edit_bones.new(n)
        eb.head, eb.tail = h, t
        up = Vector((0, 0, 1)) if abs((t - h).normalized().z) < 0.9 else Vector((0, -1, 0))
        eb.align_roll(up)
        if p:
            eb.parent = ebs[p]
        eb.use_deform = not n.startswith(NON_DEFORM)
        ebs[n] = eb
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def hexcol(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def vc_material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    ca = nt.nodes.new("ShaderNodeVertexColor")
    nt.links.new(ca.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.75
    return m


def flat_material(name, col, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(hexcol(col)), 1)
    b.inputs["Roughness"].default_value = rough
    return m


def body_mesh(arm):
    """Metaball body: rump, belly, chest, head cone, muzzle, cheeks and four stubby legs,
    polygonised into one smooth chubby mesh."""
    mb = bpy.data.metaballs.new("body_mb")
    K = 10.0  # metaball resolution is clamped (~5 mm): polygonise at 10x scale, then shrink
    mb.resolution = 0.012
    mb.render_resolution = 0.012
    mb.threshold = 0.6
    ob = bpy.data.objects.new("body_mb", mb)
    bpy.context.scene.collection.objects.link(ob)
    B = {n: (h, t) for n, p, h, t in SKELETON}

    def ell(c, r, rot=None, stiff=2.0):
        e = mb.elements.new(type="ELLIPSOID")
        e.co = Vector(c) * K
        e.size_x, e.size_y, e.size_z = [v * K for v in r]
        e.radius = 1.0  # ellipsoid extent = radius x size
        e.stiffness = stiff
        if rot:
            e.rotation = rot

    def cap(a, b, r, stiff=2.0):
        a, b = Vector(a), Vector(b)
        e = mb.elements.new(type="CAPSULE")
        e.co = (a + b) / 2 * K
        d = (b - a)
        e.size_x = d.length / 2 * K
        e.radius = r * K
        e.stiffness = stiff
        e.rotation = Vector((1, 0, 0)).rotation_difference(d.normalized())

    hz = P["shoulder_h"] + 0.011
    ell((0, 0.018, 0.034), (0.036, 0.037, 0.032))      # round rump
    ell((0, -0.004, 0.031), (0.032, 0.033, 0.028))     # belly
    ell((0, -0.024, 0.037), (0.023, 0.022, 0.024))     # chest
    ell((0, -0.036, hz - 0.006), (0.019, 0.018, 0.019))  # neck: head flows into the body
    ell((0, -0.048, hz), (0.019, 0.022, 0.018))        # head
    ell((0, -0.064, hz - 0.004), (0.010, 0.013, 0.010))  # muzzle
    for x in (1, -1):
        ell((0.008 * x, -0.058, hz - 0.006), (0.008, 0.008, 0.007))  # cheeks
        h2, t2 = B[f"thigh.{'L' if x > 0 else 'R'}"]
        ell(h2 + Vector((0, -0.004, -0.008)), (0.012, 0.016, 0.014))  # haunch
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    me.transform(Matrix.Scale(1.0 / K, 4))
    body = bpy.data.objects.new("body", me)
    bpy.context.scene.collection.objects.link(body)
    bpy.data.objects.remove(ob, do_unlink=True)
    # paws: small flattened pills along the hand / foot bones
    bm = bmesh.new()
    bm.from_mesh(me)
    for s in ("L", "R"):
        for bn, r in ((f"hand.{s}", 0.0034), (f"foot.{s}", 0.0036)):
            h, t = B[bn]
            m = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0)
            d = (t - h)
            M = Matrix.Translation((h + t) / 2 + Vector((0, 0, 0.0005))) @ d.to_track_quat("Y", "Z").to_matrix().to_4x4() @ Matrix.Diagonal((r * 1.15, d.length * 0.6, r * 0.6, 1))
            bmesh.ops.transform(bm, matrix=M, verts=m["verts"])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return body


def tube(name, pts, r0, r1, N=12, cap_end=True):
    bm = bmesh.new()
    rings = []
    for i, c in enumerate(pts):
        k = i / (len(pts) - 1)
        r = r0 * (1 - k) + r1 * k
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        q = d.to_track_quat("Y", "Z")
        rings.append([bm.verts.new(c + q @ Vector((math.cos(a) * r, 0, math.sin(a) * r))) for a in [2 * math.pi * j / N for j in range(N)]])
    for a, b in zip(rings, rings[1:]):
        for j in range(N):
            bm.faces.new((a[j], a[(j + 1) % N], b[(j + 1) % N], b[j]))
    for ring, end, sgn in ((rings[0], pts[0], -1), (rings[-1], pts[-1], 1)):
        d = (pts[1] - pts[0]) if sgn < 0 else (pts[-1] - pts[-2])
        tip = bm.verts.new(end + d.normalized() * sgn * r1 * 0.6)
        for j in range(N):
            f = (ring[j], ring[(j + 1) % N], tip) if sgn > 0 else (ring[(j + 1) % N], ring[j], tip)
            bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tail_mesh():
    B = [(n, h, t) for n, p, h, t in SKELETON if n.startswith("tail_")]
    bm = bmesh.new()
    rings = []
    N = 10
    pts = [B[0][1]] + [t for _, h, t in B]
    for i, c in enumerate(pts):
        k = i / (len(pts) - 1)
        r = 0.0042 * (1 - k) + 0.0006 * k
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        q = d.to_track_quat("Y", "Z")
        ring = [bm.verts.new(c + q @ Vector((math.cos(a) * r, 0, math.sin(a) * r))) for a in [2 * math.pi * j / N for j in range(N)]]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(N):
            bm.faces.new((a[j], a[(j + 1) % N], b[(j + 1) % N], b[j]))
    tip = bm.verts.new(pts[-1] + (pts[-1] - pts[-2]).normalized() * 0.002)
    for j in range(N):
        bm.faces.new((rings[-1][j], rings[-1][(j + 1) % N], tip))
    me = bpy.data.meshes.new("tail")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("tail", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    return (p - (a + ab * t)).length


def skin(ob, arm, bones, color_fn=None):
    """Distance-based weights (inverse 4th power over the 3 nearest bone segments)."""
    segs = {n: (h, t) for n, p, h, t in SKELETON if n in bones}
    for n in segs:
        ob.vertex_groups.new(name=n)
    cols = []
    LIMB = ("shoulder", "upper_arm", "forearm", "hand", "thigh", "shin", "foot", "toe")

    def dist(v, n):
        d = seg_dist(v.co, *segs[n])
        if n.startswith(LIMB) and color_fn:  # body skin: a limb only owns its own cylinder
            if d > 0.0085:
                return 9.0
            if core(v) < 0.0215:
                return 9.0  # inside the body core the spine owns the skin, even next to a leg
            d = d * 1.4
        return d
    CORE = [n for n in ("hips", "spine_01", "spine_02", "chest", "neck") if n in segs]

    def core(v):
        return min(seg_dist(v.co, *segs[n]) for n in CORE) if CORE else 1.0
    for v in ob.data.vertices:
        ds = [x for x in sorted(((dist(v, n), n) for n in segs))[:4] if x[0] < 1.0]
        ws = [(1.0 / (d + 0.003) ** 3, n) for d, n in ds]
        tot = sum(w for w, _ in ws)
        for w, n in ws:
            ob.vertex_groups[n].add([v.index], w / tot, "REPLACE")
        if color_fn:
            cols.append(color_fn(v, ds[0][1]))
    mod = ob.modifiers.new("arm", "ARMATURE")
    mod.object = arm
    ob.parent = arm
    if color_fn:
        ca = ob.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        for i, c in enumerate(cols):
            ca.data[i].color = (*lin(c), 1.0)


def rigid(ob, arm, bone):
    mw = ob.matrix_world.copy()
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    ob.matrix_world = mw


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm = build_armature()
    fur, belly, pink = hexcol(P["fur"]), hexcol(P["belly"]), hexcol(P["skin"])
    body = body_mesh(arm)
    deform = [n for n, p, h, t in SKELETON if not n.startswith(NON_DEFORM) and not n.startswith(("tail", "ear", "whisk", "finger", "nose", "upper_arm", "forearm", "shoulder"))]

    def body_col(v, nearest):
        if nearest.startswith(("hand", "foot", "toe")):
            return pink
        k = max(0.0, min(1.0, (0.030 - v.co.z) / 0.012)) * (1.0 if v.co.y > -0.05 else 0.0)  # pale underside
        k = max(k, max(0.0, min(1.0, (-0.060 - v.co.y) / 0.008)) * 0.6)  # pale muzzle
        c = tuple(a + (b - a) * k for a, b in zip(fur, belly))
        if v.co.y < -0.068 + 0.004 and v.co.z < P["shoulder_h"] + 0.010:  # nose tip
            c = pink
        return c

    skin(body, arm, deform, body_col)
    body.data.materials.append(vc_material("FUR_rat_proxy"))
    # legs: separate tubes emerging from under the fur (front legs and shins), so raising a
    # paw never tears the body skin
    B0 = {n: (h, t) for n, p, h, t in SKELETON}
    legmat = flat_material("FUR_legs", "#b9a48e", 0.75)
    for s in ("L", "R"):
        ua, fa, ha = B0[f"upper_arm.{s}"][0], B0[f"forearm.{s}"][0], B0[f"hand.{s}"][0]
        top = ua + Vector((0, 0.002, 0.004))
        lg = tube(f"leg_front.{s}", [top, top.lerp(fa, 0.5), fa, fa.lerp(ha, 0.5), ha], 0.0058, 0.0040)
        skin(lg, arm, [f"upper_arm.{s}", f"forearm.{s}", f"hand.{s}"])
        lg.data.materials.append(legmat)
        sh, ft = B0[f"shin.{s}"][0], B0[f"foot.{s}"][0]
        lg = tube(f"leg_hind.{s}", [sh, sh.lerp(ft, 0.5), ft], 0.0058, 0.0042)
        skin(lg, arm, [f"thigh.{s}", f"shin.{s}", f"foot.{s}"])
        lg.data.materials.append(legmat)
    tail = tail_mesh()
    skin(tail, arm, [f"tail_{i:02d}" for i in range(1, 15)])
    tail.data.materials.append(flat_material("SKIN_tail", P["skin"], 0.45))
    B = {n: (h, t) for n, p, h, t in SKELETON}
    bpy.context.view_layer.update()
    hzc = P["shoulder_h"] + 0.011

    def surface(origin_out, center, sink):
        d = (center - origin_out).normalized()
        ok, loc, nor, idx = body.ray_cast(origin_out, d)
        return (loc - d * -sink) if ok else center
    # ears: thin round discs on ear_01, eyes: black beads on the head, nose ball
    for s, x in (("L", 1), ("R", -1)):
        h, t = B[f"ear_01.{s}"]
        base = surface(Vector((0.03 * x, -0.044, hzc + 0.030)), Vector((0, -0.046, hzc)), 0.0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=1.0, location=base + Vector((0.004 * x, 0.001, 0.0065)))
        e = bpy.context.active_object
        e.name = f"ear.{s}"
        e.scale = (0.0090, 0.0018, 0.0092)
        e.rotation_euler = (0, math.radians(-18 * x), math.radians(14 * x))
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        bpy.ops.object.shade_smooth()
        e.data.materials.append(flat_material("SKIN_ear", P["skin"], 0.5))
        rigid(e, arm, f"ear_01.{s}")
        h, t = B[f"eye.{s}"]
        eye_at = surface(Vector((0.04 * x, -0.068, hzc + 0.012)), Vector((0, -0.050, hzc + 0.002)), 0.0011)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.0022, location=eye_at)
        ey = bpy.context.active_object
        ey.name = f"eyebead.{s}"
        bpy.ops.object.shade_smooth()
        ey.data.materials.append(flat_material("EYE_bead", P["eye"], 0.12))
        rigid(ey, arm, "head")
    h, t = B["nose"]
    nose_at = surface(Vector((0, -0.10, hzc - 0.004)), Vector((0, -0.05, hzc - 0.004)), 0.0012)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=0.0030, location=nose_at)
    no = bpy.context.active_object
    no.name = "nose_ball"
    bpy.ops.object.shade_smooth()
    no.data.materials.append(flat_material("SKIN_nose", "#e88a86", 0.35))
    rigid(no, arm, "nose")
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), export_format="GLB", export_skins=True, export_yup=True,
                              export_animations=False, export_vertex_color="ACTIVE", export_extras=True)
    print("PROXY_OK", OUT, len(body.data.vertices), "verts")


main()
