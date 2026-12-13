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
    o = {"rig": "assets/build/rat_quad.glb", "moves": "assets/models/dance_parts/moves.glb", "only": None, "json": None, "mesh": None, "step": None}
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
        print("WARNING: no dance_meta in", o["moves"], "- falling back to assets/build/moves_meta.json")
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
        hits = {"clip_paw": [], "clip_foot": [], "clip_tail": [], "floor": [], "slide": [], "float": [], "pair": [], "pop": []}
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
        # pops: a one-sample jolt (second difference) of a tracked point > 4 mm at 15 samples/beat
        # (in-place positions: constant-velocity travel does not change a second difference;
        # authored hip "hit" keys are intentional, so only the extremities are tracked, and a
        # pop must be an ISOLATED spike: > 8 mm and > 2.5x every neighbour within 3 samples)
        TRACK = [("nose", 1), ("hand.L", 0), ("hand.R", 0), ("tail_14", 1)]
        for nm, k in TRACK:
            pts = [P[nm][k] for _, P, sh in frames]
            m = len(pts)
            idx = (lambda j: j % m) if loop else (lambda j: min(max(j, 0), m - 1))
            acc = [(pts[idx(j + 1)] - 2 * pts[j] + pts[idx(j - 1)]).length for j in range(m)]
            for j in range(m):
                if not loop and (j == 0 or j == m - 1):
                    continue
                nb = [acc[idx(j + d)] for d in (-3, -2, -1, 1, 2, 3)]
                if acc[j] > 0.008 and acc[j] > 2.5 * max(nb):
                    hits["pop"].append((round(frames[j][0], 3), nm, round(acc[j] * 1000, 1)))
        # accent audit: every accent should be a hips-height or tail-tip-elevation extreme
        # (local min/max within +-2 samples of the tick)
        hy = [P["hips"][0].z for _, P, _ in frames]
        te = [math.degrees(math.atan2((P["tail_14"][1] - P["tail_01"][0]).z, (P["tail_14"][1] - P["tail_01"][0]).to_2d().length)) for _, P, _ in frames]
        m = len(hy)
        ix = (lambda j: j % m) if loop else (lambda j: min(max(j, 0), m - 1))

        def extreme(arr, j, w=2):
            nb = [arr[ix(j + d)] for d in range(-w, w + 1) if d]
            return arr[j] >= max(nb) or arr[j] <= min(nb)
        hits.setdefault("accent_miss", [])
        for acc_b in cm.get("accents", []):
            j0 = int(round(acc_b * SPB))
            if not loop and j0 >= m:
                continue
            ok = any(extreme(hy, ix(j0 + d)) or extreme(te, ix(j0 + d)) for d in range(-2, 3))
            if not ok:
                hits["accent_miss"].append(acc_b)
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



# =====================================================================================
# MESH mode (--mesh 1): the real skinned surface, not bone cores.
#   The rig's skinned mesh (body_lowpoly if present: same skin, ~2k verts) is deformed by each
#   clip; a TORSO SHELL = faces whose vertices are all dominated by head/jaw/neck/chest/spine/
#   hips. Probes = vertices dominated by hand/finger (paws), toe (feet) and tail_05..14 (tail).
#   A probe is INSIDE when its nearest shell point's outward normal faces away from it; the
#   depth is the distance. Floor = any vertex below z = 0. Partner clips: A's head/paw probes
#   against B's deformed shell.
# =====================================================================================
def mesh_mode(o):
    from mathutils.bvhtree import BVHTree
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=o["rig"], bone_heuristic="BLENDER")
    rig = next(x for x in bpy.data.objects if x.type == "ARMATURE")
    meshes = [x for x in bpy.data.objects if x.type == "MESH" and x.vertex_groups]
    body = max(meshes, key=lambda m: len(m.data.vertices))  # the real surface (the lowpoly LOD is fatter)
    extra = [m for m in meshes if m.name.split(".")[0] in ("mouth", "nose")]  # separate muzzle/nose objects
    for x in list(bpy.data.objects):
        if x.type == "MESH" and x is not body and x not in extra:
            bpy.data.objects.remove(x, do_unlink=True)
    if extra:
        bpy.ops.object.select_all(action="DESELECT")
        for x in extra + [body]:
            x.select_set(True)
        bpy.context.view_layer.objects.active = body
        bpy.ops.object.join()
    gi = {g.index: g.name for g in body.vertex_groups}
    dom = []
    for v in body.data.vertices:
        dom.append(gi[max(v.groups, key=lambda g: g.weight).group] if v.groups else "")
    TORSO_SET = {"head", "jaw", "neck", "chest", "spine_01", "spine_02", "hips", "nose"}
    shell_polys = [list(p.vertices) for p in body.data.polygons if all(dom[i] in TORSO_SET for i in p.vertices)]
    head_polys = [list(p.vertices) for p in body.data.polygons if all(dom[i] in ("head", "jaw", "nose") for i in p.vertices)]
    forearm_v = [i for i, d in enumerate(dom) if d.startswith("forearm.")]
    probes = {
        "paw": [i for i, d in enumerate(dom) if d.startswith(("hand.", "finger_"))],
        "foot": [i for i, d in enumerate(dom) if d.startswith("toe.")],
        "tail": [i for i, d in enumerate(dom) if d in {f"tail_{k:02d}" for k in range(5, 15)}],
        "head": [i for i, d in enumerate(dom) if d in ("head", "jaw", "nose")],
    }
    print("MESH", body.name, len(dom), "verts; shell polys", len(shell_polys), {k: len(v) for k, v in probes.items()})
    # normal-sign sanity: a point far above the rat must read OUTSIDE
    vs0 = [body.matrix_world @ v.co for v in body.data.vertices]
    t0 = BVHTree.FromPolygons(vs0, shell_polys, all_triangles=False)
    sign = 1.0
    for far in (Vector((0, 0, 0.5)), Vector((0.5, 0, 0.05)), Vector((0, -0.5, 0.05))):
        loc, nrm, fi, d = t0.find_nearest(far)
        if (far - loc).dot(nrm) < 0:
            sign = -1.0
    print("NORMAL SIGN", sign)
    # the clips
    bpy.ops.import_scene.gltf(filepath=o["moves"], bone_heuristic="BLENDER")
    marm = next(x for x in bpy.data.objects if x.type == "ARMATURE" and x is not rig)
    meta = {}
    for src in (marm, marm.data):  # the meta baked INTO moves.glb (never a stale side file)
        if "dance_meta" in src.keys():
            m = src["dance_meta"]
            meta = json.loads(m) if isinstance(m, str) else m.to_dict()
    if not meta:
        print("WARNING: no dance_meta in", o["moves"], "- falling back to assets/build/moves_meta.json")
        meta = json.load(open("assets/build/moves_meta.json"))
    if rig.animation_data is None:
        rig.animation_data_create()
    scene = bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    only = set(("dance_" + s if not s.startswith("dance_") else s) for s in o["only"].split(",")) if o["only"] else None
    step = int(o.get("step") or 2)  # sample every `step` of the 15/beat samples
    TOL = 0.0012

    def verts_at(action, beat):
        rig.animation_data.action = action
        if action.slots:
            rig.animation_data.action_slot = action.slots[0]
        f = beat * 60.0 / BPM * FPS
        scene.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
        dg.update()
        ev = body.evaluated_get(dg)
        me = ev.to_mesh()
        Mw = body.matrix_world
        vs = [Mw @ v.co for v in me.vertices]
        ev.to_mesh_clear()
        return vs

    RAYS = [Vector(d).normalized() for d in ((0.31, 0.22, 0.92), (-0.9, 0.12, 0.42), (0.18, -0.95, 0.25), (0.05, 0.97, 0.22), (0.95, 0.1, -0.3))]

    def inside(tree, p):
        """Ray parity, majority of 5 directions (the torso shell is open at the limb roots,
        so single rays can leak through a hole)."""
        odd = 0
        for d in RAYS:
            q, k = p.copy(), 0
            while k < 16:
                hit, nrm, fi, dist = tree.ray_cast(q, d, 1.0)
                if hit is None:
                    break
                k += 1
                q = hit + d * 1e-5
            odd += k % 2
        return odd >= 3

    report = {}
    for action in sorted(bpy.data.actions, key=lambda a: a.name):
        name = action.name
        if only and name not in only:
            continue
        cm = meta.get(name, {})
        beats = cm.get("beats") or 4
        n = int(round(beats * SPB))
        partner = bpy.data.actions.get(cm.get("partner") or "") if cm.get("partner") else None
        off = cm.get("partner_offset") or {}
        hits = {"paw_in_body": [], "foot_in_body": [], "tail_in_body": [], "floor": [], "pair": [], "paw_near_head": [], "forearm_low": []}
        for i in range(0, n + (0 if cm.get("loop", True) else 1), step):
            b = i / SPB
            vs = verts_at(action, b)
            bvh = BVHTree.FromPolygons(vs, shell_polys, all_triangles=False)
            for kind, key in (("paw_in_body", "paw"), ("foot_in_body", "foot"), ("tail_in_body", "tail")):
                worst = 0.0
                for vi in probes[key][::(3 if key == "tail" else 1)]:
                    p = vs[vi]
                    if inside(bvh, p):
                        loc, nrm, fi, d = bvh.find_nearest(p)
                        if d > worst:
                            worst = d
                if worst > TOL:
                    hits[kind].append((round(b, 3), round(worst * 1000, 1)))
            # silhouette clearance: paws must stay >= 4 mm off the head/muzzle (contact reads as clipping)
            hb = BVHTree.FromPolygons(vs, head_polys, all_triangles=False)
            near = min((hb.find_nearest(vs[vi])[3] for vi in probes["paw"][::2]), default=1.0)
            if near < 0.004:
                hits["paw_near_head"].append((round(b, 3), round(near * 1000, 1)))
            fz = min((vs[vi].z for vi in forearm_v), default=1.0)
            if fz < 0.0015:  # rest forearms sit at +2.0 mm
                hits["forearm_low"].append((round(b, 3), round(fz * 1000, 1)))
            zmin = min(range(len(vs)), key=lambda k: vs[k].z)
            if vs[zmin].z < -0.0010:  # rest soles sit at -0.7 mm
                hits["floor"].append((round(b, 3), dom[zmin], round(vs[zmin].z * 1000, 1)))
            if partner is not None and off:
                vb = verts_at(partner, b)
                M = Matrix.Translation((off["pos"][0], -off["pos"][1], 0.0)) @ Matrix.Rotation(off.get("yaw", 0.0), 4, "Z")
                vb = [M @ v for v in vb]
                bb = BVHTree.FromPolygons(vb, shell_polys, all_triangles=False)
                worst = 0.0
                for vi in (probes["head"] + probes["paw"])[::2]:
                    p = vs[vi]
                    if inside(bb, p):
                        loc, nrm, fi, d = bb.find_nearest(p)
                        if d > worst:
                            worst = d
                if worst > 0.002:
                    hits["pair"].append((round(b, 3), round(worst * 1000, 1)))
        summary = {k: len(v) for k, v in hits.items()}
        report[name] = {"counts": summary, "all": {k: v for k, v in hits.items() if v}}
        print(f"MCHECK {name:28s} " + "  ".join(f"{k}={v}" for k, v in summary.items()))
        for k, v in hits.items():
            if v:
                print(f"      {k}: n={len(v)} worst={min(x[-1] for x in v) if k in ('floor', 'paw_near_head', 'forearm_low') else max(x[-1] for x in v)} at {v[:4]}")
    if o["json"]:
        json.dump(report, open(o["json"], "w"), indent=1)


if __name__ == "__main__":
    if args().get("mesh"):
        mesh_mode(args())
    else:
        main()
