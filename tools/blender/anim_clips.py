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
RIG = args.get("--rig", "assets/build/anim_proxy.blend")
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
ARM_HANG = (-0.034, -0.004, -0.031)
ARM_BELLY = (-0.040, -0.016, -0.026)  # hands resting near the belly
HAND_HANG = (0, 80, 0)
HAND_BELLY = (0, 70, -60)
ELBOW_BACK = (0.5, 1.0, -0.4)
STANCE = (0.0, 0.0, 0.0, 8, 0, 0)  # left foot; right = MF
CROUCH = -0.0055  # hips drop for a relaxed stance (rest legs are near-straight)


def base_body(c):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "chest", "R": "chest"}


# ---------------------------------------------------------------------------------
# idle: relaxed, weight drifting between feet, never perfectly still
# ---------------------------------------------------------------------------------
def clip_idle():
    N = 120
    c = Clip("idle", N)
    base_body(c)
    sL, sR = (0.0, 0.0, 0, 9, 0, 0), MF((0.0, 0.004, 0, 9, 0, 0))
    c.poses(
        [
            (0, {"hips.loc": (0.0022, 0, CROUCH - 0.0004), "hips": (2, 3, 2), "spine_01": (3, -1, 0), "spine_02": (2, -1, 0), "chest": (1, -1.5, -1), "neck": (-4, 0, 0), "head": (-2, -2, 3)}, "ease"),
            (22, {"head": (-1, -1, 4)}),
            (34, {"hips.loc": (0.0012, 0, CROUCH), "hips": (2, 1.5, 1)}),
            (46, {"hips.loc": (-0.0016, 0.0004, CROUCH - 0.0006), "hips": (3, -2.5, -2), "spine_01": (3, 1, 0), "spine_02": (2, 1, 1), "chest": (2, 1.5, 1.5), "head": (-3, 3, -5)}, "ease"),
            (60, {"neck": (-5, 0, 0), "head": (-4, 3, -6)}),
            (76, {"hips.loc": (-0.0021, 0.0002, CROUCH - 0.0004), "hips": (2.5, -3, -2), "head": (-1, 1, -1)}, "ease"),
            (96, {"hips.loc": (0.0005, 0, CROUCH - 0.0002), "hips": (2, 0.5, 0.5), "spine_01": (3, 0, 0), "chest": (1.5, 0, 0), "head": (-2, -1, 2), "neck": (-4, 0, 0)}),
        ]
    )
    c.poses(
        [
            (0, {"foot.L": sL, "foot.R": sR}, "ease"),
        ]
    )
    # arms hang loosely, one hand slightly forward; tiny lagging drift
    c.poses(
        [
            (0, {"arm.L": add(ARM_HANG, (0.002, -0.004, 0.002)), "hand.L": (0, 75, -10), "arm.R": MX(add(ARM_HANG, (0.0, 0.002, 0))), "hand.R": ME((5, 80, 0)), "curl.L": (35, 40, 45, 50), "curl.R": (30, 35, 40, 50)}, "ease"),
            (50, {"arm.L": add(ARM_HANG, (0.001, -0.003, 0.0015)), "arm.R": MX(add(ARM_HANG, (0.0, 0.003, 0.0005)))}, "ease"),
            (90, {"curl.L": (40, 45, 50, 55), "curl.R": (25, 35, 40, 45)}, "ease"),
        ]
    )
    c.lags.update({"head": 4, "neck": 3, "arm.L": 5, "arm.R": 6, "chest": 2})
    c.poses([(0, {"elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK)})])
    c.poses(
        [
            (0, {"tail": (-6, 10, 20, -30, 10, 30)}, "ease"),
            (50, {"tail": (-6, -6, 22, 20, 8, -20)}, "ease"),
            (95, {"tail": (-5, 4, 20, 10, 12, 25)}, "ease"),
        ]
    )
    c.tail_lag = 3
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (40, {"ear_01.L": (-8, 0, 5)}), (70, {"ear_01.R": (6, 0, -8)})])
    c.lags.update({"ear_01.L": 6, "ear_01.R": 8})
    return c


# ---------------------------------------------------------------------------------
# walk: 20-frame cycle, stride 0.07 m -> 0.105 m/s. Feet move linearly backward during
# stance so the director's root motion plants them exactly.
# ---------------------------------------------------------------------------------
def walk_feet(c, N, stride, stance_frac=0.6, lift=0.011, heel=-14, toeoff=38, width=0.0, yaw=6):
    v = stride / N
    st = round(N * stance_frac)
    half = v * st / 2
    for s, ph in (("L", 0), ("R", N // 2)):
        sg = 1 if s == "L" else -1

        def keys(ph=ph):
            # contact at ph: y = -half (front); toe-off at ph+st: y = +half
            k = []
            add_k = lambda f, val, m: k.append(((f + ph) % N, val, m))
            return k

        f0 = ph
        ky = [
            (0, -half, "lin"),
            (st, half, "lin"),
            (st + (N - st) * 0.45, half * 0.15, "auto"),
            (N - 1.0, -half * 1.04, "ease"),
        ]
        kz = [
            (0, 0.0, "ease"),
            (st - 1, 0.0, "ease"),
            (st + (N - st) * 0.3, lift * 0.85, "auto"),
            (st + (N - st) * 0.55, lift, "ease"),
            (N - 1.5, 0.0015, "auto"),
        ]
        kroll = [
            (0, heel, "auto"),
            (2.5, 0, "ease"),
            (st * 0.62, 0, "ease"),
            (st, toeoff, "auto"),
            (st + (N - st) * 0.35, 18, "auto"),
            (st + (N - st) * 0.75, -6, "auto"),
            (N - 0.5, heel * 0.9, "auto"),
        ]
        ktoe = [(0, 6, "auto"), (3, 0, "ease"), (st * 0.9, -12, "auto"), (st + 2, -10, "auto"), (st + (N - st) * 0.6, 14, "auto"), (N - 1, 8, "auto")]
        shift = lambda ks: [((f + ph) % N, val, m) for f, val, m in ks]
        cy, cz, cr, ct = (Curve(shift(k), N) for k in (ky, kz, kroll, ktoe))
        xoff = sg * width

        def foot(fr, cy=cy, cz=cz, cr=cr, ct=ct, sg=sg, xoff=xoff):
            return (xoff, cy(fr), cz(fr), yaw * sg, cr(fr), ct(fr))

        c.fn(f"foot.{s}", foot)
    c.extras["rootSpeed"] = v * L.FPS
    c.extras["stride"] = stride
    c.extras["contacts"] = {"L": 0, "R": N // 2}


def clip_walk():
    N = 20
    c = Clip("walk", N)
    base_body(c)
    walk_feet(c, N, 0.07)
    h = N // 2
    # body: contact(0) down(2.5) passing(5) up(7.5) contact(10) ...
    c.poses(
        [
            (0, {"hips.loc": (0.0, 0, CROUCH - 0.0010), "hips": (5, 1, -7)}),
            (2.5, {"hips.loc": (0.0016, 0, CROUCH - 0.0034)}, "ease"),
            (5, {"hips.loc": (0.0026, 0, CROUCH + 0.0002), "hips": (5, -3, 0)}),
            (7.5, {"hips.loc": (0.0014, 0, CROUCH + 0.0012)}, "ease"),
            (10, {"hips.loc": (0.0, 0, CROUCH - 0.0010), "hips": (5, -1, 7)}),
            (12.5, {"hips.loc": (-0.0016, 0, CROUCH - 0.0034)}, "ease"),
            (15, {"hips.loc": (-0.0026, 0, CROUCH + 0.0002), "hips": (5, 3, 0)}),
            (17.5, {"hips.loc": (-0.0014, 0, CROUCH + 0.0012)}, "ease"),
        ]
    )
    # spine counter-rotates the pelvis; chest leads the arms; head stabilises
    c.poses(
        [
            (0, {"spine_01": (2, -0.5, 3), "spine_02": (2, -0.5, 3), "chest": (1, -1, 4), "neck": (-3, 0, -2), "head": (-4, 1, -2)}),
            (2.5, {"spine_01": (3.5, 0, 2), "chest": (2.5, -0.5, 3), "head": (-6, 0.5, -1.5)}),
            (5, {"spine_01": (2, 1, 0), "spine_02": (2, 0.5, 0), "chest": (1, 1, 0), "neck": (-3, 0, 0), "head": (-3, -0.5, 0)}),
            (10, {"spine_01": (2, 0.5, -3), "spine_02": (2, 0.5, -3), "chest": (1, 1, -4), "neck": (-3, 0, 2), "head": (-4, -1, 2)}),
            (12.5, {"spine_01": (3.5, 0, -2), "chest": (2.5, 0.5, -3), "head": (-6, -0.5, 1.5)}),
            (15, {"spine_01": (2, -1, 0), "spine_02": (2, -0.5, 0), "chest": (1, -1, 0), "neck": (-3, 0, 0), "head": (-3, 0.5, 0)}),
        ]
    )
    # arms swing opposite the legs (L foot forward at 0 -> R arm forward)
    fwd, back = (0.002, -0.009, 0.004), (0.001, 0.008, 0.002)
    c.poses(
        [
            (0, {"arm.L": add(ARM_HANG, back), "arm.R": MX(add(ARM_HANG, fwd)), "hand.L": (-15, 75, 0), "hand.R": ME((25, 70, 0))}),
            (5, {"arm.L": add(ARM_HANG, (0.002, 0, 0.0)), "arm.R": MX(add(ARM_HANG, (0.002, 0, 0.0)))}),
            (10, {"arm.L": add(ARM_HANG, fwd), "arm.R": MX(add(ARM_HANG, back)), "hand.L": (25, 70, 0), "hand.R": ME((-15, 75, 0))}),
            (15, {"arm.L": add(ARM_HANG, (0.002, 0, 0.0)), "arm.R": MX(add(ARM_HANG, (0.002, 0, 0.0)))}),
        ]
    )
    c.poses([(0, {"curl.L": (40, 45, 50, 55), "curl.R": (40, 45, 50, 55), "elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK)})])
    c.lags.update({"arm.L": 2, "arm.R": 2, "hand.L": 3, "hand.R": 3, "head": 1.5})
    # tail swings opposite the hips with a lagging ripple
    c.poses([(0, {"tail": (-4, 6, 16, 14, 10, 20)}), (10, {"tail": (-4, -6, 16, -14, 10, -20)})])
    c.tail_lag = 1.5
    c.poses([(0, {"ear_01.L": (4, 0, 0), "ear_01.R": (4, 0, 0)}), (3, {"ear_01.L": (-6, 0, 0), "ear_01.R": (-6, 0, 0)}), (10, {"ear_01.L": (4, 0, 0), "ear_01.R": (4, 0, 0)}), (13, {"ear_01.L": (-6, 0, 0), "ear_01.R": (-6, 0, 0)})])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 2.5})
    return c


# ---------------------------------------------------------------------------------
# chop: two-handed knife. Wind-up over the right shoulder (weight to the right foot,
# trunk twisted and leaning back), decisive 6-frame downstroke on an arc, the edge stops
# dead on the board (broken tangent), the body keeps going (overlap), settle, lift.
# Geometry (root space = counter top): board top BT, knife edge 0.032 below the handle
# axis, blade from 0.03 to 0.13 m along the tool's forward axis.
# ---------------------------------------------------------------------------------
BT = 0.018  # cutting-board top above the counter
KNIFE_DROP = 0.032


def clip_chop():
    N = 40
    c = Clip("chop", N)
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.grips = {"R": dict(offset=(0, 0, 0), roll=-90), "L": dict(offset=(0, 0.027, 0), roll=90)}
    c.tool_side, c.tool_name = "R", "knife"
    Z = BT + KNIFE_DROP
    C = (0.0, -0.047, Z, 0, 0, 0)
    c.poses(
        [
            (0, {"tool": (C, "hit")}),
            (8, {"tool": (0.0, -0.048, Z, 0, 0, 0)}, "ease"),
            (12, {"tool": (-0.004, -0.046, Z + 0.006, -8, 0, -2)}, "ease"),
            (20, {"tool": (-0.030, -0.040, Z + 0.050, -32, 0, -12)}),
            (28, {"tool": (-0.046, -0.024, Z + 0.080, -56, 0, -20)}),
            (31, {"tool": (-0.049, -0.019, Z + 0.085, -62, 0, -22)}, "ease"),
            (34, {"tool": (-0.051, -0.014, Z + 0.088, -68, 0, -24)}, "ease"),
            (37.5, {"tool": (-0.024, -0.050, Z + 0.044, -20, 0, -9)}, "fast"),
        ]
    )
    # trunk: contact = folded forward over the board; top = coiled back and right
    c.poses(
        [
            (0, {"hips.loc": (0.0015, 0.007, -0.013), "hips": (20, 1, 2), "spine_01": (9, 0, 1), "spine_02": (7, 0, 1), "chest": (5, 0, 1), "neck": (-10, 0, 0), "head": (-12, 0, 0)}, "hit"),
            (3, {"hips.loc": (0.0015, 0.0075, -0.0155), "spine_01": (11, 0, 1), "spine_02": (9, 0, 1), "chest": (8, 0, 1), "neck": (-6, 0, 0), "head": (-5, 1, 0)}),
            (8, {"hips.loc": (0.0012, 0.007, -0.0135), "hips": (19, 1, 2), "spine_01": (9, 0, 1), "spine_02": (7, 0, 1), "chest": (5, 0, 1), "neck": (-10, 0, 0), "head": (-12, -1, 0)}, "ease"),
            (20, {"hips.loc": (-0.0018, 0.004, -0.008), "hips": (9, -2, -6), "spine_01": (3, -1, -4), "spine_02": (2, -1, -4), "chest": (1, -2, -6), "neck": (-4, 0, 4), "head": (-8, 0, 6)}),
            (31, {"hips.loc": (-0.0032, 0.003, -0.0045), "hips": (-1, -3, -11), "spine_01": (-4, -2, -6), "spine_02": (-4, -2, -6), "chest": (-5, -3, -8), "neck": (0, 1, 8), "head": (-4, 2, 10)}, "ease"),
            (34, {"hips.loc": (-0.0036, 0.0035, -0.0035), "hips": (-3, -3.5, -13), "spine_01": (-6, -2, -7), "spine_02": (-6, -2, -7), "chest": (-8, -3, -9), "neck": (2, 1, 9), "head": (-2, 2, 11)}, "ease"),
            (37.5, {"hips.loc": (-0.0005, 0.0055, -0.010), "hips": (12, 0, -4), "spine_01": (6, 0, -2), "spine_02": (5, 0, -2), "chest": (4, 0, -3), "neck": (-6, 0, 3), "head": (-8, 0, 3)}, "fast"),
        ]
    )
    sL = (0.007, -0.002, 0, 12, 0, 0)
    sR = MF((0.007, 0.007, 0, 14, 0, 0))
    c.poses(
        [
            (0, {"foot.L": sL, "foot.R": sR}),
            (28, {"foot.L": sL}),
            (33, {"foot.L": (0.007, -0.002, 0, 12, 9, -4)}, "ease"),
            (37, {"foot.L": sL}, "fast"),
        ]
    )
    c.poses([(0, {"elbow.L": (1.0, 0.4, -0.6), "elbow.R": (-1.0, 0.4, -0.6)}), (31, {"elbow.L": (0.6, 0.6, -1.0), "elbow.R": (-1.0, 0.2, -0.2)})])
    c.poses([(0, {"curl.L": (70, 75, 80, 85), "curl.R": (70, 75, 80, 85)})])
    # secondary: ears/tail follow the trunk with lag
    c.poses(
        [
            (0, {"ear_01.L": (6, 0, 0), "ear_01.R": (6, 0, 0), "ear_02.L": (4, 0, 0), "ear_02.R": (4, 0, 0)}),
            (3, {"ear_01.L": (24, 0, -4), "ear_01.R": (22, 0, 5), "ear_02.L": (22, 0, 0), "ear_02.R": (20, 0, 0)}),
            (9, {"ear_01.L": (2, 0, 0), "ear_01.R": (3, 0, 0), "ear_02.L": (-4, 0, 0), "ear_02.R": (-3, 0, 0)}),
            (24, {"ear_01.L": (-6, 0, 4), "ear_01.R": (-8, 0, -4), "ear_02.L": (-4, 0, 0), "ear_02.R": (-5, 0, 0)}),
            (35, {"ear_01.L": (-14, 0, 6), "ear_01.R": (-12, 0, -6), "ear_02.L": (-10, 0, 0), "ear_02.R": (-10, 0, 0)}),
        ]
    )
    c.lags.update({"ear_01.L": 1, "ear_01.R": 1.5, "ear_02.L": 2, "ear_02.R": 2.5})
    c.poses(
        [
            (0, {"tail": (-2, 4, 22, 10, 10, 20)}),
            (6, {"tail": (-8, 2, 26, 4, 14, 8)}),
            (32, {"tail": (6, -14, 14, -26, 6, -30)}, "ease"),
        ]
    )
    c.tail_lag = 1.6
    c.poses([(0, {"jaw": (0, 0, 0)}), (2, {"jaw": (6, 0, 0)}), (8, {"jaw": (0, 0, 0)})])
    c.poses(
        [
            (0, {"face.brow_angry": 0.7, "face.mouth_open": 0.1, "face.cheek_puff": 0.0}),
            (6, {"face.brow_angry": 0.5, "face.mouth_open": 0.25}),
            (24, {"face.brow_angry": 0.2, "face.mouth_open": 0.0, "face.cheek_puff": 0.0}),
            (32, {"face.brow_angry": 0.6, "face.cheek_puff": 0.7}),
            (37, {"face.cheek_puff": 0.2}),
        ]
    )
    c.events.append((0, "contact", {"bone": "prop.R"}))
    c.extras["board"] = BT
    return c


# ---------------------------------------------------------------------------------
# footstep generator: planted feet drift backward at the root speed v(f) so the
# director's root motion pins them to the world; swings arc between explicit landings.
# plan[side] = [(lift_f, land_f, land_y, lift_h, ease_pow)], init[side] = y at frame 0
# ---------------------------------------------------------------------------------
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
# carry_walk: load balanced on head and hands, heavier and shorter-stepped than walk
# ---------------------------------------------------------------------------------
CARRY_N = 24
CARRY_STRIDE = 0.06
CARRY_V = CARRY_STRIDE / CARRY_N
CARRY_HALF = CARRY_V * 14 / 2
CARRY_ARM = (-0.030, -0.004, 0.036)  # wrists up at the sides of the head (chest space)
CARRY_HAND = (0, -75, 0)  # palm up-ish, fingers back over the load


def carry_base(c):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "chest", "R": "chest"}
    c.poses([(0, {"elbow.L": (1, 0.2, -0.3), "elbow.R": (-1, 0.2, -0.3), "curl.L": (55, 60, 65, 70), "curl.R": (55, 60, 65, 70)})])


def clip_carry_walk():
    N = CARRY_N
    c = Clip("carry_walk", N)
    carry_base(c)
    plan = {"L": [(14, 24, -CARRY_HALF, 0.0085, 2.2)], "R": [(2, 12, -CARRY_HALF, 0.0085, 2.2)]}
    footsteps(c, N, lambda f: CARRY_V, plan, {"L": -CARRY_HALF, "R": -CARRY_HALF + 12 * CARRY_V}, True, yaw=8, width=0.003)
    c.extras["rootSpeed"] = CARRY_V * L.FPS
    d = CROUCH - 0.004
    c.poses(
        [
            (0, {"hips.loc": (0.0004, 0, d - 0.0012), "hips": (9, 1.5, -5)}),
            (3, {"hips.loc": (0.0018, 0, d - 0.0042)}, "ease"),
            (6, {"hips.loc": (0.0028, 0, d - 0.0002), "hips": (9, -2.5, 0)}),
            (9, {"hips.loc": (0.0016, 0, d + 0.0010)}, "ease"),
            (12, {"hips.loc": (-0.0004, 0, d - 0.0012), "hips": (9, -1.5, 5)}),
            (15, {"hips.loc": (-0.0018, 0, d - 0.0042)}, "ease"),
            (18, {"hips.loc": (-0.0028, 0, d - 0.0002), "hips": (9, 2.5, 0)}),
            (21, {"hips.loc": (-0.0016, 0, d + 0.0010)}, "ease"),
        ]
    )
    c.poses(
        [
            (0, {"spine_01": (0, -1, 3), "spine_02": (-1, -1, 2), "chest": (-3, -1, 2), "neck": (-2, 0, -1), "head": (6, 2, -2)}),
            (3, {"spine_01": (2, 0, 2), "chest": (-1, 0, 1), "head": (8, 1, -1)}),
            (6, {"spine_01": (0, 1.5, 0), "spine_02": (-1, 1, 0), "chest": (-3, 1, 0), "neck": (-2, 0, 0), "head": (6, -1, 0)}),
            (12, {"spine_01": (0, 1, -3), "spine_02": (-1, 1, -2), "chest": (-3, 1, -2), "neck": (-2, 0, 1), "head": (6, -2, 2)}),
            (15, {"spine_01": (2, 0, -2), "chest": (-1, 0, -1), "head": (8, -1, 1)}),
            (18, {"spine_01": (0, -1.5, 0), "spine_02": (-1, -1, 0), "chest": (-3, -1, 0), "neck": (-2, 0, 0), "head": (6, 1, 0)}),
        ]
    )
    # load inertia: hands sink a beat after the body drops
    c.poses(
        [
            (0, {"arm.L": add(CARRY_ARM, (0, 0, 0.0)), "arm.R": MX(add(CARRY_ARM, (0, 0, 0.0))), "hand.L": CARRY_HAND, "hand.R": ME(CARRY_HAND)}),
            (4, {"arm.L": add(CARRY_ARM, (0, 0, 0.0022)), "arm.R": MX(add(CARRY_ARM, (0, 0, 0.0018)))}),
            (12, {"arm.L": add(CARRY_ARM, (0, 0, 0.0)), "arm.R": MX(add(CARRY_ARM, (0, 0, 0.0)))}),
            (16, {"arm.L": add(CARRY_ARM, (0, 0, 0.0018)), "arm.R": MX(add(CARRY_ARM, (0, 0, 0.0022)))}),
        ]
    )
    c.poses([(0, {"tail": (-2, 5, 18, 12, 10, 18)}), (12, {"tail": (-2, -5, 18, -12, 10, -18)})])
    c.tail_lag = 1.8
    c.poses([(0, {"ear_01.L": (-18, 0, 6), "ear_01.R": (-18, 0, -6), "ear_02.L": (-10, 0, 0), "ear_02.R": (-10, 0, 0)}), (4, {"ear_01.L": (-12, 0, 6), "ear_01.R": (-12, 0, -6)}), (12, {"ear_01.L": (-18, 0, 6), "ear_01.R": (-18, 0, -6)}), (16, {"ear_01.L": (-12, 0, 6), "ear_01.R": (-12, 0, -6)})])
    c.lags.update({"ear_01.L": 1, "ear_01.R": 1.5})
    c.poses([(0, {"face.brow_angry": 0.25, "face.cheek_puff": 0.1}), (4, {"face.cheek_puff": 0.35}), (12, {"face.cheek_puff": 0.1}), (16, {"face.cheek_puff": 0.35})])
    return c


# ---------------------------------------------------------------------------------
# carry_stumble: the left toe catches mid-swing, body and load lurch forward, two
# frantic catch steps, over-correction back, a head shake, then back into carry_walk.
# ---------------------------------------------------------------------------------
def clip_carry_stumble():
    N = 60
    c = Clip("carry_stumble", N, loop=False)
    carry_base(c)
    v = Curve([(0, CARRY_V), (13, CARRY_V, "ease"), (16, CARRY_V * 0.45), (20, CARRY_V * 1.75), (24, CARRY_V * 1.8), (29, CARRY_V * 0.35), (35, CARRY_V * 0.25, "ease"), (44, CARRY_V * 0.8), (52, CARRY_V, "ease"), (60, CARRY_V, "ease")])
    plan = {
        "L": [(14, 21, -0.033, 0.0035, 3.2), (28, 35, -0.012, 0.006, 2.0), (49, 60, -CARRY_HALF, 0.0085, 2.2)],
        "R": [(2, 12, -CARRY_HALF, 0.0085, 2.2), (20, 26, -0.030, 0.0075, 1.6), (37, 48, -CARRY_HALF, 0.0085, 2.2)],
    }
    footsteps(c, N, v, plan, {"L": -CARRY_HALF, "R": -CARRY_HALF + 12 * CARRY_V}, False, yaw=8, width=0.003)
    d = CROUCH - 0.004
    P0 = {"hips.loc": (0.0004, 0, d - 0.0012), "hips": (9, 1.5, -5), "spine_01": (0, -1, 3), "spine_02": (-1, -1, 2), "chest": (-3, -1, 2), "neck": (-2, 0, -1), "head": (6, 2, -2)}
    c.poses(
        [
            (0, P0),
            (6, {"hips.loc": (0.0028, 0, d - 0.0002), "hips": (9, -2.5, 0), "spine_01": (0, 1.5, 0), "chest": (-3, 1, 0), "head": (6, -1, 0)}),
            (12, {"hips.loc": (-0.0004, 0, d - 0.0012), "hips": (9, -1.5, 5), "head": (6, -2, 2)}),
            (15, {"hips.loc": (-0.0018, -0.001, d - 0.0040), "hips": (12, -1, 5), "spine_01": (3, 0, -2), "chest": (0, 0, -1), "head": (4, 0, 1)}),
            (18, {"hips.loc": (-0.0010, -0.006, d - 0.0080), "hips": (24, 2, 2), "spine_01": (10, 0, 0), "spine_02": (9, 0, 0), "chest": (8, 2, 0), "neck": (-8, 0, 0), "head": (-12, 3, 2)}),
            (21, {"hips.loc": (0.0012, -0.008, d - 0.0095), "hips": (26, 3, -2), "spine_01": (12, 1, 0), "spine_02": (10, 1, 0), "chest": (10, 2, 0), "neck": (-10, 0, 0), "head": (-14, 2, 0)}),
            (25, {"hips.loc": (-0.0015, -0.005, d - 0.0060), "hips": (17, -2, 4), "spine_01": (6, -1, 0), "spine_02": (5, 0, 0), "chest": (4, -1, 0), "neck": (-6, 0, 0), "head": (-6, -2, 0)}),
            (31, {"hips.loc": (0.0010, 0.004, d - 0.0010), "hips": (-2, 2, -2), "spine_01": (-6, 1, 0), "spine_02": (-6, 0, 0), "chest": (-7, 1, 0), "neck": (2, 0, 0), "head": (10, 1, 0)}, "ease"),
            (36, {"hips.loc": (0.0016, 0.001, d - 0.0030), "hips": (12, 1, -2), "spine_01": (2, 0, 0), "spine_02": (0, 0, 0), "chest": (-1, 0, 0), "head": (4, 0, 0)}),
            (42, {"hips.loc": (-0.0010, 0, d - 0.0010), "hips": (8, -1, 2), "spine_01": (0, 0, 1), "chest": (-3, 0, 1), "neck": (-2, 0, 0), "head": (6, 0, 0)}, "ease"),
            (45, {"head": (6, 3, 12), "neck": (-2, 0, 4)}, "ease"),
            (48, {"hips.loc": (-0.0018, 0, d - 0.0030), "head": (6, -3, -12), "neck": (-2, 0, -4)}, "ease"),
            (51, {"head": (6, 2, 8), "neck": (-2, 0, 3)}, "ease"),
            (54, {"hips.loc": (0.0028, 0, d - 0.0002), "hips": (9, -2.5, 0), "spine_01": (0, 1.5, 0), "spine_02": (-1, 1, 0), "chest": (-3, 1, 0), "head": (6, -2, -3), "neck": (-2, 0, -1)}),
            (60, P0, "ease"),
        ]
    )
    A0 = {"arm.L": CARRY_ARM, "arm.R": MX(CARRY_ARM), "hand.L": CARRY_HAND, "hand.R": ME(CARRY_HAND)}
    c.poses(
        [
            (0, A0),
            (15, A0),
            (19, {"arm.L": add(CARRY_ARM, (0.002, -0.010, 0.001)), "arm.R": MX(add(CARRY_ARM, (0.0, -0.012, -0.001))), "hand.L": (20, -75, 0), "hand.R": ME((25, -75, 0))}),
            (23, {"arm.L": add(CARRY_ARM, (0.003, -0.014, -0.002)), "arm.R": MX(add(CARRY_ARM, (0.001, -0.016, -0.003)))}),
            (30, {"arm.L": add(CARRY_ARM, (0.0, 0.006, 0.002)), "arm.R": MX(add(CARRY_ARM, (0.0, 0.007, 0.003))), "hand.L": (-15, -75, 0), "hand.R": ME((-12, -75, 0))}),
            (37, {"arm.L": add(CARRY_ARM, (0.0, -0.002, 0.0)), "arm.R": MX(add(CARRY_ARM, (0.0, -0.002, 0.0)))}),
            (44, A0, "ease"),
            (60, A0, "ease"),
        ]
    )
    c.lags.update({"arm.L": 1.5, "arm.R": 2.0})
    c.poses(
        [
            (0, {"tail": (-2, 5, 18, 12, 10, 18)}),
            (20, {"tail": (14, -6, 28, 10, 20, 30)}),
            (30, {"tail": (-10, 12, 10, -20, 0, -30)}),
            (42, {"tail": (-2, -8, 16, 18, 10, 20)}),
            (60, {"tail": (-2, 5, 18, 12, 10, 18)}),
        ]
    )
    c.tail_lag = 1.6
    c.poses(
        [
            (0, {"ear_01.L": (-18, 0, 6), "ear_01.R": (-18, 0, -6), "ear_02.L": (-10, 0, 0), "ear_02.R": (-10, 0, 0)}),
            (19, {"ear_01.L": (-34, 0, 12), "ear_01.R": (-30, 0, -14), "ear_02.L": (-22, 0, 0), "ear_02.R": (-20, 0, 0)}),
            (24, {"ear_01.L": (20, 0, -2), "ear_01.R": (24, 0, 4), "ear_02.L": (20, 0, 0), "ear_02.R": (22, 0, 0)}),
            (33, {"ear_01.L": (-24, 0, 8), "ear_01.R": (-20, 0, -8)}),
            (46, {"ear_01.L": (-8, 0, 16), "ear_01.R": (-12, 0, -4)}),
            (50, {"ear_01.L": (-12, 0, 2), "ear_01.R": (-8, 0, -16)}),
            (60, {"ear_01.L": (-18, 0, 6), "ear_01.R": (-18, 0, -6), "ear_02.L": (-10, 0, 0), "ear_02.R": (-10, 0, 0)}),
        ]
    )
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2, "ear_02.L": 2.5, "ear_02.R": 3})
    c.poses(
        [
            (0, {"face.brow_angry": 0.25, "face.brow_up": 0.0, "face.mouth_open": 0.0, "face.cheek_puff": 0.1}),
            (16, {"face.brow_angry": 0.0, "face.brow_up": 0.9, "face.mouth_open": 0.7, "face.cheek_puff": 0.0}),
            (26, {"face.brow_up": 1.0, "face.mouth_open": 0.5}),
            (36, {"face.brow_up": 0.6, "face.mouth_open": 0.1, "face.cheek_puff": 0.6}),
            (44, {"face.cheek_puff": 0.0, "face.brow_up": 0.2}),
            (60, {"face.brow_angry": 0.25, "face.brow_up": 0.0, "face.mouth_open": 0.0, "face.cheek_puff": 0.1}),
        ]
    )
    c.events += [(16, "trip", {"foot": "L"}), (21, "catch", {"foot": "L"})]
    return c


# ---------------------------------------------------------------------------------
# stir: chef on the crate, spoon two-handed in the pot. The hips lead a circle, the
# chest follows, the hands follow the chest and the spoon bowl drags last through the
# stew. The push stroke (away from the body) is slow and effortful, the pull is quick.
# Root space = crate top; pot centre POT, rim height RIM (sent to the director).
# ---------------------------------------------------------------------------------
POT = (0.0, -0.116)
RIM = 0.085
SPOON_LEN = 0.085  # grip -> bowl centre (spoon ~0.16 m overall)


def tool_from_dir(pos, d, hint):
    import anim_lib as AL
    from mathutils import Vector as V

    F = AL.frame_from(V(d), V(hint))
    F0 = AL.frame_from(V((0, -1, 0)), V((0, 0, 1)))
    q = (F @ F0.transposed()).to_quaternion()
    e = q.to_euler("XYZ")
    return tuple(pos) + tuple(math.degrees(a) for a in e)


def warp(u, a=0.07):
    """non-uniform phase: slow push (away), quicker pull back"""
    return u + a * math.sin(2 * math.pi * u)


def clip_stir():
    N = 54
    c = Clip("stir", N)
    c.arm_mode = {"L": "grip", "R": "grip"}
    c.grips = {"R": dict(offset=(0, 0, 0), roll=-90), "L": dict(offset=(0, 0.032, 0), roll=90)}
    c.tool_side, c.tool_name = "R", "spoon"
    bowl_c = Vector((POT[0] + 0.006, POT[1] + 0.008, 0.032))
    hand_c = Vector((-0.012, -0.046, 0.090))

    def phase(fr, lag):
        u = ((fr - lag) / N) % 1.0
        return 2 * math.pi * warp(u)

    def tool(fr):
        pb = phase(fr, 5.0)  # bowl drags behind everything
        ph = phase(fr, 3.0)
        B = bowl_c + Vector((0.026 * math.cos(pb), 0.020 * math.sin(pb), 0.004 * math.sin(pb)))
        H = hand_c + Vector((0.011 * math.cos(ph), 0.008 * math.sin(ph), 0.003 * math.sin(ph + 0.6)))
        d = (B - H).normalized()
        G = B - d * SPOON_LEN
        return tool_from_dir(G, d, (0, 1, 0.3))

    c.fn("tool", tool)

    def body(fr):
        p = phase(fr, 0.0)
        return p

    # hips lead the circle (sampled with no lag), chest lags 1.5 frames, head stabilises
    def hips_loc(fr):
        p = phase(fr, 0.0)
        push = 0.5 + 0.5 * math.sin(p)  # 1 at the far side of the circle
        return (0.0032 * math.cos(p), -0.0028 * math.sin(p), CROUCH - 0.004 - 0.0012 * push)

    def hips_rot(fr):
        p = phase(fr, 0.0)
        return (10 + 4 * math.sin(p), -3 * math.cos(p), 5 * math.cos(p + 0.4))

    def chest(fr):
        p = phase(fr, 1.5)
        return (4 + 3 * math.sin(p), -2.5 * math.cos(p), -4 * math.cos(p + 0.4))

    def spine(fr):
        p = phase(fr, 0.8)
        return (5 + 2 * math.sin(p), -1.5 * math.cos(p), -2 * math.cos(p + 0.4))

    def head(fr):
        p = phase(fr, 3.5)
        return (-6 - 3 * math.sin(p), 2 * math.cos(p), -3 * math.cos(p))

    c.fn("hips.loc", hips_loc)
    c.fn("hips", hips_rot)
    c.fn("spine_01", spine)
    c.fn("spine_02", spine)
    c.fn("chest", chest)
    c.fn("head", head)
    c.poses([(0, {"neck": (-8, 0, 0)})])
    sL = (0.004, 0.003, 0, 10, 0, 0)
    sR = MF((0.004, -0.002, 0, 10, 0, 0))

    def foot_roll(fr, side):
        p = phase(fr, 0.0)
        # weight rolls onto the ball of the far foot at the far side of the circle
        k = math.cos(p) if side == "L" else -math.cos(p)
        return max(0.0, k) ** 2 * 6

    c.fn("foot.L", lambda fr: sL[:4] + (foot_roll(fr, "R"), 0))
    c.fn("foot.R", lambda fr: sR[:4] + (foot_roll(fr, "L"), 0))
    c.poses([(0, {"elbow.L": (1.0, 0.5, -0.4), "elbow.R": (-1.0, 0.5, -0.4), "curl.L": (75, 80, 85, 85), "curl.R": (75, 80, 85, 85)})])
    c.fn("tail", lambda fr: (-4, 10 * math.cos(phase(fr, 0)), 20, 18 * math.cos(phase(fr, 0) + 1.2), 10, 25 * math.cos(phase(fr, 0) + 2.0)))
    c.tail_lag = 1.4
    c.fn("ear_01.L", lambda fr: (-4 + 6 * math.sin(phase(fr, 5)), 0, 4))
    c.fn("ear_01.R", lambda fr: (-4 + 6 * math.sin(phase(fr, 6)), 0, -4))
    c.poses([(0, {"face.smile": 0.35, "face.brow_up": 0.1}), (27, {"face.smile": 0.45, "face.brow_up": 0.2})])
    c.extras.update(pot=dict(center=POT, rim=RIM), spoonLen=SPOON_LEN)
    return c


# ---------------------------------------------------------------------------------
# sniff: hands on the pot rim, lean in over the steam, three quick sniffs with nose and
# whisker twitches, a big satisfied inhale, settle back.
# ---------------------------------------------------------------------------------
def clip_sniff():
    N = 66
    c = Clip("sniff", N)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    hl = rest_hand_head = Vector((0.056, -0.003, 0.108))
    # hands grip the rim: root-space wrist targets as offsets from the rest hand head
    rimL = (0.020 - 0.056, -0.034 + 0.003, RIM + 0.004 - 0.108)
    c.poses(
        [
            (0, {"arm.L": rimL, "arm.R": MX(rimL), "hand.L": (20, 0, -80), "hand.R": ME((20, 0, -80)), "curl.L": (55, 60, 60, 65), "curl.R": (55, 60, 60, 65), "elbow.L": (1, 0.5, 0), "elbow.R": (-1, 0.5, 0)}, "ease"),
            (16, {"arm.L": add(rimL, (0, 0.0, 0.0)), "curl.L": (65, 70, 70, 75)}),
            (40, {"arm.L": add(rimL, (0, 0.0, 0.0)), "curl.L": (55, 60, 60, 65)}),
        ]
    )
    base = {"hips.loc": (0, 0.002, CROUCH - 0.002), "hips": (8, 0, 0), "spine_01": (4, 0, 0), "spine_02": (3, 0, 0), "chest": (2, 0, 0), "neck": (-6, 0, 0), "head": (-4, 0, 0)}
    c.poses(
        [
            (0, base, "ease"),
            (8, {"hips.loc": (0, 0.004, CROUCH - 0.003), "hips": (5, 0, 0), "spine_01": (2, 0, 0), "chest": (0, 0, 0), "neck": (-2, 0, 0), "head": (2, 0, 3)}, "ease"),
            (17, {"hips.loc": (0, -0.002, CROUCH - 0.0005), "hips": (14, 0, 0), "spine_01": (9, 0, 0), "spine_02": (8, 0, 0), "chest": (6, 0, 0), "neck": (-14, 0, 0), "head": (-18, 2, 0)}),
            (21, {"neck": (-12, 0, 0), "head": (-21, 2, 0)}, "fast"),
            (23, {"neck": (-14, 0, 0), "head": (-18, 2, 1)}),
            (26, {"neck": (-11, 0, 0), "head": (-22, 0, 1)}, "fast"),
            (28, {"neck": (-14, 0, 0), "head": (-18, -1, 0)}),
            (30, {"neck": (-11, 0, 0), "head": (-22, -1, 0)}, "fast"),
            (34, {"hips.loc": (0, -0.001, CROUCH + 0.0005), "hips": (12, 0, 0), "spine_01": (6, 0, 0), "spine_02": (4, 0, 0), "chest": (-2, 0, 0), "neck": (-16, 0, 0), "head": (-26, 0, 0)}, "ease"),
            (44, {"hips.loc": (0, 0.0, CROUCH - 0.0005), "chest": (-3, 0, 0), "head": (-28, 0, -2)}, "ease"),
            (54, {"hips.loc": (0, 0.003, CROUCH - 0.003), "hips": (7, 0, 0), "spine_01": (4, 0, 0), "spine_02": (3, 0, 0), "chest": (3, 0, 0), "neck": (-5, 0, 0), "head": (-2, 0, -4)}),
        ]
    )
    c.lags.update({"head": 1.0, "chest": 1.0})
    c.poses([(0, {"foot.L": (0.003, 0.003, 0, 10, 0, 0), "foot.R": MF((0.003, 0.003, 0, 10, 0, 0))}), (17, {"foot.L": (0.003, 0.003, 0, 10, 6, 0), "foot.R": MF((0.003, 0.003, 0, 10, 7, 0))}), (40, {"foot.L": (0.003, 0.003, 0, 10, 4, 0), "foot.R": MF((0.003, 0.003, 0, 10, 4, 0))}), (52, {"foot.L": (0.003, 0.003, 0, 10, 0, 0), "foot.R": MF((0.003, 0.003, 0, 10, 0, 0))})])
    w0 = {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0), "nose": (0, 0, 0)}
    tw = lambda a: {"whiskers.L": (-a, 0, a * 0.6), "whiskers.R": (-a, 0, -a * 0.6), "nose": (-a * 0.8, 0, 0)}
    c.poses([(0, w0, "ease"), (19, w0), (20, tw(14), "fast"), (22, w0), (24, tw(12), "fast"), (26, w0), (28, tw(16), "fast"), (30, w0), (36, tw(6)), (42, tw(9)), (48, w0, "ease")])
    c.poses(
        [
            (0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, "ease"),
            (15, {"ear_01.L": (14, 0, -6), "ear_01.R": (14, 0, 6)}),
            (36, {"ear_01.L": (6, 0, -2), "ear_01.R": (10, 0, 2)}),
            (52, {"ear_01.L": (-4, 0, 2), "ear_01.R": (-3, 0, -2)}),
        ]
    )
    c.lags.update({"ear_01.L": 2, "ear_01.R": 3})
    c.poses([(0, {"tail": (-6, 6, 20, 10, 10, 20)}), (20, {"tail": (-2, -6, 22, -6, 14, -10)}), (44, {"tail": (-8, 10, 16, 22, 8, 30)})])
    c.tail_lag = 2.5
    c.poses(
        [
            (0, {"face.sniff": 0.0, "face.smile": 0.2, "face.blink_L": 0.0, "face.blink_R": 0.0, "face.brow_up": 0.1}),
            (18, {"face.sniff": 0.2, "face.brow_up": 0.5}),
            (20, {"face.sniff": 1.0}, "fast"),
            (22, {"face.sniff": 0.3}),
            (24, {"face.sniff": 1.0}, "fast"),
            (26, {"face.sniff": 0.3}),
            (28, {"face.sniff": 1.0}, "fast"),
            (31, {"face.sniff": 0.4, "face.blink_L": 0.0, "face.blink_R": 0.0}),
            (36, {"face.sniff": 0.6, "face.blink_L": 0.85, "face.blink_R": 0.85, "face.smile": 0.3}),
            (46, {"face.sniff": 0.0, "face.blink_L": 0.8, "face.blink_R": 0.8, "face.smile": 0.9, "face.brow_up": 0.6}),
            (55, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 0.6, "face.brow_up": 0.2}),
        ]
    )
    c.extras["noBlink"] = [[30 / L.FPS, 56 / L.FPS]]
    c.extras["pot"] = dict(center=POT, rim=RIM)
    return c


# ---------------------------------------------------------------------------------
# taste: spoon left leaning in the pot. Hover, a quick careful dip of the right finger at
# the pot's edge, hot! shake, then a lick, eyes closed, a delighted little shimmy.
# ---------------------------------------------------------------------------------
def clip_taste():
    N = 96
    c = Clip("taste", N)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    H = Vector((0.056, -0.003, 0.108))
    rimL = (0.020 - 0.056, -0.034 + 0.003, RIM + 0.004 - 0.108)
    restR = Vector((-0.056, -0.003, 0.108))
    W = lambda p: tuple(Vector(p) - restR)  # root-space wrist -> offset for the right arm
    mouth = (-0.004, -0.050, 0.124)
    c.poses(
        [
            (0, {"arm.L": rimL, "hand.L": (20, 0, -80), "arm.R": MX(rimL), "hand.R": ME((20, 0, -80)), "curl.R": (55, 60, 60, 65)}, "ease"),
            (12, {"arm.R": W((-0.026, -0.040, 0.104)), "hand.R": ME((10, 40, -70)), "curl.R": (10, 70, 80, 85)}, "ease"),
            (18, {"arm.R": W((-0.024, -0.048, 0.098)), "hand.R": ME((50, 50, -70))}, "ease"),
            (21, {"arm.R": W((-0.020, -0.056, 0.084)), "hand.R": ME((70, 50, -70))}, "fast"),
            (23, {"arm.R": W((-0.022, -0.050, 0.100)), "hand.R": ME((40, 50, -70))}, "fast"),
            (27, {"arm.R": W((-0.036, -0.030, 0.110)), "hand.R": ME((-10, 30, -40))}),
            (29, {"arm.R": W((-0.040, -0.026, 0.104)), "hand.R": ME((-10, 60, -40))}, "fast"),
            (31, {"arm.R": W((-0.038, -0.028, 0.112)), "hand.R": ME((-10, 10, -40))}, "fast"),
            (33, {"arm.R": W((-0.040, -0.026, 0.104)), "hand.R": ME((-10, 60, -40))}, "fast"),
            (38, {"arm.R": W((-0.030, -0.040, 0.118)), "hand.R": ME((-30, -30, -60))}),
            (44, {"arm.R": W((-0.016, -0.046, 0.112)), "hand.R": ME((-40, -60, -70))}, "ease"),
            (56, {"arm.R": W((-0.016, -0.046, 0.112))}, "ease"),
            (64, {"arm.R": W((-0.030, -0.030, 0.090)), "hand.R": ME((0, 60, -30)), "curl.R": (40, 50, 55, 60)}),
            (78, {"arm.R": W((-0.026, -0.038, 0.094)), "hand.R": ME((10, 20, -60))}, "ease"),
            (88, {"arm.R": MX(rimL), "hand.R": ME((20, 0, -80)), "curl.R": (55, 60, 60, 65)}, "ease"),
            (0, {"curl.L": (55, 60, 60, 65), "elbow.L": (1, 0.5, 0), "elbow.R": (-1, 0.3, -0.6)}),
        ]
    )
    base = {"hips.loc": (0, 0.002, CROUCH - 0.002), "hips": (8, 0, 0), "spine_01": (4, 0, 0), "spine_02": (3, 0, 0), "chest": (2, 0, 0), "neck": (-6, 0, 0), "head": (-4, 0, 0)}
    c.poses(
        [
            (0, base, "ease"),
            (14, {"hips.loc": (-0.002, 0.000, CROUCH - 0.003), "hips": (11, -2, -4), "chest": (4, -2, -6), "neck": (-10, 0, -3), "head": (-12, -3, -6)}, "ease"),
            (21, {"hips.loc": (-0.002, -0.001, CROUCH - 0.004), "chest": (6, -2, -6), "head": (-14, -3, -8)}),
            (25, {"hips.loc": (0.001, 0.004, CROUCH - 0.001), "hips": (4, 2, 2), "spine_01": (0, 1, 0), "chest": (-4, 2, 4), "neck": (0, 0, 4), "head": (6, 6, 10)}, "fast"),
            (34, {"hips.loc": (0.0, 0.003, CROUCH - 0.002), "hips": (6, 0, 0), "chest": (0, 0, -4), "head": (-2, 2, -8)}, "ease"),
            (44, {"hips.loc": (0.0, 0.002, CROUCH - 0.002), "chest": (2, 0, -6), "neck": (-2, 0, -4), "head": (6, -6, -12)}, "ease"),
            (52, {"chest": (-2, 0, -2), "head": (12, -4, -4)}, "ease"),
            (60, {"hips.loc": (0.002, 0.002, CROUCH - 0.001), "hips": (5, 4, 6), "chest": (-3, 4, 6), "head": (8, 8, 4)}, "ease"),
            (66, {"hips.loc": (-0.002, 0.002, CROUCH - 0.0025), "hips": (5, -4, -6), "chest": (-3, -4, -6), "head": (8, -8, -4)}, "ease"),
            (72, {"hips.loc": (0.0015, 0.002, CROUCH - 0.001), "hips": (5, 3, 4), "chest": (-2, 3, 4), "head": (6, 5, 3)}, "ease"),
            (82, base, "ease"),
        ]
    )
    c.lags.update({"head": 1.5, "chest": 1})
    st = {"foot.L": (0.003, 0.003, 0, 10, 0, 0), "foot.R": MF((0.003, 0.003, 0, 10, 0, 0))}
    c.poses([(0, st), (60, {"foot.L": (0.003, 0.003, 0, 10, 0, 0), "foot.R": MF((0.003, 0.003, 0, 10, 8, 0))}), (66, {"foot.L": (0.003, 0.003, 0, 10, 8, 0), "foot.R": MF((0.003, 0.003, 0, 10, 0, 0))}), (74, st)])
    c.poses([(0, {"jaw": (0, 0, 0)}), (40, {"jaw": (0, 0, 0)}), (44, {"jaw": (10, 0, 0)}), (47, {"jaw": (2, 0, 0)}), (50, {"jaw": (8, 0, 0)}), (53, {"jaw": (0, 0, 0)}), (56, {"jaw": (5, 0, 0)}), (59, {"jaw": (0, 0, 0)})])
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (24, {"ear_01.L": (-25, 0, 10), "ear_01.R": (-25, 0, -10)}, "fast"), (34, {"ear_01.L": (-6, 0, 3), "ear_01.R": (-6, 0, -3)}), (52, {"ear_01.L": (8, 0, -4), "ear_01.R": (8, 0, 4)}), (80, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)})])
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2.5})
    c.poses([(0, {"tail": (-6, 6, 20, 10, 10, 20)}), (25, {"tail": (8, -10, 30, -20, 20, -40)}, "fast"), (40, {"tail": (-4, 4, 20, 10, 10, 20)}), (60, {"tail": (-2, 12, 24, 20, 14, 30)}), (66, {"tail": (-2, -12, 24, -20, 14, -30)}), (80, {"tail": (-6, 6, 20, 10, 10, 20)})])
    c.tail_lag = 1.8
    c.poses(
        [
            (0, {"face.smile": 0.2, "face.brow_up": 0.1, "face.mouth_open": 0.0, "face.blink_L": 0, "face.blink_R": 0, "face.brow_angry": 0}),
            (16, {"face.brow_up": 0.4, "face.brow_angry": 0.0}),
            (24, {"face.brow_up": 1.0, "face.mouth_open": 0.6, "face.smile": 0.0, "face.blink_L": 0.3, "face.blink_R": 0.3}, "fast"),
            (34, {"face.brow_up": 0.3, "face.mouth_open": 0.1, "face.blink_L": 0.0, "face.blink_R": 0.0}),
            (42, {"face.mouth_open": 0.35, "face.blink_L": 0.0, "face.blink_R": 0.0}),
            (46, {"face.blink_L": 0.9, "face.blink_R": 0.9, "face.smile": 0.5, "face.mouth_open": 0.1}),
            (58, {"face.blink_L": 0.95, "face.blink_R": 0.95, "face.smile": 1.0, "face.brow_up": 0.7}),
            (76, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.smile": 0.8, "face.brow_up": 0.3}),
            (90, {"face.smile": 0.3, "face.brow_up": 0.1}),
        ]
    )
    c.events += [(21, "dip", {"hand": "R"}), (44, "lick", {})]
    c.extras["noBlink"] = [[22 / L.FPS, 78 / L.FPS]]
    c.extras["pot"] = dict(center=POT, rim=RIM)
    return c


# ---------------------------------------------------------------------------------
# pluck_toss (herb): look up, crouch, stretch up on the toes to a leaf, grab, tug — it
# resists — pop! recoil back onto the heels, admire it, wind up and flick it underhand
# out over the sill edge, follow through, watch it flutter down, a satisfied nod.
# Leaf target LEAF (root space) is sent to the director, which arm-IKs to the real leaf.
# ---------------------------------------------------------------------------------
LEAF = (-0.018, -0.040, 0.168)


def clip_pluck_toss():
    N = 96
    c = Clip("pluck_toss", N)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "chest", "R": "root"}
    restR = Vector((-0.056, -0.003, 0.108))
    W = lambda p: tuple(Vector(p) - restR)
    hang = MX(ARM_HANG)
    c.poses(
        [
            (0, {"arm.R": W((-0.024, -0.010, 0.076)), "hand.R": ME((0, 80, 0)), "curl.R": (30, 35, 40, 45)}, "ease"),
            (10, {"arm.R": W((-0.026, -0.008, 0.072)), "hand.R": ME((0, 80, 10))}, "ease"),
            (17, {"arm.R": W((-0.024, -0.034, 0.140)), "hand.R": ME((-60, 10, -40)), "curl.R": (5, 5, 10, 10)}),
            (21, {"arm.R": W((LEAF[0], LEAF[1] + 0.004, LEAF[2] - 0.006)), "hand.R": ME((-80, 0, -50)), "curl.R": (0, 0, 5, 5)}, "ease"),
            (23, {"curl.R": (80, 85, 90, 90)}, "fast"),
            (27, {"arm.R": W((LEAF[0], LEAF[1] + 0.010, LEAF[2] - 0.012)), "hand.R": ME((-60, 0, -50))}, "ease"),
            (31, {"arm.R": W((LEAF[0], LEAF[1] + 0.008, LEAF[2] - 0.010))}, "ease"),
            (35, {"arm.R": W((LEAF[0] - 0.004, LEAF[1] + 0.014, LEAF[2] - 0.016))}, "ease"),
            (37, {"arm.R": W((-0.030, -0.006, 0.112)), "hand.R": ME((-20, 30, -30))}, "fast"),
            (44, {"arm.R": W((-0.022, -0.030, 0.118)), "hand.R": ME((-40, 20, -80)), "curl.R": (70, 75, 80, 85)}, "ease"),
            (54, {"arm.R": W((-0.016, -0.036, 0.122)), "hand.R": ME((-50, 10, -90))}, "ease"),
            (62, {"arm.R": W((-0.034, 0.012, 0.078)), "hand.R": ME((30, 70, 20))}, "ease"),
            (67, {"arm.R": W((-0.030, -0.030, 0.082)), "hand.R": ME((-30, 60, -20))}, "fast"),
            (68, {"curl.R": (10, 5, 5, 10)}, "fast"),
            (72, {"arm.R": W((-0.026, -0.044, 0.118)), "hand.R": ME((-70, 30, -40)), "curl.R": (0, 0, 5, 5)}),
            (82, {"arm.R": W((-0.026, -0.018, 0.090)), "hand.R": ME((0, 70, 0)), "curl.R": (25, 30, 35, 40)}, "ease"),
        ]
    )
    c.poses(
        [
            (0, {"arm.L": hang if False else ARM_HANG, "hand.L": HAND_HANG, "curl.L": (35, 40, 45, 50)}, "ease"),
            (17, {"arm.L": add(ARM_HANG, (0.010, 0.004, 0.014)), "hand.L": (0, 60, 30), "curl.L": (10, 15, 20, 25)}),
            (27, {"arm.L": add(ARM_HANG, (0.012, 0.008, 0.016))}, "ease"),
            (38, {"arm.L": add(ARM_HANG, (0.014, -0.012, 0.018)), "hand.L": (-30, 40, 0), "curl.L": (0, 0, 5, 10)}, "fast"),
            (48, {"arm.L": add(ARM_HANG, (0.002, -0.004, 0.006)), "hand.L": HAND_HANG, "curl.L": (35, 40, 45, 50)}, "ease"),
            (66, {"arm.L": add(ARM_HANG, (0.008, -0.008, 0.010)), "hand.L": (0, 60, 20)}),
            (80, {"arm.L": ARM_HANG, "hand.L": HAND_HANG}, "ease"),
        ]
    )
    c.poses([(0, {"elbow.L": ELBOW_BACK, "elbow.R": (-0.6, 0.6, -0.8)}), (21, {"elbow.R": (-1, 0.2, -0.4)}), (62, {"elbow.R": (-0.4, -0.4, -1)}), (72, {"elbow.R": (-0.6, 0.6, -0.8)})])
    c.lags.update({"arm.L": 2})
    base = {"hips.loc": (0.0, 0.0, CROUCH), "hips": (3, 0, 0), "spine_01": (0, 0, 0), "spine_02": (-1, 0, 0), "chest": (-2, 0, 0), "neck": (-4, 0, 0), "head": (-16, 2, -6)}
    c.poses(
        [
            (0, base, "ease"),
            (10, {"hips.loc": (0.0005, 0.002, CROUCH - 0.006), "hips": (12, 0, 0), "spine_01": (4, 0, 0), "spine_02": (2, 0, 0), "chest": (2, 0, 0), "neck": (-6, 0, 0), "head": (-14, 2, -4)}, "ease"),
            (17, {"hips.loc": (-0.002, -0.002, CROUCH + 0.008), "hips": (-2, -3, -4), "spine_01": (-4, -3, -4), "spine_02": (-4, -3, -3), "chest": (-6, -4, -4), "neck": (-8, 0, -2), "head": (-18, -2, -6)}),
            (21, {"hips.loc": (-0.002, -0.002, CROUCH + 0.009), "chest": (-7, -4, -5)}, "ease"),
            (27, {"hips.loc": (-0.001, 0.003, CROUCH + 0.002), "hips": (0, -2, -3), "spine_01": (-2, -2, -2), "chest": (-3, -3, -3), "head": (-14, -1, -4)}, "ease"),
            (31, {"hips.loc": (-0.001, 0.001, CROUCH + 0.004)}, "ease"),
            (35, {"hips.loc": (-0.001, 0.005, CROUCH + 0.001), "hips": (-4, -2, -3), "chest": (-6, -3, -3), "head": (-12, -2, -4)}, "ease"),
            (39, {"hips.loc": (0.0, 0.009, CROUCH - 0.004), "hips": (-8, 1, 2), "spine_01": (-6, 0, 0), "spine_02": (-6, 0, 0), "chest": (-8, 1, 2), "neck": (2, 0, 0), "head": (6, 3, 4)}, "fast"),
            (44, {"hips.loc": (0.0, 0.003, CROUCH - 0.001), "hips": (5, 0, 0), "spine_01": (2, 0, 0), "chest": (2, 0, -2), "neck": (-4, 0, -4), "head": (-4, 8, -12)}, "ease"),
            (54, {"head": (-2, 12, -14), "neck": (-3, 0, -5)}, "ease"),
            (62, {"hips.loc": (-0.002, 0.002, CROUCH - 0.003), "hips": (6, -2, -10), "spine_01": (2, -1, -6), "spine_02": (1, -1, -5), "chest": (0, -2, -6), "neck": (-4, 0, 0), "head": (2, 0, 4)}, "ease"),
            (67, {"hips.loc": (0.001, -0.002, CROUCH - 0.002), "hips": (10, 1, 6), "spine_01": (5, 1, 4), "spine_02": (4, 1, 4), "chest": (4, 1, 6), "head": (6, 0, -2)}, "fast"),
            (72, {"hips.loc": (0.001, -0.004, CROUCH - 0.002), "hips": (12, 1, 6), "chest": (6, 1, 6), "neck": (-2, 0, 0), "head": (22, 0, 0)}),
            (80, {"hips.loc": (0.0, -0.002, CROUCH - 0.001), "hips": (9, 0, 2), "chest": (4, 0, 2), "head": (28, -2, 2)}, "ease"),
            (84, {"head": (20, -2, 2)}, "ease"),
            (87, {"head": (30, -2, 2)}, "ease"),
        ]
    )
    c.lags.update({"head": 1.5, "chest": 1.0, "neck": 1.0})
    st = (0.0, 0.0, 0, 10, 0, 0)
    c.poses(
        [
            (0, {"foot.L": st, "foot.R": MF(st)}, "ease"),
            (12, {"foot.L": st, "foot.R": MF(st)}),
            (17, {"foot.L": (0.0, 0.0, 0, 10, 26, -12), "foot.R": MF((0.0, 0.0, 0, 10, 30, -14))}),
            (25, {"foot.L": (0.0, 0.0, 0, 10, 26, -12), "foot.R": MF((0.0, 0.0, 0, 10, 30, -14))}, "ease"),
            (30, {"foot.L": (0.0, 0.0, 0, 10, 12, -6), "foot.R": MF((0.0, 0.0, 0, 10, 16, -8))}),
            (37, {"foot.L": st, "foot.R": MF(st)}),
            (40, {"foot.L": (0.0, 0.0, 0, 10, -16, 0), "foot.R": MF((0.0, 0.0, 0, 10, -12, 0))}, "fast"),
            (45, {"foot.L": st, "foot.R": MF(st)}, "ease"),
        ]
    )
    c.poses([(0, {"ear_01.L": (-4, 0, 0), "ear_01.R": (-4, 0, 0)}), (18, {"ear_01.L": (-14, 0, 4), "ear_01.R": (-14, 0, -4)}), (37, {"ear_01.L": (-2, 0, 0), "ear_01.R": (-2, 0, 0)}), (40, {"ear_01.L": (18, 0, -6), "ear_01.R": (22, 0, 6)}, "fast"), (50, {"ear_01.L": (4, 0, 0), "ear_01.R": (2, 0, 0)}), (75, {"ear_01.L": (12, 0, -4), "ear_01.R": (12, 0, 4)})])
    c.lags.update({"ear_01.L": 2, "ear_01.R": 2.5})
    c.poses([(0, {"tail": (-4, 6, 18, 10, 10, 18)}), (18, {"tail": (4, -4, 10, -8, 4, -10)}), (39, {"tail": (14, 10, 30, 20, 18, 30)}, "fast"), (50, {"tail": (-6, 0, 18, 0, 10, 0)}), (66, {"tail": (2, 14, 24, 20, 12, 24)}, "fast"), (80, {"tail": (-4, 6, 18, 10, 10, 18)})])
    c.tail_lag = 1.6
    c.poses(
        [
            (0, {"face.brow_up": 0.3, "face.smile": 0.2, "face.mouth_open": 0.0, "face.brow_angry": 0.0}),
            (21, {"face.brow_up": 0.1, "face.brow_angry": 0.4, "face.mouth_open": 0.2}),
            (34, {"face.brow_angry": 0.8, "face.cheek_puff": 0.6, "face.mouth_open": 0.0}),
            (38, {"face.brow_angry": 0.0, "face.cheek_puff": 0.0, "face.brow_up": 1.0, "face.mouth_open": 0.6}, "fast"),
            (48, {"face.brow_up": 0.5, "face.smile": 0.9, "face.mouth_open": 0.1}),
            (70, {"face.smile": 0.6, "face.mouth_open": 0.3}),
            (85, {"face.brow_up": 0.3, "face.smile": 0.4, "face.mouth_open": 0.0}),
        ]
    )
    c.events += [(23, "grab", {"hand": "R"}), (37, "pluck", {"hand": "R"}), (68, "release", {"hand": "R"})]
    c.extras["leaf"] = LEAF
    return c


# ---------------------------------------------------------------------------------
# read_point (reader): seated on the matchbox, hunched over the recipe card in the left
# hand. Glances up, draws the right arm back (anticipation), jabs a point toward the
# station, two emphatic beats, back to the card; pushes his glasses up; feet idly swing.
# Root = matchbox top. Feet dangle over the front edge (not planted).
# ---------------------------------------------------------------------------------
def clip_read_point():
    N = 150
    c = Clip("read_point", N)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "chest", "R": "chest"}
    sit = {"hips.loc": (0.0, 0.006, -0.026), "hips": (-28, 0, 0), "spine_01": (16, 0, 0), "spine_02": (12, 0, 0), "chest": (8, 0, 0), "neck": (-2, 0, 0), "head": (6, 0, 0)}
    look_up = {"spine_02": (8, 0, -3), "chest": (2, 0, -6), "neck": (-8, 0, -8), "head": (-10, -2, -16)}
    c.poses(
        [
            (0, sit, "ease"),
            (24, {"head": (8, 3, 2)}, "ease"),
            (30, {"spine_02": (12, 0, 0), "chest": (8, 0, 0), "neck": (-2, 0, 0), "head": (6, 0, 0)}, "ease"),
            (36, look_up, "ease"),
            (40, {"chest": (6, -1, 6), "spine_02": (13, 0, 2)}, "ease"),
            (46, {"spine_02": (6, 0, -6), "chest": (-2, -2, -14), "neck": (-8, 0, -10), "head": (-10, -4, -18)}, "fast"),
            (52, {"chest": (0, -2, -12), "head": (-8, -3, -16)}, "ease"),
            (56, {"chest": (-3, -2, -15), "head": (-12, -4, -20)}, "fast"),
            (62, {"chest": (0, -2, -12), "head": (-8, -3, -16)}, "ease"),
            (65, {"chest": (-3, -2, -15), "head": (-12, -4, -20)}, "fast"),
            (74, {"chest": (1, -2, -12), "head": (-6, -3, -14)}, "ease"),
            (86, {"spine_02": (12, 0, 0), "chest": (8, 0, 0), "neck": (-2, 0, 0), "head": (8, 0, 2)}, "ease"),
            (104, {"head": (4, 0, 0), "neck": (-4, 0, 0)}, "ease"),
            (112, {"head": (0, 0, 0)}, "ease"),
            (120, {"head": (6, 0, 0), "neck": (-2, 0, 0)}, "ease"),
            (136, {"head": (9, -2, -2)}, "ease"),
        ]
    )
    c.lags.update({"head": 1.5, "neck": 1})
    card = (-0.022, -0.030, -0.004)
    c.poses(
        [
            (0, {"arm.L": card, "hand.L": (-60, 0, -80), "curl.L": (45, 70, 75, 80)}, "ease"),
            (40, {"arm.L": add(card, (0.002, 0.004, -0.003))}, "ease"),
            (86, {"arm.L": card}, "ease"),
        ]
    )
    rest_r = MX((-0.030, -0.010, -0.022))
    c.poses(
        [
            (0, {"arm.R": rest_r, "hand.R": ME((0, 60, -40)), "curl.R": (40, 45, 50, 55)}, "ease"),
            (32, {"arm.R": rest_r}, "ease"),
            (40, {"arm.R": MX((-0.032, 0.008, -0.004)), "hand.R": ME((0, 30, 30)), "curl.R": (10, 70, 80, 85)}, "ease"),
            (46, {"arm.R": MX((0.004, -0.040, 0.004)), "hand.R": ME((0, 0, -20)), "curl.R": (0, 80, 85, 90)}, "fast"),
            (50, {"arm.R": MX((0.002, -0.036, 0.003))}, "ease"),
            (56, {"arm.R": MX((0.004, -0.041, 0.006))}, "fast"),
            (60, {"arm.R": MX((0.002, -0.035, 0.002))}, "ease"),
            (65, {"arm.R": MX((0.005, -0.041, 0.005))}, "fast"),
            (74, {"arm.R": MX((0.0, -0.032, 0.0)), "hand.R": ME((0, 10, -20))}, "ease"),
            (86, {"arm.R": rest_r, "hand.R": ME((0, 60, -40)), "curl.R": (40, 45, 50, 55)}, "ease"),
            (100, {"arm.R": rest_r}, "ease"),
            (108, {"arm.R": MX((-0.034, -0.034, 0.030)), "hand.R": ME((-80, 40, -90)), "curl.R": (0, 80, 85, 90)}),
            (111, {"arm.R": MX((-0.036, -0.032, 0.034))}, "fast"),
            (118, {"arm.R": MX((-0.034, -0.030, 0.028))}, "ease"),
            (128, {"arm.R": rest_r, "hand.R": ME((0, 60, -40)), "curl.R": (40, 45, 50, 55)}, "ease"),
        ]
    )
    c.poses([(0, {"elbow.L": (1, 0.3, -0.8), "elbow.R": (-1, 0.5, -0.6)}), (46, {"elbow.R": (-1, 0.3, -0.3)}), (86, {"elbow.R": (-1, 0.5, -0.6)}), (108, {"elbow.R": (-0.6, 0.2, -1)}), (128, {"elbow.R": (-1, 0.5, -0.6)})])
    c.lags.update({"arm.L": 2})
    dL, dR = (0.002, -0.020, -0.014, 6, -10, 0), MF((0.002, -0.018, -0.013, 6, -10, 0))
    c.poses(
        [
            (0, {"foot.L": dL, "foot.R": dR}, "ease"),
            (18, {"foot.L": (0.002, -0.026, -0.010, 6, -20, 6)}),
            (30, {"foot.L": dL, "foot.R": MF((0.002, -0.024, -0.010, 6, -18, 4))}, "ease"),
            (48, {"foot.R": dR}, "ease"),
            (90, {"foot.L": (0.002, -0.024, -0.011, 6, -16, 4)}),
            (100, {"foot.L": dL, "foot.R": MF((0.002, -0.025, -0.010, 6, -20, 6))}),
            (112, {"foot.R": dR}, "ease"),
            (126, {"foot.L": (0.002, -0.025, -0.010, 6, -18, 4)}),
            (138, {"foot.L": dL}, "ease"),
        ]
    )
    c.poses([(0, {"knee.L": (0.2, -1, 0.6), "knee.R": (-0.2, -1, 0.6)})])
    c.poses([(0, {"tail": (30, 30, 30, 60, 10, 40)}, "ease"), (70, {"tail": (30, 24, 30, 50, 10, 30)}, "ease"), (120, {"tail": (30, 34, 28, 66, 12, 50)}, "ease")])
    c.tail_lag = 4
    c.poses([(0, {"ear_01.L": (6, 0, 0), "ear_01.R": (6, 0, 0)}), (46, {"ear_01.L": (-6, 0, 4), "ear_01.R": (-4, 0, -4)}), (86, {"ear_01.L": (8, 0, 0), "ear_01.R": (6, 0, 0)})])
    c.lags.update({"ear_01.L": 3, "ear_01.R": 4})
    c.poses(
        [
            (0, {"face.brow_down": 0.4, "face.brow_up": 0.0, "face.smile": 0.1, "face.mouth_open": 0.0}),
            (36, {"face.brow_down": 0.0, "face.brow_up": 0.6}),
            (46, {"face.brow_up": 0.8, "face.mouth_open": 0.4, "face.smile": 0.4}, "fast"),
            (56, {"face.mouth_open": 0.2}),
            (60, {"face.mouth_open": 0.45}),
            (66, {"face.mouth_open": 0.15}),
            (86, {"face.brow_down": 0.4, "face.brow_up": 0.0, "face.mouth_open": 0.0, "face.smile": 0.15}),
            (110, {"face.brow_up": 0.4, "face.brow_down": 0.0}),
            (124, {"face.brow_down": 0.4, "face.brow_up": 0.0}),
        ]
    )
    c.events += [(46, "point", {}), (108, "glasses", {})]
    c.extras.update(seated=True, noPlant=True)
    return c


# ---------------------------------------------------------------------------------
# look_around: curious scan. Each head turn starts with a little dip and blink, the head
# leads, neck then chest follow (lag), weight shifts toward the side being looked at.
# ---------------------------------------------------------------------------------
def clip_look_around():
    N = 150
    c = Clip("look_around", N)
    base_body(c)
    B = {"hips.loc": (0.0, 0.0, CROUCH), "hips": (3, 0, 0), "spine_01": (2, 0, 0), "spine_02": (1, 0, 0), "chest": (0, 0, 0), "neck": (-4, 0, 0), "head": (-2, 0, 0)}
    c.poses(
        [
            (0, B, "ease"),
            (16, {"head": (2, 0, -2), "neck": (-2, 0, 0)}, "ease"),
            (22, {"hips.loc": (0.0018, 0, CROUCH - 0.001), "hips": (3, 2, 6), "spine_01": (2, 0, 4), "spine_02": (1, 0, 5), "chest": (0, 1, 8), "neck": (-4, 0, 12), "head": (-6, 4, 26)}, "fast"),
            (28, {"head": (-4, 5, 22)}, "ease"),
            (48, {"hips.loc": (0.0020, 0, CROUCH - 0.0012), "chest": (-1, 1, 9), "head": (-8, 8, 24)}, "ease"),
            (54, {"head": (-4, 4, 18), "neck": (-2, 0, 10)}, "ease"),
            (60, {"hips.loc": (-0.0016, 0.001, CROUCH + 0.001), "hips": (1, -2, -6), "spine_01": (-1, 0, -4), "spine_02": (-2, 0, -5), "chest": (-4, -1, -8), "neck": (-10, 0, -12), "head": (-18, -4, -24)}, "fast"),
            (66, {"head": (-16, -3, -21)}, "ease"),
            (88, {"hips.loc": (-0.0018, 0.001, CROUCH + 0.0012), "chest": (-5, -1, -9), "head": (-20, -10, -22)}, "ease"),
            (96, {"head": (-14, 6, -16)}, "ease"),
            (104, {"hips.loc": (0.0004, 0, CROUCH - 0.0005), "hips": (3, 0, 1), "spine_01": (2, 0, 0), "spine_02": (1, 0, 1), "chest": (0, 0, 2), "neck": (-4, 0, 2), "head": (-2, -14, 4)}, "fast"),
            (110, {"head": (0, -12, 4)}, "ease"),
            (128, {"head": (2, -10, 2), "neck": (-4, 0, 0)}, "ease"),
            (140, B, "ease"),
        ]
    )
    c.lags.update({"chest": 2.5, "spine_02": 3, "spine_01": 3.5, "hips": 4, "hips.loc": 4})
    sL, sR = (0.0, 0.0, 0, 9, 0, 0), MF((0.0, 0.004, 0, 9, 0, 0))
    c.poses([(0, {"foot.L": sL, "foot.R": sR})])
    c.poses([(0, {"arm.L": ARM_HANG, "arm.R": MX(ARM_HANG), "hand.L": HAND_HANG, "hand.R": ME(HAND_HANG), "curl.L": (35, 40, 45, 50), "curl.R": (35, 40, 45, 50), "elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK)}, "ease"),
             (60, {"arm.L": add(ARM_HANG, (0.002, -0.004, 0.004)), "hand.L": (-10, 70, 0)}, "ease"),
             (96, {"arm.L": ARM_HANG, "hand.L": HAND_HANG}, "ease")])
    c.lags.update({"arm.L": 4, "arm.R": 5})
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (24, {"ear_01.L": (10, 0, -6), "ear_01.R": (-4, 0, 2)}), (62, {"ear_01.L": (-6, 0, 2), "ear_01.R": (12, 0, 6)}), (106, {"ear_01.L": (14, 0, -4), "ear_01.R": (14, 0, 4)}), (140, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)})])
    c.lags.update({"ear_01.L": 3, "ear_01.R": 3.5})
    c.poses([(0, {"tail": (-6, 6, 20, 10, 10, 20)}), (26, {"tail": (-6, -10, 20, -20, 10, -25)}), (64, {"tail": (-6, 12, 20, 22, 10, 25)}), (110, {"tail": (-6, 0, 22, 0, 12, 0)})])
    c.tail_lag = 3
    c.poses([(0, {"face.brow_up": 0.1, "face.blink_L": 0, "face.blink_R": 0}), (18, {"face.blink_L": 0, "face.blink_R": 0}), (20, {"face.blink_L": 1, "face.blink_R": 1}, "fast"), (23, {"face.blink_L": 0, "face.blink_R": 0, "face.brow_up": 0.5}), (56, {"face.blink_L": 0, "face.blink_R": 0}), (58, {"face.blink_L": 1, "face.blink_R": 1}, "fast"), (61, {"face.blink_L": 0, "face.blink_R": 0, "face.brow_up": 0.7}), (100, {"face.blink_L": 0, "face.blink_R": 0, "face.brow_up": 0.3}), (102, {"face.blink_L": 1, "face.blink_R": 1}, "fast"), (105, {"face.blink_L": 0, "face.blink_R": 0}), (140, {"face.brow_up": 0.1})])
    c.extras["noBlink"] = [[0, N / L.FPS]]
    return c


# ---------------------------------------------------------------------------------
# idle_breathe: a calmer idle whose main motion is the breath — quick inhale (chest
# and shoulders rise, belly in), slow exhale, a pause — with irregular cycle lengths.
# Also usable as an additive layer (rig.js makes it additive against its first frame).
# ---------------------------------------------------------------------------------
def clip_idle_breathe():
    N = 164
    c = Clip("idle_breathe", N)
    base_body(c)
    keys_h, keys_c, keys_a, keys_s = [], [], [], []
    t = 0
    for inh, exh, pause, depth in ((16, 26, 10, 1.0), (14, 30, 16, 0.8), (18, 22, 12, 1.2)):
        keys_h += [(t, (0.0, 0.0, CROUCH), "ease"), (t + inh, (0.0, 0.0003 * depth, CROUCH + 0.0007 * depth), "ease"), (t + inh + exh, (0.0, 0.0, CROUCH - 0.0002), "ease")]
        keys_c += [(t, (1, 0, 0), "ease"), (t + inh, (-2.0 * depth, 0, 0), "ease"), (t + inh + exh, (1.2, 0, 0), "ease")]
        keys_s += [(t, (0, 0, 0), "ease"), (t + inh, (0, -2.5 * depth, 0), "ease"), (t + inh + exh, (0, 0, 0), "ease")]
        keys_a += [(t, ARM_HANG, "ease"), (t + inh, add(ARM_HANG, (0, 0, 0.0012 * depth)), "ease"), (t + inh + exh, ARM_HANG, "ease")]
        t += inh + exh + pause
    assert t == N, t
    c.key("hips.loc", keys_h)
    c.key("chest", keys_c)
    c.key("shoulder.L", keys_s)
    c.key("shoulder.R", [(f, ME(v), m) for f, v, m in keys_s])
    c.key("arm.L", keys_a)
    c.key("arm.R", [(f, MX(v), m) for f, v, m in keys_a])
    c.lags.update({"arm.L": 2, "arm.R": 3})
    c.poses([(0, {"hips": (3, 0, 0), "spine_01": (2, 0, 0), "spine_02": (1, 0, 0), "neck": (-4, 0, 0), "head": (-2, 1, 2)}, "ease"), (80, {"head": (-3, -1, -2)}, "ease")])
    c.poses([(0, {"foot.L": (0.0, 0.0, 0, 9, 0, 0), "foot.R": MF((0.0, 0.004, 0, 9, 0, 0))})])
    c.poses([(0, {"hand.L": HAND_HANG, "hand.R": ME(HAND_HANG), "curl.L": (35, 40, 45, 50), "curl.R": (35, 40, 45, 50), "elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK)})])
    c.poses([(0, {"tail": (-6, 6, 20, 10, 10, 20)}, "ease"), (90, {"tail": (-6, 2, 20, 4, 10, 8)}, "ease")])
    c.tail_lag = 4
    return c


CLIPS = [clip_pluck_toss, clip_read_point, clip_look_around, clip_idle_breathe, clip_idle, clip_walk, clip_chop, clip_carry_walk, clip_carry_stumble, clip_stir, clip_sniff, clip_taste]


# ---------------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------------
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
