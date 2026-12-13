"""Shared §20b posture helpers for station clips (lead-owned; hoisted from anim_clips_eggs.py).

Body (reared/fours posture from acting parameters), paws (IK wrist targets from palm contacts),
ears, setup, twitch, tail_aims, Q_tool. Everything is measured from anim_lib.CURRENT_REST, so it
survives character rig changes. Import from here, not from another unit's clip module.
"""

import math
from mathutils import Vector
import anim_lib as L
from anim_common import FAST, EASE, HIT
import anim_clips_quad as Q

PAW_PROP = 0.004       # wrist -> palm contact allowance

def R_():
    R = L.CURRENT_REST
    assert R is not None, "anim_clips_eggs needs anim_lib.CURRENT_REST (run via anim_build.py)"
    return R


def _dir_up(lean, yaw=0.0, side=0.0):
    """up-ish unit direction leaning `lean` deg forward, turned `yaw` deg left, side-bent `side` deg left"""
    a, s = math.radians(lean), math.radians(side)
    v = Vector((math.sin(s), -math.sin(a) * math.cos(s), math.cos(a) * math.cos(s)))
    return tuple(L.E(0, 0, yaw) @ v)


def _dir_fwd(pitch, yaw=0.0):
    """forward-ish direction pitched `pitch` deg up (negative = down), turned `yaw` deg left"""
    a = math.radians(pitch)
    return tuple(L.E(0, 0, yaw) @ Vector((0, -math.cos(a), math.sin(a))))


def _euler_to(rest_vec, want):
    q = Vector(rest_vec).normalized().rotation_difference(Vector(want).normalized())
    return tuple(math.degrees(x) for x in q.to_euler("XYZ"))


TAIL_N = 14


def tail_aims(R, base=(0.0, 0.8, -0.6), sway=0.0, lift=0.0, curl=0.0):
    """aims for every tail bone: from `base` the tail flattens onto the counter and runs back;
    sway (+ = the rat's left) bends it progressively, lift raises the mid tail, curl hooks the tip.
    (rig.js drapes it on the counter at runtime; these are the clip's intent)"""
    out = {}
    names = [f"tail_{i:02d}" for i in range(1, TAIL_N + 1) if R.has(f"tail_{i:02d}")]
    n = max(len(names), 1)
    b = Vector(base).normalized()
    for i, nm in enumerate(names):
        k = i / max(n - 1, 1)
        d = b.lerp(Vector((0, 1, 0)), min(1.0, k * 2.2))
        d.z += lift * math.sin(math.pi * min(1.0, k * 1.4))
        d.x += sway * (0.25 + 1.4 * k) + curl * max(0.0, k - 0.6) * 2.5
        out["aim." + nm] = tuple(d.normalized())
    return out


class Body:
    """Reared/fours posture from a few acting parameters (all measured from the rig)."""

    def __init__(self):
        R = self.R = R_()
        self.m = Q.measure(R)
        self.hips_rest = R.head("spine_01") - R.head("hips")
        self.hz_rear = self.m["ankle_z"] + 0.42 * self.m["hind_len"] - self.m["hip_z"]
        self.fours = Q.fours_keys(R, self.m)
        self.rear_feet = {}
        for s, sg in (("L", 1), ("R", -1)):
            ax = R.head(f"foot.{s}")
            self.rear_feet[s] = (sg * self.m["hip_w"] * 0.85 - ax.x, -0.022 - ax.y + 0.006, 0.0, sg * -14.0, 0.0, 0.0)

    def rear(self, lean=12.0, curl=0.0, yaw=0.0, side=0.0, pelvis=None, dy=0.0, dz=0.0, dx=0.0,
             neck=None, head=-8.0, head_yaw=0.0, head_roll=0.0, tail=None, feet=None):
        """lean: spine forward of vertical; curl: extra per segment (rounds the back);
        yaw/side: twist and side-bend of the trunk (deg, + left); head: muzzle pitch (deg up).
        head_roll only nudges the muzzle sideways (minimal-arc aims cannot roll); for a true head
        roll key the head bone's FK euler on top. feet: {s: (heel roll, toe[, lift z])}."""
        R = self.R
        out = {"hips.loc": (dx, 0.006 + dy, self.hz_rear + dz)}
        pv = lean - 10 if pelvis is None else pelvis
        out["hips"] = _euler_to(self.hips_rest, _dir_up(pv, yaw * 0.3, side * 0.5))
        for i, b in enumerate(("spine_01", "spine_02", "chest")):
            out["aim." + b] = _dir_up(lean + curl * (i + 1), yaw * (0.5 + 0.25 * i), side * (0.7 + 0.15 * i))
        out["aim.neck"] = _dir_up((lean + 22 if neck is None else neck), yaw, side)
        hd = Vector(_dir_fwd(head, yaw + head_yaw))
        if head_roll:
            hd.x += math.sin(math.radians(head_roll)) * 0.25
        out["aim.head"] = tuple(hd.normalized())
        out.update(tail_aims(R, **(tail or {})))
        for s, sg in (("L", 1), ("R", -1)):
            f = tuple((feet or {}).get(s, (0, 0))) + (0.0,)  # (heel roll, toe[, lift z])
            fb = self.rear_feet[s]
            out[f"foot.{s}"] = (fb[0], fb[1], fb[2] + f[2], fb[3], f[0], f[1])
            out[f"knee.{s}"] = (0.5 * sg, -1, 0.5)
        return out

    def four(self):
        out = dict(self.fours)
        out.pop("tail", None)
        out.pop("aim.hips", None)
        out.update(tail_aims(self.R, base=(0, 0.95, -0.15)))
        return out


def paws(R, R_tgt, L_tgt, hand_R=(-60, 0, 90), hand_L=(-60, 0, -90), elbow=(0.6, 0.3, -1.0)):
    """IK channels: wrist targets (root space) from palm contact points."""
    out = {}
    for s, t, hnd, sg in (("R", R_tgt, hand_R, -1), ("L", L_tgt, hand_L, 1)):
        w = Vector(t) + Vector((0, 0.002, PAW_PROP))
        out[f"arm.{s}"] = tuple(w - R.head(f"hand.{s}"))
        out[f"hand.{s}"] = hnd
        out[f"elbow.{s}"] = (elbow[0] * sg, elbow[1], elbow[2])
    return out


def ears(c, keys, lag=(1.5, 2.5)):
    """keys: (frame, (L_fwd, L_out), (R_fwd, R_out), mode). D-space: +x tips forward, z splays."""
    c.poses([(k[0], {"ear_01.L": (k[1][0], 0, -k[1][1]), "ear_01.R": (k[2][0], 0, k[2][1]), "ear_02.L": (k[1][0] * 0.6, 0, 0), "ear_02.R": (k[2][0] * 0.6, 0, 0)}, k[3] if len(k) > 3 else "auto") for k in keys])
    c.lags.update({"ear_01.L": lag[0], "ear_01.R": lag[1], "ear_02.L": lag[0] + 1, "ear_02.R": lag[1] + 1})


def setup(c, posture):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    c.extras["posture"] = posture


def twitch(c, frames, amt=0.9):
    """nose twitches (face.nose_twitch + nose bone), quick on/off"""
    keys = [(0, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)})]
    for f in frames:
        keys += [(f - 1, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)}), (f + 1, {"face.nose_twitch": amt, "nose": (8, 0, 0)}, FAST), (f + 3, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)})]
    c.poses(keys)


# =========================================================================================
# crack_lead / crack_partner (one-shot, 96 f). Egg on its side, long axis across the rats (blunt
# end to the lead's left, toward the partner). The lead grabs the pointed (right) end with both
# paws, the partner the blunt end.


def Q_tool(pos, d):
    """tool channel tuple (pos + euler) with the tool's +Y (tip direction) along d"""
    F = L.frame_from(Vector(d), Vector((0, 0, 1)))
    F0 = L.frame_from(Vector((0, -1, 0)), Vector((0, 0, 1)))
    q = (F @ F0.transposed()).to_quaternion()
    return tuple(pos) + tuple(math.degrees(a) for a in q.to_euler("XYZ"))


