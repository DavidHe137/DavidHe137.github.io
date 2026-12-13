"""Props track build entry point.
  blender -b -P tools/blender/props_build.py -- [--only pot,spoon] [--fast] [--out assets/build/props]
Writes one GLB per prop into --out; then run `node tools/blender/props_pack.mjs` to merge
into assets/models/props.glb (root node "props", WebP textures, meshopt)."""
import sys
sys.dont_write_bytecode = True
import os
import time
import importlib
import math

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
for modname in ("props_station", "props_misc", "props_dress", "props_eggs", "props_produce", "props_cook", "props_stands", "props_house", "props_service"):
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
        "prop_ice_bath": 1.1, "prop_egg_bowl": 0.6, "prop_letterboard": 1.1, "prop_towel": 0.06}
NO_COL = {"stand_porters_group", "prop_shelf_dressing", "prop_fridge_dressing", "prop_rainwear", "prop_tool_rests"}


COL_MARGIN = 0.002
DEFAULT_STATE = ("state_whole", "state_empty", "state_raw", "state_closed", "state_default")


def visual_aabb(root, frame):
    """AABB (in `frame`'s local space) of the default-visible meshes under root: skips non-default state_*
    groups, col_/socket_/fx_/HELPER nodes and HELPER_ materials."""
    from mathutils import Vector
    inv = frame.matrix_world.inverted()
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    stack = [root]
    while stack:
        o = stack.pop()
        nm = o.name.split(".")[0]
        if nm.startswith("state_") and not nm.startswith(DEFAULT_STATE):
            continue
        if nm.startswith(("col_", "socket_", "fx_", "HELPER")):
            continue
        stack.extend(o.children)
        if o.type == "MESH" and not (o.data.materials and all(m and m.name.startswith("HELPER") for m in o.data.materials)):
            for v in o.data.vertices:
                p = inv @ (o.matrix_world @ v.co)
                lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    return lo, hi


def auto_collider(root):
    """Collision proxies generated from the visuals (SPEC §23a, dance/orchestrator r3): every static prop_/stand_
    gets exactly one col_box = default-state visible AABB + 2 mm, in the root's local frame (builder-made proxies
    are replaced); dyn_ props keep their builder proxy (capsule/hull for physics) or get a box if they have none.
    extras.mass from the MASS table, else ~300 kg/m^3 of bounds. tools/blender/props_check.mjs validates."""
    import bpy
    bpy.context.view_layer.update()  # matrix_world must reflect the manifest placement before we invert it
    if root.name in NO_COL:
        return
    targets = [root]
    if root.name == "stand_porters_group":
        targets = [c for c in root.children if c.name.startswith("stand_")]
    for tgt in targets:
        cols = []
        stack = [tgt]
        while stack:
            o = stack.pop()
            if o.name.startswith("col_"):
                cols.append(o)
            stack.extend(o.children)
        if tgt.name.startswith("dyn_") and any(c.get("shape", "box") != "box" for c in cols):
            continue  # dyn physics proxies of other shapes (capsule/cylinder/hull/sphere) stay as authored
        for c in cols:
            bpy.data.objects.remove(c)
        lo, hi = visual_aabb(tgt, tgt)
        if lo.x > hi.x:
            continue
        size = hi - lo
        c = (lo + hi) / 2
        e = L.empty("col_box", c, tgt, size=0.01)
        e["shape"] = "box"
        m = COL_MARGIN
        e["dims"] = [float(size.x + 2 * m), float(size.z + m), float(size.y + 2 * m)]  # glTF x, y(up), z; no margin below (rests on the counter)
        e.location.z += m / 2
        if "mass" not in tgt.keys():
            tgt["mass"] = float(MASS.get(tgt.name, max(0.005, size.x * size.y * size.z * 300.0)))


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


RIM = {"prop_egg_bowl"}  # two-rat carry points on the rim at ±X (prop_serving_plate places its own)


def mesh_points(root, only=None):
    import bpy
    inv = root.matrix_world.inverted()
    pts, stack = [], (only or [root])[:]
    bpy.context.view_layer.update()
    while stack:
        o = stack.pop()
        stack.extend(o.children)
        if o.type == "MESH" and not o.name.startswith(("col_", "HELPER")):
            pts += [inv @ (o.matrix_world @ v.co) for v in o.data.vertices]
    return pts


def add_rim_grips(root):
    from mathutils import Vector
    pts = mesh_points(root, [o for o in root.children if not o.name.startswith("state_")] or None)
    if not pts:
        return
    zt = max(p.z for p in pts)
    cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
    for i, sgn in enumerate((-1, 1)):
        rim = [p for p in pts if p.z > zt - 0.006]
        x = max(sgn * p.x for p in rim) * sgn
        e = L.empty(f"socket_grip_{i}", Vector((x, cy, zt)), root, size=0.006)
        e["order"] = i


def add_egg_ends(root):
    """Egg end caps (animation): socket_grip_2 = pointed end, socket_grip_3 = blunt end, on the long axis of
    state_whole; also named aliases socket_end_pointed / socket_end_blunt."""
    from mathutils import Vector
    whole = [o for o in root.children if o.name.startswith("state_whole")]
    pts = mesh_points(root, whole[:1] or None)
    if not pts:
        return
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    ax = max(range(3), key=lambda i: hi[i] - lo[i])
    c = (lo + hi) / 2
    def spread(end):  # cross-section radius 4 mm from that end
        sl = [p for p in pts if abs(p[ax] - end) < 0.004]
        o = [i for i in range(3) if i != ax]
        return max((math.hypot(p[o[0]] - c[o[0]], p[o[1]] - c[o[1]]) for p in sl), default=0)
    ends = sorted((lo[ax], hi[ax]), key=spread)  # smaller cross-section first = pointed
    for i, (nm, e_) in enumerate((("pointed", ends[0]), ("blunt", ends[1]))):
        q = c.copy(); q[ax] = e_
        e = L.empty(f"socket_grip_{2 + i}", q, root, size=0.006); e["order"] = 2 + i; e["end"] = nm
        L.empty(f"socket_end_{nm}", q, root, size=0.006)


def unique_stand_tops(root):
    """socket_stand_top -> socket_stand_top_<stand id> so names stay unique after merging (animation request)."""
    stack = [root]
    while stack:
        o = stack.pop()
        stack.extend(o.children)
        if o.name.split(".")[0] == "socket_stand_top" and o.parent and o.parent.name.startswith("stand_"):
            o.name = "socket_stand_top_" + o.parent.name[len("stand_"):]


def add_grips(root):
    import bpy
    from mathutils import Vector
    unique_stand_tops(root)
    if root.name in RIM:
        add_rim_grips(root)
        return
    if root.name in FLANK:
        add_flank_grips(root)
        if root.name == "dyn_egg":
            add_egg_ends(root)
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


# SPEC §23a budget (<= 400k tris): collapse-decimate dense meshes of these props (ratio), meshes > 400 tris only
DECIMATE = {"dyn_scrambled_egg": 0.45, "dyn_noodles_cooked": 0.5, "dyn_tomato": 0.7, "prop_shelf_dressing": 0.5, "prop_basil": 0.7,
            "prop_rainwear": 0.55, "dyn_scallion_bunch": 0.7, "prop_crock": 0.65, "prop_scallion_dishes": 0.6, "prop_egg_carton": 0.7,
            "prop_fruit_bowl": 0.75, "prop_egg_bowl": 0.75, "prop_jars": 0.6, "prop_wine": 0.6, "prop_kettle": 0.75, "prop_bowls": 0.6,
            "prop_dish_rack": 0.6, "prop_ice_bath": 0.7, "prop_cookbooks": 0.7, "prop_oil": 0.6, "prop_salt": 0.6, "prop_pepper": 0.6,
            "prop_garlic": 0.6, "prop_mug": 0.7, "prop_candle": 0.7, "prop_compost": 0.7, "prop_fridge_dressing": 0.7, "dyn_egg_shell_a": 0.7,
            "dyn_egg_shell_b": 0.7, "dyn_noodle_bundle": 0.6, "prop_colander": 0.7, "prop_sugar_jar": 0.7}


def decimate(root):
    import bpy
    r = DECIMATE.get(root.name)
    if not r:
        return
    stack = [root]
    while stack:
        o = stack.pop()
        stack.extend(o.children)
        if o.type == "MESH" and len(o.data.polygons) > 400 and not o.data.shape_keys:
            if o.data.users > 1:
                o.data = o.data.copy()  # instanced copies: decimate this one on its own data
            m = o.modifiers.new("dec", "DECIMATE")
            m.ratio = r
            m.use_collapse_triangulate = True
            L.apply_mods(o)


names = opts["only"] or [n for n in builders if n not in SUPERSEDED]
for n in names:
    t0 = time.time()
    L.reset()
    props_hero._mcache.clear()
    root = builders[n]()
    if root.name in PL.PROPS and not root.name.startswith("dyn_"):
        PL.place(root, root.name)  # the manifest is authoritative for placement
        sc = PL.params(root.name).get("scale") if root.name in PL.PROPS else None
        if sc:
            root.scale = (sc, sc, sc)
    decimate(root)
    auto_collider(root)
    add_grips(root)
    path = os.path.abspath(os.path.join(opts["out"], f"{n}.glb"))
    L.export_glb(root, path)
    print(f"[props] {n}: {time.time() - t0:.1f}s -> {path}", flush=True)
