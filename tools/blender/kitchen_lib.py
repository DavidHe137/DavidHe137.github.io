"""Geometry / material helpers for the kitchen build (environment track).

Everything is built directly in world space (object transforms stay identity) so that groups can be
joined into lightmap atlases without baking transforms. Units are metres, +Y up (glTF space).
Blender is Z-up, so we convert at the boundary: helpers take glTF-space (x, y, z) and store Blender
(x, -z, y). The glTF exporter converts back (+Y up).
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEX = os.path.join(ROOT, "assets", "build", "textures", "kitchen")


def B(x, y, z):
    """glTF (x, y-up, z-toward-camera) -> Blender (x, y-forward, z-up)."""
    return Vector((x, -z, y))


# ------------------------------------------------------------------------------------------ scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    return s


def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c


PARTS = []  # (obj, group) registry


def link(obj, group):
    collection("build").objects.link(obj)
    obj["lm_group"] = group
    PARTS.append(obj)
    return obj


def obj_from_bm(name, bm, mats, group, smooth_angle=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(mat(m))
    if smooth_angle is not None:
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    o = bpy.data.objects.new(name, me)
    return link(o, group)


def apply_mods(o):
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
        for m in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=m.name)


# ------------------------------------------------------------------------------------------ primitives
def box_bm(x0, x1, y0, y1, z0, z1):
    """Axis-aligned box from glTF-space extents."""
    bm = bmesh.new()
    xs, ys, zs = (x0, x1), (y0, y1), (z0, z1)
    v = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                v[i, j, k] = bm.verts.new(B(xs[i], ys[j], zs[k]))
    faces = [
        [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)],
        [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)],
        [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)],
        [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)],
        [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)],
        [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)],
    ]
    for f in faces:
        bm.faces.new([v[c] for c in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bevel_obj(o, width, segs=3, angle=40, harden=True, weight=False, profile=0.5):
    m = o.modifiers.new("bevel", "BEVEL")
    m.width = width
    m.segments = segs
    m.profile = profile
    m.limit_method = "WEIGHT" if weight else "ANGLE"
    m.angle_limit = math.radians(angle)
    m.harden_normals = harden
    m.miter_outer = "MITER_ARC"
    m.use_clamp_overlap = True
    return m


def box(name, x0, x1, y0, y1, z0, z1, material, group, bevel=0.002, segs=2, uv=None, harden=True, cull=""):
    """Bevelled box. cull: never-visible sides to delete (e.g. "-y,-z" = bottom and back), saving lightmap space."""
    x0, x1, y0, y1, z0, z1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)
    bm = box_bm(x0, x1, y0, y1, z0, z1)
    o = obj_from_bm(name, bm, [material], group)
    for p in o.data.polygons:
        p.use_smooth = bool(bevel)
    if bevel:
        bevel_obj(o, bevel, segs, harden=harden)
        apply_mods(o)
    if cull:
        cull_faces(o, cull, (x0, x1, y0, y1, z0, z1))
    world_uv(o, **(uv or {}))
    return o


def cull_faces(o, dirs, bounds, tol=1e-4):
    """Delete faces lying on the given extreme planes of the box (glTF axes: +x -x +y -y +z -z)."""
    x0, x1, y0, y1, z0, z1 = bounds
    planes = {"+x": (0, x1), "-x": (0, x0), "+y": (1, y1), "-y": (1, y0), "+z": (2, z1), "-z": (2, z0)}
    want = [planes[d.strip()] for d in dirs.split(",") if d.strip()]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    dead = []
    for f in bm.faces:
        g = [(v.co.x, v.co.z, -v.co.y) for v in f.verts]
        for ax, val in want:
            if all(abs(p[ax] - val) < tol for p in g):
                dead.append(f)
                break
    bmesh.ops.delete(bm, geom=dead, context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def lathe(name, profile, material, group, segs=48, cx=0.0, cy=0.0, cz=0.0, smooth=50, cap=True, uv_scale=0.2, mats=None):
    """Revolve [(r, y), ...] (glTF space, about a vertical axis through cx, cz)."""
    bm = bmesh.new()
    rings = []
    for r, y in profile:
        if r < 1e-6:
            rings.append([bm.verts.new(B(cx, cy + y, cz))])
        else:
            rings.append([bm.verts.new(B(cx + r * math.cos(a), cy + y, cz + r * math.sin(a)))
                          for a in (2 * math.pi * i / segs for i in range(segs))])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for i in range(segs):
                bm.faces.new([a[0], b[(i + 1) % segs], b[i]])
        elif len(b) == 1:
            for i in range(segs):
                bm.faces.new([a[i], a[(i + 1) % segs], b[0]])
        else:
            for i in range(segs):
                bm.faces.new([a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, mats or [material], group, smooth_angle=smooth)
    cyl_uv(o, cx, cz, uv_scale)
    return o


def tube(name, pts, radius, material, group, segs=24, caps=True, smooth=60):
    """Sweep a circle along a polyline (glTF-space points) with parallel-transport frames."""
    P = [Vector(B(*p)) for p in pts]
    bm = bmesh.new()
    rings = []
    T = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = T[0].cross(up).normalized()
    for i, p in enumerate(P):
        if i:
            axis = T[i - 1].cross(T[i])
            if axis.length > 1e-8:
                ang = T[i - 1].angle(T[i])
                N = (Matrix.Rotation(ang, 3, axis.normalized()) @ N).normalized()
        Bn = T[i].cross(N)
        r = radius(i / (len(P) - 1)) if callable(radius) else radius
        rings.append([bm.verts.new(p + (N * math.cos(a) + Bn * math.sin(a)) * r) for a in (2 * math.pi * k / segs for k in range(segs))])
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new([a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k]])
    if caps:
        for ring, rev in ((rings[0], True), (rings[-1], False)):
            c = bm.verts.new(sum((v.co for v in ring), Vector()) / segs)
            for k in range(segs):
                f = [ring[k], ring[(k + 1) % segs], c]
                bm.faces.new(f[::-1] if rev else f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, [material], group, smooth_angle=smooth)
    world_uv(o)
    return o


def arc_pts(c, r, a0, a1, n, plane="yz"):
    """Points on an arc in glTF space; plane 'yz' sweeps in (z, y) about x=c[0]."""
    out = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        if plane == "yz":
            out.append((c[0], c[1] + r * math.sin(a), c[2] + r * math.cos(a)))
        else:
            out.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2]))
    return out


# ------------------------------------------------------------------------------------------ UVs
def world_uv(o, size=1.0, grain="x", offset=None, layer="UVMap", rot=0.0):
    """Box-project UV0 in world metres / size. `grain` = glTF axis the texture's U (grain) follows.
    Faces perpendicular to the grain axis (end grain) project with the other two axes."""
    me = o.data
    uvl = me.uv_layers.get(layer) or me.uv_layers.new(name=layer)
    rnd = random.Random(hash(o.name) & 0xFFFF)
    ou, ov = offset if offset is not None else (rnd.random(), rnd.random())
    gi = {"x": 0, "y": 1, "z": 2}[grain]
    for p in me.polygons:
        n = p.normal
        ng = (abs(n.x), abs(n.z), abs(n.y))  # glTF axes x, y, z magnitudes
        dom = max(range(3), key=lambda i: ng[i])
        axes = [a for a in range(3) if a != dom]
        if gi in axes:
            ua = gi
            va = axes[0] if axes[1] == gi else axes[1]
        else:
            ua, va = axes  # end grain
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            g = (co.x, co.z, -co.y)
            u, v = g[ua] / size, g[va] / size
            if rot:
                u, v = u * math.cos(rot) - v * math.sin(rot), u * math.sin(rot) + v * math.cos(rot)
            uvl.data[li].uv = (u + ou, v + ov)


def cyl_uv(o, cx, cz, scale=0.2):
    me = o.data
    uvl = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            a = math.atan2(-co.y + cz, co.x - cx)
            uvl.data[li].uv = (a / (2 * math.pi) * 0.5 / scale, co.z / scale)


# ------------------------------------------------------------------------------------------ materials
_IMG = {}


def img(name, colorspace="Non-Color"):
    key = (name, colorspace)
    if key not in _IMG:
        i = bpy.data.images.load(os.path.join(TEX, name), check_existing=True)
        i.colorspace_settings.name = colorspace
        _IMG[key] = i
    return _IMG[key]


def gltf_output_group():
    g = bpy.data.node_groups.get("glTF Settings")
    if g:
        return g
    g = bpy.data.node_groups.new("glTF Settings", "ShaderNodeTree")
    g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("Thickness", in_out="INPUT", socket_type="NodeSocketFloat")
    return g


MATS = {}


def define(name, col=None, orm=None, nrm=None, base=(0.8, 0.8, 0.8, 1), rough=0.5, metal=0.0, nrm_strength=1.0,
           emit=None, emit_strength=0.0, transmission=0.0, ior=1.5, alpha=1.0, coat=0.0, coat_rough=0.05, ao=True,
           sheen=0.0, tint=None, spec=0.5, aniso=0.0, vcol=False):
    MATS[name] = dict(aniso=aniso, vcol=vcol, col=col, orm=orm, nrm=nrm, base=base, rough=rough, metal=metal, nrm_strength=nrm_strength, emit=emit,
                      emit_strength=emit_strength, transmission=transmission, ior=ior, alpha=alpha, coat=coat,
                      coat_rough=coat_rough, ao=ao, sheen=sheen, tint=tint, spec=spec)


def mat(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    d = MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = not name.startswith(("GLASS", "EMIT"))
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.location = (300, 0)
    nt.links.new(bs.outputs[0], out.inputs[0])
    bs.inputs["Base Color"].default_value = d["base"]
    bs.inputs["Roughness"].default_value = d["rough"]
    bs.inputs["Metallic"].default_value = d["metal"]
    bs.inputs["IOR"].default_value = d["ior"]
    if d["col"]:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img(d["col"], "sRGB")
        t.location = (-500, 300)
        if d["vcol"]:
            # large-scale grime/soot baked into vertex colours (glTF COLOR_0 multiplies base colour in three)
            ca = nt.nodes.new("ShaderNodeVertexColor")
            ca.layer_name = "Col"
            ca.location = (-500, 500)
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1.0
            nt.links.new(t.outputs[0], mix.inputs[6])
            nt.links.new(ca.outputs[0], mix.inputs[7])
            nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
        elif d["tint"]:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1.0
            nt.links.new(t.outputs[0], mix.inputs[6])
            mix.inputs[7].default_value = d["tint"]
            nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
        else:
            nt.links.new(t.outputs[0], bs.inputs["Base Color"])
    if d["orm"]:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img(d["orm"])
        t.location = (-500, 0)
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        sep.location = (-200, 0)
        nt.links.new(t.outputs[0], sep.inputs[0])
        nt.links.new(sep.outputs[1], bs.inputs["Roughness"])
        nt.links.new(sep.outputs[2], bs.inputs["Metallic"])
        if d["ao"]:
            g = nt.nodes.new("ShaderNodeGroup")
            g.node_tree = gltf_output_group()
            g.location = (300, -400)
            nt.links.new(sep.outputs[0], g.inputs["Occlusion"])
    if d["nrm"]:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img(d["nrm"])
        t.location = (-500, -300)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.location = (-200, -300)
        nm.inputs["Strength"].default_value = d["nrm_strength"]
        nt.links.new(t.outputs[0], nm.inputs["Color"])
        nt.links.new(nm.outputs[0], bs.inputs["Normal"])
    if d["emit"]:
        bs.inputs["Emission Color"].default_value = d["emit"]
        bs.inputs["Emission Strength"].default_value = d["emit_strength"]
    if d["transmission"]:
        bs.inputs["Transmission Weight"].default_value = d["transmission"]
    if d["coat"]:
        bs.inputs["Coat Weight"].default_value = d["coat"]
        bs.inputs["Coat Roughness"].default_value = d["coat_rough"]
    if d["aniso"]:
        bs.inputs["Anisotropic"].default_value = d["aniso"]
    if d["sheen"]:
        bs.inputs["Sheen Weight"].default_value = d["sheen"]
    if d["alpha"] < 1:
        bs.inputs["Alpha"].default_value = d["alpha"]
    bs.inputs["Specular IOR Level"].default_value = d["spec"]
    return m


# ------------------------------------------------------------------------------------------ sockets
def socket(name, pos, rot_y=0.0, tilt=0.0, **extras):
    """Empty facing +Z (glTF) by default; rot_y rotates about +Y, tilt leans back (radians)."""
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "ARROWS"
    e.empty_display_size = 0.08
    e.location = B(*pos)
    # Blender empty's +Y (glTF -Z)... use matrix: glTF +Z -> Blender -Y
    e.rotation_mode = "XYZ"
    e.rotation_euler = (-tilt, 0, rot_y)
    for k, v in extras.items():
        e[k] = v
    collection("sockets").objects.link(e)
    return e


def grid_plane(name, x0, x1, y0, y1, z, material, group, step=0.05, uv=None):
    """Room-facing (+Z) plane subdivided into a grid, so vertex-colour grime can vary across it."""
    nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step))
    bm = bmesh.new()
    vs = [[bm.verts.new(B(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, z)) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            bm.faces.new([vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]])
    # open plane: recalc_face_normals can't know "outside"; force glTF +Z (Blender -Y) facing
    bm.normal_update()
    flip = [f for f in bm.faces if f.normal.y > 0]
    if flip:
        bmesh.ops.reverse_faces(bm, faces=flip)
    o = obj_from_bm(name, bm, [material], group)
    world_uv(o, **(uv or {}))
    return o
