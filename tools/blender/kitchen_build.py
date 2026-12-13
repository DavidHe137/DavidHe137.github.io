"""Build the kitchen architecture (environment track, SPEC §3/§5/§6).

    blender -b -P tools/blender/kitchen_build.py -- [--out assets/build/kitchen.blend] [--glb assets/build/kitchen.glb]

Builds every static architectural mesh in world placement (glTF space: metres, +Y up, camera looks -Z),
assigns PBR materials (textures from tools/blender/kitchen_textures.py), joins parts into lightmap
groups with a packed UV1 atlas each, adds the socket empties, saves a .blend for bake_*.py and
exports the glb.
"""
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitchen_lib as K  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default):
    return argv[argv.index(name) + 1] if name in argv else default


OUT_BLEND = os.path.join(K.ROOT, arg("--out", "assets/build/kitchen.blend"))
OUT_GLB = os.path.join(K.ROOT, arg("--glb", "assets/build/kitchen.glb"))

# ===================================================================================== layout (content/scene/kitchen.json)
import json  # noqa: E402

L = json.load(open(os.path.join(K.ROOT, "content", "scene", "kitchen.json")))
WALL_Z = L["back_wall"]["z"]
WALL_BACK = WALL_Z - L["back_wall"]["thickness"]
CEIL = L["room"]["ceiling"]
C = L["counter"]
W = L["window"]
COUNTER_Y = C["y"]
PENDANTS = L["pendants"]["at"]
PENDANT_Y = L["pendants"]["rim_y"]
DOWNLIGHTS = L["downlights"]["at"]
GLASS_Z = W["glass_z"]


# ===================================================================================== materials
def materials():
    d = K.define
    d("oak_floor", col="floor_col.jpg", orm="floor_orm.jpg", nrm="floor_nrm.jpg")
    d("walnut", col="walnut_col.jpg", orm="walnut_orm.jpg", nrm="walnut_nrm.jpg", ao=False)
    d("butcher_block", col="butcher_col.jpg", orm="butcher_orm.jpg", nrm="butcher_nrm.jpg")
    d("butcher_end", col="butcher_end_col.jpg", orm="butcher_end_orm.jpg", nrm="butcher_end_nrm.jpg", ao=False)
    d("brick_paint", col="brick_col.jpg", orm="brick_orm.jpg", nrm="brick_nrm.jpg", vcol=True)
    d("plaster", col="plaster_col.jpg", orm="plaster_orm.jpg", nrm="plaster_nrm.jpg", ao=False)
    d("paint_trim", base=(0.78, 0.75, 0.69, 1), orm="grunge_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.15, ao=False)
    d("tile_cream", col="tile_col.jpg", orm="tile_orm.jpg", nrm="tile_nrm.jpg")
    d("steel_brushed", col="steel_col.jpg", orm="steel_orm.jpg", nrm="steel_nrm.jpg", nrm_strength=0.3, ao=False, aniso=0.6)
    d("steel_black", base=(0.018, 0.018, 0.017, 1), orm="black_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.25, ao=False)
    d("brass", base=(0.80, 0.56, 0.27, 1), orm="brass_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.2, ao=False)
    d("cast_iron", base=(0.025, 0.024, 0.023, 1), orm="iron_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.6, ao=False)
    d("enamel_black", base=(0.012, 0.012, 0.012, 1), rough=0.18, coat=1.0, coat_rough=0.04)
    d("enamel_white", base=(0.85, 0.84, 0.80, 1), rough=0.25)
    d("porcelain", base=(0.82, 0.80, 0.75, 1), rough=0.28)
    d("rubber", base=(0.02, 0.02, 0.02, 1), rough=0.7)
    d("aluminium", base=(0.75, 0.75, 0.75, 1), rough=0.35, metal=1.0)
    d("beam_wood", col="beam_col.jpg", orm="beam_orm.jpg", nrm="beam_nrm.jpg", ao=False)
    d("GLASS_window", base=(1, 1, 1, 1), rough=0.02, transmission=1.0, ior=1.52)
    d("oven_glass", base=(0.015, 0.014, 0.013, 1), rough=0.06, coat=1.0, coat_rough=0.02)
    d("ceiling_planks", col="ceiling_col.jpg", orm="ceiling_orm.jpg", nrm="floor_nrm.jpg")
    d("EMIT_bulb", base=(1, 0.92, 0.82, 1), emit=(1.0, 0.80, 0.58, 1), emit_strength=30.0)
    d("EMIT_led", base=(1, 1, 1, 1), emit=(1.0, 0.84, 0.66, 1), emit_strength=8.0)
    d("EMIT_downlight", base=(1, 1, 1, 1), emit=(1.0, 0.82, 0.62, 1), emit_strength=25.0)
    d("cord", base=(0.03, 0.028, 0.026, 1), rough=0.8, sheen=0.5)
    d("rug_runner", col="rug_col.jpg", orm="rug_orm.jpg", nrm="rug_nrm.jpg", sheen=1.0)
    d("radiator_paint", base=(0.55, 0.53, 0.50, 1), orm="grunge_orm.jpg", nrm="grunge_nrm.jpg", nrm_strength=0.5, ao=False, metal=0.0)
    d("toe_kick", base=(0.03, 0.025, 0.022, 1), rough=0.6)


def scene():
    """Instantiate every generator named in content/scene/kitchen.json."""
    import gen_cabinetry as GC
    import gen_fixtures as GF
    import gen_fridge as GFR
    import gen_range as GRG
    import gen_sink as GS
    import gen_room as GR
    import gen_steel_window as GW
    r = L["room"]
    GR.shell(r, WALL_Z, WALL_BACK)
    GR.baseboards(r, L["fridge"]["front_z"] + 0.02)  # noqa
    GR.beams(r)
    GR.back_wall(r, L["back_wall"], W)
    GW.window(W, WALL_Z)
    GC.butcher_block_top(C, sink=L["sink"])
    GR.backsplash(L["backsplash"], COUNTER_Y, WALL_Z)
    GS.undermount_sink(L["sink"], COUNTER_Y, C["thickness"])
    GS.gooseneck_faucet(L["faucet"], COUNTER_Y)
    GS.soap_dispenser(L.get("soap_dispenser"), COUNTER_Y)
    if "compost_bin" in L:
        GS.compost_bin(L["compost_bin"])
    GC.cabinet_run(L["cabinet_run"], C)
    GRG.pro_range(L["range"], COUNTER_Y, WALL_Z)
    GRG.slim_hood(L["hood"], WALL_Z, CEIL)
    for i, s in enumerate(L["shelves"]):
        GC.open_shelf(s, WALL_Z, i)
    GC.picture_ledge(L["picture_ledge"], WALL_Z)
    for i, p in enumerate(L["outlets"]):
        GF.wall_plate(i, p, WALL_Z)
    GFR.french_door_fridge(L["fridge"], WALL_Z, C["x1"])
    for i, (x, z) in enumerate(PENDANTS):
        GF.enamel_pendant(i, x, z, PENDANT_Y, L["pendants"]["radius"], CEIL)
    for i, (x, z) in enumerate(DOWNLIGHTS):
        GF.recessed_downlight(i, x, z, CEIL)
    GF.runner_rug(L["rug"])
    GF.column_radiator(L["radiator"])
    if "coat_rail" in L:
        GF.coat_rail(L["coat_rail"])
    sockets()


def sockets():
    S = L["sockets"]
    lz = L["picture_ledge"]
    for i, p in enumerate(S["posters"]):
        lean = math.radians(p["lean_deg"])
        if p["lean_deg"]:   # propped on the ledge: bottom in the groove, top resting back toward the wall
            zb = WALL_Z + 0.008 + 0.022 + p["dz"]
            z = zb - (p["h"] / 2) * math.sin(lean) + 0.012
        else:               # hung flat on the brick
            z = WALL_Z + 0.002
        K.socket(f"socket_poster_{i}", (p["x"], p["y"], z), tilt=lean, w=p["w"], h=p["h"])
    lb = S["letterboard"]
    K.socket("socket_letterboard", (lb["x"], lb["y"], lb["z"]), tilt=math.radians(lb["lean_deg"]), w=lb["w"], h=lb["h"])
    zf = L["fridge"]["front_z"]
    for i, (x, y) in enumerate(S["fridge_overflow"]):
        K.socket(f"socket_fridge_overflow_{i}", (x, y, zf + 0.001), w=0.20, h=0.26)
    K.socket("socket_window_sill", tuple(S["window_sill"]), note="lookout / herb zone on the sill (sill is 0.27 m deep, walkable)")
    K.socket("socket_dish_rack", tuple(S["dish_rack"]), note="drying-rack spot right of the sink (props own the rack)")
    K.socket("socket_napper_towel", tuple(S["napper_towel"]), note="folded dish-towel bed for the napper (props own the towel)")
    K.socket("socket_sink_rim", tuple(S["sink_rim"]), note="walkable counter strip in front of the sink bowl (6 cm)")
    K.socket("socket_record_player", tuple(S["record_player_zone"]), note="keep clear: dance track's record player sits here")
    K.socket("socket_rope_anchor", tuple(S["rope_anchor"]), note="front edge of the 1.72 shelf: the rope team ties off / lowers the sugar jar here")
    K.socket("socket_board_center", tuple(S["board_center"]), note="suggested cutting board centre (props own the board)")


# ===================================================================================== assemble
def join_groups():
    """Join parts per lightmap group. A group named "node:<name>" becomes its own glTF node <name> (not merged into the
    static atlases): used for moving parts (§18 fridge_door, faucet_lever). Its origin is placed at the part's
    "pivot" custom property (glTF-space xyz) when given; the node still gets its own UV1/lightmap if "lightmap" is set."""
    groups = {}
    for o in K.PARTS:
        groups.setdefault(o["lm_group"], []).append(o)
    out = {}
    for g, objs in groups.items():
        if g == "tmp":
            continue
        ctx = dict(object=objs[0], active_object=objs[0], selected_objects=objs, selected_editable_objects=objs)
        pivot = next((tuple(o["pivot"]) for o in objs if "pivot" in o), None)
        if len(objs) > 1:
            with bpy.context.temp_override(**ctx):
                bpy.ops.object.join()
        o = objs[0]
        name = g.split(":", 1)[1] if g.startswith("node:") else f"kitchen_{g}"
        o.name = name
        o.data.name = name
        if pivot:
            from mathutils import Matrix
            pv = K.B(*pivot)
            o.data.transform(Matrix.Translation(-pv))
            o.location = pv
        out[g] = o
    return out


def _geom_key(me):
    import hashlib

    import numpy as np
    h = hashlib.md5()
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    h.update(np.round(co, 5).tobytes())
    lv = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    h.update(lv.tobytes())
    return h.hexdigest()[:16]


UV1_CACHE = os.path.join(K.ROOT, "assets", "build", "uv1_cache")


def lightmap_uv(o, margin=0.004):
    """UV1 lightmap atlas. Blender's smart_project/pack_islands is NOT deterministic run to run, so the result is cached
    by a geometry hash: a rebuild with unchanged static geometry reuses the exact UV1 and stays valid against the
    committed lightmaps (only node:* parts, e.g. the fridge interior, can then change without a re-bake)."""
    import numpy as np
    me = o.data
    if "UV1" not in me.uv_layers:
        me.uv_layers.new(name="UV1")
    key = _geom_key(me)
    cache = os.path.join(UV1_CACHE, f"{o.name}_{key}.npy")
    if os.path.exists(cache):
        me.uv_layers["UV1"].data.foreach_set("uv", np.load(cache).ravel())
        print(f"UV1 {o.name}: reused cache {key}")
    else:
        me.uv_layers.active = me.uv_layers["UV1"]
        bpy.context.view_layer.objects.active = o
        for x in bpy.context.view_layer.objects:
            x.select_set(x == o)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(rotate=True, margin=margin, shape_method="CONCAVE")
        bpy.ops.object.mode_set(mode="OBJECT")
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers["UV1"].data.foreach_get("uv", uv)
        os.makedirs(UV1_CACHE, exist_ok=True)
        np.save(cache, uv)
        print(f"UV1 {o.name}: new atlas {key}")
    me.uv_layers.active = me.uv_layers["UVMap"]
    me.uv_layers["UVMap"].active_render = True


def main():
    K.reset()
    materials()
    # unit generators may define their own materials (sub-session contract): call every gen_*.materials()
    import importlib
    for mod in ("gen_room", "gen_steel_window", "gen_cabinetry", "gen_fixtures", "gen_range", "gen_sink", "gen_fridge"):
        m = importlib.import_module(mod)
        if hasattr(m, "materials"):
            m.materials()
    scene()
    import kitchen_placeholders
    kitchen_placeholders.apply(L)
    groups = join_groups()
    import gen_room as GR
    GR.apply_wall_grime(groups["wall"], CEIL, L["hood"])
    root = bpy.data.objects.new("kitchen", None)
    K.collection("build").objects.link(root)
    for g, o in groups.items():
        o.parent = root
        if g not in ("glass", "emissive") and not g.startswith("node:"):
            lightmap_uv(o)
    for e in K.collection("sockets").objects:
        e.parent = root
    # magnet prints ride on the fridge doors; fridge interior/handle sockets too
    xm = (L["fridge"]["x0"] + L["fridge"]["x1"]) / 2
    for e in K.collection("sockets").objects:
        if "parent_node" in e:   # units ask for parenting; we record it instead (three loader bug, see agent notes)
            e["rides_on"] = e["parent_node"]
            continue
        if e.name.startswith(("socket_fridge_overflow_", "socket_fridge_handle_low_")):
            # NOT parented: three's GLTFLoader dropped the transform of a mesh node with child empties (door landed at
            # the origin). The runtime attaches by extras.rides_on instead (contract).
            e["rides_on"] = "fridge_door_l" if e.location.x < xm else "fridge_door_r"
    snap_sockets(("socket_sink_basin",))
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    export_glb(OUT_GLB)
    for g, o in groups.items():
        print(f"group {g:10} tris {sum(len(p.vertices) - 2 for p in o.data.polygons):8d} mats {[m.name for m in o.data.materials]}")


def snap_sockets(names, max_drop=0.1):
    """Drop resting sockets onto the geometry that is actually below them (graceful if a unit's surface changed)."""
    from mathutils import Vector
    dg = bpy.context.evaluated_depsgraph_get()
    hidden = [o for o in bpy.data.objects if o.name in ("kitchen_glass", "kitchen_emissive")]
    for o in hidden:
        o.hide_viewport = True
    dg.update()
    for n in names:
        e = bpy.data.objects.get(n)
        if not e:
            continue
        p = e.matrix_world.translation.copy()
        hit, loc, *_ = bpy.context.scene.ray_cast(dg, p + Vector((0, 0, 0.02)), Vector((0, 0, -1)), distance=max_drop)
        if hit:
            mw = e.matrix_world.copy()
            mw.translation.z = loc.z
            e.matrix_world = mw
            print(f"snapped {n} by {loc.z - p.z:+.4f} m")
    for o in hidden:
        o.hide_viewport = False


def export_glb(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=False, export_extras=True,
                              export_texcoords=True, export_normals=True, export_tangents=False, export_lights=False,
                              export_cameras=False, export_apply=True, export_image_format="WEBP", export_image_quality=88,
                              export_materials="EXPORT", export_yup=True)


if __name__ == "__main__":
    main()
