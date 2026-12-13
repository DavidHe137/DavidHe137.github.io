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
    base = np.array([0.030, 0.028, 0.026], np.float32)
    lin = base * (0.85 + 0.3 * wav[..., None]) * (1 - 0.25 * cavity[..., None]) + np.array([0.012, 0.005, 0.002]) * cavity[..., None]
    save("castiron_col.jpg", lin2srgb(lin))


if __name__ == "__main__":
    castiron()
    print("wrote castiron_{col,orm,nrm}.jpg")
