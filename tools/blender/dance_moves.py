"""Authors the stylised rat dance moves and exports assets/models/dance_parts/moves.glb.

    blender -b --factory-startup -P tools/blender/dance_moves.py -- \
        [--rig assets/build/rat.glb] [--out assets/models/dance_parts/moves.glb] \
        [--meta assets/build/moves_meta.json] [--only tail_twirl,ear_bop]

Rig: the character track's quadruped rat.glb (git show origin/claude/kitchen-character:assets/models/rat.glb > assets/build/rat_quad.glb);
the proxy (tools/blender/dance_moves_proxy.py -> assets/build/rat_quad_proxy.glb) is the fallback: --rig <that glb>.
Needs tools/blender/anim_lib.py from origin/claude/kitchen-animation (not committed here):
    git show origin/claude/kitchen-animation:tools/blender/anim_lib.py > tools/blender/anim_lib.py

Every clip is key-posed in beats at 123 BPM (dance_moves_lib.py) and lives in one of the
dance_moves_*.py modules. Metadata follows docs/agent-notes/dance.md §2 and is stored as
the JSON string `dance_meta` in the armature node's glTF extras.
"""

import sys, os, json
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dance_moves_lib as D
import anim_lib as L
import dance_moves_quad

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
args = dict(zip(argv[::2], argv[1::2]))
RIG = args.get("--rig", "assets/build/rat_quad.glb")
OUT = args.get("--out", "assets/models/dance_parts/moves.glb")
ONLY = args.get("--only")

# Per-move data (SPEC §21): retune here and re-run. Overrides the defaults set in the
# clip functions; key poses stay in dance_moves_quad*.py. 'beats' and 'loop' are checked,
# not overridden (they change the choreography itself). Missing rows keep the clip defaults.
MOVES = {
}

CLIPS = list(dance_moves_quad.CLIPS)
for _m in ("dance_moves_quad_accent", "dance_moves_quad_social"):
    try:
        CLIPS += __import__(_m).CLIPS
    except ImportError:
        pass


def load_rig(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path), bone_heuristic="BLENDER")
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    assert arms, "no armature in " + path
    return arms[0]


def main():
    arm = load_rig(RIG)
    scn = bpy.context.scene
    scn.render.fps = D.FPS
    scn.frame_start = 0
    if arm.animation_data:
        for t in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(t)
        arm.animation_data.action = None
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    meta = {}
    D.set_rig(L.Rest(arm))  # helpers read rig landmarks while clips are built
    print("CORE RADII", {k: round(v * 1000, 1) for k, v in D.set_body(arm).items()})
    for fn in CLIPS:
        c = fn()
        if ONLY and c.short not in ONLY.split(","):
            continue
        row = MOVES.get(c.short)
        if row is not None:
            assert row["beats"] == c.beats and row["loop"] == c.loop, (c.short, "beats/loop differ from the clip")
            c.meta.update({k: v for k, v in row.items() if k not in ("beats", "loop")})
        D.bake(c, arm)
        if getattr(c, "meta_fn", None):
            c.meta_fn(c)  # meta measured on the solved poses (e.g. where the noses meet)
        meta[c.name] = D.build_meta(c)
        print("BAKED", c.name, c.beats, "beats")
    for o in list(bpy.data.objects):
        if o.type != "ARMATURE":
            bpy.data.objects.remove(o, do_unlink=True)
    arm.name = "moves"
    arm.data.name = "moves"
    arm["dance_meta"] = json.dumps(meta, separators=(",", ":"))
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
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
    mp = args.get("--meta")
    if mp:
        os.makedirs(os.path.dirname(os.path.abspath(mp)), exist_ok=True)
        json.dump(meta, open(mp, "w"), indent=1)
    print("MOVES_OK", OUT, list(meta))


main()
