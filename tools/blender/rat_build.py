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
    bm.verts.index_update()
    tube_ids = np.array([v.index for r in rings for v in r] + [tip.index])
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    # tag tube verts
    mask = np.zeros(len(ob.data.vertices), bool)
    mask[tube_ids] = True
    attr = ob.data.attributes.new("tail_tube", "FLOAT", "POINT")
    attr.data.foreach_set("value", mask.astype(np.float32))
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
    head_mask = smoothstep(A["head"][2] - 0.004, A["head"][2] + 0.004, P[:, 2]) * (np.abs(P[:, 0]) < 0.04)
    # mouth plane: from the jaw hinge to the lip line, tilted
    lip_z = lambda y: np.interp(y, [jaw_t[1] - 0.01, jaw_h[1]], [jaw_t[2] + 0.0028, jaw_h[2] - 0.001])
    below = smoothstep(0.0008, -0.0012, P[:, 2] - lip_z(P[:, 1]))
    front = smoothstep(jaw_h[1] + 0.004, jaw_h[1] - 0.006, P[:, 1])
    jaw_w = below * front * head_mask * (np.abs(P[:, 0]) < 0.016)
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
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BUILD, "rat_rig.blend"))
    deselect()
    body.select_set(True)
    rig.select_set(True)
    bpy.ops.export_scene.gltf(filepath=arg("--out", os.path.join(BUILD, "rat_rig.glb")), use_selection=True, export_skins=True, export_morph=True)


main()
