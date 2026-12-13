"""Authors the stylised rat dance moves and exports assets/models/dance_parts/moves.glb.

    blender -b --factory-startup -P tools/blender/dance_moves.py -- \
        [--rig assets/build/rat.glb] [--out assets/models/dance_parts/moves.glb] \
        [--meta assets/build/moves_meta.json] [--only tail_twirl,ear_bop]

Rig: the character track's rat.glb (§9 skeleton). Fetch it read-only, e.g.
    git show origin/claude/kitchen-character:assets/models/rat.glb > assets/build/rat.glb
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
import dance_moves_groove, dance_moves_feature, dance_moves_social

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
args = dict(zip(argv[::2], argv[1::2]))
RIG = args.get("--rig", "assets/build/rat.glb")
OUT = args.get("--out", "assets/models/dance_parts/moves.glb")
ONLY = args.get("--only")

# Per-move data (SPEC §21): retune here and re-run. Overrides the defaults set in the
# clip functions; key poses stay in dance_moves_<group>.py. 'beats' and 'loop' are checked,
# not overridden (they change the choreography itself).
MOVES = {
    "ear_bop": {"beats": 8, "loop": True, "kind": "groove", "energy": "low", "accents": [0, 2, 4, 6], "downbeat": [0, 4], "personality": ["polite", "shy", "bold", "sleepy"], "space": 0.05},
    "paw_roll": {"beats": 8, "loop": True, "kind": "groove", "energy": "low", "accents": [0, 1, 2, 3, 4, 5, 6, 7], "downbeat": [0, 4], "personality": ["shy", "polite", "sleepy"], "space": 0.05},
    "shimmy_sniff": {"beats": 8, "loop": True, "kind": "groove", "energy": "mid", "accents": [0, 1, 2, 3, 4, 4.5, 6], "downbeat": [0, 4], "personality": ["shy", "bold", "wild"], "space": 0.05},
    "belly_bounce": {"beats": 8, "loop": True, "kind": "groove", "energy": "mid", "accents": [0, 1, 2, 3, 4, 5, 6, 7], "downbeat": [0, 4], "personality": ["bold", "wild"], "space": 0.06},
    "polite_bop": {"beats": 8, "loop": True, "kind": "groove", "energy": "low", "accents": [0, 1, 2, 3, 4, 5, 6, 7], "downbeat": [0, 4], "personality": ["polite"], "space": 0.045},
    "drop_to_groove": {"beats": 2, "loop": False, "kind": "transition", "energy": "mid", "accents": [1, 2], "downbeat": [2], "personality": ["polite", "shy", "bold", "wild", "sleepy"], "space": 0.05},
    "groove_to_idle": {"beats": 2, "loop": False, "kind": "transition", "energy": "low", "accents": [0], "downbeat": [0], "personality": ["polite", "shy", "bold", "wild", "sleepy"], "space": 0.05},
    "tail_twirl": {"beats": 8, "loop": True, "kind": "accent", "energy": "mid", "accents": [0, 1, 2, 3, 4, 6, 7], "downbeat": [0, 4], "personality": ["bold", "wild"], "space": 0.09},
    "wild_herb": {"beats": 8, "loop": True, "kind": "solo", "energy": "high", "accents": [0, 1, 2, 3, 4, 5, 5.5, 6, 7], "downbeat": [0, 4], "personality": ["wild"], "space": 0.1},
    "wake_up_join": {"beats": 12, "loop": False, "kind": "wake", "energy": "mid", "accents": [2, 3, 4, 6, 7, 8, 9, 10, 11, 12], "downbeat": [4, 8, 12], "personality": ["sleepy"], "space": 0.08},
    "shake_off": {"beats": 4, "loop": False, "kind": "transition", "energy": "mid", "accents": [0, 2, 2.25], "downbeat": [0], "personality": ["polite", "shy", "bold", "wild", "sleepy"], "space": 0.06},
    "whisker_wave": {"beats": 8, "loop": True, "kind": "unison", "energy": "mid", "accents": [1, 2], "downbeat": [0], "personality": ["polite", "shy", "bold", "wild", "sleepy"], "space": 0.06},
    "solo_spotlight": {"beats": 32, "loop": False, "kind": "solo", "energy": "high", "accents": [0, 2, 3, 4, 6, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23.5, 24, 25, 28], "downbeat": [0, 4, 8, 12, 16, 20, 24, 28], "personality": ["bold", "wild"], "space": 0.1},
    "clap_step": {"beats": 8, "loop": True, "kind": "unison", "energy": "mid", "accents": [0, 1, 2, 3, 4, 5, 6, 7], "downbeat": [0, 4], "personality": ["polite", "shy", "bold", "wild", "sleepy"], "space": 0.07},
    "hand_jive": {"beats": 8, "loop": True, "kind": "unison", "energy": "mid", "accents": [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5], "downbeat": [0, 4], "personality": ["polite", "shy", "bold", "wild", "sleepy"], "space": 0.05},
    "partner_spin_a": {"beats": 8, "loop": True, "kind": "partner_a", "energy": "mid", "accents": [0, 1, 2, 4.5, 6, 7], "downbeat": [0, 4], "personality": ["polite", "bold", "shy", "wild"], "space": 0.08},
    "partner_spin_b": {"beats": 8, "loop": True, "kind": "partner_b", "energy": "mid", "accents": [0, 1, 2, 4.5, 6, 7], "downbeat": [0, 4], "personality": ["shy", "wild", "polite", "bold"], "space": 0.08},
    "conga_step": {"beats": 8, "loop": True, "kind": "travel", "energy": "mid", "accents": [0, 1, 2, 3, 4, 5, 6, 7], "downbeat": [0, 4], "personality": ["polite", "shy", "bold", "wild", "sleepy"], "space": 0.05},
}

CLIPS = dance_moves_groove.CLIPS + dance_moves_feature.CLIPS + dance_moves_social.CLIPS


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
    for fn in CLIPS:
        c = fn()
        if ONLY and c.short not in ONLY.split(","):
            continue
        row = MOVES.get(c.short)
        if row is None:
            print("WARNING: move not in MOVES table:", c.short)
        else:
            assert row["beats"] == c.beats and row["loop"] == c.loop, (c.short, "beats/loop differ from the clip")
            c.meta.update({k: v for k, v in row.items() if k not in ("beats", "loop")})
        D.bake(c, arm)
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
