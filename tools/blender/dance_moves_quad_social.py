"""Quadruped social / travel / pantomime moves: scurry, conga_scurry, nose_boop_a/_b,
watch_cheer, sig_stir, sig_chop, sig_scrub. Keys in beats at 123 BPM (axes: see
dance_moves_quad.py)."""

import math
from mathutils import Vector
from anim_lib import Curve
from dance_moves_lib import MX, ME, MF, add, lerp, RIG
from dance_moves_quad import (new, hold, quad, rear, blink, finish_face, nose_twitches, ears_flop, meta,
                              CURL_PAW, CURL_HOLD, CURL_OPEN, PAWC_L, PAWH_L, PAWC_CHIN, PAWC_UP)

LIMBS = ("paw.L", "paw.R", "foot.L", "foot.R")
TROT = {"paw.L": 0.0, "foot.R": 0.0, "paw.R": 0.5, "foot.L": 0.5}  # diagonal pairs


def gait(beats, cycle, phase, duty, v, lift, paw, reach=1.0):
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
                 (t0 + tp + sw * 0.62, P(yl * (0.5 if reach == 1.0 else reach), lift, 8), "ease"),  # reach > 1: the paw reaches past its landing spot and pulls back in
                 (t0 + cycle - sw * 0.08, P(yl * 1.02, lift * 0.12, -6 if reach == 1.0 else 0), "fast")]
    return [(t % beats, v_, m) for t, v_, m in keys]


def apply_gait(c, beats, cycle, duty, v, lift, phases=TROT, reach=None, lifts=None):
    for ch in LIMBS:
        r = (reach or {}).get(ch, 1.0)
        c.key(ch, gait(beats, cycle, phases[ch], duty, v, (lifts or {}).get(ch, lift), ch.startswith("paw"), r))


# ---------------------------------------------------------------------------------
# scurry: the generic all-fours trot (make-way / travel). In place; meta.travel carries it.
# ---------------------------------------------------------------------------------
def clip_scurry():
    """Half-bound: the front paws land (nearly) together, the hind feet follow a quarter cycle
    later; the back gathers (arched, rump up) and stretches out each stride, body rising and
    falling about 1 cm, tail swinging and the ears bouncing behind."""
    beats, cycle = 4, 0.5
    v = 0.11  # m per beat (about 5.5 cm per stride: a real scurry, not a shuffle)
    c = new("scurry", beats, kind="travel")
    Q = quad()
    hold(c, Q)
    apply_gait(c, beats, cycle, 0.34, v, 0.020, phases={"paw.L": 0.0, "paw.R": 0.06, "foot.L": 0.5, "foot.R": 0.56},
               reach={"paw.L": 1.35, "paw.R": 1.35, "foot.L": 1.0, "foot.R": 1.0},
               lifts={"foot.L": 0.011, "foot.R": 0.011, "paw.L": 0.016, "paw.R": 0.016})  # hind feet swing low (the belly is right above them)
    HZ, HP, SP, CH, HD = [], [], [], [], []
    n = int(beats / cycle)
    for k in range(n):
        t = k * cycle
        # bound: front-paw landing (t) -> hind feet swing up under the belly (gather, rump UP,
        # back arched) -> hind push -> FLIGHT (body high, stretched long) -> land
        HZ += [(t, (0, 0, -0.0070), "ease"), (t + cycle * 0.45, (0, 0, -0.0010), "auto"), (t + cycle * 0.78, (0, 0, 0.016), "ease")]  # one rounded, cushioned arc per stride
        HP += [(t, (16, 0, 0), "hit"), (t + cycle * 0.5, (-12, 0, 0), "auto")]             # rump up on the gather, down on the stretch
        SP += [(t, (-30, 0, 0), "hit"), (t + cycle * 0.5, (36, 0, 0), "auto")]             # back arches (gather) / stretches long (flight)
        CH += [(t, (-6, 0, 0), "hit"), (t + cycle * 0.5, (8, 0, 0), "auto")]
        HD += [(t, (14, 0, 0), "hit"), (t + cycle * 0.5, (-16, 0, 0), "auto")]             # head bobs down on each landing
    c.key("hips.loc", HZ)
    c.key("hips", HP)
    c.key("spine_02", SP)
    c.key("chest", CH)
    c.key("head", HD)
    c.lags.update({"head": 0.03})
    c.poses([(0, {"neck": (-2, 0, 0)})])
    # tail streams out behind, lifted off the floor, with a travelling wave
    c.key("tail6", [(k * 0.25, (16, (12 if k % 2 == 0 else -12), 20, (20 if k % 2 == 0 else -20), 26, (28 if k % 2 == 0 else -28)), "auto") for k in range(16)])
    c.tail_seg_lag = 0.06
    c.tail_follow = 0.3
    ears_flop(c, beats, 0.7, every=0.5, at=0.2)
    blink(c, 2.5)
    finish_face(c, nose=[(0, 0.3, "ease"), (1, 0.6, "ease"), (2, 0.3, "ease"), (3, 0.6, "ease")])
    meta(c, accents=[0, 1, 2, 3], downbeat=[0], energy="mid", space=0.06, personality=["polite", "shy", "bold", "wild", "sleepy"],
         travel=[0.0, v * beats], stride_cycle_beats=cycle, gait="half-bound")
    return c


# ---------------------------------------------------------------------------------
# conga_scurry: nose-to-tail line. Step-step-step (a diagonal pair on each beat), then a
# little hop on the 4 with the tail flicking; head low, following the tail ahead.
# ---------------------------------------------------------------------------------
CONGA_SPACING = 0.178  # nose-to-nose spacing: body length (0.162 on the character rig) + a nose gap


def clip_conga_scurry():
    beats, cycle = 8, 2.0
    v = 0.028
    c = new("conga_scurry", beats, kind="travel")
    Q = quad()
    hold(c, Q)
    apply_gait(c, beats, cycle, 0.55, v, 0.008, phases={"paw.L": 0.0, "foot.R": 0.0, "paw.R": 0.5, "foot.L": 0.5})
    # hop on the 4 (index 3 and 7): every limb leaves the ground, land on the beat
    hopz = Curve([(0, 0.0, "ease"), (2.55, 0.0, "ease"), (2.62, 0.004, "fast"), (2.78, 0.032, "ease"), (3.0, 0.0, "hit"), (6.55, 0.0, "ease"), (6.62, 0.004, "fast"), (6.78, 0.032, "ease"), (7.0, 0.0, "hit")], beats)
    for ch in LIMBS:
        f0 = c.ch[ch]
        roll = 4 if ch.startswith("paw") else 3
        # compact bound: hind feet gather forward under the belly, forepaws fold back (no splay)
        dy = -0.012 if ch.startswith("foot") else 0.006
        c.ch[ch] = (lambda f0, dy: lambda t: (lambda q, h: tuple(a + b for a, b in zip(q, (0, dy * h / 0.032 - (q[1] * min(1.0, h / 0.012)), h, 0, 20 * h / 0.010) + ((0,) if len(q) == 6 else ()))))(f0(t), hopz(t)))(f0, dy)
    HZ, HP, TL = [], [], []
    for b in range(8):
        hop = b in (3, 7)
        HZ += [(b, (0.002 * (1 if b % 2 == 0 else -1), 0, -0.0095 if hop else -0.0075), "ease"), (b + 0.12, (0.002 * (1 if b % 2 == 0 else -1), 0, -0.0098 if hop else -0.0079), "ease"), (b + 0.5, (0, 0, 0.003), "ease")]  # 2-frame squash on contact
        sd = 1 if b % 2 == 0 else -1
        HP += [(b, (8 if hop else 6, (0 if hop else 14) * sd, (0 if hop else 16) * sd), "hit"), (b + 0.5, (-4, 5 * sd, 8 * sd), "ease")]
    for t in (2.75, 6.75):
        HZ += [(t - 0.2, (0, 0, -0.012), "ease"), (t + 0.03, (0, 0, 0.030), "ease"), (t + 0.5, (0, 0, 0.004), "ease")]
        HP += [(t - 0.2, (8, 0, 0), "ease"), (t, (-2, 0, 0), "ease")]
    # tail trails low behind (the next rat in line follows it), swinging opposite the hips
    TL = [(b, (6, -30 * (1 if b % 2 == 0 else -1), 10, -40 * (1 if b % 2 == 0 else -1), 14, -50 * (1 if b % 2 == 0 else -1)), "auto") for b in (0, 1, 2, 4, 5, 6)]
    TL += [(2.78, (14, 0, 10, 0, 14, 0), "ease"), (3, (4, 30, 10, 50, 16, 70), "hit"), (6.78, (14, 0, 10, 0, 14, 0), "ease"), (7, (4, -30, 10, -50, 16, -70), "hit")]
    c.key("hips.loc", HZ)
    c.key("hips", HP)
    c.key("tail6", TL)
    c.key("spine_02", [(b, (6, 0, 0), "hit") for b in range(8)] + [(b + 0.5, (-6, 0, 0), "ease") for b in range(8)])
    c.tail_seg_lag = 0.05
    c.tail_follow = 0.6
    c.poses([(0, {"neck": (4, 0, 0)})])
    c.key("head", [(b, (10, 0, 0), "hit") for b in range(8)] + [(b + 0.5, (0, 0, 0), "ease") for b in range(8) if b not in (2, 6)] + [(2.75, (-10, 0, 0), "ease"), (6.75, (-10, 0, 0), "ease")])
    ears_flop(c, 8, 1.2, at=0.25)
    blink(c, 1.5)
    blink(c, 5.5)
    finish_face(c, nose=[(0, 0.0, "ease"), (2.8, 0.0, "ease"), (3.0, 1.0, "hit"), (3.3, 0.0, "ease"), (6.8, 0.0, "ease"), (7.0, 1.0, "hit"), (7.3, 0.0, "ease")])
    def meta_fn(clip):  # nose of one rat just touching the rump of the rat ahead
        r = clip._rest
        nose = r.tail("nose").y if r.has("nose") else -0.09
        rump = r.head("tail_01").y + 0.010 if r.has("tail_01") else 0.07
        clip.meta["line_spacing"] = round(abs(rump - nose) + 0.012, 4)
        clip.meta["body_length"] = round(abs(rump - nose), 4)

    c.meta_fn = meta_fn
    meta(c, accents=[0, 1, 2, 3, 4, 5, 6, 7], downbeat=[0, 4], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"],
         travel=[0.0, v * beats], line_spacing=CONGA_SPACING, hop_beats=[3, 7])
    return c


# ---------------------------------------------------------------------------------
# nose_boop: two rats face to face. Bob and sniff toward each other, crouch on the "and"
# of 3, both rear up and lean in so the noses BOOP on the downbeat (beat 5 = index 4), a
# little nuzzle, drop to all fours and bounce. B is A mirrored, standing facing A.
# ---------------------------------------------------------------------------------
HOPIN = 0.0285  # each rat leaps this far in to boop (and back out on the drop); spacing ~0.19 so all-fours noses just touch


def _boop(name, mirror, partner):
    c = new(name, 8, kind="partner_a" if mirror > 0 else "partner_b")
    Q, R = quad(), rear()
    hold(c, Q)
    sniff = dict(Q, **{"neck": (6, 0, 0), "head": (6, 4 * mirror, 6 * mirror), "hips.loc": (0, -0.002, -0.004), "chest": (4, 0, 0)})
    tuck = dict(Q, **{"hips.loc": (0, 0.0, -0.0075), "hips": (6, 0, 0), "head": (16, 0, 0), "ear_01.L": (14, 12, 0), "ear_01.R": (14, -12, 0)})
    boop = dict(R, **{"hips": (-40, 0, 0), "spine_01": (-4, 0, 0), "spine_02": (-2, 0, 0), "neck": (12, 0, 0), "head": (10, 6 * mirror, 8 * mirror),
                      "hips.loc": add(R["hips.loc"], (0, -0.010 - HOPIN, -0.011)), "pawc.L": (0.008, -0.036, -0.007), "pawc.R": MX((0.008, -0.036, -0.007)), "pawh.L": (-100, 0, -20), "pawh.R": ME((-100, 0, -20)),
                      "curl.L": (20, 24, 28, 32), "curl.R": (20, 24, 28, 32), "ear_01.L": (24, -4, 0), "ear_01.R": (24, 4, 0), "tail6": (10, 0, 20, 0, 30, 0),
                      "foot.L": (0.001, -0.006 - HOPIN, 0, 8, 22, 0), "foot.R": (-0.001, -0.006 - HOPIN, 0, -8, 22, 0)})
    nuzzle = dict(boop, **{"head": (10, -10 * mirror, -10 * mirror), "hips.loc": add(R["hips.loc"], (0, -0.010 - HOPIN, -0.0115)), "ear_01.L": (6, 10, 0), "ear_01.R": (6, -10, 0)})
    land = dict(Q, **{"hips.loc": (0, 0, -0.0075), "hips": (5, 0, 0), "head": (16, 0, 0), "ear_01.L": (22, 18, 0), "ear_01.R": (22, -18, 0)})
    dip = dict(sniff, **{"hips.loc": (0, -0.005, -0.008), "head": (12, 8 * mirror, 10 * mirror), "neck": (2, 0, 0), "chest": (4, 0, 0),
                         "paw.L": (0, -0.012, 0, 0, 0), "paw.R": (0, -0.012, 0, 0, 0)})  # chin dips, paws step forward out from under it
    up = dict(Q, **{"head": (-14, -4 * mirror, -4 * mirror), "neck": (-8, 0, 0), "hips.loc": (0, 0.002, 0.002)})
    a, b = (dip, up) if mirror > 0 else (up, dip)   # A dips on the beat, B on the "and"
    tuck = dict(tuck, **{"hips.loc": (0, 0.001, -0.011), "head": (20, 0, 0), "chest": (6, 0, 0)})
    c.poses([(0, a, "hit"), (0.5, b, "ease"), (1, a, "hit"), (1.5, b, "ease"), (2, a, "hit"), (2.5, b, "ease"), (3, a, "hit"),
             # sniffing stretch toward the partner, then the tuck
             (3.3, dict(Q, **{"neck": (-14, 0, 0), "head": (-10, 0, 0), "chest": (-4, 0, 0), "hips.loc": (0, -0.006, 0.001), "whiskers.L": (-14, 0, 14), "whiskers.R": (-14, 0, -14)}), "ease"),
             (3.6, tuck, "ease"), (3.8, {"hips.loc": (0, 0.0, -0.0115)}, "ease"), (4, boop, "hit"),
             # recoil: head snaps back, ears flick, a little lean back... then lean back in to nuzzle
             (4.18, dict(boop, **{"head": (-8, -10 * mirror, -8 * mirror), "neck": (0, 0, 0), "hips": (-48, 0, 0), "hips.loc": add(R["hips.loc"], (0, 0.001 - HOPIN, -0.009)), "ear_01.L": (-30, -14, 0), "ear_01.R": (-30, 14, 0)}), "fast"),
             (4.6, nuzzle, "ease"), (5.0, dict(boop, **{"head": (10, 14 * mirror, 12 * mirror)}), "ease"), (5.35, boop, "ease"),
             (5.7, {"hips": (-34, 0, 0), "hips.loc": (0, -0.002 - HOPIN * 0.3, -0.006)}, "fast"), (6, land, "hit"),  # hop back out while dropping (no overlap)
             (6.45, dict(Q, **{"hips.loc": (0, 0, 0.006)}), "ease"), (7, land, "hit"), (7.45, dict(Q, **{"hips.loc": (0, 0, 0.003)}), "ease")])
    c.poses([(3.9, {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0)}), (4.0, {"whiskers.L": (-18, 0, 20), "whiskers.R": (-18, 0, -20)}, "hit"), (4.6, {"whiskers.L": (0, 0, 0), "whiskers.R": (0, 0, 0)}, "ease")])
    c.poses([(3.78, {"foot.L": (0.001, -0.004, 0.0, 4, 30, 0), "foot.R": (-0.001, -0.004, 0.0, -4, 30, 0)}, "ease"),
             (3.9, {"foot.L": (0.001, -0.004 - HOPIN * 0.6, 0.008, 6, 14, 0), "foot.R": (-0.001, -0.004 - HOPIN * 0.6, 0.008, -6, 14, 0)}, "fast"),
             (5.8, {"foot.L": (0.001, -0.006 - HOPIN * 0.2, 0.007, 6, 10, 0), "foot.R": (-0.001, -0.006 - HOPIN * 0.2, 0.007, -6, 10, 0)}, "fast"),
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
        d = round(2 * (-nose.y) + 0.003, 4)  # nose tips 3 mm apart at the extreme (reads as a boop from 3/4, never as overlap)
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
    """Reared fan: knees give and the belly squashes on every beat, both paws pump up over the
    head on the 'and' and come down on the beat; little hops on 1 and 5; on 3 a head turn
    and ear perk toward the soloist."""
    c = new("watch_cheer", 8, kind="social")
    R = rear()
    hold(c, R)
    HZ = []
    for b in range(8):
        hop = b in (0, 4)
        big = b in (0, 4)
        HZ += [(b - 0.13, add(R["hips.loc"], (0, 0, -0.003)), "ease"), (b + 0.06, add(R["hips.loc"], (0, 0, 0.010 if big else 0.007)), "ease"), (b + 0.5, add(R["hips.loc"], (0, 0, 0.0)), "ease")]  # dip, pop up over 2-3 frames (bigger on 1 and 5), settle
    c.key("hips.loc", HZ)
    for s_ in ("L", "R"):
        F = R[f"foot.{s_}"]
        FK = []
        for b in range(8):
            big = b in (3, 7)
            FK += [(b - 0.05, F, "ease"), (b, add(F, (0, 0, 0.010 if big else 0.005, 0, 26, 0)), "hit"), (b + 0.4, F, "ease")]  # heel-lift / little hop on the cheer
        c.key(f"foot.{s_}", FK)
    c.key("belly", [(b, -0.4, "hit") for b in range(8)] + [(b + 0.5, 0.7, "hit") for b in range(8)])  # stretch on the cheer, squash on the and
    up, dn = (0.010, -0.047, 0.008), (0.006, -0.039, -0.003)  # excited little paw pumps LOW in front of the chest (not arm-waving at the cheeks)
    PL = [(b, up, "hit") for b in range(8)] + [(b + 0.5, dn, "ease") for b in range(8)]  # paws up ON the beat
    c.key("pawc.L", PL)
    c.key("pawc.R", [(t, MX(v), m) for t, v, m in PL])
    c.key("pawh.L", [(b, (-70, 0, -20), "ease") for b in range(8)] + [(b + 0.5, PAWH_L, "ease") for b in range(8)])
    c.key("pawh.R", [(b, ME((-70, 0, -20)), "ease") for b in range(8)] + [(b + 0.5, ME(PAWH_L), "ease") for b in range(8)])
    c.key("curl.L", [(b, (30, 34, 38, 42), "ease") for b in range(8)] + [(b + 0.5, CURL_HOLD, "ease") for b in range(8)])
    c.key("curl.R", [(b, (30, 34, 38, 42), "ease") for b in range(8)] + [(b + 0.5, CURL_HOLD, "ease") for b in range(8)])
    c.key("chest", [(b, add(R["chest"], (4, 0, 0)), "ease") for b in range(8)] + [(b + 0.5, add(R["chest"], (10, 0, 0)), "ease") for b in range(8)])  # leaning in, eager
    hd = [(b + 0.06, add(R["head"], (-12, 0, 0)), "ease") for b in range(8) if b not in (2, 6)] + [(b + 0.5, add(R["head"], (10, 0, 0)), "ease") for b in range(8) if b not in (2, 6)]  # nose bobs up on the beat, down on the and
    hd += [(2, add(R["head"], (0, 10, 26)), "hit"), (2.6, add(R["head"], (-4, 8, 22)), "ease"), (6, add(R["head"], (0, -10, -26)), "hit"), (6.6, add(R["head"], (-4, -8, -22)), "ease")]
    c.key("head", hd)
    c.lags.update({"head": 0.08, "chest": 0.04, "pawc.L": 0.03, "pawc.R": 0.04})
    ears_flop(c, 8, 0.9)
    for s_, sg in (("L", 1), ("R", -1)):
        c._raw[f"ear_01.{s_}"] += [(2, (-28, -10 * sg, 0), "hit"), (2.6, (-20, -6 * sg, 0), "ease"), (6, (-28, -10 * sg, 0), "hit"), (6.6, (-20, -6 * sg, 0), "ease")]
        c._rebuild(f"ear_01.{s_}")
    c.key("tail6", [(b, (-26, 30 * (1 if b % 2 == 0 else -1), 14, 60 * (1 if b % 2 == 0 else -1), 20, 90 * (1 if b % 2 == 0 else -1)), "hit") for b in range(8)])
    c.tail_seg_lag = 0.05
    blink(c, 3.3)
    finish_face(c, mouth=[(b, 0.15, "hit") for b in range(8)] + [(b + 0.5, 0.45, "ease") for b in range(8)],
                nose=[(0, 0.2, "ease"), (2, 1.0, "hit"), (2.3, 0.1, "ease"), (6, 1.0, "hit"), (6.3, 0.1, "ease")])
    meta(c, accents=list(range(8)), downbeat=[0, 4], energy="mid", space=0.05, personality=["polite", "shy", "bold", "wild", "sleepy"], look="soloist")
    return c


def clip_sig_stir():
    """Both paws on one invisible spoon handle, tracing a big circle round the pot in front
    of the belly, a turn per beat; the whole torso circles with it, the head counters, the
    tail sweeps the other way; a plunge (head dips, ears flop forward) at the front of the
    circle on beats 1, 3, 5, 7."""
    c = new("sig_stir", 8, kind="signature")
    R = rear()
    hold(c, R)

    def ph(t):
        return 2 * math.pi * (t + 0.07 * math.sin(2 * math.pi * t))  # front of the circle on the beat

    def paw(t, side):
        a = ph(t)
        return (0.0035 * side + 0.022 * math.sin(a), -0.048 - 0.012 * math.cos(a), 0.000 - 0.006 * math.cos(a))
    paws_path(c, lambda t: paw(t, 1), lambda t: paw(t, -1))
    c.poses([(0, {"pawh.L": (-50, 0, -40), "pawh.R": ME((-50, 0, -40)), "curl.L": CURL_HOLD, "curl.R": CURL_HOLD})])
    c.fn("chest", lambda t: add(R["chest"], (8 * math.cos(ph(t)), 12 * math.sin(ph(t)), 16 * math.sin(ph(t)))))
    c.fn("spine_02", lambda t: add(R["spine_02"], (3 * math.cos(ph(t)), 4 * math.sin(ph(t)), 4 * math.sin(ph(t)))))
    c.fn("hips.loc", lambda t: add(R["hips.loc"], (0.002 * math.sin(ph(t)), -0.0015 * math.cos(ph(t)), -0.002 * (0.5 + 0.5 * math.cos(ph(t))))))
    hd = lambda t: add(R["head"], (10 * max(0.0, math.cos(ph(t))) ** 3 * (1 if int(t) % 2 == 0 else 0.5), -6 * math.sin(ph(t)), -10 * math.sin(ph(t))))
    c.fn("head", hd)
    c.fn("tail6", lambda t: (-26, -40 * math.sin(ph(t) - 0.6), 14, -70 * math.sin(ph(t) - 0.9), 20, -90 * math.sin(ph(t) - 1.2)))
    c.lags.update({"chest": 0.06, "head": 0.1})
    for s_, sg in (("L", 1), ("R", -1)):
        c.key(f"ear_01.{s_}", [(b, (10 if b % 2 == 0 else 2, 10 * sg, 0), "hit") for b in range(8)] + [(b + 0.5, (-16, -6 * sg, 0), "ease") for b in range(8)])
    blink(c, 2.6)
    blink(c, 6.4)
    finish_face(c, nose=nose_twitches(c, 8, every=2, at=0.0, amt=0.7))
    meta(c, accents=[0, 1, 2, 3, 4, 5, 6, 7], downbeat=[0, 4], energy="low", space=0.05, personality=["polite", "shy", "bold", "sleepy"], job="chef")
    return c


def clip_sig_chop():
    """Two paws together on one invisible knife handle: raised to nose height on the 'and',
    CHOP on the beat with the whole upper body pitching forward and the rump squashing;
    ears flick and the tail jerks on every impact."""
    c = new("sig_chop", 8, kind="signature")
    R = rear()
    hold(c, R)
    hi, lo = (0.0035, -0.040, 0.030), (0.0035, -0.050, -0.004)  # paws well forward of the face/belly
    PL, PH, CH, SP, HZ, HD, TL = [], [], [], [], [], [], []
    for b in range(8):
        PL += [(b, lo, "fast"), (b + 0.12, add(lo, (0, 0, 0.003)), "ease"), (b + 0.6, hi, "ease")]  # 1-2 frame ease, not a snap
        PH += [(b, (-20, 0, -14), "fast"), (b + 0.6, (-100, 0, -14), "ease")]
        CH += [(b, add(R["chest"], (16, 0, 0)), "hit"), (b + 0.6, add(R["chest"], (-2, 0, 0)), "ease")]
        SP += [(b, add(R["spine_02"], (6, 0, 0)), "hit"), (b + 0.6, add(R["spine_02"], (-4, 0, 0)), "ease")]
        HZ += [(b, add(R["hips.loc"], (0, 0, -0.0045)), "hit"), (b + 0.6, add(R["hips.loc"], (0, 0, 0.002)), "ease")]
        HD += [(b, add(R["head"], (16, 0, 0)), "hit"), (b + 0.6, add(R["head"], (2, 0, 0)), "ease")]
        sd = 1 if b % 2 == 0 else -1
        TL += [(b, (-14, 40 * sd, 20, 70 * sd, 30, 100 * sd), "hit"), (b + 0.5, (-26, 20 * sd, 14, 40 * sd, 20, 50 * sd), "ease")]
    c.key("pawc.L", PL)
    c.key("pawc.R", [(t, MX(v), m) for t, v, m in PL])
    c.key("pawh.L", PH)
    c.key("pawh.R", [(t, ME(v), m) for t, v, m in PH])
    c.poses([(0, {"curl.L": CURL_HOLD, "curl.R": CURL_HOLD})])
    c.key("chest", CH)
    c.key("spine_02", SP)
    c.key("hips.loc", HZ)
    c.key("head", HD)
    c.key("tail6", TL)
    c.key("belly", [(b, 0.8, "hit") for b in range(8)] + [(b + 0.4, -0.3, "ease") for b in range(8)])
    c.lags.update({"chest": 0.02, "head": 0.06})
    c.tail_seg_lag = 0.035
    for s_, sg in (("L", 1), ("R", -1)):
        c.key(f"ear_01.{s_}", [(b, (34, 20 * sg, 0), "hit") for b in range(8)] + [(b + 0.6, (-10, -6 * sg, 0), "ease") for b in range(8)])
    blink(c, 3.5)
    finish_face(c, nose=nose_twitches(c, 8, every=2, at=0.4, amt=0.5))
    meta(c, accents=list(range(8)), downbeat=[0, 4], energy="mid", space=0.05, personality=["bold", "polite", "wild"], job="chopper")
    return c


def clip_sig_scrub():
    """Both paws on an invisible sponge, pushed forward and pulled back across the counter on
    the 8ths, the body rocking into each push; the hips wiggle on the beat; every second beat
    a quick scrub burst (16ths) with a little hop and a tail swish."""
    c = new("sig_scrub", 8, kind="signature")
    R = rear()
    hold(c, R)
    # flat, fast side-to-side strokes at counter height (paws together pressed down), the
    # shoulders following each stroke; hunched over with the rump pushed back
    lft, rgt = (0.0035 + 0.018, -0.044, -0.006), (0.0035 - 0.018, -0.044, -0.006)
    PL, CH, HP, HZ = [], [], [], []
    for i in range(16):
        t = i * 0.5
        burst = int(t) % 2 == 1 and i % 2 == 0
        sd = 1 if i % 2 == 0 else -1
        PL += [(t, lft if sd > 0 else rgt, "fast")]
        CH += [(t, add(R["chest"], (16, 8 * sd, 14 * sd)), "fast")]
        if burst:
            for k in (0.125, 0.25, 0.375):
                PL.append((t + k, rgt if k != 0.25 else lft, "fast"))
    for b in range(8):
        sd = 1 if b % 2 == 0 else -1
        HP += [(b, add(R["hips"], (0, 0, 10 * sd)), "hit"), (b + 0.5, add(R["hips"], (0, 0, 3 * sd)), "ease")]
        HZ += [(b, add(R["hips.loc"], (-0.003 * sd, 0.004, -0.003)), "hit"), (b + 0.5, add(R["hips.loc"], (-0.001 * sd, 0.004, 0.001)), "ease")]
        if b % 2 == 1:
            HZ += [(b + 0.25, add(R["hips.loc"], (0, 0, 0.006)), "ease")]
    c.key("pawc.L", sorted(PL))
    c.key("pawc.R", [(t, MX(v), m) for t, v, m in sorted(PL)])
    c.poses([(0, {"pawh.L": (-10, 0, -30), "pawh.R": ME((-10, 0, -30)), "curl.L": (30, 34, 38, 42), "curl.R": (30, 34, 38, 42), "neck": (34, 0, 0)})])
    c.key("chest", CH)
    c.key("hips", HP)
    c.key("hips.loc", HZ)
    c.key("head", [(b, add(R["head"], (12, 6 if (b // 2) % 2 == 0 else -6, 0)), "hit") for b in range(8)] + [(b + 0.5, add(R["head"], (2, 0, 0)), "ease") for b in range(8)])
    c.lags.update({"chest": 0.04, "head": 0.1})
    c.key("tail6", [(b, (-24 if b % 2 else -30, 40 * (1 if b % 2 == 0 else -1), 14, 70 * (1 if b % 2 == 0 else -1), 20, 100 * (1 if b % 2 == 0 else -1)), "hit") for b in range(8)])
    c.tail_seg_lag = 0.05
    ears_flop(c, 8, 0.9, every=0.5, at=0.25)
    blink(c, 1.4)
    blink(c, 5.6)
    finish_face(c)
    meta(c, accents=[b * 0.5 for b in range(16)], downbeat=[0, 4], energy="mid", space=0.05, personality=["polite", "bold", "wild"], job="porter")
    return c


CLIPS = [clip_scurry, clip_conga_scurry, clip_nose_boop_a, clip_nose_boop_b, clip_watch_cheer, clip_sig_stir, clip_sig_chop, clip_sig_scrub]
