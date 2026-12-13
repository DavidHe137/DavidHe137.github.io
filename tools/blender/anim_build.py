"""Bakes every clip module into assets/models/rat_anims.glb (SPEC §9, §21).

    blender -b --factory-startup -P tools/blender/anim_build.py -- \
        [--rig assets/models/rat.glb | assets/build/anim_proxy.blend] \
        [--out assets/models/rat_anims.glb] [--meta out.json] [--only a,b] [--units core,eggs]

Clip modules: tools/blender/anim_clips_<unit>.py, each exporting CLIPS = [fn, ...] where each fn
returns an anim_lib.Clip. Units own their module; adding a clip touches one module.
Per-clip metadata (events, face curves, root speed, tool frames) is written to the armature
node's glTF extras as `anim_meta` (read by src/characters/rig.js readAnimMeta()).
"""
import sys, os, glob, importlib, json
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anim_lib as L

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
args = dict(zip(argv[::2], argv[1::2]))
RIG = args.get("--rig", "assets/models/rat.glb")
OUT = args.get("--out", "assets/models/rat_anims.glb")
ONLY = set(args["--only"].split(",")) if "--only" in args else None
UNITS = set(args["--units"].split(",")) if "--units" in args else None


def collect():
    fns = []
    for path in sorted(glob.glob(os.path.join(HERE, "anim_clips_*.py"))):
        unit = os.path.basename(path)[len("anim_clips_") : -3]
        if UNITS and unit not in UNITS:
            continue
        mod = importlib.import_module("anim_clips_" + unit)
        for fn in getattr(mod, "CLIPS", []):
            fns.append((unit, fn))
    return fns


def load_rig(path):
    if path.endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path))
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        # keep the glTF joint frames as-is (no bone re-orientation heuristics) so the exported
        # skeleton matches rat.glb node-for-node; rig.js retargets anyway if it doesn't.
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(path), bone_heuristic="TEMPERANCE")
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    assert arms, "no armature in " + path
    return arms[0]


def main():
    arm = load_rig(RIG)
    scn = bpy.context.scene
    scn.render.fps = L.FPS
    scn.frame_start = 0
    # clear any existing animation
    if arm.animation_data:
        for t in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(t)
        arm.animation_data.action = None
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    L.CURRENT_REST = L.Rest(arm)
    meta = {}
    seen = {}
    for unit, fn in collect():
        c = fn()
        if ONLY and c.name not in ONLY:
            continue
        if c.name in seen:
            raise RuntimeError(f"clip {c.name} defined in both {seen[c.name]} and {unit}")
        seen[c.name] = unit
        L.bake(c, arm)
        meta[c.name] = dict(
            length=c.length / L.FPS,
            frames=c.length,
            loop=c.loop,
            fps=L.FPS,
            events=[dict(t=f / L.FPS, name=n, **(d or {})) for f, n, d in c.events],
            face=L.face_extras(c),
            **c.extras,
        )
        print("BAKED", c.name, c.length)
    # export armature only
    for o in list(bpy.data.objects):
        if o.type != "ARMATURE":
            bpy.data.objects.remove(o, do_unlink=True)
    arm.name = "rat_anims"
    arm.data.name = "rat_anims"
    arm["anim_meta"] = json.dumps(meta, separators=(",", ":"))
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    L.ensure_dir(OUT)
    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath(OUT),
        export_format="GLB",
        export_animations=True,
        export_animation_mode="ACTIONS",
        export_force_sampling=False,
        export_optimize_animation_size=False,
        export_anim_slide_to_zero=True,
        export_extras=True,
        export_skins=True,
        export_yup=True,
    )
    # §23c size: drop redundant linear keys (every channel keeps its first/last key)
    if "--no-resample" not in sys.argv:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import anim_resample
        anim_resample.run(os.path.abspath(OUT))
    mp = args.get("--meta")
    if mp:
        L.ensure_dir(mp)
        json.dump(meta, open(mp, "w"), indent=1)
    print("ANIMS_OK", OUT, list(meta))


main()
