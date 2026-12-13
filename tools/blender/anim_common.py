"""Shared helpers for clip modules (animation track). Import with `from anim_common import *`.

Mirroring helpers, the footstep generator, common poses, and the shared Clip/Curve API from
anim_lib. Clip modules are tools/blender/anim_clips_<unit>.py, each exporting CLIPS = [fn, ...];
tools/blender/anim_build.py bakes every module into assets/models/rat_anims.glb.
"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim_lib as L
from anim_lib import Clip, Curve
from mathutils import Vector

# ---------------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------------
def MX(v):
    """mirror a position/pole across X"""
    return (-v[0],) + tuple(v[1:])


def ME(v):
    """mirror a D-space euler across X"""
    return (v[0], -v[1], -v[2])


def MF(v):
    """mirror a foot tuple (x,y,z,yaw,roll,toe)"""
    v = tuple(v) + (0,) * (6 - len(v))
    return (-v[0], v[1], v[2], -v[3], v[4], v[5])


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


# wrist offsets in chest space (from the rest hand head) for common arm poses, left side
def footsteps(c, N, vfn, plan, init, loop, yaw=6, width=0.0, heel=-12, toeoff=32):
    dt = 0.25
    start = -N if loop else 0
    out = {}
    for side, steps in plan.items():
        sg = 1 if side == "L" else -1
        sts = []
        for st in steps:
            st = tuple(st) + (2.0,) * (5 - len(st))
            sts.append(st)
            if loop:
                sts.append((st[0] - N, st[1] - N) + st[2:])
                sts.append((st[0] + N, st[1] + N) + st[2:])
        sts.sort()
        y = init[side]
        y_lift = y
        samples = []
        f = start
        cur = None
        while f <= N + 1e-6:
            sw = next((st for st in sts if st[0] <= f < st[1]), None)
            if sw is not None:
                if cur is not sw:
                    cur, y_lift = sw, y
                lift, land, ly, h, pw = sw
                u = (f - lift) / (land - lift)
                e = u ** pw / (u ** pw + (1 - u) ** pw) if 0 < u < 1 else u  # biased smoothstep
                y = y_lift + (ly - y_lift) * e
                z = h * math.sin(math.pi * min(1.0, u ** 0.85)) * (1 - 0.15 * u)
                roll = toeoff * (1 - u) ** 2 + (heel * 0.9) * u ** 3 - 8 * math.sin(math.pi * u) * 0
                toe = -10 * (1 - u) ** 3 + 14 * math.sin(math.pi * u) + 4 * u ** 3
            else:
                cur = None
                y += vfn(f) * dt
                z = 0.0
                # roll: heel strike settling just after a landing, heel-off before a lift
                last = max((st[1] for st in sts if st[1] <= f), default=-99)
                nxt = min((st[0] for st in sts if st[0] > f), default=99)
                roll, toe = 0.0, 0.0
                if f - last < 3:
                    k = (f - last) / 3
                    roll = heel * (1 - k) ** 2
                    toe = 6 * (1 - k)
                if nxt - f < 5:
                    k = 1 - (nxt - f) / 5
                    roll = toeoff * k * k
                    toe = -10 * k
            if f >= 0:
                samples.append((y, z, roll, toe))
            f += dt
        out[side] = samples
    for side, smp in out.items():
        sg = 1 if side == "L" else -1

        def foot(fr, smp=smp, sg=sg):
            if loop:
                fr = fr % N
            i = max(0.0, min(fr / dt, len(smp) - 1.001))
            k = int(i)
            a = i - k
            A, B = smp[k], smp[min(k + 1, len(smp) - 1)]
            y, z, r, t = (A[j] + (B[j] - A[j]) * a for j in range(4))
            return (sg * width, y, z, yaw * sg, r, t)

        c.fn(f"foot.{side}", foot)
    c.extras["rootSpeedCurve"] = [round(vfn(f) * L.FPS, 5) for f in range(0, N + 1)]



# ---------------------------------------------------------------------------------
# Shared poses (rest-relative offsets; the real rig's hand head rests at x=±0.0545, z=0.095)
# ---------------------------------------------------------------------------------
ARM_HANG = (-0.0325, -0.006, -0.032)  # wrist offset from the rest hand head (chest space), left
HAND_HANG = (0, 80, 0)
ELBOW_BACK = (0.5, 1.0, -0.4)
CROUCH = -0.004  # relaxed knees (the rest pose is near straight)
FAST, EASE, HIT, LIN = "fast", "ease", "hit", "lin"


def base_body(c):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "chest", "R": "chest"}


def tool_from_dir(pos, d, hint):
    import anim_lib as AL
    from mathutils import Vector as V

    F = AL.frame_from(V(d), V(hint))
    F0 = AL.frame_from(V((0, -1, 0)), V((0, 0, 1)))
    q = (F @ F0.transposed()).to_quaternion()
    e = q.to_euler("XYZ")
    return tuple(pos) + tuple(math.degrees(a) for a in e)




def W_of(side, p):
    """root-space wrist position -> offset from that side's rest hand head (real rig:
    hand head rests at x=±0.0545, z=0.095)"""
    rest = Vector((0.0545 if side == "L" else -0.0545, 0.002, 0.095))
    return tuple(Vector(p) - rest)
