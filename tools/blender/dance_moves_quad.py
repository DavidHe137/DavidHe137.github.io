"""Quadruped rat dance moves (SPEC §20b, dance contract v0.2): shared poses + helpers and the
grooves. Keys are in beats at 123 BPM.

Axes (Blender armature space, the rat faces -Y, its left is +X, up is +Z). Euler (x, y, z)
degrees in D-space: +x pitches a bone's far end DOWN (for the horizontal spine: nose down;
negative x on the hips rears the body up), +y rolls toward the rat's left, +z turns left.
Front legs: 'paw.<s>' planted target (x, y, z, yaw, roll) relative to the rest paw,
'pawc.<s>' paw held in front of the reared chest (upright-chest axes, from the chest joint),
'pawh.<s>' paw euler there, 'pawr.<s>' 0 = on the ground .. 1 = held up.
Hind legs: 'foot.<s>' (x, y, z, yaw, roll, toe) from anim_lib (roll > 0 lifts the heel).
"""

import math
from anim_lib import Curve
from dance_moves_lib import DanceClip, MX, ME, MF, add, lerp, scl, apply_spin, REAR_TILT, RIG

HOP = 0.0  # placeholder for readability in key tables


def new(name, beats, loop=True, kind="groove"):
    c = DanceClip(name, beats, loop, kind)
    c._blinks = []
    c.meta["rig"] = "quadruped"
    return c


def blink(c, b, dur=0.16):
    c._blinks += [(b - dur, 0.0), (b - dur * 0.2, 1.0), (b + dur * 0.1, 1.0), (b + dur, 0.0)]


def finish_face(c, mouth=None, nose=None):
    keys = sorted(c._blinks)
    ks = [(0, 0.0)] if not keys or keys[0][0] > 0.05 else []
    ks += keys
    if not c.loop:
        ks.append((c.beats, 0.0))
    c.poses([(f, {"face.blink": (v, "ease"), "face.blink_L": (v, "ease"), "face.blink_R": (v, "ease")}) for f, v in ks])
    if nose:
        c.poses([(f, {"face.nose_twitch": (v, m)}) for f, v, m in nose])
    if mouth:
        c.poses([(f, {"face.mouth_open": (v, m)}) for f, v, m in mouth])


def nose_twitches(c, beats, every=1.0, at=0.25, amt=0.8):
    """Little nose twitch pulses (the rat's 'smile'); returns face keys and keys the nose bone."""
    keys, bone = [(0, 0.0, "ease")], [(0, (0, 0, 0), "ease")]
    b = at
    while b < beats - 1e-6:
        keys += [(b - 0.06, 0.0, "ease"), (b, amt, "hit"), (b + 0.08, 0.15, "ease"), (b + 0.14, amt * 0.7, "hit"), (b + 0.26, 0.0, "ease")]
        bone += [(b - 0.06, (0, 0, 0), "ease"), (b, (-8, 0, 0), "hit"), (b + 0.08, (-1, 0, 0), "ease"), (b + 0.14, (-6, 0, 0), "hit"), (b + 0.26, (0, 0, 0), "ease")]
        b += every
    c.key("nose", bone)
    return keys


# ---------------------------------------------------------------------------------
# base poses
# ---------------------------------------------------------------------------------
CURL_PAW = (14, 18, 22, 26)
CURL_HOLD = (70, 78, 84, 88)   # paws curled together, holding (food / an invisible crumb)
CURL_OPEN = (-6, -4, -2, 0)


def quad():
    """Standing on all fours, relaxed: a touch of crouch, head up a little."""
    return {
        "hips.loc": (0.0, 0.0, -0.0018), "hips": (0, 0, 0), "spine_01": (1, 0, 0), "spine_02": (1, 0, 0), "chest": (0, 0, 0),
        "neck": (-6, 0, 0), "head": (-4, 0, 0),
        "foot.L": (0, 0, 0, 0, 0, 0), "foot.R": (0, 0, 0, 0, 0, 0), "knee.L": (0.15, -1, 0.15), "knee.R": (-0.15, -1, 0.15),
        "paw.L": (0, 0, 0, 0, 0), "paw.R": (0, 0, 0, 0, 0), "pawr.L": 0.0, "pawr.R": 0.0,
        "elbow.L": (0.3, 1, 0.1), "elbow.R": (-0.3, 1, 0.1), "curl.L": CURL_PAW, "curl.R": CURL_PAW,
        "tail6": (-2, 0, 14, 0, 30, 0),
        "ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0), "ear_02.L": (0, 0, 0), "ear_02.R": (0, 0, 0),
        "whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0),
    }


PAWC_L = (0.006, -0.040, 0.008)     # paws together pushed out in front of the chest (upright-chest axes, m; clamps at arm reach)
PAWC_CHIN = (0.007, -0.047, 0.010)  # paws together up under the chin (the head bows down to meet them, like a rat eating)
PAWC_UP = (0.022, -0.044, 0.026)    # raised beside the head, in front of the cheeks (about eye/ear height)
PAWH_L = (-40, 0, -14)
TUCK = (0.008, -0.030, -0.006)      # forepaws tucked up under the chest mid-hop (all fours)


def rear():
    """Sitting up on the haunches like a rat eating: rump sunk onto flat hind feet, knees
    folded, back rounded into a soft C (spine pitches back, chest and neck curl forward),
    head forward and a touch down, paws together tucked at the chest."""
    d = quad()
    d.update({
        "hips.loc": (0.0, 0.006, 0.002 + 0.0055 / max(RIG["s_leg"], 1e-6)), "hips": (-70, 0, 0),  # +5.5 mm on the rig: the folded shins/thighs rest ON the floor, not in it "spine_01": (-2, 0, 0), "spine_02": (6, 0, 0), "chest": (14, 0, 0),
        "neck": (22, 0, 0), "head": (30, 0, 0),
        "foot.L": (0.001, -0.007, 0, 8, 0, 0), "foot.R": (-0.001, -0.007, 0, -8, 0, 0), "knee.L": (0.6, -1, 0.3), "knee.R": (-0.6, -1, 0.3),
        "pawr.L": 1.0, "pawr.R": 1.0, "pawc.L": PAWC_L, "pawc.R": MX(PAWC_L), "pawh.L": PAWH_L, "pawh.R": ME(PAWH_L),
        "curl.L": CURL_HOLD, "curl.R": CURL_HOLD,
        "tail6": (-30, 40, 10, 120, 10, 90),  # curled round to the side of the feet
    })
    return d


def hold(c, d, b=0, mode="ease"):
    c.poses([(b, d, mode)])


def ears_flop(c, beats, amt=1.0, every=1.0, at=0.5):
    for s, sg in (("L", 1), ("R", -1)):
        e1, e2 = [], []
        b = 0.0
        while b < beats - 1e-6:
            e1 += [(b, (-8 * amt, -6 * sg * amt, 0), "ease"), (b + at, (26 * amt, 22 * sg * amt, 0), "hit")]
            e2 += [(b, (-4 * amt, 0, 0), "ease"), (b + at, (24 * amt, 10 * sg * amt, 0), "hit")]
            b += every
        c.key(f"ear_01.{s}", e1)
        c.key(f"ear_02.{s}", e2)
    c.lags.update({"ear_01.L": 0.04, "ear_01.R": 0.08, "ear_02.L": 0.1, "ear_02.R": 0.14})


def meta(c, **kw):
    c.meta.update(kw)


# ---------------------------------------------------------------------------------
# rear_base: the shared reared sit (mocap layers its upper-body grooves on this)
# ---------------------------------------------------------------------------------
def clip_rear_base():
    c = new("rear_base", 4, kind="base")
    R = rear()
    hold(c, R)
    c.key("chest", [(0, R["chest"], "ease"), (0.7, add(R["chest"], (-3, 0, 0)), "ease"), (2.0, R["chest"], "ease"), (2.7, add(R["chest"], (-3, 0, 0)), "ease")])
    c.key("hips.loc", [(0, R["hips.loc"], "ease"), (0.7, add(R["hips.loc"], (0, 0, 0.0006)), "ease"), (2.0, R["hips.loc"], "ease"), (2.7, add(R["hips.loc"], (0, 0, 0.0006)), "ease")])
    c.key("belly", [(0, 0.15, "ease"), (0.7, -0.25, "ease"), (2.0, 0.15, "ease"), (2.7, -0.25, "ease")])
    c.key("head", [(0, R["head"], "ease"), (1.6, add(R["head"], (-4, 4, 6)), "ease"), (3.0, add(R["head"], (2, -2, -3)), "ease")])
    c.poses([(1.9, {"ear_01.L": (0, 0, 0)}), (2.0, {"ear_01.L": (-16, -8, 0)}, "hit"), (2.25, {"ear_01.L": (0, 0, 0)}, "ease"),
             (0.4, {"ear_01.R": (0, 0, 0)}), (0.5, {"ear_01.R": (-12, 6, 0)}, "hit"), (0.75, {"ear_01.R": (0, 0, 0)}, "ease"),
             (2.9, {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0)}), (3.0, {"whiskers.L": (-10, 0, 12), "whiskers.R": (-10, 0, -12)}, "hit"), (3.3, {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0)}, "ease")])
    nose = nose_twitches(c, 4, every=2.0, at=0.6, amt=0.6)
    blink(c, 3.2)
    finish_face(c, nose=nose)
    meta(c, accents=[], downbeat=[0], energy="low", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"],
         rear_base={"hips_loc": [round(x * RIG["s_leg"], 5) for x in R["hips.loc"]], "D": {k: list(R[k]) for k in ("hips", "spine_01", "spine_02", "chest", "neck", "head")},
                    "feet": {"foot.L": list(R["foot.L"]), "foot.R": list(R["foot.R"])}, "paws": {"pawc.L": list(PAWC_L), "pawh.L": list(PAWH_L)},
                    "note": "D: local D-space eulers (deg, XYZ, armature axes; total = D(parent chain) . D(bone)) on the all-fours rest; hips_loc: armature-space offset of the hips head (Blender axes, already scaled to this rig); feet/paws: authored control values (dance_moves_quad.py)"})
    return c


# ---------------------------------------------------------------------------------
# hop_bounce: bounce in place on all fours, a little hop landing on every beat (bigger on
# the half-time 1 and 3); front end lifts first and lands first; bar 2 the hops twist
# happily left and right. Ears flop after each landing, the tail lifts and lags.
# ---------------------------------------------------------------------------------
def clip_hop_bounce():
    c = new("hop_bounce", 8)
    Q = quad()
    hold(c, Q)
    HZ, HP, NK, HD, FL, FR, PL, PR, TL, SP = [], [], [], [], [], [], [], [], [], []
    for b in range(8):
        big = b % 2 == 0
        tw = 0 if b < 4 else (14 if b % 2 == 0 else -14)
        h = 0.040 if big else 0.018  # half-time: the hops on 1 and 3 fly over three times as high
        land, crouch, push, apex, pre = b, b + 0.3, b + 0.45, b + 0.72, b + 0.94
        # land (squash) -> deeper crouch to load -> push -> hang at the top (two keys either side of the apex)
        HZ += [(land - 0.07, (0, 0.0, 0.004 if big else 0.002), "auto"), (land, (0, 0.0, -0.0085 if big else -0.0065), "ease"),  # cushioned contact (crouch + 0.04, (0, 0.0, -0.0110 if big else -0.0080), "ease"), (push, (0, 0.0, -0.0005), "fast"),
               (apex - 0.09, (0, 0.0, h * 0.9), "ease"), (apex + 0.05, (0, 0.0, h * 0.97), "ease")]
        HP += [(land, (5, 0, tw * 0.5), "hit"), (push, (-2, 0, tw), "fast"), (apex, (-1, 0, tw), "ease"), (pre, (4, 0, tw * 0.3), "auto")]
        SP += [(land, (6, 0, 0), "hit"), (apex, (-5, 0, 0), "ease")]
        HD += [(land, (12 if big else 8, 0, -tw * 0.4), "hit"), (push, (-6, 0, -tw * 0.6), "fast"), (apex, (-14, 0, -tw * 0.6), "ease")]
        NK += [(land, (4, 0, 0), "hit"), (apex, (-8, 0, 0), "ease")]
        lf = h * 1.05
        for lst in (FL, FR):
            lst += [(land + 0.03, (0, 0, 0, 0, 0, 0), "hit"), (push + 0.02, (0, 0, 0.0008, 0, 26, 0), "ease"), (apex + 0.02, (0, -0.010, lf * 1.25, 0, 36, -20), "ease"),
                    (pre + 0.02, (0, 0, 0.0015, 0, -4, 0), "fast")]
        for lst in (PL, PR):
            # forepaws tuck up and back under the chest at the apex (not dangling)
            lst += [(land, (0, 0, 0, 0, 0), "hit"), (push, (0, 0, 0.0015, 0, 12), "ease"), (apex - 0.04, (0, 0.013, lf + 0.016, 0, 80), "ease"),
                    (pre - 0.02, (0, -0.002, 0.0018, 0, -6), "fast")]
        TL += [(land + 0.12, (-2, -10 * (tw / 14 if tw else 0), 14, -20 * (tw / 14 if tw else 0), 30, 0), "hit"), (apex + 0.2, (10, 10 * (tw / 14 if tw else 0), 20, 20 * (tw / 14 if tw else 0), 24, 0), "ease")]
    c.key("hips.loc", HZ)
    c.key("hips", HP)
    c.key("spine_02", SP)
    c.key("head", HD)
    c.key("neck", NK)
    c.key("foot.L", FL)
    c.key("foot.R", FR)
    c.key("paw.L", PL)
    c.key("paw.R", PR)
    # mid-air the forepaws blend to a chest-held tuck so they ride with the body
    RK = []
    for b in range(8):
        g = 0.75 if b % 2 == 0 else 0.45
        RK += [(b + 0.02, 0.0, "hit"), (b + 0.46, 0.0, "ease"), (b + 0.66, g, "ease"), (b + 0.86, 0.0, "fast")]
    c.key("pawr.L", RK)
    c.key("pawr.R", RK)
    c.poses([(0, {"pawc.L": TUCK, "pawc.R": MX(TUCK), "pawh.L": (-20, 0, -10), "pawh.R": ME((-20, 0, -10)), "curl.L": (50, 56, 60, 64), "curl.R": (50, 56, 60, 64)})])
    c.key("tail6", TL)
    c.lags.update({"head": 0.08, "neck": 0.05, "spine_02": 0.03})
    c.tail_seg_lag = 0.05
    # ears: pinned back on the take-off, flop forward into the landing squash
    for s_, sg in (("L", 1), ("R", -1)):
        EK = []
        for b in range(8):
            big = b % 2 == 0
            g = 1.0 if big else 0.6
            EK += [(b + 0.06, (28 * g, 14 * sg * g, 0), "hit"), (b + 0.45, (-6, 0, 0), "fast"), (b + 0.62, (-34 * g, -12 * sg * g, 0), "ease")]
        c.key(f"ear_01.{s_}", EK)
        c.key(f"ear_02.{s_}", [(t, (v[0] * 0.6, 0, 0), m) for t, v, m in EK])
    nose = nose_twitches(c, 8, every=2.0, at=0.75)
    blink(c, 3.75)
    finish_face(c, nose=nose)
    meta(c, accents=[1, 3, 5, 7], downbeat=[0, 4], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"])  # big-hop landings (hop off b even, land b+1)
    return c


# ---------------------------------------------------------------------------------
# rear_up_hit: one rear-up on the beat (index 1). Crouch-and-tuck anticipation, POP up onto
# the haunches with paws flung open and ears up (overshoot, settle), hold, drop back to all
# fours landing on beat 4 (index 3). Per-rat offsets of 1/2 beat make a ripple down a line.
# ---------------------------------------------------------------------------------
def clip_rear_up_hit():
    c = new("rear_up_hit", 4, kind="accent")
    Q, R = quad(), rear()
    hold(c, Q)
    tuck = dict(Q)
    tuck.update({"hips.loc": (0, 0.002, -0.0075), "hips": (10, 0, 0), "chest": (6, 0, 0), "neck": (6, 0, 0), "head": (24, 0, 0),
                 "ear_01.L": (14, 12, 0), "ear_01.R": (14, -12, 0), "tail6": (-10, 0, 6, 0, 20, 0)})
    pop = dict(R)
    pop.update({"hips": (-58, 0, 0), "spine_02": (4, 0, 0), "chest": (20, 0, 0), "head": (20, 0, 0), "neck": (18, 0, 0), "hips.loc": add(R["hips.loc"], (0, -0.001, 0.0015)),  # the hit is the highest point; rump stays low, back curled (a rat sit-up, not a person standing)
                "pawc.L": PAWC_CHIN, "pawc.R": MX(PAWC_CHIN), "pawh.L": (-100, 0, -20), "pawh.R": ME((-100, 0, -20)),
                "curl.L": CURL_OPEN, "curl.R": CURL_OPEN, "ear_01.L": (-22, -10, 0), "ear_01.R": (-22, 10, 0), "ear_02.L": (-10, 0, 0), "ear_02.R": (-10, 0, 0),
                "whiskers.L": (-14, 0, 16), "whiskers.R": (-14, 0, -16), "tail6": (18, 30, 36, 50, 50, 80),  # tail whips up and round on the hit
                "foot.L": (0.001, -0.004, 0, 8, 16, 0), "foot.R": (-0.001, -0.004, 0, -8, 16, 0)})
    settle = dict(R)
    settle.update({"pawc.L": add(PAWC_CHIN, (0, 0, -0.004)), "pawc.R": MX(add(PAWC_CHIN, (0, 0, -0.004))), "pawh.L": (-90, 0, -20), "pawh.R": ME((-90, 0, -20)),
                   "curl.L": (10, 14, 18, 22), "curl.R": (10, 14, 18, 22), "ear_01.L": (-10, -4, 0), "ear_01.R": (-10, 4, 0), "tail6": (0, 0, 20, 0, 40, 0)})
    land = dict(Q)
    land.update({"hips.loc": (0, -0.002, -0.0100), "hips": (8, 0, 0), "chest": (8, 0, 0), "head": (28, 0, 0),  # a clear nod-and-squash hit on 4 "ear_01.L": (24, 18, 0), "ear_01.R": (24, -18, 0),
                 "ear_02.L": (20, 6, 0), "ear_02.R": (20, -6, 0), "tail6": (-6, 0, 10, 0, 26, 0)})
    over = dict(pop, **{"hips": (-64, 0, 0), "hips.loc": add(pop["hips.loc"], (0, 0, 0.0025)), "head": (14, 0, 0),
                        "ear_01.L": (-34, -14, 0), "ear_01.R": (-34, 14, 0), "foot.L": (0.001, -0.004, 0, 8, 26, 0), "foot.R": (-0.001, -0.004, 0, -8, 26, 0)})
    c.poses([(0, Q, "ease"), (0.55, tuck, "ease"), (0.78, {"hips.loc": (0, 0.001, -0.0095)}, "ease"), (1.0, pop, "hit"), (1.12, over, "ease"), (1.3, dict(settle, **{"hips.loc": add(settle["hips.loc"], (0, 0, -0.003))}), "ease"), (1.55, settle, "ease"),
             (1.9, {"head": add(settle["head"], (-6, 16, 14)), "spine_02": (-4, 0, 0), "ear_01.L": (-24, -12, 0), "ear_01.R": (2, 4, 0)}, "ease"),  # curious head tilt in the hold
             (2.15, {"head": settle["head"], "spine_02": settle.get("spine_02", (0, 0, 0)), "ear_01.L": (-10, -4, 0), "ear_01.R": (-10, 4, 0)}, "ease"),
             (2.3, dict(settle, **{"hips.loc": add(R["hips.loc"], (0, -0.002, -0.0145))}), "ease"), (2.55, {"hips": (-50, 0, 0)}, "fast"), (3.0, land, "hit"), (3.4, Q, "ease")])
    # paws come down before the body lands
    c.poses([(2.55, {"pawr.L": 1.0, "pawr.R": 1.0}, "ease"), (2.85, {"pawr.L": 0.0, "pawr.R": 0.0, "paw.L": (0, -0.012, 0.004, 0, 14), "paw.R": (0, -0.012, 0.004, 0, 14)}, "fast"),  # pounce: paws reach out
             (3.0, {"paw.L": (0, 0, 0, 0, 0), "paw.R": (0, 0, 0, 0, 0)}, "hit"), (0.8, {"pawr.L": 0.0, "pawr.R": 0.0}, "ease"), (1.0, {"pawr.L": 1.0, "pawr.R": 1.0}, "fast")])
    c.lags.update({"head": 0.06, "neck": 0.04})
    c.tail_seg_lag = 0.045
    c.springs["ears"] = 1.2
    blink(c, 0.6, 0.12)
    finish_face(c, mouth=[(0, 0.0, "ease"), (0.9, 0.0, "ease"), (1.0, 0.5, "hit"), (1.4, 0.15, "ease"), (2.4, 0.0, "ease")],
                nose=[(0, 0.0, "ease"), (1.0, 1.0, "hit"), (1.12, 0.2, "ease"), (1.24, 0.9, "hit"), (1.5, 0.0, "ease")])
    meta(c, accents=[1, 3], downbeat=[1], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"],
         peak=1.0, ripple_offset=0.5, unison=True)
    return c


# ---------------------------------------------------------------------------------
# tail_swish: all-fours sway. Weight rolls side to side over two beats, the rump leads, the
# tail sweeps big lazy arcs against it with the tip trailing; head counters and nods.
# ---------------------------------------------------------------------------------
def clip_tail_swish():
    c = new("tail_swish", 8)
    Q = quad()
    hold(c, Q)
    HZ, HP, CH, HD, TL, PL, PR = [], [], [], [], [], [], []
    for b in range(8):
        sd = 1 if (b // 2) % 2 == 0 else -1
        big = b % 2 == 0
        HZ += [(b, (0.0090 * sd, 0.0, -0.0080 if big else -0.0060), "hit"), (b + 0.55, (0.0100 * sd, 0.0, -0.0005), "ease")]
        HP += [(b, (3, -16 * sd, 22 * sd), "hit"), (b + 0.55, (0, -12 * sd, 24 * sd), "ease")]
        CH += [(b, (2, 6 * sd, -18 * sd), "auto"), (b + 0.6, (0, 5 * sd, -20 * sd), "ease")]  # shoulders counter the hips
        HD += [(b, (18 if big else 13, 10 * sd, -10 * sd), "hit"), (b + 0.6, (-12, 6 * sd, -6 * sd), "ease")]
    for b in (0, 2, 4, 6):
        sd = 1 if (b // 2) % 2 == 0 else -1
        # tail lifted off the floor in a wide visible arc; the tip lags the base ~1/4 beat (tail_seg_lag)
        TL += [(b + 0.125, (18, -55 * sd, 20, -70 * sd, 24, -85 * sd), "hit"), (b + 0.45, (20, -50 * sd, 22, -64 * sd, 26, -78 * sd), "ease"), (b + 1.125, (22, -6 * sd, 24, -4 * sd, 28, 24 * sd), "auto")]
    c.key("hips.loc", HZ)
    c.key("hips", HP)
    c.key("chest", CH)
    c.key("head", HD)
    c.key("tail6", TL)
    c.tail_seg_lag = 0.08
    c.tail_follow = 0.6
    c.lags.update({"chest": 0.06, "head": 0.12, "hips": 0.06})
    # paws and feet stay planted; a little paw pat on the backbeat (front paw lifts and taps)
    c.key("paw.L", [(0, (0, 0, 0, 0, 0)), (1.6, (0, 0, 0, 0, 0), "ease"), (1.8, (0, -0.002, 0.004, 0, 20), "fast"), (2.0, (0, 0, 0, 0, 0), "hit"), (5.6, (0, 0, 0, 0, 0)), (5.8, (0, -0.002, 0.004, 0, 20), "fast"), (6.0, (0, 0, 0, 0, 0), "hit")])
    c.key("paw.R", [(0, (0, 0, 0, 0, 0)), (3.6, (0, 0, 0, 0, 0), "ease"), (3.8, (0, -0.002, 0.004, 0, 20), "fast"), (4.0, (0, 0, 0, 0, 0), "hit"), (7.6, (0, 0, 0, 0, 0)), (7.8, (0, -0.002, 0.004, 0, 20), "fast"), (0.0, (0, 0, 0, 0, 0), "hit")])
    ears_flop(c, 8, 0.8)
    nose = nose_twitches(c, 8, every=4.0, at=1.5)
    blink(c, 2.6)
    blink(c, 6.9)
    finish_face(c, nose=nose)
    meta(c, accents=list(range(8)), downbeat=[0, 4], energy="low", space=0.07, personality=["polite", "shy", "sleepy", "bold"])
    return c


CLIPS = [clip_rear_base, clip_hop_bounce, clip_rear_up_hit, clip_tail_swish]
