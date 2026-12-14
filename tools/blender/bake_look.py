"""Bake the LOOK of the kitchen statics (SPEC §25b "bake the look, not the parameters"). Assets track.

    blender -b assets/build/kitchen.blend -P tools/blender/bake_look.py -- [--size 2048] [--samples 64] [--groups room,wall,counter,cabinets]
            [--repack 0.001] [--metal-albedo 0.3] [--quick]
--repack re-packs UV1 tighter and exports assets/build/kitchen_look.glb (the glb kitchen_diet.mjs must use: same UV1).

Per lightmap group (mesh `kitchen_<group>`, UV1 atlas from kitchen_build):
  look  = Cycles DIFFUSE (direct + indirect + colour) with the FULL rig (realtime pendants included: the lean path does
          not relight baked surfaces), neighbours (skyline/props) for occlusion and bounce, and the materials' NORMAL
          MAPS ON (normal detail is frozen into the texels). Metals are baked as dielectrics (Cycles' diffuse pass is ~0
          on metal); the engine adds env specular from the spec map below.
          = scene-linear exit radiance in the same units the current lightmap path renders (lm x albedo), i.e. it
          drops straight into an unlit material under the engine's exposure + grade.
  spec  = (size/4) ROUGHNESS bake (G) + metallic mask (B), R = 1: drives the optional env reflection on BAKED.
Outputs (not committed; tools/kitchen_diet.mjs encodes them): assets/build/look/look_<g>.exr (linear half), spec_<g>.png,
look_<g>.npy (float16 HxWx3, top-down), look.json (samples, size, mean radiance per group).
"""
import json
import os
import sys
import time

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sys.argv = sys.argv[: sys.argv.index("--")] if "--" in sys.argv else sys.argv  # bake_lightmaps parses its own flags
import bake_common as C  # noqa: E402
import bake_lightmaps as BL  # noqa: E402  (bake(), coverage_mask(), new_img(), dilate(), denoise())


def arg(k, d):
    return type(d)(argv[argv.index(k) + 1]) if k in argv else d


QUICK = "--quick" in argv
SIZE = arg("--size", 512 if QUICK else 2048)
SAMPLES = arg("--samples", 16 if QUICK else 96)
GROUPS = arg("--groups", "room,wall,counter,cabinets").split(",")
REPACK = arg("--repack", 0.001)      # UV1 island margin for a fresh pack (0 = keep kitchen_build's UV1). kitchen_build's
                                     # 0.004 margin x thousands of smart-project islands left cabinets at 12% coverage.
METAL_ALBEDO = arg("--metal-albedo", 0.3)  # metals bake as dielectric with base x this (reads like the dark env-lit steel)
GLB_OUT = os.path.join(HERE, "..", "..", "assets", "build", "kitchen_look.glb")
OUT = os.path.join(HERE, "..", "..", "assets", "build", "look")


def metal_to_emission():
    """Temporarily drive each Principled's Emission with its metallic value (default value only) for an EMIT bake."""
    saved = []
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                met = n.inputs["Metallic"].default_value if not n.inputs["Metallic"].is_linked else 1.0
                ec, es = n.inputs["Emission Color"], n.inputs["Emission Strength"]
                links = [(l.from_socket, l.to_socket) for l in ec.links] + [(l.from_socket, l.to_socket) for l in es.links]
                saved.append((m, n, tuple(ec.default_value), es.default_value, links, met))
                for l in list(ec.links) + list(es.links):
                    m.node_tree.links.remove(l)
                ec.default_value = (met, met, met, 1.0)
                es.default_value = 1.0
    return saved


def restore_emission(saved):
    for m, n, col, st, links, _ in saved:
        n.inputs["Emission Color"].default_value = col
        n.inputs["Emission Strength"].default_value = st
        for a, b in links:
            m.node_tree.links.new(a, b)


def repack_uv1():
    """Re-pack UV1 of the lightmap groups tighter and export the matching glb (kitchen_diet reads it)."""
    for g in GROUPS:
        o = bpy.data.objects.get(f"kitchen_{g}")
        if not o or "UV1" not in o.data.uv_layers:
            continue
        me = o.data
        me.uv_layers.active = me.uv_layers["UV1"]
        bpy.context.view_layer.objects.active = o
        for x in bpy.context.view_layer.objects:
            x.select_set(x == o)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(rotate=True, margin=REPACK, shape_method="CONCAVE")
        bpy.ops.object.mode_set(mode="OBJECT")
        me.uv_layers.active = me.uv_layers["UVMap"]
        print(f"repacked UV1 {o.name} margin {REPACK}", flush=True)
    import kitchen_build as KB
    KB.export_glb(GLB_OUT)
    print("exported", GLB_OUT, flush=True)


import re
METAL_NAME = re.compile(r"steel|stainless|chrome|brass|bronze|copper|iron|alumin|metal|tin\b|zinc|nickel", re.I)


def darken_metal():
    """Metals -> dielectric with base colour x METAL_ALBEDO (Cycles' diffuse pass is ~0 on metal)."""
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type != "BSDF_PRINCIPLED":
                continue
            inp = n.inputs["Metallic"]
            # a LINKED Metallic is usually an ORM texture on a dielectric (41 of 82 kitchen materials): only names say metal
            met = (1.0 if METAL_NAME.search(m.name) else 0.0) if inp.is_linked else inp.default_value
            for l in list(inp.links):
                nt.links.remove(l)
            inp.default_value = 0.0
            if met < 0.05:
                continue
            k = 1.0 - met * (1.0 - METAL_ALBEDO)
            bc = n.inputs["Base Color"]
            if bc.is_linked:
                mul = nt.nodes.new("ShaderNodeMix")
                mul.data_type = "RGBA"
                mul.blend_type = "MULTIPLY"
                mul.inputs[0].default_value = 1.0
                nt.links.new(bc.links[0].from_socket, mul.inputs[6])
                mul.inputs[7].default_value = (k, k, k, 1.0)
                nt.links.new(mul.outputs[2], bc)
            else:
                c = bc.default_value
                bc.default_value = (c[0] * k, c[1] * k, c[2] * k, c[3])


def main():
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    if REPACK > 0:
        repack_uv1()
    C.cycles(samples=SAMPLES, denoise=False)
    s = bpy.context.scene
    s.cycles.use_adaptive_sampling = False
    s.render.use_persistent_data = True
    neigh = C.import_neighbours()
    C.prepare_objects(bake=True)
    C.build_world()
    R = C.rig() + C.neighbour_lights()
    C.build_lights(R)  # ALL lights on (realtime ones too)
    C.window_portal()
    # metal mask first (needs the original Metallic values), then neutralise metals for the diffuse look
    report = {"size": SIZE, "samples": SAMPLES, "groups": {}, "neighbours": [n for n, _ in neigh]}
    spec_size = max(64, SIZE // 4)
    metal = {}
    saved = metal_to_emission()
    for g in GROUPS:
        o = bpy.data.objects.get(f"kitchen_{g}")
        if not o:
            continue
        s.cycles.samples = 1
        img = BL.new_img(f"metal_{g}", spec_size)
        metal[g] = BL.bake(o, img, "EMIT", set())[..., 0]
    restore_emission(saved)
    darken_metal()
    for g in GROUPS:
        o = bpy.data.objects.get(f"kitchen_{g}")
        if not o:
            print("missing", g)
            continue
        tg = time.time()
        mask = BL.coverage_mask(o, SIZE)
        img = BL.new_img(f"look_{g}", SIZE)
        s.cycles.samples = SAMPLES
        look = BL.bake(o, img, "DIFFUSE", {"DIRECT", "INDIRECT", "COLOR"})[..., :3]
        s.cycles.samples = 8
        alb = BL.bake(o, img, "DIFFUSE", {"COLOR"})[..., :3]
        nrm = BL.bake(o, img, "NORMAL", set())[..., :3]
        look = BL.denoise(look, alb, nrm, mask)
        look = BL.dilate(np.where(mask[..., None], look, 0), mask, 24)[::-1]  # top-down for glTF UV
        np.save(os.path.join(OUT, f"look_{g}.npy"), look.astype(np.float16))
        BL.save_exr(f"__look_{g}.exr", look.astype(np.float32))  # writes into C.LM_DIR; move it
        os.replace(os.path.join(C.LM_DIR, f"__look_{g}.exr"), os.path.join(OUT, f"look_{g}.exr"))
        # spec: roughness (G) + metallic (B)
        smask = BL.coverage_mask(o, spec_size)
        simg = BL.new_img(f"spec_{g}", spec_size)
        s.cycles.samples = 1
        rough = BL.bake(o, simg, "ROUGHNESS", set())[..., 0]
        spec = np.stack([np.ones_like(rough), rough, metal.get(g, np.zeros_like(rough))], -1)
        spec = BL.dilate(np.where(smask[..., None], spec, 0), smask, 8)[::-1]
        out = bpy.data.images.new(f"spec8_{g}", spec_size, spec_size, alpha=False)
        out.colorspace_settings.name = "Non-Color"
        out.pixels.foreach_set(np.concatenate([spec[::-1], np.ones(spec.shape[:2] + (1,), np.float32)], -1).ravel())
        out.filepath_raw = os.path.join(OUT, f"spec_{g}.png")
        out.file_format = "PNG"
        out.save()
        m = mask[::-1]
        report["groups"][g] = {"mean": [round(float(v), 4) for v in look[m].mean(0)], "p99": round(float(np.percentile(look[m].max(-1), 99)), 3),
                               "max": round(float(look[m].max()), 3), "coverage": round(float(m.mean()), 3), "seconds": round(time.time() - tg)}
        print(f"look {g}: {report['groups'][g]}", flush=True)
    report["seconds"] = round(time.time() - t0)
    json.dump(report, open(os.path.join(OUT, "look.json"), "w"), indent=1)
    print("done", report["seconds"], "s")


main()
