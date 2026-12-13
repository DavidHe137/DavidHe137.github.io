"""Geometry helpers for the record player (dance track, record unit).

Modelling happens in Blender Z-up space. W(x, y, z) maps SPEC/glTF world coords (Y-up,
+Z toward the camera) to Blender (x, -z, y). Inside the prop, "front" is Blender -Y.
"""
import math
import os
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector


def W(x, y, z):
    return Vector((x, -z, y))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link(ob, parent=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None, rot=None, size=0.01):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    e.location = loc
    if rot is not None:
        e.rotation_euler = rot
    return link(e, parent)


def mesh_obj(name, verts, faces, uvs=None, parent=None, smooth=True, uv_per_loop=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(int(i) for i in f) for f in faces])
    me.validate(clean_customdata=False)
    if uvs is not None:
        uvl = me.uv_layers.new(name="UVMap")
        uvs = np.asarray(uvs, np.float32)
        if uv_per_loop:
            uvl.data.foreach_set("uv", uvs.ravel())
        else:
            vidx = np.zeros(len(me.loops), np.int64)
            me.loops.foreach_get("vertex_index", vidx)
            uvl.data.foreach_set("uv", uvs[vidx].ravel())
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    return link(ob, parent)


def set_mat(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return ob


def orient_outward(ob, inside):
    """Flip all faces if most face normals point toward `inside` (a Vector in object space)."""
    me = ob.data
    s = 0.0
    for p in me.polygons:
        s += (p.center - inside).dot(p.normal) * p.area
    if s < 0:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
        me.update()


def flip(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()


# ------------------------------------------------------------------ 2D profiles

def fillet(pts, radii, n=6):
    """Round the corners of a 2D polyline. radii[i] applies at pts[i] (0 = sharp)."""
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        r = radii[i]
        p0, p1, p2 = np.array(pts[i - 1], float), np.array(pts[i], float), np.array(pts[i + 1], float)
        if r <= 0:
            out.append(tuple(p1))
            continue
        a = p0 - p1
        b = p2 - p1
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        a /= la
        b /= lb
        ang = math.acos(max(-1.0, min(1.0, float(a.dot(b)))))
        if ang < 1e-3 or ang > math.pi - 1e-3:
            out.append(tuple(p1))
            continue
        t = r / math.tan(ang / 2)
        t = min(t, la * 0.49, lb * 0.49)
        r = t * math.tan(ang / 2)
        s = p1 + a * t
        e = p1 + b * t
        bis = (a + b)
        bis /= np.linalg.norm(bis)
        c = p1 + bis * (r / math.sin(ang / 2))
        a0 = math.atan2(*(s - c)[::-1])
        a1 = math.atan2(*(e - c)[::-1])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(n + 1):
            th = a0 + da * k / n
            out.append((c[0] + r * math.cos(th), c[1] + r * math.sin(th)))
    out.append(tuple(pts[-1]))
    return out


def resample(pts, step):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        d = math.dist(a, b)
        k = max(1, int(math.ceil(d / step)))
        for j in range(1, k + 1):
            t = j / k
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def arclen(pts):
    s = [0.0]
    for a, b in zip(pts, pts[1:]):
        s.append(s[-1] + math.dist(a, b))
    return s


# ------------------------------------------------------------------ rounded rectangles

class RRect:
    """Rounded rectangle perimeter centred at origin, CCW from the front-centre (0, -d/2).
    Point counts are fixed by the outer size so insets/outsets stay index-aligned."""

    def __init__(self, w, d, r, corner_seg=12, step=0.006):
        self.w, self.d, self.r = w, d, r
        self.cs = corner_seg
        self.nx = max(2, int(math.ceil((w - 2 * r) / step)))
        self.ny = max(2, int(math.ceil((d - 2 * r) / step)))

    def ring(self, inset=0.0):
        w, d = self.w - 2 * inset, self.d - 2 * inset
        r = max(self.r - inset, 1e-4)
        hx, hy = w / 2 - r, d / 2 - r
        pts, nrm = [], []
        # front edge right half: from (0,-d/2) to (hx,-d/2)
        n2 = self.nx // 2
        for i in range(n2):
            pts.append((hx * i / n2, -d / 2)); nrm.append((0, -1))
        corners = [((hx, -hy), -math.pi / 2), ((hx, hy), 0.0), ((-hx, hy), math.pi / 2), ((-hx, -hy), math.pi)]
        edges = [((hx + r, -hy), (hx + r, hy), self.ny, (1, 0)), ((hx, hy + r), (-hx, hy + r), self.nx, (0, 1)),
                 ((-hx - r, hy), (-hx - r, -hy), self.ny, (-1, 0))]
        for ci, ((cx, cy), a0) in enumerate(corners):
            for k in range(self.cs):
                th = a0 + (math.pi / 2) * k / self.cs
                pts.append((cx + r * math.cos(th), cy + r * math.sin(th))); nrm.append((math.cos(th), math.sin(th)))
            if ci < 3:
                (x0, y0), (x1, y1), n, nn = edges[ci]
                for i in range(n):
                    t = i / n
                    pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)); nrm.append(nn)
        # front edge left half back to start
        for i in range(n2 + 1):
            pts.append((-hx + hx * i / n2, -d / 2)); nrm.append((0, -1))
        return np.array(pts), np.array(nrm, float)

    def corner_ranges(self):
        """index ranges (start, end) of each corner arc in ring order (FR, BR, BL, FL)."""
        n2 = self.nx // 2
        out = []
        i = n2
        for ci in range(4):
            out.append((i, i + self.cs))
            i += self.cs
            if ci < 3:
                i += [self.ny, self.nx, self.ny][ci]
        return out


def loft_rrect(name, rr, profile, parent=None, idx=None, smooth=True, z0=0.0):
    """Loft a profile [(inset, z), ...] around a RRect. u = perimeter metres, v = profile metres.
    idx: optional (i0, i1) subrange of ring indices (open strip)."""
    rings = [rr.ring(i)[0] for i, _ in profile]
    n = len(rings[0])
    s = list(range(n)) if idx is None else list(range(idx[0], idx[1] + 1))
    outer = rr.ring(0)[0]
    ul = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(outer, axis=0), axis=1))])
    vl = arclen(profile)
    verts, uvs, faces = [], [], []
    for j, (ring, (_, z)) in enumerate(zip(rings, profile)):
        for k in s:
            verts.append((ring[k][0], ring[k][1], z + z0))
            uvs.append((ul[k], vl[j]))
    m = len(s)
    for j in range(len(profile) - 1):
        for k in range(m - 1):
            a = j * m + k
            faces.append((a, a + 1, a + m + 1, a + m))
    ob = mesh_obj(name, verts, faces, uvs, parent=parent, smooth=smooth)
    weld(ob)
    return ob, ul[-1], vl[-1]


def rrect_cap(name, rr, inset, z, parent=None, up=True, uv_fn=None):
    """Flat cap filling a RRect inset ring at height z (triangle fan from centre)."""
    ring = rr.ring(inset)[0][:-1]
    verts = [(0.0, 0.0, z)] + [(p[0], p[1], z) for p in ring]
    n = len(ring)
    faces = [(0, 1 + k, 1 + (k + 1) % n) if up else (0, 1 + (k + 1) % n, 1 + k) for k in range(n)]
    uvs = None
    if uv_fn is not None:
        uvs = [uv_fn(v[0], v[1]) for v in verts]
    return mesh_obj(name, verts, faces, uvs, parent=parent, smooth=False)


def weld(ob, dist=1e-6):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=dist)
    bm.to_mesh(ob.data)
    bm.free()


# ------------------------------------------------------------------ lathe / tubes

def lathe(name, prof, seg=96, parent=None, radial_fn=None, smooth=True, angle=2 * math.pi, uv="cyl", recalc=True):
    """Revolve [(r, z), ...] about Z. radial_fn(theta, r, z) -> r' for knurls/ribs.
    uv='cyl': u = theta/2pi, v = arc length (m). uv='planar': u,v = x,y (m)."""
    full = abs(angle - 2 * math.pi) < 1e-6
    vl = arclen(prof)
    verts, uvs, faces = [], [], []
    cols = seg + 1
    for j, (r, z) in enumerate(prof):
        for i in range(cols):
            th = angle * i / seg
            rr = radial_fn(th, r, z) if radial_fn else r
            x, y = rr * math.cos(th), rr * math.sin(th)
            verts.append((x, y, z))
            uvs.append((i / seg, vl[j]) if uv == "cyl" else (x, y))
    for j in range(len(prof) - 1):
        for i in range(seg):
            a = j * cols + i
            faces.append((a, a + 1, a + cols + 1, a + cols))
    ob = mesh_obj(name, verts, faces, uvs, parent=parent, smooth=smooth)
    # merge axis vertices (r = 0) and seam only if uv is planar (cyl keeps seam for UV)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    axis = [v for v in bm.verts if v.co.xy.length < 1e-7]
    if axis:
        bmesh.ops.remove_doubles(bm, verts=axis, dist=1e-6)
    if uv != "cyl" and full:
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-8)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()
    if smooth:
        ob.data.shade_smooth()
    return ob


def recalc(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data)
    bm.free()


def frames_along(path):
    path = [Vector(p) for p in path]
    T = []
    for i in range(len(path)):
        a = path[max(i - 1, 0)]
        b = path[min(i + 1, len(path) - 1)]
        T.append((b - a).normalized())
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N = [T[0].cross(up).normalized()]
    for i in range(1, len(path)):
        n = N[-1] - T[i] * N[-1].dot(T[i])
        N.append(n.normalized())
    B = [t.cross(n) for t, n in zip(T, N)]
    return path, T, N, B


def sweep(name, path, shape, parent=None, cap=True, smooth=True, closed_path=False):
    """Sweep a closed 2D shape [(a, b), ...] (in the N/B frame) along a 3D path."""
    P, T, N, B = frames_along(path)
    m = len(shape) + 1
    verts, uvs, faces = [], [], []
    sl = arclen([tuple(p) for p in path]) if False else None
    L = [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    shp = list(shape) + [shape[0]]
    pl = arclen(shp)
    for i, p in enumerate(P):
        for k, (a, b) in enumerate(shp):
            verts.append(p + N[i] * a + B[i] * b)
            uvs.append((pl[k], L[i]))
    for i in range(len(P) - 1):
        for k in range(m - 1):
            q = i * m + k
            faces.append((q, q + 1, q + m + 1, q + m))
    ob = mesh_obj(name, verts, faces, uvs, parent=parent, smooth=smooth)
    if cap:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table()
        rings = [[bm.verts[i] for i in ring] for ring in (range(0, m - 1), range((len(P) - 1) * m, (len(P) - 1) * m + m - 1))]
        for vs in rings:
            c = sum((v.co for v in vs), Vector()) / len(vs)
            cv = bm.verts.new(c)
            for k in range(len(vs)):
                try:
                    bm.faces.new((cv, vs[k], vs[(k + 1) % len(vs)]))
                except ValueError:
                    pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(ob.data)
        bm.free()
        if smooth:
            ob.data.shade_smooth()
    return ob


def circle2d(r, n=16, sx=1.0, sy=1.0):
    return [(r * sx * math.cos(2 * math.pi * k / n), r * sy * math.sin(2 * math.pi * k / n)) for k in range(n)]


def rrect2d(w, h, r, n=4):
    """closed rounded-rect 2D shape centred at origin."""
    pts = []
    hx, hy = w / 2 - r, h / 2 - r
    for cx, cy, a0 in ((hx, hy, 0), (-hx, hy, math.pi / 2), (-hx, -hy, math.pi), (hx, -hy, 1.5 * math.pi)):
        for k in range(n + 1):
            th = a0 + (math.pi / 2) * k / n
            pts.append((cx + r * math.cos(th), cy + r * math.sin(th)))
    return pts


def rbox(name, sx, sy, sz, bevel=0.001, segs=3, parent=None, loc=(0, 0, 0), rot=None):
    """Bevelled box centred at loc (sizes are full extents)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * sx, v.co.y * sy, v.co.z * sz))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=min(bevel, min(sx, sy, sz) * 0.49), segments=segs,
                        profile=0.5, affect="EDGES", clamp_overlap=True)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    # box-projected UVs in metres
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            a, b = [(1, 2), (0, 2), (0, 1)][ax]
            uvl.data[li].uv = (co[a], co[b])
    me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    if rot is not None:
        ob.rotation_euler = rot
    link(ob, parent)
    smooth_by_angle(ob, 35)
    return ob


def smooth_by_angle(ob, deg=35):
    """Mark sharp edges above `deg` and split them so smooth shading keeps hard creases."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    sharp = [e for e in bm.edges if e.is_manifold and e.calc_face_angle(0) > math.radians(deg)]
    if sharp:
        bmesh.ops.split_edges(bm, edges=sharp)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.shade_smooth()


def planar_uv(ob, scale=1.0, offset=(0.0, 0.0), axes=(0, 1)):
    me = ob.data
    uvl = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for li, lp in enumerate(me.loops):
        co = me.vertices[lp.vertex_index].co
        uvl.data[li].uv = ((co[axes[0]] + offset[0]) * scale, (co[axes[1]] + offset[1]) * scale)


def uv_transform(ob, su=1.0, sv=1.0, ou=0.0, ov=0.0):
    uvl = ob.data.uv_layers["UVMap"]
    a = np.zeros(len(uvl.data) * 2, np.float32)
    uvl.data.foreach_get("uv", a)
    a = a.reshape(-1, 2)
    a[:, 0] = a[:, 0] * su + ou
    a[:, 1] = a[:, 1] * sv + ov
    uvl.data.foreach_set("uv", a.ravel())


def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)


def boolean(ob, cutter, op="DIFFERENCE"):
    m = ob.modifiers.new("bool", "BOOLEAN")
    m.object = cutter
    m.operation = op
    m.solver = "EXACT"
    apply_mods(ob)
    bpy.data.objects.remove(cutter)


def transform_mesh(ob, mat):
    ob.data.transform(mat)
    ob.data.update()


def text_mesh(name, body, font_path, size, extrude=0.0003, bevel=0.0001, parent=None, align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font_path)
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.bevel_resolution = 1
    cu.resolution_u = 2
    cu.align_x = align
    cu.align_y = "CENTER"
    ob = bpy.data.objects.new(name, cu)
    link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    out = bpy.data.objects.new(name, me)
    link(out, parent)
    planar_uv(out, 1.0)
    return out


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    objs[0].data.name = name
    return objs[0]


# ------------------------------------------------------------------ export

def export_glb(root, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    stack = [root]
    while stack:
        o = stack.pop()
        o.hide_set(False)
        o.select_set(True)
        stack.extend(o.children)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_apply=True,
        export_extras=True, export_yup=True, export_image_format="AUTO", export_texcoords=True,
        export_normals=True, export_tangents=False, export_materials="EXPORT",
        export_animations=False, export_lights=False, export_cameras=False)
