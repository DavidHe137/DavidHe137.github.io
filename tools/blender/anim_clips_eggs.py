"""Egg station clips (animation unit `eggs`; SPEC §18 step 2, §20b quadruped rats).

Rats: cracker_1, cracker_2, whisker, seasoner. Recipe data: content/scene/animation/eggs.json.
Notes: docs/agent-notes/animation-eggs.md. Preview: tools/web/anim_eggs_sheet.html.

Clips (posture in meta.posture; reared clips start and end in the reared neutral):
  egg_roll       fours, loop     two rats nose and paddle an egg along the counter (partner style;
                                 the director moves the egg: meta.egg = {ahead, radius, roll})
  crack_lead     reared, 1-shot  the lead carries the egg tool frame: both rats grab the egg's ends,
                                 heave it onto the rim (shared weight), bonk it ('crack'), pull the
                                 halves apart ('split'), the yolk drops ('drop'), each keeps a half.
                                 meta.parts.b = the partner's half, frames in the LEAD's root space
  crack_partner  reared, 1-shot  body rhythm only (paws IK'd onto the egg by the director)
  toss           reared, 1-shot  flick the half into the compost ('release'; use with a move step)
  whisk_lead     reared, loop    chopsticks tool frame (grips 0/1 = the butt end), whole-body beat
  whisk_partner  reared, loop    body rhythm on grip 2, in sync, tail counterbalancing
  pinch          reared, 1-shot  both paws dip into the salt bowl at the left, turn, sprinkle over
                                 the egg bowl with a little hop ('sprinkle')

Rest-agnostic authoring (§20b, §21): every length is measured from anim_lib.CURRENT_REST.
Posture uses absolute directions: the pelvis as an explicit euler from the measured hips ->
spine_01 direction (rat v2's hips bone points backward), `aim.*` for spine/neck/head, an aim per
tail bone (no `tail` channel: it overrides aim.tail_01). Root space = Blender armature axes:
-Y forward, +X the rat's left, +Z up.

Prop numbers (props.glb @ origin/claude/kitchen-props 9206251; see the notes): egg 44 x 57 mm
(origin = centre, +Y = long axis toward the blunt end); prop_egg_bowl rim r 0.0705 at 0.062;
prop_salt bowl r 0.045, h 0.044, salt top 0.024; dyn_chopsticks tips 0.155 ahead of the props'
grip. Tool frames: the held object's dyn frame IS the tool frame (no axis mapping): dyn +Y =
tool +Y (forward at rotation 0), dyn +Z = up. Offsets in the tool frame use armature axes.
"""
import math
from mathutils import Vector
import anim_lib as L
from anim_lib import Clip, Curve
from anim_common import FAST, EASE, HIT
import anim_clips_quad as Q

# ---------------------------------------------------------------- props (§16 real sizes)
EGG_R = 0.022          # equatorial radius
EGG_HALF = 0.0285      # half length
BOWL_R = 0.0705        # egg bowl rim radius
BOWL_RIM = 0.062       # rim height
BOWL_FILL = 0.035
CHOP_TIP = 0.155       # props' grip -> tips
SALT_R, SALT_RIM, SALT_TOP = 0.045, 0.044, 0.024
# ---------------------------------------------------------------- station layout (rat root space)
CRACK_D = 0.130        # crack: lead -> bowl centre; the egg lies between them on the counter
CRACK_EGG = 0.045      # crack: lead -> egg centre (on its side, just short of the bowl foot)
PARTNER_AT = (0.065, -0.015)  # first partner's spot (lead root space); chubby rats need ~6.5 cm
EGG_X = PARTNER_AT[0] * 0.5   # the egg (and the bowl) sit between the two rats
WHISK_D = 0.100        # whisk: belly at the bowl wall
PINCH_D = 0.100
SALT_AT = (0.082, -0.012)  # pinch: salt-bowl centre (rat's left)
ROLL_V = 0.055         # egg_roll speed (m/s)
ROLL_AHEAD = 0.108     # egg_roll: root -> egg centre (forehead on the egg's back; the muzzle is long)
PAW_PROP = 0.004       # wrist -> palm contact allowance


# director.PROP_AXES maps egg / egg_shell nodes with TOOL_AXES (node +Y -> tool +Z, +Z -> tool +Y,
# +X -> -X). Clips are authored as if the node sat at identity in the tool frame; egg_tool()
# converts: frame' = frame * A^-1, i.e. tq' = tq * F0 * A^-1 * F0^-1.
from mathutils import Matrix
_A = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).transposed()  # columns: images of node x, y, z
_CORR = (L.TOOL_F0.to_matrix() @ _A.inverted() @ L.TOOL_F0.to_matrix().inverted()).to_quaternion()


def egg_tool(t):
    q = L.E(*t[3:6]) @ _CORR
    return tuple(t[:3]) + tuple(math.degrees(a) for a in q.to_euler("XYZ"))


def R_():
    R = L.CURRENT_REST
    assert R is not None, "anim_clips_eggs needs anim_lib.CURRENT_REST (run via anim_build.py)"
    return R


def _dir_up(lean, yaw=0.0, side=0.0):
    """up-ish unit direction leaning `lean` deg forward, turned `yaw` deg left, side-bent `side` deg left"""
    a, s = math.radians(lean), math.radians(side)
    v = Vector((math.sin(s), -math.sin(a) * math.cos(s), math.cos(a) * math.cos(s)))
    return tuple(L.E(0, 0, yaw) @ v)


def _dir_fwd(pitch, yaw=0.0):
    """forward-ish direction pitched `pitch` deg up (negative = down), turned `yaw` deg left"""
    a = math.radians(pitch)
    return tuple(L.E(0, 0, yaw) @ Vector((0, -math.cos(a), math.sin(a))))


def _euler_to(rest_vec, want):
    q = Vector(rest_vec).normalized().rotation_difference(Vector(want).normalized())
    return tuple(math.degrees(x) for x in q.to_euler("XYZ"))


TAIL_N = 14


def tail_aims(R, base=(0.0, 0.8, -0.6), sway=0.0, lift=0.0, curl=0.0):
    """aims for every tail bone: from `base` the tail flattens onto the counter and runs back;
    sway (+ = the rat's left) bends it progressively, lift raises the mid tail, curl hooks the tip.
    (rig.js drapes it on the counter at runtime; these are the clip's intent)"""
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
    """Reared/fours posture from a few acting parameters (all measured from the rig)."""

    def __init__(self):
        R = self.R = R_()
        self.m = Q.measure(R)
        self.hips_rest = R.head("spine_01") - R.head("hips")
        self.hz_rear = self.m["ankle_z"] + 0.42 * self.m["hind_len"] - self.m["hip_z"]
        self.fours = Q.fours_keys(R, self.m)
        self.rear_feet = {}
        for s, sg in (("L", 1), ("R", -1)):
            ax = R.head(f"foot.{s}")
            self.rear_feet[s] = (sg * self.m["hip_w"] * 0.85 - ax.x, -0.022 - ax.y + 0.006, 0.0, sg * -14.0, 0.0, 0.0)

    def rear(self, lean=12.0, curl=0.0, yaw=0.0, side=0.0, pelvis=None, dy=0.0, dz=0.0, dx=0.0,
             neck=None, head=-8.0, head_yaw=0.0, head_roll=0.0, tail=None, feet=None):
        """lean: spine forward of vertical; curl: extra per segment (rounds the back);
        yaw/side: twist and side-bend of the trunk (deg, + left); head: muzzle pitch (deg up)."""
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
            f = tuple((feet or {}).get(s, (0, 0))) + (0.0,)  # (heel roll, toe[, lift z])
            fb = self.rear_feet[s]
            out[f"foot.{s}"] = (fb[0], fb[1], fb[2] + f[2], fb[3], f[0], f[1])
            out[f"knee.{s}"] = (0.5 * sg, -1, 0.5)
        return out

    def four(self):
        out = dict(self.fours)
        out.pop("tail", None)
        out.pop("aim.hips", None)
        out.update(tail_aims(self.R, base=(0, 0.95, -0.15)))
        return out


def paws(R, R_tgt, L_tgt, hand_R=(-60, 0, 90), hand_L=(-60, 0, -90), elbow=(0.6, 0.3, -1.0)):
    """IK channels: wrist targets (root space) from palm contact points."""
    out = {}
    for s, t, hnd, sg in (("R", R_tgt, hand_R, -1), ("L", L_tgt, hand_L, 1)):
        w = Vector(t) + Vector((0, 0.002, PAW_PROP))
        out[f"arm.{s}"] = tuple(w - R.head(f"hand.{s}"))
        out[f"hand.{s}"] = hnd
        out[f"elbow.{s}"] = (elbow[0] * sg, elbow[1], elbow[2])
    return out


def ears(c, keys, lag=(1.5, 2.5)):
    """keys: (frame, (L_fwd, L_out), (R_fwd, R_out), mode). D-space: +x tips forward, z splays."""
    c.poses([(k[0], {"ear_01.L": (k[1][0], 0, -k[1][1]), "ear_01.R": (k[2][0], 0, k[2][1]), "ear_02.L": (k[1][0] * 0.6, 0, 0), "ear_02.R": (k[2][0] * 0.6, 0, 0)}, k[3] if len(k) > 3 else "auto") for k in keys])
    c.lags.update({"ear_01.L": lag[0], "ear_01.R": lag[1], "ear_02.L": lag[0] + 1, "ear_02.R": lag[1] + 1})


def setup(c, posture):
    c.arm_mode = {"L": "ik", "R": "ik"}
    c.arm_space = {"L": "root", "R": "root"}
    c.extras["posture"] = posture


def twitch(c, frames, amt=0.9):
    """nose twitches (face.nose_twitch + nose bone), quick on/off"""
    keys = [(0, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)})]
    for f in frames:
        keys += [(f - 1, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)}), (f + 1, {"face.nose_twitch": amt, "nose": (8, 0, 0)}, FAST), (f + 3, {"face.nose_twitch": 0.0, "nose": (0, 0, 0)})]
    c.poses(keys)


# =========================================================================================
# crack_lead / crack_partner (one-shot, 96 f). Egg on its side, long axis across the rats (blunt
# end to the lead's left, toward the partner). The lead grabs the pointed (right) end with both
# paws, the partner the blunt end.
# =========================================================================================
CK_N = 96
CK_GRAB, CK_LIFT, CK_TOP, CK_HIT, CK_SPLIT, CK_DROP, CK_HOME = 12, 30, 36, 44, 58, 63, 86
EGG_ROT = (0, 0, 90)  # long axis lateral: dyn +Y (blunt) -> the rat's left
EGG_REST = (EGG_X, -CRACK_EGG, EGG_R)
HALF_HOME = (0.004, -0.044, 0.068)


def _rim_contact():
    a = math.radians(30)  # the egg's lower-front flank, 30 deg below the equator, on the near rim
    near = -(CRACK_D - BOWL_R)
    return (EGG_X, near + EGG_R * math.cos(a) + 0.001, BOWL_RIM + EGG_R * math.sin(a) + 0.001)


def _over():
    C = _rim_contact()
    return (EGG_X, C[1] - 0.012, C[2] + 0.008)


def _egg_keys():
    C = _rim_contact()
    r = EGG_ROT
    return [
        (0, EGG_REST + r, EASE),
        (CK_GRAB + 4, EGG_REST + r, EASE),
        (CK_GRAB + 8, (EGG_X, -CRACK_EGG, EGG_R + 0.002, r[0] - 3, 0, r[2]), EASE),  # strain: barely budges
        (CK_LIFT - 8, (EGG_X, -0.049, 0.040, r[0] - 6, 0, r[2]), "auto"),
        (CK_LIFT - 2, (EGG_X, -0.046, 0.068, r[0] - 4, 0, r[2]), "auto"),
        (CK_TOP - 2, (C[0], C[1] + 0.003, C[2] + 0.004, r[0], 0, r[2]), EASE),  # rests it on the rim: breath
        (CK_TOP + 1, (C[0], C[1] + 0.002, C[2] + 0.002, r[0] + 2, 0, r[2]), EASE),
        (CK_HIT - 3, (C[0], C[1] + 0.008, C[2] + 0.040, r[0] - 10, 0, r[2]), EASE),  # raise it high for the bonk
        (CK_HIT, C + (r[0] + 6, 0, r[2]), HIT),
        (CK_HIT + 2, (C[0], C[1] + 0.001, C[2] + 0.005, r[0] + 4, 0, r[2]), "auto"),
        (CK_HIT + 5, (C[0], C[1], C[2] + 0.0005, r[0] + 5, 0, r[2]), EASE),
        (CK_HIT + 9, (C[0], C[1], C[2] + 0.001, r[0] + 6, 0, r[2]), EASE),
        (CK_SPLIT - 3, _over() + (r[0] + 10, 0, r[2]), EASE),
    ]


def _half_paths():
    """after the split each half follows its rat. (pos, euler) in the lead's root space, tool-frame
    convention, egg-centre origin (each half keeps the place it had in the whole egg)."""
    o = _over()
    r = EGG_ROT
    lead = [
        (CK_SPLIT, o + (r[0] + 12, 0, r[2]), EASE),
        (CK_SPLIT + 4, (o[0] - 0.006, o[1] + 0.002, o[2] + 0.002, r[0] + 30, 0, r[2] - 10), "auto"),
        (CK_DROP, (o[0] - 0.010, o[1] + 0.003, o[2], r[0] + 60, 0, r[2] - 18), "auto"),  # mouth down: drip
        (CK_DROP + 8, (o[0] - 0.011, o[1] + 0.004, o[2] - 0.002, r[0] + 70, 0, r[2] - 20), EASE),
        (CK_DROP + 12, (o[0] - 0.011, o[1] + 0.004, o[2] - 0.001, r[0] + 62, 0, r[2] - 20), FAST),  # shake the last drip
        (CK_DROP + 15, (o[0] - 0.011, o[1] + 0.004, o[2] - 0.002, r[0] + 72, 0, r[2] - 20), FAST),
        (CK_HOME, HALF_HOME + (r[0] - 60, 0, r[2] - 10), EASE),
        (CK_N, HALF_HOME + (r[0] - 62, 0, r[2] - 10), EASE),
    ]
    part = []
    for f, v, m in lead:
        p, e = v[:3], v[3:]
        if f == CK_SPLIT:
            part.append((f, v, m))
            continue
        k = min(1.0, (f - CK_SPLIT) / (CK_HOME - CK_SPLIT))
        px = 2 * EGG_X - p[0] + (PARTNER_AT[0] - HALF_HOME[0] - 2 * EGG_X + HALF_HOME[0]) * 0.0 + (PARTNER_AT[0] - (2 * EGG_X - HALF_HOME[0])) * k
        py = p[1] + PARTNER_AT[1] * k
        part.append((f, (px, py, p[2], e[0], -e[1], 180 - e[2]), m))
    return lead, part


def crack_lead():
    B = Body()
    R = B.R
    N = CK_N
    c = Clip("crack_lead", N, loop=False)
    setup(c, "reared")
    c.tool_side, c.tool_name = "R", "egg"
    lead_half, part_half = _half_paths()
    tool = Curve(_egg_keys() + lead_half, None)  # authored (identity-node) egg frame
    c.fn("tool", lambda fr: egg_tool(tool(fr)))

    def end_cap(fr, spread=0.0):
        """palm contact on the egg's pointed (lead) end: egg centre + q*(spread, +HALF, 0)"""
        t = tool(fr)
        return tuple(Vector(t[:3]) + L.E(*t[3:6]) @ Vector((spread, EGG_HALF - 0.004, 0.004)))

    rest_paws = paws(R, (-0.006, -0.026, 0.074), (0.006, -0.026, 0.074))
    pk = [(0, rest_paws, EASE)]
    for f in [CK_GRAB, CK_GRAB + 4, CK_GRAB + 8, CK_LIFT - 8, CK_LIFT - 2, CK_TOP - 2, CK_TOP + 2, CK_HIT - 3, CK_HIT, CK_HIT + 2, CK_HIT + 5, CK_HIT + 9, CK_SPLIT - 3, CK_SPLIT, CK_SPLIT + 4, CK_DROP, CK_DROP + 8, CK_DROP + 12, CK_DROP + 15, CK_HOME, N]:
        m = HIT if f == CK_HIT else (EASE if f in (CK_GRAB, CK_TOP, CK_HOME, N) else "auto")
        pk.append((f, paws(R, end_cap(f, -0.007), end_cap(f, 0.007), hand_R=(-40, 0, 70), hand_L=(-40, 0, -70)), m))
    c.poses(pk)
    c.poses([(0, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35)}), (CK_GRAB - 2, {"curl.L": (5, 5, 10, 10), "curl.R": (5, 5, 10, 10)}), (CK_GRAB + 1, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}, FAST), (N, {"curl.L": (55, 60, 65, 70), "curl.R": (55, 60, 65, 70)})])
    P = lambda **k: B.rear(**k)
    c.poses(
        [
            (0, P(), EASE),
            (6, P(lean=30, head=-24, dz=-0.002, tail=dict(sway=0.1)), "auto"),
            (CK_GRAB, P(lean=42, curl=4, head=-16, yaw=8, dz=-0.006, dy=-0.004, tail=dict(lift=0.1, sway=0.15)), EASE),
            (CK_GRAB + 8, P(lean=40, curl=2, head=-10, yaw=8, dz=-0.007, dy=-0.002, tail=dict(lift=0.2, sway=-0.1), feet={"L": (0, 6), "R": (0, 6)}), EASE),
            (CK_LIFT - 6, P(lean=26, head=-12, dz=-0.003, dy=0.003, tail=dict(lift=-0.1, sway=-0.2)), "auto"),
            (CK_LIFT, P(lean=6, curl=-3, head=-4, dz=0.002, dy=0.006, tail=dict(lift=-0.15, sway=0.1)), "auto"),
            (CK_TOP, P(lean=4, curl=-4, head=-2, head_roll=6, yaw=4, dz=0.003, dy=0.006, tail=dict(sway=0.25)), EASE),
            (CK_HIT - 3, P(lean=0, curl=-5, head=4, dz=0.005, dy=0.007, tail=dict(lift=0.15, sway=0.1), feet={"L": (10, -4), "R": (10, -4)}), EASE),
            (CK_HIT, P(lean=24, curl=3, head=-16, dz=-0.004, dy=0.0, tail=dict(lift=-0.1, sway=-0.25)), HIT),
            (CK_HIT + 3, P(lean=19, curl=2, head=-6, dz=-0.002, dy=0.002, tail=dict(lift=0.2, sway=-0.1))),
            (CK_HIT + 7, P(lean=21, curl=2, head=-12, dz=-0.003, dy=0.001, tail=dict(sway=0.05)), EASE),
            (CK_SPLIT - 3, P(lean=27, curl=3, head=-20, dz=-0.004, dy=-0.002, tail=dict(sway=0.1)), EASE),
            (CK_SPLIT, P(lean=27, curl=3, head=-20, dz=-0.004, dy=-0.002, yaw=-2), EASE),
            (CK_SPLIT + 4, P(lean=22, curl=2, head=-18, yaw=-10, side=-4, dz=-0.003, tail=dict(sway=0.3))),
            (CK_DROP, P(lean=24, curl=2, head=-28, yaw=-8, side=-3, head_roll=-8, dz=-0.004, tail=dict(sway=0.2))),
            (CK_DROP + 10, P(lean=25, curl=2, head=-30, yaw=-6, head_roll=-12, dz=-0.004, tail=dict(sway=0.05, curl=0.3)), EASE),
            (CK_DROP + 16, P(lean=23, curl=2, head=-26, yaw=-6, head_roll=-6, dz=-0.0035), EASE),
            (CK_HOME - 4, P(lean=10, head=-6, dz=0.0015, tail=dict(sway=-0.1)), "auto"),
            (CK_HOME, P(lean=11, head=-10, tail=dict(sway=0.05)), EASE),
            (N, P(), EASE),
        ]
    )
    c.lags.update({"aim.head": 1.2, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (CK_GRAB, (12, 4), (12, 4)), (CK_LIFT - 6, (-14, 10), (-14, 10)), (CK_TOP, (6, 0), (2, 0)), (CK_HIT - 3, (-10, 6), (-10, 6)), (CK_HIT + 2, (22, -4), (18, -4), FAST), (CK_HIT + 8, (0, 0), (0, 0)), (CK_SPLIT + 2, (10, 2), (14, 2)), (CK_DROP + 2, (18, -2), (18, -2)), (CK_HOME, (4, 0), (4, 0)), (N, (0, 0), (0, 0), EASE)])
    twitch(c, [8, 34, CK_DROP + 4, CK_DROP + 9, CK_HOME + 4])
    c.poses([(0, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.0, "face.sniff": 0.0}), (CK_GRAB + 6, {"face.blink_L": 0.5, "face.blink_R": 0.5, "face.mouth_open": 0.3}), (CK_LIFT, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.0}), (CK_HIT - 1, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (CK_HIT + 1, {"face.blink_L": 1.0, "face.blink_R": 1.0}, FAST), (CK_HIT + 5, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (CK_DROP + 3, {"face.mouth_open": 0.35, "face.sniff": 0.6}), (CK_DROP + 14, {"face.mouth_open": 0.0, "face.sniff": 0.0})])
    c.events += [(CK_GRAB + 1, "grab", {"hands": "LR"}), (CK_HIT, "crack", {}), (CK_SPLIT, "split", {"parts": "lead,partner"}), (CK_DROP, "drop", {"into": "bowl"})]
    pc = Curve(part_half, None)
    c.extras["parts"] = dict(
        split=CK_SPLIT / L.FPS,
        lead=dict(node="dyn_egg_shell_b", place=[0, -0.016, 0], flip=False, note="pointed half; rides the tool frame (egg-centre convention)"),
        partner=dict(node="dyn_egg_shell_a", place=[0, 0.016, 0], flip=True, space="lead_root",
                     convention="per-frame tool-channel tuples (x,y,z,ex,ey,ez): Blender armature axes of the LEAD's root, rotation applied to TOOL_F0; three root = (x, z, -y)",
                     frames=[[round(x, 5) for x in pc(f)] for f in range(0, N + 1)]),
    )
    c.extras["noBlink"] = [[CK_HIT / L.FPS, (CK_DROP + 14) / L.FPS]]
    c.extras["bowl"] = dict(center=(EGG_X, -CRACK_D), radius=BOWL_R, rim=BOWL_RIM, fill=BOWL_FILL)
    c.extras["crew"] = dict(partnerAt=PARTNER_AT, eggRest=EGG_REST)
    return c


def crack_partner():
    """body rhythm for the partner (paws IK'd to the egg's blunt end by the director, and to its
    half after the split). Same beats as the lead, turned toward the egg, a beat late."""
    B = Body()
    N = CK_N
    c = Clip("crack_partner", N, loop=False)
    setup(c, "reared")
    P = lambda **k: B.rear(**k)
    c.poses(
        [
            (0, P(), EASE),
            (7, P(lean=30, head=-22, dz=-0.002, tail=dict(sway=-0.1)), "auto"),
            (CK_GRAB + 1, P(lean=40, curl=4, head=-14, yaw=-12, dz=-0.006, dy=-0.004, tail=dict(lift=0.1, sway=-0.15)), EASE),
            (CK_GRAB + 9, P(lean=38, curl=2, head=-8, yaw=-10, dz=-0.007, tail=dict(lift=0.2, sway=0.1), feet={"L": (0, 6), "R": (0, 6)}), EASE),
            (CK_LIFT - 5, P(lean=24, head=-10, yaw=-8, dz=-0.003, dy=0.003, tail=dict(lift=-0.1, sway=0.2)), "auto"),
            (CK_LIFT + 1, P(lean=5, curl=-3, head=-2, yaw=-6, dz=0.002, dy=0.006, tail=dict(sway=-0.1)), "auto"),
            (CK_TOP + 1, P(lean=4, curl=-4, head=0, head_roll=-6, yaw=-10, dz=0.003, dy=0.006, tail=dict(sway=-0.25)), EASE),
            (CK_HIT - 3, P(lean=0, curl=-5, head=4, yaw=-8, dz=0.005, dy=0.007, tail=dict(lift=0.15, sway=-0.1), feet={"L": (10, -4), "R": (10, -4)}), EASE),
            (CK_HIT, P(lean=24, curl=3, head=-14, yaw=-8, dz=-0.004, tail=dict(lift=-0.1, sway=0.25)), HIT),
            (CK_HIT + 4, P(lean=19, curl=2, head=-4, yaw=-8, dz=-0.002, dy=0.002, tail=dict(lift=0.2, sway=0.1))),
            (CK_SPLIT, P(lean=26, curl=3, head=-20, yaw=-8, dz=-0.004, dy=-0.002), EASE),
            (CK_SPLIT + 5, P(lean=20, curl=2, head=-16, yaw=4, side=4, dz=-0.003, tail=dict(sway=-0.3))),
            (CK_DROP + 1, P(lean=23, head=-28, yaw=2, head_roll=10, dz=-0.004, tail=dict(sway=-0.2))),
            (CK_DROP + 12, P(lean=24, head=-30, head_roll=14, dz=-0.004, tail=dict(sway=-0.05, curl=-0.3)), EASE),
            (CK_HOME - 3, P(lean=10, head=-4, dz=0.0015, tail=dict(sway=0.1)), "auto"),
            (CK_HOME + 1, P(lean=11, head=-10), EASE),
            (N, P(), EASE),
        ]
    )
    c.lags.update({"aim.head": 1.5, "aim.neck": 1.0})
    c.poses([(0, paws(B.R, (-0.006, -0.026, 0.074), (0.006, -0.026, 0.074)))])
    ears(c, [(0, (0, 0), (0, 0)), (CK_GRAB, (12, 4), (12, 4)), (CK_LIFT - 5, (-14, 10), (-14, 10)), (CK_HIT + 3, (20, -4), (24, -4), FAST), (CK_HIT + 9, (0, 0), (0, 0)), (CK_DROP + 3, (18, -2), (16, -2)), (N, (0, 0), (0, 0), EASE)], lag=(2.5, 1.5))
    twitch(c, [10, CK_DROP + 6, CK_HOME + 6])
    c.poses([(0, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.0}), (CK_GRAB + 7, {"face.blink_L": 0.5, "face.blink_R": 0.5, "face.mouth_open": 0.3}), (CK_LIFT + 1, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.0}), (CK_HIT, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (CK_HIT + 2, {"face.blink_L": 1.0, "face.blink_R": 1.0}, FAST), (CK_HIT + 6, {"face.blink_L": 0.0, "face.blink_R": 0.0})])
    c.events += [(CK_GRAB + 1, "grab", {"hands": "LR"}), (CK_SPLIT, "split", {})]
    c.extras["noBlink"] = [[CK_HIT / L.FPS, (CK_DROP + 14) / L.FPS]]
    return c


# =========================================================================================
# toss (one-shot, 40 f): reared, holding a shell half at the chest (the crack end pose). Wind
# down and back, an upward two-paw flick ('release'), up on the toes, a little hop, settle.
# =========================================================================================
TOSS_REL = 17


def toss():
    B = Body()
    R = B.R
    N = 40
    c = Clip("toss", N, loop=False)
    setup(c, "reared")
    c.tool_side, c.tool_name = "R", "egg"
    hold = HALF_HOME + (EGG_ROT[0] - 62, 0, EGG_ROT[2] - 10)
    tool = Curve([(0, hold, EASE), (9, (0.006, -0.044, 0.060, -40, 0, 80), "auto"), (12, (0.006, -0.044, 0.057, -46, 0, 80), EASE), (TOSS_REL - 2, (0.006, -0.054, 0.080, -10, 0, 80), FAST), (TOSS_REL, (0.006, -0.062, 0.092, 10, 0, 80), FAST), (21, (0.006, -0.068, 0.104, 30, 0, 80), "auto"), (30, (0.006, -0.050, 0.098, 20, 0, 80), EASE), (N, (0.006, -0.040, 0.080, 0, 0, 80), EASE)], None)
    c.fn("tool", lambda fr: egg_tool(tool(fr)))

    def cap(fr, spread):
        t = tool(fr)
        return tuple(Vector(t[:3]) + L.E(*t[3:6]) @ Vector((spread, EGG_HALF - 0.004, 0.004)))

    pk = [(f, paws(R, cap(f, -0.007), cap(f, 0.007), hand_R=(-40, 0, 70), hand_L=(-40, 0, -70)), m) for f, m in ((0, EASE), (9, "auto"), (12, EASE), (TOSS_REL, FAST))]
    pk += [(22, paws(R, (-0.009, -0.058, 0.100), (0.009, -0.058, 0.100), hand_R=(30, 0, 60), hand_L=(30, 0, -60)), "auto"), (27, paws(R, (-0.010, -0.050, 0.094), (0.010, -0.050, 0.094), hand_R=(10, 0, 60), hand_L=(10, 0, -60)), EASE), (34, paws(R, (-0.008, -0.034, 0.082), (0.008, -0.034, 0.082)), "auto"), (N, paws(R, (-0.006, -0.026, 0.074), (0.006, -0.026, 0.074)), EASE)]
    c.poses(pk)
    c.poses([(0, {"curl.L": (55, 60, 65, 70), "curl.R": (55, 60, 65, 70)}), (TOSS_REL - 1, {"curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)}), (TOSS_REL + 2, {"curl.L": (0, 0, 5, 5), "curl.R": (0, 0, 5, 5), "spread.L": 14, "spread.R": 14}, FAST), (N, {"curl.L": (20, 25, 30, 35), "curl.R": (20, 25, 30, 35), "spread.L": 0, "spread.R": 0})])
    P = lambda **k: B.rear(**k)
    c.poses(
        [
            (0, P(), EASE),
            (9, P(lean=30, curl=4, head=-18, dz=-0.008, dy=0.002, tail=dict(lift=0.1, sway=0.1)), "auto"),
            (12, P(lean=33, curl=5, head=-20, dz=-0.009, dy=0.002, tail=dict(lift=0.15)), EASE),
            (TOSS_REL, P(lean=0, curl=-5, head=8, dz=0.006, dy=0.004, tail=dict(lift=-0.15, sway=-0.15), feet={"L": (14, -6), "R": (14, -6)}), FAST),
            (21, P(lean=-4, curl=-6, head=14, dz=0.012, dy=0.004, tail=dict(lift=0.1, sway=0.2), feet={"L": (24, -10), "R": (24, -10)})),
            (26, P(lean=8, head=4, dz=-0.004, tail=dict(sway=-0.2)), HIT),
            (30, P(lean=14, head=-6, dz=0.0, tail=dict(sway=0.15)), EASE),
            (35, P(lean=9, head=0, head_roll=6, dz=0.001, tail=dict(sway=-0.1, curl=0.3))),
            (N, P(), EASE),
        ]
    )
    c.lags.update({"aim.head": 1.4, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (12, (-12, 8), (-12, 8)), (TOSS_REL, (-4, 0), (-4, 0), FAST), (22, (16, -4), (16, -4)), (27, (-8, 4), (-6, 4), FAST), (N, (0, 0), (0, 0), EASE)])
    twitch(c, [6, 25, 33])
    c.poses([(0, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.0}), (10, {"face.blink_L": 0.35, "face.blink_R": 0.35}), (TOSS_REL, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.mouth_open": 0.4}, FAST), (27, {"face.mouth_open": 0.1}), (28, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (30, {"face.blink_L": 1.0, "face.blink_R": 1.0}, FAST), (33, {"face.blink_L": 0.0, "face.blink_R": 0.0})])
    c.events += [(TOSS_REL, "release", {"hands": "LR"}), (26, "land", {})]
    c.extras["noBlink"] = [[0, 26 / L.FPS]]
    return c


# =========================================================================================
# whisk_lead / whisk_partner (loop, 48 f): the real 0.23 m chopsticks held by two reared rats at
# the bowl; lead paws near the butt (tool frame), partner on grip 2 further down. Tips beat fast
# circles in the egg: four quick strokes, then a big accent stroke with a lift, then recovery.
# =========================================================================================
WK_N = 48
WK_BEATS = [(0, 7, 0.022, 0.012), (7, 13, 0.018, 0.010), (13, 20, 0.023, 0.013), (20, 26, 0.017, 0.010), (26, 38, 0.030, 0.017), (38, 48, 0.020, 0.012)]
WK_PARTNER = (0.078, -0.012)   # whisk crew spot: the pair runs up between the two heads
WK_X = WK_PARTNER[0] * 0.5
WK_TIPS = (WK_X, -(WHISK_D + 0.005), BOWL_FILL - 0.012)  # the pair runs up between the two rats
WK_HAND = (WK_X - 0.004, -0.022, 0.082)   # lead paws mean point (reaching to its left)
WK_GRIP = 0.052        # lead paws on dyn_chopsticks socket_grip_3 (z along the pair); partner on grip_2


def _wk_phase(f):
    f = f % WK_N
    for i, (a, b, rx, ry) in enumerate(WK_BEATS):
        if a <= f < b:
            return i, (f - a) / (b - a)
    return len(WK_BEATS) - 1, 0.999


def _wk_tip(f):
    i, u = _wk_phase(f)
    a, b, rx, ry = WK_BEATS[i]
    nx = WK_BEATS[(i + 1) % len(WK_BEATS)]
    k = 0.5 - 0.5 * math.cos(math.pi * u)
    rx, ry = rx + (nx[2] - rx) * k * 0.5, ry + (nx[3] - ry) * k * 0.5
    ang = 2 * math.pi * (u - 0.12 * math.sin(2 * math.pi * u))
    z = WK_TIPS[2] + 0.003 * math.sin(ang)
    if i == 4:
        z += 0.012 * max(0.0, math.sin(math.pi * min(1, u * 1.6)))
    return Vector((WK_TIPS[0] + rx * math.cos(ang), WK_TIPS[1] - ry * math.sin(ang), z))


def _wk_effort(f):
    i, u = _wk_phase(f)
    return max(0.0, math.sin(2 * math.pi * u - 0.6)) * (1.0 if i == 4 else 0.45)


def _wk_body(B, fr, lag, mirror=1.0, yaw0=4.0):
    T = _wk_tip(fr - lag)
    e = _wk_effort(fr - lag)
    lat = (T.x - WK_TIPS[0]) / 0.03
    fwd = -(T.y - WK_TIPS[1]) / 0.017
    return B.rear(lean=18 + 14 * e + 4 * fwd, curl=2 + 4 * e, yaw=yaw0 - 12 * lat * mirror, side=-6 * lat * mirror, head=-18 - 8 * e + 4 * fwd, head_yaw=6 * lat * mirror,
                  dz=-0.002 - 0.005 * e, dy=0.003 * e, tail=dict(sway=0.35 * lat * mirror, lift=0.12 * e), feet={"L": (3 * e, 0), "R": (3 * e, 0)})


def Q_tool(pos, d):
    """tool channel tuple (pos + euler) with the tool's +Y (tip direction) along d"""
    F = L.frame_from(Vector(d), Vector((0, 0, 1)))
    F0 = L.frame_from(Vector((0, -1, 0)), Vector((0, 0, 1)))
    q = (F @ F0.transposed()).to_quaternion()
    return tuple(pos) + tuple(math.degrees(a) for a in q.to_euler("XYZ"))


def _wk_tool(fr):
    hand = Vector(WK_HAND)
    T = _wk_tip(fr)
    i, u = _wk_phase(fr)
    e = _wk_effort(fr - 1.5)
    A = hand + Vector((0.004 * math.cos(2 * math.pi * u + 3.0), -0.005 * math.sin(2 * math.pi * u + 3.0), -0.004 * e))
    d = (T - A).normalized()
    return Q_tool(T - d * CHOP_TIP, d), (T - A).length


def body_fn(c, B, lag, mirror=1.0, yaw0=4.0):
    for k in _wk_body(B, 0, lag, mirror, yaw0):
        c.fn(k, (lambda fr, k=k: _wk_body(B, fr, lag, mirror, yaw0)[k]))
    for s, base in (("L", -6), ("R", -8)):
        c.fn(f"ear_01.{s}", lambda fr, s=s, base=base: (base - 12 * _wk_effort(fr - (3 if s == "L" else 4)), 0, (-4 if s == "L" else 4) * (1 + _wk_effort(fr - 3))))


def face_whisk(c):
    c.poses([(0, {"face.blink_L": 0.2, "face.blink_R": 0.2, "face.mouth_open": 0.0, "face.nose_twitch": 0.0}), (26, {"face.blink_L": 0.3, "face.blink_R": 0.3}), (31, {"face.blink_L": 0.75, "face.blink_R": 0.7, "face.mouth_open": 0.35, "face.nose_twitch": 0.6}, FAST), (38, {"face.blink_L": 0.15, "face.blink_R": 0.15, "face.mouth_open": 0.0, "face.nose_twitch": 0.0}), (44, {"face.blink_L": 0.2, "face.blink_R": 0.2})])


def whisk_lead():
    B = Body()
    R = B.R
    c = Clip("whisk_lead", WK_N)
    setup(c, "reared")
    c.tool_side, c.tool_name = "R", "chopsticks"
    c.fn("tool", lambda fr: _wk_tool(fr)[0])

    def pawf(side):
        def f(fr):
            t, dist = _wk_tool(fr)
            p, q = Vector(t[:3]), L.E(*t[3:6])
            along = WK_GRIP + (0.006 if side == "R" else -0.006)
            pt = p + q @ Vector((0.0, -along, 0.0))  # tool +Y = armature -Y at rotation 0
            return tuple(pt + Vector((0, 0.002, PAW_PROP)) - R.head(f"hand.{side}"))
        return f

    c.fn("arm.R", pawf("R"))
    c.fn("arm.L", pawf("L"))
    c.poses([(0, {"hand.R": (-30, 0, 70), "hand.L": (-30, 0, -70), "elbow.R": (-0.6, 0.3, -1), "elbow.L": (0.6, 0.3, -1), "curl.L": (60, 65, 70, 75), "curl.R": (60, 65, 70, 75)})])
    body_fn(c, B, lag=1.0)
    face_whisk(c)
    c.events += [(30, "contact", {"bone": "prop.R"})]
    c.extras["bowl"] = dict(center=(WK_X, -WHISK_D), radius=BOWL_R, rim=BOWL_RIM, fill=BOWL_FILL)
    c.extras["crew"] = dict(partnerAt=WK_PARTNER, grips=[3, 2])
    c.extras["noBlink"] = [[24 / L.FPS, 38 / L.FPS]]
    return c


def whisk_partner():
    B = Body()
    c = Clip("whisk_partner", WK_N)
    setup(c, "reared")
    c.poses([(0, paws(B.R, (-0.006, -0.030, 0.080), (0.006, -0.030, 0.080), hand_R=(-30, 0, 70), hand_L=(-30, 0, -70)))])
    body_fn(c, B, lag=2.5, mirror=-0.8, yaw0=-5.0)
    face_whisk(c)
    return c


# =========================================================================================
# pinch (one-shot, 84 f): salt bowl at the rat's left (SALT_AT), egg bowl ahead. A glance and
# a sniff at the salt, a twisting stoop with both paws into the mound, a rub to gather, rise and
# turn back, a hop-and-sprinkle (paws rub, flicks), a pleased twitch and ear flick, settle.
# =========================================================================================
PN_GRAB, PN_SPRINKLE, PN_HOP = 24, 50, 47


def pinch():
    B = Body()
    R = B.R
    N = 84
    c = Clip("pinch", N, loop=False)
    setup(c, "reared")
    sx, sy = SALT_AT
    sv = Vector((sx, sy, 0)).normalized()
    near = Vector((sx, sy, 0)) - sv * (SALT_R - 0.016)
    dip = (near.x, near.y, SALT_TOP + 0.004)
    yaw_salt = math.degrees(math.atan2(sx, -sy))  # turn left toward the salt
    over = (0.0, -(PINCH_D - BOWL_R) - 0.020, BOWL_RIM + 0.022)
    chest = (0.0, -0.026, 0.074)

    def pk(f, p, m="auto", h=((-60, 0, 90), (-60, 0, -90))):
        return (f, paws(R, (p[0] - 0.006, p[1], p[2]), (p[0] + 0.006, p[1], p[2]), hand_R=h[0], hand_L=h[1]), m)

    down = ((10, 0, 70), (10, 0, -70))
    sp1, sp2 = ((-20, 0, 80), (-20, 0, -80)), ((-10, 0, 80), (-10, 0, -80))
    c.poses(
        [
            pk(0, chest, EASE),
            pk(10, (0.010, -0.028, 0.070)),
            pk(18, (dip[0] - 0.004, dip[1] + 0.004, dip[2] + 0.016), "auto", down),
            pk(22, dip, EASE, down),
            pk(PN_GRAB, (dip[0] + 0.001, dip[1], dip[2] - 0.002), FAST, down),
            pk(28, (dip[0] - 0.001, dip[1] + 0.001, dip[2] + 0.001), "auto", down),
            pk(34, (0.012, -0.030, 0.076)),
            pk(42, (0.0, -0.032, 0.080), EASE),
            pk(PN_HOP, (over[0], over[1] + 0.004, over[2] + 0.004), FAST),
            pk(PN_SPRINKLE, over, "auto", sp1),
            pk(54, (over[0], over[1] - 0.002, over[2] - 0.003), FAST, sp2),
            pk(58, (over[0], over[1], over[2] + 0.002), FAST, sp1),
            pk(62, (over[0], over[1] - 0.002, over[2] - 0.003), FAST, sp2),
            pk(72, chest, EASE),
            pk(N, chest, EASE),
        ]
    )
    rub = lambda a, b: {"curl.L": (a, a, b, b), "curl.R": (a, a, b, b)}
    c.poses([(0, rub(20, 30)), (20, rub(0, 5)), (PN_GRAB + 1, rub(60, 70), FAST), (26, rub(50, 70)), (28, rub(65, 70)), (PN_SPRINKLE - 1, rub(65, 75)), (PN_SPRINKLE + 1, rub(30, 75), FAST), (54, rub(60, 75), FAST), (56, rub(25, 70), FAST), (58, rub(60, 75), FAST), (62, rub(10, 30), FAST), (N, rub(20, 30))])
    P = lambda **k: B.rear(**k)
    c.poses(
        [
            (0, P(), EASE),
            (8, P(head=-6, head_yaw=40, yaw=6, tail=dict(sway=-0.1))),
            (12, P(head=-10, head_yaw=44, yaw=8)),
            (20, P(lean=32, curl=3, yaw=yaw_salt * 0.8, side=16, head=-8, head_yaw=6, dz=-0.004, dx=0.003, tail=dict(sway=-0.35, lift=0.1)), EASE),
            (PN_GRAB, P(lean=35, curl=4, yaw=yaw_salt * 0.82, side=18, head=-10, head_yaw=6, dz=-0.005, dx=0.003, tail=dict(sway=-0.4, lift=0.1)), EASE),
            (29, P(lean=32, curl=3, yaw=yaw_salt * 0.8, side=16, head=-4, head_yaw=6, dz=-0.004, dx=0.003, tail=dict(sway=-0.35)), EASE),
            (38, P(lean=8, curl=-2, yaw=6, head=0, dz=0.002, tail=dict(sway=0.1))),
            (43, P(lean=10, curl=-2, head=2, dz=-0.010, tail=dict(lift=0.1)), EASE),  # crouch for the hop
            (PN_HOP, P(lean=18, head=-12, dz=0.026, dy=-0.006, tail=dict(lift=-0.2, sway=0.2), feet={"L": (20, -10, 0.020), "R": (20, -10, 0.020)}), FAST),
            (PN_SPRINKLE, P(lean=24, head=-18, dz=0.030, dy=-0.008, tail=dict(sway=0.25), feet={"L": (10, -8, 0.024), "R": (10, -8, 0.024)})),
            (53, P(lean=22, head=-16, dz=-0.006, dy=-0.006, tail=dict(sway=0.1), feet={"L": (0, 0, 0.0), "R": (0, 0, 0.0)}), HIT),
            (56, P(lean=22, head=-20, dz=-0.001, dy=-0.006)),
            (62, P(lean=20, head=-24, head_roll=8, tail=dict(sway=-0.1))),
            (67, P(lean=10, head=2, head_roll=-6, tail=dict(sway=0.2, curl=0.3))),
            (70, P(lean=10, head=-8, head_roll=4)),
            (73, P(lean=10, head=0)),
            (78, P(lean=12, head=-6, head_yaw=-8, tail=dict(sway=0.15)), EASE),
            (N, P(), EASE),
        ]
    )
    c.lags.update({"aim.head": 1.3, "aim.neck": 0.8})
    ears(c, [(0, (0, 0), (0, 0)), (9, (10, 0), (-4, 0)), (20, (14, 4), (14, 4)), (36, (-6, 4), (-6, 4)), (PN_HOP, (-14, 8), (-14, 8), FAST), (PN_SPRINKLE + 3, (16, -2), (16, -2)), (66, (-10, 6), (-8, 6), FAST), (72, (2, 0), (2, 0)), (N, (0, 0), (0, 0), EASE)])
    twitch(c, [9, 13, 16, 40, 66, 69])
    c.poses([(0, {"face.blink_L": 0.0, "face.blink_R": 0.0, "face.sniff": 0.0, "face.mouth_open": 0.0}), (12, {"face.sniff": 0.8}), (16, {"face.sniff": 0.0}), (PN_SPRINKLE, {"face.mouth_open": 0.3}, FAST), (60, {"face.mouth_open": 0.0}), (65, {"face.blink_L": 0.0, "face.blink_R": 0.0}), (67, {"face.blink_L": 1.0, "face.blink_R": 1.0}, FAST), (71, {"face.blink_L": 0.0, "face.blink_R": 0.0})])
    c.events += [(PN_GRAB, "grab", {"what": "salt"}), (PN_HOP, "takeoff", {}), (PN_SPRINKLE, "sprinkle", {}), (53, "land", {}), (58, "sprinkle", {})]
    c.extras["noBlink"] = [[40 / L.FPS, 62 / L.FPS]]
    c.extras["bowl"] = dict(center=(0.0, -PINCH_D), radius=BOWL_R, rim=BOWL_RIM, fill=BOWL_FILL)
    c.extras["salt"] = dict(center=SALT_AT, radius=SALT_R, rim=SALT_RIM, top=SALT_TOP)
    return c


# =========================================================================================
# egg_roll (fours, loop, 24 f): head and shoulders down, rump up, forehead against the egg's
# back; the front paws paddle on the shell hand over hand (ride the rolling surface down and
# back, lift, reach up again); the hind legs drive. The director moves the egg at meta.rootSpeed,
# meta.egg.ahead in front of the root, rolling at meta.egg.roll rad/s about the lateral axis.
# =========================================================================================
ER_N = 24


def egg_roll():
    B = Body()
    R = B.R
    m = B.m
    N = ER_N
    c = Clip("egg_roll", N, loop=True)
    setup(c, "fours")
    base = Q.fours_base(R, m)
    v = ROLL_V / L.FPS
    duty = 0.70
    stride = v * duty * N
    hp = base["hip"]
    ankle = {s: R.head(f"foot.{s}") for s in "LR"}
    offs = {"L": 0.0, "R": 0.5}

    def hind(s, sg):
        def f(fr):
            ph = ((fr / N) + offs[s]) % 1.0
            fwd, z, u = Q._paw_path(ph, duty, stride, 0.008)
            x = sg * m["hip_w"] * 0.9 - ankle[s].x
            y = (hp.y - ankle[s].y) - fwd + 0.006  # feet set back a little: pushing stance
            roll = 30 * ((u - 0.6) / 0.4) ** 1.4 if (u is not None and u > 0.6) else 0.0
            toe = 16 * math.sin(math.pi * (ph - duty) / (1 - duty)) if u is None else 0.0
            return (x, y, z, 0.0, roll, toe)
        return f

    sh = base["shoulder"]
    wrist = {s: R.head(f"hand.{s}") for s in "LR"}

    def front(s, sg):
        # short, quick steps under the chin: the head and shoulders do the pushing
        def f(fr):
            ph = ((fr / N) + offs[s] + 0.25) % 1.0
            fwd, z, u = Q._paw_path(ph, duty, stride, 0.007)
            tx = sg * m["sh_w"] * 0.6
            ty = sh.y - 0.014 - fwd
            return (tx - wrist[s].x, ty - wrist[s].y, 0.006 + z - wrist[s].z)
        return f

    for s, sg in (("L", 1), ("R", -1)):
        c.fn(f"foot.{s}", hind(s, sg))
        c.fn(f"knee.{s}", lambda fr, sg=sg: (0.25 * sg, -1, 0.2))
        c.fn(f"arm.{s}", front(s, sg))
        c.fn(f"hand.{s}", lambda fr, sg=sg: (12.0, 0.0, -90.0 * sg))
        c.fn(f"elbow.{s}", lambda fr, sg=sg: (0.25 * sg, 1.0, -0.2))
    F = B.four()

    def body(fr):
        ph = 2 * math.pi * fr / N
        d = {"hips.loc": (0.0, F["hips.loc"][1] + 0.002, F["hips.loc"][2] + 0.003 + 0.0026 * math.cos(2 * ph))}
        d["hips"] = _euler_to(B.hips_rest, Q._dir(34 + 2 * math.cos(2 * ph)))  # rump up
        d["aim.spine_01"] = Q._dir(10 + 1.5 * math.sin(2 * ph))
        d["aim.spine_02"] = Q._dir(-12)
        d["aim.chest"] = Q._dir(-30 + 2 * math.sin(2 * ph))
        d["aim.neck"] = Q._dir(-20)
        d["aim.head"] = _dir_fwd(-44 + 6 * max(0.0, math.sin(2 * ph + 1)), 3 * math.sin(ph))  # a shove per step
        d.update(tail_aims(R, base=(0, 0.95, 0.05), sway=0.45 * math.sin(ph - 1.2), lift=0.2 + 0.1 * math.sin(2 * ph - 1.5), curl=0.3 * math.sin(ph - 2.2)))
        return d

    for k in body(0):
        c.fn(k, lambda fr, k=k: body(fr)[k])
    c.fn("ear_01.L", lambda fr: (-18 + 4 * math.sin(4 * math.pi * fr / N), 0, -10))
    c.fn("ear_01.R", lambda fr: (-18 + 4 * math.sin(4 * math.pi * fr / N + 1), 0, 10))
    c.poses([(0, {"face.blink_L": 0.35, "face.blink_R": 0.35, "face.mouth_open": 0.0}), (12, {"face.blink_L": 0.45, "face.blink_R": 0.45})])
    c.extras["rootSpeed"] = ROLL_V
    c.extras["egg"] = dict(ahead=ROLL_AHEAD, radius=EGG_R, roll=ROLL_V / EGG_R, axis="lateral")
    for s, ph0 in (("L", 0.0), ("R", 0.5)):
        c.events.append((int(round(((-ph0) % 1.0) * N)) % N, "footfall", {"paw": "foot" + s}))
    return c


CLIPS = [crack_lead, crack_partner, toss, whisk_lead, whisk_partner, pinch, egg_roll]
