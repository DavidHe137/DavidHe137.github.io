"""Write tone-mapped PNG previews of the baked lightmaps / probe (debug aid).
    blender -b -P tools/blender/bake_inspect.py -- <exr/hdr> <out.png> [exposure]"""
import sys

import bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
img = bpy.data.images.load(a[0])
w, h = img.size
px = np.empty(w * h * 4, np.float32)
img.pixels.foreach_get(px)
px = px.reshape(h, w, 4)
e = float(a[2]) if len(a) > 2 else 1.0
c = px[..., :3] * e
c = c / (1 + c)
c = np.clip(c, 0, 1) ** (1 / 2.2)
out = bpy.data.images.new("o", w, h)
o = np.ones((h, w, 4), np.float32)
o[..., :3] = c
out.pixels.foreach_set(o.ravel())
out.filepath_raw = a[1]
out.file_format = "PNG"
out.save()
