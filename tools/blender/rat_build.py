"""Rat character build (character track).

    blender -b -P tools/blender/rat_build.py -- [--stage all|body|rig|parts|export] [--out assets/build/rat.glb]

Stages checkpoint to assets/build/rat_<stage>.blend so later stages can be
iterated on quickly. Everything is generated from rat_sdf.py; nothing is hand
edited.
"""
import os
import sys
import time
import math

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix

import rat_sdf
import rat_mesh
import rat_parts

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
BUILD = os.path.join(ROOT, "assets", "build")
os.makedirs(BUILD, exist_ok=True)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


T0 = time.time()


def log(*a):
    print("[rat %6.1fs]" % (time.time() - T0), *a, flush=True)


def deselect():
    for o in bpy.context.selected_objects:
        o.select_set(False)


def activate(ob):
    deselect()
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)


# =========================================================================== body


def tail_cut(A, body_f):
    """Arc length where the tail leaves the body cleanly."""
    pts, radii, s = rat_sdf.tail_curve(A, 200)
    d = body_f(pts) - radii
    for i in range(len(s)):
        if d[i] > 0.0035 and s[i] > 0.01:
            return s[i], pts, radii, s
    raise RuntimeError("tail never clears body")


def frames(pts):
    """Parallel-transport frames along a polyline."""
    T = np.gradient(pts, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.zeros_like(T)
    up = np.array([0, 0, 1.0])
    n0 = up - T[0] * (T[0] @ up)
    N[0] = n0 / np.linalg.norm(n0)
    for i in range(1, len(T)):
        v = N[i - 1] - T[i] * (T[i] @ N[i - 1])
        N[i] = v / np.linalg.norm(v)
    B = np.cross(T, N)
    return T, N, B


def split_mouth(bm, lip):
    """Cut the closed head surface along the lip line and tuck both lips inward.
    Returns (upper chain, lower chain, upper tuck verts, lower tuck verts)."""
    import heapq

    curve = rat_sdf.catmull(lip, 120)
    bm.verts.ensure_lookup_table()
    P = np.array([v.co for v in bm.verts])

    def dist_curve(X):
        d = np.full(len(X), 1e9)
        for i in range(len(curve) - 1):
            a, b = curve[i], curve[i + 1]
            ba = b - a
            t = np.clip(((X - a) @ ba) / (ba @ ba), 0, 1)
            d = np.minimum(d, np.linalg.norm(X - (a + np.outer(t, ba)), axis=1))
        return d

    dc = dist_curve(P)
    cand = set(np.nonzero(dc < 0.0022)[0].tolist())
    start = min(cand, key=lambda i: np.linalg.norm(P[i] - curve[0]))
    goal = min(cand, key=lambda i: np.linalg.norm(P[i] - curve[-1]))
    # Dijkstra hugging the curve
    dist = {start: 0.0}
    prev = {}
    pq = [(0.0, start)]
    while pq:
        d0, i = heapq.heappop(pq)
        if i == goal:
            break
        if d0 > dist.get(i, 1e9):
            continue
        for e in bm.verts[i].link_edges:
            j = e.other_vert(bm.verts[i]).index
            if j not in cand:
                continue
            w = e.calc_length() * (1 + 6000 * (dc[i] + dc[j]))
            if d0 + w < dist.get(j, 1e9):
                dist[j] = d0 + w
                prev[j] = i
                heapq.heappush(pq, (d0 + w, j))
    path = [goal]
    while path[-1] != start:
        path.append(prev[path[-1]])
    path = path[::-1]
    chain = [bm.verts[i] for i in path]
    log("mouth path verts", len(chain))
    # nearest-curve "up" test for faces
    cz = curve

    def lip_side(pt):
        k = np.argmin(np.linalg.norm(cz[:, :2] - pt[:2], axis=1) + 0 * cz[:, 2])
        return pt[2] - cz[k, 2]

    interior = chain[1:-1]
    normals = {v: np.array(v.normal) for v in chain}
    dup = {}
    for v in interior:
        dup[v] = bm.verts.new(v.co)
    rebuild = []
    for v in interior:
        for f in v.link_faces:
            c = np.array(f.calc_center_median())
            if lip_side(c) < 0 and f not in rebuild:
                rebuild.append(f)
    vlists = [[dup.get(v, v) for v in f.verts] for f in rebuild]
    bmesh.ops.delete(bm, geom=rebuild, context="FACES_ONLY")
    for vl in vlists:
        bm.faces.new(vl)
    upper = chain
    lower = [chain[0]] + [dup[v] for v in interior] + [chain[-1]]
    back = np.array([0, 1.0, 0])

    def tuck(ch, up):
        r1, r2 = [], []
        for k, v in enumerate(ch):
            n = normals[chain[k]]
            co = np.array(v.co)
            end = k in (0, len(ch) - 1)
            a = 0.0 if end else 1.0
            p1 = co - n * 0.0007 * a + back * 0.0005 * a + np.array([0, 0, up * 0.0003 * a])
            p2 = co - n * 0.0016 * a + back * 0.0014 * a + np.array([0, 0, up * 0.0011 * a])
            if end:
                r1.append(v)
                r2.append(v)
            else:
                r1.append(bm.verts.new(Vector(p1)))
                r2.append(bm.verts.new(Vector(p2)))
        for ring_a, ring_b in ((ch, r1), (r1, r2)):
            for k in range(len(ch) - 1):
                q = []
                for x in (ring_a[k], ring_a[k + 1], ring_b[k + 1], ring_b[k]):
                    if x not in q:
                        q.append(x)
                if len(q) >= 3:
                    try:
                        bm.faces.new(q)
                    except ValueError:
                        pass
        return [x for x in r1 + r2 if x not in (ch[0], ch[-1])]

    ut = tuck(upper, +1)
    lt = tuck(lower, -1)
    bm.normal_update()
    return upper, lower, ut, lt


def build_body(variant="chef", target_faces=22000):
    f, ops, ex = rat_sdf.sdf(variant, detail=False)
    A = rat_sdf.anatomy(variant)
    body_ops = [o for o in ops if o["bone"] != "tail_01"]
    body_f = lambda p, cull=None: rat_sdf.eval_ops(body_ops, p, None, cull)
    s_cut, tpts, trad, tarc = tail_cut(A, body_f)
    log("tail cut at arc %.4f" % s_cut)
    # remesh body + tail stub (stub keeps the root blend; the rest is a tube)
    stub_end = s_cut + 0.012
    m = tarc <= stub_end
    stub = rat_sdf.Sweep(tpts[m][::3], list(trad[m][::3]))
    tail_op = [o for o in ops if o["bone"] == "tail_01"][0]
    stub_ops = body_ops + [dict(tail_op, prim=stub)]
    fs = lambda p, cull=None: rat_sdf.eval_ops(stub_ops, p, None, cull)
    v, q = rat_mesh.mesh_sdf(fs, (-0.09, -0.08, -0.002), (0.09, 0.12, 0.19), 0.0004, log=log)
    ob = rat_mesh.bl_mesh("body", v * 100, q)
    activate(ob)
    ob.data.remesh_voxel_size = 0.04
    bpy.ops.object.voxel_remesh()
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0003)
    bm.to_mesh(ob.data)
    bm.free()
    r = bpy.ops.object.quadriflow_remesh(target_faces=target_faces, seed=3)
    log("quadriflow", r, len(ob.data.polygons))
    rat_mesh.set_verts(ob, rat_mesh.verts_np(ob) / 100)
    # snap to the exact surface
    rat_mesh.set_verts(ob, rat_mesh.project_to_sdf(rat_mesh.verts_np(ob), fs))

    # ---- cut the stub and attach a ring-topology tube
    i_cut = np.searchsorted(tarc, s_cut)
    c0, T0_ = tpts[i_cut], None
    Tt, Nt, Bt = frames(tpts)
    T0_ = Tt[i_cut]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    near = [f for f in bm.faces if np.linalg.norm(np.array(f.calc_center_median()) - c0) < 0.02 and np.array(f.calc_center_median())[1] > 0.0]
    geom = list({v for f in near for v in f.verts}) + list({e for f in near for e in f.edges}) + near
    res = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-7, plane_co=Vector(c0), plane_no=Vector(T0_), clear_outer=True)
    # remove any remaining loose stub islands beyond the plane
    bound = [e for e in bm.edges if e.is_boundary]
    log("cut boundary edges", len(bound))
    # tube rings
    n_around = 16
    ring_s = [s_cut + 0.0012]
    while ring_s[-1] < tarc[-1] - 1e-6:
        r_here = np.interp(ring_s[-1], tarc, trad)
        ring_s.append(min(tarc[-1], ring_s[-1] + float(np.clip(r_here * 0.5, 0.0005, 0.0016))))
    ring_s = np.array(ring_s)
    C = np.stack([np.interp(ring_s, tarc, tpts[:, i]) for i in range(3)], -1)
    R = np.interp(ring_s, tarc, trad)
    R[-1] *= 0.6
    TT, NN, BB = frames(C)
    rings = []
    for k in range(len(C)):
        ring = []
        for j in range(n_around):
            a = 2 * math.pi * j / n_around
            p = C[k] + R[k] * (math.cos(a) * NN[k] + math.sin(a) * BB[k])
            ring.append(bm.verts.new(Vector(p)))
        rings.append(ring)
    tube_faces = []
    for k in range(len(rings) - 1):
        for j in range(n_around):
            a, b = rings[k][j], rings[k][(j + 1) % n_around]
            c, d = rings[k + 1][(j + 1) % n_around], rings[k + 1][j]
            tube_faces.append(bm.faces.new((a, b, c, d)))
    tip = bm.verts.new(Vector(C[-1] + TT[-1] * R[-1] * 0.9))
    for j in range(n_around):
        tube_faces.append(bm.faces.new((rings[-1][j], rings[-1][(j + 1) % n_around], tip)))
    ring0_edges = [bm.edges.get((rings[0][j], rings[0][(j + 1) % n_around])) for j in range(n_around)]
    bm.normal_update()
    out = bmesh.ops.bridge_loops(bm, edges=bound + ring0_edges)
    log("bridged faces", len(out["faces"]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    tube_set = set(v for r in rings for v in r) | {tip}
    upper, lower, utuck, ltuck = split_mouth(bm, ex["lip"])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    tags = {"tail_tube": tube_set, "lip_upper": set(upper), "lip_lower": set(lower), "tuck_upper": set(utuck), "tuck_lower": set(ltuck)}
    tag_idx = {k: np.array([v.index for v in vs]) for k, vs in tags.items()}
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    for k, ids in tag_idx.items():
        mask = np.zeros(len(ob.data.vertices), np.float32)
        mask[ids] = 1
        attr = ob.data.attributes.new(k, "FLOAT", "POINT")
        attr.data.foreach_set("value", mask)
    activate(ob)
    bpy.ops.object.shade_smooth()
    log("body verts", len(ob.data.vertices), "faces", len(ob.data.polygons))
    return ob


# =========================================================================== rig


def bone_table(A):
    """name -> (head, tail, parent, deform). Blender coords."""
    B = {}
    V = lambda p: np.asarray(p, float)
    B["root"] = (V((0, 0, 0)), V((0, 0.03, 0)), None, False)
    B["hips"] = (V(A["hips"]), V(A["spine_01"]), "root", True)
    B["spine_01"] = (V(A["spine_01"]), V(A["spine_02"]), "hips", True)
    B["spine_02"] = (V(A["spine_02"]), V(A["chest"]), "spine_01", True)
    B["chest"] = (V(A["chest"]), V(A["neck"]), "spine_02", True)
    B["neck"] = (V(A["neck"]), V(A["head"]), "chest", True)
    B["head"] = (V(A["head"]), V(A["head_top"]), "neck", True)
    B["jaw"] = (V(A["jaw"]), V(A["jaw_tip"]), "head", True)
    B["nose"] = (V(A["nose"]), V(A["nose_tip"]), "head", True)
    er = A["eye_r"]
    for s, S in ((1, ".L"), (-1, ".R")):
        M = lambda p: V((s * p[0], p[1], p[2]))
        e = M(A["eye.L"])
        B["eye" + S] = (e, e + V((0, -er * 1.6, 0)), "head", True)
        B["lid_upper" + S] = (e, e + V((0, -er * 1.4, er * 0.5)), "head", True)
        B["lid_lower" + S] = (e, e + V((0, -er * 1.4, -er * 0.5)), "head", True)
        ea = M(A["ear.L"])
        d1 = V((s * 0.55, 0.15, 0.82))
        d1 /= np.linalg.norm(d1)
        B["ear_01" + S] = (ea, ea + d1 * 0.009, "head", True)
        B["ear_02" + S] = (ea + d1 * 0.009, ea + d1 * 0.019, "ear_01" + S, True)
        w = M(A["whiskers.L"])
        B["whiskers" + S] = (w, w + V((s * 0.008, 0.002, 0)), "head", True)
        b = M(A["brow.L"])
        B["brow" + S] = (b, b + V((0, -0.005, 0.001)), "head", True)
        B["shoulder" + S] = (M(A["shoulder.L"]), M(A["upper_arm.L"]), "chest", True)
        B["upper_arm" + S] = (M(A["upper_arm.L"]), M(A["forearm.L"]), "shoulder" + S, True)
        B["forearm" + S] = (M(A["forearm.L"]), M(A["hand.L"]), "upper_arm" + S, True)
        B["hand" + S] = (M(A["hand.L"]), M(A["hand_end.L"]), "forearm" + S, True)
        for i in range(1, 5):
            b0, m, t = A["fingers.L"][i]
            B["finger_%d_01%s" % (i, S)] = (M(b0), M(m), "hand" + S, True)
            B["finger_%d_02%s" % (i, S)] = (M(m), M(t), "finger_%d_01%s" % (i, S), True)
        pr = M(A["prop.L"])
        B["prop" + S] = (pr, pr + V((s * 0.008, 0, 0)), "hand" + S, False)
        B["thigh" + S] = (M(A["thigh.L"]), M(A["shin.L"]), "hips", True)
        B["shin" + S] = (M(A["shin.L"]), M(A["foot.L"]), "thigh" + S, True)
        B["foot" + S] = (M(A["foot.L"]), M(A["toe.L"]), "shin" + S, True)
        B["toe" + S] = (M(A["toe.L"]), M(A["toe_end.L"]), "foot" + S, True)
    tp, tr, ts = rat_sdf.tail_curve(A, 15)
    for i in range(14):
        B["tail_%02d" % (i + 1)] = (tp[i], tp[i + 1], "hips" if i == 0 else "tail_%02d" % i, True)
    return B


# Bones whose influence on the BODY mesh is computed analytically or not at all
FACE_ONLY = ("eye", "lid_upper", "lid_lower", "ear_01", "ear_02")


def build_armature(A):
    B = bone_table(A)
    arm = bpy.data.armatures.new("rat_rig")
    ob = bpy.data.objects.new("rat", arm)
    bpy.context.scene.collection.objects.link(ob)
    activate(ob)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = {}
    for name, (h, t, par, deform) in B.items():
        b = arm.edit_bones.new(name)
        b.head = Vector(h)
        b.tail = Vector(t)
        b.use_deform = deform
        eb[name] = b
    for name, (h, t, par, deform) in B.items():
        if par:
            eb[name].parent = eb[par]
            eb[name].use_connect = bool(np.allclose(B[par][1], h, atol=1e-6)) and not name.startswith(("finger", "prop"))
    # rolls: limbs keep +Z up (palms down), vertical chain faces forward
    for b in arm.edit_bones:
        b.roll = 0.0
    for b in arm.edit_bones:
        if b.name.startswith(("upper_arm", "forearm", "hand", "finger", "prop", "shoulder")):
            b.align_roll(Vector((0, 0, 1)))
        elif b.name.startswith(("thigh", "shin", "foot", "toe")):
            b.align_roll(Vector((0, -1, 0)))
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.data.display_type = "STICK"
    return ob


def body_weights(body, rig):
    names = [b.name for b in rig.data.bones if b.use_deform]
    W = np.zeros((len(body.data.vertices), len(names)))
    col = {n: i for i, n in enumerate(names)}
    gi = {vg.index: col.get(vg.name) for vg in body.vertex_groups}
    for v in body.data.vertices:
        for g in v.groups:
            j = gi.get(g.group)
            if j is not None:
                W[v.index, j] = g.weight
    return W, names


def attr_np(ob, name):
    a = ob.data.attributes.get(name)
    if a is None:
        return np.zeros(len(ob.data.vertices))
    out = np.zeros(len(ob.data.vertices), np.float32)
    a.data.foreach_get("value", out)
    return out


def edges_np(ob):
    e = np.zeros(len(ob.data.edges) * 2, np.int32)
    ob.data.edges.foreach_get("vertices", e)
    return e.reshape(-1, 2)


def laplace_smooth(ob, w, iters, fixed=None):
    E = edges_np(ob)
    n = len(w)
    w = w.copy()
    deg = np.bincount(E.ravel(), minlength=n).astype(float)
    for _ in range(iters):
        acc = np.zeros_like(w)
        np.add.at(acc, E[:, 0], w[E[:, 1]])
        np.add.at(acc, E[:, 1], w[E[:, 0]])
        nw = 0.5 * w + 0.5 * acc / np.maximum(deg, 1)
        if fixed is not None:
            nw[fixed] = w[fixed]
        w = nw
    return w


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def skin_body(body, rig, A):
    """Bone-heat weights computed at 100x scale (Blender's heat solver has
    absolute epsilons), then analytic cleanup for tail, face and hands."""
    K = 100.0
    tmp_rig = rig.copy()
    tmp_rig.data = rig.data.copy()
    bpy.context.scene.collection.objects.link(tmp_rig)
    tmp_rig.scale = (K, K, K)
    tmp = body.copy()
    tmp.data = body.data.copy()
    bpy.context.scene.collection.objects.link(tmp)
    tmp.scale = (K, K, K)
    activate(tmp_rig)
    bpy.ops.object.transform_apply(scale=True)
    activate(tmp)
    bpy.ops.object.transform_apply(scale=True)
    # only body-relevant bones deform during the heat solve
    excluded = [b for b in tmp_rig.data.bones if b.name.startswith(FACE_ONLY + ("whiskers", "brow", "nose", "jaw", "tail"))]
    for b in excluded:
        b.use_deform = False
    deselect()
    tmp.select_set(True)
    tmp_rig.select_set(True)
    bpy.context.view_layer.objects.active = tmp_rig
    r = bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    log("bone heat", r)
    nv = len(body.data.vertices)
    names = [b.name for b in rig.data.bones if b.use_deform]
    W = np.zeros((nv, len(names)))
    col = {n: i for i, n in enumerate(names)}
    for vg in tmp.vertex_groups:
        if vg.name not in col:
            continue
        j = col[vg.name]
        for v in tmp.data.vertices:
            for g in v.groups:
                if g.group == vg.index:
                    W[v.index, j] = g.weight
    bpy.data.objects.remove(tmp)
    bpy.data.objects.remove(tmp_rig)
    P = rat_mesh.verts_np(body)
    zero = W.sum(1) < 1e-6
    log("verts without heat weights", int(zero.sum()))

    # ---- tail (analytic: arc-length blend along the 14 tail bones)
    tp, tr, ts = rat_sdf.tail_curve(A, 15)
    dense, dr, darc = rat_sdf.tail_curve(A, 400)
    seg_d = np.full(nv, 1e9)
    arc = np.zeros(nv)
    for i in range(len(dense) - 1):
        a, b = dense[i], dense[i + 1]
        ba = b - a
        t = np.clip(((P - a) @ ba) / (ba @ ba), 0, 1)
        q = a + np.outer(t, ba)
        d = np.linalg.norm(P - q, axis=1)
        m = d < seg_d
        seg_d[m] = d[m]
        arc[m] = darc[i] + t[m] * np.linalg.norm(ba)
    tail_r = np.interp(arc, darc, dr)
    in_tail = (seg_d < tail_r * 1.6 + 0.0015) & (P[:, 1] > 0.02)
    # blend weight between body and tail near the root
    root_blend = smoothstep(0.004, 0.016, arc) * in_tail
    tw = np.zeros((nv, 14))
    seglen = ts[1] - ts[0]
    u = np.clip(arc / seglen, 0, 13.999)
    i0 = np.floor(u - 0.5).astype(int)
    f = (u - 0.5) - i0
    for k in range(nv):
        if not in_tail[k]:
            continue
        a, b = np.clip(i0[k], 0, 13), np.clip(i0[k] + 1, 0, 13)
        tw[k, a] += 1 - f[k]
        tw[k, b] += f[k]
    for i in range(14):
        n = "tail_%02d" % (i + 1)
        W[:, col[n]] = tw[:, i] * root_blend
    W[in_tail] *= 1.0
    body_part = W.copy()
    for i in range(14):
        body_part[:, col["tail_%02d" % (i + 1)]] = 0
    s = body_part.sum(1, keepdims=True)
    hips_only = np.zeros_like(W)
    hips_only[:, col["hips"]] = 1
    body_part = np.where(s > 1e-6, body_part / np.maximum(s, 1e-9), hips_only)
    keep = (1 - root_blend)[:, None]
    tailpart = np.zeros_like(W)
    for i in range(14):
        tailpart[:, col["tail_%02d" % (i + 1)]] = W[:, col["tail_%02d" % (i + 1)]]
    W = body_part * keep + tailpart

    # ---- face: head owns the skull; jaw, nose, whiskers, brows get soft regions
    hp = rat_sdf.HEAD_PIVOT
    jaw_h = np.array(A["jaw"])
    jaw_t = np.array(A["jaw_tip"])
    hplane = P[:, 2] - (0.1045 + 0.42 * (P[:, 1] + 0.010))
    head_mask = smoothstep(-0.0045, 0.0035, hplane) * (np.abs(P[:, 0]) < 0.04)
    # jaw: everything below the lip line in front of the hinge, hard split at the lips
    lip = rat_sdf.catmull(rat_sdf.build_ops("chef")[1]["lip"], 120)
    k = np.argmin(np.linalg.norm(P[:, None, :2] - lip[None, :, :2], axis=2), axis=1)
    side = P[:, 2] - lip[k, 2]
    below = smoothstep(0.0006, -0.0016, side)
    front = smoothstep(jaw_h[1] + 0.006, jaw_h[1] - 0.006, P[:, 1])
    jaw_w = below * front * head_mask * smoothstep(0.019, 0.013, np.abs(P[:, 0]))
    att = lambda n: attr_np(body, n) > 0.5
    fixed = att("lip_upper") | att("tuck_upper") | att("lip_lower") | att("tuck_lower")
    jaw_w[att("lip_upper") | att("tuck_upper")] = 0
    jaw_w[att("lip_lower") | att("tuck_lower")] = 1
    jaw_w = laplace_smooth(body, jaw_w, 6, fixed)
    nose_tip = np.array(A["nose_tip"])
    nose_w = np.exp(-(np.linalg.norm(P - nose_tip, axis=1) / 0.0075) ** 2) * (1 - jaw_w)
    face = {}
    face["jaw"] = jaw_w
    face["nose"] = nose_w * 0.8
    for s, S in ((1, ".L"), (-1, ".R")):
        wpos = np.array(A["whiskers.L"]) * np.array([s, 1, 1])
        face["whiskers" + S] = np.exp(-(np.linalg.norm(P - wpos, axis=1) / 0.0045) ** 2) * 0.7 * (1 - jaw_w)
        bpos = np.array(A["brow.L"]) * np.array([s, 1, 1])
        face["brow" + S] = np.exp(-(np.linalg.norm((P - bpos) * np.array([0.8, 1.0, 1.4]), axis=1) / 0.0055) ** 2) * 0.85
    # head weight = head_mask minus face bones; neck keeps the rest
    headw = W[:, col["head"]] + W[:, col["neck"]] * head_mask
    tot_face = sum(face.values())
    scale = np.where(tot_face > 1, 1 / np.maximum(tot_face, 1e-9), 1.0)
    for n, w in face.items():
        face[n] = w * scale * headw
    rest = headw - sum(face.values())
    W[:, col["neck"]] *= (1 - head_mask)
    W[:, col["head"]] = rest
    for n, w in face.items():
        W[:, col[n]] = w
    # normalise, prune tiny weights, max 4 influences
    W[W < 0.01] = 0
    idx = np.argsort(-W, axis=1)[:, 4:]
    np.put_along_axis(W, idx, 0, axis=1)
    W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    # write groups
    body.vertex_groups.clear()
    for n in names:
        vg = body.vertex_groups.new(name=n)
        j = col[n]
        nz = np.nonzero(W[:, j] > 0)[0]
        for k in nz:
            vg.add([int(k)], float(W[k, j]), "REPLACE")
    mod = body.modifiers.new("rig", "ARMATURE")
    mod.object = rig
    body.parent = rig
    return W, names


# =========================================================================== parts

TEX = os.path.join(ROOT, "assets", "textures", "rat")
os.makedirs(TEX, exist_ok=True)


def material(name, color=(0.8, 0.8, 0.8, 1), rough=0.6, metal=0.0, alpha=1.0, image=None, emissive=None, coat=0.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
    if alpha < 1:
        bsdf.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    if image is not None:
        tex = m.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = image
        m.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def part_object(part, rig, mat=None):
    nf = [len(f) for f in part.faces]
    if len(set(nf)) == 1:
        ob = rat_mesh.bl_mesh(part.name, part.verts, part.faces)
    else:
        me = bpy.data.meshes.new(part.name)
        me.from_pydata([tuple(v) for v in part.verts], [], [tuple(f) for f in part.faces])
        me.update()
        ob = bpy.data.objects.new(part.name, me)
        bpy.context.scene.collection.objects.link(ob)
    me = ob.data
    if part.uvs is not None:
        uvl = me.uv_layers.new(name="UVMap")
        li = np.zeros(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", li)
        uvl.data.foreach_set("uv", np.asarray(part.uvs, np.float32)[li].ravel())
    if part.smooth:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    if mat is not None:
        me.materials.append(mat)
    # rigging
    groups = part.weights or {part.bone: np.ones(len(part.verts))}
    for bn, w in groups.items():
        vg = ob.vertex_groups.new(name=bn)
        for i in np.nonzero(w > 1e-4)[0]:
            vg.add([int(i)], float(w[i]), "REPLACE")
    mod = ob.modifiers.new("rig", "ARMATURE")
    mod.object = rig
    ob.parent = rig
    if getattr(part, "furlen", None) is not None:
        a = ob.data.attributes.new("_furlen", "FLOAT", "POINT")
        a.data.foreach_set("value", np.asarray(part.furlen, np.float32))
    if part.shape_keys:
        ob.shape_key_add(name="Basis")
        for k, V in part.shape_keys.items():
            sk = ob.shape_key_add(name=k)
            sk.data.foreach_set("co", np.asarray(V, np.float32).ravel())
    return ob


def sdf_part(name, f, lo, hi, voxel, faces, bone=None, weights_fn=None):
    v, q = rat_mesh.mesh_sdf(f, lo, hi, voxel, block=16, log=lambda *a: None)
    K = 1000.0
    ob = rat_mesh.bl_mesh(name, v * K, q)
    activate(ob)
    ob.data.remesh_voxel_size = voxel * K * 0.9
    bpy.ops.object.voxel_remesh()
    mod = ob.modifiers.new("dec", "DECIMATE")
    mod.ratio = min(1.0, faces / max(1, len(ob.data.polygons)))
    bpy.ops.object.modifier_apply(modifier="dec")
    V = rat_mesh.verts_np(ob) / K
    Fc = [tuple(p.vertices) for p in ob.data.polygons]
    bpy.data.objects.remove(ob)
    V = rat_mesh.project_to_sdf(V, f, iters=4)
    return V, Fc


def build_parts(rig, A, ex):
    er = ex["eye_r"]
    objs = []
    # ---- eye texture (masks) + composite for the glb fallback
    img = rat_parts.iris_texture(512)
    save_png(img, os.path.join(TEX, "eye_mask.png"))
    comp = np.zeros_like(img)
    iris_col = np.array([0.42, 0.24, 0.11])
    base = np.array([0.93, 0.91, 0.88])
    lum = img[..., 0:1]
    c = base * (1 - img[..., 3:4] * np.array([0.0, 0.25, 0.25]))
    c = c * (1 - img[..., 1:2]) + img[..., 1:2] * iris_col * (0.4 + 1.2 * lum)
    c = c * (1 - img[..., 2:3]) + img[..., 2:3] * 0.02
    comp[..., :3] = np.clip(c, 0, 1)
    comp[..., 3] = 1
    eimg = bpy.data.images.new("eye_color", 512, 512, alpha=True)
    eimg.pixels.foreach_set(comp[::-1].astype(np.float32).ravel())
    eimg.pack()
    m_eye = material("EYE_eye", rough=0.25, image=eimg, coat=1.0)
    m_cornea = material("EYE_cornea", (1, 1, 1, 1), rough=0.02, alpha=0.08)
    m_lid = material("FUR_lid", (0.35, 0.38, 0.42, 1), rough=0.75)
    m_nose = material("SKIN_nose", (0.85, 0.45, 0.43, 1), rough=0.3, coat=0.6)
    m_ear = material("SKIN_ear", (0.85, 0.55, 0.55, 1), rough=0.55)
    m_teeth = material("SKIN_teeth", (0.92, 0.86, 0.70, 1), rough=0.3, coat=0.5)
    m_mouth = material("SKIN_mouth", (0.30, 0.06, 0.07, 1), rough=0.5)
    m_tongue = material("SKIN_tongue", (0.75, 0.32, 0.34, 1), rough=0.4)
    m_wh = material("SKIN_whisker", (0.85, 0.85, 0.85, 1), rough=0.35)
    m_nail = material("SKIN_nail", (0.90, 0.80, 0.72, 1), rough=0.35, coat=0.3)
    for side in (1, -1):
        eye, cornea = rat_parts.make_eye(A, er, side)
        objs.append(part_object(eye, rig, m_eye))
        objs.append(part_object(cornea, rig, m_cornea))
        for up in (True, False):
            objs.append(part_object(rat_parts.make_lid(A, er, side, up), rig, m_lid))
        ear = rat_parts.make_ear(A, side)
        ob = part_object(ear, rig, m_ear)
        a = ob.data.attributes.new("_ear_inner", "FLOAT", "POINT")
        a.data.foreach_set("value", ear.inner.astype(np.float32))
        objs.append(ob)
        objs.append(part_object(rat_parts.make_whiskers(A, side), rig, m_wh))
    # ---- nose
    nc = ex["nose_c"]
    nf = rat_parts.nose_sdf(nc)
    V, Fc = sdf_part("nose", nf, nc - 0.009, nc + 0.009, 0.00010, 2400)
    nose = rat_parts.Part("nose", V, Fc, None, bone="nose", material="SKIN_nose")
    sniff = V.copy()
    q = V - nc
    sniff = nc + q * np.array([1.06, 1.0, 1.04]) + np.array([0, 0.0004, 0.0009])
    nose.shape_keys["sniff"] = sniff
    objs.append(part_object(nose, rig, m_nose))
    # ---- teeth
    lip = ex["lip"]
    lc = lip[len(lip) // 2]
    tf = []
    for s in (1, -1):
        tf.append(rat_parts.round_box(lc + np.array([s * 0.00088, 0.0011, 0.0004]), (0.00078, 0.00045, 0.0021), 0.00032, rat_sdf.rot_matrix(14, 0, 0)))
    up_f = lambda p, cull=None: np.minimum(tf[0](p), tf[1](p))
    V, Fc = sdf_part("teeth_upper", up_f, lc - 0.006, lc + 0.006, 0.00006, 700)
    objs.append(part_object(rat_parts.Part("teeth_upper", V, Fc, None, bone="head"), rig, m_teeth))
    tl = []
    for s in (1, -1):
        tl.append(rat_parts.round_box(lc + np.array([s * 0.00068, 0.0022, -0.0012]), (0.00058, 0.00038, 0.0015), 0.00026, rat_sdf.rot_matrix(-18, 0, 0)))
    lo_f = lambda p, cull=None: np.minimum(tl[0](p), tl[1](p))
    V, Fc = sdf_part("teeth_lower", lo_f, lc - 0.006, lc + 0.006, 0.00006, 600)
    objs.append(part_object(rat_parts.Part("teeth_lower", V, Fc, None, bone="jaw"), rig, m_teeth))
    # ---- mouth bag and tongue, kept inside the head
    body_f, _, _ = rat_sdf.sdf("chef", detail=False)
    bc = lc + np.array([0, 0.0105, -0.0002])
    bag = rat_sdf.Ell(bc, (0.0068, 0.0125, 0.0046))
    V, Fc = sdf_part("mouth", lambda p, cull=None: bag(p), bc - 0.015, bc + 0.015, 0.0003, 900)
    for _ in range(6):
        d = body_f(V)
        out = d > -0.0005
        V[out] = bc + (V[out] - bc) * 0.93
    jaw_side = np.clip((bc[2] + 0.0008 - V[:, 2]) / 0.0016, 0, 1)
    bagp = rat_parts.Part("mouth", V, Fc, None, weights={"head": 1 - jaw_side, "jaw": jaw_side})
    objs.append(part_object(bagp, rig, m_mouth))
    tc = lc + np.array([0, 0.0085, -0.0021])
    tong = rat_sdf.Ell(tc, (0.0040, 0.0072, 0.0015))
    V, Fc = sdf_part("tongue", lambda p, cull=None: tong(p), tc - 0.01, tc + 0.01, 0.00015, 700)
    objs.append(part_object(rat_parts.Part("tongue", V, Fc, None, bone="jaw"), rig, m_tongue))
    # ---- nails: small glossy caps on finger and toe tips
    nails_V, nails_F, nails_W = [], [], {}
    for side, S in ((1, ".L"), (-1, ".R")):
        for i in range(1, 5):
            b, m_, t = A["fingers.L"][i]
            t = np.array(t) * np.array([side, 1, 1])
            m_ = np.array(m_) * np.array([side, 1, 1])
            d = rat_parts._norm(t - m_)
            nails_append(nails_V, nails_F, nails_W, t + d * 0.0006 + np.array([0, 0, 0.0009]), d, 0.0011, "finger_%d_02%s" % (i, S))
        for j, (ang, ln) in enumerate([(-30, 0.0068), (-12, 0.0102), (0, 0.0112), (12, 0.0102), (26, 0.0080)]):
            d = np.array([math.sin(math.radians(ang)) * side, -math.cos(math.radians(ang)), 0.0])
            base = np.array((side * 0.0183, -0.0150, 0.0028)) + np.array([side * (j - 2) * 0.0019, 0, 0])
            tip = base + d * ln + np.array([0, 0, -0.0012])
            nails_append(nails_V, nails_F, nails_W, tip + d * 0.0004 + np.array([0, 0, 0.0007]), d, 0.0009, "toe" + S)
    nV = np.array(nails_V)
    W = {k: np.array(v) for k, v in nails_W.items()}
    objs.append(part_object(rat_parts.Part("nails", nV, nails_F, None, weights=W), rig, m_nail))
    for ob in objs:
        activate(ob)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        if ob.name.startswith(("ear", "lid_upper", "lid_lower")) or ob.name in ("nose", "teeth_upper", "teeth_lower", "tongue", "nails"):
            bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
    return objs


def nails_append(V, F, W, c, d, size, bone):
    """A tiny curved nail: half-ellipsoid cap oriented along d."""
    up = np.array([0, 0, 1.0])
    side = rat_parts._norm(np.cross(d, up))
    up = np.cross(side, d)
    base = len(V)
    nu, nv = 6, 8
    for i in range(nu):
        a = math.pi * (i / (nu - 1) - 0.5) * 0.95
        for j in range(nv):
            b = math.pi * j / (nv - 1)
            p = c + d * size * 0.9 * math.cos(b) * math.cos(a) * 0.9 + side * size * 0.55 * math.sin(a) + up * size * 0.32 * math.sin(b) * math.cos(a)
            V.append(p)
    for f in rat_parts.grid_faces(nu, nv, offset=base):
        F.append(f)
    n = nu * nv
    for k in list(W.keys()):
        W[k].extend([0.0] * n)
    prev = len(V) - n
    if bone not in W:
        W[bone] = [0.0] * prev
    W[bone].extend([1.0] * n)
    for k in W:
        W[k] += [0.0] * (len(V) - len(W[k]))


# =========================================================================== uv + maps


def unwrap_body(body):
    activate(body)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")


def bake_emit(ob, size, node_fn, name, colorspace="Non-Color", float_buffer=True, bake_type="EMIT", samples=1):
    """Bake an emission shader (node_fn builds it) into an image; returns (H,W,4) array."""
    scn = bpy.context.scene
    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.samples = samples
    img = bpy.data.images.new(name, size, size, alpha=True, float_buffer=float_buffer)
    img.colorspace_settings.name = colorspace
    mat = bpy.data.materials.new("bake_" + name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if bake_type == "EMIT":
        em = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(em.outputs[0], out.inputs[0])
        node_fn(nt, em.inputs[0])
    else:
        bs = nt.nodes.new("ShaderNodeBsdfDiffuse")
        nt.links.new(bs.outputs[0], out.inputs[0])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.nodes.active = tex
    old = list(ob.data.materials)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    activate(ob)
    scn.render.bake.margin = 12
    scn.render.bake.margin_type = "EXTEND"
    bpy.ops.object.bake(type=bake_type)
    a = np.array(img.pixels[:], np.float32).reshape(size, size, 4)[::-1]
    ob.data.materials.clear()
    for m in old:
        ob.data.materials.append(m)
    return a


def geo_node(socket_name):
    def fn(nt, inp):
        g = nt.nodes.new("ShaderNodeNewGeometry")
        nt.links.new(g.outputs[socket_name], inp)
    return fn


def attr_node(name):
    def fn(nt, inp):
        g = nt.nodes.new("ShaderNodeAttribute")
        g.attribute_name = name
        nt.links.new(g.outputs["Vector"], inp)
    return fn


def flow_field(body, A, W, names):
    """Per-vertex comb direction (object space): blend of per-bone hair directions."""
    P = rat_mesh.verts_np(body)
    N = rat_mesh.normals_np(body)
    B = bone_table(A)
    dirs = {}
    for n in names:
        h, t = np.asarray(B[n][0]), np.asarray(B[n][1])
        d = (t - h) / (np.linalg.norm(t - h) + 1e-9)
        if n in ("hips", "spine_01", "spine_02"):
            d = np.array([0, 0.55, -1.0])
        elif n in ("chest", "neck"):
            d = np.array([0, 0.35, -1.0])
        elif n in ("head",):
            d = np.array([0, 1.0, 0.10])
        elif n in ("jaw",):
            d = np.array([0, 0.8, -0.5])
        elif n.startswith(("thigh", "shin", "foot")):
            d = np.array([0, 0.25, -1.0])
        elif n.startswith("shoulder"):
            d = np.array([np.sign(h[0] + t[0]) * 0.3, 0.25, -1.0])
        elif n.startswith(("upper_arm", "forearm", "hand")):
            d = d + np.array([0, 0.25, -0.25])
        elif n.startswith(("brow", "whiskers", "nose")):
            d = np.array([np.sign(h[0] + 1e-9) * 0.6 if n != "nose" else 0, 1.0, 0.15])
        dirs[n] = d / np.linalg.norm(d)
    D = np.zeros_like(P)
    for j, n in enumerate(names):
        D += W[:, j:j + 1] * dirs.get(n, np.array([0, 0, -1.0]))
    # cheeks / face sides sweep back-and-down from the muzzle
    D -= N * np.einsum("ij,ij->i", D, N)[:, None]
    D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9
    return D


def compute_maps(body, A, W, names, size=2048):
    """Bake geometry to texels and derive the fur/colour masks (shared by all variants)."""
    pos = bake_emit(body, size, geo_node("Position"), "bk_pos")
    nrm = bake_emit(body, size, geo_node("Normal"), "bk_nrm")
    flo = bake_emit(body, size, attr_node("flow"), "bk_flow")
    # skin / tuck attributes into texels
    att = {}
    for k in ("tail_tube", "tuck_upper", "tuck_lower"):
        def fn(nt, inp, k=k):
            g = nt.nodes.new("ShaderNodeAttribute")
            g.attribute_name = k
            nt.links.new(g.outputs["Fac"], inp)
        att[k] = bake_emit(body, size, fn, "bk_" + k)[..., 0]
    ao = bake_emit(body, size, None, "bk_ao", bake_type="AO", samples=64)[..., 0]
    # tangent frame per texel (MikkTSpace via the TANGENT node, in object space)
    def tan_fn(nt, inp):
        g = nt.nodes.new("ShaderNodeTangent")
        g.direction_type = "UV_MAP"
        nt.links.new(g.outputs[0], inp)
    tng = bake_emit(body, size, tan_fn, "bk_tan")
    valid = pos[..., 3] > 0.5
    p, n, t = pos[..., :3], nrm[..., :3], tng[..., :3]
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    t = t - n * np.sum(t * n, -1, keepdims=True)
    t /= np.linalg.norm(t, axis=-1, keepdims=True) + 1e-9
    bt = np.cross(n, t)
    f = flo[..., :3]
    fx, fy = np.sum(f * t, -1), np.sum(f * bt, -1)
    fl = np.sqrt(fx * fx + fy * fy) + 1e-9
    fx, fy = fx / fl, fy / fl
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    ax = np.abs(x)
    ss = smoothstep
    # ---- skin (bare) mask
    wrist = A["hand.L"][0] - 0.002
    hand = ss(wrist - 0.003, wrist + 0.002, ax) * (z > 0.07)
    foot = ss(0.0125, 0.0075, z) * (ax > 0.008)
    tail = ss(0.2, 0.8, att["tail_tube"])
    lips = np.maximum(att["tuck_upper"], att["tuck_lower"])
    skin = np.clip(np.maximum.reduce([hand, foot, tail, lips]), 0, 1)
    # ---- regions
    head = ss(-0.004, 0.004, z - (0.1045 + 0.42 * (y + 0.010)))
    nose_tip = np.array(A["nose_tip"])
    dn = np.linalg.norm(p - nose_tip, axis=-1)
    muzzle = ss(0.026, 0.012, dn) * head
    eye = np.array(A["eye.L"])
    de = np.minimum(np.linalg.norm(p - eye, axis=-1), np.linalg.norm(p - eye * np.array([-1, 1, 1]), axis=-1))
    eyering = ss(0.0165, 0.0115, de) * head
    # dorsal (back/top) vs ventral (belly/chest/throat/chin)
    dors = np.clip(0.5 + 0.75 * (n[..., 1] * 0.75 + n[..., 2] * 0.45), 0, 1)
    belly_patch = ss(0.75, 0.1, np.sqrt((x / 0.020) ** 2 + ((z - 0.072) / 0.042) ** 2)) * ss(0.0, -0.4, n[..., 1])
    throat = ss(0.012, 0.0, -(z - (0.112 + 0.42 * (y + 0.01)))) * ss(0.2, -0.5, n[..., 2]) * (z > 0.095)
    ventral = np.clip(np.maximum(belly_patch, throat * 0.9) + (1 - dors) * 0.25, 0, 1)
    back = np.clip(dors * (1 - ventral), 0, 1)
    limb = (ax > 0.03) & (z > 0.07)
    # ---- fur length (0..1 of FUR_MAX)
    length = np.full(x.shape, 0.85)
    length = length + 0.15 * back
    length = np.where(head > 0.5, 0.55 + 0.25 * ss(0.03, 0.05, dn), length)
    length *= 1 - 0.8 * muzzle
    length *= 1 - 0.45 * eyering
    cheek = np.exp(-((ax - 0.0175) ** 2 / 0.006 ** 2 + (y + 0.017) ** 2 / 0.010 ** 2 + (z - 0.121) ** 2 / 0.008 ** 2))
    length = length + 0.55 * cheek  # fluffy cheek tufts
    scruff = np.exp(-((y - 0.012) ** 2 / 0.010 ** 2 + (z - 0.115) ** 2 / 0.012 ** 2)) * (ax < 0.02)
    length = length + 0.35 * scruff
    length = np.where(limb, length * (0.75 - 0.4 * ss(0.040, 0.054, ax)), length)
    length *= 1 - ss(0.0, 0.6, skin)
    length *= 1 - 0.6 * ss(0.016, 0.008, z)  # short at the ankles
    density = np.clip(0.75 + 0.25 * back - 0.25 * muzzle, 0, 1)
    clump = np.clip(0.55 + 0.35 * back + 0.4 * cheek + 0.3 * scruff - 0.4 * muzzle, 0, 1)
    lift = np.clip(0.15 + 0.6 * cheek + 0.4 * scruff, 0, 1)
    mark_light = np.clip(muzzle * 0.9 + cheek * 0.3, 0, 1)
    mark_dark = np.clip(eyering * 0.6 + ss(0.4, 0.95, n[..., 1]) * ss(0.06, 0.09, z) * (ax < 0.012) * 0.5, 0, 1)
    aoc = np.clip(ao, 0, 1)
    # RGB only: browsers premultiply PNG alpha, which would destroy data stored under A=0
    fa = np.stack([length, density, clump], -1)
    fb = np.stack([back, mark_light, mark_dark], -1)
    fc = np.stack([0.5 + 0.5 * fx, 0.5 + 0.5 * fy, lift], -1)
    fd = np.stack([skin, aoc, np.zeros_like(x)], -1)
    for arr in (fa, fb, fc, fd):
        arr[~valid] = 0
    fd[~valid, 0] = 1
    save_png(np.clip(fa, 0, 1), os.path.join(TEX, "fur_a.png"))
    save_png(np.clip(fb, 0, 1), os.path.join(TEX, "fur_b.png"))
    save_png(np.clip(fc, 0, 1), os.path.join(TEX, "fur_flow.png"))
    save_png(np.clip(fd, 0, 1), os.path.join(TEX, "fur_skin.png"))
    log("maps baked")


def save_png(img, path):
    """img float (H,W,C) 0..1 -> PNG via Blender image API."""
    h, w, c = img.shape
    if c == 3:
        img = np.concatenate([img, np.ones((h, w, 1))], -1)
    im = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    im.pixels.foreach_set(np.clip(img[::-1], 0, 1).astype(np.float32).ravel())
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def main():
    stage = arg("--stage", "all")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    A = rat_sdf.anatomy("chef")
    if stage in ("all", "body"):
        body = build_body("chef")
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BUILD, "rat_body.blend"))
    else:
        bpy.ops.wm.open_mainfile(filepath=os.path.join(BUILD, "rat_body.blend"))
        body = bpy.data.objects["body"]
    rig = build_armature(A)
    skin_body(body, rig, A)
    _, ex = rat_sdf.build_ops("chef")
    unwrap_body(body)
    W, names = body_weights(body, rig)
    D = flow_field(body, A, W, names)
    a = body.data.attributes.new("flow", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", D.astype(np.float32).ravel())
    if arg("--maps", "1") == "1":
        compute_maps(body, A, W, names)
    parts = build_parts(rig, A, ex)
    if body.data.attributes.get("flow"):
        fl = np.zeros(len(body.data.vertices) * 3, np.float32)
        body.data.attributes["flow"].data.foreach_get("vector", fl)
        a = body.data.attributes.new("_flow", "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", fl)
    for k in ("tail_tube", "lip_upper", "lip_lower", "tuck_upper", "tuck_lower", "flow"):
        if body.data.attributes.get(k):
            body.data.attributes.remove(body.data.attributes[k])
    body.data.materials.append(material("FUR_body", (0.36, 0.40, 0.44, 1), rough=0.8))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BUILD, "rat_rig.blend"))
    deselect()
    for o in [body, rig] + parts:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=arg("--out", os.path.join(BUILD, "rat_rig.glb")), use_selection=True, export_skins=True, export_morph=True, export_tangents=True, export_attributes=True, export_morph_normal=True)


main()
