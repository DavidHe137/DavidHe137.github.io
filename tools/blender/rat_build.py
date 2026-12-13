"""Rat character build (character track).

    blender -b -P tools/blender/rat_build.py -- [--stage all|body|rig|parts|export] [--out assets/build/rat.glb]

Stages checkpoint to assets/build/rat_<stage>.blend so later stages can be
iterated on quickly. Everything is generated from rat_sdf.py; nothing is hand
edited.
"""
import os
import sys

sys.dont_write_bytecode = True
import time
import math
import json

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


def path_exists(bm, cand, curve, P):
    start = min(cand, key=lambda i: np.linalg.norm(P[i] - curve[0]))
    goal = min(cand, key=lambda i: np.linalg.norm(P[i] - curve[-1]))
    seen, st = {start}, [start]
    while st:
        i = st.pop()
        if i == goal:
            return True
        for e in bm.verts[i].link_edges:
            j = e.other_vert(bm.verts[i]).index
            if j in cand and j not in seen:
                seen.add(j)
                st.append(j)
    return False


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
    for band in (0.0022, 0.0032, 0.0045, 0.0065):
        cand = set(np.nonzero(dc < band)[0].tolist())
        if len(cand) > 4 and path_exists(bm, cand, curve, P):
            break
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


def build_body(variant="chef", target_faces=15000, n_around=16, ring_step=(0.0005, 0.0016), mouth=True, name="body"):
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
    v, q = rat_mesh.mesh_sdf(fs, (-0.07, -0.105, -0.002), (0.07, 0.10, 0.095), 0.00035, log=log)
    ob = rat_mesh.bl_mesh(name, v * 100, q)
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
    ring_s = [s_cut + 0.0012]
    while ring_s[-1] < tarc[-1] - 1e-6:
        r_here = np.interp(ring_s[-1], tarc, trad)
        ring_s.append(min(tarc[-1], ring_s[-1] + float(np.clip(r_here * 0.5 * ring_step[1] / 0.0016, ring_step[0], ring_step[1]))))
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
    upper, lower, utuck, ltuck = split_mouth(bm, ex["lip"]) if mouth else ([], [], [], [])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    tags = {"tail_tube": tube_set, "lip_upper": set(upper), "lip_lower": set(lower), "tuck_upper": set(utuck), "tuck_lower": set(ltuck)}
    tag_idx = {k: np.array([v.index for v in vs], dtype=int) for k, vs in tags.items()}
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
    # quadruped IK targets (non-deform, children of root) at the rest contacts
    for s, S in ((1, ".L"), (-1, ".R")):
        M = lambda p: V((s * p[0], p[1], p[2]))
        hp = M(A["hand.L"]) * V((1, 1, 0)) + V((0, 0, 0.0005))
        B["ik_hand" + S] = (hp, hp + V((0, -0.01, 0)), "root", False)
        fp = M(A["foot.L"]) * V((1, 1, 0)) + V((0, 0, 0.0005))
        B["ik_foot" + S] = (fp, fp + V((0, -0.01, 0)), "root", False)
    # v1 face bones kept as non-deform aliases for one milestone (SPEC §21)
    for n in list(B):
        if n.startswith(("lid_upper", "lid_lower", "brow")):
            h, t, par, _ = B[n]
            B[n] = (h, t, par, False)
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
    in_tail = (seg_d < tail_r * 1.6 + 0.0015) & (P[:, 1] > 0.05)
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
    hplane = -(P[:, 1] + 0.041) - 0.15 * (P[:, 2] - 0.045)
    head_mask = smoothstep(-0.0045, 0.0035, hplane)
    # jaw: everything below the lip line in front of the hinge, hard split at the lips
    lip = rat_sdf.catmull(rat_sdf.build_ops("chef")[1]["lip"], 120)
    k = np.argmin(np.linalg.norm(P[:, None, :2] - lip[None, :, :2], axis=2), axis=1)
    side = P[:, 2] - lip[k, 2]
    below = smoothstep(0.0006, -0.0016, side)
    front = smoothstep(jaw_h[1] + 0.004, jaw_h[1] - 0.006, P[:, 1])
    jaw_w = below * front * head_mask * smoothstep(0.012, 0.008, np.abs(P[:, 0]))
    att = lambda n: attr_np(body, n) > 0.5
    fixed = att("lip_upper") | att("tuck_upper") | att("lip_lower") | att("tuck_lower")
    jaw_w[att("lip_upper") | att("tuck_upper")] = 0
    jaw_w[att("lip_lower") | att("tuck_lower")] = 1
    jaw_w = laplace_smooth(body, jaw_w, 6, fixed)
    nose_tip = np.array(A["nose_tip"])
    nose_w = np.exp(-(np.linalg.norm(P - nose_tip, axis=1) / 0.0055) ** 2) * (1 - jaw_w)
    face = {}
    face["jaw"] = jaw_w
    face["nose"] = nose_w * 0.8
    for s, S in ((1, ".L"), (-1, ".R")):
        wpos = np.array(A["whiskers.L"]) * np.array([s, 1, 1])
        face["whiskers" + S] = np.exp(-(np.linalg.norm(P - wpos, axis=1) / 0.0035) ** 2) * 0.6 * (1 - jaw_w)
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
    """v2 parts: bead eyes, ears, nose, whiskers, small mouth bag."""
    er = ex["eye_r"]
    objs = []
    m_eye = material("EYE_bead", (0.01, 0.01, 0.012, 1), rough=0.08, coat=1.0)
    m_nose = material("SKIN_nose", (0.85, 0.45, 0.43, 1), rough=0.3, coat=0.6)
    m_ear = material("SKIN_ear", (0.85, 0.55, 0.55, 1), rough=0.55)
    m_mouth = material("SKIN_mouth", (0.30, 0.06, 0.07, 1), rough=0.5)
    m_wh = material("SKIN_whisker", (0.85, 0.85, 0.85, 1), rough=0.35)
    for side in (1, -1):
        S = ".L" if side > 0 else ".R"
        c = np.array(A["eye.L"]) * np.array([side, 1, 1])
        V, F, pol = rat_parts.lathe([(er * math.sin(t), er * math.cos(t)) for t in np.linspace(0.001, math.pi - 0.001, 9)], 14, c, (side * 0.48, -0.87, 0.09), (0, 0, 1))
        eye = rat_parts.Part("eye" + S, V, F, np.zeros((len(V), 2)), bone="eye" + S, material="EYE_bead")
        sq = c + (V - c) * np.array([1.08, 1.08, 0.12])  # blink: quick vertical squash of the bead
        eye.shape_keys["blink" + ("_L" if side > 0 else "_R")] = sq
        objs.append(part_object(eye, rig, m_eye))
        ear = rat_parts.make_ear(A, side, scale=0.74, nr=3, nphi=12)
        ob = part_object(ear, rig, m_ear)
        a_ = ob.data.attributes.new("_ear_inner", "FLOAT", "POINT")
        a_.data.foreach_set("value", ear.inner.astype(np.float32))
        objs.append(ob)
        objs.append(part_object(rat_parts.make_whiskers(A, side, n=4), rig, m_wh))
    nc = ex["nose_c"]
    gem = rat_sdf.Ell(nc + np.array([0, 0.0004, 0]), (0.0029, 0.0024, 0.0023), rot=(-15, 0, 0))
    nf = lambda p, cull=None: gem(p)
    V, Fc = sdf_part("nose", nf, nc - 0.006, nc + 0.006, 0.00008, 60)
    nose = rat_parts.Part("nose", V, Fc, None, bone="nose", material="SKIN_nose")
    nose.shape_keys["nose_twitch"] = nc + (V - nc) * np.array([1.05, 1.0, 1.03]) + np.array([0, 0.0002, 0.0007])
    nose.shape_keys["sniff"] = nc + (V - nc) * np.array([1.08, 1.0, 1.05]) + np.array([0, 0.0003, 0.0004])
    objs.append(part_object(nose, rig, m_nose))
    lip = ex["lip"]
    lc = lip[len(lip) // 2]
    body_f, _, _ = rat_sdf.sdf("chef", detail=False)
    bc = lc + np.array([0, 0.0055, 0.0])
    bag = rat_sdf.Ell(bc, (0.0040, 0.0065, 0.0026))
    V, Fc = sdf_part("mouth", lambda p, cull=None: bag(p), bc - 0.01, bc + 0.01, 0.0002, 600)
    for _ in range(6):
        d = body_f(V)
        out = d > -0.0004
        V[out] = bc + (V[out] - bc) * 0.92
    jaw_side = np.clip((bc[2] + 0.0006 - V[:, 2]) / 0.0012, 0, 1)
    objs.append(part_object(rat_parts.Part("mouth", V, Fc, None, weights={"head": 1 - jaw_side, "jaw": jaw_side}), rig, m_mouth))
    for ob in objs:
        activate(ob)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        if not ob.name.startswith(("mouth", "whisk")):
            bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
    return objs


def lowpoly_weights(ob, names):
    W = np.zeros((len(ob.data.vertices), len(names)))
    col = {n: i for i, n in enumerate(names)}
    gi = {vg.index: col.get(vg.name) for vg in ob.vertex_groups}
    for v in ob.data.vertices:
        for g in v.groups:
            j = gi.get(g.group)
            if j is not None:
                W[v.index, j] = g.weight
    return W


def coat_masks(p, n, tail, A):
    """Coat-region masks (same rules as the baked fur maps) for arbitrary points/normals (N,3)."""
    ss = smoothstep
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    ax = np.abs(x)
    paw = ss(0.0105, 0.0070, z) * (y < -0.012) * (ax > 0.007)
    foot = ss(0.0090, 0.0060, z) * (y > -0.005) * (ax > 0.008)
    skin = np.clip(np.maximum.reduce([paw, foot, ss(0.2, 0.8, tail)]), 0, 1)
    nose_tip = np.array(A["nose_tip"])
    dn = np.linalg.norm(p - nose_tip, axis=-1)
    muzzle = ss(0.018, 0.007, dn)
    dors = np.clip(0.5 + 0.9 * n[..., 2] + 0.25 * ss(0.030, 0.050, z), 0, 1)
    belly = np.clip(ss(0.1, -0.5, n[..., 2]) + ss(0.022, 0.012, z) * 0.5, 0, 1)
    back = np.clip(dors * (1 - belly), 0, 1)
    edge_y = -0.012 + 0.010 * ss(0.02, 0.07, z) - 0.006 * belly
    hood = ss(edge_y + 0.002, edge_y - 0.004, y)
    hood *= np.maximum(ss(0.018, 0.028, z), ss(0.009, 0.005, ax))   # keep the front legs light (no "stockings")
    stripe = ss(0.0062, 0.0032, ax) * ss(0.2, 0.6, n[..., 2]) * ss(0.07, 0.055, y)
    chin = ss(0.016, 0.008, np.linalg.norm(p - np.array(A["jaw_tip"]), axis=-1)) * ss(0.2, -0.4, n[..., 2])
    light = np.clip(muzzle * 0.8 + belly * 0.4 + chin, 0, 1)
    eye = np.array(A["eye.L"])
    de = np.minimum(np.linalg.norm(p - eye, axis=-1), np.linalg.norm(p - eye * np.array([-1, 1, 1]), axis=-1))
    eyering = ss(0.0058, 0.0040, de)
    return dict(back=back, light=light, hood=hood, stripe=stripe, skin=skin, eyering=eyering)


def build_lowpoly(A, hi_body, W, names, rig, tris=760):
    """Look (c): adaptive collapse-decimation of the skinned hi body (thin limbs keep their detail,
    big round forms become big planes; weights, uv and attributes are interpolated by the modifier).
    Faces are then split for flat shading; every corner keeps its vertex's coat masks and smooth
    normal, so the shader can threshold the interpolated masks into clean marking edges."""
    lp = hi_body.copy()
    lp.data = hi_body.data.copy()
    lp.name = lp.data.name = "body_lowpoly"
    bpy.context.scene.collection.objects.link(lp)
    activate(lp)
    if lp.data.shape_keys:
        bpy.ops.object.shape_key_remove(all=True)
    for m in list(lp.modifiers):
        lp.modifiers.remove(m)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.quads_convert_to_tris()
    bpy.ops.object.mode_set(mode="OBJECT")
    mod = lp.modifiers.new("dec", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = tris / len(lp.data.polygons)
    mod.use_symmetry = True
    mod.symmetry_axis = "X"
    bpy.ops.object.modifier_apply(modifier="dec")
    # snap the decimated vertices back onto the sculpt: facets become chords *inside* the true surface,
    # so the bead eyes and the nose stand proud instead of being swallowed by bulging facets
    f_chef, _, _ = rat_sdf.sdf("chef", detail=False)
    Vd = rat_mesh.verts_np(lp)
    tube = attr_np(lp, "tail_tube") > 0.5
    Vd[~tube] = rat_mesh.project_to_sdf(Vd[~tube], f_chef, iters=6)
    rat_mesh.set_verts(lp, Vd)
    bm = bmesh.new()
    bm.from_mesh(lp.data)
    bm.normal_update()
    P0 = np.array([v.co for v in bm.verts])
    N0 = np.array([v.normal for v in bm.verts])
    tail_l = bm.verts.layers.float.get("tail_tube")
    T0 = np.array([v[tail_l] if tail_l else 0.0 for v in bm.verts])
    orig = bm.verts.layers.int.new("orig")
    for v in bm.verts:
        v[orig] = v.index
    bmesh.ops.split_edges(bm, edges=bm.edges[:])
    bm.verts.ensure_lookup_table()
    oi = np.array([v[orig] for v in bm.verts])
    fc = np.zeros((len(bm.verts), 3))
    for f in bm.faces:
        c = np.array(f.calc_center_median())
        for v in f.verts:
            fc[v.index] = c
    bm.verts.layers.int.remove(orig)
    bm.to_mesh(lp.data)
    bm.free()
    nv = len(lp.data.vertices)
    m = coat_masks(P0, N0, T0, A)
    mk = lambda k: m[k][oi]
    for nm, arr in (("_coata", np.stack([mk("back"), mk("light"), mk("hood")], -1)), ("_coatb", np.stack([mk("stripe"), mk("skin"), mk("eyering")], -1)), ("_fc", fc), ("_sn", N0[oi])):
        a_ = lp.data.attributes.new(nm, "FLOAT_VECTOR", "POINT")
        a_.data.foreach_set("vector", arr.astype(np.float32).ravel())
    mod = lp.modifiers.new("rig", "ARMATURE")
    mod.object = rig
    lp.data.polygons.foreach_set("use_smooth", np.zeros(len(lp.data.polygons), bool))
    lp.data.materials.clear()
    lp.data.materials.append(material("FUR_lowpoly", (0.36, 0.40, 0.44, 1), rough=0.8))
    log("lowpoly tris", len(lp.data.polygons), "verts", nv)
    return lp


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
        if n in ("hips", "spine_01", "spine_02", "chest", "neck"):
            d = np.array([0, 1.0, -0.25])
        elif n in ("head",):
            d = np.array([0, 1.0, 0.05])
        elif n in ("jaw",):
            d = np.array([0, 1.0, -0.3])
        elif n.startswith(("thigh", "shin", "foot", "upper_arm", "forearm", "hand", "shoulder")):
            d = np.array([0, 0.3, -1.0])
        elif n.startswith(("whiskers", "nose")):
            d = np.array([0, 1.0, 0.1])
        dirs[n] = d / np.linalg.norm(d)
    D = np.zeros_like(P)
    for j, n in enumerate(names):
        D += W[:, j:j + 1] * dirs.get(n, np.array([0, 0, -1.0]))
    side = np.clip(np.abs(N[:, 0]) - 0.3, 0, 1)[:, None]
    D = D + side * np.array([0, 0.2, -0.8])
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
    # ---- skin (bare) mask: paws, feet, tail, lips
    paw = ss(0.0105, 0.0070, z) * (y < -0.012) * (ax > 0.007)
    foot = ss(0.0090, 0.0060, z) * (y > -0.005) * (ax > 0.008)
    tail = ss(0.2, 0.8, att["tail_tube"])
    lips = np.maximum(att["tuck_upper"], att["tuck_lower"])
    skin = np.clip(np.maximum.reduce([paw, foot, tail, lips]), 0, 1)
    # ---- regions for coats
    head = ss(-0.004, 0.004, -(y + 0.041) - 0.15 * (z - 0.045))
    nose_tip = np.array(A["nose_tip"])
    dn = np.linalg.norm(p - nose_tip, axis=-1)
    muzzle = ss(0.020, 0.008, dn)
    dors = np.clip(0.5 + 0.9 * n[..., 2] + 0.25 * ss(0.030, 0.050, z), 0, 1)   # top vs belly
    belly = np.clip(ss(0.1, -0.5, n[..., 2]) + ss(0.022, 0.012, z) * 0.5, 0, 1)
    back = np.clip(dors * (1 - belly), 0, 1)
    # hood: head, neck and shoulders; the edge sweeps back over the shoulders and is a little ragged
    edge_y = -0.012 + 0.010 * ss(0.02, 0.07, z) - 0.006 * belly
    hood = ss(edge_y + 0.002, edge_y - 0.004, y)
    hood *= np.maximum(ss(0.018, 0.028, z), ss(0.009, 0.005, ax))
    stripe = ss(0.0062 + 0.001 * np.sin(y * 400), 0.0032, ax) * ss(0.2, 0.6, n[..., 2]) * ss(0.07, 0.055, y)
    limb = (z < 0.022) & (ax > 0.010)
    # ---- fur length (0..1 of FUR_MAX): short, clean coat; short face so the beads read
    length = np.full(x.shape, 0.9) + 0.1 * back
    length = np.where(head > 0.5, 0.6 + 0.2 * ss(0.025, 0.045, dn), length)
    length *= 1 - 0.75 * muzzle
    eye = np.array(A["eye.L"])
    de = np.minimum(np.linalg.norm(p - eye, axis=-1), np.linalg.norm(p - eye * np.array([-1, 1, 1]), axis=-1))
    length *= ss(0.0030, 0.0065, de)
    length = np.where(limb, length * 0.55, length)
    length *= 1 - ss(0.0, 0.6, skin)
    density = np.clip(0.8 + 0.2 * back - 0.25 * muzzle, 0, 1)
    clump = np.clip(0.35 + 0.25 * back - 0.3 * muzzle, 0, 1)
    lift = np.clip(0.1 + 0.2 * head * (1 - muzzle), 0, 1)
    mark_light = np.clip(muzzle * 0.8 + belly * 0.4, 0, 1)
    mark_dark = np.clip(hood, 0, 1)
    aoc = np.clip(ao, 0, 1)
    # RGB only: browsers premultiply PNG alpha, which would destroy data stored under A=0
    fa = np.stack([length, density, clump], -1)
    fb = np.stack([back, mark_light, mark_dark], -1)
    fc = np.stack([0.5 + 0.5 * fx, 0.5 + 0.5 * fy, lift], -1)
    fd = np.stack([skin, aoc, stripe], -1)
    for arr in (fa, fb, fc, fd):
        arr[~valid] = 0
    fd[~valid, 0] = 1
    save_png(np.clip(fa, 0, 1), os.path.join(TEX, "fur_a.png"))
    save_png(np.clip(fb, 0, 1), os.path.join(TEX, "fur_b.png"))
    save_png(np.clip(fc, 0, 1), os.path.join(TEX, "fur_flow.png"))
    save_png(np.clip(fd, 0, 1), os.path.join(TEX, "fur_skin.png"))
    log("maps baked")


# =========================================================================== shape keys + variants


def gauss(P, c, r):
    return np.exp(-np.sum((P - np.asarray(c)) ** 2, axis=1) / (r * r))


def rotate_pts(P, c, axis, ang):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    q = P - c
    cs, sn = math.cos(ang), math.sin(ang)
    return c + q * cs + np.cross(axis, q) * sn + np.outer(q @ axis, axis) * (1 - cs)


def expression_keys(body, A, ex, W, names):
    """v2: expression lives in body language; the face keeps only small keys."""
    P = rat_mesh.verts_np(body)
    col = {n: i for i, n in enumerate(names)}
    nc = ex["nose_c"]
    K = {}
    jw = W[:, col["jaw"]]
    opened = rotate_pts(P, np.array(A["jaw"]), (1, 0, 0), math.radians(-14))
    K["mouth_open"] = P + (opened - P) * jw[:, None]
    tw = gauss(P, nc, 0.0060)[:, None]
    K["nose_twitch"] = P + tw * np.array([0, 0.0002, 0.0007])
    d = gauss(P, nc, 0.0070)[:, None] * np.array([0, 0.0004, 0.0006])
    for s_ in (1, -1):
        d += gauss(P, np.array(A["whiskers.L"]) * np.array([s_, 1, 1]), 0.0035)[:, None] * np.array([s_ * 0.0002, -0.0003, 0.0005])
    K["sniff"] = P + d
    return K


def snout_warp(P, variant):
    """Smooth space warp carrying the muzzle (and everything on it) with the variant's snout offset."""
    prm = rat_sdf.params(variant)
    off = rat_sdf.snout_offset(prm.get("snout", 1.0), prm.get("snout_droop", 0.0))
    nose = np.array(rat_sdf.anatomy("chef")["nose_tip"])
    t = smoothstep(-0.060, nose[1], P[:, 1]) * smoothstep(0.024, 0.016, np.abs(P[:, 0]))
    return P + t[:, None] * off


def variant_deltas(body, variant):
    """Warp the base body by the snout change, then project onto the variant's sculpt."""
    P0 = rat_mesh.verts_np(body)
    P = snout_warp(P0, variant)
    f, ops, ex = rat_sdf.sdf(variant, detail=False)
    tube = attr_np(body, "tail_tube") > 0.5
    tuck = (attr_np(body, "tuck_upper") > 0.5) | (attr_np(body, "tuck_lower") > 0.5)
    surf = ~(tube | tuck)
    Q = P.copy()
    Q[surf] = rat_mesh.project_to_sdf(P[surf], f, iters=8, step_max=0.006)
    D = Q - P
    # tucked lips follow their nearest surface vertex
    from mathutils import kdtree
    kd = kdtree.KDTree(int(surf.sum()))
    idx = np.nonzero(surf)[0]
    for k, i in enumerate(idx):
        kd.insert(P[i], k)
    kd.balance()
    for i in np.nonzero(tuck)[0]:
        _, k, _ = kd.find(P[i])
        D[i] = D[idx[k]]
    D = np.stack([laplace_smooth(body, D[:, c], 2) for c in range(3)], -1)
    D[tube] = 0
    return D + (P - P0), ex


def transfer_deltas(body_P, body_D, pts, k=6):
    from mathutils import kdtree
    kd = kdtree.KDTree(len(body_P))
    for i, p in enumerate(body_P):
        kd.insert(p, i)
    kd.balance()
    out = np.zeros_like(pts)
    for j, p in enumerate(pts):
        nn = kd.find_n(p, k)
        w = np.array([1.0 / (d + 1e-5) for (_, _, d) in nn])
        out[j] = sum(wi * body_D[i] for wi, (_, i, _) in zip(w, nn)) / w.sum()
    return out


def add_key(ob, name, V):
    if ob.data.shape_keys is None:
        ob.shape_key_add(name="Basis")
    sk = ob.shape_key_add(name=name)
    sk.data.foreach_set("co", np.asarray(V, np.float32).ravel())


def build_variants(body, parts, A, rig=None, W=None, names=None):
    P = rat_mesh.verts_np(body)
    acc = build_accessories(rig, body, W, names, A, "chef", np.zeros_like(P)) if rig else []
    base_ex = rat_sdf.build_ops("chef")[1]
    er0 = base_ex["eye_r"]
    for v in rat_sdf.VARIANTS:
        if v == "chef":
            continue
        D, ex = variant_deltas(body, v)
        prm = rat_sdf.params(v)
        add_key(body, "var_" + v, P + D)
        for ob in parts:
            V = rat_mesh.verts_np(ob)
            n = ob.name
            if n.startswith(("eye", "cornea", "lid_")):
                s = 1 if n.endswith(".L") else -1
                c = np.array(A["eye.L"]) * np.array([s, 1, 1])
                dc = transfer_deltas(P, D, c[None], 10)[0]
                V2 = c + dc + (V - c) * prm.get("eye", 1.0)
            elif n.startswith("ear"):
                s = 1 if n.endswith(".L") else -1
                c = np.array(A["ear.L"]) * np.array([s, 1, 1])
                dc = transfer_deltas(P, D, c[None], 10)[0]
                V2 = c + dc + (V - c) * prm.get("ear", 1.0)
            elif n.startswith("whiskers"):
                sgn = 1 if n.endswith(".L") else -1
                pad = np.array(A["whiskers.L"]) * np.array([sgn, 1, 1])
                V2 = V + (snout_warp(pad[None], v)[0] - pad) + transfer_deltas(P, D, pad[None], 8)[0] * 0.5
            elif n in ("nose", "teeth_upper", "teeth_lower", "mouth", "tongue"):
                V2 = snout_warp(V, v)
                if n == "nose":
                    V2 = V + (ex["nose_c"] - base_ex["nose_c"])
            elif n.startswith("acc_"):
                continue
            elif n == "body_lowpoly":
                Dl, _ = variant_deltas(ob, v)
                V2 = V + Dl
            else:
                V2 = V + transfer_deltas(P, D, V)
            add_key(ob, "var_" + v, V2)
        log("variant", v, "max delta %.4f" % np.abs(D).max())
        if rig:
            acc += build_accessories(rig, body, W, names, A, v, D)
    return acc


# =========================================================================== accessories


def nn_weights(body, W, names, Pv, pts, k=4):
    """Skin weights for accessory verts copied from the nearest body verts (variant space)."""
    from mathutils import kdtree
    kd = kdtree.KDTree(len(Pv))
    for i, p in enumerate(Pv):
        kd.insert(p, i)
    kd.balance()
    out = np.zeros((len(pts), W.shape[1]))
    for j, p in enumerate(pts):
        nn = kd.find_n(p, k)
        w = np.array([1.0 / (d + 1e-4) for (_, _, d) in nn])
        out[j] = sum(wi * W[i] for wi, (_, i, _) in zip(w, nn)) / w.sum()
    out[out < 0.02] = 0
    out /= out.sum(1, keepdims=True)
    return {names[c]: out[:, c] for c in range(W.shape[1]) if out[:, c].max() > 0}


def to_gltf(p):
    return [float(p[0]), float(p[2]), float(-p[1])]


def build_accessories(rig, body, W, names, A, variant, D):
    if True:  # v2 (SPEC §20b): accessories are optional and minimal; rebuilt after the look is picked
        return []
    f, ops, ex = rat_sdf.sdf(variant, detail=False)
    Pv = rat_mesh.verts_np(body) + D
    objs = []
    rp = rat_parts
    if variant == "chef":
        # tiny linen neckerchief: band around the neck + a flap on the chest + knot
        c = np.array([0, 0.0010, 0.1035])
        nrm = rp._norm((0, -0.42, 1))
        nb = 72
        e1 = rp._norm(np.array([0, -1.0, 0]) - nrm * (np.array([0, -1.0, 0]) @ nrm))
        e2 = np.cross(nrm, e1)
        rows = 4
        R = np.zeros((nb, rows))
        for i in range(nb):
            a = 2 * math.pi * i / nb
            d = math.cos(a) * e1 + math.sin(a) * e2
            for r in range(rows):
                o = c + nrm * ((r / (rows - 1) - 0.5) * 0.0058)
                R[i, r] = min(rp.surface_radius(f, o, d, 0.03), 0.0215)
        for _ in range(6):
            R = 0.5 * R + 0.25 * (np.roll(R, 1, 0) + np.roll(R, -1, 0))
        V, OUT = [], []
        for i in range(nb):
            a = 2 * math.pi * i / nb
            d = math.cos(a) * e1 + math.sin(a) * e2
            for r in range(rows):
                o = c + nrm * ((r / (rows - 1) - 0.5) * 0.0058)
                ripple = 0.00025 * math.sin(a * 9 + r)
                V.append(o + d * (R[i, r] + 0.0010 + ripple))
                OUT.append(d)
        V, OUT = np.array(V), np.array(OUT)
        bandV, bandF = rp.shell_from_grid(V, nb, rows, True, 0.0004, OUT)
        uvb = np.array([(i / nb, r / (rows - 1)) for i in range(nb) for r in range(rows)] * 2) * np.array([4.0, 0.35])
        # flap: a soft triangle down the chest, following the body
        top = c + e1 * (R[0, 0] + 0.001) - nrm * 0.0029
        fv, fo, fuv = [], [], []
        nu, nv = 11, 9
        for j in range(nv):
            t = j / (nv - 1)
            wdt = 0.0085 * (1 - t) ** 0.9 + 0.0004
            z = top[2] - t * 0.0130
            for i in range(nu):
                u = i / (nu - 1) * 2 - 1
                x = u * wdt
                o = np.array([x, 0.004, z])
                d = np.array([0, -1.0, 0.0])
                tt = rp.surface_radius(f, o, d, 0.05)
                drape = 0.0006 * math.sin(u * 3.1 + t * 2) * t
                fv.append(o + d * (tt + 0.0011 + 0.0006 * t + drape))
                fo.append(d)
                fuv.append((u * 0.6, t * 0.8))
        flapV, flapF = rp.shell_from_grid(np.array(fv), nv, nu, False, 0.0004, np.array(fo))
        knotc = top + np.array([0.0050, -0.0012, 0.0004])
        kf = lambda p, cull=None: rat_sdf.Ell(knotc, (0.0032, 0.0019, 0.0024))(p) + 0.00006 * np.sin(p[:, 0] * 4000) * np.sin(p[:, 2] * 3000)
        kV, kF = sdf_part("knot", kf, knotc - 0.006, knotc + 0.006, 0.00012, 500)
        allV = np.vstack([bandV, flapV, kV])
        n1, n2 = len(bandV), len(flapV)
        allF = [tuple(x) for x in bandF] + [tuple(i + n1 for i in x) for x in flapF] + [tuple(i + n1 + n2 for i in x) for x in kF]
        uv = np.vstack([uvb, np.array(fuv * 2) + np.array([0, 0.5]), np.zeros((len(kV), 2)) + 0.5])
        part = rat_parts.Part("acc_chef_neckerchief", allV, allF, uv, weights=nn_weights(body, W, names, Pv, allV))
        ob = part_object(part, rig, material("CLOTH_linen", (0.86, 0.82, 0.74, 1), rough=0.9))
        cut = [[*to_gltf(c), 0.030, 0.012, 0.030], [*to_gltf(top + np.array([0, 0, -0.010])), 0.014, 0.014, 0.010]]
        ob["fur_cutters"] = json.dumps(cut)
        ob["variant"] = "chef"
        objs.append(ob)
    if variant == "chopper":
        # red bandana tied round the crown, knot and tails at the back
        c = np.array([0, -0.0010, 0.1440])
        nrm = rp._norm((0, 0.40, 1))
        e1 = rp._norm(np.array([0, -1.0, 0]) - nrm * (np.array([0, -1.0, 0]) @ nrm))
        e2 = np.cross(nrm, e1)
        nb, rows = 80, 5
        V, OUT, UV = [], [], []
        for i in range(nb):
            a = 2 * math.pi * i / nb
            d = math.cos(a) * e1 + math.sin(a) * e2
            front = max(0.0, math.cos(a))
            wdt = 0.0068 + 0.0030 * front
            for r in range(rows):
                o = c + nrm * ((r / (rows - 1) - 0.5) * wdt + 0.0022 * front)
                t = rp.surface_radius(f, o, d, 0.05)
                V.append(o + d * (t + 0.0014))
                OUT.append(d)
                UV.append((i / nb * 6.0, r / (rows - 1) * 0.5))
        bV, bF = rp.shell_from_grid(np.array(V), nb, rows, True, 0.00045, np.array(OUT))
        back = c - e1 * (rp.surface_radius(f, c, -e1, 0.05) + 0.0012)
        kf = lambda p, cull=None: rat_sdf.smin(rat_sdf.Ell(back + np.array([0, 0.0012, 0]), (0.0034, 0.0022, 0.0026))(p), rat_sdf.Ell(back + np.array([0, 0.0018, 0]), (0.0020, 0.0016, 0.0035))(p), 0.001)
        kV, kF = sdf_part("bknot", kf, back - 0.007, back + 0.007, 0.00012, 600)
        tails = []
        for s in (1, -1):
            pts = [back + np.array([s * 0.0015, 0.0025, -0.001]) + np.array([s * 0.0018 * t, 0.0035 * t, -0.012 * t - 0.002 * t * t]) for t in np.linspace(0, 1, 8)]
            tv, tf, tuv = [], [], []
            for k, p0 in enumerate(pts):
                w = 0.0028 * (1 - 0.4 * k / 7)
                for side in (-1, 1):
                    tv.append(p0 + np.array([side * w * 0.5, 0.0, 0.0]))
            nt = len(pts)
            tV = np.array(tv)
            sV, sF = rp.shell_from_grid(tV, nt, 2, False, 0.0004, np.tile([0, 1.0, 0], (len(tV), 1)))
            tails.append((sV, sF))
        allV, allF, offs = [bV, kV], [list(map(tuple, bF)), list(map(tuple, kF))], [0, len(bV)]
        o = len(bV) + len(kV)
        for sV, sF in tails:
            allV.append(sV)
            allF.append([tuple(i + o for i in x) for x in sF])
            o += len(sV)
        allF[1] = [tuple(i + len(bV) for i in x) for x in allF[1]]
        VV = np.vstack(allV)
        FF = [x for fs in allF for x in fs]
        uv = np.zeros((len(VV), 2))
        uv[: len(UV) * 2] = np.array(UV * 2)
        part = rat_parts.Part("acc_chopper_bandana", VV, FF, uv, weights={"head": np.ones(len(VV))})
        ob = part_object(part, rig, material("CLOTH_bandana", (0.62, 0.06, 0.05, 1), rough=0.85))
        ob["fur_cutters"] = json.dumps([[*to_gltf(c), 0.036, 0.013, 0.036]])
        ob["variant"] = "chopper"
        objs.append(ob)
    if variant == "reader":
        er = ex["eye_r"]
        rings, lens = [], []
        pts_all, faces_all = [], []

        def add(Vx, Fx):
            o = sum(len(v) for v in pts_all)
            pts_all.append(Vx)
            faces_all.extend(tuple(i + o for i in fc) for fc in Fx)

        inner, outer = {}, {}
        for s in (1, -1):
            e, F, U, X = rat_parts.eye_frame(A, s)
            cc = e + F * (er + 0.0030) + np.array([0, 0, -0.0016])
            Rr = 0.0054
            tV, tF = rp.torus(cc, F, Rr, 0.00024, 48, 8)
            add(tV, tF)
            side = rp._norm(np.cross(F, [0, 0, 1.0])) * -s
            inner[s] = cc - side * Rr * s * -1
            outer[s] = cc + side * Rr * s * -1
            lens.append((cc, F, Rr))
        # bridge over the muzzle
        a, b = inner[1], inner[-1]
        brid = []
        for t in np.linspace(0, 1, 12):
            p = a * (1 - t) + b * t
            o = np.array([0, p[1], p[2] - 0.004])
            h = rp.surface_radius(f, o, np.array([0, 0, 1.0]), 0.03)
            z = max(p[2], o[2] + h + 0.0010) + 0.0008 * math.sin(math.pi * t)
            brid.append(np.array([p[0], p[1], z]))
        tV, tF = rp.tube(brid, 0.00022, 6)
        add(tV, tF)
        # temples back along the head to the ears
        for s in (1, -1):
            ear = np.array(A["ear.L"]) * np.array([s, 1, 1]) + np.array([0, -0.002, -0.003])
            path = []
            for t in np.linspace(0, 1, 14):
                p = outer[s] * (1 - t) + ear * t
                cen = np.array([0, p[1], p[2]])
                d = rp._norm(p - cen)
                h = rp.surface_radius(f, cen, d, 0.05)
                path.append(cen + d * max(np.linalg.norm(p - cen), h + 0.0011))
            tV, tF = rp.tube(path, 0.00022, 6)
            add(tV, tF)
        VV = np.vstack(pts_all)
        part = rat_parts.Part("acc_reader_glasses", VV, faces_all, np.zeros((len(VV), 2)), weights={"head": np.ones(len(VV))})
        ob = part_object(part, rig, material("METAL_wire", (0.75, 0.6, 0.35, 1), rough=0.3, metal=1.0))
        ob["variant"] = "reader"
        objs.append(ob)
        LV, LF = [], []
        for (cc, F, Rr) in lens:
            o = len(LV)
            U = rp._norm(np.array([0, 0, 1.0]) - F * F[2])
            Xx = np.cross(U, F)
            LV.append(cc + F * 0.0003)
            for k in range(32):
                a = 2 * math.pi * k / 32
                LV.append(cc + (Xx * math.cos(a) + U * math.sin(a)) * Rr * 0.98)
            for k in range(32):
                LF.append((o, o + 1 + k, o + 1 + (k + 1) % 32))
        part = rat_parts.Part("acc_reader_lenses", np.array(LV), LF, np.zeros((len(LV), 2)), weights={"head": np.ones(len(LV))})
        ob = part_object(part, rig, material("GLASS_lens", (0.95, 0.97, 1.0, 1), rough=0.02, alpha=0.15))
        ob["variant"] = "reader"
        objs.append(ob)
    for ob in objs:
        activate(ob)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.normals_make_consistent(inside=False)
        bpy.ops.object.mode_set(mode="OBJECT")
    return objs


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
    for k, V in expression_keys(body, A, ex, W, names).items():
        add_key(body, k, V)
    if arg("--variants", "1") == "1":
        parts = parts + build_variants(body, parts, A, rig, W, names)
    if body.data.attributes.get("flow"):
        fl = np.zeros(len(body.data.vertices) * 3, np.float32)
        body.data.attributes["flow"].data.foreach_get("vector", fl)
        a = body.data.attributes.new("_flow", "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", fl)

    body.data.materials.append(material("FUR_body", (0.36, 0.40, 0.44, 1), rough=0.8))
    lp = build_lowpoly(A, body, W, names, rig)
    for ob_ in (body, lp):
        for k in ("lip_upper", "lip_lower", "tuck_upper", "tuck_lower", "flow"):
            if ob_.data.attributes.get(k):
                ob_.data.attributes.remove(ob_.data.attributes[k])
    for k, V in expression_keys(lp, A, ex, lowpoly_weights(lp, names), names).items():
        add_key(lp, k, V)
    parts.append(lp)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BUILD, "rat_rig.blend"))
    deselect()
    for o in [body, rig] + parts:
        o.select_set(True)
    for ob_ in (body, lp):
        if ob_.data.attributes.get("tail_tube"):
            ob_.data.attributes.remove(ob_.data.attributes["tail_tube"])
    out = arg("--out", os.path.join(BUILD, "rat.glb"))
    bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_skins=True, export_morph=True, export_tangents=True, export_attributes=True, export_morph_normal=True, export_extras=True)
    if arg("--pack", "1") == "1" and out.endswith("rat.glb"):
        # meshopt-compress into the committed asset (gltf-transform from tools/node_modules)
        import subprocess
        dst = os.path.join(ROOT, "assets", "models", "rat.glb")
        # meshopt compression WITHOUT quantization: fur shaders work in metric bind space and
        # variant morphs are baked on the CPU, so positions must stay float metres.
        js = """
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, prune, reorder, quantize, sparse } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(process.argv[1]);
await doc.transform(dedup(), prune({ keepAttributes: true, keepExtras: true }), sparse({ ratio: 1 / 3 }), reorder({ encoder: MeshoptEncoder }),
  quantize({ pattern: /^(NORMAL|TEXCOORD|JOINTS|WEIGHTS)/, quantizeNormal: 10, quantizeTexcoord: 14 }));
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
await io.write(process.argv[2], doc);
"""
        subprocess.run(["node", "--input-type=module", "-e", js, out, dst], cwd=os.path.join(ROOT, "tools"), check=True)
        log("packed", dst, os.path.getsize(dst))


main()
