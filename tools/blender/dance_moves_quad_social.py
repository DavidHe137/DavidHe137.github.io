"""Quadruped social / travel / pantomime moves: scurry, conga_scurry, nose_boop_a/_b,
watch_cheer, sig_stir, sig_chop, sig_scrub. Keys in beats at 123 BPM (axes: see
dance_moves_quad.py)."""

import math
from mathutils import Vector
from anim_lib import Curve
from dance_moves_lib import MX, ME, MF, add, lerp, RIG
from dance_moves_quad import (new, hold, quad, rear, blink, finish_face, nose_twitches, ears_flop, meta,
                              CURL_PAW, CURL_HOLD, CURL_OPEN, PAWC_L, PAWH_L)

LIMBS = ("paw.L", "paw.R", "foot.L", "foot.R")
TROT = {"paw.L": 0.0, "foot.R": 0.0, "paw.R": 0.5, "foot.L": 0.5}  # diagonal pairs


def gait(beats, cycle, phase, duty, v, lift, paw):
    """Keys for one limb. Planted: slides back (+y) at exactly v m/beat so the root's travel
    keeps it still in the world. Swing: lifts, rolls and reaches forward to the next plant."""
    keys = []
    tp = duty * cycle
    sw = cycle - tp
    yl, yo = -v * tp / 2, v * tp / 2
    n = int(round(beats / cycle))
    for k in range(n):
        t0 = (k + phase) * cycle
        if paw:
            P = lambda y, z, roll: (0, y, z, 0, roll)
        else:
            P = lambda y, z, roll: (0, y, z, 0, roll, -roll * 0.4)
        keys += [(t0, P(yl, 0, 0), "lin"), (t0 + tp, P(yo, 0, 0), "lin"),
                 (t0 + tp + sw * 0.3, P(yo * 0.4, lift * 0.85, 26), "fast"),
                 (t0 + tp + sw * 0.62, P(yl * 0.5, lift, 8), "ease"),
                 (t0 + cycle - sw * 0.08, P(yl * 1.02, lift * 0.12, -6), "fast")]
    return [(t % beats, v_, m) for t, v_, m in keys]


def apply_gait(c, beats, cycle, duty, v, lift, phases=TROT):
    for ch in LIMBS:
        c.key(ch, gait(beats, cycle, phases[ch], duty, v, lift, ch.startswith("paw")))


# ---------------------------------------------------------------------------------
# scurry: the generic all-fours trot (make-way / travel). In place; meta.travel carries it.
# ---------------------------------------------------------------------------------
def clip_scurry():
    beats, cycle = 4, 0.5
    v = 0.05  # m per beat
    c = new("scurry", beats, kind="travel")
    Q = quad()
    hold(c, Q)
    apply_gait(c, beats, cycle, 0.55, v, 0.007)
    HZ, HP, HD = [], [], []
    for k in range(int(beats / cycle) * 2):
        t = k * cycle / 2
        HZ += [(t, (0, 0, -0.0042), "hit"), (t + cycle / 4, (0, 0, -0.0012), "ease")]
        sd = 1 if k % 2 == 0 else -1
        HP += [(t, (2, 3 * sd, 4 * sd), "auto")]
        HD += [(t, (-2, -2 * sd, -3 * sd), "auto")]
    c.key("hips.loc", HZ)
    c.key("hips", HP)
    c.key("head", HD)
    c.poses([(0, {"spine_02": (3, 0, 0), "chest": (2, 0, 0), "neck": (-2, 0, 0), "ear_01.L": (-14, -10, 0), "ear_01.R": (-14, 10, 0)})])
    c.key("tail6", [(0, (2, 6, 10, 10, 20, 20), "auto"), (1, (2, -6, 10, -10, 20, -20), "auto"), (2, (2, 6, 10, 10, 20, 20), "auto"), (3, (2, -6, 10, -10, 20, -20), "auto")])
    c.tail_seg_lag = 0.06
    blink(c, 2.5)
    finish_face(c, nose=[(0, 0.3, "ease"), (1, 0.6, "ease"), (2, 0.3, "ease"), (3, 0.6, "ease")])
    meta(c, accents=[0, 1, 2, 3], downbeat=[0], energy="mid", space=0.06, personality=["polite", "shy", "bold", "wild", "sleepy"],
         travel=[0.0, v * beats], stride_cycle_beats=cycle)
    return c


# ---------------------------------------------------------------------------------
# conga_scurry: nose-to-tail line. Step-step-step (a diagonal pair on each beat), then a
# little hop on the 4 with the tail flicking; head low, following the tail ahead.
# ---------------------------------------------------------------------------------
CONGA_SPACING = 0.128  # nose-to-nose spacing in the line (body 0.105 + a nose gap)


def clip_conga_scurry():
    beats, cycle = 8, 2.0
    v = 0.028
    c = new("conga_scurry", beats, kind="travel")
    Q = quad()
    hold(c, Q)
    apply_gait(c, beats, cycle, 0.62, v, 0.006, phases={"paw.L": 0.0, "foot.R": 0.0, "paw.R": 0.5, "foot.L": 0.5})
    # hop on the 4 (index 3 and 7): every limb leaves the ground, land on the beat
    hopz = Curve([(0, 0.0, "ease"), (2.45, 0.0, "ease"), (2.75, 0.010, "ease"), (3.0, 0.0, "hit"), (6.45, 0.0, "ease"), (6.75, 0.010, "ease"), (7.0, 0.0, "hit")], beats)
    for ch in LIMBS:
        f0 = c.ch[ch]
        roll = 4 if ch.startswith("paw") else 3
        c.ch[ch] = (lambda f0, roll: lambda t: tuple(a + b for a, b in zip(f0(t), (0, 0, hopz(t), 0, 20 * hopz(t) / 0.010) + ((0,) if len(f0(t)) == 6 else ()))))(f0, roll)
    HZ, HP, TL = [], [], []
    for b in range(8):
        hop = b in (3, 7)
        HZ += [(b, (0, 0, -0.0070 if hop else -0.0045), "hit"), (b + 0.5, (0, 0, -0.0010), "ease")]
        sd = 1 if b % 2 == 0 else -1
        HP += [(b, (4 if hop else 2, 4 * sd, 6 * sd), "hit"), (b + 0.5, (0, 2 * sd, 3 * sd), "ease")]
    for t in (2.75, 6.75):
        HZ += [(t, (0, 0, 0.0085), "ease")]
        HP += [(t, (-6, 0, 0), "ease")]
    TL = [(0, (6, 10, 14, 16, 30, 20), "auto"), (2, (6, -10, 14, -16, 30, -20), "auto"), (2.75, (36, 0, 30, 0, 60, 0), "ease"), (3, (10, 24, 20, 40, 40, 70), "hit"),
          (4, (6, 10, 14, 16, 30, 20), "auto"), (6, (6, -10, 14, -16, 30, -20), "auto"), (6.75, (36, 0, 30, 0, 60, 0), "ease"), (7, (10, -24, 20, -40, 40, -70), "hit")]
    c.key("hips.loc", HZ)
    c.key("hips", HP)
    c.key("tail6", TL)
    c.tail_seg_lag = 0.05
    c.poses([(0, {"neck": (4, 0, 0), "head": (8, 0, 0)}), (2.75, {"head": (-10, 0, 0)}, "ease"), (3, {"head": (14, 0, 0)}, "hit"), (3.6, {"head": (8, 0, 0)}, "ease"),
             (6.75, {"head": (-10, 0, 0)}, "ease"), (7, {"head": (14, 0, 0)}, "hit"), (7.6, {"head": (8, 0, 0)}, "ease")])
    ears_flop(c, 8, 0.9, at=0.3)
    blink(c, 1.5)
    blink(c, 5.5)
    finish_face(c, nose=[(0, 0.0, "ease"), (2.8, 0.0, "ease"), (3.0, 1.0, "hit"), (3.3, 0.0, "ease"), (6.8, 0.0, "ease"), (7.0, 1.0, "hit"), (7.3, 0.0, "ease")])
    meta(c, accents=[0, 1, 2, 3, 4, 5, 6, 7], downbeat=[0, 4], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"],
         travel=[0.0, v * beats], line_spacing=CONGA_SPACING, hop_beats=[3, 7])
    return c


# ---------------------------------------------------------------------------------
# nose_boop: two rats face to face. Bob and sniff toward each other, crouch on the "and"
# of 3, both rear up and lean in so the noses BOOP on the downbeat (beat 5 = index 4), a
# little nuzzle, drop to all fours and bounce. B is A mirrored, standing facing A.
# ---------------------------------------------------------------------------------
HOPIN = 0.026  # each rat hops this far in to boop (and back out on the drop)


def _boop(name, mirror, partner):
    c = new(name, 8, kind="partner_a" if mirror > 0 else "partner_b")
    Q, R = quad(), rear()
    hold(c, Q)
    sniff = dict(Q, **{"neck": (6, 0, 0), "head": (6, 4 * mirror, 6 * mirror), "hips.loc": (0, -0.002, -0.004), "chest": (4, 0, 0)})
    tuck = dict(Q, **{"hips.loc": (0, 0.0, -0.0075), "hips": (6, 0, 0), "head": (16, 0, 0), "ear_01.L": (14, 12, 0), "ear_01.R": (14, -12, 0)})
    boop = dict(R, **{"hips": (-44, 0, 0), "spine_01": (-4, 0, 0), "spine_02": (-2, 0, 0), "neck": (16, 0, 0), "head": (22, 6 * mirror, 8 * mirror),
                      "hips.loc": (0, -0.004 - HOPIN, -0.009), "pawc.L": (0.010, -0.012, 0.004), "pawc.R": MX((0.010, -0.012, 0.004)), "pawh.L": (-60, 0, -30), "pawh.R": ME((-60, 0, -30)),
                      "curl.L": (20, 24, 28, 32), "curl.R": (20, 24, 28, 32), "ear_01.L": (-20, -8, 0), "ear_01.R": (-20, 8, 0), "tail6": (20, 0, 30, 0, 60, 0),
                      "foot.L": (0.001, -0.006 - HOPIN, 0, 8, 22, 0), "foot.R": (-0.001, -0.006 - HOPIN, 0, -8, 22, 0)})
    nuzzle = dict(boop, **{"head": (20, -10 * mirror, -10 * mirror), "hips.loc": (0, -0.004 - HOPIN, -0.0095), "ear_01.L": (6, 10, 0), "ear_01.R": (6, -10, 0)})
    land = dict(Q, **{"hips.loc": (0, 0, -0.0075), "hips": (5, 0, 0), "head": (16, 0, 0), "ear_01.L": (22, 18, 0), "ear_01.R": (22, -18, 0)})
    c.poses([(0, Q, "ease"), (0.5, sniff, "ease"), (1, Q, "hit"), (1.5, sniff, "ease"), (2, Q, "hit"), (2.5, sniff, "ease"), (3, Q, "hit"),
             (3.5, tuck, "ease"), (3.75, {"hips.loc": (0, 0.0, -0.008)}, "ease"), (4, boop, "hit"), (4.5, nuzzle, "ease"), (5.25, boop, "ease"),
             (5.7, {"hips": (-34, 0, 0)}, "fast"), (6, land, "hit"), (6.5, dict(Q, **{"hips.loc": (0, 0, 0.004)}), "ease"), (7, land, "hit"), (7.5, Q, "ease")])
    c.poses([(3.78, {"foot.L": (0.001, -0.004, 0.0, 4, 30, 0), "foot.R": (-0.001, -0.004, 0.0, -4, 30, 0)}, "ease"),
             (3.9, {"foot.L": (0.001, -0.004 - HOPIN * 0.6, 0.008, 6, 14, 0), "foot.R": (-0.001, -0.004 - HOPIN * 0.6, 0.008, -6, 14, 0)}, "fast"),
             (5.8, {"foot.L": (0.001, -0.006 - HOPIN * 0.4, 0.007, 6, 10, 0), "foot.R": (-0.001, -0.006 - HOPIN * 0.4, 0.007, -6, 10, 0)}, "fast"),
             (6.0, {"foot.L": (0, 0, 0, 0, 0, 0), "foot.R": (0, 0, 0, 0, 0, 0)}, "hit")])
    c.poses([(3.85, {"pawr.L": 0.0, "pawr.R": 0.0}, "ease"), (4.0, {"pawr.L": 1.0, "pawr.R": 1.0}, "fast"), (5.55, {"pawr.L": 1.0, "pawr.R": 1.0}, "ease"),
             (5.9, {"pawr.L": 0.0, "pawr.R": 0.0, "paw.L": (0, -0.004, 0.003, 0, 10), "paw.R": (0, -0.004, 0.003, 0, 10)}, "fast"),
             (6.0, {"paw.L": (0, 0, 0, 0, 0), "paw.R": (0, 0, 0, 0, 0)}, "hit"), (6.4, {"paw.L": (0, 0, 0.006, 0, 20), "paw.R": (0, 0, 0.006, 0, 20)}, "ease"), (7.0, {"paw.L": (0, 0, 0, 0, 0), "paw.R": (0, 0, 0, 0, 0)}, "hit")])
    c.lags.update({"head": 0.06, "neck": 0.04})
    c.tail_seg_lag = 0.05
    c.springs["ears"] = 1.2
    blink(c, 4.2, 0.2)
    finish_face(c, mouth=[(0, 0.0, "ease"), (4.4, 0.0, "ease"), (4.6, 0.3, "ease"), (5.2, 0.0, "ease")],
                nose=[(0, 0.0, "ease"), (0.5, 0.8, "hit"), (0.7, 0.0, "ease"), (1.5, 0.8, "hit"), (1.7, 0.0, "ease"), (2.5, 0.8, "hit"), (2.7, 0.0, "ease"),
                      (3.9, 0.0, "ease"), (4.0, 1.0, "hit"), (4.15, 0.3, "ease"), (4.3, 1.0, "hit"), (4.7, 0.0, "ease")])
    c.events += [(4, "boop", {})]

    def meta_fn(clip):  # measure the reared nose so the partner offset makes the noses touch
        p = clip._poses[int(round(4 * 15))]
        Dc, P = p.fk()
        nose = P["nose"] + Dc["nose"] @ (clip._rest.tail("nose") - clip._rest.head("nose"))
        d = round(2 * (-nose.y) - 0.007, 4)  # Blender -Y is the rat's forward (three.js +Z)
        clip.meta["partner_offset"] = {"pos": [0.0, d], "yaw": math.pi, "frame": "three.js rat-local, +z forward; partner faces back toward this rat"}
        clip.meta["boop_nose_height"] = round(nose.z, 4)

    c.meta_fn = meta_fn
    meta(c, accents=[0, 1, 2, 3, 4, 6, 7], downbeat=[4], energy="mid", space=0.07, personality=["polite", "shy", "bold", "wild", "sleepy"], partner=partner)
    return c


def clip_nose_boop_a():
    return _boop("nose_boop_a", 1, "dance_nose_boop_b")


def clip_nose_boop_b():
    return _boop("nose_boop_b", -1, "dance_nose_boop_a")


# ---------------------------------------------------------------------------------
# reared helpers: bounce on the haunches, paws moving in front of the chest
# ---------------------------------------------------------------------------------
def reared_bounce(c, beats, depth=0.0026, sway=0.0, deep_every=2):
    R = rear()
    HZ, HP = [], []
    for b in range(beats):
        sd = 1 if (b // 2) % 2 == 0 else -1
        dz = depth * (1.3 if b % deep_every == 0 else 1.0)
        HZ += [(b, add(R["hips.loc"], (sway * sd, 0, -dz)), "hit"), (b + 0.5, add(R["hips.loc"], (sway * sd * 1.1, 0, dz * 0.3)), "ease")]
        HP += [(b, add(R["hips"], (2, 3 * sd if sway else 0, 4 * sd if sway else 0)), "hit"), (b + 0.5, add(R["hips"], (-2, 0, 0)), "ease")]
    c.key("hips.loc", HZ)
    c.key("hips", HP)


def paws_path(c, fn_L, fn_R=None, hand_L=None, hand_R=None):
    c.fn("pawc.L", fn_L)
    c.fn("pawc.R", fn_R or (lambda t: MX(fn_L(t))))
    if hand_L:
        c.fn("pawh.L", hand_L)
        c.fn("pawh.R", hand_R or (lambda t: ME(hand_L(t))))


def clip_watch_cheer():
    c = new("watch_cheer", 8, kind="social")
    R = rear()
    hold(c, R)
    reared_bounce(c, 8, depth=0.0032)
    up, dn = (0.005, -0.016, 0.014), (0.005, -0.017, -0.002)
    PL = []
    for b in range(8):
        PL += [(b, dn, "hit"), (b + 0.5, up, "ease")] if b % 2 else [(b, up, "hit"), (b + 0.5, dn, "ease")]
    c.key("pawc.L", PL)
    c.key("pawc.R", [(t, MX(v), m) for t, v, m in PL])
    c.poses([(0, {"pawh.L": (-80, 0, -20), "pawh.R": ME((-80, 0, -20)), "curl.L": CURL_HOLD, "curl.R": CURL_HOLD})])
    c.key("head", [(b, add(R["head"], (6 if b % 2 == 0 else -4, 4 if (b // 2) % 2 == 0 else -4, 0)), "hit") for b in range(8)])
    ears_flop(c, 8, 0.6)
    c.key("tail6", [(0, (-30, 20, 10, 50, 10, 70), "auto"), (2, (-30, 30, 10, 60, 14, 90), "auto"), (4, (-30, 20, 10, 50, 10, 70), "auto"), (6, (-30, 30, 10, 60, 14, 90), "auto")])
    blink(c, 3.4)
    finish_face(c, mouth=[(0, 0.2, "ease"), (1, 0.4, "hit"), (2, 0.15, "ease"), (3, 0.4, "hit"), (4, 0.2, "ease"), (5, 0.4, "hit"), (6, 0.15, "ease"), (7, 0.4, "hit")],
                nose=[(0, 0.2, "ease"), (2, 0.7, "hit"), (2.4, 0.1, "ease"), (6, 0.7, "hit"), (6.4, 0.1, "ease")])
    meta(c, accents=list(range(8)), downbeat=[0, 4], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"], look="soloist")
    return c


def clip_sig_stir():
    c = new("sig_stir", 8, kind="signature")
    R = rear()
    hold(c, R)
    reared_bounce(c, 8, depth=0.002, sway=0.0015)

    def stir(t, side):
        a = 2 * math.pi * (t / 2.0 + 0.06 * math.sin(math.pi * t))  # a turn every 2 beats, leaning into the beat
        return (0.0045 * side + 0.007 * math.cos(a), -0.018 + 0.006 * math.sin(a), -0.008)
    paws_path(c, lambda t: stir(t, 1), lambda t: stir(t, -1))
    c.poses([(0, {"pawh.L": (-60, 0, -40), "pawh.R": ME((-60, 0, -40)), "curl.L": CURL_HOLD, "curl.R": CURL_HOLD})])
    c.fn("chest", lambda t: (2, 4 * math.cos(math.pi * t), 6 * math.sin(math.pi * t)))
    c.fn("head", lambda t: add(rear()["head"], (8, -3 * math.cos(math.pi * t), -6 * math.sin(math.pi * t))))
    c.lags.update({"chest": 0.08, "head": 0.16})
    ears_flop(c, 8, 0.5)
    blink(c, 2.6)
    blink(c, 6.4)
    finish_face(c, nose=nose_twitches(c, 8, every=4, at=1.5, amt=0.6))
    meta(c, accents=[0, 2, 4, 6], downbeat=[0, 4], energy="low", space=0.05, personality=["polite", "shy", "bold", "sleepy"], job="chef")
    return c


def clip_sig_chop():
    c = new("sig_chop", 8, kind="signature")
    R = rear()
    hold(c, R)
    reared_bounce(c, 8, depth=0.003)
    hi, lo = (0.0045, -0.015, 0.016), (0.0045, -0.022, -0.012)
    PL = []
    for b in range(8):
        PL += [(b, lo, "hit"), (b + 0.12, add(lo, (0, 0, 0.003)), "ease"), (b + 0.6, hi, "ease")]
    c.key("pawc.L", PL)
    c.key("pawc.R", [(t, MX(v), m) for t, v, m in PL])
    c.key("pawh.L", [(b, (-30, 0, -14), "hit") for b in range(8)] + [(b + 0.6, (-80, 0, -14), "ease") for b in range(8)])
    c.key("pawh.R", [(b, ME((-30, 0, -14)), "hit") for b in range(8)] + [(b + 0.6, ME((-80, 0, -14)), "ease") for b in range(8)])
    c.poses([(0, {"curl.L": CURL_HOLD, "curl.R": CURL_HOLD})])
    c.key("chest", [(b, (8, 0, 0), "hit") for b in range(8)] + [(b + 0.6, (-6, 0, 0), "ease") for b in range(8)])
    c.key("head", [(b, add(R["head"], (12, 0, 0)), "hit") for b in range(8)] + [(b + 0.6, add(R["head"], (-4, 0, 0)), "ease") for b in range(8)])
    c.lags.update({"chest": 0.04, "head": 0.08})
    ears_flop(c, 8, 0.8, at=0.25)
    blink(c, 3.5)
    finish_face(c, nose=nose_twitches(c, 8, every=2, at=0.4, amt=0.5))
    meta(c, accents=list(range(8)), downbeat=[0, 4], energy="mid", space=0.05, personality=["bold", "polite", "wild"], job="chopper")
    return c


def clip_sig_scrub():
    c = new("sig_scrub", 8, kind="signature")
    R = rear()
    hold(c, R)
    reared_bounce(c, 8, depth=0.002, sway=0.002)
    PL = []
    for i in range(16):
        t = i * 0.5
        sd = 1 if i % 2 == 0 else -1
        PL += [(t, (0.0045 + 0.007 * sd, -0.019, -0.006 - 0.002 * (i % 4 == 0)), "fast")]
    c.key("pawc.L", PL)
    c.key("pawc.R", [(t, (v[0] - 0.009, v[1], v[2]), m) for t, v, m in PL])
    c.poses([(0, {"pawh.L": (-20, 0, -30), "pawh.R": ME((-20, 0, -30)), "curl.L": (30, 34, 38, 42), "curl.R": (30, 34, 38, 42)})])
    c.key("chest", [(i * 0.5, (4, 3 * (1 if i % 2 == 0 else -1), 8 * (1 if i % 2 == 0 else -1)), "fast") for i in range(16)])
    c.key("head", [(b, add(R["head"], (10, 6 if (b // 2) % 2 == 0 else -6, 0)), "hit") for b in range(8)])
    c.lags.update({"chest": 0.05, "head": 0.1})
    c.key("tail6", [(0, (-30, 30, 10, 60, 10, 90), "auto"), (1, (-30, -30, 10, -60, 10, -90), "auto"), (2, (-30, 30, 10, 60, 10, 90), "auto"), (3, (-30, -30, 10, -60, 10, -90), "auto"),
                    (4, (-30, 30, 10, 60, 10, 90), "auto"), (5, (-30, -30, 10, -60, 10, -90), "auto"), (6, (-30, 30, 10, 60, 10, 90), "auto"), (7, (-30, -30, 10, -60, 10, -90), "auto")])
    c.tail_seg_lag = 0.06
    ears_flop(c, 8, 0.7, every=0.5, at=0.25)
    blink(c, 1.4)
    blink(c, 5.6)
    finish_face(c)
    meta(c, accents=[b * 0.5 for b in range(16)], downbeat=[0, 4], energy="mid", space=0.05, personality=["polite", "bold", "wild"], job="porter")
    return c


CLIPS = [clip_scurry, clip_conga_scurry, clip_nose_boop_a, clip_nose_boop_b, clip_watch_cheer, clip_sig_stir, clip_sig_chop, clip_sig_scrub]
