"""Household unit clips (animation track), SPEC §18 + §20b (rats are quadrupeds that rear up to
work, holding things with both front paws together).

Clips (posture in meta.posture; the director inserts rear_up/settle and picks the gait):
  reared: eat, eat_b, eat_c (nibbling a noodle), dry (towel wad on the bowl rim), lookout (paws on
          the window glass), rope_lower / rope_haul (+ _b anchor variant: twine in both paws,
          leaning back hard)
  fours:  scrub (in the bowl, shoving the sponge in circles), sweep (bulldozing the pastry brush;
          a shove gait with rootSpeed for the push step), tip_bin (shoulder-shoving the compost
          bowl; push gait), door_pull / door_pull_b / door_hold / door_hold_b (pull-cord in the
          teeth, scrabbling backwards), sleep (curled nose to tail), wake (uncurl, stretch on all
          fours, yawn, shake)

Everything is measured from the rig being baked (anim_lib.CURRENT_REST, via the lead's
anim_clips_quad.measure / reared_keys / fours_keys), and posture uses absolute aim.<bone>
channels, so the clips survive rig changes (§21). Each clip is a per-frame pose function
(`drive`), memoised per frame. Tunables are named constants at the top.
"""
import math
from mathutils import Vector
from anim_common import *
import anim_clips_quad as Q

FPS = L.FPS
EASE, FAST, HIT = "ease", "fast", "hit"

# ---------------------------------------------------------------------------------
# tunables (§21): station geometry relative to the acting rat's root (metres, Blender axes:
# forward is -Y, up +Z) and acting amounts
# ---------------------------------------------------------------------------------
BOWL_R, BOWL_H = 0.0765, 0.065  # noodle bowl (props noodle_bowl 0.153 x 0.065): radius, rim height
EAT_D = 0.105                   # reared eater root -> bowl centre
DRY_D = 0.125                   # dryer root -> bowl centre (near rim under the paws)
GLASS = 0.030                   # lookout root -> window glass (reared paws reach ~1-3 cm ahead of the root)
ROPE_EDGE = 0.13                # front rope rat -> shelf edge
ROPE_GAP = 0.085                # anchor rat behind the front rat
CORD_FAR = 0.28                 # door rat -> where the pull-cord meets the fridge handle
CORD_H = 0.10                   # handle height
SCRUB_D = 0.133                 # washer root -> bowl centre (reared, leaning over the rim)
SHOVE_STRIDE = 0.110            # sweep / tip_bin shove gait: root advance per cycle (0.075 m/s)
SHOVE_N = 48
SPONGE, TOWEL, BRUSH, COMPOST = "sponge", "towel", "brush", "compost"


# ---------------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------------
def RM():
    R = L.CURRENT_REST
    return R, Q.measure(R)


def rotz(v, deg):
    a = math.radians(deg)
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a), v[2])


def head_dir(pitch=0.0, yaw=0.0):
    """muzzle direction: pitch up (+) / down (-), yaw to the rat's left (+)"""
    a, b = math.radians(pitch), math.radians(yaw)
    return (math.sin(b) * math.cos(a), -math.cos(b) * math.cos(a), math.sin(a))


def drive(c, fn, loop=True):
    """bind every channel of the per-frame pose function fn(frame) -> {channel: value}"""
    N = c.length
    cache = {}

    def get(fr):
        f = (fr % N) if loop else max(0.0, min(float(fr), N))
        k = round(f, 3)
        if k not in cache:
            cache[k] = fn(f)
        return cache[k]

    for k in fn(0.0):
        if k.startswith("face."):
            c.face[k[5:]] = (lambda k: lambda fr: max(0.0, min(1.0, get(fr)[k])))(k)
        else:
            c.fn(k, (lambda k: lambda fr: get(fr)[k])(k))


def C(keys, N=None):
    """scalar Curve from [(frame, value[, mode])]"""
    return Curve([k if len(k) == 3 else (k[0], k[1], "auto") for k in keys], N)


def pulse(frames, width=1.5, amp=1.0):
    """quick 0-1-0 twitches at the given frames (nose twitch, blinks)"""
    def f(fr):
        v = 0.0
        for t in frames:
            d = abs(fr - t)
            if d < width:
                v = max(v, amp * (1 - d / width))
        return v
    return f


def ears_d(l_pitch, l_turn, r_pitch, r_turn):
    """ear FK (D-space eulers on the ear roots and tips)"""
    l_turn, r_turn = max(-5.0, min(5.0, l_turn * 0.5)), max(-5.0, min(5.0, r_turn * 0.5))   # keep the ears cupped (edge-on ears read as fins)
    return {"ear_01.L": (l_pitch, 0, l_turn), "ear_01.R": (r_pitch, 0, r_turn), "ear_02.L": (l_pitch * 0.6, 0, 0), "ear_02.R": (r_pitch * 0.6, 0, 0)}


def arm_to(R, side, p):
    return tuple(Vector(p) - R.head(f"hand.{side}"))


def reared(R, m, lean=Q.REAR_LEAN, curl=0.0, head_pitch=-10.0, head_yaw=0.0, side=0.0, twist=0.0, dy=0.0, dz=0.0, paws=None, pawaim=None, gap=Q.PAWS_TOGETHER, pelvis=0.0):
    """reared pose: Q.reared_keys + trunk lean / side-bend / twist + head aim + paw targets.
    paws: (x, y, z) midpoint in root space, or a pair ((L), (R)); default = in front of the chest."""
    out = Q.reared_keys(R, m)
    hz = out["hips.loc"]
    out["hips.loc"] = (hz[0], hz[1] + dy, hz[2] + dz)
    aims = Q.reared_aims(lean=lean, curl=curl, head_down=-head_pitch)
    for i, b in enumerate(Q.SPINE):
        k = "aim." + b
        v = aims[k]
        s = side * (i + 1) / 4.0
        v = (v[0] + math.sin(math.radians(s)), v[1], v[2])
        out[k] = rotz(v, twist * (i + 1) / 5.0)
    if pelvis:
        # tip the pelvis back too (+ = forward): a full-body lean against a load, not just a bent spine
        out["aim.hips"] = Q._updir(90 - Q.REAR_PELVIS + pelvis)
    out["aim.neck"] = rotz(aims["aim.neck"], twist * 0.9)
    out["aim.head"] = rotz(head_dir(head_pitch, head_yaw), twist)
    if paws is None:
        ch = chest_point(R, out)
        paws = (0.0, ch.y - 0.022, ch.z - 0.004)
    if isinstance(paws[0], (tuple, list)):
        pl, pr = paws
    else:
        pl, pr = (paws[0] + gap, paws[1], paws[2]), (paws[0] - gap, paws[1], paws[2])
    out["arm.L"], out["arm.R"] = arm_to(R, "L", pl), arm_to(R, "R", pr)
    if pawaim:
        out["handaim.L"], out["handaim.R"] = pawaim, (-pawaim[0], pawaim[1], pawaim[2])
    return out


def chest_point(R, pose):
    return Q.posed_points(R, pose["hips.loc"], pose, ["chest"])["chest"]


def fours(R, m, flex=0.0, head_pitch=-14.0, head_yaw=0.0, dy=0.0, dz=0.0, sway=0.0):
    """on all fours: Q.fours_keys + back flex, head aim, body shift"""
    out = Q.fours_keys(R, m)
    base = Q.fours_base(R, m)
    a = Q.fours_aims(base["arch"], flex=flex, head_pitch=35)
    for k, v in a.items():
        if k.startswith("aim.") and k != "aim.head":
            out[k] = (v[0] + sway * (0.5 if k != "aim.chest" else -0.5), v[1], v[2])
    out["aim.head"] = head_dir(head_pitch, head_yaw)
    hz = out["hips.loc"]
    out["hips.loc"] = (hz[0] + sway * 0.004, hz[1] + dy, hz[2] + dz)
    return out


def face(blink=0.0, mouth=0.0, twitch=0.0, smile=0.0):
    return {"face.blink_L": blink, "face.blink_R": blink, "face.mouth_open": mouth, "face.nose_twitch": twitch, "face.sniff": twitch, "face.smile": smile}


def tail_ch(base_x=-6, base_z=0, curve_x=10, curve_z=0, tip_x=10, tip_z=0):
    return {"tail": (base_x, base_z, curve_x, curve_z, tip_x, tip_z)}


def setup(c, posture):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    c.extras["posture"] = posture
    if posture == "reared":
        # reared station clips never step: the hind feet are authored planted. The runtime foot
        # lock (rig.js planting) grabbed the tiptoe feet and pulled the body apart (lookout f180+),
        # so it is off for these clips.
        c.extras["noPlant"] = True


def eat_station(c, d=EAT_D):
    c.extras["station"] = dict(kind="bowl", center=(0, -d, 0), r=BOWL_R, h=BOWL_H, sit=True)
    c.extras["bowlDist"] = d


# =================================================================================
# EAT — reared on the haunches by the bowl, a noodle in both front paws. Three variations:
#   eat:   nibble-nibble-nibble (fast jaw, nose going), turns the noodle in the paws, an
#          ear-flick and a glance at the neighbour, dips down to the bowl for the next strand.
#   eat_b: the long strand: dips for it, holds it up high, slurps it in paw over paw with the
#          head tipping back, chews, then a happy shimmy.
#   eat_c: the greedy one: a big stuffed bite, cheeks bulging, a little hop of joy, licks one
#          paw then the other, leans in for more.
# =================================================================================
def clip_eat():
    """the nibbler: bursts of quick nibbles (the paws turn the noodle and draw it to the mouth on
    each bite), a pause and a swallow with a chin dip, breathing in the chest, a slow weight shift
    between the haunches; an ear flick leads a glance at the neighbour (the chest follows late);
    a rise-then-dip to the bowl for the next strand."""
    R, m = RM()
    N = 132
    c = Clip("eat", N)
    setup(c, "reared")
    bursts = [(0, 14), (22, 34), (60, 72), (78, 86)]
    on = lambda f_: any(a <= f_ < b for a, b in bursts)
    nib = lambda fr: (0.5 + 0.5 * math.sin((fr % N) * 2 * math.pi / 3.5)) if on(fr % N) else 0.0
    swallow = C([(0, 0.0), (14, 0.0, EASE), (17, 1.0, EASE), (21, 0.0, EASE), (34, 0.0, EASE), (37, 1.0, EASE), (41, 0.0, EASE), (72, 0.0, EASE), (75, 1.0, EASE), (78, 0.0, EASE), (131.9, 0.0)], N)
    turn = C([(0, 0.0, EASE), (40, 0.0, EASE), (48, 1.0, EASE), (56, 0.0, EASE), (131.9, 0.0)], N)
    look = C([(0, 0.0, EASE), (88, 0.0, EASE), (96, 1.0, EASE), (106, 1.0, EASE), (112, 0.0, EASE), (131.9, 0.0)], N)
    chest_look = C([(0, 0.0, EASE), (92, 0.0, EASE), (100, 1.0, EASE), (108, 1.0, EASE), (114, 0.0, EASE), (131.9, 0.0)], N)
    rise = C([(0, 0.0), (112, 0.0, EASE), (116, 1.0, EASE), (118, 0.0, EASE), (131.9, 0.0)], N)
    dip = C([(0, 0.0, EASE), (116, 0.0, EASE), (121, 1.0, FAST), (125, 1.0, EASE), (131.9, 0.0, EASE)], N)
    flick = pulse([86, 90], 2.0)

    def f(fr):
        n, sw, t, lk, cl, rs, dp = nib(fr), swallow(fr), turn(fr), look(fr), chest_look(fr), rise(fr), dip(fr)
        breath = math.sin(fr * 2 * math.pi / 44)
        shift = math.sin(fr * 2 * math.pi / 66)
        lean = Q.REAR_LEAN + 4 + 17 * dp + 3 * t - 8 * rs
        p = reared(R, m, lean=lean + 2 * n, curl=0.4 + 0.3 * breath + 0.4 * n, head_pitch=-24 - 5 * n - 10 * sw + 4 * t - 6 * dp + 18 * lk + 6 * rs, head_yaw=30 * lk, twist=12 * cl, side=-3 * t + 5 * shift, dz=-0.002 * dp + 0.001 * shift + 0.004 * rs,
                   pawaim=(-0.15 + 0.4 * t, -0.55, 0.82))
        ch = chest_point(R, p)
        py = ch.y - 0.028 + 0.004 * n - 0.012 * dp
        pz = ch.z + 0.008 + 0.003 * n - 0.012 * dp + 0.004 * rs
        gap = Q.PAWS_TOGETHER * (1 - 0.3 * t)
        p["arm.L"], p["arm.R"] = arm_to(R, "L", (gap - 0.004 * t + 0.003 * cl, py, pz + 0.004 * t)), arm_to(R, "R", (-gap - 0.004 * t + 0.003 * cl, py, pz - 0.004 * t))
        p.update(ears_d(-10 + 24 * flick(fr % N) + 8 * lk + 4 * n, 6 + 8 * lk, -10 + 20 * flick(fr % N - 1) + 4 * n, -6 + 8 * lk))
        p.update(face(blink=0.6 * lk + 0.5 * sw, mouth=0.3 * n, twitch=0.8 * n + 0.6 * rs, smile=0.6 + 0.3 * lk))
        p.update(tail_ch(-10, 14 + 10 * lk + 8 * shift, 8, 20 + 10 * lk, 10, 30 + 20 * lk + 10 * breath))
        p["jaw"] = (7 * n, 0, 0)
        return p

    drive(c, f)
    c.lags.update({"aim.head": 1.5, "aim.neck": 1.0, "aim.chest": 2.5, "ear_01.L": 1.5, "ear_01.R": 2.5})
    c.tail_lag = 3
    c.events += [(2, "nibble", {}), (48, "turn", {}), (96, "glance", {}), (121, "pick", {})]
    c.extras["noBlink"] = [[94 / FPS, 108 / FPS]]
    eat_station(c)
    return c


def clip_eat_b():
    R, m = RM()
    N = 150
    c = Clip("eat_b", N)
    setup(c, "reared")
    lift = C([(0, 0.0, EASE), (10, 0.0, EASE), (22, 1.0, FAST), (30, 1.0, EASE), (131.9, 0.0)], N)
    slurp = C([(0, 0.0), (30, 0.0, EASE), (34, 0.25), (40, 0.5), (46, 0.75), (52, 1.0, EASE), (60, 1.0), (149.9, 0.0)], N)
    chew = lambda fr: (0.5 + 0.5 * math.sin(fr * 2 * math.pi / 7)) * (1 if 56 < (fr % N) < 100 else 0)
    shimmy = C([(0, 0.0), (100, 0.0, EASE), (106, 1.0, FAST), (110, -1.0, FAST), (114, 1.0, FAST), (118, -0.6, FAST), (124, 0.0, EASE), (149.9, 0.0)], N)
    down = C([(0, 1.0, EASE), (10, 0.0, EASE), (130, 0.0, EASE), (142, 1.0, EASE), (149.9, 1.0)], N)

    def f(fr):
        lf, sl, cw, sh, dn = lift(fr), slurp(fr), chew(fr), shimmy(fr), down(fr)
        hand = (sl * 4) % 1.0 if 30 < (fr % N) < 56 else 0.0
        lean = Q.REAR_LEAN - 6 * lf + 20 * dn
        p = reared(R, m, lean=lean, head_pitch=-12 + 30 * lf * (1 - 0.6 * sl) - 20 * dn, side=10 * sh, twist=14 * sh, dz=0.004 * lf - 0.002 * dn)
        ch = chest_point(R, p)
        up = 0.010 + 0.026 * lf * (1 - sl) - 0.02 * dn
        a = 0.006 * math.sin(math.pi * hand)
        p["arm.L"], p["arm.R"] = arm_to(R, "L", (0.006, ch.y - 0.024, ch.z + up + a)), arm_to(R, "R", (-0.006, ch.y - 0.024, ch.z + up - a))   # fists together on the strand
        p["handaim.L"], p["handaim.R"] = (-0.2, -0.4, 0.9), (0.2, -0.4, 0.9)
        p.update(ears_d(-16 + 10 * lf + 14 * abs(sh), 8, -16 + 10 * lf + 14 * abs(sh), -8))
        p.update(face(blink=0.5 * cw + 0.7 * abs(sh), mouth=0.35 * sl * (1 - sl) * 2 + 0.2 * cw, twitch=0.5 * cw, smile=0.5 + 0.4 * abs(sh)))
        p.update(tail_ch(-10, 20 + 20 * sh, 8, 30 + 20 * sh, 10, 40 + 30 * sh))
        p["jaw"] = (5 * cw + 4 * (1 - abs(2 * hand - 1)) * (1 if sl < 1 else 0), 0, 0)
        return p

    drive(c, f)
    c.lags.update({"aim.head": 2, "aim.neck": 1.2, "ear_01.L": 2, "ear_01.R": 3})
    c.tail_lag = 3
    c.events += [(22, "lift", {}), (34, "slurp", {}), (106, "shimmy", {})]
    eat_station(c)
    return c


def clip_eat_c():
    """the greedy one: hunched low over its paws, elbows out, head pushed into the noodle, quick
    choppy bites; a big stuffed bite (cheeks bulge), a hop of joy (squash, airborne, land with a
    belly bounce), licks one paw (raised to the mouth) then dips its head to the other, a
    blissful lean back with an eye-squeeze, leans in for more."""
    R, m = RM()
    N = 120
    c = Clip("eat_c", N)
    setup(c, "reared")
    stuff = C([(0, 0.0, EASE), (6, 1.0, FAST), (12, 0.6, EASE), (34, 0.0, EASE), (119.9, 0.0)], N)
    cheeks = C([(0, 0.0), (8, 1.0, FAST), (34, 0.7, EASE), (62, 0.0, EASE), (119.9, 0.0)], N)
    hop = C([(0, 0.0), (36, 0.0, EASE), (41, -0.8, EASE), (44, 1.0, FAST), (49, 1.0, EASE), (52, -0.5, HIT), (57, 0.1, EASE), (60, 0.0, EASE), (119.9, 0.0)], N)
    lick = C([(0, 0.0), (62, 0.0, EASE), (67, 1.0, EASE), (76, 1.0), (80, -1.0, EASE), (90, -1.0), (94, 0.0, EASE), (119.9, 0.0)], N)
    bliss = C([(0, 0.0), (94, 0.0, EASE), (100, 1.0, EASE), (106, 1.0, EASE), (110, 0.0, EASE), (119.9, 0.0)], N)
    lean_in = C([(0, 0.3, EASE), (6, 0.0, EASE), (108, 0.0, EASE), (116, 1.0, EASE), (119.9, 0.3, EASE)], N)
    choppy = lambda fr: 1.0 if (int(fr) % 4) < 2 else 0.0

    def f(fr):
        st, ck, hp, lk, bl, li = stuff(fr), cheeks(fr), hop(fr), lick(fr), bliss(fr), lean_in(fr)
        chew = choppy(fr) * (0.4 + 0.6 * ck) * (1 - abs(lk)) * (1 - bl) if (fr % N) < 62 or (fr % N) > 108 else 0.0
        hunch = 1 - max(abs(lk), bl, max(0.0, hp))
        p = reared(R, m, lean=Q.REAR_LEAN + 20 * hunch + 9 * li - 4 * st - 14 * bl, curl=1.0 + 0.8 * hunch + 0.6 * st, head_pitch=-20 * hunch - 6 * st - 8 * li + 4 * abs(lk) + 24 * bl - (14 if lk < 0 else 0) * abs(lk), head_yaw=-16 * lk,
                   twist=-10 * lk, dz=0.016 * max(0.0, hp) - 0.004 * max(0.0, -hp))
        ch = chest_point(R, p)
        gap = 0.012 * hunch + Q.PAWS_TOGETHER * (1 - hunch)
        py, pz = ch.y - 0.020 - 0.012 * li, ch.z - 0.002 + 0.010 * st - 0.02 * li
        if lk > 0:     # left paw up to the mouth
            pl, pr = (0.006, py - 0.006 * lk, pz + 0.020 * lk), (-gap, py + 0.004, pz - 0.010 * lk)
        elif lk < 0:   # head down to the right paw
            pl, pr = (gap, py + 0.004, pz - 0.010 * -lk), (-0.006, py - 0.010 * -lk, pz)
        else:
            pl, pr = (gap, py, pz), (-gap, py, pz)
        p["arm.L"], p["arm.R"] = arm_to(R, "L", pl), arm_to(R, "R", pr)
        p["handaim.L"], p["handaim.R"] = (-0.15, -0.55, 0.82), (0.15, -0.55, 0.82)
        for sd, sg in (("L", 1), ("R", -1)):
            p[f"elbow.{sd}"] = (1.0 * sg * hunch + 0.6 * sg * (1 - hunch), 0.3, -1.0)   # elbows out over the food
        p.update(ears_d(-12 + 26 * max(0.0, hp) - 14 * ck - 10 * bl, 6, -12 + 26 * max(0.0, hp) - 14 * ck - 10 * bl, -6))
        p.update(face(blink=max(0.85 * ck * (1 if (fr % N) < 34 else 0), 0.6 * max(0.0, hp), bl), mouth=0.5 * st + 0.3 * chew + 0.3 * abs(lk) * (0.5 + 0.5 * math.sin(fr * 1.8)), twitch=0.6 * chew, smile=0.7 + 0.3 * max(0.0, hp) + 0.3 * bl))
        p["face.cheek_puff"] = ck
        air = 0.016 * max(0.0, hp)
        for sd in "LR":
            fo = p[f"foot.{sd}"]
            p[f"foot.{sd}"] = (fo[0], fo[1], air, fo[3], -14 * max(0.0, hp), 14 * max(0.0, hp))
        p.update(tail_ch(-10, 10 + 30 * max(0.0, hp) + 20 * bl, 8, 20 + 20 * bl, 10, 30 + 40 * hp + 40 * bl))
        p["jaw"] = (8 * chew + 9 * st, 0, 0)
        return p

    drive(c, f)
    c.lags.update({"aim.head": 1.5, "aim.neck": 1.0, "aim.chest": 2.0, "ear_01.L": 1.5, "ear_01.R": 2.0})
    c.tail_lag = 2.5
    c.events += [(6, "bite", {}), (44, "hop", {}), (67, "lick", {}), (116, "pick", {})]
    c.extras["noPlant"] = True
    c.extras["noBlink"] = [[6 / FPS, 34 / FPS], [96 / FPS, 108 / FPS]]
    eat_station(c)
    return c


# =================================================================================
# DRY — reared at the bowl, the towel wad in both paws, rubbing round the rim: circles with a
# slow press and a quick return, the trunk leaning into each pass, head and ears following; a
# check beat (lean back, head tilt, nose twitch).
# =================================================================================
DRY_SWEEP = 8.0   # degrees either side round the rim (wider and the far paw can't reach; audited)


def clip_dry():
    R, m = RM()
    N = 108
    c = Clip("dry", N)
    setup(c, "reared")
    c.tool_side, c.tool_name = "R", TOWEL
    ph = C([(0, 0.0, EASE), (30, 2 * math.pi, "lin"), (60, 4 * math.pi, EASE), (108, 4 * math.pi)], None)
    check = C([(0, 0.0, EASE), (62, 0.0, EASE), (72, 1.0, EASE), (90, 1.0, EASE), (100, 0.0, EASE), (108, 0.0)], N)
    twitch = pulse([78, 81, 84], 1.5)

    def f(fr):
        a, ck = ph(fr % N), check(fr)
        u = math.cos(a)
        press = 0.5 + 0.5 * math.sin(a)
        p = reared(R, m, lean=34 + 7 * press - 22 * ck, curl=0.4 * press, head_pitch=-26 + 8 * ck - 4 * press, head_yaw=10 * u * (1 - ck) + 18 * ck, side=-9 * u * (1 - ck), twist=8 * u * (1 - ck), dy=-0.008 - 0.003 * press, dz=0.001 * press)
        ang = math.radians(DRY_SWEEP * u)
        cx, cy = math.sin(ang) * (BOWL_R + 0.004), -DRY_D + math.cos(ang) * (BOWL_R + 0.004)
        z = BOWL_H + 0.016 - 0.004 * press + 0.006 * ck
        cy = cy * (1 - ck) - 0.050 * ck
        cx = cx * (1 - ck)   # the inspect beat: the wad held up centred in both paws
        p["arm.L"], p["arm.R"] = arm_to(R, "L", (cx + 0.007, cy, z)), arm_to(R, "R", (cx - 0.007, cy, z))
        p["handaim.L"], p["handaim.R"] = (-0.2, -0.85, -0.45), (0.2, -0.85, -0.45)
        p["elbow.L"], p["elbow.R"] = (0.5, -0.6, -0.6), (-0.5, -0.6, -0.6)   # elbows forward so the far paw can cross to the wad
        p["tool"] = tool_from_dir((cx, cy, z - 0.004), (math.cos(ang), -math.sin(ang), 0), (0, 0.3, 1))
        p.update(ears_d(-6 + 10 * ck - 8 * press, 4 + 6 * u, -6 + 10 * ck - 8 * press, -4 + 6 * u))
        for sd, sg in (("L", 1), ("R", -1)):
            fo = p[f"foot.{sd}"]
            p[f"foot.{sd}"] = fo[:4] + (8 * max(0.0, sg * u) * (1 - ck), 0)   # weight rocks foot to foot against the strokes
        p.update(face(blink=0.0, mouth=0.1 * press, twitch=twitch(fr % N), smile=0.4 + 0.3 * ck))
        p.update(tail_ch(-8, -20 * u, 10, -30 * u, 10, -40 * u))
        return p

    drive(c, f)
    c.lags.update({"aim.head": 3, "aim.neck": 2, "aim.chest": 1, "ear_01.L": 3, "ear_01.R": 4})
    c.tail_lag = 2
    c.events += [(0, "contact", {"bone": "prop.R"}), (78, "check", {})]
    c.extras["station"] = dict(kind="bowl", center=(0, -DRY_D, 0), r=BOWL_R, h=BOWL_H)
    return c


# =================================================================================
# LOOKOUT (loop) — reared tall at the rainy glass, front paws up on it (one higher than the
# other), nose near the glass: breath fogs it (nose twitches), follows a light with the head and
# then the shoulders, drops onto the haunches for a contented settle, rises again with the paws
# swapped, wipes the fog with one paw.
# =================================================================================
LOOK_NOSE_CLEAR = 0.016                 # glass this far ahead of the nose bone (mesh tip ~5 mm + 3 mm air)
LOOK_PAW_X, LOOK_PAW_Z = 0.024, 0.118   # lookout paws on the pane: flanking the face at head height (v0.5 reach)


def clip_lookout():
    """reared tall at the rainy glass, front paws flat on it: breath fogs it, follows a light
    with the head then the shoulders, a nose bump on the glass (blink, recoil), drops onto the
    haunches for a contented settle (weight shifting foot to foot), perks both ears at a sound,
    rises again with the paws swapped, wipes the fog with one paw. The glass plane is measured
    from the posed nose (3 mm clear)."""
    R, m = RM()
    N = 300
    c = Clip("lookout", N)
    setup(c, "reared")
    tall = C([(0, 1.0, EASE), (146, 1.0, EASE), (162, 0.15, EASE), (172, 0.25, EASE), (190, 0.2, EASE), (204, 1.0, FAST), (300, 1.0)], N)
    yaw = C([(0, -4.0, EASE), (34, -30.0, EASE), (70, 10.0, EASE), (104, 38.0, EASE), (136, 30.0, EASE), (156, 0.0, EASE), (230, -8.0, EASE), (260, 4.0, EASE), (300, -4.0)], N)
    fog = pulse([20, 22, 24, 92, 94, 236, 238], 2.0)
    wipe = C([(0, 0.0), (244, 0.0, EASE), (250, 1.0, EASE), (270, 1.0, EASE), (278, 0.0, EASE), (300, 0.0)], N)
    bump = C([(0, 0.0), (52, 0.0, EASE), (58, 1.0, EASE), (60, -0.6, FAST), (68, 0.0, EASE), (300, 0.0)], N)
    perk = C([(0, 0.0), (176, 0.0, EASE), (179, 1.0, FAST), (192, 1.0, EASE), (200, 0.0, EASE), (300, 0.0)], N)
    tw2 = pulse([120, 123, 126, 182, 185], 1.5)
    blinkp = pulse([61, 63], 1.5)
    G = [-GLASS]

    def f(fr):
        tl, yw, wp, bp, pk = tall(fr), yaw(fr), wipe(fr), bump(fr), perk(fr)
        shift = math.sin(fr * 2 * math.pi / 150) * (1.2 - tl)
        p = reared(R, m, lean=8 + 8 * tl + 5 * max(0.0, bp) - 3 * max(0.0, -bp), head_pitch=4 + 6 * tl + 6 * pk, head_yaw=yw + 10 * pk, twist=0.4 * yw, side=0.1 * yw + 6 * shift, dz=0.004 * tl)
        g = G[0]
        swap = (fr % N) >= 200
        settle = 1 - tl
        hiL = LOOK_PAW_Z + 0.010 * tl + (-0.004 if swap else 0.006) - 0.030 * settle
        hiR = LOOK_PAW_Z - 0.002 + 0.010 * tl + (0.006 if swap else -0.004) - 0.030 * settle
        rw = 0.020 * math.sin(fr * 0.45) * wp
        # wrists 4 mm off the glass: the pads lie flat on it (paw direction straight up the pane)
        pl = (LOOK_PAW_X, g + 0.007, hiL)
        pr = (-LOOK_PAW_X + rw, g + 0.007 + 0.002 * wp, hiR - 0.006 * wp + 0.010 * math.cos(fr * 0.45) * wp)
        p["arm.L"], p["arm.R"] = arm_to(R, "L", pl), arm_to(R, "R", pr)
        p["handaim.L"], p["handaim.R"] = (0.05, -0.08, 1.0), (-0.05, -0.08 - 0.3 * wp, 1.0)
        for s_, sg in (("L", 1), ("R", -1)):
            fo = p[f"foot.{s_}"]
            p[f"foot.{s_}"] = fo[:4] + (10 * tl + 6 * max(0.0, sg * shift), -6 * tl)
        p.update(ears_d(4 + 10 * tl + 18 * pk - 14 * max(0.0, -bp), 4 + 0.2 * yw + 5 * pk, 4 + 10 * tl + 18 * pk - 14 * max(0.0, -bp), -4 + 0.2 * yw + 5 * pk))
        p.update(face(blink=max(0.6 * (1 - tl), blinkp(fr % N)), mouth=0.25 * fog(fr % N), twitch=fog(fr % N) + 0.5 * tw2(fr % N), smile=0.3 + 0.3 * (1 - tl)))
        p.update(tail_ch(-6, 30 + 10 * shift, 6, 60 + 10 * math.sin(fr * 0.05), 10, 60 + 30 * math.sin(fr * 0.031)))
        return p

    # place the glass from the posed nose (the paws are on the pane, so measure before binding them)
    drive(c, f)
    ny = min(L.solve_frame(c, R, fr).fk()[1]["nose"].y for fr in range(0, N, 3))
    G[0] = round(ny - LOOK_NOSE_CLEAR, 4)
    drive(c, f)
    c.lags.update({"aim.head": 3, "aim.neck": 2, "aim.chest": 1.5, "ear_01.L": 2, "ear_01.R": 3})
    c.tail_lag = 3
    c.events += [(20, "fog", {}), (58, "bump", {}), (92, "fog", {}), (179, "perk", {}), (236, "fog", {}), (250, "wipe", {})]
    c.extras["noBlink"] = [[160 / FPS, 200 / FPS]]
    c.extras["glassDist"] = -G[0]
    c.extras["station"] = dict(kind="glass", y=G[0])
    return c


# =================================================================================
# ROPE — reared, both front paws on the twine, leaning back hard on the haunches with the hind
# feet braced (heels dug in) and the tail out behind as a prop.
#   lower: the paws ride forward with the paying-out twine (a slip and a catch), then a quick
#          re-grip back at the chest; worried ears, eyes down the twine.
#   haul:  reach forward (chest over the knees), grab, heave back with the spine arching and
#          the head tucked, a strain hold, re-reach. About twice the body travel of lowering.
#   _b:    the anchor behind holds the twine level from the front rat's paws; it sits lower and
#          leans further back (the director offsets it in time).
# =================================================================================
ROPE_DZ = 0.012      # hips lift: the pelvis tips back, so the rump would sink into the counter (audited)
ROPE_N = 96          # 3.2 s: room for hand-over-hand, a slip-and-catch and a step
ROPE_B_DELAY = 6     # the anchor reacts to the front rat's beats this many frames late
ROPE_B_TWIST = 32.0  # the anchor stands side-on to the twine, cord over its shoulder


def rope_clip(name, mode, back):
    R, m = RM()
    N = ROPE_N
    c = Clip(name, N)
    setup(c, "reared")
    o = ROPE_B_DELAY * back
    amp = 0.75 if back else 1.0
    if mode == "haul":
        # A: coil forward, explosive heave, trembling strain hold, hand-over-hand re-reach, a step
        # back, a smaller second pull. B: a bigger heave that slips (the jar jerks it forward), a
        # scramble re-grip, a heave that holds.
        heave = C([(0, 0.0, EASE), (5, -0.35, EASE), (10, 1.0, FAST), (22, 0.9, EASE), (32, 0.1, EASE), (36, -0.2, EASE), (41, 0.7, FAST), (48, 0.5, EASE),
                   (54, -0.4, EASE), (59, 1.15, FAST), (64, 1.0, EASE), (66, 0.2, FAST), (69, 0.45, HIT), (78, 0.1, EASE), (83, 1.0, FAST), (92, 0.6, EASE), (96, 0.0, EASE)], N)
        handL = C([(0, 0.0), (5, 0.0), (10, 1.0, FAST), (24, 1.0), (30, 0.0, EASE), (41, 0.8, FAST), (50, 0.6), (54, 0.0, EASE), (59, 1.0, FAST), (66, 0.2, FAST), (72, 0.0, EASE), (83, 1.0, FAST), (94, 0.0, EASE), (96, 0.0)], N)
        handR = C([(0, 0.0), (5, 0.0), (10, 1.0, FAST), (28, 1.0), (34, 0.0, EASE), (41, 0.8, FAST), (52, 0.6), (56, 0.0, EASE), (59, 1.0, FAST), (66, 0.2, FAST), (75, 0.0, EASE), (83, 1.0, FAST), (95, 0.0, EASE), (96, 0.0)], N)
        step = C([(0, 0.0), (30, 0.0, EASE), (34, 1.0, FAST), (38, 0.0, HIT), (84, 0.0, EASE), (88, 1.0, FAST), (92, 0.0, HIT), (96, 0.0)], N)
        lean0, lean_k = -16.0, -30.0
    else:
        # braced far back paying out hand over hand (one paw slides forward along the twine, then
        # the other); a slip (both paws dragged out, the body lurches toward the edge), a catch
        # with an overshoot back, a re-brace and a foot step forward; a second smaller slip.
        heave = C([(0, 1.0), (38, 1.0, EASE), (40, 0.3, FAST), (43, 1.2, HIT), (48, 0.95, EASE), (58, 1.0, EASE), (78, 1.0, EASE), (80, 0.6, FAST), (83, 1.08, HIT), (90, 1.0, EASE), (96, 1.0)], N)
        handL = C([(0, 0.0), (6, 0.0, EASE), (12, 1.0, EASE), (16, 0.0, FAST), (26, 0.0, EASE), (32, 1.0, EASE), (36, 0.0, FAST), (38, 0.0), (40, 1.3, FAST), (46, 0.0, EASE), (62, 0.0, EASE), (68, 1.0, EASE), (72, 0.0, FAST), (78, 0.0), (80, 0.8, FAST), (86, 0.0, EASE), (96, 0.0)], N)
        handR = C([(0, 0.0), (16, 0.0, EASE), (22, 1.0, EASE), (26, 0.0, FAST), (38, 0.0), (40, 1.3, FAST), (47, 0.0, EASE), (52, 0.0, EASE), (58, 1.0, EASE), (62, 0.0, FAST), (78, 0.0), (80, 0.8, FAST), (87, 0.0, EASE), (96, 0.0)], N)
        step = C([(0, 0.0), (48, 0.0, EASE), (52, 1.0, FAST), (56, 0.0, HIT), (96, 0.0)], N)
        lean0, lean_k = -14.0, -26.0
    jit = lambda fr: math.sin(fr * 2.9) * math.sin(fr * 1.7)   # strain tremor

    def f(fr):
        t = (fr - o) % N
        k, hl, hr, st = heave(t), handL(t), handR(t), step(t)
        k = k * amp + (1 - amp) * 0.8 if back else k
        strain = max(0.0, k - 0.6) / 0.4
        lean = lean0 + lean_k * k - (8 if back else 0) + 2.5 * jit(fr) * strain
        p = reared(R, m, lean=lean, pelvis=lean * 0.7, curl=-0.6 * k, head_pitch=-14 - 8 * k + (6 if mode == "haul" else 0) * strain, head_yaw=(-26 if back else 6 * strain) + 3 * math.sin(fr * 0.13), twist=ROPE_B_TWIST * back,
                   dy=0.004 + 0.010 * k + 0.004 * back, dz=ROPE_DZ + 0.004 * k)
        ch = chest_point(R, p)
        if mode == "haul":
            # haul: hl/hr = 1 pulled in to the belly, 0 reaching out along the twine
            yl, yr = ch.y - 0.052 + 0.026 * hl, ch.y - 0.046 + 0.026 * hr   # pulled-in fists stop ~2.5 cm ahead of the sternum
            zl, zr = ch.z - 0.016 - 0.004 * hl, ch.z - 0.020 - 0.004 * hr   # fists below the chin line (not a trunk off the muzzle)
        else:
            # lower: hl/hr = 1 the paw slid out along the twine (paying out), 0 back at the chest
            yl, yr = ch.y - 0.022 - 0.036 * hl, ch.y - 0.016 - 0.036 * hr
            zl, zr = ch.z - 0.020 - 0.008 * hl, ch.z - 0.026 - 0.008 * hr
        if back:
            # anchor: twine over the right shoulder, both fists up by it
            yl, yr = ch.y - 0.026 + 0.6 * (yl - ch.y + 0.03), ch.y - 0.020 + 0.6 * (yr - ch.y + 0.03)   # fists ahead of the shoulder, visible
            zl, zr = ch.z - 0.016, ch.z - 0.024   # fists below the shoulder, clear of the cheek and muzzle
            xl, xr = -0.012, -0.024
        else:
            xl, xr = 0.007, -0.007
        p["arm.L"], p["arm.R"] = arm_to(R, "L", (xl, yl, zl)), arm_to(R, "R", (xr, yr, zr))
        p["handaim.L"], p["handaim.R"] = (-0.3, -0.9, -0.1), (0.3, -0.9, -0.1)
        for s, sg in (("L", 1), ("R", -1)):
            fo = p[f"foot.{s}"]
            lift = st if (s == "L") != bool(back) else 0.0
            fwd = (0.006 if mode == "haul" else -0.010) * lift   # haul steps back, lower steps forward
            wide = (0.004 + 0.008 * back) * sg
            # soles braced flat ahead of the hips with the knees bent (not legs-out on the rump)
            p[f"foot.{s}"] = (fo[0] + wide, fo[1] - 0.008 - 0.004 * back + fwd, 0.010 * lift, fo[3] - 6 * sg, -10 - 4 * k + 14 * lift, 6 + 4 * k)
        p.update(ears_d(-26 - 12 * strain, 10, -26 - 12 * strain, -10))
        p.update(face(blink=0.85 * strain, mouth=0.2 * (1 - k) + 0.4 * max(0.0, 1 - abs(t - 41) / 4) * (mode != "haul"), twitch=0.0))
        p["face.cheek_puff"] = 0.7 * strain
        p.update(tail_ch(12 + 4 * k, 20 * back, 2, 4 * math.sin(fr * 0.13) + 20 * back, 0, 6))   # tail laid back along the counter (not into it)
        return p

    drive(c, f)
    c.lags.update({"aim.head": 2, "aim.neck": 1.5, "aim.chest": 1, "ear_01.L": 2, "ear_01.R": 3})
    c.tail_lag = 2
    ev = [(10, "pull"), (59, "pull_b")] if mode == "haul" else [(40, "slip"), (80, "slip_b")]
    c.events += [((f_ + o) % N, nm, {}) for f_, nm in ev]
    y_edge = -ROPE_EDGE - back * ROPE_GAP
    rope_h = 0.058 if not back else 0.050
    c.extras.update(grip="rope", ropePerCycle=0.12, rope=dict(edge=(0, y_edge, 0), h=rope_h, back=back))
    c.extras["station"] = dict(kind="rope", edge=(0, y_edge, 0.0), back=back, h=(rope_h if back else 0))
    c.extras["noBlink"] = [[0, N / FPS]]
    return c


def clip_rope_lower():
    return rope_clip("rope_lower", "lower", 0)


def clip_rope_haul():
    return rope_clip("rope_haul", "haul", 0)


def clip_rope_lower_b():
    return rope_clip("rope_lower_b", "lower", 1)


def clip_rope_haul_b():
    return rope_clip("rope_haul_b", "haul", 1)


# =================================================================================
# SCRUB (reared) — see clip_scrub. Sized to the real props: the noodle bowl (r 7.65 cm, 6.5 cm
# tall) and the kitchen sponge (9 x 6 x ~2.7 cm: nearly half a rat), which goes in end-first,
# tilted down across the bowl, the paws shoving its top end.
# =================================================================================
WASH_R, WASH_H = BOWL_R, BOWL_H  # the washed bowl is a noodle bowl
SPONGE_LEN = 0.09                 # props sponge long side
SPONGE_TILT = 42.0                # degrees below horizontal, pointing into the bowl
SCRUB_TOP = (-0.050, 0.072)       # sponge top end (y, z) in root space: inside the rim, paw height (v0.5 reach)
SCRUB_X = -0.010                  # sponge sits off to the rat's right; the head looks past it on the left
SCRUB_HEAD_YAW = 30.0
SCRUB_PAW_UP = 0.021              # wrist height above the sponge axis (top face 9.5 mm + paw thickness; audited)
SCRUB_STROKE = 0.016              # how far a power stroke shoves the sponge in along its length


def clip_scrub():
    """reared up on tiptoe at the bowl, belly against the rim, leaning over it with both paws on
    the top end of the big sponge, shoving it down into the bowl: three power strokes (a fast hard
    shove in and down, a slow light return; the shoulders drive it, the head and ears follow late),
    a peek into the bowl, a stubborn-spot burst of quick short strokes, a nose-down sniff to check.
    (Restaged from 'standing in the bowl': the rat is longer than a serving bowl.)"""
    R, m = RM()
    N = 96
    c = Clip("scrub", N)
    setup(c, "reared")
    c.tool_side, c.tool_name = "R", SPONGE
    keys = [(0, 0.0)]
    for t0 in (0, 12, 24):                       # power strokes: 3 frames down, 9 back
        keys += [(t0 + 3, 1.0, FAST), (t0 + 12, 0.0, EASE)]
    keys += [(48, 0.0)]
    for t0 in range(48, 72, 4):                  # stubborn spot: short quick strokes
        keys += [(t0 + 1.5, 0.7, FAST), (t0 + 4, 0.1, EASE)]
    keys += [(96, 0.0)]
    stroke = C(keys, N)
    side = C([(0, -1.0), (12, -1.0, EASE), (15, 0.2, EASE), (24, 0.2, EASE), (27, 1.0, EASE), (36, 1.0, EASE), (48, 0.0, EASE), (72, 0.0), (96, -1.0, EASE)], N)
    peek = C([(0, 0.0), (36, 0.0, EASE), (41, 1.0, EASE), (46, 1.0, EASE), (49, 0.0, EASE), (96, 0.0)], N)
    burst = C([(0, 0.0), (48, 0.0, EASE), (50, 1.0, FAST), (70, 1.0, EASE), (73, 0.0, EASE), (96, 0.0)], N)
    sniff = C([(0, 0.0), (74, 0.0, EASE), (80, 1.0, EASE), (88, 1.0, EASE), (94, 0.0, EASE), (96, 0.0)], N)
    tw = pulse([80, 83, 86], 1.5)
    D = SCRUB_D

    def f(fr):
        k, sd, pk, b, sn = stroke(fr), side(fr), peek(fr), burst(fr), sniff(fr)
        p = reared(R, m, lean=42 + 18 * k + 4 * pk + 2 * sn, curl=0.6 * k, head_pitch=-10 - 6 * k - 18 * pk - 6 * sn, head_yaw=SCRUB_HEAD_YAW + 6 * sd - 10 * pk + 10 * sn, side=-4 * sd, twist=-8 * sd,
                   dy=-0.008 - 0.012 * k, dz=0.015 + 0.002 * pk)
        # sponge: top end under the paws, tilted down into the bowl; a stroke shoves it in and down
        a = math.radians(SPONGE_TILT + 6 * k)
        d = Vector((0.0, -math.cos(a), -math.sin(a)))
        n = Vector((0.0, -math.sin(a), math.cos(a)))      # sponge 'up' (away from the scrubbing face)
        top = Vector((SCRUB_X + 0.008 * sd, SCRUB_TOP[0], SCRUB_TOP[1])) + d * (SCRUB_STROKE * k)
        ctr = top + d * (SPONGE_LEN * 0.5 - 0.006)
        pz = n * SCRUB_PAW_UP   # paws resting on the sponge's top face, not sunk into it
        p["arm.L"], p["arm.R"] = arm_to(R, "L", top + pz + Vector((0.011, 0.004, 0.0))), arm_to(R, "R", top + pz + Vector((-0.011, 0.004, 0.0)))
        p["handaim.L"], p["handaim.R"] = (-0.15, -0.55, -0.82), (0.15, -0.55, -0.82)
        p["tool"] = tool_from_dir(tuple(ctr), tuple(d), tuple(n))   # long axis d (into the bowl), top n
        for s_, sg in (("L", 1), ("R", -1)):
            fo = p[f"foot.{s_}"]
            # up on the toes, weight rocking toward the stroke side
            p[f"foot.{s_}"] = fo[:4] + (18 + 6 * k + 6 * max(0.0, sg * sd), 0)
        p.update(ears_d(-14 - 10 * k + 22 * pk + 16 * sn, 4 * sd, -14 - 10 * k + 22 * pk + 16 * sn, 4 * sd))
        p.update(face(blink=0.7 * b + 0.4 * k * (1 - b), mouth=0.1 * k, twitch=tw(fr % N) + 0.5 * pk))
        p["face.cheek_puff"] = 0.6 * b
        p.update(tail_ch(-4, -20 * sd, 10, -26 * sd, 10, -34 * sd))
        return p

    drive(c, f)
    c.lags.update({"aim.head": 2.5, "aim.neck": 1.5, "aim.chest": 1, "ear_01.L": 2.5, "ear_01.R": 3.5})
    c.tail_lag = 2.5
    c.events += [(0, "contact", {"bone": "prop.R"}), (3, "scrub", {}), (50, "scrub", {}), (80, "inspect", {})]
    c.extras["station"] = dict(kind="bowl", center=(0, -D, 0), r=WASH_R, h=WASH_H)
    return c


# =================================================================================
# SHOVE gaits (fours) — sweep (front paws on the brush handle end, the bristles out front on the
# counter) and tip_bin (head and shoulders against the compost bowl, paws high on its wall):
# bunch up (hind feet step up), shove (the front extends, the load slides). The root advances
# SHOVE_STRIDE per cycle (rootSpeed) so the director's push step paces it; the hind feet are
# planted and drift back with the root.
# =================================================================================
def shove_clip(name, load):
    R, m = RM()
    N = SHOVE_N
    c = Clip(name, N)
    setup(c, "fours")
    v = SHOVE_STRIDE / N
    vf = lambda fr: v * (1.6 if (fr % (N / 2)) < N * 0.225 else 0.5)
    plan = {"L": [(12, 18, -0.012, 0.010, 2.0), (36, 42, -0.012, 0.010, 2.0)], "R": [(20, 26, -0.012, 0.010, 2.0), (44, 50, -0.012, 0.010, 2.0)]}
    footsteps(c, N, vf, plan, {"L": 0.010, "R": 0.004}, True, yaw=0, width=0.0, heel=-10, toeoff=26)
    F0 = Q.fours_keys(R, m)
    fsL, fsR = c.ch["foot.L"], c.ch["foot.R"]
    footL = lambda fr: (F0["foot.L"][0], F0["foot.L"][1] + fsL(fr)[1], fsL(fr)[2], 0.0, fsL(fr)[4], fsL(fr)[5])
    footR = lambda fr: (F0["foot.R"][0], F0["foot.R"][1] + fsR(fr)[1], fsR(fr)[2], 0.0, fsR(fr)[4], fsR(fr)[5])
    c.extras["rootSpeed"] = SHOVE_STRIDE / N * L.FPS
    shove = C([(0, 0.0, EASE), (4, -0.3, EASE), (11, 1.0, FAST), (16, 0.7, EASE), (24, 0.0, EASE), (28, -0.3, EASE), (35, 1.0, FAST), (40, 0.6, EASE), (46, 0.0, EASE), (48, 0.0)], N)
    if load == BRUSH:
        c.tool_side, c.tool_name = "R", BRUSH

    def f(fr):
        s = shove(fr)
        sw = math.sin(fr * 2 * math.pi / N)
        # bulldozing: head and shoulders down behind the brush, rump up, a surge on each push-off
        p = fours(R, m, flex=-6 * s + 2 * (1 - s), head_pitch=(-34 if load == COMPOST else -32) + 4 * s, head_yaw=4 * sw, dy=-0.008 * s, dz=0.003 - 0.002 * s, sway=0.35 * sw)
        p["aim.chest"] = (p["aim.chest"][0], p["aim.chest"][1], p["aim.chest"][2] - 0.12)   # shoulders low
        p["foot.L"], p["foot.R"] = footL(fr), footR(fr)
        w = {sd: Vector(p[f"arm.{sd}"]) + R.head(f"hand.{sd}") for sd in "LR"}
        if load == BRUSH:
            # both paws pressed on the handle (elbows bent, taking the load); the brush scoots
            # ahead in pulses with each surge
            mid = (w["L"] + w["R"]) * 0.5 + Vector((0, -0.008 - 0.006 * s, 0.0))
            p["arm.L"], p["arm.R"] = arm_to(R, "L", mid + Vector((0.007, 0, 0.004))), arm_to(R, "R", mid + Vector((-0.007, 0.006, 0.004)))
            p["handaim.L"], p["handaim.R"] = (0.1, -0.7, -0.7), (-0.1, -0.7, -0.7)
            for sd, sg in (("L", 1), ("R", -1)):
                p[f"elbow.{sd}"] = (0.8 * sg, 0.6, 0.2)
            p["tool"] = tool_from_dir((0.0, mid.y + 0.006, 0.004), (0, -1, 0), (0, 0, 1))
        else:
            # forehead against the bowl wall; the front paws stay on the counter, digging in
            for sd, sg in (("L", 1), ("R", -1)):
                p[f"arm.{sd}"] = arm_to(R, sd, w[sd] + Vector((0.002 * sg, -0.004 * s, 0.0)))
        p.update(ears_d(-22 - 10 * s, 12, -22 - 10 * s, -12))
        p.update(face(blink=0.6 * s, mouth=0.1 * (1 - s), twitch=0.3 * (1 - s)))
        p["face.cheek_puff"] = 0.5 * s
        # tail low and loose, dragging
        p.update(tail_ch(-10, 8 * sw, -4, 16 * math.sin(fr * 2 * math.pi / N - 0.5), -2, 26 * math.sin(fr * 2 * math.pi / N - 1)))
        return p

    drive(c, f)
    c.lags.update({"aim.head": 1.5, "aim.neck": 1, "ear_01.L": 2, "ear_01.R": 3})
    c.tail_lag = 1.6
    c.events += [(11, "shove", {}), (35, "shove", {})]
    if load == COMPOST:
        # the bowl sits just beyond the forehead: measure the nose at the shove frame
        pz = L.solve_frame(c, R, 13)
        Dc, P = pz.fk()
        wall_r = 0.087 * (0.62 + 0.38 * math.sin(math.radians(25)))   # bowl wall radius at ~3 cm up
        cy = P["nose"].y - wall_r - 0.003
        c.extras["pushDist"] = round(-cy, 4)
        c.extras["station"] = dict(kind="pushload", r=0.087, h=0.065, y=round(cy, 4))
    else:
        c.extras["station"] = dict(kind="crumbs", line=((-0.03, -0.2), (0.03, -0.25)))
    return c


def clip_sweep():
    return shove_clip("sweep", BRUSH)


COMPOST_R, COMPOST_H = 0.087, 0.065   # compost bowl stand-in (sheet + station): rim radius, height
TIP_N, TIP_STRIDE = 60, 0.080         # tip_bin: frames per heave, root advance per heave
TIP_SKINS = {"nose": 0.005, "head": 0.016, "neck": 0.018, "ear_01.L": 0.004, "ear_01.R": 0.004, "upper_arm.L": 0.014, "upper_arm.R": 0.014, "hand.L": 0.005, "hand.R": 0.005, "chest": 0.022}   # mesh radius round each bone point
TIP_SKIN = 0.009                      # tip_bin: bone points -> bowl wall clearance (the head mesh is ~6 mm round the bones)
TIP_HEAD_YAW = 46.0                   # tip_bin: head turned aside, cheek and shoulder to the wall (stays under the rim)


def compost_wall(z):
    """compost bowl wall radius at height z (the sheet's lathe profile; flared rim)"""
    u = max(0.0, min(1.0, z / COMPOST_H))
    return COMPOST_R * (0.62 + 0.38 * math.sin(u * math.pi / 2))


def clip_tip_bin():
    """forehead-and-shoulders against the compost bowl, ramming it along: load (crouch, gather the
    hind feet), heave (the body thrusts, the bowl lurches and tips away), strain hold (tremor,
    eyes squeezed), recoil, the hind feet re-plant. The bowl only moves on the heave
    (meta.loadPush [[t, m]]) and rocks (meta.loadRock [[t, rad]]); the director may drive both."""
    R, m = RM()
    N = TIP_N
    c = Clip("tip_bin", N)
    setup(c, "fours")
    hv0, hv1 = 16, 24
    a_, b_ = 0.85 * TIP_STRIDE / (hv1 - hv0), 0.15 * TIP_STRIDE / (N - (hv1 - hv0))
    vf = lambda fr: a_ if hv0 <= (fr % N) < hv1 else b_
    plan = {"L": [(40, 47, -0.014, 0.008, 2.0)], "R": [(48, 55, -0.014, 0.008, 2.0)]}
    footsteps(c, N, vf, plan, {"L": 0.012, "R": 0.006}, True, yaw=0, width=0.0, heel=-8, toeoff=16)
    F0 = Q.fours_keys(R, m)
    fsL, fsR = c.ch["foot.L"], c.ch["foot.R"]
    c.extras["rootSpeed"] = TIP_STRIDE / N * L.FPS
    load = C([(0, 0.0, EASE), (12, 1.0, EASE), (16, 1.0, EASE), (19, 0.0, FAST), (60, 0.0)], N)
    heave = C([(0, 0.0), (16, 0.0, EASE), (20, 1.0, FAST), (36, 0.9, EASE), (42, -0.3, EASE), (48, 0.0, EASE), (60, 0.0)], N)
    trem = lambda fr: math.sin(fr * 3.1) * math.sin(fr * 1.3) if 20 <= (fr % N) < 36 else 0.0
    PS = [0.0]
    for x in range(N):
        PS.append(PS[-1] + vf(x) - TIP_STRIDE / N)
    surge = lambda fr: PS[int(fr % N)] + (PS[min(N, int(fr % N) + 1)] - PS[int(fr % N)]) * ((fr % N) % 1)   # bowl/body lead over the steady root motion

    def f(fr):
        ld, h, tr = load(fr), heave(fr), trem(fr)
        sw = math.sin(fr * 2 * math.pi / N)
        p = fours(R, m, flex=-4 + 6 * ld - 3 * h, head_pitch=-44 - 6 * ld + 2 * h + 1.5 * tr, head_yaw=TIP_HEAD_YAW + 6 * ld + 3 * tr, dy=0.006 * ld - 0.008 * h - surge(fr), dz=0.001 + 0.002 * ld, sway=0.15 * sw)
        for sd, sg, fs in (("L", 1, fsL), ("R", -1, fsR)):
            v = fs(fr)
            # hind legs driving: planted well back, heel up (toes gripping) through the heave
            p[f"foot.{sd}"] = (F0[f"foot.{sd}"][0] + 0.005 * sg, F0[f"foot.{sd}"][1] + v[1] + 0.010 * h - surge(fr), v[2], 0.0, v[4] + 10 * h, v[5] - 6 * h)
            w = Vector(p[f"arm.{sd}"]) + R.head(f"hand.{sd}")
            # front paws splayed and digging in, pushing back against the counter on the heave
            p[f"arm.{sd}"] = arm_to(R, sd, w + Vector((0.006 * sg, 0.004 * h - 0.004 * ld, 0.0)))
        p.update(ears_d(-28 - 8 * h, 12, -28 - 8 * h, -12))
        p.update(face(blink=0.9 * max(h, 0.0), mouth=0.05, twitch=0.3 * ld))
        p["face.cheek_puff"] = 0.7 * max(h, 0.0)
        p.update(tail_ch(14 + 6 * h, 6 * sw, 10, 18 * math.sin(fr * 2 * math.pi / N - 0.6) + 20 * tr, 10, 34 * math.sin(fr * 2 * math.pi / N - 1.2)))
        return p

    drive(c, f)
    c.lags.update({"aim.head": 1.2, "aim.neck": 1, "ear_01.L": 2, "ear_01.R": 3})
    c.tail_lag = 1.6
    c.events += [(hv0 + 4, "shove", {})]
    # place the bowl from the posed rig: the most-forward head/shoulder points over the clip must
    # stay outside the flared wall (2 mm skin)
    cy = 0.0
    for fr in range(0, N, 2):
        Dc, P = L.solve_frame(c, R, fr).fk()
        adv = sum(vf(x) for x in range(0, fr))   # root advance by this frame (the bowl advances with it)
        for n, sk in TIP_SKINS.items():
            if n in P and P[n].z < COMPOST_H + 0.01:
                need = P[n].y - compost_wall(P[n].z) - sk - TIP_SKIN + surge(fr)
                cy = min(cy, need) if cy else need
    c.extras["pushDist"] = round(-cy, 4)
    c.extras["station"] = dict(kind="pushload", r=COMPOST_R, h=COMPOST_H, y=round(cy, 4))
    push = lambda fr: sum(vf(x) for x in range(0, int(fr))) - fr * TIP_STRIDE / N   # bowl lead over steady root motion
    rock = C([(0, 0.0), (17, 0.0, EASE), (21, 0.24, FAST), (25, 0.17, EASE), (30, 0.21, EASE), (36, 0.19, EASE), (41, -0.03, EASE), (46, 0.0, EASE), (60, 0.0)], N)
    c.extras["loadPush"] = [[round(fr / FPS, 4), round(push(fr), 4)] for fr in range(0, N + 1)]
    c.extras["loadRock"] = [[round(fr / FPS, 4), round(rock(fr), 4)] for fr in range(0, N + 1)]
    return c


# =================================================================================
# DOOR_PULL (fours) — the pull-cord in the teeth, scrabbling backwards: three heaves (the hind
# feet paddle and slip, the rump low, the head yanking back), the seal pops and the rat tumbles
# back onto its rump, scrambles up and braces (door_hold). _b: the partner behind (lower, a beat
# late, its pop is a sit-down). meta.doorOpen = [[t, rad], ...] for the director's drive step on
# the fridge door; meta.cord gives the cord geometry (mouth end).
# =================================================================================
DOOR_TRAVEL = 0.030   # the porters scrabble back this far over the heaves + pop (door_hold starts here)


def door_clip(name, back):
    R, m = RM()
    N = 120
    c = Clip(name, N, loop=False)
    setup(c, "fours")
    d = 8 if back else 0
    K = lambda keys: [((f + d) if f > 0 else f, v) + tuple(r) for f, v, *r in keys]
    T = DOOR_TRAVEL
    sp = 7.0 if back else 5.0   # scrabble period (frames)
    if not back:
        heave = C(K([(0, 0.0), (10, 0.0, EASE), (18, 1.0, FAST), (24, 0.7, EASE), (28, 0.2, EASE), (36, 1.1, FAST), (42, 0.8, EASE), (46, 0.0, EASE), (52, -0.3, EASE), (64, 1.4, FAST), (68, 1.4)]), None)
        travel = C(K([(0, 0.0), (12, 0.0), (18, 0.10, FAST), (28, 0.12), (36, 0.24, FAST), (48, 0.26), (64, 0.40, FAST), (68, 0.42), (72, 1.25, FAST), (82, 1.3, EASE), (100, 1.05, EASE), (120, 1.0, EASE)]), None)
        # pop: the door gives, the rat sits down hard on its rump, front paws up, then scrambles up
        sit = C(K([(0, 0.0), (68, 0.0), (72, 1.0, FAST), (84, 1.0, EASE), (92, 0.4, EASE), (98, 0.5, EASE), (108, 0.0, EASE), (120, 0.0)]), None)
        roll = C([(0, 0.0), (120, 0.0)], None)
    else:   # the partner: two long grinding heaves; the pop tips it onto its side, two-step recovery
        heave = C(K([(0, 0.0), (12, 0.0, EASE), (28, 1.2, EASE), (36, 0.9, EASE), (44, 0.1, EASE), (50, -0.2, EASE), (62, 1.5, FAST), (68, 1.5)]), None)
        travel = C(K([(0, 0.0), (14, 0.0), (28, 0.18, EASE), (44, 0.2), (62, 0.42, FAST), (68, 0.44), (72, 1.2, FAST), (84, 1.25, EASE), (104, 1.05, EASE), (120, 1.0, EASE)]), None)
        sit = C(K([(0, 0.0), (68, 0.0), (72, 0.6, FAST), (100, 0.6, EASE), (110, 0.0, EASE), (120, 0.0)]), None)
        roll = C(K([(0, 0.0), (68, 0.0), (73, 1.0, FAST), (84, 1.0, EASE), (92, 0.45, EASE), (98, 0.5, EASE), (108, 0.0, EASE), (120, 0.0)]), None)
    scr_on = C(K([(0, 0.0), (10, 0.0), (12, 1.0), (66, 1.0), (68, 0.0), (90, 0.0), (92, 0.8 - 0.5 * back), (104, 0.8 - 0.5 * back), (106, 0.0), (120, 0.0)]), None)
    scrab = lambda fr: math.sin(fr * 2 * math.pi / sp) * scr_on(fr)
    door = C(K([(0, 0.0), (68, 0.0), (72, 0.10, FAST), (84, 0.55, "auto"), (100, 0.95, EASE), (120, 1.0, EASE)]), None)
    cord_tension = C(K([(0, 0.0), (8, 0.0), (12, 1.0), (68, 1.0), (72, 0.0, FAST), (100, 0.0), (110, 1.0, EASE), (120, 1.0)]), None)

    def f(fr):
        h, tv, st, rl, sc = heave(fr), travel(fr) * T, sit(fr), roll(fr), scrab(fr)
        p = fours(R, m, flex=8 * h - 10 * st + 6 * back, head_pitch=-6 + 16 * h + 8 * st - 10 * back, head_yaw=4 * sc + 8 * rl + 22 * back * (1 - rl), dy=tv + 0.004 * h, dz=0.002 - 0.007 * st, sway=0.25 * sc + 0.9 * rl)
        for s_, sg in (("L", 1), ("R", -1)):
            ph = sc * sg
            fo = p[f"foot.{s_}"]
            # hind feet: planted behind, skidding back with the body, paddling; forward under the sit
            p[f"foot.{s_}"] = (fo[0] + (0.004 * h + 0.006 * back) * sg, fo[1] + tv + 0.012 * h + 0.006 * ph - 0.016 * st * (1 - back), max(0.0, 0.007 * ph), fo[3], 18 * h + 12 * max(0.0, ph), -8 * h)
            # front paws scrabble; up in the air on the sit-down
            p[f"arm.{s_}"] = tuple(x + y for x, y in zip(p[f"arm.{s_}"], (0.002 * sg * st, tv - 0.010 * h - 0.010 * st, max(0.0, 0.007 * -ph) + 0.020 * st)))
        if not back and st > 0:
            # the sit: rump down, chest up, front paws flung up, head level
            rp = reared(R, m, lean=-22, head_pitch=10, dy=tv + 0.010, dz=-0.002, paws=((0.040, -0.006, 0.118), (-0.040, -0.006, 0.118)))
            for s_ in "LR":
                fo = rp[f"foot.{s_}"]
                rp[f"foot.{s_}"] = (fo[0], fo[1] + tv - 0.008, 0.004, fo[3], -30, 20)
            p = Q._mix(p, rp, st)
        p.update(ears_d(-24 - 6 * h + 34 * st + 20 * rl, 12, -24 - 6 * h + 34 * st + 20 * rl, -12))
        p.update(face(blink=0.8 * h * (1 - st) + 0.3 * st, mouth=0.35 + 0.1 * h + 0.4 * st * (1 - cord_tension(fr)), twitch=0.0))
        p["jaw"] = (6 * cord_tension(fr) + 12 * st * (1 - cord_tension(fr)), 0, 0)
        p.update(tail_ch(14 + 10 * h - 24 * st, 10 * sc + 30 * rl, 10, 20 * sc + 40 * rl, 10, 30 * sc))
        return p

    drive(c, f, loop=False)
    c.lags.update({"aim.head": 1.5, "aim.neck": 1.0, "ear_01.L": 1.5, "ear_01.R": 2.2})
    c.tail_lag = 1.5
    c.events += [(8 + d, "grab", {"mouth": True}), (68 + d, "pop", {}), (72 + d, "contact", {})]
    c.extras["doorOpen"] = [[round(fr / FPS, 4), round(1.15 * door(fr), 4)] for fr in range(0, N + 1, 2)]
    c.extras["cordTension"] = [[round(fr / FPS, 4), round(cord_tension(fr), 3)] for fr in range(0, N + 1, 2)]
    c.extras["cord"] = dict(far=(0, -(CORD_FAR + back * 0.08), CORD_H), back=back, mouth=True)
    c.extras["station"] = dict(kind="cord", far=(0, -(CORD_FAR + back * 0.08), CORD_H), mouth=True)
    return c


def door_hold_clip(name, back):
    """braced against the closing door: raked back, forelegs stiff, the cord clamped in the teeth;
    strain tremors, a surge where the door gains (slides 3 mm, re-plants a hind foot), a jaw
    re-grip with a head shake, an ear swivel and a glance."""
    R, m = RM()
    N = 90
    c = Clip(name, N)
    setup(c, "fours")
    o = 7 * back
    tug = C([(0, 0.0, EASE), (18, 0.0, EASE), (24, 1.0, FAST), (34, 0.9, EASE), (42, 0.1, EASE), (90, 0.0)], N)       # the door gains
    regrip = C([(0, 0.0), (50, 0.0, EASE), (54, 1.0, FAST), (58, 0.0, EASE), (61, 0.8, FAST), (66, 0.0, EASE), (90, 0.0)], N)
    step = C([(0, 0.0), (36, 0.0, EASE), (40, 1.0, FAST), (45, 0.0, HIT), (90, 0.0)], N)
    glance = C([(0, 0.0, EASE), (72, 0.0, EASE), (77, 1.0, EASE), (84, 1.0, EASE), (88, 0.0, EASE), (90, 0.0)], N)
    trem = lambda fr: math.sin(fr * 2.7) * math.sin(fr * 1.1)
    T = DOOR_TRAVEL

    def f(fr):
        t = (fr - o) % N
        g, rg, st, gl, tr = tug(t), regrip(t), step(t), glance(t), trem(fr)
        slide = -0.012 * g
        p = fours(R, m, flex=-12 - 6 * g + 5 * tr, head_pitch=22 - 22 * g + 16 * rg, head_yaw=10 * gl + 22 * math.sin(rg * math.pi) * (1 if t < 58 else -1), dy=T + slide + 0.018, dz=0.003, sway=0.3 * tr + 0.6 * g)
        for s_, sg in (("L", 1), ("R", -1)):
            fo = p[f"foot.{s_}"]
            lift = st if s_ == ("R" if back else "L") else 0.0
            p[f"foot.{s_}"] = (fo[0] + 0.005 * sg, fo[1] + T + slide + 0.016 - 0.012 * lift, 0.010 * lift, fo[3], -20 + 16 * g + 14 * lift, 10)
            # forelegs stiff, braced forward, claws in
            # forelegs stiff and planted well forward of the raked-back body; they skid on the surge
            p[f"arm.{s_}"] = tuple(x + y for x, y in zip(p[f"arm.{s_}"], (0.003 * sg, T - 0.006 + 0.4 * slide, 0.0)))
        p.update(ears_d(-26 + 10 * g + 14 * gl, 10 + 8 * gl, -26 + 10 * g, -10))
        p.update(face(blink=0.5 * g + 0.2, mouth=0.3 + 0.2 * rg, twitch=0.0))
        p["jaw"] = (6 + 18 * rg, 0, 0)
        p["face.cheek_puff"] = 0.7 * g
        p.update(tail_ch(10 - 10 * g, 6, 10, 10 + 8 * tr, 10, 20 - 30 * g))
        return p

    drive(c, f)
    c.lags.update({"aim.head": 1.5, "ear_01.L": 2, "ear_01.R": 3})
    c.tail_lag = 2
    c.extras["cord"] = dict(far=(0, -(CORD_FAR + back * 0.08) + 0.12, CORD_H), back=back, mouth=True)
    c.extras["station"] = dict(kind="cord", far=(0, -(CORD_FAR + back * 0.08) + 0.12, CORD_H), mouth=True)
    c.events += [((26 + o) % N, "tug", {}), ((54 + o) % N, "regrip", {})]
    return c


def clip_door_pull():
    return door_clip("door_pull", 0)


def clip_door_pull_b():
    return door_clip("door_pull_b", 1)


def clip_door_hold():
    return door_hold_clip("door_hold", 0)


def clip_door_hold_b():
    return door_hold_clip("door_hold_b", 1)


# =================================================================================
# SLEEP (loop) — curled into a ball on the towel, nose tucked to the tail: the spine is a C in
# the ground plane (each segment yawed further round), paws tucked under the chin, the tail
# wrapped round the front. Slow breaths, an ear twitch, a dream (nose and whiskers), a kick.
# =================================================================================
SLEEP_YAWS = [-80, -38, 12, 66, 124]   # curl: spine segment headings (hips, spine_01, spine_02, chest, neck; deg, left = +)
SLEEP_DZ = -0.015                       # hips drop into the curl (audited: deeper sinks the belly through the towel)
SLEEP_HEAD_YAW = 140.0                  # the nose tucks round toward the haunch (>~150 makes the minimal-arc aim roll the head upside down)
SLEEP_TAIL = (0, 0, 0, -140, 0, -60)  # tail curve: wraps round the front of the ball (turning right)
SLEEP_TAIL_DIR = (0.45, 0.85, -0.28)    # tail root heads forward along the left flank


def sleep_pose(R, m, br=0.0, dream=0.0, kick=0.0, uncurl=0.0):
    F = Q.fours_keys(R, m)
    out = dict(F)
    k = 1 - uncurl
    yaws = SLEEP_YAWS
    for i, (n, yw) in enumerate(zip(Q.SPINE + ["neck"], yaws)):
        out["aim." + n] = rotz(head_dir(-8 * k + (5 * br if i in (2, 3) else 0), 0), yw * k) if k > 0 else F["aim." + n]
    out["aim.head"] = rotz(head_dir(8 * k + 4 * dream, 0), SLEEP_HEAD_YAW * k + 4 * br)
    t0 = F["aim.tail_01"]
    out["aim.tail_01"] = tuple(a + (b - a) * k for a, b in zip(t0, SLEEP_TAIL_DIR))
    hz = F["hips.loc"]
    out["hips.loc"] = (hz[0] + 0.010 * k, hz[1] + 0.010 * k, hz[2] + SLEEP_DZ * k + 0.0024 * br)
    for s, sg in (("L", 1), ("R", -1)):
        w = R.head(f"hand.{s}")
        tgt = Vector((0.030 + 0.006 * sg, 0.004 + 0.004 * sg, 0.016))
        out[f"arm.{s}"] = tuple(Vector(F[f"arm.{s}"]) * (1 - k) + (tgt - w) * k)
        out[f"handaim.{s}"] = (0.4, 0.3, -0.5) if k > 0.5 else F[f"handaim.{s}"]
        fo = F[f"foot.{s}"]
        kk = kick if s == "R" else 0.0
        out[f"foot.{s}"] = (fo[0] + 0.012 * k + 0.006 * kk, fo[1] - 0.010 * k + 0.022 * kk, 0.010 * kk, 30 * k * sg, -10 * k - 30 * kk, 4 * k + 20 * kk)
        out[f"knee.{s}"] = (0.9, -0.6, 0.4) if k > 0.5 else F[f"knee.{s}"]
    return out


def clip_sleep():
    R, m = RM()
    N = 300
    c = Clip("sleep", N)
    setup(c, "fours")
    br = C([(0, 0.0, EASE), (30, 1.0, EASE), (80, 0.0, EASE), (108, 0.9, EASE), (160, 0.0, EASE), (190, 1.1, EASE), (232, 0.0, EASE), (262, 1.0, EASE), (300, 0.0, EASE)], N)
    dream = C([(0, 0.0), (60, 0.0, EASE), (66, 1.0, EASE), (104, 1.0, EASE), (114, 0.0, EASE), (300, 0.0)], N)
    kick = C([(0, 0.0), (84, 0.0, EASE), (87, 1.0, FAST), (91, 0.1, EASE), (95, 0.9, FAST), (100, 0.0, EASE), (300, 0.0)], N)
    ear = pulse([150, 154], 2.5)

    def f(fr):
        b, dr, kk = br(fr), dream(fr), kick(fr)
        p = sleep_pose(R, m, br=b, dream=dr, kick=kk)
        p.update(ears_d(-24 + 20 * ear(fr % N), 18, -24, -18))   # ears laid back but not folded into the towel (audited)
        p.update(face(blink=1.0, mouth=0.04 + 0.04 * b, twitch=0.8 * dr * max(0.0, math.sin(fr * 1.3))))
        tb = SLEEP_TAIL
        p.update(tail_ch(tb[0], tb[1], tb[2], tb[3] + 10 * dr * math.sin(fr * 0.5), tb[4], tb[5] + 6 * b))
        return p

    drive(c, f)
    c.lags.update({"aim.head": 4, "aim.neck": 3})
    c.tail_lag = 3
    c.extras["noBlink"] = [[0, N / FPS]]
    c.extras.update(noPlant=True, seated=True)
    c.events += [(150, "ear_twitch", {}), (87, "kick", {})]
    c.extras["station"] = dict(kind="towel", size=(0.13, 0.014, 0.11))
    return c


# =================================================================================
# WAKE (one-shot, 7 s) — a sleepy beat (an ear flick, one eye cracks), the head lifts groggily and
# looks round; uncurls onto all fours; the big front stretch (paws walk forward, chest low, rump
# high, toes spread, held); a hind-leg stretch back; a huge yawn (head up, jaw wide, eyes
# squeezed, ears back, held); a wet-dog shake from the head down the spine to the tail (ears
# flapping); blink-blink, an alert sniff, a look left and right. Ends in the neutral fours pose.
# =================================================================================
def clip_wake():
    R, m = RM()
    N = 240
    c = Clip("wake", N, loop=False)
    setup(c, "fours")
    lift = C([(0, 0.0), (24, 0.0, EASE), (36, 1.0, EASE), (48, 0.8, EASE), (60, 1.0, EASE), (76, 0.9, EASE), (94, 0.0, EASE), (240, 0.0)], None)
    unc = C([(0, 0.0), (60, 0.0, EASE), (74, 0.2, EASE), (86, 0.5, EASE), (100, 1.04, EASE), (106, 1.0, EASE), (240, 1.0)], None)
    stretch = C([(0, 0.0), (110, 0.0, EASE), (122, 1.0, EASE), (136, 1.0, EASE), (144, 0.0, EASE), (240, 0.0)], None)
    hind = C([(0, 0.0), (140, 0.0, EASE), (148, 1.0, EASE), (156, 1.0, EASE), (162, 0.0, EASE), (240, 0.0)], None)
    yawn = C([(0, 0.0), (156, 0.0, EASE), (166, 1.0, EASE), (178, 1.0, EASE), (184, 0.0, FAST), (240, 0.0)], None)
    S0, S1 = 188, 210
    shake = lambda fr: (math.sin((fr - S0) * 2 * math.pi / 4.5) * min(1, (fr - S0) / 3) * max(0.0, 1 - (fr - S0) / (S1 - S0))) if S0 <= fr < S1 else 0.0
    look = C([(0, 0.0), (216, 0.0, EASE), (222, 1.0, EASE), (228, -1.0, EASE), (235, 0.0, EASE), (240, 0.0)], None)
    sniff = pulse([218, 221, 224], 1.5)
    flick = pulse([9, 40], 3)
    blinks = pulse([212, 216], 2)
    crack = C([(0, 1.0), (14, 1.0, EASE), (18, 0.5, EASE), (24, 1.0, EASE), (34, 0.6, EASE), (48, 0.8), (240, 0.8)], None)

    def f(fr):
        u, lf, st, hd, yw, sh, lk = unc(fr), lift(fr), stretch(fr), hind(fr), yawn(fr), shake(fr), look(fr)
        if u < 1:
            p = sleep_pose(R, m, uncurl=max(0.0, u), br=0.6 + 0.4 * math.sin(fr * 0.12) if fr < 24 else 0.0)
            k = 1 - max(0.0, u)
            p["aim.head"] = rotz(head_dir(-4 * k + 34 * lf * k, 0), SLEEP_HEAD_YAW * k - 30 * lf * k)
        else:
            p = fours(R, m, flex=-12 * st, head_pitch=-14 + 48 * yw + 14 * st + 6 * sh, head_yaw=40 * sh + 30 * lk, sway=2.0 * sh, dz=0.004 * st)
            if st > 0:
                for s_ in "LR":
                    p[f"arm.{s_}"] = tuple(x + y for x, y in zip(p[f"arm.{s_}"], (0, -0.030 * st, -0.004 * st)))
                    fo = p[f"foot.{s_}"]
                    p[f"foot.{s_}"] = fo[:4] + (14 * st, -14 * st)
                hz = p["hips.loc"]
                p["hips.loc"] = (hz[0], hz[1] + 0.008 * st, hz[2] + 0.008 * st)
                # chest low between the shoulders, rump high
                p["aim.chest"] = (0.0, -0.92, -0.38 * st - 0.1)
                p["aim.spine_02"] = (0.0, -0.95, -0.25 * st)
            if hd > 0:
                fo = p["foot.R"]
                p["foot.R"] = (fo[0], fo[1] + 0.026 * hd, 0.010 * hd, fo[3], -34 * hd, -20 * hd)
                hz = p["hips.loc"]
                p["hips.loc"] = (hz[0] + 0.003 * hd, hz[1] - 0.004 * hd, hz[2])
        p.update(ears_d(-30 * (1 - min(u, 1.0)) + 34 * sh - 28 * yw + 30 * flick(fr) + 10 * lf, 14, -30 * (1 - min(u, 1.0)) - 34 * sh - 28 * yw + 10 * lf, -14))
        p.update(face(blink=max(crack(fr) * (1 - min(u, 1.0)) + 0.6 * st * (1 - u if u < 1 else 0), yw, blinks(fr)), mouth=1.0 * yw, twitch=sniff(fr)))
        p.update(tail_ch(-6 - 4 * st, 30 * sh, 6, 50 * sh, 8, 70 * sh))
        if u < 1:
            k = 1 - max(0.0, u)
            tb = SLEEP_TAIL
            p.update(tail_ch(tb[0] * k, tb[1] * k, tb[2] * k + 6 * (1 - k), tb[3] * k, tb[4] * k, tb[5] * k))
        p["jaw"] = (24 * yw, 0, 0)
        return p

    drive(c, f, loop=False)
    c.lags.update({"aim.head": 1.2, "aim.neck": 1.0, "aim.chest": 2, "aim.spine_02": 3, "aim.spine_01": 4, "ear_01.L": 1, "ear_01.R": 1.5})
    c.tail_lag = 1.5
    c.extras["noBlink"] = [[0, 216 / FPS]]
    c.events += [(100, "stand", {}), (166, "yawn", {}), (S0, "shake", {})]
    c.extras["station"] = dict(kind="towel", size=(0.13, 0.014, 0.11))
    return c


CLIPS = [clip_eat, clip_eat_b, clip_eat_c, clip_dry, clip_lookout, clip_rope_lower, clip_rope_haul, clip_rope_lower_b, clip_rope_haul_b,
         clip_scrub, clip_sweep, clip_tip_bin, clip_door_pull, clip_door_pull_b, clip_door_hold, clip_door_hold_b, clip_sleep, clip_wake]
