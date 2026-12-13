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
SPIDER_HOLD = (-0.050, -0.006)     # dyn_spider grip_0 (z, y); basket centre (0.190, -0.006), r 0.05
SPIDER_BASKET = (0.190, -0.006)
BUNDLE_HALF = 0.130                                  # dyn_noodle_bundle: long axis X, r 0.010
POT_R, POT_H = 0.108, 0.171
HANDLE_R, HANDLE_H = 0.145, 0.128
COL_R, COL_RIM = 0.115, 0.086
BOWL_R, BOWL_RIM = 0.060, 0.057
# ------------------------------------------------------------------ station layout (root space)
RINSE_PARTNER = (-0.042, -0.015)   # rinse: partner close at the lead's right, paws on the bunch (grip 1)
RINSE_LIP = 0.030                  # sink lip ahead of the root; the stream falls RINSE_STREAM ahead
RINSE_STREAM = (-0.044, 0.225)     # tap stream (x, ahead) from rinse_spot: env socket_tap_stream
SLICE_BUNCH = 0.085                # slice: bunch axis (lateral) ahead of the lead, under the knife heel
SLICE_PARTNER = (0.040, -0.075)    # slice: the rocker at the lead's left-front, paws on the spine
STAND_POT = (0.155, 0.060)         # stand_noodle_cook: pot centre ahead, rim above the stand top (stand +2.5 cm requested)
WATER = 0.017                      # full water surface above the stand top
STIR_PARTNER = (-0.060, -0.010)
TIP_DIST, TIP_XOFF, TIP_STEP = 0.192, 0.040, 0.070   # porter steps 7 cm (props built 4 cm: requested taller), pot centre ahead
TIP_MAX = 28.0
COL_AT, BOWL_AT = (0.091, -0.233), (-0.091, -0.233)  # portion: colander left-front, bowl right-front (18.2 cm apart, as laid out)
PORTION_PARTNER = (-0.065, -0.005)
WOK_FWD, WOK_RIM = 0.170, 0.075    # ladle: from a step (wok rim 0.121 above the deck - step ~0.046)
LADLE_PARTNER = (-0.045, -0.005)
POUR_BOWL = 0.275                  # pour spot behind the bowl centre: the cranked cup hangs 26 cm ahead of a chest hold
SPRINKLE_BOWL = 0.110
PAW_PROP = 0.004
PLATE_STEP = 0.052                 # plater stands on a 5.2 cm step at each portion spot (colander rim 8.6 cm)
COL_RIM_R, COL_FLOOR = COL_RIM - PLATE_STEP, -PLATE_STEP + 0.030   # relative to the plater's root
BOWL_RIM_R, BOWL_FLOOR = BOWL_RIM - PLATE_STEP, -PLATE_STEP + 0.012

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


def tail_aims(R, base=(0.0, 0.85, -0.38), sway=0.0, lift=0.12, curl=0.0):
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
        # the character's v0.5 reared base (anim_clips_quad.reared_keys): hips high on the haunches,
        # pelvis pitched up REAR_PELVIS, hind feet planted just ahead of the hip joint, heels down
        self.hz_rear = self.m["ankle_z"] + Q.REAR_HIP_K * self.m["hind_len"] - self.m["hip_z"]
        self.rear_feet = {}
        hp_y = R.head("thigh.L").y + 0.006
        for s, sg in (("L", 1), ("R", -1)):
            ax = R.head(f"foot.{s}")
            self.rear_feet[s] = (sg * self.m["hip_w"] * 0.85 - ax.x, -Q.REAR_FOOT_FWD * self.m["hind_len"] - ax.y + hp_y, 0.0, sg * -14.0, 0.0, 0.0)

    def rear(self, lean=12.0, curl=0.0, yaw=0.0, side=0.0, pelvis=None, dy=0.0, dz=0.0, dx=0.0,
             neck=None, head=-8.0, head_yaw=0.0, head_roll=0.0, tail=None, feet=None):
        R = self.R
        out = {"hips.loc": (dx, 0.006 + dy, self.hz_rear + dz)}
        pv = (90 - Q.REAR_PELVIS) + 0.5 * (lean - Q.REAR_LEAN) if pelvis is None else pelvis
        out["hips"] = _euler_to(self.hips_rest, _dir_up(pv, yaw * 0.3, side * 0.5))
        for i, (b, off) in enumerate((("spine_01", 14.0), ("spine_02", 6.0), ("chest", 0.0))):
            out["aim." + b] = _dir_up(lean + off + curl * (i + 1), yaw * (0.5 + 0.25 * i), side * (0.7 + 0.15 * i))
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


REST_PAWS = ((-0.008, -0.010, 0.082), (0.008, -0.010, 0.082))   # the v0.5 reared idle: paws tucked at the chest
CHEST = Vector((0.0, -0.042, 0.065))                              # a two-paw hold at the sternum/belly, ~3.5 cm under the chin (critics v3: "paws at the chin")
GRIP_CURL = (60, 65, 70, 75)


def hold_pose(c, curl=GRIP_CURL, hand=((-40, 0, 70), (-40, 0, -70)), elbow=0.6):
    c.poses([(0, {"hand.R": hand[0], "hand.L": hand[1], "elbow.R": (-elbow, 0.3, -1), "elbow.L": (elbow, 0.3, -1), "curl.L": curl, "curl.R": curl})])


class FnTool:
    """a tool driven by fn(fr) -> (origin, quaternion) in the lead's root space"""

    def __init__(self, c, fn):
        self.fn = fn
        c.fn("tool", lambda fr: tool_tuple(*fn(fr)))

    def point(self, fr, local):
        o, q = self.fn(fr)
        return o + q @ Vector(local)


def aim_q(d, up=(0, 0, 1)):
    """rotation taking the tool's rest tip direction (armature -Y) onto d"""
    F = L.frame_from(Vector(d).normalized(), Vector(up))
    F0 = L.frame_from(Vector((0, -1, 0)), Vector((0, 0, 1)))
    return (F @ F0.transposed()).to_quaternion()


def strain(c, f0, f1, amp=2.0, period=2.6, chans=("aim.chest", "aim.neck")):
    """an effort tremor: tiny out-of-phase yaw jitter on the chest and neck between f0 and f1"""
    for i, k in enumerate(chans):
        base = c.ch.get(k)
        if base is None:
            continue

        def f(fr, base=base, i=i):
            v = base(fr)
            if not (f0 < fr < f1):
                return v
            env = min(1.0, (fr - f0) / 4.0, (f1 - fr) / 4.0)
            a = amp * env * math.sin(2 * math.pi * fr / period + i * 2.1)
            return tuple(L.E(0, 0, a) @ Vector(v))
        c.fn(k, f)


def ear_flicks(c, frames, amt=26.0):
    """quick ear flicks (one side then the other) layered on the ear curves"""
    for s, sg, lag in (("L", 1, 0.0), ("R", -1, 1.0)):
        k = f"ear_01.{s}"
        base = c.ch.get(k)
        if base is None:
            continue

        def f(fr, base=base, sg=sg, lag=lag):
            v = list(base(fr))
            for f0 in frames:
                u = (fr - f0 - lag) / 5.0
                if 0 <= u <= 1:
                    v[0] += amt * math.sin(math.pi * u) * (1 - u)
                    v[2] += sg * amt * 0.5 * math.sin(math.pi * u)
            return tuple(v)
        c.fn(k, f)


def hand_targets(c, R, fn_R, fn_L):
    c.fn("arm.R", lambda fr: tuple(Vector(fn_R(fr)) + Vector((0, 0.002, PAW_PROP)) - R.head("hand.R")))
    c.fn("arm.L", lambda fr: tuple(Vector(fn_L(fr)) + Vector((0, 0.002, PAW_PROP)) - R.head("hand.L")))


def pair(fn, gap=0.007):
    """two paws either side of a centre path"""
    return (lambda fr: Vector(fn(fr)) + Vector((-gap, 0, 0))), (lambda fr: Vector(fn(fr)) + Vector((gap, 0, 0)))


# =================================================================================
# faucet_ride (one-shot 96, scallion_wash): sizes up the lever, a deep crouch (anticipation), springs
# with both arms flung overhead and catches the lever tip; HANGS from it, feet dangling, a pendulum
# swing while the stiff lever gives; it sinks under the rat's weight, a squash landing, then the
# rat rides it the rest of the way down with its whole weight over locked arms; CLUNK at the stop,
# lets go with a spring, and looks up at the running water, pleased (eyes shut, ear flick, tail swish).
# extras.lever = lever angle (rad) per frame.
# =================================================================================
FR_N, FR_CATCH, FR_DOWN, FR_LET = 96, 22, 56, 64
LEVER_TIP = (-0.030, -0.056, 0.138)   # lever tip above/ahead of the root when up (faucet_ride_at stands 7 cm off the lever base)
FR_REACH = 0.118                   # tip height the reared paws reach flat-footed (shoulder 0.093 + arm)


def faucet_ride():
    B = Body()
    R = B.R
    c = Clip("faucet_ride", FR_N, loop=False)
    setup(c)
    lever = Curve([(0, 0.0), (FR_CATCH, 0.0), (FR_CATCH + 3, 0.13, FAST), (FR_CATCH + 7, 0.07, EASE), (FR_CATCH + 10, 0.09), (40, 0.12, EASE), (50, 0.38), (FR_DOWN, 0.6, EASE), (FR_N, 0.6)], None)
    tip = lambda fr: Vector(LEVER_TIP) + Vector((0, 0.010, -0.075)) * (lever(fr) / 0.6)
    pre = Curve([(0, (0.0, -0.046, 0.004)), (7, (0.0, -0.046, 0.004), EASE), (12, (0.0, -0.014, 0.080), EASE), (17, (-0.004, 0.000, 0.062), EASE), (20, (-0.022, -0.050, 0.130), FAST), (FR_CATCH, (-0.030, -0.056, 0.146))], None)
    post = Curve([(FR_LET, (0.0, 0.0, 0.0)), (FR_LET + 4, (0.0, -0.034, 0.018), FAST), (FR_LET + 14, (0.0, -0.022, 0.006), EASE), (FR_N - 8, (0.0, -0.010, 0.004), EASE), (FR_N, (0.0, 0.0, 0.0), EASE)], None)

    def paw(sg):
        def f(fr):
            if fr < FR_CATCH:
                return Vector(pre(fr)) + Vector((sg * (0.008 if fr < 17 else 0.010), 0, 0))
            if fr <= FR_LET:
                return tip(fr) + Vector((sg * 0.007, 0.003, 0.003))   # paws wrapped over the bar
            # let go: fling the paws open up and out, then home
            p0 = tip(FR_LET) + Vector((sg * 0.006, 0.002, 0))
            u = min(1.0, (fr - FR_LET) / 4.0)
            open_ = Vector((sg * 0.018 * (1 - abs(1 - 2 * min(1.0, (fr - FR_LET) / 14.0))), 0, 0))
            rest = Vector(REST_PAWS[0 if sg < 0 else 1])
            k = min(1.0, (fr - FR_LET) / (FR_N - 8 - FR_LET))
            k = k * k * (3 - 2 * k)
            return p0.lerp(rest, k) + Vector(post(fr)) * (1 - k * 0.5) + open_
        return f
    hand_targets(c, R, paw(-1), paw(1))
    c.poses([(0, {"hand.R": (-40, 0, 70), "hand.L": (-40, 0, -70), "elbow.R": (-0.6, 0.6, -0.6), "elbow.L": (0.6, 0.6, -0.6), "curl.L": (30, 35, 40, 45), "curl.R": (30, 35, 40, 45)}),
             (16, {"hand.R": (-20, 0, 70), "hand.L": (-20, 0, -70), "curl.L": (40, 45, 50, 55), "curl.R": (40, 45, 50, 55)}, EASE),
             (19, {"hand.R": (-100, 0, 50), "hand.L": (-100, 0, -50), "curl.L": (0, 0, 5, 5), "curl.R": (0, 0, 5, 5), "spread.L": 14, "spread.R": 14}, FAST),
             (FR_CATCH + 1, {"curl.L": (80, 84, 88, 90), "curl.R": (80, 84, 88, 90), "spread.L": 0, "spread.R": 0}, FAST),
             (FR_LET, {"curl.L": (80, 84, 88, 90), "curl.R": (80, 84, 88, 90), "hand.R": (-60, 0, 50), "hand.L": (-60, 0, -50)}),
             (FR_LET + 3, {"curl.L": (0, 0, 0, 5), "curl.R": (0, 0, 0, 5), "spread.L": 18, "spread.R": 18}, FAST),
             (FR_LET + 16, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35), "spread.L": 4, "spread.R": 4, "hand.R": (-40, 0, 70), "hand.L": (-40, 0, -70)}, EASE),
             (FR_N, {"curl.L": (30, 35, 40, 45), "curl.R": (30, 35, 40, 45), "spread.L": 0, "spread.R": 0}, EASE)])
    body_keys(c, B, [
        (0, dict(lean=64, curl=8, pelvis=46, head=30, neck=24, dz=-0.006, tail=dict(lift=0.2)), EASE),      # on all fours, looking up at the lever
        (7, dict(lean=62, curl=8, pelvis=46, head=38, neck=18, head_roll=10, dz=-0.006, tail=dict(lift=0.3, sway=0.2)), EASE),   # sizing it up
        (12, dict(lean=6, head=30, dz=0.003, tail=dict(lift=0.1)), EASE),                    # rears up under it
        (17, dict(dx=-0.014, yaw=-8, lean=28, curl=6, head=16, dz=-0.016, tail=dict(lift=0.35, sway=0.1), feet={"L": (0, -8), "R": (0, -8)}), EASE),   # crouch: wind-up
        (20, dict(dx=-0.026, yaw=-14, dy=-0.012, lean=-4, curl=-3, head=14, head_roll=8, dz=0.004, tail=dict(lift=-0.4)), FAST),         # spring (the hang lifts it the rest)
        (FR_CATCH, dict(dx=-0.026, yaw=-14, dy=-0.022, lean=-4, curl=-3, head=8, head_roll=8, tail=dict(lift=-0.6, sway=0.3)), FAST),
        (29, dict(dx=-0.028, yaw=-14, dy=-0.026, lean=-9, curl=-3, head=6, tail=dict(lift=-0.8, sway=-0.5))),             # pendulum: swing back
        (36, dict(dx=-0.026, yaw=-12, dy=-0.024, lean=2, curl=-2, head=4, tail=dict(lift=-0.8, sway=0.5))),
        (43, dict(dx=-0.026, yaw=-14, dy=-0.026, lean=-6, curl=-3, head=6, tail=dict(lift=-0.7, sway=-0.3)), EASE),
        (49, dict(dx=-0.024, yaw=-12, dy=-0.022, lean=8, curl=5, head=16, dz=-0.008, tail=dict(lift=0.2, sway=0.4)), HIT),  # feet touch: squash
        (52, dict(dx=-0.022, yaw=-10, dy=-0.018, lean=8, curl=2, head=14, dz=-0.003, tail=dict(sway=-0.3)), EASE),          # recover
        (FR_DOWN, dict(dx=-0.022, yaw=-10, dy=-0.002, lean=16, curl=6, head=6, dz=-0.016, tail=dict(lift=0.35)), EASE),      # its whole weight on it: hips sink
        (FR_DOWN + 3, dict(dx=-0.022, yaw=-10, dy=0.0, lean=12, curl=4, head=10, dz=-0.010, tail=dict(lift=0.2)), "auto"), # CLUNK bounce
        (FR_LET, dict(dx=-0.022, yaw=-10, dy=0.0, lean=14, curl=5, head=6, dz=-0.013, tail=dict(lift=0.25)), EASE),
        (FR_LET + 5, dict(dx=-0.012, yaw=-4, dy=-0.004, lean=0, curl=-6, head=26, dz=0.005, tail=dict(lift=-0.2, sway=0.5)), FAST),     # let go: spring up, look at the water
        (FR_LET + 14, dict(lean=3, curl=-4, head=22, head_roll=14, dz=0.002, tail=dict(curl=0.6, sway=-0.4)), EASE),   # pleased
        (FR_LET + 22, dict(lean=6, head=14, head_roll=-6, tail=dict(curl=0.5, sway=0.3)), EASE),
        (FR_N, dict(), EASE),
    ])

    # the hang: from the catch until the feet find the counter, the hips are lifted just enough for the
    # stretched arms to reach the tip (solved per frame on the un-hung body)
    tbl = {}
    for fr in range(18, 58):
        p = L.solve_frame(c, R, fr)
        Dc, P = p.fk()
        want = (tip(fr) if fr >= FR_CATCH else Vector(pre(fr))).z + PAW_PROP
        tbl[fr] = max(0.0, want - (P["upper_arm.L"].z + 0.034))   # arms at full stretch: the head dangles below the bar
    for fr in range(18, FR_CATCH):
        u = (fr - 18) / (FR_CATCH - 18)
        tbl[fr] = max(tbl[fr], (u * u * (3 - 2 * u)) * (tbl[FR_CATCH] + 0.010))   # the leap overshoots into the catch
    hang = lambda fr: (lambda i, u: (1 - u) * tbl.get(i, 0.0) + u * tbl.get(i + 1, 0.0))(int(math.floor(fr)), fr - math.floor(fr))
    hl = c.ch["hips.loc"]
    c.fn("hips.loc", lambda fr: (lambda v: (v[0], v[1], v[2] + hang(fr)))(hl(fr)))
    # feet off: from the catch to the landing the legs tuck and dangle (the bar is low, so the hip lift
    # alone is only a few mm); they reach down for the counter just before the landing
    def tuck(fr):
        u = min(1.0, max(0.0, (fr - 20) / 4.0)) * min(1.0, max(0.0, (49 - fr) / 5.0))
        return u * u * (3 - 2 * u)
    for s in ("L", "R"):
        fb = c.ch[f"foot.{s}"]
        c.fn(f"foot.{s}", (lambda fb: lambda fr: (lambda v, h, t: (v[0], v[1] + 0.008 * t, v[2] + h + 0.014 * t, v[3], v[4] + 34.0 * t, v[5] - 12.0 * t))(L._vec(fb(fr), 6), hang(fr), tuck(fr)))(fb))
    c.lags.update({"aim.head": 1.2, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (6, (14, -4), (14, -4)), (17, (-18, 8), (-18, 8)), (FR_CATCH, (-26, 12), (-24, 12), FAST), (30, (8, -2), (6, -2)), (49, (22, -6), (20, -6), HIT), (54, (0, 0), (0, 0)),
             (FR_DOWN, (-12, 6), (-12, 6)), (FR_LET + 5, (22, -8), (22, -8), FAST), (FR_LET + 12, (8, 0), (8, 0)), (FR_N, (0, 0), (0, 0), EASE)])
    ear_flicks(c, [FR_LET + 14, FR_LET + 24])
    twitch(c, [8, 12, FR_LET + 8, FR_LET + 20, FR_N - 6])
    blinks(c, [(0, 0.0, 0.0), (17, 0.3, 0.0), (19, 0.0, 0.3, FAST), (FR_CATCH + 6, 0.0, 0.1), (49, 0.8, 0.2, FAST), (53, 0.0, 0.0), (FR_DOWN, 0.7, 0.2), (FR_LET, 0.6, 0.1), (FR_LET + 5, 0.0, 0.3, FAST),
               (FR_LET + 12, 0.9, 0.2), (FR_LET + 22, 0.9, 0.1), (FR_LET + 26, 0.0, 0.0)])
    c.events += [(FR_CATCH, "grab", {"what": "lever"}), (49, "contact", {}), (FR_DOWN, "pull", {"what": "lever"}), (FR_LET, "release", {})]
    c.extras["lever"] = [round(lever(f), 4) for f in range(FR_N + 1)]
    c.extras["leverTip"] = LEVER_TIP
    c.extras["leverPivot"] = tuple(FAUCET_PIVOT)
    c.extras["noBlink"] = [[(FR_LET + 10) / L.FPS, (FR_LET + 26) / L.FPS]]
    return c


# =================================================================================
# rinse_lead / rinse_partner (loop 96): the bunch held by its root (whites) at the lead's chest,
# greens out ahead into the tap stream (RINSE_STREAM: 22.5 cm ahead, 4.4 cm right). The partner,
# right-front, steadies it further along. A lift (anticipation), a dunk of the greens down into the
# stream, four swishes (the body counter-swings), lift out, a beat ("wet"), then a wet-dog shake
# that runs hips -> chest -> neck -> head -> ears -> tail (period 6.4 f, decaying) while the bunch
# shivers, a satisfied squint and a nose twitch.
# =================================================================================
RN_N = 96
SH0, SH1, SHP = 56, 90, 6.4
RINSE_YAW = -math.degrees(math.atan2(-RINSE_STREAM[0], RINSE_STREAM[1] - 0.030))   # toward the stream (right); checked on the sheet


def _rinse_tool_keys():
    H = CHEST + Vector((0.0, 0.0, 0.002))
    y0 = RINSE_YAW
    k = [(0, tuple(H) + (y0, 4, 0), EASE),
         (8, tuple(H + Vector((0, 0.004, 0.008))) + (y0, 12, 0), EASE),                 # lift: anticipation
         (14, tuple(H + Vector((0, -0.010, -0.006))) + (y0, -16, 0), FAST),             # dunk
         (18, tuple(H + Vector((0, -0.010, -0.008))) + (y0, -20, 0), EASE)]
    for i, f in enumerate((24, 30, 36, 42)):
        sg = 1 if i % 2 == 0 else -1
        k.append((f, tuple(H + Vector((0.005 * sg, -0.010, -0.008))) + (y0 + 9 * sg, -19, 12 * sg), "auto"))
    k += [(48, tuple(H + Vector((0, 0.002, 0.004))) + (y0, 8, 0), EASE),
          (52, tuple(H + Vector((0, 0.003, 0.006))) + (y0, 12, 0), EASE),
          (SH0, tuple(H + Vector((0, 0.002, 0.002))) + (y0, 8, 0), EASE),
          (SH1, tuple(H + Vector((0, 0.0, 0.002))) + (y0, 6, 0), EASE)]
    return k


def _shake(f, amp=1.0, lag=0.0):
    f -= lag
    if not (SH0 <= f <= SH1):
        return 0.0
    u = (f - SH0) / (SH1 - SH0)
    return amp * math.sin(2 * math.pi * (f - SH0) / SHP) * (1 - u * u) * min(1.0, (f - SH0) / 2.0)


RINSE_BODY = [
    (0, dict(lean=16, head=-12), EASE),
    (8, dict(lean=9, curl=-2, head=-4, dz=0.003, tail=dict(lift=0.1)), EASE),
    (14, dict(lean=19, curl=4, head=-14, dz=-0.007, tail=dict(lift=0.35)), FAST),
    (18, dict(lean=18, curl=3, head=-12, dz=-0.006, tail=dict(lift=0.3)), EASE),
    (24, dict(lean=24, curl=3, head=-14, yaw=-8, side=-3, dz=-0.006, tail=dict(lift=0.3, sway=-0.35))),
    (30, dict(lean=24, curl=3, head=-16, yaw=8, side=3, dz=-0.006, tail=dict(lift=0.3, sway=0.35))),
    (36, dict(lean=24, curl=3, head=-14, yaw=-8, side=-3, dz=-0.006, tail=dict(lift=0.3, sway=-0.35))),
    (42, dict(lean=24, curl=3, head=-16, yaw=8, side=3, dz=-0.006, tail=dict(lift=0.3, sway=0.35))),
    (48, dict(lean=14, curl=0, head=-8, dz=0.002, tail=dict(lift=0.1)), EASE),
    (52, dict(lean=8, curl=-3, head=2, head_roll=8, dz=0.004, tail=dict(lift=-0.1)), EASE),     # a beat: "...wet"
    (SH0, dict(lean=12, curl=2, head=-4, dz=-0.004, tail=dict(lift=0.2)), FAST),                 # brace
    (SH1, dict(lean=12, head=-4, dz=-0.002), EASE),
    (RN_N - 2, dict(lean=15, head=-10, head_roll=8), EASE),
]


def _rinse_shake_layer(c, mirror=1.0, lag0=0.0):
    order = {"hips": 0, "aim.spine_01": 0.6, "aim.spine_02": 1.2, "aim.chest": 1.8, "aim.neck": 2.6, "aim.head": 3.2}
    for k in list(c.ch):
        if k in order or k.startswith("aim.tail"):
            o = order.get(k, 3.0 + int(k[-2:]) * 0.35 if k.startswith("aim.tail") else 0.0)
            amp = 16 + 6 * min(o, 5)
            fn = c.ch[k]

            def f(fr, fn=fn, o=o, amp=amp, k=k):
                v = fn(fr)
                a = _shake(fr, amp, lag0 + o) * mirror
                if a == 0.0:
                    return v
                if k == "hips":
                    return (v[0], v[1] + a * 0.4, v[2] + a * 0.3)
                if k in ("aim.spine_01", "aim.spine_02", "aim.chest", "aim.neck"):
                    return tuple(L.E(0, a * 1.05, 0) @ Vector(v))      # the up-aims shimmy side to side
                return tuple(L.E(0, a * 0.3, a) @ Vector(v))
            c.fn(k, f)
    for s, sg in (("L", 1), ("R", -1)):
        base = c.ch.get(f"ear_01.{s}")
        c.fn(f"ear_01.{s}", (lambda base, sg: lambda fr: (lambda v, a: (v[0] - 10 * abs(a) + 6 * a * sg, v[1], v[2] + sg * 30 * a))(base(fr) if base else (0, 0, 0), _shake(fr, 1.0, lag0 + 4.0)))(base, sg))


def _shake_hips(c, mirror=1.0, lag0=0.0):
    hl = c.ch["hips.loc"]
    c.fn("hips.loc", lambda fr: (lambda v, a: (v[0] + 0.005 * a * mirror, v[1], v[2] - 0.0015 * abs(a)))(hl(fr), _shake(fr, 1.0, lag0)))


def rinse_lead():
    B = Body()
    R = B.R
    c = Clip("rinse_lead", RN_N)
    setup(c)
    c.tool_side, c.tool_name = "R", "scallion"
    TK = Curve(_rinse_tool_keys(), RN_N)

    def pose(fr):
        v = TK(fr)
        a, b = _shake(fr, 14, 2.4), _shake(fr, 10, 3.4)
        return Vector(v[:3]), L.E(0, 0, a) @ toolq(*v[3:6]) @ L.E(0, b, 0)

    tp = FnTool(c, pose)
    paws_on(c, R, tp, dyn_pt((-0.008, 0.0, -0.009)), dyn_pt((0.008, 0.0, -0.009)))   # at the root end
    body_keys(c, B, RINSE_BODY)
    ears(c, [(0, (4, 0), (4, 0)), (8, (12, -2), (12, -2)), (14, (-8, 4), (-8, 4), FAST), (30, (-4, 2), (-4, 2)), (48, (8, 0), (8, 0)), (52, (16, -4), (14, -4)), (SH0, (-6, 2), (-6, 2)), (SH1, (2, 0), (2, 0)), (RN_N - 2, (6, -2), (6, -2))])
    _rinse_shake_layer(c)
    _shake_hips(c)
    ear_flicks(c, [SH1 + 1])
    c.lags.update({"aim.head": 1.2})
    twitch(c, [4, 26, 52, 92])
    blinks(c, [(0, 0.0, 0.0), (14, 0.5, 0.0, FAST), (18, 0.2, 0.0), (48, 0.0, 0.0), (52, 0.0, 0.2), (SH0, 0.0, 0.0), (SH0 + 2, 0.95, 0.25, FAST), (SH1 - 2, 0.9, 0.1), (SH1 + 1, 0.6, 0.0), (RN_N - 1, 0.0, 0.0)])
    c.events += [(14, "contact", {"what": "stream"}), (18, "splash", {}), (48, "lift", {}), (SH0, "shake", {})]
    c.extras["crew"] = dict(partnerAt=RINSE_PARTNER, grips=[2])
    c.extras["noBlink"] = [[SH0 / L.FPS, (SH1 + 4) / L.FPS]]
    c.extras["sink"] = dict(lip=RINSE_LIP, stream=RINSE_STREAM[1], streamX=RINSE_STREAM[0])
    return c


def rinse_partner():
    B = Body()
    c = Clip("rinse_partner", RN_N)
    setup(c)
    partner_from(c, B, RINSE_BODY, lag=1.5)
    _rinse_shake_layer(c, mirror=-1.0, lag0=1.5)
    _shake_hips(c, mirror=-1.0, lag0=1.5)
    twitch(c, [10, 30, 70])
    blinks(c, [(0, 0.0), (15, 0.5, 0.0, FAST), (20, 0.0, 0.0), (SH0 + 2, 0.0), (SH0 + 4, 0.95, 0.25, FAST), (SH1, 0.6, 0.0), (RN_N - 1, 0.0, 0.0)])
    return c


# =================================================================================
# slice_lead / slice_rock (loop 48): a chef's knife too big for a rat, rocked with the whole body.
# The tip stays pinned on the board (SL_PIVOT); the lead rises tall with the handle at its chest,
# then throws its weight forward and down over the handle (hips lift, ears and head follow a frame
# late) -- the heel comes down through the bunch -- a hit-hold, and a slower rise. 4 chops, the
# pivot marching 4 mm. The partner leans on the spine (brace) with each down-stroke.
# =================================================================================
SL_N = 48
SL_CH = [8, 32]                    # heel down (cut) frames: a big chop and a smaller follow-up
SL_UPS = [24.0, 11.0]              # knife pitch (deg, heel up) before each chop
SL_UP, SL_DOWN = 24.0, 6.0         # top / the cut
SL_PIVOT = (0.0, -0.152, 0.0)      # the tip-edge contact on the board (root space)
SL_YAW = 8.0
KNIFE_TIP = (0.0, -0.010, 0.082)   # dyn: the edge near the tip (the pivot)


def _slice_angle():
    k = []
    for f, up in zip(SL_CH, SL_UPS):
        k += [((f - 7) % SL_N, up, EASE), ((f - 4) % SL_N, up + 1.0, EASE), (f, SL_DOWN, HIT), (f + 2, SL_DOWN + 0.6, EASE), (f + 9, up * 0.5, "auto")]
    return Curve(sorted(k, key=lambda x: x[0]), SL_N)


def _slice_tool(fr):
    q = toolq(SL_YAW, -_SL_A(fr), 0)
    return Vector(SL_PIVOT) - q @ dyn_pt(KNIFE_TIP), q


_SL_A = None


def slice_lead():
    global _SL_A
    _SL_A = _slice_angle()
    B = Body()
    R = B.R
    c = Clip("slice_lead", SL_N)
    setup(c)
    c.tool_side, c.tool_name = "R", "knife"
    tp = FnTool(c, _slice_tool)
    paws_on(c, R, tp, dyn_pt((-0.006, 0.0, KNIFE_GRIPS[0])), dyn_pt((0.006, 0.0, KNIFE_GRIPS[0])))   # the handle end: no butt behind the paws
    keys = []
    for f, up in zip(SL_CH, SL_UPS):
        k = (up - SL_DOWN) / (SL_UPS[0] - SL_DOWN)        # 1 = the big chop
        keys += [((f - 7) % SL_N, dict(lean=12, curl=-3, head=-10, dz=0.003, yaw=-4, tail=dict(lift=0.0, sway=0.2)), EASE),     # rise, a hang at the top
                 ((f - 4) % SL_N, dict(lean=10 - 2 * k, curl=-4, head=-8, dz=0.004 * k, yaw=-4, tail=dict(lift=-0.1, sway=0.25)), EASE),
                 (f, dict(lean=20 + 20 * k, curl=3 + 3 * k, head=-16, head_yaw=10, dz=-0.004 * k, dy=-0.004, yaw=-6, tail=dict(lift=0.45 * k + 0.1, sway=-0.2)), HIT),   # drop onto the handle
                 (f + 2, dict(lean=18 + 19 * k, curl=3 + 3 * k, head=-18, head_yaw=10, dz=-0.006 * k, dy=-0.004, yaw=-6, tail=dict(lift=0.35 * k)), EASE),           # squash
                 (f + 9, dict(lean=18, curl=1, head=-12, head_yaw=4, dz=-0.002, yaw=-5, tail=dict(lift=0.1, sway=0.1)), EASE)]
    keys.sort(key=lambda x: x[0])
    body_keys(c, B, keys)
    c.lags.update({"aim.head": 1.2, "aim.neck": 0.6})
    ears(c, sorted([k for f in SL_CH for k in ((f - 6, (6, 0), (6, 0)), (f, (-4, 2), (-4, 2), HIT), (f + 3, (20, -4), (16, -4)), (f + 9, (4, 0), (4, 0), EASE))], key=lambda x: x[0]), lag=(1.0, 1.6))
    twitch(c, [10, 34])
    blinks(c, [(0, 0.0, 0.0)] + [k for f in SL_CH for k in ((f - 1, 0.0, 0.1), (f + 1, 0.7, 0.2, FAST), (f + 5, 0.1, 0.0))])
    c.events += [(f, "chop", {}) for f in SL_CH] + [(SL_CH[0], "contact", {})]
    c.extras["crew"] = dict(partnerAt=SLICE_PARTNER, grips=["brace_spine"])
    c.extras["board"] = dict(bunch=SLICE_BUNCH)
    return c


def slice_rock():
    B = Body()
    c = Clip("slice_rock", SL_N)
    setup(c)
    keys = [(0, dict(lean=22, curl=2, head=-18, dz=-0.004, yaw=14, tail=dict(lift=0.4)), EASE)]
    for f in SL_CH:
        keys += [((f - 3) % SL_N, dict(lean=18, curl=1, head=-14, dz=-0.001, yaw=14, tail=dict(lift=0.4)), EASE), (f + 1, dict(lean=34, curl=5, head=-22, dz=-0.010, yaw=14, tail=dict(lift=0.6)), HIT), (f + 4, dict(lean=30, curl=4, head=-22, dz=-0.007, yaw=14, tail=dict(lift=0.45)), EASE)]
    body_keys(c, B, keys)
    c.poses([(0, paws(B.R, (-0.007, -0.034, 0.060), (0.007, -0.034, 0.060)))])
    ears(c, [(0, (6, 0), (6, 0))] + [(f + 3, (14, -2), (10, 2)) for f in SL_CH], lag=(1.5, 2.5))
    twitch(c, [20, 44])
    return c


# =================================================================================
# slice_scrape (one-shot 90): no knife. Down onto its forepaws behind the pile, butt up, head UP
# watching the slices; cupped paws herd the whites right toward the whites dish in two shoves
# (hips shift right with them), back to centre, the greens left in two shoves (hips left); up onto
# the haunches, a dust-off of the paws, an ear flick.
# =================================================================================
def slice_scrape():
    B = Body()
    R = B.R
    N = 90
    c = Clip("slice_scrape", N, loop=False)
    setup(c)
    Y, Z = -0.050, 0.008
    pp = lambda x, y=Y, z=Z, gap=0.008: paws(R, (x - gap, y, z), (x + gap, y, z), hand_R=(-70, 0, 20), hand_L=(-70, 0, -20))
    c.poses([(0, paws(R, *REST_PAWS), EASE), (8, pp(0.0, Y + 0.008, Z + 0.016)), (12, pp(0.004), EASE),
             (20, pp(-0.022, Y - 0.002), FAST), (24, pp(-0.026, Y - 0.002, Z + 0.006)), (28, pp(-0.012, Y + 0.002, Z + 0.004), EASE), (34, pp(-0.044, Y - 0.004), FAST), (38, pp(-0.050, Y - 0.006, Z + 0.010), EASE),
             (44, pp(0.004, Y + 0.004, Z + 0.010), EASE), (50, pp(0.006), EASE),
             (56, pp(0.026, Y - 0.002), FAST), (60, pp(0.030, Y - 0.002, Z + 0.006)), (64, pp(0.014, Y + 0.002, Z + 0.004), EASE), (68, pp(0.044, Y - 0.004), FAST), (71, pp(0.050, Y - 0.006, Z + 0.010), EASE),
             (78, paws(R, (-0.010, -0.032, 0.078), (0.010, -0.032, 0.078))), (80, paws(R, (-0.003, -0.032, 0.080), (0.003, -0.032, 0.080)), FAST), (82, paws(R, (-0.010, -0.032, 0.078), (0.010, -0.032, 0.078)), FAST),
             (84, paws(R, (-0.003, -0.032, 0.080), (0.003, -0.032, 0.080)), FAST), (N, paws(R, *REST_PAWS), EASE)])
    down = dict(lean=64, curl=8, pelvis=46, head=2, neck=30, dz=-0.006, tail=dict(lift=0.4))

    def d(**kw):
        x = dict(down)
        x.update(kw)
        return x
    body_keys(c, B, [
        (0, dict(), EASE), (8, dict(lean=40, curl=4, head=-10, dz=0.0, tail=dict(lift=0.2)), EASE), (12, d(), EASE),
        (20, d(yaw=-10, side=-6, dx=-0.004, tail=dict(lift=0.4, sway=0.4)), FAST), (28, d(yaw=-4, side=-2), EASE), (34, d(yaw=-16, side=-8, dx=-0.007, head_yaw=-8, tail=dict(lift=0.45, sway=0.5)), FAST), (38, d(yaw=-16, side=-8, dx=-0.007, head_yaw=-8), EASE),
        (44, d(lean=56, head=-8, tail=dict(lift=0.3)), EASE), (50, d(), EASE),
        (56, d(yaw=10, side=6, dx=0.004, tail=dict(lift=0.4, sway=-0.4)), FAST), (64, d(yaw=4, side=2), EASE), (68, d(yaw=16, side=8, dx=0.007, head_yaw=8, tail=dict(lift=0.45, sway=-0.5)), FAST), (71, d(yaw=16, side=8, dx=0.007, head_yaw=8), EASE),
        (78, dict(lean=4, curl=-4, head=8, dz=0.004, tail=dict(lift=-0.1, curl=0.3)), EASE), (82, dict(lean=8, head=2, head_roll=8, dz=0.001, tail=dict(curl=0.4)), EASE), (N, dict(), EASE)])
    c.lags.update({"aim.head": 1.4, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (12, (10, -2), (10, -2)), (24, (16, -4), (6, 2), FAST), (38, (16, -4), (6, 2)), (50, (8, 0), (8, 0)), (60, (6, 2), (16, -4), FAST), (71, (6, 2), (16, -4)), (80, (4, 0), (4, 0)), (N, (0, 0), (0, 0), EASE)])
    ear_flicks(c, [84])
    twitch(c, [14, 46, 86])
    blinks(c, [(0, 0.0, 0.0), (20, 0.5, 0.0, FAST), (24, 0.0, 0.0), (34, 0.6, 0.1, FAST), (38, 0.0, 0.0), (56, 0.5, 0.0, FAST), (60, 0.0, 0.0), (68, 0.6, 0.1, FAST), (72, 0.0, 0.0), (80, 0.9, 0.0, FAST), (84, 0.0, 0.0)])
    c.events += [(34, "pour", {"what": "whites"}), (20, "contact", {}), (68, "pour2", {"what": "greens"})]
    return c


# =================================================================================
# drop_in (one-shot 100, noodle_cook on its tin-can stand): the 26 cm bundle hugged crosswise at the
# chest (paws 2 cm either side of its middle, elbows out). A dip (anticipation), heave up and out
# over the near rim, a settle and aim, the TOSS (paws flick up and open; 'release'), the bundle falls
# in (2 f) and the body lurches after it; the steam: a 3 f snap back (head back, ears pinned, eyes
# squeezed, paws to the face, tail stiff), a 6 f hold, ease out, a fan of the paws; a cautious peek
# over the rim with the ears half back, two sniffs, a satisfied nod.
# =================================================================================
DI_N, DI_REL = 100, 40


def drop_in():
    B = Body()
    R = B.R
    c = Clip("drop_in", DI_N, loop=False)
    setup(c)
    c.tool_side, c.tool_name = "R", "noodles"
    rim_y, rim_z = -(STAND_POT[0] - POT_R), STAND_POT[1]
    hold = Vector((0.0, -0.056, 0.068))
    over = Vector((0.0, rim_y - 0.018, rim_z + 0.012))
    tk = [(0, tuple(hold) + (0, 0, 0), EASE), (8, tuple(hold + Vector((0, 0.004, -0.008))) + (0, 0, 0), EASE), (16, tuple(hold + Vector((0, -0.010, 0.012))) + (0, 0, 0)),
          (24, tuple(over + Vector((0, 0.002, 0.006))) + (0, 0, 0), EASE), (32, tuple(over) + (0, 0, 0), EASE), (36, tuple(over + Vector((0, 0.003, -0.002))) + (0, 0, 0), EASE),
          (DI_REL, tuple(over + Vector((0, -0.006, 0.008))) + (0, 0, 0), FAST), (DI_REL + 2, tuple(over + Vector((0, -0.018, -0.006))) + (0, -6, 0)),
          (DI_REL + 5, (0.0, -0.120, WATER + 0.030, 0, -18, 3)), (DI_REL + 7, (0.0, -STAND_POT[0], WATER + 0.004, 0, -30, 6), EASE), (DI_N, (0.0, -STAND_POT[0], WATER - 0.004, 0, -40, 8), EASE)]
    tp = ToolPath(c, tk)
    rel = DI_REL
    for s, sg in (("R", -1), ("L", 1)):
        def f(fr, s=s, sg=sg):
            g = tp.point(min(fr, rel), dyn_pt((sg * 0.022, -0.002, -0.011))) + Vector((0, 0.002, PAW_PROP))
            if fr <= rel:
                return tuple(g - R.head(f"hand.{s}"))
            k = Curve([(rel, tuple(g)), (rel + 3, (sg * 0.020, rim_y - 0.002, rim_z + 0.042), FAST), (rel + 7, (sg * 0.014, rim_y + 0.004, rim_z + 0.030), EASE),
                       (rel + 10, (sg * 0.012, -0.024, 0.102), FAST), (rel + 16, (sg * 0.012, -0.022, 0.100)), (rel + 22, (sg * 0.014, -0.026, 0.092), EASE),
                       (rel + 26, (sg * 0.020, -0.030, 0.094), FAST), (rel + 29, (sg * 0.014, -0.030, 0.090), FAST), (rel + 32, (sg * 0.020, -0.030, 0.094), FAST),
                       (rel + 40, (sg * 0.010, rim_y + 0.002, rim_z + 0.010), EASE), (DI_N - 10, (sg * 0.010, rim_y + 0.002, rim_z + 0.010)), (DI_N, REST_PAWS[0 if sg < 0 else 1], EASE)], None)
            return tuple(Vector(k(fr)) - R.head(f"hand.{s}"))
        c.fn(f"arm.{s}", f)
    c.poses([(0, {"hand.R": (-60, 0, 40), "hand.L": (-60, 0, -40), "elbow.R": (-1.0, 0.2, -0.6), "elbow.L": (1.0, 0.2, -0.6), "curl.L": GRIP_CURL, "curl.R": GRIP_CURL}), (rel, {"curl.L": GRIP_CURL, "curl.R": GRIP_CURL}),
             (rel + 2, {"curl.L": (0, 0, 0, 5), "curl.R": (0, 0, 0, 5), "spread.L": 18, "spread.R": 18, "hand.R": (-100, 0, 40), "hand.L": (-100, 0, -40)}, FAST),
             (rel + 10, {"hand.R": (-110, 0, 30), "hand.L": (-110, 0, -30), "elbow.R": (-0.8, 0.4, -0.6), "elbow.L": (0.8, 0.4, -0.6)}, FAST),
             (rel + 40, {"curl.L": (40, 45, 50, 55), "curl.R": (40, 45, 50, 55), "spread.L": 0, "spread.R": 0, "hand.R": (-40, 0, 70), "hand.L": (-40, 0, -70)}, EASE)])
    body_keys(c, B, [
        (0, dict(lean=14, head=-12), EASE), (8, dict(lean=26, curl=4, head=-14, dz=-0.010, tail=dict(lift=0.3)), EASE),                 # dip: anticipation
        (16, dict(lean=6, curl=-4, head=2, dz=0.006, tail=dict(lift=-0.1), feet={"L": (14, -6), "R": (14, -6)}), FAST),                    # heave
        (24, dict(lean=24, curl=2, head=-14, dz=0.002, dy=-0.004, tail=dict(lift=0.1), feet={"L": (10, -4), "R": (10, -4)}), EASE),        # out over the rim
        (32, dict(lean=26, head=-18, dz=0.002, dy=-0.004, tail=dict(lift=0.15), feet={"L": (12, -4), "R": (12, -4)}), EASE),
        (36, dict(lean=20, head=-14, dz=0.004, dy=-0.002, tail=dict(lift=0.1)), EASE),                                                   # aim: a tiny wind-up
        (DI_REL + 2, dict(lean=34, curl=4, head=-24, dz=0.004, dy=-0.006, tail=dict(lift=0.3)), FAST),                                   # toss + lurch
        (DI_REL + 5, dict(lean=36, curl=5, head=-26, dz=0.002, dy=-0.006, tail=dict(lift=0.35)), EASE),
        (DI_REL + 8, dict(lean=34, curl=4, head=-26, dz=0.002, dy=-0.005, tail=dict(lift=0.3)), "auto"),
        (DI_REL + 11, dict(lean=-12, curl=-8, head=26, head_yaw=18, dy=0.010, dz=0.003, tail=dict(lift=0.7, sway=0.0)), FAST),             # steam: SNAP back
        (DI_REL + 17, dict(lean=-10, curl=-7, head=24, head_yaw=20, dy=0.010, dz=0.002, tail=dict(lift=0.65)), "auto"),                   # hold
        (DI_REL + 30, dict(lean=4, curl=-3, head=4, head_yaw=10, dy=0.006, tail=dict(lift=0.1, sway=-0.3)), EASE),                         # ease out, fanning
        (DI_REL + 38, dict(lean=12, head=-2, dy=0.002, tail=dict(sway=0.2)), EASE),
        (DI_REL + 46, dict(lean=26, curl=2, head=-16, dy=-0.004, dz=0.004, tail=dict(lift=0.1)), EASE),                                   # cautious peek
        (DI_N - 10, dict(lean=28, curl=2, head=-18, dy=-0.004, dz=0.004, head_roll=6), EASE), (DI_N - 4, dict(lean=18, head=-6), EASE), (DI_N, dict(), EASE)])
    c.lags.update({"aim.head": 1.0, "aim.neck": 0.6})
    ears(c, [(0, (0, 0), (0, 0)), (8, (-8, 4), (-8, 4)), (16, (12, -2), (12, -2)), (DI_REL, (14, -4), (14, -4)), (DI_REL + 3, (20, -6), (20, -6), FAST), (DI_REL + 10, (0, 0), (0, 0)),
             (DI_REL + 12, (-40, 16), (-38, 16), FAST), (DI_REL + 18, (-38, 16), (-36, 16)), (DI_REL + 32, (-14, 8), (-14, 8), EASE), (DI_REL + 46, (-10, 6), (-10, 6)), (DI_N - 8, (8, -2), (10, -2), EASE), (DI_N, (0, 0), (0, 0), EASE)])
    twitch(c, [DI_REL + 48, DI_REL + 52, DI_N - 6])
    blinks(c, [(0, 0.0, 0.0), (16, 0.0, 0.2), (24, 0.0, 0.0), (DI_REL + 2, 0.3, 0.2, FAST), (DI_REL + 10, 0.0, 0.0), (DI_REL + 12, 1.0, 0.3, FAST), (DI_REL + 18, 1.0, 0.25), (DI_REL + 30, 0.5, 0.05), (DI_REL + 36, 0.0, 0.0),
               (DI_REL + 44, 0.3, 0.0), (DI_N - 6, 0.7, 0.0), (DI_N, 0.0, 0.0)])
    c.events += [(DI_REL, "release", {"hands": "LR"}), (DI_REL + 7, "splash", {}), (DI_REL + 10, "steam", {})]
    c.extras["noBlink"] = [[DI_REL / L.FPS, (DI_REL + 36) / L.FPS]]
    c.extras["potStation"] = dict(fwd=STAND_POT[0], rim=STAND_POT[1], radius=POT_R, water=WATER)
    return c


# =================================================================================
# noodle_stir_lead / _partner (loop 72): the spider from the stand, held by the end of its handle with the
# paws out over the near rim; the basket circles through the water (a figure-8 in the shoulders, hips
# counter, tail opposite); a dig (3 f dip); a slow heavy scoop of noodles up to the surface to check
# them (hips back, strain), a peek, the drop with a recoil.
# =================================================================================
ST_N = 72
ST_FR = [0, 6, 12, 18, 24, 30]


def _stir_tool():
    H0 = Vector((0.0, -0.046, 0.071))
    ang = [0, 60, 120, 180, 240, 300]
    hk = [(f, tuple(H0 + Vector((0.004 * math.cos(math.radians(a)), 0.003 * math.sin(math.radians(a)), 0.002 * math.sin(math.radians(2 * a))))), "auto") for f, a in zip(ST_FR, ang)]
    ak = [(f, (11 * math.cos(math.radians(a)), -36 + 4 * math.sin(math.radians(a)), 8 * math.sin(math.radians(a))), "auto") for f, a in zip(ST_FR, ang)]
    hk += [(36, hk[0][1], "auto"), (39, tuple(H0 + Vector((0, 0.002, 0.004))), EASE), (43, tuple(H0 + Vector((0, -0.004, -0.002))), FAST), (56, tuple(H0 + Vector((0, 0.010, -0.008)))),
           (61, tuple(H0 + Vector((0, 0.011, -0.009))), EASE), (64, tuple(H0 + Vector((0, 0.0, 0.002))), HIT), (67, tuple(H0 + Vector((0, 0.002, 0.004)))), (70, hk[0][1], EASE)]
    ak += [(36, ak[0][1], "auto"), (39, (8, -32, 0), EASE), (43, (6, -42, 0), FAST), (56, (2, -14, 0)), (61, (2, -12, 4), EASE), (64, (4, -40, 0), HIT), (67, (6, -34, 0)), (70, ak[0][1], EASE)]
    P, A = Curve(hk, ST_N), Curve(ak, ST_N)
    z, y = SPIDER_HOLD

    def f(fr):
        q = toolq(*A(fr))
        return Vector(P(fr)) - q @ dyn_pt((0, y, z)), q
    return f


def _fig8(a):
    return math.sin(math.radians(a + 20)), math.sin(math.radians(2 * (a + 20)))


STIR_BODY = [(f, dict(lean=20 + 4 * _fig8(a)[0], curl=3, head=-12, yaw=8 * math.cos(math.radians(a + 20)), side=4 * _fig8(a)[1], pelvis=30 - 4 * _fig8(a)[0],
                      dz=-0.003 - 0.003 * max(0, _fig8(a)[0]), tail=dict(sway=-0.4 * math.cos(math.radians(a + 20)), lift=0.2)), "auto")
             for f, a in zip(ST_FR, [0, 60, 120, 180, 240, 300])]
STIR_BODY += [(36, STIR_BODY[0][1], "auto"), (39, dict(lean=16, curl=1, head=-8, dz=-0.001), EASE), (43, dict(lean=28, curl=5, head=-16, dz=-0.010, tail=dict(lift=0.35)), FAST),   # dip, dig
              (56, dict(lean=0, curl=-5, head=-10, dy=0.008, dz=-0.010, tail=dict(lift=-0.2, sway=0.2), feet={"L": (-10, 8), "R": (-10, 8)})),                          # heavy scoop: hips back
              (61, dict(lean=-2, curl=-6, head=-12, dy=0.009, dz=-0.010, head_roll=10, feet={"L": (-10, 8), "R": (-10, 8)}), EASE),                                     # peek at the noodles
              (64, dict(lean=14, curl=3, head=-6, head_yaw=14, dz=-0.006, tail=dict(lift=0.3)), HIT), (67, dict(lean=10, curl=1, head=-4, head_yaw=10, dz=-0.002, tail=dict(lift=0.15, sway=0.3))), (70, STIR_BODY[0][1], EASE)]


def noodle_stir_lead():
    B = Body()
    R = B.R
    c = Clip("noodle_stir_lead", ST_N)
    setup(c)
    c.tool_side, c.tool_name = "R", "spider"
    tp = FnTool(c, _stir_tool())
    z, y = SPIDER_HOLD
    paws_on(c, R, tp, dyn_pt((-0.007, y + 0.006, z + 0.004)), dyn_pt((0.007, y + 0.006, z + 0.004)))
    body_keys(c, B, STIR_BODY)
    strain(c, 50, 63, amp=2.5)
    c.lags.update({"aim.head": 2.0, "aim.neck": 1.2, "aim.chest": 0.8})
    ears(c, [(0, (4, 0), (4, 0)), (18, (8, -2), (2, 2)), (36, (4, 0), (4, 0)), (43, (-6, 2), (-6, 2), FAST), (56, (-16, 8), (-16, 8)), (61, (10, -2), (12, -2)), (64, (-20, 8), (-20, 8), FAST), (70, (4, 0), (4, 0))])
    twitch(c, [10, 30, 60, 62])
    blinks(c, [(0, 0.1, 0.0), (43, 0.4, 0.2, FAST), (56, 0.7, 0.3), (59, 0.1, 0.0), (64, 0.9, 0.2, FAST), (68, 0.1, 0.0)])
    c.events += [(43, "contact", {}), (56, "lift", {}), (64, "splash", {})]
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
# tip_pot_a / tip_pot_b (one-shot 150): porter_a and porter_b reared on their steps at the two
# handles, facing each other across the pot. The build: a regrip, a glance and a nod, a breath (belly
# in, out), toes dig, ears back, a squat. The HEAVE: hips first, the pot rocks onto its edge, a hitch
# at ~60 % (strain tremor), on to full tip; the steam (heads away, eyes squeezed, ears pinned), two
# shakes; a slow braced return, THUNK, a sag and an exhale, let go, a shake-out and a shared look.
# b runs 3 f late and regrips in a hurry before the heave.
# =================================================================================
TP_N = 150


def tip_theta():
    return Curve([(0, 0.0), (34, 0.0, EASE), (44, 5.0), (52, 13.0), (55, 14.5, EASE), (58, 15.0), (64, 21.0), (72, TIP_MAX, EASE), (80, TIP_MAX - 1), (83, TIP_MAX + 3, FAST), (87, TIP_MAX - 1), (91, TIP_MAX + 2, FAST),
                  (98, TIP_MAX, EASE), (116, 12.0), (122, 0.0, HIT), (125, 0.8), (128, 0.0, EASE)], None)


def pot_frame(th):
    Rq = L.E(0, th, 0)
    pivot = Vector((POT_R - TIP_XOFF, -TIP_DIST, -TIP_STEP))
    base = pivot + Rq @ Vector((-POT_R, 0, 0))
    return base, Rq


def handle_pt(th):
    base, Rq = pot_frame(th)
    return base + Rq @ Vector((0.0, HANDLE_R - 0.002, HANDLE_H))


TIP_BODY = [
    (0, dict(lean=24, head=-10, yaw=-14, dx=-0.010, dz=-0.004, tail=dict(sway=0.1)), EASE),
    (6, dict(lean=22, head=-6, yaw=-12, dx=-0.010, dz=-0.003), EASE),                                   # regrip
    (12, dict(lean=22, head=0, yaw=-10, head_yaw=30, dx=-0.010, dz=-0.003), EASE),                       # glance at the partner
    (16, dict(lean=26, head=-12, yaw=-12, head_yaw=24, dx=-0.010, dz=-0.004), FAST),                     # nod
    (20, dict(lean=22, head=-4, yaw=-12, head_yaw=6, dx=-0.010, dz=-0.003), EASE),
    (25, dict(lean=18, curl=-5, head=0, yaw=-12, dx=-0.010, dz=0.002, tail=dict(lift=-0.1)), EASE),      # breath in
    (34, dict(lean=34, curl=6, head=-14, yaw=-18, dx=-0.012, dz=-0.016, tail=dict(lift=0.35), feet={"L": (0, -12), "R": (0, -12)}), EASE),   # squat, toes dig
    (44, dict(lean=20, curl=-2, head=-4, yaw=-2, dx=-0.002, dz=-0.004, tail=dict(lift=-0.1, sway=-0.2), feet={"L": (0, -12), "R": (16, -8)}), FAST),   # HEAVE: hips first
    (52, dict(lean=16, curl=-3, head=-2, yaw=6, side=4, dx=0.006, dz=0.000, tail=dict(lift=-0.2, sway=-0.3), feet={"L": (0, -8), "R": (20, -8)})),
    (58, dict(lean=18, curl=-2, head=-4, yaw=6, side=5, dx=0.006, dz=-0.004, tail=dict(lift=-0.1, sway=-0.3), feet={"L": (0, -8), "R": (20, -8)}), EASE),     # hitch
    (64, dict(lean=6, curl=-6, head=8, yaw=12, side=8, head_yaw=-36, dx=0.012, dy=0.006, dz=0.002, tail=dict(lift=-0.3, sway=-0.45), feet={"L": (-6, 4), "R": (22, -8)}), FAST),   # steam
    (72, dict(lean=8, curl=-5, head=4, yaw=14, side=8, head_yaw=-32, dx=0.014, dy=0.006, dz=0.002, tail=dict(lift=-0.3, sway=-0.4), feet={"L": (-6, 4), "R": (22, -8)}), EASE),
    (83, dict(lean=12, curl=-3, head=0, yaw=16, side=8, head_yaw=-24, dx=0.015, dy=0.004, dz=-0.001), FAST),
    (87, dict(lean=8, curl=-5, head=4, yaw=14, side=8, head_yaw=-26, dx=0.014, dy=0.006, dz=0.002)),
    (91, dict(lean=12, curl=-3, head=0, yaw=16, side=8, head_yaw=-20, dx=0.015, dy=0.004, dz=-0.001), FAST),
    (98, dict(lean=12, curl=-2, head=-4, yaw=12, side=6, head_yaw=-8, dx=0.013, dy=0.002, dz=0.001), EASE),
    (116, dict(lean=4, curl=-4, head=-6, yaw=-6, dx=0.0, dy=0.008, dz=-0.008, tail=dict(lift=0.2), feet={"L": (-8, 6), "R": (-8, 6)})),
    (122, dict(lean=30, curl=4, head=-12, yaw=-14, dx=-0.010, dz=-0.014, tail=dict(lift=0.35, sway=0.2)), HIT),     # THUNK
    (127, dict(lean=36, curl=7, head=-20, yaw=-14, dx=-0.010, dz=-0.017, tail=dict(lift=-0.1, sway=0.1)), EASE),   # sag, exhale
    (138, dict(lean=6, curl=-3, head=6, head_yaw=14, dx=-0.004, tail=dict(curl=0.4, sway=-0.2)), EASE),           # shake-out, a shared look
    (TP_N, dict(lean=12, head=-6, head_yaw=10), EASE),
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
    rg0 = 4 if side == "a" else 38     # regrip: a settles its grip early; b, late and in a hurry
    for s, sg in (("R", -1), ("L", 1)):
        def f(fr, s=s, sg=sg):
            p = handle_pt(TH(min(fr, 127))) + Vector((sg * 0.0, 0.006, sg * 0.007))
            u = (fr - rg0 - (0 if s == "R" else 2)) / 5.0
            if 0 <= u <= 1:
                p = p + Vector((0, 0.006, -0.006)) * math.sin(math.pi * u)
            if fr > 127:
                p = p.lerp(Vector(REST_PAWS[0 if sg < 0 else 1]), sm(min(1.0, (fr - 127) / 12)))
            return tuple(p + Vector((0, 0.002, PAW_PROP)) - R.head(f"hand.{s}"))
        c.fn(f"arm.{s}", f)
    grip, opn = (80, 84, 88, 90), (10, 10, 15, 20)
    c.poses([(0, {"hand.R": (-20, 0, 80), "hand.L": (-20, 0, -80), "elbow.R": (-0.8, 0.6, -0.6), "elbow.L": (0.8, 0.6, -0.6), "curl.L": grip, "curl.R": grip}),
             (rg0, {"curl.L": grip, "curl.R": grip}), (rg0 + 2, {"curl.R": opn}, FAST), (rg0 + 4, {"curl.L": opn, "curl.R": grip}, FAST), (rg0 + 6, {"curl.L": grip}, FAST),
             (122, {"curl.L": grip, "curl.R": grip}), (128, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)}), (132, {"curl.L": (0, 0, 5, 10), "curl.R": (0, 0, 5, 10), "spread.L": 16, "spread.R": 16}, FAST),
             (134, {"spread.L": 4, "spread.R": 4}, FAST), (136, {"spread.L": 16, "spread.R": 16}, FAST), (140, {"curl.L": (30, 35, 40, 45), "curl.R": (30, 35, 40, 45), "spread.L": 0, "spread.R": 0}, EASE)])
    # the handle loop tops out at mouth height: heads stay up and look over it (and at the partner)
    keys0 = [(k[0], dict(k[1], head=k[1].get("head", -8) + 4, head_yaw=k[1].get("head_yaw", 0) + 12), k[2] if len(k) > 2 else "auto") for k in TIP_BODY]
    # tails up off the counter (the steps are taller than the tail droop; audit: tail through the counter)
    keys0 = [(k[0], dict(k[1], tail=dict(k[1].get("tail", {}), lift=k[1].get("tail", {}).get("lift", 0.0) + 0.45)), k[2]) for k in keys0]
    tw = lambda f: 1.0 if f <= 44 or f >= 122 else 0.5 if f <= 52 else 0.0     # turned to the handle (4 cm right) except at full tip
    keys = [(k[0], dict(k[1], yaw=k[1].get("yaw", 0) - 12 * tw(k[0]), dx=k[1].get("dx", 0) - 0.008 * tw(k[0])), k[2] if len(k) > 2 else "auto") for k in keys0]
    if side == "b":
        # porter_b: lower hips and more lean in; everything from the heave on runs 3 f late; a hurried regrip at 38
        keys = [(k[0] + (5 if 30 < k[0] < 110 else 0), dict(k[1], lean=k[1].get("lean", 12) + 5, dz=k[1].get("dz", 0) - (0.003 if 30 < k[0] < 110 else 0.0)), k[2] if len(k) > 2 else "auto") for k in keys]
        pass  # b: its own rhythm is the late timing plus the hurried paw regrip (rg0); no extra body key (it pushed the face into the loop)
        keys.sort(key=lambda k: k[0])
    body_keys(c, B, keys)
    strain(c, 46 + (5 if side == "b" else 0), 104, amp=2.2, period=2.4 if side == "a" else 2.9)
    c.lags.update({"aim.head": 1.6, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (12, (10, 0), (8, 0)), (25, (4, 0), (4, 0)), (34, (-14, 6), (-14, 6)), (44, (12, -4), (12, -4)), (62, (-38, 14), (-34, 14), FAST), (98, (-10, 6), (-10, 6)),
             (122, (18, -4), (18, -4), HIT), (127, (-8, 6), (-8, 6)), (138, (6, -2), (6, -2)), (TP_N, (6, -2), (6, -2))])
    ear_flicks(c, [136, 144])
    twitch(c, [10, 62, 66, 140])
    blinks(c, [(0, 0.0, 0.0), (12, 0.0, 0.1), (16, 0.6, 0.0, FAST), (20, 0.0, 0.0), (25, 0.0, 0.25), (30, 0.3, 0.0), (44, 0.6, 0.3, FAST), (58, 0.6, 0.25), (62, 1.0, 0.3, FAST), (90, 0.9, 0.1),
               (100, 0.3, 0.0), (116, 0.6, 0.2), (122, 0.0, 0.4, HIT), (127, 0.7, 0.45), (134, 0.3, 0.1), (142, 0.0, 0.0)])
    c.events += [(44, "heave", {}), (54, "pour", {}), (60, "steam", {}), (70, "release", {"what": "noodles"}), (122, "contact", {"what": "pot"})]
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
# portion_lead (one-shot 96, on the plating step): the spider (wire strainer) held by the end of its
# handle at the chest -- the basket 24 cm out. The whole body turns to the colander (left-front);
# the basket digs in under a clump, a 3 f settle, 'grab'; a heavy lift by levering the handle (hips
# sink back, elbows down, tail out, strain); a drip-shake; the body swings to the bowl (right-front),
# a slow-in over it, the basket tips ('release') with a jiggle, a tap on the rim, an ear perk.
# =================================================================================
PO_N = 96
PO_GRAB, PO_REL = 24, 66
COL_YAW = math.degrees(math.atan2(COL_AT[0], -COL_AT[1]))
BOWL_YAW = math.degrees(math.atan2(BOWL_AT[0], -BOWL_AT[1]))


def _po_tool():
    H = CHEST + Vector((0.0, 0.0, 0.002))
    z, y = SPIDER_HOLD
    hp = lambda dx=0.0, dy=0.0, dz=0.0: tuple(H + Vector((dx, dy, dz)))
    P = Curve([(0, hp(), EASE), (10, hp(0.004, -0.004, 0.004)), (18, hp(0.006, -0.008, 0.000), EASE), (PO_GRAB, hp(0.006, -0.008, -0.002), EASE),
               (30, hp(0.004, -0.004, -0.004), EASE), (40, hp(0.002, 0.006, -0.012)), (46, hp(0.0, 0.006, -0.012), EASE), (49, hp(0.0, 0.006, -0.010), FAST), (52, hp(0.0, 0.006, -0.012), FAST),
               (60, hp(-0.004, -0.004, -0.004), EASE), (PO_REL, hp(-0.006, -0.008, 0.002), EASE), (70, hp(-0.006, -0.008, 0.004)), (76, hp(-0.004, -0.004, 0.000), EASE), (80, hp(-0.004, -0.006, -0.004), FAST),
               (86, hp(-0.002, 0.0, 0.0), EASE), (PO_N, hp(), EASE)], None)
    A = Curve([(0, (0, 0, 0), EASE), (10, (COL_YAW * 0.8, -4, 0)), (18, (COL_YAW, -18, 0), EASE), (PO_GRAB, (COL_YAW, -22, 0), EASE), (30, (COL_YAW, -20, 4), EASE),
               (40, (COL_YAW * 0.9, 8, 0)), (46, (COL_YAW * 0.85, 12, 0), EASE), (49, (COL_YAW * 0.85, 10, 6), FAST), (52, (COL_YAW * 0.85, 12, -6), FAST),
               (60, (BOWL_YAW, 2, 0), EASE), (64, (BOWL_YAW, -12, -10), EASE), (PO_REL, (BOWL_YAW, -14, -40)), (68, (BOWL_YAW, -14, -52)), (70, (BOWL_YAW, -14, -44)), (76, (BOWL_YAW, -8, -10), EASE),
               (80, (BOWL_YAW, -12, -6), FAST), (86, (BOWL_YAW * 0.5, 0, 0), EASE), (PO_N, (0, 0, 0), EASE)], None)

    def f(fr):
        q = toolq(*A(fr))
        return Vector(P(fr)) - q @ dyn_pt((0, y, z)), q
    return f


PO_BODY = [(0, dict(), EASE), (10, dict(lean=16, curl=2, head=-14, yaw=COL_YAW * 0.6, side=3, tail=dict(sway=-0.3)), EASE), (18, dict(lean=22, curl=3, head=-18, yaw=COL_YAW * 0.8, side=4, dz=-0.006, tail=dict(lift=0.3, sway=-0.3)), EASE),
           (PO_GRAB, dict(lean=22, curl=3, head=-18, yaw=COL_YAW * 0.8, side=4, dz=-0.008, tail=dict(lift=0.3, sway=-0.3)), EASE), (30, dict(lean=24, curl=4, head=-16, yaw=COL_YAW * 0.8, dz=-0.010, tail=dict(lift=0.35)), EASE),   # load-up
           (40, dict(lean=0, curl=-6, head=-8, yaw=COL_YAW * 0.6, side=2, dy=0.010, dz=-0.010, tail=dict(lift=-0.25, sway=-0.2), feet={"L": (-8, 6), "R": (-8, 6)})),                                                     # lever it up
           (46, dict(lean=2, curl=-5, head=-6, yaw=COL_YAW * 0.6, dy=0.009, dz=-0.009, tail=dict(lift=-0.2), feet={"L": (-8, 6), "R": (-8, 6)}), EASE),
           (54, dict(lean=8, head=-10, yaw=0, dz=-0.004, tail=dict(sway=0.4))), (60, dict(lean=14, head=-14, yaw=BOWL_YAW * 0.8, side=-4, dz=-0.004, tail=dict(sway=0.4)), EASE),
           (PO_REL, dict(lean=18, curl=3, head=-16, yaw=BOWL_YAW * 0.8, side=-5, dz=-0.008, tail=dict(lift=0.25, sway=0.35)), EASE),
           (76, dict(lean=12, head=-8, yaw=BOWL_YAW * 0.8, head_roll=8, dz=-0.003), EASE), (80, dict(lean=16, head=-12, yaw=BOWL_YAW * 0.8, dz=-0.007), FAST), (86, dict(lean=8, head=0, yaw=BOWL_YAW * 0.4, dz=0.002, tail=dict(curl=0.3)), EASE), (PO_N, dict(), EASE)]


def portion_lead():
    B = Body()
    R = B.R
    c = Clip("portion_lead", PO_N, loop=False)
    setup(c)
    c.tool_side, c.tool_name = "R", "spider"
    tp = FnTool(c, _po_tool())
    z, y = SPIDER_HOLD
    paws_on(c, R, tp, dyn_pt((-0.007, y + 0.006, z + 0.004)), dyn_pt((0.007, y + 0.006, z + 0.004)))
    body_keys(c, B, PO_BODY)
    strain(c, 34, 50, amp=2.0)
    c.lags.update({"aim.head": 1.5, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (PO_GRAB, (12, -2), (4, 2)), (32, (-10, 6), (-10, 6), FAST), (44, (-14, 6), (-14, 6)), (58, (6, 0), (6, 0)), (PO_REL, (4, 2), (12, -2)), (80, (-8, 4), (-8, 4), FAST), (88, (16, -4), (16, -4)), (PO_N, (0, 0), (0, 0), EASE)])
    ear_flicks(c, [88])
    twitch(c, [8, 54, 90])
    blinks(c, [(0, 0.0, 0.0), (PO_GRAB, 0.3, 0.0), (36, 0.6, 0.3), (46, 0.2, 0.0), (PO_REL, 0.3, 0.0), (78, 0.0, 0.0), (80, 0.9, 0.0, FAST), (84, 0.0, 0.0)])
    c.events += [(PO_GRAB, "grab", {}), (PO_REL - 2, "contact", {"what": "bowl"}), (PO_REL, "release", {})]
    c.extras.update(colander=COL_AT, bowl=BOWL_AT, step=PLATE_STEP, basket=SPIDER_BASKET)
    return c


def portion_partner():
    B = Body()
    c = Clip("portion_partner", PO_N, loop=False)
    setup(c)
    partner_from(c, B, PO_BODY, lag=2.0, mirror=0.6)
    twitch(c, [14, 56])
    blinks(c, [(0, 0.0), (38, 0.6, 0.3), (48, 0.0, 0.0)])
    return c


# =================================================================================
# ladle_lead / _partner (one-shot 84): the 27 cm ladle from a step at the wok, both paws at the
# handle's end (grip 0) at the chest -- nothing behind the paws but 1 cm of handle. The cranked cup
# hangs 7 cm under the handle line, so the handle stays over the rim and the cup dips by the
# handle's pitch. Lean in (anticipation), dip (ease in, a 2 f hold at the bottom), drag through the
# sauce, the full lift by levering the handle up (hips sink, elbows back, tail out), slow out over
# the rim, a sniff of the sauce, carry pose.
# ladle_pour_lead / _partner (one-shot 78, POUR_BOWL behind the bowl): the cup arrives full, high
# over the bowl's centre; a slow tilt by pitching it forward (the paws rise, the cup kept over the
# centre), a drizzle, roll back, two drip taps, eyes on the bowl, a satisfied perk, carry pose.
# =================================================================================
LD_N, LP_N = 84, 78
LADLE_HOLD = LADLE_GRIPS[0]
LADLE_CARRY = 22.0               # handle pitch (tip up) carrying it full


def _ladle_by_hand(pos_keys, ang_keys, loop_len=None):
    P, A = Curve(pos_keys, loop_len), Curve(ang_keys, loop_len)
    z, y = LADLE_HOLD

    def f(fr):
        q = toolq(*A(fr))
        return Vector(P(fr)) - q @ dyn_pt((0, y, z)), q
    return f


def _ladle_by_cup(pos_keys, ang_keys):
    P, A = Curve(pos_keys, None), Curve(ang_keys, None)

    def f(fr):
        q = toolq(*A(fr))
        return Vector(P(fr)) - q @ dyn_pt((0, LADLE_CUP[1], LADLE_CUP[0])), q
    return f


def _ladle_common(c, B, tf, body, z_off=0.0):
    R = B.R
    tp = FnTool(c, tf)
    z, y = LADLE_HOLD
    z += z_off
    paws_on(c, R, tp, dyn_pt((-0.007, y + 0.005, z)), dyn_pt((0.007, y + 0.005, z)))
    body_keys(c, B, body)
    c.lags.update({"aim.head": 1.5, "aim.neck": 0.8})
    return tp


LD_BODY = [(0, dict(lean=14, head=-10), EASE), (8, dict(lean=10, curl=-2, head=-6, dz=0.002), EASE), (16, dict(lean=26, curl=3, head=-18, dz=-0.004, tail=dict(lift=0.2), feet={"L": (8, -2), "R": (8, -2)}), EASE),
           (22, dict(lean=24, curl=4, head=-16, dz=-0.006, dy=-0.004, tail=dict(lift=0.3), feet={"L": (10, -4), "R": (10, -4)}), EASE), (24, dict(lean=24, curl=4, head=-16, dz=-0.006, dy=-0.004, tail=dict(lift=0.3)), EASE),
           (34, dict(lean=24, curl=2, head=-18, dz=-0.006, dy=0.000, yaw=6, tail=dict(lift=0.2, sway=-0.3)), EASE),
           (38, dict(lean=18, curl=4, head=-10, dz=-0.012, tail=dict(lift=0.3)), FAST),                                                      # load-up
           (50, dict(lean=-2, curl=-6, head=-8, dy=0.010, dz=-0.010, tail=dict(lift=-0.3, sway=0.3), feet={"L": (-10, 8), "R": (-10, 8)})),   # lever it up: hips sink back
           (56, dict(lean=0, curl=-5, head=-6, dy=0.009, dz=-0.009, head_roll=6, tail=dict(lift=-0.25, sway=-0.2), feet={"L": (-10, 8), "R": (-10, 8)}), EASE),
           (66, dict(lean=10, head=-4, dz=-0.002, tail=dict(sway=0.1)), EASE), (72, dict(lean=8, head=2, dz=0.0), EASE), (LD_N, dict(lean=14, head=-10), EASE)]


def ladle_lead():
    B = Body()
    c = Clip("ladle_lead", LD_N, loop=False)
    setup(c)
    c.tool_side, c.tool_name = "R", "ladle"
    carry = tuple(CHEST + Vector((0, 0.002, 0.0)))
    tf = _ladle_by_hand([(0, carry, EASE), (8, tuple(CHEST + Vector((0, 0.004, 0.006))), EASE), (16, tuple(CHEST + Vector((0, -0.008, -0.002))), EASE), (22, tuple(CHEST + Vector((0, -0.010, -0.004))), EASE),
                         (24, tuple(CHEST + Vector((0, -0.010, -0.004))), EASE), (34, tuple(CHEST + Vector((0.004, -0.002, -0.002))), EASE), (38, tuple(CHEST + Vector((0.002, -0.006, 0.002))), FAST),
                         (50, tuple(CHEST + Vector((0, -0.006, -0.010)))), (56, tuple(CHEST + Vector((0, 0.004, -0.008))), EASE), (66, tuple(CHEST + Vector((0, 0.004, -0.002))), EASE), (LD_N, carry, EASE)],
                        [(0, (0, LADLE_CARRY, 0), EASE), (8, (0, LADLE_CARRY + 4, 0), EASE), (16, (0, 6, 0), EASE), (22, (0, 1, 0), EASE), (24, (0, 1, 0), EASE), (34, (6, 2, -6), EASE), (38, (4, 0, 0), FAST),
                         (50, (0, LADLE_CARRY + 2, 0)), (56, (0, LADLE_CARRY + 4, 0), EASE), (66, (0, LADLE_CARRY, 0), EASE), (LD_N, (0, LADLE_CARRY, 0), EASE)])
    _ladle_common(c, B, tf, LD_BODY)
    strain(c, 40, 56, amp=2.0)
    ears(c, [(0, (0, 0), (0, 0)), (16, (10, -2), (10, -2)), (24, (12, -2), (12, -2)), (38, (-10, 6), (-10, 6), FAST), (52, (-14, 6), (-14, 6)), (62, (10, -2), (10, -2)), (LD_N, (0, 0), (0, 0), EASE)])
    ear_flicks(c, [68])
    twitch(c, [12, 64, 67, 70])
    blinks(c, [(0, 0.0, 0.0), (22, 0.3, 0.1), (38, 0.6, 0.3, FAST), (52, 0.7, 0.3), (58, 0.2, 0.0), (66, 0.0, 0.0), (68, 0.5, 0.0), (72, 0.0, 0.0)])
    c.events += [(22, "contact", {"what": "sauce"}), (34, "scoop", {}), (50, "lift", {})]
    c.extras["crew"] = dict(partnerAt=LADLE_PARTNER, grips=[1])
    c.extras["wok"] = dict(fwd=WOK_FWD, rim=WOK_RIM, step=round(0.121 - WOK_RIM, 3))
    return c


def ladle_partner():
    B = Body()
    c = Clip("ladle_partner", LD_N, loop=False)
    setup(c)
    partner_from(c, B, LD_BODY, lag=2.0)
    twitch(c, [18, 58])
    return c


LP_BODY = [(0, dict(lean=14, head=-10), EASE), (12, dict(lean=18, head=-16, dz=0.0), EASE), (20, dict(lean=10, curl=-3, head=-10, dz=0.003, tail=dict(lift=-0.1)), EASE),      # settle, a breath
           (32, dict(lean=22, curl=3, head=-22, head_roll=-8, yaw=-6, side=-3, dy=-0.004, dz=-0.002, tail=dict(lift=0.3, sway=0.4), feet={"L": (12, -4), "R": (12, -4)}), EASE),   # lean in, onto the toes
           (44, dict(lean=26, curl=4, head=-26, head_roll=-10, yaw=-10, side=-5, dy=-0.005, dz=-0.003, tail=dict(lift=0.35, sway=0.5), feet={"L": (14, -4), "R": (14, -4)}), EASE),
           (50, dict(lean=24, curl=3, head=-24, head_roll=-6, yaw=-8, side=-4, dy=-0.004, tail=dict(lift=0.3, sway=0.3), feet={"L": (10, -4), "R": (10, -4)}), EASE),
           (55, dict(lean=12, curl=-2, head=-14, dz=0.002, tail=dict(sway=-0.2)), FAST),                                                                      # roll back
           (58, dict(lean=16, head=-18, dz=-0.001)), (60, dict(lean=22, head=-28, dz=-0.005), FAST), (63, dict(lean=15, head=-16, dz=0.0)), (65, dict(lean=21, head=-27, dz=-0.004), FAST),   # two tap-nods
           (72, dict(lean=8, curl=-3, head=0, head_roll=8, dz=0.003, tail=dict(curl=0.4)), EASE), (LP_N, dict(lean=14, head=-10), EASE)]


def ladle_pour_lead():
    B = Body()
    c = Clip("ladle_pour_lead", LP_N, loop=False)
    setup(c)
    c.tool_side, c.tool_name = "R", "ladle"
    # start = ladle_lead's carry pose; then driven by the cup over the bowl's centre
    q0 = toolq(0, LADLE_CARRY, 0)
    z, y = LADLE_HOLD
    cup0 = CHEST + Vector((0, 0.002, 0)) - q0 @ dyn_pt((0, y, z)) + q0 @ dyn_pt((0, LADLE_CUP[1], LADLE_CUP[0]))
    ctr = Vector((0.0, -POUR_BOWL, BOWL_RIM + 0.020))   # low over the bowl: the paws and handle stay under the snout so the eyes can drop to the bowl
    tf = _ladle_by_cup([(0, tuple(cup0), EASE), (14, tuple(ctr + Vector((0, 0, 0.004))), EASE), (20, tuple(ctr + Vector((0, 0, 0.002))), EASE), (34, tuple(ctr), EASE), (40, tuple(ctr + Vector((0.003, 0, 0)))),
                        (46, tuple(ctr + Vector((-0.003, 0, 0)))), (55, tuple(ctr + Vector((0, 0, 0.006))), FAST), (58, tuple(ctr + Vector((0, 0, 0.006)))), (60, tuple(ctr + Vector((0, 0, -0.004))), FAST),
                        (63, tuple(ctr + Vector((0, 0, 0.005)))), (65, tuple(ctr + Vector((0, 0, -0.003))), FAST), (LP_N, tuple(cup0), EASE)],
                       [(0, (0, LADLE_CARRY, 0), EASE), (14, (0, LADLE_CARRY, 0), EASE), (22, (-2, LADLE_CARRY - 1, -6), EASE), (32, (-8, 17, -30)), (40, (-14, 12, -58)), (46, (-17, 11, -68), EASE),
                        (50, (-15, 12, -64), EASE), (55, (-2, LADLE_CARRY, -6), FAST), (58, (0, LADLE_CARRY, -4)), (60, (0, LADLE_CARRY - 3, -8), FAST), (63, (0, LADLE_CARRY, -3)),
                        (65, (0, LADLE_CARRY - 2, -7), FAST), (LP_N, (0, LADLE_CARRY, 0), EASE)])
    _ladle_common(c, B, tf, LP_BODY, z_off=-0.007)   # paws at the very end: nothing behind them to reach the throat on the roll
    ears(c, [(0, (0, 0), (0, 0)), (20, (8, -2), (8, -2)), (34, (12, -2), (10, -2)), (61, (-6, 2), (-6, 2), FAST), (72, (16, -4), (16, -4)), (LP_N, (0, 0), (0, 0), EASE)])
    ear_flicks(c, [73])
    twitch(c, [10, 70, 74])
    blinks(c, [(0, 0.0, 0.0), (20, 0.3, 0.1), (50, 0.3, 0.1), (56, 0.0, 0.0), (66, 0.5, 0.0), (70, 0.0, 0.0), (73, 0.9, 0.0, FAST), (LP_N, 0.0, 0.0)])
    c.events += [(32, "pour", {}), (32, "contact", {"what": "pour"}), (60, "flick", {}), (65, "flick", {})]
    c.extras["crew"] = dict(partnerAt=LADLE_PARTNER, grips=[1])
    c.extras["bowl"] = dict(fwd=POUR_BOWL, rim=BOWL_RIM, fill=[34, 50])
    return c


def ladle_pour_partner():
    B = Body()
    c = Clip("ladle_pour_partner", LP_N, loop=False)
    setup(c)
    partner_from(c, B, LP_BODY, lag=2.0)
    twitch(c, [16, 66])
    return c


# =================================================================================
# sprinkle (one-shot 110): the greens dish at the rat's left-front; it turns and crouches to it, head
# UP, scoops with both cupped paws ('pinch'), rises and turns to the bowl, a 1 f hold up high, then
# an accelerating wrist-flick scatter out over the bowl's centre, fingers opening over 3 f
# ('contact'); a second smaller pinch and scatter; a dip, then a big proud rear-up: chest puffed,
# chin up, eyes shut, ears up, tail curled, a hop on the toes, a 12 f hold; settles planted.
# =================================================================================
SP_N = 110
SP_DISH = (0.060, -0.022)


def sprinkle():
    B = Body()
    R = B.R
    c = Clip("sprinkle", SP_N, loop=False)
    setup(c)
    dish = (SP_DISH[0] - 0.004, SP_DISH[1] - 0.010, 0.016)
    up = (0.0, -0.036, 0.090)
    over = (0.0, -0.058, 0.078)
    pp = lambda p, gap=0.007, h=((-60, 0, 90), (-60, 0, -90)): paws(R, (p[0] - gap, p[1], p[2]), (p[0] + gap, p[1], p[2]), hand_R=h[0], hand_L=h[1])
    scoop_h = ((-90, 0, 40), (-90, 0, -40))
    cup_h = ((-30, 0, 80), (-30, 0, -80))
    flick_h = ((-110, 0, 60), (-110, 0, -60))
    c.poses([(0, paws(R, *REST_PAWS), EASE), (8, pp((dish[0] - 0.010, dish[1] + 0.004, dish[2] + 0.024), 0.009, scoop_h)), (14, pp(dish, 0.010, scoop_h), EASE), (18, pp(dish, 0.004, scoop_h), FAST),
             (26, pp(up, 0.004, cup_h), EASE), (28, pp(up, 0.004, cup_h)), (31, pp(over, 0.008, flick_h), FAST), (34, pp((over[0], over[1] - 0.004, over[2] - 0.004), 0.013, flick_h), "auto"), (40, pp((0.0, -0.040, 0.080), 0.008), EASE),
             (48, pp((dish[0] - 0.006, dish[1] + 0.002, dish[2] + 0.004), 0.006, scoop_h), EASE), (52, pp((dish[0] - 0.006, dish[1] + 0.002, dish[2] + 0.004), 0.004, scoop_h), FAST),
             (60, pp(up, 0.004, cup_h), EASE), (62, pp(up, 0.004, cup_h)), (65, pp((over[0] + 0.006, over[1], over[2]), 0.008, flick_h), FAST), (68, pp((over[0] + 0.006, over[1] - 0.004, over[2] - 0.004), 0.012, flick_h), "auto"),
             (76, pp((0.0, -0.020, 0.068), 0.008), EASE), (84, pp((0.0, -0.022, 0.074), 0.006, ((-20, 0, 80), (-20, 0, -80))), FAST), (98, pp((0.0, -0.022, 0.073), 0.005, ((-20, 0, 80), (-20, 0, -80))), EASE), (SP_N, paws(R, *REST_PAWS), EASE)])
    c.poses([(0, {"curl.L": (30, 35, 40, 45), "curl.R": (30, 35, 40, 45)}), (14, {"curl.L": (10, 10, 15, 15), "curl.R": (10, 10, 15, 15)}), (18, {"curl.L": (70, 75, 80, 85), "curl.R": (70, 75, 80, 85)}, FAST),
             (31, {"curl.L": (70, 75, 80, 85), "curl.R": (70, 75, 80, 85), "spread.L": 0, "spread.R": 0}), (34, {"curl.L": (0, 0, 0, 5), "curl.R": (0, 0, 0, 5), "spread.L": 18, "spread.R": 18}),
             (48, {"curl.L": (10, 10, 15, 15), "curl.R": (10, 10, 15, 15), "spread.L": 0, "spread.R": 0}), (52, {"curl.L": (70, 75, 80, 85), "curl.R": (70, 75, 80, 85)}, FAST),
             (65, {"curl.L": (70, 75, 80, 85), "curl.R": (70, 75, 80, 85), "spread.L": 0, "spread.R": 0}), (68, {"curl.L": (0, 0, 0, 5), "curl.R": (0, 0, 0, 5), "spread.L": 18, "spread.R": 18}),
             (80, {"curl.L": (20, 20, 25, 30), "curl.R": (20, 20, 25, 30), "spread.L": 6, "spread.R": 6}), (SP_N, {"curl.L": (30, 35, 40, 45), "curl.R": (30, 35, 40, 45), "spread.L": 0, "spread.R": 0}, EASE)])
    yaw_dish = math.degrees(math.atan2(SP_DISH[0], -SP_DISH[1]))
    body_keys(c, B, [
        (0, dict(), EASE), (8, dict(lean=24, curl=4, head=-2, yaw=yaw_dish * 0.8, side=5, dz=-0.008, tail=dict(sway=-0.3)), EASE),
        (18, dict(lean=40, curl=5, head=-2, neck=40, yaw=yaw_dish * 0.9, side=6, dz=-0.007, tail=dict(lift=0.3, sway=-0.3)), FAST),         # crouch to the dish, head up
        (26, dict(lean=6, curl=-4, head=-6, dz=0.004, tail=dict(sway=0.1)), EASE), (28, dict(lean=6, curl=-4, head=-6, dz=0.004)),           # up: a 1 f hold
        (31, dict(lean=24, curl=3, head=-22, dz=-0.002, dy=-0.004, tail=dict(lift=0.2, sway=0.3)), FAST), (40, dict(lean=16, head=-18, yaw=-4, dz=-0.002, tail=dict(sway=0.2)), EASE),
        (52, dict(lean=40, curl=5, head=-2, neck=40, yaw=yaw_dish * 0.9, side=6, dz=-0.006, tail=dict(lift=0.3, sway=-0.3)), EASE),
        (60, dict(lean=6, curl=-4, head=-6, dz=0.004)), (62, dict(lean=6, curl=-4, head=-6, dz=0.004)), (65, dict(lean=22, curl=3, head=-20, dz=-0.002, dy=-0.004, tail=dict(lift=0.2, sway=-0.3)), FAST),
        (70, dict(lean=18, head=-18, yaw=-4, dz=-0.002), EASE),
        (76, dict(lean=26, curl=4, head=-14, dz=-0.012, tail=dict(lift=0.3)), EASE),                                                       # dip: the anticipation
        (84, dict(lean=-8, curl=-8, head=26, dz=0.014, tail=dict(lift=0.5, curl=0.8), feet={"L": (28, -10), "R": (28, -10)}), FAST),          # proud: up on the toes, chest out
        (88, dict(lean=-6, curl=-8, head=24, dz=0.010, head_roll=8, tail=dict(lift=0.5, curl=0.85), feet={"L": (24, -8), "R": (24, -8)}), "auto"),
        (98, dict(lean=-6, curl=-7, head=24, dz=0.009, head_roll=-6, tail=dict(lift=0.45, curl=0.8), feet={"L": (22, -8), "R": (22, -8)}), EASE),   # the hold
        (103, dict(lean=16, curl=2, head=-2, dz=-0.006, tail=dict(curl=0.4)), EASE), (SP_N, dict(), EASE)])
    c.lags.update({"aim.head": 1.4, "aim.neck": 0.8})
    ears(c, [(0, (4, 0), (4, 0)), (18, (12, -2), (6, 2)), (28, (10, -2), (10, -2)), (34, (-4, 2), (-4, 2), FAST), (52, (12, -2), (6, 2)), (68, (-4, 2), (-4, 2), FAST), (76, (-14, 6), (-14, 6)),
             (84, (26, -8), (26, -8), FAST), (98, (22, -6), (22, -6)), (104, (4, 0), (4, 0)), (SP_N, (0, 0), (0, 0), EASE)])
    ear_flicks(c, [92])
    twitch(c, [8, 22, 54, 90, 95])
    blinks(c, [(0, 0.0, 0.0), (31, 0.0, 0.1), (34, 0.4, 0.15, FAST), (40, 0.0, 0.0), (76, 0.3, 0.0), (84, 0.95, 0.25, FAST), (98, 0.95, 0.2), (103, 0.0, 0.0)])
    c.events += [(18, "pinch", {}), (34, "contact", {"what": "greens"}), (52, "pinch", {}), (68, "contact", {"what": "greens"}), (84, "flourish", {})]
    c.extras["noBlink"] = [[82 / L.FPS, 103 / L.FPS]]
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
    state = {"d": (0.0, 0.0, 0.0), "fn": None}

    def dl(fr):
        return state["d"] if state["fn"] is None else state["fn"](fr)

    for k, w in LEAN_CH:
        if k in base:
            c.fn(k, (lambda k, w: lambda fr: tuple(L.E(dl(fr)[0] * w, 0, 0) @ Vector(base[k](fr))))(k, w))
    if hl0 is not None:
        # d = (extra lean, hip lift, hip slide forward): sliding the hips under the load is preferred, which keeps
        # keyed lean-backs (counter-leans) instead of pitching the spine forward again
        c.fn("hips.loc", lambda fr: (lambda v, d: (v[0], v[1] - 0.00022 * d[0] - d[2], v[2] - 0.00010 * d[0] + d[1]))(hl0(fr), dl(fr)))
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
        e0 = err(fr, (0.0, 0.0, 0.0))
        if e0 < 0.002:
            ds.append((0.0, 0.0, 0.0))
            continue
        best = (e0, (0.0, 0.0, 0.0))
        for slide in (0.0, 0.005, 0.010, 0.015):
            for lift in (0.0, 0.004, 0.008, 0.012):
                for d in range(0, int(ASSIST_MAX) + 1, 5):
                    score = err(fr, (float(d), lift, slide)) + d * 0.00004 + lift * 0.15 + slide * 0.02
                    if score < best[0]:
                        best = (score, (float(d), lift, slide))
                    if score < 0.0015:
                        break
        ds.append(best[1])
    sm = []
    for i in range(len(ds)):
        w = ds[max(0, i - 1): i + 2]
        sm.append(tuple(0.5 * max(x[j] for x in w) + 0.5 * sum(x[j] for x in w) / len(w) for j in (0, 1, 2)))
    if c.loop:
        state["fn"] = Curve([(f, d, "auto") for f, d in zip(frames, sm) if f < c.length], c.length)
    else:
        state["fn"] = Curve([(f, d, "auto") for f, d in zip(frames, sm)], None)
    c.lags = lag_backup
    c.extras["reachAssist"] = dict(maxLean=round(max(x[0] for x in sm), 1), maxLift=round(max(x[1] for x in sm), 4), maxSlide=round(max(x[2] for x in sm), 4))
    return c


HEAD_MARGIN = 0.010


def head_clear(c, step=2):
    """chin up: per sampled frame, the least extra head pitch (with some neck) that keeps the tool
    shaft HEAD_MARGIN clear of the face; smoothed and layered on (after the reach assist)"""
    R = L.CURRENT_REST
    if tool_seg(c, 0) is None or "aim.head" not in c.ch:
        return c
    base = {k: c.ch[k] for k in ("aim.head", "aim.neck") if k in c.ch}
    state = {"d": (0.0, 0.0), "fn": None}
    dl = lambda fr: state["d"] if state["fn"] is None else state["fn"](fr)

    def up(v, d, yaw=0.0):
        v = Vector(v)
        ax = v.cross(Vector((0, 0, 1)))
        if ax.length > 1e-6:
            v = Quaternion(ax.normalized(), math.radians(d)) @ v
        return tuple(L.E(0, 0, yaw) @ v)
    hb = base["aim.head"]
    c.fn("aim.head", lambda fr: (lambda d: up(hb(fr), d[0], d[1]))(dl(fr)))
    if "aim.neck" in base:
        nb = base["aim.neck"]
        c.fn("aim.neck", lambda fr: (lambda d: up(nb(fr), 0.5 * d[0], 0.6 * d[1]))(dl(fr)))
    lag_backup = dict(c.lags)
    c.lags.pop("aim.head", None)
    c.lags.pop("aim.neck", None)

    def clear(fr, d):
        state["d"] = d
        p = L.solve_frame(c, R, fr)
        p.fk()
        a, b, r = tool_seg(c, fr)
        return min(_seg_dist(p.point("head", hp), a, b) - hr - r for hp, hr in HEAD_SPHERES)

    last = c.length if not c.loop else c.length - 1
    frames = list(range(0, last + 1, step))
    if frames[-1] != last:
        frames.append(last)
    ds = []
    cands = sorted(((d, y) for d in range(-25, 46, 5) for y in range(-45, 46, 9)), key=lambda t: 1.5 * abs(t[0]) + 0.8 * abs(t[1]))   # turning aside reads better than a skyward chin
    for fr in frames:
        if clear(fr, (0.0, 0.0)) >= HEAD_MARGIN:
            ds.append((0.0, 0.0))
            continue
        best = None
        for d, y in cands:
            e = clear(fr, (float(d), float(y)))
            if e >= HEAD_MARGIN:
                best = (float(d), float(y))
                break
            if best is None or e > best[2]:
                best = (float(d), float(y), e) if best is None or len(best) == 3 else best
        ds.append(best[:2])
    def sm_(j):
        out = []
        for i in range(len(ds)):
            w = [x[j] for x in ds[max(0, i - 2): i + 3]]
            pk = max(w, key=abs)
            out.append(0.6 * pk + 0.4 * sum(w) / len(w))
        return out
    sm = list(zip(sm_(0), sm_(1)))
    keys = [(f, d, "auto") for f, d in zip(frames, sm) if not c.loop or f < c.length]
    state["fn"] = Curve(keys, c.length if c.loop else None)
    c.lags = lag_backup
    c.extras["headClear"] = [round(max(x[0] for x in sm), 1), round(max((x[1] for x in sm), key=abs), 1)]
    return c


def secondary(c):
    """overlap everywhere: the tail trails the body (progressive lag), with a slow travelling sway on top;
    the ears get a couple of idle flicks. Layered on every clip."""
    tails = sorted(k for k in c.ch if k.startswith("aim.tail_"))
    n = max(1, len(tails))
    P = c.length if c.loop else 64.0
    for i, k in enumerate(tails):
        c.lags.setdefault(k, min(7.0, 0.6 * (i + 1)))
        base = c.ch[k]
        amp = 14.0 * (i + 1) / n

        def f(fr, base=base, i=i, amp=amp):
            return tuple(L.E(0, 0, amp * math.sin(2 * math.pi * fr / P - 0.45 * i)) @ Vector(base(fr)))
        c.fn(k, f)
    if "ear_01.L" in c.ch:
        ear_flicks(c, [round(c.length * 0.27), round(c.length * 0.71)], amt=14.0)
    return c


def _tool_pt(local):
    def f(c, fr):
        t = c.ch["tool"](fr)
        return Vector(t[:3]) + L.E(*t[3:6]) @ Vector(local)
    return f


def _faucet_tip(c, fr):
    if not (FR_CATCH - 4 <= fr <= FR_LET + 2):
        return None
    return _lever_seg(c, fr)[1]


def _drop_target(c, fr):
    if fr <= DI_REL + 8:
        return _tool_pt(dyn_pt((0, 0, 0)))(c, fr)
    if fr >= DI_REL + 36:
        return Vector((0.0, -STAND_POT[0], WATER + 0.01))
    return None     # the flinch: keyed


# eyes on the task (critics, every round): the head aims at the work, blended over the keyed head
LOOK = {
    "rinse_lead": (lambda c, fr: None if SH0 - 2 <= fr <= SH1 + 2 else _tool_pt(dyn_pt((0, 0, 0.15)))(c, fr), 0.7),   # not during the shake
    "slice_lead": (_tool_pt(dyn_pt((0, -0.012, 0.070))), 0.6),   # out along the blade: the head stays up off the handle
    "noodle_stir_lead": (_tool_pt(dyn_pt((0, SPIDER_BASKET[1], SPIDER_BASKET[0]))), 0.7),
    "portion_lead": (_tool_pt(dyn_pt((0, SPIDER_BASKET[1], SPIDER_BASKET[0]))), 0.75),
    "ladle_lead": (_tool_pt(dyn_pt((0, LADLE_CUP[1], LADLE_CUP[0]))), 0.75),
    "ladle_pour_lead": (lambda c, fr: Vector((0.0, -POUR_BOWL, BOWL_RIM - 0.015)), 0.8),   # eyes on the bowl it pours into
    "drop_in": (_drop_target, 0.7),
    "faucet_ride": (_faucet_tip, 0.6),
}


def look_at(c, step=2):
    spec = LOOK.get(c.name)
    if not spec or "aim.head" not in c.ch:
        return c
    tgt, w = spec
    R = L.CURRENT_REST
    base = c.ch["aim.head"]
    last = c.length if not c.loop else c.length - 1
    keys = []
    for fr in range(0, last + 1, step):
        T = tgt(c, fr)
        if T is None:
            keys.append((fr, 0.0, (0.0, -1.0, 0.0)))
            continue
        p = L.solve_frame(c, R, fr)
        Dc, P = p.fk()
        d = (Vector(T) - P["head"]).normalized()
        keys.append((fr, 1.0, tuple(d)))
    # smooth: weight and direction curves
    Wc = Curve([(f, wt, "auto") for f, wt, _ in keys], c.length if c.loop else None)
    Dcv = Curve([(f, dd, "auto") for f, _, dd in keys], c.length if c.loop else None)

    def f(fr):
        v = Vector(base(fr))
        k = max(0.0, min(1.0, Wc(fr))) * w
        if k <= 0.001:
            return tuple(v)
        return tuple(v.normalized().lerp(Vector(Dcv(fr)).normalized(), k).normalized())
    c.fn("aim.head", f)
    return c


def _assisted(fn):
    def f():
        return secondary(head_clear(look_at(reach_assist(fn()))))
    f.__name__ = fn.__name__
    return f


CLIPS = [_assisted(f) for f in (faucet_ride, rinse_lead, rinse_partner, slice_lead, slice_rock, slice_scrape, drop_in, noodle_stir_lead, noodle_stir_partner,
         tip_pot_a, tip_pot_b, portion_lead, portion_partner, ladle_lead, ladle_partner, ladle_pour_lead, ladle_pour_partner, sprinkle)]


# ---------------------------------------------------------------------------------
# reach checker: blender -b --factory-startup -P tools/blender/anim_clips_noodles.py -- --check [names] [--v]
# prints, per clip, the worst paw-target miss (target vs solved wrist) and the frame; --v lists frames > 4 mm
# ---------------------------------------------------------------------------------
# head volume (rest armature space, measured from the v0.5 body mesh's head-weighted vertices),
# carried by the head bone: tools must stay this far clear of the face
HEAD_SPHERES = [((0, -0.046, 0.052), 0.021), ((0, -0.062, 0.050), 0.019), ((0, -0.074, 0.047), 0.013), ((0, -0.083, 0.045), 0.007)]
# torso volume (rest space, fitted to the v0.5 body cross-sections), carried by the spine bones: handle
# butts must stay clear of the chest and belly (critics v3r4: "the handle butt sinks into the chest")
TORSO_SPHERES = [("chest", (0, -0.030, 0.046), 0.020), ("chest", (0, -0.018, 0.046), 0.023), ("spine_02", (0, -0.004, 0.046), 0.024)]
# tool shaft per clip, tool-frame segment (p0, p1, radius) checked against HEAD_SPHERES
SHAFT = {}


def _shaft_long(z0, z1, r=0.004):
    return (dyn_pt((0, 0, z0)), dyn_pt((0, 0, z1)), r)


SHAFT.update({
    "noodle_stir_lead": _shaft_long(-0.062, 0.140), "portion_lead": _shaft_long(-0.062, 0.140),
    "ladle_lead": _shaft_long(-0.042, 0.165), "ladle_pour_lead": _shaft_long(-0.042, 0.165),
    "slice_lead": _shaft_long(-0.055, 0.090, 0.008), "rinse_lead": _shaft_long(-0.015, 0.190, 0.008),
    "drop_in": (dyn_pt((-BUNDLE_HALF, 0, 0)), dyn_pt((BUNDLE_HALF, 0, 0)), 0.010),
})


def _loop_seg(c, fr):
    """tip_pot: the top bar of the pot's loop handle (pot frame (0, 0.106, 0.159) -> (0, 0.150, 0.128)), mirrored for b"""
    th = c.extras["potTilt"][min(len(c.extras["potTilt"]) - 1, int(round(fr)))]
    base, Rq = pot_frame(th)
    a, b = base + Rq @ Vector((0, 0.106, 0.159 - 0.004)), base + Rq @ Vector((0, 0.150, 0.128))
    if c.name.endswith("_b"):
        a, b = Vector((-a.x, a.y, a.z)), Vector((-b.x, b.y, b.z))
    return a, b, 0.006


FAUCET_PIVOT = Vector((-0.030, -0.172, 0.0844))     # solved from the authored tip path (the sheet draws the same rod)


def _lever_seg(c, fr):
    a = c.extras["lever"][min(len(c.extras["lever"]) - 1, int(round(fr)))]
    tip = Vector(LEVER_TIP) + Vector((0, 0.010, -0.075)) * (a / 0.6)
    return FAUCET_PIVOT, tip, 0.006


SEG_FN = {"tip_pot_a": _loop_seg, "tip_pot_b": _loop_seg, "faucet_ride": _lever_seg}


def tool_seg(c, fr):
    if c.name in SEG_FN:
        return SEG_FN[c.name](c, fr)
    sh = SHAFT.get(c.name)
    if not sh or c.ch.get("tool") is None:
        return None
    t = c.ch["tool"](fr)
    q = L.E(*t[3:6])
    return Vector(t[:3]) + q @ sh[0], Vector(t[:3]) + q @ sh[1], sh[2]


def _seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.dot(ab), 1e-12)))
    return (a + ab * t - p).length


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
        clear = (1.0, -1)
        tclear = (1.0, -1)
        sh = tool_seg(c, 0) is not None
        for fr in range(0, c.length + (0 if c.loop else 1)):
            p = L.solve_frame(c, R, fr)
            Dc, P = p.fk()
            if sh:
                a, b, r = tool_seg(c, fr)
                fc = 1.0
                for i, (hp, hr) in enumerate(HEAD_SPHERES):
                    dd = _seg_dist(p.point("head", hp), a, b) - hr - r
                    fc = min(fc, dd)
                    if dd < clear[0]:
                        clear = (dd, fr)
                for bn, tp_, tr in TORSO_SPHERES:
                    dd = _seg_dist(p.point(bn, tp_), a, b) - tr - r
                    if dd < tclear[0]:
                        tclear = (dd, fr)
                if "--v" in _s.argv and fr % 3 == 0:
                    print("   f%3d head %+.0fmm" % (fr, fc * 1000))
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
        print("CHECK %-20s " % c.name + ("head %+.0fmm@%d torso %+.0fmm@%d " % (clear[0] * 1000, clear[1], tclear[0] * 1000, tclear[1]) if sh else "") + "  ".join("%s %.1fmm@%d need%s" % (s, w[0] * 1000, w[1], w[2]) for s, w in worst.items()) + "  bad frames: " + " ".join("%s:%d" % (s, len(b)) for s, b in bad.items()))


def _probe():
    import bpy
    rig = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "..", "assets", "build", "ext", "rat_v2.glb")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=rig, bone_heuristic="TEMPERANCE")
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    L.CURRENT_REST = R = L.Rest(arm)
    B = Body()
    for kw in (dict(), dict(lean=24, head=-20), dict(lean=36, head=-30)):
        c = Clip("probe", 2, loop=False)
        setup(c)
        c.poses([(0, B.rear(**kw)), (2, B.rear(**kw))])
        p = L.solve_frame(c, R, 0)
        Dc, P = p.fk()
        f = lambda v: "(%.3f, %.3f, %.3f)" % tuple(v)
        print("PROBE", kw, "chest", f(P["chest"]), "sh", f(P["upper_arm.L"]), "hand", f(P["hand.L"]), "head", f(P["head"]), "face", " ".join(f(p.point("head", hp)) for hp, _ in HEAD_SPHERES[1:]))


if __name__ == "__main__":
    if "--probe" in _sys.argv:
        _probe()
    else:
        _check()
