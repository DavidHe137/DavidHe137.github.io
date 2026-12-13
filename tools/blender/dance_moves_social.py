"""Social moves: clap_step and hand_jive (unison), partner_spin_a/_b, conga_step (travel).
Keys in beats at 123 BPM (see dance_moves_groove.py for the axis reminder)."""

import math
from mathutils import Vector
from anim_lib import Curve, E
from dance_moves_lib import (MX, ME, MF, add, lerp, scl, wrist, wristR, CROUCH, ELBOW_BACK, HAND_REST, apply_spin)
from dance_moves_groove import (new, groove_down, pump, ears_offbeat, tail_swish, face_base, blink, finish_blinks,
                                FOOT_L, FOOT_R, DOWN_Z, UP_Z, ARM_L_GROOVE, HAND_L_GROOVE, CURL_LOOSE, CURL_FIST,
                                CURL_OPEN, JAZZ_L)
from dance_moves_feature import OVERHEAD, ELBOW_OUT, POINT, HIP_L, HIP_HAND

CLAP_L = (180, -60, 0)  # left paw upright, palm toward the midline


def clap_pt(z, y=-0.027, gap=0.0):
    return wrist(0.0075 + gap, y, z)


# ---------------------------------------------------------------------------------
# clap_step (unison): step-touch right / left; a big overhead-ish clap on every downbeat
# (beat 1 of the bar, all rats together) and a chest clap on the backbeat (3).
# ---------------------------------------------------------------------------------
def clip_clap_step():
    c = new("clap_step", 8, kind="unison")
    G = groove_down()
    c.poses([(0, G, "ease")])
    fl, fr = (0.0, 0.0, 0, 10, 0, 0), MF((0.0, 0.0, 0, 10, 0, 0))
    R_out = add(fr, (-0.016, 0, 0, 0, 0, 0))
    L_touch = add(fl, (-0.012, -0.002, 0, 0, 24, 0))
    R_touch = add(fr, (-0.002, -0.002, 0, 0, 22, 0))
    lift = lambda f, h=0.006: add(f, (0, 0, h, 0, 10, 0))
    FR, FLk = [], []
    for o in (0, 4):
        FR += [(o - 0.5, lift(lerp(R_touch, R_out, 0.5)), "fast"), (o, R_out, "hit"), (o + 2.6, R_out, "ease"), (o + 2.8, lift(lerp(R_out, R_touch, 0.5), 0.004), "fast"), (o + 3, R_touch, "hit")]
        FLk += [(o, fl, "ease"), (o + 0.6, fl, "ease"), (o + 0.8, lift(lerp(fl, L_touch, 0.5), 0.004), "fast"), (o + 1, L_touch, "hit"), (o + 1.5, lift(lerp(L_touch, fl, 0.5)), "fast"), (o + 2, fl, "hit")]
    c.key("foot.R", [(t % 8, v, m) for t, v, m in FR])
    c.key("foot.L", FLk)
    # body rides over the weighted foot: right on 0-1, left on 2-3
    hz, hk, ck, dk = [], [], [], []
    for b in range(8):
        right = (b % 4) < 2
        x = -0.0085 if right else -0.0005
        big = b % 4 == 0
        hz += [(b, (x, 0.0006, DOWN_Z - (0.0016 if big else 0)), "hit"), (b + 0.5, (x * 0.9, 0.0003, UP_Z), "ease")]
        hk += [(b, (11 if big else 8, (5 if right else -5), (-7 if right else 7)), "hit"), (b + 0.5, (6, (3 if right else -3), (-5 if right else 5)), "ease")]
        ck += [(b, (-2, (-4 if right else 4), (6 if right else -6)), "auto"), (b + 0.5, (-1, (-2 if right else 2), (4 if right else -4)), "ease")]
        clap = b % 2 == 0
        dk += [(b, (30 if big else (22 if clap else 10), (8 if right else -8), (-8 if right else 8)), "hit"), (b + 0.55, (-12 if big else -6, (4 if right else -4), (-4 if right else 4)), "ease")]
    c.key("hips.loc", hz)
    c.key("hips", hk)
    c.key("chest", ck)
    c.key("head", dk)
    c.lags.update({"chest": 0.05, "head": 0.12})
    # claps: downbeat high (0, 4), backbeat at the chest (2, 6); open between
    AL, HLk, CUk = [], [], []
    for o in (0, 4):
        AL += [(o - 0.3, clap_pt(0.098, y=-0.030, gap=0.026), "ease"), (o, clap_pt(0.096, y=-0.032), "hit"), (o + 0.2, clap_pt(0.098, y=-0.032, gap=0.006), "ease"),
               (o + 1, wrist(0.036, -0.018, 0.084), "ease"), (o + 1.7, clap_pt(0.082, y=-0.032, gap=0.022), "ease"), (o + 2, clap_pt(0.080, y=-0.033), "hit"), (o + 2.2, clap_pt(0.082, y=-0.033, gap=0.005), "ease"),
               (o + 3, wrist(0.034, -0.016, 0.078), "ease")]
        HLk += [(o - 0.3, CLAP_L, "ease"), (o + 0.25, CLAP_L), (o + 1, (0, 50, -40), "ease"), (o + 1.7, (180, -40, 0), "ease"), (o + 2.25, (180, -40, 0)), (o + 3, (0, 50, -40), "ease")]
        CUk += [(o - 0.3, CURL_OPEN), (o + 0.3, CURL_OPEN), (o + 1, CURL_LOOSE, "ease"), (o + 1.7, CURL_OPEN, "ease"), (o + 2.3, CURL_OPEN), (o + 3, CURL_LOOSE, "ease")]
    c.key("arm.L", [(t % 8, v, m) for t, v, m in AL])
    c.key("arm.R", [(t % 8, MX(v), m) for t, v, m in AL])
    c.key("hand.L", [(t % 8, v, *m) for t, v, *m in HLk])
    c.key("hand.R", [(t % 8, ME(v), *m) for t, v, *m in HLk])
    c.key("curl.L", [(t % 8, v, *m) for t, v, *m in CUk])
    c.key("curl.R", [(t % 8, v, *m) for t, v, *m in CUk])
    c.key("elbow.L", [(0, (1, 0.3, -0.6))])
    c.key("elbow.R", [(0, (-1, 0.3, -0.6))])
    c.lags.update({"arm.L": 0.03, "arm.R": 0.03})
    ears_offbeat(c, 8, 1.0)
    tail_swish(c, 8, period=2, amp=1.2, lift=6)
    face_base(c, 0.75)
    c.poses([(0, {"face.brow_up": 0.7, "face.mouth_open": 0.25}, "hit"), (0.6, {"face.brow_up": 0.2, "face.mouth_open": 0.0}), (4, {"face.brow_up": 0.7, "face.mouth_open": 0.25}, "hit"), (4.6, {"face.brow_up": 0.2, "face.mouth_open": 0.0})])
    blink(c, 1.5)
    blink(c, 6.6)
    finish_blinks(c)
    c.events += [(0, "clap", {}), (2, "clap", {}), (4, "clap", {}), (6, "clap", {})]
    c.meta.update(accents=[0, 1, 2, 3, 4, 5, 6, 7], downbeat=[0, 4], energy="mid", space=0.07, personality=["polite", "shy", "bold", "wild", "sleepy"])
    return c


# ---------------------------------------------------------------------------------
# hand_jive (unison): two hits per beat. pat-pat thighs, clap-clap, right over left x2,
# left over right x2, right fist on left x2, left on right x2, thumb over the right
# shoulder x2, over the left x2. Knees keep a small pump underneath.
# ---------------------------------------------------------------------------------
def clip_hand_jive():
    c = new("hand_jive", 8, kind="unison")
    G = groove_down()
    st = (0.0045, 0.0, 0, 18, 0, 0)
    G.update({"foot.L": st, "foot.R": MF(st)})
    c.poses([(0, G, "ease")])
    c.key("foot.L", [(0, st)])
    c.key("foot.R", [(0, MF(st))])
    pump(c, 8, sway=0.002, tilt=(20, 16), side=5, twist=6, nod=(20, 14), nod_up=-6, deep=lambda b: b % 4 == 0)
    thigh = wrist(0.020, -0.020, 0.056)
    clap = clap_pt(0.082)
    over_hi, over_lo = wrist(-0.006, -0.032, 0.078), wrist(-0.004, -0.029, 0.069)
    fist_top, fist_bot = wrist(0.004, -0.030, 0.080), wrist(0.006, -0.028, 0.071)
    thumb = wrist(0.022, -0.010, 0.112)
    L, R, HL, HR, CL, CR = [], [], [], [], [], []
    PALM_DN = (0, 20, -90)
    FIST = (-30, 30, -90)

    def hit(b, l, r, hl, hr, cl, cr):
        for k, dt in ((0, 0.0), (1, 0.5)):
            t = b + dt
            up = 0.006
            L.extend([(t - 0.25, add(l, (0.004, 0, up)), "ease"), (t, l, "hit")])
            R.extend([(t - 0.25, add(r, (-0.004, 0, up)), "ease"), (t, r, "hit")])
        HL.append((b, hl)); HR.append((b, hr)); CL.append((b, cl)); CR.append((b, cr))

    hit(0, thigh, MX(thigh), PALM_DN, ME(PALM_DN), CURL_OPEN, CURL_OPEN)
    hit(1, clap, MX(clap), CLAP_L, ME(CLAP_L), CURL_OPEN, CURL_OPEN)
    hit(2, over_lo, MX(over_hi), PALM_DN, ME(PALM_DN), CURL_OPEN, CURL_OPEN)          # right over left
    hit(3, over_hi, MX(over_lo), PALM_DN, ME(PALM_DN), CURL_OPEN, CURL_OPEN)          # left over right
    hit(4, fist_bot, MX(fist_top), FIST, ME(FIST), CURL_FIST, CURL_FIST)               # right fist on left
    hit(5, fist_top, MX(fist_bot), FIST, ME(FIST), CURL_FIST, CURL_FIST)
    hit(6, wrist(0.026, -0.016, 0.070), wristR(*(0.024, -0.008, 0.116)), (0, 60, -40), ME((0, -60, 60)), CURL_LOOSE, (0, 95, 95, 95))  # right thumb back
    hit(7, wrist(0.024, -0.008, 0.116), wristR(0.026, -0.016, 0.070), (0, -60, 60), ME((0, 60, -40)), (0, 95, 95, 95), CURL_LOOSE)  # left thumb back
    c.key("arm.L", [(t % 8, v, m) for t, v, m in L])
    c.key("arm.R", [(t % 8, MX(v) if False else v, m) for t, v, m in R])
    c.key("hand.L", [(t, v, "ease") for t, v in HL])
    c.key("hand.R", [(t, v, "ease") for t, v in HR])
    c.key("curl.L", [(t, v, "ease") for t, v in CL])
    c.key("curl.R", [(t, v, "ease") for t, v in CR])
    c.key("elbow.L", [(0, (1, 0.6, -0.6))])
    c.key("elbow.R", [(0, (-1, 0.6, -0.6))])
    c.lags.update({"arm.L": 0.02, "arm.R": 0.02})
    # head looks at the hands, nods with the hits; glances over the shoulder for the thumbs
    c.key("head", [(0, (24, 0, 0), "hit"), (0.5, (26, 0, 0), "hit"), (1, (16, 0, 0), "hit"), (2, (18, 0, -4), "hit"), (3, (18, 0, 4), "hit"), (4, (20, 0, 0), "hit"),
                   (6, (0, -12, -44), "hit"), (6.5, (-4, -12, -46), "hit"), (7, (0, 12, 44), "hit"), (7.5, (-4, 12, 46), "hit")])
    c.key("neck", [(0, (-4, 0, 0)), (6, (-6, 0, -10), "hit"), (7, (-6, 0, 10), "hit"), (7.75, (-4, 0, 0), "ease")])
    ears_offbeat(c, 8, 0.8, every=0.5)
    tail_swish(c, 8, period=1, amp=0.8, lift=4)
    c.poses([(6, {"tail6": (20, -40, 20, -60, 60, -90)}, "hit"), (7, {"tail6": (20, 40, 20, 60, 60, 90)}, "hit")])
    face_base(c, 0.7)
    blink(c, 3.25)
    blink(c, 6.25)
    finish_blinks(c)
    c.meta.update(accents=[b * 0.5 for b in range(16)], downbeat=[0, 4], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"])
    return c


# ---------------------------------------------------------------------------------
# partner spin. A (lead) stands at the origin; B stands at A-local +X (A's left) 0.085 m,
# both facing forward. A's left paw holds B's right paw (point J, defined in A's root
# space). Bar 1: swing the joined paws, A lifts them on 3, B ducks and spins a full turn
# to its right under/around the raised paw (paws release at 2.5, re-catch at 4.5), both
# open the outside arm for the "ta-da" on 7 (beat 6), and settle back into the swing.
# ---------------------------------------------------------------------------------
PARTNER_DX = 0.085


def joined(t):
    """Shared paw point in A's armature space (Blender axes)."""
    keys = [(0, (0.0425, -0.004, 0.074), "hit"), (0.5, (0.0425, -0.014, 0.080), "ease"), (1, (0.0425, 0.002, 0.072), "hit"), (1.5, (0.0425, -0.012, 0.080), "ease"),
            (2, (0.040, -0.010, 0.108), "hit"), (2.4, (0.034, -0.006, 0.128), "ease"), (4.5, (0.036, -0.006, 0.126), "ease"), (5.0, (0.0425, -0.010, 0.100), "ease"),
            (6, (0.0425, -0.012, 0.088), "hit"), (6.5, (0.0425, -0.014, 0.080), "ease"), (7, (0.0425, 0.002, 0.072), "hit"), (7.5, (0.0425, -0.014, 0.080), "ease")]
    return Curve(keys, 8)(t)


HOLD_W = Curve([(0, 1.0, "ease"), (2.35, 1.0, "ease"), (2.6, 0.0, "ease"), (4.35, 0.0, "ease"), (4.55, 1.0, "ease")], 8)


def partner_body(c, mirror):
    """Shared groove for both partners; mirror=+1 for A (partner on its left), -1 for B."""
    G = groove_down()
    c.poses([(0, G, "ease")])
    lean = mirror  # lean toward / away from the partner
    hz = []
    for b in range(8):
        hz += [(b, (0.0012 * lean * (1 if b % 2 == 0 else -1), 0.0006, DOWN_Z - (0.0014 if b % 2 == 0 else 0)), "hit"), (b + 0.5, (0.0, 0.0003, UP_Z), "ease")]
    return hz


def clip_partner_spin_a():
    c = new("partner_spin_a", 8, kind="partner_a")
    hz = partner_body(c, 1)
    # ta-da on 6: lean away from B (to A's right), knee pop
    hz = [k for k in hz if not 5.9 < k[0] < 6.6] + [(6, (-0.004, 0.0008, DOWN_Z - 0.002), "hit"), (6.5, (-0.003, 0.0004, UP_Z), "ease")]
    c.key("hips.loc", hz)
    c.key("hips", [(b, (10 if b % 2 == 0 else 8, 0, 4 if b % 2 == 0 else -4), "hit") for b in range(8) if b != 6] + [(6, (8, -8, -6), "hit"), (2.4, (4, 2, 8), "ease"), (4.5, (6, 2, 8), "ease")])
    c.key("chest", [(0, (-2, 0, 0)), (2.4, (-8, 4, 10), "ease"), (4.4, (-8, 4, 10)), (5, (-2, 0, 0), "ease"), (6, (-4, -10, -8), "hit"), (7, (-2, 0, 0), "ease")])
    c.key("head", [(b, (12 if b % 2 == 0 else 6, 4, 10), "hit") for b in (0, 1)] + [(2, (-10, 6, 24), "hit"), (3, (-14, 8, 28)), (4, (-12, 6, 24)), (4.5, (-6, 4, 20), "hit"),
                   (5.2, (4, 0, 8), "ease"), (6, (14, -8, -12), "hit"), (6.6, (0, -4, -4), "ease"), (7, (12, 4, 10), "hit")])
    c.key("neck", [(0, (-6, 0, 4))])
    c.lags.update({"chest": 0.05, "head": 0.1})
    c.key("foot.L", [(0, FOOT_L)])
    c.key("foot.R", [(0, FOOT_R), (5.6, FOOT_R, "ease"), (6, add(FOOT_R, (-0.006, 0, 0, -10, 0, 0)), "hit"), (7.4, add(FOOT_R, (-0.006, 0, 0, -10, 0, 0)), "ease"), (7.8, FOOT_R, "hit")])
    # A's left paw: joined point (root space) while holding; a stirring finger circle over B while released
    c.arm_space = {"L": "root", "R": "chest"}

    def armL(t):
        J = Vector(joined(t))
        w = HOLD_W(t)
        a = 2 * math.pi * ((t - 2.6) / 0.95)
        free = J + Vector((0.004 * math.cos(a), 0.004 * math.sin(a), 0.002))
        p = free.lerp(J, w)
        return tuple(p - HAND_REST)

    c.fn("arm.L", armL)
    c.key("hand.L", [(0, (-90, -40, 0)), (2, (-90, -70, 0), "ease"), (2.6, (0, -90, 0), "ease"), (4.4, (0, -90, 0)), (4.6, (-90, -70, 0), "ease"), (6, (-90, -40, 0), "ease")])
    c.key("curl.L", [(0, (60, 65, 70, 75)), (2.4, (60, 65, 70, 75)), (2.6, POINT, "fast"), (4.4, POINT), (4.55, (60, 65, 70, 75), "fast")])
    c.key("elbow.L", [(0, (0.6, 0.6, -0.6)), (2, (1, 0.2, -0.4), "ease"), (5, (0.6, 0.6, -0.6), "ease")])
    # A's right paw: hip during the spin, wide "ta-da" on 6
    tada = wristR(0.052, -0.016, 0.106)
    c.key("arm.R", [(0, MX(ARM_L_GROOVE), "ease"), (2, MX(HIP_L), "ease"), (5.4, MX(HIP_L), "ease"), (6, tada, "hit"), (6.6, add(tada, (0, 0, -0.004)), "ease"), (7.6, MX(ARM_L_GROOVE), "ease")])
    c.key("hand.R", [(0, ME(HAND_L_GROOVE)), (2, ME(HIP_HAND), "ease"), (5.4, ME(HIP_HAND)), (6, ME(JAZZ_L), "hit"), (6.8, ME(JAZZ_L)), (7.6, ME(HAND_L_GROOVE), "ease")])
    c.key("curl.R", [(0, CURL_LOOSE), (2, (30, 35, 40, 45), "ease"), (5.4, (30, 35, 40, 45)), (6, CURL_OPEN, "hit"), (6.8, CURL_OPEN), (7.6, CURL_LOOSE, "ease")])
    c.key("elbow.R", [(0, MX(ELBOW_BACK)), (2, MX(ELBOW_OUT), "ease"), (7.6, MX(ELBOW_BACK), "ease")])
    c.lags.update({"arm.R": 0.06})
    ears_offbeat(c, 8, 0.9)
    tail_swish(c, 8, period=2, amp=1.0, lift=4)
    face_base(c, 0.75)
    c.poses([(2, {"face.brow_up": 0.7}, "hit"), (4.5, {"face.brow_up": 0.4}), (6, {"face.smile": 1.0, "face.mouth_open": 0.4, "face.brow_up": 0.8}, "hit"), (7, {"face.smile": 0.75, "face.mouth_open": 0.0, "face.brow_up": 0.2})])
    blink(c, 1.4)
    blink(c, 7.4)
    finish_blinks(c)
    c.meta.update(accents=[0, 1, 2, 4.5, 6, 7], downbeat=[0, 4], energy="mid", space=0.08, personality=["polite", "bold", "shy", "wild"],
                  partner="dance_partner_spin_b", partner_offset={"pos": [PARTNER_DX, 0.0], "yaw": 0.0, "frame": "three.js rat-local, +x = the rat's left"},
                  hands={"A.L-B.R": [[0, 2.5], [4.5, 8]]})
    return c


def clip_partner_spin_b():
    c = new("partner_spin_b", 8, kind="partner_b")
    hz = partner_body(c, -1)
    # duck on 2 -> spin 2.5..4.5 with small stepping turns, ta-da on 6 leaning away (to B's left)
    hz = [k for k in hz if not (1.9 < k[0] < 4.6 or 5.9 < k[0] < 6.6)]
    hz += [(2, (0.002, 0.0008, DOWN_Z - 0.006), "hit"), (2.4, (0.002, 0.0006, DOWN_Z - 0.007), "ease"), (3.0, (0.002, 0.0004, DOWN_Z - 0.005), "auto"), (3.5, (0.002, 0.0004, DOWN_Z - 0.0055), "auto"),
           (4.0, (0.002, 0.0004, DOWN_Z - 0.005), "auto"), (4.5, (0, 0.0006, DOWN_Z - 0.0025), "hit"), (6, (0.004, 0.0008, DOWN_Z - 0.002), "hit"), (7.2, (0.004, 0.0006, DOWN_Z - 0.0015), "ease")]
    c.key("hips.loc", hz)
    c.key("hips", [(b, (10 if b % 2 == 0 else 8, 0, -4 if b % 2 == 0 else 4), "hit") for b in (0, 1, 5, 7)] + [(2, (16, 0, 0), "hit"), (2.4, (18, 0, 0), "ease"), (4.5, (12, 0, 0), "hit"), (6, (8, 8, 6), "hit")])
    c.key("chest", [(0, (-2, 0, 0)), (2, (10, 0, 0), "hit"), (2.4, (12, 0, 0), "ease"), (4.4, (6, 0, 0)), (5, (-2, 0, 0), "ease"), (6, (-4, 10, 8), "hit"), (7, (-2, 0, 0), "ease")])
    c.key("head", [(0, (12, -4, -10), "hit"), (1, (6, -4, -10), "hit"), (2, (24, 0, 0), "hit"), (2.5, (20, 0, 0)), (3.5, (16, 0, 0)), (4.5, (-6, -6, -20), "hit"),
                   (5.2, (4, 0, -8), "ease"), (6, (14, 8, 12), "hit"), (6.6, (0, 4, 4), "ease"), (7, (12, -4, -10), "hit")])
    c.key("neck", [(0, (-6, 0, -4))])
    c.lags.update({"chest": 0.05, "head": 0.08})
    # stepping turn: alternate small lifts on 8ths while the spin carries the feet round
    FLk, FRk = [(0, FOOT_L)], [(0, FOOT_R)]
    for i in range(8):
        t = 2.5 + i * 0.25
        F, lst = (FOOT_L, FLk) if i % 2 == 0 else (FOOT_R, FRk)
        lst += [(t - 0.02, F, "ease"), (t + 0.11, add(F, (0, 0, 0.004, 0, 18, 0)), "fast"), (t + 0.24, F, "hit")]
    FLk += [(5.6, FOOT_L, "ease"), (6, add(FOOT_L, (0.006, 0, 0, 10, 0, 0)), "hit"), (7.4, add(FOOT_L, (0.006, 0, 0, 10, 0, 0)), "ease"), (7.8, FOOT_L, "hit")]
    c.key("foot.L", FLk)
    c.key("foot.R", FRk)
    spin = apply_spin(c, [(0, 0, "ease"), (2.5, 0, "ease"), (4.5, -360, "ease")])
    # B's right paw: joined point (A space -> B space) while holding, raised over its own head while spinning
    c.arm_space = {"L": "chest", "R": "root"}
    raised = Vector((-0.026, -0.004, 0.126))  # over B's right ear, B space

    def armR(t):
        J = Vector(joined(t)) - Vector((PARTNER_DX, 0, 0))
        w = HOLD_W(t)
        r = E(0, 0, spin(t)) @ raised
        p = r.lerp(J, w)
        return tuple(p - Vector((-HAND_REST.x, HAND_REST.y, HAND_REST.z)))

    c.fn("arm.R", armR)
    c.key("hand.R", [(0, ME((-90, -40, 0))), (2, ME((-90, -70, 0)), "ease"), (2.6, ME((0, -90, 0)), "ease"), (4.4, ME((0, -90, 0))), (4.6, ME((-90, -70, 0)), "ease"), (6, ME((-90, -40, 0)), "ease")])
    c.key("curl.R", [(0, (60, 65, 70, 75)), (2.4, (60, 65, 70, 75)), (2.6, CURL_OPEN, "fast"), (4.4, CURL_OPEN), (4.55, (60, 65, 70, 75), "fast")])
    c.key("elbow.R", [(0, (-0.6, 0.6, -0.6)), (2, (-1, 0.2, -0.4), "ease"), (5, (-0.6, 0.6, -0.6), "ease")])
    tada = wrist(0.052, -0.016, 0.106)
    c.key("arm.L", [(0, ARM_L_GROOVE, "ease"), (2, wrist(0.018, -0.024, 0.088), "ease"), (4.6, wrist(0.018, -0.024, 0.088), "ease"), (5.4, ARM_L_GROOVE, "ease"), (6, tada, "hit"), (6.6, add(tada, (0, 0, -0.004)), "ease"), (7.6, ARM_L_GROOVE, "ease")])
    c.key("hand.L", [(0, HAND_L_GROOVE), (2, (-20, 30, -100), "ease"), (4.6, (-20, 30, -100)), (5.4, HAND_L_GROOVE, "ease"), (6, JAZZ_L, "hit"), (6.8, JAZZ_L), (7.6, HAND_L_GROOVE, "ease")])
    c.key("curl.L", [(0, CURL_LOOSE), (2, CURL_FIST, "ease"), (4.6, CURL_FIST), (5.4, CURL_LOOSE, "ease"), (6, CURL_OPEN, "hit"), (6.8, CURL_OPEN), (7.6, CURL_LOOSE, "ease")])
    c.key("elbow.L", [(0, ELBOW_BACK), (2, (1, 0.6, -0.6), "ease"), (5.4, ELBOW_BACK, "ease"), (6, ELBOW_OUT, "hit"), (7.6, ELBOW_BACK, "ease")])
    c.lags.update({"arm.L": 0.06})
    ears_offbeat(c, 8, 1.1)
    c.key("tail6", [(0, (-4, -10, 16, -20, 30, -30), "auto"), (2, (10, 0, 20, 0, 40, 0), "hit"), (3, (20, 30, 30, 50, 40, 60), "auto"), (4, (20, 30, 30, 50, 40, 60), "auto"),
                    (4.5, (4, -10, 20, -20, 30, -40), "hit"), (6, (16, 20, 20, 30, 50, 60), "hit"), (7, (-4, -10, 16, -20, 30, -30), "auto")])
    c.tail_seg_lag = 0.05
    face_base(c, 0.8)
    c.poses([(2, {"face.brow_up": 0.8, "face.mouth_open": 0.0}, "hit"), (3, {"face.mouth_open": 0.5, "face.smile": 1.0}), (4.5, {"face.mouth_open": 0.1, "face.brow_up": 0.4}, "hit"),
             (6, {"face.smile": 1.0, "face.mouth_open": 0.4, "face.brow_up": 0.8}, "hit"), (7, {"face.smile": 0.8, "face.mouth_open": 0.0, "face.brow_up": 0.2})])
    c.poses([(2.4, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (2.6, {"face.blink_L": 0.85, "face.blink_R": 0.85}, "ease"), (4.3, {"face.blink_L": 0.85, "face.blink_R": 0.85}), (4.5, {"face.blink_L": 0.0, "face.blink_R": 0.0}, "ease"), (0, {"face.blink_L": 0.0, "face.blink_R": 0.0})])
    c.meta.update(accents=[0, 1, 2, 4.5, 6, 7], downbeat=[0, 4], energy="mid", space=0.08, personality=["shy", "wild", "polite", "bold"],
                  partner="dance_partner_spin_a", partner_offset={"pos": [-PARTNER_DX, 0.0], "yaw": 0.0, "frame": "three.js rat-local, +x = the rat's left"},
                  hands={"A.L-B.R": [[0, 2.5], [4.5, 8]]})
    return c


# ---------------------------------------------------------------------------------
# conga_step (travel): 1-2-3-KICK. Step L R L, kick R out on the 4; step R L R, kick L.
# Paws rest on the shoulder blades of the rat ahead (line spacing 0.058 m), head turned to
# the side (alternating per bar), tail up in an S. The root travels forward 0.048 m per
# loop at constant speed; planted feet slide back in clip space at exactly that speed.
# ---------------------------------------------------------------------------------
CONGA_TRAVEL = 0.048
CONGA_SPACING = 0.052


def travel_foot(base, plants, kicks, v, N, side):
    """plants: [(land, lift)] cyclic; kicks: {swing_index: kick_beat}. Returns keys."""
    keys = []
    sg = 1 if side == "L" else -1
    for i, (land, lift) in enumerate(plants):
        tp = (lift - land) % N or N
        y_land, y_lift = -v * tp / 2, v * tp / 2
        keys += [(land, add(base, (0, y_land, 0, 0, 0, 0)), "lin"), (land + tp, add(base, (0, y_lift, 0, 0, 0, 0)), "lin")]
        nland, _ = plants[(i + 1) % len(plants)]
        sw = (nland - (land + tp)) % N
        nxt_tp = ((plants[(i + 1) % len(plants)][1] - nland) % N) or N
        y_next = -v * nxt_tp / 2
        t0 = land + tp
        if i in kicks:
            kb = kicks[i]
            keys += [(t0 + 0.12, add(base, (0, y_lift * 0.6, 0.004, 0, 26, 0)), "fast"),
                     (kb, add(base, (0.028 * sg, -0.010, 0.019, 40 * sg, -30, -20)), "hit"),
                     (kb + 0.35, add(base, (0.004 * sg, y_next * 0.5, 0.006, 6 * sg, 8, 0)), "ease"),
                     (t0 + sw - 0.04, add(base, (0, y_next, 0.0012, 0, -6, 0)), "fast")]
        else:
            keys += [(t0 + sw * 0.3, add(base, (0, lerp((y_lift,), (y_next,), 0.3)[0], 0.0055, 0, 22, 8)), "fast"),
                     (t0 + sw * 0.62, add(base, (0, lerp((y_lift,), (y_next,), 0.7)[0], 0.0065, 0, 4, 4)), "ease"),
                     (t0 + sw - 0.04, add(base, (0, y_next, 0.0012, 0, -8, 0)), "fast")]
    return [((t % N), val, m) for t, val, m in keys]


def clip_conga_step():
    c = new("conga_step", 8, kind="travel")
    N = 8
    v = CONGA_TRAVEL / N  # metres per beat, forward = -Y in Blender
    G = groove_down()
    c.poses([(0, G, "ease")])
    bl, br = (0.0015, 0.0, 0, 8, 0, 0), MF((0.0015, 0.0, 0, 8, 0, 0))
    # L lands 0, 2, 5; R lands 1, 4, 6; kicks: R on 3 (swing 2->4), L on 7 (swing 6->8)
    Lp = [(0, 1.6), (2, 4.6), (5, 6.6)]
    Rp = [(1, 2.6), (4, 5.6), (6, 8.6)]
    c.key("foot.L", travel_foot(bl, Lp, {2: 7}, v, N, "L"))
    c.key("foot.R", travel_foot(br, Rp, {0: 3}, v, N, "R"))
    # body: drops on every step, leans away from the kick, pops the hip into it
    hz, hk, ck, dk, nk = [], [], [], [], []
    for b in range(8):
        lfoot = b in (0, 2, 5)
        kick = b in (3, 7)
        sd = 1 if lfoot else -1  # weight side
        if kick:
            sd = -1 if b == 3 else 1  # kicking right -> weight on left
        hz += [(b, (0.003 * sd, 0.0, DOWN_Z - (0.004 if kick else 0.0015)), "hit"), (b + 0.5, (0.0024 * sd, 0.0, UP_Z), "ease")]
        hk += [(b, (12, (18 if kick else 5) * -sd, (8 if kick else 4) * sd), "hit"), (b + 0.5, (10, 3 * -sd, 2 * sd), "ease")]
        ck += [(b, (8, (6 if kick else 3) * sd, -4 * sd), "auto"), (b + 0.5, (8, 2 * sd, -2 * sd), "ease")]
    c.key("hips.loc", hz)
    c.key("hips", hk)
    c.key("chest", ck)
    c.key("spine_01", [(0, (6, 0, 0))])
    # head turned out to the side (bar 1 left, bar 2 right) so the muzzle clears the rat ahead
    c.key("neck", [(0, (-8, 0, 24), "ease"), (3.6, (-8, 0, 24), "ease"), (4.0, (-8, 0, -24), "hit"), (7.6, (-8, 0, -24), "ease")])
    c.key("head", [(b, (8 if b % 2 == 0 else 2, (10 if b < 4 else -10), (18 if b < 4 else -18)), "hit") for b in range(8)] + [(3, (-6, 12, 26), "hit"), (7, (-6, -12, -26), "hit")])
    c.lags.update({"chest": 0.05, "neck": 0.1, "head": 0.12})
    # paws on the shoulders of the rat ahead (chest space, nearly straight arms), squeezing on the kicks
    sh = wrist(0.022, -0.029, 0.102)
    c.key("arm.L", [(b, add(sh, (0, 0, 0.0015 if b in (3, 7) else 0)), "hit") for b in range(8)])
    c.key("arm.R", [(b, MX(add(sh, (0, 0, 0.0015 if b in (3, 7) else 0))), "hit") for b in range(8)])
    c.poses([(0, {"hand.L": (0, 30, -90), "hand.R": ME((0, 30, -90)), "curl.L": (50, 55, 60, 65), "curl.R": (50, 55, 60, 65), "elbow.L": (1, 0.3, -1), "elbow.R": (-1, 0.3, -1)})])
    # tail up in an S, flicks to the kick side
    c.key("tail6", [(0, (30, 0, 10, 0, 60, 0), "auto"), (3, (34, -20, 10, -30, 70, -60), "hit"), (4, (30, 0, 10, 0, 60, 0), "auto"), (7, (34, 20, 10, 30, 70, 60), "hit")])
    c.tail_seg_lag = 0.05
    ears_offbeat(c, 8, 1.0)
    face_base(c, 0.8)
    c.poses([(3, {"face.mouth_open": 0.5, "face.brow_up": 0.7}, "hit"), (3.5, {"face.mouth_open": 0.0, "face.brow_up": 0.2}), (7, {"face.mouth_open": 0.5, "face.brow_up": 0.7}, "hit"), (7.5, {"face.mouth_open": 0.0, "face.brow_up": 0.2})])
    blink(c, 1.5)
    blink(c, 5.5)
    finish_blinks(c)
    c.meta.update(accents=[0, 1, 2, 3, 4, 5, 6, 7], downbeat=[0, 4], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"],
                  travel=[0.0, CONGA_TRAVEL], line_spacing=CONGA_SPACING,
                  contacts_hands="paws on the shoulder blades of the rat ahead (same clip, same beat)")
    return c


CLIPS = [clip_clap_step, clip_hand_jive, clip_partner_spin_a, clip_partner_spin_b, clip_conga_step]
