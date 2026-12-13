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
for modname in ("props_station", "props_misc", "props_dress", "props_eggs", "props_produce", "props_cook", "props_stands", "props_house"):
    try:
        mod = importlib.import_module(modname)
    except ModuleNotFoundError as e:
        if e.name != modname:
            raise
        continue
    builders.update(mod.BUILDERS)

# SPEC §18 superseded these (zucchini, cheese, basil plucking, stew); kept as source, not built by default
SUPERSEDED = {"bread", "onions", "zucchini", "slice", "tomato_dyn", "tomatoes", "eggplant", "cheese", "basil_leaf", "board_mess"}
import props_layout as PL
MASS = {"prop_board": 2.2, "stand_chef": 0.12, "stand_reader": 0.06, "dyn_recipe_card": 0.002, "prop_kettle": 1.4, "prop_mug": 0.38,
        "prop_candle": 0.25, "prop_oil": 0.75, "prop_wine": 1.3, "prop_crock": 1.1, "prop_pepper": 0.3, "prop_salt": 0.25, "prop_garlic": 0.09,
        "prop_onion_bowl": 0.9, "prop_bread": 0.15, "prop_cookbooks": 2.4, "prop_jars": 2.6, "prop_basil": 0.9, "prop_colander": 0.45,
        "prop_ice_bath": 1.1, "prop_egg_bowl": 0.6, "prop_letterboard": 1.1}
NO_COL = {"stand_porters_group", "prop_shelf_dressing", "prop_fridge_dressing", "prop_rainwear", "prop_tool_rests", "prop_towel"}


def auto_collider(root):
    """Every prop gets a collision proxy (NEXT_PHASE): if the builder made none, add a col_box from the
    mesh bounds in the root's local frame, plus extras.mass (table above, else ~300 kg/m^3 of bounds)."""
    import bpy
    from mathutils import Vector
    if root.name in NO_COL:
        return
    stack, has = [root], False
    while stack:
        o = stack.pop()
        if o.name.startswith("col_"):
            has = True
        stack.extend(o.children)
    if has:
        return
    inv = root.matrix_world.inverted()
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    stack = [root]
    bpy.context.view_layer.update()
    while stack:
        o = stack.pop()
        stack.extend(o.children)
        if o.type == "MESH" and not o.name.startswith(("socket_", "HELPER")):
            for v in o.data.vertices:
                p = inv @ (o.matrix_world @ v.co)
                lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    if lo.x > hi.x:
        return
    size = hi - lo
    c = (lo + hi) / 2
    e = L.empty("col_box", c, root, size=0.01)
    e["shape"] = "box"
    e["dims"] = [float(size.x), float(size.z), float(size.y)]  # glTF x, y(up), z
    root["mass"] = float(MASS.get(root.name, max(0.005, size.x * size.y * size.z * 300.0)))


# Multi-rat grip sockets (SPEC §20b): rats work tools cooperatively. glTF z ranges of the handle per tool
# (z along the tool's long axis); 4 sockets spread over the range, placed on the handle's centre line.
GRIPS = {"dyn_knife": (-0.044, -0.004), "dyn_spoon": (-0.03, 0.065), "dyn_ladle": None, "dyn_spider": None,
         "dyn_chopsticks": None, "dyn_chopsticks_long": None}


FLANK = {"dyn_egg", "dyn_tomato", "dyn_scallion_bunch", "dyn_noodle_bundle", "dyn_tomato_wedge", "dyn_egg_shell_a", "dyn_egg_shell_b"}


def add_flank_grips(root):
    """Two-rat food carry/crack points (SPEC §20b): socket_grip_0/1 on the flanks at the equator (±X);
    long items (aspect > 2) get them at ±30% along the long axis instead."""
    import bpy
    from mathutils import Vector
    inv = root.matrix_world.inverted()
    pts = []
    whole = [o for o in root.children if o.name.startswith("state_whole")]
    stack = whole[:1] or [root]  # measure the default state only
    bpy.context.view_layer.update()
    while stack:
        o = stack.pop()
        stack.extend(o.children)
        if o.type == "MESH":
            pts += [inv @ (o.matrix_world @ v.co) for v in o.data.vertices]
    if not pts:
        return
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c = (lo + hi) / 2
    sx, sy = hi.x - lo.x, hi.y - lo.y
    if max(sx, sy) > 2 * min(sx, sy):
        ax = 0 if sx >= sy else 1
        L_ = (hi - lo)[ax]
        for i, sgn in enumerate((-1, 1)):
            q = c.copy(); q[ax] += sgn * 0.3 * L_; q.z = hi.z
            e = L.empty(f"socket_grip_{i}", q, root, size=0.006); e["order"] = i
    else:
        for i, sgn in enumerate((-1, 1)):
            q = Vector((c.x + sgn * sx / 2, c.y, c.z))
            e = L.empty(f"socket_grip_{i}", q, root, size=0.006); e["order"] = i


def add_grips(root):
    import bpy
    from mathutils import Vector
    if root.name in FLANK:
        add_flank_grips(root)
        return
    if root.name not in GRIPS:
        return
    inv = root.matrix_world.inverted()
    pts = []
    stack = [root]
    bpy.context.view_layer.update()
    while stack:
        o = stack.pop()
        stack.extend(o.children)
        if o.type == "MESH":
            pts += [inv @ (o.matrix_world @ v.co) for v in o.data.vertices]
    if not pts:
        return
    # Blender local: glTF z = -Blender y
    gz = [-p.y for p in pts]
    rng = GRIPS[root.name] or (min(gz) + 0.01, min(gz) + 0.55 * (max(gz) - min(gz)))
    for i in range(4):
        z = rng[0] + (rng[1] - rng[0]) * i / 3
        sl = [p for p in pts if abs(-p.y - z) < 0.004] or pts
        c = sum(sl, Vector()) / len(sl)
        e = L.empty(f"socket_grip_{i}", (c.x, -z, c.z), root, size=0.008)
        e["order"] = i
    if root.name == "dyn_knife":  # bracing spot on the spine for the rocking partner
        L.empty("socket_brace_spine", (0, -0.03, 0.008), root, size=0.008)


names = opts["only"] or [n for n in builders if n not in SUPERSEDED]
for n in names:
    t0 = time.time()
    L.reset()
    props_hero._mcache.clear()
    root = builders[n]()
    if root.name in PL.PROPS and not root.name.startswith("dyn_"):
        PL.place(root, root.name)  # the manifest is authoritative for placement
    auto_collider(root)
    add_grips(root)
    path = os.path.abspath(os.path.join(opts["out"], f"{n}.glb"))
    L.export_glb(root, path)
    print(f"[props] {n}: {time.time() - t0:.1f}s -> {path}", flush=True)
