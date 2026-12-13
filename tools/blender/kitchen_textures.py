#!/usr/bin/env python3
"""Kitchen texture pipeline (environment track).

Run with the system python (numpy + Pillow), after `python3 tools/fetch_assets.py`:
    python3 tools/blender/kitchen_textures.py [--only butcher,floor,...] [--fast]

Reads CC0 sources from assets/src/ and writes graded, game-ready maps to assets/build/textures/kitchen/ (gitignored, embedded into kitchen.glb):
    <name>_col.jpg  sRGB base colour
    <name>_nrm.jpg  OpenGL tangent-space normal
    <name>_orm.jpg  R occlusion, G roughness, B metallic (glTF packing)
Every map is deterministic (seeded) so the script reproduces the committed files exactly.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "assets", "src")
OUT = os.path.join(ROOT, "assets", "build", "textures", "kitchen")  # intermediate; embedded into kitchen.glb
FAST = "--fast" in sys.argv


# ---------------------------------------------------------------- helpers
def load(path, mode="RGB"):
    return np.asarray(Image.open(os.path.join(SRC, path)).convert(mode), dtype=np.float32) / 255.0


def ph(asset, m):
    return load(f"polyhaven/{asset}/{asset}_{m}_2k.jpg", "L" if m in ("rough", "ao", "disp") else "RGB")


def save(name, a, q=90):
    os.makedirs(OUT, exist_ok=True)
    a = np.clip(a, 0, 1)
    img = Image.fromarray((a * 255 + 0.5).astype(np.uint8))
    img.save(os.path.join(OUT, name), quality=q, subsampling=0 if name.endswith(("_nrm.jpg", "_orm.jpg")) else 2, optimize=True)
    print("wrote", name, img.size)


def srgb2lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin2srgb(c):
    c = np.clip(c, 0, None)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def lum(c):
    return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722


def resize(a, w, h, resample=Image.BICUBIC):
    if a.ndim == 2:
        return np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((w, h), resample), dtype=np.float32)
    return np.stack([resize(a[..., i], w, h, resample) for i in range(a.shape[2])], -1)


def blur(a, r):
    if a.ndim == 3:
        return np.stack([blur(a[..., i], r) for i in range(a.shape[2])], -1)
    # separable gaussian, numpy only (wrap-around edges keep tileable maps tileable)
    k = max(1, int(r * 3))
    w = np.exp(-0.5 * (np.arange(-k, k + 1) / r) ** 2).astype(np.float32)
    w /= w.sum()
    out = a.astype(np.float32)
    for ax in (0, 1):
        acc = np.zeros_like(out)
        for i, wi in enumerate(w):
            acc += wi * np.roll(out, i - k, axis=ax)
        out = acc
    return out


def noise(w, h, cells, rng, octaves=4, tile=True):
    """Fractal value noise in [0,1], tileable (wraps) when tile=True."""
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    cx, cy = cells if isinstance(cells, tuple) else (cells, cells)
    for _ in range(octaves):
        g = rng.random((cy, cx)).astype(np.float32)
        if tile:
            g = np.pad(g, ((0, 3), (0, 3)), mode="wrap")
            up = resize(g, int(w * (cx + 3) / cx), int(h * (cy + 3) / cy))[:h, :w]
        else:
            up = resize(g, w, h)
        out += up * amp
        tot += amp
        amp *= 0.5
        cx, cy = cx * 2, cy * 2
    out /= tot
    return (out - out.min()) / (np.ptp(out) + 1e-6)


def grade(col, target_lin, sat=1.0, contrast=1.0):
    """Re-tone a texture to a target mean colour (linear), keeping its luminance detail and a
    controllable amount of its own local hue variation (sat=0: none, 1: as in the source)."""
    lin = srgb2lin(col)
    l = lum(lin)
    detail = (np.maximum(l, 1e-5) / l.mean(dtype=np.float64)) ** contrast
    chroma = lin / np.maximum(l, 1e-4)[..., None]
    rel = chroma / chroma.reshape(-1, 3).mean(0, dtype=np.float64).astype(np.float32)
    rel = 1 + (rel - 1) * sat
    return lin2srgb(detail[..., None] * rel * np.array(target_lin, np.float32))


def normal_from_height(hgt, strength):
    gy, gx = np.gradient(hgt)
    n = np.stack([-gx * strength, gy * strength, np.ones_like(hgt)], -1)  # +y is up in the image (OpenGL)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n


def dec(nrm):
    n = nrm * 2 - 1
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def enc(n):
    n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def blend_normals(a, b):
    """Reoriented normal mapping (a = base, b = detail), both decoded vectors."""
    t = a + np.array([0, 0, 1], np.float32)
    u = b * np.array([-1, -1, 1], np.float32)
    r = t * (t * u).sum(-1, keepdims=True) / t[..., 2:3] - u
    return r / np.linalg.norm(r, axis=-1, keepdims=True)


def rot90_normal(n):
    """np.rot90 (CCW) of an OpenGL normal map image (decoded vectors): x' = -y, y' = x."""
    r = np.rot90(n, 1).copy()
    x, y = r[..., 0].copy(), r[..., 1].copy()
    r[..., 0], r[..., 1] = -y, x
    return r


def orm(ao, rough, metal):
    h, w = rough.shape
    def full(v):
        return v if np.ndim(v) == 2 else np.full((h, w), v, np.float32)
    return np.stack([full(ao), full(rough), full(metal)], -1)


# ---------------------------------------------------------------- simple graded sets
def floor():
    col, nrm, rough, ao = ph("wood_floor", "diff"), ph("wood_floor", "nor_gl"), ph("wood_floor", "rough"), ph("wood_floor", "ao")
    rng = np.random.default_rng(11)
    h, w = rough.shape
    # lighter, slightly greyed reclaimed oak with soft traffic wear
    out = grade(col, (0.26, 0.17, 0.10), sat=0.7, contrast=1.1)
    wear = noise(w, h, 3, rng, 5)
    lin = srgb2lin(out) * (0.92 + 0.16 * wear[..., None])
    rgh = np.clip(0.38 + (rough - rough.mean()) * 0.8 + 0.22 * (1 - wear) + 0.06 * noise(w, h, 24, rng, 3), 0.25, 0.85)
    save("floor_col.jpg", lin2srgb(lin))
    save("floor_nrm.jpg", nrm)
    save("floor_orm.jpg", orm(0.35 + 0.65 * ao, rgh, 0))


def ceiling():
    """Underside of the old warehouse floor decking: the oak plank scan, darker and greyer, aged."""
    col, rough = ph("wood_floor", "diff"), ph("wood_floor", "rough")
    rng = np.random.default_rng(19)
    h, w = rough.shape
    lin = srgb2lin(grade(col, (0.085, 0.060, 0.042), sat=0.5, contrast=1.3))
    lin *= (0.85 + 0.3 * noise(w, h, 4, rng, 4))[..., None]
    save("ceiling_col.jpg", lin2srgb(lin))
    save("ceiling_orm.jpg", orm(1, np.clip(0.8 + 0.2 * (rough - rough.mean(dtype=np.float64)), 0.6, 0.95), 0))


def walnut():
    col, nrm, rough = ph("walnut_veneer", "diff"), ph("walnut_veneer", "nor_gl"), ph("walnut_veneer", "rough")
    rng = np.random.default_rng(12)
    h, w = rough.shape
    out = srgb2lin(grade(col, (0.075, 0.042, 0.025), sat=0.8, contrast=1.8))
    # walnut has sap-streak lightness drift along the grain (vertical in this texture)
    streak = resize(rng.random((1, 64)).astype(np.float32), w, h)
    out *= (0.85 + 0.3 * streak)[..., None]
    rgh = np.clip(0.42 + (rough - rough.mean()) * 1.2 + 0.08 * noise(w, h, 8, rng, 4), 0.28, 0.7)
    save("walnut_col.jpg", lin2srgb(out))
    save("walnut_nrm.jpg", nrm)
    save("walnut_orm.jpg", orm(1, rgh, 0))


def brick():
    """Repainted warehouse brick: warm-white limewash-like paint, darker recessed mortar, paint worn through to red
    brick in chips along arrises and a few scuffed patches, faint efflorescence/grime variation."""
    col, nrm, rough, ao = (ph("whitewashed_brick", m) for m in ("diff", "nor_gl", "rough", "ao"))
    rng = np.random.default_rng(13)
    h, w = rough.shape
    lin = srgb2lin(col)
    l = lum(lin)
    paint = np.array([0.74, 0.715, 0.665], np.float32)
    shade = np.clip(1.0 + 0.10 * (l - l.mean(dtype=np.float64)) / l.std(dtype=np.float64), 0.8, 1.15)
    ghost = lin / np.maximum(l, 1e-3)[..., None]
    ghost = 1 + (ghost - 1) * 0.22
    mortar = np.clip((0.62 - ao) * 5, 0, 1)
    out = paint * shade[..., None] * ghost
    out = out * (1 - mortar[..., None]) + np.array([0.42, 0.40, 0.37], np.float32) * shade[..., None] * mortar[..., None]
    out *= (0.6 + 0.4 * ao[..., None])
    # paint chips: near brick arrises (where AO starts falling off) and random scuffs, revealing old red brick
    edge = np.clip((0.82 - ao) * 6, 0, 1) * (1 - mortar)
    chips = (noise(w, h, 96, rng, 3) * 0.7 + noise(w, h, 12, rng, 3) * 0.3)
    chip = np.clip((chips - 0.62) * 9, 0, 1) * np.clip(edge * 1.5 + 0.12, 0, 1)
    red = np.array([0.26, 0.085, 0.05], np.float32) * (0.7 + 0.6 * noise(w, h, 40, rng, 3))[..., None]
    out = out * (1 - chip[..., None]) + red * chip[..., None]
    out *= (0.94 + 0.10 * noise(w, h, 5, rng, 4))[..., None]
    n = dec(nrm)
    n = blend_normals(n, normal_from_height(-chip * 0.6, 2.0))
    save("brick_col.jpg", lin2srgb(out))
    save("brick_nrm.jpg", enc(n))
    save("brick_orm.jpg", orm(0.3 + 0.7 * ao, np.clip(0.80 + 0.2 * (rough - rough.mean(dtype=np.float64)) + 0.08 * chip, 0.6, 0.97), 0))


def plaster():
    col, nrm, rough = ph("painted_plaster_wall", "diff"), ph("painted_plaster_wall", "nor_gl"), ph("painted_plaster_wall", "rough")
    rng = np.random.default_rng(14)
    h, w = rough.shape
    l = lum(srgb2lin(col))
    detail = 1 + (l / l.mean() - 1) * 0.35
    out = np.array([0.76, 0.735, 0.69], np.float32) * detail[..., None]
    out *= (0.97 + 0.05 * noise(w, h, 6, rng, 4))[..., None]
    n = dec(nrm)
    n[..., :2] *= 0.5
    save("plaster_col.jpg", lin2srgb(out))
    save("plaster_nrm.jpg", enc(n))
    save("plaster_orm.jpg", orm(1, np.clip(0.82 + 0.2 * (rough - rough.mean()), 0.65, 0.95), 0))


def tile():
    col, nrm, rough, ao = (ph("long_white_tiles", m) for m in ("diff", "nor_gl", "rough", "ao"))
    lin = srgb2lin(col)
    # glazed handmade cream tile; grout a touch warmer grey
    l = lum(lin)
    grout = np.clip((0.62 - ao) * 4, 0, 1)
    glaze = np.array([0.74, 0.66, 0.52], np.float32) * (1 + (l / l.mean() - 1) * 0.6)[..., None]
    gcol = np.array([0.36, 0.33, 0.29], np.float32)
    out = glaze * (1 - grout[..., None]) + gcol * grout[..., None]
    rgh = np.clip(0.12 + 0.25 * rough + 0.6 * grout, 0.08, 0.9)
    save("tile_col.jpg", lin2srgb(out))
    save("tile_nrm.jpg", nrm)
    save("tile_orm.jpg", orm(0.4 + 0.6 * ao, rgh, 0))


def steel():
    """Brushed #4 stainless: fine streaks along U (the brushing direction; UVs orient it per part), uniform base,
    faint fingerprint smudges only in patches. Fingerprints from ambientCG Fingerprints002."""
    fp = load("ambientcg/Fingerprints002/Fingerprints002_2K-JPG_Opacity.jpg", "L")
    rng = np.random.default_rng(15)
    h, w = fp.shape
    # streaks: 1-D noise across V, stretched along U, a few octaves; plus sparse longer scratches
    streak = np.zeros((h, w), np.float32)
    for cells, amp in ((2048, 0.5), (512, 0.3), (128, 0.2)):
        col = rng.random((h if cells >= h else cells, 1)).astype(np.float32)
        col = resize(col, 1, h)
        along = resize(rng.random((h if cells >= h else cells, 8)).astype(np.float32), w, h)
        streak += amp * (col * 0.8 + along * 0.2)
    streak = (streak - streak.mean(dtype=np.float64)) / (streak.std(dtype=np.float64) + 1e-6)
    smudge = np.clip(fp * 0.6, 0, 1) * np.clip(noise(w, h, 3, rng, 3) * 1.6 - 0.7, 0, 1)
    base = np.full((h, w, 3), 0.58, np.float32) * (1 + 0.015 * streak)[..., None] * np.array([1.0, 1.0, 1.015], np.float32)
    rgh = np.clip(0.26 + 0.035 * streak + 0.07 * smudge, 0.16, 0.42)
    hgt = streak * 0.3
    save("steel_col.jpg", lin2srgb(base * (1 - 0.04 * smudge[..., None])))
    save("steel_nrm.jpg", enc(normal_from_height(blur(hgt, 0.5), 0.6)))
    save("steel_orm.jpg", orm(1, rgh, 1))


def paint_grunge():
    """Generic roughness/normal breakup for painted steel, enamel and brass (tileable 1K)."""
    rng = np.random.default_rng(16)
    s = 1024
    n1 = noise(s, s, 8, rng, 6)
    n2 = noise(s, s, 64, rng, 3)
    hgt = n1 * 0.6 + n2 * 0.4
    save("grunge_nrm.jpg", enc(normal_from_height(hgt, 6.0)))
    save("grunge_orm.jpg", orm(1, np.clip(0.35 + 0.3 * n1 + 0.15 * n2, 0, 1), 0))
    n3 = noise(s, s, 16, rng, 5)
    # satin black steel paint: mostly 0.35-0.5 with rubbed glossy patches
    save("black_orm.jpg", orm(1, np.clip(0.36 - 0.14 * n1 + 0.06 * n2, 0.16, 0.6), 0))
    # unlacquered brass: patina zones rougher, handled zones polished
    save("brass_orm.jpg", orm(1, np.clip(0.22 + 0.25 * n3 + 0.1 * n2, 0.12, 0.6), 1))
    # seasoned cast iron
    save("iron_orm.jpg", orm(1, np.clip(0.55 + 0.25 * n1 + 0.1 * n2, 0.3, 0.9), 0))


def beam():
    """Rough-sawn reclaimed timber for the ceiling beams (from the oak veneer, coarser and greyer)."""
    col, nrm, rough = ph("oak_veneer_01", "diff"), ph("oak_veneer_01", "nor_gl"), ph("oak_veneer_01", "rough")
    rng = np.random.default_rng(17)
    c = np.rot90(col, 1)
    n = rot90_normal(dec(ph("oak_veneer_01", "nor_gl")))
    h, w = c.shape[:2]
    lin = srgb2lin(grade(c, (0.16, 0.11, 0.07), sat=0.5, contrast=1.5))
    saw = noise(w, h, (4, 64), rng, 3)  # cross-cut saw marks
    lin *= (0.85 + 0.25 * saw)[..., None]
    hgt = saw * 0.8 + noise(w, h, 32, rng, 4) * 0.4
    save("beam_col.jpg", lin2srgb(lin))
    save("beam_nrm.jpg", enc(blend_normals(n, normal_from_height(hgt, 4))))
    save("beam_orm.jpg", orm(1, np.clip(0.75 + 0.15 * (noise(w, h, 8, rng, 3) - 0.5), 0.5, 0.95), 0))


# ---------------------------------------------------------------- butcher block
BB_W, BB_H = (2048, 1024) if FAST else (4096, 2048)
BB_LEN, BB_DEPTH = 3.05, 0.70     # metres covered by the atlas (u along x, v from back edge to front edge + nosing)
STRIP_DEPTH = 0.64                # strips across the top; the last strip continues over the rounded nosing


def butcher_layout(rng):
    n = 16
    w = rng.uniform(0.85, 1.15, n)
    w = w / w.sum() * STRIP_DEPTH
    edges = np.concatenate([[0], np.cumsum(w)])
    edges[-1] = BB_DEPTH
    return edges


def butcher():
    rng = np.random.default_rng(2024)
    W, H = BB_W, BB_H
    pxm_u, pxm_v = W / BB_LEN, H / BB_DEPTH
    srcs = []
    for a, tone in (("oak_veneer_01", (0.29, 0.165, 0.075)), ("white_oak_veneer", (0.33, 0.20, 0.095)), ("white_maple_veneer", (0.38, 0.245, 0.125))):
        c = ph(a, "diff")
        n = dec(ph(a, "nor_gl"))
        r = ph(a, "rough")
        # grain runs vertically in the sources: rotate so it runs along u (counter length)
        c, r = np.rot90(c, 1), np.rot90(r, 1)
        n = rot90_normal(n)
        src_m = 1.83  # physical size of the source texture
        # scale source to atlas pixel density
        tw, th = int(c.shape[1] * pxm_u / (c.shape[1] / src_m) * 2.6), int(c.shape[0] * pxm_v / (c.shape[0] / src_m) * 0.8)
        c = resize(c, tw, th)
        r = resize(r, tw, th)
        n = resize(n, tw, th)
        srcs.append((srgb2lin(grade(c, tone, sat=0.6, contrast=1.35)), n, r))
    col = np.zeros((H, W, 3), np.float32)
    nrm = np.zeros((H, W, 3), np.float32)
    rgh = np.zeros((H, W), np.float32)
    glue = np.zeros((H, W), np.float32)
    edges = butcher_layout(rng)
    vpx = (edges * pxm_v).astype(int)
    for i in range(len(edges) - 1):
        y0, y1 = vpx[i], min(vpx[i + 1], H)
        x = 0
        while x < W:
            seg = int(rng.uniform(0.35, 1.3) * pxm_u)
            x1 = min(W, x + seg)
            s_c, s_n, s_r = srcs[rng.integers(0, 3)]
            ox = rng.integers(0, s_c.shape[1] - (x1 - x))
            oy = rng.integers(0, s_c.shape[0] - (y1 - y0))
            pc = s_c[oy:oy + y1 - y0, ox:ox + x1 - x].copy()
            pn = s_n[oy:oy + y1 - y0, ox:ox + x1 - x].copy()
            pr = s_r[oy:oy + y1 - y0, ox:ox + x1 - x]
            if rng.random() < 0.5:
                pc, pn, pr = pc[:, ::-1], pn[:, ::-1].copy(), pr[:, ::-1]
                pn[..., 0] *= -1
            # board-to-board tone and hue drift
            pc = pc * rng.uniform(0.82, 1.15) * np.array([1, rng.uniform(0.96, 1.03), rng.uniform(0.9, 1.06)], np.float32)
            col[y0:y1, x:x1] = pc
            nrm[y0:y1, x:x1] = pn
            rgh[y0:y1, x:x1] = pr
            if x > 0:
                glue[y0:y1, max(0, x - 1):x + 1] = 1  # butt joint
            x = x1
        if i > 0:
            glue[max(0, y0 - 1):y0 + 1, :] = 1  # glue line between strips
    nosing = vpx[-2]  # start of the last strip (front strip incl. rounded edge)

    # macro oil / use: darker, glossier, more saturated where oiled; lighter, drier, rougher where scrubbed
    oil = noise(W, H, (11, 3), rng, 5)
    use = np.zeros((H, W), np.float32)
    # hero / prep zone around the cutting board (x≈-0.35 → u=(x+2)/2.75), and the sink end
    uu = np.linspace(-2.0, -2.0 + BB_LEN, W)[None, :]
    vv = np.linspace(0, BB_DEPTH, H)[:, None]
    for cx, cz, sx, sz, k in ((-0.35, 0.34, 0.45, 0.18, 1.0), (-1.45, 0.38, 0.35, 0.2, 0.8), (0.45, 0.40, 0.4, 0.2, 0.6)):
        use += k * np.exp(-(((uu - cx) / sx) ** 2 + ((vv - cz) / sz) ** 2))
    use = np.clip(use, 0, 1)
    lin = col * (0.86 + 0.28 * oil[..., None])
    lin = lin * (1 - 0.1 * use[..., None]) + 0.12 * use[..., None] * lum(lin)[..., None]  # scrubbed areas: paler, greyer
    # water rings / stains near the sink, faint scorch near the range end (right edge of atlas = x 0.75)
    stains = np.zeros((H, W), np.float32)
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    for _ in range(14):
        cx = rng.uniform(-1.95, 1.0)
        cz = rng.uniform(0.1, 0.55)
        r = rng.uniform(0.025, 0.05)
        px, py, rr, rv = (cx + 2) * pxm_u, cz * pxm_v, r * pxm_u, r * pxm_v
        d.ellipse([px - rr, py - rv, px + rr, py + rv], outline=int(rng.uniform(40, 110)), width=max(1, int(0.002 * pxm_u)))
    stains = blur(np.asarray(img, np.float32) / 255, 1.5)
    lin *= (1 - 0.35 * stains[..., None])
    # darker, oil-soaked/wet zone around the sink (x -1.86..-1.30 -> atlas), sheen comes from lower roughness below
    wet = np.exp(-(((uu + 1.58) / 0.42) ** 2 + ((vv - 0.33) / 0.30) ** 2)) * (0.6 + 0.4 * noise(W, H, 30, rng, 3))
    lin *= (1 - 0.22 * wet[..., None])
    scorch = np.exp(-(((uu - 0.98) / 0.10) ** 2 + ((vv - 0.42) / 0.06) ** 2)) * 0.5
    lin *= (1 - 0.55 * scorch[..., None] * noise(W, H, 40, rng, 3)[..., None])

    # knife marks: thousands of short fine cuts, dense where food is prepped
    cuts = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(cuts)
    ncut = 2500 if FAST else 9000
    for _ in range(ncut):
        # sample position with density ~ use
        for _try in range(8):
            cx, cz = rng.uniform(-2.0, 1.05), rng.uniform(0.02, 0.62)
            if cz > 0.08 and rng.random() < 0.03 + 0.97 * np.exp(-(((cx + 0.35) / 0.5) ** 2 + ((cz - 0.34) / 0.2) ** 2)):
                break
        ang = rng.normal(np.pi / 2, 0.5) if rng.random() < 0.7 else rng.uniform(0, np.pi)
        ln = rng.uniform(0.005, 0.028)
        x0, y0 = (cx + 2) * pxm_u, cz * pxm_v
        x1, y1 = x0 + np.cos(ang) * ln * pxm_u, y0 + np.sin(ang) * ln * pxm_v
        d.line([x0, y0, x1, y1], fill=int(rng.uniform(40, 170)), width=1)
    cut = np.asarray(cuts, np.float32) / 255
    cut[int((STRIP_DEPTH - 0.012) * pxm_v):] = 0  # no knife marks over the rounded nosing / front face
    cut_soft = blur(cut, 0.7)
    lin = lin * (1 + 0.12 * cut_soft[..., None])  # fresh fibre is lighter

    # glue lines darken a touch, joints tiny groove
    glue_s = blur(glue, 0.6)
    lin *= (1 - 0.35 * glue_s[..., None])

    # roughness: oiled 0.35-0.5, dry / scrubbed up to 0.72, cuts catch light differently (rougher)
    r = 0.33 + 0.16 * (1 - oil) + 0.10 * use - 0.12 * wet + 0.1 * (rgh - rgh.mean()) + 0.25 * cut_soft + 0.15 * stains
    r = np.clip(r, 0.25, 0.85)
    # normal: board grain + cut grooves + glue grooves + subtle cupping per strip
    hgt = -cut_soft * 0.5 - glue_s * 0.6
    cup = np.zeros((H, W), np.float32)
    for i in range(len(edges) - 2):
        y0, y1 = vpx[i], vpx[i + 1]
        t = np.linspace(0, 1, y1 - y0)
        cup[y0:y1] = (np.sin(t * np.pi) * rng.uniform(0.3, 1.0))[:, None]
    hgt += blur(cup, 2) * 1.2
    dn = normal_from_height(hgt, 2.5)
    nb = nrm.copy()
    nb[..., :2] *= 0.8
    nb /= np.linalg.norm(nb, axis=-1, keepdims=True)
    n_out = blend_normals(nb, dn)
    ao = 1 - 0.4 * glue_s - 0.3 * cut_soft
    save("butcher_col.jpg", lin2srgb(lin), 92)
    save("butcher_nrm.jpg", enc(n_out), 92)
    save("butcher_orm.jpg", orm(ao, r, 0), 92)
    butcher_end(edges, rng)


def butcher_end(edges, rng):
    """End-grain face of the strip-laminated top: 0.70 m (depth, u) x 0.04 m (thickness, v)."""
    W, H = (1024, 64) if FAST else (2048, 128)
    pxm_u, pxm_v = W / BB_DEPTH, H / 0.04
    col = np.zeros((H, W, 3), np.float32)
    hgt = np.zeros((H, W), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    zz, hh = xx / pxm_u, yy / pxm_v
    glue = np.zeros((H, W), np.float32)
    for i in range(len(edges) - 1):
        a, b = edges[i], min(edges[i + 1], BB_DEPTH)
        m = (zz >= a) & (zz < b)
        # pith somewhere off the strip: rings appear as arcs
        px = rng.uniform(a - 0.1, b + 0.1)
        py = rng.choice([-1, 1]) * rng.uniform(0.06, 0.25) + 0.02
        rad = np.sqrt((zz - px) ** 2 + (hh - py) ** 2)
        spacing = rng.uniform(0.0018, 0.004)
        ph_ = rad / spacing
        ring = np.abs((ph_ % 1) - 0.25)  # sharp latewood band
        late = np.clip(1 - ring * 6, 0, 1)
        base = np.array([0.20, 0.105, 0.045]) * rng.uniform(0.8, 1.15)
        c = base[None, None, :] * (1 - 0.45 * late[..., None])
        col[m] = c[m]
        hgt[m] = -late[m] * 0.4
        gx = int(a * pxm_u)
        glue[:, max(0, gx - 1):gx + 1] = 1
    pores = (rng.random((H, W)) < 0.02).astype(np.float32)
    col *= (1 - 0.5 * blur(pores, 0.5))[..., None]
    col *= (1 - 0.4 * blur(glue, 0.6))[..., None]
    hgt -= blur(pores, 0.5) * 0.5
    save("butcher_end_col.jpg", lin2srgb(col), 92)
    save("butcher_end_nrm.jpg", enc(normal_from_height(blur(hgt, 0.6), 3)), 92)
    save("butcher_end_orm.jpg", orm(1, np.full((H, W), 0.55, np.float32) + 0.2 * blur(pores, 1), 0), 92)


def rug():
    """Flat-woven cotton runner: cream ground, indigo and rust stripes, weave texture (2.4 x 0.7 m)."""
    rng = np.random.default_rng(18)
    W, H = 2048, 640
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = yy / H  # across the runner
    ground = np.array([0.62, 0.55, 0.43], np.float32)
    indigo = np.array([0.05, 0.08, 0.20], np.float32)
    rust = np.array([0.38, 0.10, 0.05], np.float32)
    col = np.broadcast_to(ground, (H, W, 3)).copy()
    bands = [(0.06, 0.10, indigo), (0.12, 0.135, rust), (0.20, 0.23, indigo), (0.45, 0.55, indigo), (0.49, 0.51, rust),
             (0.77, 0.80, indigo), (0.865, 0.88, rust), (0.90, 0.94, indigo)]
    # hand-woven irregularity: band edges wander, colour abrashes along the length
    wob = (noise(W, 1, 40, rng, 3, tile=False)[0] - 0.5) * 0.006
    for a, b, c in bands:
        m = ((v >= a + wob[None, :]) & (v < b + wob[None, :])).astype(np.float32)
        col = col * (1 - m[..., None]) + c * m[..., None]
    abrash = noise(W, H, (24, 2), rng, 3)
    col *= (0.85 + 0.3 * abrash)[..., None]
    # weave: warp threads along the length (x), weft picks across
    weft = 0.5 + 0.5 * np.sin(yy * np.pi * 2 / 3.2)
    warp = 0.5 + 0.5 * np.sin(xx * np.pi * 2 / 2.6 + np.sin(yy * 0.9) * 0.5)
    hgt = weft * 0.7 + warp * 0.3 + noise(W, H, 128, rng, 2) * 0.4
    col *= (0.82 + 0.25 * hgt)[..., None]
    dirt = noise(W, H, (6, 2), rng, 4)
    col *= (1 - 0.12 * np.clip(dirt - 0.5, 0, 1) * 2)[..., None]
    save("rug_col.jpg", lin2srgb(col))
    save("rug_nrm.jpg", enc(normal_from_height(hgt, 1.5)))
    save("rug_orm.jpg", orm(0.6 + 0.4 * hgt, np.full((H, W), 0.92, np.float32), 0))


JOBS = {"ceiling": ceiling, "rug": rug, "beam": beam, "floor": floor, "walnut": walnut, "brick": brick, "plaster": plaster, "tile": tile, "steel": steel, "grunge": paint_grunge, "butcher": butcher}

if __name__ == "__main__":
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1].split(",")
    for k, f in JOBS.items():
        if only is None or k in only:
            f()
