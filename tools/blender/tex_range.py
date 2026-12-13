"""Textures for the range unit (environment track): sand-cast iron for the grates.

    python3 tools/blender/tex_range.py      (after kitchen_textures.py; writes into assets/build/textures/kitchen/)

Sand-cast, seasoned cast iron: a stipple of shallow pits and grains over a low waviness (no streaks), roughness
0.55-0.85 with smoother oil-seasoned patches, near-black base with a faint warm/rust bias in the pits.
gen_range.materials() maps them onto `castiron_grate` (UV size 0.5 m -> ~0.5 mm per texel).
"""
import os
import sys

import numpy as np
from PIL import ImageFile

ImageFile.MAXBLOCK = 1 << 25   # libjpeg 'Suspension not allowed' with optimize=True on high-entropy (stipple) maps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitchen_textures import blur, enc, lin2srgb, noise, normal_from_height, orm, save  # noqa: E402

N = 1024


def castiron():
    rng = np.random.default_rng(31)
    h = np.zeros((N, N), np.float32)
    # sand-cast stipple: many tiny pits of mixed size, wrapped so the map tiles
    for count, rad in ((30000, 0.8), (5000, 1.3), (500, 2.0)):
        pits = np.zeros((N, N), np.float32)
        ys, xs = rng.integers(0, N, count), rng.integers(0, N, count)
        np.add.at(pits, (ys, xs), rng.uniform(0.5, 1.0, count).astype(np.float32))
        h -= blur(pits, rad) * rad * 2.2
    grain = noise(N, N, (64, 256), rng, 3)
    wav = noise(N, N, (4, 16), rng, 3)
    h += 0.25 * grain + 0.15 * wav
    h = (h - h.mean()) / (h.std() + 1e-6)
    nrm = normal_from_height(h, 1.6)
    save("castiron_nrm.jpg", enc(nrm))
    cavity = np.clip(-blur(h, 1.5) * 0.5, 0, 1)
    season = noise(N, N, (3, 12), rng, 3)
    rough = np.clip(0.74 + 0.10 * (grain - 0.5) - 0.18 * np.clip(season - 0.55, 0, 1) * 2.5 + 0.08 * cavity, 0.5, 0.9)
    save("castiron_orm.jpg", orm(np.clip(1 - 0.35 * cavity, 0, 1), rough, 0))
    base = np.array([0.045, 0.043, 0.040], np.float32)
    lin = base * (0.85 + 0.3 * wav[..., None]) * (1 - 0.25 * cavity[..., None]) + np.array([0.012, 0.005, 0.002]) * cavity[..., None]
    save("castiron_col.jpg", lin2srgb(lin))


def steel_fine():
    """Fine #4 brushed stainless for close-up appliance panels: thousands of hairline streaks along U (1-3 texel wide,
    long), low contrast, in the normal + roughness only (albedo stays uniform: critics read albedo streaks as wood),
    plus broad soft smudges that lift roughness."""
    rng = np.random.default_rng(37)
    rows = rng.normal(0, 1, (N, 1)).astype(np.float32)
    streak = np.repeat(rows, N, axis=1)
    # break streaks into long dashes so they don't run edge to edge
    dash = noise(N, N, (2, 6), rng, 2)
    fine = rng.normal(0, 1, (N, N)).astype(np.float32)
    fine = blur(fine, 0.7)
    # stretch the fine noise along U by averaging shifted copies
    acc = np.zeros_like(fine)
    for k in range(-24, 25, 3):
        acc += np.roll(fine, k, axis=1)
    h = 0.6 * streak * (0.6 + 0.8 * dash) + acc / 17.0
    h = (h - h.mean()) / (h.std() + 1e-6)
    # height varies only across V -> gradients across the grain: normal_from_height gives hairline ridges
    save("steel_fine_nrm.jpg", enc(normal_from_height(h * 0.35, 1.0)))
    smudge = noise(N, N, (3, 10), rng, 3)
    rough = np.clip(0.27 + 0.035 * np.tanh(h * 0.8) + 0.09 * np.clip(smudge - 0.55, 0, 1) * 2.5, 0.18, 0.45)
    save("steel_fine_orm.jpg", orm(1.0, rough, 1.0))


if __name__ == "__main__":
    castiron()
    steel_fine()
    print("wrote castiron_{col,orm,nrm}.jpg")
