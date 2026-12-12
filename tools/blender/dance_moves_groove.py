"""Groove loops and transitions: ear_bop, paw_roll, shimmy_sniff, belly_bounce, polite_bop,
drop_to_groove, groove_to_idle. Keys are in beats (123 BPM). Beat 0 of every groove loop
is the shared GROOVE_DOWN pose so transitions and crossfades line up."""

from dance_moves_lib import (DanceClip, MX, ME, MF, add, lerp, scl, wrist, wristR, CROUCH,
                             neutral, NEUTRAL_TAIL, ELBOW_BACK)

# ---------------------------------------------------------------------------------
# shared groove poses
# ---------------------------------------------------------------------------------
FOOT_L = (0.003, -0.001, 0, 13, 0, 0)
FOOT_R = MF(FOOT_L)
DOWN_Z = CROUCH - 0.0062
UP_Z = CROUCH - 0.0012
ARM_L_GROOVE = wrist(0.031, -0.012, 0.071)
HAND_L_GROOVE = (0, 65, -35)
CURL_LOOSE = (45, 50, 55, 60)
CURL_FIST = (85, 90, 95, 95)


def groove_down():
    return {
        "hips.loc": (0.0, 0.0006, DOWN_Z), "hips": (9, 0, 0), "spine_01": (3, 0, 0), "spine_02": (1, 0, 0),
        "chest": (-1, 0, 0), "neck": (-6, 0, 0), "head": (10, 0, 0),
        "foot.L": FOOT_L, "foot.R": FOOT_R, "knee.L": (0.35, -1, 0.1), "knee.R": (-0.35, -1, 0.1),
        "arm.L": ARM_L_GROOVE, "arm.R": MX(ARM_L_GROOVE), "hand.L": HAND_L_GROOVE, "hand.R": ME(HAND_L_GROOVE),
        "curl.L": CURL_LOOSE, "curl.R": CURL_LOOSE, "elbow.L": ELBOW_BACK, "elbow.R": MX(ELBOW_BACK),
        "tail6": (-2, 0, 14, 0, 30, 0),
        "ear_01.L": (6, 0, 0), "ear_01.R": (6, 0, 0), "ear_02.L": (4, 0, 0), "ear_02.R": (4, 0, 0),
    }


def face_base(c, smile=0.55):
    c.poses([(0, {"face.smile": smile, "face.mouth_open": 0.0, "face.brow_up": 0.15, "face.blink_L": 0.0, "face.blink_R": 0.0})])


def blink(c, b, both=True, dur=0.22):
    """Insert a blink centred on beat b (keys before/after so the curve holds 0 elsewhere)."""
    keys = [(b - dur, 0.0), (b - dur * 0.25, 1.0), (b + dur * 0.15, 1.0), (b + dur, 0.0)]
    for side in ("L", "R") if both else ("L",):
        ch = f"face.blink_{side}"
        cur = c._blinks.setdefault(ch, [])
        cur += keys


def finish_blinks(c):
    for ch, keys in getattr(c, "_blinks", {}).items():
        keys = sorted(keys)
        ks = [(0, 0.0, "ease")] if keys[0][0] > 0.05 else []
        ks += [(f, v, "ease") for f, v in keys]
        c.poses([(f, {ch: (v, m)}) for f, v, m in ks])


def new(name, beats, loop=True, kind="groove"):
    c = DanceClip(name, beats, loop, kind)
    c._blinks = {}
    return c


# ---------------------------------------------------------------------------------
# ear_bop: half-time head nod (big on 1 and 3), knees pump every beat, hips sway over two
# beats, ears flop on the off-beats; finger snap on the backbeat (beats 2 and 6).
# ---------------------------------------------------------------------------------
def clip_ear_bop():
    c = new("ear_bop", 8)
    G = groove_down()
    c.poses([(0, G, "ease")])
    # knee pump: down hits on every beat (deeper on the half-time 1 and 3), lazy rise
    hz = []
    for b in range(8):
        deep = b % 2 == 0
        side = 1 if (b // 2) % 2 == 0 else -1
        hz.append((b, (0.0018 * side, 0.0006, DOWN_Z - (0.0012 if deep else -0.0016)), "hit"))
        hz.append((b + 0.55, (0.0022 * side, 0.0002, UP_Z), "ease"))
    c.key("hips.loc", hz)
    # pelvis: forward tilt on the down, side tilt + twist follow the sway
    hk, sk, ck, nk, dk = [], [], [], [], []
    for b in range(8):
        deep = b % 2 == 0
        side = 1 if (b // 2) % 2 == 0 else -1
        hk += [(b, (11 if deep else 8, -4 * side, 6 * side), "hit"), (b + 0.55, (6, -2 * side, 5 * side), "ease")]
        sk += [(b, (4, 2 * side, -3 * side), "auto"), (b + 0.55, (2, 1 * side, -2 * side), "ease")]
        ck += [(b, (-3, 3 * side, -4 * side), "auto"), (b + 0.6, (-1, 2 * side, -3 * side), "ease")]
        # half-time nod: a real nod on 0/2/4/6 (beat 1 and 3 of the bar), a little one between
        if deep:
            dk += [(b, (24, 7 * side, 4 * side), "hit"), (b + 0.7, (-12, 4 * side, 2 * side), "ease")]
            nk += [(b, (-2, 0, 0), "hit"), (b + 0.7, (-10, 0, 0), "ease")]
        else:
            dk += [(b, (6, 6 * side, 3 * side), "hit"), (b + 0.6, (-8, 5 * side, 3 * side), "ease")]
            nk += [(b, (-6, 0, 0), "hit"), (b + 0.6, (-9, 0, 0), "ease")]
    c.key("hips", hk)
    c.key("spine_01", sk)
    c.key("chest", ck)
    c.key("neck", nk)
    c.key("head", dk)
    c.lags.update({"chest": 0.06, "neck": 0.1, "head": 0.14})
    # ears: authored flop on the off-beats on top of the spring follow-through
    for s, sg in (("L", 1), ("R", -1)):
        ek, ek2 = [], []
        for b in range(8):
            ek += [(b, (-6, -4 * sg, 0), "ease"), (b + 0.5, (20, 12 * sg, 0), "hit")]
            ek2 += [(b, (-4, 0, 0), "ease"), (b + 0.5, (22, 8 * sg, 0), "hit")]
        c.key(f"ear_01.{s}", ek)
        c.key(f"ear_02.{s}", ek2)
    c.lags.update({"ear_01.L": 0.05, "ear_01.R": 0.1, "ear_02.L": 0.12, "ear_02.R": 0.18})
    # arms: loose elbows that pump with the knees; right hand snaps on the backbeat
    al, ar, hl, hr, cr = [], [], [], [], []
    for b in range(8):
        side = 1 if (b // 2) % 2 == 0 else -1
        al += [(b, wrist(0.031 + 0.002 * side, -0.014, 0.068), "hit"), (b + 0.55, wrist(0.030, -0.010, 0.074), "ease")]
        if b in (2, 6):  # snap: wrist up and in front of the chest, fingers flick open
            ar += [(b - 0.5, wristR(0.026, -0.020, 0.082), "ease"), (b, wristR(0.024, -0.024, 0.090), "hit"), (b + 0.6, wristR(0.030, -0.014, 0.074), "ease")]
            hr += [(b - 0.5, ME((-10, 50, -60)), "ease"), (b, ME((-30, 30, -80)), "hit")]
            cr += [(b - 0.1, (70, 95, 95, 95), "ease"), (b, (10, 95, 95, 95), "hit"), (b + 0.4, CURL_LOOSE, "ease")]
        elif b not in (1, 5):
            ar += [(b, wristR(0.031 - 0.002 * side, -0.014, 0.068), "hit"), (b + 0.55, wristR(0.030, -0.010, 0.074), "ease")]
            hr += [(b, ME(HAND_L_GROOVE), "ease")]
            cr += [(b, CURL_LOOSE, "ease")]
    c.key("arm.L", al)
    c.key("arm.R", ar)
    c.key("hand.R", hr)
    c.key("curl.R", cr)
    c.lags.update({"arm.L": 0.12, "arm.R": 0.1})
    # tail: swishes against the hip sway, tip trails
    tk = []
    for b in (0, 2, 4, 6):
        side = 1 if (b // 2) % 2 == 0 else -1
        tk += [(b, (-4, -10 * side, 16, -22 * side, 34, -30 * side), "auto"), (b + 1, (2, -4 * side, 18, -10 * side, 40, -10 * side), "auto")]
    c.key("tail6", tk)
    c.tail_seg_lag = 0.04
    face_base(c, 0.6)
    c.poses([(2, {"face.brow_up": 0.15}), (2.1, {"face.brow_up": 0.5}, "hit"), (3, {"face.brow_up": 0.15}, "ease"),
             (6, {"face.brow_up": 0.15}), (6.1, {"face.brow_up": 0.5}, "hit"), (7, {"face.brow_up": 0.15}, "ease")])
    blink(c, 3.6)
    blink(c, 7.3)
    finish_blinks(c)
    c.meta.update(accents=[0, 2, 4, 6], downbeat=[0, 4], energy="low", space=0.05, personality=["polite", "shy", "bold", "sleepy"])
    return c


# ---------------------------------------------------------------------------------
# drop_to_groove: neutral idle -> anticipation (rise, breath in) -> drop into the groove
# ---------------------------------------------------------------------------------
def clip_drop_to_groove():
    c = new("drop_to_groove", 2, loop=False, kind="transition")
    N = neutral()
    G = groove_down()
    up = {"hips.loc": (0.0, 0.0, CROUCH + 0.0028), "hips": (-2, 0, 0), "spine_01": (-2, 0, 0), "chest": (-6, 0, 0),
          "neck": (-6, 0, 0), "head": (-12, 0, 0), "foot.L": (0.0015, -0.0005, 0, 11, 10, 0), "foot.R": MF((0.0015, 0.002, 0, 11, 10, 0)),
          "arm.L": wrist(0.034, -0.006, 0.082), "arm.R": wristR(0.034, -0.006, 0.082), "hand.L": (0, 55, -20), "hand.R": ME((0, 55, -20)),
          "curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35), "ear_01.L": (-14, -6, 0), "ear_01.R": (-14, 6, 0),
          "tail6": (10, 0, 20, 0, 30, 0)}
    hit = dict(G)
    hit.update({"hips.loc": (0.0, 0.0008, DOWN_Z - 0.0022), "hips": (12, 0, 0), "head": (16, 0, 0), "chest": (1, 0, 0),
                "ear_01.L": (18, 8, 0), "ear_01.R": (18, -8, 0), "ear_02.L": (16, 0, 0), "ear_02.R": (16, 0, 0)})
    reb = {"hips.loc": (0.0, 0.0004, UP_Z), "hips": (6, 0, 0), "head": (-6, 0, 0), "ear_01.L": (-4, 0, 0), "ear_01.R": (-4, 0, 0)}
    c.poses([(0, N, "ease"), (0.25, {"head": (0, -2, 3)}, "ease"), (0.75, up, "ease"), (1.0, hit, "hit"), (1.5, reb, "ease"), (2.0, G, "hit")])
    c.lags.update({"head": 0.08, "arm.L": 0.08, "arm.R": 0.1})
    face_base(c, 0.3)
    c.poses([(0.75, {"face.brow_up": 0.7, "face.smile": 0.5, "face.mouth_open": 0.25}, "ease"), (1.0, {"face.brow_up": 0.2, "face.smile": 0.7, "face.mouth_open": 0.0}, "hit"), (2, {"face.smile": 0.6, "face.brow_up": 0.15})])
    c.meta.update(accents=[1, 2], downbeat=[2], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"])
    return c


def clip_groove_to_idle():
    c = new("groove_to_idle", 2, loop=False, kind="transition")
    N = neutral()
    G = groove_down()
    reb = {"hips.loc": (0.0, 0.0004, UP_Z), "hips": (5, 0, 0), "head": (-8, 0, 0)}
    settle = {"hips.loc": (0.0012, 0.0, CROUCH - 0.002), "hips": (4, 2, 1), "chest": (3, 0, 0), "neck": (-2, 0, 0), "head": (6, -2, 2),
              "arm.L": wrist(0.026, -0.004, 0.066), "arm.R": wristR(0.026, -0.004, 0.066)}
    c.poses([(0, G, "hit"), (0.5, reb, "ease"), (1.0, settle, "ease"), (2.0, N, "ease")])
    c.lags.update({"head": 0.1, "arm.L": 0.1, "arm.R": 0.12})
    face_base(c, 0.6)
    c.poses([(1.0, {"face.smile": 0.45, "face.mouth_open": 0.1}), (2, {"face.smile": 0.2, "face.mouth_open": 0.0, "face.brow_up": 0.0})])
    c.meta.update(accents=[0], downbeat=[0], energy="low", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"])
    return c


CLIPS = [clip_ear_bop, clip_drop_to_groove, clip_groove_to_idle]
