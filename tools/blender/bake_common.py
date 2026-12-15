"""Lighting rig + Cycles setup shared by bake_lightmaps.py / bake_render.py (environment track).

The rig is defined once, in glTF space, and is (a) instantiated as Blender lights for Cycles and
(b) exported to assets/textures/lightmaps/lights.json with three.js-ready intensities, so the engine
reproduces the exact same sources in real time.

Unit conversion (Cycles -> three.js, physically-correct lights, lightmap stored as Cycles' diffuse light pass):
  lightmap texel  = E / pi           -> material.lightMapIntensity = pi
  point / spot P [W] -> intensity [cd-like] = P / (4 pi)
  sun S [W/m^2]      -> DirectionalLight.intensity = S
  area P [W], A [m^2] -> RectAreaLight.intensity (radiance) = P / (pi A)
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kitchen_lib as K  # noqa: E402
from kitchen_lib import B  # noqa: E402

LM_DIR = os.path.join(K.ROOT, "assets", "textures", "lightmaps")
WHITE_BALANCE_K = 3600.0  # ground-truth grade; engine should match (lightmaps.json -> grade.whiteBalanceK)
HDRI_DIR = os.path.join(K.ROOT, "assets", "hdri")


def kelvin(t):
    """Approximate blackbody -> linear sRGB, normalised to max channel 1 (Tanner Helland fit, linearised)."""
    t = t / 100.0
    if t <= 66:
        r = 255
        g = 99.4708025861 * math.log(t) - 161.1195681661
        b = 0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307
    else:
        r = 329.698727446 * (t - 60) ** -0.1332047592
        g = 288.1221695283 * (t - 60) ** -0.0755148492
        b = 255
    c = [min(max(v, 0), 255) / 255 for v in (r, g, b)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    m = max(c)
    return [v / m for v in c]


# ------------------------------------------------------------------------------------------ the rig
# realtime=True: the engine draws this light live (with shadows if castShadow) and its DIRECT light is
# removed from the lightmap (its bounce stays baked). Everything else is fully baked.
def rig():
    from kitchen_build import CEIL, DOWNLIGHTS, L, PENDANT_Y, PENDANTS, WALL_Z
    R = []
    for i, (x, z) in enumerate(PENDANTS):
        R.append(dict(name=f"pendant_{i}", type="spot", pos=(x, PENDANT_Y + 0.10, z), target=(x, 0.0, z), power=170.0,
                      kelvin=2800, radius=0.035, spot=math.radians(84), blend=0.35, realtime=True, castShadow=True))
    for i, (x, z) in enumerate(DOWNLIGHTS):
        R.append(dict(name=f"downlight_{i}", type="spot", pos=(x, CEIL - 0.045, z), target=(x, 0.0, z), power=7.0 if z < 0.5 else 18.0,
                      kelvin=3200, radius=0.03, spot=math.radians(80), blend=0.55, realtime=False))
    for k, s in enumerate(L["shelves"]):
        if not s.get("led"):
            continue
        a, b = s["x0"] + 0.02, s["x1"] - 0.02
        R.append(dict(name=f"shelf_led_{k}", type="area", pos=((a + b) / 2, s["top"] - 0.045 - 0.01, WALL_Z + s["depth"] - 0.04),
                      size=(b - a, 0.014), power=4.5 * (b - a), kelvin=2900, realtime=False))
    h = L["hood"]
    for i, lx in enumerate((h["x0"] + 0.12, h["x1"] - 0.12)):
        R.append(dict(name=f"hood_lamp_{i}", type="spot", pos=(lx, h["y0"] - 0.006, WALL_Z + h["depth"] - 0.07),
                      target=(lx, 0.0, WALL_Z + h["depth"] - 0.07), power=7.0, kelvin=2800, radius=0.025, spot=math.radians(120), blend=0.8, realtime=False))
    # cool night fill through the glazing: the rain-dimmed city sky (soft, baked; carried by the probe for the rats)
    W = L["window"]
    R.append(dict(name="window_fill", type="area", pos=((W["x0"] + W["x1"]) / 2, (W["y0"] + W["y1"]) / 2, W["glass_z"] - 0.05),
                  target=((W["x0"] + W["x1"]) / 2, 1.0, 2.0), size=(W["x1"] - W["x0"], W["y1"] - W["y0"]), power=45.0, kelvin=11000,
                  realtime=True, castShadow=False))   # live: gives rats/props a cool window rim; its direct light is subtracted from the lightmaps
    # soft bounce from the lit room behind the camera (out of frame): lifts the walnut fronts ~1 stop (critics)
    R.append(dict(name="room_bounce", type="area", pos=(0.0, 1.7, 2.6), target=(0.0, 0.45, -0.66), size=(3.0, 1.0), power=32.0,
                  kelvin=2700, realtime=False, hidden=True))
    # a dim warm lamp somewhere down the hallway, so the doorway reads as the rest of the apartment
    dw = L["room"].get("doorway")
    if dw:
        R.append(dict(name="hall_glow", type="point", pos=(L["room"]["x0"] - 1.2, 1.9, (dw["z0"] + dw["z1"]) / 2), power=30.0, kelvin=2600,
                      radius=0.1, realtime=False))
    rg = L["range"]   # dim incandescent oven lamp (range unit): baked, lets the cavity read through the door window
    R.append(dict(name="oven_lamp", type="point", pos=(rg["x0"] + 0.004 + 0.05 + 0.03, 0.635, L["back_wall"]["z"] + 0.17 + 0.12), power=4.0,
                  kelvin=2600, radius=0.015, realtime=False))
    bx, bz = L["range"]["burners"][2]   # the chef's pot, front-left burner
    R.append(dict(name="burner_glow", type="point", pos=(bx, 0.968, bz), power=2.0, kelvin=1700, radius=0.03, realtime=True, castShadow=False))
    # fridge interior LED (fridge unit): realtime spot, OFF until a door opens (engine ramps 0->1 over 0.15 s)
    fr = L["fridge"]
    fxm = (fr["x0"] + fr["x1"]) / 2
    R.append(dict(name="light_fridge", type="spot", pos=(fxm, 1.738, -0.21), target=(fxm, 0.75, 0.55), power=18.0, kelvin=5000,
                  radius=0.03, spot=2.3, blend=0.8, realtime=True, castShadow=True, enabled=False,
                  trigger="fridge_door_l|fridge_door_r angle > 3 deg", emissive="EMIT_fridge"))
    return R


SKY = dict(zenith=(0.008, 0.013, 0.032), mid=(0.022, 0.034, 0.065), horizon=(0.085, 0.075, 0.085), glow=(0.26, 0.15, 0.08), ground=(0.008, 0.009, 0.014), strength=3.0)


def build_world(strength=1.0):
    """Blue-hour sky: deep blue zenith, lavender mid-sky, warm city glow hugging the horizon."""
    w = bpy.data.worlds.get("blue_hour") or bpy.data.worlds.new("blue_hour")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    # Generated coords of the world = view direction; z = elevation (-1..1). Map to 0..1.
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1
    mr.inputs["From Max"].default_value = 1
    nt.links.new(sep.outputs[2], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], ramp.inputs[0])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (*SKY["ground"], 1)
    els[1].position, els[1].color = 1.0, (*SKY["zenith"], 1)
    for p, c in ((0.495, SKY["ground"]), (0.50, SKY["glow"]), (0.515, SKY["horizon"]), (0.58, SKY["mid"])):
        e = els.new(p)
        e.color = (*c, 1)
    nt.links.new(ramp.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = SKY["strength"] * strength
    nt.links.new(bg.outputs[0], out.inputs[0])
    return w


def build_lights(rig_list, only=None, scale=1.0):
    coll = K.collection("lights")
    for o in list(coll.objects):
        bpy.data.objects.remove(o)
    for L in rig_list:
        if only is not None and not only(L):
            continue
        if L.get("enabled") is False:
            continue  # e.g. light_fridge: off in the baked/ground-truth state
        t = {"spot": "SPOT", "point": "POINT", "area": "AREA", "sun": "SUN"}[L["type"]]
        ld = bpy.data.lights.new(L["name"], t)
        ld.color = kelvin(L["kelvin"])
        ld.energy = L["power"] * scale
        if t in ("SPOT", "POINT"):
            ld.shadow_soft_size = L.get("radius", 0.02)
        if t == "SPOT":
            ld.spot_size = L["spot"]
            ld.spot_blend = L["blend"]
        if t == "AREA":
            ld.shape = "RECTANGLE"
            ld.size, ld.size_y = L["size"]
        o = bpy.data.objects.new(L["name"], ld)
        o.location = B(*L["pos"])
        if t == "AREA" and (L["name"] == "window_fill" or L.get("hidden")):
            ld.cycles.is_caustics_light = False
            o.visible_camera = False
            o.visible_glossy = False
            o.visible_transmission = False
        if t in ("SPOT", "AREA"):
            tgt = Vector(B(*L.get("target", (L["pos"][0], L["pos"][1] - 1, L["pos"][2]))))
            o.rotation_euler = (tgt - o.location).to_track_quat("-Z", "Y").to_euler()
        coll.objects.link(o)
    return coll


def window_portal():
    from kitchen_build import GLASS_Z, W
    WIN_X0, WIN_X1, WIN_Y0, WIN_Y1 = W["x0"], W["x1"], W["y0"], W["y1"]
    ld = bpy.data.lights.new("window_portal", "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = WIN_X1 - WIN_X0, WIN_Y1 - WIN_Y0
    ld.cycles.is_portal = True
    o = bpy.data.objects.new("window_portal", ld)
    o.location = B((WIN_X0 + WIN_X1) / 2, (WIN_Y0 + WIN_Y1) / 2, GLASS_Z - 0.04)
    o.rotation_euler = (math.radians(-90), 0, 0)  # area light emits along local -Z; aim it into the room (+glTF Z = Blender -Y)
    o.rotation_euler = (Vector((0, -1, 0))).to_track_quat("-Z", "Y").to_euler()
    K.collection("lights").objects.link(o)
    return o


def cycles(samples=128, denoise=True, threads=4):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.02
    s.cycles.use_denoising = denoise
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.max_bounces = 8
    s.cycles.diffuse_bounces = 4
    s.cycles.glossy_bounces = 3
    s.cycles.transmission_bounces = 6
    s.cycles.transparent_max_bounces = 8
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.cycles.sample_clamp_indirect = 8.0
    s.cycles.light_sampling_threshold = 0.01
    s.render.threads_mode = "FIXED"
    s.render.threads = threads
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "None"
    # photographer's white balance: a 3600K white point keeps the 2900K practicals warm but lets whites read white
    # and the night sky read blue (every unit critic called the uncorrected frames "salmon / one orange hue")
    try:
        s.view_settings.use_white_balance = True
        s.view_settings.white_balance_temperature = WHITE_BALANCE_K
        s.view_settings.white_balance_tint = 0.0
    except AttributeError:
        pass


def prepare_objects(bake=False):
    """Emissive meshes are visual only (the rig carries the light); glass is invisible to bake rays."""
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        if o.name == "kitchen_emissive":
            o.visible_shadow = False
            o.visible_diffuse = False
            o.visible_glossy = not bake
            o.visible_transmission = False
            o.hide_render = False
        if o.name == "kitchen_glass":
            o.hide_render = bake
            o.visible_shadow = False


# props that move / change state during the recipe loop: kept out of the bake (props track request)
MOVABLE_PROPS = ("egg_bowl", "bowls", "sugar_jar", "compost", "egg_carton", "colander", "ice_bath", "kettle")  # kettle: director object on the fridge top since ea0a207


def import_neighbours():
    """Pull in other tracks' committed glbs when present (read-only): skyline outside, static props on the counter.
    Expects assets/build/neighbours/<name>.plain.glb (see bake_decode.mjs). dyn_* props (held/animated) are dropped."""
    got = []
    for nm in ("skyline", "props"):
        p = os.path.join(K.ROOT, "assets", "build", "neighbours", f"{nm}.plain.glb")
        if not os.path.exists(p):
            continue
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=p)
        new = [o for o in bpy.data.objects if o not in before]
        c = K.collection(nm)
        drop = set()
        for o in new:
            a = o
            while a is not None:
                if a.name.startswith("dyn_") or any(k in a.name for k in MOVABLE_PROPS):
                    drop.add(o)
                    break
                a = a.parent
        for o in new:
            for uc in list(o.users_collection):
                uc.objects.unlink(o)
            if o in drop:
                bpy.data.objects.remove(o)
            else:
                c.objects.link(o)
        if nm == "skyline":
            clip_skyline(c)
        got.append((nm, len(new) - len(drop)))
    return got


def clip_skyline(c):
    """The skyline glb is drawn in the engine's far pass; in Cycles we must cut anything that would poke into the
    room (runtime-positioned boats sit at the origin) and keep only geometry beyond the window wall."""
    import bmesh
    for o in list(c.objects):
        if o.name.startswith("boat"):
            bpy.data.objects.remove(o)
            continue
        if o.type != "MESH":
            continue
        for m in o.data.materials:
            if m and m.use_nodes and not m.get("_night"):
                m["_night"] = 1
                for n in m.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED":
                        bc = n.inputs["Base Color"]
                        if bc.is_linked:
                            mix = m.node_tree.nodes.new("ShaderNodeMix")
                            mix.data_type = "RGBA"
                            mix.blend_type = "MULTIPLY"
                            mix.inputs["Factor"].default_value = 1.0
                            mix.inputs[7].default_value = (0.12, 0.12, 0.13, 1)
                            m.node_tree.links.new(bc.links[0].from_socket, mix.inputs[6])
                            m.node_tree.links.new(mix.outputs[2], bc)
                        else:
                            bc.default_value = [v * 0.12 for v in bc.default_value[:3]] + [1]
        bm = bmesh.new()
        bm.from_mesh(o.data)
        mw = o.matrix_world
        dead = [f for f in bm.faces if any(-(mw @ v.co).y > -3.0 for v in f.verts)]
        if dead:
            bmesh.ops.delete(bm, geom=dead, context="FACES")
            bm.to_mesh(o.data)
        bm.free()


def neighbour_lights():
    """Lights implied by other tracks' props, resolved by node name (SPEC §21): the props candle gets a flame light."""
    out = []
    o = bpy.data.objects.get("prop_candle")
    if o:
        from mathutils import Vector
        top = max(((o.matrix_world @ Vector(c)).z for ch in [o] + list(o.children_recursive) if ch.type == "MESH" for c in ch.bound_box), default=o.location.z)
        p = o.matrix_world.translation
        out.append(dict(name="candle", type="point", pos=(p.x, top + 0.02, -p.y), power=1.6, kelvin=1850, radius=0.012,
                        realtime=True, castShadow=False, flicker=0.2))
    return out


def three_lights(rig_list):
    out = []
    for L in rig_list:
        c = kelvin(L["kelvin"])
        d = dict(name=L["name"], type=L["type"], position=list(L["pos"]), color=[round(v, 4) for v in c],
                 realtime=L["realtime"], castShadow=L.get("castShadow", False))
        for k in ("enabled", "trigger", "emissive"):
            if k in L:
                d[k] = L[k]
        if L.get("flicker"):
            d["flicker"] = L["flicker"]
        if L["type"] in ("spot", "point"):
            d["intensity"] = round(L["power"] / (4 * math.pi), 4)
            d["radius"] = L.get("radius", 0.02)
        if L["type"] == "spot":
            d["target"] = list(L["target"])
            d["angle"] = round(L["spot"] / 2, 4)          # three: half-angle
            d["penumbra"] = L["blend"]
        if L["type"] == "area":
            w, h = L["size"]
            d["type"] = "rect"   # three.js RectAreaLight (no shadows)
            d["width"], d["height"] = w, h
            d["intensity"] = round(L["power"] / (math.pi * w * h), 4)
            d["target"] = list(L.get("target", (L["pos"][0], L["pos"][1] - 1, L["pos"][2])))
        out.append(d)
    return out


def write_lights_json(rig_list, extra=None):
    os.makedirs(LM_DIR, exist_ok=True)
    ls = three_lights(rig_list)
    data = dict(
        note="Generated by tools/blender/bake_common.py. 'realtime' lights must be drawn live by the engine; their direct "
             "light is NOT in the lightmaps. All other lights are fully baked and exist here only for reference/probes.",
        units="three.js physically-correct (renderer default since r155): spot/point intensity in candela-like units, rect area in nits-like units",
        realtime=[l for l in ls if l["realtime"]],
        baked=[l for l in ls if not l["realtime"]],
        sky=SKY,
    )
    if extra:
        data.update(extra)
    with open(os.path.join(LM_DIR, "lights.json"), "w") as f:
        json.dump(data, f, indent=1)
