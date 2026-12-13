"""Encode baked lightmaps for the web: lm_<g>.exr -> lm_<g>.webp storing sqrt(texel / 2) in 8 bits (engine "sqrt"
encoding: decode rgb^2 * 2 * lightMapIntensity). Updates lightmaps.json to point at the WebP and keeps the EXR as
`file_exr` (reference / high tier).

    blender -b -P tools/blender/bake_encode.py          (needs python3 + Pillow on PATH for the WebP step)
"""
import json
import os
import subprocess
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LM = os.path.join(ROOT, "assets", "textures", "lightmaps")
TMP = os.path.join(ROOT, "assets", "build")
QUALITY = 92
EXR_DIR = os.path.join(TMP, "lightmaps")   # linear EXR references (gitignored)

man_p = os.path.join(LM, "lightmaps.json")
man = json.load(open(man_p))
clipped = {}
for node, m in man["lightmaps"].items():
    exr = m.get("file_exr", m["file"])
    if not exr.endswith(".exr"):
        continue
    src = os.path.join(LM, exr) if os.path.exists(os.path.join(LM, exr)) else os.path.join(EXR_DIR, exr)
    img = bpy.data.images.load(src)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[..., :3]
    clipped[node] = float((px > 2.0).mean())
    enc = np.sqrt(np.clip(px, 0, 2.0) / 2.0)
    raw = os.path.join(TMP, f"__{node}.npy")
    np.save(raw, enc.astype(np.float32))  # NO flip: verified against the EXR path in kitchen_preview (lmexr=1)
    webp = exr[:-4] + ".webp"
    subprocess.check_call(["python3", "-c", (
        "import numpy as np,sys; from PIL import Image; a=np.load(sys.argv[1]); "
        "Image.fromarray((np.clip(a,0,1)*255+0.5).astype(np.uint8),'RGB').save(sys.argv[2],quality=int(sys.argv[3]),method=6)"),
        raw, os.path.join(LM, webp), str(QUALITY)])
    os.remove(raw)
    m["file_exr"] = exr
    m["file"] = webp
    if os.path.dirname(src) == LM:   # keep the 12 MB EXRs out of git: they live in the gitignored build dir
        os.makedirs(EXR_DIR, exist_ok=True)
        os.replace(src, os.path.join(EXR_DIR, exr))
    m["encoding"] = "sqrt"
    bpy.data.images.remove(img)
man["encoding"] = "8-bit WebP, sqrt: texel = rgb^2 * 2 (then * lightMapIntensity = pi). file_exr = linear half-float reference, kept in assets/build/lightmaps/ (not committed; re-bake to regenerate)"
json.dump(man, open(man_p, "w"), indent=1)
print("encoded", {k: v["file"] for k, v in man["lightmaps"].items()}, "fraction clipped >2:", clipped)
