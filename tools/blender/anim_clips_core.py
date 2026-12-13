"""Core clips: idles, locomotion and the shared carry (animation lead)."""
from anim_common import *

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



# =================================================================================
# Generic manipulation + locomotion used by the director for object permanence.
# Object grip point = midpoint of prop.L/prop.R (two-handed) unless noted. Events:
#   pick_up 'grab', put_down 'release', give 'release', take 'grab'.
# Low objects sit on the support surface; hands meet at HOLD_FWD in front of the belly.
# =================================================================================
HOLD = (0.0, -0.040, 0.078)  # root-space point between the hands when holding at the chest
LOW = (0.0, -0.050, 0.018)   # root-space grip point of an object on the ground in front


def two_hand(c, keys, extra=None):
    """keys: list of (frame, grip_point_rootspace, spread, mode). Both hands meet the grip
    point from the sides, palms facing in."""
    kl, kr = [], []
    for f, p, spread, m in keys:
        kl.append((f, W_of("L", (p[0] + spread, p[1], p[2])), m))
        kr.append((f, W_of("R", (p[0] - spread, p[1], p[2])), m))
    c.key("arm.L", kl)
    c.key("arm.R", kr)


def manip_base(c):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    c.poses([(0, {"elbow.L": (1, 0.6, -0.6), "elbow.R": (-1, 0.6, -0.6), "hand.L": (0, 40, -90), "hand.R": ME((0, 40, -90))})])


STAND = {"hips.loc": (0.0, 0.0, CROUCH), "hips": (3, 0, 0), "spine_01": (2, 0, 0), "spine_02": (1, 0, 0), "chest": (0, 0, 0), "neck": (-4, 0, 0), "head": (-4, 0, 0)}
STOOP = {"hips.loc": (0.0, 0.012, CROUCH - 0.016), "hips": (34, 0, 0), "spine_01": (14, 0, 0), "spine_02": (10, 0, 0), "chest": (8, 0, 0), "neck": (-18, 0, 0), "head": (-22, 0, 0)}
FEET = {"foot.L": (0.004, 0.002, 0, 12, 0, 0), "foot.R": MF((0.004, -0.004, 0, 14, 0, 0))}


def clip_pick_up():
    """crouch with a bent back and bent knees (not a straight-leg bow), both hands close on the
    object, a beat of effort, rise with it to the chest; settle."""
    N = 40
    c = Clip("pick_up", N, loop=False)
    manip_base(c)
    c.poses([(0, STAND, EASE), (6, dict(STAND, **{"hips.loc": (0, 0.002, CROUCH - 0.002), "head": (6, 0, 0)}), EASE), (14, STOOP, EASE), (18, dict(STOOP, **{"hips.loc": (0, 0.012, CROUCH - 0.0175)}), EASE),
             (24, dict(STOOP, **{"hips.loc": (0, 0.010, CROUCH - 0.014), "head": (-14, 0, 0)}), EASE), (32, dict(STAND, **{"hips.loc": (0, 0.004, CROUCH + 0.001), "chest": (-4, 0, 0)}), FAST), (40, STAND, EASE)])
    two_hand(c, [(0, add(HOLD, (0, 0.012, -0.02)), 0.028, EASE), (10, add(LOW, (0, 0, 0.03)), 0.030, EASE), (16, LOW, 0.018, EASE), (18, LOW, 0.016, EASE), (24, add(LOW, (0, 0.004, 0.012)), 0.016, EASE), (32, add(HOLD, (0, 0, 0.004)), 0.016, FAST), (40, HOLD, 0.016, EASE)])
    c.poses([(0, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)}), (15, {"curl.L": (10, 10, 15, 20), "curl.R": (10, 10, 15, 20)}), (17, {"curl.L": (65, 70, 75, 80), "curl.R": (65, 70, 75, 80)}, FAST), (40, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])
    c.poses([(0, FEET)])
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (16, {"tail": (14, -4, 20, -6, 14, -10)}), (40, {"tail": (-6, 6, 10, 10, 10, 20)})])
    c.poses([(0, {"face.cheek_puff": 0.0, "face.brow_angry": 0.0}), (18, {"face.cheek_puff": 0.6, "face.brow_angry": 0.5}), (30, {"face.cheek_puff": 0.0, "face.brow_angry": 0.0})])
    c.events.append((17, "grab", {"hands": "LR"}))
    c.extras.update(grip="hands", low=LOW, hold=HOLD)
    return c


def clip_put_down():
    N = 36
    c = Clip("put_down", N, loop=False)
    manip_base(c)
    c.poses([(0, STAND, EASE), (12, STOOP, EASE), (16, dict(STOOP, **{"hips.loc": (0, 0.012, CROUCH - 0.017)}), EASE), (20, STOOP, EASE), (30, dict(STAND, **{"chest": (-3, 0, 0), "head": (2, 0, 0)}), EASE), (36, STAND, EASE)])
    two_hand(c, [(0, HOLD, 0.016, EASE), (12, add(LOW, (0, 0, 0.012)), 0.016, EASE), (16, LOW, 0.016, EASE), (19, LOW, 0.026, FAST), (24, add(LOW, (0, 0.006, 0.03)), 0.030, EASE), (36, add(HOLD, (0, 0.014, -0.022)), 0.028, EASE)])
    c.poses([(0, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}), (16, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}), (18, {"curl.L": (10, 10, 15, 20), "curl.R": (10, 10, 15, 20)}, FAST), (36, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)})])
    c.poses([(0, FEET)])
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}), (16, {"tail": (12, -4, 18, -6, 12, -10)}), (36, {"tail": (-6, 6, 10, 10, 10, 20)})])
    c.events.append((17, "release", {"hands": "LR"}))
    c.extras.update(grip="hands", low=LOW, hold=HOLD)
    return c


def clip_hold():
    """standing with an object held at the chest, weight drifting, glances."""
    N = 90
    c = Clip("hold", N)
    manip_base(c)
    c.poses([(0, dict(STAND, **{"hips.loc": (0.002, 0, CROUCH - 0.001), "hips": (2, -2, 3), "chest": (-3, 1, -2), "head": (-2, -2, 4)}), EASE), (45, dict(STAND, **{"hips.loc": (-0.002, 0, CROUCH - 0.0015), "hips": (2, 2, -3), "chest": (-3, -1, 2), "head": (-4, 3, -6)}), EASE)])
    c.lags.update({"head": 4, "chest": 2})
    two_hand(c, [(0, HOLD, 0.016, EASE), (45, add(HOLD, (0, 0, -0.002)), 0.016, EASE)])
    c.poses([(0, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])
    c.poses([(0, FEET)])
    c.poses([(0, {"tail": (-6, 8, 10, 12, 10, 24)}, EASE), (45, {"tail": (-6, -6, 10, -10, 10, -20)}, EASE)])
    c.tail_lag = 3
    c.extras.update(grip="hands", hold=HOLD)
    return c


def clip_give():
    """offer the held object forward at arm's length; release when the partner grabs (f16)."""
    N = 32
    c = Clip("give", N, loop=False)
    manip_base(c)
    c.poses([(0, STAND, EASE), (12, dict(STAND, **{"hips": (10, 0, 0), "spine_01": (6, 0, 0), "chest": (4, 0, 0), "head": (-2, 0, 0)}), EASE), (20, dict(STAND, **{"hips": (8, 0, 0), "spine_01": (4, 0, 0), "head": (-6, 0, 0)}), EASE), (32, STAND, EASE)])
    two_hand(c, [(0, HOLD, 0.016, EASE), (12, add(HOLD, (0, -0.028, 0.006)), 0.016, EASE), (16, add(HOLD, (0, -0.030, 0.006)), 0.022, FAST), (22, add(HOLD, (0, -0.012, -0.004)), 0.030, EASE), (32, add(HOLD, (0, 0.014, -0.022)), 0.028, EASE)])
    c.poses([(0, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}), (15, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}), (17, {"curl.L": (10, 10, 15, 20), "curl.R": (10, 10, 15, 20)}, FAST), (32, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)})])
    c.poses([(0, FEET)])
    c.poses([(0, {"face.smile": 0.2}), (16, {"face.smile": 0.6, "face.brow_up": 0.4}), (32, {"face.smile": 0.3, "face.brow_up": 0.0})])
    c.events.append((16, "release", {"hands": "LR"}))
    c.extras.update(grip="hands", hold=HOLD, reach=(0, -0.030, 0.006))
    return c


def clip_take():
    """reach out with open hands, grab at f16, draw the object in to the chest."""
    N = 32
    c = Clip("take", N, loop=False)
    manip_base(c)
    c.poses([(0, STAND, EASE), (12, dict(STAND, **{"hips": (10, 0, 0), "spine_01": (6, 0, 0), "chest": (4, 0, 0)}), EASE), (22, dict(STAND, **{"chest": (-4, 0, 0), "head": (-2, 0, 0)}), EASE), (32, STAND, EASE)])
    two_hand(c, [(0, add(HOLD, (0, 0.014, -0.022)), 0.028, EASE), (12, add(HOLD, (0, -0.030, 0.006)), 0.024, EASE), (16, add(HOLD, (0, -0.030, 0.006)), 0.016, FAST), (24, add(HOLD, (0, -0.004, 0.002)), 0.016, EASE), (32, HOLD, 0.016, EASE)])
    c.poses([(0, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)}), (12, {"curl.L": (5, 5, 10, 10), "curl.R": (5, 5, 10, 10)}), (17, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}, FAST)])
    c.poses([(0, FEET)])
    c.events.append((16, "grab", {"hands": "LR"}))
    c.extras.update(grip="hands", hold=HOLD, reach=(0, -0.030, 0.006))
    return c


def carried_walk(name, stride, N, lean, grip, spread, sway=0.0, lift=0.009, effort=0.0):
    c = Clip(name, N)
    manip_base(c)
    v = stride / N
    st = round(N * 0.6)
    half = v * st / 2
    footsteps(c, N, lambda f: v, {"L": [(st, N, -half, lift, 2.2)], "R": [(st - N // 2, N // 2, -half, lift, 2.2)]}, {"L": -half, "R": -half + (N // 2) * v}, True, yaw=8, width=0.002)
    c.extras["rootSpeed"] = v * L.FPS
    h = N // 2
    d = CROUCH - 0.003 - effort
    c.poses([
        (0, {"hips.loc": (0.0008, 0, d - 0.0010), "hips": (lean, 1, -6)}),
        (h * 0.25, {"hips.loc": (0.0024, 0, d - 0.0042)}, EASE),
        (h * 0.5, {"hips.loc": (0.0040, 0, d + 0.0003), "hips": (lean, -5, 0)}),
        (h * 0.75, {"hips.loc": (0.0026, 0, d + 0.0014)}, EASE),
        (h, {"hips.loc": (-0.0008, 0, d - 0.0010), "hips": (lean, -1, 6)}),
        (h * 1.25, {"hips.loc": (-0.0024, 0, d - 0.0042)}, EASE),
        (h * 1.5, {"hips.loc": (-0.0040, 0, d + 0.0003), "hips": (lean, 5, 0)}),
        (h * 1.75, {"hips.loc": (-0.0026, 0, d + 0.0014)}, EASE),
    ])
    c.poses([
        (0, {"spine_01": (0, 1, 3), "spine_02": (-1, 1, 3), "chest": (-4, 2, 4), "neck": (-2, 0, -3), "head": (-6, -1, -2)}),
        (h * 0.3, {"spine_01": (2, 0, 2), "chest": (-2, 1, 3), "head": (-4, 0, -1)}),
        (h * 0.5, {"spine_01": (0, -1, 0), "spine_02": (-1, -1, 0), "chest": (-4, -2, 0), "neck": (-3, 0, 0), "head": (-7, 1, 0)}),
        (h, {"spine_01": (0, -1, -3), "spine_02": (-1, -1, -3), "chest": (-4, -2, -4), "neck": (-2, 0, 3), "head": (-6, 1, 2)}),
        (h * 1.3, {"spine_01": (2, 0, -2), "chest": (-2, -1, -3), "head": (-4, 0, 1)}),
        (h * 1.5, {"spine_01": (0, 1, 0), "spine_02": (-1, 1, 0), "chest": (-4, 2, 0), "neck": (-3, 0, 0), "head": (-7, -1, 0)}),
    ])
    c.lags.update({"head": 1.5})
    # the load (hands) sinks a beat after each contact and swings slightly with the hips
    two_hand(c, [(0, grip, spread, "auto"), (h * 0.35, add(grip, (sway, 0, -0.003)), spread, EASE), (h * 0.8, add(grip, (0, 0, 0.001)), spread, "auto"), (h, grip, spread, "auto"), (h * 1.35, add(grip, (-sway, 0, -0.003)), spread, EASE), (h * 1.8, add(grip, (0, 0, 0.001)), spread, "auto")])
    c.lags.update({"arm.L": 1.5, "arm.R": 1.5})
    c.poses([(0, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])
    c.poses([(0, {"tail": (-4, 8, 8, 16, 10, 24)}), (h, {"tail": (-4, -8, 8, -16, 10, -24)})])
    c.tail_lag = 1.8
    c.poses([(0, {"face.cheek_puff": 0.1 + effort * 30}), (h * 0.3, {"face.cheek_puff": 0.3 + effort * 30}), (h, {"face.cheek_puff": 0.1 + effort * 30}), (h * 1.3, {"face.cheek_puff": 0.3 + effort * 30})])
    c.extras.update(grip="hands", hold=grip)
    return c


def clip_carry_front():
    """walking with an object hugged at the chest (eggs, a bowl, the onion bunch)."""
    return carried_walk("carry_front", 0.075, 22, -2, HOLD, 0.016, sway=0.0015)


def clip_push():
    """leaning into a heavy object (bowl, colander) and shoving it along at arm's length."""
    c = carried_walk("push", 0.05, 26, 26, add(HOLD, (0, -0.022, -0.012)), 0.024, sway=0.001, lift=0.006, effort=0.006)
    c.extras.update(grip="push")
    return c


def clip_haul():
    """hand-over-hand pull on a rope/handle above and in front; weight thrown back on each pull."""
    N = 40
    c = Clip("haul", N)
    manip_base(c)
    top, low = (0.0, -0.045, 0.125), (0.0, -0.022, 0.07)
    c.key("arm.L", [(0, W_of("L", (0.006, top[1], top[2])), "auto"), (10, W_of("L", (0.010, low[1], low[2])), FAST), (20, W_of("L", (0.012, low[1] + 0.012, low[2] - 0.004)), EASE), (30, W_of("L", (0.004, top[1] - 0.004, top[2] + 0.006)), "auto")])
    c.key("arm.R", [(0, W_of("R", (-0.010, low[1] + 0.010, low[2] - 0.003)), EASE), (10, W_of("R", (-0.004, top[1] - 0.004, top[2] + 0.006)), "auto"), (20, W_of("R", (-0.006, top[1], top[2])), "auto"), (30, W_of("R", (-0.010, low[1], low[2])), FAST)])
    c.poses([(0, {"curl.L": (75, 80, 85, 85), "curl.R": (75, 80, 85, 85)})])
    c.poses([
        (0, {"hips.loc": (0, 0.006, CROUCH - 0.006), "hips": (-6, 1, 3), "spine_01": (-4, 0, 2), "chest": (-6, 1, 3), "neck": (2, 0, -2), "head": (-6, 0, -2)}),
        (10, {"hips.loc": (0, 0.010, CROUCH - 0.010), "hips": (-12, 0, -2), "spine_01": (-6, 0, -1), "chest": (-10, 0, -2), "head": (-2, 0, 2)}, FAST),
        (20, {"hips.loc": (0, 0.006, CROUCH - 0.006), "hips": (-6, -1, -3), "spine_01": (-4, 0, -2), "chest": (-6, -1, -3), "neck": (2, 0, 2), "head": (-6, 0, 2)}),
        (30, {"hips.loc": (0, 0.010, CROUCH - 0.010), "hips": (-12, 0, 2), "spine_01": (-6, 0, 1), "chest": (-10, 0, 2), "head": (-2, 0, -2)}, FAST),
    ])
    c.poses([(0, {"foot.L": (0.006, -0.012, 0, 14, -10, 6), "foot.R": MF((0.006, 0.010, 0, 16, 0, 0))})])
    c.poses([(0, {"tail": (8, 6, 14, 10, 10, 20)}), (10, {"tail": (16, 0, 20, 0, 14, 0)}, FAST), (20, {"tail": (8, -6, 14, -10, 10, -20)}), (30, {"tail": (16, 0, 20, 0, 14, 0)}, FAST)])
    c.poses([(0, {"face.brow_angry": 0.6, "face.cheek_puff": 0.2}), (10, {"face.cheek_puff": 0.8}, FAST), (20, {"face.cheek_puff": 0.2}), (30, {"face.cheek_puff": 0.8}, FAST)])
    c.events += [(10, "pull", {}), (30, "pull", {})]
    c.extras.update(grip="rope", pullPerCycle=0.024)
    return c


def clip_sit():
    """sitting on the surface, legs out in front, leaning back on one hand; for the meal."""
    N = 120
    c = Clip("sit", N)
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "chest"}
    sit = {"hips.loc": (0.0, 0.012, -0.034), "hips": (-38, 2, 0), "spine_01": (14, 0, 0), "spine_02": (10, 0, 0), "chest": (6, 0, 0), "neck": (2, 0, 0), "head": (8, 2, 4)}
    c.poses([(0, sit, EASE), (60, dict(sit, **{"head": (6, -2, -6), "chest": (5, 0, -3)}), EASE)])
    c.lags.update({"head": 6})
    c.poses([(0, {"arm.L": W_of("L", (0.030, 0.026, 0.004)), "hand.L": (0, 0, -60), "arm.R": MX((-0.040, -0.026, -0.030)), "hand.R": ME((10, 60, -70)), "curl.L": (10, 15, 20, 25), "curl.R": (30, 40, 45, 50), "elbow.L": (0.6, 1, 0), "elbow.R": (-0.8, 0.6, -0.6)})])
    c.poses([(0, {"foot.L": (0.004, -0.036, -0.002, 24, -30, 10), "foot.R": MF((0.004, -0.032, -0.002, 30, -24, 8)), "knee.L": (0.4, -1, 0.8), "knee.R": (-0.4, -1, 0.8)}, EASE), (70, {"foot.R": MF((0.004, -0.030, -0.002, 26, -30, 12))}, EASE)])
    c.poses([(0, {"tail": (30, 20, 10, 40, 10, 40)}, EASE), (60, {"tail": (30, 30, 10, 50, 10, 50)}, EASE)])
    c.tail_lag = 4
    c.extras.update(noPlant=True, seated=True)
    return c


def hop(name, up):
    """anticipation crouch, launch, tuck in the air, land with a squash and settle. The director
    moves the root on a ballistic arc between 'takeoff' and 'land' (root height change `up`)."""
    N = 30
    c = Clip(name, N, loop=False)
    base_body(c)
    c.poses([
        (0, STAND, EASE),
        (7, {"hips.loc": (0, 0.006, CROUCH - 0.016), "hips": (24, 0, 0), "spine_01": (8, 0, 0), "chest": (6, 0, 0), "neck": (-12, 0, 0), "head": (-14, 0, 0)}, EASE),
        (10, {"hips.loc": (0, -0.004, CROUCH + 0.004), "hips": (-6, 0, 0), "spine_01": (-6, 0, 0), "chest": (-8, 0, 0), "neck": (-4, 0, 0), "head": (-8, 0, 0)}, FAST),
        (15, {"hips.loc": (0, -0.002, CROUCH - 0.002), "hips": (10, 0, 0), "spine_01": (4, 0, 0), "chest": (2, 0, 0), "head": (-12, 0, 0)}),
        (20, {"hips.loc": (0, 0.004, CROUCH - 0.014), "hips": (18, 0, 0), "spine_01": (8, 0, 0), "chest": (6, 0, 0), "neck": (-10, 0, 0), "head": (-6, 0, 0)}, HIT),
        (24, {"hips.loc": (0, 0.002, CROUCH - 0.006), "hips": (8, 0, 0), "head": (-10, 0, 0)}, EASE),
        (30, STAND, EASE),
    ])
    c.lags.update({"head": 1})
    flat = {"foot.L": (0.004, 0, 0, 10, 0, 0), "foot.R": MF((0.004, 0, 0, 10, 0, 0))}
    air = {"foot.L": (0.004, 0.006, 0.014, 10, 20, -6), "foot.R": MF((0.004, 0.008, 0.013, 10, 22, -6))}
    c.poses([(0, flat), (7, flat), (10, {"foot.L": (0.004, 0, 0, 10, 30, -12), "foot.R": MF((0.004, 0, 0, 10, 30, -12))}, FAST), (14, air), (19, flat, HIT), (30, flat)])
    c.poses([(0, {"arm.L": ARM_HANG, "arm.R": MX(ARM_HANG), "hand.L": HAND_HANG, "hand.R": ME(HAND_HANG), "elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK)}), (7, {"arm.L": add(ARM_HANG, (0.004, 0.014, 0.004)), "arm.R": MX(add(ARM_HANG, (0.004, 0.014, 0.004)))}, EASE), (12, {"arm.L": add(ARM_HANG, (0.010, -0.020, 0.030)), "arm.R": MX(add(ARM_HANG, (0.010, -0.020, 0.030)))}, FAST), (20, {"arm.L": add(ARM_HANG, (0.012, -0.012, 0.012)), "arm.R": MX(add(ARM_HANG, (0.012, -0.012, 0.012)))}), (30, {"arm.L": ARM_HANG, "arm.R": MX(ARM_HANG)}, EASE)])
    c.lags.update({"arm.L": 1.5, "arm.R": 2})
    c.poses([(0, {"curl.L": (35, 40, 45, 50), "curl.R": (35, 40, 45, 50)})])
    c.poses([(0, {"tail": (-6, 4, 10, 10, 10, 20)}), (10, {"tail": (-16, 0, 4, 0, 0, 0)}, FAST), (15, {"tail": (14, 0, 24, 0, 20, 0)}), (21, {"tail": (-10, 2, 6, 4, 4, 8)}, FAST), (30, {"tail": (-6, 4, 10, 10, 10, 20)})])
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (11, {"ear_01.L": (-20, 0, 6), "ear_01.R": (-20, 0, -6)}, FAST), (21, {"ear_01.L": (22, 0, -4), "ear_01.R": (22, 0, 4)}, FAST), (30, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)})])
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2})
    c.events += [(10, "takeoff", {}), (19, "land", {})]
    c.extras.update(hop=dict(takeoff=10 / L.FPS, land=19 / L.FPS, up=up, fwd=0.06), noPlant=True)
    return c


def clip_hop_up():
    return hop("hop_up", 0.08)


def clip_hop_down():
    return hop("hop_down", -0.08)


def clip_work():
    """generic hands-on-the-job loop at table height (fallback for station actions that a unit
    has not authored yet): small alternating hand motions, focused head, weight shifts."""
    N = 48
    c = Clip("work", N)
    manip_base(c)
    p = (0.0, -0.045, 0.06)
    c.key("arm.L", [(0, W_of("L", (0.016, p[1], p[2])), "auto"), (12, W_of("L", (0.010, p[1] - 0.006, p[2] - 0.008)), FAST), (24, W_of("L", (0.016, p[1], p[2] + 0.002)), "auto"), (36, W_of("L", (0.012, p[1] - 0.002, p[2] - 0.004)), "auto")])
    c.key("arm.R", [(0, W_of("R", (-0.012, p[1] - 0.004, p[2] - 0.006)), "auto"), (12, W_of("R", (-0.018, p[1], p[2])), "auto"), (24, W_of("R", (-0.010, p[1] - 0.008, p[2] - 0.009)), FAST), (36, W_of("R", (-0.016, p[1], p[2] + 0.002)), "auto")])
    c.poses([(0, dict(STAND, **{"hips": (14, 0, 2), "spine_01": (6, 0, 0), "chest": (4, 0, 0), "neck": (-10, 0, 0), "head": (-14, 0, 0)}), EASE), (24, dict(STAND, **{"hips": (12, 0, -2), "spine_01": (5, 0, 0), "chest": (5, 0, 0), "neck": (-10, 0, 0), "head": (-16, 2, 2)}), EASE)])
    c.poses([(0, {"curl.L": (40, 45, 50, 55), "curl.R": (50, 55, 60, 65)}), (12, {"curl.R": (20, 30, 40, 45)}, FAST), (24, {"curl.R": (55, 60, 65, 70)}, FAST)])
    c.poses([(0, FEET)])
    c.poses([(0, {"tail": (-6, 6, 10, 10, 10, 20)}, EASE), (24, {"tail": (-6, -6, 10, -10, 10, -20)}, EASE)])
    c.tail_lag = 3
    return c


CLIPS = [clip_idle, clip_idle_breathe, clip_walk, clip_carry_walk, clip_carry_stumble, clip_look_around,
         clip_pick_up, clip_put_down, clip_hold, clip_give, clip_take, clip_carry_front, clip_push, clip_haul, clip_sit, clip_hop_up, clip_hop_down, clip_work]
