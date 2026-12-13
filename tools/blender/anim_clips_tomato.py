"""Tomato unit clips, v2 (SPEC §18 step 3, §20b quadruped rats). FIRST PASS (blocking).

Rats: scorer, blancher, peeler_1, peeler_2, chopper. Recipe data: content/scene/animation/tomato.json
(generated: `blender -b --factory-startup -P tools/blender/anim_clips_tomato.py -- --fragment`).
Notes: docs/agent-notes/animation-tomato.md. (The upright v1 clips are in git history before 4281870.)

All work is reared on the haunches with both front paws together; big tools are crew jobs:
  score_lead   / score_partner   paring knife (dyn_knife): lead paws on grips 0/1, partner on 2/3.
                                  Two short strokes across the top of the tomato ('contact' x2, 'scored').
  scoop_lead   / scoop_partner   spider: basket edge down beside the tomato, the partner nudges it in
                                  ('scoop'), both lift.
  dip_lead     / dip_partner     spider into the boiling pot from the blanch step: lower ('lower'),
                                  lean back from the steam, a moving hold with flinches, lift ('lift').
  ice_lead     / ice_partner     spider into the ice bath, a shiver, lift, tip the tomato out onto the
                                  counter ('release', event `at` = where it leaves the basket).
  peel_tug                        one rat: grab a skin strip at the X with both paws/teeth, tug back on
                                  the haunches, it tears free ('peel') -> a little tumble back, recover.
  wedge_lead   / wedge_rock      knife: the lead holds grips 0/1 and rocks the blade (tip on the board);
                                  the partner presses socket_brace_spine on each beat ('contact' x3,
                                  'cut1..3'), then both slide the wedges aside with the blade flat ('slide').

Authoring is rest-agnostic (§20b, §21): lengths from anim_lib.CURRENT_REST, posture with absolute
aim.* channels (Body below, the eggs unit's helper pattern). Root space = Blender armature axes:
-Y forward, +X the rat's left, +Z up. F(x, fwd, z) writes points with forward positive.
Tool frames: tool channel (x,y,z, ex,ey,ez) = the tool origin (props grip origin) and rotation applied
to TOOL_F0; a dyn point at z = g lies at tool_pos + q @ (0, -g, 0).
"""
import sys, os, math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim_lib as L
from anim_lib import Clip, Curve
from anim_common import FAST, EASE, HIT, tool_from_dir
from mathutils import Vector, Quaternion
import anim_clips_quad as Q

FPS = L.FPS

# ------------------------------------------------------------------ props (§16 real sizes, props @ 8dc58ad+)
KNIFE_GRIPS = (-0.044, -0.0307, -0.0173, -0.004)   # dyn_knife socket_grip_0..3 (z along the handle)
KNIFE_TIP, KNIFE_EDGE, KNIFE_BRACE = 0.0856, 0.018, (0.008, 0.03)   # tip z; edge below the axis; brace (y, z)
SPIDER_GRIPS = (-0.030, 0.0017, 0.0333, 0.065)
SPIDER_BASKET, SPIDER_SLOT = 0.19, [0, 0.164, 0.013]   # see v1 notes: contents inherit the tool axes
TOM_R, TOM_H = 0.028, 0.0504
POT_R, POT_HT, POT_WATER = 0.112, 0.1705, 0.125
ICE_R, ICE_RIM, ICE_WATER = 0.104, 0.076, 0.050
STEP_H = 0.107          # props stand_blancher top above the grate (1.062 - 0.955)
BOARD_T = 0.042
# ------------------------------------------------------------------ station layout (lead root space)
PARTNER_AT = (0.070, -0.020)   # partner spot: left of the lead, a touch forward (chubby rats ~7 cm apart)
TOOL_HEAD = 35                 # tools point forward-left, between the two rats
SCORE_TOM = 0.115              # tomato distance along the tool heading (knife tip reaches its top)
PAW_H = 0.075                  # reared paws together: working height (character v0.1: ~0.085 max)


def F(x, fwd, z):
    return (x, -fwd, z)


def _gl(p):
    return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


def tdir(pitch, head):
    p, h = math.radians(pitch), math.radians(head)
    return Vector(F(math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), -math.sin(p)))


def tool_pose(origin, pitch, head, roll=0.0):
    d = tdir(pitch, head)
    up = Vector((0, 0, 1))
    up = (up - d * up.dot(d)).normalized()
    up = Quaternion(d, math.radians(-roll)) @ up
    return tool_from_dir(tuple(origin), d, up)


def along(t, g, side=0.0, lift=0.0):
    """root-space point at dyn z = g on the tool channel value t (+side = tool +X, lift = tool +Z)"""
    q = L.E(*t[3:6])
    return Vector(t[:3]) + q @ Vector((side, -g, lift))


def from_grip(grip_pt, g, pitch, head, roll=0.0):
    """tool value so that dyn z = g sits at grip_pt"""
    d = tdir(pitch, head)
    return tool_pose(Vector(grip_pt) - d * g, pitch, head, roll)


# ------------------------------------------------------------------ posture helpers (rest-agnostic)
def R_():
    R = L.CURRENT_REST
    assert R is not None, "anim_clips_tomato needs anim_lib.CURRENT_REST (run via anim_build.py)"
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


def tail_aims(R, sway=0.0, lift=0.0, curl=0.0):
    out = {}
    names = [f"tail_{i:02d}" for i in range(1, 15) if R.has(f"tail_{i:02d}")]
    n = max(len(names), 1)
    b = Vector((0.0, 0.8, -0.6)).normalized()
    for i, nm in enumerate(names):
        k = i / max(n - 1, 1)
        d = b.lerp(Vector((0, 1, 0)), min(1.0, k * 2.2))
        d.z += lift * math.sin(math.pi * min(1.0, k * 1.4))
        d.x += sway * (0.25 + 1.4 * k) + curl * max(0.0, k - 0.6) * 2.5
        out["aim." + nm] = tuple(d.normalized())
    return out


class Body:
    """reared posture from acting parameters, measured from the rig being baked"""

    def __init__(self):
        R = self.R = R_()
        self.m = Q.measure(R)
        self.hips_rest = R.head("spine_01") - R.head("hips")
        self.hz = self.m["ankle_z"] + 0.42 * self.m["hind_len"] - self.m["hip_z"]
        self.feet = {}
        for s, sg in (("L", 1), ("R", -1)):
            ax = R.head(f"foot.{s}")
            self.feet[s] = (sg * self.m["hip_w"] * 0.85 - ax.x, -0.022 - ax.y + 0.006, 0.0, sg * -14.0, 0.0, 0.0)

    def rear(self, lean=12.0, curl=0.0, yaw=0.0, side=0.0, dy=0.0, dz=0.0, dx=0.0, head=-8.0, head_yaw=0.0, head_roll=0.0, tail=None, feet=None):
        R = self.R
        out = {"hips.loc": (dx, 0.006 + dy, self.hz + dz)}
        out["hips"] = _euler_to(self.hips_rest, _dir_up(lean - 10, yaw * 0.3, side * 0.5))
        for i, b in enumerate(("spine_01", "spine_02", "chest")):
            out["aim." + b] = _dir_up(lean + curl * (i + 1), yaw * (0.5 + 0.25 * i), side * (0.7 + 0.15 * i))
        out["aim.neck"] = _dir_up(lean + 22, yaw, side)
        hd = Vector(_dir_fwd(head, yaw + head_yaw))
        if head_roll:
            hd.x += math.sin(math.radians(head_roll)) * 0.25
        out["aim.head"] = tuple(hd.normalized())
        out.update(tail_aims(R, **(tail or {})))
        for s, sg in (("L", 1), ("R", -1)):
            f = tuple((feet or {}).get(s, (0, 0))) + (0.0,)
            fb = self.feet[s]
            out[f"foot.{s}"] = (fb[0], fb[1], fb[2] + f[2], fb[3], f[0], f[1])
            out[f"knee.{s}"] = (0.5 * sg, -1, 0.5)
        return out


def paws(R, R_tgt, L_tgt, hand_R=(-60, 0, 90), hand_L=(-60, 0, -90)):
    out = {}
    for s, t, hnd, sg in (("R", R_tgt, hand_R, -1), ("L", L_tgt, hand_L, 1)):
        w = Vector(t) + Vector((0, 0.002, 0.004))
        out[f"arm.{s}"] = tuple(w - R.head(f"hand.{s}"))
        out[f"hand.{s}"] = hnd
        out[f"elbow.{s}"] = (0.6 * sg, 0.3, -1.0)
    return out


def ears(c, keys):
    c.poses([(k[0], {"ear_01.L": (k[1][0], 0, -k[1][1]), "ear_01.R": (k[2][0], 0, k[2][1]), "ear_02.L": (k[1][0] * 0.6, 0, 0), "ear_02.R": (k[2][0] * 0.6, 0, 0)}, k[3] if len(k) > 3 else "auto") for k in keys])
    c.lags.update({"ear_01.L": 1.5, "ear_01.R": 2.5, "ear_02.L": 2.5, "ear_02.R": 3.5})


def twitch(c, frames, amt=0.9):
    keys = [(0, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)})]
    for f in frames:
        keys += [(f - 1, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)}), (f + 1, {"face.nose_twitch": amt, "nose": (8, 0, 0)}, FAST), (f + 3, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)})]
    c.poses(keys)


def blinks(c, frames):
    keys = [(0, {"face.blink_L": 0.0, "face.blink_R": 0.0})]
    for f in frames:
        keys += [(f - 1, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (f + 1, {"face.blink_L": 1.0, "face.blink_R": 1.0}, FAST), (f + 4, {"face.blink_L": 0.0, "face.blink_R": 0.0}, EASE)]
    c.poses(keys)


def setup(c, tool=None):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    c.extras["posture"] = "reared"
    if tool:
        c.tool_side, c.tool_name = "R", tool


def tool_clip(name, N, tool_keys, grips, body_keys, ear_keys, events, tool, loop=False, twitches=(), blink_at=(), extras=None):
    """the LEAD of a crew job: the tool channel follows tool_keys; both paws ride grips (dyn z values)
    of the moving tool (R on the first, L on the second, palms on the handle's sides)."""
    B = Body()
    R = B.R
    c = Clip(name, N, loop=loop)
    setup(c, tool)
    tc = Curve(tool_keys, N if loop else None)
    c.fn("tool", tc)
    gR, gL = grips
    fr = sorted({k[0] for k in tool_keys} | {0, N})
    c.poses([(f, paws(R, along(tc(f), gR, -0.006, -0.002), along(tc(f), gL, 0.006, -0.002), hand_R=(-40, 0, 70), hand_L=(-40, 0, -70))) for f in fr])
    c.poses([(0, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])
    c.poses([(f, B.rear(**kw)) + ((m,) if m else ()) for f, kw, m in body_keys])
    c.lags.update({"aim.head": 1.3, "aim.neck": 0.8})
    ears(c, ear_keys)
    twitch(c, twitches)
    blinks(c, blink_at)
    c.events += events
    c.extras["crew"] = dict(partnerAt=PARTNER_AT)
    if extras:
        c.extras.update(extras)
    return c


def partner_clip(name, N, body_keys, ear_keys, events=(), loop=False, twitches=(), blink_at=()):
    """a crew PARTNER: body rhythm only (the director IKs its paws onto its grip of the moving tool)"""
    B = Body()
    R = B.R
    c = Clip(name, N, loop=loop)
    setup(c)
    hold = paws(R, F(-0.008, 0.030, PAW_H), F(0.008, 0.030, PAW_H))
    c.poses([(0, hold), (0, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])
    c.poses([(f, B.rear(**kw)) + ((m,) if m else ()) for f, kw, m in body_keys])
    c.lags.update({"aim.head": 1.6, "aim.neck": 1.0})
    ears(c, ear_keys)
    twitch(c, twitches)
    blinks(c, blink_at)
    c.events += list(events)
    return c


N0 = dict(lean=12, head=-8)     # the reared neutral (start / end of every clip)
GRIP_PT = F(-0.006, 0.032, PAW_H)   # the lead's paws (right of centre, in front of the chest)


# ======================================================================================= score
def clip_score_lead():
    N = 90
    H = TOOL_HEAD
    top = Vector(F(math.sin(math.radians(H)) * SCORE_TOM, math.cos(math.radians(H)) * SCORE_TOM, TOM_H))

    def k(fr, dx, dz, pitch, mode=None):
        # blade pitched tip-down so the tip meets the tomato top; dx slides along the blade heading
        d = tdir(pitch, H)
        tip = top + Vector(F(math.sin(math.radians(H)) * dx, math.cos(math.radians(H)) * dx, dz))
        t = tool_pose(tip - d * KNIFE_TIP, pitch, H)
        return (fr, t) + ((mode,) if mode else ())

    tk = [k(0, -0.010, 0.020, 12), k(14, 0.004, 0.012, 16, EASE), k(20, 0.008, 0.003, 18), k(23, 0.008, -0.002, 20, HIT),
          k(33, -0.010, -0.002, 16), k(38, -0.012, 0.010, 12, EASE), k(48, 0.006, 0.006, 18, EASE), k(53, 0.006, -0.002, 20, HIT),
          k(63, -0.012, -0.002, 16), k(70, -0.012, 0.016, 12, EASE), k(90, -0.010, 0.020, 12, EASE)]
    body = [(0, N0, EASE), (14, dict(lean=26, curl=3, head=-22, dz=-0.004, yaw=8), EASE), (23, dict(lean=32, curl=4, head=-26, dz=-0.008, yaw=8), HIT),
            (33, dict(lean=24, curl=2, head=-24, dz=-0.004, yaw=4), None), (40, dict(lean=18, head=-14, yaw=0), EASE),
            (53, dict(lean=32, curl=4, head=-26, dz=-0.008, yaw=10), HIT), (63, dict(lean=24, curl=2, head=-24, dz=-0.004, yaw=6), None),
            (74, dict(lean=6, head=0, head_roll=10, dy=0.004, tail=dict(sway=0.2)), EASE), (82, dict(lean=8, head=-4, head_roll=-6), EASE), (90, N0, EASE)]
    ek = [(0, (0, 0), (0, 0)), (20, (14, 4), (14, 4)), (25, (4, 0), (4, 0)), (50, (14, 4), (14, 4)), (55, (4, 0), (4, 0)), (74, (20, -4), (16, -4), FAST), (90, (0, 0), (0, 0), EASE)]
    ev = [(23, "contact", {"stroke": 1}), (53, "contact", {"stroke": 2}), (56, "scored", {})]
    c = tool_clip("score_lead", N, tk, (KNIFE_GRIPS[0], KNIFE_GRIPS[1]), body, ek, ev, "knife", twitches=(10, 45, 76), blink_at=(40, 86),
                     extras=dict(station=dict(tomato=F(top.x, -top.y, 0), toolHeading=H)))
    c.extras["scene"] = [dict(kind="tomato", at=c.extras["station"]["tomato"], states=[[0, "whole"], [56 / FPS, "scored"]])]
    return c


def clip_score_partner():
    N = 90
    body = [(0, N0, EASE), (16, dict(lean=24, curl=2, head=-20, dz=-0.004, yaw=-8), EASE), (23, dict(lean=30, curl=3, head=-24, dz=-0.007, yaw=-8), HIT),
            (36, dict(lean=20, head=-16, yaw=-4), EASE), (53, dict(lean=30, curl=3, head=-24, dz=-0.007, yaw=-10), HIT), (66, dict(lean=18, head=-12), EASE),
            (76, dict(lean=6, head=2, head_roll=-10, dy=0.004, tail=dict(sway=-0.2)), EASE), (90, N0, EASE)]
    ek = [(0, (0, 0), (0, 0)), (22, (12, 2), (12, 2)), (76, (18, -4), (20, -4), FAST), (90, (0, 0), (0, 0), EASE)]
    return partner_clip("score_partner", N, body, ek, twitches=(12, 60, 80), blink_at=(44, 84))


# ======================================================================================= spider jobs
def _spider_basket_keys(frames):
    """frames: (fr, basket F-point, pitch, heading, roll[, mode]) -> tool keys (tool origin from basket)"""
    out = []
    for f in frames:
        fr, b, pitch, head, roll = f[:5]
        d = tdir(pitch, head)
        t = tool_pose(Vector(b) - d * SPIDER_BASKET, pitch, head, roll)
        out.append((fr, t) + tuple(f[5:]))
    return out


def _spider_grip_keys(frames):
    """frames: (fr, lead-paw F-point, pitch, heading, roll[, mode]) -> tool keys with grip_0 at the paws"""
    return [(f[0], from_grip(f[1], SPIDER_GRIPS[0], *f[2:5])) + tuple(f[5:]) for f in frames]


SCOOP_TOM = 0.215   # tomato distance (heading TOOL_HEAD) where the basket lands


def clip_scoop_lead():
    N = 72
    H = TOOL_HEAD
    b = lambda dist, z: F(math.sin(math.radians(H)) * dist, math.cos(math.radians(H)) * dist, z)
    keys = _spider_grip_keys([(0, GRIP_PT, 6, H, 0), (10, F(-0.006, 0.030, PAW_H + 0.006), 2, H, 0, EASE)])
    keys += _spider_basket_keys([(24, b(SCOOP_TOM - 0.020, 0.020), 26, H, 0), (28, b(SCOOP_TOM - 0.016, 0.013), 27, H, 0, HIT),
                                 (36, b(SCOOP_TOM, 0.012), 24, H, 0, FAST), (44, b(SCOOP_TOM + 0.002, 0.016), 18, H, 0, EASE)])
    keys += _spider_grip_keys([(58, F(-0.006, 0.032, PAW_H + 0.004), 8, H, 0), (72, GRIP_PT, 6, H, 0, EASE)])
    body = [(0, N0, EASE), (10, dict(lean=8, head=-12, dy=0.003), EASE), (26, dict(lean=34, curl=4, head=-26, dz=-0.008), EASE), (28, dict(lean=36, curl=4, head=-26, dz=-0.010), HIT),
            (36, dict(lean=38, curl=4, head=-24, dz=-0.010, yaw=4), FAST), (44, dict(lean=30, curl=3, head=-20, dz=-0.012), EASE),
            (56, dict(lean=2, curl=-3, head=-4, dy=0.006, tail=dict(lift=0.2)), FAST), (64, dict(lean=8, head=-8, dy=0.003), EASE), (72, N0, EASE)]
    ek = [(0, (0, 0), (0, 0)), (26, (14, 4), (14, 4)), (40, (8, 0), (8, 0)), (56, (-12, 8), (-12, 8), FAST), (72, (0, 0), (0, 0), EASE)]
    c = tool_clip("scoop_lead", N, keys, (SPIDER_GRIPS[0], SPIDER_GRIPS[1]), body, ek, [(28, "contact", {}), (36, "scoop", {})], "spider", twitches=(6, 46), blink_at=(50,),
                     extras=dict(station=dict(tomato=b(SCOOP_TOM, 0), basketSlot=SPIDER_SLOT)))
    c.extras["scene"] = [dict(kind="tomato", at=c.extras["station"]["tomato"], states=[[0, "scored"]], path=[[36 / FPS, 99, "tool", SPIDER_SLOT]])]
    return c


def clip_scoop_partner():
    N = 72
    body = [(0, N0, EASE), (26, dict(lean=32, curl=3, head=-24, dz=-0.008, yaw=-6), EASE), (34, dict(lean=40, curl=4, head=-20, dz=-0.010, yaw=-10), FAST),
            (44, dict(lean=28, curl=2, head=-18, dz=-0.012), EASE), (56, dict(lean=2, curl=-3, head=-2, dy=0.006, tail=dict(lift=0.2)), FAST), (72, N0, EASE)]
    return partner_clip("scoop_partner", N, body, [(0, (0, 0), (0, 0)), (34, (16, 4), (16, 4), FAST), (56, (-10, 6), (-10, 6), FAST), (72, (0, 0), (0, 0), EASE)], twitches=(30,), blink_at=(60,))


POT_D = 0.175            # pot centre from the lead (on the blanch step), heading TOOL_HEAD


def clip_dip_lead():
    N = 180
    H = TOOL_HEAD
    water = POT_WATER - STEP_H
    rim = POT_HT - STEP_H
    G = lambda fr, z, pitch, mode=None, dx=0.0: (fr, F(-0.006 + dx, 0.030, z), pitch, H, 0) + ((mode,) if mode else ())
    keys = _spider_grip_keys([G(0, PAW_H + 0.004, -6), G(10, PAW_H + 0.010, -10, EASE), G(22, PAW_H + 0.006, 18), G(30, PAW_H + 0.004, 34),
                              G(34, PAW_H + 0.004, 38, FAST), G(42, PAW_H + 0.008, 42, EASE), G(48, PAW_H + 0.012, 38, FAST),   # flinch: jerks back
                              G(60, PAW_H + 0.008, 42, EASE), G(76, PAW_H + 0.009, 41, None, 0.004), G(92, PAW_H + 0.008, 43, None, -0.003),
                              G(108, PAW_H + 0.012, 37, FAST), G(118, PAW_H + 0.008, 42, EASE), G(132, PAW_H + 0.006, 44, EASE),
                              G(140, PAW_H + 0.004, 45, EASE), G(150, PAW_H + 0.010, 26, FAST), G(158, PAW_H + 0.012, 4), G(162, PAW_H + 0.016, 0, FAST),
                              G(166, PAW_H + 0.011, 4), G(169, PAW_H + 0.015, 0, FAST), G(180, PAW_H + 0.004, -6, EASE)])
    body = [(0, N0, EASE), (10, dict(lean=6, head=-6, dy=0.003), EASE), (30, dict(lean=26, curl=3, head=-24, dz=-0.004), EASE),
            (40, dict(lean=22, head=-18), None), (48, dict(lean=-6, curl=-4, head=12, head_yaw=-30, yaw=-10, dy=0.008, tail=dict(lift=0.3, sway=-0.3)), FAST),   # steam! recoil
            (60, dict(lean=0, curl=-2, head=4, head_yaw=-20, yaw=-6, dy=0.006), EASE), (76, dict(lean=6, head=-4, head_yaw=-10, side=6, dy=0.004, tail=dict(sway=0.3)), EASE),
            (92, dict(lean=10, head=-14, head_yaw=4, side=-6, dy=0.003, tail=dict(sway=-0.3)), EASE),
            (108, dict(lean=-8, curl=-4, head=14, head_yaw=-34, yaw=-12, dy=0.009, tail=dict(lift=0.35)), FAST),   # flinch 2
            (120, dict(lean=2, head=0, head_yaw=-16, dy=0.005), EASE), (140, dict(lean=26, curl=3, head=-22, dz=-0.008), EASE),
            (150, dict(lean=-4, curl=-3, head=4, dy=0.008, tail=dict(lift=0.25)), FAST), (162, dict(lean=4, head=-6, dy=0.004), EASE), (180, N0, EASE)]
    ek = [(0, (0, 0), (0, 0)), (30, (14, 4), (14, 4)), (48, (-30, 14), (-30, 14), FAST), (70, (-12, 6), (-12, 6), EASE), (100, (-6, 2), (-6, 2)),
          (108, (-30, 14), (-30, 14), FAST), (126, (-10, 4), (-10, 4), EASE), (162, (12, 0), (10, 0)), (180, (0, 0), (0, 0), EASE)]
    ev = [(34, "lower", {}), (48, "flinch", {}), (108, "flinch", {}), (148, "lift", {}), (162, "drip", {}), (169, "drip", {})]
    c = tool_clip("dip_lead", N, keys, (SPIDER_GRIPS[0], SPIDER_GRIPS[1]), body, ek, ev, "spider", twitches=(14, 26, 62, 130, 174), blink_at=(48, 108, 176),
                  extras=dict(station=dict(stepH=STEP_H, potDist=POT_D, potHeading=H, basketSlot=SPIDER_SLOT)))
    c.poses([(0, {"face.blink_L": 0.0}), (46, {"face.blink_L": 0.0}), (49, {"face.blink_L": 0.85, "face.blink_R": 0.85}, FAST), (70, {"face.blink_L": 0.4, "face.blink_R": 0.4}), (140, {"face.blink_L": 0.0, "face.blink_R": 0.0})])
    h = math.radians(TOOL_HEAD)
    c.extras["scene"] = [dict(kind="pot", at=F(math.sin(h) * POT_D, math.cos(h) * POT_D, -STEP_H), r=POT_R, h=POT_HT, water=POT_WATER),
                         dict(kind="can", at=(0, 0.004, -STEP_H), r=0.042, h=STEP_H), dict(kind="tomato", at=(0, 0, 0), states=[[0, "scored"], [148 / FPS, "blanched"]], path=[[0, 99, "tool", SPIDER_SLOT]])]
    c.extras.update(ground=-STEP_H, feet=0.0, zoom=1.1, focus=F(0.03, 0.08, 0.04))
    return c


def clip_dip_partner():
    N = 180
    body = [(0, N0, EASE), (30, dict(lean=24, curl=2, head=-20, dz=-0.004, yaw=-6), EASE), (48, dict(lean=-4, curl=-4, head=10, head_yaw=30, yaw=10, dy=0.008, tail=dict(lift=0.3, sway=0.3)), FAST),
            (64, dict(lean=2, head=2, head_yaw=18, dy=0.005), EASE), (90, dict(lean=8, head=-10, side=-4, dy=0.003), EASE),
            (108, dict(lean=-6, curl=-4, head=12, head_yaw=34, yaw=12, dy=0.009, tail=dict(lift=0.35)), FAST), (124, dict(lean=4, head=0, head_yaw=12, dy=0.004), EASE),
            (140, dict(lean=24, curl=2, head=-20, dz=-0.007), EASE), (150, dict(lean=-2, curl=-3, head=4, dy=0.007, tail=dict(lift=0.25)), FAST), (180, N0, EASE)]
    ek = [(0, (0, 0), (0, 0)), (48, (-30, 14), (-30, 14), FAST), (80, (-8, 4), (-8, 4)), (108, (-30, 14), (-30, 14), FAST), (130, (-8, 2), (-8, 2)), (180, (0, 0), (0, 0), EASE)]
    return partner_clip("dip_partner", N, body, ek, twitches=(20, 70, 134), blink_at=(48, 108, 170))


ICE_D = 0.165


def clip_ice_lead():
    N = 120
    H = TOOL_HEAD
    G = lambda fr, z, pitch, head=H, roll=0.0, mode=None, dx=0.0: (fr, F(-0.006 + dx, 0.030, z), pitch, head, roll) + ((mode,) if mode else ())
    keys = _spider_grip_keys([G(0, PAW_H + 0.004, -6), G(8, PAW_H + 0.008, -8, mode=EASE), G(20, PAW_H + 0.006, 18), G(26, PAW_H + 0.004, 24, mode=FAST),
                              G(32, PAW_H + 0.004, 26, mode=EASE), G(35, PAW_H + 0.004, 26, H + 4), G(38, PAW_H + 0.004, 26, H - 4), G(41, PAW_H + 0.004, 26, H + 3),
                              G(44, PAW_H + 0.004, 26, H - 3), G(52, PAW_H + 0.004, 26, mode=EASE), G(60, PAW_H + 0.002, 28, mode=EASE), G(68, PAW_H + 0.010, 8, mode=FAST),
                              G(80, PAW_H + 0.006, 10, H + 40), G(88, PAW_H + 0.002, 14, H + 55, 0), G(94, PAW_H, 16, H + 55, 70, FAST), G(98, PAW_H + 0.004, 14, H + 55, 60),
                              G(101, PAW_H, 16, H + 55, 66, HIT), G(110, PAW_H + 0.006, 8, H + 20, 0, EASE), G(120, PAW_H + 0.004, -6, mode=EASE)])
    body = [(0, N0, EASE), (8, dict(lean=8, head=-8, dy=0.003), EASE), (26, dict(lean=24, curl=3, head=-22, dz=-0.004), FAST),
            (34, dict(lean=20, curl=6, head=-16, dz=-0.006, side=4, tail=dict(curl=0.4)), FAST), (36, dict(lean=20, curl=6, head=-14, dz=-0.006, side=-4), None),   # brr: shiver
            (38, dict(lean=20, curl=6, head=-16, dz=-0.006, side=4), None), (40, dict(lean=20, curl=6, head=-14, dz=-0.006, side=-4), None), (42, dict(lean=20, curl=6, head=-16, dz=-0.006, side=3), None),
            (48, dict(lean=18, curl=4, head=-14, dz=-0.005), EASE), (60, dict(lean=26, curl=3, head=-22, dz=-0.008), EASE), (68, dict(lean=0, curl=-3, head=-4, dy=0.006), FAST),
            (86, dict(lean=14, yaw=24, head=-12, head_yaw=10, tail=dict(sway=-0.3)), EASE), (94, dict(lean=18, yaw=26, head=-18, head_yaw=12, dz=-0.004), FAST),
            (104, dict(lean=14, yaw=22, head=-20, head_yaw=14), EASE), (120, N0, EASE)]
    ek = [(0, (0, 0), (0, 0)), (34, (-24, 12), (-24, 12), FAST), (50, (-8, 4), (-8, 4), EASE), (68, (10, 0), (10, 0)), (94, (16, -2), (18, -2), FAST), (120, (0, 0), (0, 0), EASE)]
    c = tool_clip("ice_lead", N, keys, (SPIDER_GRIPS[0], SPIDER_GRIPS[1]), body, ek, [(26, "lower", {}), (66, "lift", {}), (94, "release", {}), (101, "contact", {})], "spider",
                  twitches=(10, 56, 106), blink_at=(76, 114))
    tc = Curve(keys, None)
    b94 = along(tc(94), SPIDER_SLOT[1], 0, SPIDER_SLOT[2])
    tip = Vector(b94)
    tip.z = 0.0
    c.events = [e if e[1] != "release" else (94, "release", {"at": _gl(b94)}) for e in c.events]
    c.extras["station"] = dict(bowlDist=ICE_D, bowlHeading=H, tipAt=tuple(round(v, 4) for v in tip), basketSlot=SPIDER_SLOT)
    h = math.radians(TOOL_HEAD)
    st = c.extras["station"]
    c.extras["scene"] = [dict(kind="bowl", at=F(math.sin(h) * ICE_D, math.cos(h) * ICE_D, 0), r=ICE_R, h=ICE_RIM, water=ICE_WATER),
                         dict(kind="tomato", at=st["tipAt"], states=[[0, "blanched"]], path=[[0, 94 / FPS, "tool", SPIDER_SLOT], [94 / FPS, 100 / FPS, "fly", tuple(b94), st["tipAt"], 0.02]])]
    c.extras.update(zoom=1.0, focus=F(0.06, 0.08, 0.04))
    return c


def clip_ice_partner():
    N = 120
    body = [(0, N0, EASE), (26, dict(lean=22, curl=2, head=-20, dz=-0.004, yaw=-4), FAST), (34, dict(lean=18, curl=6, head=-14, dz=-0.006, side=-4, tail=dict(curl=0.4)), FAST),
            (37, dict(lean=18, curl=6, head=-12, dz=-0.006, side=4), None), (40, dict(lean=18, curl=6, head=-14, dz=-0.006, side=-4), None), (43, dict(lean=18, curl=6, head=-12, dz=-0.006, side=3), None),
            (52, dict(lean=16, head=-12), EASE), (68, dict(lean=0, curl=-3, head=-4, dy=0.006), FAST), (90, dict(lean=14, yaw=20, head=-14), EASE), (120, N0, EASE)]
    ek = [(0, (0, 0), (0, 0)), (34, (-24, 12), (-24, 12), FAST), (50, (-8, 4), (-8, 4), EASE), (94, (14, 0), (14, 0)), (120, (0, 0), (0, 0), EASE)]
    return partner_clip("ice_partner", N, body, ek, twitches=(12, 60, 100), blink_at=(80,))


# ======================================================================================= peel
PEEL_TOM = 0.060   # tomato centre ahead of the rat


def clip_peel_tug():
    B = Body()
    R = B.R
    N = 84
    c = Clip("peel_tug", N, loop=False)
    setup(c)
    top = Vector(F(0.0, PEEL_TOM - 0.012, TOM_H - 0.004))
    grab = paws(R, top + Vector((-0.004, 0, 0.002)), top + Vector((0.004, 0, 0.002)), hand_R=(-80, 0, 60), hand_L=(-80, 0, -60))
    pull = lambda back, up: paws(R, Vector(F(-0.004, 0.030 - back, PAW_H - 0.010 + up)), Vector(F(0.004, 0.030 - back, PAW_H - 0.010 + up)), hand_R=(-40, 0, 70), hand_L=(-40, 0, -70))
    rest = paws(R, F(-0.008, 0.030, PAW_H), F(0.008, 0.030, PAW_H))
    c.poses([(0, rest, EASE), (12, grab, EASE), (18, grab), (26, pull(0.006, 0.0), EASE), (30, pull(0.002, -0.002), FAST), (38, pull(0.010, 0.002), EASE),
             (42, pull(0.006, 0.0), FAST), (46, pull(0.020, 0.010), FAST), (54, pull(0.024, 0.016), EASE), (66, pull(0.010, 0.006), EASE), (84, rest, EASE)])
    c.poses([(0, {"curl.L": (30, 35, 40, 45), "curl.R": (30, 35, 40, 45)}), (14, {"curl.L": (10, 10, 15, 20), "curl.R": (10, 10, 15, 20)}), (18, {"curl.L": (70, 75, 80, 85), "curl.R": (70, 75, 80, 85)}, FAST), (84, {"curl.L": (55, 60, 65, 70), "curl.R": (55, 60, 65, 70)})])
    P = lambda **k: B.rear(**k)
    c.poses([(0, P(**N0), EASE), (12, P(lean=40, curl=4, head=-30, dz=-0.008, dy=-0.004), EASE), (18, P(lean=42, curl=4, head=-30, dz=-0.009, dy=-0.004), None),
             (26, P(lean=4, curl=-4, head=-10, dy=0.008, dz=-0.004, tail=dict(lift=0.2), feet={"L": (0, 8), "R": (0, 8)}), EASE),   # heave back
             (30, P(lean=14, curl=0, head=-16, dy=0.004, dz=-0.006), FAST), (38, P(lean=0, curl=-5, head=-6, dy=0.010, dz=-0.004, tail=dict(lift=0.3))), (42, P(lean=10, head=-14, dy=0.006, dz=-0.006), FAST),
             (46, P(lean=-18, curl=-6, head=10, dy=0.016, dz=-0.010, tail=dict(lift=0.5, curl=0.4), feet={"L": (-16, 10), "R": (-16, 10)}), FAST),   # it tears free: tumbles back
             (54, P(lean=-14, curl=-5, head=6, head_roll=12, dy=0.014, dz=-0.012, tail=dict(sway=0.4)), EASE), (66, P(lean=6, head=-4, dy=0.004), EASE), (84, P(**N0), EASE)])
    c.lags.update({"aim.head": 1.5, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (12, (14, 4), (14, 4)), (26, (-12, 8), (-12, 8)), (46, (24, -6), (24, -6), FAST), (60, (8, 0), (4, 0)), (84, (0, 0), (0, 0), EASE)])
    twitch(c, [8, 52, 70])
    blinks(c, [46, 76])
    c.poses([(0, {"face.mouth_open": 0.0}), (24, {"face.mouth_open": 0.4}), (44, {"face.mouth_open": 0.1}), (48, {"face.mouth_open": 0.5}, FAST), (60, {"face.mouth_open": 0.0}, EASE)])
    c.events += [(18, "grab", {"hands": "LR"}), (46, "peel", {}), (54, "release", {"at": _gl(F(0.0, 0.006, PAW_H + 0.006))})]
    c.extras["station"] = dict(tomato=F(0, PEEL_TOM, 0))
    return c


# ======================================================================================= wedge
WEDGE_TOM = 0.092   # tomato on the board: distance along the knife heading (handle stays at reared paw height)


def clip_wedge_lead():
    N = 150
    H = TOOL_HEAD
    on_board = lambda dist: Vector(F(math.sin(math.radians(H)) * dist, math.cos(math.radians(H)) * dist, BOARD_T))

    def rock(fr, heel_up, push=0.0, mode=None):
        """tip stays on the board just past the tomato; the heel lifts by `heel_up` deg"""
        tip = on_board(WEDGE_TOM + 0.030 + push)
        p = heel_up                      # + = tip down (grip -> tip points down to the board)
        d = tdir(p, H)
        up = Vector((0, 0, 1))
        up = (up - d * up.dot(d)).normalized()
        o = tip - d * KNIFE_TIP + up * KNIFE_EDGE
        return (fr, tool_pose(o, p, H)) + ((mode,) if mode else ())

    def flat(fr, dx, mode=None):
        """blade laid flat on the board (roll 90), handle still in the paws, swept sideways by dx"""
        p = 14
        d = tdir(p, H)
        mid = on_board(WEDGE_TOM) + Vector((dx, 0, 0.006))     # the blade's middle skims the board
        return (fr, tool_pose(mid - d * 0.045, p, H + dx * 300, 90)) + ((mode,) if mode else ())

    tk = [rock(0, 20), rock(10, 26, mode=EASE)]
    contacts = []
    f = 18
    for i in range(3):
        tk += [rock(f, 4, mode=HIT), rock(f + 6, 0, 0.003), rock(f + 12, 10, mode=EASE), rock(f + 18, 0, 0.004, FAST), rock(f + 24, 18 + 5 * (i == 1), mode=EASE)]
        contacts.append(f)
        f += 30
    tk += [flat(112, -0.020, EASE), flat(118, -0.016, HIT), flat(130, 0.030, EASE), rock(140, 18, mode=EASE), rock(150, 20, mode=EASE)]
    body = [(0, N0, EASE), (10, dict(lean=4, curl=-3, head=-4, dy=0.004, tail=dict(lift=0.2)), EASE)]
    f = 18
    for i in range(3):
        body += [(f, dict(lean=34, curl=4, head=-24, dz=-0.010, yaw=6), HIT), (f + 6, dict(lean=30, curl=3, head=-22, dz=-0.008, yaw=6), EASE),
                 (f + 12, dict(lean=18, head=-16, dz=-0.004, yaw=2), EASE), (f + 18, dict(lean=32, curl=4, head=-24, dz=-0.009, yaw=6), FAST), (f + 24, dict(lean=6, curl=-2, head=-8, dy=0.004), EASE)]
        f += 30
    body += [(118, dict(lean=30, yaw=-14, side=-6, head=-18, dz=-0.008), HIT), (130, dict(lean=32, yaw=16, side=6, head=-20, dz=-0.008, tail=dict(sway=0.3)), EASE),
             (140, dict(lean=8, head=-4, head_roll=8), EASE), (150, N0, EASE)]
    ek = [(0, (0, 0), (0, 0))] + [(c0 + d, a, a) for c0 in contacts for d, a in ((0, (20, -4)), (8, (4, 0)))] + [(130, (10, 0), (10, 0)), (150, (0, 0), (0, 0), EASE)]
    ev = [(fc, "contact", {}) for fc in contacts] + [(fc, f"cut{i + 1}", {}) for i, fc in enumerate(contacts)] + [(124, "slide", {})]
    c = tool_clip("wedge_lead", N, tk, (KNIFE_GRIPS[0], KNIFE_GRIPS[1]), body, ek, sorted(ev, key=lambda e: e[0]), "knife", twitches=(6, 44, 104, 136), blink_at=(30, 90, 144),
                     extras=dict(station=dict(tomato=tuple(on_board(WEDGE_TOM)), board=BOARD_T, slideTo=tuple(on_board(WEDGE_TOM) + Vector((0.050, 0, 0))))))
    st = c.extras["station"]
    c.extras["scene"] = [dict(kind="board", at=(st["tomato"][0], st["tomato"][1] - 0.06, 0)),
                         dict(kind="tomato", at=st["tomato"], states=[[0, "peeled"], [78 / FPS, "wedges"]], path=[[124 / FPS, 132 / FPS, "fly", st["tomato"], st["slideTo"], 0.0], [132 / FPS, 99, "at", st["slideTo"]]])]
    return c


def clip_wedge_rock():
    N = 150
    body = [(0, N0, EASE), (10, dict(lean=6, head=-6, dy=0.003), EASE)]
    f = 18
    for i in range(3):
        body += [(f - 3, dict(lean=4, curl=-3, head=-2, dy=0.004, feet={"L": (8, 0), "R": (8, 0)}), EASE), (f, dict(lean=40, curl=5, head=-26, dz=-0.012, yaw=-6), HIT),   # leans its weight onto the spine
                 (f + 8, dict(lean=30, curl=3, head=-20, dz=-0.008), EASE), (f + 18, dict(lean=38, curl=4, head=-24, dz=-0.011), FAST), (f + 24, dict(lean=8, head=-8, dy=0.003), EASE)]
        f += 30
    body += [(118, dict(lean=30, yaw=-14, head=-18, dz=-0.008), HIT), (130, dict(lean=32, yaw=16, head=-20, dz=-0.008), EASE), (150, N0, EASE)]
    ek = [(0, (0, 0), (0, 0)), (18, (18, -4), (18, -4), FAST), (48, (18, -4), (18, -4), FAST), (78, (18, -4), (18, -4), FAST), (100, (4, 0), (4, 0)), (150, (0, 0), (0, 0), EASE)]
    return partner_clip("wedge_rock", N, body, ek, twitches=(8, 60, 110), blink_at=(34, 94, 146))


CLIPS = [clip_score_lead, clip_score_partner, clip_scoop_lead, clip_scoop_partner, clip_dip_lead, clip_dip_partner,
         clip_ice_lead, clip_ice_partner, clip_peel_tug, clip_wedge_lead, clip_wedge_rock]
