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
for modname in ("props_station", "props_misc", "props_dress", "props_eggs", "props_produce", "props_cook"):
    try:
        mod = importlib.import_module(modname)
    except ModuleNotFoundError as e:
        if e.name != modname:
            raise
        continue
    builders.update(mod.BUILDERS)

# SPEC §18 superseded these (zucchini, cheese, basil plucking, stew); kept as source, not built by default
SUPERSEDED = {"zucchini", "slice", "tomato_dyn", "tomatoes", "eggplant", "cheese", "basil_leaf", "board_mess"}
import props_layout as PL
names = opts["only"] or [n for n in builders if n not in SUPERSEDED]
for n in names:
    t0 = time.time()
    L.reset()
    props_hero._mcache.clear()
    root = builders[n]()
    if root.name in PL.PROPS and not root.name.startswith("dyn_"):
        PL.place(root, root.name)  # the manifest is authoritative for placement
    path = os.path.abspath(os.path.join(opts["out"], f"{n}.glb"))
    L.export_glb(root, path)
    print(f"[props] {n}: {time.time() - t0:.1f}s -> {path}", flush=True)
