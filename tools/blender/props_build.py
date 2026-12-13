"""Props track build entry point.
  blender -b -P tools/blender/props_build.py -- [--only pot,spoon] [--fast] [--out assets/build/props]
Writes one GLB per prop into --out; then run `node tools/blender/props_pack.mjs` to merge
into assets/models/props.glb (root node "props", WebP textures, meshopt)."""
import sys
sys.dont_write_bytecode = True
import os
import time
import importlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opts = {"only": None, "fast": False, "out": os.path.join(HERE, "..", "..", "assets", "build", "props")}
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--only":
        opts["only"] = argv[i + 1].split(",")
        i += 1
    elif a == "--fast":
        opts["fast"] = True
    elif a == "--out":
        opts["out"] = argv[i + 1]
        i += 1
    i += 1

import props_lib as L
if opts["fast"]:
    L.TEX_SCALE = 0.25
import props_hero
builders = dict(props_hero.BUILDERS)
for modname in ("props_station", "props_misc", "props_dress"):
    try:
        mod = importlib.import_module(modname)
    except ModuleNotFoundError as e:
        if e.name != modname:
            raise
        continue
    builders.update(mod.BUILDERS)

names = opts["only"] or list(builders)
for n in names:
    t0 = time.time()
    L.reset()
    props_hero._mcache.clear()
    root = builders[n]()
    path = os.path.abspath(os.path.join(opts["out"], f"{n}.glb"))
    L.export_glb(root, path)
    print(f"[props] {n}: {time.time() - t0:.1f}s -> {path}", flush=True)
