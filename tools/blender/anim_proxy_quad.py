"""Provisional §20b proxy rat: chubby, bead-eyed, rigged in a QUADRUPED rest pose.

    blender -b --factory-startup -P tools/blender/anim_proxy_quad.py -- --out assets/build/rat_proxy_quad.glb

Only for judging quadruped clips before the character track's §20b rig lands (it also
proves the quad clips are rest-agnostic: this rest is on all fours, rat.glb's is a T-pose).
Bone names follow §9. Proportions: back ~0.06 m, body length ~2x shoulder height.
"""

import sys, os, math
import bpy, bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim_lib as L

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
args = dict(zip(argv[::2], argv[1::2]))
OUT = args.get("--out", "assets/build/rat_proxy_quad.glb")
UP, FWD = (0, 0, 1), (0, -1, 0)


def skeleton():
    S = []
    add = lambda n, p, h, t, r=UP: S.append((n, p, h, t, r))
    add("root", None, (0, 0, 0), (0, 0.03, 0))
    add("hips", "root", (0, 0.034, 0.036), (0, 0.020, 0.045))
    add("spine_01", "hips", (0, 0.020, 0.045), (0, 0.003, 0.050))
    add("spine_02", "spine_01", (0, 0.003, 0.050), (0, -0.014, 0.049))
    add("chest", "spine_02", (0, -0.014, 0.049), (0, -0.029, 0.044))
    add("neck", "chest", (0, -0.029, 0.044), (0, -0.040, 0.047))
    add("head", "neck", (0, -0.040, 0.047), (0, -0.070, 0.043))
    add("jaw", "head", (0, -0.050, 0.040), (0, -0.068, 0.037))
    add("nose", "head", (0, -0.071, 0.043), (0, -0.079, 0.042))
    for s, x in (("L", 1), ("R", -1)):
        add(f"eye.{s}", "head", (0.011 * x, -0.056, 0.052), (0.013 * x, -0.060, 0.052))
        add(f"lid_upper.{s}", "head", (0.011 * x, -0.056, 0.052), (0.011 * x, -0.060, 0.055))
        add(f"lid_lower.{s}", "head", (0.011 * x, -0.056, 0.052), (0.011 * x, -0.060, 0.049))
        add(f"brow.{s}", "head", (0.010 * x, -0.055, 0.057), (0.010 * x, -0.059, 0.058))
        add(f"ear_01.{s}", "head", (0.011 * x, -0.043, 0.058), (0.018 * x, -0.041, 0.067))
        add(f"ear_02.{s}", f"ear_01.{s}", (0.018 * x, -0.041, 0.067), (0.024 * x, -0.040, 0.075))
        add(f"whiskers.{s}", "head", (0.006 * x, -0.070, 0.042), (0.018 * x, -0.070, 0.042))
        add(f"shoulder.{s}", "chest", (0.005 * x, -0.024, 0.038), (0.011 * x, -0.025, 0.033))
        add(f"upper_arm.{s}", f"shoulder.{s}", (0.011 * x, -0.025, 0.033), (0.012 * x, -0.021, 0.019), FWD)
        add(f"forearm.{s}", f"upper_arm.{s}", (0.012 * x, -0.021, 0.019), (0.012 * x, -0.027, 0.006), FWD)
        add(f"hand.{s}", f"forearm.{s}", (0.012 * x, -0.027, 0.006), (0.012 * x, -0.034, 0.002))
        for i, off in enumerate((-0.003, -0.001, 0.001, 0.003)):
            add(f"finger_{i+1}_01.{s}", f"hand.{s}", (0.012 * x + off, -0.034, 0.002), (0.012 * x + off * 1.3, -0.037, 0.0015))
            add(f"finger_{i+1}_02.{s}", f"finger_{i+1}_01.{s}", (0.012 * x + off * 1.3, -0.037, 0.0015), (0.012 * x + off * 1.5, -0.039, 0.001))
        add(f"prop.{s}", f"hand.{s}", (0.012 * x, -0.031, 0.004), (0.012 * x, -0.041, 0.004))
        add(f"thigh.{s}", "hips", (0.013 * x, 0.032, 0.033), (0.015 * x, 0.020, 0.019), FWD)
        add(f"shin.{s}", f"thigh.{s}", (0.015 * x, 0.020, 0.019), (0.015 * x, 0.034, 0.008), FWD)
        add(f"foot.{s}", f"shin.{s}", (0.015 * x, 0.034, 0.008), (0.015 * x, 0.017, 0.002))
        add(f"toe.{s}", f"foot.{s}", (0.015 * x, 0.017, 0.002), (0.015 * x, 0.010, 0.0015))
    p0, p1 = Vector((0, 0.046, 0.034)), Vector((0, 0.200, 0.004))
    prev = "hips"
    for i in range(14):
        a, b = p0.lerp(p1, i / 14), p0.lerp(p1, (i + 1) / 14)
        n = f"tail_{i+1:02d}"
        add(n, prev, tuple(a), tuple(b))
        prev = n
    return S


L.SKELETON = skeleton()
bpy.ops.wm.read_factory_settings(use_empty=True)
arm = L.build_armature("rat_proxy_quad")
rest = L.Rest(arm)


def mat(name, rgb, rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m


FUR, BELLY, SKIN, EYE = mat("FUR_proxy", (0.62, 0.60, 0.58), 0.85), mat("FUR_proxy_belly", (0.90, 0.88, 0.85), 0.9), mat("SKIN_proxy", (0.90, 0.58, 0.58), 0.5), mat("EYE_proxy", (0.02, 0.02, 0.02), 0.05)
mats = [FUR, BELLY, SKIN, EYE]
mi = {m.name: i for i, m in enumerate(mats)}
bm = bmesh.new()
deform = bm.verts.layers.deform.verify()
groups = [b.name for b in arm.data.bones if b.use_deform]
gidx = {n: i for i, n in enumerate(groups)}


def chain_w(names):
    def f(p):
        ws = {}
        for n in names:
            h, t = rest.head(n), rest.tail(n)
            d = t - h
            s = max(0.0, min(1.0, (p - h).dot(d) / max(d.length_squared, 1e-12)))
            ws[n] = 1.0 / ((p - (h + d * s)).length + 0.003) ** 4
        tot = sum(ws.values())
        return {n: w / tot for n, w in ws.items()}
    return f


def ellipsoid(c, r, rot=Matrix.Identity(3), m=FUR, w=None, segs=20, rings=14):
    vs = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)["verts"]
    M = rot @ Matrix.Diagonal(Vector(r))
    for v in vs:
        v.co = Vector(c) + M @ v.co
        for b, val in (w(v.co) if callable(w) else {w: 1.0}).items():
            if val > 1e-4:
                v[deform][gidx[b]] = val
    for f in {f for v in vs for f in v.link_faces}:
        f.material_index = mi[m.name]
        f.smooth = True


def along(a, b, r, m, w, ext=0.5, rr=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    R = L.frame_from(d, Vector((0, 0, 1)) if abs(d.normalized().z) < 0.9 else Vector((0, 1, 0)))
    ellipsoid((a + b) / 2, (r, d.length / 2 + r * ext, rr or r), R, m, w, 14, 10)


trunk = chain_w(["hips", "spine_01", "spine_02", "chest", "neck"])
ellipsoid((0, 0.020, 0.036), (0.025, 0.031, 0.025), m=FUR, w=trunk, segs=28, rings=18)        # chubby rump
ellipsoid((0, 0.012, 0.028), (0.021, 0.026, 0.017), m=BELLY, w=trunk, segs=24, rings=14)
ellipsoid((0, -0.014, 0.038), (0.020, 0.024, 0.020), m=FUR, w=trunk, segs=24, rings=16)       # chest
ellipsoid((0, -0.036, 0.044), (0.016, 0.014, 0.015), m=FUR, w=chain_w(["chest", "neck", "head"]))
ellipsoid((0, -0.050, 0.047), (0.0165, 0.019, 0.0150), m=FUR, w="head", segs=24, rings=16)    # head
ellipsoid((0, -0.064, 0.043), (0.0095, 0.012, 0.0085), Matrix.Rotation(math.radians(6), 3, "X"), FUR, "head")  # blunt muzzle
ellipsoid((0, -0.075, 0.043), (0.0032, 0.0028, 0.0028), m=SKIN, w="nose", segs=12, rings=8)
for s, x in (("L", 1), ("R", -1)):
    e = rest.head(f"eye.{s}")
    ellipsoid(e, (0.0024, 0.0028, 0.0026), m=EYE, w=f"eye.{s}", segs=12, rings=8)               # bead eyes
    for b, r in ((f"ear_01.{s}", 0.0075), (f"ear_02.{s}", 0.0095)):                            # round ears
        h, t = rest.head(b), rest.tail(b)
        ellipsoid((h + t) / 2, (r, (t - h).length * 0.8, 0.0016), L.frame_from(t - h, Vector((0, -1, 0))), SKIN, chain_w([f"ear_01.{s}", f"ear_02.{s}"]))
    for k in range(3):
        a = rest.head(f"whiskers.{s}") + Vector((0, 0.002, 0.001 * (k - 1)))
        along(a, a + Vector((0.024 * x, 0.006 + 0.004 * k, 0.003 * (k - 1))), 0.0003, EYE, f"whiskers.{s}", 0.1)
    along(rest.head(f"upper_arm.{s}"), rest.tail(f"upper_arm.{s}"), 0.0058, FUR, f"upper_arm.{s}", 0.6)
    along(rest.head(f"forearm.{s}"), rest.tail(f"forearm.{s}"), 0.0040, FUR, f"forearm.{s}", 0.6)
    ellipsoid(rest.head(f"hand.{s}") + Vector((0, -0.003, -0.002)), (0.0040, 0.0050, 0.0020), m=SKIN, w=f"hand.{s}")
    along(rest.head(f"thigh.{s}"), rest.tail(f"thigh.{s}"), 0.0105, FUR, f"thigh.{s}", 0.5)
    along(rest.head(f"shin.{s}"), rest.tail(f"shin.{s}"), 0.0050, FUR, f"shin.{s}", 0.5)
    fh, ft = rest.head(f"foot.{s}"), rest.tail(f"toe.{s}")
    along(Vector((fh.x, fh.y + 0.003, 0.002)), ft, 0.0032, SKIN, chain_w([f"foot.{s}", f"toe.{s}"]), 0.4, 0.0022)
# tail tube
tails = L.TAIL
pts = [rest.head(t) for t in tails] + [rest.tail(tails[-1])]
tw = chain_w(tails)
rings, segs, ringv = 60, 8, []
for i in range(rings + 1):
    u = i / rings
    j = min(int(u * 14), 13)
    f = u * 14 - j
    c = pts[j].lerp(pts[j + 1], f)
    d = (pts[j + 1] - pts[j]).normalized()
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d).normalized()
    r = 0.0036 * (1 - u) ** 0.9 + 0.0005
    ring = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        v = bm.verts.new(c + (side * math.cos(a) + up * math.sin(a)) * r)
        for b, w in tw(c).items():
            if w > 1e-4:
                v[deform][gidx[b]] = w
        ring.append(v)
    ringv.append(ring)
for i in range(rings):
    for k in range(segs):
        fc = bm.faces.new((ringv[i][k], ringv[i][(k + 1) % segs], ringv[i + 1][(k + 1) % segs], ringv[i + 1][k]))
        fc.material_index = mi[SKIN.name]
        fc.smooth = True
me = bpy.data.meshes.new("rat_proxy_quad_body")
bm.to_mesh(me)
bm.free()
for m in mats:
    me.materials.append(m)
body = bpy.data.objects.new("rat_proxy_quad_body", me)
bpy.context.scene.collection.objects.link(body)
for n in groups:
    body.vertex_groups.new(name=n)
body.parent = arm
body.modifiers.new("Armature", "ARMATURE").object = arm
body.shape_key_add(name="Basis")
for k in ("blink_L", "blink_R", "nose_twitch", "mouth_open"):
    body.shape_key_add(name=k)
L.ensure_dir(OUT)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(OUT), export_format="GLB", export_animations=False, export_skins=True, export_morph=True, export_yup=True)
print("PROXY_QUAD_OK", OUT, len(me.vertices))
