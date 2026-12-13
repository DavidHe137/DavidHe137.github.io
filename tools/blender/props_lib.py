"""Shared Blender helpers for the props track (geometry, materials, export).

Conventions
- Modelling happens in Blender's Z-up space. W(x, y, z) converts SPEC world coords
  (glTF, Y-up, camera looks -Z) into Blender coords: (x, -z, y).
- Textures come from props_tex (numpy, row 0 = v 0) and are packed into the blend,
  then embedded by the glTF exporter; tools/blender/props_pack.mjs re-encodes to WebP.
"""
import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Vector, Matrix, Euler

TEX_SCALE = 1.0  # global multiplier on texture resolutions (--fast sets 0.25)
SEG_K = 0.38     # global multiplier on lathe segment counts (budget: SPEC asks ~400k tris for props.glb)
PROF_MIN = 0.004 # lathe profiles drop points closer than this unless the profile turns > PROF_TURN degrees
PROF_TURN = 14.0


def decimate_profile(prof):
    if len(prof) < 4:
        return prof
    out = [prof[0]]
    for i in range(1, len(prof) - 1):
        a, b, c = out[-1], prof[i], prof[i + 1]
        d = math.dist(a, b)
        v1 = (b[0] - a[0], b[1] - a[1])
        v2 = (c[0] - b[0], c[1] - b[1])
        n1, n2 = math.hypot(*v1), math.hypot(*v2)
        turn = 0.0
        if n1 > 1e-9 and n2 > 1e-9:
            turn = math.degrees(math.acos(max(-1, min(1, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))))
        if d >= PROF_MIN or turn > PROF_TURN:
            out.append(b)
    out.append(prof[-1])
    return out


def W(x, y, z):
    return Vector((x, -z, y))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)


def link(obj, parent=None):
    bpy.context.scene.collection.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def empty(name, loc=(0, 0, 0), parent=None, size=0.02, kind="PLAIN_AXES"):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = kind
    e.empty_display_size = size
    e.location = loc
    return link(e, parent)


def mesh_obj(name, verts, faces, uvs=None, parent=None, smooth=True, colors=None):
    """uvs: per-loop list aligned with faces (list of lists of (u,v)) or per-vertex array."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate(clean_customdata=False)
    if uvs is not None:
        uvl = me.uv_layers.new(name="UVMap")
        uvs = np.asarray(uvs, np.float32)
        if uvs.shape[0] == len(verts):
            vidx = np.zeros(len(me.loops), np.int64)
            me.loops.foreach_get("vertex_index", vidx)
            uvl.data.foreach_set("uv", uvs[vidx].ravel())
        else:
            uvl.data.foreach_set("uv", uvs.ravel())
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    return link(ob, parent)


# ---------------------------------------------------------------- 2D profiles

def fillet(pts, radii, n=6):
    """Round the corners of an open polyline. radii: float or per-point list (ends ignored)."""
    pts = [Vector((p[0], p[1])) for p in pts]
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * len(pts)
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        r = radii[i]
        P, A, B = pts[i], pts[i - 1], pts[i + 1]
        da, db = (A - P), (B - P)
        la, lb = da.length, db.length
        if r <= 0 or la < 1e-9 or lb < 1e-9:
            out.append(P)
            continue
        da.normalize()
        db.normalize()
        ang = math.acos(max(-1, min(1, da.dot(db))))
        if ang > math.pi - 1e-3:
            out.append(P)
            continue
        t = min(r / math.tan(ang / 2), la * 0.49, lb * 0.49)
        p0 = P + da * t
        p2 = P + db * t
        for k in range(n + 1):
            s = k / n
            q = (1 - s) ** 2 * p0 + 2 * (1 - s) * s * P + s * s * p2
            out.append(q)
    out.append(pts[-1])
    return [(p.x, p.y) for p in out]


def resample(pts, step):
    """Resample a polyline to roughly uniform spacing (keeps ends)."""
    pts = [Vector(p) for p in pts]
    out = [pts[0]]
    acc = 0
    for a, b in zip(pts, pts[1:]):
        seg = (b - a).length
        if seg < 1e-12:
            continue
        n = max(1, int(round(seg / step)))
        for k in range(1, n + 1):
            out.append(a.lerp(b, k / n))
    return [tuple(p) for p in out]


def polyline_len(pts):
    return sum((Vector(b) - Vector(a)).length for a, b in zip(pts, pts[1:]))


# ---------------------------------------------------------------- builders

def lathe(name, prof, seg=96, parent=None, radial_fn=None, smooth=True):
    """Revolve profile [(r, z), ...] about Z. UV u = angle/2pi, v = arc length / total.
    radial_fn(theta, t, r, z) -> (dr, dz) optional deformation (t = profile param 0..1).
    Returns (obj, meta) with meta = dict(L=length, C=max circumference)."""
    prof = [(max(r, 1e-5), z) for r, z in decimate_profile(prof)]
    seg = max(12, int(round(seg * SEG_K / 4)) * 4)
    n = len(prof)
    lens = [0.0]
    for a, b in zip(prof, prof[1:]):
        lens.append(lens[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    L = lens[-1]
    verts, uvs = [], []
    for j in range(seg + 1):
        th = 2 * math.pi * j / seg
        c, s = math.cos(th), math.sin(th)
        for i, (r, z) in enumerate(prof):
            t = lens[i] / L
            dr = dz = 0.0
            if radial_fn:
                dr, dz = radial_fn(th, t, r, z)
            rr = r + dr
            verts.append((rr * c, rr * s, z + dz))
            uvs.append((j / seg, t))
    faces = []
    for j in range(seg):
        for i in range(n - 1):
            a = j * n + i
            b = (j + 1) * n + i
            faces.append((a, b, b + 1, a + 1))
    ob = mesh_obj(name, verts, faces, uvs, parent, smooth)
    weld_seam(ob)
    meta = dict(L=L, C=2 * math.pi * max(p[0] for p in prof), lens=lens)
    return ob, meta


def weld_seam(ob, dist=1e-6):
    """Merge coincident verts (seam column) while keeping UV seams (UVs are per loop)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.shade_smooth()


def box(name, sx, sy, sz, bevel=0.002, segs=3, parent=None, uv_scale=1.0, loc=(0, 0, 0)):
    """Bevelled box centred at loc. Box-projected metric UVs (1 uv unit = uv_scale metres)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    link(ob, parent)
    ob.location = loc
    box_uv(ob, uv_scale)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(50))
    return ob


def box_uv(ob, scale=1.0, long_axis=None):
    """Planar box projection in metric units. Each face picks its dominant axis.
    The +X/-X faces use (y,z), +Y/-Y use (x,z), +Z/-Z use (x,y)."""
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uvl = me.uv_layers[0]
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda k: abs(n[k]))
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            axes = [k for k in range(3) if k != ax]
            if long_axis is not None and long_axis in axes:
                axes = [long_axis] + [k for k in axes if k != long_axis]
            elif long_axis is not None:
                axes = axes  # face perpendicular to the long axis (end grain)
            uvl.data[li].uv = (co[axes[0]] / scale, co[axes[1]] / scale)


def frames_along(path):
    """Parallel-transport frames for a 3D polyline. Returns list of (T, N, B)."""
    P = [Vector(p) for p in path]
    T = []
    for i in range(len(P)):
        a = P[max(0, i - 1)]
        b = P[min(len(P) - 1, i + 1)]
        T.append((b - a).normalized())
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = [T[0].cross(up).normalized()]
    for i in range(1, len(P)):
        n = N[-1] - T[i] * N[-1].dot(T[i])
        if n.length < 1e-8:
            n = N[-1]
        N.append(n.normalized())
    B = [t.cross(n) for t, n in zip(T, N)]
    return list(zip(T, N, B))


def sweep(name, path, radius, seg=16, parent=None, cap=True, shape=None):
    """Tube along path. radius: float or fn(t)->r or fn(t)->(rx, ry). shape(theta,t)->scale optional.
    UV u = around, v = along (arc length metric /1m)."""
    fr = frames_along(path)
    P = [Vector(p) for p in path]
    n = len(P)
    acc = [0.0]
    for a, b in zip(P, P[1:]):
        acc.append(acc[-1] + (b - a).length)
    L = acc[-1] or 1
    verts, uvs, faces = [], [], []
    for i, (p, (t, nn, bb)) in enumerate(zip(P, fr)):
        tt = acc[i] / L
        r = radius(tt) if callable(radius) else radius
        rx, ry = (r if isinstance(r, tuple) else (r, r))
        for j in range(seg + 1):
            th = 2 * math.pi * j / seg
            k = shape(th, tt) if shape else 1.0
            off = nn * (math.cos(th) * rx * k) + bb * (math.sin(th) * ry * k)
            verts.append(p + off)
            uvs.append((j / seg, acc[i]))
    for i in range(n - 1):
        for j in range(seg):
            a = i * (seg + 1) + j
            b = a + seg + 1
            faces.append((a, a + 1, b + 1, b))
    if cap:
        for end, sign in ((0, -1), (n - 1, 1)):
            c = len(verts)
            verts.append(P[end])
            uvs.append((0.5, acc[end]))
            base = end * (seg + 1)
            for j in range(seg):
                f = (c, base + j, base + j + 1) if sign > 0 else (c, base + j + 1, base + j)
                faces.append(f)
    ob = mesh_obj(name, verts, faces, uvs, parent)
    weld_seam(ob)
    return ob, dict(L=L)


def apply_mods(ob):
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.object.modifier_apply(modifier=m.name)


def subsurf(ob, levels=1):
    m = ob.modifiers.new("sub", "SUBSURF")
    m.levels = levels
    m.render_levels = levels
    m.uv_smooth = "PRESERVE_BOUNDARIES"
    apply_mods(ob)


def bevel_mod(ob, width, segs=3, angle=40):
    m = ob.modifiers.new("bev", "BEVEL")
    m.width = width
    m.segments = segs
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(angle)
    m.harden_normals = False
    apply_mods(ob)


def solidify(ob, thick, offset=-1):
    m = ob.modifiers.new("sol", "SOLIDIFY")
    m.thickness = thick
    m.offset = offset
    m.use_even_offset = True
    m.use_quality_normals = True
    apply_mods(ob)


def transform(ob, loc=None, rot=None, scale=None):
    if scale is not None:
        ob.scale = scale if hasattr(scale, "__len__") else (scale,) * 3
    if rot is not None:
        ob.rotation_euler = Euler(rot)
    if loc is not None:
        ob.location = loc
    return ob


def bake_transform(ob):
    """Apply object transform into mesh data (keeps parent)."""
    mw = ob.matrix_basis.copy()
    ob.data.transform(mw)
    ob.matrix_basis = Matrix.Identity(4)


def join(objs, name):
    """Join meshes (must share no parent issues). Returns the joined object."""
    objs = [o for o in objs if o.type == "MESH"]
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, object=objs[0]):
        bpy.ops.object.join()
    objs[0].name = name
    objs[0].data.name = name
    return objs[0]


def vcol(ob, fn, name="Col"):
    """Per-vertex colour from fn(co, normal)->(r,g,b) linear. Stored as point FLOAT_COLOR."""
    me = ob.data
    attr = me.color_attributes.new(name, "FLOAT_COLOR", "POINT")
    cols = []
    for v in me.vertices:
        c = fn(v.co, v.normal)
        cols.extend((c[0], c[1], c[2], 1.0))
    attr.data.foreach_set("color", cols)
    me.color_attributes.active_color = attr
    return attr


# ---------------------------------------------------------------- images & materials

def img(name, arr, non_color=False, alpha=None):
    """Create a packed Blender image from a (H,W,3|1) float array (linear for colour)."""
    arr = np.asarray(arr, np.float32)
    if arr.ndim == 2:
        arr = np.repeat(arr[..., None], 3, -1)
    H, Wd, C = arr.shape
    if alpha is not None:
        a = np.asarray(alpha, np.float32)[..., None]
        arr = np.concatenate([arr[..., :3], a], -1)
    elif C == 3:
        arr = np.concatenate([arr, np.ones((H, Wd, 1), np.float32)], -1)
    im = bpy.data.images.new(name, Wd, H, alpha=True, float_buffer=False)
    if non_color:
        im.colorspace_settings.name = "Non-Color"
        data = np.clip(arr, 0, 1)
    else:
        # Blender stores byte images in sRGB; convert linear -> sRGB for colour data
        rgb = np.clip(arr[..., :3], 0, 1)
        rgb = np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - 0.055)
        data = np.concatenate([rgb, np.clip(arr[..., 3:], 0, 1)], -1)
    im.pixels.foreach_set(data.astype(np.float32).ravel())
    im.file_format = "PNG"
    im.pack()
    return im


def res(n):
    return max(16, int(n * TEX_SCALE))


def pbr(name, base=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, normal=None, ao=None, alpha=None,
        normal_strength=1.0, emissive=None, emissive_strength=1.0, coat=0.0, coat_rough=0.1,
        sheen=0.0, sheen_tint=(1, 1, 1), sheen_rough=0.5, transmission=0.0, ior=1.5, spec=0.5,
        vertex_color=False, blend=None, double_sided=False, extras=None, uv_map=None, alpha_clip=None):
    """Build a glTF-exportable Principled material. Array args become packed images.
    rough/metal/ao arrays are packed into one ORM image (R=ao, G=rough, B=metal)."""
    def _c(x):
        return tuple(float(t) for t in x) if isinstance(x, np.ndarray) and x.ndim <= 1 else x
    base, rough, metal, ao, emissive = _c(base), _c(rough), _c(metal), _c(ao), _c(emissive)
    if isinstance(rough, tuple):
        rough = rough[0]
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs[0], out.inputs[0])
    L = nt.links.new

    def tex(im, non_color):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = im
        t.interpolation = "Linear"
        if non_color:
            im.colorspace_settings.name = "Non-Color"
        return t

    vc = None
    if vertex_color:
        vc = nt.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Col"

    if isinstance(base, np.ndarray):
        t = tex(img(name + "_base", base[..., :3], alpha=(alpha if isinstance(alpha, np.ndarray) else None)), False)
        if vc:
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            mx.blend_type = "MULTIPLY"
            mx.inputs[0].default_value = 1.0
            L(t.outputs[0], mx.inputs[6])
            L(vc.outputs[0], mx.inputs[7])
            L(mx.outputs[2], bs.inputs["Base Color"])
        else:
            L(t.outputs[0], bs.inputs["Base Color"])
        if isinstance(alpha, np.ndarray):
            L(t.outputs[1], bs.inputs["Alpha"])
    else:
        c = tuple(base) + (1.0,) if len(base) == 3 else tuple(base)
        bs.inputs["Base Color"].default_value = c
        if vc:
            L(vc.outputs[0], bs.inputs["Base Color"])
        if alpha is not None and not isinstance(alpha, np.ndarray):
            bs.inputs["Alpha"].default_value = alpha

    if any(isinstance(x, np.ndarray) for x in (rough, metal, ao)):
        ref = next(x for x in (rough, metal, ao) if isinstance(x, np.ndarray))
        H, Wd = ref.shape[:2]

        def chan(x, d):
            if isinstance(x, np.ndarray):
                if x.shape[:2] != (H, Wd):
                    raise ValueError(f"{name}: ORM channel size mismatch")
                return x
            return np.full((H, Wd), d if x is None else x, np.float32)

        orm = np.stack([chan(ao, 1.0), chan(rough, 0.5), chan(metal, 0.0)], -1)
        t = tex(img(name + "_orm", orm, non_color=True), True)
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        L(t.outputs[0], sep.inputs[0])
        L(sep.outputs[1], bs.inputs["Roughness"])
        L(sep.outputs[2], bs.inputs["Metallic"])
        if isinstance(ao, np.ndarray):
            g = gltf_output_group()
            gn = nt.nodes.new("ShaderNodeGroup")
            gn.node_tree = g
            L(sep.outputs[0], gn.inputs["Occlusion"])
    else:
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal

    if normal is not None:
        t = tex(img(name + "_nrm", normal, non_color=True), True)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_strength
        L(t.outputs[0], nm.inputs["Color"])
        L(nm.outputs[0], bs.inputs["Normal"])

    if emissive is not None:
        if isinstance(emissive, np.ndarray):
            t = tex(img(name + "_emit", emissive), False)
            L(t.outputs[0], bs.inputs["Emission Color"])
        else:
            bs.inputs["Emission Color"].default_value = tuple(emissive) + (1,)
        bs.inputs["Emission Strength"].default_value = emissive_strength
    bs.inputs["Coat Weight"].default_value = coat
    bs.inputs["Coat Roughness"].default_value = coat_rough
    bs.inputs["Sheen Weight"].default_value = sheen
    bs.inputs["Sheen Tint"].default_value = tuple(sheen_tint) + (1,)
    bs.inputs["Sheen Roughness"].default_value = sheen_rough
    bs.inputs["Transmission Weight"].default_value = transmission
    bs.inputs["IOR"].default_value = ior
    bs.inputs["Specular IOR Level"].default_value = spec
    if alpha is not None:
        if alpha_clip is not None:
            link_ = bs.inputs["Alpha"].links
            if link_:
                src = link_[0].from_socket
                rnd = nt.nodes.new("ShaderNodeMath")
                rnd.operation = "ROUND"
                nt.links.new(src, rnd.inputs[0])
                nt.links.new(rnd.outputs[0], bs.inputs["Alpha"])
        else:
            m.surface_render_method = "BLENDED"
    m.use_backface_culling = not double_sided
    if extras:
        for k, v in extras.items():
            if isinstance(v, (list, tuple, np.ndarray)):
                v = [float(x) for x in v]
            elif isinstance(v, (np.floating, np.integer)):
                v = float(v)
            m[k] = v
    return m


def gltf_output_group():
    g = bpy.data.node_groups.get("glTF Material Output")
    if g:
        return g
    g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
    g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("Thickness", in_out="INPUT", socket_type="NodeSocketFloat")
    return g


def set_mat(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return ob


# ---------------------------------------------------------------- export

def export_glb(root, path):
    """Export root and its descendants to a GLB (Y-up)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    stack = [root]
    while stack:
        o = stack.pop()
        o.select_set(True)
        stack.extend(o.children)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_apply=True,
        export_extras=True, export_yup=True, export_image_format="AUTO", export_texcoords=True,
        export_normals=True, export_tangents=False, export_materials="EXPORT", export_vertex_color="ACTIVE",
        export_animations=False, export_lights=False, export_cameras=False)


def loft(name, rings, parent=None, closed=True, cap_start=False, cap_end=False, uv_v=None, smooth=True):
    """Skin a list of rings (each a list of 3D points, equal count). closed = rings are loops.
    UV: u = index / count around, v = cumulative distance between ring centroids (metres) unless uv_v given."""
    nR = len(rings)
    m = len(rings[0])
    cols = m + 1 if closed else m
    verts, uvs, faces = [], [], []
    cents = [sum((Vector(p) for p in r), Vector()) / m for r in rings]
    acc = [0.0]
    for a, b in zip(cents, cents[1:]):
        acc.append(acc[-1] + (b - a).length)
    for i, r in enumerate(rings):
        vv = uv_v[i] if uv_v is not None else acc[i]
        for j in range(cols):
            verts.append(Vector(r[j % m]))
            uvs.append((j / m if closed else j / (m - 1), vv))
    for i in range(nR - 1):
        for j in range(cols - 1):
            a = i * cols + j
            b = a + cols
            faces.append((a, a + 1, b + 1, b))
    for flag, i, sgn in ((cap_start, 0, -1), (cap_end, nR - 1, 1)):
        if flag:
            c = len(verts)
            verts.append(cents[i])
            uvs.append((0.5, acc[i]))
            base = i * cols
            for j in range(cols - 1):
                faces.append((c, base + j + 1, base + j) if sgn < 0 else (c, base + j, base + j + 1))
    ob = mesh_obj(name, verts, faces, uvs, parent, smooth)
    weld_seam(ob)
    return ob, dict(L=acc[-1])


def mat_by_faces(ob, mats, fn):
    """Assign materials per face: fn(poly_index, centre, normal) -> material slot index."""
    me = ob.data
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    for p in me.polygons:
        p.material_index = fn(p.index, p.center, p.normal)


def instance_copy(src, name, parent=None, loc=None, rot=None, scale=None, share=True):
    ob = src.copy()
    if not share:
        ob.data = src.data.copy()
    ob.name = name
    link(ob, parent)
    transform(ob, loc, rot, scale)
    return ob


# ---------------------------------------------------------------- contracts: colliders, mass, states, levels
def collider(root, shape, dims, offset=(0, 0, 0), mass=None):
    """Collision proxy child `col_<shape>` (SPEC NEXT_PHASE). dims in glTF metres:
    box -> (x, y, z) full size; sphere -> (r,); capsule -> (r, h) along glTF Y (h = cylinder length);
    hull -> ignored (engine builds a hull from the visual mesh). offset in glTF coords from the root origin.
    mass (kg) is written to the root's extras."""
    e = empty(f"col_{shape}", W(*offset), root, size=0.01)
    e["shape"] = shape
    e["dims"] = [float(d) for d in dims]
    if mass is not None:
        root["mass"] = float(mass)
    return e


def state_group(root, name):
    """Container for one visual state of a food item: child `state_<name>` (only one visible at a time).
    props.js: setState(node, name)."""
    return empty(f"state_{name}", (0, 0, 0), root, size=0.005)


def level_shape(ob, fn, key="level"):
    """Add a 'level' shape key (morph) to a liquid/fill mesh. The basis is the EMPTY/low state;
    fn(co) -> new co (Vector) gives the FULL state. glTF exports it as morph target 0 named `level`;
    props.js setLevel(node, 0..1) drives morphTargetInfluences."""
    if not ob.data.shape_keys:
        ob.shape_key_add(name="Basis", from_mix=False)
    sk = ob.shape_key_add(name=key, from_mix=False)
    for i, v in enumerate(ob.data.vertices):
        sk.data[i].co = fn(v.co.copy())
    return sk
