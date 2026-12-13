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


# ============================================================================ v2 design (SPEC §20b)
# Simple, chubby, bead-eyed quadruped. Rest pose: standing on all fours, facing -Y (glTF +Z).

BASE = dict(chub=0.0, head=1.0, snout=1.0, ear=1.0)

# morph targets exported as var_<name>; the runtime blends them per rat (seeded by id)
VARIANTS = {
    "chef": dict(),
    "chubby": dict(chub=1.0),
    "slim": dict(chub=-0.7),
    "bighead": dict(head=1.14, snout=0.85),
}


def params(variant="chef"):
    p = dict(BASE)
    p.update(VARIANTS.get(variant, {}))
    return p


HEAD_PIVOT = np.array([0.0, -0.040, 0.048])
HEAD_K = 1.0
HAND_K = 1.0


def _sp(p, pivot, k):
    return tuple(np.asarray(pivot) + (np.asarray(p, float) - pivot) * k)


def anatomy(v="chef"):
    """Landmarks shared by sculpt and rig (identical for every variant: one skeleton)."""
    A = {}
    A["hips"] = (0.0, 0.030, 0.040)
    A["spine_01"] = (0.0, 0.012, 0.044)
    A["spine_02"] = (0.0, -0.006, 0.046)
    A["chest"] = (0.0, -0.022, 0.046)
    A["neck"] = (0.0, -0.036, 0.047)
    A["head"] = (0.0, -0.046, 0.050)
    A["head_top"] = (0.0, -0.080, 0.047)  # head bone points forward along the skull
    A["jaw"] = (0.0, -0.060, 0.0395)
    A["jaw_tip"] = (0.0, -0.0740, 0.0382)
    A["nose"] = (0.0, -0.0698, 0.0462)
    A["nose_tip"] = (0.0, -0.0808, 0.0458)
    A["eye.L"] = (0.0128, -0.0655, 0.0560)
    A["eye_r"] = 0.0032  # v2.6: 1.4x bead, reads at ~10% frame height
    A["ear.L"] = (0.0148, -0.0450, 0.0668)  # ear_01 bone (frozen)
    # v2.7: the ear MESH sits 5 mm forward / 2 mm up of its bone so the ears frame the skull from the
    # high gameplay camera (critics: ears read as pink spots on the back); bone left frozen
    A["ear_mesh.L"] = (0.0148, -0.0500, 0.0688)
    A["brow.L"] = (0.0110, -0.0640, 0.0600)
    A["whiskers.L"] = (0.0058, -0.0745, 0.0436)
    # front leg (paw), standing
    A["shoulder.L"] = (0.0060, -0.0240, 0.0400)
    A["upper_arm.L"] = (0.0168, -0.0320, 0.0315)
    A["forearm.L"] = (0.0190, -0.0225, 0.0160)
    A["hand.L"] = (0.0172, -0.0365, 0.0055)
    A["hand_end.L"] = (0.0172, -0.0465, 0.0028)
    fingers = {}
    for i, (dx, ang) in enumerate([(-0.0026, -28), (-0.0009, -9), (0.0009, 9), (0.0026, 28)]):
        a = math.radians(ang)
        d = np.array([math.sin(a), -math.cos(a), -0.12])
        d /= np.linalg.norm(d)
        b = np.array([0.0172 + dx, -0.0445, 0.0032])
        fingers[i + 1] = (tuple(b), tuple(b + d * 0.0022), tuple(b + d * 0.0042))
    A["fingers.L"] = fingers
    A["prop.L"] = (0.0172, -0.0410, 0.0026)
    # hind leg: haunch, knee forward, heel down, long plantigrade foot
    A["thigh.L"] = (0.0160, 0.0300, 0.0330)
    A["shin.L"] = (0.0205, 0.0170, 0.0200)
    A["foot.L"] = (0.0195, 0.0400, 0.0060)
    A["toe.L"] = (0.0195, 0.0150, 0.0030)
    A["toe_end.L"] = (0.0195, 0.0060, 0.0022)
    # ~body length, gentle S-curve, tip lifted
    A["tail_ctrl"] = [(0, 0.062, 0.040), (0, 0.078, 0.031), (0, 0.093, 0.016), (-0.002, 0.110, 0.0060), (0.004, 0.130, 0.0028), (0.016, 0.148, 0.0025), (0.026, 0.165, 0.0036), (0.025, 0.180, 0.0080)]
    A["tail_pts"] = catmull(A["tail_ctrl"], 15)
    return A


def _anatomy_unscaled(v="chef"):
    return anatomy(v)


def tail_radius(t):
    # v2.6: thicker tail (critics: the tail is what says 'rat' at gameplay distance)
    return 0.0052 * (1 - t) ** 0.85 + 0.0007


def tail_curve(A, n):
    """Tail centreline resampled uniformly by arc length: (pts, radii, arc)."""
    dense = catmull(A["tail_ctrl"], 600)
    seg = np.linalg.norm(np.diff(dense, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1]
    s = np.linspace(0, L, n)
    pts = np.stack([np.interp(s, cum, dense[:, i]) for i in range(3)], -1)
    radii = tail_radius(s / L)
    pts[:, 2] = np.maximum(pts[:, 2], radii)
    return pts, radii, s


def snout_offset(sn, droop=0.0):
    return np.array([0, -0.010 * (sn - 1), -0.002 * droop])


def lip_curve(A, sn=1.0, droop=0.0, n=7):
    """Small mouth under the nose: right corner -> centre -> left corner."""
    off = snout_offset(sn, droop)
    half = [np.array([0.0, -0.0782, 0.0404]), np.array([0.0026, -0.0766, 0.0400]), np.array([0.0046, -0.0742, 0.0397]), np.array([0.0058, -0.0716, 0.0401])]
    pts = [p * np.array([-1, 1, 1]) for p in half[::-1]] + half[1:]
    return np.array([p + off * (1 - abs(p[0]) / 0.0058) for p in pts])


def mirror(p):
    return (-p[0], p[1], p[2])


def build_ops(variant="chef", detail=True):
    """Returns (ops, extras). ops: list of dicts {op, prim, k, bone, region}."""
    P = params(variant)
    A = anatomy(variant)
    ops = []

    def add(prim, k, bone, region="fur", op="add"):
        ops.append(dict(op=op, prim=prim, k=k, bone=bone, region=region))

    c = P["chub"]
    wx = 1 + 0.22 * c  # chubbiness widens and deepens the bean, mostly at the rump
    wz = 1 + 0.12 * c
    # ---------------- body: a soft bean, widest at the rump, no neck
    # v2.1 (user: "a bit too chubby"): ~17% slimmer, slightly longer torso, soft waist between ribcage and rump
    add(Ell((0, 0.031, 0.0415 - 0.002 * c), (0.0298 * wx, 0.0335 * (1 + 0.06 * c), 0.0335 * wz)), 0.0, "hips")
    add(Ell((0, 0.004, 0.0385 - 0.002 * c), (0.0226 * (1 + 0.26 * c), 0.0280, 0.0268 * wz)), 0.020, "spine_01")
    add(Ell((0, -0.019, 0.0380), (0.0170 * (1 + 0.14 * c), 0.0205, 0.0215 * (1 + 0.06 * c))), 0.016, "chest")
    # ---------------- head: rounded cone with a short blunt muzzle
    hs, sn = P["head"], P["snout"]
    hp = HEAD_PIVOT
    hd = lambda q: tuple(hp + (np.asarray(q, float) - hp) * hs)
    add(Ell(hd((0, -0.0510, 0.0520)), (0.0200 * hs, 0.0205 * hs, 0.0198 * hs), rot=(8, 0, 0)), 0.020, "head")
    nose_c = np.array(hd(A["nose_tip"])) + snout_offset(sn) * hs
    mroot = np.array(hd((0, -0.0600, 0.0465)))
    add(Squash(Cone(mroot, nose_c + np.array([0, 0.0034, -0.0004]), 0.0145 * hs, 0.0072 * hs), mroot, (0.96, 1, 1)), 0.011, "head")
    for s in (1, -1):
        add(Ell(np.array(hd((s * 0.0105, -0.0665, 0.0435))) + snout_offset(sn) * 0.5, (0.0090 * hs, 0.0098 * hs, 0.0084 * hs), rot=(0, 0, s * 15)), 0.0075, "head", "muzzle")
        # soft root under each ear so the ears grow out of the skull
        add(Ell(np.array(hd(np.array(A["ear_mesh.L"]) * np.array([s, 1, 1]) + np.array([-s * 0.0012, 0.0010, -0.0030]))), (0.0052, 0.0048, 0.0040)), 0.0045, "head")
    jt = np.array(hd(A["jaw_tip"])) + snout_offset(sn) * 0.85
    add(Cone(np.array(hd(A["jaw"])) + np.array([0, 0, 0.0008]), jt + np.array([0, 0.0015, 0.0012]), 0.0052 * hs, 0.0024 * hs), 0.0055, "jaw", "muzzle")
    lc = np.array([np.array(hd(q)) for q in lip_curve(A, 1.0)]) + 0 * snout_offset(sn)
    lc = lc + np.array([snout_offset(sn) * hs * (1 - abs(q[0]) / 0.0058) for q in lip_curve(A)])
    for i in range(len(lc) - 1):
        add(Cone(lc[i], lc[i + 1], 0.00035, 0.00035), 0.0006, "jaw", "lip", op="sub")
    er = A["eye_r"]
    for s in (1, -1):
        e = np.array(hd(A["eye.L"])) * np.array([s, 1, 1])
        add(Ell(e, (er * 1.05,) * 3), 0.0010, "head", "socket", op="sub")
    # ---------------- front legs and paws (small, pink below the wrist)
    for s in (1, -1):
        m = lambda q: np.array((s * q[0], q[1], q[2]))
        S = ".L" if s > 0 else ".R"
        add(Ell(m((0.0155, -0.0310, 0.0300)), (0.0075 * wx ** 0.5, 0.0085, 0.0105)), 0.008, "shoulder" + S)
        add(Cone(m(A["upper_arm.L"]), m(A["forearm.L"]), 0.0070, 0.0056), 0.007, "upper_arm" + S)
        add(Cone(m(A["forearm.L"]), m(A["hand.L"]), 0.0054, 0.0036), 0.005, "forearm" + S)
        add(Ell(m((0.0172, -0.0405, 0.0030)), (0.0042, 0.0060, 0.0024)), 0.0025, "hand" + S, "skin")
        for i in range(1, 5):
            b, mid, t = A["fingers.L"][i]
            add(Sweep([m(b), m(np.array(b) + (np.array(mid) - np.array(b)) * 0.7), m(np.array(b) + (np.array(t) - np.array(b)) * 0.65)], [0.0012, 0.0011, 0.0010]), 0.0014, "finger_%d_01%s" % (i, S), "skin")
    # ---------------- hind legs: haunch is part of the rump, long flat foot
    for s in (1, -1):
        m = lambda q: np.array((s * q[0], q[1], q[2]))
        S = ".L" if s > 0 else ".R"
        add(Ell(m((0.0170 * (1 + 0.1 * c), 0.0290, 0.0280)), (0.0118, 0.0185, 0.0185), rot=(25, 0, 0)), 0.012, "thigh" + S)
        add(Cone(m(A["shin.L"]), m((0.0195, 0.0390, 0.0075)), 0.0064, 0.0040), 0.006, "shin" + S)
        add(Cone(m((0.0193, 0.0400, 0.0032)), m((0.0196, 0.0160, 0.0034)), 0.0030, 0.0036), 0.0030, "foot" + S, "skin")
        add(Ell(m((0.0195, 0.0260, 0.0030)), (0.0038, 0.0110, 0.0028)), 0.0030, "foot" + S, "skin")
        for j, (ang, ln) in enumerate([(-28, 0.0038), (-11, 0.0055), (0, 0.0060), (11, 0.0055), (26, 0.0042)]):
            d = np.array([math.sin(math.radians(ang)) * s, -math.cos(math.radians(ang)), 0.0])
            base = m((0.0196, 0.0165, 0.0028)) + np.array([s * (j - 2) * 0.0016, 0, 0])
            tip = base + d * ln + np.array([0, 0, -0.0009])
            add(Sweep([base, base + d * ln * 0.5 + np.array([0, 0, 0.0003]), tip], [0.0011, 0.00095, 0.0008]), 0.0014, "toe" + S, "skin")
    # ---------------- tail
    tp, radii, _ = tail_curve(A, 40)
    add(Sweep(tp, list(radii)), 0.0090, "tail_01", "tail")
    extras = dict(lip=lc, eye_r=er, nose_c=nose_c, tail_pts=tp, tail_r=radii, jaw_tip=jt, head_scale=hs)
    return ops, extras


def scale_prim(pr, pivot, k):
    return pr


# --------------------------------------------------------------------------- evaluation


def eval_ops(ops, p, detail_fn=None, cull=None):
    """Evaluate the folded SDF at points p (N,3)."""
    d = np.full(len(p), 1.0)
    for o in ops:
        pr = o["prim"]
        if cull is not None:
            # skip primitives that cannot influence this batch
            c = pr.center()
            far = _len(cull[0] - c) - cull[1] - pr.bound * 1.25 - o["k"] - 0.010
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
