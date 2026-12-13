"""Separate detail meshes for the rat: eyes, corneas, eyelids, nose, ears,
teeth, whiskers, nails. All generated procedurally (numpy) in Blender coords
(metres, +Z up, rat faces -Y, +X = rat's left)."""
import math
import numpy as np

import rat_sdf


def _norm(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def grid_faces(nu, nv, wrap_u=False, wrap_v=False, offset=0):
    """Quads for a (nu x nv) vertex grid indexed i*nv+j."""
    F = []
    for i in range(nu - (0 if wrap_u else 1)):
        for j in range(nv - (0 if wrap_v else 1)):
            a = i * nv + j
            b = ((i + 1) % nu) * nv + j
            c = ((i + 1) % nu) * nv + (j + 1) % nv
            d = i * nv + (j + 1) % nv
            F.append((a + offset, b + offset, c + offset, d + offset))
    return F


class Part:
    def __init__(self, name, verts, faces, uvs=None, bone=None, weights=None, material=None, smooth=True):
        self.name, self.verts, self.faces = name, np.asarray(verts, float), faces
        self.uvs = uvs  # per-vertex uv (N,2)
        self.bone = bone  # rigid bone name, or None if weights given
        self.weights = weights  # dict bone -> per-vertex array
        self.material = material
        self.smooth = smooth
        self.shape_keys = {}  # name -> verts (N,3)


# ------------------------------------------------------------------ eye frame


def eye_frame(A, side):
    """(centre, F gaze, U up, X right-of-eye axis) for side +1 (.L) / -1 (.R)."""
    e = np.array(A["eye.L"]) * np.array([side, 1, 1])
    out = math.radians(11)
    F = _norm((side * math.sin(out), -math.cos(out), -0.08))
    U = _norm(np.array([0, 0, 1.0]) - F * F[2])
    X = np.cross(U, F)  # rotating +angle about X turns U toward F (closes an upper lid)
    return e, F, U, X


def lathe(profile, n, c, axis, ref):
    """Revolve profile [(rho, depth)] around axis through c. Returns verts, faces, (rho,phi)."""
    axis = _norm(axis)
    e1 = _norm(np.asarray(ref) - axis * (np.asarray(ref) @ axis))
    e2 = np.cross(axis, e1)
    V, polar = [], []
    for (rho, depth) in profile:
        for j in range(n):
            ph = 2 * math.pi * j / n
            V.append(c + axis * depth + rho * (math.cos(ph) * e1 + math.sin(ph) * e2))
            polar.append((rho, ph))
    F = grid_faces(len(profile), n, wrap_v=True)
    return np.array(V), F, np.array(polar)


IRIS_DEG = 41.0


def make_eye(A, er, side):
    S = ".L" if side > 0 else ".R"
    c, F, U, X = eye_frame(A, side)
    ti = math.radians(IRIS_DEG)
    prof = []
    # front: flattened, slightly concave iris disc then sclera sphere to the back pole
    rho_i = er * math.sin(ti)
    for k in range(0, 9):
        rho = rho_i * k / 8.0
        depth = er * math.cos(ti) + 0.00022 * (1 - (rho / rho_i) ** 2) * -1 + 0.00002
        prof.append((max(rho, 1e-7), depth))
    for k in range(1, 23):
        th = ti + (math.pi * 0.97 - ti) * (k / 22.0) ** 1.15
        prof.append((er * math.sin(th), er * math.cos(th)))
    V, Fc, pol = lathe(prof, 40, c, F, U)
    # uv radius grows monotonically from the front pole (sin(theta) on the front half, then past 1 on
    # the back half) so no face ever interpolates back through the iris
    th = np.array([math.atan2(pol[i, 0], (V[i] - c) @ F) for i in range(len(V))])
    ruv = np.where(th < math.pi / 2, np.sin(th), 1 + (th - math.pi / 2) / (math.pi / 2) * 0.4)
    uv = np.stack([0.5 + 0.5 * ruv * np.cos(pol[:, 1]), 0.5 + 0.5 * ruv * np.sin(pol[:, 1])], -1)
    eye = Part("eye" + S, V, Fc, uv, bone="eye" + S, material="EYE_eye")
    # cornea: transparent bulged cap
    prof = []
    tc = ti + math.radians(9)
    for k in range(0, 13):
        a = tc * k / 12.0
        bulge = 0.00020 * math.cos(min(a / tc, 1) * math.pi / 2) ** 2
        r = er * 1.004 + bulge
        prof.append((max(r * math.sin(a), 1e-7), r * math.cos(a)))
    V2, F2, pol2 = lathe(prof, 40, c, F, U)
    uv2 = np.stack([0.5 + 0.5 * pol2[:, 0] / er * np.cos(pol2[:, 1]), 0.5 + 0.5 * pol2[:, 0] / er * np.sin(pol2[:, 1])], -1)
    cornea = Part("cornea" + S, V2, F2, uv2, bone="eye" + S, material="EYE_cornea")
    return eye, cornea


def iris_texture(size=512, seed=3):
    """RGBA: R iris fibre luminance, G iris mask, B pupil mask, A sclera detail."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:size, 0:size] / (size - 1) * 2 - 1
    r = np.sqrt(x * x + y * y)
    ph = np.arctan2(y, x)
    ri = math.sin(math.radians(IRIS_DEG))  # iris edge in uv-radius units (eye r = 1)
    rp = ri * 0.47
    rn = r / ri
    # fibres: sum of angular noise bands stretched radially
    fib = np.zeros_like(r)
    for k, amp in ((60, 0.35), (130, 0.25), (260, 0.18), (31, 0.3)):
        phase = rng.uniform(0, 2 * np.pi, 8)
        wob = sum(np.sin(ph * k * (1 + 0.07 * m) + phase[m] + rn * rng.uniform(1, 4)) for m in range(3)) / 3
        fib += amp * wob
    fib = 0.5 + 0.5 * np.tanh(fib * 1.3)
    # crypts: dark blobs in the mid iris
    crypt = np.zeros_like(r)
    for _ in range(26):
        a = rng.uniform(0, 2 * np.pi)
        rr = rng.uniform(0.55, 0.85) * ri
        cx, cy = rr * math.cos(a), rr * math.sin(a)
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
        crypt += np.exp(-(d / rng.uniform(0.012, 0.03)) ** 2) * rng.uniform(0.3, 0.7)
    lum = fib * 0.55 + 0.25
    lum *= 1 - np.clip(crypt, 0, 0.6)
    collar = np.exp(-((rn - 0.62) / 0.07) ** 2)  # collarette ring, lighter
    lum += collar * 0.25
    limbal = np.clip((rn - 0.80) / 0.2, 0, 1) ** 1.5  # dark limbal ring
    lum *= 1 - 0.75 * limbal
    lum *= 0.75 + 0.25 * np.clip((rn - 0.47) / 0.15, 0, 1)  # darker near the pupil edge
    iris_m = np.clip((ri - r) / 0.012 + 0.5, 0, 1)
    pupil_m = np.clip((rp - r) / 0.006 + 0.5, 0, 1)
    # sclera: faint warm veins toward the edge, soft shading
    veins = np.zeros_like(r)
    for _ in range(14):
        a0 = rng.uniform(0, 2 * np.pi)
        wig = rng.uniform(-0.25, 0.25)
        ang = a0 + wig * np.sin(r * 9 + a0)
        dphi = np.abs(np.angle(np.exp(1j * (ph - ang))))
        veins += np.exp(-(dphi * r / 0.005) ** 2) * np.clip((r - 0.75) / 0.25, 0, 1)
    scl = np.clip(veins, 0, 1)
    img = np.stack([np.clip(lum, 0, 1), iris_m, pupil_m, scl], -1)
    return img


# ------------------------------------------------------------------ eyelids


def make_lid(A, er, side, upper=True, nchi=36, npsi=16):
    S = ".L" if side > 0 else ".R"
    c, F, U, X = eye_frame(A, side)
    ri, ro = er + 0.00036, er + 0.00074
    if upper:
        psi_back, psi_edge = -70.0, 45.0
    else:
        psi_back, psi_edge = 250.0, 139.0
    tilt = 7.0 * side  # outer corner droop
    th = ro - ri
    V = []
    rows = 0
    chis = np.linspace(math.radians(4), math.radians(176), nchi)
    # profile: list of (dpsi_from_edge_deg, radius)  outer back->edge, rim, inner edge->back
    prof = []
    span = psi_edge - psi_back
    for k in range(npsi):
        t = k / (npsi - 1)
        prof.append((psi_back + span * (t ** 0.8), ro))
    rim_n = 7
    mid = (ri + ro) / 2
    for k in range(1, rim_n):
        a = math.pi * k / rim_n
        dpsi_rad = math.sin(a) * th * 0.55 / er
        prof.append((psi_edge + math.copysign(math.degrees(dpsi_rad), span), mid + math.cos(a) * th / 2))
    for k in range(npsi):
        t = 1 - k / (npsi - 1)
        prof.append((psi_back + span * (t ** 0.8), ri))
    for chi in chis:
        # lid edge follows a tilt: psi offset varies across chi
        dpsi = tilt * math.cos(chi) * (1 if upper else -0.6)
        # almond opening: toward the eye corners (~58 deg from the gaze) the lid edges run to the
        # equator and past it, so both lids overlap and cover the exposed side of the eyeball
        off = abs(math.degrees(chi) - 90.0)
        f = min(1.0, max(0.0, (off - 22.0) / (58.0 - 22.0)))
        f = f * f * (3 - 2 * f)
        dpsi += ((96.0 if upper else 84.0) - psi_edge) * f
        for (psi, rad) in prof:
            p = math.radians(psi + (dpsi if abs(psi - psi_back) > 1e-6 else 0) * min(1, abs(psi - psi_back) / max(abs(span), 1)))
            d = math.cos(chi) * X + math.sin(chi) * (math.cos(p) * U + math.sin(p) * F)
            V.append(c + d * rad)
    np_ = len(prof)
    Fc = grid_faces(nchi, np_, wrap_v=True)
    if not upper:
        Fc = [f[::-1] for f in Fc]
    V = np.array(V)
    # uv: (chi, psi) normalised — lids are short-fur coloured, uv only for masks
    uv = np.array([(i / (nchi - 1), j / (np_ - 1)) for i in range(nchi) for j in range(np_)])
    part = Part(("lid_upper" if upper else "lid_lower") + S, V, Fc, uv, bone=("lid_upper" if upper else "lid_lower") + S, material="FUR_lid")
    # short fur on the outer sheet only, fading to bare at the lid margin
    fl = []
    for i in range(nchi):
        for j in range(np_):
            if j < npsi:
                t = j / (npsi - 1)
                fl.append(max(0.0, min(1.0, (1 - t) / 0.35)) * min(1.0, math.sin(chis[i]) * 2.5))
            else:
                fl.append(0.0)
    part.furlen = np.array(fl)
    # blink shape key: rotate about eye X axis so edges meet slightly below centre
    ang = math.radians(50.0 if upper else -42.0)
    part.shape_keys["blink" + ("_L" if side > 0 else "_R")] = rotate_about(V, c, X, ang)
    # expression helpers
    if upper:
        part.shape_keys["brow_angry"] = rotate_about(V, c, X, math.radians(12))
        part.shape_keys["brow_up"] = rotate_about(V, c, X, math.radians(-6))
        part.shape_keys["smile"] = V.copy()
    else:
        part.shape_keys["smile"] = rotate_about(V, c, X, math.radians(-10))
    return part


def rotate_about(V, c, axis, ang):
    axis = _norm(axis)
    q = V - c
    cos, sin = math.cos(ang), math.sin(ang)
    return c + q * cos + np.cross(axis, q) * sin + np.outer(q @ axis, axis) * (1 - cos)


# ------------------------------------------------------------------ nose (small SDF sculpt)


def nose_sdf(nc, scale=1.0):
    E, Cn, smin, smax = rat_sdf.Ell, rat_sdf.Cone, rat_sdf.smin, rat_sdf.smax
    k = scale
    E0, Cn0 = E, Cn
    E = lambda c, r, rot=None: E0(nc + (np.asarray(c) - nc) * k, np.asarray(r) * k, rot)
    Cn = lambda a, b, ra, rb: Cn0(nc + (np.asarray(a) - nc) * k, nc + (np.asarray(b) - nc) * k, ra * k, rb * k)
    bulb = E(nc, (0.0064, 0.0058, 0.0052), rot=(-12, 0, 0))
    top = E(nc + np.array([0, 0.0022, 0.0012]), (0.0052, 0.0050, 0.0044), rot=(-12, 0, 0))
    nostrils = []
    for s in (1, -1):
        # comma-shaped nostril slits on the lower front sides
        a = nc + np.array([s * 0.0020, -0.0050, -0.0012])
        b = nc + np.array([s * 0.0042, -0.0028, -0.0006])
        nostrils.append(Cn(a, b, 0.00078, 0.00042))
    philtrum = Cn(nc + np.array([0, -0.0058, -0.0010]), nc + np.array([0, -0.0042, -0.0058]), 0.00045, 0.00030)

    def f(p, cull=None):
        d = smin(bulb(p), top(p), 0.004)
        for n in nostrils:
            d = smax(d, -n(p), 0.0011)
        d = smax(d, -philtrum(p), 0.0008)
        return d

    return f


# ------------------------------------------------------------------ ears


def make_ear(A, side, scale=0.9, nr=14, nphi=40):
    S = ".L" if side > 0 else ".R"
    base = np.array(A.get("ear_mesh.L", A["ear.L"])) * np.array([side, 1, 1])
    # v2.6: tilted out and back so the near ear no longer covers the cheek/eye in a high 3/4 view
    up = _norm((side * 0.50, 0.30, 0.81))
    nrm = _norm((side * 0.66, -0.74, 0.10))  # concave side faces forward-out (~42 deg out)
    nrm = _norm(nrm - up * (nrm @ up))
    lat = np.cross(up, nrm)
    H = 0.0150 * scale  # half height
    Wd = 0.0142 * scale
    cen = base + up * (H * 0.78)
    V, UV, tw = [], [], []

    def surf(rho, ph, sgn):
        # cupped disc; thickness tapers to a rounded rim
        x = Wd * rho * math.cos(ph)
        y = H * rho * math.sin(ph)
        # slightly wider/rounder top, pinched base
        if y < 0:
            x *= 1 - 0.35 * (-y / H) ** 1.5
        cup = -0.0085 * (1 - rho ** 2) * scale  # a bowl, not a disc
        fold = 0.0012 * max(0, -math.sin(ph)) * rho  # base folds forward a bit
        th = (0.00042 + 0.00045 * (1 - rho ** 2)) * scale
        p = cen + lat * x + up * y + nrm * (cup + fold) + nrm * th * sgn * 0.5
        return p

    # front (concave, pink) and back (fur) sheets + rounded rim
    for sgn in (1, -1):
        for i in range(nr):
            rho = (i / (nr - 1)) ** 0.85 * 0.985
            for j in range(nphi):
                ph = 2 * math.pi * j / nphi
                V.append(surf(rho, ph, sgn))
                UV.append((0.5 + 0.5 * rho * math.cos(ph) * 0.5 + (0 if sgn > 0 else 0.5), 0.5 + 0.5 * rho * math.sin(ph)))
                tw.append((rho * math.sin(ph) + 1) * 0.5)
    for j in range(nphi):
        ph = 2 * math.pi * j / nphi
        V.append(cen + lat * (Wd * math.cos(ph) * (1 - (0.35 * (max(0, -math.sin(ph))) ** 1.5))) + up * H * math.sin(ph) + nrm * (0.0012 * max(0, -math.sin(ph))))
        UV.append((0.5, 0.5))
        tw.append((math.sin(ph) + 1) * 0.5)
    V = np.array(V)
    n1 = nr * nphi
    Fc = []
    # front sheet faces outward along +nrm
    for f in grid_faces(nr, nphi, wrap_v=True):
        Fc.append(f)
    for f in grid_faces(nr, nphi, wrap_v=True, offset=n1):
        Fc.append(f[::-1])
    rim0 = 2 * n1
    for j in range(nphi):
        a, b = (nr - 1) * nphi + j, (nr - 1) * nphi + (j + 1) % nphi
        Fc.append((a, rim0 + j, rim0 + (j + 1) % nphi, b)[::-1])
        Fc.append((n1 + a, n1 + b, rim0 + (j + 1) % nphi, rim0 + j)[::-1])
    # orientation fix-up happens in Blender (recalc normals)
    # weights: ear_01 at the base half, ear_02 at the top
    h = np.array([((v - base) @ up) / (2 * H) for v in V])
    w2 = np.clip((h - 0.25) / 0.45, 0, 1)
    w2 = w2 * w2 * (3 - 2 * w2)
    side_mask = np.zeros(len(V))
    side_mask[:n1] = 1.0  # 1 = front/inner pink sheet
    p = Part("ear" + S, V, Fc, np.array(UV), weights={"ear_01" + S: 1 - w2, "ear_02" + S: w2}, material="SKIN_ear")
    # back sheet: short velvety fur, thinning toward the rim
    rho_all = np.array([((i / (nr - 1)) ** 0.85) for s_ in (0, 1) for i in range(nr) for j in range(nphi)] + [1.0] * nphi)
    p.furlen = np.zeros(len(V))  # ear backs: velvet shading only (shells read as glitter at this scale)
    p.furlen[-nphi:] = 0
    p.inner = side_mask
    p.frame = (cen, up, nrm, lat, H, Wd)
    return p


# ------------------------------------------------------------------ teeth, whiskers, nails


def round_box(c, half, r, R=None):
    c = np.asarray(c, float)
    half = np.asarray(half, float)

    def f(p, cull=None):
        q = p - c
        if R is not None:
            q = q @ R
        q = np.abs(q) - half + r
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(np.max(q, axis=1), 0) - r

    return f


def make_whiskers(A, side, n=8, seed=5):
    """Tapered curved tubes from the whisker pad. Returns Part."""
    rng = np.random.default_rng(seed + (0 if side > 0 else 11))
    S = ".L" if side > 0 else ".R"
    pad = np.array(A["whiskers.L"]) * np.array([side, 1, 1])
    V, Fc = [], []
    seg, around = 12, 4
    for k in range(n):
        row = k % 3
        col = k // 3
        root = pad + 0.7 * np.array([side * (0.0012 + 0.0006 * col), -0.0026 + 0.0022 * col + 0.0006 * row, 0.0016 - 0.0014 * row])
        L = rng.uniform(0.024, 0.034) * (1.0 - 0.10 * row)
        elev = math.radians(18 - 16 * row + rng.uniform(-4, 4))
        swing = math.radians(-12 + 24 * col / 2 + rng.uniform(-6, 6))
        d = _norm((side * math.cos(elev) * math.cos(swing), math.sin(swing) * 1.0 + 0.15, math.sin(elev)))
        r0 = 0.00012
        pts = []
        for i in range(seg + 1):
            t = i / seg
            p = root + d * L * t + np.array([0, 0.004 * t * t, -0.007 * t * t])  # sweep back, droop
            pts.append(p)
        pts = np.array(pts)
        T = np.gradient(pts, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        base = len(V)
        for i in range(seg + 1):
            t = i / seg
            r = r0 * (1 - t) ** 0.8 + 0.000012
            nrm = _norm(np.cross(T[i], (0, 0, 1)))
            bn = np.cross(T[i], nrm)
            for j in range(around):
                a = 2 * math.pi * j / around
                V.append(pts[i] + r * (math.cos(a) * nrm + math.sin(a) * bn))
        for f in grid_faces(seg + 1, around, wrap_v=True, offset=base):
            Fc.append(f)
    V = np.array(V)
    uv = np.zeros((len(V), 2))
    p = Part("whiskers" + S, V, Fc, uv, bone="whiskers" + S, material="SKIN_whisker")
    return p


# ------------------------------------------------------------------ accessories


def surface_radius(f, o, d, tmax=0.06):
    """Distance along ray o + t d (starting inside) to the SDF zero crossing."""
    lo, hi = 0.0, tmax
    for _ in range(40):
        m = (lo + hi) / 2
        if f(np.array([o + d * m]))[0] < 0:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def band(f, centre, normal, up_dir, width, clearance, n=72, rows=5, thickness=0.00045, width_fn=None):
    """A cloth band hugging the surface f around an axis: closed loop of `rows` rows, two-sided."""
    normal = _norm(normal)
    e1 = _norm(np.asarray(up_dir) - normal * (np.asarray(up_dir) @ normal))
    e2 = np.cross(normal, e1)
    V = []
    for i in range(n):
        a = 2 * math.pi * i / n
        d = math.cos(a) * e1 + math.sin(a) * e2
        w = width if width_fn is None else width_fn(a)
        for r in range(rows):
            off = (r / (rows - 1) - 0.5) * w
            o = centre + normal * off
            t = surface_radius(f, o, d)
            V.append(o + d * (t + clearance))
    V = np.array(V)
    return V, rows


def shell_from_grid(V, nu, nv, wrap_u, thickness, outward):
    """Thicken a (nu x nv) grid surface into a closed-edge slab. outward: (N,3) directions."""
    Vo = V + outward * thickness * 0.5
    Vi = V - outward * thickness * 0.5
    allV = np.vstack([Vo, Vi])
    F = list(grid_faces(nu, nv, wrap_u=wrap_u))
    F += [f[::-1] for f in grid_faces(nu, nv, wrap_u=wrap_u, offset=nu * nv)]
    off = nu * nv
    # side walls along the v edges
    for j in (0, nv - 1):
        for i in range(nu - (0 if wrap_u else 1)):
            a, b = i * nv + j, ((i + 1) % nu) * nv + j
            q = (a, b, b + off, a + off)
            F.append(q if j == 0 else q[::-1])
    if not wrap_u:
        for i in (0, nu - 1):
            for j in range(nv - 1):
                a, b = i * nv + j, i * nv + j + 1
                q = (a, b, b + off, a + off)
                F.append(q[::-1] if i == 0 else q)
    return allV, F


def torus(c, axis, R, r, nu=40, nv=8):
    axis = _norm(axis)
    e1 = _norm(np.cross(axis, [0, 0, 1.0]) if abs(axis[2]) < 0.9 else np.cross(axis, [1.0, 0, 0]))
    e2 = np.cross(axis, e1)
    V = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        ra = math.cos(a) * e1 + math.sin(a) * e2
        for j in range(nv):
            b = 2 * math.pi * j / nv
            V.append(c + ra * (R + r * math.cos(b)) + axis * r * math.sin(b))
    return np.array(V), list(grid_faces(nu, nv, wrap_u=True, wrap_v=True))


def tube(pts, r, nv=8):
    pts = np.asarray(pts, float)
    T = np.gradient(pts, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    V = []
    for i, p in enumerate(pts):
        n1 = _norm(np.cross(T[i], [0, 0, 1.0]) if abs(T[i][2]) < 0.95 else np.cross(T[i], [1.0, 0, 0]))
        n2 = np.cross(T[i], n1)
        for j in range(nv):
            b = 2 * math.pi * j / nv
            V.append(p + r * (math.cos(b) * n1 + math.sin(b) * n2))
    return np.array(V), list(grid_faces(len(pts), nv, wrap_v=True))
