"""Station clips carried over from the first dish (chop, wok-able stir, sniff, taste, read_point).
Units re-point these to §18 actions."""
from anim_common import *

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



CLIPS = [clip_chop, clip_stir, clip_sniff, clip_taste, clip_read_point]
