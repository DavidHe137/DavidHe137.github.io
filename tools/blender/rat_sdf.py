"""Signed-distance sculpt of the rat (character track).

Pure numpy, importable from Blender scripts. Coordinates are Blender's:
metres, +Z up, the rat faces -Y, +X is the rat's LEFT side (.L).

The body is a fold of smooth unions / subtractions of ellipsoids and round
cones, plus small displacement details (tail rings, knuckle creases, foot pads)
that only exist in the high-res sculpt and reach the game mesh via the baked
normal map.  Every primitive carries a bone tag so the same sculpt drives the
skin-weight cleanup and the region masks for fur / skin.
"""
import math
import numpy as np

# --------------------------------------------------------------------------- primitives


def _len(v):
    return np.sqrt(np.einsum("...i,...i->...", v, v))


def rot_matrix(rx=0.0, ry=0.0, rz=0.0):
    """XYZ euler (degrees) -> 3x3 matrix (applied as R @ v)."""
    rx, ry, rz = (math.radians(a) for a in (rx, ry, rz))
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Z @ Y @ X


class Ell:
    """Ellipsoid, optionally rotated. Uses iq's bound-friendly approximation."""

    def __init__(self, c, r, rot=None):
        self.c = np.asarray(c, float)
        self.r = np.asarray(r, float)
        self.R = None if rot is None else rot_matrix(*rot)
        self.bound = float(self.r.max())

    def __call__(self, p):
        q = p - self.c
        if self.R is not None:
            q = q @ self.R  # inverse rotation (R orthonormal)
        k0 = _len(q / self.r)
        k1 = _len(q / (self.r * self.r))
        return k0 * (k0 - 1.0) / np.maximum(k1, 1e-12)

    def center(self):
        return self.c


class Cone:
    """Round cone (capsule with two radii) between a and b."""

    def __init__(self, a, b, ra, rb):
        self.a = np.asarray(a, float)
        self.b = np.asarray(b, float)
        self.ra, self.rb = float(ra), float(rb)
        self.bound = max(self.ra, self.rb) + _len(self.b - self.a) * 0.5

    def __call__(self, p):
        # iq sdRoundCone(p, a, b, r1, r2)
        a, b, r1, r2 = self.a, self.b, self.ra, self.rb
        ba = b - a
        l2 = float(ba @ ba)
        rr = r1 - r2
        a2 = l2 - rr * rr
        il2 = 1.0 / l2
        pa = p - a
        y = pa @ ba
        z = y - l2
        xv = pa * l2 - np.outer(y, ba)
        x2 = np.einsum("ij,ij->i", xv, xv)
        y2 = y * y * l2
        z2 = z * z * l2
        k = np.sign(rr) * rr * rr * x2
        out = np.empty(len(p))
        m1 = np.sign(z) * a2 * z2 > k
        m2 = (~m1) & (np.sign(y) * a2 * y2 < k)
        m3 = ~(m1 | m2)
        out[m1] = np.sqrt(x2[m1] + z2[m1]) * il2 - r2
        out[m2] = np.sqrt(x2[m2] + y2[m2]) * il2 - r1
        out[m3] = (np.sqrt(x2[m3] * a2 * il2) + y[m3] * rr) * il2 - r1
        return out

    def center(self):
        return (self.a + self.b) * 0.5


class Sweep:
    """Smooth union of round cones along a polyline (tail, fingers)."""

    def __init__(self, pts, radii):
        self.pts = [np.asarray(p, float) for p in pts]
        self.radii = list(radii)
        self.parts = [Cone(self.pts[i], self.pts[i + 1], self.radii[i], self.radii[i + 1]) for i in range(len(self.pts) - 1)]
        lo = np.min(self.pts, 0) - max(radii)
        hi = np.max(self.pts, 0) + max(radii)
        self.c = (lo + hi) * 0.5
        self.bound = float(_len(hi - lo) * 0.5)

    def __call__(self, p):
        d = self.parts[0](p)
        for c in self.parts[1:]:
            d = np.minimum(d, c(p))
        return d

    def center(self):
        return self.c


class Squash:
    """Non-uniform scale of another primitive about a centre (Lipschitz-corrected)."""

    def __init__(self, prim, c, k):
        self.prim, self.c, self.k = prim, np.asarray(c, float), np.asarray(k, float)
        self.bound = prim.bound * float(self.k.max())

    def __call__(self, p):
        return self.prim(self.c + (p - self.c) / self.k) * float(self.k.min())

    def center(self):
        return self.c + (self.prim.center() - self.c) * self.k


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def smax(a, b, k):
    return -smin(-a, -b, k)


# --------------------------------------------------------------------------- the rat


def catmull(pts, n):
    """Resample a Catmull-Rom spline through pts into n points."""
    P = np.asarray(pts, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    segs = len(P) - 3
    for i in range(n):
        t = i / (n - 1) * segs
        s = min(int(t), segs - 1)
        u = t - s
        p0, p1, p2, p3 = P[s], P[s + 1], P[s + 2], P[s + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    return np.array(out)


BASE = dict(
    # global proportions (chef = slim, blue-grey)
    belly=1.0,  # belly volume scale
    belly_drop=0.0,  # pear-ness: belly sits lower
    chest=1.0,
    hips=1.0,
    shoulders=1.0,
    head=1.0,  # cranium scale
    snout=1.0,  # muzzle length scale
    snout_droop=0.0,
    cheeks=1.0,
    limb=1.0,  # limb thickness
    eye=1.0,
    ear=1.0,
    neck=1.0,
)

VARIANTS = {
    "chef": dict(),
    "chopper": dict(belly=1.32, chest=1.45, shoulders=1.5, hips=1.2, limb=1.55, cheeks=1.35, snout=0.9, neck=1.45, head=1.05),
    "porter_a": dict(belly=0.8, chest=0.86, hips=0.88, limb=0.82, snout=1.55, snout_droop=1.5, cheeks=0.82, ear=0.9, neck=0.86, head=0.96),
    "porter_b": dict(belly=1.75, belly_drop=1.0, chest=1.15, hips=1.5, limb=1.2, cheeks=1.6, snout=0.78, head=1.07, neck=1.2),
    "herb": dict(belly=0.92, head=1.12, snout=0.78, eye=1.16, ear=1.12, limb=0.88, cheeks=1.15, neck=0.9),
    "reader": dict(belly=1.32, belly_drop=0.8, hips=1.14, snout=1.12, snout_droop=0.8, cheeks=1.1, ear=1.0, neck=1.05),
}


def params(variant="chef"):
    p = dict(BASE)
    p.update(VARIANTS.get(variant, {}))
    return p


def anatomy(v="chef"):
    return _anatomy(v, True)


def _anatomy_unscaled(v="chef"):
    return _anatomy(v, False)


def _anatomy(v="chef", scaled=True):
    """Landmarks shared by sculpt and rig. Joint positions do NOT depend on the
    variant (one skeleton), only flesh does."""
    A = {}
    A["hips"] = (0.0, 0.006, 0.050)
    A["spine_01"] = (0.0, 0.006, 0.058)
    A["spine_02"] = (0.0, 0.004, 0.071)
    A["chest"] = (0.0, 0.002, 0.084)
    A["neck"] = (0.0, 0.000, 0.102)
    A["head"] = (0.0, -0.002, 0.114)
    A["head_top"] = (0.0, -0.002, 0.152)
    A["jaw"] = (0.0, -0.012, 0.1175)
    A["jaw_tip"] = (0.0, -0.0440, 0.1120)
    A["nose"] = (0.0, -0.046, 0.1235)
    A["nose_tip"] = (0.0, -0.0595, 0.1230)
    A["eye.L"] = (0.0121, -0.0222, 0.1378)
    A["eye_r"] = 0.0068
    A["ear.L"] = (0.0150, 0.0035, 0.1440)
    A["brow.L"] = (0.0105, -0.0245, 0.1450)
    A["whiskers.L"] = (0.0060, -0.0405, 0.1170)
    # arm (T-pose along +X, palm down)
    A["shoulder.L"] = (0.0040, 0.0010, 0.0960)
    A["upper_arm.L"] = (0.0165, 0.0020, 0.0950)
    A["forearm.L"] = (0.0360, 0.0030, 0.0950)
    A["hand.L"] = (0.0545, 0.0020, 0.0950)
    A["hand_end.L"] = (0.0625, 0.0015, 0.0950)
    # fingers: (base, mid, tip); 1 = thumb side (front, -Y)
    fingers = {}
    spread = [(-0.0050, 0.0585, -32.0, 0.0075), (-0.0020, 0.0640, -8.0, 0.0105), (0.0012, 0.0645, 6.0, 0.0110), (0.0042, 0.0625, 20.0, 0.0090)]
    for i, (dy, x0, ang, ln) in enumerate(spread):
        a = math.radians(ang)
        d = np.array([math.cos(a), math.sin(a), 0.0])
        b = np.array([x0, 0.0015 + dy, 0.0950])
        if i == 0:
            d = np.array([math.cos(a), math.sin(a), -0.15])
            d /= np.linalg.norm(d)
            b = b + np.array([0, 0, -0.0005])
        m = b + d * ln * 0.52
        t = b + d * ln
        fingers[i + 1] = (tuple(b), tuple(m), tuple(t))
    A["fingers.L"] = fingers
    A["prop.L"] = (0.0590, 0.0010, 0.0925)
    # leg
    A["thigh.L"] = (0.0140, 0.0050, 0.0460)
    A["shin.L"] = (0.0170, -0.0070, 0.0255)
    A["foot.L"] = (0.0175, 0.0105, 0.0075)
    A["toe.L"] = (0.0185, -0.0185, 0.0030)
    A["toe_end.L"] = (0.0190, -0.0330, 0.0020)
    # tail control curve (base at the rump, curving to the floor and running back)
    tail_ctrl = [(0, 0.020, 0.046), (0, 0.038, 0.035), (0, 0.054, 0.020), (0, 0.068, 0.0085), (0, 0.088, 0.0035), (0, 0.115, 0.0028), (0.004, 0.145, 0.0024), (0.012, 0.172, 0.0021), (0.022, 0.192, 0.0024), (0.030, 0.203, 0.0040)]
    A["tail_ctrl"] = tail_ctrl
    A["tail_pts"] = catmull(tail_ctrl, 15)  # 15 points -> 14 bones
    if not scaled:
        return A
    for k in ("head_top", "jaw", "jaw_tip", "nose", "nose_tip", "eye.L", "ear.L", "brow.L", "whiskers.L"):
        A[k] = _sp(A[k], HEAD_PIVOT, HEAD_K)
    A["eye_r"] *= HEAD_K
    wrist = np.array(A["hand.L"])
    for k in ("hand_end.L", "prop.L"):
        A[k] = _sp(A[k], wrist, HAND_K)
    A["fingers.L"] = {i: tuple(_sp(q, wrist, HAND_K) for q in f) for i, f in A["fingers.L"].items()}
    A["head"] = (0.0, 0.0, 0.1140)
    return A


HEAD_PIVOT = np.array([0.0, 0.002, 0.104])
HEAD_K = 1.24
HAND_K = 1.22


def scale_prim(pr, pivot, k):
    pivot = np.asarray(pivot, float)
    if isinstance(pr, Ell):
        pr.c = pivot + (pr.c - pivot) * k
        pr.r = pr.r * k
        pr.bound *= k
    elif isinstance(pr, Cone):
        pr.a = pivot + (pr.a - pivot) * k
        pr.b = pivot + (pr.b - pivot) * k
        pr.ra *= k
        pr.rb *= k
        pr.bound *= k
    elif isinstance(pr, Squash):
        scale_prim(pr.prim, pivot, k)
        pr.c = pivot + (pr.c - pivot) * k
        pr.bound *= k
    elif isinstance(pr, Sweep):
        for c in pr.parts:
            scale_prim(c, pivot, k)
        pr.pts = [pivot + (q - pivot) * k for q in pr.pts]
        pr.c = pivot + (pr.c - pivot) * k
        pr.bound *= k
    return pr


def _sp(p, pivot, k):
    return tuple(np.asarray(pivot) + (np.asarray(p, float) - pivot) * k)


def snout_offset(sn, droop):
    return np.array([0, -0.0125 * (sn - 1), -0.0035 * droop])


def lip_curve(A, sn=1.0, droop=0.0, n=9):
    """Mouth line (unscaled head space): right corner -> centre -> left corner."""
    off = snout_offset(sn, droop) * 0.85
    half = [np.array([0.0, -0.0478, 0.1158]), np.array([0.0030, -0.0455, 0.1150]), np.array([0.0058, -0.0400, 0.1138]), np.array([0.0076, -0.0330, 0.1136]), np.array([0.0084, -0.0270, 0.1145])]
    pts = [p * np.array([-1, 1, 1]) for p in half[::-1]] + half[1:]
    for i, p in enumerate(pts):
        t = 1 - abs(p[0]) / 0.0084
        pts[i] = p + off * t
    return np.array(pts)


def tail_radius(t):
    return 0.0046 * (1 - t) ** 0.95 + 0.0005


def tail_curve(A, n):
    """Tail centreline resampled uniformly by arc length: (pts, radii, arc)."""
    dense = catmull(A["tail_ctrl"], 600)
    seg = np.linalg.norm(np.diff(dense, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1]
    s = np.linspace(0, L, n)
    pts = np.stack([np.interp(s, cum, dense[:, i]) for i in range(3)], -1)
    radii = tail_radius(s / L)
    # resting tail lies on the floor: lift the centre to its radius
    pts[:, 2] = np.maximum(pts[:, 2], radii)
    return pts, radii, s


def mirror(p):
    return (-p[0], p[1], p[2])


def build_ops(variant="chef", detail=True):
    """Returns (ops, extras). ops: list of dicts {op, prim, k, bone, region}."""
    P = params(variant)
    A = _anatomy_unscaled(variant)
    ops = []

    def add(prim, k, bone, region="fur", op="add"):
        ops.append(dict(op=op, prim=prim, k=k, bone=bone, region=region))

    bd = P["belly_drop"]
    # ---------------- torso (pear)
    bs = P["belly"]
    add(Ell((0, -0.0005 * bs, 0.0585 - 0.004 * bd), (0.0250 * bs ** 0.8, 0.0230 * bs, 0.0300 * (1 + 0.04 * (bs - 1)))), 0.0, "spine_01")
    add(Ell((0, 0.0075, 0.049), (0.0250 * P["hips"], 0.0230 * P["hips"], 0.0225)), 0.010, "hips")
    add(Ell((0, 0.0015, 0.0835), (0.0190 * P["chest"], 0.0175 * P["chest"], 0.0205), rot=(-6, 0, 0)), 0.012, "chest")
    add(Ell((0, 0.0005, 0.1020), (0.0165 * P["neck"], 0.0160 * P["neck"], 0.0130)), 0.012, "neck")
    # rump above the tail
    add(Ell((0, 0.0170, 0.0470), (0.0160 * P["hips"], 0.0120, 0.0140)), 0.010, "hips")

    # ---------------- head
    hs = P["head"]
    sn = P["snout"]
    droop = P["snout_droop"]
    add(Ell((0, 0.0010, 0.1300), (0.0215 * hs, 0.0225 * hs, 0.0205 * hs), rot=(10, 0, 0)), 0.010, "head")
    # back-of-head / occiput fullness
    add(Ell((0, 0.0070, 0.1270), (0.0170 * hs, 0.0155 * hs, 0.0165 * hs)), 0.008, "head")
    nose_c = np.array(A["nose_tip"]) + snout_offset(sn, droop)
    snout_root = np.array([0, -0.0110, 0.1285])
    add(Squash(Cone(snout_root, nose_c + np.array([0, 0.0040, -0.0006]), 0.0148 * hs, 0.0047), snout_root, (0.82, 1, 1)), 0.012, "head")
    # muzzle bridge (slight convex arch from brow to nose)
    add(Squash(Cone((0, -0.0210, 0.1365), nose_c + np.array([0, 0.0055, 0.0016]), 0.0078, 0.0036), (0, -0.021, 0.1365), (0.85, 1, 1)), 0.010, "head")
    ch = P["cheeks"]
    for s in (1, -1):
        add(Ell((s * 0.0112, -0.0150, 0.1195), (0.0078 * ch, 0.0098 * ch, 0.0074 * ch), rot=(0, 0, s * 18)), 0.0090, "head", "fur")
        # whisker pads
        wp = nose_c + np.array([s * 0.0050, 0.0095, -0.0038])
        add(Ell(wp, (0.0042, 0.0068, 0.0040), rot=(0, 0, s * 14)), 0.0040, "head", "muzzle")
        # brow ridge over each eye
        e = np.array(A["eye.L"]) * np.array([s, 1, 1])
        add(Ell(e + np.array([s * 0.0004, 0.0042, 0.0074]), (0.0058, 0.0050, 0.0030), rot=(-20, s * 8, 0)), 0.0070, "head")
        # ear base bump
        ea = np.array(A["ear.L"]) * np.array([s, 1, 1])
        add(Ell(ea + np.array([-s * 0.002, 0.0005, -0.0035]), (0.0055, 0.0045, 0.0050)), 0.0050, "head")
    # lower jaw / chin
    jt = np.array(A["jaw_tip"]) + snout_offset(sn, droop) * 0.85
    add(Cone(np.array(A["jaw"]) + np.array([0, 0.002, -0.0015]), jt, 0.0068 * ch ** 0.5, 0.0030), 0.0050, "jaw", "muzzle")
    # mouth crease (subtractive groove along the lip line); the mesh is split along it later
    lc = lip_curve(A, sn, droop)
    for i in range(len(lc) - 1):
        add(Cone(lc[i], lc[i + 1], 0.00040, 0.00040), 0.0007, "jaw", "lip", op="sub")
    # eye sockets
    er = A["eye_r"] * P["eye"]
    for s in (1, -1):
        e = np.array(A["eye.L"]) * np.array([s, 1, 1])
        add(Ell(e, (er + 0.00072,) * 3), 0.0014, "head", "socket", op="sub")

    # ---------------- arms (T-pose along X, palms down)
    lt = P["limb"]
    sh = P["shoulders"]
    F = A["fingers.L"]
    for s in (1, -1):
        m = (lambda q: (s * q[0], q[1], q[2]))
        add(Ell(m((0.0120 * sh, 0.0015, 0.0935)), (0.0085 * sh, 0.0085, 0.0080)), 0.008, "shoulder" + (".L" if s > 0 else ".R"))
        S = ".L" if s > 0 else ".R"
        add(Cone(m(A["upper_arm.L"]), m(A["forearm.L"]), 0.0066 * lt, 0.0050 * lt), 0.0060, "upper_arm" + S)
        add(Cone(m(A["forearm.L"]), m(A["hand.L"]), 0.0050 * lt, 0.0034 * lt ** 0.5), 0.0040, "forearm" + S)
        # palm
        add(Ell(m((0.0590, 0.0012, 0.0950)), (0.0064, 0.0058, 0.0025), rot=(0, 0, 0)), 0.0030, "hand" + S, "skin")
        add(Ell(m((0.0565, 0.0050, 0.0945)), (0.0030, 0.0022, 0.0018)), 0.0015, "hand" + S, "skin")  # heel pad
        for i in range(1, 5):
            b, mid, t = F[i]
            rb = 0.00150 if i > 1 else 0.00160
            add(Sweep([m(b), m(mid), m(t)], [rb, rb * 0.86, rb * 0.78]), 0.0016, "finger_%d_01%s" % (i, S), "skin")
            # rounded fingertip pad
            add(Ell(m(t), (rb * 0.95, rb * 0.95, rb * 0.82)), 0.0007, "finger_%d_02%s" % (i, S), "skin")

    # ---------------- legs
    for s in (1, -1):
        m = (lambda q: (s * q[0], q[1], q[2]))
        S = ".L" if s > 0 else ".R"
        # haunch: big rounded thigh mass
        add(Ell(m((0.0155, 0.0085, 0.0375)), (0.0128 * lt ** 0.6, 0.0170 * P["hips"], 0.0160), rot=(28, 0, 0)), 0.0090, "thigh" + S)
        add(Cone(m(A["shin.L"]), m(A["foot.L"]), 0.0066 * lt ** 0.7, 0.0036), 0.0060, "shin" + S)
        # foot: long, plants flat, heel down
        add(Cone(m((0.0172, 0.0120, 0.0030)), m((0.0182, -0.0175, 0.0034)), 0.0032, 0.0040), 0.0030, "foot" + S, "skin")
        add(Ell(m((0.0180, -0.0030, 0.0030)), (0.0042, 0.0130, 0.0030)), 0.0030, "foot" + S, "skin")
        # toes (5), splayed fan
        for j, (ang, ln, r) in enumerate([(-30, 0.0068, 0.00115), (-12, 0.0102, 0.00125), (0, 0.0112, 0.00125), (12, 0.0102, 0.00120), (26, 0.0080, 0.00110)]):
            a = math.radians(ang * s)
            d = np.array([math.sin(a) * s * s, -math.cos(a), 0.0])
            d = np.array([math.sin(math.radians(ang)) * s, -math.cos(math.radians(ang)), 0.0])
            base = np.array(m((0.0183, -0.0150, 0.0028))) + np.array([s * (j - 2) * 0.0019, 0, 0])
            tip = base + d * ln + np.array([0, 0, -0.0012])
            mid = base + d * ln * 0.5 + np.array([0, 0, 0.0003])
            add(Sweep([base, mid, tip], [r * 1.1, r, r * 0.85]), 0.0018, "toe" + S, "skin")
            add(Ell(tip, (r * 0.95, r * 0.95, r * 0.75)), 0.0006, "toe" + S, "skin")

    # scale head / hands about their pivots (sculpted in "unscaled" space)
    for o in ops:
        b = o["bone"]
        if b in ("head", "jaw"):
            scale_prim(o["prim"], HEAD_PIVOT, HEAD_K)
        elif b.startswith(("hand", "finger")):
            sgn = 1 if b.endswith(".L") else -1
            w = np.array(A["hand.L"]) * np.array([sgn, 1, 1])
            scale_prim(o["prim"], w, HAND_K)
    nose_c = np.asarray(_sp(nose_c, HEAD_PIVOT, HEAD_K))
    er = er * HEAD_K
    jt = np.asarray(_sp(jt, HEAD_PIVOT, HEAD_K))

    # ---------------- tail
    tp, radii, _ = tail_curve(A, 40)
    add(Sweep(tp, list(radii)), 0.0090, "tail_01", "tail")

    lip = np.array([_sp(q, HEAD_PIVOT, HEAD_K) for q in lc])
    extras = dict(lip=lip, eye_r=er, nose_c=nose_c, tail_pts=tp, tail_r=radii, jaw_tip=jt)
    return ops, extras


# --------------------------------------------------------------------------- evaluation


def eval_ops(ops, p, detail_fn=None, cull=None):
    """Evaluate the folded SDF at points p (N,3)."""
    d = np.full(len(p), 1.0)
    for o in ops:
        pr = o["prim"]
        if cull is not None:
            # skip primitives that cannot influence this batch
            c = pr.center()
            far = _len(cull[0] - c) - cull[1] - pr.bound - o["k"] - 0.004
            if far > 0.0 and o["op"] == "add":
                continue
            if far > 0.0 and o["op"] == "sub":
                continue
        v = pr(p)
        if o["op"] == "add":
            d = smin(d, v, o["k"])
        else:
            d = smax(d, -v, o["k"])
    if detail_fn is not None:
        d = d + detail_fn(p, cull)
    return d


def sdf(variant="chef", detail=True):
    ops, ex = build_ops(variant, detail)
    det = make_detail(variant, ex) if detail else None
    return (lambda p, cull=None: eval_ops(ops, p, det, cull)), ops, ex


def make_detail(variant, ex):
    """High-frequency displacement (only baked into normal maps)."""
    tp = np.asarray(ex["tail_pts"])
    # arc length param along the tail
    seg = np.linalg.norm(np.diff(tp, axis=0), axis=1)
    s_cum = np.concatenate([[0], np.cumsum(seg)])
    A = anatomy(variant)

    tlo = tp.min(0) - 0.008
    thi = tp.max(0) + 0.008

    def det(p, cull=None):
        out = np.zeros(len(p))
        if cull is not None:
            c, r = cull
            if np.any(c + r < tlo) or np.any(c - r > thi):
                return out
        # tail rings: find nearest tail sample (coarse), ring pattern on arc length
        near = np.full(len(p), 1e9)
        arc = np.zeros(len(p))
        for i in range(len(tp) - 1):
            a, b = tp[i], tp[i + 1]
            ba = b - a
            t = np.clip(((p - a) @ ba) / (ba @ ba), 0, 1)
            q = a + np.outer(t, ba)
            dd = _len(p - q)
            m = dd < near
            near[m] = dd[m]
            arc[m] = s_cum[i] + t[m] * seg[i]
        w = np.clip((arc - 0.010) / 0.01, 0, 1) * (near < 0.006)
        ring = 0.5 + 0.5 * np.cos(arc * 2 * np.pi / 0.00105)
        # scale-like: rings broken by a slow azimuth wobble
        out += w * (ring ** 3) * 0.000060
        return out
        for s in (1, -1):
            for i in range(1, 5):
                b, mid, t = A["fingers.L"][i]
                mid = np.array([s * mid[0], mid[1], mid[2]])
                dd = _len(p - mid)
                out += 0.00005 * np.exp(-(dd / 0.0007) ** 2)
        return out

    return det
