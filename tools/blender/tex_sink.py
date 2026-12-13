#!/usr/bin/env python3
"""Sink-corner textures (environment track, unit: sink). System python (numpy + Pillow):

    python3 tools/blender/tex_sink.py

Writes to assets/build/textures/kitchen/ (embedded into kitchen.glb by the build):
    sink_wall_*    bowl walls, NON-tiling, unwrapped: u = perimeter arc length / WALL_U_M, v = profile distance from the
                   rim / WALL_V_M (gen_sink.py writes matching UVs). Horizontal #4 brushing, splash spots denser low down.
    sink_floor_*   bowl floor, NON-tiling, planar over the bowl footprint (u = x, v = z): brushing along x, dried
                   water-drop rings, a faint limescale haze pooled around the rear drain and a couple of dried puddle tide lines.
    strainer_*     basket-strainer perforated disc (planar, 0..1 over the basket diameter).
    brass_patina_* unlacquered brass, tileable: bright metal with a mottled brown/olive living-finish patina.
    brass_polished_* unlacquered brass where hands rub it (lever, spout tip): bright, finely scratched.
NYC water is soft (facts: environment-sink.json), so the spotting is faint, never crusted.
Deterministic (seeded). Bowl dimensions come from content/scene/kitchen.json → sink.
"""
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitchen_textures as KT  # noqa: E402
from kitchen_textures import blur, enc, lin2srgb, noise, normal_from_height, orm, resize, save  # noqa: E402

# Shared with gen_sink.py (keep in sync): metres covered by the wall atlas.
WALL_U_M, WALL_V_M = 2.0, 0.27
STEEL = 0.56          # linear base of #4 stainless (matches kitchen_textures.steel)
LIME = np.array([0.62, 0.62, 0.59], np.float32)   # dried mineral film (dielectric, whitish)


def sink_spec():
    L = json.load(open(os.path.join(KT.ROOT, "content", "scene", "kitchen.json")))
    return L["sink"]


def streaks(h, w, rng, cells=(2048, 512, 128)):
    """Brushing streaks along U (image x), normalised to zero mean / unit std."""
    s = np.zeros((h, w), np.float32)
    for c, amp in zip(cells, (0.5, 0.3, 0.2)):
        col = resize(rng.random((min(c, h * 2), 1)).astype(np.float32), 1, h)
        along = resize(rng.random((min(c, h * 2), 6)).astype(np.float32), w, h)
        s += amp * (col * 0.85 + along * 0.15)
    return (s - s.mean(dtype=np.float64)) / (s.std(dtype=np.float64) + 1e-6)


def spot(canvas, cx, cy, r, rng, rim=0.12, fill=0.25, sx=1.0):
    """Stamp one dried drop ring (irregular rim) into canvas (2-D float). sx stretches x (non-square texel density)."""
    h, w = canvas.shape
    R = int(r * 1.4) + 2
    x0, x1, y0, y1 = int(cx - R * sx), int(cx + R * sx) + 1, int(cy - R), int(cy + R) + 1
    if x1 < 0 or y1 < 0 or x0 >= w or y0 >= h:
        return
    xs, ys = np.meshgrid(np.arange(max(x0, 0), min(x1, w)), np.arange(max(y0, 0), min(y1, h)))
    dx, dy = (xs - cx) / sx, ys - cy
    th = np.arctan2(dy, dx)
    wob = 1 + 0.05 * np.sin(2 * th + rng.random() * 6.3) + 0.04 * np.sin(5 * th + rng.random() * 6.3) + 0.025 * np.sin(9 * th + rng.random() * 6.3)
    d = np.sqrt(dx * dx + dy * dy) / (r * wob)
    v = np.exp(-((d - 1) / rim) ** 2) + fill * np.clip(1 - d, 0, 1) ** 0.5
    canvas[max(y0, 0):min(y1, h), max(x0, 0):min(x1, w)] = np.maximum(canvas[max(y0, 0):min(y1, h), max(x0, 0):min(x1, w)], v * rng.uniform(0.35, 1.0))


def steel_maps(name, h, w, lime, rng, stretch_v=1.0):
    st = streaks(h, w, rng, cells=(4096, 1024, 384))     # finer than kitchen steel: #4 hairline, no 2 mm bands
    smudge = np.clip(noise(w, h, 4, rng, 3) * 1.5 - 0.65, 0, 1) * 0.5
    lime = np.clip(lime, 0, 1)
    base = np.full((h, w, 3), STEEL, np.float32) * (1 + 0.008 * st)[..., None] * np.array([0.985, 1.0, 1.03], np.float32)   # neutral-cool, so warm bounce doesn't go bronze
    base = base * (1 - 0.03 * smudge[..., None])
    col = base * (1 - lime[..., None] * 0.55) + LIME * lime[..., None] * 0.55
    rgh = np.clip(0.31 + 0.02 * st + 0.06 * smudge + 0.30 * lime, 0.2, 0.65)
    metal = np.clip(1 - 0.55 * lime, 0, 1)
    hgt = st * 0.15 + blur(lime, 1.0) * 0.6
    save(f"{name}_col.jpg", lin2srgb(col))
    save(f"{name}_nrm.jpg", enc(normal_from_height(blur(hgt, 0.6), 0.5)))
    save(f"{name}_orm.jpg", orm(1, rgh, metal))


def sink_wall():
    rng = np.random.default_rng(301)
    w, h = 2048, 512
    sx = (w / WALL_U_M) / (h / WALL_V_M)           # texel aspect: px per metre in u vs v
    lime = np.zeros((h, w), np.float32)
    px = h / WALL_V_M                               # px per metre (v)
    for _ in range(1400):                           # splash spots, denser toward the floor (v → 1), mostly tiny
        v = 1 - rng.random() ** 2.6
        r = (0.0006 + 0.0022 * rng.random() ** 3) * px
        spot(lime, rng.random() * w, v * h, r, rng, sx=sx)
    # faint dried run-marks: vertical streaks from the rim down
    runs = np.zeros((h, w), np.float32)
    for _ in range(40):
        x = int(rng.random() * w)
        L = int(rng.uniform(0.2, 0.8) * h)
        y0 = int(rng.uniform(0, 0.4) * h)
        runs[y0:y0 + L, x:x + 2] += np.linspace(0.6, 0.0, len(runs[y0:y0 + L, x]))[:, None] * rng.uniform(0.2, 0.6)
    runs = blur(runs, 1.2)
    lime = lime * 0.6 + runs * 0.35
    lime += 0.08 * np.linspace(0, 1, h)[:, None] ** 3     # slight haze near the cove
    steel_maps("sink_wall", h, w, lime, rng)


def sink_floor():
    s = sink_spec()
    W, D = s["x1"] - s["x0"], s["z1"] - s["z0"]
    rng = np.random.default_rng(302)
    w = 1024
    h = int(round(w * D / W))
    px = w / W
    dcx = 0.5 * w
    dcy = (s.get("drain_from_back", 0.11)) * px            # image y grows with glTF z (back → front)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rd = np.sqrt((xx - dcx) ** 2 + (yy - dcy) ** 2) / px    # metres from the drain centre
    lime = np.zeros((h, w), np.float32)
    # haze pooled around the drain (water drains last there), irregular outline
    n = noise(w, h, 6, rng, 4, tile=False)
    lime += 0.32 * np.exp(-(rd / (0.085 + 0.03 * n)) ** 2)
    # dried puddle tide lines: irregular rings about the drain
    th = np.arctan2(yy - dcy, xx - dcx)
    for R, a in ((0.115, 0.35), (0.17, 0.22), (0.07, 0.25)):
        wob = R * (1 + 0.18 * np.sin(2 * th + rng.random() * 6) + 0.1 * np.sin(5 * th + rng.random() * 6) + 0.12 * (n - 0.5))
        lime += a * np.exp(-((rd - wob) / 0.0022) ** 2) * (0.5 + 0.5 * noise(w, h, 12, rng, 3, tile=False))
    drops = np.zeros((h, w), np.float32)
    for _ in range(1100):                                   # drop rings, mostly tiny
        r = (0.0007 + 0.0035 * rng.random() ** 3) * px
        spot(drops, rng.random() * w, rng.random() * h, r, rng)
    for _ in range(6):                                      # a few bigger dried splashes
        spot(drops, rng.random() * w, rng.random() * h, rng.uniform(0.006, 0.011) * px, rng, rim=0.08, fill=0.1)
    lime += 0.45 * drops
    # keep the very edges (where the floor meets the cove) clean so the wall atlas joins without a step
    edge = np.minimum.reduce([xx, w - 1 - xx, yy, h - 1 - yy]) / (0.012 * px)
    lime *= np.clip(edge, 0, 1)
    steel_maps("sink_floor", h, w, lime * 1.25, rng)


def strainer():
    """Perforated basket bottom: rings of 3 mm holes on a 76 mm disc, a solid centre for the post."""
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    c = (S - 1) / 2
    mm = S / 80.0                                          # px per mm (disc 80 mm across the map)
    holes = np.zeros((S, S), np.float32)
    for ring, n in ((12, 10), (18, 16), (24, 22), (30, 28), (35.5, 34)):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (ring % 2)) / n
            hx, hy = c + math.cos(a) * ring * mm, c + math.sin(a) * ring * mm
            d = np.sqrt((xx - hx) ** 2 + (yy - hy) ** 2)
            holes = np.maximum(holes, np.clip((1.5 * mm - d) / 1.2 + 0.5, 0, 1))
    col = np.full((S, S, 3), STEEL, np.float32) * (1 - holes[..., None]) + 0.01 * holes[..., None]
    rgh = 0.3 * (1 - holes) + 0.9 * holes
    save("strainer_col.jpg", lin2srgb(col))
    save("strainer_orm.jpg", orm(1 - 0.8 * holes, rgh, 1 - holes))
    save("strainer_nrm.jpg", enc(normal_from_height(blur(-holes, 1.5), 3.0)))


def brass():
    rng = np.random.default_rng(303)
    S = 1024
    bright = np.array([0.78, 0.56, 0.30], np.float32)
    patina = np.array([0.42, 0.29, 0.14], np.float32)
    dark = np.array([0.26, 0.17, 0.08], np.float32)
    olive = np.array([0.27, 0.25, 0.13], np.float32)
    n1 = noise(S, S, 14, rng, 6)
    n2 = noise(S, S, 64, rng, 3)
    n3 = noise(S, S, 32, rng, 4)
    cover = np.clip((n1 * 0.7 + n2 * 0.3 - 0.05) * 1.6, 0, 1) ** 1.1      # ~80 % aged      # soft living-finish darkening, not camo
    blot = np.clip((n3 - 0.66) * 3, 0, 1) * cover * 0.6                        # darker blotches inside patina
    spk = np.zeros((S, S), np.float32)
    for _ in range(400):                                                  # tiny dark tarnish specks (fingerprint/water)
        spot(spk, rng.random() * S, rng.random() * S, rng.uniform(1.5, 5), rng, rim=0.5, fill=1.0)
    spk = np.clip(spk, 0, 1) * 0.6
    col = bright[None, None] * (1 - cover[..., None]) + patina * cover[..., None]
    col = col * (1 - blot[..., None]) + dark * blot[..., None]
    col = col * (1 - 0.25 * np.clip((n2 - 0.7) * 4, 0, 1)[..., None] * cover[..., None]) + olive * 0.0
    col = col * (1 - spk[..., None] * 0.6)
    rgh = np.clip(0.24 + 0.22 * cover + 0.06 * blot + 0.05 * n2 + 0.12 * spk, 0.16, 0.6)
    hgt = 0.15 * n2 + 0.1 * cover
    save("brass_patina_col.jpg", lin2srgb(col))
    save("brass_patina_orm.jpg", orm(1, rgh, 1))
    save("brass_patina_nrm.jpg", enc(normal_from_height(blur(hgt, 1.5), 1.0)))
    # polished/handled: bright, light warm variation, fine multidirectional scratches
    sc = np.zeros((S, S), np.float32)
    for _ in range(260):
        x, y = rng.random() * S, rng.random() * S
        a = rng.random() * math.pi
        L = rng.uniform(20, 140)
        for t in np.linspace(0, 1, int(L)):
            xi, yi = int(x + math.cos(a) * L * t) % S, int(y + math.sin(a) * L * t) % S
            sc[yi, xi] = max(sc[yi, xi], rng.uniform(0.3, 1.0))
    sc = blur(sc, 0.6)
    tint = 1 + 0.05 * (n1 - 0.5)
    colp = bright[None, None] * tint[..., None] * (1 - 0.18 * np.clip((n3 - 0.75) * 4, 0, 1)[..., None])
    rghp = np.clip(0.14 + 0.06 * n2 + 0.25 * sc, 0.1, 0.45)
    save("brass_polished_col.jpg", lin2srgb(colp))
    save("brass_polished_orm.jpg", orm(1, rghp, 1))
    save("brass_polished_nrm.jpg", enc(normal_from_height(blur(-sc * 0.4 + 0.15 * n2, 0.7), 1.5)))


JOBS = {"wall": sink_wall, "floor": sink_floor, "strainer": strainer, "brass": brass}

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    for k, f in JOBS.items():
        if only is None or k in only:
            f()
