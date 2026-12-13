"""Numpy texture toolkit for the props track.

All textures are authored in UV space as float32 arrays shaped (H, W[, C]) with
row 0 at v = 0 (Blender's image convention, bottom row first). Every noise is
periodic on the integer lattice so lathe seams (u = 0/1) tile.
"""
import numpy as np

_rng_cache = {}


def grid(w, h):
    """Return (u, v) arrays in [0,1), texel centres, shape (h, w)."""
    u = (np.arange(w, dtype=np.float32) + 0.5) / w
    v = (np.arange(h, dtype=np.float32) + 0.5) / h
    return np.meshgrid(u, v)


def _grads(pu, pv, seed):
    key = (pu, pv, seed)
    if key not in _rng_cache:
        r = np.random.default_rng(seed)
        a = r.uniform(0, 2 * np.pi, (pv, pu)).astype(np.float32)
        _rng_cache[key] = (np.cos(a), np.sin(a))
    return _rng_cache[key]


def perlin(u, v, fu, fv, seed=0):
    """Periodic gradient noise. u,v in [0,1) (any float ok), fu/fv integer lattice counts. ~[-0.7,0.7]."""
    fu, fv = max(1, int(round(fu))), max(1, int(round(fv)))
    gx, gy = _grads(fu, fv, seed)
    x = u * fu
    y = v * fv
    i0 = np.floor(x).astype(np.int64)
    j0 = np.floor(y).astype(np.int64)
    tx = (x - i0).astype(np.float32)
    ty = (y - j0).astype(np.float32)
    i0m, j0m = i0 % fu, j0 % fv
    i1m, j1m = (i0 + 1) % fu, (j0 + 1) % fv

    def d(ii, jj, ox, oy):
        return gx[jj, ii] * (tx - ox) + gy[jj, ii] * (ty - oy)

    n00 = d(i0m, j0m, 0, 0)
    n10 = d(i1m, j0m, 1, 0)
    n01 = d(i0m, j1m, 0, 1)
    n11 = d(i1m, j1m, 1, 1)
    sx = tx * tx * tx * (tx * (tx * 6 - 15) + 10)
    sy = ty * ty * ty * (ty * (ty * 6 - 15) + 10)
    a = n00 + sx * (n10 - n00)
    b = n01 + sx * (n11 - n01)
    return a + sy * (b - a)


def fbm(u, v, fu, fv, octaves=5, lac=2.0, gain=0.5, seed=0):
    """Fractal noise normalised to roughly [-1,1]."""
    s = np.zeros_like(u, dtype=np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        s += amp * perlin(u, v, fu * lac ** o, fv * lac ** o, seed + 101 * o)
        tot += amp
        amp *= gain
    return s / (tot * 0.55)


def ridged(u, v, fu, fv, octaves=4, seed=0):
    s = np.zeros_like(u, dtype=np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        n = 1.0 - np.abs(perlin(u, v, fu * 2 ** o, fv * 2 ** o, seed + 77 * o) * 1.6)
        s += amp * n * n
        tot += amp
        amp *= 0.5
    return s / tot


def worley(u, v, fu, fv, seed=0, jitter=1.0):
    """Periodic cellular noise. Returns (F1, F2, cell_id_hash in [0,1), nearest point offset (dx,dy) in cell units)."""
    fu, fv = max(1, int(round(fu))), max(1, int(round(fv)))
    r = np.random.default_rng(seed)
    pts = r.uniform(0.5 - 0.5 * jitter, 0.5 + 0.5 * jitter, (fv, fu, 2)).astype(np.float32)
    ids = r.uniform(0, 1, (fv, fu)).astype(np.float32)
    x = u * fu
    y = v * fv
    ci = np.floor(x).astype(np.int64)
    cj = np.floor(y).astype(np.int64)
    f1 = np.full(u.shape, 1e9, np.float32)
    f2 = np.full(u.shape, 1e9, np.float32)
    cid = np.zeros(u.shape, np.float32)
    dxo = np.zeros(u.shape, np.float32)
    dyo = np.zeros(u.shape, np.float32)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            ii = ci + di
            jj = cj + dj
            p = pts[jj % fv, ii % fu]
            px = ii + p[..., 0]
            py = jj + p[..., 1]
            dx = px - x
            dy = py - y
            dd = np.sqrt(dx * dx + dy * dy)
            closer = dd < f1
            f2 = np.where(closer, f1, np.minimum(f2, dd))
            f1 = np.where(closer, dd, f1)
            cid = np.where(closer, ids[jj % fv, ii % fu], cid)
            dxo = np.where(closer, dx, dxo)
            dyo = np.where(closer, dy, dyo)
    return f1, f2, cid, dxo, dyo


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    a = np.asarray(a, np.float32)
    b = np.asarray(b, np.float32)
    t = np.asarray(t, np.float32)
    if t.ndim == 2 and (a.ndim in (1, 3) or b.ndim in (1, 3)):
        t = t[..., None]
    return a * (1 - t) + b * t


def srgb(c):
    """hex or tuple sRGB -> linear float3"""
    if isinstance(c, str):
        c = c.lstrip("#")
        c = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = np.asarray(c, np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


def ramp(x, stops):
    """stops: list of (pos, colour) colour linear float3 or hex. returns (..., 3)."""
    pos = np.array([s[0] for s in stops], np.float32)
    cols = np.array([srgb(s[1]) if isinstance(s[1], str) else s[1] for s in stops], np.float32)
    x = np.clip(x, pos[0], pos[-1])
    out = np.empty(x.shape + (cols.shape[1],), np.float32)
    for c in range(cols.shape[1]):
        out[..., c] = np.interp(x, pos, cols[:, c])
    return out


def blur(a, r):
    """Cheap separable box blur x3 (≈gaussian) with wrap in u, clamp in v."""
    r = int(r)
    if r < 1:
        return a
    out = a.astype(np.float32)
    for _ in range(3):
        c = np.cumsum(np.concatenate([out[:, -r - 1:], out, out[:, :r]], axis=1), axis=1)
        out = (c[:, 2 * r + 1:] - c[:, :-2 * r - 1]) / (2 * r + 1)
        pad = np.concatenate([np.repeat(out[:1], r + 1, 0), out, np.repeat(out[-1:], r, 0)], axis=0)
        c = np.cumsum(pad, axis=0)
        out = (c[2 * r + 1:] - c[:-2 * r - 1]) / (2 * r + 1)
    return out


def height_to_normal(h, mu, mv, wrap_u=True):
    """h in metres, (H,W). mu, mv = metres per texel along u and v. Returns (H,W,3) in [0,1] OpenGL convention."""
    if wrap_u:
        dhdu = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * mu)
    else:
        dhdu = np.gradient(h, axis=1) / mu
    dhdv = np.gradient(h, axis=0) / mv
    n = np.stack([-dhdu, -dhdv, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def combine_normals(n1, n2):
    """Whiteout blend of two [0,1] encoded normal maps."""
    a = n1 * 2 - 1
    b = n2 * 2 - 1
    r = np.stack([a[..., 0] + b[..., 0], a[..., 1] + b[..., 1], a[..., 2] * b[..., 2]], -1)
    r /= np.linalg.norm(r, axis=-1, keepdims=True)
    return r * 0.5 + 0.5


def stamp_disks(shape, centres, radii, profile="dome"):
    """Rasterise soft disks into a height field. centres in texel coords (x,y). Wraps in x."""
    H, W = shape
    out = np.zeros(shape, np.float32)
    for (cx, cy), r in zip(centres, radii):
        x0, x1 = int(cx - r - 1), int(cx + r + 2)
        y0, y1 = max(0, int(cy - r - 1)), min(H, int(cy + r + 2))
        if y1 <= y0:
            continue
        xs = np.arange(x0, x1)
        ys = np.arange(y0, y1)
        X, Y = np.meshgrid(xs, ys)
        d = np.sqrt((X + 0.5 - cx) ** 2 + (Y + 0.5 - cy) ** 2) / r
        if profile == "dome":
            val = np.sqrt(np.clip(1 - d * d, 0, 1))
        else:
            val = smoothstep(1.0, 0.0, d)
        cols = xs % W
        sub = out[y0:y1][:, cols]
        out[y0:y1, cols] = np.maximum(sub, val)
    return out
