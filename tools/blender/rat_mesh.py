"""Block-sparse SDF -> OpenVDB -> quads mesher, plus Blender mesh helpers."""
import math
import time
import numpy as np


def mesh_sdf(f, lo, hi, voxel, block=16, log=print):
    import openvdb as vdb

    lo = np.asarray(lo, float)
    hi = np.asarray(hi, float)
    dims = np.ceil((hi - lo) / voxel).astype(int) + 1
    nb = np.ceil(dims / block).astype(int)
    band = 3.0 * voxel
    t0 = time.time()
    # block centres
    bi = np.stack(np.meshgrid(*[np.arange(n) for n in nb], indexing="ij"), -1).reshape(-1, 3)
    centres = lo + (bi * block + (block - 1) * 0.5) * voxel
    dc = f(centres)
    hd = block * voxel * math.sqrt(3) * 0.5
    surf = np.abs(dc) < (hd * 1.6 + band + 0.0015)
    inside = (dc < 0) & ~surf
    log("blocks %d surface %d inside %d" % (len(bi), surf.sum(), inside.sum()))
    g = vdb.FloatGrid(background=band)
    loc = np.arange(block) * voxel
    lp = np.stack(np.meshgrid(loc, loc, loc, indexing="ij"), -1).reshape(-1, 3)
    neg = np.full((block, block, block), -band, np.float32)
    for b in bi[inside]:
        g.copyFromArray(neg, ijk=tuple(int(x) for x in b * block), tolerance=0)
    for n, b in enumerate(bi[surf]):
        origin = lo + b * block * voxel
        pts = origin + lp
        c = origin + (block - 1) * 0.5 * voxel
        d = f(pts, cull=(c, hd))
        d = np.clip(d, -band, band).astype(np.float32).reshape(block, block, block)
        g.copyFromArray(d, ijk=tuple(int(x) for x in b * block), tolerance=0)
    log("sdf eval %.1fs" % (time.time() - t0))
    pts, quads = g.convertToQuads(0.0)
    pts = lo + np.asarray(pts, float) * voxel
    log("mesh %d verts %d quads %.1fs" % (len(pts), len(quads), time.time() - t0))
    return pts, np.asarray(quads)


def bl_mesh(name, verts, faces, collection=None):
    """Fast Blender mesh from numpy verts (N,3) and faces (M,k) uniform arity."""
    import bpy

    me = bpy.data.meshes.new(name)
    faces = np.asarray(faces)
    k = faces.shape[1]
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", np.asarray(verts, np.float32).ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.astype(np.int32).ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", (np.arange(len(faces)) * k).astype(np.int32))
    me.polygons.foreach_set("loop_total", np.full(len(faces), k, np.int32))
    me.update(calc_edges=True)
    me.validate()
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    return ob


def verts_np(ob):
    me = ob.data
    a = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", a)
    return a.reshape(-1, 3).astype(float)


def set_verts(ob, v):
    ob.data.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    ob.data.update()


def normals_np(ob):
    me = ob.data
    a = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("normal", a)
    return a.reshape(-1, 3).astype(float)


def project_to_sdf(v, f, iters=6, eps=0.00005, step_max=0.004):
    """Newton-project points onto f's zero set."""
    v = np.array(v, float)
    for _ in range(iters):
        d = f(v)
        g = np.stack([(f(v + np.array(e) * eps) - d) / eps for e in np.eye(3)], -1)
        gl = np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
        step = np.clip(d, -step_max, step_max)[:, None] * g / gl / np.maximum(gl, 0.3)
        v -= step
    return v


def sdf_grad(f, v, eps=0.00005):
    d = f(v)
    g = np.stack([(f(v + np.array(e) * eps) - d) / eps for e in np.eye(3)], -1)
    return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12)
