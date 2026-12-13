"""Noodles unit clips, rat v2 (SPEC §18 steps 4, 5, 7; §20b quadruped rats).

Rats: scallion_wash, scallion_cut, noodle_cook, plater, porter_a/porter_b.
Recipe data: content/scene/animation/noodles.json. Notes: docs/agent-notes/animation-noodles.md.
Preview: tools/web/anim_noodles_sheet.html. The retired upright pass (v1) is anim_noodles_upright_v1.py.

Every work clip is reared (meta.posture = "reared"): hind feet planted, both front paws together,
the action carried by the spine, shoulders, head, ears and tail. Big tools are crew jobs: the
LEAD clip carries the tool frame (meta.tool) and paws on its own grips; PARTNER clips are body
rhythm only (the director IKs their paws to socket_grip_<g> on the moving tool).

  faucet_ride          scallion_wash rides the faucet lever down (extras.lever: rad per frame)
  rinse_lead/_partner  two rats dunk and swish the scallion bunch in the stream, wet-dog shake (loop)
  slice_lead/_rock     knife: lead on grips 0/1 drives a rocking chop, partner braces the spine (loop)
  slice_scrape         both paws herd the slices off the board into the two little dishes
  drop_in              noodle_cook heaves the dried bundle over the rim from its stand, recoils
  noodle_stir_lead/_partner  long chopsticks: swirl, dig, heavy lift (loop)
  tip_pot_a/_b         porters tip the pot about its bottom edge on the sink rim (a carries the pot
                       frame: wield; b mirrors)
  portion_lead/_partner  long chopsticks: colander -> bowl (one-shot, one bowl)
  ladle_lead/_partner, ladle_pour_lead/_partner  the 27 cm ladle as a two-rat job
  sprinkle             both paws scatter the greens over a bowl, a proud little rear-up

Rest-agnostic (§20b, §21): every length comes from anim_lib.CURRENT_REST via the Body helper
(adapted from anim_clips_eggs.py). Root space = Blender armature axes: -Y forward, +X the rat's
left, +Z up. Tool frames: rotation 0 = tool +Y (tip) forward along -Y, +Z up; a point at dyn
(x, y, z) on a TOOL_AXES prop sits at (x, -z, y) in that frame.
"""
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import math
from mathutils import Vector, Quaternion
import anim_lib as L
from anim_lib import Clip, Curve
from anim_common import FAST, EASE, HIT, MX
import anim_clips_quad as Q

# ------------------------------------------------------------------ props (props.glb 0668d7d+)
CHOP_LONG_GRIPS = [-0.110, -0.045, 0.019, 0.084]   # dyn_chopsticks_long socket_grip_0..3 (z); tip 0.25
CHOP_LONG_TIP = 0.250
KNIFE_GRIPS = [-0.044, -0.031, -0.017, -0.004]      # dyn_knife grips; brace_spine z 0.03 y 0.008; edge y -0.018
KNIFE_EDGE, KNIFE_BRACE = 0.018, (0.030, 0.008)
LADLE_GRIPS = [(-0.030, 0.001), (0.017, -0.004), (0.064, -0.008), (0.111, -0.015)]  # (z, y)
LADLE_CUP = (0.200, -0.070)                          # cup centre (z, y); cup r 0.038
BUNCH_GRIPS = [(-0.070, 0.022, -0.007), (0.126, 0.022, -0.007)]  # dyn_scallion_bunch (x,y,z): long axis X
BUNDLE_HALF = 0.130                                  # dyn_noodle_bundle: long axis X, r 0.010
POT_R, POT_H = 0.108, 0.171
HANDLE_R, HANDLE_H = 0.145, 0.128
COL_R, COL_RIM = 0.115, 0.086
BOWL_R, BOWL_RIM = 0.060, 0.057
# ------------------------------------------------------------------ station layout (root space)
RINSE_PARTNER = (0.070, 0.0)       # rinse: partner to the lead's left, side by side at the lip
RINSE_LIP = 0.030                  # sink lip ahead of the root; the stream falls RINSE_STREAM ahead
RINSE_STREAM = 0.070
SLICE_BUNCH = 0.050                # slice: bunch axis (lateral) ahead of the lead
SLICE_PARTNER = (0.060, -0.040)    # slice: the rocker at the lead's left-front, paws on the spine
STAND_POT = (0.155, 0.085)         # stand_noodle_cook: pot centre ahead, rim above the stand top
WATER = 0.042                      # full water surface above the stand top
STIR_PARTNER = (-0.060, -0.010)
TIP_DIST, TIP_XOFF, TIP_STEP = 0.192, 0.040, 0.070   # porter steps 7 cm (props built 4 cm: requested taller), pot centre ahead
TIP_MAX = 28.0
COL_AT, BOWL_AT = (0.080, -0.122), (-0.100, -0.150)  # portion: colander left-front, bowl right-front
PORTION_PARTNER = (-0.065, -0.005)
WOK_FWD, WOK_RIM = 0.170, 0.075    # ladle: from a step (wok rim 0.121 above the deck - step ~0.046)
LADLE_PARTNER = (-0.065, -0.030)
POUR_BOWL = 0.200
SPRINKLE_BOWL = 0.085
PAW_PROP = 0.004

# =============================================================== helpers (after anim_clips_eggs)
TAIL_N = 14


def R_():
    R = L.CURRENT_REST
    assert R is not None, "anim_clips_noodles needs anim_lib.CURRENT_REST (run via anim_build.py)"
    return R


def _dir_up(lean, yaw=0.0, side=0.0):
    a, s = math.radians(lean), math.radians(side)
    v = Vector((math.sin(s), -math.sin(a) * math.cos(s), math.cos(a) * math.cos(s)))
    return tuple(L.E(0, 0, yaw) @ v)


def _dir_fwd(pitch, yaw=0.0):
    a = math.radians(pitch)
    return tuple(L.E(0, 0, yaw) @ Vector((0, -math.cos(a), math.sin(a))))


def _euler_to(rest_vec, want):
    q = Vector(rest_vec).normalized().rotation_difference(Vector(want).normalized())
    return tuple(math.degrees(x) for x in q.to_euler("XYZ"))


def tail_aims(R, base=(0.0, 0.8, -0.6), sway=0.0, lift=0.0, curl=0.0):
    out = {}
    names = [f"tail_{i:02d}" for i in range(1, TAIL_N + 1) if R.has(f"tail_{i:02d}")]
    n = max(len(names), 1)
    b = Vector(base).normalized()
    for i, nm in enumerate(names):
        k = i / max(n - 1, 1)
        d = b.lerp(Vector((0, 1, 0)), min(1.0, k * 2.2))
        d.z += lift * math.sin(math.pi * min(1.0, k * 1.4))
        d.x += sway * (0.25 + 1.4 * k) + curl * max(0.0, k - 0.6) * 2.5
        out["aim." + nm] = tuple(d.normalized())
    return out


class Body:
    """reared posture from acting parameters (all measured from the rig)"""

    def __init__(self):
        R = self.R = R_()
        self.m = Q.measure(R)
        self.hips_rest = R.head("spine_01") - R.head("hips")
        self.hz_rear = self.m["ankle_z"] + 0.42 * self.m["hind_len"] - self.m["hip_z"]
        self.rear_feet = {}
        for s, sg in (("L", 1), ("R", -1)):
            ax = R.head(f"foot.{s}")
            self.rear_feet[s] = (sg * self.m["hip_w"] * 0.85 - ax.x, -0.022 - ax.y + 0.006, 0.0, sg * -14.0, 0.0, 0.0)

    def rear(self, lean=12.0, curl=0.0, yaw=0.0, side=0.0, pelvis=None, dy=0.0, dz=0.0, dx=0.0,
             neck=None, head=-8.0, head_yaw=0.0, head_roll=0.0, tail=None, feet=None):
        R = self.R
        out = {"hips.loc": (dx, 0.006 + dy, self.hz_rear + dz)}
        pv = lean - 10 if pelvis is None else pelvis
        out["hips"] = _euler_to(self.hips_rest, _dir_up(pv, yaw * 0.3, side * 0.5))
        for i, b in enumerate(("spine_01", "spine_02", "chest")):
            out["aim." + b] = _dir_up(lean + curl * (i + 1), yaw * (0.5 + 0.25 * i), side * (0.7 + 0.15 * i))
        out["aim.neck"] = _dir_up((lean + 22 if neck is None else neck), yaw, side)
        hd = Vector(_dir_fwd(head, yaw + head_yaw))
        if head_roll:
            hd.x += math.sin(math.radians(head_roll)) * 0.25
        out["aim.head"] = tuple(hd.normalized())
        out.update(tail_aims(R, **(tail or {})))
        for s, sg in (("L", 1), ("R", -1)):
            f = tuple((feet or {}).get(s, (0, 0))) + (0.0,)
            fb = self.rear_feet[s]
            out[f"foot.{s}"] = (fb[0], fb[1], fb[2] + f[2], fb[3], f[0], f[1])
            out[f"knee.{s}"] = (0.5 * sg, -1, 0.5)
        return out


def paws(R, R_tgt, L_tgt, hand_R=(-40, 0, 70), hand_L=(-40, 0, -70), elbow=(0.6, 0.3, -1.0)):
    out = {}
    for s, t, hnd, sg in (("R", R_tgt, hand_R, -1), ("L", L_tgt, hand_L, 1)):
        w = Vector(t) + Vector((0, 0.002, PAW_PROP))
        out[f"arm.{s}"] = tuple(w - R.head(f"hand.{s}"))
        out[f"hand.{s}"] = hnd
        out[f"elbow.{s}"] = (elbow[0] * sg, elbow[1], elbow[2])
    return out


def ears(c, keys, lag=(1.5, 2.5)):
    c.poses([(k[0], {"ear_01.L": (k[1][0], 0, -k[1][1]), "ear_01.R": (k[2][0], 0, k[2][1]), "ear_02.L": (k[1][0] * 0.6, 0, 0), "ear_02.R": (k[2][0] * 0.6, 0, 0)}, k[3] if len(k) > 3 else "auto") for k in keys])
    c.lags.update({"ear_01.L": lag[0], "ear_01.R": lag[1], "ear_02.L": lag[0] + 1, "ear_02.R": lag[1] + 1})


def setup(c, posture="reared"):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    c.extras["posture"] = posture


def twitch(c, frames, amt=0.9):
    keys = [(0, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)})]
    for f in frames:
        keys += [(f - 1, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)}), (f + 1, {"face.nose_twitch": amt, "nose": (8, 0, 0)}, FAST), (f + 3, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)})]
    c.poses(keys)


def blinks(c, keys):
    """keys: (frame, amount[, mouth]) -> blink_L/R (+ mouth_open)"""
    out = []
    for k in keys:
        d = {"face.blink_L": k[1], "face.blink_R": k[1]}
        if len(k) > 2:
            d["face.mouth_open"] = k[2]
        out.append((k[0], d, k[3] if len(k) > 3 else "auto"))
    c.poses(out)


def toolq(yaw=0.0, pitch=0.0, roll=0.0):
    """tool rotation: tip yawed left `yaw`, pitched up `pitch`, rolled `roll` about its axis"""
    return L.E(0, 0, yaw) @ Quaternion((1, 0, 0), math.radians(-pitch)) @ Quaternion((0, 1, 0), math.radians(roll))


def tool_tuple(pos, q):
    return tuple(pos) + tuple(math.degrees(a) for a in q.to_euler("XYZ"))


def dyn_pt(p):
    """TOOL_AXES prop point at dyn (x, y, z) -> tool-frame point at rotation 0"""
    return Vector((p[0], -p[2], p[1]))


class ToolPath:
    """a tool driven by keyed (x, y, z, yaw, pitch, roll) in the lead's root space"""

    def __init__(self, c, keys):
        self.C = Curve(keys, c.length if c.loop else None)
        c.fn("tool", lambda fr: tool_tuple(*self.pose(fr)))

    def pose(self, fr):
        v = self.C(fr)
        return Vector(v[:3]), toolq(*v[3:6])

    def point(self, fr, local):
        p, q = self.pose(fr)
        return p + q @ Vector(local)


def paws_on(c, R, tp, grip_R, grip_L, hand_R=(-40, 0, 70), hand_L=(-40, 0, -70)):
    """lead paws IK'd onto two tool-frame points every frame"""
    for s, gp in (("R", grip_R), ("L", grip_L)):
        c.fn(f"arm.{s}", lambda fr, s=s, gp=gp: tuple(tp.point(fr, gp) + Vector((0, 0.002, PAW_PROP)) - R.head(f"hand.{s}")))
    c.poses([(0, {"hand.R": hand_R, "hand.L": hand_L, "elbow.R": (-0.6, 0.3, -1), "elbow.L": (0.6, 0.3, -1), "curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])


def body_keys(c, B, keys):
    c.poses([(k[0], B.rear(**k[1]), k[2] if len(k) > 2 else "auto") for k in keys])


def partner_from(c, B, keys, lag=2.0, mirror=-1.0):
    """a partner's body rhythm: the lead's body beats a little late, twist/sway mirrored"""
    out = []
    for k in keys:
        d = dict(k[1])
        for a in ("yaw", "side", "head_yaw", "head_roll", "dx"):
            if a in d:
                d[a] = d[a] * mirror
        if "tail" in d:
            t = dict(d["tail"])
            if "sway" in t:
                t["sway"] *= mirror
            d["tail"] = t
        f = k[0] + lag if 0 < k[0] < c.length else k[0]
        out.append((min(f, c.length), d, k[2] if len(k) > 2 else "auto"))
    body_keys(c, B, out)
    c.poses([(0, paws(B.R, *REST_PAWS))])


REST_PAWS = ((-0.007, -0.016, 0.078), (0.007, -0.016, 0.078))


# =================================================================================
# faucet_ride (one-shot 84 f, scallion_wash): rear tall under the lever, a crouch, a hop up to
# catch the lever tip with both paws, hang, and the body weight rides it down; drop to the
# counter with a squash, a pleased nose twitch. extras.lever = lever angle (rad) per frame.
# =================================================================================
FR_N, FR_CATCH, FR_DOWN, FR_LET = 84, 22, 46, 58
LEVER_TIP = (0.0, -0.026, 0.138)   # lever tip above/ahead of the root when up (env socket_faucet_lever_tip)


def faucet_ride():
    B = Body()
    R = B.R
    c = Clip("faucet_ride", FR_N, loop=False)
    setup(c)
    lever = Curve([(0, 0.0), (FR_CATCH, 0.0, EASE), (FR_CATCH + 4, 0.08), (FR_DOWN, 0.6, EASE), (FR_LET, 0.6), (FR_LET + 8, 0.6, EASE), (FR_N, 0.6)], None)
    tip = lambda fr: Vector(LEVER_TIP) + Vector((0, 0.010, -0.075)) * (lever(fr) / 0.6)
    c.fn("arm.R", lambda fr: tuple((tip(fr) if FR_CATCH <= fr <= FR_LET else Vector(REST_PAWS[0]).lerp(tip(min(max(fr, FR_CATCH), FR_LET)), _k(fr))) + Vector((-0.006, 0.002, 0)) - R.head("hand.R")))
    c.fn("arm.L", lambda fr: tuple((tip(fr) if FR_CATCH <= fr <= FR_LET else Vector(REST_PAWS[1]).lerp(tip(min(max(fr, FR_CATCH), FR_LET)), _k(fr))) + Vector((0.006, 0.002, 0)) - R.head("hand.L")))

    def _k(fr):
        if fr < FR_CATCH:
            u = max(0.0, (fr - 10) / (FR_CATCH - 10))
        else:
            u = max(0.0, 1 - (fr - FR_LET) / 10)
        return u * u * (3 - 2 * u)

    c.poses([(0, {"hand.R": (-90, 0, 60), "hand.L": (-90, 0, -60), "elbow.R": (-0.6, 0.6, -0.6), "elbow.L": (0.6, 0.6, -0.6), "curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)}), (FR_CATCH - 1, {"curl.L": (10, 10, 15, 15), "curl.R": (10, 10, 15, 15)}), (FR_CATCH + 1, {"curl.L": (75, 80, 85, 85), "curl.R": (75, 80, 85, 85)}, FAST), (FR_LET, {"curl.L": (75, 80, 85, 85), "curl.R": (75, 80, 85, 85)}), (FR_LET + 2, {"curl.L": (10, 10, 15, 20), "curl.R": (10, 10, 15, 20)}, FAST), (FR_N, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)})])
    hang = lambda fr: 0.0
    body_keys(c, B, [
        (0, dict(), EASE),
        (8, dict(lean=4, head=20, dz=0.004, tail=dict(lift=0.1)), EASE),           # look up at the lever
        (16, dict(lean=18, curl=3, head=14, dz=-0.012, tail=dict(lift=0.2)), EASE),  # crouch
        (FR_CATCH, dict(lean=-6, curl=-5, head=24, dz=0.050, tail=dict(lift=-0.2, sway=0.2), feet={"L": (30, -10, 0.020), "R": (30, -10, 0.020)}), FAST),
        (FR_CATCH + 6, dict(lean=-4, curl=-4, head=18, dz=0.044, tail=dict(lift=-0.4, sway=-0.3), feet={"L": (10, 0, 0.018), "R": (10, 0, 0.016)})),
        (FR_DOWN - 6, dict(lean=0, curl=-2, head=10, dz=0.008, tail=dict(lift=-0.3, sway=0.3), feet={"L": (6, 0, 0.004), "R": (6, 0, 0.004)})),
        (FR_DOWN, dict(lean=8, curl=2, head=2, dz=-0.006, tail=dict(sway=-0.1)), HIT),     # feet touch: lever bottoms out
        (FR_DOWN + 6, dict(lean=6, head=8, dz=-0.002, tail=dict(sway=0.2)), EASE),
        (FR_LET, dict(lean=6, head=6, dz=-0.001), EASE),
        (FR_LET + 8, dict(lean=14, head=-4, dz=-0.006, tail=dict(curl=0.3)), EASE),
        (FR_N - 8, dict(lean=10, head=-6, head_roll=8), EASE),
        (FR_N, dict(), EASE),
    ])
    c.lags.update({"aim.head": 1.2, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (16, (12, 4), (12, 4)), (FR_CATCH, (-20, 10), (-20, 10), FAST), (FR_CATCH + 8, (6, 0), (4, 0)), (FR_DOWN, (18, -4), (16, -4), HIT), (FR_DOWN + 8, (0, 0), (0, 0)), (FR_N, (0, 0), (0, 0), EASE)])
    twitch(c, [6, FR_DOWN + 4, FR_N - 10])
    blinks(c, [(0, 0.0, 0.0), (FR_CATCH - 1, 0.0, 0.0), (FR_CATCH + 1, 0.6, 0.3, FAST), (FR_CATCH + 6, 0.0, 0.1), (FR_DOWN, 0.8, 0.0, FAST), (FR_DOWN + 4, 0.0, 0.0)])
    c.events += [(FR_CATCH, "grab", {"what": "lever"}), (FR_DOWN, "pull", {"what": "lever"}), (FR_LET, "release", {})]
    c.extras["lever"] = [round(lever(f), 4) for f in range(FR_N + 1)]
    c.extras["leverTip"] = LEVER_TIP
    return c


# =================================================================================
# rinse_lead / rinse_partner (loop 96): side by side at the sink lip, the bunch held crosswise
# between them (lead on grip_1 = the greens end... see BUNCH_GRIPS), dunked forward-down into the
# stream and swished; lifted out, then a wet-dog shake that runs hips -> chest -> head -> ears ->
# tail (period 10.5 f, decaying) while the bunch shivers; reset.
# =================================================================================
RN_N = 96
SH0, SH1, SHP = 56, 88, 10.5


def _rinse_tool_keys():
    # tool origin: chosen so the lead's grip (BUNCH_GRIPS[1] -> tool point) sits at its paws
    gl = dyn_pt(BUNCH_GRIPS[1])
    hold = Vector((0.0, -0.026, 0.076))
    dunk = Vector((0.004, -RINSE_LIP - 0.020, 0.050))
    k = []
    def at(f, p, yaw, pitch, roll, m="auto"):
        q = toolq(yaw, pitch, roll)
        o = Vector(p) - q @ gl
        k.append((f, tuple(o) + (yaw, pitch, roll), m))
    at(0, hold, 0, 0, 0, EASE)
    at(8, hold + Vector((0, 0.004, 0.006)), 0, 0, 10, EASE)
    at(16, dunk, 0, 0, -50, FAST)
    at(20, dunk + Vector((0, 0, -0.004)), 0, 0, -56, EASE)
    for i, f in enumerate((26, 32, 38, 44)):
        sg = 1 if i % 2 == 0 else -1
        at(f, dunk + Vector((0.008 * sg, 0, 0.002)), 6 * sg, 0, -52 + 6 * sg)
    at(50, hold + Vector((0, -0.004, 0.010)), 0, 0, -6, EASE)
    at(SH0, hold, 0, 0, 0, EASE)
    at(SH1, hold, 0, 0, 0, EASE)
    return k


def _shake(f, amp=1.0, lag=0.0):
    f -= lag
    if not (SH0 <= f <= SH1):
        return 0.0
    u = (f - SH0) / (SH1 - SH0)
    return amp * math.sin(2 * math.pi * (f - SH0) / SHP) * (1 - u) ** 1.2 * min(1.0, (f - SH0) / 3)


RINSE_BODY = [
    (0, dict(), EASE),
    (8, dict(lean=4, head=-2, dz=0.003, tail=dict(lift=0.1)), EASE),
    (16, dict(lean=34, curl=4, head=-30, dz=-0.008, dy=-0.004, tail=dict(lift=0.3)), FAST),
    (22, dict(lean=32, curl=3, head=-28, dz=-0.007, tail=dict(lift=0.25)), EASE),
    (29, dict(lean=33, curl=3, head=-26, yaw=6, dz=-0.007, tail=dict(lift=0.25, sway=0.2))),
    (35, dict(lean=33, curl=3, head=-28, yaw=-6, dz=-0.007, tail=dict(lift=0.25, sway=-0.2))),
    (41, dict(lean=33, curl=3, head=-26, yaw=6, dz=-0.007, tail=dict(lift=0.25, sway=0.2))),
    (46, dict(lean=30, curl=2, head=-22, dz=-0.006, tail=dict(lift=0.2)), EASE),
    (52, dict(lean=6, curl=-2, head=4, dz=0.004, tail=dict(lift=0.0)), EASE),
    (SH0, dict(lean=10, head=-2, dz=-0.004), EASE),
    (SH1, dict(lean=10, head=-2, dz=-0.002), EASE),
    (RN_N - 4, dict(lean=12, head=-6, head_roll=6), EASE),
]


def _rinse_shake_layer(c, B, keys, mirror=1.0, lag0=0.0):
    base = {k: c.ch[k] for k in list(c.ch) if k.startswith("aim.") or k in ("hips",)}
    for k, fn in base.items():
        if k == "hips" or k.startswith("aim.tail") or k in ("aim.spine_01", "aim.spine_02", "aim.chest", "aim.neck", "aim.head"):
            order = {"hips": 0, "aim.spine_01": 1, "aim.spine_02": 2, "aim.chest": 3, "aim.neck": 4, "aim.head": 5}.get(k, 6 + int(k[-2:]) * 0.5 if k.startswith("aim.tail") else 0)
            amp = 14 + 4 * min(order, 6)

            def f(fr, fn=fn, order=order, amp=amp, k=k):
                v = fn(fr)
                a = _shake(fr, amp, lag0 + 1.1 * order) * mirror
                if a == 0.0:
                    return v
                if k == "hips":
                    return (v[0], v[1], v[2] + a * 0.6)
                return tuple(L.E(0, 0, a) @ Vector(v))
            c.fn(k, f)
    for s, sg in (("L", 1), ("R", -1)):
        c.fn(f"ear_01.{s}", lambda fr, sg=sg: (-6 + 20 * abs(_shake(fr, 1.0, lag0 + 7)), 0, sg * (-6 + 34 * _shake(fr, 1.0, lag0 + 7))))


def rinse_lead():
    B = Body()
    R = B.R
    c = Clip("rinse_lead", RN_N)
    setup(c)
    c.tool_side, c.tool_name = "R", "scallion"
    tp = ToolPath(c, _rinse_tool_keys())
    base_tool = c.ch["tool"]

    def shiver(fr):
        t = list(base_tool(fr))
        a = _shake(fr, 18, 3)
        if a:
            q = L.E(0, 0, a) @ L.E(*t[3:6])
            t[3:6] = [math.degrees(x) for x in q.to_euler("XYZ")]
        return tuple(t)

    c.fn("tool", shiver)
    gl = dyn_pt(BUNCH_GRIPS[1])
    paws_on(c, R, tp, gl + Vector((-0.007, 0, 0)), gl + Vector((0.007, 0, 0)))
    body_keys(c, B, RINSE_BODY)
    _rinse_shake_layer(c, B, RINSE_BODY)
    c.lags.update({"aim.head": 1.2})
    twitch(c, [6, 24, 40, 90])
    blinks(c, [(0, 0.0, 0.0), (16, 0.3, 0.0), (30, 0.6, 0.15), (34, 1.0, 0.3, FAST), (40, 0.2, 0.0), (SH0, 0.0, 0.0), (SH0 + 3, 0.9, 0.2, FAST), (SH1 - 4, 0.85, 0.1), (SH1, 0.0, 0.0), (SH1 + 3, 0.9, 0.0, FAST), (SH1 + 6, 0.0, 0.0)])
    c.events += [(17, "contact", {"what": "stream"}), (34, "splash", {}), (50, "lift", {}), (SH0, "shake", {})]
    c.extras["crew"] = dict(partnerAt=RINSE_PARTNER, grips=[0])
    c.extras["noBlink"] = [[30 / L.FPS, 40 / L.FPS], [SH0 / L.FPS, (SH1 + 6) / L.FPS]]
    c.extras["sink"] = dict(lip=RINSE_LIP, stream=RINSE_STREAM)
    return c


def rinse_partner():
    B = Body()
    c = Clip("rinse_partner", RN_N)
    setup(c)
    partner_from(c, B, RINSE_BODY, lag=1.5)
    _rinse_shake_layer(c, B, RINSE_BODY, mirror=-1.0, lag0=1.5)
    twitch(c, [10, 30, 70])
    blinks(c, [(0, 0.0), (32, 0.3), (35, 1.0, 0.3, FAST), (41, 0.0, 0.0), (SH0 + 2, 0.0), (SH0 + 5, 0.9, 0.2, FAST), (SH1, 0.0, 0.0)])
    return c


# =================================================================================
# slice_lead / slice_rock (loop 48): the chef's knife across the board. The lead holds the
# handle (grips 0/1) and rocks the heel up and down while the tip stays near the board; the
# partner leans its weight on the spine (brace) on every down-stroke. 6 chops, marching 3 mm.
# =================================================================================
SL_N = 48
SL_CH = [2 + 7.5 * i for i in range(6)]


def _slice_tool_keys():
    k = []
    for i, f in enumerate(SL_CH):
        x = 0.016 + 0.003 * i
        # pivot about the tip: heel down = pitch 0 (edge flat on the board)
        k.append((f, (x, -0.046, KNIFE_EDGE + 0.002, 25, 0, 0), HIT))
        k.append((f + 1.5, (x, -0.046, KNIFE_EDGE + 0.002, 25, 0, 0), EASE))
        k.append((f + 4.5, (x + 0.0015, -0.044, KNIFE_EDGE + 0.020, 25, 14, 0), "auto"))
    k.append((SL_N - 2, (0.016, -0.044, KNIFE_EDGE + 0.018, 25, 12, 0), EASE))
    return k


SLICE_BODY = [(f, dict(lean=26 + (4 if j % 3 == 0 else 0), curl=3, head=-30 + (4 if j % 3 == 1 else 0), dz=-0.006 - (0.002 if j % 3 == 0 else 0), yaw=-6, tail=dict(lift=0.15 if j % 3 == 0 else 0.05, sway=0.1)), HIT if j % 3 == 0 else "auto")
              for i, f0 in enumerate(SL_CH) for j, f in enumerate((f0, f0 + 2, f0 + 4.5))]


def slice_lead():
    B = Body()
    R = B.R
    c = Clip("slice_lead", SL_N)
    setup(c)
    c.tool_side, c.tool_name = "R", "knife"
    tp = ToolPath(c, _slice_tool_keys())
    paws_on(c, R, tp, dyn_pt((-0.008, 0, KNIFE_GRIPS[1])), dyn_pt((0.008, 0, KNIFE_GRIPS[1])))
    body_keys(c, B, [(0, dict(lean=26, curl=3, head=-30, dz=-0.006, yaw=-6, tail=dict(lift=0.1)), EASE)] + SLICE_BODY)
    c.lags.update({"aim.head": 1.5, "aim.neck": 0.8})
    ears(c, [(0, (4, 0), (4, 0)), (24, (8, -2), (4, 2)), (46, (4, 0), (4, 0))], lag=(3, 4))
    twitch(c, [12, 36])
    blinks(c, [(0, 0.2, 0.0)] + [(f, 0.5, 0.05, FAST) for f in SL_CH] + [(f + 3, 0.2, 0.0) for f in SL_CH])
    c.events += [(f, "chop", {}) for f in SL_CH] + [(SL_CH[0], "contact", {})]
    c.extras["crew"] = dict(partnerAt=SLICE_PARTNER, grips=["brace_spine"])
    c.extras["board"] = dict(bunch=SLICE_BUNCH)
    return c


def slice_rock():
    B = Body()
    c = Clip("slice_rock", SL_N)
    setup(c)
    keys = [(0, dict(lean=30, curl=3, head=-30, dz=-0.007, yaw=10, tail=dict(lift=0.1)), EASE)]
    for f in SL_CH:
        keys += [(f, dict(lean=36, curl=4, head=-28, dz=-0.011, yaw=10, tail=dict(lift=0.25)), HIT), (f + 4.5, dict(lean=30, curl=3, head=-32, dz=-0.006, yaw=10, tail=dict(lift=0.05)))]
    body_keys(c, B, keys)
    c.poses([(0, paws(B.R, (-0.007, -0.030, 0.060), (0.007, -0.030, 0.060)))])
    ears(c, [(0, (6, 0), (6, 0)), (24, (10, -2), (6, 2)), (46, (6, 0), (6, 0))], lag=(3.5, 4.5))
    twitch(c, [20, 44])
    return c


# =================================================================================
# slice_scrape (one-shot 90): no knife. Both paws herd the white slices right into the whites
# dish (a lean and a shove), back, then the greens left into the greens dish, a dust of the paws.
# =================================================================================
def slice_scrape():
    B = Body()
    R = B.R
    N = 90
    c = Clip("slice_scrape", N, loop=False)
    setup(c)
    Y, Z = -0.034, 0.012
    pp = lambda x, y=Y, z=Z: paws(R, (x - 0.007, y, z), (x + 0.007, y, z), hand_R=(-80, 0, 40), hand_L=(-80, 0, -40))
    c.poses([(0, paws(R, *REST_PAWS), EASE), (10, pp(0.004, Y, Z + 0.010)), (16, pp(0.006), EASE), (28, pp(-0.034, Y + 0.004), "auto"), (32, pp(-0.040, Y + 0.004, Z + 0.004), FAST), (40, pp(-0.010, Y, Z + 0.012), EASE),
             (48, pp(-0.004), EASE), (60, pp(0.034, Y + 0.004)), (64, pp(0.040, Y + 0.004, Z + 0.004), FAST), (72, paws(R, (-0.008, -0.030, 0.074), (0.008, -0.030, 0.074))), (76, paws(R, (-0.004, -0.030, 0.076), (0.004, -0.030, 0.076)), FAST), (80, paws(R, (-0.009, -0.030, 0.074), (0.009, -0.030, 0.074)), FAST), (N, paws(R, *REST_PAWS), EASE)])
    body_keys(c, B, [
        (0, dict(), EASE), (10, dict(lean=40, curl=4, head=-30, dz=-0.008, tail=dict(lift=0.2)), EASE), (16, dict(lean=52, curl=6, head=-28, dz=-0.012, tail=dict(lift=0.3)), EASE),
        (30, dict(lean=50, curl=6, head=-26, yaw=-16, side=-6, dz=-0.012, tail=dict(lift=0.3, sway=0.3))), (40, dict(lean=44, curl=5, head=-24, dz=-0.010, tail=dict(lift=0.2)), EASE),
        (48, dict(lean=52, curl=6, head=-28, dz=-0.012, tail=dict(lift=0.3)), EASE), (62, dict(lean=50, curl=6, head=-26, yaw=16, side=6, dz=-0.012, tail=dict(lift=0.3, sway=-0.3))),
        (70, dict(lean=16, curl=0, head=-4, dz=0.0, tail=dict(lift=0.0)), EASE), (78, dict(lean=10, head=2, dz=0.002, tail=dict(curl=0.3))), (N, dict(), EASE)])
    c.lags.update({"aim.head": 1.4, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (32, (14, -2), (4, 2), FAST), (40, (4, 0), (4, 0)), (64, (4, 2), (14, -2), FAST), (76, (10, -4), (10, -4)), (N, (0, 0), (0, 0), EASE)])
    twitch(c, [20, 50, 82])
    blinks(c, [(0, 0.0, 0.0), (32, 0.6, 0.0, FAST), (36, 0.0, 0.0), (64, 0.6, 0.0, FAST), (68, 0.0, 0.0), (76, 0.9, 0.0, FAST), (80, 0.0, 0.0)])
    c.events += [(32, "pour", {"what": "whites"}), (32, "contact", {}), (64, "pour2", {"what": "greens"})]
    return c


# =================================================================================
# drop_in (one-shot 100, noodle_cook on its tin-can stand): the 26 cm dried bundle held across in
# both paws (tool 'noodles'); a dip, heave up and forward over the rim, a hold, the release
# ('release'), it drops in; the steam makes it flinch back (ears pinned, eyes shut, paws up),
# a fan of the paws, a peek back over the rim and a satisfied twitch.
# =================================================================================
DI_N, DI_REL = 100, 42


def drop_in():
    B = Body()
    R = B.R
    c = Clip("drop_in", DI_N, loop=False)
    setup(c)
    c.tool_side, c.tool_name = "R", "noodles"
    rim_y, rim_z = -(STAND_POT[0] - POT_R), STAND_POT[1]
    hold = (0.0, -0.030, 0.070)
    over = (0.0, rim_y - 0.008, rim_z + 0.008)
    tk = [(0, hold + (0, 0, 0), EASE), (8, (0.0, -0.026, 0.062, 0, 0, 0), EASE), (18, (0.0, -0.040, 0.094, 0, 0, 4)), (28, over + (0, 0, 0), EASE), (36, (0.0, over[1] - 0.004, over[2] + 0.008, 0, 0, 0), EASE),
          (DI_REL, (0.0, over[1] - 0.004, over[2] + 0.009, 0, 0, 0), EASE), (DI_REL + 4, (0.0, over[1] - 0.030, over[2] - 0.010, 0, -10, 0)), (DI_REL + 10, (0.0, -STAND_POT[0], WATER - 0.004, 0, -30, 6), EASE), (DI_N, (0.0, -STAND_POT[0], WATER - 0.006, 0, -40, 8), EASE)]
    tp = ToolPath(c, tk)
    rel = DI_REL
    for s, sg in (("R", -1), ("L", 1)):
        def f(fr, s=s, sg=sg):
            g = tp.point(min(fr, rel), (sg * 0.026, 0, 0.0)) + Vector((0, 0.002, PAW_PROP))
            if fr <= rel:
                return tuple(g - R.head(f"hand.{s}"))
            # after the release: flinch, fan, rest on the rim
            k = Curve([(rel, tuple(g)), (rel + 6, (sg * 0.010, rim_y + 0.006, rim_z + 0.020)), (rel + 16, (sg * 0.014, -0.010, 0.096), FAST), (rel + 24, (sg * 0.016, -0.012, 0.092)), (rel + 28, (sg * 0.012, -0.016, 0.096), FAST),
                       (rel + 32, (sg * 0.016, -0.012, 0.092), FAST), (rel + 44, (sg * 0.010, rim_y + 0.004, rim_z + 0.004), EASE), (DI_N - 8, (sg * 0.010, rim_y + 0.004, rim_z + 0.004)), (DI_N, (sg * 0.007, -0.026, 0.076), EASE)], None)
            return tuple(Vector(k(fr)) - R.head(f"hand.{s}"))
        c.fn(f"arm.{s}", f)
    c.poses([(0, {"hand.R": (-40, 0, 70), "hand.L": (-40, 0, -70), "elbow.R": (-0.6, 0.3, -1), "elbow.L": (0.6, 0.3, -1), "curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}), (rel, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}), (rel + 2, {"curl.L": (0, 0, 5, 5), "curl.R": (0, 0, 5, 5), "spread.L": 16, "spread.R": 16}, FAST), (rel + 16, {"hand.R": (-90, 0, 40), "hand.L": (-90, 0, -40)}), (rel + 44, {"curl.L": (40, 45, 50, 55), "curl.R": (40, 45, 50, 55), "spread.L": 0, "spread.R": 0, "hand.R": (-40, 0, 70), "hand.L": (-40, 0, -70)}, EASE)])
    body_keys(c, B, [
        (0, dict(), EASE), (8, dict(lean=22, curl=3, head=-14, dz=-0.008, tail=dict(lift=0.2)), EASE),
        (18, dict(lean=4, curl=-3, head=6, dz=0.006, tail=dict(lift=-0.1), feet={"L": (14, -6), "R": (14, -6)})),
        (28, dict(lean=22, head=-20, dz=0.004, dy=-0.004, tail=dict(lift=0.1), feet={"L": (10, -4), "R": (10, -4)}), EASE),
        (DI_REL, dict(lean=24, head=-26, dz=0.004, dy=-0.004, tail=dict(lift=0.15), feet={"L": (12, -4), "R": (12, -4)}), EASE),
        (DI_REL + 4, dict(lean=20, head=-30, dz=0.002, tail=dict(lift=0.1))),
        (DI_REL + 14, dict(lean=-8, curl=-6, head=10, head_yaw=24, dy=0.010, dz=0.000, tail=dict(lift=-0.3, sway=0.4)), FAST),   # steam: flinch
        (DI_REL + 26, dict(lean=-6, curl=-5, head=8, head_yaw=20, dy=0.010, tail=dict(sway=-0.2)), EASE),
        (DI_REL + 44, dict(lean=26, curl=2, head=-26, dy=-0.002, tail=dict(lift=0.1)), EASE),      # peek back in
        (DI_N - 8, dict(lean=24, head=-20, head_roll=10), EASE), (DI_N, dict(), EASE)])
    c.lags.update({"aim.head": 1.3, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (18, (10, -2), (10, -2)), (DI_REL, (14, -4), (14, -4)), (DI_REL + 14, (-34, 14), (-30, 14), FAST), (DI_REL + 30, (-10, 6), (-10, 6)), (DI_REL + 44, (12, -2), (12, -2)), (DI_N, (0, 0), (0, 0), EASE)])
    twitch(c, [DI_REL + 36, DI_REL + 46, DI_N - 6])
    blinks(c, [(0, 0.0, 0.0), (18, 0.0, 0.2), (DI_REL, 0.0, 0.0), (DI_REL + 12, 0.0, 0.0), (DI_REL + 14, 1.0, 0.3, FAST), (DI_REL + 30, 0.8, 0.1), (DI_REL + 36, 0.0, 0.0), (DI_N - 8, 0.6, 0.0), (DI_N, 0.0, 0.0)])
    c.events += [(DI_REL, "release", {"hands": "LR"}), (DI_REL + 8, "splash", {}), (DI_REL + 12, "steam", {})]
    c.extras["noBlink"] = [[DI_REL / L.FPS, (DI_REL + 36) / L.FPS]]
    c.extras["potStation"] = dict(fwd=STAND_POT[0], rim=STAND_POT[1], radius=POT_R, water=WATER)
    return c


# =================================================================================
# noodle_stir_lead / _partner (loop 72): long chopsticks from the stand. Lead paws at grips 0/1,
# partner (beside it) on grip 2. One swirl through the water (the far drag slower), a dig, a slow
# heavy lift of the noodles to the surface (both lean back), a peek, the drop.
# =================================================================================
ST_N = 72
ST_FR = [0, 6, 13, 19, 25, 31]


def _stir_tip(f):
    ang = [0, 60, 120, 180, 240, 300]
    pc = Vector((0.045, -STAND_POT[0] - 0.005, WATER - 0.030))
    keys = [(fr, tuple(pc + Vector((0.035 * math.cos(math.radians(a)), -0.028 * math.sin(math.radians(a)), -0.004 * math.sin(math.radians(a))))), "auto") for fr, a in zip(ST_FR, ang)]
    t0 = keys[0][1]
    keys += [(37, t0, "auto"), (42, tuple(Vector(t0) + Vector((0, -0.004, -0.016))), EASE), (56, (0.0, pc.y + 0.010, WATER + 0.022)), (61, (0.0, pc.y + 0.012, WATER + 0.026), EASE), (64, (0.0, pc.y + 0.006, WATER - 0.012), HIT), (70, t0, EASE)]
    return Curve(keys, ST_N)(f)


def _stir_hand(f):
    ang = [0, 60, 120, 180, 240, 300]
    h0 = Vector((-0.010, -0.020, 0.080))
    keys = [(fr, tuple(h0 + Vector((-0.006 * math.cos(math.radians(a)), 0.004 * math.sin(math.radians(a)), 0.003 * math.sin(math.radians(a))))), "auto") for fr, a in zip(ST_FR, ang)]
    keys += [(37, keys[0][1], "auto"), (42, tuple(h0 + Vector((0, 0.002, -0.004))), EASE), (56, tuple(h0 + Vector((0, 0.010, 0.012)))), (61, tuple(h0 + Vector((0, 0.011, 0.013))), EASE), (64, tuple(h0 + Vector((0, 0.0, 0.002))), HIT), (70, keys[0][1], EASE)]
    return Vector(Curve(keys, ST_N)(f))


def _stir_tool(f):
    T, H = Vector(_stir_tip(f)), _stir_hand(f)
    d = (T - H).normalized()
    g = CHOP_LONG_GRIPS[1]
    # tool origin such that the lead's grip (grip_1, both paws) sits at H; the tip lands where it lands
    origin = H - d * g
    F = L.frame_from(d, Vector((0, 0, 1)))
    F0 = L.frame_from(Vector((0, -1, 0)), Vector((0, 0, 1)))
    q = (F @ F0.transposed()).to_quaternion()
    return origin, q


STIR_BODY = [(f, dict(lean=24 + 4 * math.sin(math.radians(a + 20)), curl=3, head=-24, yaw=-8 * math.cos(math.radians(a + 20)), side=-3 * math.cos(math.radians(a + 20)), dz=-0.004 - 0.002 * max(0, math.sin(math.radians(a + 20))), tail=dict(sway=0.3 * math.cos(math.radians(a + 20)), lift=0.1)), "auto")
             for f, a in zip(ST_FR, [0, 60, 120, 180, 240, 300])]
STIR_BODY += [(37, STIR_BODY[0][1], "auto"), (42, dict(lean=32, curl=4, head=-30, dz=-0.008, tail=dict(lift=0.25)), EASE), (56, dict(lean=4, curl=-4, head=-6, dy=0.008, dz=-0.004, tail=dict(lift=-0.1), feet={"L": (-8, 6), "R": (-8, 6)})),
              (61, dict(lean=2, curl=-5, head=-4, dy=0.009, dz=-0.004, head_roll=8, feet={"L": (-8, 6), "R": (-8, 6)}), EASE), (64, dict(lean=26, curl=3, head=-20, dz=-0.006, tail=dict(lift=0.2)), HIT), (70, STIR_BODY[0][1], EASE)]


def noodle_stir_lead():
    B = Body()
    R = B.R
    c = Clip("noodle_stir_lead", ST_N)
    setup(c)
    c.tool_side, c.tool_name = "R", "chopsticks_long"
    c.fn("tool", lambda fr: tool_tuple(*_stir_tool(fr)))
    for s, x in (("R", -0.008), ("L", 0.008)):
        c.fn(f"arm.{s}", lambda fr, s=s, x=x: tuple((lambda o, q: o + q @ dyn_pt((x, 0.004, CHOP_LONG_GRIPS[1])))(*_stir_tool(fr)) + Vector((0, 0.002, PAW_PROP)) - R.head(f"hand.{s}")))
    c.poses([(0, {"hand.R": (-40, 0, 70), "hand.L": (-40, 0, -70), "elbow.R": (-0.6, 0.3, -1), "elbow.L": (0.6, 0.3, -1), "curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])
    body_keys(c, B, STIR_BODY)
    c.lags.update({"aim.head": 2.5, "aim.neck": 1.5, "aim.chest": 1.0})
    ears(c, [(0, (2, 0), (2, 0)), (19, (6, -2), (2, 2)), (37, (2, 0), (2, 0)), (56, (-10, 6), (-10, 6)), (64, (-20, 8), (-20, 8), FAST), (70, (2, 0), (2, 0))])
    twitch(c, [10, 30, 60])
    blinks(c, [(0, 0.1, 0.0), (44, 0.4, 0.3), (56, 0.6, 0.0), (61, 0.0, 0.0), (64, 0.9, 0.2, FAST), (68, 0.1, 0.0)])
    c.events += [(56, "lift", {}), (64, "splash", {})]
    c.extras["crew"] = dict(partnerAt=STIR_PARTNER, grips=[2])
    c.extras["potStation"] = dict(fwd=STAND_POT[0], rim=STAND_POT[1], radius=POT_R, water=WATER)
    return c


def noodle_stir_partner():
    B = Body()
    c = Clip("noodle_stir_partner", ST_N)
    setup(c)
    partner_from(c, B, STIR_BODY, lag=2.0)
    twitch(c, [16, 46])
    blinks(c, [(0, 0.1), (56, 0.6), (62, 0.0), (66, 0.9, 0.2, FAST), (70, 0.1)])
    return c


# =================================================================================
# tip_pot_a / tip_pot_b (one-shot 150): porter_a and porter_b reared on their stands at the two
# handles, facing each other across the pot, paws together on the handle bar. Settle the grip,
# a glance and a nod, a wind-up squat, the HEAVE (the pot rocks onto its bottom edge on the sink
# rim and tips toward porter_a's left), the steam burst (heads turn away, eyes squeezed, ears
# pinned), two shakes, a slow braced return, CLUNK, let go, a shake-out and a shared look.
# =================================================================================
TP_N = 150


def tip_theta():
    return Curve([(0, 0.0), (32, 0.0, EASE), (44, 8.0), (58, 22.0), (72, TIP_MAX, EASE), (80, TIP_MAX - 1), (83, TIP_MAX + 3, FAST), (87, TIP_MAX - 1), (91, TIP_MAX + 2, FAST), (98, TIP_MAX, EASE), (116, 12.0), (124, 0.0, HIT), (127, 0.6), (130, 0.0, EASE)], None)


def pot_frame(th):
    Rq = L.E(0, th, 0)
    pivot = Vector((POT_R - TIP_XOFF, -TIP_DIST, -TIP_STEP))
    base = pivot + Rq @ Vector((-POT_R, 0, 0))
    return base, Rq


def handle_pt(th):
    base, Rq = pot_frame(th)
    return base + Rq @ Vector((0.0, HANDLE_R - 0.002, HANDLE_H))


TIP_BODY = [
    (0, dict(lean=22, head=-10, yaw=-14, dx=-0.010, tail=dict(sway=0.1)), EASE),
    (8, dict(lean=20, head=-2, yaw=-10, head_yaw=16, dx=-0.010), EASE),
    (14, dict(lean=24, head=-14, yaw=-12, head_yaw=10, dx=-0.010), FAST),
    (20, dict(lean=22, head=-6, yaw=-12, dx=-0.010), EASE),
    (32, dict(lean=32, curl=4, head=-14, yaw=-18, dx=-0.012, dz=-0.012, tail=dict(lift=0.3)), EASE),
    (44, dict(lean=18, curl=-2, head=-4, yaw=-2, dx=-0.002, dz=0.004, tail=dict(lift=-0.1, sway=-0.2), feet={"L": (0, 0), "R": (16, -6)}), FAST),
    (58, dict(lean=16, curl=-3, head=-2, yaw=10, side=6, dx=0.010, dz=0.006, tail=dict(lift=-0.2, sway=-0.3), feet={"L": (0, 0), "R": (20, -8)})),
    (64, dict(lean=6, curl=-5, head=6, yaw=12, side=8, head_yaw=-34, dx=0.012, dy=0.006, dz=0.004, tail=dict(lift=-0.3, sway=-0.4), feet={"L": (-6, 4), "R": (20, -8)}), FAST),
    (72, dict(lean=8, curl=-5, head=4, yaw=14, side=8, head_yaw=-30, dx=0.014, dy=0.006, dz=0.004, tail=dict(lift=-0.3, sway=-0.4), feet={"L": (-6, 4), "R": (22, -8)}), EASE),
    (83, dict(lean=12, curl=-3, head=0, yaw=16, side=8, head_yaw=-24, dx=0.015, dy=0.004, dz=0.001), FAST),
    (87, dict(lean=8, curl=-5, head=4, yaw=14, side=8, head_yaw=-26, dx=0.014, dy=0.006, dz=0.004)),
    (91, dict(lean=12, curl=-3, head=0, yaw=16, side=8, head_yaw=-20, dx=0.015, dy=0.004, dz=0.001), FAST),
    (98, dict(lean=12, curl=-2, head=-4, yaw=12, side=6, head_yaw=-8, dx=0.013, dy=0.002, dz=0.003), EASE),
    (116, dict(lean=4, curl=-4, head=-6, yaw=-6, dx=0.0, dy=0.008, dz=-0.006, tail=dict(lift=0.2), feet={"L": (-8, 6), "R": (-8, 6)})),
    (124, dict(lean=28, curl=3, head=-12, yaw=-14, dx=-0.010, dz=-0.012, tail=dict(lift=0.3, sway=0.2)), HIT),
    (130, dict(lean=24, curl=2, head=-14, yaw=-14, dx=-0.010, dz=-0.007), EASE),
    (140, dict(lean=8, curl=-2, head=4, head_yaw=10, dx=-0.004, tail=dict(curl=0.3)), EASE),
    (TP_N, dict(lean=12, head=-6, head_yaw=8), EASE),
]


def tip_pot(side="a"):
    B = Body()
    R = B.R
    c = Clip("tip_pot_" + side, TP_N, loop=False)
    setup(c)
    TH = tip_theta()
    if side == "a":
        c.tool_side, c.tool_name = "R", "pot"

        def tool(fr):
            base, Rq = pot_frame(TH(fr))
            d = Rq @ Vector((0, 0, 1))
            F = L.frame_from(d, Rq @ Vector((1, 0, 0)))
            F0 = L.frame_from(Vector((0, -1, 0)), Vector((0, 0, 1)))
            return tool_tuple(base, (F @ F0.transposed()).to_quaternion())

        c.fn("tool", tool)
    sm = lambda k: k * k * (3 - 2 * k)
    for s, sg in (("R", -1), ("L", 1)):
        def f(fr, s=s, sg=sg):
            p = handle_pt(TH(min(fr, 126))) + Vector((sg * 0.0, 0.006, sg * 0.007))
            if fr > 126:
                p = p.lerp(Vector((sg * 0.007, -0.026, 0.076)), sm(min(1.0, (fr - 126) / 12)))
            return tuple(p + Vector((0, 0.002, PAW_PROP)) - R.head(f"hand.{s}"))
        c.fn(f"arm.{s}", f)
    c.poses([(0, {"hand.R": (-20, 0, 80), "hand.L": (-20, 0, -80), "elbow.R": (-0.8, 0.6, -0.6), "elbow.L": (0.8, 0.6, -0.6), "curl.L": (80, 84, 88, 90), "curl.R": (80, 84, 88, 90)}), (124, {"curl.L": (80, 84, 88, 90), "curl.R": (80, 84, 88, 90)}), (130, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)}), (134, {"curl.L": (0, 0, 5, 10), "curl.R": (0, 0, 5, 10), "spread.L": 14, "spread.R": 14}, FAST), (138, {"curl.L": (30, 35, 40, 45), "curl.R": (30, 35, 40, 45), "spread.L": 0, "spread.R": 0}, FAST)])
    keys = TIP_BODY
    if side == "b":
        # porter_b drives from lower hips and leans in, reacts to the steam 3 f earlier
        keys = [(k[0] if not (60 <= k[0] <= 100) else k[0] - 3, dict(k[1], lean=k[1].get("lean", 12) + 6, dz=k[1].get("dz", 0) - 0.004), k[2] if len(k) > 2 else "auto") for k in TIP_BODY]
    body_keys(c, B, keys)
    c.lags.update({"aim.head": 1.6, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (14, (8, 0), (8, 0)), (32, (-6, 4), (-6, 4)), (44, (12, -4), (12, -4)), (62, (-36, 14), (-32, 14), FAST), (98, (-10, 6), (-10, 6)), (124, (16, -4), (16, -4), HIT), (136, (0, 0), (0, 0)), (TP_N, (6, -2), (6, -2))])
    twitch(c, [10, 62, 66, 140])
    blinks(c, [(0, 0.0, 0.0), (14, 0.0, 0.2), (20, 0.0, 0.0), (30, 0.4, 0.0), (44, 0.6, 0.3, FAST), (58, 0.5, 0.2), (62, 1.0, 0.3, FAST), (90, 0.9, 0.1), (100, 0.3, 0.0), (116, 0.6, 0.2), (124, 0.0, 0.4, HIT), (134, 0.6, 0.3), (142, 0.0, 0.0)])
    c.events += [(44, "heave", {}), (54, "pour", {}), (60, "steam", {}), (70, "release", {"what": "noodles"}), (124, "contact", {"what": "pot"})]
    c.extras["noBlink"] = [[58 / L.FPS, 104 / L.FPS]]
    c.extras["potStation"] = dict(dist=TIP_DIST, xoff=TIP_XOFF, radius=POT_R, step=TIP_STEP, tipMax=TIP_MAX, handle=[HANDLE_R, HANDLE_H])
    c.extras["potTilt"] = [round(TH(f), 2) for f in range(TP_N + 1)]
    if side == "b":
        mirror_clip(c)
        c.tool_side = None
    return c


def mirror_clip(c):
    """mirror every channel across X (L<->R). Aims mirror as directions; arm targets as offsets."""
    old = dict(c.ch)
    swap = lambda n: n.replace(".L", ".~").replace(".R", ".L").replace(".~", ".R")
    new = {}
    for n, fn in old.items():
        if n == "tool":
            continue
        m = swap(n)
        if n.startswith("aim.") or n.startswith("arm.") or n.startswith("elbow.") or n.startswith("knee.") or n == "hips.loc":
            new[m] = (lambda fn: lambda fr: MX(fn(fr)))(fn)
        elif n.startswith("foot."):
            new[m] = (lambda fn: lambda fr: (lambda v: (-v[0], v[1], v[2], -v[3], v[4], v[5]))(fn(fr)))(fn)
        elif n.startswith("curl.") or n.startswith("spread."):
            new[m] = fn
        else:
            new[m] = (lambda fn: lambda fr: (lambda v: (v[0], -v[1], -v[2]))(fn(fr)))(fn)
    c.ch = new
    c.lags = {swap(k): v for k, v in c.lags.items()}
    fc = dict(c.face)
    for k in list(fc):
        if k.endswith("_L") or k.endswith("_R"):
            c.face[k[:-1] + ("R" if k.endswith("_L") else "L")] = fc[k]


def tip_pot_a():
    return tip_pot("a")


def tip_pot_b():
    return tip_pot("b")


# =================================================================================
# portion_lead / _partner (one-shot 96): long chopsticks, the lead on grips 0/1, the partner on 2.
# Dive into the colander (left-front), pinch a clump ('grab'), heavy lift with a counter-lean,
# swing across with a hip turn, lower into the bowl (right-front), jiggle release ('release').
# =================================================================================
PO_N = 96
PO_GRAB, PO_REL = 24, 66


def _po_tip():
    C, Bw = COL_AT, BOWL_AT
    cin = (C[0] + 0.020, C[1] - 0.020, 0.036)
    bin_ = (Bw[0] - 0.010, Bw[1] - 0.012, 0.024)
    return Curve([(0, (0.040, -0.200, 0.020), EASE), (12, (cin[0], cin[1], 0.110)), (20, (cin[0], cin[1], cin[2] + 0.010)), (PO_GRAB, cin, EASE), (30, (cin[0] + 0.002, cin[1], cin[2] - 0.002), EASE),
                  (40, (cin[0] - 0.010, cin[1] + 0.010, 0.110)), (46, (cin[0] - 0.014, cin[1] + 0.012, 0.118), EASE), (54, (0.0, -0.230, 0.110)), (60, (bin_[0], bin_[1], 0.080)), (64, (bin_[0], bin_[1], bin_[2] + 0.010), EASE),
                  (PO_REL, (bin_[0] + 0.004, bin_[1], bin_[2] + 0.004)), (68, (bin_[0] - 0.004, bin_[1], bin_[2] + 0.006)), (70, (bin_[0] + 0.003, bin_[1], bin_[2] + 0.004)), (76, (bin_[0], bin_[1], 0.060), EASE), (82, (bin_[0] + 0.008, bin_[1], 0.032), FAST), (86, (bin_[0], bin_[1], 0.070)), (PO_N, (0.040, -0.200, 0.020), EASE)], None)


def _po_hand():
    h = (0.0, -0.020, 0.078)
    return Curve([(0, h, EASE), (12, (0.004, -0.028, 0.084)), (PO_GRAB, (0.006, -0.030, 0.080), EASE), (46, (0.004, -0.016, 0.088), EASE), (60, (-0.006, -0.028, 0.082)), (PO_REL, (-0.006, -0.030, 0.078), EASE), (86, (-0.004, -0.024, 0.080)), (PO_N, h, EASE)], None)


def _po_tool(fr, TP=None, HP=None):
    T, H = Vector(_PO_T(fr)), Vector(_PO_H(fr))
    d = (T - H).normalized()
    origin = H - d * (CHOP_LONG_GRIPS[0] + CHOP_LONG_GRIPS[1]) * 0.5
    F = L.frame_from(d, Vector((0, 0, 1)))
    F0 = L.frame_from(Vector((0, -1, 0)), Vector((0, 0, 1)))
    return origin, (F @ F0.transposed()).to_quaternion()


_PO_T, _PO_H = None, None

PO_BODY = [(0, dict(), EASE), (12, dict(lean=24, curl=3, head=-24, yaw=14, side=4, dz=-0.004, tail=dict(sway=-0.2)), EASE), (PO_GRAB, dict(lean=30, curl=4, head=-30, yaw=16, side=4, dz=-0.008, tail=dict(lift=0.2, sway=-0.2)), EASE),
           (40, dict(lean=6, curl=-4, head=-10, yaw=12, side=2, dy=0.008, dz=-0.004, tail=dict(lift=-0.1, sway=-0.1), feet={"L": (-8, 6), "R": (-8, 6)})), (46, dict(lean=4, curl=-4, head=-8, yaw=10, dy=0.009, dz=-0.004, feet={"L": (-8, 6), "R": (-8, 6)}), EASE),
           (56, dict(lean=16, head=-14, yaw=-6, side=-2, dz=-0.004, tail=dict(sway=0.2))), (PO_REL, dict(lean=28, curl=3, head=-28, yaw=-14, side=-4, dz=-0.008, tail=dict(lift=0.2, sway=0.3)), EASE),
           (76, dict(lean=22, head=-22, yaw=-12, head_roll=8, dz=-0.004), EASE), (82, dict(lean=30, head=-30, yaw=-12, dz=-0.008), FAST), (PO_N, dict(), EASE)]


def portion_lead():
    global _PO_T, _PO_H
    _PO_T, _PO_H = _po_tip(), _po_hand()
    B = Body()
    R = B.R
    c = Clip("portion_lead", PO_N, loop=False)
    setup(c)
    c.tool_side, c.tool_name = "R", "chopsticks_long"
    T, H = _po_tip(), _po_hand()

    def tool(fr):
        Tv, Hv = Vector(T(fr)), Vector(H(fr))
        d = (Tv - Hv).normalized()
        origin = Hv - d * CHOP_LONG_GRIPS[1]
        F = L.frame_from(d, Vector((0, 0, 1)))
        F0 = L.frame_from(Vector((0, -1, 0)), Vector((0, 0, 1)))
        return origin, (F @ F0.transposed()).to_quaternion()

    c.fn("tool", lambda fr: tool_tuple(*tool(fr)))
    for s, x in (("R", -0.008), ("L", 0.008)):
        c.fn(f"arm.{s}", lambda fr, s=s, x=x: tuple((lambda o, q: o + q @ dyn_pt((x, 0.004, CHOP_LONG_GRIPS[1])))(*tool(fr)) + Vector((0, 0.002, PAW_PROP)) - R.head(f"hand.{s}")))
    c.poses([(0, {"hand.R": (-40, 0, 70), "hand.L": (-40, 0, -70), "elbow.R": (-0.6, 0.3, -1), "elbow.L": (0.6, 0.3, -1), "curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])
    body_keys(c, B, PO_BODY)
    c.lags.update({"aim.head": 1.5, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (PO_GRAB, (10, -2), (4, 2)), (40, (-10, 6), (-10, 6)), (PO_REL, (4, 2), (10, -2)), (82, (-8, 4), (-8, 4), FAST), (PO_N, (0, 0), (0, 0), EASE)])
    twitch(c, [8, 50, 88])
    blinks(c, [(0, 0.0, 0.0), (PO_GRAB, 0.3, 0.0), (36, 0.6, 0.3), (46, 0.2, 0.0), (PO_REL, 0.3, 0.0), (80, 0.0, 0.0), (82, 0.9, 0.0, FAST), (86, 0.0, 0.0)])
    c.events += [(PO_GRAB, "grab", {}), (PO_REL - 2, "contact", {"what": "bowl"}), (PO_REL, "release", {})]
    c.extras["crew"] = dict(partnerAt=PORTION_PARTNER, grips=[3])
    c.extras.update(colander=COL_AT, bowl=BOWL_AT)
    return c


def portion_partner():
    B = Body()
    c = Clip("portion_partner", PO_N, loop=False)
    setup(c)
    partner_from(c, B, PO_BODY, lag=2.0, mirror=0.8)
    twitch(c, [14, 56])
    blinks(c, [(0, 0.0), (38, 0.6, 0.3), (48, 0.0, 0.0)])
    return c


# =================================================================================
# ladle_lead / _partner (one-shot 84): the 27 cm ladle from a step at the wok, the lead on grips
# 0/1 (handle end), the partner on grip 2. Dip at the far side, drag through the sauce toward the
# rats ('scoop'), a slow full lift (both lean back), drain, out over the rim, carry pose.
# ladle_pour_lead / _partner (one-shot 78): the cup over the bowl, a slow tilt by rolling the
# handle ('pour'), a drizzle loop, roll back, two drip taps, carry pose.
# =================================================================================
LD_N, LP_N = 84, 78


def _ladle_tool(pos_keys, ang_keys, loop_len=None):
    P, A = Curve(pos_keys, loop_len), Curve(ang_keys, loop_len)
    g = LADLE_GRIPS[1][0]

    def f(fr):
        a = A(fr)
        q = toolq(*a)
        hand = Vector(P(fr))
        return hand - q @ dyn_pt((0, 0, g)), q
    return f


def _ladle_common(c, B, tf, body):
    R = B.R
    c.fn("tool", lambda fr: tool_tuple(*tf(fr)))
    z, y = LADLE_GRIPS[1]
    for s, x in (("R", -0.008), ("L", 0.008)):
        c.fn(f"arm.{s}", lambda fr, s=s, x=x: tuple((lambda o, q: o + q @ dyn_pt((x, y + 0.006, z)))(*tf(fr)) + Vector((0, 0.002, PAW_PROP)) - R.head(f"hand.{s}")))
    c.poses([(0, {"hand.R": (-40, 0, 70), "hand.L": (-40, 0, -70), "elbow.R": (-0.6, 0.3, -1), "elbow.L": (0.6, 0.3, -1), "curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])
    body_keys(c, B, body)
    c.lags.update({"aim.head": 1.5, "aim.neck": 0.8})


LD_BODY = [(0, dict(lean=14, head=-10), EASE), (10, dict(lean=20, head=-16, dz=0.002, feet={"L": (8, -2), "R": (8, -2)})), (22, dict(lean=30, curl=3, head=-28, dz=0.000, dy=-0.004, tail=dict(lift=0.2), feet={"L": (10, -4), "R": (10, -4)}), EASE),
           (34, dict(lean=26, curl=2, head=-26, dz=-0.004, dy=0.002, tail=dict(lift=0.1)), EASE), (48, dict(lean=4, curl=-4, head=-10, dy=0.008, dz=-0.006, tail=dict(lift=-0.1), feet={"L": (-8, 6), "R": (-8, 6)})),
           (56, dict(lean=4, curl=-4, head=-8, dy=0.008, dz=-0.005, head_roll=6, feet={"L": (-8, 6), "R": (-8, 6)}), EASE), (68, dict(lean=12, head=-4, dz=-0.002), EASE), (LD_N, dict(lean=14, head=-10), EASE)]


def ladle_lead():
    B = Body()
    c = Clip("ladle_lead", LD_N, loop=False)
    setup(c)
    c.tool_side, c.tool_name = "R", "ladle"
    carry = (0.0, -0.020, 0.078)
    tf = _ladle_tool([(0, carry, EASE), (10, (0.0, -0.026, 0.088)), (22, (0.0, -0.030, 0.086), EASE), (34, (0.0, -0.020, 0.084), EASE), (48, (0.0, -0.016, 0.094)), (56, (0.0, -0.018, 0.092), EASE), (68, carry, EASE), (LD_N, carry, EASE)],
                     [(0, (0, 4, 0), EASE), (10, (0, -8, 0)), (22, (0, -18, 0), EASE), (34, (0, -12, -6), EASE), (48, (0, -2, 0)), (56, (0, 0, 0), EASE), (68, (0, 4, 0), EASE), (LD_N, (0, 4, 0), EASE)])
    _ladle_common(c, B, tf, LD_BODY)
    ears(c, [(0, (0, 0), (0, 0)), (22, (10, -2), (10, -2)), (48, (-8, 4), (-8, 4)), (60, (8, -2), (8, -2)), (LD_N, (0, 0), (0, 0), EASE)])
    twitch(c, [12, 62, 66])
    blinks(c, [(0, 0.0, 0.0), (22, 0.3, 0.1), (44, 0.6, 0.3), (56, 0.2, 0.0), (64, 0.6, 0.0), (70, 0.0, 0.0)])
    c.events += [(22, "contact", {"what": "sauce"}), (34, "scoop", {}), (48, "lift", {})]
    c.extras["crew"] = dict(partnerAt=LADLE_PARTNER, grips=[3])
    c.extras["wok"] = dict(fwd=WOK_FWD, rim=WOK_RIM, step=round(0.121 - WOK_RIM, 3))
    return c


def ladle_partner():
    B = Body()
    c = Clip("ladle_partner", LD_N, loop=False)
    setup(c)
    partner_from(c, B, LD_BODY, lag=2.0)
    twitch(c, [18, 58])
    return c


LP_BODY = [(0, dict(lean=14, head=-10), EASE), (14, dict(lean=22, head=-24, dz=0.0), EASE), (28, dict(lean=24, curl=2, head=-28, yaw=4, head_roll=-6), EASE), (50, dict(lean=24, curl=2, head=-28, yaw=-2), EASE),
           (58, dict(lean=18, head=-18, dz=0.002)), (61, dict(lean=22, head=-22, dz=-0.002), FAST), (64, dict(lean=18, head=-18, dz=0.002)), (67, dict(lean=21, head=-21, dz=-0.001), FAST), (LP_N, dict(lean=14, head=-10), EASE)]


def ladle_pour_lead():
    B = Body()
    c = Clip("ladle_pour_lead", LP_N, loop=False)
    setup(c)
    c.tool_side, c.tool_name = "R", "ladle"
    carry = (0.0, -0.020, 0.078)
    over = (0.0, -0.024, 0.082)
    tf = _ladle_tool([(0, carry, EASE), (14, over, EASE), (28, (0.002, -0.024, 0.078)), (34, (-0.002, -0.026, 0.078)), (40, (0.002, -0.026, 0.078)), (46, (-0.002, -0.024, 0.078)), (52, over, EASE), (58, over), (61, (0.0, -0.024, 0.079), FAST), (64, over), (67, (0.0, -0.024, 0.080), FAST), (LP_N, carry, EASE)],
                     [(0, (0, 4, 0), EASE), (14, (0, 0, 0), EASE), (28, (0, -4, -60)), (34, (2, -4, -70)), (40, (0, -4, -66)), (46, (-2, -4, -70)), (52, (0, -2, -64)), (58, (0, 0, 0), EASE), (61, (0, -4, 0), FAST), (64, (0, 0, 0)), (67, (0, -3, 0), FAST), (LP_N, (0, 4, 0), EASE)])
    _ladle_common(c, B, tf, LP_BODY)
    ears(c, [(0, (0, 0), (0, 0)), (28, (10, -2), (8, -2)), (61, (-6, 2), (-6, 2), FAST), (LP_N, (0, 0), (0, 0), EASE)])
    twitch(c, [10, 70])
    blinks(c, [(0, 0.0, 0.0), (20, 0.3, 0.1), (50, 0.3, 0.1), (56, 0.0, 0.0), (66, 0.7, 0.0), (72, 0.0, 0.0)])
    c.events += [(28, "pour", {}), (28, "contact", {"what": "pour"}), (61, "flick", {})]
    c.extras["crew"] = dict(partnerAt=LADLE_PARTNER, grips=[3])
    c.extras["bowl"] = dict(fwd=POUR_BOWL, rim=BOWL_RIM)
    return c


def ladle_pour_partner():
    B = Body()
    c = Clip("ladle_pour_partner", LP_N, loop=False)
    setup(c)
    partner_from(c, B, LP_BODY, lag=2.0)
    twitch(c, [16, 66])
    return c


# =================================================================================
# sprinkle (one-shot 110): the greens dish on the counter at the rat's left; a stoop and a two-
# paw scoop of greens ('pinch'), rise and turn to the bowl ahead, paws rub and scatter ('contact')
# while stepping the scatter across the bowl; a second smaller scatter; then a proud little
# rear-up: tall, chin up, eyes shut, tail curling, a bounce on the toes; settle.
# =================================================================================
SP_N = 110
SP_DISH = (0.048, -0.030)


def sprinkle():
    B = Body()
    R = B.R
    c = Clip("sprinkle", SP_N, loop=False)
    setup(c)
    dish = (SP_DISH[0], SP_DISH[1] - 0.004, 0.012)
    over = (0.0, -0.040, 0.084)
    pp = lambda p, gap=0.007, h=((-60, 0, 90), (-60, 0, -90)): paws(R, (p[0] - gap, p[1], p[2]), (p[0] + gap, p[1], p[2]), hand_R=h[0], hand_L=h[1])
    scoop_h = ((-90, 0, 40), (-90, 0, -40))
    rub_h = ((10, 0, 80), (10, 0, -80))
    c.poses([(0, paws(R, *REST_PAWS), EASE), (10, pp((dish[0] - 0.010, dish[1], dish[2] + 0.020), 0.008, scoop_h)), (16, pp(dish, 0.010, scoop_h), EASE), (20, pp(dish, 0.005, scoop_h), FAST),
             (30, pp(over, 0.004, rub_h), EASE), (34, pp((over[0] + 0.004, over[1], over[2]), 0.007, rub_h), FAST), (38, pp((over[0] - 0.004, over[1] - 0.002, over[2]), 0.004, rub_h), FAST), (42, pp((over[0] - 0.008, over[1], over[2]), 0.007, rub_h), FAST),
             (50, pp((dish[0] - 0.006, dish[1], dish[2] + 0.004), 0.006, scoop_h), EASE), (54, pp((dish[0] - 0.006, dish[1], dish[2] + 0.004), 0.004, scoop_h), FAST), (62, pp((over[0] + 0.006, over[1], over[2]), 0.004, rub_h), EASE),
             (66, pp((over[0] + 0.002, over[1], over[2]), 0.007, rub_h), FAST), (70, pp((over[0] - 0.002, over[1], over[2]), 0.004, rub_h), FAST),
             (78, pp((0.0, -0.022, 0.070), 0.008), EASE), (86, pp((0.0, -0.030, 0.098), 0.016, ((40, 0, 90), (40, 0, -90))), FAST), (98, pp((0.0, -0.030, 0.096), 0.015, ((40, 0, 90), (40, 0, -90))), EASE), (SP_N, paws(R, *REST_PAWS), EASE)])
    yaw_dish = math.degrees(math.atan2(SP_DISH[0], -SP_DISH[1]))
    body_keys(c, B, [
        (0, dict(), EASE), (10, dict(lean=34, curl=4, head=-28, yaw=yaw_dish * 0.6, side=6, dz=-0.008, tail=dict(sway=-0.2)), EASE), (20, dict(lean=44, curl=6, head=-30, yaw=yaw_dish * 0.7, side=8, dz=-0.012, tail=dict(lift=0.2, sway=-0.2)), FAST),
        (30, dict(lean=16, head=-18, dz=0.0, tail=dict(sway=0.1))), (42, dict(lean=18, head=-20, yaw=-4, dz=-0.002, tail=dict(sway=0.2)), EASE),
        (52, dict(lean=40, curl=5, head=-28, yaw=yaw_dish * 0.7, side=8, dz=-0.011, tail=dict(lift=0.2, sway=-0.2)), EASE), (62, dict(lean=16, head=-18, tail=dict(sway=0.1))), (70, dict(lean=18, head=-20, yaw=-4, dz=-0.002), EASE),
        (78, dict(lean=22, curl=3, head=-12, dz=-0.010, tail=dict(lift=0.2)), EASE),                                  # dip: the anticipation
        (86, dict(lean=-6, curl=-6, head=22, dz=0.012, tail=dict(lift=0.4, curl=0.6), feet={"L": (26, -10), "R": (26, -10)}), FAST),   # proud rear-up on the toes
        (92, dict(lean=-4, curl=-6, head=20, dz=0.010, head_roll=6, tail=dict(lift=0.4, curl=0.7), feet={"L": (22, -8), "R": (22, -8)})),
        (98, dict(lean=-2, curl=-5, head=18, dz=0.004, head_roll=-4, tail=dict(lift=0.3, curl=0.6)), EASE),
        (SP_N, dict(), EASE)])
    c.lags.update({"aim.head": 1.4, "aim.neck": 0.8})
    ears(c, [(0, (4, 0), (4, 0)), (20, (12, -2), (6, 2)), (34, (4, 0), (4, 0)), (54, (12, -2), (6, 2)), (78, (-10, 6), (-10, 6)), (86, (20, -6), (20, -6), FAST), (98, (10, -2), (10, -2)), (SP_N, (0, 0), (0, 0), EASE)])
    twitch(c, [8, 24, 56, 92, 96])
    blinks(c, [(0, 0.0, 0.0), (34, 0.4, 0.0), (42, 0.0, 0.0), (78, 0.3, 0.0), (86, 0.9, 0.2, FAST), (98, 0.85, 0.1), (104, 0.0, 0.0)])
    c.events += [(20, "pinch", {}), (34, "contact", {"what": "greens"}), (54, "pinch", {}), (66, "contact", {"what": "greens"}), (86, "flourish", {})]
    c.extras["noBlink"] = [[84 / L.FPS, 104 / L.FPS]]
    c.extras["bowl"] = dict(fwd=SPRINKLE_BOWL, rim=BOWL_RIM)
    c.extras["dish"] = SP_DISH
    return c


# ---------------------------------------------------------------------------------
# reach assist: reared paws reach only ~1.5 cm ahead of the root (front limb 0.031), so every
# forward reach is carried by the spine. Per sampled frame, find the extra forward lean (spine and
# neck aims pitched forward, pelvis eased forward and down) that brings both paws onto their
# targets, smooth it and layer it on. The head aim is left alone so the gaze stays on the work.
# ---------------------------------------------------------------------------------
LEAN_CH = (("aim.spine_01", 0.55), ("aim.spine_02", 0.8), ("aim.chest", 1.0), ("aim.neck", 0.7))
ASSIST_MAX = 50.0


def reach_assist(c, step=3):
    R = L.CURRENT_REST
    if c.ch.get("arm.L") is None and c.ch.get("arm.R") is None:
        return c
    base = {k: c.ch[k] for k, _ in LEAN_CH if k in c.ch}
    hl0, fL0, fR0 = c.ch.get("hips.loc"), c.ch.get("foot.L"), c.ch.get("foot.R")
    state = {"d": (0.0, 0.0), "fn": None}

    def dl(fr):
        return state["d"] if state["fn"] is None else state["fn"](fr)

    for k, w in LEAN_CH:
        if k in base:
            c.fn(k, (lambda k, w: lambda fr: tuple(L.E(dl(fr)[0] * w, 0, 0) @ Vector(base[k](fr))))(k, w))
    if hl0 is not None:
        c.fn("hips.loc", lambda fr: (lambda v, d: (v[0], v[1] - 0.00022 * d[0], v[2] - 0.00010 * d[0] + d[1]))(hl0(fr), dl(fr)))
    # rising on the toes: heels come up with the hips
    for k, f0 in (("foot.L", fL0), ("foot.R", fR0)):
        if f0 is not None:
            c.fn(k, (lambda f0: lambda fr: (lambda v, d: tuple(v[:4]) + (v[4] + d[1] * 2200.0, v[5] - d[1] * 800.0))(L._vec(f0(fr), 6), dl(fr)))(f0))
    lag_backup = dict(c.lags)
    for k, _ in LEAN_CH:
        c.lags.pop(k, None)

    def err(fr, d):
        state["d"] = d
        p = L.solve_frame(c, R, fr)
        Dc, P = p.fk()
        e = 0.0
        for s in ("L", "R"):
            av = c.get(f"arm.{s}", fr)
            if av is not None:
                e = max(e, (P[f"hand.{s}"] - (R.head(f"hand.{s}") + Vector(L._vec(av)))).length)
        return e

    last = c.length if not c.loop else c.length - 1
    frames = list(range(0, last + 1, step))
    if frames[-1] != last:
        frames.append(last)
    ds = []
    for fr in frames:
        e0 = err(fr, (0.0, 0.0))
        if e0 < 0.002:
            ds.append((0.0, 0.0))
            continue
        best = (e0, (0.0, 0.0))
        for lift in (0.0, 0.004, 0.008, 0.012):
            for d in range(0, int(ASSIST_MAX) + 1, 5):
                score = err(fr, (float(d), lift)) + d * 0.00004 + lift * 0.15
                if score < best[0]:
                    best = (score, (float(d), lift))
        ds.append(best[1])
    sm = []
    for i in range(len(ds)):
        w = ds[max(0, i - 1): i + 2]
        sm.append(tuple(0.5 * max(x[j] for x in w) + 0.5 * sum(x[j] for x in w) / len(w) for j in (0, 1)))
    if c.loop:
        state["fn"] = Curve([(f, d, "auto") for f, d in zip(frames, sm) if f < c.length], c.length)
    else:
        state["fn"] = Curve([(f, d, "auto") for f, d in zip(frames, sm)], None)
    c.lags = lag_backup
    c.extras["reachAssist"] = dict(maxLean=round(max(x[0] for x in sm), 1), maxLift=round(max(x[1] for x in sm), 4))
    return c


def _assisted(fn):
    def f():
        return reach_assist(fn())
    f.__name__ = fn.__name__
    return f


CLIPS = [_assisted(f) for f in (faucet_ride, rinse_lead, rinse_partner, slice_lead, slice_rock, slice_scrape, drop_in, noodle_stir_lead, noodle_stir_partner,
         tip_pot_a, tip_pot_b, portion_lead, portion_partner, ladle_lead, ladle_partner, ladle_pour_lead, ladle_pour_partner, sprinkle)]


# ---------------------------------------------------------------------------------
# reach checker: blender -b --factory-startup -P tools/blender/anim_clips_noodles.py -- --check [names] [--v]
# prints, per clip, the worst paw-target miss (target vs solved wrist) and the frame; --v lists frames > 4 mm
# ---------------------------------------------------------------------------------
def _check():
    import sys as _s
    import os as _o
    import bpy

    argv = _s.argv[_s.argv.index("--") + 1:] if "--" in _s.argv else []
    names = [a for a in argv[1:] if not a.startswith("--")]
    only = set(names[0].split(",")) if names else None
    rig = _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), "..", "..", "assets", "build", "ext", "rat_v2.glb")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=rig, bone_heuristic="TEMPERANCE")
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    L.CURRENT_REST = R = L.Rest(arm)
    for fn in CLIPS:
        c = fn()
        if only and c.name not in only:
            continue
        worst, bad = {}, {}
        for fr in range(0, c.length + (0 if c.loop else 1)):
            p = L.solve_frame(c, R, fr)
            Dc, P = p.fk()
            for s in ("L", "R"):
                av = c.get(f"arm.{s}", fr)
                if av is None:
                    continue
                want = R.head(f"hand.{s}") + Vector(L._vec(av))
                e = (P[f"hand.{s}"] - want).length
                if e > worst.get(s, (0, 0))[0]:
                    worst[s] = (e, fr, tuple(round(x * 1000) for x in (want - P[f"upper_arm.{s}"])))
                if e > 0.004:
                    bad.setdefault(s, []).append(fr)
        print("CHECK %-20s " % c.name + "  ".join("%s %.1fmm@%d need%s" % (s, w[0] * 1000, w[1], w[2]) for s, w in worst.items()) + "  bad frames: " + " ".join("%s:%d" % (s, len(b)) for s, b in bad.items()))


if __name__ == "__main__":
    _check()
