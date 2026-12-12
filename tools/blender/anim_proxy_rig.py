"""Proxy rat rig for the animation track (SPEC §9 skeleton, ~0.17 m standing).

    blender -b --factory-startup -P tools/blender/anim_proxy_rig.py -- \
        --out assets/models/rat_proxy.glb [--blend assets/build/anim_proxy.blend]

Builds the contract skeleton plus a smooth-skinned stand-in body (ellipsoid parts with
distance-blended weights) so clips can be judged before the character track's rat.glb
lands. Material names follow the §5 prefixes so the engine's hooks still apply.
"""

import sys, os, math
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim_lib as L

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
args = dict(zip(argv[::2], argv[1::2]))
OUT = args.get("--out", "assets/models/rat_proxy.glb")
BLEND = args.get("--blend", "assets/build/anim_proxy.blend")

bpy.ops.wm.read_factory_settings(use_empty=True)
arm = L.build_armature("rat_proxy")
rest = L.Rest(arm)

MATS = {}


def mat(name, rgb, rough=0.6, metal=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    MATS[name] = m
    return m


FUR = mat("FUR_proxy", (0.30, 0.33, 0.38), 0.85)
BELLY = mat("FUR_proxy_belly", (0.55, 0.56, 0.60), 0.9)
SKIN = mat("SKIN_proxy", (0.86, 0.50, 0.50), 0.5)
EYE = mat("EYE_proxy", (0.95, 0.94, 0.92), 0.08)
PUPIL = mat("EYE_proxy_iris", (0.08, 0.04, 0.02), 0.05)
mat_index = {}
mats = [FUR, BELLY, SKIN, EYE, PUPIL]
for i, m in enumerate(mats):
    mat_index[m.name] = i

bm = bmesh.new()
deform = bm.verts.layers.deform.verify()
groups = [b.name for b in arm.data.bones if b.use_deform]
gidx = {n: i for i, n in enumerate(groups)}


def ellipsoid(center, radii, rot=Matrix.Identity(3), m=FUR, weights=None, segs=20, rings=14):
    """weights: callable(local_world_pos) -> {bone: w} or a bone name."""
    ret = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    vs = ret["verts"]
    S = Matrix.Diagonal(Vector(radii))
    M = rot @ S
    for v in vs:
        v.co = Vector(center) + M @ v.co
        w = weights(v.co) if callable(weights) else {weights: 1.0}
        for b, val in w.items():
            if val > 1e-4:
                v[deform][gidx[b]] = val
    faces = {f for v in vs for f in v.link_faces}
    for f in faces:
        f.material_index = mat_index[m.name]
        f.smooth = True
    return vs


def along(a, b, r, m, bone, ext=0.4, rr=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    c = (a + b) / 2
    R = L.frame_from(d, Vector((0, 0, 1)) if abs(d.normalized().z) < 0.9 else Vector((0, 1, 0)))
    # frame_from puts the segment on local Y
    radii = (r, d.length / 2 + r * ext, rr or r)
    return ellipsoid(c, radii, R, m, bone, segs=14, rings=10)


def chain_w(names, axis_pts):
    """Blend weights between consecutive bones by projection onto their segments."""

    def f(p):
        best = []
        for n in names:
            h, t = rest.head(n), rest.tail(n)
            d = t - h
            s = max(0.0, min(1.0, (p - h).dot(d) / d.length_squared))
            q = h + d * s
            best.append((n, (p - q).length))
        ws = {n: 1.0 / (dist + 0.004) ** 4 for n, dist in best}
        tot = sum(ws.values())
        return {n: w / tot for n, w in ws.items()}

    return f


trunk = chain_w(["hips", "spine_01", "spine_02", "chest", "neck"], None)
# body: pear-shaped belly, chest, neck
ellipsoid((0, -0.002, 0.079), (0.0245, 0.0225, 0.031), m=FUR, weights=trunk, segs=28, rings=18)
ellipsoid((0, -0.0075, 0.080), (0.0185, 0.017, 0.025), m=BELLY, weights=trunk, segs=24, rings=16)
ellipsoid((0, -0.002, 0.103), (0.0195, 0.0175, 0.017), m=FUR, weights=trunk, segs=24, rings=14)
ellipsoid((0, -0.004, 0.117), (0.0135, 0.0135, 0.010), m=FUR, weights=chain_w(["chest", "neck", "head"], None))
# head + muzzle
ellipsoid((0, -0.012, 0.142), (0.0205, 0.024, 0.0195), m=FUR, weights="head", segs=28, rings=18)
ellipsoid((0, -0.034, 0.136), (0.0125, 0.020, 0.011), Matrix.Rotation(math.radians(-8), 3, "X"), FUR, "head")
ellipsoid((0, -0.059, 0.135), (0.0052, 0.0048, 0.0046), m=SKIN, weights="nose", segs=14, rings=10)
ellipsoid((0, -0.035, 0.1245), (0.0085, 0.013, 0.0045), Matrix.Rotation(math.radians(-12), 3, "X"), BELLY, "jaw")
for s, x in (("L", 1), ("R", -1)):
    e = rest.head(f"eye.{s}")
    ellipsoid(e, (0.0078,) * 3, m=EYE, weights=f"eye.{s}", segs=18, rings=12)
    ellipsoid(e + Vector((0.0015 * x, -0.0058, 0.0004)), (0.0042, 0.0028, 0.0042), m=PUPIL, weights=f"eye.{s}", segs=12, rings=8)
    # upper lid: a fur cap that rotates down over the eye
    lid = ellipsoid(e + Vector((0, 0.0005, 0.0012)), (0.0086, 0.0086, 0.0086), m=FUR, weights=f"lid_upper.{s}", segs=16, rings=10)
    for v in lid:  # keep only the top cap so the eye is visible at rest
        rel = v.co - e
        if rel.z < 0.0045:
            v.co.z = e.z + 0.0045 + (rel.z - 0.0045) * 0.05
    # brow tuft
    ellipsoid(rest.head(f"brow.{s}") + Vector((0, 0.002, 0.001)), (0.0065, 0.004, 0.0022), m=FUR, weights=f"brow.{s}")
    # ears: thin dishes on two bones
    for b, r in ((f"ear_01.{s}", 0.0105), (f"ear_02.{s}", 0.0125)):
        h, t = rest.head(b), rest.tail(b)
        c = (h + t) / 2 + Vector((0, -0.001, 0))
        R = L.frame_from(t - h, Vector((0, -1, 0)))
        ellipsoid(c, (r, (t - h).length * 0.8, 0.0022), R, SKIN, chain_w([f"ear_01.{s}", f"ear_02.{s}"], None))
    # whisker pad + whiskers as thin spikes
    ellipsoid(rest.head(f"whiskers.{s}") + Vector((-0.003 * x, 0.004, 0)), (0.006, 0.007, 0.005), m=FUR, weights="head")
    for k in range(3):
        a = rest.head(f"whiskers.{s}") + Vector((0.002 * x, 0.002, 0.001 * (k - 1)))
        b = a + Vector((0.034 * x, 0.008 + 0.006 * k, 0.005 * (k - 1)))
        along(a, b, 0.0004, PUPIL, f"whiskers.{s}", ext=0.1)
    # arms
    along(rest.head(f"shoulder.{s}"), rest.tail(f"shoulder.{s}"), 0.0075, FUR, f"shoulder.{s}")
    along(rest.head(f"upper_arm.{s}"), rest.tail(f"upper_arm.{s}"), 0.0062, FUR, f"upper_arm.{s}", ext=0.6)
    along(rest.head(f"forearm.{s}"), rest.tail(f"forearm.{s}"), 0.0048, FUR, f"forearm.{s}", ext=0.6)
    ellipsoid(rest.head(f"hand.{s}") + Vector((0.005 * x, 0, -0.0005)), (0.0062, 0.0052, 0.0028), m=SKIN, weights=f"hand.{s}")
    for i in range(1, 5):
        for seg, r in (("01", 0.0016), ("02", 0.0013)):
            b = f"finger_{i}_{seg}.{s}"
            along(rest.head(b), rest.tail(b), r, SKIN, b, ext=0.8)
    # legs
    along(rest.head(f"thigh.{s}"), rest.tail(f"thigh.{s}"), 0.0105, FUR, f"thigh.{s}", ext=0.5)
    along(rest.head(f"shin.{s}"), rest.tail(f"shin.{s}"), 0.006, FUR, f"shin.{s}", ext=0.5)
    fh, ft = rest.head(f"foot.{s}"), rest.tail(f"foot.{s}")
    heel = Vector((fh.x, fh.y + 0.009, 0.0025))
    along(heel, ft, 0.0035, SKIN, f"foot.{s}", ext=0.5, rr=0.0028)
    for k in (-1, 0, 1):
        a = rest.head(f"toe.{s}") + Vector((0.0028 * k, 0, 0))
        b = rest.tail(f"toe.{s}") + Vector((0.0045 * k, 0, 0))
        along(a, b, 0.0016, SKIN, f"toe.{s}", ext=0.6)

# tail: one tapered tube blended along the chain
tails = L.TAIL
pts = [rest.head(t) for t in tails] + [rest.tail(tails[-1])]
tw = chain_w(tails, None)
rings, segs = 70, 10
ring_verts = []
total = sum((pts[i + 1] - pts[i]).length for i in range(len(pts) - 1))
for i in range(rings + 1):
    u = i / rings
    # point along polyline
    dist = u * total
    acc = 0
    for j in range(len(pts) - 1):
        sl = (pts[j + 1] - pts[j]).length
        if acc + sl >= dist or j == len(pts) - 2:
            f = (dist - acc) / sl
            c = pts[j].lerp(pts[j + 1], min(f, 1))
            d = (pts[j + 1] - pts[j]).normalized()
            break
        acc += sl
    r = 0.0042 * (1 - u) ** 0.9 + 0.0005
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d).normalized()
    ring = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        v = bm.verts.new(c + (side * math.cos(a) + up * math.sin(a)) * r)
        for b, w in tw(c).items():
            if w > 1e-4:
                v[deform][gidx[b]] = w
        ring.append(v)
    ring_verts.append(ring)
for i in range(rings):
    for k in range(segs):
        f = bm.faces.new((ring_verts[i][k], ring_verts[i][(k + 1) % segs], ring_verts[i + 1][(k + 1) % segs], ring_verts[i + 1][k]))
        f.material_index = mat_index[SKIN.name]
        f.smooth = True

me = bpy.data.meshes.new("rat_proxy_body")
bm.to_mesh(me)
bm.free()
for m in mats:
    me.materials.append(m)
body = bpy.data.objects.new("rat_proxy_body", me)
bpy.context.scene.collection.objects.link(body)
for n in groups:
    body.vertex_groups.new(name=n)
body.parent = arm
mod = body.modifiers.new("Armature", "ARMATURE")
mod.object = arm
# shape keys from the contract (proxy versions are no-ops except blink handled by lid bones)
body.shape_key_add(name="Basis")
for k in ("blink_L", "blink_R", "smile", "mouth_open", "brow_up", "brow_down", "brow_angry", "sniff", "cheek_puff"):
    body.shape_key_add(name=k)

L.ensure_dir(BLEND)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(BLEND))
L.ensure_dir(OUT)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(
    filepath=os.path.abspath(OUT),
    export_format="GLB",
    use_selection=False,
    export_animations=False,
    export_skins=True,
    export_morph=True,
    export_apply=False,
    export_yup=True,
)
print("PROXY_OK", OUT, len(me.vertices), "verts")
