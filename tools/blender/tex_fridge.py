"""Fridge textures (environment track, unit: fridge). Writes assets/build/textures/kitchen/fridge_*.jpg (2K, tileable).

    python3 tools/blender/tex_fridge.py

fridge_steel_*  brushed #4 stainless for appliance doors: much finer and lower-contrast grain than the generic
                steel_* (which reads as wood grain at fridge-door scale), a satin roughness with faint long scratches,
                and sparse fingerprint smudges (ambientCG Fingerprints002, CC0) so it never looks factory-new.
                U = brushing direction (world_uv grain axis). Tile = T["steel_tile"] metres.
fridge_liner_*  moulded HIPS liner: fine orange-peel stipple (normal) and gentle roughness variation.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitchen_textures as KT  # noqa: E402
from kitchen_textures import blur, enc, lin2srgb, load, noise, normal_from_height, orm, resize, save  # noqa: E402

T = dict(
    steel_tile=0.6,          # metres per texture tile (gen_fridge uses the same number)
    steel_base=0.56,         # linear albedo of stainless (F0 ~0.56)
    steel_streak=0.003,      # albedo modulation of the grain
    steel_rough=(0.22, 0.04),  # mean, grain amplitude
    smudge=0.06,             # roughness added by fingerprints
)


def steel():
    fp = load("ambientcg/Fingerprints002/Fingerprints002_2K-JPG_Opacity.jpg", "L")
    rng = np.random.default_rng(38)
    h, w = 2048, 2048
    fp = resize(fp, w, h)
    # grain: 1-D noise across V (rows), long along U; octaves from 0.3 mm to 5 mm at a 0.6 m tile
    streak = np.zeros((h, w), np.float32)
    for rows, amp in ((2048, 0.7), (1024, 0.3)):
        col = resize(rng.random((rows, 1)).astype(np.float32), 1, h)
        along = resize(rng.random((rows, 6)).astype(np.float32), w, h)   # slow drift along the stroke
        streak += amp * (col * 0.85 + along * 0.15)
    streak = (streak - streak.mean(dtype=np.float64)) / (streak.std(dtype=np.float64) + 1e-6)
    # sparse long scratches (bright, slightly rougher)
    scratch = np.zeros((h, w), np.float32)
    for _ in range(60):
        r = rng.integers(0, h)
        x0 = rng.integers(0, w)
        ln = rng.integers(w // 10, w // 2)
        xs = np.arange(x0, x0 + ln) % w
        scratch[r, xs] = rng.uniform(0.4, 1.0)
    scratch = blur(scratch, 0.6)
    smudge = np.clip(fp * 0.7, 0, 1) * np.clip(noise(w, h, 4, rng, 3) * 1.8 - 0.85, 0, 1)
    base = np.full((h, w, 3), T["steel_base"], np.float32) * (1 + T["steel_streak"] * streak)[..., None] * np.array([0.995, 1.0, 1.012], np.float32)
    base *= (1 - 0.05 * smudge)[..., None]
    mr, ma = T["steel_rough"]
    rgh = np.clip(mr + ma * streak + T["smudge"] * smudge + 0.04 * scratch, 0.14, 0.45)
    # macro waviness of the sheet (oil-canning) so reflections bend slightly across a door
    wave = noise(w, h, 2, rng, 2) - 0.5
    hgt = streak * 0.12 + scratch * 0.3
    save("fridge_steel_col.jpg", lin2srgb(base))
    save("fridge_steel_nrm.jpg", enc(KT.blend_normals(normal_from_height(blur(hgt, 0.4), 0.35), normal_from_height(blur(wave, 40) * 60, 0.5))))
    save("fridge_steel_orm.jpg", orm(1, rgh, 1))


def liner():
    rng = np.random.default_rng(7)
    h = w = 1024
    peel = noise(w, h, 256, rng, 2) * 0.7 + noise(w, h, 64, rng, 2) * 0.3
    rgh = 0.34 + 0.06 * (noise(w, h, 8, rng, 3) - 0.5)
    save("fridge_liner_nrm.jpg", enc(normal_from_height(blur(peel, 0.8), 0.6)))
    save("fridge_liner_orm.jpg", orm(1, np.clip(rgh + 0.03 * (peel - 0.5), 0.2, 0.5).astype(np.float32), 0))


if __name__ == "__main__":
    steel()
    liner()
