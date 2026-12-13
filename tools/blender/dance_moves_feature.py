"""Feature moves: tail_twirl, wild_herb, wake_up_join, shake_off, whisker_wave, solo_spotlight.
Keys in beats at 123 BPM (see dance_moves_groove.py for the axis reminder)."""

import math
from mathutils import Vector
from anim_lib import Curve
from dance_moves_lib import (MX, ME, MF, add, lerp, scl, wrist, wristR, CROUCH, neutral, ELBOW_BACK,
                             apply_spin, hands_mid, hand_pt, _dir, TAIL_ARC)
from dance_moves_groove import (new, groove_down, pump, arms_pump, ears_offbeat, tail_swish, face_base, blink, finish_blinks,
                                FOOT_L, FOOT_R, DOWN_Z, UP_Z, ARM_L_GROOVE, HAND_L_GROOVE, CURL_LOOSE, CURL_FIST,
                                CURL_OPEN, JAZZ_L)

UP = Vector((0, 0, 1))
FWD = Vector((0, -1, 0))
LEFT = Vector((1, 0, 0))
POINT = (0, 92, 95, 95)  # index finger extended, others curled
OVERHEAD = (0.028, -0.006, 0.129)
HIP_L = wrist(0.027, 0.006, 0.060)  # paw on the hip (left; mirror with MX)
HIP_HAND = (0, 100, 40)
ELBOW_OUT = (1, 0.2, -0.3)


def smooth(e0, e1, x):
    if e1 == e0:
        return 1.0 if x >= e1 else 0.0
    u = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return u * u * (3 - 2 * u)


def window(t, a0, a1, b0, b1):
    """0 before a0, ramps to 1 at a1, holds, ramps down to 0 between b0 and b1."""
    return smooth(a0, a1, t) * (1 - smooth(b0, b1, t))


def rest_tail(s, yaw=0.0, lift=0.0):
    p0, bp, tp = -2 + TAIL_ARC[0] + lift, 14 + TAIL_ARC[1], 30
    w = max(0.0, (s - 0.5) / 0.5)
    return _dir((p0 + bp * s + tp * w * w, yaw * (0.4 + s)))


def lasso_dir(s, phi, alpha, lean=0.12, s0=0.5, curl=0.0):
    """Tail rises behind the back for s<s0, then spins on a cone (azimuth phi, deg) around an
    axis leaning over the head; the azimuth lags along the length so the loop spirals."""
    A = (UP + FWD * lean).normalized()
    e1 = LEFT
    e2 = A.cross(e1).normalized()
    if s < s0:
        k = smooth(0, s0, s)
        return rest_tail(s).lerp(A, k).normalized()
    u = (s - s0) / (1 - s0)
    ph = math.radians(phi + curl * u * u)  # time lag trails; curl (same sign) hooks the tip into a hoop
    a = math.radians(alpha) * smooth(0, 0.3, u)
    return (A * math.cos(a) + (e1 * math.cos(ph) + e2 * math.sin(ph)) * math.sin(a)).normalized()


def around_right_to_front(s, tip_up=70):
    """Tail sweeps round the rat's right hip to the front (for a two-hand catch)."""
    yaw = -180 * smooth(0.05, 0.62, s)
    pitch = -26 + 30 * smooth(0.3, 0.7, s) + tip_up * smooth(0.75, 1.0, s)
    return _dir((pitch, yaw))


def out_left(s):
    """Tail sweeps round the left side and streams out sideways like a ribbon."""
    yaw = 100 * smooth(0.0, 0.5, s) - 10 * smooth(0.7, 1.0, s)
    pitch = -24 + 24 * smooth(0.2, 0.6, s) + 6 * smooth(0.7, 1.0, s)
    return _dir((pitch, yaw))


# ---------------------------------------------------------------------------------
# tail_twirl: wind-up, lasso the tail overhead (two turns, the right paw twirls a finger
# like a rodeo star), CATCH it in both paws on beat 3, croon into the tip like a mic, fling
# it back up into a counter lasso, catch it in the left paw and flourish it like a ribbon.
# ---------------------------------------------------------------------------------
def clip_tail_twirl():
    c = new("tail_twirl", 8, kind="accent")
    G = groove_down()
    c.poses([(0, G, "ease")])

    def phi1(t):
        return -720 * smooth(0.45, 1.95, t) ** 1.2

    def phi2(t):
        return 180 + 720 * smooth(3.65, 5.85, t) ** 1.2

    def tail_fn(t, s):
        t = t % 8
        ww = window(t, 0.0, 0.4, 0.45, 0.75)
        w1 = window(t, 0.45, 0.8, 1.85, 2.05)
        wh = window(t, 1.9, 2.05, 3.5, 3.75)
        w2 = window(t, 3.55, 3.85, 5.65, 6.0)
        wr = window(t, 5.7, 6.05, 7.2, 7.75)
        w0 = max(0.0, 1 - ww - w1 - wh - w2 - wr)
        d = rest_tail(s) * w0
        d += rest_tail(s, yaw=-70, lift=-6) * ww
        d += lasso_dir(s, phi1(t), 82 * smooth(0.45, 1.0, t), curl=110) * w1
        d += around_right_to_front(s) * wh
        d += lasso_dir(s, phi2(t), 82 * smooth(3.6, 4.1, t), curl=-110) * w2
        d += out_left(s) * wr
        return d.normalized() if d.length > 1e-6 else rest_tail(s)

    c.tail_fn = tail_fn
    c.tail_seg_lag = 0.035

    def reach(t):
        t = t % 8
        cands = [(window(t, 0.5, 0.75, 1.9, 2.0), 6, hand_pt("R")),   # rodeo grip, right paw
                 (window(t, 1.92, 2.04, 3.52, 3.7), 10, hands_mid),   # caught in both paws
                 (window(t, 3.7, 3.95, 5.85, 5.95), 6, hand_pt("L")),  # rodeo grip, left paw
                 (window(t, 5.9, 6.02, 7.2, 7.45), 8, hand_pt("L"))]   # ribbon
        best = max(cands, key=lambda x: x[0])
        return best if best[0] > 0 else None

    c.tail_reach = reach
    c.springs["tail"] = 0.3  # the tail is driven; keep only a little float on the tip

    # body: bounce on every beat, coil on the wind-up, lean into the catches
    hz = [(0, (0, 0.0006, DOWN_Z), "hit"), (0.4, (-0.002, 0.001, DOWN_Z - 0.002), "ease"), (0.75, (0.001, 0, UP_Z), "ease"),
          (1, (0.0015, 0.0006, DOWN_Z + 0.001), "hit"), (1.5, (0.0015, 0.0002, UP_Z), "ease"),
          (2, (0, 0.001, DOWN_Z - 0.0025), "hit"), (2.5, (0, 0.0003, UP_Z - 0.001), "ease"), (3, (0, 0.0008, DOWN_Z - 0.001), "hit"), (3.4, (0, 0.0003, UP_Z), "ease"),
          (3.75, (0.002, 0, UP_Z + 0.0015), "ease"), (4, (0, 0.0006, DOWN_Z + 0.001), "hit"), (4.5, (-0.0015, 0.0002, UP_Z), "ease"), (5, (-0.0015, 0.0006, DOWN_Z + 0.001), "hit"),
          (5.5, (-0.0015, 0.0002, UP_Z), "ease"), (6, (0.003, 0.001, DOWN_Z - 0.0015), "hit"), (6.5, (0.003, 0.0004, UP_Z - 0.001), "ease"), (7, (0.003, 0.0008, DOWN_Z - 0.0005), "hit"), (7.5, (0.001, 0.0003, UP_Z), "ease")]
    c.key("hips.loc", hz)
    c.key("hips", [(0, (9, 0, 0), "hit"), (0.4, (12, 4, -16), "ease"), (0.8, (6, -3, 8), "fast"), (1, (9, -2, 6), "hit"), (1.6, (6, 2, -4), "ease"),
                   (2, (14, 0, 0), "hit"), (3, (10, 2, 0), "hit"), (3.75, (2, -4, 10), "ease"), (4, (9, 2, -6), "hit"), (5, (9, 2, -6), "hit"),
                   (6, (12, -8, 10), "hit"), (7, (10, -6, 8), "hit"), (7.6, (8, 0, 0), "ease")])
    c.key("chest", [(0, (-1, 0, 0)), (0.4, (4, 0, -18), "ease"), (0.8, (-6, 0, 10), "fast"), (1.6, (-6, 0, -6), "ease"), (2, (10, 0, 0), "hit"),
                    (2.6, (-2, 0, 0), "ease"), (3, (-8, 0, 0), "hit"), (3.75, (-12, 0, 8), "ease"), (4.4, (-6, 0, 8)), (5.4, (-6, 0, -6), "ease"),
                    (6, (-2, 10, 14), "hit"), (7, (-2, 6, 10), "auto"), (7.6, (-1, 0, 0), "ease")])
    c.key("neck", [(0, (-6, 0, 0)), (0.8, (-16, 0, 0), "ease"), (1.9, (-16, 0, 0)), (2, (6, 0, 0), "hit"), (2.6, (-6, 0, 0)), (3.7, (-16, 0, 0), "ease"),
                   (5.8, (-16, 0, 0)), (6, (-4, 0, 10), "hit"), (7.4, (-6, 0, 6)), (7.8, (-6, 0, 0), "ease")])
    c.key("head", [(0, (12, 0, 0), "hit"), (0.4, (6, -4, -18), "ease"), (0.9, (-20, 0, 10), "ease"), (1.3, (-24, 6, -6), "auto"), (1.7, (-22, -6, 6), "auto"),
                   (2, (22, 0, 0), "hit"), (2.6, (-4, 6, 0), "ease"), (3, (-14, 10, 0), "hit"), (3.4, (-6, 8, 0)), (3.75, (-22, 0, -8), "ease"),
                   (4.4, (-24, -6, 6)), (5, (-22, 6, -6), "auto"), (5.5, (-22, -6, 6), "auto"), (6, (10, 12, 24), "hit"), (6.5, (4, 10, 20)), (7, (10, 12, 22), "hit"), (7.6, (8, 0, 0), "ease")])
    c.lags.update({"chest": 0.04, "neck": 0.08, "head": 0.1})
    # feet planted; knees out on the catch
    c.key("foot.L", [(0, FOOT_L)])
    c.key("foot.R", [(0, FOOT_R)])
    # right arm: twirls a finger overhead during lasso 1, catches, mic, then to the hip for lasso 2
    oh_r = wristR(*OVERHEAD)
    catch = (0.0105, -0.030, 0.090)
    mic = (0.0085, -0.032, 0.103)

    def circ(base, t, r=0.004, ph=0.0, sgn=1):
        a = math.radians(ph)
        return add(base, (r * math.cos(a), r * math.sin(a) * 0.6 * sgn, 0))

    ar = [(0, MX(ARM_L_GROOVE), "ease"), (0.4, wristR(0.036, 0.006, 0.064), "ease"), (0.75, oh_r, "fast")]
    for i, t in enumerate([1.0, 1.25, 1.5, 1.75]):
        ar.append((t, circ(oh_r, t, ph=-180 * i + 90), "auto"))
    ar += [(1.85, oh_r, "ease"), (2.0, wristR(*catch), "hit"), (2.6, wristR(*mic), "ease"), (3.4, wristR(*mic), "ease"),
           (3.75, wristR(0.040, -0.012, 0.114), "fast"), (4.1, MX(HIP_L), "ease"), (5.8, MX(HIP_L)), (6.0, MX(HIP_L), "hit"), (7.3, MX(HIP_L)), (7.8, MX(ARM_L_GROOVE), "ease")]
    c.key("arm.R", ar)
    c.key("hand.R", [(0, ME(HAND_L_GROOVE)), (0.4, ME((0, 70, 20))), (0.75, ME((0, -90, 0)), "fast"), (1.85, ME((0, -90, 0))), (2, ME((-20, 30, -100)), "hit"),
                     (2.6, ME((-60, 10, -100))), (3.4, ME((-60, 10, -100))), (3.75, ME((-90, -60, 0)), "fast"), (4.1, ME(HIP_HAND), "ease"), (7.3, ME(HIP_HAND)), (7.8, ME(HAND_L_GROOVE), "ease")])
    c.key("curl.R", [(0, CURL_LOOSE), (0.6, POINT, "ease"), (1.85, POINT), (2.0, CURL_FIST, "hit"), (3.55, CURL_FIST), (3.7, CURL_OPEN, "fast"), (4.1, (30, 35, 40, 45), "ease"), (7.4, (30, 35, 40, 45)), (7.8, CURL_LOOSE)])
    c.key("elbow.R", [(0, MX(ELBOW_BACK)), (0.6, MX(ELBOW_OUT), "ease"), (1.85, MX(ELBOW_OUT)), (2, (-1, 0.6, -0.6), "hit"), (3.5, (-1, 0.6, -0.6)), (4.1, MX(ELBOW_OUT), "ease"), (7.4, MX(ELBOW_OUT)), (7.8, MX(ELBOW_BACK), "ease")])
    # left arm: hip during lasso 1, catches, mic, finger twirl for lasso 2, ribbon catch out to the side
    oh_l = wrist(*OVERHEAD)
    side = wrist(0.050, -0.016, 0.101)
    al = [(0, ARM_L_GROOVE, "ease"), (0.5, HIP_L, "ease"), (1.8, HIP_L), (2.0, wrist(*catch), "hit"), (2.6, wrist(*mic), "ease"), (3.4, wrist(*mic), "ease"),
          (3.75, wrist(0.040, -0.012, 0.114), "fast"), (4.0, oh_l, "ease")]
    for i, t in enumerate([4.25, 4.5, 4.75, 5.0, 5.25, 5.5]):
        al.append((t, circ(oh_l, t, ph=180 * i - 90, sgn=-1), "auto"))
    al += [(5.75, oh_l, "ease"), (6.0, side, "hit"), (6.5, add(side, (0.0, 0.0, 0.004)), "ease"), (6.75, add(side, (0.0, 0.0, -0.003)), "hit"),
           (7.0, add(side, (0.0, 0.0, 0.005)), "hit"), (7.35, side, "ease"), (7.8, ARM_L_GROOVE, "ease")]
    c.key("arm.L", al)
    c.key("hand.L", [(0, HAND_L_GROOVE), (0.5, HIP_HAND, "ease"), (1.8, HIP_HAND), (2, (-20, 30, -100), "hit"), (2.6, (-60, 10, -100)), (3.4, (-60, 10, -100)),
                     (3.75, (-90, -60, 0), "fast"), (4.0, (0, -90, 0), "ease"), (5.75, (0, -90, 0)), (6, (-90, -20, 0), "hit"), (7.35, (-90, -20, 0)), (7.8, HAND_L_GROOVE, "ease")])
    c.key("curl.L", [(0, CURL_LOOSE), (0.5, (30, 35, 40, 45), "ease"), (1.8, (30, 35, 40, 45)), (2, CURL_FIST, "hit"), (3.55, CURL_FIST), (3.7, CURL_OPEN, "fast"), (4.0, POINT, "ease"),
                     (5.8, POINT), (6, CURL_FIST, "hit"), (7.3, CURL_FIST), (7.5, CURL_OPEN, "fast"), (7.9, CURL_LOOSE)])
    c.key("elbow.L", [(0, ELBOW_BACK), (0.5, ELBOW_OUT, "ease"), (1.8, ELBOW_OUT), (2, (1, 0.6, -0.6), "hit"), (3.5, (1, 0.6, -0.6)), (4.0, ELBOW_OUT, "ease"), (7.4, (1, 0.2, -0.8)), (7.8, ELBOW_BACK, "ease")])
    c.lags.update({"arm.L": 0.05, "arm.R": 0.05})
    # ears stream away from the spin; perk up on the catch
    for s, sg in (("L", 1), ("R", -1)):
        c.key(f"ear_01.{s}", [(0, (6, 0, 0)), (0.9, (-14, -8 * sg, 0), "ease"), (1.9, (-14, -8 * sg, 0)), (2, (22, 10 * sg, 0), "hit"), (2.6, (0, 0, 0), "ease"),
                              (3.75, (-16, -8 * sg, 0), "ease"), (5.8, (-16, -8 * sg, 0)), (6, (20, 12 * sg, 0), "hit"), (6.7, (4, 2 * sg, 0), "ease"), (7.6, (6, 0, 0))])
    face_base(c, 0.65)
    c.poses([(0.8, {"face.brow_up": 0.7, "face.mouth_open": 0.2}), (1.9, {"face.brow_up": 0.7, "face.mouth_open": 0.2}), (2, {"face.brow_up": 1.0, "face.mouth_open": 0.0, "face.smile": 0.9}, "hit"),
             (2.7, {"face.brow_up": 0.4, "face.mouth_open": 0.0}), (3, {"face.mouth_open": 0.7, "face.brow_up": 0.8}, "hit"), (3.4, {"face.mouth_open": 0.4}), (3.6, {"face.mouth_open": 0.0}),
             (5.8, {"face.brow_up": 0.6}), (6, {"face.brow_up": 0.2, "face.smile": 1.0}, "hit"), (7.6, {"face.smile": 0.65, "face.brow_up": 0.15})])
    c.poses([(2.75, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (2.95, {"face.blink_L": 1.0, "face.blink_R": 1.0}, "ease"), (3.4, {"face.blink_L": 1.0, "face.blink_R": 1.0}), (3.6, {"face.blink_L": 0.0, "face.blink_R": 0.0}, "ease"),
             (0, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (6.9, {"face.blink_L": 0.0}), (7.0, {"face.blink_L": 1.0}, "hit"), (7.25, {"face.blink_L": 0.0}, "ease")])
    c.events += [(2, "tail_catch", {"hands": "LR"}), (3.7, "tail_release", {}), (6, "tail_catch", {"hands": "L"}), (7.4, "tail_release", {})]
    c.meta.update(accents=[0, 1, 2, 3, 4, 6, 7], downbeat=[0, 4], energy="mid", space=0.09, personality=["bold", "wild"])
    return c


# ---------------------------------------------------------------------------------
# wild_herb: the young herb rat. Star-struck joy, all on the beat: jump (land on 2),
# hop-spin, hop-kicks, running feet, a star jump (land on 6), head-bangs, counter spin.
# ---------------------------------------------------------------------------------
def jump_keys(t0, apex, land, h=0.028, tuck=0.018, low=-0.0185, after=-0.011, xw=0.0):
    """hips.loc z keys and foot (x-spread, z, roll) keys for a two-footed jump."""
    hz = [(t0 - 0.1, low, "ease"), (t0, low + 0.006, "fast"), (apex, h, "ease"), (land - 0.04, -0.008, "fast"), (land, low, "hit"), (land + 0.22, after, "ease")]
    fz = [(t0 - 0.02, (0, 0, 0), "ease"), (t0 + 0.07, (xw * 0.5, tuck * 0.4, 28), "fast"), (apex, (xw, tuck, 12), "ease"), (land - 0.05, (xw * 0.2, 0.0012, -6), "fast"), (land, (0, 0, 0), "hit")]
    return hz, fz


def clip_wild_herb():
    c = new("wild_herb", 8, kind="solo")
    G = groove_down()
    c.poses([(0, G, "ease")])
    # ---- height: jump 1 (0.5 -> 1), hop-spin (1.2 -> 1.9), hop kicks, run, star jump (4.5 -> 5), hop-spin back (6.1 -> 6.9)
    hz1, fz1 = jump_keys(0.5, 0.74, 1.0)
    hz2, fz2 = jump_keys(4.5, 4.74, 5.0, h=0.032, tuck=0.020, xw=0.013)
    Z = [(0, DOWN_Z - 0.004, "hit"), (0.3, DOWN_Z - 0.0045, "ease")] + hz1 + [
        (1.2, DOWN_Z - 0.002, "fast"), (1.5, -0.002, "ease"), (1.85, -0.007, "fast"), (2.0, DOWN_Z - 0.003, "hit"),
        (2.25, UP_Z + 0.002, "ease"), (2.5, DOWN_Z, "hit"), (2.75, UP_Z + 0.002, "ease"), (3.0, DOWN_Z, "hit")]
    for i in range(4):
        t = 3.0 + i * 0.25
        Z += [(t + 0.125, UP_Z + 0.0015, "ease"), (t + 0.25, DOWN_Z + 0.001, "hit")]
    Z = [k for k in Z if k[0] < 4.0] + [(4.0, DOWN_Z - 0.003, "hit")] + hz2 + [
        (5.5, DOWN_Z, "hit"), (5.25, UP_Z, "ease"), (5.75, UP_Z, "ease"), (6.0, DOWN_Z - 0.002, "hit"),
        (6.15, DOWN_Z - 0.001, "fast"), (6.5, -0.002, "ease"), (6.85, -0.007, "fast"), (7.0, DOWN_Z - 0.003, "hit"),
        (7.25, UP_Z, "ease"), (7.5, DOWN_Z, "hit"), (7.7, DOWN_Z - 0.003, "ease")]
    Z = sorted({round(k[0], 4): k for k in Z}.values())
    c.key("hips.loc", [(t, (0, 0.0008, z), m) for t, z, m in Z])
    # ---- feet (base, before the spin carries them)
    fl = {0: (FOOT_L, "ease")}
    fr = {0: (FOOT_R, "ease")}

    def put(d, t, v, m):
        d[round(t, 4)] = (v, m)

    for t, (xw, z, roll), m in fz1 + fz2:
        put(fl, t, add(FOOT_L, (xw, 0, z, 0, roll, 0)), m)
        put(fr, t, add(FOOT_R, (-xw, 0, z, 0, roll, 0)), m)
    for t0, t1 in ((1.2, 1.9), (6.15, 6.85)):  # hop spins: little hop, feet tucked under
        for d, F in ((fl, FOOT_L), (fr, FOOT_R)):
            put(d, t0 - 0.05, F, "ease")
            put(d, t0 + 0.08, add(F, (0, 0, 0.004, 0, 18, 0)), "fast")
            put(d, (t0 + t1) / 2, add(F, (0, 0, 0.007, 0, 10, 0)), "ease")
            put(d, t1 - 0.05, add(F, (0, 0, 0.0012, 0, -4, 0)), "fast")
            put(d, t1 + 0.1, F, "hit")
    # hop kicks: left kicks out on 2.25, right on 2.75
    put(fl, 2.05, FOOT_L, "ease"); put(fl, 2.25, add(FOOT_L, (0.008, -0.006, 0.009, 20, -20, -20)), "fast"); put(fl, 2.45, FOOT_L, "hit")
    put(fr, 2.55, FOOT_R, "ease"); put(fr, 2.75, add(FOOT_R, (-0.008, -0.006, 0.009, -20, -20, -20)), "fast"); put(fr, 2.95, FOOT_R, "hit")
    # running feet on 16ths 3..4
    for i in range(4):
        t = 3.0 + i * 0.25
        d, F = (fl, FOOT_L) if i % 2 == 0 else (fr, FOOT_R)
        put(d, t + 0.02, F, "ease"); put(d, t + 0.125, add(F, (0, 0.002, 0.008, 0, 24, 10)), "fast"); put(d, t + 0.24, F, "hit")
    # wiggle on 7..8 stays planted
    c.key("foot.L", [(t, v, m) for t, (v, m) in sorted(fl.items())])
    c.key("foot.R", [(t, v, m) for t, (v, m) in sorted(fr.items())])
    c.key("knee.L", [(0, (0.35, -1, 0.1)), (4.6, (0.9, -1, 0.3)), (5.1, (0.35, -1, 0.1))])
    c.key("knee.R", [(0, (-0.35, -1, 0.1)), (4.6, (-0.9, -1, 0.3)), (5.1, (-0.35, -1, 0.1))])
    # ---- torso (spin added on top)
    c.key("hips", [(0, (16, 0, 0), "hit"), (0.4, (20, 0, 0), "ease"), (0.6, (-6, 0, 0), "fast"), (0.75, (-8, 0, 0), "ease"), (1.0, (16, 0, 0), "hit"),
                   (1.5, (4, 0, 0), "ease"), (2.0, (14, 4, 6), "hit"), (2.25, (8, -8, -10), "fast"), (2.75, (8, 8, 10), "fast"), (3.0, (12, 0, 0), "hit"),
                   (3.5, (10, 4, 0), "auto"), (4.0, (18, 0, 0), "hit"), (4.4, (22, 0, 0), "ease"), (4.6, (-8, 0, 0), "fast"), (4.75, (-10, 0, 0), "ease"),
                   (5.0, (18, 0, 0), "hit"), (5.5, (14, 0, 0), "hit"), (6.0, (14, 0, 0), "hit"), (6.5, (4, 0, 0), "ease"), (7.0, (14, -6, -10), "hit"),
                   (7.25, (10, 6, 10), "fast"), (7.5, (12, -6, -10), "fast"), (7.75, (16, 0, 0), "ease")])
    c.key("chest", [(0, (6, 0, 0), "hit"), (0.4, (10, 0, 0), "ease"), (0.7, (-16, 0, 0), "fast"), (1.0, (8, 0, 0), "hit"), (1.5, (-6, 0, 0)), (2.0, (2, 0, 0), "hit"),
                    (2.25, (-4, 8, 10), "fast"), (2.75, (-4, -8, -10), "fast"), (3.0, (2, 0, 0), "hit"), (3.25, (0, 4, 10)), (3.5, (0, -4, -10)), (3.75, (0, 4, 10)),
                    (4.0, (8, 0, 0), "hit"), (4.4, (12, 0, 0), "ease"), (4.7, (-20, 0, 0), "fast"), (5.0, (8, 0, 0), "hit"), (5.25, (-6, 0, 0)), (5.5, (10, 0, 0), "hit"),
                    (5.75, (-6, 0, 0)), (6.0, (4, 0, 0), "hit"), (6.5, (-6, 0, 0)), (7.0, (2, -8, 12), "hit"), (7.25, (2, 8, -12), "fast"), (7.5, (2, -8, 12), "fast"), (7.75, (6, 0, 0), "ease")])
    c.key("neck", [(0, (-6, 0, 0))])
    c.key("head", [(0, (20, 0, 0), "hit"), (0.4, (24, 0, 0), "ease"), (0.75, (-30, 0, 0), "fast"), (1.0, (18, 0, 0), "hit"), (1.5, (-14, 0, 0), "ease"), (2.0, (14, 8, 0), "hit"),
                   (2.25, (-6, -14, -10), "fast"), (2.75, (-6, 14, 10), "fast"), (3.0, (10, 0, 0), "hit"), (3.5, (-4, 0, 0)), (4.0, (20, 0, 0), "hit"), (4.4, (24, 0, 0), "ease"),
                   (4.75, (-34, 0, 0), "fast"), (5.0, (28, 0, 0), "hit"), (5.25, (-14, 0, 0), "ease"), (5.5, (28, 0, 0), "hit"), (5.75, (-14, 0, 0), "ease"), (6.0, (16, 0, 0), "hit"),
                   (6.5, (-12, 0, 0), "ease"), (7.0, (10, 12, 14), "hit"), (7.25, (8, -12, -14), "fast"), (7.5, (8, 12, 14), "fast"), (7.75, (16, 0, 0), "ease")])
    c.lags.update({"chest": 0.04, "neck": 0.06, "head": 0.08})
    apply_spin(c, [(0, 0, "ease"), (1.2, 0, "ease"), (1.9, -360, "ease"), (6.15, -360, "ease"), (6.85, 0, "ease")])
    # ---- arms: flail with joy, all landing on the beat
    up_l, up_r = wrist(*OVERHEAD), wristR(*OVERHEAD)
    vee_l, vee_r = wrist(0.046, -0.008, 0.123), wristR(0.046, -0.008, 0.123)
    low_l, low_r = wrist(0.044, 0.010, 0.062), wristR(0.044, 0.010, 0.062)
    back_l, back_r = wrist(0.030, 0.020, 0.066), wristR(0.030, 0.020, 0.066)
    tuck_l, tuck_r = wrist(0.018, -0.026, 0.090), wristR(0.018, -0.026, 0.090)
    pump_l, pump_r = wrist(0.026, -0.018, 0.122), wristR(0.026, -0.018, 0.122)
    AL = [(0, back_l, "hit"), (0.4, back_l, "ease"), (0.75, vee_l, "fast"), (1.0, low_l, "hit"), (1.2, tuck_l, "ease"), (1.9, tuck_l, "ease"), (2.0, up_l, "hit"),
          (2.5, low_l, "fast"), (3.0, up_l, "hit"), (3.25, tuck_l, "auto"), (3.5, add(tuck_l, (0, -0.006, 0.008)), "auto"), (3.75, tuck_l, "auto"), (4.0, back_l, "hit"), (4.4, back_l, "ease"),
          (4.75, vee_l, "fast"), (5.0, pump_l, "hit"), (5.25, tuck_l, "ease"), (5.5, pump_l, "hit"), (5.75, tuck_l, "ease"), (6.0, low_l, "hit"), (6.2, tuck_l, "ease"), (6.85, tuck_l, "ease"),
          (7.0, vee_l, "hit"), (7.5, add(vee_l, (0.002, 0, -0.006)), "auto"), (7.75, back_l, "ease")]
    AR = [(0, back_r, "hit"), (0.4, back_r, "ease"), (0.75, vee_r, "fast"), (1.0, low_r, "hit"), (1.2, tuck_r, "ease"), (1.9, tuck_r, "ease"), (2.0, low_r, "hit"),
          (2.5, up_r, "fast"), (3.0, low_r, "hit"), (3.25, add(tuck_r, (0, -0.006, 0.008)), "auto"), (3.5, tuck_r, "auto"), (3.75, add(tuck_r, (0, -0.006, 0.008)), "auto"), (4.0, back_r, "hit"),
          (4.4, back_r, "ease"), (4.75, vee_r, "fast"), (5.0, pump_r, "hit"), (5.25, tuck_r, "ease"), (5.5, pump_r, "hit"), (5.75, tuck_r, "ease"), (6.0, low_r, "hit"), (6.2, tuck_r, "ease"),
          (6.85, tuck_r, "ease"), (7.0, vee_r, "hit"), (7.5, add(vee_r, (-0.002, 0, -0.006)), "auto"), (7.75, back_r, "ease")]
    c.key("arm.L", AL)
    c.key("arm.R", AR)
    HL = [(0, (0, 60, 40)), (0.4, (0, 60, 40)), (0.75, JAZZ_L, "fast"), (1.0, (0, 70, -10), "hit"), (1.2, (-20, 30, -90)), (1.9, (-20, 30, -90)), (2.0, JAZZ_L, "hit"), (2.5, (0, 70, -10)), (3.0, JAZZ_L, "hit"),
          (3.25, (-20, 30, -90)), (4.0, (0, 60, 40), "hit"), (4.75, JAZZ_L, "fast"), (5.0, (0, -60, -60), "hit"), (5.75, (0, -60, -60)), (6.0, (0, 70, -10), "hit"), (6.2, (-20, 30, -90)), (6.85, (-20, 30, -90)),
          (7.0, JAZZ_L, "hit"), (7.75, (0, 60, 40), "ease")]
    c.key("hand.L", HL)
    c.key("hand.R", [(t, ME(v), *m) for t, v, *m in HL])
    CU = [(0, CURL_LOOSE), (0.75, CURL_OPEN, "fast"), (1.0, CURL_LOOSE, "hit"), (2.0, CURL_OPEN, "hit"), (3.25, CURL_FIST), (4.0, CURL_LOOSE, "hit"), (4.75, CURL_OPEN, "fast"), (5.0, CURL_FIST, "hit"),
          (5.75, CURL_FIST), (6.0, CURL_LOOSE, "hit"), (7.0, CURL_OPEN, "hit"), (7.1, (20, 5, 25, 10)), (7.2, CURL_OPEN), (7.3, (20, 5, 25, 10)), (7.4, CURL_OPEN), (7.75, CURL_LOOSE, "ease")]
    c.key("curl.L", CU)
    c.key("curl.R", CU)
    c.key("elbow.L", [(0, ELBOW_BACK), (0.6, ELBOW_OUT, "fast"), (1.2, (1, 0.6, -0.6)), (2.0, ELBOW_OUT), (7.75, ELBOW_BACK, "ease")])
    c.key("elbow.R", [(0, MX(ELBOW_BACK)), (0.6, MX(ELBOW_OUT), "fast"), (1.2, (-1, 0.6, -0.6)), (2.0, MX(ELBOW_OUT)), (7.75, MX(ELBOW_BACK), "ease")])
    c.lags.update({"arm.L": 0.06, "arm.R": 0.08, "hand.L": 0.05, "hand.R": 0.05})
    # tail streams up in the air time, whips in the spins
    c.key("tail6", [(0, (-8, 0, 10, 0, 30, 0), "hit"), (0.6, (-16, 0, 6, 0, 20, 0), "fast"), (0.9, (30, 0, 30, 0, 50, 0), "ease"), (1.1, (0, 0, 20, 0, 40, 0)),
                    (1.5, (10, 30, 30, 40, 50, 60), "auto"), (2.0, (0, -10, 20, -20, 40, -30), "hit"), (2.5, (4, 20, 20, 30, 40, 40)), (3.0, (4, -20, 20, -30, 40, -40)),
                    (4.0, (-8, 0, 10, 0, 30, 0), "hit"), (4.6, (-16, 0, 6, 0, 20, 0), "fast"), (4.9, (36, 0, 30, 0, 60, 0), "ease"), (5.25, (6, 0, 24, 0, 40, 0)),
                    (6.0, (0, 10, 20, 20, 40, 30)), (6.5, (10, -30, 30, -40, 50, -60), "auto"), (7.0, (4, 20, 20, 30, 40, 40), "hit"), (7.5, (4, -20, 20, -30, 40, -40))])
    c.tail_seg_lag = 0.05
    for s, sg in (("L", 1), ("R", -1)):
        c.key(f"ear_01.{s}", [(0, (10, 6 * sg, 0), "hit"), (0.75, (-24, -10 * sg, 0), "fast"), (1.0, (28, 14 * sg, 0), "hit"), (1.5, (-10, -18 * sg, 0)), (2.0, (20, 10 * sg, 0), "hit"),
                              (3.0, (14, 8 * sg, 0), "hit"), (4.75, (-26, -10 * sg, 0), "fast"), (5.0, (30, 14 * sg, 0), "hit"), (5.25, (-10, 0, 0)), (5.5, (26, 12 * sg, 0), "hit"),
                              (6.5, (-10, -18 * sg, 0)), (7.0, (18, 10 * sg, 0), "hit")])
    c.springs["ears"] = 1.3
    c.springs["belly"] = 0.5
    face_base(c, 0.9, 0.6)
    c.poses([(0.5, {"face.mouth_open": 0.1}), (0.75, {"face.mouth_open": 0.8, "face.brow_up": 1.0}, "fast"), (1.0, {"face.mouth_open": 0.3, "face.brow_up": 0.5}, "hit"),
             (2.0, {"face.mouth_open": 0.6}, "hit"), (3.0, {"face.mouth_open": 0.3}), (4.75, {"face.mouth_open": 1.0, "face.brow_up": 1.0}, "fast"), (5.0, {"face.mouth_open": 0.4, "face.brow_up": 0.6}, "hit"),
             (7.0, {"face.mouth_open": 0.7}, "hit"), (7.75, {"face.mouth_open": 0.0, "face.brow_up": 0.6})])
    blink(c, 1.0, 0.15)
    blink(c, 5.0, 0.15)
    finish_blinks(c)
    c.meta.update(accents=[0, 1, 2, 3, 4, 5, 5.5, 6, 7], downbeat=[0, 4], energy="high", space=0.10, personality=["wild"])
    return c


# ---------------------------------------------------------------------------------
# wake_up_join (napper, one-shot): dozing on its feet; one ear twitches to the music, then
# the other; eyes crack open; a huge yawn + full-body stretch on tiptoe; flop, double
# blink, head shake; hears the groove, tries to step in, stumbles, catches itself, and
# bounces into the groove, landing on GROOVE_DOWN at beat 12.
# ---------------------------------------------------------------------------------
def clip_wake_up_join():
    c = new("wake_up_join", 12, loop=False, kind="wake")
    G = groove_down()
    st = (0.002, 0.0, 0, 10, 0, 0)
    slump = {"hips.loc": (0.0, 0.0015, CROUCH - 0.0045), "hips": (16, 0, 0), "spine_01": (10, 0, 0), "spine_02": (8, 0, 0), "chest": (10, 0, 0),
             "neck": (16, 0, 0), "head": (24, 6, 8), "foot.L": st, "foot.R": MF(st), "knee.L": (0.3, -1, 0.1), "knee.R": (-0.3, -1, 0.1),
             "arm.L": wrist(0.026, -0.010, 0.050), "arm.R": wristR(0.026, -0.010, 0.050), "hand.L": (0, 85, -10), "hand.R": ME((0, 85, -10)),
             "curl.L": (30, 35, 40, 45), "curl.R": (30, 35, 40, 45), "elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK),
             "tail6": (-30, 10, 0, 20, 0, 30),
             "ear_01.L": (30, 26, 0), "ear_01.R": (30, -26, 0), "ear_02.L": (24, 10, 0), "ear_02.R": (24, -10, 0), "jaw": (4, 0, 0)}
    c.poses([(0, slump, "ease")])
    # breathing while asleep: slow inhale/exhale over 2 beats
    br = [(0, slump["hips.loc"], "ease"), (1.1, add(slump["hips.loc"], (0, -0.0003, 0.0009)), "ease"), (2, slump["hips.loc"], "ease"), (3.1, add(slump["hips.loc"], (0, -0.0003, 0.0009)), "ease"), (4, add(slump["hips.loc"], (0, 0, 0.0006)), "ease")]
    c.poses([(t, {"hips.loc": (v, m)}) for t, v, m in br])
    c.poses([(1.1, {"chest": (6, 0, 0), "head": (22, 6, 8)}, "ease"), (2, {"chest": (10, 0, 0), "head": (25, 6, 8)}, "ease"), (3.1, {"chest": (6, 0, 0)}, "ease"), (3.6, {"head": (18, 2, 4), "neck": (12, 0, 0)}, "ease")])
    # ear twitches (right on 2, left on 3)
    c.poses([(1.9, {"ear_01.R": (30, -26, 0)}), (2.0, {"ear_01.R": (-12, 0, -10)}, "hit"), (2.15, {"ear_01.R": (2, -6, 0)}), (2.3, {"ear_01.R": (-8, 0, -6)}, "ease"),
             (2.9, {"ear_01.L": (30, 26, 0)}), (3.0, {"ear_01.L": (-12, 0, 10)}, "hit"), (3.15, {"ear_01.L": (2, 6, 0)}), (3.3, {"ear_01.L": (-8, 0, 6)}, "ease")])
    # eyes open on 4, yawn + stretch 4.5 -> 5.5, flop on 6
    stretch = {"hips.loc": (0.0, -0.001, CROUCH + 0.0042), "hips": (-6, 0, 0), "spine_01": (-8, 0, 0), "spine_02": (-8, 0, 0), "chest": (-14, 0, 0),
               "neck": (-12, 0, 0), "head": (-26, 0, 0), "foot.L": add(st, (0, 0, 0, 0, 24, 0)), "foot.R": add(MF(st), (0, 0, 0, 0, 24, 0)),
               "arm.L": wrist(0.024, 0.002, 0.133), "arm.R": wristR(0.024, 0.002, 0.133), "hand.L": (0, -90, 0), "hand.R": ME((0, -90, 0)),
               "curl.L": CURL_OPEN, "curl.R": CURL_OPEN, "elbow.L": ELBOW_OUT, "elbow.R": MX(ELBOW_OUT), "tail6": (20, 0, -10, 0, -6, 0),
               "ear_01.L": (-20, -10, 0), "ear_01.R": (-20, 10, 0), "ear_02.L": (-10, 0, 0), "ear_02.R": (-10, 0, 0), "jaw": (26, 0, 0)}
    c.poses([(4, {"head": (12, 2, 2), "neck": (8, 0, 0), "spine_02": (6, 0, 0)}, "ease"), (4.5, {**{k: slump[k] for k in ("foot.L", "foot.R", "arm.L", "arm.R", "hand.L", "hand.R", "curl.L", "curl.R", "elbow.L", "elbow.R")}, "jaw": (8, 0, 0)}, "ease"),
             (5.5, stretch, "ease"), (5.75, {"arm.L": wrist(0.032, -0.002, 0.134), "arm.R": wristR(0.032, -0.002, 0.134), "head": (-28, 2, 0)}, "ease")])
    flop = {"hips.loc": (0.0, 0.001, CROUCH - 0.0035), "hips": (12, 0, 0), "spine_01": (6, 0, 0), "spine_02": (4, 0, 0), "chest": (6, 0, 0), "neck": (4, 0, 0), "head": (14, 0, 0),
            "foot.L": st, "foot.R": MF(st), "arm.L": wrist(0.030, -0.006, 0.058), "arm.R": wristR(0.030, -0.006, 0.058), "hand.L": (0, 85, -10), "hand.R": ME((0, 85, -10)),
            "curl.L": (30, 35, 40, 45), "curl.R": (30, 35, 40, 45), "elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK), "tail6": (-20, 0, 10, 0, 20, 0),
            "ear_01.L": (16, 14, 0), "ear_01.R": (16, -14, 0), "ear_02.L": (14, 6, 0), "ear_02.R": (14, -6, 0), "jaw": (0, 0, 0)}
    c.poses([(6.0, flop, "hit")])
    # head shake 6.4 - 6.9 (ears flap), then hears the groove on 7: snaps to look, ears up
    c.poses([(6.4, {"head": (10, 0, 0)}), (6.5, {"head": (8, 6, 22)}, "fast"), (6.62, {"head": (8, -6, -22)}, "fast"), (6.74, {"head": (8, 5, 16)}, "fast"), (6.86, {"head": (10, -3, -8)}, "fast"), (6.95, {"head": (8, 0, 0)}, "ease")])
    look = {"head": (-8, -8, 30), "neck": (-4, 0, 10), "chest": (0, 0, 8), "hips.loc": (0.0, 0.0006, CROUCH - 0.001), "hips": (6, 0, 4),
            "ear_01.L": (-14, -4, 0), "ear_01.R": (-14, 4, 0), "ear_02.L": (-6, 0, 0), "ear_02.R": (-6, 0, 0), "tail6": (0, 0, 14, 0, 30, 0)}
    c.poses([(7.0, look, "hit"), (7.4, {"head": (-4, -6, 24)}, "ease")])
    # step in on 7.5 -> trips: the left foot snags, body pitches forward, right foot shoots out to catch on 8
    c.poses([(7.5, {"foot.L": st, "foot.R": MF(st), "hips": (10, 0, 4), "chest": (2, 0, 6), "arm.L": wrist(0.030, -0.006, 0.062), "arm.R": wristR(0.030, -0.006, 0.062)}, "ease"),
             (7.75, {"foot.L": add(st, (0, -0.004, 0.004, 0, 30, 0)), "hips": (26, 0, 0), "chest": (14, 0, 0), "head": (6, 0, 6), "hips.loc": (0.0, -0.004, CROUCH - 0.001),
                     "arm.L": wrist(0.046, -0.016, 0.104), "arm.R": wristR(0.044, 0.006, 0.112), "hand.L": (-90, -40, 0), "hand.R": ME((-90, -60, 0)), "curl.L": CURL_OPEN, "curl.R": CURL_OPEN,
                     "elbow.L": ELBOW_OUT, "elbow.R": MX(ELBOW_OUT), "tail6": (30, -20, 20, -40, 40, -60)}, "fast"),
             (8.0, {"foot.L": add(st, (0, 0.002, 0, 0, 20, 0)), "foot.R": add(MF(st), (0, -0.016, 0, -6, 0, 0)), "hips": (22, 0, -6), "chest": (6, 0, 0), "head": (16, 0, 0),
                    "hips.loc": (0.0, -0.007, CROUCH - 0.006), "arm.L": wrist(0.050, -0.004, 0.090), "arm.R": wristR(0.040, -0.030, 0.096), "hand.L": (-60, 0, 0), "hand.R": ME((-90, 0, -60)),
                    "tail6": (20, 20, 10, 30, 20, 40), "jaw": (10, 0, 0)}, "hit"),
             (8.25, {"arm.L": wrist(0.046, -0.014, 0.110), "arm.R": wristR(0.048, 0.004, 0.100)}, "auto"),
             (8.5, {"foot.L": st, "hips.loc": (0.0, -0.004, CROUCH - 0.002), "hips": (8, 0, 0), "chest": (-4, 0, 0), "head": (-6, 0, 0), "jaw": (0, 0, 0)}, "ease"),
             (9.0, {"foot.R": MF(st), "hips.loc": (0.0, 0.0006, DOWN_Z), "hips": (10, 0, 0), "chest": (-1, 0, 0), "head": (14, 0, 0), "arm.L": ARM_L_GROOVE, "arm.R": MX(ARM_L_GROOVE),
                    "hand.L": HAND_L_GROOVE, "hand.R": ME(HAND_L_GROOVE), "curl.L": CURL_LOOSE, "curl.R": CURL_LOOSE, "elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK)}, "hit")])
    # foot.R lifts during the catch step
    c.poses([(7.8, {"foot.R": add(MF(st), (0, -0.008, 0.006, -4, 10, 0))}, "fast"), (8.75, {"foot.R": add(MF(st), (0, -0.008, 0.005, -2, 10, 0))}, "ease")])
    # bounce into the groove: 9, 10, 11 growing, GROOVE_DOWN at 12
    for b, k in ((9, 0.6), (10, 0.85), (11, 1.0)):
        sd = 1 if b % 2 else -1
        c.poses([(b + 0.5, {"hips.loc": (0.002 * sd, 0.0003, UP_Z + 0.001), "hips": (4, 4 * sd, 6 * sd), "head": (-14 * k, 4 * sd, 0),
                            "arm.L": wrist(0.031, -0.024, 0.088), "arm.R": wristR(0.031, -0.024, 0.088)}, "ease"),
                 (b + 1, {"hips.loc": (0.0, 0.0006, DOWN_Z - 0.003 * k), "hips": (12 + 4 * k, 0, 0), "head": (16 + 14 * k, 0, 0),
                          "arm.L": wrist(0.040, 0.006, 0.064), "arm.R": wristR(0.040, 0.006, 0.064)}, "hit")])
    c.poses([(9.0, {"foot.L": FOOT_L, "foot.R": FOOT_R}, "hit"), (12, G, "hit")])
    c.poses([(9.5, {"ear_01.L": (-6, -4, 0), "ear_01.R": (-6, 4, 0)}), (10, {"ear_01.L": (16, 8, 0), "ear_01.R": (16, -8, 0)}, "hit"), (10.5, {"ear_01.L": (-6, -4, 0), "ear_01.R": (-6, 4, 0)}),
             (11, {"ear_01.L": (20, 10, 0), "ear_01.R": (20, -10, 0)}, "hit"), (11.5, {"ear_01.L": (-6, -4, 0), "ear_01.R": (-6, 4, 0)})])
    c.lags.update({"head": 0.06, "chest": 0.03, "arm.L": 0.06, "arm.R": 0.08})
    c.springs["ears"] = 1.2
    # face: asleep (lids shut, mouth a little open), half-open at 4, yawn, blinks, smile grows
    shut = {"face.blink_L": 1.0, "face.blink_R": 1.0, "face.mouth_open": 0.15, "face.smile": 0.0, "face.brow_up": 0.0, "face.cheek_puff": 0.0}
    c.poses([(0, shut), (1.0, {"face.cheek_puff": 0.5}, "ease"), (2.0, {"face.cheek_puff": 0.0}, "ease"), (3.0, {"face.cheek_puff": 0.5}, "ease"), (3.8, {"face.cheek_puff": 0.0}),
             (3.9, {"face.blink_L": 1.0, "face.blink_R": 1.0}), (4.1, {"face.blink_L": 0.55, "face.blink_R": 0.6}, "ease"), (4.4, {"face.blink_L": 0.6, "face.blink_R": 0.6}),
             (4.6, {"face.blink_L": 1.0, "face.blink_R": 1.0, "face.mouth_open": 0.3}, "ease"), (5.5, {"face.mouth_open": 1.0, "face.brow_up": 0.6}, "ease"), (5.8, {"face.mouth_open": 1.0, "face.blink_L": 1.0, "face.blink_R": 1.0}),
             (6.0, {"face.mouth_open": 0.1, "face.brow_up": 0.0, "face.blink_L": 0.5, "face.blink_R": 0.5}, "hit"),
             (6.15, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (6.25, {"face.blink_L": 1.0, "face.blink_R": 1.0}, "fast"), (6.35, {"face.blink_L": 0.0, "face.blink_R": 0.0}),
             (6.45, {"face.blink_L": 1.0, "face.blink_R": 1.0}, "fast"), (6.55, {"face.blink_L": 0.0, "face.blink_R": 0.0}),
             (7.0, {"face.brow_up": 1.0, "face.smile": 0.2, "face.mouth_open": 0.0}, "hit"), (7.75, {"face.brow_up": 1.0, "face.mouth_open": 0.6, "face.smile": 0.0}, "fast"),
             (8.0, {"face.mouth_open": 0.5, "face.blink_L": 0.0, "face.blink_R": 0.0}), (8.5, {"face.mouth_open": 0.0, "face.smile": 0.4, "face.brow_up": 0.5}), (9.0, {"face.smile": 0.55}),
             (12, {"face.smile": 0.7, "face.brow_up": 0.2, "face.mouth_open": 0.0, "face.blink_L": 0.0, "face.blink_R": 0.0, "face.cheek_puff": 0.0})])
    c.events += [(2, "ear_twitch", {"side": "R"}), (3, "ear_twitch", {"side": "L"}), (4, "eyes_open", {}), (5.5, "yawn", {}), (8, "stumble", {}), (9, "joined", {})]
    c.meta.update(accents=[2, 3, 4, 6, 7, 8, 9, 10, 11, 12], downbeat=[4, 8, 12], energy="mid", space=0.08, personality=["sleepy"], joined_at=9.0)
    return c


# ---------------------------------------------------------------------------------
# shake_off (one-shot transition back to work): a wet-dog shake that starts at the head
# and rolls down to the tail, decaying; dust the paws off twice; exhale; neutral idle.
# ---------------------------------------------------------------------------------
def clip_shake_off():
    c = new("shake_off", 4, loop=False, kind="transition")
    G = groove_down()
    N = neutral()
    c.poses([(0, G, "hit")])
    c.poses([(0.25, {"hips.loc": (0, 0.0008, DOWN_Z - 0.002), "hips": (14, 0, 0), "head": (20, 0, 0), "chest": (6, 0, 0)}, "ease")])
    # shake: 0.3 -> 1.75 on 16ths, amplitude decays; lags roll it head -> chest -> hips -> tail
    hd, ch, hp, tl = [], [], [], []
    n = 12
    for i in range(n):
        t = 0.3 + i * 0.125
        a = (1 - i / n) ** 1.3
        sd = 1 if i % 2 == 0 else -1
        hd.append((t, (12, 14 * sd * a, 48 * sd * a), "fast"))
        ch.append((t, (2, 9 * sd * a, 30 * sd * a), "fast"))
        hp.append((t, (10, 6 * sd * a, 18 * sd * a), "fast"))
        tl.append((t, (0, 40 * sd * a, 20, 60 * sd * a, 30, 80 * sd * a), "fast"))
    c.poses([(t, {"head": (v, m)}) for t, v, m in hd] + [(t, {"chest": (v, m)}) for t, v, m in ch] + [(t, {"hips": (v, m)}) for t, v, m in hp] + [(t, {"tail6": (v, m)}) for t, v, m in tl])
    c.lags.update({"head": 0.0, "chest": 0.05, "hips": 0.1})
    c.tail_seg_lag = 0.02
    c.poses([(1.75, {"head": (6, 0, 0), "chest": (2, 0, 0), "hips": (8, 0, 0), "tail6": (-4, 0, 14, 0, 30, 0), "hips.loc": (0, 0.0004, CROUCH - 0.003)}, "ease")])
    # dust off the paws: L brushes over R on 2, R over L on 2.25
    pr, pl = wrist(0.006, -0.030, 0.082), wrist(0.012, -0.028, 0.076)
    c.poses([(1.75, {"arm.L": wrist(0.020, -0.024, 0.078), "arm.R": wristR(0.020, -0.024, 0.078), "hand.L": (-20, 30, -90), "hand.R": ME((-20, 30, -90)), "elbow.L": (1, 0.6, -0.6), "elbow.R": (-1, 0.6, -0.6)}, "ease"),
             (1.9, {"arm.L": add(pr, (0.006, 0, 0.004)), "arm.R": MX(pl)}, "ease"), (2.0, {"arm.L": add(pr, (-0.008, 0, -0.002)), "arm.R": MX(pl)}, "hit"),
             (2.15, {"arm.R": MX(add(pr, (0.006, 0, 0.004))), "arm.L": pl}, "ease"), (2.25, {"arm.R": MX(add(pr, (-0.008, 0, -0.002))), "arm.L": pl}, "hit"),
             (2.6, {"arm.L": wrist(0.026, -0.010, 0.072), "arm.R": wristR(0.026, -0.010, 0.072)}, "ease")])
    c.poses([(2.0, {"head": (16, 0, 0)}, "hit"), (2.5, {"chest": (-6, 0, 0), "head": (-6, 0, 0), "hips.loc": (0, 0, CROUCH + 0.001)}, "ease"), (3.0, {"chest": (4, 0, 0), "head": (6, -2, 2), "hips.loc": (0.0015, 0, CROUCH - 0.0015)}, "ease"), (4.0, N, "ease")])
    for s, sg in (("L", 1), ("R", -1)):
        ek = [(0, (6, 0, 0))]
        for i in range(n):
            t = 0.3 + i * 0.125 + 0.06
            a = (1 - i / n)
            ek.append((t, (10 * a, (24 if (i % 2 == 0) == (s == "L") else -12) * sg * a, 0), "fast"))
        ek += [(2.0, (0, 0, 0), "ease"), (4.0, (0, 0, 0))]
        c.key(f"ear_01.{s}", ek)
    c.springs["ears"] = 1.3
    face_base(c, 0.4)
    c.poses([(0.3, {"face.smile": 0.2, "face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.0}), (0.45, {"face.blink_L": 1.0, "face.blink_R": 1.0}, "fast"), (1.6, {"face.blink_L": 1.0, "face.blink_R": 1.0}),
             (1.8, {"face.blink_L": 0.0, "face.blink_R": 0.0}, "ease"), (2.5, {"face.cheek_puff": 0.6, "face.smile": 0.4}), (2.75, {"face.cheek_puff": 0.0, "face.mouth_open": 0.25}, "fast"),
             (3.2, {"face.mouth_open": 0.0, "face.smile": 0.5}), (4.0, {"face.smile": 0.2, "face.brow_up": 0.0, "face.cheek_puff": 0.0, "face.mouth_open": 0.0, "face.blink_L": 0.0, "face.blink_R": 0.0})])
    c.events += [(2.0, "dust", {}), (2.25, "dust", {}), (4.0, "back_to_work", {})]
    c.meta.update(accents=[0, 2, 2.25], downbeat=[0], energy="mid", space=0.06, personality=["polite", "shy", "bold", "wild", "sleepy"])
    return c


# ---------------------------------------------------------------------------------
# whisker_wave (unison): the gesture peaks on beat 2 (index 1): crouch, rise on tiptoe as
# the arms sweep up into jazz hands, whiskers and ears forward, then roll down and pass it
# on with a look to the left. Start each rat 1/2 beat after its right-hand neighbour and
# the line ripples.
# ---------------------------------------------------------------------------------
def clip_whisker_wave():
    c = new("whisker_wave", 8, kind="unison")
    G = groove_down()
    c.poses([(0, G, "ease")])
    pump(c, 8, only=[2, 3, 4, 5, 6, 7])
    low = {"hips.loc": (0, 0.001, DOWN_Z - 0.004), "hips": (16, 0, 0), "chest": (6, 0, 0), "neck": (-2, 0, 0), "head": (16, 0, 0),
           "arm.L": wrist(0.010, -0.030, 0.070), "arm.R": wristR(0.010, -0.030, 0.070), "hand.L": (-20, 30, -100), "hand.R": ME((-20, 30, -100)), "curl.L": CURL_LOOSE, "curl.R": CURL_LOOSE,
           "elbow.L": (1, 0.6, -0.6), "elbow.R": (-1, 0.6, -0.6)}
    peak = {"hips.loc": (0, -0.0008, CROUCH + 0.0040), "hips": (-2, 0, 0), "spine_01": (-4, 0, 0), "chest": (-14, 0, 0), "neck": (-10, 0, 0), "head": (-16, 0, 0),
            "foot.L": add(FOOT_L, (0, 0, 0, 0, 22, 0)), "foot.R": add(FOOT_R, (0, 0, 0, 0, 22, 0)),
            "arm.L": wrist(0.050, -0.010, 0.118), "arm.R": wristR(0.050, -0.010, 0.118), "hand.L": JAZZ_L, "hand.R": ME(JAZZ_L), "curl.L": CURL_OPEN, "curl.R": CURL_OPEN,
            "elbow.L": ELBOW_OUT, "elbow.R": MX(ELBOW_OUT), "tail6": (34, 0, 30, 0, 30, 0),
            "ear_01.L": (-22, -10, 0), "ear_01.R": (-22, 10, 0), "whiskers.L": (-18, 0, 20), "whiskers.R": (-18, 0, -20)}
    roll = {"hips.loc": (0, 0.0006, DOWN_Z - 0.0012), "hips": (12, 0, 4), "spine_01": (6, 0, 0), "chest": (10, 0, 8), "neck": (-4, 0, 8), "head": (10, -6, 26),
            "foot.L": FOOT_L, "foot.R": FOOT_R, "arm.L": wrist(0.048, 0.000, 0.080), "arm.R": wristR(0.048, 0.000, 0.080), "hand.L": (0, 40, 30), "hand.R": ME((0, 40, 30)),
            "curl.L": CURL_LOOSE, "curl.R": CURL_LOOSE, "elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK), "tail6": (-2, 10, 14, 20, 30, 30),
            "ear_01.L": (14, 6, 0), "ear_01.R": (14, -6, 0), "whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0)}
    c.poses([(0, {"foot.L": FOOT_L, "foot.R": FOOT_R, "whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0), "spine_01": (3, 0, 0)}, "ease"),
             (0.45, low, "ease"), (1.0, peak, "hit"), (1.3, {"arm.L": wrist(0.052, -0.008, 0.120), "arm.R": wristR(0.052, -0.008, 0.120), "head": (-18, 0, 4)}, "ease"),
             (2.0, roll, "hit")])
    # back to the plain groove arms afterwards
    arms_pump(c, 8, skip={"L": (0, 1, 2), "R": (0, 1, 2)})
    ears_offbeat(c, 8, 0.9)
    for k_ in ("ear_01.L", "ear_01.R", "ear_02.L", "ear_02.R"):  # the peak pose owns the ears on 0-2
        c._raw[k_] = [k for k in c._raw[k_] if k[0] > 2.4]
    tail_swish(c, 8, amp=1.0, lift=4)
    c._raw["tail6"] = [k for k in c._raw["tail6"] if k[0] > 2.4]
    c.poses([(0.45, {"arm.L": low["arm.L"], "arm.R": low["arm.R"]}, "ease"), (1.0, {"arm.L": peak["arm.L"], "arm.R": peak["arm.R"], "ear_01.L": peak["ear_01.L"], "ear_01.R": peak["ear_01.R"], "tail6": peak["tail6"]}, "hit"),
             (2.0, {"arm.L": roll["arm.L"], "arm.R": roll["arm.R"], "ear_01.L": roll["ear_01.L"], "ear_01.R": roll["ear_01.R"], "tail6": roll["tail6"]}, "hit"),
             (0, {"ear_01.L": (4, 0, 0), "ear_01.R": (4, 0, 0), "ear_02.L": (0, 0, 0), "ear_02.R": (0, 0, 0), "tail6": (-2, 0, 14, 0, 30, 0)})])
    c.lags.update({"arm.L": 0.06, "arm.R": 0.06, "head": 0.08})
    c.springs["whiskers"] = 1.3
    face_base(c, 0.6)
    c.poses([(0.45, {"face.smile": 0.5, "face.brow_up": 0.1}), (1.0, {"face.smile": 1.0, "face.brow_up": 1.0, "face.mouth_open": 0.45}, "hit"), (1.5, {"face.mouth_open": 0.2}), (2.0, {"face.brow_up": 0.3, "face.mouth_open": 0.0, "face.smile": 0.7}, "hit")])
    blink(c, 0.4, 0.15)
    blink(c, 5.5)
    finish_blinks(c)
    c.meta.update(accents=[1, 2], downbeat=[0], energy="mid", space=0.06, personality=["polite", "shy", "bold", "wild", "sleepy"],
                  wave_peak=1.0, ripple_offset=0.5, wave_dir="left")
    return c


# ---------------------------------------------------------------------------------
# solo_spotlight (8 bars, one-shot). Bar 1 swagger: shoulder pops, point at the crowd,
# thumb to the chest. Bar 2 the slide: feet glide left then right on the counter. Bar 3
# the spin: wind-up, a double turn on the ball of the left foot with the right foot tucked
# and the tail wrapped in, land in a lunge. Bar 4 arm waves. Bar 5 tail whips with hip
# pops. Bar 6 knee drops, lower each beat. Bar 7 scissor-kick jump and a shimmy wind-up.
# Bar 8 FREEZE on the downbeat (beat 28): leg out, arms in a V, tail flicked into a curl,
# a wink; held to the end of the bar.
# ---------------------------------------------------------------------------------
def clip_solo_spotlight():
    c = new("solo_spotlight", 32, loop=False, kind="solo")
    G = groove_down()
    c.poses([(0, G, "ease")])
    K = {}

    def k(t, **ch):
        for name, v in ch.items():
            name = name.replace("__", ".")
            mode = "auto"
            if isinstance(v, tuple) and len(v) == 2 and isinstance(v[1], str):
                v, mode = v
            K.setdefault(name, []).append((t, v, mode))

    FL, FR = FOOT_L, FOOT_R
    # ---------------- bar 1 (0-4): swagger
    for b in range(4):
        sd = 1 if b % 2 == 0 else -1
        k(b, hips__loc=((0.004 * sd, 0.0006, DOWN_Z - 0.002), "hit"), hips=((12, -9 * sd, 14 * sd), "hit"), chest=((-6, 10 * sd, -18 * sd), "hit"),
          shoulder__L=((0, -20 if sd > 0 else 6, 0), "hit"), shoulder__R=((0, -6 if sd > 0 else 20, 0), "hit"))
        k(b + 0.5, hips__loc=((0.002 * sd, 0.0002, UP_Z), "ease"), hips=((7, -3 * sd, 5 * sd), "ease"), chest=((-2, 3 * sd, -6 * sd), "ease"),
          shoulder__L=((0, 0, 0), "ease"), shoulder__R=((0, 0, 0), "ease"))
    k(0, foot__L=(FL, "ease"), foot__R=(FR, "ease"), head=((14, 0, 0), "hit"), neck=((-6, 0, 0), "ease"),
      arm__L=(ARM_L_GROOVE, "ease"), arm__R=(MX(ARM_L_GROOVE), "ease"), hand__L=(HAND_L_GROOVE, "ease"), hand__R=(ME(HAND_L_GROOVE), "ease"),
      curl__L=(CURL_LOOSE, "ease"), curl__R=(CURL_LOOSE, "ease"), elbow__L=(ELBOW_BACK, "ease"), elbow__R=(MX(ELBOW_BACK), "ease"))
    k(1.5, arm__R=(wristR(0.026, -0.018, 0.090), "ease"), head=((-4, 0, 0), "ease"))
    k(2, arm__R=(wristR(0.020, -0.040, 0.112), "hit"), hand__R=(ME((-90, -20, -90)), "hit"), curl__R=(POINT, "hit"), head=((-10, 6, -6), "hit"), elbow__R=(MX((0.6, 0.4, -0.8)), "hit"))
    k(2.6, arm__R=(wristR(0.022, -0.038, 0.110), "ease"))
    k(3, arm__R=(MX(ARM_L_GROOVE), "ease"), hand__R=(ME(HAND_L_GROOVE), "ease"), curl__R=(CURL_LOOSE, "ease"), elbow__R=(MX(ELBOW_BACK), "ease"),
      arm__L=(wrist(0.006, -0.026, 0.094), "hit"), hand__L=((0, -40, -100), "hit"), curl__L=((0, 95, 95, 95), "hit"), head=((16, -4, 4), "hit"), elbow__L=((1, 0.4, -0.6), "hit"))
    k(3.6, arm__L=(wrist(0.006, -0.026, 0.094), "ease"))
    # ---------------- bar 2 (4-8): the slide (feet glide; not planted)
    sl = 0.030
    k(4, arm__L=(wrist(0.044, -0.010, 0.090), "ease"), arm__R=(wristR(0.040, -0.004, 0.084), "ease"), hand__L=((-90, -20, 0), "ease"), hand__R=(ME((-90, -20, 0)), "ease"),
      curl__L=(CURL_OPEN, "ease"), curl__R=(CURL_OPEN, "ease"), elbow__L=(ELBOW_OUT, "ease"), elbow__R=(MX(ELBOW_OUT), "ease"),
      hips__loc=((0.0, 0.0006, DOWN_Z - 0.001), "hit"), foot__L=(FL, "hit"), foot__R=(FR, "hit"), hips=((8, 0, 0), "hit"), head=((10, 0, 0), "hit"))
    k(4.25, foot__L=(add(FL, (0.004, 0, 0.002, 0, 10, 0)), "fast"))
    k(5.5, foot__L=(add(FL, (sl, 0, 0, 0, 0, 0)), "ease"), foot__R=(add(FR, (sl * 0.55, 0.004, 0, 0, 22, -10)), "ease"), hips__loc=((sl * 0.95, 0.0006, DOWN_Z + 0.001), "ease"),
      hips=((-4, 14, 8), "ease"), chest=((-10, -16, -6), "ease"), head=((-6, -16, 12), "ease"), arm__L=(wrist(0.048, -0.014, 0.100), "ease"))
    k(6, foot__R=(add(FR, (sl * 0.95, 0, 0, 0, 0, 0)), "hit"), hips__loc=((sl, 0.0006, DOWN_Z - 0.001), "hit"))
    k(6.25, foot__R=(add(FR, (sl - 0.004, 0, 0.002, 0, 10, 0)), "fast"))
    k(7.5, foot__R=(FR, "ease"), foot__L=(add(FL, (sl * 0.45, 0.004, 0, 0, 22, -10)), "ease"), hips__loc=((0.0005, 0.0006, DOWN_Z + 0.001), "ease"),
      hips=((-4, -14, -8), "ease"), chest=((-10, 16, 6), "ease"), head=((-6, 16, -12), "ease"), arm__R=(wristR(0.048, -0.014, 0.100), "ease"), arm__L=(wrist(0.040, -0.004, 0.084), "ease"))
    k(8, foot__L=(FL, "hit"), foot__R=(FR, "hit"), hips__loc=((0, 0.0008, DOWN_Z - 0.003), "hit"))
    # ---------------- bar 3 (8-12): wind-up, double turn, lunge
    k(8, hips=((14, 0, 26), "hit"), chest=((6, 0, 20), "hit"), head=((14, 0, 10), "hit"), arm__L=(wrist(0.040, 0.012, 0.070), "hit"), arm__R=(wristR(0.010, -0.030, 0.088), "hit"),
      hand__L=((0, 60, 40), "hit"), hand__R=(ME((-20, 30, -100)), "hit"), curl__L=(CURL_LOOSE, "hit"), curl__R=(CURL_FIST, "hit"), elbow__L=(ELBOW_BACK, "hit"), elbow__R=((-1, 0.6, -0.6), "hit"))
    k(8.75, hips__loc=((0, 0.0008, DOWN_Z - 0.004), "ease"), hips=((16, 0, 32), "ease"), chest=((8, 0, 24), "ease"))
    k(9, hips__loc=((0, 0.0, UP_Z + 0.002), "fast"), foot__L=(add(FL, (0, 0, 0, 0, 22, 0)), "fast"), foot__R=(add(FR, (0.004, 0.002, 0.016, 0, 30, 0)), "fast"),
      hips=((2, 0, 0), "fast"), chest=((-4, 0, 0), "fast"), arm__L=(wrist(0.016, -0.026, 0.096), "fast"), arm__R=(wristR(0.016, -0.026, 0.096), "fast"),
      hand__L=((-20, 30, -100), "fast"), curl__L=(CURL_FIST, "fast"), elbow__L=((1, 0.6, -0.6), "fast"), knee__R=((-1, -0.6, 0.2), "fast"))
    k(10.4, hips__loc=((0, 0.0, UP_Z + 0.002), "ease"), foot__L=(add(FL, (0, 0, 0, 0, 22, 0)), "ease"), foot__R=(add(FR, (0.004, 0.002, 0.016, 0, 30, 0)), "ease"))
    lunge_R = add(FR, (-0.014, -0.004, 0, -20, 0, 0))
    k(11, hips__loc=((-0.006, 0.0008, DOWN_Z - 0.0035), "hit"), foot__L=(FL, "hit"), foot__R=(lunge_R, "hit"), hips=((10, 10, -8), "hit"), chest=((-6, -10, 6), "hit"),
      head=((6, -10, -14), "hit"), arm__L=(wrist(0.048, -0.012, 0.112), "hit"), arm__R=(wristR(0.050, -0.014, 0.090), "hit"), hand__L=(JAZZ_L, "hit"), hand__R=(ME((-90, -10, 0)), "hit"),
      curl__L=(CURL_OPEN, "hit"), curl__R=(CURL_OPEN, "hit"), elbow__L=(ELBOW_OUT, "hit"), elbow__R=(MX(ELBOW_OUT), "hit"), knee__R=((-0.6, -1, 0.1), "hit"))
    for t in (11.25, 11.5, 11.75):
        sd = 1 if t in (11.25, 11.75) else -1
        k(t, chest=((-6, -10 + 4 * sd, 6 + 10 * sd), "fast"))
    k(12, hips__loc=((0.0, 0.0006, DOWN_Z), "hit"), foot__R=(FR, "hit"), hips=((9, 0, 0), "hit"), chest=((-2, 0, 0), "hit"), head=((12, 0, 0), "hit"))
    # ---------------- bar 4 (12-16): arm waves L->R then R->L, body ripples with them
    for o, d in ((12, 1), (14, -1)):
        k(o, arm__L=(wrist(0.050, -0.008, 0.100 + 0.008 * d), "ease"), arm__R=(wristR(0.050, -0.008, 0.100 - 0.008 * d), "ease"),
          hand__L=((-90, -30 * d, 0), "ease"), hand__R=(ME((-90, 30 * d, 0)), "ease"), curl__L=(CURL_OPEN, "ease"), curl__R=(CURL_OPEN, "ease"),
          elbow__L=((1, 0, -0.2), "ease"), elbow__R=((-1, 0, -0.2), "ease"))
        k(o + 0.5, arm__L=(wrist(0.046, -0.010, 0.100 - 0.004 * d), "auto"), arm__R=(wristR(0.046, -0.010, 0.100 + 0.004 * d), "auto"), chest=((-4, 10 * d, 0), "auto"), head=((4, 10 * d, 0), "auto"))
        k(o + 1, arm__L=(wrist(0.050, -0.008, 0.100 - 0.008 * d), "hit"), arm__R=(wristR(0.050, -0.008, 0.100 + 0.008 * d), "hit"), chest=((-4, -10 * d, 0), "hit"), head=((10, -12 * d, 0), "hit"),
          hips__loc=((-0.002 * d, 0.0006, DOWN_Z), "hit"))
        k(o + 1.5, hips__loc=((0, 0.0003, UP_Z), "ease"), chest=((-2, 0, 0), "ease"), head=((4, 0, 0), "ease"))
        k(o + 2, hips__loc=((0.002 * d, 0.0006, DOWN_Z - 0.001), "hit"), head=((12, 0, 0), "hit"))
    # ---------------- bar 5 (16-20): hands on hips, tail whips with hip pops
    k(16, arm__L=(HIP_L, "hit"), arm__R=(MX(HIP_L), "hit"), hand__L=(HIP_HAND, "hit"), hand__R=(ME(HIP_HAND), "hit"), curl__L=((30, 35, 40, 45), "hit"), curl__R=((30, 35, 40, 45), "hit"),
      elbow__L=(ELBOW_OUT, "hit"), elbow__R=(MX(ELBOW_OUT), "hit"), chest=((-4, 0, 0), "hit"))
    for b in range(16, 20):
        sd = 1 if b % 2 == 0 else -1
        k(b, hips__loc=((0.004 * sd, 0.0006, DOWN_Z - 0.0005), "hit"), hips=((8, -12 * sd, 10 * sd), "hit"), head=((10, 8 * sd, -8 * sd), "hit"))
        k(b + 0.5, hips__loc=((0.001 * sd, 0.0003, UP_Z), "ease"), hips=((6, -4 * sd, 4 * sd), "ease"), head=((2, 2 * sd, 0), "ease"))
    # ---------------- bar 6 (20-24): knee drops, lower every beat, pop up on 23.5
    for i, b in enumerate(range(20, 23)):
        k(b, hips__loc=((0, 0.001, DOWN_Z - 0.004 - 0.005 * i), "hit"), hips=((14 + 5 * i, 0, 0), "hit"), head=((24, 0, 0), "hit"),
          arm__L=(wrist(0.036 + 0.004 * i, -0.010, 0.072 - 0.004 * i), "hit"), arm__R=(wristR(0.036 + 0.004 * i, -0.010, 0.072 - 0.004 * i), "hit"),
          hand__L=((0, 60, -10), "hit"), hand__R=(ME((0, 60, -10)), "hit"), curl__L=(CURL_LOOSE, "hit"), curl__R=(CURL_LOOSE, "hit"), elbow__L=(ELBOW_BACK, "hit"), elbow__R=(MX(ELBOW_BACK), "hit"))
        k(b + 0.5, hips__loc=((0, 0.001, DOWN_Z - 0.0015 - 0.003 * i), "ease"), head=((-4, 0, 0), "ease"))
    k(23, hips__loc=((0, 0.0012, DOWN_Z - 0.016), "hit"), hips=((26, 0, 0), "hit"), head=((28, 0, 0), "hit"))
    k(23.5, hips__loc=((0, 0.0, UP_Z + 0.001), "fast"), hips=((2, 0, 0), "fast"), head=((-14, 0, 0), "fast"),
      arm__L=(wrist(*OVERHEAD), "fast"), arm__R=(wristR(*OVERHEAD), "fast"), hand__L=(JAZZ_L, "fast"), hand__R=(ME(JAZZ_L), "fast"), curl__L=(CURL_OPEN, "fast"), curl__R=(CURL_OPEN, "fast"),
      elbow__L=(ELBOW_OUT, "fast"), elbow__R=(MX(ELBOW_OUT), "fast"))
    # ---------------- bar 7 (24-28): scissor-kick jump, shimmy wind-up
    k(24, hips__loc=((0, 0.001, DOWN_Z - 0.004), "hit"), hips=((18, 0, 0), "hit"), head=((20, 0, 0), "hit"), foot__L=(FL, "hit"), foot__R=(FR, "hit"),
      arm__L=(wrist(0.030, 0.018, 0.066), "hit"), arm__R=(wristR(0.030, 0.018, 0.066), "hit"), hand__L=((0, 60, 40), "hit"), hand__R=(ME((0, 60, 40)), "hit"))
    k(24.4, hips__loc=((0, 0.001, DOWN_Z - 0.0045), "ease"), foot__L=(FL, "ease"), foot__R=(FR, "ease"))
    k(24.5, hips__loc=((0, 0.0, -0.006), "fast"), hips=((-6, 0, 0), "fast"), foot__L=(add(FL, (0, 0, 0, 0, 28, 0)), "fast"), foot__R=(add(FR, (0, 0, 0, 0, 28, 0)), "fast"))
    k(24.75, hips__loc=((0, 0.0, 0.030), "ease"), foot__L=(add(FL, (0, -0.020, 0.026, 0, 30, -20)), "ease"), foot__R=(add(FR, (0, 0.016, 0.016, 0, -10, -20)), "ease"),
      hips=((-10, 0, 0), "ease"), chest=((-16, 0, 0), "ease"), head=((-24, 0, 0), "ease"), arm__L=(wrist(0.044, -0.010, 0.122), "ease"), arm__R=(wristR(0.044, -0.010, 0.122), "ease"),
      hand__L=(JAZZ_L, "ease"), hand__R=(ME(JAZZ_L), "ease"), knee__L=((0.3, -1, 0.5), "ease"), knee__R=((-0.3, -1, -0.2), "ease"))
    k(24.96, hips__loc=((0, 0.0, -0.008), "fast"), foot__L=(add(FL, (0, 0, 0.0012, 0, -6, 0)), "fast"), foot__R=(add(FR, (0, 0, 0.0012, 0, -6, 0)), "fast"))
    k(25, hips__loc=((0, 0.001, DOWN_Z - 0.004), "hit"), foot__L=(FL, "hit"), foot__R=(FR, "hit"), hips=((16, 0, 0), "hit"), chest=((8, 0, 0), "hit"), head=((22, 0, 0), "hit"),
      arm__L=(wrist(0.044, -0.004, 0.070), "hit"), arm__R=(wristR(0.044, -0.004, 0.070), "hit"), hand__L=((0, 70, -10), "hit"), hand__R=(ME((0, 70, -10)), "hit"),
      knee__L=((0.35, -1, 0.1), "hit"), knee__R=((-0.35, -1, 0.1), "hit"))
    for i in range(8):
        t = 25.5 + i * 0.25
        sd = 1 if i % 2 == 0 else -1
        k(t, chest=((-2, 4 * sd, 16 * sd), "fast"), shoulder__L=((0, -12 if sd > 0 else 6, 8 * sd), "fast"), shoulder__R=((0, -6 if sd > 0 else 12, 8 * sd), "fast"),
          hips__loc=((0, 0.0008, DOWN_Z - 0.001 - 0.0004 * i), "auto"))
    k(27.5, hips__loc=((0, 0.001, DOWN_Z - 0.005), "ease"), hips=((18, 0, -20), "ease"), chest=((10, 0, -16), "ease"), head=((22, 0, -10), "ease"),
      shoulder__L=((0, 0, 0), "ease"), shoulder__R=((0, 0, 0), "ease"),
      arm__L=(wrist(0.012, -0.028, 0.084), "ease"), arm__R=(wristR(0.040, 0.012, 0.066), "ease"), hand__L=((-20, 30, -100), "ease"), curl__L=(CURL_FIST, "ease"))
    # ---------------- bar 8 (28-32): FREEZE
    freeze = dict(hips__loc=((0.005, 0.0006, DOWN_Z - 0.002), "hit"), hips=((6, 10, 12), "hit"), spine_01=((-2, 4, 2), "hit"), chest=((-10, 8, 10), "hit"),
                  neck=((-6, 6, 4), "hit"), head=((-6, 14, 16), "hit"), foot__L=(add(FL, (0.003, 0, 0, 6, 0, 0)), "hit"), foot__R=(add(FR, (-0.020, -0.004, 0, -30, -26, -10)), "hit"),
                  knee__L=((0.7, -1, 0.1), "hit"), knee__R=((-1, -0.3, 0.3), "hit"),
                  arm__L=(wrist(0.044, -0.012, 0.124), "hit"), arm__R=(wristR(0.050, -0.010, 0.074), "hit"), hand__L=(JAZZ_L, "hit"), hand__R=(ME((-90, 40, 0)), "hit"),
                  curl__L=(CURL_OPEN, "hit"), curl__R=(CURL_OPEN, "hit"), elbow__L=(ELBOW_OUT, "hit"), elbow__R=(MX(ELBOW_OUT), "hit"))
    k(28, **freeze)
    k(28.15, chest=((-12, 9, 11), "ease"), arm__L=(wrist(0.045, -0.012, 0.126), "ease"), hips__loc=((0.005, 0.0006, DOWN_Z - 0.0024), "ease"))
    k(29.5, chest=((-10, 8, 10), "ease"), hips__loc=((0.005, 0.0006, DOWN_Z - 0.0018), "ease"))
    k(31, chest=((-11, 8, 10), "ease"), hips__loc=((0.005, 0.0006, DOWN_Z - 0.0021), "ease"))
    k(32, **{n: (v[0], "ease") for n, v in freeze.items()})
    for name, keys in K.items():
        c.poses([(t, {name: (v, m)}) for t, v, m in keys])
    c.lags.update({"chest": 0.04, "head": 0.07, "arm.L": 0.04, "arm.R": 0.05})
    # tail: tucked in for the spin, whips on bar 5, curl flick on the freeze
    T = [(0, (-2, 0, 14, 0, 30, 0), "ease")]
    for b in range(4):
        sd = 1 if b % 2 == 0 else -1
        T.append((b, (-2, -10 * sd, 14, -20 * sd, 30, -30 * sd), "auto"))
    T += [(4, (0, 0, 14, 0, 30, 0)), (5.5, (4, -30, 18, -40, 30, -40), "ease"), (7.5, (4, 30, 18, 40, 30, 40), "ease"), (8.75, (10, 40, 10, 80, 20, 100), "ease"),
          (9.2, (20, 60, 30, 140, 30, 160), "fast"), (10.4, (20, 60, 30, 140, 30, 160), "ease"), (11, (14, 30, 20, 40, 30, 50), "hit"), (12, (-2, 0, 14, 0, 30, 0), "ease")]
    for b in range(16, 20):
        sd = 1 if b % 2 == 0 else -1
        T += [(b, (16, 50 * sd, 20, 60 * sd, 40, 70 * sd), "hit"), (b + 0.5, (10, 10 * sd, 16, 10 * sd, 30, 0), "ease")]
    T += [(20, (-6, 0, 10, 0, 20, 0), "ease"), (23.5, (30, 0, 20, 0, 40, 0), "fast"), (24, (-6, 0, 10, 0, 20, 0), "hit"), (24.75, (40, 0, 30, 0, 60, 0), "ease"), (25, (0, 0, 14, 0, 30, 0), "hit"),
          (27.5, (-10, -20, 10, -30, 20, -40), "ease"), (28, (46, 30, 20, 50, 140, 80), "hit"), (28.2, (50, 30, 24, 50, 150, 80), "ease"), (32, (46, 30, 20, 50, 140, 80), "ease")]
    c.key("tail6", T)
    c.tail_seg_lag = 0.04
    apply_spin(c, [(0, 0), (9.0, 0, "ease"), (10.4, -720, "ease"), (32, -720)])
    for s, sg in (("L", 1), ("R", -1)):
        c.key(f"ear_01.{s}", [(0, (6, 0, 0)), (2, (-12, -6 * sg, 0), "hit"), (3, (10, 6 * sg, 0), "hit"), (9.2, (-26, -14 * sg, 0), "fast"), (10.4, (-26, -14 * sg, 0)), (11, (24, 14 * sg, 0), "hit"),
                              (16, (10, 8 * sg, 0), "hit"), (20, (16, 10 * sg, 0), "hit"), (23.5, (-20, -10 * sg, 0), "fast"), (25, (26, 14 * sg, 0), "hit"), (28, (-18, -12 * sg, 0), "hit"), (28.6, (-12, -8 * sg, 0), "ease"), (32, (-12, -8 * sg, 0))])
    c.springs["ears"] = 1.2
    face_base(c, 0.75, 0.3)
    c.poses([(2, {"face.brow_up": 0.8, "face.smile": 0.9}, "hit"), (3, {"face.brow_up": 0.3}), (9, {"face.brow_up": 0.9, "face.mouth_open": 0.2}), (11, {"face.mouth_open": 0.5, "face.brow_up": 0.6, "face.smile": 1.0}, "hit"),
             (12, {"face.mouth_open": 0.0, "face.brow_up": 0.3}), (24.75, {"face.mouth_open": 0.8, "face.brow_up": 1.0}), (25, {"face.mouth_open": 0.2, "face.brow_up": 0.5}, "hit"),
             (27.5, {"face.smile": 0.5, "face.mouth_open": 0.0, "face.brow_up": 0.2}), (28, {"face.smile": 1.0, "face.brow_up": 0.7, "face.mouth_open": 0.15}, "hit"), (32, {"face.smile": 1.0, "face.brow_up": 0.7, "face.mouth_open": 0.15})])
    blink(c, 6.6)
    blink(c, 13.5)
    blink(c, 19.6)
    c._blinks.setdefault("face.blink_L", []).extend([(27.8, 0.0), (28.0, 1.0), (32, 1.0)])  # wink, held
    blink(c, 22.4)
    finish_blinks(c)
    c.events += [(2, "point_crowd", {}), (11, "lunge", {}), (28, "freeze", {})]
    c.meta.update(accents=[0, 2, 3, 4, 6, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23.5, 24, 25, 28], downbeat=[0, 4, 8, 12, 16, 20, 24, 28],
                  energy="high", space=0.10, personality=["bold", "wild"], freeze_at=28.0, turn=0.0)
    return c


CLIPS = [clip_tail_twirl, clip_wild_herb, clip_wake_up_join, clip_shake_off, clip_whisker_wave, clip_solo_spotlight]
