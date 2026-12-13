"""Groove loops and transitions: ear_bop, paw_roll, shimmy_sniff, belly_bounce, polite_bop,
drop_to_groove, groove_to_idle. Keys are in beats (123 BPM). Beat 0 of every groove loop
is (close to) the shared GROOVE_DOWN pose so transitions and crossfades line up.

Axis reminder (Blender armature space, the rat faces -Y, its left is +X, up is +Z):
euler (x, y, z) degrees: +x bows forward, +y side-bends to the rat's left, +z turns left.
"""

import math
from dance_moves_lib import (DanceClip, MX, ME, MF, add, lerp, scl, wrist, wristR, CROUCH,
                             neutral, ELBOW_BACK)

# ---------------------------------------------------------------------------------
# shared groove poses
# ---------------------------------------------------------------------------------
FOOT_L = (0.003, -0.001, 0, 13, 0, 0)
FOOT_R = MF(FOOT_L)
DOWN_Z = CROUCH - 0.0105
UP_Z = CROUCH + 0.0006
ARM_L_GROOVE = wrist(0.036, -0.010, 0.074)
HAND_L_GROOVE = (0, 60, -20)
CURL_LOOSE = (25, 35, 45, 55)
CURL_FIST = (85, 90, 95, 95)
CURL_OPEN = (5, 5, 8, 10)
JAZZ_L = (-90, -90, 0)  # hand up, palm forward (left; mirror with ME)


def groove_down():
    return {
        "hips.loc": (0.0, 0.0006, DOWN_Z), "hips": (9, 0, 0), "spine_01": (3, 0, 0), "spine_02": (1, 0, 0),
        "chest": (-1, 0, 0), "neck": (-6, 0, 0), "head": (12, 0, 0),
        "foot.L": FOOT_L, "foot.R": FOOT_R, "knee.L": (0.35, -1, 0.1), "knee.R": (-0.35, -1, 0.1),
        "arm.L": ARM_L_GROOVE, "arm.R": MX(ARM_L_GROOVE), "hand.L": HAND_L_GROOVE, "hand.R": ME(HAND_L_GROOVE),
        "curl.L": CURL_LOOSE, "curl.R": CURL_LOOSE, "elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK),
        "tail6": (-2, 0, 14, 0, 30, 0),
        "ear_01.L": (6, 0, 0), "ear_01.R": (6, 0, 0), "ear_02.L": (4, 0, 0), "ear_02.R": (4, 0, 0),
    }


def new(name, beats, loop=True, kind="groove"):
    c = DanceClip(name, beats, loop, kind)
    c._blinks = {}
    return c


def face_base(c, smile=0.55, brow=0.15):
    c.poses([(0, {"face.smile": smile, "face.mouth_open": 0.0, "face.brow_up": brow})])


def blink(c, b, dur=0.22, sides=("L", "R")):
    keys = [(b - dur, 0.0), (b - dur * 0.25, 1.0), (b + dur * 0.15, 1.0), (b + dur, 0.0)]
    for s in sides:
        c._blinks.setdefault(f"face.blink_{s}", []).extend(keys)


def finish_blinks(c):
    for s in ("L", "R"):
        ch = f"face.blink_{s}"
        keys = sorted(c._blinks.get(ch, []))
        ks = [(0, 0.0)] if not keys or keys[0][0] > 0.05 else []
        ks += keys
        if not c.loop:
            ks.append((c.beats, 0.0))
        c.poses([(f, {ch: (v, "ease")}) for f, v in ks])


def pump(c, beats, deep=lambda b: b % 2 == 0, sway_period=2, sway=0.0042, down=DOWN_Z, up=UP_Z, deep_extra=0.0030,
         tilt=(17, 11), side=9, twist=14, nod=(34, 14), nod_up=-18, chest_counter=True, only=None):
    """Weighted knee pump: the body drops *onto* every beat (arrives fast, broken tangent) and
    floats up lazily on the off-beat; half-time accents (deep) drop further and nod harder.
    Hips sway over `sway_period` beats; chest counter-twists, neck and head trail."""
    hz, hk, sk, ck, nk, dk = [], [], [], [], [], []
    for b in range(beats):
        if only and b not in only:
            continue
        dp = deep(b)
        sd = 1 if (b // sway_period) % 2 == 0 else -1
        hz += [(b, (sway * sd, 0.0006, down - (deep_extra if dp else -0.0010)), "hit"), (b + 0.55, (sway * 1.2 * sd, 0.0002, up), "ease")]
        hk += [(b, (tilt[0] if dp else tilt[1], -side * sd, twist * sd), "hit"), (b + 0.55, (tilt[1] * 0.6, -side * 0.6 * sd, twist * 0.8 * sd), "ease")]
        sk += [(b, (4, 2 * sd, -3 * sd), "auto"), (b + 0.55, (2, 1 * sd, -2 * sd), "ease")]
        if chest_counter:
            ck += [(b, (-3, side * 0.6 * sd, -twist * 0.7 * sd), "auto"), (b + 0.6, (-1, side * 0.4 * sd, -twist * 0.5 * sd), "ease")]
        if dp:
            dk += [(b, (nod[0], side * 1.1 * sd, 5 * sd), "hit"), (b + 0.65, (nod_up, side * 0.6 * sd, 3 * sd), "ease")]
            nk += [(b, (-2, 0, 0), "hit"), (b + 0.65, (-10, 0, 0), "ease")]
        else:
            dk += [(b, (nod[1], side * 0.9 * sd, 4 * sd), "hit"), (b + 0.6, (nod_up * 0.7, side * 0.7 * sd, 4 * sd), "ease")]
            nk += [(b, (-6, 0, 0), "hit"), (b + 0.6, (-9, 0, 0), "ease")]
    c.key("hips.loc", hz)
    c.key("hips", hk)
    c.key("spine_01", sk)
    if ck:
        c.key("chest", ck)
    c.key("neck", nk)
    c.key("head", dk)
    c.lags.update({"chest": 0.06, "neck": 0.1, "head": 0.14})


def arms_pump(c, beats, sides=("L", "R"), amp=1.0, skip=None):
    """Loose arm swing that rides the knee pump: wrists drop back on the beat, swing
    forward and up on the rebound; left and right alternate in depth."""
    skip = skip or {}
    for s in sides:
        keys = []
        for b in range(beats):
            if b in skip.get(s, ()):
                continue
            lead = (b % 2 == 0) == (s == "L")
            dn = (0.040, 0.006 if lead else 0.0, 0.064)
            up = (0.031, -0.026 if lead else -0.018, 0.088 if lead else 0.082)
            dn = lerp((0.036, -0.010, 0.074), dn, amp)
            up = lerp((0.036, -0.010, 0.074), up, amp)
            f = wrist if s == "L" else wristR
            keys += [(b, f(*dn), "hit"), (b + 0.55, f(*up), "ease")]
        c.key(f"arm.{s}", keys)
        c.key(f"hand.{s}", [(0, HAND_L_GROOVE if s == "L" else ME(HAND_L_GROOVE))])
    c.lags.update({"arm.L": 0.1, "arm.R": 0.13})


def ears_offbeat(c, beats, amt=1.0, every=1.0):
    for s, sg in (("L", 1), ("R", -1)):
        ek, ek2 = [], []
        b = 0.0
        while b < beats - 1e-6:
            ek += [(b, (-12 * amt, -8 * sg * amt, 0), "ease"), (b + every / 2, (34 * amt, 24 * sg * amt, 0), "hit")]
            ek2 += [(b, (-6 * amt, 0, 0), "ease"), (b + every / 2, (30 * amt, 12 * sg * amt, 0), "hit")]
            b += every
        c.key(f"ear_01.{s}", ek)
        c.key(f"ear_02.{s}", ek2)
    c.lags.update({"ear_01.L": 0.05, "ear_01.R": 0.1, "ear_02.L": 0.12, "ear_02.R": 0.18})


def tail_swish(c, beats, period=2, amp=1.0, lift=0.0):
    tk = []
    b = 0
    while b < beats:
        sd = 1 if (b // period) % 2 == 0 else -1
        tk += [(b, (-4 + lift, -12 * sd * amp, 16, -26 * sd * amp, 40, -34 * sd * amp), "auto"),
               (b + period / 2, (2 + lift, -4 * sd * amp, 20, -10 * sd * amp, 50, -8 * sd * amp), "auto")]
        b += period
    c.key("tail6", tk)


# ---------------------------------------------------------------------------------
# ear_bop: half-time head nod (big on 1 and 3), knees pump every beat, hips sway over two
# beats, ears flop on the off-beats; finger snap on the backbeat (beats 2 and 6).
# ---------------------------------------------------------------------------------
def clip_ear_bop():
    c = new("ear_bop", 8)
    c.poses([(0, groove_down(), "ease")])
    pump(c, 8)
    ears_offbeat(c, 8, 1.15)
    arms_pump(c, 8, skip={"R": (1, 2, 5, 6)})
    ar = list(c._raw["arm.R"])
    hr, cr = [(0, ME(HAND_L_GROOVE))], [(0, CURL_LOOSE)]
    for b in (2, 6):  # snap: paw up beside the shoulder, wrist cocked, thumb-finger flick
        ar += [(b - 1, wristR(0.040, 0.004, 0.066), "hit"), (b - 0.45, wristR(0.034, -0.020, 0.096), "ease"), (b, wristR(0.034, -0.024, 0.106), "hit"),
               (b + 0.14, wristR(0.034, -0.024, 0.105), "ease"), (b + 0.7, wristR(0.032, -0.018, 0.084), "ease")]
        hr += [(b - 0.45, ME((-30, 0, -60)), "ease"), (b, ME((-60, -40, -80)), "hit"), (b + 0.14, ME((-60, -40, -80))), (b + 0.8, ME(HAND_L_GROOVE), "ease")]
        cr += [(b - 0.12, (75, 95, 95, 95), "ease"), (b, (0, 95, 95, 95), "hit"), (b + 0.5, CURL_LOOSE, "ease")]
    c.key("arm.R", ar)
    c.key("hand.R", hr)
    c.key("curl.R", cr)
    c.poses([(2, {"head": (40, 14, 10)}, "hit"), (6, {"head": (40, -14, -10)}, "hit")])
    tail_swish(c, 8)
    face_base(c, 0.6)
    c.poses([(2, {"face.brow_up": 0.15}), (2.08, {"face.brow_up": 0.6}, "hit"), (3, {"face.brow_up": 0.15}, "ease"),
             (6, {"face.brow_up": 0.15}), (6.08, {"face.brow_up": 0.6}, "hit"), (7, {"face.brow_up": 0.15}, "ease")])
    blink(c, 3.6)
    blink(c, 7.3)
    finish_blinks(c)
    c.meta.update(accents=[0, 2, 4, 6], downbeat=[0, 4], energy="low", space=0.05, personality=["polite", "shy", "bold", "sleepy"])
    return c


# ---------------------------------------------------------------------------------
# paw_roll: paws roll over each other in front of the belly (one turn per beat, speeding
# into the beat), hips sway; bar 2 the roll travels up to the left, then the right.
# ---------------------------------------------------------------------------------
def clip_paw_roll():
    c = new("paw_roll", 8)
    c.poses([(0, groove_down(), "ease")])
    pump(c, 8, tilt=(10, 7), side=8, twist=12, nod=(16, 6), sway=0.003)
    ears_offbeat(c, 8, 0.8)
    # centre of the roll (chest space, left-style x = 0 is the midline)
    centres = [(0, (0.0, -0.030, 0.078)), (4, (0.0, -0.030, 0.078)), (5, (0.016, -0.026, 0.102)),
               (6, (-0.016, -0.026, 0.102)), (7, (0.0, -0.030, 0.086))]
    cc = [(b, v, "auto") for b, v in centres]
    from anim_lib import Curve
    centre = Curve(cc, 8)
    R = 0.0125

    def ph(t):  # roll phase: accelerates into each beat (the paws "land" the roll on the beat)
        return t + 0.09 * math.sin(2 * math.pi * t)

    def roll(t, offset, side):
        cx, cy, cz = centre(t)
        a = 2 * math.pi * (ph(t) + offset)
        # rolling toward the body on top, away at the bottom (forward roll)
        y = cy - R * 0.9 * math.cos(a)
        z = cz + R * math.sin(a)
        x = cx + side * 0.012
        return (x, y, z)

    c.fn("arm.L", lambda t: wrist(*roll(t, 0.0, 1)))
    c.fn("arm.R", lambda t: (lambda p: (p[0] - (-0.0545), p[1] - 0.002, p[2] - 0.095))(roll(t, 0.5, -1)))
    hl = (-20, 30, -95)  # hands point across the belly, palms in
    c.poses([(0, {"hand.L": hl, "hand.R": ME(hl), "curl.L": (55, 60, 65, 70), "curl.R": (55, 60, 65, 70),
                  "elbow.L": (1, 0.6, -0.6), "elbow.R": (-1, 0.6, -0.6)}),
             (5, {"hand.L": (-10, 10, -95), "hand.R": ME((-30, 40, -95))}),
             (6, {"hand.L": (-30, 40, -95), "hand.R": ME((-10, 10, -95))}),
             (7, {"hand.L": hl, "hand.R": ME(hl)})])
    # bar 2: the body follows the roll up to each side
    c.poses([(4.5, {"spine_02": (0, 4, 6)}), (5, {"spine_02": (-2, 8, 10)}, "hit"), (6, {"spine_02": (-2, -8, -10)}, "hit"), (7, {"spine_02": (1, 0, 0)}), (0, {"spine_02": (1, 0, 0)})])
    tail_swish(c, 8, period=2, amp=1.2, lift=4)
    face_base(c, 0.7)
    c.poses([(5, {"face.mouth_open": 0.0}), (5.1, {"face.mouth_open": 0.3}, "hit"), (6, {"face.mouth_open": 0.1}), (6.1, {"face.mouth_open": 0.3}, "hit"), (7, {"face.mouth_open": 0.0})])
    blink(c, 1.5)
    blink(c, 7.5)
    finish_blinks(c)
    c.meta.update(accents=[0, 1, 2, 3, 4, 5, 6, 7], downbeat=[0, 4], energy="low", space=0.05, personality=["shy", "polite", "sleepy"])
    return c


# ---------------------------------------------------------------------------------
# shimmy_sniff: shoulder shimmy (8ths) sinking lower and lower, a tucked anticipation on
# the "and" of 4, then a nose-up sniff HIT on the downbeat of bar 2 (up on the balls of
# the feet, whiskers forward, ears back), two curious sniffs, and back into the groove.
# ---------------------------------------------------------------------------------
def clip_shimmy_sniff():
    c = new("shimmy_sniff", 8)
    G = groove_down()
    c.poses([(0, G, "ease")])
    # body height: sink through the shimmy, tuck, spring up on 4, float, settle
    hz = [(0, (0, 0.0006, DOWN_Z), "hit"), (1, (0, 0.0006, DOWN_Z - 0.0012), "auto"), (2, (0, 0.0008, DOWN_Z - 0.0024), "auto"),
          (3, (0, 0.001, DOWN_Z - 0.0034), "auto"), (3.55, (0, 0.0016, DOWN_Z - 0.0050), "ease"),
          (4, (0, -0.001, CROUCH + 0.0040), "hit"), (4.6, (0, -0.0008, CROUCH + 0.0036), "ease"), (5.5, (0.001, -0.0004, CROUCH + 0.0022), "ease"),
          (6, (0, 0.0006, DOWN_Z + 0.0006), "hit"), (6.5, (0, 0.0003, UP_Z), "ease"), (7, (0, 0.0006, DOWN_Z - 0.001), "hit"), (7.5, (0, 0.0003, UP_Z), "ease")]
    c.key("hips.loc", hz)
    # shimmy: chest twists and shoulders alternate on every 8th; amplitude grows as we sink
    chk, shL, shR = [], [], []
    for i in range(8):
        t = i * 0.5
        sd = 1 if i % 2 == 0 else -1
        a = 0.7 + 0.1 * i
        chk.append((t, (-2, 5 * sd * a, 24 * sd * a), "fast"))
        shL.append((t, (0, -18 * a if sd > 0 else 8, 18 * sd * a), "fast"))
        shR.append((t, (0, (-8 if sd > 0 else 18 * a), 18 * sd * a), "fast"))
    chk += [(3.55, (8, 0, 0), "ease"), (4, (-22, 0, 0), "hit"), (4.6, (-20, 2, 4), "ease"), (5.0, (-16, 2, 14), "auto"), (5.5, (-16, -2, -14), "auto"), (6, (-3, 0, 0), "hit"), (7, (-2, 0, 0), "auto")]
    shL += [(3.55, (0, -4, 0), "ease"), (4, (0, -16, 0), "hit"), (6, (0, 0, 0), "ease")]
    shR += [(3.55, (0, 4, 0), "ease"), (4, (0, 16, 0), "hit"), (6, (0, 0, 0), "ease")]
    c.key("chest", chk)
    c.key("shoulder.L", shL)
    c.key("shoulder.R", shR)
    c.key("hips", [(0, (10, 0, 0), "hit"), (3.55, (16, 0, 0), "ease"), (4, (-4, 0, 0), "hit"), (5.5, (-2, 0, 0), "ease"), (6, (11, 0, 0), "hit"), (7, (12, 0, 4), "hit"), (7.5, (8, 0, 0), "ease")])
    c.key("spine_01", [(0, (4, 0, 0), "auto"), (3.55, (8, 0, 0), "ease"), (4, (-8, 0, 0), "hit"), (5.5, (-6, 0, 0), "ease"), (6, (4, 0, 0), "auto")])
    # head: low and bopping during the shimmy, tucked, then NOSE UP on 4, two side sniffs
    c.key("neck", [(0, (-4, 0, 0)), (3.55, (6, 0, 0), "ease"), (4, (-22, 0, 0), "hit"), (5, (-14, 0, 10), "auto"), (5.5, (-14, 0, -10), "auto"), (6, (-6, 0, 0), "hit")])
    hd = [(t, (14 if i % 2 == 0 else 8, 0, 0), "hit" if i % 2 == 0 else "ease") for i, t in enumerate([0, 0.5, 1, 1.5, 2, 2.5, 3])]
    hd += [(3.55, (30, 0, 0), "ease"), (4, (-44, 0, 0), "hit"), (4.12, (-40, 0, 0), "ease"), (4.5, (-34, 4, 6), "hit"), (5, (-24, 6, 24), "hit"), (5.5, (-24, -6, -24), "hit"), (6, (14, 0, 0), "hit"), (6.6, (-6, 0, 0), "ease"), (7, (16, 3, 3), "hit"), (7.6, (-8, 0, 0), "ease")]
    c.key("head", hd)
    c.lags.update({"neck": 0.06, "head": 0.08, "chest": 0.03})
    # feet: planted; up on the balls of the feet for the sniff
    up = 18
    c.key("foot.L", [(0, FOOT_L, "ease"), (3.6, FOOT_L, "ease"), (4, add(FOOT_L, (0, 0, 0, 0, up, 0)), "hit"), (5.6, add(FOOT_L, (0, 0, 0, 0, up * 0.7, 0)), "ease"), (6, FOOT_L, "hit")])
    c.key("foot.R", [(0, FOOT_R, "ease"), (3.6, FOOT_R, "ease"), (4, add(FOOT_R, (0, 0, 0, 0, up, 0)), "hit"), (5.6, add(FOOT_R, (0, 0, 0, 0, up * 0.7, 0)), "ease"), (6, FOOT_R, "hit")])
    # arms: loose low shake during the shimmy, then paws up by the chest like a begging rat for the sniff
    beg = wrist(0.016, -0.027, 0.096)
    shk = [(i * 0.5, wrist(0.036, (-0.020 if i % 2 == 0 else 0.008), 0.068 + (0.006 if i % 2 == 0 else 0)), "fast") for i in range(7)]
    c.key("arm.L", shk + [(3.55, wrist(0.030, -0.006, 0.062), "ease"), (4, beg, "hit"), (5.6, add(beg, (0, 0, -0.002)), "ease"), (6, ARM_L_GROOVE, "hit")])
    c.key("arm.R", [(t, MX(wrist(0.036, (0.008 if i % 2 == 0 else -0.020), 0.068 + (0 if i % 2 == 0 else 0.006))), "fast") for i, t in enumerate([k[0] for k in shk])] + [(3.55, MX(wrist(0.030, -0.006, 0.062)), "ease"), (4, MX(beg), "hit"), (5.6, MX(add(beg, (0, 0, -0.002))), "ease"), (6, MX(ARM_L_GROOVE), "hit")])
    begh = (0, 30, -60)
    c.key("hand.L", [(0, (0, 75, 0), "ease"), (3.55, (0, 75, 0)), (4, begh, "hit"), (6, HAND_L_GROOVE)])
    c.key("hand.R", [(0, ME((0, 75, 0)), "ease"), (3.55, ME((0, 75, 0))), (4, ME(begh), "hit"), (6, ME(HAND_L_GROOVE))])
    c.key("curl.L", [(0, (20, 25, 30, 35)), (4, (70, 75, 80, 85), "hit"), (6, CURL_LOOSE)])
    c.key("curl.R", [(0, (20, 25, 30, 35)), (4, (70, 75, 80, 85), "hit"), (6, CURL_LOOSE)])
    c.lags.update({"arm.L": 0.1, "arm.R": 0.14})
    # ears pinned back on the sniff, flopping during the shimmy; whiskers forward, nose twitch
    for s, sg in (("L", 1), ("R", -1)):
        ek = [(t, (10 if i % 2 else -4, 8 * sg if i % 2 else -2 * sg, 0), "hit" if i % 2 else "ease") for i, t in enumerate([0, 0.5, 1, 1.5, 2, 2.5, 3])]
        ek += [(3.55, (8, 4 * sg, 0)), (4, (-30, -14 * sg, -10 * sg), "hit"), (5.6, (-24, -10 * sg, -8 * sg), "ease"), (6, (12, 8 * sg, 0), "hit"), (7, (0, 0, 0))]
        c.key(f"ear_01.{s}", ek)
        c.key(f"whiskers.{s}", [(0, (0, 0, 0)), (3.8, (0, 0, 0)), (4, (-14, 0, 18 * sg), "hit"), (4.25, (-6, 0, 8 * sg), "ease"), (4.5, (-14, 0, 18 * sg), "hit"), (5, (-8, 0, 10 * sg)), (5.5, (-14, 0, 18 * sg), "hit"), (6, (0, 0, 0), "ease")])
    c.key("nose", [(0, (0, 0, 0)), (3.8, (0, 0, 0)), (4, (-10, 0, 0), "hit"), (4.12, (-2, 0, 0)), (4.25, (-10, 0, 0), "hit"), (4.5, (-2, 0, 0)), (4.6, (-9, 0, 0), "hit"), (5.6, (0, 0, 0), "ease")])
    c.key("tail6", [(0, (-2, 6, 14, 10, 30, 20), "auto"), (1, (-2, -6, 14, -10, 30, -20), "auto"), (2, (-2, 6, 14, 10, 30, 20), "auto"), (3, (-2, -6, 14, -10, 30, -20), "auto"),
                    (3.55, (-6, 0, 6, 0, 20, 0), "ease"), (4, (30, 0, 50, 0, 70, 0), "hit"), (5.6, (24, 0, 40, 0, 60, 30), "ease"), (6.2, (-2, 0, 14, 0, 30, 0), "auto"), (7, (-2, -8, 14, -14, 34, -26), "auto")])
    face_base(c, 0.25, 0.45)
    c.poses([(3.55, {"face.smile": 0.15, "face.brow_up": 0.1}), (4, {"face.sniff": 1.0, "face.brow_up": 0.9, "face.smile": 0.35}, "hit"), (4.15, {"face.sniff": 0.3}), (4.3, {"face.sniff": 1.0}, "hit"),
             (4.5, {"face.sniff": 0.3}), (4.6, {"face.sniff": 0.9}, "hit"), (5.6, {"face.sniff": 0.2, "face.brow_up": 0.6}), (6, {"face.sniff": 0.0, "face.brow_up": 0.2, "face.smile": 0.75}, "hit"), (0, {"face.sniff": 0.0})])
    blink(c, 3.55, 0.18)
    blink(c, 6.9)
    finish_blinks(c)
    c.meta.update(accents=[0, 1, 2, 3, 4, 4.5, 6], downbeat=[0, 4], energy="mid", space=0.05, personality=["shy", "bold", "wild"])
    return c


# ---------------------------------------------------------------------------------
# belly_bounce: wide plié stance, the pear belly thrust forward on the half-time beats,
# paws drum the belly on every beat (alternating), knees pump outward; a proud
# double-pat + belly bump on the snare (beat 2 / 6).
# ---------------------------------------------------------------------------------
def clip_belly_bounce():
    c = new("belly_bounce", 8)
    G = groove_down()
    wide_L = (0.0075, 0.0, 0, 26, 0, 0)
    G.update({"foot.L": wide_L, "foot.R": MF(wide_L), "knee.L": (1, -1, 0.1), "knee.R": (-1, -1, 0.1)})
    c.poses([(0, G, "ease")])
    c.key("foot.L", [(0, wide_L)])
    c.key("foot.R", [(0, MF(wide_L))])
    c.key("knee.L", [(0, (1, -1, 0.1))])
    c.key("knee.R", [(0, (-1, -1, 0.1))])
    hz, hk, sk, ck, nk, dk = [], [], [], [], [], []
    for b in range(8):
        snare = b in (2, 6)
        sd = 1 if b % 2 == 0 else -1
        drop = 0.0150 if snare else 0.0120
        hz += [(b, (0.0012 * sd, 0.0008, CROUCH - drop), "hit"), (b + 0.5, (0.0006 * sd, -0.0004, CROUCH - 0.0015), "ease")]
        # belly push: pelvis tips back (negative x) on the snare so the belly leads
        hk += [(b, ((-10 if snare else 2), 0, 5 * sd), "hit"), (b + 0.5, (6, 0, 2 * sd), "ease")]
        sk += [(b, ((-8 if snare else -2), 3 * sd, 0), "hit"), (b + 0.5, (3, 1 * sd, 0), "ease")]
        ck += [(b, ((10 if snare else 4), -3 * sd, -4 * sd), "auto"), (b + 0.5, (-2, -1 * sd, -2 * sd), "ease")]
        nk += [(b, (-4, 0, 0), "hit"), (b + 0.5, (-8, 0, 0), "ease")]
        dk += [(b, ((14 if snare else 9), 6 * sd, 6 * sd), "hit"), (b + 0.55, (-14 if snare else -6, 3 * sd, 3 * sd), "ease")]
    c.key("hips.loc", hz)
    c.key("hips", hk)
    c.key("spine_01", sk)
    c.key("chest", ck)
    c.key("neck", nk)
    c.key("head", dk)
    c.lags.update({"chest": 0.06, "neck": 0.1, "head": 0.16})
    # paws drum the belly: alternate hands on each beat; both together on the snare
    belly_L = wrist(0.024, -0.034, 0.062)
    lift_L = wrist(0.034, -0.040, 0.082)
    al, ar = [], []
    for b in range(8):
        snare = b in (2, 6)
        left = b % 2 == 0 or snare
        right = b % 2 == 1 or snare
        if snare:  # double pat: on the "and" before and on the beat
            al += [(b - 0.25, belly_L, "hit"), (b - 0.15, lift_L, "ease"), (b, belly_L, "hit")]
            ar += [(b - 0.25, MX(belly_L), "hit"), (b - 0.15, MX(lift_L), "ease"), (b, MX(belly_L), "hit")]
        else:
            al += [(b, belly_L if left else add(lift_L, (0.002, 0, -0.004)), "hit" if left else "ease")]
            ar += [(b, MX(belly_L) if right else MX(add(lift_L, (0.002, 0, -0.004))), "hit" if right else "ease")]
        if not snare and b + 1 not in (2, 6):
            al.append((b + 0.5, lift_L if left else add(lift_L, (0.001, 0, -0.002)), "ease"))
            ar.append((b + 0.5, MX(lift_L) if right else MX(add(lift_L, (0.001, 0, -0.002))), "ease"))
        else:
            al.append((b + 0.5, lift_L, "ease"))
            ar.append((b + 0.5, MX(lift_L), "ease"))
    c.key("arm.L", al)
    c.key("arm.R", ar)
    hb = (-90, 25, 180)  # fingers point across the belly front, palm on the fur
    c.poses([(0, {"hand.L": hb, "hand.R": ME(hb), "curl.L": (25, 30, 35, 40), "curl.R": (25, 30, 35, 40), "elbow.L": (1, 0.4, -0.5), "elbow.R": (-1, 0.4, -0.5)})])
    bl = []
    for b in range(8):
        snare = b in (2, 6)
        bl += [(b, 0.9 if snare else 0.6, "hit"), (b + 0.3, -0.35, "ease"), (b + 0.6, 0.1, "ease")]
    c.key("belly", bl)
    ears_offbeat(c, 8, 1.0)
    c.key("tail6", [(b, (4, (14 if b % 2 == 0 else -14), 18, (22 if b % 2 == 0 else -22), 40, (30 if b % 2 == 0 else -30)), "hit" if b % 2 == 0 else "auto") for b in range(8)])
    c.tail_seg_lag = 0.045
    face_base(c, 0.8)
    for b in (2, 6):
        c.poses([(b - 0.3, {"face.cheek_puff": 0.0, "face.mouth_open": 0.0}), (b, {"face.cheek_puff": 0.9, "face.mouth_open": 0.0}, "hit"), (b + 0.7, {"face.cheek_puff": 0.0, "face.mouth_open": 0.2}, "ease"), (b + 1.2, {"face.mouth_open": 0.0})])
    blink(c, 3.5)
    finish_blinks(c)
    c.meta.update(accents=[0, 1, 2, 3, 4, 5, 6, 7], downbeat=[0, 4], energy="mid", space=0.06, personality=["bold", "wild"])
    return c


# ---------------------------------------------------------------------------------
# polite_bop (the old reader): hands clasped behind the back, a tiny nod on every beat,
# the right index finger taps the air like a metronome, and on the 4 of each bar he
# pushes his glasses up the snout (beat 3 and 7), the second time with a little bow.
# ---------------------------------------------------------------------------------
def clip_polite_bop():
    c = new("polite_bop", 8)
    G = groove_down()
    st_L = (0.0015, 0.0, 0, 10, 0, 0)
    behind = wrist(0.010, 0.022, 0.072)
    G.update({"hips.loc": (0, 0, CROUCH - 0.003), "hips": (6, 0, 0), "spine_01": (6, 0, 0), "chest": (14, 0, 0), "neck": (-12, 0, 0), "head": (4, 0, 0),
              "foot.L": st_L, "foot.R": MF(st_L), "arm.L": behind, "arm.R": MX(behind), "hand.L": (0, 60, 60), "hand.R": ME((0, 60, 60)),
              "elbow.L": (1, 0.8, -0.3), "elbow.R": (-1, 0.8, -0.3), "tail6": (-10, 10, 4, 20, 10, 50)})
    c.poses([(0, G, "ease")])
    # gentle bob: small knee give on every beat, a little bigger on 1
    hz, dk, ck = [], [], []
    for b in range(8):
        big = b % 4 == 0
        hz += [(b, (0.0008 * (1 if b % 2 == 0 else -1), 0.0, CROUCH - (0.0034 if big else 0.0026)), "hit"), (b + 0.5, (0.0006 * (1 if b % 2 == 0 else -1), 0.0, CROUCH - 0.0012), "ease")]
        if b in (3, 7):
            continue
        dk += [(b, (18 if big else 13, 5 * (1 if b % 2 == 0 else -1), 3), "hit"), (b + 0.5, (-4, 3 * (1 if b % 2 == 0 else -1), 2), "ease")]
    # glasses beats: look down to meet the hand (3), and a bow on 7
    dk += [(2.7, (2, 0, -2), "ease"), (3, (16, -4, -8), "hit"), (3.3, (-6, -2, -4), "auto"), (3.6, (-10, 0, 0), "ease"),
           (6.7, (2, 0, 2), "ease"), (7, (18, 6, 6), "hit"), (7.25, (26, 4, 6), "ease"), (7.6, (6, 2, 2), "ease")]
    c.key("hips.loc", hz)
    c.key("head", dk)
    ck = [(0, (14, 0, 0)), (2.7, (14, 0, -2), "ease"), (3, (18, -4, -8), "hit"), (3.6, (13, 0, 0), "ease"), (6.7, (14, 0, 0)), (7, (22, 0, 0), "hit"), (7.3, (24, 0, 2), "ease"), (7.75, (14, 0, 0), "ease")]
    c.key("chest", ck)
    c.key("hips", [(0, (4, 0, 2)), (2, (4, 0, -2)), (4, (4, 0, 2)), (6, (4, 0, -2)), (7, (8, 0, 0), "hit"), (7.6, (5, 0, 0))])
    c.lags.update({"head": 0.08, "chest": 0.05})
    # right hand: comes out from behind on 1, index taps the air on 1-2-3... wait, glasses are the LEFT hand
    tap_hi = wristR(0.024, -0.030, 0.098)
    tap_lo = wristR(0.027, -0.033, 0.082)
    ar = [(0, MX(behind), "ease"), (0.6, wristR(0.026, -0.022, 0.084), "ease")]
    for b in (1, 2, 4, 5, 6):
        ar += [(b - 0.35, tap_hi, "ease"), (b, tap_lo, "hit")]
    ar += [(2.6, tap_hi, "ease"), (3.4, tap_hi, "ease"), (6.5, tap_hi, "ease"), (7.2, wristR(0.022, -0.012, 0.080), "ease"), (7.8, MX(behind), "ease")]
    c.key("arm.R", ar)
    c.key("hand.R", [(0, ME((0, 60, 60))), (0.6, ME((-20, -20, -80)), "ease"), (7.2, ME((-20, -20, -80))), (7.8, ME((0, 60, 60)), "ease")])
    c.key("curl.R", [(0, CURL_LOOSE), (0.6, (0, 95, 95, 95), "ease"), (7.2, (0, 95, 95, 95)), (7.8, CURL_LOOSE, "ease")])
    c.key("elbow.R", [(0, (-1, 0.8, -0.3)), (0.6, (-1, 0.5, -0.8), "ease"), (7.2, (-1, 0.5, -0.8)), (7.8, (-1, 0.8, -0.3), "ease")])
    # left hand: glasses push on 3 (and on 7), otherwise behind the back
    glasses = wrist(0.016, -0.036, 0.118)
    al = [(0, behind, "ease"), (2.2, behind, "ease"), (2.75, add(glasses, (0.004, 0.006, -0.010)), "ease"), (3, glasses, "hit"), (3.4, add(glasses, (0.001, 0.002, 0.003)), "ease"), (3.85, behind, "ease"),
          (6.2, behind, "ease"), (6.75, add(glasses, (0.004, 0.006, -0.010)), "ease"), (7, glasses, "hit"), (7.25, add(glasses, (0.001, 0.002, 0.002)), "ease"), (7.85, behind, "ease")]
    c.key("arm.L", al)
    c.key("hand.L", [(0, (0, 60, 60)), (2.2, (0, 60, 60)), (2.75, (-40, -70, -30), "ease"), (3, (-30, -80, -60), "hit"), (3.6, (-30, -70, -40)), (3.8, (0, 60, 60), "ease"),
                     (6.2, (0, 60, 60)), (6.75, (-40, -70, -30), "ease"), (7, (-30, -80, -60), "hit"), (7.6, (-30, -70, -40)), (7.85, (0, 60, 60), "ease")])
    c.key("curl.L", [(0, CURL_LOOSE), (2.5, CURL_LOOSE), (2.8, (0, 80, 85, 90), "ease"), (3.6, (0, 80, 85, 90)), (3.85, CURL_LOOSE, "ease"), (6.5, CURL_LOOSE), (6.8, (0, 80, 85, 90), "ease"), (7.6, (0, 80, 85, 90)), (7.85, CURL_LOOSE, "ease")])
    c.key("elbow.L", [(0, (1, 0.8, -0.3)), (2.2, (1, 0.8, -0.3)), (2.75, (1, 0.2, -1), "ease"), (3.6, (1, 0.2, -1)), (3.9, (1, 0.8, -0.3), "ease"),
                      (6.2, (1, 0.8, -0.3)), (6.75, (1, 0.2, -1), "ease"), (7.6, (1, 0.2, -1)), (7.9, (1, 0.8, -0.3), "ease")])
    c.lags.update({"arm.L": 0.05, "arm.R": 0.06})
    # right foot keeps time too: toe taps on 2 and 4 (heel stays planted)
    c.key("foot.L", [(0, st_L)])
    tr = [(0, MF(st_L), "ease")]
    for b in (1, 3, 5, 7):
        tr += [(b - 0.4, add(MF(st_L), (0, 0, 0, 0, -14, 0)), "ease"), (b, MF(st_L), "hit")]
    c.key("foot.R", tr)
    c.key("ear_01.L", [(0, (2, 0, 0)), (3, (-10, -6, 0), "hit"), (3.5, (4, 2, 0)), (7, (14, 6, 0), "hit"), (7.6, (2, 0, 0))])
    c.key("ear_01.R", [(0, (2, 0, 0)), (3, (-10, 6, 0), "hit"), (3.5, (4, -2, 0)), (7, (14, -6, 0), "hit"), (7.6, (2, 0, 0))])
    c.key("tail6", [(0, (-10, 10, 4, 20, 10, 50), "auto"), (2, (-10, 6, 4, 12, 10, 30), "auto"), (4, (-10, 10, 4, 20, 10, 50), "auto"), (6, (-10, 6, 4, 12, 16, 20), "auto"), (7, (-6, 8, 8, 18, 20, 70), "hit")])
    c.tail_seg_lag = 0.06
    c.springs["ears"] = 0.6
    face_base(c, 0.45, 0.25)
    c.poses([(2.8, {"face.brow_up": 0.25}), (3, {"face.brow_up": 0.7, "face.smile": 0.3}, "hit"), (3.6, {"face.brow_up": 0.3, "face.smile": 0.45}),
             (6.8, {"face.smile": 0.45}), (7, {"face.smile": 0.85}, "hit"), (7.7, {"face.smile": 0.5})])
    blink(c, 1.6)
    c._blinks.setdefault("face.blink_L", []).extend([(2.85, 0.0), (3.0, 0.55), (3.35, 0.55), (3.55, 0.0)])
    c._blinks.setdefault("face.blink_R", []).extend([(2.85, 0.0), (3.0, 0.45), (3.35, 0.45), (3.55, 0.0)])
    blink(c, 5.7)
    finish_blinks(c)
    c.events += [(3, "glasses", {}), (7, "glasses", {})]
    c.meta.update(accents=[0, 1, 2, 3, 4, 5, 6, 7], downbeat=[0, 4], energy="low", space=0.045, personality=["polite"])
    return c


# ---------------------------------------------------------------------------------
# transitions
# ---------------------------------------------------------------------------------
def clip_drop_to_groove():
    c = new("drop_to_groove", 2, loop=False, kind="transition")
    N = neutral()
    G = groove_down()
    up = {"hips.loc": (0.0, 0.0, CROUCH + 0.0050), "hips": (-4, 0, 0), "spine_01": (-4, 0, 0), "chest": (-14, 0, 0),
          "neck": (-10, 0, 0), "head": (-22, 0, 0), "shoulder.L": (0, -14, 0), "shoulder.R": (0, 14, 0), "foot.L": (0.0015, -0.0005, 0, 11, 12, 0), "foot.R": MF((0.0015, 0.002, 0, 11, 12, 0)),
          "arm.L": wrist(0.036, -0.006, 0.084), "arm.R": wristR(0.036, -0.006, 0.084), "hand.L": (0, 55, -20), "hand.R": ME((0, 55, -20)),
          "curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35), "ear_01.L": (-16, -8, 0), "ear_01.R": (-16, 8, 0),
          "tail6": (12, 0, 24, 0, 34, 0)}
    hit = dict(G)
    hit.update({"hips.loc": (0.0, 0.0008, DOWN_Z - 0.0050), "hips": (18, 0, 0), "head": (30, 0, 0), "chest": (4, 0, 0), "shoulder.L": (0, 6, 0), "shoulder.R": (0, -6, 0),
                "ear_01.L": (20, 10, 0), "ear_01.R": (20, -10, 0), "ear_02.L": (18, 0, 0), "ear_02.R": (18, 0, 0)})
    reb = {"hips.loc": (0.0, 0.0004, UP_Z), "hips": (6, 0, 0), "head": (-12, 0, 0), "ear_01.L": (-4, 0, 0), "ear_01.R": (-4, 0, 0), "shoulder.L": (0, 0, 0), "shoulder.R": (0, 0, 0)}
    c.poses([(0, dict(N, **{"shoulder.L": (0, 0, 0), "shoulder.R": (0, 0, 0)}), "ease"), (0.25, {"head": (0, -2, 3)}, "ease"), (0.75, up, "ease"), (1.0, hit, "hit"), (1.5, reb, "ease"), (2.0, G, "hit")])
    c.lags.update({"head": 0.08, "arm.L": 0.08, "arm.R": 0.1})
    face_base(c, 0.3)
    c.poses([(0.75, {"face.brow_up": 0.8, "face.smile": 0.5, "face.mouth_open": 0.3}, "ease"), (1.0, {"face.brow_up": 0.2, "face.smile": 0.75, "face.mouth_open": 0.0}, "hit"), (2, {"face.smile": 0.6, "face.brow_up": 0.15})])
    c.meta.update(accents=[1, 2], downbeat=[2], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"])
    return c


def clip_groove_to_idle():
    c = new("groove_to_idle", 2, loop=False, kind="transition")
    N = neutral()
    G = groove_down()
    c.poses([(0, dict(G, **{"shoulder.L": (0, 0, 0), "shoulder.R": (0, 0, 0)}), "hit")])
    # rebound up, then the spine unrolls from the hips, head arriving last
    c.poses([(0.5, {"hips.loc": (0.0, 0.0004, UP_Z), "hips": (2, 0, 0), "head": (-10, 0, 0)}, "ease"),
             (0.75, {"spine_01": (-2, 0, 0)}, "ease"), (0.9, {"spine_02": (-3, 0, 0), "chest": (-6, 0, 0)}, "ease"),
             (1.05, {"neck": (-10, 0, 0), "head": (-14, 0, 0), "shoulder.L": (0, -12, 0), "shoulder.R": (0, 12, 0)}, "ease"),
             (1.15, {"hips.loc": (0.0, 0.0, CROUCH + 0.002)}, "ease"),
             (1.5, {"hips.loc": (0.0016, 0.0, CROUCH - 0.0018), "chest": (5, 0, 0), "head": (8, -2, 3), "shoulder.L": (0, 6, 0), "shoulder.R": (0, -6, 0),
                    "arm.L": wrist(0.026, -0.004, 0.064), "arm.R": wristR(0.026, -0.004, 0.064), "tail6": (-14, 4, 4, 8, 6, 10)}, "ease"),
             (2.0, dict(N, **{"shoulder.L": (0, 0, 0), "shoulder.R": (0, 0, 0)}), "ease")])
    c.lags.update({"head": 0.1, "arm.L": 0.1, "arm.R": 0.12})
    face_base(c, 0.6)
    c.poses([(1.0, {"face.smile": 0.55, "face.mouth_open": 0.0, "face.cheek_puff": 0.0, "face.brow_up": 0.3}), (1.3, {"face.cheek_puff": 0.5}, "ease"), (1.6, {"face.cheek_puff": 0.0, "face.mouth_open": 0.2}, "fast"),
             (2, {"face.smile": 0.3, "face.mouth_open": 0.0, "face.brow_up": 0.0, "face.cheek_puff": 0.0})])
    c.meta.update(accents=[0], downbeat=[0], energy="low", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"])
    return c


CLIPS = [clip_ear_bop, clip_paw_roll, clip_shimmy_sniff, clip_belly_bounce, clip_polite_bop, clip_drop_to_groove, clip_groove_to_idle]
