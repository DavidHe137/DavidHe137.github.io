"""Legs, paws and tail of the low-poly rat as separate closed shells (called by tools/rat_limbs.mjs).

in.json / out.json: the body_lowpoly primitive (glTF axes: y up, +z nose). The old legs and tail are cut off where
they leave the torso sculpt, the holes are closed on that sculpt, and the limbs are added as shells that overlap at
the joints. Each shell follows one bone (toes, fingers and the tail blend along their own chain), so nothing stretches.
"""
import json
import os
import sys

import bpy  # noqa: F401  (first: it makes bmesh importable)
import bmesh
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rat_sdf  # noqa: E402


B2G = lambda p: np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)  # sculpt axes (z up, -y nose) -> glTF
G2B = lambda p: np.stack([p[..., 0], -p[..., 2], p[..., 1]], -1)
D = json.load(open(sys.argv[1]))
A = rat_sdf.anatomy()
J = D["joints"]
JI = {n.replace(".", ""): i for i, n in enumerate(J)}
bone = {k: np.linalg.inv(np.array(D["ibm"][i * 16:i * 16 + 16]).reshape(4, 4).T)[:3, 3] for k, i in JI.items()}
P = np.array(D["POSITION"]).reshape(-1, 3)
F = np.array(D["index"]).reshape(-1, 3)
W = np.zeros((len(P), len(J)))
for k in range(4):
    np.add.at(W, (np.arange(len(P)), np.array(D["JOINTS_0"]).reshape(-1, 4)[:, k].astype(int)), np.array(D["WEIGHTS_0"]).reshape(-1, 4)[:, k])
at = {k: np.array(D[k]).reshape(-1, 3) for k in ("_SN", "_COATA", "_COATB")}
TG = [np.array(t).reshape(-1, 3) for t in D["targets"]]

# --------------------------------------------------------------- the torso sculpt: everything but legs and tail
LEG = ("upper_arm", "forearm", "hand", "finger", "thigh", "shin", "foot", "toe", "tail")
ops, _ = rat_sdf.build_ops("chef", False)
torso_ops = [o for o in ops if not o["bone"].startswith(LEG)]
torso = lambda g: rat_sdf.eval_ops(torso_ops, G2B(g))


def grad(p, e=2e-4):
    g = np.stack([torso(p + d) - torso(p - d) for d in np.eye(3) * e], -1)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def project(p, it=8):
    for _ in range(it):
        p = p - grad(p) * np.clip(torso(p), -0.004, 0.004)[:, None]
    return p


# weld the split corners
key, w = {}, np.zeros(len(P), int)
for i, p in enumerate(P):
    w[i] = key.setdefault(tuple(np.round(p, 5)), len(key))
first = np.array([np.flatnonzero(w == k)[0] for k in range(len(key))])
V, FW = P[first], w[F]
off = torso(V)
behind = V[:, 2] < 0.036  # the head keeps every facet
cut = behind & (off > 0.0014)
keep = [t for t in FW if len(set(t)) == 3 and not cut[t].any()]
bm = bmesh.new()
src = bm.verts.layers.int.new("src")
bv = []
for i, p in enumerate(V):
    b = bm.verts.new(p)
    b[src] = i + 1
    bv.append(b)
for t in keep:
    try:
        bm.faces.new([bv[i] for i in t])
    except ValueError:
        pass
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")


def loops():
    es = [e for e in bm.edges if len(e.link_faces) == 1 and all(v.co.z < 0.055 for v in e.verts)]
    left, out = set(es), []
    while left:
        st, grp = [left.pop()], []
        while st:
            e = st.pop()
            grp.append(e)
            for v in e.verts:
                for o in v.link_edges:
                    if o in left:
                        left.discard(o)
                        st.append(o)
        out.append(grp)
    return out


def fill(grp):
    """Close one hole on the sculpt: a fan, then split / flip / relax with every new point kept on the surface."""
    at_v = {}
    for e in grp:
        for v in e.verts:
            at_v.setdefault(v, []).append(e)
    if any(len(x) != 2 for x in at_v.values()):
        raise SystemExit("hole boundary is not a simple loop")
    c = np.mean([v.co for v in at_v], axis=0)
    hub = bm.verts.new(project(c[None], 40)[0].tolist())
    hub[src] = 0
    new, faces = {hub}, set()
    for e in grp:
        lo = e.link_loops[0]
        x, y = lo.vert, lo.link_loop_next.vert  # opposite winding to the face next door
        faces.add(bm.faces.new((y, x, hub)))
    for it in range(40):
        long = 0.0125 if it > 12 else 0.017
        es = {e for f in faces for e in f.edges if len(e.link_faces) == 2 and all(g in faces for g in e.link_faces)}
        big = sorted((e for e in es if e.calc_length() > long), key=lambda e: -e.calc_length())[:12]
        for e in big:
            if not e.is_valid:
                continue
            fs = list(e.link_faces)
            if len(fs) != 2:
                continue
            q = bm.verts.new(project(np.array([(e.verts[0].co + e.verts[1].co) / 2]))[0].tolist())
            q[src] = 0
            new.add(q)
            for f in fs:
                lp = [l for l in f.loops if l.edge == e][0]
                i, j, k = lp.vert, lp.link_loop_next.vert, lp.link_loop_next.link_loop_next.vert
                faces.add(bm.faces.new((i, q, k)))
                faces.add(bm.faces.new((q, j, k)))
            for f in fs:
                faces.discard(f)
            bmesh.ops.delete(bm, geom=[e], context="EDGES")
        for _ in range(4):  # flip towards even triangles
            for e in list({e for f in faces for e in f.edges}):
                if not e.is_valid or len(e.link_faces) != 2 or not all(g in faces for g in e.link_faces):
                    continue
                l1, l2 = e.link_loops
                i, j, k, m = l1.vert, l1.link_loop_next.vert, l1.link_loop_next.link_loop_next.vert, l2.link_loop_next.link_loop_next.vert
                ang = lambda o, u, v: (u.co - o.co).angle(v.co - o.co, 0)
                if k is m or ang(k, i, j) + ang(m, i, j) < np.pi + 0.02 or bm.edges.get((k, m)):
                    continue
                for f in list(e.link_faces):
                    faces.discard(f)
                bmesh.ops.delete(bm, geom=[e], context="EDGES")
                faces.add(bm.faces.new((i, m, k)))
                faces.add(bm.faces.new((m, j, k)))
        for _ in range(3):
            vs = list(new)
            q = np.array([np.mean([e.other_vert(v).co for e in v.link_edges], axis=0) for v in vs])
            o = np.array([v.co for v in vs])
            for v, p in zip(vs, project(o + (q - o) * 0.6)):
                v.co = p.tolist()
    print("hole of %d edges near %s: %d faces, %d new points" % (len(grp), np.round(c, 3), len(faces), len(new)))


while True:  # a point where two holes touch goes, and so does anything left hanging loose
    n_e = lambda v: sum(len(e.link_faces) == 1 for e in v.link_edges)
    bad = [v for v in bm.verts if v.co.z < 0.055 and n_e(v) > 2] + [v for e in bm.edges if len(e.link_faces) > 2 for v in e.verts if v.co.z < 0.036]
    seen, parts = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        st, grp = [v], []
        seen.add(v)
        while st:
            x = st.pop()
            grp.append(x)
            for e in x.link_edges:
                o = e.other_vert(x)
                if o not in seen:
                    seen.add(o)
                    st.append(o)
        parts.append(grp)
    parts.sort(key=len)
    bad = list(set(bad) | {v for g in parts[:-1] for v in g})
    if not bad:
        break
    print("trimmed %d points" % len(bad))
    bmesh.ops.delete(bm, geom=bad, context="VERTS")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
for grp in loops():
    fill(grp)
bmesh.ops.triangulate(bm, faces=bm.faces[:])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bm.verts.index_update()
TV = np.array([v.co for v in bm.verts])
TS = np.array([v[src] - 1 for v in bm.verts])
TF = np.array([[v.index for v in f.verts] for f in bm.faces])
body_v = TV[:, 2] < 0.036
TV[body_v] = np.where((torso(TV[body_v]) > 2e-4)[:, None], project(TV[body_v]), TV[body_v])
# outward
c = TV[TF].mean(1)
fn = np.cross(TV[TF[:, 1]] - TV[TF[:, 0]], TV[TF[:, 2]] - TV[TF[:, 0]])
if (fn * grad(c)).sum(1).mean() < 0:
    TF = TF[:, ::-1]


def axis_weights(z):
    """The spine by position along the body."""
    chain = ["hips", "spine_01", "spine_02", "chest"]
    o = np.zeros(len(J))
    x = [bone["hips"][2], (bone["spine_01"][2] + bone["spine_02"][2]) / 2, (bone["spine_02"][2] + bone["chest"][2]) / 2, bone["chest"][2] + 0.007]
    z = min(max(z, x[0]), x[-1])
    for i in range(3):
        if z <= x[i + 1]:
            f = (z - x[i]) / (x[i + 1] - x[i])
            o[JI[chain[i]]], o[JI[chain[i + 1]]] = 1 - f, f
            break
    return o


limb_ix = [i for k, i in JI.items() if k.startswith(LEG)]
TW = np.zeros((len(TV), len(J)))
for i, (p, s) in enumerate(zip(TV, TS)):
    q = W[first[s]].copy() if s >= 0 else np.zeros(len(J))
    if s < 0 or q[limb_ix].sum() > 0:
        lost = 1 - (q.sum() - q[limb_ix].sum()) if s >= 0 else 1
        q[limb_ix] = 0
        q += axis_weights(p[2]) * lost
    TW[i] = q / q.sum()

OUT = {k: [] for k in ("P", "N", "S", "A", "B", "W", "T0", "T1", "T2")}


def smooth_normals(v, f):
    n = np.zeros_like(v)
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for k in range(3):
        np.add.at(n, f[:, k], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


# where on the coat a limb takes its colour (glTF axes, left side; fur.js reads the markings at this point)
COAT_AT = {"upper_arm": (0.0165, 0.0300, 0.0300), "forearm": (0.0165, 0.0220, 0.0300), "thigh": (0.0170, 0.0330, -0.0310), "shin": (0.0195, 0.0240, -0.0280)}
COAT_SCALE = 0.2  # _COATA holds position / 0.2 (snorm16)
side, limb = "", ""


def emit(v, f, wt, s=None, limb=""):
    sn = G2B(smooth_normals(v, f))  # _SN is stored in sculpt axes (rat.js turns it)
    # _COATA: the point whose markings this vertex shows; _COATB: limb, bare skin, eye ring
    ca = v / COAT_SCALE
    if limb in COAT_AT:
        ca = np.tile(np.array(COAT_AT[limb]) * [1 if side == "L" else -1, 1, 1] / COAT_SCALE, (len(v), 1))
    cb = np.tile([float(limb in COAT_AT), float(limb in ("paw", "tail")), 0.0], (len(v), 1))
    T = [np.zeros((len(v), 3)) for _ in range(3)]
    if s is not None:
        for i, k in enumerate(s):
            if k >= 0:
                j = first[k]
                if cut[k] or off[k] > 2e-4 and behind[k]:
                    continue
                sn[i], cb[i, 1:] = at["_SN"][j], at["_COATB"][j][1:] * [behind[k] < 1, 1]
                for t in range(len(TG)):
                    T[t][i] = TG[t][j]
    for t in f:
        n = np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]])
        l = np.linalg.norm(n)
        if l < 1e-11:
            continue
        for i in t:
            for k, a in zip(("P", "N", "S", "A", "B", "W", "T0", "T1", "T2"), (v[i], n / l, sn[i], ca[i], cb[i], wt[i], T[0][i], T[1][i], T[2][i])):
                OUT[k].append(a)


emit(TV, TF, TW, TS)
n_torso = len(OUT["P"]) // 3


def one(*pairs):
    o = np.zeros(len(J))
    for k, x in pairs:
        o[JI[k]] += x
    return o


def tube(rings, sides, wts, up, turn=0.5):
    """rings: (centre, (half width, half height)); `up` fixes the roll. Ends with a zero radius close to a point."""
    C = np.array([r[0] for r in rings], float)
    v, f, wt, start = [], [], [], []
    for i, (c, r) in enumerate(rings):
        t = C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]
        t /= np.linalg.norm(t)
        sx = np.cross(up, t)
        sx /= np.linalg.norm(sx)
        uy = np.cross(t, sx)
        start.append(len(v))
        if r[0] <= 0:
            v.append(C[i]); wt.append(wts[i])
            continue
        for k in range(sides):
            a = 2 * np.pi * (k + turn) / sides
            v.append(C[i] + sx * r[0] * np.cos(a) + uy * r[1] * np.sin(a)); wt.append(wts[i])
    for i in range(len(rings) - 1):
        a, b = start[i], start[i + 1]
        pa, pb = rings[i][1][0] <= 0, rings[i + 1][1][0] <= 0
        for k in range(sides):
            q = (k + 1) % sides
            if pa:
                f.append([a, b + q, b + k])
            elif pb:
                f.append([a + k, a + q, b])
            else:
                f += [[a + k, a + q, b + q], [a + k, b + q, b + k]] if (i + k) % 2 else [[a + k, a + q, b + k], [a + q, b + q, b + k]]
    v, f = np.array(v), np.array(f)
    vol = np.einsum("ij,ij->i", v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum()
    emit(v, f if vol > 0 else f[:, ::-1], np.array(wt), limb=limb)


def capsule(a, b, ra, rb, sides, wt, up, mid=None, ca=0.85, cb=0.85):
    """Round-ended cone from joint a to joint b."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    k = 0.78
    r = [(a - d * ra * ca, (0, 0)), (a - d * ra * ca * 0.55, (ra * k, ra * k)), (a + d * ra * 0.15, (ra, ra))]
    if mid:
        r.append((a + (b - a) * mid[0], (mid[1], mid[1])))
    r += [(b - d * rb * 0.15, (rb, rb)), (b + d * rb * cb * 0.55, (rb * k, rb * k)), (b + d * rb * cb, (0, 0))]
    tube(r, sides, [wt] * len(r), up)


for s, S in ((1, "L"), (-1, "R")):
    m = lambda x, y, z: np.array([s * x, y, z])
    X = np.array([1.0, 0, 0])
    side = S
    b = lambda n: bone[n + S]
    limb = "upper_arm"
    # front leg: the shoulder ball turns inside the chest
    ua, el, wr = b("upper_arm"), b("forearm"), b("hand")
    capsule(ua, el, 0.0082, 0.0055, 7, one(("upper_arm" + S, 1)), X, mid=(0.55, 0.0068))
    limb = "forearm"
    capsule(el, wr, 0.0054, 0.0036, 6, one(("forearm" + S, 1)), X, mid=(0.35, 0.0052))
    limb = "paw"
    H = one(("hand" + S, 1))
    x = abs(wr[0])
    tube([(m(x, 0.0062, wr[2] - 0.0034), (0, 0)), (m(x, 0.0058, wr[2] - 0.0016), (0.0030, 0.0027)), (m(x, 0.0042, 0.0400), (0.0040, 0.0027)), (m(x, 0.0031, 0.0440), (0.0041, 0.0021)), (m(x, 0.0028, 0.0462), (0, 0))], 6, [H] * 5, np.array([0, 1.0, 0]))
    for i in range(1, 5):
        fb, fm, ft = (B2G(np.array(q)) * np.array([s, 1, 1]) for q in A["fingers.L"][i])
        d = (ft - fb) / np.linalg.norm(ft - fb)
        G = one(("finger_%d_01%s" % (i, S), 1))
        tube([(fb - d * 0.0014, (0.0012, 0.0011)), (fb + d * 0.0018, (0.0012, 0.0010)), (fb + d * 0.0042, (0, 0))], 4, [G] * 3, np.array([0, 1.0, 0]))
    # hind leg: the haunch turns about the hip inside the rump, the shank and the foot overlap at knee and heel
    kn, an, to = b("shin"), b("foot"), b("toe")
    limb = "thigh"
    T = one(("thigh" + S, 1))
    hip = b("thigh") + m(0.0016, 0, 0)  # the thigh stands proud of the rump
    d = (kn - hip) / np.linalg.norm(kn - hip)
    tube([(hip - d * 0.0150, (0, 0)), (hip - d * 0.0110, (0.0080, 0.0105)), (hip - d * 0.0010, (0.0112, 0.0155)), (hip + d * 0.0090, (0.0098, 0.0125)), (kn + d * 0.0005, (0.0074, 0.0078)), (kn + d * 0.0062, (0, 0))], 8, [T] * 6, X + np.array([0, 1e-3, 0]))
    limb = "shin"
    capsule(kn, an, 0.0068, 0.0040, 7, one(("shin" + S, 1)), X, mid=(0.45, 0.0058))
    limb = "paw"
    Q, U = one(("foot" + S, 1)), one(("toe" + S, 1))
    mid = one(("foot" + S, 0.5), ("toe" + S, 0.5))
    x = abs(an[0])
    tube([(m(x, 0.0050, an[2] - 0.0044), (0, 0)), (m(x, 0.0052, an[2] - 0.0026), (0.0030, 0.0034)), (m(x, 0.0048, an[2] + 0.0030), (0.0035, 0.0042)), (m(x, 0.0034, an[2] + 0.0120), (0.0038, 0.0030)), (m(x, 0.0030, to[2] - 0.0010), (0.0043, 0.0026)), (m(x, 0.0027, to[2] + 0.0030), (0.0040, 0.0021)), (m(x, 0.0025, to[2] + 0.0048), (0, 0))], 6, [Q, Q, Q, Q, mid, U, U], np.array([0, 1.0, 0]))
    for j, (ang, ln) in enumerate([(-24, 0.0062), (-8, 0.0082), (8, 0.0082), (24, 0.0064)]):
        a = np.radians(ang)
        d = np.array([np.sin(a) * s, -0.06, np.cos(a)])
        o = m(x + (j - 1.5) * 0.0021, 0.0024, to[2] + 0.0014)
        tube([(o, (0.0012, 0.0013)), (o + d * ln * 0.6, (0.0012, 0.0011)), (o + d * ln, (0, 0))], 4, [U] * 3, np.array([0, 1.0, 0]))

# ------------------------------------------------------------------ tail: a ring at every joint, rooted in the rump
pts, radii, arc = rat_sdf.tail_curve(A, 400)
pts = B2G(pts)
tb = ["tail_%02d" % i for i in range(1, 15)]
sj = [arc[np.linalg.norm(pts - bone[t], axis=1).argmin()] for t in tb] + [arc[-1]]
R = []
for i, t in enumerate(tb):
    prev = one((tb[i - 1], 0.5), (t, 0.5)) if i else one((t, 1))
    for f, wt in ((0, prev), (0.5, one((t, 1)))):
        if f and i > 6:
            continue
        s = sj[i] + (sj[i + 1] - sj[i]) * f
        p = np.array([np.interp(s, arc, pts[:, k]) for k in range(3)])
        r = np.interp(s, arc, radii) + 0.0022 * max(0, 1 - s / 0.016)
        R.append(((p, (r, r)), wt))
root = pts[0] + (pts[0] - pts[6]) / np.linalg.norm(pts[0] - pts[6]) * 0.006
R = [((root, (0.0060, 0.0060)), one(("hips", 1)))] + R + [((pts[-1], (0, 0)), one((tb[-1], 1)))]
side, limb = "", "tail"
tube([r[0] for r in R], 6, [r[1] for r in R], np.array([1.0, 0, 0]))

WT = np.array(OUT["W"])
top = np.argsort(-WT, axis=1)[:, :4]
tw = np.take_along_axis(WT, top, 1)
tw /= tw.sum(1, keepdims=True)
top[tw == 0] = 0
fl = lambda k: np.round(np.array(OUT[k]), 7).ravel().tolist()
json.dump({"POSITION": fl("P"), "NORMAL": fl("N"), "_SN": fl("S"), "_COATA": fl("A"), "_COATB": fl("B"), "JOINTS_0": top.ravel().tolist(), "WEIGHTS_0": tw.ravel().tolist(), "targets": [fl("T%d" % i) for i in range(len(TG))]}, open(sys.argv[2], "w"))
print("torso and head %d triangles, all %d" % (n_torso, len(OUT["P"]) // 3))
