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
        R.append(dict(name=f"pendant_{i}", type="spot", pos=(x, PENDANT_Y + 0.10, z), target=(x, 0.0, z), power=55.0,
                      kelvin=2700, radius=0.035, spot=math.radians(122), blend=0.25, realtime=True, castShadow=True))
    for i, (x, z) in enumerate(DOWNLIGHTS):
        R.append(dict(name=f"downlight_{i}", type="spot", pos=(x, CEIL - 0.045, z), target=(x, 0.0, z), power=26.0 if z < 0 else 40.0,
                      kelvin=3000, radius=0.03, spot=math.radians(80), blend=0.55, realtime=False))
    for k, s in enumerate(L["shelves"]):
        if not s.get("led"):
            continue
        a, b = s["x0"] + 0.02, s["x1"] - 0.02
        R.append(dict(name=f"shelf_led_{k}", type="area", pos=((a + b) / 2, s["top"] - 0.045 - 0.01, WALL_Z + s["depth"] - 0.04),
                      size=(b - a, 0.014), power=10.0 * (b - a), kelvin=2700, realtime=False))
    h = L["hood"]
    for i, lx in enumerate((h["x0"] + 0.12, h["x1"] - 0.12)):
        R.append(dict(name=f"hood_lamp_{i}", type="spot", pos=(lx, h["y0"] - 0.006, WALL_Z + h["depth"] - 0.07),
                      target=(lx, 0.0, WALL_Z + h["depth"] - 0.07), power=7.0, kelvin=2800, radius=0.025, spot=math.radians(120), blend=0.8, realtime=False))
    bx, bz = L["range"]["burners"][2]   # the chef's pot, front-left burner
    R.append(dict(name="burner_glow", type="point", pos=(bx, 0.95, bz), power=3.0, kelvin=1700, radius=0.05, realtime=True, castShadow=False))
    return R


SKY = dict(zenith=(0.012, 0.016, 0.030), mid=(0.040, 0.042, 0.055), horizon=(0.115, 0.085, 0.070), glow=(0.30, 0.17, 0.09), ground=(0.010, 0.010, 0.014), strength=3.0)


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


def import_neighbours():
    """Pull in other tracks' committed glbs when present (read-only): skyline outside, props on the counter."""
    got = []
    for nm in ("skyline", "props"):
        p = os.path.join(K.ROOT, "assets", "build", "neighbours", f"{nm}.glb")
        if os.path.exists(p):
            before = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=p)
            new = [o for o in bpy.data.objects if o not in before]
            c = K.collection(nm)
            for o in new:
                for uc in o.users_collection:
                    uc.objects.unlink(o)
                c.objects.link(o)
            got.append((nm, len(new)))
    return got


def three_lights(rig_list):
    out = []
    for L in rig_list:
        c = kelvin(L["kelvin"])
        d = dict(name=L["name"], type=L["type"], position=list(L["pos"]), color=[round(v, 4) for v in c],
                 realtime=L["realtime"], castShadow=L.get("castShadow", False))
        if L["type"] in ("spot", "point"):
            d["intensity"] = round(L["power"] / (4 * math.pi), 4)
            d["radius"] = L.get("radius", 0.02)
        if L["type"] == "spot":
            d["target"] = list(L["target"])
            d["angle"] = round(L["spot"] / 2, 4)          # three: half-angle
            d["penumbra"] = L["blend"]
        if L["type"] == "area":
            w, h = L["size"]
            d["width"], d["height"] = w, h
            d["intensity"] = round(L["power"] / (math.pi * w * h), 4)
            d["normal"] = [0, -1, 0]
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
