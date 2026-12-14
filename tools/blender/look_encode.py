#!/usr/bin/env python3
"""Encode the baked look (assets/build/look/look_<g>.npy, scene-linear radiance) for the web. Assets track.
    python3 -I tools/blender/look_encode.py [--size 1024] [--q 80] [--scale auto|<float>]
texel = sRGB_encode(radiance / scale), one global scale for all groups (written to look_web.json and, by
tools/kitchen_diet.mjs, to the glb as root extras.lean.radiance_scale). auto = the 99.7th percentile of max(rgb),
so only lamp hot-spots clip. Spec maps (spec_<g>.png, R=1 G=roughness B=metal) are re-encoded as WebP.
Output: assets/build/look/web/look_<g>.webp, spec_<g>.webp, look_web.json.
"""
import json, os, sys
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
D = os.path.join(ROOT, "assets/build/look"); OUT = os.path.join(D, "web"); os.makedirs(OUT, exist_ok=True)
a = dict(zip(sys.argv[1::2], sys.argv[2::2]))
SIZE = int(a.get("--size", 0)); Q = int(a.get("--q", 80)); SCALE = a.get("--scale", "auto")
groups = sorted(f[5:-4] for f in os.listdir(D) if f.startswith("look_") and f.endswith(".npy"))
looks = {g: np.load(os.path.join(D, f"look_{g}.npy")).astype(np.float32) for g in groups}
allmax = np.concatenate([l.max(-1).ravel() for l in looks.values()])
scale = float(np.percentile(allmax[allmax > 0], 99.7)) if SCALE == "auto" else float(SCALE)
srgb = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 0), 1 / 2.4) - 0.055)
rep = {"radiance_scale": round(scale, 4), "encoding": "sRGB(radiance / radiance_scale)", "groups": {}}
for g, l in looks.items():
    im = Image.fromarray((np.clip(srgb(np.clip(l / scale, 0, 1)), 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")
    if SIZE and im.width != SIZE: im = im.resize((SIZE, SIZE), Image.LANCZOS)
    p = os.path.join(OUT, f"look_{g}.webp"); im.save(p, "WEBP", quality=Q, method=6)
    sp = os.path.join(D, f"spec_{g}.png"); q = os.path.join(OUT, f"spec_{g}.webp")
    if os.path.exists(sp): Image.open(sp).convert("RGB").save(q, "WEBP", quality=85, method=6)
    rep["groups"][g] = {"size": im.width, "bytes": os.path.getsize(p), "spec_bytes": os.path.getsize(q) if os.path.exists(q) else 0,
                        "clipped": round(float((l.max(-1) > scale).mean()), 5)}
json.dump(rep, open(os.path.join(OUT, "look_web.json"), "w"), indent=1)
print(json.dumps(rep))
