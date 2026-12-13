"""Wok unit clips, §20b quadruped rats (animation track; SPEC §16, §18, §20b). Owner: claude/kitchen-animation-wok.

ROUGH FIRST PASS on rat v2 (character af232c7): reared work clips that start and end near the
neutral reared pose, hind feet planted, action in the spine, shoulders, both front paws together,
head, ears and tail. Cooperative tools are crews: the LEAD clip carries the tool frame, and the
PARTNER clip is body rhythm only (the director IKs the partner's paws to socket_grip_<g>).
The upright v1 clips (and their audit tool) are in git history before this commit.

Station (Blender armature axes of the rat's root: -Y forward, +X the rat's left, +Z up):
  chef and taster stand side by side on the crate (places wok_crate / crate_taster in wok.json),
  each WOK ahead of the wok centre, the taster PARTNER_AT in the chef's root space.
  The wok rim is RIM above the crate top (props: crate = rim - 0.07); wok surface from props_cook.
  v2 reared: paws ~0.085 up, ~0.016 ahead of the root, reach ~3 cm; nose ~0.10 up.

Clips (meta.posture = reared unless noted):
  chef      wok_stir (lead, loop, spoon), wok_fold (lead, loop), slide_out (lead), wok_oil (dish),
            wok_sniff, chef_react, wok_hold (loop, idle with paws on the rim), pour (lead, egg_bowl)
  partners  wok_stir_partner, wok_fold_partner, slide_out_partner, pour_help (body rhythm)
  taster    taste_lead (carries the spoon's bowl end to his own mouth) + taste_partner (the chef
            steadies the handle), wok_tip (dish of scallion whites), plate_tip (lead, plate)
            + plate_tip_partner, plate_catch (lead, plate) + plate_catch_partner
  seasoner  pinch_take_cellar, pinch_take_jar, wok_pinch
"""
import math
from mathutils import Vector
import anim_lib as L
from anim_lib import Clip, Curve
from anim_common import FAST, EASE, HIT
# shared §20b posture helpers authored by the eggs unit (Body, paws, ears, twitch, setup, Q_tool);
# asked the lead to hoist them into anim_common
from anim_clips_eggs import Body, paws, ears, twitch, setup, Q_tool

# ------------------------------------------------------------------ station + props (named, §21)
WOK = 0.188            # rat root -> wok centre (both crate spots)
WOK_Y = -0.007         # wok origin below the crate top
WOK_R, WOK_DEPTH, WOK_FB, WOK_T = 0.14, 0.075, 0.055, 0.0018
RIM = WOK_Y + WOK_DEPTH + 0.0008
PARTNER_AT = (0.070, 0.0)   # taster in the chef's root space (left, forward)
SPOON_BOWL = 0.110     # dyn_spoon grip -> socket_bowl
SPOON_PAW = 0.004      # lead paws on the handle this far toward the butt from the grip origin
BOWL_CLEAR = 0.011
DISH_R = 0.03          # 'dish' stand-in (oil, scallion whites)
EGG_BOWL_R, EGG_BOWL_H = 0.0705, 0.062
PLATE_R = 0.06
LINE_L = PARTNER_AT[0] * 0.5   # crew tools run up the middle between the two rats


def R3(f, l=0.0, z=0.0):
    return Vector((l, -f, z))


def wok_z(f, l=0.0, wok=WOK):
    d = math.hypot(wok - f, l) + 0.0022
    s = max(0.0, (d - WOK_FB) / (WOK_R - WOK_FB))
    return WOK_Y + WOK_T + WOK_DEPTH * min(s, 1.05) ** 1.7


def rim_f(l, wok=WOK):
    return wok - math.sqrt(max(WOK_R * WOK_R - l * l, 0.0))


def wok_extras(c, wok=WOK):
    c.extras["wok"] = dict(center=[wok, 0.0], y=WOK_Y, r=WOK_R, depth=WOK_DEPTH, rim=RIM, flat=WOK_FB)


def body_fn(c, fn):
    """drive every posture channel from fn(frame) -> B.rear(...) dict"""
    for k in fn(0):
        c.fn(k, (lambda fr, k=k: fn(fr)[k]))


def paw_pair(R, p, sep=0.008, h=((-40, 0, 80), (-40, 0, -80))):
    p = Vector(p)
    return paws(R, (p.x - sep, p.y, p.z), (p.x + sep, p.y, p.z), hand_R=h[0], hand_L=h[1])


def paws_on_tool(c, R, tool, along=SPOON_PAW, sep=0.007):
    """both paws on the handle (tool frame +Y = tip), a little toward the butt from the grip"""
    def side(s):
        def f(fr):
            t = tool(fr)
            p, q = Vector(t[:3]), L.E(*t[3:6])
            a = along + (0.0 if s == "R" else 0.0)
            pt = p + q @ Vector((0.0, a, 0.0)) + Vector((-sep if s == "R" else sep, 0, 0.0))
            return tuple(pt + Vector((0, 0.002, 0.004)) - R.head(f"hand.{s}"))
        return f
    c.fn("arm.R", side("R"))
    c.fn("arm.L", side("L"))
    c.poses([(0, {"hand.R": (-30, 0, 70), "hand.L": (-30, 0, -70), "elbow.R": (-0.6, 0.3, -1), "elbow.L": (0.6, 0.3, -1), "curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])


def spoon_frame(bowl, paw):
    """tool tuple: spoon bowl at `bowl`, handle running back through the paws at `paw`"""
    B, P = Vector(bowl), Vector(paw)
    d = (B - P).normalized()
    return Q_tool(B - d * SPOON_BOWL, d)


def vessel_frame(back, tilt, yaw, R, H):
    """vessel tool tuple: base frame whose +Y is the vessel's up. The rats hold its NEAR (back) rim,
    at `back`; the vessel reaches out over the wok and tips `tilt` deg forward about that rim, so the
    far lip goes down and pours (a big vessel can't be lifted from behind: arms reach ~3 cm)."""
    q = L.E(0, 0, yaw) @ L.E(tilt, 0, 0)
    up, front = q @ Vector((0, 0, 1)), q @ Vector((0, -1, 0))
    base = Vector(back) - up * H + front * R
    F = L.frame_from(up, front)
    F0 = L.frame_from(Vector((0, -1, 0)), Vector((0, 0, 1)))
    qq = (F @ F0.transposed()).to_quaternion()
    return tuple(base) + tuple(math.degrees(a) for a in qq.to_euler("XYZ"))


def vessel_point(t, local):
    q = L.E(*t[3:6]) @ L.TOOL_F0
    return Vector(t[:3]) + q @ Vector(local)


def face_work(c, N, blinks=(), effort=()):
    keys = [(0, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.0})]
    for f in blinks:
        keys += [(f - 2, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (f, {"face.blink_L": 1.0, "face.blink_R": 1.0}, FAST), (f + 3, {"face.blink_L": 0.0, "face.blink_R": 0.0})]
    for f in effort:
        keys += [(f - 3, {"face.mouth_open": 0.0}), (f, {"face.mouth_open": 0.3}), (f + 4, {"face.mouth_open": 0.0})]
    c.poses(sorted(keys, key=lambda k: k[0]))


# =================================================================================
# wok_stir (crew lead, loop 40 f) + wok_stir_partner: the spoon runs up the middle between the
# two reared rats; push away is heavy (both lean in, paws drive down the handle), pull back quick;
# the bowl draws a fan across the near slope. The tails counterbalance; the partner lags.
# =================================================================================
ST_N = 40


def _st_phase(f, N=ST_N):
    u = (f % N) / N
    # push 0..0.6 (slow), pull 0.6..1 (quick); two strokes alternating left/right per loop
    stroke = 0 if u < 0.5 else 1
    v = (u % 0.5) / 0.5
    push = v < 0.62
    k = (v / 0.62) if push else (v - 0.62) / 0.38
    k = 0.5 - 0.5 * math.cos(math.pi * k)
    return stroke, push, k


def _st_bowl(f, N=ST_N, depth=1.0, fan=0.022):
    stroke, push, k = _st_phase(f, N)
    side = fan if stroke == 0 else -fan
    near, far = 0.112, 0.148
    if push:
        fw = near + (far - near) * k
        l = LINE_L + side * (0.2 + 0.8 * k)
        lift = 0.0
    else:
        fw = far + (near - far) * k
        l = LINE_L + side * (1.0 - k) - side * 0.2 * k
        lift = 0.012 * math.sin(math.pi * k) * depth
    return R3(fw, l, wok_z(fw, l - 0.0) + BOWL_CLEAR + lift)


def _st_paw(f, N=ST_N):
    stroke, push, k = _st_phase(f, N)
    e = k if push else 1 - k
    return R3(0.030 + 0.010 * e, LINE_L - 0.004, 0.090 - 0.008 * e)


def _st_effort(f, lag=0.0, N=ST_N):
    stroke, push, k = _st_phase(f - lag, N)
    return math.sin(math.pi * k) if push else 0.0


def _st_body(B, f, lag, mirror=1.0, N=ST_N, heavy=1.0):
    e = _st_effort(f, lag, N)
    stroke, push, k = _st_phase(f - lag, N)
    lat = (1 if stroke == 0 else -1) * (k if push else 1 - k)
    return B.rear(lean=26 + 10 * e * heavy, curl=2 + 3 * e, yaw=(12 + 4 * lat) * mirror, side=-3 * lat * mirror, head=-22 - 6 * e, head_yaw=-4 * mirror,
                  dz=-0.002 - 0.004 * e * heavy, dy=-0.004 * e, tail=dict(sway=-0.3 * lat * mirror, lift=0.1 * e), feet={"L": (4 * e, 0), "R": (4 * e, 0)})


def _stir(name, N, heavy, partner):
    B = Body()
    R = B.R
    c = Clip(name, N)
    setup(c, "reared")
    if not partner:
        c.tool_side, c.tool_name = "R", "spoon"
        tool = lambda fr: spoon_frame(_st_bowl(fr, N, depth=1 / heavy), _st_paw(fr, N))
        c.fn("tool", tool)
        paws_on_tool(c, R, tool)
        c.extras["crew"] = dict(partnerAt=PARTNER_AT, grips=[1, 2])
    else:
        c.poses([(0, paw_pair(R, R3(0.030, -LINE_L, 0.084)))])
    mirror = -1.0 if partner else 1.0
    body_fn(c, lambda fr: _st_body(B, fr, 2.5 if partner else 0.0, mirror, N, heavy))
    ears(c, [(0, (8, 0), (8, 0)), (N // 4, (-6, 4), (-6, 4)), (N // 2, (8, 0), (8, 0)), (3 * N // 4, (-6, 4), (-6, 4))])
    twitch(c, [N // 2 + 3])
    face_work(c, N, blinks=[N - 6], effort=[N // 4, 3 * N // 4])
    c.events += [(2, "contact", {})]
    wok_extras(c)
    return c


def wok_stir():
    return _stir("wok_stir", ST_N, 1.0, False)


def wok_stir_partner():
    return _stir("wok_stir_partner", ST_N, 1.0, True)


def wok_fold():
    return _stir("wok_fold", 56, 1.6, False)


def wok_fold_partner():
    return _stir("wok_fold_partner", 56, 1.6, True)


# =================================================================================
# wok_hold (loop 120 f): idle on the crate between jobs, front paws resting on the wok rim, peering
# in; a nose twitch, a glance to his partner, ears flick.
# =================================================================================
def wok_hold():
    B = Body()
    R = B.R
    N = 120
    c = Clip("wok_hold", N)
    setup(c, "reared")
    rim = R3(rim_f(0.0) + 0.006, 0.0, RIM + 0.004)
    c.poses([(0, paw_pair(R, rim, h=((10, 0, 80), (10, 0, -80))))])
    P = lambda **k: B.rear(lean=28, **k)
    c.poses([(0, P(head=-20), EASE), (40, P(head=-24, head_yaw=4), EASE), (60, P(head=-8, head_yaw=34, yaw=6, tail=dict(sway=0.2)), EASE), (84, P(head=-10, head_yaw=30, yaw=5), EASE), (100, P(head=-22), EASE)])
    ears(c, [(0, (6, 0), (6, 0)), (58, (14, 2), (-4, 2)), (90, (8, 0), (8, 0))])
    twitch(c, [20, 24, 70, 74])
    face_work(c, N, blinks=[52, 108])
    wok_extras(c)
    return c


# =================================================================================
# vessel tip (one-shot): both paws under/behind a small dish, carried over the rim, tipped off the
# front lip in a slow ribbon, a quick flick upright, back. Used for the oil (chef) and the
# scallion whites (taster).
# =================================================================================
def _tip(name):
    B = Body()
    R = B.R
    N = 72
    c = Clip(name, N, loop=False)
    setup(c, "reared")
    c.tool_side, c.tool_name = "R", "dish"
    lip = Curve([(0, (0.024, 0.0, 0.088), EASE), (10, (0.020, 0.0, 0.092), EASE), (22, (0.040, 0.0, RIM + 0.022), "auto"), (46, (0.042, -0.004, RIM + 0.024), EASE), (52, (0.038, -0.004, RIM + 0.026), FAST), (72, (0.024, 0.0, 0.088), EASE)])
    tilt = Curve([(0, 0, EASE), (10, -6, EASE), (22, 14, "auto"), (28, 42, EASE), (46, 50, EASE), (51, -8, FAST), (56, 4, "auto"), (62, 0, EASE)])
    tool = lambda fr: vessel_frame(R3(*lip(fr)), tilt(fr), 0.0, DISH_R, DISH_R * 0.95)
    c.fn("tool", tool)

    def pawf(s):
        def f(fr):
            t = tool(fr)
            pt = vessel_point(t, ((0.008 if s == "L" else -0.008), DISH_R * 0.9, -DISH_R * 0.98))
            return tuple(pt + Vector((0, 0.002, 0.003)) - R.head(f"hand.{s}"))
        return f
    c.fn("arm.R", pawf("R"))
    c.fn("arm.L", pawf("L"))
    c.poses([(0, {"hand.R": (-60, 0, 80), "hand.L": (-60, 0, -80), "elbow.R": (-0.6, 0.3, -1), "elbow.L": (0.6, 0.3, -1)})])
    P = lambda **k: B.rear(**k)
    c.poses([(0, P(lean=14, head=-12), EASE), (10, P(lean=8, head=-6, dz=0.002), EASE), (22, P(lean=30, head=-26, dz=-0.003, dy=-0.004), "auto"),
             (30, P(lean=34, head=-30, dz=-0.004, dy=-0.005, tail=dict(lift=0.1)), EASE), (46, P(lean=34, head=-28, yaw=-8, dz=-0.004, dy=-0.005), EASE),
             (52, P(lean=28, head=-16, dz=-0.002, tail=dict(sway=0.2)), FAST), (60, P(lean=22, head=-14, head_roll=6), "auto"), (72, P(lean=14, head=-12), EASE)])
    ears(c, [(0, (4, 0), (4, 0)), (10, (-8, 4), (-8, 4)), (28, (12, 0), (12, 0)), (52, (-10, 4), (-8, 4), FAST), (64, (4, 0), (4, 0))])
    twitch(c, [60, 64])
    face_work(c, N, blinks=[56])
    c.events += [(28, "contact", {}), (50, "drained", {})]
    wok_extras(c)
    return c


def wok_oil():
    return _tip("wok_oil")


def wok_tip():
    return _tip("wok_tip")


# =================================================================================
# pour (crew lead) + pour_help: the real egg bowl (r 0.07) is lifted by its near rim between the two
# rats; its far lip rests over the wok rim and they tip it by raising the near side; the egg pours.
# =================================================================================
def _crew_vessel(name, N, R_, H_, lipk, tiltk, partner, tool_name, events, lean_k=1.0):
    B = Body()
    R = B.R
    c = Clip(name, N, loop=False)
    setup(c, "reared")
    lip, tilt = Curve(lipk), Curve(tiltk)
    tool = lambda fr: vessel_frame(R3(*lip(fr)), tilt(fr), 0.0, R_, H_)
    tt = Curve(tiltk)
    if not partner:
        c.tool_side, c.tool_name = "R", tool_name
        c.fn("tool", tool)

        def pawf(s):
            def f(fr):
                t = tool(fr)
                a = math.radians(172 if s == "L" else 188)
                pt = vessel_point(t, (R_ * math.sin(a), H_ * 0.95, R_ * math.cos(a)))
                return tuple(pt + Vector((0, 0.002, 0.003)) - R.head(f"hand.{s}"))
            return f
        c.fn("arm.R", pawf("R"))
        c.fn("arm.L", pawf("L"))
        c.extras["crew"] = dict(partnerAt=PARTNER_AT, grips=[0, 1])
    else:
        c.poses([(0, paw_pair(R, R3(0.030, -LINE_L * 0.5, 0.086)))])
    c.poses([(0, {"hand.R": (-50, 0, 80), "hand.L": (-50, 0, -80), "elbow.R": (-0.6, 0.3, -1), "elbow.L": (0.6, 0.3, -1)})])
    m = -1.0 if partner else 1.0
    tall = lip_tall = (lambda fr: max(0.0, Curve(lipk)(fr)[2] - 0.088))
    body_fn(c, lambda fr: (lambda e, h: B.rear(lean=16 + 16 * e * lean_k - 200 * h, curl=2 * e, yaw=8 * m, head=-14 - 12 * e, head_yaw=-6 * m, dz=-0.004 * e + 0.9 * h, dy=-0.004 * e,
                                             tail=dict(lift=0.12 * e, sway=0.1 * m), feet={"L": (5 * e + 900 * h, -300 * h), "R": (5 * e + 900 * h, -300 * h)}))(min(1.0, max(0.0, tt(fr - (2 if partner else 0)) / 60.0)), tall(fr)))
    ears(c, [(0, (4, 0), (4, 0)), (N // 3, (12, 2), (12, 2)), (2 * N // 3, (-8, 4), (-8, 4)), (N, (4, 0), (4, 0))])
    face_work(c, N, blinks=[N - 10], effort=[N // 3])
    c.events += events
    wok_extras(c)
    return c


POUR_N = 100
POUR_LIP = [(0, (0.022, LINE_L, 0.100), EASE), (16, (0.026, LINE_L, 0.106), EASE), (30, (0.028, LINE_L, 0.108), EASE), (72, (0.030, LINE_L, 0.110), EASE),
            (80, (0.030, LINE_L, 0.113), FAST), (86, (0.030, LINE_L, 0.109), FAST), (100, (0.022, LINE_L, 0.100), EASE)]
POUR_TILT = [(0, 0, EASE), (16, 2, EASE), (30, 16, "auto"), (40, 16, EASE), (72, 34, EASE), (80, 40, FAST), (86, 33, FAST), (92, 40, FAST), (100, 0, EASE)]


def pour():
    return _crew_vessel("pour", POUR_N, EGG_BOWL_R, EGG_BOWL_H, POUR_LIP, POUR_TILT, False, "egg_bowl", [(34, "contact", {}), (90, "drained", {})])


def pour_help():
    return _crew_vessel("pour_help", POUR_N, EGG_BOWL_R, EGG_BOWL_H, POUR_LIP, POUR_TILT, True, "egg_bowl", [])


# plates (crew): tip the scrambled egg back into the wok, and the catch from the slide-out
PLATE_TIP_LIP = [(0, (0.030, LINE_L, 0.084), EASE), (16, (0.040, LINE_L, RIM + 0.016), EASE), (36, (0.044, LINE_L, RIM + 0.018), "auto"), (44, (0.044, LINE_L, RIM + 0.020), FAST), (64, (0.030, LINE_L, 0.084), EASE)]
PLATE_TIP_TILT = [(0, 0, EASE), (16, 2, EASE), (34, 28, "auto"), (40, 36, FAST), (46, 30, FAST), (56, 6, "auto"), (64, 0, EASE)]


def plate_tip():
    return _crew_vessel("plate_tip", 64, PLATE_R, 0.008, PLATE_TIP_LIP, PLATE_TIP_TILT, False, "plate", [(38, "release", {}), (40, "contact", {}), (52, "landed", {})], 0.8)


def plate_tip_partner():
    return _crew_vessel("plate_tip_partner", 64, PLATE_R, 0.008, PLATE_TIP_LIP, PLATE_TIP_TILT, True, "plate", [], 0.8)


SLIDE_REL = 52
CATCH = SLIDE_REL + 15
CATCH_LIP = [(0, (0.028, LINE_L, 0.080), EASE), (CATCH - 8, (0.032, LINE_L, 0.084), EASE), (CATCH, (0.034, LINE_L, 0.086), EASE), (CATCH + 3, (0.030, LINE_L, 0.074), HIT), (CATCH + 10, (0.030, LINE_L, 0.082), "auto"), (96, (0.028, LINE_L, 0.080), EASE)]
CATCH_TILT = [(0, -2, EASE), (CATCH, -2, EASE), (CATCH + 3, 6, HIT), (CATCH + 10, -3, "auto"), (96, -2, EASE)]


def plate_catch():
    return _crew_vessel("plate_catch", 96, PLATE_R, 0.008, CATCH_LIP, CATCH_TILT, False, "plate", [(CATCH, "catch", {}), (CATCH, "contact", {})], 0.4)


def plate_catch_partner():
    return _crew_vessel("plate_catch_partner", 96, PLATE_R, 0.008, CATCH_LIP, CATCH_TILT, True, "plate", [], 0.4)


# =================================================================================
# slide_out (crew lead) + slide_out_partner: two gathering pushes up the near wall, a crouch, and a
# heave-flick over the rim (release) that sends the egg toward the plate crew behind; recover.
# =================================================================================
def _slide(name, partner):
    B = Body()
    R = B.R
    N = 90
    rel = SLIDE_REL
    c = Clip(name, N, loop=False)
    setup(c, "reared")
    bk = Curve([(0, (0.148, LINE_L, 0.0), EASE), (12, (0.110, LINE_L + 0.010, 0.004), "auto"), (18, (0.140, LINE_L, 0.0), EASE), (30, (0.106, LINE_L + 0.012, 0.004), "auto"),
                (38, (0.146, LINE_L, 0.0), EASE), (rel - 4, (0.104, LINE_L + 0.012, 0.004), EASE), (rel + 3, (0.090, LINE_L + 0.016, 0.040), FAST), (rel + 12, (0.098, LINE_L + 0.010, 0.030), EASE),
                (rel + 26, (0.120, LINE_L, 0.0), EASE), (N, (0.120, LINE_L, 0.0), EASE)])
    lift_e = Curve([(0, 0.0), (rel - 6, 0.0, EASE), (rel - 2, -0.6, EASE), (rel + 3, 1.0, FAST), (rel + 12, 0.6), (rel + 26, 0.0, EASE), (N, 0.0)])
    push_e = Curve([(0, 0.0), (8, 1.0), (14, 0.0), (26, 1.0), (32, 0.0), (rel - 6, 1.0), (rel + 26, 0.0), (N, 0.0)])

    def bowl(fr):
        fw, l, lift = bk(fr)
        return R3(fw, l, wok_z(fw, l) + BOWL_CLEAR + lift)

    def paw(fr):
        e = lift_e(fr)
        return R3(0.032 - 0.004 * e, LINE_L - 0.004, 0.088 + 0.006 * e)

    if not partner:
        c.tool_side, c.tool_name = "R", "spoon"
        tool = lambda fr: spoon_frame(bowl(fr), paw(fr))
        c.fn("tool", tool)
        paws_on_tool(c, R, tool)
        c.extras["crew"] = dict(partnerAt=PARTNER_AT, grips=[1, 2])
    else:
        c.poses([(0, paw_pair(R, R3(0.030, -LINE_L, 0.084)))])
    m = -1.0 if partner else 1.0
    lag = 2.5 if partner else 0.0
    body_fn(c, lambda fr: (lambda e, p: B.rear(lean=26 + 8 * p - 14 * max(e, 0) + 6 * min(e, 0) * -1, curl=2 + 2 * p, yaw=12 * m, head=-22 + 16 * max(e, 0), head_yaw=-4 * m,
                                            dz=-0.003 * p + 0.004 * max(e, 0) - 0.006 * max(-e, 0), tail=dict(lift=0.15 * max(e, 0), sway=-0.2 * m * max(e, 0)),
                                            feet={"L": (8 * max(e, 0), 0), "R": (8 * max(e, 0), 0)}))(lift_e(fr - lag), push_e(fr - lag)))
    ears(c, [(0, (6, 0), (6, 0)), (rel - 4, (10, 2), (10, 2)), (rel + 3, (-16, 8), (-14, 8), FAST), (rel + 18, (8, 0), (8, 0)), (N, (4, 0), (4, 0))])
    twitch(c, [rel + 20, rel + 24])
    face_work(c, N, blinks=[rel + 4], effort=[8, 26, rel - 3])
    if not partner:
        c.events += [(rel, "release", {}), (rel, "contact", {})]
    wok_extras(c)
    return c


def slide_out():
    return _slide("slide_out", False)


def slide_out_partner():
    return _slide("slide_out_partner", True)


# =================================================================================
# wok_sniff: paws on the rim, a small rise, lean over the steam, four quick sniffs (nose pulses
# with the head), a big inhale (chest up, eyes shut), a slow happy sway, settle.
# =================================================================================
def wok_sniff():
    B = Body()
    R = B.R
    N = 84
    c = Clip("wok_sniff", N, loop=False)
    setup(c, "reared")
    rim = R3(rim_f(0.0) + 0.006, 0.0, RIM + 0.004)
    c.poses([(0, paw_pair(R, rim, h=((10, 0, 80), (10, 0, -80))))])
    P = lambda **k: B.rear(**k)
    keys = [(0, P(lean=26, head=-18), EASE), (8, P(lean=20, head=-8, dz=0.003), EASE), (18, P(lean=36, head=-30, dy=-0.004, dz=-0.002, tail=dict(lift=0.1)), "auto")]
    for i, f in enumerate((21, 24.5, 28, 31.5)):
        keys += [(f, P(lean=36, head=-30, dy=-0.004, dz=-0.002)), (f + 1.5, P(lean=36, head=-24, dy=-0.0045, dz=-0.0015), FAST)]
    keys += [(42, P(lean=18, curl=-3, head=4, dz=0.004, tail=dict(lift=0.2, curl=0.3)), EASE), (54, P(lean=18, curl=-3, head=8, head_roll=8, dz=0.004), EASE),
             (62, P(lean=18, head=6, head_roll=-6, dz=0.003), EASE), (72, P(lean=24, head=-12, dz=-0.002), "auto"), (N, P(lean=26, head=-18), EASE)]
    c.poses(keys)
    ears(c, [(0, (4, 0), (4, 0)), (18, (16, 0), (16, 0)), (42, (-10, 6), (-10, 6)), (60, (-4, 4), (-4, 4)), (N, (4, 0), (4, 0), EASE)])
    twitch(c, [22, 25.5, 29, 32.5])
    c.poses([(0, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.0}), (38, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (42, {"face.blink_L": 1.0, "face.blink_R": 1.0}),
             (62, {"face.blink_L": 1.0, "face.blink_R": 1.0}), (66, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.2}), (72, {"face.mouth_open": 0.0})])
    c.events += [(42, "inhale", {})]
    c.extras["noBlink"] = [[36 / L.FPS, 68 / L.FPS]]
    wok_extras(c)
    return c


# =================================================================================
# taste (crew; the cute reversal): the taster is the lead and carries the spoon's bowl end up to
# his own mouth (tool frame), the chef steadies the handle (partner, paws IK'd to grip 0). A sip,
# a beat with the eyes shut, then ears up, a nose twitch and a happy hop. chef_react: body only.
# =================================================================================
TASTE_N = 120
T_SIP, T_VERDICT = 50, 76


def taste_lead():
    B = Body()
    R = B.R
    c = Clip("taste_lead", TASTE_N, loop=False)
    setup(c, "reared")
    c.tool_side, c.tool_name = "R", "spoon"
    mouth = (0.040, 0.0, 0.094)
    bk = Curve([(0, (0.130, -0.020, None)), (14, (0.128, -0.022, None)), (22, (0.090, -0.020, RIM + 0.020)), (34, (0.050, -0.004, 0.090)), (T_SIP, mouth), (T_SIP + 8, mouth),
                (T_SIP + 16, (0.060, -0.010, 0.086)), (100, (0.120, -0.024, None)), (TASTE_N, (0.130, -0.020, None))] and
               [(f, (p[0], p[1], p[2] if p[2] is not None else wok_z(p[0], p[1]) + BOWL_CLEAR), EASE) for f, p in
                [(0, (0.130, -0.020, None)), (14, (0.128, -0.022, None)), (22, (0.090, -0.020, RIM + 0.020)), (34, (0.050, -0.004, 0.090)), (T_SIP, mouth), (T_SIP + 8, mouth),
                 (T_SIP + 16, (0.060, -0.010, 0.086)), (100, (0.120, -0.024, None)), (TASTE_N, (0.130, -0.020, None))]], None)
    pk = Curve([(0, (0.030, -0.030, 0.090), EASE), (22, (0.030, -0.034, 0.080), EASE), (T_SIP, (0.012, -0.050, 0.060), EASE), (T_SIP + 16, (0.020, -0.044, 0.070), EASE), (TASTE_N, (0.030, -0.030, 0.090), EASE)])
    tool = lambda fr: spoon_frame(R3(*bk(fr)), R3(*pk(fr)))
    c.fn("tool", tool)

    def pawf(s):
        def f(fr):
            t = tool(fr)
            p, q = Vector(t[:3]), L.E(*t[3:6])
            pt = p + q @ Vector((0.0, -0.075, 0.0)) + Vector((0.006 if s == "L" else -0.006, 0, 0))  # paws near the bowl end
            return tuple(pt + Vector((0, 0.002, 0.004)) - R.head(f"hand.{s}"))
        return f
    c.fn("arm.R", pawf("R"))
    c.fn("arm.L", pawf("L"))
    c.poses([(0, {"hand.R": (-30, 0, 70), "hand.L": (-30, 0, -70), "elbow.R": (-0.6, 0.3, -1), "elbow.L": (0.6, 0.3, -1)})])
    P = lambda **k: B.rear(**k)
    c.poses([(0, P(lean=24, head=-18), EASE), (14, P(lean=30, head=-24, dy=-0.003), EASE), (34, P(lean=14, head=-10, yaw=-6), "auto"), (44, P(lean=12, head=-14, head_yaw=-4, dz=0.0), EASE),
             (T_SIP, P(lean=16, head=-20, head_yaw=-6, dy=-0.002), EASE), (T_SIP + 8, P(lean=16, head=-18, head_yaw=-6), EASE), (T_SIP + 14, P(lean=10, curl=-2, head=-4, head_roll=6), "auto"),
             (T_VERDICT - 2, P(lean=10, head=-6, head_roll=-6, dz=-0.004), EASE), (T_VERDICT + 4, P(lean=6, curl=-3, head=10, dz=0.022, tail=dict(lift=-0.2, sway=0.2), feet={"L": (20, -10, 0.018), "R": (20, -10, 0.018)}), FAST),
             (T_VERDICT + 9, P(lean=10, head=4, dz=-0.004, feet={"L": (0, 0, 0.0), "R": (0, 0, 0.0)}), HIT), (T_VERDICT + 16, P(lean=8, head=6, head_yaw=30, tail=dict(curl=0.4)), "auto"),
             (TASTE_N, P(lean=24, head=-18), EASE)])
    ears(c, [(0, (4, 0), (4, 0)), (T_SIP, (8, 2), (8, 2)), (T_VERDICT - 2, (-8, 4), (-8, 4)), (T_VERDICT + 3, (22, -2), (22, -2), FAST), (T_VERDICT + 20, (10, 0), (10, 0)), (TASTE_N, (4, 0), (4, 0), EASE)])
    twitch(c, [30, 34, T_VERDICT + 2, T_VERDICT + 6, T_VERDICT + 10])
    c.poses([(0, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.0}), (T_SIP - 4, {"face.mouth_open": 0.0}), (T_SIP, {"face.mouth_open": 0.6}), (T_SIP + 6, {"face.mouth_open": 0.1}),
             (T_SIP + 9, {"face.mouth_open": 0.4}), (T_SIP + 12, {"face.mouth_open": 0.0}), (T_SIP + 10, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (T_SIP + 14, {"face.blink_L": 1.0, "face.blink_R": 1.0}),
             (T_VERDICT - 1, {"face.blink_L": 1.0, "face.blink_R": 1.0}), (T_VERDICT + 2, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.3}, FAST), (T_VERDICT + 12, {"face.mouth_open": 0.0})])
    c.events += [(16, "dip", {}), (18, "contact", {}), (T_SIP, "taste", {}), (T_VERDICT, "verdict", {})]
    c.extras["noBlink"] = [[(T_SIP + 10) / L.FPS, (T_VERDICT + 4) / L.FPS]]
    c.extras["crew"] = dict(partnerAt=(-PARTNER_AT[0], 0.0), grips=[0])
    wok_extras(c)
    return c


def _react(name, steady):
    B = Body()
    R = B.R
    c = Clip(name, TASTE_N, loop=False)
    setup(c, "reared")
    if not steady:
        c.poses([(0, paw_pair(R, R3(0.020, 0.0, 0.080)))])
    else:
        c.poses([(0, paw_pair(R, R3(0.030, LINE_L * 0.6, 0.086)))])
    P = lambda **k: B.rear(**k)
    c.poses([(0, P(lean=14, head=-10, yaw=14, head_yaw=10), EASE), (30, P(lean=18, head=-6, yaw=16, head_yaw=14, side=4), EASE), (T_SIP, P(lean=10, head=-2, yaw=16, head_yaw=16, dz=0.004, feet={"L": (8, 0), "R": (8, 0)}), EASE),
             (T_VERDICT - 2, P(lean=10, head=0, yaw=16, head_yaw=16, dz=0.005, feet={"L": (9, 0), "R": (9, 0)}), EASE), (T_VERDICT + 2, P(lean=16, head=-8, yaw=14, dz=-0.006), FAST),
             (T_VERDICT + 8, P(lean=0, curl=-4, head=14, yaw=10, head_yaw=10, dz=0.012, tail=dict(lift=0.3, curl=0.4), feet={"L": (16, -6, 0.008), "R": (16, -6, 0.008)}), FAST),
             (T_VERDICT + 14, P(lean=4, curl=-3, head=10, yaw=10, dz=-0.002, feet={"L": (0, 0, 0.0), "R": (0, 0, 0.0)}), HIT), (T_VERDICT + 24, P(lean=6, head=6, yaw=10, head_roll=8), "auto"),
             (T_VERDICT + 30, P(lean=8, head=-4, yaw=10, head_roll=-4), "auto"), (TASTE_N, P(lean=14, head=-10, yaw=14, head_yaw=10), EASE)])
    ears(c, [(0, (6, 0), (6, 0)), (T_SIP, (16, 0), (16, 0)), (T_VERDICT - 2, (18, 0), (18, 0)), (T_VERDICT + 6, (-12, 8), (-12, 8), FAST), (T_VERDICT + 18, (10, 0), (10, 0)), (TASTE_N, (6, 0), (6, 0), EASE)])
    twitch(c, [12, 16, T_SIP + 4, T_VERDICT + 8, T_VERDICT + 11])
    c.poses([(0, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.0}), (T_VERDICT + 6, {"face.mouth_open": 0.0}), (T_VERDICT + 9, {"face.mouth_open": 0.4}, FAST), (T_VERDICT + 20, {"face.mouth_open": 0.0}),
             (T_VERDICT + 26, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (T_VERDICT + 28, {"face.blink_L": 1.0, "face.blink_R": 1.0}, FAST), (T_VERDICT + 31, {"face.blink_L": 0.0, "face.blink_R": 0.0})])
    c.events += [(T_VERDICT, "verdict", {})]
    wok_extras(c)
    return c


def taste_partner():
    return _react("taste_partner", True)


def chef_react():
    return _react("chef_react", False)


# =================================================================================
# seasoner: pinch_take_cellar / pinch_take_jar (dip both paws into the salt dish / up into the jar,
# rub a pinch together, sniff it) and wok_pinch (crouch, a hop up and a flick of both paws toward
# the wok: 'release'). Counter is the root plane; the vessel stands TAKE_DIST ahead.
# =================================================================================
TAKE_DIST = 0.075


def _take(name, rim_h, inside_h, vr):
    B = Body()
    R = B.R
    N = 60
    c = Clip(name, N, loop=False)
    setup(c, "reared")
    high = rim_h > 0.06
    dip = (TAKE_DIST - vr * 0.6, 0.0, inside_h + 0.004)
    chest = (0.018, 0.0, 0.080)
    pk = lambda f, p, m="auto": (f, paw_pair(R, R3(*p), h=((10, 0, 70), (10, 0, -70))), m)
    c.poses([pk(0, chest, EASE), pk(12, (dip[0] - 0.006, 0.0, rim_h + 0.012)), pk(20, dip, EASE), pk(24, (dip[0], 0.0, dip[2] - 0.002), FAST), pk(34, (0.024, 0.0, 0.092)), pk(44, (0.026, 0.0, 0.094), EASE), pk(N, chest, EASE)])
    rub = lambda a: {"curl.L": (a, a, a, a), "curl.R": (a, a, a, a)}
    c.poses([(0, rub(30)), (18, rub(5)), (25, rub(70), FAST), (40, rub(70)), (N, rub(30))])
    P = lambda **k: B.rear(**k)
    reach = dict(lean=12, head=6, dz=0.010, feet={"L": (24, -10), "R": (24, -10)}) if high else dict(lean=48, curl=4, head=-30, dz=-0.008, dy=-0.004, tail=dict(lift=0.2))
    c.poses([(0, P(lean=14, head=-10), EASE), (8, P(lean=10, head=-4, head_yaw=10), EASE), (20, P(**reach), EASE), (26, P(**reach), EASE), (34, P(lean=8, head=-20, head_roll=8), "auto"),
             (40, P(lean=8, head=-24, head_roll=6), EASE), (46, P(lean=6, head=-8), "auto"), (N, P(lean=14, head=-10), EASE)])
    ears(c, [(0, (4, 0), (4, 0)), (20, (12, 2), (12, 2)), (38, (16, 0), (16, 0)), (N, (4, 0), (4, 0), EASE)])
    twitch(c, [37, 40, 43])
    face_work(c, N, blinks=[48])
    c.events += [(24, "grab", {}), (24, "contact", {})]
    return c


def pinch_take_cellar():
    return _take("pinch_take_cellar", 0.044, 0.026, 0.045)


def pinch_take_jar():
    return _take("pinch_take_jar", 0.085, 0.060, 0.032)


def wok_pinch():
    B = Body()
    R = B.R
    N = 60
    rel = 30
    c = Clip("wok_pinch", N, loop=False)
    setup(c, "reared")
    pk = lambda f, p, m="auto", h=((10, 0, 70), (10, 0, -70)): (f, paw_pair(R, R3(*p), h=h), m)
    c.poses([pk(0, (0.020, 0.0, 0.082), EASE), pk(16, (0.012, 0.0, 0.066), EASE), pk(22, (0.010, 0.0, 0.064), EASE), pk(rel - 2, (0.030, 0.0, 0.100), FAST), pk(rel + 2, (0.036, 0.0, 0.112), FAST, ((-60, 0, 80), (-60, 0, -80))),
             pk(rel + 10, (0.034, 0.0, 0.108), "auto"), pk(N, (0.020, 0.0, 0.082), EASE)])
    c.poses([(0, {"curl.L": (60, 60, 60, 60), "curl.R": (60, 60, 60, 60)}), (rel, {"curl.L": (60, 60, 60, 60), "curl.R": (60, 60, 60, 60)}), (rel + 3, {"curl.L": (0, 0, 0, 0), "curl.R": (0, 0, 0, 0)}, FAST), (N, {"curl.L": (30, 30, 30, 30), "curl.R": (30, 30, 30, 30)})])
    P = lambda **k: B.rear(**k)
    c.poses([(0, P(lean=14, head=-6), EASE), (16, P(lean=20, curl=3, head=-14, dz=-0.010, tail=dict(lift=0.1)), EASE), (22, P(lean=22, curl=3, head=-12, dz=-0.012), EASE),
             (rel, P(lean=4, curl=-3, head=14, dz=0.020, tail=dict(lift=-0.2, sway=0.2), feet={"L": (20, -10, 0.016), "R": (20, -10, 0.016)}), FAST),
             (rel + 6, P(lean=2, curl=-4, head=18, dz=0.024, feet={"L": (16, -8, 0.020), "R": (16, -8, 0.020)}), "auto"),
             (rel + 12, P(lean=10, head=6, dz=-0.004, feet={"L": (0, 0, 0.0), "R": (0, 0, 0.0)}), HIT), (rel + 20, P(lean=8, head=10, head_roll=8, tail=dict(curl=0.4)), "auto"), (N, P(lean=14, head=-6), EASE)])
    ears(c, [(0, (4, 0), (4, 0)), (16, (-8, 4), (-8, 4)), (rel + 2, (20, -2), (20, -2), FAST), (rel + 14, (-6, 4), (-6, 4)), (N, (4, 0), (4, 0), EASE)])
    twitch(c, [rel + 16, rel + 20])
    face_work(c, N, blinks=[rel + 18], effort=[rel])
    c.events += [(rel - 2, "takeoff", {}), (rel + 2, "release", {}), (rel + 12, "land", {}), (rel + 14, "contact", {})]
    return c


CLIPS = [wok_stir, wok_stir_partner, wok_fold, wok_fold_partner, wok_hold, wok_oil, wok_tip, pour, pour_help, plate_tip, plate_tip_partner, plate_catch, plate_catch_partner,
         slide_out, slide_out_partner, wok_sniff, taste_lead, taste_partner, chef_react, pinch_take_cellar, pinch_take_jar, wok_pinch]
