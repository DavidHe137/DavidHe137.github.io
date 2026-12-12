"""Authors every clip in SPEC §9 and exports assets/models/rat_anims.glb.

    blender -b --factory-startup -P tools/blender/anim_clips.py -- \
        [--rig assets/models/rat.glb | assets/build/anim_proxy.blend] \
        [--out assets/models/rat_anims.glb] [--meta assets/build/rat_anims_meta.json]

Clips are written as key poses (strong extremes, breakdowns, eased spacing) on a small
control rig — FK spine/head, IK legs with heel/ball roll, IK arms in chest or root space,
a tool frame for two-handed grips — then solved per frame and baked to bone quaternions.
Overlap comes from per-channel lags (head trails chest, arms trail body, tail ripples).

Per-clip metadata (events such as knife contact / leaf release, face curves, root speed
for in-place locomotion, prop grip info) is stored in the armature node's glTF extras
under `anim_meta` and read by src/characters/rig.js + director.js.
"""

import sys, os, json, math
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim_lib as L
from anim_lib import Clip, Curve

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
args = dict(zip(argv[::2], argv[1::2]))
RIG = args.get("--rig", "assets/models/rat.glb")  # character rig, or assets/build/anim_proxy.blend
OUT = args.get("--out", "assets/models/rat_anims.glb")
ONLY = args.get("--only")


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


# ---------------------------------------------------------------------------------
# idle: contrapposto — weight on the left leg, right knee soft and heel up, right hand
# fiddling at the belly fur, left arm hanging. Irregular beats: an ear twitch, a whisker
# sniff, a weight check onto the right foot and back, a glance down at the hand.
# ---------------------------------------------------------------------------------
def clip_idle():
    N = 132
    c = Clip("idle", N)
    base_body(c)
    W = {"hips.loc": (0.0042, 0.0005, CROUCH - 0.0004), "hips": (4, -4.5, 5), "spine_01": (2, 2, -2), "spine_02": (1, 2.5, -2), "chest": (0, 2, -3), "neck": (-5, -1, 0), "head": (-3, -4, 4)}
    c.poses(
        [
            (0, W, EASE),
            (18, {"head": (-1, -5, 6)}, EASE),
            (30, {"head": (0, -3, 2), "neck": (-3, 0, 0)}, EASE),  # glance down at the fiddling hand
            (44, {"hips.loc": (0.0036, 0.0005, CROUCH - 0.0002), "head": (4, -2, -3), "neck": (-2, 0, -2)}, EASE),
            (58, {"hips.loc": (-0.0030, 0.0002, CROUCH - 0.0010), "hips": (4, 3.5, -4), "spine_01": (2, -1.5, 2), "spine_02": (1, -2, 2), "chest": (0, -2, 3), "head": (-4, 3, -6), "neck": (-5, 0, -1)}, FAST),
            (62, {"hips.loc": (-0.0034, 0.0002, CROUCH - 0.0014)}, EASE),  # settle onto the right leg
            (80, {"hips.loc": (-0.0028, 0.0002, CROUCH - 0.0008), "head": (-6, 4, -8)}, EASE),
            (92, {"head": (-3, 1, 2), "neck": (-4, 0, 1)}, FAST),
            (98, W, EASE),
            (116, {"head": (-4, -5, 6)}, EASE),
        ]
    )
    c.lags.update({"head": 2, "neck": 1.5, "chest": 1})
    fL = (0.002, -0.002, 0, 9, 0, 0)
    fR = MF((0.001, -0.009, 0, 14, 9, -4))
    fR2 = MF((0.001, -0.009, 0, 14, 0, 0))
    fL2 = (0.002, -0.002, 0, 9, 6, -3)
    c.poses([(0, {"foot.L": fL, "foot.R": fR}, EASE), (52, {"foot.L": fL, "foot.R": fR}, EASE), (58, {"foot.L": fL2, "foot.R": fR2}, FAST), (92, {"foot.L": fL2, "foot.R": fR2}, EASE), (98, {"foot.L": fL, "foot.R": fR}, EASE)])
    belly = MX((-0.040, -0.024, -0.024))
    c.poses(
        [
            (0, {"arm.R": belly, "hand.R": ME((10, 60, -70)), "curl.R": (20, 50, 60, 70), "arm.L": add(ARM_HANG, (0.002, -0.002, 0.003)), "hand.L": (0, 78, -8), "curl.L": (30, 40, 45, 55)}, EASE),
            (10, {"curl.R": (55, 30, 55, 70)}, FAST),
            (14, {"curl.R": (20, 55, 40, 70), "arm.R": add(belly, (0.0, -0.001, 0.002))}, FAST),
            (19, {"curl.R": (50, 25, 55, 70)}, FAST),
            (26, {"curl.R": (25, 50, 60, 72), "arm.R": belly}, EASE),
            (58, {"arm.L": add(ARM_HANG, (0.004, 0.001, 0.004)), "hand.L": (-8, 76, -4)}, EASE),
            (70, {"curl.R": (30, 45, 55, 65)}, EASE),
            (98, {"arm.L": add(ARM_HANG, (0.002, -0.002, 0.003)), "hand.L": (0, 78, -8)}, EASE),
            (110, {"curl.R": (55, 30, 55, 70)}, FAST),
            (115, {"curl.R": (20, 50, 60, 70)}, EASE),
        ]
    )
    c.poses([(0, {"elbow.L": ELBOW_BACK, "elbow.R": (-0.8, 0.6, -0.6)})])
    c.lags.update({"arm.L": 4})
    c.poses(
        [
            (0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0), "ear_02.R": (0, 0, 0)}),
            (36, {"ear_01.R": (0, 0, 0), "ear_02.R": (0, 0, 0)}),
            (38, {"ear_01.R": (-14, 0, -6), "ear_02.R": (-10, 0, 0)}, FAST),
            (41, {"ear_01.R": (4, 0, 2), "ear_02.R": (6, 0, 0)}, FAST),
            (46, {"ear_01.R": (0, 0, 0), "ear_02.R": (0, 0, 0)}, EASE),
            (60, {"ear_01.L": (-6, 0, 4)}, EASE),
            (100, {"ear_01.L": (0, 0, 0)}, EASE),
        ]
    )
    w0 = {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0), "nose": (0, 0, 0)}
    tw = lambda a: {"whiskers.L": (-a, 0, a * 0.5), "whiskers.R": (-a, 0, -a * 0.5), "nose": (-a * 0.7, 0, 0)}
    c.poses([(0, w0, EASE), (70, w0), (72, tw(10), FAST), (74, w0), (76, tw(12), FAST), (79, w0, EASE)])
    c.poses([(0, {"face.sniff": 0.0, "face.smile": 0.15}), (70, {"face.sniff": 0.0}), (72, {"face.sniff": 0.9}, FAST), (74, {"face.sniff": 0.2}), (76, {"face.sniff": 0.9}, FAST), (80, {"face.sniff": 0.0, "face.smile": 0.25}), (120, {"face.smile": 0.15})])
    c.poses([(0, {"tail": (-6, 8, 10, 16, 6, 30)}, EASE), (40, {"tail": (-6, 10, 10, 18, 22, 60)}, EASE), (60, {"tail": (-6, -6, 10, -12, 6, -20)}, EASE), (100, {"tail": (-6, 6, 10, 14, 14, 40)}, EASE)])
    c.tail_lag = 3
    return c


# ---------------------------------------------------------------------------------
# idle_breathe: a different, calmer stance (hands clasped behind the back, chest proud)
# whose motion is the breath: quick inhale lifting chest + shoulders, slow exhale, pause;
# three irregular cycles.
# ---------------------------------------------------------------------------------
def clip_idle_breathe():
    N = 141
    c = Clip("idle_breathe", N)
    base_body(c)
    kh, kc, ks, kn, kar = [], [], [], [], []
    t = 0
    for inh, exh, pause, d in ((11, 22, 8, 1.0), (10, 26, 13, 0.8), (13, 20, 18, 1.9)):
        kh += [(t, (0.001, 0.001, CROUCH), EASE), (t + inh, (0.001, 0.0018 * d, CROUCH + 0.0012 * d), EASE), (t + inh + exh, (0.001, 0.0, CROUCH - 0.0003), EASE)]
        kc += [(t, (-2, 0.5, 0), EASE), (t + inh, (-2 - 8 * d, 0.5, 0), EASE), (t + inh + exh, (-1.2, 0.5, 0), EASE)]
        ks += [(t, (0, 0, 0), EASE), (t + inh, (0, -9 * d, 0), EASE), (t + inh + exh, (0, 0, 0), EASE)]
        kn += [(t, (-6, 0, 0), EASE), (t + inh, (-4 + 1.5 * d, 0, 0), EASE), (t + inh + exh, (-6.5, 0, 0), EASE)]
        t += inh + exh + pause
    assert t == N, t
    c.key("hips.loc", kh)
    c.key("chest", kc)
    c.key("shoulder.L", ks)
    c.key("shoulder.R", [(f, ME(v), m) for f, v, m in ks])
    c.key("neck", kn)
    c.lags.update({"neck": 2})
    c.poses([(0, {"hips": (-2, 3, 4), "spine_01": (-2, -1, -1), "spine_02": (-1, -1, -1), "head": (2, 6, -6)}, EASE), (64, {"head": (1, 2, 5)}, EASE), (110, {"head": (3, 5, -2)}, EASE)])
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (30, {"ear_01.L": (0, 0, 0)}), (32, {"ear_01.L": (-12, 0, 6)}, FAST), (36, {"ear_01.L": (0, 0, 0)}, EASE), (90, {"ear_01.R": (0, 0, 0)}), (93, {"ear_01.R": (10, 0, -8)}, FAST), (100, {"ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"head": 3})
    belly = (-0.042, -0.026, -0.022)
    c.poses([(0, {"arm.L": belly, "arm.R": MX(add(ARM_HANG, (0.004, 0.003, -0.002))), "hand.L": (10, 60, -70), "hand.R": ME((0, 82, 6)), "curl.L": (20, 30, 40, 50), "curl.R": (40, 45, 50, 55), "elbow.L": (0.8, 0.6, -0.6), "elbow.R": MX(ELBOW_BACK)}),
             (40, {"curl.L": (30, 20, 45, 55)}, EASE), (80, {"curl.L": (20, 30, 40, 50)}, EASE)])
    c.lags.update({"arm.L": 2, "arm.R": 4})
    c.poses([(0, {"foot.L": (-0.001, 0.003, 0, 6, 0, 0), "foot.R": MF((0.004, -0.008, 0, 22, 0, 0))})])
    c.poses([(0, {"tail": (-6, 4, 10, 12, 8, 20)}, EASE), (70, {"tail": (-6, -2, 10, -6, 10, -14)}, EASE)])
    c.tail_lag = 4
    c.poses([(0, {"face.smile": 0.3, "face.brow_up": 0.1}), (60, {"face.smile": 0.4}), (110, {"face.smile": 0.3})])
    return c


# ---------------------------------------------------------------------------------
# walk: 20-frame cycle, 9 cm stride (0.135 m/s), forward lean, heel-toe roll, pelvis
# shift over the stance foot with the free hip dropping, counter-rotating chest, opposing
# arm swing, head low just after contact and high at passing (lagging the hips).
# ---------------------------------------------------------------------------------
def clip_walk():
    N = 20
    c = Clip("walk", N)
    base_body(c)
    S = 0.09
    v = S / N
    half = v * 12 / 2
    footsteps(c, N, lambda f: v, {"L": [(12, 20, -half, 0.012, 2.0)], "R": [(2, 10, -half, 0.012, 2.0)]}, {"L": -half, "R": -half + 10 * v}, True, yaw=7, width=0.001, heel=-14, toeoff=34)
    c.extras["rootSpeed"] = v * L.FPS
    d = CROUCH - 0.002
    c.poses(
        [
            (0, {"hips.loc": (0.0010, 0, d - 0.0012), "hips": (12, 0, -10)}),
            (2.5, {"hips.loc": (0.0030, 0, d - 0.0062)}, EASE),
            (5, {"hips.loc": (0.0064, 0, d + 0.0004), "hips": (12, -7, 0)}),
            (7.5, {"hips.loc": (0.0034, 0, d + 0.0026)}, EASE),
            (10, {"hips.loc": (-0.0010, 0, d - 0.0012), "hips": (12, 0, 10)}),
            (12.5, {"hips.loc": (-0.0030, 0, d - 0.0062)}, EASE),
            (15, {"hips.loc": (-0.0064, 0, d + 0.0004), "hips": (12, 7, 0)}),
            (17.5, {"hips.loc": (-0.0034, 0, d + 0.0026)}, EASE),
        ]
    )
    c.poses(
        [
            (0, {"spine_01": (1, 2, 5), "spine_02": (1, 2, 5), "chest": (-5, 3, 7), "neck": (-2, 0, -4), "head": (-8, -2, -3)}),
            (3, {"spine_01": (4, 0, 3), "chest": (4, 1, 5), "neck": (-2, 0, -3), "head": (-6, 0, -2)}),
            (5, {"spine_01": (1, -2, 0), "spine_02": (1, -2, 0), "chest": (-6, -3, 0), "neck": (-3, 0, 0), "head": (-9, 2, 0)}),
            (10, {"spine_01": (1, -2, -5), "spine_02": (1, -2, -5), "chest": (-5, -3, -7), "neck": (-2, 0, 4), "head": (-8, 2, 3)}),
            (13, {"spine_01": (4, 0, -3), "chest": (4, -1, -5), "neck": (-2, 0, 3), "head": (-6, 0, 2)}),
            (15, {"spine_01": (1, 2, 0), "spine_02": (1, 2, 0), "chest": (-6, 3, 0), "neck": (-3, 0, 0), "head": (-9, -2, 0)}),
        ]
    )
    c.lags.update({"head": 1.5, "neck": 1.0, "chest": 0.5})
    fwd, back = (0.013, -0.020, 0.012), (0.011, 0.016, 0.005)
    c.poses(
        [
            (0, {"arm.L": add(ARM_HANG, back), "arm.R": MX(add(ARM_HANG, fwd)), "hand.L": (-20, 78, 0), "hand.R": ME((30, 65, 0))}),
            (5, {"arm.L": add(ARM_HANG, (0.002, 0, 0.001)), "arm.R": MX(add(ARM_HANG, (0.002, 0, 0.001)))}),
            (10, {"arm.L": add(ARM_HANG, fwd), "arm.R": MX(add(ARM_HANG, back)), "hand.L": (30, 65, 0), "hand.R": ME((-20, 78, 0))}),
            (15, {"arm.L": add(ARM_HANG, (0.002, 0, 0.001)), "arm.R": MX(add(ARM_HANG, (0.002, 0, 0.001)))}),
        ]
    )
    c.poses([(0, {"curl.L": (45, 50, 55, 60), "curl.R": (40, 50, 55, 62), "elbow.L": (0.4, 1.0, -0.3), "elbow.R": (-0.4, 1.0, -0.3)})])
    c.lags.update({"arm.L": 2, "arm.R": 2, "hand.L": 3, "hand.R": 3})
    c.poses([(0, {"tail": (-4, 10, 8, 18, 10, 26)}), (10, {"tail": (-4, -10, 8, -18, 10, -26)})])
    c.tail_lag = 1.8
    c.poses([(0, {"ear_01.L": (6, 0, 0), "ear_01.R": (5, 0, 0)}), (3, {"ear_01.L": (-6, 0, 0), "ear_01.R": (-7, 0, 0)}), (10, {"ear_01.L": (5, 0, 0), "ear_01.R": (6, 0, 0)}), (13, {"ear_01.L": (-7, 0, 0), "ear_01.R": (-6, 0, 0)})])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 2.5})
    c.poses([(0, {"face.smile": 0.3}), (10, {"face.smile": 0.35})])
    return c


# ---------------------------------------------------------------------------------
# chop: the knife (props dyn_knife: tip 0.19 m ahead of the grip, edge 0.018 below the
# handle) held on its handle in both hands. Contact → settle with the blade pinned on the
# board → small press (anticipation) → lift on an arc to a two-handed "hasso" over the
# right shoulder, trunk arched back, weight on the right foot → cock → 3-frame strike that
# stops dead on the board (broken tangent) while the trunk, head, ears and tail carry on.
# Root = counter top; board top BT; zucchini centre CUT_FWD ahead.
# ---------------------------------------------------------------------------------
BT = 0.042
KNIFE_DROP = 0.018
CUT_FWD = 0.17


def clip_chop():
    N = 34
    c = Clip("chop", N)
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.grips = {"R": dict(offset=(0, 0, 0), roll=-90), "L": dict(offset=(0, 0.024, 0), roll=90)}
    c.tool_side, c.tool_name = "R", "knife"
    Z = BT + KNIFE_DROP
    G = 0.05  # grip ahead of the root at contact
    C = (0.0, -G, Z, 0, 0, 0)
    c.poses(
        [
            (0, {"tool": (C, HIT)}),
            (3, {"tool": (0.0, -G - 0.0008, Z - 0.0003, 0.8, 0, 0)}),
            (7, {"tool": (0.0, -G, Z, 0, 0, 0)}, EASE),
            (10, {"tool": (0.0, -G + 0.001, Z - 0.0006, 1.5, 0, 0)}, EASE),
            (15, {"tool": (-0.016, -G + 0.012, Z + 0.018, -30, -14, -10)}),
            (20, {"tool": (-0.048, -G + 0.034, Z + 0.030, -64, -56, -22)}),
            (24, {"tool": (-0.058, -G + 0.042, Z + 0.034, -80, -70, -26)}, EASE),
            (28, {"tool": (-0.061, -G + 0.046, Z + 0.036, -88, -74, -27)}, EASE),
            (31, {"tool": (-0.020, -G + 0.010, Z + 0.024, -38, -26, -8)}, FAST),
        ]
    )
    c.poses(
        [
            (0, {"hips.loc": (0.0008, 0.004, -0.0095), "hips": (16, 0, 2), "spine_01": (7, 0, 1), "spine_02": (6, 0, 1), "chest": (5, 0, 1), "neck": (-16, 0, 0), "head": (-20, 0, 0)}, HIT),
            (2, {"hips.loc": (0.0008, 0.0045, -0.0135), "spine_01": (10, 0, 1), "spine_02": (9, 0, 1), "chest": (9, 0, 1), "neck": (-9, 0, 0), "head": (-9, 1, 0)}),
            (5, {"hips.loc": (0.0008, 0.0042, -0.0112), "chest": (6, 0, 1), "head": (-15, 0, 0)}),
            (7, {"hips.loc": (0.0008, 0.004, -0.0104), "hips": (15, 0, 2), "spine_01": (7, 0, 1), "spine_02": (6, 0, 1), "chest": (5, 0, 1), "neck": (-17, 0, -2), "head": (-22, -3, -6)}, EASE),
            (10, {"hips.loc": (0.0008, 0.0042, -0.0112), "chest": (6, 0, 1)}, EASE),
            (15, {"hips.loc": (-0.0008, 0.0025, -0.0065), "hips": (8, -2, -4), "spine_01": (2, -1, -3), "spine_02": (1, -1, -3), "chest": (-1, -2, -5), "neck": (-8, 0, 3), "head": (-15, 0, 4)}),
            (24, {"hips.loc": (-0.0030, -0.003, 0.0010), "hips": (-4, -4, -10), "spine_01": (-8, -3, -6), "spine_02": (-8, -3, -6), "chest": (-10, -4, -8), "neck": (6, 2, 10), "head": (6, 4, 14)}, EASE),
            (28, {"hips.loc": (-0.0034, -0.004, 0.0022), "hips": (-6, -4, -11), "spine_01": (-10, -3, -7), "spine_02": (-10, -3, -7), "chest": (-13, -4, -9), "neck": (8, 2, 11), "head": (8, 4, 15)}, EASE),
            (31, {"hips.loc": (-0.0004, 0.0025, -0.0075), "hips": (9, 0, -2), "spine_01": (4, 0, -1), "spine_02": (3, 0, -1), "chest": (3, 0, -2), "neck": (-10, 0, 2), "head": (-15, 0, 2)}, FAST),
        ]
    )
    c.lags.update({"head": 1.2, "neck": 0.8})
    sL = (0.006, -0.002, 0, 12, 0, 0)
    sR = MF((0.006, 0.008, 0, 16, 0, 0))
    tip = lambda a, b: {"foot.L": (0.006, -0.002, 0, 12, a, -a * 0.5), "foot.R": MF((0.006, 0.008, 0, 16, b, -b * 0.5))}
    c.poses([(0, tip(0, 0)), (18, tip(0, 0), EASE), (24, tip(12, 6), EASE), (28, tip(18, 14), EASE), (32.5, tip(0, 0), FAST)])
    c.poses([(0, {"elbow.L": (1.0, 0.3, -0.6), "elbow.R": (-1.0, 0.3, -0.6)}), (24, {"elbow.L": (0.5, 0.2, -1.0), "elbow.R": (-1.0, 0.0, -0.1)})])
    c.poses([(0, {"curl.L": (70, 75, 80, 85), "curl.R": (72, 78, 82, 86)})])
    c.poses(
        [
            (0, {"ear_01.L": (8, 0, 0), "ear_01.R": (6, 0, 0), "ear_02.L": (4, 0, 0), "ear_02.R": (4, 0, 0)}),
            (3, {"ear_01.L": (26, 0, -4), "ear_01.R": (22, 0, 5), "ear_02.L": (24, 0, 0), "ear_02.R": (20, 0, 0)}),
            (8, {"ear_01.L": (0, 0, 0), "ear_01.R": (2, 0, 0), "ear_02.L": (-6, 0, 0), "ear_02.R": (-4, 0, 0)}),
            (20, {"ear_01.L": (-6, 0, 4), "ear_01.R": (-8, 0, -4), "ear_02.L": (-4, 0, 0), "ear_02.R": (-5, 0, 0)}),
            (29, {"ear_01.L": (-16, 0, 6), "ear_01.R": (-14, 0, -6), "ear_02.L": (-12, 0, 0), "ear_02.R": (-12, 0, 0)}),
        ]
    )
    c.lags.update({"ear_01.L": 1, "ear_01.R": 1.8, "ear_02.L": 2, "ear_02.R": 2.8})
    c.poses([(0, {"tail": (-4, 2, 12, 8, 10, 20)}), (3, {"tail": (22, 6, 30, 14, 30, 30)}, FAST), (8, {"tail": (-10, -4, 6, -8, 0, -20)}), (14, {"tail": (-6, 2, 12, 8, 10, 20)}), (28, {"tail": (14, -16, 10, -28, 8, -40)}, EASE)])
    c.tail_lag = 1.4
    c.poses([(0, {"jaw": (0, 0, 0)}), (2, {"jaw": (7, 0, 0)}), (8, {"jaw": (0, 0, 0)})])
    c.poses(
        [
            (0, {"face.brow_angry": 0.7, "face.mouth_open": 0.35, "face.cheek_puff": 0.0, "face.blink_L": 0.3, "face.blink_R": 0.3}),
            (5, {"face.brow_angry": 0.5, "face.mouth_open": 0.1, "face.blink_L": 0.0, "face.blink_R": 0.0}),
            (18, {"face.brow_angry": 0.25, "face.cheek_puff": 0.0}),
            (27, {"face.brow_angry": 0.65, "face.cheek_puff": 0.8}),
            (31, {"face.cheek_puff": 0.3, "face.mouth_open": 0.0}),
        ]
    )
    c.events.append((0, "contact", {"bone": "prop.R"}))
    c.extras.update(board=BT, cutFwd=G + 0.12, knifeDrop=KNIFE_DROP)
    c.extras["noBlink"] = [[0, 6 / L.FPS]]
    return c


# ---------------------------------------------------------------------------------
# carry_walk: the cheese rides on the head, both hands up at its sides; heavier and
# shorter-stepped than walk, knees bent, a 2-frame compression on each contact, the load
# (hands) sinking a beat after the body and overshooting back up. Not mirrored: the left
# arm sits higher and the head carries a tilt.
# ---------------------------------------------------------------------------------
CARRY_N = 24
CARRY_STRIDE = 0.06
CARRY_V = CARRY_STRIDE / CARRY_N
CARRY_HALF = CARRY_V * 14 / 2
CARRY_ARM = (-0.0335, 0.001, 0.034)  # wrists up beside the head (chest space)
CARRY_HAND = (0, -90, 180)  # fingers up, palm facing the load
CD = CROUCH - 0.0085


def carry_base(c):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "chest", "R": "chest"}
    c.poses([(0, {"elbow.L": (1, 0.2, -0.2), "elbow.R": (-1, 0.25, -0.2), "curl.L": (40, 45, 50, 55), "curl.R": (45, 50, 55, 60)})])


CARRY_P0 = {"hips.loc": (0.0004, 0, CD - 0.0012), "hips": (5, 1.5, -5), "spine_01": (-1, -1, 3), "spine_02": (-2, -1, 2), "chest": (-3, -1, 2), "neck": (6, 0, -1), "head": (8, 4, -2)}


def clip_carry_walk():
    N = CARRY_N
    c = Clip("carry_walk", N)
    carry_base(c)
    plan = {"L": [(14, 24, -CARRY_HALF, 0.008, 2.2)], "R": [(2, 12, -CARRY_HALF, 0.008, 2.2)]}
    footsteps(c, N, lambda f: CARRY_V, plan, {"L": -CARRY_HALF, "R": -CARRY_HALF + 12 * CARRY_V}, True, yaw=9, width=0.004)
    c.extras["rootSpeed"] = CARRY_V * L.FPS
    c.poses(
        [
            (0, CARRY_P0),
            (2, {"hips.loc": (0.0016, 0, CD - 0.0050)}, EASE),
            (6, {"hips.loc": (0.0030, 0, CD - 0.0004), "hips": (5, -3, 0)}),
            (9, {"hips.loc": (0.0018, 0, CD + 0.0010)}, EASE),
            (12, {"hips.loc": (-0.0004, 0, CD - 0.0012), "hips": (5, -1.5, 5)}),
            (14, {"hips.loc": (-0.0016, 0, CD - 0.0050)}, EASE),
            (18, {"hips.loc": (-0.0030, 0, CD - 0.0004), "hips": (5, 3, 0)}),
            (21, {"hips.loc": (-0.0018, 0, CD + 0.0010)}, EASE),
        ]
    )
    c.poses(
        [
            (0, {"spine_01": (-1, -1, 3), "spine_02": (-2, -1, 2), "chest": (-3, -1, 2), "neck": (6, 0, -1), "head": (8, 4, -2)}),
            (3, {"spine_01": (1, 0, 2), "chest": (-1, 0, 1), "neck": (8, 0, 0), "head": (9, 3, -1)}),
            (6, {"spine_01": (-1, 1.5, 0), "spine_02": (-2, 1, 0), "chest": (-3, 1, 0), "neck": (6, 0, 0), "head": (8, 2, 0)}),
            (12, {"spine_01": (-1, 1, -3), "spine_02": (-2, 1, -2), "chest": (-3, 1, -2), "neck": (6, 0, 1), "head": (8, 3, 2)}),
            (15, {"spine_01": (1, 0, -2), "chest": (-1, 0, -1), "neck": (8, 0, 0), "head": (9, 4, 1)}),
            (18, {"spine_01": (-1, -1.5, 0), "spine_02": (-2, -1, 0), "chest": (-3, -1, 0), "neck": (6, 0, 0), "head": (8, 5, 0)}),
        ]
    )
    c.lags.update({"head": 1, "neck": 0.5})
    aL, aR = add(CARRY_ARM, (0, 0, 0.0015)), MX(CARRY_ARM)
    c.poses(
        [
            (0, {"arm.L": aL, "arm.R": aR, "hand.L": CARRY_HAND, "hand.R": ME(CARRY_HAND)}),
            (4, {"arm.L": add(aL, (0, 0, -0.0016)), "arm.R": add(aR, (0, 0, -0.0012))}, EASE),
            (8, {"arm.L": add(aL, (0, 0, 0.0007)), "arm.R": add(aR, (0, 0, 0.0005))}),
            (12, {"arm.L": aL, "arm.R": aR}),
            (16, {"arm.L": add(aL, (0, 0, -0.0012)), "arm.R": add(aR, (0, 0, -0.0016))}, EASE),
            (20, {"arm.L": add(aL, (0, 0, 0.0005)), "arm.R": add(aR, (0, 0, 0.0007))}),
        ]
    )
    c.lags.update({"arm.L": 1.5, "arm.R": 2})
    c.poses([(0, {"tail": (-6, 8, 10, 14, 10, 22)}), (12, {"tail": (-6, -8, 10, -14, 10, -22)})])
    c.tail_lag = 2.0
    c.poses([(0, {"ear_01.L": (-20, 0, 8), "ear_01.R": (-20, 0, -8), "ear_02.L": (-12, 0, 0), "ear_02.R": (-12, 0, 0)}), (3, {"ear_01.L": (-13, 0, 8), "ear_01.R": (-14, 0, -8)}), (12, {"ear_01.L": (-20, 0, 8), "ear_01.R": (-20, 0, -8)}), (15, {"ear_01.L": (-14, 0, 8), "ear_01.R": (-13, 0, -8)})])
    c.lags.update({"ear_01.L": 1, "ear_01.R": 1.6})
    c.poses([(0, {"face.brow_angry": 0.35, "face.cheek_puff": 0.1}), (2, {"face.cheek_puff": 0.45}), (8, {"face.cheek_puff": 0.1}), (14, {"face.cheek_puff": 0.45}), (20, {"face.cheek_puff": 0.1})])
    return c


# ---------------------------------------------------------------------------------
# carry_stumble: left toe catches mid-swing; the hips drop and the left knee buckles, the
# load tips forward but the hands stay on it; a hurried catch step and a frantic second;
# an effortful 14-frame recovery that overshoots back, a re-grip, a head shake, a glance
# back at the partner, and the carry_walk contact pose at the end.
# ---------------------------------------------------------------------------------
def clip_carry_stumble():
    N = 66
    c = Clip("carry_stumble", N, loop=False)
    carry_base(c)
    V = CARRY_V
    v = Curve([(0, V), (13, V, EASE), (16, V * 0.4), (20, V * 1.7), (25, V * 1.6), (31, V * 0.3), (38, V * 0.2, EASE), (48, V * 0.7), (56, V, EASE), (66, V, EASE)])
    plan = {
        "L": [(14, 21, -0.040, 0.005, 3.4), (29, 36, -0.012, 0.007, 2.0), (55, 66, -CARRY_HALF, 0.008, 2.2)],
        "R": [(2, 12, -CARRY_HALF, 0.008, 2.2), (21, 27, -0.028, 0.0075, 1.6), (43, 54, -CARRY_HALF, 0.008, 2.2)],
    }
    footsteps(c, N, v, plan, {"L": -CARRY_HALF, "R": -CARRY_HALF + 12 * V}, False, yaw=9, width=0.004)
    P0 = CARRY_P0
    c.poses(
        [
            (0, P0),
            (6, {"hips.loc": (0.0030, 0, CD - 0.0004), "hips": (5, -3, 0), "spine_01": (-1, 1.5, 0), "chest": (-3, 1, 0), "head": (8, 2, 0)}),
            (12, {"hips.loc": (-0.0004, 0, CD - 0.0012), "hips": (5, -1.5, 5), "head": (8, 3, 2)}),
            (15, {"hips.loc": (-0.0014, -0.001, CD - 0.0040), "hips": (8, -1, 5), "spine_01": (2, 0, -2), "chest": (-1, 0, -1), "head": (6, 2, 1)}),
            (18, {"hips.loc": (0.0010, -0.004, CD - 0.0110), "hips": (16, 4, 2), "spine_01": (6, 1, 0), "spine_02": (5, 1, 0), "chest": (4, 2, 0), "neck": (2, 0, 0), "head": (2, 4, 2)}),
            (21, {"hips.loc": (0.0016, -0.006, CD - 0.0140), "hips": (18, 5, -2), "spine_01": (8, 1, 0), "spine_02": (6, 1, 0), "chest": (5, 2, 0), "neck": (0, 0, 0), "head": (0, 3, 0)}, EASE),
            (25, {"hips.loc": (-0.0010, -0.004, CD - 0.0090), "hips": (12, -2, 4), "spine_01": (4, -1, 0), "spine_02": (3, 0, 0), "chest": (2, -1, 0), "neck": (2, 0, 0), "head": (4, -2, 0)}),
            (30, {"hips.loc": (0.0006, 0.001, CD - 0.0040), "hips": (6, 1, -2), "spine_01": (0, 0, 0), "spine_02": (-1, 0, 0), "chest": (-2, 0, 0), "neck": (5, 0, 0), "head": (7, 1, 0)}),
            (35, {"hips.loc": (0.0010, 0.004, CD + 0.0015), "hips": (-2, 2, -2), "spine_01": (-6, 1, 0), "spine_02": (-6, 0, 0), "chest": (-7, 1, 0), "neck": (8, 0, 0), "head": (12, 1, 0)}, EASE),
            (40, {"hips.loc": (0.0004, 0.001, CD - 0.0030), "hips": (7, 0, -1), "spine_01": (0, 0, 0), "spine_02": (-2, 0, 0), "chest": (-3, 0, 0), "head": (8, 0, 0)}, EASE),
            (44, {"head": (8, 4, 14), "neck": (6, 0, 5)}, EASE),
            (47, {"head": (8, -4, -14), "neck": (6, 0, -5)}, EASE),
            (50, {"head": (8, 3, 9), "neck": (6, 0, 3)}, EASE),
            (53, {"hips.loc": (-0.0010, 0, CD - 0.0025), "hips": (5, 1, 8), "chest": (-3, 0, 14), "neck": (6, 0, 16), "head": (6, 2, 30)}, EASE),
            (60, {"chest": (-3, 0, 6), "neck": (6, 0, 4), "head": (8, 4, 6)}, EASE),
            (66, P0, EASE),
        ]
    )
    c.lags.update({"head": 1, "neck": 0.6})
    aL, aR = add(CARRY_ARM, (0, 0, 0.0015)), MX(CARRY_ARM)
    A0 = {"arm.L": aL, "arm.R": aR, "hand.L": CARRY_HAND, "hand.R": ME(CARRY_HAND)}
    c.poses(
        [
            (0, A0),
            (15, A0),
            (19, {"arm.L": add(aL, (0.0, -0.006, 0.000)), "arm.R": add(aR, (0.0, -0.008, -0.001)), "hand.L": (20, -90, 180), "hand.R": ME((24, -90, 180))}),
            (23, {"arm.L": add(aL, (0.001, -0.008, -0.002)), "arm.R": add(aR, (-0.001, -0.009, -0.003))}),
            (28, {"arm.L": add(aL, (0.0, 0.002, 0.001)), "arm.R": add(aR, (0.0, 0.001, 0.0))}),
            (34, {"arm.L": add(aL, (0.0, 0.006, 0.002)), "arm.R": add(aR, (0.0, 0.007, 0.002)), "hand.L": (-14, -90, 180), "hand.R": ME((-12, -90, 180))}, EASE),
            (40, A0, EASE),
            (42, {"curl.L": (40, 45, 50, 55)}),
            (44, {"curl.L": (10, 15, 20, 25), "curl.R": (45, 50, 55, 60)}, FAST),
            (46, {"curl.L": (55, 60, 65, 70)}, FAST),
            (47, {"curl.R": (15, 20, 25, 30)}, FAST),
            (49, {"curl.R": (55, 60, 65, 70)}, FAST),
            (66, dict(A0, **{"curl.L": (40, 45, 50, 55), "curl.R": (45, 50, 55, 60)}), EASE),
        ]
    )
    c.lags.update({"arm.L": 1.5, "arm.R": 2.0})
    c.poses(
        [
            (0, {"tail": (-6, 8, 10, 14, 10, 22)}),
            (20, {"tail": (14, -8, 24, 12, 18, 36)}),
            (30, {"tail": (-10, 14, 8, -24, 0, -34)}),
            (44, {"tail": (-4, -10, 12, 20, 10, 26)}),
            (66, {"tail": (-6, 8, 10, 14, 10, 22)}),
        ]
    )
    c.tail_lag = 1.6
    c.poses(
        [
            (0, {"ear_01.L": (-20, 0, 8), "ear_01.R": (-20, 0, -8), "ear_02.L": (-12, 0, 0), "ear_02.R": (-12, 0, 0)}),
            (19, {"ear_01.L": (-36, 0, 14), "ear_01.R": (-32, 0, -16), "ear_02.L": (-24, 0, 0), "ear_02.R": (-22, 0, 0)}),
            (25, {"ear_01.L": (18, 0, -2), "ear_01.R": (22, 0, 4), "ear_02.L": (20, 0, 0), "ear_02.R": (22, 0, 0)}),
            (35, {"ear_01.L": (-24, 0, 8), "ear_01.R": (-20, 0, -8)}),
            (45, {"ear_01.L": (-6, 0, 18), "ear_01.R": (-14, 0, -4)}),
            (48, {"ear_01.L": (-14, 0, 2), "ear_01.R": (-6, 0, -18)}),
            (66, {"ear_01.L": (-20, 0, 8), "ear_01.R": (-20, 0, -8), "ear_02.L": (-12, 0, 0), "ear_02.R": (-12, 0, 0)}),
        ]
    )
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2, "ear_02.L": 2.5, "ear_02.R": 3})
    c.poses(
        [
            (0, {"face.brow_angry": 0.35, "face.brow_up": 0.0, "face.mouth_open": 0.0, "face.cheek_puff": 0.1, "face.blink_L": 0, "face.blink_R": 0}),
            (16, {"face.brow_angry": 0.0, "face.brow_up": 0.9, "face.mouth_open": 0.7, "face.cheek_puff": 0.0}),
            (26, {"face.brow_up": 1.0, "face.mouth_open": 0.5}),
            (36, {"face.brow_up": 0.5, "face.mouth_open": 0.0, "face.cheek_puff": 0.7}),
            (42, {"face.cheek_puff": 0.0, "face.brow_up": 0.3, "face.blink_L": 0, "face.blink_R": 0}),
            (44, {"face.blink_L": 1, "face.blink_R": 1}, FAST),
            (47, {"face.blink_L": 0, "face.blink_R": 0}),
            (56, {"face.smile": 0.5, "face.brow_up": 0.4}),
            (66, {"face.brow_angry": 0.35, "face.brow_up": 0.0, "face.mouth_open": 0.0, "face.cheek_puff": 0.1, "face.smile": 0.0}),
        ]
    )
    c.events += [(16, "trip", {"foot": "L"}), (21, "catch", {"foot": "L"}), (53, "glance_back", {})]
    c.extras["noBlink"] = [[0.5, 1.6]]
    return c


# ---------------------------------------------------------------------------------
# Chef station geometry (requested from the props track): root = crate top, pot centre
# POT_FWD ahead, rim RIM above with radius POT_R, stew surface STEW. Spoon grip->bowl SPOON_LEN.
# ---------------------------------------------------------------------------------
POT_FWD = 0.145
POT_R = 0.111
RIM = 0.070
STEW = 0.018
SPOON_LEN = 0.11
POT = (0.0, -POT_FWD)


def clip_stir():
    """Full-body stir led from the hips: the pelvis leads the loop (8 keyed positions on a
    lopsided ellipse, slow on the effortful push away, quick on the pull back), the chest
    follows with a counter-twist, the elbows drive the hands, and the bowl drags last
    through the stew. Weight rocks from foot to foot."""
    N = 48
    c = Clip("stir", N)
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.grips = {"R": dict(offset=(0, 0, 0), roll=-90), "L": dict(offset=(0, 0.040, 0), roll=90)}
    c.tool_side, c.tool_name = "R", "spoon"
    frames = [0, 8, 15, 20, 24, 29, 35, 42]  # uneven: the far side (push) is slow
    ang = [k * 45 for k in range(8)]
    ell = lambda a, rx, ry: (rx * math.cos(math.radians(a)), -ry * math.sin(math.radians(a)))

    def ring(center, rx, ry, rz=0.0, phase=0.0):
        keys = []
        for f, a in zip(frames, ang):
            x, y = ell(a + phase, rx, ry)
            z = rz * math.sin(math.radians(a + phase))
            keys.append((f, (center[0] + x, center[1] + y, center[2] + z), "auto"))
        return keys

    hand = Curve(ring((-0.008, -0.074, 0.088), 0.026, 0.018, 0.006, phase=20), N)
    bowl = Curve(ring((0.0, -POT_FWD, STEW - 0.008), 0.052, 0.040, 0.0, phase=-75), N)

    def tool(fr):
        H, B = Vector(hand(fr)), Vector(bowl(fr))
        d = (B - H).normalized()
        return tool_from_dir(B - d * SPOON_LEN, d, (0, 1, 0.4))

    c.fn("tool", tool)
    # pelvis leads (no lag); a lopsided loop with the push (far side, a=90) lower and slower
    hl = []
    for f, a in zip(frames, ang):
        x, y = ell(a + 20, 0.0046, 0.0040)
        push = max(0.0, math.sin(math.radians(a + 20)))
        hl.append((f, (x, y, CROUCH - 0.003 - 0.0016 * push), "auto"))
    c.key("hips.loc", hl)
    hr, ch, sp, hd, nk = [], [], [], [], []
    for f, a in zip(frames, ang):
        s, co = math.sin(math.radians(a + 20)), math.cos(math.radians(a + 20))
        hr.append((f, (14 + 5 * s, -3 * co, 6 * co), "auto"))
        sp.append((f, (5 + 2 * s, -1.5 * co, -3 * co), "auto"))
        ch.append((f, (5 + 3 * s, -2.5 * co, -8 * co), "auto"))
        nk.append((f, (-4 - 2 * s, 0, 3 * co), "auto"))
        hd.append((f, (-6 - 1 * s, 1.5 * co, -2 * co), "auto"))
    c.key("hips", hr)
    c.key("spine_01", sp)
    c.key("spine_02", sp)
    c.key("chest", ch)
    c.key("neck", nk)
    c.key("head", hd)
    c.lags.update({"spine_01": 1, "spine_02": 2, "chest": 3, "neck": 4, "head": 5.5})
    sL = (0.004, 0.004, 0, 12, 0, 0)
    sR = MF((0.004, -0.003, 0, 12, 0, 0))
    rL, rR = [], []
    for f, a in zip(frames, ang):
        co = math.cos(math.radians(a + 20))
        rL.append((f, sL[:4] + (max(0.0, -co) ** 2 * 9, 0), "auto"))
        rR.append((f, sR[:4] + (max(0.0, co) ** 2 * 9, 0), "auto"))
    c.key("foot.L", rL)
    c.key("foot.R", rR)
    c.lags.update({"foot.L": 1, "foot.R": 1})
    c.poses([(0, {"elbow.L": (1.0, 0.6, -0.2), "elbow.R": (-1.0, 0.6, -0.2), "curl.L": (75, 80, 85, 85), "curl.R": (75, 80, 85, 85)})])
    tl = []
    for f, a in zip(frames, ang):
        co = math.cos(math.radians(a + 20))
        tl.append((f, (-4, 12 * co, 8, 18 * co, 10, 30 * co), "auto"))
    c.key("tail", tl)
    c.tail_lag = 1.6
    eL, eR = [], []
    for f, a in zip(frames, ang):
        s = math.sin(math.radians(a))
        eL.append((f, (-4 + 7 * s, 0, 4), "auto"))
        eR.append((f, (-4 + 6 * s, 0, -4), "auto"))
    c.key("ear_01.L", eL)
    c.key("ear_01.R", eR)
    c.lags.update({"ear_01.L": 6, "ear_01.R": 8})
    c.poses([(0, {"face.smile": 0.35, "face.brow_up": 0.1, "face.cheek_puff": 0.0}), (15, {"face.cheek_puff": 0.35, "face.smile": 0.2}), (24, {"face.cheek_puff": 0.0, "face.smile": 0.45}), (42, {"face.smile": 0.35})])
    c.extras.update(pot=dict(center=POT, rim=RIM, radius=POT_R, stew=STEW), spoonLen=SPOON_LEN)
    return c


RIM_L = (0.024, -(POT_FWD - POT_R) - 0.003, RIM + 0.008)  # left hand resting on the near rim


def W_of(side, p):
    """root-space wrist position -> offset from that side's rest hand head (proxy/real agnostic
    enough: both rest hands sit near x=±0.055, z≈0.095–0.108)"""
    rest = Vector((0.0545 if side == "L" else -0.0545, 0.002, 0.095))
    return tuple(Vector(p) - rest)


def clip_sniff():
    """Hands on the rim; dip (anticipation), then up on the toes stretching toward the
    steam, four quick sniffs with nose and whisker twitches, a big satisfied inhale with
    eyes squeezed, then sink back onto the heels with a belly jiggle."""
    N = 66
    c = Clip("sniff", N)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    rL, rR = RIM_L, (-RIM_L[0] - 0.006, RIM_L[1] - 0.004, RIM_L[2] - 0.002)
    c.poses([(0, {"arm.L": W_of("L", rL), "arm.R": W_of("R", rR), "hand.L": (20, 0, -80), "hand.R": ME((30, 10, -70)), "curl.L": (55, 60, 60, 65), "curl.R": (55, 60, 60, 65), "elbow.L": (1, 0.6, 0), "elbow.R": (-1, 0.6, 0)}, EASE), (18, {"curl.L": (70, 75, 75, 80), "curl.R": (68, 72, 76, 80)}), (50, {"curl.L": (55, 60, 60, 65), "curl.R": (55, 60, 60, 65)}, EASE)])
    base = {"hips.loc": (0, 0.002, CROUCH - 0.002), "hips": (12, 0, 0), "spine_01": (4, 0, 0), "spine_02": (3, 0, 0), "chest": (3, 0, 0), "neck": (-8, 0, 0), "head": (-8, 0, 0)}
    c.poses(
        [
            (0, base, EASE),
            (7, {"hips.loc": (0, 0.004, CROUCH - 0.004), "hips": (8, 0, 0), "spine_01": (3, 0, 0), "chest": (4, 0, 0), "neck": (-2, 0, 0), "head": (0, 0, 3)}, EASE),
            (15, {"hips.loc": (0.0015, -0.004, CROUCH + 0.004), "hips": (18, 3, 6), "spine_01": (6, 1, 3), "spine_02": (5, 1, 3), "chest": (4, 2, 5), "neck": (-2, 0, 4), "head": (2, 8, 8)}),
            (18, {"neck": (-1, 0, 0), "head": (4, 6, 4)}, EASE),
            (19.5, {"neck": (1, 0, 0), "head": (7, 6, 4)}, FAST),
            (21, {"neck": (-1, 0, 0), "head": (4, 6, 4)}),
            (23, {"neck": (1, 0, 0), "head": (7, 5, 3)}, FAST),
            (24.5, {"neck": (-1, 0, 0), "head": (4, 5, 3)}),
            (26.5, {"neck": (1.5, 0, 0), "head": (8, 4, 2)}, FAST),
            (28, {"neck": (-1, 0, 0), "head": (4, 4, 2)}),
            (30, {"neck": (2, 0, 0), "head": (9, 4, 2)}, FAST),
            (36, {"hips.loc": (0.001, -0.002, CROUCH + 0.005), "hips": (12, 2, 2), "spine_01": (2, 1, 1), "spine_02": (0, 1, 1), "chest": (-6, 2, 2), "neck": (-8, 0, 0), "head": (-14, 8, 0)}, EASE),
            (44, {"hips.loc": (0.001, -0.0015, CROUCH + 0.0045), "chest": (-7, 2, 2), "head": (-16, 9, -2)}, EASE),
            (50, {"hips.loc": (0, 0.003, CROUCH - 0.0035), "hips": (10, 0, 0), "spine_01": (4, 0, 0), "spine_02": (3, 0, 0), "chest": (4, 0, 0), "neck": (-6, 0, 0), "head": (-4, 0, -5)}),
            (54, {"hips.loc": (0, 0.0025, CROUCH - 0.0015)}, EASE),
            (60, base, EASE),
        ]
    )
    c.lags.update({"head": 0.8, "chest": 1.2, "spine_02": 1.5})
    fl = lambda r, t: {"foot.L": (0.003, 0.004, 0, 11, r, t), "foot.R": MF((0.003, 0.002, 0, 11, r * 0.9, t))}
    c.poses([(0, fl(0, 0), EASE), (7, fl(0, 0), EASE), (15, fl(16, -8)), (44, fl(15, -8), EASE), (49, fl(0, 0), FAST)])
    w0 = {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0), "nose": (0, 0, 0)}
    tw = lambda a: {"whiskers.L": (-a, 0, a * 0.6), "whiskers.R": (-a, 0, -a * 0.6), "nose": (-a * 0.8, 0, 0)}
    c.poses([(0, w0, EASE), (18, w0), (19.5, tw(14), FAST), (21, w0), (23, tw(12), FAST), (24.5, w0), (26.5, tw(16), FAST), (28, w0), (30, tw(14), FAST), (32, w0), (38, tw(6)), (42, tw(9)), (48, w0, EASE)])
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE), (13, {"ear_01.L": (16, 0, -6), "ear_01.R": (0, 0, 0)}), (15, {"ear_01.R": (16, 0, 6)}), (36, {"ear_01.L": (8, 0, -2), "ear_01.R": (11, 0, 2)}), (52, {"ear_01.L": (-6, 0, 3), "ear_01.R": (-3, 0, -2)}), (60, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 2})
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (15, {"tail": (6, -4, 16, -6, 14, -10)}), (36, {"tail": (8, 6, 18, 10, 16, 24)}, EASE), (52, {"tail": (-10, -6, 8, -12, 6, -16)}), (60, {"tail": (-6, 6, 10, 10, 10, 20)})])
    c.tail_lag = 2.2
    c.poses(
        [
            (0, {"face.sniff": 0.0, "face.smile": 0.2, "face.blink_L": 0.0, "face.blink_R": 0.0, "face.brow_up": 0.1}),
            (15, {"face.sniff": 0.2, "face.brow_up": 0.5}),
            (19.5, {"face.sniff": 1.0}, FAST), (21, {"face.sniff": 0.3}), (23, {"face.sniff": 1.0}, FAST), (24.5, {"face.sniff": 0.3}),
            (26.5, {"face.sniff": 1.0}, FAST), (28, {"face.sniff": 0.3}), (30, {"face.sniff": 1.0}, FAST),
            (33, {"face.sniff": 0.5, "face.blink_L": 0.1, "face.blink_R": 0.1}),
            (38, {"face.sniff": 0.6, "face.blink_L": 0.85, "face.blink_R": 0.8, "face.smile": 0.4}),
            (46, {"face.sniff": 0.0, "face.blink_L": 0.8, "face.blink_R": 0.75, "face.smile": 0.95, "face.brow_up": 0.6}),
            (49, {"face.smile": 1.0, "face.brow_up": 0.7}),
            (55, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 0.6, "face.brow_up": 0.2}),
        ]
    )
    c.extras["noBlink"] = [[32 / L.FPS, 56 / L.FPS]]
    c.extras["pot"] = dict(center=POT, rim=RIM, radius=POT_R, stew=STEW)
    return c


def clip_taste():
    """The spoon stays leaning in the pot. Peer in; the right hand leaves the rim and hovers;
    a quick careful finger dip at the edge of the stew; hot! two flicks; finger to the mouth
    (staged forward of the face); a lick and a chew; eyes close; then the realisation —
    eyes pop, a lean back, an ear flick, a delighted nod; back to the rim."""
    N = 100
    c = Clip("taste", N)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    rL, rR = RIM_L, (-RIM_L[0], RIM_L[1] + 0.002, RIM_L[2])
    W = lambda p: W_of("R", p)
    dipx, dipy = -0.010, -(POT_FWD - POT_R) - 0.040
    c.poses(
        [
            (0, {"arm.R": W(rR), "hand.R": ME((20, 0, -80)), "curl.R": (55, 60, 60, 65)}, EASE),
            (10, {"arm.R": W((-0.022, -0.030, RIM + 0.020)), "hand.R": ME((10, 40, -70)), "curl.R": (5, 70, 80, 85)}, EASE),
            (13, {"arm.R": W((dipx - 0.004, -(POT_FWD - POT_R) - 0.010, RIM + 0.030)), "hand.R": ME((40, 50, -60))}),
            (16, {"arm.R": W((dipx, dipy + 0.004, STEW + 0.036)), "hand.R": ME((60, 55, -60))}, EASE),
            (18, {"arm.R": W((dipx, dipy, STEW + 0.005)), "hand.R": ME((75, 55, -60))}, FAST),
            (20, {"arm.R": W((dipx, dipy - 0.001, STEW + 0.004))}, EASE),
            (22, {"arm.R": W((dipx - 0.002, dipy + 0.004, STEW + 0.036)), "hand.R": ME((40, 50, -60))}, FAST),
            (24, {"arm.R": W((dipx - 0.006, -(POT_FWD - POT_R) - 0.008, RIM + 0.030))}, FAST),
            (24, {"arm.R": W((-0.034, -0.022, 0.100)), "hand.R": ME((-10, 30, -40))}),
            (26, {"arm.R": W((-0.040, -0.018, 0.094)), "hand.R": ME((-10, 70, -40))}, FAST),
            (28, {"arm.R": W((-0.036, -0.022, 0.104)), "hand.R": ME((-10, 0, -40))}, FAST),
            (30, {"arm.R": W((-0.040, -0.018, 0.094)), "hand.R": ME((-10, 70, -40))}, FAST),
            (36, {"arm.R": W((-0.024, -0.050, 0.110)), "hand.R": ME((-40, -20, -70))}),
            (42, {"arm.R": W((-0.014, -0.058, 0.108)), "hand.R": ME((-60, -50, -80))}, EASE),
            (52, {"arm.R": W((-0.016, -0.056, 0.106))}, EASE),
            (60, {"arm.R": W((-0.028, -0.034, 0.092)), "hand.R": ME((0, 50, -30)), "curl.R": (40, 50, 55, 60)}),
            (70, {"arm.R": W((-0.030, -0.030, 0.090))}, EASE),
            (84, {"arm.R": W(rR), "hand.R": ME((20, 0, -80)), "curl.R": (55, 60, 60, 65)}, EASE),
        ]
    )
    c.poses([(0, {"arm.L": W_of("L", rL), "hand.L": (20, 0, -80), "curl.L": (55, 60, 60, 65), "elbow.L": (1, 0.6, 0), "elbow.R": (-1, 0.2, -0.6)}), (62, {"curl.L": (75, 80, 80, 85)}, FAST), (70, {"curl.L": (55, 60, 60, 65)}, EASE)])
    base = {"hips.loc": (0, 0.002, CROUCH - 0.002), "hips": (12, 0, 0), "spine_01": (4, 0, 0), "spine_02": (3, 0, 0), "chest": (3, 0, 0), "neck": (-8, 0, 0), "head": (-8, 0, 0)}
    c.poses(
        [
            (0, base, EASE),
            (10, {"hips.loc": (-0.002, 0.000, CROUCH - 0.002), "hips": (16, -2, -6), "spine_01": (6, -1, -2), "chest": (6, -2, -6), "neck": (-12, 0, -3), "head": (-16, -3, -6)}, EASE),
            (17, {"hips.loc": (-0.003, -0.005, CROUCH + 0.001), "hips": (28, -2, -6), "spine_01": (10, -1, -2), "spine_02": (8, 0, -2), "chest": (10, -2, -6), "neck": (-14, 0, -4), "head": (-12, -3, -8)}, EASE),
            (19, {"hips.loc": (-0.003, -0.004, CROUCH - 0.0015), "chest": (9, -2, -6)}),
            (23, {"hips.loc": (0.001, 0.005, CROUCH - 0.0005), "hips": (6, 2, 2), "spine_01": (0, 1, 0), "spine_02": (-1, 0, 0), "chest": (-5, 2, 5), "neck": (0, 0, 5), "head": (6, 6, 12)}, FAST),
            (33, {"hips.loc": (0.0, 0.003, CROUCH - 0.002), "hips": (8, 0, 0), "spine_01": (2, 0, 0), "chest": (0, 0, -4), "neck": (-4, 0, -2), "head": (-2, 2, -6)}, EASE),
            (42, {"hips.loc": (0.0, 0.002, CROUCH - 0.002), "chest": (1, 0, -5), "neck": (-2, 0, -3), "head": (4, -5, -8)}, EASE),
            (47, {"hips.loc": (0.0, 0.002, CROUCH + 0.002), "head": (6, -2, -4)}, EASE),
            (52, {"hips.loc": (0.0, 0.002, CROUCH + 0.0005), "chest": (0, 0, -3), "head": (10, -4, -5)}, EASE),
            (56, {"hips.loc": (0.0, 0.002, CROUCH + 0.002), "head": (7, -2, -3)}, EASE),
            (60, {"hips.loc": (0.0, 0.008, CROUCH + 0.001), "hips": (0, 0, 0), "spine_01": (-4, 0, 0), "spine_02": (-5, 0, 0), "chest": (-9, 0, 0), "neck": (2, 0, 0), "head": (-14, 3, 6)}, FAST),
            (66, {"head": (-4, 0, 2)}, EASE),
            (70, {"head": (6, 3, 2), "neck": (-2, 0, 0)}, FAST),
            (74, {"head": (-4, 1, 1), "neck": (2, 0, 0)}, EASE),
            (78, {"head": (4, 2, 0), "neck": (-1, 0, 0)}, EASE),
            (84, base, EASE),
        ]
    )
    c.lags.update({"head": 1.5, "chest": 1})
    st = lambda rL_, rR_: {"foot.L": (0.003, 0.004, 0, 11, rL_, 0), "foot.R": MF((0.003, 0.002, 0, 11, rR_, 0))}
    c.poses([(0, st(0, 0)), (12, st(0, 0)), (17, st(10, 0)), (21, st(10, 0)), (24, st(0, 0), FAST), (60, st(0, 0)), (63, st(-10, -12), FAST), (70, st(0, 0), EASE)])
    c.poses([(0, {"jaw": (0, 0, 0)}), (42, {"jaw": (0, 0, 0)}), (45, {"jaw": (9, 0, 0)}), (48, {"jaw": (2, 0, 0)}), (51, {"jaw": (8, 0, 0)}), (54, {"jaw": (1, 0, 0)}), (57, {"jaw": (5, 0, 0)}), (60, {"jaw": (0, 0, 0)})])
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (23, {"ear_01.L": (-25, 0, 10), "ear_01.R": (-24, 0, -10)}, FAST), (34, {"ear_01.L": (-6, 0, 3), "ear_01.R": (-6, 0, -3)}), (60, {"ear_01.L": (10, 0, -4), "ear_01.R": (6, 0, 4)}), (63, {"ear_01.L": (-8, 0, 6), "ear_01.R": (12, 0, 4)}, FAST), (66, {"ear_01.L": (10, 0, -4), "ear_01.R": (8, 0, 4)}), (88, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2.5})
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (17, {"tail": (10, -6, 20, -10, 14, -20)}), (23, {"tail": (14, -12, 24, -20, 20, -40)}, FAST), (40, {"tail": (-4, 4, 10, 10, 10, 20)}), (62, {"tail": (-2, 12, 16, 20, 18, 40)}), (70, {"tail": (-2, -10, 16, -16, 16, -30)}), (88, {"tail": (-6, 6, 10, 10, 10, 20)})])
    c.tail_lag = 1.8
    c.poses(
        [
            (0, {"face.smile": 0.2, "face.brow_up": 0.1, "face.mouth_open": 0.0, "face.blink_L": 0, "face.blink_R": 0, "face.brow_angry": 0}),
            (14, {"face.brow_up": 0.0, "face.brow_angry": 0.35}),
            (23, {"face.brow_up": 1.0, "face.brow_angry": 0.0, "face.mouth_open": 0.6, "face.smile": 0.0, "face.blink_L": 0.4, "face.blink_R": 0.4}, FAST),
            (33, {"face.brow_up": 0.3, "face.mouth_open": 0.1, "face.blink_L": 0.0, "face.blink_R": 0.0}),
            (42, {"face.mouth_open": 0.35}),
            (46, {"face.blink_L": 0.9, "face.blink_R": 0.9, "face.smile": 0.4, "face.mouth_open": 0.1}),
            (57, {"face.blink_L": 0.95, "face.blink_R": 0.95, "face.smile": 0.6}),
            (60, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.brow_up": 1.0, "face.smile": 0.9, "face.mouth_open": 0.4}, FAST),
            (66, {"face.mouth_open": 0.1}),
            (74, {"face.smile": 1.0, "face.brow_up": 0.6}),
            (92, {"face.smile": 0.3, "face.brow_up": 0.1}),
        ]
    )
    c.events += [(19, "dip", {"hand": "R"}), (42, "lick", {})]
    c.extras["noBlink"] = [[22 / L.FPS, 62 / L.FPS]]
    c.extras["pot"] = dict(center=POT, rim=RIM, radius=POT_R, stew=STEW)
    return c


# ---------------------------------------------------------------------------------
# pluck_toss (herb): look up, crouch (anticipation), rise onto the toes stretching the
# spine to reach a leaf above the head, grab, tug — it resists — pop! recoil back onto the
# heels; admire it; wind the arm back across the body, whip it out wrist-first and let go
# (release event), follow through past the target; watch it flutter down with the eyes
# leading and the shoulders turning; eased return with a blink. LEAF is in clip units
# (the herb's object scale shrinks it in the world).
# ---------------------------------------------------------------------------------
LEAF = (-0.030, -0.034, 0.152)


def clip_pluck_toss():
    N = 100
    c = Clip("pluck_toss", N)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "chest", "R": "root"}
    W = lambda p: W_of("R", p)
    lf = Vector(LEAF)
    c.poses(
        [
            (0, {"arm.R": W((-0.026, -0.008, 0.062)), "hand.R": ME((0, 80, 0)), "curl.R": (30, 35, 40, 45)}, EASE),
            (9, {"arm.R": W((-0.028, -0.004, 0.058)), "hand.R": ME((0, 80, 10))}, EASE),
            (16, {"arm.R": W((-0.028, -0.026, 0.112)), "hand.R": ME((-60, 10, -40)), "curl.R": (5, 5, 10, 10)}),
            (20, {"arm.R": W(tuple(lf + Vector((0.002, 0.006, -0.010)))), "hand.R": ME((-80, 0, -50)), "curl.R": (0, 0, 5, 5)}, EASE),
            (22, {"curl.R": (80, 85, 90, 90)}, FAST),
            (26, {"arm.R": W(tuple(lf + Vector((0.0, 0.012, -0.016)))), "hand.R": ME((-60, 0, -50))}, EASE),
            (29, {"arm.R": W(tuple(lf + Vector((0.0, 0.008, -0.012))))}, EASE),
            (33, {"arm.R": W(tuple(lf + Vector((-0.002, 0.016, -0.020))))}, EASE),
            (35, {"arm.R": W((-0.032, -0.004, 0.090)), "hand.R": ME((-20, 30, -30))}, FAST),
            (42, {"arm.R": W((-0.020, -0.034, 0.104)), "hand.R": ME((-40, 20, -80)), "curl.R": (70, 75, 80, 85)}, EASE),
            (51, {"arm.R": W((-0.014, -0.038, 0.108)), "hand.R": ME((-50, 10, -90))}, EASE),
            (58, {"arm.R": W((0.010, -0.010, 0.062)), "hand.R": ME((20, 80, 60))}, EASE),
            (62, {"arm.R": W((-0.016, -0.040, 0.070)), "hand.R": ME((-20, 60, 0))}, FAST),
            (64, {"arm.R": W((-0.034, -0.056, 0.094)), "hand.R": ME((-70, 40, -30))}, FAST),
            (65, {"curl.R": (5, 0, 0, 5)}, FAST),
            (70, {"arm.R": W((-0.036, -0.052, 0.110)), "hand.R": ME((-80, 30, -40)), "curl.R": (0, 0, 5, 5)}, EASE),
            (84, {"arm.R": W((-0.030, -0.020, 0.080)), "hand.R": ME((0, 70, 0)), "curl.R": (25, 30, 35, 40)}, EASE),
        ]
    )
    c.poses(
        [
            (0, {"arm.L": ARM_HANG, "hand.L": HAND_HANG, "curl.L": (35, 40, 45, 50)}, EASE),
            (9, {"arm.L": add(ARM_HANG, (0.000, -0.004, 0.002))}, EASE),
            (16, {"arm.L": add(ARM_HANG, (0.012, 0.006, 0.016)), "hand.L": (0, 60, 30), "curl.L": (10, 15, 20, 25)}),
            (26, {"arm.L": add(ARM_HANG, (0.014, 0.008, 0.016))}, EASE),
            (36, {"arm.L": add(ARM_HANG, (0.016, -0.012, 0.020)), "hand.L": (-30, 40, 0), "curl.L": (0, 0, 5, 10)}, FAST),
            (46, {"arm.L": add(ARM_HANG, (0.002, -0.004, 0.006)), "hand.L": HAND_HANG, "curl.L": (35, 40, 45, 50)}, EASE),
            (58, {"arm.L": add(ARM_HANG, (0.010, -0.014, 0.012)), "hand.L": (0, 60, 20)}, EASE),
            (64, {"arm.L": add(ARM_HANG, (0.008, 0.010, 0.010))}, FAST),
            (84, {"arm.L": ARM_HANG, "hand.L": HAND_HANG}, EASE),
        ]
    )
    c.poses([(0, {"elbow.L": ELBOW_BACK, "elbow.R": (-0.6, 0.6, -0.8)}), (20, {"elbow.R": (-1, 0.2, -0.4)}), (58, {"elbow.R": (-0.2, 0.8, -1)}), (66, {"elbow.R": (-0.6, -0.2, -0.8)}), (84, {"elbow.R": (-0.6, 0.6, -0.8)})])
    c.lags.update({"arm.L": 2})
    base = {"hips.loc": (0.0, 0.0, CROUCH), "hips": (3, 0, 0), "spine_01": (0, 0, 0), "spine_02": (-1, 0, 0), "chest": (-2, 0, 0), "neck": (-6, 0, 0), "head": (-18, 2, -6)}
    c.poses(
        [
            (0, base, EASE),
            (9, {"hips.loc": (0.0005, 0.005, CROUCH - 0.008), "hips": (10, 0, 0), "spine_01": (4, 0, 0), "spine_02": (2, 0, 0), "chest": (1, 0, 0), "neck": (-8, 0, 0), "head": (-18, 2, -4)}, EASE),
            (16, {"hips.loc": (-0.002, -0.002, CROUCH + 0.010), "hips": (-3, -3, -4), "spine_01": (-6, -3, -4), "spine_02": (-6, -3, -3), "chest": (-8, -4, -4), "neck": (-10, 0, -2), "head": (-20, -2, -6)}),
            (20, {"hips.loc": (-0.002, -0.002, CROUCH + 0.011), "chest": (-9, -4, -5)}, EASE),
            (26, {"hips.loc": (-0.001, 0.003, CROUCH + 0.004), "hips": (0, -2, -3), "spine_01": (-3, -2, -2), "chest": (-4, -3, -3), "head": (-16, -1, -4)}, EASE),
            (29, {"hips.loc": (-0.001, 0.001, CROUCH + 0.006)}, EASE),
            (33, {"hips.loc": (-0.001, 0.006, CROUCH + 0.002), "hips": (-5, -2, -3), "chest": (-7, -3, -3), "head": (-13, -2, -4)}, EASE),
            (37, {"hips.loc": (0.0, 0.010, CROUCH - 0.005), "hips": (-9, 1, 2), "spine_01": (-7, 0, 0), "spine_02": (-7, 0, 0), "chest": (-9, 1, 2), "neck": (2, 0, 0), "head": (6, 3, 4)}, FAST),
            (43, {"hips.loc": (0.0, 0.003, CROUCH - 0.001), "hips": (5, 0, 0), "spine_01": (2, 0, 0), "chest": (2, 0, -2), "neck": (-4, 0, -4), "head": (-4, 8, -12)}, EASE),
            (51, {"head": (-2, 12, -14), "neck": (-3, 0, -5)}, EASE),
            (58, {"hips.loc": (0.002, 0.003, CROUCH - 0.004), "hips": (4, 2, 14), "spine_01": (1, 1, 9), "spine_02": (0, 1, 8), "chest": (-2, 2, 12), "neck": (-4, 0, -6), "head": (0, 0, -12)}, EASE),
            (63, {"hips.loc": (-0.002, -0.002, CROUCH - 0.002), "hips": (6, -1, -10), "spine_01": (3, -1, -7), "spine_02": (2, -1, -7), "chest": (2, -2, -11), "neck": (-2, 0, 2), "head": (2, 0, 4)}, FAST),
            (70, {"hips.loc": (-0.001, -0.003, CROUCH - 0.002), "hips": (8, 0, -8), "spine_01": (3, 0, -5), "spine_02": (2, 0, -5), "chest": (2, 0, -8), "neck": (2, 0, -4), "head": (10, 0, -6)}),
            (78, {"hips.loc": (0.0, -0.002, CROUCH - 0.002), "chest": (3, 0, -10), "neck": (4, 0, -5), "head": (16, -2, -6)}, EASE),
            (84, {"head": (12, -2, -6)}, EASE),
            (87, {"head": (17, -2, -6)}, EASE),
            (94, {"hips.loc": (0.0, -0.001, CROUCH), "hips": (6, 0, -2), "chest": (0, 0, -2), "neck": (-4, 0, 0), "head": (-8, 1, -4)}, EASE),
        ]
    )
    c.lags.update({"head": 1.0, "chest": 1.5, "neck": 1.0, "spine_02": 2.0, "hips": 2.5})
    st = (0.0, 0.0, 0, 10, 0, 0)
    sR = MF((0.0, 0.004, 0, 12, 0, 0))
    up = lambda r: {"foot.L": (0.0, 0.0, 0, 10, r, -r * 0.5), "foot.R": MF((0.0, 0.004, 0, 12, r * 1.1, -r * 0.55))}
    c.poses([(0, {"foot.L": st, "foot.R": sR}, EASE), (10, {"foot.L": st, "foot.R": sR}), (16, up(28)), (24, up(28), EASE), (30, up(12)), (36, {"foot.L": st, "foot.R": sR}), (39, {"foot.L": (0.0, 0.0, 0, 10, -16, 0), "foot.R": MF((0.0, 0.004, 0, 12, -12, 0))}, FAST), (45, {"foot.L": st, "foot.R": sR}, EASE)])
    c.poses([(0, {"ear_01.L": (-4, 0, 0), "ear_01.R": (-4, 0, 0)}), (17, {"ear_01.L": (-14, 0, 4), "ear_01.R": (-12, 0, -4)}), (36, {"ear_01.L": (-2, 0, 0), "ear_01.R": (-2, 0, 0)}), (39, {"ear_01.L": (18, 0, -6), "ear_01.R": (22, 0, 6)}, FAST), (50, {"ear_01.L": (4, 0, 0), "ear_01.R": (2, 0, 0)}), (74, {"ear_01.L": (12, 0, -4), "ear_01.R": (10, 0, 4)}), (94, {"ear_01.L": (-4, 0, 0), "ear_01.R": (-4, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 3})
    c.poses([(0, {"tail": (-4, 6, 10, 10, 10, 18)}), (17, {"tail": (4, -4, 6, -8, 4, -10)}), (38, {"tail": (14, 10, 22, 20, 18, 30)}, FAST), (50, {"tail": (-6, 0, 10, 0, 10, 0)}), (64, {"tail": (2, 14, 16, 20, 12, 24)}, FAST), (84, {"tail": (-4, 6, 10, 10, 10, 18)})])
    c.tail_lag = 1.6
    c.poses(
        [
            (0, {"face.brow_up": 0.3, "face.smile": 0.2, "face.mouth_open": 0.0, "face.brow_angry": 0.0, "face.cheek_puff": 0.0, "face.blink_L": 0, "face.blink_R": 0}),
            (20, {"face.brow_up": 0.1, "face.brow_angry": 0.4, "face.mouth_open": 0.2}),
            (33, {"face.brow_angry": 0.8, "face.cheek_puff": 0.6, "face.mouth_open": 0.0}),
            (37, {"face.brow_angry": 0.0, "face.cheek_puff": 0.0, "face.brow_up": 1.0, "face.mouth_open": 0.6}, FAST),
            (47, {"face.brow_up": 0.5, "face.smile": 0.9, "face.mouth_open": 0.1}),
            (62, {"face.smile": 0.6, "face.mouth_open": 0.3, "face.brow_angry": 0.3}),
            (72, {"face.brow_angry": 0.0}),
            (90, {"face.brow_up": 0.3, "face.smile": 0.4, "face.mouth_open": 0.0, "face.blink_L": 0, "face.blink_R": 0}),
            (92, {"face.blink_L": 1.0, "face.blink_R": 1.0}, FAST),
            (95, {"face.blink_L": 0.0, "face.blink_R": 0.0}),
        ]
    )
    c.events += [(22, "grab", {"hand": "R"}), (35, "pluck", {"hand": "R"}), (64, "release", {"hand": "R"})]
    c.extras["leaf"] = LEAF
    c.extras["noBlink"] = [[88 / L.FPS, 97 / L.FPS]]
    return c


# ---------------------------------------------------------------------------------
# read_point (reader): seated on the matchbox, head down over the recipe card in the left
# hand, eyes scanning, one nod. Looks up; the elbow cocks back (anticipation), then a
# thrusting point with a lean, overshoot and recoil, two emphatic beats; the card hand
# drops a little as he points. Back to the card; a "hmm" head tilt; pushes his glasses up.
# Feet dangle over the front edge, mostly still, one idle swing.
# ---------------------------------------------------------------------------------
def clip_read_point():
    N = 150
    c = Clip("read_point", N)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "chest", "R": "chest"}
    sit = {"hips.loc": (0.0, 0.006, -0.0255), "hips": (-26, 0, 0), "spine_01": (16, 0, 0), "spine_02": (13, 0, 0), "chest": (9, 0, 0), "neck": (4, 0, 0), "head": (16, 1, 0)}
    c.poses(
        [
            (0, sit, EASE),
            (10, {"head": (18, 1, 3)}, EASE),
            (20, {"head": (17, 0, -3)}, EASE),
            (24, {"head": (21, 0, -2), "neck": (6, 0, 0)}, EASE),
            (28, {"head": (16, 1, -1), "neck": (4, 0, 0)}, EASE),
            (34, {"spine_02": (11, 0, -2), "chest": (6, 0, -3), "neck": (-4, 0, -6), "head": (-4, -2, -12)}, EASE),
            (39, {"spine_02": (13, 0, 2), "chest": (8, 1, 6), "neck": (-2, 0, -4)}, EASE),
            (44, {"hips": (-24, 0, -9), "spine_01": (19, 0, -7), "spine_02": (12, 0, -10), "chest": (2, -2, -15), "neck": (-8, 0, -8), "head": (-8, -4, -12)}, FAST),
            (47, {"chest": (4, -2, -12), "head": (-6, -3, -15)}, EASE),
            (54, {"chest": (1, -2, -16), "head": (-10, -4, -20)}, FAST),
            (58, {"chest": (3, -2, -13), "head": (-7, -3, -16)}, EASE),
            (63, {"chest": (1, -2, -16), "head": (-10, -4, -21)}, FAST),
            (72, {"spine_01": (16, 0, 0), "spine_02": (12, 0, -2), "chest": (5, -1, -10), "head": (-4, -3, -12)}, EASE),
            (84, {"hips": (-26, 0, 0), "spine_02": (13, 0, 0), "chest": (9, 0, 0), "neck": (4, 0, 0), "head": (17, 0, 2)}, EASE),
            (96, {"head": (21, 1, -1)}, EASE),
            (100, {"head": (16, 1, -1)}, EASE),
            (104, {"head": (20, 1, -1)}, EASE),
            (108, {"head": (12, -8, 4), "neck": (2, 0, 0)}, EASE),
            (116, {"head": (10, -9, 5)}, EASE),
            (122, {"head": (14, 0, 0), "neck": (2, 0, 0)}, EASE),
            (138, {"head": (17, 1, 1), "neck": (4, 0, 0)}, EASE),
        ]
    )
    c.lags.update({"head": 1.5, "neck": 1, "chest": 0.8})
    card = (-0.034, -0.046, -0.008)
    c.poses([(0, {"arm.L": card, "hand.L": (-60, 0, -80), "curl.L": (45, 70, 75, 80)}, EASE), (40, {"arm.L": card}, EASE), (46, {"arm.L": add(card, (0.003, 0.004, -0.006))}, FAST), (60, {"arm.L": add(card, (0.002, 0.003, -0.005))}, EASE), (80, {"arm.L": card, "hand.L": (-60, 0, -80)}, EASE), (96, {"hand.L": (-66, 8, -76)}, EASE), (112, {"hand.L": (-60, 0, -80), "curl.L": (45, 70, 75, 80)}, EASE), (116, {"curl.L": (55, 65, 75, 80)}, FAST), (120, {"curl.L": (45, 70, 75, 80)}, EASE)])
    rest_r = MX((-0.032, -0.012, -0.022))
    c.poses(
        [
            (0, {"arm.R": rest_r, "hand.R": ME((0, 60, -40)), "curl.R": (40, 45, 50, 55)}, EASE),
            (34, {"arm.R": rest_r}, EASE),
            (40, {"arm.R": MX((-0.034, 0.010, -0.002)), "hand.R": ME((0, 30, 30)), "curl.R": (10, 70, 80, 85)}, EASE),
            (43, {"arm.R": MX((0.010, -0.050, 0.010)), "hand.R": ME((0, 0, -20)), "curl.R": (0, 85, 90, 95)}, FAST),
            (46, {"arm.R": MX((0.012, -0.054, 0.012))}, FAST),
            (49, {"arm.R": MX((0.004, -0.040, 0.004))}, EASE),
            (54, {"arm.R": MX((0.006, -0.046, 0.007))}, FAST),
            (58, {"arm.R": MX((0.003, -0.039, 0.003))}, EASE),
            (63, {"arm.R": MX((0.006, -0.046, 0.007))}, FAST),
            (72, {"arm.R": MX((0.0, -0.034, 0.0)), "hand.R": ME((0, 10, -20))}, EASE),
            (84, {"arm.R": rest_r, "hand.R": ME((0, 60, -40)), "curl.R": (40, 45, 50, 55)}, EASE),
            (120, {"arm.R": rest_r}, EASE),
            (126, {"arm.R": MX((-0.034, -0.036, 0.030)), "hand.R": ME((-80, 40, -90)), "curl.R": (0, 80, 85, 90)}),
            (129, {"arm.R": MX((-0.035, -0.034, 0.034))}, FAST),
            (134, {"arm.R": MX((-0.034, -0.033, 0.030))}, EASE),
            (144, {"arm.R": rest_r, "hand.R": ME((0, 60, -40)), "curl.R": (40, 45, 50, 55)}, EASE),
        ]
    )
    c.poses([(0, {"elbow.L": (1, 0.3, -0.8), "elbow.R": (-1, 0.5, -0.6)}), (40, {"elbow.R": (-0.6, 1, -0.2)}), (44, {"elbow.R": (-1, 0.3, -0.3)}), (84, {"elbow.R": (-1, 0.5, -0.6)}), (126, {"elbow.R": (-0.6, 0.2, -1)}), (144, {"elbow.R": (-1, 0.5, -0.6)})])
    c.lags.update({"arm.L": 2.5})
    dL, dR = (0.002, -0.022, -0.012, 6, -8, 0), MF((0.002, -0.020, -0.012, 8, -10, 0))
    c.poses([(0, {"foot.L": dL, "foot.R": dR}, EASE), (14, {"foot.R": dR}), (17, {"foot.R": MF((0.002, -0.022, -0.010, 8, -24, 10))}, FAST), (20, {"foot.R": dR}, EASE), (23, {"foot.R": MF((0.002, -0.022, -0.010, 8, -24, 10))}, FAST), (27, {"foot.R": dR}, EASE), (88, {"foot.L": dL}, EASE), (96, {"foot.L": (0.002, -0.027, -0.009, 6, -18, 6)}), (104, {"foot.L": (0.002, -0.020, -0.012, 6, -6, 0)}, EASE), (112, {"foot.L": dL}, EASE)])
    c.poses([(0, {"knee.L": (0.2, -1, 0.6), "knee.R": (-0.2, -1, 0.6)})])
    c.poses([(0, {"tail": (30, 30, 30, 60, 10, 40)}, EASE), (70, {"tail": (30, 24, 30, 50, 10, 30)}, EASE), (120, {"tail": (30, 34, 28, 66, 12, 50)}, EASE)])
    c.tail_lag = 4
    c.poses([(0, {"ear_01.L": (6, 0, 0), "ear_01.R": (6, 0, 0)}), (44, {"ear_01.L": (-8, 0, 4), "ear_01.R": (-5, 0, -4)}, FAST), (84, {"ear_01.L": (8, 0, 0), "ear_01.R": (6, 0, 0)}), (108, {"ear_01.L": (2, 0, 0), "ear_01.R": (10, 0, 4)}), (122, {"ear_01.L": (6, 0, 0), "ear_01.R": (6, 0, 0)})])
    c.lags.update({"ear_01.L": 3, "ear_01.R": 4})
    c.poses(
        [
            (0, {"face.brow_down": 0.4, "face.brow_up": 0.0, "face.smile": 0.1, "face.mouth_open": 0.0, "face.blink_L": 0, "face.blink_R": 0}),
            (34, {"face.brow_down": 0.0, "face.brow_up": 0.6}),
            (44, {"face.brow_up": 0.8, "face.mouth_open": 0.45, "face.smile": 0.4}, FAST),
            (54, {"face.mouth_open": 0.2}), (58, {"face.mouth_open": 0.45}), (63, {"face.mouth_open": 0.15}),
            (84, {"face.brow_down": 0.4, "face.brow_up": 0.0, "face.mouth_open": 0.0, "face.smile": 0.15}),
            (108, {"face.brow_down": 0.0, "face.brow_up": 0.5, "face.mouth_open": 0.1}),
            (120, {"face.brow_down": 0.4, "face.brow_up": 0.0, "face.mouth_open": 0.0}),
            (124, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (126, {"face.blink_L": 0.8, "face.blink_R": 0.8}, FAST), (129, {"face.blink_L": 0.0, "face.blink_R": 0.0}),
        ]
    )
    c.events += [(44, "point", {}), (126, "glasses", {})]
    c.extras.update(seated=True, noPlant=True)
    return c


# ---------------------------------------------------------------------------------
# look_around: curious scan from a weighted stance (left leg, right hand dropped). Each
# turn: blink + a small dip, the head snaps first and the neck, chest and hips follow on
# successive frames (ripple), the ears flick; holds are broken by small darts; quick in,
# slow out. A sniff on the look-up.
# ---------------------------------------------------------------------------------
def clip_look_around():
    N = 150
    c = Clip("look_around", N)
    base_body(c)
    B = {"hips.loc": (0.0035, 0.0, CROUCH), "hips": (3, -3, 3), "spine_01": (2, 1.5, -1), "spine_02": (1, 1.5, -1), "chest": (0, 1, -2), "neck": (-4, 0, 0), "head": (-2, -3, 2)}
    c.poses(
        [
            (0, B, EASE),
            (16, {"head": (1, -3, 0), "neck": (-2, 0, 0)}, EASE),
            (20, {"head": (2, -3, 1)}, EASE),
            (24, {"hips.loc": (0.0045, 0, CROUCH - 0.001), "hips": (3, -1, 12), "spine_01": (2, 1, 8), "spine_02": (1, 1, 10), "chest": (0, 2, 14), "neck": (-4, 0, 12), "head": (-6, 4, 18)}, FAST),
            (29, {"head": (-4, 5, 26)}, EASE),
            (36, {"head": (-5, 5, 28)}, FAST),
            (40, {"head": (-3, 4, 25)}, EASE),
            (46, {"hips.loc": (0.0048, 0, CROUCH - 0.0012), "chest": (-1, 2, 11), "head": (-7, 7, 28)}, EASE),
            (52, {"head": (-4, 4, 20), "neck": (-2, 0, 10)}, EASE),
            (57, {"hips.loc": (-0.0010, 0.002, CROUCH + 0.0045), "hips": (-2, -1, -8), "spine_01": (-5, 0, -6), "spine_02": (-6, 0, -7), "chest": (-9, -1, -9), "neck": (-8, 0, -8), "head": (-12, -4, -14)}, FAST),
            (62, {"head": (-18, -3, -22)}, EASE),
            (66, {"head": (-21, -4, -25)}, FAST),
            (72, {"head": (-19, -2, -21)}, EASE),
            (84, {"hips.loc": (-0.0012, 0.002, CROUCH + 0.0040), "chest": (-10, -1, -10), "head": (-13, -9, -14)}, EASE),
            (90, {"hips.loc": (-0.0008, 0.001, CROUCH + 0.0005)}, EASE),
            (94, {"head": (-14, 4, -16)}, EASE),
            (102, {"hips.loc": (0.0030, 0, CROUCH - 0.0005), "hips": (3, -3, 2), "spine_01": (2, 1.5, 0), "spine_02": (1, 1.5, 1), "chest": (0, 1, 2), "neck": (-4, 0, 2), "head": (-2, -14, 4)}, FAST),
            (108, {"head": (0, -12, 4)}, EASE),
            (118, {"head": (0, -6, -8), "neck": (-4, 0, -3), "chest": (0, 1, -3)}, FAST),
            (126, {"head": (2, -8, -5), "neck": (-4, 0, -2)}, EASE),
            (140, B, EASE),
        ]
    )
    c.lags.update({"chest": 2.5, "spine_02": 3, "spine_01": 3.5, "hips": 4, "hips.loc": 4.5})
    c.poses([(0, {"foot.L": (0.002, 0.0, 0, 9, 0, 0), "foot.R": MF((0.001, -0.006, 0, 15, 6, -3))}, EASE), (52, {"foot.L": (0.002, 0.0, 0, 9, 0, 0)}), (57, {"foot.L": (0.002, 0.0, 0, 9, 14, -6)}, FAST), (88, {"foot.L": (0.002, 0.0, 0, 9, 12, -5)}, EASE), (92, {"foot.L": (0.002, 0.0, 0, 9, 0, 0)}, EASE), (55, {"foot.R": MF((0.001, -0.006, 0, 15, 6, -3))}, EASE), (60, {"foot.R": MF((0.001, -0.006, 0, 15, 0, 0))}, EASE), (100, {"foot.R": MF((0.001, -0.006, 0, 15, 0, 0))}, EASE), (106, {"foot.R": MF((0.001, -0.006, 0, 15, 6, -3))}, EASE)])
    c.poses([(0, {"arm.L": add(ARM_HANG, (0.003, -0.004, 0.004)), "arm.R": MX(add(ARM_HANG, (0.0, 0.003, -0.003))), "hand.L": (-10, 72, -10), "hand.R": ME(HAND_HANG), "curl.L": (45, 50, 55, 60), "curl.R": (25, 35, 40, 45), "elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK)}, EASE),
             (57, {"arm.L": add(ARM_HANG, (0.004, -0.006, 0.008)), "hand.L": (-20, 70, 0)}, EASE),
             (100, {"arm.L": add(ARM_HANG, (0.003, -0.004, 0.004)), "hand.L": (-10, 72, -10)}, EASE)])
    c.lags.update({"arm.L": 5, "arm.R": 6})
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (24, {"ear_01.L": (14, 0, -8), "ear_01.R": (-6, 0, 2)}, FAST), (30, {"ear_01.L": (8, 0, -4), "ear_01.R": (-2, 0, 0)}), (57, {"ear_01.L": (-8, 0, 2), "ear_01.R": (14, 0, 8)}, FAST), (64, {"ear_01.L": (-4, 0, 2), "ear_01.R": (8, 0, 4)}), (102, {"ear_01.L": (16, 0, -4), "ear_01.R": (14, 0, 4)}, FAST), (140, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, EASE)])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 2.6})
    w0 = {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0), "nose": (0, 0, 0)}
    tw = lambda a: {"whiskers.L": (-a, 0, a * 0.6), "whiskers.R": (-a, 0, -a * 0.6), "nose": (-a * 0.8, 0, 0)}
    c.poses([(0, w0, EASE), (64, w0), (66, tw(14), FAST), (68, w0), (70, tw(12), FAST), (72, w0), (74, tw(10), FAST), (77, w0, EASE)])
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (28, {"tail": (-6, -10, 10, -20, 10, -25)}), (62, {"tail": (-6, 12, 10, 22, 10, 25)}), (108, {"tail": (-6, 0, 12, 0, 12, 0)})])
    c.tail_lag = 3
    c.poses(
        [
            (0, {"face.brow_up": 0.1, "face.blink_L": 0, "face.blink_R": 0, "face.sniff": 0}),
            (19, {"face.blink_L": 0, "face.blink_R": 0}), (21, {"face.blink_L": 1, "face.blink_R": 1}, FAST), (24, {"face.blink_L": 0, "face.blink_R": 0, "face.brow_up": 0.5}),
            (54, {"face.blink_L": 0, "face.blink_R": 0}), (56, {"face.blink_L": 1, "face.blink_R": 1}, FAST), (59, {"face.blink_L": 0, "face.blink_R": 0, "face.brow_up": 0.8}),
            (64, {"face.sniff": 0}), (66, {"face.sniff": 1}, FAST), (68, {"face.sniff": 0.2}), (70, {"face.sniff": 1}, FAST), (72, {"face.sniff": 0.2}), (74, {"face.sniff": 0.9}, FAST), (78, {"face.sniff": 0}),
            (99, {"face.blink_L": 0, "face.blink_R": 0, "face.brow_up": 0.3}), (101, {"face.blink_L": 1, "face.blink_R": 1}, FAST), (104, {"face.blink_L": 0, "face.blink_R": 0}),
            (140, {"face.brow_up": 0.1}),
        ]
    )
    c.extras["noBlink"] = [[0, N / L.FPS]]
    return c


CLIPS = [clip_idle, clip_idle_breathe, clip_walk, clip_chop, clip_carry_walk, clip_carry_stumble, clip_stir, clip_sniff, clip_taste, clip_pluck_toss, clip_read_point, clip_look_around]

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
    meta = {}
    for fn in CLIPS:
        c = fn()
        if ONLY and c.name not in ONLY.split(","):
            continue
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
    mp = args.get("--meta")
    if mp:
        L.ensure_dir(mp)
        json.dump(meta, open(mp, "w"), indent=1)
    print("ANIMS_OK", OUT, list(meta))


main()
