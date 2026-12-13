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
    """Figured black walnut for the shaker fronts and shelves (2K, 1.8 m tile). The Poly Haven veneer has its grain
    along image v; rotate it so grain runs along U (kitchen_lib.world_uv / gen_cabinetry map U along the grain).
    Adds what a solid-walnut kitchen shows from piece to piece: creamy sap streaks, purple-grey vs warm board
    colour, and patches of curl (cross-grain shimmer in roughness and normal). Pieces sample random offsets."""
    col = np.rot90(ph("walnut_veneer", "diff"), 1)
    nrm = rot90_normal(dec(ph("walnut_veneer", "nor_gl")))
    rough = np.rot90(ph("walnut_veneer", "rough"), 1)
    rng = np.random.default_rng(12)
    h, w = rough.shape
    pxm = w / 1.8
    out = srgb2lin(grade(col, (0.122, 0.064, 0.036), sat=0.85, contrast=2.1))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    # board-to-board colour drift across the grain (rows): warm red-brown vs cool purple-grey
    drift = 0.5 + 0.5 * (resize(rng.random((24, 1)).astype(np.float32), 1, h)[:, 0] - 0.5)
    drift = np.pad(drift, 0)[:, None]
    cool = np.array([0.86, 0.92, 1.12], np.float32)
    warm = np.array([1.10, 1.0, 0.86], np.float32)
    out *= (0.82 + 0.36 * drift)[..., None] * (cool * (1 - drift[..., None]) + warm * drift[..., None])
    # sap streaks: creamy bands along the grain with wavy edges, a grey-green transition zone
    sap = np.zeros((h, w), np.float32)
    for c in (0.18 * h, 0.71 * h):   # two streaks per 1.8 m tile: some pieces show one, most none
        wid = rng.uniform(0.006, 0.016) * pxm
        wob = (noise(w, 1, 6, rng, 3)[0] - 0.5) * wid * 1.6
        d = np.abs(((yy - c - wob[None, :] + h / 2) % h) - h / 2)
        sap = np.maximum(sap, np.clip((wid - d) / (0.35 * wid), 0, 1))
    tran = np.clip(blur(sap, 6) * 1.6 - sap, 0, 1)
    l = lum(out)[..., None] / lum(out).mean(dtype=np.float64)
    sap *= 0.7
    out = out * (1 - sap[..., None]) + np.array([0.27, 0.17, 0.095], np.float32) * (0.75 + 0.25 * l) * sap[..., None]
    out *= (1 - 0.25 * tran[..., None] * np.array([1.0, 0.9, 0.9], np.float32))
    # curl figure in a few patches
    mask = np.clip(noise(w, h, (3, 6), rng, 3) * 3.0 - 2.1, 0, 1)
    curl = np.sin(2 * np.pi * (xx / (0.011 * pxm)) + 2.5 * noise(w, h, (8, 40), rng, 2)) * mask
    out *= (1 + 0.03 * curl)[..., None]
    rgh = np.clip(0.52 + (rough - rough.mean(dtype=np.float64)) * 1.1 + 0.06 * noise(w, h, 8, rng, 4) + 0.03 * curl + 0.05 * sap, 0.38, 0.78)
    pores = blur2((rng.random((h, w)) < 0.02).astype(np.float32), 2.5, 0.6)
    n = blend_normals(nrm, normal_from_height(curl * 0.2 - pores * 0.8, 1.5))
    out *= (1 - 0.25 * np.clip(pores * 3, 0, 1))[..., None]
    save("walnut_col.jpg", lin2srgb(out))
    save("walnut_nrm.jpg", enc(n))
    save("walnut_orm.jpg", orm(1, rgh, 0))
    walnut_end(rng)


def walnut_end(rng):
    """Walnut end grain (shelf and ledge ends, door stile ends): growth-ring arcs, open pores, rays; 0.3 m tile."""
    W = 512
    yy, xx = np.mgrid[0:W, 0:W].astype(np.float32) / W * 0.3
    col = np.zeros((W, W, 3), np.float32)
    hgt = np.zeros((W, W), np.float32)
    for k in range(4):   # four boards side by side, each with its own pith
        m = (xx >= k * 0.075) & (xx < (k + 1) * 0.075)
        px, py = k * 0.075 + rng.uniform(-0.05, 0.12), rng.choice([-1, 1]) * rng.uniform(0.15, 0.4) + 0.15
        rad = np.hypot(xx - px, yy - py)
        f = (rad / rng.uniform(0.002, 0.004)) % 1
        late = np.clip((f - 0.55) / 0.4, 0, 1) ** 1.5 * np.clip((1 - f) / 0.08, 0, 1)
        ray = np.clip(np.cos(np.arctan2(yy - py, xx - px) * rng.uniform(500, 800)) * 3 - 2.7, 0, 1)
        c = np.array([0.062, 0.034, 0.020], np.float32) * rng.uniform(0.85, 1.15) * (1 - 0.35 * late[..., None]) * (1 + 0.2 * ray[..., None])
        col[m] = c[m]
        hgt[m] = (-0.4 * late + 0.2 * ray)[m]
    pores = blur((rng.random((W, W)) < 0.03).astype(np.float32), 0.6)
    col *= (1 - 0.5 * pores)[..., None]
    hgt -= pores
    save("walnut_end_col.jpg", lin2srgb(col))
    save("walnut_end_nrm.jpg", enc(normal_from_height(blur(hgt, 0.7), 2.5)))
    save("walnut_end_orm.jpg", orm(1, np.clip(0.58 + 0.2 * pores, 0, 1), 0))


def brass_handled():
    """Unlacquered brass hardware, laid out along U by how much hands touch it (gen_cabinetry UVs):
    u 0 = crevices / posts (dark brown-olive tarnish, rough), u 1 = the rubbed bar middle / knob face (bright, glossy).
    V carries blotchy tarnish variation so each pull differs."""
    rng = np.random.default_rng(31)
    W, H = 512, 256
    u = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    blot = noise(W, H, (12, 6), rng, 4)
    t = np.clip(u + 0.18 * (blot - 0.5), 0, 1) ** 1.1
    pat = np.array([0.26, 0.17, 0.065], np.float32)
    mid = np.array([0.60, 0.42, 0.18], np.float32)
    pol = np.array([0.88, 0.64, 0.31], np.float32)
    a = np.clip(t * 2, 0, 1)[..., None]
    b = np.clip(t * 2 - 1, 0, 1)[..., None]
    col = pat * (1 - a) + mid * a
    col = col * (1 - b) + pol * b
    green = np.clip(0.35 - t, 0, 1) * np.clip(noise(W, H, (24, 12), rng, 3) * 2 - 0.9, 0, 1)
    col = col * (1 - green[..., None]) + np.array([0.17, 0.18, 0.09], np.float32) * green[..., None]
    spots = np.clip(noise(W, H, (60, 30), rng, 2) * 3 - 2.2, 0, 1) * (1 - t)
    col *= (1 - 0.4 * spots)[..., None]
    rgh = np.clip(0.55 - 0.42 * t + 0.08 * (blot - 0.5) + 0.1 * spots, 0.1, 0.75)
    save("brass_handled_col.jpg", lin2srgb(col))
    save("brass_handled_orm.jpg", orm(1, rgh, 1))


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


# ---------------------------------------------------------------- butcher block (hero surface, SPEC §1/§3)
# Edge-grain top: 16 staves ~4 cm wide run along the counter; each stave row is made of random-length boards
# (0.45-1.5 m) joined by finger joints (some plain butt joints). Grain is synthesised per board in its own frame
# (straight latewood lines with slope/run-out and wobble, fibre streaks, pores, ray flecks, mineral streaks,
# occasional curl), so joints and glue lines are real discontinuities. Use/finish maps are laid out in world
# metres from the BB dict below (§21: tunables are data).
BB_W, BB_H = (1024, 512) if FAST else (2048, 1024)   # 2K ships (SPEC §23a: download size over texel density)
BB_LEN, BB_DEPTH = 3.05, 0.70     # metres covered by the atlas (u along x, v from back edge to front edge + nosing)
STRIP_DEPTH = 0.64                # strips across the top; the last strip continues over the rounded nosing
BB_X0 = -2.0                      # world x at u = 0 (gen_cabinetry.counter_uv)
BB = dict(
    strips=24,
    species=(  # (weight, linear tone) oiled hard maple: honey, brown heartwood, pale sapwood
        (0.70, (0.40, 0.270, 0.118)), (0.15, (0.27, 0.168, 0.070)), (0.10, (0.47, 0.345, 0.170)), (0.05, (0.12, 0.068, 0.036))),  # maple honey / brown heart / pale sap, walnut
    stave_len=(0.9, 2.4), finger_pitch=0.006, finger_len=0.008, finger_prob=0.0,
    sink=(-1.86, -1.30, 0.12, 0.54),   # x0, x1, d0, d1 (d = metres from the back edge, z = d - 0.64)
    faucet=(-1.58, 0.055), board=(-0.35, 0.34), range_x=1.05, scorch=(0.80, 0.40, 0.095),
    knife_sessions=700, scratches=9000, dents=420,
)


def blur2(a, ru, rv):
    """Anisotropic separable gaussian: ru px along u (axis 1), rv px along v (axis 0)."""
    out = a.astype(np.float32)
    for ax, r in ((1, ru), (0, rv)):
        if r <= 0:
            continue
        k = max(1, int(r * 3))
        w = np.exp(-0.5 * (np.arange(-k, k + 1) / r) ** 2).astype(np.float32)
        w /= w.sum()
        acc = np.zeros_like(out)
        for i, wi in enumerate(w):
            acc += wi * np.roll(out, i - k, axis=ax)
        out = acc
    return out


def streaks(W, H, rng, lu, lv=1):
    """Fibre-like streak field in [0,1]: independent per v cell, correlated over lu px along u."""
    g = rng.random((max(1, H // lv), max(2, W // lu))).astype(np.float32)
    return resize(g, W, H)


def height_normal(h, du, dv):
    """Metric height (m) on a (du, dv) m/px grid -> OpenGL tangent normal (image up = +v = toward the back)."""
    gy, gx = np.gradient(h)
    n = np.stack([-gx / du, gy / dv, np.ones_like(h)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def butcher_layout(rng):
    n = BB["strips"]
    w = rng.uniform(0.93, 1.07, n)
    w = w / w.sum() * STRIP_DEPTH
    edges = np.concatenate([[0], np.cumsum(w)])
    edges[-1] = BB_DEPTH
    sp_w = np.array([s[0] for s in BB["species"]])
    species = rng.choice(len(sp_w), size=(n, 64), p=sp_w / sp_w.sum())
    return edges, species


def knife_marks(rng, W, H):
    """Clustered cut sessions (each a hand at work: one dominant direction, lognormal lengths, a rocking curve,
    an age), plus fine hairline scratches and dents. Drawn at 2x and box-filtered. Returns depth, freshness, dent."""
    S = 2
    cw, ch = W * S, H * S
    dep, fre, dnt = (Image.new("L", (cw, ch), 0) for _ in range(3))
    dd, df, dn = ImageDraw.Draw(dep), ImageDraw.Draw(fre), ImageDraw.Draw(dnt)
    sx0, sx1, sd0, sd1 = BB["sink"]
    bx, bd = BB["board"]

    def P(x, d):
        return ((x - BB_X0) / BB_LEN * cw, d / BB_DEPTH * ch)

    def ok(x, d):
        return 0.025 < d < 0.622 and BB_X0 < x < BB_X0 + BB_LEN and not (sx0 - 0.01 < x < sx1 + 0.01 and sd0 - 0.01 < d < sd1 + 0.01)

    def centre():
        while True:
            r = rng.random()
            if r < 0.40:
                x, d = rng.normal(bx, 0.28), rng.normal(bd, 0.12)
            elif r < 0.92:
                x, d = rng.uniform(-1.15, 1.0), rng.uniform(0.06, 0.6)
            else:
                x, d = rng.uniform(-2.0, 1.05), rng.uniform(0.03, 0.62)
            if ok(x, d):
                return x, d

    n_sess = BB["knife_sessions"] // (3 if FAST else 1)
    for _ in range(n_sess):
        cx, cd = centre()
        dom = np.pi / 2 + rng.normal(0, 0.3) if rng.random() < 0.72 else rng.uniform(0, np.pi)
        n = int(np.clip(rng.lognormal(2.7, 0.8), 2, 120))
        spx, spd = rng.uniform(0.008, 0.05), rng.uniform(0.006, 0.035)
        age = rng.random() ** 0.7
        chop = rng.random() < 0.2          # short deep cleaver/chef's-knife chops vs long slicing strokes
        for _k in range(n):
            ox, od = cx + rng.normal(0, spx), cd + rng.normal(0, spd)
            a = dom + rng.normal(0, 0.05 + 0.12 * rng.random())
            L = float(np.clip(rng.lognormal(np.log(0.009 if chop else 0.024), 0.55), 0.003, 0.09))
            bend = rng.normal(0, 0.06) * L
            pts = []
            for j in range(6):
                t = j / 5
                px = ox + np.cos(a) * L * t - np.sin(a) * bend * 4 * t * (1 - t)
                pd = od + np.sin(a) * L * t + np.cos(a) * bend * 4 * t * (1 - t)
                if not ok(px, pd):
                    break
                pts.append(P(px, pd))
            if len(pts) < 2:
                continue
            depth = rng.uniform(0.35, 1.0) * (1.0 if chop else 0.7) * (1 - 0.65 * age)
            wpx = 2 if (chop or rng.random() < 0.25) else 1
            dd.line(pts, fill=int(255 * depth), width=wpx)
            df.line(pts, fill=int(255 * (1 - age)), width=wpx)
    for _ in range(BB["scratches"] // (3 if FAST else 1)):   # hairlines: utensils, plates, crumbs dragged
        x, d = (centre() if rng.random() < 0.5 else (rng.uniform(-2.0, 1.05), rng.uniform(0.02, 0.63)))
        if not ok(x, d):
            continue
        a, L = rng.uniform(0, np.pi), rng.uniform(0.004, 0.05)
        dd.line([P(x, d), P(x + np.cos(a) * L, d + np.sin(a) * L)], fill=int(rng.uniform(12, 45)), width=1)
    for _ in range(BB["dents"] // (3 if FAST else 1)):        # dents: dropped pans, cans; more along the front
        x = rng.uniform(-2.0, 1.05)
        d = 0.66 - abs(rng.normal(0, 0.05)) if rng.random() < 0.5 else rng.uniform(0.02, 0.64)
        r = rng.uniform(0.0008, 0.003)
        p = P(x, d)
        rx, ry = r / BB_LEN * cw, r / BB_DEPTH * ch
        dn.ellipse([p[0] - rx, p[1] - ry, p[0] + rx, p[1] + ry], fill=int(rng.uniform(80, 255)))
    f = lambda im: np.asarray(im.resize((W, H), Image.BOX), np.float32) / 255  # noqa: E731
    return f(dep), f(fre), blur(f(dnt), 1.2)


def butcher():
    rng = np.random.default_rng(2024)
    W, H = BB_W, BB_H
    du, dv = BB_LEN / W, BB_DEPTH / H
    U = (np.arange(W, dtype=np.float32) + 0.5) * du
    V = (np.arange(H, dtype=np.float32) + 0.5) * dv
    edges, species = butcher_layout(rng)
    tones = np.array([s[1] for s in BB["species"]], np.float32)
    col = np.zeros((H, W, 3), np.float32)
    hgt = np.zeros((H, W), np.float32)
    rgh_g = np.zeros((H, W), np.float32)     # per-board roughness offsets (latewood/flecks)
    glue = np.zeros((H, W), np.float32)
    fib = streaks(W, H, rng, 6) * 0.25 + streaks(W, H, rng, 40, 3) * 0.75
    pores = resize((rng.random((H, W // 3)) < 0.018).astype(np.float32), W, H)
    fleck = blur2((rng.random((H, W)) < 0.0022).astype(np.float32), 1.6, 0.5)
    fleck = np.clip(fleck / (fleck.max() + 1e-6) * 3, 0, 1)
    global RINGS, BROAD
    RINGS = (0.35 + 1.3 * rng.random(8192) ** 1.5).astype(np.float32)
    BROAD = rng.random(8192).astype(np.float32)
    BROAD = (BROAD + np.roll(BROAD, 1) + np.roll(BROAD, 2) + np.roll(BROAD, -1)) / 4
    BROAD = (BROAD - BROAD.min()) / np.ptp(BROAD)
    p_f, a_f = BB["finger_pitch"], BB["finger_len"]
    fslope = np.sqrt(1 + (2 * a_f / p_f) ** 2)
    strip_tone = []
    for i in range(len(edges) - 1):
        r0, r1 = int(round(edges[i] / dv)), min(H, int(round(edges[i + 1] / dv)))
        t = V[r0:r1] - edges[i]
        wstrip = edges[i + 1] - edges[i] if i < len(edges) - 2 else STRIP_DEPTH - edges[i]
        bl, x = [], -rng.uniform(0.05, 1.2)
        while x < BB_LEN:
            bl.append(x)
            x += rng.uniform(*BB["stave_len"])
        if i == len(edges) - 2:          # the front strip (it wraps the nosing) is one full-length board: no seams on the edge
            bl = [-0.05]
        b = np.array(bl, np.float32)
        nb = len(b)
        finger = rng.random(nb) < BB["finger_prob"]
        fph = rng.random(nb)
        tri = np.abs(((t[None, :] / p_f + fph[:, None]) % 1) * 2 - 1)            # (nb, R)
        prof = np.where(finger[:, None], a_f * (np.clip(tri * 1.2 - 0.1, 0, 1) - 0.5), 0.0).astype(np.float32)
        idx = np.clip(np.searchsorted(b, U, "right") - 1, 0, nb - 1)
        Pl = prof[idx].T                                                      # (R, W)
        nxt = np.minimum(idx + 1, nb - 1)
        Pr = prof[nxt].T
        dl = U[None, :] - b[idx][None, :] - Pl
        dr = (b[nxt][None, :] + Pr - U[None, :]) + np.where(nxt == idx, 9.0, 0.0)[None, :]
        sid = idx[None, :] - (dl < 0) + (dr <= 0)
        sid = np.clip(sid, 0, nb - 1)
        sl = np.where(finger[idx], fslope, 1.0)[None, :]
        sr = np.where(finger[nxt], fslope, 1.0)[None, :]
        dj = np.minimum(np.abs(dl) / sl, np.abs(dr) / sr)
        glue[r0:r1] = np.maximum(glue[r0:r1], np.exp(-(dj / 0.0003) ** 2))
        # per-board parameters
        sp = species[i, :nb] if nb <= 64 else rng.integers(0, len(tones), nb)
        tone = tones[sp] * rng.uniform(0.86, 1.14, (nb, 1)) * np.stack([np.ones(nb), rng.uniform(0.97, 1.03, nb), rng.uniform(0.92, 1.06, nb)], -1)
        strip_tone.append(tone.mean(0))
        spacing = rng.uniform(0.0018, 0.0042, nb)
        slope = rng.normal(0, 0.012, nb)
        A1, L1, P1 = rng.uniform(0.0001, 0.0007, nb), rng.uniform(0.12, 0.6, nb), rng.uniform(0, 6.3, nb)
        A2, L2, P2 = rng.uniform(0.00002, 0.00008, nb), rng.uniform(0.04, 0.12, nb), rng.uniform(0, 6.3, nb)
        ph0 = rng.random(nb)
        lc = np.where(sp >= 1, rng.uniform(0.20, 0.32, nb), rng.uniform(0.15, 0.27, nb))
        curl = (rng.random(nb) < 0.12) * rng.uniform(0.3, 1.0, nb)
        curl_p = rng.uniform(0.004, 0.009, nb)
        S = U[None, :] - b[sid]
        T = t[:, None] + 0.0 * S
        g = lambda arr: arr[sid]  # noqa: E731
        off = g(slope) * S + g(A1) * np.sin(2 * np.pi * S / g(L1) + g(P1)) + g(A2) * np.sin(2 * np.pi * S / g(L2) + g(P2))
        phase = (T + off + 0.00025 * (fib[r0:r1] - 0.5)) / g(spacing) + g(ph0)
        f = phase % 1
        late = np.clip((f - 0.45) / 0.45, 0, 1) ** 2 * np.clip((1 - f) / 0.14, 0, 1)
        ring = (np.floor(phase).astype(np.int64) + (sid * 997)) % RINGS.size     # every growth ring its own darkness
        late = late * RINGS[ring]
        band = 1 + 0.20 * (BROAD[ring] * (1 - f) + BROAD[(ring + 1) % RINGS.size] * f - 0.5)  # streaks follow the rings
        cu = g(curl) * np.sin(2 * np.pi * (S + 0.004 * np.sin(T * 300)) / g(curl_p))
        c = g(tone) * ((1 - g(lc) * late) * band * (1 + 0.08 * (fib[r0:r1] - 0.5)) * (1 - 0.10 * pores[r0:r1])
                       * (1 + 0.10 * fleck[r0:r1]) * (1 + 0.035 * cu))[..., None]
        # heartwood/sapwood boundary running along some boards (slightly skewed), slow tone drift along each board
        hd = np.where(rng.random(nb) < 0.45, rng.uniform(0.08, 0.28, nb), 0.0)
        th = rng.uniform(-0.01, wstrip + 0.01, nb)
        hs = rng.normal(0, 0.02, nb)
        side = rng.choice([-1, 1], nb)
        heart = np.clip(0.5 + g(side) * (T - g(th) - g(hs) * S + off) / 0.006, 0, 1)
        LL, PP = rng.uniform(0.15, 0.6, nb), rng.uniform(0, 6.3, nb)
        c = c * (1 - (g(hd) * heart)[..., None] * np.array([0.8, 1.0, 1.15], np.float32)) * (1 + 0.07 * np.sin(2 * np.pi * S / g(LL) + g(PP)))[..., None]
        # mineral streaks (grey-olive, along the grain) on some boards
        for k in np.nonzero(rng.random(nb) < 0.3)[0]:
            sc, tc = rng.uniform(0, b[k + 1] - b[k] if k + 1 < nb else 1.0), rng.uniform(0, wstrip)
            ln, wd = rng.uniform(0.03, 0.16), rng.uniform(0.0008, 0.004)
            m = np.exp(-((S - sc) / ln) ** 2 - ((T + off - tc) / wd) ** 2) * (sid == k) * rng.uniform(0.3, 0.7)
            c = c * (1 - m[..., None]) + (lum(c)[..., None] * np.array([0.66, 0.60, 0.50], np.float32)) * m[..., None]
        col[r0:r1] = c
        cup = rng.uniform(0.00004, 0.00022) * np.sin(np.pi * np.clip(t / wstrip, 0, 1))[:, None] if i < len(edges) - 2 else 0
        hgt[r0:r1] = cup + 0.000012 * late - 0.000015 * pores[r0:r1] + 0.000012 * cu
        rgh_g[r0:r1] = g(rng.uniform(-0.05, 0.05, nb)) - 0.04 * late + 0.06 * pores[r0:r1] - 0.08 * fleck[r0:r1] + 0.03 * cu
        if i > 0:   # glue line between strips
            ge = np.exp(-((V[max(0, r0 - 4):r0 + 4] - edges[i]) / 0.00022) ** 2)
            glue[max(0, r0 - 4):r0 + 4] = np.maximum(glue[max(0, r0 - 4):r0 + 4], ge[:, None])
    print("  boards done")
    # ---------------------------------------------------------------- world-space use / finish maps (computed at 1/4)
    w4, h4 = W // 4, H // 4
    X = BB_X0 + (np.arange(w4, dtype=np.float32) + 0.5) * (BB_LEN / w4)
    D = (np.arange(h4, dtype=np.float32) + 0.5) * (BB_DEPTH / h4)
    X, D = np.meshgrid(X, D)
    sx0, sx1, sd0, sd1 = BB["sink"]
    sdist = np.hypot(np.maximum(np.maximum(sx0 - X, X - sx1), 0), np.maximum(np.maximum(sd0 - D, D - sd1), 0))
    oil = noise(w4, h4, (5, 9), rng, 5)                                        # rag-wiped oil, streaky along the grain
    wet = np.exp(-sdist / 0.04) * (0.55 + 0.45 * noise(w4, h4, (40, 10), rng, 3))
    drip = ((X > sx0 - 0.03) & (X < sx1 + 0.03)) * np.clip((D - sd1) / 0.015, 0, 1) * np.clip((0.69 - D) / 0.02, 0, 1)
    wet = np.clip(wet + 0.6 * drip * noise(w4, h4, (90, 3), rng, 3), 0, 1)
    fx, fd = BB["faucet"]
    wet = np.maximum(wet, 0.9 * np.exp(-(((X - fx) / 0.07) ** 2 + ((D - fd) / 0.045) ** 2)))
    bx, bd = BB["board"]
    use = np.exp(-(((X - bx) / 0.40) ** 2 + ((D - bd) / 0.18) ** 2)) + 0.8 * np.exp(-(((X - 0.40) / 0.40) ** 2 + ((D - 0.36) / 0.2) ** 2))
    use = np.clip(use * (0.75 + 0.5 * noise(w4, h4, 12, rng, 3)), 0, 1)
    heat = np.exp(-np.maximum(BB["range_x"] - X, 0) / 0.11) * (0.6 + 0.4 * noise(w4, h4, 30, rng, 3))
    front = np.exp(-np.abs(D - 0.648) / 0.022)                                  # nosing: hands, hips, sleeves
    back = np.exp(-D / 0.012)                                                   # grime line at the backsplash
    front2 = np.clip((D - 0.49) / 0.1, 0, 1)                                    # hand-rubbed front 150 mm: glossier
    up = lambda a: resize(a.astype(np.float32), W, H)  # noqa: E731
    oil, wet, use, heat, front, back, front2 = map(up, (oil, wet, use, heat, front, back, front2))
    print("  zones done")
    # stains: mug/glass rings, water tide marks round the sink, an oil splash by the range, a tomato ghost by the board
    st = Image.new("L", (W, H), 0)
    sd_ = ImageDraw.Draw(st)
    gl = Image.new("L", (W, H), 0)          # glossy wet drops
    gd = ImageDraw.Draw(gl)

    def E(dr, x, d, rx, ry, **kw):
        px, py = (x - BB_X0) / du, d / dv
        dr.ellipse([px - rx / du, py - ry / dv, px + rx / du, py + ry / dv], **kw)
    for _ in range(4):
        x, d, r = rng.uniform(-0.2, 0.9), rng.uniform(0.08, 0.5), rng.uniform(0.035, 0.045)
        E(sd_, x, d, r, r, outline=int(rng.uniform(20, 45)), width=max(1, int(rng.uniform(0.0012, 0.0025) / du)))
    for _ in range(5):
        x, d, r = rng.uniform(sx0 - 0.12, sx1 + 0.15), rng.uniform(0.02, 0.66), rng.uniform(0.02, 0.06)
        E(sd_, x, d, r * rng.uniform(0.8, 1.3), r, outline=int(rng.uniform(40, 100)), width=max(1, int(0.0015 / du)))
    for _ in range(28):  # water drops around the sink rim: dark and glassy
        a = rng.uniform(0, 2 * np.pi)
        x = (sx0 + sx1) / 2 + np.cos(a) * ((sx1 - sx0) / 2 + rng.uniform(0.005, 0.07))
        d = (sd0 + sd1) / 2 + np.sin(a) * ((sd1 - sd0) / 2 + rng.uniform(0.005, 0.07))
        r = rng.uniform(0.0015, 0.006)
        E(gd, x, d, r * rng.uniform(0.7, 1.4), r, fill=255)
    for _ in range(6):   # a couple of larger wipe-smears in front of the sink
        E(gd, rng.uniform(sx0, sx1), rng.uniform(sd1 + 0.02, 0.62), rng.uniform(0.02, 0.05), rng.uniform(0.006, 0.015), fill=int(rng.uniform(120, 220)))
    stain = blur(np.asarray(st, np.float32) / 255, 1.2)
    gloss = blur(np.asarray(gl, np.float32) / 255, 1.0)
    oil_sp = Image.new("L", (W, H), 0)
    od = ImageDraw.Draw(oil_sp)
    for _ in range(18):
        r = rng.uniform(0.002, 0.012)
        E(od, rng.uniform(0.7, 1.04), rng.uniform(0.1, 0.6), r, r, fill=int(rng.uniform(80, 200)))
    oilsp = blur(np.asarray(oil_sp, np.float32) / 255, 2.0)
    Xf = BB_X0 + U[None, :]
    Df = V[:, None]
    scx, scd, scr = BB["scorch"]
    rr = np.hypot(Xf - scx, Df - scd)
    ang = np.arctan2(Df - scd, Xf - scx)
    scorch = np.exp(-((rr - scr) / 0.004) ** 2) * np.clip(np.cos(ang - 0.6) * 1.4 - 0.2, 0, 1) * 0.8 + 0.25 * np.exp(-((rr - scr * 0.6) / 0.03) ** 2)
    tomato = np.exp(-(((Xf + 0.62) / 0.018) ** 2 + ((Df - 0.22) / 0.012) ** 2)) * 0.5
    cut, fresh, dent = knife_marks(rng, W, H)
    cutv = blur(cut, 0.6)
    print("  marks done")
    # ---------------------------------------------------------------- compose colour
    lin = col * (0.88 + 0.22 * oil[..., None])                                       # oiled: deeper, richer
    lin = lin * (1 - 0.42 * glue[..., None])
    g = lum(lin)[..., None]
    lin = lin * (1 + 0.02 * use[..., None]) * (1 - 0.12 * use[..., None]) + 0.12 * use[..., None] * g * 1.02   # scrubbed: paler, greyer
    wetc = np.clip(wet, 0, 1)[..., None]
    lin = lin * (1 - 0.34 * wetc) * (1 - 0.15 * wetc * np.array([0, 0.1, 0.25], np.float32))  # water: darker, grey-brown
    lin *= (1 - 0.35 * heat[..., None] * np.array([0.8, 1.0, 1.2], np.float32))           # heat browning by the range
    lin *= (1 - 0.30 * stain[..., None] * np.array([0.9, 1.0, 1.15], np.float32))
    lin *= (1 - 0.35 * oilsp[..., None])
    lin *= (1 - 0.85 * scorch[..., None] * np.array([0.85, 1.0, 1.1], np.float32))
    lin = lin * (1 - tomato[..., None]) + tomato[..., None] * lin * np.array([1.25, 0.75, 0.55], np.float32)
    lin *= (1 - 0.22 * back[..., None])
    lin = lin * (1 + 0.10 * front[..., None])                                           # nosing rubbed paler
    lin *= (1 + (0.10 * fresh - 0.12 * (1 - fresh))[..., None] * np.clip(cutv * 1.6, 0, 1)[..., None])        # fresh fibre light, old cuts dirty
    lin *= (1 - 0.18 * dent[..., None])
    lin *= (1 - 0.12 * gloss[..., None])
    # front face (below the nosing) slightly darker, the roundover itself burnished so it catches a spec line
    rnd = np.exp(-((Df - 0.638) / 0.006) ** 2)
    fface = np.clip((Df - 0.646) / 0.004, 0, 1)
    lin *= (1 - 0.14 * fface[..., None])
    # ---------------------------------------------------------------- roughness
    r = (0.36 + 0.16 * (1 - oil) - 0.08 * front2 + 0.16 * use + 0.10 * front + 0.15 * back - 0.10 * heat * (1 - use) - 0.06 * wet
         + rgh_g + 0.06 * (fib - 0.5) - 0.08 * cutv * fresh + 0.04 * cutv + 0.10 * stain - 0.12 * oilsp + 0.1 * glue)
    r = r * (1 - gloss) + 0.06 * gloss
    r = r * (1 - 0.4 * rnd) + 0.34 * 0.4 * rnd + 0.15 * fface
    r = np.clip(r, 0.05, 0.85)
    # ---------------------------------------------------------------- normal (metric heights)
    h = hgt - 0.00004 * glue - 0.00015 * cutv - 0.00025 * dent
    h = h * (1 - 0.7 * gloss[...]) + 0.00002 * gloss
    n = height_normal(h, du, dv)
    ao = 1 - 0.35 * glue - 0.35 * np.clip(cutv * 2, 0, 1) - 0.15 * pores - 0.2 * dent
    save("butcher_col.jpg", lin2srgb(lin), 92)
    save("butcher_nrm.jpg", enc(n), 92)
    save("butcher_orm.jpg", orm(ao, r, 0), 92)
    m = lin.reshape(-1, 3).mean(0, dtype=np.float64)
    print("  mean linear albedo", m.round(3), "roughness mean", float(r.mean(dtype=np.float64)))
    butcher_end(edges, strip_tone, rng)


def butcher_end(edges, strip_tone, rng):
    """End-grain face of the strip-laminated top: 0.70 m (depth, u) x 0.04 m (thickness, v). Each stave shows its
    growth rings as arcs (pith off the stave), rays, pores; end grain soaks oil so it reads darker and drier."""
    W, H = (1024, 64) if FAST else (2048, 128)
    pxm_u, pxm_v = W / BB_DEPTH, H / 0.04
    col = np.zeros((H, W, 3), np.float32)
    hgt = np.zeros((H, W), np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    zz, hh = (xx + 0.5) / pxm_u, (yy + 0.5) / pxm_v
    glue = np.zeros((H, W), np.float32)
    for i in range(len(edges) - 1):
        a, b = edges[i], min(edges[i + 1], BB_DEPTH)
        m = (zz >= a) & (zz < b)
        px = rng.uniform(a - 0.15, b + 0.15)
        py = rng.choice([-1, 1]) * rng.uniform(0.08, 0.3) + 0.02
        rad = np.sqrt((zz - px) ** 2 + (hh - py) ** 2)
        ang = np.arctan2(hh - py, zz - px)
        spacing = rng.uniform(0.0016, 0.0035)
        f = (rad / spacing) % 1
        late = np.clip((f - 0.4) / 0.5, 0, 1) ** 1.5 * np.clip((1 - f) / 0.1, 0, 1)
        ray = np.clip(np.cos(ang * rng.uniform(900, 1400)) * 3 - 2.6, 0, 1)
        base = np.asarray(strip_tone[i], np.float32) * 0.50 * rng.uniform(0.8, 1.2)
        c = base[None, None, :] * (1 - 0.6 * late[..., None]) * (1 + 0.15 * ray[..., None])
        col[m] = c[m]
        hgt[m] = (-late * 0.4 + ray * 0.2)[m]
        gx = int(a * pxm_u)
        glue[:, max(0, gx - 1):gx + 1] = 1
    pores = (rng.random((H, W)) < 0.05).astype(np.float32)
    col *= (1 - 0.45 * blur(pores, 0.5))[..., None]
    col *= (1 - 0.6 * blur(glue, 0.8))[..., None]
    col *= (0.9 + 0.2 * noise(W, H, (12, 2), rng, 3))[..., None]
    hgt -= blur(pores, 0.5) * 0.6
    save("butcher_end_col.jpg", lin2srgb(col), 92)
    save("butcher_end_nrm.jpg", enc(normal_from_height(blur(hgt, 0.6), 3)), 92)
    save("butcher_end_orm.jpg", orm(1, np.full((H, W), 0.70, np.float32) + 0.2 * blur(pores, 1), 0), 92)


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


JOBS = {"ceiling": ceiling, "rug": rug, "beam": beam, "floor": floor, "walnut": walnut, "brass_handled": brass_handled, "brick": brick, "plaster": plaster, "tile": tile, "steel": steel, "grunge": paint_grunge, "butcher": butcher}

if __name__ == "__main__":
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1].split(",")
    for k, f in JOBS.items():
        if only is None or k in only:
            f()
