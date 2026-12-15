"""Re-bake selected lightmaps AGAINST THE SHIPPED kitchen.glb (assets track). Used when a neighbour moved (e.g. the
kettle left the back-left burner, ea0a207) and the full kitchen rebuild is not wanted: kitchen_build's UV1 comes from a
gitignored cache, so a fresh build would not match the shipped lightmaps; importing the shipped glb keeps UV1 exact.

    node tools/blender/bake_decode.mjs assets/build/neighbours/props.glb assets/build/neighbours/skyline.glb   (copies of assets/models/*)
    blender -b -P tools/blender/rebake_lightmaps.py -- [--groups cabinets,wall] [--samples 128] [--size 2048]

Same recipe as bake_lightmaps.py: lightmap = max(A - B, 0), A = DIFFUSE direct+indirect with the full rig, B = DIFFUSE
direct with the realtime lights only; OIDN (albedo + normal), dilate 24, top-down. Neighbours: skyline + props minus
bake_common.MOVABLE_PROPS (now incl. the kettle). Writes assets/textures/lightmaps/lm_<g>.webp ("sqrt" encoding:
texel = sqrt(E / 2), 8-bit, q92, as bake_encode.py) and assets/build/lightmaps/lm_<g>.npy (linear float16).
Materials come from the glTF importer (Principled from the shipped PBR), close enough for bounce light.
"""
import os
import sys
import time

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = sys.argv[: sys.argv.index("--")] if "--" in sys.argv else sys.argv
arg = lambda k, d: type(d)(argv[argv.index(k) + 1]) if k in argv else d
GROUPS = arg("--groups", "cabinets,wall").split(",")
SAMPLES = arg("--samples", 128)
SIZE = arg("--size", 2048)
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

bpy.ops.wm.read_factory_settings(use_empty=True)
import bake_common as C  # noqa: E402
import bake_lightmaps as BL  # noqa: E402

t0 = time.time()
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "assets/models/kitchen.glb"), merge_vertices=False)
for g in GROUPS + ["room", "counter"]:
    o = bpy.data.objects.get(f"kitchen_{g}")
    if o and "UVMap.001" in o.data.uv_layers:
        o.data.uv_layers["UVMap.001"].name = "UV1"
        o.data.uv_layers["UVMap"].active_render = True
C.cycles(samples=SAMPLES, denoise=False)
s = bpy.context.scene
s.cycles.use_adaptive_sampling = False
s.render.use_persistent_data = True
neigh = C.import_neighbours()
print("neighbours", neigh, flush=True)
C.prepare_objects(bake=True)
C.build_world()
R = C.rig() + C.neighbour_lights()
BL.RT = {L["name"] for L in R if L["realtime"]}
C.build_lights(R)
C.window_portal()
BL.strip_normal_maps()
BL.neutralize_metal()
os.makedirs(os.path.join(ROOT, "assets/build/lightmaps"), exist_ok=True)
for g in GROUPS:
    o = bpy.data.objects.get(f"kitchen_{g}")
    tg = time.time()
    img = BL.new_img(f"lm_{g}", SIZE)
    mask = BL.coverage_mask(o, SIZE)
    s.cycles.samples = SAMPLES
    BL.set_lights(False)
    A = BL.bake(o, img, "DIFFUSE", {"DIRECT", "INDIRECT"})[..., :3]
    BL.set_lights(True)
    s.cycles.samples = max(16, SAMPLES // 4)
    Bd = BL.bake(o, img, "DIFFUSE", {"DIRECT"})[..., :3]
    BL.set_lights(False)
    s.cycles.samples = 16
    alb = BL.bake(o, img, "DIFFUSE", {"COLOR"})[..., :3]
    nrm = BL.bake(o, img, "NORMAL", set())[..., :3]
    lm = np.maximum(A - Bd, 0)
    lm = BL.denoise(lm, alb, nrm, mask)
    lm = BL.dilate(np.where(mask[..., None], lm, 0), mask, 24)[::-1]
    np.save(os.path.join(ROOT, "assets/build/lightmaps", f"lm_{g}.npy"), lm.astype(np.float16))
    print(f"rebaked {g} {SIZE}px {SAMPLES}spp in {time.time() - tg:.0f}s mean {lm[mask[::-1]].mean(0)}", flush=True)
print(f"done {time.time() - t0:.0f}s; now: python3 -I tools/blender/lm_encode.py --groups {','.join(GROUPS)}", flush=True)
