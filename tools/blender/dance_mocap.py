"""Mocap unit of the dance track: licensed human mocap -> rat dance clips at 123 BPM.

    python3 -I tools/dance_fetch_mocap.py                       # sources -> assets/src/mocap/
    git show origin/claude/kitchen-engine:assets/models/rat.glb > assets/build/rat.glb
    blender -b -P tools/blender/dance_mocap.py -- \
        --rat assets/build/rat.glb --src assets/src/mocap \
        --out assets/models/dance_parts/mocap.glb [--only name,name] [--shots docs/shots/dance/mocap]

Pipeline per clip (numpy work lives in dance_mocap_lib.py / dance_mocap_io.py):
  read ASF/AMC | BVH | AIST++ SMPL -> canonical human motion in rat armature axes
  -> onset signal (hips bottoming, foot strikes, hand hits) -> beat grid fit (known music
     tempo prior for AIST++, searched for CMU/Bandai) -> per-beat refinement
  -> pick the best-looping N-beat window -> piecewise-linear time-warp onto 123 BPM @ 30 fps
  -> loop cross-fade (1 beat) -> remove travel/heading drift (recorded in meta)
  -> rat solve: D-space rotations, leg IK with foot locks and flat plantigrade plants,
     damped + lagging head, arm/head/belly collision push-out, procedural tail & ears
  -> bake actions on the rat.glb skeleton, export skeleton + clips + dance_meta extras.
"""
import argparse
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dance_mocap_io as mio  # noqa: E402
import dance_mocap_lib as L  # noqa: E402

CMU_CREDIT = "CMU Graphics Lab Motion Capture Database (mocap.cs.cmu.edu), NSF EIA-0196217"
AIST_CREDIT = "AIST++ (Li et al. 2021, Google/AIST), CC BY 4.0; AIST Dance Video DB (Tsuchida et al. 2019)"
BANDAI_CREDIT = "Bandai Namco Research Motion Dataset (Kobayashi et al. 2023), CC BY-NC 4.0"

# THE CLIP MANIFEST (data, SPEC §21): one entry per move. Keys:
#   name, src (relative to --src), beats (loop length), window (s, search range in the source),
#   bpm (value | (lo, hi); AIST++ defaults to the music id's tempo), k0 (force start beat),
#   snap (0..1 pose-to-pose accent retime), opt (rat solve params, see lib.solve_rat defaults:
#   bounce, sway, spine, head_damp, head_lag, head_max, ear_amp, tail_amp, tail_lift, leg_lift,
#   beat_bounce, elbow_min, wrist_break, hand_lag, hip_tilt), meta (energy, kind, personality).
# Retune = edit a line here, then rerun this script (it rebuilds every clip from the sources).
CLIPS = [
    # SPEC §20b / contract v0.2: canonical dance_rear_sway + dance_rear_pump (+ _2 variants);
    # REARED upper-body grooves only (hips + hind legs hold the moves unit's dance_rear_base)
    dict(name="dance_rear_sway", src="aist/motions/gMH_sBM_cAll_d23_mMH4_ch01.pkl", beats=8,
         opt=dict(groove_sway=0.24, sway=1.2), hits=[2, 4, 6],
         meta=dict(energy="low", kind="groove", personality=["polite", "bold", "shy", "sleepy"])),
    dict(name="dance_rear_sway_2", src="aist/motions/gLH_sBM_cAll_d17_mLH4_ch01.pkl", beats=8,
         opt=dict(paw_gain=0.3, groove_sway=0.22), hits=[2, 4, 6],
         meta=dict(energy="mid", kind="groove", personality=["bold", "wild", "polite"])),
    dict(name="dance_rear_pump", snap=0.8, src="aist/motions/gWA_sBM_cAll_d27_mWA4_ch01.pkl", beats=8,
         hits=[2, 4, 6], opt=dict(paw_gain=0.4, stroke=0.010, stroke_fwd=0.018, spine=0.55, hit_push=0.5, head_lift=0.22, nod=0.06), meta=dict(energy="high", kind="groove", personality=["wild", "bold"])),
    dict(name="dance_rear_pump_2", enabled=False,  # critics 4/10: kept for reference, not shipped
         snap=1.0, src="aist/motions/gPO_sBM_cAll_d12_mPO4_ch02.pkl", beats=8, hits=[2, 4, 6], opt=dict(groove_sway=0.16, stroke=0.010),
         meta=dict(energy="mid", kind="accent", personality=["bold", "polite", "shy"])),
]

BASE = None
TAIL_BASE0 = 62.0
KEY_SKIP = ("jaw", "eye.", "lid_", "brow.", "whiskers.", "nose", "prop.")


def credit_for(src, name):
    if src.startswith("cmu:"):
        return f"CMU mocap subject {src[4:].replace('_', ' trial ')}; {CMU_CREDIT}"
    if src.startswith("aist:"):
        return f"AIST++ {src[5:]}; {AIST_CREDIT}"
    return f"Bandai Namco {src[7:]}; {BANDAI_CREDIT}"


def analyse(cfg, rest, src_root):
    path = os.path.join(src_root, cfg["src"])
    c = L.normalise_floor(mio.load_any(path, rest.canon_dirs()))
    fps = c.fps
    dur = c.G.shape[0] / fps
    o = L.onset_signal(c)
    w0, w1 = cfg.get("window", (0.0, dur))
    if "bpm" in cfg:
        lo, hi = cfg["bpm"] if isinstance(cfg["bpm"], tuple) else (cfg["bpm"] * 0.97, cfg["bpm"] * 1.03)
    else:
        b0 = L.aist_bpm(os.path.basename(path))
        lo, hi = b0 * 0.97, b0 * 1.03
    bpm, ph, sc = L.fit_beats(o[int(w0 * fps):int(w1 * fps)], fps, lo, hi)
    ph += w0
    beats = L.refine_beats(o, fps, bpm, ph, w0, w1)
    beats = beats[(beats >= w0 - 1e-6) & (beats <= w1)]
    trk = L.Track(c)
    n = cfg["beats"]
    cands = [(L.loop_score(trk, beats, k, n), k) for k in range(1, len(beats) - n - 1)]
    if not cands:
        raise RuntimeError(f"{cfg['name']}: not enough beats ({len(beats)})")
    score, k0 = min(cands)
    if "k0" in cfg:  # manual override of the start beat (index into the detected beats)
        k0 = cfg["k0"]
        score = L.loop_score(trk, beats, k0, n)
    print(f"{cfg['name']}: bpm {bpm:.1f} (fit {sc:.2f}), {len(beats)} beats, k0={k0} at {beats[k0]:.2f}s, loop {score:.3f}")
    clip = L.build_clip(c, beats, k0, n, snap=cfg.get("snap", 0.5))
    acc, strength = L.accents(clip, nbeats=n)
    # hits: the downbeat plus the 2 strongest other on-beat accents (hit-hold-release poses);
    # pickup: an anticipation on the last half beat that leads into beat 0
    ranked = sorted((a for a in acc if a == int(a) and a != 0), key=lambda a: -strength[int(2 * a)])
    hits = sorted(set([0] + (cfg["hits"] if "hits" in cfg else [int(a) for a in ranked[:2]])))
    pickups = [n - 0.5]
    clip = L.build_clip(c, beats, k0, n, snap=cfg.get("snap", 0.5), hits=hits)
    ip = L.make_in_place(clip)
    acc, _ = L.accents(clip, nbeats=n)
    acc = sorted(set(hits) | set(pickups)) if cfg.get("mode", "rear") == "rear" else sorted(set(acc) | set(hits) | set(pickups))
    opt = dict(src_leg=L.leg_length(c), accents=acc, hits=hits, pickups=pickups, tail_base0=TAIL_BASE0)
    opt.update(cfg.get("opt", {}))
    r = L.solve_rear(clip, rest, opt, BASE) if cfg.get("mode", "rear") == "rear" else L.solve_rat(clip, rest, opt)
    s = r["scale"]
    # travel per loop in rat metres, rat-local: x right, z forward (armature: right = -X, fwd = -Y)
    trav = [round(-ip["travel_src"][0] * s, 4), round(-ip["travel_src"][1] * s, 4)]
    if cfg.get("mode", "rear") == "rear":
        trav = [0.0, 0.0]  # reared grooves stay put
    con = {sd: L.ranges_in_beats(r["contacts"][sd]) for sd in "LR"}
    # space: max horizontal reach of hands/feet from the hips axis (rat metres) + margin
    Dt, H, T = rest.fk(r["D"], r["hips"])
    reach = 0.0
    for nme in ("hand.L", "hand.R", "toe.L", "toe.R", "tail_14", "forearm.L", "forearm.R"):
        d = np.linalg.norm((T[nme] - r["hips"] * np.array([1, 1, 0]))[:, :2], axis=-1).max()
        reach = max(reach, d)
    meta = dict(beats=n, loop=True, accents=acc, hits=hits, pickups=pickups, downbeat=[a for a in acc if a % 4 == 0],
                travel=trav, turn=0.0, contacts=con, space=round(reach + 0.01, 3),
                source=c.source, credit=credit_for(c.source, cfg["name"]),
                src_bpm=round(bpm, 1), src_start_s=round(float(beats[k0]), 3),
                licence=("CC BY-NC 4.0" if c.source.startswith("bandai:") else
                         "CC BY 4.0" if c.source.startswith("aist:") else "CMU free use"),
                hip_height=round(float(rest.head["hips"][2]), 4),
                travel_rel=[round(t / float(rest.head["hips"][2]), 3) for t in trav],
                space_rel=round((reach + 0.01) / float(rest.head["hips"][2]), 2))
    meta.update(cfg["meta"])
    meta["role"] = cfg.get("role", "texture")  # background/texture grooves (choreo weights them low)
    meta["energy"] = cfg["meta"]["energy"]
    return r, meta


def bake(arm, rest, name, r):
    Dt, hips = r["D"], r["hips"]
    nf = len(hips)
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    slot = act.slots.new(id_type="OBJECT", name=arm.name)
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    arm.animation_data.action_slot = slot
    I = np.tile(np.eye(3), (nf, 1, 1))
    full = {}
    for n in rest.order:
        p = rest.parent[n]
        full[n] = Dt.get(n, full[p] if p else I)
    frames = list(range(nf + 1))  # last frame == first (seamless loop)
    for n in rest.order:
        if n == "root" or n.startswith(KEY_SKIP):
            continue
        p = rest.parent[n]
        loc = np.swapaxes(full[p], -1, -2) @ full[n]
        R = rest.R[n]
        basis = R.T[None] @ loc @ R[None]
        q = L.qcontinuous(L.m2q(basis), 0)
        q = np.concatenate([q, q[:1] * np.sign(np.sum(q[:1] * q[-1:]))], 0)
        pb = arm.pose.bones[n]
        pb.rotation_mode = "QUATERNION"
        dp = f'pose.bones["{n}"].rotation_quaternion'
        for ch in range(4):
            fc = act.fcurve_ensure_for_datablock(arm, dp, index=ch, group_name=n)
            fc.keyframe_points.add(len(frames))
            co = np.empty(2 * len(frames))
            co[0::2] = frames
            co[1::2] = q[:, ch]
            fc.keyframe_points.foreach_set("co", co.tolist())
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
            fc.update()
    hl = (hips - rest.head["hips"]) @ rest.R["hips"]  # = R^T @ delta
    hl = np.concatenate([hl, hl[:1]], 0)
    dp = 'pose.bones["hips"].location'
    for ch in range(3):
        fc = act.fcurve_ensure_for_datablock(arm, dp, index=ch, group_name="hips")
        fc.keyframe_points.add(len(frames))
        co = np.empty(2 * len(frames))
        co[0::2] = frames
        co[1::2] = hl[:, ch]
        fc.keyframe_points.foreach_set("co", co.tolist())
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        fc.update()
    act.frame_range = (0, nf)
    act.use_frame_range = True
    act.use_cyclic = True
    tr = arm.animation_data.nla_tracks.new()
    tr.name = name
    st = tr.strips.new(name, 0, act)
    st.action_slot = slot
    arm.animation_data.action = None
    return act


def sample_base_paws(path, clip="dance_rear_base"):
    """armature-space paw (hand head) positions at frame 0 of the moves unit's reared base clip"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        bpy.ops.import_scene.gltf(filepath=path)
    except Exception as e:  # noqa: BLE001 (e.g. meshopt-compressed: fall back to our own paw spot)
        print("could not sample", path, e)
        return None
    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    act = bpy.data.actions.get(clip)
    if not arm or not act:
        return None
    arm.animation_data_create()
    for tr in arm.animation_data.nla_tracks:
        tr.mute = True
    arm.animation_data.action = act
    if act.slots:
        arm.animation_data.action_slot = act.slots[0]
    bpy.context.scene.frame_set(0)
    out = {n: list(arm.matrix_world @ arm.pose.bones[n].head) for n in ("hand.L", "hand.R")}
    print("base paws from", clip, out)
    return out


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rat", default="assets/build/rat.glb")
    ap.add_argument("--src", default="assets/src/mocap")
    ap.add_argument("--out", default="assets/models/dance_parts/mocap.glb")
    ap.add_argument("--only", default="")
    ap.add_argument("--base", default="", help="glb whose dance_meta has dance_rear_base.rear_base (moves.glb)")
    ap.add_argument("--meta-out", default="assets/build/mocap_meta.json")
    ap.add_argument("--blend-out", default="assets/build/mocap.blend")
    a = ap.parse_args(argv)
    paws = sample_base_paws(os.path.abspath(a.base)) if a.base else None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(a.rat))
    sc = bpy.context.scene
    sc.render.fps, sc.render.fps_base = L.FPS, 1.0  # the exporter maps frames -> seconds with this
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    # rest data straight from the imported armature
    restd = {}
    for b in arm.data.bones:
        restd[b.name] = dict(parent=b.parent.name if b.parent else None, head=list(b.head_local),
                             tail=list(b.tail_local), q=list(b.matrix_local.to_quaternion()))
    os.makedirs(os.path.dirname(os.path.abspath(a.meta_out)), exist_ok=True)
    rest_json = os.path.join(os.path.dirname(os.path.abspath(a.meta_out)), "rat_rest.json")
    json.dump(restd, open(rest_json, "w"))
    rest = L.RatRest(rest_json)
    global BASE, TAIL_BASE0
    BASE = None
    if a.base:
        m = L.glb_extras(os.path.abspath(a.base)) or {}
        rb = (m.get("dance_rear_base") or {}).get("rear_base")
        if rb:
            # torso from the moves unit; hind-leg plants and paws solved on this rig
            BASE = L.rear_base_quad(rest, rb=rb, paws=paws)
            TAIL_BASE0 = -sum(v[0] for k, v in rb["D"].items() if k == "hips")
            print("reared base: moves unit dance_rear_base from", a.base)
    if BASE is None:
        quad = abs(np.dot(rest.dir("spine_01"), [0, 0, 1.0])) < 0.5  # spine runs along the body
        # placeholder until the moves unit's dance_rear_base exists
        BASE = L.rear_base_quad(rest) if quad else L.rear_base_proxy(rest)
        print("reared base:", "quadruped contract (62 deg)" if quad else "biped proxy")
    only = set(x for x in a.only.split(",") if x)
    metas = {}
    for cfg in CLIPS:
        if only and cfg["name"] not in only:
            continue
        if not cfg.get("enabled", True):
            continue
        r, meta = analyse(cfg, rest, a.src)
        bake(arm, rest, cfg["name"], r)
        metas[cfg["name"]] = meta
    json.dump(metas, open(a.meta_out, "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend_out))
    # export: skeleton only + clips + meta
    for o in list(bpy.data.objects):
        if o is not arm:
            bpy.data.objects.remove(o, do_unlink=True)
    arm.name = "mocap"
    arm["dance_meta"] = json.dumps(metas, separators=(",", ":"))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    raw = os.path.abspath(a.meta_out).replace("mocap_meta.json", "mocap_raw.glb")
    bpy.ops.export_scene.gltf(filepath=raw, export_format="GLB", use_selection=False,
                              export_animations=True, export_animation_mode="NLA_TRACKS",
                              export_extras=True, export_force_sampling=False, export_frame_step=1,
                              export_optimize_animation_size=True, export_def_bones=False,
                              export_anim_single_armature=True, export_reset_pose_bones=True,
                              export_skins=True, export_morph=False, export_apply=False)
    nch = L.prune_glb(raw, os.path.abspath(a.out))  # drop channels that never leave rest
    durs = L.glb_durations(os.path.abspath(a.out))
    for name, m in metas.items():
        want = m["beats"] * 60.0 / L.BPM
        assert abs(durs[name] - want) <= 1.0 / L.FPS + 1e-4, f"{name}: {durs[name]:.4f}s != {want:.4f}s"
    print("wrote", a.out, nch, "channels", list(metas), "durations ok")


if __name__ == "__main__":
    main()
