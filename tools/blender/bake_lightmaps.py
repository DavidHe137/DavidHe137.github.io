"""Bake the kitchen's static lighting into UV1 lightmaps + an interior probe (environment track).

    blender -b assets/build/kitchen.blend -P tools/blender/bake_lightmaps.py -- [--quick] [--groups counter,room] [--probe-only]

For every lightmap group (mesh `kitchen_<group>` with a UV1 atlas):
  A = Cycles DIFFUSE light (direct + indirect, no colour) with the full rig, sky and neighbours
  B = DIFFUSE direct only, with only the realtime lights enabled
  lightmap = max(A - B, 0), denoised (OIDN with albedo + normal guides), dilated, saved as half-float EXR
so the engine adds the realtime lights' direct light (with shadows) on top and nothing is counted twice.
Outputs:
  assets/textures/lightmaps/lm_<group>.exr, lightmaps.json, lights.json
  assets/hdri/kitchen_probe.hdr  (equirect from the counter centre, for PMREM specular + SH diffuse)
"""
import json
import math
import os
import sys
import time

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bake_common as C  # noqa: E402
import kitchen_lib as K  # noqa: E402
from kitchen_lib import B  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
QUICK = "--quick" in argv
SIZES = {"room": 2048, "wall": 2048, "counter": 2048, "cabinets": 2048}
MID = "--mid" in argv
SAMPLES = 48 if QUICK else 128 if MID else 160
if QUICK or MID:
    SIZES = {k: v // (4 if QUICK else 2) for k, v in SIZES.items()}
GROUPS = argv[argv.index("--groups") + 1].split(",") if "--groups" in argv else list(SIZES)
PROBE_KNEE = 2.0
from kitchen_build import L as _L  # noqa: E402
PROBE_POS = tuple(_L["probe"]["position"])  # content/scene/kitchen.json -> probe.position


def strip_normal_maps():
    """Bake against geometric normals: texture-scale normal detail must not be frozen into a 2K lightmap."""
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED" and n.inputs["Normal"].is_linked:
                m.node_tree.links.remove(n.inputs["Normal"].links[0])


def neutralize_metal():
    """Cycles' DIFFUSE light pass is ~0 on metallic surfaces, which left the stainless range/hood with black
    lightmap texels (and specular occlusion then killed their reflections). Bake irradiance as if dielectric."""
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                inp = n.inputs["Metallic"]
                for l in list(inp.links):
                    m.node_tree.links.remove(l)
                inp.default_value = 0.0


def bake_target(img):
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        nt = m.node_tree
        n = nt.nodes.get("__bake__") or nt.nodes.new("ShaderNodeTexImage")
        n.name = "__bake__"
        n.image = img
        n.interpolation = "Linear"
        for x in nt.nodes:
            x.select = False
        n.select = True
        nt.nodes.active = n


def select_only(o):
    for x in bpy.context.view_layer.objects:
        x.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def bake(o, img, kind, passes):
    bake_target(img)
    select_only(o)
    s = bpy.context.scene
    s.render.bake.margin = 0  # we dilate ourselves after denoising
    s.render.bake.use_clear = True
    s.render.bake.target = "IMAGE_TEXTURES"
    s.render.bake.normal_space = "OBJECT"
    bpy.ops.object.bake(type=kind, pass_filter=passes, uv_layer="UV1", margin=0, use_clear=True)
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)


def coverage_mask(o, size):
    """Texels covered by UV1 islands: bake a constant emission."""
    img = new_img("__mask__", size)
    s = bpy.context.scene
    old = s.cycles.samples
    s.cycles.samples = 1
    a = bake(o, img, "UV", set())
    s.cycles.samples = old
    bpy.data.images.remove(img)
    return a[..., 3] > 0.5


def new_img(name, size):
    i = bpy.data.images.get(name)
    if i:
        bpy.data.images.remove(i)
    i = bpy.data.images.new(name, size, size, alpha=True, float_buffer=True)
    i.colorspace_settings.name = "Non-Color"
    return i


def dilate(rgb, mask, iters=16):
    """Push island colours outward into empty texels so bilinear/mip lookups never see black."""
    rgb = rgb.copy()
    m = mask.copy()
    for _ in range(iters):
        acc = np.zeros_like(rgb)
        cnt = np.zeros(m.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            mm = np.roll(np.roll(m, dy, 0), dx, 1)
            acc += np.roll(np.roll(rgb, dy, 0), dx, 1) * mm[..., None]
            cnt += mm
        grow = (~m) & (cnt > 0)
        rgb[grow] = acc[grow] / cnt[grow][:, None]
        m = m | grow
    return rgb


def denoise(rgb, albedo, normal, mask):
    """OIDN through the compositor (lightmap mode: no auxiliary prefilter), island-aware via dilation."""
    h, w = rgb.shape[:2]
    pre = dilate(rgb, mask, 6)
    imgs = []
    for nm, arr in (("__dn_rgb", pre), ("__dn_alb", dilate(albedo, mask, 6)), ("__dn_nrm", dilate(normal, mask, 6))):
        i = new_img(nm, w)
        px = np.ones((h, w, 4), np.float32)
        px[..., :3] = arr
        i.pixels.foreach_set(px.ravel())
        imgs.append(i)
    s = bpy.context.scene
    tree = bpy.data.node_groups.new("__denoise__", "CompositorNodeTree")
    s.compositing_node_group = tree
    nodes = tree.nodes
    ins = []
    for i in imgs:
        n = nodes.new("CompositorNodeImage")
        n.image = i
        ins.append(n)
    dn = nodes.new("CompositorNodeDenoise")
    for k, v in (("prefilter", "ACCURATE"), ("quality", "HIGH")):
        try:
            setattr(dn, k, v)
        except Exception:
            pass
    try:
        dn.inputs["HDR"].default_value = True
    except Exception:
        pass
    tree.links.new(ins[0].outputs[0], dn.inputs["Image"])
    tree.links.new(ins[1].outputs[0], dn.inputs["Albedo"])
    tree.links.new(ins[2].outputs[0], dn.inputs["Normal"])
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    go = nodes.new("NodeGroupOutput")
    tree.links.new(dn.outputs[0], go.inputs[0])
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.render.resolution_percentage = 100
    old = s.cycles.samples
    s.cycles.samples = 1                     # the scene render is discarded; only the compositor output matters
    if s.camera is None:
        cam = bpy.data.objects.new("__cam__", bpy.data.cameras.new("__cam__"))
        s.collection.objects.link(cam)
        s.camera = cam
    out = os.path.join(bpy.app.tempdir, "dn.exr")
    s.render.filepath = out
    s.render.image_settings.file_format = "OPEN_EXR"
    s.render.image_settings.color_depth = "32"
    s.render.use_compositing = True
    s.render.use_sequencer = False
    # render only the compositor: disable the render layer by using no camera-visible pass
    bpy.ops.render.render(write_still=True, use_viewport=False)
    s.cycles.samples = old
    r = bpy.data.images.load(out)
    a = np.empty(w * h * 4, np.float32)
    r.pixels.foreach_get(a)
    bpy.data.images.remove(r)
    for i in imgs:
        bpy.data.images.remove(i)
    s.compositing_node_group = None
    bpy.data.node_groups.remove(tree)
    return a.reshape(h, w, 4)[..., :3]


def save_exr(name, rgb):
    h, w = rgb.shape[:2]
    i = new_img("__out__", w)
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = rgb
    i.pixels.foreach_set(px.ravel())
    i.filepath_raw = os.path.join(C.LM_DIR, name)
    i.file_format = "OPEN_EXR"
    s = bpy.context.scene
    st = s.render.image_settings
    st.file_format = "OPEN_EXR"
    st.color_depth = "16"
    st.color_mode = "RGB"
    st.exr_codec = "PIZ"
    i.save_render(os.path.join(C.LM_DIR, name), scene=s)
    bpy.data.images.remove(i)


def set_lights(realtime_only):
    for o in K.collection("lights").objects:
        rt = o.name in RT
        o.hide_render = (not rt) if realtime_only else False
        if o.name == "window_portal":
            o.hide_render = realtime_only
    w = bpy.context.scene.world
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0 if realtime_only else C.SKY["strength"]
    for nm in ("skyline",):
        c = bpy.data.collections.get(nm)
        if c:
            c.hide_render = realtime_only


def bake_probe(size=1024):
    """Equirect HDR from the counter centre (Cycles panoramic camera), lights + emissive fixtures visible."""
    s = bpy.context.scene
    cd = bpy.data.cameras.new("probe")
    cd.type = "PANO"
    cd.panorama_type = "EQUIRECTANGULAR"
    o = bpy.data.objects.new("probe", cd)
    o.location = B(*PROBE_POS)
    # three.js equirect convention: image centre = +X, +Z to the right (u = atan2(z, x) / 2pi + 0.5).
    # Blender's equirect centre is the camera's view axis with camera +X to the right -> look along +X, up +Y.
    from mathutils import Vector
    o.rotation_euler = Vector((1, 0, 0)).to_track_quat("-Z", "Y").to_euler()
    s.collection.objects.link(o)
    s.camera = o
    s.render.resolution_x, s.render.resolution_y = size, size // 2
    s.render.resolution_percentage = 100
    s.cycles.samples = 64 if QUICK else 128 if MID else 512
    s.cycles.use_denoising = True
    s.render.use_compositing = False
    s.view_settings.view_transform = "Standard"
    s.view_settings.exposure = 0
    os.makedirs(C.HDRI_DIR, exist_ok=True)
    out = os.path.join(C.HDRI_DIR, "kitchen_probe.hdr")
    s.render.image_settings.file_format = "HDR"
    s.render.filepath = out
    # props are hidden: at probe distance they'd fill the reflection; the probe is the room-scale IBL
    pc = bpy.data.collections.get("props")
    if pc:
        pc.hide_render = True
    prev = []
    for ob in bpy.data.objects:
        if ob.name == "kitchen_emissive":
            prev.append((ob, ob.visible_camera))
            ob.visible_camera = True
    bpy.ops.render.render(write_still=True)
    # Soft-clamp the hot spots (bulbs, LED tape): the engine draws the realtime pendants' own highlights, and
    # unclamped bulbs dominate the probe's mean so every rough metal reads copper. Hue is preserved.
    img = bpy.data.images.load(out)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    lum = px[..., :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    knee = PROBE_KNEE
    scale = np.where(lum > knee, (knee + np.log1p(lum - knee)) / np.maximum(lum, 1e-6), 1.0)
    px[..., :3] *= scale[..., None]
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = out
    img.file_format = "HDR"
    img.save()
    print("probe ->", out, "mean", px[..., :3].reshape(-1, 3).mean(0, dtype=np.float64))
    return os.path.basename(out)


def main():
    t0 = time.time()
    os.makedirs(C.LM_DIR, exist_ok=True)
    C.cycles(samples=SAMPLES, denoise=False)
    s = bpy.context.scene
    s.cycles.use_adaptive_sampling = False
    s.render.use_persistent_data = True
    neigh = C.import_neighbours()
    C.prepare_objects(bake=True)
    C.build_world()
    R = C.rig() + C.neighbour_lights()
    global RT
    RT = {L["name"] for L in R if L["realtime"]}
    C.build_lights(R)
    C.window_portal()
    strip_normal_maps()
    neutralize_metal()
    manifest_path = os.path.join(C.LM_DIR, "lightmaps.json")
    manifest = json.load(open(manifest_path)) if os.path.exists(manifest_path) else {"lightmaps": {}}
    if "--probe-only" not in argv:
        for g in GROUPS:
            o = bpy.data.objects.get(f"kitchen_{g}")
            if not o:
                continue
            size = SIZES[g]
            img = new_img(f"lm_{g}", size)
            tg = time.time()
            mask = coverage_mask(o, size)
            s.cycles.samples = SAMPLES
            set_lights(False)
            A = bake(o, img, "DIFFUSE", {"DIRECT", "INDIRECT"})[..., :3]
            set_lights(True)
            s.cycles.samples = max(16, SAMPLES // 4)
            Bd = bake(o, img, "DIFFUSE", {"DIRECT"})[..., :3]
            set_lights(False)
            s.cycles.samples = 16
            alb = bake(o, img, "DIFFUSE", {"COLOR"})[..., :3]
            nrm = bake(o, img, "NORMAL", set())[..., :3]
            lm = np.maximum(A - Bd, 0)
            np.save(os.path.join(bpy.app.tempdir, f"raw_{g}.npy"), lm)
            lm = denoise(lm, alb, nrm, mask)
            lm = dilate(np.where(mask[..., None], lm, 0), mask, 24)
            # Blender images are bottom-up; EXR/three expect top-down with flipY=false on UV1 (glTF convention)
            lm = lm[::-1]
            save_exr(f"lm_{g}.exr", lm.astype(np.float32))
            manifest["lightmaps"][f"kitchen_{g}"] = dict(file=f"lm_{g}.exr", size=size, samples=SAMPLES, uv="TEXCOORD_1")
            print(f"baked {g} {size}px in {time.time() - tg:.0f}s  mean {lm[mask[::-1]].mean(0)}")
    set_lights(False)
    probe = bake_probe(512 if QUICK or MID else 1024)
    manifest.update(
        lightMapIntensity=math.pi,
        encoding="linear half-float EXR (PIZ), values = Cycles diffuse light pass (irradiance / pi)",
        realtime_lights_excluded=sorted(RT),
        probe=dict(file=probe, position=list(PROBE_POS), intensity=1.0),
        exposure=dict(agx_exposure_stops=1.0, toneMappingExposure=2.0),
        neighbours=[n for n, _ in neigh],
        windowReflection=dict({"file": "kitchen_window_reflection.hdr", "capture": [-0.6, 1.4, 1.0], "box_min": [-2.6, 0.0, -0.87],
                               "box_max": [3.05, 3.0, 4.0], "intensity": 1.0, "surfaces": 2, "f0": 0.04}, **_L.get("window_reflection", {})),
        specularOcclusion=dict(reference=0.5, note="scale IBL specular by clamp(lum(lightMap*lightMapIntensity)/reference,0,1); see README"),
    )
    with open(manifest_path, "w") as f:
        json.dump(manifest, f, indent=1)
    C.write_lights_json(R)
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
