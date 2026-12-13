"""Wok unit clips, §20b quadruped rats (animation track; SPEC §16, §18, §20b). Owner: claude/kitchen-animation-wok.

Reared work clips on rat v2 (character contract v0.3). The clips start and end near the neutral reared
pose, keep the hind feet planted (except hops), and put the action in the haunches, spine, both front
paws together, head, ears and tail. Cooperative tools are crews: the LEAD clip carries the tool frame,
and the PARTNER clip is body rhythm only (the director IKs the partner's paws to socket_grip_<g>).

CONTACT BY CONSTRUCTION. A v2 front leg reaches only ~3 cm, so props can't be keyed freely. For every
frame each clip (1) solves its body pose, (2) clamps each paw's wanted contact to the real reach from its
shoulder (REACH_K x the measured front leg), and (3) builds the tool from where the paws actually are:
- spoon: through the paws, pitched so the bowl meets the wok surface (`spoon_from_paws`)
- small dish or plate: held by its near rim between the paws (`vessel_frame`)
- egg bowl (r 0.07, too big to lift): its foot rests on the wok rim and the crew tips it about that
  contact, paws on its near wall (`bowl_on_rim`)
Run the audit (paw reach shortfall, spoon/vessel vs wok, tool vs head/snout) with
    blender -b --factory-startup -P tools/blender/anim_clips_wok.py -- --audit [--rig assets/build/ext/rat_v2.glb] [--only a,b]

Station (Blender armature axes of the rat's root: -Y forward, +X the rat's left, +Z up): chef and taster
stand side by side on the crate (wok.json places wok_crate / crate_taster), each WOK from the wok centre;
the rim is RIM above the crate top and its near edge ~0.05 ahead, just past where the reared paws reach
with a 40-50 deg lean. Wok surface after props_cook.build_wok.

Clips:
  chef      wok_stir / wok_fold (crew leads, loops), slide_out (crew lead), wok_oil (ramekin), wok_sniff,
            wok_hold (loop idle, paws on the rim), pour (crew lead, egg bowl on the rim), chef_react
  partners  wok_stir_partner, wok_fold_partner, slide_out_partner, pour_help, taste_partner
  taster    taste_lead (lifts the spoon's bowl end to his own mouth), wok_tip (taps the whites out),
            plate_tip (+ plate_tip_partner), plate_catch (+ plate_catch_partner, on the counter)
  seasoner  pinch_take_cellar, pinch_take_jar, wok_pinch
"""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import anim_lib as L
from anim_lib import Clip, Curve
from anim_common import FAST, EASE, HIT
from anim_body import Body, paws, ears, twitch, setup, Q_tool, PAW_PROP

# ------------------------------------------------------------------ station + props (named, §21)
WOK = 0.176            # rat root -> wok centre (both crate spots; 1.2 cm in from the v1 0.188 so the 3.4 cm reach meets the near rim)
CRATE_RAISE = 0.025    # requested: stand_chef top = rim - 0.045 for the v2 reared rat (paws ~0.085), i.e. 2.5 cm
                       # higher than the v1 crate (rim - 0.070). The places follow socket_stand_top.
WOK_Y = -0.007 - CRATE_RAISE   # wok origin below the crate top
WOK_R, WOK_DEPTH, WOK_FB, WOK_T = 0.14, 0.075, 0.055, 0.0018
RIM = WOK_Y + WOK_DEPTH + 0.0008
RIM_F = WOK - WOK_R
PARTNER_AT = (0.070, 0.0)   # taster in the chef's root space (left, forward)
SPOON_BOWL = 0.110     # dyn_spoon grip -> socket_bowl
SPOON_BACK = 0.036     # handle behind the grip
SPOON_PAW = 0.006      # paws this far toward the butt from the grip origin
BOWL_CLEAR = 0.011
DISH_R, DISH_H = 0.03, 0.0285      # 'dish' stand-in
EGG_BOWL_R, EGG_BOWL_H, EGG_BOWL_FOOT = 0.0705, 0.062, 0.034
PLATE_R, PLATE_H = 0.06, 0.008
REACH_K = 0.95         # usable fraction of the measured front leg (upper_arm head -> wrist)
FEET_BACK = 0.008      # tuck the reared hind feet this much further under the pelvis


def R3(f, l=0.0, z=0.0):
    return Vector((l, -f, z))


def wok_z(f, l=0.0, wok=WOK):
    d = math.hypot(wok - f, l) + 0.0022
    s = max(0.0, (d - WOK_FB) / (WOK_R - WOK_FB))
    return WOK_Y + WOK_T + WOK_DEPTH * min(s, 1.05) ** 1.7


def wok_extras(c, wok=WOK):
    c.extras["wok"] = dict(center=[wok, 0.0], y=WOK_Y, r=WOK_R, depth=WOK_DEPTH, rim=RIM, flat=WOK_FB)


# ------------------------------------------------------------------ body + reach
class Rig:
    """Body posture builder plus a per-frame FK solve (cached) for reach-clamped contacts."""

    def __init__(self):
        self.B = Body()
        self.R = self.B.R
        R = self.R
        self.reach = REACH_K * ((R.head("forearm.L") - R.head("upper_arm.L")).length + (R.head("hand.L") - R.head("forearm.L")).length)
        self._cache = {}

    def rear(self, **k):
        out = self.B.rear(**k)
        for s in ("L", "R"):
            f = list(out[f"foot.{s}"])
            f[1] += FEET_BACK
            out[f"foot.{s}"] = tuple(f)
        return out

    def solve(self, body, key):
        if key in self._cache:
            return self._cache[key]
        c = Clip("_tmp", 2)
        setup(c, "reared")
        c.poses([(0, body)])
        p = L.solve_frame(c, self.R, 0)
        Dc, P = p.fk()
        out = dict(P=P, Dc=Dc, pose=p)
        self._cache[key] = out
        return out

    def clamp(self, P, side, want):
        """wanted palm contact -> reachable palm contact (wrist kept within reach of the shoulder)"""
        sh = P[f"upper_arm.{side}"]
        w = Vector(want) + Vector((0, 0.002, PAW_PROP))
        v = w - sh
        if v.length > self.reach:
            w = sh + v.normalized() * self.reach
        return w - Vector((0, 0.002, PAW_PROP))


def wrist_target(R, side, contact):
    return tuple(Vector(contact) + Vector((0, 0.002, PAW_PROP)) - R.head(f"hand.{side}"))


def spoon_from_paws(M, toward, wok=WOK, clear=BOWL_CLEAR, lift=0.0, hint=(0, 0, 1)):
    """spoon through the paw midpoint M, aimed at `toward`, re-pitched so the bowl meets the wok surface"""
    T = Vector(toward)
    for _ in range(6):
        d = (T - M).normalized()
        B = M + d * (SPOON_BOWL + SPOON_PAW)
        surf = wok_z(-B.y, B.x, wok) + clear + lift
        T.z -= (B.z - surf)
    d = (T - M).normalized()
    origin = M + d * SPOON_PAW
    F = L.frame_from(d, Vector(hint))
    F0 = L.frame_from(Vector((0, -1, 0)), Vector((0, 0, 1)))
    q = (F @ F0.transposed()).to_quaternion()
    return tuple(origin) + tuple(math.degrees(a) for a in q.to_euler("XYZ"))


def _vtuple(base, up, front):
    F = L.frame_from(up, front)
    F0 = L.frame_from(Vector((0, -1, 0)), Vector((0, 0, 1)))
    q = (F @ F0.transposed()).to_quaternion()
    return tuple(base) + tuple(math.degrees(a) for a in q.to_euler("XYZ"))


def vessel_axes(tilt, yaw=0.0):
    q = L.E(0, 0, yaw) @ L.E(tilt, 0, 0)
    return q @ Vector((0, 0, 1)), q @ Vector((0, -1, 0))


def vessel_frame(back, tilt, yaw, R_, H_):
    """held by its NEAR rim at `back` (between the paws), reaching out and tipping `tilt` deg forward about it"""
    up, front = vessel_axes(tilt, yaw)
    return _vtuple(Vector(back) - up * H_ + front * R_, up, front)


def vessel_point(t, local):
    q = L.E(*t[3:6]) @ L.TOOL_F0
    return Vector(t[:3]) + q @ Vector(local)


def bowl_on_rim(tilt, l=0.0):
    """egg bowl whose foot rests on the wok's near rim, tipped `tilt` deg toward the wok about that contact"""
    up, front = vessel_axes(tilt)
    W = R3(RIM_F + 0.004, l, RIM + 0.002)
    base = W + front * EGG_BOWL_FOOT
    return _vtuple(base, up, front), base, up, front


def bowl_wall(base, up, front, h, lat=0.0):
    """outer wall point of the egg bowl on its near side at height h above the base (lat: arc length, + = the rat's right)"""
    r = EGG_BOWL_FOOT + (EGG_BOWL_R - EGG_BOWL_FOOT) * min(1.0, h / EGG_BOWL_H) ** 0.6 + 0.003
    side = front.cross(up).normalized()
    a = lat / max(r, 1e-6)
    return base + up * h - front * r * math.cos(a) + side * r * math.sin(a)



def holder_local(t6, w):
    """root-space point -> the held object's holder-local coordinates (what the director's crew gripLocal wants)"""
    q = L.E(*t6[3:6]) @ L.TOOL_F0
    return q.inverted() @ (Vector(w) - Vector(t6[:3]))


def crew_grips(c, w, kind, R_=None, H_=None, step=4):
    """meta.crew.gripLocal for the partner: the lead's paw spots mirrored across the gap between the two rats,
    put back on the tool (rim points for vessels, handle points for the spoon). Exact in tool space because
    those spots are fixed on the object."""
    px = c.extras["crew"]["partnerAt"][0]
    frames = range(0, c.length + 1, step)
    mir = lambda v: Vector((px - v.x, v.y, v.z))
    if kind == "vessel":
        d = w.at(frames[len(frames) // 2])
        t6 = d["tool"]
        out = []
        for lead_paw in (d["cR"], d["cL"]):   # partner L mirrors lead R and vice versa
            m = mir(lead_paw)
            rp = rim_point_x(t6, R_, H_, m.x) + Vector((0, 0, 0.002))
            out.append([round(x, 4) for x in holder_local(t6, rp)])
        c.extras["crew"]["gripLocal"] = [out]
        return
    # spoon: the handle parameter (metres from the grip origin toward the bowl, negative = toward the butt)
    acc = []
    for f in frames:
        d = w.at(f)
        t6 = d["tool"]
        o = Vector(t6[:3])
        ax = (L.E(*t6[3:6]) @ Vector((0, -1, 0))).normalized()
        m = mir((d["cL"] + d["cR"]) * 0.5)
        acc.append(max(-SPOON_BACK + 0.006, min(SPOON_BOWL - 0.03, (m - o).dot(ax))))
    sp = sum(acc) / len(acc)
    out = []
    for k in (0.007, -0.007):
        loc = L.TOOL_F0.inverted() @ Vector((0, -(sp + k), 0))
        out.append([round(x, 4) for x in loc])
    c.extras["crew"]["gripLocal"] = [out]


# ------------------------------------------------------------------ clip assembly
class Work:
    """Per-frame evaluation: body(fr) -> dict; want(fr, P) -> (contact_L, contact_R); tool(fr, cL, cR, P) -> tuple"""

    def __init__(self, rig, body, want=None, tool=None):
        self.rig, self.body, self.want, self.tool = rig, body, want, tool
        self.memo = {}

    def at(self, fr):
        k = round(fr, 3)
        if k in self.memo:
            return self.memo[k]
        bd = self.body(fr)
        out = dict(body=bd)
        if self.want:
            S = self.rig.solve(bd, (id(self), k))
            P = S["P"]
            wL, wR = self.want(fr, P)
            cL, cR = self.rig.clamp(P, "L", wL), self.rig.clamp(P, "R", wR)
            out.update(cL=cL, cR=cR, short=max((cL - Vector(wL)).length, (cR - Vector(wR)).length))
            if self.tool:
                out["tool"] = self.tool(fr, cL, cR, P)
        self.memo[k] = out
        return out

    def install(self, c):
        for k in self.body(0):
            c.fn(k, (lambda fr, k=k: self.at(fr)["body"][k]))
        if self.want:
            R = self.rig.R
            c.fn("arm.L", lambda fr: wrist_target(R, "L", self.at(fr)["cL"]))
            c.fn("arm.R", lambda fr: wrist_target(R, "R", self.at(fr)["cR"]))
        if self.tool:
            c.fn("tool", lambda fr: self.at(fr)["tool"])
        WORK[c.name] = self  # audit hook


WORK = {}


def held_paws(c, hR=(-30, 0, 70), hL=(-30, 0, -70)):
    c.poses([(0, {"hand.R": hR, "hand.L": hL, "elbow.R": (-0.6, 0.3, -1), "elbow.L": (0.6, 0.3, -1), "curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])


def chin_paws(rig, P, p=(0.020, 0.0, 0.082), sep=0.008):
    """partner/idle paws: a held pose in front of the chest (the director IKs partner paws to the tool)"""
    p = R3(*p)
    return (p + Vector((sep, 0, 0)), p + Vector((-sep, 0, 0)))


def face(c, blinks=(), mouth=(), shut=()):
    keys = [(0, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.0})]
    for f in blinks:
        keys += [(f - 2, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (f, {"face.blink_L": 1.0, "face.blink_R": 1.0}, FAST), (f + 3, {"face.blink_L": 0.0, "face.blink_R": 0.0})]
    for f, a in mouth:
        keys += [(f - 3, {"face.mouth_open": 0.0}), (f, {"face.mouth_open": a}), (f + 4, {"face.mouth_open": 0.0})]
    for a, b in shut:
        keys += [(a - 2, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (a, {"face.blink_L": 1.0, "face.blink_R": 1.0}), (b, {"face.blink_L": 1.0, "face.blink_R": 1.0}), (b + 3, {"face.blink_L": 0.0, "face.blink_R": 0.0}, FAST)]
    keys.sort(key=lambda k: k[0])
    c.poses(keys)


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def pair(m, sep=0.007):
    return (m + Vector((sep, 0, 0)), m + Vector((-sep, 0, 0)))


# =================================================================================
# wok_stir (crew lead, loop 40 f) / wok_stir_partner. Paws on the handle just over the near rim, the
# spoon running down into the near half of the wok, slightly toward the partner. Push away: the haunches
# load first (pelvis drops and drives forward), the paws follow 2 f later, the head stays up and turned
# off the handle; slow-in at the far end. Pull back: a quick snap, 32% of the stroke time. Strokes
# alternate left/right (a fan through the egg). The partner rides the same rhythm 2.5 f late.
# =================================================================================
ST_N = 40
STIR_LEAN, STIR_HEAD, STIR_HYAW = 18.0, 16.0, 30.0
STIR_PAW = (-0.028, 0.020)   # paws: left offset, height above the rim (handle butt passes beside the right cheek)
STIR_AIM_L = 0.055


def st_phase(f, N, push_frac=0.68):
    u = (f % N) / N
    stroke = 0 if u < 0.5 else 1
    v = (u % 0.5) / 0.5
    if v < push_frac:
        return stroke, True, smooth(v / push_frac)
    return stroke, False, smooth((v - push_frac) / (1 - push_frac))


def stir_bowl(fr, N, fan=0.026, near=0.096, far=0.162):
    stroke, push, k = st_phase(fr, N)
    side = fan if stroke == 0 else -fan
    if push:
        return R3(near + (far - near) * k, 0.012 + side * k, 0.0), 0.0
    return R3(far + (near - far) * k, 0.012 + side * (1 - k), 0.0), 0.014 * math.sin(math.pi * k)


def stir_effort(fr, N):
    stroke, push, k = st_phase(fr, N)
    return math.sin(math.pi * min(1.0, k * 1.15)) if push else -0.35 * math.sin(math.pi * k)


def stir_body(rig, fr, N, lag, mirror, heavy):
    e = stir_effort(fr - lag, N)
    stroke, push, k = st_phase(fr - lag, N)
    lat = (1 if stroke == 0 else -1) * (k if push else 1 - k) * mirror
    ep = max(e, 0.0)
    eh = max(stir_effort(fr - lag - 2, N), 0.0)   # head and ears trail the hips by 2 f
    # the haunches drive every push: pelvis down and forward 1 cm, spine pitches in, tail braces back as a counterweight
    return rig.rear(lean=STIR_LEAN + 12 * ep * heavy - 4 * min(e, 0), curl=1 + 3 * ep, yaw=-6 * mirror + 6 * lat, side=-3 * lat, pelvis=26 + 12 * ep * heavy,
                    head=STIR_HEAD + 6 * eh - 3 * ep, head_yaw=STIR_HYAW * mirror - 4 * lat, dz=-0.002 - 0.008 * ep * heavy, dy=-0.010 * ep * heavy + 0.003 * min(e, 0), dx=0.002 * lat,
                    tail=dict(sway=-0.4 * lat, lift=-0.25 * ep, curl=0.2 * ep), feet={"L": (4 * ep, 0), "R": (4 * ep, 0)})


def _stir(name, N, partner, fan=0.020):
    rig = Rig()
    c = Clip(name, N)
    setup(c, "reared")
    mirror = -1.0 if partner else 1.0
    lag = 2.5 if partner else 0.0

    def body(fr):
        return stir_body(rig, fr, N, lag, mirror, 1.0)

    if partner:
        w = Work(rig, body, want=lambda fr, P: chin_paws(rig, P, p=(0.040, -0.016, 0.078)))
    else:
        def want(fr, P):
            e = max(stir_effort(fr - 2, N), 0.0)
            return pair(R3(RIM_F - 0.008 + 0.004 * e, STIR_PAW[0], RIM + STIR_PAW[1] - 0.004 * e))

        def tool(fr, cL, cR, P):
            T, lift = stir_bowl(fr, N, fan)
            T = T + Vector((STIR_AIM_L - 0.012, 0, 0))
            return spoon_from_paws((cL + cR) * 0.5, T, lift=lift, hint=(0, -0.4, 1))

        w = Work(rig, body, want, tool)
        c.tool_side, c.tool_name = "R", "spoon"
        c.extras["crew"] = dict(partnerAt=PARTNER_AT, grips=[2])
        crew_grips(c, w, "spoon")
    w.install(c)
    held_paws(c)
    ears(c, [(0, (10, 0), (10, 0)), (N // 4, (-8, 6), (-6, 6)), (N // 2, (10, 0), (10, 0)), (3 * N // 4, (-6, 6), (-8, 6))])
    twitch(c, [N // 2 + 4])
    face(c, blinks=[N - 5], mouth=[(N // 4 + 2, 0.25), (3 * N // 4 + 2, 0.25)])
    c.events += [(3, "contact", {})]
    wok_extras(c)
    return c


def wok_stir():
    return _stir("wok_stir", ST_N, False)


def wok_stir_partner():
    return _stir("wok_stir_partner", ST_N, True)


# wok_fold: its own shape, not a slow stir: dig under at the near right (sticky: the spoon stalls 6 f while
# the haunches load and the pelvis sinks), heave it across and over (the bowl lifts out and turns), a
# deep press with a held strain, then a slow drag back along the wall. 64 f.
FO_N = 64


def _fold(name, partner):
    rig = Rig()
    N = FO_N
    c = Clip(name, N)
    setup(c, "reared")
    bk = Curve([(0, (0.112, -0.008, 0.0)), (8, (0.114, -0.006, 0.0)), (14, (0.116, -0.004, 0.0)), (24, (0.138, 0.016, 0.0)), (30, (0.134, 0.024, 0.020)),
                (36, (0.128, 0.022, 0.006)), (40, (0.130, 0.020, 0.0)), (46, (0.130, 0.020, 0.0)), (60, (0.112, -0.008, 0.0))], N)
    ek = Curve([(0, 0.0), (8, 0.6), (14, 1.0), (24, 0.7), (30, 0.2), (36, 0.4), (40, 1.0), (46, 1.0), (56, 0.0)], N)
    roll = Curve([(0, 0), (24, 10), (30, 120), (36, 160), (46, 160), (60, 0)], N)
    mirror = -1.0 if partner else 1.0
    lag = 3.0 if partner else 0.0

    def body(fr):
        e = ek(fr - lag)
        ph = (fr - lag) % N
        turn = math.sin(math.pi * smooth((ph - 22) / 16)) if 22 < ph < 38 else 0.0
        return rig.rear(lean=STIR_LEAN + 14 * e, curl=1 + 5 * e, yaw=-6 * mirror + 8 * turn * mirror, side=-4 * turn * mirror, pelvis=24 + 12 * e,
                        head=STIR_HEAD + 6 * e - 8 * turn, head_yaw=STIR_HYAW * mirror, head_roll=6 * turn, dz=-0.003 - 0.009 * e, dy=-0.004 * e,
                        tail=dict(sway=-0.5 * turn * mirror, lift=0.2 * e), feet={"L": (4 * e, 0), "R": (4 * e, 0)})

    if partner:
        w = Work(rig, body, want=lambda fr, P: chin_paws(rig, P, p=(0.040, -0.016, 0.076)))
    else:
        def want(fr, P):
            e = ek(fr - 2)
            return pair(R3(RIM_F - 0.010 + 0.006 * e, STIR_PAW[0], RIM + STIR_PAW[1] - 0.006 * e))

        def tool(fr, cL, cR, P):
            fw, l, lift = bk(fr)
            a = math.radians(roll(fr))
            return spoon_from_paws((cL + cR) * 0.5, R3(fw, l + STIR_AIM_L - 0.012, 0.0), lift=lift, hint=(math.sin(a) * 0.9, -0.4 * math.cos(a), math.cos(a)))

        w = Work(rig, body, want, tool)
        c.tool_side, c.tool_name = "R", "spoon"
        c.extras["crew"] = dict(partnerAt=PARTNER_AT, grips=[2])
        crew_grips(c, w, "spoon")
    w.install(c)
    held_paws(c)
    ears(c, [(0, (6, 0), (6, 0)), (14, (-14, 8), (-12, 8)), (30, (14, 0), (14, 0), FAST), (40, (-16, 8), (-16, 8)), (52, (6, 0), (6, 0))])
    twitch(c, [32, 35])
    face(c, mouth=[(14, 0.3), (42, 0.35)], shut=[(40, 46)])
    c.events += [(4, "contact", {}), (40, "press", {})]
    wok_extras(c)
    return c


def wok_fold():
    return _fold("wok_fold", False)


def wok_fold_partner():
    return _fold("wok_fold_partner", True)


# =================================================================================
# slide_out (crew lead) / slide_out_partner: push, recover, push (each gathering the egg up the near
# wall), a 6-frame squat onto the haunches with the ears back, then a heave from the hips: the body
# extends up through the toes and the spoon flicks the egg over the rim (release), overshoot, settle.
# =================================================================================
SLIDE_REL = 52


def _slide(name, partner):
    rig = Rig()
    N = 92
    rel = SLIDE_REL
    c = Clip(name, N, loop=False)
    setup(c, "reared")
    pushk = Curve([(0, 0.0, EASE), (10, 0.8, EASE), (16, 0.0, FAST), (28, 1.3, EASE), (34, 0.0, FAST), (N, 0.0)])
    squat = Curve([(0, 0.0), (36, 0.0, EASE), (43, 1.0, EASE), (rel - 3, 1.1, EASE), (rel + 1, -1.0, FAST), (rel + 4, -1.15, "auto"), (rel + 10, -0.5, EASE), (rel + 17, 0.2, "auto"), (rel + 26, 0.0, EASE), (N, 0.0)])
    bowlk = Curve([(0, (0.150, 0.010, 0.0), EASE), (10, (0.108, 0.016, 0.002), EASE), (16, (0.146, 0.008, 0.012), FAST), (28, (0.100, 0.018, 0.002), EASE), (34, (0.150, 0.010, 0.020), FAST),
                   (42, (0.104, 0.016, 0.004), EASE), (rel - 3, (0.100, 0.016, 0.004), EASE), (rel + 1, (0.086, 0.022, 0.050), FAST), (rel + 4, (0.084, 0.024, 0.060), "auto"), (rel + 10, (0.094, 0.018, 0.036), EASE),
                   (rel + 24, (0.120, 0.010, 0.0), EASE), (N, (0.124, 0.008, 0.0), EASE)])
    mirror = -1.0 if partner else 1.0
    lag = 1.0 if partner else 0.0

    def body(fr):
        p, s = pushk(fr - lag), squat(fr - lag)
        sq, hv = max(s, 0.0), max(-s, 0.0)
        # gather: deep coil (hips down 1.3 cm, head down, tail planted); heave: unfold from the hind toes to the nose, overshoot, settle
        return rig.rear(lean=STIR_LEAN + 10 * p + 10 * sq - 16 * hv, curl=1 + 3 * p + 4 * sq - 4 * hv, yaw=-6 * mirror - 6 * hv * mirror, pelvis=24 + 8 * p + 10 * sq - 14 * hv,
                        head=STIR_HEAD + 2 * p - 8 * sq + 18 * hv, head_yaw=STIR_HYAW * mirror * (1 - 0.4 * hv), dz=-0.002 - 0.005 * p - 0.013 * sq + 0.012 * hv, dy=-0.006 * p + 0.003 * sq,
                        tail=dict(lift=0.35 * hv - 0.2 * sq, sway=-0.3 * hv * mirror), feet={"L": (24 * hv, -10 * hv), "R": (24 * hv, -10 * hv)})

    if partner:
        w = Work(rig, body, want=lambda fr, P: chin_paws(rig, P, p=(0.040, -0.016, 0.078)))
    else:
        def want(fr, P):
            p, s = pushk(fr - 1), squat(fr - 1)
            return pair(R3(RIM_F - 0.008 + 0.004 * p, STIR_PAW[0], RIM + STIR_PAW[1] - 0.004 * p - 0.004 * max(s, 0) + 0.014 * max(-s, 0)))

        def tool(fr, cL, cR, P):
            fw, l, lift = bowlk(fr)
            return spoon_from_paws((cL + cR) * 0.5, R3(fw, l + STIR_AIM_L - 0.012, 0.0), lift=lift, hint=(0, -0.4, 1))

        w = Work(rig, body, want, tool)
        c.tool_side, c.tool_name = "R", "spoon"
        c.extras["crew"] = dict(partnerAt=PARTNER_AT, grips=[2])
        crew_grips(c, w, "spoon")
    w.install(c)
    held_paws(c)
    ears(c, [(0, (8, 0), (8, 0)), (42, (-18, 10), (-16, 10)), (rel + 1, (20, -2), (20, -2), FAST), (rel + 14, (-6, 4), (-6, 4)), (N, (6, 0), (6, 0), EASE)])
    twitch(c, [rel + 18, rel + 22])
    face(c, mouth=[(10, 0.2), (28, 0.2), (rel + 2, 0.5)], shut=[(42, rel - 2)])
    if not partner:
        c.events += [(rel, "release", {}), (rel, "contact", {})]
    wok_extras(c)
    return c


def slide_out():
    return _slide("slide_out", False)


def slide_out_partner():
    return _slide("slide_out_partner", True)


# =================================================================================
# wok_hold (loop) and wok_sniff: paws planted on the near rim (contact), leaning in over the wok, head up.
# =================================================================================
def rim_paws(press=0.0):
    # palms rest ON the rim lip (audit body check: hand proxy clears the rim by ~1 mm at full press)
    return pair(R3(RIM_F + 0.004, 0.0, RIM + 0.0075 - press), 0.008)


def wok_hold():
    rig = Rig()
    N = 120
    c = Clip("wok_hold", N)
    setup(c, "reared")
    sway = Curve([(0, 0.0), (30, 1.0), (60, 0.0), (90, -1.0)], N)
    glance = Curve([(0, 0.0), (56, 0.0), (60, 0.25), (64, 1.0), (84, 1.0), (92, 0.0)], N)

    def body(fr):
        s, g = sway(fr), glance(fr)
        return rig.rear(lean=46 - 2 * g, curl=1, yaw=3 * s + 6 * g, side=-2 * s, pelvis=28, head=2 + 4 * g, head_yaw=4 * s + 34 * glance(fr - 2), head_roll=3 * s,
                        dz=-0.002 + 0.001 * s, dx=0.0015 * s, tail=dict(sway=-0.25 * s, curl=0.2))

    Work(rig, body, want=lambda fr, P: rim_paws(0.001 * (1 + sway(fr)))).install(c)
    held_paws(c, hR=(10, 0, 80), hL=(10, 0, -80))
    ears(c, [(0, (6, 0), (6, 0)), (60, (16, 2), (-6, 4), FAST), (88, (8, 0), (8, 0)), (110, (6, 0), (6, 0))])
    twitch(c, [20, 24, 70, 74])
    face(c, blinks=[50, 108])
    wok_extras(c)
    return c


def wok_sniff():
    rig = Rig()
    N = 90
    c = Clip("wok_sniff", N, loop=False)
    setup(c, "reared")
    # lean in over the rim for quick sniffs, then the big inhale stays OVER the steam (chest swells, chin lifts),
    # a held breath, and a slumping sigh
    lean = Curve([(0, 40, EASE), (8, 36, EASE), (18, 48, "auto"), (36, 48, EASE), (46, 44, "auto"), (60, 43, EASE), (66, 46, FAST), (74, 44, "auto"), (N, 40, EASE)])
    rise = Curve([(0, 0.0), (8, 0.004, EASE), (18, -0.002, "auto"), (36, -0.002), (46, 0.005, EASE), (60, 0.006, EASE), (66, -0.001, FAST), (74, 0.0, "auto"), (N, 0.0, EASE)])
    head = Curve([(0, 2), (8, 6), (18, 6), (40, 8), (46, 24, EASE), (60, 28, EASE), (66, -2, FAST), (74, 4), (N, 2, EASE)])
    darts = [21, 25, 29, 33]

    def body(fr):
        dart = sum(max(0.0, 1 - abs(fr - d - 1) / 1.5) for d in darts)
        swell = smooth((fr - 40) / 6.0) * (1 - smooth((fr - 62) / 4.0))
        return rig.rear(lean=lean(fr), curl=1 - 4 * swell, pelvis=28 - 4 * swell, head=head(fr) - 6 * dart, head_roll=6 * math.sin(fr / 5.0) * (52 < fr < 66),
                        dz=rise(fr), dy=-0.002 * dart, tail=dict(lift=0.25 * (46 < fr < 66), curl=0.3))

    Work(rig, body, want=lambda fr, P: rim_paws(0.002 if 18 < fr < 40 else 0.0)).install(c)
    held_paws(c, hR=(10, 0, 80), hL=(10, 0, -80))
    ears(c, [(0, (4, 0), (4, 0)), (18, (18, 0), (18, 0)), (46, (-12, 8), (-12, 8)), (64, (-4, 4), (-4, 4)), (N, (4, 0), (4, 0), EASE)])
    twitch(c, [d + 1 for d in darts] + [76, 79])
    face(c, shut=[(46, 64)], mouth=[(68, 0.25)])
    c.events += [(46, "inhale", {})]
    c.extras["noBlink"] = [[40 / L.FPS, 70 / L.FPS]]
    wok_extras(c)
    return c


# =================================================================================
# small vessels held by the near rim between the paws: wok_oil (one steady tip, a ribbon, a flick upright)
# and wok_tip (scallion whites: two taps on the rim to knock them out, a shake)
# =================================================================================
DISH_LEAN, DISH_HEAD, DISH_HYAW, DISH_L, DISH_DROP = 16.0, 18.0, 24.0, -0.012, 0.0
DISH_TILT_K = 0.65


def _dish(name, tilt_keys, events, taps=(), yaw_k=1.0, roll=0.0):
    rig = Rig()
    N = int(tilt_keys[-1][0])
    c = Clip(name, N, loop=False)
    setup(c, "reared")
    tilt = Curve([(k[0], k[1] * DISH_TILT_K) + tuple(k[2:]) for k in tilt_keys])
    reach = Curve([(0, 0.0, EASE), (10, -0.3, EASE), (20, 1.0, "auto"), (N - 18, 1.0, EASE), (N, 0.0, EASE)])
    side = Curve([(0, 0.0), (24, 0.008), (N - 24, -0.008), (N, 0.0)])

    def body(fr):
        r, t = reach(fr), tilt(fr) / 50.0
        tap = sum(max(0.0, 1 - abs(fr - f) / 2.0) for f in taps)    # each rap of the dish on the rim jolts the whole body
        tap_h = sum(max(0.0, 1 - abs(fr - f - 1.5) / 2.5) for f in taps)
        # the load out front is countered by the hips sitting back and the tail lifting
        return rig.rear(lean=DISH_LEAN + 18 * r + 4 * t + 4 * tap, curl=1 + 2 * t, pelvis=24 + 6 * r, head=DISH_HEAD + 4 * r - 4 * t - 8 * tap_h, head_yaw=DISH_HYAW * r * yaw_k, head_roll=4 * t + roll * r,
                        dz=-0.002 * r - 0.003 * t - 0.003 * tap, dy=0.004 * r, tail=dict(lift=0.35 * r, sway=0.1), feet={"L": (2 * r, 0), "R": (2 * r, 0)})

    def want(fr, P):
        r = max(reach(fr), 0.0)
        return pair(R3(0.026 + 0.026 * r, side(fr) + DISH_L * r, 0.080 - DISH_DROP * r), 0.008)

    def tool(fr, cL, cR, P):
        return vessel_frame((cL + cR) * 0.5 + Vector((0, 0, 0.004)), tilt(fr), 0.0, DISH_R, DISH_H)

    Work(rig, body, want, tool).install(c)
    c.tool_side, c.tool_name = "R", "dish"
    held_paws(c, hR=(-60, 0, 80), hL=(-60, 0, -80))
    ears(c, [(0, (4, 0), (4, 0)), (10, (-8, 4), (-8, 4)), (24, (12, 0), (12, 0)), (N - 20, (-10, 4), (-8, 4), FAST), (N, (4, 0), (4, 0))])
    twitch(c, [N - 12, N - 8])
    face(c, blinks=[N - 16], mouth=[(26, 0.2)])
    c.events += events
    wok_extras(c)
    return c


def wok_oil():
    return _dish("wok_oil", [(0, 0, EASE), (10, -6, EASE), (20, 10, "auto"), (28, 44, EASE), (46, 52, EASE), (50, -10, FAST), (54, 5, "auto"), (60, 0, EASE), (74, 0, EASE)],
                 [(28, "contact", {}), (49, "drained", {})])


def wok_tip():
    return _dish("wok_tip", [(0, 0, EASE), (10, -6, EASE), (20, 14, "auto"), (28, 40, EASE), (31, 56, HIT), (35, 40, EASE), (38, 58, HIT), (42, 42, EASE), (46, 54, FAST), (48, 46, FAST),
                             (50, 54, FAST), (56, -6, FAST), (60, 3, "auto"), (64, 0, EASE), (76, 0, EASE)],
                 [(31, "contact", {}), (52, "drained", {})], taps=(31, 38, 46, 50), yaw_k=-0.6, roll=-10.0)


# =================================================================================
# pour (crew lead) / pour_help: the egg bowl (r 0.07) is far bigger than either rat, so the two of them hold
# it between them by its near rim, low over the wok (the rim at chest height, the bowl hanging into the
# wok's mouth, clear of its wall), and tip it in about that rim: settle it in (a small shove), a test tilt
# and hold, the committed pour (bracing back against the load while the egg runs off the far lip), two
# shakes with hits, ease it back level. The heads stay up and back, peering over the near rim.
# =================================================================================
POUR_N = 104
POUR_TILT = [(0, 1, EASE), (12, 3, EASE), (16, 0, HIT), (30, 8, "auto"), (40, 9, EASE), (70, 14, EASE), (78, 17, FAST), (81, 11, HIT), (86, 17, FAST), (89, 11, HIT), (104, 2, EASE)]
POUR_EFF = [(0, 0.2), (12, 0.6), (16, 0.2, HIT), (30, 0.7), (40, 0.6), (70, 1.0), (78, 1.0), (81, 0.4, HIT), (86, 1.0), (89, 0.4, HIT), (104, 0.2, EASE)]
POUR_BACK = (0.038, 0.078)   # near rim (fwd, z) in the chef's root space at rest
POUR_PIV = (EGG_BOWL_H, 0.0)   # tips about the rim's cross axis: the rats lift the near rim as the far lip drops
POUR_LAT = PARTNER_AT[0] * 0.5


def pour_frame(t, lat, e=0.0):
    t0 = vessel_frame(R3(POUR_BACK[0] + 0.002 * e, lat, POUR_BACK[1]), 0.0, 0.0, EGG_BOWL_R, EGG_BOWL_H)
    piv = vessel_point(t0, (0, POUR_PIV[0], POUR_PIV[1]))
    up, front = vessel_axes(t)
    return _vtuple(piv - up * POUR_PIV[0] - front * POUR_PIV[1], up, front)


def rim_point_x(t6, R_, H_, x, near=True):
    """point on a vessel's rim circle whose root-space x is `x` (near half)"""
    best = None
    for k in range(-90, 91):
        a = math.radians(k * (1 if near else 2))
        p = vessel_point(t6, (R_ * math.sin(a), H_, -R_ * math.cos(a)))
        if best is None or abs(p.x - x) < abs(best.x - x):
            best = p
    return best


def _pour(name, partner):
    rig = Rig()
    N = POUR_N
    c = Clip(name, N, loop=False)
    setup(c, "reared")
    tilt, eff = Curve(POUR_TILT), Curve(POUR_EFF)
    mirror = -1.0 if partner else 1.0
    lag = 2.0 if partner else 0.0
    lat = POUR_LAT * mirror   # the bowl centre sits between the two rats

    def body(fr):
        e = eff(fr - lag)
        jolt = max(0.0, 1 - abs(fr - lag - 81) / 3) + max(0.0, 1 - abs(fr - lag - 89) / 3)
        return rig.rear(lean=38 + 6 * e - 3 * jolt, curl=1 + 2 * e, yaw=8 * mirror, side=2 * mirror * e, pelvis=24 + 4 * e, head=28 + 8 * e, head_yaw=14 * mirror, head_roll=-6 * mirror,
                        dz=0.004 + 0.005 * e - 0.003 * jolt, dy=0.002 * e, tail=dict(lift=0.3 * e, sway=0.25 * mirror), feet={"L": (6 * e, 0), "R": (6 * e, 0)})

    def frame(fr):
        return pour_frame(tilt(fr), lat, eff(fr))

    def want(fr, P):
        t6 = frame(fr)
        # both paws on the stretch of near rim facing this rat, a little toward the bowl's centre
        L_ = rim_point_x(t6, EGG_BOWL_R, EGG_BOWL_H, (0.020 if not partner else -0.004)) + Vector((0, 0.003, 0.002))
        R_ = rim_point_x(t6, EGG_BOWL_R, EGG_BOWL_H, (0.004 if not partner else -0.020)) + Vector((0, 0.003, 0.002))
        return L_, R_

    def tool(fr, cL, cR, P):
        # contact by construction: the bowl goes where the paws actually got to
        wL, wR = want(fr, P)
        d = ((cL - wL) + (cR - wR)) * 0.5
        t6 = frame(fr)
        return (t6[0] + d.x, t6[1] + d.y, t6[2] + d.z) + tuple(t6[3:])

    if partner:
        Work(rig, body, want).install(c)
    else:
        w = Work(rig, body, want, tool)
        w.install(c)
        c.tool_side, c.tool_name = "R", "egg_bowl"
        c.extras["crew"] = dict(partnerAt=PARTNER_AT, grips=[0, 1])
        crew_grips(c, w, "vessel", EGG_BOWL_R, EGG_BOWL_H)
    held_paws(c, hR=(-10, 0, 80), hL=(-10, 0, -80))
    ears(c, [(0, (4, 0), (4, 0)), (16, (-10, 6), (-10, 6), FAST), (36, (14, 0), (14, 0)), (70, (8, 0), (8, 0)), (81, (-12, 8), (-12, 8), FAST), (89, (-12, 8), (-12, 8), FAST), (N, (4, 0), (4, 0), EASE)])
    twitch(c, [42, 46, 96])
    face(c, mouth=[(16, 0.3), (81, 0.25), (89, 0.25)], shut=[(70, 77)])
    if not partner:
        c.events += [(34, "contact", {}), (92, "drained", {})]
    wok_extras(c)
    return c


def pour():
    return _pour("pour", False)


def pour_help():
    return _pour("pour_help", True)


# =================================================================================
# plates held between the two rats by the near edge (crew): plate_tip (taster lead, on the crate: reach
# out over the rim, tip, a jolt starts the slide, lighten and recoil) and plate_catch (two rats on the
# counter: eyes up tracking the egg ~20 f early, ears forward, the plate edges out; catch dip with the
# knees, overshoot, settle, a pleased look).
# =================================================================================
def _plate(name, N, partner, reachk, tiltk, effk, lookk, events):
    rig = Rig()
    c = Clip(name, N, loop=False)
    setup(c, "reared")
    reach, tilt, eff, look = Curve(reachk), Curve(tiltk), Curve(effk), Curve(lookk)
    mirror = -1.0 if partner else 1.0
    lag = 2.0 if partner else 0.0
    lat = PARTNER_AT[0] * 0.5 * mirror

    def body(fr):
        r, e, lk = reach(fr - lag), eff(fr - lag), look(fr - lag)
        ep, en = max(e, 0.0), max(-e, 0.0)
        idle = math.sin(2 * math.pi * fr / 46.0) * (1 - lk) * (1 - ep)   # a slow weight shift while waiting
        # loads are absorbed by pitching the trunk forward over planted soles, not by dropping the hips (no rump-sit)
        return rig.rear(lean=18 + 18 * r + 6 * ep, curl=1 + 3 * ep, yaw=10 * mirror + 3 * idle, side=3 * idle, pelvis=24 + 8 * r + 6 * ep, head=16 + 16 * lk + 6 * ep - 4 * en, head_yaw=-22 * mirror * (1 - lk),   # head stays up off the food on the absorb
                        dz=-0.002 * r - 0.004 * ep + 0.006 * en, dy=-0.002 * r + 0.003 * ep, dx=0.002 * idle, tail=dict(lift=0.3 * ep, sway=0.2 * mirror + 0.2 * idle),
                        feet={"L": (3 * ep, 0), "R": (3 * ep, 0)})

    def want(fr, P):
        r = reach(fr)
        return pair(R3(0.028 + 0.024 * r, lat * 0.25, 0.079 - 0.010 * r - 0.004 * max(eff(fr), 0)), 0.008)

    def tool(fr, cL, cR, P):
        M = (cL + cR) * 0.5
        return vessel_frame(M + Vector((lat * 0.6, 0, 0.003)), tilt(fr), 0.0, PLATE_R, PLATE_H)

    if partner:
        Work(rig, body, want).install(c)
    else:
        w = Work(rig, body, want, tool)
        w.install(c)
        c.tool_side, c.tool_name = "R", "plate"
        c.extras["crew"] = dict(partnerAt=PARTNER_AT, grips=[0, 1])
        crew_grips(c, w, "vessel", PLATE_R, PLATE_H)
    held_paws(c, hR=(-50, 0, 80), hL=(-50, 0, -80))
    ears(c, [(0, (4, 0), (4, 0)), (N // 2, (14, 0), (14, 0)), (N // 2 + 8, (-14, 8), (-14, 8), FAST), (N, (4, 0), (4, 0), EASE)])
    twitch(c, [N - 14, N - 10])
    face(c, blinks=[N - 18])
    if not partner:
        c.events += events
    wok_extras(c)
    return c


PT_N = 66
PT = dict(reachk=[(0, 0.0, EASE), (14, 1.0, "auto"), (52, 1.0, EASE), (PT_N, 0.0, EASE)],
          tiltk=[(0, 0, EASE), (14, 2, EASE), (30, 18, "auto"), (34, 24, EASE), (38, 30, EASE), (40, 42, FAST), (44, 44, EASE), (47, 36, "auto"), (52, -4, EASE), (56, 2, "auto"), (PT_N, 0, EASE)],
          effk=[(0, 0.0), (14, 0.4), (34, 0.9), (38, 1.0), (40, 0.6, FAST), (44, -0.6, FAST), (50, 0.0, EASE), (PT_N, 0.0)],
          lookk=[(0, 0.0), (PT_N, 0.0)])


def plate_tip():
    return _plate("plate_tip", PT_N, False, events=[(40, "release", {}), (42, "contact", {}), (54, "landed", {})], **PT)


def plate_tip_partner():
    return _plate("plate_tip_partner", PT_N, True, events=[], **PT)


CATCH = SLIDE_REL + 15
PC_N = 100
PC = dict(reachk=[(0, 0.2), (CATCH - 20, 0.2, EASE), (CATCH - 4, 0.7, "auto"), (CATCH, 0.6), (CATCH + 12, 0.3, EASE), (PC_N, 0.2, EASE)],
          tiltk=[(0, -2), (CATCH, -2, EASE), (CATCH + 3, 3, HIT), (CATCH + 9, -3, "auto"), (CATCH + 14, 0, "auto"), (PC_N, -2, EASE)],
          effk=[(0, 0.0), (CATCH - 20, 0.0), (CATCH - 6, -0.4, EASE), (CATCH, -0.3), (CATCH + 3, 1.0, HIT), (CATCH + 8, 0.8, EASE), (CATCH + 14, -0.2, "auto"), (CATCH + 22, 0.0, EASE), (PC_N, 0.0)],
          lookk=[(0, 0.0), (CATCH - 22, 0.0), (CATCH - 18, 1.0, FAST), (CATCH - 4, 0.6, "auto"), (CATCH + 2, 0.0, EASE), (CATCH + 20, 0.2), (PC_N, 0.0, EASE)])


def plate_catch():
    return _plate("plate_catch", PC_N, False, events=[(CATCH, "catch", {}), (CATCH, "contact", {})], **PC)


def plate_catch_partner():
    return _plate("plate_catch_partner", PC_N, True, events=[], **PC)


# =================================================================================
# taste (crew; the cute reversal). taste_lead: the taster lifts the spoon's BOWL end out of the sauce and
# up to his own mouth with both paws near the bowl (the chef helps on the handle: taste_partner); the head
# comes down to meet it, a sip, a beat with the eyes shut, then the verdict: ears pop, a nose twitch and a
# real hop (crouch, launch, airborne tuck, landing squash).
# chef_react (solo): a lean-in wait, a flinch at the verdict, then a delighted wiggle.
# =================================================================================
TASTE_N = 126
T_SIP, T_VERDICT = 54, 84


def taste_lead():
    rig = Rig()
    N = TASTE_N
    c = Clip("taste_lead", N, loop=False)
    setup(c, "reared")
    up = Curve([(0, 0.0, EASE), (14, 0.0, EASE), (34, 0.9, "auto"), (T_SIP - 4, 1.0, EASE), (T_SIP + 14, 1.0, EASE), (T_VERDICT - 6, 0.6, EASE), (104, 0.0, EASE), (N, 0.0)])
    hop = Curve([(0, 0.0), (T_VERDICT - 1, 0.0, EASE), (T_VERDICT + 2, -1.0, EASE), (T_VERDICT + 6, 1.0, FAST), (T_VERDICT + 10, 0.7, "auto"), (T_VERDICT + 13, -0.8, HIT), (T_VERDICT + 18, 0.0, EASE), (N, 0.0)])

    def body(fr):
        u, h = up(fr), hop(fr)
        air = max(h, 0.0)
        return rig.rear(lean=40 - 22 * u + 6 * max(-h, 0), curl=1 - 2 * u + 3 * max(-h, 0), yaw=6 - 8 * u, pelvis=26 - 6 * u,
                        head=-2 - 22 * u * (T_SIP - 6 < fr < T_SIP + 16) + 18 * air, head_yaw=-10 * u, head_roll=8 * (T_SIP + 16 < fr < T_VERDICT),
                        dz=0.004 * u - 0.005 * max(-h, 0) + 0.008 * air, dy=-0.002 * air, tail=dict(lift=0.4 * air - 0.1 * max(-h, 0), curl=0.4 * air),
                        feet={"L": (26 * air, -10 * air), "R": (26 * air, -10 * air)})   # a heel-bounce, not a hop: the chef still steadies the handle

    OUT = R3(0.16, -0.030, 0.07)   # the handle runs out toward the chef, who steadies its far end

    def sip(fr):
        return smooth((up(fr) - 0.5) / 0.5)

    def lips(P):
        return P["nose"] + Vector((0, 0.002, -0.016))   # just under the lower lip, not in the muzzle

    def want(fr, P):
        u, k = up(fr), sip(fr)
        rest = R3(0.040 - 0.016 * u, -0.004, RIM + 0.010 + 0.016 * u)
        # for the sip the paws choke up the handle 2.4 cm behind the bowl, which is at the lips
        L_ = lips(P)
        grip = L_ + (OUT - L_).normalized() * 0.024 + Vector((0, 0, -0.004))
        return pair(rest.lerp(grip, k))

    def tool(fr, cL, cR, P):
        u, k = up(fr), sip(fr)
        M = (cL + cR) * 0.5
        if u < 0.05:
            return spoon_from_paws(M, R3(0.140, 0.010, 0.0), hint=(0, -0.4, 1))
        d_out = (OUT - M).normalized()
        bowl = (M + d_out * 0.012 + Vector((0, 0, 0.004))).lerp(M - d_out * 0.024 + Vector((0, 0, 0.004)), k)   # off-sip: the bowl sits just past the paws, clear of the chest
        d_out = (OUT - bowl).normalized()
        origin = bowl + d_out * SPOON_BOWL
        F = L.frame_from((bowl - origin).normalized(), Vector((0, 0, 1)))
        F0 = L.frame_from(Vector((0, -1, 0)), Vector((0, 0, 1)))
        q = (F @ F0.transposed()).to_quaternion()
        return tuple(origin) + tuple(math.degrees(a) for a in q.to_euler("XYZ"))

    w = Work(rig, body, want, tool)
    w.install(c)
    c.tool_side, c.tool_name = "R", "spoon"
    held_paws(c)
    ears(c, [(0, (4, 0), (4, 0)), (T_SIP, (10, 2), (10, 2)), (T_VERDICT - 2, (-10, 6), (-10, 6)), (T_VERDICT + 4, (24, -2), (24, -2), FAST), (T_VERDICT + 22, (10, 0), (10, 0)), (N, (4, 0), (4, 0), EASE)])
    twitch(c, [30, 34, T_SIP + 2, T_VERDICT + 3, T_VERDICT + 7, T_VERDICT + 11])
    face(c, mouth=[(T_SIP, 0.55), (T_SIP + 8, 0.3), (T_VERDICT + 6, 0.35)], shut=[(T_SIP + 12, T_VERDICT)])
    c.events += [(16, "dip", {}), (18, "contact", {}), (T_SIP, "taste", {}), (T_VERDICT, "verdict", {})]
    c.extras["noBlink"] = [[(T_SIP + 8) / L.FPS, (T_VERDICT + 4) / L.FPS]]
    c.extras["crew"] = dict(partnerAt=(-PARTNER_AT[0], 0.0), grips=[0])
    crew_grips(c, w, "spoon")
    wok_extras(c)
    return c


def taste_partner():
    """the chef on the handle end: lifts it as the taster raises the bowl, holds very still and leans to
    watch during the sip, then a delighted ear pop and a bounce on the haunches at the verdict"""
    rig = Rig()
    N = TASTE_N
    c = Clip("taste_partner", N, loop=False)
    setup(c, "reared")
    lift = Curve([(0, 0.0, EASE), (16, 0.0, EASE), (36, 1.0, "auto"), (T_VERDICT - 6, 1.0, EASE), (104, 0.0, EASE), (N, 0.0)])
    bounce = Curve([(0, 0.0), (T_VERDICT, 0.0), (T_VERDICT + 3, -1.0, FAST), (T_VERDICT + 7, 0.8, FAST), (T_VERDICT + 11, -0.4, "auto"), (T_VERDICT + 18, 0.0, EASE), (N, 0.0)])

    def body(fr):
        l, b = lift(fr), bounce(fr)
        watch = 1.0 if T_SIP - 8 < fr < T_VERDICT else 0.0
        return rig.rear(lean=38 - 10 * l + 4 * watch, curl=1, yaw=10 + 8 * watch, side=4 * watch, pelvis=26, head=6 * watch + 14 * max(b, 0), head_yaw=26 * watch + 10,
                        head_roll=-8 * watch, dz=0.003 * l - 0.006 * max(-b, 0) + 0.008 * max(b, 0), tail=dict(lift=0.2 * max(b, 0), curl=0.3 * watch))

    Work(rig, body, want=lambda fr, P: chin_paws(rig, P, p=(0.034 - 0.008 * lift(fr), 0.012, 0.080 + 0.010 * lift(fr)))).install(c)
    held_paws(c)
    ears(c, [(0, (6, 0), (6, 0)), (T_SIP, (18, 0), (18, 0)), (T_VERDICT + 2, (-6, 6), (-6, 6), FAST), (T_VERDICT + 8, (22, -2), (22, -2), FAST), (N, (6, 0), (6, 0), EASE)])
    twitch(c, [T_SIP - 6, T_SIP - 3, T_VERDICT + 8, T_VERDICT + 11])
    face(c, mouth=[(T_VERDICT + 8, 0.4)], blinks=[T_VERDICT + 28])
    wok_extras(c)
    return c


def chef_react():
    """solo reaction to someone else's verdict: lean in to wait (a moving hold: a creep forward, darting
    nose twitches, a held breath f40-48), a squash of anticipation, then a big take at the verdict: up
    onto the toes, chest puffed, head and ears up, paws flung open; a little bounce, a wiggle of delight
    with tail overlap, and a contented nod toward the taster to settle"""
    rig = Rig()
    N = 96
    v = 48
    c = Clip("chef_react", N, loop=False)
    setup(c, "reared")
    creep = Curve([(0, 0.0, EASE), (30, 0.8, EASE), (v - 6, 1.0, EASE), (v + 2, 0.0, FAST), (N, 0.0)])
    squash = Curve([(0, 0.0), (v - 6, 0.0, EASE), (v, 1.0, EASE), (v + 3, 0.0, FAST), (N, 0.0)])
    up = Curve([(0, 0.0), (v, 0.0), (v + 5, 1.0, FAST), (v + 14, 0.9, EASE), (v + 18, 0.2, "auto"), (v + 22, 0.55, "auto"), (v + 27, 0.0, EASE), (N, 0.0)])
    wig = Curve([(0, 0.0), (v + 26, 0.0), (v + 30, 1.0), (v + 35, -1.0), (v + 40, 0.6), (v + 46, 0.0, EASE), (N, 0.0)])
    nod = Curve([(0, 0.0), (v + 44, 0.0), (v + 50, 1.0, EASE), (v + 54, 0.2), (v + 58, 0.8, EASE), (N, 0.0, EASE)])

    def body(fr):
        k, q, u, w, n = creep(fr), squash(fr), up(fr), wig(fr), nod(fr)
        # the toe-rise keeps the toes planted (heels roll up; hips rise 8 mm), no hop
        return rig.rear(lean=14 + 10 * k + 8 * q - 10 * u, curl=-1 + 2 * k + 3 * q - 3 * u, side=7 * w, yaw=4 * w + 10 * n, pelvis=22 + 4 * k + 4 * q - 6 * u,
                        head=-4 + 4 * k - 6 * q + 24 * u + 4 * abs(w) - 14 * n, head_yaw=30 * n, head_roll=-10 * w,
                        dz=0.002 * k - 0.006 * q + 0.008 * u, dx=0.003 * w,
                        tail=dict(sway=0.6 * w, curl=0.4 * abs(w) + 0.3 * q, lift=0.5 * u),
                        feet={"L": (22 * u, -10 * u), "R": (22 * u, -10 * u)})

    def want(fr, P):
        k, q, u = creep(fr), squash(fr), up(fr)
        m = R3(0.018 + 0.006 * k + 0.008 * u, 0.0, 0.082 + 0.004 * k - 0.006 * q + 0.016 * u)
        return pair(m, 0.008)   # paws stay together (rat, not human): the joy is in the rise, ears and tail

    Work(rig, body, want).install(c)
    held_paws(c)
    ears(c, [(0, (6, 0), (6, 0)), (30, (18, 0), (18, 0)), (v - 6, (20, 0), (20, 0)), (v, (-14, 8), (-14, 8), EASE), (v + 4, (28, -4), (28, -4), FAST),
             (v + 18, (14, 0), (14, 0)), (v + 22, (24, -2), (24, -2)), (v + 50, (-6, 6), (-6, 6)), (N, (6, 0), (6, 0), EASE)])
    twitch(c, [12, 20, 27, 36, v + 8, v + 12])
    face(c, mouth=[(v + 6, 0.45)], shut=[(v - 4, v + 1), (v + 48, v + 58)])
    c.events += [(v, "verdict", {})]
    return c


# =================================================================================
# seasoner (counter): pinch_take_cellar / pinch_take_jar (paws in, rub a pinch, a look and three sniffs)
# and wok_pinch (crouch onto the haunches, a forward-and-up hop, both paws snap forward and open at the top
# over the wok: 'release', a 3-frame landing squash, a little step to recover)
# =================================================================================
def _take(name, rim_h, inside_h, vr, dist):
    rig = Rig()
    N = 64
    c = Clip(name, N, loop=False)
    setup(c, "reared")
    high = rim_h > 0.06
    reach = Curve([(0, 0.0, EASE), (10, -0.2, EASE), (22, 1.0, "auto"), (28, 1.0, EASE), (38, 0.0, "auto"), (N, 0.0)])
    look = Curve([(0, 0.0), (38, 0.0), (42, 1.0, EASE), (52, 1.0, EASE), (58, 0.0, EASE), (N, 0.0)])

    def body(fr):
        r, lk = reach(fr), look(fr)
        rr = max(r, 0.0)
        if high:
            return rig.rear(lean=12 - 6 * rr, curl=-2 * rr, pelvis=20 - 4 * rr, head=2 + 22 * rr - 18 * lk, head_roll=8 * lk, dz=0.010 * rr,
                            tail=dict(lift=0.3 * rr), feet={"L": (26 * rr, -10 * rr, 0.004 * rr), "R": (26 * rr, -10 * rr, 0.004 * rr)})
        return rig.rear(lean=14 + 40 * rr, curl=1 + 4 * rr, pelvis=22 + 12 * rr, head=-4 + 14 * rr - 18 * lk, head_yaw=18 * rr, head_roll=8 * lk, dz=-0.008 * rr,
                        dy=-0.003 * rr, tail=dict(lift=0.25 * rr))

    def want(fr, P):
        r = max(reach(fr), 0.0)
        inside = R3(dist - vr + 0.010, 0.0, inside_h + 0.004)
        chest = R3(0.020, 0.0, 0.082 + 0.006 * look(fr))
        return pair(chest.lerp(inside, r))

    Work(rig, body, want).install(c)
    held_paws(c, hR=(10, 0, 70), hL=(10, 0, -70))
    rub = lambda a: {"curl.L": (a, a, a, a), "curl.R": (a, a, a, a)}
    c.poses([(0, rub(30)), (20, rub(5)), (26, rub(70), FAST), (40, rub(70)), (N, rub(30))])
    ears(c, [(0, (4, 0), (4, 0)), (22, (14, 2), (14, 2)), (44, (18, 0), (18, 0)), (N, (4, 0), (4, 0), EASE)])
    twitch(c, [43, 45, 47])
    face(c, blinks=[56])
    c.events += [(26, "grab", {}), (26, "contact", {})]
    return c


def pinch_take_cellar():
    return _take("pinch_take_cellar", 0.044, 0.026, 0.045, 0.072)


def pinch_take_jar():
    # the sugar jar (r 0.048, 0.121 tall: far beyond a 3.4 cm reach upright) lies on its side, mouth toward
    # the rat (requested of the lead): a dive into the mouth, paws on the sugar along the lower inner wall
    return _take("pinch_take_jar", 0.048, 0.018, 0.0605, 0.095)


def wok_pinch():
    rig = Rig()
    N = 64
    rel = 30
    c = Clip("wok_pinch", N, loop=False)
    setup(c, "reared")
    hop = Curve([(0, 0.0), (12, 0.0, EASE), (22, -1.0, EASE), (26, -1.0, EASE), (rel, 0.9, FAST), (rel + 4, 1.0, "auto"), (rel + 9, 0.0, "auto"), (rel + 12, -0.8, HIT), (rel + 20, 0.0, EASE), (N, 0.0)])

    def body(fr):
        h = hop(fr)
        air, sq = max(h, 0.0), max(-h, 0.0)
        # a short hop (airtime ~9 f); the landing folds the haunches under a forward-pitched trunk (no sit-back)
        return rig.rear(lean=16 + 18 * sq - 6 * air, curl=1 + 5 * sq - 2 * air, pelvis=24 + 16 * sq - 6 * air, head=-8 * sq + 14 * air, head_yaw=14 * min(1.0, fr / 20.0) * (fr < rel + 12),
                        dz=-0.005 * sq + 0.014 * air, dy=-0.012 * air - 0.004 * sq, tail=dict(lift=0.35 * air + 0.2 * sq, sway=0.2 * air),
                        feet={"L": (14 * air, -8 * air, 0.010 * air), "R": (14 * air, -8 * air, 0.010 * air)})

    pk = Curve([(0, (0.020, 0.0, 0.082), EASE), (22, (0.012, 0.0, 0.068), EASE), (26, (0.010, 0.0, 0.066), EASE), (rel - 2, (0.030, 0.0, 0.090), FAST), (rel + 2, (0.052, 0.0, 0.094), FAST),
                (rel + 6, (0.054, 0.0, 0.092), "auto"), (rel + 12, (0.030, 0.0, 0.078), EASE), (rel + 18, (0.022, 0.0, 0.080), EASE), (N, (0.020, 0.0, 0.082), EASE)])

    Work(rig, body, want=lambda fr, P: pair(R3(*pk(fr)))).install(c)
    held_paws(c, hR=(10, 0, 70), hL=(10, 0, -70))
    c.poses([(0, {"curl.L": (60, 60, 60, 60), "curl.R": (60, 60, 60, 60)}), (rel + 1, {"curl.L": (60, 60, 60, 60), "curl.R": (60, 60, 60, 60)}), (rel + 3, {"curl.L": (0, 0, 0, 0), "curl.R": (0, 0, 0, 0)}, FAST), (N, {"curl.L": (30, 30, 30, 30), "curl.R": (30, 30, 30, 30)})])
    ears(c, [(0, (4, 0), (4, 0)), (22, (-10, 6), (-10, 6)), (rel + 2, (22, -2), (22, -2), FAST), (rel + 14, (-10, 6), (-10, 6), HIT), (N, (4, 0), (4, 0), EASE)])
    twitch(c, [rel + 20, rel + 23])
    face(c, mouth=[(rel + 2, 0.35)], blinks=[rel + 22])
    c.events += [(rel - 2, "takeoff", {}), (rel + 2, "release", {}), (rel + 12, "land", {}), (rel + 14, "contact", {})]
    return c



# =================================================================================
# wok_pick_low / wok_pick_high: a counter rat takes a vessel off the counter without dropping onto all fours
# or putting its head through the counter (the generic pick_up is an upright bend). Reared: a lean in from
# the hips, both paws to the near rim (low: plate/dish rim ~2 cm; high: the egg bowl's near wall ~5 cm),
# grab at f16, draw it in to the chest and settle up. Use with pick dist = 0.036 + the vessel's radius.
# =================================================================================
def _pick(name, z):
    rig = Rig()
    N = 36
    c = Clip(name, N, loop=False)
    setup(c, "reared")
    reach = Curve([(0, 0.0, EASE), (4, -0.15, EASE), (14, 1.0, "auto"), (18, 1.0, EASE), (30, 0.0, "auto"), (N, 0.0, EASE)])
    low = z < 0.04

    def body(fr):
        r = reach(fr)
        rr, back = max(r, 0.0), max(-r, 0.0)
        return rig.rear(lean=14 + (54 if low else 20) * rr - 6 * back, curl=1 + 4 * rr, pelvis=22 + (26 if low else 10) * rr, head=-2 + (14 if low else 20) * rr, dz=-0.006 * rr,
                        dy=-0.003 * rr, tail=dict(lift=0.35 * rr), feet={"L": (3 * rr, 0), "R": (3 * rr, 0)})

    def want(fr, P):
        r = max(reach(fr), 0.0)
        hold = R3(0.022, 0.0, 0.080)
        rim = R3(0.036, 0.0, z)
        return pair(hold.lerp(rim, r), 0.009)

    Work(rig, body, want).install(c)
    held_paws(c, hR=(-40, 0, 80), hL=(-40, 0, -80))
    ears(c, [(0, (4, 0), (4, 0)), (14, (12, 0), (12, 0)), (22, (-6, 4), (-6, 4)), (N, (4, 0), (4, 0), EASE)])
    twitch(c, [10, 12])
    c.events += [(16, "grab", {"hands": "LR"}), (16, "contact", {})]
    return c


def wok_pick_low():
    return _pick("wok_pick_low", 0.020)


def wok_pick_high():
    return _pick("wok_pick_high", 0.050)


CLIPS = [wok_stir, wok_stir_partner, wok_fold, wok_fold_partner, wok_hold, wok_oil, wok_tip, pour, pour_help, plate_tip, plate_tip_partner, plate_catch, plate_catch_partner,
         slide_out, slide_out_partner, wok_sniff, taste_lead, taste_partner, chef_react, pinch_take_cellar, pinch_take_jar, wok_pinch,
         wok_pick_low, wok_pick_high]


# =================================================================================
# audit (Blender): paw reach shortfall, paw vs contact, tool vs wok surface/rim, tool vs head/snout
# =================================================================================
BODY_PROXIES = [("hand.L", 0.006), ("hand.R", 0.006), ("forearm.L", 0.008), ("forearm.R", 0.008), ("chest", 0.026), ("spine_02", 0.03), ("neck", 0.02)]


def audit(rig_path, only=None):
    import bpy

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(rig_path), bone_heuristic="TEMPERANCE")
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    R = L.Rest(arm)
    L.CURRENT_REST = R
    hn = R.head("nose") - R.head("head")
    for fn in CLIPS:
        c = fn()
        if only and c.name not in only:
            continue
        w = WORK.get(c.name)
        nfr = c.length + (0 if c.loop else 1)
        worst = dict(short=0.0, grip=0.0, wok=9.0, head=9.0, snout_rim=9.0, body=9.0, spoon_body=9.0)
        wf = {}
        for fr in range(nfr):
            p = L.solve_frame(c, R, fr)
            Dc, P = p.fk()
            if w and w.want:
                d = w.at(fr)
                if d["short"] > worst["short"]:
                    worst["short"], wf["short"] = d["short"], fr
                for s in "LR":
                    got = P[f"hand.{s}"] - Vector((0, 0.002, PAW_PROP))
                    e = (got - d["c" + s]).length
                    if e > worst["grip"]:
                        worst["grip"], wf["grip"] = e, fr
            skull = p.point("head", R.head("head") + hn * 0.35)
            snout = p.point("head", R.head("nose"))
            pts = []
            if p.tool is not None:
                tp, tq = p.tool
                if c.tool_name == "spoon":
                    dd = tq @ Vector((0, -1, 0))
                    pts = [tp + dd * (-SPOON_BACK + (SPOON_BOWL + SPOON_BACK) * k / 16) for k in range(17)]
                else:
                    Rv, Hv = {"dish": (DISH_R, DISH_H), "egg_bowl": (EGG_BOWL_R, EGG_BOWL_H), "plate": (PLATE_R, PLATE_H)}[c.tool_name]
                    t6 = tuple(tp) + tuple(math.degrees(a) for a in tq.to_euler("XYZ"))
                    for k in range(12):
                        a = 2 * math.pi * k / 12
                        pts.append(vessel_point(t6, (Rv * math.cos(a), Hv, Rv * math.sin(a))))
                        pts.append(vessel_point(t6, (Rv * 0.5 * math.cos(a), Hv * 0.25, Rv * 0.5 * math.sin(a))))
            for q_ in pts:
                if c.extras.get("wok"):
                    r2 = math.hypot(WOK - (-q_.y), q_.x)
                    if r2 < WOK_R + 0.003:
                        lim = wok_z(-q_.y, q_.x) if r2 < WOK_R - 0.004 else RIM
                        g = q_.z - lim
                        if g < worst["wok"]:
                            worst["wok"], wf["wok"] = g, fr
                if c.tool_name == "spoon":
                    for bn, rad in (("neck", 0.022), ("chest", 0.028), ("upper_arm.L", 0.012), ("upper_arm.R", 0.012)):
                        if bn in P:
                            gb = (q_ - P[bn]).length - rad
                            if gb < worst["spoon_body"]:
                                worst["spoon_body"], wf["spoon_body"] = gb, "%s:%s" % (fr, bn)
                g = min((q_ - skull).length - 0.020, (q_ - snout).length - 0.010)
                if g < worst["head"]:
                    worst["head"], wf["head"] = g, fr
            if c.extras.get("wok"):
                # body parts (sphere proxies) against the wok: inside the bowl above its surface; at the rim zone above the rim
                for bn, rad in BODY_PROXIES:
                    if bn not in P:
                        continue
                    q_ = P[bn]
                    rr = math.hypot(WOK - (-q_.y), q_.x)
                    if rr > WOK_R + rad + 0.004:
                        continue
                    if rr < WOK_R - 0.012:
                        g = q_.z - rad - wok_z(-q_.y, q_.x)
                    else:
                        g = max(q_.z - rad - (RIM + 0.002), rr - (WOK_R + 0.004 + rad))
                    if g < worst["body"]:
                        worst["body"], wf["body"] = g, "%s:%s" % (fr, bn)
                r3 = math.hypot(WOK - (-snout.y), snout.x)
                if r3 < WOK_R + 0.012:
                    lim = RIM if abs(r3 - WOK_R) < 0.016 else wok_z(-snout.y, snout.x)
                    g = snout.z - 0.010 - lim
                    if g < worst["snout_rim"]:
                        worst["snout_rim"], wf["snout_rim"] = g, fr
        print("AUDIT %-20s " % c.name + "  ".join("%s=%.1fmm@%s" % (k, v * 1000, wf.get(k, "-")) for k, v in worst.items() if abs(v) < 5))


if __name__ == "__main__" and "--audit" in sys.argv:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    argv = [x for x in argv if x != "--audit"]
    a = dict(zip(argv[::2], argv[1::2]))
    audit(a.get("--rig", "assets/build/ext/rat_v2.glb"), set(a["--only"].split(",")) if "--only" in a else None)
