"""Texture + material helpers for the record player (dance track, record unit).

Pure numpy procedural textures (tileable value noise, fBm, Worley), height -> normal,
packing into Blender images, and a glTF-exportable Principled material builder.
Arrays are (H, W[, C]) float32 with row 0 = v 0 (Blender image convention), colour in
linear space. Normal maps are OpenGL / glTF convention (+Y = +v).
"""
import math
import numpy as np
import bpy

TEX_SCALE = 1.0  # --fast sets 0.25


def res(n):
    return max(16, int(round(n * TEX_SCALE)))


# ------------------------------------------------------------------ colour

def srgb(h):
    """hex '#rrggbb' -> linear rgb array"""
    h = h.lstrip("#")
    c = np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


def lerp(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 2:
        t = t[..., None]
    return a + (b - a) * t


def ramp(x, stops):
    """x (H,W) in 0..1 -> colour from [(pos, '#hex'), ...]"""
    pos = np.array([s[0] for s in stops], np.float32)
    cols = np.stack([srgb(s[1]) for s in stops])
    out = np.empty(x.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(x, pos, cols[:, c])
    return out


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ noise

def grid(W, H):
    """u, v in [0,1) pixel centres, shape (H, W)"""
    u = (np.arange(W, dtype=np.float32) + 0.5) / W
    v = (np.arange(H, dtype=np.float32) + 0.5) / H
    return np.meshgrid(u, v)


def vnoise(u, v, fx, fy, seed=0):
    """Tileable value noise (period 1 in u and v) with fx x fy lattice cells, range ~[-1, 1]."""
    fx, fy = max(1, int(round(fx))), max(1, int(round(fy)))
    rng = np.random.default_rng(seed)
    lat = rng.uniform(-1, 1, (fy, fx)).astype(np.float32)
    x = u * fx
    y = v * fy
    x0 = np.floor(x).astype(np.int64)
    y0 = np.floor(y).astype(np.int64)
    tx = x - x0
    ty = y - y0
    tx = tx * tx * tx * (tx * (tx * 6 - 15) + 10)
    ty = ty * ty * ty * (ty * (ty * 6 - 15) + 10)
    x0m, x1m = x0 % fx, (x0 + 1) % fx
    y0m, y1m = y0 % fy, (y0 + 1) % fy
    a = lat[y0m, x0m]
    b = lat[y0m, x1m]
    c = lat[y1m, x0m]
    d = lat[y1m, x1m]
    return (a + (b - a) * tx) * (1 - ty) + (c + (d - c) * tx) * ty


def fbm(u, v, fx, fy, octaves=5, seed=0, gain=0.5):
    out = np.zeros_like(u)
    amp, tot = 1.0, 0.0
    for k in range(octaves):
        out += amp * vnoise(u, v, fx * 2 ** k, fy * 2 ** k, seed + 101 * k)
        tot += amp
        amp *= gain
    return out / tot


def worley(u, v, fx, fy, seed=0, jitter=0.9):
    """Tileable Worley noise. Returns (F1, F2, cell_id) with distances in cell units."""
    fx, fy = max(1, int(round(fx))), max(1, int(round(fy)))
    rng = np.random.default_rng(seed)
    px = rng.uniform(0.5 - jitter / 2, 0.5 + jitter / 2, (fy, fx)).astype(np.float32)
    py = rng.uniform(0.5 - jitter / 2, 0.5 + jitter / 2, (fy, fx)).astype(np.float32)
    ids = rng.uniform(0, 1, (fy, fx)).astype(np.float32)
    x = u * fx
    y = v * fy
    cx = np.floor(x).astype(np.int64)
    cy = np.floor(y).astype(np.int64)
    f1 = np.full(u.shape, 9.0, np.float32)
    f2 = np.full(u.shape, 9.0, np.float32)
    cid = np.zeros(u.shape, np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            ix = cx + dx
            iy = cy + dy
            m_x, m_y = ix % fx, iy % fy
            qx = ix + px[m_y, m_x]
            qy = iy + py[m_y, m_x]
            d = np.sqrt((x - qx) ** 2 + (y - qy) ** 2)
            closer = d < f1
            f2 = np.where(closer, f1, np.minimum(f2, d))
            cid = np.where(closer, ids[m_y, m_x], cid)
            f1 = np.where(closer, d, f1)
    return f1, f2, cid


def height_to_normal(h, du_m, dv_m, wrap=True):
    """h: height in metres (H,W). du_m/dv_m: metres per pixel along u / v. -> encoded normal (H,W,3)."""
    if wrap:
        dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * du_m)
        dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * dv_m)
    else:
        dy, dx = np.gradient(h, dv_m, du_m)
    n = np.stack([-dx, -dy, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return (n * 0.5 + 0.5).astype(np.float32)


def blur(a, r=1, axis=None):
    """cheap wrap box blur, r passes of 3-tap"""
    for _ in range(r):
        if axis in (None, 1):
            a = (np.roll(a, 1, 1) + a + np.roll(a, -1, 1)) / 3
        if axis in (None, 0):
            a = (np.roll(a, 1, 0) + a + np.roll(a, -1, 0)) / 3
    return a


def scratches(u, v, n, seed, length=(0.02, 0.15), width_px=1.0, W=None, H=None, aspect=1.0):
    """Random thin straight scratch lines (mask 0..1). u,v grid; length in uv units."""
    rng = np.random.default_rng(seed)
    H_, W_ = u.shape
    m = np.zeros(u.shape, np.float32)
    for _ in range(n):
        x0, y0 = rng.uniform(0, 1, 2)
        ang = rng.uniform(0, math.pi)
        L = rng.uniform(*length)
        dx, dy = math.cos(ang), math.sin(ang) * aspect
        nrm = math.hypot(dx, dy)
        dx, dy = dx / nrm, dy / nrm
        # distance from segment, in pixels (approx using W_)
        ux = u - x0
        vy = (v - y0)
        t = np.clip(ux * dx + vy * dy, 0, L)
        ddx = ux - t * dx
        ddy = (vy - t * dy)
        d = np.sqrt((ddx * W_) ** 2 + (ddy * H_) ** 2)
        s = np.clip(1 - d / width_px, 0, 1) * rng.uniform(0.3, 1.0)
        # fade at ends
        s *= np.sin(np.clip(t / max(L, 1e-6), 0, 1) * math.pi) ** 0.5
        m = np.maximum(m, s)
    return m


# ------------------------------------------------------------------ blender images / materials

def img(name, arr, non_color=False, alpha=None):
    arr = np.asarray(arr, np.float32)
    if arr.ndim == 2:
        arr = np.repeat(arr[..., None], 3, -1)
    H, Wd = arr.shape[:2]
    rgb = np.clip(arr[..., :3], 0, 1)
    if not non_color:
        rgb = np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * np.power(rgb, 1 / 2.4) - 0.055)
    a = np.ones((H, Wd, 1), np.float32) if alpha is None else np.clip(np.asarray(alpha, np.float32), 0, 1)[..., None]
    data = np.concatenate([rgb, a], -1)
    old = bpy.data.images.get(name)
    if old:
        bpy.data.images.remove(old)
    im = bpy.data.images.new(name, Wd, H, alpha=alpha is not None, float_buffer=False)
    if non_color:
        im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(data.astype(np.float32).ravel())
    im.file_format = "PNG"
    im.pack()
    return im


def load_png(path):
    """Load a PNG as (H,W,4) float array (sRGB-decoded colour is NOT applied: raw 0..1)."""
    im = bpy.data.images.load(path, check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    W, H = im.size
    a = np.empty(W * H * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(H, W, 4)


def to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


def _gltf_settings_group():
    g = bpy.data.node_groups.get("glTF Material Output")
    if g:
        return g
    g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
    g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("Thickness", in_out="INPUT", socket_type="NodeSocketFloat")
    return g


def pbr(name, base=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, normal=None, ao=None, alpha=None,
        normal_strength=1.0, normal_tile=None, emissive=None, emissive_strength=1.0, coat=0.0, coat_rough=0.1,
        sheen=0.0, sheen_tint=(1, 1, 1), sheen_rough=0.5, spec=0.5, double_sided=False, extras=None,
        alpha_blend=False, alpha_clip=False):
    """Principled material that exports cleanly to glTF. Array args become packed images;
    rough/metal/ao arrays pack into one ORM image (R=ao, G=rough, B=metal)."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    L = nt.links.new
    L(bs.outputs[0], out.inputs[0])

    def tex(im):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = im
        t.interpolation = "Linear"
        return t

    if isinstance(base, np.ndarray) and base.ndim == 3:
        t = tex(img(name + "_base", base[..., :3], alpha=alpha if isinstance(alpha, np.ndarray) else None))
        L(t.outputs[0], bs.inputs["Base Color"])
        if isinstance(alpha, np.ndarray):
            L(t.outputs[1], bs.inputs["Alpha"])
    else:
        b = srgb(base) if isinstance(base, str) else np.asarray(base, np.float32)
        bs.inputs["Base Color"].default_value = (float(b[0]), float(b[1]), float(b[2]), 1.0)
        if alpha is not None and not isinstance(alpha, np.ndarray):
            bs.inputs["Alpha"].default_value = float(alpha)

    arrs = [x for x in (rough, metal, ao) if isinstance(x, np.ndarray)]
    if arrs:
        H, Wd = arrs[0].shape[:2]

        def chan(x, d):
            if isinstance(x, np.ndarray):
                assert x.shape[:2] == (H, Wd), f"{name}: ORM size mismatch"
                return x
            return np.full((H, Wd), d if x is None else float(x), np.float32)

        orm = np.stack([chan(ao, 1.0), chan(rough, 0.5), chan(metal, 0.0)], -1)
        t = tex(img(name + "_orm", orm, non_color=True))
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        L(t.outputs[0], sep.inputs[0])
        L(sep.outputs[1], bs.inputs["Roughness"])
        L(sep.outputs[2], bs.inputs["Metallic"])
        if isinstance(ao, np.ndarray):
            gn = nt.nodes.new("ShaderNodeGroup")
            gn.node_tree = _gltf_settings_group()
            L(sep.outputs[0], gn.inputs["Occlusion"])
    else:
        bs.inputs["Roughness"].default_value = float(rough)
        bs.inputs["Metallic"].default_value = float(metal)

    if normal is not None:
        t = tex(img(name + "_nrm", normal, non_color=True))
        if normal_tile is not None:
            # tile the normal map independently of the unique colour/ORM maps; the glTF exporter
            # writes this as KHR_texture_transform on normalTexture
            uvn = nt.nodes.new("ShaderNodeUVMap")
            uvn.uv_map = "UVMap"
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.vector_type = "POINT"
            mp.inputs["Scale"].default_value = (float(normal_tile[0]), float(normal_tile[1]), 1.0)
            L(uvn.outputs[0], mp.inputs[0])
            L(mp.outputs[0], t.inputs[0])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = normal_strength
        L(t.outputs[0], nm.inputs["Color"])
        L(nm.outputs[0], bs.inputs["Normal"])

    if emissive is not None:
        if isinstance(emissive, np.ndarray):
            t = tex(img(name + "_emit", emissive))
            L(t.outputs[0], bs.inputs["Emission Color"])
        else:
            e = srgb(emissive) if isinstance(emissive, str) else emissive
            bs.inputs["Emission Color"].default_value = (float(e[0]), float(e[1]), float(e[2]), 1.0)
        bs.inputs["Emission Strength"].default_value = emissive_strength
    bs.inputs["Coat Weight"].default_value = coat
    bs.inputs["Coat Roughness"].default_value = coat_rough
    # glTF exporter writes Sheen Tint straight to sheenColorFactor (ignores Sheen Weight):
    # pre-multiply so the exported sheen colour really is weight * tint.
    bs.inputs["Sheen Weight"].default_value = 1.0 if sheen > 0 else 0.0
    bs.inputs["Sheen Tint"].default_value = tuple(float(c) * sheen for c in sheen_tint) + (1,)
    bs.inputs["Sheen Roughness"].default_value = sheen_rough
    bs.inputs["Specular IOR Level"].default_value = spec
    if alpha_blend:
        m.surface_render_method = "BLENDED"
    if alpha_clip and bs.inputs["Alpha"].links:
        # Round(alpha) -> Alpha exports as glTF alphaMode MASK (cutout lattice, cheap, no sorting)
        src = bs.inputs["Alpha"].links[0].from_socket
        rnd = nt.nodes.new("ShaderNodeMath")
        rnd.operation = "ROUND"
        L(src, rnd.inputs[0])
        L(rnd.outputs[0], bs.inputs["Alpha"])
        m.surface_render_method = "DITHERED"
    m.use_backface_culling = not double_sided
    if extras:
        for k, v in extras.items():
            m[k] = v
    return m
