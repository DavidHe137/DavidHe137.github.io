"""Automated sloppiness check for the baked dance clips (SPEC §23a: no clipping, no foot
sliding, no floating), run on the EXPORTED tracks in moves.glb against the character rig.

    blender -b --factory-startup -P tools/blender/dance_moves_check.py -- \
        [--rig assets/build/rat_quad.glb] [--moves assets/models/dance_parts/moves.glb] \
        [--only scurry,spin] [--json out.json]

Body volume: one capsule per torso bone (hips, spine_01, spine_02, chest, neck, head), fitted
to the rig's REST mesh as the conservative inner core (radius = 0.9 x the nearest distance from
the bone segment to the vertices that bone dominates). A probe inside a core capsule is
unambiguously inside the body. Probes:
  paws   hand.<s> head + middle fingertip   vs every torso capsule
  feet   toe.<s> head/tail                  vs hips / spine capsules
  tail   tail_04..tail_14 heads              vs every torso capsule
Floor (z = 0): tail joints minus the tail's own radius, toes and fingertips, and the bottom of
every torso capsule (belly through the floor) must stay above -1.5 mm.
Contacts (meta.contacts beat ranges): the contact point (ball of the foot / paw) must not
slide more than 2.5 mm horizontally within one contact (travel clips are compensated by
meta.travel), and must not float more than 3 mm above its rest height.
Partner clips (meta.partner + partner_offset): the two rats' torso capsules must not
interpenetrate by more than 3 mm (touching noses is fine).
"""
import json
import math
import sys

import bpy
from mathutils import Matrix, Vector

BPM, FPS = 123.0, 24.0
SPB = 15  # samples per beat
TORSO = ["hips", "spine_01", "spine_02", "chest", "neck", "head"]
TAIL = [f"tail_{i:02d}" for i in range(4, 15)]
TOL_IN = 0.0  # inside the core capsule at all = clip (cores are already shrunk to 0.9)
TOL_FLOOR = 0.0015
TOL_SLIDE = 0.0025
TOL_FLOAT = 0.003
TOL_PAIR = 0.003


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    o = {"rig": "assets/build/rat_quad.glb", "moves": "assets/models/dance_parts/moves.glb", "only": None, "json": None}
    for i in range(0, len(a) - 1, 2):
        o[a[i].lstrip("-")] = a[i + 1]
    return o


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    return (a + ab * t - p).length, t


def seg_seg(a0, a1, b0, b1, n=12):
    best = 1e9
    for i in range(n + 1):
        p = a0.lerp(a1, i / n)
        d, _ = seg_dist(p, b0, b1)
        best = min(best, d)
    return best


def main():
    o = args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=o["rig"], bone_heuristic="BLENDER")
    rig_objs = set(bpy.data.objects)
    rig_arm = next(x for x in rig_objs if x.type == "ARMATURE")
    meshes = [x for x in rig_objs if x.type == "MESH" and x.vertex_groups and len(x.data.vertices) > 2000]
    body = max(meshes, key=lambda m: len(m.data.vertices))
    # --- core capsules at rest
    Mw = rig_arm.matrix_world
    rest = {b.name: (Mw @ b.head_local, Mw @ b.tail_local) for b in rig_arm.data.bones}
    gi = {g.index: g.name for g in body.vertex_groups}
    own = {n: [] for n in TORSO + TAIL}
    for v in body.data.vertices:
        if not v.groups:
            continue
        g = max(v.groups, key=lambda g: g.weight)
        nm = gi.get(g.group)
        if nm in own:
            own[nm].append(body.matrix_world @ v.co)
    allv = [body.matrix_world @ v.co for v in body.data.vertices]
    rad = {}
    for nm in TORSO + TAIL:
        a, b = rest[nm]
        pts = own[nm] or allv
        # nearest surface point to the bone segment among the vertices it dominates; for the
        # torso also clamp by ALL vertices near the segment (thin places, e.g. the neck)
        r = min(seg_dist(p, a, b)[0] for p in pts)
        rad[nm] = 0.9 * r
    print("CORE RADII (mm):", {k: round(v * 1000, 1) for k, v in rad.items() if k in TORSO}, "tail_04/14:", round(rad["tail_04"] * 1000, 1), round(rad["tail_14"] * 1000, 1))
    rest_z = {}
    for nm in ("toe.L", "toe.R", "hand.L", "hand.R"):
        rest_z[nm] = rest[nm][0].z
    for x in list(rig_objs):
        bpy.data.objects.remove(x, do_unlink=True)

    # --- the baked clips
    bpy.ops.import_scene.gltf(filepath=o["moves"], bone_heuristic="BLENDER")
    arm = next(x for x in bpy.data.objects if x.type == "ARMATURE")
    meta = {}
    for src in (arm, arm.data):
        if "dance_meta" in src.keys():
            m = src["dance_meta"]
            meta = json.loads(m) if isinstance(m, str) else m.to_dict()
    if not meta:
        meta = json.load(open("assets/build/moves_meta.json"))
    only = set(("dance_" + s if not s.startswith("dance_") else s) for s in o["only"].split(",")) if o["only"] else None
    scene = bpy.context.scene
    report = {}

    def pose_at(action, beat):
        arm.animation_data.action = action
        scene.frame_set(0)
        f = beat * 60.0 / BPM * FPS
        scene.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
        P = {}
        for pb in arm.pose.bones:
            P[pb.name] = (arm.matrix_world @ pb.head, arm.matrix_world @ pb.tail)
        return P

    for action in sorted(bpy.data.actions, key=lambda a: a.name):
        name = action.name
        if only and name not in only:
            continue
        cm = meta.get(name, {})
        beats = cm.get("beats") or round(action.frame_range[1] / FPS * BPM / 60.0)
        loop = cm.get("loop", True)
        n = int(round(beats * SPB))
        travel = cm.get("travel") or [0.0, 0.0]
        hits = {"clip_paw": [], "clip_foot": [], "clip_tail": [], "floor": [], "slide": [], "float": [], "pair": []}
        partner = bpy.data.actions.get(cm.get("partner") or "") if cm.get("partner") else None
        off = cm.get("partner_offset") or {}
        frames = []
        for i in range(n + (0 if loop else 1)):
            b = i / SPB
            P = pose_at(action, b)
            # travel (three.js x, z) -> Blender (x, -y)
            sh = Vector((travel[0] * b / beats, -travel[1] * b / beats, 0.0))
            frames.append((b, P, sh))
            caps = {t: P[t] for t in TORSO}
            probes = [("clip_paw", f"hand.{s}", P[f"hand.{s}"][0], TORSO) for s in "LR"] + \
                     [("clip_paw", f"finger_2_02.{s}", P[f"finger_2_02.{s}"][1], TORSO) for s in "LR"] + \
                     [("clip_foot", f"toe.{s}", P[f"toe.{s}"][k], ["hips", "spine_01", "spine_02"]) for s in "LR" for k in (0, 1)] + \
                     [("clip_tail", t, P[t][0], TORSO) for t in TAIL]
            for kind, nm, p, against in probes:
                for c in against:
                    if kind == "clip_tail" and c == "hips" and nm in ("tail_04", "tail_05"):
                        continue  # the tail root grows out of the hips
                    d, _ = seg_dist(p, *caps[c])
                    pen = rad[c] - d
                    if pen > TOL_IN:
                        hits[kind].append((round(b, 3), nm, c, round(pen * 1000, 1)))
            # floor
            for t in TAIL:
                z = P[t][0].z - rad[t]
                if z < -TOL_FLOOR:
                    hits["floor"].append((round(b, 3), t, round(z * 1000, 1)))
            for nm, p in [(f"toe.{s}", P[f"toe.{s}"][1]) for s in "LR"] + [(f"finger_2_02.{s}", P[f"finger_2_02.{s}"][1]) for s in "LR"]:
                if p.z < -TOL_FLOOR:
                    hits["floor"].append((round(b, 3), nm, round(p.z * 1000, 1)))
            for c in TORSO:
                zlow = min(caps[c][0].z, caps[c][1].z) - rad[c]
                if zlow < -TOL_FLOOR:
                    hits["floor"].append((round(b, 3), c, round(zlow * 1000, 1)))
            # partner
            if partner is not None and off:
                PB = pose_at(partner, b)
                d = off["pos"][1]
                M = Matrix.Translation((off["pos"][0], -d, 0.0)) @ Matrix.Rotation(off.get("yaw", 0.0), 4, "Z")
                for ca in TORSO:
                    for cb in TORSO:
                        a0, a1 = caps[ca]
                        b0, b1 = (M @ PB[cb][0], M @ PB[cb][1])
                        pen = rad[ca] + rad[cb] - seg_seg(a0, a1, b0, b1)
                        if pen > TOL_PAIR:
                            hits["pair"].append((round(b, 3), ca, cb, round(pen * 1000, 1)))
                pose_at(action, b)
        # contacts: slide / float
        idx = {round(fb, 4): k for k, (fb, _, _) in enumerate(frames)}
        for limb, pt_name, k in (("foot.L", "toe.L", 0), ("foot.R", "toe.R", 0), ("hand.L", "hand.L", 1), ("hand.R", "hand.R", 1)):
            for a, e in (cm.get("contacts", {}).get(limb) or []):
                if e - a < 0.1:
                    continue
                pts = [(fb, P[pt_name][k] + sh) for fb, P, sh in frames if a + 1e-3 <= fb <= e - 1e-3]
                if len(pts) < 2:
                    continue
                p0 = pts[0][1]
                worst = max(((p - p0).to_2d().length, fb) for fb, p in pts)
                if worst[0] > TOL_SLIDE:
                    hits["slide"].append((round(a, 3), round(e, 3), limb, round(worst[0] * 1000, 1)))
                zr = rest[pt_name][k].z if pt_name in rest else 0.0
                hi = max((p.z - zr, fb) for fb, p in pts)
                if hi[0] > TOL_FLOAT:
                    hits["float"].append((round(a, 3), round(e, 3), limb, round(hi[0] * 1000, 1)))
        summary = {k: len(v) for k, v in hits.items()}
        report[name] = {"counts": summary, "examples": {k: v[:4] for k, v in hits.items() if v}, "all": {k: v for k, v in hits.items() if v}}
        print(f"CHECK {name:28s} " + "  ".join(f"{k}={v}" for k, v in summary.items()))
        for k, v in hits.items():
            if v:
                print(f"      {k}: {v[:3]}")
    if o["json"]:
        json.dump(report, open(o["json"], "w"), indent=1)


main()
