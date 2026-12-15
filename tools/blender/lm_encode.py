#!/usr/bin/env python3
"""assets/build/lightmaps/lm_<g>.npy (linear, top-down) -> assets/textures/lightmaps/lm_<g>.webp, "sqrt" encoding
(texel = sqrt(E / 2) in 8 bits, q92: the same as bake_encode.py; engine decodes rgb^2 * 2 * lightMapIntensity).
    python3 -I tools/blender/lm_encode.py --groups cabinets,wall
"""
import os, sys
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
a = dict(zip(sys.argv[1::2], sys.argv[2::2]))
for g in a.get("--groups", "cabinets,wall").split(","):
    lm = np.load(os.path.join(ROOT, "assets/build/lightmaps", f"lm_{g}.npy")).astype(np.float32)
    clip = float((lm > 2.0).any(-1).mean())
    t = np.clip(np.sqrt(np.clip(lm, 0, None) / 2.0), 0, 1)
    out = os.path.join(ROOT, "assets/textures/lightmaps", f"lm_{g}.webp")
    Image.fromarray((t * 255 + 0.5).astype(np.uint8), "RGB").save(out, "WEBP", quality=92, method=6)
    print(g, os.path.getsize(out), "clipped", round(clip, 5))
