"""Quadruped accents, grooves and specials: butt_wiggle, ear_flop, spin, tail_twirl,
rear_paw_roll, rear_paw_wave, groom_shimmy, wake_up_join, shake_off, drop_to_groove,
groove_to_idle, bow_tableau, solo_spotlight. Keys in beats at 123 BPM (axes: see
dance_moves_quad.py)."""

import math
from mathutils import Vector, Quaternion
from anim_lib import Curve
from dance_moves_lib import MX, ME, MF, add, lerp, apply_spin, _dir, TAIL_ARC
from dance_moves_quad import (new, hold, quad, rear, blink, finish_face, nose_twitches, ears_flop, meta,
                              CURL_PAW, CURL_HOLD, CURL_OPEN, PAWC_L, PAWH_L, PAWC_CHIN, PAWC_UP)
from dance_moves_quad_social import reared_bounce, paws_path

Z0 = (0, 0, 0, 0, 0)
F0 = (0, 0, 0, 0, 0, 0)


class KB:
    """Key builder: kb.at(beat, {channel: value}, mode) ... kb.apply(clip)."""

    def __init__(self):
        self.k = {}

    def at(self, t, d, mode="auto"):
        for ch, v in d.items():
            m = mode
            if isinstance(v, tuple) and len(v) == 2 and isinstance(v[1], str):
                v, m = v
            self.k.setdefault(ch, []).append((t, v, m))
        return self

    def apply(self, c):
        for ch, keys in self.k.items():
            c.poses([(t, {ch: (v, m)}) for t, v, m in keys])


def hop(kb, b, h=0.010, tw=0.0, travel=(0.0, 0.0)):
    """One all-fours hop: squash on b, push off (body level, all four limbs leave together)
    at b+0.45, apex b+0.72 with the paws and feet tucked, reach down, land on b+1 front first."""
    push, apex, pre, land = b + 0.45, b + 0.72, b + 0.94, b + 1.0
    kb.at(b + 0.3, {"hips.loc": ((0, 0, -0.0085), "ease")})
    kb.at(push, {"hips.loc": ((0, 0, -0.0005), "fast"), "hips": ((-2, 0, tw), "fast"), "head": ((-6, 0, -tw * 0.6), "fast")})
    kb.at(apex, {"hips.loc": ((travel[0] * 0.5, -travel[1] * 0.5, h), "ease"), "hips": ((-1, 0, tw), "ease"), "head": ((-12, 0, -tw * 0.6), "ease")})
    kb.at(pre, {"hips": ((4, 0, tw * 0.3), "auto")})
    lf = h * 1.05
    for s in ("L", "R"):
        kb.at(push + 0.02, {f"foot.{s}": (add(F0, (0, 0, 0.0008, 0, 26, 0)), "ease")})
        kb.at(apex + 0.02, {f"foot.{s}": (add(F0, (0, 0.002, lf, 0, 18, -14)), "ease")})
        kb.at(pre + 0.02, {f"foot.{s}": (add(F0, (0, 0, 0.0015, 0, -4, 0)), "fast")})
        kb.at(push, {f"paw.{s}": ((0, 0, 0.0015, 0, 12), "ease")})
        kb.at(apex - 0.02, {f"paw.{s}": ((0, 0.004, lf * 1.25, 0, 40), "ease")})
        kb.at(pre - 0.02, {f"paw.{s}": ((0, -0.002, 0.0030, 0, 4), "fast")})
    return land


def landing(kb, t, deep=-0.0075, tw=0.0, extra=None):
    d = {"hips.loc": ((0, 0, deep), "hit"), "hips": ((4, 0, tw * 0.5), "hit"), "head": ((16, 0, -tw * 0.4), "hit"),
         "paw.L": (Z0, "hit"), "paw.R": (Z0, "hit"), "foot.L": (F0, "hit"), "foot.R": (F0, "hit")}
    if extra:
        d.update(extra)
    kb.at(t, d)


# ---------------------------------------------------------------------------------
# butt_wiggle: front end down, rump and tail up, the rump wiggles on the 8ths with a
# bigger shake on each beat; a cheeky look back over the shoulder on 4 and 8.
# ---------------------------------------------------------------------------------
def clip_butt_wiggle():
    c = new("butt_wiggle", 8)
    Q = quad()
    base = dict(Q, **{"hips.loc": (0, 0.0, 0.007), "hips": (22, 0, 0), "spine_01": (6, 0, 0), "spine_02": (4, 0, 0), "chest": (2, 0, 0), "neck": (-26, 0, 0), "head": (-14, 0, 0),
                      "paw.L": (0, -0.017, 0, 0, 0), "paw.R": (0, -0.017, 0, 0, 0), "elbow.L": (0.8, 1, 0.1), "elbow.R": (-0.8, 1, 0.1),
                      "foot.L": (0, 0, 0, 0, 10, 0), "foot.R": (0, 0, 0, 0, 10, 0), "tail6": (40, 0, 20, 0, 40, 0)})
    hold(c, base)
    HP, HZ, TL, HD, NK = [], [], [], [], []
    for i in range(16):
        t = i * 0.5
        sd = 1 if i % 2 == 0 else -1
        beat = i % 2 == 0
        a = 1.0 if beat else 0.6
        # the RUMP swings (hips slide sideways), the front stays put: the hips yaw only by the
        # angle that keeps the chest over the planted paws (atan(0.016 / 0.07) ~ 13 deg), plus a
        # rump roll; the tail counter-swings
        HP.append((t, (22, 30 * sd * a, 19 * sd * a), "hit" if beat else "fast"))
        HZ.append((t, (0.024 * sd * a, 0.0, 0.007 - (0.004 if beat else 0.0025)), "hit" if beat else "fast"))
        TL.append((t, (22, -34 * sd * a, 14, -50 * sd * a, 24, -70 * sd * a), "fast"))
    for b in range(8):
        look = b in (3, 7)
        HD += [(b, (-14, 0, 0) if not look else (-8, 0, 52), "hit" if look else "ease")]
        NK += [(b, (-26, 0, 0) if not look else (-46, 0, 24), "ease")]
    c.key("hips", HP)
    c.key("hips.loc", HZ)
    c.key("tail6", TL)
    c.key("head", HD + [(2.75, (-14, 0, 0), "ease"), (3.75, (-8, 0, 52), "ease"), (6.75, (-14, 0, 0), "ease"), (7.75, (-8, 0, 52), "ease")])
    c.key("neck", NK)
    c.lags.update({"head": 0.1, "neck": 0.08})
    c.tail_seg_lag = 0.06
    c.tail_follow = 0.5
    ears_flop(c, 8, 1.1, every=0.5, at=0.25)
    blink(c, 3.25)
    blink(c, 7.25)
    finish_face(c, nose=[(0, 0.0, "ease"), (2.9, 0.0, "ease"), (3.0, 1.0, "hit"), (3.4, 0.0, "ease"), (6.9, 0.0, "ease"), (7.0, 1.0, "hit"), (7.4, 0.0, "ease")])
    meta(c, accents=[b * 0.5 for b in range(16)], downbeat=[0, 4], energy="mid", space=0.06, personality=["bold", "wild", "shy"])
    return c


# ---------------------------------------------------------------------------------
# ear_flop: head shakes on the beat, ears flap out on the off-beat, a small bounce
# underneath; every second bar the shake travels down through the shoulders.
# ---------------------------------------------------------------------------------
def clip_ear_flop():
    c = new("ear_flop", 8)
    Q = quad()
    hold(c, Q)
    HD, NK, CH, HZ = [], [], [], []
    for b in range(8):
        sd = 1 if b % 2 == 0 else -1
        k = 1.0 if b < 4 else 1.25
        HD += [(b, (8, 26 * sd * k, 24 * sd * k), "hit"), (b + 0.18, (8, 24 * sd * k, 22 * sd * k), "ease"), (b + 0.5, (-6, 3 * sd, 4 * sd), "ease")]  # nose-led tilt
        NK += [(b, (-6, 0, 16 * sd * k), "hit"), (b + 0.5, (-6, 0, 2 * sd), "ease")]
        CH += [(b, (8, -4 * sd, -6 * sd), "hit"), (b + 0.5, (-2, 0, 0), "ease")]
        HZ += [(b, (0, 0, -0.0060), "hit"), (b + 0.5, (0, 0, 0.007 if b in (0, 4) else -0.0005), "ease")]  # little hop after the downbeats
    c.key("head", HD)
    c.key("neck", NK)
    c.key("chest", CH)
    c.key("hips.loc", HZ)
    c.key("shoulder.L", [(b - 0.15, (0, -10, 0), "ease") for b in range(8)] + [(b + 0.1, (0, 0, 0), "ease") for b in range(8)])
    c.key("shoulder.R", [(b - 0.15, (0, 10, 0), "ease") for b in range(8)] + [(b + 0.1, (0, 0, 0), "ease") for b in range(8)])
    c.key("whiskers.L", [(b + 0.5, (-12, 0, 14), "hit") for b in range(8)] + [(b + 0.8, (0, 0, 0), "ease") for b in range(8)])
    c.key("whiskers.R", [(b + 0.5, (-12, 0, -14), "hit") for b in range(8)] + [(b + 0.8, (0, 0, 0), "ease") for b in range(8)])
    c.lags.update({"head": 0.03, "chest": 0.08})
    for s, sg in (("L", 1), ("R", -1)):
        e1, e2 = [], []
        for b in range(8):
            out = (b % 2 == 0) == (s == "L")
            # one ear folds right down beside the cheek, the other pricks up
            e1 += [(b + 0.08, (-10, -10 * sg, 0), "ease"), (b + 0.4, ((40, 100 * sg, 0) if out else (-24, -14 * sg, 0)), "hit")]
            e2 += [(b, (-8, 0, 0), "ease"), (b + 0.5, (40, 22 * sg, 0), "hit")]
        c.key(f"ear_01.{s}", e1)
        c.key(f"ear_02.{s}", e2)
    c.lags.update({"ear_01.L": 0.05, "ear_01.R": 0.08, "ear_02.L": 0.12, "ear_02.R": 0.15})
    c.springs["ears"] = 1.4
    c.key("tail6", [(b, (-2, 14 * (1 if b % 2 == 0 else -1), 14, 24 * (1 if b % 2 == 0 else -1), 30, 30 * (1 if b % 2 == 0 else -1)), "auto") for b in range(8)])
    c.tail_seg_lag = 0.05
    blink(c, 1.0, 0.12)
    blink(c, 5.0, 0.12)
    finish_face(c)
    meta(c, accents=list(range(8)), downbeat=[0, 4], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"])
    return c


# ---------------------------------------------------------------------------------
# spin: crouch, a quick scurrying circle on all fours (one full turn, beats 1.75 -> 3 in
# 1-based counting), land facing front on the beat with the tail whipping round late.
# ---------------------------------------------------------------------------------
def clip_spin():
    c = new("spin", 4, kind="accent")
    Q = quad()
    hold(c, Q)
    kb = KB()
    kb.at(0, {"hips.loc": ((0, 0, -0.0018), "ease"), "hips": ((0, 0, 0), "ease"), "head": ((-4, 0, 0), "ease")})
    kb.at(0.6, {"hips.loc": ((0, 0, -0.0068), "ease"), "hips": ((6, 0, 14), "ease"), "head": ((12, 0, 20), "ease"), "chest": ((4, 0, 10), "ease")})
    kb.at(1.3, {"hips": ((4, 0, 4), "ease"), "head": ((4, 0, -16), "ease"), "chest": ((2, 0, -12), "ease"), "neck": ((-4, 0, -8), "ease")})  # head leads, small neck twist
    kb.at(2.0, {"neck": ((-6, 0, 0), "hit")})
    kb.at(2.0, {"hips.loc": ((0, 0, -0.0085), "hit"), "hips": ((5, 0, 0), "hit"), "head": ((18, 0, 0), "hit"), "chest": ((3, 0, 0), "hit")})
    kb.at(2.4, {"hips.loc": ((0, 0, -0.007), "ease"), "head": ((14, 0, 0), "ease")})
    kb.at(3.0, {"hips.loc": ((0, 0, 0.002), "hit"), "head": ((-8, 6, 10), "hit"), "chest": ((-2, 0, 0), "hit")})
    kb.at(3.4, {"hips.loc": ((0, 0, -0.002), "ease"), "head": ((-4, 0, 0), "ease"), "chest": ((0, 0, 0), "ease")})
    kb.at(3.5, {"hips.loc": ((0, 0, -0.0018), "ease"), "head": ((-4, 0, 0), "ease")})
    # scurrying steps during the turn: paws and feet lift alternately on 16ths
    for s in ("L", "R"):
        kb.at(0, {f"paw.{s}": (Z0, "ease"), f"foot.{s}": (F0, "ease")})
    # stepping round: diagonal pairs lift alternately on 16ths; each limb stays planted in the
    # world while down (apply_spin steps) so nothing skates
    STEPS = {k: [] for k in ("paw.L", "paw.R", "foot.L", "foot.R")}
    for i in range(8):
        t = 0.8 + i * 0.165
        pair = ("paw.L", "foot.R") if i % 2 == 0 else ("paw.R", "foot.L")
        for ch in pair:
            z = (0, 0, 0.006, 0, 18) if ch.startswith("paw") else (0, 0, 0.0035, 0, 12, 0)
            zero = Z0 if ch.startswith("paw") else F0
            kb.at(t - 0.02, {ch: (zero, "ease")})
            kb.at(t + 0.08, {ch: (z, "fast")})
            kb.at(t + 0.2, {ch: (zero, "hit")})
            STEPS[ch].append((t - 0.02, t + 0.2))
    # lean into the turn (turning right: roll the body into the inside, head leads)
    kb.at(0.9, {"spine_01": ((0, -8, 0), "ease"), "chest": ((2, -12, -14), "ease")})
    kb.at(1.8, {"spine_01": ((0, -8, 0), "ease"), "chest": ((2, -10, -12), "ease")})
    kb.at(2.2, {"spine_01": ((0, 3, 0), "ease")})
    kb.apply(c)
    apply_spin(c, [(0, 0, "ease"), (0.6, 16, "ease"), (2.0, -366, "ease"), (2.3, -360, "ease"), (4.0, -360)], steps=STEPS)  # wind-up the other way, fast middle, overshoot-stop on 3
    c.key("tail6", [(0, (-2, 0, 14, 0, 30, 0), "ease"), (0.6, (14, -30, 18, -40, 30, -50), "ease"), (1.4, (24, 50, 26, 80, 30, 100), "ease"), (2.1, (22, 60, 24, 90, 28, 100), "ease"),
                    (2.8, (16, 40, 18, 70, 24, 80), "ease"), (3.0, (24, 20, 20, 30, 40, 40), "hit"), (3.8, (-2, 0, 14, 0, 30, 0), "ease")])
    c.tail_seg_lag = 0.05
    c.tail_follow = 0.9
    c.springs["tail"] = 0.5  # calmer: the authored drag carries the turn
    c.lags.update({"head": 0.05})
    ears_flop(c, 4, 0.8)
    c.springs["ears"] = 1.3
    blink(c, 2.0, 0.12)
    finish_face(c, nose=[(0, 0.0, "ease"), (2.4, 0.0, "ease"), (2.6, 1.0, "hit"), (2.75, 0.2, "ease"), (2.9, 0.9, "hit"), (3.2, 0.0, "ease")])
    meta(c, accents=[2, 3], downbeat=[2], energy="high", space=0.10, personality=["wild", "bold"], turn=0.0)
    return c


# ---------------------------------------------------------------------------------
# tail_twirl: on all fours, the tail lifts and lassos a big circle over the back (two
# turns), flicks on the 4; then the other way. The rump bounces with every turn.
# ---------------------------------------------------------------------------------
def smooth(e0, e1, x):
    u = max(0.0, min(1.0, (x - e0) / (e1 - e0))) if e1 != e0 else float(x >= e1)
    return u * u * (3 - 2 * u)


def clip_tail_twirl():
    c = new("tail_twirl", 8, kind="accent")
    Q = quad()
    hold(c, Q)
    UP, BACK, LEFT = Vector((0, 0, 1)), Vector((0, 1, 0)), Vector((1, 0, 0))

    def rest_dir(s):
        return _dir((-2 + TAIL_ARC[0] + (14 + TAIL_ARC[1]) * s + 30 * max(0, (s - 0.5) / 0.5) ** 2, 0))

    def phi(t):
        if t < 4:
            return -720 * smooth(0.4, 2.9, t)
        return 720 * smooth(4.4, 6.9, t)

    def lasso(s, ph, al):
        A = (UP + BACK * 0.35).normalized()
        e2 = A.cross(LEFT).normalized()
        if s < 0.22:
            return rest_dir(s).lerp(A, smooth(0, 0.22, s)).normalized()
        u = (s - 0.22) / 0.78
        p = math.radians(ph + (100 if ph <= 0 else -100) * u * u)
        a = math.radians(al) * smooth(0, 0.25, u)
        return (A * math.cos(a) + (LEFT * math.cos(p) + e2 * math.sin(p)) * math.sin(a)).normalized()

    def tail_fn(t, s):
        t = t % 8
        w = smooth(0.2, 0.6, t) * (1 - smooth(3.0, 3.6, t)) + smooth(4.2, 4.6, t) * (1 - smooth(7.0, 7.6, t))
        flick = min(1.0, 1.4 * (math.exp(-((t - 3.0) / 0.28) ** 2) + math.exp(-((t - 7.0) / 0.28) ** 2)))
        d = rest_dir(s) * (1 - w) + lasso(s, phi(t), 78) * w
        if flick > 0.01:
            d = d.lerp(_dir((30 + 50 * s * s, (1 if t < 4 else -1) * 90 * s)), flick)
        return d.normalized()

    c.tail_fn = tail_fn
    c.tail_seg_lag = 0.05
    c.tail_follow = 0.5
    c.springs["tail"] = 0.5
    HZ, HP, HD = [], [], []
    for b in range(8):
        flick = b in (3, 7)
        sd = 1 if b % 2 == 0 else -1
        HZ += [(b, (0.002 * sd, 0, -0.0085 if flick else -0.0055), "hit"), (b + 0.5, (0.002 * sd, 0, 0.003 if flick else 0.001), "ease")]
        HP += [(b, (8 if flick else 4, 8 * sd, 12 * sd), "hit"), (b + 0.5, (0, 5 * sd, 8 * sd), "ease")]
        HD += [(b, (12 if flick else 6, -6 * sd, -10 * sd), "hit"), (b + 0.5, (-12, -4 * sd, 20 * sd), "ease")]
    # the hips circle with the lasso (rump rolls round), and the head turns back to watch the tail
    # on the flick
    HP = [(t, v, m) for t, v, m in HP if not (2.4 < t % 4 < 3.6)]
    HD = [(t, v, m) for t, v, m in HD if not (2.4 < t % 4 < 3.6)]
    for o, sd in ((0, 1), (4, -1)):
        HP += [(o + 2.6, (4, 10 * sd, -16 * sd), "ease"), (o + 3.0, (10, 14 * sd, -22 * sd), "hit"), (o + 3.5, (2, 4 * sd, -6 * sd), "ease")]
        HD += [(o + 2.6, (-6, 10 * sd, 40 * sd), "ease"), (o + 3.0, (-10, 16 * sd, 62 * sd), "hit"), (o + 3.5, (0, 6 * sd, 20 * sd), "ease")]
    c.key("neck", [(0, (-6, 0, 0)), (2.6, (-6, 0, 16), "ease"), (3.0, (-8, 0, 28), "hit"), (3.5, (-6, 0, 6), "ease"), (4.2, (-6, 0, 0), "ease"),
                   (6.6, (-6, 0, -16), "ease"), (7.0, (-8, 0, -28), "hit"), (7.5, (-6, 0, -6), "ease")])
    c.key("hips.loc", HZ)
    c.key("hips", HP)
    c.key("head", HD)
    c.lags.update({"head": 0.1})
    ears_flop(c, 8, 0.7)
    blink(c, 3.05, 0.12)
    blink(c, 7.05, 0.12)
    finish_face(c, nose=[(0, 0.0, "ease"), (2.9, 0.0, "ease"), (3.0, 1.0, "hit"), (3.3, 0.0, "ease"), (6.9, 0.0, "ease"), (7.0, 1.0, "hit"), (7.3, 0.0, "ease")])
    meta(c, accents=[3, 7], downbeat=[0, 4], energy="mid", space=0.09, personality=["bold", "wild"])  # the tail flicks
    return c


# ---------------------------------------------------------------------------------
# rear_paw_roll: reared, paws rolling over each other in front of the chest (a turn per
# beat, landing on the beat), sway on the haunches; bar 2 the roll climbs up to the left
# then the right, the body following.
# ---------------------------------------------------------------------------------
def clip_rear_paw_roll():
    c = new("rear_paw_roll", 8)
    R = rear()
    hold(c, R)
    reared_bounce(c, 8, depth=0.003, sway=0.005)
    centre = Curve([(0, (0.0, -0.052, 0.012), "auto"), (4, (0.0, -0.052, 0.012), "auto"), (5, (0.008, -0.054, 0.018), "auto"), (6, (-0.008, -0.054, 0.018), "auto"), (7, (0.0, -0.052, 0.014), "auto")], 8)

    def roll(t, side, off):
        cx, cy, cz = centre(t)
        a = 2 * math.pi * (t + 0.08 * math.sin(2 * math.pi * t) + off) + math.pi / 2  # top of the roll on the beat
        return (cx + side * 0.0055, cy - 0.013 * math.cos(a), cz + 0.015 * math.sin(a))  # big forward wheel: out at the bottom, nose-high at the top
    paws_path(c, lambda t: roll(t, 1, 0.0), lambda t: roll(t, -1, 0.5))
    c.poses([(0, {"pawh.L": (-50, 0, -30), "pawh.R": ME((-50, 0, -30)), "curl.L": CURL_HOLD, "curl.R": CURL_HOLD})])
    c.key("head", [(b, add(R["head"], (14 if b % 2 == 0 else 8, 10 * (1 if (b // 2) % 2 == 0 else -1), 0)), "hit") for b in range(8)] + [(b + 0.5, add(R["head"], (-6, 0, 0)), "ease") for b in range(8)])
    c.key("chest", [(0, (0, 0, 0)), (4.5, (0, 5, 10)), (5, (-4, 12, 16), "hit"), (6, (-4, -12, -16), "hit"), (7, (0, 0, 0))])
    c.lags.update({"head": 0.1, "chest": 0.05})
    ears_flop(c, 8, 0.6)
    for s_, sg in (("L", 1), ("R", -1)):  # ear flick on every beat
        c.key(f"ear_02.{s_}", [(b, (18, 6 * sg, 0), "hit") for b in range(8)] + [(b + 0.3, (0, 0, 0), "ease") for b in range(8)])
    c.key("tail6", [(0, (-30, 20, 10, 50, 10, 60), "auto"), (2, (-30, -20, 10, -50, 10, -60), "auto"), (4, (-30, 20, 10, 50, 10, 60), "auto"), (6, (-30, -20, 10, -50, 10, -60), "auto")])
    c.tail_seg_lag = 0.06
    blink(c, 2.5)
    blink(c, 6.5)
    finish_face(c, nose=nose_twitches(c, 8, every=4, at=3.5))
    meta(c, accents=list(range(8)), downbeat=[0, 4], energy="low", space=0.05, personality=["polite", "shy", "sleepy"])
    return c


# ---------------------------------------------------------------------------------
# rear_paw_wave: reared; on the beat the right paw shoots up and waves side to side three
# times (8ths), the left paw at the chest; ears up. Unison-friendly.
# ---------------------------------------------------------------------------------
def clip_rear_paw_wave():
    c = new("rear_paw_wave", 4, kind="accent")
    R = rear()
    hold(c, R)
    reared_bounce(c, 4, depth=0.0025)
    up = (0.024, -0.044, 0.020)  # beside the cheek, well in front of the face
    P, H = [(0, PAWC_L, "ease"), (0.7, add(PAWC_L, (0, 0.004, -0.006)), "ease"), (1.0, up, "hit")], [(0, PAWH_L, "ease"), (1.0, (-110, 0, -10), "hit")]
    # raised paws: elbows out and down, not back (a backward pole folds the arm behind the head)
    EL = [(0, (0.3, 1.0, 0.1)), (0.7, (0.3, 1.0, 0.1)), (1.0, (1.0, -0.2, -0.8), "fast"), (2.6, (1.0, -0.2, -0.8)), (3.25, (0.3, 1.0, 0.1), "ease")]
    c.key("elbow.L", EL)
    c.key("elbow.R", [(t, (-v[0], v[1], v[2])) + tuple(m) for t, v, *m in EL])
    c.poses([(0.7, {"hips.loc": add(R["hips.loc"], (0, 0, -0.005))}, "ease"), (1.0, {"hips.loc": add(R["hips.loc"], (0, 0, 0.003))}, "hit")])
    for i, t in enumerate((1.25, 1.5, 1.75, 2.0, 2.25)):
        P.append((t, (0.036, -0.034, 0.030) if i % 2 == 0 else (0.006, -0.048, 0.024), "fast"))  # out-and-up <-> across the face
        H.append((t, (-100, 30 if i % 2 == 0 else -30, -10), "fast"))
    P += [(2.6, add(up, (0, 0, -0.006)), "ease"), (3.25, PAWC_L, "ease")]
    H += [(2.6, (-100, 0, -10), "ease"), (3.25, PAWH_L, "ease")]
    c.key("pawc.L", P)
    c.key("pawc.R", [(0, MX(PAWC_L), "ease")])  # the other paw stays tucked at the chest
    c.key("pawh.L", H)
    c.key("pawh.R", [(0, ME(PAWH_L), "ease")])
    c.key("curl.L", [(0, CURL_HOLD), (0.8, CURL_HOLD), (1.0, CURL_OPEN, "hit"), (2.6, CURL_OPEN), (3.3, CURL_HOLD, "ease")])
    c.key("curl.R", [(0, CURL_HOLD), (0.8, CURL_HOLD), (1.0, CURL_OPEN, "hit"), (2.6, CURL_OPEN), (3.3, CURL_HOLD, "ease")])
    # lean away from the waving (left) paw, rocking with each swing; head tilts into the wave
    c.key("chest", [(0, (8, 0, 0)), (0.7, (12, 0, 0), "ease"), (1.0, (0, -14, -6), "hit")] + [(t, (2, -16 if i % 2 == 0 else -6, -10 if i % 2 == 0 else -2), "fast") for i, t in enumerate((1.25, 1.5, 1.75, 2.0, 2.25))] + [(3.2, (8, 0, 0), "ease")])
    c.key("spine_02", [(0, (6, 0, 0)), (1.0, (6, -6, 0), "hit"), (2.6, (6, -6, 0)), (3.2, (6, 0, 0), "ease")])
    c.key("tail6", [(0, (-30, 40, 10, 120, 10, 90))] + [(t + 0.25, (-26, 40 + (30 if i % 2 == 0 else -10), 12, 120 + (60 if i % 2 == 0 else -20), 14, 90 + (90 if i % 2 == 0 else -30)), "ease") for i, t in enumerate((1.0, 1.25, 1.5, 1.75, 2.0, 2.25))] + [(3.3, (-30, 40, 10, 120, 10, 90), "ease")])
    c.poses([(3.25, {"hips.loc": add(R["hips.loc"], (0, 0, 0.003))}, "fast"), (3.5, {"hips.loc": add(R["hips.loc"], (0, 0, -0.003))}, "hit")])
    c.key("head", [(0, R["head"]), (1.0, add(R["head"], (-6, 8, -8)), "hit"), (1.5, add(R["head"], (-4, 4, -6))), (2.0, add(R["head"], (-6, 8, -8)), "hit"), (3.2, R["head"], "ease")])
    c.poses([(0, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}), (1.0, {"ear_01.L": (-20, -8, 0), "ear_01.R": (-20, 8, 0)}, "hit"), (2.6, {"ear_01.L": (-10, -4, 0), "ear_01.R": (-10, 4, 0)}), (3.4, {"ear_01.L": (0, 0, 0), "ear_01.R": (0, 0, 0)}, "ease")])
    c.lags.update({"pawc.R": 0.02, "pawh.L": 0.04, "pawh.R": 0.04, "head": 0.06})
    blink(c, 3.5)
    finish_face(c, mouth=[(0, 0.0, "ease"), (1.0, 0.35, "hit"), (2.4, 0.2, "ease"), (3.0, 0.0, "ease")],
                nose=[(0, 0.0, "ease"), (1.0, 1.0, "hit"), (1.2, 0.0, "ease")])
    meta(c, accents=[1, 1.25, 1.5, 1.75, 2, 2.25], downbeat=[1], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"], unison=True)
    return c


# ---------------------------------------------------------------------------------
# groom_shimmy: reared face-wash groove. Both paws stroke down over the face on every
# beat (licked paws up to the ears, down over the cheeks to the nose), head tilting into
# the stroke, shoulders shimmying on the 8ths in between.
# ---------------------------------------------------------------------------------
def clip_groom_shimmy():
    c = new("groom_shimmy", 8)
    R = rear()
    hold(c, R)
    reared_bounce(c, 8, depth=0.002)
    top, mid, low = (0.017, -0.036, 0.032), (0.010, -0.044, 0.022), (0.005, -0.042, 0.008)
    PL, PH, HD = [], [], []
    for b in range(8):
        tilt = 8 if (b // 2) % 2 == 0 else -8
        PL += [(b - 0.35, top, "ease"), (b - 0.1, mid, "fast"), (b, low, "hit")]
        PH += [(b - 0.35, (-100, 0, -40), "ease"), (b, (-60, 0, -20), "hit")]
        HD += [(b - 0.35, add(R["head"], (-2, tilt, 0)), "ease"), (b, add(R["head"], (20, tilt * 1.4, 0)), "hit"), (b + 0.5, add(R["head"], (-2, tilt * 0.6, 0)), "fast")]
    c.key("pawc.L", [(t % 8, v, m) for t, v, m in PL])
    c.key("pawc.R", [(t % 8, MX(v), m) for t, v, m in PL])
    c.key("pawh.L", [(t % 8, v, m) for t, v, m in PH])
    c.key("pawh.R", [(t % 8, ME(v), m) for t, v, m in PH])
    c.poses([(0, {"curl.L": (30, 34, 38, 42), "curl.R": (30, 34, 38, 42)})])
    c.key("head", [(t % 8, v, m) for t, v, m in HD])
    c.key("chest", [(i * 0.5 + 0.25, (0, 10 * (1 if i % 2 == 0 else -1), 20 * (1 if i % 2 == 0 else -1)), "fast") for i in range(16)])
    c.key("spine_01", [(i * 0.5 + 0.3, (0, -5 * (1 if i % 2 == 0 else -1), -8 * (1 if i % 2 == 0 else -1)), "fast") for i in range(16)])  # belly/rump lag the shoulders
    c.lags.update({"head": 0.04, "chest": 0.02})
    for s, sg in (("L", 1), ("R", -1)):
        c.key(f"ear_01.{s}", [(t % 8, v, m) for b in range(8) for t, v, m in ((b - 0.35, (-6, 0, 0), "ease"), (b, (-12, -24 * sg, 0), "hit"), (b + 0.6, (16, 18 * sg, 0), "ease"))])
    c.key("tail6", [(0, (-30, 30, 10, 60, 10, 80), "auto"), (4, (-30, 10, 10, 30, 10, 40), "auto")])
    c.key("belly", [(b, 0.6, "hit") for b in range(8)] + [(b + 0.4, -0.3, "ease") for b in range(8)])
    blink(c, 0.0, 0.2)
    blink(c, 4.0, 0.2)
    finish_face(c, nose=nose_twitches(c, 8, every=2, at=0.3, amt=0.7))
    meta(c, accents=list(range(8)), downbeat=[0, 4], energy="low", space=0.05, personality=["polite", "shy", "sleepy"])
    return c


# ---------------------------------------------------------------------------------
# transitions
# ---------------------------------------------------------------------------------
def clip_drop_to_groove():
    c = new("drop_to_groove", 2, loop=False, kind="transition")
    Q = quad()
    perk = dict(Q, **{"hips.loc": (0, 0.002, 0.001), "hips": (-10, 0, 0), "neck": (-14, 0, 0), "head": (-16, 0, 0), "ear_01.L": (-20, -10, 0), "ear_01.R": (-20, 10, 0),
                      "paw.L": (0, 0.003, 0.0, 0, 12), "paw.R": (0, 0.003, 0.0, 0, 12), "elbow.L": (0.6, 1, -0.4), "elbow.R": (-0.6, 1, -0.4), "tail6": (16, 0, 20, 0, 40, 0)})
    hit = dict(Q, **{"hips.loc": (0, 0, -0.0095), "hips": (6, 0, 0), "head": (20, 0, 0), "ear_01.L": (26, 20, 0), "ear_01.R": (26, -20, 0), "tail6": (-8, 0, 10, 0, 24, 0)})
    c.poses([(0, Q, "ease"), (0.7, perk, "ease"), (1.0, hit, "hit"), (1.25, {"tail6": (20, 0, 24, 0, 44, 0)}, "ease"), (1.5, dict(Q, **{"hips.loc": (0, 0, 0.001), "head": (-10, 0, 0), "tail6": (-4, 0, 12, 0, 26, 0)}), "ease"),
             (1.75, {"tail6": (8, 0, 18, 0, 34, 0)}, "ease"), (2.0, dict(Q, **{"hips.loc": (0, 0, -0.0115), "head": (22, 0, 0), "tail6": (-6, 0, 10, 0, 24, 0), "ear_01.L": (34, 24, 0), "ear_01.R": (34, -24, 0),
                                                                              "paw.L": (0.004, -0.002, 0, 10, 0), "paw.R": (-0.004, -0.002, 0, -10, 0)}), "hit")])
    c.key("belly", [(0, 0.0, "ease"), (0.7, -0.3, "ease"), (1.0, 0.7, "hit"), (1.5, -0.2, "ease"), (2.0, 0.9, "hit")])
    blink(c, 0.4, 0.12)
    finish_face(c, nose=[(0, 0.0, "ease"), (0.7, 1.0, "hit"), (0.85, 0.2, "ease"), (1.0, 0.8, "hit"), (1.3, 0.0, "ease")])
    meta(c, accents=[1, 2], downbeat=[2], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"])
    return c


def clip_groove_to_idle():
    c = new("groove_to_idle", 2, loop=False, kind="transition")
    Q = quad()
    c.poses([(0, dict(Q, **{"hips.loc": (0, 0, -0.0075), "head": (16, 0, 0)}), "hit"), (0.5, dict(Q, **{"hips.loc": (0, 0, 0.001), "head": (-10, 0, 0)}), "ease"),
             (1.1, dict(Q, **{"hips.loc": (0, 0, -0.004), "head": (8, 4, 8), "chest": (3, 0, 0), "ear_01.L": (10, 14, 0), "ear_01.R": (10, -14, 0)}), "ease"),
             (1.6, {"tail6": (-12, 6, 4, 10, 16, 14), "head": (-2, -4, -10)}, "ease"), (2.0, Q, "ease")])
    c.key("belly", [(0, 0.4, "hit"), (0.5, -0.2, "ease"), (1.1, 0.35, "ease"), (2.0, 0.0, "ease")])
    c.poses([(1.7, {"ear_01.L": (0, 0, 0)}), (1.8, {"ear_01.L": (-22, -10, 0)}, "hit"), (1.95, {"ear_01.L": (0, 0, 0)}, "ease")])
    finish_face(c, nose=[(0, 0.0, "ease"), (1.2, 0.0, "ease"), (1.35, 0.8, "hit"), (1.5, 0.1, "ease"), (1.62, 0.6, "hit"), (1.9, 0.0, "ease")])
    meta(c, accents=[0], downbeat=[0], energy="low", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"])
    return c


def clip_shake_off():
    """Wet-dog shake that starts at the head and rolls back to the tail, decaying; a sneeze-
    like nose twitch; settle back to the all-fours idle (one-shot, back to work)."""
    c = new("shake_off", 4, loop=False, kind="transition")
    Q = quad()
    c.poses([(0, dict(Q, **{"hips.loc": (0, 0, -0.0075), "head": (16, 0, 0)}), "hit"), (0.25, dict(Q, **{"hips.loc": (0, 0, -0.004), "head": (6, 0, 0), "paw.L": (0.002, 0, 0, 0, 0), "paw.R": (-0.002, 0, 0, 0, 0)}), "ease")])
    # a wet-dog shake is a ROLL of the trunk about its long axis travelling head -> shoulders
    # -> belly -> rump -> tail (each lagging), decaying
    hd, ch, sp, hp, tl = [], [], [], [], []
    n = 12
    for i in range(n):
        t = 0.32 + i * 0.125
        a = min(1.0, 0.75 + i * 0.25) * (1 - i / n) ** 0.8  # snaps to full size in two flips, then decays
        sd = 1 if i % 2 == 0 else -1
        hd.append((t, (4, 52 * sd * a, 26 * sd * a), "fast"))
        ch.append((t, (0, 58 * sd * a, 14 * sd * a), "fast"))
        sp.append((t, (0, 44 * sd * a, 8 * sd * a), "fast"))
        hp.append((t, (2, 34 * sd * a, -12 * sd * a), "fast"))
        if i % 2 == 0:  # tail: a few big decaying whips (every other flip), not a sawtooth
            tl.append((t, (24, 60 * a, 26, 80 * a, 28, 100 * a) if i % 4 == 0 else (24, -60 * a, 26, -80 * a, 28, -100 * a), "auto"))
    c.poses([(t, {"head": (v, m)}) for t, v, m in hd] + [(t, {"chest": (v, m)}) for t, v, m in ch] + [(t, {"spine_02": (v, m)}) for t, v, m in sp] + [(t, {"hips": (v, m)}) for t, v, m in hp] + [(t, {"tail6": (v, m)}) for t, v, m in tl])
    c.lags.update({"head": 0.0, "chest": 0.04, "spine_02": 0.08, "hips": 0.12})
    c.springs["whiskers"] = 1.6
    c.springs["tail"] = 0.4  # the authored whips carry it; a full spring turned 16th flips into jitter
    c.tail_seg_lag = 0.025
    c.poses([(1.95, {"head": (0, 0, 0), "chest": (0, 0, 0), "spine_02": (0, 0, 0), "hips": (0, 0, 0), "tail6": (-2, 0, 14, 0, 30, 0), "hips.loc": (0, 0, -0.003), "paw.L": Z0, "paw.R": Z0}, "ease"),
             # a beat of stillness after the shake (only the springs settle), then the sneeze
             (2.15, {"head": (0, 0, 0), "neck": (-6, 0, 0), "hips.loc": (0, 0, -0.003)}, "ease"),
             # sneeze settle: shoulders drop, one paw lifts and stamps
             (2.35, {"paw.L": (0, -0.003, 0.007, 0, 24)}, "ease"), (2.5, {"paw.L": Z0, "chest": (10, 0, 0)}, "hit"), (3.0, {"chest": (0, 0, 0)}, "ease"),
             (2.3, {"head": (-28, 0, 0), "neck": (-14, 0, 0), "hips.loc": (0, 0, 0.003)}, "ease"), (2.5, {"head": (32, 0, 0), "neck": (10, 0, 0), "hips.loc": (0, 0, -0.010), "ear_01.L": (40, 14, 0), "ear_01.R": (40, -14, 0)}, "hit"),
             (3.0, {"head": (-2, 2, 4), "neck": (-6, 0, 0), "hips.loc": (0, 0, -0.001)}, "ease"), (3.6, {"hips.loc": (0, 0, -0.0028)}, "ease"), (4.0, Q, "ease")])
    for s, sg in (("L", 1), ("R", -1)):
        ek = [(0, (6, 0, 0))]
        for i in range(n):
            t = 0.32 + i * 0.125 + 0.05
            a = 1 - i / n
            ek.append((t, (20 * a, (80 if (i % 2 == 0) == (s == "L") else -10) * sg * a, 0), "fast"))
        ek += [(2.1, (0, 0, 0), "ease"), (4.0, (0, 0, 0))]
        c.key(f"ear_01.{s}", ek)
    c.springs["ears"] = 1.4
    c.poses([(0.3, {"face.blink": 0.0}), (0.42, {"face.blink": 1.0}, "fast"), (1.8, {"face.blink": 1.0}), (2.0, {"face.blink": 0.0}, "ease"), (4.0, {"face.blink": 0.0})])
    c.poses([(0, {"face.nose_twitch": 0.0}), (2.35, {"face.nose_twitch": 0.3}), (2.5, {"face.nose_twitch": 1.0}, "hit"), (2.8, {"face.nose_twitch": 0.0}, "ease"), (4.0, {"face.nose_twitch": 0.0})])
    c.poses([(0, {"face.mouth_open": 0.0}), (2.35, {"face.mouth_open": 0.35}, "ease"), (2.5, {"face.mouth_open": 0.0}, "hit"), (4.0, {"face.mouth_open": 0.0})])
    c.events += [(2.5, "sneeze", {}), (4.0, "back_to_work", {})]
    meta(c, accents=[0, 2.5], downbeat=[0], energy="mid", space=0.06, personality=["polite", "shy", "bold", "wild", "sleepy"])
    return c


def clip_bow_tableau():
    """Final freeze: rear up on beat 2 (index 1) with both paws up in a V, hold, breathing;
    a little bow of the head on the last beat."""
    c = new("bow_tableau", 4, loop=False, kind="special")
    Q, R = quad(), rear()
    vee = dict(R, **{"hips": (-70, 0, 0), "chest": (0, 0, 0), "head": (30, 4, 0), "neck": (18, 0, 0), "pawc.L": (0.038, -0.030, 0.030), "pawc.R": MX((0.038, -0.030, 0.030)),
                     "pawh.L": (-90, 0, -70), "pawh.R": ME((-90, 0, -70)), "curl.L": CURL_OPEN, "curl.R": CURL_OPEN, "ear_01.L": (-16, -8, 0), "ear_01.R": (-16, 8, 0),
                     "tail6": (-20, 40, 20, 100, 60, 160), "elbow.L": (1, 0.2, -0.6), "elbow.R": (-1, 0.2, -0.6)})
    tip = dict(vee, **{"hips.loc": add(vee["hips.loc"], (0, 0, 0.008)), "hips": (-76, 0, 0), "foot.L": (0.001, -0.007, 0, 8, 26, 0), "foot.R": (-0.001, -0.007, 0, -8, 26, 0),
                       "pawc.L": (0.040, -0.030, 0.036), "pawc.R": MX((0.040, -0.030, 0.036))})  # overshoot above the hold
    bow = dict(vee, **{"hips": (-40, 0, 0), "chest": (14, 0, 0), "neck": (28, 0, 0), "head": (46, 0, 0), "ear_01.L": (-22, -16, 0), "ear_01.R": (-22, 16, 0),
                       "pawc.L": (0.008, -0.038, 0.012), "pawc.R": MX((0.008, -0.038, 0.012)), "pawh.L": (-40, 0, -20), "pawh.R": ME((-40, 0, -20)), "curl.L": CURL_HOLD, "curl.R": CURL_HOLD,
                       "tail6": (0, 40, 40, 100, 80, 160)})
    c.poses([(0, Q, "ease"), (0.6, dict(Q, **{"hips.loc": (0, 0.002, 0.004), "hips": (16, 0, 0), "spine_01": (6, 0, 0), "chest": (4, 0, 0), "neck": (-32, 0, 0), "head": (-16, 0, 0),
                              "paw.L": (0, -0.010, 0, 0, 0), "paw.R": (0, -0.010, 0, 0, 0), "ear_01.L": (16, 12, 0), "ear_01.R": (16, -12, 0), "tail6": (30, 0, 20, 0, 30, 0)}), "ease"),
             (0.82, {"hips.loc": (0, 0.004, -0.0055), "hips": (8, 0, 0), "neck": (-20, 0, 0)}, "fast"),  # rump drops to load the pop
             (1.0, tip, "hit"), (1.35, vee, "ease"),
             # the hold breathes: chest puff + ear perk on 3, the tail slowly curls round
             (2.0, dict(vee, **{"chest": (-8, 0, 0), "head": (24, 6, 4), "ear_01.L": (-30, -12, 0), "ear_01.R": (-30, 12, 0), "hips.loc": add(vee["hips.loc"], (0, 0, 0.002))}), "ease"),
             (2.6, dict(vee, **{"tail6": (-20, 60, 20, 160, 60, 220)}), "ease"),
             (3.0, dict(vee, **{"hips.loc": add(vee["hips.loc"], (0, 0, 0.003)), "head": (24, 4, 0)}), "ease"), (3.45, bow, "ease"), (3.7, dict(bow, **{"head": (36, 0, 0)}), "ease"), (4.0, dict(bow, **{"head": (30, 0, 0), "neck": (24, 0, 0)}), "ease")])
    c.poses([(0.8, {"pawr.L": 0.0, "pawr.R": 0.0}, "ease"), (1.0, {"pawr.L": 1.0, "pawr.R": 1.0}, "fast")])
    blink(c, 3.6, 0.2)
    finish_face(c, mouth=[(0, 0.0, "ease"), (1.0, 0.4, "hit"), (1.5, 0.25, "ease"), (4.0, 0.2, "ease")], nose=[(0, 0.0, "ease"), (1.0, 1.0, "hit"), (1.3, 0.0, "ease")])
    meta(c, accents=[1], downbeat=[1], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"], freeze_at=1.0)
    return c


# ---------------------------------------------------------------------------------
# wake_up_join (napper, one-shot): curled asleep, breathing; an ear twitches on 3, the
# other on 4; head lifts and blinks; uncurls into a long front-paws stretch with a huge
# yawn; head shake; hears the groove; scurries in and hops into the bounce by beat 12.
# ---------------------------------------------------------------------------------
def clip_wake_up_join():
    c = new("wake_up_join", 12, loop=False, kind="wake")
    Q = quad()
    curl = dict(Q, **{"hips.loc": (0.002, 0.0, -0.008), "hips": (8, 6, 22), "spine_01": (4, 4, 22), "spine_02": (6, 4, 26), "chest": (6, 4, 26), "neck": (6, 0, 34), "head": (0, 6, 30),
                      "paw.L": (0.004, 0.010, 0.0, 30, 0), "paw.R": (0.008, -0.002, 0.0, 40, 0), "foot.L": (-0.006, -0.008, 0, 20, 0, 0), "foot.R": (0.016, -0.006, 0, 40, 0, 0),
                      "elbow.L": (0.6, 1, 0.6), "elbow.R": (-0.2, 1, 0.6), "knee.L": (1, -0.4, 0.6), "knee.R": (0.2, -1, 0.8),
                      "tail6": (-30, 50, 0, 120, 0, 40), "ear_01.L": (26, 30, 0), "ear_01.R": (26, -30, 0), "ear_02.L": (20, 10, 0), "ear_02.R": (20, -10, 0)})
    # sleeping breaths: a big slow belly swell peaking on each beat (with a nose twitch)
    c.poses([(0, curl, "ease")] + [(b + 0.0, {"hips.loc": add(curl["hips.loc"], (0, 0, 0.0024)), "chest": add(curl["chest"], (-5, 0, 0)), "spine_02": add(curl["spine_02"], (-4, 0, 0))}, "ease") for b in (1, 2, 3)]
            + [(b + 0.5, {"hips.loc": curl["hips.loc"], "chest": curl["chest"], "spine_02": curl["spine_02"]}, "ease") for b in (0, 1, 2)])
    c.key("belly", [(0, -0.3, "ease"), (1, 0.8, "ease"), (1.5, -0.3, "ease"), (2, 0.8, "ease"), (2.5, -0.3, "ease"), (3, 0.8, "ease"), (3.5, 0.0, "ease")])
    c.poses([(1.9, {"ear_01.R": curl["ear_01.R"]}), (2.0, {"ear_01.R": (-30, 0, -24)}, "hit"), (2.12, {"ear_01.R": (6, -16, 0)}, "ease"), (2.3, {"ear_01.R": (-8, -6, 0)}, "ease"),
             (2.9, {"ear_01.L": curl["ear_01.L"]}), (3.0, {"ear_01.L": (-30, 0, 24)}, "hit"), (3.12, {"ear_01.L": (6, 16, 0)}, "ease"), (3.3, {"ear_01.L": (-8, 6, 0)}, "ease"),
             (3.9, {"ear_01.R": (-8, -6, 0), "ear_01.L": (-8, 6, 0)}), (4.0, {"ear_01.R": (-26, 0, -18), "ear_01.L": (-26, 0, 18)}, "hit")])
    c.poses([(3.85, {"tail6": (-30, 50, 0, 120, 0, 40)}), (4.0, {"tail6": (-30, 50, 0, 120, 60, 160)}, "hit"), (4.4, {"tail6": (-30, 50, 0, 160, 0, 40)}, "ease")])
    lift = {"neck": (-26, 0, 14), "head": (-8, 6, 12), "chest": (-2, 2, 10), "spine_02": (2, 2, 12), "hips.loc": (0.002, 0.0, -0.005), "tail6": (-30, 50, 0, 160, 0, 40),
            "paw.L": (0.002, -0.014, 0.0, 10, 0), "paw.R": (0.006, -0.012, 0.0, 20, 0)}  # pushes up onto the front paws, head up
    c.poses([(3.3, {"head": curl["head"], "neck": curl["neck"]}, "ease"), (3.45, {"paw.L": (0.002, -0.014, 0.0, 10, 0)}, "ease"), (3.15, {"paw.R": (0.008, -0.002, 0.0, 40, 0)}, "ease"), (3.6, {"paw.R": (0.008, -0.004, 0.008, 30, 16)}, "fast"),  # the right paw STEPS forward (no slide) (3.55, {"neck": (0, 0, 30), "head": (-2, 6, 26)}, "ease"),
             (3.8, {"neck": (-8, 0, 24), "head": (-4, 6, 20)}, "ease"), (4.0, lift, "ease")])  # the head comes up off the paws
    stretch = dict(Q, **{"hips.loc": (0, 0.004, 0.006), "hips": (17, 0, 0), "spine_01": (4, 0, 0), "spine_02": (2, 0, 0), "chest": (0, 0, 0), "neck": (-30, 0, 0), "head": (-20, 0, 0),
                         "paw.L": (0, -0.030, 0, 0, 0), "paw.R": (0, -0.030, 0, 0, 0), "elbow.L": (0.3, 1, -0.2), "elbow.R": (-0.3, 1, -0.2),
                         "foot.L": (0, 0, 0, 0, 22, 0), "foot.R": (0, 0, 0, 0, 22, 0), "knee.L": (0.15, -1, 0.15), "knee.R": (-0.15, -1, 0.15),
                         "tail6": (14, 0, -6, 0, -4, 0), "ear_01.L": (-16, -8, 0), "ear_01.R": (-16, 8, 0), "ear_02.L": (-6, 0, 0), "ear_02.R": (-6, 0, 0), "jaw": (30, 0, 0)})
    c.poses([(4.5, dict(lift, **{"jaw": (6, 0, 0)}), "ease"), (5.6, stretch, "ease"), (5.9, {"paw.L": (0, -0.023, 0, 0, 0), "paw.R": (0, -0.023, 0, 0, 0), "head": (-26, 2, 0)}, "ease")])
    flop = dict(Q, **{"hips.loc": (0, 0, -0.006), "head": (14, 0, 0), "neck": (0, 0, 0), "jaw": (0, 0, 0), "ear_01.L": (20, 16, 0), "ear_01.R": (20, -16, 0)})
    c.poses([(6.3, flop, "ease"), (6.5, {"head": (10, 0, 0)}), (6.6, {"head": (6, 10, 26)}, "fast"), (6.72, {"head": (6, -10, -26)}, "fast"), (6.84, {"head": (6, 8, 18)}, "fast"),
             (6.95, {"head": (8, 0, 0)}, "ease")])
    look = dict(Q, **{"head": (-8, 16, 26), "neck": (-10, 0, 10), "hips.loc": (0, 0, 0.0), "ear_01.L": (-22, -8, 0), "ear_01.R": (-22, 8, 0), "ear_02.L": (-10, 0, 0), "ear_02.R": (-10, 0, 0),
                     "tail6": (10, 0, 20, 0, 40, 0)})
    c.poses([(7.0, look, "hit"), (7.3, {"head": (-10, -6, 24)}, "ease"), (7.45, {"hips.loc": (0, 0, -0.008), "head": (6, 0, 6)}, "ease")])
    # scurry in (7.5 -> 9): quick steps in place (travel is in meta), then hops into the groove
    kb = KB()
    for i in range(6):
        t = 7.5 + i * 0.25
        pair = ("paw.L", "foot.R") if i % 2 == 0 else ("paw.R", "foot.L")
        for ch in pair:
            z = (0, -0.004, 0.012, 0, 30) if ch.startswith("paw") else (0, -0.004, 0.011, 0, 28, -10)
            zero = Z0 if ch.startswith("paw") else F0
            kb.at(t, {ch: (zero, "ease")})
            kb.at(t + 0.12, {ch: (z, "fast")})
            kb.at(t + 0.24, {ch: (zero, "hit")})
    kb.at(7.5, {"head": ((-4, 0, 6), "ease"), "hips.loc": ((0, 0, -0.002), "ease")})
    for i in range(6):  # eager trot: body bobs, head bobs and swings side to side sniffing
        sd = 1 if i % 2 == 0 else -1
        kb.at(7.5 + i * 0.25 + 0.12, {"hips.loc": ((0, 0, 0.0012), "ease"), "head": ((-8, 6 * sd, 14 * sd), "ease")})
        kb.at(7.5 + i * 0.25 + 0.24, {"hips.loc": ((0, 0, -0.0035), "hit"), "head": ((4, 4 * sd, 10 * sd), "hit")})
    landing(kb, 9.0, -0.0065)
    for b, h in ((9, 0.012), (10, 0.018), (11, 0.024)):
        hop(kb, b, h)
        landing(kb, b + 1, -0.0075)
    kb.apply(c)
    c.poses([(12, dict(Q, **{"hips.loc": (0, 0, -0.0075), "head": (16, 0, 0)}), "hit")])
    c.lags.update({"head": 0.06, "neck": 0.04})
    c.springs["ears"] = 1.2
    shut = [(0, 1.0, "ease"), (3.9, 1.0, "ease"), (4.1, 0.5, "ease"), (4.4, 0.6, "ease"), (4.6, 1.0, "ease"), (5.9, 1.0, "ease"), (6.1, 0.0, "ease"),
            (6.2, 1.0, "fast"), (6.3, 0.0, "ease"), (6.4, 1.0, "fast"), (6.5, 0.0, "ease"), (12, 0.0, "ease")]
    c.poses([(t, {"face.blink": (v, m)}) for t, v, m in shut])
    c.poses([(t, {"face.mouth_open": (v, m)}) for t, v, m in [(0, 0.1, "ease"), (4.4, 0.1, "ease"), (5.6, 1.0, "ease"), (5.95, 1.0, "ease"), (6.3, 0.0, "ease"), (12, 0.0, "ease")]])
    c.poses([(t, {"face.nose_twitch": (v, m)}) for t, v, m in [(0, 0.0, "ease"), (3.5, 0.0, "ease"), (3.6, 0.8, "hit"), (3.75, 0.0, "ease"), (7.0, 1.0, "hit"), (7.2, 0.2, "ease"), (7.3, 0.9, "hit"), (7.6, 0.0, "ease"), (12, 0.0, "ease")]])
    c.events += [(2, "ear_twitch", {"side": "R"}), (3, "ear_twitch", {"side": "L"}), (4, "eyes_open", {}), (5.6, "yawn", {}), (7, "hears_music", {}), (9, "joined", {})]
    meta(c, accents=[2, 3, 4, 7, 9, 10, 11, 12], downbeat=[4, 8, 12], energy="mid", space=0.08, personality=["sleepy"], joined_at=9.0,
         travel=[0.0, 0.0], scurry_in={"beats": [7.5, 9.0], "metres": 0.03}, start_pose="curled_nap")
    return c


# ---------------------------------------------------------------------------------
# solo_spotlight (8 bars, one-shot): hops, a scurrying spin, butt wiggle with the tail high,
# rear-up paw waves, a tail twirl, the other spin, building hops with rear-up pops, and a
# reared paws-up FREEZE on the final downbeat (beat 29 = index 28), tail flicked into a curl.
# ---------------------------------------------------------------------------------
def clip_solo_spotlight():
    c = new("solo_spotlight", 32, loop=False, kind="solo")
    Q, R = quad(), rear()
    hold(c, Q)
    kb = KB()
    # bar 1: hops, growing
    landing(kb, 0, -0.0075)
    for b, h in ((0, 0.014), (1, 0.020), (2, 0.026)):
        hop(kb, b, h)
        landing(kb, b + 1, -0.0075)
    kb.at(3.6, {"hips.loc": ((0, 0, -0.0060), "ease"), "hips": ((6, 0, 14), "ease"), "head": ((14, 0, 18), "ease")})
    # bar 2 (4-8): the spin (4.0 -> 5.4), land 5.5, shake 6, wait 7
    kb.at(5.5, {"hips.loc": ((0, 0, -0.008), "hit"), "hips": ((4, 0, 0), "hit"), "head": ((18, 0, 0), "hit")})
    kb.at(6.0, {"hips.loc": ((0, 0, -0.002), "ease"), "head": ((-10, 0, 0), "ease")})
    STEPS = {k: [] for k in ("paw.L", "paw.R", "foot.L", "foot.R")}
    for i in range(8):
        t = 4.05 + i * 0.17
        pair = ("paw.L", "foot.R") if i % 2 == 0 else ("paw.R", "foot.L")
        for ch in pair:
            z = (0, -0.003, 0.002, 0, 6) if ch.startswith("paw") else (0, 0, 0.004, 0, 14, 0)  # front paws shuffle low and forward (the leaning chest is right above them)
            zero = Z0 if ch.startswith("paw") else F0
            kb.at(t - 0.02, {ch: (zero, "ease")})
            kb.at(t + 0.08, {ch: (z, "fast")})
            kb.at(t + 0.2, {ch: (zero, "hit")})
            STEPS[ch].append((t - 0.02, t + 0.2))
    # bar 3 (8-12): butt wiggle, tail high
    kb.at(7.6, {"hips.loc": ((0, 0, -0.002), "ease"), "hips": ((0, 0, 0), "ease"), "head": ((-4, 0, 0), "ease"), "neck": ((-6, 0, 0), "ease")})
    for i in range(8):
        t = 8 + i * 0.5
        sd = 1 if i % 2 == 0 else -1
        beat = i % 2 == 0
        kb.at(t, {"hips": ((22, 18 * sd, 19 * sd), "hit" if beat else "fast"), "hips.loc": ((0.022 * sd, 0, 0.008 - (0.003 if beat else 0.002)), "hit" if beat else "fast"),  # rump-led (see butt_wiggle)
                  "spine_01": ((6, 0, 0), "ease"), "neck": ((-26, 0, 0), "ease"), "head": (((-14, 0, 0) if t != 11 else (-6, 0, 56)), "ease"),
                  "paw.L": ((0, -0.021, 0, 0, 0), "ease"), "paw.R": ((0, -0.021, 0, 0, 0), "ease")})
    kb.at(12.0, {"spine_01": (Q["spine_01"], "hit")})
    # bar 4 (12-16): rear up, paw waves on 13 and 15
    kb.at(12.0, {"hips.loc": ((0, 0, -0.007), "hit"), "hips": ((6, 0, 0), "hit"), "head": ((14, 0, 0), "hit"), "neck": ((-6, 0, 0), "ease"), "paw.L": (Z0, "hit"), "paw.R": (Z0, "hit")})
    rr = dict(R)
    for k in ("hips.loc", "hips", "spine_01", "spine_02", "neck", "head", "foot.L", "foot.R", "knee.L", "knee.R", "pawc.L", "pawc.R", "pawh.L", "pawh.R", "curl.L", "curl.R", "elbow.L", "elbow.R"):
        kb.at(12.9 if k.startswith(("paw", "curl", "elb")) else 13.0, {k: (rr[k], "hit")})
    kb.at(12.6, {"pawr.L": (0.0, "ease"), "pawr.R": (0.0, "ease")})
    kb.at(12.55, {"foot.L": ((0.0005, -0.003, 0.006, 4, 10, 0), "fast"), "foot.R": ((-0.0005, -0.003, 0.006, -4, 10, 0), "fast")})  # the hind feet hop under the body (no slide)
    kb.at(13.0, {"pawr.L": (1.0, "fast"), "pawr.R": (1.0, "fast")})
    chin = add(PAWC_CHIN, (0, -0.005, -0.002))  # in front of the chin, clear of the muzzle
    for o in (13, 15):  # paired paw paddles at the chin, swaying on the 8ths; body leans against
        kb.at(o, {"pawc.L": (chin, "hit"), "pawc.R": (MX(chin), "hit"), "curl.L": (CURL_OPEN, "hit"), "curl.R": (CURL_OPEN, "hit"),
                  "pawh.L": ((-100, 0, -10), "hit"), "pawh.R": (ME((-100, 0, -10)), "hit"), "head": (add(R["head"], (-12, 0, 0)), "hit")})
        for i, t in enumerate((o + 0.25, o + 0.5, o + 0.75)):
            dx = 0.009 if i % 2 == 0 else -0.009
            kb.at(t, {"pawc.L": (add(chin, (dx, 0, 0)), "fast"), "pawc.R": (add(MX(chin), (dx, 0, 0)), "fast"), "chest": ((4, -10 if dx > 0 else 10, -8 if dx > 0 else 8), "fast"),
                      "head": (add(R["head"], (-8, 8 if dx > 0 else -8, 0)), "fast")})
        kb.at(o + 1.2, {"pawc.L": (PAWC_L, "ease"), "pawc.R": (MX(PAWC_L), "ease"), "curl.L": (CURL_HOLD, "ease"), "curl.R": (CURL_HOLD, "ease"),
                        "pawh.L": (PAWH_L, "ease"), "pawh.R": (ME(PAWH_L), "ease"), "chest": (R["chest"], "ease"), "head": (R["head"], "ease")})
    kb.at(15.55, {"foot.L": (rr["foot.L"], "ease"), "foot.R": (rr["foot.R"], "ease"), "hips.loc": (rr["hips.loc"], "ease")})  # hold the reared feet (no glide)
    kb.at(15.8, {"foot.L": ((0.0005, -0.003, 0.006, 4, 10, 0), "fast"), "foot.R": ((-0.0005, -0.003, 0.006, -4, 10, 0), "fast")})  # and hop them back under on the drop
    kb.at(14.3, {"head": (add(R["head"], (-6, 14, 12)), "ease"), "ear_01.L": ((-26, -10, 0), "ease"), "ear_01.R": ((2, 6, 0), "ease"), "hips.loc": (add(R["hips.loc"], (0, 0, 0.0025)), "ease")})  # moving hold: a curious tilt
    kb.at(14.75, {"head": (R["head"], "ease"), "ear_01.L": ((-10, -4, 0), "ease"), "ear_01.R": ((-10, 4, 0), "ease"), "hips.loc": (R["hips.loc"], "ease")})
    kb.at(15.6, {"pawr.L": (1.0, "ease"), "pawr.R": (1.0, "ease"), "hips": (R["hips"], "ease")})
    kb.at(15.85, {"hips": ((-44, 0, 0), "fast"), "pawr.L": (0.0, "fast"), "pawr.R": (0.0, "fast")})
    for k in ("spine_01", "spine_02", "neck", "head", "foot.L", "foot.R", "knee.L", "knee.R", "elbow.L", "elbow.R", "curl.L", "curl.R"):
        kb.at(16.0, {k: (Q[k], "hit")})
    kb.at(16.0, {"hips.loc": ((0, 0, -0.0075), "hit"), "hips": ((4, 0, 0), "hit"), "paw.L": (Z0, "hit"), "paw.R": (Z0, "hit")})
    # bar 5 (16-20): tail twirl handled in the tail fn; rump bounces
    for b in range(16, 20):
        sd = 1 if b % 2 == 0 else -1
        kb.at(b, {"hips.loc": ((0.003 * sd, 0, -0.0055), "hit"), "head": ((10, -6 * sd, -10 * sd), "hit"), "hips": ((4, 8 * sd, 14 * sd), "hit")})
        kb.at(b + 0.5, {"hips.loc": ((0, 0, 0.0005), "ease"), "head": ((-12, -4 * sd, 20 * sd), "ease")})
    # bar 6 (20-24): the other spin 20 -> 21.4, land 21.5, then hops
    kb.at(21.5, {"hips.loc": ((0, 0, -0.008), "hit"), "head": ((18, 0, 0), "hit")})
    for i in range(8):
        t = 20.05 + i * 0.17
        pair = ("paw.R", "foot.L") if i % 2 == 0 else ("paw.L", "foot.R")
        for ch in pair:
            z = (0, -0.003, 0.002, 0, 6) if ch.startswith("paw") else (0, 0, 0.004, 0, 14, 0)  # front paws shuffle low and forward (the leaning chest is right above them)
            zero = Z0 if ch.startswith("paw") else F0
            kb.at(t - 0.02, {ch: (zero, "ease")})
            kb.at(t + 0.08, {ch: (z, "fast")})
            kb.at(t + 0.2, {ch: (zero, "hit")})
            STEPS[ch].append((t - 0.02, t + 0.2))
    for b, h in ((22, 0.008), (23, 0.010)):
        hop(kb, b, h)
        landing(kb, b + 1, -0.0075)
    # bar 7 (24-28): rear-up pops on 25 and 27 (index 24, 26), hops between
    for o in (24, 26):
        for k in ("spine_01", "spine_02", "neck", "head", "foot.L", "foot.R", "knee.L", "knee.R", "pawc.L", "pawc.R", "pawh.L", "pawh.R", "elbow.L", "elbow.R"):
            kb.at(o + 0.0, {k: (rr[k], "hit")})
        kb.at(o, {"hips.loc": (rr["hips.loc"], "hit"), "hips": ((-62, 0, 0), "hit"), "pawr.L": (1.0, "fast"), "pawr.R": (1.0, "fast"), "curl.L": (CURL_OPEN, "hit"), "curl.R": (CURL_OPEN, "hit"),
                  "pawc.L": (PAWC_CHIN, "hit"), "pawc.R": (MX(PAWC_CHIN), "hit")})
        kb.at(o - 0.25, {"pawr.L": (0.0, "ease"), "pawr.R": (0.0, "ease"), "hips.loc": ((0, 0, -0.0085), "ease"), "hips": ((6, 0, 0), "ease")})
        kb.at(o - 0.12, {"paw.L": ((0, -0.004, 0.011, 0, 10), "fast"), "paw.R": ((0, -0.004, 0.011, 0, 10), "fast")})  # paws leave the floor before the rear blend
        kb.at(o + 0.6, {"hips": ((-50, 0, 0), "ease"), "pawr.L": (1.0, "ease"), "pawr.R": (1.0, "ease")})
        kb.at(o + 0.85, {"hips": ((-30, 0, 0), "fast"), "pawr.L": (0.0, "fast"), "pawr.R": (0.0, "fast")})
        for k in ("spine_01", "spine_02", "neck", "head", "foot.L", "foot.R", "knee.L", "knee.R", "elbow.L", "elbow.R", "curl.L", "curl.R"):
            kb.at(o + 1.0, {k: (Q[k], "hit")})
        kb.at(o + 1.0, {"hips.loc": ((0, 0, -0.0075), "hit"), "hips": ((4, 0, 0), "hit"), "paw.L": (Z0, "hit"), "paw.R": (Z0, "hit")})
    kb.at(27.6, {"hips.loc": ((0, 0, -0.009), "ease"), "hips": ((8, 0, 0), "ease"), "head": ((16, 0, 0), "ease"), "pawr.L": (0.0, "ease"), "pawr.R": (0.0, "ease")})
    # bar 8: FREEZE on 28
    fr = {"hips.loc": add(R["hips.loc"], (0.002, 0.0, 0.002)), "hips": (-68, 4, 10), "spine_01": (-2, 2, 4), "spine_02": (6, 2, 4), "chest": (10, 0, 0), "neck": (14, 4, 4), "head": (-4, 22, 14),
          "foot.L": (0.002, -0.004, 0, 10, 0, 0), "foot.R": (-0.004, 0.002, 0, -20, 0, 0), "knee.L": (0.5, -1, 0.2), "knee.R": (-0.5, -1, 0.2),
          "pawr.L": 1.0, "pawr.R": 1.0, "pawc.L": add(PAWC_CHIN, (0.004, -0.004, 0.006)), "pawc.R": MX(add(PAWC_CHIN, (0.004, -0.004, 0.006))), "pawh.L": (-100, 0, -20), "pawh.R": ME((-100, 0, -20)),
          "curl.L": (30, 34, 38, 42), "curl.R": (30, 34, 38, 42), "elbow.L": (1, 0.2, -0.6), "elbow.R": (-1, 0.2, -0.6), "ear_01.L": (-30, -12, 0), "ear_01.R": (-24, 14, 0)}
    kb.at(28, {k: (v, "hit") for k, v in fr.items()})
    kb.at(28.15, {"hips": ((-74, 4, 10), "ease"), "head": ((-10, 24, 16), "ease"), "hips.loc": (add(R["hips.loc"], (0.002, 0.0, 0.0045)), "ease")})  # overshoot
    kb.at(28.45, {"hips": ((-68, 4, 10), "ease"), "head": ((-4, 22, 14), "ease"), "hips.loc": (add(R["hips.loc"], (0.002, 0.0, 0.002)), "ease")})
    # a MOVING hold to the end: breathing bob on each beat, head tilts side to side, ears flick
    for k, b in enumerate((29, 30, 31)):
        sd = 1 if k % 2 == 0 else -1
        kb.at(b, {"hips.loc": (add(R["hips.loc"], (0.002, 0.0, 0.0035)), "ease"), "head": ((-6, 22 * sd, 14 * sd), "ease"), "ear_01.L": ((-30, -12, 0), "ease"), "ear_01.R": ((-24, 14, 0), "ease")})
        kb.at(b + 0.5, {"hips.loc": (add(R["hips.loc"], (0.002, 0.0, 0.0015)), "ease"), "ear_01.L": ((-14, -6, 0) if sd > 0 else (-30, -12, 0), "ease"), "ear_01.R": ((-24, 14, 0) if sd > 0 else (-10, 6, 0), "ease")})
    kb.at(32, {k: (v, "ease") for k, v in fr.items()})
    kb.apply(c)
    apply_spin(c, [(0, 0), (4.0, 0, "ease"), (5.4, -360, "ease"), (20.0, -360, "ease"), (21.4, 0, "ease"), (32, 0)], steps=STEPS)
    UP, BACK, LEFT = Vector((0, 0, 1)), Vector((0, 1, 0)), Vector((1, 0, 0))

    def rest_dir(s, lift=0.0, yaw=0.0):
        return _dir((-2 + lift + TAIL_ARC[0] + (14 + TAIL_ARC[1]) * s + 30 * max(0, (s - 0.5) / 0.5) ** 2, yaw * s))

    def lasso(s, ph):
        A = (UP + BACK * 0.15).normalized()
        e2 = A.cross(LEFT).normalized()
        if s < 0.25:
            return rest_dir(s).lerp(A, smooth(0, 0.25, s)).normalized()
        u = (s - 0.25) / 0.75
        p = math.radians(ph - 100 * u * u)
        a = math.radians(78) * smooth(0, 0.25, u)
        return (A * math.cos(a) + (LEFT * math.cos(p) + e2 * math.sin(p)) * math.sin(a)).normalized()

    def blend(d, e, w):
        """Rotate direction d toward e by w (a straight lerp of near-opposite directions passes
        through ~zero and flips: the one-frame tail pops in the lasso)."""
        if w <= 0:
            return d
        q = d.rotation_difference(e)
        return (Quaternion().slerp(q, min(1.0, w)) @ d).normalized()

    def tail_fn(t, s):
        d = rest_dir(s, yaw=40 * math.sin(math.pi * t / 2))
        w_sp = smooth(3.8, 4.2, t) * (1 - smooth(5.5, 6.0, t)) + smooth(19.8, 20.2, t) * (1 - smooth(21.5, 22.0, t))
        if w_sp:  # carried off the floor through both spins (no floor-clamp chatter)
            d = blend(d, _dir((26 + 20 * s, 30 * s)), 0.8 * w_sp)
        w_high = smooth(7.6, 8.0, t) * (1 - smooth(11.6, 12.0, t))
        if w_high:
            d = blend(d, _dir((24 + 70 * s * s, 60 * math.sin(math.pi * (t - 8) * 2 - 1.5 * s) * s)), w_high)  # curled flag, tip lags
        w_tw = smooth(16.0, 16.4, t) * (1 - smooth(19.6, 20.0, t))
        if w_tw:
            d = blend(d, lasso(s, -720 * smooth(16.2, 19.6, t)), w_tw)
        w_fr = smooth(27.8, 28.0, t)
        if w_fr:
            over = 1.0 + 0.25 * math.exp(-((t - 28.12) / 0.1) ** 2)  # one overshoot frame on the flick
            d = blend(d, _dir((-20 + 110 * over * s * s, 110 * s + 60 * s * s)), w_fr)
        return d.normalized()

    c.tail_fn = tail_fn
    c.tail_seg_lag = 0.04
    c.tail_follow = 0.6
    c.lags.update({"head": 0.06})
    c.springs["ears"] = 1.2
    ears_flop(c, 32, 0.8)
    c._raw["ear_01.L"] = [k for k in c._raw["ear_01.L"] if k[0] < 27.5] + [(28, fr["ear_01.L"], "hit"), (32, fr["ear_01.L"], "ease")]
    c._raw["ear_01.R"] = [k for k in c._raw["ear_01.R"] if k[0] < 27.5] + [(28, fr["ear_01.R"], "hit"), (32, fr["ear_01.R"], "ease")]
    c._rebuild("ear_01.L")
    c._rebuild("ear_01.R")
    for b in (6.6, 14.5, 22.6):
        blink(c, b)
    finish_face(c, mouth=[(0, 0.0, "ease"), (12.9, 0.0, "ease"), (13.0, 0.4, "hit"), (14.0, 0.1, "ease"), (27.9, 0.0, "ease"), (28.0, 0.45, "hit"), (32, 0.3, "ease")],
                nose=[(0, 0.0, "ease"), (5.5, 1.0, "hit"), (5.8, 0.0, "ease"), (11.0, 1.0, "hit"), (11.3, 0.0, "ease"), (28.0, 1.0, "hit"), (28.15, 0.2, "ease"), (28.3, 1.0, "hit"), (28.5, 0.1, "ease"), (29.5, 0.8, "hit"), (29.7, 0.0, "ease"), (32, 0.0, "ease")])
    c.events += [(5.5, "spin_land", {}), (13, "wave", {}), (15, "wave", {}), (28, "freeze", {})]
    meta(c, accents=[1, 2, 3, 5.5, 8, 10, 13, 15, 16, 18, 21.5, 24, 26, 28], downbeat=[0, 4, 8, 12, 16, 20, 24, 28],
         energy="high", space=0.10, personality=["bold", "wild"], freeze_at=28.0)
    return c


CLIPS = [clip_butt_wiggle, clip_ear_flop, clip_spin, clip_tail_twirl, clip_rear_paw_roll, clip_rear_paw_wave, clip_groom_shimmy,
         clip_wake_up_join, clip_shake_off, clip_drop_to_groove, clip_groove_to_idle, clip_bow_tableau, clip_solo_spotlight]
