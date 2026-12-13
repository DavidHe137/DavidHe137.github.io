"""Mocap -> rat dance clips: analysis, time-warp to 123 BPM, loop, and the rat pose solve.

Pure numpy (runs inside Blender's Python and in `python3 -I`). The Blender driver
`dance_mocap.py` only writes keyframes, exports and renders.

Conventions: armature space of the rat (Blender: +X left, -Y forward, +Z up, metres).
Rotations are 3x3 matrices or quaternions (w, x, y, z). D-space (see the animation track's
anim_lib.py and src/characters/rig.js retargetClips): world rotation of a bone =
D_total(bone) @ R_rest(bone); the pose basis Blender stores is R_rest^-1 @ D_local @ R_rest
with D_local = D_total(parent)^-1 @ D_total(bone).
"""
import json
import math

import numpy as np

import dance_mocap_io as mio

BPM = 123.0
BEAT = 60.0 / BPM
FPS = 30


# ----------------------------------------------------------------------------------
# quaternion helpers (w, x, y, z)
# ----------------------------------------------------------------------------------
def m2q(M):
    M = np.asarray(M)
    sh = M.shape[:-2]
    M = M.reshape(-1, 3, 3)
    q = np.zeros((len(M), 4))
    for i, m in enumerate(M):
        t = m[0, 0] + m[1, 1] + m[2, 2]
        if t > 0:
            s = math.sqrt(t + 1.0) * 2
            q[i] = [0.25 * s, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s]
        elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
            s = math.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
            q[i] = [(m[2, 1] - m[1, 2]) / s, 0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s]
        elif m[1, 1] > m[2, 2]:
            s = math.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
            q[i] = [(m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s]
        else:
            s = math.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
            q[i] = [(m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s]
    q /= np.linalg.norm(q, axis=-1, keepdims=True)
    return q.reshape(sh + (4,))


def q2m(q):
    q = np.asarray(q, float)
    q = q / np.linalg.norm(q, axis=-1, keepdims=True)
    w, x, y, z = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    return np.stack([
        np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
        np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
        np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)


def qcontinuous(q, axis=0):
    """flip signs along time so consecutive quats are in the same hemisphere"""
    q = q.copy()
    for i in range(1, q.shape[axis]):
        a = np.take(q, i, axis)
        b = np.take(q, i - 1, axis)
        d = np.sum(a * b, -1)
        sl = [slice(None)] * q.ndim
        sl[axis] = i
        q[tuple(sl)] = np.where((d < 0)[..., None], -a, a)
    return q


def qslerp(a, b, t):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    t = np.asarray(t, float)[..., None]
    d = np.sum(a * b, -1, keepdims=True)
    b = np.where(d < 0, -b, b)
    d = np.abs(d)
    lin = d > 0.9995
    th = np.arccos(np.clip(d, -1, 1))
    s = np.sin(th)
    s = np.where(s < 1e-9, 1, s)
    r = np.where(lin, a + t * (b - a), (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / s)
    return r / np.linalg.norm(r, axis=-1, keepdims=True)


def rot_log(R):
    cos = np.clip((np.trace(R, axis1=-2, axis2=-1) - 1) / 2, -1, 1)
    th = np.arccos(cos)
    v = np.stack([R[..., 2, 1] - R[..., 1, 2], R[..., 0, 2] - R[..., 2, 0], R[..., 1, 0] - R[..., 0, 1]], -1)
    s = np.sin(th)[..., None]
    ax = v / np.maximum(2 * s, 1e-9)
    return ax * th[..., None]


def rot_exp(v):
    return mio.axis_angle_v(np.asarray(v, float))


def rot_scale(R, k):
    """scale a rotation's angle by k"""
    return rot_exp(rot_log(R) * k)


def yaw_of(R):
    """heading of the forward axis (-Y) after R, radians about +Z (0 = facing -Y)"""
    f = R @ np.array([0, -1.0, 0])
    return np.arctan2(f[..., 0], -f[..., 1])  # rz(a) @ (0,-1,0) == f


def rz(a):
    return mio.rz_v(np.asarray(a, float))


def gauss_smooth(x, sigma, axis=0, wrap=False):
    if sigma <= 0:
        return x
    r = int(3 * sigma) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    x = np.moveaxis(np.asarray(x, float), axis, 0)
    n = len(x)
    if wrap:
        idx = (np.arange(-r, n + r)) % n
    else:
        idx = np.clip(np.arange(-r, n + r), 0, n - 1)
    xp = x[idx]
    out = np.zeros_like(x)
    for i, w in enumerate(k):
        out += w * xp[i:i + n]
    return np.moveaxis(out, 0, axis)


# ----------------------------------------------------------------------------------
# Rat rest data
# ----------------------------------------------------------------------------------
class RatRest:
    def __init__(self, path):
        d = json.load(open(path))
        self.names = list(d.keys())
        self.parent = {n: d[n]["parent"] for n in d}
        self.head = {n: np.array(d[n]["head"]) for n in d}
        self.tail = {n: np.array(d[n]["tail"]) for n in d}
        self.R = {n: q2m(d[n]["q"]) for n in d}
        order, seen = [], set()

        def visit(n):
            if n in seen:
                return
            if self.parent[n]:
                visit(self.parent[n])
            seen.add(n)
            order.append(n)
        for n in self.names:
            visit(n)
        self.order = order
        self.children = {n: [c for c in self.names if self.parent[c] == n] for n in self.names}

    def dir(self, n):
        v = self.tail[n] - self.head[n]
        return v / np.linalg.norm(v)

    def length(self, n):
        return float(np.linalg.norm(self.tail[n] - self.head[n]))

    def canon_dirs(self):
        return {n: self.dir(n) for n in mio.CANON}

    def fk(self, Dtot, hips_pos):
        """Dtot: {bone: [F,3,3]} (missing -> parent's), hips_pos [F,3] -> head/tail positions"""
        F = len(hips_pos)
        I = np.tile(np.eye(3), (F, 1, 1))
        Dt, H, T = {}, {}, {}
        for n in self.order:
            p = self.parent[n]
            Dt[n] = Dtot.get(n, Dt[p] if p else I)
            if n == "root":
                H[n] = np.tile(self.head[n], (F, 1))
            elif n == "hips":
                H[n] = hips_pos
            else:
                H[n] = H[p] + (Dt[p] @ (self.head[n] - self.head[p]))
            T[n] = H[n] + Dt[n] @ (self.tail[n] - self.head[n])
        return Dt, H, T


# ----------------------------------------------------------------------------------
# Analysis on the canonical source motion
# ----------------------------------------------------------------------------------
def ci(n):
    return mio.CANON.index(n)


def normalise_floor(c):
    toes = np.minimum(c.T[:, ci("toe.L"), 2], c.T[:, ci("toe.R"), 2])
    heels = np.minimum(c.P[:, ci("foot.L"), 2], c.P[:, ci("foot.R"), 2])
    floor = np.percentile(np.minimum(toes, heels), 3)
    c.P[..., 2] -= floor
    c.T[..., 2] -= floor
    return c


def leg_length(c):
    a = np.linalg.norm(c.P[:, ci("shin.L")] - c.P[:, ci("thigh.L")], axis=-1)
    b = np.linalg.norm(c.P[:, ci("foot.L")] - c.P[:, ci("shin.L")], axis=-1)
    return float(np.median(a + b))


def onset_signal(c):
    """per-frame 'hit' strength: hips bottoming out + foot strikes (both peak on dance beats)"""
    fps = c.fps
    hz = gauss_smooth(c.P[:, 0, 2], fps * 0.02)
    acc = np.gradient(np.gradient(hz)) * fps * fps
    o = np.maximum(acc, 0)
    o /= (np.percentile(o, 95) + 1e-9)
    for s in "LR":
        f = c.P[:, ci("foot." + s)]
        v = np.linalg.norm(np.gradient(gauss_smooth(f, fps * 0.015), axis=0), axis=-1) * fps
        dv = np.maximum(-np.gradient(v) * fps, 0)  # deceleration
        low = f[:, 2] < np.percentile(f[:, 2], 40) + 0.03
        st = dv * low
        o += 0.7 * st / (np.percentile(st, 95) + 1e-9)
    # elbows/hands hits (locking, popping)
    for s in "LR":
        h = c.T[:, ci("hand." + s)]
        v = np.linalg.norm(np.gradient(gauss_smooth(h, fps * 0.015), axis=0), axis=-1) * fps
        dv = np.maximum(-np.gradient(v) * fps, 0)
        o += 0.3 * dv / (np.percentile(dv, 95) + 1e-9)
    return gauss_smooth(o, fps * 0.02)


def fit_beats(o, fps, bpm_lo, bpm_hi, t0=0.0, t1=None):
    """comb fit: best (period, phase) over the onset signal; returns (bpm, phase_s, score)"""
    n = len(o)
    t1 = n / fps if t1 is None else t1
    best = (0, 0, -1)
    for bpm in np.arange(bpm_lo, bpm_hi, 0.1):
        p = 60.0 / bpm
        for ph in np.arange(0, p, 1.0 / fps):
            ts = np.arange(t0 + ph, t1, p)
            idx = np.clip((ts * fps).round().astype(int), 0, n - 1)
            sc = o[idx].mean()
            if sc > best[2]:
                best = (bpm, ph + t0, sc)
    return best


def refine_beats(o, fps, bpm, phase, t0, t1, win=0.08):
    """per-beat refinement: move each grid beat to the local onset centroid (±win s)"""
    p = 60.0 / bpm
    ts = np.arange(phase, t1 + p, p)
    ts = ts[ts >= t0 - p]
    out = []
    for t in ts:
        a, b = int((t - win) * fps), int((t + win) * fps) + 1
        a, b = max(a, 0), min(b, len(o))
        if b - a < 3:
            out.append(t)
            continue
        w = o[a:b] - o[a:b].min()
        tt = np.arange(a, b) / fps
        c = (w * tt).sum() / (w.sum() + 1e-9) if w.sum() > 1e-6 else t
        out.append(0.5 * t + 0.5 * c)  # half-way to the onset: keep the grid's regularity
    return np.array(out)


# ----------------------------------------------------------------------------------
# Sampling, time-warp and loop
# ----------------------------------------------------------------------------------
class Track:
    """resampled source motion: per canonical joint D quats, P/T positions, at arbitrary times"""

    def __init__(self, c):
        self.c = c
        self.fps = c.fps
        D = c.D()
        self.q = qcontinuous(m2q(D), 0)
        self.P = c.P
        self.T = c.T
        self.n = len(D)

    def sample(self, ts):
        x = np.clip(np.asarray(ts) * self.fps, 0, self.n - 1.000001)
        i = np.floor(x).astype(int)
        f = x - i
        q = qslerp(self.q[i], self.q[i + 1], np.broadcast_to(f[:, None], self.q[i].shape[:-1]))
        P = self.P[i] + (self.P[i + 1] - self.P[i]) * f[:, None, None]
        T = self.T[i] + (self.T[i + 1] - self.T[i]) * f[:, None, None]
        return q, P, T


def snap_phase(f, snap, hold=0.18, power=2.0):
    """pose-to-pose accent: hold the beat pose briefly, then accelerate into the next beat"""
    if snap <= 0:
        return f
    g = np.where(f < hold, 0.0, ((f - hold) / (1 - hold)) ** power)
    return f * (1 - snap) + g * snap


def warp_times(src_beats, k0, nbeats, fps=FPS, pre=0.0, snap=0.0, hits=(), clip_beats=None):
    """target frame times -> source times. src_beats: refined beat times; k0: index of the
    clip's first beat. Piecewise linear between beats so every accent lands on a beat."""
    nf = int(round(nbeats * BEAT * fps))
    tt = np.arange(-int(round(pre * BEAT * fps)), nf + 1) / fps
    kb = tt / BEAT + k0
    kb_i = np.clip(np.floor(kb).astype(int), 0, len(src_beats) - 2)
    f = kb - kb_i
    if hits:
        n = clip_beats or nbeats
        kk = np.floor(tt / BEAT + 1e-9).astype(int) % n
        hit = np.isin(kk, list(hits))
        nxt = np.isin((kk + 1) % n, list(hits))
        g = np.where(hit, snap_phase(f, 1.0, hold=0.32, power=2.0),
                     np.where(nxt, snap_phase(f, 1.0, hold=0.10, power=2.8), snap_phase(f, snap)))
        f = g
    else:
        f = snap_phase(f, snap)
    return tt, src_beats[kb_i] + (src_beats[kb_i + 1] - src_beats[kb_i]) * f


def loop_score(trk, src_beats, k0, nbeats):
    """pose distance between the clip start and the beat right after its end (lower = better)"""
    if k0 + nbeats >= len(src_beats):
        return 1e9
    qa, Pa, _ = trk.sample([src_beats[k0]])
    qb, Pb, _ = trk.sample([src_beats[k0 + nbeats]])
    d = np.abs(np.sum(qa * qb, -1))
    ang = 2 * np.arccos(np.clip(d, -1, 1))
    w = np.ones(len(mio.CANON))
    w[0] = 3
    rel = lambda P: P - P[:, :1]
    pd = np.linalg.norm(rel(Pa)[0, :, :2] - rel(Pb)[0, :, :2], axis=-1).mean() / 0.1
    return float((ang[0] * w).sum() / w.sum() + 0.5 * pd)


def build_clip(c, src_beats, k0, nbeats, xfade_beats=1.0, snap=0.0, hits=()):
    """time-warp the segment [k0, k0+nbeats) to 123 BPM at 30 fps and make it loop.

    Returns dict(q[F,J,4] D quats, P[F,J,3], T[F,J,3]) with F = nbeats*BEAT*FPS frames
    (frame F would equal frame 0)."""
    trk = Track(c)
    nf = int(round(nbeats * BEAT * FPS))
    tt, ts = warp_times(src_beats, k0, nbeats, snap=snap, hits=hits)
    ts = ts[:nf]
    q, P, T = trk.sample(ts)
    # loop cross-fade: the last xfade beats blend toward the motion that *precedes* the start,
    # shifted by one loop, so frame nf == frame 0 exactly.
    nx = int(round(xfade_beats * BEAT * FPS))
    if nx > 0:
        _, ts_pre = warp_times(src_beats, k0 - xfade_beats, xfade_beats, snap=snap, hits=[(h + xfade_beats) % nbeats for h in hits] if hits else (), clip_beats=nbeats) if k0 - xfade_beats >= 0 else (None, None)
        if ts_pre is not None:
            qp, Pp, Tp = trk.sample(ts_pre[:nx])
            # root positions: express the pre-roll relative to its own end so it joins the start
            for i in range(nx):
                w = 0.5 - 0.5 * math.cos(math.pi * (i + 1) / (nx + 1))  # ease 0..1
                j = nf - nx + i
                q[j] = qslerp(q[j], qp[i], np.full(q.shape[1], w))
                # translation: align the pre-roll so its last frame meets frame 0's position
                shift = P[0, 0] - Pp[-1, 0] if i == nx - 1 else None
                Pa, Ta = P[j], T[j]
                off = (P[nf - 1, 0] - Pp[i, 0]) * 0  # keep travel; blend body-relative shape
                relb = Pp[i] - Pp[i, :1]
                rela = Pa - Pa[:1]
                rel = rela * (1 - w) + relb * w
                P[j] = Pa[:1] + rel
                T[j] = Pa[:1] + (Ta - Pa[:1]) * (1 - w) + (Tp[i] - Pp[i, :1]) * w
    return dict(q=q, P=P, T=T, src_t=ts, nf=nf, RT=c.RT)


def make_in_place(clip, keep_sway=1.0, turn_tol=0.6):
    """remove the global travel (linear root drift) and heading drift so the loop is seamless.
    Returns travel (x right, z forward, metres in source scale) and turn."""
    q, P, T, nf = clip["q"], clip["P"], clip["T"], clip["nf"]
    D = q2m(q)
    # heading of the hips over the clip, unwrapped
    yaw = np.unwrap(yaw_of(D[:, 0]))
    # facing: rotate so the mean heading is forward; distribute end-start drift linearly
    end_yaw = yaw[-1] + (yaw[-1] - yaw[-2])  # extrapolate one frame = loop point
    drift = end_yaw - yaw[0]
    if abs(drift) > turn_tol:
        print(f"  warning: heading drift {math.degrees(drift):.0f} deg; flattened")
    fr = np.arange(nf) / nf
    corr = -(yaw.mean() + drift * (fr - fr.mean()))
    Rc = rz(corr)
    D = Rc[:, None] @ D
    hips = P[:, 0].copy()
    P = np.einsum("fij,fkj->fki", Rc, P - hips[:, None]) + 0
    T = np.einsum("fij,fkj->fki", Rc, T - hips[:, None])
    # root track: rotate the hips path by the mean heading only, then remove linear drift
    R0 = rz(-yaw.mean())
    hp = hips @ R0.T
    end = hp[-1] + (hp[-1] - hp[-2])
    lin = (end - hp[0])
    hp_flat = hp - np.outer(fr, lin)
    hp_flat[:, :2] -= hp_flat[:, :2].mean(0)
    hp_flat[:, :2] *= keep_sway
    P = P + hp_flat[:, None]
    T = T + hp_flat[:, None]
    clip["q"] = qcontinuous(m2q(D), 0)
    clip["P"], clip["T"] = P, T
    travel = [float(-lin[0]), float(-lin[1])]  # x right is -X(left) ... see meta writer
    return dict(travel_src=lin[:2].tolist(), drift=float(drift))


def contacts(clip, fps=FPS, h_tol=0.035, v_tol=0.6):
    """per foot planted flags (source scale): sole near its floor level and moving slowly"""
    out = {}
    for s in "LR":
        a = clip["P"][:, ci("foot." + s)]
        b = clip["P"][:, ci("toe." + s)]
        h = np.minimum(a[:, 2] - np.percentile(a[:, 2], 5), b[:, 2] - np.percentile(b[:, 2], 5))
        n = len(a)
        def spd(x):
            xw = np.concatenate([x[-3:], x, x[:3]])
            return gauss_smooth(np.linalg.norm(np.gradient(xw[:, :2], axis=0)[3:-3], axis=-1) * fps, 1.0, wrap=True)
        v = np.minimum(spd(a), spd(b))  # ball pivots (twist, charleston swivel) still count
        plant = (h < h_tol) & (v < v_tol)
        plant = _morph(plant, 2)
        out[s] = plant
    return out


def _morph(b, k):
    b = b.astype(float)
    n = len(b)
    idx = (np.arange(-k, n + k)) % n
    sm = np.array([b[idx[i:i + 2 * k + 1]].mean() for i in range(n)])
    return sm > 0.5


def ranges_in_beats(flags, fps=FPS):
    n = len(flags)
    out = []
    i = 0
    while i < n:
        if flags[i]:
            j = i
            while j < n and flags[j]:
                j += 1
            out.append([round(i / fps / BEAT, 2), round(j / fps / BEAT, 2)])
            i = j
        else:
            i += 1
    return out


def accents(clip, fps=FPS, nbeats=8):
    """hips bottoming + foot strikes on the warped clip, snapped to half beats"""
    hz = clip["P"][:, 0, 2]
    hzw = np.concatenate([hz, hz, hz])
    acc = np.gradient(np.gradient(gauss_smooth(hzw, 1.0)))[len(hz):2 * len(hz)] * fps * fps
    strength = np.zeros(nbeats * 2)
    for k in range(nbeats * 2):
        f = int(round(k * 0.5 * BEAT * fps)) % len(hz)
        a, b = max(f - 2, 0), min(f + 3, len(hz))
        strength[k] = max(acc[a:b].max(), 0)
    thr = np.percentile(strength, 60)
    res = [k * 0.5 for k in range(nbeats * 2) if strength[k] >= thr and strength[k] > 0]
    return res, strength


# ----------------------------------------------------------------------------------
# Rat solve: source clip (in place, 30 fps, human metres) -> rat D_total per bone
# ----------------------------------------------------------------------------------
AIST_BPM = {"HO": [110, 115, 120, 125, 130, 135]}
AIST_BPM_DEFAULT = [80, 90, 100, 110, 120, 130]


def aist_bpm(name):
    g = name.split("_")[0][1:]
    m = int(name.split("_m")[1][2])
    return AIST_BPM.get(g, AIST_BPM_DEFAULT)[m]


def _frame(y, perp):
    y = y / np.linalg.norm(y, axis=-1, keepdims=True)
    z = perp - np.sum(perp * y, -1, keepdims=True) * y
    z = z / np.maximum(np.linalg.norm(z, axis=-1, keepdims=True), 1e-9)
    x = np.cross(y, z)
    return np.stack([x, y, z], -1)


def _tile3(x):
    return np.concatenate([x, x, x], 0)


def _mid(x, n):
    return x[n:2 * n]


def spring_periodic(drive, k=0.35, damp=0.25, passes=3):
    """damped spring x'' = k (drive - x) - damp x' on a looping signal (runs over 3 loops)."""
    n = len(drive)
    d = np.concatenate([drive] * passes, 0)
    x = np.zeros_like(d)
    v = np.zeros_like(d[0])
    xc = d[0].copy()
    for i in range(len(d)):
        a = k * (d[i] - xc) - damp * v
        v = v + a
        xc = xc + v
        x[i] = xc
    return x[(passes - 1) * n:]


def shift_periodic(x, frames):
    """delay a looping signal by a (fractional) number of frames"""
    n = len(x)
    t = (np.arange(n) - frames) % n
    i0 = np.floor(t).astype(int)
    f = (t - i0)[(...,) + (None,) * (x.ndim - 1)]
    return x[i0] * (1 - f) + x[(i0 + 1) % n] * f


def solve_rat(clip, rest, opt):
    """clip: dict(q,P,T,nf) in source units, in place & looping. Returns dict(D, hips, contacts...)"""
    o = dict(bounce=1.5, sway=1.0, spine=1.25, head_damp=0.3, head_lag=2.0, head_max=0.25, nod=0.14,
             tail_amp=2.3, tail_lift=1.0, ear_amp=4.0, hip_tilt=0.85, accents=[], leg_lift=1.4,
             beat_bounce=0.014, crouch=0.009, reach_max=0.88, body_margin=0.010, jack=0.0, push=0.6, wrist_break=0.22,
             arm_out=1.25, arm_open=0.16, arm_lift=1.7, arm_raise=0.15, shrug=0.6, head_level=0.9,
             hand_lag=1.5, nbeats=8, hit_push=0.7)
    o.update(opt or {})
    nf = clip["nf"]
    q, P, T = clip["q"][:nf], clip["P"][:nf], clip["T"][:nf]
    Ds = q2m(q)
    J = {n: k for k, n in enumerate(mio.CANON)}
    src_leg = o["src_leg"]
    rat_reach = np.linalg.norm(rest.head["foot.L"] - rest.head["thigh.L"])
    s = rat_reach / (src_leg * 0.985)
    I = np.tile(np.eye(3), (nf, 1, 1))
    Dt = {}

    # --- hips & spine -------------------------------------------------------------
    Dh = rot_scale(Ds[:, J["hips"]], o["hip_tilt"])
    Dt["hips"] = Dh
    prev = Dh
    o["_pulse_pre"] = None
    for n in ("spine_01", "spine_02", "chest"):
        loc = np.swapaxes(Ds[:, J[mio.CANON[J[n] - 1]]], -1, -2) @ Ds[:, J[n]]
        Dt[n] = prev @ loc  # pushed below once the hit envelope exists
        prev = Dt[n]
    # beat clock helpers: dip (pelvis down on each beat) and accent pulse
    tb = np.arange(nf) / FPS / BEAT
    ph = tb - np.floor(tb)
    amp = np.where(np.floor(tb) % 2 == 0, 1.0, 0.7)
    dip = np.where(ph < 0.55, (np.cos(np.pi * ph / 0.55) * 0.5 + 0.5) ** 1.5, 0) * amp
    pre = np.where(ph > 0.8, (np.sin(np.pi * (ph - 0.8) / 0.2)) * 0.15, 0) * amp  # anticipation rise
    dip = gauss_smooth(dip - pre, 0.8, wrap=True)
    pulse = np.zeros(nf)
    fr = np.arange(nf)
    hold_f = 0.32 * BEAT * FPS
    for a in o.get("hits", []):
        fa = a * BEAT * FPS
        dd = (fr - fa + nf / 2) % nf - nf / 2
        env = np.where(dd < 0, np.exp(-0.5 * (dd / 1.6) ** 2),
                       np.where(dd <= hold_f, 1.0, np.exp(-0.5 * ((dd - hold_f) / 2.5) ** 2)))
        pulse += env - 0.2 * np.exp(-0.5 * ((dd - hold_f - 5) / 2.0) ** 2)  # hit, hold, settle
    for a in o.get("pickups", []):
        fa = a * BEAT * FPS
        dd = (fr - fa + nf / 2) % nf - nf / 2
        pulse -= 0.7 * np.exp(-0.5 * (dd / 2.0) ** 2)  # anticipation: rise and open before the hit
    o["_dip"], o["_pulse"] = dip, pulse
    k = o["spine"] * (1 + o["hit_push"] * np.maximum(pulse, 0))
    prev = Dt["hips"]
    for n in ("spine_01", "spine_02", "chest"):
        loc = np.swapaxes(Ds[:, J[mio.CANON[J[n] - 1]]], -1, -2) @ Ds[:, J[n]]
        Dt[n] = prev @ rot_exp(rot_log(loc) * k[:, None])
        prev = Dt[n]
    # head: the body leads, the head follows (drag), only a little of the human head motion,
    # clamped; it nods on the beat a couple of frames late
    hl = np.swapaxes(Ds[:, J["chest"]], -1, -2) @ Ds[:, J["head"]]
    v = rot_log(hl) * o["head_damp"]
    nv = np.linalg.norm(v, axis=-1, keepdims=True)
    v = v / np.maximum(nv, 1e-9) * (o["head_max"] * np.tanh(nv / o["head_max"]))
    v = spring_periodic(shift_periodic(v, o["head_lag"]), k=0.45, damp=0.55)
    v[:, 0] += o["nod"] * shift_periodic(dip, 2.0) + 0.12 * shift_periodic(pulse, -1.0)
    o["_head_v"] = v
    # shoulders (clavicles): damped shrugs; arms are solved by IK after the legs
    for sd in "LR":
        loc = np.swapaxes(Ds[:, J["chest"]], -1, -2) @ Ds[:, J[f"shoulder.{sd}"]]
        Dt[f"shoulder.{sd}"] = Dt["chest"] @ rot_scale(loc, 0.6)
        # shrug the clavicle up when the captured hand is high (helps short arms read overhead)
        hz_rel = (P[:, J[f"hand.{sd}"], 2] - P[:, J[f"upper_arm.{sd}"], 2]) / 0.5
        lift = np.clip(hz_rel, 0, 1) * o["shrug"]
        sgn = 1.0 if sd == "L" else -1.0
        Dt[f"shoulder.{sd}"] = rot_exp(np.outer(lift, [0, -sgn, 0])) @ Dt[f"shoulder.{sd}"]

    # --- hips position -------------------------------------------------------------
    ankle_h = np.median(np.minimum(P[:, J["foot.L"], 2], P[:, J["foot.R"], 2]))
    h0 = src_leg * 0.985 + ankle_h
    hz = P[:, 0, 2]
    hips = np.tile(rest.head["hips"], (nf, 1)).astype(float)
    hips[:, 2] += s * (hz - h0) * o["bounce"]
    hips[:, :2] += s * P[:, 0, :2] * o["sway"]
    hips[:, 2] -= o["beat_bounce"] * (dip + 0.4 * np.maximum(pulse, 0)) + o["crouch"]
    # optional chest "jack" (house): chest pumps forward on the beat, back on the and
    jk = o["jack"] * gauss_smooth(np.cos(2 * np.pi * ph) * amp, 1.0, wrap=True)
    sq = rot_exp(np.outer(dip * 0.20 + 0.14 * pulse + jk, [1, 0, 0]))
    Dt["hips"] = rot_exp(np.outer(-0.5 * jk, [1, 0, 0])) @ Dt["hips"]  # chest bows forward on the down
    for n in list(Dt):
        if n not in ("hips", "spine_01"):
            Dt[n] = sq @ Dt[n]  # rotates the whole upper body about spine_02
    # head follows the (now final) chest with drag
    cq = qcontinuous(m2q(Dt["chest"]), 0)
    clag = q2m(qslerp(cq, shift_periodic(cq, 3.0), np.full(nf, 0.5)))
    Dt["neck"] = Dt["chest"] @ rot_exp(o["_head_v"] * 0.4)
    Dt["head"] = clag @ rot_exp(o["_head_v"])
    Hh = Dt["head"]
    f = Hh @ np.array([0, -1.0, 0])
    pitch = np.arctan2(f[:, 2], np.linalg.norm(f[:, :2], axis=-1))  # + = looking up
    side = Hh @ np.array([1.0, 0, 0])
    roll = np.arcsin(np.clip(side[:, 2], -1, 1))
    yawv = np.arctan2(f[:, 0], -f[:, 1])
    lat = np.stack([np.cos(yawv), np.sin(yawv), np.zeros(nf)], 1)  # world left axis of the face
    fw = np.stack([np.sin(yawv), -np.cos(yawv), np.zeros(nf)], 1)
    corr = rot_exp(lat * (pitch * o["head_level"])[:, None]) @ rot_exp(fw * (-roll * 0.5 * o["head_level"])[:, None])
    Dt["head"] = corr @ Hh
    Dt["neck"] = q2m(qslerp(m2q(Dt["chest"]), m2q(Dt["head"]), np.full(nf, 0.4)))

    # --- legs ----------------------------------------------------------------------
    con = contacts(dict(P=P, T=T), FPS)
    none = ~(con["L"] | con["R"])
    if none.any():
        lowL = P[:, J["foot.L"], 2] <= P[:, J["foot.R"], 2]
        con["L"] = con["L"] | (none & lowL)
        con["R"] = con["R"] | (none & ~lowL)
    cw = {sd: gauss_smooth(con[sd].astype(float), 1.2, wrap=True) for sd in "LR"}
    foot_z0 = rest.head["foot.L"][2]
    legs = {}
    for it in range(2):
        _, H, _ = rest.fk(Dt, hips)
        need_drop = np.zeros(nf)
        for sd in "LR":
            th, sh, ft, to = f"thigh.{sd}", f"shin.{sd}", f"foot.{sd}", f"toe.{sd}"
            Hj = H[th]
            src_vec = P[:, J[ft]] - P[:, J[th]]
            rest_vec = rest.head[ft] - rest.head[th]
            A = Hj + s * src_vec * np.array([1, 1, o["leg_lift"]]) + (rest_vec - s * np.array([0, 0, -src_leg * 0.985]))
            # floor & plant: z from the source ankle height above the floor
            az = foot_z0 + s * (P[:, J[ft], 2] - ankle_h) * o["leg_lift"]
            A[:, 2] = np.maximum(az, foot_z0)
            # foot lock over each contact island (seamless across the loop seam)
            w = cw[sd]
            flags = con[sd]
            lockxy = A[:, :2].copy()
            if flags.any() and not flags.all():
                st = int(np.argmin(flags))  # start scanning from a non-contact frame
                idx = [(st + i) % nf for i in range(nf)]
                i = 0
                while i < nf:
                    if flags[idx[i]]:
                        j = i
                        while j < nf and flags[idx[j]]:
                            j += 1
                        isl = [idx[k] for k in range(i, j)]
                        lockxy[isl] = A[isl, :2].mean(0)
                        i = j
                    else:
                        i += 1
            elif flags.all():
                lockxy[:] = A[:, :2].mean(0)
            A[:, :2] = A[:, :2] * (1 - w[:, None]) + lockxy * w[:, None]
            A[:, 2] = A[:, 2] * (1 - w) + foot_z0 * w
            a, b = rest.length(th), rest.length(sh)
            d = np.linalg.norm(A - Hj, axis=-1)
            need_drop = np.maximum(need_drop, d - 0.97 * (a + b))
            legs[sd] = (A, Hj, a, b)
        if need_drop.max() <= 1e-5:
            break
        hips[:, 2] -= gauss_smooth(np.maximum(need_drop, 0), 1.5, wrap=True) * 1.05
    for sd in "LR":
        th, sh, ft, to = f"thigh.{sd}", f"shin.{sd}", f"foot.{sd}", f"toe.{sd}"
        A, Hj, a, b = legs[sd]
        dvec = A - Hj
        d = np.clip(np.linalg.norm(dvec, axis=-1), 1e-5, 0.97 * (a + b))
        u = dvec / np.linalg.norm(dvec, axis=-1, keepdims=True)
        A = Hj + u * d[:, None]
        # pole: source knee direction blended with the hips' forward
        Pk = P[:, J[sh]]
        Ph, Pa = P[:, J[th]], P[:, J[ft]]
        line = Pa - Ph
        lu = line / np.linalg.norm(line, axis=-1, keepdims=True)
        kp = (Pk - Ph) - np.sum((Pk - Ph) * lu, -1, keepdims=True) * lu
        kn = np.linalg.norm(kp, axis=-1, keepdims=True)
        fwd = Dt["hips"] @ np.array([0, -1.0, 0])
        kdir = np.where(kn > 0.02, kp / np.maximum(kn, 1e-9), fwd)
        pole = 0.6 * kdir + 0.4 * fwd
        x = (a * a - b * b + d * d) / (2 * d)
        h = np.sqrt(np.maximum(a * a - x * x, 0))
        pp = pole - np.sum(pole * u, -1, keepdims=True) * u
        pp = pp / np.maximum(np.linalg.norm(pp, axis=-1, keepdims=True), 1e-9)
        K = Hj + u * x[:, None] + pp * h[:, None]
        # rest frames
        rH, rK, rA = rest.head[th], rest.head[sh], rest.head[ft]
        ru = (rA - rH) / np.linalg.norm(rA - rH)
        rpp = (rK - rH) - np.dot(rK - rH, ru) * ru
        rpp /= np.linalg.norm(rpp)
        Fr_th = _frame(rest.dir(th), rpp)
        Fr_sh = _frame(rest.dir(sh), rpp)
        Dt[th] = _frame(K - Hj, pp) @ Fr_th.T
        Dt[sh] = _frame(A - K, pp) @ Fr_sh.T
        # feet: flat with the source heading when planted, source rotation (softened) in the air
        Dsf = Ds[:, J[ft]]
        yaw = yaw_of(Dsf)
        flat = rz(yaw)
        air = rot_scale(Dsf @ np.swapaxes(flat, -1, -2), 0.6) @ flat
        w = cw[sd]
        qf = qslerp(m2q(air), m2q(flat), w)
        Dt[ft] = q2m(qf)
        Dst = Ds[:, J[to]]
        toel = np.swapaxes(Dsf, -1, -2) @ Dst
        Dt[to] = Dt[ft] @ rot_scale(toel, 0.5 * (1 - w)[:, None] * 0 + 0.5)
        # keep the toe flat while planted
        Dt[to] = q2m(qslerp(m2q(Dt[to]), m2q(Dt[ft]), w))
    # --- arms: hand-position intent relative to the chest, IK, kept clear of head/belly ---
    _arm_ik(Dt, hips, rest, P, Ds, J, o, nf)
    # --- arm collisions with head / muzzle / belly ------------------------------------
    _fix_arms(Dt, hips, rest)
    # --- tail & ears ------------------------------------------------------------------
    _tail(Dt, hips, rest, o, nf)
    _ears(Dt, rest, o, nf)
    return dict(D=Dt, hips=hips, contacts=con, scale=s)


def _soften_arms(Dt, o, nf):
    fwd = np.array([0, -1.0, 0])
    for sd in "LR":
        ua, fa, ha = f"upper_arm.{sd}", f"forearm.{sd}", f"hand.{sd}"
        sg = 1 if sd == "L" else -1
        u = Dt[ua] @ np.array([sg, 0, 0.0])  # rest arm points along ±X
        f = Dt[fa] @ np.array([sg, 0, 0.0])
        ang = np.arccos(np.clip(np.sum(u * f, -1), -1, 1))
        ax = np.cross(u, f)
        n = np.linalg.norm(ax, axis=-1, keepdims=True)
        chest_fwd = Dt["chest"] @ fwd
        dflt = np.cross(u, chest_fwd)
        dflt /= np.maximum(np.linalg.norm(dflt, axis=-1, keepdims=True), 1e-9)
        ax = np.where(n > 0.08, ax / np.maximum(n, 1e-9), dflt)
        need = np.maximum(o["elbow_min"] - ang, 0)
        need = gauss_smooth(need, 1.0, wrap=True)
        R = rot_exp(ax * need[:, None])
        # rotate forearm (and hand) about the elbow: totals are left-multiplied in world
        hand_loc = np.swapaxes(Dt[fa], -1, -2) @ Dt[ha]
        Dt[fa] = R @ Dt[fa]
        # wrist: break toward the bend side, lagging the forearm (overlap)
        v = rot_log(hand_loc)
        v = spring_periodic(shift_periodic(v, o["hand_lag"]), k=0.4, damp=0.5)
        brk = rot_exp(np.tile(np.array([0, sg * o["wrist_break"], 0]), (nf, 1)))  # palm-down droop
        Dt[ha] = Dt[fa] @ brk @ rot_exp(v)


def _arm_ik(Dt, hips, rest, P, Ds, J, o, nf):
    _, H, _ = rest.fk(Dt, hips)
    dip, pulse = o["_dip"], o["_pulse"]
    for sd in "LR":
        sg = 1.0 if sd == "L" else -1.0
        ua, fa, ha = f"upper_arm.{sd}", f"forearm.{sd}", f"hand.{sd}"
        Ss, Es, Ws = P[:, J[ua]], P[:, J[fa]], P[:, J[ha]]
        Lsrc = np.median(np.linalg.norm(Es - Ss, axis=-1) + np.linalg.norm(Ws - Es, axis=-1))
        DcT = np.swapaxes(Ds[:, J["chest"]], -1, -2)
        rel = np.einsum("fij,fj->fi", DcT, Ws - Ss) / Lsrc
        erel = np.einsum("fij,fj->fi", DcT, Es - Ss) / Lsrc
        # rat arms are short next to a big head: open the gesture up and out
        rel = rel * np.array([o["arm_out"], 1.0, 1.0])
        rel[:, 0] = rel[:, 0] + sg * o["arm_open"]
        rel[:, 2] = rel[:, 2] * o["arm_lift"] + o["arm_raise"]
        # accent push: exaggerate the hand's deviation from its average place on hits
        mean = rel.mean(0)
        rel = mean + (rel - mean) * (1 + o["push"] * pulse)[:, None]
        n = np.linalg.norm(rel, axis=-1, keepdims=True)
        rel = rel / np.maximum(n, 1e-9) * np.minimum(n, o["reach_max"])  # never a locked elbow
        a = float(np.linalg.norm(rest.head[fa] - rest.head[ua]))
        b = float(np.linalg.norm(rest.head[ha] - rest.head[fa]))
        Lr = a + b
        Dc = Dt["chest"]
        S = H[ua]
        W = S + np.einsum("fij,fj->fi", Dc, rel * Lr)
        ru = rel / np.maximum(np.linalg.norm(rel, axis=-1, keepdims=True), 1e-9)
        ep = erel - np.sum(erel * ru, -1, keepdims=True) * ru
        ep = ep / np.maximum(np.linalg.norm(ep, axis=-1, keepdims=True), 1e-9)
        dflt = np.array([sg * 0.5, 0.35, -1.0])
        dflt /= np.linalg.norm(dflt)
        pole_l = 0.55 * ep + 0.45 * dflt  # chest-local: elbows hang out, back and down (appeal)
        pole = np.einsum("fij,fj->fi", Dc, pole_l)
        W = gauss_smooth(W - S, 0.8, wrap=True) + S
        pole = gauss_smooth(pole, 1.2, wrap=True)
        # keep hand/forearm/elbow out of the head (muzzle) and belly proxies
        for f in range(nf):
            for it in range(6):
                K = _ik_knee(S[f], W[f], pole[f], a, b)
                moved = False
                for spheres, bone, mul in ((HEAD_SPHERES, "head", 1.0), (BODY_SPHERES, "chest", 1.0)):
                    for c, r in spheres:
                        cw_ = H[bone][f] + Dt[bone][f] @ (np.array(c) - rest.head[bone])
                        rr = r + ARM_R + (HEAD_MARGIN if bone == "head" else o["body_margin"])
                        for pt, kind in ((W[f], "w"), (0.5 * (W[f] + K), "w"), (K, "k")):
                            dv = pt - cw_
                            dd = np.linalg.norm(dv)
                            if dd < rr:
                                dirv = dv / max(dd, 1e-6)
                                if kind == "w":
                                    W[f] = W[f] + dirv * (rr - dd) * 1.1
                                else:
                                    pole[f] = pole[f] + dirv * 1.5
                                moved = True
                if not moved:
                    break
        # reach clamp again after pushing
        dvec = W - S
        dn = np.linalg.norm(dvec, axis=-1, keepdims=True)
        W = S + dvec / np.maximum(dn, 1e-9) * np.minimum(dn, o["reach_max"] * Lr)
        K = np.array([_ik_knee(S[f], W[f], pole[f], a, b) for f in range(nf)])
        down = np.array([0, 0, -1.0])
        Fr_ua = _frame(rest.dir(ua), down)
        Fr_fa = _frame(rest.dir(fa), down)
        u = (W - S) / np.maximum(np.linalg.norm(W - S, axis=-1, keepdims=True), 1e-9)
        pp = (K - S) - np.sum((K - S) * u, -1, keepdims=True) * u
        pp = pp / np.maximum(np.linalg.norm(pp, axis=-1, keepdims=True), 1e-9)
        Dt[ua] = _frame(K - S, pp) @ Fr_ua.T
        Dt[fa] = _frame(W - K, pp) @ Fr_fa.T
        # hand: a damped share of the captured wrist, lagging the forearm, with a soft break
        hl = np.swapaxes(Ds[:, J[fa]], -1, -2) @ Ds[:, J[ha]]
        v = rot_log(hl) * 0.6
        v = spring_periodic(shift_periodic(v, o["hand_lag"]), k=0.4, damp=0.5)
        brk = rot_exp(np.tile(np.array([0, sg * o["wrist_break"], 0]), (nf, 1)))
        Dt[ha] = Dt[fa] @ brk @ rot_exp(v)


def _ik_knee(Hj, A, pole, a, b):
    d = A - Hj
    dn = max(np.linalg.norm(d), 1e-6)
    u = d / dn
    dn = min(dn, 0.999 * (a + b))
    x = (a * a - b * b + dn * dn) / (2 * dn)
    h = math.sqrt(max(a * a - x * x, 0))
    pp = pole - np.dot(pole, u) * u
    pn = np.linalg.norm(pp)
    if pn < 1e-6:
        pp = np.cross(u, [0, 1.0, 0])
        pn = np.linalg.norm(pp)
    return Hj + u * x + pp / pn * h


HEAD_SPHERES = [((0.0, -0.005, 0.134), 0.029), ((0.0, -0.038, 0.132), 0.022), ((0.0, -0.062, 0.129), 0.014)]
BODY_SPHERES = [((0.0, 0.002, 0.045), 0.034), ((0.0, -0.002, 0.070), 0.031), ((0.0, -0.002, 0.090), 0.025)]
ARM_R = 0.006
HEAD_MARGIN = 0.011


def _arm_points(Dt, H, rest, sd, f):
    sh = H[f"upper_arm.{sd}"][f]
    el = sh + Dt[f"upper_arm.{sd}"][f] @ (rest.head[f"forearm.{sd}"] - rest.head[f"upper_arm.{sd}"])
    wr = el + Dt[f"forearm.{sd}"][f] @ (rest.head[f"hand.{sd}"] - rest.head[f"forearm.{sd}"])
    tip = wr + Dt[f"hand.{sd}"][f] @ (np.array(rest.tail[f"finger_3_02.{sd}"]) - rest.head[f"hand.{sd}"])
    return sh, [el, 0.5 * (el + wr), wr, 0.5 * (wr + tip), tip]


def _pen(pts, spheres, Dc, Pc, restc):
    worst = 0.0
    for c, r in spheres:
        cw = Pc + Dc @ (np.array(c) - restc)
        for p in pts:
            worst = max(worst, r + ARM_R - np.linalg.norm(p - cw))
    return worst


def _fix_arms(Dt, hips, rest):
    nf = len(hips)
    _, H, _ = rest.fk(Dt, hips)
    hc = rest.head["head"]
    cc = rest.head["chest"]
    for sd in "LR":
        ua, fa = f"upper_arm.{sd}", f"forearm.{sd}"
        fixes = np.zeros((nf, 3))
        for f in range(nf):
            def pen(R_extra, R_fore=np.eye(3)):
                Dua = R_extra @ Dt[ua][f]
                Dfa = R_extra @ R_fore @ Dt[fa][f]
                sh = H[ua][f]
                el = sh + Dua @ (rest.head[fa] - rest.head[ua])
                wr = el + Dfa @ (rest.head[f"hand.{sd}"] - rest.head[fa])
                tip = wr + (R_extra @ R_fore @ Dt[f"hand.{sd}"][f]) @ (rest.tail[f"finger_3_02.{sd}"] - rest.head[f"hand.{sd}"])
                pts = [el, 0.5 * (el + wr), wr, 0.5 * (wr + tip), tip]
                ph = _pen(pts, HEAD_SPHERES, Dt["head"][f], H["head"][f], hc) + HEAD_MARGIN
                pb = _pen(pts, BODY_SPHERES, Dt["chest"][f], H["chest"][f], cc)
                return max(ph, pb * 0.7)
            p0 = pen(np.eye(3))
            if p0 <= HEAD_MARGIN * 0 and p0 <= 0:
                continue
            # greedy search over small rotations of the whole arm about the shoulder
            best = (p0, np.zeros(3))
            v = np.zeros(3)
            for step in range(14):
                cur = best
                for ax in np.eye(3):
                    for sgn in (1, -1):
                        cand = v + ax * sgn * 0.09
                        pv = pen(rot_exp(cand)) + 0.002 * np.linalg.norm(cand)
                        if pv < cur[0]:
                            cur = (pv, cand)
                if cur[0] >= best[0]:
                    break
                best = cur
                v = cur[1]
                if best[0] <= 0.0005:
                    break
            fixes[f] = v
        if np.abs(fixes).max() == 0:
            continue
        # smooth the fixes over time (looping) so the correction eases in and out
        fx = gauss_smooth(fixes, 1.5, wrap=True)
        fx = np.maximum(np.abs(fx), np.abs(fixes)) * np.sign(fixes + fx)
        R = rot_exp(fx)
        for n in (ua, fa, f"hand.{sd}"):
            Dt[n] = R @ Dt[n]
        for k in range(1, 5):
            for j in range(1, 3):
                fn = f"finger_{k}_0{j}.{sd}"
                if fn in Dt:
                    Dt[fn] = R @ Dt[fn]


def _tail(Dt, hips, rest, o, nf):
    """tail: lifted happy arc, sways counter to the hips, a whip travels down on accents"""
    names = [f"tail_{i:02d}" for i in range(1, 15)]
    hx = hips[:, 0] - hips[:, 0].mean()
    hroll = rot_log(Dt["hips"])[:, 1]
    hyaw = yaw_of(Dt["hips"])
    drive = -(hx / 0.004) * 0.8 - hroll * 2.0 - hyaw * 1.0
    drive = spring_periodic(drive[:, None], k=0.25, damp=0.35)[:, 0]
    hz = hips[:, 2] - hips[:, 2].mean()
    vz = np.gradient(_tile3(hz))[nf:2 * nf] * FPS
    acc_pulse = np.zeros(nf)
    for a in o.get("accents", []):
        f = int(round(a * BEAT * FPS)) % nf
        acc_pulse[f] += 1.0
    lift_drive = spring_periodic((-vz / 0.05)[:, None] * 0.25 + acc_pulse[:, None] * 1.6, k=0.25, damp=0.35)[:, 0]
    base_pitch = [14, 8, 6, 5, 3, 1, 0, -1, -2, -3, -3, -3, -2, -1]  # degrees, local, + lifts
    YAW, PIT = [], []
    tb = np.arange(nf) / FPS / BEAT
    for i, n in enumerate(names):
        t = i / 13.0
        delay = 1.9 * i
        wave = np.sin(np.pi * tb - 0.55 * i) * math.radians(2.0 + 5.0 * t)  # always-on lazy S-wave (2 beats)
        YAW.append((shift_periodic(drive, delay) * math.radians(3.5 + 5.0 * t) + wave) * o["tail_amp"])
        pitch = math.radians(base_pitch[i] * o["tail_lift"] + (o.get("tail_base0", 0.0) if i == 0 else 0.0)) + shift_periodic(lift_drive, 0.9 * i) * math.radians(2.0 + 3.0 * t) * o["tail_amp"]
        PIT.append(pitch + shift_periodic(o["_dip"], 1.2 * i + 1) * math.radians(1.0 + 4.0 * t) * o["tail_amp"])
    base = np.radians(np.array(base_pitch) * o["tail_lift"])[:, None]
    base[0] += math.radians(o.get("tail_base0", 0.0))
    PIT = base + np.clip(np.array(PIT) - base, -math.radians(12), math.radians(12))  # never a rigid rod
    YAW = gauss_smooth(np.array(YAW), 1.2, axis=0)  # smooth along the chain: no kinks
    PIT = gauss_smooth(np.array(PIT), 1.0, axis=0)
    prev = Dt["hips"]
    for i, n in enumerate(names):
        Dt[n] = prev @ rz_axis(rest.R[n], YAW[i], PIT[i])
        prev = Dt[n]


def rz_axis(Rr, yaw, pitch):
    """armature-space delta for a rotation about the bone's rest X (pitch) and armature Z (yaw)"""
    xa = Rr[:, 0]
    # pitch about the bone's side axis, sign chosen so +pitch lifts the bone
    if xa[0] < 0:
        xa = -xa
    Rp = rot_exp(np.outer(pitch if np.ndim(pitch) else np.full(len(yaw), pitch), xa))
    Ry = rz(yaw)
    return Ry @ Rp


def _ears(Dt, rest, o, nf):
    """ears flop with follow-through: spring on the head's motion"""
    _, H, _ = rest.fk(Dt, np.tile(rest.head["hips"], (nf, 1)))
    hv = rot_log(Dt["head"])
    hp = H["head"]
    drive = np.concatenate([np.gradient(_tile3(hv), axis=0)[nf:2 * nf] * 8.0,
                            np.gradient(np.gradient(_tile3(hp[:, 2:3]), axis=0), axis=0)[nf:2 * nf] * 4000.0], 1)
    for sd in "LR":
        sg = 1 if sd == "L" else -1
        x = spring_periodic(drive, k=0.22, damp=0.28)
        # flop: rotate about the armature Y (outward) and X (back) axes, relative to head
        flop = np.stack([-x[:, 0] * 0.6 - x[:, 3] * 0.5, sg * (x[:, 3] * 0.6) + x[:, 1] * 0.5, x[:, 2] * 0.3], 1)
        dl = shift_periodic(o["_dip"], 2.5)
        flop = flop * o["ear_amp"]
        flop[:, 1] += sg * o.get("ear_droop", 0.7) * dl  # ears droop outward on the down-beat, recover late
        flop[:, 0] -= 0.4 * o.get("ear_droop", 0.7) * dl
        flop = np.clip(flop, -1.0, 1.0)
        e1 = Dt["head"] @ rot_exp(flop * 0.6)
        e2x = shift_periodic(flop, 1.5)
        e2 = e1 @ rot_exp(e2x * 0.5)
        Dt[f"ear_01.{sd}"] = e1
        Dt[f"ear_02.{sd}"] = e2


# ----------------------------------------------------------------------------------
# glb post-process: drop animation channels that never move away from the rest pose
# ----------------------------------------------------------------------------------
def prune_glb(src, dst, tol=1e-5):
    import struct
    data = open(src, "rb").read()
    magic, ver, total = struct.unpack_from("<III", data, 0)
    off = 12
    js, bin_ = None, b""
    while off < total:
        ln, typ = struct.unpack_from("<II", data, off)
        chunk = data[off + 8:off + 8 + ln]
        if typ == 0x4E4F534A:
            js = json.loads(chunk.decode())
        else:
            bin_ = chunk
        off += 8 + ln
    acc, bvs = js["accessors"], js["bufferViews"]
    CT = {5126: ("f", 4), 5123: ("H", 2), 5125: ("I", 4), 5121: ("B", 1)}
    NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}

    def read(ai):
        a = acc[ai]
        bv = bvs[a["bufferView"]]
        fmt, sz = CT[a["componentType"]]
        n = a["count"] * NC[a["type"]]
        o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(bin_, dtype={"f": np.float32, "H": np.uint16, "I": np.uint32, "B": np.uint8}[fmt],
                             count=n, offset=o).reshape(a["count"], NC[a["type"]])
    nodes = js["nodes"]
    for an in js.get("animations", []):
        keep = []
        for ch in an["channels"]:
            s = an["samplers"][ch["sampler"]]
            v = read(s["output"])
            node = nodes[ch["target"]["node"]]
            path = ch["target"]["path"]
            restv = {"rotation": node.get("rotation", [0, 0, 0, 1]), "translation": node.get("translation", [0, 0, 0]),
                     "scale": node.get("scale", [1, 1, 1])}[path]
            if path == "rotation":
                d = 1 - np.abs(v @ np.array(restv))
                moving = d.max() > tol
            else:
                moving = np.abs(v - np.array(restv)).max() > tol
            if moving or (path == "translation" and node.get("name") == "hips"):
                keep.append(ch)
        used = sorted(set(c["sampler"] for c in keep))
        remap = {o: i for i, o in enumerate(used)}
        an["samplers"] = [an["samplers"][i] for i in used]
        for c in keep:
            c["sampler"] = remap[c["sampler"]]
        an["channels"] = keep
    # rebuild accessors/bufferViews/bin with only referenced accessors
    ref = set()
    for an in js.get("animations", []):
        for s in an["samplers"]:
            ref.add(s["input"])
            ref.add(s["output"])
    for sk in js.get("skins", []):
        if "inverseBindMatrices" in sk:
            ref.add(sk["inverseBindMatrices"])
    order = sorted(ref)
    amap = {o: i for i, o in enumerate(order)}
    new_acc, new_bv, out = [], [], bytearray()
    for ai in order:
        a = dict(acc[ai])
        raw = read(ai).tobytes()
        while len(out) % 4:
            out.append(0)
        new_bv.append({"buffer": 0, "byteOffset": len(out), "byteLength": len(raw)})
        out += raw
        a["bufferView"] = len(new_bv) - 1
        a.pop("byteOffset", None)
        new_acc.append(a)
    for an in js.get("animations", []):
        for s in an["samplers"]:
            s["input"], s["output"] = amap[s["input"]], amap[s["output"]]
    for sk in js.get("skins", []):
        if "inverseBindMatrices" in sk:
            sk["inverseBindMatrices"] = amap[sk["inverseBindMatrices"]]
    js["accessors"], js["bufferViews"] = new_acc, new_bv
    js["buffers"] = [{"byteLength": len(out)}]
    jb = json.dumps(js, separators=(",", ":")).encode()
    while len(jb) % 4:
        jb += b" "
    while len(out) % 4:
        out.append(0)
    blob = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(jb) + 8 + len(out))
    blob += struct.pack("<II", len(jb), 0x4E4F534A) + jb + struct.pack("<II", len(out), 0x004E4942) + bytes(out)
    open(dst, "wb").write(blob)
    return sum(len(a["channels"]) for a in js.get("animations", []))


def glb_durations(path):
    """{animation name: max input time (s)} straight from the glb JSON + BIN"""
    import struct
    data = open(path, "rb").read()
    ln = struct.unpack_from("<I", data, 12)[0]
    js = json.loads(data[20:20 + ln].decode())
    out = {}
    for an in js.get("animations", []):
        out[an["name"]] = max(js["accessors"][s_["input"]]["max"][0] for s_ in an["samplers"])
    return out


# ----------------------------------------------------------------------------------
# SPEC §20b: REARED upper-body grooves. Hips and hind legs hold a reared sit (base pose);
# human mocap only drives spine/chest/head sway and front-paw pumps; the tail counters.
# ----------------------------------------------------------------------------------
def base_from_pose(rest, pose_basis):
    """totals + hips position from Blender pose-basis quats/hips location ({bone: (w,x,y,z)}, loc)"""
    rots, loc = pose_basis
    Dt = {}
    for n in rest.order:
        p = rest.parent[n]
        R = rest.R[n]
        b = q2m(rots[n]) if n in rots else np.eye(3)
        loc_d = R @ b @ R.T
        Dt[n] = (Dt[p] if p else np.eye(3)) @ loc_d
    hips = rest.head["hips"] + rest.R["hips"] @ np.asarray(loc, float)
    return Dt, hips


def rear_base_proxy(rest, sit_drop=0.45):
    """a reared sit built on whatever rig we have (preview until the quadruped rig lands):
    hips lowered by sit_drop × hip height, hind legs folded by IK with flat feet, torso tipped
    slightly forward, front paws together in front of the chest."""
    I = np.eye(3)
    Dt = {n: I.copy() for n in rest.order}
    hips = rest.head["hips"].copy()
    hips[2] -= sit_drop * rest.head["hips"][2]
    lean = rot_exp(np.array([0.12, 0, 0]))
    for n in ("hips",):
        Dt[n] = rot_exp(np.array([-0.25, 0, 0]))  # pelvis rolls back onto the haunches
    for n in rest.order:
        if n == "hips":
            continue
        p = rest.parent[n]
        if p and n not in ("spine_01",):
            Dt[n] = Dt[p]
        if n == "spine_01":
            Dt[n] = lean @ rot_exp(np.array([0.25, 0, 0])) @ Dt["hips"]
    # legs: feet flat, a little forward, knees forward
    _, H, _ = rest.fk({k: v[None] for k, v in Dt.items()}, hips[None])
    for sd in "LR":
        th, sh, ft = f"thigh.{sd}", f"shin.{sd}", f"foot.{sd}"
        Hj = H[th][0]
        A = rest.head[ft].copy()
        A[1] -= 0.012
        a, b = rest.length(th), rest.length(sh)
        K = _ik_knee(Hj, A, np.array([0, -1.0, 0.3]), a, b)
        rH, rK, rA = rest.head[th], rest.head[sh], rest.head[ft]
        ru = (rA - rH) / np.linalg.norm(rA - rH)
        rpp = (rK - rH) - np.dot(rK - rH, ru) * ru
        rpp /= np.linalg.norm(rpp)
        u = (A - Hj) / np.linalg.norm(A - Hj)
        pp = (K - Hj) - np.dot(K - Hj, u) * u
        pp /= np.linalg.norm(pp)
        Dt[th] = _frame(K - Hj, pp) @ _frame(rest.dir(th), rpp).T
        Dt[sh] = _frame(A - K, pp) @ _frame(rest.dir(sh), rpp).T
        Dt[ft] = I.copy()
        Dt[f"toe.{sd}"] = I.copy()
    # paws: in front of the chest, close together, elbows down
    _, H, _ = rest.fk({k: v[None] for k, v in Dt.items()}, hips[None])
    for sd in "LR":
        sg = 1.0 if sd == "L" else -1.0
        ua, fa, ha = f"upper_arm.{sd}", f"forearm.{sd}", f"hand.{sd}"
        S = H[ua][0]
        a = float(np.linalg.norm(rest.head[fa] - rest.head[ua]))
        b = float(np.linalg.norm(rest.head[ha] - rest.head[fa]))
        W = H["chest"][0] + Dt["chest"] @ np.array([sg * 0.008, -0.032, -0.004])
        K = _ik_knee(S, W, Dt["chest"] @ np.array([sg * 0.4, 0.3, -1.0]), a, b)
        u = (W - S) / np.linalg.norm(W - S)
        pp = (K - S) - np.dot(K - S, u) * u
        pp /= np.linalg.norm(pp)
        down = np.array([0, 0, -1.0])
        Dt[ua] = _frame(K - S, pp) @ _frame(rest.dir(ua), down).T
        Dt[fa] = _frame(W - K, pp) @ _frame(rest.dir(fa), down).T
        Dt[ha] = Dt[fa] @ rot_exp(np.array([0, sg * 0.5, 0]))  # paws droop, rat-style
    return Dt, hips


def solve_rear(clip, rest, opt, base):
    """upper-body groove on a fixed reared base. base = (Dt totals {bone: 3x3}, hips pos)."""
    o = dict(spine=0.9, sway=1.2, head_damp=0.25, head_max=0.22, head_lag=3.7, nod=0.14,
             groove_sway=0.20, stroke=0.009, stroke_fwd=0.014, smooth=2.0, paw_smooth=3.0, head_lift=0.10,
             paw_gain=0.35, paw_x=0.5, reach_max=0.97, chin_clear=0.012, bob=0.10, tail_amp=2.3, tail_lift=1.0,
             ear_amp=1.6, ear_droop=0.35, hit_push=1.0, accents=[], hits=[], pickups=[], hand_lag=1.5)
    o.update(opt or {})
    nf = clip["nf"]
    q, P = clip["q"][:nf], clip["P"][:nf]
    Ds = q2m(q)
    J = {n: k for k, n in enumerate(mio.CANON)}
    B, bh = base
    T1 = lambda M: np.tile(M, (nf, 1, 1))
    # beat clock: dip and hit envelope (same shapes as the full-body solve)
    tb = np.arange(nf) / FPS / BEAT
    ph = tb - np.floor(tb)
    amp = np.where(np.floor(tb) % 2 == 0, 1.0, 0.7)
    dip = np.where(ph < 0.55, (np.cos(np.pi * ph / 0.55) * 0.5 + 0.5) ** 1.5, 0) * amp
    dip = gauss_smooth(dip, 0.8, wrap=True)
    pulse = np.zeros(nf)
    fr = np.arange(nf)
    hold_f = 0.32 * BEAT * FPS
    for a in o["hits"]:
        dd = (fr - a * BEAT * FPS + nf / 2) % nf - nf / 2
        pulse += np.where(dd < 0, np.exp(-0.5 * (dd / 1.6) ** 2),
                          np.where(dd <= hold_f, 1.0, np.exp(-0.5 * ((dd - hold_f) / 2.5) ** 2)))
    for a in o["pickups"]:
        dd = (fr - a * BEAT * FPS + nf / 2) % nf - nf / 2
        pulse -= 0.7 * np.exp(-0.5 * (dd / 2.0) ** 2)
    o["_dip"], o["_pulse"] = dip, pulse
    Dt = {n: T1(B[n]) for n in rest.order}
    hips = np.tile(bh, (nf, 1))
    # Source deviations are taken in WORLD axes (relative rotations G_child·G_parentᵀ of the
    # upright human), so they apply to any rat rest frame: a reared rat is near-upright too.
    G = Ds @ clip["RT"][None]

    def dev(R):
        v = rot_log(R)
        return gauss_smooth(v - v.mean(0), o["smooth"], wrap=True)  # arcs, not mocap jitter

    def rel(c_, p_):
        return G[:, J[c_]] @ np.swapaxes(G[:, J[p_]], -1, -2)
    sway = dev(G[:, J["hips"]]) * o["sway"]
    sway[:, 0] *= 0.3  # little pitch from the pelvis
    sway[:, 2] = np.clip(sway[:, 2] * 0.45, -0.3, 0.3)  # keep the face toward the audience
    # half-time groove: the torso rocks side to side over 2 beats (side-bend + a little twist),
    # landing on the downbeats; head, ears and tail overlap it
    rock = np.cos(np.pi * tb)  # lean left on even beats, right on odd beats: peaks ON the ticks
    rock = np.sign(rock) * np.abs(rock) ** 0.6  # linger at the extremes (a readable pose per beat)
    sway[:, 1] += 0.55 * o["groove_sway"] * rock
    sway[:, 2] += 0.5 * o["groove_sway"] * shift_periodic(rock, 2.0)
    k = o["spine"] * (1 + o["hit_push"] * np.maximum(pulse, 0))
    cum = {}
    acc_v = sway.copy()
    for n, par in (("spine_01", "hips"), ("spine_02", "spine_01"), ("chest", "spine_02")):
        acc_v = acc_v + dev(rel(n, par)) * k[:, None]
        if n != "spine_01":  # the rest of the lean bends up the spine, a beat-tick C-curve
            acc_v[:, 1] += 0.225 * o["groove_sway"] * shift_periodic(rock, 1.0)
        cum[n] = acc_v.copy()
    cum["chest"] = cum["chest"] + np.outer(dip * o["bob"] + 0.05 * pulse, [1, 0, 0])
    hv = dev(rel("head", "chest")) * o["head_damp"]
    nv = np.linalg.norm(hv, axis=-1, keepdims=True)
    hv = hv / np.maximum(nv, 1e-9) * (o["head_max"] * np.tanh(nv / o["head_max"]))
    hv = spring_periodic(shift_periodic(hv, o["head_lag"]), k=0.45, damp=0.55)
    hv[:, 0] += o["nod"] * shift_periodic(dip, 2.0) - o["head_lift"] * np.maximum(pulse, 0)
    hv[:, 1] -= 1.6 * o["groove_sway"] * shift_periodic(rock, 2.5)  # head tilts against the lean
    Rc = {n: rot_exp(v) for n, v in cum.items()}
    Rh = rot_exp(hv) @ Rc["chest"]
    # which chain does each bone ride?
    def under(n, anc):
        while n:
            if n == anc:
                return True
            n = rest.parent[n]
        return False
    Dt = {}
    for n in rest.order:
        if under(n, "head"):
            Dt[n] = Rh @ B[n]
        elif under(n, "chest"):
            Dt[n] = Rc["chest"] @ B[n]
        elif n in Rc:
            Dt[n] = Rc[n] @ B[n]
        else:
            Dt[n] = T1(B[n])
    # front paws: base paw spot carried by the chest sway + the captured hands' pumping
    # (world-axis offsets relative to their mean), scaled down and pulled to the midline
    _, H, _ = rest.fk(Dt, hips)
    _, H0, _ = rest.fk({kk: T1(v) for kk, v in B.items()}, np.tile(bh, (nf, 1)))
    for sd in "LR":
        sg = 1.0 if sd == "L" else -1.0
        ua, fa, ha = f"upper_arm.{sd}", f"forearm.{sd}", f"hand.{sd}"
        Ss, Ws = P[:, J[ua]], P[:, J[ha]]
        Es = P[:, J[fa]]
        Lsrc = np.median(np.linalg.norm(Es - Ss, axis=-1) + np.linalg.norm(Ws - Es, axis=-1))
        rv = (Ws - Ss) / Lsrc
        rv = gauss_smooth(rv - rv.mean(0), o["paw_smooth"], wrap=True)
        rv = rv * (1 + o["hit_push"] * np.maximum(pulse, 0))[:, None]
        rv[:, 0] *= o["paw_x"]
        a = float(np.linalg.norm(rest.head[fa] - rest.head[ua]))
        b = float(np.linalg.norm(rest.head[ha] - rest.head[fa]))
        S = H[ua]
        base_rel = H0[ha][0] - H0["chest"][0]
        W = H["chest"] + np.einsum("fij,j->fi", Rc["chest"], base_rel) + \
            np.einsum("fij,fj->fi", Rc["chest"], rv * (a + b) * o["paw_gain"])
        stroke = np.stack([np.zeros(nf), -o["stroke_fwd"] * np.maximum(pulse, 0),
                           -o["stroke"] * shift_periodic(dip, 0.5)], 1)
        W = W + np.einsum("fij,fj->fi", Rc["chest"], stroke)
        W = gauss_smooth(W - S, 1.2, wrap=True) + S
        # paws stay below the chin (a rat's short front legs can't frame its face), softly
        chin = H["head"][:, 2] - o["chin_clear"]
        over = W[:, 2] - chin
        W[:, 2] = np.where(over > 0, chin + 0.004 * np.tanh(over / 0.004), W[:, 2])
        dv = W - S
        dn = np.linalg.norm(dv, axis=-1, keepdims=True)
        W = S + dv / np.maximum(dn, 1e-9) * np.minimum(dn, o["reach_max"] * (a + b))
        # elbow pole: keep the base pose's elbow side
        Kb = H0[fa][0]
        ub = (H0[ha][0] - H0[ua][0])
        ub /= np.linalg.norm(ub)
        pb = (Kb - H0[ua][0]) - np.dot(Kb - H0[ua][0], ub) * ub
        pole = np.einsum("fij,j->fi", Rc["chest"], pb / max(np.linalg.norm(pb), 1e-9))
        K = np.array([_ik_knee(S[f], W[f], pole[f], a, b) for f in range(nf)])
        u = (W - S) / np.maximum(np.linalg.norm(W - S, axis=-1, keepdims=True), 1e-9)
        pp = (K - S) - np.sum((K - S) * u, -1, keepdims=True) * u
        pp = pp / np.maximum(np.linalg.norm(pp, axis=-1, keepdims=True), 1e-9)
        Dt[ua] = _frame(K - S, pp) @ _frame(rest.dir(ua), rest_perp(rest.dir(ua))).T
        Dt[fa] = _frame(W - K, pp) @ _frame(rest.dir(fa), rest_perp(rest.dir(fa))).T
        hl = rel(ha, fa)
        v = spring_periodic(shift_periodic(dev(hl) * 0.4, o["hand_lag"]), k=0.4, damp=0.5)
        Dt[ha] = rot_exp(v) @ Dt[fa] @ T1(B[fa].T @ B[ha])
        for nn in rest.order:
            if nn != ha and under(nn, ha):
                pn = rest.parent[nn]
                Dt[nn] = Dt[pn] @ T1(B[pn].T @ B[nn])
    # keep the face to the audience: remove most of the head's world pitch/roll
    Hh = Dt["head"]
    f = Hh @ np.array([0, -1.0, 0])
    pitch = np.arctan2(f[:, 2], np.linalg.norm(f[:, :2], axis=-1))
    side = Hh @ np.array([1.0, 0, 0])
    roll = np.arcsin(np.clip(side[:, 2], -1, 1))
    yawv = np.arctan2(f[:, 0], -f[:, 1])
    lat = np.stack([np.cos(yawv), np.sin(yawv), np.zeros(nf)], 1)
    fw = np.stack([np.sin(yawv), -np.cos(yawv), np.zeros(nf)], 1)
    fb = B["head"] @ np.array([0, -1.0, 0])
    pbase = np.arctan2(fb[2], np.linalg.norm(fb[:2]))
    corr = rot_exp(lat * ((pitch - pbase) * 0.6)[:, None]) @ rot_exp(fw * (-roll * 0.45)[:, None])
    Dt["head"] = corr @ Hh
    for n in rest.order:  # head children (ears, face) follow the corrected head
        if n != "head" and rest.parent.get(n) == "head":
            Dt[n] = corr @ Dt[n]
    # tail counters the chest sway (hips are fixed), ears drag on the head
    hips_proxy = hips.copy()
    cl = rot_log(Dt["chest"] @ np.swapaxes(T1(B["chest"]), -1, -2))
    hips_proxy[:, 0] += -cl[:, 1] * 0.02  # chest side-bend → lateral drive for the tail
    Dt_h = Dt["hips"]
    Dt["hips"] = rot_exp(np.stack([np.zeros(nf), cl[:, 1] * 0.5, cl[:, 2] * 0.6], 1)) @ Dt["hips"]
    _tail(Dt, hips_proxy, rest, o, nf)
    Dt["hips"] = Dt_h
    _ears(Dt, rest, o, nf)
    con = {"L": np.ones(nf, bool), "R": np.ones(nf, bool)}
    return dict(D=Dt, hips=hips, contacts=con, scale=1.0)


def rest_perp(d):
    """reference bend direction for a limb's rest frame: down for horizontal (T-pose) limbs,
    back (+Y, elbow/knee-behind) for limbs that rest vertical (all-fours proxy rig)"""
    d = np.asarray(d, float)
    d = d / np.linalg.norm(d)
    down = np.array([0, 0, -1.0])
    return down if abs(np.dot(d, down)) < 0.85 else np.array([0, 1.0, 0])


def euler_xyz_deg(v):
    """Blender Euler XYZ (degrees, armature axes; applied X then Y then Z) -> 3x3"""
    x, y, z = np.radians(np.asarray(v, float))
    return mio.rz(z) @ mio.ry(y) @ mio.rx(x)


def base_from_rear_meta(rest, rb):
    """moves-unit reared base: {hips_loc:[x,y,z] armature-space delta, D:{bone: euler deg}} with
    D-space *local* deltas (anim_lib convention: total = D(parent chain) · D(bone))."""
    Dt = {}
    for n in rest.order:
        p = rest.parent[n]
        L = euler_xyz_deg(rb["D"][n]) if n in rb.get("D", {}) else np.eye(3)
        Dt[n] = (Dt[p] if p else np.eye(3)) @ L
    hips = rest.head["hips"] + np.asarray(rb.get("hips_loc", [0, 0, 0]), float)
    return Dt, hips


def glb_extras(path, key="dance_meta"):
    """read a node's extras JSON (e.g. dance_meta) from a glb without Blender"""
    import struct
    data = open(path, "rb").read()
    ln = struct.unpack_from("<I", data, 12)[0]
    js = json.loads(data[20:20 + ln].decode())
    for nd in js.get("nodes", []):
        ex = nd.get("extras", {})
        if key in ex:
            v = ex[key]
            return json.loads(v) if isinstance(v, str) else v
    return None


def rear_base_quad(rest, pitch_deg=62.0, extra_chest=10.0, paw_h=0.078, paw_fwd=0.040, rb=None, paws=None):
    """reared sit on the v2 quadruped rig (character contract: hips pitched up 62°, paws held
    together ~3 cm in front of the chest at ~0.085 m, head level). Placeholder until the moves
    unit publishes dance_rear_base."""
    I = np.eye(3)
    up = lambda deg: mio.rx(-math.radians(deg))  # pitch the forward (-Y) axis up
    Dt = {n: I.copy() for n in rest.order}
    hips = rest.head["hips"].copy()
    Dt["hips"] = up(pitch_deg)
    for n in rest.order:
        p = rest.parent[n]
        if n in ("root", "hips"):
            continue
        Dt[n] = Dt[p]
    Dt["spine_02"] = up(pitch_deg + extra_chest * 0.5)
    for n in rest.order:
        if n not in ("spine_02",) and rest.parent.get(n) in ("spine_02",):
            pass
    chest_tot = up(pitch_deg + extra_chest)
    neck_tot = up((pitch_deg + extra_chest) * 0.45)
    head_tot = I.copy()  # head level, snout forward
    def under(n, anc):
        while n:
            if n == anc:
                return True
            n = rest.parent[n]
        return False
    for n in rest.order:
        if under(n, "head"):
            Dt[n] = head_tot
        elif n == "neck":
            Dt[n] = neck_tot
        elif under(n, "chest"):
            Dt[n] = chest_tot
    if rb:  # the moves unit's published torso (D-space local eulers) wins over the defaults
        for n in rest.order:
            p = rest.parent[n]
            if n in ("root",) or n.startswith(("thigh", "shin", "foot", "toe", "tail")):
                continue
            Lr = euler_xyz_deg(rb["D"][n]) if n in rb["D"] else np.eye(3)
            Dt[n] = (Dt[p] if p else np.eye(3)) @ Lr
        hl_ = np.asarray(rb.get("hips_loc", [0, 0, 0]), float)
        hips = rest.head["hips"] + hl_  # moves unit's hips_loc, pre-scaled to the character rig (b146267)
    _, H, _ = rest.fk({k: v[None] for k, v in Dt.items()}, hips[None])
    # hind legs: feet flat at their rest spots, knees forward/up
    for sd in "LR":
        th, sh, ft = f"thigh.{sd}", f"shin.{sd}", f"foot.{sd}"
        Hj = H[th][0]
        A = rest.head[ft].copy()
        a, b = rest.length(th), rest.length(sh)
        K = _ik_knee(Hj, A, np.array([0, -1.0, 0.6]), a, b)
        rH, rK, rA = rest.head[th], rest.head[sh], rest.head[ft]
        ru = (rA - rH) / np.linalg.norm(rA - rH)
        rpp = (rK - rH) - np.dot(rK - rH, ru) * ru
        rpp /= np.linalg.norm(rpp)
        u = (A - Hj) / np.linalg.norm(A - Hj)
        pp = (K - Hj) - np.dot(K - Hj, u) * u
        pp /= np.linalg.norm(pp)
        Dt[th] = _frame(K - Hj, pp) @ _frame(rest.dir(th), rpp).T
        Dt[sh] = _frame(A - K, pp) @ _frame(rest.dir(sh), rpp).T
        Dt[ft] = I.copy()
        Dt[f"toe.{sd}"] = I.copy()
    # front paws together in front of the chest
    _, H, _ = rest.fk({k: v[None] for k, v in Dt.items()}, hips[None])
    for sd in "LR":
        sg = 1.0 if sd == "L" else -1.0
        ua, fa, ha = f"upper_arm.{sd}", f"forearm.{sd}", f"hand.{sd}"
        S = H[ua][0]
        a = float(np.linalg.norm(rest.head[fa] - rest.head[ua]))
        b = float(np.linalg.norm(rest.head[ha] - rest.head[fa]))
        W = np.array([sg * 0.007, H["chest"][0][1] - paw_fwd, paw_h])
        if paws and f"hand.{sd}" in paws:  # the moves unit's sampled dance_rear_base paw spot
            W = np.asarray(paws[f"hand.{sd}"], float)
        K = _ik_knee(S, W, np.array([sg * 0.4, 0.6, -0.6]), a, b)
        u = (W - S) / np.linalg.norm(W - S)
        pp = (K - S) - np.dot(K - S, u) * u
        pp /= np.linalg.norm(pp)
        Dt[ua] = _frame(K - S, pp) @ _frame(rest.dir(ua), rest_perp(rest.dir(ua))).T
        Dt[fa] = _frame(W - K, pp) @ _frame(rest.dir(fa), rest_perp(rest.dir(fa))).T
        Dt[ha] = Dt[fa] @ mio.rx(math.radians(40))  # paw tips droop toward the chest, rat-style
        for n in rest.order:
            if n != ha and under(n, ha):
                Dt[n] = Dt[ha]
    return Dt, hips
